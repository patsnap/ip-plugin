#!/usr/bin/env python3
"""Host-only file handoff. Binary data never appears in model-facing summaries."""

import argparse
import asyncio
import base64
import fcntl
import hashlib
import importlib.util
import json
import os
import sys
import tempfile
import uuid
from contextlib import asynccontextmanager
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

LANGUAGES = ("zh-CN", "en-US", "zh-TW", "ja-JP", "ko-KR")
DEFAULT_CC_CONCURRENCY = 10
COMPARISON_TOOLS = {"compare_patent_by_id", "compare_patent_by_detail"}
TOOLS = {
    "search_patent",
    "search_patents_semantic",
    "find_patent_citations",
    "fetch_patent",
    "extract_patent_features",
    "compare_patent_by_id",
    "compare_patent_by_detail",
    "review_patent_comparison",
}

_update_spec = importlib.util.spec_from_file_location("novelty_skill_update", Path(__file__).with_name("skill_update.py"))
skill_update = importlib.util.module_from_spec(_update_spec)
_update_spec.loader.exec_module(skill_update)


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temporary = tempfile.mkstemp(prefix=".write-", dir=path.parent)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb") as target:
            target.write(data if isinstance(data, bytes) else (canonical(data) + "\n").encode())
            target.flush()
            os.fsync(target.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


class Workspace:
    def __init__(self, directory):
        self.path = Path(directory).expanduser().resolve()

    def local_file(self, relative):
        path = (self.path / relative).resolve()
        if not path.is_relative_to(self.path):
            raise ValueError("File escapes the host task directory")
        return path

    def read(self, relative):
        return json.loads(self.local_file(relative).read_text())

    def decode_asset(self, value):
        data = (
            base64.b64decode(value["data_base64"], validate=True)
            if "data_base64" in value
            else self.local_file(value["host_file"]).read_bytes()
        )
        checksum = hashlib.sha256(data).hexdigest()
        if value["ref"].rsplit(":", 1)[-1] != checksum:
            raise ValueError("File SHA256 mismatch")
        return data

    def add_image(self, path, label):
        from PIL import Image

        if not label.strip():
            raise ValueError("Image label is empty")
        source = Path(path).resolve()
        with Image.open(source) as image:
            mime = {"PNG": "image/png", "JPEG": "image/jpeg"}.get(image.format)
            if not mime:
                raise ValueError("Only PNG/JPEG images are supported")
            image.verify()
        data = source.read_bytes()
        return self.compact(
            {
                "ref": "image:" + hashlib.sha256(data).hexdigest(),
                "label": label,
                "mime_type": mime,
                "data_base64": base64.b64encode(data).decode(),
            }
        )

    def compact(self, value):
        if isinstance(value, list):
            return [self.compact(v) for v in value]
        if not isinstance(value, dict):
            return value
        if "patent_images" in value and "assets" in value:
            assets = self.compact(value["assets"])
            by_ref = {asset["ref"]: asset for asset in assets}
            images = []
            for item in value["patent_images"]:
                asset = by_ref.get(item["ref"])
                if asset is None or asset["mime_type"] != item["mime_type"]:
                    raise ValueError("Comparison image is missing its matching asset")
                images.append({**item, "host_file": asset["host_file"]})
            return {
                **{k: self.compact(v) for k, v in value.items() if k not in {"patent_images", "assets"}},
                "patent_images": images,
                "assets": assets,
            }
        if "data_base64" in value:
            if "ref" not in value or "mime_type" not in value:
                raise ValueError("Binary response missing file identity")
            data = self.decode_asset(value)
            suffix = {"image/png": "png", "image/jpeg": "jpg", "application/pdf": "pdf"}[value["mime_type"]]
            relative = f"assets/{hashlib.sha256(data).hexdigest()}.{suffix}"
            write(self.local_file(relative), data)
            return {**{k: v for k, v in value.items() if k != "data_base64"}, "host_file": relative}
        return {k: self.compact(v) for k, v in value.items()}

    def hydrate(self, value):
        if isinstance(value, list):
            return [self.hydrate(v) for v in value]
        if not isinstance(value, dict):
            return value
        if "host_file" in value:
            if "ref" not in value:
                raise ValueError("File reference missing content hash")
            return {
                **{k: v for k, v in value.items() if k not in {"host_file", "sha256"}},
                "data_base64": base64.b64encode(self.decode_asset(value)).decode(),
            }
        return {k: self.hydrate(v) for k, v in value.items()}

    def verify_artifacts(self, value):
        if isinstance(value, list):
            for item in value:
                self.verify_artifacts(item)
        elif isinstance(value, dict):
            if "host_file" in value:
                self.decode_asset(value)
            for item in value.values():
                self.verify_artifacts(item)

    @asynccontextmanager
    async def call_lock(self, key):
        self.path.mkdir(parents=True, exist_ok=True)
        with (self.path / (".call-" + key + ".lock")).open("a") as lock:
            while True:
                try:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    await asyncio.sleep(0.05)
            try:
                yield
            finally:
                fcntl.flock(lock, fcntl.LOCK_UN)

    def init(self, disclosure, title, language, publication_date=None, inclusive=True, *, cc_concurrency=DEFAULT_CC_CONCURRENCY):
        if language not in LANGUAGES:
            raise ValueError("Unsupported language")
        validate_concurrency(cc_concurrency)
        if (self.path / "task.json").exists():
            raise ValueError("Task already exists; use its saved files")
        write(self.path / "disclosure.txt", Path(disclosure).read_bytes())
        task = {"title": title, "language": language, "protocol": "atomic-v2",
                "execution": {"cc_concurrency": cc_concurrency}}
        if publication_date:
            day = date.fromisoformat(publication_date)
            task["filter"] = {"publication_date": (day if inclusive else day - timedelta(days=1)).isoformat()}
        write(self.path / "task.json", task)

    def material(self, result):
        if "material" in result:
            result = self.compact(result["material"])
        if "patent_text" in result or "patent_images" in result:
            return {k: result[k] for k in ("patent_text", "patent_images") if k in result}
        mats = result.get("materials", [])
        if len(mats) != 1:
            raise ValueError("Select exactly one material before preparing comparison")
        m = mats[0]
        files = {a["ref"]: a for a in m["assets"]}
        images = []
        counts = {}
        for im in m["visual_material"].get("images", []):
            label = im["label"]
            counts[label] = counts.get(label, 0) + 1
            unique = label if counts[label] == 1 else f"{label}（素材{counts[label]}）"
            images.append(
                {
                    **files[im["asset_ref"]],
                    "label": unique,
                    **{k: im[k] for k in ("pdf_page", "text_locations") if k in im},
                }
            )
        text = "\n\n".join(f"【{name}】\n{body}" for name, body in m["source"]["sections"].items())
        return {"patent_text": text, "patent_images": images}


async def call(workspace, client, tool, arguments, *, refresh=False, auto_upgrade=False):
    if tool not in TOOLS:
        raise ValueError("Tool is not in the eight-tool catalog")
    catalog = {t.name: t for t in await client.list_tools()}
    if tool not in catalog or not (catalog[tool].meta or {}).get("novelty/stateless"):
        raise ValueError("Server does not expose the stateless tool")
    installed, compatibility = await skill_update.preflight(
        client, (catalog[tool].meta or {}).get(skill_update.POLICY_KEY), automatic=auto_upgrade,
    )
    notice = {"skill_upgrade": compatibility} if compatibility["status"] not in {"current", "custom_skill", "server_older"} else {}
    task = workspace.read("task.json") if (workspace.path / "task.json").exists() else {"language": "zh-CN"}
    args = workspace.hydrate({"language": task["language"], **arguments})
    if tool in {"search_patent", "search_patents_semantic", "find_patent_citations"}:
        boundary = (task.get("filter") or {}).get("publication_date")
        requested = (args.get("filter") or {}).get("publication_date")
        if boundary:
            chosen = (
                min(date.fromisoformat(str(boundary)), date.fromisoformat(str(requested)))
                if requested
                else date.fromisoformat(str(boundary))
            )
            args["filter"] = {**(args.get("filter") or {}), "publication_date": chosen.isoformat()}
    key = digest([tool, args, (catalog[tool].meta or {}).get("novelty/contract_sha256")])
    async with workspace.call_lock(key):
        folder = workspace.path / "calls" / key
        if (folder / "response.json").exists() and not refresh:
            saved = workspace.read(f"calls/{key}/response.json")
            expected = (folder / "response.sha256").read_text().strip()
            if digest(saved) != expected:
                raise ValueError("Saved response checksum mismatch")
            workspace.verify_artifacts(saved)
            return {**saved, **notice, "host_reused": True, "host_response_file": str(folder / "response.json")}
        if refresh:
            folder = folder.with_name(key + "-" + uuid.uuid4().hex[:10])
        compact_args = workspace.compact(args)
        write(folder / "request.json", compact_args)
        event = {"tool": tool, "state": "running", "started_at": datetime.now(UTC).isoformat(),
                 "arguments_sha256": digest(args), "request_sha256": digest(compact_args)}
        write(folder / "call.json", event)
        try:
            response = await client.call_tool(
                tool, args, meta={skill_update.IDENTITY_KEY: installed}, raise_on_error=False,
            )
            if getattr(response, "is_error", False):
                upgrade_notice = (response.meta or {}).get(skill_update.NOTICE_KEY)
                if upgrade_notice and not upgrade_notice["can_call"]:
                    raise ValueError(canonical({"skill_upgrade": upgrade_notice}))
                from fastmcp.exceptions import ToolError

                message = getattr(response.content[0], "text", "") if response.content else ""
                raise ToolError(message or "MCP tool returned an execution error")
            result = response.structured_content
            if not isinstance(result, dict):
                raise TypeError("Missing complete structured MCP result")
            saved = workspace.compact(result)
            write(folder / "response.json", saved)
            write(folder / "response.sha256", digest(saved).encode())
            write(folder / "call.json", {**event, "state": "succeeded", "updated_at": datetime.now(UTC).isoformat()})
            return {**saved, **notice, "host_response_file": str(folder / "response.json")}
        except Exception as exc:
            write(folder / "failure.json", {"error_type": type(exc).__name__, "message": str(exc)})
            write(folder / "call.json", {**event, "state": "failed", "updated_at": datetime.now(UTC).isoformat()})
            raise


def validate_concurrency(value):
    if type(value) is not int or not 1 <= value <= DEFAULT_CC_CONCURRENCY:
        raise ValueError("CC concurrency must be an integer from 1 to 10")
    return value


async def batch_call(workspace, client, tool, arguments, *, concurrency=None, refresh=False, auto_upgrade=False):
    """Host scheduling only: one saved request per document, bounded parallelism, no retries."""
    if tool not in COMPARISON_TOOLS:
        raise ValueError("Batch scheduling supports only the two patent comparison tools")
    if not arguments or not all(isinstance(item, dict) for item in arguments):
        raise ValueError("Batch requires nonempty document argument objects")
    task = workspace.read("task.json") if (workspace.path / "task.json").exists() else {}
    limit = validate_concurrency(concurrency if concurrency is not None else task.get("execution", {}).get("cc_concurrency", DEFAULT_CC_CONCURRENCY))
    semaphore = asyncio.Semaphore(limit)

    async def one(index, args):
        async with semaphore:
            try:
                result = await call(workspace, client, tool, args, refresh=refresh, auto_upgrade=auto_upgrade)
                return {"index": index, "state": "succeeded", "status": result.get("status"),
                        "host_response_file": result["host_response_file"], "host_reused": result.get("host_reused", False)}
            except Exception as exc:  # noqa: BLE001 - Keep a failed document isolated from sibling calls.
                return {"index": index, "state": "failed", "error_type": type(exc).__name__, "error": str(exc)}

    results = await asyncio.gather(*(one(index, item) for index, item in enumerate(arguments)))
    return {"concurrency": limit, "requests": len(results),
            "succeeded": sum(item["state"] == "succeeded" for item in results),
            "failed": sum(item["state"] == "failed" for item in results), "results": results}


def brief(value, workspace):
    out = {
        k: value[k]
        for k in (
            "status",
            "total",
            "features",
            "questions",
            "comparisons",
            "reviewed_comparison",
            "reason",
            "coverage",
            "errors",
            "host_reused",
            "host_response_file",
            "skill_upgrade",
        )
        if k in value
    }
    if "patents" in value:
        out["patents"] = [
            {k: p.get(k) for k in ("patent_id", "publication_number", "title", "publication_date")}
            for p in value["patents"]
        ]
    images = value.get("material", {}).get("patent_images", [])
    out["files"] = [{k: im[k] for k in ("ref", "label", "host_file", "pdf_page") if k in im} for im in images]
    out["task_dir"] = str(workspace.path)
    return out


async def remote(args, workspace):
    from fastmcp import Client
    from fastmcp.client.transports import StdioTransport, StreamableHttpTransport

    if args.url:
        headers = (
            {"Authorization": "Bearer " + os.environ["NOVELTY_MCP_TOKEN"]}
            if os.environ.get("NOVELTY_MCP_TOKEN")
            else {}
        )
        transport = StreamableHttpTransport(args.url, headers=headers)
    else:
        root = Path(__file__).resolve().parents[3]
        transport = StdioTransport(
            sys.executable,
            [str(root / "backend/scripts/start_native_mcp.py")],
            cwd=str(root / "backend"),
            keep_alive=False,
        )
    async with Client(transport, timeout=700) as client:
        if args.command == "batch":
            result = await batch_call(workspace, client, args.tool,
                                      [json.loads(Path(path).read_text()) for path in args.inputs],
                                      concurrency=args.concurrency, refresh=args.refresh,
                                      auto_upgrade=args.skill_upgrade == "compatible")
        else:
            value = await call(
                workspace, client, args.tool, json.loads(Path(args.input).read_text()), refresh=args.refresh,
                auto_upgrade=args.skill_upgrade == "compatible",
            )
            result = brief(value, workspace)
    print(canonical(result))
    if args.command == "batch" and result["failed"]:
        raise SystemExit(1)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--task-dir", required=True)
    p.add_argument("--url", default=os.environ.get("NOVELTY_MCP_URL"))
    sub = p.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("--disclosure", required=True)
    init.add_argument("--title", required=True)
    init.add_argument("--language", choices=LANGUAGES, default="zh-CN")
    init.add_argument("--publication-date", help="公开日上限，含当天")
    init.add_argument("--cc-concurrency", type=int, choices=range(1, DEFAULT_CC_CONCURRENCY + 1), default=DEFAULT_CC_CONCURRENCY)
    invoke = sub.add_parser("call")
    invoke.add_argument("--tool", choices=sorted(TOOLS), required=True)
    invoke.add_argument("--input", required=True)
    invoke.add_argument("--refresh", action="store_true")
    invoke.add_argument("--skill-upgrade", choices=["notify", "compatible"], default="notify",
                        help="默认仅提示；compatible 允许更新未修改的受管同主版本安装，更新后需重新加载 Skill")
    batch = sub.add_parser("batch", help="无界面验收专用：按文献并发CC并保存回执")
    batch.add_argument("--tool", choices=sorted(COMPARISON_TOOLS), required=True)
    batch.add_argument("--inputs", nargs="+", required=True)
    batch.add_argument("--concurrency", type=int, choices=range(1, DEFAULT_CC_CONCURRENCY + 1))
    batch.add_argument("--refresh", action="store_true")
    batch.add_argument("--skill-upgrade", choices=["notify", "compatible"], default="notify")
    prepare = sub.add_parser("prepare")
    prepare.add_argument("--features", required=True, help="提取工具的宿主response.json或手写features列表")
    prepare.add_argument("--material", required=True)
    prepare.add_argument("--comparison", help="按材料CC的response.json；原材料另由--material提供")
    prepare.add_argument("--comparison-index", type=int, help="指定时生成复核输入，否则生成按材料CC输入")
    prepare.add_argument("--document-index", type=int, help="批量CC回执中待复用文献的原始index，从0开始")
    prepare.add_argument("--disclosure-images", help="宿主图片清单JSON")
    prepare.add_argument("--wire", action="store_true", help="在任务目录输出原生 MCP 可提交的完整参数 JSON；不要传给模型")
    prepare.add_argument("--output", required=True)
    image = sub.add_parser("add-image")
    image.add_argument("--input", required=True)
    image.add_argument("--label", required=True)
    image.add_argument("--output", required=True)
    sub.add_parser("status")
    args = p.parse_args()
    w = Workspace(args.task_dir)
    if args.command == "init":
        w.init(args.disclosure, args.title, args.language, args.publication_date, cc_concurrency=args.cc_concurrency)
    elif args.command in {"call", "batch"}:
        asyncio.run(remote(args, w))
    elif args.command == "add-image":
        record = w.add_image(args.input, args.label)
        write(args.output, record)
        print(canonical(record))
    elif args.command == "prepare":
        feature_result = json.loads(Path(args.features).read_text())
        features = feature_result["features"] if isinstance(feature_result, dict) else feature_result
        if isinstance(feature_result, dict) and feature_result.get("status") == "needs_clarification":
            raise ValueError("Resolve feature-extraction questions before comparison")
        result = json.loads(Path(args.material).read_text())
        def document(value):
            if "results" not in value:
                return value
            index = args.document_index
            if index is None or not 0 <= index < len(value["results"]):
                raise ValueError("批量CC回执需要有效的 --document-index")
            selected = value["results"][index]
            if selected["status"] == "failed" or selected["index"] != index or not selected.get("result"):
                raise ValueError("所选文献没有有效CC结果，请检查该篇失败原因")
            return selected["result"]

        result = document(result)
        inputs = {
            "disclosure_text": (w.path / "disclosure.txt").read_text(),
            "features": features,
            **w.material(result),
        }
        if args.disclosure_images:
            items = json.loads(Path(args.disclosure_images).read_text())
            inputs["disclosure_images"] = items if isinstance(items, list) else [items]
        if args.comparison_index is not None:
            cc_result = document(json.loads(Path(args.comparison).read_text())) if args.comparison else result
            inputs["comparison"] = cc_result["comparisons"][args.comparison_index]
        output = Path(args.output).resolve()
        if args.wire:
            if not output.is_relative_to(w.path):
                raise ValueError("Native MCP arguments with attachments must stay in the task workspace")
            if args.comparison_index is None:
                materials = result.get("materials", [])
                patent = materials[0]["source"] if len(materials) == 1 else result.get("patent") or {}
                if patent.get("publication_number"):
                    inputs["publication_number"] = patent["publication_number"]
            inputs = w.hydrate({"language": w.read("task.json")["language"], **inputs})
        write(output, inputs)
        print(canonical({"input_file": str(Path(args.output).resolve())}))
    else:
        print(
            canonical(
                {
                    "task": w.read("task.json"),
                    "responses": [str(p) for p in sorted((w.path / "calls").glob("*/response.json"))],
                }
            )
        )


if __name__ == "__main__":
    main()

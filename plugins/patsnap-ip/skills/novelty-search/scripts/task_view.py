#!/usr/bin/env python3
"""Host-owned task UI. Reads real saved receipts; never calls MCP or a model."""

import argparse
import fcntl
import hashlib
import importlib.util
import json
import mimetypes
import re
import sys
import threading
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


host = module("task_host_client", "novelty_client.py")
renderer = module("task_report", "render_report_html.py")


def stamp():
    return datetime.now(UTC).isoformat()


def call_arguments(payload, tool):
    if isinstance(payload, dict) and payload.get("jsonrpc") == "2.0":
        params = payload.get("params")
        if payload.get("method") != "tools/call" or not isinstance(params, dict) or params.get("name") != tool:
            raise ValueError("MCP request does not match the selected tool")
        payload = params.get("arguments", {})
    if not isinstance(payload, dict):
        raise TypeError("MCP tool arguments must be a JSON object")
    return payload


def call_result(request, reply):
    if not isinstance(reply, dict):
        raise TypeError("MCP reply must be a JSON object")
    if reply.get("jsonrpc") == "2.0":
        if isinstance(request, dict) and request.get("jsonrpc") == "2.0" and request.get("id") != reply.get("id"):
            raise ValueError("MCP reply ID does not match the request")
        if isinstance(error := reply.get("error"), dict):
            return {"error": error, "content": [{"type": "text", "text": error.get("message", "MCP request failed")}]}, True
        reply = reply.get("result")
        if not isinstance(reply, dict):
            raise ValueError("MCP reply is missing the tool result")
    if reply.get("isError") or reply.get("is_error"):
        return reply, True
    if "structuredContent" in reply or "structured_content" in reply or "content" in reply:
        reply = reply.get("structuredContent", reply.get("structured_content"))
        if not isinstance(reply, dict) or not reply:
            raise ValueError("MCP reply is missing the original structuredContent")
    return reply, False


def record(directory, tool, request, response=None, *, call_id=None, state=None, started_at=None):
    raw_request = json.loads(Path(request).read_text())
    reply = json.loads(Path(response).read_text()) if response else None
    return record_payload(directory, tool, raw_request, reply, call_id=call_id, state=state, started_at=started_at)


def record_payload(directory, tool, raw_request, reply=None, *, call_id=None, state=None, started_at=None):
    """Save an actual MCP event supplied by the host."""
    if tool not in host.TOOLS:
        raise ValueError("Unknown public tool")
    workspace = host.Workspace(directory)
    arguments = call_arguments(raw_request, tool)
    result, is_error = call_result(raw_request, reply) if reply is not None else (None, False)
    if call_id is None:
        call_id = host.digest([tool, arguments, reply])
    if not isinstance(call_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", call_id):
        raise ValueError("Invalid host call id")
    actual_state = "failed" if is_error else "succeeded" if result is not None else "running"
    if state and state != actual_state:
        raise ValueError("Host state does not match the supplied receipt")
    folder = workspace.path / "calls" / call_id
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    marker = folder / "call.json"
    arguments_hash = host.digest(arguments)
    with (folder / ".record.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        existing = json.loads(marker.read_text()) if marker.exists() else {}
        if existing and (existing["tool"] != tool or existing.get("arguments_sha256") != arguments_hash):
            raise ValueError("Host call id already belongs to different arguments")
        if actual_state == "running" and existing.get("state") in {"succeeded", "failed"}:
            return str(marker)
        compact_arguments = workspace.compact(arguments)
        saved = workspace.compact(result) if result is not None else None
        host.write(folder / "request.json", compact_arguments)
        if saved is not None:
            host.write(folder / "response.json", saved)
            host.write(folder / "response.sha256", host.digest(saved).encode())
        host.write(marker, {"tool": tool, "state": actual_state,
                           "started_at": existing.get("started_at") or started_at or stamp(),
                           "updated_at": stamp(), "arguments_sha256": arguments_hash,
                           "request_sha256": host.digest(compact_arguments)})
    return str(marker)


def snapshot(directory):
    workspace = host.Workspace(directory)
    task = workspace.read("task.json")
    plan = workspace.read("feature-plan.json") if (workspace.path / "feature-plan.json").exists() else {"features": [], "solutions": []}
    disclosure = (workspace.path / "disclosure.txt").read_text() if (workspace.path / "disclosure.txt").exists() else ""
    events, records, metadata, assets = [], [], {}, {}
    issues = []

    def registered_images(values):
        images = []
        for image in values:
            digest = hashlib.sha256(workspace.decode_asset(image)).hexdigest()
            assets[digest] = workspace.local_file(image["host_file"])
            images.append({k: v for k, v in image.items() if k not in {"host_file", "data_base64"}} | {"src": "/assets/" + digest})
        return images
    for path in sorted((workspace.path / "calls").glob("*/call.json")):
        try:
            call = json.loads(path.read_text())
            request = workspace.read(str(path.parent.relative_to(workspace.path) / "request.json"))
            if call.get("request_sha256") and call["request_sha256"] != host.digest(request):
                raise ValueError("Saved request checksum mismatch")
            response_path = path.parent / "response.json"
            response = workspace.read(str(response_path.relative_to(workspace.path))) if response_path.exists() else None
            if response is not None:
                checksum = response_path.with_suffix(".sha256")
                if not checksum.exists() or checksum.read_text().strip() != host.digest(response):
                    raise ValueError("Saved response checksum mismatch")
            item = {**call, "id": path.parent.name, "request": request, "response": response,
                    "request_file": str(path.parent.relative_to(workspace.path) / "request.json"),
                    "response_file": str(response_path.relative_to(workspace.path))}
            if call["tool"] in {"compare_patent_by_id", "compare_patent_by_detail"} and request.get("patents") is not None:
                for index, single_request, single_response in renderer._parts_module.comparison_records(request, response):
                    state = "failed" if single_response and single_response.get("isError") else "succeeded" if single_response is not None else "running"
                    records.append({**item, "id": f'{item["id"]}-{index}', "request": single_request,
                                    "response": single_response, "state": state, "document_index": index})
            else:
                records.append(item)
        except (ValueError, KeyError, OSError) as exc:
            issues.append(f"{path.parent.name}: {exc}")
    records.sort(key=lambda r: (r.get("started_at", ""), r["id"]))
    latest = {}
    reviews = []
    for item in records:
        request, response = item["request"], item["response"] or {}
        tool = item["tool"]
        number = (response.get("patent") or {}).get("publication_number") or request.get("publication_number")
        stale = False
        if tool in {"compare_patent_by_id", "compare_patent_by_detail", "review_patent_comparison"}:
            stale = request.get("features") != plan["features"] or request.get("disclosure_text") != disclosure
        failure_file = workspace.path / "calls" / item["id"] / "failure.json"
        failure = json.loads(failure_file.read_text()).get("message") if item["state"] == "failed" and failure_file.exists() else None
        error = failure or ("\n".join(c.get("text", "") for c in response.get("content", []) if c.get("type") == "text") if item["state"] == "failed" else None)
        events.append({"id": item["id"], "tool": tool, "state": item["state"], "stale": stale,
                       "publication_number": number, "started_at": item.get("started_at"),
                       "query": request.get("query") or request.get("text") or ", ".join(request.get("publication_numbers", [])),
                       "status": response.get("status"), "feature": (request.get("comparison") or {}).get("feature"),
                       "total": response.get("total"), "patents": response.get("patents"),
                       "features": response.get("features"),
                       "materials": [{"publication_number": (m.get("source") or {}).get("publication_number"),
                                      "title": (m.get("source") or {}).get("title"),
                                      "images": len((m.get("visual_material") or {}).get("images", []))}
                                     for m in response.get("materials", [])],
                       "start": request.get("start", 0), "filter": request.get("filter"),
                       "error": error, "errors": response.get("errors", [])})
        for material in response.get("materials", []):
            source = material.get("source", {})
            pn = source.get("publication_number") or source.get("publication")
            if pn:
                metadata[pn] = source
        if not stale and tool == "review_patent_comparison" and item["state"] == "succeeded":
            reviews.append(item)
        if stale or not number:
            continue
        if tool in {"compare_patent_by_id", "compare_patent_by_detail"}:
            latest[number] = item
    review_documents = {}
    for review in reviews:
        matches = []
        for number, cc in latest.items():
            material = (cc["response"] or {}).get("material") or cc["request"]
            if renderer.Report.material_key(material) == renderer.Report.material_key(review["request"]):
                matches.append(number)
        if len(matches) == 1:
            review_documents[review["id"]] = matches[0]
        for event in events:
            if event["id"] == review["id"]:
                event["publication_number"] = matches[0] if len(matches) == 1 else None
                event["stale"] = len(matches) != 1
    docs, sources = [], []
    for number, item in latest.items():
        if item["state"] != "succeeded" or not item["response"]:
            docs.append({"publication_number": number, "title": metadata.get(number, {}).get("title", ""),
                         "comparisons": [], "images": [], "reviews": {}, "state": item["state"]})
            continue
        try:
            # Adapt deduplicated by-id material to the same host file representation.
            result = item["response"]
            if result.get("material"):
                result = {**result, "material": workspace.material(result)}
            response_file = workspace.path / "ui" / (item["id"] + ".json")
            host.write(response_file, result)
            request_file = item["request_file"]
            if "document_index" in item:
                single_request_file = workspace.path / "ui" / (item["id"] + "-request.json")
                host.write(single_request_file, item["request"])
                request_file = str(single_request_file.relative_to(workspace.path))
            spec = {"features_file": "feature-plan.json", "documents": [{
                "label": number, "request_file": request_file,
                "comparison_file": str(response_file.relative_to(workspace.path)),
                "reviews": [{"request_file": r["request_file"], "response_file": r["response_file"]}
                            for r in reviews if review_documents.get(r["id"]) == number],
            }]}
            report = renderer.Report({"title": task.get("title", "Novelty"), "language": task.get("language", "zh-CN")}, workspace.path, presentation=False)
            _, _, actual = report.comparison_data(spec, "comparison")
            doc = actual[0]
            images = registered_images(doc["images"].values())
            docs.append({"publication_number": number, "title": metadata.get(number, {}).get("title") or doc["title"],
                         "comparisons": list(doc["effective"].values()), "images": images,
                         "patent_text": doc["text"], "reviews": doc["reviews"],
                         "coverage": result.get("coverage"), "state": result.get("status")})
            sources.append({"publication_number": number, "request_file": item["request_file"],
                            "response_file": item["response_file"],
                            **({"document_index": item["document_index"]} if "document_index" in item else {})})
        except (ValueError, KeyError, OSError) as exc:
            issues.append(f"{number}: {exc}")
    ui_plan = workspace.read("ui-plan.json") if (workspace.path / "ui-plan.json").exists() else {}
    for number in ui_plan.get("publication_numbers", []):
        if not any(d["publication_number"] == number for d in docs):
            docs.append({"publication_number": number, "comparisons": [], "images": [], "reviews": {}, "state": "pending"})
    report_info = {"ready": False}
    data_file, html_file = workspace.path / "report-data.json", workspace.path / "report.html"
    if data_file.exists() and html_file.exists():
        try:
            data = json.loads(data_file.read_text())
            old = {d["publication_number"]: d["comparisons"] for d in data["documents"]}
            current = {d["publication_number"]: d["comparisons"] for d in docs}
            ready = bool(docs) and not issues and old == current and data["feature_plan"] == plan
            report_info = {"ready": ready, "status": data["report"]["status"],
                           "sha256": hashlib.sha256(html_file.read_bytes()).hexdigest() if ready else None}
        except (KeyError, ValueError):
            pass
    value = {"schema": "novelty.task.view.v1", "title": task.get("title", "Novelty"),
             "language": task.get("language", "zh-CN"), "features": plan["features"],
             "solutions": plan.get("solutions", []), "documents": docs, "events": events, "issues": issues,
             "progress": {"compared": sum(d["state"] == "complete" for d in docs),
                          "planned": len(ui_plan["publication_numbers"]) if ui_plan.get("publication_numbers") else None,
                          "reviews": sum(sum(r["status"] != "stale" for r in d["reviews"].values()) for d in docs),
                          "running": sum(e["state"] == "running" for e in events),
                          "failed": sum(e["state"] == "failed" for e in events)}, "report": report_info}
    return value, assets


def make_server(directory, frontend, port=0):
    workspace = host.Workspace(directory)
    page = Path(frontend).resolve() / "native-task-overview.html"
    if not page.is_file():
        raise ValueError("Build frontend with pnpm run build:dev first")
    cache = {}
    lock = threading.Lock()

    def current_snapshot():
        candidates = [workspace.path / name for name in ("task.json", "disclosure.txt", "feature-plan.json", "ui-plan.json", "report-data.json", "report.html")]
        candidates += list((workspace.path / "calls").glob("*/*.json"))
        candidates += list((workspace.path / "calls").glob("*/*.sha256"))
        candidates += list((workspace.path / "assets").glob("*"))
        signature = tuple((str(p), p.stat().st_mtime_ns, p.stat().st_size) for p in sorted(candidates) if p.is_file())
        with lock:
            if cache.get("signature") != signature:
                cache["snapshot"] = snapshot(workspace.path)
                cache["signature"] = signature
            return cache["snapshot"]

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            route = urlsplit(self.path).path
            try:
                value, images = current_snapshot()
                disposition = None
                if route in {"/", "/app.html"}:
                    data, mime = page.read_bytes(), "text/html; charset=utf-8"
                elif route == "/view.json":
                    data, mime = json.dumps(value, ensure_ascii=False).encode(), "application/json"
                elif route in {"/report.html", "/download"} and value["report"]["ready"]:
                    data, mime = (workspace.path / "report.html").read_bytes(), "text/html; charset=utf-8"
                    disposition = ("attachment" if route == "/download" else "inline") + '; filename="report.html"'
                elif route.startswith("/assets/") and route[8:] in images:
                    path = images[route[8:]]
                    data = path.read_bytes()
                    if hashlib.sha256(data).hexdigest() != route[8:]:
                        raise ValueError("Image changed")
                    mime = mimetypes.guess_type(path.name)[0] or "image/png"
                else:
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Content-Type", mime)
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "no-store")
                self.send_header("X-Content-Type-Options", "nosniff")
                if disposition:
                    self.send_header("Content-Disposition", disposition)
                self.end_headers()
                self.wfile.write(data)
            except (ValueError, OSError, KeyError):
                self.send_error(409, "Task files are unavailable or inconsistent")

        def log_message(self, *args):
            pass

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task-dir", required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    entry = commands.add_parser("record")
    entry.add_argument("--event", help="Host event JSON file, or - to read it directly from stdin")
    entry.add_argument("--tool", choices=sorted(host.TOOLS))
    entry.add_argument("--request")
    entry.add_argument("--response")
    entry.add_argument("--call-id")
    entry.add_argument("--started-at")
    view = commands.add_parser("build")
    view.add_argument("--output", required=True)
    serve = commands.add_parser("serve")
    serve.add_argument("--frontend-dir", required=True)
    serve.add_argument("--port", type=int, default=0)
    args = parser.parse_args(argv)
    if args.command == "record":
        if args.event:
            if any((args.tool, args.request, args.response, args.call_id, args.started_at)):
                entry.error("--event supplies the tool, request, response and call ID")
            event = json.load(sys.stdin) if args.event == "-" else json.loads(Path(args.event).read_text())
            if not isinstance(event, dict) or not {"tool", "request", "call_id"} <= event.keys() or not event["call_id"]:
                entry.error("Host event requires tool, request and call_id")
            saved = record_payload(args.task_dir, event["tool"], event["request"], event.get("response"),
                                   call_id=event["call_id"], started_at=event.get("started_at"))
        else:
            if not args.tool or not args.request:
                entry.error("Provide --event or both --tool and --request")
            saved = record(args.task_dir, args.tool, args.request, args.response,
                           call_id=args.call_id, started_at=args.started_at)
        print(json.dumps({"record": saved}))
    elif args.command == "build":
        value, _ = snapshot(args.task_dir)
        host.write(args.output, value)
        print(json.dumps({"file": str(Path(args.output).resolve()), "issues": value["issues"]}))
    else:
        server = make_server(args.task_dir, args.frontend_dir, args.port)
        print(json.dumps({"url": f"http://127.0.0.1:{server.server_port}/"}), flush=True)
        try:
            server.serve_forever()
        finally:
            server.server_close()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Host-side Skill handshake and verified managed installs. No model-facing ZIP data."""

import argparse
import asyncio
import base64
import fcntl
import hashlib
import io
import json
import os
import re
import shutil
import tempfile
import uuid
import zipfile
from pathlib import Path, PurePosixPath

IDENTITY_KEY = "novelty/skill"
POLICY_KEY = "novelty/skill_policy"
NOTICE_KEY = "novelty/skill_compatibility"
MANIFEST_URI = "novelty://skill/manifest"
PACKAGE_URI = "novelty://skill/package"
INSTALL_MANIFEST = ".skill-install.json"
MAX_PACKAGE_BYTES = 10 * 1024 * 1024
MAX_EXPANDED_BYTES = 30 * 1024 * 1024


def version(value):
    if not isinstance(value, str) or not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", value):
        raise ValueError("Skill version must use major.minor.patch")
    return tuple(map(int, value.split(".")))


def identity(directory=None):
    directory = Path(directory) if directory is not None else Path(__file__).resolve().parents[1]
    path = directory / "release.json"
    if not path.exists():
        return {"name": "novelty-search", "version": None}
    release = json.loads(path.read_text())
    return {"name": release["name"], "version": release["version"]}


# Pin the identity of the code loaded by this process, not a later on-disk update.
LOADED_IDENTITY = identity()


def assess(installed, policy):
    """Preflight also runs before returning a host cache hit."""
    result = {"installed_version": installed.get("version"), "latest_version": policy["version"],
              "minimum_version": policy["minimum_version"], "can_call": True,
              "manifest_uri": policy["manifest_uri"], "package_uri": policy["package_uri"]}
    if installed.get("name") != policy["name"]:
        return {**result, "status": "custom_skill"}
    try:
        current = version(installed.get("version"))
    except ValueError:
        return {**result, "status": "version_unknown"}
    if current < version(policy["minimum_version"]):
        return {**result, "status": "upgrade_required", "can_call": False}
    if current[0] > version(policy["version"])[0]:
        return {**result, "status": "unsupported_skill", "can_call": False}
    if current < version(policy["version"]):
        return {**result, "status": "update_available"}
    return {**result, "status": "current" if current == version(policy["version"]) else "server_older"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def files_in(directory):
    result = {}
    for path in directory.rglob("*"):
        relative = path.relative_to(directory)
        if "__pycache__" in relative.parts or path.suffix in {".pyc", ".pyo"}:
            continue
        if path.is_symlink():
            raise ValueError("Skill contains symlinks; automatic replacement refused")
        if path.is_file() and relative.as_posix() != INSTALL_MANIFEST:
            result[relative.as_posix()] = sha(path.read_bytes())
    return result


def verified_files(manifest, package):
    if manifest.get("schema") != "novelty.skill.distribution.v1" or manifest.get("name") != "novelty-search":
        raise ValueError("Not an official novelty-search distribution")
    version(manifest["version"])
    if len(package) > MAX_PACKAGE_BYTES or len(package) != manifest["package_bytes"] or sha(package) != manifest["package_sha256"]:
        raise ValueError("Skill package checksum/size mismatch")
    files = {}
    with zipfile.ZipFile(io.BytesIO(package)) as archive:
        if len(archive.infolist()) > 1000 or sum(info.file_size for info in archive.infolist()) > MAX_EXPANDED_BYTES:
            raise ValueError("Skill package exceeds extraction limits")
        for info in archive.infolist():
            path = PurePosixPath(info.filename)
            if (path.is_absolute() or ".." in path.parts or "\\" in info.filename
                    or path.as_posix() != info.filename or info.is_dir()
                    or any(p.startswith(".") for p in path.parts)
                    or (info.external_attr >> 16) & 0o170000 == 0o120000
                    or info.filename in files):
                raise ValueError("Unsafe/duplicate path in Skill package")
            data = archive.read(info)
            if sha(data) != manifest["files"].get(info.filename):
                raise ValueError("Skill file checksum mismatch")
            files[info.filename] = data
    if set(files) != set(manifest["files"]) or not {"SKILL.md", "release.json", "scripts/skill_update.py"} <= set(files):
        raise ValueError("Incomplete Skill package")
    release = json.loads(files["release.json"])
    if release.get("version") != manifest["version"] or release.get("name") != manifest["name"]:
        raise ValueError("Skill release identity mismatch")
    return files


def install(directory, manifest, package):
    """Only a clean managed install (or an empty new directory) can be replaced."""
    files = verified_files(manifest, package)
    target = Path(directory).expanduser().absolute()
    if target.is_symlink():
        raise ValueError("Skill directory is a symlink; update its managed source explicitly")
    target.parent.mkdir(parents=True, exist_ok=True)
    with (target.parent / f".{target.name}.upgrade.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if (target / "runtime-manifest.json").exists():
            raise ValueError("Task Skill snapshots are frozen; install outside the task and start a new snapshot")
        if target.exists() and any(target.iterdir()):
            record = target / INSTALL_MANIFEST
            if not record.is_file():
                raise ValueError("Unmanaged Skill; automatic overwrite refused. Install into a new empty directory or merge manually")
            installed = json.loads(record.read_text())
            if files_in(target) != installed["files"]:
                raise ValueError("Local Skill customizations detected; automatic overwrite refused")
            if version(installed["version"]) > version(manifest["version"]):
                raise ValueError("Automatic Skill downgrade refused")
            if installed["version"] == manifest["version"]:
                if installed["files"] != manifest["files"]:
                    raise ValueError("Published Skill changed without a version bump")
                return {"status": "already_current", "version": manifest["version"], "directory": str(target)}
        staged = Path(tempfile.mkdtemp(prefix=f".{target.name}.staging-", dir=target.parent))
        backup = None
        try:
            for name, data in files.items():
                path = staged / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            record = {"schema": "novelty.skill.install.v1", "name": manifest["name"],
                      "version": manifest["version"], "files": manifest["files"],
                      "package_sha256": manifest["package_sha256"]}
            (staged / INSTALL_MANIFEST).write_text(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
            if target.exists():
                backup = target.with_name(f"{target.name}.backup-{uuid.uuid4().hex[:10]}")
                os.replace(target, backup)
            try:
                os.replace(staged, target)
            except BaseException:
                if backup is not None:
                    os.replace(backup, target)
                raise
        finally:
            if staged.exists():
                shutil.rmtree(staged)
        return {"status": "skill_reload_required", "version": manifest["version"],
                "directory": str(target), "backup_directory": str(backup) if backup else None,
                "message": "完整 Skill 已安装。请宿主重新读取 SKILL.md 及当前流程配套文件，并重新启动客户端后继续；任务材料无需重跑。"}


async def read_manifest(client):
    contents = await client.read_resource(MANIFEST_URI)
    if len(contents) != 1 or not hasattr(contents[0], "text"):
        raise ValueError("Missing Skill distribution manifest")
    return json.loads(contents[0].text)


async def upgrade(client, directory, *, automatic=False):
    manifest = await read_manifest(client)
    old = identity(directory)
    # An automatic update is limited to a known official installation and same major.
    if automatic and (old.get("name") != manifest["name"] or version(old.get("version"))[0] != version(manifest["version"])[0]):
        raise ValueError("Cross-major or unknown Skill upgrades require explicit host migration")
    contents = await client.read_resource(PACKAGE_URI)
    if len(contents) != 1 or not hasattr(contents[0], "blob"):
        raise ValueError("Missing binary Skill package")
    package = base64.b64decode(contents[0].blob, validate=True)
    return install(directory, manifest, package)


async def preflight(client, policy, *, automatic=False, directory=None):
    directory = Path(directory) if directory is not None else Path(__file__).resolve().parents[1]
    installed = dict(LOADED_IDENTITY) if directory.resolve() == Path(__file__).resolve().parents[1] else identity(directory)
    if not policy:
        return installed, {"status": "server_version_unknown", "can_call": True}
    notice = assess(installed, policy)
    if automatic and notice["status"] in {"update_available", "upgrade_required"}:
        updated = await upgrade(client, directory, automatic=True)
        # Never advertise the new version while old Python code/instructions remain loaded.
        raise ValueError(json.dumps(updated, ensure_ascii=False))
    if not notice["can_call"]:
        raise ValueError(json.dumps({"skill_upgrade": notice}, ensure_ascii=False))
    return installed, notice


async def remote(args):
    from fastmcp import Client
    from fastmcp.client.transports import StreamableHttpTransport

    headers = {"Authorization": "Bearer " + os.environ["NOVELTY_MCP_TOKEN"]} if os.environ.get("NOVELTY_MCP_TOKEN") else {}
    async with Client(StreamableHttpTransport(args.url, headers=headers), timeout=120) as client:
        if args.command == "upgrade":
            result = await upgrade(client, args.skill_dir)
        else:
            manifest = await read_manifest(client)
            result = assess(identity(args.skill_dir), manifest)
    print(json.dumps(result, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True, help="由宿主配置的可信 MCP 地址")
    parser.add_argument("--skill-dir", default=str(Path(__file__).resolve().parents[1]))
    parser.add_argument("command", choices=["check", "upgrade"])
    asyncio.run(remote(parser.parse_args()))


if __name__ == "__main__":
    main()

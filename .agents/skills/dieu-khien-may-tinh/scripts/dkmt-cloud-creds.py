#!/usr/bin/env python3
"""Publish and fetch the encrypted credential bundle of dieu-khien-may-tinh 4.2.

  push    encrypt ~/.dkmt/devices.json + dkmt-devtunnels.json (GWSC1) and store the result in a file
          and/or on Google Drive
  pull    download, decrypt and write those files on another machine
  status  show what is configured on this machine

The key comes from DKMT_MASTER_KEY (separate from TL_MASTER_KEY unless DKMT_ALLOW_TL_MASTER_KEY=1 is set).
The Drive file is readable by link, so keep both the fileId out of public Git repos and DKMT_MASTER_KEY
random and private. Output never contains the key, tokens, secrets, UUIDs or tunnel addresses.

Exit codes: 0 done, 2 configuration or refused, 10 network or upload failure.
Standard library only (Python 3.10+). Format, validation and proxy handling are shared with dc-router.py.
"""

from __future__ import annotations

import argparse
import base64
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True  # keep the skill directory clean
_spec = importlib.util.spec_from_file_location("dc_router", Path(__file__).resolve().with_name("dc-router.py"))
dc = importlib.util.module_from_spec(_spec)
sys.modules["dc_router"] = dc
_spec.loader.exec_module(dc)

ConfigError = dc.IdentityConfigError
ENC_NAME = "dkmt_creds.enc"
MIN_KEY_LENGTH = 32
MIN_KEY_CHARS = 10  # different ones: 32 random hex digits have fewer about once in 10,000
UPLOAD_TIMEOUT = 40.0


class UploadError(Exception):
    """Drive could not be updated."""


def read_json(path: Path) -> dict[str, Any]:
    """Object stored in `path`, or {} when there is none."""
    try:
        doc = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}
    return doc if isinstance(doc, dict) else {}


def sync_path() -> Path:
    return dc._config_dir() / "dkmt-cloud-sync.json"


def state_path() -> Path:
    return dc._config_dir() / "dkmt-cloud-state.json"


def configured_file_id(explicit: str | None) -> str:
    raw = explicit or read_json(sync_path()).get("gdriveFileId") or dc.read_cloud_pointer().get("gdriveFileId")
    return dc.check_drive_id(str(raw)) if raw else ""


def default_host_state() -> Path:
    base = os.environ.get("DKMT_STATE_DIR", "").strip()
    primary = (Path(base).expanduser() if base else dc._home() / ".dkmt") / "dkmt-host-state.json"
    if base or primary.is_file():
        return primary
    return dc._home() / ".gemini" / "config" / "dkmt-host-state.json"


# -- push ------------------------------------------------------------------------------------------------


def token_expiry(token: str) -> float:
    """`exp` of a JWT, 0 when unreadable."""
    try:
        body = token.split(".")[1]
        exp = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))["exp"]
        return float(exp)
    except (IndexError, KeyError, TypeError, ValueError):
        return 0.0


def merge_fresher_token(entries: dict[str, Any], url: str, token: str) -> None:
    for entry in entries.values():
        same = isinstance(entry, dict) and url and str(entry.get("url") or "").rstrip("/") == url.rstrip("/")
        if same and token_expiry(token) > token_expiry(str(entry.get("token") or "")):
            entry["token"] = token


def published_bundle(file_id: str, key: str) -> Any:
    """Bundle currently on Drive, or None when it cannot be read with this key."""
    try:
        blob = dc.fetch_cloud_bundle_bytes(dc.drive_download_url(file_id))
        return dc.parse_cloud_bundle(dc.gwsc1_decrypt(blob, key))
    except (dc.CloudUnavailable, ConfigError):
        return None


def build_bundle(args: argparse.Namespace, key: str, file_id: str) -> tuple[dict[str, Any], bytes]:
    config_dir = dc._config_dir()
    tunnels_file, devices_file = config_dir / "dkmt-devtunnels.json", config_dir / "devices.json"
    if not tunnels_file.is_file():
        raise ConfigError("dkmt-devtunnels.json not found in the config directory")
    tunnels = dc._load_json_source(tunnels_file, config_label="tunnels config", check_devices_case_dups=True)
    if not isinstance(tunnels, dict) or not isinstance(tunnels.get("devices"), dict) or not tunnels["devices"]:
        raise ConfigError("dkmt-devtunnels.json lists no devices")
    devices = dc._load_json_source(devices_file, config_label="devices config") if devices_file.is_file() else None

    host = read_json(Path(args.host_state).expanduser() if args.host_state else default_host_state())
    merge_fresher_token(tunnels["devices"], str(host.get("url") or ""), str(host.get("connectToken") or ""))
    previous = dc._used_cloud_rev() or 0
    # Keep fresher tokens from any readable bundle that is not behind this host's recorded revision.
    published = published_bundle(file_id, key) if file_id else None
    if published and published.rev < previous:
        published = None  # an old copy: its tokens may have been taken back since
    if published:
        previous = published.rev
        for entry in published.tunnels.values():
            merge_fresher_token(tunnels["devices"], entry["url"], entry["token"])

    doc = {
        "schema": 1,
        # Strictly above `previous` and at least the current Unix second.
        "rev": max(previous + 1, int(time.time())),
        "updatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "devices": devices,
        "tunnels": tunnels,
    }
    if devices is None:
        del doc["devices"]
    plain = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    dc.parse_cloud_bundle(plain)  # exactly what the readers will accept
    blob = dc.gwsc1_encrypt(plain, key)
    if len(blob) > dc.CLOUD_MAX_BYTES or dc.gwsc1_decrypt(blob, key) != plain:
        raise ConfigError("The encrypted bundle failed its own verification")
    return doc, blob


def run_tool(cmd: list[str], cwd: str | None = None) -> str:
    """Standard output of an external CLI, which never sees the master key."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("DKMT_") and k.upper() != "TL_MASTER_KEY"}
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        done = subprocess.run(
            cmd,
            cwd=cwd,
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=UPLOAD_TIMEOUT,
            creationflags=flags,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise UploadError(f"{Path(cmd[0]).stem} failed: {type(exc).__name__}") from exc
    if done.returncode != 0:
        raise UploadError(f"{Path(cmd[0]).stem} failed with exit code {done.returncode}")
    return done.stdout.decode("utf-8", errors="replace")


def gws(*args: str, params: dict[str, Any], body: dict[str, Any] | None = None, blob: bytes | None = None) -> dict:
    # npm installs gws, gws.cmd and gws.ps1 side by side; only the .cmd can be started on Windows.
    exe = (shutil.which("gws.cmd") if os.name == "nt" else None) or shutil.which("gws")
    if not exe:
        raise UploadError("gws CLI not found")
    cmd = [exe, "drive", *args, "--params", json.dumps(params, separators=(",", ":"))]
    if body is not None:
        cmd += ["--json", json.dumps(body, separators=(",", ":"))]
    with tempfile.TemporaryDirectory(prefix="dkmt-cloud-") as tmp:
        if blob is not None:
            # gws accepts only a relative file name inside its working directory.
            (Path(tmp) / ENC_NAME).write_bytes(blob)
            cmd += ["--upload", ENC_NAME, "--upload-content-type", "application/octet-stream"]
        out = run_tool([*cmd, "--format", "json"], cwd=tmp)
    try:
        return json.JSONDecoder().raw_decode(out[out.index("{") :])[0]
    except ValueError as exc:
        raise UploadError("gws returned no JSON") from exc


def gcloud_update(file_id: str, blob: bytes) -> None:
    exe = (shutil.which("gcloud.cmd") if os.name == "nt" else None) or shutil.which("gcloud")
    if not exe:
        raise UploadError("gcloud CLI not found")
    token = run_tool([exe, "auth", "print-access-token"]).strip()
    url = f"https://www.googleapis.com/upload/drive/v3/files/{file_id}?uploadType=media&supportsAllDrives=true"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/octet-stream"}
    try:
        status, _, _ = dc._http_request("PATCH", url, headers, blob, connect_timeout=8.0, read_timeout=UPLOAD_TIMEOUT)
    except Exception as exc:  # noqa: BLE001 - the message could quote the request
        raise UploadError(f"Drive upload failed: {type(exc).__name__}") from exc
    if status != 200:
        raise UploadError(f"Drive upload failed: HTTP {status}")


def save_sync(file_id: str, enabled: bool, held: tuple = ()) -> None:
    dc.write_private_json(sync_path(), {"version": 1, "enabled": enabled, "gdriveFileId": file_id}, held)


def upload(args: argparse.Namespace, file_id: str, blob: bytes) -> str:
    shared = {"supportsAllDrives": True}
    if not file_id:
        if args.via == "gcloud":
            raise ConfigError("--init needs the gws CLI")
        body: dict[str, Any] = {"name": ENC_NAME}
        if args.folder_id:
            body["parents"] = [dc.check_drive_id(args.folder_id)]
        created = gws("files", "create", params=shared, body=body, blob=blob)
        file_id = dc.check_drive_id(str(created.get("id") or ""))
        # Saved at once: if the next step fails, a second run updates this file, not a new one.
        if not any(dc.is_inside_git_repo(p) for p in (dc._config_dir(), sync_path())): save_sync(file_id, True)
    else:
        try:
            if args.via == "gcloud":
                raise UploadError("gws skipped")
            gws("files", "update", params={"fileId": file_id, **shared}, blob=blob)
        except UploadError:
            if args.via == "gws":
                raise
            gcloud_update(file_id, blob)
    if args.init:
        reader = {"type": "anyone", "role": "reader"}
        gws("permissions", "create", params={"fileId": file_id, **shared}, body=reader)
    return file_id


def cmd_push(args: argparse.Namespace) -> dict[str, Any]:
    key = dc.master_key()
    # Anybody with the link can try keys on the file. A text that repeats itself is found in its own double.
    if len(key) < MIN_KEY_LENGTH or len(set(key)) < MIN_KEY_CHARS or key in (key + key)[1:-1]:
        raise ConfigError(f"DKMT_MASTER_KEY must have at least {MIN_KEY_LENGTH} characters, {MIN_KEY_CHARS} different ones, and not repeat itself. Make one with: python -c \"import secrets; print(secrets.token_hex(32))\"")
    # A plain --out-enc run stays offline unless Drive was asked for.
    offline = args.out_enc and not (args.file_id or args.init)
    file_id = "" if offline else configured_file_id(args.file_id)
    if not args.out_enc and not file_id and not args.init:
        raise ConfigError("Nowhere to push: use --init, --file-id or --out-enc")
    doc, blob = build_bundle(args, key, file_id)
    if args.out_enc:
        out = Path(args.out_enc).expanduser(); out.parent.mkdir(parents=True, exist_ok=True); tmp = out.with_name(f".{out.name}.tmp-{os.getpid()}")
        try: tmp.write_bytes(blob); os.replace(tmp, out)
        finally: tmp.unlink(missing_ok=True)
    state = {"rev": doc["rev"], "updatedAt": doc["updatedAt"]}
    if file_id or args.init:
        sp, sy, slock = state_path(), sync_path(), state_path().with_name("dkmt-cloud-state.json.lock")
        if any(dc.is_inside_git_repo(p) for p in (dc._config_dir(), sy, sp)): raise ConfigError("Refusing to write cloud state inside a Git repository")
        file_id = upload(args, file_id, blob); state["gdriveFileId"] = file_id
        try:
            sp.parent.mkdir(parents=True, exist_ok=True); scode = dc._acquire_lock(slock, 5.0)
            try:
                if not dc._owns_lock(slock, scode): raise OSError("config lock lost, nothing written")
                write_sp = (used := dc._used_cloud_rev()) is None or doc["rev"] >= used
                os0, oy0 = (dc._snap_existing(sp) if write_sp else None, dc._snap_existing(sy))
                undo: list[tuple[Path, bytes | None]] = []
                try:
                    if write_sp: undo.append((sp, os0)); dc.write_private_json(sp, state, (slock, scode))
                    en = args.init or read_json(sy).get("enabled", True) is True
                    undo.append((sy, oy0)); save_sync(file_id, en, (slock, scode))
                    if args.write_pointer: (dc.SKILL_DIR / "references" / "cloud-bundle.json").write_text(json.dumps({"version": 1, "gdriveFileId": file_id}) + "\n", encoding="utf-8", newline="\n")
                except OSError:
                    for p, old in reversed(undo): dc._restore_bytes(p, old, (slock, scode))
                    raise
            finally: dc._release_lock(slock, scode)
        except OSError as exc: raise ConfigError(f"cannot commit cloud state: {type(exc).__name__}") from exc
    devices = sorted(doc["tunnels"]["devices"])
    return {"ok": True, "rev": doc["rev"], "bytes": len(blob), "fileId": file_id or None, "devices": devices}


# -- pull and status ---------------------------------------------------------------------------------------


def cmd_pull(args: argparse.Namespace) -> dict[str, Any]:
    config_dir = dc._config_dir()
    # An existing file may be a link that leads somewhere else, so the targets are checked as well.
    names = ("devices.json", "dkmt-devtunnels.json", "dkmt-cloud-state.json")
    if any(dc.is_inside_git_repo(p) for p in (config_dir, *(config_dir / n for n in names))):
        raise ConfigError("Refusing to write decrypted credentials inside a Git repository")
    key = dc.master_key()
    if not key:
        raise ConfigError("DKMT_MASTER_KEY is required")
    if args.enc_file:
        source: str | Path = Path(args.enc_file).expanduser()
    elif args.url:
        source = dc.check_cloud_url(args.url)
    elif args.file_id:
        source = dc.drive_download_url(args.file_id)
    else:
        located = dc.locate_cloud_bundle()
        if located is None:
            raise ConfigError("No cloud bundle configured: use --enc-file, --url or --file-id")
        source = located[0]
    bundle = dc.parse_cloud_bundle(dc.gwsc1_decrypt(dc.fetch_cloud_bundle_bytes(source), key))
    try:
        dc.materialize_cloud_bundle(bundle, overwrite=True, allow_older=bool(args.allow_older))
    except OSError as exc:
        raise ConfigError(f"cannot commit cloud bundle: {type(exc).__name__}") from exc
    devices = sorted(entry["alias"] for entry in bundle.tunnels.values())
    return {"ok": True, "rev": bundle.rev, "updatedAt": bundle.updated_at, "devices": devices}


def cmd_status(_args: argparse.Namespace) -> dict[str, Any]:
    state = read_json(state_path())
    out = {
        "ok": True,
        "hasMasterKey": bool(dc.master_key()),
        "syncEnabled": read_json(sync_path()).get("enabled") is True,
        "source": None,
        "rev": state.get("rev"),
        "updatedAt": state.get("updatedAt"),
    }
    try:
        located = dc.locate_cloud_bundle()
        out["source"] = located[1] if located else None
    except ConfigError as exc:
        out.update(ok=False, error=str(exc))
    return out


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Encrypted cloud credential bundle for dieu-khien-may-tinh 4.2")
    sub = parser.add_subparsers(dest="command", required=True)

    push = sub.add_parser("push", help="Encrypt the local configuration and publish it")
    push.add_argument("--host-state", help="Path to dkmt-host-state.json")
    push.add_argument("--out-enc", help="Write the encrypted bundle to this file")
    push.add_argument("--file-id", help="Google Drive file to update")
    push.add_argument("--folder-id", help="Google Drive folder for a new file")
    push.add_argument("--init", action="store_true", help="Create the Drive file and share it by link (read-only)")
    push.add_argument("--write-pointer", action="store_true", help="Write references/cloud-bundle.json")
    push.add_argument("--via", choices=["auto", "gws", "gcloud"], default="auto")
    push.add_argument("--quiet", action="store_true")
    push.set_defaults(run=cmd_push)

    pull = sub.add_parser("pull", help="Fetch the bundle and write the configuration files")
    source = pull.add_mutually_exclusive_group()
    source.add_argument("--enc-file")
    source.add_argument("--url")
    source.add_argument("--file-id")
    pull.add_argument("--allow-older", action="store_true", help="Accept a revision older than the one this computer has used")
    pull.set_defaults(run=cmd_pull)

    status = sub.add_parser("status", help="Show the local cloud configuration")
    status.set_defaults(run=cmd_status)
    for p in (push, pull, status):
        p.add_argument("--config-dir", help="Instead of DKMT_CONFIG_DIR or ~/.dkmt")
        p.add_argument("--json", action="store_true", help="JSON output (the default format)")
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    if args.config_dir:
        os.environ["DKMT_CONFIG_DIR"] = str(Path(args.config_dir).expanduser())
    try:
        dc._APP = dc.load_app_config()
        result = args.run(args)
    except ConfigError as exc:
        code, message = dc.EXIT_IDENTITY_ERROR, str(exc)
    except (dc.CloudUnavailable, UploadError, OSError) as exc:
        code = dc.EXIT_TRANSPORT_ERROR
        message = f"file access failed: {type(exc).__name__}" if isinstance(exc, OSError) else str(exc)
    else:
        if not getattr(args, "quiet", False):
            print(json.dumps(result, ensure_ascii=False, indent=2))
        return dc.EXIT_OK if result["ok"] else dc.EXIT_IDENTITY_ERROR
    print(f"Error: {dc._sanitize_reason(message, dc._collect_secrets())}", file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())

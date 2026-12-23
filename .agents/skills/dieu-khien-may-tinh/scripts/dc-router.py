#!/usr/bin/env python3
"""Unified routing CLI for dieu-khien-may-tinh 4.1.

Routes Desktop Commander-compatible tool calls with priority:
  1. Microsoft devtunnel MCP HTTP bridge (direct)
  2. Remote Desktop Commander fallback (direct HTTP endpoint if configured,
     or structured exit code 20 with fallback_required=true)

Standard library only (Python 3.10+).
"""

from __future__ import annotations

import argparse
import base64
import concurrent.futures
import http.client
import ipaddress
import json
import os
import re
import shutil
import socket
import ssl
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
DEFAULT_HOME_DEVICES = Path.home() / ".gemini" / "config" / "dkmt-devices.json"
ALT_HOME_TUNNELS = Path.home() / ".dkmt" / "dkmt-devtunnels.json"
DEFAULT_HOME_TUNNELS = Path.home() / ".gemini" / "config" / "dkmt-devtunnels.json"

EXIT_OK = 0
EXIT_TOOL_ERROR = 1
EXIT_IDENTITY_ERROR = 2
EXIT_WRONG_PC = 3
EXIT_OUTCOME_UNKNOWN = 4
EXIT_TRANSPORT_ERROR = 10
EXIT_FALLBACK_REQUIRED = 20

DEFAULT_READ_TIMEOUT = 65.0
MAX_RESPONSE_BYTES = 16 * 1024 * 1024
MAX_PROXY_HEADER_BYTES = 64 * 1024

PRE_EXEC_HTTP_STATUSES = {401, 403, 404, 405, 407, 429}
CLIENT_REQ_HTTP_STATUSES = {400, 413, 415}
AMBIGUOUS_HTTP_STATUSES = {408, 500, 502, 503, 504}

READ_ONLY_TOOLS = {
    "list_devices",
    "get_config",
    "list_directory",
    "read_file",
    "read_multiple_files",
    "get_file_info",
    "list_sessions",
    "list_processes",
    "list_searches",
    "get_usage_stats",
    "get_recent_tool_calls",
}


class IdentityConfigError(Exception):
    """Raised for configuration, validation, or target-identity errors."""


class NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Refuse all HTTP redirects so auth headers are never forwarded."""

    def redirect_request(self, req: Any, fp: Any, code: int, msg: str, headers: Any, newurl: str) -> None:
        raise http.client.HTTPException(f"redirect_rejected_http_{code}")


class _PairsDict(dict):
    """dict subclass preserving raw JSON key list for duplicate detection."""

    def __init__(self, pairs: list[tuple[str, Any]]) -> None:
        super().__init__()
        self._raw_keys: list[str] = []
        for k, v in pairs:
            self._raw_keys.append(k)
            if k in self:
                raise IdentityConfigError("Duplicate key in JSON config")
            self[k] = v


def _has_control_chars(value: str) -> bool:
    return any(ord(ch) < 32 or ord(ch) == 127 for ch in value)


def _assert_no_control_chars(value: str, label: str) -> None:
    if value and _has_control_chars(value):
        raise IdentityConfigError(f"Control character forbidden in {label}")


def _is_header_safe_ascii(value: str) -> bool:
    return all(0x20 <= ord(ch) <= 0x7E for ch in value)


def _assert_header_safe_ascii(value: str, label: str) -> None:
    if value and not _is_header_safe_ascii(value):
        raise IdentityConfigError(f"Invalid non-ASCII or control character in {label}")


def _is_loopback_host(hostname: str | None) -> bool:
    if not hostname:
        return False
    h = hostname.strip().strip("[]").lower()
    if h == "localhost":
        return True
    try:
        return ipaddress.ip_address(h).is_loopback
    except ValueError:
        return False


def _validate_endpoint_url(url: str, label: str) -> str:
    if not url:
        return ""
    _assert_header_safe_ascii(url, label)
    try:
        parsed = urllib.parse.urlparse(url)
        _ = parsed.port
    except ValueError as exc:
        raise IdentityConfigError(f"Invalid {label} URL port") from exc
    except Exception as exc:
        raise IdentityConfigError(f"Invalid {label} URL") from exc
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise IdentityConfigError(f"Invalid {label} URL scheme or host")
    if parsed.scheme == "http" and not _is_loopback_host(parsed.hostname):
        raise IdentityConfigError(f"Remote {label} must use https://")
    return url.rstrip("/")


def _parse_proxy_url_safe(proxy_url: str) -> tuple[str, str, int, str | None, str | None]:
    """Safely parse proxy URL without ever leaking URL/credentials in exceptions."""
    _assert_header_safe_ascii(proxy_url, "proxy URL")
    candidate = proxy_url if "://" in proxy_url else f"http://{proxy_url}"
    try:
        parsed = urllib.parse.urlparse(candidate)
        port = parsed.port or (443 if parsed.scheme == "https" else 80)
    except ValueError as exc:
        raise IdentityConfigError("Invalid proxy URL configuration") from exc
    except Exception as exc:
        raise IdentityConfigError("Invalid proxy URL configuration") from exc
    if parsed.scheme != "http" or not parsed.hostname:
        raise IdentityConfigError("Unsupported proxy scheme or missing host")
    return parsed.scheme, parsed.hostname, int(port), parsed.username, parsed.password


def _validate_proxy_for_url(url: str) -> None:
    if not url:
        return
    parsed = urllib.parse.urlparse(url)
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    proxy_url = _get_proxy_url(parsed, port)
    if proxy_url:
        _parse_proxy_url_safe(proxy_url)


def _looks_like_non_path_config(value: str) -> bool:
    """Return True if a string looks like inline JSON/secret/quoted text rather than a path."""
    if value.startswith("\ufeff"):
        return True
    if any(ch in value for ch in ("\r", "\n", "\x00", "{", "}", "[", "]", '"', "'")):
        return True
    raw = value.strip()
    if not raw:
        return True
    if "://" in raw:
        return True
    # Colon other than Windows drive prefix (e.g. C:\ or C:/) suggests inline key:value
    if re.search(r"(?<!^[A-Za-z]):(?![\\/])", raw):
        return True
    return False


def _parse_json_strict(text: str, *, config_label: str, check_devices_case_dups: bool = False) -> Any:
    try:
        data = json.loads(text, object_pairs_hook=_PairsDict)
    except IdentityConfigError:
        raise IdentityConfigError(f"Duplicate key in {config_label}")
    except json.JSONDecodeError as exc:
        raise IdentityConfigError(f"Invalid JSON syntax in {config_label}") from exc

    if check_devices_case_dups and isinstance(data, dict) and "devices" in data:
        raw_devices = data["devices"]
        if isinstance(raw_devices, _PairsDict):
            seen_lower: set[str] = set()
            for key in raw_devices._raw_keys:
                norm = str(key).strip().lower()
                if not norm:
                    raise IdentityConfigError(f"Empty device alias in {config_label}")
                if norm in seen_lower:
                    raise IdentityConfigError(f"Duplicate device alias (case-insensitive) in {config_label}")
                seen_lower.add(norm)
    return data


def _load_json_source(
    value: str | Path,
    *,
    config_label: str = "config",
    check_devices_case_dups: bool = False,
) -> Any:
    if isinstance(value, Path):
        try:
            text = value.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as exc:
            raise IdentityConfigError(f"Config file not found or unreadable ({config_label})") from exc
        return _parse_json_strict(text, config_label=config_label, check_devices_case_dups=check_devices_case_dups)

    if value.startswith("\ufeff"):
        raise IdentityConfigError(f"Invalid JSON syntax in {config_label}")

    raw = value.strip()
    if raw.startswith("{") or raw.startswith("["):
        return _parse_json_strict(raw, config_label=config_label, check_devices_case_dups=check_devices_case_dups)

    if _looks_like_non_path_config(value):
        raise IdentityConfigError(f"Invalid JSON syntax in {config_label}")

    path = Path(raw).expanduser()
    try:
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        raise IdentityConfigError(f"Config file not found or unreadable ({config_label})") from exc
    return _parse_json_strict(text, config_label=config_label, check_devices_case_dups=check_devices_case_dups)


def _mask_url(url: str) -> str:
    if not url:
        return ""
    try:
        parsed = urllib.parse.urlparse(url)
        host = parsed.hostname or ""
        if len(host) <= 12:
            masked_host = "***"
        else:
            masked_host = f"{host[:4]}***{host[-12:]}"
        return f"{parsed.scheme}://{masked_host}"
    except Exception:
        return "***"


def _append_url_and_host(items: list[str], raw_url: str) -> None:
    val = str(raw_url or "").strip()
    if not val:
        return
    items.append(val)
    try:
        parsed = urllib.parse.urlparse(val)
        host = (parsed.hostname or "").strip()
        if host and not _is_loopback_host(host):
            items.append(host)
    except Exception:
        pass


def _collect_secrets(
    devices: list[dict[str, str]] | None = None,
    tunnels: dict[str, dict[str, str]] | None = None,
    global_fb_url: str = "",
    global_fb_token: str = "",
) -> list[str]:
    items: list[str] = []
    if global_fb_token:
        items.append(global_fb_token)
    _append_url_and_host(items, global_fb_url)
    if devices:
        for d in devices:
            did = str(d.get("deviceId") or "").strip()
            if did:
                items.append(did)
    if tunnels:
        for t in tunnels.values():
            for field in ("token", "localSecret", "fallbackMcpToken"):
                val = str(t.get(field) or "").strip()
                if val:
                    items.append(val)
            for url_field in ("url", "fallbackMcpUrl"):
                _append_url_and_host(items, str(t.get(url_field) or ""))
    # Deduplicate and sort longest-first
    return sorted({s for s in items if len(s) >= 4}, key=len, reverse=True)


def _sanitize_reason(reason: str, secrets: list[str] | None = None) -> str:
    text = (reason or "").replace("\r", " ").replace("\n", " ").strip()
    if secrets:
        for sec in sorted({s for s in secrets if s and len(s) >= 4}, key=len, reverse=True):
            text = text.replace(sec, "[REDACTED]")
    if len(text) > 300:
        text = text[:297] + "..."
    return text


def _sanitize_obj(obj: Any, secrets: list[str] | None = None) -> Any:
    if isinstance(obj, str):
        return _sanitize_reason(obj, secrets)
    if isinstance(obj, list):
        return [_sanitize_obj(item, secrets) for item in obj]
    if isinstance(obj, dict):
        return {str(k): _sanitize_obj(v, secrets) for k, v in obj.items()}
    return obj


def load_devices(devices_file: str | None = None) -> tuple[list[dict[str, str]], bool]:
    """Return (devices_list, has_devices_source)."""
    sources: list[str | Path] = []
    if devices_file:
        sources.append(Path(devices_file).expanduser())
    elif os.environ.get("DKMT_DEVICES_JSON"):
        sources.append(os.environ["DKMT_DEVICES_JSON"])
    else:
        skill_devices = SKILL_DIR / "references" / "devices.json"
        if skill_devices.is_file():
            sources.append(skill_devices)
        if DEFAULT_HOME_DEVICES.is_file():
            sources.append(DEFAULT_HOME_DEVICES)

    if not sources:
        return [], False

    raw = _load_json_source(sources[0], config_label="devices config")
    items: list[Any]
    if isinstance(raw, list):
        items = raw
    elif isinstance(raw, dict) and isinstance(raw.get("devices"), list):
        items = raw["devices"]
    else:
        raise IdentityConfigError("Invalid devices JSON format")

    devices: list[dict[str, str]] = []
    seen_alias: set[str] = set()
    seen_name: set[str] = set()
    seen_id: set[str] = set()

    for entry in items:
        if not isinstance(entry, dict):
            raise IdentityConfigError("Invalid device entry")
        alias = str(entry.get("alias") or "").strip()
        name = str(entry.get("name") or "").strip()
        device_id = str(entry.get("deviceId") or "").strip()
        if not alias or not name or not device_id:
            raise IdentityConfigError("Device entry missing alias, name, or deviceId")
        _assert_no_control_chars(alias, "device alias")
        _assert_no_control_chars(name, "device name")
        _assert_no_control_chars(device_id, "deviceId")
        ak, nk, ik = alias.lower(), name.lower(), device_id.lower()
        if ak in seen_alias or nk in seen_name or ik in seen_id:
            raise IdentityConfigError("Duplicate alias, name, or deviceId in devices config")
        seen_alias.add(ak)
        seen_name.add(nk)
        seen_id.add(ik)
        devices.append({"alias": alias, "name": name, "deviceId": device_id})

    return devices, True


def load_tunnels(
    tunnels_file: str | None = None,
    known_devices: list[dict[str, str]] | None = None,
) -> tuple[dict[str, dict[str, str]], str, str]:
    """Return (by_alias_lower, global_fallback_url, global_fallback_token)."""
    data: Any = {}
    source_file_path: str = ""
    if tunnels_file:
        p_tf = Path(tunnels_file).expanduser()
        data = _load_json_source(
            p_tf,
            config_label="tunnels config",
            check_devices_case_dups=True,
        )
        if p_tf.is_file():
            source_file_path = str(p_tf.resolve())
    elif os.environ.get("DKMT_TUNNELS_JSON"):
        raw_env_tun = os.environ["DKMT_TUNNELS_JSON"]
        data = _load_json_source(
            raw_env_tun,
            config_label="tunnels config",
            check_devices_case_dups=True,
        )
        if not _looks_like_non_path_config(raw_env_tun):
            p_env = Path(raw_env_tun).expanduser()
            if p_env.is_file():
                source_file_path = str(p_env.resolve())
    elif ALT_HOME_TUNNELS.is_file():
        data = _load_json_source(
            ALT_HOME_TUNNELS,
            config_label="tunnels config",
            check_devices_case_dups=True,
        )
        source_file_path = str(ALT_HOME_TUNNELS.resolve())
    elif DEFAULT_HOME_TUNNELS.is_file():
        data = _load_json_source(
            DEFAULT_HOME_TUNNELS,
            config_label="tunnels config",
            check_devices_case_dups=True,
        )
        source_file_path = str(DEFAULT_HOME_TUNNELS.resolve())

    if data is None:
        data = {}
    if not isinstance(data, dict):
        raise IdentityConfigError("Invalid tunnels JSON format")

    global_fallback_url = _validate_endpoint_url(
        str(data.get("fallbackMcpUrl") or "").strip(), "fallbackMcpUrl"
    )
    global_fallback_token = str(data.get("fallbackMcpToken") or "").strip()
    _assert_header_safe_ascii(global_fallback_token, "fallbackMcpToken")

    if "devices" in data and data["devices"] is not None and not isinstance(data["devices"], dict):
        raise IdentityConfigError("Invalid tunnels JSON format")
    raw_devices = data.get("devices") if isinstance(data.get("devices"), dict) else {}

    by_alias: dict[str, dict[str, str]] = {}
    for key, val in raw_devices.items():
        alias = str(key).strip()
        if not alias:
            raise IdentityConfigError("Empty device alias in tunnels config")
        if not isinstance(val, dict):
            raise IdentityConfigError("Invalid tunnel entry in tunnels config")
        alias_l = alias.lower()
        if alias_l in by_alias:
            raise IdentityConfigError("Duplicate device alias (case-insensitive) in tunnels config")

        t_name = str(val.get("name") or "").strip()
        t_url = _validate_endpoint_url(str(val.get("url") or "").strip(), "tunnel url")
        t_token = str(val.get("token") or "").strip()
        t_secret = str(val.get("localSecret") or "").strip()
        t_fb_url = _validate_endpoint_url(str(val.get("fallbackMcpUrl") or "").strip(), "device fallbackMcpUrl")
        t_fb_tok = str(val.get("fallbackMcpToken") or "").strip()
        t_tid = str(val.get("tunnelId") or "").strip()
        _assert_no_control_chars(t_name, "tunnel device name")
        _assert_header_safe_ascii(t_token, "tunnel token")
        _assert_header_safe_ascii(t_secret, "localSecret")
        _assert_header_safe_ascii(t_fb_tok, "device fallbackMcpToken")
        _assert_no_control_chars(t_tid, "tunnelId")

        by_alias[alias_l] = {
            "alias": alias,
            "name": t_name,
            "url": t_url,
            "token": t_token,
            "localSecret": t_secret,
            "fallbackMcpUrl": t_fb_url,
            "fallbackMcpToken": t_fb_tok,
            "tunnelId": t_tid,
            "_sourceFile": source_file_path,
        }

    # Merge env vars DKMT_<ALIAS>_URL / _TOKEN / _SECRET / _NAME
    aliases_to_check = set(by_alias.keys())
    if known_devices:
        for d in known_devices:
            aliases_to_check.add(d["alias"].lower())
    for env_key in os.environ:
        for suffix in ("_URL", "_NAME"):
            if env_key.startswith("DKMT_") and env_key.endswith(suffix):
                mid = env_key[len("DKMT_") : -len(suffix)]
                if mid and mid.lower() not in {"fallback_mcp", "tunnels", "devices"}:
                    aliases_to_check.add(mid.lower())

    for alias_l in aliases_to_check:
        env_prefix = f"DKMT_{alias_l.upper()}_"
        env_url_raw = os.environ.get(env_prefix + "URL", "").strip()
        env_tok = os.environ.get(env_prefix + "TOKEN", "").strip()
        env_sec = os.environ.get(env_prefix + "SECRET", "").strip()
        env_name = os.environ.get(env_prefix + "NAME", "").strip()
        if env_url_raw or env_tok or env_sec or env_name:
            entry = dict(
                by_alias.get(
                    alias_l,
                    {
                        "alias": alias_l.upper(),
                        "name": "",
                        "url": "",
                        "token": "",
                        "localSecret": "",
                        "fallbackMcpUrl": "",
                        "fallbackMcpToken": "",
                    },
                )
            )
            if env_url_raw:
                entry["url"] = _validate_endpoint_url(env_url_raw, "tunnel url")
            if env_tok:
                _assert_header_safe_ascii(env_tok, "tunnel token")
                entry["token"] = env_tok
            if env_sec:
                _assert_header_safe_ascii(env_sec, "localSecret")
                entry["localSecret"] = env_sec
            if env_name:
                _assert_no_control_chars(env_name, "tunnel device name")
                entry["name"] = env_name
            by_alias[alias_l] = entry

    # Reject duplicate computer names (case-insensitive) across distinct aliases in tunnels config
    seen_tunnel_names: set[str] = set()
    for entry in by_alias.values():
        t_name_norm = str(entry.get("name") or "").strip().lower()
        if t_name_norm:
            if t_name_norm in seen_tunnel_names:
                raise IdentityConfigError("Duplicate device name (case-insensitive) in tunnels config")
            seen_tunnel_names.add(t_name_norm)

    return by_alias, global_fallback_url, global_fallback_token


def resolve_device(
    target: str,
    devices: list[dict[str, str]],
    tunnels: dict[str, dict[str, str]],
    has_devices_source: bool = True,
) -> dict[str, str]:
    needle = (target or "").strip().lower()
    if not needle:
        raise IdentityConfigError("Missing target device")

    matches: list[dict[str, str]] = []
    for d in devices:
        if (
            d["alias"].lower() == needle
            or d["name"].lower() == needle
            or d["deviceId"].lower() == needle
        ):
            matches.append(d)

    if len(matches) == 1:
        matched = matches[0]
        tun = tunnels.get(matched["alias"].lower())
        if tun and tun.get("name") and tun["name"].lower() != matched["name"].lower():
            raise IdentityConfigError(
                f"Device name mismatch between devices config and tunnels config for {matched['alias']}"
            )
        return matched

    if len(matches) > 1:
        raise IdentityConfigError("Ambiguous device match")

    # Only allow matching in tunnels config when NO devices source is declared at all
    if not has_devices_source:
        t_matches = [
            t
            for t in tunnels.values()
            if t["alias"].lower() == needle or (t["name"] and t["name"].lower() == needle)
        ]
        if len(t_matches) == 1:
            t = t_matches[0]
            if not t.get("name"):
                raise IdentityConfigError(f"Tunnel entry for {t['alias']} missing computer name")
            return {"alias": t["alias"], "name": t["name"], "deviceId": ""}
        if len(t_matches) > 1:
            raise IdentityConfigError("Ambiguous device match")

    raise IdentityConfigError("Unknown device target (exact alias or configured name required)")


def _remaining_timeout(deadline: float) -> float:
    rem = deadline - time.monotonic()
    if rem <= 0:
        raise TimeoutError("Request timed out")
    return rem


def _should_bypass_proxy(hostname: str, port: int) -> bool:
    if _is_loopback_host(hostname):
        return True
    no_proxy = os.environ.get("NO_PROXY") or os.environ.get("no_proxy") or ""
    if not no_proxy:
        return False
    host_l = hostname.strip().strip("[]").lower()
    for raw_entry in no_proxy.split(","):
        entry = raw_entry.strip().lower()
        if not entry:
            continue
        if entry == "*":
            return True
        entry_host = entry
        entry_port: int | None = None
        if entry.startswith("["):
            end = entry.find("]")
            if end != -1:
                entry_host = entry[1:end]
                rest = entry[end + 1 :]
                if rest.startswith(":") and rest[1:].isdigit():
                    entry_port = int(rest[1:])
        elif entry.count(":") == 1:
            h_part, p_part = entry.rsplit(":", 1)
            if p_part.isdigit():
                entry_host = h_part
                entry_port = int(p_part)
        if entry_port is not None and entry_port != port:
            continue
        if entry_host.startswith("."):
            suffix = entry_host[1:]
            if host_l == suffix or host_l.endswith(entry_host):
                return True
        elif host_l == entry_host or host_l.endswith("." + entry_host):
            return True
    return False


def _get_proxy_url(parsed: urllib.parse.ParseResult, port: int) -> str | None:
    hostname = parsed.hostname or ""
    if _should_bypass_proxy(hostname, port):
        return None
    if parsed.scheme == "https":
        return (
            os.environ.get("HTTPS_PROXY")
            or os.environ.get("https_proxy")
            or os.environ.get("HTTP_PROXY")
            or os.environ.get("http_proxy")
            or None
        )
    return os.environ.get("HTTP_PROXY") or os.environ.get("http_proxy") or None


def _open_https_via_connect_proxy(
    proxy_url: str,
    target_host: str,
    target_port: int,
    deadline: float,
) -> ssl.SSLSocket:
    _scheme, p_host, p_port, p_user, p_pass = _parse_proxy_url_safe(proxy_url)
    connect_target = f"[{target_host}]:{target_port}" if ":" in target_host else f"{target_host}:{target_port}"

    sock = socket.create_connection((p_host, p_port), timeout=_remaining_timeout(deadline))
    try:
        lines = [
            f"CONNECT {connect_target} HTTP/1.1",
            f"Host: {connect_target}",
        ]
        if p_user is not None:
            user = urllib.parse.unquote(p_user)
            pw = urllib.parse.unquote(p_pass or "")
            token = base64.b64encode(f"{user}:{pw}".encode("utf-8")).decode("ascii")
            lines.append(f"Proxy-Authorization: Basic {token}")
        req_bytes = ("\r\n".join(lines) + "\r\n\r\n").encode("latin-1")
        sock.settimeout(_remaining_timeout(deadline))
        sock.sendall(req_bytes)

        buf = bytearray()
        while b"\r\n\r\n" not in buf:
            if len(buf) > MAX_PROXY_HEADER_BYTES:
                raise http.client.HTTPException("Proxy CONNECT response header too large")
            sock.settimeout(_remaining_timeout(deadline))
            chunk = sock.recv(4096)
            if not chunk:
                raise ConnectionError("Proxy closed connection during CONNECT")
            buf.extend(chunk)

        status_line = buf.split(b"\r\n", 1)[0].decode("latin-1", errors="replace")
        parts = status_line.split(" ", 2)
        if len(parts) < 2 or not parts[1].isdigit() or int(parts[1]) != 200:
            code = parts[1] if len(parts) >= 2 else "unknown"
            raise http.client.HTTPException(f"proxy_connect_http_{code}")

        ctx = ssl.create_default_context()
        sock.settimeout(_remaining_timeout(deadline))
        return ctx.wrap_socket(sock, server_hostname=target_host)
    except Exception:
        try:
            sock.close()
        except Exception:
            pass
        raise


def _read_single_chunk(resp: http.client.HTTPResponse, sock: socket.socket | None, deadline: float) -> bytes:
    rem = _remaining_timeout(deadline)
    if sock is not None:
        try:
            sock.settimeout(rem)
        except Exception:
            pass
    if hasattr(resp, "read1"):
        return resp.read1(65536)
    return resp.read(65536)


def _match_rpc_response_obj(obj: Any, expected_rpc_id: Any) -> bool:
    if not isinstance(obj, dict):
        return False
    if "method" in obj:
        return False
    if "result" not in obj and "error" not in obj:
        return False
    if expected_rpc_id is None:
        return True
    obj_id = obj.get("id")
    if isinstance(obj_id, bool) != isinstance(expected_rpc_id, bool):
        return False
    return obj_id == expected_rpc_id


def _read_sse_until_match(
    resp: http.client.HTTPResponse,
    sock: socket.socket | None,
    deadline: float,
    expected_rpc_id: Any,
) -> bytes:
    """Incrementally read SSE stream and return matched JSON-RPC response bytes immediately."""
    line_buf = bytearray()
    data_lines: list[str] = []
    total = 0

    def flush_event() -> bytes | None:
        if not data_lines:
            return None
        payload_str = "\n".join(data_lines).strip()
        data_lines.clear()
        if not payload_str or payload_str == "[DONE]":
            return None
        try:
            obj = json.loads(payload_str)
        except json.JSONDecodeError:
            return None
        if _match_rpc_response_obj(obj, expected_rpc_id):
            return json.dumps(obj, ensure_ascii=False).encode("utf-8")
        return None

    def process_line(raw_line: bytes) -> bytes | None:
        if raw_line.endswith(b"\r"):
            raw_line = raw_line[:-1]
        if not raw_line:
            return flush_event()
        if raw_line.startswith(b":"):
            return None
        if raw_line.startswith(b"data:"):
            text_val = raw_line[5:].decode("utf-8")
            if text_val.startswith(" "):
                text_val = text_val[1:]
            data_lines.append(text_val)
        return None

    while True:
        chunk = _read_single_chunk(resp, sock, deadline)
        if not chunk:
            break
        total += len(chunk)
        if total > MAX_RESPONSE_BYTES:
            raise http.client.HTTPException("response_body_too_large")
        line_buf.extend(chunk)
        while True:
            nl = line_buf.find(b"\n")
            if nl == -1:
                break
            raw_line = bytes(line_buf[:nl])
            del line_buf[: nl + 1]
            matched = process_line(raw_line)
            if matched is not None:
                return matched

    if line_buf:
        matched = process_line(bytes(line_buf))
        if matched is not None:
            return matched
    matched = flush_event()
    if matched is not None:
        return matched
    raise ValueError("Empty or invalid SSE payload (no matching response id)")


def _read_body_with_deadline(resp: http.client.HTTPResponse, sock: socket.socket | None, deadline: float) -> bytes:
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = _read_single_chunk(resp, sock, deadline)
        if not chunk:
            break
        total += len(chunk)
        if total > MAX_RESPONSE_BYTES:
            raise http.client.HTTPException("response_body_too_large")
        chunks.append(chunk)
    return b"".join(chunks)


def _http_request(
    method: str,
    url: str,
    headers: dict[str, str],
    body: bytes | None = None,
    connect_timeout: float = 2.5,
    read_timeout: float = DEFAULT_READ_TIMEOUT,
    expected_rpc_id: Any = None,
) -> tuple[int, dict[str, str], bytes]:
    """Perform HTTP/HTTPS request with total deadline, no redirects, and proxy CONNECT support.

    Raises exceptions tagged with `.dkmt_stage = 'pre_exec' | 'post_send'`.
    """
    _validate_endpoint_url(url, "endpoint")
    parsed = urllib.parse.urlparse(url)
    target_host = parsed.hostname or ""
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    path = parsed.path or "/"
    if parsed.query:
        path = f"{path}?{parsed.query}"

    total_deadline = time.monotonic() + max(connect_timeout, read_timeout)
    connect_deadline = min(total_deadline, time.monotonic() + connect_timeout)

    proxy_url = _get_proxy_url(parsed, port)
    conn: http.client.HTTPConnection | None = None
    sock: socket.socket | None = None
    phase = "pre_exec"

    try:
        if parsed.scheme == "https":
            if proxy_url:
                tls_sock = _open_https_via_connect_proxy(proxy_url, target_host, port, connect_deadline)
                conn = http.client.HTTPSConnection(target_host, port, timeout=_remaining_timeout(total_deadline))
                conn.sock = tls_sock
            else:
                conn = http.client.HTTPSConnection(
                    target_host,
                    port,
                    timeout=_remaining_timeout(connect_deadline),
                    context=ssl.create_default_context(),
                )
                conn.connect()
        else:
            conn = http.client.HTTPConnection(
                target_host,
                port,
                timeout=_remaining_timeout(connect_deadline),
            )
            conn.connect()

        sock = conn.sock
        if sock is not None:
            sock.settimeout(_remaining_timeout(total_deadline))

        # Sending request marks boundary to post_send for POST calls
        phase = "post_send" if method.upper() == "POST" else "pre_exec"
        conn.request(method, path, body=body, headers=headers)
        if sock is not None:
            sock.settimeout(_remaining_timeout(total_deadline))
        resp = conn.getresponse()
        resp_headers = {k.lower(): v for k, v in resp.getheaders()}
        media_type = resp_headers.get("content-type", "").split(";", 1)[0].strip().lower()
        if media_type == "text/event-stream" and 200 <= resp.status < 300 and expected_rpc_id is not None:
            data = _read_sse_until_match(resp, sock, total_deadline, expected_rpc_id)
            resp_headers["content-type"] = "application/json; charset=utf-8"
        else:
            data = _read_body_with_deadline(resp, sock, total_deadline)
        return resp.status, resp_headers, data
    except Exception as exc:
        setattr(exc, "dkmt_stage", phase)
        raise
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass


def _parse_rpc_response_body(raw: bytes, content_type: str, expected_id: Any = 1) -> dict[str, Any]:
    """Parse JSON or SSE (text/event-stream) MCP response body into a JSON-RPC dict."""
    text = raw.decode("utf-8")
    media_type = (content_type or "").split(";", 1)[0].strip().lower()

    if media_type == "text/event-stream":
        data_lines: list[str] = []

        def flush_event() -> dict[str, Any] | None:
            if not data_lines:
                return None
            payload_str = "\n".join(data_lines).strip()
            data_lines.clear()
            if not payload_str or payload_str == "[DONE]":
                return None
            try:
                obj = json.loads(payload_str)
            except json.JSONDecodeError:
                return None
            if _match_rpc_response_obj(obj, expected_id):
                return obj
            return None

        for raw_line in text.split("\n"):
            line = raw_line[:-1] if raw_line.endswith("\r") else raw_line
            if not line:
                found = flush_event()
                if found is not None:
                    return found
                continue
            if line.startswith(":"):
                continue
            if line.startswith("data:"):
                val = line[5:]
                if val.startswith(" "):
                    val = val[1:]
                data_lines.append(val)
        found = flush_event()
        if found is not None:
            return found
        raise ValueError("Empty or invalid SSE payload")

    obj = json.loads(text)
    if not isinstance(obj, dict):
        raise ValueError("Invalid RPC payload")
    return obj


def _parse_executed_false(raw: bytes) -> tuple[bool, str]:
    if not raw:
        return False, ""
    try:
        obj = json.loads(raw.decode("utf-8"))
    except Exception:
        return False, ""
    if not isinstance(obj, dict):
        return False, ""
    err_obj = obj.get("error")
    err_data = err_obj.get("data") if isinstance(err_obj, dict) else None
    err_msg = ""
    if isinstance(err_obj, dict) and err_obj.get("message"):
        err_msg = str(err_obj["message"])
    elif isinstance(obj.get("error"), str):
        err_msg = obj["error"]
    if obj.get("executed") is False or (isinstance(err_data, dict) and err_data.get("executed") is False):
        return True, err_msg
    return False, ""


def _build_tunnel_headers(tunnel: dict[str, str], expected_pc: str | None = None) -> dict[str, str]:
    headers = {
        "X-Tunnel-Authorization": f"tunnel {tunnel['token']}",
        "X-Tunnel-Skip-AntiPhishing-Page": "true",
        "Accept": "application/json, text/event-stream",
    }
    if tunnel.get("localSecret"):
        headers["X-DKMT-Secret"] = tunnel["localSecret"]
    if expected_pc and _is_header_safe_ascii(expected_pc):
        headers["X-DKMT-Expected-Computer"] = expected_pc
    return headers


def _extract_content_text(result: Any) -> str:
    if not isinstance(result, dict):
        return str(result)
    content = result.get("content")
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                parts.append(str(item.get("text", "")))
            else:
                parts.append(json.dumps(item, ensure_ascii=False))
        return "\n".join(parts)
    return json.dumps(result, ensure_ascii=False)


def _detect_actual_pc(resp_headers: dict[str, str] | None, rpc_obj: dict[str, Any] | None) -> str:
    if resp_headers:
        hdr = str(resp_headers.get("x-dkmt-actual-computer") or "").strip()
        if hdr:
            return hdr
    if isinstance(rpc_obj, dict):
        res = rpc_obj.get("result")
        if isinstance(res, dict) and isinstance(res.get("_dkmt"), dict):
            pc = str(res["_dkmt"].get("pc") or "").strip()
            if pc:
                return pc
        err = rpc_obj.get("error")
        if isinstance(err, dict) and isinstance(err.get("data"), dict):
            pc = str(err["data"].get("actualPc") or "").strip()
            if pc:
                return pc
    return ""


def _is_wrong_pc_response(
    expected_pc: str,
    resp_headers: dict[str, str] | None,
    rpc_obj: dict[str, Any] | None,
) -> tuple[bool, str]:
    actual_pc = _detect_actual_pc(resp_headers, rpc_obj)
    if actual_pc and expected_pc and actual_pc.lower() != expected_pc.lower():
        return True, f"Wrong PC: expected {expected_pc}, actual {actual_pc}"

    if isinstance(rpc_obj, dict):
        err = rpc_obj.get("error")
        if isinstance(err, dict):
            if err.get("code") == -32003:
                return True, str(err.get("message") or "Wrong PC")
            data = err.get("data")
            if isinstance(data, dict) and str(data.get("code") or "").upper() == "WRONG_PC":
                return True, str(err.get("message") or "Wrong PC")
    return False, ""


_DEVTUNNEL_URL_ID_RE = re.compile(
    r"^https://([a-z0-9][a-z0-9-]*)-\d+\.([a-z0-9]+)\.devtunnels\.ms(?:/|$)",
    re.IGNORECASE,
)
_DEVTUNNEL_TID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*\.[a-z0-9]+$", re.IGNORECASE)


def _extract_tunnel_id_for_refresh(tunnel: dict[str, str] | None) -> str:
    if not tunnel:
        return ""
    explicit = str(tunnel.get("tunnelId") or "").strip()
    if explicit and _DEVTUNNEL_TID_RE.match(explicit):
        return explicit.lower()
    m = _DEVTUNNEL_URL_ID_RE.match(str(tunnel.get("url") or "").strip())
    if m:
        return f"{m.group(1).lower()}.{m.group(2).lower()}"
    return ""


def _jwt_is_expiring(token: str, margin_sec: int = 120) -> bool:
    parts = (token or "").split(".")
    if len(parts) < 2:
        return False
    b64 = parts[1].replace("-", "+").replace("_", "/")
    pad = (-len(b64)) % 4
    if pad:
        b64 += "=" * pad
    try:
        payload = json.loads(base64.b64decode(b64).decode("utf-8"))
        if isinstance(payload, dict) and isinstance(payload.get("exp"), (int, float)):
            return float(payload["exp"]) <= (time.time() + margin_sec)
    except Exception:
        return False
    return False


def _find_devtunnel_cli() -> str:
    local_bin = Path.home() / ".local" / "bin" / ("devtunnel.exe" if os.name == "nt" else "devtunnel")
    if local_bin.is_file():
        return str(local_bin)
    found = shutil.which("devtunnel.exe" if os.name == "nt" else "devtunnel") or shutil.which("devtunnel")
    return found or ""


def _persist_refreshed_token_to_file(source_file: str, alias: str, new_token: str) -> None:
    if not source_file:
        return
    p = Path(source_file)
    if not p.is_file():
        return
    try:
        raw = json.loads(p.read_text(encoding="utf-8-sig"))
        if not isinstance(raw, dict) or not isinstance(raw.get("devices"), dict):
            return
        updated = False
        for k, v in raw["devices"].items():
            if str(k).strip().lower() == alias.lower() and isinstance(v, dict):
                v["token"] = new_token
                updated = True
                break
        if not updated:
            return
        fd, tmp_name = tempfile.mkstemp(dir=str(p.parent), prefix=".dkmt-tok-", suffix=".json")
        os.close(fd)
        tmp_path = Path(tmp_name)
        try:
            tmp_path.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            os.replace(tmp_path, p)
        finally:
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
    except Exception:
        pass


def _try_auto_refresh_tunnel_token(
    tunnel: dict[str, str] | None,
    secrets: list[str] | None = None,
) -> bool:
    """Attempt to mint a fresh 24h connect token via local devtunnel CLI if logged into owner account."""
    if not tunnel or os.environ.get("DKMT_DISABLE_TOKEN_AUTOREFRESH") == "1":
        return False
    tid = _extract_tunnel_id_for_refresh(tunnel)
    if not tid:
        return False
    exe = _find_devtunnel_cli()
    if not exe:
        return False
    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
    try:
        cp = subprocess.run(
            [exe, "token", tid, "--scopes", "connect", "--json"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=8.0,
            creationflags=creationflags,
        )
    except Exception:
        return False
    if cp.returncode != 0 or not cp.stdout:
        return False
    brace = cp.stdout.find("{")
    new_tok = ""
    if brace >= 0:
        try:
            obj, _ = json.JSONDecoder().raw_decode(cp.stdout[brace:])
            if isinstance(obj, dict):
                new_tok = str(obj.get("token") or obj.get("accessToken") or "").strip()
        except Exception:
            new_tok = ""
    if not new_tok:
        return False
    try:
        _assert_header_safe_ascii(new_tok, "refreshed tunnel token")
    except IdentityConfigError:
        return False
    if new_tok == tunnel.get("token"):
        return False
    tunnel["token"] = new_tok
    if secrets is not None and new_tok not in secrets:
        secrets.append(new_tok)
    _persist_refreshed_token_to_file(str(tunnel.get("_sourceFile") or ""), tunnel.get("alias", ""), new_tok)
    return True


def _probe_single_device(
    device: dict[str, str],
    tunnel: dict[str, str] | None,
    timeout: float,
) -> dict[str, Any]:
    alias = device["alias"]
    name = device["name"]
    if not tunnel or not tunnel.get("url") or not tunnel.get("token"):
        return {
            "alias": alias,
            "name": name,
            "devtunnel_status": "Unconfigured",
            "online": False,
            "elapsed_ms": None,
            "preferred_transport": "desktop-commander-mcp",
        }

    if _jwt_is_expiring(tunnel.get("token", "")):
        _try_auto_refresh_tunnel_token(tunnel)

    health_url = tunnel["url"] + "/health"
    headers = _build_tunnel_headers(tunnel)
    t0 = time.perf_counter()
    try:
        status, resp_headers, raw = _http_request(
            "GET",
            health_url,
            headers=headers,
            connect_timeout=timeout,
            read_timeout=timeout,
        )
        if status == 401 and "x-dkmt-actual-computer" not in resp_headers:
            if _try_auto_refresh_tunnel_token(tunnel):
                headers = _build_tunnel_headers(tunnel)
                t0 = time.perf_counter()
                status, resp_headers, raw = _http_request(
                    "GET",
                    health_url,
                    headers=headers,
                    connect_timeout=timeout,
                    read_timeout=timeout,
                )
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
        if 300 <= status < 400:
            return {
                "alias": alias,
                "name": name,
                "devtunnel_status": f"Offline (Redirect HTTP {status} blocked)",
                "online": False,
                "elapsed_ms": elapsed_ms,
                "preferred_transport": "desktop-commander-mcp",
            }
        if status != 200:
            return {
                "alias": alias,
                "name": name,
                "devtunnel_status": f"Offline (HTTP {status})",
                "online": False,
                "elapsed_ms": elapsed_ms,
                "preferred_transport": "desktop-commander-mcp",
            }
        payload = json.loads(raw.decode("utf-8"))
        actual_pc = str(
            (payload.get("pc") if isinstance(payload, dict) else "")
            or resp_headers.get("x-dkmt-actual-computer")
            or ""
        ).strip()
        if actual_pc and actual_pc.lower() != name.lower():
            return {
                "alias": alias,
                "name": name,
                "devtunnel_status": "Misconfigured (Wrong PC)",
                "online": False,
                "elapsed_ms": elapsed_ms,
                "preferred_transport": "blocked-wrong-pc",
            }
        if not isinstance(payload, dict) or not payload.get("ok") or not actual_pc:
            return {
                "alias": alias,
                "name": name,
                "devtunnel_status": "Offline",
                "online": False,
                "elapsed_ms": elapsed_ms,
                "preferred_transport": "desktop-commander-mcp",
            }
        if not payload.get("mcpReady"):
            return {
                "alias": alias,
                "name": name,
                "devtunnel_status": "Degraded (MCP not ready)",
                "online": False,
                "elapsed_ms": elapsed_ms,
                "dc_version": str(payload.get("dcVersion") or ""),
                "mcp_ready": False,
                "tools_count": int(payload.get("toolsCount") or 0),
                "preferred_transport": "desktop-commander-mcp",
            }
        return {
            "alias": alias,
            "name": name,
            "devtunnel_status": f"Online ({elapsed_ms:.1f} ms)",
            "online": True,
            "elapsed_ms": elapsed_ms,
            "dc_version": str(payload.get("dcVersion") or ""),
            "mcp_ready": True,
            "tools_count": int(payload.get("toolsCount") or 0),
            "preferred_transport": "devtunnel",
        }
    except Exception:
        return {
            "alias": alias,
            "name": name,
            "devtunnel_status": "Offline",
            "online": False,
            "elapsed_ms": None,
            "preferred_transport": "desktop-commander-mcp",
        }


def run_list_devices(
    devices: list[dict[str, str]],
    tunnels: dict[str, dict[str, str]],
    timeout: float,
    as_json: bool,
) -> int:
    probe_targets: list[dict[str, str]] = list(devices)
    if not probe_targets:
        for t in tunnels.values():
            if t.get("name"):
                probe_targets.append({"alias": t["alias"], "name": t["name"], "deviceId": ""})

    results: list[dict[str, Any]] = []
    if probe_targets:
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(8, len(probe_targets))) as pool:
            futures = [
                pool.submit(_probe_single_device, d, tunnels.get(d["alias"].lower()), timeout)
                for d in probe_targets
            ]
            for fut in futures:
                results.append(fut.result())

    if as_json:
        print(json.dumps({"devices": results}, ensure_ascii=False, indent=2))
        return EXIT_OK

    if not results:
        print("No devices configured.")
        return EXIT_OK

    for idx, item in enumerate(results, start=1):
        print(f"{idx}. {item['alias']} ({item['name']})")
        print(f"   DevTunnel: {item['devtunnel_status']}")
        print(f"   Preferred transport: {item['preferred_transport']}")
    return EXIT_OK


def _call_mcp_http(
    url: str,
    headers: dict[str, str],
    tool_name: str,
    arguments: dict[str, Any],
    connect_timeout: float,
    read_timeout: float,
) -> tuple[bool, int, dict[str, str], dict[str, Any] | None, str, str, float]:
    """Return (ok_transport, http_status, resp_headers, rpc_obj, error_reason, stage, elapsed_ms).

    stage is 'pre_exec' when definitely not executed on target, or 'post_send' when ambiguous.
    """
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": arguments,
        },
    }
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req_headers = dict(headers)
    req_headers["Content-Type"] = "application/json"
    req_headers["Content-Length"] = str(len(body))

    t0 = time.perf_counter()
    try:
        status, resp_headers, raw = _http_request(
            "POST",
            url,
            headers=req_headers,
            body=body,
            connect_timeout=connect_timeout,
            read_timeout=read_timeout,
            expected_rpc_id=1,
        )
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
    except (socket.timeout, TimeoutError) as exc:
        stage = getattr(exc, "dkmt_stage", "post_send")
        return False, 0, {}, None, "devtunnel_timeout", stage, round((time.perf_counter() - t0) * 1000, 1)
    except ValueError as exc:
        stage = getattr(exc, "dkmt_stage", "post_send")
        return False, 0, {}, None, "invalid_json_or_sse_response", stage, round((time.perf_counter() - t0) * 1000, 1)
    except (ConnectionError, OSError, http.client.HTTPException, ssl.SSLError, IdentityConfigError) as exc:
        stage = getattr(exc, "dkmt_stage", "pre_exec")
        reason = str(exc) if isinstance(exc, (http.client.HTTPException, IdentityConfigError)) else f"connection_error: {type(exc).__name__}"
        return False, 0, {}, None, reason, stage, round((time.perf_counter() - t0) * 1000, 1)

    if 300 <= status < 400:
        return False, status, resp_headers, None, f"redirect_rejected_http_{status}", "pre_exec", elapsed_ms

    if status < 200 or status >= 300:
        exec_false, err_msg = _parse_executed_false(raw)
        if status in CLIENT_REQ_HTTP_STATUSES and exec_false:
            detail = f"http_{status}_not_executed"
            if err_msg:
                detail = f"{detail}: {err_msg}"
            return False, status, resp_headers, None, detail, "client_not_executed", elapsed_ms
        if exec_false or status in PRE_EXEC_HTTP_STATUSES:
            detail = f"http_{status}"
            if exec_false and err_msg:
                detail = f"{detail}: {err_msg}"
            return False, status, resp_headers, None, detail, "pre_exec", elapsed_ms
        return False, status, resp_headers, None, f"http_{status}", "post_send", elapsed_ms

    try:
        rpc_obj = _parse_rpc_response_body(raw, resp_headers.get("content-type", ""), expected_id=1)
    except Exception:
        return False, status, resp_headers, None, "invalid_json_or_sse_response", "post_send", elapsed_ms

    return True, status, resp_headers, rpc_obj, "", "done", elapsed_ms


def _emit_fallback_signal(
    tool_name: str,
    device: dict[str, str],
    clean_args: dict[str, Any],
    reason: str,
    emit_mcp_fallback: bool,
    secrets: list[str] | None = None,
) -> int:
    out_args = dict(clean_args)
    out_args.pop("_expectedComputer", None)
    if emit_mcp_fallback and device.get("deviceId"):
        out_args["deviceId"] = device["deviceId"]
    else:
        out_args.pop("deviceId", None)

    payload = {
        "fallback_required": True,
        "transport": "desktop-commander-mcp",
        "tool": tool_name,
        "alias": device["alias"],
        "computer": device["name"],
        "reason": _sanitize_reason(reason, secrets),
        "clean_arguments": out_args,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return EXIT_FALLBACK_REQUIRED


def _emit_outcome_unknown(
    tool_name: str,
    device: dict[str, str],
    reason: str,
    as_json: bool,
    secrets: list[str] | None = None,
) -> int:
    safe_reason = _sanitize_reason(reason, secrets)
    msg = (
        f"OUTCOME_UNKNOWN: request was sent to {device['alias']} ({device['name']}) "
        f"for tool '{tool_name}' but outcome is unknown ({safe_reason}); "
        "check state before retrying to avoid duplicate execution"
    )
    if as_json:
        print(
            json.dumps(
                {
                    "ok": False,
                    "outcome_unknown": True,
                    "fallback_required": False,
                    "transport": "devtunnel",
                    "tool": tool_name,
                    "alias": device["alias"],
                    "pc": device["name"],
                    "reason": safe_reason,
                    "error": msg,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(msg, file=sys.stderr)
    return EXIT_OUTCOME_UNKNOWN


def _can_auto_fallback(tool_name: str, stage: str) -> bool:
    if stage == "pre_exec":
        return True
    return tool_name in READ_ONLY_TOOLS


def run_call(
    tool_name: str,
    raw_args: dict[str, Any],
    target_opt: str | None,
    force_transport: str,
    timeout: float,
    connect_timeout: float,
    as_json: bool,
    emit_mcp_fallback: bool,
    devices: list[dict[str, str]],
    tunnels: dict[str, dict[str, str]],
    global_fallback_url: str,
    global_fallback_token: str,
    has_devices_source: bool = True,
) -> int:
    if tool_name == "list_devices":
        return run_list_devices(devices, tunnels, connect_timeout, as_json)

    arg_device = str(raw_args.get("deviceId") or "").strip() if "deviceId" in raw_args else ""
    if target_opt and arg_device:
        d1 = resolve_device(target_opt, devices, tunnels, has_devices_source=has_devices_source)
        d2 = resolve_device(arg_device, devices, tunnels, has_devices_source=has_devices_source)
        if d1["name"].lower() != d2["name"].lower():
            raise IdentityConfigError("Conflicting --device and arguments.deviceId")
        device = d1
    else:
        target = target_opt or arg_device
        if not target:
            raise IdentityConfigError("Target device required via --device or arguments.deviceId")
        device = resolve_device(target, devices, tunnels, has_devices_source=has_devices_source)

    # Reject conflicting _expectedComputer instead of silently overwriting
    caller_expected = str(raw_args.get("_expectedComputer") or "").strip()
    if caller_expected and caller_expected.lower() != device["name"].lower():
        raise IdentityConfigError("Conflicting _expectedComputer and resolved target device")

    tunnel = tunnels.get(device["alias"].lower())
    secrets = _collect_secrets(devices, tunnels, global_fallback_url, global_fallback_token)

    clean_args = {k: v for k, v in raw_args.items() if k not in {"deviceId", "_expectedComputer"}}
    effective_timeout = timeout
    raw_tm = clean_args.get("timeout_ms")
    if isinstance(raw_tm, (int, float)) and not isinstance(raw_tm, bool) and raw_tm > 0:
        effective_timeout = max(timeout, float(raw_tm) / 1000.0 + 15.0)
    fallback_reason = "devtunnel_unconfigured"

    # Step 1: Priority 1 — Microsoft devtunnel
    if force_transport != "fallback":
        if tunnel and tunnel.get("url") and tunnel.get("token"):
            if _jwt_is_expiring(tunnel.get("token", "")):
                _try_auto_refresh_tunnel_token(tunnel, secrets)
            mcp_url = tunnel["url"] + "/mcp"
            _validate_proxy_for_url(mcp_url)
            call_args = dict(clean_args)
            call_args["_expectedComputer"] = device["name"]
            headers = _build_tunnel_headers(tunnel, expected_pc=device["name"])

            ok, http_status, resp_headers, rpc_obj, err_reason, stage, elapsed_ms = _call_mcp_http(
                mcp_url,
                headers=headers,
                tool_name=tool_name,
                arguments=call_args,
                connect_timeout=connect_timeout,
                read_timeout=effective_timeout,
            )
            if not ok and http_status == 401 and "x-dkmt-actual-computer" not in resp_headers:
                if _try_auto_refresh_tunnel_token(tunnel, secrets):
                    headers = _build_tunnel_headers(tunnel, expected_pc=device["name"])
                    ok, http_status, resp_headers, rpc_obj, err_reason, stage, elapsed_ms = _call_mcp_http(
                        mcp_url,
                        headers=headers,
                        tool_name=tool_name,
                        arguments=call_args,
                        connect_timeout=connect_timeout,
                        read_timeout=effective_timeout,
                    )
            if ok and rpc_obj is not None:
                is_wrong_pc, wrong_msg = _is_wrong_pc_response(device["name"], resp_headers, rpc_obj)
                if is_wrong_pc:
                    safe_wrong = _sanitize_reason(wrong_msg, secrets)
                    actual_pc = _detect_actual_pc(resp_headers, rpc_obj)
                    if as_json:
                        print(
                            json.dumps(
                                {
                                    "ok": False,
                                    "transport": "devtunnel",
                                    "pc": actual_pc or device["name"],
                                    "elapsed_ms": elapsed_ms,
                                    "error": safe_wrong,
                                    "code": "WRONG_PC",
                                },
                                ensure_ascii=False,
                            )
                        )
                    else:
                        print(safe_wrong, file=sys.stderr)
                    return EXIT_WRONG_PC

                if "result" in rpc_obj:
                    result = rpc_obj["result"]
                    detected_pc = _detect_actual_pc(resp_headers, rpc_obj)
                    pc_verified = bool(detected_pc and detected_pc.lower() == device["name"].lower())
                    actual_pc = detected_pc or device["name"]
                    is_err = bool(isinstance(result, dict) and result.get("isError"))
                    if as_json:
                        print(
                            json.dumps(
                                {
                                    "ok": not is_err,
                                    "transport": "devtunnel",
                                    "pc": actual_pc,
                                    "pc_verified": pc_verified,
                                    "alias": device["alias"],
                                    "tool": tool_name,
                                    "elapsed_ms": elapsed_ms,
                                    "result": result,
                                },
                                ensure_ascii=False,
                                indent=2,
                            )
                        )
                        return EXIT_OK
                    print(_extract_content_text(result))
                    if is_err:
                        print("[MCP isError]", file=sys.stderr)
                        return EXIT_TOOL_ERROR
                    return EXIT_OK

                if "error" in rpc_obj:
                    err_obj = rpc_obj["error"]
                    err_data = err_obj.get("data") if isinstance(err_obj, dict) else None
                    executed_flag = err_data.get("executed") if isinstance(err_data, dict) else None

                    if executed_flag is False:
                        err_stage = str((err_data or {}).get("stage") or "bridge_init")
                        err_msg_raw = err_obj.get("message", "") if isinstance(err_obj, dict) else ""
                        fallback_reason = _sanitize_reason(
                            f"bridge_not_executed ({err_stage}): {err_msg_raw}", secrets
                        )
                    elif executed_flag == "unknown":
                        err_msg_raw = err_obj.get("message", "downstream_inflight") if isinstance(err_obj, dict) else "downstream_inflight"
                        err_msg = _sanitize_reason(str(err_msg_raw), secrets)
                        if not _can_auto_fallback(tool_name, "post_send"):
                            return _emit_outcome_unknown(tool_name, device, err_msg, as_json, secrets)
                        fallback_reason = f"downstream_unknown: {err_msg}"
                    else:
                        safe_err_obj = _sanitize_obj(err_obj, secrets)
                        if as_json:
                            print(
                                json.dumps(
                                    {
                                        "ok": False,
                                        "transport": "devtunnel",
                                        "pc": _detect_actual_pc(resp_headers, rpc_obj) or device["name"],
                                        "elapsed_ms": elapsed_ms,
                                        "error": safe_err_obj,
                                    },
                                    ensure_ascii=False,
                                    indent=2,
                                )
                            )
                        else:
                            print(_sanitize_reason(json.dumps(safe_err_obj, ensure_ascii=False), secrets), file=sys.stderr)
                        return EXIT_TRANSPORT_ERROR
                else:
                    if not _can_auto_fallback(tool_name, "post_send"):
                        return _emit_outcome_unknown(tool_name, device, "invalid_rpc_payload", as_json, secrets)
                    fallback_reason = "invalid_rpc_payload"
            else:
                safe_reason = _sanitize_reason(err_reason, secrets)
                if stage == "client_not_executed":
                    if as_json:
                        print(
                            json.dumps(
                                {
                                    "ok": False,
                                    "transport": "devtunnel",
                                    "pc": device["name"],
                                    "executed": False,
                                    "outcome_unknown": False,
                                    "fallback_required": False,
                                    "http_status": http_status,
                                    "error": safe_reason,
                                },
                                ensure_ascii=False,
                            )
                        )
                    else:
                        print(f"Request not executed (HTTP {http_status}): {safe_reason}", file=sys.stderr)
                    return EXIT_TRANSPORT_ERROR
                # MUST return EXIT_OUTCOME_UNKNOWN for side-effect tools on post_send even with --force-transport devtunnel
                if not _can_auto_fallback(tool_name, stage):
                    return _emit_outcome_unknown(tool_name, device, safe_reason, as_json, secrets)
                fallback_reason = safe_reason
        else:
            fallback_reason = "devtunnel_unconfigured"

        if force_transport == "devtunnel":
            if as_json:
                print(
                    json.dumps(
                        {
                            "ok": False,
                            "transport": "devtunnel",
                            "pc": device["name"],
                            "error": _sanitize_reason(fallback_reason, secrets),
                        },
                        ensure_ascii=False,
                    )
                )
            else:
                print(f"devtunnel unavailable: {_sanitize_reason(fallback_reason, secrets)}", file=sys.stderr)
            return EXIT_TRANSPORT_ERROR
    else:
        fallback_reason = "forced_fallback"

    # Step 2: Priority 2 — Fallback to Desktop Commander
    fb_url = (tunnel.get("fallbackMcpUrl") if tunnel else "") or global_fallback_url
    fb_token = (tunnel.get("fallbackMcpToken") if tunnel else "") or global_fallback_token
    if fb_url:
        if not device.get("deviceId"):
            raise IdentityConfigError(
                "Cannot fallback to Desktop Commander without verified deviceId in devices config"
            )
        fb_headers = {"Accept": "application/json, text/event-stream"}
        if fb_token:
            fb_headers["Authorization"] = f"Bearer {fb_token}"
        fb_args = dict(clean_args)
        fb_args["deviceId"] = device["deviceId"]
        _validate_proxy_for_url(fb_url)

        ok, fb_status, resp_headers, rpc_obj, fb_err, fb_stage, elapsed_ms = _call_mcp_http(
            fb_url,
            headers=fb_headers,
            tool_name=tool_name,
            arguments=fb_args,
            connect_timeout=connect_timeout,
            read_timeout=effective_timeout,
        )
        if ok and rpc_obj is not None:
            is_wrong_pc, wrong_msg = _is_wrong_pc_response(device["name"], resp_headers, rpc_obj)
            if is_wrong_pc:
                print(_sanitize_reason(wrong_msg, secrets), file=sys.stderr)
                return EXIT_WRONG_PC
            if "result" in rpc_obj:
                result = rpc_obj["result"]
                detected_pc = _detect_actual_pc(resp_headers, rpc_obj)
                pc_verified = bool(detected_pc and detected_pc.lower() == device["name"].lower())
                is_err = bool(isinstance(result, dict) and result.get("isError"))
                if as_json:
                    print(
                        json.dumps(
                            {
                                "ok": not is_err,
                                "transport": "desktop-commander-fallback",
                                "pc": detected_pc or device["name"],
                                "pc_verified": pc_verified,
                                "alias": device["alias"],
                                "tool": tool_name,
                                "elapsed_ms": elapsed_ms,
                                "fallback_reason": _sanitize_reason(fallback_reason, secrets),
                                "result": result,
                            },
                            ensure_ascii=False,
                            indent=2,
                        )
                    )
                    return EXIT_OK
                print(_extract_content_text(result))
                if is_err:
                    print("[MCP isError]", file=sys.stderr)
                    return EXIT_TOOL_ERROR
                return EXIT_OK
            if "error" in rpc_obj:
                err_obj = rpc_obj["error"]
                err_data = err_obj.get("data") if isinstance(err_obj, dict) else None
                fb_exec = err_data.get("executed") if isinstance(err_data, dict) else None
                if fb_exec != False and not _can_auto_fallback(tool_name, "post_send"):
                    return _emit_outcome_unknown(
                        tool_name,
                        device,
                        f"fallback_rpc_error: {err_obj.get('message', '') if isinstance(err_obj, dict) else err_obj}",
                        as_json,
                        secrets,
                    )
                fb_err = f"rpc_error: {err_obj.get('message', '') if isinstance(err_obj, dict) else err_obj}"
            else:
                if not _can_auto_fallback(tool_name, "post_send"):
                    return _emit_outcome_unknown(
                        tool_name,
                        device,
                        "fallback_invalid_rpc_payload",
                        as_json,
                        secrets,
                    )
                fb_err = "fallback_invalid_rpc_payload"
        else:
            if fb_stage == "client_not_executed":
                safe_fb_err = _sanitize_reason(fb_err, secrets)
                if as_json:
                    print(
                        json.dumps(
                            {
                                "ok": False,
                                "transport": "desktop-commander-fallback",
                                "pc": device["name"],
                                "executed": False,
                                "outcome_unknown": False,
                                "fallback_required": False,
                                "http_status": fb_status,
                                "error": safe_fb_err,
                            },
                            ensure_ascii=False,
                        )
                    )
                else:
                    print(f"Fallback request not executed (HTTP {fb_status}): {safe_fb_err}", file=sys.stderr)
                return EXIT_TRANSPORT_ERROR
            if not _can_auto_fallback(tool_name, fb_stage):
                return _emit_outcome_unknown(tool_name, device, f"fallback_failed: {fb_err}", as_json, secrets)
        fallback_reason = _sanitize_reason(f"{fallback_reason}; fallback_failed: {fb_err}", secrets)

    return _emit_fallback_signal(
        tool_name=tool_name,
        device=device,
        clean_args=clean_args,
        reason=fallback_reason,
        emit_mcp_fallback=emit_mcp_fallback,
        secrets=secrets,
    )


def _summarize_samples(samples: list[float]) -> dict[str, float]:
    if not samples:
        return {}
    return {
        "min_ms": round(min(samples), 2),
        "median_ms": round(statistics.median(samples), 2),
        "mean_ms": round(statistics.mean(samples), 2),
        "max_ms": round(max(samples), 2),
    }


def _extract_first_file_from_listing(dir_path: str, listing_text: str) -> str:
    for line in listing_text.splitlines():
        s = line.strip()
        if s.startswith("[FILE]"):
            rel = s[len("[FILE]") :].strip()
            if rel:
                if "\\" in dir_path or re.match(r"^[A-Za-z]:", dir_path):
                    return dir_path.rstrip("\\/") + "\\" + rel.lstrip("\\/").replace("/", "\\")
                return dir_path.rstrip("/") + "/" + rel.lstrip("/")
    return ""


def _extract_allowed_dir_from_config(result: Any) -> str:
    text = _extract_content_text(result)
    candidates: list[str] = [text]
    brace_idx = text.find("{")
    if brace_idx > 0:
        candidates.append(text[brace_idx:])
    decoder = json.JSONDecoder()
    for cand in candidates:
        s = cand.strip()
        if not s.startswith("{"):
            continue
        try:
            parsed, _ = decoder.raw_decode(s)
            if isinstance(parsed, dict):
                dirs = parsed.get("allowedDirectories")
                if isinstance(dirs, list):
                    for item in dirs:
                        val = str(item or "").strip()
                        if val:
                            return val
        except Exception:
            pass
    if isinstance(result, dict):
        dirs = result.get("allowedDirectories")
        if isinstance(dirs, list):
            for item in dirs:
                val = str(item or "").strip()
                if val:
                    return val
    return ""


def run_benchmark(
    target: str,
    iterations: int,
    sample_path: str | None,
    timeout: float,
    connect_timeout: float,
    as_json: bool,
    devices: list[dict[str, str]],
    tunnels: dict[str, dict[str, str]],
    has_devices_source: bool = True,
) -> int:
    device = resolve_device(target, devices, tunnels, has_devices_source=has_devices_source)
    tunnel = tunnels.get(device["alias"].lower())
    if not tunnel or not tunnel.get("url") or not tunnel.get("token"):
        print("devtunnel is not configured for target device", file=sys.stderr)
        return EXIT_TRANSPORT_ERROR

    secrets = _collect_secrets(devices, tunnels)
    health_url = tunnel["url"] + "/health"
    mcp_url = tunnel["url"] + "/mcp"
    _validate_proxy_for_url(mcp_url)
    headers = _build_tunnel_headers(tunnel, expected_pc=device["name"])

    dir_path = sample_path or ""
    file_path = ""

    metrics: dict[str, list[float]] = {
        "health": [],
        "get_config": [],
        "list_directory": [],
        "read_file": [],
        "start_process": [],
    }

    for _ in range(max(1, iterations)):
        try:
            t0 = time.perf_counter()
            status, resp_headers, raw = _http_request(
                "GET",
                health_url,
                headers=headers,
                connect_timeout=connect_timeout,
                read_timeout=timeout,
            )
            elapsed_ms = (time.perf_counter() - t0) * 1000
            if status == 200:
                payload = json.loads(raw.decode("utf-8"))
                actual_pc = str(
                    (payload.get("pc") if isinstance(payload, dict) else "")
                    or resp_headers.get("x-dkmt-actual-computer")
                    or ""
                ).strip()
                if actual_pc and actual_pc.lower() != device["name"].lower():
                    print(
                        _sanitize_reason(f"Wrong PC: expected {device['name']}, actual {actual_pc}", secrets),
                        file=sys.stderr,
                    )
                    return EXIT_WRONG_PC
                if isinstance(payload, dict) and payload.get("ok") and payload.get("mcpReady"):
                    metrics["health"].append(elapsed_ms)
        except Exception:
            pass

        # Call get_config first so we can discover allowedDirectories on the target machine
        ok, _, resp_headers, rpc_obj, _, _, ms = _call_mcp_http(
            mcp_url, headers, "get_config", {"_expectedComputer": device["name"]}, connect_timeout, timeout
        )
        if ok and rpc_obj is not None:
            is_wrong_pc, wrong_msg = _is_wrong_pc_response(device["name"], resp_headers, rpc_obj)
            if is_wrong_pc:
                print(_sanitize_reason(wrong_msg, secrets), file=sys.stderr)
                return EXIT_WRONG_PC
            res = rpc_obj.get("result")
            if "result" in rpc_obj and not (isinstance(res, dict) and res.get("isError")):
                metrics["get_config"].append(ms)
                if not dir_path:
                    dir_path = _extract_allowed_dir_from_config(res)

        effective_dir = dir_path or "."

        for name, args in [
            ("list_directory", {"path": effective_dir, "_expectedComputer": device["name"]}),
            ("start_process", {"command": "python --version", "timeout_ms": 10000, "_expectedComputer": device["name"]}),
        ]:
            ok, _, resp_headers, rpc_obj, _, _, ms = _call_mcp_http(
                mcp_url, headers, name, args, connect_timeout, timeout
            )
            if ok and rpc_obj is not None:
                is_wrong_pc, wrong_msg = _is_wrong_pc_response(device["name"], resp_headers, rpc_obj)
                if is_wrong_pc:
                    print(_sanitize_reason(wrong_msg, secrets), file=sys.stderr)
                    return EXIT_WRONG_PC
                res = rpc_obj.get("result")
                if "result" in rpc_obj and not (isinstance(res, dict) and res.get("isError")):
                    metrics[name].append(ms)
                    if name == "list_directory" and not file_path:
                        file_path = _extract_first_file_from_listing(effective_dir, _extract_content_text(res))

        if file_path:
            ok, _, resp_headers, rpc_obj, _, _, ms = _call_mcp_http(
                mcp_url,
                headers,
                "read_file",
                {"path": file_path, "length": 10, "_expectedComputer": device["name"]},
                connect_timeout,
                timeout,
            )
            if ok and rpc_obj is not None:
                is_wrong_pc, wrong_msg = _is_wrong_pc_response(device["name"], resp_headers, rpc_obj)
                if is_wrong_pc:
                    print(_sanitize_reason(wrong_msg, secrets), file=sys.stderr)
                    return EXIT_WRONG_PC
                res = rpc_obj.get("result")
                if "result" in rpc_obj and not (isinstance(res, dict) and res.get("isError")):
                    metrics["read_file"].append(ms)

    if not any(metrics.values()):
        print("Benchmark failed: no successful samples collected", file=sys.stderr)
        return EXIT_TRANSPORT_ERROR

    skipped_metrics = [k for k, v in metrics.items() if not v]
    summary = {
        "alias": device["alias"],
        "computer": device["name"],
        "transport": "devtunnel",
        "tunnel_masked": _mask_url(tunnel["url"]),
        "iterations": max(1, iterations),
        "sample_dir": dir_path or ".",
        "metrics": {k: _summarize_samples(v) for k, v in metrics.items() if v},
        "skipped_metrics": skipped_metrics,
    }

    if as_json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(f"Benchmark {device['alias']} ({device['name']}) via devtunnel ({iterations}x)")
        for name, stats in summary["metrics"].items():
            print(
                f"  {name}: min={stats['min_ms']}ms median={stats['median_ms']}ms "
                f"mean={stats['mean_ms']}ms max={stats['max_ms']}ms"
            )
        if skipped_metrics:
            print(f"  skipped_metrics: {', '.join(skipped_metrics)}")
    return EXIT_OK


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="dieu-khien-may-tinh 4.1 unified router")
    parser.add_argument("--devices-file", help="Path to devices.json")
    parser.add_argument("--tunnels-file", help="Path to dkmt-devtunnels.json")

    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list_devices", help="Probe devtunnel status for configured devices")
    p_list.add_argument("--json", action="store_true")
    p_list.add_argument("--timeout", type=float, default=2.5)

    p_call = sub.add_parser("call", help="Route a Desktop Commander tool call")
    p_call.add_argument("tool_name")
    p_call.add_argument("args_json", nargs="?", default="{}")
    p_call.add_argument("--device", help="Exact alias, computer name, or deviceId")
    p_call.add_argument("--args-file", help="JSON file containing tool arguments")
    p_call.add_argument(
        "--force-transport",
        choices=["auto", "devtunnel", "fallback"],
        default="auto",
    )
    p_call.add_argument("--timeout", type=float, default=DEFAULT_READ_TIMEOUT)
    p_call.add_argument("--connect-timeout", type=float, default=2.5)
    p_call.add_argument("--json", action="store_true")
    p_call.add_argument("--emit-mcp-fallback", action="store_true")

    p_bench = sub.add_parser("benchmark", help="Benchmark devtunnel tool latencies")
    p_bench.add_argument("--device", required=True)
    p_bench.add_argument("--iterations", type=int, default=5)
    p_bench.add_argument("--sample-path")
    p_bench.add_argument("--timeout", type=float, default=DEFAULT_READ_TIMEOUT)
    p_bench.add_argument("--connect-timeout", type=float, default=2.5)
    p_bench.add_argument("--json", action="store_true")

    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass

    parser = build_parser()
    args = parser.parse_args(argv)

    devices: list[dict[str, str]] = []
    tunnels: dict[str, dict[str, str]] = {}
    global_fb_url = ""
    global_fb_token = ""

    try:
        devices, has_devices_source = load_devices(args.devices_file)
        tunnels, global_fb_url, global_fb_token = load_tunnels(args.tunnels_file, devices)
    except IdentityConfigError as exc:
        print(f"Configuration error: {_sanitize_reason(str(exc))}", file=sys.stderr)
        return EXIT_IDENTITY_ERROR
    except Exception:
        print("Configuration error: invalid configuration", file=sys.stderr)
        return EXIT_IDENTITY_ERROR

    try:
        if args.command == "list_devices":
            return run_list_devices(devices, tunnels, args.timeout, args.json)

        if args.command == "call":
            if args.args_file:
                raw_args = _load_json_source(Path(args.args_file).expanduser(), config_label="args file")
            else:
                try:
                    raw_args = json.loads(args.args_json)
                except json.JSONDecodeError as exc:
                    raise IdentityConfigError("Invalid JSON syntax in tool arguments") from exc
            if not isinstance(raw_args, dict):
                raise IdentityConfigError("Tool arguments must be a JSON object")
            return run_call(
                tool_name=args.tool_name,
                raw_args=raw_args,
                target_opt=args.device,
                force_transport=args.force_transport,
                timeout=args.timeout,
                connect_timeout=args.connect_timeout,
                as_json=args.json,
                emit_mcp_fallback=args.emit_mcp_fallback,
                devices=devices,
                tunnels=tunnels,
                global_fallback_url=global_fb_url,
                global_fallback_token=global_fb_token,
                has_devices_source=has_devices_source,
            )

        if args.command == "benchmark":
            return run_benchmark(
                target=args.device,
                iterations=args.iterations,
                sample_path=args.sample_path,
                timeout=args.timeout,
                connect_timeout=args.connect_timeout,
                as_json=args.json,
                devices=devices,
                tunnels=tunnels,
                has_devices_source=has_devices_source,
            )
    except IdentityConfigError as exc:
        secrets = _collect_secrets(devices, tunnels, global_fb_url, global_fb_token)
        print(f"Identity/argument error: {_sanitize_reason(str(exc), secrets)}", file=sys.stderr)
        return EXIT_IDENTITY_ERROR
    except Exception:
        print("Transport error: unexpected internal failure", file=sys.stderr)
        return EXIT_TRANSPORT_ERROR

    return EXIT_IDENTITY_ERROR


if __name__ == "__main__":
    sys.exit(main())

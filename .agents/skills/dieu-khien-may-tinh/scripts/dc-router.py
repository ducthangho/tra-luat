#!/usr/bin/env python3
"""Unified routing CLI for dieu-khien-may-tinh 4.2.

Routes Desktop Commander-compatible tool calls with priority:
  1. MCP HTTP bridge on the target, via Microsoft devtunnel or the user's own HTTPS endpoint
  2. Remote Desktop Commander fallback (direct HTTP endpoint if configured,
     or structured exit code 20 with fallback_required=true)

Standard library only (Python 3.10+).
"""

from __future__ import annotations

import argparse
import base64
import concurrent.futures
import fnmatch
import hashlib
import hmac
import http.client
import ipaddress
import json
import os
import queue
import re
import shutil
import socket
import ssl
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
import zlib
from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Any, Callable, NamedTuple

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent

VERSION = "4.2.0"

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
PORT_OWNER_TIMEOUT = 0.75
MAX_PORT_OWNER_BYTES = 16 * 1024
PC_HEADER = "x-dkmt-actual-computer"
HELLO_LIMIT = 5.0  # to say its name, once connected: the relay answers for a computer that is off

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


class WrongPc(BaseException):
    """The answer came from another computer: exit 3, and nothing more is sent anywhere.

    Not an `Exception`, so a broad handler on the way cannot turn it into a retry or a fallback.
    """

    def __init__(self, message: str, actual: str, transport: str, elapsed_ms: float) -> None:
        super().__init__(message)
        self.actual, self.transport, self.elapsed_ms = actual, transport, elapsed_ms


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
        ip = ipaddress.ip_address(h)
        # An IPv4 address inside IPv6, ::ffff:127.0.0.1, is no loopback for dkmt-router and dc-mcp-server.mjs either.
        return ip.is_loopback and getattr(ip, "ipv4_mapped", None) is None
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
    if parsed.path not in ("", "/") or parsed.query or "#" in candidate:
        raise IdentityConfigError("Invalid proxy URL configuration")
    return parsed.scheme, parsed.hostname, int(port), parsed.username, parsed.password


def _validate_proxy_for_url(url: str, alias: str | None = None) -> None:
    if not url:
        return
    parsed = urllib.parse.urlparse(url)
    _choose_proxy(parsed, parsed.port or (443 if parsed.scheme == "https" else 80), alias)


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


RESERVED_ALIASES = {"local", "mcp", "devices", "tunnels", "fallback_mcp", "config", "state", "creds"}
MIN_DIRECT_SECRET = 32
MAX_COOLDOWN_SEC = 300.0


def _home() -> Path:
    raw = os.environ.get("USERPROFILE") or os.environ.get("HOME") or ""
    return Path(raw) if raw.strip() else Path.home()


def _config_dir() -> Path:
    raw = os.environ.get("DKMT_CONFIG_DIR", "").strip()
    return Path(raw).expanduser() if raw else _home() / ".dkmt"


def _device_file_candidates() -> list[Path]:
    return [
        _config_dir() / "devices.json",
        SKILL_DIR / "references" / "devices.json",
        _home() / ".gemini" / "config" / "dkmt-devices.json",
    ]


def _tunnel_file_candidates() -> list[Path]:
    return [
        _config_dir() / "dkmt-devtunnels.json",
        _home() / ".gemini" / "config" / "dkmt-devtunnels.json",
    ]


class ProxySettings(NamedTuple):
    mode: str = "auto"
    url: str = ""
    no_proxy: tuple[str, ...] = ()
    use_system_proxy: bool = True
    connect_timeout_ms: int = 800
    cooldown_sec: int = 45


class AppConfig(NamedTuple):
    """Settings from config.json that matter to the calling side."""

    proxy: ProxySettings = ProxySettings()
    device_proxy: Mapping[str, ProxySettings] = MappingProxyType({})
    compression: bool = True
    cloud_bundle: Mapping[str, str] = MappingProxyType({})

    def proxy_for(self, alias: str | None) -> ProxySettings:
        return self.device_proxy.get((alias or "").lower(), self.proxy)


_APP = AppConfig()


def _config_error(why: str) -> IdentityConfigError:
    return IdentityConfigError(f"Invalid config.json: {why}")


def _section(obj: dict[str, Any], key: str) -> dict[str, Any]:
    val = obj.get(key)
    if val is None:
        return {}
    if not isinstance(val, dict):
        raise _config_error(f"{key} must be an object")
    return val


def _parse_proxy_settings(obj: dict[str, Any], base: ProxySettings) -> ProxySettings:
    changes: dict[str, Any] = {}

    def integer(key: str, low: int, high: int) -> int:
        val = obj[key]
        if isinstance(val, bool) or not isinstance(val, int) or not low <= val <= high:
            raise _config_error(f"{key} must be an integer from {low} to {high}")
        return val

    if obj.get("mode") is not None:
        mode = str(obj["mode"]).strip().lower()
        if mode not in {"auto", "direct", "manual"}:
            raise _config_error("proxy.mode must be auto, direct or manual")
        changes["mode"] = mode
    if obj.get("url") is not None:
        if not isinstance(obj["url"], str):
            raise _config_error("url must be a string")
        changes["url"] = obj["url"].strip()
    if "noProxy" in obj:
        items = obj["noProxy"] or []
        if not isinstance(items, list) or not all(isinstance(x, str) for x in items):
            raise _config_error("noProxy must be an array of strings")
        changes["no_proxy"] = tuple(items)
    if obj.get("useSystemProxy") is not None:
        if not isinstance(obj["useSystemProxy"], bool):
            raise _config_error("proxy.useSystemProxy must be true or false")
        changes["use_system_proxy"] = obj["useSystemProxy"]
    if obj.get("connectTimeoutMs") is not None:
        changes["connect_timeout_ms"] = integer("connectTimeoutMs", 50, 60_000)
    if obj.get("cooldownSec") is not None:
        changes["cooldown_sec"] = integer("cooldownSec", 0, 3600)
    return base._replace(**changes)


def load_app_config(config_file: str | None = None) -> AppConfig:
    """Read config.json. No file means defaults; an invalid file is a configuration error."""
    source: str | Path
    if config_file:
        source = Path(config_file).expanduser()
    elif os.environ.get("DKMT_CONFIG_JSON", "").strip():
        source = os.environ["DKMT_CONFIG_JSON"]
    else:
        source = _config_dir() / "config.json"
        if not source.is_file():
            return AppConfig()
    raw = _load_json_source(source, config_label="config.json")
    if not isinstance(raw, dict):
        raise _config_error("top level must be an object")
    if raw.get("version") not in (None, 1):
        raise _config_error("unsupported version")
    proxy = _parse_proxy_settings(_section(raw, "proxy"), ProxySettings())
    per_device: dict[str, ProxySettings] = {}
    for alias, entry in _section(raw, "devices").items():
        if not isinstance(entry, dict):
            raise _config_error("devices entries must be objects")
        if entry.get("proxy") is not None:
            per_device[str(alias).strip().lower()] = _parse_proxy_settings(_section(entry, "proxy"), proxy)
    mode = _section(raw, "compression").get("mode")
    if mode not in (None, "auto", "off"):
        raise _config_error("compression.mode must be auto or off")
    cloud = _section(raw, "cloudBundle")
    if not all(isinstance(cloud.get(k) or "", str) for k in ("url", "gdriveFileId", "file")):
        raise _config_error("cloudBundle entries must be strings")
    return AppConfig(proxy=proxy, device_proxy=per_device, compression=mode != "off", cloud_bundle=cloud)


def _names_match(a: str, b: str) -> bool:
    """Equal ignoring case, or one side is the 15-character NetBIOS cut of the other's DNS name."""
    x, y = a.strip().lower(), b.strip().lower()
    if not x or not y:
        return False
    short, long = sorted((x, y), key=len)
    return x == y or (len(short) == 15 and len(long) > 15 and long.startswith(short))


def _is_direct(tunnel: dict[str, str] | None) -> bool:
    return bool(tunnel) and tunnel.get("transportMode") == "direct"


def _is_configured(tunnel: dict[str, str] | None) -> bool:
    if not tunnel or not tunnel.get("url"):
        return False
    return bool(tunnel.get("localSecret") if _is_direct(tunnel) else tunnel.get("token"))


def _transport_label(tunnel: dict[str, str] | None) -> str:
    if tunnel and tunnel.get("loopback"):
        return "loopback"
    return "direct" if _is_direct(tunnel) else "devtunnel"


def _host_state_path() -> Path:
    raw = os.environ.get("DKMT_STATE_DIR", "").strip()
    primary = (Path(raw).expanduser() if raw else _home() / ".dkmt") / "dkmt-host-state.json"
    if raw or primary.is_file():
        return primary
    return _home() / ".gemini" / "config" / "dkmt-host-state.json"


def _usable_secret(secret: object) -> bool:
    """Same as `usable_secret` in rust/common/netroute.rs, for a value as stored."""
    return isinstance(secret, str) and re.fullmatch(r"[!-~]{32,}", secret) is not None


def _port_proof(secret: str, port: int, challenge: str, pc: str) -> str:
    """Same as `port_proof` in rust/common/netroute.rs."""
    text = f"dkmt-port-proof-v1\n{port}\n{challenge}\n{pc.strip().lower()}"
    return hmac.new(secret.encode("utf-8"), text.encode("utf-8"), hashlib.sha256).hexdigest()


def _port_owner(port: int, secret: str) -> str:
    """Lower-case computer name the bridge on this loopback port puts on every reply, or "".

    The bridge names itself even when it refuses a request without the secret. Same rules as
    `port_owner` in rust/common/netroute.rs: a well-formed HTTP answer, one name, one deadline, and a
    proof that the port knows `secret`, which is not sent here.
    """
    if not _usable_secret(secret):
        return ""
    deadline = time.monotonic() + PORT_OWNER_TIMEOUT
    challenge = os.urandom(32).hex()
    head = b""
    with socket.create_connection(("127.0.0.1", port), timeout=0.25) as sock:
        ask = f"GET /health HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nX-DKMT-Challenge: {challenge}\r\nConnection: close\r\n\r\n"
        sock.sendall(ask.encode())
        while b"\r\n\r\n" not in head:
            sock.settimeout(_remaining_timeout(deadline))
            chunk = sock.recv(4096)
            if not chunk or len(head) > MAX_PORT_OWNER_BYTES:
                return ""
            head += chunk
    status, *lines = head.split(b"\r\n\r\n", 1)[0].decode("utf-8", errors="replace").split("\r\n")
    if not re.match(r"HTTP/1\.[01] [2-5][0-9][0-9]( |$)", status):
        return ""
    names: set[str] = set()
    proof = ""
    for line in lines:
        key, colon, value = line.partition(":")
        if not colon or not key or key != key.strip():
            return ""
        if key.lower() == "x-dkmt-proof":
            proof = value.strip()
        if key.lower() == PC_HEADER:
            names.update(v.strip().lower() for v in value.split(","))
    if len(names) != 1:
        return ""
    name = names.pop()
    known = hmac.compare_digest(proof.encode(), _port_proof(secret, port, challenge, name).encode())
    return name if known else ""


def _same_pc_tunnel(device: dict[str, str], tunnel: dict[str, str] | None) -> dict[str, str] | None:
    """Loopback entry when the target is this very computer, else None (keep the usual channel).

    Same rules as `Loaded::same_pc_tunnel` in dkmt-router: exact name (no NetBIOS truncation),
    a host state file written by this PC, and a port that names this PC when asked without the
    secret. The state file of a dead host stays behind and something else may own the port by now.
    """
    if not tunnel or os.environ.get("DKMT_DISABLE_LOOPBACK") == "1":
        return None
    this_pc = socket.gethostname().strip().lower()
    if not this_pc or device["name"].strip().lower() != this_pc:
        return None
    try:
        state = json.loads(_host_state_path().read_text(encoding="utf-8-sig"))
        port, secret, pc = state["port"], state["localSecret"], state["pc"]
        if not _usable_secret(secret) or not isinstance(pc, str) or type(port) is not int:
            return None
        if pc.strip().lower() != this_pc or not 0 < port < 65536:
            return None
        if _port_owner(port, secret) != this_pc:
            return None
    except (OSError, ValueError, KeyError, TypeError, IdentityConfigError):
        return None
    return {
        **tunnel,
        "url": f"http://127.0.0.1:{port}",
        "token": "",
        "localSecret": secret,
        "transportMode": "direct",
        "loopback": "1",
    }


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
    items: list[str] = [os.environ.get(k, "").strip() for k in MASTER_KEY_VARS]
    _append_url_and_host(items, os.environ.get("DKMT_CREDS_URL", ""))
    _append_url_and_host(items, _APP.cloud_bundle.get("url") or "")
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
    proxies = [os.environ.get(k, "") for k in ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy")]
    proxies += [_APP.proxy.url, *(p.url for p in _APP.device_proxy.values())]
    for raw in filter(None, (p.strip() for p in proxies)):
        items.append(raw)
        userinfo, at, _host = raw.split("://", 1)[-1].rpartition("@")
        if at:
            items.append(userinfo)
            items.append(userinfo.partition(":")[2])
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


def _assert_alias_allowed(alias: str) -> None:
    if alias.strip().lower() in RESERVED_ALIASES:
        raise IdentityConfigError(f"Reserved device alias not allowed: {alias.strip().lower()}")


def load_devices(devices_file: str | None = None) -> tuple[list[dict[str, str]], bool]:
    """Return (devices_list, has_devices_source)."""
    sources: list[str | Path] = []
    if devices_file:
        sources.append(Path(devices_file).expanduser())
    elif os.environ.get("DKMT_DEVICES_JSON"):
        sources.append(os.environ["DKMT_DEVICES_JSON"])
    else:
        sources.extend(p for p in _device_file_candidates() if p.is_file())

    if not sources:
        return [], False

    return parse_devices(_load_json_source(sources[0], config_label="devices config")), True


def parse_devices(raw: Any) -> list[dict[str, str]]:
    """Validate a devices document."""
    items: list[Any]
    id_optional = False
    if isinstance(raw, list):
        items = raw
    elif isinstance(raw, dict) and isinstance(raw.get("devices"), list):
        items = raw["devices"]
        if raw.get("version") not in (None, 1, 2):
            raise IdentityConfigError("Unsupported devices JSON version")
        id_optional = raw.get("version") == 2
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
        gui = str(entry.get("preferredGui") or "").strip().lower()
        if id_optional and (not alias or not name):
            raise IdentityConfigError("Device entry missing alias or name")
        if not id_optional and (not alias or not name or not device_id):
            raise IdentityConfigError("Device entry missing alias, name, or deviceId")
        _assert_alias_allowed(alias)
        if gui not in {"", "anydesk", "crd", "ultraviewer"}:
            raise IdentityConfigError("preferredGui must be anydesk, crd or ultraviewer")
        _assert_no_control_chars(alias, "device alias")
        _assert_no_control_chars(name, "device name")
        _assert_no_control_chars(device_id, "deviceId")
        ak, nk, ik = alias.lower(), name.lower(), device_id.lower()
        if ak in seen_alias or nk in seen_name or (ik and ik in seen_id):
            raise IdentityConfigError("Duplicate alias, name, or deviceId in devices config")
        seen_alias.add(ak)
        seen_name.add(nk)
        seen_id.add(ik)
        devices.append({"alias": alias, "name": name, "deviceId": device_id})

    return devices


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
    else:
        for candidate in _tunnel_file_candidates():
            if candidate.is_file():
                data = _load_json_source(
                    candidate,
                    config_label="tunnels config",
                    check_devices_case_dups=True,
                )
                source_file_path = str(candidate.resolve())
                break
    return parse_tunnels(data, source_file_path, known_devices, os.environ)


def parse_tunnels(
    data: Any,
    source_file_path: str,
    known_devices: list[dict[str, str]] | None,
    env: Mapping[str, str],
) -> tuple[dict[str, dict[str, str]], str, str]:
    """Validate a tunnels document and merge the `DKMT_<ALIAS>_*` variables of `env` into it."""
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

        _assert_alias_allowed(alias)
        t_mode = str(val.get("transportMode") or "devtunnel").strip().lower()
        if t_mode not in {"devtunnel", "direct"}:
            raise IdentityConfigError("transportMode must be devtunnel or direct")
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
            "transportMode": t_mode,
            "_sourceFile": source_file_path,
        }

    # Merge env vars DKMT_<ALIAS>_URL / _TOKEN / _SECRET / _NAME
    aliases_to_check = set(by_alias.keys())
    if known_devices:
        for d in known_devices:
            aliases_to_check.add(d["alias"].lower())
    for env_key in env:
        for suffix in ("_URL", "_NAME"):
            if env_key.startswith("DKMT_") and env_key.endswith(suffix):
                mid = env_key[len("DKMT_") : -len(suffix)]
                if mid and mid.lower() not in RESERVED_ALIASES:
                    aliases_to_check.add(mid.lower())

    for alias_l in aliases_to_check:
        env_prefix = f"DKMT_{alias_l.upper()}_"
        env_url_raw = env.get(env_prefix + "URL", "").strip()
        env_tok = env.get(env_prefix + "TOKEN", "").strip()
        env_sec = env.get(env_prefix + "SECRET", "").strip()
        env_name = env.get(env_prefix + "NAME", "").strip()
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
        if _is_direct(entry) and (not entry["url"] or len(entry["localSecret"]) < MIN_DIRECT_SECRET):
            raise IdentityConfigError(
                f"Direct transport for {entry['alias']} requires url and a localSecret "
                f"of at least {MIN_DIRECT_SECRET} characters"
            )

    return by_alias, global_fallback_url, global_fallback_token


# -- cloud credential bundle -------------------------------------------------------------------------
#
# An encrypted GWSC1 file that fills an empty ~/.dkmt and supplies rotated connect tokens on machines
# without the devtunnel CLI. Inactive, without any network traffic, unless both a master key and a
# bundle location are configured. `dkmt-cloud-creds.py` shares this code.

MASTER_KEY_VARS = ("DKMT_MASTER_KEY", "TL_MASTER_KEY")
GWSC1_MAGIC = b"GWSC1"
CLOUD_MAX_BYTES = 1_048_576
CLOUD_REQUEST_TIMEOUT = 5.0
CLOUD_TOTAL_TIMEOUT = 10.0
CLOUD_REUSE_SEC = 15.0
CLOUD_POINTER = "references/cloud-bundle.json"
GIT_REFUSAL = (
    "Refusing to materialize cloud credentials inside a Git repository; set DKMT_CONFIG_DIR outside Git"
)


class CloudUnavailable(Exception):
    """No usable bundle was downloaded. Routing carries on without it."""


class CloudBundle(NamedTuple):
    rev: int
    updated_at: str
    raw_devices: Any
    raw_tunnels: dict[str, Any]
    tunnels: dict[str, dict[str, str]]


def _gwsc1_keys(master_key: str, salt: bytes) -> tuple[bytes, bytes]:
    dk = hashlib.pbkdf2_hmac("sha256", master_key.encode("utf-8"), salt, 200_000, dklen=64)
    return dk[:32], dk[32:]


def _gwsc1_xor(data: bytes, enc_key: bytes, nonce: bytes) -> bytes:
    blocks = range((len(data) + 31) // 32)
    stream = b"".join(hmac.digest(enc_key, nonce + ctr.to_bytes(8, "big"), "sha256") for ctr in blocks)
    return bytes(a ^ b for a, b in zip(data, stream))


def gwsc1_encrypt(plaintext: bytes, master_key: str, salt: bytes = b"", nonce: bytes = b"") -> bytes:
    """`salt` and `nonce` are random unless a test fixes them."""
    salt, nonce = salt or os.urandom(16), nonce or os.urandom(16)
    enc_key, mac_key = _gwsc1_keys(master_key, salt)
    body = GWSC1_MAGIC + salt + nonce + _gwsc1_xor(plaintext, enc_key, nonce)
    return body + hmac.digest(mac_key, body, "sha256")


def gwsc1_decrypt(blob: bytes, master_key: str) -> bytes:
    """Plaintext, only after the tag was verified. Errors carry no detail about the content."""
    if not 69 <= len(blob) <= CLOUD_MAX_BYTES or not blob.startswith(GWSC1_MAGIC):
        raise IdentityConfigError("Cannot decrypt cloud bundle: not a valid GWSC1 blob")
    body, tag = blob[:-32], blob[-32:]
    enc_key, mac_key = _gwsc1_keys(master_key, body[5:21])
    if not hmac.compare_digest(tag, hmac.digest(mac_key, body, "sha256")):
        raise IdentityConfigError("Cannot decrypt cloud bundle: wrong master key or corrupted data")
    return _gwsc1_xor(body[37:], enc_key, body[21:37])


def master_key() -> str:
    if os.environ.get("DKMT_DISABLE_CLOUD_CREDS") == "1":
        return ""
    own = os.environ.get("DKMT_MASTER_KEY", "").strip()
    if own:
        return own
    if os.environ.get("DKMT_ALLOW_TL_MASTER_KEY") == "1":
        return os.environ.get("TL_MASTER_KEY", "").strip()
    return ""


def check_cloud_url(raw: str) -> str:
    """HTTPS, or plain HTTP on loopback. Error texts never contain the URL."""
    url = raw.strip()
    _assert_header_safe_ascii(url, "cloud bundle URL")
    try:
        parsed = urllib.parse.urlsplit(url)
        _ = parsed.port
    except ValueError as exc:
        raise IdentityConfigError("Invalid cloud bundle URL") from exc
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise IdentityConfigError("Invalid cloud bundle URL: https:// address required")
    if "@" in parsed.netloc or "#" in url or " " in url:
        raise IdentityConfigError("Invalid cloud bundle URL: credentials, fragments and spaces are not allowed")
    if parsed.scheme == "http" and not _is_loopback_host(parsed.hostname):
        raise IdentityConfigError("Invalid cloud bundle URL: remote address must use https://")
    return url


def check_drive_id(raw: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_-]{10,128}", raw.strip()):
        raise IdentityConfigError("Invalid Google Drive file id for the cloud bundle")
    return raw.strip()


def drive_download_url(file_id: str) -> str:
    return f"https://drive.usercontent.google.com/download?id={check_drive_id(file_id)}&export=download&confirm=t"


def read_cloud_pointer() -> dict[str, Any]:
    path = SKILL_DIR / "references" / "cloud-bundle.json"
    if not path.is_file():
        return {}
    doc = _load_json_source(path, config_label=CLOUD_POINTER)
    if not isinstance(doc, dict) or doc.get("version") != 1:
        raise IdentityConfigError(f"Unsupported version in {CLOUD_POINTER}")
    return doc


def locate_cloud_bundle() -> tuple[str | Path, str] | None:
    """(URL or local path, label) of the first configured location."""

    def text(doc: Mapping[str, Any], key: str) -> str:
        val = doc.get(key)
        return val.strip() if isinstance(val, str) else ""

    env = {k: os.environ.get(k, "").strip() for k in ("DKMT_CREDS_FILE", "DKMT_CREDS_URL", "DKMT_CREDS_FILEID")}
    if env["DKMT_CREDS_FILE"]:
        return Path(env["DKMT_CREDS_FILE"]).expanduser(), "env:DKMT_CREDS_FILE"
    if env["DKMT_CREDS_URL"]:
        return check_cloud_url(env["DKMT_CREDS_URL"]), "env:DKMT_CREDS_URL"
    if env["DKMT_CREDS_FILEID"]:
        return drive_download_url(env["DKMT_CREDS_FILEID"]), "env:DKMT_CREDS_FILEID"
    for load, label in ((lambda: _APP.cloud_bundle, "config.json"), (read_cloud_pointer, CLOUD_POINTER)):
        doc = load()
        if text(doc, "url"):
            return check_cloud_url(text(doc, "url")), label
        if text(doc, "gdriveFileId"):
            return drive_download_url(text(doc, "gdriveFileId")), label
        if label == "config.json" and text(doc, "file"):
            return Path(text(doc, "file")).expanduser(), label
    return None


def is_inside_git_repo(path: Path) -> bool:
    """True when `path` or a directory above it holds `.git`, also after resolving links."""
    for base in {Path(os.path.abspath(path)), Path(os.path.realpath(path))}:
        if any((d / ".git").exists() for d in (base, *base.parents)):
            return True
    return False


def fetch_cloud_bundle_bytes(source: str | Path) -> bytes:
    """Raw GWSC1 blob. The only place that follows redirects: no credential is ever sent here."""
    if isinstance(source, Path):
        try:
            with open(source, "rb") as fh:
                blob = fh.read(CLOUD_MAX_BYTES + 1)
        except OSError as exc:
            raise CloudUnavailable("bundle file unreadable") from exc
    else:
        blob = _download_cloud_bundle(source)
    # A sign-in or error page is an outage, not a damaged bundle.
    if not blob.startswith(GWSC1_MAGIC):
        raise CloudUnavailable("the download is not a GWSC1 bundle")
    return blob


def _download_cloud_bundle(url: str) -> bytes:
    deadline = time.monotonic() + CLOUD_TOTAL_TIMEOUT
    headers = {"Accept": "application/octet-stream, */*", "User-Agent": "dc-router/4.2"}
    for _ in range(4):
        left = min(CLOUD_REQUEST_TIMEOUT, deadline - time.monotonic())
        if left <= 0:
            break
        try:
            status, resp_headers, data = _http_request(
                "GET", url, headers, connect_timeout=left, read_timeout=left, max_body=CLOUD_MAX_BYTES
            )
        except Exception as exc:  # noqa: BLE001 - any network failure means "not available"
            raise CloudUnavailable(f"download failed: {type(exc).__name__}") from exc
        if status == 200:
            return data
        if status not in (301, 302, 303, 307, 308):
            raise CloudUnavailable(f"http_{status}")
        try:
            target = check_cloud_url(urllib.parse.urldefrag(urllib.parse.urljoin(url, resp_headers["location"]))[0])
        except (KeyError, ValueError, IdentityConfigError) as exc:
            raise CloudUnavailable(f"redirect_rejected_http_{status}") from exc
        if target.lower().startswith("http:") and url.lower().startswith("https:"):
            raise CloudUnavailable(f"redirect_rejected_http_{status}")
        url = target
    raise CloudUnavailable("timeout or too many redirects")


def parse_cloud_bundle(plain: bytes) -> CloudBundle:
    label = "cloud bundle"
    try:
        doc = _parse_json_strict(plain.decode("utf-8"), config_label=label)
    except UnicodeDecodeError as exc:
        raise IdentityConfigError(f"Invalid {label}: not UTF-8") from exc
    if not isinstance(doc, dict) or type(doc.get("schema")) is not int or doc["schema"] != 1:
        raise IdentityConfigError(f"Invalid {label}: unsupported schema")
    if type(doc.get("rev")) is not int or not (1 <= doc["rev"] <= (1 << 64) - 1):
        raise IdentityConfigError(f"Invalid {label}: rev must be a positive 64-bit integer")
    if not isinstance(doc.get("tunnels"), dict):
        raise IdentityConfigError(f"Invalid {label}: missing tunnels")
    known = [] if doc.get("devices") is None else parse_devices(doc["devices"])
    # An empty environment: the bundle must be valid by itself.
    tunnels, _, _ = parse_tunnels(doc["tunnels"], "", known, {})
    updated = doc.get("updatedAt")
    return CloudBundle(
        doc["rev"], updated if isinstance(updated, str) else "", doc.get("devices"), doc["tunnels"], tunnels
    )


def _used_cloud_rev(cfg_dir: Path | None = None) -> int | None:
    try:
        u = json.loads(((cfg_dir or _config_dir()) / "dkmt-cloud-state.json").read_text(encoding="utf-8-sig"))["rev"]
        return u if type(u) is int and 1 <= u <= (1 << 64) - 1 else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _older_bundle_error(rev: int, used: int) -> IdentityConfigError:
    return IdentityConfigError(f"The cloud bundle has revision {rev}, older than revision {used} that this computer has used, and is not used. To go back on purpose: dkmt-cloud-creds.py pull --allow-older")


_CLOUD_LOCK = threading.Lock()
_CLOUD_LAST: tuple[tuple[str, str], float, CloudBundle | None] | None = None


def _pull_cloud_bundle(key: str, source: str | Path) -> CloudBundle:
    """Download, decrypt and validate. Parallel probes share one download."""
    global _CLOUD_LAST
    ident = (str(source), key)
    with _CLOUD_LOCK:
        if _CLOUD_LAST and _CLOUD_LAST[0] == ident and time.monotonic() - _CLOUD_LAST[1] < CLOUD_REUSE_SEC:
            if _CLOUD_LAST[2] is None:
                raise CloudUnavailable("recent download failed")
            return _CLOUD_LAST[2]
        try:
            blob = fetch_cloud_bundle_bytes(source)
        except CloudUnavailable:
            _CLOUD_LAST = (ident, time.monotonic(), None)
            raise
        bundle = parse_cloud_bundle(gwsc1_decrypt(blob, key))
        _CLOUD_LAST = (ident, time.monotonic(), bundle)
        return bundle


def write_private_json(path: Path, value: Any, held: tuple = (), raw: bool = False) -> None:
    """Atomic replacement, raising OSError once the lock `held` (path, code) is lost; mode 0600 on Unix."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.name}.tmp-")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(value if raw else (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        if held and not _owns_lock(*held):
            raise OSError("config lock lost, nothing written")
        os.replace(tmp_name, path)
    finally:
        Path(tmp_name).unlink(missing_ok=True)


def _path_present(path: Path) -> bool:
    try: path.lstat(); return True
    except FileNotFoundError: return False


def _snap_existing(path: Path) -> bytes | None:
    try: return path.read_bytes()
    except FileNotFoundError:
        if not _path_present(path): return None
        raise


def _restore_bytes(path: Path, old: bytes | None, held: tuple) -> None:
    if _owns_lock(*held):
        try: path.unlink(missing_ok=True) if old is None else write_private_json(path, old, held, raw=True)
        except OSError: pass


def write_cloud_state(bundle: CloudBundle, held: tuple = ()) -> None:
    state = {"rev": bundle.rev, "updatedAt": bundle.updated_at, "fetchedAtEpoch": int(time.time())}
    write_private_json(_config_dir() / "dkmt-cloud-state.json", state, held)


def materialize_cloud_bundle(bundle: CloudBundle, overwrite: bool = False, allow_older: bool = False) -> None:
    """Write the decrypted files; tunnels and state commit together under state + tunnels locks."""
    sf, df, target = (_config_dir() / n for n in ("dkmt-cloud-state.json", "devices.json", "dkmt-devtunnels.json"))
    target.parent.mkdir(parents=True, exist_ok=True); slock, lock = sf.with_name(sf.name + ".lock"), target.with_name(target.name + ".lock")
    scode = _acquire_lock(slock, 5.0)
    try:
        code = _acquire_lock(lock, 5.0)
        try:
            if not allow_older and (used := _used_cloud_rev(sf.parent)) is not None and bundle.rev < used: raise _older_bundle_error(bundle.rev, used)
            if not overwrite and any(_path_present(p) for p in _tunnel_file_candidates()): return
            write_devs = bundle.raw_devices is not None and (overwrite or not any(_path_present(p) for p in _device_file_candidates()))
            od0, ot0, os0 = (_snap_existing(df) if write_devs else None, _snap_existing(target), _snap_existing(sf))
            undo: list[tuple[Path, bytes | None, tuple]] = []
            try:
                if write_devs: undo.append((df, od0, (lock, code))); write_private_json(df, bundle.raw_devices, (lock, code))
                undo.append((target, ot0, (lock, code))); write_private_json(target, bundle.raw_tunnels, (lock, code))
                undo.append((sf, os0, (slock, scode))); write_cloud_state(bundle, (slock, scode))
            except Exception:
                for p, old, h in reversed(undo): _restore_bytes(p, old, h)
                raise
        finally: _release_lock(lock, code)
    finally: _release_lock(slock, scode)


def bootstrap_from_cloud(tunnels_file: str | None) -> None:
    """Fill an empty config directory. Only a bundle that is present but unusable is an error."""
    key = master_key()
    if not key or tunnels_file or os.environ.get("DKMT_TUNNELS_JSON"):
        return
    for name, value in os.environ.items():
        alias = name[len("DKMT_") : -len("_URL")] if name.startswith("DKMT_") and name.endswith("_URL") else ""
        if alias and alias.lower() not in RESERVED_ALIASES and value.strip():
            return
    if any(p.exists() for p in _tunnel_file_candidates()):
        return
    located = locate_cloud_bundle()
    if located is None:
        return
    if is_inside_git_repo(_config_dir()):
        raise IdentityConfigError(GIT_REFUSAL)
    try:
        materialize_cloud_bundle(_pull_cloud_bundle(key, located[0]))
    except (CloudUnavailable, OSError):
        return


def _bundle_with_fresh_token(tunnel: dict[str, str]) -> CloudBundle | None:
    """Bundle holding a usable token for this tunnel that differs from the current one."""
    key = master_key()
    if not key or is_inside_git_repo(_config_dir()):
        return None
    try:
        located = locate_cloud_bundle()
        bundle = _pull_cloud_bundle(key, located[0]) if located else None
    except (CloudUnavailable, IdentityConfigError):
        return None
    entry = bundle.tunnels.get(tunnel["alias"].lower()) if bundle else None
    if not entry or entry["url"] != tunnel["url"] or _is_direct(entry):
        return None
    if not entry["token"] or entry["token"] == tunnel.get("token") or _jwt_is_expiring(entry["token"], 0):
        return None
    return bundle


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


def _bypass_entry_matches(raw_entry: str, host_l: str, port: int) -> bool:
    entry = raw_entry.strip().lower()
    if not entry:
        return False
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
        return False
    if "*" in entry_host:
        return fnmatch.fnmatchcase(host_l, entry_host)
    bare = entry_host.removeprefix(".")
    return host_l == bare or host_l.endswith("." + bare)


def _read_system_proxy() -> tuple[str, str]:
    """(ProxyServer, ProxyOverride) of the current Windows user; empty when disabled."""
    if os.name != "nt":
        return "", ""
    import winreg

    path = r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path) as key:

            def value(name: str) -> Any:
                try:
                    return winreg.QueryValueEx(key, name)[0]
                except OSError:
                    return ""

            if value("ProxyEnable") != 1:
                return "", ""
            return str(value("ProxyServer") or ""), str(value("ProxyOverride") or "")
    except OSError:
        return "", ""


def _system_proxy_server(server: str, scheme: str) -> str:
    """`host:port` for every scheme, or the matching entry of `http=...;https=...`."""
    if "=" not in server:
        return server.strip()
    for part in server.split(";"):
        key, _, val = part.partition("=")
        if key.strip().lower() == scheme:
            return val.strip()
    return ""


def _system_proxy_bypasses(override: str, host_l: str, port: int) -> bool:
    for raw in override.split(";"):
        entry = raw.strip().lower()
        if entry == "<local>":
            if "." not in host_l and ":" not in host_l:
                return True
            continue
        entry = entry.split("://", 1)[-1]
        if ("*" in entry and _bypass_entry_matches(entry, host_l, port)) or (entry and entry == host_l):
            return True
    return False


def _choose_proxy(parsed: urllib.parse.ParseResult, port: int, alias: str | None) -> tuple[str | None, bool]:
    """Return (proxy_url or None, may_go_direct). Loopback never uses a proxy.

    A malformed proxy URL that applies to this target raises instead of being bypassed.
    """
    hostname = parsed.hostname or ""
    cfg = _APP.proxy_for(alias)
    if _is_loopback_host(hostname) or cfg.mode == "direct":
        return None, True
    host_l = hostname.strip().strip("[]").lower()
    if any(_bypass_entry_matches(e, host_l, port) for e in cfg.no_proxy):
        return None, True
    if cfg.mode == "manual":
        if not cfg.url:
            raise IdentityConfigError("proxy.mode is manual but proxy.url is empty")
        _parse_proxy_url_safe(cfg.url)
        return cfg.url, False
    env_bypass = os.environ.get("NO_PROXY") or os.environ.get("no_proxy") or ""
    if any(_bypass_entry_matches(e, host_l, port) for e in env_bypass.split(",")):
        return None, True
    keys = ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy")
    if parsed.scheme != "https":
        keys = keys[2:]
    chosen = cfg.url or next((os.environ[k] for k in keys if os.environ.get(k, "").strip()), "")
    if chosen:
        _parse_proxy_url_safe(chosen)
        return chosen, True
    if cfg.use_system_proxy:
        server, override = _read_system_proxy()
        chosen = _system_proxy_server(server, parsed.scheme)
        if chosen and not _system_proxy_bypasses(override, host_l, port):
            try:
                _parse_proxy_url_safe(chosen)
                return chosen, True
            except IdentityConfigError:
                pass  # A malformed system value is outside this tool's control.
    return None, True


class ProxyUnreachable(ConnectionError):
    """Network failure before the proxy tunnel existed, so going direct is allowed in auto mode."""


_COOLDOWN: dict[str, tuple[float, float]] = {}
_COOLDOWN_LOCK = threading.Lock()


def _proxy_in_cooldown(key: str) -> bool:
    with _COOLDOWN_LOCK:
        return _COOLDOWN.get(key, (0.0, 0.0))[0] > time.monotonic()


def _mark_proxy_dead(key: str, base: float) -> None:
    if base <= 0:
        return
    with _COOLDOWN_LOCK:
        previous = _COOLDOWN.get(key)
        period = min(MAX_COOLDOWN_SEC, previous[1] * 2 if previous else base)
        _COOLDOWN[key] = (time.monotonic() + period, period)


def _connect_tcp(host: str, port: int, timeout: float) -> socket.socket:
    """TCP connect whose DNS lookup and per-address attempts share one deadline."""
    deadline = time.monotonic() + timeout
    box: queue.Queue[Any] = queue.Queue()

    def lookup() -> None:
        try:
            box.put(socket.getaddrinfo(host, port, type=socket.SOCK_STREAM))
        except Exception as exc:  # noqa: BLE001 - handed to the waiting thread
            box.put(exc)

    threading.Thread(target=lookup, daemon=True).start()
    try:
        found = box.get(timeout=timeout)
    except queue.Empty:
        raise TimeoutError("DNS lookup timed out") from None
    if isinstance(found, Exception):
        raise found
    last: Exception = OSError("no addresses")
    for i, (family, kind, proto, _name, addr) in enumerate(found):
        left = deadline - time.monotonic()
        if left <= 0:
            raise TimeoutError("Connect timed out")
        sock = socket.socket(family, kind, proto)
        try:
            sock.settimeout(left / (len(found) - i))
            sock.connect(addr)
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            return sock
        except OSError as exc:
            sock.close()
            last = exc
    raise last


def _open_https(
    target_host: str,
    target_port: int,
    proxy_url: str | None,
    may_go_direct: bool,
    settings: ProxySettings,
    connect_timeout: float,
) -> ssl.SSLSocket:
    """TLS socket to the target, via the proxy when one applies.

    In auto mode an unreachable proxy is skipped and rested for a while. An answer from the proxy
    (403, 407, ...) is policy and never bypassed. Without `may_go_direct` (manual mode) a proxy that
    fails is an error. Targets that need no proxy at all come here without `proxy_url`.
    """

    def direct() -> ssl.SSLSocket:
        deadline = time.monotonic() + connect_timeout
        sock = _connect_tcp(target_host, target_port, connect_timeout)
        return _wrap_tls(sock, target_host, deadline)

    if not proxy_url:
        return direct()
    _scheme, p_host, p_port, _user, _pw = _parse_proxy_url_safe(proxy_url)
    key = f"{p_host.lower()}:{p_port}"
    if may_go_direct and _proxy_in_cooldown(key):
        return direct()
    try:
        sock = _open_https_via_connect_proxy(
            proxy_url, target_host, target_port, connect_timeout, settings.connect_timeout_ms / 1000.0
        )
    except ProxyUnreachable:
        if not may_go_direct:
            raise
        _mark_proxy_dead(key, float(settings.cooldown_sec))
        return direct()
    with _COOLDOWN_LOCK:
        _COOLDOWN.pop(key, None)
    return sock


def _wrap_tls(sock: socket.socket, target_host: str, deadline: float) -> ssl.SSLSocket:
    try:
        sock.settimeout(_remaining_timeout(deadline))
        return ssl.create_default_context().wrap_socket(sock, server_hostname=target_host)
    except Exception:
        sock.close()
        raise


def _open_https_via_connect_proxy(
    proxy_url: str,
    target_host: str,
    target_port: int,
    connect_timeout: float,
    proxy_timeout: float,
) -> ssl.SSLSocket:
    _scheme, p_host, p_port, p_user, p_pass = _parse_proxy_url_safe(proxy_url)
    connect_target = f"[{target_host}]:{target_port}" if ":" in target_host else f"{target_host}:{target_port}"
    lines = [f"CONNECT {connect_target} HTTP/1.1", f"Host: {connect_target}"]
    if p_user is not None:
        user = urllib.parse.unquote(p_user)
        pw = urllib.parse.unquote(p_pass or "")
        token = base64.b64encode(f"{user}:{pw}".encode("utf-8")).decode("ascii")
        lines.append(f"Proxy-Authorization: Basic {token}")
    req_bytes = ("\r\n".join(lines) + "\r\n\r\n").encode("latin-1")

    deadline = time.monotonic() + connect_timeout
    buf = bytearray()
    try:
        sock = _connect_tcp(p_host, p_port, min(proxy_timeout, connect_timeout))
    except OSError as exc:
        raise ProxyUnreachable(f"proxy_unreachable: {type(exc).__name__}") from exc
    try:
        try:
            sock.settimeout(_remaining_timeout(deadline))
            sock.sendall(req_bytes)
            while b"\r\n\r\n" not in buf:
                if len(buf) > MAX_PROXY_HEADER_BYTES:
                    raise http.client.HTTPException("Proxy CONNECT response header too large")
                sock.settimeout(_remaining_timeout(deadline))
                # The proxy stays silent until the client speaks TLS, so nothing is over-read.
                chunk = sock.recv(4096)
                if not chunk:
                    raise ConnectionError("Proxy closed connection during CONNECT")
                buf.extend(chunk)
        except OSError as exc:
            if buf:
                raise http.client.HTTPException("proxy_connect_incomplete_response") from exc
            raise ProxyUnreachable(f"proxy_unreachable: {type(exc).__name__}") from exc
        status_line = buf.split(b"\r\n", 1)[0].decode("latin-1", errors="replace")
        parts = status_line.split(" ", 2)
        if len(parts) < 2 or parts[1] != "200":
            code = parts[1] if len(parts) >= 2 and parts[1].isdigit() else "unknown"
            raise http.client.HTTPException(f"proxy_connect_http_{code}")
    except Exception:
        sock.close()
        raise
    return _wrap_tls(sock, target_host, deadline)


def _gunzip_limited(data: bytes, limit: int) -> bytes:
    """Inflate one gzip member, stopping once `limit` is exceeded and checking CRC32/ISIZE."""
    dec = zlib.decompressobj(wbits=31)
    try:
        out = dec.decompress(data, limit + 1)
    except zlib.error as exc:
        raise http.client.HTTPException("invalid_gzip_response") from exc
    if len(out) > limit:
        raise http.client.HTTPException("response_body_too_large")
    if not dec.eof or dec.unused_data:
        raise http.client.HTTPException("invalid_gzip_response")
    return out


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


def _read_body_with_deadline(
    resp: http.client.HTTPResponse, sock: socket.socket | None, deadline: float, limit: int
) -> bytes:
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = _read_single_chunk(resp, sock, deadline)
        if not chunk:
            break
        total += len(chunk)
        if total > limit:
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
    alias: str | None = None,
    max_body: int = MAX_RESPONSE_BYTES,
) -> tuple[int, dict[str, str], bytes]:
    """Perform HTTP/HTTPS request with total deadline, no redirects, and proxy CONNECT support.

    `_wire_bytes` and `_body_bytes` in the returned headers give the body size before and after
    gzip decoding. Raises exceptions tagged with `.dkmt_stage = 'pre_exec' | 'post_send'` and
    `.dkmt_headers`, the headers that had already arrived.
    """
    _validate_endpoint_url(url, "endpoint")
    parsed = urllib.parse.urlparse(url)
    target_host = parsed.hostname or ""
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    path = parsed.path or "/"
    if parsed.query:
        path = f"{path}?{parsed.query}"

    proxy_url, may_go_direct = _choose_proxy(parsed, port, alias)
    settings = _APP.proxy_for(alias)
    conn: http.client.HTTPConnection | None = None
    sock: socket.socket | None = None
    phase = "pre_exec"
    resp_headers: dict[str, str] = {}

    try:
        if parsed.scheme == "https":
            tls_sock = _open_https(target_host, port, proxy_url, may_go_direct, settings, connect_timeout)
            conn = http.client.HTTPSConnection(target_host, port, timeout=read_timeout)
            conn.sock = tls_sock
        else:
            conn = http.client.HTTPConnection(
                target_host,
                port,
                timeout=connect_timeout,
            )
            conn.connect()

        sock = conn.sock
        # Connecting had its own budget; this one covers sending and the whole answer.
        total_deadline = time.monotonic() + read_timeout
        if sock is not None:
            sock.settimeout(read_timeout)

        # Sending request marks boundary to post_send for POST calls
        phase = "post_send" if method.upper() == "POST" else "pre_exec"
        conn.request(method, path, body=body, headers=headers)
        if sock is not None:
            sock.settimeout(_remaining_timeout(total_deadline))
        resp = conn.getresponse()
        for k, v in resp.getheaders():
            k = k.lower()
            resp_headers[k] = f"{resp_headers[k]}, {v}" if k in resp_headers else v
        media_type = resp_headers.get("content-type", "").split(";", 1)[0].strip().lower()
        coding = resp_headers.get("content-encoding", "").strip().lower()
        if (
            media_type == "text/event-stream"
            and 200 <= resp.status < 300
            and expected_rpc_id is not None
            and coding in ("", "identity")
        ):
            data = _read_sse_until_match(resp, sock, total_deadline, expected_rpc_id)
            resp_headers["content-type"] = "application/json; charset=utf-8"
        else:
            data = _read_body_with_deadline(resp, sock, total_deadline, max_body)
        resp_headers["_wire_bytes"] = str(len(data))
        if coding in ("gzip", "x-gzip"):
            data = _gunzip_limited(data, max_body)
        elif coding not in ("", "identity"):
            raise http.client.HTTPException("unsupported_content_encoding")
        resp_headers["_body_bytes"] = str(len(data))
        return resp.status, resp_headers, data
    except Exception as exc:
        setattr(exc, "dkmt_stage", phase)
        setattr(exc, "dkmt_headers", resp_headers)
        raise
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass


def _parse_body_object(raw: bytes, content_type: str, expected_id: Any = 1) -> dict[str, Any] | None:
    """JSON object of a response body, or the matching JSON-RPC message of an event stream."""
    try:
        text = raw.decode("utf-8")
        obj = json.loads(text)
        return obj if isinstance(obj, dict) else None
    except UnicodeDecodeError:
        return None
    except (ValueError, RecursionError):
        pass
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
        return flush_event()
    return None


def _as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _parse_executed_false(obj: Any) -> tuple[bool, str]:
    body = _as_dict(obj)
    err = body.get("error")
    if body.get("executed") is not False and _as_dict(_as_dict(err).get("data")).get("executed") is not False:
        return False, ""
    return True, str(_as_dict(err).get("message") or (err if isinstance(err, str) else ""))


def _build_tunnel_headers(tunnel: dict[str, str], expected_pc: str | None = None) -> dict[str, str]:
    headers = {"Accept": "application/json, text/event-stream"}
    if _APP.compression:
        headers["Accept-Encoding"] = "gzip"
    if not _is_direct(tunnel):
        headers["X-Tunnel-Authorization"] = f"tunnel {tunnel['token']}"
        headers["X-Tunnel-Skip-AntiPhishing-Page"] = "true"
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


# The host's file guard; Remote Desktop Commander knows neither of its arguments.
GUARD_ARGS = ("expected_sha256", "want_sha256")
GUARDED_TOOLS = {"write_file", "edit_block", "write_pdf", "move_file"}
NO_GUARD = "Remote Desktop Commander không có khóa: không so băm, không lưu bản cũ"


def _print_guard_notes(result: Any, tool_name: str = "") -> None:
    """Hash and warnings go to stderr: stdout stays the tool's own text."""
    meta = _as_dict(_as_dict(result).get("_dkmt"))
    if meta.get("sha256"):
        print(f"[dkmt] sha256: {meta['sha256']}", file=sys.stderr)
    for text in meta.get("warnings") or []:
        print(f"[dkmt] {text}", file=sys.stderr)
    if tool_name in GUARDED_TOOLS:
        print(f"[dkmt] {NO_GUARD}", file=sys.stderr)


def _identity_places(body: Any) -> list[dict[str, Any]]:
    """The parts of a /health, tool or error body where a bridge says who it is."""
    top = _as_dict(body)
    err = _as_dict(top.get("error"))
    return [top, err, _as_dict(err.get("data")), _as_dict(_as_dict(top.get("result")).get("_dkmt"))]


def _answer_names(resp_headers: dict[str, str], body: Any) -> list[str]:
    """Every computer name an answer carries."""
    header = resp_headers.get(PC_HEADER, "")
    try:
        header = header.encode("latin-1").decode("utf-8")  # http.client decodes headers as Latin-1
    except UnicodeError:
        pass
    found: list[Any] = list(header.split(","))
    found += [place.get(key) for place in _identity_places(body) for key in ("pc", "actualPc")]
    return [n.strip() for n in found if isinstance(n, str) and n.strip()]


def _detect_actual_pc(resp_headers: dict[str, str], body: Any) -> str:
    return next(iter(_answer_names(resp_headers, body)), "")


def _ask(
    method: str,
    url: str,
    headers: dict[str, str],
    expected_pc: str,
    transport: str,
    **options: Any,
) -> tuple[int, dict[str, str], dict[str, Any] | None]:
    """`_http_request` to a computer: (status, headers, JSON body or None).

    The only place that checks who answered. It looks at every status and body, and at the headers
    of an answer whose body never arrived, and raises `WrongPc` when any name is not `expected_pc`.
    """
    t0 = time.perf_counter()

    def check(resp_headers: dict[str, str], body: Any) -> None:
        names = _answer_names(resp_headers, body)
        other = next((n for n in names if not _names_match(n, expected_pc)), "")
        codes = {str(place.get("code")).upper() for place in _identity_places(body)}
        if other:
            message = f"Wrong PC: expected {expected_pc}, actual {other}"
        elif codes & {"-32003", "WRONG_PC"}:
            message = str(_as_dict(_as_dict(body).get("error")).get("message") or "Wrong PC")
        else:
            return
        sent = [headers.get("X-DKMT-Secret", "")]
        sent += [headers.get(k, "").partition(" ")[2] for k in ("X-Tunnel-Authorization", "Authorization")]
        actual = other or (names[0] if names else expected_pc)
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
        raise WrongPc(_sanitize_reason(message, sent), _sanitize_reason(actual, sent), transport, elapsed_ms)

    try:
        status, resp_headers, raw = _http_request(method, url, headers, **options)
    except Exception as exc:
        check(getattr(exc, "dkmt_headers", {}), None)
        raise
    body = _parse_body_object(raw, resp_headers.get("content-type", ""))
    check(resp_headers, body)
    return status, resp_headers, body


_DEVTUNNEL_URL_ID_RE = re.compile(
    r"^https://([a-z0-9][a-z0-9-]*)-\d+\.([a-z0-9]+)\.devtunnels\.ms(?:/|$)",
    re.IGNORECASE,
)
_DEVTUNNEL_TID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*\.[a-z0-9]+$", re.IGNORECASE)


def _extract_tunnel_id_for_refresh(tunnel: dict[str, str] | None) -> str:
    if not tunnel or _is_direct(tunnel):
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
    local_bin = _home() / ".local" / "bin" / ("devtunnel.exe" if os.name == "nt" else "devtunnel")
    if local_bin.is_file():
        return str(local_bin)
    found = shutil.which("devtunnel.exe" if os.name == "nt" else "devtunnel") or shutil.which("devtunnel")
    return found or ""


def _stale(path: Path) -> bool:
    try:
        return time.time() - path.stat().st_mtime > 15.0
    except OSError:
        return False


def _owns_lock(lock: Path, code: str) -> bool:
    try:
        return lock.read_text(encoding="ascii") == code
    except (OSError, ValueError):
        return False


def _remove_lock(lock: Path, may_remove: Callable[[], bool]) -> bool:
    """Remove `<file>.lock` only while holding `<file>.lock.gd`; False when the guard is taken."""
    guard = lock.with_name(lock.name + ".gd")
    try:
        os.close(os.open(guard, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    except OSError:
        return False
    try:
        if may_remove():
            lock.unlink(missing_ok=True)
    finally:
        guard.unlink(missing_ok=True)
    return True


def _release_lock(lock: Path, code: str) -> None:
    for _ in range(50):
        if _remove_lock(lock, lambda: _owns_lock(lock, code)):
            return
        time.sleep(0.02)


def _acquire_lock(lock: Path, wait: float = 3.0) -> str:
    """Create `<file>.lock` with a random owner code, as dkmt-router and dkmt-hostd do."""
    code = os.urandom(16).hex()
    deadline = time.monotonic() + wait
    while True:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, code.encode("ascii"))
            os.close(fd)
            return code
        except (FileExistsError, PermissionError):
            if _stale(lock):
                _remove_lock(lock, lambda: _stale(lock))
            if time.monotonic() >= deadline:
                guard = lock.with_name(lock.name + ".gd")
                if _stale(guard):
                    print(f"[dkmt] leftover lock guard, delete it by hand: {guard}", file=sys.stderr)
                raise
            time.sleep(0.02)


def _persist_refreshed_token_to_file(source_file: str, alias: str, new_token: str) -> None:
    if not source_file:
        return
    p = Path(source_file)
    if not p.is_file():
        return
    lock = p.with_name(p.name + ".lock")
    try:
        code = _acquire_lock(lock)
    except OSError:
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
            if os.name != "nt":
                os.chmod(tmp_path, p.stat().st_mode & 0o777)
            if _owns_lock(lock, code):
                os.replace(tmp_path, p)
        finally:
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
    except Exception:
        pass
    finally:
        _release_lock(lock, code)


SIGNER = "$s = Get-AuthenticodeSignature -LiteralPath $env:DKMT_EXE; [Console]::Write([string]$s.Status + '|'); if ($s.SignerCertificate) { [Console]::Write($s.SignerCertificate.GetNameInfo('SimpleName', $false)) }"

def _not_from_microsoft(exe: str) -> str:
    """Why devtunnel.exe may not be started, or "". The host checks the same; other systems have no such signature."""
    if os.name != "nt": return ""
    shell = Path(os.environ.get("SystemRoot") or r"C:\Windows") / r"System32\WindowsPowerShell\v1.0\powershell.exe"
    env = {k: v for k, v in os.environ.items() if k.upper() != "PSMODULEPATH"}
    try:
        done = subprocess.run([str(shell), "-NoProfile", "-NonInteractive", "-Command", SIGNER], env={**env, "DKMT_EXE": exe}, timeout=20.0, stdin=subprocess.DEVNULL, capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
    except (OSError, subprocess.TimeoutExpired) as e: return f"its signature could not be checked ({type(e).__name__})"
    if done.returncode != 0: return f"its signature could not be checked (exit {done.returncode})"
    said = done.stdout.decode("utf-8", "replace").rstrip("\r\n")
    if said == "Valid|Microsoft Corporation": return ""
    return f"it has no valid signature of Microsoft Corporation ({said[:80]})" if said.partition("|")[0] else "its signature could not be checked"

def _mint_connect_token(tunnel: dict[str, str]) -> str:
    """Fresh 24h connect token from the local devtunnel CLI, if it is signed in to the owner account."""
    tid = _extract_tunnel_id_for_refresh(tunnel)
    exe = _find_devtunnel_cli() if tid else ""
    if not exe:
        return ""
    if why := _not_from_microsoft(exe):
        msg, err = f"[dkmt] {exe}: {why}; it is not asked for a new token\n", sys.stderr
        if err is not None and not getattr(err, "closed", False):
            try: fd = err.fileno()
            except Exception: fd = None
            try: os.write(fd, msg.encode("utf-8", "backslashreplace")) if fd is not None else (err.write(msg), err.flush())
            except Exception: pass
        return ""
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
        if cp.returncode != 0:
            return ""
        obj, _ = json.JSONDecoder().raw_decode(cp.stdout[cp.stdout.index("{") :])
        new_tok = str(obj.get("token") or obj.get("accessToken") or "").strip()
        _assert_header_safe_ascii(new_tok, "refreshed tunnel token")
        return new_tok
    except Exception:
        return ""


def _commit_cloud_refresh(bundle: CloudBundle, source_file: str, alias: str, new_tok: str) -> bool:
    cfg_dir, slock = _config_dir(), _config_dir() / "dkmt-cloud-state.json.lock"
    if is_inside_git_repo(cfg_dir): return False
    try: cfg_dir.mkdir(parents=True, exist_ok=True); scode = _acquire_lock(slock, 5.0)
    except OSError: return False
    try:
        try: _snap_existing(cfg_dir / "dkmt-cloud-state.json")
        except OSError: return False
        if (_used_cloud_rev(cfg_dir) or 0) > bundle.rev: return False
        if not source_file:
            try: write_cloud_state(bundle, (slock, scode)); return True
            except OSError: return False
        p = Path(source_file); plock = p.with_name(p.name + ".lock")
        if not p.is_file() or is_inside_git_repo(p): return False
        try: pcode = _acquire_lock(plock, 5.0)
        except OSError: return False
        try:
            old_src = p.read_bytes(); raw = json.loads(old_src.decode("utf-8-sig")); devs = raw.get("devices") if isinstance(raw, dict) else None
            if (hit := next((v for k, v in (devs.items() if isinstance(devs, dict) else ()) if str(k).strip().lower() == alias.lower() and isinstance(v, dict)), None)) is None: return False
            hit["token"] = new_tok; write_private_json(p, raw, (plock, pcode))
            try: write_cloud_state(bundle, (slock, scode)); return True
            except OSError: _restore_bytes(p, old_src, (plock, pcode)); return False
        except (OSError, ValueError): return False
        finally: _release_lock(plock, pcode)
    finally: _release_lock(slock, scode)


def _try_auto_refresh_tunnel_token(
    tunnel: dict[str, str] | None,
    secrets: list[str] | None = None,
) -> bool:
    """Replace a refused or expiring connect token: local devtunnel CLI first, then the cloud bundle."""
    if not tunnel or _is_direct(tunnel) or os.environ.get("DKMT_DISABLE_TOKEN_AUTOREFRESH") == "1":
        return False
    source_file = str(tunnel.get("_sourceFile") or "")
    bundle = None
    new_tok = _mint_connect_token(tunnel)
    if not new_tok or new_tok == tunnel.get("token"):
        bundle = _bundle_with_fresh_token(tunnel)
        if bundle is None:
            return False
        new_tok = bundle.tunnels[tunnel["alias"].lower()]["token"]
        if not _commit_cloud_refresh(bundle, source_file, tunnel.get("alias", ""), new_tok):
            return False
    tunnel["token"] = new_tok
    if secrets is not None and new_tok not in secrets:
        secrets.append(new_tok)
    if bundle is None:
        _persist_refreshed_token_to_file(source_file, tunnel.get("alias", ""), new_tok)
    return True


def _probe_single_device(
    device: dict[str, str],
    tunnel: dict[str, str] | None,
    timeout: float,
) -> dict[str, Any]:
    alias = device["alias"]
    name = device["name"]
    if not _is_configured(tunnel):
        return {
            "alias": alias,
            "name": name,
            "devtunnel_status": "Unconfigured",
            "online": False,
            "elapsed_ms": None,
            "preferred_transport": "desktop-commander-mcp",
        }

    local = _same_pc_tunnel(device, tunnel)
    if local:
        found = _probe_channel(device, local, timeout)
        if found["online"] or found["preferred_transport"] == "blocked-wrong-pc":
            return found
    return _probe_channel(device, tunnel, timeout)


def _refresh_if_expiring(tunnel: dict[str, str], secrets: list[str] | None) -> None:
    if not _is_direct(tunnel) and _jwt_is_expiring(tunnel.get("token", "")):
        _try_auto_refresh_tunnel_token(tunnel, secrets)


def _relay_refused_token(status: int, resp_headers: dict[str, str], body: Any) -> bool:
    """401 from the relay itself, not from the host behind it: the connect token was refused."""
    return status == 401 and not _detect_actual_pc(resp_headers, body)


def _request_health(
    device: dict[str, str],
    tunnel: dict[str, str],
    connect_timeout: float,
    read_timeout: float,
    secrets: list[str] | None = None,
) -> tuple[int, dict[str, Any], str, float, bool]:
    """GET /health as (status, JSON body, computer name, elapsed_ms, a 401 renewed the connect token)."""
    _refresh_if_expiring(tunnel, secrets)

    def get() -> tuple[int, dict[str, str], dict[str, Any] | None, float]:
        t0 = time.perf_counter()
        found = _ask(
            "GET",
            tunnel["url"] + "/health",
            _build_tunnel_headers(tunnel),
            device["name"],
            _transport_label(tunnel),
            connect_timeout=connect_timeout,
            read_timeout=read_timeout,
            alias=device["alias"],
        )
        return (*found, round((time.perf_counter() - t0) * 1000, 1))

    status, resp_headers, body, elapsed_ms = get()
    renewed = _relay_refused_token(status, resp_headers, body) and _try_auto_refresh_tunnel_token(tunnel, secrets)
    if renewed:
        status, resp_headers, body, elapsed_ms = get()
    return status, _as_dict(body), _detect_actual_pc(resp_headers, body), elapsed_ms, renewed


def _say_hello(
    device: dict[str, str], tunnel: dict[str, str], connect_timeout: float, read_timeout: float, secrets: list[str] | None
) -> tuple[str, bool]:
    """Why a tool must not be sent ("" when the computer gave its name), and whether a 401 renewed the token."""
    renewed = False
    try:
        read_timeout = min(read_timeout, HELLO_LIMIT)
        status, _, pc, _, renewed = _request_health(device, tunnel, connect_timeout, read_timeout, secrets)
        if pc:
            return "", renewed
        if status == 401:
            return "http_401", renewed
        why = f"http_{status} without a computer name"
    except IdentityConfigError as exc:
        return str(exc), renewed
    except Exception as exc:
        why = "devtunnel_timeout" if isinstance(exc, TimeoutError) else f"connection_error: {type(exc).__name__}"
        why = str(exc) if isinstance(exc, ProxyUnreachable) else why
    return f"host_unreachable: máy có thể đã tắt, ngủ hoặc mất mạng; {why}", renewed


def _probe_channel(device: dict[str, str], tunnel: dict[str, str], timeout: float) -> dict[str, Any]:
    out: dict[str, Any] = {
        "alias": device["alias"],
        "name": device["name"],
        "devtunnel_status": "Offline",
        "online": False,
        "elapsed_ms": None,
        "preferred_transport": "desktop-commander-mcp",
    }
    try:
        status, payload, actual_pc, elapsed_ms, _ = _request_health(device, tunnel, timeout, timeout)
    except WrongPc as wrong:
        out.update(
            devtunnel_status="Misconfigured (Wrong PC)",
            elapsed_ms=wrong.elapsed_ms,
            preferred_transport="blocked-wrong-pc",
        )
        return out
    except Exception:
        return out
    out["elapsed_ms"] = elapsed_ms
    if status != 200:
        redirect = 300 <= status < 400
        out["devtunnel_status"] = f"Offline (Redirect HTTP {status} blocked)" if redirect else f"Offline (HTTP {status})"
        return out
    if payload.get("ok") is not True or not actual_pc:
        return out
    ready = payload.get("mcpReady") is True
    version, tools = payload.get("dcVersion"), payload.get("toolsCount")
    out["dc_version"] = version if isinstance(version, str) else ""
    out["mcp_ready"] = ready
    out["tools_count"] = tools if type(tools) is int else 0
    if ready:
        out["online"] = True
        out["devtunnel_status"] = f"Online ({elapsed_ms:.1f} ms)"
        out["preferred_transport"] = _transport_label(tunnel)
    else:
        out["devtunnel_status"] = "Degraded (MCP not ready)"
    return out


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
    device: dict[str, str],
    transport: str,
) -> tuple[bool, int, dict[str, str], dict[str, Any] | None, str, str, float]:
    """Return (ok_transport, http_status, resp_headers, rpc_obj, error_reason, stage, elapsed_ms).

    stage is 'pre_exec' when definitely not executed on target, or 'post_send' when ambiguous.
    Raises `WrongPc` when another computer answered.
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
        status, resp_headers, rpc_obj = _ask(
            "POST",
            url,
            req_headers,
            device["name"],
            transport,
            body=body,
            connect_timeout=connect_timeout,
            read_timeout=read_timeout,
            expected_rpc_id=1,
            alias=device["alias"],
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
        reason = str(exc) if isinstance(exc, (http.client.HTTPException, IdentityConfigError, ProxyUnreachable)) else f"connection_error: {type(exc).__name__}"
        return False, 0, {}, None, reason, stage, round((time.perf_counter() - t0) * 1000, 1)

    if 300 <= status < 400:
        return False, status, resp_headers, None, f"redirect_rejected_http_{status}", "pre_exec", elapsed_ms

    if status < 200 or status >= 300:
        exec_false, err_msg = _parse_executed_false(rpc_obj)
        if status in CLIENT_REQ_HTTP_STATUSES and exec_false:
            detail = f"http_{status}_not_executed"
            if err_msg:
                detail = f"{detail}: {err_msg}"
            return False, status, resp_headers, None, detail, "client_not_executed", elapsed_ms
        if exec_false or status in PRE_EXEC_HTTP_STATUSES:
            detail = f"http_{status}"
            if exec_false and err_msg:
                detail = f"{detail}: {err_msg}"
            return False, status, resp_headers, rpc_obj, detail, "pre_exec", elapsed_ms
        return False, status, resp_headers, None, f"http_{status}", "post_send", elapsed_ms

    if rpc_obj is None:
        return False, status, resp_headers, None, "invalid_json_or_sse_response", "post_send", elapsed_ms

    return True, status, resp_headers, rpc_obj, "", "done", elapsed_ms


def _call_primary(
    device: dict[str, str],
    tunnel: dict[str, str],
    tool_name: str,
    clean_args: dict[str, Any],
    connect_timeout: float,
    read_timeout: float,
    secrets: list[str] | None = None,
    hello: bool = True,
) -> tuple[bool, int, dict[str, str], dict[str, Any] | None, str, str, float]:
    """`_call_mcp_http` on the bridge, renewing the connect token before expiry or after a relay 401."""
    url = tunnel["url"] + "/mcp"
    _validate_proxy_for_url(url, device["alias"])
    renewed = False
    if hello and not tunnel.get("loopback"):
        why, renewed = _say_hello(device, tunnel, connect_timeout, read_timeout, secrets)
        if why:
            return False, 0, {}, None, why, "pre_exec", 0.0
    else:
        _refresh_if_expiring(tunnel, secrets)

    def send() -> tuple[bool, int, dict[str, str], dict[str, Any] | None, str, str, float]:
        return _call_mcp_http(
            url,
            _build_tunnel_headers(tunnel, expected_pc=device["name"]),
            tool_name,
            {**clean_args, "_expectedComputer": device["name"]},
            connect_timeout,
            read_timeout,
            device,
            _transport_label(tunnel),
        )

    done = send()
    refused = _relay_refused_token(done[1], done[2], done[3])
    if refused and not renewed and _try_auto_refresh_tunnel_token(tunnel, secrets):
        done = send()
    return done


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
    if tool_name in GUARDED_TOOLS:
        payload["warning"] = NO_GUARD
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return EXIT_FALLBACK_REQUIRED


def _emit_outcome_unknown(
    tool_name: str,
    device: dict[str, str],
    reason: str,
    as_json: bool,
    secrets: list[str] | None = None,
    transport: str = "devtunnel",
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
                    "transport": transport,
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


def _emit_wrong_pc(wrong: WrongPc, as_json: bool, secrets: list[str]) -> int:
    message = _sanitize_reason(str(wrong), secrets)
    if as_json:
        payload = {
            "ok": False,
            "transport": wrong.transport,
            "pc": _sanitize_reason(wrong.actual, secrets),
            "elapsed_ms": wrong.elapsed_ms,
            "error": message,
            "code": "WRONG_PC",
        }
        print(json.dumps(payload, ensure_ascii=False))
    else:
        print(message, file=sys.stderr)
    return EXIT_WRONG_PC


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
    if caller_expected and not _names_match(caller_expected, device["name"]):
        raise IdentityConfigError("Conflicting _expectedComputer and resolved target device")

    tunnel = tunnels.get(device["alias"].lower())
    secrets = _collect_secrets(devices, tunnels, global_fallback_url, global_fallback_token)

    clean_args = {k: v for k, v in raw_args.items() if k not in {"deviceId", "_expectedComputer"}}
    effective_timeout = timeout
    raw_tm = clean_args.get("timeout_ms")
    if isinstance(raw_tm, (int, float)) and not isinstance(raw_tm, bool) and raw_tm > 0:
        effective_timeout = max(timeout, float(raw_tm) / 1000.0 + 15.0)
    fallback_reason = "devtunnel_unconfigured"
    channel = _transport_label(tunnel)

    # Step 1: Priority 1 — devtunnel or direct
    if force_transport != "fallback":
        if _is_configured(tunnel):
            # `--force-transport devtunnel` keeps testing the configured channel itself.
            local = _same_pc_tunnel(device, tunnel) if force_transport != "devtunnel" else None
            done = None
            if local:
                secrets.append(local["localSecret"])
                done = _call_primary(
                    device, local, tool_name, clean_args, connect_timeout, effective_timeout, secrets
                )
                # Only a call that certainly did not run may be sent again over the relay.
                if done[0] or done[5] != "pre_exec":
                    tunnel, channel = local, "loopback"
                else:
                    done = None
            ok, http_status, resp_headers, rpc_obj, err_reason, stage, elapsed_ms = done or _call_primary(
                device, tunnel, tool_name, clean_args, connect_timeout, effective_timeout, secrets
            )

            if ok and rpc_obj is not None:
                if "result" in rpc_obj:
                    result = rpc_obj["result"]
                    detected_pc = _detect_actual_pc(resp_headers, rpc_obj)
                    pc_verified = _names_match(detected_pc, device["name"])
                    actual_pc = detected_pc or device["name"]
                    is_err = bool(isinstance(result, dict) and result.get("isError"))
                    if as_json:
                        print(
                            json.dumps(
                                {
                                    "ok": not is_err,
                                    "transport": channel,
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
                    _print_guard_notes(result)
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
                            return _emit_outcome_unknown(tool_name, device, err_msg, as_json, secrets, channel)
                        fallback_reason = f"downstream_unknown: {err_msg}"
                    else:
                        safe_err_obj = _sanitize_obj(err_obj, secrets)
                        if as_json:
                            print(
                                json.dumps(
                                    {
                                        "ok": False,
                                        "transport": channel,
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
                        return _emit_outcome_unknown(tool_name, device, "invalid_rpc_payload", as_json, secrets, channel)
                    fallback_reason = "invalid_rpc_payload"
            else:
                safe_reason = _sanitize_reason(err_reason, secrets)
                if stage == "client_not_executed":
                    if as_json:
                        print(
                            json.dumps(
                                {
                                    "ok": False,
                                    "transport": channel,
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
                    return _emit_outcome_unknown(tool_name, device, safe_reason, as_json, secrets, channel)
                fallback_reason = safe_reason
        else:
            fallback_reason = "devtunnel_unconfigured"

        if force_transport == "devtunnel":
            if as_json:
                print(
                    json.dumps(
                        {
                            "ok": False,
                            "transport": channel,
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
    clean_args = {k: v for k, v in clean_args.items() if k not in GUARD_ARGS}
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
        _validate_proxy_for_url(fb_url, device["alias"])

        ok, fb_status, resp_headers, rpc_obj, fb_err, fb_stage, elapsed_ms = _call_mcp_http(
            fb_url,
            headers=fb_headers,
            tool_name=tool_name,
            arguments=fb_args,
            connect_timeout=connect_timeout,
            read_timeout=effective_timeout,
            device=device,
            transport="desktop-commander-fallback",
        )
        if ok and rpc_obj is not None:
            if "result" in rpc_obj:
                result = rpc_obj["result"]
                detected_pc = _detect_actual_pc(resp_headers, rpc_obj)
                pc_verified = _names_match(detected_pc, device["name"])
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
                                **({"warning": NO_GUARD} if tool_name in GUARDED_TOOLS else {}),
                                "result": result,
                            },
                            ensure_ascii=False,
                            indent=2,
                        )
                    )
                    return EXIT_OK
                print(_extract_content_text(result))
                _print_guard_notes(result, tool_name)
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
                        "desktop-commander-fallback",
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
                        "desktop-commander-fallback",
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
                return _emit_outcome_unknown(tool_name, device, f"fallback_failed: {fb_err}", as_json, secrets, "desktop-commander-fallback")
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


def _body_sizes(resp_headers: dict[str, str]) -> tuple[int, int]:
    """(bytes on the wire, bytes after decoding) as recorded by `_http_request`."""
    return int(resp_headers.get("_wire_bytes", 0)), int(resp_headers.get("_body_bytes", 0))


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
    if not _is_configured(tunnel):
        print("devtunnel is not configured for target device", file=sys.stderr)
        return EXIT_TRANSPORT_ERROR

    secrets = _collect_secrets(devices, tunnels)
    _validate_proxy_for_url(tunnel["url"], device["alias"])

    dir_path = sample_path or ""
    file_path = ""

    metrics: dict[str, list[float]] = {
        "health": [],
        "get_config": [],
        "list_directory": [],
        "read_file": [],
        "start_process": [],
    }

    payload_stats = {"responses": 0, "gzip_responses": 0, "wire_bytes": 0, "uncompressed_bytes": 0}

    def run(tool: str, args: dict[str, Any]) -> tuple[bool, dict[str, str], Any, float]:
        """(tool succeeded, headers, result, elapsed_ms), with the bytes counted."""
        ok, _, resp_headers, rpc_obj, _, _, ms = _call_primary(
            device, tunnel, tool, args, connect_timeout, timeout, secrets, hello=False
        )
        wire, plain = _body_sizes(resp_headers)
        if plain:
            payload_stats["responses"] += 1
            payload_stats["gzip_responses"] += int(resp_headers.get("content-encoding", "") == "gzip")
            payload_stats["wire_bytes"] += wire
            payload_stats["uncompressed_bytes"] += plain
        rpc = _as_dict(rpc_obj)
        result = rpc.get("result")
        return ok and "result" in rpc and not _as_dict(result).get("isError"), resp_headers, result, ms

    for _ in range(max(1, iterations)):
        try:
            status, payload, _, ms, _ = _request_health(device, tunnel, connect_timeout, timeout, secrets)
            if status == 200 and payload.get("ok") is True and payload.get("mcpReady") is True:
                metrics["health"].append(ms)
        except Exception:
            pass

        # get_config comes first: it tells which directory may be listed on the target machine.
        for tool in ("get_config", "list_directory", "start_process", "read_file"):
            effective_dir = dir_path or "."
            if tool == "read_file" and not file_path:
                continue
            args = {
                "get_config": {},
                "list_directory": {"path": effective_dir},
                "start_process": {"command": "python --version", "timeout_ms": 10000},
                "read_file": {"path": file_path, "length": 10},
            }[tool]
            good, _, result, ms = run(tool, args)
            if not good:
                continue
            metrics[tool].append(ms)
            if tool == "get_config" and not dir_path:
                dir_path = _extract_allowed_dir_from_config(result)
            if tool == "list_directory" and not file_path:
                file_path = _extract_first_file_from_listing(effective_dir, _extract_content_text(result))

    if not any(metrics.values()):
        print("Benchmark failed: no successful samples collected", file=sys.stderr)
        return EXIT_TRANSPORT_ERROR

    # `list_processes` is read-only and returns tens of kilobytes of text on any real machine.
    good, resp_headers, _, ms = run("list_processes", {})
    wire, plain = _body_sizes(resp_headers)
    compression_probe = {
        "tool": "list_processes",
        "ok": good,
        "encoding": resp_headers.get("content-encoding") or "identity",
        "wire_bytes": wire,
        "uncompressed_bytes": plain,
        "compression_ratio": round(plain / wire, 2) if wire else None,
        "elapsed_ms": ms,
    }

    skipped_metrics = [k for k, v in metrics.items() if not v]
    summary = {
        "alias": device["alias"],
        "computer": device["name"],
        "transport": _transport_label(tunnel),
        "tunnel_masked": _mask_url(tunnel["url"]),
        "iterations": max(1, iterations),
        "sample_dir": dir_path or ".",
        "metrics": {k: _summarize_samples(v) for k, v in metrics.items() if v},
        "skipped_metrics": skipped_metrics,
        "payload": {
            **payload_stats,
            "compression_ratio": (
                round(payload_stats["uncompressed_bytes"] / payload_stats["wire_bytes"], 2)
                if payload_stats["wire_bytes"]
                else None
            ),
        },
        "compression_probe": compression_probe,
    }

    if as_json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(f"Benchmark {device['alias']} ({device['name']}) via {_transport_label(tunnel)} ({iterations}x)")
        for name, stats in summary["metrics"].items():
            print(
                f"  {name}: min={stats['min_ms']}ms median={stats['median_ms']}ms "
                f"mean={stats['mean_ms']}ms max={stats['max_ms']}ms"
            )
        print(f"  compression: {plain} bytes -> {wire} bytes on the wire")
        if skipped_metrics:
            print(f"  skipped_metrics: {', '.join(skipped_metrics)}")
    return EXIT_OK


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="dieu-khien-may-tinh 4.2 unified router")
    parser.add_argument("--devices-file", help="Path to devices.json")
    parser.add_argument("--tunnels-file", help="Path to dkmt-devtunnels.json")
    parser.add_argument("--config-file", help="Path to config.json (proxy, compression)")

    parser.add_argument("--version", "-V", action="version", version=f"dc-router {VERSION} (python)")

    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("help", help="Show this help").add_argument("topic", nargs="*")

    p_list = sub.add_parser("list_devices", help="Probe devtunnel status for configured devices")
    p_list.add_argument("--json", action="store_true")
    p_list.add_argument("--timeout", "--connect-timeout", type=float, default=2.5)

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

    argv = sys.argv[1:] if argv is None else argv
    parser = build_parser()
    # Same command line as dkmt-router: no arguments ask for help, and there is no daemon to skip here.
    args = parser.parse_args([a for a in argv if a != "--no-daemon"] or ([] if argv else ["help"]))
    if args.command == "help":
        parser.print_help()
        return EXIT_OK

    devices: list[dict[str, str]] = []
    tunnels: dict[str, dict[str, str]] = {}
    global_fb_url = ""
    global_fb_token = ""

    global _APP
    try:
        _APP = load_app_config(args.config_file)
        bootstrap_from_cloud(args.tunnels_file)
        devices, has_devices_source = load_devices(args.devices_file)
        tunnels, global_fb_url, global_fb_token = load_tunnels(args.tunnels_file, devices)
    except IdentityConfigError as exc:
        print(f"Configuration error: {_sanitize_reason(str(exc), _collect_secrets())}", file=sys.stderr)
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
    except WrongPc as wrong:
        secrets = _collect_secrets(devices, tunnels, global_fb_url, global_fb_token)
        return _emit_wrong_pc(wrong, args.command == "call" and args.json, secrets)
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

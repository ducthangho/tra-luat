#!/usr/bin/env bash
# Build native Linux / Ubuntu (x86_64-unknown-linux-gnu) binaries for dieu-khien-may-tinh 4.2
# Compatible with Antigravity Remote Agent (Ubuntu), Codex Cloud, Claude Code, and WSL Ubuntu.
# Zero C/system header dependencies (uses dynamic dlopen of preinstalled libssl.so.3 / libssl.so.1.1).

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
RUST_DIR="${SKILL_DIR}/rust"
OUT_BIN_DIR="${HOME}/.dkmt/bin"

# The one digest of the Rust sources; its first 12 digits name a build.
source_sha() {
  python3 - "${RUST_DIR}" <<'PY'
import hashlib, pathlib, sys
root = pathlib.Path(sys.argv[1])
h = hashlib.sha256()
files = sorted(
    (p for p in root.rglob("*") if p.is_file() and "target" not in p.parts and p.suffix in {".rs", ".toml", ".lock", ".html"}),
    key=lambda p: "/" + p.relative_to(root).as_posix(),
)
for p in files:
    rel = "/" + p.relative_to(root).as_posix() + "\n"
    h.update(rel.encode("utf-8"))
    h.update(p.read_bytes().replace(b"\r\n", b"\n"))
print(h.hexdigest())
PY
}

USER_TARGET_DIR="${XDG_CACHE_HOME:-$HOME/.cache}/dkmt-rust-target"
BUILD_TMP="${USER_TARGET_DIR}/tmp"

INSTALL_RUST=0
START_DAEMON=1
ROUTER_ONLY=0
for arg in "$@"; do
  case "$arg" in
    --install-rust) INSTALL_RUST=1 ;;
    --no-daemon) START_DAEMON=0 ;;
    --router-only) ROUTER_ONLY=1 ;;
    --source-sha) mkdir -p "${BUILD_TMP}"; TMPDIR="${BUILD_TMP}" source_sha; exit ;;
  esac
done

export PATH="${HOME}/.cargo/bin:${OUT_BIN_DIR}:${PATH}"

if ! command -v cargo >/dev/null 2>&1; then
  if [[ "$INSTALL_RUST" -eq 1 ]]; then
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal
    export PATH="${HOME}/.cargo/bin:${PATH}"
  else
    echo "cargo not found. Pass --install-rust to install minimal Rust toolchain, or use: python3 ${SCRIPT_DIR}/dc-router.py" >&2
    exit 1
  fi
fi

mkdir -p "${OUT_BIN_DIR}"
HAS_TMPDIR="${TMPDIR+1}"; OLD_TMPDIR="${TMPDIR-}"
HAS_CARGO_TARGET="${CARGO_TARGET_DIR+1}"; OLD_CARGO_TARGET="${CARGO_TARGET_DIR-}"
HAS_BUILD_ID="${DKMT_BUILD_ID+1}"; OLD_BUILD_ID="${DKMT_BUILD_ID-}"

# In the home, like the downloads of build-release.sh: in a shared folder somebody else could have made it first.
CARGO_TARGET_DIR="${USER_TARGET_DIR}"
export CARGO_TARGET_DIR
mkdir -p "${BUILD_TMP}"  # what the compiler writes on its way
export TMPDIR="${BUILD_TMP}"

if DKMT_BUILD_ID="$(source_sha 2>/dev/null)"; then
  DKMT_BUILD_ID="src-${DKMT_BUILD_ID:0:12}"
  export DKMT_BUILD_ID
else
  unset DKMT_BUILD_ID
fi

TMPDIR="${BUILD_TMP}" cargo build --release --locked --manifest-path "${RUST_DIR}/dkmt-router/Cargo.toml"
if [[ "$ROUTER_ONLY" -eq 0 ]]; then
  TMPDIR="${BUILD_TMP}" cargo build --release --locked --manifest-path "${RUST_DIR}/dkmt-hostd/Cargo.toml"
fi

if [[ -n "${HAS_TMPDIR}" ]]; then export TMPDIR="${OLD_TMPDIR}"; else unset TMPDIR; fi
if [[ -n "${HAS_CARGO_TARGET}" ]]; then export CARGO_TARGET_DIR="${OLD_CARGO_TARGET}"; else unset CARGO_TARGET_DIR; fi
if [[ -n "${HAS_BUILD_ID}" ]]; then export DKMT_BUILD_ID="${OLD_BUILD_ID}"; else unset DKMT_BUILD_ID; fi

# Stop existing daemon before replacing binary
if [[ -x "${OUT_BIN_DIR}/dkmt-router" ]]; then
  "${OUT_BIN_DIR}/dkmt-router" daemon stop >/dev/null 2>&1 || true
fi
if [[ -x "${SCRIPT_DIR}/dkmt-router" ]]; then
  "${SCRIPT_DIR}/dkmt-router" daemon stop >/dev/null 2>&1 || true
fi

install -m 755 "${USER_TARGET_DIR}/release/dkmt-router" "${OUT_BIN_DIR}/dkmt-router.new"
mv -f "${OUT_BIN_DIR}/dkmt-router.new" "${OUT_BIN_DIR}/dkmt-router"
if [[ "$ROUTER_ONLY" -eq 1 ]]; then
  # Calling side only: no host binary and nothing written into the skill (it may be a git checkout).
  [[ "$START_DAEMON" -eq 0 ]] || "${OUT_BIN_DIR}/dkmt-router" daemon start >/dev/null 2>&1 || true
  echo "{\"ok\":true,\"platform\":\"$(uname -s)-$(uname -m)\",\"router\":\"${OUT_BIN_DIR}/dkmt-router\"}"
  exit 0
fi
install -m 755 "${USER_TARGET_DIR}/release/dkmt-hostd" "${OUT_BIN_DIR}/dkmt-hostd.new"
mv -f "${OUT_BIN_DIR}/dkmt-hostd.new" "${OUT_BIN_DIR}/dkmt-hostd"

# Also place in scripts/ if skill directory is writable
if [[ -w "${SCRIPT_DIR}" ]]; then
  cp -f "${USER_TARGET_DIR}/release/dkmt-router" "${SCRIPT_DIR}/dkmt-router" || true
  cp -f "${USER_TARGET_DIR}/release/dkmt-hostd" "${SCRIPT_DIR}/dkmt-hostd" || true
  chmod 755 "${SCRIPT_DIR}/dkmt-router" "${SCRIPT_DIR}/dkmt-hostd" 2>/dev/null || true
fi

if [[ "$START_DAEMON" -eq 1 ]]; then
  "${OUT_BIN_DIR}/dkmt-router" daemon start >/dev/null 2>&1 || true
fi

echo "{\"ok\":true,\"platform\":\"$(uname -s)-$(uname -m)\",\"router\":\"${OUT_BIN_DIR}/dkmt-router\",\"hostd\":\"${OUT_BIN_DIR}/dkmt-hostd\"}"

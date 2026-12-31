#!/usr/bin/env bash
# Build the three programs of bin/ in one pinned container, so every run gives the same bytes.
#   build-release.sh            write bin/ and bin/SHA256SUMS
#   build-release.sh --check    build elsewhere and compare; changes nothing
# DKMT_DOCKER_ARGS adds options to `docker run` (a proxy, for example).
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
skill="$(dirname "$here")"
image="rust@sha256:540c902e99c384163b688bbd8b5b8520e94e7731b27f7bd0eaa56ae1960627ab" # 1.83.0-slim-bookworm
debian="https://snapshot.debian.org/archive/debian/20241201T000000Z/pool/main"
downloads="
854529418d3b7db1a60d7d49b07c648e6a660783275635f7f931247229877002 https://static.rust-lang.org/dist/rust-std-1.83.0-x86_64-pc-windows-gnu.tar.xz
0d26637363ec4e95200bc19fdcc517aa63f631a5922123990596bf82901da48b ${debian}/b/binutils-mingw-w64/binutils-mingw-w64-x86-64_2.40-2+10.4_amd64.deb
a75e3a8044e0b21ed544a731e5489296c7b886e130a5d193cfd53f603bccfd3f ${debian}/g/gcc-mingw-w64/gcc-mingw-w64-base_12.2.0-14+25.2_amd64.deb
1852e423de80d0d7a8e8296cfea23c275a8cc641f67a2b63704eff385c862a53 ${debian}/g/gcc-mingw-w64/gcc-mingw-w64-x86-64-win32_12.2.0-14+25.2_amd64.deb
d6317a8313262ffd79e348bdd809eeb8db5bec1464447bc0b265d02f9e44f577 ${debian}/g/gcc-mingw-w64/gcc-mingw-w64-x86-64-win32-runtime_12.2.0-14+25.2_amd64.deb
1317a00bbbc3866a6d23ff177bc3f6c92ccbfc9489f8d5314bfac76cf60ffc19 ${debian}/m/mingw-w64/mingw-w64-common_10.0.0-3_all.deb
6dc1360a4e643670c59b6056647af4ff9a3c254def43fc80e7922a25297fe7a1 ${debian}/m/mingw-w64/mingw-w64-x86-64-dev_10.0.0-3_all.deb
"
cache="${XDG_CACHE_HOME:-$HOME/.cache}/dkmt-release"
work="$(mktemp -d)"
mkdir -p "$cache" "$work/bin"
while read -r sha url; do
  [[ -n "$sha" ]] || continue
  file="$cache/${url##*/}"
  [[ -f "$file" ]] || { curl -fsSL --retry 3 -o "$file.$$" "$url" && mv "$file.$$" "$file"; }
  echo "$sha  $file" | sha256sum --check --quiet || { echo "delete $file and run again" >&2; exit 1; }
done <<<"$downloads"
tar -xJf "$cache/rust-std-1.83.0-x86_64-pc-windows-gnu.tar.xz" -C "$work"

source_sha="$(bash "$here/build-rust.sh" --source-sha)"
build_id="src-${source_sha:0:12}"
# shellcheck disable=SC2086,SC2016
docker run --rm ${DKMT_DOCKER_ARGS:-} -e DKMT_BUILD_ID="$build_id" -e OWNER="$(id -u):$(id -g)" \
  -v "$skill/rust:/src:ro" -v "$cache:/deb:ro" -v "$work:/work" "$image" bash -euc '
    dpkg -i /deb/*.deb >/dev/null
    win=x86_64-pc-windows-gnu
    cp -r /work/rust-std-*/rust-std-$win/lib/rustlib/$win "$(rustc --print sysroot)/lib/rustlib/"
    export CARGO_TARGET_DIR=/target CARGO_TARGET_X86_64_PC_WINDOWS_GNU_RUSTFLAGS="-Clink-arg=-Wl,--no-insert-timestamp"
    cd /work/bin && mkdir linux-x64 windows-x64
    cargo build --release --locked --manifest-path /src/dkmt-router/Cargo.toml
    cargo build --release --locked --target $win --manifest-path /src/dkmt-router/Cargo.toml
    cargo build --release --locked --target $win --manifest-path /src/dkmt-hostd/Cargo.toml
    install -m 755 /target/release/dkmt-router linux-x64/
    install -m 755 /target/$win/release/dkmt-router.exe /target/$win/release/dkmt-hostd.exe windows-x64/
    chown -R "$OWNER" /work'
(
  cd "$work/bin"
  printf '# build %s\n# source %s\n# image %s\n' "$build_id" "$source_sha" "$image"
  sha256sum linux-x64/dkmt-router windows-x64/dkmt-hostd.exe windows-x64/dkmt-router.exe
) >"$work/SHA256SUMS"
mv "$work/SHA256SUMS" "$work/bin/"
if [[ "${1:-}" == --check ]]; then
  diff -r "$work/bin" "$skill/bin" && echo "bin/ matches its sources"
else
  mkdir -p "$skill/bin" && cp -R "$work/bin/." "$skill/bin/" && cat "$skill/bin/SHA256SUMS"
fi

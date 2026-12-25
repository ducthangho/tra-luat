#!/usr/bin/env bash
# Chương trình hostd phát hành có giống hệt giữa hai cây nguồn không, khi cùng số bản dựng.
#   so-ban-phat-hanh.sh <thư mục rust/ của nền> <thư mục rust/ của ứng viên>
# Dựng cả hai trong cùng một thư mục, cho Windows và Linux, cùng cờ với build-release.sh. Cần cargo 1.83.0 và mingw-w64.
set -euo pipefail
tam="$(mktemp -d)"
export DKMT_BUILD_ID=src-000000000000 CARGO_TARGET_DIR="$tam/target"
export CARGO_TARGET_X86_64_PC_WINDOWS_GNU_RUSTFLAGS="-Clink-arg=-Wl,--no-insert-timestamp"
dung() {
  mkdir -p "$tam/rust"
  tar -C "$1" --exclude=target -cf - . | tar -C "$tam/rust" -xmf -
  for dich in "" "--target x86_64-pc-windows-gnu"; do
    # shellcheck disable=SC2086
    cargo +1.83.0 build -q --release --locked $dich --manifest-path "$tam/rust/dkmt-hostd/Cargo.toml"
  done
  sha256sum "$tam/target/release/dkmt-hostd" "$tam/target/x86_64-pc-windows-gnu/release/dkmt-hostd.exe" | sed "s#$tam/target/##"
}
a="$(dung "$1")"
b="$(dung "$2")"
printf 'nền\n%s\nứng viên\n%s\n' "$a" "$b"
if [[ "$a" == "$b" ]]; then echo "GIỐNG HỆT"; else echo "KHÁC NHAU"; exit 1; fi

#!/usr/bin/env bash
# wp2206 r1: đo bốn cơ chế nguồn đồ thị giả trên kho nhỏ B -> U -> M, môi trường thừa kế so với môi trường dựng sẵn của M1.
# Chạy: bash moi_truong_sach.sh <thư mục tạm rỗng>. In giờ UTC lúc xong.
set -euo pipefail
D=$1; mkdir -p "$D"; cd "$D"
g(){ git -c user.email=a@b -c user.name=a -c advice.graftFileDeprecated=false "$@"; }
sach(){ env $(env | sed -n 's/^\(GIT_[^=]*\)=.*/-u \1/p') GIT_NO_REPLACE_OBJECTS=1 GIT_GRAFT_FILE=/dev/null git -c advice.graftFileDeprecated=false "$@"; }
git init -q --bare o.git; git init -q -b master w; cd w; git remote add origin ../o.git
g commit -q --allow-empty -m B; B=$(git rev-parse HEAD); g commit -q --allow-empty -m U; g commit -q --allow-empty -m M; M=$(git rev-parse HEAD)
g push -q origin master 2>/dev/null; mkdir -p sub; g worktree add -q ../wt 2>/dev/null; mkdir -p ../wt/sub
echo "$M $B" > .git/info/grafts
echo "graft goc: thua_ke=$(g rev-list --count $B..$M) sach=$(sach rev-list --count $B..$M)"
echo "graft worktree/sub: thua_ke=$(cd ../wt/sub && g rev-list --count $B..$M) sach=$(cd ../wt/sub && sach rev-list --count $B..$M)"
rm .git/info/grafts
R=$(g commit-tree "$(git rev-parse "$M^{tree}")" -p "$B" -m R); git replace "$M" "$R"
echo "replace: thua_ke=$(env -u GIT_NO_REPLACE_OBJECTS git rev-list --count $B..$M) sach=$(sach rev-list --count $B..$M)"
git replace -d "$M" >/dev/null
echo "$M" > "$D/sh"
echo "shallow_file: thua_ke=$(GIT_SHALLOW_FILE=$D/sh git rev-parse --is-shallow-repository) sach=$(GIT_SHALLOW_FILE=$D/sh sach rev-parse --is-shallow-repository)"
if L=$(GIT_SHALLOW_FILE=$D/sh git ls-remote --heads origin refs/heads/master); then rc=0; else rc=$?; fi
echo "ls_remote voi shallow_file thua ke: rc=$rc tip=${L:0:40} M=$M"
echo "git=$(git --version | cut -d' ' -f3) xong_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"

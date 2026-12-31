#!/usr/bin/env bash
# wp2206 r3: đo các cơ chế nguồn đồ thị giả trên kho nhỏ B -> U -> M, môi trường thừa kế so với môi trường dựng sẵn của M1
# (bỏ mọi GIT_* trừ danh sách vận chuyển, cộng GIT_NO_REPLACE_OBJECTS=1, GIT_GRAFT_FILE=/dev/null).
# Chạy: bash moi_truong_sach.sh <thư mục tạm rỗng>. In giờ UTC lúc xong.
set -euo pipefail
D=$1; mkdir -p "$D"; cd "$D"
GIU='^(GIT_ASKPASS|GIT_SSL_CAINFO|GIT_TERMINAL_PROMPT|GIT_SSH|GIT_SSH_COMMAND|GIT_CONFIG_COUNT|GIT_CONFIG_(KEY|VALUE)_[0-9]+|GIT_CONFIG_GLOBAL|GIT_CONFIG_SYSTEM|GIT_CONFIG_NOSYSTEM|GIT_CONFIG_PARAMETERS)='
g(){ git -c user.email=a@b -c user.name=a -c advice.graftFileDeprecated=false "$@"; }
sach(){ env $(env | grep '^GIT_' | grep -Ev "$GIU" | sed 's/=.*//; s/^/-u /') GIT_NO_REPLACE_OBJECTS=1 GIT_GRAFT_FILE=/dev/null git -c advice.graftFileDeprecated=false "$@"; }
unset GIT_GRAFT_FILE GIT_REPLACE_REF_BASE GIT_NO_REPLACE_OBJECTS GIT_NAMESPACE GIT_SHALLOW_FILE || true
git init -q --bare o.git; git init -q -b master w; cd w; git remote add origin ../o.git
g commit -q --allow-empty -m B; B=$(git rev-parse HEAD); g commit -q --allow-empty -m U; g commit -q --allow-empty -m M; M=$(git rev-parse HEAD)
g push -q origin master 2>/dev/null; g worktree add -q ../wt 2>/dev/null; mkdir -p ../wt/sub
echo "$M $B" > .git/info/grafts
echo "graft thu_muc_chung, goc: thua_ke=$(g rev-list --count $B..$M) sach=$(sach rev-list --count $B..$M)"
echo "graft thu_muc_chung, worktree/sub: thua_ke=$(cd ../wt/sub && g rev-list --count $B..$M) sach=$(cd ../wt/sub && sach rev-list --count $B..$M)"
mv .git/info/grafts "$D/graft_ngoai"
echo "GIT_GRAFT_FILE thua ke tro tep ngoai kho: thua_ke=$(GIT_GRAFT_FILE=$D/graft_ngoai g rev-list --count $B..$M) sach=$(GIT_GRAFT_FILE=$D/graft_ngoai sach rev-list --count $B..$M)"
R=$(g commit-tree "$(git rev-parse "$M^{tree}")" -p "$B" -m R); git replace "$M" "$R"
echo "replace M (cha B): thua_ke=$(git rev-list --count $B..$M) sach=$(sach rev-list --count $B..$M)"
echo "core.useReplaceRefs=true qua GIT_CONFIG_* trong moi truong dung san: $(GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.useReplaceRefs GIT_CONFIG_VALUE_0=true sach rev-list --count $B..$M)"
git replace -d "$M" >/dev/null
T2=$(printf "100644 blob %s\tci.yml\n" "$(echo khac | git hash-object -w --stdin)" | git mktree); RB=$(g commit-tree "$T2" -m RB); git replace "$B" "$RB"
echo "replace B: cat-file thua_ke=$(git rev-parse "$B^{tree}" | cut -c1-12) sach=$(sach rev-parse "$B^{tree}" | cut -c1-12) that=$(GIT_NO_REPLACE_OBJECTS=1 git rev-parse "$B^{tree}" | cut -c1-12)"
git replace -d "$B" >/dev/null
echo "$M" > "$D/sh"
echo "GIT_SHALLOW_FILE thua ke: is_shallow thua_ke=$(GIT_SHALLOW_FILE=$D/sh git rev-parse --is-shallow-repository) sach=$(GIT_SHALLOW_FILE=$D/sh sach rev-parse --is-shallow-repository); count thua_ke=$(GIT_SHALLOW_FILE=$D/sh git rev-list --count $B..$M) sach=$(GIT_SHALLOW_FILE=$D/sh sach rev-list --count $B..$M)"
git -C ../o.git update-ref refs/namespaces/x/refs/heads/master "$B"
echo "GIT_NAMESPACE=x thua ke, ls-remote: thua_ke=$(GIT_NAMESPACE=x git ls-remote --heads origin refs/heads/master | cut -c1-12) sach=$(GIT_NAMESPACE=x sach ls-remote --heads origin refs/heads/master | cut -c1-12) B=${B:0:12} M=${M:0:12}"
cd ..; git clone -q o.git ban_sao_b 2>/dev/null; git -C ban_sao_b update-ref refs/remotes/origin/master "$B"; git init -q --bare o_b.git; git -C o_b.git fetch -q ../o.git "$B:refs/heads/master" 2>/dev/null; git -C ban_sao_b remote set-url origin ../o_b.git; cd w
echo "GIT_DIR thua ke tro ban sao co origin tip B, ls-remote: thua_ke=$(GIT_DIR=../ban_sao_b/.git git ls-remote --heads origin refs/heads/master | cut -c1-12) sach=$(GIT_DIR=../ban_sao_b/.git sach ls-remote --heads origin refs/heads/master | cut -c1-12)"
echo "git=$(git --version | cut -d' ' -f3) xong_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"

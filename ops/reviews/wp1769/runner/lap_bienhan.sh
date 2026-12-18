#!/bin/bash
# Lập gói biên nhận trước review cho wp1769. Đối số: GOI SRC SPEC_PATH HEAD_CHA LUOT_SOAN_DIR(soan dir có bn/) ; biến môi trường THAN_THEM="id:tệp ..." (comment cần đọc lại kèm tệp gói)
set -u; K=/tmp/claude-0/s/348471248706/scratchpad; E=$1 SRC=$2 SP=$3 CHA=$4 SD=$5
mkdir -p $E/bn $E/than $E/runs-goc; P0=$K/wp1769-r1-pre
cp $P0/{bienhan.py,k1v4.py,k1v3.py,q2.py,n1check.py,n1cases.py,doc_so_than.py,ngoai-run.json,hang1_dinh_danh.py,hang2_thoi_gian.py,hang3_nghia.py,hang4_thay_nguon.py,bang_q2.py,quet_bac2.py} $E/; cp -r $P0/devx $E/
cp -r $P0/runs-goc/. $E/runs-goc/; for d in $K/rv1769-*/runs/* $K/soan-1769*/runs/*; do cp -r $d $E/runs-goc/; done
(cd $E && sha256sum k1v4.py q2.py n1check.py n1cases.py bienhan.py > tools.sha256)
DEV=$E/devx/.claude/dev; G=/home/user/tra-luat; R=repos/ducthangho/tra-luat; git -C $SRC show HEAD:$SP > $E/blob.md; date -u +%Y-%m-%dT%H:%M:%SZ > $E/chot.utc
r(){ n=$1; c=$2; i=$3; shift 3; python3 -I -B $E/bienhan.py $E/bn/$n.json $c "$i" -- "$@" >/dev/null; printf '%s=%s ' "$n" "$?"; }
r 01-tools-check $E "" sha256sum -c tools.sha256
r 02-k1a-pin $SRC "" git rev-parse HEAD HEAD^{tree} HEAD^ HEAD:$SP
r 02-k1a-ref $SRC "" git rev-parse --abbrev-ref HEAD
r 02-k1a-cat $SRC "" git cat-file -t HEAD
r 02-k1a-sha $SRC "" bash -o pipefail -c "git show HEAD:$SP | sha256sum"
r 02-k1a-h1 $SRC "" bash -c "git show HEAD:$SP | sed -n 1,5p"
r 02-k1a-diff $SRC "" git diff --name-status $CHA HEAD
r 02-dev-vs-B0 $SRC "" git diff --stat 72800e38f73d28998c02a860fc24a91a56ec9ddd HEAD -- .claude/dev ops/lease_publish.py scripts/tl_gws.py
r 03-k1v4 $SRC "$E/k1v4.py,$DEV/packet_loop.py" env PYTHONDONTWRITEBYTECODE=1 python3 -B $E/k1v4.py $SRC $DEV $SP wp1769
r 04-n1check $E "$E/n1check.py,$E/blob.md" python3 -B $E/n1check.py $E/blob.md
r 05-n1cases $E "$E/n1cases.py,$E/n1check.py,$E/blob.md" python3 -B $E/n1cases.py $E/n1check.py $E/blob.md
r 06-bang-q2 $E "$E/bang_q2.py,$E/ngoai-run.json" python3 -B $E/bang_q2.py $E/runs-goc $E/ngoai-run.json
r 06-q2-runs $E "$E/q2.py" python3 -B $E/q2.py $E/runs-goc
r 13-k1v3 $SRC "$E/k1v3.py,$DEV/packet_loop.py" env PYTHONDONTWRITEBYTECODE=1 python3 -B $E/k1v3.py $SRC $DEV $SP
r 13-k1v3-R4 $K/k1-doichung/r4 "$E/k1v3.py,$DEV/packet_loop.py" env PYTHONDONTWRITEBYTECODE=1 python3 -B $E/k1v3.py $K/k1-doichung/r4 $DEV ops/specs/wp1757-r4.md
r 13-k1v4-R4 $K/k1-doichung/r4 "$E/k1v4.py,$DEV/packet_loop.py" env PYTHONDONTWRITEBYTECODE=1 python3 -B $E/k1v4.py $K/k1-doichung/r4 $DEV ops/specs/wp1757-r4.md
r 13-so-R4 $E "" bash -c "diff <(sed -E 's/\"utc\": \"[^\"]*\", //' bn/13-k1v3-R4.stdout) <(sed -E 's/\"utc\": \"[^\"]*\", //' bn/13-k1v4-R4.stdout) && echo TRUNG"
git -C $G fetch -q origin '+refs/heads/*:refs/remotes/origin/*'
for n in 1572 1726; do r 10-pr$n $G "" gh api $R/pulls/$n --jq '"\(.number) \(.state) draft=\(.draft) head=\(.head.ref)@\(.head.sha) base=\(.base.ref) mergeable=\(.mergeable_state) upd=\(.updated_at)"'; r 10-pr$n-files $G "" gh api "$R/pulls/$n/files?per_page=100" --jq '.[]|"\(.filename) +\(.additions) -\(.deletions)"'; done
r 10-ghep-1572 $G "" git merge-tree --write-tree --name-only origin/master origin/agent/wp1488-g7-claude
r 10-ghep-1726-base $G "" git merge-tree --write-tree --name-only origin/agent/wp1657-ci-e5d73864 origin/agent/wp1657-g13-ci-product-c2f8b18a
r 10-ghep-T-master $G "" git merge-tree --write-tree --name-only origin/master f4b1b5aeb5fe2cd987b7d452775aaf9ff67cf3cd
r 10-ghep-T-B0 $G "" git merge-tree --write-tree --name-only 72800e38f73d28998c02a860fc24a91a56ec9ddd f4b1b5aeb5fe2cd987b7d452775aaf9ff67cf3cd
for m in 72800e38f73d28998c02a860fc24a91a56ec9ddd origin/master; do t=$(echo $m | cut -c1-7 | tr '/' '-'); r 11-ci-type-$t $G "" git cat-file -t $m; r 11-ci-tree-$t $G "" git ls-tree -r $m -- .github/coordination/change-impact.v1.json .github/coordination/schemas/change-impact.v1.schema.json; done
r 12-master $G "" git rev-parse origin/master
r 12-bam-luat $G "" bash -o pipefail -c 'for f in docs/PROTOCOL_DA_PHIEN.md docs/adr/0060-dieu-kien-merge-va-moc-ready.md docs/adr/0062-adr-0060-mac-dinh-va-dong-bang-adr-0054.md docs/adr/0063-merge-spec-ref-va-human-audit.md docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md docs/adr/0068-bat-bien-protocol-va-review-theo-lop.md docs/adr/0069-dung-som-vong-va.md; do echo "$(git show origin/master:$f | sha256sum | cut -c1-64) $f"; done'
r 12-mission-r4 $G "" bash -o pipefail -c 'gh api repos/ducthangho/tra-luat/issues/comments/7833800704 --jq .body | python3 -c "import sys,re,yaml,json,hashlib;t=sys.stdin.read();z=yaml.safe_load(re.search(r\"\`\`\`yaml\n(.*?)\`\`\`\",t,re.S).group(1));ph=z.pop(\"plan_hash\");print(ph,ph==hashlib.sha256(json.dumps(z,ensure_ascii=False,sort_keys=True,separators=(\",\",\":\")).encode()).hexdigest())"'
mkdir -p $E/cls; git -C $G show origin/master:ops/lease_publish.py > $E/cls/lease_publish.py
r 14-classifier $E/cls "$E/cls/lease_publish.py" bash -c "git -C $G rev-parse origin/master origin/master:ops/lease_publish.py && python3 -B -c 'import sys;sys.path.insert(0,\".\");import lease_publish as m;print(m.__file__, m._tinh_lop_tu_write_set([\".claude/dev/launcher.py\",\".claude/dev/launcher_test.py\"]))'"
r 07-ruleset $G "" gh api $R/rulesets/20856202 --jq '"\(.enforcement) " + ([.rules[]|select(.type=="required_status_checks")|.parameters.required_status_checks[].context]|join(","))'
r 07-giu-launcher $G "" python3 -B ops/lease_publish.py ai-dang-giu .claude/dev/launcher.py
r 07-giu-launcher_test $G "" python3 -B ops/lease_publish.py ai-dang-giu .claude/dev/launcher_test.py
r 07-tag-luu-tru $G "" git ls-remote origin 'refs/tags/luu-tru/wp1757-*' 'refs/tags/luu-tru/wp1765-*' refs/heads/ops/wp1765-hoso refs/heads/master
r 07-tien-kiem-62 $K/tk82/bn "" sha256sum -c ../bienhan.sha256
r 07-lch $K/b0-launcher "" bash -c 'git rev-parse HEAD HEAD:.claude/dev/launcher.py && git hash-object .claude/dev/launcher.py && git status --porcelain | wc -l'
r 09-quet $E "$E/quet_bac2.py" python3 -B $E/quet_bac2.py 2026-12-18T04:43:12Z 1759,1765,1769 1759 1757 1765 1769 1738 1748 1740
for x in $THAN_THEM; do id=${x%%:*}; f=${x#*:}; if [ "$id" = i1769 ]; then python3 -I -B $E/bienhan.py $E/bn/08-issue-1769.json $E "$E/doc_so_than.py" -- python3 -B $E/doc_so_than.py i 1769 $E/than/issue-1769.md $f >/dev/null; else if [ "$f" = - ]; then python3 -I -B $E/bienhan.py $E/bn/08-c$id.json $E "$E/doc_so_than.py" -- python3 -B $E/doc_so_than.py c $id $E/than/c$id.md >/dev/null; else python3 -I -B $E/bienhan.py $E/bn/08-c$id.json $E "$E/doc_so_than.py" -- python3 -B $E/doc_so_than.py c $id $E/than/c$id.md $f >/dev/null; fi; fi; printf '08-%s=%s ' $id $?; done
echo

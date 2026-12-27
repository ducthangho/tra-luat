---
name: land-packets
description: Client do NGƯỜI gọi để chuẩn bị land các packet của một mission (tra-luat) trên nền Claude Code. Chỉ chứa cú pháp và công cụ của nền; mọi quy tắc land, điều kiện uỷ quyền và tiêu chí hoàn tất nằm ở docs/PROTOCOL_DA_PHIEN.md.
argument-hint: "[so-issue-mission]"
disable-model-invocation: true
---

# Adapter `land-packets` — Claude Code

**Skill này KHÔNG tự trigger.** `disable-model-invocation: true` ở frontmatter là cách nền này cưỡng
chế điều §13 quy định — đừng gỡ.

**Đọc trước:** `docs/PROTOCOL_DA_PHIEN.md` §13 (nội dung `land prepare`, ranh giới `--apply`, deploy
là cổng riêng) · §8 (mức review được chấp nhận) · §10.2 (các thuật ngữ trạng thái, không dùng thay
nhau) · §12 (khi nào mission được đóng) · §13.1–§13.2 (fence, hạn quyền và ruleset)
· §7 (receipt vận chuyển). Quy ước deploy của kho: `CLAUDE.md`.
Packet áp `ADR-0060`: một lần duyệt và sổ sách trên Issue WP đọc ở ADR-0060 (M7, M8).

Tệp này **không tóm tắt** những mục trên. Chốt cơ học:

```bash
PY="$(command -v python3 || command -v python || command -v py)"   # CLAUDE.md: nhận CẢ BA tên
"$PY"  .claude/dev/packet_loop.py doctrine-scan --root .
```

Dưới đây chỉ có cú pháp của nền.

Admission trước heavy gate: dùng mục “Gate” của [work-packet](../work-packet/SKILL.md)
với runtime Linux đã probe; nhánh native Windows/handoff ở protocol §10.2.1 và
[adapter PowerShell](../../../.agents/skills/work-packet/SKILL.md). Diff/numstat và consumer
model dùng SOURCE/SCRATCH của đúng run theo [cross-review](../cross-review/SKILL.md).

## `land prepare` — mặc định, DRY

```bash
gh issue view 54 --json labels,title
gh issue list --state open --label coord:packet --json number,labels
gh pr list --state open --json number,headRefName,headRefOid,statusCheckRollup
git -C "$WORKTREE" log --oneline "origin/master..$BRANCH"
# Cú pháp gate chọn theo Packet và protocol §10.1/§10.2; /gate khi được cấp.
```

Báo cáo ra **số**, không ra cảm nhận: hai số bằng nhau, `"ok": true`, `0 failed / 0 extra`, hai lượt
bundle cùng SHA-256. Ngưỡng cụ thể của từng gate nằm ở `CLAUDE.md` và ở chính đầu ra của lệnh.

## `--apply` và deploy — KHÔNG thực thi từ đây

Trước mọi thao tác trong nhóm này:

```bash
PY="$(command -v python3 || command -v python || command -v py)"   # CLAUDE.md: nhận CẢ BA tên
"$PY"  .claude/dev/packet_loop.py guard --action merge     # hoặc deploy | live
```

Lệnh này không có cờ nới, và không được thêm. Uỷ quyền cho một exact head SHA sống trên GitHub, không
sống trong ngữ cảnh phiên — đọc §13 để biết cái gì được coi là uỷ quyền hợp lệ.

## Mốc Workflow definition khi phiên không gọi được GraphQL

Phiên Claude Code trên web nhận 403 cho GraphQL, nên `WorkflowRun.file` phải do chủ kho chạy rồi dán output.
Cú pháp lệnh đưa cho chủ kho và cách đối chiếu: mục *"Lệnh `gh api graphql` đưa cho chủ kho chạy"* của `CLAUDE.md`.
Đọc mục ấy từ `origin/master` ngay trước khi soạn lệnh — phiên mở từ trước có thể đang giữ bản cũ.
Đường chính, không cần chủ kho: gọi `ops-do-workflow-definition.yml` (input `run_id`) qua MCP `actions_run_trigger`, rồi `python3 ops/ci_provenance.py thu ... --wd-run <id lượt ấy>` nhập artifact `workflow-definition-<run_id>` và tự tính lại blob/sha256; đường `gh api graphql` trên giữ làm dự phòng.
Packet áp ADR-0060: trước khi bỏ draft chạy `python3 .claude/dev/packet_loop.py kiem-merge …` (K0–K7 và K2b; K7 = M9 `full_mutant_audit`: `--dot-bien-du-runs` + `--dot-bien-du-jobs` của lượt `ci-dot-bien-du.yml` đúng head, hoặc dòng `full_mutant_audit: <head> mien` của chủ kho); trước khi đóng WP chạy `kiem-dong-wp --bien-ban <YAML M8> --lease <lease cuối>` (D1–D5 và D2b). Cả hai nhận `--chu-kho-comment <readback JSON>` chứa dòng `mien_cong: <head|merge_commit> <mã,…> — <lý do>` của chủ kho (ADR-0060 *Quyền miễn của chủ kho*).

## Dọn hậu merge (`ADR-0070` D1, D4, D10)

Thứ tự và luật: `ADR-0070`. Đây chỉ là lệnh. Tệp lease và đặc tả nằm ở nhánh `ops/` riêng, KHÔNG vào nhánh mã của packet
(#1778, #1783: lease vào master với hạn gốc, phải mở PR #1787 mới rút được).

```bash
PY="$(command -v python3 || command -v python || command -v py)"   # CLAUDE.md: nhận CẢ BA tên
R=ducthangho/tra-luat; REMOTE=https://github.com/$R.git; G="$SCRATCH/guong.git"; M8=<URL comment M8>
"$PY" ops/don_rac.py nhanh --repo $R --remote $REMOTE --guong "$G" --packet <N> --ban-ghi-m8 "$M8" --dot 1 --bien-nhan "$SCRATCH/dot1.json" --ap-dung
# rút hạn lease trên nhánh lease (hạn mới = giờ commit + vài phút, có khối thu_hoi_bang_rut_han), push, chờ ops-publish-lease xanh
"$PY" ops/don_rac.py nhanh --repo $R --remote $REMOTE --guong "$G" --packet <N> --ban-ghi-m8 "$M8" --dot 2 --nha-lease <SHA40> --bien-nhan "$SCRATCH/dot2.json" --ap-dung
"$PY" ops/don_rac.py pr --repo $R --remote $REMOTE --guong "$G" --packet <N> --ban-ghi-m8 "$M8" --land-pr <số PR> --bien-nhan "$SCRATCH/pr.json" --ap-dung
git fetch origin '+refs/heads/*:refs/remotes/origin/*' 'refs/tags/luu-tru/*:refs/tags/luu-tru/*'
"$PY" .claude/dev/packet_loop.py kiem-dong-wp --root . --bien-ban <YAML M8> --lease <tệp lease cuối> \
    --bien-nhan-don "$SCRATCH/dot1.json" --bien-nhan-don "$SCRATCH/dot2.json"
```

Ba lệnh `--packet` chỉ đụng nhánh nêu bằng `--nhanh <tên>@<SHA40 đầu nhánh>` (lặp được); công cụ không tự nhận nhánh nào. Chạy
khô không `--nhanh` trước: mục `H4.can_neu_ten` liệt kê nhánh có thể là của packet kèm SHA và packet khác còn lease ở đó. Xem từng
nhánh, rồi nêu đúng nhánh của packet ở cả lượt khô lẫn lượt làm thật. Nhánh có PR cũ phải nêu ở lệnh `pr` trước khi xoá nhánh.

Phiên Claude Code trên web không xoá được ref (proxy chặn, xem `CLAUDE.md` mục *Đẩy ref*): chạy hai lệnh `nhanh` KHÔNG
`--ap-dung` để lấy kế hoạch, tạo tag `luu-tru/*` rồi xoá nhánh qua `ops-don-ref.yml` (`hanh_dong` `tao-tag`, rồi `xoa-nhanh`),
và ghi biên nhận `don_rac.v1` với `che_do: ap_dung`, `lenh` là số run đã dùng. Lấy số run theo tham số `REF` trong log của
run, không theo "run mới nhất": hai phiên dispatch cùng lúc thì run mới nhất có thể là của phiên kia. Đăng biên nhận lên
Issue WP, đọc lại khớp, rồi mới chạy `kiem-dong-wp`.

## Full ref fence và merge evidence

Protocol §5.1/§13.1 quy định phạm vi so sánh. `$SCRATCH` là thư mục ngoài checkout;
ví dụ Bash lưu toàn bộ response, không lọc `--heads`:

```bash
git ls-remote origin > "$SCRATCH/refs-new.raw"
LC_ALL=C sort "$SCRATCH/refs-new.raw" > "$SCRATCH/refs-new.sorted"
diff -u "$SCRATCH/refs-old.sorted" "$SCRATCH/refs-new.sorted"
git show -s --format='%H %P %T' "$MERGE_OID"
```

Ghi rc ngay sau từng lệnh (hoặc chạy từng lệnh riêng); `diff` rc 1 là có khác biệt,
rc lớn hơn 1 là lỗi đọc/so. Script Python sau in delta `ref / old / new` từ hai response
UTF-8 của `ls-remote` đã đọc thành công; hash là SHA-256 của các dòng `OID<TAB>ref<LF>`
sắp xếp theo ref (Unicode code point). Dùng cùng script từ adapter Codex:

```python
import hashlib
from pathlib import Path
import re
import sys

def refs(path):
    result = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        oid, ref = line.split("\t")
        if not re.fullmatch(r"[0-9a-f]{40}", oid) or ref in result:
            raise ValueError("invalid or duplicate ref")
        result[ref] = oid
    if not result:
        raise ValueError("empty remote response")
    raw = "".join(f"{result[r]}\t{r}\n" for r in sorted(result)).encode("utf-8")
    print("REFS", len(result), hashlib.sha256(raw).hexdigest())
    return result

before, after = map(refs, sys.argv[1:])
changed = sorted(r for r in before.keys() | after.keys() if before.get(r) != after.get(r))
for ref in changed:
    print(ref, before.get(ref, "ABSENT"), after.get(ref, "ABSENT"), sep="\t")
raise SystemExit(1 if changed else 0)
```

## Ruleset snapshot và payload ngoài checkout

Phạm vi authority/readback/race: protocol §13.2. Ví dụ chỉ đọc snapshot bằng
`gh api "repos/ducthangho/tra-luat/rulesets/$RULESET_ID" > "$SCRATCH/ruleset-before.json"`.
Đối chiếu [writable fields của API](https://docs.github.com/en/rest/repos/rules#update-a-repository-ruleset)
trước khi dựng payload; không có lệnh mutation trong ví dụ. Python trên snapshot vô hại:

```python
import json
from pathlib import Path
import sys

source = json.loads(Path(sys.argv[1]).read_bytes())
writable = ("name", "target", "enforcement", "bypass_actors", "conditions", "rules")
if any(key not in source for key in writable):
    raise SystemExit("snapshot incomplete for this branch/tag example")
payload = {key: source[key] for key in writable}
Path(sys.argv[2]).write_bytes((json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
```

Ví dụ giữ nguyên nested `rules`/`integration_id`; chưa tạo thay đổi. Nó chỉ chiếu sáu trường
cho shape branch/tag trên, không là validator mọi loại ruleset. Trường mới/shape khác cần
đối chiếu contract (§13.2). Readback CI/provenance dùng ví dụ “Provenance CI” của
`.claude/skills/cross-review/SKILL.md`; comment dùng “Body file và exact readback” của
`.claude/skills/work-packet/SKILL.md`. Trạng thái báo cáo theo protocol §10.2.4.

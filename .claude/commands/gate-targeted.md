---
description: Gate T0–T2 targeted-first — test tập trung trước, full ở T2, không lặp full trên cùng exact identity
---

Áp gate phân tầng theo `docs/PROTOCOL_DA_PHIEN.md` §10.1 và ADR-0072. Lệnh này **không phải affected-test
selector**: phiên phải lấy suite/probe bắt buộc từ Packet Spec, changed paths và risk; path/runner/security/
release/EOL chưa phân loại phải chạy đủ các cổng ở T2 (theo quy tắc bước 3 khi đã có một phần evidence hoặc ở nhánh worker).

Trình tự:

1. Readback exact `HEAD`, tree, tracked status.
2. T1: chạy compile/test mới/sửa, paired controls và suite component. Đỏ thì vá tiếp. Ngoại lệ được chạy full ở đây: ADR-0072 Q2.
3. T2: chạy đủ các cổng bắt buộc một lượt theo ADR-0072 Q1.
   - Chưa có evidence hợp lệ nào: chạy `/gate` (dùng biến thể nhánh worker bên dưới nếu không ở `master`); selftest nằm trong `/gate` là lượt T2, không chạy thêm.
   - Đã có một phần evidence còn đủ exact identity theo §10.1 (ví dụ `selftest` chạy trước approve theo ngoại lệ ADR-0072 Q2): không lặp cổng đã đạt; chỉ chạy riêng từng cổng còn thiếu qua `gate_lifecycle.py run` với đúng tên, `--kind heavy`, lệnh và `--positive-regex` ghi trong `.claude/commands/gate.md`, giữ nguyên kiểm rc và dấu dương của từng cổng (chỉ chạy lại cả bộ khi tiêu chí đặc tả đòi mọi cổng trong cùng một lượt gọi).
   - Biến thể nhánh worker (khác lane land trên `master`): nhánh worker không sửa `RELEASE_MANIFEST.json` (§9). Ở cổng thứ tám (`relverify`), thay cho `release-verify RELEASE_MANIFEST.json --strict --json`, dùng manifest tạm ngoài kho như lane WORKER của `.github/workflows/ci.yml`: sinh manifest tạm bằng `scripts/tl.py release-manifest --root . --out <tam> --json`, kiểm `scripts/tl.py release-verify <tam> --root . --strict --json`, và xác nhận mọi đường dẫn trong manifest tạm đều có trong `git ls-files -z` (phát hiện thiếu tệp bắt buộc và tệp untracked mà không sửa manifest committed). Kiểm `RELEASE_MANIFEST.json` committed giữ cho lane land.
4. Dùng lại evidence CI: bước sinh artifact không chạy ở lượt PR và ở đường nhanh, nên không có artifact ở đó là đúng thiết kế,
   không phải lỗi. Ở lượt có sinh thì tải artifact `gate-evidence-<OS>-<attempt>` của run `gate`; validate exact identity bằng runner dưới.
   Reviewer vẫn chạy adversarial probes và coverage-gap tests độc lập.
   **PHẠM VI CỦA ARTEFACT ẤY — đọc trước khi trích nó làm chứng:** nó chứa bằng chứng của
   **`selftest`**, không phải của cả tám cổng `/gate`. Các cổng còn lại (`workflow-audit`,
   `golden`, `doc-claims`, `determinism`, `release-check`, `release-verify`, `gen_instructions`)
   vẫn chạy trong CI nhưng KHÔNG đi qua `gate_lifecycle.py` nên không có evidence exact-identity
   để tái dùng. Cần chứng cho những cổng đó thì chạy riêng từng cổng còn thiếu theo bước 3 (không lặp `selftest` đã hợp lệ).
   Ghi phạm vi ra đây vì chính mục này từng mô tả một đường KHÔNG TỒN TẠI: trước đợt này không
   có bước CI nào sinh hay tải lên artefact đó (P2 cross-review PR "#141"), nên người làm theo
   rơi xuống nhánh dự phòng mà không hiểu vì sao. Nay bước sinh đã có — và phạm vi phải khai
   đúng bằng phạm vi đo được, kẻo lại thay một lời khai sai bằng một lời khai quá tay.
5. Evidence mà T2 cần dùng lại bị thiếu/red/stale hay sai exact identity ⇒ coi như chưa có evidence cho cổng ấy và chạy lại theo bước 3 (đủ `/gate` hoặc từng cổng thiếu; dùng biến thể nhánh worker nếu không ở `master`).

Chạy một targeted suite có evidence (thay lệnh sau `--` bằng suite của packet):

```bash
cd /c/qh/tra-luat && P=/c/Python313/python
HEAD_SHA=$(git rev-parse HEAD)
BASE_SHA=$(git merge-base origin/master HEAD)
mkdir -p scripts/.tl_state/gate
$P .claude/dev/gate_lifecycle.py run \
  --kind targeted --name packet-component --repo . \
  --evidence scripts/.tl_state/gate/packet-component.json \
  --output scripts/.tl_state/gate/packet-component.out \
  --selected-test packet-component \
  --expected-head "$HEAD_SHA" --base-sha "$BASE_SHA" --timeout-seconds 300 \
  --positive-regex '(?m)^.*\b([1-9][0-9]*)/\1\b[^\r\n]*\r?\n?\Z' -- \
  $P path/to/component_test.py
```

Một suite mutation/subprocess nặng phải đổi `--kind targeted` thành `--kind heavy` và thêm
`--wait-seconds 900`; như vậy nó xếp hàng sau heavy gate khác trên cùng host thay vì tranh CPU/I/O.

Sau khi tải CI artifact, validate fail-closed. Phải truyền system/Python/command đúng lane mà checkpoint yêu cầu;
không dùng runtime local để giả rằng evidence Ubuntu là evidence Windows:

```bash
$P .claude/dev/gate_lifecycle.py validate \
  --evidence /path/to/tl-selftest-Linux.json \
  --output /path/to/tl-selftest-Linux.out \
  --expected-head "$HEAD_SHA" \
  --expected-tree "$(git rev-parse HEAD^{tree})" \
  --expected-base-sha "$BASE_SHA" \
  --expected-name tl-selftest \
  --expected-system Linux \
  --expected-python '<exact-artifact-python-version>' \
  --expected-system-release '<exact-artifact-system-release>' \
  --expected-machine '<exact-artifact-machine>' \
  --expected-python-implementation '<exact-artifact-python-implementation>' \
  --expected-selected-test full-selftest \
  --expected-command-json '["python","scripts/tl.py","--selftest"]' \
  --expected-positive-regex '(?m)^.*\b([1-9][0-9]*)/\1\b[^\r\n]*\r?\n?\Z' \
  --require-current-runner
```

`python_version` phải lấy từ artifact, không đoán patch version; ví dụ trên chỉ minh họa hình dạng. `reusable=false`,
artifact thiếu, tracked tree bẩn hoặc SHA/tree/runner/command/runtime lệch đều là thiếu evidence, không phải pass.

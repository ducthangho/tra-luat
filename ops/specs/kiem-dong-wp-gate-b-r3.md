tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
---
kieu: dac_ta_packet
packet: KIEM-DONG-WP-GATE-B
packet_id: kiem-dong-wp-gate-b
revision: 3
thay_the_revision: 2   # sha256 235be239d8236bcabd42c28ae88cb895c2789303934bc8c1dce416bd9571392c (agy, lượt 2 APPROVE: 0 P0, P1, P2; còn mở 2 lớp P3)
packet_issue: 1911
review_class: sensitive
continuation_base: 022f86a62b2acb295945f662e24c4520b10073ef
windows: required
trang_thai: nhap
---

# kiem-dong-wp-gate-b r3 — workflow đo lại Issue packet vừa đóng và mở lại khi chưa đủ điều kiện đóng WP

> **A1** (#1878) và **A2** (#1879) đã land: `ops/kiem_dong_wp_gate.py` chỉ đọc, chạy tay, in một quyết định. **B** (packet này) cho nó chạy tự động
> khi một Issue bị đóng. Packet áp `ADR-0060` mà ra `DO` hay `KHONG_DO_DUOC` thì workflow mở lại Issue và đăng một comment nêu mốc thiếu; `DAT` thì
> không ghi gì. B **chạm E5**: chủ kho duyệt băm đặc tả này trước khi cấp lease. r3 đóng hai lớp P3 còn mở sau review
> lượt 2 (mục 13.1); mục tiêu, phạm vi và khung B1 giữ nguyên như r2.

**`nguon_cap_viec`:** https://github.com/ducthangho/tra-luat/issues/1911, lát B của #1864. Quyết định còn hiệu lực từ #1864: G2 (Q1–Q8 theo khuyến nghị)
`issuecomment-8020087743`; G3 "Split into A and B" `issuecomment-8020088035`; G4 (họ Opus mức cao trở lên thi công, agy Helium review theo lớp)
`issuecomment-8020088319`. Các lần nâng trần của #1864, A1, A2 **không** mang sang (mục 7).

**Tài liệu gốc.** *Đặc tả A1*: `ops/specs/kiem-dong-wp-gate-a1-r2.md` tại `e6971a856499322a007767c85560a3567547c471`. *Đặc tả A2*: `ops/specs/kiem-dong-wp-gate-a2-r2.md`, sha256
bắt đầu `8c06f7cc`. *F04* là finding P1 của lớp `an-ninh-workflow-va-vong-lap-dong-mo` trong `ops/reviews/kiem-dong-wp-gate-spec-review-1-antigravity/VERDICT.md`. *Verdict lượt 1*:
`ops/reviews/kiem-dong-wp-gate-b-spec-review-1-antigravity/VERDICT.md` tại `8c9fd8dbc35c2deb1c48ffb3315f73f1e47ce243`; **V1.k(j)** là biểu hiện j của finding F0k ở đó. *Verdict lượt 2*:
`ops/reviews/kiem-dong-wp-gate-b-spec-review-2-antigravity/VERDICT.md` tại `1341835149e827dcb13d107aaf0fd952e25954c2`; **V2.4(j)** là điểm j của F04 ở đó, **V2.5** là F05, **V2.0** là ghi chú không tính finding. Các tệp này và mục 4
của `ops/specs/kiem-dong-wp-gate-r3.md` tìm ở `master` trước, chưa thấy thì ở nhánh `claude/optimistic-clarke-xx75ij`; thứ định danh tệp là băm. Mã Q1.6, Q3.3, Q3.5, Q4.1, Q4.2, Q5 là
của hai đặc tả A và giữ nguyên nghĩa. Mã B0–B9 là của tệp này.

## 0. Cách chạy

- **Executor** `claude`, đường subscription, model theo G4; lệnh, env gỡ khoá API, `--permission-mode acceptEdits`, `--effort high` trở lên và Trust Folder đúng như mục 0 của đặc tả A1, với
  `--expected-head` là `continuation_base` ở trên.
- **Hai tệp executor bị chặn ghi:** tệp 1 (`.github/**`) và tệp 4 (`.claude/**`) của mục 3. Executor ghi chúng thành **một tệp vá ngoài cây** và chạy bộ test trong một bản sao tạm của
  kho đã áp bản vá. Phiên điều phối áp tay bằng `git apply`, so sha256 hai tệp với bản trong bản sao tạm, rồi chạy lại N1–N19 trên cây thật trước khi commit.
- **Reviewer** `google_antigravity`, họ `gemini`, model theo G4, qua `launcher.py run`. Sandbox của nó có thể không có mạng, nên phiên điều phối đưa sẵn mirror đủ `refs/heads/*` và
  `refs/tags/luu-tru/*` cùng readback JSON thô của các Issue ở mục 6.1.
- **Nhánh.** Đặc tả và lease ở nhánh `ops/` riêng; lease ghim đặc tả bằng `spec_ref` (`ADR-0063`) và chép khối `nang_tran` của mục 7. Mã rẽ từ `continuation_base`.
- **Hai kịch bản nhúng**, mục 14: `do_nen_b.py` (số nền) và `kiem_b.py` (N18, N20–N22, N24, tự kiểm đặc tả). **Lệnh trích** dưới đây lấy kịch bản ra khỏi chính đặc tả rồi chạy, không ghi tệp nào;
  viết tắt là `TRICH <kịch bản> <đối số>`. sha256 của từng kịch bản ở mục 14, tính trên chữ giữa hai dòng rào.

```text
python3 -B -c "import re,sys;t=open(sys.argv[1],encoding='utf-8').read();sys.argv=sys.argv[2:];exec(re.search(r'(?ms)^\x60{3}python '+re.escape(sys.argv[0])+r'\n(.*?)^\x60{3}$',t)[1])" ops/specs/kiem-dong-wp-gate-b-r3.md <kịch bản> <đối số>
```

## 1. Phép đo nền

**H** = `022f86a62b2acb295945f662e24c4520b10073ef` (merge PR #1909, tree `987275e5e45a5e280bfa264ef7870a11ef992c49`, giờ committer 05:10:15Z 25-12-2026): `continuation_base`. **H0** = `c423f998134f896196a5a0606337c65df45194d0`,
nền của r1. **T** = tập ref cục bộ của clone soạn: `refs/remotes/origin/*` trừ `HEAD`, cộng `refs/tags/luu-tru/*`. Packet soạn cấm dùng mạng, nên T là bản sao mà phiên điều phối đã fetch, không
phải máy chủ lúc này; không số nào ở đây lấy từ API. Mọi số nguồn T do một lần chạy `TRICH do_nen_b.py .` in ra, không chép tay từ r1 hay từ verdict.

| đo cái gì (nguồn T, đo 05:39Z 25-12-2026) | kết quả |
|---|---|
| ref | **1.575** = 521 nhánh `origin` + 1.054 tag `luu-tru`; `origin/master` = H |
| sha256 của tập ref (dòng `<oid> <ref>\n`, xếp theo tên) | `073c3d7e6e4056c55a37130810b08f27b280aef71b8e7c57dede81cc7f2d5efb` |
| blob lease khác nhau (`_quet` của bộ thu) | **1.532** |
| Issue có ít nhất một blob vai `executor`, `operator` hay vắng `role` (tập `V` của B3 khác rỗng) | **388**; thêm 3 Issue (#213 #214 #728) chỉ có vai khác |
| Issue có blob mang `role` ngoài năm vai của Q3.5 | **0** |
| trong 388 Issue ấy, theo luật B3 | **197** áp · **191** không áp · 0 `khong_ro_moc` |
| Issue đổi kết luận nếu chỉ đọc `leased_at_utc` | **10**: #1166 #1170 #1302 #1303 #1308 #1309 #1422 #1434 #1448 #1707 |
| Issue đổi kết luận nếu đọc thêm `lease_until` | 0 |
| mục giờ, đơn vị là cặp (blob của `V`, trường) với hai trường `leased_at_utc`, `lease_expires_at_utc` | **2.689** |
| trong đó, mục ngoài mẫu `YYYY-MM-DDTHH:MM:SSZ` | **80** ở 8 Issue (#463 #607 #1166 #1173 #1174 #1271 #1287 #1325): 72 mục dạng `.ffffff+00:00`, 8 mục dạng `.ffffffZ` |
| Issue đổi kết luận nếu B3 bác 80 mục ấy · mục mà mẫu nới của B3 cũng bác | 0 · 0 |
| blob không đọc được `packet_issue` | **1**: `411191c2`. Nó **chỉ tham chiếu Issue #484** (`authority_url`, `granted_on_instruction`); `355` và `972` là chữ số nằm trong `spec_hash`, `write_set_hash` |
| số mà luật dò chữ số của Q3.3 thấy trong blob ấy | 3 Issue có `V` (#355 #484 #972), cả ba **không áp**; 33 số khác không có `V` (như #1, #234, #2026; bốn số dài hơn năm chữ số), sẽ ra `nghi_packet` nếu là Issue và bị đóng |
| thời gian | `_quet` 0,62 s một lần; phân loại mọi blob cho một Issue 0,83 s |

Tập ref đổi từng giờ. Chạy lại mà băm tập ref **bằng** băm trên thì mọi số phải bằng; băm **khác** thì đó là phép đo mới, và thứ phải giữ là các bất biến mà quyết định dựa vào: đọc hai trường giờ chứ không một (B3), 0
Issue `khong_ro_moc`, 0 `role` ngoài năm vai, ba Issue #355 #484 #972 đều không áp. Bất biến nào gãy thì dừng, sửa đặc tả.

r3 chạy lại đúng kịch bản ấy lúc 06:42Z 25-12-2026: **1.576** ref = 522 nhánh + 1.054 tag, băm tập ref bắt đầu `07044cd4`. Trừ thời gian, mọi số khác của bảng như cũ và bốn bất biến giữ. Reviewer lượt 2 đo trên một tập ref
khác, `master` đã tiến một PR, và bốn bất biến cũng giữ (mục 1 của verdict lượt 2).

| đo cái gì (không phụ thuộc T) | cách đo | kết quả | nguồn |
|---|---|---|---|
| ba merge sau H0 | `git log --first-parent H0..H` · `git diff --name-only H0 H` | #1910 (`d5bc664e`), #1876 (`8e47abca`), #1909 (`022f86a6`); 22 tệp đổi, **0** tệp thuộc `write_set` | H0, H |
| blob nền | `git rev-parse <oid>:<tệp>` ở H0 và H, hai cột bằng nhau | `ops/kiem_dong_wp_gate.py` `38e8fe04` · `ops/kiem_dong_wp_gate_test.py` `a180e6aa` · `.claude/dev/packet_loop.py` `115a47f6` · `.claude/dev/ci_dang_ky_test.py` `f94d0edb` · `ADR-0060` `cd611290` · PROTOCOL `325ddb47` | H0, H |
| bộ test của bộ thu | `python3 ops/kiem_dong_wp_gate_test.py`, r1 đo | rc 0, 77 s; `CA: 40/40 dat`, `DOT BIEN: 304/304 bi giet dung ly do`, `TONG: DAT`. r2 **không chạy lại** ở H; `launcher.py` đã đổi sau H0 mà bộ ấy có chép nó | H0 |
| mã lý do bộ thu phát được | quét chữ `Do("…")`, `KhongDoDuoc("…")` và `ma_ly_do="…"` | **19** mã: 4 của `DO`, 15 của `KHONG_DO_DUOC` | H |
| workflow trong kho | đọc YAML 15 tệp `.github/workflows/*.yml` | **0** tệp nghe `issues`; 3 tệp có `issues: write` (`canh-do-lien-tiep`, `canh-tuoi-audit`, `ops-publish-lease`); 11 tệp có `concurrency` | H0 (15 tệp ấy không đổi tới H) |
| action ghim SHA đã có trong kho | `git grep -E '(checkout\|setup-python)@[0-9a-f]{40}'` | `actions/checkout@11bd7190…` ở `dkmt-bin.yml`, chú thích `v4.2.2`; `actions/setup-python@a26af69b…` ở commit `b111588d` (nhánh `agent/wp1579-g2-codex`), không chú thích. Tag nào trỏ tới hai OID ấy: **`KHONG_DO_DUOC`** | H, `b111588d` |
| tự động hoá đóng Issue | `rg` chữ `"state": "closed"` trong `ops/*.py`, bỏ tệp test | `ops/canh_do_lien_tiep.py` đóng Issue cảnh báo của chính nó, bằng `GITHUB_TOKEN`; `ops/don_rac.py` chỉ đóng PR | H0 |
| mốc land `ADR-0062` | `git log -1 --format=%cI 1f0941e9` · `rg ADR0062_TIME .claude/dev/packet_loop.py` · `ADR-0063` | giờ committer 2026-11-04T08:36:**23**Z; `merged_at` của GitHub, cũng là hằng `ADR0062_TIME` của cổng, 2026-11-04T08:36:**24**Z. B dùng hằng của cổng (B3) | H |
| ba OID đầu tệp (`ADR-0055`, `0053`, `0060`) | `cat-file -e <L>:<tệp>` · `cat-file -e <L>^1:<tệp>` · `<L>` trong `rev-list --first-parent H` | cả ba: 0 · 128 · có | H |
| sáu vị trí cổng của §20 | `git grep -c -E 'ADR-0060\|dieu_kien_merge' H` từng tệp | `packet_loop.py` **10** dòng (`ADR-0060` M11 còn ghi 9), năm tệp kia 0 | H |
| comment của bot làm bộ thu đọc nhầm | r1 đo bằng bản mẫu trong bộ nhớ, đưa thân do `github-actions[bot]` đăng vào `thu_m8`, `thu_don_rac`, `thu_mien` | thân thô có rào `yaml` mang ba khoá M8 ⇒ **được nhận là M8 thật**; thân có rào `json` hỏng ⇒ `khoi_hong`. N14 đo lại trên mã thật | H0 |
| hàm khử của B8 | `TRICH kiem_b.py khu` | 20.007 đầu vào (7 cố định, 20.000 ngẫu nhiên với hạt giống cố định): luỹ đẳng, ≤ 300 ký tự, không còn `/blob/`, `/tree/`, `skip-checks` hay ký tự cấm, vẫn là NFC; 6 đột biến đều bị giết, gồm luật chèn dấu cách của r1 | tệp này |
| khung B1 cùng bảng đột biến YAML | `TRICH kiem_b.py khung` | 34 đột biến YAML: chữ cũ của từng cái có đúng một chỗ, sửa xong vẫn là YAML đọc được và khác cấu trúc; 4 `uses:` ghim SHA40; 11 biểu thức; 4 thân `run` | tệp này |
| văn phạm lời miễn của B5 | bản mẫu trong bộ nhớ, `khoi_rao` thật, 17 dòng | nhận đúng 4 (dòng đúng, CRLF, thụt đầu dòng, lý do có `<x>` lẫn chữ khác), bác 13, gồm `<lý do>` | H |
| lớp review | `lease_publish._tinh_lop_tu_write_set` trên bảy đường dẫn mục 3 | `sensitive`, cả bộ và từng tệp | HEAD soạn |
| `actionlint`, `shellcheck` có chạy được trên máy soạn không | `python ops/cong_cu.py kiem-tra --json` | `actionlint` 1.7.7, `shellcheck` 0.12.0, canary `actionlint_shellcheck` `DAT` (bắt đúng SC1003). Canary này đo **công cụ**, không đo tệp 1 | HEAD soạn |
| `actionlint -shellcheck=` trên khung B1, tức phần YAML và biểu thức | reviewer lượt 2, trên khung **r2** | rc 0, đầu ra rỗng. Khung r2 khác khung r1 ở ba dòng `uses:` đổi sang OID và một bước mới (`setup-python` của job `ghi`), nên có bốn `uses:`; khung r3 bằng khung r2 từng byte (N24 kiểm cả hai câu) | verdict lượt 2 |
| `shellcheck` trên bốn thân `run` của khung B1 | reviewer lượt 2, lệnh ở N19, `shellcheck` 0.11.0 | rc 0 cho cả bốn thân; canary ra rc 1 với `SC2086`. Phiên soạn r3 không được cấp phép gọi hai công cụ này nên không tự đo lại | verdict lượt 2 |
| người giữ write set | `python3 ops/lease_publish.py ai-dang-giu --root . <đường dẫn>` | **`KHONG_DO_DUOC`**: lệnh so với máy chủ, phiên soạn không có mạng. Đo cho cả bảy đường dẫn lúc cấp lease | — |
| số Issue bị đóng mỗi tháng, phút Actions B sẽ tốn | — | **`KHONG_DO_DUOC`** (cần API). N25 đo thời gian một lượt | — |

**Kích thước.** `git diff --numstat <M>^1 <M>` tại merge land: #1670 `canh_do_lien_tiep` 989 dòng (workflow 26, mã 230, test 732, `MOI` 1); #1589 `danh_gia_gate` 939 (mã 237, test 701, `MOI` 1); A1 1.549; A2
486. Bộ test của bộ thu ở H: 1.169 dòng cho 304 đột biến, tức 3,8 dòng mỗi đột biến. Dự toán của B, dòng thêm: tệp 1 70–80; tệp 2 285–340; tệp 3 835–995 cho 199 đột biến (4,2–5,0 dòng mỗi đột biến, cao hơn vì ít đột biến
hơn trên cùng phần giàn); tệp 4 1; tệp 5 22–30; tệp 6 2–3. Tổng tệp 1–6: **1.215–1.449** ⇒ vượt `ADR-0053` ở cả số tệp lẫn số dòng, xem mục 7.

## 2. Quyết định

### B0 Bất biến

1. Chưa có **chứng cứ dương** rằng Issue là packet áp `ADR-0060` thì không ghi gì lên nó. Không đo được cũng là chưa có chứng cứ: lượt chạy đỏ, Issue giữ nguyên.
2. Với packet áp, chỉ ba thứ cho Issue đóng yên: `DAT`, hủy hợp lệ, lời miễn của chủ kho (B5). Mọi thứ khác, kể cả bộ thu hỏng, là mở lại, trong trần của B7.
3. Workflow chỉ có hai phép ghi: mở lại Issue N, và đăng một comment lên Issue N. Nó không đóng Issue, không sửa trường khác, không đụng Issue khác, không ghi kho.
4. Workflow đo theo **trạng thái lúc chạy**, không theo nội dung sự kiện. Chạy lại một lượt cũ, hay mất một lượt giữa hàng đợi, không cho kết quả khác.
5. Không nhận ra thì không xanh: `role` lạ, giờ không đọc được, trường sai kiểu, công cụ vắng đều ra mã 1 hay `KHONG_DO_DUOC`, không bao giờ ra mã 0 im lặng.
   Ngoại lệ duy nhất, có chủ đích: blob lease hỏng nhắc tới một Issue `khong_ap` (B3, hàng 6). Mã vẫn 0, nhưng tóm tắt nêu số blob ấy.

### B1 Tệp workflow

Tệp 1 phải bằng khung dưới đây về cấu trúc (N1); chú thích đầu tệp do executor viết, không chứa biểu thức Actions.

```yaml
name: ops-kiem-dong-wp
on:
  issues:
    types: [closed]
  workflow_dispatch:
    inputs:
      issue:
        description: "Số Issue của packet"
        required: true
        type: string
      ap_dung:
        description: "Ghi thật lên Issue (mặc định chạy khô)"
        required: false
        default: false
        type: boolean
permissions: {}
concurrency:
  group: ops-kiem-dong-wp-${{ github.event.issue.number || inputs.issue }}
  cancel-in-progress: false
jobs:
  thu:
    if: github.repository == 'ducthangho/tra-luat'
    runs-on: ubuntu-latest
    timeout-minutes: 25
    permissions:
      contents: read
      issues: read
    outputs:
      can_ghi: ${{ steps.thu.outputs.can_ghi }}
      viec: ${{ steps.thu.outputs.viec }}
    steps:
      - name: chỉ chạy bản của nhánh mặc định
        if: github.ref != format('refs/heads/{0}', github.event.repository.default_branch)
        run: exit 1
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
        with:
          ref: ${{ github.sha }}
          fetch-depth: 0
          persist-credentials: false
      - uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065 # v5.6.0
        with:
          python-version: "3.12"
      - run: python3 -m pip install --quiet PyYAML==6.0.3
      - id: thu
        run: python3 ops/kiem_dong_wp_mo_lai.py thu
        env:
          GH_TOKEN: ${{ github.token }}
          SO_ISSUE: ${{ github.event.issue.number || inputs.issue }}
          AP_DUNG: ${{ (github.event_name == 'issues' && vars.KIEM_DONG_WP_AP_DUNG == '1') || (github.event_name == 'workflow_dispatch' && inputs.ap_dung) }}
  ghi:
    needs: thu
    if: needs.thu.outputs.can_ghi == 'true'
    runs-on: ubuntu-latest
    timeout-minutes: 5
    permissions:
      contents: read
      issues: write
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
        with:
          ref: ${{ github.sha }}
          persist-credentials: false
      - uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065 # v5.6.0
        with:
          python-version: "3.12"
      - run: python3 ops/kiem_dong_wp_mo_lai.py ghi
        env:
          GH_TOKEN: ${{ github.token }}
          SO_ISSUE: ${{ github.event.issue.number || inputs.issue }}
          VIEC: ${{ needs.thu.outputs.viec }}
```

- **Quyền.** Mức tệp rỗng. Job `thu` đọc dữ liệu lạ (comment, lease, mã cổng) và **không** có quyền ghi nào. Job `ghi` có `issues: write` nhưng không chạy bộ thu, không cài gói ngoài, và chỉ
  được sinh khi có việc phải ghi; `DAT` thì không token ghi nào được cấp.
- **Giới hạn thật của token.** GitHub không bó được `issues: write` vào một Issue: token của job `ghi` ghi được mọi Issue của kho. Thứ bó nó vào Issue N là mã (B7, danh sách hai đường ghi) và N11,
  không phải quyền. Tài liệu nào nhắc tới điểm này phải nói đúng như vậy.
- **Action.** Mọi `uses:` ghim commit SHA đủ 40 hex (PROTOCOL §11 mục 4), và hai job chạy cùng một bản Python. Hai OID lấy từ kho (mục 1). Chữ `v4.2.2`, `v5.6.0` là chú thích, không cổng nào đọc; trước khi chủ kho duyệt băm, phiên
  điều phối đo `git ls-remote https://github.com/actions/checkout 'refs/tags/v4.2.2*'` và cùng lệnh cho `setup-python` với `v5.6.0`. OID không khớp tag ⇒ sửa ở revision mới, không sửa lúc thi công.
- **Mã chạy.** Với sự kiện `issues`, GitHub lấy định nghĩa từ nhánh mặc định. Với gọi tay, bước đầu đỏ khi ref không phải nhánh mặc định, trước khi checkout. Hai job cùng checkout `github.sha`, không
  theo tên nhánh, nên không chạy hai bản khác nhau. Còn hở: người có quyền ghi kho sửa được chính tệp YAML trên nhánh của họ rồi gọi tay. Chỗ ấy ruleset mới đóng được, B không khai là đã đóng.
- **Biểu thức.** Không `run` nào chứa biểu thức Actions, kể cả trong chú thích của thân `run`. Tệp có đúng 11 biểu thức `${{ … }}` và ba `if:` trần như khung; không biểu thức nào đọc tiêu đề, thân Issue, nhãn hay tên người.
  Số Issue đi qua `env` rồi được kiểm ở B2.
- **Công tắc.** Có đúng hai đường ghi thật: sự kiện `issues` khi biến kho `KIEM_DONG_WP_AP_DUNG` bằng `1`; hoặc gọi tay `workflow_dispatch` với `ap_dung: true`, **không cần** biến kho. Mọi trường hợp khác chạy khô, gồm gọi tay để
  mặc định. Xoá biến chỉ tắt đường thứ nhất. Cùng nếp với `ops-don-rac-lich.yml`; lý do ở mục 6.1.

### B2 Đọc Issue

Cả `thu` lẫn `ghi` kiểm env trước mọi việc khác: `GITHUB_ACTIONS` bằng `true`, `GITHUB_REPOSITORY` bằng đúng `ducthangho/tra-luat`, `GH_TOKEN` sau `.strip()` khác rỗng và không chứa `\r` hay `\n`, `SO_ISSUE` khớp trọn `[1-9][0-9]{0,8}`
(chữ số ASCII). Sai ⇒ mã 2, không lời gọi mạng, không in gì của token. Token B dùng ở mọi chỗ (đầu `Authorization`, base64 của B9, env của tiến trình con) là giá trị **đã** `.strip()`, cùng luật với `lay` của bộ thu. Chỉ chạy trong Actions vì
dòng che ở B9 chỉ có nghĩa với runner; chạy ở máy khác thì chính dòng ấy làm lộ token.

**Luật GET**, áp cho mọi GET của B (B2, B7.2–B7.5): gốc API là hằng trong mã, không theo chuyển hướng, 30 s mỗi lần, 5xx hay hết giờ thử tối đa 3 lần, phản hồi phải có đầu `X-GitHub-Request-Id`, thân đọc bằng `doc_json` của bộ thu
(khoá trùng, `NaN`, sai UTF-8 đều là hỏng). Mã khác 200 là hỏng.

`thu` GET `/repos/ducthangho/tra-luat/issues/N`. Phải đủ: object, `type(number) is int` bằng N, không có khoá `pull_request`, `html_url` bằng đúng `https://github.com/ducthangho/tra-luat/issues/N`, `state` đúng bằng `open` hay `closed`, và khi
`state` là `closed` thì `closed_at` **bắt buộc có** và qua `_ngay` của bộ thu. Sai vế nào (gồm PR, Issue đã chuyển kho trả 301, Issue đã xoá trả 404 hay 410, `closed_at` vắng hay `null`) ⇒ `khong_doc_duoc_issue`, **mã 1**, dừng ngay ở đây: chưa `fetch`,
chưa gọi bộ thu, không đẩy giá trị hỏng sang `ghi`. `state` là `open` ⇒ `khong_can`, mã 0.

### B3 Issue này có phải packet áp `ADR-0060` không

`thu` tự quét, không suy từ mã lý do của bộ thu, vì bộ thu có thể dừng trước bước tìm lease. Trước khi quét: `git fetch --prune` đúng hai refspec trong hằng `CHUA_REF` của bộ thu, gọi qua hàm `git()` của nó nên mỗi lần có hạn
`HET_GIO_GIT` = 120 s và quá hạn thì diệt cả nhóm tiến trình. Tập ref là `refs/remotes/origin/*` (trừ `HEAD`) và `refs/tags/luu-tru/*` cục bộ; đọc blob bằng `_quet`, phân loại bằng `_cua_ai` của bộ thu. Trong các blob loại `N`: `V` là blob có
`role` vắng, `executor` hay `operator` (`VAI`, Q3.5); `L` là blob có `role` ngoài `VAI + VAI_BO`, kể cả `null` và sai kiểu. Xét các hàng **theo thứ tự**, dừng ở hàng đầu tiên khớp:

| kết quả quét | kết luận | việc | mã |
|---|---|---|---:|
| fetch, git hay `_quet` lỗi sau 3 lượt | `khong_quet_duoc` | không ghi | 1 |
| `V` rỗng, `L` rỗng, không blob loại `hong` | `khong_phai_packet` | không ghi | 0 |
| `V` rỗng, có `L` hay có blob loại `hong` | `nghi_packet` | không ghi | 1 |
| `V` có giờ ≥ mốc | **packet áp** | đi tiếp B4 | — |
| `V` không có mục giờ nào, hay có mục giờ không đọc được | `khong_ro_moc` | không ghi | 1 |
| `L` khác rỗng | `nghi_packet` | không ghi | 1 |
| còn lại: mọi giờ của `V` đọc được và < mốc | `khong_ap` | không ghi | 0 |

- *Mục giờ* là mọi khoá `leased_at_utc`, `lease_expires_at_utc` có mặt trong `V`. *Đọc được* khi giá trị là chuỗi khớp trọn `YYYY-MM-DDTHH:MM:SS`, phần lẻ tuỳ chọn 1–9 chữ số, rồi `Z` hay `+00:00`, và là ngày giờ có thật; so sau khi bỏ phần lẻ.
  B3 **nhận** hai dạng có phần lẻ vì kho có 80 mục như vậy (mục 1). Bác chúng thì hôm nay không Issue nào đổi kết luận, nhưng một packet mà giờ muộn nhất viết theo dạng ấy sẽ thành `khong_ap` im lặng. Múi giờ khác, `null`, số: không đọc được.
- *Mốc* là hằng `MOC_ADR0062 = "2026-11-04T08:36:24Z"`, bằng `ADR0062_TIME` của `packet_loop.py` và `merged_at` mà `ADR-0063` ghi; giờ committer của chính commit ấy sớm hơn một giây. N6 so hằng với mã cổng.
- Theo `ADR-0062` N1, packet chưa merge lúc ấy thì chịu `ADR-0060`; lease còn hạn sau mốc là dấu của packet như vậy. Không dùng nhãn hay tiêu đề Issue (`INV-23`). Bỏ luật mốc thì 191 Issue cũ ở mục 1, đóng lúc nào cũng bị mở lại vì không có M8.
- `role` gõ sai không làm packet biến mất: chỉ có `L` thì đỏ, có thêm `V` áp thì B4 chạy và bộ thu tự báo `lease_hong` (Q3.5).
- **Hàng 6 (`L` khác rỗng) cố ý bỏ qua blob loại `hong`.** Hệ quả: một blob hỏng **mới**, không đọc được `packet_issue` mà nhắc N, xuất hiện trên một Issue cũ `khong_ap` thì **không** bật `nghi_packet`; Issue ấy vẫn ra `khong_ap`, mã 0. Nếu blob ấy thật
  là lease mới của packet N thì lần đóng này lọt. Chấp nhận vì ba lẽ. (i) `411191c2` là `hong` với cả #355, #484, #972 (mục 1); xét `hong` ở hàng 6 thì ba Issue cũ ấy đỏ mỗi lần đóng, và không có lối ra nào trong `write_set`. (ii) Luật dò chữ số
  của Q3.3 khớp cả số nằm trong băm, nên mỗi blob hỏng mới lại làm đỏ oan mọi Issue cũ trùng số. (iii) Blob thiếu `packet_issue` không cấp quyền cho ai: `kiem` của `ops/lease_publish.py` bác nó với mã 8, đo trên chính `411191c2`. Chỉ cần một lease đọc
  được có giờ ≥ mốc là packet đã dừng ở hàng 4. Tóm tắt của lượt nêu số blob bị bỏ qua (B9).

### B4 Gọi bộ thu, và nghĩa của mã thoát

Mỗi lượt đo: `git fetch --prune` như B3; `<python> -B ops/kiem_dong_wp_gate.py --lay --issue N --readback <dir>`, `<dir>` mới cho **từng lượt**; rồi `… --issue N --readback <dir> --root <kho>`, không `--lease`. Gọi bằng danh sách đối số, không
qua shell. Hạn 180 s cho `--lay`, 420 s cho chế độ quyết định (dùng `_chay` của bộ thu để diệt cả nhóm). Stdout, stderr của bộ thu vào tệp.

| lệnh | mã | đầu ra | hiểu là |
|---|---:|---|---|
| `git fetch` | lỗi, quá hạn | — | đo lại; hết lượt ⇒ `KHONG_DO_DUOC` `git_loi` |
| `--lay` | 0 | stdout rỗng | đọc tiếp |
| `--lay` | 10 | stdout rỗng | đo lại; hết lượt ⇒ `KHONG_DO_DUOC` `readback_hong` |
| quyết định | 0 | JSON `DAT` | `DAT` |
| quyết định | 12 | JSON `DO` | `DO`, giữ `ma_ly_do`, `thieu` |
| quyết định | 10 | JSON `KHONG_DO_DUOC` | `ref_lech`, `git_loi`, `cong_khong_do_duoc` ⇒ đo lại, hết lượt thì giữ mã ấy; mã khác ⇒ giữ ngay |
| cả hai | 2 | stdout rỗng | `KHONG_DO_DUOC` `bo_thu_hong`: đối số do chính B dựng, nên mã 2 là lỗi của B. Không đo lại |
| cả hai | mã khác, quá hạn, `--lay` có stdout, JSON không đúng khuôn | — | `KHONG_DO_DUOC` `bo_thu_hong` |

- *JSON đúng khuôn*: đúng một dòng, đọc được bằng `doc_json`, đúng tập khoá `KHOA_RA`, `schema` bằng `kiem_dong_wp_gate.v1`, `type(issue) is int` bằng N, `quyet_dinh` khớp mã thoát theo `MA_THOAT`, `ma_ly_do` là `null` khi và chỉ khi `DAT`, không thì
  thuộc 19 mã và thuộc đúng nhóm `DO` hay `KHONG_DO_DUOC` của nó; `thieu` là danh sách mà mọi phần tử là chuỗi; `lease_id`, `merge_commit`, `m8_url` mỗi trường là chuỗi hay `null`. Không tin mã 0 một mình.
- Tối đa **3** lượt đo, cách nhau 20 s, không bắt đầu lượt mới sau giây thứ 480 **tính từ lúc `thu` bắt đầu**. Trường hợp xấu nhất là 480 + 120 + 180 + 420 = 1.200 s, nằm trong `timeout-minutes: 25`. Quá mốc ấy mà chưa lượt nào bắt đầu ⇒ `KHONG_DO_DUOC` `git_loi`. Đo lại là để vượt một lần push chen giữa `fetch` và `ls-remote`.
- **Một lượt, một ảnh.** Kết luận của B4 và hai phép xét ở B5 đọc cùng `<dir>` của **lượt cuối cùng đã chạy**. Lượt cuối hỏng ở `fetch` hay `--lay` thì không có `<dir>` nào, dù lượt trước đã lấy được: không ghép quyết định của lượt này với comment của lượt kia.

### B5 Hủy và miễn

Chỉ xét khi B4 không ra `DAT` và `<dir>` của lượt cuối đọc được bằng `doc_readback`; không đọc được thì coi như không hủy, không miễn.

- **Hủy hợp lệ** khi đủ ba vế: `state_reason` là `not_planned` hay `duplicate`; `closed_by.login` bằng đúng `ducthangho`; và Issue không có khối nào mà `_khoi_m8` nhận là khối M8, của tác giả Q4.1. Đây là đường đóng Issue của packet bị hủy hay tách theo
  `ADR-0069` Q3. Có M8 thì packet đã khai land, nên đóng *not planned* hay *duplicate* không thay được `DAT`.
- Vế thứ ba **cố ý rộng** hơn `thu_m8`: tính cả khối hỏng, khối trong rào nhãn khác như `text`, và M8 ghi tên packet khác. Executor không được lọc hẹp lại theo nhãn rào hay theo `packet`. Chặn oan một lần hủy chỉ tốn một dòng miễn; bỏ sót một M8 thì đóng yên một packet đã land mà chưa đạt.
- **Lời miễn** khi có comment của `ducthangho` trên Issue N mang một dòng, sau khi bỏ khoảng trắng hai đầu, khớp trọn `mien_buoc: #([1-9][0-9]{0,8}) mo_lai_wp — (\S.*)` với nhóm 1 bằng N. Dòng tách và che như Q4.6: ngoài rào, ngoài comment HTML, không chữ
  đứng trước trên cùng dòng ở thân gốc. Nhóm 2 khớp trọn `<[^<>]*>` là chữ giữ chỗ chép từ mẫu ⇒ không miễn. Dòng sai thì không miễn gì.
- Lời miễn này là lối ra cho mọi ca bộ thu không bao giờ ra `DAT` được: K1 đã được miễn mà bộ thu vẫn báo `dieu_kien_merge_sai` (đặc tả A1 mục 11 giao B xử), lease cuối có neo, `lease_mo_ho`, ref đã dọn làm `D2b` đỏ.
  Comment của B8 nêu đúng dòng phải viết.
- Mọi phiên agent đăng comment và đóng Issue bằng danh tính `ducthangho`, nên hai vế về tác giả chặn được người khác và bot, **không** phân biệt chủ kho với agent. Agent ghi hộ theo `ADR-0067`.

### B6 Quyết định của `thu`

`DAT` ⇒ mã 0, không việc ghi, **không** comment xác nhận: bản ghi M8 là điểm cuối (`ADR-0060` M8), kết quả nằm ở tóm tắt của lượt chạy. Hủy ⇒ `huy`, mã 0. Miễn ⇒ `mien`, mã 0. Còn lại ⇒ *cần mở lại*:

- `AP_DUNG` đúng bằng chữ `true` ⇒ `can_ghi=true` và `viec=<JSON>`, mã 0. Mọi giá trị khác ⇒ chạy khô: `can_ghi=false` và `viec=` rỗng, tóm tắt ghi `CHẠY KHÔ: sẽ mở lại` kèm mã lý do; mã 0, riêng `bo_thu_hong` mã 1.
- `viec` là một dòng JSON ASCII, tập khoá đóng `kiem_dong_wp_viec.v1`: `schema`, `issue`, `closed_at`, `nguoi_dong`, `quyet_dinh`, `ma`, `thieu` (tối đa 20 dòng đã khử, bỏ dòng rỗng), `thieu_con` (số dòng bỏ bớt), `lease_id` (đã khử), `merge_commit`, `m8_url`.
  Bốn trường phụ `nguoi_dong`, `lease_id`, `merge_commit`, `m8_url` không qua được luật dạng của B7.1 thì `thu` ghi `null`, không ghi giá trị xấu. `closed_at` **không** thuộc nhóm ấy: nó chép nguyên từ lần GET của B2, nơi giá trị hỏng đã dừng `thu`
  với mã 1, nên trong `viec` nó luôn là chuỗi hợp lệ và không bao giờ là `null`.
- Mọi nhánh có kết luận khác ở B2, B3 và B6 ghi `can_ghi=false` và `viec=` rỗng. B9 nêu đủ dòng nào ghi ở nhánh nào. Job `thu` hỏng thì job `ghi` không chạy.

### B7 Phép ghi và trần chống lặp

`ghi` chạy đúng thứ tự này; `goi_ghi` là chỗ duy nhất gửi phương thức khác GET, và chỉ nhận đúng hai cặp dựng từ N: `PATCH /repos/ducthangho/tra-luat/issues/N` với thân `{"state": "open"}`, và `POST …/issues/N/comments`.

1. Kiểm lại `VIEC` từ đầu bằng `doc_json`; sai một vế ⇒ mã 2, không lời gọi mạng nào. Đủ các vế: object đúng tập khoá; `schema` bằng `kiem_dong_wp_viec.v1`; `type(issue) is int` bằng `SO_ISSUE`; `ma` thuộc 19 mã cộng `bo_thu_hong`; `quyet_dinh` bằng
   đúng nhóm của `ma` (`DO` cho 4 mã, `KHONG_DO_DUOC` cho 16 mã còn lại, nên `DAT` luôn sai); `closed_at` qua `_ngay` của bộ thu, nên `null` bị bác; `thieu` là danh sách 0–20 chuỗi khác rỗng, mỗi chuỗi **bằng chính nó sau khi khử**; `type(thieu_con) is int`, ≥ 0, và chỉ > 0 khi `thieu` đủ 20;
   `lease_id` là `null` hay chuỗi khác rỗng bằng chính nó sau khi khử; `merge_commit` là `null` hay 40 hex thường; `m8_url` là `null` hay khớp trọn `https://github.com/ducthangho/tra-luat/issues/N#issuecomment-[1-9][0-9]*`; `nguoi_dong` là `null` hay khớp trọn
   `[A-Za-z0-9][A-Za-z0-9-]{0,38}(\[bot\])?`.
2. GET Issue như B2, đủ mọi vế: `state` lạ, hay `closed` mà `closed_at` hỏng ⇒ mã 1, không ghi, **không** phải `da_doi`. `state` là `open`, hay `closed_at` khác `viec.closed_at` ⇒ `da_doi`, không ghi: lần đóng mới có lượt chạy riêng.
3. **Đếm** từ `GET …/issues/N/events?per_page=100&page=k`, k từ 1 tới trang `[]` đầu tiên; quá 100 trang khác rỗng là hỏng. Mỗi trang theo **luật GET** của B2 và là mảng; mỗi phần tử là object có `id` nguyên ≥ 1 (không nhận bool), `event` là chuỗi khác rỗng,
   `created_at` qua `_ngay`, khoá `actor` có mặt và là `null` hay object có `login` là chuỗi khác rỗng. Sai một vế, hay thiếu trang ⇒ mã 1, không ghi. `actor: null` là phần tử hợp lệ, không tính cho bot. Cùng `id` ở hai trang chỉ tính một lần. Đếm các sự kiện `reopened` của
   `github-actions[bot]` có `created_at` muộn hơn 24 giờ trước lúc chạy. Đã có từ **3** trở lên ⇒ `cham_tran`, mã 1, không ghi **gì cả**, kể cả comment. Đếm sự kiện chứ không đếm comment của mình, vì comment xoá sửa được.
4. PATCH một lần, không thử lại, rồi GET đọc lại. `state` không phải `open` ⇒ mã 1, không comment. PATCH báo lỗi mà đọc lại thấy `open` thì đi tiếp.
5. POST comment một lần, không thử lại; đòi 201, thân phản hồi đọc bằng `doc_json` của bộ thu và là object, `id` nguyên ≥ 1 (không nhận bool). Thiếu một vế ⇒ mã 1, không GET tiếp. Rồi GET `/repos/ducthangho/tra-luat/issues/comments/<id>` và đòi: `id` bằng số vừa nhận, `issue_url` bằng đúng `https://api.github.com/repos/ducthangho/tra-luat/issues/N`, `user.login` là
   `github-actions[bot]`, `body` bằng thân đã gửi. Vế nào hỏng ⇒ mã 1, không đăng lại; lần mở lại vẫn được đếm.
6. Mã thoát khi không vướng bước nào ở trên là 0. Riêng `ma` là `bo_thu_hong` thì **mọi** nhánh của `ghi` thoát mã 1, kể cả `da_doi` ở bước 2 và khi đã ghi xong, vì chính B hỏng: ai đó mở lại Issue trước không được làm lượt ấy xanh.

Vì sao không lặp vô hạn: workflow không nghe `reopened`; việc mở lại bằng `GITHUB_TOKEN` không sinh lượt chạy mới; nên mỗi vòng cần một bên khác đóng lại, và bên ấy bị chặn ở 3 lần mỗi 24 giờ. Sau trần, Issue **ở trạng thái đóng
mà chưa đạt**, chỉ còn lượt chạy đỏ. Đó là cái giá đã chọn: chặn vòng lặp quan trọng hơn giữ Issue mở. Comment lần thứ ba nói trước điều ấy. `concurrency` theo số Issue giữ cho hai lượt của một Issue không đếm chồng.

### B8 Comment

- Khuôn cố định, không rào mã, không liên kết theo tên nhánh. Gồm: quyết định và mã; lần mở lại `k/3`; người đóng và giờ đóng; `lease_id`, `merge_commit`, URL M8 khi khác `null`; các dòng *mốc thiếu*, đứng sau một dòng trống, mỗi dòng thụt bốn dấu cách; câu *làm tiếp* theo
  mã; ba câu cố định: cách đo lại, hủy bằng *not planned* hay *duplicate*, dòng miễn; URL lượt chạy.
- **Hàm khử** áp cho mọi chuỗi không phải hằng của B: từng dòng `thieu`, `lease_id`, và mọi chữ lạ đi vào log hay tóm tắt (B9). `closed_at`, `ma`, `merge_commit`, `m8_url`, `nguoi_dong` không cần khử vì B7.1 khớp trọn dạng của chúng; `nguoi_dong` đặt trong mã nội dòng.
  Hàm theo danh sách **cho phép**, đúng thứ tự các bước dưới đây:

```python khu.py
CHO_PHEP = set(".,:;()=/+-_#%—… ")
def khu(s):
    s = unicodedata.normalize("NFC", s)
    s = "".join(" " if c.isspace() else c if c in CHO_PHEP or unicodedata.category(c)[0] in "LMN" else "?" for c in s)
    s = re.sub(r"/(blob|tree)(?=/)", r"/\1 ", s)
    s = re.sub(r"(?i)skip-checks", lambda m: m[0].replace("-", " "), s)
    return s[:300]
```

- Vì sao từng bước như vậy. Chữ, dấu kết hợp, số giữ nguyên; `@`, `[`, `]`, `<`, `>`, dấu nháy ngược thành `?`, nên năm dấu bỏ-qua-CI trong ngoặc vuông, `@tên` và rào mã đều vỡ. Trailer bỏ-qua-CI không có ngoặc, nên phải bẻ riêng: đổi dấu gạch nối trong **mọi** `skip-checks`, bất kể hoa thường, dấu hai chấm hay
  khoảng trắng phía sau, vì tên trailer không chứa dấu cách. `/blob/`, `/tree/` thành `/blob /`, `/tree /` (`ADR-0070` D5 mục 8 giữ lại nhánh nào có URL theo tên); dùng nhìn trước để `/blob/tree/` cũng vỡ hết trong một lượt. Cắt ở cuối, sau khi chèn. Khử hai lần bằng khử một lần.
- Hệ quả phải giữ, vì bộ thu tin tác giả `github-actions[bot]` (Q4.1): đưa comment này vào chính bộ thu thì ra 0 M8, 0 biên nhận, 0 khối hỏng, 0 `canh_bao`. Ngoài ra comment không có `@`, không dòng nào mở đầu bằng `/`, không
  chứa dấu bỏ-qua-CI nào trong sáu dạng mà PROTOCOL §10.2.1 liệt kê, dài không quá 8.000 ký tự.
- Câu *làm tiếp* lấy từ bảng `HUONG_DAN` trong mã, khoá là đúng 19 mã của bộ thu cộng `bo_thu_hong`. Bốn nhóm: `cong_do` (bổ sung từng mốc thiếu) · `khong_co_m8`, `khoi_hong` (đăng bản ghi mới đúng khuôn; nhắc ca PR tự đóng Issue bằng từ
  khoá) · lease và đặc tả (chạy tay bộ thu với `--lease`, dán kết quả, rồi lời miễn) · lỗi đo (đóng lại để đo lại; lặp lại thì mở Issue lỗi).

### B9 Token, log, đầu ra

- Token chỉ ở `GH_TOKEN`. Xác thực git đi qua `GIT_CONFIG_COUNT`, `GIT_CONFIG_KEY_0`, `GIT_CONFIG_VALUE_0` đặt trong env của tiến trình con, như `ops-don-rac-lich.yml`; bộ thu và cổng thừa hưởng env ấy nên `git ls-remote` của `so_ref` và D5 chạy được
  trên kho riêng. Token và dạng base64 của nó không vào URL, đối số, `.git/config`, `GITHUB_OUTPUT`, tóm tắt hay comment.
- **Che dạng base64.** GitHub tự che `GH_TOKEN` trong log, không tự che `base64("x-access-token:" + <token đã strip ở B2>)`. Sau khi qua kiểm env của B2 và **trước tiến trình con đầu tiên**, `thu` in đúng một dòng `::add-mask::<base64 ấy>` ra stdout rồi xả đệm, như
  `ops-thu-hoi-admission.yml` đã làm. Đó là chỗ duy nhất chuỗi ấy được in. `ghi` không gọi git nên không dựng và không in nó.
- Log của B: mỗi dòng mở đầu `kdwg: `, phần sau đã khử. Không chép thô stderr của bộ thu, vì runner hiểu dòng mở đầu `::` là lệnh. Chỉ hai dạng dòng mở đầu `::` được phép: dòng `::add-mask::` trên, và một dòng `::error::` là hằng của B kèm mã lý do. Ngoại lệ bất ngờ ⇒ chỉ tên
  lớp, mã 1.
- Tóm tắt: một dòng cho mỗi lượt, gồm số Issue, kết luận, mã lý do, chế độ khô hay thật; ở `khong_ap` mà có blob `hong` nhắc N thì thêm `bỏ qua <k> blob lease hỏng` (B3).
- `GITHUB_OUTPUT` chỉ do `thu` ghi, một lần, là việc **cuối cùng** sau khi ghi tóm tắt. `ghi` không ghi tệp này. Đúng những dòng sau, theo thứ tự:

  | nhánh của `thu` | dòng 1 | dòng 2 |
  |---|---|---|
  | cần mở lại và `AP_DUNG` đúng bằng `true` | `can_ghi=true` | `viec=<JSON>` |
  | mọi nhánh khác có kết luận, mã 0 hay mã 1: chạy khô, `DAT`, `huy`, `mien`, mọi hàng không đi tiếp của B3, `khong_can`, `khong_doc_duoc_issue` | `can_ghi=false` | `viec=`, rỗng sau dấu bằng |
  | env sai ở B2 (mã 2), ngoại lệ bất ngờ (mã 1) | không dòng nào | không dòng nào |

  Ở hàng cuối, `can_ghi` vắng nên khác `true`, và job `thu` đỏ, nên job `ghi` không chạy.

## 3. `write_set`

1. `.github/workflows/ops-kiem-dong-wp.yml` (mới; **executor bị chặn ghi, phiên điều phối áp tay**)
2. `ops/kiem_dong_wp_mo_lai.py` (mới)
3. `ops/kiem_dong_wp_mo_lai_test.py` (mới)
4. `.claude/dev/ci_dang_ky_test.py` (một mục `MOI`; **executor bị chặn ghi, phiên điều phối áp tay**)
5. `docs/adr/0060-dieu-kien-merge-va-moc-ready.md`
6. `docs/PROTOCOL_DA_PHIEN.md`
7. `ops/specs/kiem-dong-wp-gate-b-r3.md` (tệp này; chỉ lượt soạn đặc tả ghi, ở nhánh `ops/`; executor không sửa. `…-r1.md` và `…-r2.md` giữ nguyên byte, không thuộc `write_set`)

Tệp 2 tách khỏi YAML vì ba lý do: executor ghi được nó; đột biến chạy được trên mọi nền mà không cần bash; và phần áp tay chỉ còn khung ngắn. Tệp 4 là bắt buộc: `ci_dang_ky_test.py` đỏ khi có tệp test chưa đăng ký.

## 4. `ngoai_pham_vi`

- `ops/kiem_dong_wp_gate.py` và test của nó: B chỉ gọi và dùng lại hàm, không sửa; bộ thu giữ tính chỉ đọc. Vì vậy K1 đã miễn đi qua lời miễn của B5, không qua một luật mới trong bộ thu; và luật dò chữ số của Q3.3 giữ nguyên, dù nó thấy số trong băm (mục 1).
- `.claude/dev/packet_loop.py`, `ops/lease_publish.py`, `.claude/skills/**`. Dòng §20 của `ADR-0070` ("0 cổng lúc land") và câu §4 về ai đọc `lease_until` cũng đã cũ; không thuộc B.
- Ghim SHA cho action của các workflow khác; đưa `actionlint` vào mọi workflow của kho.
- Đo lại các Issue đã đóng trước khi B land; quét theo lịch để bắt sự kiện GitHub bỏ sót; tự đóng Issue khi `DAT`; ruleset cho `.github/workflows/**`.
- Tự mở một trong hai đường ghi thật của B1: đặt biến kho `KIEM_DONG_WP_AP_DUNG` cần quyền quản trị kho, còn gọi tay với `ap_dung: true` thì ai có quyền ghi kho cũng làm được. Cả hai chỉ dùng sau bước E2 ở mục 8.

## 5. `muc_tieu` (mục k chiếu vào tệp k của mục 3)

1. `.github/workflows/ops-kiem-dong-wp.yml`: đúng khung B1.
2. `ops/kiem_dong_wp_mo_lai.py`: hai lệnh con `thu`, `ghi` theo B2–B9; import `ops/kiem_dong_wp_gate.py` như mô-đun; lệnh `ghi` chạy được khi máy không có PyYAML.
3. `ops/kiem_dong_wp_mo_lai_test.py`: mười chín ca N1–N19 và 199 đột biến ở mục 6; kho git tạm có remote bare, máy chủ HTTP giả **giữ trạng thái** (Issue, sự kiện, comment, nhật ký), bộ thu giả ghi nhật ký. Không cờ ⇒ stdout bốn dòng như
   bộ test của bộ thu; `--chi-tiet` ⇒ mỗi ID một dòng; `--ca <tên ca> <tệp kết quả>` ⇒ một ca. Chỉ dùng Python, không bash, không ca riêng nền.
4. `.claude/dev/ci_dang_ky_test.py`: dòng `MOI` cho tệp 3, cùng mẫu `\A…\Z` với dòng của `ops/kiem_dong_wp_gate_test.py`.
5. `docs/adr/0060-dieu-kien-merge-va-moc-ready.md`: các chỗ sửa ở mục 5.1.
6. `docs/PROTOCOL_DA_PHIEN.md`: hai chỗ sửa ở mục 5.1.
7. `ops/specs/kiem-dong-wp-gate-b-r3.md`: hợp đồng đóng băng; `spec_hash` của lease là sha256 của tệp này.

### 5.1 Chữ của ADR và PROTOCOL

Chữ cũ và chữ mới của **từng** chỗ là bảng `SUA` trong `kiem_b.py` (mục 14): tám chỗ ở `ADR-0060`, hai chỗ ở PROTOCOL §20, mỗi chữ cũ có đúng một lần ở H. Tóm tắt:

- `ADR-0060`, mục *Cưỡng chế — M11*: (a) "1 cổng" thành "1 cổng dòng lệnh và 1 workflow", và "D1–D4 và D2b" thành "D1–D5 và D2b" vì cổng đã có `D5` từ `92e97dcb`; (b) sáu vị trí cổng thành tám, bảng thêm hai dòng cho tệp 1 và tệp 2, số của mỗi dòng đo lại
  trên cây ứng viên; (c) "Ngoài hai lệnh ấy" thành "Ngoài hai lệnh và workflow ấy".
- (d) Ngay sau bảng, thêm nguyên đoạn dưới đây, bỏ dấu `>` ở đầu dòng; ngắt dòng ở đâu cũng được:

  > **Workflow đóng WP** (packet `kiem-dong-wp-gate-b`, #1911): `.github/workflows/ops-kiem-dong-wp.yml` chạy khi một Issue của kho bị đóng, hoặc khi gọi tay. Nó dùng bộ thu `ops/kiem_dong_wp_gate.py` và
  > `ops/kiem_dong_wp_mo_lai.py`. Issue của packet áp ADR này mà không ra `DAT` thì workflow mở lại Issue và đăng một comment nêu mốc thiếu, tối đa 3 lần mỗi Issue trong 24 giờ; quá số ấy thì lượt chạy đỏ, không ghi gì, và
  > Issue vẫn đóng. Issue không có lease `executor` hay `operator`, và packet mà mọi lease đã hết hạn trước khi `ADR-0062` land, thì workflow không đụng tới. Packet bị hủy hay tách, chưa có bản ghi M8: chủ kho đóng Issue với lý do *not
  > planned* hoặc *duplicate*. Miễn: chủ kho đăng dòng `mien_buoc: #<Issue> mo_lai_wp — <lý do>` trên chính Issue. Workflow chỉ ghi ở hai đường: Issue bị đóng khi biến kho `KIEM_DONG_WP_AP_DUNG` bằng `1`, hoặc gọi tay
  > `workflow_dispatch` với `ap_dung: true`, kể cả khi biến chưa đặt; ngoài hai đường ấy nó chỉ đo và in kết quả. Nó không đóng Issue, không cấp quyền, và không thay lần chạy `kiem-dong-wp` trước khi đóng WP.

- `ADR-0060`, mục *Quyền miễn của chủ kho*: (e) "không cổng nào đọc;" thành "không cổng nào đọc, trừ `mo_lai_wp` mà workflow của M11 đọc;", và `mo_lai_wp` vào cuối danh sách tên gợi ý.
- PROTOCOL §20: ô cuối của dòng `ADR-0060` nêu D5, workflow và đủ hai đường ghi thật của nó; định nghĩa "`0 cổng`" thêm tệp 1 và tệp 2 vào danh sách tệp cổng.

## 6. `nghiem_thu`

**Cách làm mới của mục này** (mục sổ `xet_lai_cach_lam` ở mục 10). Trước khi viết một hàng, trả lời "công cụ này thật sự kiểm cái gì" bằng cách đọc mã của nó, rồi hàng chỉ khai đúng chừng ấy:

| công cụ | đo đúng cái gì | **không** đo cái gì |
|---|---|---|
| tệp 3, ca N1–N19 | chữ của tệp 1; hành vi của tệp 2 trước máy chủ giả và kho git tạm | GitHub thật có làm như máy chủ giả hay không (N25, N26 đo) |
| `actionlint -shellcheck=`, gọi trong N19 | luật YAML và biểu thức của GitHub trên tệp 1 | thân `run`; nó im lặng về shell nên phải gọi `shellcheck` riêng |
| `shellcheck`, gọi trong N19 | từng thân `run` của tệp 1 | YAML; các mã loại trừ như `SC_LOAI_TRU_NHU_ACTIONLINT` của `lease_publish_test.py` |
| `ops/lease_publish_test.py` | `t31`: mọi workflow cài PyYAML ghim cùng một bản, gồm tệp 1 | `t24` chỉ soi dòng có `git commit`, tệp 1 không có dòng nào; `t33` chỉ lint `ops-publish-lease.yml`; `t137` chỉ lint `ops-thu-hoi-admission.yml` |
| `ci_dang_ky_test.py` | mọi tệp test có đăng ký; với `--chay`, chạy tệp 3 và so stdout với mẫu `MOI` | `loi_actionlint` của nó chỉ lint `ci-dot-bien-du.yml` |
| `packet_loop.py adr-song` | tệp trong `docs/adr/` khớp 1–1 với dòng của §20, dòng `Trạng thái` đọc được | chữ trong các ô của §20 |
| `packet_loop.py doctrine-scan` | adapter chép doctrine; bảy đơn vị khoá của PROTOCOL đúng băm | §20 và mọi ADR |
| `tl.py doc-claims-check` | trích dẫn chết (đường dẫn, SHA, lệnh, ID test) trong tài liệu, gồm `docs/**` | nghĩa của câu |
| `kiem_b.py` | chữ của mục 5.1, tập tên của mục 6, khối đặc tả chỉ nêu một đường ghi thật, định danh đặc tả, khung B1 so với r1 và r2, tập ID của log Windows | mã của tệp 2 |

**Hàng N1–N19.** Công cụ là tệp 3; đầu vào là cây có tệp 1–4. Lệnh cả bộ: `python ops/kiem_dong_wp_mo_lai_test.py`; một ca: thêm `--ca <tên ca> <tệp kết quả>`. Đột biến đối chứng do chính lệnh cả bộ chạy: mỗi đột biến sửa một **bản sao tạm** rồi chạy riêng ca cùng hàng, và phải làm đúng ca ấy
đỏ bằng `TinHieuChotCa`; vế mà đột biến làm lọt ngoại lệ thì khai trước tên lớp. `Y_…` sửa tệp 1, chữ cũ và chữ mới của từng tên ở bảng `Y` trong `kiem_b.py`, tệp 3 chép nguyên bảng ấy; `M_…` sửa tệp 2; `T_…` sửa chính tệp 3. Vế "không ghi" luôn kiểm **nhật ký máy chủ** có 0
phương thức khác GET, không chỉ kiểm mã thoát; vế "mở lại" kiểm trạng thái Issue trên máy chủ giả. Ai đo: executor, rồi phiên điều phối trên cây thật, rồi job `gate-registry` của CI.

| # | ca và các vế | luật | đỏ khi (đột biến) |
|---|---|---|---|
| N1 | `rbmo_hinh_yaml`: tệp 1 bằng khung B1 chép làm hằng của test: tập khoá đóng, khoá trùng bị bác, so cả kiểu (`false` khác `"false"`), thứ tự bước; vế đỏ nêu đúng đường dẫn khoá lệch. Vế riêng, không dựa vào hằng: cả bốn `uses:` khớp trọn `actions/(checkout\|setup-python)@[0-9a-f]{40}`, mỗi job có đúng một `setup-python` và hai `python-version` bằng nhau | B1 | `Y_types_thanh_closed` · `Y_nghe_reopened` · `Y_bo_if_kho` · `Y_bo_chot_ref` · `Y_chot_ref_sau_checkout` · `Y_checkout_ten_nhanh` · `Y_bo_persist` · `Y_quyen_tep_ghi` · `Y_job_doc_co_quyen_ghi` · `Y_job_ghi_them_contents` · `Y_bo_concurrency` · `Y_huy_giua_chung` · `Y_nhom_chung_moi_issue` · `Y_bo_timeout` · `Y_ap_dung_mac_dinh_that` · `Y_bo_bien_kho` · `Y_ghi_bo_dieu_kien` · `Y_pyyaml_troi` · `Y_action_la` · `Y_pip_o_job_ghi` · `Y_checkout_tag_troi` · `Y_setup_tag_troi` · `Y_sha_ngan` · `Y_ghi_bo_setup_python` |
| N2 | `rbmo_day_yaml`: lấy `run` và `env` **từ chính tệp 1**, tính `env` bằng bảng biểu thức đóng (biểu thức lạ ⇒ đỏ), tách `run` bằng `shlex`, gọi `main()` với đúng argv và env ấy: sự kiện `issues` có biến kho ⇒ `can_ghi=true`; không biến ⇒ `false`; gọi tay với `ap_dung` sai, đúng ⇒ `false`, `true`; `viec` đi sang job `ghi` ⇒ Issue mở lại. **Biểu thức:** chữ thô của tệp 1 có đúng 11 lần `${{`; tập {đường dẫn khoá: biểu thức} của cả tệp, gồm `env`, `if` trần, `concurrency`, `with`, `outputs`, bằng bảng đóng của test; không `run` nào chứa `${{`. Env mà tệp 2 đọc bằng tập khai ở YAML cộng danh sách biến mặc định của runner | B1, B6 | `Y_noi_suy_trong_run` · `Y_doi_ten_env` · `Y_bieu_thuc_tieu_de_env` · `Y_bieu_thuc_than_if` · `Y_bieu_thuc_nhan_concurrency` · `Y_bieu_thuc_nguoi_with` · `Y_bieu_thuc_rong_chu_thich` · `M_doc_env_la` |
| N3 | `rbmo_doi_so`: `SO_ISSUE` là `123; echo pwn`, `0`, `01`, `+1`, ` 12`, `１２`, rỗng, mười chữ số; kho là `ducthangho/khac`, rỗng; `GITHUB_ACTIONS` vắng; `GH_TOKEN` rỗng, chỉ có dấu cách, chỉ có `\n`, hay có `\r` hoặc `\n` ở giữa ⇒ mã 2, 0 lời gọi mạng, 0 tiến trình con, stdout không có `::add-mask::`, `GITHUB_OUTPUT` 0 byte. Token có dấu cách và `\n` ở hai đầu ⇒ đi tiếp, máy chủ giả nhận đúng `Bearer <token đã strip>`. Cả `thu` lẫn `ghi` | B2, B9 | `M_so_ep_int` · `M_so_khop_dau` · `M_bo_kiem_kho` · `M_bo_kiem_actions` · `M_nhan_token_rong` · `M_token_bo_strip` · `M_token_nhan_xuong_dong` |
| N4 | `rbmo_doc_issue`: PR; `html_url` của kho khác; `number` khác, là `true` (N = 1); 301 trỏ Issue kho khác; 404; 410; 500 ba lần; thiếu đầu GitHub; thân có khoá trùng ⇒ mã 1, không ghi; `state` vắng, `null`, hay `CLOSED`; `state` là `closed` mà `closed_at` vắng, `null`, mang `+07:00`, hay là `2026-13-01T00:00:00Z` ⇒ `khong_doc_duoc_issue`, mã 1, 0 lần `fetch`, 0 lần gọi bộ thu; 500 rồi 200 ⇒ đi tiếp; Issue đang mở, `closed_at` là `null` ⇒ mã 0, không quét | B2 | `M_nhan_pr` · `M_bo_kiem_url` · `M_bo_kiem_so` · `M_theo_chuyen_huong` · `M_bo_thu_lai_get` · `M_bo_dau_github` · `M_bo_kiem_dang_mo` · `M_json_long` · `M_thu_bo_kiem_closed_at` · `M_state_la_la_dang_mo` |
| N5 | `rbmo_la_packet`: không lease (Issue Mission, sổ, bản tin); chỉ có lease của Issue `10N`; chỉ có lease `reviewer` ⇒ `khong_phai_packet`; lease chỉ ở tag `luu-tru` ⇒ packet; `operator` ⇒ packet; chỉ có blob hỏng nhắc N ⇒ `nghi_packet`, mã 1; chỉ có lease `role: excutor`, hay `role: null` ⇒ `nghi_packet`, mã 1; lease `executor` cũ kèm một lease `role: excutor` ⇒ `nghi_packet`, mã 1; lease `executor` cũ kèm một blob hỏng mới nhắc N ⇒ `khong_ap`, mã 0, **không** `nghi_packet`, tóm tắt có `bỏ qua 1 blob lease hỏng`; nhánh đã xoá trên máy chủ mà chưa prune mang lease ⇒ `khong_phai_packet`; fetch lỗi ba lần, và fetch treo (tiêm hạn 2 s) ⇒ `khong_quet_duoc`, mã 1. Mọi vế không phải packet áp: 0 lần gọi bộ thu | B0.1, B0.5, B3 | `M_moi_issue_la_packet` · `M_nhan_vai_reviewer` · `M_bo_vai_operator` · `M_bo_tag_luu_tru` · `M_blob_hong_la_packet` · `M_blob_hong_im_lang` · `M_vai_la_im_lang` · `M_vai_la_kem_cu_im_lang` · `M_hang_6_xet_hong` · `M_hong_bo_qua_im_lang` · `M_bo_fetch_truoc_quet` · `M_bo_han_fetch` · `M_quet_loi_la_khong_packet` |
| N6 | `rbmo_ap`: cấp sau mốc; cấp trước mốc, hạn sau mốc (hình #1166); vắng `leased_at_utc`, hạn sau mốc (hình #1309); giờ đúng bằng mốc ⇒ áp; mọi giờ trước mốc (hình #227), và mốc trừ một giây ⇒ `khong_ap`; hai lease, một trước một sau ⇒ áp; giờ muộn nhất sau mốc viết `.123456Z`, rồi `.123456+00:00`, các giờ khác trước mốc ⇒ áp; giờ cũ kèm một mục `+07:00`, `null`, hay `2026-13-01T00:00:00Z` ⇒ `khong_ro_moc`, mã 1; không mục giờ nào ⇒ `khong_ro_moc`, mã 1. `MOC_ADR0062` bằng giá trị `ADR0062_TIME` đọc từ chữ của `.claude/dev/packet_loop.py` | B3 | `M_bo_moc` · `M_chi_leased_at` · `M_moc_ngat` · `M_moc_lay_som_nhat` · `M_khong_gio_la_cu` · `M_doi_moc` · `M_gio_bo_phan_le` · `M_gio_nhan_mui_khac` · `M_gio_hong_im_lang` |
| N7 | `rbmo_bo_thu`, bộ thu giả: từng hàng của bảng B4; mã 0 với JSON `DO`; mã 12 với JSON `DAT`; JSON của Issue khác; thiếu khoá; hai dòng; mã lý do lạ; `quyet_dinh` `DO` mang mã của nhóm kia; `thieu` là chuỗi, hay chứa số; `lease_id` là số; mã 1, mã 2 ⇒ `bo_thu_hong`; mã 2 ⇒ đúng một lượt đo; `ref_lech` rồi `DAT` ⇒ `DAT`, và có `fetch` giữa hai lượt; `ref_lech` mãi ⇒ đúng 3 lượt; `cong_do` ⇒ một lượt; `--lay` ra 10 ba lần ⇒ `readback_hong`; `fetch` hỏng ở cả ba lượt đo ⇒ `git_loi`, 0 lần gọi bộ thu; đồng hồ tiêm quá giây 480 ⇒ không có lượt mới; bộ thu treo (tiêm hạn 2 s) ⇒ `bo_thu_hong`; argv đúng từng chữ, không `--lease`, `<dir>` khác nhau giữa các lượt | B4 | `M_tin_ma_0` · `M_bo_so_ma_voi_json` · `M_bo_kiem_issue_json` · `M_bo_kiem_khoa_json` · `M_nhan_hai_dong` · `M_nhan_ma_la` · `M_bo_nhom_ma_json` · `M_bo_kieu_thieu` · `M_bo_kieu_truong_phu` · `M_ma_2_la_dat` · `M_ma_2_do_lai` · `M_ma_10_la_dat` · `M_khong_do_lai` · `M_do_lai_mai` · `M_do_lai_ca_do` · `M_bo_fetch_giua_luot` · `M_fetch_hong_di_tiep` · `M_bo_moc_480` · `M_lay_hong_im_lang` · `M_bo_han_bo_thu` |
| N8 | `rbmo_quyet`: `DAT` ⇒ `can_ghi=false`, 0 comment; từng mã trong 19 mã, và `bo_thu_hong`, ⇒ `can_ghi=true`; `AP_DUNG` là `false`, rỗng, `True`, `1`, vắng ⇒ `can_ghi=false`, tóm tắt có `CHẠY KHÔ: sẽ mở lại` kèm mã. `GITHUB_OUTPUT` so **từng byte** với bảng ở B9: ghi thật ⇒ `can_ghi=true` rồi `viec=<JSON>`; chạy khô, `DAT`, `huy`, `mien`, `khong_ap`, `khong_phai_packet`, `nghi_packet`, `khong_ro_moc`, `khong_quet_duoc`, `khong_can`, `khong_doc_duoc_issue` ⇒ `can_ghi=false` rồi `viec=` rỗng | B0.2, B6, B9 | `M_dat_van_ghi` · `M_do_bo_qua` · `M_khong_do_duoc_bo_qua` · `M_bo_thu_hong_bo_qua` · `M_ap_dung_long` · `M_kho_im_lang` · `M_bo_dong_viec_rong` · `M_viec_lot_khi_khong_ghi` |
| N9 | `rbmo_huy`: `not_planned`, `duplicate` do `ducthangho`, không M8 ⇒ `huy`; do người khác; do `github-actions[bot]`; `closed_by` là `null`; `completed`; `state_reason` là `null`; có M8 hợp lệ; có M8 hỏng; M8 trong rào `text`; M8 ghi tên packet khác; readback không đọc được ⇒ cần mở lại; lượt đo 1 lấy được readback có đủ điều kiện hủy rồi `ref_lech`, lượt 2 và 3 hỏng ở `--lay` ⇒ cần mở lại; M8 do tác giả lạ ⇒ vẫn `huy` | B4, B5 | `M_huy_moi_nguoi` · `M_huy_null_la_chu_kho` · `M_huy_moi_ly_do` · `M_huy_bo_duplicate` · `M_huy_bo_kiem_m8` · `M_huy_bo_qua_m8_hong` · `M_huy_loc_nhan_rao` · `M_huy_loc_packet` · `M_huy_khi_mu` · `M_dir_luot_truoc` |
| N10 | `rbmo_mien`: dòng đúng, cả với CRLF, và lý do chứa `<x>` lẫn chữ khác ⇒ `mien`; số khác, số dài hơn, trong rào, trong trích dẫn, trong comment HTML, sau một comment HTML trên cùng dòng, dấu `-`, thiếu lý do, bước khác, lý do đúng bằng `<lý do>`, neo SHA, comment của người khác, của bot ⇒ cần mở lại; `dieu_kien_merge_sai` kèm dòng đúng ⇒ `mien` | B5 | `M_mien_moi_tac_gia` · `M_mien_bo_kiem_so` · `M_mien_trong_rao` · `M_mien_chu_truoc` · `M_mien_gach_ngan` · `M_mien_ly_do_rong` · `M_mien_buoc_bat_ky` · `M_mien_nhan_giu_cho` · `M_bo_mien` |
| N11 | `rbmo_ghi`: sau `ghi`: Issue N mở, nhật ký ghi **đúng** một PATCH thân `{"state": "open"}` rồi một POST, cả hai trên N, Issue khác nguyên vẹn; Issue đã mở, hay `closed_at` khác ⇒ 0 ghi, mã 0; như thế mà `ma` là `bo_thu_hong` ⇒ 0 ghi, **mã 1**; Issue `closed` mà `closed_at` là `null`, hay `state` lạ ⇒ 0 ghi, **mã 1**, không phải `da_doi`; PATCH 403 ⇒ mã 1, 0 comment; PATCH 200 mà đọc lại vẫn đóng ⇒ mã 1, 0 comment; PATCH 502 mà đã mở ⇒ vẫn comment; POST 500 ⇒ đúng một POST, mã 1; POST 201 mà thân là mảng, có khoá `id` lặp, hay `id` là `true`, `0`, `"5"` ⇒ mã 1, vẫn một POST, 0 lời gọi nào sau POST; POST 201 mà đọc lại comment ra 404, `issue_url` của Issue khác, hay `body` bị cắt ⇒ mã 1, vẫn một POST; `bo_thu_hong` ⇒ ghi đủ, mã 1; gọi thẳng `goi_ghi` với N+1, với PATCH `labels`, với DELETE ⇒ ném, 0 lời gọi | B0.3, B7 | `M_bo_patch` · `M_bo_post` · `M_comment_truoc` · `M_patch_them_truong` · `M_bo_so_closed_at` · `M_bo_doc_lai` · `M_loi_patch_la_xong` · `M_thu_lai_post` · `M_bo_doc_lai_comment` · `M_bo_kiem_issue_url` · `M_bo_kiem_than` · `M_noi_duong_ghi` · `M_noi_phuong_thuc` · `M_bo_thu_hong_xanh` · `M_da_doi_che_bo_thu_hong` · `M_closed_at_hong_la_da_doi` · `M_than_post_json_long` · `M_id_comment_nhan_bool` |
| N12 | `rbmo_tran`: 0, 2 lần trong 24 giờ ⇒ ghi, comment có `1/3`, `3/3`; 3 lần ⇒ 0 ghi, mã 1; 3 lần mà một lần cách 25 giờ ⇒ ghi; lần mở lại của người không tính; lần thứ ba nằm ở trang 2 ⇒ vẫn chặn; 2 lần mà một `id` có ở cả hai trang ⇒ ghi; có sự kiện `actor: null` ⇒ đọc được, không tính; xoá mọi comment của bot ⇒ vẫn đếm đủ. Đọc sự kiện ra 301, thiếu đầu GitHub, thân có khoá trùng, phần tử thiếu `created_at`, phần tử có `id` là `true`, trang 2 hỏng ⇒ 0 ghi, mã 1. **Mô phỏng vòng lặp:** một bên đóng lại ngay sau mỗi lần mở, 10 vòng `thu` + `ghi` ⇒ tổng cộng 3 PATCH và 3 POST | B7.3 | `M_bo_tran` · `M_tran_lech_mot` · `M_dem_ca_nguoi` · `M_bo_cua_so_24h` · `M_chi_trang_dau` · `M_dem_hong_la_0` · `M_dem_comment` · `M_cham_tran_van_comment` · `M_dem_trung_id` · `M_actor_null_la_hong` · `M_su_kien_theo_301` · `M_su_kien_bo_dau_github` · `M_su_kien_json_long` · `M_su_kien_bo_kiem_phan_tu` · `M_su_kien_id_nhan_bool` |
| N13 | `rbmo_viec`: `VIEC` rỗng, không phải JSON, thừa khoá, thiếu khoá, `schema` khác, `issue` khác `SO_ISSUE`, mã lạ, `quyet_dinh` là `DAT`, `DO` kèm mã `khong_co_m8`, `closed_at` là `null` hay không phải UTC, dòng `thieu` có `@` hay xuống dòng, 21 dòng, `thieu_con` là `-1`, `true`, hay `5` khi `thieu` có 3 dòng, `lease_id` có `@`, `merge_commit` 39 hex, `m8_url` của Issue khác, `nguoi_dong` có dấu cách ⇒ mã 2, 0 lời gọi mạng | B7.1 | `M_tin_viec` · `M_bo_schema_viec` · `M_bo_so_issue_viec` · `M_bo_kiem_ma_viec` · `M_bo_cap_quyet_ma` · `M_bo_kiem_closed_at` · `M_bo_kiem_thieu_viec` · `M_bo_tran_thieu_viec` · `M_bo_kiem_thieu_con` · `M_bo_kiem_lease_id` · `M_bo_kiem_truong_phu` |
| N14 | `rbmo_than`: dòng `THIẾU` **và** `lease_id` mang `@codex review`, `/land apply …`, rào `yaml` có ba khoá M8, rào `json` có `don_rac.v1`, `mien_cong:`, `mien_buoc:`, comment HTML, U+2028, U+202E, `＠`, dấu nháy ngược, `/blob/<nhánh>/`, `/tree/<nhánh>/`, `/blob/tree/x/`, năm dấu bỏ-qua-CI trong ngoặc vuông, và trailer ở bốn dạng `skip-checks: true`, `skip-checks:true`, `Skip-Checks : TRUE`, `SKIP-CHECKS:\ttrue`. Vế dương: mọi dòng thiếu có mặt ở dạng đã khử, đúng thứ tự, đúng số dòng còn lại; `lease_id` lành và tiếng Việt có dấu giữ nguyên; `ma`, `closed_at` có mặt đúng chữ. Vế âm: đúng các hệ quả ở B8, đo bằng **hàm thật** `thu_m8`, `thu_don_rac`, `thu_mien` của bộ thu và luật miễn của B5. `khu(khu(x)) == khu(x)` trên mọi đầu vào ấy và trên chuỗi dài hơn 300 có `/blob/` nằm vắt chỗ cắt | B8 | `M_bo_khu` · `M_khu_danh_sach_cam` · `M_bo_nfc` · `M_bo_tach_blob` · `M_tach_blob_khong_luy_dang` · `M_bo_be_skip_checks` · `M_be_skip_checks_phan_biet_hoa` · `M_bo_khu_lease_id` · `M_than_trong_rao` · `M_bo_thut_dong` · `M_mat_dong_thieu` · `M_bo_so_con_lai` · `M_bo_tran_dai` · `M_bo_cau_mien` · `M_bo_chu_duplicate` · `M_tin_m8_url` |
| N15 | `rbmo_bi_mat`: token vắng trong stdout, stderr, `GITHUB_OUTPUT`, tóm tắt, comment, argv của mọi tiến trình con, `.git/config`; base64 của nó cũng vậy, **trừ** đúng một dòng `::add-mask::<base64>` ở stdout của `thu`, đứng trước tiến trình con đầu tiên trong nhật ký chung; `ghi` in 0 dòng ấy; tiến trình git và bộ thu nhận đủ ba biến `GIT_CONFIG_*`; stderr của bộ thu có `::error::x`, `::add-mask::x` ⇒ không dòng log nào mở đầu `::` ngoài hai dạng của B9; `GITHUB_OUTPUT` đúng hai dòng khi `thieu` chứa xuống dòng; ngoại lệ tiêm có token trong thông điệp, gồm lần tiêm đúng lúc ghi tóm tắt ⇒ chỉ in tên lớp, mã 1, `GITHUB_OUTPUT` 0 byte | B9 | `M_in_token` · `M_token_vao_url` · `M_bo_xac_thuc_git` · `M_bo_add_mask` · `M_add_mask_muon` · `M_chep_stderr_tho` · `M_output_khong_json` · `M_in_thong_diep_ngoai_le` · `M_ghi_output_som` |
| N16 | `rbmo_tap_ma`: tập khoá `HUONG_DAN` bằng tập mã quét được từ mã nguồn `ops/kiem_dong_wp_gate.py` cộng `bo_thu_hong`; phép quét ra đúng 19 mã, và nhóm `DO` hay `KHONG_DO_DUOC` của từng mã trong tệp 2 bằng lớp ngoại lệ mà mã nguồn dùng; `ghi` chạy được khi `import yaml` ném lỗi | B7.1, B8, mục 5 | `M_thieu_huong_dan` · `M_thua_huong_dan` · `M_sai_nhom_ma` · `M_ghi_can_yaml` |
| N17 | `rbmo_dau_cuoi`: **bộ thu thật** (bọc mỏng chỉ để đổi gốc API) trên kho git tạm: packet có lease, không M8 ⇒ `khong_co_m8` ⇒ Issue mở lại, comment có mã ấy; chạy lại sau khi bot đã comment ⇒ vẫn `khong_co_m8`; thêm lời miễn rồi đóng ⇒ Issue đóng yên | B3–B8 | `M_sai_root_bo_thu` · `M_dir_readback_cu` |
| N18 | `rbmo_dang_ky`: mẫu của tệp 3 trong `MOI` nhận chuỗi xanh, bác chuỗi có `FAIL` xen trước, `18/19`, `0/0`, `TONG: DO`, rác nối sau, rỗng. Cả bộ: rc 0, stderr rỗng, bốn dòng, `CA: 19/19 dat`, `DOT BIEN: 199/199 bi giet dung ly do`, tập tên bằng đúng tập mà `TRICH kiem_b.py ten` in ra; tự kiểm phân hạng có `ImportError`, `AttributeError` bọc lại, tín hiệu của ca khác ⇒ `HONG` | mục 5 | `MOI_mot_dong` (sửa mẫu ở tệp 4) · ngoài bảng: ca đỏ, đột biến sống, thiếu hay thừa một tên ⇒ `TONG: DO` |
| N19 | `rbmo_lint`, hàm `loi_lint(tệp, tim, chay)` của tệp 3, cùng cách tách hai phép đo với `t137`. (i) `actionlint -shellcheck= <tệp 1>` rc 0, 0 dòng. (ii) `shellcheck -s bash -e <mã loại trừ của t137> <tệp tạm LF>` cho **từng** thân `run`: rc 0, và số thân đã đo bằng số `run` của tệp 1 (bốn). (iii) Canary mỗi lần chạy: cùng hai lệnh trên bản tệp 1 có `types: [dong]` và trên thân `echo $KDWG_CANARY` phải ra rc 1, cái sau nêu `SC2086`; không ra ⇒ đỏ. (iv) `tim` trả `None` cho một trong hai công cụ ⇒ đỏ với chữ `KHONG DO DUOC`, không bỏ qua. (v) `chay` giả luôn trả rc 0 ⇒ đỏ vì canary không bắt | B1 | `Y_lint_on_sai` · `Y_lint_bieu_thuc_hong` · `Y_lint_run_khong_nhay` · `T_lint_vang_la_dat` · `T_lint_bo_canary` |

**Hàng N20–N27.** Mỗi hàng tự nêu công cụ, đầu vào, lệnh, đột biến và người đo.

| # | phải đạt | lệnh, đầu vào, ai đo | đột biến đối chứng |
|---|---|---|---|
| N20 | Chữ của mục 5.1 có trên cây ứng viên, chữ cũ đã hết. Đo sau khi gộp khoảng trắng trong **từng** đoạn. Vế dương: mười chỗ của `SUA`, đoạn (d) đúng một lần đủ chữ, bảng M11 đúng tám dòng, số của từng dòng bằng số dòng khớp `ADR-0060\|dieu_kien_merge` của chính tệp ấy. Vế `g`, độc lập với chữ của `SUA`: ở mỗi tài liệu có ít nhất một chỗ nhắc `KIEM_DONG_WP_AP_DUNG`, và đoạn (ở PROTOCOL là dòng) nào nhắc nó cũng nêu `workflow_dispatch` với `ap_dung: true`. Vế âm: chữ cũ, cả dạng chữ lẫn dạng số ("sáu" hay "6" vị trí, "hai" hay "2" lệnh, "1" hay "một" cổng) | `TRICH kiem_b.py tai-lieu <gốc cây ứng viên> --dot-bien`: rc 0, dòng cuối `TAI LIEU: DAT`. Phiên điều phối, trước review mã | trong cùng lệnh, sửa bản trong bộ nhớ: đổi `3 lần` thành `5 lần`, bỏ dòng bảng, lệch một số, trả lại từng chữ cũ, bỏ đường gọi tay khỏi đoạn (d) hay khỏi ô §20, xoá trắng ADR ⇒ đúng vế đỏ; ngắt dòng lại ⇒ vẫn xanh. Mỗi vế có ít nhất một đột biến |
| N21 | Tệp 1 và tệp 2, đọc cả chú thích lẫn chuỗi, chỉ nêu mã ADR trong tập {`ADR-0060`, `ADR-0062`}, nên thêm hai vị trí cổng không làm sai dòng "0 cổng" nào của §20. Mẫu dò: `(?i)\bADR[-_ ]?([0-9]{4})\b`. Chỉ đo **mã** ADR; không đo khái niệm được nhắc bằng lời | cùng lệnh với N20, vế `n21` | trong cùng lệnh: thêm chú thích `# adr 0070` vào tệp 2, thêm `ADR_0055` vào tệp 1 |
| N22 | Windows M3 `required` theo mục 6.2 | `TRICH kiem_b.py windows <log T1 nền> <log T1 ứng viên> <log T2 ứng viên>`: rc 0. Phiên điều phối, trên ASUS | `TRICH kiem_b.py windows --tu-kiem`: thiếu một ID, có dòng `BỎ QUA`, một ID đỏ mới, log cụt ⇒ đỏ; ID đỏ có sẵn ở nền ⇒ xanh |
| N23 | `full_mutant_audit` (`ADR-0060` M9): một run `ci-dot-bien-du.yml` `success` đúng head, mọi job của đúng `run_id`, `run_attempt` `success` | `python .claude/dev/packet_loop.py kiem-merge …` với `--dot-bien-du-runs`, `--dot-bien-du-jobs` là readback REST: không dòng thiếu nào mang `K7`. Phiên điều phối, sau push | cùng lệnh, bản sao của tệp jobs có một job đổi `conclusion` thành `failure`: phải thêm dòng thiếu `K7` |
| N24 | sha256 của tệp 7 tại `spec_ref` bằng `spec_hash` của lease; `_spec_merge` nhận nó với `kiem-dong-wp-gate-b`, revision 3; mục 3 và mục 5 cùng bảy đường dẫn, cùng thứ tự; khung B1 bằng khung của r2 từng byte, và khung r2 khác khung r1 đúng ba dòng `uses:` thay cùng một bước thêm | `TRICH kiem_b.py spec <gốc kho> <OID commit đặc tả>`: rc 0, in sha256. Người soạn lúc commit; phiên điều phối lúc cấp lease, thêm hai phép so bằng mắt mà lệnh **không** làm: khối `nang_tran` trong lease bằng khối ở mục 7, và diff của ứng viên không có tệp 7 | trong cùng lệnh: sửa một byte của băm, đổi revision thành 4, đổi `packet_id` ⇒ `_spec_merge` ném; bỏ một dòng khỏi khung ⇒ phép so khung đỏ |
| N25, N26 | Đo sau land theo mục 6.1. Trạng thái tới lúc ấy: `chưa đo được` | lệnh ở mục 6.1. Phiên điều phối | cặp hàng dương và âm ngay trong bảng 6.1 |
| N27 | Bốn cổng sẵn có của kho vẫn xanh trên cây ứng viên: (i) bản ghim PyYAML của tệp 1 bằng mọi workflow khác; (ii) §20 khớp `docs/adr/`; (iii) đơn vị khoá của PROTOCOL không đổi; (iv) không trích dẫn chết trong `docs/**` | (i) `python ops/lease_publish_test.py --chi-ca=t31_` ⇒ `1/1 đạt`; (ii) `python .claude/dev/packet_loop.py adr-song --root .`; (iii) `… doctrine-scan --root .`; (iv) `python scripts/tl.py doc-claims-check --strict --json` ⇒ `"ok": true`. Đều rc 0. Phiên điều phối, rồi CI | (i) tệp 1 ghim `PyYAML==6.0.2`; (ii) xoá dòng `ADR-0060` của §20; (iii) sửa một chữ trong §8.3 của PROTOCOL; (iv) viết sai một ký tự của đường dẫn `ops/kiem_dong_wp_mo_lai.py` trong `ADR-0060`. Mỗi cái làm đúng lệnh cùng số đỏ |

**Đã chạy thử lúc soạn** (06:42Z–06:52Z 25-12-2026, trên cây của HEAD soạn, tức H0 cộng đặc tả r1, r2. `ADR-0060`, PROTOCOL, `packet_loop.py`, `lease_publish_test.py` và 15 workflow ở đó cùng blob với H; `scripts/tl.py`, `SKILL.md`, `CHANGELOG.md` thì khác, nên `doc-claims-check` phải chạy lại trên cây ứng viên):

- `do_nen_b.py`: kết quả ở mục 1. `kiem_b.py ten`, `khung`, `khu`, `windows --tu-kiem`: rc 0.
- N20, N21: `TRICH kiem_b.py tai-lieu . --thu-nen`. Cây nền ra 17 vế đỏ, đúng là "chưa làm". Áp `SUA` trong bộ nhớ, lấy khung B1 làm tệp 1: 18 vế xanh, 20 đột biến đều đúng màu.
- N27 (ii)–(iv) chạy lại vì đoạn (d) và ô §20 đổi chữ, cũng áp `SUA` trong bộ nhớ: cả ba rc 0; ba đột biến ra rc 9, 9, 2, mỗi cái nêu đúng lỗi. Vậy chữ của mục 5.1 không tự làm đỏ cổng nào. N27 (i) phụ thuộc khung B1, khung không đổi từ r2, nên dùng
  số của r2: rc 0, đột biến rc 1.
- **Chưa chạy:** N1–N19 vì chưa có tệp 1–3, kể cả mười ba đột biến mới của r3; hai công cụ của N19 thì reviewer lượt 2 đã chạy tay (mục 1); N22 trên log thật; N23, N25, N26. N24 chạy ngay sau commit đặc tả, kết quả ở handoff.

### 6.1 Đo sau land

GitHub chỉ chạy sự kiện `issues` và chỉ cho gọi tay khi tệp workflow đã ở nhánh mặc định, nên hai bước này **chưa đo được** trước land. Chúng là lý do của công tắc ở B1: tệp land mà biến kho chưa đặt thì mọi Issue đóng trong lúc ấy chỉ được đo khô.
Đường ghi thật còn lại, gọi tay với `ap_dung: true`, không cần biến ấy, nên không ai gọi như vậy trước khi N25 đạt.

**N25, chạy khô, biến chưa đặt.** Gọi tay: `gh api -X POST repos/ducthangho/tra-luat/actions/workflows/ops-kiem-dong-wp.yml/dispatches -f ref=master -f 'inputs[issue]=<N>'`, để `ap_dung` mặc định. Trước và sau mỗi lượt đọc
`gh api repos/ducthangho/tra-luat/issues/<N>` và so `state`, `comments`, `updated_at`: không trường nào đổi. Kết luận đọc từ tóm tắt và log của lượt chạy.

| Issue | mong đợi | dữ kiện quyết định |
|---|---|---|
| #1852 | `DAT` | hàng #1852 ở mục 6.1 của đặc tả A2; bộ thu chạy tay cùng lúc phải ra cùng quyết định |
| một packet áp đã đóng mà bộ thu chạy tay ra `DO` | `CHẠY KHÔ: sẽ mở lại` kèm đúng mã ấy, không job `ghi` | phiên điều phối chọn và ghi số |
| một packet cũ đã đóng, lease hết hạn trước mốc | `khong_ap` | phiên điều phối chọn từ 191 Issue của mục 1 và ghi số |
| một Issue đã đóng, không lease, không nằm trong 33 số của mục 1 | `khong_phai_packet` | như trên |
| số của một PR | `khong_doc_duoc_issue`, lượt chạy đỏ | — |
| #1852, gọi với `ref` là một nhánh khác `master` | đỏ ở bước đầu, không checkout | — |

Ghi thêm thời gian từng job và phút tính tiền; đọc log để thấy base64 của token hiện là `***` ở dòng `::add-mask::`. Đóng một Issue không phải packet ⇒ có đúng một lượt `issues`, xanh, không job `ghi`.

**N26, sau khi chủ kho đặt biến.** Đọc lại giá trị biến từ log của một lượt chạy. Rồi dùng chính #1911: đóng nó **trước khi** đăng M8 ⇒ trong 10 phút Issue mở lại, có một comment `khong_co_m8`, sự kiện `reopened` mang login đúng
`github-actions[bot]` (`gh api repos/ducthangho/tra-luat/issues/1911/events`), và lần mở lại ấy không sinh lượt chạy nào. Sau đó đăng M8, dọn hai đợt, đóng #1911 ⇒ `DAT`, Issue đóng yên, không comment mới. Login khác thì trần B7 đếm sai: xoá biến ngay, không gọi tay với `ap_dung: true`, và mở revision mới.

### 6.2 Cặp lượt Windows của N22

Kịch bản ở ngoài cây, một lần gọi, `git worktree add --detach` cho nền `continuation_base` rồi ứng viên H; ở mỗi cây chạy T1 `python .claude/dev/ci_dang_ky_test.py` với `CI_DANG_KY_SU_KIEN`, `CI_DANG_KY_GOC` đã gỡ khỏi env; ở cây ứng viên chạy thêm T2
`python ops/kiem_dong_wp_mo_lai_test.py --chi-tiet` (`py -3` nếu không có `python`, cùng tên cho cả hai lượt). Trước lượt, `actionlint -version` ra 1.7.7 và `shellcheck --version` chạy được trên chính máy ấy; thiếu thì cài theo `ops/cong_cu.yaml` rồi mới chạy, vì N19 đỏ khi vắng công cụ.

ID của T1 là tên trong dòng `ĐỘT BIẾN <tên>: ĐỎ đúng|LỌT`; ID của T2 là tên trong dòng `CA`, `DOT BIEN`. **Xanh** khi `kiem_b.py windows` ra rc 0, tức đủ: (a) hai log T1 có ID, có dòng `TỔNG:`, 0 dòng `BỎ QUA`; T2 có **đúng** 19 ca và 199 đột biến của mục 6, không thiếu, không thừa;
(b) tập đỏ của T1 ứng viên nằm trong tập đỏ của T1 nền, và T2 không có ID đỏ nào, vì T2 không có ở nền (`tep_khong_co_o_nen`). (c) Ca đỏ thuộc write set ⇒ E2; lệnh chỉ in tên, người đọc xếp ca vào tệp.

## 7. `nang_tran`

```yaml
nang_tran:
  ai_nang: ducthangho   # CHƯA DUYỆT. Chỉ có hiệu lực khi chủ kho duyệt băm r3 này kèm đúng khối này
  can_cu: >-
    Dự toán numstat ở mục 1: tệp 1–6 cần 1.215–1.449 dòng thêm; packet cùng dạng là 939 và 989 dòng, phần hơn là các ca vá bốn lớp của review lượt 1 và hai lớp P3 của lượt 2.
    Bảy tệp vì hai tài liệu, một dòng đăng ký test và đặc tả nằm cạnh ba tệp mã. Tệp 7 dài hơn r1 vì nhúng hai kịch bản đo.
    Tách workflow khỏi mã quyết định thì nửa đầu land một workflow không làm gì, nửa sau vẫn quá 450 dòng vì phần test không chia được.
  tran_cu: 6 tệp / 450 dòng thêm (ADR-0053)
  tran_moi: 7 tệp / 2.500 dòng thêm, trong đó tệp 1–6 ≤ 1.500 dòng và tệp 7 ≤ 1.000 dòng
```

Đo `git diff --numstat <continuation_base>...H` trước review mã; tệp 1–6 quá 1.500 dòng ⇒ dừng trước review, không cắt ca hay đột biến để lọt trần. Chủ kho không duyệt khối này ⇒ không cấp lease (E2). Khối 1.740 dòng của r1 và khối 2.360 dòng của r2 chưa từng được duyệt, hết giá trị cùng revision của chúng.

## 8. `luat_dung`

- PROTOCOL §12; `ADR-0069` Q2–Q4; `ADR-0060` M5; `ADR-0053`. r1 và r2 mỗi bản đã qua một lượt review; r3 là revision đặc tả thứ ba của `kiem-dong-wp-gate-b`. Sau lượt review của r3 mà còn cần thêm revision thì chỉ còn đường
  thu hẹp hay tách của `ADR-0069` Q3.
- **E5** duyệt băm đặc tả này kèm khối `nang_tran` mục 7 (mang theo: băm, verdict approve, bảng numstat, mục 9). Không có uỷ quyền nào thay được bước này.
- **E2** cấp lease: `NGUOI_CO_THAM_QUYEN` còn đòi chủ kho (mang theo: `ai-dang-giu` cho bảy đường dẫn, băm).
- **E5** human audit tại K4 và duyệt merge M7 neo đúng SHA H; packet chạm E5 không đi đường audit uỷ quyền hay tự merge (mang theo: H, tree, băm, verdict, kết quả `kiem-merge`, N20–N24, N27).
- **E2** bật ghi thật, sau khi N25 đạt: đặt biến kho `KIEM_DONG_WP_AP_DUNG` bằng `1`; cùng lần duyệt ấy cho phép gọi tay với `ap_dung: true` (mang theo: bảng kết quả N25; cách tắt là xoá biến **và** thôi gọi tay với `ap_dung: true`).
- **E2** Windows ASUS offline quá hạn báo của `ADR-0060` M3, hoặc ca đỏ trong write set (mang theo: log hai lượt, tập ID đỏ).
- **E2** không chạy được `full_mutant_audit`, hoặc model của G4 không có trên đường subscription (mang theo: run id và lỗi, hay đầu ra lệnh liệt kê model).
- **E1** bế tắc sau `xet_lai_cach_lam` (mang theo: gốc rễ, phương án đã thử, đề xuất).

## 9. `pham_vi_e`

**Chạm E5.** B thêm một workflow tự quyết trạng thái Issue bằng quyền `issues: write`, sửa mục cưỡng chế và mục quyền miễn của `ADR-0060`, và đặt ra ai được hủy, ai được miễn (`ducthangho`). Không ai được **thêm** quyền: B không cấp lease, không duyệt merge,
không đổi `NGUOI_CO_THAM_QUYEN`. Thứ mới là một cổng nói *không* với việc đóng Issue. **Không chạm E4:** mở lại Issue và comment đều hoàn tác được, trong kho. Xoá biến kho thì đường tự động
thôi ghi; đường gọi tay chỉ ghi khi người gọi chọn `ap_dung: true`; muốn tắt cả hai thì vô hiệu hoá workflow trong Actions.

## 10. `hinh_dang_ke_thua`

Đếm theo `ADR-0069` Q3, Q4: một lượt không approve có finding của lớp là một lần xuất hiện; revision không đặt lại bộ đếm. Lượt 2 của B kết luận **`approve`**, nên theo Q4 mục 1 nó không thêm lần nào cho lớp nào, kể cả hai lớp còn P3 mở. Không tính lần
xuất hiện không có nghĩa là bỏ qua: hai lớp ấy vẫn phải đóng có bằng chứng theo `ADR-0060` M1 (mục 13.1).

| lớp | ở #1864 | lượt 1 của B (`dac_ta`-1, r1) | lượt 2 của B (`dac_ta`-2, r2, approve) | nay | lần kế tiếp nghĩa là gì |
|---|---|---|---|---:|---|
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | tính đúng 2 | F02, P2 | đã đóng | **3** | lần 4: cần mục sổ mới. Lần 5: dừng cứng, tách |
| `so-do-nen-troi-va-sai-so-l1-l5` | tính đúng 2 | F03, P2 | đã đóng | **3** | như trên |
| `an-ninh-workflow-va-vong-lap-dong-mo` | 1 (F04, P1) | F01, P1 | đã đóng | **2** | lần 3: cần mục sổ `xet_lai_cach_lam` |
| `hop-dong-cli-readback-va-goi-cong-chua-khep` | 1 | F04, P3 | F04, P3, bốn điểm mới; không tính | **2** | như trên |
| `loi-khai-cong-tac-adr-thieu-nhanh-dispatch` | không có | không gặp | F05, P3, lớp mới; không tính | **0** | lần 1: chỉ đếm |
| `sai-luat-hieu-luc-adr0062` · `tim-lease-va-ref-mu-sau-don-rac-d4` · `trich-m8-don-rac-va-mien-cong-khong-kha-thi` · `write-set-tran-adr0053-va-tham-quyen-e5` | tính đúng 2 | không gặp | không gặp | 2 | lần 3: cần mục sổ |
| `duong-dan-khong-tuong-thich-windows` · `ro-token-env-tien-trinh-con-test` | 1 (review mã A1) | không gặp | không gặp | 1 | chốt `TEN_WIN` và `ENV_PROBE` của bộ test bộ thu áp cho tệp 3 |

Mục sổ `xet_lai_cach_lam` cho hai lớp P2 ở lượt `loai=dac_ta luot=1`: https://github.com/ducthangho/tra-luat/issues/1911#issuecomment-8056989695. Nó đổi **cách làm**, không chỉ vá biểu hiện: tiêu chí viết sau khi đọc mã của công cụ, kèm lệnh và đột biến chạy được (mục 6); số nền do một kịch bản nhúng in ra trên tập ref đủ,
kèm băm của tập ấy (mục 1). Viết r2, r3 không thêm gì vào bộ đếm; bộ đếm chỉ đổi khi có verdict mới không approve.

## 11. `chua_do_duoc`

- **Mọi thứ của GitHub ở phiên soạn này**: `master` sống, lease sống, số Issue packet còn mở, tần suất đóng Issue, Issue nào sẽ là dữ liệu của N25, tag của hai OID action. Phiên điều phối chạy lại `do_nen_b.py` trên ref vừa fetch trước khi gửi review.
- **Ba lời khai về GitHub chưa đo tại chỗ**, chỉ dựa vào tài liệu và tiền lệ trong kho: mở lại bằng `GITHUB_TOKEN` không sinh lượt chạy; sự kiện `reopened` ấy mang login `github-actions[bot]`; `closed_by`, `state_reason` có trong phản hồi của Issue. N26 đo hai điều
  đầu, N25 điều thứ ba.
- **Lint của khung B1 do chính phiên soạn chạy**: không có, thiếu phép gọi công cụ. Số ở mục 1 là của reviewer lượt 2 trên khung r2, dùng lại được vì khung r3 bằng nó từng byte (N24).
- **Blob lease hỏng mới trên một Issue `khong_ap`** lọt qua B3 với mã 0; hệ quả và lý do chấp nhận ở B3, hàng 6. Dấu vết duy nhất là con số trong tóm tắt.
- **Sau trần thì cổng thua.** Ai đóng một Issue lần thứ tư trong 24 giờ thì Issue đóng yên dù chưa đạt; dấu vết là ba comment và một lượt chạy đỏ. Không ai được tự động báo về lượt đỏ ấy.
- **Hỏng trước khi biết là packet** (runner chết, cài PyYAML lỗi, fetch lỗi ba lần, GitHub bỏ sót sự kiện): Issue vẫn đóng, nhiều nhất là có lượt chạy đỏ. Chữa bằng gọi tay với `ap_dung: true`; gọi tay để mặc định thì chỉ đo khô.
- **Đỏ oan có biết trước.** Đóng một Issue mang một trong 33 số của mục 1 mà không có lease thì ra `nghi_packet`, lượt chạy đỏ, không ghi gì. Gốc là blob `411191c2` không đọc được; chữa blob ấy hay luật Q3.3 đều ngoài `write_set`.
- **Issue packet chưa từng có lease** thì B không nhận ra. Packet khai `ADR-0060` theo M10 trong bốn ngày trước khi `ADR-0062` land mà mọi lease đã hết hạn thì B coi là không áp.
- **Issue packet cũ đã đóng đúng, mở ra rồi đóng lại**, có thể bị mở lại vì ref nó dẫn đã dọn (`D2b`). Lối ra là lời miễn.
- **Hủy bằng *not planned* hay *duplicate* cho packet đã merge mà chưa đăng M8** lọt qua B5. Lần đóng ấy mang tên người đóng, và chỉ người đọc Issue mới thấy.
- Thời gian T1, T2 trên Windows; `ai-dang-giu`; model của G4 lúc chạy.

## 12. Quét lớp `an-ninh-workflow-va-vong-lap-dong-mo`: đường vào, luật, ca khoá

Liệt kê trước khi viết luật. **F04 (k)** là biểu hiện thứ k của finding ấy ở #1864; **A1** là mục 11 của đặc tả A1; **V1.k(j)**, **V2.4(j)**, **V2.5** như ở phần *Tài liệu gốc*, hàng của V2.4 và V2.5 thuộc hai lớp P3 của lượt 2 nhưng ghi ở đây vì cùng đường vào; **r1**, **r2** là đường mà phiên soạn revision ấy tự tìm.

| nhóm | đường vào | nguồn | luật | ca khoá |
|---|---|---|---|---|
| kích hoạt | `issues: [closed]` sai cú pháp | F04 (3) | B1 | N1, N19 |
| | nghe thêm `reopened` thành vòng tự kích | r1 | B1 | N1 |
| | gọi tay từ nhánh chưa review | F04 (2) | B1, còn hở phần sửa YAML | N1, N25 |
| | hai job checkout hai bản của nhánh mặc định | r1 | B1 | N1 |
| | fork hay kho khác | r1 | B1, B2 | N1, N3 |
| | action lạ, phiên bản gói trôi | F04 (4) | B1 | N1, N27 |
| | action theo tag dời được; hai job chạy hai bản Python | V1.1(2) | B1 | N1 |
| đầu vào | số Issue mang lệnh shell, số 0, chữ số toàn khổ | F04 (2) | B1, B2 | N3 |
| | dữ liệu người dùng nội suy vào `run` | F04 (4) | B1 | N2 |
| | dữ liệu người dùng vào `env`, `if`, `concurrency`, `with`; biểu thức rỗng trong chú thích `run` | V1.2(3) | B1 | N2 |
| | số của PR | F04 (2) | B2 | N4 |
| | Issue đã chuyển sang kho khác: 301 dẫn phép ghi đi nơi khác | r1 | B2, B7 | N4, N11 |
| | sự kiện cũ, Issue đã được mở lại hay đóng lần khác | F04 (1) | B0.4, B7.2 | N4, N11 |
| | `closed_at` hay `state` hỏng bị đọc thành `khong_can`, `da_doi`, hay bị đẩy sang `ghi` | V2.4(1) | B2, B7.2 | N4, N11 |
| phạm vi | Issue Mission, sổ, bản tin, cảnh báo | F04 (1) | B3 | N5 |
| | packet land trước `ADR-0062` (191 Issue ở mục 1) | r1 | B3 | N6 |
| | `role` gõ sai làm packet thành "không phải packet" | V1.1(4) | B0.5, B3 | N5 |
| | giờ không đọc được làm packet mới thành "cũ" | r2 | B0.5, B3 | N6 |
| | Issue hủy, tách, trùng | F04 (1) | B5 | N9 |
| | người khác đóng *not planned*, hay đóng thế khi đã có M8 | F04 (1) | B5 | N9 |
| | K1 đã miễn mà bộ thu vẫn `DO`; lease cuối không bao giờ đọc được | A1 | B5 | N10 |
| | lease hỏng của Issue khác nhắc số N | r1 | B3 | N5 |
| | blob hỏng mới trên Issue cũ `khong_ap`: bỏ qua có chủ đích | V2.4(4) | B0.5, B3 | N5 |
| vòng lặp | bên dùng PAT đóng lại liên tục | F04 (1) | B7.3 | N12 |
| | xoá comment để đặt lại bộ đếm | r1 | B7.3 | N12 |
| | comment lúc chạm trần tự nó thành spam | r1 | B7.3 | N12 |
| | đọc sự kiện sai mà đếm thiếu: 301, phản hồi của proxy, JSON hỏng, `actor: null`, `id` lặp giữa trang | V1.1(5) | B2 luật GET, B7.3 | N12 |
| | hai lượt cùng Issue chạy chồng | F04 (4) | B1, B7.2 | N1, N11 |
| | thử lại POST sinh hai comment | r1 | B7.5 | N11 |
| | phản hồi POST 201 có thân hay `id` hỏng | V2.4(2) | B7.5 | N11 |
| quyền | token ghi có mặt khi đọc dữ liệu lạ, khi `DAT` | r1 | B1 | N1, N8 |
| | token ghi được Issue khác | r1 | B7, giới hạn khai ở B1 | N11 |
| | token nằm lại trong `.git/config`; D5 thiếu xác thực trên kho riêng | F04 (4) | B1, B9 | N1, N15 |
| | token lọt qua log, output, tóm tắt, thông điệp ngoại lệ | r1 | B9 | N15 |
| | base64 của token không được GitHub tự che | V1.1(3) | B9 | N15, N25 |
| | chạy ngoài Actions thì dòng che lại in token ra màn hình | r2 | B2 | N3 |
| | token chỉ có khoảng trắng, hay có xuống dòng ở giữa | V2.4(3) | B2, B9 | N3 |
| nội dung ra | `@mention`, `@codex review`, `/land`, `/packet` | F04 (5) | B8 | N14 |
| | comment của bot được bộ thu tin như M8, biên nhận, hay làm `khoi_hong` | r1 | B8 | N14, N17 |
| | dấu bỏ-qua-CI chép từ dòng thiếu: năm dạng ngoặc vuông | r1 | B8 | N14 |
| | dấu bỏ-qua-CI dạng trailer `skip-checks:`, mọi kiểu hoa thường và khoảng trắng | V1.1(1) | B8 | N14 |
| | URL theo tên nhánh chặn việc dọn nhánh; khử không luỹ đẳng | r1, V1.1(1) | B8 | N14 |
| | chữ bẩn qua trường khác `thieu`: `lease_id`, `closed_at`, `m8_url`, `nguoi_dong` | V1.2(4) | B7.1, B8 | N13, N14 |
| | lệnh `::` của runner, chèn dòng vào `GITHUB_OUTPUT` | r1 | B9 | N15 |
| | `viec` méo giữa hai job: `schema`, cặp quyết định và mã, `closed_at`, `thieu_con` | r1, V1.1(5) | B7.1 | N13 |
| | comment quá dài | F04 (5) | B8 | N14 |
| kết quả đo | mã 2, 10, 12, mã lạ, JSON không khớp mã, trường sai kiểu | r1, V1.4(1) | B4 | N7 |
| | push chen giữa làm `ref_lech` | r1 | B4 | N7 |
| | bộ thu hay `git fetch` treo | F04 (4), V1.2(5) | B1, B3, B4 | N1, N5, N7 |
| | bộ thu thêm mã lý do mà B không biết | r1 | B8 | N16 |
| | lỗi của B bị `da_doi` che thành lượt xanh | V1.4(4) | B7.6 | N11 |
| vận hành | bật ghi thật trước khi đo trên GitHub | F04 (2) | B1, 6.1 | N2, N25 |
| | quên bật, tài liệu vẫn khai là có cổng | r1 | mục 5.1 (d), B6 | N8, N20, N26 |
| | tài liệu chỉ khai một trong hai đường ghi thật | V2.5 | B1, mục 5.1 (d) | N20 |

Sáu đột biến F04 đòi: (i) `Y_types_thanh_closed` · (ii) `M_nhan_pr` · (iii) `Y_checkout_ten_nhanh`, `Y_bo_chot_ref` · (iv) `Y_ap_dung_mac_dinh_that` · (v) `M_bo_khu`, `M_khu_danh_sach_cam` · (vi) `M_huy_moi_nguoi`. Khác F04 ở hai điểm, có lý do: checkout ghim
`github.sha` thay cho tên nhánh mặc định; nhận packet bằng lease, không bằng nhãn hay thân Issue.

## 13. Xử lý review lượt 1 và lượt 2

Bảng dưới đây là của lượt 1, giữ nguyên từ r2; lượt 2 ở mục 13.1.

| `class_slug` | biểu hiện lượt 1 | cách vá ở r2 | ca đóng |
|---|---|---|---|
| `an-ninh-workflow-va-vong-lap-dong-mo` (P1) | V1.1(1) `skip-checks:` lọt, `/blob/` không luỹ đẳng | hàm khử viết thành mã ở B8; bẻ mọi `skip-checks`; nhìn trước cho `/blob`, `/tree` | N14; `kiem_b.py khu` |
| | V1.1(2) tag trôi, `ghi` thiếu `setup-python` | khung B1 ghim bốn `uses:` theo SHA40, `ghi` có `setup-python` cùng bản | N1 |
| | V1.1(3) base64 không được che | `::add-mask::` trước tiến trình con đầu tiên; chỉ chạy trong Actions | N15, N3 |
| | V1.1(4) `role` lạ thành `khong_phai_packet` | tập `L` ở B3, ra `nghi_packet` mã 1; bất biến B0.5 | N5 |
| | V1.1(5) `VIEC` và events API thiếu ràng buộc | B7.1 liệt kê đủ vế; luật GET chung ở B2; B7.3 nêu dạng từng phần tử | N12, N13 |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` (P2) | V1.2(1) N19 khai rộng hơn công cụ | N19 thành ca của tệp 3, gọi hai công cụ trên đúng tệp 1, canary mỗi lần, vắng công cụ thì đỏ; `t31` tách sang N27 với đúng thứ nó đo | N19, N27 |
| | V1.2(2) N20 thiếu vế L6 và `doc-claims-check` | mười chỗ sửa thành bảng máy đọc; vế dương, vế âm, dạng chữ và số; bốn cổng ở N27 | N20, N27 |
| | V1.2(3) N2 không kiểm biểu thức ngoài `run:` | đếm `${{` trên chữ thô, bảng đóng {đường dẫn: biểu thức}, năm đột biến | N2 |
| | V1.2(4) N14 chỉ phủ `thieu` | N14 thêm `lease_id`, `ma`, `closed_at`, bốn dạng trailer; các trường còn lại khoá ở N13 | N13, N14 |
| | V1.2(5) đột biến và mẫu còn thiếu ở N1, N5, B3, B5, N10, N21 | bốn tên ở N1, ba ở N5, hạn 120 s của fetch, mẫu chữ giữ chỗ `<[^<>]*>`, mẫu dò ADR | N1, N5, N10, N21 |
| | V1.2(6) lệch chữ `duplicate` | mục 5.1 (d), B5, B8 cùng ghi *not planned* hay *duplicate* | N9, N14, N20 |
| `so-do-nen-troi-va-sai-so-l1-l5` (P2) | V1.3(1) số nguồn ref thiếu | `do_nen_b.py` trên 1.575 ref: 388, 197 và 191, sót 10; băm tập ref | chạy lại `do_nen_b.py` |
| | V1.3(2) mô tả `411191c2`, `master` đã tiến | chỉ #484 là tham chiếu; `continuation_base` là H, ba merge không giao `write_set` | mục 1 |
| | V1.3(3) `actionlint` và 80 mục giờ | ba hàng riêng: công cụ, `actionlint -shellcheck=`, `shellcheck`; 80 mục được B3 **nhận** | mục 1, N6 |
| `hop-dong-cli-readback-va-goi-cong-chua-khep` (P3) | V1.4(1) `<dir>` lượt đo lại, kiểu JSON | một lượt, một ảnh: `<dir>` của lượt cuối; kiểu của `thieu` và ba trường phụ | N7, N9 |
| | V1.4(2) `_khoi_m8` rộng | ghi rõ là cố ý, cấm lọc hẹp | N9 |
| | V1.4(3) không đọc lại comment | GET comment theo `id`, bốn vế | N11 |
| | V1.4(4) `da_doi` che `bo_thu_hong` | `bo_thu_hong` thoát mã 1 ở mọi nhánh | N11 |
| | V1.4(5) mốc lệch một giây | dùng hằng của cổng, so với mã cổng | N6 |
| | V1.4(6) giờ có phần lẻ | B3 nhận; dạng không đọc được thì `khong_ro_moc` | N6 |

Đường vào mà lượt 1 không chỉ, r2 tự tìm trong bốn lớp rồi vá: giờ không đọc được làm packet thành `khong_ap`; chạy ngoài Actions làm lộ token; `fetch` hỏng giữa các lượt đo chưa có hàng nào ở B4; mốc 480 s không nói tính từ đâu, nên trường hợp xấu nhất có thể vượt 25 phút; `/blob/tree/` không vỡ hết trong một lượt;
`quyet_dinh` đi với mã của nhóm kia; 33 số Issue sẽ đỏ oan vì blob `411191c2` (khai ở mục 11, không vá).

### 13.1 Lượt 2 (approve, còn hai lớp P3)

| `class_slug` | điểm của lượt 2 | cách vá ở r3 | ca đóng |
|---|---|---|---|
| `hop-dong-cli-readback-va-goi-cong-chua-khep` (P3) | V2.4(1) `closed_at` không bắt buộc ở B2, B6 nói có thể `null` mà B7.1 không cho | B2 đòi `closed_at` qua `_ngay` khi `state` là `closed`, hỏng thì dừng ở `thu` với mã 1; B6 tách `closed_at` khỏi bốn trường phụ; B7.2 áp cùng vế | N4 `M_thu_bo_kiem_closed_at`; N11 `M_closed_at_hong_la_da_doi`; N13 |
| | V2.4(2) `id` của POST nhận bool, thân 201 chưa qua `doc_json` | B7.5 nêu cả hai vế, hỏng thì mã 1 và không GET tiếp | N11 `M_id_comment_nhan_bool`, `M_than_post_json_long` |
| | V2.4(3) token chỉ có khoảng trắng hay chứa xuống dòng; số dòng `GITHUB_OUTPUT` lệch giữa B6 và B9 | B2 xét token sau `.strip()`, cấm `\r`, `\n`; bảng ở B9 nêu đúng dòng nào ghi ở nhánh nào, luôn có dòng `viec=`, B6 trỏ về bảng ấy | N3 `M_token_bo_strip`, `M_token_nhan_xuong_dong`; N8 `M_bo_dong_viec_rong`, `M_viec_lot_khi_khong_ghi`; N15 `M_ghi_output_som` |
| | V2.4(4) hàng 6 của B3 bỏ qua `hong` mà không nói hệ quả | B3 nêu hệ quả và ba lý do chấp nhận; B0.5 khai đó là ngoại lệ; tóm tắt nêu số blob | N5 `M_hang_6_xet_hong`, `M_hong_bo_qua_im_lang` |
| `loi-khai-cong-tac-adr-thieu-nhanh-dispatch` (P3) | V2.5 đoạn (d) và ô §20 chỉ nêu biến kho | cả hai nêu đủ hai đường: biến kho `KIEM_DONG_WP_AP_DUNG` bằng `1`, hoặc gọi tay `workflow_dispatch` với `ap_dung: true` | N20: vế `d`, `p1`, và vế mới `g`; đột biến `d_mot_ve`, `p1_mot_ve` |
| không tính finding | V2.0 mục 1 đếm sai số dòng `uses:` khác nhau giữa khung r1 và r2 | ba dòng thay, một bước thêm | N24, phép so khung |

Quét cả lớp, r3 tự tìm thêm và vá cùng chỗ. Lớp thứ nhất: `state` vắng hay lạ từng ra `khong_can`, mã 0 (N4 `M_state_la_la_dang_mo`); luật `id` không nhận bool của B7.3 có mà chưa có đột biến riêng (N12 `M_su_kien_id_nhan_bool`). Lớp thứ hai, cùng lời khai một vế ở sáu chỗ khác: mục *Công tắc* của
B1, mục 4, mục 6.1 (hai chỗ), mục 8, mục 9; và mục 11 từng nói "chữa bằng gọi tay" mà không nói gọi tay mặc định là chạy khô. `kiem_b.py ten` đỏ khi một khối của đặc tả nhắc biến kho mà không nhắc `ap_dung`.

## 14. Hai kịch bản nhúng

`do_nen_b.py`: sha256 `34238e2c9ae31b44aa2d419c3c37ce1e7975cf008294d48d2fe964795c3fba7c`, chạy 10 s. `kiem_b.py`: sha256 `395fc63ac4998fe5cda0539853d248f8cd07de7cbe1c665698202e3e9f3e0cc2`. Cả hai chỉ đọc, không mạng, không ghi tệp. Kịch bản đổi một byte thì băm đổi, và đó là revision mới của đặc tả.

```python do_nen_b.py
"""Đo mọi con số phụ thuộc tập ref ở mục 1. Chỉ đọc, không mạng. Đối số: <gốc kho>. Mã bộ thu lấy từ blob, không từ cây đang checkout."""
import collections, functools, hashlib, re, subprocess, sys, time, types
from datetime import datetime, timezone
ROOT, BLOB = sys.argv[1], "38e8fe04"
def git(*a):
    return subprocess.run(["git", "-C", ROOT, *a], check=True, capture_output=True).stdout
g = types.ModuleType("g")
exec(compile(git("cat-file", "blob", BLOB), "bo_thu", "exec"), g.__dict__)
MOC, GIO = "2026-11-04T08:36:24Z", ("leased_at_utc", "lease_expires_at_utc")
CHAT = r"([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2})Z"
NOI = r"([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2})(?:\.[0-9]{1,9})?(?:Z|\+00:00)"
def doc(v, mau=NOI):  # giờ UTC cắt về giây, None nếu không đọc được
    m = re.fullmatch(mau, v) if type(v) is str else None
    try:
        return datetime.strptime(m[1], "%Y-%m-%dT%H:%M:%S").strftime("%Y-%m-%dT%H:%M:%SZ") if m else None
    except ValueError:
        return None
def ket(ds, khoa=GIO, mau=NOI):
    t = [doc(d[k], mau) for d in ds for k in khoa if k in d]
    return "ap" if any(x and x >= MOC for x in t) else "khong_ro_moc" if not t or None in t else "khong_ap"
def ra(ten, v):
    print(f"{ten}: {v}", flush=True)
def so(ds):
    return f"{len(ds)} Issue" + "".join(f" #{n}" for n in sorted(ds))
R = {r: o for o, r in (x.split() for x in git("for-each-ref", "--format=%(objectname) %(refname)", "refs/remotes/origin",
                                             "refs/tags/luu-tru").decode().splitlines()) if r != "refs/remotes/origin/HEAD"}
nh = sum(r.startswith("refs/remotes/") for r in R)
ra("luc", datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
ra("ref", f"{len(R)} = {nh} nhánh origin + {len(R) - nh} tag luu-tru")
ra("sha256 tập ref", hashlib.sha256("".join(f"{R[r]} {r}\n" for r in sorted(R)).encode()).hexdigest())
ra("origin/master", R["refs/remotes/origin/master"])
t0 = time.time()
dau, tep = g._quet(ROOT, R)
t1 = time.time()
for b in tep.values():
    g._cua_ai(b, 1911)
ra("giây", f"_quet một lần {t1 - t0:.2f}, phân loại mọi blob cho một Issue {time.time() - t1:.2f}")
g.doc_noi = functools.lru_cache(None)(g.doc_noi)
cua, ho = collections.defaultdict(dict), []
for o, b in tep.items():
    d = g.doc_noi(b)
    if type(d.get("packet_issue")) is int:
        assert g._cua_ai(b, d["packet_issue"])[0] == "N", o
        cua[d["packet_issue"]][o] = d
    else:
        ho.append(o)
V = {n: [d for d in ds.values() if d.get("role", "executor") in g.VAI] for n, ds in cua.items()}
co_v = {n for n in V if V[n]}
kq = {n: ket(V[n]) for n in co_v}
ra("blob lease", len(tep))
ra("Issue có V", len(co_v))
ra("chỉ có vai khác", so(V.keys() - co_v))
ra("role ngoài năm vai", so({n for n, ds in cua.items() if any(d.get("role", "executor") not in g.VAI + g.VAI_BO for d in ds.values())}))
ra("luật B3", dict(sorted(collections.Counter(kq.values()).items())))
muc = [(n, d[k]) for n in co_v for d in V[n] for k in GIO if k in d]
ngoai, xau = [x for x in muc if doc(x[1]) and not doc(x[1], CHAT)], [x for x in muc if not doc(x[1])]
moi = {n: max((x for x in (doc(d.get(k)) for d in V[n] for k in GIO) if x), default="") for n in co_v}
chat = {n: max((x for x in (doc(d.get(k), CHAT) for d in V[n] for k in GIO) if x), default="") for n in co_v}
mot = {n: max((x for x in (doc(d.get(GIO[0])) for d in V[n]) if x), default="") for n in co_v}
until = {n: max((x for x in (doc(d.get("lease_until")) for d in V[n]) if x), default="") for n in co_v}
ra("đổi áp/không áp nếu bỏ mục ngoài mẫu …SSZ", so({n for n in co_v if (chat[n] >= MOC) != (moi[n] >= MOC)}))
ra("đổi áp/không áp nếu chỉ đọc leased_at_utc", so({n for n in co_v if (mot[n] >= MOC) != (moi[n] >= MOC)}))
ra("đổi áp/không áp nếu đọc thêm lease_until", so({n for n in co_v if until[n] >= MOC > moi[n]}))
ra("mục giờ (blob × trường)", len(muc))
ra("ngoài mẫu …SSZ, mẫu nới nhận", f"{len(ngoai)} mục, {dict(collections.Counter(re.sub('[0-9]', '9', v[19:]) for _, v in ngoai))}, {so({n for n, _ in ngoai})}")
ra("mẫu nới cũng bác", f"{len(xau)} mục, {so({n for n, _ in xau})}")
ra("blob không rõ chủ", f"{len(ho)}: {' '.join(sorted(o[:8] for o in ho))}")
hong = {n for o in ho for n in map(int, re.findall(rb"(?<![0-9])[1-9][0-9]{0,8}(?![0-9])", tep[o])) if g._cua_ai(tep[o], n)[0] == "hong"}
ra("số trong blob ấy, có V", so(hong & co_v) + f" {[kq[n] for n in sorted(hong & co_v)]}")
ra("số trong blob ấy, không có V", so(hong - co_v))
```

```python kiem_b.py
"""Kiểm đặc tả và tài liệu của gói B. `t` là toàn văn đặc tả, do lệnh trích đặt. Không mạng, không ghi tệp. Mã 0 là đạt.
ten · khung · khu: tập tên ở mục 6 · khung B1 cùng bảng Y · hàm khử B8
tai-lieu <gốc cây> [--dot-bien | --thu-nen]: N20, N21; --thu-nen áp SUA lên cây nền trong bộ nhớ rồi chạy đột biến
spec <gốc kho> <OID commit đặc tả>: N24 · windows <T1 nền> <T1 ứng viên> <T2 ứng viên>, hay windows --tu-kiem: N22"""
import difflib, hashlib, pathlib, random, re, subprocess, sys, unicodedata
A, P = "docs/adr/0060-dieu-kien-merge-va-moc-ready.md", "docs/PROTOCOL_DA_PHIEN.md"
W, M = ".github/workflows/ops-kiem-dong-wp.yml", "ops/kiem_dong_wp_mo_lai.py"
CONG = ["ops/lease_publish.py", ".claude/dev/packet_loop.py", ".claude/dev/launcher.py", ".claude/dev/gate_lifecycle.py",
        ".github/workflows/ci.yml", ".github/workflows/ops-publish-lease.yml", W, M]
BIEN, GOI = "KIEM_DONG_WP_AP_DUNG", ("workflow_dispatch", "ap_dung: true")  # hai đường ghi thật của B1
def gop(s):
    return " ".join(s.split())
def mot_ve(s):
    """Khối (đoạn, gạch đầu dòng, hàng bảng) ngoài rào mã nhắc biến kho mà không nhắc đường gọi tay."""
    s = re.sub(r"(?ms)^\x60{3}.*?^\x60{3}$", "", s)
    return [gop(d)[:60] for d in re.split(r"\n(?=\s*(?:- |\||[0-9]+\. |\n))", s) if BIEN in d and "ap_dung" not in d]
# ---------------------------------------------------------------- ten: tập tên của mục 6
HANG = re.findall(r"(?m)^\| (N[0-9]+) \| \x60(rbmo_[a-z_]+)\x60.* \| ([^|]*) \|$", t)
CA = [x[1] for x in HANG]
DB = [y for x in HANG for y in re.findall(r"\x60([YMT]_[A-Za-z0-9_]+|MOI_mot_dong)\x60", x[2])]
def ten():
    loi = [f"lặp tên: {x}" for x in sorted({x for x in CA + DB if (CA + DB).count(x) > 1})]
    khai = [int(x) for x in re.findall(r"([0-9]+)(?:/[0-9]+ bi giet|(?: đột biến ở mục 6| đột biến của mục 6| đột biến \(4,2))", t)]
    if [x[0] for x in HANG] != [f"N{i}" for i in range(1, 20)] or set(re.findall(r"CA: ([0-9]+)/\1 dat\x60, \x60DOT BIEN: [0-9]+/[0-9]+ bi giet dung ly do\x60, tập", t)) != {str(len(CA))}:
        loi.append("số ca lệch")
    if len(khai) < 4 or set(khai) - {304} != {len(DB)}:
        loi.append(f"số đột biến khai {khai}, đếm được {len(DB)}")
    if mot_ve(t) or len(mot_ve(t.replace("ap_dung", "x"))) < 5:
        loi.append(f"khối chỉ nêu biến kho: {mot_ve(t)}, hay phép rà ấy mù")
    print(f"{len(CA)} ca, {len(DB)} đột biến\n" + "\n".join(f"{x[0]} {x[1]}: {len(re.findall(r'[YMT]_[A-Za-z0-9_]+|MOI_mot_dong', x[2]))}" for x in HANG))
    return loi
# ---------------------------------------------------------------- khung: khung B1 và bảng Y; tệp 3 chép nguyên bảng này
KHUNG = re.search(r"(?ms)^\x60{3}yaml\n(name: ops-kiem-dong-wp\n.*?)^\x60{3}$", t)[1]
DUNG = "      - uses: actions/"
CK, SP = DUNG + "checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2\n", DUNG + "setup-python@a26af69be951a213d495a4c3e4e4022e16d87065 # v5.6.0\n"
REF, SAU, BAN = "        with:\n          ref: ${{ github.sha }}\n", "          fetch-depth: 0\n", "        with:\n          python-version: \"3.12\"\n"
PER, PIP = "          persist-credentials: false\n", "      - run: python3 -m pip install --quiet PyYAML==6.0.3\n"
GHI, NHOM = "      - run: python3 ops/kiem_dong_wp_mo_lai.py ghi\n", "ops-kiem-dong-wp-${{ github.event.issue.number || inputs.issue }}\n"
CHOT = ("      - name: chỉ chạy bản của nhánh mặc định\n        if: github.ref != format('refs/heads/{0}', github.event.repository.default_branch)\n"
        "        run: exit 1\n")
DK, HUY = "    if: needs.thu.outputs.can_ghi == 'true'\n", "  cancel-in-progress: false\n"
Y = [
    ("Y_types_thanh_closed", "  issues:\n    types: [closed]\n", "  issues: [closed]\n"),
    ("Y_nghe_reopened", "types: [closed]", "types: [closed, reopened]"),
    ("Y_bo_if_kho", "    if: github.repository == 'ducthangho/tra-luat'\n", ""),
    ("Y_bo_chot_ref", CHOT, ""),
    ("Y_chot_ref_sau_checkout", CHOT + CK + REF + SAU + PER, CK + REF + SAU + PER + CHOT),
    ("Y_checkout_ten_nhanh", "ref: ${{ github.sha }}\n" + SAU, "ref: ${{ github.event.repository.default_branch }}\n" + SAU),
    ("Y_bo_persist", SAU + PER, SAU),
    ("Y_quyen_tep_ghi", "permissions: {}\n", "permissions:\n  issues: write\n"),
    ("Y_job_doc_co_quyen_ghi", "      issues: read\n", "      issues: write\n"),
    ("Y_job_ghi_them_contents", "      contents: read\n      issues: write\n", "      contents: write\n      issues: write\n"),
    ("Y_bo_concurrency", "concurrency:\n  group: " + NHOM + HUY, ""),
    ("Y_huy_giua_chung", HUY, "  cancel-in-progress: true\n"),
    ("Y_nhom_chung_moi_issue", "  group: " + NHOM, "  group: ops-kiem-dong-wp\n"),
    ("Y_bo_timeout", "    timeout-minutes: 25\n", ""),
    ("Y_ap_dung_mac_dinh_that", "        default: false\n", "        default: true\n"),
    ("Y_bo_bien_kho", " && vars.KIEM_DONG_WP_AP_DUNG == '1'", ""),
    ("Y_ghi_bo_dieu_kien", DK, ""),
    ("Y_pyyaml_troi", "PyYAML==6.0.3", "PyYAML"),
    ("Y_action_la", SP + BAN + PIP, SP.replace("actions/", "la/") + BAN + PIP),
    ("Y_pip_o_job_ghi", GHI, PIP + GHI),
    ("Y_checkout_tag_troi", CK + REF + PER, DUNG + "checkout@v4\n" + REF + PER),
    ("Y_setup_tag_troi", SP + BAN + PIP, DUNG + "setup-python@v5\n" + BAN + PIP),
    ("Y_sha_ngan", CK + REF + SAU, DUNG + "checkout@11bd719\n" + REF + SAU),
    ("Y_ghi_bo_setup_python", SP + BAN + GHI, GHI),
    ("Y_noi_suy_trong_run", "mo_lai.py thu\n", "mo_lai.py thu ${{ inputs.issue }}\n"),
    ("Y_doi_ten_env", "          VIEC: ", "          VIEC_LAM: "),
    ("Y_bieu_thuc_tieu_de_env", "          AP_DUNG: ", "          TIEU_DE: ${{ github.event.issue.title }}\n          AP_DUNG: "),
    ("Y_bieu_thuc_than_if", DK, DK[:-1] + " && !contains(github.event.issue.body, 'x')\n"),
    ("Y_bieu_thuc_nhan_concurrency", NHOM, NHOM[:-1] + "-${{ github.event.issue.labels[0].name }}\n"),
    ("Y_bieu_thuc_nguoi_with", SAU, SAU + "          path: ${{ github.event.sender.login }}\n"),
    ("Y_bieu_thuc_rong_chu_thich", "        run: exit 1\n", "        run: |\n          # ${{ }}\n          exit 1\n"),
    ("Y_lint_on_sai", "types: [closed]", "types: [dong]"),
    ("Y_lint_bieu_thuc_hong", "needs.thu.outputs.viec }}", "needs.thu.outputs.viecc }}"),
    ("Y_lint_run_khong_nhay", "        run: exit 1\n", "        run: echo $KDWG_CANARY\n"),
]
def khung():
    import yaml
    goc, loi = yaml.safe_load(KHUNG), []
    for n, cu, moi in Y:
        if KHUNG.count(cu) != 1 or yaml.safe_load(KHUNG.replace(cu, moi)) == goc:
            loi.append(f"{n}: chữ cũ có {KHUNG.count(cu)} chỗ, hay sửa xong cấu trúc không đổi")
    if sorted(n for n, _, _ in Y) != sorted(x for x in DB if x[:2] == "Y_"):
        loi.append("bảng Y khác tập Y_ ở mục 6")
    dung, chay = re.findall(r"uses: (\S+)", KHUNG), [b["run"] for j in goc["jobs"].values() for b in j["steps"] if "run" in b]
    if len(dung) != 4 or not all(re.fullmatch(r"actions/(checkout|setup-python)@[0-9a-f]{40}", x) for x in dung):
        loi.append(f"uses: {dung}")
    if KHUNG.count("${{") != 11 or len(chay) != 4 or any("${{" in x for x in chay):
        loi.append(f"{KHUNG.count('${{')} biểu thức, {len(chay)} thân run")
    print(f"{len(Y)} đột biến YAML, {len(dung)} uses ghim SHA40, {KHUNG.count('${{')} biểu thức, {len(chay)} thân run")
    return loi
# ---------------------------------------------------------------- khu: hàm khử của B8
MA_KHU = re.search(r"(?ms)^\x60{3}python khu\.py\n(.*?)^\x60{3}$", t)[1]
MANH = ["/blob", "/tree", "/", "skip-checks", "Skip-Checks", "SKIP-CHECKS", ":", " ", "\t", "true", "[skip ci]", "@codex", "\n", "\u2028", "\u202e", "\u200b",
        "e", "\u0301", "\u0338", "=", "<", "ế", "Đ", "＠", "１", "`" * 3, "<!--", "—", "…", "a" * 97, "mien_cong:", "-", "_"]
def sach(ma):
    """Đầu vào đầu tiên làm hàm khử `ma` vi phạm một vế, hay None."""
    kg, r = {"re": re, "unicodedata": unicodedata}, random.Random(1911)
    exec(ma, kg)
    co_dinh = ["/blob/ops/wp123/", "/blob/tree/x/", "a" * 296 + "/blob/x", "skip-checks: true", "skip-checks:true", "Skip-Checks : TRUE", "SKIP-CHECKS:\ttrue"]
    for x in co_dinh + ["".join(r.choices(MANH, k=r.randint(1, 14))) for _ in range(20000)]:
        y = kg["khu"](x)
        if not (kg["khu"](y) == y and len(y) <= 300 and not re.search(r"/(blob|tree)/|(?i:skip-checks)|[@\[\]<>\x60]|[^\S ]", y) and unicodedata.is_normalized("NFC", y)):
            return x
def khu():
    x, loi = sach(MA_KHU), []
    if x is not None:
        loi.append(f"hàm khử hỏng ở {x!r}")
    sua = [("luat_r1", '(?=/)"', '"'), ("tach_nuot_dau_sau", '(blob|tree)(?=/)", r"/\\1 "', '(blob|tree)/", r"/\\1 /"'), ("bo_be_skip", '"(?i)skip-checks"', '"(?!)"'),
           ("skip_phan_biet_hoa", "(?i)skip", "skip"), ("bo_nfc", 'unicodedata.normalize("NFC", s)', "s"), ("bo_cat", "s[:300]", "s")]
    for n, cu, moi in sua:
        if MA_KHU.count(cu) != 1 or sach(MA_KHU.replace(cu, moi)) is None:
            loi.append(f"đột biến {n} sống")
    print(f"20007 đầu vào, 5 vế; {len(sua)} đột biến bị giết" if not loi else "")
    return loi
# ---------------------------------------------------------------- tai-lieu: N20, N21
DOAN = gop(re.sub(r"(?m)^  > ", "", re.search(r"(?ms)^  > \*\*Workflow đóng WP\*\*.*?(?=\n\n)", t)[0]))
DONG_CU = "| 9 dòng (đo khi thi công #1120; packet C: 6; lúc soạn ADR: 0) |"
def dem(T, p):
    return sum(bool(re.search("ADR-0060|dieu_kien_merge", d)) for d in T[p].splitlines())
def bang_sua(T):
    return [
        (A, "**1 cổng** (packet C, #1106):", "**1 cổng dòng lệnh và 1 workflow.** Cổng dòng lệnh (packet C, #1106):"),
        (A, "D1–D4 và D2b), không đọc state", "D1–D5 và D2b), không đọc state"),
        (A, "Đo trên đủ sáu vị trí cổng", "Đo trên đủ tám vị trí cổng"),
        (A, DONG_CU, f"| {dem(T, CONG[1])} dòng (đo khi thi công #1911; #1120: 9; packet C: 6; lúc soạn ADR: 0) |"),
        (A, "| \x60.github/workflows/ops-publish-lease.yml\x60 | 0 dòng |\n",
         "".join(f"| \x60{p}\x60 | {dem(T, p)} dòng |\n" for p in CONG[5:]) + "\n" + DOAN + "\n"),
        (A, "Ngoài hai lệnh ấy, ADR là kỷ luật", "Ngoài hai lệnh và workflow ấy, ADR là kỷ luật"),
        (A, "không cổng nào đọc; Executor", "không cổng nào đọc, trừ \x60mo_lai_wp\x60 mà workflow của M11 đọc; Executor"),
        (A, "\x60nha_lease\x60, \x60bien_nhan_D10\x60.", "\x60nha_lease\x60, \x60bien_nhan_D10\x60, \x60mo_lai_wp\x60."),
        (P, "\x60kiem-dong-wp\x60 (D1–D4 và D2b) |", "\x60kiem-dong-wp\x60 (D1–D5 và D2b); \x60.github/workflows/ops-kiem-dong-wp.yml\x60 mở lại Issue packet đóng khi chưa \x60DAT\x60, "
            "chỉ ghi khi biến kho \x60KIEM_DONG_WP_AP_DUNG\x60 bằng \x601\x60, hoặc khi gọi tay \x60workflow_dispatch\x60 với \x60ap_dung: true\x60 |"),
        (P, "\x60ops-publish-lease.yml\x60) nhắc", "\x60ops-publish-lease.yml\x60, \x60ops/kiem_dong_wp_mo_lai.py\x60, \x60ops-kiem-dong-wp.yml\x60) nhắc")]
def ve(T):
    """Tập vế đỏ. Vế dương đòi chữ mới đúng một lần, vế âm (tên có `-`) đòi chữ cũ hết hẳn; khớp trong từng đoạn đã gộp khoảng trắng."""
    a, p = ("\n".join(map(gop, re.split(r"\n\s*\n", T[x]))) for x in (A, P))
    S = [gop(x[2]) for x in bang_sua(T)]
    hang = re.findall(r"(?m)^\| \x60([^\x60|]+)\x60 \| ([0-9]+) dòng", T[A])
    nhac = [[d for d in x if BIEN in d] for x in (a.split("\n"), T[P].splitlines())]
    dat = {"a1": a.count(S[0]) == 1, "a2": a.count(S[1]) == 1, "b1": a.count(S[2]) == 1, "c": a.count(S[5]) == 1, "e1": a.count(S[6]) == 1, "e2": a.count(S[7]) == 1,
           "p1": p.count(S[8]) == 1, "p2": p.count(S[9]) == 1, "d": a.split("\n").count(DOAN) == 1, "b2": hang == [(x, str(dem(T, x))) for x in CONG],
           "g": all(nhac) and all(g in d for x in nhac for d in x for g in GOI),
           "a1-": not re.search(r"\*\*(1|một) cổng\*\* \(packet C", a), "a2-": not re.search(r"D1[–-]D4 và D2b", a), "p1-": not re.search(r"D1[–-]D4 và D2b", p),
           "b1-": not re.search(r"đủ (sáu|6) vị trí cổng", a), "c-": not re.search(r"Ngoài (hai|2) lệnh ấy", a), "e1-": "không cổng nào đọc;" not in a,
           "n21": all(set(re.findall(r"(?i)\bADR[-_ ]?([0-9]{4})\b", T[x])) <= {"0060", "0062"} for x in (W, M))}
    return {x for x in dat if not dat[x]}
def tai_lieu():
    goc, che_do = pathlib.Path(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else ""
    T = {x: (goc / x).read_text(encoding="utf-8") if (goc / x).is_file() else "" for x in (A, P, *CONG)}
    if che_do == "--thu-nen":
        print("cây nền chưa sửa, vế đỏ:", " ".join(sorted(ve(T))))
        T[W], T[M] = KHUNG, "# ADR-0060 M11, ADR-0062 N1\n"
        for tep, cu, moi in bang_sua(T):
            if T[tep].count(cu) != 1:
                return [f"SUA: {T[tep].count(cu)} chỗ có {cu!r}"]
            T[tep] = T[tep].replace(cu, moi)
    loi = [f"vế đỏ: {x}" for x in sorted(ve(T))]
    if che_do and not loi:
        phang = {x: "\n\n".join(d if re.search(r"(?m)^\|", d) else gop(d) for d in re.split(r"\n\s*\n", T[x])) for x in (A, P)}
        n, dau = dem(T, CONG[1]), DOAN[:DOAN.index(" Issue của packet")]
        DBT = [("d_mot_ve", A, ", hoặc gọi tay \x60workflow_dispatch\x60 với \x60ap_dung: true\x60, kể cả khi biến chưa đặt", "", "d g"),
               ("p1_mot_ve", P, ", hoặc khi gọi tay \x60workflow_dispatch\x60 với \x60ap_dung: true\x60 |", " |", "p1 g"),
               ("doi_so_doan_d", A, "tối đa 3 lần mỗi Issue", "tối đa 5 lần mỗi Issue", "d"), ("ngat_dong_lai", A, dau, dau.replace(" ", "\n"), ""),
               ("bang_bo_dong", A, f"| \x60{W}\x60 | {dem(T, W)} dòng |\n", "", "b2"), ("bang_lech_so", A, f"packet_loop.py\x60 | {n} dòng", f"packet_loop.py\x60 | {n - 1} dòng", "b2"),
               ("a1_cu", A, "**1 cổng dòng lệnh và 1 workflow.** Cổng dòng lệnh", "**1 cổng**", "a1 a1-"), ("a1_chu", A, "**1 cổng dòng lệnh và 1 workflow.** Cổng dòng lệnh", "**một cổng**", "a1 a1-"),
               ("a2_cu", A, "D1–D5 và D2b), không", "D1–D4 và D2b), không", "a2 a2-"), ("b1_cu", A, "đủ tám vị trí", "đủ sáu vị trí", "b1 b1-"), ("b1_so", A, "đủ tám vị trí", "đủ 6 vị trí", "b1 b1-"),
               ("c_cu", A, "Ngoài hai lệnh và workflow ấy", "Ngoài hai lệnh ấy", "c c-"), ("c_so", A, "Ngoài hai lệnh và workflow ấy", "Ngoài 2 lệnh ấy", "c c-"),
               ("e1_cu", A, ", trừ \x60mo_lai_wp\x60 mà workflow của M11 đọc;", ";", "e1 e1-"), ("e2_mat", A, ", \x60mo_lai_wp\x60.", ".", "e2"),
               ("p1_cu", P, "(D1–D5 và D2b);", "(D1–D4 và D2b);", "p1 p1-"), ("p2_mat", P, ", \x60ops-kiem-dong-wp.yml\x60) nhắc", ") nhắc", "p2"),
               ("xoa_trang", A, phang[A], "", "a1 a2 b1 b2 c d e1 e2 g"), ("n21_tep_2", M, T[M], T[M] + "# adr 0070\n", "n21"), ("n21_tep_1", W, T[W], T[W] + "# ADR_0055\n", "n21")]
        for n, tep, cu, moi, mong in DBT:
            U = {**T, **phang}
            if cu not in U[tep] or ve({**U, tep: U[tep].replace(cu, moi, 1)}) != set(mong.split()):
                loi.append(f"đột biến {n}: mong [{mong}], đo {sorted(ve({**U, tep: U[tep].replace(cu, moi, 1)}))}")
        if set(" ".join(x[4] for x in DBT).split()) != ve(dict.fromkeys(T, "ADR-0001 **1 cổng** (packet C D1–D4 và D2b đủ sáu vị trí cổng Ngoài hai lệnh ấy không cổng nào đọc;")):
            loi.append("có vế không đột biến nào làm đỏ")
        print(f"{len(DBT)} đột biến")
    print("TAI LIEU:", "DO" if loi else "DAT")
    return loi
# ---------------------------------------------------------------- spec: N24
def lech_khung(k1, k2, k3):
    """Câu ở mục 1: r3 bằng r2, và r2 khác r1 ở đúng ba dòng uses: thay cùng một bước thêm."""
    op = [(o, k1[i:j], k2[m:n]) for o, i, j, m, n in difflib.SequenceMatcher(None, k1, k2, False).get_opcodes() if o != "equal"]
    dung = [o for o, _, _ in op] == ["replace"] * 3 + ["insert"] and all(len(x) == len(y) == 1 and "uses: " in x[0] and "uses: " in y[0] for _, x, y in op[:3])
    return k3 != k2 or not dung or [d.startswith("      - ") for d in op[3][2]] != [True, False, False]
def spec():
    goc, oid = str(pathlib.Path(sys.argv[2]).resolve()), sys.argv[3]
    sys.path.insert(0, goc + "/.claude/dev")
    import packet_loop as L
    tep, nen = "ops/specs/kiem-dong-wp-gate-b-r3.md", re.search(r"(?m)^continuation_base: ([0-9a-f]{40})$", t)[1]
    b, *cu = (subprocess.run(["git", "-C", goc, "show", f"{oid}:{tep.replace('r3', x)}"], check=True, capture_output=True).stdout for x in ("r3", "r1", "r2"))
    ls = {"packet_id": "kiem-dong-wp-gate-b", "revision": 3, "spec_hash": hashlib.sha256(b).hexdigest(), "spec_path": tep, "spec_ref": f"refs/heads/ops/soan@{oid}"}
    loi = [] if L._spec_merge(pathlib.Path(goc), nen, tep, ls) == b and b.decode() == t else ["đặc tả đang đọc khác bản ở OID"]
    k1, k2 = (re.search(r"(?ms)^\x60{3}yaml\n(name: ops-kiem-dong-wp\n.*?)^\x60{3}$", x.decode())[1].splitlines() for x in cu)
    if lech_khung(k1, k2, KHUNG.splitlines()) or not (lech_khung(k1, k2, KHUNG.splitlines()[:-1]) and lech_khung(k2, k2, k2)):
        loi.append("khung r1, r2, r3 không khớp câu ở mục 1, hay phép so mù")
    for doi in ({"spec_hash": "0" * 64}, {"revision": 4}, {"packet_id": "kiem-dong-wp-gate-a2"}):
        try:
            L._spec_merge(pathlib.Path(goc), nen, tep, {**ls, **doi})
            loi.append(f"_spec_merge nhận {doi}")
        except ValueError:
            pass
    m3, m5 = (re.findall(r"(?m)^([0-9]+)\. \x60([^\x60]+)\x60", re.search(rf"(?ms)^## {k}\. .*?(?=^##)", t)[0]) for k in (3, 5))
    if m3 != m5 or len(m3) != 7:
        loi.append("mục 3 và mục 5 lệch nhau")
    print(f"sha256 {ls['spec_hash']}, {len(b.splitlines())} dòng, {len(m3)} đường dẫn")
    return loi
# ---------------------------------------------------------------- windows: N22
def so_log(b1, h1, h2):
    def t1(s):
        kq = re.findall(r"(?m)^ĐỘT BIẾN (.+): (ĐỎ đúng|LỌT)\r?$", s)
        return kq, {k for k, v in kq if v == "LỌT"} | set(re.findall(r"(?m)^(ĐỎ: .*?|ĐỘT BIẾN .*: mong .*?)\r?$", s))
    loi = [f"(a) T1 {n}: không ID, cụt, hay có BỎ QUA" for n, s in (("nền", b1), ("ứng viên", h1))
           if not t1(s)[0] or not re.search(r"(?m)^TỔNG: ", s) or re.search(r"(?m)^\s*BỎ QUA", s)]
    if moi := t1(h1)[1] - t1(b1)[1]:
        loi.append(f"(b) T1 đỏ mới: {sorted(moi)}")
    id2 = re.findall(r"(?m)^(CA|DOT BIEN) (\w+): (\w+)\r?$", h2)
    if sorted(x[:2] for x in id2) != sorted([("CA", x) for x in CA] + [("DOT BIEN", x) for x in DB]):
        loi.append("(a) T2 thiếu, thừa hay lặp ID")
    if do := [x[1] for x in id2 if x[2] != {"CA": "DAT", "DOT BIEN": "GIET"}[x[0]]]:
        loi.append(f"(b) T2 đỏ: {do}")
    return loi
def windows():
    if sys.argv[2] != "--tu-kiem":
        return so_log(*(pathlib.Path(x).read_text(encoding="utf-8", errors="replace") for x in sys.argv[2:5]))
    x1, x2 = "ĐỘT BIẾN p: ĐỎ đúng\nĐỘT BIẾN q: LỌT\nTỔNG: ĐỎ\n", "".join([f"CA {x}: DAT\n" for x in CA] + [f"DOT BIEN {x}: GIET\n" for x in DB])
    thu = [("đỏ sẵn ở nền", x1, x1, x2, 0), ("thiếu một ID", x1, x1, x2.split("\n", 1)[1], 1), ("lặp ID", x1, x1, x2 + "CA rbmo_lint: DAT\n", 1), ("có BỎ QUA", x1, "BỎ QUA r\n" + x1, x2, 1),
           ("đỏ mới ở T1", x1.replace("LỌT", "ĐỎ đúng"), x1, x2, 1), ("log cụt", x1, x1[:-9], x2, 1), ("đột biến sống ở T2", x1, x1, x2.replace("GIET", "SONG", 1), 1)]
    print(f"{len(thu)} ca tự kiểm")
    return [f"tự kiểm: {n}" for n, b, h, k, mong in thu if bool(so_log(b, h, k)) != bool(mong)]
LOI = {"ten": ten, "khung": khung, "khu": khu, "tai-lieu": tai_lieu, "spec": spec, "windows": windows}[sys.argv[1]]()
print("\n".join(LOI) if LOI else "DAT")
sys.exit(1 if LOI else 0)
```

tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
---
kieu: dac_ta_packet
packet: KIEM-DONG-WP-GATE-B
packet_id: kiem-dong-wp-gate-b
revision: 1
packet_issue: 1911
review_class: sensitive
continuation_base: c423f998134f896196a5a0606337c65df45194d0
windows: required
trang_thai: nhap
---

# kiem-dong-wp-gate-b r1 — workflow đo lại Issue packet vừa đóng và mở lại khi chưa đủ điều kiện đóng WP

> **A1** (#1878) và **A2** (#1879) đã land: `ops/kiem_dong_wp_gate.py` chỉ đọc, chạy tay, in một quyết định. **B** (packet này) cho nó chạy tự động
> khi một Issue bị đóng. Packet áp `ADR-0060` mà ra `DO` hay `KHONG_DO_DUOC` thì workflow mở lại Issue và đăng một comment nêu mốc thiếu; `DAT` thì
> không ghi gì. B **chạm E5**: chủ kho duyệt băm đặc tả này trước khi cấp lease.

**`nguon_cap_viec`:** https://github.com/ducthangho/tra-luat/issues/1911, lát B của #1864. Quyết định còn hiệu lực từ #1864: G2 (Q1–Q8 theo khuyến nghị)
`issuecomment-8020087743`; G3 "Split into A and B" `issuecomment-8020088035`; G4 (họ Opus mức cao trở lên thi công, agy Helium review theo lớp)
`issuecomment-8020088319`. Các lần nâng trần của #1864, A1, A2 **không** mang sang (mục 7).

**Tài liệu gốc.** *Đặc tả A1*: `ops/specs/kiem-dong-wp-gate-a1-r2.md` tại `e6971a856499322a007767c85560a3567547c471`. *Đặc tả A2*: `ops/specs/kiem-dong-wp-gate-a2-r2.md`, sha256
bắt đầu `8c06f7cc`. *F04* là finding P1 của lớp `an-ninh-workflow-va-vong-lap-dong-mo` trong `ops/reviews/kiem-dong-wp-gate-spec-review-1-antigravity/VERDICT.md`. Ba tệp này và mục 4
của `ops/specs/kiem-dong-wp-gate-r3.md` tìm ở `master` trước, chưa thấy thì ở nhánh `claude/optimistic-clarke-xx75ij`; thứ định danh tệp là băm. Mã Q1.6, Q3.3, Q3.5, Q4.1, Q4.2, Q5 là
của hai đặc tả A và giữ nguyên nghĩa. Mã B0–B9 là của tệp này.

## 0. Cách chạy

- **Executor** `claude`, đường subscription, model theo G4; lệnh, env gỡ khoá API, `--permission-mode acceptEdits`, `--effort high` trở lên và Trust Folder đúng như mục 0 của đặc tả A1, với
  `--expected-head` là `continuation_base` ở trên.
- **Hai tệp executor bị chặn ghi:** tệp 1 (`.github/**`) và tệp 4 (`.claude/**`) của mục 3. Executor ghi chúng thành **một tệp vá ngoài cây** và chạy bộ test trong một bản sao tạm của
  kho đã áp bản vá. Phiên điều phối áp tay bằng `git apply`, so sha256 hai tệp với bản trong bản sao tạm, rồi chạy lại N1–N18 trên cây thật trước khi commit.
- **Reviewer** `google_antigravity`, họ `gemini`, model theo G4, qua `launcher.py run`. Sandbox của nó có thể không có mạng, nên phiên điều phối đưa sẵn mirror đủ `refs/heads/*` và
  `refs/tags/luu-tru/*` cùng readback JSON thô của các Issue ở mục 6.1.
- **Nhánh.** Đặc tả và lease ở nhánh `ops/` riêng; lease ghim đặc tả bằng `spec_ref` (`ADR-0063`) và chép khối `nang_tran` của mục 7. Mã rẽ từ `continuation_base`.

## 1. Phép đo nền

**H** = `c423f998134f896196a5a0606337c65df45194d0` (merge PR #1908, tree `700c6d6971eb7de73b04494be0b9775d1060e466`, giờ committer 02:11:25Z 25-12-2026): `continuation_base`. Mọi số đo lúc 02:30Z–02:45Z
25-12-2026. **L** = tập ref cục bộ của clone soạn: 1.051 tag `luu-tru/*`, hai nhánh `origin`, cộng H làm `refs/heads/master`: 1.054 ref, 1.157 blob lease. L **thiếu** phần lớn nhánh của máy chủ,
nên các số nguồn L là cận dưới. Packet soạn cấm dùng GitHub, nên không số nào ở đây lấy từ API.

| đo cái gì | cách đo | kết quả | nguồn |
|---|---|---|---|
| blob nền | `git rev-parse H:<tệp>` | `ops/kiem_dong_wp_gate.py` `38e8fe04` · `ops/kiem_dong_wp_gate_test.py` `a180e6aa` · `.claude/dev/packet_loop.py` `115a47f6` · `.claude/dev/ci_dang_ky_test.py` `f94d0edb` · `ADR-0060` `cd611290` · PROTOCOL `325ddb47` | H |
| bộ test của bộ thu | `python3 ops/kiem_dong_wp_gate_test.py` | rc 0, 77 s; `CA: 40/40 dat`, `DOT BIEN: 304/304 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (9 dot bien)`, `TONG: DAT` | H |
| mã lý do bộ thu phát được | quét chữ `Do("…")`, `KhongDoDuoc("…")` và `ma_ly_do="…"` | **19** mã: 4 của `DO`, 15 của `KHONG_DO_DUOC` | H |
| workflow trong kho | đọc YAML 15 tệp `.github/workflows/*.yml` | **0** tệp nghe `issues`; 3 tệp có `issues: write` (`canh-do-lien-tiep`, `canh-tuoi-audit`, `ops-publish-lease`); 11 tệp có `concurrency` | H |
| tự động hoá đóng Issue | `rg` chữ `"state": "closed"` trong `ops/*.py`, bỏ tệp test | `ops/canh_do_lien_tiep.py` đóng Issue cảnh báo của chính nó, bằng `GITHUB_TOKEN`; `ops/don_rac.py` chỉ đóng PR | H |
| Issue có lease vai `executor`, `operator` hay vắng `role` | `_quet` và `doc_noi` của bộ thu trên L | **290** Issue; thêm 3 Issue (#213 #214 #728) chỉ có vai khác | L |
| trong 290 Issue ấy, packet áp `ADR-0060` theo luật B3 | giờ muộn nhất của `leased_at_utc`, `lease_expires_at_utc` so với mốc land `ADR-0062` | **99** áp · **191** không áp · 0 Issue không đọc được giờ nào. Chỉ dùng `leased_at_utc` thì sót 6 Issue (#1166 #1170 #1302 #1303 #1308 #1309) | L |
| ba Issue mà blob `411191c2` nhắc số | luật B3 | #355, #484, #972 đều có lease thật và đều **không áp** | L |
| thời gian quét một Issue | `_quet` rồi `_cua_ai` cho 16 Issue | 0,86–1,21 s mỗi Issue | L |
| mốc land `ADR-0062` | `git log --first-parent -m --diff-filter=A` trên tệp ADR | `1f0941e9bba1d1d517eda4174167b81963c06bd5` (PR #1186), giờ committer 2026-11-04T15:36:23+07:00 = **2026-11-04T08:36:23Z** | H |
| ba OID đầu tệp (`ADR-0055`, `0053`, `0060`) | `cat-file -e <L>:<tệp>` · `cat-file -e <L>^1:<tệp>` · `<L>` trong `rev-list --first-parent H` | cả ba: 0 · 128 · có. Kho không nông | H |
| sáu vị trí cổng của §20 | `rg -c 'ADR-0060\|dieu_kien_merge'` từng tệp | `packet_loop.py` **10** dòng (`ADR-0060` M11 còn ghi 9), năm tệp kia 0 | H |
| dòng cũ trong tài liệu | đếm sau khi gộp khoảng trắng | "D1–D4 và D2b": 1 ở `ADR-0060`, 1 ở PROTOCOL, dù cổng đã có `D5` từ `92e97dcb` | H |
| comment của bot làm bộ thu đọc nhầm | bản mẫu trong bộ nhớ: đưa thân comment do `github-actions[bot]` đăng vào `thu_m8`, `thu_don_rac`, `thu_mien` | thân thô có rào `yaml` mang ba khoá M8 ⇒ **được nhận là M8 thật**; thân thô có rào `json` hỏng ⇒ `khoi_hong`; cùng chữ ấy qua hàm khử của B8 ⇒ 0 khối rào, 0 M8, 0 biên nhận, 0 `canh_bao` | H |
| văn phạm lời miễn của B5 | bản mẫu, 13 dòng | nhận đúng 2 (dòng đúng, dòng đúng với CRLF), bác 11 | H |
| lớp review | `lease_publish._tinh_lop_tu_write_set` trên bảy đường dẫn mục 3 | `sensitive`, cả bộ và từng tệp | H |
| người giữ write set | `python3 ops/lease_publish.py ai-dang-giu --root . docs/PROTOCOL_DA_PHIEN.md` | **`KHONG_DO_DUOC`**, rc 12: clone thiếu nhánh của máy chủ. Đo lại cho cả bảy đường dẫn lúc cấp lease | L |
| `actionlint` trên nền | — | **`KHONG_DO_DUOC`**: phiên soạn không được phép chạy lệnh ấy. Khung YAML của B1 mới qua PyYAML, chưa qua `actionlint`; N19 đo | — |
| số Issue bị đóng mỗi tháng, phút Actions B sẽ tốn | — | **`KHONG_DO_DUOC`** (cần API). N25 đo thời gian một lượt | — |

**Kích thước.** `git diff --numstat <M>^1 <M>` tại merge land: #1670 `canh_do_lien_tiep` 989 dòng (workflow 26, mã 230, test 732, `MOI` 1); #1589 `danh_gia_gate` 939 (mã 237, test 701, `MOI` 1); A1 1.549; A2
486. Dự toán của B, dòng thêm: tệp 1 65–75; tệp 2 250–290; tệp 3 640–760; tệp 4 1; tệp 5 22–30; tệp 6 2–3. Tổng tệp 1–6: **980–1.159** ⇒ vượt `ADR-0053` ở cả số tệp lẫn số dòng, xem mục 7.

## 2. Quyết định

### B0 Bất biến

1. Chưa có **chứng cứ dương** rằng Issue là packet áp `ADR-0060` thì không ghi gì lên nó. Không đo được cũng là chưa có chứng cứ: lượt chạy đỏ, Issue giữ nguyên.
2. Với packet áp, chỉ ba thứ cho Issue đóng yên: `DAT`, hủy hợp lệ, lời miễn của chủ kho (B5). Mọi thứ khác, kể cả bộ thu hỏng, là mở lại, trong trần của B7.
3. Workflow chỉ có hai phép ghi: mở lại Issue N, và đăng một comment lên Issue N. Nó không đóng Issue, không sửa trường khác, không đụng Issue khác, không ghi kho.
4. Workflow đo theo **trạng thái lúc chạy**, không theo nội dung sự kiện. Chạy lại một lượt cũ, hay mất một lượt giữa hàng đợi, không cho kết quả khác.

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
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.sha }}
          fetch-depth: 0
          persist-credentials: false
      - uses: actions/setup-python@v5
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
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.sha }}
          persist-credentials: false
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
- **Mã chạy.** Với sự kiện `issues`, GitHub lấy định nghĩa từ nhánh mặc định. Với gọi tay, bước đầu đỏ khi ref không phải nhánh mặc định, trước khi checkout. Hai job cùng checkout `github.sha`, không
  theo tên nhánh, nên không chạy hai bản khác nhau. Còn hở: người có quyền ghi kho sửa được chính tệp YAML trên nhánh của họ rồi gọi tay. Chỗ ấy ruleset mới đóng được, B không khai là đã đóng.
- **Biểu thức.** Không `run` nào chứa biểu thức Actions. Không biểu thức nào đọc tiêu đề, thân Issue, nhãn hay tên người. Số Issue đi qua `env` rồi được kiểm ở B2.
- **Công tắc.** Sự kiện `issues` chỉ ghi thật khi biến kho `KIEM_DONG_WP_AP_DUNG` bằng `1`; chưa đặt biến thì chạy khô. Gọi tay mặc định khô. Cùng nếp với `ops-don-rac-lich.yml`; lý do ở mục 6.1.

### B2 Đọc Issue

`thu` nhận `SO_ISSUE` khớp trọn `[1-9][0-9]{0,8}` (chữ số ASCII) và `GITHUB_REPOSITORY` bằng đúng `ducthangho/tra-luat`; sai ⇒ mã 2, không lời gọi mạng nào. Rồi GET `/repos/ducthangho/tra-luat/issues/N`: gốc API là hằng
trong mã, không theo chuyển hướng, 30 s mỗi lần, 5xx hay hết giờ thử tối đa 3 lần, phản hồi phải có đầu `X-GitHub-Request-Id`. Phải đủ: object, `type(number) is int` bằng N, không có khoá
`pull_request`, `html_url` bằng đúng `https://github.com/ducthangho/tra-luat/issues/N`. Sai vế nào (gồm PR, Issue đã chuyển kho trả 301, Issue đã xoá trả 404 hay 410) ⇒ `khong_doc_duoc_issue`, mã 1.
`state` khác `closed` ⇒ `khong_can`, mã 0.

### B3 Issue này có phải packet áp `ADR-0060` không

`thu` tự quét, không suy từ mã lý do của bộ thu, vì bộ thu có thể dừng trước bước tìm lease. Trước khi quét: `git fetch --prune` đúng hai refspec trong hằng `CHUA_REF` của bộ thu. Tập ref là `refs/remotes/origin/*` (trừ
`HEAD`) và `refs/tags/luu-tru/*` cục bộ; đọc blob bằng `_quet`, phân loại bằng `_cua_ai` của bộ thu. Gọi `V` là các blob loại `N` có `role` vắng, `executor` hay `operator` (Q3.5).

| kết quả quét | kết luận | việc | mã |
|---|---|---|---:|
| fetch, git hay `_quet` lỗi sau 3 lượt | `khong_quet_duoc` | không ghi | 1 |
| `V` rỗng, không blob loại `hong` | `khong_phai_packet` | không ghi | 0 |
| `V` rỗng, có blob loại `hong` | `nghi_packet` | không ghi | 1 |
| `V` khác rỗng, không giờ nào đọc được | `khong_ro_moc` | không ghi | 1 |
| `V` khác rỗng, giờ muộn nhất < mốc | `khong_ap` | không ghi | 0 |
| `V` khác rỗng, giờ muộn nhất ≥ mốc | **packet áp** | đi tiếp B4 | — |

*Giờ* là mọi `leased_at_utc`, `lease_expires_at_utc` của `V` khớp `YYYY-MM-DDTHH:MM:SSZ`. *Mốc* là hằng `MOC_ADR0062 = "2026-11-04T08:36:23Z"` (mục 1). Theo `ADR-0062` N1, packet chưa merge lúc ấy thì chịu
`ADR-0060`; lease còn hạn sau mốc là dấu của packet như vậy. Không dùng nhãn hay tiêu đề Issue (`INV-23`). Bỏ luật mốc thì 191 Issue cũ ở mục 1, đóng lúc nào cũng bị mở lại vì không có M8.

### B4 Gọi bộ thu, và nghĩa của mã thoát

Mỗi lượt đo: `git fetch --prune` như B3; `<python> -B ops/kiem_dong_wp_gate.py --lay --issue N --readback <dir mới>`; rồi `… --issue N --readback <dir> --root <kho>`, không `--lease`. Gọi bằng danh sách đối số, không qua
shell. Hạn 180 s cho `--lay`, 420 s cho chế độ quyết định (dùng `_chay` của bộ thu để diệt cả nhóm). Stdout, stderr của bộ thu vào tệp.

| lệnh | mã | đầu ra | hiểu là |
|---|---:|---|---|
| `--lay` | 0 | stdout rỗng | đọc tiếp |
| `--lay` | 10 | stdout rỗng | đo lại; hết lượt ⇒ `KHONG_DO_DUOC` `readback_hong` |
| quyết định | 0 | JSON `DAT` | `DAT` |
| quyết định | 12 | JSON `DO` | `DO`, giữ `ma_ly_do`, `thieu` |
| quyết định | 10 | JSON `KHONG_DO_DUOC` | `ref_lech`, `git_loi`, `cong_khong_do_duoc` ⇒ đo lại, hết lượt thì giữ mã ấy; mã khác ⇒ giữ ngay |
| cả hai | 2 | stdout rỗng | `KHONG_DO_DUOC` `bo_thu_hong`: đối số do chính B dựng, nên mã 2 là lỗi của B. Không đo lại |
| cả hai | mã khác, quá hạn, `--lay` có stdout, JSON không đúng khuôn | — | `KHONG_DO_DUOC` `bo_thu_hong` |

*JSON đúng khuôn*: đúng một dòng, đọc được bằng `doc_json`, đúng tập khoá `KHOA_RA`, `schema` bằng `kiem_dong_wp_gate.v1`, `type(issue) is int` bằng N, `quyet_dinh` khớp mã thoát theo `MA_THOAT`, `ma_ly_do` là `null` khi và chỉ khi
`DAT`, không thì thuộc 19 mã. Không tin mã 0 một mình. Chỉ ba mã ở hàng 10 và `--lay` mã 10 được đo lại. Tối đa **3** lượt đo, cách nhau 20 s, không bắt đầu lượt mới sau giây thứ 480; đo lại là để vượt một lần push chen giữa `fetch` và `ls-remote`.

### B5 Hủy và miễn

Chỉ xét khi B4 không ra `DAT` và `<dir>` đọc được bằng `doc_readback`; không đọc được thì coi như không hủy, không miễn.

- **Hủy hợp lệ** khi đủ ba vế: `state_reason` là `not_planned` hay `duplicate`; `closed_by.login` bằng đúng `ducthangho`; và Issue không có khối nào mà `_khoi_m8` nhận là khối M8, của tác giả Q4.1, kể cả khối
  hỏng. Đây là đường đóng Issue của packet bị hủy hay tách theo `ADR-0069` Q3. Có M8 thì packet đã khai land, nên *not planned* không thay được `DAT`.
- **Lời miễn** khi có comment của `ducthangho` trên Issue N mang một dòng khớp trọn `mien_buoc: #N mo_lai_wp — <lý do>`. Dòng tách và che như Q4.6: ngoài rào, ngoài comment HTML, không chữ đứng trước trên cùng dòng, dấu
  `—`, số đúng N; lý do khác rỗng và không phải chữ giữ chỗ trong `<…>`. Dòng sai thì không miễn gì.
- Lời miễn này là lối ra cho mọi ca bộ thu không bao giờ ra `DAT` được: K1 đã được miễn mà bộ thu vẫn báo `dieu_kien_merge_sai` (đặc tả A1 mục 11 giao B xử), lease cuối có neo, `lease_mo_ho`, ref đã dọn làm `D2b` đỏ.
  Comment của B8 nêu đúng dòng phải viết.
- Mọi phiên agent đăng comment và đóng Issue bằng danh tính `ducthangho`, nên hai vế về tác giả chặn được người khác và bot, **không** phân biệt chủ kho với agent. Agent ghi hộ theo `ADR-0067`.

### B6 Quyết định của `thu`

`DAT` ⇒ mã 0, không việc ghi, **không** comment xác nhận: bản ghi M8 là điểm cuối (`ADR-0060` M8), kết quả nằm ở tóm tắt của lượt chạy. Hủy ⇒ `huy`, mã 0. Miễn ⇒ `mien`, mã 0. Còn lại ⇒ *cần mở lại*:

- `AP_DUNG` đúng bằng chữ `true` ⇒ ghi `can_ghi=true` và `viec=<JSON>` vào `GITHUB_OUTPUT`, mã 0. Mọi giá trị khác ⇒ chạy khô: `can_ghi=false`, tóm tắt ghi `CHẠY KHÔ: sẽ mở lại` kèm mã lý do; mã 0, riêng `bo_thu_hong` mã 1.
- `viec` là một dòng JSON ASCII, tập khoá đóng `kiem_dong_wp_viec.v1`: `schema`, `issue`, `closed_at`, `nguoi_dong`, `quyet_dinh`, `ma`, `thieu` (tối đa 20 dòng đã khử), `thieu_con` (số dòng bỏ bớt), `lease_id`, `merge_commit`, `m8_url`.
- Mọi nhánh khác ghi `can_ghi=false`. Job `thu` hỏng thì job `ghi` không chạy.

### B7 Phép ghi và trần chống lặp

`ghi` chạy đúng thứ tự này; `goi_ghi` là chỗ duy nhất gửi phương thức khác GET, và chỉ nhận đúng hai cặp dựng từ N: `PATCH /repos/ducthangho/tra-luat/issues/N` với thân `{"state": "open"}`, và `POST …/issues/N/comments`.

1. Kiểm lại `VIEC` từ đầu: tập khoá, kiểu, `issue` bằng `SO_ISSUE`, `ma` thuộc 19 mã cộng `bo_thu_hong`, từng dòng `thieu` **bằng chính nó sau khi khử**. Sai ⇒ mã 2, không lời gọi mạng nào.
2. GET Issue như B2. `state` khác `closed`, hay `closed_at` khác `viec.closed_at` ⇒ `da_doi`, mã 0, không ghi: lần đóng mới có lượt chạy riêng.
3. **Đếm** từ `GET …/issues/N/events` (mọi trang, tối đa 100): số sự kiện `reopened` của `github-actions[bot]` có `created_at` trong 24 giờ trước lúc chạy. Không đọc đủ ⇒ mã 1, không ghi. Đã có từ **3** trở lên ⇒ `cham_tran`,
   mã 1, không ghi **gì cả**, kể cả comment. Đếm sự kiện chứ không đếm comment của mình, vì comment xoá sửa được.
4. PATCH một lần, không thử lại, rồi GET đọc lại. `state` không phải `open` ⇒ mã 1, không comment. PATCH báo lỗi mà đọc lại thấy `open` thì đi tiếp.
5. POST comment một lần, không thử lại; đòi 201 và `id` là số nguyên dương. Hỏng ⇒ mã 1; lần mở lại vẫn được đếm.
6. `ma` là `bo_thu_hong` ⇒ mã 1 dù đã ghi xong, vì chính B hỏng. Còn lại mã 0.

Vì sao không lặp vô hạn: workflow không nghe `reopened`; việc mở lại bằng `GITHUB_TOKEN` không sinh lượt chạy mới; nên mỗi vòng cần một bên khác đóng lại, và bên ấy bị chặn ở 3 lần mỗi 24 giờ. Sau trần, Issue **ở trạng thái đóng
mà chưa đạt**, chỉ còn lượt chạy đỏ. Đó là cái giá đã chọn: chặn vòng lặp quan trọng hơn giữ Issue mở. Comment lần thứ ba nói trước điều ấy. `concurrency` theo số Issue giữ cho hai lượt của một Issue không đếm chồng.

### B8 Comment

- Khuôn cố định, không rào mã, không liên kết theo tên nhánh. Gồm: quyết định và mã; lần mở lại `k/3`; người đóng và giờ đóng; `lease_id`, `merge_commit`, URL M8 khi có; các dòng *mốc thiếu*, mỗi dòng thụt bốn dấu cách; câu *làm tiếp* theo mã; ba
  câu cố định: cách đo lại, hủy bằng *not planned*, dòng miễn; URL lượt chạy.
- **Hàm khử** áp cho mọi chuỗi không phải hằng của B, theo danh sách **cho phép**: NFC; giữ chữ, dấu kết hợp, số (Unicode loại L, M, N) và các ký tự `.,:;()=/+-_#%—…` cùng dấu cách; mọi khoảng trắng khác thành dấu cách; ký tự còn lại thành `?`.
  Chèn dấu cách sau `/blob` và `/tree`, vì `ADR-0070` D5 mục 8 giữ lại nhánh nào có URL theo tên. Cắt 300 ký tự. Khử hai lần bằng khử một lần.
- `merge_commit` khớp 40 hex; `m8_url` khớp trọn mẫu URL comment của Issue N; `nguoi_dong` khớp mẫu login và đặt trong mã nội dòng; sai thì bỏ dòng ấy.
- Hệ quả phải giữ, vì bộ thu tin tác giả `github-actions[bot]` (Q4.1): đưa comment này vào chính bộ thu thì ra 0 M8, 0 biên nhận, 0 khối hỏng, 0 `canh_bao`. Ngoài ra comment không có `@`, không dòng nào mở đầu bằng `/`, không
  chứa dấu bỏ-qua-CI nào, dài không quá 8.000 ký tự.
- Câu *làm tiếp* lấy từ bảng `HUONG_DAN` trong mã, khoá là đúng 19 mã của bộ thu cộng `bo_thu_hong`. Bốn nhóm: `cong_do` (bổ sung từng mốc thiếu) · `khong_co_m8`, `khoi_hong` (đăng bản ghi mới đúng khuôn; nhắc ca PR tự đóng Issue bằng từ
  khoá) · lease và đặc tả (chạy tay bộ thu với `--lease`, dán kết quả, rồi lời miễn) · lỗi đo (đóng lại để đo lại; lặp lại thì mở Issue lỗi).

### B9 Token, log, đầu ra

- Token chỉ ở `GH_TOKEN`. Xác thực git đi qua `GIT_CONFIG_COUNT`, `GIT_CONFIG_KEY_0`, `GIT_CONFIG_VALUE_0` đặt trong env của tiến trình con, như `ops-don-rac-lich.yml`; bộ thu và cổng thừa hưởng env ấy nên `git ls-remote` của `so_ref` và D5 chạy được
  trên kho riêng. Token và dạng base64 của nó không vào URL, đối số, `.git/config`, log, `GITHUB_OUTPUT`, tóm tắt hay comment.
- Log của B: mỗi dòng mở đầu `kdwg: `, phần sau đã khử. Không chép thô stderr của bộ thu, vì runner hiểu dòng mở đầu `::` là lệnh. Dòng `::error::` duy nhất là hằng của B kèm mã lý do. Ngoại lệ bất ngờ ⇒ chỉ tên lớp, mã 1.
- `GITHUB_OUTPUT` nhận đúng hai dòng. Tóm tắt: một dòng cho mỗi lượt, gồm số Issue, kết luận, mã lý do, chế độ khô hay thật.

## 3. `write_set`

1. `.github/workflows/ops-kiem-dong-wp.yml` (mới; **executor bị chặn ghi, phiên điều phối áp tay**)
2. `ops/kiem_dong_wp_mo_lai.py` (mới)
3. `ops/kiem_dong_wp_mo_lai_test.py` (mới)
4. `.claude/dev/ci_dang_ky_test.py` (một mục `MOI`; **executor bị chặn ghi, phiên điều phối áp tay**)
5. `docs/adr/0060-dieu-kien-merge-va-moc-ready.md`
6. `docs/PROTOCOL_DA_PHIEN.md`
7. `ops/specs/kiem-dong-wp-gate-b-r1.md` (tệp này; chỉ lượt soạn đặc tả ghi, ở nhánh `ops/`; executor không sửa)

Tệp 2 tách khỏi YAML vì ba lý do: executor ghi được nó; đột biến chạy được trên mọi nền mà không cần bash; và phần áp tay chỉ còn khung ngắn. Tệp 4 là bắt buộc: `ci_dang_ky_test.py` đỏ khi có tệp test chưa đăng ký.

## 4. `ngoai_pham_vi`

- `ops/kiem_dong_wp_gate.py` và test của nó: B chỉ gọi và dùng lại hàm, không sửa; bộ thu giữ tính chỉ đọc. Vì vậy K1 đã miễn đi qua lời miễn của B5, không qua một luật mới trong bộ thu.
- `.claude/dev/packet_loop.py`, `ops/lease_publish.py`, `.claude/skills/**`. Dòng §20 của `ADR-0070` ("0 cổng lúc land") và câu §4 về ai đọc `lease_until` cũng đã cũ; không thuộc B.
- Đo lại các Issue đã đóng trước khi B land; quét theo lịch để bắt sự kiện GitHub bỏ sót; tự đóng Issue khi `DAT`; ruleset cho `.github/workflows/**`.
- Tự đặt biến kho `KIEM_DONG_WP_AP_DUNG`: cần quyền quản trị kho, là việc của chủ kho (mục 8).

## 5. `muc_tieu` (mục k chiếu vào tệp k của mục 3)

1. `.github/workflows/ops-kiem-dong-wp.yml`: đúng khung B1.
2. `ops/kiem_dong_wp_mo_lai.py`: hai lệnh con `thu`, `ghi` theo B2–B9; import `ops/kiem_dong_wp_gate.py` như mô-đun; lệnh `ghi` chạy được khi máy không có PyYAML.
3. `ops/kiem_dong_wp_mo_lai_test.py`: mười tám ca N1–N18 và 131 đột biến ở mục 6; kho git tạm có remote bare, máy chủ HTTP giả **giữ trạng thái** (Issue, sự kiện, comment, nhật ký), bộ thu giả ghi nhật ký. Không cờ ⇒ stdout bốn dòng như
   bộ test của bộ thu; `--chi-tiet` ⇒ mỗi ID một dòng. Chỉ dùng Python, không bash, không ca riêng nền.
4. `.claude/dev/ci_dang_ky_test.py`: dòng `MOI` cho tệp 3, cùng mẫu `\A…\Z` với dòng của `ops/kiem_dong_wp_gate_test.py`.
5. `docs/adr/0060-dieu-kien-merge-va-moc-ready.md`: năm chỗ sửa ở mục 5.1.
6. `docs/PROTOCOL_DA_PHIEN.md`: hai chỗ sửa ở mục 5.1.
7. `ops/specs/kiem-dong-wp-gate-b-r1.md`: hợp đồng đóng băng; `spec_hash` của lease là sha256 của tệp này.

### 5.1 Chữ của ADR và PROTOCOL

`ADR-0060`, mục *Cưỡng chế — M11* và *Quyền miễn của chủ kho*:

- (a) "**1 cổng** (packet C, #1106):" thành "**1 cổng dòng lệnh và 1 workflow.** Cổng dòng lệnh (packet C, #1106):"; "D1–D4 và D2b" thành "D1–D5 và D2b".
- (b) "đủ sáu vị trí cổng" thành "đủ tám vị trí cổng"; bảng thêm hai dòng cho tệp 1 và tệp 2; mọi số trong bảng đo lại tại H của ứng viên.
- (c) "Ngoài hai lệnh ấy, ADR là kỷ luật" thành "Ngoài hai lệnh và workflow ấy, ADR là kỷ luật".
- (d) Thêm nguyên đoạn dưới đây ngay sau bảng:

  > **Workflow đóng WP** (packet `kiem-dong-wp-gate-b`, #1911): `.github/workflows/ops-kiem-dong-wp.yml` chạy khi một Issue của kho bị đóng, hoặc khi gọi tay. Nó dùng bộ thu `ops/kiem_dong_wp_gate.py` và
  > `ops/kiem_dong_wp_mo_lai.py`. Issue của packet áp ADR này mà không ra `DAT` thì workflow mở lại Issue và đăng một comment nêu mốc thiếu, tối đa 3 lần mỗi Issue trong 24 giờ; quá số ấy thì lượt chạy đỏ, không ghi gì, và
  > Issue vẫn đóng. Issue không có lease `executor` hay `operator`, và packet mà mọi lease đã hết hạn trước khi `ADR-0062` land, thì workflow không đụng tới. Packet bị hủy hay tách, chưa có bản ghi M8: chủ kho đóng Issue với lý do *not
  > planned*. Miễn: chủ kho đăng dòng `mien_buoc: #<Issue> mo_lai_wp — <lý do>` trên chính Issue. Workflow chỉ ghi khi biến kho `KIEM_DONG_WP_AP_DUNG` bằng `1`; chưa đặt thì nó chỉ đo và in kết quả. Nó không đóng Issue, không
  > cấp quyền, và không thay lần chạy `kiem-dong-wp` trước khi đóng WP.

- (e) Gạch *Bước thủ tục*: "không cổng nào đọc;" thành "không cổng nào đọc, trừ `mo_lai_wp` mà workflow của M11 đọc;", và thêm `mo_lai_wp` vào danh sách tên gợi ý.

PROTOCOL §20:

- (a) ô cuối của dòng `ADR-0060`: "`kiem-dong-wp` (D1–D4 và D2b)" thành "`kiem-dong-wp` (D1–D5 và D2b); `.github/workflows/ops-kiem-dong-wp.yml` mở lại Issue packet đóng khi chưa `DAT`, chỉ ghi khi biến kho `KIEM_DONG_WP_AP_DUNG` bằng `1`".
- (b) định nghĩa "`0 cổng`": danh sách tệp cổng thêm `ops/kiem_dong_wp_mo_lai.py` và `ops-kiem-dong-wp.yml`.

## 6. `nghiem_thu`

N1–N18 là ca trong tệp 3. Mỗi đột biến chạy riêng ca cùng hàng, trên bản sao tạm, và phải làm đúng ca ấy đỏ bằng `TinHieuChotCa`; vế mà đột biến làm lọt ngoại lệ thì khai trước tên lớp. `Y_…` sửa văn bản YAML chuẩn, `M_…` sửa tệp 2. Vế "không
ghi" luôn kiểm **nhật ký máy chủ** có 0 phương thức khác GET, không chỉ kiểm mã thoát; vế "mở lại" kiểm trạng thái Issue trên máy chủ giả.

| # | ca và các vế | luật | đỏ khi (đột biến) |
|---|---|---|---|
| N1 | `rbmo_hinh_yaml`: tệp 1 bằng khung B1 chép làm hằng của test: tập khoá đóng, khoá trùng bị bác, so cả kiểu (`false` khác `"false"`), thứ tự bước; vế đỏ nêu đúng đường dẫn khoá lệch | B1 | `Y_types_thanh_closed` (`issues: [closed]`) · `Y_nghe_reopened` · `Y_bo_if_kho` · `Y_bo_chot_ref` · `Y_chot_ref_sau_checkout` · `Y_checkout_ten_nhanh` · `Y_bo_persist` · `Y_quyen_tep_ghi` · `Y_job_doc_co_quyen_ghi` · `Y_job_ghi_them_contents` · `Y_bo_concurrency` · `Y_huy_giua_chung` · `Y_nhom_chung_moi_issue` · `Y_bo_timeout` · `Y_ap_dung_mac_dinh_that` · `Y_bo_bien_kho` · `Y_ghi_bo_dieu_kien` · `Y_pyyaml_troi` · `Y_action_la` · `Y_pip_o_job_ghi` |
| N2 | `rbmo_day_yaml`: lấy `run` và `env` **từ chính tệp 1**, tính `env` bằng bảng biểu thức đóng (biểu thức lạ ⇒ đỏ), tách `run` bằng `shlex`, gọi `main()` với đúng argv và env ấy: sự kiện `issues` có biến kho ⇒ `can_ghi=true`; không biến ⇒ `false`; gọi tay với `ap_dung` sai, đúng ⇒ `false`, `true`; `viec` đi sang job `ghi` ⇒ Issue mở lại. Không `run` nào chứa biểu thức. Env mà tệp 2 đọc bằng tập khai ở YAML cộng danh sách biến mặc định của runner | B1, B6 | `Y_noi_suy_trong_run` · `Y_doi_ten_env` · `M_doc_env_la` |
| N3 | `rbmo_doi_so`: `SO_ISSUE` là `123; echo pwn`, `0`, `01`, `+1`, ` 12`, `１２`, rỗng, mười chữ số; kho là `ducthangho/khac`, rỗng ⇒ mã 2, 0 lời gọi mạng, 0 lần gọi bộ thu | B2 | `M_so_ep_int` · `M_so_khop_dau` · `M_bo_kiem_kho` |
| N4 | `rbmo_doc_issue`: PR; `html_url` của kho khác; `number` khác, là `true` (N = 1); 301 trỏ Issue kho khác; 404; 410; 500 ba lần; thiếu đầu GitHub ⇒ mã 1, không ghi; 500 rồi 200 ⇒ đi tiếp; Issue đang mở ⇒ mã 0, không quét | B2 | `M_nhan_pr` · `M_bo_kiem_url` · `M_bo_kiem_so` · `M_theo_chuyen_huong` · `M_bo_thu_lai_get` · `M_bo_dau_github` · `M_bo_kiem_dang_mo` |
| N5 | `rbmo_la_packet`: không lease (Issue Mission, sổ, bản tin); chỉ có lease của Issue `10N`; chỉ có lease `reviewer` ⇒ `khong_phai_packet`; lease chỉ ở tag `luu-tru` ⇒ packet; `operator` ⇒ packet; chỉ có blob hỏng nhắc N ⇒ `nghi_packet`, mã 1; nhánh đã xoá trên máy chủ mà chưa prune mang lease ⇒ `khong_phai_packet`; fetch lỗi ba lần ⇒ `khong_quet_duoc`, mã 1. Mọi vế không phải packet: 0 lần gọi bộ thu | B0.1, B3 | `M_moi_issue_la_packet` · `M_nhan_vai_reviewer` · `M_bo_vai_operator` · `M_bo_tag_luu_tru` · `M_blob_hong_la_packet` · `M_blob_hong_im_lang` · `M_bo_fetch_truoc_quet` · `M_quet_loi_la_khong_packet` |
| N6 | `rbmo_ap`: cấp sau mốc; cấp trước mốc, hạn sau mốc (hình #1166); vắng `leased_at_utc`, hạn sau mốc (hình #1309); giờ đúng bằng mốc ⇒ áp; mọi giờ trước mốc (hình #227) ⇒ `khong_ap`; hai lease, một trước một sau ⇒ áp; không giờ nào đọc được ⇒ `khong_ro_moc`, mã 1. Hằng `MOC_ADR0062` đúng chữ ở B3 | B3 | `M_bo_moc` · `M_chi_leased_at` · `M_moc_ngat` · `M_moc_lay_som_nhat` · `M_khong_gio_la_cu` · `M_doi_moc` |
| N7 | `rbmo_bo_thu`, bộ thu giả: từng hàng của bảng B4; mã 0 với JSON `DO`; mã 12 với JSON `DAT`; JSON của Issue khác; thiếu khoá; hai dòng; mã lý do lạ; mã 1, mã 2 ⇒ `bo_thu_hong`; mã 2 ⇒ đúng một lượt đo; `ref_lech` rồi `DAT` ⇒ `DAT`, và có `fetch` giữa hai lượt; `ref_lech` mãi ⇒ đúng 3 lượt; `cong_do` ⇒ một lượt; `--lay` ra 10 ba lần ⇒ `readback_hong`; bộ thu treo (tiêm hạn 2 s) ⇒ `bo_thu_hong`; argv đúng từng chữ, không `--lease` | B4 | `M_tin_ma_0` · `M_bo_so_ma_voi_json` · `M_bo_kiem_issue_json` · `M_bo_kiem_khoa_json` · `M_nhan_hai_dong` · `M_nhan_ma_la` · `M_ma_2_la_dat` · `M_ma_2_do_lai` · `M_ma_10_la_dat` · `M_khong_do_lai` · `M_do_lai_mai` · `M_do_lai_ca_do` · `M_bo_fetch_giua_luot` · `M_lay_hong_im_lang` · `M_bo_han_bo_thu` |
| N8 | `rbmo_quyet`: `DAT` ⇒ `can_ghi=false`, 0 comment; từng mã trong 19 mã, và `bo_thu_hong`, ⇒ `can_ghi=true`; `AP_DUNG` là `false`, rỗng, `True`, `1`, vắng ⇒ `can_ghi=false`, tóm tắt có `CHẠY KHÔ: sẽ mở lại` kèm mã | B0.2, B6 | `M_dat_van_ghi` · `M_do_bo_qua` · `M_khong_do_duoc_bo_qua` · `M_bo_thu_hong_bo_qua` · `M_ap_dung_long` · `M_kho_im_lang` |
| N9 | `rbmo_huy`: `not_planned`, `duplicate` do `ducthangho`, không M8 ⇒ `huy`; do người khác; do `github-actions[bot]`; `closed_by` là `null`; `completed`; `state_reason` là `null`; có M8 hợp lệ; có M8 hỏng; readback không đọc được ⇒ cần mở lại; M8 do tác giả lạ ⇒ vẫn `huy` | B5 | `M_huy_moi_nguoi` · `M_huy_null_la_chu_kho` · `M_huy_moi_ly_do` · `M_huy_bo_duplicate` · `M_huy_bo_kiem_m8` · `M_huy_bo_qua_m8_hong` · `M_huy_khi_mu` |
| N10 | `rbmo_mien`: dòng đúng, cả với CRLF ⇒ `mien`; số khác, số dài hơn, trong rào, trong trích dẫn, trong comment HTML, sau một comment HTML trên cùng dòng, dấu `-`, thiếu lý do, bước khác, chữ giữ chỗ, neo SHA, comment của người khác, của bot ⇒ cần mở lại; `dieu_kien_merge_sai` kèm dòng đúng ⇒ `mien` | B5 | `M_mien_moi_tac_gia` · `M_mien_bo_kiem_so` · `M_mien_trong_rao` · `M_mien_chu_truoc` · `M_mien_gach_ngan` · `M_mien_ly_do_rong` · `M_mien_buoc_bat_ky` · `M_mien_nhan_giu_cho` · `M_bo_mien` |
| N11 | `rbmo_ghi`: sau `ghi`: Issue N mở, nhật ký ghi **đúng** một PATCH thân `{"state": "open"}` rồi một POST, cả hai trên N, Issue khác nguyên vẹn; Issue đã mở, hay `closed_at` khác ⇒ 0 ghi, mã 0; PATCH 403 ⇒ mã 1, 0 comment; PATCH 200 mà đọc lại vẫn đóng ⇒ mã 1, 0 comment; PATCH 502 mà đã mở ⇒ vẫn comment; POST 500 ⇒ đúng một POST, mã 1; `bo_thu_hong` ⇒ ghi đủ, mã 1; gọi thẳng `goi_ghi` với N+1, với PATCH `labels`, với DELETE ⇒ ném, 0 lời gọi | B0.3, B7 | `M_bo_patch` · `M_bo_post` · `M_comment_truoc` · `M_patch_them_truong` · `M_bo_so_closed_at` · `M_bo_doc_lai` · `M_loi_patch_la_xong` · `M_thu_lai_post` · `M_noi_duong_ghi` · `M_noi_phuong_thuc` · `M_bo_thu_hong_xanh` |
| N12 | `rbmo_tran`: 0, 2 lần trong 24 giờ ⇒ ghi, comment có `1/3`, `3/3`; 3 lần ⇒ 0 ghi, mã 1; 3 lần mà một lần cách 25 giờ ⇒ ghi; lần mở lại của người không tính; lần thứ ba nằm ở trang 2 ⇒ vẫn chặn; đọc sự kiện hỏng ⇒ 0 ghi, mã 1; xoá mọi comment của bot ⇒ vẫn đếm đủ. **Mô phỏng vòng lặp:** một bên đóng lại ngay sau mỗi lần mở, 10 vòng `thu` + `ghi` ⇒ tổng cộng 3 PATCH và 3 POST | B7.3 | `M_bo_tran` · `M_tran_lech_mot` · `M_dem_ca_nguoi` · `M_bo_cua_so_24h` · `M_chi_trang_dau` · `M_dem_hong_la_0` · `M_dem_comment` · `M_cham_tran_van_comment` |
| N13 | `rbmo_viec`: `VIEC` rỗng, không phải JSON, thừa khoá, thiếu khoá, `issue` khác `SO_ISSUE`, mã lạ, `quyet_dinh` là `DAT`, dòng `thieu` có `@` hay xuống dòng, 21 dòng ⇒ mã 2, 0 lời gọi mạng | B7.1 | `M_tin_viec` · `M_bo_so_issue_viec` · `M_bo_kiem_ma_viec` · `M_bo_kiem_thieu_viec` · `M_bo_tran_thieu_viec` |
| N14 | `rbmo_than`: dòng `THIẾU` mang `@codex review`, `/land apply …`, rào `yaml` có ba khoá M8, rào `json` có `don_rac.v1`, `mien_cong:`, `mien_buoc:`, comment HTML, U+2028, U+202E, `＠`, dấu nháy ngược, URL `/blob/<nhánh>/`, từng dấu bỏ-qua-CI. Vế dương: mọi dòng thiếu có mặt ở dạng đã khử, đúng thứ tự, đúng số dòng còn lại; tiếng Việt có dấu giữ nguyên. Vế âm: đúng các hệ quả ở B8, đo bằng **hàm thật** `thu_m8`, `thu_don_rac`, `thu_mien` của bộ thu và luật miễn của B5; khử hai lần bằng khử một lần | B8 | `M_bo_khu` · `M_khu_danh_sach_cam` · `M_bo_nfc` · `M_bo_tach_blob` · `M_than_trong_rao` · `M_bo_thut_dong` · `M_mat_dong_thieu` · `M_bo_so_con_lai` · `M_bo_tran_dai` · `M_bo_cau_mien` · `M_tin_m8_url` |
| N15 | `rbmo_bi_mat`: token và base64 của nó vắng trong stdout, stderr, `GITHUB_OUTPUT`, tóm tắt, comment, argv của mọi tiến trình con, `.git/config`; tiến trình git và bộ thu nhận đủ ba biến `GIT_CONFIG_*`; stderr của bộ thu có `::error::x`, `::add-mask::x` ⇒ không dòng log nào mở đầu `::` ngoài hằng của B; `GITHUB_OUTPUT` đúng hai dòng khi `thieu` chứa xuống dòng; ngoại lệ tiêm có token trong thông điệp ⇒ chỉ in tên lớp | B9 | `M_in_token` · `M_token_vao_url` · `M_bo_xac_thuc_git` · `M_chep_stderr_tho` · `M_output_khong_json` · `M_in_thong_diep_ngoai_le` |
| N16 | `rbmo_tap_ma`: tập khoá `HUONG_DAN` bằng tập mã quét được từ mã nguồn `ops/kiem_dong_wp_gate.py` cộng `bo_thu_hong`; phép quét ra đúng 19 mã; `ghi` chạy được khi `import yaml` ném lỗi | B8, mục 5.2 | `M_thieu_huong_dan` · `M_thua_huong_dan` · `M_ghi_can_yaml` |
| N17 | `rbmo_dau_cuoi`: **bộ thu thật** (bọc mỏng chỉ để đổi gốc API) trên kho git tạm: packet có lease, không M8 ⇒ `khong_co_m8` ⇒ Issue mở lại, comment có mã ấy; chạy lại sau khi bot đã comment ⇒ vẫn `khong_co_m8`; thêm lời miễn rồi đóng ⇒ Issue đóng yên | B3–B8 | `M_sai_root_bo_thu` · `M_dir_readback_cu` |
| N18 | `rbmo_dang_ky`: mẫu của tệp 3 trong `MOI` nhận chuỗi xanh, bác chuỗi có `FAIL` xen trước, `17/18`, `0/0`, `TONG: DO`, rác nối sau, rỗng. Cả bộ: `python ops/kiem_dong_wp_mo_lai_test.py` rc 0, stderr rỗng, bốn dòng, `CA: 18/18 dat`, `DOT BIEN: 131/131 bi giet dung ly do`, tập tên bằng đúng 131 tên ở N1–N18; tự kiểm phân hạng có `ImportError`, `AttributeError` bọc lại, tín hiệu của ca khác ⇒ `HONG` | mục 5.3, 5.4 | `MOI_mot_dong` · ca đỏ · đột biến sống · thiếu hay thừa một tên |
| N19 | `actionlint` có `shellcheck` trên tệp 1: rc 0, 0 finding; trên mọi workflow: không finding nào mới so với nền. `python ops/lease_publish_test.py` và `python .claude/dev/ci_dang_ky_test.py` rc 0 trên CI (hai bộ này quét mọi workflow: ghim PyYAML, dấu bỏ-qua-CI, `actionlint`) | B1 | `Y_types_thanh_closed` làm `actionlint` đỏ · đổi ghim PyYAML ở tệp 1 làm `lease_publish_test.py` đỏ |
| N20 | Tài liệu, đo sau khi gộp khoảng trắng trong từng đoạn. Dương: đoạn (d) có mặt đúng 1 lần, đủ chữ; "D1–D5 và D2b" 1 lần ở mỗi tệp; hai dòng mới trong bảng M11; hai tên mới trong định nghĩa "`0 cổng`"; số của từng dòng bảng M11 bằng `rg -c` tại H. Âm: "D1–D4 và D2b", "đủ sáu vị trí cổng", "Ngoài hai lệnh ấy" 0 lần. `packet_loop.py adr-song --root .` và `doctrine-scan --root .` rc 0 | mục 5.1 | đổi `3 lần` thành `5 lần` trong đoạn (d) · bỏ một dòng bảng · ngắt dòng lại thì vẫn xanh |
| N21 | Tệp 1 và tệp 2 chỉ nhắc ADR trong tập {`ADR-0060`, `ADR-0062`}, nên thêm hai vị trí cổng không làm sai dòng "0 cổng" nào của §20 | mục 5.1 | nhắc thêm một ADR ở tệp 2 |
| N22 | Windows M3 `required` theo mục 6.2. **Ai đo: phiên điều phối** trên ASUS | `ADR-0060` M3 | thiếu một vế (a), (b), (c) của M3 |
| N23 | `full_mutant_audit` (`ADR-0060` M9, K7): `ci-dot-bien-du.yml` `success` đúng head, mọi job của đúng `run_id`, `run_attempt` `success` | K7 | run hay job đỏ, thiếu, bị bỏ |
| N24 | sha256 của tệp 7 tại `spec_ref` bằng `spec_hash` của lease; `packet_loop._spec_merge` nhận nó với `kiem-dong-wp-gate-b`, revision 1; mục 3 và mục 5 cùng bảy mục; mã không đụng tệp 7; khối `nang_tran` trong lease bằng khối ở mục 7 | `ADR-0053`, `ADR-0063` | sửa một byte đặc tả · đổi revision · sửa một trường `nang_tran` |
| N25, N26 | Đo sau land theo mục 6.1. **Ai đo: phiên điều phối** | B1–B9 | một hàng của 6.1 lệch |

### 6.1 Đo sau land

GitHub chỉ chạy sự kiện `issues` và chỉ cho gọi tay khi tệp workflow đã ở nhánh mặc định, nên hai bước này **chưa đo được** trước land. Chúng là lý do của công tắc ở B1: tệp land mà biến chưa đặt thì mọi Issue đóng trong lúc ấy chỉ được đo khô.

**N25, chạy khô, biến chưa đặt.** Gọi tay với `ap_dung` để mặc định; mỗi lượt kiểm Issue không đổi (`state`, số comment, `updated_at` trước và sau).

| Issue | mong đợi | dữ kiện quyết định |
|---|---|---|
| #1852 | `DAT` | hàng #1852 ở mục 6.1 của đặc tả A2; bộ thu chạy tay cùng lúc phải ra cùng quyết định |
| một packet cũ đã đóng, lease hết hạn trước mốc | `khong_ap` | phiên điều phối chọn từ 191 Issue của mục 1 và ghi số |
| một Issue đã đóng, không lease | `khong_phai_packet` | như trên |
| số của một PR | `khong_doc_duoc_issue`, lượt chạy đỏ | — |
| #1852, gọi từ một nhánh khác `master` | đỏ ở bước đầu, không checkout | — |

Ghi thêm thời gian từng job và phút tính tiền. Đóng một Issue không phải packet ⇒ có đúng một lượt `issues`, xanh, không job `ghi`.

**N26, sau khi chủ kho đặt biến.** Đọc lại giá trị biến từ log của một lượt chạy. Rồi dùng chính #1911: đóng nó **trước khi** đăng M8 ⇒ trong 10 phút Issue mở lại, có một comment `khong_co_m8`, sự kiện `reopened` mang login đúng
`github-actions[bot]`, và lần mở lại ấy không sinh lượt chạy nào. Sau đó đăng M8, dọn hai đợt, đóng #1911 ⇒ `DAT`, Issue đóng yên, không comment mới. Login khác thì trần B7 đếm sai: tắt biến ngay và mở revision mới.

### 6.2 Cặp lượt Windows của N22

Kịch bản ở ngoài cây, một lần gọi, `git worktree add --detach` cho nền `continuation_base` rồi ứng viên H; ở mỗi cây chạy T1 `python .claude/dev/ci_dang_ky_test.py` với `CI_DANG_KY_SU_KIEN`, `CI_DANG_KY_GOC` đã gỡ khỏi env, và T2
`python ops/kiem_dong_wp_mo_lai_test.py --chi-tiet` (`py -3` nếu không có `python`, cùng tên cho cả hai lượt). ID như mục 6.2 của đặc tả A1. **Xanh** khi: (a) mỗi lượt có log, rc và danh sách ID kèm kết quả, 0 `skipped`, 0 `not_run`, ứng viên có đủ ID của N18;
(b) tập ID đỏ của ứng viên nằm trong tập của nền; (c) ca đỏ thuộc write set ⇒ E2. T2 không có ở nền: ghi `tep_khong_co_o_nen`.

**Chạy thử trên nền H:** N1–N18 "chưa làm" vì tệp 1–3 chưa có; N20 phần dương ra 0, phần âm ra 1 (ADR) và 1 (PROTOCOL) cho "D1–D4 và D2b"; `adr-song`, `doctrine-scan` rc 0; N24 đo được ngay trên tệp này trừ vế lease.

## 7. `nang_tran`

```yaml
nang_tran:
  ai_nang: ducthangho   # CHƯA DUYỆT. Chỉ có hiệu lực khi chủ kho duyệt băm r1 này kèm đúng khối này
  can_cu: >-
    Dự toán numstat ở mục 1: tệp 1–6 cần 980–1.159 dòng thêm; packet cùng dạng là 939 và 989 dòng. Bảy tệp vì hai tài liệu, một dòng đăng ký test và đặc tả nằm cạnh ba tệp mã.
    Tách workflow khỏi mã quyết định thì nửa đầu land một workflow không làm gì, nửa sau vẫn quá 450 dòng vì phần test không chia được.
  tran_cu: 6 tệp / 450 dòng thêm (ADR-0053)
  tran_moi: 7 tệp / 1.740 dòng thêm, trong đó tệp 1–6 ≤ 1.250 dòng và tệp 7 ≤ 490 dòng
```

Đo `git diff --numstat <continuation_base>...H` trước review mã; tệp 1–6 quá 1.250 dòng ⇒ dừng trước review, không cắt ca hay đột biến để lọt trần. Chủ kho không duyệt khối này ⇒ không cấp lease (E2).

## 8. `luat_dung`

- PROTOCOL §12; `ADR-0069` Q2–Q4; `ADR-0060` M5; `ADR-0053`. r1 là revision đặc tả đầu tiên của `kiem-dong-wp-gate-b`.
- **E5** duyệt băm đặc tả này kèm khối `nang_tran` mục 7 (mang theo: băm, verdict approve, bảng numstat, mục 9). Không có uỷ quyền nào thay được bước này.
- **E2** cấp lease: `NGUOI_CO_THAM_QUYEN` còn đòi chủ kho (mang theo: `ai-dang-giu` cho bảy đường dẫn, băm).
- **E5** human audit tại K4 và duyệt merge M7 neo đúng SHA H; packet chạm E5 không đi đường audit uỷ quyền hay tự merge (mang theo: H, tree, băm, verdict, kết quả `kiem-merge`, N19–N23).
- **E2** đặt biến kho `KIEM_DONG_WP_AP_DUNG` bằng `1`, sau khi N25 đạt (mang theo: bảng kết quả N25, cách tắt là xoá biến).
- **E2** Windows ASUS offline quá hạn báo của `ADR-0060` M3, hoặc ca đỏ trong write set (mang theo: log hai lượt, tập ID đỏ).
- **E2** không chạy được `full_mutant_audit`, hoặc model của G4 không có trên đường subscription (mang theo: run id và lỗi, hay đầu ra lệnh liệt kê model).
- **E1** bế tắc sau `xet_lai_cach_lam` (mang theo: gốc rễ, phương án đã thử, đề xuất).

## 9. `pham_vi_e`

**Chạm E5.** B thêm một workflow tự quyết trạng thái Issue bằng quyền `issues: write`, sửa mục cưỡng chế và mục quyền miễn của `ADR-0060`, và đặt ra ai được hủy, ai được miễn (`ducthangho`). Không ai được **thêm** quyền: B không cấp lease, không duyệt merge,
không đổi `NGUOI_CO_THAM_QUYEN`. Thứ mới là một cổng nói *không* với việc đóng Issue. **Không chạm E4:** mở lại Issue và comment đều hoàn tác được, trong kho; tắt cả workflow bằng cách xoá một biến.

## 10. `hinh_dang_ke_thua`

- `an-ninh-workflow-va-vong-lap-dong-mo`: **1 lần** ở #1864 (`dac_ta` lượt 1, F04, P1), giữ nguyên slug. Chưa tới ngưỡng hai lần của `ADR-0069` Q3. Mục 12 liệt kê hết đường vào của lớp.
- Sáu lớp đã có từ hai lần trở lên ở #1864 tính là đã có **đúng hai** lần khi vào B, gặp lại thì lần kế tiếp là lần thứ ba và cần mục sổ `xet_lai_cach_lam`: `sai-luat-hieu-luc-adr0062`, `tim-lease-va-ref-mu-sau-don-rac-d4`,
  `trich-m8-don-rac-va-mien-cong-khong-kha-thi`, `write-set-tran-adr0053-va-tham-quyen-e5`, `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6`, `so-do-nen-troi-va-sai-so-l1-l5`.
- Một lần, giữ slug: `hop-dong-cli-readback-va-goi-cong-chua-khep` (#1864); `duong-dan-khong-tuong-thich-windows`, `ro-token-env-tien-trinh-con-test` (review mã A1). Chốt `TEN_WIN` và `ENV_PROBE` của bộ test bộ thu áp cho tệp 3.

## 11. `chua_do_duoc`

- **Mọi thứ của GitHub ở phiên soạn này**: `master` sống, lease sống, số Issue packet còn mở, tần suất đóng Issue, Issue nào sẽ là dữ liệu của N25. Phiên điều phối đo lại mục 1 trên ref vừa fetch trước khi gửi review.
- **Ba lời khai về GitHub chưa đo tại chỗ**, chỉ dựa vào tài liệu và tiền lệ trong kho: mở lại bằng `GITHUB_TOKEN` không sinh lượt chạy; sự kiện `reopened` ấy mang login `github-actions[bot]`; `closed_by`, `state_reason` có trong phản hồi của Issue. N26 đo hai điều
  đầu, N25 điều thứ ba.
- **Sau trần thì cổng thua.** Ai đóng một Issue lần thứ tư trong 24 giờ thì Issue đóng yên dù chưa đạt; dấu vết là ba comment và một lượt chạy đỏ. Không ai được tự động báo về lượt đỏ ấy.
- **Hỏng trước khi biết là packet** (runner chết, cài PyYAML lỗi, fetch lỗi ba lần, GitHub bỏ sót sự kiện): Issue vẫn đóng, nhiều nhất là có lượt chạy đỏ. Chữa bằng gọi tay.
- **Issue packet chưa từng có lease** thì B không nhận ra. Packet khai `ADR-0060` theo M10 trong bốn ngày trước khi `ADR-0062` land mà mọi lease đã hết hạn thì B coi là không áp.
- **Issue packet cũ đã đóng đúng, mở ra rồi đóng lại**, có thể bị mở lại vì ref nó dẫn đã dọn (`D2b`). Lối ra là lời miễn.
- **Hủy bằng *not planned* cho packet đã merge mà chưa đăng M8** lọt qua B5. Lần đóng ấy mang tên người đóng, và chỉ người đọc Issue mới thấy.
- `actionlint` trên khung B1; thời gian T1, T2 trên Windows; `ai-dang-giu`; model của G4 lúc chạy.

## 12. Quét lớp `an-ninh-workflow-va-vong-lap-dong-mo`: đường vào, luật, ca khoá

Liệt kê trước khi viết luật. **F04 (k)** là biểu hiện thứ k của finding ấy; **A1** là mục 11 của đặc tả A1; **mới** là đường phiên soạn này tự tìm.

| nhóm | đường vào | nguồn | luật | ca khoá |
|---|---|---|---|---|
| kích hoạt | `issues: [closed]` sai cú pháp | F04 (3) | B1 | N1, N19 |
| | nghe thêm `reopened` thành vòng tự kích | mới | B1 | N1 |
| | gọi tay từ nhánh chưa review | F04 (2) | B1, còn hở phần sửa YAML | N1, N25 |
| | hai job checkout hai bản của nhánh mặc định | mới | B1 | N1 |
| | fork hay kho khác | mới | B1, B2 | N1, N3 |
| | action lạ, phiên bản gói trôi | F04 (4) | B1 | N1, N19 |
| đầu vào | số Issue mang lệnh shell, số 0, chữ số toàn khổ | F04 (2) | B1, B2 | N3 |
| | dữ liệu người dùng nội suy vào `run` | F04 (4) | B1 | N2 |
| | số của PR | F04 (2) | B2 | N4 |
| | Issue đã chuyển sang kho khác: 301 dẫn phép ghi đi nơi khác | mới | B2, B7 | N4, N11 |
| | sự kiện cũ, Issue đã được mở lại hay đóng lần khác | F04 (1) | B0.4, B7.2 | N4, N11 |
| phạm vi | Issue Mission, sổ, bản tin, cảnh báo | F04 (1) | B3 | N5 |
| | packet land trước `ADR-0062` (191 Issue trên L) | mới | B3 | N6 |
| | Issue hủy, tách, trùng | F04 (1) | B5 | N9 |
| | người khác đóng *not planned*, hay đóng thế khi đã có M8 | F04 (1) | B5 | N9 |
| | K1 đã miễn mà bộ thu vẫn `DO`; lease cuối không bao giờ đọc được | A1 | B5 | N10 |
| | lease hỏng của Issue khác nhắc số N | mới | B3 | N5 |
| vòng lặp | bên dùng PAT đóng lại liên tục | F04 (1) | B7.3 | N12 |
| | xoá comment để đặt lại bộ đếm | mới | B7.3 | N12 |
| | comment lúc chạm trần tự nó thành spam | mới | B7.3 | N12 |
| | hai lượt cùng Issue chạy chồng | F04 (4) | B1, B7.2 | N1, N11 |
| | thử lại POST sinh hai comment | mới | B7.5 | N11 |
| quyền | token ghi có mặt khi đọc dữ liệu lạ, khi `DAT` | mới | B1 | N1, N8 |
| | token ghi được Issue khác | mới | B7, giới hạn khai ở B1 | N11 |
| | token nằm lại trong `.git/config`; D5 thiếu xác thực trên kho riêng | F04 (4) | B1, B9 | N1, N15 |
| | token lọt qua log, output, tóm tắt, thông điệp ngoại lệ | mới | B9 | N15 |
| nội dung ra | `@mention`, `@codex review`, `/land`, `/packet` | F04 (5) | B8 | N14 |
| | comment của bot được bộ thu tin như M8, biên nhận, hay làm `khoi_hong` | mới | B8 | N14, N17 |
| | dấu bỏ-qua-CI chép từ dòng thiếu | mới | B8 | N14, N19 |
| | URL theo tên nhánh chặn việc dọn nhánh | mới | B8 | N14 |
| | lệnh `::` của runner, chèn dòng vào `GITHUB_OUTPUT` | mới | B9 | N15 |
| | `viec` méo giữa hai job | mới | B7.1 | N13 |
| | comment quá dài | F04 (5) | B8 | N14 |
| kết quả đo | mã 2, 10, 12, mã lạ, JSON không khớp mã | mới | B4 | N7 |
| | push chen giữa làm `ref_lech` | mới | B4 | N7 |
| | bộ thu treo | F04 (4) | B1, B4 | N1, N7 |
| | bộ thu thêm mã lý do mà B không biết | mới | B8 | N16 |
| vận hành | bật ghi thật trước khi đo trên GitHub | F04 (2) | B1, 6.1 | N2, N25 |
| | quên bật, tài liệu vẫn khai là có cổng | mới | mục 5.1 (d), B6 | N8, N20, N26 |

Sáu đột biến F04 đòi: (i) `Y_types_thanh_closed` · (ii) `M_nhan_pr` · (iii) `Y_checkout_ten_nhanh`, `Y_bo_chot_ref` · (iv) `Y_ap_dung_mac_dinh_that` · (v) `M_bo_khu`, `M_khu_danh_sach_cam` · (vi) `M_huy_moi_nguoi`. Khác F04 ở hai điểm, có lý do: checkout ghim
`github.sha` thay cho tên nhánh mặc định; nhận packet bằng lease, không bằng nhãn hay thân Issue.

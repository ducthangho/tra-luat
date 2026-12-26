tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
---
kieu: dac_ta_packet
packet: KIEM-DONG-WP-GATE-A1
packet_id: kiem-dong-wp-gate-a1
revision: 2
thay_the_revision: 1   # sha256 a7db553209394bc6f3aad0f45a469d11945831b1862c5c3d87d85809e0190add (agy, lượt 1 REQUEST_CHANGES, 1 lớp P2)
packet_issue: 1878
review_class: sensitive
continuation_base: 77408e2547f1bec84a1e60bcb70f5f7a5da02ab4
windows: required
trang_thai: nhap
---

# kiem-dong-wp-gate-a1 r2 — bộ thu đầu vào và quyết định cho `kiem-dong-wp`, lease nhận qua đối số

> **A1** (packet này): đọc readback của một Issue, nhận lease qua `--lease`, đọc đặc tả, M8, `don_rac.v1` và lời miễn, gọi
> `kiem-dong-wp` của `master`, in một quyết định JSON. CLI chạy tay, không gọi API ghi. **A2** (#1879, mở sau khi A1 land):
> tự tìm lease rồi cắm vào mối nối QL.4. **Lát B**: workflow `issues: closed` (E5). r2 vá lớp `trich-m8-…` và mọi ghi chú P3 của review
> lượt 1 (mục 13); phạm vi A1, A2 không đổi.

**`nguon_cap_viec`:** https://github.com/ducthangho/tra-luat/issues/1878, tách từ #1864 theo `ADR-0069` Q3 mục 2. Mục sổ tách, trích
lựa chọn của chủ kho "Split A1 and A2": https://github.com/ducthangho/tra-luat/issues/1864#issuecomment-8024265232. Quyết định còn hiệu
lực từ #1864: G2 (Q1–Q8 theo khuyến nghị) `issuecomment-8020087743`; G4 (executor họ Opus mức cao trở lên, reviewer agy
Helium, review theo lớp) `issuecomment-8020088319`. Lần nâng trần G5 `issuecomment-8020115394` **không** mang sang (mục 7).

## 0. Cách chạy

- **Executor** `claude`, đường subscription, model theo G4. Trước lượt, trong đúng env: `claude --setting-sources "" auth
  status --json` ⇒ `loggedIn: true`, `apiProvider: "firstParty"`. Lệnh: `python3 .claude/dev/launcher.py run --workspace <clone>
  --expected-repo ducthangho/tra-luat --expected-root-commit 394e93468fc8d84ec20938e6df8fb7ab72b2cc37 --expected-head
  <continuation_base> --prompt-file <p> --expected-prompt-sha256 <h> --run-root <r> --name <n> --agent claude --json -- env -u
  ANTHROPIC_API_KEY -u ANTHROPIC_AUTH_TOKEN -u TL_ANTHROPIC_API_KEY -u TL_MASTER_KEY -u GEMINI_API_KEY -u GOOGLE_API_KEY -u
  TL_GEMINI_API_KEY claude -p <prompt> --model <model G4> --effort high --permission-mode acceptEdits --output-format json`. Mức
  effort được cao hơn `high`, không được thấp hơn. Trust Folder: ghi tạm `hasTrustDialogAccepted` cho đúng thư mục clone, gỡ ngay sau
  lượt. `acceptEdits` chặn ghi `.claude/**` ⇒ dòng `MOI` do executor ghi ra tệp vá ngoài cây, phiên điều phối áp tay.
- **Reviewer** `google_antigravity`, họ `gemini`, model theo G4, gọi qua `launcher.py run`. Sandbox của nó có thể không gọi được
  GitHub, nên phiên điều phối đưa sẵn readback JSON thô của các Issue ở mục 1 và 6.1 vào thư mục làm việc.
- **Nhánh.** Đặc tả và lease ở nhánh `ops/` riêng; lease ghim đặc tả bằng `spec_ref` (`ADR-0063`) và chép khối `nang_tran` của
  mục 7 đúng như `ADR-0053` đòi. Mã rẽ từ `continuation_base`, chỉ sau khi hàng *tổ tiên* của mục 1 đo lại ra rc 0.

## 1. Phép đo nền

Hàng có **(r2)** do phiên soạn r2 đo 2026-12-24T07:43–07:58Z; hàng khác chép từ r1 (07:04–07:26Z cùng ngày), r2 chưa đo lại. Nguồn:
**H1** = `77408e2547f1bec84a1e60bcb70f5f7a5da02ab4` (HEAD, `continuation_base`); **S2** = `5650b6483bfc5154e58bf6c9f961ebc4139b034e` (`master`
trên máy chủ lúc 07:49Z); **H0** = `894c130f8a26c1106e01560fc3585c847ea78cb0` (nền của r1); **M0** = `bbe8290e45bbda187cff5f11f1baa3606d5d8068`
(mốc master của r3); **S** = `d6177c913f37a143812fdd10368befe4bae08caa` (`master` lúc 07:06:11Z); **G** = REST GET của GitHub; **K** = clone
tạm đủ ref của máy chủ, xoá sau khi đo.

| đo cái gì | lệnh hay cách đo | kết quả | nguồn |
|---|---|---|---|
| blob của `packet_loop.py`, `launcher.py`, `ci_dang_ky_test.py` trong `.claude/dev/` | `git rev-parse <oid>:<tệp>` | `115a47f6…`, `29fc7836…`, `260a949c…`; H0, S, H1, S2 trùng cả ba **(r2)** | H0, S, H1, S2 |
| tổ tiên **(r2)** | `git merge-base --is-ancestor <H1> <S2>` · `git merge-base <H1> <S2>` · `git diff --name-only <M0> <H1>` | **rc 1** · `bbe8290` · 21 tệp, đều trong `ops/` ⇒ **chưa đủ điều kiện cấp lease**: `kiem-merge` K0 đòi base là tổ tiên của `origin/master` | H1, S2 |
| dòng hàm của cổng | `git grep -n -E` trên `packet_loop.py` | `_RAO_MO` 1951 · `_RAO_DONG` 1952 · `_che_khong_render` 1955 · `_cam_khoa_trung` 2436 · `_cam_hang_ngoai_json` 2447 · `_yaml_cay` 3380 · `_dong_chu_kho` 3454 · `_MIEN_RE` 3470 · `_doc_mien_cong` 3473 · `_spec_merge` 3538 · `_d5_ap` 4200 · `_d5_don_rac` 4275 · `cmd_kiem_dong_wp` 4320 | H0 |
| ba OID đầu tệp (`ADR-0055`, `0053`, `0060`) | `cat-file -e <L>:<tệp>` · `cat-file -e <L>^1:<tệp>` · `<L>` trong `rev-list --first-parent <M0>` · `--is-shallow-repository` | cả ba: 0 · 128, cha đọc được · có · `false` | M0, H0 |
| đặc tả khai `dieu_kien_merge: ADR-0060@` / tệp `.md` mức đỉnh `ops/specs/` | `git grep -l` · `git ls-tree --name-only` | **44 / 555** · **49 / 560** | M0 · H0 |
| cổng tự merge, audit uỷ quyền | `git grep -c -E 'tu_merge\|delegated_audited\|uy_quyen_thuong_truc'` trên `packet_loop.py`, `ops/lease_publish.py` | 0 dòng ⇒ cấp lease và duyệt merge vẫn của chủ kho | H0 |
| lớp review | `lease_publish._tinh_lop_tu_write_set` trên bốn đường dẫn mục 3 | `sensitive`, cả bộ và từng tệp | H0 |
| người giữ write set | `python3 ops/lease_publish.py ai-dang-giu --root . ops/kiem_dong_wp_gate.py` | **`KHONG_DO_DUOC`**, rc 12: clone soạn thiếu nhánh của máy chủ. Đo lại cho từng đường dẫn lúc cấp lease | H0 |
| `ci_dang_ky_test.py` trên nền | job `gate-registry (ubuntu-latest)` `159185326973`, run `51508557035` trên S, cùng blob với H0, Python 3.12, chạy `--chay` · tại chỗ trên H0: `python3 -B .claude/dev/ci_dang_ky_test.py`, Python 3.13 | CI: `success`, `ĐĂNG KÝ: 41/41`, dòng cuối `TỔNG: ĐẠT`, một dòng `BỎ QUA wp1460-hop-dong-lenh-kiem-dot-bien` · tại chỗ: **`KHONG_DO_DUOC`** kết luận cuối, vì bắt đầu 07:05Z mà tới 07:26Z chưa in `TỔNG`; phần đã in: `ĐĂNG KÝ: 41/41`, `LAUNCHER WINDOWS: 4/4`, `RUFF CI: 3/3` | S, H0 |
| comment thật từ 17-12 tới 24-12-2026 **(r2)** | REST `issues/comments?since=2026-12-19T00:00:00Z`, 9 trang khác rỗng | 899 comment, 743 của Issue, 156 của PR; `created_at` đúng dạng `…Z` 899/899; `user` null 0, `login` rỗng 0; 14 comment có `\r`; 383 khối rào, 1 khối không đóng. Lượt r1 (886 comment): `html_url` đúng mẫu Q1.5 ở 733/733 comment của Issue | G |
| khối có `lease_cuoi:` ở cột 0 **(r2)** | như trên, tách rào theo `_che_khong_render` | 29 khối, nhãn đều là `yaml`, ở 23 Issue; 6 Issue có hai bản M8 (#1509 #1779 #1790 #1793 #1796 #1852). Khối `8000576371` (#1846) thiếu `merge_commit` **và** ghi `packet: "#1846"`: luật r1 bỏ nó kèm `canh_bao`, không ra `khoi_hong` như N14 của r1 khai | G |
| tệp M8 đã lưu | `git grep -l '^lease_cuoi:' <H0> -- ops` rồi `_yaml_cay` | 60 / 60 đọc được và đủ `packet`, `merge_commit`, `lease_cuoi`; 0 tệp có hai khoá đầu mà thiếu `lease_cuoi` ⇒ `lease_cuoi` là dấu nhận diện M8. **(r2)** ở H1: 60 / 60 có thêm `tree_m`, ba khoá kia đều là chuỗi khác rỗng; 0 trong 949 tệp YAML mapping của `ops/` có cả `merge_commit` lẫn `tree_m` mà thiếu `lease_cuoi` ⇒ cặp ấy là dấu nhận diện thứ hai | H0, H1 |
| định danh trong lease **(r2)** | `_yaml_cay` trên mọi tệp `ops/leases/` | 303 / 303: `lease_id`, `packet_id` là chuỗi khác rỗng, không khoảng trắng ở đầu hay cuối; `packet_id` khớp trọn `[A-Za-z0-9][A-Za-z0-9_-]{0,63}` | H1 |
| khối chứa chữ `don_rac.v1` **(r2)** | như hàng *comment thật* | 37 khối nhãn `json`, 1 khối hỏng (#1790), 1 khối `dot: null` (`8000675685`, #1687, `lenh: "pr"`; `ops/don_rac.py` chỉ có `--dot` ở lệnh `nhanh`); 6 khối `yaml`: 3 là M8 nhắc tới chữ ấy, 3 **là biên nhận viết bằng YAML**: `7860041269` (#1507), `7861658264` (#1509), `8000643195` (#1846). r1 ghi cả 6 là M8, sai | G |
| cổng D5 trên ba Issue ấy **(r2)** | `_d5_ap` với merge của từng Issue; cổng chạy thật cho #1507, không biên nhận | `False` cho #1507, #1509; `True` cho #1846. #1507: rc 12, một dòng `D2b oid_khong_tren_remote` (clone chỉ có nhánh `master`), không dòng D5 ⇒ coi biên nhận YAML là hỏng vô điều kiện sẽ chặn oan packet land trước cổng | H1, G |
| luật Q4.4, Q4.5 của r2 trên bản mẫu trong bộ nhớ (không lưu) **(r2)** | mỗi ca chạy bản gốc rồi đột biến của nó | M8: 33 ca, 15 đột biến; `don_rac.v1` kèm mốc so: 45 ca, 16 đột biến; ca nào cũng đúng, đột biến nào cũng làm ca của nó đổi màu. Trên 899 comment thật: 28 M8 hợp lệ, 1 hỏng (#1846); 35 biên nhận hợp lệ, 1 bỏ (#1687), 1 hỏng (#1790), 3 sai khuôn | H1, G |
| khối hỏng thật | `issuecomment-7867554039` (#1790) | rào đóng dính sau `}` nên không đóng được khối; khối ấy **mới hơn** cả hai đợt hợp lệ ở `7864831183` | G |
| dòng `mien_cong:` | như trên, `splitlines()` trước và sau khi che rào | 8 comment M8 ở 7 Issue có trường `mien_cong:` trong khối `yaml`; miễn ngoài rào neo đúng `merge_commit` ở #1758 #1779 #1780 #1788 #1800 #1860; #1806 có miễn neo SHA khác | G |
| cổng của S, trích hai tệp ra thư mục tạm, chạy trên Issue thật | cách của Q5.1, đủ M8, lease tại `nha_lease`, hai đợt, miễn; 15 trong 23 Issue có M8, 8 Issue kia không có lease ở `nha_lease` | rc 0 ở #1687 #1806 #1807 #1852; rc 0 `CÓ MIỄN` ở #1758 #1779 #1780 #1788 #1800; rc 12 ở #1695 #1769 #1774 #1790 #1793 #1796; 0,4–2,6 s mỗi lần | S, K |
| cùng cổng trên clone **chỉ có** `master` và `luu-tru/*` | như trên | #1806, #1807 thành rc 12 `D2b oid_khong_tren_remote` ⇒ clone thiếu nhánh làm cổng đỏ oan (luật QR) | S |
| so ref | `ls-remote` và `for-each-ref` ngay sau `fetch --prune`, 07:09:07Z | 1.532 = 1.532 cặp, lệch hai chiều 0; `ls-remote` 0,6 s | K |
| đặc tả của #1758 #1779 #1780 #1788 #1790 #1800 #1806 #1807 #1852 | sha256 của `<OID trong spec_ref>:<spec_path>` | 9 / 9 khớp `spec_hash`; 0 dòng `dieu_kien_merge:` | K |
| `_doc_mien_cong` trên ca biên | gọi trực tiếp, comment giả | mẫu trong rào ⇒ `({}, True)`; dòng thật ngoài rào kèm mẫu sai trong rào ⇒ `({}, True)`; dòng đứng sau U+2028 hay trong `<!-- … -->` ⇒ vẫn nhận. **(r2)** `mien_cong:` không có gì theo sau, hay dòng đúng kèm một dòng như thế ⇒ `({}, True)`; `<!-- x --> mien_cong: <M> D5 — ok` ⇒ `({}, False)`, tức cổng không thấy dòng ấy | H0, H1 |
| mẫu `MOI` | `bang_chung_xanh` trên 15 chuỗi của N27 | 2 / 2 xanh, 13 / 13 đỏ; đổi `\A…\Z` thành `^…$` ⇒ 3 chuỗi đỏ lọt | H0 |

**Kích thước.** `git diff --numstat <L>^1 <L>` tại merge land, đo tại M0:

| packet | tệp | dòng thêm | mã + test | đột biến |
|---|---:|---:|---|---:|
| PR #1859 `kiem_lease_pr` | 2 | 386 | 90 + 296 | 19 |
| PR #930 `kiem_ho_so_land`, `kiem_nhan_hint` | 5 | 727 | 219 + 506 | chưa đếm |
| PR #1589 `danh_gia_gate` | 3 | 939 | 237 + 701 | 30 |
| PR #1670 `canh_do_lien_tiep` | 4 | 989 | 230 + 732 | 122 |

Dự toán của A1: mã 410–450 dòng (r1 cộng 20 dòng cho thứ tự lọc); test 865–965 dòng (r1 cộng 75: 44 đột biến mới mỗi cái một dòng, phần
còn lại là bảng ca), gồm 205 đột biến, 28 ca chạy theo bảng, đồ giả git, HTTP và cổng, bộ phân hạng; `MOI` 1 dòng. Tổng tệp 1–3:
**1.276–1.416**. Vượt 450 dòng của `ADR-0053` ⇒ mục 7.

## 2. Quyết định

Số Q giữ như r3. Q3 (tự tìm lease) không có ở đây. QR và QL là phần A1 cần để thay Q3.

### Q1. Lệnh và readback

- **Q1.1 Đối số.** `python ops/kiem_dong_wp_gate.py --lay --issue N --readback <dir> [--repo ducthangho/tra-luat]` hoặc
  `python ops/kiem_dong_wp_gate.py --issue N --readback <dir> --lease <OID40>:<đường dẫn> [--root .]`. `N` khớp trọn `[1-9][0-9]*`.
  `--repo` khớp trọn `[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+`, không phần nào là `.` hay `..`. Cờ của chế độ này đi với chế độ kia, cờ lạ,
  cờ viết tắt, cờ lặp, thiếu cờ ⇒ mã 2, stdout rỗng, 0 lời gọi mạng.
- **Q1.2 Bố cục `<dir>`.** `issue.json` và `comments_p001.json`, `comments_p002.json`…: byte thô của từng trang `per_page=100&page=k`,
  liên tục từ 1, trang cuối là `[]`, mọi trang trước khác rỗng. Tên bắt đầu `comments_p` (không phân biệt hoa thường) mà không khớp
  trọn `comments_p[0-9]{3}\.json` ⇒ `readback_hong`; tên khác thì bỏ qua.
- **Q1.3 JSON nghiêm**, dùng chung cho readback và `don_rac.v1`: UTF-8 không BOM; khoá trùng ở mọi tầng, `NaN`, `Infinity`, `-Infinity`,
  lồng quá sâu ⇒ hỏng (cùng luật với `_cam_khoa_trung`, `_cam_hang_ngoai_json`).
- **Q1.4 `issue.json`.** Object; `type(number) is int` và bằng N; `html_url` là chuỗi khớp trọn
  `https://github\.com/[^/\s]+/[^/\s]+/(issues|pull)/N`; sai, kể cả khi là mảng hay `html_url` rỗng ⇒ `readback_hong`. Đạt rồi mới xét: có
  khoá `pull_request` ⇒ `la_pr`.
- **Q1.5 Comment.** Mỗi phần tử là object có: `id` `type is int`, ≥ 1, không trùng trên mọi trang; `created_at` khớp
  `[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z` và là ngày giờ có thật; `html_url` bằng `html_url` của Issue + `#issuecomment-` +
  `id`; `body` là chuỗi; có khoá `user`. `user` là `null` ⇒ comment không có tác giả tin được, bỏ qua. `user` vắng, không phải object, hay
  `login` không phải chuỗi khác rỗng (`strip()` ra `""` là rỗng) ⇒ hỏng. Bất kỳ vế nào hỏng ⇒ `readback_hong` cho cả lượt, không bỏ riêng
  comment ấy.
- **Q1.6 `--lay`.** `urllib`, chỉ GET, gốc `https://api.github.com` là hằng trong mã. Token lấy từ `GITHUB_PAT`, `GH_TOKEN`, `GITHUB_TOKEN`
  theo thứ tự ấy, cắt khoảng trắng hai đầu; không có thì gọi không token. Không theo chuyển hướng; hết giờ 30 s mỗi thao tác socket;
  5xx hay hết giờ thử tối đa 3 lần; mã khác 200 ⇒ hỏng; quá 100 trang khác rỗng ⇒ hỏng. Ghi vào thư mục tạm cạnh
  `<dir>`, chạy chính bộ đọc Q1.2–Q1.5 trên đó, đạt mới đổi tên thành `<dir>`. `<dir>` đang rỗng ⇒ xoá thư mục rỗng ấy ngay trước khi
  đổi tên (Windows không đổi tên đè được); `<dir>` có mục nào, là tệp hay symlink, hoặc thư mục cha vắng ⇒ mã 2 trước mọi lời gọi
  mạng. Symlink xét bằng `os.path.islink` trước mọi phép hỏi khác, kể cả khi đích của nó vắng hay là thư mục rỗng. Hỏng ⇒ mã 10, `<dir>`
  không xuất hiện, thư mục tạm đã xoá. Bộ đọc trả `la_pr` cũng là hỏng: `--lay` trên số của một PR ⇒ mã 10, stderr có chữ `la_pr`; JSON
  `la_pr` của chế độ quyết định chỉ gặp khi `<dir>` không do `--lay` tạo. Xong ⇒ mã 0. Stdout **rỗng** ở mọi nhánh; stderr chỉ ghi mã HTTP hay
  tên lớp ngoại lệ, không ghi thông điệp ngoại lệ (thông điệp *Invalid header value* của `http.client` chứa cả token).

### QR. Mốc ref cho cổng

Cổng đọc `refs/remotes/origin/*` và `refs/tags/luu-tru/*` cục bộ (D2b, D3, D5), nên clone thiếu ref cho ra `DO` sai (đo ở mục 1). Nhánh đã xoá
trên máy chủ mà chưa prune có thể cho ra `DAT` sai, vì D2b hỏi `git branch -r --contains` (đọc mã, chưa dựng ca). Phép này không tìm lease;
A2 dùng lại `R` của nó.

- **QR.1** `git rev-parse --is-shallow-repository`: rc khác 0 ⇒ `git_loi`; rc 0 mà stdout, bỏ xuống dòng cuối, khác `false` ⇒ `kho_nong`.
- **QR.2** `R` = các cặp `(ref, oid)` của `git ls-remote origin 'refs/heads/*' 'refs/tags/luu-tru/*'`, bỏ dòng `^{}`. `C` =
  `git for-each-ref` trên `refs/remotes/origin` và `refs/tags/luu-tru`, bỏ `refs/remotes/origin/HEAD`, đổi `refs/remotes/origin/X` thành
  `refs/heads/X`. Lệnh git nào của A1 lỗi ngoài các ca luật đã nêu, hay quá 120 s ⇒ `git_loi`.
- **QR.3** `R` ≠ `C`, theo chiều nào cũng vậy ⇒ `ref_lech`; `ly_do` nêu số cặp thiếu, số cặp thừa và lệnh chữa `git fetch --prune origin
  '+refs/heads/*:refs/remotes/origin/*' '+refs/tags/luu-tru/*:refs/tags/luu-tru/*'`.
- **QR.4** `R` không có `refs/heads/master` (kể cả khi `R` rỗng) ⇒ `ref_lech`. `master_oid` là oid của ref ấy.

### QL. Lease qua đối số

- **QL.1 Cú pháp.** `<OID40>` khớp `[0-9a-f]{40}`; đường dẫn bắt đầu `ops/leases/`, đuôi `.yaml` hay `.yml`, không `\`, không ký tự điều
  khiển, không thành phần rỗng, `.` hay `..`. Sai ⇒ mã 2. Không nhận tên ref: ref trôi giữa lúc người gọi đo và lúc bộ thu đọc. Có
  ref thì người gọi chạy `git rev-parse` trước.
- **QL.2 Object.** `git cat-file -t <OID40>` là `commit`; `git --literal-pathspecs ls-tree -z <OID40> -- <đường dẫn>` trả đúng một mục
  `blob` mode `100644` hay `100755` (symlink `120000`, gitlink, cây ⇒ hỏng); byte lấy từ oid của mục ấy.
- **QL.3 Danh tính.** Đọc được bằng Q4.3 và là mapping; `type(packet_issue) is int` và bằng N; `lease_id`, `packet_id` là chuỗi `v` có
  `v == v.strip()` và khác `""`, nên `"   "` và `" wp1 "` bị bác (303 / 303 lease trong kho qua được, mục 1); `revision`, `generation`
  `type is int`, ≥ 1. Kiểu xét trên giá trị đã dựng: `1852.0`, `"1852"`, `true` bị bác; `1_852` là int 1852 nên nhận, đúng như cổng. Sai vế
  nào của QL.2, QL.3 ⇒ `lease_hong`.
- **QL.4 Mối nối A2.** Lõi nhận một hàm `tim_lease(root, so, R, nha_lease) -> "<OID40>:<đường dẫn>"`, `nha_lease` lấy từ `C[2]` của Q4.5 khi
  nó là chuỗi khớp trọn `[0-9a-f]{40}`; `C[2]` vắng, hay khoá thiếu, `null`, sai kiểu, sai dạng ⇒ `None`. `None` không phải lỗi của A1: biên
  nhận vẫn tới cổng nguyên byte, D5 đỏ nếu cổng áp. A1 truyền hàm trả nguyên đối số `--lease`. Hàm ném `KhongDoDuoc(<ma_ly_do>)` ⇒ JSON mang
  đúng mã ấy, mã thoát 10. A2 chỉ thay hàm và cho phép vắng `--lease`; nghĩa của `--lease` khi có mặt, QL.1–QL.3, thứ tự bước và mục 2.1
  không đổi.

A1 không chứng minh lease được đưa là lease cuối hay còn trên máy chủ. D4 của cổng so nó với `lease_cuoi`; người đọc thấy `lease_nguon`.

### Q2. Luật hiệu lực đặc tả (`ADR-0062` N1, `ADR-0063`)

- **Q2.1 Trường.** `spec_hash` khớp trọn `[0-9a-f]{64}` (chữ thường); `spec_path` là chuỗi khác rỗng, không `\`, không ký tự điều khiển,
  không khoảng trắng ở đầu hay cuối, và khi tách ở `/` không thành phần nào rỗng, `.` hay `..` (nên không tuyệt đối, không `//`). Sai ⇒
  `khong_doc_duoc_dac_ta`.
- **Q2.2 Đọc blob** bằng cùng hàm với QL.2. Kết quả có ba loại: có blob · commit có mà đường dẫn vắng hay sai mode · commit vắng.
- **Q2.3 Lease có khoá `spec_ref`.** Phải là chuỗi khớp trọn `refs/heads/[^\s@:\\]+@([0-9a-f]{40})` và `git check-ref-format` nhận phần trước
  `@`; sai ⇒ `DO` `spec_ref_sai`. Lease có khoá `spec_sha256_required` khác `spec_hash` ⇒ `DO` `spec_hash_lech`. Chỉ đọc tại OID ấy, không
  rơi về nguồn khác: không có blob ⇒ `khong_doc_duoc_dac_ta`; sha256 khác `spec_hash` ⇒ `DO` `spec_hash_lech`.
- **Q2.4 Lease không có `spec_ref`.** Thử `head_da_review` của M8 (chỉ khi khớp `[0-9a-f]{40}`), commit của `--lease`, rồi `master_oid`; không
  xét `spec_sha256_required`. Có nguồn khớp `spec_hash` ⇒ dùng. Không nguồn nào khớp: có nguồn mà commit vắng khỏi kho, hay không nguồn
  nào có blob ⇒ `khong_doc_duoc_dac_ta`; mọi commit đều đọc được và có ít nhất một blob ⇒ `DO` `spec_hash_lech`.
- **Q2.5 Dòng khai.** Trên byte gốc, đếm dòng (tách ở `\n`) bắt đầu `dieu_kien_merge:`. 0 dòng ⇒ ÁP. Đúng 1 dòng khớp trọn
  `dieu_kien_merge: ADR-0060@([0-9a-f]{40})` và `<L>` qua đủ ba phép với `T` = `docs/adr/0060-dieu-kien-merge-va-moc-ready.md` ⇒ ÁP: (1) `git
  cat-file -e <L>:T` rc 0; (2) `<L>^1` là commit đọc được và `git cat-file -e <L>^1:T` rc ≠ 0; (3) `<L>` thuộc `git rev-list --first-parent
  <master_oid>`. Còn lại ⇒ `DO` `dieu_kien_merge_sai`. Không có nhánh "không áp".
- **Q2.6 Không lặp lại ở đây:** grammar định danh trong đặc tả, phép so blob đặc tả tại H với `spec_ref`, và `_adr0063_landed` (`ADR-0063` land
  tại `6fc9f6d9`, 2026-11-05, đã nằm trên first-parent). Ba thứ ấy là điều kiện tiền merge của `kiem-merge` K1; K1 đạt hay được chủ kho miễn
  (như #1852) đã ghi xong trước merge, và lúc đóng WP không xét lại.

### Q4. Đọc comment

- **Q4.0 Bất biến lọc.** Một khối chỉ rời phép xét (*bỏ*, *không liên quan*) nhờ một giá trị **đúng kiểu, khác rỗng, đúng mẫu**. Trường vắng,
  `null`, `""`, toàn khoảng trắng (`strip()` ra `""`), sai kiểu hay sai mẫu không bao giờ là lý do để bỏ: khối ấy đi tới *hỏng*, và
  mọi phép so chọn khối đứng **sau** phép lọc này. Ba ngoại lệ, mỗi cái có lý do ở luật của nó: `dot: null` (Q4.5 bước 3), biên nhận *sai
  khuôn* khi chưa có biên nhận JSON cũ hơn (Q4.5), dòng `mien_cong:` hỏng (Q4.6). Đường vào của cả loạt, mỗi đường một ca và một
  đột biến: mục 13.1.
- **Q4.1 Tác giả và thứ tự.** M8 và `don_rac.v1`: `user.login` là `ducthangho` hay `github-actions[bot]`. Miễn: chỉ `ducthangho`. Thứ tự là
  bộ `(created_at, id, chi_so_khoi)`, lớn hơn là mới hơn; `chi_so_khoi` đếm mọi khối rào của comment từ 0.
- **Q4.2 Luật rào, chép từ `_che_khong_render`.** Đổi `\r\n` thành `\n` trước tiên (hàm gốc không đổi, nên rào đóng kết thúc bằng `\r` ở đó
  không đóng). Tách dòng **chỉ** ở `\n`; `\r` lẻ, `\v`, `\f`, U+0085, U+2028 không tách. Mở: ``^ {0,3}(`{3,}|~{3,})([^\n]*)$``; rào huyền mà phần
  sau chứa dấu huyền thì **không** mở; rào ngã thì phần sau tuỳ ý. Đóng: ``^ {0,3}(`{3,}|~{3,})[ \t]*$``, cùng ký tự, không ngắn hơn rào mở.
  Không đóng ⇒ khối kéo tới hết comment. Sau khi che rào mới che `<!-- … -->`, tính từ dấu mở tới dấu đóng đầu tiên; không đóng ⇒ che tới hết.
  Khối mã thụt 4 dấu cách và rào trong trích dẫn `>` là chữ thường. Khối có dòng mở nằm trong vùng `<!-- … -->` thì không phải lời khai.
  **Nhãn** là từ đầu của phần sau rào mở, tách ở dấu cách và tab, đổi ra chữ thường; các từ sau bỏ qua; không có từ nào ⇒ nhãn
  rỗng. *Nhãn dữ liệu* là `yaml`, `yml`, `json` và nhãn rỗng.
- **Q4.3 YAML nghiêm**, dùng cho M8 và lease, cùng luật với `_yaml_cay`: UTF-8, một tài liệu, không anchor hay alias, mọi khoá ở mọi tầng là
  scalar chuỗi và không trùng, timestamp giữ nguyên chuỗi, lỗi dựng giá trị hay lồng quá sâu ⇒ hỏng.
- **Q4.4 M8.** *Dấu M8* là một dòng khớp ``^[ \t]*(?:-[ \t]+)?["']?lease_cuoi["']?[ \t]*:``. Chỉ xét khối mang nhãn dữ liệu; nhãn khác mà có dấu
  M8 ⇒ chỉ `canh_bao`. *Khối M8* là khối đọc được (Q4.3) thành mapping có ở mức đỉnh khoá `lease_cuoi`, hay cả `merge_commit` lẫn `tree_m`;
  hoặc là khối không đọc được, hay đọc được mà không phải mapping, và có dấu M8. Mapping chỉ có `lease_cuoi` ở tầng trong (`8000643195`)
  thì không phải khối M8. Xét khối M8 theo thứ tự, dừng ở bước đầu khớp:
  1. là mapping, `packet` khớp trọn `[A-Za-z0-9][A-Za-z0-9_-]{0,63}` và khác `lease.packet_id` cả khi so bằng `casefold()` ⇒ **bỏ**, ghi
     `canh_bao`. Mẫu là danh sách cho phép: `""`, `"   "`, `"#1846"`, `" wp1 "` không khớp nên không bị bỏ;
  2. không đọc được · không phải mapping · nhãn `json` hay rỗng · `packet` khác đúng `lease.packet_id` (gồm vắng, `null`, rỗng, sai kiểu,
     sai mẫu, chỉ khác hoa thường) · `merge_commit` hay `lease_cuoi` vắng, rỗng hay không phải chuỗi ⇒ **hỏng**;
  3. còn lại ⇒ **hợp lệ**. `merge_commit: abc` hợp lệ ở đây; D1 của cổng sẽ đỏ.

  Lấy khối hợp lệ mới nhất. Khối hỏng mới hơn nó, hay có khối hỏng mà không có khối hợp lệ ⇒ `khoi_hong`. Không khối hợp lệ lẫn hỏng ⇒
  `khong_co_m8`. Ghi ra tệp đúng nội dung khối (dòng nối bằng `\n`), không tuần tự hoá lại.
- **Q4.5 `don_rac.v1`.** Xét mọi khối mang nhãn dữ liệu trừ khối M8, không lọc trước theo chữ `don_rac.v1`. Đọc bằng Q1.3; nhãn khác `json` mà
  không đọc được thì thử Q4.3. *Ứng viên* là một trong hai loại, mọi khối khác là **không liên quan**:
  - object có `schema` mà `strip()` ra `don_rac.v1`; hay có `schema` vắng, `null`, rỗng, không phải chuỗi, kèm ít nhất một trong ba khoá riêng
    `dot`, `ban_ghi_m8`, `nha_lease`. Object có `schema` khác rỗng mang tên khác thì không liên quan;
  - không đọc được, hay đọc được mà không phải object: nhãn `json` thì cần có chữ `don_rac.v1`; nhãn khác thì cần có chuỗi khớp
    `schema["']?[ \t]*:[ \t]*["']?don_rac\.v1`, để log lệnh nhắc tới tên ấy không thành ứng viên. Khối
    không mang nhãn dữ liệu mà có chuỗi khớp mẫu này ⇒ chỉ `canh_bao`.

  Xét ứng viên theo thứ tự, dừng ở bước đầu khớp:
  1. là object, và (`type(packet) is int`, ≥ 1, khác N; hay `che_do == "chay_kho"`) ⇒ **bỏ**;
  2. nhãn khác `json` ⇒ **sai khuôn**. Không đọc được, không phải object, `schema` khác đúng `"don_rac.v1"`, hay `che_do` khác đúng
     `"ap_dung"` ⇒ **hỏng**;
  3. khoá `dot` **có mặt** với giá trị `null`, và `packet` là `null` hay đúng N ⇒ **bỏ**: `ops/don_rac.py` ghi như vậy cho lệnh `pr`, `may` và
     cho lượt theo lịch. Khoá `dot` vắng, `""`, `0`, `false` không phải `null`;
  4. `type(packet) is int` bằng N, `type(dot) is int` ∈ {1, 2}, mã hoá UTF-8 được ⇒ **hợp lệ**; còn lại ⇒ **hỏng**.

  *Đợt của khối* hỏng hay sai khuôn là `dot` nếu đọc được và `type(dot) is int` ∈ {1, 2}; không thì là **cả hai** đợt. `C[d]` là khối hợp lệ
  mới nhất của đợt `d`. **Mốc so:** có khối hỏng `B` và một đợt `d` thuộc đợt của `B` mà `C[d]` vắng hay `B` mới hơn `C[d]` ⇒ `khoi_hong`.
  Khối hỏng cũ hơn `C[d]` của mọi đợt của nó thì bỏ qua. Khối sai khuôn `B` chỉ ra `khoi_hong` khi có `C[d]` **tồn tại** mà `B` mới hơn, với
  một đợt `d` của `B`; còn lại ghi `canh_bao` rồi đi tiếp, vì packet land trước cổng D5 có biên nhận YAML là đúng (#1507, #1509), còn packet
  mà cổng áp thì D5 đỏ do thiếu biên nhận JSON. Ghi nguyên nội dung từng khối ra `don_rac_dot1.json`, `don_rac_dot2.json` (cổng so cả thứ tự
  khoá). Không xét `ban_ghi_m8`: cổng xét, và M8 đăng lại sau khi dọn là hợp lệ (#1852).
- **Q4.6 Miễn.** `M` = `merge_commit` của M8 đã chọn, theo Q4.4 là chuỗi khác rỗng. `M` không khớp trọn `[0-9a-f]{40}` ⇒ không tìm miễn,
  không truyền cờ, vẫn gọi cổng (D1 sẽ đỏ). Với mỗi comment của `ducthangho`: che theo Q4.2, tách phần còn lại bằng `str.splitlines()` rồi
  `strip()` từng dòng, đúng như `_dong_chu_kho` (tách cả ở `\v`, `\f`, U+0085, U+2028). Dòng *neo M* khi bắt đầu `mien_cong:` và từ **ngay
  sau** `mien_cong:` (tách ở khoảng trắng) **bằng đúng** `M`; chữ `M` ở chỗ khác của dòng không tính, và không có từ nào theo sau (`split()`
  ra `[]`) thì dòng không neo, không phải lỗi. Phần đứng trước `mien_cong:` trên chính dòng ấy ở body gốc phải toàn khoảng trắng:
  `<!-- x --> mien_cong: <M> …` không neo, vì cổng không che HTML nên không thấy dòng ấy (mục 1). Lấy comment mới nhất có ít nhất một dòng
  neo M, kể cả khi phần sau của dòng sai cú pháp, để cổng bác theo `ADR-0060`. Ghi đối tượng comment ra JSON ASCII, truyền
  `--chu-kho-comment`. Không comment nào ⇒ không truyền cờ. Cổng nhận một comment, nên mọi mã D phải nằm trong cùng comment; có comment cũ
  hơn cũng neo M, hay dòng `mien_cong:` ngoài rào mà từ ngay sau vắng hay không phải 40 hex, hay có chữ đứng trước ⇒ `canh_bao` kèm
  `html_url`. Dòng hỏng chỉ ra `canh_bao` chứ không ra `khoi_hong`, vì thiếu lời miễn chỉ làm cổng chặt hơn.

### Q5. Gọi cổng và kết luận

**Thứ tự:** readback → QR → `don_rac.v1` → lease → M8 → Q2 → miễn → cổng. Bước nào ra `DO` hay `KHONG_DO_DUOC` thì dừng, không gọi cổng.

- **Q5.1 Chạy.** Một thư mục tạm chứa mọi thứ. Trích `.claude/dev/packet_loop.py`, `.claude/dev/launcher.py` bằng `git show
  <master_oid>:<tệp>`, giữ cấu trúc thư mục (`ops/gate_output_doi_chieu.py` cổng tự trích). Chạy `sys.executable -B
  <tạm>/.claude/dev/packet_loop.py kiem-dong-wp --root <kho tuyệt đối> --bien-ban <tệp M8> --lease <tệp chứa byte gốc của lease>
  [--bien-nhan-don <đợt 1>] [--bien-nhan-don <đợt 2>] [--chu-kho-comment <tệp>]`; `--lease` này là đường dẫn
  một tệp trong thư mục tạm, không phải đối số `<OID40>:<đường dẫn>` của A1. `cwd` là kho, stdin rỗng, `PYTHONUTF8=1`. Stdout và
  stderr ghi vào **tệp** trong thư mục tạm, không dùng ống: tiến trình cháu giữ ống thì lần đọc sau khi diệt sẽ treo.
- **Q5.2 Quá giờ và dọn.** Nhóm tiến trình riêng: `start_new_session=True` trên POSIX, `CREATE_NEW_PROCESS_GROUP` trên Windows. Quá **300 s** ⇒
  diệt cả cây (POSIX `killpg`; Windows `taskkill /T /F`), chờ thoát tối đa 10 s, đóng hai tệp đầu ra rồi mới xoá ⇒ `cong_qua_gio`. Thư mục
  tạm xoá trong `finally` ở mọi nhánh thoát; tiến trình không chết hay thư mục không xoá được ⇒ `canh_bao`.
- **Q5.3 Kết luận.** Tách dòng ở `\r?\n`. *Dòng THIẾU* là phần **đứng sau** tiền tố `  THIẾU  ` của một dòng stderr bắt đầu bằng tiền tố ấy;
  mọi phép so và `thieu` dùng phần đã bỏ tiền tố. rc 0, đúng **một** dòng stdout bắt đầu `ĐÓNG ĐƯỢC WP`, và dòng ấy khớp trọn `ĐÓNG ĐƯỢC WP
  <packet>( \(CÓ MIỄN: <mã>(,<mã>)*\))? — merge <M>`, với `packet`, `M` của M8 đã chọn và `<mã>` khớp `D[0-9]+b?` ⇒ `DAT`. rc 12, có dòng stderr
  bắt đầu `CHƯA ĐÓNG ĐƯỢC WP` và ít nhất một dòng THIẾU ⇒ `DO` `cong_do`, trừ ca sau. Mọi trường hợp khác ⇒ `cong_khong_ro`.
  *Cổng không đo được:* gọi `X` là các dòng `THIẾU` khớp trọn `D5 không đo được điều kiện áp cổng dọn rác (git lỗi)` hay `D5 biên nhận …:
  KHÔNG ĐO ĐƯỢC máy chủ có giữ nha_lease không (git/ls-remote lỗi)`. `X` khác rỗng, và mọi dòng `THIẾU` còn lại là `D5 thiếu biên nhận đợt 1
  hay đợt 2` trong khi cả hai đợt đã được truyền ⇒ `cong_khong_do_duoc`, không phải `DO`.
  `thieu` chép nguyên các dòng `THIẾU`, chỉ thay tiền tố đường dẫn thư mục tạm bằng `<tam>` (#1788 cho thấy cổng in đường dẫn ấy).
- **Q5.4 Đầu ra.** Stdout đúng một dòng JSON theo mục 2.1; chẩn đoán ra stderr. Mã thoát: `DAT` 0 · `DO` 12 · `KHONG_DO_DUOC` 10 · sai đối số
  2 (stdout rỗng). Ngoại lệ bất ngờ ⇒ `loi_bat_ngo`, mã 10, không traceback thay JSON.

### 2.1 Schema `kiem_dong_wp_gate.v1` (đóng: đủ mọi khoá, không thêm khoá; chưa biết thì `null`)

| khoá | kiểu | nghĩa |
|---|---|---|
| `schema` · `issue` | chuỗi · số | `kiem_dong_wp_gate.v1` · N |
| `quyet_dinh` | chuỗi | `DAT` · `DO` · `KHONG_DO_DUOC` |
| `ma_ly_do` | chuỗi / `null` | `null` khi `DAT`. `DO`: `cong_do` `dieu_kien_merge_sai` `spec_hash_lech` `spec_ref_sai`. `KHONG_DO_DUOC`: `readback_hong` `la_pr` `kho_nong` `ref_lech` `git_loi` `lease_hong` `khong_co_m8` `khoi_hong` `khong_doc_duoc_dac_ta` `cong_khong_do_duoc` `cong_khong_ro` `cong_qua_gio` `loi_bat_ngo`. **Giữ chỗ cho A2, A1 không tự phát:** `khong_thay_lease` `lease_mo_ho` |
| `ly_do` | chuỗi / `null` | một câu, không chứa token |
| `thieu` · `canh_bao` | danh sách chuỗi | theo Q5.3 · việc bị bỏ qua mà người đọc nên biết |
| `lease_nguon` · `lease_blob` · `lease_id` · `packet` | chuỗi / `null` | `<OID40>:<đường dẫn>` đã dùng · oid blob · hai trường của lease |
| `merge_commit` · `m8_url` · `mien_url` | chuỗi / `null` | của M8 và comment miễn đã chọn |
| `don_rac_url` | danh sách chuỗi | `html_url` theo thứ tự đợt 1, đợt 2 |
| `master_oid` · `gate_rc` · `dong_cong` | chuỗi / số / chuỗi, hay `null` | `dong_cong` là dòng kết luận của cổng, gồm cả `CÓ MIỄN` |

## 3. `write_set`

1. `ops/kiem_dong_wp_gate.py` (mới)
2. `ops/kiem_dong_wp_gate_test.py` (mới)
3. `.claude/dev/ci_dang_ky_test.py` (một mục `MOI`)
4. `ops/specs/kiem-dong-wp-gate-a1-r2.md` (tệp này; chỉ lượt soạn đặc tả ghi, ở nhánh `ops/`; executor không sửa)

## 4. `ngoai_pham_vi`

Chuyển sang **A2** (#1879), giữ nguyên slug:

| biểu hiện trong verdict lượt 3 | slug | A1 còn làm gì |
|---|---|---|
| `#1547`: Q3(f) trả `lease_mo_ho` còn N20 đòi khác | `tim-lease-va-ref-mu-sau-don-rac-d4`, `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | không có luật đồng hạng, không ca nào về `#1547` |
| YAML anchor/alias trong 88 blob lease của lượt quét toàn kho | `tim-lease-va-ref-mu-sau-don-rac-d4` | chỉ đọc một blob người gọi đưa; blob ấy có anchor ⇒ `lease_hong`, vì `_yaml_cay` của cổng cũng bác |
| `#1578` (blob `478c6b2c`): `_yaml_cay` ném `YAML có anchor/alias` (đo lại ở r2), nên cổng trả `RC_ARG` 2 **kể cả khi** A2 nới anchor lúc quét | `tim-lease-va-ref-mu-sau-don-rac-d4` | đưa blob ấy qua `--lease` ⇒ `lease_hong`; A2 phải chốt `ma_ly_do` cho ca này |
| `#1547`, `#1578`, `#1695` ở N20 của r3 #1864: đo `ma_ly_do` khác `lease_mo_ho` trên ref thật | như trên | không đo; A2 nhận đủ cả ba Issue |
| `R` khác rỗng mà vắng `refs/heads/master`, ở tập ref để quét lease | `tim-lease-va-ref-mu-sau-don-rac-d4`, `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | QR.4 chốt cho mốc của cổng; A2 phải có ca riêng cho lượt quét của nó |
| `ma_ly_do` khi lease vai khác thắng khoá (`#1446`) | `tim-lease-va-ref-mu-sau-don-rac-d4` | không xét `role` |
| thời gian quét toàn kho trên Windows trỏ tới N21 mà không có bước đo | `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6`, `so-do-nen-troi-va-sai-so-l1-l5` | không quét lease |

Không làm ở cả A1 lẫn A2: lát B (`.github/workflows/ops-kiem-dong-wp.yml`, quyền `issues: write`, `ADR-0060` M11, PROTOCOL §20; slug
`an-ninh-workflow-va-vong-lap-dong-mo`); sửa `.claude/dev/packet_loop.py` (chỉ chạy bản của `master`) và `ops/lease_publish.py`; chữa các Issue cũ
có biên nhận dạng văn xuôi (`#1840`, `#1837`).

## 5. `muc_tieu` (mục k chiếu vào tệp k của mục 3)

1. `ops/kiem_dong_wp_gate.py`: `lay()`, `doc_readback()`, `so_ref()`, `doc_lease()`, `doc_dac_ta()`, `ap_adr0060()`, `khoi_rao()`, `thu_m8()`,
   `thu_don_rac()`, `thu_mien()`, `goi_cong()`, `quyet_dinh(…, tim_lease)`, `main()` theo mục 2.
2. `ops/kiem_dong_wp_gate_test.py`: mọi ca `rkdw_*` và đột biến ở mục 6. Kho git tạm có remote bare, máy chủ HTTP giả và cổng giả GIỮ TRẠNG
   THÁI (nhật ký lời gọi, không diễn kịch bản). Không cờ ⇒ stdout đúng bốn dòng của N26; `--chi-tiet` ⇒ mỗi ID một dòng `CA <tên>:
   DAT|DO`, `DOT BIEN <tên>: GIET|SONG|HONG`. Đột biến chạy trên bản sao tạm, song song tối đa 4 luồng.
3. `.claude/dev/ci_dang_ky_test.py`: dòng `MOI` cho tệp 2, mẫu đúng chữ
   `\ACA: ([1-9]\d*)/(\1) dat\nDOT BIEN: ([1-9]\d*)/(\3) bi giet dung ly do\nTU KIEM PHAN HANG: DAT \([1-9]\d* dot bien\)\nTONG: DAT\n?\Z`
   (cùng mẫu với `ops/canh_do_lien_tiep_test.py`).
4. `ops/specs/kiem-dong-wp-gate-a1-r2.md`: hợp đồng đóng băng; `spec_hash` của lease là sha256 của tệp này.

## 6. `nghiem_thu`

N1–N25, N14b và N16b là ca trong tệp 2. Mỗi đột biến chạy riêng ca cùng hàng và phải làm ca ấy đỏ bằng `TinHieuChotCa`. Vế không nói gì thêm
thì kết quả là mã nêu ở luật; mọi vế dừng trước cổng còn kiểm nhật ký cổng giả có 0 lời gọi. Vế "đi tiếp" kiểm tệp cổng giả nhận được.

| # | ca và các vế | luật | đỏ khi (đột biến) |
|---|---|---|---|
| N1 | `rkdw_ap_0_1_dong`: 0 dòng khai; 1 dòng với OID land đúng ⇒ gọi cổng | Q2.5 | `Q2_0_dong_la_khong_ap` · `Q2_tu_choi_1_dong_hop_le` |
| N2 | `rkdw_ap_2_dong_va_sai_mau`: 2 dòng, dòng đầu đúng; 1 dòng thừa hậu tố; 1 dòng kết thúc `\r` ⇒ `DO` | Q2.5 | `Q2_lay_dong_dau` · `Q2_bo_kiem_mau` |
| N3 | `rkdw_ap_ba_phep_do`: (a) OID không có tệp `0060`; (b) cha đã có tệp; (c) OID ở nhánh phụ; (d) OID là commit gốc, không có cha ⇒ `DO` | Q2.5 | `Q2_bo_kiem_tai_oid` · `Q2_bo_kiem_cha_oid` · `Q2_bo_kiem_first_parent` · `Q2_cha_vang_la_dat` |
| N4 | `rkdw_dac_ta_truong`: `spec_hash` thiếu, 63 hex, chữ hoa; `spec_path` là `""`, `.`, `a//b`, `../x`, `/x`, `a\b`, có dấu cách ở đầu ⇒ `khong_doc_duoc_dac_ta` | Q2.1 | `Q2_bo_kiem_hash` · `Q2_bo_kiem_duong_dan` |
| N5 | `rkdw_dac_ta_spec_ref`: chỉ có tại OID của `spec_ref` ⇒ đọc được; `spec_ref` là `null`, thiếu OID; `refs/heads/a..b@<OID>`; `spec_sha256_required` lệch; băm lệch ⇒ `DO`; commit vắng, tệp vắng tại OID mà `master` có bản đúng ⇒ `khong_doc_duoc_dac_ta` | Q2.2, Q2.3 | `Q2_bo_spec_ref` · `Q2_bo_kiem_dang_ref` · `Q2_bo_check_ref_format` · `Q2_bo_sha_required` · `Q2_bo_kiem_spec_hash` · `Q2_thieu_object_la_do` · `Q2_roi_ve_master` |
| N6 | `rkdw_dac_ta_legacy`: lần lượt chỉ có ở H của M8, ở commit lease, ở `master` ⇒ đọc được; `head_da_review: HEAD` ⇒ không dùng làm nguồn; `spec_sha256_required: null` ⇒ đi tiếp; H vắng khỏi kho mà `master` có bản lệch băm, hay không nguồn nào có blob ⇒ `khong_doc_duoc_dac_ta`; mọi commit đọc được mà đều lệch ⇒ `DO` | Q2.4 | `Q2_bo_nguon_h` · `Q2_bo_nguon_lease` · `Q2_bo_nguon_master` · `Q2_tin_head_bat_ky` · `Q2_sha_required_ca_legacy` · `Q2_nguon_vang_la_do` |
| N7 | `rkdw_ref`: thiếu nhánh; thiếu tag; cùng tên khác oid; nhánh thừa chưa prune; kho nông ⇒ `kho_nong`; `rev-parse --is-shallow-repository` rc khác 0 (tiêm) ⇒ `git_loi`; `ls-remote` lỗi; lệnh git quá giờ (tiêm `TimeoutExpired`); `R` và `C` bằng nhau mà vắng `master` ⇒ đúng mã của QR; có `origin/HEAD` và tag chú thích (dòng `^{}`) ⇒ đi tiếp | QR.1–QR.4 | `QR_bo_so_nhanh` · `QR_bo_so_tag` · `QR_so_ten_khong_so_oid` · `QR_bo_ref_thua` · `QR_bo_kiem_nong` · `QR_rev_parse_loi_la_nong` · `QR_nuot_ls_loi` · `QR_bo_bat_qua_gio` · `QR_bo_kiem_master` · `QR_tinh_ca_head` · `QR_giu_dong_lot_tag` |
| N8 | `rkdw_lease_doi_so`: tên ref thay OID, 39 hex, ngoài `ops/leases/`, có `..`, đuôi `.json`, thiếu `--lease` ⇒ mã 2, stdout rỗng | Q1.1, QL.1 | `QL_nhan_ten_ref` · `QL_bo_rao_thu_muc` · `QL_thieu_lease_la_10` |
| N9 | `rkdw_lease_blob`: `.yml` trong thư mục con, mode `100755` ⇒ nhận. Symlink mang YAML lease hợp lệ (dựng bằng `update-index --cacheinfo 120000`, không cần quyền symlink); OID là cây có đúng đường dẫn; commit vắng; tệp vắng; YAML hỏng; anchor; không phải mapping; `packet_issue` là `"N"`, `N.0`, `true` (với N = 1), Issue khác; `lease_id` là `null`, `""`, số; `packet_id` là số; `lease_id` hay `packet_id` là `"   "`, `" wp1 "`; `revision: true`, `generation: 0` ⇒ `lease_hong` | QL.2, QL.3 | `QL_nhan_symlink` · `QL_nhan_oid_khong_phai_commit` · `QL_nuot_yaml_hong` · `QL_bo_type_issue` · `QL_bo_so_issue` · `QL_nhan_ten_khong_chuoi` · `QL_nhan_ten_khoang_trang` · `QL_nhan_bool_rev` |
| N10 | `rkdw_moi_noi_a2`: `tim_lease` trả cùng chuỗi ⇒ JSON trùng byte với đường `--lease`; hàm nhận đúng `R` và `nha_lease`; đợt 2 vắng, hay có `nha_lease` thiếu khoá, `null`, số, 39 hex, chữ hoa ⇒ hàm nhận `None`; hàm ném `KhongDoDuoc("lease_mo_ho")` ⇒ mã ấy, rc 10 | QL.4 | `QL_bo_qua_bo_tim` · `QL_nha_lease_tho` |
| N11 | `rkdw_yaml`: 14 chuỗi (khoá trùng, khoá trùng lồng trong, anchor, khoá số, hai tài liệu, timestamp, `1_852`, `1852.0`…) ⇒ nhận, bác và giá trị trùng `packet_loop._yaml_cay` của cây | Q4.3 | `Q4_yaml_nhan_neo` · `Q4_yaml_nhan_khoa_trung` · `Q4_yaml_doi_timestamp` |
| N12 | `rkdw_rao`: 13 chuỗi biên, mỗi chuỗi so chữ đã che với `packet_loop._che_khong_render` của cây (sau khi đổi `\r\n`) và so danh sách khối với kỳ vọng | Q4.2 | `Q4_bo_crlf` · `Q4_tach_dong_unicode` · `Q4_bo_cam_backtick_info` · `Q4_cam_ca_nga_info` · `Q4_rao_dong_ngan` · `Q4_rao_dong_co_chu` · `Q4_rao_lan_ky_tu` · `Q4_thut_bon_mo_rao` · `Q4_rao_ho_bo_qua` · `Q4_bo_che_html` |
| N13 | `rkdw_m8`: tác giả lạ; hai comment; trùng `created_at` khác `id`; hai khối một comment; nhãn `YML`, `yaml title=x` ⇒ nhận; nhãn `text` ⇒ `canh_bao`; khối trong `<!-- … -->`; `packet` khác ⇒ bỏ; YAML lease và handoff không có `lease_cuoi` ⇒ bỏ; mapping chỉ có `lease_cuoi` ở tầng trong (hình `8000643195`) mới hơn M8 đúng ⇒ đi tiếp; không có M8 ⇒ `khong_co_m8` | Q4.1, Q4.2, Q4.4 | `Q4_bo_loc_tac_gia` · `Q4_lay_cu` · `Q4_bo_id` · `Q4_lay_khoi_dau` · `Q4_nhan_chi_chu_yaml` · `Q4_nhan_moi_nhan` · `Q4_m8_trong_html` · `Q4_bo_kiem_packet` · `Q4_nhan_yaml_la` · `Q4_m8_khoa_tang_trong` · `Q4_khong_m8_la_do` |
| N14 | `rkdw_m8_hong`: khối hỏng mới hơn; khối thiếu khoá `merge_commit` mới hơn; `packet` là `1852` hay `[wp1]`, mới hơn ⇒ `khoi_hong`; khối hỏng cũ hơn ⇒ đi tiếp | Q4.4 | `Q4_m8_nuot_khoi_hong` · `Q4_thieu_merge_commit_bo_qua` · `Q4_packet_so_bo_qua` · `Q4_m8_hong_cu_cung_chan` |
| N14b | `rkdw_m8_duong_rong`: có M8 đúng cũ hơn, rồi một khối mới hơn mang: (a) `packet: ""`, cả khi thiếu `merge_commit`; (b) `packet` là `"   "`, U+00A0, U+200B; (c) `packet` vắng, `null`; (d) `packet` là `"#1846"` (hình `8000576371`), `" wp1 "`; (e) `packet` chỉ khác hoa thường; (g) `merge_commit` là `null`, `""`, `"   "`, 40 chữ số không nháy; (h) `lease_cuoi` là `null`, `""`, `"   "`, số; (i) `lease_cuoi` vắng, còn `merge_commit` và `tree_m`; (k) mức đỉnh là danh sách; (l) YAML hỏng mà khoá `lease_cuoi` thụt, có nháy, hay cách dấu `:`; (m) rào không nhãn; (n) nhãn `json`. Mọi vế ⇒ `khoi_hong`, **trừ** (f): `packet` là mã khác thật, kể cả khi thiếu `merge_commit` ⇒ bỏ, `canh_bao`, đi tiếp với M8 cũ | Q4.0, Q4.4 | `Q4_packet_rong_bo_qua` · `Q4_packet_khoang_trang_bo_qua` · `Q4_packet_vang_bo_qua` · `Q4_packet_sai_mau_bo_qua` · `Q4_packet_hoa_thuong_bo_qua` · `Q4_kiem_truong_truoc_loc` · `Q4_merge_commit_rong_la_co` · `Q4_lease_cuoi_rong_la_co` · `Q4_m8_thieu_lease_cuoi_bo_qua` · `Q4_m8_khong_mapping_bo_qua` · `Q4_m8_dau_chi_cot_0` · `Q4_m8_nhan_rong_bo_qua` · `Q4_m8_nhan_json_bo_qua` |
| N15 | `rkdw_don_rac`: mới nhất của đợt 1 **và** đợt 2, truyền theo thứ tự đợt, trùng byte với khối; `chay_kho`, `dot: null` (cả khi `packet: null`), `packet` khác N (cả khi `che_do: ""`) mới hơn ⇒ bỏ; M8 nhãn `yaml` có nhắc `don_rac.v1`, object `json` khác có chuỗi ấy ⇒ không liên quan; biên nhận mới hơn trong rào nhãn `text` ⇒ `canh_bao`, đi tiếp | Q4.5 | `Q4_chi_lay_mot_dot` · `Q4_nhan_chay_kho` · `Q4_dot_null_la_hong` · `Q4_bo_loc_packet_don` · `Q4_bo_kiem_schema` · `Q4_ghi_lai_json` · `Q4_don_rac_nhan_yaml` · `Q4_don_rac_nhan_la_im_lang` |
| N16 | `rkdw_don_rac_hong`: (a) hỏng mới hơn cả hai; (b) hỏng xen giữa: mới hơn `C[1]`, cũ hơn `C[2]`; (c) hỏng cũ hơn cả hai ⇒ đi tiếp; (d) `C[2]` vắng, hỏng cũ hơn `C[1]`; (e) hỏng đọc được `dot: 1`, cũ hơn `C[1]` mà mới hơn `C[2]` ⇒ đi tiếp; (f) `NaN`, `Infinity`; (g) khoá trùng lồng trong `muc`; (h) `dot: true`, `dot: 3`; (i) `packet: "N"`; (k) rào đóng dính `}` (hình #1790); (l) chuỗi có surrogate lẻ. Các vế không ghi "đi tiếp" ⇒ `khoi_hong` | Q1.3, Q4.5 | `Q4_don_rac_nuot_khoi_hong` · `Q4_hong_so_voi_moi_nhat` · `Q4_hong_cu_cung_chan` · `Q4_hong_bo_qua_dot_vang` · `Q4_hong_biet_dot_so_ca_hai` · `Q4_don_rac_nhan_nan` · `Q4_don_rac_nhan_khoa_trung` · `Q4_nhan_bool_dot` · `Q4_nhan_dot_la` · `Q4_ep_kieu_packet` · `Q4_nuot_loi_ma_hoa` |
| N16b | `rkdw_don_rac_duong_rong`: có `C[1]`, `C[2]` đúng, rồi một khối mới hơn mang: (a) `schema` là `""`, `"  "`, `null`, số, hay vắng, cả khi khối không còn chữ `don_rac.v1`; (b) `schema: "don_rac.v1 "`; (c) mức đỉnh là mảng, hay chuỗi chứa JSON; (d) `packet` là `0`, `-1`; (e) `packet` là `""`, `" "`, `null`, `true`, hay vắng, với `dot: 1`; (f) `che_do` là `""`, `"  "`, `null`, `true`, hay vắng; (g) `che_do: "chay_kho "`; (h) `dot: null` kèm `che_do: ""`; (i) `dot: null` kèm `packet: ""`; (k) `dot` vắng; (l) `dot` là `""`, `0`, `false`; (m) biên nhận trong rào không nhãn; (n) biên nhận YAML (hình `8000643195`), cả khi YAML hỏng. Mọi vế ⇒ `khoi_hong`, **trừ**: (o) chỉ có biên nhận YAML, không có biên nhận JSON nào (hình #1507) ⇒ `canh_bao`, gọi cổng không kèm `--bien-nhan-don`; (p) rào không nhãn chứa log `$ grep don_rac.v1 ops` ⇒ đi tiếp | Q4.0, Q4.5 | `Q4_schema_rong_bo_qua` · `Q4_don_rac_loc_chu_truoc` · `Q4_schema_dem_bo_qua` · `Q4_don_rac_khong_object_bo_qua` · `Q4_packet_khong_duong_bo_qua` · `Q4_don_rac_packet_rong_bo_qua` · `Q4_che_do_rong_bo_qua` · `Q4_che_do_dem_bo_qua` · `Q4_dot_null_truoc_che_do` · `Q4_dot_null_bo_kiem_packet` · `Q4_dot_vang_la_null` · `Q4_dot_rong_la_null` · `Q4_don_rac_nhan_rong_bo_qua` · `Q4_don_rac_nhan_yaml_bo_qua` · `Q4_sai_khuon_luon_chan` · `Q4_don_rac_log_la_ung_vien` |
| N17 | `rkdw_mien`: (a) `mien_cong:` chỉ trong rào, gồm trường `mien_cong:` của M8 ⇒ không truyền cờ, `DAT`; (b) miễn `D5` neo M, sau đó `mien_cong: <H> K7 — miễn trước khi merge <M>` ⇒ chọn comment `D5`; (c) hai comment neo M ⇒ mới nhất, `canh_bao`; (d) comment của bot; (e) `mien_cong: <M> D5 - lý do` ⇒ vẫn truyền; (f) `merge_commit: abc` cùng dòng `mien_cong: abc D5 — x` ⇒ không truyền, vẫn gọi cổng; (g) `<M>,` và `<M>x` ⇒ không neo, `canh_bao`; (h) dòng neo M đứng sau U+2028 ⇒ chọn; (i) trong `<!-- … -->` ⇒ không chọn; (k) dòng neo M sau ```` ```js`x ```` ⇒ chọn; (l) đối tượng truyền bằng đối tượng gốc, và `packet_loop._doc_mien_cong` của cây đọc nó ra đúng mã; (m) comment mới hơn chỉ có `mien_cong:` hay `mien_cong:   ` ⇒ chọn comment `D5` cũ, `canh_bao`, không ngoại lệ; (n) comment mới hơn có `<!-- x --> mien_cong: <M> D5 — ok` ⇒ chọn comment `D5` cũ, `canh_bao` | Q4.6 | `Q4_mien_doc_trong_rao` · `Q4_mien_khop_chuoi_con_ly_do` · `Q4_mien_lay_cu` · `Q4_mien_bo_loc_tac_gia` · `Q4_mien_bo_dong_sai` · `Q4_mien_bo_kiem_hex` · `Q4_mien_khop_tien_to` · `Q4_mien_tach_dong_lf` · `Q4_mien_trong_html` · `Q4_truyen_body_tho` · `Q4_mien_rong_loi_chi_so` · `Q4_mien_chu_truoc_dong` |
| N18 | `rkdw_readback_tep`: M8 ở trang 2 ⇒ thấy; thiếu trang giữa; thiếu trang `[]`; có trang sau `[]`; `comments_p1.json`, `comments_p0001.json`; JSON cụt, có BOM, lồng quá sâu; `NaN` và khoá trùng trong một comment; trang không phải mảng; `number` là `true` (N = 1) hay khác N; `issue.json` là mảng; `html_url` của Issue vắng, số, `""`, hay của số khác ⇒ `readback_hong`; có `pull_request` ⇒ `la_pr` | Q1.2–Q1.4 | `Q1_chi_trang_1` · `Q1_bo_kiem_lien_tuc` · `Q1_bo_doi_trang_rong` · `Q1_ten_trang_long` · `Q1_nuot_json_hong` · `Q1_readback_json_long` · `Q1_nhan_trang_la` · `Q1_bo_kiem_so` · `Q1_issue_khong_object` · `Q1_bo_kiem_url_issue` · `Q1_nhan_pr` |
| N19 | `rkdw_readback_truong`: `id` là `true`, `"5"`, `0`, vắng; `login` là `""`, `"  "` ở comment mang M8 mới nhất; `id` trùng ở hai trang; `created_at` là `+07:00`, `2026-02-30T00:00:00Z`, vắng; `html_url` vắng hay của Issue khác; `body` là `null`; `user` vắng, là chuỗi, `login` là số ⇒ `readback_hong`; `user: null` ⇒ bỏ qua, đi tiếp | Q1.5 | `Q1_nhan_id_bool` · `Q1_nhan_id_0` · `Q1_login_rong_la_nguoi_la` · `Q1_bo_kiem_trung_id` · `Q1_nhan_ngay_sai` · `Q1_bo_kiem_url` · `Q1_nhan_body_null` · `Q1_user_vang_la_null` · `Q1_user_null_la_hong` |
| N20 | `rkdw_doi_so`: `--issue` là `0`, `01`, `+1`; `--repo` là `x`, `a/b/c`, `a/..`; `--lay` đi với `--root` hay `--lease`; `--repo` thiếu `--lay`; `--issue` lặp; `--read` viết tắt ⇒ mã 2, 0 lời gọi mạng | Q1.1 | `Q1_nhan_so_0` · `Q1_repo_bat_ky` · `Q1_nhan_co_lac_che_do` · `Q1_nhan_co_lap` · `Q1_nhan_co_viet_tat` |
| N21 | `rkdw_lay`: lấy tới đúng trang `[]`; 500 hay hết giờ rồi 200 ⇒ đạt; `<dir>` rỗng sẵn ⇒ đạt; đặt cả ba biến token ⇒ gửi giá trị của `GITHUB_PAT`; 403, 500 ba lần, 302, trang có `id` trùng, vượt trần trang (tiêm trần 2), `issue.json` có `pull_request` (stderr có chữ `la_pr`) ⇒ mã 10, `<dir>` không xuất hiện, không còn thư mục tạm; `<dir>` có tệp, `<dir>` là tệp, `<dir>` là symlink tới thư mục rỗng (mọi nền đều tiêm `os.path.islink` trả `True`, không tạo symlink thật, nên Windows thiếu quyền vẫn chạy), thư mục cha vắng ⇒ mã 2, tệp cũ nguyên byte; nhật ký máy chủ 0 phương thức khác GET; stdout rỗng ở mọi vế; token, gồm token có `\n` ở giữa, không có trong stderr | Q1.6 | `Q1_dung_trang_dau` · `Q1_bo_thu_lai` · `Q1_nuot_http` · `Q1_theo_chuyen_huong` · `Q1_lay_khong_doc_lai` · `Q1_bo_tran_trang` · `Q1_ghi_thang_dich` · `Q1_ghi_de_dich` · `Q1_tu_choi_dir_rong` · `Q1_bo_kiem_symlink` · `Q1_lay_nhan_pr` · `Q1_goi_ghi` · `Q1_sai_thu_tu_token` · `Q1_in_token` · `Q1_lay_in_stdout` |
| N22 | `rkdw_quyet_dinh`: rc 0 có đúng một dòng dương ⇒ `DAT`, cả dạng `CÓ MIỄN: D2,D3`, cả khi xuống dòng là `\r\n`; rc 0 sai `packet`, sai `M`, không dòng dương, **hai** dòng dương, rc 12 không chữ `CHƯA ĐÓNG ĐƯỢC WP`, rc 12 không dòng `THIẾU`, rc 1, 2, 8 ⇒ `cong_khong_ro`; rc 12 đủ ⇒ `DO`, phần tử của `thieu` là `D2b …`, không mang tiền tố `  THIẾU  `, với `<tam>` thay đường dẫn tạm | Q5.3 | `Q5_giu_tien_to_thieu` · `Q5_tin_rc0` · `Q5_tu_choi_co_mien` · `Q5_bo_crlf_cong` · `Q5_bo_neo_packet` · `Q5_bo_neo_merge` · `Q5_nhan_hai_dong_duong` · `Q5_rc12_khong_chu` · `Q5_rc12_khong_thieu` · `Q5_rc_khac_la_do` · `Q5_mat_dong_thieu` · `Q5_lo_duong_dan_tam` |
| N23 | `rkdw_cong_khong_do`: chỉ dòng không đo được; dòng ấy kèm `D5 thiếu biên nhận đợt 1 hay đợt 2` khi đã truyền hai đợt ⇒ `cong_khong_do_duoc`; dòng ấy kèm `D2 chưa land…`; dòng ấy kèm *thiếu biên nhận* khi chỉ truyền đợt 2 ⇒ `DO` | Q5.3 | `Q5_khong_do_la_do` · `Q5_mot_khong_do_la_du` · `Q5_thieu_dot_la_he_qua` |
| N24 | `rkdw_goi_cong`: cây làm việc có `packet_loop.py` khác ⇒ vẫn chạy bản của `master_oid`; M8 và lease tới cổng trùng byte gốc, `--lease` của cổng là đường dẫn một tệp đọc được; bước trước đã `DO` ⇒ 0 lời gọi; thư mục tạm biến mất sau đạt, sau ngoại lệ, sau quá giờ (tiêm trần 2 s); cổng giả sinh cháu giữ stdout rồi ngủ ⇒ `cong_qua_gio` trong 15 s, nhịp ghi tệp của cháu dừng; xoá thư mục tạm hỏng (tiêm) ⇒ quyết định giữ nguyên, có `canh_bao` | Q5.1, Q5.2 | `Q5_dung_ban_cay` · `Q5_ghi_lai_m8` · `Q5_truyen_doi_so_lease` · `Q5_goi_cong_du_da_do` · `Q5_bo_don_tam` · `Q5_don_ngoai_finally` · `Q5_nuot_loi_don` · `Q5_bo_tran_gio` · `Q5_bo_diet_cay` |
| N25 | `rkdw_dau_ra`: tập khoá, kiểu và tập `ma_ly_do` bằng mục 2.1 cho cả ba quyết định; mã thoát 0, 12, 10, 2; ngoại lệ tiêm ⇒ JSON `loi_bat_ngo`, mã 10 | Q5.4, 2.1 | `Q5_thieu_khoa_ra` · `Q5_ma_ly_do_la` · `Q5_sai_ma_thoat` · `Q5_doi_so_sai_la_10` · `Q5_loi_bat_ngo_lot` |
| N26 | `python ops/kiem_dong_wp_gate_test.py` rc 0, stdout đúng bốn dòng `CA: n/n dat`, `DOT BIEN: m/m bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (k dot bien)`, `TONG: DAT`, stderr rỗng; tập tên `DOT BIEN` của `--chi-tiet` chứa đủ 205 tên ở cột cuối của N1–N25, N14b, N16b và N27. Tự kiểm phân hạng bơm ≥ 6 bản sao: `SyntaxError`, `ImportError`, `AttributeError` bọc lại thành `AssertionError`, tín hiệu của ca khác, thoát mã khác ⇒ `HONG`; sửa vô hại ⇒ `SONG`; đột biến giết thật ⇒ `GIET` | mục 5.2 | ca đỏ · đột biến sống · bỏ một đột biến khỏi bảng · tính `ImportError` là `GIET` |
| N27 | `rkdw_dang_ky` nạp mẫu của tệp 2 từ `MOI`, gọi `bang_chung_xanh`: 2 chuỗi xanh ⇒ `True`; 13 chuỗi ⇒ `False` (`FAIL` xen trước, `TONG: DO` xen trước, rác nối sau, `16/17`, `0/0` ca, `89/90`, `0/0` đột biến, thiếu dòng tự kiểm, tự kiểm `0`, tự kiểm `DO`, `TONG: DO`, `\r\n`, rỗng). Và `python .claude/dev/ci_dang_ky_test.py` rc 0 | mục 5.3 | `MOI_mot_dong` (thay `\A…\Z` bằng `^…$`) |
| N28 | Đo thật theo mục 6.1. **Ai đo: phiên điều phối**, sau khi có mã, trước review mã | Q1–Q5 | `quyet_dinh`, `ma_ly_do`, `thieu` hay `m8_url` khác lần chạy tay |
| N29 | Windows M3 `required` theo mục 6.2. **Ai đo: phiên điều phối** trên ASUS | `ADR-0060` M3 | thiếu một vế (a), (b), (c) của M3 |
| N30 | `full_mutant_audit` (`ADR-0060` M9, K7): `ci-dot-bien-du.yml` `success` đúng head, **mọi** job của đúng `run_id`, `run_attempt` `success` | K7 | run hay job đỏ, thiếu, bị bỏ |
| N31 | sha256 của tệp 4 tại `spec_ref` bằng `spec_hash` của lease; `packet_loop._spec_merge` nhận nó với `kiem-dong-wp-gate-a1`, revision 2; mục 3 và mục 5 cùng bốn mục, mục k cùng đường dẫn; mã không đụng tệp 4; khối `nang_tran` trong lease bằng khối ở mục 7 | `ADR-0053`, `ADR-0063` | sửa một byte đặc tả · đổi revision · thiếu một mục · bỏ khối `nang_tran` khỏi lease, hay sửa một trường của nó |

### 6.1 Đo thật của N28

Trên clone đủ ref vừa `fetch --prune`: `--lay --issue N`, rồi `--issue N --lease <đối số>`; đồng thời tự tay trích đầu vào và chạy
`kiem-dong-wp` của cùng `master_oid`, thay đường dẫn tạm bằng `<tam>` trước khi so `thieu`. Cột cuối là kết quả cổng tại S lúc 07:09–07:12Z
24-12-2026, để đối chiếu; chuẩn so là lần chạy tay cùng lúc, vì ref còn đổi.

| Issue | `--lease` | mong đợi | cổng tại S |
|---|---|---|---|
| #1852 | `c4654b7f9cee5900620cc50a28f0afecfff17830:ops/leases/wp1852-r3-g1-claude.yaml` | `DAT`; M8 là `8008351875`, bản đăng **sau** biên nhận dọn | rc 0 |
| #1806 | `4a071771d29681cd5d250da3ad1f4517fe37299d:ops/leases/k4-ket-qua-tai-lieu-va-m07-r3-g1-codex.yaml` | `DAT`, `mien_url` là `null` dù có miễn neo SHA khác | rc 0 |
| #1758 | `f24b421847e943739501c164d7757006988a05e1:ops/leases/wp1758-r3-g3-claude.yaml` | `DAT`, `dong_cong` có `CÓ MIỄN: D2,D3`, `mien_url` kết thúc `#issuecomment-7869758336` | rc 0 |
| #1769 | `5bfe43d9230eb230e64da3411314fe915b1f45d6:ops/leases/wp1769-r2-g2-fable.yaml` | `DO`, `cong_do`, `thieu` bằng lần chạy tay | rc 12, `D2b oid_khong_tren_remote` |
| #1790 | `4c3a973ca7432d7aa58c8b99fc8a6e773d9fd199:ops/leases/wp1790-r1-g1-claude.yaml` | `KHONG_DO_DUOC`, `khoi_hong` (khối `7867554039`) | không gọi cổng |
| #1507 | `1f0668ac02f6d3278666ed05ebaf9e0ca21891ae:ops/leases/wp1507-r2-g2-claude.yaml` | bằng lần chạy tay không biên nhận; **không** phải `khoi_hong`; `canh_bao` nêu `7860041269` | chưa đo trên clone đủ ref; ở H1, clone chỉ có nhánh `master`: rc 12, chỉ `D2b oid_khong_tren_remote` |

#1846 không có tệp lease trên `ops/leases/` của H1, nên đo riêng ở mức hàm: đưa readback thật của nó vào `thu_m8()` với `packet_id` là `wp1846` ⇒
`khoi_hong` do khối `8000576371`. Thêm một lượt #1852 trên clone **chỉ** có `master` và `luu-tru/*` ⇒ `ref_lech`, không phải `DO`. Bằng
chứng là JSON, rc và log chạy tay, đăng lên #1878.

### 6.2 Cặp lượt Windows của N29

Kịch bản ở ngoài cây, một lần gọi, `git worktree add --detach` cho nền `continuation_base` rồi ứng viên H, và ở mỗi cây chạy: T1
`python .claude/dev/ci_dang_ky_test.py` (cả hai lượt); T2 `python ops/kiem_dong_wp_gate_test.py --chi-tiet` (chỉ ứng viên). `python` không có thì
`py -3`, cùng một tên cho cả hai lượt. ID của T1 là tên trong dòng `ĐỘT BIẾN <tên>: ĐỎ đúng|LỌT`, đỏ là `LỌT` hay một dòng `ĐỎ: …`. ID của T2
là tên trong dòng `CA`, `DOT BIEN`. **Xanh** khi: (a) mỗi lượt có log, rc và danh sách ID kèm kết quả; ứng viên có > 0 ID ở cả T1 lẫn T2; 0
`skipped`, 0 `not_run`, và A1 không có ca nào chỉ chạy trên một nền; (b) tập ID đỏ của ứng viên nằm trong tập ID đỏ của nền; (c) ca đỏ thuộc
write set ⇒ E2. T2 không có ở nền nên tập ID T2 của nền rỗng (`tep_khong_co_o_nen`), và mọi ca T2 đỏ trên ứng viên đều vi phạm (b).

T1 chạy với `CI_DANG_KY_SU_KIEN` và `CI_DANG_KY_GOC` đã gỡ khỏi env: có hai biến ấy thì bộ bỏ qua ca `wp1460-hop-dong-lenh-kiem-dot-bien` khi đầu
vào trùng gốc (đọc `bo_qua_dot_bien_1460`; log CI ở mục 1 có đúng dòng này). Loại `BỎ QUA` còn lại đến từ cặp bản Python và `jsonschema` nằm trong
`KHONG_KHE_1460`; còn in thì (a) không đạt, phải đo lại bằng cặp bản khác, không tự coi là xanh.

**Chạy thử trên nền H1:** N1–N26, N14b, N16b "chưa làm" vì tệp 1 và tệp 2 chưa có; N27 đỏ vì `MOI` chưa có mục; N28–N30 đo sau khi có mã;
N31 đo được ngay trên tệp này trừ vế lease.

## 7. `nang_tran`

`ADR-0069` Q3 chỉ bỏ `nang_tran` trên bốn trục của Q2 của nó. Kích thước không thuộc bốn trục ấy, nên trần `ADR-0053` vẫn nâng bằng khối này.
Lần nâng 1.650 dòng ở #1864 gắn với băm r3 của packet đã dừng, nên không dùng lại.

```yaml
nang_tran:
  ai_nang: ducthangho   # CHƯA DUYỆT. Chỉ có hiệu lực khi chủ kho duyệt băm r2 này kèm đúng khối này (E2)
  can_cu: >-
    Dự toán numstat ở mục 1: tệp 1–3 cần 1.276–1.416 dòng. Cặp mã + test gần nhất là 938 và 962 dòng mà không đọc object
    git, không giải đặc tả, không chạy tiến trình con. Tách A1 lần nữa cũng không đưa phần nào về dưới 450 dòng: đặc tả
    nằm trong write_set (r3 của #1864 dài 292 dòng, tệp này 578 dòng), và mỗi phần vẫn cần đồ giả git cùng bộ phân hạng.
  tran_cu: 6 tệp / 450 dòng thêm (ADR-0053)
  tran_moi: 4 tệp / 2.140 dòng thêm, trong đó tệp 1–3 ≤ 1.550 dòng và tệp 4 ≤ 590 dòng
```

- So với khối của r1 (1.910 dòng, chưa ai duyệt): tệp 1–3 thêm 100 dòng cho 44 đột biến và hai ca mới; tệp 4 theo số dòng thật của r2.
  Revision sau dài hơn thì sửa khối này trong chính revision ấy.
- Phần dư của tệp 1–3 so với cận trên của dự toán là 134 dòng, khoảng 9%. Đo `git diff --numstat <continuation_base>...H` trước review mã; quá
  1.550 dòng ⇒ dừng trước review, không cắt ca hay đột biến để lọt trần.
- Chủ kho không duyệt khối này ⇒ không cấp lease.

## 8. `luat_dung`

- PROTOCOL §12; `ADR-0069` Q2–Q4; `ADR-0060` M5; `ADR-0053`. r2 là revision đặc tả thứ hai của A1 đi qua review (trục thứ tư của Q2).
- **E2** duyệt băm đặc tả này kèm khối `nang_tran` mục 7 (mang theo: băm, verdict approve, bảng numstat).
- **E2** cấp lease: `NGUOI_CO_THAM_QUYEN` còn đòi chủ kho (mang theo: `ai-dang-giu` cho từng đường dẫn, băm, rc 0 của hàng *tổ tiên*).
- **E2** `kiem-merge` K4 khi đường biên nhận model không đạt và cần human audit (mang theo: H, tree, băm, verdict).
- **E2** duyệt merge M7 neo đúng SHA H (mang theo: kết quả `kiem-merge`, verdict, N28–N30).
- **E2** Windows ASUS offline quá hạn báo của `ADR-0060` M3, hoặc ca đỏ trong write set (mang theo: log hai lượt, tập ID đỏ).
- **E2** không chạy được `full_mutant_audit` (mang theo: run id, lỗi), hoặc model của G4 không có trên đường subscription (mang theo: đầu ra
  lệnh liệt kê model).
- **E1** bế tắc sau `xet_lai_cach_lam` (mang theo: gốc rễ, phương án đã thử, đề xuất).

`continuation_base` chưa là tổ tiên của `master` thì phiên điều phối tự **chuẩn bị**: mở PR đưa nhánh đang giữ H1 (21 tệp, chỉ trong `ops/`) vào
`master` theo đúng quy trình merge hiện hành, rồi đo lại hàng *tổ tiên*. Merge PR ấy **không** phải việc tự làm: `tu_merge` chưa có cổng (0
dòng ở mục 1), và 21 tệp gồm `ops/agy/`, `ops/specs/` nên không thuộc làn lưu trữ M8, vì vậy vẫn cần **E2** duyệt merge M7 neo đúng SHA
của PR ấy (mang theo: kết quả `kiem-merge`, danh sách 21 tệp). Nhánh ấy không land thì đổi `continuation_base` ở revision kế tiếp.

## 9. `pham_vi_e`

Không chạm E4, E5: A1 không sửa ADR, PROTOCOL, cổng merge hay cổng lease, không gọi API ghi, và không gì tự chạy nó. Danh sách tác giả ở
Q4.1 chỉ chọn đầu vào; ai được miễn vẫn do cổng của `master` quyết.

## 10. `hinh_dang_ke_thua`

Theo `ADR-0069` Q3, lớp mà `kiem-dong-wp-gate` đã có từ hai lần xuất hiện trở lên tính là đã có **đúng hai** lần khi vào A1. Cột cuối là số lần
trước lượt review đặc tả thứ hai của A1:

| lớp | lần ở #1864 | kế thừa vào A1 | `dac_ta` lượt 1 của A1 | tổng |
|---|---:|---:|---:|---:|
| `trich-m8-don-rac-va-mien-cong-khong-kha-thi` | 3 | 2 | 1 | **3** |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | 3 | 2 | 0 | 2 |
| `sai-luat-hieu-luc-adr0062` | 2 | 2 | 0 | 2 |
| `write-set-tran-adr0053-va-tham-quyen-e5` | 2 | 2 | 0 | 2 |
| `so-do-nen-troi-va-sai-so-l1-l5` | 2 | 2 | 0 | 2 |
| `tim-lease-va-ref-mu-sau-don-rac-d4` (việc chuyển A2; gặp ở A1, chẳng hạn trong QR hay QL, vẫn tính từ 2) | 3 | 2 | 0 | 2 |
| `hop-dong-cli-readback-va-goi-cong-chua-khep` (chưa tới ngưỡng; giữ slug) | 1 | 0 | 0 | 0 |

- `trich-m8-…`: lần thứ ba đã có mục sổ `xet_lai_cach_lam` neo `loai=dac_ta luot=1`:
  https://github.com/ducthangho/tra-luat/issues/1878#issuecomment-8025360786. Xuất hiện lần nữa là lần **thứ tư**, cần một mục sổ mới neo đúng
  lượt ấy; lần **thứ năm** là dừng cứng, tách theo `ADR-0069` Q3 mục 2, không ghi sổ để đi tiếp.
- Năm lớp tổng 2: lần kế tiếp là lần thứ ba, mỗi lần cần một mục sổ riêng.

## 11. `chua_do_duoc`

- **A1 không chạy offline.** `--lay` cần GitHub REST; chế độ quyết định gọi `git ls-remote origin` ở QR.2 và trong D5 của cổng. Test dùng remote
  bare cục bộ.
- **Dấu nhận diện có đáy.** M8 thiếu `lease_cuoi` **và** thiếu `merge_commit` hay `tree_m`; biên nhận JSON có `schema` rỗng **và** thiếu cả
  ba khoá riêng; M8 hay biên nhận đặt trong rào nhãn khác, như `text`: A1 không coi là lời khai, nên có thể lùi về bản cũ hơn. Ca cuối còn
  `canh_bao`, và 0 trong 899 comment ở mục 1 mắc nó với M8. Hai ca đầu im lặng và không đo được có ca thật hay không, vì không còn dấu để
  tìm.
- Bản mẫu ở mục 1 chỉ kiểm luật Q4.4, Q4.5; nó không phải mã của A1 và không được lưu. Răng thật là N14b, N16b.
- Một comment vừa có dòng miễn thật ngoài rào vừa có dòng `mien_cong:` trống ở đâu đó, hay mẫu `mien_cong:` sai trong rào, thì
  `_doc_mien_cong` của cổng bác cả comment (đo ở mục 1). A1 truyền comment ấy, kết quả là `DO` với dòng `MIỄN: dòng mien_cong sai cú pháp`.
  Chữa bằng một comment miễn mới, sạch. Sửa cổng nằm ngoài `write_set`.
- Lời miễn mã D đăng trên PR thay vì Issue N thì A1 không thấy: nó chỉ đọc comment của Issue N.
- Chủ kho miễn K1 vì dòng khai `dieu_kien_merge` sai thì A1 vẫn ra `DO` `dieu_kien_merge_sai`: A1 không đọc lời miễn mã K. Chưa gặp ca thật (9
  đặc tả ở mục 1 đều có 0 dòng khai); lát B phải xử trước khi cho `DO` mở lại Issue.
- Packet dùng lại lease của Issue khác (#1860 dùng lease của #1808) luôn ra `lease_hong`, vì `packet_issue` ≠ N.
- Ref bị `fetch` đổi giữa QR và lúc cổng chạy: A1 không khoá kho, chỉ đo một lần.
- Comment bị xoá giữa hai lần lấy trang làm trang sau dịch một chỗ và có thể sót một comment; `--lay` không phát hiện được.
- M8 hay `don_rac.v1` do `github-actions[bot]` đăng: chưa có mẫu thật nào (0 trong 886 comment của lượt đo r1); giữ tác giả ấy theo G2.
- `ai-dang-giu` cho bốn đường dẫn: đo lúc cấp lease. Thời gian của T1, T2 trên Windows, và cặp bản Python với `jsonschema` của ASUS có nằm
  trong `KHONG_KHE_1460` hay không: chưa đo. Trên Ubuntu, T1 mất ít nhất 17 phút (từ dòng `ĐĂNG KÝ` tới khối `ĐỘT BIẾN` của log CI ở mục 1),
  và N29 chạy nó hai lần.
- Model của G4 còn trên đường subscription lúc chạy hay không: chưa đo.

## 12. Quét lớp: đường vào, luật, ca khoá

Mỗi lớp được liệt kê hết đường vào trước khi viết luật. **V3** là biểu hiện trong verdict lượt 3 (`ops/reviews/kiem-dong-wp-gate-spec-review-3-antigravity/VERDICT.md`);
**P3** là ghi chú P3 của nó; **mới** là đường vào phiên soạn A1 tự tìm.

| lớp | đường vào | nguồn | luật | ca khoá |
|---|---|---|---|---|
| `trich-m8-…` (F03) | lý do của lời miễn `K7` nhắc `M` che mất lời miễn `D5` | V3 | Q4.6, từ ngay sau `mien_cong:` | N17 (b) |
| | `merge_commit` không phải 40 hex | V3 | Q4.6 | N17 (f) |
| | `M` dính chữ hay dấu phẩy ở cuối | mới | Q4.6 | N17 (g) |
| | rào huyền có dấu huyền ở phần sau; rào đóng ngắn, khác ký tự hay có chữ; thụt 4 | V3 | Q4.2 | N12, N17 (k) |
| | `\v`, `\f`, U+0085, U+2028: rào không tách, `_dong_chu_kho` tách | V3 | Q4.2, Q4.6 | N12, N17 (h) |
| | nhãn `yml`, chữ hoa, chữ theo sau | V3 | Q4.2, Q4.4 | N13 |
| | chữ trong `<!-- … -->` | mới | Q4.2 | N12, N13, N17 (i) |
| | mốc so của `don_rac.v1` hỏng khi có hai đợt | V3 | Q4.5 | N16 (a)–(e) |
| | `NaN`, `Infinity`, khoá trùng | V3 | Q1.3 | N16 (f), (g) |
| | rào đóng dính `}` (#1790); surrogate lẻ | mới | Q4.2, Q4.5 | N16 (k), (l) |
| | M8 thiếu `merge_commit` hay `packet` là số | mới | Q4.4 | N14 |
| | giá trị rỗng, toàn khoảng trắng, sai kiểu bị nhánh lọc nuốt | lượt 1 của A1 | Q4.0 | mục 13.1 |
| | trường `mien_cong:` trong M8 (7 Issue); M8 nhắc `don_rac.v1` (3 khối) | mới | Q4.2, Q4.5 | N17 (a), N15 |
| `tieu-chi-…` (F06) | T1 in `BỎ QUA` theo biến CI nên vế (a) của M3 không đạt được | mới | 6.2 | N29 |
| | `don_rac.v1` hỏng không có ca | V3 | Q4.5 | N16 |
| | trường của comment không có ca | V3 | Q1.5 | N19 |
| | hai dòng `ĐÓNG ĐƯỢC WP` | V3 | Q5.3 | N22 |
| | lý do của `K7`; `R` vắng `master` | V3 | Q4.6; QR.4 | N17 (b); N7 |
| | `#1547`; thời gian quét trên Windows | V3 | mục 4 | A2 |
| | luật có trong mục 2 mà không có đột biến | mới | cột *luật* của mục 6 | N26 đối chiếu đủ 205 tên |
| | so `thieu` với lần chạy tay lệch vì đường dẫn tạm (#1788) | mới | Q5.3, 6.1 | N22, N28 |
| `sai-luat-hieu-luc-adr0062` (F01) | `check-ref-format`; `spec_sha256_required` | P3 | Q2.3, Q2.4 | N5, N6 |
| | `_adr0063_landed` và grammar định danh | P3 | Q2.6, loại trừ có lý do | — |
| | `spec_hash` chữ hoa; `spec_path` rỗng, `.`, `//`, khoảng trắng; `head_da_review` không phải 40 hex | P3 | Q2.1, Q2.4 | N4, N6 |
| | commit nguồn vắng khỏi kho bị đọc thành lệch băm; OID land không có cha | mới | Q2.4, Q2.5 | N6; N3 (d) |
| `write-set-…` (F05) | chép `nang_tran` vào lease; `--effort`; biên độ dự toán sát trần | P3 | mục 0, mục 7 | N31; đo numstat |
| `hop-dong-cli-…` (F08) | dạng `--repo`; `<dir>` rỗng trên Windows; stdout của `--lay` | P3 | Q1.1, Q1.6 | N20, N21 |
| | `user` vắng khác `user: null`; tên trang; `NaN` và khoá trùng trong readback | P3 | Q1.2, Q1.3, Q1.5 | N18, N19 |
| | nhóm tiến trình; ống bị cháu giữ | P3 | Q5.1, Q5.2 | N24 |
| | clone thiếu nhánh làm cổng đỏ oan (#1806, #1807) | mới | QR | N7, N28 |
| | cổng báo "không đo được" bằng rc 12 | mới | Q5.3 | N23 |
| | token lọt qua thông điệp ngoại lệ; cờ lặp, viết tắt; `\r\n` của cổng trên Windows | mới | Q1.6; Q1.1; Q5.3 | N21; N20; N22 |
| `so-do-nen-…` (F07) | số của r3 cũ chép sang | mới | mục 1 đo lại, neo OID | chạy lại lệnh ở mục 1 |

## 13. Review đặc tả lượt 1 của A1 — xử lý ở r2

Reviewer agy, r1 tại `214813ac311d2ec96d2613df3657edc59889f782`, `REQUEST_CHANGES`: 0 P0, 0 P1, 1 P2 và các ghi chú P3. Verdict:
`ops/reviews/kiem-dong-wp-gate-a1-spec-review-1-antigravity/VERDICT.md`; bản ghi lớp: `ops/specs/kiem-dong-wp-gate-a1/review/verdict_lop/dac_ta-1.json`.

### 13.1 `F03`: mọi đường mà giá trị rỗng, toàn khoảng trắng hay sai kiểu gặp một nhánh lọc

Cột *r1*: **nuốt** = r1 bỏ khối hay lùi về bản cũ, không ra `khoi_hong`; **đúng** = r1 đã ra đúng, r2 thêm ca hay đột biến riêng; **ngược** = ca
chống chặn oan. Verdict nêu một đường (hàng 1, 2) và kết luận Q4.5 không mắc; quét lại thì Q4.5 mắc ở chín hàng: 15–19, 23, 24, 27, 28.

| # | đường | r1 | bước chốt | ca | đột biến |
|---:|---|---|---|---|---|
| 1 | M8 `packet: ""`, cả khi thiếu `merge_commit` | nuốt | Q4.4 bước 1 → 2 | N14b (a) | `Q4_packet_rong_bo_qua` |
| 2 | M8 `packet` toàn khoảng trắng, U+00A0, U+200B | nuốt | như trên | N14b (b) | `Q4_packet_khoang_trang_bo_qua` |
| 3 | M8 `packet` vắng, `null` | đúng | Q4.4 bước 2 | N14b (c) | `Q4_packet_vang_bo_qua` |
| 4 | M8 `packet` là số, danh sách | đúng | như trên | N14 | `Q4_packet_so_bo_qua` |
| 5 | M8 `packet` sai mẫu: `"#1846"` thật, `" wp1 "` | nuốt | như trên | N14b (d) | `Q4_packet_sai_mau_bo_qua` |
| 6 | M8 `packet` chỉ khác hoa thường | nuốt | như trên | N14b (e) | `Q4_packet_hoa_thuong_bo_qua` |
| 7 | M8 của packet khác thật mà thiếu `merge_commit` | ngược | Q4.4 bước 1 | N14b (f) | `Q4_kiem_truong_truoc_loc` |
| 8 | `merge_commit` rỗng, `null`, sai kiểu: qua được phép "có khoá", rồi làm Q4.6 bỏ hẳn bước tìm miễn | ra `DO` ở D1 | Q4.4 bước 2 | N14b (g) | `Q4_merge_commit_rong_la_co` |
| 9 | `lease_cuoi` rỗng, `null`, sai kiểu | ra `DO` ở D1 | như trên | N14b (h) | `Q4_lease_cuoi_rong_la_co` |
| 10 | `lease_cuoi` vắng nên không được nhận là M8 | nuốt | nhận diện Q4.4 | N14b (i) | `Q4_m8_thieu_lease_cuoi_bo_qua` |
| 11 | M8 có mức đỉnh không phải mapping | nuốt | như trên | N14b (k) | `Q4_m8_khong_mapping_bo_qua` |
| 12 | YAML hỏng, khoá `lease_cuoi` không ở cột 0 | nuốt | dấu M8 | N14b (l) | `Q4_m8_dau_chi_cot_0` |
| 13 | M8 trong rào không nhãn | nuốt | nhãn dữ liệu | N14b (m) | `Q4_m8_nhan_rong_bo_qua` |
| 14 | M8 trong rào nhãn `json` | nuốt | như trên | N14b (n) | `Q4_m8_nhan_json_bo_qua` |
| 15 | biên nhận có `schema` rỗng, `null`, sai kiểu, vắng | nuốt | ứng viên Q4.5 | N16b (a) | `Q4_schema_rong_bo_qua` |
| 16 | như 15, khối không còn chữ `don_rac.v1` | nuốt | bỏ lọc trước theo chữ | N16b (a) | `Q4_don_rac_loc_chu_truoc` |
| 17 | `schema` đệm khoảng trắng | nuốt | Q4.5 bước 2 | N16b (b) | `Q4_schema_dem_bo_qua` |
| 18 | biên nhận có mức đỉnh là mảng, chuỗi | nuốt | như trên | N16b (c) | `Q4_don_rac_khong_object_bo_qua` |
| 19 | biên nhận `packet` là `0`, số âm | nuốt | Q4.5 bước 1 | N16b (d) | `Q4_packet_khong_duong_bo_qua` |
| 20 | biên nhận `packet` rỗng, vắng, sai kiểu | đúng | Q4.5 bước 4 | N16b (e) | `Q4_don_rac_packet_rong_bo_qua` |
| 21 | `che_do` rỗng, vắng, sai kiểu | đúng | Q4.5 bước 2 | N16b (f) | `Q4_che_do_rong_bo_qua` |
| 22 | `che_do: "chay_kho "` | đúng | như trên | N16b (g) | `Q4_che_do_dem_bo_qua` |
| 23 | `dot: null` che `che_do` rỗng | nuốt | bước 2 đứng trước bước 3 | N16b (h) | `Q4_dot_null_truoc_che_do` |
| 24 | `dot: null` che `packet` rỗng | nuốt | Q4.5 bước 3 | N16b (i) | `Q4_dot_null_bo_kiem_packet` |
| 25 | `dot` vắng bị đọc như `null` | r1 không nói rõ | như trên | N16b (k) | `Q4_dot_vang_la_null` |
| 26 | `dot` là `""`, `0`, `false` bị đọc như `null` | đúng | như trên | N16b (l) | `Q4_dot_rong_la_null` |
| 27 | biên nhận trong rào không nhãn | nuốt | *sai khuôn* | N16b (m) | `Q4_don_rac_nhan_rong_bo_qua` |
| 28 | biên nhận YAML (`8000643195` thật) | nuốt | *sai khuôn* | N16b (n) | `Q4_don_rac_nhan_yaml_bo_qua` |
| 29 | biên nhận YAML của packet land trước cổng D5 (#1507, #1509) | ngược | mốc so của *sai khuôn* | N16b (o) | `Q4_sai_khuon_luon_chan` |
| 30 | log lệnh trong rào không nhãn | ngược | mẫu `schema` | N16b (p) | `Q4_don_rac_log_la_ung_vien` |
| 31 | `mien_cong:` không có gì theo sau | r1 không nói rõ | Q4.6 | N17 (m) | `Q4_mien_rong_loi_chi_so` |
| 32 | dòng miễn chỉ hiện ra sau khi che HTML, che mất lời miễn cũ còn đúng | nuốt | Q4.6 | N17 (n) | `Q4_mien_chu_truoc_dong` |
| 33 | `login` rỗng làm comment mang M8 bị coi là của người lạ | nuốt | Q1.5 | N19 | `Q1_login_rong_la_nguoi_la` |

### 13.2 Cả lượt, theo lớp

| class_slug | mức ở lượt 1 | cách vá ở r2 | ca đóng |
|---|---|---|---|
| `trich-m8-don-rac-va-mien-cong-khong-kha-thi` | **P2** `F03`; P3 | Q4.0 đặt bất biến: chỉ giá trị đúng kiểu, khác rỗng, đúng mẫu mới được bỏ một khối. Q4.4, Q4.5 viết lại thành thứ tự đánh số, mẫu cho phép thay phép so khác; *sai khuôn* cho biên nhận YAML. P3: `mien_cong:` trống ra `canh_bao`; `<!-- x --> mien_cong:` không neo | 13.1: N14, N14b, N16b, N17 (m)–(n), N19; đo thật #1507, #1846 ở 6.1 |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | P3 | `html_url` và `issue.json` không phải object ở N18; `id: 0` ở N19; `<dir>` là symlink, tiêm được trên mọi nền, ở N21; vế đỏ về khối `nang_tran` ở N31 | N18 `Q1_issue_khong_object` `Q1_bo_kiem_url_issue`; N19 `Q1_nhan_id_0`; N21 `Q1_bo_kiem_symlink`; N31 |
| `write-set-tran-adr0053-va-tham-quyen-e5` | P3 | mục 7: trần tệp 4 theo số dòng r2, vẫn CHƯA DUYỆT; mục 8: land nhánh H1 cần E2 M7; mục 4: nêu tên `#1578`, `#1695`; mục 10: hàng riêng cho `tim-lease-…` | N31; đo numstat; chủ kho duyệt băm |
| `hop-dong-cli-readback-va-goi-cong-chua-khep` | P3 | Q1.6: `--lay` gặp PR ⇒ mã 10, không ghi `<dir>`; QR.1 tách `git_loi` với `kho_nong`; QL.3 bác tên toàn khoảng trắng; QL.4 chốt khi nào `nha_lease` là `None`; Q5.1 `--lease` là đường dẫn tệp; Q5.3 so và chép dòng `THIẾU` sau khi bỏ tiền tố | N21 `Q1_lay_nhan_pr`; N7 `QR_rev_parse_loi_la_nong`; N9 `QL_nhan_ten_khoang_trang`; N10 `QL_nha_lease_tho`; N24 `Q5_truyen_doi_so_lease`; N22 `Q5_giu_tien_to_thieu` |
| `so-do-nen-troi-va-sai-so-l1-l5` | không có finding | r2 tự sửa một số sai của r1: 3 trong 6 khối `yaml` có chữ `don_rac.v1` là biên nhận, không phải M8; đo lại hàng *tổ tiên* theo H1, S2 | mục 1, các hàng **(r2)** |
| `sai-luat-hieu-luc-adr0062` | không có finding | Q2 giữ nguyên | N1–N6 |
| `tim-lease-va-ref-mu-sau-don-rac-d4` | không có finding | ở A2 (mục 4) | N7–N10 |

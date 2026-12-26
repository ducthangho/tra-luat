tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
---
kieu: dac_ta_packet
packet: KIEM-DONG-WP-GATE-A2
packet_id: kiem-dong-wp-gate-a2
revision: 2
thay_the_revision: 1
packet_issue: 1879
review_class: sensitive
continuation_base: 679d621a0f2a48bc47a15afc313e052aace76070
windows: required
trang_thai: nhap
---

# kiem-dong-wp-gate-a2 r2 — tự tìm lease của Issue N trên toàn tập ref cho bộ thu `kiem-dong-wp`

> **A1** (#1878, land tại `679d621`) nhận lease qua `--lease`. **A2** (packet này) cho phép vắng `--lease`: một hàm `tim_lease` cắm vào mối
> nối QL.4 của A1, quét lease của Issue N trên mọi nhánh và tag `luu-tru/*` của máy chủ rồi trả `<OID40>:<đường dẫn>`. Có `--lease` thì mọi
> thứ y như A1. Schema đầu ra, thứ tự bước, mã thoát không đổi. **Lát B** (workflow `issues: closed`, E5) vẫn ở ngoài.

**`nguon_cap_viec`:** https://github.com/ducthangho/tra-luat/issues/1879, tách từ #1864 theo `ADR-0069` Q3 mục 2; mục sổ tách:
https://github.com/ducthangho/tra-luat/issues/1864#issuecomment-8024265232. Quyết định còn hiệu lực từ #1864: G2 (Q1–Q8 theo khuyến nghị)
`issuecomment-8020087743`; G4 (họ Opus mức cao trở lên thi công, agy Helium review theo lớp) `issuecomment-8020088319`. Lần nâng trần G5
`issuecomment-8020115394` và khối `nang_tran` của A1 **không** mang sang (mục 7).

**Tài liệu gốc.** *Đặc tả A1* là `ops/specs/kiem-dong-wp-gate-a1-r2.md` tại `e6971a856499322a007767c85560a3567547c471`, sha256 bắt đầu `2bbfde35`.
Các mã Q1, Q2, Q4, Q5, QR, QL, mục 2.1 dùng ở đây là của tệp ấy và giữ nguyên nghĩa. *Verdict lượt 3* là
`ops/reviews/kiem-dong-wp-gate-spec-review-3-antigravity/VERDICT.md`. *Verdict A2 lượt 1* là
`ops/reviews/kiem-dong-wp-gate-a2-spec-review-1-antigravity/VERDICT.md` tại `3cc762087add1e0dcea03887b0d9d029d4614dfe`.

**r2 so với r1.** r1 (`f6792f293fc998e84e5ff79789dfb6995b39765f`, sha256 bắt đầu `293909b8`) giữ nguyên trong kho. r2 vá ba lớp mà verdict A2 lượt 1 nêu, theo lớp chứ không
theo từng biểu hiện; bảng xử lý ở mục 13. Phạm vi, `muc_tieu` và schema đầu ra không đổi.

## 0. Cách chạy

- **Executor** `claude`, đường subscription, model theo G4. Lệnh, env gỡ khoá API, `--permission-mode acceptEdits`, `--effort high` trở lên và Trust
  Folder đúng như mục 0 của đặc tả A1, với `--expected-head` là `continuation_base` ở trên. A2 không ghi `.claude/**`, nên không có tệp vá áp tay.
- **Reviewer** `google_antigravity`, họ `gemini`, model theo G4, qua `launcher.py run`. Sandbox của nó có thể không có mạng, nên phiên điều phối đưa
  sẵn: một mirror đủ `refs/heads/*` và `refs/tags/luu-tru/*`, danh sách `<OID>\t<ref>` lúc chụp, và readback JSON thô của các Issue ở mục 6.1.
- **Nhánh.** Đặc tả và lease ở nhánh `ops/` riêng; lease ghim đặc tả bằng `spec_ref` (`ADR-0063`) và chép khối `nang_tran` của mục 7. Mã rẽ từ
  `continuation_base`.

## 1. Phép đo nền

**H** = `679d621a0f2a48bc47a15afc313e052aace76070`: `continuation_base`, và `master` trên máy chủ (đọc lại lúc 20:58:46Z 24-12-2026).
**R\*** = tập ref của máy chủ lúc 2026-12-24T20:38:27Z; sha256 của danh sách `<OID>\t<ref>\n` xếp theo tên ref là
`d65cec29fc8df4921a0629208bad0edee878b8bd59ede9a7acaf7e44f8c2ac94`. **P** = bản mẫu của mục 2 chạy trên R\*, không lưu trong kho. **G** = REST GET:
6.000 comment từ 2026-11-14T18:09:33Z tới 2026-12-24T20:38:16Z, trích M8 và `nha_lease` bằng chính hàm `_khoi_cua`, `_khoi_m8`, `thu_don_rac` của A1 tại H.

**B′** = tập ref thay thế mà r2 đo trong khoảng 21:40Z–21:59Z 24-12-2026. Packet của lượt soạn r2 cấm gọi GitHub, nên r2 không fetch lại; clone của nó có đủ 1.029 tag
`luu-tru/*` nhưng chỉ có tên của vài nhánh. B′ gồm 1.029 tag ấy, `master` = H, 326 commit đầu mút của kho object mà không tag nào trỏ tới, và `refs/heads/ops/wp1547-r2-spec` =
`62ef68df`: 1.357 ref, 1.528 blob. B′ **không phải** R\*: nó có thể thừa đầu nhánh đã xoá và thiếu đầu nhánh đã là tổ tiên của ref khác. **P2** = bản mẫu viết lại theo luật r2, chạy trên B′.

Hàng ghi nguồn R\*, P, G là số của r1. Reviewer lượt 1 đo lại trên mirror 1.547 ref (R\* cộng hai nhánh mới) và khớp các hàng về tập ref, `ops/leases`, `_yaml_cay`, neo, `packet_issue`,
`role`, giờ cấp, #1547. Các hàng cần G, máy chủ hay ASUS chưa ai đo lại (mục 11).

| đo cái gì | cách đo | kết quả | nguồn |
|---|---|---|---|
| tập ref so bộ đệm | `git fetch --prune` đủ hai refspec, rồi so TẬP cặp (ref, OID) của `ls-remote` với `for-each-ref` | 1.545 = 1.545, thiếu 0, thừa 0; 516 nhánh, 1.029 tag, 34 dòng `^{}`; không nông | R\* |
| đầu ref và `ops/leases` | `cat-file --batch-check` với `<oid>^{commit}` và `<oid>:ops/leases` | 1.545 / 1.545 là commit; 1.498 cây, 47 vắng, 0 loại khác; 718 cây khác nhau | R\* |
| mục trong `ops/leases` | đọc mọi cây | mode `100644` tất cả, 0 symlink, 0 thư mục con; đuôi `.yaml` và `.nhap`, 0 `.yml`; 1.524 blob `.yaml` khác nhau, 0 blob ở hai đường dẫn | R\* |
| blob `_yaml_cay` bác | gọi hàm của cổng tại H trên 1.524 blob | **89**: **76** vì anchor/alias, **13** vì khoá trùng hay không phải chuỗi. Con số 88 của verdict lượt 3 gộp hai loại này và đo trên tập ref khác | H, R\* |
| Issue có blob mang neo | như trên | 18 Issue; ở 10 Issue lease cuối mang neo; ở 8 Issue (#1174 #1178 #1296 #1582 #1595 #1640 #1663 #1707) chỉ lease cũ mang neo | P |
| `packet_issue` | kiểu sau khi đọc | 1.523 `int`, 1 vắng (`411191c2`, `wp-codex-credential-refresh-exec-g1.yaml`; lease anh em của nó thuộc #484); 107 blob viết kiểu JSON `"packet_issue": …` | R\* |
| `role` | như trên | `executor` 1.321 · `reviewer` 156 (68 blob thiếu `revision` hay `generation`) · `operator` 39 · `executor_dispatcher` 5 · `operator_dispatcher` 1 · vắng 2 | R\* |
| `leased_at_utc`, `lease_until`, `lease_expires_at_utc` | như trên | có ở 1.475, 937, 1.524 blob | R\* |
| #1547 | `git log --raw H -- ops/leases/wp1547-r2-g2-claude.yaml` · `merge-base --is-ancestor` | trên H: thêm `bdfada88`, rồi `bdfada88 → f516e521 → cf122307 → 9ad253b1`. `bdfada88` còn ở đầu đúng một ref, `refs/heads/ops/wp1547-r2-spec` (`62ef68df`), và ref ấy là **tổ tiên** của H | H, R\* |
| #1547 khi ref đổi | P chạy bốn tập ref | nhánh cũ còn, đã xoá, hay thành tag `luu-tru/ops/wp1547-r2-spec` ⇒ đều chọn `9ad253b1`; chỉ còn riêng nhánh cũ ⇒ `bdfada88` | P |
| kết quả P cho 383 Issue có lease | chạy mục 2 cho từng Issue | 345 chọn được · 21 `lease_mo_ho` · 14 `lease_hong` · 3 `khong_thay_lease`. Riêng 100 Issue từ #1500: 99 chọn được, 1 `lease_mo_ho` (#1595). P2 trên B′: 383 Issue, 346 · 20 · 14 · 3, và cùng 99 · 1 từ #1500; lệch đúng một Issue dưới #1500 (mục 11) | P; P2 |
| lease được chọn mà cổng không đọc được | `_yaml_cay` trên 345 blob ấy | 12: neo ở #463 #1170 #1187 #1239 #1578 #1643 #1674 #1832 #1840 #1882, khoá trùng ở #334 #1830 ⇒ `lease_hong` ở QL.3 | P, H |
| so với `lease_cuoi` của M8 thật | 79 Issue có M8 đọc được | 63 trùng · 5 trùng khi bỏ chữ M8 viết thêm sau `lease_id` (#1166 #1308 #1350 #1370 #1393) · 5 `lease_mo_ho` (#1236 #1319 #1462 #1466 #1473) · 6 `khong_thay_lease` (#1756 #1819 #1821 #1846 #1847 #1860) · **0 chọn khác** | P, G |
| tắt từng luật của mục 2 | bảng 1.1 | bảng 1.1; hai số 8 và 9 của r1 bị bỏ | P2 |
| cách viết `lease_id` | phân loại dòng ở mức đỉnh của 1.528 blob | 1.421 YAML không nháy, 107 kiểu JSON (`  "lease_id": "…",`); 0 blob có `lease_id` không phải chuỗi | B′ |
| ba cách nhận ra đích bia mộ ở packet khác | 29 cặp (Issue, đích) còn lại sau Q3.9, so ba cách trên blob của Issue khác | đọc YAML: 27 đích, 30 blob, chỉ #1466 và #1595 không thấy · regex `^lease_id: D$`: 26 đích, **trượt #1674** · chuỗi con: 27 đích nhưng 115 blob, tức 85 blob chỉ nhắc tên | P2 |
| giá trị không vô hướng, khoá đỉnh lạ | bộ đọc nới trên 1.528 blob | 0 blob không đọc được, 0 trường không vô hướng, 0 `<<` thật (4 blob nhắc `<<` trong chuỗi) | B′ |
| lịch sử của các đường dẫn nhiều bản | bản ghi `--raw` của Q3.4 | 54 đường dẫn của 40 Issue; chỉ có trạng thái `M` (118) và `A` (58), 0 `D`, 0 `T`; đường dẫn của một Issue dài nhất cộng lại 2.510 ký tự (#55) | B′ |
| A1 thật với lease P chọn | `python3 ops/kiem_dong_wp_gate.py --lay`, rồi `--issue N --lease …`, 20:51Z | #1852 `DAT` · #1788 `DAT` có `CÓ MIỄN: D5` · #1695 `DO` `cong_do`, `D2b oid_khong_tren_remote` · #1446, #1547 `khong_co_m8` · #1578, #1840 `lease_hong` | H, G |
| thời gian, Linux | đọc 1.545 ref và 1.524 blob (11 MB) bằng ba tiến trình `cat-file` · đọc YAML cho một Issue · `git log` cho một Issue | 0,5 s · 1,1–1,7 s (139–189 blob) · tối đa 0,63 s với `--full-history`; trên 40 Issue có tệp từ hai bản trở lên, có hay không cờ ấy đều ra cùng tập bản cũ | P |
| thời gian, Windows | — | **`KHONG_DO_DUOC`**: phiên soạn không có máy Windows. Bước đo: N16 | — |
| bộ test A1 trên nền | `python3 ops/kiem_dong_wp_gate_test.py`, chạy lại ở lượt r2 | rc 0; `CA: 28/28 dat`, `DOT BIEN: 205/205 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (9 dot bien)`, `TONG: DAT` | H |
| mục `MOI` của tệp test | `git grep -n kiem_dong_wp_gate_test H -- .claude/dev/ci_dang_ky_test.py` | đã có ở dòng 89, mẫu không ghi cứng số ca ⇒ A2 không cần sửa `.claude/**` | H |
| ba OID đầu tệp | `cat-file -e <L>:<tệp>` · `cat-file -e <L>^1:<tệp>` · `<L>` trong `rev-list --first-parent H` | cả ba: 0 · 128, cha đọc được · có | H |
| lớp review | `lease_publish._tinh_lop_tu_write_set` trên ba đường dẫn mục 3 | `sensitive`, cả bộ và từng tệp | H |
| người giữ write set | `ai-dang-giu --root . <tệp>` cho tệp 1, tệp 2, ngay sau fetch lúc 20:51:21Z | rc 0, `NGƯỜI_GIỮ 0: không có`, cả hai. Đo lại lúc cấp lease | H |

**Kích thước.** `git diff --numstat H^1 H`: tệp 1 654 dòng, tệp 2 894 dòng, `MOI` 1 dòng. Dự toán của A2, tính dòng thêm: tệp 1 185–215 (bản mẫu r1 khoảng 150 dòng, cộng `SAI_KIEU`,
phép kiểm đích, `ly_do` và chỗ nối); tệp 2 285–325 (100 đột biến, 12 ca, bộ dựng ref). Tổng tệp 1–2: **470–540**, tự nó đã vượt 450 dòng của `ADR-0053` ⇒ mục 7.

### 1.1 Tắt từng luật

*Đổi kết quả* nghĩa là cặp (trạng thái, OID blob được chọn) khác lượt nền; trạng thái là *chọn được* hay một mã lý do. Mỗi hàng chỉ tắt đúng luật ghi ở cột đầu, các luật khác giữ nguyên, chạy
P2 trên 383 Issue của B′. Cột cuối so với số reviewer lượt 1 tự đo bằng bản mẫu riêng trên mirror 1.547 ref.

| tắt | đổi kết quả | trong đó đổi trạng thái | Issue | reviewer lượt 1 |
|---|---:|---:|---|---|
| Q3.4: không bỏ bản cũ | 7 | 1 (#1547 ⇒ `lease_mo_ho`) | #643 #651 #1401 #1507 #1509 #1547 #1802 | 7, cùng danh sách |
| Q3.5: `operator` thành vai bị bỏ | 9 | 8 (trừ #1446) | #1319 #1405 #1409 #1410 #1413 #1416 #1446 #1457 #1562 | 9 |
| Q3.7 mục 1: không lease nào rời; mục 2 giữ | 10 | 10 | #368 #391 #421 #538 #541 #782 #1578 #1655 #1656 #1657 | 10 |
| Q3.7 mục 2: không kiểm đích còn lại; mục 1 giữ | 2 | 2 | #1466 #1595 | chưa tách riêng |
| cả Q3.7 | 12 | 12 | hợp của hai hàng trên | 12, cùng danh sách |
| Q3.8: phép so giờ cấp | 5 | 5 | #238 #297 #324 #1236 #1473 | 5, cùng danh sách |
| Q3.8: phép đòi một `packet_id` | 3 | 3 | #305 #593 #1319 | chưa đo |
| Q3.9 mục 1: `nha_lease` | 2 | 0 | #1695 #1788 | không đo được (thiếu G) |

Hàng cuối: số 2 là của r1, đo với G. P2 chỉ kiểm được nửa không cần G: vắng `nha_lease` thì chọn `99c6a3f3` và `a5ac037b`; đưa commit của ref mang `56a095fd` và `cf983205` làm `nha_lease` thì
chọn đúng hai blob ấy. r1 ghi 8 cho *bản sau* và 9 cho *bia mộ* mà không ghi định nghĩa hay danh sách; không cách tắt nào ở trên cho ra hai số đó.
Vẫn của r1, đo với G: tắt phép so giờ cấp thì #1236 và #1473 chọn sai so với M8.

## 2. Quyết định

### Q3.0 Bất biến

Một blob lease chỉ rời phép xét nhờ một **chứng cứ dương**: khai rõ một Issue khác (Q3.3), đã có bản sau của chính tệp ấy (Q3.4), hay mang vai trong danh sách
bỏ (Q3.5). Trường vắng, `null`, rỗng, sai kiểu không bao giờ là lý do để bỏ. Ngoại lệ duy nhất: blob không đọc được và không có dấu vết của N (Q3.3), vì
nếu không thì một tệp hỏng trên một nhánh bất kỳ khoá bộ thu cho mọi Issue. Luật xét theo thứ tự Q3.2 → Q3.9, riêng Q3.7 mục 2 xét sau cùng; dừng ở luật đầu tiên ra mã lý do.
Dữ liệu lease, dù méo tới đâu, chỉ được dẫn tới một mã của Q3.10; `loi_bat_ngo` vì nội dung một blob là lỗi của mã.

### Q3.1 Lệnh

`python ops/kiem_dong_wp_gate.py --issue N --readback <dir> [--lease <OID40>:<đường dẫn>] [--root .]`. Có `--lease` ⇒ đúng A1, không quét gì. Vắng ⇒ lõi
nhận `tim_lease(root, so, R, nha_lease)`. Vế "thiếu `--lease` ⇒ mã 2" ở N8 của A1 hết hiệu lực, đúng như QL.4 cho phép; mọi luật đối số khác giữ
nguyên.

`R` đã qua QR.1–QR.4 trước khi hàm được gọi: bộ đệm lệch máy chủ, hay `R` khác rỗng mà vắng `refs/heads/master` ⇒ `ref_lech`, không quét. Hai luật ấy thuộc `so_ref()` của A1 và **không** được
viết lại trong `tim_lease`; răng của chúng là `QR_bo_ref_thua` và `QR_bo_kiem_master` đã có. Phần của A2 là: `tim_lease` chỉ đọc các cặp của `R`, không tự liệt kê ref nào.

### Q3.2 Quét

- Với mỗi cặp `(ref, oid)` của `R`: `<oid>^{commit}` phải là commit, không thì `git_loi`. `<oid>:ops/leases` vắng ⇒ ref ấy không có lease; là thứ khác cây
  (tệp, symlink, gitlink) ⇒ `lease_hong`. Đọc theo OID của `R`, không theo tên ref, nên ref đổi giữa chừng không đổi kết quả.
- Đọc cây và blob bằng `git cat-file --batch`, đệ quy vào thư mục con, mỗi cây và mỗi blob khác nhau một lần. Đầu vào của lệnh nằm trong tệp tạm; `git()` của
  A1 nhận thêm tham số ấy, hành vi cũ giữ nguyên khi không truyền. Trần 120 giây và `git_loi` như QR.2.
- Chỉ lấy mục mode `100644` hay `100755` có tên kết thúc đúng chữ `.yaml` hay `.yml`. Symlink, gitlink và đuôi khác (`.nhap`) thì bỏ: QL.1, QL.2 không
  nhận chúng là lease.
- Kết quả là, với mỗi blob, tập bộ ba (tên ref, OID commit đã lột tag, đường dẫn).

### Q3.3 Blob của ai, và bộ đọc YAML

- **Đường nhanh.** Tách byte **chỉ ở `b"\n"`**: không `splitlines()`, không giải mã trước, vì `splitlines()` của chuỗi còn cắt ở `\v`, `\f`, U+0085, U+2028. Byte có chữ `packet_issue` đúng
  **một** lần, ở một dòng khớp trọn `packet_issue:[ \t]*([1-9][0-9]*)[ \t]*(#[^\r\n]*)?\r?`, và số ấy khác N ⇒ blob của Issue khác, không đọc YAML. Mọi dạng khác đều phải đọc.
- **Bộ đọc nới**, chỉ dùng để quét: UTF-8, một tài liệu, mức đỉnh là mapping, timestamp giữ nguyên chuỗi. Nó đọc trên cây node và chỉ dựng giá trị của mười bốn trường ở mức đỉnh:
  `packet_issue`, `role`, `lease_id`, `packet_id`, `revision`, `generation`, `spec_hash`, `spec_path`, `spec_ref`, `spec_sha256_required`, `da_bi_thay_the`, `leased_at_utc`, `lease_until`,
  `lease_expires_at_utc`. Mỗi thứ nó gặp có đúng một cách xử:

  | gặp | xử lý |
  |---|---|
  | giá trị của một trong mười bốn trường là scalar có tag `str`, `int`, `float`, `bool` hay `null` và dựng được | giá trị ấy; alias đọc ra giá trị của neo |
  | giá trị của trường là mapping hay danh sách (kể cả alias vòng), scalar mang tag khác năm tag trên, hay scalar dựng ném lỗi (`!!int abc`) | `SAI_KIEU`: một giá trị đánh dấu duy nhất, băm được, khác mọi giá trị thật. Blob vẫn **đọc được** |
  | một trong mười bốn trường lặp ở mức đỉnh; khoá đỉnh có tag `tag:yaml.org,2002:merge` | không đọc được. Khoá gộp nhận theo **tag**, không theo chữ: `"<<"` trong nháy là khoá thường |
  | mọi khoá đỉnh khác, kể cả khoá lặp, khoá không phải chuỗi (`1:`, `? [a]`) | bỏ qua cả khoá lẫn giá trị, không dựng; alias vòng hay tag lạ ở đó vô hại |
  | mọi ngoại lệ còn lại khi đọc cây, kể cả `RecursionError`, alias không có neo, hai tài liệu, byte không phải UTF-8 | không đọc được |

- **`SAI_KIEU` đi đâu.** Bộ đọc không tự kết luận về nó; luật dùng trường ấy kết luận: ở `packet_issue` ⇒ blob không rõ chủ (dưới đây); ở `role` ⇒ `lease_hong` (Q3.5); ở mười hai trường còn lại
  của một ứng viên ⇒ `lease_hong` (Q3.6). Vì Q3.5 bỏ vai trước Q3.6, lease `reviewer` có `spec_hash: []` vẫn được bỏ. Vì Q3.6 chặn đủ mười hai trường, Q3.7–Q3.9 chỉ còn thấy
  scalar và không phép gom tập nào ném `TypeError`.
- **Quyết định về anchor/alias: bước quét nhận, lease được chọn thì không.** Trong `kiem-dong-wp`, `_yaml_cay` chỉ chạy trên tệp M8 và tệp lease người gọi
  đưa (`cmd_kiem_dong_wp`), và trên lease tại `nha_lease` cùng cha nó (`_d5_lease_until`); nó không thấy blob nào khác. Bác neo ngay lúc quét thì 8 Issue ở
  mục 1 dừng ở `lease_hong` vì một lease cũ, dù lease cuối sạch. Nhận neo ở lease được chọn thì cổng trả `RC_ARG` 2 và người đọc chỉ thấy `cong_khong_ro`. Vì vậy lease được chọn vẫn đi
  qua QL.3 của A1, vốn cùng luật với `_yaml_cay`, và ra `lease_hong` kèm `lease_nguon`. `tim_lease` **không** lùi về lease cũ hơn để tránh neo.
- **Phân loại.** Đọc được và `type(packet_issue) is int`: bằng N thì là *blob của N* (gồm `0x1`, `1_852`, vì QL.3 và cổng cũng nhận), khác N thì là *blob của
  Issue khác*, cùng loại với blob đi đường nhanh. Mọi trường hợp còn lại (không đọc được; `packet_issue` vắng, `null`, `"N"`, `N.0`, `true`, `SAI_KIEU`) là *blob không rõ chủ*: byte có số N
  đứng riêng, tức khớp `(?<![0-9])N(?![0-9])` ⇒ giữ lại như *blob hỏng của N*; không có thì bỏ. Số N chỉ dò ở blob không rõ chủ: `1_852` không chứa chữ `1852`, nên dò trước khi
  đọc là làm rơi lease thật.

### Q3.4 Bản sau của cùng tệp, và #1547

- Với mỗi đường dẫn mang blob của N hay blob hỏng của N: lấy mọi blob ở đầu ref tại đường dẫn ấy, bất kể Issue. Có từ hai blob trở lên thì dựng các cạnh *cũ → mới*
  **riêng cho từng đường dẫn**, từ mọi commit không phải merge tới được từ các đầu ref ấy, không dò đổi tên. Mỗi cạnh là một bản ghi trạng thái `M` có OID cũ khác OID mới và cả hai khác
  `0{40}`; bản ghi `A`, `D`, `T` và bản ghi chỉ đổi mode không sinh cạnh, nên xoá rồi thêm lại không nối hai bản với nhau. Blob X là **bản cũ** khi có blob Y khác ở đầu ref mà từ X đi
  theo cạnh tới được Y, còn từ Y không tới được X. Bỏ mọi bản cũ **trước** Q3.5–Q3.9.
- Lệnh gợi ý, một lần cho cả Issue, đầu vào là OID commit **đã lột tag**: `git --literal-pathspecs -c log.follow=false -c log.showSignature=false log --stdin --no-merges --full-history --raw -z
  --no-abbrev --no-renames --no-color --format= -- <đường dẫn>…`. `--no-merges` viết rõ vì cấu hình `log.diffMerges` của người chạy đổi được mặc định.
- Blob hỏng của N còn lại sau bước này ⇒ `lease_hong`.
- Hai bản rẽ từ cùng một gốc, hay sửa rồi trả lại (X → Y → X), thì không bản nào cũ hơn; chúng đi tiếp tới Q3.9.
- **Quyết định về #1547.** `bdfada88` và `9ad253b1` là hai phiên bản của một tệp, không phải hai lease tranh nhau. Kết quả mong đợi phụ thuộc **đúng một dữ kiện**: chuỗi
  sửa `bdfada88 → f516e521 → cf122307 → 9ad253b1` có trong lịch sử của `master`. Chuỗi ấy nằm ở tổ tiên của H nên không đổi khi dọn ref. Vì vậy
  #1547 chọn `9ad253b1`, `ma_ly_do` khác `lease_mo_ho`, dù nhánh `ops/wp1547-r2-spec` còn, đã xoá hay thành tag. Câu của N20 ở r3 vì thế đúng, còn vế *đồng
  hạng khác danh tính ⇒ `lease_mo_ho`* của Q3(f) chỉ áp cho các bản không có thứ tự.

### Q3.5 Vai

| `role` | xử lý |
|---|---|
| vắng, `executor`, `operator` | ứng viên |
| `reviewer`, `executor_dispatcher`, `operator_dispatcher` | bỏ, **trước** khi kiểm trường nào khác (lease reviewer thường không có `generation`) |
| mọi giá trị khác: `null`, `""`, khác hoa thường, tên lạ, sai kiểu, `SAI_KIEU` | `lease_hong` |

`operator` là ứng viên vì ở cả 8 Issue có M8 mà không có lease `executor` (#1319 #1405 #1409 #1410 #1413 #1416 #1457 #1562), M8 ghi lease `operator` làm `lease_cuoi`. Ở
**#1446**, r1, r2, r4, r5 của cùng packet là `operator`, r3 là `executor`; kết quả là `px-ask-r5-g1-operator`, không phải `lease_mo_ho`. Không ứng viên nào ⇒ `khong_thay_lease`.

### Q3.6 Trường của ứng viên

`lease_id`, `packet_id` là chuỗi `v` có `v == v.strip()` và khác `""`; `revision`, `generation` có `type is int`, ≥ 1; `da_bi_thay_the` vắng, `null` hay chuỗi; và **không** trường nào trong mười hai
trường (mười bốn trừ `packet_issue`, `role`) là `SAI_KIEU`. Ứng viên nào sai một vế ⇒ `lease_hong`, kể cả khi khoá của nó có vẻ thấp hơn: khoá không tin được thì không biết nó có phải lease cuối.

### Q3.7 Bia mộ

*Lease A* là mọi ứng viên còn lại có cùng `lease_id`. *Đích* của A là giá trị `da_bi_thay_the`, sau `strip()`, khác rỗng và khác `lease_id` của A, ở **bất kỳ** blob nào còn lại của A. Cả hai mục dưới
dùng đúng định nghĩa này, kể cả khi Q3.9 chọn một blob không mang đích: bia mộ nói về lease, không về một bản của nó. Ca thật là #1788: blob được chọn `cf983205` không có đích, bản kia
`a5ac037b` có. Trên B′ chỉ xét blob được chọn thì không Issue nào đổi kết quả, nên đây là chọn phía chặt mà không mất gì.

1. Có đích là `lease_id` của một ứng viên khác của N ⇒ A **rời**, dù đích có khoá thấp hơn. Mọi ứng viên đều rời (vòng bia mộ) ⇒ `lease_mo_ho`. Còn lại là các
   lease *đứng*.
2. Khi Q3.8, Q3.9 đã chọn xong một lease A mà A còn đích: **mỗi** đích D phải *thuộc packet khác*, không thì `lease_mo_ho`. D thuộc packet khác khi đủ hai vế:
   - (a) có ít nhất một *blob của Issue khác* (Q3.3) mà bộ đọc nới đọc ra `packet_issue` là `int` khác N và `lease_id` là chuỗi **bằng đúng** D;
   - (b) không blob nào của N có `lease_id` bằng D, kể cả blob đã bị Q3.4 hay Q3.5 bỏ; và không blob hỏng nào của N có byte chứa D.

**Miền** của (a) là mọi blob của lượt quét Q3.2 trên mọi ref, gồm cả blob đi đường nhanh và bản mà tệp ấy đã sửa tiếp về sau; blob không rõ chủ không phải chứng cứ. **Văn phạm** của "dòng `lease_id`" là
YAML do bộ đọc nới đọc, **không có regex**: JSON, nháy đơn, nháy kép, chú thích cuối dòng đều ra cùng một giá trị, còn dòng `# lease_id: D`, văn xuôi, khoá `previous_lease_id…`, `lease_id` ở tầng trong và tiền tố
của D đều không khớp. Regex chịu thụt đầu dòng để bắt JSON thì bắt luôn `lease_id` ở tầng trong của YAML, nên không vá bằng regex. Mã được lọc trước các blob có byte chứa D cho nhanh; lọc sót (D viết bằng chuỗi
thoát) chỉ dẫn tới `lease_mo_ho`.

A đứng ở mục 2 là ca write set chuyển sang packet khác: 27 lease được chọn trên B′ có hình này, trong đó #1674 có đích `wp1729-r1-g1-claude` ở blob `4effd8f7` của #1729, viết kiểu JSON. Ra `lease_mo_ho` là khi
đích là lease của N mang vai bị bỏ (#1466, #1595), hay nó ở một ref đã mất.

### Q3.8 Khoá

- Các lease đứng có từ hai `packet_id` trở lên ⇒ `lease_mo_ho`: khoá của hai packet không so được. Xét **sau** bia mộ, vì #1655, #1656, #1657 đổi `packet_id` giữa chừng
  và nối bằng bia mộ.
- Khoá là `(revision, generation)`, so `revision` trước. `S` là các blob có khoá lớn nhất.
- Có lease đứng ngoài `S` mang `leased_at_utc` **muộn hơn hẳn** mọi blob của `S` ⇒ `lease_mo_ho`: khoá và giờ cấp nói ngược nhau, là dấu của các lát chạy song song (#1236,
  #1473). Giờ cấp chỉ được so khi khớp trọn `YYYY-MM-DDTHH:MM:SSZ`; phía nào thiếu giờ ấy thì không so, vì trong 7 Issue như thế có 3 Issue có M8, và khoá chọn đúng cả ba.

### Q3.9 Đồng hạng

- *Danh tính* là bộ `lease_id`, `spec_hash`, `spec_path`, `spec_ref`, `spec_sha256_required`, tức mọi trường mà Q2 hay D4 đọc ngoài khoá, `packet_id` và hạn; khoá vắng khác
  `null`, và so cả kiểu lẫn giá trị (Python coi `1`, `1.0`, `True` là một). `S` có từ hai danh tính trở lên ⇒ `lease_mo_ho`.
- Một danh tính, nhiều blob (hai bản rẽ nhánh): (1) `nha_lease` khác `None` và `doc_blob(root, nha_lease, <đường dẫn>)` của A1 trả một blob thuộc `S` ⇒ lấy blob ấy. Dùng đúng hàm ấy vì nó đòi commit và
  mode `100644` hay `100755`; symlink có cùng OID blob, blob ngoài `S`, hay commit vắng thì bỏ qua `nha_lease`. (2) Lấy blob có hạn muộn nhất: `lease_until`, vắng hay rỗng thì `lease_expires_at_utc`,
  như `_d5_lease_until`; một hạn không đọc được ⇒ `lease_hong`. D4 đòi hạn đã qua, nên chọn hạn muộn chỉ làm cổng chặt hơn. (3) Cùng hạn ⇒ OID blob nhỏ nhất.
- Không kiểm `nha_lease` có trên máy chủ: nó chỉ chọn giữa các blob đã ở đầu ref của `R`, còn D5 của cổng kiểm phần máy chủ.

### Q3.10 Kết quả

- Trả `<OID commit>:<đường dẫn>` lấy từ bộ (tên ref, đường dẫn) **nhỏ nhất theo byte** trong các bộ mang blob được chọn; OID là của commit đã lột tag.
- `ly_do` của `lease_mo_ho` **và** `lease_hong` do một hàm dựng chung viết: mở đầu bằng số mục của luật đã dừng và dấu hai chấm (`Q3.6: …`), rồi tối đa **5** nguồn `<OID40>:<đường dẫn>`, thừa thì
  ghi số còn lại, để người chạy chép vào `--lease`. Mỗi blob góp đúng một nguồn, do **cùng hàm** chọn nguồn của kết quả ở trên trả; các nguồn xếp theo (đường dẫn, OID blob). Blob nào góp nguồn:

  | luật dừng | blob góp nguồn |
  |---|---|
  | Q3.2 (`ops/leases` không phải cây) | không có blob: `<OID commit>:ops/leases` của từng ref ấy |
  | Q3.4 | mọi blob hỏng của N còn lại |
  | Q3.5, Q3.6 | mọi blob vi phạm luật ấy, không chỉ blob gặp đầu tiên |
  | Q3.7 mục 1 · mục 2 | mọi ứng viên · mọi blob còn lại của A |
  | Q3.8 · Q3.9 | mọi blob của các lease đứng · mọi blob của `S` |

- `tim_lease` ném `KhongDoDuoc("<mã>", …)` với mã viết thẳng thành hằng chuỗi, vì `rkdw_dau_ra` của A1 quét chữ ấy trong mã nguồn; nó không ghi `canh_bao`: mối nối QL.4 không chở danh sách ấy.
- Mục 2.1 của A1 giữ nguyên mọi khoá. Hai mã giữ chỗ `khong_thay_lease`, `lease_mo_ho` nay được phát; không thêm mã nào khác.

## 3. `write_set`

1. `ops/kiem_dong_wp_gate.py`
2. `ops/kiem_dong_wp_gate_test.py`
3. `ops/specs/kiem-dong-wp-gate-a2-r2.md` (tệp này; chỉ lượt soạn đặc tả ghi, ở nhánh `ops/`; executor không sửa)

r1 không nằm trong `write_set`: nó đã đóng ở nhánh `ops/` và không vào PR mã.

## 4. `ngoai_pham_vi`

- `.claude/**`: `MOI` đã có mục (mục 1). `.claude/dev/packet_loop.py`, `ops/lease_publish.py`: không sửa. Nới `_yaml_cay` để cổng đọc được lease có neo là việc của
  packet khác; tới lúc ấy 12 Issue ở mục 1 ra `lease_hong`.
- Nghĩa của Q1, Q2, Q4, Q5, QR, QL.1–QL.3 và mục 2.1. A2 không đọc M8 trong lúc tìm lease: thứ tự Q5 của A1 đặt lease trước M8.
- Lát B, slug `an-ninh-workflow-va-vong-lap-dong-mo`.
- Chữa lease cũ (neo, khoá trùng, thiếu trường) và M8 viết `lease_cuoi` kèm chữ khác.

## 5. `muc_tieu` (mục k chiếu vào tệp k của mục 3)

1. `ops/kiem_dong_wp_gate.py`: `tim_lease()` cùng các hàm con của Q3.2–Q3.10; `git()` nhận đầu vào; `doc_doi_so()`, `main()` cho phép vắng `--lease`.
2. `ops/kiem_dong_wp_gate_test.py`: mười hai ca N1–N12 và 100 đột biến của chúng. Ở phần A1 chỉ được sửa bốn chỗ: bỏ vế thiếu `--lease` của `rkdw_lease_doi_so` cùng đột biến
   `QL_thieu_lease_la_10`; thêm hai mã vào tập `KDD` của `rkdw_dau_ra`; `SO_DOT_BIEN` thành 304; chữ neo của đột biến nào bị A2 đổi dòng, giữ nguyên tên, ca đích và nghĩa.
   Đường dẫn trong kho giả phải qua chốt `TEN_WIN`.
3. `ops/specs/kiem-dong-wp-gate-a2-r2.md`: hợp đồng đóng băng; `spec_hash` của lease là sha256 của tệp này.

## 6. `nghiem_thu`

N1–N12 là ca trong tệp 2, chạy trên kho git tạm có remote bare, N = 1. Mỗi đột biến chạy riêng ca cùng hàng và phải làm ca ấy đỏ bằng `TinHieuChotCa`. Trừ khi ghi khác, mọi vế
gọi không có `--lease`; vế "chọn X" kiểm `lease_blob`, `lease_id` và quyết định `DAT`; vế ra mã lý do kiểm nhật ký cổng giả có 0 lời gọi. Vế mà đột biến làm lọt một ngoại
lệ thì khai trước tên lớp ngoại lệ, để nó không thành `HONG`. Ba luật dựng vế:

- **QL.3 không được che.** `doc_lease` của A1 cũng trả `lease_hong` cho lease sai trường. Nên vế ra `lease_hong` vì Q3.2–Q3.6 luôn đặt lease sai cạnh một lease đúng khoá (2, 1), để đột biến nuốt lỗi ra
  `DAT`; vế hạn hỏng của N11 đã có sẵn blob lành cùng khoá. Mọi vế ấy kiểm `lease_nguon` là `null`. Riêng N5 vế *lease cuối có neo* đòi ngược lại: `lease_nguon` khác `null`.
- **Vế "gọi thẳng"** gọi `tim_lease(kho, so, R, nha_lease)` của mô-đun với `so` và `R` do ca đưa; dùng khi cần N khác 1 hay cần `R` khác ref cục bộ.
- **Không trùng neo.** Luật đã có đột biến ở A1 thì vế của A2 chỉ ghim đường nối và ghi tên đột biến A1 giữ răng. Mỗi đột biến A2 phải có ít nhất một vế mà chỉ nó làm đỏ, hoặc sửa một chốt mà không đột biến
  nào khác cùng hàng sửa.

| # | ca và các vế | luật | đỏ khi (đột biến) |
|---|---|---|---|
| N1 | `rkdw_tim_tu_dong`: vắng `--lease` ⇒ JSON trùng byte với lượt có `--lease` bằng `lease_nguon` của nó; có `--lease` trỏ lease khoá thấp trong khi kho có lease khoá cao ⇒ dùng đúng đối số | Q3.1 | `Q3_lease_van_bat_buoc` · `Q3_co_lease_van_tim` |
| N2 | `rkdw_tim_ref`: lease chỉ ở tag `luu-tru` nhẹ ⇒ chọn; chỉ ở tag chú thích ⇒ chọn, OID trả về là commit; gọi thẳng với `R` thiếu một nhánh mà kho cục bộ có và nhánh ấy mang khoá cao hơn ⇒ lease của `R`; ref không có `ops/leases` ⇒ đi tiếp; `ops/leases` là tệp ⇒ `lease_hong`; tag `luu-tru` trỏ blob ⇒ `git_loi`; `cat-file` trả mã 128, hay quá giờ (tiêm) ⇒ `git_loi`. Hai vế ghim đường nối: nhánh cục bộ chưa prune mang khoá cao hơn ⇒ `ref_lech` (răng: `QR_bo_ref_thua` của A1); `R` và bộ đệm cùng vắng `master` ⇒ `ref_lech` (răng: `QR_bo_kiem_master` của A1) | Q3.1, Q3.2, QR.3, QR.4 | `Q3_chi_quet_nhanh` · `Q3_tra_oid_tag` · `Q3_quet_ngoai_R` · `Q3_vang_cay_la_hong` · `Q3_cay_la_tep_bo_qua` · `Q3_dau_ref_la_bo_qua` · `Q3_nuot_loi_cat_file` |
| N3 | `rkdw_tim_cay`: lease khoá cao nhất ở thư mục con; đuôi `.yml`; mode `100755` ⇒ chọn. Symlink mang YAML lease khoá cao hơn; tệp `.nhap` khoá cao hơn ⇒ bỏ | Q3.2 | `Q3_bo_thu_muc_con` · `Q3_chi_yaml` · `Q3_nhan_symlink` · `Q3_nhan_duoi_la` |
| N4 | `rkdw_tim_chu`: blob khai Issue 2, YAML hỏng, có số 1 đứng riêng ⇒ đi tiếp; blob hỏng không khai Issue, có số 1 đứng riêng ⇒ `lease_hong`; blob hỏng không có số 1 ⇒ đi tiếp; chỉ có `10`, `21` ⇒ đi tiếp; `packet_issue` là `"1"`, `1.0`, `true`, `[1]` ⇒ `lease_hong`; vắng (hình `411191c2`) hay `null` ⇒ `lease_hong`; `0x1`, và lease viết kiểu JSON ⇒ chọn; gọi thẳng N = 1852, lease khai `1_852` và byte không có chữ `1852` ⇒ chọn; gọi thẳng N = 2, blob `packet_issue: true` không có số 2 đứng riêng ⇒ đi tiếp; blob hỏng có dòng `# x`, `\f`, `packet_issue: 2` liền nhau trên một dòng `b"\n"`, có số 1 đứng riêng ⇒ `lease_hong`; dòng `packet_issue: 2` nằm trong một chuỗi nhiều dòng, khoá thật `"packet_issue": 1` ⇒ chọn | Q3.3 | `Q3_bo_duong_nhanh` · `Q3_nuot_hong_cua_n` · `Q3_hong_la_cua_moi_n` · `Q3_vet_dinh_so` · `Q3_nuot_issue_sai_kieu` · `Q3_issue_so_bang_khong_kieu` · `Q3_vang_issue_bo_qua` · `Q3_chi_so_thap_phan` · `Q3_do_vet_truoc_khi_doc` · `Q3_tach_dong_rong` · `Q3_dong_dau_la_chu` |
| N5 | `rkdw_tim_yaml`: lease cũ của N dùng neo và alias, lease cuối sạch ⇒ chọn lease cuối; lease cuối có neo ⇒ `lease_hong`, `lease_nguon` trỏ chính nó; lease cũ lặp `revision` (9 rồi 1) ⇒ `lease_hong`; lease cũ đủ trường mà có `<<` mang `da_bi_thay_the` ⇒ `lease_hong`; lease cũ có khoá `"<<"` trong nháy ⇒ đi tiếp; lease cũ lặp `posted_comment_id` ở đỉnh và lặp khoá ở tầng trong ⇒ đi tiếp. Không vô hướng: `reviewer` có `spec_hash: []` ⇒ bỏ; `reviewer` có `revision: !!int x` ⇒ bỏ; ứng viên khoá thấp có `spec_ref: {}`, `leased_at_utc: []`, `lease_until: {}`, hay `spec_path: &a [*a]` (từng tệp một) ⇒ `lease_hong`. Khoá ngoài mười bốn trường, từng tệp một: `1: x` ⇒ đi tiếp; `? [a]`, giá trị `!la y`, giá trị `&a [*a]` ⇒ đi tiếp | Q3.3, Q3.6 | `Q3_quet_bac_neo` · `Q3_bo_qua_lease_co_neo` · `Q3_nhan_khoa_trung` · `Q3_bo_khoa_gop` · `Q3_khoa_gop_theo_chu` · `Q3_trung_khoa_phu_la_hong` · `Q3_sai_kieu_la_khong_doc_duoc` · `Q3_tag_hong_la_khong_doc_duoc` · `Q3_ung_vien_nhan_sai_kieu` · `Q3_khoa_khong_chuoi_la_hong` · `Q3_dung_ca_tai_lieu` |
| N6 | `rkdw_tim_ban_sau`: (a) hình #1547: nhánh cũ giữ bản 1, `master` sửa 1 → 2 → 3, bản 2 không ở đầu ref nào, `spec_hash` khác nhau ⇒ chọn bản 3; (b) xoá nhánh cũ rồi chạy lại ⇒ JSON trùng byte với (a); (c) bản 1 có `generation: 9`, bản sau sửa về 1, cạnh một lease khác khoá (1, 2) ⇒ chọn lease ấy; (d) bản 1 hỏng YAML, bản sau đúng ⇒ chọn bản sau; (e) X → Y → X, hai bản khác `spec_hash` và đều ở đầu ref ⇒ `lease_mo_ho`; (f) bản sau đổi `packet_issue` thành 2, N không còn lease ⇒ `khong_thay_lease`; (g) nhánh cũ giữ X, `master` xoá tệp rồi thêm lại thành Y cùng khoá, khác `spec_hash` ⇒ `lease_mo_ho` | Q3.4 | `Q3_bo_ban_sau` · `Q3_ban_sau_mot_buoc` · `Q3_ban_sau_sau_khoa` · `Q3_ban_sau_bo_ban_hong` · `Q3_vong_sua_bo_ca_hai` · `Q3_ban_sau_chi_cung_issue` · `Q3_canh_qua_xoa` |
| N7 | `rkdw_tim_vai`: `role` vắng ⇒ chọn; `operator` khoá cao nhất (hình #1446) ⇒ chọn; `reviewer`, `executor_dispatcher`, `operator_dispatcher` khoá cao hơn ⇒ bỏ; `reviewer` thiếu `generation`, `packet_id: null` ⇒ bỏ; `role` là `Executor`, `x`, `""`, số, `[executor]` ⇒ `lease_hong`; `role: null` ⇒ `lease_hong` | Q3.5 | `Q3_vai_vang_la_hong` · `Q3_bo_operator` · `Q3_nhan_reviewer` · `Q3_nhan_dispatcher` · `Q3_kiem_truong_truoc_vai` · `Q3_vai_la_bo_qua` · `Q3_vai_null_la_vang` |
| N8 | `rkdw_tim_truong`, luôn có một lease đúng khoá (2, 1) cạnh ứng viên sai: `lease_id` là `null`, `""`, số; `lease_id` hay `packet_id` là `"   "`, `" wp1 "`; với **từng** trường `revision` và `generation`: `true`, `"1"`, vắng, `null`, `0` (trường kia đúng) ⇒ `lease_hong` | Q3.6 | `Q3_nhan_ten_khong_chuoi` · `Q3_nhan_ten_khoang_trang` · `Q3_nhan_bool_khoa` · `Q3_ep_so_khoa` · `Q3_khoa_hong_bo_qua` · `Q3_chi_kiem_revision` |
| N9 | `rkdw_tim_khoa`: (1, 1) và (2, 1) ⇒ (2, 1); (3, 1) và (2, 5) ⇒ (3, 1); hai `packet_id` đứng ⇒ `lease_mo_ho`; hai `packet_id` mà bản cũ có bia mộ trỏ bản mới (hình #1655) ⇒ chọn bản mới; lease khoá thấp có `leased_at_utc` muộn hơn (hình #1236) ⇒ `lease_mo_ho`; `leased_at_utc` vắng, hay là chuỗi sai dạng, ở lease được chọn ⇒ chọn theo khoá; hai giờ cấp bằng nhau ⇒ chọn theo khoá | Q3.8 | `Q3_lay_ban_dau` · `Q3_so_generation_truoc` · `Q3_bo_kiem_packet_id` · `Q3_packet_id_truoc_bia_mo` · `Q3_bo_gio_cap` · `Q3_gio_cap_vang_la_mo_ho` · `Q3_gio_cap_bang_la_muon` |
| N10 | `rkdw_tim_bia_mo`. Mục 1: A, B cùng khoá, A trỏ B ⇒ B; A khoá cao trỏ B khoá thấp ⇒ B; A và B trỏ nhau ⇒ `lease_mo_ho`; A trỏ chính nó ⇒ A; `da_bi_thay_the` là danh sách, số ở lease khoá thấp ⇒ `lease_hong`; là `null`, `""`, `"  "` ⇒ A. Mục 2, vế dương, mỗi vế một tệp lease của Issue 2 mang đích D: `lease_id: D`; kiểu JSON `  "lease_id": "D",`; `lease_id: 'D'  # chú thích`; `lease_id: "D"`; D chỉ ở bản cũ của tệp ấy còn trên một nhánh, bản mới ở `master` đã đổi `lease_id` ⇒ A. Vế âm, D chỉ xuất hiện ở blob của Issue 2 dưới dạng: `# lease_id: D`; văn xuôi trong `granted_on_instruction_readback`; `previous_lease_id_expired: D`; `lease_id: D` ở tầng trong; `lease_id` dài hơn D (`wp2-r1-g1` khi D là `wp2-r1`) ⇒ `lease_mo_ho`. Miền: D ở blob không rõ chủ và không có số 1 ⇒ `lease_mo_ho`; D là lease `reviewer` của N ⇒ `lease_mo_ho`; D vừa ở Issue 2 vừa là lease `reviewer` của N ⇒ `lease_mo_ho`; D không ở blob nào ⇒ `lease_mo_ho`; hai blob của A, `nha_lease` chọn blob không đích, blob kia có đích không thấy đâu ⇒ `lease_mo_ho` | Q3.6, Q3.7 | `Q3_bo_bia_mo` · `Q3_bia_mo_chi_cung_khoa` · `Q3_vong_bia_mo_chon_bua` · `Q3_bia_mo_tro_minh` · `Q3_bia_mo_sai_kieu_bo_qua` · `Q3_bia_mo_rong_la_co` · `Q3_bia_mo_issue_khac_la_mo_ho` · `Q3_bia_mo_vai_bi_bo_la_dung` · `Q3_bia_mo_mu_la_dung` · `Q3_dich_chi_dong_tran` · `Q3_dich_bo_ban_cu` · `Q3_dich_khop_chuoi_con` · `Q3_dich_tang_trong` · `Q3_dich_khop_tien_to` · `Q3_dich_nhan_khong_ro_chu` · `Q3_dich_bo_loai_cua_n` · `Q3_dich_chi_blob_chon` |
| N11 | `rkdw_tim_dong_hang`: hai blob cùng khoá chỉ khác `lease_id`; chỉ khác `spec_hash`; `spec_path`; `spec_ref`; `spec_sha256_required`; `spec_ref` vắng so với `null`; `spec_ref: 1` so với `true` ⇒ `lease_mo_ho`. Hai bản rẽ nhánh cùng danh tính: `nha_lease` trỏ bản hạn sớm (hình #1788) ⇒ bản ấy, cả khi hạn của bản kia không đọc được; `nha_lease` trỏ commit gốc mang blob ngoài `S` ⇒ hạn muộn nhất; `nha_lease` trỏ commit mà đường dẫn ấy là symlink có cùng OID blob với bản hạn sớm ⇒ hạn muộn nhất; không có `nha_lease` ⇒ hạn muộn nhất; `lease_until` vắng ⇒ so bằng `lease_expires_at_utc`; một hạn hỏng ⇒ `lease_hong`; cùng hạn ⇒ OID nhỏ nhất | Q3.9 | `Q3_dt_bo_lease_id` · `Q3_dt_bo_spec_hash` · `Q3_dt_bo_spec_path` · `Q3_dt_bo_spec_ref` · `Q3_dt_bo_sha_required` · `Q3_dt_vang_la_null` · `Q3_dt_bo_kieu` · `Q3_bo_ban_nha` · `Q3_tin_nha_ngoai_s` · `Q3_nha_nhan_symlink` · `Q3_lay_han_som` · `Q3_bo_han_du_phong` · `Q3_nuot_han_hong` · `Q3_hoa_lay_oid_lon` |
| N12 | `rkdw_tim_ket_qua`: blob ở ba ref ⇒ OID commit của ref tên nhỏ nhất; mọi lease của N đều là `reviewer` ⇒ `khong_thay_lease`. `ly_do` của `lease_mo_ho`: mở đầu `Q3.9:`, chứa đủ nguồn của hai lease tranh nhau, mỗi nguồn chạy lại được qua `--lease`; bảy lease tranh nhau ⇒ đúng 5 nguồn và số còn lại là 2. `ly_do` của `lease_hong`: hai ứng viên thiếu `generation` cạnh một lease đúng ⇒ mở đầu `Q3.6:`, chứa đủ hai nguồn ấy, không chứa nguồn của lease đúng, đưa từng nguồn vào `--lease` ⇒ `lease_hong` có `lease_nguon` là nó; bảy ứng viên như vậy ⇒ 5 nguồn và số còn lại 2; một blob hỏng ở hai ref ⇒ nguồn mang OID của ref tên nhỏ nhất (cùng hàm chọn nguồn với kết quả, nên răng là `Q3_ref_ten_lon_nhat`) | Q3.5, Q3.10 | `Q3_ref_ten_lon_nhat` · `Q3_khong_thay_la_mo_ho` · `Q3_ly_do_thieu_nguon` · `Q3_ly_do_khong_tran` · `Q3_ly_do_bo_so_luat` · `Q3_ly_do_bo_so_con_lai` · `Q3_hong_chi_nguon_dau` |
| N13 | `python ops/kiem_dong_wp_gate_test.py` rc 0, stderr rỗng, stdout đúng bốn dòng với `CA: 40/40 dat` và `DOT BIEN: 304/304 bi giet dung ly do`. Tập tên `DOT BIEN` của `--chi-tiet` bằng đúng 204 tên của A1 (205 trừ `QL_thieu_lease_la_10`) cộng 100 tên ở N1–N12 | mục 5.2 | ca đỏ · đột biến sống · thiếu hay thừa một tên |
| N14 | `git diff <continuation_base>...H -- ops/kiem_dong_wp_gate_test.py`: trong phần A1 chỉ có bốn loại sửa ở mục 5.2. `python .claude/dev/ci_dang_ky_test.py` rc 0 trên CI | mục 5.2, QL.4 | một `chot` hay một vế của ca A1 bị nới, bỏ |
| N15 | Đo thật theo mục 6.1. **Ai đo: phiên điều phối**, sau khi có mã, trước review mã | Q3.1–Q3.10 | một hàng lệch bảng mà dữ kiện của hàng không đổi; một Issue *chọn khác* |
| N16 | Thời gian theo mục 6.2, trên Linux và trên ASUS. **Ai đo: phiên điều phối** | Q3.2 | không có số cho một trong hai nền; hiệu trung vị quá 60 giây |
| N17 | Windows M3 `required` theo mục 6.3. **Ai đo: phiên điều phối** trên ASUS | `ADR-0060` M3 | thiếu một vế (a), (b), (c) của M3 |
| N18 | `full_mutant_audit` (`ADR-0060` M9, K7): `ci-dot-bien-du.yml` `success` đúng head, **mọi** job của đúng `run_id`, `run_attempt` `success` | K7 | run hay job đỏ, thiếu, bị bỏ |
| N19 | sha256 của tệp 3 tại `spec_ref` bằng `spec_hash` của lease; `packet_loop._spec_merge` nhận nó với `kiem-dong-wp-gate-a2`, revision 2; mục 3 và mục 5 cùng ba mục; mã không đụng tệp 3; khối `nang_tran` trong lease bằng khối ở mục 7 | `ADR-0053`, `ADR-0063` | sửa một byte đặc tả · đổi revision · thiếu một mục · sửa một trường `nang_tran` |

### 6.1 Đo thật của N15

Trên clone đủ ref vừa `fetch --prune`. **Phần 1**, từng Issue: đo lại *dữ kiện* ở cột cuối trước, rồi `--lay --issue N`, rồi `--issue N` không `--lease`. Dữ kiện còn đúng mà
kết quả lệch ⇒ đỏ. Dữ kiện đã đổi ⇒ ghi dữ kiện mới, suy kết quả theo mục 2 bằng tay rồi so. Hàng nào có `lease_nguon` thì chạy thêm với `--lease` bằng chuỗi ấy: JSON phải trùng byte.

| Issue | mong đợi | dữ kiện quyết định, đo ở mục 1 |
|---|---|---|
| #1547 | `lease_blob` `9ad253b1…`; `khong_co_m8` | chuỗi sửa trong lịch sử `master`; **không** phụ thuộc nhánh `ops/wp1547-r2-spec` |
| #1578 | `lease_hong`, `lease_nguon` kết thúc `wp1578-r3-g2-codex-reissue.yaml` (blob `478c6b2c`) | lease cuối có neo; bia mộ của `wp1578-r3-g2-codex` trỏ nó |
| #1695 | `lease_blob` `56a095fd…`; `DO` như lần chạy tay | hai bản rẽ nhánh; `nha_lease` của đợt 2 |
| #1788 | `lease_blob` `cf983205…`; `DAT`, `dong_cong` có `CÓ MIỄN: D5` | như trên |
| #1446 | `lease_id` `px-ask-r5-g1-operator`; `khong_co_m8` | `operator` khoá (5, 1) |
| #1852 | `lease_id` `wp1852-r3-g1-claude`; `DAT` | một lease |
| #1236, #1473 | `lease_mo_ho` | lát song song, `leased_at_utc` ngược khoá |
| #1462 | `lease_mo_ho` | hai `lease_id` cùng khoá (9, 6), không bia mộ |
| #1466 | `lease_mo_ho` | bia mộ của lease executor trỏ lease `reviewer` của N |
| #1674 | `lease_hong`, `lease_nguon` kết thúc `wp1674-r3-g3-claude.yaml` (blob `5d0c3fdf`) | lease cuối có neo, nên QL.3 bác; đích `wp1729-r1-g1-claude` ở blob `4effd8f7` của #1729 viết kiểu JSON. Ra `lease_mo_ho` là Q3.7 mục 2 trượt JSON |
| #1819 | `khong_thay_lease` | không blob nào khai Issue này |

**Phần 2**, mọi Issue có M8, thu bằng cách của hàng **G** ở mục 1: nạp tệp 1 như mô-đun, gọi `so_ref` một lần rồi `tim_lease` cho từng Issue, với `nha_lease` lấy bằng `thu_don_rac`. Chuẩn so là `lease_cuoi` trên GitHub, độc lập với
lease. Mỗi Issue vào đúng một nhóm: trùng · trùng khi bỏ chữ viết thêm sau dấu cách · ra mã lý do · **chọn khác**. Nhóm cuối phải rỗng. Mốc đối chiếu: 63 · 5 · 11 · 0 ở mục 1.
Bằng chứng (JSON, rc, bảng nhóm) đăng lên #1879.

### 6.2 Đo thời gian của N16

Cùng clone, #1852, mỗi lệnh ba lần xen kẽ: `--issue 1852 --readback <dir>` không `--lease`, rồi có `--lease`. Windows dùng `Measure-Command`, Linux dùng `time`. Ghi sáu số, hiệu của hai
trung vị, số ref và số blob lúc đo.

### 6.3 Cặp lượt Windows của N17

Kịch bản ở ngoài cây, một lần gọi, `git worktree add --detach` cho nền `continuation_base` rồi ứng viên H; ở mỗi cây chạy `python ops/kiem_dong_wp_gate_test.py --chi-tiet` (`py -3` nếu
không có `python`, cùng tên cho cả hai lượt). ID là tên trong dòng `CA`, `DOT BIEN`. **Xanh** khi: (a) mỗi lượt có log, rc và danh sách ID kèm kết quả, ứng viên có đủ 344 ID, nền có đủ 233 ID, cả hai lượt 0 `skipped`, 0
`not_run`; (b) tập ID đỏ của ứng viên nằm trong tập ID đỏ của nền; (c) ca đỏ thuộc write set ⇒ E2. Lượt nền của A1 trên ASUS mất khoảng 6 phút.

**Chạy thử trên nền H:** N1–N12 "chưa làm" (vắng `--lease` ⇒ mã 2); N13 ra `28/28`, `205/205`; N14–N18 đo sau khi có mã; N19 đo được ngay trên tệp này trừ vế lease.

## 7. `nang_tran`

Kích thước không thuộc bốn trục mà `ADR-0069` Q3 bỏ `nang_tran`, nên trần `ADR-0053` vẫn nâng bằng khối này. Khối của A1 gắn với đặc tả A1, không dùng lại.

```yaml
nang_tran:
  ai_nang: ducthangho   # CHƯA DUYỆT. Chỉ có hiệu lực khi chủ kho duyệt băm r2 này kèm đúng khối này (E2)
  can_cu: >-
    Dự toán numstat ở mục 1: tệp 1–2 cần 470–540 dòng thêm (r1: 410–460; thêm 23 đột biến và các vế verdict lượt 1 đòi), tệp 3 là đặc tả nằm trong write_set.
    Tách tiếp không đưa được về 450 dòng: riêng đặc tả đã quá 450 dòng, và mỗi phần của phép tìm vẫn cần cùng bộ quét, cùng bộ dựng ref giả.
  tran_cu: 6 tệp / 450 dòng thêm (ADR-0053)
  tran_moi: 3 tệp / 1.060 dòng thêm, trong đó tệp 1–2 ≤ 560 dòng và tệp 3 ≤ 500 dòng
```

Đo `git diff --numstat <continuation_base>...H` trước review mã; tệp 1–2 quá 560 dòng ⇒ dừng trước review, không cắt ca hay đột biến để lọt trần. Chủ kho không duyệt khối này ⇒ không cấp lease (E2).
Khối `nang_tran` của r1 (3 tệp / 890 dòng) chưa từng được duyệt và hết giá trị cùng r1.

## 8. `luat_dung`

- PROTOCOL §12; `ADR-0069` Q2–Q4; `ADR-0060` M5; `ADR-0053`. r2 là revision đặc tả thứ hai của `kiem-dong-wp-gate-a2`; r1 đã qua một lượt review đặc tả.
- **E2** duyệt băm đặc tả này kèm khối `nang_tran` mục 7 (mang theo: băm, verdict approve, bảng numstat).
- **E2** cấp lease: `NGUOI_CO_THAM_QUYEN` còn đòi chủ kho (mang theo: `ai-dang-giu` cho từng đường dẫn, băm).
- **E2** `kiem-merge` K4 khi đường biên nhận model không đạt và cần human audit (mang theo: H, tree, băm, verdict).
- **E2** duyệt merge M7 neo đúng SHA H (mang theo: kết quả `kiem-merge`, verdict, N15–N18).
- **E2** Windows ASUS offline quá hạn báo của `ADR-0060` M3, hoặc ca đỏ trong write set (mang theo: log hai lượt, tập ID đỏ).
- **E2** không chạy được `full_mutant_audit` (mang theo: run id, lỗi), hoặc model của G4 không có trên đường subscription (mang theo: đầu ra lệnh liệt kê model).
- **E1** bế tắc sau `xet_lai_cach_lam` (mang theo: gốc rễ, phương án đã thử, đề xuất).

## 9. `pham_vi_e`

Không chạm E4, E5: A2 không sửa ADR, PROTOCOL, cổng merge hay cổng lease, không gọi API ghi, và không gì tự chạy nó. Nó chọn đầu vào; cổng của `master` vẫn quyết.

## 10. `hinh_dang_ke_thua`

Theo `ADR-0069` Q3, lớp mà `kiem-dong-wp-gate` (#1864) đã có từ hai lần xuất hiện trở lên tính là đã có **đúng hai** lần khi vào packet kế nhiệm. Lượt review đặc tả 1 của A2 (`dac_ta`, `luot` 1,
`changes_requested`) thêm một lần cho cả ba lớp Issue #1879 giao:

| lớp | lần ở #1864 | kế thừa vào A2 | A2 `dac_ta` lượt 1 | tổng |
|---|---:|---:|---:|---:|
| `tim-lease-va-ref-mu-sau-don-rac-d4` | 3 | 2 | 1 (F02, P2) | **3** |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | 3 | 2 | 1 (F06, P2) | **3** |
| `so-do-nen-troi-va-sai-so-l1-l5` | 2 | 2 | 1 (F07, P3) | **3** |

Mục sổ `xet_lai_cach_lam` cho lần thứ ba của cả ba lớp: https://github.com/ducthangho/tra-luat/issues/1879#issuecomment-8047081965. Lần kế tiếp của mỗi lớp là lần **thứ tư** và cần một mục sổ
mới neo đúng lượt ấy; lần **thứ năm là dừng cứng**, phải tách. Ba lớp khác đã có từ hai lần ở #1864 (`trich-m8-don-rac-va-mien-cong-khong-kha-thi`, `sai-luat-hieu-luc-adr0062`,
`write-set-tran-adr0053-va-tham-quyen-e5`) thuộc phần A1; gặp lại ở A2 thì tính từ hai, và lượt 1 không thêm lần nào. Hai lớp mới của review mã A1, `duong-dan-khong-tuong-thich-windows` và
`ro-token-env-tien-trinh-con-test`, có một lần, giữ slug; chốt `TEN_WIN` và `ENV_PROBE` của tệp 2 vẫn áp cho ca mới.

## 11. `chua_do_duoc`

- Thời gian quét trên Windows (N16); người giữ write set lúc cấp lease; model của G4 còn trên đường subscription hay không.
- **r2 không đo lại trên R\*.** Lượt soạn r2 không fetch và không dùng số nào lấy từ GitHub, nên tập ref sống, G, `ai-dang-giu`, hàng "A1 thật" và thời gian vẫn là số của r1. Bảng 1.1 đo trên B′; so với phép đo độc lập của
  reviewer trên mirror 1.547 ref, ba hàng trùng cả danh sách Issue và hai hàng trùng số. Đó không thay cho một lượt chạy trên ref vừa fetch.
- **B′ lệch R\* ở một Issue.** P2 chọn được 346 Issue và 20 `lease_mo_ho`, P là 345 và 21; Issue ấy ở dưới #1500. P cũng đếm 26 lease có hình của Q3.7 mục 2, P2 đếm 27. Đã thử thêm từng blob cũ của 19 Issue có đích bia mộ xuyên Issue vào một ref và không
  blob nào lật kết quả; nguyên nhân **chưa biết**, có thể do tập ref hoặc do hai bản mẫu khác nhau.
- **Bản mẫu P và P2 không phải mã của A2** và không được lưu. Chúng chỉ cho thấy luật đúng trên dữ liệu thật; răng là N1–N12.
- **M8 chỉ thu từ 14-11-2026.** Issue đóng trước đó chưa được đối chiếu với `lease_cuoi`.
- **Bản sửa chỉ sinh ra trong một commit merge** không có cạnh ở Q3.4. Khi ấy hai bản không có thứ tự và đi tới Q3.9, nên hỏng theo hướng `lease_mo_ho` hay hạn muộn hơn.
- **Lát song song thiếu `leased_at_utc`.** Luật giờ cấp không chạy; 7 Issue, đều dưới #1500. Chọn sai thì D4 đỏ vì khác `lease_cuoi`, và người chạy đưa `--lease`.
- **M8 ghi lease `reviewer` làm `lease_cuoi`** (#1466, 1 trong 79): A2 không bao giờ chọn vai ấy.
- **Đặc tả legacy.** Lease không có `spec_ref` thì Q2.4 đọc thêm đặc tả ở commit A2 trả về. Trong 81 lease như thế có nguồn khớp ở mục 1, `master` hay ref nhỏ nhất luôn khớp; chưa gặp ca chỉ một ref
  khác khớp, nên không có luật riêng. 6 lease khác chỉ có thể khớp ở `head_da_review`.
- **Gia hạn lại sau khi nhả, trên nhánh khác.** Hai bản rẽ nhánh mà `nha_lease` chỉ bản đã rút: A2 chọn bản đã rút dù bản kia còn hạn. Cùng một nhánh thì Q3.4 chọn đúng bản gia hạn.
- **Blob hỏng không khai Issue và không có số N** bị bỏ im lặng (0 blob ở R\*), gồm cả tệp mã hoá UTF-16, nơi số N không đứng liền byte. Khoá `packet_issue` viết bằng chuỗi thoát trong nháy kép cũng lọt đường nhanh nếu tệp còn một dòng khai số khác.
- **Đích bia mộ viết bằng chuỗi thoát** ở lease của packet khác thì phép lọc byte không thấy, kết quả là `lease_mo_ho` (chặn oan, không chọn sai).
- **Chặn oan đã biết.** `411191c2` không khai Issue và nhắc số 355, 484, 972, nên ba Issue ấy ra `lease_hong`. Đưa `--lease` thì chạy được.
- Lease cuối nằm ở ref đã xoá mà không có tag `luu-tru/*`: chỉ thấy được qua bia mộ (Q3.7 mục 2). Không bia mộ thì D4 so với `lease_cuoi` là chốt còn lại.

## 12. Quét lớp: đường vào, luật, ca khoá

**V3 (k)** là biểu hiện thứ k của F02 trong verdict lượt 3, hay của F06 ở hai hàng của lớp `tieu-chi-…`; **A1.4** là bảng chuyển giao ở mục 4 của đặc tả A1; **mới** là đường phiên soạn r1 tự tìm;
**L1** là verdict A2 lượt 1; **r2** là đường lượt soạn này tự liệt kê thêm trước khi vá.

| lớp | đường vào | nguồn | luật | ca khoá |
|---|---|---|---|---|
| `tim-lease-va-ref-mu-sau-don-rac-d4` | #1547: Q3(f) với N20 | V3 (1), A1.4 | Q3.4 | N6 (a), (b); N15 |
| | neo ở lease của Issue khác, ở lease cũ của N, ở lease cuối (#1578) | V3 (2), A1.4 | Q3.3 | N4; N5 |
| | khoá trùng, khoá không phải chuỗi | V3 (2) | Q3.3 | N5 |
| | symlink; `ops/leases` không phải cây | V3 (2) | Q3.2 | N3; N2 |
| | `lease_id` vắng hay sai kiểu; `packet_issue: 1852.0`, `1_852` | V3 (2) | Q3.6; Q3.3 | N8; N4 |
| | `R` khác rỗng mà vắng `master`; bộ đệm chưa prune | V3 (3), A1.4, L1 | Q3.1, QR.3, QR.4 | N2, răng ở `QR_bo_kiem_master`, `QR_bo_ref_thua` của A1 |
| | mã lý do cho vai; #1446 | V3 (3), A1.4 | Q3.5 | N7; N15 |
| | #1695: rút hạn ở nhánh khác | A1.4 | Q3.9 | N11; N15 |
| | lease chỉ còn ở tag nhẹ, tag chú thích; ref chưa prune | r3 Q3(a) | Q3.2, QR.3 | N2 |
| | bản cũ có khoá cao hơn, bản cũ hỏng, sửa rồi trả lại, đổi Issue | mới | Q3.4 | N6 (c)–(f) |
| | M8 ghi lease `operator` (8 Issue); lease reviewer thiếu trường | mới | Q3.5 | N7 |
| | hai packet trong một Issue; đổi `packet_id` giữa chừng (#1655) | mới | Q3.8 | N9 |
| | lát song song cùng `packet_id` (#1236, #1473) | mới | Q3.8 | N9; N15 |
| | bia mộ trỏ vai bị bỏ (#1466), trỏ lease không thấy, trỏ Issue khác, vòng | mới | Q3.7 | N10 |
| | lease không khai `packet_issue` (`411191c2`); số viết `0x…`; kiểu JSON; khoá gộp | mới | Q3.3 | N4; N5 |
| | `spec_ref` vắng khác `null`; `spec_sha256_required` | mới | Q3.9 | N11 |
| | tag trỏ thứ không phải commit; `cat-file` hỏng giữa chừng | mới | Q3.2 | N2 |
| | tên tệp có `\` hay ký tự điều khiển | mới | QL.1 trong `doc_lease` ⇒ `lease_hong` | N8 của A1; git trên Windows từ chối tên ấy nên không dựng ca mới |
| | đích bia mộ ở lease viết kiểu JSON (#1674 → #1729), nháy đơn, nháy kép, có chú thích | L1 | Q3.7 mục 2 (a) | N10; N15 |
| | đích chỉ được nhắc: văn xuôi (#770, #775), chú thích, tiền tố | L1 | Q3.7 mục 2 (a) | N10 |
| | đích ở khoá gần giống (`previous_lease_id_expired`, blob `737b5a18` của #1729); `lease_id` ở tầng trong | r2 | Q3.7 mục 2 (a) | N10 |
| | miền của đích: blob đi đường nhanh, bản đã sửa tiếp, blob không rõ chủ, vừa ở Issue khác vừa là lease của N | L1, r2 | Q3.7 mục 2 (a), (b) | N10 |
| | đích ở blob nào của A: chỉ blob được chọn hay mọi blob (#1788) | L1 | Q3.7 | N10 |
| | giá trị không vô hướng ở `reviewer`, ở ứng viên, ở khoá ngoài; gom tập ném `TypeError` | L1 | Q3.3, Q3.6 | N5; N7 |
| | scalar có tag lạ hay dựng ném lỗi (`!!int x`) | r2 | Q3.3 | N5 |
| | khoá không phải chuỗi; alias vòng; khoá gộp nhận theo chữ thay vì tag | L1 | Q3.3 | N5 |
| | tách dòng rộng hơn `b"\n"` | L1 | Q3.3 | N4 |
| | `1`, `1.0`, `true` bằng nhau khi so chủ, so danh tính | r2 | Q3.3, Q3.9 | N4; N11 |
| | symlink tại `<nha_lease>:<đường dẫn>` | L1 | Q3.9 | N11 |
| | bản ghi `A`, `D`, chỉ đổi mode; đầu vào là tag; cấu hình `log.*` của người chạy | L1, r2 | Q3.4 | N6 (g); phần cấu hình không dựng ca, `--no-merges` viết rõ |
| | nguồn trong `ly_do` khi một blob ở nhiều ref | L1 | Q3.10 | N12 |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | N20 của r3 đòi kết quả mà luật không cho | V3 (1), A1.4 | mỗi hàng 6.1 nêu dữ kiện quyết định | N15 |
| | thời gian quét trỏ tới một bước không đo | V3 (6), A1.4 | mục 6.2 | N16 |
| | đo thật tự so với chính nó | mới | 6.1 phần 2, chuẩn là `lease_cuoi` | N15 |
| | luật không có đột biến; sửa ca A1 để lọt | mới | cột *luật* của mục 6; mục 5.2 | N13; N14 |
| | đột biến chết vì ngoại lệ vô can | mới | khai trước lớp ngoại lệ; tự kiểm phân hạng của A1 | N2; N13 |
| | mệnh đề có luật mà không có vế: JSON và mồi của `lease_id`, `ly_do` của `lease_hong`, `1_852`, không vô hướng, `generation` | L1 | mục 6 | N10; N12; N4; N5; N8 |
| | đột biến trùng neo với A1: `master` vắng, ref chưa prune | L1, r2 | mục 6, luật *không trùng neo* | N2, dùng răng của A1 |
| | QL.3 của A1 cũng ra `lease_hong`, nên đột biến nuốt lỗi vẫn thấy đúng mã | r2 | mục 6, luật *QL.3 không được che* | N4; N5; N7; N8; N10; N12 |
| `so-do-nen-troi-va-sai-so-l1-l5` | "88 blob có neo" gộp hai loại | mới | mục 1: 76 + 13 | chạy lại `_yaml_cay` trên R\* |
| | số đo trên mirror cũ, thiếu ref | A1.4 | mục 1 so tập cặp với máy chủ, băm của R\* | N15 đo lại trên ref sống |
| | số ablation không có định nghĩa, phạm vi, danh sách | L1 | mục 1.1 | chạy lại bảng 1.1 theo định nghĩa ghi ở đó |
| | tập ref thay thế bị đọc thành R\* | r2 | mục 1 định nghĩa B′; cột nguồn từng hàng | mục 11 |

### 12.1 Bảy hàng A1 chuyển sang

| hàng ở mục 4 của đặc tả A1 | A2 chốt |
|---|---|
| #1547: `lease_mo_ho` hay khác | khác: chọn `9ad253b1` (Q3.4) |
| anchor/alias trong lượt quét | quét nhận, lease được chọn thì không (Q3.3) |
| `ma_ly_do` của #1578 | `lease_hong`, có `lease_nguon` (Q3.3) |
| #1547, #1578, #1695 trên ref thật | ba hàng ở 6.1; không Issue nào ra `lease_mo_ho` |
| `R` vắng `master` ở lượt quét | `ref_lech` từ QR.4, trước khi quét; ca riêng ở N2 |
| `ma_ly_do` cho vai, #1446 | `operator` là ứng viên; ba vai bị bỏ; vai lạ ⇒ `lease_hong` (Q3.5) |
| thời gian quét trên Windows | bước đo ở 6.2, đỏ khi thiếu số |

## 13. Xử lý verdict A2 lượt 1

`REQUEST_CHANGES`, 0 P0, 0 P1, 2 P2, 1 P3. Cột cuối là ca hay phép đo làm lớp đóng; bốn nhãn đối chiếu do reviewer lượt 2 xếp.

| class_slug | cách vá | ca đóng |
|---|---|---|
| `tim-lease-va-ref-mu-sau-don-rac-d4` (F02, P2) | **Bỏ khớp dòng.** Q3.7 mục 2 so `lease_id` do bộ đọc nới đọc ra, nên YAML và JSON đi một đường. Chốt miền (a), (b) và phạm vi đích là mọi blob còn lại của A. **Một chỗ xử lý giá trị méo:** Q3.3 thêm bảng "gặp gì, xử thế nào" và giá trị `SAI_KIEU`; Q3.5, Q3.6 kết luận về nó trước khi Q3.9 gom tập. Chốt `b"\n"`, khoá không chuỗi, alias vòng, khoá gộp theo tag, `doc_blob` cho `nha_lease`, cạnh `M` ở Q3.4, nguồn trong `ly_do` ở Q3.10 | N4, N5, N6 (g), N10, N11, N12; N15 hàng #1674. Trên B′, P2 cho #1674 chọn `5d0c3fdf`; regex phẳng cho `lease_mo_ho` |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` (F06, P2) | Mỗi mệnh đề của Q3.1–Q3.10 có vế; ba luật dựng vế ở đầu mục 6 (QL.3 không che, gọi thẳng, không trùng neo). Bỏ hai đột biến trùng neo với A1, thêm 25 | N2: `Q3_quet_ngoai_R` thay hai đột biến trùng neo · N4: `1_852` · N5: sáu đột biến mới về giá trị méo và khoá lạ · N8: `generation` · N10: JSON, mồi, miền, tám đột biến mới · N12: `ly_do` của `lease_hong`. Tổng 77 → 100, `SO_DOT_BIEN` 281 → 304 |
| `so-do-nen-troi-va-sai-so-l1-l5` (F07, P3) | Bảng 1.1 thay hàng ablation: định nghĩa *đổi kết quả*, luật nào tắt, danh sách Issue; bỏ hai số 8 và 9 của r1. Mục 1 tách nguồn R\* (r1 đo) khỏi B′ (r2 đo) | bảng 1.1 trùng reviewer lượt 1 ở *bản sau* (7), *bia mộ* (12 và 10), *giờ cấp* (5), *chỉ `executor`* (9). Còn nợ: chạy trên ref vừa fetch (mục 11) |

Ghi chú P3 kèm F06 cũng đã nhận: hàng #1674 ở 6.1, và 6.3 đòi nền có 0 `skipped`, 0 `not_run`.

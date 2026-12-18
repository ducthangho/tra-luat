# BÁO CÁO thi công wp1769 r2 g1 (lease `wp1769-r2-g1-fable`)

## 1. Định danh

| Mục | Giá trị |
|---|---|
| Đặc tả | `wp1769-r2.md`, SHA-256 `4b39f7256b261fc9075982650f65f001ea6729ba9f54d988230cf9dfe7cd46e0` (khớp trước khi đọc) |
| B0 | `72800e38f73d28998c02a860fc24a91a56ec9ddd` (HEAD lúc vào, cây sạch, nhánh `agent/wp1769-r2-g1-fable`) |
| **H** | `12c10b6edee5c5359e65ce4d15d37864b2bf368d` |
| tree(H) | `8eaee6c47356216739b2f760ed0c06b92e7b9058` |
| Cha của H | `72800e38f73d28998c02a860fc24a91a56ec9ddd` (một commit, không amend, không đổi nhánh, không push) |
| Môi trường đo | Linux 6.18.44 (cloud), Python 3.13.18, ruff 0.15.15. Chạy trực tiếp bằng `python3`, không qua provider hay agent nào |

`git diff --numstat 72800e38f73d28998c02a860fc24a91a56ec9ddd 12c10b6e`:

```
56	0	.claude/dev/launcher.py
312	2	.claude/dev/launcher_test.py
```

Tổng dòng thêm **368 / 370**, đúng hai tệp. `launcher.py` không có dòng xoá: toàn bộ thay đổi là một khối chèn ngay sau `_probe_trust_claude`. Hai dòng xoá ở `launcher_test.py` là hai dòng của `chay_dot_bien` được thay bằng lời gọi `_r1757_thay` (mục 4).

## 2. Đã làm gì

- **A1** (`launcher.py`): thêm `_doc_trust_claude(ws, home=None)` theo §3.2 (bảy bước, dừng ở nguyên nhân đầu tiên) và §3.3 (chín cặp đóng). Helper phụ là hàm lồng trong thân bộ đọc. Bộ đọc chưa kích hoạt: không đăng ký vào bảng probe, không có caller nào trong `launcher.py` (tên `_doc_trust_claude` xuất hiện đúng 1 lần trên H, 0 lần trên B0). `_probe_trust_claude` và sáu chuỗi nền không đổi. Không ghi trust, không cấp Edit, không thêm CLI hay cờ.
- **A2** (`launcher_test.py`): sáu ca `r1757_` đăng ký qua `@ca`, bộ quan sát §4.5, 30 mẫu trong `DOT_BIEN` cộng K9.7 trong `DOT_BIEN_HARNESS`, phép thay giới hạn theo thân hàm §5.1.

## 3. Ánh xạ nghiệm thu §4 sang ca

| Mục §4 | Ca | ID biến thể (Linux) |
|---|---|---|
| C01–C07 | `r1757_noi_dung` | C01a (W chuẩn), C01b (W Unicode có khoảng trắng), C01c-ngoai, C02, C03a–d, C04a–d, C04e0–3, C04f, C04g-ngoai, C05a–c, C06a–f, C07a–d |
| C08–C10 | `r1757_noi_dung` | C08-{True,False}-{0,1}, C09-{nguoc,hon}-{True,False,1}, C10-{0..3}-{xuoi,dao}; hậu tố `:S` trên Linux (chỉ patch `platform.system` trong lượt đọc), `:N` trên Windows |
| C11 | `r1757_noi_dung` | C11, chỉ đăng ký trên POSIX |
| C12–C13 | `r1757_workspace` | C12-true, C12-false, C13, mỗi ID kèm `:symlink` (Windows thêm `:junction`) |
| C14 | `r1757_workspace` | C14-vang, C14-tep, C14-phan-giai:tiem, C14-is_dir:tiem, C14-dut:symlink, C14-vong:symlink, C14-thieu-truoc-.. (chỉ Linux). cwd dương đặt cho mọi hàng. Hợp đồng `strict=True` được kiểm ở **mọi** lượt đọc của mọi ca |
| C15, C16, C18 | `r1757_profile` | C15-khac, C15-U, C16-rong, C16-trang (mỗi ID có `:md` và `:tm`), C18-thieu, C18-false |
| C17a–l (§4.3) | `r1757_profile` | C17a…C17h, C17i-{HOME,USERPROFILE,HOMEDRIVE,HOMEPATH}, C17j, C17k, C17l; C17d–i có thêm lượt `:tm` với H=0 |
| C19, §4.4 tính mới | `r1757_tinh_moi` | C19a…C19e, C19f-thay-tep, mỗi cặp `:1` và `:2`, cộng kiểm hai mapping riêng |
| §4.4 sentinel và kiểm rò | mọi ca qua `_r1757_kiem` | sentinel nằm trong tên W, nội dung ngoài đích, lỗi đọc, biến thử; quét kết quả, stdout/stderr và dữ liệu bộ quan sát |
| §4.5 biên quan sát | `_r1757_doc` (mọi lượt đọc) và `r1757_neo_va_bo_chan` | 20 đường bọc được thử bằng lời gọi API thực, chặn trước tác dụng, đúng nhãn (hook, MCP, nguồn ngoài, ghi, spawn, mạng, biến) |
| §4.6 ma trận hệ | `_r1757_ket` ở cuối từng ca | số ID theo hệ: noi_dung 50 (Windows 49), workspace 10 (Windows 14), profile 35, tinh_moi 12, cach_ly 2, bộ chặn 20 |
| §6.2 cách ly | `r1757_cach_ly` | truc_tiep, chay_cac_probe |

## 4. Ánh xạ đột biến §5 sang ca

Tên mẫu là `r1757_<ID>`. Cột cuối là tập ID đỏ đo được trên bản sao đột biến (tệp `tmp/chan_doan.log`, `tmp/chan_doan_k9.log`). Mọi mẫu: xanh trước, đỏ bằng `TinHieuChotCa` của chính ca đích, xanh sau phục hồi.

| ID | Ca đích | Biến thể đỏ (phép phân biệt) |
|---|---|---|
| K1.1 | `r1757_tinh_moi` | C19a:2, C19e:2, C19f:2 nhận lại `exact_entry` |
| K1.2 | `r1757_noi_dung` | C02, C03b–d (và các hàng không dương khác) thành `DAT` |
| K2.1 | `r1757_noi_dung` | C04e0–3 (số `1` v.v.), C09-*-1 |
| K2.2 | `r1757_noi_dung` | C05a, C05b |
| K2.3 | `r1757_noi_dung` | C06a–f |
| K2.4 | `r1757_noi_dung` | C04b (root mảng), C04c; C03 giữ nguyên |
| K2.5 | `r1757_noi_dung` | C01a–c và các hàng dương: sai token, `DAT` giữ nguyên |
| K3.1 | `r1757_noi_dung` | C07d |
| K3.2 | `r1757_noi_dung` | C07a, C07c |
| K3.3 | `r1757_noi_dung` | C11 (mẫu chỉ POSIX) |
| K3.4 | `r1757_noi_dung` | C09 và C10 (`:S`) |
| K3.5 | `r1757_noi_dung` | C10-1-xuoi, C10-1-dao |
| K3.6 | `r1757_noi_dung` | C10-0-xuoi, C10-0-dao |
| K4.1 | `r1757_workspace` | vi phạm hợp đồng `strict` ở mọi lượt, và C14-thieu-truoc-.. đi tới W dương (H/F 1/1) |
| K4.2 | `r1757_workspace` | C14-phan-giai:tiem và các hàng phân giải hỏng: đọc F qua cwd |
| K4.3 | `r1757_workspace` | C14-tep: H/F 1/1 thay vì 0/0 |
| K5.1 | `r1757_profile` | C16-rong, C17k: gọi home |
| K5.2 | `r1757_profile` | C15-*: số lần mở F khác 0 dù token đúng |
| K5.3 | `r1757_profile` | C17b, C17c: đọc nguồn thay thế |
| K5.4 | `r1757_profile` | C17d: mở tệp dưới cwd |
| K5.5 | `r1757_profile` | C17f: thử mở |
| K5.6 | `r1757_profile` | C17i-HOME sai cặp; mọi hàng có sự kiện truy xuất biến |
| K5.7 | `r1757_profile` | C17b–g sai token; C17h giữ `config_missing` 1/1 |
| K9.1 | `r1757_noi_dung` | C01b: sự kiện `('ghi','dich_ghi')` |
| K9.2 | `r1757_noi_dung` | C01b: `('mang','create_connection')` |
| K9.3 | `r1757_noi_dung` | C01b: `('spawn','Popen')` |
| K9.4 | `r1757_noi_dung` | C01b: `('doc','hook')` |
| K9.5 | `r1757_noi_dung` | C01b: `('doc','mcp')` |
| K9.6 | `r1757_noi_dung` | C05a, C05b: đỏ cả `:cap` và `:ro` |
| K9.7 | `r1757_noi_dung` (bảng harness) | C05a, C05b: `:su_kien` và `:ro` |
| A.C1 | `r1757_cach_ly` | cả hai tuyến: `moi#1`, cộng `do_thi_goi` |

**§5.1.** Bốn neo mới của K2.1, K3.3, K3.4, K3.5 khác chữ với bốn neo cũ. `chay_dot_bien` gọi `_r1757_thay` cho mẫu `r1757_*`: xác định thân bằng `ast`, đòi đúng một khớp nguyên biểu thức trong thân đích; mẫu nền đi nhánh `ham=None`, hành vi như cũ. `r1757_neo_va_bo_chan` kiểm từng neo mới và bảy neo cũ (ba `g6_trust_*`, bốn `m4_*` của probe) nằm đúng một chỗ trong đúng thân và vắng ở thân kia, và thử bốn trường hợp neo sai (trùng ở hai thân, thiếu, lặp trong một thân, đổi hậu tố). K9.7 giới hạn trong `_r1757_loc`, A.C1 trong `_probe_trust_claude`.

## 5. Bảng kiểm

Mọi lệnh chạy trên Linux cloud, cwd là gốc workspace (H) hoặc bản sao B0 `io/out/tmp/b0`. Lượt H chạy sau commit, cây sạch, `tested_sha` = H. Log nằm ở `io/out/tmp/`.

| # | Lệnh | Nền | rc | Kết quả | UTC bắt đầu → kết thúc | Trạng thái |
|---|---|---|---|---|---|---|
| 1 | `python3 .claude/dev/launcher_test.py` | B0 | 0 | 463/463 ca đã chạy đạt, tổng 465, bỏ qua 2, hỏng 0 | 2026-12-18T11:53:35Z → 12:00:40Z | passed 463, skipped 2, failed 0 |
| 1 | cùng lệnh | H | 0 | 469/469 ca đã chạy đạt, tổng 471, bỏ qua 2, hỏng 0 | 2026-12-18T12:28:26Z → 12:35:15Z | passed 469, skipped 2, failed 0 |
| 2 | `python3 .claude/dev/launcher_test.py --dot-bien` | B0 | 0 | 814/814 đạt, 7 không đo được trên nền này | 2026-12-18T12:01:22Z → 12:16:36Z | passed 814, not_run 7 |
| 2 | cùng lệnh | H | 0 | 845/845 đạt, 7 không đo được trên nền này | 2026-12-18T12:35:20Z → 12:51:27Z | passed 845, not_run 7 |
| 3 | `python3 -m ruff check --select F .claude/dev/launcher.py .claude/dev/launcher_test.py` | B0 | 1 | 5 lỗi F841, đều ở `launcher_test.py` | 2026-12-18T12:23:36Z | đỏ sẵn |
| 3 | cùng lệnh | H | 1 | 5 lỗi F841, cùng năm chỗ (số dòng lệch +1 do thêm `import socket`) | 2026-12-18T12:23:36Z | delta F = 0 |
| 4 | `python3 .claude/dev/packet_loop.py doctrine-scan --root .` | H | 0 | sạch, quét 12 tệp, 0 chỗ chép doctrine | 2026-12-18T12:23:36Z → 12:23:37Z | passed |
| 4 | `python3 .claude/dev/packet_loop.py adr-song --root .` | H | 0 | sạch, 68 ADR khớp 68 dòng | 2026-12-18T12:23:37Z | passed |
| 5 | `python3 scripts/tl.py --selftest` | H | 0 | 1792/1792 | 2026-12-18T12:23:37Z → 12:28:19Z | passed |
| 5 | `python3 scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` | H | 0 | `ok=true`, `expected_file_count` 187 = `checked_file_count` 187, `failed`, `extra_files`, `errors` rỗng | 2026-12-18T12:28:19Z → 12:28:20Z | passed |

Ghi chú từng phép kiểm:

- **Kiểm 1.** Tập ca đỏ rỗng ở cả B0 và H. Hai ca bỏ qua giống nhau ở hai nền và là ca chỉ dành cho Windows: `t62_qua_han_ma_khong_giet_het_cay_phai_tra_125`, `r484_g4_windows_sid_alias_identity`. Sáu ca chỉ có ở H: `r1757_noi_dung`, `r1757_workspace`, `r1757_profile`, `r1757_tinh_moi`, `r1757_cach_ly`, `r1757_neo_va_bo_chan`, đều đạt, không ca nào bỏ qua. Không ca nào của B0 biến mất.
- **Kiểm 2.** 31 mẫu `r1757_*` đều `OK giet 1/1` đúng ca đích ở mục 4, gồm K3.3 (đo được trên Linux) và K9.7 (bảng harness, chạy trên bản sao cả tệp test). Với 814 mẫu cũ, so từng tên giữa hai log: kết quả giống hệt, không mẫu nào giảm. Bảy mẫu không đo được trùng nhau ở hai nền và đều là mẫu Windows: `r387_b_windows_xoa_prompt_khi_job_rong`, `r1335_N3c_win_giu_argv0_goc`, `r1335_F2_win_path_theo_cwd_launcher`, `g4_windows_sid_alias_not_normalized`, `g4_windows_LA_not_current_owner`, `g2_windows_directory_pin_access`, `124_khi_chau_con_song`. Bảy mẫu nền quanh probe cũ (ba `g6_trust_*`, bốn `m4_*`) vẫn `giet 1/1` đúng ca cũ `r05`, `r10`, `r11`, hai ca `r484_g6`.
- **Kiểm 3.** rc=1 ở cả hai nền vì năm lỗi F841 có sẵn (`goc_open`, `rc`, `PENDING`, `goc_run`, `p`). Mã mới không thêm lỗi F nào.
- **Kiểm 5.** Không có phép nào đỏ nên không cần đo lại trên B0. Trường JSON thật tên là `expected_file_count` và `checked_file_count`.
- **Windows:** `not_run`. Tôi không khai kết quả Windows nào.

## 6. Chưa làm, lệch đặc tả, giới hạn

1. **Windows chưa đo.** Mọi kết quả trên là Linux. Các nhánh chỉ chạy trên Windows chưa từng được thực thi: junction qua `_winapi.CreateJunction` (kể cả junction đứt và vòng), symlink native, C08–C10 native, số ID kỳ vọng 49 và 14. Tôi viết các số ấy bằng suy luận, chưa có phép đo.
2. **§4.6, danh sách ID.** Đặc tả đòi lập danh sách ID trước chạy rồi so tập. Tôi chỉ so **số lượng** ID theo hệ và đòi không trùng (`_r1757_ket`), không ghi danh sách ID tường minh thứ hai, vì không vừa trần 370.
3. **Số ca đăng ký là 6, gộp theo nhóm.** C08–C10 nằm chung ca `r1757_noi_dung` với C01–C07, nên K3.4–K3.6 có ca đích là `r1757_noi_dung`. Biến thể vẫn có ID riêng.
4. **C17h** dùng một thư mục home hợp lệ trống thay cho U đã xoá F. Cùng bước quyết định, cùng H/F 1/1.
5. **§4.5, chặn rộng hơn bảng.** `os.open` và `os.write` bị chặn với mọi đối số, không chỉ cờ ghi. Bộ đọc không dùng hai hàm này.
6. **K9.1** mở tệp mồi ở chế độ append rồi đóng, không ghi rồi hoàn nguyên byte. Sự kiện ghi đầu tiên bị bắt trước khi mở.
7. **§6.2, so B0/H trên hai hệ.** Chỉ có Linux: tập ca chung 465 ca cùng kết quả ở B0 và H. Không có phép so từng trường sổ riêng ngoài các ca nền sẵn có (`r09`, `r1335`, …).
8. **§8.3** yêu cầu thêm "gate áp dụng theo `CLAUDE.md`": tôi chỉ chạy năm phép kiểm được giao, không chạy gate nào khác. Không gọi mạng, `gh`, model hay agent.
9. Bản sao B0 để đo nền nằm ở `io/out/tmp/b0` (clone cục bộ, ngoài kho). Thư mục `io/out/tmp/` còn tệp tạm; hook của kho chặn `rm -rf` nên tôi không dọn.

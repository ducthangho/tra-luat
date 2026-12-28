tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# DS1899-TINH-GIET-CHO-PHEP r3 — tính GIẾT của họ ds1899 theo danh sách cho phép

- packet_id: DS1899-TINH-GIET-CHO-PHEP
- revision: 3
- `packet_issue`: 2114
- `review_class`: `sensitive` (`.claude/dev/**`)
- `windows`: `required` (`ADR-0060` M3 bước 2)
- Nền đo: `origin/master` `848aa3963602780333c813b3fe54d7efd031a24c` (merge #2113). Mọi giờ là UTC ngày 28-12-2026. Nền của packet là commit ghi trong lease.
- r1 bị trả ở review đặc tả lượt 1 (C01 P2, C02 và C03 P3); r2 bị trả ở lượt 2 (C01 P2 và C02 P3 vá hờ, C03 đã đóng). Hồ sơ: `review/dt-l1/`, `review/dt-l2/` trong `ops/specs/DS1899-TINH-GIET-CHO-PHEP/` của nhánh đặc tả.

## 1. nguon_cap_viec

Packet kế nhiệm của #1992, tách theo `ADR-0069` Q3 mục 2, phần (2); phần (1) là #2113, đã land. Chủ kho nói trong chat ngày 28-12-2026: "(2) sửa cách tính GIẾT của họ ds1899 theo danh sách cho phép", rồi "Soạn đặc tả #2114".

**Lỗi cần sửa: M01 của #1992.** Khi một đột biến làm CLI sập, `packet_loop.py` có chỗ bắt ngoại lệ rộng rồi trả mã 7 hay 8 kèm tên ngoại lệ. Ca so mã thoát nên đỏ, và `chay_suite` tính cái đỏ ấy là `GIET`. Con số "đột biến bị giết" vì thế có thể gồm cả lần không đo gì.

**Vì sao bốn lượt review của #1992 không đóng được.** Ba bản vá liên tiếp đều nhận diện dấu hiệu sập: mã thoát lạ, rồi tên ngoại lệ có sẵn của Python, rồi tên kết thúc bằng Error, Expired hay Exception. Mỗi lượt lại lộ một tên khác; lần cuối là `Exception` và `decimal.InvalidOperation`. Đó là danh sách cấm. Packet này đảo lại.

### Phép đo nền

| Điều đo | Kết quả |
|---|---|
| Cài `KeyError` vào đầu `_bieu_dien_duong` hay `_ds_duong` trên nền trước #2113 (`b11a2ef0`), rồi trên bản đã land | 8 rồi 9 ca `ds1899_*` ra `GIET` sai, mỗi hàm (Codex đo lại, #2113 review đặc tả lượt 2) |
| Mọi lời gọi `packet_loop.py` của 12 ca `ds1899_*`, trên bản gốc và trên 47 đột biến (46 `ds_*` và `r812_bo_h_check`) | tất cả đi qua một hàm `run`; 10 lệnh; mã 0 luôn có stderr rỗng; mã khác 0 luôn có stdout rỗng, trừ `accept` in trước một câu `gate XANH`; câu từ chối quy về 17 mẫu ở năm mã 2, 4, 7, 8, 11, gồm câu `chốt tạm` do đột biến tự cài |

## 2. Hợp đồng

**Bất biến.** Một ca `ds1899_*` chỉ được tính `GIET` khi đủ hai vế: (a) mọi lời gọi CLI trong suốt ca đã hoàn tất và ra một kết quả có trong bảng cho phép, kể cả lời gọi mà ca đã bắt lỗi rồi đi tiếp; (b) ca đỏ bằng một khẳng định của chính tệp test. Mọi kết cục đỏ khác là `TIN_DUNG_GIA`; một ca xanh mà có lời gọi ngoài bảng hay chưa hoàn tất cũng là `TIN_DUNG_GIA`.

**B1. Bảng cho phép.** `_DS_RA`: với từng lệnh, mẫu stdout khi mã 0; riêng `status` in state nên đòi stdout là một đối tượng JSON, đúng từng ký tự như sản phẩm in (`json.dumps` với `indent=2`, `sort_keys`, cộng một dấu xuống dòng); `NaN`, `Infinity`, khoá lặp và khoảng trắng ngoài đối tượng đều là ngoài bảng. `_DS_TU_CHOI`: với từng mã khác 0, các câu từ chối có chủ đích trên stderr. So trên đầu ra THÔ: giải mã UTF-8 nghiêm (byte hỏng là ngoài bảng), đưa `\r\n` của Windows về `\n`, rồi mỗi kênh phải rỗng hẳn hoặc là đúng một câu của bảng cộng đúng một dấu xuống dòng. Khoảng trắng thừa là ngoài bảng. Mã 0 thì stderr rỗng; mã khác 0 thì stdout rỗng, trừ câu `gate XANH` của `accept`. Phần thay đổi trong câu được giới hạn kiểu (SHA, số, tên provider); không mẫu nào khớp mọi chữ, kể cả phần đuôi. Đường dẫn trong câu không được có ký tự điều khiển, dấu hai chấm hay nháy.

**B2. Một cửa, dấu có trước.** Khi ca đang chạy là `ds1899_*`, việc ĐẦU TIÊN của `run` là ghi vào sổ của ca dấu "lời gọi chưa hoàn tất". Dấu ấy chỉ được gỡ sau khi tiến trình đã trả kết quả và kết quả đã so bảng xong. Kết quả ngoài bảng thì thay bằng dấu ghi lệnh, mã và đầu ra, rồi ném `CliSapDo`. Vì dấu có trước, mọi đường thoát giữa chừng đều để lại dấu mà không cần kể tên từng đường: hỏng khi dựng đối số hay ảnh doctor, không tạo được tiến trình, quá hạn, phép so bảng tự ném lỗi. `chay_suite` đọc sổ khi ca kết thúc, bất kể ca đỏ hay xanh: còn dấu là tín dụng giả. Ca bọc lỗi, gom lỗi hay lờ lỗi đi đều không xoá được dấu. Mỗi ca một sổ mới; `chay_suite` lồng nhau trả lại sổ của ca ngoài khi xong; ca họ khác không có sổ và không bị so bảng. Luật áp cả khi chạy bản gốc: sản phẩm ra câu mới mà bảng chưa có thì ca đỏ và chỉ thẳng tên hai bảng cần cập nhật.

**B2b. Không bắt lỗi, không mở tiến trình riêng.** Mọi hàm mà ca `ds1899_*` gọi tới trong tệp test, tính bắc cầu, không được có `try`, `suppress`, hay tự gọi `subprocess`. Ngoại lệ: `run` và `_g` (chạy `git`, lỗi thì ném) được mở tiến trình; `_ds_ngoai_bang` được bắt `ValueError` khi giải mã; ca tự kiểm dựng lỗi nên được miễn. Phần bên trong `run` không cần xét, vì dấu mở đã canh. Một phép đọc cây cú pháp ở ca tự kiểm canh luật này trên chính tệp test. Nhờ vậy lỗi ở phần dựng kho thử cũng tới được `chay_suite` nguyên dạng.

**B3. Tín hiệu dương.** `ChotDs(AssertionError)` chỉ định nghĩa ở tệp test. Các khẳng định của họ `ds1899` ném đúng lớp ấy. Nhánh `ds1899_` của `chay_suite` chỉ nhận `type(ex) is ChotDs` (không nhận lớp con) và không có `CliSapDo` trên chuỗi nguyên nhân. `AssertionError` thường (của sản phẩm hay của phần dựng kho thử), ngoại lệ khác và `BoQua` không do `OSError` là tín dụng giả.

**B4. `ds1899_nc_ho`.** Ca không còn bắt `TypeError` để coi là giá trị sai. `_nc_hop_le` ném ngoại lệ thì ca vẫn đỏ, nhưng là tín dụng giả. Đột biến `ds_nc_bam_ho`, chỉ chết nhờ ngoại lệ ấy, được thay bằng `ds_nc_nhan_list`: nhận nhầm `["gemini"]`, chết vì trả `True` thay vì `False`.

**Không đổi:** mã sản phẩm; đầu vào và kết quả đòi hỏi của 12 ca sẵn có; 45 đột biến `ds_*` còn lại và đích của chúng; phân hạng của mọi họ ca khác.

## 3. write_set

1. `.claude/dev/packet_loop_test.py`

Bản thử: `ops/specs/DS1899-TINH-GIET-CHO-PHEP/ban-thu-r3.patch` của nhánh đặc tả, 212 dòng thêm trên một tệp. Trong trần của `ADR-0053`, không xin nâng.

## 4. ngoai_pham_vi

- Họ ca khác (`r812_`, `r813_`, `r834_`, `sr1985_`, `wp1174_`…): có thể có điểm yếu tương tự; ghi nợ `TINH-GIET-HO-KHAC-NHAN-SAP`, không sửa ở đây. Đích `ds1899_lease_sai` của đột biến `r812_bo_h_check` vẫn theo luật mới.
- Sản phẩm nuốt một ngoại lệ rồi ra ĐÚNG một kết quả trong bảng (ví dụ `except: return False`). Từ ngoài CLI, việc ấy không khác một lỗi ngữ nghĩa; packet này không phân biệt.
- Mã sản phẩm có chỗ bắt ngoại lệ rộng: không sửa.
- Bộ đột biến của `ops/lease_publish_test.py`: đã đòi `TinHieuChotCa` đúng tiền tố chốt; #2113 T9 đo 0 lần sập trên 63 đột biến.

## 5. muc_tieu

1. (`.claude/dev/packet_loop_test.py`) B1, B2, B2b, B3, B4, ca `ds1899_tu_kiem` và đột biến `t2114_*`.

## 6. nghiem_thu

Ca `ds1899_tu_kiem` chạy các kết cục dựng sẵn qua đúng `run` và `chay_suite`, cộng năm bản sao sản phẩm bị cài lỗi thật, rồi đòi đúng phân hạng của từng cái.

| Vế | Kết cục trong `ds1899_tu_kiem` | Đột biến phải làm ca ấy đỏ bằng `ChotDs` |
|---|---|---|
| Lệch ngữ nghĩa vẫn là `GIET` | `nhan_sai` `tu_choi_sai` `json` `crlf` `accept` `accept_tu_choi` `duong` | `t2114_bo_crlf`; siết nhầm bảng làm 47 đột biến sản phẩm hết bị giết (T2) |
| B1, khớp trọn, đúng mã, đúng lệnh | `cau_la` `ma_tran` `ma1` `kem_loi` `sai_ma` `ma0_kem` `ma0_thieu_dong` `ma0_lenh_khac` | `t2114_stderr_khop_mot_phan` `t2114_bo_ma_thoat` `t2114_stdout_khop_dau` `t2114_bo_dong_cuoi` `t2114_bo_ten_lenh` `t2114_noi_bang` |
| B1, kênh kia rỗng hẳn, UTF-8 nghiêm | `kem_stdout` `stdout_trang` `ma0_stderr` `byte_hong` | `t2114_tu_choi_bo_stdout` `t2114_cat_trang` `t2114_ma0_bo_stderr` `t2114_giai_ma_thay_the` |
| B1, `status` đúng dạng sản phẩm in | `json_hong`, `json_0` tới `json_5`: thiếu hay thừa xuống dòng, khoảng trắng đầu, `NaN`, sai thứ tự khoá, không phải đối tượng | `t2114_bo_dang_json` `t2114_nhan_nan` `t2114_bo_doi_tuong` |
| B1, phần thay đổi có giới hạn | `accept_duoi` `gate_duoi`: khoảng trắng cuối câu; `duong_*`: tab hay `: KeyError` trong đường dẫn | `t2114_noi_duoi_accept` `t2114_noi_duoi_gate` `t2114_noi_duong` |
| B2, so bảng ở một cửa | `cau_la`, `that2` tới `that4`: `Exception`, `decimal.InvalidOperation`, `ValueError` cài vào `_bieu_dien_duong` | `t2114_go_canh` |
| B2, lời gọi không hoàn tất | bốn lỗi (`ngoai_bang` `dung_lenh` `mo_tien_trinh` `qua_han`) × ba cách ca xử lý (`boc` `gom` `lo`), đủ 12; `qua_han` dựng bằng cách thay `subprocess.run` cho nó ném `TimeoutExpired` | `t2114_bo_dau_mo` `t2114_khong_luu_loi` `t2114_bo_dau` `t2114_dau_chi_khi_do` |
| B2b | tệp test thật: 0 hàm vi phạm; ba tệp dựng sẵn có `try`, `suppress`, `subprocess` trong một hàm mà ca gọi gián tiếp | `t2114_bo_cam_try` `t2114_bo_cam_suppress` `t2114_bo_cam_tien_trinh` `t2114_chi_ham_dau` |
| B2, mỗi ca một sổ, không rò | `tu_choi_sai` chạy sau các ca có dấu; sổ của ca ngoài phải trống sau `chay_suite` lồng nhau; `khac_ho_tk` giữ phân hạng cũ | `t2114_dau_khong_xoa` `t2114_khong_tra_lai` `t2114_canh_moi_ho` |
| B3 | `assert_thuong` `boqua` `lop_con` `boc`, `that0`: `AssertionError` cài vào `_ds_hop_le` | `t2114_nhan_assert` `t2114_nhan_lop_con` `t2114_bo_chuoi` `t2114_bo_nhanh` `t2114_bo_boqua` |
| B4 | `that1`: `TypeError` cài vào `_nc_hop_le` | `t2114_nc_nuot_ngoai_le`; `ds_nc_nhan_list` ở ca `ds1899_nc_ho` |

Công cụ đo nằm cạnh bản thử, ở nhánh đặc tả, không vào kho mã.

| Mã | Phép đo | Nền | Bản thử | Làm nó đỏ |
|---|---|---|---|---|
| T1 | 13 ca `ds1899_*` trên bản gốc | 12/12 (chưa có ca tự kiểm) | 13/13 | một lời gọi ra câu ngoài bảng |
| T2 | 46 đột biến `ds_*` và `r812_bo_h_check` chết đúng ca, đúng hạng | 47/47, phân hạng cũ | 47/47; `do_bang.py`, bốn mảnh | bảng siết nhầm hay một đột biến chỉ chết nhờ sập |
| T3 | 35 đột biến `t2114_*` | không áp dụng | 35/35 làm `ds1899_tu_kiem` đỏ bằng `ChotDs` | một chốt của §2 không có răng |
| T4 | cài lỗi vào đầu bảy hàm sản phẩm (`_bieu_dien_duong` `_ds_duong` `_chuan_duong` `_dich_trong_cay` `_nc_hop_le` `_ds_hop_le` `_load`) × tám kiểu (`Exception` `InvalidOperation` `ValueError` `AssertionError` `SystemExit(2)` `KeyError` `TypeError` `CalledProcessError`), chạy 12 ca | 8 hay 9 ca `GIET` sai ở mỗi hàm đã đo | 0 ca `GIET` sai ở mọi lượt; `cai_loi.py`. Hai trên 56 lượt (`SystemExit` ở `_nc_hop_le`, `_ds_hop_le`) làm cả bộ test thoát mã 2, xem §10 | một kết cục sập ra `GIET` |
| T5 | mỗi hàng của bảng được ít nhất một lời gọi thật dùng tới (bản gốc và 47 đột biến) | không áp dụng | 28 hàng (10 lệnh ở mã 0, 17 câu từ chối, câu `gate XANH`), 0 hàng thừa; `do_hang.py`. Lượt đo 20:31Z có 354 lời gọi khác nhau sau khử trùng; số này đổi theo lượt vì đầu ra có SHA và nonce | một hàng thừa, tức chỗ nới không ai cần |
| T6 | `packet_loop_test.py`, mọi ca, gồm ca đòi mỏ neo đột biến khớp đúng một chỗ | hai ca đỏ do máy đo (cột bên) cũng đỏ trên nền | 2082 ca: 2044 đạt, 38 bỏ qua (ca riêng của Windows và ca thiếu điều kiện máy), 0 đỏ. Lượt đầu `wp1174_profile_native_linux` đỏ vì `TMPDIR` ở `/dev/shm`, `r1187_actual_milestone` đỏ vì bản sao kho thiếu `refs/remotes/origin/master`; dựng đúng rồi đo lại thì cả hai đạt | hồi quy ở họ khác |
| T7 | `git diff --check`, `ruff --select F` so với nền, `doctrine-scan`, `adr-song` | sạch, 13 cảnh báo ruff | sạch, 13 cảnh báo ruff | cổng sẵn có |
| T8 | Windows: cặp nền và ứng viên cùng máy (`ADR-0060` M3), các ca `ds1899_*` và 35 đột biến `t2114_*` | chưa đo | chưa đo | ca đỏ ngoài tập đỏ của nền |
| T9 | `do_nhieu.py`: với mỗi dạng đầu ra thật của T5, chèn năm mẩu nhiễu (`KeyError: 'x'`, xuống dòng, dấu cách, tab, dòng đầu của traceback) vào TỪNG vị trí của từng kênh, thêm hay bớt xuống dòng cuối, đổi mã thoát | không áp dụng | 214 dạng, 167653 biến thể, 0 biến thể sai được nhận; 7509 biến thể được nhận ở hai chỗ khai ở §10 | một biến thể sai được nhận |

## 7. luat_dung

- Trần vòng, lời gọi Codex, revision và lớp lặp: `ADR-0069` Q2, Q3, Q4. Trần kích thước: `ADR-0053`.
- Vòng review và approve: `ADR-0060` M1, protocol §12.
- Điểm hỏi chủ kho: E1, E2, E3 theo `ADR-0067` khi phát sinh.

## 8. pham_vi_e

- **E5: không chạm.** Chỉ sửa tệp test; không đụng mã cổng cấp lease, cổng merge hay danh sách thẩm quyền.
- **E4: không chạm.**
- Chủ kho muốn tự duyệt băm (lời ở #2113 và #2114), nên người soạn trình băm sau khi review approve và không tự đóng băng.
- Tệp duy nhất của packet cũng thuộc write set của #2097. Hai packet thi công lần lượt; đo người giữ ngay trước khi cấp lease.

## 9. hinh_dang_ke_thua

| Lớp | Số đếm mang sang | Chỗ packet này tránh |
|---|---:|---|
| `loi-phep-do-thanh-dat` | 2 | từ #1992 (bốn lần). Lượt 1 và lượt 2 của đặc tả này là lần xuất hiện thứ ba và thứ tư (C01, C02), mỗi lần có một mục sổ `xet_lai_cach_lam` trên #2114. r1 và r2 ghi dấu SAU khi thấy kết quả xấu, nên đường nào không tới được chỗ ghi thì lọt; r3 ghi dấu TRƯỚC và chỉ gỡ khi có bằng chứng tốt. T9 thay việc đọc mẫu bằng mắt; B2b đóng đường bắt lỗi trong hàm phụ |

Mỗi lần lớp này xuất hiện lại cần một mục sổ `xet_lai_cach_lam` mới (`ADR-0069` Q4 mục 2).

## 10. chua_do_duoc

- Windows, CI, `full_mutant_audit`: chưa chạy cho bản thử.
- T9 nhận hai loại biến thể, đúng chủ ý: chữ nằm trong một chuỗi JSON của `status` (vẫn là state hợp dạng), và dấu cách trong đường dẫn (đường dẫn thật có thể có dấu cách).
- B2b đọc tên trong cây cú pháp, nên không thấy bộ quản lý ngữ cảnh tự viết có `__exit__` trả về đúng, hay `subprocess` lấy qua `getattr`. Hiện không ca nào làm vậy (Codex đếm ở lượt 2: 291/291 lời gọi CLI đi qua `run`).
- Bảng là bản chép câu của sản phẩm: ai đổi câu từ chối hay câu in ra của mười lệnh ấy phải sửa bảng. Ca đỏ ngay trên bản gốc và chỉ tên bảng, nên lệch không im lặng.
- Sản phẩm gọi thẳng `sys.exit` trong một hàm mà ca nạp vào chính tiến trình test (`_ds_hop_le`, `_nc_hop_le`) thì `chay_suite` không bắt, cả lượt chạy dừng với mã khác 0. Hành vi này có từ trước và không cấp `GIET`.
- Câu `chốt tạm` chỉ do đột biến tự cài; sản phẩm không có câu ấy.
- Lỗi được nuốt thành một kết quả trong bảng (§4) không đo được từ ngoài.

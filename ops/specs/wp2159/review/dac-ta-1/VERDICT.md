## 1. Xác minh đối tượng

- `HEAD` = `aa3bfda6e7913aaf3afa7967e963b76cdb85c9c3`, `origin/master` = `dca610b493d14eb56a55e90ce6ac8d00e0b03112`. `git diff --stat dca610b HEAD` chỉ chạm một tệp, `ops/specs/wp2159-r1.md` (+260).
- SHA-256 của `ops/specs/wp2159-r1.md` = `c32dd4ef…669b405`, khớp băm được giao.
- Số dòng đọc được: `launcher.py` 7853, `launcher_test.py` 22227.
- Khối khai đầu tệp: `ADR-0055@d2e3052…` và `ADR-0053@8ab1007…` đạt đủ ba phép đo của ADR-0053 (`cat-file <L>` rc=0, `<L>^1` rc=128, có trong first-parent của `origin/master`; clone không shallow).
- Tệp không có CR, không có BOM, không có đường dẫn tuyệt đối, không chép con số trần.
- Đối chiếu mã đều khớp:
  - `@_voi_trust_tam` ở `launcher.py:3476`, `a.trust_tam.chot()` ở `:2133`.
  - Bốn khối `except KeyboardInterrupt` ở `:3667`, `:3797`, `:3837`, `:3864`; khối thứ năm ở `tam.go` `:2109`.
  - `so_moi` ở `:3870`, `tam.go()` ở `:3963`, `_ghi_so` cuối ở `:3967`.
  - Bên test: `_TOAN_CUC_CAN_CO_LAP` (`launcher_test.py:2183`) không có `signal`; `chay_dot_bien()` trả `(hong, khong_do)` (`:21904`); tuple đột biến 4 phần tử `("posix", …)` có tiền lệ ở `:18815`.

## 2. Ba lớp kế thừa từ `#2149`

| Lớp | Nhãn | Bằng chứng |
|---|---|---|
| F01 `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | **VÁ HỜ** | Ba cơ chế đã có: đưa SIGINT vào trình xử lý chung (dòng 95–98), cờ `hoan` (114–117), decorator ngoài cùng (124–127). Lớp vẫn còn hai khe, xem N1 và N2. |
| F04 `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | **ĐÃ VÁ THẬT** (với các mục kế thừa) | Đủ lặp chéo (A3, 184–190), pha hoãn (187–188), callable khác (195–196), cảnh báo stderr và giữ `rc` (201), `chup_truoc` (171–174), decorator (175–182), ghi chú `LA_WINDOWS`/`bang`/`finally` (153–156). Các ca còn thiếu cho N1/N2 nằm trong hướng sửa của chính hai finding ấy. |
| F07 `mau-thuan-nho-cau-chu-va-bien-du-tran` | **ĐÃ VÁ THẬT** | Kiểu trường đã chốt (94, 102). M2.3 khớp A2 `r387(h2)` (145–147 so với 171–174). Ước lượng 395 dòng thêm không chép con số trần (213–216). Có thêm một biểu hiện P3 mới, xem N4. |

## 3. Các finding

**N1 — `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` — P1 — khe giữa lúc sinh con và lúc ngữ cảnh biết con**
- **Cơ chế:** decorator chỉ giết cây khi `ctx.p` (hoặc `so.pid`) và `khoa` đã có. Hai khe còn hở:
  - (a) `KeyboardInterrupt` tới sau khi `subprocess.Popen` đã fork, nhưng trước khi `p` được gán vào ngữ cảnh. Cụ thể là bên trong `_phong` (`:365`), lúc Popen đọc errpipe, hoặc ngay sau khi hàm trả về. Popen không giết con khi `__init__` ném lỗi, và con nằm ở session riêng (`start_new_session=True`, `:3658`). Theo M2.2 (dòng 133–134), decorator khi ấy ghi `"bi ngat truoc khi sinh con"`: con sống mồ côi mà sổ khai sai.
  - (b) Khe từ `_phong` trả về tới `khoa = _khoa_danh_tinh(p.pid)` (`:3721–3759`). Khe này gồm `_nhot_job`, khởi động `_BoLocStderr`/`_LayMauSandbox` và `_ghi_so`. Nếu decorator gọi `_giet_cay(pid, None, job)` thì hàm trả ngay `tu choi giet: khong co khoa danh tinh` (`:1559–1560`): con sống, sổ ghi `bi_ngat`.
  - A2(1) không có điểm tiêm nào cho hai khe này.
- **Hướng sửa cả lớp:**
  - Dựng "hoãn có phát lại" quanh đoạn từ ngay trước `_phong` tới khi ngữ cảnh đã có `p` và `khoa`. Tín hiệu tới trong pha hoãn được ghi lại, rồi ném `KeyboardInterrupt` ngay khi tắt hoãn nếu `tin_hieu_dau` còn `None`. Cách khác: chặn bằng `signal.pthread_sigmask` quanh khối sinh con.
  - Trong decorator: `khoa` còn `None` mà đã có `p` thì tự đo `_khoa_danh_tinh(p.pid)` trước khi giết.
  - Thêm ca A2 tiêm ngắt (i) trong `_phong` sau khi Popen đã tạo con, (ii) sau `_phong` nhưng trước khi lấy `khoa`. Mỗi ca đòi con đã chết, kèm đột biến gỡ từng chốt.
  - Rà lại mọi điểm gán tài nguyên vào ngữ cảnh theo cùng câu hỏi: có tài nguyên nào tồn tại mà ngữ cảnh chưa biết không.

**N2 — `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` — P2 — pha hoãn không phủ `tam.chot()` trên các lối ra `Chan`**
- **Cơ chế:** M1.5 (dòng 114–117) hứa không tín hiệu nào cắt ngang `tam.chot()`. Nhưng `hoan` chỉ bật ở pha chốt sổ cuối và ở nhánh except của decorator. Các lối ra sớm bằng `raise Chan` vẫn chạy `tam.chot()` (`:2133`) với `hoan=False`: `:3605`, `:3681`, `:3694`, `:3713`, `:3749`.
- **Hậu quả:** tín hiệu đầu tiên tới lúc đó ném `KeyboardInterrupt` vào `tam.go`, và khối `except (_LoiTrustTam, KeyboardInterrupt)` (`:2109`) nuốt mất nó:
  - trust tạm ở lại trong cấu hình Claude (`tam_trust_da_go=False`);
  - `tin_hieu_dau` đã đặt, nên mọi tín hiệu sau đều bị nuốt;
  - không ghi `tin_hieu_nhan`.
- **Hướng sửa:** bật `hoan` ở MỌI lối ra của thân `lenh_run`, trước khi `tam.chot()` chạy, bằng một `try/finally` trong cùng hoặc đặt cờ trong `_voi_trust_tam`. Thêm ca: `Chan` cộng SIGTERM trong lúc `tam.go`, đòi trust đã gỡ và `tin_hieu_lap == 1`; kèm đột biến bỏ hoãn trên lối ra `Chan`.

**N3 — `m2-hop-dong-du-phong-mo-ho` — P2 — hợp đồng nhánh dự phòng không đóng kín và lệch giữa các nền**
- **(a) Hai mốc mâu thuẫn:** M2.1 bảo cập nhật `thu_muc` vào ngữ cảnh "ngay khi khởi tạo". `thu_muc` có từ `:3565`, trong khi `_ghi_so` đầu tiên ở `:3591`. Còn M2.2 lại dùng `thu_muc is None` làm dấu "chưa qua `_ghi_so` đầu tiên". SIGINT mặc định tới trong khoảng 3565–3591 thì `thu_muc` đã có nhưng `_doc_so` trả `None`. Ca `so is None` không thuộc nhánh nào: dòng 132 đòi `dang_chay`, dòng 138 chỉ liệt kê trạng thái. Hai cách thi công cùng hợp lệ (trả 130 hoặc ném lại) cho hai hành vi khác nhau, và A4 ca cuối (dòng 202) không phân xử được.
- **(b) Windows:** decorator bọc `lenh_run` trên mọi nền. Ctrl-C trên Windows lọt ra ngoài bốn khối sẽ bị decorator bắt, gọi `_giet_cay` (đường Job Object) và ghi `bi_ngat`. Điều này trái với "Windows: … hành vi không đổi" (dòng 223), và không có ca nào đo vì Windows đã được miễn.
- **Hướng sửa:**
  - Dùng một cờ riêng `da_ghi_dang_chay`, đặt ngay sau `_ghi_so` đầu tiên, thay cho phép thử `thu_muc is None`.
  - Ghi rõ nhánh `so is None`.
  - Chốt một trong hai: decorator chỉ ném lại khi `os.name != "posix"`, hoặc sửa dòng 223 và thêm ca mô phỏng nền trên Linux.

**N4 — `mau-thuan-nho-cau-chu-va-bien-du-tran` — P3:** A2(1) (dòng 176) ghi "tại điểm trước `p.wait` khi chưa sinh con". Mệnh đề này tự mâu thuẫn, vì trước `p.wait` thì con đã được sinh (`_phong` ở `:3716`). Nên ghi đúng điểm: sau `_ghi_so` đầu tiên và trước `_phong`.

**N5 — `chua-do-duoc-bo-sot-khe-biet-truoc` — P3:** mục `chua_do_duoc` thiếu hai khe đã biết.
- Khe giữa `_ghi_so` đầu tiên và lúc cài trình xử lý: SIGTERM mặc định ở đó vẫn để sổ kẹt `dang_chay`.
- Cuộc đua đọc–ghi giữa decorator và `stop`: decorator đọc thấy `dang_chay`, `stop` ghi `da_dung`, rồi decorator ghi đè `bi_ngat`. Cùng hình dạng với cặp `:3870`/`:3967` đã có sẵn; A2(2) chỉ đo trạng thái tĩnh trên đĩa.

## 4. Bảng lớp

| Mã | `class_slug` | Mức | Trạng thái |
|---|---|---|---|
| F01 (N1, N2) | `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P1 | **mở** |
| F04 | `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | P2 | đóng (các ca cho N1/N2 đi theo hướng sửa của N1/N2) |
| F07 (N4) | `mau-thuan-nho-cau-chu-va-bien-du-tran` | P3 | mở (P3, không chặn) |
| N3 | `m2-hop-dong-du-phong-mo-ho` | P2 | **mở** |
| N5 | `chua-do-duoc-bo-sot-khe-biet-truoc` | P3 | mở (P3, không chặn) |

Tổng còn mở: 0 P0, 1 P1, 1 P2 (`m2-hop-dong-du-phong-mo-ho`), 2 P3.

## 5. Phân loại Windows theo đúng thứ tự ADR-0060 M3

- **Commit đặc tả này:** bước 1 (làn lưu trữ) không khớp. Bước 2 không khớp, vì diff chỉ có một tệp `*.md` và luật bỏ qua `*.md`. Bước 3 khớp (`ops/specs/**`, là `*.md`), nên **`not_required`**.
- **Packet mã sau này:** bước 1 không khớp. Bước 2 khớp `.claude/dev/**`, nên **`required`**. Chủ kho đã miễn nên ghi `owner_waived`, không ghi `not_required`. Đặc tả dòng 244–245 ghi đúng như vậy.
- Trần kích thước: 395 dòng ước lượng nằm trong trần `sensitive` của ADR-0053 (khối khai hợp lệ). Biên dư hẹp, và bản vá N1/N2 sẽ đội số dòng, nên phải đo lại bằng `numstat`.

KET_LUAN: changes_requested

## 1. Xác minh đối tượng
- `HEAD` = `95a70aba81d8f482569c1a9d8f2cb8c958633a42` (đo bằng `git rev-parse HEAD`). Workspace sạch.
- SHA-256 của `ops/specs/wp2159-r1.md` = `00f4baccc54db1f7f9ee4124a8c5ee6b8ddc1e9c35d3142b1e50f34cc4ba05c5`. Đo trên cả tệp đĩa lẫn `git show HEAD:`, hai bên khớp nhau.
- Diff `dca610b..HEAD` chỉ chạm một tệp `ops/specs/wp2159-r1.md` (+302/−0). Diff `aa3bfda..95a70ab` là +93/−51, cũng chỉ trên tệp ấy.
- Tôi đối chiếu đặc tả với `.claude/dev/launcher.py` tại `HEAD`: `lenh_run` `:3476–3979`, `_TrustTam.go/chot` `:2101–2118`, `_voi_trust_tam` `:2121–2134`, `_phong` `:363`, `_ghi_so` và `_doc_so` `:2479–2509`. Tôi cũng đọc chỗ dùng `void_reason` ở `packet_loop.py:621–650`.
- Có một mục tôi **không đo được**: kiểm neo OID của ADR-0053 (`git cat-file -e <L>^1:…`). Hook của phiên chặn lệnh ấy. Lượt 1 không nêu lỗi ở mục này, nên tôi không mở finding.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

| # | class_slug | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| N1 (P1) | `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | **ĐÃ VÁ THẬT** (riêng khe sinh con) | Pha `hoan_phat_lai` M1.5 phủ đúng `:3716` (`_phong`, bên trong là `Popen` một dòng ở `:365`) tới `:3759` (`khoa = _khoa_danh_tinh(p.pid)`). Đoạn giữa gồm `_nhot_job_roi_tiep_tuc`, khởi `bo_loc`/`sandbox` (`:3721–3726`) và khối `:3754–3757`; cả đoạn này đều nằm trong pha. Tín hiệu bị hoãn được phát lại khi `ctx` đã có `p` và `khoa`. Decorator tự đo `khoa` khi nó là `None`. A2 có hai ca tiêm (i) và (ii), kèm đột biến gỡ chốt. Câu khẳng định "không thể sót con mồ côi" vẫn bị phá ở một nhánh khác do N3 tạo ra, xem N7. |
| N2 (P2) | cùng lớp trên | **ĐÃ VÁ THẬT** | M1.5(ii) đặt `try/finally: hoan=True` bên trong `@_voi_trust_tam`. Nhờ vậy `boc.finally → a.trust_tam.chot()` (`:2133`) luôn chạy khi `hoan=True`, trên mọi lối ra: các `raise Chan` ở `:3605/:3681/:3694/:3713/:3749`, `return 130` ở `:3673`, và phát lại từ pha phát lại. Lời gọi `tam.go()` ở `:3963` nằm sau mốc (i) `:3870`. Lời gọi `tam.go()` ở `:3536` (nhánh Chan của probe) chạy **trước** khi cài handler (cài ở `:3591`), nên vẫn giữ hành vi cũ; đây không phải hồi quy. M2.3 đã thêm `tam.chot()` vào danh sách nơi gọi helper. A3(2) có ca và đột biến. |
| N3 (P2) | `m2-hop-dong-du-phong-mo-ho` | **VÁ SINH LỖI MỚI** | (a) Cờ `da_ghi_dang_chay` đóng được khe `:3565–3591`, và có đột biến cho `thu_muc is None`; phần này đúng. Nhưng nhánh mới `so is None` lại để con sống, xem N7. (b) Câu "pass-through trên non-POSIX" sửa đúng phần decorator, nhưng thân `lenh_run` vẫn bị ra lệnh dùng `ctx` vô điều kiện, xem N6. |
| N4 (P3) | `mau-thuan-nho-cau-chu-va-bien-du-tran` | **ĐÃ VÁ THẬT** | A2 decorator (1) nay ghi "sau `_ghi_so` đầu tiên `:3591` và trước `_phong` `:3716` khi chưa sinh con". Câu này khớp code: đoạn `:3592–3715` không có `p`. |
| N5 (P3) | `chua-do-duoc-bo-sot-khe-biet-truoc` | **ĐÃ VÁ THẬT** | `chua_do_duoc` (`:297–300`) đã liệt kê khe `:3591` → cài handler và cuộc đua TOCTOU với `stop` (cặp `:3870`/`:3967`). Quét lại cả lớp không thấy khe đã biết nào khác bị thiếu: khe `_chup_an_toan` treo và khe con bỏ qua SIGTERM đã có sẵn. |

## 3. Finding mới hoặc còn mở

**N6, P2, `m2-hop-dong-du-phong-mo-ho`: trên Windows, `lenh_run` truy cập `ctx` mà không ai tạo `ctx`.**
- M2.1 nói chỉ trên POSIX mới "gắn ngữ cảnh `ctx` vào tham số lượt". Trên non-POSIX, `_voi_tin_hieu` là pass-through.
- Thế nhưng M1.3 bắt `ctx["da_ghi_dang_chay"] = True` vô điều kiện sau `:3591`. M1.5 bắt khối `try/finally` của `hoan_phat_lai` (`ctx["p"]`, `ctx["khoa"]`) và `ctx["hoan"]` trong thân `lenh_run`. M2.3 gọi `_gan_truong_tin_hieu(ban_ghi, ctx)` ở `chup_truoc` và ở `_ghi_so` cuối.
- Hậu quả nếu thi công đúng chữ: mọi lượt `run` trên Windows ném `AttributeError`/`TypeError` ngay sau `:3591`. Sổ kẹt `dang_chay`, và con không được sinh hoặc mồ côi.
- Không cổng nào bắt được lỗi này. CI Windows và phép đo Windows đều được miễn, còn mọi ca `r2159_` đều có `if LA_WINDOWS: return`.
- Cần sửa: đặc tả chốt một trong hai cách. Cách 1: `ctx` luôn được gắn trên mọi nền, chỉ việc cài handler và bắt `KeyboardInterrupt` là riêng POSIX. Cách 2: mọi chỗ dùng `ctx` trong `lenh_run` phải có guard `ctx is None`, và đặc tả nêu rõ guard ấy. Thêm vào A4 một ca chạy được trên Linux: vá predicate nền để decorator đi nhánh pass-through, rồi đòi `lenh_run` chạy `xong` và không ghi trường `tin_hieu_*` nào. Thêm một đột biến tương ứng.

**N7, P2, `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run`: nhánh `so is None` của decorator không giết con đã sinh.**
- M2.2 chỉ gọi `_giet_cay` trong nhánh `dang_chay`. Nhánh `so is None` chỉ cảnh báo, đóng tay cầm rồi trả `130`.
- `_doc_so` trả `None` cả khi đọc có `OSError` thoáng qua hoặc JSON cụt (`:2504–2509`), không chỉ khi tệp bị xoá.
- Kịch bản: tín hiệu được phát lại từ `hoan_phat_lai`, hoặc ngắt lọt ở `finally:` của `p.wait`, vào đúng lúc `_doc_so` trả `None`. Lúc đó `ctx["p"]`/`ctx["khoa"]` vẫn có, nhưng con vẫn sống và tiếp tục ghi workspace. Điều này trái với câu "không thể sót con mồ côi" ở M1.5.
- A2(3) chỉ kiểm cảnh báo và `rc`, không kiểm con.
- Cần sửa: khi `p` có trong `ctx`, nhánh `so is None` vẫn phải giết bằng `p` và `khoa` lấy từ `ctx`, vì `khoa` đã xác minh danh tính nên giết là an toàn. A2(3) phải đòi con đã chết, và có đột biến bỏ lệnh giết ở nhánh này.

**N8, P3, `m2-hop-dong-du-phong-mo-ho`: decorator ghi sổ từ ảnh đĩa đã cũ khi tín hiệu được phát lại.**
- Pha phát lại kết thúc ở `:3759`, tức trước `_ghi_so` `:3769`.
- Vì vậy decorator đọc lại `run.json` của `:3591`/`:3625`. Sổ ấy có `pid: null` và `khoa_danh_tinh: null`, và **vẫn còn `void_reason`**, dù `:3751–3754` cố ý bỏ trường này khi con đã khởi chạy. Sổ ấy cũng thiếu `failure_class`.
- Kết quả là một bản ghi `bi_ngat` đã ký mà lại nói như chưa sinh con.
- Hiện chưa khai thác được: `packet_loop.py:647` chỉ nhận `qua_han`/`hong` làm phán quyết hạ tầng. Dù vậy, đây là sổ sai sự thật.
- Cần sửa: dời mốc kết thúc pha tới sau `_ghi_so` `:3769`, hoặc cho decorator gộp `ban_ghi` trong bộ nhớ, lấy qua `ctx`.

**N9, P3, `m2-hop-dong-du-phong-mo-ho`: chưa rõ phát lại có chạy khi pha thoát bằng ngoại lệ hay không.**
- Pha `hoan_phat_lai` bao trùm nhánh `except (OSError, ValueError, RuntimeError)` → `raise Chan` (`:3727–3749`).
- Nếu lệnh `raise KeyboardInterrupt()` phát lại nằm trong `finally`, nó sẽ thay `Chan`. Sổ khi ấy ghi `hong`, decorator không ghi đè, nhưng mã thoát lại thành `130` thay vì `MA_THAM_SO`.
- Cần sửa: đặc tả chốt rằng chỉ phát lại khi pha thoát bình thường. Khi đang có ngoại lệ, chỉ cộng `tin_hieu_lap`.

**Ghi chú về kích thước (không phải finding).** Ước lượng ~425 dòng thêm, trần ADR-0053 là 450 (dư 25). Vá N6 và N7 sẽ thêm ca và đột biến. Điều khoản "đo lại, vượt thì tách" đã có, nên chưa mở finding.

**Ghi chú ADR-0068 Q1 mục 7.** Lớp `m1-…` và lớp `m2-…` mỗi lớp đã xuất hiện ở **hai** lượt review. Nếu lớp nào xuất hiện ở lượt thứ ba thì phải dừng vá và ghi `loai: xet_lai_cach_lam`. Vì thế nên vá N6 và N7 theo cả lớp: tự liệt kê mọi nhánh của decorator và mọi chỗ trong `lenh_run` dùng `ctx`, rồi đóng hết một lượt.

## 4. Bảng lớp lỗi

| Mã | class_slug | Mức | Trạng thái |
|---|---|---|---|
| N1 | `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P1 | đóng |
| N2 | `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P2 | đóng |
| N7 | `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P2 | **mở** |
| N3 | `m2-hop-dong-du-phong-mo-ho` | P2 | đóng phần (a) khe `:3565–3591`; phần còn lại chuyển sang N6, N7 |
| N6 | `m2-hop-dong-du-phong-mo-ho` | P2 | **mở** |
| N8 | `m2-hop-dong-du-phong-mo-ho` | P3 | **mở** |
| N9 | `m2-hop-dong-du-phong-mo-ho` | P3 | **mở** |
| N4 | `mau-thuan-nho-cau-chu-va-bien-du-tran` | P3 | đóng |
| N5 | `chua-do-duoc-bo-sot-khe-biet-truoc` | P3 | đóng |

## 5. Phân loại Windows theo ADR-0060 M3 (đúng thứ tự)

**Commit đặc tả `95a70ab`:**
1. Bước 1 (làn lưu trữ): không khớp.
2. Bước 2: không khớp. Diff chỉ có `ops/specs/wp2159-r1.md`; luật dòng mã không xét `*.md`; đặc tả không khai `windows: required`.
3. Bước 3: khớp, vì tệp là `*.md` trong `ops/specs/**`. Kết luận: **`not_required`**.

**Packet mã tương lai:**
1. Bước 1: không khớp.
2. Bước 2: khớp vì diff chạm `.claude/dev/**`, thêm nữa là các dòng `os.name`. Kết luận: **`required`**. Có chỉ thị miễn của chủ kho, nên ghi `owner_waived` (K6), không ghi `not_required`. Phân loại này của đặc tả là đúng.

Lưu ý thêm: chính vì Windows được miễn đo nên N6 phải được chặn ngay trong đặc tả. Nếu để tới lúc thi công thì không phép đo nào bắt được nó.

KET_LUAN: changes_requested

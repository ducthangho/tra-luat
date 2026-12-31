---
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
quy_trinh_ci: ADR-0072
cap_lease: ADR-0073
schema_version: 1
packet_id: launcher-r1252
packet_issue: null
revision: 3
status: proposed
base_sha: c1a018839ce381536be8330ded708785b876ce40
spec_hash: null
review_class: sensitive
hinh_dang_ke_thua: khong_ap_dung
---

# [launcher-r1252] Ca `r1252_ngat_khi_chup` phải phân biệt nhánh chốt lúc chụp đầu với lưới `_voi_tin_hieu` (r3)

`packet_issue` để trống vì Issue chưa mở; số Issue ghi ở lease và ở comment duyệt băm, không sửa tệp này.

## nguon_cap_viec

Job `launcher (ubuntu-latest)`, bước `Tu dot bien`, đỏ trên `master` ở hai lượt, cùng 1111/1112 và cùng dòng `r1252_bo_xu_ly_ngat_truoc    SAI  giet 0/1: (khong ca nao chet)`:

- run 52929364225 tại `29fca337` (merge PR #2198), lượt đầu tiên đỏ vì đột biến này;
- run 52990271656 tại `8bd1021c` (merge PR #2226, chỉ sửa `.claude/dev/ci_dang_ky_test.py`).

Lượt `master` liền trước, run 52922232898 tại `f2745ad6`, xanh. Job Windows của run 52990271656 xanh và giết được đột biến ấy (1/1).

Đã tìm trong Issue và PR của kho theo tên đột biến, và đọc #2175, #2178, #2185, #2199, #2218: không nơi nào nhận sửa lỗi này. #2224 (đã đóng) chỉ ghi nhận nó là lỗi có sẵn.

## 1. Nguyên nhân

- Đột biến đổi `except KeyboardInterrupt` quanh lần chụp workspace đầu trong `lenh_run` thành `except ZeroDivisionError`, tức là bỏ nhánh chốt sổ lúc chụp đầu. Ca đích `r1252_ngat_khi_chup` ném `KeyboardInterrupt` từ bộ chụp giả và chờ ngắt không lọt ra ngoài `lenh_run`.
- PR #2198 bọc `lenh_run` bằng `_voi_tin_hieu`. Trên POSIX, lưới này bắt `KeyboardInterrupt` còn sót, đọc sổ `dang_chay` trên đĩa rồi chốt `bi_ngat`, `ma_thoat=130`, trả 130. Sổ trên đĩa đã có sẵn `snapshot_ly_do="chup_loi"` (từ `_khoa_chup_som`) và `pid=None`.
- Vì thế mọi trường ca đang kiểm ở lần ngắt 1 (rc, `trang_thai`, `snapshot_ly_do`, `pid`, con chưa chạy) giống hệt dù nhánh chốt lúc chụp đầu còn hay mất. Ca vẫn xanh trên bản đột biến.
- Trên Windows `_la_posix()` là sai, lưới không bắt, nên ca vẫn giết được đột biến.
- PR #2198 không thấy lỗi trước merge vì job `launcher` chỉ chạy trên PR có nhãn `windows`; không có nhãn thì bị bỏ qua.

Đây là ca kiểm yếu đi, không phải lỗi hành vi: khi ngắt thật lúc chụp đầu, launcher trên `master` vẫn chốt sổ đúng.

## 2. muc_tieu

Ở lần ngắt 1, hai đường ghi khác nhau ở hai trường ca chưa kiểm, `ly_do_dung` và `ma_thoat` (nhánh chốt lúc chụp đầu để `None`, lưới ghi `130`). Gói này kiểm `ly_do_dung` vì nó chỉ thẳng nhánh nào đã chốt; kiểm `ma_thoat` thì đóng cứng một chỗ hai đường đang ghi không thống nhất:

- nhánh chốt lúc chụp đầu: `bi ngat trong luc chup workspace truoc; chua sinh con`;
- lưới `_voi_tin_hieu`: `bi ngat truoc khi sinh con`.

Trong `r1252_ngat_khi_chup`, nhánh `if lan_ngat == 1:`, thêm ngay sau `bang(...)` đang có:

```python
                bang("chup workspace truoc" in (so["ly_do_dung"] or ""),
                     f"ngat khi chup dau phai do nhanh chup chot, khong roi xuong luoi _voi_tin_hieu: {so['ly_do_dung']!r}")
```

Bản vá đủ ở `ban-thu.patch` (+2 dòng).

**Phương án bị loại**

- Giới hạn đột biến cho `windows`: hết đỏ nhưng mất phép canh trên POSIX, nền launcher chạy nhiều nhất.
- Xoá nhánh chốt lúc chụp đầu vì đã có lưới: trên Windows lưới không bắt, sổ sẽ kẹt `dang_chay`.
- Xoá đột biến: mất phép canh trên cả hai nền.

## write_set

- `.claude/dev/launcher_test.py`

Dự kiến +2 dòng, bỏ 0; trần của gói +10/-0.

## ngoai_pham_vi

- Không sửa `.claude/dev/launcher.py`, workflow, danh sách `DOT_BIEN`, hay ca nào khác.
- Không đổi điều kiện chạy job `launcher` trên PR; việc ấy thuộc gói rà CI.

## 3. phu_thuoc_va_thu_tu

Lease `wp2175-r3-g1-google_antigravity` đang giữ `.claude/dev/launcher.py` và `.claude/dev/launcher_test.py` tới 2027-01-01T09:02:22Z. Chỉ cấp lease cho gói này khi `ai-dang-giu .claude/dev/launcher_test.py` trả `NGƯỜI_GIỮ 0`. Không cấp lease chồng.

Nếu gói khác land trước và đổi `launcher_test.py`, so lại ba điều trên master mới rồi mới viết mã: hàm `r1252_ngat_khi_chup` còn nguyên, hai chuỗi `ly_do_dung` ở mục 2 còn nguyên, đột biến còn đỏ trước vá. Một điều không đúng thì dừng và ra revision mới.

## 4. nghiem_thu

| Mã | Điều kiện | Nền |
|---|---|---|
| A1 | Trước vá, trên đúng base của lease: `r1252_bo_xu_ly_ngat_truoc` SAI 0/1. Sau vá: OK 1/1 | Linux |
| A2 | `r1252_bo_xu_ly_ngat_sau` và `r1252_thu_hep_vung_ngat` vẫn OK 1/1 | Linux |
| A3 | `python3 .claude/dev/launcher_test.py --lap-ca r1252_ngat_khi_chup --lan 20`: 20/20 qua | Linux |
| A4 | Chạy trọn bộ ca trên mã mới; ca nào đỏ thì đo lại ca ấy trên nền theo ADR-0072 Q3, không ca nào đỏ do bản vá | Linux |
| A5 | Diff chỉ chạm `.claude/dev/launcher_test.py`, không quá +10/-0 | mọi nền |
| A6 | Mở PR nháp trước, gắn nhãn `windows` sau, không gắn nhãn khác khi lượt đang chạy; job `launcher` chạy cả hai nền trước merge, bước `Tu dot bien` xanh, Ubuntu đủ 1112/1112 (hoặc đủ tổng mới nếu master đã thêm đột biến) | Ubuntu, Windows |
| A7 | Lượt Windows M3 của ADR-0060 trên máy Windows của chủ kho: nền rồi đúng SHA ứng viên, trong cùng một lệnh, đủ bốn ID ở mục 4.1, mọi ID `passed` ở ứng viên | Windows |
| A8 | `ci-dot-bien-du.yml` gọi tay trên đúng SHA ứng viên: `success`, mọi job xanh (M9, K7). Theo ADR-0060 M9 còn hiệu lực lúc merge: M9 mới không còn đòi tệp này thì A8 là `not_required` | Ubuntu |

Diff chạm `.claude/dev/**` nên Windows (K6) là `required`, và `full_mutant_audit` (K7) là `required` theo M9 hiện hành. A6 là bằng chứng bổ sung, không thay A7 hay A8. Không phiên nào được tự hạ hai điều kiện này. Nếu chủ kho tự miễn thì ghi hộ trên PR bằng dòng neo SHA `mien_cong: <HEAD40> K6 — <lý do>` hoặc `mien_cong: <HEAD40> K7 — <lý do>` (gộp được `K6,K7`, không có dấu cách sau dấu phẩy), và ghi là được miễn, không ghi là đạt. Mọi dòng miễn nằm trong cùng một comment, mỗi dòng đứng trần từ đầu dòng, không gạch đầu dòng hay backtick. Lời miễn của kế hoạch CI bản sửa 2 không áp cho gói này.

### 4.1. Tập test bắt buộc của A7

Bốn ID, chốt ở đây trước khi đo:

1. ca `r1252_ngat_khi_chup`;
2. đột biến `r1252_bo_xu_ly_ngat_truoc`;
3. đột biến `r1252_bo_xu_ly_ngat_sau`;
4. đột biến `r1252_thu_hep_vung_ngat`.

Ba đột biến chấm bằng chính `chay_dot_bien()` sau khi lọc `DOT_BIEN`; `OK 1/1` là `passed`, mọi kết quả khác không phải `passed`.

Lý do chọn hẹp: diff chỉ thêm một phép kiểm trong đúng một hàm ca, và chỉ ba đột biến này lấy ca ấy làm đích, nên không ID nào khác đổi kết quả vì bản vá. Trọn bộ ca trên Windows đo ở A6. Không lấy trọn `launcher_test.py` làm tập bắt buộc vì bộ này có sẵn nhiều ca tự bỏ qua trên Windows, mà M3(a) và K6 đòi mọi ID bắt buộc `passed`: chọn trọn bộ thì A7 không bao giờ đạt.

JSON cho K6 ghi đủ và chỉ bốn ID trên với kết quả thật, kèm câu "tập hẹp theo mục 4.1, không phải trọn bộ" ở comment đính kèm. Thiếu ID, có ID bị bỏ qua hoặc đỏ thì A7 không đạt. Việc chọn tập hẹp có hiệu lực khi chủ kho duyệt băm đặc tả này; reviewer nâng tập thì theo reviewer.

## hoan_tac

`git revert` một commit; không có dữ liệu hay cấu hình đi kèm.

## chua_do_duoc

- Bản vá chưa chạy trên Windows. Trên Windows nhánh chốt lúc chụp đầu là đường duy nhất ghi `ly_do_dung` ở lần ngắt 1, nên dự kiến đạt; A6 và A7 xác nhận.
- Bản vá chưa chạy trọn bộ ca hay trọn bộ đột biến; số đã đo ở `ket-qua-thu.md`.

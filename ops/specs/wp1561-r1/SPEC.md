# wp1561 r4 — LÕI OOS-01: lưới `danh_gia_nem` giữ các lượt đã đo, vẫn fail-closed (BANG-CHUNG-KHONG-MAT, lõi)
packet_id: wp1561
revision: 4
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
mission_issue: 1172
packet_issue: 1561
risk: sensitive
review_class: sensitive
executor: claude
environment: cloud (Linux)

## Trạng thái

r4 sửa r3 (`29a9ce3`, sha256 `32c0fd59…`) sau review đặc tả Codex lượt 3 (`changes_requested`, 3 P2 + 1 P3; verdict `ops/specs/wp1561-r1/reviews/luot-3/VERDICT.md` trên nhánh này). Lượt 1, 2 ở `reviews/luot-1/`, `reviews/luot-2/`. Chưa đóng băng, chưa lease, chưa mã.

**r4 THU HẸP phạm vi về lõi OOS-01** theo quyết định chủ kho (E1, khoảng 05:00Z ngày 03-12, trong phiên điều phối Mission; chuyển tới phiên này bằng message lúc `2026-12-03T04:57:52Z`; Mission ghi revision tương ứng). Lõi gồm lưới `danh_gia_nem` giữ các lượt đã đo (L1–L4, L9), fail-closed giữ nguyên, và đối chứng C1–C3. Phần còn lại của r3 TÁCH sang packet kế nhiệm `NO-1561-ANH-CHUP-TIEN-DO` (mục `ngoai_pham_vi`). **OOS-01 chỉ đóng phần lõi. Phần tách sang packet kế nhiệm KHÔNG được tính là vá.**

Review đặc tả lượt 4 là ĐIỂM DỪNG cứng. Lượt 4 approve ⇒ chủ kho duyệt băm (E2), Mission ghi revision cài, rồi mới cấp lease. Lượt 4 còn chặn ⇒ DỪNG, báo phiên điều phối Mission.

Ba dòng khai ADR được đo lúc `2026-12-03T03:09:48Z`, kho không shallow, cho từng cặp (OID, tệp ADR) ở đầu tệp:
- `git cat-file -e <OID>:<tệp>` cho rc 0;
- `git cat-file -e <OID>^:<tệp>` cho rc 128;
- `git rev-list --first-parent origin/master` (đầu `f40e2f4`) chứa OID đúng 1 lần.

Reviewer lượt 3 đo lại cả ba và ra 0/128/1. Trước mỗi bước công bố (duyệt băm, cấp lease) phải đo lại.

## nguon_cap_viec

- Packet Issue #1561. Finding **OOS-01** (P2 có điều kiện) nằm ở mục "Ngoài phạm vi, có sẵn" của review mã Codex lượt 5 cho wp1494: `refs/heads/ops/wp1494-r1:ops/specs/wp1494-r1/src-reviews/luot-5/VERDICT.md`.
- Quyết định chủ kho sau hậu kiểm ADR-0060 của B2, theo M1 thì P2 phải VÁ:
  - đính chính M8 7196507884, mục `xu_ly_chu_kho`;
  - comment miễn RV5-F01 7198022915. Phần *"Hướng xử lý: gộp vào packet vá OOS-01 (cùng tệp test) — siết phép so thành giá trị chính xác, kèm đột biến đổi khong_danh_gia → khong_dat"* là việc BẮT BUỘC (**mục tiêu 5**). Comment 7198265698 chỉ là dòng máy đọc cho K5, không rút hướng xử lý ấy.
- Hàng đợi: Mission r132 (`origin/ops/wp1172-plan-r4`, `MCR-1172-r132.md`, commit `18c6c36`) cho #1561 chạy SONG SONG với N2, vì write set rời nhau.
- Thu hẹp phạm vi: quyết định chủ kho nêu ở mục Trạng thái.

## Đặc tả gốc mà packet này sửa hành vi — bảng thay thế chuẩn tắc

Đặc tả gốc là `ops/specs/wp1494-r1/SPEC.md` r5 (sha256 `345520e1…`, `refs/heads/ops/wp1494-r1@a819291`). Chỉ các điều dưới đây đổi. Mọi điều khác giữ nguyên, kể cả §4 (phán quyết lượt) và §9 (mã thoát).

| điều wp1494 r5 | cũ | mới (wp1561 r4) | biên áp dụng |
|---|---|---|---|
| §3 "Lưới an toàn của pha đánh giá" | ngoại lệ thoát ra ⇒ S1 `danh_gia_nem:<module>.<qualname>`, `dong_den` không tiến, pha ghi vẫn chạy | GIỮ NGUYÊN kết luận đó. Thêm: báo cáo mang các lượt đã đo theo mục tiêu 1–3 | chỉ đường lưới |
| §5 gộp khung | ưu tiên `dat > do > khong_do_duoc > dang_chay > vang` | Trên đường lưới: khung đã được `_gop` gộp xong trước khi nổ thì giữ gộp đã tính. Khung xét chưa gộp xong thì gộp `khong_do_duoc`, KỂ CẢ khung không có lượt. Khung đóng tay là `{"gop": "dong_tay", "ly_do": …}`. Lưới không gọi lại `_gop`. Trạng thái tổng vẫn S1 | chỉ đường lưới |
| §6 báo cáo | mỗi khung xét có phán quyết gộp và danh sách lượt | GIỮ, kèm ba ngoại lệ có khai báo. (a) Trước khi tập E được chấp nhận (C1) ⇒ `khung: {}`. (b) Bộ dựng bằng chứng của lưới tự nổ (L9) ⇒ `khung: {}` kèm `luoi_an_toan` = `dung_lai_nem:…`. (c) Lượt ĐANG đánh giá chỉ giữ T1, T2, T3, T5 và `run_attempt` (mục tiêu 2); T6, T7, `canh_bao`, `moc_tuoi`, `dinh_danh_definition` của lượt ấy mang giá trị của `TOI_THIEU`, phần này TÁCH sang packet kế nhiệm. Thêm trường `luoi_an_toan`, chỉ có trên đường lưới. §6 không đóng tập khoá báo cáo, nên thêm trường được | báo cáo; nhịp tim (§7, tập khoá ĐÓNG) KHÔNG đổi |

## Lớp nguyên nhân và đường của lớp

Slug lớp: `evaluation-report-evidence-dropped`. Đây là lần thứ 2 lớp này xuất hiện ở mã trong chuỗi B2 (lần 1 là RV4-F01, vá ở `6ffb936`).

Đo trên `f40e2f4`, `ops/canh_tuoi_audit.py` sha256 `14b5bea0…`. Executor phải ĐO LẠI và LIỆT KÊ THÊM trong phạm vi lõi. Bảng này không phải trần của lõi.

| id | đường (dòng trên `f40e2f4`) | hiện tại | trong r4? | ca |
|---|---|---|---|---|
| L1 | `_phan_luot` của lượt thứ k ≥ 2 nổ trong vòng E (721–724) | lưới (960–963) dựng `khung: {}`, mất k−1 lượt | LÕI | O1a, O1b, O2a |
| L2 | `_gop` hay bước dựng `kq["khung"]` nổ (728–732) | mất mọi lượt | LÕI | O3a, O3b |
| L3 | `_da_dong`, vòng `dong_den`, S2–S9 hay bước chọn SHA nổ (735–767) | mất khung đã dựng | LÕI | O2b, O4 |
| L4 | một phép con nổ giữa lượt k (631–671; `pc` là biến cục bộ, `phep` chỉ được gắn ở cuối hàm) | mất phép con đã xong của lượt k và các lượt trước | LÕI cho T1, T2, T3, T5 và `run_attempt`; T6, T7 và metadata TÁCH | O5-* |
| L9 | bộ dựng bằng chứng của lưới nổ (mã mới) | — | LÕI, phải fail-closed | O7, O8a |
| X0 | dựng bù sau cạn tổng (`_luot_trong`, 725–727) nổ | mất các lượt đã xong | TÁCH | — |
| X1–X5 | lỗi lập trình sau pha đánh giá: `d99/d14`, D8/D9, `cau_master`, pha ghi W1–W8, dựng `bc` (966–1036) | ngoại lệ lan khỏi `chay`, báo cáo mất | TÁCH | — |
| X6 | `main`: `json.dumps(bc)` (1054) | 0 dòng stdout | TÁCH | — |
| C1 | trước khi chấp nhận tập E: T4 (702–704), D1 (705), `HINH_D1`, tính `kc`/R (712–715) | `khung: {}`, chưa có lượt nào | đối chứng | O11a, O11b, O11c |
| C2 | cạn tổng trên đường thường (`c.can_tn`) | giữ đúng (RV4-F01) | đối chứng hồi quy | O12a |
| C3 | `d14` (968–969), trên đường thường và đường lưới | giữ `kq["khung"]` | đối chứng | O8b, O12b |

## write_set

1. `ops/canh_tuoi_audit.py`
2. `ops/canh_tuoi_audit_test.py`

ĐÚNG hai đường dẫn này. Không đụng `.claude/dev/ci_dang_ky_test.py`: regex `MOI` giữ nguyên (reviewer lượt 1 đã thử hai chiều). Write set không giao N2 (nhánh đặc tả của N2 là `ops/wp1521-r1`, đo 03:09Z).

## ngoai_pham_vi

**Packet kế nhiệm `NO-1561-ANH-CHUP-TIEN-DO`** (Mission đăng ký). Mọi mục dưới đây KHÔNG được tính là vá trong #1561:
- X0: dựng bù lượt chưa đánh giá sau cạn tổng nổ.
- X1–X5: lỗi lập trình sau pha đánh giá (chốt ngoài, luật điền trường, `ghi` với `khong_biet`, mã 3).
- X6: tuần tự hoá trong `main` (ba mức làm sạch, `xuat_nem`).
- Mô hình ảnh chụp/tiến độ cho T6, T7 của lượt đang đánh giá: `canh_bao`, `moc_tuoi`, `dinh_danh_definition`, trạng thái dở giữa T6, và phán quyết đã tính sau T7 (SP3-F03).
- `luoi_an_toan` dạng object mang `ma_goc` để giữ lớp ngoại lệ gốc khi `d14` đổi mã (Q8 của r3). Trong r4, ở O8b lớp ngoại lệ gốc KHÔNG còn trong báo cáo. Đây là biểu hiện mất bằng chứng đã biết, thuộc packet kế nhiệm.
- Dựng lại theo tầng nguyên tử (Q7 của r3) thay cho một khối duy nhất ở L9.
- Toàn bộ SP3-F02 (`su_kien` trước W7, va khoá ở X6).
- Các cặp đột biến–ca của SP3-F01 thuộc phần tách: O5 sau T7, O7-t1/t3 về nguyên tử tầng, O10e về bộ làm sạch.

Ngoài phạm vi khác, không thuộc packet kế nhiệm:
- Đổi luật kết luận S1/S2–S9 hay mã của lưới; đổi nhịp tim hay giao thức ghi W0–W8 (§7 đóng băng).
- Ghi `$GITHUB_STEP_SUMMARY`.
- Pha mở `urllib open()`: rủi ro tồn dư đã miễn (7162892740).

## so_quyet_dinh_uy_quyen

Tác giả tự quyết các điểm sau theo L7 của `soan-spec`. Không điểm nào chạm E1–E5.

| # | quyết định | phép đo hay căn cứ |
|---|---|---|
| Q1 | Lượt đang đánh giá giữ ĐÚNG các kết quả T1, T2, T3, T5 đã có và `run_attempt`. Mọi trường khác lấy từ `TOI_THIEU`. Một giá trị duy nhất cho mọi điểm nổ, kể cả khi nổ sau T6 | SP3-F03: hợp đồng "giữ mọi trường" không cho được một giá trị nhất quán ở biên giữa T6; phần ấy đã tách |
| Q2 | Gộp khung trên đường lưới theo bảng thay thế §5 | `aggregation_conflict` lượt 1 |
| Q3 | Lưới KHÔNG gọi lại evaluator, `_gop`, luật S, bước chọn SHA, transport hay `_luot_trong`. S1 tối thiểu được dựng TRƯỚC bộ dựng bằng chứng | reviewer lượt 1 |
| Q4 | L9 dùng MỘT khối dựng bằng chứng. Khối này nổ ⇒ `khung: {}`, `luoi_an_toan` = `dung_lai_nem:<module>.<qualname>`; S1 và pha ghi giữ nguyên | phương án ba tầng (Q7 của r3) cần điểm tiêm và bộ đếm mà lượt 3 chỉ ra là chưa có; đã tách |
| Q5 | Ba fixture tách nhau: F4a (nền fresh), F4b (khung đóng tay và khung rỗng), F4a-do (lượt 10 có phép đã đo `khong_dat`) | SP2-F01, SP3-F01 |

## muc_tieu

Ký hiệu định nghĩa ở `nghiem_thu`, phần Quy ước.

1. (`ops/canh_tuoi_audit.py`) **Tiến độ đánh giá dùng chung (L1, L2, L3).** Pha đánh giá ghi vào một chỗ mà lưới đọc được:
   - tập E theo thứ tự `id`, với `id`, `head_sha` và khung của từng lượt, lấy từ D1 ĐÃ CHẤP NHẬN;
   - bản ghi đầy đủ của mỗi lượt đã xong;
   - lượt đang đánh giá (mục tiêu 2);
   - gộp của các khung đã gộp xong;
   - F, P, R và khung đóng tay.

   Khi bắt ngoại lệ, lưới dựng báo cáo CHỈ từ tiến độ ấy (Q3):
   - lượt đã xong: CHÍNH bản ghi đã đo, không sửa trường nào;
   - lượt đang đánh giá: `DANG(x, k, G)`;
   - lượt chưa đánh giá: `TOI_THIEU(x, G)`;
   - khung: theo bảng thay thế §5.
2. (`ops/canh_tuoi_audit.py`) **L4.** Kết quả T1, T2, T3, T5 của lượt đang đánh giá được ghi vào tiến độ NGAY khi phép con trả về. `run_attempt` được ghi ngay khi được gán sau T1 (dòng 637 trên base). Trong báo cáo lưới, lượt đang đánh giá là `DANG(x, k, G)`.
3. (`ops/canh_tuoi_audit.py`) **Fail-closed và L9.**
   - S = (`khong_do_duoc`, `danh_gia_nem`), `ma_chi_tiet` = `G`; `sha_audit` null; `dong_den` = `dong_den_truoc`; `nghia_vu` = `[]`; pha ghi vẫn chạy; mã thoát theo §9.
   - S1 tối thiểu được dựng TRƯỚC khối dựng bằng chứng. Khối ấy nổ thì áp Q4.
   - Lượt `dat` được giữ không bao giờ được dùng để chọn SHA, làm `fresh` hay tiến `dong_den`, kể cả khi `kq` đã mang giá trị mới trước lúc nổ.
   - `luoi_an_toan` = `giu_luot` khi dựng trọn, kể cả trước E (C1, khi đó `khung` = `{}`); hoặc `dung_lai_nem:<module>.<qualname>` theo Q4. Đường không qua lưới KHÔNG có khoá `luoi_an_toan`.
   - `d14` thắng thì đổi mã tổng như hiện tại, không xoá khung đã giữ.
4. (`ops/canh_tuoi_audit.py`) Đường thường không đổi: báo cáo của mọi fixture không tiêm phải giống từng byte báo cáo trên base.
5. (`ops/canh_tuoi_audit_test.py`) **RV5-F01, bắt buộc theo 7198022915.** Phép so tại `ops/canh_tuoi_audit_test.py:927` (`get(v[0], "-")`) và mọi phép so cùng dạng trên phép con được siết thành phép so GIÁ TRỊ CHÍNH XÁC. Thêm đột biến `rv5_khong_danh_gia_thanh_khong_dat`, đổi `khong_danh_gia` → `khong_dat` ở lượt dựng bù; đột biến này phải chết đúng ca đích. Handoff liệt kê mọi phép so đã siết (tệp:dòng trước và sau).
6. (`ops/canh_tuoi_audit_test.py`) Ca và đột biến theo BẢNG ORACLE, dựng trên khung `TinHieuChotCa` hiện có. Mỗi ca tiêm có `try/except` HẸP cho `LoiTiem` và `LoiTiem2`, để ngoại lệ lan ra thành tín hiệu ĐÚNG TÊN ca; rc 4 không tính là "chết đúng". Bốn dòng cuối của bộ test vẫn khớp `MOI`.

## nghiem_thu

Phép đo chạy trên clone sạch, `.git` là thư mục, `core.abbrev 7`, dùng transport giả của `ops/canh_tuoi_audit_test.py`.

### Quy ước

- `LoiTiem`, `LoiTiem2` là hai lớp ngoại lệ tiêm KHÁC NHAU, định nghĩa trong tệp test. `cls(E)` = `E.__module__ + "." + E.__qualname__`; `G` = `"danh_gia_nem:" + cls(LoiTiem)`. Cả hai được tính lúc chạy. Mọi phép so là `==` trên giá trị JSON; mã thoát cũng so `==`.
- `N_a`, `N_b`, `N_d` là báo cáo của F4a, F4b, F4a-do chạy KHÔNG tiêm. `N(x)` là dict ĐẦY ĐỦ (mọi khoá) của lượt x trong báo cáo nền của cùng fixture. Mọi phép "bằng" so TOÀN BỘ dict và đúng thứ tự `luot`.
- `TOI_THIEU(x, ma)` có ĐÚNG tập khoá `{id, head_sha, khung, run_attempt, canh_bao, moc_tuoi, phan_quyet, ma, phep}`:
  - `id`, `head_sha`, `khung` là của lượt x;
  - `run_attempt` null, `canh_bao` `[]`, `moc_tuoi` null;
  - `phan_quyet` `"khong_do_duoc"`, `ma` = ma;
  - `phep`: T1, T2, T3, T5, T6, T7 = `["khong_danh_gia", null]`, T4 = `["dat", "dat"]`;
  - KHÔNG có `dinh_danh_definition`.

  Đây đúng là hình `_luot_trong` (dòng 625–629 trên base) cộng ba khoá phán quyết. T4 gán ở dòng 628 vì nếu T4 khác `dat` thì đã `return s1` ở 702–704 trước E.
- `DANG(x, k, ma)`, với k ∈ {∅, T1, T2, T3, T5}, trong đó k là phép con cuối đã TRẢ VỀ trước lúc nổ, theo thứ tự chạy T1 → T2 → T3 → T5:
  - bắt đầu từ `TOI_THIEU(x, ma)`;
  - với mỗi Tj ∈ {T1, T2, T3, T5} đã trả tới k, `phep[Tj]` = `N(x).phep[Tj]`;
  - nếu k ≠ ∅ thì `run_attempt` = `N(x).run_attempt`;
  - phép con bị bỏ qua theo luồng base (T5 khi T2 khác `dat`) giữ `["khong_danh_gia", null]`;
  - nổ sau T5 (trong T6 hay T7) vẫn là `DANG(x, T5, ma)` (Q1).
- `goi_sau_no(f)` = số lần hàm f được gọi SAU khi ngoại lệ tiêm được ném.
- Mỗi ca kiểm ĐỦ mọi trường ghi ở hàng của nó.

### Fixture — đo trên base

Đo bằng script lưu trong nhánh, chạy trên bản sao có hai tệp đích đúng băm base `14b5bea0…` và `b7609371…`:
- `ops/specs/wp1561-r1/do-nen-r3/do_sha.py` và `do_luoi.py`: đo lúc `2026-12-03T03:56:22Z`, chạy hai lần cho cùng kết quả; reviewer lượt 3 chạy lại, khớp.
- `ops/specs/wp1561-r1/do-nen-r4/do_r4.py`: đo lúc `2026-12-03T04:59:45Z`.

**F4a** (nền fresh). Dựng từ `gh("vang", "vang")`:
- lượt 10, 20 vào khung F = `2026-12-12T19:17:00Z`; lượt 30, 40 vào khung P = `2026-12-05T19:17:00Z`; cả bốn đều `dat`;
- lượt 20 có `att=2`, gói biên nhận mang `dinh_danh_definition` (`not_measured`), nên T6 sinh C10;
- `khung_dau` mặc định (P), không đóng tay;
- thứ tự E: 10, 20, 30, 40. Lượt 20 đã xong trước lần gọi `_phan_luot` thứ 3.

Báo cáo nền `N_a`:
- rc 0; S (`fresh`, `khung_xanh`); `sha_audit` `e`×40;
- `dong_den_truoc` `2026-11-28T19:17:00Z`, `dong_den` `2026-12-05T19:17:00Z`; `nghia_vu` `[]`;
- `khung`: P `{"gop": "dat", "luot": [N_a(30), N_a(40)]}`, F `{"gop": "dat", "luot": [N_a(10), N_a(20)]}`;
- `N_a(20)` có `run_attempt` 2, `canh_bao` `["C10"]`, `dinh_danh_definition`, `head_sha` `a`×40;
- `ghi` `{"W0": "vang", "W2": "da_gui", "W3": "dat", "W5": "da_gui", "W6": "dat", "W7": "da_gui", "W8": "dat"}`; 2 PATCH, 1 POST;
- 20 khoá mức đỉnh: `F P T cau_master dong_den dong_den_truoc ghi kenh_giao_tin khung ma_chi_tiet ma_ly_do nghia_vu nhip_tim_truoc schema sha_audit sha_master so_sanh su_kien thong_bao_hoan trang_thai`;
- sha256 báo cáo (`json.dumps(…, sort_keys=True, ensure_ascii=True, separators=(",", ":"))`) = `cd3b8ea399c6205d6e57c6b52b574fe848d952a7c0b39de73e12849426e81b5e`.

**F4b** (khung đóng tay, khung rỗng). Như F4a, cộng `khung_dau` = `2026-11-21T19:17:00Z` và `khung_dong_tay` = `{"2026-11-28T19:17:00Z": "dong thu cong"}`. R có BA khung: `2026-11-21`, `2026-11-28`, `2026-12-05` (= P). Khung 11-21 không có lượt; khung 11-28 đóng tay.

Báo cáo nền `N_b`:
- rc 1; S (`stale_or_missing`, `slot_cu_chua_dong`); `sha_audit` null;
- `dong_den_truoc` = `dong_den` = `2026-11-14T19:17:00Z`; `nghia_vu` `[{"khung": "2026-11-21T19:17:00Z", "gop": "vang"}]`;
- `khung`: 11-21 `{"gop": "vang", "luot": []}`; 11-28 `{"gop": "dong_tay", "ly_do": "dong thu cong"}`; P và F như `N_a`;
- sha256 báo cáo `838a95290c186000d1dd190a0dba1eef7210e2de0d684857510bb3032091f281`.

**F4a-do** (có phép đã đo khác `dat`). Như F4a, nhưng lượt 10 kiểu `do` (gói không có biên nhận).

Báo cáo nền `N_d`:
- rc 0; S (`fresh`, `khung_xanh`); `sha_audit` `a`×40;
- `N_d(10)` = `{"id": 10, "head_sha": "e"×40, "khung": F, "run_attempt": 1, "canh_bao": [], "moc_tuoi": null, "phan_quyet": "khong_dat", "ma": "bien_nhan_vang", "phep": {T1 dat, T2 ["khong_dat", "bien_nhan_vang"], T3 dat, T4 dat, T5 KDG, T6 KDG, T7 dat}}`;
- sha256 báo cáo `83cc63bc29386f1d5d9168957b1c088557cda789e3e3e2fb6fd4bab0852386e1`.

**Lưới trên base** (nền ĐỎ). Tiêm `LoiTiem` ở bốn chỗ:
- lần gọi `_phan_luot` thứ 3, trên F4a;
- lần gọi `_phan_luot` thứ 3, trên F4b;
- lời gọi `khung_cron` đầu tiên sau khi `_liet_ke` của D1 trả, trên F4a;
- lần gọi `_t7` thứ 1, trên F4a-do.

Cả bốn cho rc 1, S1 `G`, `khung` `{}`, 2 PATCH, 1 POST.

Executor ĐO LẠI các nền này trên base TRƯỚC khi sửa và ghi vào handoff. Lệch bất kỳ giá trị nào ⇒ DỪNG, không vá, báo phiên điều phối kèm số đo.

### BẢNG ORACLE CHUẨN TẮC

Mỗi hàng là MỘT hàm ca `n2_*`.
- Đột biến phải chết bởi `TinHieuChotCa` của đúng ca ghi ở cột ấy. Cột cuối nói TRƯỜNG nào, trên CHÍNH fixture ấy, bị đổi.
- Mọi hàng đi đường lưới nên có `luoi_an_toan`, trừ O12 và O13.
- Trừ chỗ ghi khác: `ghi` = `ghi` của nền cùng fixture, 2 PATCH, 1 POST.

| ca | fixture · điểm tiêm | kỳ vọng chính xác | rc `==` | đột biến ⇒ trường đổi trên fixture này |
|---|---|---|---|---|
| O1a `n2_nem_sau_hai_luot` (bắt buộc theo Issue) | F4a · `LoiTiem` ở lần gọi `_phan_luot` thứ 3 (lượt 30), trước mọi phép con | S1 `G`; `khung` P `{"gop": "khong_do_duoc", "luot": [TOI_THIEU(30, G), TOI_THIEU(40, G)]}`, F `{"gop": "khong_do_duoc", "luot": [N_a(10), N_a(20)]}`; `luoi_an_toan` `giu_luot` | 1 | `l1_khung_rong` (dựng `{}` như base) ⇒ `khung`; `l1_bo_luot_cuoi` ⇒ lượt 40 vắng; `l1_doi_attempt` ⇒ `N_a(20).run_attempt`; `l1_bo_c10` ⇒ `N_a(20).canh_bao`, `dinh_danh_definition`; `l1_chua_chay_khong_dat` ⇒ `phep` lượt 40; `t4_khong_danh_gia` (T4 của `TOI_THIEU` thành KDG) ⇒ `phep.T4` lượt 30, 40; `l1_gop_bia_dat` (gộp khung chưa gộp từ các lượt giữ được) ⇒ gộp F `dat`. Ca này chạy trên base ĐỎ đúng tên |
| O1b `n2_nem_sau_hai_luot_b` | F4b · như O1a | S1 `G`; `nghia_vu` `[]`; `dong_den` `2026-11-14T19:17:00Z`; `khung` 11-21 `{"gop": "khong_do_duoc", "luot": []}`, 11-28 `{"gop": "dong_tay", "ly_do": "dong thu cong"}`, P và F như O1a nhưng lượt lấy từ `N_b(x)` | 1 | `l1_bo_dong_tay` ⇒ khung 11-28 vắng; `l1_bo_khung_rong` ⇒ khung 11-21 vắng; `l1_rong_vang` (khung rỗng chưa gộp mang `vang`) ⇒ gộp 11-21 |
| O2a `n2_nem_khong_xanh` | F4a · như O1a | `trang_thai` `khong_do_duoc`; `sha_audit` null; `dong_den` `2026-11-28T19:17:00Z` (nền: `fresh`, `e`×40, `2026-12-05…`) | 1 | `l1_ra_fresh` ⇒ `trang_thai`; `l1_chon_sha` (chọn SHA từ lượt `dat` giữ được) ⇒ `sha_audit`; `l1_tien_dong_den` ⇒ `dong_den` |
| O2b `n2_nem_muon` | F4a · `LoiTiem` ở lời gọi `viet` tại d16 (dòng 764 base), tức SAU khi `kq["dong_den"]` đã là `2026-12-05…` (dòng 741) | S1 `G`; `sha_audit` null; `dong_den` `2026-11-28T19:17:00Z`; `khung` = `N_a.khung` (mọi khung đã gộp xong); `luoi_an_toan` `giu_luot` | 1 | `l3_giu_dong_den_muon` (lưới chép `kq["dong_den"]`) ⇒ `dong_den`; `l2_gop_moi_khung_kdd` (bỏ gộp đã tính) ⇒ gộp P, F thành `khong_do_duoc` |
| O3a `n2_nem_trong_gop_1` | F4a · `LoiTiem` ở lần gọi `_gop` thứ 1 (khung P) | `khung` P `{"gop": "khong_do_duoc", "luot": [N_a(30), N_a(40)]}`, F `{"gop": "khong_do_duoc", "luot": [N_a(10), N_a(20)]}`; `goi_sau_no(_gop)` = 0; S1 `G` | 1 | `l2_khung_rong` ⇒ `khung`; `l2_goi_lai_gop` (lưới gọi `_gop` để dựng gộp) ⇒ `goi_sau_no(_gop)` = 2 và gộp `dat` |
| O3b `n2_nem_trong_gop_2` | F4a · `LoiTiem` ở lần gọi `_gop` thứ 2 (khung F) | `khung` P `{"gop": "dat", …}`, F `{"gop": "khong_do_duoc", …}`, lượt như O3a; `goi_sau_no(_gop)` = 0 | 1 | `l2_gop_moi_khung_kdd` ⇒ gộp P |
| O4 `n2_nem_sau_khung` | F4b · `LoiTiem` ở lần gọi `_da_dong` thứ 1 | `khung` = `N_b.khung` (11-21 đã gộp `vang`); S1 `G`; `nghia_vu` `[]`; `dong_den` `2026-11-14T19:17:00Z` | 1 | `l3_khung_rong` ⇒ `khung`; `l3_xoa_phep` (giữ id, `phep` `{}`) ⇒ `phep`; `l2_gop_moi_khung_kdd` ⇒ gộp 11-21 |
| O5-k1 `n2_nem_giua_luot_k1` | F4a · `LoiTiem` khi vào `_t2` lần 1 (lượt 10) | lượt 10 `DANG(10, T1, G)` (`run_attempt` 1, T1 `dat`); 20, 30, 40 `TOI_THIEU(x, G)`; gộp P, F `khong_do_duoc` | 1 | `l4_bo_luot_dang_chay` ⇒ lượt 10 vắng; `l4_bo_attempt` ⇒ `run_attempt` null; `l4_ghi_cuoi_ham` (chỉ ghi phép con khi gắn `phep`, như base) ⇒ T1 KDG |
| O5-T1 · O5-T2 · O5-T3 · O5-T5 `n2_nem_giua_luot_<Tk>` (bốn ca) | F4a · lượt 20 (lần gọi `_phan_luot` thứ 2). Sau T1 = vào `_t2`; sau T2 = vào `_t3`; sau T3 = vào `_t5`; sau T5 = vào `goi_tieu_dung` | lượt 10 `N_a(10)`; lượt 20 `DANG(20, Tk, G)` (`run_attempt` 2; `canh_bao` `[]`; không có `dinh_danh_definition`); 30, 40 `TOI_THIEU(x, G)` | 1 | `l4_ghi_cuoi_ham` ⇒ `phep.Tk` KDG ở cả bốn ca; `l4_xoa_phep_da_do` (bỏ phép con trả về cuối cùng) ⇒ `phep.Tk`; `l4_phep_sau_thanh_dat` (phép chưa chạy mang `dat`) ⇒ phép sau k: ở O5-T1, T2, T3 là T2/T3/T5, ở O5-T5 là T6 |
| O5-do `n2_nem_giua_luot_do` | F4a-do · `LoiTiem` khi vào `_t7` lần 1 (lượt 10; T5 bị bỏ vì T2 `khong_dat`, T6 không chạy) | lượt 10 = `DANG(10, T3, G)`: T1 `dat`, T2 `["khong_dat", "bien_nhan_vang"]`, T3 `dat`, T5, T6, T7 KDG, `run_attempt` 1; 20, 30, 40 `TOI_THIEU(x, G)` | 1 | `l4_xoa_phep_da_do` ⇒ T3; `l4_phep_do_thanh_dat` (chuẩn hoá phép đã đo về `dat`) ⇒ T2 |
| O7 `n2_nem_dung_lai` (L9) | F4a · gốc như O1a; `LoiTiem2` khi vào khối dựng bằng chứng (hàm mức module, tên khai trong handoff) | `khung` `{}`; `luoi_an_toan` `"dung_lai_nem:" + cls(LoiTiem2)`; `ma_chi_tiet` `G`; S1; `sha_audit` null | 1 | `l9_go_khoi_bat` ⇒ `LoiTiem2` lan ra, ca bắt hẹp ⇒ ĐỎ đúng tên; `l9_tron_ma_goc` (`ma_chi_tiet` mang `LoiTiem2`) ⇒ `ma_chi_tiet`; `l9_marker_giu_luot` ⇒ `luoi_an_toan` |
| O8a `n2_nem_dung_lai_ghi_loi` | như O7, cộng POST comments trả 403 (`g.loi`) | như O7; `ghi.W5` `chua_xac_nhan` | 3 | `l9_nuot_loi_ghi` ⇒ rc 1 |
| O8b `n2_nem_d14` | F4a · gốc như O1a, cộng đồng hồ giả nhảy qua hạn pha đánh giá trước `d99` | `ma_ly_do` = `ma_chi_tiet` = `het_ngan_sach_danh_gia`; `khung` = `khung` của O1a; `luoi_an_toan` `giu_luot`; `sha_audit` null | 1 | `l9_d14_xoa_khung` ⇒ `khung` |
| O11a `n2_nem_truoc_e_t4` | F4a · `LoiTiem` ở `t4_hop_dong` | `khung` `{}`; `luoi_an_toan` `giu_luot`; S1 `G` | 1 | `c1_marker_vang` ⇒ khoá `luoi_an_toan` vắng |
| O11b `n2_nem_truoc_e_d1` | F4a · `LoiTiem` ở lời gọi `_liet_ke` của D1 (URL `…/ci-dot-bien-du.yml/runs…`) | như O11a | 1 | `c1_marker_vang` |
| O11c `n2_nem_sau_d1_truoc_e` | F4a · `LoiTiem` ở lời gọi `khung_cron` đầu tiên SAU khi `_liet_ke` của D1 trả (đầu dict `kc`, dòng 712). Bốn phần tử D1 đã về, E chưa được chấp nhận | như O11a | 1 | `c1_bia_luot_tu_d1` (lưới dựng lượt từ D1 có sẵn) ⇒ `khung` khác `{}` |
| O12a C2 | các ca `n2_can_tn_*` có sẵn | đạt như base; các đột biến `rv4_*`, `f04_*` vẫn bị giết đúng tên | — | chạy bộ test |
| O12b `n2_d14_thuong` | F4a · không tiêm; đồng hồ giả nhảy qua hạn trước `d99` | `khung` = `N_a.khung`; `ma_chi_tiet` `het_ngan_sach_danh_gia`; KHÔNG có khoá `luoi_an_toan` | 1 | `moi_luon_ghi_luoi` ⇒ khoá `luoi_an_toan` có mặt |
| O13 `n2_thuong_khong_doi` | F4a, F4b, F4a-do không tiêm; một ca S1 không qua lưới (`qua_nhieu_khung_can_soat`); thân nhịp tim trong hai PATCH của O1a | sha256 ba báo cáo bằng ba băm ở mục Fixture; ca S1 thường không có `luoi_an_toan`; thân nhịp tim không có `luoi_an_toan` (`kiem_nhip_tim` vẫn từ chối khoá lạ) | F4a 0, F4b 1, F4a-do 0; S1 thường 1 | `moi_luon_ghi_luoi` ⇒ băm; `nhip_mang_luoi` ⇒ nhịp tim |
| O14 RV5-F01 (mục tiêu 5) | ca đích của `rv5_khong_danh_gia_thanh_khong_dat` | phép so chính xác tại dòng 927 và mọi chỗ cùng dạng | — | `rv5_khong_danh_gia_thanh_khong_dat` chết đúng ca đích. Trên base đột biến này SỐNG (`reviews/luot-1` `probe_oracles.py`: 0 → 0) |

**Đếm (có đơn vị):**
- 21 hàm ca MỚI = 7 (O1a, O1b, O2a, O2b, O3a, O3b, O4) + 6 (O5-k1, bốn O5-Tk, O5-do) + 3 (O7, O8a, O8b) + 3 (O11a, O11b, O11c) + 2 (O12b, O13). O12a và O14 dùng ca có sẵn.
- 34 tên đột biến mới phân biệt trong bảng, cộng `rv5_khong_danh_gia_thanh_khong_dat`. Một tên xuất hiện ở nhiều hàng là MỘT đột biến, và phải làm ĐỎ mọi hàng ghi tên nó.

Một đột biến không đổi trường ghi ở cột phải trên chính fixture của ca đích là đột biến SAI và không được tính. Biên nào của LÕI không có điểm tiêm trên base thì khai trong handoff, không bịa đột biến. Biên đã biết: không dựng được trạng thái `kq` mang `nghia_vu` khác rỗng ở lúc nổ (O khác rỗng ⇒ S3/S4, không tới d16), xem `chua_do_duoc`.

### Cổng và hồ sơ

| # | tiêu chí | phép đo làm nó ĐỎ |
|---|---|---|
| 15 | **Bộ test**: `python3 ops/canh_tuoi_audit_test.py` rc 0; bốn dòng cuối khớp `MOI` đọc từ `.claude/dev/ci_dang_ky_test.py` của base, số bằng nhau. Handoff có DANH MỤC đột biến mới (tên, ca đích, trường đổi) và xác nhận MỌI đột biến cũ (293 tên trên `695916e`, đo `2026-12-03T01:30:09Z`) vẫn có mặt và vẫn bị giết. Không dùng tổng số làm bằng chứng phân biệt | đột biến nào sống hay chết sai tên ⇒ `DOT BIEN` lệch ⇒ ĐỎ |
| 16 | `python3 .claude/dev/ci_dang_ky_test.py` trên H: rc 0, `PHẢN CHỨNG: N/N`, hai số bằng nhau | rc ≠ 0 hay N lệch |
| 17 | Ruff F (`python3 -m ruff check --select F`, 0.15.15) trên hai tệp: số finding tại H − số tại base = 0 | delta ≠ 0 |
| 18 | `git diff --name-only <base> <H>` ra ĐÚNG hai đường dẫn; `git diff --numstat` ≤ 450 dòng thêm (ADR-0053); 0 chuỗi đánh dấu bỏ-qua-CI trong hai tệp và trong từng commit message | thêm tệp ⇒ ĐỎ; vượt 450 ⇒ DỪNG trước review |
| 19 | **M9**: `kiem-merge` K7 đạt bằng một lượt `ci-dot-bien-du.yml` `success` trên H, hoặc dòng `full_mutant_audit: <H> mien` của chủ kho | K7 THIẾU |
| 20 | **M3**: đọc diff đủ ba bước của ADR-0060 M3, gồm dòng sửa và từ khoá. `unknown` ⇒ reviewer chốt kèm lý do | K6 THIẾU |
| 21 | **`kiem-merge` khai ĐỦ đầu vào**: `--p3-offline` cho MỌI P3 còn mở; M1 xét TOÀN BỘ P0–P2, không suy từ rc của K5 | thiếu `--p3-offline` mà vẫn ghi đạt ⇒ lệch |

**Thước đo chuỗi (L6):** mọi giá trị trong bảng oracle so `==` trên giá trị JSON; `G` và `cls(·)` tính lúc chạy. Tiêu chí 15 dùng regex `MOI` đã có. Vế (b) nối dòng và vế (d) chữ/số không áp dụng.

## Kích thước

Ước lượng, SUY chứ chưa đo: mã +60–110 dòng, test +230–340 dòng (21 ca, 35 đột biến). Chỉ khi kích thước ĐO THẬT trên head dở vượt 450 dòng mới DỪNG trước review và xin `nang_tran` (**E2**), kèm numstat thật và phần việc còn lại (r133).

## Ngân sách

| trục | đơn vị | giới hạn | đã dùng | nguồn |
|---|---|---|---|---|
| soạn đặc tả | revision | 4 | 4 (r1–r4) | r133 ("tác giả 3") + quyết định thu hẹp (+1) |
| review đặc tả Codex | lượt | 4, ĐIỂM DỪNG cứng | 3 | r133 ("review đặc tả 3") + quyết định thu hẹp (+1, "4/4, ĐIỂM DỪNG") |
| lời gọi Codex mỗi PR | `codex exec` hay connector | bảng ADR-0055 (dòng khai đầu tệp) | 0 | ADR-0055 |
| executor | attempt | 3 | 0 | r132 dòng 28 |
| review mã Codex | lượt | 3 | 0 | r132 dòng 28 |
| connector | `@codex review` | 2 | 0 | r132 dòng 28 |
| CI PR Ubuntu | run | 3; chạy lại 1 | 0 | r132 dòng 28 |
| full_m9 | `ci-dot-bien-du.yml` | 1 | 0 | r132 dòng 28; ADR-0060 M9 |
| Windows | lượt | r132 ghi "Windows theo M3"; lượt Windows local của r96 chỉ cấp cho B3 | 0 | r132 dòng 28; r96 `windows_local_runs` |

Mọi dòng đều là điểm dừng. Nếu M3 của H đòi Windows thì cần một lượt được cấp cho #1561, hoặc dòng miễn của chủ kho đúng H (**E2**).

## Quy trình

Theo ADR-0060:
- M5: push MỘT lần chính, sau khi review offline approve.
- M6: PR ở draft; gọi connector `@codex review` khi PR còn draft.
- M12: audit đúng head trước khi push, qua Issue giữ chỗ.
- M8: sổ hoàn tất ghi trên #1561; hồ sơ land đi làn lưu trữ hằng tuần.

Executor commit cục bộ, KHÔNG push. `claude -p` của executor chạy với các cờ sau (r133):
- `--permission-mode acceptEdits`;
- `--allowedTools` hẹp;
- `--disallowedTools "Bash(git push:*),Bash(gh:*),Bash(curl:*),Bash(git remote:*),Bash(git reset:*),Bash(git checkout:*),Bash(git branch -D:*)"`;
- chỉ trust worktree của packet;
- đường xác thực ghi vào handoff.

Executor và reviewer phải đọc TRƯỚC khi làm: `.claude/skills/work-packet/SKILL.md` (executor) hay `.claude/skills/cross-review/SKILL.md` (reviewer), cùng `docs/PROTOCOL_DA_PHIEN.md` §7/§8/§8.3/§12 và ADR-0060/0062/0063.

Theo §8.3 và M2:
- executor tự liệt kê mọi đường của LÕI trước khi vá, mỗi đường một ca và một đột biến riêng; bảng oracle là sàn, không phải trần;
- reviewer quét toàn lớp trong lõi, và báo riêng (không tính vào verdict của lõi) các biểu hiện thuộc phần đã tách.

## luat_dung

- §12: cùng một hình dạng lỗi lặp 3 lần ⇒ dừng vá, tự xét lại và ghi `xet_lai_cach_lam`. Chỉ hỏi chủ kho khi điều kiện E thật sự xảy ra: **E1** khi không còn phương án có phép đo; **E3** khi bằng chứng mâu thuẫn quyết định chủ kho.
- ADR-0053: kích thước đo thật vượt trần ⇒ dừng trước review; `nang_tran` ⇒ **E2**.
- Chạm giới hạn ở bảng Ngân sách ⇒ dừng; xin thêm ⇒ **E2**.
- Nền đo lại trên base lệch mục Fixture ⇒ executor dừng, không vá, báo phiên điều phối. Phiên điều phối xét theo §12; chỉ thành **E3** nếu chứng minh được mâu thuẫn với quyết định chủ kho.
- ADR-0060 M1: còn P0–P2 mở ⇒ không merge. P3 mở ⇒ đóng có bằng chứng, hoặc có dòng `mien_p3:` của chủ kho (**E2**).
- ADR-0060 M9: không có lượt `ci-dot-bien-du.yml` xanh trên H trong trần ⇒ xin `full_mutant_audit` (**E2**).

## pham_vi_e

Không chạm E4, E5. Không hành động ra ngoài kho, không đổi thẩm quyền, không sửa cổng lease hay cổng merge.

## hinh_dang_ke_thua

Nguồn: `src-reviews/luot-1..5` (wp1494), đính chính M8 7196507884, `reviews/luot-1..3` (wp1561).

| lớp | số lần | trạng thái |
|---|---|---|
| `evaluation-report-evidence-dropped` | 2 ở mã wp1494 (RV4-F01, OOS-01); 3 ở đặc tả wp1561 (SP1-F01, SP2-F02, SP3-F02) | r4: lõi L1–L4/L9; X0–X6 và T6/T7 tách |
| `mutant-oracles-non-discriminating` | 4 ở wp1494; 3 ở đặc tả wp1561 (SP1-F02, SP2-F01, SP3-F01) | §12 đã kích hoạt; xem `xet_lai_cach_lam` |
| `report-contract-inconsistent` | 3 (SP1-F03, SP2-F03, SP3-F03) | r4: `DANG` chỉ gồm T1/T2/T3/T5 và `run_attempt`, một giá trị cho mọi điểm nổ; §4 không đổi |
| `precedent-over-rule` | 2 ở wp1494; 1 ở wp1561 r1 (SP1-F04); 1 ở r2 do điều phối ghi (r133) | lượt 3: đóng |
| `ad-hoc-owner-checkpoint` | 2 (SP1-F05, SP2-F05) | lượt 3: đóng |
| `measured-claims-not-reproducible` | 3 (SP1-F06, SP2-F04, SP3-F04; đều P3) | r4: số ca có đơn vị và số hạng; R của F4b có ba khung; con trỏ dòng 628, 637, 702–704, 741, 764 |
| `gate-input-under-declared` | 2 ở wp1494 | tiêu chí 21 |

## xet_lai_cach_lam

§12 đã kích hoạt cho `mutant-oracles-non-discriminating` (7 biểu hiện). r3 đổi sang bảng oracle có nền đo thật, và đóng được mười phản chứng cũ (lượt 3 xác nhận true→false). Nhưng r3 mở thêm các cặp đột biến–ca mới ở những biên mà tại điểm tiêm chưa có trạng thái khác biệt; gần hết các cặp ấy nằm ở phần mở rộng X0–X6 và T6/T7. Chủ kho chọn thu hẹp (E1).

Cách làm của r4:
1. Phạm vi nhỏ: chỉ L1–L4/L9 và các đối chứng.
2. Với mỗi cặp đột biến–ca, tác giả kiểm TRẠNG THÁI THẬT tại điểm tiêm trên base (script `do-nen-r4/do_r4.py`), không suy từ báo cáo cuối. Cặp nào không phân biệt được thì bỏ khỏi bảng và khai ra (trường hợp `nghia_vu` muộn).
3. Đột biến cần một quan sát không nằm trong JSON (ví dụ gọi lại `_gop`) thì dùng bộ đếm `goi_sau_no`.

## Đối chiếu SP1/SP2/SP3 → r4 (§8.3)

Cột "khai" là LỜI KHAI của tác giả. Nhãn `ĐÃ VÁ THẬT` · `VÁ HỜ` · `CHƯA VÁ` · `VÁ SINH LỖI MỚI` do reviewer lượt 4 quyết. **TÁCH** = chuyển sang `NO-1561-ANH-CHUP-TIEN-DO`, KHÔNG tính là vá.

| finding | lớp | nhãn lượt 3 | r4 | khai |
|---|---|---|---|---|
| SP1-F01 | `evaluation-report-evidence-dropped` | VÁ SINH LỖI MỚI | lõi L1–L4/L9 giữ; X0–X6 TÁCH | vá phần lõi; phần X TÁCH |
| SP1-F02 | `mutant-oracles-non-discriminating` | VÁ SINH LỖI MỚI | bảng oracle của lõi; mỗi cặp đột biến–ca đã kiểm trạng thái tại điểm tiêm | vá trong lõi |
| SP1-F03 | `report-contract-inconsistent` | VÁ SINH LỖI MỚI | `DANG` thu về T1/T2/T3/T5 và `run_attempt`; §4 không đổi | vá |
| SP1-F04 | `precedent-over-rule` | ĐÃ VÁ THẬT | giữ; RV5 là mục tiêu 5 | giữ |
| SP1-F05 | `ad-hoc-owner-checkpoint` | ĐÃ VÁ THẬT | giữ; ngân sách thêm dòng của quyết định thu hẹp | giữ |
| SP1-F06 | `measured-claims-not-reproducible` | VÁ SINH LỖI MỚI | xem SP3-F04 | vá |
| SP2-F01 | `mutant-oracles-non-discriminating` | VÁ SINH LỖI MỚI | O9 (X1–X5) và O10 (X6) TÁCH; phần lõi xử lý như SP3-F01 | vá phần lõi; phần X TÁCH |
| SP2-F02 | `evaluation-report-evidence-dropped` | VÁ SINH LỖI MỚI | X6 | **TÁCH** |
| SP2-F03 | `report-contract-inconsistent` | VÁ SINH LỖI MỚI | `TOI_THIEU` giữ sáu KDG + T4 `dat`; có đột biến `t4_khong_danh_gia` | vá |
| SP2-F04 | `measured-claims-not-reproducible` (P3) | VÁ SINH LỖI MỚI | xem SP3-F04 | vá |
| SP2-F05 | `ad-hoc-owner-checkpoint` | ĐÃ VÁ THẬT | giữ | giữ |
| SP3-F01 | `mutant-oracles-non-discriminating` | mở | Trong lõi: bỏ đột biến `nghia_vu` ở O1b/O2b (không phân biệt được, khai ở `chua_do_duoc`); thêm O11c (sau D1, trước E); bỏ biên sau T7; L9 dùng một khối, không còn tầng; thêm O5-do giữ phép đã đo `khong_dat`. Phần O5-T7, O7-t1/t3, O10e **TÁCH** | vá phần lõi; phần ngoài TÁCH |
| SP3-F02 | `evaluation-report-evidence-dropped` | mở | `su_kien` (X4) và va khoá ở X6 | **TÁCH** |
| SP3-F03 | `report-contract-inconsistent` | mở | biên giữa T6 và phán quyết sau T7 **TÁCH**; lõi định nghĩa `DANG` thành một giá trị cho mọi điểm nổ, không đổi §4 | lõi vá; phần T6/T7 TÁCH |
| SP3-F04 | `measured-claims-not-reproducible` (P3) | mở | đếm có đơn vị: 21 hàm ca mới + 2 ca có sẵn; R của F4b có ba khung; con trỏ dòng 628, 637, 702–704, 741, 764 | vá |

## Thay đổi r3 → r4

| chỗ | đổi |
|---|---|
| phạm vi | thu hẹp về lõi OOS-01; X0–X6, T6/T7, Q7, Q8 tách sang `NO-1561-ANH-CHUP-TIEN-DO` |
| bảng thay thế | bỏ hàng chốt ngoài và §9 X6; §6 thêm ngoại lệ (c) cho lượt đang đánh giá |
| mục tiêu | 8 → 6; thêm mục tiêu 4: đường thường giống từng byte |
| oracle | còn 21 hàm ca mới; thêm F4a-do, O5-do, O11c; bỏ O6, O7-t2/t3, O9, O10, O5-T6/T7 |
| L9 | một khối (Q4) thay cho ba tầng |

## chua_do_duoc

- Hành vi của lưới trên GitHub thật: lưới chỉ chạy khi có lỗi lập trình, mà không tiêm được lỗi vào lượt `schedule` thật. Nghiệm thu chỉ trên transport giả.
- `nghia_vu` khác rỗng trong `kq` lúc nổ: base không có điểm tiêm nào cho trạng thái này. O khác rỗng thì ra S3/S4 nên không tới d16; còn ở dòng 741, vế phải tính xong rồi mới gán. Lưới vẫn phải trả `[]`, nhưng không có đột biến riêng cho điều này.
- Kích thước là ước lượng.
- Windows: xem Ngân sách.
- Ca socket thật của wp1494: 1 ca nền `n16_socket_that` và 4 đột biến phụ thuộc `f02_nen_*`. Không đo được trong sandbox reviewer (lượt 2, 3: 480/481 ca, 289/293 đột biến vì `PermissionError`). Không cấp tín dụng cho các ca này.

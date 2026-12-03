# wp1561 r5 — LÕI OOS-01: lưới `danh_gia_nem` giữ các lượt đã đo, vẫn fail-closed (BANG-CHUNG-KHONG-MAT, lõi)
packet_id: wp1561
revision: 5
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

r5 do **Codex** soạn theo quyết định **ĐỔI TÁC GIẢ (E1)** của chủ kho, khoảng 05:36Z ngày 03-12-2026, trong yêu cầu trực tiếp giao phiên này. r1–r4 do Claude soạn. Thay r4 tại commit `9ce341590c255e576f8563084d5675eea6471a83`, sha256 `97f9d50fb674c9c7661b36f2c785d2161334a292d6553382d25f46bd9f60fd52`; đã kiểm bằng `sha256sum` trước khi sửa; `do-nen-r5/nguon.json` tái kiểm blob r4 từ Git và `HEAD_spec_matches_r4=true` (working copy r5 khác r4 là đúng). HEAD được giao: `df4120ab7fce5a3646a8e967a0553c4491bb3cea`. Review lượt 4 của Codex: `changes_requested`, **3 finding = 2 P2 (SP4-F01, SP4-F02) + 1 P3 (SP4-F03)**, nguồn `reviews/luot-4/VERDICT.md`. Chưa đóng băng, chưa lease thi công, chưa mã wp1561.

**GIỮ NGUYÊN lõi r4:** lưới `danh_gia_nem` giữ các lượt đã đo (L1–L4, L9), fail-closed và đối chứng C1–C3. Phạm vi thu hẹp theo quyết định E1 trước đó của chủ kho; r5 chỉ sửa ba finding lượt 4. Phần tách sang `NO-1561-ANH-CHUP-TIEN-DO` giữ nguyên, không mở lại và **KHÔNG tính là vá**. Việc Mission đã đăng ký successor/cài revision tương ứng là `chua_do_duoc`; yêu cầu trực tiếp là thẩm quyền soạn, không phải bằng chứng lease hay đăng ký đã hoàn tất.

**Review đặc tả 5/5 do Claude, phiên độc lập chỉ đọc, là ĐIỂM DỪNG.** Approve ⇒ chủ kho duyệt băm theo điều kiện riêng của Mission (E2), Mission ghi revision cài, rồi mới cấp lease. Còn chặn ⇒ dừng và bàn giao phiên điều phối Mission; r5 không tự cấp lượt tiếp theo. Phiên tác giả chỉ ghi SPEC, phép đo trong `do-nen-r5/` và báo cáo ngoài kho; không commit, push, GitHub ghi hay dispatch.

Ba dòng khai ADR đầu tệp giữ nguyên byte. `do_nguon.py` đo từng cặp OID/tệp: tồn tại ở OID `rc=0`, vắng ở cha `rc=128`, có đúng **1 lần/OID** trong first-parent của `origin/master` cục bộ `f40e2f4885c5f3425504470fcc3355bb1be33ca4`; kho không shallow. Đây là số đo cục bộ có thời điểm trong `nguon.json`, không xác nhận remote vừa fetch. Trước duyệt băm/cấp lease phải đo lại điều kiện hiệu lực và độ tươi ref theo ADR. Băm script và output ở mục **Bằng chứng r5**.

## nguon_cap_viec

- Packet Issue #1561. Finding **OOS-01** (P2 có điều kiện) nằm ở mục "Ngoài phạm vi, có sẵn" của review mã Codex lượt 5 cho wp1494: `refs/heads/ops/wp1494-r1:ops/specs/wp1494-r1/src-reviews/luot-5/VERDICT.md`.
- Quyết định chủ kho sau hậu kiểm ADR-0060 của B2, theo M1 thì P2 phải VÁ:
  - đính chính M8 7196507884, mục `xu_ly_chu_kho`;
  - comment miễn RV5-F01 7198022915. Phần *"Hướng xử lý: gộp vào packet vá OOS-01 (cùng tệp test) — siết phép so thành giá trị chính xác, kèm đột biến đổi khong_danh_gia → khong_dat"* là việc BẮT BUỘC (**mục tiêu 5**). Comment 7198265698 chỉ là dòng máy đọc cho K5, không rút hướng xử lý ấy.
- Hàng đợi: Mission r132 (`origin/ops/wp1172-plan-r4`, `MCR-1172-r132.md`, commit `18c6c36`) cho #1561 chạy SONG SONG với N2, vì write set rời nhau.
- Thu hẹp phạm vi và đổi tác giả: hai quyết định chủ kho nêu ở mục Trạng thái. Quyền lượt 5 đến từ yêu cầu trực tiếp, không suy từ trần cũ.

## Đặc tả gốc mà packet này sửa hành vi — bảng thay thế chuẩn tắc

Đặc tả gốc là `ops/specs/wp1494-r1/SPEC.md` r5 (sha256 `345520e1…`, `refs/heads/ops/wp1494-r1@a819291`). Chỉ các điều dưới đây đổi. Mọi điều khác giữ nguyên, gồm §7 (giao thức ghi) và §9 (mã thoát). §4 chỉ có ngoại lệ hẹp cho lượt BỊ NGẮT dưới đây.

| điều wp1494 r5 | cũ | mới (wp1561 r5) | biên áp dụng |
|---|---|---|---|
| §3 "Lưới an toàn của pha đánh giá" | ngoại lệ thoát ra ⇒ S1 `danh_gia_nem:<module>.<qualname>`, `dong_den` không tiến, pha ghi vẫn chạy | GIỮ NGUYÊN kết luận đó. Thêm: báo cáo mang các lượt đã đo theo mục tiêu 1–3 | chỉ đường lưới |
| §4 phán quyết lượt | luật completed hai bậc trên phép con đã đánh giá; luật riêng khi REST chưa completed | **Ngoại lệ đường lưới:** lượt đang đánh giá nhưng bị ngoại lệ ngắt và lượt chưa đánh giá mang `phan_quyet=khong_do_duoc`, `ma=G`; không áp lại luật completed để suy phán quyết từ phép con còn giữ. Kết quả T1/T2/T3/T5 đã ghi vẫn giữ đúng, kể cả `khong_dat`. Lượt đã hoàn tất giữ toàn bộ bản ghi, kể cả phán quyết/mã | chỉ lượt bị ngắt/chưa đánh giá trên đường lưới. O5-do: REST `completed`, T2 đỏ nhưng lượt bị ngắt trước T7 trả nên KDD/G; đường thường và C2 không đổi |
| §5 gộp khung | ưu tiên `dat > do > khong_do_duoc > dang_chay > vang` | Trên đường lưới: khung đã được `_gop` gộp xong trước khi nổ thì giữ gộp đã tính. Khung xét chưa gộp xong thì gộp `khong_do_duoc`, KỂ CẢ khung không có lượt. Khung đóng tay là `{"gop": "dong_tay", "ly_do": …}`. Lưới không gọi lại `_gop`. Trạng thái tổng vẫn S1 | chỉ đường lưới |
| §6 báo cáo | mỗi khung xét có phán quyết gộp và danh sách lượt | GIỮ, kèm ba ngoại lệ có khai báo. (a) Trước khi tập E được chấp nhận (C1) ⇒ `khung: {}`. (b) Bộ dựng bằng chứng của lưới tự nổ (L9) ⇒ `khung: {}` kèm `luoi_an_toan` = `dung_lai_nem:…`. (c) Lượt ĐANG đánh giá chỉ giữ T1, T2, T3, T5 và `run_attempt` (mục tiêu 2); T6, T7, `canh_bao`, `moc_tuoi`, `dinh_danh_definition` của lượt ấy mang giá trị của `TOI_THIEU`, phần này TÁCH sang packet kế nhiệm. Thêm trường `luoi_an_toan`, chỉ có trên đường lưới. §6 không đóng tập khoá báo cáo, nên thêm trường được | báo cáo; nhịp tim (§7, tập khoá ĐÓNG) KHÔNG đổi |

## Lớp nguyên nhân và đường của lớp

Slug lớp: `evaluation-report-evidence-dropped`. Lịch sử bàn giao ghi 2 biểu hiện ở mã trong chuỗi B2: RV4-F01 và OOS-01 (review lượt 4 giữ lịch sử này); không phải số đo mọi điểm có thể nổ.

Đo trên `f40e2f4`, `ops/canh_tuoi_audit.py` sha256 `14b5bea0…`. Executor phải ĐO LẠI và LIỆT KÊ THÊM trong phạm vi lõi. Bảng này không phải trần của lõi.

| id | đường (dòng trên `f40e2f4`) | hiện tại | trong r5? | ca |
|---|---|---|---|---|
| L1 | `_phan_luot` của lượt thứ k ≥ 2 nổ trong vòng E (721–724) | lưới (960–963) dựng `khung: {}`, mất k−1 lượt | LÕI | O1a, O1b, O2a |
| L2 | `_gop` hay bước dựng `kq["khung"]` nổ (728–732) | mất mọi lượt | LÕI | O3a, O3b, O3c |
| L3 | `_da_dong`, vòng `dong_den`, S2–S9 hay bước chọn SHA nổ (735–767) | mất khung đã dựng | LÕI | O2b, O2c, O2d, O4 |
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

ĐÚNG hai đường dẫn này. Không đụng `.claude/dev/ci_dang_ky_test.py`: regex `MOI` giữ nguyên (`nguon.json:MOI` đo regex cùng 4 đối chứng số tổng tổng hợp, không phải kết quả suite H). Phân quyền N2 theo nguồn Mission bàn giao; giao nhau của lease live chưa đo lại, phải quét trước cấp lease.

## ngoai_pham_vi

**Packet kế nhiệm `NO-1561-ANH-CHUP-TIEN-DO`** (đích theo quyết định chủ kho; đăng ký Mission: `chua_do_duoc`). Mọi mục dưới đây KHÔNG được tính là vá trong #1561:
- X0: dựng bù lượt chưa đánh giá sau cạn tổng nổ.
- X1–X5: lỗi lập trình sau pha đánh giá (chốt ngoài, luật điền trường, `ghi` với `khong_biet`, mã 3).
- X6: tuần tự hoá trong `main` (ba mức làm sạch, `xuat_nem`).
- Mô hình ảnh chụp/tiến độ cho T6, T7 của lượt đang đánh giá: `canh_bao`, `moc_tuoi`, `dinh_danh_definition`, trạng thái dở giữa T6, và phán quyết đã tính sau T7 (SP3-F03).
- `luoi_an_toan` dạng object mang `ma_goc` để giữ lớp ngoại lệ gốc khi `d14` đổi mã (Q8 của r3). Trong r5, như r4, ở O8b lớp ngoại lệ gốc KHÔNG còn trong báo cáo. Đây là biểu hiện mất bằng chứng đã biết, thuộc packet kế nhiệm.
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
| Q1 | Lượt đang đánh giá giữ ĐÚNG các kết quả T1, T2, T3, T5 đã có và `run_attempt`. Mọi trường khác lấy từ `TOI_THIEU`. Giá trị được xác định từ tiến độ tại điểm ngắt, không suy attempt từ phép cuối; sau T6 vẫn áp mức bảo toàn này | SP3-F03: hợp đồng "giữ mọi trường" không cho được một giá trị nhất quán ở biên giữa T6; phần ấy đã tách |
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
   - lượt đang đánh giá: `DANG(x, k, a, G)`;
   - lượt chưa đánh giá: `TOI_THIEU(x, G)`;
   - khung: theo bảng thay thế §5.
2. (`ops/canh_tuoi_audit.py`) **L4.** Kết quả T1, T2, T3, T5 của lượt đang đánh giá được ghi vào tiến độ NGAY khi phép con trả về. `run_attempt` được ghi ngay khi được gán sau T1 (dòng 637 trên base); **a là giá trị đã ghi**, null trước gán và giá trị thực sau gán. T1 đã trả không đồng nghĩa attempt đã được gán. O5-at0/O5-at2 khóa hai phía của biên này. Trong báo cáo lưới, lượt đang đánh giá là `DANG(x, k, a, G)`.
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

- KDD = `khong_do_duoc`; KDG = `khong_danh_gia`.
- `LoiTiem`, `LoiTiem2` là hai lớp ngoại lệ tiêm KHÁC NHAU, định nghĩa trong tệp test. `cls(E)` = `E.__module__ + "." + E.__qualname__`; `G` = `"danh_gia_nem:" + cls(LoiTiem)`. Cả hai được tính lúc chạy. Mọi phép so là `==` trên giá trị JSON; mã thoát cũng so `==`.
- `N_a`, `N_b`, `N_d` là báo cáo của F4a, F4b, F4a-do chạy KHÔNG tiêm. `N(x)` là dict ĐẦY ĐỦ (mọi khoá) của lượt x trong báo cáo nền của cùng fixture. Mọi phép "bằng" so TOÀN BỘ dict và đúng thứ tự `luot`.
- `TOI_THIEU(x, ma)` có ĐÚNG tập khoá `{id, head_sha, khung, run_attempt, canh_bao, moc_tuoi, phan_quyet, ma, phep}`:
  - `id`, `head_sha`, `khung` là của lượt x;
  - `run_attempt` null, `canh_bao` `[]`, `moc_tuoi` null;
  - `phan_quyet` `"khong_do_duoc"`, `ma` = ma;
  - `phep`: T1, T2, T3, T5, T6, T7 = `["khong_danh_gia", null]`, T4 = `["dat", "dat"]`;
  - KHÔNG có `dinh_danh_definition`.

  Đây đúng là hình `_luot_trong` (dòng 625–629 trên base) cộng ba khoá phán quyết. T4 gán ở dòng 628 vì nếu T4 khác `dat` thì đã `return s1` ở 702–704 trước E.
- `DANG(x, k, a, ma)`, với k ∈ {∅, T1, T2, T3, T5} là phép con cuối đã trả và được ghi, theo thứ tự T1 → T2 → T3 → T5; **a là `run_attempt` đã ghi trong tiến độ tại điểm ngắt**, độc lập với k:
  - bắt đầu từ `TOI_THIEU(x, ma)`;
  - chép đúng kết quả T1/T2/T3/T5 đã ghi vào tiến độ; các phép chưa chạy/bị bỏ qua giữ `["khong_danh_gia", null]`. Các fixture cho kết quả đã ghi bằng `N(x).phep[Tj]`, được đối chiếu snapshot trong `r5.json`;
  - `run_attempt = a`; không lấy từ `N(x)` hay `run` REST khi tiến độ chưa gán;
  - O5-at0 và O5-at2 đều k=T1 nhưng a lần lượt null và 2. O5-do k=T3, a=1; T5 bị bỏ qua vì T2 đỏ;
  - nổ sau T5 (trong T6/T7) vẫn chỉ chép bốn phép thuộc lõi và a; metadata khác theo `TOI_THIEU` (Q1). Phán quyết lượt bị ngắt luôn KDD/ma theo ngoại lệ §4.
- `goi_sau_no(f)` = số lần **bắt đầu lời gọi** f sau lần ném `LoiTiem` gốc. Không tính lời gọi đang có trên stack lúc ném. Bộ đếm độc lập với JSON, không xóa khi bỏ kết quả hoặc khi bắt lỗi thứ hai.
- **Q3 — bộ đếm bắt buộc:** 12 cửa = 1 evaluator (`_phan_luot`) + 8 cửa phép con (`_t1`, `_t2`, `_t3`, `t4_hop_dong`, `_t5`, `goi_tieu_dung`, `tieu_dung`, `_t7`) + 1 `_gop` + 1 `_luot_trong` + 1 transport đánh giá. Mỗi cửa phải bằng **0 lời gọi sau lỗi** trong mọi ca lưới. Transport đánh giá chỉ đếm khi ngữ cảnh còn `pha_dg=True`; I/O D8/D9 và W1–W8 sau khi đổi sang pha ghi không bị cấm, được kiểm riêng bằng nhật ký writer. Executor phải spy chính transport được truyền vào `chay`, không thay bằng đếm PATCH/POST. `do_r5.py` dùng `sys.setprofile` đếm call riêng với `sys.settrace` tiêm lỗi; bộ đếm không phụ thuộc callback tiêm lỗi.
- Tại O1a, mỗi mutant `q3_goi_lai_*` gọi lại đúng cửa tương ứng **1 lần trực tiếp**, bỏ kết quả rồi tiếp tục trả báo cáo như cũ. Lời gọi lồng có thể làm các bộ đếm khác tăng. Cửa đích phải tăng >0 và ca đỏ đúng tên dù JSON/rc/PATCH/POST bằng gốc. Đây là **11 mutant**; `_gop` có mutant riêng ở O3a. Số tăng chính xác của từng cửa và GET được lưu trong từng `pairs[].base_point`; không suy từ số lời gọi trực tiếp.

- Mỗi ca kiểm ĐỦ mọi trường ghi ở hàng của nó.

### Fixture — đo trên base

Bằng chứng chuẩn cho mọi lời khai về nền/điểm tiêm/kỳ vọng dưới đây là `do-nen-r5/do_r5.py` → `r5.json` và `do_r5.out`; định danh/con trỏ mã là `do_nguon.py` → `nguon.json`. Thời điểm và băm đầy đủ ở **Bằng chứng r5**. Các script r3/r4 là lịch sử, không dùng làm chứng cứ r5; đặc biệt predicate O2b của r4 luôn false đã được thay bằng predicate kiểm đúng caller và dòng base.

Base bất biến: `f40e2f4885c5f3425504470fcc3355bb1be33ca4`; mã `14b5bea083d239fc94fcb3dcac61d419675421eef77b639dec736e238cd5e264`, test `b76093710feeeffb8f2853304980d9cc5c6870cb4a945af35cae6d74ed3f48bb`. `prepare_base.py` clone ra thư mục tạm ngoài `src/`, ghim cấu hình, kiểm băm rồi tự dọn. Không sửa hai tệp đích trong `src/`.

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

Mỗi ID O mới là một hàm ca `n2_*`; dòng O5-Tk rút gọn bốn ID/hàm. O12a là nhóm sáu hàm cũ; O14 trỏ lại một hàm của nhóm ấy.
- Đột biến phải chết bởi `TinHieuChotCa` của đúng ca ghi ở cột ấy. Cột cuối nói TRƯỜNG nào, trên CHÍNH fixture ấy, bị đổi.
- Mọi hàng đi đường lưới phải kiểm trọn mục tiêu 3: S1/G, SHA null, watermark cũ, nghĩa vụ rỗng và marker, trừ O8b theo d14. O12a/O12b/O13/O14 là đối chứng không đi lưới. O7/O8a dùng marker lỗi dựng lại.
- **Mặc định writer đã đo theo từng điểm tiêm**, không suy từ nền: với mọi ca tiêm trừ O8a, `ghi = {"W0":"vang","W2":"da_gui","W3":"dat","W5":"da_gui","W6":"dat","W7":"da_gui","W8":"dat"}`, **2 PATCH vật lý + 1 POST vật lý**. O8a ghi ngoại lệ đầy đủ ở hàng của nó. O12a/O14 theo ca có sẵn, không thừa kế mặc định này; O12b và ba nền O13 được đo riêng. O13 S1 thường và heartbeat có bản ghi riêng ở `controls`/`points.O1a.heartbeats`.
- Mỗi hàng trỏ `r5.json:points.<id>` và `expected_contracts.<id>` (O12a/O14 ở `controls.C2_*`/`controls.RV5_*`); mỗi cặp trỏ `pairs[]` theo `(row, mutant)`, chứa lần tiêm base mới, snapshot, trường trước/sau, chứng nhân phát lại xanh→đỏ. **Đó là phát lại JSON của hợp đồng**, chưa phải hiện thực hay mutant wp1561. Ngoại lệ: các cửa Q3 chạy lời gọi lại thật bằng wrapper base; C2/RV5 chạy mutant thật trên bản sao tạm, quan sát neo thực thi theo từng ca; đây là đối chứng cạn tài nguyên, không ném `LoiTiem`. O7/O8a chỉ tiêm được lỗi gốc trên base, điểm helper mới vẫn `chua_do_duoc`.

| ca | fixture · điểm tiêm | kỳ vọng chính xác | rc `==` | đột biến ⇒ trường đổi trên fixture này |
|---|---|---|---|---|
| O1a `n2_nem_sau_hai_luot` (bắt buộc theo Issue) | F4a · `LoiTiem` ở lần gọi `_phan_luot` thứ 3 (lượt 30), trước mọi phép con | S1 `G`; `khung` P `{"gop": "khong_do_duoc", "luot": [TOI_THIEU(30, G), TOI_THIEU(40, G)]}`, F `{"gop": "khong_do_duoc", "luot": [N_a(10), N_a(20)]}`; `luoi_an_toan` `giu_luot` | 1 | `l1_khung_rong` (dựng `{}` như base) ⇒ `khung`; `l1_bo_luot_cuoi` ⇒ lượt 40 vắng; `l1_doi_attempt` ⇒ `N_a(20).run_attempt`; `l1_bo_c10` ⇒ `N_a(20).canh_bao`, `dinh_danh_definition`; `l1_chua_chay_khong_dat` ⇒ `phep` lượt 40; `t4_khong_danh_gia` (T4 của `TOI_THIEU` thành KDG) ⇒ `phep.T4` lượt 30, 40; `l1_gop_bia_dat` (gộp khung chưa gộp từ các lượt giữ được) ⇒ gộp F `dat`. Ca này chạy trên base ĐỎ đúng tên. `q3_goi_lai_phan_luot` ⇒ bộ đếm `_phan_luot`; `q3_goi_lai_t1` ⇒ bộ đếm `_t1`; `q3_goi_lai_t2` ⇒ bộ đếm `_t2`; `q3_goi_lai_t3` ⇒ bộ đếm `_t3`; `q3_goi_lai_t4_hop_dong` ⇒ bộ đếm `t4_hop_dong`; `q3_goi_lai_t5` ⇒ bộ đếm `_t5`; `q3_goi_lai_goi_tieu_dung` ⇒ bộ đếm `goi_tieu_dung`; `q3_goi_lai_tieu_dung` ⇒ bộ đếm `tieu_dung`; `q3_goi_lai_t7` ⇒ bộ đếm `_t7`; `q3_goi_lai_luot_trong` ⇒ bộ đếm `_luot_trong`; `q3_goi_lai_transport_dg` ⇒ bộ đếm `transport_dg` (mỗi cửa từ 0 lên >0, bỏ kết quả) |
| O1b `n2_nem_sau_hai_luot_b` | F4b · như O1a | S1 `G`; `nghia_vu` `[]`; `dong_den` `2026-11-14T19:17:00Z`; `khung` 11-21 `{"gop": "khong_do_duoc", "luot": []}`, 11-28 `{"gop": "dong_tay", "ly_do": "dong thu cong"}`, P và F như O1a nhưng lượt lấy từ `N_b(x)` | 1 | `l1_bo_dong_tay` ⇒ khung 11-28 vắng; `l1_bo_khung_rong` ⇒ khung 11-21 vắng; `l1_rong_vang` (khung rỗng chưa gộp mang `vang`) ⇒ gộp 11-21 |
| O2a `n2_nem_khong_xanh` | F4a · như O1a | `trang_thai` `khong_do_duoc`; `sha_audit` null; `dong_den` `2026-11-28T19:17:00Z` (nền: `fresh`, `e`×40, `2026-12-05…`) | 1 | `l1_ra_fresh` ⇒ `trang_thai`; `l1_chon_sha` (chọn SHA từ lượt `dat` giữ được) ⇒ `sha_audit`; `l1_tien_dong_den` ⇒ `dong_den` |
| O2b `n2_nem_muon` | F4a · `LoiTiem` ở lời gọi `viet` tại d16 (dòng 764 base), tức SAU khi `kq["dong_den"]` đã là `2026-12-05…` (dòng 741) | S1 `G`; `sha_audit` null; `dong_den` `2026-11-28T19:17:00Z`; `khung` = `N_a.khung` (mọi khung đã gộp xong); `luoi_an_toan` `giu_luot` | 1 | `l3_giu_dong_den_muon` (lưới chép `kq["dong_den"]`) ⇒ `dong_den`; `l2_gop_moi_khung_kdd` (bỏ gộp đã tính) ⇒ gộp P, F thành `khong_do_duoc` |
| O2c `n2_nem_muon_nghia_vu` | F4b · `sys.settrace`, sự kiện line tại `_danh_gia:766`, ngay trước `kq.update(trang_thai=s, ma=ma)`. Snapshot `nghia_vu=[{"khung":"2026-11-21T19:17:00Z","gop":"vang"}]` | S1 G; `nghia_vu=[]`; `sha_audit=null`; `dong_den=2026-11-14T19:17:00Z`; `khung=N_b.khung`; marker `giu_luot` | 1 | `l3_giu_nghia_vu_muon` (chép nghĩa vụ cũ) ⇒ `nghia_vu` từ [] thành danh sách 1 nghĩa vụ 11-21 |
| O2d `n2_nem_muon_sha` | F4a · cùng điểm 766; snapshot SHA = `e`×40, watermark = P | S1 G; `sha_audit=null`; `dong_den=2026-11-28T19:17:00Z`; `nghia_vu=[]`; `khung=N_a.khung`; marker `giu_luot` | 1 | `l3_giu_sha_muon` (GIỮ SHA đã chọn trước lỗi) ⇒ `sha_audit` từ null thành `e`×40 |
| O3a `n2_nem_trong_gop_1` | F4a · `LoiTiem` ở lần gọi `_gop` thứ 1 (khung P) | `khung` P `{"gop": "khong_do_duoc", "luot": [N_a(30), N_a(40)]}`, F `{"gop": "khong_do_duoc", "luot": [N_a(10), N_a(20)]}`; `goi_sau_no(_gop)` = 0; S1 `G` | 1 | `l2_khung_rong` ⇒ `khung`; `l2_goi_lai_gop` (lưới gọi `_gop` để dựng gộp) ⇒ `goi_sau_no(_gop)` = 2 và gộp `dat` |
| O3b `n2_nem_trong_gop_2` | F4a · `LoiTiem` ở lần gọi `_gop` thứ 2 (khung F) | `khung` P `{"gop": "dat", …}`, F `{"gop": "khong_do_duoc", …}`, lượt như O3a; `goi_sau_no(_gop)` = 0 | 1 | `l2_gop_moi_khung_kdd` ⇒ gộp P |
| O3c `n2_nem_sau_gop_truoc_khung` | F4a · gọi `viet` tại caller `_danh_gia:732`: `_gop` P đã trả `dat`, `gop[P]=dat`, `kq.khung={}`, chưa gộp F | như O3b: P gộp `dat`, F gộp KDD, bốn lượt bằng N_a; các bộ đếm sau lỗi bằng 0 | 1 | `l2_chi_chup_khung` (chỉ chụp kq, mất gộp đã trả) ⇒ P.gop thành KDD; `l2_gop_moi_khung_kdd` ⇒ P.gop thành KDD |
| O4 `n2_nem_sau_khung` | F4b · `LoiTiem` ở lần gọi `_da_dong` thứ 1 | `khung` = `N_b.khung` (11-21 đã gộp `vang`); S1 `G`; `nghia_vu` `[]`; `dong_den` `2026-11-14T19:17:00Z` | 1 | `l3_khung_rong` ⇒ `khung`; `l3_xoa_phep` (giữ id, `phep` `{}`) ⇒ `phep`; `l2_gop_moi_khung_kdd` ⇒ gộp 11-21 |
| O5-k1 `n2_nem_giua_luot_k1` | F4a · `LoiTiem` khi vào `_t2` lần 1 (lượt 10) | lượt 10 `DANG(10, T1, 1, G)` (`run_attempt` 1, T1 `dat`); 20, 30, 40 `TOI_THIEU(x, G)`; gộp P, F `khong_do_duoc` | 1 | `l4_bo_luot_dang_chay` ⇒ lượt 10 vắng; `l4_bo_attempt` ⇒ `run_attempt` null; `l4_ghi_cuoi_ham` (chỉ ghi phép con khi gắn `phep`, như base) ⇒ T1 KDG |
| O5-T1 · O5-T2 · O5-T3 · O5-T5 `n2_nem_giua_luot_<Tk>` (bốn ca) | F4a · lượt 20 (lần gọi `_phan_luot` thứ 2). Sau T1 = vào `_t2`; sau T2 = vào `_t3`; sau T3 = vào `_t5`; sau T5 = vào `goi_tieu_dung` | lượt 10 `N_a(10)`; lượt 20 `DANG(20, Tk, 2, G)` (`run_attempt` 2; `canh_bao` `[]`; không có `dinh_danh_definition`); 30, 40 `TOI_THIEU(x, G)` | 1 | `l4_ghi_cuoi_ham` ⇒ `phep.Tk` KDG ở cả bốn ca; `l4_xoa_phep_da_do` (bỏ phép con trả về cuối cùng) ⇒ `phep.Tk`; `l4_phep_sau_thanh_dat` (phép chưa chạy mang `dat`) ⇒ phép sau k: ở O5-T1, T2, T3 là T2/T3/T5, ở O5-T5 là T6 |
| O5-at0 `n2_nem_truoc_gan_attempt` | F4a · lượt 20, trace line `_phan_luot:637` TRƯỚC phép gán attempt; T1 đã dat, `ra.run_attempt=null` | 10=N_a(10); 20=`DANG(20,T1,null,G)`; 30/40 tối thiểu; P/F gộp KDD; không suy attempt=2 từ REST | 1 | `l4_suy_attempt_tu_k` ⇒ attempt null→2; `l4_ghi_cuoi_ham` ⇒ T1 dat→KDG |
| O5-at2 `n2_nem_sau_gan_attempt` | F4a · lượt 20, trace line `_phan_luot:638`, SAU gán 637, TRƯỚC bước `chua_xong`; T1 dat, `ra.run_attempt=2` | như O5-at0 nhưng 20=`DANG(20,T1,2,G)` | 1 | `l4_bo_attempt` ⇒ attempt 2→null; `l4_ghi_cuoi_ham` ⇒ T1 dat→KDG |
| O5-do `n2_nem_giua_luot_do` | F4a-do · `LoiTiem` khi vào `_t7` lần 1 (lượt 10; T5 bị bỏ vì T2 `khong_dat`, T6 không chạy) | lượt 10 = `DANG(10, T3, 1, G)`: T1 `dat`, T2 `["khong_dat", "bien_nhan_vang"]`, T3 `dat`, T5, T6, T7 KDG, `run_attempt` 1; 20, 30, 40 `TOI_THIEU(x, G)` | 1 | `l4_xoa_phep_da_do` ⇒ T3; `l4_phep_do_thanh_dat` (chuẩn hoá phép đã đo về `dat`) ⇒ T2; `l4_ap_lai_phan_quyet_completed` ⇒ lượt 10 từ KDD/G thành `khong_dat/bien_nhan_vang` (trái ngoại lệ §4) |
| O7 `n2_nem_dung_lai` (L9) | F4a · gốc như O1a; `LoiTiem2` khi vào khối dựng bằng chứng (hàm mức module, tên khai trong handoff) | `khung` `{}`; `luoi_an_toan` `"dung_lai_nem:" + cls(LoiTiem2)`; `ma_chi_tiet` `G`; S1; `sha_audit` null | 1 | `l9_go_khoi_bat` ⇒ `LoiTiem2` lan ra, ca bắt hẹp ⇒ ĐỎ đúng tên; `l9_tron_ma_goc` (`ma_chi_tiet` mang `LoiTiem2`) ⇒ `ma_chi_tiet`; `l9_marker_giu_luot` ⇒ `luoi_an_toan` |
| O8a `n2_nem_dung_lai_ghi_loi` | như O7, cộng POST comments trả 403 (`g.loi`) | như O7; **toàn bộ** `ghi={"W0":"vang","W2":"da_gui","W3":"dat","W5":"chua_xac_nhan"}`; **1 PATCH + 1 POST**; vắng W6/W7/W8 và không đọc lại comment. Writer đo bằng lỗi gốc O1a + POST403; helper L9 chưa đo | 3 | `l9_nuot_loi_ghi` ⇒ rc 1 |
| O8b `n2_nem_d14` | F4a · gốc như O1a, cộng đồng hồ giả nhảy qua hạn pha đánh giá trước `d99` | `ma_ly_do` = `ma_chi_tiet` = `het_ngan_sach_danh_gia`; `khung` = `khung` của O1a; `luoi_an_toan` `giu_luot`; `sha_audit` null | 1 | `l9_d14_xoa_khung` ⇒ `khung` |
| O11a `n2_nem_truoc_e_t4` | F4a · `LoiTiem` ở `t4_hop_dong` | `khung` `{}`; `luoi_an_toan` `giu_luot`; S1 `G` | 1 | `c1_marker_vang` ⇒ khoá `luoi_an_toan` vắng |
| O11b `n2_nem_truoc_e_d1` | F4a · `LoiTiem` ở lời gọi `_liet_ke` của D1 (URL `…/ci-dot-bien-du.yml/runs…`) | như O11a | 1 | `c1_marker_vang` |
| O11c `n2_nem_sau_d1_truoc_e` | F4a · `LoiTiem` ở lời gọi `khung_cron` đầu tiên SAU khi `_liet_ke` của D1 trả (đầu dict `kc`, dòng 712). Bốn phần tử D1 đã về, E chưa được chấp nhận | như O11a | 1 | `c1_bia_luot_tu_d1` (lưới dựng lượt từ D1 có sẵn) ⇒ `khung` khác `{}` |
| O12a C2 | 6 hàm có sẵn: `n2_can_tn_t2`, `n2_can_tn_t5`, `n2_can_tn_giu_luot`, `n2_can_tn_chua_danh_gia`, `n2_can_tn_khong_dung_luot_giu`, `n2_can_tn_cung_goi` | đạt như base; các đột biến `rv4_*`, `f04_*` vẫn bị giết đúng tên | — | chạy bộ test |
| O12b `n2_d14_thuong` | F4a · không tiêm; đồng hồ giả nhảy qua hạn trước `d99` | `khung` = `N_a.khung`; `ma_chi_tiet` `het_ngan_sach_danh_gia`; KHÔNG có khoá `luoi_an_toan` | 1 | `moi_luon_ghi_luoi` ⇒ khoá `luoi_an_toan` có mặt |
| O13 `n2_thuong_khong_doi` | F4a, F4b, F4a-do không tiêm; một ca S1 không qua lưới (`qua_nhieu_khung_can_soat`); thân nhịp tim trong hai PATCH của O1a | sha256 ba báo cáo bằng ba băm ở mục Fixture; ca S1 thường không có `luoi_an_toan`; thân nhịp tim không có `luoi_an_toan` (`kiem_nhip_tim` vẫn từ chối khoá lạ) | F4a 0, F4b 1, F4a-do 0; S1 thường 1 | `moi_luon_ghi_luoi` ⇒ băm; `nhip_mang_luoi` ⇒ nhịp tim |
| O14 RV5-F01 (mục tiêu 5) | `n2_can_tn_chua_danh_gia` (đã thuộc O12a), ca đích của `rv5_khong_danh_gia_thanh_khong_dat` | phép so chính xác tại dòng 927 và mọi chỗ cùng dạng | — | `rv5_khong_danh_gia_thanh_khong_dat` chết đúng ca đích. Trên base đột biến này SỐNG (ca cũ 0 → 0); chứng nhân độc lập so giá trị chính xác 0 → 3 đúng tên (`r5.json:controls.RV5_*`), chưa sửa ca sản phẩm |

**Đếm (có đơn vị, thời điểm = `r5.json.measured_at_utc`; kiểm bảng bởi `kiem_spec.py`):**
- **26 hàm ca mới** = 21 hàm giữ từ r4 + 5 hàm thêm (O2c, O2d, O3c, O5-at0, O5-at2). Phân rã đầy đủ: 10 hàm O1/O2/O3/O4 + 8 hàm O5 (k1, T1, T2, T3, T5, do, at0, at2) + 3 hàm O7/O8 + 3 hàm O11 + 2 hàm O12b/O13.
- **6 hàm có sẵn** thuộc O12a; O14 dùng lại `n2_can_tn_chua_danh_gia`, không phải hàm thứ bảy. Tổng trong bảng là **32 hàm phân biệt = 26 mới + 6 cũ**; **28 đơn vị oracle = 26 đơn vị mới + 2 nhóm cũ (O12a/O14)**, không đồng nhất đơn vị oracle với hàm.
- **51 tên mutant thêm vào registry dự kiến = 50 tên lõi + 1 RV5**. 50 tên lõi = 34 tên giữ r4 + 16 tên thêm r5 (11 cửa Q3 + 2 reset muộn + 1 chụp gộp + 1 suy attempt + 1 phán quyết completed). Có **69 cặp mutant–ca lõi = 49 cặp r4 + 20 cặp r5** (11 Q3 + 2 reset + 2 O3c + 4 biên attempt + 1 O5-do); cộng **1 cặp RV5**. O12a giữ **9 tên mutant cũ, 11 cặp mutant–ca**. Mỗi tên xuất hiện nhiều hàng chỉ đếm một tên nhưng phải đỏ mọi ca đích: tổng **81 cặp = 69 + 1 + 11**, **60 tên phân biệt = 50 + 1 + 9**.
- Trên base, **22 hàm chứng nhân tiêm đỏ đúng tên + 2 hàm đối chứng xanh + 2 hàm L9 chưa đo = 26 hàm mới**. Đây là kiểm hợp đồng r5 trên base, không là 26 ca sản phẩm đã được cài. Các ca C2 xanh, RV5 cũ còn sống. Không suy tổng xanh của H từ các phép cộng này.

**Điểm tiêm và tái lập trên H:** `sys.settrace` dùng tên hàm + sự kiện call/line + điều kiện caller/id. O2b chỉ bắn khi caller `_danh_gia` ở dòng 764; phải có `fired=true`, rc1 và snapshot watermark=P, không dùng predicate luôn false. O2c/O2d bắn ở sự kiện line 766 **trước** update cuối; O3c ở call `viet` caller732; O5-at0/at2 ở line637/638. Các số dòng chỉ thuộc base đã ghim băm. Trên H, executor tìm lại câu lệnh bằng AST hoặc neo duy nhất trong đúng hàm, ghi ánh xạ base→H và kiểm **tiền điều kiện trạng thái** tương ứng: nghĩa vụ khác rỗng, SHA khác null, gộp P đã trả nhưng chưa gắn khung, attempt trước/sau gán. Nếu refactor đổi tên/chỗ chứa tiến độ thì spy/trace tại biên tương đương và khai nó trong handoff; không sửa mã sản phẩm để ép dữ liệu kỳ vọng, không thêm cờ runtime đổi quyết định. Không tìm được biên hoặc tiền điều kiện không đạt ⇒ ca đo đỏ/`chua_do_duoc`, không cấp tín dụng chỉ vì đã gọi script. Luôn hoàn nguyên trace/profile/spy bằng `finally`.

**Đính chính SP4-F01:** lời r4 “base không có điểm tiêm nghĩa vụ” là SAI. F4b không tới d16 chỉ loại điểm 764; điểm 766 sau gán 741 vẫn có 1 nghĩa vụ 11-21. F4a tại cùng điểm có SHA `e`×40 sau gán 765. O2c/O2d đo cả hai, không chuyển việc reset sang successor.

Một đột biến không đổi trường ở cột phải trên đúng fixture là đột biến sai, không được tính. Cặp O7/O8a có snapshot lỗi gốc nhưng **chưa có điểm helper**: phát lại không thay nghiệm thu sau thi công. Khi có H, mọi ca phải đạt trên gốc H rồi mutant làm đỏ đúng tên bằng `TinHieuChotCa`; rc4 hay gốc đã đỏ không phải giết mutant. Bảng và script chỉ là sàn của lõi; biểu hiện lõi bị bỏ sót mà reviewer tìm được vẫn tính finding.

### Cổng và hồ sơ

| # | tiêu chí | phép đo làm nó ĐỎ |
|---|---|---|
| 15 | **Bộ test**: `python3 ops/canh_tuoi_audit_test.py` rc 0; bốn dòng cuối khớp `MOI` đọc từ `.claude/dev/ci_dang_ky_test.py` của base, số bằng nhau. Handoff có DANH MỤC đột biến mới (tên, ca đích, trường đổi) và xác nhận MỌI đột biến cũ (293 tên trên `695916e`, đo `2026-12-03T01:30:09Z`) vẫn có mặt và vẫn bị giết trên H. `r5.json:controls.registry` đo lại 293 tên/293 tên phân biệt trên base; r5 chỉ chạy lại 9 tên C2 và RV5, không khai đã chạy đủ 293 mutant. Không dùng tổng số làm bằng chứng phân biệt | đột biến nào sống hay chết sai tên ⇒ `DOT BIEN` lệch ⇒ ĐỎ |
| 16 | `python3 .claude/dev/ci_dang_ky_test.py` trên H: rc 0, `PHẢN CHỨNG: N/N`, hai số bằng nhau | rc ≠ 0 hay N lệch |
| 17 | Ruff F (`python3 -m ruff check --select F`, 0.15.15) trên hai tệp: số finding tại H − số tại base = 0 | delta ≠ 0 |
| 18 | `git diff --name-only <base> <H>` ra ĐÚNG hai đường dẫn; `git diff --numstat` ≤ 450 dòng thêm (ADR-0053); 0 chuỗi đánh dấu bỏ-qua-CI trong hai tệp và trong từng commit message | thêm tệp ⇒ ĐỎ; vượt 450 ⇒ DỪNG trước review |
| 19 | **M9**: `kiem-merge` K7 đạt bằng một lượt `ci-dot-bien-du.yml` `success` trên H, hoặc dòng `full_mutant_audit: <H> mien` của chủ kho | K7 THIẾU |
| 20 | **M3**: đọc diff đủ ba bước của ADR-0060 M3, gồm dòng sửa và từ khoá. `unknown` ⇒ reviewer chốt kèm lý do | K6 THIẾU |
| 21 | **`kiem-merge` khai ĐỦ đầu vào**: `--p3-offline` cho MỌI P3 còn mở; M1 xét TOÀN BỘ P0–P2, không suy từ rc của K5 | thiếu `--p3-offline` mà vẫn ghi đạt ⇒ lệch |

**Thước đo chuỗi (L6):** mọi giá trị trong bảng oracle so `==` trên giá trị JSON; `G` và `cls(·)` tính lúc chạy. Tiêu chí 15 dùng regex `MOI` đã có. Vế (b) nối dòng và vế (d) chữ/số không áp dụng.

## Kích thước

`chua_do_duoc`: chưa có mã H nên chưa có numstat thi công. Ước lượng r4 +60–110 dòng mã và +230–340 dòng test không được dùng làm số đo hay bảo đảm cho r5 với 26 ca/51 tên mutant thêm. Chỉ khi numstat THẬT vượt trần ADR-0053 mới dừng trước review và xin `nang_tran` (**E2**) kèm phần việc còn lại. Quyền soạn hiện tại không cấp quyền nâng trần mã.

## Ngân sách

| trục | đơn vị | giới hạn | đã dùng | nguồn |
|---|---|---|---|---|
| soạn đặc tả | revision | 5 | 5 (r1–r5) | quyết định đổi tác giả E1 của chủ kho, 03-12 khoảng 05:36Z |
| review đặc tả (lượt 5 do Claude) | lượt | 5, ĐIỂM DỪNG | 4 (lượt 1–4 do Codex); còn 1 lượt Claude | quyết định đổi tác giả E1 của chủ kho |
| lời gọi Codex mỗi PR | `codex exec` hay connector | bảng ADR-0055 (dòng khai đầu tệp) | 0 | ADR-0055 |
| executor | attempt | 3 | 0 | r132 dòng 28 |
| review mã Codex | lượt | 3 | 0 | r132 dòng 28 |
| connector | `@codex review` | 2 | 0 | r132 dòng 28 |
| CI PR Ubuntu | run | 3; chạy lại 1 | 0 | r132 dòng 28 |
| full_m9 | `ci-dot-bien-du.yml` | 1 | 0 | r132 dòng 28; ADR-0060 M9 |
| Windows | lượt | r132 ghi "Windows theo M3"; lượt Windows local của r96 chỉ cấp cho B3 | 0 | r132 dòng 28; r96 `windows_local_runs` |

Số đã dùng của các trục thi công/PR giữ lời khai bàn giao r4, **chưa audit độc lập toàn lịch sử dịch vụ**; không coi chúng là phép đo chi tiêu mới. Ngân sách soạn/review đặc tả ở thời điểm bàn giao r5 theo quyết định trực tiếp. Các trần độc lập, trần chạm trước dừng; không cộng khác đơn vị. Nếu M3 của H đòi Windows thì cần một lượt được cấp cho #1561, hoặc dòng miễn của chủ kho đúng H (**E2**).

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

Nguồn: `src-reviews/luot-1..5` (wp1494), đính chính M8 7196507884, `reviews/luot-1..4` (wp1561). Cột số lần ghi rõ đơn vị lượt hay biểu hiện; không cộng nhóm trong cùng finding thành lượt. Các số kế thừa wp1494 là lời khai lịch sử theo verdict lượt 4, chưa audit lại toàn chuỗi wp1494; nguồn được băm ở `nguon.json`.

| lớp | số lần | trạng thái |
|---|---|---|
| `evaluation-report-evidence-dropped` | 2 biểu hiện mã wp1494 (RV4-F01, OOS-01); 3 finding wp1561 (SP1-F01, SP2-F02, SP3-F02); lượt 4 quét lại, không mở ID trùng | r5 giữ r4: lõi L1–L4/L9; X0–X6 và T6/T7 tách |
| `mutant-oracles-non-discriminating` | 4 mục ghi nhận kế thừa wp1494 + 4 finding wp1561 (SP1-F02, SP2-F01, SP3-F01, SP4-F01) = 8 mục trong sổ lớp; riêng wp1561 là 4 lượt review | §12 đã kích hoạt; xem `xet_lai_cach_lam` |
| `report-contract-inconsistent` | 4 lượt wp1561 (SP1-F03, SP2-F03, SP3-F03, SP4-F02) | r5: a lấy từ tiến độ, ngoại lệ §4 cho lượt bị ngắt, O8a ghi đủ dict writer |
| `precedent-over-rule` | 2 biểu hiện wp1494; 1 finding wp1561 r1 (SP1-F04); 1 lần ở r2 do điều phối ghi (r133) | lượt 3: đóng |
| `ad-hoc-owner-checkpoint` | 2 lượt wp1561 (SP1-F05, SP2-F05) | lượt 3: đóng |
| `measured-claims-not-reproducible` | 4 lượt wp1561 (SP1-F06, SP2-F04, SP3-F04, SP4-F03; đều P3) | r5: đếm hàm/nhóm/cặp riêng; predicate O2b bắn thật; snapshot từng cặp |
| `gate-input-under-declared` | 2 biểu hiện wp1494 | tiêu chí 21 |

## xet_lai_cach_lam

§12 đã kích hoạt; đổi tác giả E1 không đặt lại lịch sử. Sổ lớp oracle có **8 mục ghi nhận = 4 mục kế thừa wp1494 + 4 finding wp1561**; riêng wp1561 đã xuất hiện ở **4 lượt review**. Không suy số lượt wp1494 từ số mục bàn giao. Lượt 4 gom **8 nhóm biểu hiện = 3 nhóm SP4-F01 + 3 nhóm SP4-F02 + 2 nhóm SP4-F03**, không phải 8 finding mới. R4 có băm fixture đúng nhưng suy rộng từ một điểm không tới được thành “không có điểm tiêm”; mặc định writer bị chép từ nền; phép đo O2b không bắn.

Cách làm r5 theo quyết định đổi tác giả:
1. Giữ phạm vi lõi và phần tách. Tái dẫn xuất từ code base và review, không dùng kết luận r4 làm số đo.
2. Mỗi cặp oracle chạy điểm tiêm base riêng, bắt buộc `fired`, lưu snapshot và trường trước/sau. Đối chứng không lỗi ghi rõ không tiêm; L9 ghi riêng điểm gốc đo được/điểm helper chưa có. Phát lại JSON không được gọi là mutant sản phẩm đã chết.
3. Q3 đo công việc bằng call counters độc lập, bao gồm transport đánh giá; chạy wrapper gọi lại thật rồi bỏ kết quả để chứng minh JSON không đủ.
4. Hợp đồng tách k khỏi a; khai ngoại lệ §4 hẹp, giữ nguyên phép con đỏ; mỗi default writer đọc từ kết quả chạy của chính điểm tiêm. So đếm bằng tập tên/cặp, không cộng nhóm như hàm.

Rủi ro của cách này: helper H chưa có nên replay có thể lệch hiện thực; executor phải ánh xạ lại điểm tiêm và đo H gốc→mutant. `kiem_spec.py` chỉ đối chiếu tập tên/số hạng/băm, không thay reviewer đọc nghĩa. Tác giả khai đã sửa đặc tả, không tự gán nhãn “ĐÃ VÁ THẬT”.

## Đối chiếu SP1/SP2/SP3/SP4 → r5 (§8.3)

Cột **khai** là LỜI KHAI tác giả; nhãn `ĐÃ VÁ THẬT` · `VÁ HỜ` · `CHƯA VÁ` · `VÁ SINH LỖI MỚI` do **reviewer Claude lượt 5** quyết. Cột nhãn lượt 4 chỉ chép verdict đã có. **TÁCH** = chuyển `NO-1561-ANH-CHUP-TIEN-DO`, không tính là vá. Bằng chứng r5: `do_r5.py`/`r5.json`, `do_nguon.py`/`nguon.json`, `kiem_spec.py`/`kiem_spec.json` (băm dưới).

| finding | lớp | nhãn lượt 4 | r5 / bằng chứng | khai |
|---|---|---|---|---|
| SP1-F01 | `evaluation-report-evidence-dropped` | VÁ HỜ | giữ lõi; O3c, O5-at0/at2 bổ sung biên; phần X/T6/T7 tách giữ nguyên | sửa nghĩa vụ lõi, chưa xác nhận mã |
| SP1-F02 | `mutant-oracles-non-discriminating` | VÁ HỜ | xem SP4-F01 | sửa trong lõi |
| SP1-F03 | `report-contract-inconsistent` | VÁ HỜ | xem SP4-F02 | sửa |
| SP1-F04 | `precedent-over-rule` | ĐÃ VÁ THẬT | giữ RV5 mục tiêu 5; đo lại ca cũ và chứng nhân chính xác | giữ |
| SP1-F05 | `ad-hoc-owner-checkpoint` | ĐÃ VÁ THẬT | giữ; quyền lượt 5 từ quyết định chủ kho, không tự tăng | giữ |
| SP1-F06 | `measured-claims-not-reproducible` | VÁ SINH LỖI MỚI | xem SP4-F03 | sửa |
| SP2-F01 | `mutant-oracles-non-discriminating` | VÁ HỜ | Q3/reset muộn/O8a; phần X tách giữ nguyên | sửa phần lõi; phần X TÁCH |
| SP2-F02 | `evaluation-report-evidence-dropped` | TÁCH ĐÚNG | X6 giữ nguyên successor | TÁCH, không tính vá |
| SP2-F03 | `report-contract-inconsistent` | VÁ HỜ | giữ T4 dat/sáu KDG; SP4-F02 sửa biên attempt/§4/writer | sửa lõi |
| SP2-F04 | `measured-claims-not-reproducible` (P3) | VÁ SINH LỖI MỚI | xem SP4-F03 | sửa |
| SP2-F05 | `ad-hoc-owner-checkpoint` | ĐÃ VÁ THẬT | giữ mã E và nguồn trần | giữ |
| SP3-F01 | `mutant-oracles-non-discriminating` | VÁ HỜ | thêm điểm 766 và bộ đếm Q3; giữ O11c/O5-do; O5-T7/O7 theo tầng/O10e vẫn tách | sửa phần lõi; phần ngoài TÁCH |
| SP3-F02 | `evaluation-report-evidence-dropped` | TÁCH ĐÚNG | sự kiện X4 và va khóa X6 giữ nguyên successor | TÁCH, không tính vá |
| SP3-F03 | `report-contract-inconsistent` | VÁ HỜ | biên attempt và ngoại lệ §4 thuộc lõi được sửa; T6/T7 và metadata vẫn tách | sửa lõi; phần ngoài TÁCH |
| SP3-F04 | `measured-claims-not-reproducible` (P3) | VÁ SINH LỖI MỚI | đính chính r4: 21 hàm mới + 6 hàm cũ, O14 trùng C2; r5 thêm 5 hàm mới | sửa |
| **SP4-F01** | `mutant-oracles-non-discriminating` (P2) | mở | Quy ước Q3/O1a: 12 bộ đếm, 11 mutant gọi lại thật; O2c/O2d: snapshot766 có nghĩa vụ/SHA; O3c: snapshot732 có gộp chưa gắn; rút lời khai “không có điểm tiêm” | đã bổ sung phép đo và oracle; H chưa có |
| **SP4-F02** | `report-contract-inconsistent` (P2) | mở | `DANG(x,k,a,ma)`, O5-at0/at2; bảng thay thế §4/O5-do; O8a=rc3, 1 PATCH/1 POST, 4 khóa ghi; mặc định writer đo từng hàng | đã sửa hợp đồng; helper L9 chưa đo |
| **SP4-F03** | `measured-claims-not-reproducible` (P3) | mở | kiểm kê hàm/tên/cặp, O14 thuộc 6 hàm C2; O2b predicate caller764 bắn thật; mọi cặp có snapshot/lần đo, phân loại replay/base/chưa đo | đã sửa lời khai và script đo |

## Thay đổi r3 → r4

| chỗ | đổi |
|---|---|
| phạm vi | thu hẹp về lõi OOS-01; X0–X6, T6/T7, Q7, Q8 tách sang `NO-1561-ANH-CHUP-TIEN-DO` |
| bảng thay thế | bỏ hàng chốt ngoài và §9 X6; §6 thêm ngoại lệ (c) cho lượt đang đánh giá |
| mục tiêu | 8 → 6; thêm mục tiêu 4: đường thường giống từng byte |
| oracle | còn 21 hàm ca mới; thêm F4a-do, O5-do, O11c; bỏ O6, O7-t2/t3, O9, O10, O5-T6/T7 |
| L9 | một khối (Q4) thay cho ba tầng |

## Thay đổi r4 → r5

| finding | đổi |
|---|---|
| SP4-F01 | 11 mutant gọi lại thật và 12 bộ đếm Q3; thêm O2c/O2d reset muộn, O3c sau gộp; đính chính điểm tiêm nghĩa vụ tồn tại |
| SP4-F02 | attempt lấy giá trị đã ghi, thêm O5-at0/at2; ngoại lệ §4 lượt bị ngắt và mutant phán completed; O8a/mặc định writer đo lại |
| SP4-F03 | O12a=6 hàm cũ, O14 trùng; O2b bắn thật; mỗi cặp có snapshot, field diff, phân biệt replay với sản phẩm; băm script/output |
| hồ sơ | tác giả Codex, review 5/5 Claude chỉ đọc; ngân sách/lịch sử/§8.3 cập nhật theo quyết định E1, không đổi phạm vi tách |

## chua_do_duoc

- **H chưa có:** chưa đo hiện thực wp1561, mutant H, helper L9 và lần tiêm `LoiTiem2` thật ở O7/O8a, bắt hẹp khi gỡ catch, gốc xanh→mutant đỏ trên H. Replay không cấp tín dụng cho các việc này. Writer O8a đã đo riêng trên base, không còn là mặc định suy từ N_a.
- Hành vi lưới trên GitHub thật, `schedule` thật: chưa đo; dữ liệu chạy là fixture thường với transport giả. Không dựng đầu vào thù địch.
- Numstat thi công, Ruff delta H, registry gate H, M3/M9/K5/K6/K7, CI, Windows, lease, commit và merge: chưa đo/chưa thực hiện trong lượt soạn này. Không giữ ước lượng kích thước r4 như số đo r5.
- Bộ nền đầy đủ/socket: r5 đo C2 và RV5 có mục tiêu, chưa chạy lại cả suite. Lịch sử review 4 ghi 480/481 ca, 289/293 mutant do `PermissionError` ở 1 ca socket + 4 mutant phụ thuộc; đó là số lịch sử, không là kết quả mới hay miễn trừ. Không cấp tín dụng cho socket/Windows.
- Độ tươi GitHub refs, toàn bộ chi tiêu lịch sử của các trục dịch vụ, Mission cài r5/đăng ký successor: chưa kiểm trực tiếp; các số 0 bàn giao và quyết định nguồn không được diễn giải thành audit dịch vụ. Mốc giờ quyết định 05:36Z là khoảng giờ do chủ kho cung cấp; timestamp phép đo r5 nằm trong JSON.
- Nhận dạng phiên: tác giả Codex, họ OpenAI; dùng shell/tools trên Linux. Model/effort yêu cầu “gpt-6-astra, suy luận cao nhất” không thay receipt runtime: `model_phuc_vu=chua_do_duoc`, `effort_phuc_vu=chua_do_duoc` nếu chưa có chứng cứ máy của launcher. Không tự khai đã chứng thực cấu hình phục vụ.
- Giới hạn `kiem_spec.py`: kiểm tập tên, số hạng, băm, phạm vi diff và số ô Markdown; không chứng minh đầy đủ ngữ nghĩa của lớp. Reviewer được quét ngoài danh mục đo trong phạm vi lõi.

## Bằng chứng r5

Các đường dẫn trong bảng tính từ `ops/specs/wp1561-r1/do-nen-r5/`. **11 tệp = 4 script Python + 3 JSON + 4 output `.out`**. Băm dưới định danh byte đã bàn giao; khi tái chạy, timestamp và băm output có thể đổi, phải đối chiếu trạng thái/giá trị và ghi bộ băm mới. Không ghi đè bằng chứng này trong phiên reviewer chỉ đọc; sao cả thư mục đo ra scratch ngoài kho rồi chạy với đối số trỏ clone `src`.

Lệnh từ thư mục cha của `src` (mọi script kết thúc rc 0 trong lần đo này):

```bash
python3 -B src/ops/specs/wp1561-r1/do-nen-r5/do_nguon.py src
python3 -B src/ops/specs/wp1561-r1/do-nen-r5/do_r5.py src
python3 -B src/ops/specs/wp1561-r1/do-nen-r5/kiem_spec.py src
PYTHONDONTWRITEBYTECODE=1 python3 src/.claude/dev/packet_loop.py doctrine-scan --root src > src/ops/specs/wp1561-r1/do-nen-r5/doctrine-scan.out 2>&1
```

`prepare_base.py` là helper của `do_r5.py`, không có CLI độc lập: receipt ở `r5.json.prepare` ghi base/tree, băm hai tệp, `outside_src=true`, `base_tracked_diff=""`, `temporary_copy_removed=true`. `do_nguon.py` đọc Git cục bộ; `do_r5.py` đo hành vi trên bản sao ngoài `src`; `kiem_spec.py` đối chiếu bảng với output đã đo.

Thời điểm UTC: hành vi `2026-12-03T05:52:38.806537+00:00`; định danh `2026-12-03T05:51:03.137034+00:00`; đối chiếu bảng `2026-12-03T05:56:01.528003+00:00`. `kiem_spec.json` neo phần SPEC **trước mục Bằng chứng r5** bằng sha256 `3d640a883dc487c6d20b685105c1e0a7f5a4fc3078a647f4a6fb00a86336b9bd` để tránh vòng tự băm; băm toàn SPEC do bàn giao `out/TAC_GIA.md`/`out/SHA256SUMS` ghi.

| nhóm lời khai | con trỏ output đã lưu | giới hạn |
|---|---|---|
| fixture, S1 nền, writer từng điểm, trạng thái tiêm | `r5.json:fixtures`, `points`, `source_anchors`, `source_lines`; tóm tắt `do_r5.out` | 26 đơn vị ca mới; helper L9 chưa có |
| từng cặp oracle | `r5.json:pairs[]`, khóa `(row,mutant)`, `base_point.snapshot`, `before`, `after`, `contract_witness` | 69 cặp = 58 cặp phát lại JSON + 11 cặp wrapper gọi lại thật; chưa phải mutant H |
| C2, RV5, S1 thường, registry | `r5.json:controls` | C2 9 tên/11 cặp; RV5 ca cũ sống, chứng nhân chính xác đỏ; không chạy toàn bộ suite |
| OID/băm nguồn/ADR, predicate r4, MOI | `nguon.json`; tóm tắt `do_nguon.out` | Git cục bộ; MOI dùng 4 mẫu số tổng tổng hợp |
| số hạng và tập cặp r4→r5, phạm vi diff | `kiem_spec.json`, `kiem_spec.out` | 4 đối chứng parser; không tự approve hay chứng minh toàn bộ ngữ nghĩa |
| bất biến doctrine | `doctrine-scan.out` | rc 0; quét 12 tệp, 0 chỗ chép doctrine; không thay nghiệm thu sản phẩm |

Công cụ doctrine có sẵn: `.claude/dev/packet_loop.py`, sha256 `4493266da2b99177b67bfe9473e731fb472c8abf77292b98da9102753e2005b1`.

| tệp | sha256 |
|---|---|
| `do_nguon.out` | `24b191089fc32e5d403e1d84118585f10b7d73aa866c2bbd51fe67009300defa` |
| `do_nguon.py` | `ec0067b60cf6bbfdfc28dd59c7d45601a8a4fa2e29826bfba7821a07b22a6cb7` |
| `do_r5.out` | `1f4d74c28a85488da5b06d771849b30487b1ac7b4d9e755bf904f1edbf2583a6` |
| `do_r5.py` | `03c0d19b1a22069fed75c539a82e39b88d96cd37b4d2b0ea77ae5d47e29a9893` |
| `doctrine-scan.out` | `9532ec83e66bd2ef535fad0c258c8743b1057a9eb3bd8e062754297948d78499` |
| `kiem_spec.json` | `4ac16dc1f7c4872482d33fe851a39f964231bddc91ca0b31efd781a38c659055` |
| `kiem_spec.out` | `4ac16dc1f7c4872482d33fe851a39f964231bddc91ca0b31efd781a38c659055` |
| `kiem_spec.py` | `6b8f1c3546e2ae1c4f57f1fef10ca0894c3f178595d89b5220e62a102e2b7b4d` |
| `nguon.json` | `9c3cc9e2ef022ff39866f59f885c8ea52aaad47028a974a0baa9dd7bd909c17d` |
| `prepare_base.py` | `5a0b0cf9a3d8c797fbb1e961c80d11b927c9a881860775c0a8993aac18353f7c` |
| `r5.json` | `ddb394437683955cacdf7e481d790af8fedb3889dc8dda3382957c7a3d067f76` |

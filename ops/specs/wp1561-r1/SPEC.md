# wp1561 r2 — OOS-01 và cả lớp `evaluation-report-evidence-dropped`: bằng chứng đã đo không bị mất khi một lỗi lập trình thoát ra (BANG-CHUNG-KHONG-MAT)
packet_id: wp1561
revision: 2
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

r2 sửa r1 (`5fb7383`, sha256 `d1cb785a…`) theo review đặc tả Codex lượt 1/2 (`changes_requested`, 5 P2 + 1 P3), verdict tại `ops/specs/wp1561-r1/reviews/luot-1/VERDICT.md` trên nhánh này. Chưa đóng băng, chưa lease, chưa mã.

Đóng băng cần chủ kho duyệt băm: Mission r128 ghi *"#1561 vẫn cần một đặc tả được chủ kho duyệt băm, rồi mới có lease"*. Việc hỏi do phiên điều phối Mission làm, mã **E2** (việc protocol giao chủ kho duyệt).

Ba dòng khai ADR được đo lúc `2026-12-03T03:09:48Z`, kho không shallow, cho từng cặp (OID, tệp ADR) ở đầu tệp:
- `git cat-file -e <OID>:<tệp>` cho rc 0;
- `git cat-file -e <OID>^:<tệp>` cho rc 128;
- `git rev-list --first-parent origin/master` (đầu `f40e2f4`) chứa OID đúng 1 lần.

Trước mỗi bước công bố (duyệt băm, cấp lease) phải đo lại.

## nguon_cap_viec

- Packet Issue #1561. Finding **OOS-01** (P2 có điều kiện), nằm ở mục "Ngoài phạm vi, có sẵn" của review mã Codex lượt 5 cho wp1494: `refs/heads/ops/wp1494-r1:ops/specs/wp1494-r1/src-reviews/luot-5/VERDICT.md`.
- Quyết định chủ kho sau hậu kiểm ADR-0060 của B2, theo M1 P2 phải VÁ:
  - đính chính M8 7196507884, mục `xu_ly_chu_kho`;
  - comment miễn RV5-F01 đầy đủ của chủ kho, 7198022915. Phần *"Hướng xử lý: gộp vào packet vá OOS-01 (cùng tệp test) — siết phép so thành giá trị chính xác, kèm đột biến đổi khong_danh_gia → khong_dat"* là việc BẮT BUỘC của packet này (mục tiêu 6). Comment ba dòng 7198265698 chỉ là dòng máy đọc cho K5; nó không rút hướng xử lý ấy.
- Hàng đợi: Mission r128 xếp #1561 sau N2. Phiên điều phối báo chủ kho đã chọn chạy SONG SONG với N2 vì write set rời nhau (xem `write_set`).

## Đặc tả gốc mà packet này sửa hành vi — bảng thay thế chuẩn tắc

Đặc tả gốc là `ops/specs/wp1494-r1/SPEC.md` r5 (sha256 `345520e1…`, `refs/heads/ops/wp1494-r1@a819291`). Chỉ các điều dưới đây đổi; mọi điều khác giữ nguyên.

| điều wp1494 r5 | cũ | mới (wp1561) | biên áp dụng |
|---|---|---|---|
| §3 "Lưới an toàn của pha đánh giá" | ngoại lệ thoát ra ⇒ S1 `danh_gia_nem:<module>.<qualname>`, `dong_den` không tiến, pha ghi vẫn chạy | GIỮ NGUYÊN kết luận đó. Thêm: báo cáo mang mọi bằng chứng đã đo, theo mục tiêu 1–3 | chỉ đường lưới |
| §5 gộp khung | ưu tiên `dat > do > khong_do_duoc > dang_chay > vang` | trên đường lưới, khung nào đã được `_gop` gộp xong trước khi nổ thì giữ gộp đã tính; khung chưa gộp xong thì ghi gộp `khong_do_duoc`. Lưới không gọi lại `_gop` vì chính nó có thể là chỗ nổ (L2). Trạng thái tổng vẫn S1 bất kể gộp | chỉ đường lưới; đường thường dùng §5 cũ |
| §6 báo cáo | mỗi khung xét có phán quyết gộp và danh sách lượt | GIỮ. Ngoại lệ có khai báo: (a) trước khi tập E được chấp nhận (L5, L6) ⇒ `khung: {}`, vì chưa có lượt nào để báo; (b) khi chính bước dựng bằng chứng nổ (L9) ⇒ giữ phần đã dựng được, phần không dựng được thì bỏ và khai bằng `luoi_an_toan` (mục tiêu 4). Thêm trường báo cáo `luoi_an_toan` và `luoi_sau_danh_gia` (mục tiêu 5). §6 liệt kê trường nhưng không đóng tập khoá, nên được thêm trường | báo cáo; nhịp tim (§7, tập khoá ĐÓNG) KHÔNG đổi |
| §9 mã thoát | 0/1/2/3 | GIỮ. Lỗi lập trình thoát ra SAU pha đánh giá (mục tiêu 5) ⇒ mã 3 | — |

## Lớp nguyên nhân và đường của lớp

Slug lớp: `evaluation-report-evidence-dropped`. Đây là lần xuất hiện thứ 2 trong chuỗi B2 (lần 1 là RV4-F01, đã vá ở `6ffb936`).

Đo trên `f40e2f4`, `ops/canh_tuoi_audit.py` sha256 `14b5bea0…`, kèm probe của reviewer lượt 1 (`reviews/luot-1`: `probe_paths.py`, `paths.json`). Executor phải ĐO LẠI và LIỆT KÊ THÊM; bảng này không phải trần.

| id | đường (dòng trên `f40e2f4`) | hiện tại | thuộc lớp? |
|---|---|---|---|
| L1 | `_phan_luot` của lượt thứ k ≥ 2 nổ trong vòng E (721–724) | lưới (960–963) dựng `khung: {}`, mất k−1 lượt | CÓ |
| L2 | `_gop` hay dựng `kq["khung"]` nổ (728–732) | mất mọi lượt | CÓ |
| L3 | `_da_dong`, vòng `dong_den`, S2–S9 hay chọn SHA nổ (735–767) | mất khung đã dựng | CÓ |
| L4 | một phép con T1–T7 nổ giữa lượt k (631–671; `pc` cục bộ, `phep` chỉ gắn ở cuối hàm) | mất phép con đã xong của lượt k và các lượt trước | CÓ, kể cả k = 1 khi T1 đã xong |
| X0 | dựng bù lượt chưa đánh giá sau cạn tổng (`_luot_trong`, 725–727) nổ | mất các lượt đã xong | CÓ |
| L9 | chính phần dựng bằng chứng của lưới nổ (mã mới) | — | CÓ, phải fail-closed |
| X1 | hoàn tất pha đánh giá ngoài lưới: đồng hồ `d99` (966), `d14` (968–969), đặt hạn pha ghi (970–971) | ngoại lệ lan khỏi `chay`, 0 PATCH, mất báo cáo | CÓ |
| X2 | D8/D9 (973–979): lỗi lập trình thoát khỏi wrapper | như X1 | CÓ |
| X3 | `cau_master`, dựng C, nhịp tim, sự kiện (980 trở đi, trước W2) | như X1 | CÓ |
| X4 | pha ghi W1–W8 (ví dụ `_ghi_than` trước W2, W7): lỗi lập trình thoát khỏi helper | báo cáo mất. Nếu nổ sau một lần gửi, KHÔNG được suy là chưa gửi | CÓ (giữ bằng chứng; KHÔNG đổi giao thức ghi, KHÔNG gửi lại) |
| X5 | dựng `bc` (1032–1036) | báo cáo mất | CÓ |
| X6 | `main`: `json.dumps(bc)` (1054) | lỗi tuần tự hoá ⇒ 0 dòng stdout | CÓ, phần tuần tự hoá. Lỗi I/O của thiết bị stdout nằm ngoài khả năng của tiến trình: `chua_do_duoc` |
| C1 | trước khi chấp nhận tập E: T4, D1, `HINH_D1`, tính R, và bốn `return s1` ở 704/707/711/717 | `khung: {}`, chưa có lượt nào | KHÔNG, đối chứng |
| C2 | cạn tổng đường thường (`c.can_tn`, 660–670, 723, 734) | giữ đúng (RV4-F01) | KHÔNG, đối chứng hồi quy |
| C3 | `d14` bình thường (968–969) | giữ `kq["khung"]` | KHÔNG, đối chứng |
| C4 | `main` ghi `$GITHUB_STEP_SUMMARY` lỗi sau khi JSON đã in | JSON đầy đủ đã ra stdout | KHÔNG mất bằng chứng; ngoài phạm vi |

## write_set

1. `ops/canh_tuoi_audit.py`
2. `ops/canh_tuoi_audit_test.py`

ĐÚNG hai đường dẫn này. Không đụng `.claude/dev/ci_dang_ky_test.py`: regex `MOI` của `ops/canh_tuoi_audit_test.py` giữ nguyên. Reviewer lượt 1 đã thử regex ấy hai chiều, dương và âm. Vì vậy write set không giao N2. Đo lúc 03:09Z: `ops/wp1521-r1` là nhánh đặc tả của N2.

## ngoai_pham_vi

- Đổi luật kết luận S1/S2–S9 hay mã của lưới.
- Đổi định dạng nhịp tim hay giao thức ghi W0–W8, kể cả thử lại PATCH/POST. Lý do: §7 đóng băng. X4 chỉ được GIỮ BẰNG CHỨNG, không được sửa đường gửi.
- Đường cạn tổng thường (C2), trừ ca đối chứng hồi quy.
- Ghi `$GITHUB_STEP_SUMMARY` (C4).
- Pha mở `urllib open()`: rủi ro tồn dư đã miễn (7162892740).

## so_quyet_dinh_uy_quyen

Tác giả tự quyết các điểm sau theo L7 của `soan-spec`. Không điểm nào chạm E1–E5.

| # | quyết định | phép đo hay căn cứ |
|---|---|---|
| Q1 | Một hợp đồng duy nhất cho lượt đang đánh giá: giữ ĐÚNG mọi phép con đã có kết quả. Không có lựa chọn "khuôn rỗng" (r1 mục tiêu 2 bị bỏ) | probe `L4_T2_second`: T1 đã chạy mà báo cáo không còn lượt |
| Q2 | Gộp khung trên đường lưới theo bảng thay thế §5 ở trên | `aggregation_conflict` của reviewer: luật cũ cho `dat`, r1 cho `khong_do_duoc`. Chọn: gộp đã tính thì giữ, chưa tính thì `khong_do_duoc` |
| Q3 | Lưới KHÔNG gọi lại evaluator, `_gop`, luật S, chọn SHA, transport, hay `_luot_trong`. F/P và mã lưới được tính TRƯỚC khi vào lưới | reviewer: fallback gọi lại `khung_cron`/`viet`/`_luot_trong` đang hỏng thì không chứng minh được gì |
| Q4 | Lỗi sau pha đánh giá (X1–X5) được bắt bằng MỘT chốt ngoài, tách khỏi lưới pha đánh giá. §3 vẫn giữ pha ghi nằm ngoài lưới đánh giá. Chốt ngoài cho mã 3 và giữ bằng chứng; không gửi lại, không suy trạng thái gửi | probe X1–X4: 0 PATCH, báo cáo mất |
| Q5 | `main` tuần tự hoá trong một khối bắt riêng. Nếu thất bại thì in một dòng JSON tối thiểu, có `ma_chi_tiet` = `xuat_nem:<module>.<qualname>`, và mã thoát không bao giờ là 0 | probe `main_json_serialize`: 0 dòng stdout |

## muc_tieu

Mỗi mục tiêu chiếu vào một đường dẫn của write set.

1. (`ops/canh_tuoi_audit.py`) **Tiến độ đánh giá dùng chung (đóng L1, L2, L3, X0).** Pha đánh giá ghi tiến độ vào một chỗ lưới đọc được:
   - tập E theo đúng thứ tự `id`, với `id`, `head_sha` và khung của từng lượt, lấy từ D1 ĐÃ CHẤP NHẬN;
   - bản ghi đầy đủ của mỗi lượt đã xong;
   - lượt đang đánh giá và các phép con đã có kết quả của nó (mục tiêu 2);
   - các khung đã gộp xong.

   Khi bắt ngoại lệ, lưới dựng báo cáo CHỈ từ tiến độ ấy (Q3):
   - lượt đã xong: CHÍNH bản ghi đã đo, không sửa trường nào;
   - lượt đang đánh giá: `phan_quyet` = `khong_do_duoc`, `ma` = mã lưới;
   - lượt chưa đánh giá: bản ghi tối thiểu dựng từ dữ liệu D1 đã lưu (không gọi `_luot_trong`), gồm `id`, `head_sha`, `khung`, `phan_quyet` = `khong_do_duoc`, `ma` = mã lưới, và mỗi phép con T1–T7 đúng `khong_danh_gia` (T4 theo giá trị đã tính một lần trước lịch);
   - khung: theo bảng thay thế §5;
   - khung đóng tay: `dong_tay` và lý do, như §6.
2. (`ops/canh_tuoi_audit.py`) **L4:** phép con của lượt đang đánh giá được ghi vào tiến độ NGAY khi có kết quả. Lượt đang đánh giá trong báo cáo lưới mang đúng các phép con ấy; phép con chưa chạy là `khong_danh_gia`. Các trường khác của lượt (`run_attempt`, `canh_bao`, `moc_tuoi`, `dinh_danh_definition`) đã có giá trị trước khi nổ thì giữ.
3. (`ops/canh_tuoi_audit.py`) **Fail-closed trên đường lưới:**
   - S = (`khong_do_duoc`, `danh_gia_nem:<module>.<qualname>` của ngoại lệ GỐC);
   - `sha_audit` = `null`, `dong_den` = `dong_den₀`, `nghia_vu` = `[]`;
   - mã thoát theo §9 (1 khi pha ghi lành, 3 khi có lỗi ghi);
   - pha ghi vẫn chạy.

   Trạng thái S1 tối thiểu được dựng TRƯỚC phần dựng bằng chứng, nên lỗi ở phần sau không làm mất S1. Lượt `dat` được giữ không bao giờ chọn SHA, làm `fresh` hay tiến `dong_den`. Nếu `d14` thắng thì đổi mã tổng như hiện tại nhưng không xoá khung đã giữ. `luoi_an_toan` vẫn phản ánh rằng đã qua lưới.
4. (`ops/canh_tuoi_audit.py`) **L9:** bằng chứng được dựng theo từng tầng, mỗi tầng trong khối bắt riêng:
   - tầng 1: các lượt đã xong (chỉ sao tham chiếu);
   - tầng 2: lượt đang đánh giá và các lượt chưa đánh giá;
   - tầng 3: gộp khung.

   Tầng nào nổ thì bỏ riêng phần của tầng ấy, giữ các tầng trước. Trường báo cáo `luoi_an_toan` có một trong ba giá trị:
   - `giu_luot` (dựng trọn);
   - `giu_mot_phan:<tầng>:<module>.<qualname>` (một tầng nổ, có ghi tầng và loại ngoại lệ thứ hai);
   - `dung_lai_nem:<module>.<qualname>`, khi ngay tầng 1 nổ; khi đó `khung` = {}.

   Mã của lỗi gốc và mã của lỗi dựng lại phân biệt nhau. S1, mã thoát và pha ghi vẫn như mục tiêu 3. Trên đường không qua lưới thì KHÔNG có khoá `luoi_an_toan`. Trên đường lưới trước khi chấp nhận E (C1), `luoi_an_toan` = `giu_luot` và `khung` = {}.
5. (`ops/canh_tuoi_audit.py`) **X1–X5 (Q4):** từ sau lưới tới khi trả `bc`, một chốt ngoài bắt `Exception` thoát ra. Chốt ngoài trả mã 3 và một báo cáo, trong đó:
   - `kq` của pha đánh giá giữ nguyên;
   - trường `luoi_sau_danh_gia` = `<chặng>:<module>.<qualname>`, với chặng ∈ {`hoan_tat`, `thong_tin`, `chuan_bi_ghi`, `ghi`, `bao_cao`};
   - `ghi` = các bước đã ghi nhận tới lúc nổ, và bước đang dở mang `khong_biet`.

   Nếu nổ TRƯỚC khi `d99/d14` hoàn tất (chặng `hoan_tat`) thì ép S1: `khong_do_duoc`, mã `hoan_tat_nem:<module>.<qualname>`, `sha_audit` null, `dong_den` = `dong_den₀`. Từ chặng `thong_tin` trở đi, S giữ như đã quyết. Chốt ngoài KHÔNG gửi lại và KHÔNG gọi thêm lời gọi mạng nào. Trên đường thường thì không có khoá `luoi_sau_danh_gia`.
6. (`ops/canh_tuoi_audit.py`) **X6 (Q5):** `main` tuần tự hoá `bc` trong khối bắt riêng. Nếu lỗi thì in đúng một dòng JSON tối thiểu, gồm:
   - `schema` = `b2_bao_cao.v1`;
   - `trang_thai` = `khong_do_duoc`;
   - `ma_ly_do` = `xuat_nem`;
   - `ma_chi_tiet` = `xuat_nem:<module>.<qualname>`;
   - `ma_thoat_goc`.

   Khi đó mã thoát = max(mã gốc, 1). Các đường khác giữ nguyên.
7. (`ops/canh_tuoi_audit_test.py`) **RV5-F01, bắt buộc theo 7198022915:** phép so tại `ops/canh_tuoi_audit_test.py:927` (`get(v[0], "-")`) và mọi phép so cùng dạng trên các phép con được siết thành phép so GIÁ TRỊ CHÍNH XÁC. Thêm đột biến đổi `khong_danh_gia` → `khong_dat` ở lượt dựng bù; đột biến ấy phải chết đúng ca đích. Slug `mutant-oracles-non-discriminating` giữ riêng.
8. (`ops/canh_tuoi_audit_test.py`) Ca và đột biến của `nghiem_thu` theo khung `TinHieuChotCa` hiện có. Mỗi ca tiêm có `try/except LoiTiem` hẹp để chuyển lỗi tiêm thành tín hiệu ĐÚNG TÊN ca; không tính rc 4 là "chết đúng". Bốn dòng cuối vẫn khớp `MOI`.

## nghiem_thu

Phép đo chạy trên clone sạch, `.git` là thư mục, `core.abbrev 7`, transport giả.

**Bản ghi chuẩn** = báo cáo của CÙNG fixture chạy KHÔNG tiêm. Mọi phép "giữ nguyên" so BẰNG TOÀN BỘ dict của từng lượt (mọi khoá) và đúng thứ tự tập E. Không so bằng sự có mặt, không so qua ánh xạ ký hiệu.

**Fixture chung F4:**
- ≥ 4 lượt trong E, trải ≥ 2 khung, cộng một khung `KHUNG_DONG_TAY` (tiêm hằng qua tham số `khung_dong_tay`) và một khung rỗng;
- ít nhất một lượt mang C10 và `dinh_danh_definition`;
- hai lượt đầu thuộc F và `dat`, để không tiêm thì ra `fresh` với SHA đã biết.

| # | tiêu chí | phép đo làm nó ĐỎ |
|---|---|---|
| 1 | **L1** `n2_nem_sau_hai_luot` (bắt buộc theo Issue): F4, tiêm `LoiTiem` ở lần gọi `_phan_luot` THỨ BA. Kỳ vọng: lượt 1–2 BẰNG bản ghi chuẩn; lượt 3 `khong_do_duoc`, mã lưới với lớp `LoiTiem`; lượt 4 trở đi là bản ghi tối thiểu chưa đánh giá, mỗi phép con đúng `khong_danh_gia`; tập id và thứ tự = E; S1; `sha_audit` null; `dong_den` = trước; `nghia_vu` = []; ≥ 1 PATCH; mã 1; `luoi_an_toan` = `giu_luot` | đột biến `l1_khung_rong` (dựng lại `{}` như `f40e2f4`), `l1_bo_luot_cuoi`, `l1_doi_attempt`, `l1_bo_c10`, `l1_chua_chay_khong_dat` ⇒ mỗi cái ĐỎ ở ca đích. Chạy ca này trên `f40e2f4` phải ĐỎ, rc 3, đúng tên |
| 2 | **Fail-closed** `n2_nem_khong_xanh`: F4 không tiêm ra `fresh` với SHA S (đối chứng). Tiêm ở lần gọi `_phan_luot` thứ ba, và một ca tiêm MUỘN sau khi đã chọn SHA và tính `dong_den`. Cả hai: S1, `sha_audit` null, `dong_den` = trước | `l1_chon_sha`, `l1_tien_dong_den`, `l3_giu_sha_muon` ⇒ ĐỎ |
| 3 | **L2** `n2_nem_trong_gop`: hai ca, nổ ở lần gọi `_gop` đầu và nổ ở lần thứ hai (sau khi một khung đã gộp). Mọi lượt BẰNG bản ghi chuẩn; khung đã gộp giữ gộp đã tính; khung chưa gộp có gộp `khong_do_duoc`; nhật ký đếm số lần gọi `_gop` = đúng số trước khi nổ (lưới không gọi lại) | `l2_khung_rong`; `l2_goi_lai_gop` (bắt bằng bộ đếm lời gọi, không đòi ngoại lệ lan); `l2_gop_moi_khung_kdd` ⇒ ĐỎ |
| 4 | **L3** `n2_nem_sau_khung`: tiêm ở `_da_dong`, rồi ở bước chọn SHA. `kq["khung"]` BẰNG báo cáo chuẩn (gộp theo §5 vì đã tính xong) | `l3_khung_rong`, `l3_xoa_phep` (giữ id nhưng xoá `phep`) ⇒ ĐỎ |
| 5 | **L4** `n2_nem_giua_luot_<Tn>`: một ca cho MỖI ranh giới phép con của lượt thứ hai (sau T1, T2, T3, T5, T6), cộng một ca k = 1 sau T1. Phép con đã chạy BẰNG giá trị của bản ghi chuẩn, phép con chưa chạy đúng `khong_danh_gia` | `l4_bo_luot_dang_chay`, `l4_xoa_phep_da_do`, `l4_phep_sau_thanh_dat` ⇒ ĐỎ ở ca ranh giới tương ứng |
| 6 | **X0** `n2_nem_dung_bu`: cạn tổng sau lượt 2, rồi `_luot_trong` nổ ở lần dựng bù đầu. Lượt 1–2 BẰNG bản ghi chuẩn của ca cạn tổng không tiêm (C2) | `x0_khung_rong`, `x0_luoi_goi_luot_trong` (bắt bằng bộ đếm) ⇒ ĐỎ |
| 7 | **L9** `n2_nem_dung_lai_t<1,2,3>`: tiêm đồng thời ở pha đánh giá và ở từng tầng dựng lại. Kỳ vọng: tầng trước giữ nguyên; `luoi_an_toan` BẰNG CHÍNH XÁC chuỗi kỳ vọng (cả tầng lẫn `<module>.<qualname>` của ngoại lệ thứ hai, KHÔNG khớp tiền tố); `ma_chi_tiet` mang lớp ngoại lệ GỐC; S1; ≥ 1 PATCH; mã 1; không ngoại lệ lan | `l9_go_khoi_bat` ⇒ lan ra, ca ĐỎ đúng tên qua `except LoiTiem` hẹp; `l9_sai_hau_to`, `l9_tron_ma_goc` ⇒ ĐỎ |
| 8 | **L9 với ghi lỗi và với `d14`**: (a) L9 cộng POST trả 403 ⇒ mã 3, `luoi_an_toan` giữ; (b) lưới cộng cạn ngân sách ⇒ mã tổng `het_ngan_sach_danh_gia`, khung đã giữ không bị xoá, `luoi_an_toan` = `giu_luot` | `l9_nuot_loi_ghi` (mã 1), `l9_d14_xoa_khung` ⇒ ĐỎ |
| 9 | **X1–X5** `n2_nem_sau_dg_<chặng>`: một ca cho mỗi chặng (`hoan_tat`, `thong_tin`, `chuan_bi_ghi`, `ghi`, `bao_cao`). Kỳ vọng: mã 3, `luoi_sau_danh_gia` BẰNG chuỗi kỳ vọng, `kq` khung BẰNG bản ghi chuẩn, nhật ký transport KHÔNG có lời gọi nào sau điểm nổ, và `hoan_tat` ép S1 | `x_go_chot_ngoai` ⇒ lan ra, ĐỎ; `x_gui_lai` (bắt bằng nhật ký); `x_hoan_tat_giu_fresh` ⇒ ĐỎ |
| 10 | **X6** `n2_xuat_nem`: `bc` chứa một giá trị không tuần tự hoá được (tiêm). stdout đúng một dòng JSON tối thiểu, khoá như mục tiêu 6; mã ≥ 1 | `x6_go_khoi_bat` (0 dòng), `x6_ma_0` ⇒ ĐỎ |
| 11 | **Đối chứng C1** `n2_nem_truoc_e_t4` và `n2_nem_truoc_e_d1` (hai ca riêng): `khung` = {}, không bịa lượt, `luoi_an_toan` = `giu_luot`, `ma_chi_tiet` đúng lớp gốc | `c1_bia_luot_tu_d1` ⇒ ĐỎ |
| 12 | **Đối chứng C2, C3**: `n2_can_tn_*` và các đột biến `rv4_*`, `f04_*` đạt như trên `f40e2f4`. Thêm ca `d14` thường so khung BẰNG khung trước `d14` | chạy bộ test; đột biến cũ còn bị giết |
| 13 | **Khoá mới vắng ở đường thường**: ca `fresh` thường và ca S1 không qua lưới (ví dụ `qua_nhieu_khung_can_soat`) không có `luoi_an_toan` lẫn `luoi_sau_danh_gia`; nhịp tim KHÔNG có hai khoá ấy (bộ kiểm `kiem_nhip_tim` vẫn từ chối khoá lạ) | `moi_luon_ghi_luoi`, `nhip_mang_luoi` ⇒ ĐỎ |
| 14 | **RV5-F01** (mục tiêu 7): phép so chính xác; đột biến `rv5_khong_danh_gia_thanh_khong_dat` chết ở ca đích (trên `f40e2f4` đột biến này SỐNG, theo `reviews/luot-1` `probe_oracles.py`: 0 → 0) | chạy đột biến |
| 15 | **Bộ test**: `python3 ops/canh_tuoi_audit_test.py` rc 0; bốn dòng cuối khớp `MOI` đọc từ `.claude/dev/ci_dang_ky_test.py` của base, với số bằng nhau. Handoff liệt kê DANH MỤC đột biến mới (tên, ca đích, quan sát gốc → đột biến) và xác nhận MỌI đột biến cũ (293 trên `695916e` lúc 2026-12-03T01:30:09Z) vẫn có mặt và bị giết. Không dùng tổng số làm bằng chứng phân biệt | đột biến nào sống hay chết sai tên ⇒ `DOT BIEN` lệch ⇒ ĐỎ |
| 16 | `python3 .claude/dev/ci_dang_ky_test.py` trên H: rc 0, `PHẢN CHỨNG: N/N` với hai số bằng nhau | rc ≠ 0 hay N lệch |
| 17 | Ruff F (`python3 -m ruff check --select F`, 0.15.15) trên hai tệp: số finding tại H − số tại base = 0 | delta ≠ 0 |
| 18 | `git diff --name-only <base> <H>` ĐÚNG hai đường dẫn của write set; `git diff --numstat` ≤ 450 dòng thêm (trần mặc định `sensitive`, ADR-0053); 0 chuỗi đánh dấu bỏ-qua-CI trong hai tệp; 0 chuỗi ấy trong từng commit message | thêm tệp ⇒ ĐỎ; vượt 450 ⇒ DỪNG trước review (luat_dung) |
| 19 | **M9**: `kiem-merge` K7 đạt bằng một lượt `ci-dot-bien-du.yml` `success` trên H, hoặc dòng `full_mutant_audit: <H> mien` của chủ kho | K7 THIẾU |
| 20 | **M3**: đọc diff theo đủ ba bước ADR-0060 M3, gồm cả dòng sửa và từ khoá (`subprocess`, `encoding=`…). `unknown` ⇒ reviewer chốt kèm lý do | K6 THIẾU |
| 21 | **`kiem-merge` khai ĐỦ đầu vào**: `--p3-offline` cho MỌI P3 còn mở; biên nhận ghi đủ lệnh. M1 xét TOÀN BỘ P0–P2, không suy từ rc của K5 | thiếu `--p3-offline` mà vẫn ghi đạt ⇒ lệch |

**Thước đo chuỗi (L6):**
- Tiêu chí 7 và 9 so BẰNG CHÍNH XÁC trên giá trị JSON, không khớp tiền tố. Mỗi tiêu chí có đột biến đổi hậu tố.
- Tiêu chí 15 dùng regex `MOI` đã có; reviewer lượt 1 đã thử nó dương và âm.
- Vế (b) nối dòng và vế (d) chữ/số không áp dụng, vì đối tượng là giá trị JSON và dòng đếm của bộ test, không phải văn xuôi Markdown.

## Kích thước

Ước lượng, SUY chứ chưa đo: mã +100–160 dòng, test +300–420 dòng. Tham chiếu: bản vá RV4-F01 cùng lớp là +16/−5 và +30, nhưng phạm vi lần này rộng hơn nhiều (L4, X0–X6, ~20 nhóm ca).

Có KHẢ NĂNG vượt trần mặc định `sensitive` (6 tệp / 450 dòng thêm, ADR-0053). Vượt thì DỪNG trước review theo ADR-0053. Xin `nang_tran` mang mã **E2**, kèm số đo numstat thật trên head dở và phần việc còn lại.

## Ngân sách

| trục | đơn vị đếm | giới hạn | nguồn thẩm quyền |
|---|---|---|---|
| lời gọi Codex mỗi PR | lời gọi `codex exec` hay connector | theo bảng của ADR-0055 (dòng khai ở đầu tệp) | ADR-0055 |
| executor | lượt executor (attempt) | 3 | Mission r96 `per_new_packet` (trích ở wp1494 r5 mục *Quy trình và quyền*: "executor attempts 3") |
| review mã Codex | lượt review | 3 | như trên ("review mã Codex 3") |
| review đặc tả Codex | lượt review | 6, đã dùng 1 | như trên ("review spec Codex 6") |
| soạn đặc tả | revision | 5, đã dùng 2 (r1, r2) | như trên ("soạn spec 5") |
| connector | lời gọi `@codex review` | 2 | như trên |
| CI PR Ubuntu | lượt run | 3; chạy lại 1 | như trên |
| full_m9 | lượt `ci-dot-bien-du.yml` | 1 | như trên; ADR-0060 M9 |
| Windows CI | lượt | 0; Windows local theo M3 | như trên |

Phiên điều phối đề xuất "review đặc tả 2". Đó là MỨC DÀNH TRƯỚC, không phải trần hay điểm dừng: lượt review đặc tả thứ 3 trở đi chạy theo trần ở bảng trên và theo ADR-0052, không hỏi ai.

## Quy trình

Theo ADR-0060:
- M5: push MỘT lần chính sau khi review offline approve;
- M6: PR ở draft; gọi connector bằng `@codex review` khi còn draft; không bỏ draft hay nói "sẵn sàng merge" khi chưa đủ điều kiện;
- M12: audit đúng head trước push, qua Issue giữ chỗ;
- M8: sổ hoàn tất đăng trên #1561. Hồ sơ land đi làn lưu trữ hằng tuần, không mở PR riêng, không review bằng model.

Executor commit cục bộ, KHÔNG push. Lệnh `claude -p` của executor chạy với:
- `--permission-mode acceptEdits`;
- allowedTools hẹp;
- `--disallowedTools "Bash(git push:*),Bash(gh:*),Bash(curl:*),Bash(git remote:*),Bash(git reset:*),Bash(git checkout:*),Bash(git branch -D:*)"`;
- chỉ trust worktree của packet;
- đường xác thực (api hay subscription) ghi vào handoff.

Executor và reviewer đọc `.claude/skills/work-packet/SKILL.md` hay `.claude/skills/cross-review/SKILL.md`, cùng `docs/PROTOCOL_DA_PHIEN.md` §7/§8/§8.3/§12 và ADR-0060/0062/0063, TRƯỚC khi làm.

Theo §8.3 và M2:
- executor tự liệt kê mọi đường của lớp trước khi vá, đóng bằng thay đổi chung, mỗi đường một ca và một đột biến riêng;
- reviewer quét toàn lớp, không lấy bảng đường ở trên làm trần.

## luat_dung

- `docs/PROTOCOL_DA_PHIEN.md` §12: cùng một hình dạng lỗi lặp 3 lần thì dừng. Cần chủ kho chọn hướng ⇒ **E1**, mang gốc rễ, các phương án đã thử và một đề xuất.
- ADR-0053: vượt trần kích thước ⇒ dừng trước review. `nang_tran` ⇒ **E2**.
- Chạm một giới hạn ở bảng Ngân sách (trừ mức dành trước) ⇒ dừng. Xin thêm ⇒ **E2**, mang mức đã dùng, còn thiếu bao nhiêu, để làm gì.
- ADR-0060 M1: P0–P2 mở ⇒ không merge. P3 mở ⇒ đóng có bằng chứng, hoặc chủ kho miễn bằng comment có dòng `mien_p3:` (**E2**: quyền miễn thuộc chủ kho).
- ADR-0060 M9: không có lượt `ci-dot-bien-du.yml` xanh trên H trong trần ⇒ xin dòng miễn `full_mutant_audit` ⇒ **E2**.
- Bằng chứng mâu thuẫn quyết định chủ kho (ví dụ không thể giữ bằng chứng mà vẫn fail-closed) ⇒ **E3**.

## pham_vi_e

Không chạm E4, không chạm E5. Không hành động ra ngoài kho, không đổi thẩm quyền, không sửa cổng lease hay merge.

## hinh_dang_ke_thua

Chép từ các biên nhận:
- wp1494: `src-reviews/luot-1..5`, đính chính M8 7196507884;
- wp1561 `reviews/luot-1`.

| lớp | số lần | trạng thái |
|---|---|---|
| `evaluation-report-evidence-dropped` | 2 ở wp1494 (RV4-F01, OOS-01); +1 biểu hiện ở đặc tả wp1561 r1 (SP1-F01: liệt kê thiếu X0–X6, cho phép bỏ phép con) | lần lặp kế tiếp của lớp ở MÃ ⇒ §12 |
| `mutant-oracles-non-discriminating` | 4 ở wp1494 (F03 lượt 1, F03 lượt 2, RV3-F03, RV5-F01); +1 ở đặc tả wp1561 r1 (SP1-F02) | ĐÃ ≥ 3. r2 đổi CÁCH TIẾP CẬN: so với bản ghi chuẩn bằng toàn bộ dict, bộ đếm lời gọi thay cho ngoại lệ lan, `except LoiTiem` hẹp, danh mục đột biến thay cho tổng số. Lặp lần nữa ⇒ E1 |
| `report-contract-inconsistent` | 1 (SP1-F03) | r2: bảng thay thế chuẩn tắc |
| `precedent-over-rule` | 2 ở wp1494 (điều phối); 1 ở wp1561 r1 (SP1-F04: dùng miễn của SHA cũ để bỏ hướng xử lý) | r2: mục tiêu 7 bắt buộc |
| `ad-hoc-owner-checkpoint` | 1 (SP1-F05) | r2: bảng ngân sách có đơn vị và nguồn, phân biệt mức dành trước, mã E trên mọi điểm hỏi |
| `measured-claims-not-reproducible` | 1 (SP1-F06, P3) | r2: thời điểm đo cụ thể, đếm `return s1` đúng (4 trước E, 1 sau) |
| `gate-input-under-declared` (điều phối) | 2 ở wp1494 | tiêu chí 21 |
| `bounded-evaluation-order-dependent` | 3 ở wp1494 | không thuộc phạm vi; chốt ngoài và lưới không thêm I/O (tiêu chí 9 đo bằng nhật ký) |

## Thay đổi r1 → r2

| finding lượt 1 | lớp | sửa |
|---|---|---|
| SP1-F01 | `evaluation-report-evidence-dropped` | thêm X0–X6 và C1–C4 vào bảng đường; Q1 (bỏ lựa chọn khuôn rỗng); mục tiêu 2, 4, 5, 6; tiêu chí 5, 6, 9, 10 |
| SP1-F02 | `mutant-oracles-non-discriminating` | bản ghi chuẩn, fixture F4 (≥ 4 lượt, C10, khung đóng tay và khung rỗng), so chính xác, bộ đếm lời gọi, `except LoiTiem` hẹp, ca ranh giới từng phép con, danh mục đột biến |
| SP1-F03 | `report-contract-inconsistent` | bảng thay thế chuẩn tắc §3/§5/§6/§9; Q2 |
| SP1-F04 | `precedent-over-rule` | RV5-F01 thành mục tiêu 7 và tiêu chí 14, dẫn 7198022915 |
| SP1-F05 | `ad-hoc-owner-checkpoint` | bảng ngân sách có đơn vị và nguồn; "review đặc tả 2" là mức dành trước; mã E trên từng điểm hỏi; dẫn Mission r128 cho việc duyệt băm |
| SP1-F06 | `measured-claims-not-reproducible` | thời điểm đo cụ thể; C1 đếm đúng bốn `return s1` trước E |

## chua_do_duoc

- Hành vi trên GitHub thật của lưới và chốt ngoài: chỉ chạy khi có lỗi lập trình, không tiêm được lên lượt `schedule` thật. Nghiệm thu chỉ trên transport giả.
- Lỗi I/O của chính thiết bị stdout trong `main` (X6, phần thiết bị).
- Kích thước là ước lượng.
- Windows: chờ M3.
- Bốn ca socket thật của wp1494 (`n16_socket_that`) không đo được trong sandbox reviewer. Không cấp tín dụng cho chúng.

# wp1561 r3 — OOS-01 và cả lớp `evaluation-report-evidence-dropped`: bằng chứng đã đo không bị mất khi một lỗi lập trình thoát ra (BANG-CHUNG-KHONG-MAT)
packet_id: wp1561
revision: 3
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

r3 sửa r2 (`5b01037`, sha256 `51afcabd…`) theo review đặc tả Codex lượt 2 (`changes_requested`, 4 P2 + 1 P3), verdict tại `ops/specs/wp1561-r1/reviews/luot-2/VERDICT.md` trên nhánh này. Lượt 1 trên r1 ở `reviews/luot-1/`. Chưa đóng băng, chưa lease, chưa mã.

r3 là ĐỔI CÁCH TIẾP CẬN theo §12, do chủ kho chọn (E2, ghi ở Mission r133, `origin/ops/wp1172-plan-r4@409198c`, `ops/specs/wp1172-source-plan-r4/MCR-1172-r133.md`): nghiệm thu viết bằng văn xuôi được thay bằng BẢNG ORACLE CHUẨN TẮC. Mỗi ca ghi fixture, điểm tiêm, giá trị kỳ vọng chính xác, mã thoát so `==`, và đột biến làm nó đỏ. Giá trị nền được ĐO trên base, không suy (mục `nghiem_thu`).

Review đặc tả lượt 3 là ĐIỂM DỪNG cứng (r133). Lượt 3 approve ⇒ chủ kho duyệt băm (E2), Mission ghi revision cài, rồi mới cấp lease. Lượt 3 còn chặn ⇒ DỪNG, phiên điều phối Mission báo chủ kho.

Ba dòng khai ADR được đo lúc `2026-12-03T03:09:48Z`, kho không shallow, cho từng cặp (OID, tệp ADR) ở đầu tệp:
- `git cat-file -e <OID>:<tệp>` cho rc 0;
- `git cat-file -e <OID>^:<tệp>` cho rc 128;
- `git rev-list --first-parent origin/master` (đầu `f40e2f4`) chứa OID đúng 1 lần.

Trước mỗi bước công bố (duyệt băm, cấp lease) phải đo lại.

## nguon_cap_viec

- Packet Issue #1561. Finding **OOS-01** (P2 có điều kiện), nằm ở mục "Ngoài phạm vi, có sẵn" của review mã Codex lượt 5 cho wp1494: `refs/heads/ops/wp1494-r1:ops/specs/wp1494-r1/src-reviews/luot-5/VERDICT.md`.
- Quyết định chủ kho sau hậu kiểm ADR-0060 của B2, theo M1 P2 phải VÁ:
  - đính chính M8 7196507884, mục `xu_ly_chu_kho`;
  - comment miễn RV5-F01 đầy đủ của chủ kho, 7198022915. Phần *"Hướng xử lý: gộp vào packet vá OOS-01 (cùng tệp test) — siết phép so thành giá trị chính xác, kèm đột biến đổi khong_danh_gia → khong_dat"* là việc BẮT BUỘC của packet này (**mục tiêu 7**). Comment ba dòng 7198265698 chỉ là dòng máy đọc cho K5; nó không rút hướng xử lý ấy.
- Hàng đợi: Mission r132 (`origin/ops/wp1172-plan-r4`, `MCR-1172-r132.md`, commit `18c6c36`) cho #1561 chạy SONG SONG với N2, thay thứ tự "sau N2" của r128, vì write set rời nhau (xem `write_set`).

## Đặc tả gốc mà packet này sửa hành vi — bảng thay thế chuẩn tắc

Đặc tả gốc là `ops/specs/wp1494-r1/SPEC.md` r5 (sha256 `345520e1…`, `refs/heads/ops/wp1494-r1@a819291`). Chỉ các điều dưới đây đổi; mọi điều khác giữ nguyên.

| điều wp1494 r5 | cũ | mới (wp1561) | biên áp dụng |
|---|---|---|---|
| §3 "Lưới an toàn của pha đánh giá" | ngoại lệ thoát ra ⇒ S1 `danh_gia_nem:<module>.<qualname>`, `dong_den` không tiến, pha ghi vẫn chạy | GIỮ NGUYÊN kết luận đó. Thêm: báo cáo mang mọi bằng chứng đã đo, theo mục tiêu 1–4 | chỉ đường lưới |
| §3 (pha ghi nằm ngoài lưới) | lỗi lập trình sau pha đánh giá lan khỏi `chay` | Thêm MỘT chốt ngoài, tách khỏi lưới đánh giá (mục tiêu 5). Chốt ngoài không gửi lại, không gọi mạng | sau lưới tới khi trả `bc` |
| §5 gộp khung | ưu tiên `dat > do > khong_do_duoc > dang_chay > vang` | trên đường lưới: khung đã được `_gop` gộp xong trước khi nổ thì giữ gộp đã tính; khung xét chưa gộp xong thì gộp `khong_do_duoc`, KỂ CẢ khung không có lượt; khung đóng tay giữ `{"gop": "dong_tay", "ly_do": …}`. Lưới không gọi lại `_gop`. Trạng thái tổng vẫn S1 bất kể gộp | chỉ đường lưới; đường thường dùng §5 cũ |
| §6 báo cáo | mỗi khung xét có phán quyết gộp và danh sách lượt | GIỮ. Ngoại lệ có khai báo, ĐỦ BA: (a) trước khi tập E được chấp nhận (C1) ⇒ `khung: {}`, vì chưa có lượt nào; (b) L9: tầng dựng lại nổ ⇒ giữ các tầng trước, khai bằng `luoi_an_toan.dung_lai` (mục tiêu 4); (c) X6 mức 3: chính bộ làm sạch nổ ⇒ dòng tối giản có danh sách trường bị bỏ (mục tiêu 6). Thêm trường `luoi_an_toan` (đường lưới), `luoi_sau_danh_gia` (đường chốt ngoài), `xuat_nem` (đường X6). §6 liệt kê trường nhưng không đóng tập khoá, nên được thêm trường | báo cáo; nhịp tim (§7, tập khoá ĐÓNG) KHÔNG đổi |
| §9 mã thoát | 0/1/2/3 | GIỮ cho đường cũ. Chốt ngoài (mục tiêu 5) ⇒ 3. X6 ⇒ `max(mã_gốc, 1)`, tức 0→1, 1→1, 2→2, 3→3 | — |

## Lớp nguyên nhân và đường của lớp

Slug lớp: `evaluation-report-evidence-dropped`. Đây là lần xuất hiện thứ 2 ở MÃ trong chuỗi B2 (lần 1 là RV4-F01, đã vá ở `6ffb936`), cộng hai biểu hiện ở đặc tả wp1561 (SP1-F01, SP2-F02).

Đo trên `f40e2f4`, `ops/canh_tuoi_audit.py` sha256 `14b5bea0…`, kèm probe của reviewer lượt 1–2 (`reviews/luot-1`, `reviews/luot-2`). Executor phải ĐO LẠI và LIỆT KÊ THÊM; bảng này không phải trần.

| id | đường (dòng trên `f40e2f4`) | hiện tại | thuộc lớp? | ca |
|---|---|---|---|---|
| L1 | `_phan_luot` của lượt thứ k ≥ 2 nổ trong vòng E (721–724) | lưới (960–963) dựng `khung: {}`, mất k−1 lượt | CÓ | O1a, O1b |
| L2 | `_gop` hay dựng `kq["khung"]` nổ (728–732) | mất mọi lượt | CÓ | O3a, O3b |
| L3 | `_da_dong`, vòng `dong_den`, S2–S9 hay chọn SHA nổ (735–767) | mất khung đã dựng | CÓ | O2b, O4 |
| L4 | một phép con T1–T7 nổ giữa lượt k (631–671; `pc` cục bộ, `phep` chỉ gắn ở cuối hàm) | mất phép con đã xong của lượt k và các lượt trước | CÓ, kể cả k = 1 | O5 |
| X0 | dựng bù lượt chưa đánh giá sau cạn tổng (`_luot_trong`, 725–727) nổ | mất các lượt đã xong | CÓ | O6 |
| L9 | chính phần dựng bằng chứng của lưới nổ (mã mới) | — | CÓ, phải fail-closed | O7, O8a |
| X1 | hoàn tất pha đánh giá ngoài lưới: `d99` (966), `d14` (968–969), đặt hạn pha ghi (970–971) | ngoại lệ lan khỏi `chay`, 0 PATCH, mất báo cáo | CÓ | O9-ht |
| X2 | D8/D9 (973–979): lỗi lập trình thoát khỏi wrapper | như X1 | CÓ | O9-tt |
| X3 | `cau_master`, dựng C, nhịp tim, sự kiện (980 trở đi, trước W2) | như X1 | CÓ | O9-cb |
| X4 | pha ghi W1–W8: lỗi lập trình thoát khỏi helper, kể cả SAU một lần gửi | báo cáo mất | CÓ (giữ bằng chứng; KHÔNG đổi giao thức ghi, KHÔNG gửi lại) | O9-w2, O9-w5, O9-w7 |
| X5 | dựng `bc` (1032–1036) | báo cáo mất | CÓ | O9-bc |
| X6 | `main`: `json.dumps(bc)` (1054) | lỗi tuần tự hoá ⇒ 0 dòng stdout | CÓ, phần tuần tự hoá | O10a–O10e |
| C1 | trước khi chấp nhận tập E: T4, D1, `HINH_D1`, tính R, và bốn `return s1` ở 704/707/711/717 | `khung: {}`, chưa có lượt nào | KHÔNG, đối chứng | O11a, O11b |
| C2 | cạn tổng đường thường (`c.can_tn`, 660–670, 723, 734) | giữ đúng (RV4-F01) | KHÔNG, đối chứng hồi quy | O12 |
| C3 | `d14` bình thường (968–969) | giữ `kq["khung"]` | KHÔNG, đối chứng | O12 |
| C4 | `main` ghi `$GITHUB_STEP_SUMMARY` lỗi sau khi JSON đã in | JSON đầy đủ đã ra stdout | KHÔNG mất bằng chứng; ngoài phạm vi | — |

Lỗi I/O của chính thiết bị stdout (X6, phần thiết bị) nằm ngoài khả năng của tiến trình: `chua_do_duoc`.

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
| Q1 | Một hợp đồng duy nhất cho lượt đang đánh giá: giữ ĐÚNG mọi phép con và trường đã có giá trị. Không có lựa chọn "khuôn rỗng" | probe `L4_T2_second` lượt 1: T1 đã chạy mà báo cáo không còn lượt |
| Q2 | Gộp khung trên đường lưới theo bảng thay thế §5 | `aggregation_conflict` lượt 1 |
| Q3 | Lưới KHÔNG gọi lại evaluator, `_gop`, luật S, chọn SHA, transport, hay `_luot_trong`. F/P và S1 tối thiểu được tính TRƯỚC phần dựng bằng chứng | reviewer lượt 1: fallback gọi lại thứ đang hỏng thì không chứng minh được gì |
| Q4 | Lỗi sau pha đánh giá (X1–X5) bắt bằng MỘT chốt ngoài. Chốt ngoài cho mã 3, giữ bằng chứng; không gửi lại, không suy trạng thái gửi | probe X1–X4 lượt 1: 0 PATCH, báo cáo mất |
| Q5 | X6 dùng ba mức (mục tiêu 6). Mức 2 giữ toàn bộ báo cáo, chỉ thay đúng giá trị không biểu diễn được và khai đường của chúng. Mức 3 chỉ khi chính bộ làm sạch nổ | SP2-F02: dòng tối thiểu năm khoá mất 2/2 lượt và toàn bộ `ghi` |
| Q6 | Tách fixture: F4a cho các ca cần nền `fresh`; F4b cho khung đóng tay, khung rỗng và `_da_dong` | SP2-F01, `probe_r2.py`: khung rỗng thuộc R tạo nghĩa vụ S3 nên không thể vừa có khung rỗng vừa có nền fresh |
| Q7 | Tầng dựng lại của lưới là NGUYÊN TỬ (dựng vào bản sao, chỉ nhận khi xong) và chạy THEO THỨ TỰ: tầng k nổ ⇒ giữ nguyên đầu ra của tầng < k, KHÔNG chạy tầng > k | r2 mục tiêu 4 không nói tầng sau có chạy tiếp không; quyết định này làm đầu ra mỗi ca là MỘT giá trị |
| Q8 | `luoi_an_toan` là object `{"ma_goc", "dung_lai"}` thay cho chuỗi của r2, để lớp ngoại lệ gốc còn trong báo cáo khi `d14` đổi `ma_chi_tiet` | r2 mục tiêu 3 cho `d14` thắng ⇒ `ma_chi_tiet` = `het_ngan_sach_danh_gia`, lớp ngoại lệ gốc không còn chỗ nào trong báo cáo |

## muc_tieu

Mỗi mục tiêu chiếu vào một đường dẫn của write set. Ký hiệu dùng chung ở mục `nghiem_thu` (Quy ước).

1. (`ops/canh_tuoi_audit.py`) **Tiến độ đánh giá dùng chung (đóng L1, L2, L3, X0).** Pha đánh giá ghi tiến độ vào một chỗ lưới đọc được:
   - tập E theo đúng thứ tự `id`, với `id`, `head_sha` và khung của từng lượt, lấy từ D1 ĐÃ CHẤP NHẬN;
   - bản ghi đầy đủ của mỗi lượt đã xong;
   - lượt đang đánh giá với các phép con và trường đã có giá trị (mục tiêu 2);
   - gộp của các khung đã gộp xong.

   Khi bắt ngoại lệ, lưới dựng báo cáo CHỈ từ tiến độ ấy (Q3):
   - lượt đã xong: CHÍNH bản ghi đã đo, không sửa trường nào;
   - lượt đang đánh giá: `DANG(x, k, G)`;
   - lượt chưa đánh giá: `TOI_THIEU(x, G)`. Sáu phép con T1, T2, T3, T5, T6, T7 là `["khong_danh_gia", null]`; T4 là `["dat", "dat"]`, tức giá trị đã tính một lần trước lịch đánh giá (dòng 696–698 và 652 trên base: T4 khác `dat` thì đã `return s1` trước E);
   - khung: theo bảng thay thế §5.
2. (`ops/canh_tuoi_audit.py`) **L4:** mỗi phép con và mỗi trường của lượt đang đánh giá được ghi vào tiến độ NGAY khi có giá trị: `run_attempt` sau T1; `canh_bao`, `moc_tuoi`, `dinh_danh_definition` tại chỗ T6 gán chúng; T7 ngay khi `_t7` trả. Lượt đang đánh giá trong báo cáo lưới là `DANG(x, k, G)`.
3. (`ops/canh_tuoi_audit.py`) **Fail-closed trên đường lưới:**
   - S = (`khong_do_duoc`, `danh_gia_nem`), `ma_chi_tiet` = `G`;
   - `sha_audit` = `null`, `dong_den` = `dong_den_truoc`, `nghia_vu` = `[]`;
   - pha ghi vẫn chạy; mã thoát theo §9 (1 khi pha ghi lành, 3 khi có lỗi ghi).

   S1 tối thiểu được dựng TRƯỚC phần dựng bằng chứng, nên lỗi ở phần sau không làm mất S1. Lượt `dat` được giữ không bao giờ chọn SHA, làm `fresh` hay tiến `dong_den`, kể cả khi `kq` đã mang giá trị mới trước lúc nổ. Nếu `d14` thắng thì đổi mã tổng như hiện tại, không xoá khung đã giữ, và `luoi_an_toan.ma_goc` vẫn mang `G`.
4. (`ops/canh_tuoi_audit.py`) **L9:** bằng chứng được dựng theo ba tầng, mỗi tầng là một hàm mức module để ca test tiêm được (tên do executor đặt, khai trong handoff), nguyên tử và theo thứ tự (Q7):
   - tầng 1: khung xét (từ F, P, R của tiến độ), khung đóng tay `{"gop": "dong_tay", "ly_do": …}`, và các lượt ĐÃ XONG vào khung của chúng; mọi khung không đóng tay mang gộp `khong_do_duoc`;
   - tầng 2: thêm lượt đang đánh giá và lượt chưa đánh giá, theo thứ tự E;
   - tầng 3: ghi đè gộp đã tính cho khung đã gộp xong.

   Trường `luoi_an_toan` = `{"ma_goc": G, "dung_lai": D}`, với D là một trong:
   - `giu_luot` (dựng trọn ba tầng);
   - `giu_mot_phan:<k>:<module>.<qualname>` khi tầng k ∈ {2, 3} nổ;
   - `dung_lai_nem:<module>.<qualname>` khi tầng 1 nổ; khi đó `khung` = `{}`.

   S1, mã thoát và pha ghi vẫn như mục tiêu 3. Trên đường lưới trước khi chấp nhận E (C1): `khung` = `{}`, D = `giu_luot`. Trên đường không qua lưới thì KHÔNG có khoá `luoi_an_toan`.
5. (`ops/canh_tuoi_audit.py`) **X1–X5 (Q4):** từ sau lưới tới khi trả `bc`, một chốt ngoài bắt `Exception` thoát ra và trả mã 3 cùng một báo cáo có ĐÚNG tập khoá của báo cáo thường cộng `luoi_sau_danh_gia` (và `luoi_an_toan` nếu đã qua lưới). Luật điền trường:
   - `luoi_sau_danh_gia` = `<chặng>:<module>.<qualname>`, chặng ∈ {`hoan_tat`, `thong_tin`, `chuan_bi_ghi`, `ghi`, `bao_cao`}; ranh giới chặng ở bảng O9;
   - `khung` của pha đánh giá giữ nguyên;
   - `ghi`: mọi bước đã ghi nhận giữ nguyên giá trị; bước đã MỞ mà chưa ghi nhận xong mang `khong_biet`, bất kể yêu cầu đã rời tiến trình hay chưa. KHÔNG BAO GIỜ ghi `chua_gui` hay suy ra là chưa gửi;
   - trường đã tính trước lúc nổ mang giá trị đã tính; trường chưa tính mang `khong_do_duoc`. Riêng `su_kien` mang `khong_do_duoc` ở mọi chặng trước `bao_cao`, vì giữa pha ghi các biến sự kiện có thể đang dở;
   - chặng `hoan_tat` (nổ trước khi `d99/d14` xong): ép S = (`khong_do_duoc`, `hoan_tat_nem`), `ma_chi_tiet` = `hoan_tat_nem:<module>.<qualname>`, `sha_audit` null, `dong_den` = `dong_den_truoc`, `nghia_vu` = `[]`. Từ chặng `thong_tin` trở đi, S, `sha_audit`, `dong_den`, `nghia_vu` giữ như đã quyết.

   Chốt ngoài KHÔNG gửi lại và KHÔNG gọi thêm lời gọi transport nào. Trên đường thường thì không có khoá `luoi_sau_danh_gia`.
6. (`ops/canh_tuoi_audit.py`) **X6 (Q5):** `main` tuần tự hoá `bc` theo ba mức, cùng tuỳ chọn `ensure_ascii=True, sort_keys=True` như hiện tại, và in ĐÚNG MỘT dòng stdout:
   - mức 1: `json.dumps(bc)` như hiện tại;
   - mức 2 (mức 1 ném `e1`): in bản sao làm sạch của `bc`. Giá trị không biểu diễn được thay bằng `{"khong_bieu_dien": "<module>.<qualname của kiểu>"}`. Container đang nằm trên đường đệ quy hiện tại (vòng lặp) thay bằng `{"khong_bieu_dien": "vong_lap"}`. Khoá không phải `str` đổi thành `"khoa_khong_bieu_dien:<i>"`, với i là vị trí trong thứ tự lặp của dict, giá trị giữ và làm sạch đệ quy. Mọi trường khác GIỮ NGUYÊN giá trị. Thêm khoá `xuat_nem` = `{"ma": "xuat_nem:<module>.<qualname của e1>", "duong": [JSON Pointer RFC 6901 của mọi vị trí bị thay, sắp xếp tăng]}`;
   - mức 3 (bộ làm sạch ném `e2`): ngoại lệ có khai báo (c) của §6. In object gồm `schema` = `b2_bao_cao.v1`, `ma_thoat_goc`, và từng trường trong {`trang_thai`, `ma_ly_do`, `ma_chi_tiet`, `sha_audit`, `dong_den`, `ghi`} CHỈ khi riêng trường ấy tuần tự hoá được; `xuat_nem` = `{"ma": …e1, "dung_lai": "dung_lai_nem:<module>.<qualname của e2>", "bo": [mọi khoá mức đỉnh của bc không được in, sắp xếp tăng]}`.

   Mã thoát ở mức 2 và 3 = `max(mã_gốc, 1)`. Mức 1 giữ mã gốc. Bộ làm sạch là một hàm mức module để ca test tiêm được (tên khai trong handoff).
7. (`ops/canh_tuoi_audit_test.py`) **RV5-F01, bắt buộc theo 7198022915:** phép so tại `ops/canh_tuoi_audit_test.py:927` (`get(v[0], "-")`) và mọi phép so cùng dạng trên các phép con được siết thành phép so GIÁ TRỊ CHÍNH XÁC. Thêm đột biến `rv5_khong_danh_gia_thanh_khong_dat` đổi `khong_danh_gia` → `khong_dat` ở lượt dựng bù; đột biến ấy phải chết đúng ca đích. Handoff liệt kê mọi phép so đã siết (tệp:dòng trước/sau).
8. (`ops/canh_tuoi_audit_test.py`) Ca và đột biến theo BẢNG ORACLE dưới đây, trên khung `TinHieuChotCa` hiện có. Mỗi ca tiêm có `try/except` HẸP cho `LoiTiem` và `LoiTiem2` để chuyển ngoại lệ lan ra thành tín hiệu ĐÚNG TÊN ca; không tính rc 4 là "chết đúng". Bốn dòng cuối vẫn khớp `MOI`.

## nghiem_thu

Phép đo chạy trên clone sạch, `.git` là thư mục, `core.abbrev 7`, transport giả của `ops/canh_tuoi_audit_test.py`.

### Quy ước

- `LoiTiem`, `LoiTiem2`: hai lớp ngoại lệ tiêm KHÁC NHAU, định nghĩa trong tệp test. `G` = `"danh_gia_nem:" + LoiTiem.__module__ + "." + LoiTiem.__qualname__`, tính lúc chạy. `cls(E)` = `E.__module__ + "." + E.__qualname__`. Mọi phép so chuỗi là `==` trên giá trị JSON, không khớp tiền tố.
- `N_a`, `N_b`: báo cáo của F4a, F4b chạy KHÔNG tiêm. `N_a(x)` là dict ĐẦY ĐỦ của lượt x trong `N_a` (mọi khoá). Mọi phép "bằng" so TOÀN BỘ dict, đúng thứ tự `luot` trong khung.
- `TOI_THIEU(x, ma)` = ĐÚNG tập khoá `{id, head_sha, khung, run_attempt, canh_bao, moc_tuoi, phan_quyet, ma, phep}` với `id`, `head_sha`, `khung` của lượt x; `run_attempt` = `null`; `canh_bao` = `[]`; `moc_tuoi` = `null`; `phan_quyet` = `"khong_do_duoc"`; `ma` = ma; `phep` = T1, T2, T3, T5, T6, T7 là `["khong_danh_gia", null]`, T4 là `["dat", "dat"]`. KHÔNG có khoá `dinh_danh_definition`. (Bằng đúng hình `_luot_trong` trên base, dòng 625–629, cộng ba khoá phán quyết.)
- `DANG(x, k, ma)`, lượt x nổ ngay sau phép con k: bắt đầu từ `TOI_THIEU(x, ma)`, rồi lấy từ `N(x)`: `phep[Tj]` cho mọi Tj đã chạy tới k (thứ tự T1, T2, T3, T5, T6, T7); `run_attempt` nếu k ≥ T1; `canh_bao`, `moc_tuoi`, và `dinh_danh_definition` (nếu `N(x)` có) nếu k ≥ T6. `DANG(x, ∅, ma)` = `TOI_THIEU(x, ma)`.
- `I/O sau nổ` = số mục nhật ký transport giả sinh SAU thời điểm ngoại lệ tiêm được ném. Bộ đếm `goi_sau_no(f)` = số lần hàm f được gọi sau thời điểm ấy.
- Mỗi ca kiểm ĐỦ mọi trường ghi ở hàng của nó. Mã thoát so `==`.

### Fixture — đo trên base

Đo lúc `2026-12-03T03:56:22Z` bằng `ops/specs/wp1561-r1/do-nen-r3/do_sha.py` và `do_luoi.py` (đầu ra `*.out` cùng thư mục), chạy trên bản sao có hai tệp đích đúng băm base `14b5bea0…` và `b7609371…`. Chạy hai lần cho cùng kết quả.

**F4a** (nền fresh): `gh("vang", "vang")`; thêm lượt 10, 20 vào khung F = `2026-12-12T19:17:00Z`, lượt 30, 40 vào khung P = `2026-12-05T19:17:00Z`, đều `dat`; lượt 20 có `att=2`, gói biên nhận mang `dinh_danh_definition` (`not_measured`) nên T6 sinh C10; `khung_dau` mặc định (P), không đóng tay. Thứ tự E: 10, 20, 30, 40. Lượt 20 mang C10 và đã XONG trước mọi điểm tiêm từ lần gọi `_phan_luot` thứ 3.

`N_a` đo được:
- rc 0; S = (`fresh`, `khung_xanh`); `ma_chi_tiet` `khung_xanh`; `sha_audit` `e`×40; `dong_den_truoc` `2026-11-28T19:17:00Z`; `dong_den` `2026-12-05T19:17:00Z`; `nghia_vu` `[]`;
- `khung`: P `{"gop": "dat", "luot": [N_a(30), N_a(40)]}`, F `{"gop": "dat", "luot": [N_a(10), N_a(20)]}`; sha256 của `json.dumps(khung, sort_keys=True, separators=(",", ":"))` bắt đầu `8d7da5cecad3cfb0`;
- `N_a(20)`: `run_attempt` 2, `canh_bao` `["C10"]`, `moc_tuoi` = khung F, `dinh_danh_definition` `{"trang_thai": "not_measured", "workflow_sha": null, "ly_do": "github.workflow_sha vang"}`, `head_sha` `a`×40, bảy phép con `["dat", "dat"]`;
- `ghi` `{"W0": "vang", "W2": "da_gui", "W3": "dat", "W5": "da_gui", "W6": "dat", "W7": "da_gui", "W8": "dat"}`; nhật ký pha ghi: GET ref master, GET compare, PATCH, GET issue, POST comment, GET comment, PATCH, GET issue (2 PATCH, 1 POST);
- `sha_master` `a`×40; `so_sanh` `{"status": "ahead", "ahead_by": 0, "behind_by": 0}`; `nhip_tim_truoc` `{"trang_thai": "vang", "ma": "vang"}`; `kenh_giao_tin` `chua_do`; `thong_bao_hoan` null;
- tập khoá (20): `F P T cau_master dong_den dong_den_truoc ghi kenh_giao_tin khung ma_chi_tiet ma_ly_do nghia_vu nhip_tim_truoc schema sha_audit sha_master so_sanh su_kien thong_bao_hoan trang_thai`;
- sha256 của `json.dumps(N_a, sort_keys=True, ensure_ascii=True, separators=(",", ":"))` = `cd3b8ea399c6205d6e57c6b52b574fe848d952a7c0b39de73e12849426e81b5e`.

**F4b** (khung đóng tay và khung rỗng): như F4a, nhưng `khung_dau` = `2026-11-21T19:17:00Z` và `khung_dong_tay` = `{"2026-11-28T19:17:00Z": "dong thu cong"}`. R = {11-21, 11-28}; 11-21 không có lượt.

`N_b` đo được:
- rc 1; S = (`stale_or_missing`, `slot_cu_chua_dong`); `sha_audit` null; `dong_den_truoc` = `dong_den` = `2026-11-14T19:17:00Z`; `nghia_vu` `[{"khung": "2026-11-21T19:17:00Z", "gop": "vang"}]`;
- `khung`: 11-21 `{"gop": "vang", "luot": []}`; 11-28 `{"gop": "dong_tay", "ly_do": "dong thu cong"}`; P và F như `N_a` (lượt bằng `N_a(x)`); sha256 khung bắt đầu `840ca421cb0d4702`;
- `ghi` như `N_a`; sha256 báo cáo `838a95290c186000d1dd190a0dba1eef7210e2de0d684857510bb3032091f281`.

**Lưới trên base** (tiêm `LoiTiem` ở lần gọi `_phan_luot` thứ 3): F4a và F4b đều cho rc 1, S1 `G`, `khung` `{}`, `ghi` như `N_a`, 2 PATCH, 1 POST. Đây là nền ĐỎ của O1a/O1b.

Executor ĐO LẠI cả ba trên base TRƯỚC khi sửa, ghi kết quả vào handoff. Lệch bất kỳ giá trị nào ⇒ DỪNG, không vá, báo phiên điều phối kèm số đo (đặc tả sai ở chỗ ấy).

Fixture cạn tổng **F4a-cạn** (cho O6, O12): F4a cộng `tran` nhỏ nhất làm `c.can_tn` bật TRONG lượt 20. Executor tìm `tran` trên base, ghi giá trị và báo cáo nền `N_c` (sha256) vào handoff. Yêu cầu nền: lượt 10 = `N_a(10)`; lượt 20 `phan_quyet` `khong_do_duoc`, `ma` `het_tai_nguyen_danh_gia`; lượt 30, 40 = `TOI_THIEU(x, "het_tai_nguyen_danh_gia")`; S1 `het_tai_nguyen_danh_gia`. Không tìm được `tran` cho nền ấy ⇒ DỪNG như trên.

### BẢNG ORACLE CHUẨN TẮC

Mỗi hàng là một ca có tên `n2_*`. "Đột biến" là tên đột biến trong bảng đột biến của tệp test; mỗi đột biến phải chết bởi `TinHieuChotCa` của đúng ca ở cột ấy, và cột "quan sát đổi" nói trường nào trong kỳ vọng phân biệt nó. Mọi ca có `luoi_an_toan` thì khoá `luoi_sau_danh_gia` và `xuat_nem` vắng, và ngược lại, trừ chỗ ghi rõ.

| ca | fixture · điểm tiêm | kỳ vọng chính xác | rc `==` | đột biến ⇒ quan sát đổi |
|---|---|---|---|---|
| O1a `n2_nem_sau_hai_luot` (bắt buộc theo Issue) | F4a · `LoiTiem` ở lần gọi `_phan_luot` thứ 3 (lượt 30), trước mọi phép con | S1, `ma_chi_tiet` `G`; `sha_audit` null; `dong_den` `2026-11-28T19:17:00Z`; `nghia_vu` `[]`; `khung` = P `{"gop": "khong_do_duoc", "luot": [TOI_THIEU(30, G), TOI_THIEU(40, G)]}`, F `{"gop": "khong_do_duoc", "luot": [N_a(10), N_a(20)]}`; `luoi_an_toan` `{"ma_goc": G, "dung_lai": "giu_luot"}`; `ghi` = `ghi` của `N_a`; 2 PATCH, 1 POST | 1 | `l1_khung_rong` (dựng `{}` như base) ⇒ khung; `l1_bo_luot_cuoi` ⇒ bỏ lượt 40; `l1_doi_attempt` ⇒ `N_a(20).run_attempt`; `l1_bo_c10` ⇒ `N_a(20).canh_bao`/definition; `l1_chua_chay_khong_dat` ⇒ phép con lượt 40; `t4_khong_danh_gia` (T4 của `TOI_THIEU` thành KDG) ⇒ `phep.T4`; `l1_gop_bia_dat` (gộp F thành `dat`) ⇒ gộp F. Chạy ca này trên base phải ĐỎ đúng tên |
| O1b `n2_nem_sau_hai_luot_b` | F4b · như O1a | như O1a, cộng: khung 11-21 `{"gop": "khong_do_duoc", "luot": []}`; khung 11-28 `{"gop": "dong_tay", "ly_do": "dong thu cong"}`; `dong_den` `2026-11-14T19:17:00Z`; `nghia_vu` `[]`; lượt bằng `N_b(x)` | 1 | `l1_bo_dong_tay` ⇒ khung 11-28; `l1_bo_khung_rong` ⇒ khung 11-21; `l1_rong_vang` (gộp khung rỗng `vang`) ⇒ gộp 11-21; `l1_giu_nghia_vu` ⇒ `nghia_vu` |
| O2a `n2_nem_khong_xanh` | F4a · như O1a | `trang_thai` ≠ `fresh`: so ĐÚNG ba trường `sha_audit` null, `dong_den` `2026-11-28T19:17:00Z`, `trang_thai` `khong_do_duoc` (nền `N_a`: `e`×40, `2026-12-05…`, `fresh`) | 1 | `l1_chon_sha` ⇒ `sha_audit`; `l1_tien_dong_den` ⇒ `dong_den`; `l1_ra_fresh` ⇒ `trang_thai` |
| O2b `n2_nem_muon` | F4a · `LoiTiem` SAU khi `kq["dong_den"]` đã mang `2026-12-05…` (dòng 738 base) và trước `return kq`; executor chọn lời gọi cụ thể (ví dụ `viet` ở d16) và khai | S1 `G`; `sha_audit` null; `dong_den` `2026-11-28T19:17:00Z`; `nghia_vu` `[]`; `khung` = `N_a.khung` (mọi khung đã gộp xong, gộp `dat`); `luoi_an_toan` `{"ma_goc": G, "dung_lai": "giu_luot"}` | 1 | `l3_giu_dong_den_muon` (lưới chép `kq["dong_den"]`) ⇒ `dong_den`; `l3_giu_nghia_vu_muon` ⇒ `nghia_vu` |
| O3a `n2_nem_trong_gop_1` | F4a · `LoiTiem` ở lần gọi `_gop` thứ 1 (khung P) | `khung` = P `{"gop": "khong_do_duoc", "luot": [N_a(30), N_a(40)]}`, F `{"gop": "khong_do_duoc", "luot": [N_a(10), N_a(20)]}`; `goi_sau_no(_gop)` = 0; S1 `G` | 1 | `l2_khung_rong` ⇒ khung; `l2_goi_lai_gop` ⇒ `goi_sau_no(_gop)` = 1 (hoặc gộp `dat`) |
| O3b `n2_nem_trong_gop_2` | F4a · `LoiTiem` ở lần gọi `_gop` thứ 2 (khung F) | `khung` = P `{"gop": "dat", "luot": [N_a(30), N_a(40)]}`, F `{"gop": "khong_do_duoc", "luot": [N_a(10), N_a(20)]}`; `goi_sau_no(_gop)` = 0; S1 `G` | 1 | `l2_gop_moi_khung_kdd` ⇒ gộp P; `l2_goi_lai_gop` ⇒ bộ đếm |
| O4 `n2_nem_sau_khung` | F4b · `LoiTiem` ở lần gọi `_da_dong` thứ 1 | `khung` = `N_b.khung` (sha256 bắt đầu `840ca421cb0d4702`); S1 `G`; `nghia_vu` `[]`; `dong_den` `2026-11-14T19:17:00Z` | 1 | `l3_khung_rong` ⇒ khung; `l3_xoa_phep` (giữ id, `phep` `{}`) ⇒ lượt; `l3_gop_kdd` (bỏ gộp đã tính) ⇒ gộp 11-21 `vang` |
| O5-k1 `n2_nem_giua_luot_k1_T1` | F4a · `LoiTiem` khi vào `_t2` lần 1 (lượt 10) | lượt 10 = `DANG(10, T1, G)` (`run_attempt` 1); 20, 30, 40 = `TOI_THIEU(x, G)`; gộp P, F `khong_do_duoc` | 1 | `l4_bo_luot_dang_chay` ⇒ bỏ lượt 10; `l4_bo_attempt` ⇒ `run_attempt` null |
| O5-T1/T2/T3/T5/T6/T7 `n2_nem_giua_luot_<Tk>` (sáu ca) | F4a · lượt 20 (lần gọi `_phan_luot` thứ 2): sau T1 = vào `_t2`; sau T2 = vào `_t3`; sau T3 = vào `_t5`; sau T5 = vào `goi_tieu_dung`; sau T6 = vào `_t7`; sau T7 = điểm SAU khi `pc["T7"]` đã gán và TRƯỚC `ra["phep"] = …` (executor chọn, khai, và chứng minh trên base rằng T7 đã có kết quả tại điểm ấy) | lượt 10 = `N_a(10)`; lượt 20 = `DANG(20, Tk, G)`; 30, 40 = `TOI_THIEU(x, G)`. Riêng sau T6 và sau T7: `canh_bao` `["C10"]`, `moc_tuoi`, `dinh_danh_definition` như `N_a(20)`. Sau T7: `phep` = `N_a(20).phep` | 1 | `l4_ghi_cuoi_ham` (chỉ ghi phép con lúc gắn `phep`, như base) ⇒ đỏ ở CẢ sáu ca; `l4_xoa_phep_da_do` ⇒ `phep.Tk`; `l4_phep_sau_thanh_dat` ⇒ phép con sau k; `l4_bo_c10` ⇒ đỏ ở ca T6, T7; `l4_mat_t7` ⇒ đỏ ở ca T7 |
| O6 `n2_nem_dung_bu` | F4a-cạn · `LoiTiem` ở lời gọi `_luot_trong` đầu tiên có `d1["id"]` = 30 | lượt 10, 20 = BẰNG bản ghi tương ứng trong `N_c`; 30, 40 = `TOI_THIEU(x, G)`; S1 `G` (không phải `het_tai_nguyen_danh_gia`); `goi_sau_no(_luot_trong)` = 0; `luoi_an_toan.dung_lai` `giu_luot` | 1 | `x0_khung_rong` ⇒ khung; `x0_luoi_goi_luot_trong` ⇒ bộ đếm; `x0_ma_can` (lượt chưa đánh giá mang `het_tai_nguyen_danh_gia`) ⇒ `ma` lượt 30 |
| O7-t1 `n2_nem_dung_lai_t1` | F4a · gốc như O1a; `LoiTiem2` ở tầng 1 | `khung` `{}`; `luoi_an_toan` `{"ma_goc": G, "dung_lai": "dung_lai_nem:" + cls(LoiTiem2)}`; `ma_chi_tiet` `G`; S1; `ghi` như `N_a`; 2 PATCH, 1 POST | 1 | `l9_go_khoi_bat` ⇒ `LoiTiem2` lan, ca bắt hẹp ⇒ ĐỎ đúng tên; `l9_tron_ma_goc` (`ma_chi_tiet` mang `LoiTiem2`) ⇒ `ma_chi_tiet`; `l9_chay_tang_sau` (tầng sau vẫn chạy) ⇒ khung khác `{}` |
| O7-t2 `n2_nem_dung_lai_t2` | F4a · gốc như O1a; `LoiTiem2` ở tầng 2 | `khung` = P `{"gop": "khong_do_duoc", "luot": []}`, F `{"gop": "khong_do_duoc", "luot": [N_a(10), N_a(20)]}`; `dung_lai` `"giu_mot_phan:2:" + cls(LoiTiem2)` | 1 | `l9_sai_tang` ⇒ `dung_lai`; `l9_tang_khong_nguyen_tu` (tầng 2 để lại lượt đã thêm trước khi nổ; tiêm `LoiTiem2` sau khi tầng 2 đã thêm lượt 30) ⇒ khung P |
| O7-t3 `n2_nem_dung_lai_t3` | F4a · gốc như O3b; `LoiTiem2` ở tầng 3 | `khung` = P `{"gop": "khong_do_duoc", "luot": [N_a(30), N_a(40)]}`, F `{"gop": "khong_do_duoc", "luot": [N_a(10), N_a(20)]}`; `dung_lai` `"giu_mot_phan:3:" + cls(LoiTiem2)` (đối chứng O3b: P `dat`) | 1 | `l9_sai_tang` ⇒ `dung_lai`; `l9_tang3_mot_phan` (giữ gộp P dù tầng 3 nổ) ⇒ gộp P |
| O8a `n2_nem_dung_lai_ghi_loi` | như O7-t2, cộng POST comments trả 403 (`g.loi`) | như O7-t2; `ghi.W5` `chua_xac_nhan` | 3 | `l9_nuot_loi_ghi` ⇒ rc 1 |
| O8b `n2_nem_d14` | F4a · gốc như O1a, cộng đồng hồ giả nhảy qua hạn pha đánh giá để `d99` bật | `ma_ly_do` = `ma_chi_tiet` = `het_ngan_sach_danh_gia`; `khung` = khung của O1a; `luoi_an_toan` `{"ma_goc": G, "dung_lai": "giu_luot"}`; `sha_audit` null | 1 | `l9_d14_xoa_khung` ⇒ khung; `l9_d14_mat_ma_goc` ⇒ `luoi_an_toan.ma_goc` |
| O9-ht `n2_nem_sau_dg_hoan_tat` | F4a · `LoiTiem` sau khi `_danh_gia` trả và trước `c.pha_dg = False` (executor chọn, khai) | S (`khong_do_duoc`, `hoan_tat_nem`); `ma_chi_tiet` `"hoan_tat_nem:" + cls(LoiTiem)`; `sha_audit` null; `dong_den` `2026-11-28…`; `nghia_vu` `[]`; `khung` = `N_a.khung`; `luoi_sau_danh_gia` `"hoan_tat:" + cls(LoiTiem)`; `ghi` `{"W0": "vang"}`; `sha_master`, `so_sanh`, `cau_master`, `thong_bao_hoan`, `su_kien` = `khong_do_duoc`; `nhip_tim_truoc`, `kenh_giao_tin` như `N_a`; I/O sau nổ = 0 | 3 | `x_go_chot_ngoai` ⇒ lan, ĐỎ đúng tên; `x_hoan_tat_giu_fresh` ⇒ S, `sha_audit`; `x_nuot_ma3` ⇒ rc 1 |
| O9-tt `n2_nem_sau_dg_thong_tin` | F4a · `LoiTiem` ở lời gọi `_buoc_ghi` đầu tiên sau `c.pha_dg = False` (D8) | S, `sha_audit` `e`×40, `dong_den` `2026-12-05…`, `nghia_vu`, `khung` = `N_a`; `luoi_sau_danh_gia` `"thong_tin:" + cls(LoiTiem)`; `ghi` `{"W0": "vang"}`; `sha_master`, `so_sanh`, `cau_master`, `thong_bao_hoan`, `su_kien` = `khong_do_duoc`; I/O sau nổ = 0 | 3 | `x_doi_S` (ép S1 ở chặng này) ⇒ S; `x_ghi_rong` ⇒ `ghi` `{}` |
| O9-cb `n2_nem_sau_dg_chuan_bi_ghi` | F4a · `LoiTiem` ở lời gọi `cau_master` | như O9-tt nhưng `sha_master`, `so_sanh` = giá trị của `N_a`; `luoi_sau_danh_gia` `"chuan_bi_ghi:" + …`; `cau_master`, `thong_bao_hoan`, `su_kien` = `khong_do_duoc`; `ghi` `{"W0": "vang"}` | 3 | `x_bia_cau` ⇒ `cau_master` |
| O9-w2 `n2_nem_sau_dg_ghi_w2` | F4a · `LoiTiem` sau khi PATCH thứ nhất đã tới transport giả (server đã đổi thân Issue), trước khi `ghi["W2"]` được ghi nhận | `luoi_sau_danh_gia` `"ghi:" + …`; `ghi` `{"W0": "vang", "W2": "khong_biet"}`; thân Issue trên server giả = thân đã PATCH; nhật ký có đúng 1 PATCH và I/O sau nổ = 0; `thong_bao_hoan` = `N_a` (null); `su_kien` `khong_do_duoc`; S, `khung` = `N_a` | 3 | `x_gia_chua_gui` (W2 `chua_gui`) ⇒ `ghi.W2`; `x_bo_buoc_do` (bỏ khoá W2) ⇒ `ghi`; `x_gui_lai` ⇒ I/O sau nổ ≥ 1 |
| O9-w5 `n2_nem_sau_dg_ghi_w5` | F4a · `LoiTiem` sau khi POST comment đã tới transport giả (server có 1 comment mới), trước khi `ghi["W5"]` được ghi nhận | `ghi` `{"W0": "vang", "W2": "da_gui", "W3": "dat", "W5": "khong_biet"}`; server có đúng 1 comment mới; nhật ký 1 PATCH, 1 POST, I/O sau nổ = 0 | 3 | `x_gia_chua_gui` ⇒ `ghi.W5`; `x_gui_lai` ⇒ POST thứ 2 |
| O9-w7 `n2_nem_sau_dg_ghi_w7` | F4a · `LoiTiem` sau khi PATCH thứ hai đã tới transport giả, trước khi `ghi["W7"]` được ghi nhận | `ghi` `{"W0": "vang", "W2": "da_gui", "W3": "dat", "W5": "da_gui", "W6": "dat", "W7": "khong_biet"}`; nhật ký 2 PATCH, 1 POST, I/O sau nổ = 0 | 3 | `x_gia_chua_gui` ⇒ `ghi.W7`; `x_ghi_rong` ⇒ `ghi` |
| O9-bc `n2_nem_sau_dg_bao_cao` | F4a · `LoiTiem` trong lúc dựng `bc` (executor chọn lời gọi, khai) | báo cáo = `N_a` cộng đúng một khoá `luoi_sau_danh_gia` `"bao_cao:" + cls(LoiTiem)`; không khoá nào khác đổi | 3 | `x_bao_cao_toi_gian` ⇒ khoá vắng |
| O10a `n2_xuat_nem_kieu` | `main` với `chay` thay bằng hàm trả `(m, B)`, B = `N_a` với `thong_bao_hoan` = `object()`; bốn ca m ∈ {0, 1, 2, 3} | stdout ĐÚNG 1 dòng; `json.loads` của nó = `N_a` với `thong_bao_hoan` = `{"khong_bieu_dien": "builtins.object"}` cộng `xuat_nem` `{"ma": "xuat_nem:builtins.TypeError", "duong": ["/thong_bao_hoan"]}` | m=0→1, 1→1, 2→2, 3→3 | `x6_go_khoi_bat` ⇒ 0 dòng; `x6_ma_0` ⇒ rc 0 khi m=0; `x6_nuot_ma3` ⇒ rc 1 khi m=3; `x6_toi_thieu_ngay` (nhảy thẳng mức 3) ⇒ mất `khung`/`ghi`; `x6_bo_duong` ⇒ `xuat_nem.duong` |
| O10b `n2_xuat_nem_vong` | như O10a, m = 0, B = `N_a` với `su_kien["dang_cho"]` trỏ lại chính `su_kien` | 1 dòng; = `N_a` với `su_kien.dang_cho` = `{"khong_bieu_dien": "vong_lap"}`; `xuat_nem` `{"ma": "xuat_nem:builtins.ValueError", "duong": ["/su_kien/dang_cho"]}` | 1 | `x6_vong_bo_ca_nhanh` (thay cả `su_kien`) ⇒ `su_kien.da_giao` |
| O10c `n2_xuat_nem_khoa` | như O10a, m = 0, B = `N_a` với `ghi[7] = "x"` (khoá int trộn str, `sort_keys` ném) | 1 dòng; `ghi` = `ghi` của `N_a` cộng `"khoa_khong_bieu_dien:7": "x"` (7 = vị trí của khoá trong thứ tự lặp của dict `ghi`, đứng sau bảy khoá W); `xuat_nem.ma` `"xuat_nem:builtins.TypeError"`, `duong` `["/ghi/khoa_khong_bieu_dien:7"]` | 1 | `x6_bo_khoa` (xoá mục) ⇒ `ghi` |
| O10d `n2_xuat_nem_dung_lai` | như O10a, m = 3, cộng `LoiTiem2` ở bộ làm sạch | 1 dòng = ĐÚNG object `{"schema": "b2_bao_cao.v1", "ma_thoat_goc": 3, "trang_thai", "ma_ly_do", "ma_chi_tiet", "sha_audit", "dong_den", "ghi" (giá trị của N_a), "xuat_nem": {"ma": "xuat_nem:builtins.TypeError", "dung_lai": "dung_lai_nem:" + cls(LoiTiem2), "bo": ["F", "P", "T", "cau_master", "dong_den_truoc", "kenh_giao_tin", "khung", "nghia_vu", "nhip_tim_truoc", "sha_master", "so_sanh", "su_kien", "thong_bao_hoan"]}}` (13 khoá còn lại của 20 khoá `N_a`) | 3 | `x6_muc3_bo_ghi` ⇒ `ghi`; `x6_muc3_ma_1` ⇒ rc 1 |
| O10e `n2_xuat_thuong` | `main` với `chay` trả `(m, N_a)`, m ∈ {0, 1, 3} | 1 dòng = `json.dumps(N_a, ensure_ascii=True, sort_keys=True)` từng byte; không khoá `xuat_nem` | m | `x6_luon_lam_sach` ⇒ khoá `xuat_nem` có mặt hoặc byte lệch |
| O11a `n2_nem_truoc_e_t4` | F4a · `LoiTiem` ở `t4_hop_dong` | `khung` `{}`; `luoi_an_toan` `{"ma_goc": G, "dung_lai": "giu_luot"}`; S1 `G`; `ghi` như `N_a`; 2 PATCH, 1 POST | 1 | `c1_bia_luot_tu_d1` (dựng lượt từ D1 chưa chấp nhận) ⇒ khung |
| O11b `n2_nem_truoc_e_d1` | F4a · `LoiTiem` ở lời gọi `_liet_ke` đầu tiên khi `c.pha_dg` là True | như O11a | 1 | `c1_bia_luot_tu_d1` |
| O12 `n2_doi_chung_c2_c3` | (a) F4a-cạn không tiêm; (b) F4a với `d99` bật, không tiêm | (a) báo cáo BẰNG `N_c` từng byte, không khoá mới; (b) `khung` = `N_a.khung`, `ma_chi_tiet` `het_ngan_sach_danh_gia`, không khoá mới; mọi ca `n2_can_tn_*` và đột biến `rv4_*`, `f04_*` vẫn đạt và bị giết như base | (a) 1; (b) 1 | `moi_luon_ghi_luoi` ⇒ khoá `luoi_an_toan` xuất hiện |
| O13 `n2_khoa_moi_vang` | `N_a`; một ca S1 không qua lưới (`qua_nhieu_khung_can_soat`); nhịp tim trong cả hai PATCH của O1a | tập khoá của `N_a` = ĐÚNG 20 khoá ở mục Fixture; ca S1 thường không có `luoi_an_toan`, `luoi_sau_danh_gia`, `xuat_nem`; thân nhịp tim không có ba khoá ấy (`kiem_nhip_tim` vẫn từ chối khoá lạ) | 0 / 1 | `moi_luon_ghi_luoi` ⇒ khoá thừa; `nhip_mang_luoi` ⇒ nhịp tim |
| O14 RV5-F01 (mục tiêu 7) | ca đích của `rv5_khong_danh_gia_thanh_khong_dat` | phép so chính xác tại 927 và mọi chỗ cùng dạng | — | `rv5_khong_danh_gia_thanh_khong_dat` chết đúng ca đích. Trên base đột biến này SỐNG (`reviews/luot-1` `probe_oracles.py`: 0 → 0) |

Đột biến cùng tên ở nhiều hàng là MỘT đột biến; nó phải làm ĐỎ mọi hàng ghi tên nó. Một đột biến không làm đổi quan sát ghi ở cột phải trên ca đích là đột biến SAI, không được tính.

### Cổng và hồ sơ

| # | tiêu chí | phép đo làm nó ĐỎ |
|---|---|---|
| 15 | **Bộ test**: `python3 ops/canh_tuoi_audit_test.py` rc 0; bốn dòng cuối khớp `MOI` đọc từ `.claude/dev/ci_dang_ky_test.py` của base, số bằng nhau. Handoff có DANH MỤC đột biến mới (tên, ca đích, trường đổi) và xác nhận MỌI đột biến cũ (293 tên trên `695916e`, đo `2026-12-03T01:30:09Z`) vẫn có mặt và bị giết. Không dùng tổng số làm bằng chứng phân biệt | đột biến nào sống hay chết sai tên ⇒ `DOT BIEN` lệch ⇒ ĐỎ |
| 16 | `python3 .claude/dev/ci_dang_ky_test.py` trên H: rc 0, `PHẢN CHỨNG: N/N`, hai số bằng nhau | rc ≠ 0 hay N lệch |
| 17 | Ruff F (`python3 -m ruff check --select F`, 0.15.15) trên hai tệp: số finding tại H − số tại base = 0 | delta ≠ 0 |
| 18 | `git diff --name-only <base> <H>` ĐÚNG hai đường dẫn của write set; `git diff --numstat` ≤ 450 dòng thêm (trần mặc định `sensitive`, ADR-0053); 0 chuỗi đánh dấu bỏ-qua-CI trong hai tệp và trong từng commit message | thêm tệp ⇒ ĐỎ; vượt 450 ⇒ DỪNG trước review (`luat_dung`) |
| 19 | **M9**: `kiem-merge` K7 đạt bằng một lượt `ci-dot-bien-du.yml` `success` trên H, hoặc dòng `full_mutant_audit: <H> mien` của chủ kho | K7 THIẾU |
| 20 | **M3**: đọc diff theo đủ ba bước ADR-0060 M3, gồm dòng sửa và từ khoá (`subprocess`, `encoding=`…). `unknown` ⇒ reviewer chốt kèm lý do | K6 THIẾU |
| 21 | **`kiem-merge` khai ĐỦ đầu vào**: `--p3-offline` cho MỌI P3 còn mở; biên nhận ghi đủ lệnh. M1 xét TOÀN BỘ P0–P2, không suy từ rc của K5 | thiếu `--p3-offline` mà vẫn ghi đạt ⇒ lệch |

**Thước đo chuỗi (L6):** mọi giá trị trong bảng oracle so `==` trên giá trị JSON; `G`, `cls(·)` tính lúc chạy từ chính lớp ngoại lệ. Tiêu chí 15 dùng regex `MOI` đã có, reviewer lượt 1 đã thử dương và âm. Vế (b) nối dòng và vế (d) chữ/số không áp dụng, vì đối tượng là giá trị JSON và dòng đếm của bộ test.

## Kích thước

Ước lượng, SUY chứ chưa đo: mã +110–170 dòng, test +330–450 dòng (r3 có 37 ca và ~60 đột biến). Tham chiếu: bản vá RV4-F01 cùng lớp là +16/−5 và +30.

Có KHẢ NĂNG vượt trần mặc định `sensitive` (6 tệp / 450 dòng thêm, ADR-0053). Chỉ khi kích thước ĐO THẬT trên head dở vượt 450 mới DỪNG trước review và xin `nang_tran` (**E2**), kèm numstat thật và phần việc còn lại (r133).

## Ngân sách

| trục | đơn vị đếm | giới hạn | đã dùng | nguồn thẩm quyền |
|---|---|---|---|---|
| soạn đặc tả | revision | 3 | 3 (r1, r2, r3) | Mission r133 ("tác giả 3") |
| review đặc tả Codex | lượt review | 3, ĐIỂM DỪNG cứng | 2 | r132 dòng 28 ("review đặc tả 2"), r133 ("review đặc tả 3, ĐIỂM DỪNG") |
| lời gọi Codex mỗi PR | lời gọi `codex exec` hay connector | theo bảng ADR-0055 (dòng khai ở đầu tệp) | 0 | ADR-0055 |
| executor | lượt executor (attempt) | 3 | 0 | r132 dòng 28 |
| review mã Codex | lượt review | 3 | 0 | r132 dòng 28 |
| connector | lời gọi `@codex review` | 2 | 0 | r132 dòng 28 |
| CI PR Ubuntu | lượt run | 3; chạy lại 1 | 0 | r132 dòng 28 |
| full_m9 | lượt `ci-dot-bien-du.yml` | 1 | 0 | r132 dòng 28; ADR-0060 M9 |
| Windows | lượt | r132 ghi "Windows theo M3"; nguồn cấp lượt Windows local (Mission r96) chỉ cấp cho B3 | 0 | r132 dòng 28; r96 `windows_local_runs` |

Mọi dòng là điểm dừng: chạm giới hạn ⇒ dừng. Về Windows: nếu M3 của H đòi Windows thì cần một lượt được cấp cho #1561 hoặc dòng miễn của chủ kho đúng H (**E2**); packet này không tự dùng lượt của B3.

## Quy trình

Theo ADR-0060:
- M5: push MỘT lần chính sau khi review offline approve;
- M6: PR ở draft; gọi connector bằng `@codex review` khi còn draft; không bỏ draft hay nói "sẵn sàng merge" khi chưa đủ điều kiện;
- M12: audit đúng head trước push, qua Issue giữ chỗ;
- M8: sổ hoàn tất đăng trên #1561. Hồ sơ land đi làn lưu trữ hằng tuần, không mở PR riêng, không review bằng model.

Executor commit cục bộ, KHÔNG push. Lệnh `claude -p` của executor chạy với (r133):
- `--permission-mode acceptEdits`;
- `--allowedTools` hẹp;
- `--disallowedTools "Bash(git push:*),Bash(gh:*),Bash(curl:*),Bash(git remote:*),Bash(git reset:*),Bash(git checkout:*),Bash(git branch -D:*)"`;
- chỉ trust worktree của packet;
- đường xác thực (api hay subscription) ghi vào handoff.

Executor và reviewer đọc `.claude/skills/work-packet/SKILL.md` hay `.claude/skills/cross-review/SKILL.md`, cùng `docs/PROTOCOL_DA_PHIEN.md` §7/§8/§8.3/§12 và ADR-0060/0062/0063, TRƯỚC khi làm.

Theo §8.3 và M2:
- executor tự liệt kê mọi đường của lớp trước khi vá, đóng bằng thay đổi chung, mỗi đường một ca và một đột biến riêng (bảng oracle là SÀN, không phải trần);
- reviewer quét toàn lớp, không lấy bảng đường hay bảng oracle làm trần.

## luat_dung

- `docs/PROTOCOL_DA_PHIEN.md` §12: cùng một hình dạng lỗi lặp 3 lần ⇒ dừng vá, tự xét lại cách làm và ghi `xet_lai_cach_lam`. Chỉ hỏi chủ kho khi điều kiện E thật sự xảy ra: cần chủ kho chọn hướng vì không còn phương án có phép đo (**E1**), hoặc bằng chứng mâu thuẫn quyết định chủ kho (**E3**). Số lần lặp tự nó không phải điều kiện hỏi.
- ADR-0053: kích thước đo thật vượt trần ⇒ dừng trước review. `nang_tran` ⇒ **E2**.
- Chạm một giới hạn ở bảng Ngân sách ⇒ dừng. Xin thêm ⇒ **E2**, mang mức đã dùng, còn thiếu bao nhiêu, để làm gì.
- Nền đo lại trên base lệch mục Fixture ⇒ executor dừng, không vá, báo phiên điều phối. Phiên điều phối xét theo §12; chỉ thành **E3** nếu chứng minh được mâu thuẫn với quyết định chủ kho.
- ADR-0060 M1: P0–P2 mở ⇒ không merge. P3 mở ⇒ đóng có bằng chứng, hoặc chủ kho miễn bằng comment có dòng `mien_p3:` (**E2**: quyền miễn thuộc chủ kho).
- ADR-0060 M9: không có lượt `ci-dot-bien-du.yml` xanh trên H trong trần ⇒ xin dòng miễn `full_mutant_audit` ⇒ **E2**.
- Bằng chứng mâu thuẫn quyết định chủ kho (ví dụ không thể giữ bằng chứng mà vẫn fail-closed) ⇒ **E3**.

## pham_vi_e

Không chạm E4, không chạm E5. Không hành động ra ngoài kho, không đổi thẩm quyền, không sửa cổng lease hay merge.

## hinh_dang_ke_thua

Chép từ các biên nhận:
- wp1494: `src-reviews/luot-1..5`, đính chính M8 7196507884;
- wp1561 `reviews/luot-1`, `reviews/luot-2`.

| lớp | số lần | trạng thái |
|---|---|---|
| `evaluation-report-evidence-dropped` | 2 ở mã wp1494 (RV4-F01, OOS-01); 2 ở đặc tả wp1561 (SP1-F01, SP2-F02) | r3: X6 ba mức giữ bằng chứng (mục tiêu 6), tầng nguyên tử (Q7), `luoi_an_toan.ma_goc` (Q8), `ghi` với `khong_biet` (mục tiêu 5) |
| `mutant-oracles-non-discriminating` | 4 ở wp1494 (F03 lượt 1, F03 lượt 2, RV3-F03, RV5-F01); 2 ở đặc tả wp1561 (SP1-F02, SP2-F01) | ĐÃ ≥ 3 ⇒ §12 đã kích hoạt; r3 đổi cách tiếp cận, xem `xet_lai_cach_lam` |
| `report-contract-inconsistent` | 2 (SP1-F03, SP2-F03) | r3: `TOI_THIEU` ghi rõ T4; mỗi ca một giá trị kỳ vọng |
| `precedent-over-rule` | 2 ở wp1494 (điều phối); 1 ở wp1561 r1 (SP1-F04); 1 ở r2 do tác giả tự ghi: đọc "review đặc tả 2" thành mức dành trước (r133) | r3: bảng ngân sách chép đúng r132/r133, mọi dòng là điểm dừng |
| `ad-hoc-owner-checkpoint` | 2 (SP1-F05, SP2-F05) | r3: xoá "lặp ⇒ E1"; `luat_dung` §12 chỉ hỏi khi điều kiện E xảy ra |
| `measured-claims-not-reproducible` | 2 (SP1-F06, SP2-F04, cả hai P3) | r3: nền fixture đo bằng script lưu trong nhánh, có giờ và băm; phạm vi Windows chép đúng nguồn; đơn vị ca/đột biến socket sửa |
| `gate-input-under-declared` (điều phối) | 2 ở wp1494 | tiêu chí 21 |
| `bounded-evaluation-order-dependent` | 3 ở wp1494 | không thuộc phạm vi; chốt ngoài và lưới không thêm I/O (O9: I/O sau nổ = 0) |

## xet_lai_cach_lam

§12 kích hoạt cho `mutant-oracles-non-discriminating` (6 lần trong chuỗi). Cách làm ở r1/r2: tiêu chí văn xuôi ("BẰNG bản ghi chuẩn", "≥ 1", "mỗi phép con chưa chạy là `khong_danh_gia`") và fixture được mô tả bằng điều kiện ("≥ 4 lượt, ≥ 2 khung…"). Hình dạng lỗi chung: tác giả viết điều kiện mà KHÔNG đo nền, nên điều kiện tự mâu thuẫn (F4 không thể fresh) hoặc để hở một chiều (≥ 1 nuốt mã 3; "mọi phép con" đụng T4).

Cách làm mới (r3, chủ kho chọn ở r133):
1. Fixture được dựng thật và đo trên base trước khi viết kỳ vọng; script và đầu ra lưu trong nhánh (`do-nen-r3/`).
2. Mỗi ca là một hàng với giá trị kỳ vọng ĐÓNG (hằng số đã đo, hoặc hàm ký hiệu định nghĩa một lần ở Quy ước), mã thoát `==`.
3. Mỗi đột biến ghi TRƯỜNG nào trong kỳ vọng phân biệt nó; đột biến không đổi trường ấy là đột biến sai.
4. Executor đo lại nền trên base TRƯỚC khi vá; lệch thì dừng thay vì "chỉnh cho khớp".

Phương án đã thử và bỏ: r1 (tiêu chí theo sự có mặt), r2 (bản ghi chuẩn nhưng fixture chưa đo). Nếu lượt 3 còn tìm ra biểu hiện của lớp này thì phương án viết đặc tả đã cạn trong ngân sách: dừng theo điểm dừng của bảng Ngân sách.

## Đối chiếu SP1/SP2 → r3 (§8.3)

Cột "khai của tác giả" là LỜI KHAI; nhãn `ĐÃ VÁ THẬT` · `VÁ HỜ` · `CHƯA VÁ` · `VÁ SINH LỖI MỚI` do reviewer lượt 3 quyết bằng phép đo.

| finding | lớp | trạng thái sau lượt 2 | sửa ở r3 | khai của tác giả |
|---|---|---|---|---|
| SP1-F01 | `evaluation-report-evidence-dropped` | VÁ HỜ (X6) | X6 ba mức, chỉ mức 3 là ngoại lệ có khai, §6 khai đủ ba ngoại lệ; Q7, Q8; `ghi` có `khong_biet` | vá cả lớp |
| SP1-F02 | `mutant-oracles-non-discriminating` | VÁ SINH LỖI MỚI | bảng oracle, F4a/F4b đo trên base | vá cả lớp |
| SP1-F03 | `report-contract-inconsistent` | VÁ SINH LỖI MỚI | `TOI_THIEU` định nghĩa T4 một lần | vá |
| SP1-F04 | `precedent-over-rule` | ĐÃ SỬA ĐÚNG LỚP | giữ; con trỏ RV5 nay là mục tiêu 7 | giữ |
| SP1-F05 | `ad-hoc-owner-checkpoint` | VÁ SINH LỖI MỚI | xoá "lặp ⇒ E1"; ngân sách chép r132/r133 | vá |
| SP1-F06 | `measured-claims-not-reproducible` | VÁ SINH LỖI MỚI | xem SP2-F04 | vá |
| SP2-F01 | `mutant-oracles-non-discriminating` | mở | F4a (fresh đo được) tách F4b; TC9 → O9 bảy ca có `ghi`, S, I/O, `khong_biet` trước/sau gửi; TC10 → O10 mã chính xác theo m; C10 ở lượt 20 đã xong trước tiêm; O5 có biên sau T7 và so toàn dict gồm metadata; O7 dùng hai lớp ngoại lệ, có lượt đã xong; O3b có gộp khác KDD | vá |
| SP2-F02 | `evaluation-report-evidence-dropped` | mở | mục tiêu 6, O10a–e | vá |
| SP2-F03 | `report-contract-inconsistent` | mở | mục tiêu 1 và `TOI_THIEU`: sáu phép KDG, T4 `["dat","dat"]`; đột biến `t4_khong_danh_gia` | vá |
| SP2-F04 | `measured-claims-not-reproducible` (P3) | mở | Windows chép đúng r132 và r96; `chua_do_duoc` ghi 1 ca + 4 đột biến; con trỏ mục tiêu 7 | vá |
| SP2-F05 | `ad-hoc-owner-checkpoint` | mở | xoá câu; `luat_dung` §12 | vá |

## Thay đổi r2 → r3

| chỗ | đổi |
|---|---|
| nghiệm thu | tiêu chí 1–14 văn xuôi → BẢNG ORACLE O1–O14 (37 ca); fixture F4a/F4b đo trên base, lưu `do-nen-r3/` |
| mục tiêu 1, 2 | `TOI_THIEU`, `DANG`; thời điểm ghi từng trường |
| mục tiêu 3, 4 | `luoi_an_toan` thành object (Q8); tầng nguyên tử, theo thứ tự (Q7) |
| mục tiêu 5 | luật điền trường của chốt ngoài; `khong_biet` cho bước mở; ranh giới chặng ở O9 |
| mục tiêu 6 | X6 ba mức, mã `max(m, 1)` đo cho từng m |
| bảng thay thế | thêm hàng chốt ngoài; §5 khung rỗng chưa gộp; §6 đủ ba ngoại lệ; §9 X6 |
| ngân sách | chép r132/r133, mọi dòng là điểm dừng; Windows |
| `hinh_dang_ke_thua`, `luat_dung` | xoá "lặp ⇒ E1"; thêm `xet_lai_cach_lam` |

## chua_do_duoc

- Hành vi trên GitHub thật của lưới và chốt ngoài: chỉ chạy khi có lỗi lập trình, không tiêm được lên lượt `schedule` thật. Nghiệm thu chỉ trên transport giả.
- Lỗi I/O của chính thiết bị stdout trong `main` (X6, phần thiết bị).
- Kích thước là ước lượng.
- `tran` của F4a-cạn và nền `N_c`: executor đo.
- Windows: xem Ngân sách.
- Ca socket thật của wp1494: 1 ca nền `n16_socket_that` và 4 đột biến phụ thuộc `f02_nen_*`. Không đo được trong sandbox reviewer (lượt 2: suite 480/481 ca, 289/293 đột biến vì `PermissionError`). Không cấp tín dụng cho chúng.

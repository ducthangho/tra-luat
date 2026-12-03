VERDICT: approve

reviewed_spec_sha256: `5d8afb45d77a75a456287685d9ec3c8434187ba99135f6b649b624033b4c4eae`
reviewed_commit: `2148ba98d420b75b3b20d349307313f9d8451ae0`
product_base: `f40e2f4885c5f3425504470fcc3355bb1be33ca4`
review_round: 5/5, ĐIỂM DỪNG cứng. Reviewer Claude, phiên chỉ đọc, khác họ model với tác giả (Codex).

**Kết luận:** lõi OOS-01 không còn finding P0–P2, nên tôi approve. Còn mở 2 finding P3. Theo ADR-0060 M1, trước merge phải đóng chúng có bằng chứng, hoặc chủ kho ghi dòng `mien_p3:` (E2). Tôi approve đặc tả, không xác nhận hiện thực H, vì H chưa có. Lượt này không tự cấp lượt 6.

## Finding

| id | sev | slug lớp | vị trí SPEC | mô tả | bằng chứng chạy được | gợi ý sửa |
|---|---|---|---|---|---|---|
| SP5-F01 | P3 | `measured-claims-not-reproducible` | 402 (“mọi script kết thúc rc 0”), 405, 16; 151; 78 | Có ba lời khai không tái lập hoặc không khớp phép đo. **(a)** `do_nguon.py:17,26` ghim `assert head == "df4120a…"`. Trên commit được review (2148ba9) script này thoát rc 1, nên SPEC:402 “mọi script rc 0” và hướng dẫn chạy lại ở SPEC:405 không tái lập được. `HEAD_spec_matches_r4=true` cũng chỉ đúng trước commit. **(b)** SPEC:151 viết “bộ đếm không phụ thuộc callback tiêm lỗi”. Thực tế profile chỉ đếm khi `fired` là True (`do_r5.py:139`), mà cờ này do trace bật (`do_r5.py:164`). Sự phụ thuộc này cần có để xác định mốc “sau lỗi”, nhưng câu khai thì sai. **(c)** SPEC:78 viết “ở O8b lớp ngoại lệ gốc KHÔNG còn trong báo cáo”. Hợp đồng r5 lại giữ G ở các lượt 30 và 40 của O8b. | (a) Chạy `do_nguon.py src` trên bản sao: `AssertionError` ở dòng 26, rc 1. Sửa ROOT_HEAD thành 2148ba9 thì rc 0, và `nguon.json` chỉ khác `HEAD`/`tree`/`HEAD_spec_matches_r4` (True→False). (c) Đọc `r5.json:expected_contracts.O8b` cho `ma_chi_tiet=het_ngan_sach_danh_gia`, còn các lượt `[(30,'danh_gia_nem:…LoiTiem'),(40,'danh_gia_nem:…LoiTiem'),(10,'dat'),(20,'dat')]`. | Nhận HEAD qua tham số, hoặc chỉ kiểm r4 bằng blob. Viết lại 151 thành “chỉ dùng mốc ném, không dùng kết quả tiêm”. Viết lại 78 thành “mất ở trường mức đỉnh; còn ở lượt TOI_THIEU/DANG nếu có”. |
| SP5-F02 | P3 | `report-contract-inconsistent` | §4 hàng 40; mục tiêu 1 (113–114); L2/X0 (53, 57); C2 (61) | Tổ hợp C2 rồi L2: cạn tổng xảy ra, phần dựng bù 725–727 chạy xong, sau đó `_gop` nổ (L2 thuộc lõi). Lúc nổ, `luot` đã có bản ghi dựng bù với `ma=het_tai_nguyen_danh_gia`. SPEC không nói lưới coi bản ghi ấy là “lượt chưa đánh giá” (cho `TOI_THIEU(x,G)`) hay là bản ghi đã có trong tiến độ (giữ `het_tai_nguyen…`). Hiện thực lấy `luot` làm tiến độ sẽ ra kết quả khác hiện thực chỉ ghi kết quả của `_phan_luot`, và không fixture nào ghim điểm này. Cả hai đều fail-closed S1; chỉ trường `ma` của lượt chưa đánh giá là khác. | Probe trên base: dùng fixture của `n2_can_tn_chua_danh_gia`, tiêm `LoiTiem` khi vào `_gop` lần 1. Snapshot: `{"luot":{"10":["khong_do_duoc","het_tai_nguyen_danh_gia",1],"20":["khong_do_duoc","het_tai_nguyen_danh_gia",null]},"E":[10,20],"can_tn":true}`. Base trả rc 1, S1 G, `khung {}`. | Nói rõ: bản ghi do 725–727 dựng là “chưa đánh giá”, nên ra `TOI_THIEU(x,G)` (hoặc ngược lại). Thêm một ca hay một dòng đối chứng C2+L2. |

Tôi không đưa thêm finding nào ở P0–P2. Với cả 26 hàng, tôi tự dựng lại kỳ vọng `khung` từ chữ trong SPEC (TOI_THIEU, DANG, §5) và so với `r5.json:expected_contracts`: khớp 26/26.

## BẢNG ĐỐI CHIẾU (§8.3)

| finding | nhãn lượt 4 | nhãn lượt 5 | phép đo |
|---|---|---|---|
| **SP4-F01** (P2) | mở | **ĐÃ VÁ THẬT** | (a) Có 12 cửa đếm Q3. 11 wrapper gọi lại thật trên base rồi bỏ kết quả: `report_equal`, cửa đích >0, chứng nhân 0→3. Riêng `_gop` chỉ có cặp phát lại ở O3a (xem mục KHÔNG ĐO ĐƯỢC). (b) Điểm 766 bắn thật (`fired`, `matches=1`). Trên F4b, `kq.nghia_vu=[11-21 vang]`; trên F4a, `sha_audit=e×40`. Mutant `l3_giu_nghia_vu_muon` và `l3_giu_sha_muon` đổi đúng trường. (c) O3c gọi `viet` từ dòng 732: `gop={P:dat}`, `kq.khung={}`. Mutant `l2_chi_chup_khung` đổi P sang KDD. Câu khai “không có điểm tiêm” đã được rút (SPEC:246). |
| **SP4-F02** (P2) | mở | **ĐÃ VÁ THẬT** | (a) DANG lấy `a` đã ghi. O5-at0 có snapshot `ra.run_attempt=None`, O5-at2 có `2`; cả hai k=T1, và mỗi bên có mutant phân biệt riêng. (b) Ngoại lệ §4 được khai ở SPEC:35 và 40. `controls.O5do_section4` cho REST `completed`, luật cũ `[khong_dat,bien_nhan_vang]`, còn r5 cho `[KDD,G]`. (c) O8a đo được rc 3, 1 PATCH, 1 POST, `ghi` có đúng 4 khoá và không đọc lại comment. Các ca còn lại đo writer theo từng điểm tiêm (assert ở `do_r5.py:203–205`). Cùng lớp còn SP5-F02 (P3), nhưng biểu hiện này đã có từ trước, không do bản vá sinh ra. |
| **SP4-F03** (P3) | mở | **VÁ SINH LỖI MỚI** | Đếm hàm, tên và cặp đã đúng: 26 + 6 = 32 hàm, 28 đơn vị, 69/50, 81/60, O14 nằm trong C2. O2b bắn thật (caller 764, rc 1, watermark P). Mỗi cặp chạy lại điểm tiêm base và có snapshot. Nhưng script mới `do_nguon.py` không tái lập được trên commit đang review, nên sinh ra SP5-F01. |
| SP1-F01 | VÁ HỜ | ĐÃ VÁ THẬT (phần lõi) · phần X0–X6, T6/T7: TÁCH ĐÚNG | Biên attempt và các phép kiểm SP4-F01 đã đóng. |
| SP1-F02 | VÁ HỜ | ĐÃ VÁ THẬT | Như SP4-F01. |
| SP1-F03 | VÁ HỜ | ĐÃ VÁ THẬT | Như SP4-F02. Lớp vẫn mở ở mức P3 do SP5-F02. |
| SP1-F04 | ĐÃ VÁ THẬT | giữ | RV5 cũ: ca cũ 0→0 (sống); chứng nhân so chính xác 0→3. |
| SP1-F05 | ĐÃ VÁ THẬT | giữ | — |
| SP1-F06 | VÁ SINH LỖI MỚI | ĐÃ VÁ THẬT | Lời khai riêng của finding này đã được sửa. Lớp còn SP5-F01. |
| SP2-F01 | VÁ HỜ | ĐÃ VÁ THẬT (lõi) · phần X: TÁCH ĐÚNG | Q3, reset muộn, O8a. |
| SP2-F02 | TÁCH ĐÚNG | giữ | — |
| SP2-F03 | VÁ HỜ | ĐÃ VÁ THẬT | T4 dat; attempt, §4, writer. |
| SP2-F04 | VÁ SINH LỖI MỚI | ĐÃ VÁ THẬT | Như SP1-F06. |
| SP2-F05 | ĐÃ VÁ THẬT | giữ | — |
| SP3-F01 | VÁ HỜ | ĐÃ VÁ THẬT (lõi) · O5-T7, O7 theo tầng, O10e: TÁCH ĐÚNG | Điểm 766, Q3; O11c và O5-do vẫn bắn. |
| SP3-F02 | TÁCH ĐÚNG | giữ | — |
| SP3-F03 | VÁ HỜ | ĐÃ VÁ THẬT (lõi) · T6/T7 và metadata: TÁCH ĐÚNG | Biên attempt; ngoại lệ §4 cho lượt bị ngắt. |
| SP3-F04 | VÁ SINH LỖI MỚI | ĐÃ VÁ THẬT | 21 + 5 hàm, đếm đúng. |

Không có hàng nào là TÁCH SAI.

## BẢNG LỚP

| slug | biểu hiện (lượt 5) | sev mở cao nhất (lõi) | phép kiểm đóng lớp |
|---|---|---|---|
| `mutant-oracles-non-discriminating` | 8 mục lịch sử; lượt 5 quét 69 cặp và 26 hàng (kể cả cơ chế settrace/setprofile, tiền điều kiện snapshot, giá trị trước ≠ sau). Không có biểu hiện mới. | không còn | Trên H: gốc xanh, mutant đỏ đúng tên. Hiện là `chua_do_duoc`. |
| `report-contract-inconsistent` | Lượt 4 có 3 biểu hiện, đã đóng. Lượt 5 có 1 biểu hiện mới: SP5-F02 (C2 rồi L2). | P3 | Khai rõ “chưa đánh giá” trong tổ hợp C2+L2. |
| `measured-claims-not-reproducible` | 4 finding lịch sử. Lượt 5 có SP5-F01, gồm 3 biểu hiện. | P3 | Tham số hoá HEAD; sửa câu khai ở 151 và 78. |
| `evaluation-report-evidence-dropped` | Quét L1–L4, L9, C1–C3: không có biểu hiện lõi mới. Phần X và T6/T7 vẫn nợ ở successor. | không còn (lõi) | Đo trên H. |
| `precedent-over-rule`, `ad-hoc-owner-checkpoint`, `gate-input-under-declared` | Không có biểu hiện mới. | đóng | — |

Tổng: 2 lớp có finding mới, 4 biểu hiện.

## Đo lại băm và chạy lại script

**Băm:**
- SPEC: `5d8afb45…` ✓.
- Phần SPEC trước mục Bằng chứng r5: `3d640a88…` ✓.
- Cả 11 tệp `do-nen-r5/` khớp đúng bảng băm SPEC:428–438 ✓.
- Commit r5 sửa đúng 12 tệp (SPEC + 11 tệp đo).
- `review-4/VERDICT.md` giống byte bản `reviews/luot-4`.

**Chạy lại** (trên bản sao `/tmp/rv5-fb141229/`, Python 3.13.18):

| script | kết quả | so với bản lưu (bỏ timestamp) |
|---|---|---|
| `do_r5.py src` | rc 0, 54 s | `r5.json` khác 0 trường; `do_r5.out` khác 0 |
| `kiem_spec.py src` | rc 0 | `kiem_spec.json` khác 0 |
| `do_nguon.py src` | **rc 1** (`AssertionError` ở dòng 26) | — |
| `do_nguon.py` đã sửa ROOT_HEAD thành 2148ba9 | rc 0 | chỉ khác `HEAD`, `tree`, `HEAD_spec_matches_r4` |
| `packet_loop.py doctrine-scan` | rc 0 | 12 tệp, 0 chỗ chép doctrine |

**Kiểm lại predicate:** O2b chỉ bắn khi caller là `_danh_gia` và dòng là 764 (`fired=True`, `matches=1`), nên không còn predicate luôn false như r4. Phát lại JSON chỉ đổi đúng trường khai (`vb != va` được assert cho từng cặp). Các con số 69 = 49 + 20, 50 = 34 + 16, 81, 60, 22 + 2 + 2, registry 293, 481 ca: tôi đếm lại đều khớp.

**Sau cùng:** `git -C src status --short` rỗng; HEAD vẫn là 2148ba9.

## Thuộc phần tách (không tính vào verdict)

- X0–X6 không đổi. Nếu bộ dựng bù `_luot_trong` (725–727) nổ thì vẫn mất bằng chứng.
- T6/T7 và metadata của lượt đang đánh giá: ví dụ nổ sau T6 ở lượt 20 của F4a thì mất C10 và `dinh_danh_definition`.
- `ma_goc` ở mức đỉnh khi d14 thắng (lượt TOI_THIEU vẫn giữ G, xem SP5-F01c).
- L9 theo tầng nguyên tử.

Đặc tả tách đúng những mục này; tôi không thấy mục nào bị tách sai.

## KHÔNG ĐO ĐƯỢC

- **H chưa có:** bộ đếm Q3, các mutant, helper L9 và `LoiTiem2` ở O7/O8a, ánh xạ điểm 637/638/732/764/766 lên H, gốc xanh → mutant đỏ.
- Q3 với `_gop`: chỉ có cặp phát lại JSON ở O3a, không có wrapper gọi lại thật.
- Thứ tự callback profile trước trace mới chỉ đo trên Python 3.13.18.
- Không chạy lại toàn bộ suite hay 293 mutant. Chưa đo Windows, CI, numstat, Ruff delta.
- Độ tươi ref remote, việc Mission cài r5 hay đăng ký successor, chi tiêu ngân sách lịch sử, model/effort thực tế của tác giả.
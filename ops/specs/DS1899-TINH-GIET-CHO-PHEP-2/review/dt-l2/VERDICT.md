VERDICT: approve

Băm đặc tả tự tính: `759b2d1866a2ada9bb8bf5afe3e6aa41a41df0230fb136bd59728e380e867ce7` — khớp snapshot.

**C04 đã vá thật. Không có P0/P1/P2 mở.** Có một finding mới **D01, P3**, thuộc bản thử và cần xử lý khi thi công.

- Reviewed SHA: `7af940320b8539a13ae61304c8e5fc99c7dfa458`.
- Tree: `82aae5d8fa3289c34bf5d919a0d8d387aa90a9f6`.
- Reviewer: `codex`, họ `openai`, surface `codex_service`, transport `machine`, run `fb274635`. Model/effort phục vụ: `KHONG_DO_DUOC`.
- Môi trường: Linux, Python 3.13.18, sandbox `workspace-write`.
- Bản thử áp trong clone riêng, đúng một tệp, `+224/-45`; classifier xác nhận `sensitive`.
- Checkout nguồn giữ nguyên HEAD/tree, sạch tracked/untracked; không có delta nội dung trên 20.721 tệp thuộc snapshot đầu/cuối.

**Windows: `required`.** ADR-0060 M3: bước 1 không khớp; bước 2 khớp vì write set chạm `.claude/dev/**` và đặc tả khai `required`. Dừng tại bước 2. Windows native chưa chạy.

**Bảng lớp**

“Sạch” dưới đây giới hạn trong phạm vi đã đo. [Danh sách nút đã quét](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-fb274635/scope.json).

| class_slug | Bất biến | Số chỗ/phép đo đã quét | Finding | Trạng thái | Mức mở cao nhất |
|---|---|---|---|---|---|
| `loi-phep-do-thanh-dat` | Lỗi thực thi không thành tín dụng giết | 69 nút AST; 5 hàm kiểm/chấm; 56 cấu hình cài lỗi; 291 lời gọi CLI | — | Sạch | — |
| `bang-cho-phep-tu-choi-duong-hop-le` | Đường dẫn hợp lệ không gây hồi quy | 2 hàng đường dẫn; 28 lượt ca đối chiếu; T12 | C04 đã đóng | Đóng | — |
| `bao-toan-dot-bien-ngu-nghia` | Giữ phép đo ngữ nghĩa đã định | 47 đột biến sản phẩm; 46 mục giữ nguyên; 4 đối chứng B4 | — | Sạch | — |
| `cach-ly-trang-thai-ca` | Sổ dấu được khôi phục; họ khác giữ phân hạng | 18 chuỗi lỗi; 56 đối chứng khác họ; suite lồng nhau | — | Sạch | — |
| `so-do-khong-khop-don-vi` | Số đo đúng tập và đơn vị | 4 mảnh; 28 hàng; kiểm kê 2.085 ID thuộc T6 | — | Sạch | — |
| `pham-vi-va-luat-quan-tri` | Phạm vi, phân loại và kế thừa khớp nguồn | §3–4, §7–10; classifier; hồ sơ tiền nhiệm | — | Đã đối chiếu cục bộ | — |
| `doi-chung-dot-bien-lech-pham-vi` | Đối chứng độc lập với tác động chủ ý của đột biến | 41 đột biến bộ chấm × 3 đối chứng; điểm chọn đối chứng | D01 | Mở | P3 |

**ĐỐI CHIẾU LƯỢT TRƯỚC**

**C04 — ĐÃ VÁ THẬT.**

[B1:35](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP-2-r2.md:35) nay yêu cầu chuyển đường dẫn sang đúng dạng sản phẩm in, rồi chuẩn hoá CRLF như đầu ra. [Bản thử:21762](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-fb274635/candidate/.claude/dev/packet_loop_test.py:21762) thực hiện đúng yêu cầu ấy.

Bằng chứng tự đo:

- `probe_paths.py`, **rc=0**: hai ca `ds1899_state`, `ds1899_review_0054` với CRLF và `ds1899_state` với byte `0xff` đều đạt, khớp nền.
- `do_duong.py`, **rc=0**: 1.112.190 ký tự và 88.740 chuỗi khó; **0** trường hợp bị từ chối nhầm.
- Hai đột biến bỏ chuyển dạng byte hoặc bỏ chuẩn hoá CRLF đều làm ca tự kiểm đỏ bằng `ChotDs`.
- Năm cấu hình T10 đã chạy không có ca đỏ mới.

Ca `review_0054` với byte `0xff` vẫn đỏ ở cả hai cây vì `UnicodeEncodeError`, đúng giới hạn đã khai; không tính là hồi quy C04. [Kết quả đối chiếu](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-fb274635/paths.json).

Lớp cũ đóng **1/1**; phát hiện mới một lớp P3.

**D01 — P3 — `doi-chung-dot-bien-lech-pham-vi`**

Vị trí đặc tả: [§6:80](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP-2-r2.md:80). Vị trí bản thử: [đột biến:22184](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-fb274635/candidate/.claude/dev/packet_loop_test.py:22184), [ghép đối chứng:12861](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-fb274635/candidate/.claude/dev/packet_loop_test.py:12861).

`t2114_canh_moi_ho` cố ý bật bảng cho phép cho mọi họ ca. Bộ chạy chuẩn chọn ba đối chứng doctrine, nhưng cả ba đều gọi CLI nên cũng chịu tác động của đột biến. Ca đích chết đúng, song bước kiểm đối chứng vẫn đỏ.

[Phản chứng đã chạy](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-fb274635/D01-controls.json), `probe_D01_controls.py`, **rc=0**:

| Biến thể | Ca đích | Ba đối chứng chuẩn |
|---|---|---|
| Bản gốc | `SONG` | 3/3 `SONG` |
| Đột biến | `GIET` bằng `ChotDs` | 3/3 `TIN_DUNG_GIA` |

Quét đủ 41 đột biến xác nhận chỉ đột biến này làm hỏng bộ đối chứng. `probe_meta.py` vì vậy trả **rc=1**, dù cả 41 ca đích đều chết đúng.

Đề xuất sửa tại điểm chọn đối chứng: chọn đối chứng theo phạm vi tác động của đột biến bộ chấm. Với trường hợp này, ba ca không gọi CLI đã được thử:

- `moc_kiem_TU_NO_co_rang`;
- `phan_loai_dot_bien_san_pham_neo_trung_test_van_DO`;
- `dot_bien_test_neo_chet_van_DO`.

Cả ba đạt trên bản gốc và bản đột biến, trong khi ca đích vẫn chết đúng. Thêm phép kiểm chạy cả đích lẫn đối chứng; đột biến trả lựa chọn về ba ca CLI cũ phải làm phép kiểm ấy đỏ. Vẫn giữ kiểm hồi quy các họ khác trên bản không đột biến.

Đây là **P3 của bản thử**: hợp đồng B1–B4 và yêu cầu bắt việc áp bảng sai họ đều đúng; lỗi nằm ở cách ghép đối chứng.

**Đã kiểm và sạch**

Mọi lệnh Python đặt `PYTHONDONTWRITEBYTECODE=1`, tệp tạm nằm ngoài checkout nguồn. [Hồ sơ lệnh, rc và băm hiện vật](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-fb274635/evidence.json).

| Lệnh/phép đo | rc | Bằng chứng dương |
|---|---:|---|
| `do_bang.py K i/4 …`, đủ bốn mảnh | 0 từng mảnh | 12/12 ca gốc đạt; 47/47 đột biến đúng hạng |
| Ca tự kiểm trong `probe_meta.py` | Kết quả con đạt | Ca gốc đạt; 41/41 đột biến làm ca đích đỏ bằng `ChotDs`; lỗi đối chứng ghi riêng ở D01 |
| `cai_loi.py K 0/1 KIỂU functions.txt`, tám kiểu | 0 từng lệnh | 56 cấu hình, không cấp `GIET` sai |
| `do_hang.py K …` | 0 | 355 lời gọi khác nhau; 28 hàng; không hàng thừa |
| `do_nhieu.py K …` | 0 | 215 dạng, 181.462 biến thể, `LỌT 0`; 4.282 lượt nhận thuộc chuỗi JSON đã khai |
| `probe_routes.py` | 0 | 291/291 CLI qua `run`, có dấu mở; 12/12 ca đạt |
| `probe_controls.py` | 0 | 56 đối chứng khác họ khớp nền; 4 đối chứng B4; 2 ca mỏ neo đạt; 0 vi phạm B2b |
| `probe_sequences.py` | 0 | R2 đúng 18/18; xoá mọi dấu làm sai 12/18 và bị tự kiểm bắt |
| `do_moi_truong.py K B i/21`, `i=11,12,13,14,18` | 0 từng lệnh | CRLF, LF, byte `0xff`, `LC_ALL=C`, `PYTHONUTF8=0`: không ca đỏ mới |
| `git diff --check`, `doctrine-scan`, `adr-song` | 0 từng lệnh | Whitespace sạch; 21 tệp doctrine; 72 ADR khớp 72 dòng |

Hai cấu hình `SystemExit(2)` tại `_nc_hop_le`, `_ds_hop_le` dừng bộ chạy với mã 2; **không tính chúng là chạy trọn 12 ca**.

**Failed:** ma trận đối chứng bộ chấm vì D01. Bare Ruff 0.17.8 trả rc=1 ở cả nền và bản thử, cùng 13 chẩn đoán; đối chiếu dòng nguồn và vị trí tham chiếu xác nhận delta=0. Lỗi phụ của probe thu hẹp `_legacy_main` và lần so Ruff chưa xử lý dịch dòng được lưu trong hồ sơ, không dùng làm finding.

**Skipped:** không có ca DS bị bỏ qua trong các phép đo đã chạy.

**Không đo được**

- T6 đầy đủ, Windows T8, 16 cấu hình T10 còn lại, CI, `full_mutant_audit`, Ruff pin/probe contract: `not_run`.
- Authority/lease trên GitHub và model/effort phục vụ chưa xác minh độc lập.
- Giữ giới hạn §4/§10: ngoại lệ bị nuốt thành đúng kết quả hợp bảng; gọi động hoặc context manager ngoài khả năng phép đọc AST.
- Snapshot đầu/cuối chỉ chứng minh không có delta quan sát được trong phạm vi đã đọc.

Đã ghi và đọc lại [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/fb274635/ket-qua.json). `kiem-verdict` với `--truoc …/dac_ta-1.json` trả **rc=0, HỢP LỆ**. [Biên bản kiểm JSON](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-fb274635/verdict-validation.json).

KET_LUAN: approve

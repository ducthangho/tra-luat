VERDICT: changes_requested

Băm đặc tả tự tính: `b065f65f24b2be0d6308ae1492a8c60581222dd847f149575f6be392fde329f1` — khớp assignment.

- HEAD: `66cbc332feb44901c99860c40d3abe00fd92023e`.
- Tree: `47961f1cae1b1f95261ba0cceb2755057f1f4970`.
- Reviewer: `codex/openai`; metadata run ghi `openai_codex / codex_cli / machine`. Model/effort phục vụ: `KHONG_DO_DUOC`.
- Môi trường: Linux, Python 3.13.18, sandbox `workspace-write`. Bản thử được đo trong một clone riêng; diff khớp nguyên băm patch được giao. Checkout nguồn giữ nguyên HEAD/tree/index/tracked/untracked.

**Windows: `required`.** ADR-0060 M3: bước 1 không khớp; bước 2 khớp vì đặc tả khai `required` và write set chạm `.claude/dev/**`. Dừng tại bước 2. Chưa chạy Windows.

**Bảng lớp**

[Danh sách vị trí đã quét](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-38a0c186/scan-scope.md) liệt kê từng hàm/ca và dòng nguồn.

| class_slug | Bất biến | Số chỗ/phép đo đã quét | Finding | Trạng thái | Mức mở cao nhất |
|---|---|---|---|---|---|
| `loi-phep-do-thanh-dat` | Lỗi thực thi không được biến thành tín dụng giết đột biến | 36 định nghĩa, gồm 13 ca; 28 hàng; 56 cặp hàm/ngoại lệ | C01, C02 | Mở | P2 |
| `so-do-khong-khop-don-vi` | Số đo phải đúng đơn vị được công bố | 2 công cụ thu/gộp; 4 mảnh; các câu đếm liên quan | C03 | Mở | P3 |
| `bao-toan-dot-bien-ngu-nghia` | Siết bộ chấm vẫn giữ phép đo lỗi ngữ nghĩa | 47 đột biến sản phẩm; đối chiếu 45 mục giữ nguyên; 3 đối chứng B4 | — | Sạch trong phạm vi đo | — |
| `cach-ly-trang-thai-ca` | Cờ chạy ca được khôi phục; họ khác giữ phân hạng | 14 đối chứng ngoài họ; suite lồng nhau; đường thoát ngoại lệ | — | Sạch trong phạm vi đo | — |
| `pham-vi-va-luat-quan-tri` | Write set, phân loại và lịch sử kế thừa đúng luật | §3, §4, §7–§10; classifier; 4 verdict tiền nhiệm | — | Sạch trong phạm vi đọc/đo | — |

**C01 — P2 — `loi-phep-do-thanh-dat`: §6 chưa đo đủ các vế B2/B3.**

Vị trí: [đặc tả:37](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP-r1.md:37), [đặc tả:70](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP-r1.md:70), [bản thử:50](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP/ban-thu.patch:50).

B3 đòi **đúng lớp `ChotDs`** và **không có `CliSapDo` trong chuỗi nguyên nhân**, nhưng bảng nghiệm thu thiếu ca/đột biến cho hai điều kiện này. Đã chạy hai biến thể sai, giữ nguyên mọi mỏ neo:

| Biến thể | Kiểm mỏ neo | `ds1899_tu_kiem` | 13 đột biến đã kê | Ca hồi quy bổ sung |
|---|---|---|---|---|
| Vô hiệu hóa kiểm chuỗi bằng `not (False and _co_sap_do(ex))` | 0 lỗi | Vẫn xanh | 13/13 vẫn bị giết | Ngoại lệ bọc thành `ChotDs` nhận sai `GIET` |
| Thêm nhánh nhận lớp con của `ChotDs` | 0 lỗi | Vẫn xanh | 13/13 vẫn bị giết | Lớp con nhận sai `GIET` |

[Script đã chạy](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-38a0c186/probe_preserved_anchors.py:6), [kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-38a0c186/preserved-anchors.json); rc=0.

Còn một biểu hiện cùng lớp: ca thu ngoại lệ vào danh sách rồi ném `ChotDs` **sau** khối `except`. Với `ValueError` thật cài vào `_bieu_dien_duong`, CLI trả mã 7 ngoài bảng; `run` đã phát hiện lỗi, nhưng dấu lỗi mất khỏi chuỗi nguyên nhân khi ca tổng hợp kết quả. Bộ chấm trả `GIET`. Cùng ca trên sản phẩm nguyên bản đạt. [Ca đối chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-38a0c186/probe_new_regression.py:4), [kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-38a0c186/new-regression.json). Đây không thuộc §4: CLI thực sự đã trả kết quả ngoài bảng.

P2 nằm ở **khoảng trống nghiệm thu của đặc tả**: các chốt B3 được yêu cầu nhưng phép đo được kê vẫn chấp nhận chúng bị vô hiệu hóa.

Đề xuất đóng lớp tại cơ chế chấm chung: giữ dấu lỗi theo lần chạy ca, ghi trước khi ném ngoại lệ và kiểm khi ca kết thúc; việc bắt ngoại lệ trong ca không được xóa dấu ấy. Mở rộng `ds1899_tu_kiem` với ngoại lệ bọc, `from None`, nhóm ngoại lệ, lớp con, lỗi được thu rồi khẳng định sau `except`, và lỗi bị nuốt rồi trả bình thường. Mỗi chốt có đột biến tương ứng; giữ đối chứng lỗi ngữ nghĩa vẫn nhận `GIET`.

**C02 — P3 — `loi-phep-do-thanh-dat`: phép so của bản thử làm mất dữ liệu trước khi khớp bảng.**

Vị trí: [đặc tả B1:33](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP-r1.md:33), [bản thử:70](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP/ban-thu.patch:70), [bản thử:100](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP/ban-thu.patch:100).

`_txt` dùng `decode(..., "replace").strip()`. Đã đo:

- Kênh phụ chứa `b" \t\n"` bị coi là rỗng.
- Hàng `status` nhận cả nội dung không phải JSON và byte UTF-8 lỗi trong phần `.*`.
- Các kết quả dựng sẵn ấy vẫn dẫn tới `GIET` khi khẳng định mã thoát thất bại.

[Phản chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-38a0c186/contract.json), rc=0. Đây là kiểm đầu ra dựng sẵn, không phải lời khẳng định sản phẩm hiện tại đã phát các byte ấy.

B1 đã yêu cầu khớp trọn và giới hạn kiểu, nên lỗi riêng của bản thử được xếp P3. Đề xuất chuẩn hóa đầu ra tại một chỗ: giải mã nghiêm, quy định chính xác newline được phép, kiểm kênh rỗng trước khi cắt bỏ dữ liệu, và kiểm cấu trúc JSON cho `status`. Thêm ca khoảng trắng, byte lỗi và JSON hỏng cùng đột biến nới từng chốt.

**C03 — P3 — `so-do-khong-khop-don-vi`: T5 cộng số phần tử từng mảnh rồi gọi là số khác nhau.**

Vị trí: [đặc tả:81](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP-r1.md:81), [do_hang.py:6](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP/do_hang.py:6).

Đo lại đúng bốn mảnh: công cụ in **390**, nhưng hợp các tuple `(lệnh, rc, stdout, stderr)` chỉ có **355** phần tử khác nhau; **35** mục bị đếm lặp. Truyền cùng bốn tệp hai lần làm số “khác nhau” thành **780**, vẫn rc=0. [Bằng chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-38a0c186/counts.json).

Ngoài ra, [dòng 27](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP-r1.md:27) ghi “sáu mã” nhưng bảng từ chối có năm mã: 2, 4, 7, 8, 11.

Đề xuất khử trùng toàn bộ dữ liệu tại bước gộp, hoặc đổi nhãn thành tổng số phần tử sau khử trùng riêng từng mảnh; cập nhật đơn vị và thời điểm đo. Sai số này không làm mất kết quả phủ **28/28 hàng**.

**Đã kiểm và sạch**

Các lệnh Python dùng `PYTHONDONTWRITEBYTECODE=1`, tệp tạm nằm trong `nhap`. [Hồ sơ lệnh, rc và kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-38a0c186/evidence.json).

| Lệnh/phép đo | rc | Bằng chứng dương |
|---|---:|---|
| `do_bang.py K i/4 …`, bốn mảnh | 0 từng mảnh | Mỗi mảnh `12/12`; 12 ca gốc đạt; 47/47 đột biến sản phẩm đúng hạng |
| `probe_meta.py` | 0 | Ca tự kiểm nền đạt; 13/13 `t2114_*` chết bằng `ChotDs` |
| `cai_loi.py K 0/1 KIỂU functions.txt`, tám kiểu | 0 từng lệnh | 56 vị trí cài lỗi, **0 `GIET` sai** trên 12 ca hiện có |
| `do_hang.py K …` | 0 | 28 hàng, 0 hàng thừa |
| `probe_contract.py`, `probe_edges.py` | 0 | Fixture lỗi, chuỗi nguyên nhân, `from None`, nhóm ngoại lệ, timeout thật được phân loại; cờ được khôi phục; 14/14 đối chứng ngoài họ khớp nền |
| Đối chứng B4 | 0 | Nền đạt; đột biến cũ thành `TIN_DUNG_GIA`; đột biến mới thành `GIET` vì trả sai `True` |
| `check_static.py` | 0 | 45 đột biến giữ nguyên cả nội dung và đích; ca kiểm mỏ neo đạt; classifier trả `sensitive` |
| `git diff --check`; `doctrine-scan`; `adr-song` | 0 từng lệnh | Sạch; 21 tệp doctrine; 72 ADR khớp 72 dòng |

T4 có đúng hai lượt `SystemExit` trong tiến trình test dừng mã 2, như §10 công bố; không coi chúng là các lượt chạy hết 12 ca.

**Failed:** Ruff 0.17.8, `check --no-cache --select F` trả rc=1 ở cả nền và bản thử, cùng 13 chẩn đoán sau đối chiếu dịch dòng; delta=0.

**Skipped:** không có trong 13 ca DS đã kiểm và 13 đột biến T3. Đối chứng `BoQua` có `OSError` trả `BO_QUA` có chủ đích.

**Không đo được**

- T6 toàn bộ, Windows T8, CI, `full_mutant_audit`, Ruff pin/probe contract: `not_run`.
- Timeout đã đo bằng tiến trình con thật với giới hạn 50 ms do probe đặt; `run` hiện tại không tự đặt timeout.
- Không xác minh authority/lease trên GitHub vì chỉ thị cấm mạng.
- Không đo độc lập model/effort phục vụ; không đọc/hash đầy đủ nội dung ignored artifacts.

Lớp `loi-phep-do-thanh-dat` mang sang số đếm 2; lượt này tính thêm một lần xuất hiện dù có hai finding. Theo §9 và ADR-0069 Q4, cần mục sổ `xet_lai_cach_lam` mới neo lượt này.

Đã ghi đúng một đối tượng vào [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/38a0c186/ket-qua.json). `packet_loop.py kiem-verdict` trả **rc=0, HỢP LỆ**.

KET_LUAN: changes_requested

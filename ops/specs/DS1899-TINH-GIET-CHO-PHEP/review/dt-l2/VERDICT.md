VERDICT: changes_requested

Băm đặc tả tự tính: `261d5a42c72444249d4b421aeea06542d481252c0d315e995776656d05a7888f` — khớp yêu cầu.

- HEAD: `1c9195dd2bcacab0f55daeb3b2088728743d0c1e`.
- Tree: `e880528591c7f62edfc27123df8179063714c34c`.
- Reviewer: `openai_codex / codex_cli / machine`, họ `openai`, đối chiếu metadata run. Model/effort phục vụ: `KHONG_DO_DUOC`.
- Môi trường: Linux, Python 3.13.18, sandbox `workspace-write`. Bản thử chạy trong clone riêng dưới `nhap`; checkout nguồn giữ nguyên HEAD/tree, diff và trạng thái tracked/untracked/ignored.
- Review Class: `sensitive`, classifier xác nhận. Bản thử đổi một tệp, `+172/-45`.

**Windows: `required`.** Theo ADR-0060 M3: bước 1 không khớp; bước 2 khớp vì đặc tả khai `required` và write set chạm `.claude/dev/**`. Dừng tại bước 2. Chưa chạy Windows native.

**Bảng lớp**

[Danh sách vị trí đã quét](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-3ac71f61/scan-scope.md) ghi các định nghĩa, dòng nền/bản thử và vị trí trong đặc tả.

| class_slug | Bất biến | Số chỗ/phép đo đã quét | Finding | Trạng thái | Mức mở cao nhất |
|---|---|---|---|---|---|
| `loi-phep-do-thanh-dat` | Lỗi thực thi không trở thành tín dụng giết đột biến | 38 định nghĩa; 12 handler bắt rộng; 28 hàng; 56 cặp tiêm lỗi; 41 đối chứng biên | C01, C02 | Mở | P2 |
| `so-do-khong-khop-don-vi` | Số đo đúng đơn vị và cách gộp công bố | 3 công cụ đo; 4 mảnh; các câu đếm liên quan | — | Đóng | — |
| `bao-toan-dot-bien-ngu-nghia` | Siết bộ chấm vẫn giữ phép đo lỗi ngữ nghĩa | 47 đột biến sản phẩm; 45 mục giữ nguyên; 3 đối chứng B4 | — | Sạch trong phạm vi đo | — |
| `cach-ly-trang-thai-ca` | Sổ lỗi được khôi phục và họ khác giữ phân hạng | 26 đối chứng khác họ; suite lồng nhau; đường thoát ngoại lệ | — | Sạch trong phạm vi đo | — |
| `pham-vi-va-luat-quan-tri` | Write set, phân loại và lịch sử kế thừa đúng luật | §3–4, §7–10; classifier; 4 verdict tiền nhiệm | — | Sạch trong phạm vi đọc/đo | — |

**ĐỐI CHIẾU LƯỢT TRƯỚC**

| Finding | Nhãn | Bằng chứng tự đo trên r2 |
|---|---|---|
| C01 | **VÁ HỜ** | Hai biến thể cũ vô hiệu kiểm chuỗi/nhận lớp con nay làm ca tự kiểm đỏ. Ca gom `ValueError` thật từ `_bieu_dien_duong` nay thành `TIN_DUNG_GIA`. Tuy nhiên, lỗi trước khi `run` hoàn tất vẫn mất dấu khi ca bắt rồi đi tiếp; chi tiết dưới đây. |
| C02 | **VÁ HỜ** | Byte UTF-8 hỏng, JSON sai cú pháp và kênh phụ chứa khoảng trắng đã bị chặn. Nhánh `status` và đuôi mẫu `accept` vẫn nhận một số đầu ra trái B1. |
| C03 | **ĐÃ VÁ THẬT** | Bốn mảnh có 390 phần tử, hợp khử trùng còn 355. Truyền lặp cả bốn tệp vẫn ra 355, cùng kết quả phủ 28 hàng; `do_hang.py` rc=0. Đặc tả đã sửa “năm mã” và khai rõ đơn vị, thời điểm, tính biến thiên của SHA/nonce. |

Bằng chứng: [meta.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-3ac71f61/meta.json), [edges.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-3ac71f61/edges.json), [counts.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-3ac71f61/counts.json).

**C01 — P2 — `loi-phep-do-thanh-dat`: nghiệm thu bỏ sót lời gọi không hoàn tất.**

Vị trí: [B2:36](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP-r2.md:36), [nghiệm thu B2:70](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP-r2.md:70), [run trên bản thử:175](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-3ac71f61/candidate/.claude/dev/packet_loop_test.py:175).

Dấu bền chỉ được ghi sau khi nhận kết quả tiến trình và phát hiện ngoài bảng. Lỗi dựng ảnh doctor, lỗi tạo tiến trình hoặc quá hạn có thể xảy ra trước bước ấy. Nếu ca bọc/gom lỗi thành `ChotDs`, bộ chấm nhận `GIET`; nếu ca nuốt lỗi, bộ chấm nhận `SONG`.

Đã chạy các ca đối chứng bổ sung:

| Lỗi thật | Không bắt | Bọc/gom rồi ném `ChotDs` | Nuốt rồi kết thúc |
|---|---|---|---|
| Cạn file descriptor khi dựng doctor | `TIN_DUNG_GIA` | **`GIET` sai** | **`SONG` sai** |
| Cạn file descriptor khi tạo tiến trình | `TIN_DUNG_GIA` | **`GIET` sai** | **`SONG` sai** |
| Tiến trình con quá hạn | `TIN_DUNG_GIA` | **`GIET` sai** | **`SONG` sai** |

Hai phép cạn tài nguyên dùng thao tác thật, không mock `run` hay `subprocess`; giới hạn được khôi phục trong `finally`. Phép timeout dùng tiến trình thật với giới hạn 50 ms do probe đặt.

P2 nằm ở **khoảng trống nghiệm thu §6**: chưa có ca/đột biến đo lời gọi không tạo được kết quả đã xác nhận. Ca tự kiểm hiện hành và 24 đột biến được kê vẫn đạt trên bản thử có lỗi này. Đây không thuộc §4: không có kết quả hợp lệ trong bảng được sản phẩm trả về.

Đề xuất đóng lớp tại `run`: theo dõi lời gọi từ trước bước chuẩn bị, chỉ xác nhận hoàn tất sau khi kiểm đầu ra; mọi lần thoát chưa hoàn tất phải để lại dấu bền. Thêm ca lỗi chuẩn bị, lỗi tạo tiến trình và timeout, mỗi ca thử cả bọc, gom và nuốt lỗi; thêm đột biến gỡ dấu chưa hoàn tất.

Đã thử cơ chế này trong bộ nhớ: ca bổ sung đổi **đỏ → xanh → đỏ** khi lần lượt dùng r2, thêm dấu và gỡ dấu; ca tự kiểm cũ vẫn xanh. Các script đều rc=0: [probe_no_result.py:37](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-3ac71f61/probe_no_result.py:37), [probe_boundary_fix.py](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-3ac71f61/probe_boundary_fix.py). Kết quả: [no-result.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-3ac71f61/no-result.json), [boundary-fix.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-3ac71f61/boundary-fix.json).

**C02 — P3 — `loi-phep-do-thanh-dat`: bản thử chưa kiểm đủ hình dạng đầu ra thô.**

Vị trí: [B1:34](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP-r2.md:34), [mẫu accept:77](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP/ban-thu-r2.patch:77), [nhánh JSON:103](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DS1899-TINH-GIET-CHO-PHEP/ban-thu-r2.patch:103).

`json.loads` nhận khoảng trắng ngoài đối tượng và mặc định nhận `NaN`/`Infinity`; nhánh `status` không kiểm newline cuối. Hai mẫu `accept` kết thúc bằng `[^\n]+`, nên nhận cả khoảng trắng thừa trước newline.

Qua đúng `run` và `chay_suite`, các đầu ra dựng sẵn sau vẫn dẫn tới **`GIET`**, thay vì `TIN_DUNG_GIA`:

- `status`: thiếu/thừa newline, khoảng trắng đầu/cuối, `NaN` hoặc `Infinity`.
- `accept`, mã 0 và 11: thêm khoảng trắng cuối stdout.

Quét 355 đầu ra thật với 1.420 biến thể hình dạng cho thấy **430 biến thể sai vẫn được nhận**: 404 ở `status`, 26 ở `accept`. [Phép đo](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-3ac71f61/raw-shape.json); [đối chứng qua CLI:45](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-3ac71f61/probe_edges.py:45), rc=0.

B1 đã quy định đúng, nên giữ **P3 cho bản thử**. Đề xuất kiểm khung đầu ra trước khi parse, đòi đúng một newline cuối, dùng bộ đọc JSON từ chối hằng ngoài JSON và siết đuôi hai mẫu `accept`. Thêm đối chứng cùng đột biến nới từng chốt.

**Đã kiểm và sạch**

Các lệnh Python dùng `PYTHONDONTWRITEBYTECODE=1`, `TMPDIR` trong scratch. [Hồ sơ lệnh, rc, kết quả và băm hiện vật](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-3ac71f61/evidence.json).

| Lệnh/phép đo | rc | Bằng chứng dương |
|---|---:|---|
| `do_bang.py K i/4 …`, đủ bốn mảnh | 0 từng mảnh | Mỗi mảnh `12/12`; 12 ca gốc đạt; 47/47 đột biến sản phẩm đúng hạng |
| `probe_meta.py` | 0 | Ca tự kiểm đạt; 24/24 `t2114_*` chết bằng `ChotDs`; hai biến thể lỗi cũ bị bắt |
| `cai_loi.py K 0/1 KIỂU functions.txt`, tám kiểu | 0 từng lệnh | 56 cặp hàm/kiểu; 0 `GIET` sai; 54 lượt chạy hết 12 ca |
| `do_hang.py K …`, cả đầu vào bình thường và lặp | 0 | 355 lời gọi khác nhau; 28 hàng; 0 hàng thừa |
| `probe_scope.py` | 0 | 45 đột biến giữ nguyên; mỏ neo sạch; 26 đối chứng khác họ khớp nền; 291/291 CLI đi qua `run` |
| Đối chứng B4 | 0 | Nền đạt; đột biến cũ thành `TIN_DUNG_GIA`; đột biến mới thành `GIET` vì trả sai `True` |
| `git diff --check`; `doctrine-scan`; `adr-song` | 0 từng lệnh | Sạch; 21 tệp doctrine; 72 ADR khớp 72 dòng |
| Ruff pin/probe contract | 0 | 3 điểm kiểm, không lỗi |

Hai lượt T4 `SystemExit` tại `_nc_hop_le` và `_ds_hop_le` dừng bộ test mã 2, đúng §10; không tính là chạy hết 12 ca.

**Failed:** bare Ruff 0.17.8 trả rc=1 ở cả nền và bản thử, cùng 13 chẩn đoán sau đối chiếu dịch dòng; delta=0. Các phản chứng C01/C02 xác nhận hợp đồng còn bị vi phạm.

**Skipped:** không có ca DS bắt buộc bị bỏ qua trong các phép đo trên. Đối chứng `BoQua` có nguyên nhân `OSError` trả `BO_QUA` có chủ đích.

**Không đo được**

- T6 đầy đủ, hai ca dài của làn đột biến, Windows T8, CI và `full_mutant_audit`: `not_run`.
- Timeout là phép đo do probe đặt; `run` hiện tại không tự đặt timeout.
- Authority/lease và mục sổ xét lại trên GitHub: chưa xác minh vì chỉ thị cấm mạng.
- Model/effort phục vụ và băm toàn bộ nội dung ignored artifacts: chưa đo độc lập.

Lớp `loi-phep-do-thanh-dat` có số đếm kế thừa 2; lượt này là lần xuất hiện thứ tư, cần mục sổ `xet_lai_cach_lam` mới neo `dac_ta-2` theo ADR-0069 Q4. Tỷ lệ đóng lớp lượt 1 → 2 là **1/2**.

Đã ghi đúng một đối tượng JSON vào [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/3ac71f61/ket-qua.json). Lệnh `packet_loop.py kiem-verdict … --truoc …/dac_ta-1.json` trả **rc=0, HỢP LỆ**.

KET_LUAN: changes_requested

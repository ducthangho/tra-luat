VERDICT: approve

Băm đặc tả tự tính: `d7d4f94d8248f9c1d561451257dd607fe46f67a729f50b7e2b8abf7993c529e4` — khớp chỉ thị.

HEAD: `fb7003d007c45e12e82bfee8bb2c8aa887456242`  
Tree: `76f01df328505b9a3e8c7c7647de414d1a619821`

Không có finding P0/P1/P2 mở. Có **một P3 thuộc bản thử**, cần xử lý khi thi công tài liệu.

Reviewer: provider `codex`/`openai_codex`, họ `openai`, execution surface `codex_service`, transport `machine`; model/effort phục vụ `KHONG_DO_DUOC`. Môi trường: Linux x86_64, Python 3.13.18, sandbox `workspace-write`; kho được đối xử chỉ đọc. Snapshot đầu/cuối của **20.460 đường dẫn**, gồm ignored, không có delta; HEAD/tree giữ nguyên.

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/a7a6c8a8/ket-qua.json). `packet_loop.py kiem-verdict` trả **rc=0, HỢP LỆ**.

**Bảng lớp**

“Chỗ” là đơn vị hợp đồng, hàm/cửa hoặc hàng nghiệm thu, liệt kê trong [bản đồ quét](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/a7a6c8a8/scan-map.md). “Sạch” giới hạn trong phạm vi đã kiểm; các phép đo chưa thực hiện được khai riêng bên dưới.

| class_slug | Bất biến | Số chỗ | Finding | Trạng thái | Mức cao nhất mở |
|---|---|---:|---|---|---|
| `lo-vai-va-danh-tinh-hai-cong` | Vai, provider và họ phải nhất quán trên đường xử lý thuộc hợp đồng. | 21 | — | Sạch | — |
| `loi-phep-do-thanh-dat` | Họ sai bị từ chối có kiểm soát; không thành traceback hoặc thành công giả. | 12 | — | Sạch | — |
| `ca-khong-do-dau-ra-hop-dong` | Ca và đột biến đo đúng mã thoát, lý do, trạng thái và vế dương. | 23 | — | Sạch | — |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | Tài liệu phải khớp phạm vi và mốc hiệu lực của packet mới. | 11 | C01 | Mở | P3 |
| `chuyen-tiep-canon-va-mo-cong-goi` | Công cụ và validator canonical chuyển tiếp đúng như đã khai. | 8 | — | Sạch | — |
| `pham-vi-tham-quyen-va-ke-thua` | Write set, mã E, trần và lịch sử lớp tuân theo nguồn quản trị. | 8 | — | Sạch | — |

**C01 — P3 — `thieu-dong-bo-protocol-va-luat-quan-tri`: bản thử còn lấy #1964 làm mốc mở DeepSeek**

Chỗ trong đặc tả: [A5, dòng 44](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/BIEN-NHAN-DEEPSEEK-A-r1.md:44) và [bản thử được dẫn ở dòng 59](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/BIEN-NHAN-DEEPSEEK-A-r1.md:59).

A5 yêu cầu điều kiện đủ từ khi **packet này** land. Nhưng bản thử vẫn ghi:

- Dòng ADR-0071 trong protocol: cấp lease từ khi **#1964** land — [patch:288](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/BIEN-NHAN-DEEPSEEK-A/ban-thu.patch:288).
- ADR-0071 điều h: điều kiện đủ từ khi **#1964** land — [patch:303](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/BIEN-NHAN-DEEPSEEK-A/ban-thu.patch:303).

#1964 đã dừng và tách theo §1. Nếu áp nguyên bản thử, mã được mở nhưng tài liệu vẫn yêu cầu một mốc land của packet cũ.

**Đề xuất:** đồng bộ hai đoạn quy định hiệu lực sang #1991, đúng A5. Không thay toàn bộ chuỗi `#1964`: các chú thích ghi nguồn lịch sử vẫn có giá trị.

**Ca khóa:** T8 đối chiếu mốc land trong cả ADR điều h và dòng §20 với packet hiện hành; đổi riêng một mốc về #1964 phải làm phép đối chiếu không đạt. Giữ đối chứng các tham chiếu lịch sử.

**P3** vì hợp đồng A5 đã nói đúng; lỗi nằm trong tài liệu của bản thử.

**Kiểm lại C02 và C03 của #1964**

| Finding cũ | Kết quả | Bằng chứng tự đo |
|---|---|---|
| C02 — cách viết provider | **ĐÃ VÁ THẬT** | Ma trận riêng **356/356** đạt; `c107` và các đột biến liên quan đạt. Chữ hoa bị từ chối đúng lỗi cách viết, khoảng trắng hai đầu được bỏ. [Log:1](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/a7a6c8a8/probe_receipts.log:1) |
| C03 — khái quát `human_audited` | **ĐÃ VÁ THẬT** | §10 đã khai ngoại lệ native cùng họ. Chuỗi Codex native thực đo `record-review` **rc=0**, vào `approved_pending`, target vẫn `human_audited`, receipt là `same_provider_approved`, chưa accepted. [Log:3](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/a7a6c8a8/human.log:3) |

C01 cũ thuộc phần B đã chuyển sang #1992, không tính là thiếu sót của packet này. Kế thừa lớp `lo-vai-va-danh-tinh-hai-cong` với số đếm 2 khớp ba verdict tiền nhiệm và ADR-0069 Q3.

**Đã kiểm và sạch**

Các phép chạy trên bản sao `nhap/a7a6c8a8/A`; [sổ lệnh và kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/a7a6c8a8/commands-results.json) ghi command, rc và log.

| Lệnh/phép đo | Kết quả |
|---|---|
| `git apply …/ban-thu.patch`; `git diff --numstat` | rc=0; **6 tệp, +233 dòng**; classifier `sensitive`. |
| `python -B ops/bien_nhan_v2_test.py` | rc=0; **104/104 ca, 168/168 đột biến, 2/2 tự kiểm**. `c14`, `c40`, `c76` đều đạt. |
| `python -B run_selected.py A` | rc=0; **10/10** ca DeepSeek, không skip; phủ hai lane, `mo-lai`, `accept` có/không connector. |
| `python -B run_mutants.py`; chạy riêng `r812_bo_h_check` | rc=0; **33/33** đột biến `ds_` và **1/1** đột biến dùng chung; đối chứng đạt. |
| `python -B ops/lease_publish_test.py --chi-ca=t312` | rc=0; **1/1 ca, 36/36 đột biến**, không skip. |
| `python -B probe_receipts.py` | rc=0; **356/356** ô; **352/352** biên nhận cũ giữ nguyên kết quả cấu trúc và tra họ. |
| `python -B probe_transition.py` | rc=0; công cụ mới/canon cũ trả **11**, state nguyên byte; chiều ngược lại và hai phía mới trả **0**. Năm dạng họ sai trong state ADR-0054 trả **8**, không traceback, state nguyên byte. |
| Hai ca WP1174/WP1303 chọn lọc; `probe_human.py` | rc=0; **2/2** ca, không skip; chuỗi native xác nhận ngoại lệ của C03. |
| Regex thật của `lenh_goi` | Nền không khớp; bản mới khớp; đột biến ngắt dòng `HO_CANON` không khớp. |
| `doctrine-scan`; `adr-song`; `git diff --check` | Từng lệnh rc=0; **20 tệp** doctrine sạch, **70 ADR** khớp bảng. |

Quét ngoài write set không thấy thêm quy định hiện hành về reviewer DeepSeek hoặc điều kiện mở còn cần sửa. Mã E5 và Windows `required` được khai phù hợp.

**Không đo được và giới hạn**

- **failed:** bare Ruff 0.17.8, `--select F`, trả **rc=1 với 17 lỗi** trên cả nền và bản thử. Đối chiếu theo ánh xạ dòng nguồn xác nhận **delta=0**, rc=0; không gọi lint là sạch.
- **not_run:** Windows, CI, toàn bộ `packet_loop_test.py` và bảng đột biến đầy đủ; toàn bộ lease suite, `ci_dang_ky_test.py`, `deepseek_ban_va_test.py`, Ruff pin/probe contract.
- Không xác minh live lease, PR #1726, độ mới remote hoặc thứ tự land thực tế; không gọi mạng.
- Không đo enrollment DeepSeek thật trên WP1174. Snapshot chỉ chứng minh không có delta quan sát được giữa hai mốc.

KET_LUAN: approve

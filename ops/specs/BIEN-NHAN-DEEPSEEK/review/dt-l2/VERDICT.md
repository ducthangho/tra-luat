VERDICT: changes_requested

Băm đặc tả tự tính: `502c851392af997b55605dae56ab6df2b773c09fb27077e512050e1bc0deaf7a` — khớp chỉ thị.

Review trên HEAD `34845a3528f93787990d34c2bf2a908558750f92`, tree `61d6e2b09c4048369901323559142e84d65f20ef`. Kho gốc không có thay đổi tracked/untracked quan sát được.

Reviewer: provider `codex` / `openai_codex`, model family `openai`, execution surface `codex_service`, transport `machine`. Model/effort phục vụ: `KHONG_DO_DUOC`. Môi trường: Linux x86_64, Python 3.13.18; sandbox `workspace-write`, kho được đối xử chỉ đọc.

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/d710b155/ket-qua.json). `packet_loop.py kiem-verdict … --truoc ops/specs/BIEN-NHAN-DEEPSEEK/review/verdict_lop/dac_ta-1.json` trả **rc=0, HỢP LỆ**.

**Bảng lớp**

“Chỗ” là mục hợp đồng, hàm/cửa hoặc nhóm ca; danh sách cụ thể nằm trong [scan-map.md](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/d710b155/scan-map.md).

| class_slug | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `lo-vai-va-danh-tinh-hai-cong` | Danh tính được nhận đầu vòng phải dùng được nhất quán tới biên nhận. | 23 | C01 mở; C02 đóng | Mở | P2 |
| `loi-phep-do-thanh-dat` | Họ không hợp lệ phải bị từ chối có kiểm soát, không gây traceback hoặc thành công giả. | 12 | — | Không finding trong phạm vi đã kiểm | — |
| `ca-khong-do-dau-ra-hop-dong` | Ca và đột biến đo đúng đầu ra, lý do và trạng thái. | 23 hàng nghiệm thu | — | Không finding riêng; giới hạn thực thi bên dưới | — |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | Tài liệu hiện hành phản ánh đúng quyền và hành vi mới. | 14 | — | Sạch về phạm vi đồng bộ | — |
| `chuyen-tiep-canon-va-mo-cong-goi` | Chuyển tiếp giữ tương thích giữa công cụ và validator canonical. | 6 | — | Không finding; trạng thái remote chưa đo | — |
| `lua-chon-phan-b-va-tham-quyen` | Lựa chọn B, write set, nâng trần và thẩm quyền phải tường minh. | 7 | — | Không finding | — |

**ĐỐI CHIẾU LƯỢT TRƯỚC**

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| C01 | **VÁ HỜ** | Phản chứng thiếu trường đã được chặn: lease rc=8, `init` rc=2; đủ trường hoặc suy họ `openai` đi hết rc=0 ([probe_r1.log:11](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/d710b155/probe_r1.log:11)). Tuy nhiên, danh tính đủ trường với transport hợp lệ theo luật chung vẫn được nhận rồi mắc ở `record-review`; chi tiết dưới đây. |
| C02 | **ĐÃ VÁ THẬT** | Lựa chọn viết đúng `deepseek` nhất quán với các cửa sau. Ma trận độc lập **120/120** đạt. Sáu biến thể chữ hoa bị `record-review` từ chối rc=11 đúng thông báo, state nguyên byte; bốn biến thể chữ thường/có khoảng trắng đạt rc=0 ([extra.log:3](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/d710b155/extra.log:3)). `c107`, `m170`–`m172` đạt ở cả A và A+B. |

**C01 — P2 — `lo-vai-va-danh-tinh-hai-cong`: phần B vẫn nhận danh tính Codex không thể hoàn tất review**

Chỗ trong đặc tả: [B1–B2, dòng 59](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/BIEN-NHAN-DEEPSEEK-r2.md:59) và [nghiệm thu B1/B2, dòng 152](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/BIEN-NHAN-DEEPSEEK-r2.md:152).

B1 giữ nguyên miền giá trị theo luật chung của Codex. Miền này cho CLI/Desktop dùng `transport: machine/local` tại cả [lease](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/d710b155/AB/ops/lease_publish.py:125) và [packet-loop](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/d710b155/AB/.claude/dev/packet_loop.py:98). Nhưng bộ kiểm biên nhận chỉ nhận transport `machine` cho `openai_codex`; cửa ghi review lại đòi transport khớp lease.

Chuỗi lệnh thật trên A+B cho kết quả:

| Danh tính lease | `init` | `record-lease` | `record-review` |
|---|---:|---:|---|
| CLI/Desktop + `machine/local` | 0 | 0 | **11**, biên nhận vi phạm hợp đồng transport |
| Giữ lease trên, đổi biên nhận sang `machine` | — | — | **11**, lỗi `transport` vì lệch lease |
| Giữ lease trên, bỏ transport khỏi biên nhận | — | — | **11**, lỗi `transport` |
| CLI/Desktop/service + `machine` | 0 | 0 | 0 |

Các lần bị từ chối giữ nguyên state từng byte. Cả lease Executor lẫn lease Reviewer đều nhận CLI/Desktop + `machine/local`. Bằng chứng: [capabilities_matrix.log:6](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/d710b155/capabilities_matrix.log:6).

Đây vẫn là cơ chế của C01: điều phối khai danh tính được hợp đồng đầu vòng cho phép nhưng không thể ghi kết quả cuối vòng. **Xếp P2**, vì làm đúng B1 vẫn sinh hành vi sai; không chỉ là lỗi riêng của bản thử.

Đề xuất vá chung tại B1–B2: quy định reviewer Codex của packet DeepSeek dùng transport `machine`, áp nhất quán cho hai vai lease, `init` và state được đọc lại. Giữ luật legacy ngoài DeepSeek. Cách này nằm trong write set hiện có.

Ca khóa: hai vai lease × CLI/Desktop × `machine/local` phải bị chặn sớm; ba bề mặt với `machine` phải đi hết vòng review. Giữ đối chứng thiếu trường, suy họ và lease ngoài DeepSeek. Đột biến bỏ chốt tại lease, `init` hoặc state phải làm ca tương ứng đỏ.

Thử nghiệm cô lập đã đo: bản thử vi phạm **8 ô**; phương án giới hạn transport còn **0**; **3/3 đột biến** bị bắt, **14 đối chứng mỗi biến thể** vẫn đạt. Xem [transport_regression.log:7](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/d710b155/transport_regression.log:7). Đây là bằng chứng trong cây riêng, chưa phải bản vá thi công. Rủi ro cần canh là siết nhầm lease Codex ngoài DeepSeek.

**Đã kiểm và sạch**

| Lệnh/phép kiểm | Kết quả |
|---|---|
| `git apply` hai bản thử; `git diff --numstat` | rc=0. A: **6 tệp, +233**; A+B: **8 tệp, +326**; classifier đều `sensitive`. |
| `python -B ops/bien_nhan_v2_test.py`, trên A và A+B | Mỗi lượt rc=0: **104/104 ca, 168/168 đột biến, 2/2 tự kiểm**. `c14`, `c40`, `c76` đều đạt. |
| `python -B run_selected.py <A hoặc AB>` | rc=0. A **10/10**, A+B **11/11**, không skip; phủ hai lane, mở lại và accept có/không connector. |
| `python -B run_mutants.py`; `python -B run_shared_mutant.py` | Đều rc=0: **42/42** đột biến tiền tố `ds_`, cộng **1/1** đột biến dùng chung `r812_bo_h_check`; đối chứng đạt. |
| `python -B ops/lease_publish_test.py --chi-ca=t312` | rc=0: **1/1 ca, 46/46 đột biến**, không skip. |
| Hai ca WP1174/WP1303 chọn lọc | rc=0: **2/2**, không skip; xác nhận hồi quy context. |
| `python -B check_static.py` | rc=0: **352/352** biên nhận giữ nguyên kết quả cấu trúc và tra họ; không có biên nhận DeepSeek lịch sử. |
| `doctrine-scan`, `adr-song`, `git diff --check`, trên A và A+B | Từng lệnh rc=0; 20 tệp doctrine sạch, 70 ADR khớp bảng định tuyến. |
| Regex thật của `lenh_goi` | Nền không khớp; A/A+B khớp; tách dòng `HO_CANON` thì không khớp. |
| Ruff pin/probe contract | rc=0: **3 cấu hình**, không lỗi. |

Log và script nằm trong [thư mục bằng chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/d710b155).

**Không đo được và giới hạn**

- **failed:** bare Ruff 0.17.8, `--select F`, trên sáu tệp Python liên quan trả rc=1 với **17 lỗi** ở nền, A và A+B. Đối chiếu sau dịch dòng cho delta=0; không gọi đây là lint sạch.
- **not_run:** Windows, CI, toàn bộ packet-loop và bảng đột biến đầy đủ, toàn bộ lease suite, `ci_dang_ky_test.py` đầy đủ và `deepseek_ban_va_test.py` đầy đủ. Chỉ xác nhận danh sách phân mảnh A+B có 2036 ca, không xác nhận đã chạy cả danh sách.
- Không đo enrollment DeepSeek thật qua WP1174, lease/PR live, thứ tự land thực tế hoặc độ mới của `origin/master`; không dùng mạng.
- Model/effort phục vụ không đo được. Không có snapshot băm ignored đầy đủ đầu phiên; kiểm đầu/cuối không chứng minh toàn bộ lịch sử thao tác.

KET_LUAN: changes_requested

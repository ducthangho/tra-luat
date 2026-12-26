VERDICT: changes_requested

Băm đặc tả tự tính: `94f4771884f8efd5ae2b573cf4fa3512370e064e53d73aa461e802d2dfba8992` — khớp chỉ dẫn.

HEAD: `9e8dfa57fccfc4420862696f3ce9bc611f708477`  
Tree: `9930d9d3330ed9e8a72d0af1c7e951423e18bb5a`

Reviewer: provider `codex`/`openai_codex`, model family `openai`, execution surface `codex_service`, transport `machine`. Model/effort thực phục vụ: không đo được. Môi trường đo: Linux x86_64, Python 3.13.18. Kho gốc giữ nguyên; các phép thử chạy trong bản sao tại `nhap/a1256a4f`.

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/a1256a4f/ket-qua.json). Lệnh `packet_loop.py kiem-verdict` với `--truoc` trỏ `dac_ta-2.json` trả **rc=0, HỢP LỆ**.

**Bảng lớp**

“Chỗ” là mục hợp đồng, hàm/cửa hoặc nhóm ca, được liệt kê trong [scan-map.md](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/a1256a4f/scan-map.md).

| class_slug | Bất biến | Số chỗ | Finding | Trạng thái | Mức cao nhất mở |
|---|---|---:|---|---|---|
| `lo-vai-va-danh-tinh-hai-cong` | Cấu hình được nhận đầu vòng phải dùng được trên đường ghi kết quả đã khai. | 30 | C01 | Mở | P2 |
| `loi-phep-do-thanh-dat` | Họ không hợp lệ bị từ chối có kiểm soát, không thành traceback hoặc thành công giả. | 12 | — | Sạch trong phạm vi kiểm | — |
| `ca-khong-do-dau-ra-hop-dong` | Ca và đột biến đo đúng đầu ra, lý do và trạng thái. | 25 | Thiếu chiều assurance thuộc C01 | Không finding riêng | — |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | Lời khai về luật và giới hạn phải đúng phạm vi hành vi thực tế. | 15 | C03 | Mở | P3 |
| `chuyen-tiep-canon-va-mo-cong-goi` | Công cụ và validator canonical phải tương thích khi chuyển tiếp. | 6 | — | Không finding; remote chưa đo | — |
| `lua-chon-phan-b-va-tham-quyen` | Lựa chọn B, write set, nâng trần và authority phải tường minh. | 7 | — | Không finding | — |

**ĐỐI CHIẾU LƯỢT TRƯỚC**

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| C01 | **VÁ HỜ** | Phản chứng lượt 1 đã được chặn: thiếu bề mặt/vận chuyển trả lease rc=8 ở cả hai vai, `init` rc=2; đủ trường hoặc suy họ `openai` đi hết rc=0 ([probe_r1.log:11](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/a1256a4f/probe_r1.log:11)). Phản chứng lượt 2 cũng được chặn: CLI/Desktop + `machine/local` trả `init` rc=2; ba bề mặt + `machine` đi hết rc=0 ([probe_r2.log:3](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/a1256a4f/probe_r2.log:3)). Nhưng còn cấu hình assurance được lease nhận mà đường state không dùng được, trình bày dưới đây. |

**C01 — P2 — `lo-vai-va-danh-tinh-hai-cong`: bất biến mới chưa đủ để bảo đảm lease dùng được**

Chỗ trong đặc tả: [bất biến B và B1–B2, dòng 59](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/BIEN-NHAN-DEEPSEEK-r3.md:59), ma trận nghiệm thu dòng 154–157 và lời khai đã thử các trường còn lại tại dòng 217.

Bất biến chỉ đồng nhất phép chiếu `(provider, surface, transport)`. Nó chưa đồng nhất miền `assurance_target` hoặc quy định cách chọn đường xử lý khi target là một lựa chọn kết hợp.

Phản chứng dùng giá trị có thật trong kho: `cross_approved_or_human_audited`, chẳng hạn [lease lịch sử:28](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/leases/wp710-r4-g2-codex.yaml:28).

| Cấu hình DeepSeek | Cổng lease | `init` | `record-lease` |
|---|---:|---:|---:|
| Reviewer Codex, target `cross_approved` | 0 | 0 | 0 |
| Reviewer Codex, target kết hợp | 0 | 0 | **2** |
| Reviewer Antigravity, target `cross_approved` | 0 | 0 | 0 |
| Reviewer Antigravity, target kết hợp | 0 | 0 | **2** |

Cả **bốn** lease model — hai vai × hai provider — đều nhận target kết hợp. Hai chuỗi lệnh thật sau đó bị từ chối với thông báo `assurance_target ... ngoài miền của protocol`; state giữ nguyên byte ở `awaiting_lease`. Bằng chứng: [fallback_full.log:7](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/a1256a4f/fallback_full.log:7).

Cơ chế nằm ở [cửa `record-lease`:2843](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/a1256a4f/AB/.claude/dev/packet_loop.py:2843): sau khi validator lease đã nhận, packet-loop chỉ nhận target thuộc `ASSURANCE_CAN_DOC_LAP`, không gồm giá trị kết hợp.

`t314` thực sự kiểm hai chiều trên tích bề mặt × vận chuyển và có phản chứng “biên nhận nới một mình”. Nhưng nó giữ nguyên assurance từ fixture ([test:19915](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/a1256a4f/AB/ops/lease_publish_test.py:19915)). `ds1899_danh_tinh` cũng không biến thiên trường này ([test:21378](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/a1256a4f/AB/.claude/dev/packet_loop_test.py:21378)). Vì vậy hai ca xanh không chứng minh lời hứa đầu–cuối của B.

Đây là **khoảng thiếu của đặc tả**, không chỉ lỗi bản thử: thi công đúng B1–B2 vẫn giữ cấu hình trên. Đường audit K4 là đường riêng; nó không làm `record-lease` chấp nhận cấu hình này.

Đề xuất vá cả lớp tại §2 B: định nghĩa cấu hình hợp lệ theo **danh tính + assurance target + đường xử lý**. Với target kết hợp, yêu cầu phân giải lựa chọn trước khi cấp lease model, hoặc khai một đường xử lý cụ thể có phép đo đầu–cuối. Áp nhất quán cho hai vai lease; giữ ngoại lệ human và legacy ngoài DeepSeek.

Ca khóa cần có hai vai × hai provider × target cụ thể/kết hợp, đo cả từ chối sớm và chuỗi lệnh dương. Thử nghiệm cô lập của phương án từ chối sớm đạt **0 sai khác, 8 đối chứng dương**; **3/3 đột biến** bỏ chốt theo từng vai hoặc toàn bộ bị bắt ([fallback_full.log:15](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/a1256a4f/fallback_full.log:15)). Rủi ro cần canh: siết nhầm đường human hoặc lease ngoài DeepSeek. Đây chỉ là minh họa trong scratch, chưa phải bản vá thi công.

**C03 — P3 — `thieu-dong-bo-protocol-va-luat-quan-tri`: mục 10 khái quát quá rộng về `human_audited`**

Chỗ trong đặc tả: [dòng 202](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/BIEN-NHAN-DEEPSEEK-r3.md:202): lời khai rằng `record-review` của reviewer model luôn bị từ chối với target `human_audited`, “với mọi executor”.

Ngoại lệ WP1174/WP1303 đã tồn tại: đường native cùng họ nhận biên nhận model `same_provider_approved` trong khi lease vẫn đặt target cuối `human_audited`; kết quả trung gian chờ audit người. Cơ chế thể hiện tại [`_1174_native_review_assurance`:5444](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/a1256a4f/AB/.claude/dev/packet_loop.py:5444).

Đã chạy chuỗi Codex native tập trung: `record-review` **rc=0**, vào `approved_pending`, rồi kiểm riêng human acceptance. Bằng chứng: [human_focused.log:4](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/a1256a4f/human_focused.log:4).

Sửa mục 10 để giới hạn nhận định vào DeepSeek và đường không có admission tương ứng; ghi rõ ngoại lệ native. Dùng chuỗi trên làm đối chứng, cùng ca DeepSeek target `human_audited` vẫn bị model receipt từ chối. Không thay mã phân biệt review model với audit người. **P3**, vì lời khai sai phạm vi nhưng chưa làm hỏng hành vi DeepSeek được yêu cầu.

**Đã kiểm và sạch**

Các lệnh dưới chạy trong `nhap/a1256a4f`; chi tiết mã thoát và log ở [commands-results.txt](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/a1256a4f/commands-results.txt).

| Lệnh/phép đo | Kết quả |
|---|---|
| So byte bản A với lượt 2; áp hai patch | A giống hệt; áp rc=0. A: 6 tệp/+233; A+B: 8 tệp/+395; đều `sensitive`. |
| `python -B AB/ops/bien_nhan_v2_test.py` | rc=0: **104/104 ca, 168/168 đột biến, 2/2 tự kiểm**; `c14`, `c40`, `c76` đạt. |
| `python -B run_selected.py A` / `AB` | rc=0: **10/10** và **12/12**, không skip; phủ hai lane, mở lại, accept có/không connector. |
| `python -B run_mutants.py`; `run_shared_mutant.py` | rc=0: **43/43** đột biến `ds*` và **1/1** đột biến dùng chung; đối chứng đạt. |
| Lease suite, chạy riêng `--chi-ca=t312` và `t314` | rc=0: mỗi ca 1/1; **42/42** và **6/6** đột biến; vế ngược nới hợp đồng cũng được bắt. |
| `python -B probe_contract.py` | rc=0: **924 ô lease**, **10 ô họ Codex**, **27 chuỗi lệnh** có kết quả đúng kỳ vọng. |
| `python -B check_static.py` | **352/352** biên nhận giữ nguyên kết quả; regex `goi` nhận dòng mới và từ chối dạng ngắt dòng. |
| `doctrine-scan`, `adr-song`, `git diff --check` trên A và A+B | Từng lệnh rc=0; 20 tệp doctrine sạch, 70 ADR khớp bảng định tuyến. |
| Ba ca chọn lọc K4 human, WP1174 lifecycle, WP1303 context | rc=0: **3/3**, không skip. |
| OID chọn trần, lựa chọn B và `nang_tran` | OID khớp lịch sử first-parent cục bộ; lựa chọn và nâng trần có điều kiện rõ ràng. |

Human để trống bề mặt/vận chuyển được lease nhận nhưng biên nhận thiếu bề mặt bị từ chối, đúng giới hạn đã khai. Lease Codex ngoài DeepSeek vẫn nhận `machine/local`. Không thấy hồi quy C02.

**Không đo được**

- **failed:** bare Ruff `--select F` trả rc=1 với 17 lỗi ở cả nền và A+B; sau đối chiếu dịch dòng, delta chẩn đoán bằng 0.
- **terminated:** lượt chọn có toàn bộ `wp1303_target_human_chain` dừng rc=130; không coi lượt đó đạt. Chuỗi Codex tập trung và ba ca ngắn đã hoàn tất riêng.
- **not_run:** Windows, CI, toàn bộ packet-loop/bảng đột biến, toàn bộ lease suite, `ci_dang_ky_test.py` và `deepseek_ban_va_test.py`.
- Không đo lease/PR live, thứ tự land thực tế, độ mới remote hoặc enrollment DeepSeek thật; không dùng mạng.

C01 xuất hiện lần thứ ba. Hai chuyển tiếp liên tiếp vẫn không đóng được lớp nào, nên điều phối phải áp điều kiện dừng cứng và lối ra của ADR-0069 Q4.4/Q3; tăng revision không reset lịch sử.

KET_LUAN: changes_requested

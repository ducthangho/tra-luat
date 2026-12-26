VERDICT: changes_requested

Băm đặc tả tự tính: `9419beb12f37330470f1545ca94b28fe1af402a850b19b336f68dab47b00eb65` — khớp chỉ dẫn.

Review đặc tả r1, lượt 1, trên HEAD `00897a901acde11a73ab2b56589f172f3aea9c04`, tree `9f16f8b9a06603dab62befccbf0d0761d0ae5bb9`. Kho gốc không có thay đổi quan sát được ở tracked/untracked.

Reviewer: provider `codex`/`openai_codex`, model family `openai`, execution surface `codex_service`, transport `machine`. Model/effort thực phục vụ: `KHONG_DO_DUOC`. Phép thử chạy trên Linux, Python 3.13.18; bản sao và hiện vật nằm trong `nhap/c9bb8ce5`.

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/c9bb8ce5/ket-qua.json); `kiem-verdict` trả **rc=0, HỢP LỆ**.

**Bảng lớp.** “Chỗ” dưới đây là mục hợp đồng, hàm hoặc nhóm ca; không phải số dòng.

| class_slug | Bất biến | Số chỗ đã quét và phạm vi | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---|---|---|---|
| `lo-vai-va-danh-tinh-hai-cong` | Danh tính được nhận phải được diễn giải nhất quán từ lease tới biên nhận. | **19**: A1, A2, B1, B2; bốn hàm tra/kiểm họ của BNV; ba hàm kiểm danh tính của lease; `_identity`, `_ds_hop_le`, `cmd_init`, `_verify_lease_ref`, `_du_dieu_kien_approve`; ba nhóm ca BNV/lease/packet | C01, C02 | Mở | P2 |
| `loi-phep-do-thanh-dat` | Họ ngoài miền hoặc sai kiểu phải bị từ chối có kiểm soát, không thành `KeyError` hay thành công giả. | **9**: A3, `HO_CANON`, `_nc_hop_le`, `_load`, `_pending_human_lane`, `_du_dieu_kien_approve`, `accept`, `mo-lai`, nhóm kiểm context WP1174 | — | Sạch trong phạm vi đã đo | — |
| `ca-khong-do-dau-ra-hop-dong` | Ca và đột biến phải đo đúng đầu ra, lý do và tính bất biến của state. | **21** hàng nghiệm thu: 12 hàng A/B và T1–T9 | — | Đã quét; thực thi chọn lọc, giới hạn bên dưới | — |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | Tài liệu hiện hành phải nói đúng quyền và cổng sau thay đổi. | **14**: ADR-0071 a/f/h/k; ba chỗ protocol; prompt handoff; sáu adapter work-packet/cross-review/land của hai nền | — | Sạch về phạm vi đồng bộ | — |
| `chuyen-tiep-canon-va-mo-cong-goi` | Chuyển tiếp không dùng bộ mã và validator không tương thích. | **6**: mục Chuyển tiếp, `_canon`, kiểm miền canon, `lenh_goi`, ngoại phạm vi công cụ, ghi nhận PR nền cũ | — | Không finding; trạng thái remote chưa đo | — |
| `lua-chon-phan-b-va-tham-quyen` | Lựa chọn B, write set, nâng trần và quyền phải tường minh, có cùng cách hiểu. | **7**: hai lựa chọn, phép chép lease, write set, `nang_tran`, luật dừng, phạm vi E | — | Sạch trên đặc tả và lịch sử Git được cấp | — |

**C01 — P2 — `lo-vai-va-danh-tinh-hai-cong`: phần B chưa chốt danh tính Codex tối thiểu để đi hết vòng review.**

Chỗ trong đặc tả: [B1–B2](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/BIEN-NHAN-DEEPSEEK-r1.md:58), cùng các hàng nghiệm thu B1/B2 tại dòng 149–150.

B1 giữ luật Codex hiện hành, trong đó surface/transport có thể vắng ở cửa lease. Nhưng cửa ghi review ADR-0054 bắt buộc hai giá trị ấy có trong ngữ cảnh lease. Vì vậy, điều phối có thể cấp và ghi một lease được cả hai cửa nhận, chạy review đúng danh tính thực tế, rồi không ghi được kết quả.

Bằng chứng:

- [`_kiem_capability_khai`](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/lease_publish.py:142) chỉ bắt buộc đủ trường khi `required=True`; đường Codex không bật điều kiện đó.
- [`_du_dieu_kien_approve`](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop.py:2981) đòi surface và transport trong lease khác `None`.
- Đã chạy chuỗi lệnh thật trên A+B, không sửa tay state. Bỏ riêng `reviewer_execution_surface`, riêng `reviewer_transport`, hoặc cả hai: `record-lease` đều **rc=0**; `record-review` lần lượt **rc=11** với `['surface']`, `['transport']`, `['surface', 'transport']`; state giữ nguyên byte. Xem [probe.log:31](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/c9bb8ce5/probe.log:31).
- Đối chứng đủ trường, chỉ thiếu họ để dùng mặc định `openai`, và `codex_service/machine` đều đi hết với **rc=0**.

Đây là khoảng thiếu của hợp đồng B: làm đúng luật giữ nguyên vẫn tạo được lease mới không thể hoàn tất review ở lane này.

Đề xuất vá cả lớp tại B1–B2: xác định một hợp đồng danh tính Codex dùng xuyên suốt vòng đời. Khuyến nghị yêu cầu surface/transport tường minh cho reviewer Codex của packet DeepSeek, áp đối xứng cho lease Executor và Reviewer; giữ khả năng suy họ `openai`. Nêu rõ phạm vi ngoại lệ so với metadata legacy tùy chọn.

Ca khóa: ma trận hai vai lease × thiếu từng trường/cả hai × CLI/Desktop/service; thêm chuỗi lệnh tới `record-review`. Đột biến bỏ yêu cầu surface hoặc transport phải làm đúng ca thiếu trường đỏ; các ca đủ trường và lease legacy ngoài DeepSeek vẫn xanh. Rủi ro cần canh là vô tình siết toàn bộ lease Codex cũ.

**C02 — P3 — `lo-vai-va-danh-tinh-hai-cong`: bản thử chưa chuẩn hóa provider trước khi suy họ mặc định.**

Chỗ trong đặc tả: [A2, dòng 48](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/BIEN-NHAN-DEEPSEEK-r1.md:48).

Đặc tả đã nói đúng: không phân biệt hoa thường và executor chỉ khai provider DeepSeek vẫn hợp lệ. Bản thử `casefold()` provider khi kiểm vai, nhưng fallback sang `_giai_ho_va_bc` vẫn tra bảng mặc định bằng chuỗi chưa đổi hoa thường.

Bằng chứng: cùng một biên nhận hợp lệ, `provider: deepseek` không khai họ trả `[]`; đổi thành `" DeepSeek "` hoặc `"DEEPSEEK"` sinh lỗi “provider … mà họ model là `['']`”. Tái hiện ở cả khối executor lẫn `executor_provider` top-level: [probe.log:1](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/c9bb8ce5/probe.log:1). Cơ chế nằm ở [bản thử, dòng 508–509](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/BIEN-NHAN-DEEPSEEK/ban-thu-AB.patch:508) và fallback nền tại `ops/bien_nhan_v2.py:719`.

Đề xuất chuẩn hóa thống nhất trước phép suy họ mặc định. Bổ sung đối chứng hoa/thường và khoảng trắng, không khai họ, ở cả hai nguồn và mọi mức assurance; đột biến bỏ chuẩn hóa ở fallback phải làm các ca ấy đỏ. Canh hồi quy bằng tập biên nhận lịch sử. **Xếp P3 vì lỗi thuộc bản thử, đặc tả đã yêu cầu đúng.**

**Đã kiểm và sạch**, với lệnh và mã thoát thực tế:

| Phép kiểm | Kết quả |
|---|---|
| `git apply` hai bản thử; `git diff --numstat` | rc=0; A: **6 tệp, +217**; A+B: **8 tệp, +274**. Classifier đều `sensitive`. |
| `python -B run_selected.py <A hoặc AB>` | rc=0; A **10/10**, A+B **11/11**, không skip. Phủ hai lane review, mở lại hai nguyên nhân, accept có/không P3 connector. |
| `python -B run_mutants.py` | rc=0; **7/7** đột biến chọn lọc giết đúng ca, đối chứng xanh. |
| `python -B ops/lease_publish_test.py --chi-ca=t312` | rc=0; **1/1 ca**, **41/41 đột biến**. |
| Hai ca WP1174: `wp1174_lifecycle_scoped_lifecycle`, `wp1303_target_context` | rc=0; **2/2**, không skip. Đây là hồi quy context, không chứng minh enrollment DeepSeek thật. |
| `python -B check_static.py` | rc=0; **352/352** biên nhận giữ nguyên kết quả `_thieu` và tra họ; không có biên nhận DeepSeek lịch sử. Regex `goi` nhận bản mới, từ chối bản bị ngắt dòng. |
| `doctrine-scan`, `adr-song`, `git diff --check` trên A và A+B | Từng lệnh rc=0; 20 tệp doctrine sạch; 70 ADR khớp 70 dòng định tuyến. |

Script và log nằm tại [thư mục bằng chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/c9bb8ce5). Ca Codex mới cũng xác nhận `codex_review_calls_used=1`; không thấy mất bộ đếm do mở B. Lựa chọn `phan_b`, khối nâng trần có điều kiện và mã E phù hợp phạm vi đã khai.

**Không đo được hoặc chưa đạt:**

- `python -B ops/bien_nhan_v2_test.py` trên A+B **rc=1: 100/103 ca**, dù **165/165 đột biến thường** và **2/2 tự kiểm** đạt. Ba ca `c14`, `c40`, `c76` thiếu bằng chứng Git; chạy chọn lọc trên nền cũng đỏ vì thiếu object của `wp1287-claude-H4.receipt.yaml`. Bản sao thử còn thiếu ref mặc định cho một số phép ancestry. Không coi T1 đã đạt.
- Bare Ruff 0.17.8 trên sáu tệp Python liên quan: **rc=1, 17 lỗi** trên nền, A và A+B; không thêm chẩn đoán sau đối chiếu dịch dòng. Đây là delta bằng 0, không phải lint sạch.
- `not_run`: Windows, CI, toàn bộ packet-loop và bảng đột biến của nó, toàn bộ lease suite, `ci_dang_ky_test.py`, toàn bộ `deepseek_ban_va_test.py`.
- Không gọi mạng nên chưa xác minh lại lease, PR đang mở, thứ tự land thực tế hoặc độ mới của `origin/master`. Hai OID chọn trần có mặt đúng trong lịch sử first-parent cục bộ; không chứng minh ref vừa fetch.
- Không đọc nội dung các vùng bị chỉ dẫn cấm; kiểm đầu/cuối không chứng minh toàn bộ lịch sử thao tác.

KET_LUAN: changes_requested

# ADR-0071: DeepSeek làm Executor, chỉ soạn bản vá

- **Trạng thái:** Accepted (2026-12-25, chủ kho `ducthangho` duyệt `spec_hash` `b00a93c129b63942059e74ffe1577bb978672c30e60116ea3d3df19129d78186` của đặc tả `PROVIDER-DEEPSEEK-THI-CONG` r3 trên Issue #1899: https://github.com/ducthangho/tra-luat/issues/1899#issuecomment-8054553651)

## Bối cảnh

Chủ kho muốn DeepSeek đứng tên Executor cho packet nhỏ. Phép đo trên Issue #1899: 14/18 lượt đạt; bốn packet sửa nhỏ đạt 12/12.
`ADR-0045` cho phép Executor ngoài mặc định khi chủ kho chỉ định từng lease. ADR này mở thêm một ngoại lệ như vậy.

## Quyết định

a. **Cách làm.** DeepSeek nhận văn bản và trả bản vá. Nó không chạy lệnh, không có quyền vào kho, không đọc tệp ngoài thứ được
   gửi. Bộ bốn duy nhất hợp lệ: provider `deepseek`, họ `deepseek`, surface `api_ban_va`, transport `machine`.
b. **Ai áp bản vá.** Phiên Claude áp nguyên văn, chạy test, commit, gửi lại log. Cần sửa tay một chữ thì packet không còn là của
   DeepSeek: dừng; việc còn lại chờ lease mới cho Claude, cấp theo §4 protocol.
c. **Số lần gọi.** Mỗi lease tối đa ba lời gọi DeepSeek: một lần soạn, hai lần sửa, tính cả lần sửa sau review. Hết mà chưa đạt
   thì dừng như điều b. Yêu cầu bị từ chối bằng HTTP 4xx (trừ 408, 499), hoặc không nối được tới API, không tính là một lời gọi; mọi
   trường hợp khác đều tính, kể cả lỗi 5xx, câu trả lời bị cắt, hay đường truyền đứt trong hoặc sau khi gửi (#1927).
d. **Gửi gì.** Gửi kèm mọi ADR mà đặc tả viện dẫn. Vòng sửa chạy mọi ca cũ của tệp test trong write set, không chỉ ca mới. Chỉ gửi
   nội dung đã có trên kho công khai và log test đã qua `scripts/pkg_secret_scan.py`; không gửi bí mật, hồ sơ dự thảo hay tài liệu nội bộ.
e. **Cỡ việc.** Trần 100 dòng áp cho số dự kiến. Dòng thêm thật ghi vào evidence; vượt thì ghi rõ, không tự dừng.
f. **Điều kiện lease.** Lease Executor khai `du_kien_dong_them` (số nguyên 1 tới 100), `chi_dinh_executor: deepseek@ADR-0071` và
   `reviewer`. Reviewer của packet chỉ có các cấu hình sau, ở cả lease Executor lẫn lease Reviewer; `human` chỉ ở lease Reviewer:

   | Reviewer | Bề mặt | Vận chuyển | `assurance_target` |
   |---|---|---|---|
   | `google_antigravity` | `antigravity` | `machine/local` | `cross_approved` |
   | `codex` | `codex_cli`, `codex_desktop`, `codex_service` | `machine` | `cross_approved` |
   | `human` | `manual_audit` | `human` | `human_audited` |

   Trường nào vắng, rỗng hay khác bảng đều bị từ chối, kể cả bí danh như `openai_codex`. Họ của `codex` được vắng, suy ra `openai`.
   Trường danh tính, `role` và `assurance_target` nào của lease `deepseek` đã khai thì phải là chuỗi không rỗng, không thừa khoảng trắng hai đầu.
   Vế `codex` do chủ kho chọn ở #1992; lượt Codex ấy vẫn tính vào trần lời gọi và phần Codex như mọi packet.
   Mỗi lease `deepseek` cần chủ kho chỉ định riêng (hỏi theo mã E2 của `ADR-0067`); phiên điều phối không cấp nó theo uỷ quyền
   thường trực, không tự điền `chi_dinh_executor`; `granted_on_instruction` trỏ comment chỉ định. Ngân sách DeepSeek nằm ngoài
   mẫu số Claude cộng Codex của `ADR-0041`: tỷ lệ 70/30 của cặp ấy giữ nguyên. Claude vẫn là Executor mặc định.
g. **Người đọc lại.** Lượt duyệt merge của chủ kho neo SHA (`ADR-0060` M7) là lượt đọc lại mà `ADR-0045` đòi. Câu hỏi
   duyệt mang mã E2, vì quyền ấy chỉ chủ kho có; packet chạm E4 hay E5 thì mang mã đó. Packet DeepSeek không đi đường tự merge
   của `ADR-0067`.
h. **Khi nào dùng được.** Không cấp lease `deepseek` trước khi hai packet kế tiếp land: công cụ (#1927), rồi biên nhận (#1991). Điều kiện ấy đủ
   từ khi #1991 land. Từ đó packet DeepSeek đi `record-review`, `mo-lai`, `accept` như mọi packet; ở lane `ADR-0054`, biên nhận khai executor
   sai provider hay sai họ bị từ chối mã 11.
i. **Xem lại.** Sau ba packet DeepSeek đã land hoặc đã dừng, chủ kho xem lại: giữ hay thu quyền của executor này (mã E5).
   Trước đó không cấp lease thứ tư.
k. **Cổng nào đọc.** Bộ bốn, vai và điều f (trừ vế chủ kho chỉ định và vế ngân sách): `_kiem_deepseek` của `ops/lease_publish.py`;
   `_ds_hop_le`, `init`, `record-lease` và `begin-attempt` của `.claude/dev/packet_loop.py`. Riêng `assurance_target`: `init` không có
   trường ấy; `record-lease` chặn qua `lease_publish.py check`, `_ds_hop_le` đọc lại trong state. Điều a, vế một vai và vế provider
   viết đúng `deepseek`, đi cùng họ trong biên nhận: `_thieu` của `ops/bien_nhan_v2.py`, mọi mức assurance (#1991).
   Từ #1927, `ops/deepseek_ban_va.py` đọc: điều b, vế áp nguyên văn (`kiem`); điều c; điều d, vế
   gửi kèm ADR, vế nội dung lấy từ commit trên origin và vế quét log; điều e, vế đếm dòng thêm thật (`kiem` in ra, phiên chép vào
   evidence); điều h, `goi` dừng khi `HO_CANON` trên master chưa có họ `deepseek`. Các vế ấy chỉ giữ được khi phiên gọi API qua công cụ,
   không bỏ hay xoá biên nhận, và chạy `kiem` trên đúng commit cuối trước khi hỏi duyệt merge, vì không cổng merge nào gọi nó. Còn lại
   là kỷ luật, 0 cổng: ba điều kiện vừa nêu; kho có đang công khai không; bí mật trong đặc tả đã đẩy lên nhánh lease, hay ngoài các mẫu
   bộ quét biết; chạy mọi ca cũ; hai vế trừ ra của điều f; điều g, i; phần khác của điều a, b, h.

## Giới hạn

`chi_dinh_executor` là lời khai trong lease; cổng không chứng minh được chủ kho đã gõ dòng ấy. `du_kien_dong_them` là ước lượng;
cổng không so với diff thật.

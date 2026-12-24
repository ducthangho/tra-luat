VERDICT: changes_requested

## Thông tin lượt review

- **Đối tượng:** [dkmt-hostd-danh-tinh-tien-trinh-r1.md](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md)
- **Băm SHA-256 đặc tả (như được giao — phiên chỉ đọc không chạy lệnh terminal nên KHÔNG tự tính băm):** `3498ef0ae3d3213d30c8fb74f7a0984b81ae77e3856c4f3aedeef0d99375ca07`
- **Commit kho (như được giao, không tự chạy `git rev-parse`):** `28157de0d3e9822e2260205ab676ddad3db98324`
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (độc lập, chỉ đọc, không chạy shell, không ghi tệp).
- **Tổng hợp:** 6 lớp mở (`5` lớp mức `P1`, `1` lớp mức `P2`), 14 biểu hiện (`S01`–`S14`), `0` P0, `9` P1, `5` P2, `0` P3.

---

## Bảng lớp

| `class_slug` | Mức cao nhất còn mở | Số biểu hiện | `finding_ids` | Trạng thái |
|---|---:|---:|---|---|
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | P1 | 2 | `S01`, `S02` | `mo` |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | P1 | 3 | `S03`, `S04`, `S05` | `mo` |
| `chuyen-tiep-va-chuan-hoa-duong-dan` | P1 | 2 | `S06`, `S07` | `mo` |
| `vong-doi-tat-tien-trinh-va-tien-trinh-con` | P1 | 2 | `S08`, `S09` | `mo` |
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | P1 | 2 | `S10`, `S11` | `mo` |
| `tuan-thu-luat-dac-ta-va-quan-tri` | P2 | 3 | `S12`, `S13`, `S14` | `mo` |

---

## Chi tiết từng finding

### Lớp 1 — `dong-bo-tep-trang-thai-va-thu-tu-tat` (P1)

#### S01 · P1 · `dong-bo-tep-trang-thai-va-thu-tu-tat`
- **Chỗ trong đặc tả:** [dkmt-hostd-danh-tinh-tien-trinh-r1.md](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L34-L38) (§2.1), [L71-L75](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L71-L75) (§2.5), [L88](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L88) (§4).
- **Cơ chế hỏng cụ thể (gây hậu quả a, b, c):**
  1. **Cuộc đua giữa các tiến trình/luồng Rust ghi tệp trạng thái (mất `tunnelStartId`/`tunnelPid`, mất `connectToken`, sinh 2 tunnel):** `save_host_state` không dùng `FileLock` (dù `osutil::FileLock` đã được import sẵn) và không đọc-gộp-ghi (read-modify-write). Trong mã nền:
     - `cmd_start` đọc `latest = read_host_state` một lần rồi chờ `resolve_port_url` tới 4 giây trước khi gọi `save_host_state(&latest)` — đúng lúc `supervise_tunnel` trong daemon mới vừa sinh `devtunnel` và ghi `tunnelPid`/`tunnelStartId`. `cmd_start` ghi đè `tunnelPid` về 0/cũ và xoá `tunnelStartId`, làm `stop` bỏ sót tunnel sống còn `refresh-token`/lượt sau mở tunnel thứ hai **(c)**.
     - `run_supervise_daemon` tạo một `Arc<Mutex<HostState>>` duy nhất trong RAM lúc khởi động, không bao giờ đọc lại đĩa. Khi Scheduled Task chạy `cmd_refresh_token` xoay `connectToken` mới và lưu đĩa, lần ghi kế tiếp của `supervise_tunnel` (khi đổi tuyến proxy, tunnel tự khởi động lại, hoặc khi nâng cấp `tunnelStartId` từ §2.3!) hay `rotate_token` sẽ **ghi đè token mới bằng token hết hạn trong RAM**, làm máy mất kết nối từ xa **(b)**. Ngược lại, trong 8 giây `cmd_refresh_token` gọi `mint_connect_token`, nếu `supervise_tunnel` đổi `tunnelPid`/`tunnelStartId`, `cmd_refresh_token` sẽ ghi đè lại `tunnelPid`/`tunnelStartId` cũ **(c)**.
  2. **Xen kẽ giữa bản PowerShell và bản Rust (và lời khai sai ở §4):** §4 khẳng định *"Bản PowerShell: không sửa. Nó tự đúng lại khi Rust ghi giờ thật."* Thực tế mã nền cho thấy 4 lỗ không tự đúng lại:
     - `devtunnel-host.ps1` nhánh `stop` chỉ tắt `-ExpectedNamePattern 'node'` (không khớp `dkmt-hostd`), nhưng vẫn đặt `mcpPid = 0` và `mcpStartFileTimeUtc = 0` rồi ghi lại `$state` **giữ nguyên `mcpStartId` khác rỗng** trong khi `dkmt-hostd` vẫn sống **(c)**.
     - `devtunnel-host.ps1` nhánh `start` dựng `[pscustomobject]` mới gồm 12 trường cố định, **làm rớt `mcpStartId`, `tunnelStartId`, `transportMode`, `allowedHosts`**.
     - `devtunnel-host.ps1` `Save-HostState` ghi bằng `File::WriteAllText` không khoá, không nguyên tử (cắt tệp về 0 byte giữa chừng) — Rust đọc xen lúc đó nhận `None` và có thể coi như chưa có state (mở tunnel mới).
     - Khi Rust gặp lỗi đọc mã khởi động theo §2.1 gạch 5 và ghi `*StartFileTimeUtc = 0`, `Test-ProcessAlive` của PowerShell bỏ qua luôn phép so giờ (`if ($ExpectedStartFileTimeUtc -gt 0)`), biến PID đó thành **tắt mù theo tên** nếu nhánh PS chạy **(a)**.
- **Bằng chứng:** [supervisor.rs:13](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L13), [L91-L107](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L91-L107), [L886-L896](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L886-L896), [L971-L972](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L971-L972), [L1110-L1116](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L1110-L1116), [L1145-L1149](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L1145-L1149), [L1173-L1177](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L1173-L1177); [devtunnel-host.ps1:179-196](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/scripts/devtunnel-host.ps1#L179-L196), [L471-L478](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/scripts/devtunnel-host.ps1#L471-L478), [L656-L672](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/scripts/devtunnel-host.ps1#L656-L672), [L1083-L1099](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/scripts/devtunnel-host.ps1#L1083-L1099).
- **Đề xuất sửa cho cả lớp:**
  - *Vá ở đâu:* §2.1, §2.5 và §4 của đặc tả (thêm hợp đồng cập nhật tệp trạng thái; đính chính lời khai về PowerShell ở §4).
  - *Vá thế nào:* Bắt buộc mọi lệnh Rust sửa `dkmt-host-state.json` đi qua một hàm cập nhật theo trường (`update_host_state(path, |st| ...)`) giữ `FileLock::acquire` suốt chu kỳ **đọc lại từ đĩa → chỉ sửa đúng các trường vai trò này sở hữu (`url`, `connect_token`, `mcp_*`, hoặc `tunnel_*`) → ghi nguyên tử**, không bao giờ giữ khoá trong lúc gọi mạng (`mint_connect_token`, `resolve_port_url`). Ở §4, sửa câu *"Nó tự đúng lại..."* thành khai trung thực: chỉ nhánh uỷ quyền sang `dkmt-hostd.exe` và việc kiểm `tunnelPid` khi giờ > 0 là đúng; nhánh dự phòng `DKMT_FORCE_PS_HOST=1` vẫn có 4 giới hạn trên (không trộn chạy song song hai nhánh; xử lý ở packet riêng nếu cần).
  - *Ca test / đột biến khoá nó:* Ca test 2 luồng/2 lần cập nhật đồng thời (một bên đổi `connectToken`, một bên đổi `tunnelPid`+`tunnelStartId` trên cùng tệp) khẳng định không bên nào làm mất trường của bên kia; đột biến bỏ `FileLock` hoặc bỏ bước đọc lại từ đĩa trước khi lưu làm ca đỏ.
  - *Bản vá có thể đẻ ra gì:* Tranh chấp `FileLock` quá hạn chờ nếu tiến trình khác treo khi giữ khoá (vốn đã có ngưỡng thu hồi khoá cũ 15s ở [osutil.rs:17](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/common/osutil.rs#L17)); cần tránh gọi mạng trong thân closure giữ khoá.

#### S02 · P1 · `dong-bo-tep-trang-thai-va-thu-tu-tat`
- **Chỗ trong đặc tả:** [dkmt-hostd-danh-tinh-tien-trinh-r1.md](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L71-L72) (§2.5 `stop` và `start`).
- **Cơ chế hỏng cụ thể (gây hậu quả b, c):**
  1. **Chuyển `devtunnel` → `direct` tắt ngược thứ tự:** Trong `cmd_start`, nhánh `if direct` tắt `tunnel_pid` **trước** khi kiểm tra và tắt `mcp_pid`. Khi cầu nối cũ (`dkmt-hostd supervise`) vẫn đang sống, luồng `supervise_tunnel` của nó phát hiện `devtunnel` chết và **sinh lại một `devtunnel host` mới sau 3 giây** — cổng vẫn công khai **(c)**; còn nếu `mcp_pid` sau đó ra `KhongRo` khiến `cmd_start` dừng lỗi, `tunnel_pid` đã bị tắt mất rồi, làm máy **mất đường điều khiển từ xa** **(b)** trong khi cầu nối `direct` mới cũng chưa chạy.
  2. **`cmd_start` tạo/đổi tunnel trước tiền kiểm:** `ensure_tunnel` chạy ở đầu `cmd_start` (có thể tạo tunnel mới, lưu đĩa, xin token) **trước** khi kiểm `mcp_pid` (`KhongRo`) và cổng `127.0.0.1:<port>`, vi phạm cam kết dừng sớm không làm thay đổi trạng thái.
  3. **`cmd_stop` khi `mcp_pid` là `KhongRo` còn `tunnel_pid` là `CuaMinh`:** §2.5 nói *"Một vai `KhongRo` không ngăn xử lý vai kia."* Nếu `mcp_pid` thực chất là `dkmt-hostd supervise` đang chạy ở đường dẫn khác (nên bị xếp `KhongRo`) và không bị tắt, việc `stop` vẫn tắt `tunnel_pid` rồi thoát lỗi khiến luồng `supervise_tunnel` trong `mcp_pid` lập tức **hồi sinh `devtunnel` mới** và ghi đè lại `tunnelPid` 3 giây sau **(c)**.
- **Bằng chứng:** [supervisor.rs:843-868](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L843-L868), [L933-L943](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L933-L943), [L1120-L1134](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L1120-L1134).
- **Đề xuất sửa cho cả lớp:**
  - *Vá ở đâu:* §2.5 (`stop`, `start`).
  - *Vá thế nào:* Quy định tường minh thứ tự hai pha: (i) **Pha kiểm trước khi tắt**: trong `start` (nhất là chuyển `devtunnel` → `direct`), kiểm cả `mcp_pid` lẫn `tunnel_pid` trước mọi hành động phá huỷ hay `ensure_tunnel`; bất kỳ vai nào cần tắt mà `KhongRo` thì dừng ngay, không tắt vai kia và không sửa tệp trạng thái; (ii) **Thứ tự tắt bắt buộc**: luôn tắt và chờ chết **`mcp_pid` (supervisor) TRƯỚC**, rồi mới tắt `tunnel_pid` (để không còn luồng nào hồi sinh tunnel); (iii) Trong `stop`, nếu `mcp_pid` là `KhongRo` và tên ảnh là `dkmt-hostd` (có thể đang giám sát tunnel), ghi rõ cảnh báo rằng tắt `tunnel_pid` có thể bị supervisor cũ mở lại trừ khi dừng `mcp_pid` trước (hoặc chỉ tắt `tunnel_pid` kèm cảnh báo rõ).
  - *Ca test / đột biến khoá nó:* Ca test `cmd_start --transport-mode direct` với `mcp_pid == KhongRo` và `tunnel_pid == CuaMinh` khẳng định `tunnel_pid` **vẫn sống** và tệp trạng thái giữ nguyên cả hai PID; ca thứ tự tắt chứng minh `mcp_pid` chết trước `tunnel_pid`; đột biến giữ nhánh `if direct { stop(tunnel) }` trước kiểm `mcp_pid` làm ca đỏ.
  - *Bản vá có thể đẻ ra gì:* Trong `cmd_start` chế độ `devtunnel`, nếu chuyển `ensure_tunnel` xuống sau khi tắt cầu nối cũ thì trường hợp `ensure_tunnel` lỗi mạng sẽ để cầu nối cũ đã bị tắt — nên thứ tự đúng là: kiểm `mcp_pid` (và `tunnel_pid` nếu `direct`) có `KhongRo` không → kiểm/chuẩn bị `ensure_tunnel` (khi `devtunnel`) → tắt `mcp_pid` → tắt `tunnel_pid` (nếu `direct`) → kiểm cổng → sinh mới.

---

### Lớp 2 — `mac-ket-khong-ro-va-tu-dong-hoi-phuc` (P1)

#### S03 · P1 · `mac-ket-khong-ro-va-tu-dong-hoi-phuc`
- **Chỗ trong đặc tả:** [dkmt-hostd-danh-tinh-tien-trinh-r1.md](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L42-L50) (§2.2), [L65](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L65) (§2.4), [L72](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L72) (§2.5).
- **Cơ chế hỏng cụ thể (gây hậu quả b, d và tự mâu thuẫn §2.2 ↔ §2.4):**
  1. **Mất điều khiển từ xa vĩnh viễn sau khi khởi động lại máy (Windows & Linux):**
     - Trên Windows, sau khi máy khởi động lại, các PID trước đó trong `dkmt-host-state.json` (kể cả tệp mới đã có `mcpStartId = "windows:..."`) rất dễ bị hệ điều hành cấp lại cho tiến trình `SYSTEM`, dịch vụ nâng quyền hoặc Protected Process Light (`MsMpEng.exe`, `csrss.exe`, `lsass.exe`, `svchost.exe`). Khi `HKCU\...\Run` tự chạy `start` lúc đăng nhập (hoặc watchdog 6 giờ chạy `refresh-token` → `start`), `OpenProcess` trả `ERROR_ACCESS_DENIED`. Theo §2.2 dòng 50 (*"Chỉ `ERROR_INVALID_PARAMETER` ... mới được đọc thành 'đã chết'; lỗi quyền truy cập là `KhongRo`"*), `start` kết luận `KhongRo`, **từ chối khởi chạy host mãi mãi**, khiến máy mất hoàn toàn đường điều khiển từ xa **(b, d)**.
     - Trên Linux, sau khi khởi động lại, nếu PID cũ rơi vào tiến trình `root` dưới `hidepid=2` hoặc không đọc được `/proc/<pid>/stat` (`EACCES`), việc đọc `/proc/<pid>` trước khi so `boot_id` trong `linux:<boot_id>:<starttime>` cũng biến ca **chắc chắn khác boot** (`KhongCon`) thành **`KhongRo`**.
  2. **Tự mâu thuẫn §2.2 ↔ §2.4 về quyền mở handle trên Windows:** §2.2 đòi *"Một hàm duy nhất trả lời cho cả ba nơi dùng (tắt, nhận lại tunnel, `status`)"*, còn §2.4 đòi *"mở một handle, kiểm tên, đường dẫn, giờ trên handle ấy, gọi `TerminateProcess` rồi chờ chết"*. Nếu hàm chung đó xin quyền `PROCESS_TERMINATE | SYNCHRONIZE | PROCESS_QUERY_LIMITED_INFORMATION` ngay từ đầu cho cả `status`/`supervise_tunnel`/`start`, mọi tiến trình nâng quyền hoặc dịch vụ `SYSTEM` (vốn **mở được** bằng `PROCESS_QUERY_LIMITED_INFORMATION` để đọc tên `svchost.exe` ⇒ `KhongCon`) đều bị `ERROR_ACCESS_DENIED` ⇒ `KhongRo` oan.
- **Bằng chứng:** [supervisor.rs:444-476](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L444-L476), [L945-L964](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L945-L964); [devtunnel-host.ps1:674-696](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/scripts/devtunnel-host.ps1#L674-L696), [L837-L886](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/scripts/devtunnel-host.ps1#L837-L886).
- **Đề xuất sửa cho cả lớp:**
  - *Vá ở đâu:* §2.1, §2.2, §2.4.
  - *Vá thế nào:*
    1. **So mốc khởi động hệ điều hành TRƯỚC khi mở tiến trình:** Trên Linux, nếu `*StartId` mang `boot_id` khác `/proc/sys/kernel/random/boot_id` hiện tại ⇒ trả ngay `KhongCon` mà không mở `/proc/<pid>`. Trên Windows, hoặc gắn thêm dấu boot (hoặc kiểm tra khi gặp `ERROR_ACCESS_DENIED`: tra tên ảnh qua `CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS)` vốn không cần quyền Admin — nếu PID đó có tên ngoài danh sách cho phép như `svchost.exe`/`MsMpEng.exe`/`System` thì chứng minh được là `KhongCon`, không phải `KhongRo`; chỉ khi trùng tên trong danh sách cho phép hoặc không tra được mới giữ `KhongRo`).
    2. **Tách quyền mở handle giữa nhánh chỉ-đọc và nhánh tắt, dùng chung một hàm phân loại thuần:** Nhánh chỉ-đọc mở bằng `PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE`; nhánh tắt mở bằng `PROCESS_QUERY_LIMITED_INFORMATION | PROCESS_TERMINATE | SYNCHRONIZE`, nếu gặp `ERROR_ACCESS_DENIED` thì hạ xuống mở `PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE` (và `Toolhelp32` nếu vẫn bị chặn) để chứng minh `KhongCon` nếu có thể — chỉ khi thực sự thuộc `CuaMinh` mà không có quyền `PROCESS_TERMINATE` (hoặc không đọc được tên/giờ) mới trả `KhongRo`.
  - *Ca test / đột biến khoá nó:* (i) Linux: tiêm `boot_id` cũ cùng đường đọc `/proc/<pid>` trả `EACCES` ⇒ vẫn `KhongCon`; (ii) Windows: tiêm `OpenProcess(TERMINATE)` trả `ERROR_ACCESS_DENIED`, trong khi `QUERY_LIMITED` hoặc bảng tiến trình trả tên `svchost.exe` ⇒ `KhongCon`, còn trả tên `dkmt-hostd.exe` ⇒ `KhongRo`. Đột biến gộp mọi `ERROR_ACCESS_DENIED` thẳng thành `KhongRo` mà không hạ quyền/tra tên làm ca đỏ.
  - *Bản vá có thể đẻ ra gì:* Dùng `CreateToolhelp32Snapshot` chỉ lấy tên ngắn, không lấy đường dẫn đầy đủ — chỉ được dùng để **loại trừ** (`tên ∉ danh sách cho phép ⇒ KhongCon`), tuyệt đối không dùng để kết luận `CuaMinh` hay tắt tiến trình.

#### S04 · P1 · `mac-ket-khong-ro-va-tu-dong-hoi-phuc`
- **Chỗ trong đặc tả:** [dkmt-hostd-danh-tinh-tien-trinh-r1.md](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L73) (§2.5 `Nhận lại tunnel`) mâu thuẫn với [L99](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L99) (§5 mục tiêu 4) và [L71-L72](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L71-L72).
- **Cơ chế hỏng cụ thể (gây hậu quả b, c và tự mâu thuẫn mục tiêu 4):**
  §2.5 dòng 73 viết: *"`supervise_tunnel`: chỉ `CuaMinh` mới được nhận lại. `KhongCon` hoặc `KhongRo` thì mở tunnel mới, không tắt tiến trình lạ."* Nếu `tunnelPid` thực sự là `devtunnel host <tid>` đang chạy nhưng rơi vào `KhongRo` (ví dụ: tệp cũ cài ở đường dẫn khác `find_executable`, hoặc lỗi đọc tạm thời), `supervise_tunnel` sẽ:
  1. sinh **tunnel thứ hai** trên **cùng `tunnelId` `<tid>`** ⇒ để lại hai tiến trình `devtunnel` **(c)**, tranh chấp host cùng tunnel trên relay của Microsoft (có thể làm tunnel mới chết lặp mỗi 3 giây hoặc gián đoạn phiên đang mở **(b)**);
  2. ghi đè `guard.tunnel_pid = child.id()` vào tệp trạng thái ([supervisor.rs:1110-1116](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L1110-L1116)), **làm mất vĩnh viễn PID của tunnel thứ nhất** — trái thẳng mục tiêu 4 (*"Không chứng minh được thì báo rõ và không mất dữ liệu"*), khiến `cmd_stop` về sau không thể dừng tunnel đầu tiên.
- **Bằng chứng:** [supervisor.rs:1075-1117](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L1075-L1117); [dkmt-hostd-danh-tinh-tien-trinh-r1.md:73, 99](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L73).
- **Đề xuất sửa cho cả lớp:**
  - *Vá ở đâu:* §2.5 (`Nhận lại tunnel`, `start`, `status`).
  - *Vá thế nào:* Chọn rõ một trong hai thiết kế nhất quán (không đánh lận): (i) **Khuyến nghị (an toàn tuyệt đối, đóng hẳn hậu quả c và giữ mục tiêu 4):** `supervise_tunnel` chỉ mở tunnel mới khi `KhongCon`; khi `KhongRo`, **không mở tunnel mới, không ghi đè `tunnelPid`**, ghi cảnh báo rõ ra stderr (và có thể để `status` vẫn báo `TunnelReady: false`), hoặc `cmd_start` ở chế độ `devtunnel` cũng chặn sớm trước khi sinh supervisor nếu `tunnelPid` là `KhongRo`; (ii) **Hoặc** nếu chủ kho chấp nhận mở tunnel mới khi `KhongRo` để ưu tiên giữ online (b), thì phải **giữ lại** thông tin PID cũ (không ghi đè mất dấu) hoặc khai tường minh rủi ro "có thể để lại 2 tunnel" là đánh đổi chấp nhận ở §2.5 và §5 mục tiêu 4 (cần kiểm lại xem có đảo Q1–Q6 không — E3 nếu đụng quyết định đã chốt).
  - *Ca test / đột biến khoá nó:* Bổ sung nhánh `tunnel_pid == KhongRo` vào T7: xác nhận hành vi đúng hợp đồng đã chọn (không sinh tunnel thứ hai và giữ `tunnelPid` cũ nếu chọn phương án i); đột biến gộp `KhongRo` vào `KhongCon` trong `supervise_tunnel` làm ca đỏ.
  - *Bản vá có thể đẻ ra gì:* Với phương án (i), một tunnel cũ nằm khác đường dẫn sẽ làm `supervise_tunnel` chờ xử lý tay thay vì tự mở mới — nên cần đi kèm S05 (đường thoát `KhongRo` rõ ràng) và S07 (chuẩn hoá đường dẫn chặt).

#### S05 · P2 · `mac-ket-khong-ro-va-tu-dong-hoi-phuc`
- **Chỗ trong đặc tả:** [dkmt-hostd-danh-tinh-tien-trinh-r1.md](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L71-L72) (§2.5 `stop`, `start`), [L120](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L120) (T13).
- **Cơ chế hỏng cụ thể (gây hậu quả d):**
  Khi tệp trạng thái cũ có `mcpPid` (ví dụ cầu nối `node` trước đây với giờ `0` hoặc lệch) và sau khởi động lại máy PID đó bị cấp lại cho một `node.exe` **không liên quan** của người dùng (VS Code, Claude Code, ứng dụng dev), cả `stop`, `start` lẫn `refresh-token` đều kẹt vĩnh viễn ở `KhongRo`. Đặc tả chỉ viết chung chung *"nêu rõ ... cách xử lý bằng tay"* mà không định nghĩa quy trình thoát cho **hai trường hợp đối lập**:
  - (1) PID đó **đúng** là cầu nối/tunnel cũ của mình → người dùng dừng tiến trình đó rồi chạy lại `stop`/`start`;
  - (2) PID đó là **tiến trình của người khác** → người dùng **KHÔNG được tắt PID đó**; cách thoát duy nhất hiện nay là tự sửa tay `dkmt-host-state.json` (đặt `mcpPid: 0` hoặc `tunnelPid: 0` và xoá `*StartId`/`*StartFileTimeUtc`), vì CLI không có cờ giải phóng PID đã xác nhận là không phải của mình. Nếu thông báo lỗi chỉ xúi "tắt PID X bằng tay", chính hướng dẫn của chương trình có thể xúi người dùng tắt nhầm tiến trình của họ **(a)** hoặc làm họ kẹt **(d)**.
- **Bằng chứng:** [dkmt-hostd-danh-tinh-tien-trinh-r1.md:71-72](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L71-L72); [main.rs:28-40](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/main.rs#L28-L40) (không có cờ gỡ PID).
- **Đề xuất sửa cho cả lớp:**
  - *Vá ở đâu:* §2.5 (`stop`, `start`) và nội dung bắt buộc cho `references/devtunnel.md` ở T13.
  - *Vá thế nào:* Định nghĩa rõ nội dung hướng dẫn khi `KhongRo`: bước 1 — kiểm tra lệnh/đường dẫn của PID đang chạy; bước 2 — nếu đúng là cầu nối/tunnel cũ thì tắt nó rồi chạy lại; nếu là tiến trình khác thì **không tắt**, hãy sửa tệp trạng thái (nêu đường dẫn tệp trạng thái trong thông báo lỗi — không lộ bí mật/URL tunnel!) đặt `mcpPid`/`tunnelPid` về `0` và xoá `*StartId`/`*StartFileTimeUtc` tương ứng.
  - *Ca test / đột biến khoá nó:* Mở rộng T3 và T13 kiểm thông báo lỗi `KhongRo` có đủ vai, PID, tên chương trình, đường dẫn tệp trạng thái (hoặc hướng dẫn kiểm tra trước khi tắt, không xúi tắt mù), và không chứa `connectToken`/`localSecret`/`url`; đột biến bỏ hướng dẫn hoặc rò `localSecret` làm ca đỏ.
  - *Bản vá có thể đẻ ra gì:* In đường dẫn tệp trạng thái có tên người dùng cục bộ — an toàn (chỉ in trên chính máy host ra stderr, không rò bí mật).

---

### Lớp 3 — `chuyen-tiep-va-chuan-hoa-duong-dan` (P1)

#### S06 · P1 · `chuyen-tiep-va-chuan-hoa-duong-dan`
- **Chỗ trong đặc tả:** [dkmt-hostd-danh-tinh-tien-trinh-r1.md](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L28) (§1), [L72](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L72) (§2.5 `start`), [L125](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L125) (§6 Nghiệm thu cuối trên DESKTOP).
- **Cơ chế hỏng cụ thể (tự mâu thuẫn nội bộ + hỏng kịch bản nâng cấp thật):**
  Trong mã nền `cmd_start`:
  ```rust
  let reusable = mcp_ready(health.as_ref())
      && field("engine") == Some("rust-dkmt-hostd")
      && field("transport") == Some(mode)
      && prev_port == port;
  if !reusable { ... }
  ```
  và `/health` luôn trả `"engine": "rust-dkmt-hostd"` (không kiểm tra `mcpStartId` hay `hostVersion`/`build`). Do đó:
  1. **Nghiệm thu cuối trên DESKTOP ở §6 dòng 125 KHÔNG THỂ THAY CẦU NỐI:** bước 1 chạy `start` (chế độ `direct`, cổng `P`) ⇒ `rust-dkmt-hostd` khoẻ; bước 2 sửa tệp trạng thái thành dạng cũ có giờ lệch (cùng `port`, `localSecret`, `transportMode: direct`); bước 3 chạy `start` lại ⇒ `probe_local_health` trả `mcpReady: true`, `engine: "rust-dkmt-hostd"`, `transport: "direct"`, `prev_port == port` ⇒ **`reusable == true`** ⇒ `cmd_start` **BỎ QUA hoàn toàn nhánh `!reusable`**, không hề gọi hàm nhận diện §2.3, không thay cầu nối, và để nguyên tệp trạng thái ở dạng cũ!
  2. **Nâng cấp trên ASUS/DESKTOP thật cũng bỏ qua tương tự:** khi máy đang chạy bản `dkmt-hostd.exe` cũ (cũng trả `engine == "rust-dkmt-hostd"`), chạy `start` bằng bản mới sẽ dính `reusable == true` và **không thay bản cũ**, cũng không ghi `mcpStartId` hay `*StartFileTimeUtc` mới.
  3. Ngoài ra, nếu một `dkmt-hostd` từ đường dẫn khác đang nghe đúng cổng đó (nên `mcp_pid` là `KhongRo`) và trùng `localSecret`, `reusable == true` lọt qua luôn chốt `KhongRo` của §2.5.
- **Bằng chứng:** [supervisor.rs:855-873](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L855-L873); [http_server.rs:417-428](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs#L417-L428); [dkmt-hostd-danh-tinh-tien-trinh-r1.md:72, 125](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L72).
- **Đề xuất sửa cho cả lớp:**
  - *Vá ở đâu:* §2.5 (`start`) và §6 (Nghiệm thu cuối trên DESKTOP + bổ sung ca test trong `mod tests`).
  - *Vá thế nào:* Quy định tường minh điều kiện `reusable` trong §2.5: chỉ coi cầu nối hiện có là tái sử dụng được khi **vừa** qua các điều kiện `/health` hiện hành **vừa** `state.mcp_pid` đã có `mcpStartId` khác rỗng và được hàm §2.2 xác nhận là `CuaMinh` (còn nếu `mcpStartId` rỗng — tức tệp cũ đang cần nâng cấp — thì `reusable = false` để `start` thay cầu nối theo §2.3 và ghi mã khởi động mới; nếu muốn tối ưu khi đúng bản mới chỉ thiếu mã thì phải ghi rõ, không để mâu thuẫn với câu *"thay được cầu nối"* ở §6).
  - *Ca test / đột biến khoá nó:* Thêm ca test `cmd_start` chế độ `direct` trên tệp cũ giờ lệch khi `/health` giả trả `mcpReady: true, engine: "rust-dkmt-hostd", transport: "direct"` ⇒ xác nhận không dính `reusable` và đi vào đường thay cầu nối (hoặc cập nhật `mcpStartId`); đột biến giữ điều kiện `reusable` cũ không kiểm `mcpStartId`/`CuaMinh` làm ca đỏ.
  - *Bản vá có thể đẻ ra gì:* Mỗi lần chạy `start` trên tệp cũ (khi `mcpStartId` chưa có) sẽ khởi động lại cầu nối một lần duy nhất (ngắt ngắn kết nối đang mở trên máy đó) — đúng chủ đích nâng cấp một lần, các lần `start` sau đã có `mcpStartId` nên lại tái sử dụng bình thường.

#### S07 · P1 · `chuyen-tiep-va-chuan-hoa-duong-dan`
- **Chỗ trong đặc tả:** [dkmt-hostd-danh-tinh-tien-trinh-r1.md](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L56-L60) (§2.3 dòng 1–3).
- **Cơ chế hỏng cụ thể (gây hậu quả b, c, d):**
  1. **"Đường dẫn đầy đủ sau khi chuẩn hoá" không được đặc tả quy tắc chuẩn hoá**, dẫn đến sai khác nền tảng làm tiến trình thật của mình bị xếp oan `KhongRo` **(c, d)**:
     - *Tiền tố `\\?\` trên Windows:* `fs::canonicalize()` trên Windows luôn trả `\\?\C:\...` (chính [bridge.rs:106](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs#L106) đã ghi cảnh báo điều này), còn `QueryFullProcessImageNameW(h, 0, ...)` và `current_exe()` thường trả `C:\...` không có `\\?\`.
     - *Hoa/thường trên Windows:* `PathBuf == PathBuf` trong Rust phân biệt hoa thường trên Windows; khác chữ hoa/thường trong `USERPROFILE`/`PATH` so với NTFS thật từ `QueryFullProcessImageNameW` làm `find_executable` lệch đường dẫn.
     - *Symlink / junction / 8.3 short path:* Trên Linux `/proc/<pid>/exe` trả đường dẫn thực sau khi giải symlink, còn `find_executable` trả đường dẫn chưa giải symlink trong `PATH`.
     - *Thứ tự gỡ ` (deleted)` trên Linux:* Nếu gọi `fs::canonicalize()` trên chuỗi `/path/dkmt-hostd (deleted)` trước khi cắt đuôi ` (deleted)`, `canonicalize` thất bại với `ENOENT`. Phải cắt đuôi ` (deleted)` trước, rồi mới chuẩn hoá/giải symlink phần còn lại.
  2. **Kịch bản nâng cấp nhị phân đang chạy trên Windows và cài hai vị trí trên Linux bị vỡ bởi §2.3 dòng 2:**
     - Trên Windows, tệp `.exe` đang chạy **không thể ghi đè tại chỗ** ([build-rust.ps1:45-59](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/scripts/build-rust.ps1#L45-L59)). Nếu người vận hành chạy bản `dkmt-hostd.exe` mới từ thư mục khác để dừng bản cũ ⇒ `current_exe()` khác đường dẫn ⇒ `KhongRo` **(d)**. Nếu người vận hành đổi tên tệp đang chạy `scripts\dkmt-hostd.exe` → `scripts\dkmt-hostd.exe.old` rồi chép bản mới vào `scripts\dkmt-hostd.exe`, trên Windows `QueryFullProcessImageNameW` trả tên **sau khi đổi tên** (`...\scripts\dkmt-hostd.exe.old`) — không chỉ lệch đường dẫn mà còn **lệch luôn tên ảnh** (`dkmt-hostd.exe.old` ∉ `BRIDGE_IMAGES`), khiến §2.2 kết luận **`KhongCon`**, xoá `mcpPid` trong tệp trạng thái trong khi bản cũ **vẫn sống và giữ cổng 18765** **(b, c)**!
     - Trên Linux, [build-rust.sh:66-76](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/scripts/build-rust.sh#L66-L76) tự cài `dkmt-hostd` ra **hai nơi** (`~/.dkmt/bin/dkmt-hostd` và `scripts/dkmt-hostd`); gọi `stop` từ bản còn lại sẽ lệch `current_exe()` ⇒ `KhongRo` **(d)**.
     - Khi `devtunnel` bị gỡ khỏi `PATH` hoặc chuyển sang `direct` mà không có `devtunnel` trong `PATH`, `find_executable` trả `None` ⇒ `tunnelPid` cũ luôn rơi vào `KhongRo` **(d)**.
  3. **Biên nhỏ ở §2.3 dòng 1:** Viết `*StartFileTimeUtc khác 0` thay vì `> 0` (giá trị âm do tệp hỏng không được coi là mốc hợp lệ; đồng bộ với `devtunnel-host.ps1:471`).
- **Bằng chứng:** [bridge.rs:106](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs#L106); [osutil.rs:230-245](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/common/osutil.rs#L230-L245); [build-rust.ps1:45-59](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/scripts/build-rust.ps1#L45-L59); [build-rust.sh:66-76](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/scripts/build-rust.sh#L66-L76); [devtunnel-host.ps1:471](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/scripts/devtunnel-host.ps1#L471).
- **Đề xuất sửa cho cả lớp:**
  - *Vá ở đâu:* §2.3 (dòng 1 và dòng 2) và `references/devtunnel.md` (quy trình nâng cấp an toàn trên Windows/Linux).
  - *Vá thế nào:* (i) Quy định tường minh phép chuẩn hoá đường dẫn trong §2.3: trên Windows, `fs::canonicalize` nếu tồn tại (hoặc `std::path::absolute`), bỏ tiền tố `\\?\` (giữ dạng chuẩn UNC `\\server\share` nếu gặp `\\?\UNC\`), đổi `/` → `\`, rồi so không phân biệt hoa thường (`to_ascii_lowercase` hoặc casefold chuẩn); trên Linux, cắt hậu tố ` (deleted)` **trước** rồi `fs::canonicalize` cả hai vế (lùi về `std::path::absolute` nếu đích đã bị xoá hẳn). (ii) Sửa dòng 1 từ `khác 0` thành `> 0`. (iii) Ghi rõ quy trình nâng cấp trên Windows (phải dừng bản cũ bằng bản cũ hoặc dừng tay **trước** khi ghi đè `scripts\dkmt-hostd.exe`, không đổi tên bản cũ sang `.old` rồi gọi bản mới, và ghi chú rõ giới hạn khi có hai vị trí cài đặt hoặc khi `find_executable` trả `None`).
  - *Ca test / đột biến khoá nó:* Bổ sung ca test đơn vị cho hàm chuẩn hoá/so sánh đường dẫn phủ: `\\?\C:\Dir\App.exe` vs `c:\dir\app.exe`, symlink trỏ cùng tệp (trên Linux và/hoặc đường dẫn ghép), chuỗi `/path/dkmt-hostd (deleted)` vs `/path/dkmt-hostd`, và `find_executable == None ⇒ KhongRo`; đột biến bỏ cắt `\\?\`, bỏ hạ chữ thường trên Windows, hoặc `canonicalize` trước khi cắt ` (deleted)` làm ca đỏ.
  - *Bản vá có thể đẻ ra gì:* Trên hệ tệp Windows có ký tự Unicode ngoài ASCII trong tên thư mục (ví dụ `D:\Quốc hội\...` — **chính đường dẫn canonical của kho này!**), chỉ dùng `to_ascii_lowercase()` sẽ không gấp hoa/thường chữ Việt có dấu; nên dùng `to_lowercase()` (hoặc so định danh tệp bằng `GetFileInformationByHandle` khi cả hai tệp cùng tồn tại trên đĩa).

---

### Lớp 4 — `vong-doi-tat-tien-trinh-va-tien-trinh-con` (P1)

#### S08 · P1 · `vong-doi-tat-tien-trinh-va-tien-trinh-con`
- **Chỗ trong đặc tả:** [dkmt-hostd-danh-tinh-tien-trinh-r1.md](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L50) (§2.2), [L64-L67](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L64-L67) (§2.4), [L71](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L71) (§2.5).
- **Cơ chế hỏng cụ thể (báo sống giả, lỗi giả khi tắt, xoá PID khi tắt quá hạn, khe đua Linux rộng không cần thiết):**
  1. **Windows — tiến trình đã thoát nhưng vẫn còn handle mở nơi khác:** Khi một tiến trình Windows đã chết nhưng tiến trình khác còn giữ handle tới nó, `OpenProcess` **vẫn thành công** (không trả `ERROR_INVALID_PARAMETER`). §2.2 chỉ ghi *"Chỉ `ERROR_INVALID_PARAMETER` ... mới được đọc thành 'đã chết'"* và bỏ quên việc kiểm tra tiến trình đã kết thúc trên handle mở được. Mã nền ([supervisor.rs:466](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L466)) dùng `GetExitCodeProcess == STILL_ACTIVE (259)`, vốn có bẫy cổ điển nếu tiến trình thoát đúng mã `259`; cách đúng phải là `WaitForSingleObject(h, 0) == WAIT_OBJECT_0` ⇒ `KhongCon`.
  2. **Windows — cuộc đua ngay trước `TerminateProcess`:** Nếu tiến trình đích tự thoát ngay giữa bước kiểm danh tính và `TerminateProcess(h, 1)`, Win32 `TerminateProcess` trả `0` kèm `ERROR_ACCESS_DENIED` (`STATUS_PROCESS_IS_TERMINATING`). Nếu coi `TerminateProcess == 0` là lỗi mà không kiểm `WaitForSingleObject(h, timeout) == WAIT_OBJECT_0`, `stop` báo lỗi giả dù tiến trình đã chết thật.
  3. **Windows — tràn bộ đệm `QueryFullProcessImageNameW`:** Mã nền dùng mảng cố định `[0u16; 1024]` và đặt `len = 0` khi lỗi ([supervisor.rs:457-471](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L457-L471)), biến lỗi đọc đường dẫn thành chuỗi rỗng `""` ⇒ sai tên ⇒ `KhongCon` (vi phạm §2.2 *"không đọc được ... ⇒ KhongRo"*).
  4. **Hạn chờ tắt và hành vi lưu state khi quá hạn chưa được định nghĩa:** §2.4 nói *"chờ chết có hạn"* và *"hết hạn mà còn sống thì là lỗi"* nhưng không chốt con số hạn (ví dụ 5s/10s) và §2.5 không ghi rõ: **nếu hết hạn mà tiến trình còn sống thì KHÔNG được xoá PID khỏi tệp trạng thái** (nếu xoá sẽ để lại tiến trình sống vô chủ!).
  5. **Linux — thiếu đặc tả tín hiệu, `kill(2)` trực tiếp, `ESRCH` và zombie trong vòng chờ:** §2.4 không nói gửi `SIGKILL` hay `SIGTERM`, không cấm gọi `Command::new("kill")` như mã nền ([supervisor.rs:506-508](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L506-L508) — spawn tiến trình con mở rộng khe đua hàng mili-giây so với FFI `kill(2)`), thiếu `ESRCH` (cả khi đọc `/proc/<pid>/stat` lúc tiến trình đang thoát lẫn khi gọi `kill(2)`), và không nói vòng chờ chết phải coi trạng thái zombie (`Z`) là đã chết (nếu chỉ chờ `ENOENT` thì `stop` sẽ **luôn quá hạn** khi tiến trình con là zombie chưa được cha `wait()`, xảy ra ngay trong chính `mod tests`!).
- **Bằng chứng:** [supervisor.rs:457-476](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L457-L476), [L498-L511](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L498-L511).
- **Đề xuất sửa cho cả lớp:**
  - *Vá ở đâu:* §2.2, §2.4, §2.5 (`stop`).
  - *Vá thế nào:*
    - Windows: chốt bộ quyền mở handle (`PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE`, cộng `PROCESS_TERMINATE` ở nhánh tắt); xác định còn sống bằng `WaitForSingleObject(h, 0) == WAIT_TIMEOUT` (đã thoát ⇒ `KhongCon`); mở rộng bộ đệm động khi `QueryFullProcessImageNameW` trả `ERROR_INSUFFICIENT_BUFFER` và mọi lỗi đọc khác trả `KhongRo`; sau `TerminateProcess(h, 1)` luôn kiểm `WaitForSingleObject(h, TIMEOUT_MS)` (`WAIT_OBJECT_0` ⇒ đã chết kể cả khi `TerminateProcess` trả `ERROR_ACCESS_DENIED` do tự thoát trước); chốt hạn chờ tường minh (ví dụ 10 giây, khớp mã nền).
    - Linux: ưu tiên `pidfd_open(434)` → xác minh `/proc/<pid>/stat` (và `/proc/<pid>/exe` nếu §2.3) → `pidfd_send_signal(424, SIGKILL)`, chỉ lùi về FFI `kill(pid, SIGKILL)` trực tiếp (bỏ `Command::new("kill")`) khi kernel/seccomp trả `ENOSYS`/`EPERM`; coi `ENOENT`, `ESRCH` và trạng thái `Z`/`X`/`x` là đã chết trong cả phân loại lẫn vòng chờ.
    - Chung: khi tắt quá hạn mà tiến trình còn sống ⇒ trả lỗi và **giữ nguyên PID cùng mã** trong tệp trạng thái.
  - *Ca test / đột biến khoá nó:* (i) Windows: tiến trình con đã thoát nhưng cha còn giữ `Child` (chưa `wait`/drop handle) ⇒ `KhongCon`; (ii) Tiêm lỗi chờ quá hạn ⇒ trả `Err` và tệp trạng thái giữ nguyên PID/mã; (iii) Linux: tắt tiến trình con chưa `wait()` (thành zombie) ⇒ chờ chết thành công trong hạn; đột biến chỉ check `ENOENT` hoặc xoá PID khi quá hạn làm ca đỏ.
  - *Bản vá có thể đẻ ra gì:* Dùng `pidfd` với `poll(pidfd)` trên zombie chưa được cha gặt sẽ không trả `POLLIN` cho tới khi cha gọi `wait()` — nên vòng chờ chết trên Linux vẫn phải kiểm `/proc/<pid>/stat` (trạng thái `Z` hoặc `ENOENT`), không chỉ dựa vào `poll(pidfd)`.

#### S09 · P2 · `vong-doi-tat-tien-trinh-va-tien-trinh-con`
- **Chỗ trong đặc tả:** [dkmt-hostd-danh-tinh-tien-trinh-r1.md](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L56) (§2.3 dòng 1), [L64-L67](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L64-L67) (§2.4), [L100](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L100) (§5 mục tiêu 5), [L120](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L120) (T13).
- **Cơ chế hỏng cụ thể (bỏ lại tiến trình Desktop Commander con):**
  - Với **cầu nối Rust `dkmt-hostd.exe` trên Windows**, `bridge.rs` gắn tiến trình con Desktop Commander vào một Windows Job Object với `KILL_ON_JOB_CLOSE | SILENT_BREAKAWAY_OK`, nên khi `dkmt-hostd.exe` chết do `TerminateProcess`, kernel tự kết thúc Desktop Commander (chỉ còn khe nhỏ có sẵn giữa `cmd.spawn()` ở `bridge.rs:471` và `end_with_this_process()` ở `bridge.rs:482`).
  - **Tuy nhiên trong hai trường hợp khác, Desktop Commander con BỊ BỎ LẠI mà đặc tả không nêu:**
    1. **Cầu nối `node` cũ trên Windows (`mcp-devtunnel-server.mjs`) bị tắt qua §2.3 dòng 1 + `TerminateProcess`:** `mcp-devtunnel-server.mjs` không dùng Job Object, và `TerminateProcess` không cho phép chạy handler dọn dẹp; chính chú thích ở [bridge.rs:212-214](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs#L212-L214) xác nhận *"Its PowerShell helper otherwise keeps it alive after the host was killed, and every restart leaves another copy"*.
    2. **Cầu nối `dkmt-hostd` trên Linux:** `end_with_this_process` chỉ biên dịch dưới `#[cfg(windows)]` ([bridge.rs:215](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs#L215)), và `run_bridge_http_server` không có bộ đón `SIGTERM` ([http_server.rs:634-648](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs#L634-L648)). Gửi `SIGKILL` (hoặc `SIGTERM` không được đón) trên Linux làm Desktop Commander hoặc các tiến trình con của nó có thể sống sót khi không tự thoát theo EOF của `stdin`.
- **Bằng chứng:** [bridge.rs:212-261](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs#L212-L261), [L471-L482](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs#L471-L482); [mcp-devtunnel-server.mjs:620-625](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/scripts/mcp-devtunnel-server.mjs#L620-L625); [http_server.rs:634-648](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs#L634-L648).
- **Đề xuất sửa cho cả lớp:**
  - *Vá ở đâu:* §2.4, §4 (`ngoai_pham_vi`) và yêu cầu tài liệu `references/devtunnel.md` ở T13.
  - *Vá thế nào:* Không nhất thiết phải kéo `bridge.rs` hay `mcp-devtunnel-server.mjs` vào write set của packet này (tránh phình trần `ADR-0053`), nhưng đặc tả phải **khai thẳng phạm vi và giới hạn**: (i) trên Windows, `dkmt-hostd.exe` dọn Desktop Commander con qua Job Object sẵn có ở `bridge.rs`; (ii) khi tắt cầu nối `node` cũ trên Windows hoặc tắt cầu nối trên Linux, Desktop Commander con có thể bị bỏ lại (đưa vào `ngoai_pham_vi` như giới hạn đã biết và ghi rõ trong `references/devtunnel.md` cách kiểm tra/dọn nếu nâng cấp từ bản Node).
  - *Ca test / đột biến khoá nó:* Bổ sung mục này vào danh sách kiểm của T13 trên `references/devtunnel.md` (đột biến xoá đoạn nêu giới hạn Desktop Commander con làm T13 đỏ).
  - *Bản vá có thể đẻ ra gì:* Khai trung thực không tạo hồi quy mã; chỉ để lại nợ có tên rõ cho packet kế nhiệm nếu sau này cần `PR_SET_PDEATHSIG` trên Linux.

---

### Lớp 5 — `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` (P1)

#### S10 · P1 · `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang`
- **Chỗ trong đặc tả:** [dkmt-hostd-danh-tinh-tien-trinh-r1.md](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L104-L125) (§6: T4, T7, T8 và lời dẫn `mod tests`).
- **Cơ chế hỏng cụ thể (tiêu chí nghiệm thu không thể hiện thực đúng nguyên văn trong `mod tests`):**
  1. **T4 bất khả thi cho cầu nối `dkmt-hostd` trong `cargo test` nếu không có khớp nối (seam) tiêm đường dẫn:** Khi chạy `cargo test --locked`, `env::current_exe()` là `target/debug/deps/dkmt_hostd-<hash>` (Windows: `dkmt_hostd-<hash>.exe`) — dấu gạch dưới `_` cộng hậu tố băm nên **không bao giờ khớp tên cho phép `"dkmt-hostd"`**. Nếu sao tệp thực thi sang `<tmp>/dkmt-hostd(.exe)` cho đúng tên thì lại **không bao giờ bằng `env::current_exe()`**! Ngoài ra, trên Linux nếu giả `devtunnel` bằng shell script `#!/bin/sh`, `/proc/<pid>/exe` trỏ tới `/bin/sh`/`/bin/dash`, không trỏ tới `<tmp>/devtunnel`, nên T4 cho `devtunnel` phải dùng bản sao nhị phân ELF thật (ví dụ `/bin/sleep`).
  2. **T7 bất khả thi như cách viết hiện tại trên Windows và rò luồng trên Linux:**
     - `supervise_tunnel` ([supervisor.rs:1075-1135](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L1075-L1135)) là một `loop` vô hạn không có tín hiệu dừng, ngủ 5s/3s/1s, nên không thể gọi trực tiếp trong `mod tests` mà không tách bước đơn hoặc thêm cờ dừng.
     - `supervise_tunnel` gọi cứng `Command::new(&exe).args(["host", &tid])`. Trên Windows không chạy được `.bat`/`.cmd` như `devtunnel.exe`, còn sao chép nhị phân sẵn có (`cmd.exe`, `ping.exe`, hay chính tệp test `dkmt_hostd-<hash>.exe`) thì thoát ngay lập tức khi nhận đối số `host <tid>` (và trên DESKTOP không có `cargo`/`rustc` trong `PATH` theo §11 dòng 149 nên tệp test dựng sẵn không tự biên dịch `devtunnel.exe` giả lúc chạy được!). Còn nếu đi qua `devtunnel_exe()` ([supervisor.rs:398-402](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L398-L402)), `verify_microsoft_signature` đòi chữ ký Authenticode nhúng (`CONTENT_FLAG_PKCS7_SIGNED_EMBED`, [supervisor.rs:284](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L284)) của `"Microsoft Corporation"` — loại cả mọi tệp giả lẫn nhiều tệp Windows System32 ký bằng catalog!
  3. **T8 thiếu điều kiện chế độ `direct` và điều kiện `mcp_pid`:** Trong chế độ mặc định `devtunnel`, `cmd_start` gọi `devtunnel_exe()` (xác minh chữ ký Microsoft + gọi mạng `devtunnel create/token`) trước khi kiểm cổng, nên T8 không chạy ngoại tuyến được trong `mod tests` trừ khi chỉ định rõ chế độ `direct`. Thêm nữa, T8 yêu cầu *"tệp trạng thái giữ PID cũ"*, nhưng nếu `mcp_pid` cũ là `KhongRo` thì `start` dừng trước phép kiểm cổng (đột biến *"Bỏ phép kiểm cổng"* không làm T8 đỏ!), còn nếu `mcp_pid` cũ là `KhongCon` thì phải nói rõ `cmd_start` kiểm cổng **trước** khi ghi xoá `mcp_pid` vào đĩa.
- **Bằng chứng:** [supervisor.rs:284](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L284), [L398-L402](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L398-L402), [L843-L873](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L843-L873), [L1075-L1135](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L1075-L1135); [dkmt-hostd-danh-tinh-tien-trinh-r1.md:111, 114-115, 149](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L111).
- **Đề xuất sửa cho cả lớp:**
  - *Vá ở đâu:* §6 (T4, T7, T8 và mô tả cách dựng tiến trình thử trong `mod tests`).
  - *Vá thế nào:* Định nghĩa rõ các khớp nối nội bộ tối giản trong `supervisor.rs` (dùng chung cho sản phẩm và test, không sửa `Cargo.toml`/`main.rs`):
    - Tách tham số `expected_exe: Option<&Path>` vào hàm kiểm danh tính (sản phẩm truyền `current_exe().ok()` / `find_executable(...)`, còn T4/T5 truyền đường dẫn nhị phân thử thật `<tmp>/dkmt-hostd(.exe)` hoặc `<tmp>/devtunnel(.exe)` được sao từ nhị phân ngủ sẵn có của HĐH — `/bin/sleep` trên Linux, `ping.exe -n 30 127.0.0.1` trên Windows — và **không** dùng shell script `#!/bin/sh` cho T4).
    - Tách một hàm bước đơn `supervise_tunnel_once(...)` (nhận hàm sinh tiến trình / đối số thử) để `supervise_tunnel` gọi trong vòng lặp và T7 gọi trực tiếp mà không treo vô hạn, không đụng `verify_microsoft_signature`, và sinh được tiến trình sống tên `devtunnel(.exe)` trên cả Windows lẫn Linux.
    - Ở T8: chỉ định rõ chế độ `direct`, cổng tạm `127.0.0.1:<port>` do `TcpListener::bind` trong test giữ, và `mcp_pid` trong state thuộc trạng thái `KhongCon` (chưa phải `KhongRo`).
  - *Ca test / đột biến khoá nó:* Bổ sung kiểm tra nối dây (T7 đi qua đúng hàm bước mà `supervise_tunnel` gọi; đột biến bỏ kiểm danh tính ngay trong vòng lặp chính làm T7 đỏ).
  - *Bản vá có thể đẻ ra gì:* Các test cùng sửa biến môi trường (`HOME`/`USERPROFILE`/`PATH` như ca sẵn có ở [supervisor.rs:1209-1225](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L1209-L1225)) nếu chạy song song trong `cargo test` sẽ đạp nhau — nên truyền đường dẫn trực tiếp qua tham số thay vì sửa biến môi trường toàn cục.

#### S11 · P1 · `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang`
- **Chỗ trong đặc tả:** [dkmt-hostd-danh-tinh-tien-trinh-r1.md](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L106-L123) (§6 bảng T1–T14 và dòng 123).
- **Cơ chế hỏng cụ thể (đột biến giữ ca xanh dù đã bỏ chốt + nhiều yêu cầu lõi của §2 chưa có ca test):**
  1. **Đột biến ở T3 KHÔNG làm T3 đỏ (vi phạm L3):** T3 nêu đột biến *"Cho `node` đi theo dòng 2 của §2.3"*. Nhưng dòng 2 so đường dẫn tiến trình (`<tmp>/node`) với `current_exe()` (`dkmt_hostd-<hash>`), hai đường dẫn vẫn khác nhau ⇒ hàm vẫn trả `KhongRo` ⇒ **T3 vẫn XANH** dù đã phá chốt cấm `node`!
  2. **Đột biến thứ hai ở T2 (*"báo xong mà không chờ"*) chập chờn / vẫn xanh:** Tiến trình thử bình thường chết trong < 1 ms sau `TerminateProcess`/`SIGKILL`; khi bỏ vòng chờ, dòng khẳng định sau đó vẫn thấy nó đã chết ⇒ đột biến sống sót. Đồng thời **không có ca nào đo nhánh §2.4 gạch 4** (*"hết hạn mà còn sống thì là lỗi"* và không xoá PID).
  3. **Đột biến ở T1, T9, T11 còn khe lọt:**
     - T1 không bắt buộc thử **cả hai vai** (`mcp` và `tunnel`) và dùng mã khởi động cùng HĐH/cùng boot khác mốc giờ (đột biến chỉ so tiền tố `windows:`/`linux:` hoặc bỏ so cho `tunnel` vẫn xanh).
     - T9 nếu chỉ thử trên hàm trợ giúp gán/xoá mà không đi qua `cmd_stop`, `run_supervise_daemon`, `supervise_tunnel`, `cmd_start` thì đột biến gán/xoá trực tiếp `state.tunnel_pid = 0` trong lệnh vẫn xanh.
     - T11 chỉ có 1 đột biến *"Tách theo khoảng trắng đầu tiên"*: không có đột biến riêng cho `boot_id` và `zombie`; và nếu tên thử chỉ chứa **một** dấu `)` (ví dụ `a) b`), đột biến dùng `find(')')` thay vì `rfind(')')` vẫn xanh!
  4. **Các yêu cầu bắt buộc của §2 hoàn toàn VẮNG ca test (0 độ phủ):**
     - `cmd_start` dừng lỗi và giữ PID khi `mcp_pid == KhongRo`;
     - `cmd_start --transport-mode direct` dừng lỗi và giữ PID khi `tunnel_pid == KhongRo` (§2.5 dòng 72);
     - `format_status_output` (`status`) và `cmd_refresh_token` trả `TunnelReady: false` / không coi là khoẻ khi `tunnel_pid` là `KhongRo` hoặc `KhongCon` (trùng tên `devtunnel` nhưng lệch mã);
     - `cmd_stop` xử lý tiếp vai kia và lưu phần đã xử lý khi một vai `KhongRo` (§2.5 dòng 71);
     - `supervise_tunnel` ghi ngay `tunnelStartId` vào đĩa khi nhận lại tunnel nhờ §2.3 (§2.5 dòng 73);
     - Không bao giờ tắt chính mình (`pid == std::process::id()`, §2.4 dòng 64);
     - Thông báo lỗi không rò `connectToken`, `localSecret`, `url` (§2.5 dòng 75);
     - §2.1 gạch 5 (lỗi đọc mã khởi động khi vừa sinh ⇒ ghi rỗng cả hai trường).
  5. **Tự mâu thuẫn phạm vi nền và mơ hồ T12:** Dòng 123 liệt kê `T1, T2, T4, T5, T7, T8, T9` phải chạy hai nền, **bỏ sót `T3`, `T10`, `T12`** dù cả ba đều đa nền và T14 đòi *"mọi ca mới đạt trên Linux và Windows thật"*. Ngoài ra T12 viết *"lưu rồi đọc lại không mất trường nào khác"* mà không nói rõ là các trường hiện có của `HostState` hay cả trường JSON lạ (vì `HostState` ở [supervisor.rs:35-60](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L35-L60) hiện không có `#[serde(flatten)]`, nên trường JSON lạ sẽ bị mất khi lưu).
- **Bằng chứng:** [dkmt-hostd-danh-tinh-tien-trinh-r1.md:38, 64-75, 108-123](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L108-L123); [supervisor.rs:35-60](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L35-L60); [.claude/skills/soan-spec/SKILL.md:34-36](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.claude/skills/soan-spec/SKILL.md#L34-L36) (L3).
- **Đề xuất sửa cho cả lớp:**
  - *Vá ở đâu:* §6 (bảng T1–T14 và dòng 123).
  - *Vá thế nào:* (i) Sửa đột biến T3 thành thử với `expected_exe` trùng đường dẫn `node` thử (hoặc đột biến cho `node` khớp theo tên/đường dẫn `node` ở dòng 2); (ii) Sửa T2 bổ sung nhánh tiêm lỗi chờ quá hạn ⇒ trả `Err` và giữ nguyên PID (chặn tất định đột biến *"báo xong mà không chờ"*); (iii) T11 dùng tên chứa hai dấu ngoặc đóng (`"a) b) c"`) và liệt kê đột biến riêng cho `rfind`→`find`, bỏ so `boot_id`, bỏ kiểm zombie `Z`; (iv) Bổ sung tiêu chí phủ toàn bộ các nhánh §2 còn trống nêu ở mục 4 trên; (v) Sửa dòng 123 thành `T1–T5, T7–T10, T12` (và các ca đa nền mới) chạy trên cả hai nền; (vi) Nêu rõ ở T12 phạm vi *"không mất trường nào khác"* là toàn bộ các trường đã định nghĩa của `HostState` (hay nếu muốn giữ cả trường lạ thì ghi rõ thêm `#[serde(flatten)]` ở §2.1).
  - *Ca test / đột biến khoá nó:* Chính các tiêu chí và đột biến đã siết ở trên — bảo đảm mỗi chốt trong §2 đều có ít nhất một đột biến làm đúng ca đích đỏ tất định.
  - *Bản vá có thể đẻ ra gì:* Tăng số ca test trong `supervisor.rs` ⇒ cần kiểm tra lại tổng số dòng thêm so với trần 450 dòng của `ADR-0053` (xem S14).

---

### Lớp 6 — `tuan-thu-luat-dac-ta-va-quan-tri` (P2)

#### S12 · P2 · `tuan-thu-luat-dac-ta-va-quan-tri`
- **Chỗ trong đặc tả:** [dkmt-hostd-danh-tinh-tien-trinh-r1.md](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L90) (§4), [L131-L139](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L131-L139) (§8 `luat_dung`, §9 `pham_vi_e`).
- **Cơ chế hỏng cụ thể (vi phạm `soan-spec` L7, `ADR-0067` và `ADR-0069`):**
  1. **§8 `luat_dung` gán sai mã E và thiếu thông tin bắt buộc mang theo:**
     - Dòng 135 ghi `E2: phép thử buộc phải dừng cầu nối đang phục vụ của ASUS hay DESKTOP.` — đây **không phải E2** (thiếu tài nguyên); tác động vào dịch vụ đang chạy trên máy thật ngoài kho là **`E4`** (*"Hành động không hoàn tác được hay đi ra ngoài kho"*, kèm *"lệnh chính xác, đích, cách hoàn tác nếu có"*), đồng thời đảo ngược ràng buộc nghiệm thu §6 (*"PID ... đang phục vụ phải không đổi"*) là **`E3`**.
     - Dòng 134 ghi `E2: cần thêm tệp ngoài §3 (kể cả thư viện ngoài), hoặc vượt trần kích thước.` — mở rộng `write_set` là đổi đặc tả/revision + lease mới (PROTOCOL §3.2, §5), không tự động là `E2` (chỉ thành `E2` khi chạm cổng lease đòi chủ kho cấp hoặc chạm `E4`/`E5`); và cả hai dòng `E2` đều thiếu phần bắt buộc theo L7 & `ADR-0067` (*"mức đã dùng, còn thiếu bao nhiêu, để làm gì"*).
     - Dòng 133 dẫn ngang hàng `PROTOCOL §12, ADR-0055, ADR-0068 Q1 mục 7 và ADR-0069` dù đầu tệp đã khai `tran_dung_som: ADR-0069`. Theo `ADR-0069` Q2–Q4, khi có dòng khai này thì `ADR-0069` **hạ trần** `ADR-0055` (10 → 5 lời gọi Codex review mã, 2 lời gọi/revision đặc tả, 3 revision), **thay đường `nang_tran`/E2** bằng tách/thu hẹp, và **siết** `ADR-0068` Q1 mục 7 thành bắt buộc mục sổ mới từ lần 3 và dừng cứng tách ở lần 5. Liệt kê phẳng dễ gây hiểu nhầm về trần và đường ra.
  2. **§9 `pham_vi_e` không phân biệt `E4` với `E5`:** Dòng 139 chỉ viết *"Khai là **chạm**"* mà không nói chạm `E4`, chạm `E5` hay cả hai. Theo `soan-spec` mục 4 (`chạm E4, chạm E5 hay không chạm`) và `ADR-0067` QĐ3–QĐ4, phân biệt này quyết định trực tiếp cơ chế audit (**`E4` không chạm `E5` đi được `delegated_audited` khi cổng K4 đổi; còn `E5` luôn bắt buộc chủ kho `human_audited`**).
  3. **§4 dòng 90 nói tới duyệt chủ kho nhưng thiếu mã E:** *"Cài bản mới lên ASUS và DESKTOP: bước riêng, chủ kho duyệt, từng máy một."* — vi phạm L7 (*"Câu nào trong đặc tả nói tới việc hỏi, báo hay chờ chủ kho thì phải mang một mã E"* — đây là `E4`).
- **Bằng chứng:** [.claude/skills/soan-spec/SKILL.md:77-96, 146-147](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.claude/skills/soan-spec/SKILL.md#L77-L96); [docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:20-45, 165-182](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md#L20-L45); [docs/adr/0069-dung-som-vong-va.md:33-70](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/docs/adr/0069-dung-som-vong-va.md#L33-L70).
- **Đề xuất sửa cho cả lớp:**
  - *Vá ở đâu:* §4 dòng 90, §8, §9.
  - *Vá thế nào:* (i) §8 ghi rõ: điểm dừng theo PROTOCOL §12, `ADR-0068` và **`ADR-0069` Q2–Q4 (thắng `ADR-0055` và thay đường `nang_tran`/E2 trên 4 trục review/revision bằng thu hẹp/tách)**; đổi việc dừng cầu nối đang phục vụ của ASUS/DESKTOP thành **`E4` (kèm lệnh chính xác, đích, cách hoàn tác)**; tách việc mở rộng `write_set` thành điểm dừng revision mới theo PROTOCOL §3.2/§5 (chỉ hỏi `E2` nếu xin nâng trần kích thước `ADR-0053` kèm *"mức đã dùng, còn thiếu bao nhiêu, để làm gì"* hoặc thiếu quyền cấp lease); (ii) §9 khai tường minh **`chạm E4, không chạm E5`** (chương trình giữ đường điều khiển máy ngoài kho và có nghiệm thu trên DESKTOP, nhưng không sửa thẩm quyền/cổng của `ADR-0067`), chờ chủ kho duyệt băm và duyệt merge; (iii) §4 dòng 90 gắn mã `E4`.
  - *Ca test / đột biến khoá nó:* Đối soát mọi câu có chữ `chủ kho` trong đặc tả đều gắn đúng mã E theo bảng `ADR-0067` kèm dữ kiện mang theo, và `pham_vi_e` nêu rõ trạng thái từng mã `E4`, `E5`.
  - *Bản vá có thể đẻ ra gì:* Khai `không chạm E5` nghĩa là nếu về sau phạm vi chạm bất kỳ cổng quản trị nào thì phải mở revision đổi `pham_vi_e` sang `chạm E5` ngay.

#### S13 · P2 · `tuan-thu-luat-dac-ta-va-quan-tri`
- **Chỗ trong đặc tả:** [dkmt-hostd-danh-tinh-tien-trinh-r1.md](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L120) (§6 T13), [L150](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L150) (§11 `chua_do_duoc`), [L84, L120, L149](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L84).
- **Cơ chế hỏng cụ thể (vi phạm `soan-spec` L5 và L6):**
  1. **Vi phạm L6(e) ở §11 dòng 150:** Đặc tả khẳng định *"Không cổng nào của kho chạy test Rust (quét `cargo`, `dkmt` trong `.github/workflows`, `ops/*.py`: không có)"*. L6(e) bắt buộc lời khai *"không cổng nào cưỡng chế"* phải đo đủ **toàn bộ 6 vị trí cổng của PROTOCOL §20** (`ops/lease_publish.py`, `.claude/dev/packet_loop.py`, `.claude/dev/launcher.py`, `.claude/dev/gate_lifecycle.py`, `.github/workflows/ci.yml`, `.github/workflows/ops-publish-lease.yml`), ghi rõ **lệnh** và **kết quả cho TỪNG vị trí**. Bản hiện tại bỏ sót trọn 3 tệp `.claude/dev/*` và thiếu thời điểm đo (L5). (Lưu ý thêm: `ops/ci_duong_nhanh.py:131` có tiền tố `.agents/skills/` trong `PHU_THUOC_PACKET_LOOP`, nên PR này vẫn kích hoạt `gate-packet-loop`, chỉ không chạy `cargo test`.)
  2. **Vi phạm L6(a)–(d) ở T13 (`rg -n taskkill`):** Phép khớp `rg -n taskkill` phân biệt hoa thường (đột biến đổi thành `TASKKILL.EXE` hay `Taskkill.exe` vẫn ra 0 dòng, lọt chốt!), chỉ có vế âm mà chưa có vế dương tương ứng (ví dụ kiểm hiện diện `TerminateProcess` và `WaitForSingleObject` trong `supervisor.rs` hoặc giải trình vì sao vế L6(b)/(c)/(d) không áp dụng theo yêu cầu *"vế nào không áp dụng thì ghi thẳng vì sao trong tiêu chí"*).
  3. **Vi phạm L5 nhẹ ở mốc thời điểm đo:** Dòng 120 (`nền: 1 dòng`) và dòng 150 thiếu thời điểm đo; dòng 84 và 149 ghi `02:21Z` thiếu ngày (`24-12-2026`).
- **Bằng chứng:** [.claude/skills/soan-spec/SKILL.md:40-75](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.claude/skills/soan-spec/SKILL.md#L40-L75) (L5, L6); [docs/PROTOCOL_DA_PHIEN.md:1775](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/docs/PROTOCOL_DA_PHIEN.md#L1775); [ops/ci_duong_nhanh.py:131](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/ci_duong_nhanh.py#L131).
- **Đề xuất sửa cho cả lớp:**
  - *Vá ở đâu:* §6 T13, §11 dòng 150, và các con số thiếu ngày/giờ đo ở dòng 84, 120, 149.
  - *Vá thế nào:* (i) Chạy lại lệnh quét `cargo|dkmt` trên đủ 6 vị trí cổng §20 (kèm `.github/workflows/`), ghi lệnh, kết quả từng tệp và mốc UTC đầy đủ vào §11; (ii) Đổi `rg -n taskkill` ở T13 thành `rg -ni 'taskkill'` (kèm vế dương `rg -n 'TerminateProcess'` và `rg -n 'WaitForSingleObject'` trên `supervisor.rs`, hoặc giải trình đủ các vế L6(a)–(e)), kèm mốc giờ đo nền; (iii) Chuẩn hoá mọi mốc đo có đủ giờ + ngày UTC.
  - *Ca test / đột biến khoá nó:* Đột biến đổi `taskkill.exe` thành `TASKKILL.EXE` làm vế âm T13 đỏ; xoá `TerminateProcess` làm vế dương T13 đỏ.
  - *Bản vá có thể đẻ ra gì:* Nếu `supervisor.rs` có chú thích nhắc chữ `taskkill` để giải thích lịch sử, `rg -ni 'taskkill'` sẽ báo — tốt, tránh để chú thích cũ gây nhầm, hoặc ghi chú thích không chứa từ đó.

#### S14 · P2 · `tuan-thu-luat-dac-ta-va-quan-tri`
- **Chỗ trong đặc tả:** [dkmt-hostd-danh-tinh-tien-trinh-r1.md](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L82) (§3 `write_set`), [L129](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md#L129) (§7 `nang_tran`).
- **Cơ chế hỏng cụ thể (ước lượng kích thước không có số đo nền và có nguy cơ cao vượt trần 450 dòng của `ADR-0053`):**
  `soan-spec` mục 3 yêu cầu đo `git diff --numstat` trên phạm vi tương đương gần nhất trước khi chốt trần, và `ADR-0053` đặt trần packet `sensitive` ở **≤ 6 tệp và ≤ 450 dòng thêm** (tính cả ca test). Đặc tả chỉ ghi *"khoảng 300–400 dòng thêm, tính cả ca test (ước lượng)"* không có số đo đối chiếu và để §7 `nang_tran` rỗng. Sau khi cộng đủ các phần buộc phải có trong `supervisor.rs` (FFI Windows mở rộng bộ đệm + `GetProcessTimes` + `TerminateProcess` + `WaitForSingleObject` + `Toolhelp32`/fallback quyền; Linux `/proc/<pid>/stat` + `boot_id` + `pidfd`/`kill(2)` + chuẩn hoá đường dẫn `\\?\`/hoa thường/symlink/` (deleted)`; `FileLock` RMW; sửa `cmd_start`/`cmd_stop`/`supervise_tunnel`/`rotate_token`/`cmd_refresh_token`/`format_status_output`; các khớp nối test + 12+ ca test đa nền có hàm dựng/dọn tiến trình thử) cộng đoạn tài liệu `references/devtunnel.md`, số dòng thêm thực tế rất dễ lên **500–700 dòng**, gây chặn giữa chừng trước review.
- **Bằng chứng:** [docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md:6, 29-42](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md#L6); [.claude/skills/soan-spec/SKILL.md:97-103](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.claude/skills/soan-spec/SKILL.md#L97-L103).
- **Đề xuất sửa cho cả lớp:**
  - *Vá ở đâu:* §3 và §7 (`nang_tran`) của đặc tả.
  - *Vá thế nào:* Phân rã ước lượng theo từng khối (FFI Windows, Linux, chuẩn hoá đường dẫn, đồng bộ state + 5 lệnh, bộ test, tài liệu) dựa trên `git diff --numstat` một thay đổi Rust tương đương gần nhất trong `rust/dkmt-hostd`. Nếu tổng dự kiến > 450 dòng thêm, hoặc **tách thành 2 packet nối tiếp** (ví dụ: P1 lõi danh tính + tắt + đồng bộ state + test lõi; P2 tích hợp các lệnh + chuyển tiếp + tài liệu), hoặc xin chủ kho khối `nang_tran` đủ 4 trường (`ai_nang`, `can_cu`, `tran_cu`, `tran_moi`) ngay ở revision đặc tả kế tiếp thay vì để phiên thi công đụng trần rồi dừng.
  - *Ca test / đột biến khoá nó:* Đo `git diff --numstat` trước review mã như `ADR-0053` đòi hỏi.
  - *Bản vá có thể đẻ ra gì:* Nếu tách thành 2 packet thì phải bảo đảm slice 1 không làm gãy nâng cấp trên tệp trạng thái cũ của ASUS/DESKTOP trước khi slice 2 land.

---

## Đánh giá riêng các điểm câu hỏi trọng tâm

1. **Đánh giá §2.3 dòng 1 (phần người soạn thêm — cho tắt `node` trên Windows khi `*StartFileTimeUtc` khớp chính xác):**
   - **Về an toàn định danh (mục tiêu 1): CHẤP NHẬN ĐƯỢC và HỢP LÝ.** Trên Windows, `GetProcessTimes` trả mốc tạo tiến trình `FILETIME` 64-bit độ phân giải 100 ns — trùng hoàn toàn với giá trị PowerShell ghi ở [devtunnel-host.ps1:472](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/scripts/devtunnel-host.ps1#L472) (`ToFileTimeUtc()`), và có độ chặt **tương đương** chính `mcpStartId = "windows:<FILETIME>"`. Không có cơ chế nào khiến một tiến trình `node.exe` khác tái dùng PID ở thời điểm sau lại có đúng cùng `FILETIME` 64-bit đó (trừ tình huống đồng hồ hệ thống nhảy lùi về đúng tích tắc 100 ns cũ). Nếu bỏ dòng 1, máy đang nâng cấp trực tiếp từ bản PowerShell+Node sẽ kẹt `KhongRo`.
   - **Ba điểm cần siết kèm theo (đã neo vào S05, S07, S09):** (i) đổi `khác 0` thành `> 0`; (ii) ghi nhận rõ tắt cầu nối `node` cũ bằng `TerminateProcess` có thể bỏ lại Desktop Commander con vì `mcp-devtunnel-server.mjs` không dùng Job Object (S09); (iii) ghi rõ cách thoát tay không tắt nhầm khi máy khởi động lại gặp PID cũ bị cấp cho `node.exe` khác (S05).

2. **Đánh giá §2.4 về `TerminateProcess` trên cùng handle, Desktop Commander con và Linux `pidfd`:**
   - **`TerminateProcess` trên cùng handle:** Với mặt nạ `PROCESS_QUERY_LIMITED_INFORMATION | PROCESS_TERMINATE | SYNCHRONIZE` (`0x0010_1001`), việc kiểm danh tính rồi gọi `TerminateProcess` + `WaitForSingleObject` trên **cùng một kernel handle** là **đủ quyền và đóng triệt để khe TOCTOU tái dùng PID** trên Windows — nhưng chỉ khi tách khỏi nhánh chỉ-đọc (S03), kiểm `WaitForSingleObject(h, 0)` cho tiến trình đã thoát còn handle mở (S08), xử lý `TerminateProcess` trả `ERROR_ACCESS_DENIED` do tiến trình vừa tự thoát (S08), và mở rộng bộ đệm động cho `QueryFullProcessImageNameW` (S08).
   - **Desktop Commander con:** Rust `dkmt-hostd.exe` trên Windows đã bảo vệ bằng Windows Job Object (`KILL_ON_JOB_CLOSE`, [bridge.rs:212-261](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs#L212-L261)); nhưng cầu nối `node` cũ trên Windows và cầu nối trên Linux **có thể bỏ lại Desktop Commander con** (S09).
   - **Linux có nên bắt buộc `pidfd` không?** **KHÔNG nên bắt buộc cứng**, vì kernel < 5.3, WSL1 hoặc cấu hình Docker/seccomp chặt có thể trả `ENOSYS`/`EPERM` khiến `stop` hỏng oan trên máy Linux hợp lệ. **Nên ưu tiên dùng** `pidfd_open` (syscall `434`, thống nhất mọi kiến trúc Linux ≥ 5.3, không cần thư viện ngoài) → xác minh `/proc/<pid>/stat` → `pidfd_send_signal` (syscall `424`) để đóng khe TOCTOU, và chỉ lùi về FFI `kill(2)` trực tiếp (tuyệt đối bỏ `Command::new("kill")`) khi gặp `ENOSYS`/`EPERM` (S08).

3. **Đánh giá `write_set` hai tệp:**
   - Hai tệp (`supervisor.rs` và `references/devtunnel.md`) **đủ về mặt kỹ thuật** cho phần A: `osutil::FileLock` đã được import ở [supervisor.rs:13](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L13), Win32/POSIX FFI viết trực tiếp không cần sửa `Cargo.toml`/`Cargo.lock`, và `main.rs` đã trả mã thoát `0`/`1` theo `Result` của `cmd_start`/`cmd_stop`/`cmd_refresh_token` ([main.rs:137-153](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/main.rs#L137-L153)).
   - Tuy nhiên cần sửa hai điều để `write_set` không bị "hứa vượt tầm": (i) đính chính lời khai quá rộng về `devtunnel-host.ps1` ở §4 (S01) và ghi rõ giới hạn Desktop Commander con ở §4/`references/devtunnel.md` (S09); (ii) đo lại số dòng thêm so với trần 450 dòng của `ADR-0053` (S14).

4. **Tổng hợp các chỗ tự mâu thuẫn đã phát hiện trong đặc tả:**
   - §2.5 (`start`: *"chỉ khi phải thay cầu nối"*) + `reusable` của mã nền ↔ §6 Nghiệm thu cuối trên DESKTOP (*"`start` lại thay được cầu nối"*) (S06).
   - §5 mục tiêu 4 (*"không mất dữ liệu"*) + §2.5 (`stop`/`start` giữ PID khi `KhongRo`) ↔ §2.5 (`supervise_tunnel` mở tunnel mới và ghi đè `tunnelPid` khi `KhongRo`) (S04).
   - §2.2 (*"Một hàm duy nhất trả lời cho cả ba nơi dùng"*) ↔ §2.4 (*"Windows: mở một handle ... gọi `TerminateProcess` trên cùng handle"*) (S03).
   - §2.1 gạch 5 (lỗi đọc mã ⇒ ghi `*StartFileTimeUtc = 0`) ↔ §4 (*"Bản PowerShell ... tự đúng lại"*, vì PS bỏ qua so giờ khi bằng 0) (S01).
   - Dòng 3 `tran_dung_som: ADR-0069` ↔ §8 dòng 133 liệt kê ngang hàng `ADR-0055` và `ADR-0068` Q1 mục 7 như điểm dừng không bị `ADR-0069` Q2–Q4 siết/thay (S12).
   - §6 dòng 123 (bỏ sót `T3`, `T10`, `T12` khỏi danh sách chạy hai nền) ↔ §6 T14 (*"mọi ca mới đạt trên Linux và Windows thật"*) (S11).

---

## Đã kiểm và sạch

- **`is_ours` trong mã nền ([supervisor.rs:444-496](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L444-L496)):** Đúng như §1 mô tả — chỉ kiểm PID sống và tên ảnh (`BRIDGE_IMAGES = ["dkmt-hostd", "node"]`, `TUNNEL_IMAGES = ["devtunnel"]`).
- **Hai trường `*StartFileTimeUtc` trong mã Rust ([supervisor.rs:49-55](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L49-L55)):** Đúng như §1 mô tả — có mặt trong `HostState`, không một chỗ nào trong `supervisor.rs` (hay các tệp Rust khác của `dkmt-hostd`) gán hay so sánh.
- **Số ca test nền của `dkmt-hostd` (17 ca, `supervisor` có 1 ca):** Khớp đếm tĩnh toàn bộ `#[test]` các module được `main.rs` biên dịch: [appconfig.rs](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/common/appconfig.rs#L354-L392) (2) + [basics.rs](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/common/basics.rs#L714-L763) (3) + [bridge.rs](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs) (0) + [gzip.rs](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/common/gzip.rs#L84-L130) (3) + [http_server.rs](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs#L653-L686) (1) + [netroute.rs](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/common/netroute.rs#L465-L551) (5) + [osutil.rs](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/common/osutil.rs#L247-L257) (1) + [sha256.rs](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/common/sha256.rs#L211-L241) (1) + [supervisor.rs:1203-1228](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L1203-L1228) (1, `cloud_push_runs_only_when_enabled`, không có ca nào về PID) = **17**.
- **Số dòng `taskkill` trên nền `supervisor.rs`:** Đúng 1 dòng tại [supervisor.rs:503](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L503).
- **Phân loại `review_class: sensitive`:** Đúng theo `_BANG_LOP` và `_tinh_lop_tu_write_set` ([ops/lease_publish.py:55-64, 318-339](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/ops/lease_publish.py#L55-L64)) — đường dẫn ngoài bảng rơi về `sensitive` (fail-closed).
- **Phân loại `windows: required`:** Đúng theo `ADR-0060` M3 bước 2 ([docs/adr/0060-dieu-kien-merge-va-moc-ready.md:45-53](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/docs/adr/0060-dieu-kien-merge-va-moc-ready.md#L45-L53)).
- **Ba dòng khai trần đầu tệp (mặt cú pháp chuỗi):** Khớp nguyên văn [soan-spec/SKILL.md:107, 116, 122](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.claude/skills/soan-spec/SKILL.md#L107) (`ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544`, `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`, `ADR-0069`), không kèm `ADR-0052`.
- **Chiếu mục tiêu sang write set (L2) và khai báo `hinh_dang_ke_thua` (L4):** Cả 5 mục §5 đều chiếu tường minh về `(tệp 1)` hoặc `(tệp 2)`; §10 giữ đúng giá trị `khong_ap_dung` kèm gợi ý lớp.
- **Định dạng đầu ra `status` và `refresh-token`:** Khớp [supervisor.rs:622-644](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L622-L644) và [L979-L990](file:///C:/tl-win/session_015GtxraFkPSaDHtQF83oYdM/rv1867-1/cay-kho/.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs#L979-L990); không đổi tên hay kiểu trường JSON.

---

## Không đo được

Phiên này chỉ dùng công cụ đọc tệp trong clone được giao (không chạy lệnh terminal, không truy cập mạng hay máy thật), nên các mục sau ở trạng thái **không đo được**:

1. **SHA-256 thực tế của `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md`:** Dùng đúng chuỗi `3498ef0ae3d3213d30c8fb74f7a0984b81ae77e3856c4f3aedeef0d99375ca07` như được giao, không tự tính.
2. **Xác minh Git (OID và quan hệ tổ tiên):** Không tự kiểm `HEAD == 28157de0d3e9822e2260205ab676ddad3db98324`, quan hệ với `bbe8290` / `0536f52`, cũng như 3 phép đo OID land trên `first-parent origin/master` cho `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` và `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`.
3. **Thực thi `cargo test --locked`:** Chỉ đếm tĩnh 17 ca `#[test]` trong mã nguồn, chưa chạy biên dịch/kiểm thử trên Linux hay Windows.
4. **Trạng thái máy thật ASUS và DESKTOP:** Tệp trạng thái sống (4 tiến trình lệch giờ), đường dẫn thực tế của `dkmt-hostd.exe` / `devtunnel.exe`, và tình trạng `cargo` trên DESKTOP.
5. **Dữ liệu GitHub ngoài kho:** Nội dung Issue #1867, lịch sử review của #1844 (đối chiếu §10 `khong_ap_dung`), trạng thái PR #1863 (§3), và lời chốt Q1–Q6 trong phiên `session_015GtxraFkPSaDHtQF83oYdM`.
6. **Quét toàn bộ thư mục `.github/workflows/` và `ops/*.py`:** Chỉ đọc trực tiếp `.github/workflows/ci.yml`, `.github/workflows/ops-publish-lease.yml`, `ops/lease_publish.py`, `ops/ci_duong_nhanh.py`, `.claude/dev/ci_dang_ky_test.py`, `.claude/dev/packet_loop.py` (800 dòng đầu); chưa liệt kê và quét được các workflow/script khác không có tên trong các tệp đã đọc.

---

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-danh-tinh-tien-trinh",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "3498ef0ae3d3213d30c8fb74f7a0984b81ae77e3856c4f3aedeef0d99375ca07",
  "luc": "2026-12-24T02:35:57Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "S01",
      "class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat",
      "muc": "P1"
    },
    {
      "id": "S02",
      "class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat",
      "muc": "P1"
    },
    {
      "id": "S03",
      "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc",
      "muc": "P1"
    },
    {
      "id": "S04",
      "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc",
      "muc": "P1"
    },
    {
      "id": "S05",
      "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc",
      "muc": "P2"
    },
    {
      "id": "S06",
      "class_slug": "chuyen-tiep-va-chuan-hoa-duong-dan",
      "muc": "P1"
    },
    {
      "id": "S07",
      "class_slug": "chuyen-tiep-va-chuan-hoa-duong-dan",
      "muc": "P1"
    },
    {
      "id": "S08",
      "class_slug": "vong-doi-tat-tien-trinh-va-tien-trinh-con",
      "muc": "P1"
    },
    {
      "id": "S09",
      "class_slug": "vong-doi-tat-tien-trinh-va-tien-trinh-con",
      "muc": "P2"
    },
    {
      "id": "S10",
      "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang",
      "muc": "P1"
    },
    {
      "id": "S11",
      "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang",
      "muc": "P1"
    },
    {
      "id": "S12",
      "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri",
      "muc": "P2"
    },
    {
      "id": "S13",
      "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri",
      "muc": "P2"
    },
    {
      "id": "S14",
      "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri",
      "muc": "P2"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat",
      "finding_ids": [
        "S01",
        "S02"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc",
      "finding_ids": [
        "S03",
        "S04",
        "S05"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "chuyen-tiep-va-chuan-hoa-duong-dan",
      "finding_ids": [
        "S06",
        "S07"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "vong-doi-tat-tien-trinh-va-tien-trinh-con",
      "finding_ids": [
        "S08",
        "S09"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang",
      "finding_ids": [
        "S10",
        "S11"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri",
      "finding_ids": [
        "S12",
        "S13",
        "S14"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": []
}
```

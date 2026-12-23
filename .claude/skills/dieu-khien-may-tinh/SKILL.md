---
name: dieu-khien-may-tinh
description: Điều khiển ASUS, Desktop và các máy Windows đã khai báo từ Claude Code (cloud hoặc máy cá nhân) qua devtunnel, dự phòng Remote Desktop Commander. Dùng khi cần xem máy nào online, chạy lệnh, đọc hoặc ghi tệp trên các máy đó, mở AnyDesk, Chrome Remote Desktop, UltraViewer. Trong kho này dùng bản này thay cho plugin dieu-khien-may-tinh 4.0. Remote Windows device management.
---

# Điều khiển máy tính trên Claude Code

Tệp này chỉ chứa phần riêng của Claude Code. Quy tắc an toàn, định danh máy, mã thoát và cách dùng ứng dụng nằm ở
`.agents/skills/dieu-khien-may-tinh/SKILL.md`. Đọc tệp đó trước thao tác thật đầu tiên trong phiên.

## 1. Phiên đang chạy ở đâu

- **Ngay trên máy đích** (tên máy trùng khớp hoàn toàn với tên đã khai báo, ví dụ phiên trên ASUS làm việc với ASUS): dùng Bash, Read, Edit của phiên. Không gọi bộ định tuyến, vì đó là đường vòng về chính máy này.
- **Đã gắn máy đích qua Remote Control** (máy đó có trong danh sách máy đã gắn của phiên): dùng công cụ của phiên với `_host` là tên máy đó.
- **Còn lại**, gồm phiên cloud: dùng lệnh ở mục 2.

## 2. Phiên cloud

```bash
D="$(git rev-parse --show-toplevel)/.agents/skills/dieu-khien-may-tinh/scripts/dkmt"
"$D" list_devices
"$D" call get_config --device ASUS --json
"$D" call start_process --device Desktop --args-file "$TEP_JSON"
```

- Không cần cài gì trước. Container chỉ cần `python3`; có thêm `cargo` thì `dkmt` tự biên dịch. Khi chưa có bản Rust, `dkmt` trả lời ngay bằng bản Python và biên dịch ở nền khoảng 30 giây. Các lượt sau tự chuyển sang bản Rust. Đừng tự chạy `cargo build` hay chờ. Nếu biên dịch hỏng, `dkmt` ở lại bản Python; xem `~/.dkmt/bin/build.log`, sửa xong thì chạy `dkmt prepare`.
- Ghi tham số ra tệp JSON trong thư mục nháp rồi truyền `--args-file`, để `$`, dấu nháy và dấu `\` không bị shell đổi.
- Lệnh PowerShell dài: gộp nhiều bước vào một lượt `start_process`, vì mỗi lượt gọi tốn 0,5–2 giây trên đường mạng.
- Các lượt chỉ đọc, độc lập nhau thì gọi song song. Các lượt có tác dụng phụ thì gọi lần lượt.
- Chỉ mã `20` mới chuyển sang MCP Remote Desktop Commander. Mã khác `0` còn lại: dừng và làm theo bảng mã thoát.

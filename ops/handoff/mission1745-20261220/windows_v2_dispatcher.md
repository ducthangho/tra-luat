**Dispatcher · bổ sung bản nháp wp1777 r3 · bộ kiểm v2 trên Windows thật (DESKTOP-T9R33P2)**

Chạy 06:06:14Z–06:07:23Z dưới khóa máy của phiên này (lấy và nhả trong `C:\tl-win\p1777\tien-do-v2.txt`). Worktree base `63fe7a2b` + `git apply` đúng `ops/specs/wp1777/prototype-r3/proto3_L.diff` lấy từ `6c492824` (`126 4 ops/lease_publish.py`, rc 0). Git 2.56.0.windows.4; bản thật suy từ `--exec-path`: `C:\Program Files\Git\ucrt64\bin\git.exe`; env `_env_rong`; lệnh qua `_fx1777_chay`, kiểm bằng `_fx1777_rang_buoc` của prototype.

| Ca | Kết quả |
|---|---|
| Sạch: lệnh liệt kê, lệnh cạnh, discovery, mỗi lệnh 10 lần | **30/30 L_DAT** |
| W1: `git_exe` = `_git_exe_toi_thieu()` = `Git\cmd\git.exe` | L 12 **H3** |
| B1: đổi đồng nhất PID upload-pack | L_DAT (đúng E3-8) |
| RT-L03c: `cmd_name` gốc thành `status` | L 12 **H5** cmd_name gốc |
| RT-L04a: `child_exit.pid` = PID cha | L 12 **H5** child_exit |
| `data_json` khóa `windows/khac` | L 12 **H5** data_json |
| RH-1: dòng `atexit` thừa cuối | L 12 **H1** |

Mục *Windows* và *chua_do_duoc* của r3 ghi "bộ kiểm v2 trên trace Windows chưa đo": nay đã đo như trên. Chưa đo trên Windows: t270–t292 với git thật, các phép phá khác.

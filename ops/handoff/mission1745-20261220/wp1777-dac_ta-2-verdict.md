# Review đặc tả wp1777 · dac_ta/2

## 1. Xác minh

- **Vai trò & bề mặt thực thi:** Reviewer đặc tả độc lập, CHỈ ĐỌC (`provider: google_antigravity`, `model_family: gemini`, model phục vụ `Gemini 4 Neon`, `execution_surface: antigravity_cli`, `transport: machine/local`, sandbox chuẩn không mạng; Linux, `git version 2.43.0`, `Python 3.13` chạy `-B` / `PYTHONDONTWRITEBYTECODE=1`, `ruff 0.15.15`, `/bin/sh -> /usr/bin/dash`). Không sửa tệp nào của kho; mọi thực nghiệm chạy trên bản sao base dưới `/tmp/rvd1777b_*` và đã dọn sạch.
- **Định danh & tính toàn vẹn đối tượng:**
  - `HEAD`: `668c84776623331d8b518e4686fa80c8d5dc43a9` (nhánh `ops/wp1777-r2-spec`), tree `122bc0e753b33efd71460cbe1227ba068d9d161a`.
  - Cha base `HEAD^`: `63fe7a2bf63d8a72d50b8cbea6b139f0598e1d17` (merge PR #1804, `wp1800` đã tích hợp), tree `86327f03e95a8202be2fb951f386e7bf945f8742` — khớp [wp1777-r2.md](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L14).
  - Đặc tả [wp1777-r2.md](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md): SHA-256 `b3ec78c356dcb381c0bc225865edeaaae4accd0cc960bf6a29b1f5e77dc0e767` (khớp).
  - SHA-256 prototype khớp 3/3 lời khai tại [wp1777-r2.md L233](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L233): [proto.py](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777/prototype-r2/proto.py) `ff8e517a…e3a2895`, [proto_L.diff](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777/prototype-r2/proto_L.diff) `0d68f0ff…7eecf70`, [proto_T_dicru.diff](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777/prototype-r2/proto_T_dicru.diff) `440129b4…739e027`.
- **Hiệu lực ADR, classifier & phân loại Windows M3:**
  - `tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`: đạt 3/3 phép đo (`cat-file -e <OID>:…` `rc=0`, `<OID>^1:…` `rc=128`, `merge-base --is-ancestor <OID> 63fe7a2` `rc=0`).
  - `tran_dung_som: ADR-0069`: đứng riêng một dòng ở đầu tệp ([0069-dung-som-vong-va.md](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/docs/adr/0069-dung-som-vong-va.md) Q1).
  - Classifier [lease_publish.py](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/lease_publish.py) `_tinh_lop_tu_write_set(["ops/lease_publish.py", "ops/lease_publish_test.py"])` = `sensitive`.
  - Phân loại Windows theo đúng thứ tự [0060-dieu-kien-merge-va-moc-ready.md](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/docs/adr/0060-dieu-kien-merge-va-moc-ready.md#L43-L56) M3: bước 1 (không làn lưu trữ) → bước 2 (write set `ops/lease_publish.py`, `ops/lease_publish_test.py` chạm `subprocess`, `sys.platform`, `encoding=`, `os.sep`, `pathlib`) ⇒ **`windows: required`** (và `full_mutant_audit` bắt buộc theo M9).

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu từng finding của [wp1777-dac_ta-1-verdict.md](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/input/wp1777-dac_ta-1-verdict.md) ([wp1777-dac_ta-1.json](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/input/wp1777-dac_ta-1.json)):

| ID cũ | `class_slug` | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| **Z01** | `snapshot-observation-domain` | **`VÁ HỜ`** | Trên `proto_L._fx1777_rang_buoc` (Git 2.43.0 Linux), L chặn cả 5 phép phá ĐKC1 (`i`, `ii`, `iii`, `iv` ×2, `v` ×2) và B2, B3, B3b, B4, B5, B7, B8, B9, C5, C10; chấp nhận `bash -c` (`child_exit.pid == up_pid`, `rc=0`); `run2.py` + đo thêm trên `R` packed xác nhận `inotify` theo cửa sổ (`P_ref=2` ở ca sạch, `P_ref=0`/`P_ngoai=2`/`D=39` khi bẻ sang `D`, `R_ref=0`/`Rp=38` khi `GIT_DIR=R′`). Tuy nhiên tự đo còn nhiều lỗ hở trong chính hợp đồng L/T và đột biến: (1) **13 đường lách mới ngoài B1 và B3c của E3-8** cho L trả `rc=0 da_chung_nhan` (`Z06`, mục 4); (2) **mâu thuẫn nội tại mục 4 T**: so `kpid` với `sid` của **bản lưu** (chụp TRƯỚC `viec`) cho `kpid == pids(ban_luu)` là `True` trên `B1` (`[82,84]==[82,84]`), nên `PID kernel` không bác `B1`/`B3c`; còn nếu so với `ev`, cả `t3` (bị che bởi `ban_luu_match=False`) lẫn `t4` (bị che bởi `D=39`) vẫn làm T bác tổng thể; (3) `c7` **không** bị `B9` kiểu `run1.py` giết (`rc=12` do `child_id` `1 != 0`); 6 vế R2/R3/R5/R9 và bỏ qua `canh.<i>` (`mut_skip_canh x ĐKC1(v) → rc=0 da_chung_nhan`) thiếu đột biến; (4) `AF_UNIX` bind 114 byte lỗi `AF_UNIX path too long`, `Ino` bỏ sót thư mục con mới tạo (`events_on_Rp=0`) và `ref_tep` khớp giả `refs_evil`; (5) câu `Tiêu chí 10` `"bỏ cách ly local qua env của tiến trình test, bẻ discovery sang D"` trên L sạch trả `rc=0` mở `R`/`P`, không tạo được ca `"dù L 12"`. |
| **Z02** | `a3-1-migration-and-ast-gate-contract` | **`VÁ SINH LỖI MỚI`** | Áp `proto_L.diff` (`+63/−3`) trên bản sao base `63fe7a2`: `_kiem_a_wp1758()` `rc=0` ĐẠT, `t258` `1/1` (`4 lời gọi subprocess.*, vi phạm 0`), ruff F delta `0` (2 F841 nền); trước di trú đúng **16/27** ca đỏ (`t270–t274, t276, t278–t281, t284, t286, t287, t289, t291, t292`). Sau áp `proto_T_dicru.diff` (`+24/−23`): **22/24** đạt (`t258, t270–t290` đều xanh, 4 điểm gốc trên `cfe4b8c3` đã đóng). Tuy nhiên bản vá di trú cho nền `wp1800` sinh lỗi mới và bỏ sót trong `t291`/`t292`: (1) điểm 4 (`_fx1800_mo` dùng `rpartition("/")[0] in sids`) làm sai `mo` trên 3 kịch bản `S6` của `t291` (`S6 sid con không lồng` ra `[]` thay vì `('P',)`; `S6 sid gốc rỗng` ×2 ra `['?', 'P']` vì `"" in sids` khớp cả root); (2) điểm 5 khai sai *"và T vẫn thấy P"* cho cả 7 kịch bản `S` (S4 là `()`, S5 là `('P','P')`, S6 không `/` là `()`); (3) quét trọn 37 đột biến của `t292` (không dừng ở `n1b`) lộ **thêm 3 đột biến gãy** ngoài `n1b`: `n2 × S4`, `U15 × S6` (×2), `U16 × S6` đều bị R1/R2/R5 chặn `rc=12` trước `_fx1776_phuc_vu` (`ly_do_giet=False`), khiến `U15`/`U16` chết hoàn toàn nếu không gọi thẳng `_fx1776_phuc_vu` (cộng `n9` bị R8 chặn ở `N.bare2`). |
| **Z03** | `windows-platform-skip-and-runtime-contract` | **`VÁ SINH LỖI MỚI`** | Đã bỏ luật `dash`-only `up_pid != child_exit.pid` và luật cấm trùng PID tuần tự, đo trên Windows thật (`DESKTOP-T9R33P2`, [windows_dispatcher.md](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/input/windows_dispatcher.md): `cmd`/`bin` `12/12` lệch, `ucrt64` `8/8` khớp), xác nhận `argv[0]` `.exe` khớp `ntpath.basename().casefold()`, lọc chặt `sys.platform == "win32"` cho E3-5 không `SO_BO_QUA` và giữ bộ đọc riêng của T cho `t1`/`t2` trên cả hai nền. Tuy nhiên cơ chế mới sinh 2 lỗi: (1) quy tắc suy `git` thật từ `git --exec-path` (`<tiền tố>/libexec/git-core → <tiền tố>/bin/git(.exe)`) **sai ngay trên Linux Debian/Ubuntu thực đo** (`git --exec-path` trả `/usr/lib/git-core`, `/usr/libexec/git-core` không tồn tại); (2) thiếu hợp đồng `KHÔNG ĐO` và chốt tổng `khong_do = {"t3", "t4"}` trên `win32` cho ca `Cửa sổ inotify` và trình đột biến 17 mục (chỉ ghi `(chỉ Linux)`). |
| **Z04** | `spec-metadata-and-lineage-consistency` | **`ĐÃ VÁ THẬT`** | Toàn bộ 5 điểm của `dac_ta/1` đã sửa khớp: 5/5 đoạn nguyên văn chính + Tiêu chí 14 ở `§3.2` + toàn bộ cụm chuyển đến E3-1/E3-3 khớp byte-exact; `## Phân giao` và `§3.2` đầy đủ E3-1/E3-3/E3-5/E3-8, hai hàng nghiệm thu, `depends_on` `wp1800`, base `63fe7a2`/tree `86327f03`; `hinh_dang_ke_thua` khớp Q3/Q5 từ `wp1773` (`2f6f97c`, `c801809`) và `wp1777/dac_ta/1`; `ADR-0070` ghi rõ nằm ở `origin/master` (`deda408`) chưa có trên base; `write_set_hash`, 6/6 `required_checks` và 3 SHA-256 prototype khớp 100%. |
| **Z05** | `implementation-size-feasibility` | **`ĐÃ VÁ THẬT`** | Số học khớp (`L 63+32=95`, `T 55+45+45+30+60+70+55+65+40=465`, tổng `560`, `×1,25 = 700 ≤ 700`); khối YAML `nang_tran` (đã được chủ kho duyệt `7880863075`) khớp từng byte SHA-256 kể cả `\n` cuối (`e1a5f8db…f55c09`); đối chiếu nền đo thật (`proto_L +63`, `proto_T_dicru +24`, `proto.py+run1+run2 = 415` gồm fixture trùng) cho thấy mức trần `700` khả thi kể cả khi cộng phần vá `Z01`/`Z06`/`Z02`/`Z03` (~30–60 dòng thêm trên dự toán 560). |

## 3. Nguyên văn và phân giao

- **Đối chiếu nguyên văn với [wp1751-r3.md](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/input/wp1751-r3.md) (SHA-256 `7f129d90…8316a5`):**
  - 5/5 khối trong `## Nguyên văn thuộc A3-2c` (Tiêu chí 10, ĐKC1, ĐKC2, hàng `Gốc tin cậy`, hàng `Ràng buộc chứng cứ`) và Tiêu chí 14 ở `§3.2 acceptance_criteria[-1]` **khớp byte-exact (`True`)**. (Tiêu chí 14 ở [L159](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L159) bổ sung cụm *"bảng vế → ca → đột biến kèm kết quả đo"* theo mẫu [wp1800-r2.md L253](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/input/wp1800-r2.md#L253), còn bản nguyên văn giữ ở `§3.2`.)
  - Toàn bộ 8 cụm trích phần chuyển đến E3-1 và E3-3 tại [L54](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L54) khớp nguyên văn với `wp1751-r3.md`, `wp1780-r2.md` (`0ef255c6`), và `wp1800-r2.md` (`b226a871`).
- **Ranh giới Tiêu chí 10 với `wp1800` và `wp1779` ([L27](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L27)):** Đúng và đủ theo kiểm tra trên mã nguồn [lease_publish_test.py](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/lease_publish_test.py):
  - *"ref thường khác HEAD bị thay bởi symref cùng OID tại P"* → đã nghiệm thu tại `wp1800` B17 (`t289`, L17459).
  - *"đổi nguồn lưu trữ"* → đã nghiệm thu tại `wp1800` B10/B11/B13/B26/B27 (`t288`, `t289`, gồm `packed-refs` vs ref lá `master`) và `wp1777` r2 giữ thêm cả `P packed` và `P loose` ở nhóm ca sạch.
  - *"dữ liệu cạnh thiếu hoặc khác advertisement"* → đã nghiệm thu tại `wp1779` (`t278` thiếu cạnh/rc≠0/đầu ra rỗng, `t279`) và `wp1800` (`B14`/`B15`/`S11`/`S11b` bước 5 đối chiếu ba nguồn, `t289`/`t291`).
- **Phần chuyển đến E3-1 và E3-3:** Đủ và khớp phạm vi cắt vế ở `wp1780-r2.md` (`0ef255c6`) và `wp1800-r2.md` (`b226a871`).
- **Kiểm phạm vi E3-8 ([L89, L183](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L89)):** E3-8 chỉ miễn L cho đúng **2 đường lách gắn với PID `upload-pack`** (`B1` đổi đồng nhất PID upload-pack; `B3c` phát lại trace discovery viết lại mã, PID gốc và mọi `time`). Tuy nhiên tự đo ở mục 4 cho thấy L còn **13 đường lách khác ngoài B1/B3c** — trong đó `RT-L03a` (tráo `local` → `canh.0`) và `RT-L05` (phát lại `L0.local` → `N.local` không sửa `time`, không có `upload-pack`) còn lọt cả vế `PID kernel` (`SO_PASSCRED`) của T, chứng tỏ ranh giới E3-8 chưa bao phủ và hợp đồng R1–R9 chưa kín.

## 4. Tự đo

Thực hiện trên bản sao base `63fe7a2` dưới `/tmp/rvd1777b_*` (Git `2.43.0`, Python `3.13 -B`, `GIT_CONFIG_GLOBAL=/dev/null` cho `proto.py` vì môi trường có `commit.gpgsign=true`).

### (a) Đối chiếu lời khai di trú trên prototype L & T

- Áp `proto_L.diff`: `ops/lease_publish.py` `+63/−3`; `ruff check --select F` delta `0` (2 lỗi F841 có sẵn tại L217–218); `_kiem_a_wp1758()` `rc=0` ĐẠT; `t258` `1/1` (`4 lời gọi subprocess.*, vi phạm 0`).
- Chạy 27 ca (`t27*`, `t258`, `t270–t292`) **trước** `proto_T_dicru.diff`: **11/27 PASS, 16 FAIL** — đúng danh sách 16 ca đỏ Dispatcher khai (`t270–t274, t276, t278–t281, t284, t286, t287, t289, t291, t292`).
- Áp `proto_T_dicru.diff` (`+24/−23`): **22/24 PASS** (`t258, t270–t290` đều xanh), còn **2 ca đỏ** (`t291`, `t292`). Quét sâu **toàn bộ** kịch bản của `t291` và **toàn bộ 37 đột biến** của `t292` lộ phần vượt quá lời khai điểm 5–6 (chi tiết ở mục 6).

### (b) Đối chiếu lại ma trận Z01 và inotify trên prototype

- Chạy toàn bộ 20 kịch bản (`run1.py` + `B3c` từ `run5.py`) trực tiếp trên **`lp._fx1777_rang_buoc`** của `proto_L.diff`: ca sạch `L_DAT`; L chặn 12 toàn bộ ĐKC1(`i`, `ii`, `iii`, `iv` ×2, `v` ×2), `B2`, `B3`, `B3b`, `B4`, `B5`, `B7`, `B8`, `B9`, `C5`, `C10`; chỉ lọt `B1`, `B3c` và `C2` (mã cố định) — đúng lời khai. Mô phỏng `bash -c` (`use_shell=True`, `child_exit.pid == up_pid`) trên full `_anh_ref_nguon_fixture`: `rc=0 da_chung_nhan`.
- Chạy `run2.py` (`inotify` theo cửa sổ `Popen`): `A_sach_P_packed` & `B_sach_P_loose` đều `local R_ref=6`, `canh R_ref=2`, `bare P_ref=2 | P_ngoai=2`, `Rp=0 D=0`; `C_bo_tri_P_va_insteadOf_D` cho `bare P_ref=0 | P_ngoai=2`, `D=39`; `D_bo_cach_ly_local_GIT_DIR_Rp` cho `local R_ref=0`, `Rp=38`. Đo thêm `R` sau `pack-refs --all`: `local R_ref=4`, `canh R_ref=2`, `bare P_ref=2`.

### (c) Red-team tìm đường MỚI để L trả `rc=0 da_chung_nhan` ngoài B1 & B3c (chạy trên full `_anh_ref_nguon_fixture` + `proto_L.diff`)

| Mã phản chứng | Thao tác trên bằng chứng (ngoài B1 & B3c) | Kết quả tự đo trên L | Ghi chú cơ chế |
|---|---|---|---|
| **RT-L01** | Bơm `child_start` + `child_exit` (`code=128`, `argv=["/bin/evil","x"]`) vào `nhom[con[0]]` (`sid` của `upload-pack`) | **`rc=0 da_chung_nhan`** | R9 chỉ kiểm `nhom[g]`, không cấm spawn bổ sung của tiến trình phục vụ |
| **RT-L02a** | Ghép sự kiện `upload-pack` của lượt cũ `L0` (sớm hơn 250 ms, **không sửa `time`**) vào `sid` gốc của `N.bare` (`child.exit.time < root.start.time`) | **`rc=0 da_chung_nhan`** | R6 chỉ so `start.time ≤ exit.time` riêng từng `sid`, không so thứ tự xuyên tiến trình |
| **RT-L02b** | Đổi chỗ `child_start.time` ↔ `child_exit.time` và dời `child_start` xuống sau `exit` của gốc | **`rc=0 da_chung_nhan`** | R6/R9 không kiểm `root.start ≤ child_start ≤ child.start ≤ child.exit ≤ child_exit ≤ root.exit` |
| **RT-L03a** | Tráo `N.local.ev.json` (`for-each-ref`) sang `N.canh.0.ev.json` (`symbolic-ref`), chỉ đổi `ma` và PID gốc (**không sửa `time`, không `upload-pack`**) | **`rc=0 da_chung_nhan`** *(cả `T_kernel` cũng PASS: `kpid=[86]==sid=[86]`!)* | L không kiểm `start.argv` hay `cmd_name` gốc khớp lệnh vừa gọi |
| **RT-L03b** | Thay `N.local.ev.json` bằng trace2 từ lệnh `git -C Rp for-each-ref` thật (`start.argv` chứa đường `Rp`!), giữ `N.local.setup.txt` của `R` | **`rc=0 da_chung_nhan`** | L không kiểm `start.argv` của lệnh local |
| **RT-L03c** | Sửa `N.bare.ev.json`: `start.argv` gốc và `child_start.argv` trỏ `D.git`, `cmd_name` gốc thành `"status"` | **`rc=0 da_chung_nhan`** | Cả `_fx1777_rang_buoc` lẫn `_fx1776_phuc_vu` không kiểm `start.argv`/`cmd_name` gốc và `child_start.argv` |
| **RT-L04a / a2** | Trên ca `use_shell=True` (mặc định cả Linux & Windows): đặt `child_exit.pid == p.pid` (PID cha) hoặc **xóa hẳn `child_exit.pid`** | **`rc=0 da_chung_nhan`** (cả 2) | R9 không kiểm gì về `child_exit.pid` khi `use_shell is True` |
| **RT-L04b** | Xóa khóa `"child_id"` trên cả `child_start` lẫn `child_exit` (`None == None`) | **`rc=0 da_chung_nhan`** | R9 không đòi `type(child_id) is int` |
| **RT-L04c** | Đặt `exit.code = false` và `child_exit.code = false` (JSON boolean) | **`rc=0 da_chung_nhan`** | Python `False != 0` là `False`; thiếu `type(code) is int` |
| **RT-L04d** | Đặt `start.time = "….19Z"` (0,19 s) > `exit.time = "….1Z"` (0,10 s) trong `[lo, hi]` | **`rc=0 da_chung_nhan`** | `proto_L.diff` so chuỗi `bd["time"] > kt["time"]` (`'9' < 'Z'`) thay vì đối tượng `datetime` |
| **RT-L04e** | Xóa `"time"` khỏi `child_start`/`child_exit` và đưa dòng `exit` lên trước `start` (cùng `time`) | **`rc=0 da_chung_nhan`** | `if "time" in d` bỏ qua sự kiện bị xóa `time`; R5/R6 không kiểm thứ tự bản ghi |
| **RT-L04f** | Đặt `sid` của `upload-pack` thành `<root_sid>/-P00000000` (`PID=0`, thiếu phần thân trước `-P`) | **`rc=0 da_chung_nhan`** | R2/R9 không chặn `pid == 0` hay thân rỗng trước `-P` |
| **RT-L05** | Phát lại `L0.local` vào `N.local` sau 50 ms, chỉ đổi `ma` và PID gốc (**không sửa `time`, không có `upload-pack`**) | **`rc=0 da_chung_nhan`** *(cả `T_kernel` cũng PASS: `kpid=[90]==sid=[90]`!)* | Ngoài phạm vi E3-8 (không có `upload-pack`); `PID kernel` của T cũng không bắt được, chỉ so byte bản lưu bắt được |

### (d) Red-team tìm đường để T bỏ sót (`PID kernel`, `bản lưu`, `inotify`, `AF_UNIX`)

- **Mâu thuẫn `bản lưu` vs `PID kernel` ([wp1777-r2.md L99, L101–102](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L99-L102)):** Mục 1 chụp `bản lưu` **trước** `viec`, rồi mục 4 đòi so `kpid` với `sid` của **bản lưu**. Tự đo trên `B1`: `ban_luu_match=False`, **`kpid == pids(ban_luu)` = `True`** (`[82,84]==[82,84]`), còn `kpid == pids(ev)` = `False` (`[82,84]!=[82,184]`). Viết đúng theo mục 4 thì `PID kernel` **không bao giờ bác `B1` hay `B3c`**; ngược lại, nếu so với `ev`, cả mục 3 (`ban_luu`) lẫn mục 4 (`kpid`) cùng bác `B1`, làm đột biến `t3` bị che trừ phi kiểm riêng kết luận của kênh `PID kernel`.
- **`AF_UNIX` 108 byte & payload datagram:** Đo trực tiếp `socket.bind` đường dẫn 114 byte ⇒ `OSError: AF_UNIX path too long` (rủi ro đỏ thật khi `TMPDIR` dài hoặc chạy trong `San()` lồng như `t286`); `proto.py` bỏ qua `data` của datagram (không kiểm `sid` khớp `ma`) và spec dùng chung `<sock riêng của lượt>` cho nhiều lệnh thay vì mỗi lệnh một socket riêng trong thư mục tạm ngắn.
- **`inotify` (`proto.py::Ino` & `ref_tep`):** Đo trực tiếp trên `Rp/.git/refs/heads/sub`: tạo thư mục con sau khi khởi tạo `Ino` rồi đọc tệp bên trong ⇒ **`events_on_Rp=0`** (mù hoàn toàn); `proto.ref_tep([('P','refs_evil',False)], 'P')` trả `[('P','refs_evil',False)]` (lỗi khớp tiền tố `"refs"` thiếu `"/"`); `Ino` không kiểm `inotify_init1 < 0`, `inotify_add_watch < 0`, `IN_Q_OVERFLOW` và không `os.close(fd)`.
- **Ca `Tiêu chí 10` `"T bác mở nhầm kho dù L 12 (bỏ cách ly local qua env của tiến trình test, bẻ discovery sang D)"` ([L132](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L132)):** Tự đo trên `proto_L` sạch với `os.environ` chứa cả `GIT_DIR=Rp/.git` và `GIT_CONFIG_COUNT` insteadOf→`D` ⇒ **`rc=0 da_chung_nhan`** (L cách ly tốt nên mở `R`/`P`, không mở `R′`/`D` và không trả 12). Để đo vế *"dù L 12"*, phải chạy trên bản L đột biến `m1`/`n1a` (hoặc bơm vào `env` trong `_fx1777_boc`), trong khi `t1`/`t2` đo bản đột biến `m1+m2` (`L rc=0`, T thấy `Rp`) và `n1a+n2` (`L rc=0`, T thấy `D`) — cả hai đã đo trực tiếp trên `proto_L` đều khớp.

## 5. Đột biến

Tự đo các mục chạy được của bảng `c1–c13, t1–t4` ([wp1777-r2.md L138–155](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L138-L155)) trên `proto_L` (`c1`, `c2`, `c7`, `c11`, `t1`, `t2`) cùng `run1.py` (`c3–c10`):

- **Đạt đúng lý do:** `c1` (`→ rc=12` R1 ở `C1.local`), `c2` (trên **cùng một `P`**, 2 thư mục trace `trace1`/`trace2`: `rc1=0`, `rc2=0 da_chung_nhan` — đặc tả cần ghi rõ 2 thư mục trace dùng **cùng fixture `P`**, nếu dựng 2 `P` khác inode thì `_fx1776_phuc_vu` sẽ chặn trước), `c3`, `c4`, `c5`, `c6`, `c8`, `c9`, `c10`, `c11` (`→ rc=0 da_chung_nhan` trên ĐKC1 `(i)`), `t1` (`m1+m2`, `L rc=0 da_chung_nhan`, T thấy `R′`), `t2` (`n1a+n2`, `L rc=0 da_chung_nhan`, T thấy `D`).
- **Đột biến sống / bị che / giết sai lý do (đã tự đo):**
  1. **`c7` không bị `B9` (kiểu `run1.py`) giết:** Trong `run1.py`, `B9` chèn `child_start` thừa (`child_id=1`) vào **vị trí 0** (`cs[0]`). Khi đột biến `c7` bỏ `len(cs) != 1 or len(ce) != 1 or len(con) != 1`, vế `cs[0].child_id (1) != ce[0].child_id (0)` **vẫn chặn `rc=12`** (đo: `c7 x B9_insert_before_child_id_1 → rc=12`, chỉ `append_after_child_id_1` hoặc `insert_before_child_id_0` mới ra `rc=0`).
  2. **`t3` và `t4` bị che bởi cổng khác của T:** Ở `t3` (`B1`), mục 3 (`ev == bản lưu`) vẫn `False` nên T vẫn bác tổng thể dù bỏ `PID kernel`; ở `t4` (`Cửa sổ inotify`, bẻ sang `D`), chiều âm `D = 39 != 0` vẫn làm T bác tổng thể dù `P_ok` chuyển thành `True` (`(0+2) >= 1 and 39 == 0 → False`). Phải khẳng định riêng trên **vị từ đích** (`kpid_ok`, `P_cua_so_ok`), không gộp vào *"T bác"*.
- **Các câu "phải" trong hợp đồng L chưa có đột biến (và nhiều vế chưa có ca):**
  1. R2 (thành phần rỗng / thiếu `-P` / `PID=0`);
  2. R3 (đúng một `sid` gốc);
  3. R5 vế số lượng (đúng một `start`, đúng một `exit` — `c4` chỉ bỏ `exit.code`);
  4. R9 các vế: `child_id` khớp, `child_exit.code == 0`, `sid` con lồng trực tiếp dưới gốc, `PID con != PID gốc`;
  5. Áp `_fx1777_rang_buoc` cho **`canh.<i>`** (đã tự đo `mut_skip_canh` bỏ qua `.canh.` trên ĐKC1 `(v)` tráo `local→canh` cho **`rc=0 da_chung_nhan`**, trong khi `c11` chỉ đo ĐKC1 `(i)` ở `bare`);
  6. Các chốt mới cần thêm để bịt `Z06` (cấm `child_start`/`child_exit` trong `nhom[con[0]]`, thứ tự thời gian xuyên tiến trình, so `start.argv`/`cmd_name` gốc và `child_start.argv`, `child_exit.pid` khi `use_shell=True`, `type(code) is int`).

## 6. Di trú

Quét lại [lease_publish_test.py](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/lease_publish_test.py) từ dòng 15770 bằng đúng mẫu regex của đặc tả (`bang_chung|GIT_TRACE2|_chay_utf8|_fx1758_goi_git|da_chung_nhan|chua_chung_nhan|nguon_chung_nhan|"/" in`): **47 dòng khớp** trên 16 hàm.

- **Điểm 1, 2, 3:** Đúng và đã đo xanh `t258`, `t270–t290` trên bản sao base sau `proto_L.diff` + `proto_T_dicru.diff` (nhớ bổ sung ở điểm 3 chốt mã `GIT_TRACE2_PARENT_SID` đôi một khác nhau trong `t278`, `proto_T_dicru.diff` mới loại khỏi `chung`).
- **Điểm 4 (CÓ LỖI MỚI):** `_fx1800_mo` viết `d.get("sid", "").rpartition("/")[0] in sids` làm gãy 3 kịch bản `S6` trong `t291`:
  - `S6 sid con không lồng dưới gốc`: `"X/<tail>".rpartition("/")[0] == "X"` không thuộc `sids` ⇒ `mo=[]` (kỳ vọng cũ `('P',)`).
  - `S6 sid gốc rỗng, sid con không có /` và `S6 sid gốc rỗng, sid con /con`: `"".rpartition("/")[0] == ""` thuộc `sids` ⇒ khớp luôn cả bản ghi `start` gốc (`argv[1] = "-C"` → `"?"`) ⇒ `mo=['?', 'P']` (kỳ vọng cũ `()` và `('P',)`).
- **Điểm 5 (KHAI SAI `mo`):** Đặc tả ghi *"giữ rc 12, bước (1, 1, 1, 3) và T vẫn thấy P"* cho cả 7 kịch bản S, nhưng `S4` có `mo=()`, `S5` có `mo=('P','P')`, hai ca `S6` không `/` có `mo=()`. Ngoài ra `S6 sid con đuôi rỗng` trên `proto_L.diff` hiện nổ `AttributeError` (phải đổi sang lỗi R2 sạch như đặc tả đòi).
- **Điểm 6 (SÓT 3 ĐỘT BIẾN GÃY TRONG `t292`):** Đặc tả chỉ nêu sửa neo `n1b`, nhưng đo đủ 37 đột biến của `t292` lộ thêm **3 đột biến gãy (`4` tổ hợp)** do `_fx1777_rang_buoc` chạy trước `_fx1776_phuc_vu`:
  - **`n2 × S4 bỏ start con`:** `rc=12` (R5 chặn trước) thay vì `rc=0` ⇒ `ly_do_giet=False` (cần thay `S4` trong danh sách giết `n2` bằng `S7`/`S9`, giữ `S1`, `S2`, `S10`);
  - **`U15 × S6` (×2) và `U16 × S6`:** `rc=12` (R1/R2 chặn trước) thay vì `rc=0` ⇒ **`U15` và `U16` thành đột biến chết** qua `_anh_ref_nguon_fixture`, phá chốt tổng `37/37` của `t292` (cần kiểm trực tiếp `_fx1776_phuc_vu` cho `U15`/`U16` như `t279` gọi thẳng `_fx1779_canh_dau`, hoặc cập nhật bảng giết `t292` rõ ràng);
  - *(Ghi nhận thêm)* **`n9`**: chạy `N.bare2` bị R8 chặn `rc=12` vì `"N.bare2".endswith(".bare")` là `False`; `t292` vẫn qua nhờ `dem==(1,1,1,4)`, nhưng lý do trên `B16`/`B21`/`S1`/`A1` đổi sang chẩn đoán R8 thay vì `n9` chạy trọn vẹn.
- **Điểm 7 (`_fx_san` dùng `git` thật):** Xem mục 7 về lỗi quy tắc `git --exec-path` trên Linux Debian/Ubuntu.

## 7. Windows

*(Môi trường phiên này là Linux, không có máy Windows thật; đánh giá dựa trên [windows_dispatcher.md](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/input/windows_dispatcher.md), đọc mã và mô phỏng Linux. Các điểm chưa đo trên Windows thật: trọn bộ `t270–t292` và `t293+` với `ucrt64\bin\git.exe`, toàn bộ phép phá trên trace Windows, hành vi `W1` khi `CONG_CU_GIT` trỏ thẳng bản thật.)*

- **R4 với trình khởi chạy (W1) & PID tái dùng & `argv[0]` & khung thời gian & AST/`t258`:**
  - Số đo DESKTOP-T9R33P2 hợp lý: `Git\cmd\git.exe` và `Git\bin\git.exe` lệch PID `12/12`, `ucrt64\bin\git.exe` (kể cả dưới `_env_rong` với `PATH=ucrt64\bin`) khớp `Popen.pid` `8/8`, `use_shell=true`, `argv[0]` kết thúc `git-upload-pack.exe` khớp `wp1800`. Mô phỏng W1 trên Linux bằng wrapper không `exec` trả `rc=12` R4.
  - Bỏ luật cấm trùng PID giữa các lệnh kế tiếp giải quyết dứt điểm nguy cơ flaky do Win32 tái dùng PID.
  - Khung `[t0 − 2 s, t1 + 2 s]` an toàn (lưu ý nhỏ: độ trễ khởi chạy `982 ms` vốn nằm *giữa* `t0` và `t1` nên luôn ở trong `[t0, t1]`; biên `±2 s` là để bù độ phân giải đồng hồ ~15,6 ms trên Win32).
  - `_fx1777_chay` dùng `subprocess.Popen` đọc bytes, decode UTF-8 strict, đạt `t258` (`4 subprocess.*, 0 vi phạm`) và `_kiem_a_wp1758()` (`rc=0`).
- **Hai lỗi cần sửa trong hợp đồng đa nền / Windows (`Z03`):**
  1. **Quy tắc suy `git` thật từ `git --exec-path` sai trên Linux thực đo ([L63](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L63)):** Đặc tả ghi `<tiền tố>/libexec/git-core → <tiền tố>/bin/git(.exe); trên Linux quy tắc ấy cho /usr/bin/git`. Thực đo trên Linux của phiên này (cùng họ Debian/Ubuntu với `ubuntu-latest` CI): `git --exec-path` trả **`/usr/lib/git-core`** (`/usr/libexec/git-core` không tồn tại!). Quy tắc phải hỗ trợ cả `libexec/git-core` lẫn `lib/git-core` (hoặc suy qua `Path(exec_path).parent.parent / "bin" / ("git.exe" if sys.platform == "win32" else "git")` kèm xác minh `is_file()`, gọi `[mod._git_exe_toi_thieu(), "--exec-path"]` thay vì `"git"` trần). Đồng thời trên Windows, `W1` nên lấy trình khởi chạy qua `mod._git_exe_toi_thieu()` (và fail-close nếu bằng đúng bản thật) thay vì viết cứng `Git\cmd\git.exe`.
  2. **E3-5 trên Windows cho `Cửa sổ inotify` và đột biến `t3`, `t4`:** Đặc tả lọc đúng `sys.platform == "win32"` cho mục 4, 5 ở T và không dùng `SO_BO_QUA`, nhưng ở bảng `nghiem_thu` ([L133](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L133)) ca `Cửa sổ inotify` chưa ghi nhánh `KHÔNG ĐO` trên `win32`, và bảng đột biến ([L153–154](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L153-L154)) chỉ ghi `(chỉ Linux)` cho `t3`, `t4` mà chưa chốt công thức tổng `so_giet == so_khai - len(khong_do)` với `khong_do = {"t3", "t4"}` khi `sys.platform == "win32"` và `set()` trên Linux (mẫu đã chốt ở `wp1800` `V01`).

## 8. Dự toán và khối

- **Dự toán kích thước & `nang_tran` 700 ([L187–214](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L187-L214)):**
  - Số học khớp: `L = 63 + 32 = 95`; `T = 55 + 45 + 45 + 30 + 60 + 70 + 55 + 65 + 40 = 465`; tổng = **`560`**; `560 × 1,25 = 700,0 ≤ 700`.
  - Khối YAML `nang_tran` (300 byte kể cả `\n` cuối): SHA-256 = `e1a5f8dbc350f03a269485538b61f89f91f9ee8a21531b9cb3e5eb4567f55c09` — **khớp 100%** với `§3.2 size_exception_sha256` ([L300](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L300)).
  - Mức trần `700` đã được chủ kho duyệt (`7880863075`) và khả thi theo số đo prototype kể cả sau khi bổ sung phần vá của lượt này (`Z01`/`Z06`/`Z02`/`Z03`).
- **Khối `§3.2` ([L235–307](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L235-L307)):**
  - `write_set_hash` = `21b506e32ed05228ca0c2ba80c1660ece1acd1b0301c187ee9d504f9705a188b` khớp `sha256(json.dumps(["ops/lease_publish.py","ops/lease_publish_test.py"], separators=(",",":")))`.
  - `depends_on`: `["wp1758", "wp1779", "wp1780", "wp1800"]`, `predecessor`: `"wp1773"`, `revision`: `2`, `e3_de_nghi`: `["E3-5", "E3-8"]`, 6/6 `required_checks` khớp job thật trong [ci.yml](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/.github/workflows/ci.yml) và [lease-pr.yml](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/.github/workflows/lease-pr.yml), `acceptance_criteria` và `land_obligations` khớp văn xuôi. *(Lưu ý khi ra r3: sửa văn xuôi cho `Z01`/`Z06`/`Z02`/`Z03` thì đồng bộ lại `acceptance_criteria` và `can_cu` YAML nếu đổi dự toán — khi ấy phải tính lại `size_exception_sha256`.)*
- **`hinh_dang_ke_thua` ([L208–225](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L208-L225)):** Khớp 100% ADR-0069 Q3/Q5 khi đối chiếu `git show 2f6f97c:ops/specs/wp1773/review/verdict_lop/dac_ta-1.json`, `git show c801809:ops/specs/wp1773-r1.md` và `wp1777-dac_ta-1.json`.

## 9. Bảng lớp

Sau `dac_ta/2`: **3 lớp mở** (**4 finding**: `0 P0`, `3 P1`, `1 P2`, `0 P3`), **2 lớp đóng** (`Z04`, `Z05`). Chuyển tiếp `|F|/|U|` của chuỗi `dac_ta`: `2/5 = 40%` (lần đầu `< 50%`; dừng cứng Q4 mục 4 cần hai chuyển tiếp liên tiếp `< 50%`). **Cảnh báo bộ đếm ADR-0069 Q4:** lớp **`snapshot-observation-domain` lên lần thứ 4** ⇒ bắt buộc ghi **mục sổ `xet_lai_cach_lam` MỚI** neo `lop=snapshot-observation-domain loai=dac_ta luot=2` (Q4 mục 2, Q6) trước khi lập r3; **lần thứ 5 sẽ là dừng cứng** (tách packet). `revision 2` còn đúng 1 revision thường (`r3`) trong trần 3 của Q2.

| `class_slug` | Trước lượt 2 → **Sau lượt 2** | ID lượt 2 | Mức cao nhất | Trạng thái | Cách vá chung | Phép kiểm đóng lớp |
|---|---:|---|---:|---|---|---|
| `snapshot-observation-domain` | 3 → **4 (CẦN SỔ Q6; lần 5 dừng cứng)** | `Z01`, `Z06` | **P1** | `mo` | Siết L (R1–R9): cấm `child_start`/`child_exit` trong `nhom[con[0]]`; kiểm thứ tự thời gian xuyên tiến trình (`root.start ≤ child_start ≤ child.start ≤ child.exit ≤ child_exit ≤ root.exit`, so bằng `datetime`, mọi sự kiện đều có `time`, thứ tự dòng `start` trước `exit`); đối chiếu `start.argv` & `cmd_name` gốc với `[git_exe, *doi_so]` và `child_start.argv` với P; đòi `type(code) is int`, `type(child_id) is int`, `child_exit.pid` nguyên dương `≠ p.pid` cả khi `use_shell=True`, `pid(con) > 0`; tách rạch ròi kênh `bản lưu` vs `PID kernel` (so `kpid` với cả `bản lưu` lẫn `ev`, kèm ghi rõ giới hạn `local`/`canh` replay ở E3-8/T); sửa `t3`/`t4` kiểm đúng vị từ đích, `B9` cho `c7`, thêm đột biến R2/R3/R5/R9/`canh.<i>` và chốt mới; bọc `AF_UNIX` trong thư mục tạm ngắn mỗi lệnh 1 socket kèm kiểm payload `sid`; vá `Ino` (`<0`, `IN_Q_OVERFLOW`, `close`, `refs/`, watch đệ quy); làm rõ `Tiêu chí 10` `"dù L 12"` dùng `m1`/`n1a` hoặc `_fx1777_boc` | Chạy lại đủ 13 phản chứng `RT-L01..L05` trên full `_anh_ref_nguon_fixture`, kiểm `kpid` tách biệt khỏi `bản lưu` trên `B1`/`B3c`, kiểm `AF_UNIX` dưới `TMPDIR` > 100 ký tự, `Ino` với `refs_evil` và thư mục con mới, chạy đủ bảng đột biến mới gồm `c7`, `t3`, `t4`, `mut_skip_canh` |
| `a3-1-migration-and-ast-gate-contract` | 1 → **2** | `Z02` | **P1** | `mo` | Sửa điểm 4 (`_fx1800_mo` loại chuỗi rỗng `pref and pref in sids` và chốt rõ kỳ vọng `mo` cho từng ca `S6`); sửa điểm 5 ghi đúng `mo` thực tế cho `S4`, `S5`, `S6`; bổ sung vào điểm 6 di trú `t292` cho `n2` (bỏ `S4`, giữ `S1`/`S2`/`S10` hoặc thêm `S7`/`S9`) và `U15`/`U16` (kiểm trực tiếp `_fx1776_phuc_vu`), kèm ghi nhận `n9` | Áp cả hai diff L và T đủ điểm 1–7 lên bản sao base `63fe7a2`: `_kiem_a_wp1758()` `rc=0`, `t258` `1/1`, **`t270–t292` đạt 24/24** (gồm đủ 37/37 đột biến `t292`) |
| `windows-platform-skip-and-runtime-contract` | 1 → **2** | `Z03` | **P2** | `mo` | Sửa quy tắc `git --exec-path` hỗ trợ cả `libexec/git-core` lẫn `lib/git-core` (gọi `[mod._git_exe_toi_thieu(), "--exec-path"]`, kiểm tồn tại), lấy trình khởi chạy `W1` trên Windows qua `_git_exe_toi_thieu()`; bổ sung hợp đồng `KHÔNG ĐO` trên `sys.platform == "win32"` cho `Cửa sổ inotify` và công thức chốt tổng `so_giet == so_khai - len(khong_do)` với `khong_do = {"t3", "t4"}` trên `win32` / `set()` trên Linux | Kiểm suy `git` thật trên Linux (`/usr/lib/git-core` → `/usr/bin/git`) và mô phỏng Windows (`C:/Program Files/Git/ucrt64/libexec/git-core` → `ucrt64\bin\git.exe`), kiểm chốt tổng đột biến trên cả hai nhánh `win32` / `linux` |
| `spec-metadata-and-lineage-consistency` | 1 → **1** | — | — | `dong` | Đã đóng (`Z04 ĐÃ VÁ THẬT`) | — |
| `implementation-size-feasibility` | 3 → **3** | — | — | `dong` | Đã đóng (`Z05 ĐÃ VÁ THẬT`) | — |
| *(4 lớp kế thừa không xuất hiện: `sensitive-executor-routing`, `verified-traversal-budget`, `optimization-acceptance-oracle`, `early-stop-declaration-syntax`)* | 2 → **2** | — | — | *(kế thừa)* | Không xuất hiện ở `dac_ta/1`, `dac_ta/2` | — |

## 10. Findings

![P1] **Z06** · `snapshot-observation-domain` — **13 đường lách mới ngoài B1 và B3c của E3-8 khiến L trả `rc=0 da_chung_nhan` trên bằng chứng sai**, đã tự đo chạy được trên full `_anh_ref_nguon_fixture` sau khi áp [proto_L.diff](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777/prototype-r2/proto_L.diff) lên base `63fe7a2` (hợp đồng L tại [wp1777-r2.md L70–89](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L70-L89)): (1) **spawn bổ sung của tiến trình phục vụ (`RT-L01`)**: bơm `child_start` + `child_exit` (`code=128`) vào `nhom[con[0]]` (`upload-pack`) ⇒ **`rc=0 da_chung_nhan`** vì R9 chỉ kiểm `nhom[g]`, phá thẳng khẳng định *"số spawn bổ sung bị cố định bởi R8, R9"* ([L88](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L88)) và hàng `Ràng buộc chứng cứ`; (2) **ghép trace lượt cũ không sửa thời gian & sai thứ tự xuyên tiến trình (`RT-L02a`, `RT-L02b`, `RT-L04e`, `RT-L04d`)**: ghép sự kiện `upload-pack` của lượt `L0` (sớm hơn 250 ms, `child.exit.time < root.start.time`) vào `N.bare` không sửa `time`, hoặc đảo `child_start.time > child_exit.time` và dời `child_start` sau `exit` gốc, hoặc xóa `"time"` khỏi `child_start`/`child_exit` và đưa `exit` lên trước `start`, hoặc đặt `start.time = ".19Z" > exit.time = ".1Z"` trên phép so chuỗi của `proto_L.diff` ⇒ cả 4 đều **`rc=0 da_chung_nhan`**; (3) **không kiểm `start.argv`/`cmd_name` gốc và `child_start.argv` + phát lại lệnh local ngoài E3-8 (`RT-L03a`, `RT-L03b`, `RT-L03c`, `RT-L05`)**: tráo `N.local.ev.json` (`for-each-ref`) vào `N.canh.0.ev.json` (`symbolic-ref`) chỉ đổi `ma` và PID gốc (`RT-L03a`), thay `N.local.ev.json` bằng trace2 chạy thật trên `R′` có `argv` chứa `-C …/Rp` (`RT-L03b`), sửa `start.argv`/`child_start.argv` của `N.bare` trỏ sang `D.git` và `cmd_name="status"` (`RT-L03c`), và phát lại `L0.local` vào `N.local` sau 50 ms không sửa `time` (`RT-L05`) ⇒ cả 4 đều **`rc=0 da_chung_nhan`** — đặc biệt `RT-L03a` và `RT-L05` không có `upload-pack` (ngoài E3-8) và **cả `T_kernel` (`SO_PASSCRED`) cũng cho `PASS`** (`kpid=[86]==[86]`, `kpid=[90]==[90]`); (4) **lỗ kiểu/trường của R2/R5/R9 (`RT-L04a`, `RT-L04a2`, `RT-L04b`, `RT-L04c`, `RT-L04f`)**: khi `use_shell=True` (mặc định cả Linux & Windows), đặt `child_exit.pid == p.pid` hoặc xóa `child_exit.pid`; xóa `child_id` ở cả `child_start`/`child_exit`; đặt `exit.code = false` và `child_exit.code = false`; đặt `upload-pack` `sid = <root>/-P00000000` (`PID=0`) ⇒ cả 5 đều **`rc=0 da_chung_nhan`**. *(Gợi ý vá — **Ở đâu:** R2, R5, R6, R7, R9 và mục 5 E3-8 tại [wp1777-r2.md L70–89, L183](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L70-L89); **Thế nào:** R2 đòi thân trước `-P` khác rỗng và `pid > 0`; R5 đòi `type(code) is int and code == 0`, vị trí dòng `start` trước `exit`; R6 so `datetime` (không so chuỗi) và kiểm chuỗi thời gian `root.start ≤ child_start ≤ child.start ≤ child.exit ≤ child_exit ≤ root.exit`; R7 đòi mọi sự kiện đều có `time` hợp lệ; R9 cấm mọi `child_start`/`child_exit` trong `nhom[con[0]]`, đòi `type(child_id) is int`, `type(child_exit.code) is int and == 0`, `type(child_exit.pid) is int and child_exit.pid > 0 and child_exit.pid != p.pid` kể cả khi `use_shell=True`, và kiểm `start.argv` gốc khớp `[git_exe, *doi_so]` (cùng `cmd_name` tương ứng `for-each-ref`/`symbolic-ref`/`ls-remote`) và `child_start.argv` chứa `git-upload-pack` (hoặc chuẩn hóa khớp `P`); nói rõ đối với `RT-L05` (phát lại `local` cùng `argv`, đổi `ma`+`pid` trong 2 s) rằng L không phân biệt được tệp sau `Popen` và T bác bằng đối chiếu byte bản lưu chứ không bằng `PID kernel`; **Ca khóa:** đưa đủ `RT-L01..L05` vào bảng `nghiem_thu` và đột biến tương ứng; **Rủi ro:** khi so `start.argv[0]` gốc trên Windows cần kiểm khớp `git_exe` thực tế do Git for Windows ghi.)*

![P1] **Z01** · `snapshot-observation-domain` — **Mâu thuẫn nội tại và khoảng mù ở T cùng khiếm khuyết bảng đột biến** tại [wp1777-r2.md L99–106, L131–156](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L99-L156): (1) **Mâu thuẫn `bản lưu` vs `PID kernel` (mục 1, 3, 4 T):** mục 1 chụp `bản lưu` trước `viec`, mục 4 đòi so `kpid` với `sid` của **bản lưu** ⇒ tự đo trên `B1` cho `kpid == pids(ban_luu)` = **`True`** (`[82,84]==[82,84]`), nên `PID kernel` **không bác `B1`/`B3c`**, trái thẳng hàng `E3-8` và đột biến `t3`; còn khi so `kpid` với `ev` (`False`), `t3` vẫn bị mục 3 (`ban_luu_match=False`) che mất, tương tự **`t4`** bị chiều âm `D=39` che mất (`(0+2)>=1 and 39==0 → False`) nếu chỉ khẳng định *"T không bác"*; (2) **`c7` không bị `B9` kiểu `run1.py` giết và thiếu 6 nhóm đột biến:** tự đo `c7` (bỏ `len(cs)!=1`/`len(ce)!=1`/`len(con)!=1`) × `B9` chèn `child_id=1` ở chỉ mục 0 trả **`rc=12`** (chết vì `child_id` `1!=0`, không phải `len(cs)!=1`; chỉ chèn sau chỉ mục 0 hoặc `child_id=0` mới ra `rc=0`); chưa có đột biến cho R2, R3, R5 đếm `start`/`exit`, các vế `child_id`/`child_exit.code`/lồng trực tiếp/`PID con != gốc` của R9, và bỏ qua `canh.<i>` (tự đo `mut_skip_canh × ĐKC1(v)` cho **`rc=0 da_chung_nhan`**); (3) **Lỗ hạ tầng T (`AF_UNIX` & `inotify`) và câu `Tiêu chí 10`:** `socket.bind` đường dẫn 114 byte lỗi `OSError: AF_UNIX path too long`; `proto.py` bỏ qua payload `data` của `GIT_TRACE2_PERF` và spec dùng chung 1 socket cho cả lượt thay vì 1 socket/lệnh ở thư mục tạm ngắn; `proto.py::Ino` thiếu kiểm `<0`/`IN_Q_OVERFLOW`/`close`, `ref_tep` khớp giả `refs_evil`, và mù với thư mục con tạo mới (`events_on_Rp=0`); câu `Tiêu chí 10` [L132](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L132) `"bỏ cách ly local qua env của tiến trình test, bẻ discovery sang D"` trên L sạch trả **`rc=0 da_chung_nhan`** (phải chỉ rõ dùng đột biến `m1`/`n1a` hoặc bơm `env` trong `_fx1777_boc` để tạo ca `"dù L 12"`). *(Gợi ý vá — **Ở đâu:** [wp1777-r2.md L99–106, L131–156](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L99-L156); **Thế nào:** sửa mục 4 T so `kpid` với `sid` của cả `bản lưu` (lệnh thật khớp kernel) lẫn `ev` (L đọc đúng PID kernel), tách kết quả từng vị từ của T (`ban_luu_ok`, `kpid_ok`, `ino_pos_ok`, `ino_neg_ok`, `doc_rieng_ok`) để `t3` khẳng định `kpid_ok` chuyển `True` và `t4` khẳng định `ino_pos_ok` chuyển `True`; sửa `B9` chèn `child_start` thừa có `child_id=0` (hoặc sau `cs[0]`); bổ sung đột biến cho R2, R3, R5 đếm, R9 các vế con, `mut_skip_canh` và chốt `Z06`; đặt socket `AF_UNIX` trong thư mục tạm ngắn mỗi lệnh 1 socket kèm kiểm `sid` trong `data`; yêu cầu `Ino` kiểm `<0`/`IN_Q_OVERFLOW`/`close`, khớp `refs/` chuẩn và khởi tạo sau setup; chỉ rõ `m1`/`n1a` (hoặc bơm env trong bọc) cho ca `"dù L 12"`, và ghi rõ `hai lượt cùng tên` dùng cùng fixture `P`; **Ca khóa:** chạy đủ bộ đột biến T & L mới và ca đường dẫn dài; **Rủi ro:** dọn thư mục tạm socket ngắn trong `finally`.)*

![P1] **Z02** · `a3-1-migration-and-ast-gate-contract` — **Mục `## Di trú` ([wp1777-r2.md L164–174](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L164-L174)) làm gãy `mo` trên 3 kịch bản `S6` của `t291` và bỏ sót 3 đột biến gãy (`n2`, `U15`, `U16`) trong `t292`** (đã tự đo trên bản sao base `63fe7a2` với `proto_L.diff` + `proto_T_dicru.diff`): (1) điểm 4 (`_fx1800_mo` dùng `d.get("sid", "").rpartition("/")[0] in sids`) khiến `S6 sid con không lồng dưới gốc` trả `mo=[]` thay vì `('P',)` và hai ca `S6 sid gốc rỗng` trả `mo=['?', 'P']` (vì `"" in sids` khớp luôn cả bản ghi `start` gốc có `argv[1]="-C"`); (2) điểm 5 khai sai *"và T vẫn thấy P"* cho cả 7 kịch bản `S4`/`S5`/`S6` (thực tế `S4` là `()`, `S5` là `('P','P')`, hai ca `S6` không `/` là `()`); (3) điểm 6 chỉ nêu đổi neo `n1b`, nhưng quét đủ 37 đột biến của `t292` cho thấy `n2 × S4 bỏ start con`, `U15 × S6` (×2) và `U16 × S6` đều bị `_fx1777_rang_buoc` (R1/R2/R5) chặn `rc=12` trước khi tới `_fx1776_phuc_vu` ⇒ `ly_do_giet=False`, làm **`U15` và `U16` thành đột biến chết** và phá chốt tổng `37/37` của `t292` (cộng `n9` bị R8 chặn tại `N.bare2` do `"N.bare2".endswith(".bare")` là `False`). *(Gợi ý vá — **Ở đâu:** [wp1777-r2.md L168–174](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L168-L174); **Thế nào:** sửa `_fx1800_mo` đòi tiền tố cha khác rỗng (`p and p in sids`) hoặc đếm theo `sid.count("/") >= 2` nhất quán với `_fx1800_argv`/`con`, cập nhật kỳ vọng `mo` chính xác từng kịch bản `S4`/`S5`/`S6` trong điểm 5; bổ sung vào điểm 6 di trú `t292`: bỏ `S4` khỏi danh sách giết `n2` (thay bằng `S7`/`S9`, giữ `S1`/`S2`/`S10`), và chuyển `U15`/`U16` sang gọi trực tiếp `_fx1776_phuc_vu` trên bản sao đột biến (theo mẫu `t279` gọi thẳng `_fx1779_canh_dau`) để giữ đủ 37/37 đột biến sống; ghi rõ tương tác `n9` với R8; **Ca khóa:** áp đủ 7 điểm di trú lên bản sao base và chạy xanh 24/24 `t258, t270–t292` (37/37 đột biến `t292`) + `_kiem_a_wp1758()` `rc=0`; **Rủi ro:** không hạ chốt tổng `37` của `t292` hay bỏ đột biến `U15`/`U16`.)*

![P2] **Z03** · `windows-platform-skip-and-runtime-contract` — **Quy tắc `git --exec-path` sai trên Linux thực đo và thiếu hợp đồng `KHÔNG ĐO` / chốt tổng đột biến trên Windows** tại [wp1777-r2.md L63, L106, L123, L133, L153–154, L177](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L63): (1) [L63](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L63) ghi *"Đường của bản thật suy từ `git --exec-path` (`<tiền tố>/libexec/git-core` → `<tiền tố>/bin/git(.exe)`); trên Linux quy tắc ấy cho `/usr/bin/git`"* — tự đo ngay trên Linux Debian/Ubuntu (cùng họ `ubuntu-latest` CI): `git --exec-path` trả **`/usr/lib/git-core`**, `endswith('libexec/git-core') == False` và `/usr/libexec/git-core` không tồn tại; ngoài ra `W1` trên Windows viết cứng `Git\cmd\git.exe` thay vì lấy từ `_git_exe_toi_thieu()` kèm kiểm khác bản thật; (2) ca `Cửa sổ inotify` ([L133](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L133)) chưa ghi nhánh `KHÔNG ĐO` trên `sys.platform == "win32"` theo E3-5, và bảng đột biến ([L153–154](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L153-L154)) chỉ ghi `(chỉ Linux)` cho `t3`, `t4` mà thiếu chốt tổng `so_giet == so_khai - len(khong_do)` với tập tường minh `khong_do = {"t3", "t4"}` khi `sys.platform == "win32"` và `set()` trên Linux (cùng lớp lỗi `V01` của `wp1800`). *(Gợi ý vá — **Ở đâu:** [wp1777-r2.md L63, L104–106, L123, L133, L153–156, L177](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md#L63); **Thế nào:** sửa quy tắc suy `git` thật từ `[mod._git_exe_toi_thieu(), "--exec-path"]` chấp nhận cả `<tiền tố>/libexec/git-core` lẫn `<tiền tố>/lib/git-core` → `<tiền tố>/bin/git(.exe)` kèm kiểm `is_file()` (hoặc chỉ chạy quy tắc suy trên `win32` còn POSIX giữ `_git_exe_toi_thieu()` đã xác minh không phải wrapper); trên Windows `W1` dùng `_git_exe_toi_thieu()` với `bang(wrap != real)`; ghi rõ `Cửa sổ inotify` in `KHÔNG ĐO` theo E3-5 trên `win32` và chốt tổng trình đột biến `so_giet == so_khai - len(khong_do)` với `khong_do == ({"t3", "t4"} if sys.platform == "win32" else set())`; **Ca khóa:** kiểm quy tắc suy đường trên cả `/usr/lib/git-core` và `C:/Program Files/Git/ucrt64/libexec/git-core`, kiểm nhánh chốt tổng `win32`/`linux`; **Rủi ro:** không rơi vào `SO_BO_QUA`.)*

## 11. Sổ phép đo

- **Định danh đầu & cuối phiên:** `HEAD = 668c84776623331d8b518e4686fa80c8d5dc43a9`, `HEAD^ = 63fe7a2bf63d8a72d50b8cbea6b139f0598e1d17`, `tree = 122bc0e753b33efd71460cbe1227ba068d9d161a`, [wp1777-r2.md](file:///tmp/claude-0/s/032647733717/scratchpad/rvd1777b/ws/ops/specs/wp1777-r2.md) SHA-256 `b3ec78c356dcb381c0bc225865edeaaae4accd0cc960bf6a29b1f5e77dc0e767`. Lưu ý trung thực theo Protocol §8.2: lệnh `ruff check` ở phiên đo tạo thư mục ignored `.ruff_cache/` trong workspace và đã được xóa sạch ngay trước khi kết thúc; `git status --short --ignored = ""`, không còn thư mục `/tmp/rvd1777b_*` hay `/tmp/p1777*`, 0 byte thay đổi trên mọi tệp của kho.
- **Provider / execution_surface / transport / môi trường:** `google_antigravity` / `antigravity_cli` / `machine/local` (`Gemini 4 Neon`, `model_family: gemini`, sandbox chuẩn không mạng); Linux, `git 2.43.0`, `Python 3.13 -B`, `ruff 0.15.15`, `/bin/sh -> /usr/bin/dash`.
- **Tách bạch kết quả:**
  - `passed`: **11** nhóm phép đo hoàn tất `rc=0` (preflight Git/SHA/băm tệp; kiểm ADR-0053 3/3, ADR-0069, `ADR-0070`/`deda408`, `nang_tran` YAML SHA-256, `write_set_hash`, 6/6 `required_checks`, classifier `sensitive`, đối chiếu nguyên văn `wp1751-r3` & `wp1780-r2`/`wp1800-r2` & kế thừa `wp1773`; áp `proto_L.diff` + `_kiem_a_wp1758()` + `t258` + 27 ca trước di trú; chạy `run1.py` & `run2.py` với `GIT_CONFIG_GLOBAL=/dev/null`; chạy `ruff` delta + áp `proto_T_dicru.diff` + 24 ca + quét trọn `t291` & 37 đột biến `t292`; chạy 20 kịch bản `run1`+`B3c` trực tiếp trên `lp._fx1777_rang_buoc`; đọc trace2 thật Git 2.43.0 và `git --exec-path`; red-team 14 phản chứng `RT-L01..L05` + `W1` + `AF_UNIX` + `inotify` `R`-packed/`new-subdir`/`refs_evil`; kiểm `RT-L03b`, `T_kernel` vs `bản lưu`/`ev`, `c7 × B9`, `bash exec`, `c1`/`c2`/`c11`/`mut_skip_canh`, `n9`; quét 47 dòng regex di trú; kiểm `os.environ` trên L sạch, `t1`/`t2`, `t4` shadowing, `proto.pid_sid` newline; xác thực `verdict_lop.v1` qua `.claude/dev/packet_loop.py kiem-verdict --truoc …/wp1777-dac_ta-1.json` → `rc=0` và kiểm toàn vẹn cuối phiên).
  - `failed`: **0** trên đối tượng *(1 lần chạy đầu `run1.py` thoát `rc=1` vì `commit.gpgsign=true` trong cấu hình git của container — đã chạy lại sạch `rc=0` với `GIT_CONFIG_GLOBAL=/dev/null`; 1 lần thử đầu `RT-L03b` quên tách `GIT_TRACE_SETUP` — đã chạy lại sạch `rc=0` xác nhận `RT-L03b` lọt `rc=0 da_chung_nhan`)*.
  - `skipped`: **0**.
  - `not_run` (không đo được trong phiên này): chạy thực tế trên Windows / Git for Windows (`t270–t292` và `t293+` với `ucrt64\bin\git.exe`, phép phá trên trace Windows, `W1` trên Windows); truy cập các URL comment GitHub (`7880863075`, `7871729043`, `7864967611`, `7869754290`, `7880353773`, `7880353935`) do sandbox không mạng; chạy trọn bộ ~320+ ca `ops/lease_publish_test.py` (chỉ chạy tập đích `t258`, `t270–t292`, `_kiem_a_wp1758()`).

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1777",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "b3ec78c356dcb381c0bc225865edeaaae4accd0cc960bf6a29b1f5e77dc0e767",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "Z01",
      "class_slug": "snapshot-observation-domain",
      "muc": "P1"
    },
    {
      "id": "Z06",
      "class_slug": "snapshot-observation-domain",
      "muc": "P1"
    },
    {
      "id": "Z02",
      "class_slug": "a3-1-migration-and-ast-gate-contract",
      "muc": "P1"
    },
    {
      "id": "Z03",
      "class_slug": "windows-platform-skip-and-runtime-contract",
      "muc": "P2"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "snapshot-observation-domain",
      "finding_ids": [
        "Z01",
        "Z06"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "a3-1-migration-and-ast-gate-contract",
      "finding_ids": [
        "Z02"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "windows-platform-skip-and-runtime-contract",
      "finding_ids": [
        "Z03"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "spec-metadata-and-lineage-consistency",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "implementation-size-feasibility",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "Z01",
      "class_slug": "snapshot-observation-domain",
      "nhan": "VÁ HỜ",
      "bang_chung": "Proto L chặn ĐKC1(i)-(v), B2-B9, C5, C10, chấp nhận bash exec và run2/R-packed xác nhận inotify theo cửa sổ; nhưng tự đo trên bản sao base cho thấy: mục 4 T tự mâu thuẫn khi so kpid với bản lưu trước phép phá (B1 kpid==pids(ban_luu)=True), t3/t4 bị che bởi bản lưu và chiều âm D=39, c7 không bị B9 kiểu run1.py giết (rc=12 do child_id 1!=0), còn 6 vế R2/R3/R5/R9 và bỏ qua canh.<i> chưa có đột biến (mut_skip_canh x ĐKC1(v) cho rc=0 da_chung_nhan), AF_UNIX bind 114 byte lỗi path too long, Ino bỏ sót thư mục con mới và ref_tep khớp giả refs_evil, câu Tiêu chí 10 bỏ cách ly qua env trên L sạch cho rc=0, và 13 đường lách mới ngoài B1/B3c (Z06) lọt L rc=0 da_chung_nhan."
    },
    {
      "finding_id_truoc": "Z02",
      "class_slug": "a3-1-migration-and-ast-gate-contract",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "Áp proto_L.diff (+63/-3) và proto_T_dicru.diff (+24/-23) trên bản sao base 63fe7a2: _kiem_a_wp1758() ĐẠT, t258 1/1 (4 subprocess.*, 0 vi phạm), 16 ca đỏ trước di trú giảm xuống 22/24 (t270-t290 xanh, 4 điểm cfe4b8c3 đã đóng). Tuy nhiên điểm 4 (_fx1800_mo dùng rpartition('/')[0] in sids) gây sai mo trên 3 kịch bản S6 của t291 ([] và ['?', 'P']), điểm 5 ghi sai 'T vẫn thấy P' cho S4/S6 không có con, và quét trọn 37 đột biến t292 phát hiện thêm 3 đột biến gãy ngoài n1b (n2 x S4, U15 x S6 x2, U16 x S6 đều bị R1/R2/R5 chặn 12 trước _fx1776_phuc_vu) cộng n9 bị chặn ở N.bare2 do R8."
    },
    {
      "finding_id_truoc": "Z03",
      "class_slug": "windows-platform-skip-and-runtime-contract",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "r2 đã bỏ luật dash-only và luật cấm trùng PID tuần tự, đo trên Windows thật (DESKTOP-T9R33P2: cmd/bin 12/12 lệch, ucrt64 8/8 khớp), chuẩn hóa argv[0] và lọc sys.platform=='win32' cho E3-5 không SO_BO_QUA. Tuy nhiên quy tắc suy git thật từ git --exec-path (<tiền tố>/libexec/git-core) sai ngay trên Linux thực đo (git --exec-path trả '/usr/lib/git-core', /usr/libexec/git-core không tồn tại), và đặc tả thiếu hợp đồng KHÔNG ĐO / chốt tổng khong_do={'t3','t4'} trên win32 cho ca Cửa sổ inotify và trình đột biến 17 mục."
    },
    {
      "finding_id_truoc": "Z04",
      "class_slug": "spec-metadata-and-lineage-consistency",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "Đối chiếu byte-exact trên 668c8477: 5/5 đoạn nguyên văn chính (Tiêu chí 10, ĐKC1, ĐKC2, Gốc tin cậy, Ràng buộc chứng cứ), Tiêu chí 14 ở §3.2 và toàn bộ cụm chuyển đến E3-1/E3-3 khớp wp1751-r3.md và wp1780-r2/wp1800-r2; Phân giao và §3.2 đã đủ E3-1/E3-3/E3-5/E3-8, hai hàng nghiệm thu, depends_on wp1800 và base 63fe7a2/tree 86327f03; hinh_dang_ke_thua khớp Q3/Q5 từ wp1773 (2f6f97c, c801809) và wp1777/dac_ta/1; ADR-0070 ghi rõ ở origin/master (deda408), vắng ở base; write_set_hash, 6/6 required_checks và 3 SHA-256 prototype đều khớp."
    },
    {
      "finding_id_truoc": "Z05",
      "class_slug": "implementation-size-feasibility",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "Số học khớp (L 63+32=95, T 55+45+45+30+60+70+55+65+40=465, tổng 560, x1,25=700 <= trần 700 đã được chủ kho duyệt 7880863075); SHA-256 khối YAML nang_tran kể cả '\\n' cuối là e1a5f8dbc350f03a269485538b61f89f91f9ee8a21531b9cb3e5eb4567f55c09 khớp §3.2 size_exception_sha256; đối chiếu proto_L (+63), proto_T_dicru (+24) và proto.py+run1+run2 (415 dòng gồm fixture trùng), ngay cả khi cộng phần vá Z01/Z06/Z02/Z03 (~30-60 dòng) vẫn khả thi dưới trần 700."
    }
  ]
}
```

KET_LUAN: changes_requested

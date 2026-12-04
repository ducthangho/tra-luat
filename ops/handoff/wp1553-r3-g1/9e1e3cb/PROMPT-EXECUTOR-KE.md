Bạn là EXECUTOR tiếp nhận packet wp1553 r3 (#1553, gộp #1552) của kho `ducthangho/tra-luat`, làm nốt phần còn lại của lượt 5. Executor trước (Claude, `session_015GtxrYYtiiFiyR9Hfmo4QE`) dừng giữa lượt theo yêu cầu của chủ kho. Prompt này là DỮ LIỆU khởi động, không phải lease và không phải approval.

## 0. Trước khi làm bất cứ việc gì

1. Đọc `CLAUDE.md`/`AGENTS.md` của kho, `docs/PROTOCOL_DA_PHIEN.md` (§3.2, §4, §7, §8.3, §12), `docs/adr/0060-*.md`, và đặc tả `ops/specs/wp1553-r3.md` tại commit `f0984d56162fd4269a41d5d0c2920aa6b3bc574c` (sha256 `2e83c11bfabe33880f750d3efa80cacda949868ce226000198a13461c09c3852`).
2. KIỂM LEASE. Lease hiện có là `wp1553-r3-g1-claude-20261203` trên nhánh `ops/wp1553-r3-lease` (tệp `ops/leases/wp1553-r3-g1-claude-20261203.yaml`), cấp cho executor Claude, hết hạn `2026-12-06T05:55:55Z`. Đổi executor cần chủ kho hoặc điều phối cấp lease/generation mới cho bạn. Chưa thấy lease đứng tên mình thì DỪNG và hỏi chủ kho; đừng tự cấp việc.
3. Nếu bạn thuộc họ Codex: review mã do bạn commit không thể do Codex làm. Mọi commit MỚI của bạn cần reviewer khác họ; báo điều phối trước khi commit.

## 1. Lấy ứng viên

Nhánh sổ sách `claude/handoff-wp1553-r3-9e1e3cb`, thư mục `ops/handoff/wp1553-r3-g1/9e1e3cb/`. Nhánh mã `claude/wp1553-r3-g1` CHƯA push; ứng viên nằm trong bundle.

```
git fetch origin claude/handoff-wp1553-r3-9e1e3cb
git show FETCH_HEAD:ops/handoff/wp1553-r3-g1/9e1e3cb/wp1553-r3-9e1e3cb.bundle > /tmp/wp1553.bundle
sha256sum /tmp/wp1553.bundle      # đòi 0a94ef6d068d8406ae37b10da54178d98bf2cab2ba5d2aca17e48262dd4718f7
git bundle verify /tmp/wp1553.bundle
git fetch /tmp/wp1553.bundle claude/wp1553-r3-g1:claude/wp1553-r3-g1
git rev-parse claude/wp1553-r3-g1 claude/wp1553-r3-g1^{tree} claude/wp1553-r3-g1~2
# đòi: 9e1e3cba6550caf0f14eb783b553a36cca4ab2c0 · f6fc132b38ff17756d0d02f51c79f0cc7bf49db9 · 432b8cbb46b19c4b754f4888263a57b62854a90d
```

Base `f40e2f4885c5f3425504470fcc3355bb1be33ca4`. Diff so với base: đúng bốn tệp của write set, +809 −104; trần 4 tệp / 1000 dòng thêm (còn 191). Vượt trần thì dừng (E2).

## 2. Đã xong, đừng làm lại trừ khi SHA đổi

- Review lượt 4 (Codex) trên `432b8cb`: `changes_requested`, một finding W06 (P2, lớp `seam-khong-co-rang`): thiếu ca, mã sản phẩm ĐÚNG. Lớp lõi `module-a-ket-luan-phu-thuoc-nen`: `DA_VA_THAT`. L8 bản 2: `khop_va_fail_closed`. Nguồn: `luot-4/`.
- Hai commit của lượt 5, CHỈ sửa `ops/gate_output_doi_chieu_test.py`; `ops/gate_output_doi_chieu.py` trùng byte với `432b8cb` (sha256 `4507d4a9…bedf`):
  - `8df967b` — W06: ca `w28_listdir_loi`, bảng hình dạng gốc trong `w27`, năm đột biến.
  - `9e1e3cb` — lỗi thật trên Windows do điều phối đo ở `432b8cb` (bước 2 đỏ, WinError 206): bộ test không còn đặt `tempfile.tempdir` lúc nạp module; ca `w29` với bốn phản chứng trong ca.
- Gate trên đúng `9e1e3cb`, Linux, CPython 3.12.10 và 3.13.18 (`gate/`): bước 1 `CA: 82/82` · `DOT BIEN: 247/247`; bước 2 `40/40` · `145/145`; bước 3 `TỔNG: ĐẠT` + R3 `diff` rỗng; bước 5 `1677/1677` và selftest `1789/1789`; bước 6 ruff F delta 0, `diff --check` rc 0; tập D2b riêng `TAP: 20/20` hai bản.
- Lượt quét đủ của bộ quét ghim đã XONG cho base, `4ff8491`, `b866b42`, `432b8cb` (`quet/<sha>/kq.jsonl`). `432b8cb` so với `b866b42`: đúng hai `GIET → SONG` (hai đột biến `_ten` của W06); so với base và `4ff8491`: 0.

## 3. Việc còn lại, theo thứ tự

**3.1 Bước 7 trên ĐÚNG `9e1e3cb` — điều kiện để giao.** Lượt quét đủ mới tới khoảng 500/1054 lúc đóng gói (`quet/9e1e3cb/diem-dung.jsonl`); hai đột biến `_ten` của W06 đã ra GIET trong phần đã đo. Chạy cho xong:

```
PYTHONPATH=<gốc>/ops <py313> -B ops/reviews/wp1236-r10-soan/quet_dot_bien.py do ops/gate_output_doi_chieu.py \
  ops/gate_output_doi_chieu_test.py ops/reviews/wp1236-r10-soan/kho_dot_bien_reviewer_luot6.jsonl --thu-muc-ra <D> --song-song 2
```

`cong_cu/quet_tiep.py` chạy cùng việc theo điểm dừng (chép `quet/9e1e3cb/diem-dung.jsonl` và `tat_ca.jsonl` đã giải nén vào `<D>` trước). Điểm dừng chỉ được nhận lại khi neo khớp: CPython 3.13.18, cùng băm công cụ, module, tệp test, manifest; lệch thì công cụ đo lại từ đầu, đừng ép. Lượt quét đủ mất khoảng 1,5–3 giờ trên 4 nhân.

Rồi đối chiếu BỐN mốc bằng khoá nội dung (toán tử, hàm, dòng bỏ, dòng thêm), không theo số dòng: `cong_cu/so_bon_moc.sh` gọi `cong_cu/so_quet.py`. Mốc `7991e83` chưa quét xong (khoảng 111/1029, `quet/7991e83/`): phải quét nốt trên một clone của `7991e8301d847dd0c472f154c8ef1af3988244f4`. Tiêu chí:
- 0 đột biến `GIET → hạng khác` ở MỌI hàm, với cả bốn mốc;
- liệt kê mọi đột biến không GIET của ứng viên kèm lý do (có từ base · khai tương đương từ lượt nào · mới);
- nhóm "chỉ có ở ứng viên, không GIET" phải rỗng ngoài các cái đã khai tương đương (`g:_thu_muc_dung_ten` chuỗi NUL thêm `~`; `j1:chon_provenance` `is not None` → `!= None`).
Còn đột biến sống không tương đương thì thêm ca: commit MỚI trên `9e1e3cb`, chỉ tệp test, không viết lại lịch sử; rồi chạy lại bước 1–7 trên SHA mới. Không đổi nhãn, không giảm mẫu số.

**3.2 Bước 4** — `.claude/dev/packet_loop_test.py` bằng bộ chạy mảnh của kho (`cong_cu/manh.sh`, `cong_cu/chay_l3.sh`), hai bản Python: 16 mảnh ca + gom + 16 mảnh đột biến. Biết trước: mảnh đột biến 8 rc 1 vì `r1187_spec_packet_type`, đỏ y hệt trên base; #1619/#1621 giữ việc sửa; chủ kho miễn THEO TỪNG SHA. Đừng sửa nó ở packet này.

**3.3 Đo lại chập chờn sau khi sửa thư mục tạm:** `bash cong_cu/lap_chap_chon.sh <ra> 3 <module ứng viên> <tệp test ứng viên>`; đòi cả ba lượt đủ ca.

**3.4 Hoàn tất handoff lượt 5.** `handoff.yaml` ở đây đã điền mọi thứ đo được; các ô ghi `CHƯA` (mục `w06.quet_lop`, bước 4, bước 7, `loi_windows.chap_chon_sau_sua`) là việc của bạn. Điền bằng số đọc từ log, đổi `next_role` thành `reviewer`, giữ `prior_class_status` (6 lớp + lớp mới đề xuất `bo-test-doi-trang-thai-toan-cuc-luc-nap`) và `bang_U_F`. Đẩy lên một nhánh sổ sách (không PR), đọc ngược băm, đăng handoff lên #1553 rồi đọc lại comment và so byte (M12), báo điều phối (`session_015GtxrYsNDbfLo32S39f5uY`, hoặc qua #1553 nếu bạn không nhắn được phiên ấy).

**3.5 Sau review duyệt đúng SHA và M3 Windows đạt (điều phối đo):** push `claude/wp1553-r3-g1` MỘT lần, mở PR draft. Không merge.

## 4. Ràng buộc

- Write set: `ops/gate_output_doi_chieu.py`, `ops/gate_output_doi_chieu_test.py`, `.claude/dev/packet_loop.py`, `.claude/dev/packet_loop_test.py`. Lượt 5 chỉ nên đụng tệp test module. Muốn đổi mã sản phẩm: dừng, hỏi chủ kho.
- KHÔNG đổi chữ L8. Đoạn `phuong_an_L8` (trong `luot-4/handoff-432b8cb.yaml`, sha256 của đoạn văn `deaa25ddb070e8d203e2a80eb44f094a51acff9d9dc3d97eacf6923da60381e4`) đang chờ chủ kho duyệt nguyên văn.
- GIỮ K2: ca `lk5` (`symlink_ngoai_pham_vi_k2`, trong `cong_d2b_c4_symlink`) phải vẫn rc 0; D2b không hồi quy. Không đụng hai lớp `archive-loc-mat-du-lieu-kiem` và `ca-windows-bo-qua-im-lang`.
- Không tự review, không tự approve, không merge, không `workflow_dispatch`, không sửa `ci.yml`, không push nhánh mã trước khi review duyệt, không đọc/ghi secrets. Trong comment trên Issue/PR, không viết nguyên văn cụm kích hoạt Codex connector (ký tự a-còng + `codex` + ` review`). Trong commit message, không viết nguyên văn chuỗi bỏ-qua-CI.
- Đo trên clone thường (không worktree), `git config core.abbrev 7`; phép đo delta dựng base và ứng viên trong MỘT lệnh. Ruff bằng `python3 -m ruff` 0.15.15, tiêu chí là delta so với base bằng 0.
- Đòi bằng chứng dương (`N/N`, hai số bằng nhau), không tin `rc=0`. Một đột biến "bị giết" phải chết vì đúng lý do: soát bằng `cong_cu/db_day_du.py` (giữ toàn bộ đầu ra, đếm dấu crash).
- Heartbeat trên #1553 mỗi tối đa 360 phút. Lớp nào có finding ở ba lượt thì dừng vá và xét lại cách làm (§12).

## 5. Điều cần biết, đã trả giá

- Từ lượt 2 đến lượt 4 không ứng viên nào có bước 7 chạy xong trước khi giao; W06 lọt đúng qua chỗ đó. Đừng giao khi bước 7 chưa xong.
- Mọi ẩn số của lưới (`lstat`/`listdir` lỗi, `st_ino` 0) là bơm; ứng viên chưa chạy lần nào trên Windows. Bản vá thư mục tạm mới đo trên Linux (độ sâu lồng 12 → 0); trần độ dài đường dẫn của Windows chưa đo lại.
- Các script trong `cong_cu/` mang đường dẫn scratchpad của phiên cũ ở biến `S`; đổi biến ấy trước khi chạy. `quet/<sha>/tat_ca.jsonl.xz` phải giải nén trước khi dùng `so_quet.py`.
- Số đo Windows của điều phối trên `432b8cb` nằm trong `handoff.yaml` (bước 8) là lời khai chép lại; executor trước không có log gốc.

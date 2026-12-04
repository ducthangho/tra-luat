# wp1553 r3 g1 — handoff LƯỢT 4, ứng viên `432b8cb` (SYMLINK-VA-TEN-THEO-NEN, gộp #1552) — BẢN GIAO SỚM

Nhánh này là SỔ SÁCH: chỉ có thư mục `ops/handoff/wp1553-r3-g1/432b8cb/`. Không chứa tệp nào của write set. Nhánh mã
`claude/wp1553-r3-g1` CHƯA push, CHƯA có PR (ADR-0060 M5/M12); ứng viên giao bằng bundle.

| | |
|---|---|
| Packet | #1553 (`wp1553`), revision 3, generation 1; gộp #1552 |
| Đặc tả | `ops/specs/wp1553-r3.md` @ `f0984d56162fd4269a41d5d0c2920aa6b3bc574c`, sha256 `2e83c11bfabe33880f750d3efa80cacda949868ce226000198a13461c09c3852` |
| Lease | `wp1553-r3-g1-claude-20261203` (`ops/wp1553-r3-lease` @ `5d91793`), hết hạn `2026-12-06T05:55:55Z`; trần 4 tệp / 1000 dòng thêm (`nang_tran_lan_3`) |
| Base | `f40e2f4885c5f3425504470fcc3355bb1be33ca4` |
| Lượt 3 (đã review) | `b866b426e8b8ac4b5c2c6bbe13460263377e29ea`: verdict `changes_requested`, một finding P2 (W05); L8 `fail_closed_bac` (#1553 issuecomment-7398432689, VERDICT.json sha256 `bd174073…61ac1`) |
| Ứng viên lượt 4 | `432b8cbb46b19c4b754f4888263a57b62854a90d`, tree `b364e9b7c76ce775dc497272b9e20cbe374c94ab`; bốn commit NẰM TRÊN `b866b42`, không viết lại lịch sử đã review |
| Diff | so với base: 4 tệp, +689 −102 (trần 1000); so với lượt 3: 2 tệp (`ops/gate_output_doi_chieu.py` +15 −14, `ops/gate_output_doi_chieu_test.py` +100 −17) |
| Bundle | `wp1553-r3-432b8cb.bundle`, 40839 byte, sha256 `c778340b977483b453b67568940c51cffb1105dae19367a744fe77e8c3b9048f` |
| Executor | `session_015GtxrYYtiiFiyR9Hfmo4QE` (Claude Code, container cloud Linux) |

## Bốn commit của lượt này

| Commit | Nội dung | Mã sản phẩm |
|---|---|---|
| `160a604` | PHƯƠNG ÁN B (chủ kho chọn, #1553 issuecomment-7399301159): tên chỉ gắn được khi MỌI mục của thư mục đã biết định danh và không mục nào khác trùng định danh; lưới ca (ẩn số × vai × đường vào), ba đột biến đăng ký riêng từng đường; bộ test chạy trong thư mục tạm riêng | chỉ hàm `_ten` |
| `d3f6c85` | VAI GỐC, commit riêng (chủ kho quyết, #1553 issuecomment-7399570316): ba guard thư mục gốc hỏi bằng `_lstat` của module thay cho `pathlib`; ca w27, ba đột biến "quay về pathlib" | ba guard |
| `a097d5a` | vá một ô mà `d3f6c85` làm đổi theo chiều NHẬN: `_tep_trong(<tệp thường>, "")` trả chính gốc; executor tự đo ra bằng phép so vi sai 385 ô | `_tep_trong`, 3 dòng |
| `432b8cb` | chín đăng ký đột biến `w_an_so_dung_thu_mot_<ca>` chết vì crash của chính mã đột biến; sửa chuỗi thay | không (chỉ tệp test, +1 −1) |

Hai commit sau là lỗi executor tự đưa vào rồi tự đo ra trong lượt này. SHA báo cho điều phối vì vậy đổi hai lần (`handoff.yaml`, mục `dinh_chinh`).

## Trạng thái bản giao này

Giao SỚM theo yêu cầu điều phối, trên đúng `432b8cb`: bước 1, 2, 3 (+R3), 5, 6 đã xong và ĐẠT; tập D2b riêng (20 ca hai bản Python, mọi đột biến `d2b_*`) ĐẠT.
**Bước 4 (64 mảnh + gom) và bước 7 (bộ quét ghim) chưa xong**, ghi `not_run`; kết quả sẽ thêm bằng `handoff-bo-sung.yaml` ở một commit mới của
nhánh này, không đổi SHA ứng viên. Ứng viên CHƯA chạy trên Windows: điều phối đo M3 lượt này.

## Đọc gì trước

1. `handoff.yaml`:
   - `luoi_an_so` — lưới (loại ẩn số) × (vai của tên: hỏi / đối ứng / ngoài cuộc / gốc) × (đường vào), mỗi hàng một ca và các đột biến đăng ký riêng;
     có ghi chỗ hai trong ba đột biến cho CÙNG kết quả trên lưới, và đường w13 đỏ vì lý do đổi chứ không vì `[]`.
   - `vai_goc` và `vai_goc.o_goc_tep_thuong` — vai gốc, và ô executor làm hỏng rồi vá.
   - `ra_vai_khac` — kết quả rà các vai khác ngoài `_ten` và ngoài guard gốc (cha, tuyệt đối, ổ đĩa Windows…), kể cả chỗ không thấy gì.
   - `diem_lech_chu_dac_ta` → `phuong_an_L8` (bản 2 đã chỉnh chữ cho khớp mã, viết để chủ kho duyệt nguyên văn) và `chu_doi_so_voi_ban_2` (từng chỗ đổi).
   - `prior_class_status` (6 lớp), `bang_U_F`, `dinh_chinh`, `chua_do_duoc` (có TOCTOU).
2. `gate/probe-w05.log` — probe W05: `MO 0 / 21` trên ứng viên, `MO 18 / 21` trên `b866b42`.
3. `gate/ca-moi-tren-ma-cu.log` — tệp test của ứng viên đặt lên mã `b866b42` (10/13 ca của lưới đỏ), `160a604` và `d3f6c85` (w27 đỏ).
4. `gate/probe-goc-vi-sai.log` — 385 ô vai gốc: `b866b42` → ứng viên 79 ô khác, 0 ô mới nhận; `b866b42` → `d3f6c85` 6 ô mới nhận.
5. `gate/vi-sai-ten.log` — `_ten` của `b866b42` và của ứng viên trên 400 thư mục ngẫu nhiên không ẩn số: 0 khác nhau.
6. `gate/db-day-du-p313.tsv` — mọi đột biến `w_`/`m`: ca đích, hạng, số dấu crash trong bằng chứng giết; `gate/db-day-du/<tên>.txt` giữ toàn bộ đầu ra.

## Bản vá, một đoạn

`_ten(thu_muc)` liệt kê một lần, `lstat` từng tên một lần. Định danh ĐÃ BIẾT = `lstat` được và `st_ino` khác 0. Tên N gắn được khi và chỉ khi
MỌI mục đã biết định danh VÀ không mục nào khác trùng (`st_dev`, `st_ino`) với N; còn một mục chưa biết thì không tên nào của thư mục gắn được.
Lượt 3 (W05) chỉ đếm trên các `lstat` đọc được, nên tên đối ứng chưa biết định danh làm bí danh còn lại "duy nhất". Ba guard thư mục gốc
(`chon_provenance`, `_tep_trong`, `kiem_mien`) hỏi bằng `_lstat` của module: không trả lời được thì từ chối như vắng (trước đó `pathlib` nuốt
FileNotFoundError/ValueError và trả "không phải symlink").

## Nhập ứng viên (M4)

Cần base `f40e2f4` trong kho nhận. Bundle mang cả mười một commit, không cần bundle lượt trước.

```
git bundle verify wp1553-r3-432b8cb.bundle
git fetch wp1553-r3-432b8cb.bundle claude/wp1553-r3-g1:claude/wp1553-r3-g1
git rev-parse claude/wp1553-r3-g1 claude/wp1553-r3-g1^{tree} claude/wp1553-r3-g1~4 claude/wp1553-r3-g1~11
# đòi: 432b8cbb46b19c4b754f4888263a57b62854a90d · b364e9b7c76ce775dc497272b9e20cbe374c94ab · b866b426e8b8ac4b5c2c6bbe13460263377e29ea · f40e2f4885c5f3425504470fcc3355bb1be33ca4
```

Phép kiểm ở đây: `gate/bundle_verify.log` (nhập vào một kho bare mới chỉ có `master`, không có ứng viên).

## M3 Windows (đặc tả mục 6 bước 8) — điều phối chạy

Chạy riêng cho CPython 3.12.10 và 3.13.17, mỗi bản một venv có PyYAML 6.0.3. `<py>` là interpreter của venv; chạy từ gốc clone ứng viên.

```
<py> -B ops/gate_output_doi_chieu_test.py            # bước 1; trên Linux: CA 80/80 · DOT BIEN 242/242 · TU KIEM PHAN HANG: DAT · TONG: DAT
<py> -B ops/land_evidence_nguon_test.py              # bước 2; trên Linux: CA 40/40 · DOT BIEN 145/145
<py> -B <thư mục này>/cong_cu/chay_tap.py . ca cong_d2b_                                  # 20 ca, dòng `TAP: 20/20 dat`
<py> -B <thư mục này>/cong_cu/probe_bi_danh_ntfs.py <gốc ứng viên> <gốc clone b866b42>    # exit 0 = ứng viên fail-closed ở mọi khoá
<py> -B <thư mục này>/cong_cu/probe_w05.py <gốc ứng viên> <gốc clone b866b42>             # dòng `MO n / 21`; Linux: 0 và 18
<py> -B <thư mục này>/cong_cu/probe_goc_vi_sai.py <gốc clone b866b42> <gốc ứng viên>      # dòng `KHAC … | MOI NHAN 0 | …`; Linux: 79 / 385
```

Điều cần biết khi đọc kết quả Windows:

- **Probe NTFS** có thêm các khoá `W05:` (ẩn số bơm vào tên đối ứng của cặp bí danh THẬT tạo bằng `\\?\`, và vào hardlink thật) và `HQ4:`
  (tên đuôi chấm đơn độc, không đối ứng: dạng ẩn số tự nhiên đã đo ở lượt 3). Trên Linux dưới `--mo-hinh`, gốc `b866b42` in 15 dòng `FAIL_OPEN`
  cho các khoá `W05:`; con số trên Windows thật chưa ai đo.
- **Thư mục tạm riêng**: bộ test đặt `tempfile.tempdir` về một thư mục `godc_tam_*` lúc nạp. Hệ quả (4) của L8: một mục không đọc được định
  danh trong thư mục CHA của thư mục provenance làm cả lần tra bị từ chối; `%TEMP%` dùng chung có thể có mục như vậy.
- **w27** tạo symlink THƯ MỤC bằng `os.symlink(..., target_is_directory=True)` và bơm ở cả `os.lstat` lẫn `os.stat(follow_symlinks=False)`.
  CPython trên Windows có thể hỏi `is_symlink`/`is_dir` bằng đường khác Linux; nếu ba đột biến `w_goc_ve_pathlib_*` SỐNG trên Windows thì đó là
  thông tin về bộ bơm, không phải về mã sản phẩm (mã không còn gọi `pathlib` ở ba chỗ ấy). Chưa đo.
- **w23–w26** dùng `os.link` (hardlink thật); các cặp bí danh tên thật có dấu chấm/khoảng trắng cuối bị chốt `os.sep == "/"` của `_bi_danh` loại
  trên Windows (Win32 không tạo được chúng) — probe NTFS đo đúng các cặp ấy bằng `\\?\`.

## Công cụ đo (`cong_cu/`, driver ngoài kho, không thuộc write set)

Mới ở lượt 4: `probe_w05.py` · `probe_goc.py` · `probe_goc_vi_sai.py` · `probe_goc_tep.py` · `probe_vai_khac.py` · `probe_ngoai_le_khac.py` ·
`vi_sai_ten.py` · `db_day_du.py` · `khuay_tmp.py` + `lap_chap_chon.sh` · `bang_chung_phu.sh`. Cập nhật: `probe_bi_danh_ntfs.py`.
Từ các lượt trước: `dung_rig.sh` (ba clone một lệnh) · `chay_l3.sh` · `gate.sh` · `manh.sh` · `quet_tiep.py` · `ca_module.py` · `db_chi_tiet.py` ·
`chay_tap.py` · `he_qua_hardlink.py` · `so_quet.py` · `bang_noi_dot_bien.py` · `ma_tran_d2b.py` · `bien_the_d2b.py`.
Các script shell mang đường dẫn scratchpad của phiên executor ở biến `S`; đổi biến ấy khi chạy nơi khác.

## Thư mục `luot-3/`

`VERDICT-luot3.json` (sha256 `bd174073…61ac1`) · `handoff-b866b42.yaml` · `xet-lai-cach-lam.yaml` (sha256 `dac1ba56…d97b`; có bản 2 gốc của L8 mà
chủ kho duyệt nguyên tắc).

## ĐỐI CHIẾU LƯỢT TRƯỚC

lượt đầu, không có

## Kết quả review đặc tả

**Yêu cầu sửa revision 1. Có 3 P1 và 5 P2 đang mở.** Ba vấn đề chính là xung đột với bản thử wp1967-nen, khả năng che lỗi EIO thật và khả năng bỏ qua kết quả TREO sai.

| Thuộc tính | Giá trị |
|---|---|
| Packet | `wp2030-do-lai`, Issue #2030 |
| Revision / generation | 1 / 1 |
| Reviewed SHA | `07e721ab1995944f9b9bacca87d110058609784f` |
| Tree | `5ab4d4946d086567a25993246e582eb7622b7486` |
| Base | `2856e874792548aa388e255fc1ac7dc3dfac2d86` |
| Spec SHA-256 | `f1a440115f48c605f8febd82548f471a4b20589405870d79389891a91ca3f39f` |
| Reviewer | `openai_codex` / `GPT-6` / `codex_cli` / `machine` |
| Môi trường | Linux `6.18.44-fc-v5796`, Python 3.13.18, Git 2.43.0 |
| Review class | `sensitive`, khớp classifier |
| Write set | `ops/ci_duong_nhanh_test.py` |

Checkout được giao sạch trước và sau review. Mọi phản chứng đều thực hiện ngoài checkout.

## 1. Kiểm chứng nguyên nhân

### Mã nhân Linux

Đã đối chiếu `filename_lookup`, `path_init`, `pick_link` và `reserve_stack` trong cả bảy tệp mã nhân được cấp.

| Bản nhân | Đặt lại bộ đếm trong `path_init` |
|---|---|
| v6.18 | Không |
| v7.0 | Không |
| v7.1 | Không |
| v7.2 | Không |
| v7.3 | Không |
| v7.4 | Có |
| master | Có |

Bằng chứng từ `grep -nE 'total_link_count|MAXSYMLINKS|path_lookupat|mount_lock'` và đọc thân các hàm:

- `namei-v6.18.c:1878–1879` kiểm bộ đếm trước khi tăng, trả `-ELOOP` khi đã đạt giới hạn.
- `filename_lookup` gọi lại `path_lookupat` trên cùng `nd` khi lượt `LOOKUP_RCU` trả `-ECHILD`.
- `n-v7.4.c:2708–2711` đặt lại bộ đếm cho mỗi lần thử.

Lập luận 20/21 đúng với mô hình hai lượt phân giải được mô tả. Hai lượt qua 20 mắt tiêu thụ tối đa 40, còn hai lượt qua 21 mắt có thể vượt 40. Mốc 7.4 đúng trong tập mã nguồn đã cấp.

Log `job1.log:2011` xác nhận lần đỏ gốc có đường 32 mắt và thiếu errno. Chưa đủ bằng chứng để khẳng định errno của chính lần ấy.

### Đếm lại 104 tệp

Đã dùng `ast.literal_eval` đọc từng danh sách trong `o.mnt*`, rồi gọi trực tiếp `DONG_ELOOP_OAN.fullmatch` của bản thử.

| Kết quả | Tự đo | Đặc tả |
|---|---:|---:|
| Số tệp | 104 | 104 |
| `ELOOP/40` tại `os.walk` | 69 | 69 |
| `ELOOP/40` tại `os.stat` | 60 | 60 |
| `khong_ro/None` tại `DirEntry.is_dir (la)` | 69 | 69 |
| Tổng dòng thừa | 198 | 198 |
| Dòng thừa khớp mẫu | 198 | 198 |
| Lần có đúng một TREO | 82 | — |
| Lần không có TREO | 22 | — |
| Lần có nhiều hơn một TREO | 0 | 0 |

Các dòng thừa có từ 21 đến 40 mắt.

**Một điểm cần sửa ở dòng 45:** 69/198 ≈ 34,85% là tỷ lệ **dòng**, còn 54/104 ≈ 51,92% là tỷ lệ **lần chạy** có dạng `DirEntry.is_dir`. Có 26/104 lần chỉ xuất hiện dạng này. Theo thuật toán hiện tại, nếu loại dạng thứ ba khỏi mẫu thì cả 54 lần chứa nó đều không được đo lại.

## 2. Findings

Trong phần dưới, `spec` là `ops/specs/wp2030-do-lai-r1.md`, `patch` là `ops/specs/wp2030-do-lai/ban-va.patch`. Thư mục phản chứng là `/tmp/tmp.RSjko5dCL3`.

### f01 — P1 — `ghep-ban-va`

**Vị trí:** `spec:35–36,61–69,130`, `patch:109`, `bt67.patch:178`.

Bản vá ghim xung đột trực tiếp với bản thử wp1967-nen được cấp.

**Bằng chứng tự đo**

Trên bản sao sạch của base, chạy tuần tự:

```bash
git apply --3way /tmp/claude-0/s/152083527211/scratchpad/bt67.patch
git apply --3way <ban-va.patch>
git diff --cc
git ls-files -u
```

Lệnh đầu rc 0, lệnh thứ hai rc 1. Xung đột tại dòng 5644 của bản ghép:

```text
  <<<<<<< ours
_T1967 = ("t1967_nen_chay_mot_lan_va_van_chan_giet",)
  =======
_T2030 = ("t2030_eloop_oan_do_lai_co_gioi_han",)
  >>>>>>> theirs
DOT_BIEN = [
```

Ba blob trong index xung đột:

| Stage | Blob |
|---|---|
| 1 | `d751f36c61216426ba343baaf21da5db761273a4` |
| 2 | `542d618e5daf54f05f68e0203d8c2d9d0f4c0153` |
| 3 | `8fbfcf6d9e9b5a71fd27008e562a1dc4e35c939b` |

`git cat-file -e effaa1a5977b129f1f0cbee458026e3a634e77f3` rc 1. Không có object này trong kho cục bộ nên chưa xác minh được bản chép `bt67.patch` có đồng nhất với đường dẫn ở dòng 69 hay không. SHA-256 của bản chép là `69fa980011a7ce33244f97a8e5527632ce9170e3c91f56c962e83e51cbf0a9e6`.

Theo chính dòng 36, executor phải dừng và phát hành revision mới nếu gặp tình trạng này.

**Đề nghị sửa:** chuyển `_T2030` sang vị trí không trùng điểm chèn `_T1967`, tạo lại patch và hai băm. Đo lại cả hai nền bằng đúng `git apply --3way`, ghi blob đầu vào và đầu ra. Không giữ lời khai ghép thành công khi chưa tái lập được.

### f02 — P1 — `mat-errno`

**Vị trí:** `spec:15,44–45,52–53,85`, `patch:18–27`, `ops/ci_duong_nhanh.py:866–880`.

Dạng `DirEntry.is_dir (la)` đã mất errno. Nhận dạng này có thể che lỗi I/O thật, kể cả khi không có ELOOP nào.

**Bằng chứng tự đo**

```bash
cd /tmp/tmp.RSjko5dCL3/trial
PYTHONPATH=. python3 -BWignore ../oldprobe.py
PYTHONPATH=. python3 -BWignore ../probe.py
```

Hai chương trình rc 0. Tôi bọc `os.scandir`, cho `DirEntry.is_dir` ném `OSError(errno.EIO, ...)` đúng một lần tại `d02` với 21 mắt. Các lần tiếp theo dùng hành vi thật.

| Bản | Kết quả |
|---|---|
| B | `DO xuoi` |
| Bản thử | `DAT 1 [2, 1, 1]` |

Chốt thật đã sinh `OSError[khong_ro/None] tai DirEntry.is_dir (la)`. Bản thử đo lại và đạt.

Dòng 27 của patch giả định lỗi thật luôn tái xuất hiện trong mọi lần đo. Phản chứng bác bỏ giả định đó. Dòng 45 còn nhầm tỷ lệ dòng với tỷ lệ lần chạy như đã đếm ở trên.

**Đề nghị sửa:** chỉ đo lại khi xác định được ELOOP. Nếu vẫn cần xử lý dạng mất errno trong phạm vi một tệp test, thu errno tại điểm phát sinh bằng thiết bị đo trong fixture và kiểm chứng tương ứng với đường dẫn. Bổ sung ca EIO chập chờn ở `is_dir`. Nếu chủ kho quyết định chấp nhận mất khả năng phát hiện lỗi này, phải ghi rõ giới hạn và sửa objective trước khi duyệt băm.

### f03 — P1 — `bat-bien-treo`

**Vị trí:** `spec:52–54,75,87–88`, `patch:28–33,42–45`.

Điều kiện đo lại chỉ kiểm tiền tố TREO. Nó bỏ qua số lượng và đường dẫn TREO của lần đo trước, kể cả kết quả chứng minh chốt sai.

**Bằng chứng tự đo**

Cùng hai lệnh phản chứng ở f02, lần đầu trả kết quả bất thường rồi các lần tiếp theo gọi chốt thật.

| Kịch bản lần đầu | B | Bản thử |
|---|---|---|
| Hai TREO và một ELOOP | Đỏ | Đạt |
| TREO từ `d01` thay vì `d00` và ELOOP | Đỏ | Đạt |
| Thiếu TREO và ELOOP ở nhánh không giải thích việc thiếu | Đỏ | Đạt |
| ELOOP tại mắt 41 | Đỏ | Đạt |

Bản thử đều trả `DAT 0 [1, 1, 1]`.

Quét 104 log cho thấy cả 22 lần thiếu TREO đều có dòng lỗi trên đường bắt đầu từ đầu chuỗi. Cả 82 lần có TREO đều không có dòng lỗi trên đường ấy. Không có bằng chứng trong tập tái hiện đòi chấp nhận hai TREO hoặc TREO sai đầu chuỗi.

**Đề nghị sửa:** kiểm bất biến từng lần đo trước khi cho phép thử lại. Từ chối ngay TREO trùng, sai đường hoặc sai cấu trúc. Chỉ chấp nhận thiếu TREO khi lỗi có thể giải thích việc không đến được đầu chuỗi. Giới hạn đường lỗi theo fixture và miền 21–40. Thêm đột biến cho từng nhánh.

### f04 — P2 — `dem-lan-do`

**Vị trí:** `spec:84–89,112`, `patch:82–99`.

Ca kiểm mới có thể đỏ giả khi môi trường phát sinh đúng lỗi mà đặc tả muốn xử lý.

**Bằng chứng tự đo**

```bash
cd /tmp/tmp.RSjko5dCL3/trial
PYTHONPATH=. python3 -Bu ../extra.py
```

Biến thể `extra-real` chèn thêm một ELOOP hợp lệ vào lần đo thứ hai của chốt trong kịch bản tích hợp. Kết quả `--mot-ca t2030_eloop_oan_do_lai_co_gioi_han` rc 3:

```text
mong ('DAT', [2, 2]), duoc ('DAT', [3, 3])
```

`t20zn` đã đạt sau ba lần, vẫn trong giới hạn năm lần. `t2030` lại đỏ vì đòi chính xác hai lần. Kiểm tra này chạy cả trong baseline của các đột biến, nên có thể làm A2 và A3 đỏ theo.

**Đề nghị sửa:** tách phép kiểm số lần chính xác bằng dữ liệu xác định khỏi phép kiểm tích hợp chốt thật. Trong phép tích hợp, phân biệt dòng được chèn với ELOOP môi trường và kiểm giới hạn tương ứng. Giữ kiểm tra EIO phải dừng ngay.

### f05 — P2 — `do-phu-mau`

**Vị trí:** `spec:52,84–110`, `patch:20–22,65–80,120–121`.

A1 và tập đột biến chưa kiểm được toàn miền đường dẫn thực tế.

**Bằng chứng tự đo**

Chạy `../extra.py` như f04. Đột biến bổ sung thay `{21,}` bằng `{21,32}` trong mẫu thật. Ca `t2030` rc 0, đột biến sống.

Đem chính mẫu đột biến đối chiếu lại 198 dòng đã thu được, **34 dòng bị bỏ sót**. Đây là dữ liệu tái hiện thật.

Một đột biến khác làm mất dòng EIO xuất hiện sau lần đo đầu cũng sống với rc 0. Các danh sách hỗn hợp hiện chỉ được kiểm ở lần đầu.

**Đề nghị sửa:** thêm ca biên 33, 39, 40 và 41 mắt, kiểm cả ba nơi gọi. Kiểm lỗi khác xuất hiện từ lần thứ hai đến lần cuối. Bổ sung đột biến chặn miền trên và làm mất lỗi ở lần sau, cập nhật số lượng tương ứng trong A2 và A3.

### f06 — P2 — `chung-cu-tai-hien`

**Vị trí:** `spec:113,123–128`, bản đo `eloop/nhip.sh:3–4`.

A4 có thể xanh giả nếu B đỏ vì nguyên nhân khác hoặc tiến trình tạo tải không thực sự chạy.

**Bằng chứng tự đo**

```bash
cat ../eloop/nhip.sh
```

rc 0. Script được cấp loại bỏ stdout/stderr của ca và tăng biến `d` với mọi rc khác 0. Tiến trình tạo tải cũng chuyển stderr đi. Không có bước xác nhận từng lần B đỏ do mẫu ELOOP được giao.

Trong chính lượt review này, một ca symlink cũ trả rc 4 vì sandbox chặn tạo socket Unix. Kết quả ấy minh họa vì sao `rc != 0` không đủ làm bằng chứng tái hiện lỗi mục tiêu.

**Đề nghị sửa:** A4 phải kiểm số chu kỳ tạo tải thành công, lưu rc và log từng ca, xác nhận ít nhất một lần B đỏ đúng lớp lỗi đang xét. Lỗi setup, timeout, ngoại lệ harness hoặc dòng bất thường khác phải làm phép đo không hợp lệ. Xác định trước cách tổng hợp các đợt đo lại, giữ mọi lần T đỏ.

### f07 — P2 — `dong-nhat-cay`

**Vị trí:** `spec:36,61–69,114`.

Băm dòng thay đổi và danh sách tên tệp chưa đủ chứng minh T là đúng kết quả của patch ghim.

**Bằng chứng tự đo**

Trên index riêng của bản sao tạm, sau khi áp dụng patch:

```bash
git update-index --chmod=+x ops/ci_duong_nhanh_test.py
git write-tree
git diff --summary HEAD "$T"
git diff --name-only HEAD "$T"
git diff --check HEAD "$T"
```

Có thay đổi ngoài patch:

```text
mode change 100644 => 100755 ops/ci_duong_nhanh_test.py
```

`git diff --check` vẫn rc 0, danh sách vẫn đúng một tệp, lệnh băm ở dòng 66 vẫn ra:

```text
5ad50c37ae7fba97e8a77a8237e008b07061b4045ecd5084385dd124bcb9a7df
```

Bộ đo hiện tại cũng bỏ thông tin vị trí hunk.

**Đề nghị sửa:** dựng cây kỳ vọng từ B bằng patch đã xác minh trong index tạm, so tree OID với `T^{tree}`. Giữ băm dòng đổi làm bằng chứng bổ sung để đối chiếu qua các nền.

### f08 — P2 — `dinh-danh-packet`

**Vị trí:** `spec:9–14,29–36,140`, `docs/PROTOCOL_DA_PHIEN.md:224–232`, `docs/adr/0069-*:30,54–64`, `.claude/dev/packet_loop.py:6869`.

Chưa làm rõ quan hệ giữa ID mới, Issue cũ và hợp đồng Packet của protocol.

**Bằng chứng tự đo**

- `yaml.safe_load` đọc được khối YAML, `mission_issue` là chuỗi `khong_co`, trong khi §3.2 khai trường này kiểu số.
- Gọi `_spec_merge` với H1, revision và băm được giao thành công, trả 13.185 byte.
- ADR-0069 Q2 đếm theo `packet_id`. Q3 cho phép packet kế nhiệm mang ID mới khi tách. ADR-0069 không đặt điều kiện mọi ID mới bắt buộc có Issue mới.
- `grep` tại `packet_loop.py:6869` cho thấy đường `_1174_human_evidence` còn đòi `packet_id == "wp" + str(admission["packet"])`. Với Issue 2030, biểu thức này cho `wp2030`.

Như vậy, ID `wp2030-do-lai` hợp lệ theo mẫu JSON của Q5. Chưa đủ căn cứ suy ra mọi đường xác minh authority đều chấp nhận ID này, cũng chưa có căn cứ cho kiểu `mission_issue` đang dùng.

**Đề nghị sửa:** ghi rõ căn cứ áp dụng cho packet độc lập không có Mission, cách ánh xạ ID đặc tả với lease, state và đường audit thực tế. Xác nhận đây là công việc mới sau wp2030-la, giữ lịch sử liên quan và không dùng ID mới để đặt lại trần của cùng công việc. Nếu đường admission đang dùng đòi ID số, phải giải quyết trước khi đóng băng.

## 3. Kiểm nghiệm thu và băm

### Bản vá ghim

| Phép đo | Kết quả |
|---|---|
| SHA-256 patch | `9829fde01fd95188aa16d787dd03dedba8d3913f4cb9082f2f64a84d7ce9dfb6` — khớp |
| Blob test tại B | `d751f36c61216426ba343baaf21da5db761273a4` — khớp |
| Blob chốt tại B | `c3e7944c742825350f338f79325ef394dbf07bc5` — khớp |
| `git apply --3way` trên B | rc 0 |
| Băm dòng đổi trên B | `5ad50c37ae7fba97e8a77a8237e008b07061b4045ecd5084385dd124bcb9a7df` — khớp |
| `git apply --3way` sau `bt67.patch` | rc 1, xung đột |
| Băm dòng đổi sau `bt67.patch` | Không đo được theo quy trình ghim |
| Kích thước trên B | +93/−1, một tệp |

### A1 và A2

Đã chạy bằng `python3 -B ops/ci_duong_nhanh_test.py --mot-ca <tên>` và dùng `chay_mot_dot_bien` của chính bản thử để kiểm từng đột biến.

| Nhóm | Kết quả |
|---|---|
| `t20zn` | rc 0 |
| `t2030` | rc 0 |
| E1–E3 | 3/3 `GIET` |
| E4–E9 | 6/6 `GIET` |
| E10–E12 | 3/3 `GIET` |
| E13–E16 | 4/4 `GIET` |
| E17–E18 | 2/2 `GIET` |
| Đột biến cũ `chuoi_khu_trung` hoặc `symlink_treo` | 17/17 `GIET` sau lần chạy lại riêng ca cần socket |
| Đột biến bổ sung giới hạn 32 mắt | Sống |
| Đột biến bổ sung làm mất EIO ở lần sau | Sống |

Cả 18 đột biến ghim đều có bằng chứng dương từ `DO:t2030...`, rc 3 ở ca đích. Đã kiểm mã nguồn và thấy đúng 14 danh sách âm trong A1.

### A3–A5

| Tiêu chí | Đánh giá |
|---|---|
| A3 | Đo được trên môi trường đủ quyền. Cần sửa f04 và f05. |
| A4 | Có thể thực hiện trên máy phù hợp, cần sửa cách chứng minh nguyên nhân theo f06. |
| A5 | Các lệnh cục bộ khả thi. Cần bổ sung phép so cây theo f07. |

Kiểm kê độc lập:

| Nền | Ca | Đột biến | Tên đột biến phân biệt |
|---|---:|---:|---:|
| B | 147 | 680 | 680 |
| B + patch | 148 | 698 | 698 |
| B + `bt67.patch` | 148 | 688 | 688 |

Nếu wp1967-nen giữ nguyên nội dung bản thử, mốc kỳ vọng sau khi ghép thành công sẽ là 149 ca và 706 đột biến. Chưa có kết quả thực thi trên bản ghép hợp lệ.

Đã áp thử riêng 157 hàm biến đổi nhắm vào tệp test, không gặp lỗi biến đổi. `t94_main_in_dong_kiem_ke_that` và `t96_phan_hoach_ca_khong_giao_nhau_va_phu_kin` đều rc 0.

## 4. Luật repository

| Mục | Phán quyết |
|---|---|
| YAML | Đọc được, revision/generation và write set khớp. Còn f08. |
| ADR-0055 | OID `d2e3052d479d140b7e7b91df41ec4914fab7d544` khớp kiểm tra lịch sử cục bộ. |
| ADR-0053 | OID `8ab100793df9831505f495543a74044b91c2c9ab` khớp kiểm tra lịch sử cục bộ. Kích thước nằm trong trần. |
| ADR-0069 | Dòng khai đúng. Áp Q2–Q5. |
| ADR-0060 | Áp mặc định theo ADR-0062 N1, không thiếu dòng khai bắt buộc. |
| `pham_vi_e` | Không chạm E4. Phân loại E5 thận trọng phù hợp quy tắc khi chưa rõ. Giữ yêu cầu chủ kho duyệt băm và audit. |
| `packet_id` | Q5 chấp nhận cú pháp, còn vấn đề tương thích ở f08. |

Hai OID khai trần đều qua ba phép kiểm trên lịch sử hiện có: tệp tại OID rc 0, tại cha thứ nhất rc 128, OID có mặt trong `git rev-list --first-parent origin/master`. Kho không shallow. Chưa xác minh độ mới của remote vì lệnh giao việc cấm mạng.

### Windows — ADR-0060 M3

Xét theo đúng thứ tự:

1. Không thuộc làn lưu trữ M8.
2. Khớp `windows: required` tại `spec:24`. Dừng tại bước này.

**Kết luận Windows: `required`.** Phải có cả Windows local theo M3 và Windows CI. Chưa đo Windows trong lượt này.

### Full mutant audit — ADR-0060 M9

Write set chạm `ops/ci_duong_nhanh_test.py`, thuộc phạm vi Python trong `ops/`.

**Kết luận `full_mutant_audit: required`.**

## 5. Trạng thái bằng chứng

| Trạng thái | Phép kiểm |
|---|---|
| `passed` | SHA, tree, spec hash, blob nền, băm patch trên B, kiểm kê, `t20zn`, `t2030`, 18 đột biến mới, 17 đột biến cũ sau chạy lại, `t94`, `t96` |
| `passed` | `git diff --check` trên bản thử rc 0, `python3 -m ruff check --select F ops/ci_duong_nhanh_test.py` rc 0, `doctrine-scan --root .` rc 0, sạch 21 tệp |
| `failed` | Ghép patch lên bản thử wp1967-nen, phản chứng che EIO và TREO sai, phản chứng đỏ giả A1, hai đột biến bổ sung sống, kiểm tra đồng nhất bằng băm dòng |
| `skipped` | Không có phép kiểm bắt buộc nào được tính đạt bằng skip |
| `not_run` | Bộ test đầy đủ, `tl.py --selftest`, mount/umount, Windows, CI, full mutant audit, connector, human audit |
| Chưa đo được | Object `effaa1a5…`, băm bản ghép hợp lệ, errno lần đỏ CI gốc, tình trạng backport của nhân Ubuntu |

Không commit, không ghi GitHub, không gọi mạng, không chạy mount/umount.

## 6. Bảng lớp theo ADR-0068

| Finding ID | class_slug | Mức cao nhất còn mở | Trạng thái |
|---|---|---|---|
| f01 | `ghep-ban-va` | P1 | mo |
| f02 | `mat-errno` | P1 | mo |
| f03 | `bat-bien-treo` | P1 | mo |
| f04 | `dem-lan-do` | P2 | mo |
| f05 | `do-phu-mau` | P2 | mo |
| f06 | `chung-cu-tai-hien` | P2 | mo |
| f07 | `dong-nhat-cay` | P2 | mo |
| f08 | `dinh-danh-packet` | P2 | mo |

Tổng cộng 8 lớp mở. P0 = 0, P1 = 3, P2 = 5, P3 = 0.

**Biên nhận `verdict_lop.v1`** đã xuất tại:

`/tmp/tmp.RSjko5dCL3/dac_ta-1.json`

Kiểm bằng:

```bash
python3 -B .claude/dev/packet_loop.py kiem-verdict /tmp/tmp.RSjko5dCL3/dac_ta-1.json
```

rc 0, `kiem-verdict HỢP LỆ: wp2030-do-lai dac_ta-1 ket_luan=changes_requested`.

Chưa đủ điều kiện duyệt băm revision 1.

KET_LUAN: changes_requested

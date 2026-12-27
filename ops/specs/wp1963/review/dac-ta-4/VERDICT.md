## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn đối chiếu là `ops/specs/wp1963/review/dac-ta-3/VERDICT.md`, SHA `32a82a6e7dca5dcb59d24a58164aff8ab484ce44`.

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| G01 | **VÁ HỜ** | Hai lệnh chấm cặp thử đều rc 0. Đã chặn sai SHA, sai N và chế độ con nhẹ của `doc_receipt_thu_hoi_test.py`. Tuy nhiên, hai phiên bản thật của `chon_reviewer_test.py` chạy 42 và 45 đột biến đều được phép trích số đếm của `so_log.py` biểu diễn thành `28/28`. |
| G07 | **CHƯA VÁ** | Gọi `_chay_co_lap` lồng hai tầng trên a4, rc 0 ở cả hai. Ba phép so nhóm tiến trình, dấu môi trường và thư mục tạm đều trả `False`. Giới hạn đã được khai đúng ở dòng 222. |
| G09 | **ĐÃ VÁ THẬT** | Ruff 0.17.8 trên B và a4 đều trả rc 0 khi kiểm riêng tệp, rc 1 với 10.260 cảnh báo khi kiểm toàn kho. SHA-256 đầu ra toàn kho trùng nhau. A6 và mục *Kích thước* đã ghi đúng phạm vi. |

**Còn mở 2 P2 và 1 P3.** Tỷ lệ đóng lớp kế thừa là 1/3, tức 33,3%. Lượt trước cũng đạt 1/3. Đã chạm điều kiện dừng cứng của ADR-0069 Q4.

## 1. Định danh

| Trường | Giá trị |
|---|---|
| `reviewed_sha` | `45e227e5b160032f990f4a5719204d95a8bb871f` |
| Tree | `b28d7232abbff0c936a607dc120797d2c305695f` |
| Spec SHA-256 | `85697d0abb00ff720e1445c9517e0825ee7a15c021e0e48f2add65a8fec0b9f6` |
| Packet | #1963, revision 3, generation dự kiến 1 |
| Lượt | `dac_ta-4`, lượt thứ hai của r3 |
| Review Class | `sensitive`, classifier xác nhận |
| Provider / surface / transport | `openai_codex` / `codex_cli` / `machine` theo `run.json` |
| Run | `a4074c8a72ba4f80be69315ea189298e` |
| Model / effort phục vụ | `KHONG_DO_DUOC` từ receipt hiện có |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, sandbox `workspace-write` |

Băm blob đặc tả và tệp checkout khớp. Write set thi công gồm đúng `.claude/dev/ci_dang_ky_test.py`.

Bản thử a4 được dùng để kiểm tính khả thi, SHA `eac4ee7046d8ed08f01de9402dd54383fcf2b8c3`, tree `afb71aeaa09401873faabaeb57a83d110c178459`.

## 2. Findings

### G01 · P2 · `sample-group-classification`

**Vị trí** — `ops/specs/wp1963-r3.md:93–99,143–151,180–182,207`, `ops/specs/wp1963/do/so_log.py:18–38,44–56`, `ops/specs/wp1963/do/do.sh:11–15`.

A1 khẳng định `DAT` chứng minh cùng mọi số đếm ở từng bộ. Phép đo thực tế bỏ sót số đột biến của một số bộ đang chạy.

#### Phản chứng từ hai phiên bản thật

Tôi dùng `git show` lấy nguyên bản `chon_reviewer.py` và `chon_reviewer_test.py` của hai commit lịch sử vào thư mục tạm riêng, chạy `python3 -B chon_reviewer_test.py`, rồi áp dụng `bang_chung_xanh` và chính regex trích từ AST của `so_log.py:27`.

| Phiên bản | rc | Ca | Đột biến thực chạy | Registry nhận | Số đếm được trích |
|---|---:|---:|---:|---|---|
| `d03f3b1dcb709c3aca146f20c6f6418894363cc0` | 0 | 28/28 | 42 | Có | `28/28` |
| `5688b28854a555d895b769bc8b61e972e8778480` | 0 | 28/28 | 45 | Có | `28/28` |

`git diff --stat d03f3b1 5688b28` cho đúng một tệp thay đổi, `chon_reviewer_test.py`. Phiên bản thứ hai trùng nội dung bộ hiện hành trên B.

Hai lượt đều in `TỔNG: ĐẠT`. Số đột biến nằm trên dòng `SỐ LIỆU: ca=28; đột biến=…`, ngoài dạng mà bộ chấm thu nhận.

Đây là tiền lệ thật về hai khối lượng khác nhau có cùng biểu diễn trong phép so. Tôi chưa chứng minh một cặp sai khối lượng vượt trọn cả mười dòng dưới mọi ràng buộc SHA và write set mới. Điểm P2 là lời khẳng định về độ phủ của A1 rộng hơn phép đo đã thực hiện.

#### Quét cả lớp

`python3 -B` gọi `doc()` trên B1, T1 và log CI, rc 0.

| Bộ | Số liệu thật trong T1 | Phần `so_log.py` thu nhận |
|---|---|---|
| `chon_reviewer_test.py` | 28 ca, 45 đột biến | `28/28` |
| `probe_mang_test.py` | 11 ca, 5 đột biến sản phẩm, 9 và 1 phép tự kiểm | `9/9`, `1/1`, `11/11` |
| `don_rac_test.py` | 76 ca, 184 đột biến, 7 tự kiểm phân hạng | `76/76`, `184/184` |
| `ci_provenance_test.py` | 120 ca, 644 đột biến, Wave B có 59 đột biến, 2 tự kiểm phân hạng | `120/120`, `644/644` |
| `doc_receipt_thu_hoi_test.py` | 296 ca, 344 đột biến | Có đủ tổng ca và đột biến |

Trong 29 bộ, chín bộ in `TU KIEM PHAN HANG: DAT (K dot bien)` với K lần lượt là `2, 7, 2, 9, 2, 5, 15, 9, 9`. Regex hiện hành bỏ qua cả chín số này.

B1, T1 và CI được cung cấp có các số nói trên khớp nhau khi đọc riêng. Không có bằng chứng cặp thử đã chạy thiếu.

#### Bốn đề nghị của lượt 3

| Đề nghị | Kết quả |
|---|---|
| SHA và tree | `do.sh` ghi cả hai. Đo lại bằng `git rev-parse HEAD HEAD^{tree}` khớp cả hai lượt. `doc_dau()` bỏ trường tree, nên bộ chấm chỉ so SHA và độ sạch. |
| N, mảnh và gom | Đạt trên cặp thử. N=2 ở ba log, đúng bộ mảnh, `GOP_KQ=success`. |
| Môi trường sạch | `env -i` loại được hai biến nội bộ DRTH và các biến chọn chế độ kế thừa. |
| Marker nghiệp vụ | Đã phủ phản chứng DRTH của lượt 3. Còn thiếu các dạng số đếm nêu trên. |

Cùng lớp này còn có giới hạn ở lời khai **cùng công cụ**. `do.sh:14` không ghi phiên bản Node, ShellCheck, PyYAML và jsonschema. Lệnh `ssh-keygen -?` đo trực tiếp trả rc 1 và `unknown option -- ?`, đúng chuỗi xuất hiện ở cả hai `dau.txt`.

`ci.yml:1103–1114` ghim PyYAML 6.0.3, jsonschema 4.26.0 và actionlint 1.7.7. `ops/cong_cu.yaml:71–79` khai ShellCheck `ban_ghim: null`. Không tìm thấy phiên bản Node được ghim trong `ci.yml`. A5 cần phân biệt công cụ phải có với công cụ có phiên bản ghim.

**Đề nghị sửa chung**

- Thu nhận riêng marker nghiệp vụ của từng dạng bộ, gồm cả `SỐ LIỆU`, `WAVE_B` và `TU KIEM PHAN HANG`. Những bộ chưa có phép trích đầy đủ phải được nêu đích danh trong giới hạn nghiệm thu.
- Dùng hai phiên bản `chon_reviewer_test.py` vừa đo làm đối chứng về khả năng phân biệt số đột biến.
- Ghi phiên bản và đường dẫn thực của các công cụ A5 yêu cầu, kiểm rc từng probe.
- Đối chiếu tree với Git object tương ứng hoặc thu hẹp lời khai của bộ chấm.

Các thay đổi này thuộc hợp đồng đo và băm công cụ của đặc tả, có thể thực hiện trước khi đóng băng mà vẫn giữ write set thi công một tệp.

### G10 · P2 · `swap-sample-evidence`

**Vị trí** — `ops/specs/wp1963-r3.md:41,47,114,180–183`, `ops/specs/wp1963/do/do.sh:16–21`.

Điều kiện swap của A5 có thể nhận giá trị 0 khi không thu được mẫu nào.

Tôi chạy nguyên biểu thức tổng hợp ở dòng 21 với luồng rỗng có sẵn `/dev/null`.

```text
awk '{if($1>r)r=$1; if($2>s)s=$2} END{print "ram_dinh_mib", r+0, "swap_mib", s+0}' /dev/null

ram_dinh_mib 0 swap_mib 0
rc=0
```

Đo riêng trên máy hiện tại, `free -m` và phép trích ở dòng 16 đều rc 0, có mẫu RAM và swap hợp lệ. Cặp thử cũ chưa có phần lấy mẫu, đúng giới hạn đã công bố ở dòng 114.

Vấn đề nằm ở hợp đồng của bản mới. Tiến trình lấy mẫu chạy nền, không có kiểm số mẫu thành công, không kiểm trạng thái của từng lần lấy mẫu. Phép tổng hợp biến dữ liệu vắng thành hai số 0. `so_log.py:34–38` cũng không đọc hai trường này.

Vì vậy một lượt thiếu bằng chứng đo swap vẫn có thể cung cấp chính giá trị mà A5 dùng để nhận mẫu. Điều này trái yêu cầu phân biệt chưa đo với đạt của protocol.

**Đề nghị sửa** — Ghi số mẫu hợp lệ và trạng thái bộ lấy mẫu, từ chối khi không có mẫu hoặc không xác nhận được hoạt động lấy mẫu. A5 nên ghi rõ ngưỡng áp trên giá trị swap quan sát với chu kỳ và độ phân giải đã khai. Kiểm riêng trường hợp không thu được mẫu, trường hợp đo được 0 và trường hợp có swap.

### G07 · P3 · `nested-process-cleanup`

**Vị trí** — `ops/specs/wp1963-r3.md:44,125–127,213,222`, `.claude/dev/ci_dang_ky_test.py:1323–1369,4466–4490,4689`.

`python3 -B` gọi `_chay_co_lap` hai tầng trên a4, dùng thư mục tạm ngoài checkout, trả rc 0 ở cả hai tầng.

```text
outer 0 None
inner 0 None
same group/tag/tmp [False, False, False]
```

Nhóm tiến trình và dấu môi trường của tầng ngoài không đủ để bảo đảm thu hồi tầng trong sau khi dừng đột ngột. Đặc tả đã ghi đúng giới hạn. Không có bằng chứng mới về sự cố thực tế trong cặp thử.

**Đề nghị sửa** — Bổ sung phép kiểm thu hồi hai tầng có tiến trình bên cạnh làm đối chứng. Nếu tiếp tục giữ giới hạn, xử lý P3 theo ADR-0060 M1 và điều khoản chuyển tiếp của ADR-0067.

## 3. Đối chiếu cặp thử và workflow

### Băm và phép chấm

`sha256sum ops/specs/wp1963/do/{do.sh,so_log.py}` trả rc 0.

| Tệp | SHA-256 | Đối chiếu |
|---|---|---|
| `do.sh` | `76849e297597eb485fb6e933dad0866e4223e8f75152243e4aa0c0e9cef609a2` | Khớp |
| `so_log.py` | `37c40eaa3162a6ea0dc1823b66f7c5bbda55db1af5c76f03d071fa6a51cf9741` | Khớp |

Đặt `D` là thư mục `bo/do1963`, `C` là log `160961772026.log` được giao, B là `9446129966eefc534a5d2bf8ffb9f84b328a0524`, T là SHA a4.

```bash
python3 -B ops/specs/wp1963/do/so_log.py "$D/B1" "$D/T1" "$C" "$B" "$T"
python3 -B ops/specs/wp1963/do/so_log.py --tu-kiem "$D/B1" "$D/T1" "$C" "$B" "$T"
```

Cả hai rc 0.

| Phép đo | Kết quả tự đo |
|---|---|
| Chấm thông thường | 10/10 dòng `DAT` |
| Tự kiểm | Nền và 10/10 đối chứng `DAT` |
| Số bộ B/T | 29, đúng thứ tự `MOI` |
| Số bộ cùng chế độ với CI | 28 |
| Ca B | 2276/2276 |
| Ca T | 2321/2321 |
| Phần tăng | 44 tên `p1963-*` và WP1460 |
| Thời gian B/T | 3270,495 / 2226,352 giây |
| CPU B/T | 6654,069 / 6589,534 giây |
| Tỷ lệ thời gian T/B | 0,681 |
| Tỷ lệ CPU T/B | 0,990 |

Các số trong bảng *Cặp thử* khớp. Không dùng cặp này để kết luận lợi ích hiệu năng.

`diff -u` giữa `do.sh` đã chạy và bản đang review xác nhận có thêm phần ghi RAM/swap và tùy chọn tắt thông báo detached HEAD khi clone.

### Sáu biến CI

`python3 -B` đọc YAML workflow, gọi `loi_env_registry`, `doc_diff`, `ke_hoach`, `doc_bien_manh`, `doc_ket_qua_gop` và `doc_so_worker`, rc 0. `loi_env_registry()` trả `[]`.

| Biến `CI_DANG_KY_*` | Giá trị ở `do.sh` | PR của packet |
|---|---|---|
| `WORKERS` | `2` | Khớp |
| `SU_KIEN` | `pull_request` | Khớp |
| `GOC` | B | Khớp khi PR có base B |
| `DAU` | T | Khớp |
| `DOT_BIEN_MANH` | `ops/nhanh_don_duoc_test.py` | Khớp |
| `GOP_KQ` | `success` | Khớp khi job gom đạt |

Cả hai cây đo được diff đúng một tệp registry. Vector là `nhe, nhe, nhe, day_du`. `bo_qua_dot_bien_1460` trả `(5, B)` trên B và `None` trên T.

### Kiểm đỏ giả

| Trạng thái | Kết quả |
|---|---|
| Đường nhanh | `phan_loai` trên diff `5ffa0ac..480476a` cho `duong_nhanh`, 45 tệp. Diff mốc B tới đặc tả hiện tại cũng là `duong_nhanh`, 11 tệp. Quy tắc dùng log first-parent đủ gần nhất phù hợp với các trường hợp này. |
| `don_rac_test.py` | B, T và CI đều được trích `76/76`, `184/184`. Cảnh báo `DeprecationWarning` ở log thật không gây lệch. |
| Thời gian unittest | Ba thời gian 0,022 giây, 0,019 giây và 0,021 giây đều được trích thành `Ran 4 tests`. |
| Chế độ khác CI | CI thật chạy `ci_provenance_test.py` nhẹ, B/T chạy đủ. Bộ chấm loại đúng bộ này khỏi phép so 28 bộ với CI. |
| Consumer | `ops/danh_gia_gate.py::khop` nhận cả B1, T1 và CI theo hai luật của `gate-registry`. |

Một điểm cần diễn đạt chính xác ở dòng 107 là chế độ khác nhau do **diff của hai lượt khác nhau**. Tôi đổi riêng tham số sự kiện khi gọi `doc_diff` trên cùng cặp OID. Với cả `push` và `pull_request`, diff của lượt CI cho bốn chế độ nhẹ, còn diff packet cho ba nhẹ và một đủ.

Chưa phát hiện đỏ giả trong các log thật được giao.

## 4. A6 và kích thước

| Lệnh | B | a4 |
|---|---|---|
| `python3 -m ruff --version` | 0.17.8 | 0.17.8 |
| `python3 -m ruff check --select F .claude/dev/ci_dang_ky_test.py` | rc 0 | rc 0 |
| `python3 -m ruff check --select F` | rc 1, 10.260 | rc 1, 10.260 |
| `loi_ruff_ci()` | `([], 3)` | `([], 3)` |

Dùng `RUFF_NO_CACHE=true`. SHA-256 đầu ra lint toàn kho ở cả hai cây là `8cdfb9119de509e011124f22637a06c741e1aa92f7d16461d06392f5a9dc0cd3`.

- `git -C a4 diff --numstat B T` cho một tệp, +167/-9. `git diff --check` rc 0.
- Gọi riêng `ca_wp1963` và `dot_bien_wp1963` trên a4 mất 6,654 giây, 24/24 ca đạt, nền xanh, 15/15 đột biến đúng tập. Dựng độc lập 44 tên mới, hiệu đối xứng với log T1 rỗng.
- Hai OID ADR-0053 và ADR-0055 đều có tệp tại commit, vắng ở cha thứ nhất và thuộc first-parent của `origin/master` cục bộ. Chưa xác minh điều kiện ref vừa fetch. Bản thử dưới cả trần kích thước cũ và mới.
- Windows `required` theo M3 bước 2 vì chạm `.claude/dev/**` và có khai báo bắt buộc. `doc_so_worker` trả 1 trên nhánh Windows. `full_mutant_audit` cũng `required` theo M9.

G09 đóng. Chưa thấy mâu thuẫn mới trong A6 và mục *Kích thước* thuộc phạm vi lượt này.

## 5. Bảng lớp

L1 là `21261f41fd0bdba42c2f30c78d9b36ba97239be2`, L2 là `b166ef4497b2f43acaa7404729b58b3b62983035`, L3 và L4 là hai SHA đã ghi ở đầu verdict.

| `class_slug` | ID lượt này | Mức mở | Nguồn | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---|
| `sample-group-classification` | G01 | P2 | r1, L1–L4 | Kiểm marker từng dạng bộ, công cụ và định danh cây. Đối chiếu 42/45 đột biến, DRTH, N và SHA. |
| `nested-process-cleanup` | G07 | P3 | L1–L4 | Đo thu hồi hai tầng và bảo toàn tiến trình bên cạnh. |
| `ruff-evidence-scope` | — | Đóng | L3–L4 | Đã kiểm riêng lint một tệp, toàn kho, delta và pin/probe. |
| `swap-sample-evidence` | G10 | P2 | L4 | Phân biệt thiếu mẫu với giá trị 0, kiểm số mẫu và trạng thái lấy mẫu. |

**Bốn lớp trong bảng, ba lớp mở, ba finding mở.** G10 là lớp mới. Không tái mở các lớp khác đã đóng.

`python3 -B .claude/dev/packet_loop.py kiem-verdict ops/specs/wp1963/review/verdict_lop/dac_ta-3.json --truoc ops/specs/wp1963/review/verdict_lop/dac_ta-2.json` trả rc 0.

Theo ADR-0069 Q2–Q4 và lịch sử kế thừa tại dòng 201–213:

- R3 đã dùng hai lượt review đặc tả.
- G01 xuất hiện lần thứ năm nếu cộng r1 theo quy tắc đếm tay đã khai.
- G07 xuất hiện lần thứ tư trong chuỗi có bản ghi.
- Hai chuyển tiếp liên tiếp L2→L3 và L3→L4 đều đóng 1/3 lớp.

**Dừng cứng, tách packet theo Q3 mục 2.** Điều kiện hội tụ đã đủ để dừng độc lập với cách tính lần xuất hiện của r1. Không dùng thêm lượt review trên packet cũ. Packet kế nhiệm cần bảo toàn lịch sử lớp theo Q3.

## 6. Trạng thái bằng chứng và giới hạn

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Băm, chấm cặp thử, tự kiểm có sẵn, sáu biến CI, WP1460, đối chiếu log, 24 ca, 15 đột biến, 44 tên mới, lint một tệp, delta lint toàn kho, biên nhận L3 |
| `failed` | Độ phủ số đếm mà A1 khai, phân biệt thiếu mẫu swap với 0, bare lint toàn kho trên cả hai cây |
| `skipped` | Không ghi nhận trong các phép thử nhắm đích đã gọi |
| `not_run` | Trọn `phan_chung()`, `--chay`, selftest, doctrine-scan, bốn lượt A5, Windows thật, CI và audit trọn |
| `not_measured` | Authority trực tuyến, master khi cấp lease, sổ GitHub, thu hồi khi dừng giữa chừng, hiệu năng ứng viên thật |

Không gọi mạng, không commit, không ghi GitHub. Checkout review giữ nguyên HEAD, tree, băm index, băm đặc tả và trạng thái tracked/untracked/ignored quan sát được ở hai mốc.

**Sai lệch thao tác chỉ đọc cần ghi nhận.** Khi chạy bộ phân loại đường nhanh, `git merge-tree --write-tree` đã cập nhật mtime của một tệp `.pack` trong `.git` của bản tham khảo `T1/cay`. Tôi đã chuyển phép đo tiếp theo sang object directory tạm. `cmp` giữa pack B1 và T1 trả rc 0, cùng SHA-256 `91d5b3d30140c05ae417204b0cb6543b1498d01242367e771081cf6b1a698cf7`. Không phát hiện thay đổi nội dung pack, mã nguồn hay log. Không tự sửa lại mtime.

**Chưa đủ điều kiện đóng băng r3.**

KET_LUAN: changes_requested

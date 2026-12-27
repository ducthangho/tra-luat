## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là `ops/specs/wp1963/review/dac-ta-2/VERDICT.md`, SHA `b166ef4497b2f43acaa7404729b58b3b62983035`.

| ID | Nhãn | Bằng chứng tự đo |
|---|---|---|
| G01 | **VÁ HỜ** | Đoạn kiểm nhóm mới loại đúng trường hợp thiếu G. Tuy nhiên, checkout cũ có khối lượng khác vẫn in đúng dòng cố định. Trên cả B và a4 đúng SHA, chế độ con nhẹ của `doc_receipt_thu_hoi_test.py` cũng qua kiểm nhóm và được registry ghi `day_du`, dù chỉ chạy 2 thay vì 344 đột biến. |
| G07 | **CHƯA VÁ** | Gọi `_chay_co_lap` lồng hai tầng trên bản sao a4, rc 0. Tầng trong có nhóm tiến trình, `BIEN_MOC` và thư mục tạm khác tầng ngoài. Chưa chứng minh được thu hồi đầy đủ khi tầng ngoài bị dừng. Dòng 233 khai đúng giới hạn. |
| G08 | **ĐÃ VÁ THẬT** | `python3 -B` và `yaml.safe_load` trên hai blob đặc tả cho `mission_issue` từ chuỗi `khong_co` thành số nguyên `1963`. Khớp PROTOCOL §3.2 và tiền lệ `wp766.md:13`, `wp802.md:14`. |

**Còn mở 2 P2 và 1 P3.** Tỷ lệ đóng lớp kế thừa là 1/3, tương đương 33,3%. Lượt trước đạt 5/7, nên chưa chạm điều kiện hai chuyển tiếp liên tiếp dưới 50%.

## 1. Định danh

| Trường | Giá trị |
|---|---|
| `reviewed_sha` | `32a82a6e7dca5dcb59d24a58164aff8ab484ce44` |
| Tree | `a66750cb1b2bba1f1d19b426aa0beff3852832ab` |
| Spec SHA-256 | `6bb9d10b34dfa15f137289c1e1bd28c4903c4237d27ff9b6617b1a165f002bbd` |
| Mốc B lúc soạn | `9446129966eefc534a5d2bf8ffb9f84b328a0524` |
| Revision / generation dự kiến | 3 / 1, chưa cấp lease |
| Lượt | `dac_ta-3`, lượt đầu của r3 |
| Review Class | `sensitive`, classifier xác nhận |
| Provider / surface / transport | `openai_codex` / `codex_cli` / `machine` |
| Run | `0670d4daf21f4153802a61e0749411e2` |
| Model / effort phục vụ | `KHONG_DO_DUOC` từ receipt hiện có |
| Môi trường | Linux x86_64, Python 3.13.18, sandbox `workspace-write`, thao tác review chỉ đọc |

Băm blob đặc tả và tệp checkout khớp. Write set thi công gồm đúng `.claude/dev/ci_dang_ky_test.py`.

Bản thử a4 có SHA `eac4ee7046d8ed08f01de9402dd54383fcf2b8c3`, tree `afb71aeaa09401873faabaeb57a83d110c178459`. Tôi chỉ dùng bản này để đo tính khả thi.

## 2. Findings

### G01 · P2 · `sample-group-classification`

**Vị trí** — `ops/specs/wp1963-r3.md:95–128,156–162,191–195,219`.

A1 và A5 vẫn có thể nhận mẫu sai khối lượng thực thi. Dòng kiểm nhóm cố định xác nhận một phần đầu vào và kế hoạch, nhưng chưa phân biệt được đầy đủ công việc thực chạy.

#### Phép đo 1 — Tạo G và kiểm nhóm nguyên văn

Tôi tạo hai clone độc lập ngoài checkout được giao, chỉ dùng transport file. Ở từng clone, chạy nguyên văn dòng 102–106 bằng Bash, dòng 112–119 bằng `python3 -B`, rồi dùng `cmp` so với dòng 125.

Cả hai tạo cùng G `7b4479fd43d235614f28aa6a3c14d1b2d49c0701`. `git merge-base G T` trả B. `git diff --numstat B G` trả `1 0 .claude/dev/ci_dang_ky_test.py`.

| Trạng thái | Kết quả so dòng |
|---|---|
| B đúng, có G | Khớp, rc 0 |
| a4 đúng, có G | Khớp, rc 0 |
| Thiếu G ở cả hai clone | Khác, có `OSError` và `KHONG DO DUOC` |
| B dùng chính B làm gốc | Khác, WP1460 bị bỏ qua |
| Checkout cũ `5ffa0ac99a422550e68fe8f741a25913b918bb5d` | **Khớp, rc 0** |
| Không đặt worker, mặc định N=1 | **Khớp, rc 0** |
| Worker N=4 | **Khớp, rc 0** |
| Đặt biến mảnh như CI thật | **Khớp, rc 0** |

Checkout cũ là commit thực có trong lịch sử, tương ứng lượt `52035540931`. Trên checkout này, `kiem()` trả `([], 44, 44)`, `MOI` có 29 bộ và phép kiểm nhóm vẫn cho đúng dòng 125.

`git diff --numstat 5ffa0ac 9446129 -- ops/don_rac.py ops/don_rac_test.py` cho `+13/-12` và `+129/-1`. Đối chiếu hai log thật cho thấy khác biệt mà marker A1 không biểu diễn.

| Bằng chứng | `52035540931` | a4 |
|---|---:|---:|
| Ca `don_rac_test.py` | 75/75 | 76/76 |
| Đột biến của bộ này | 147/147 | 184/184 |
| Marker registry | ĐẠT rc=0 | ĐẠT rc=0 |

Toàn bộ 29 dòng `CI_DANG_KY <bộ>:` của hai log trùng nhau. `bang_chung_xanh` nhận cả hai khối kết quả của `don_rac_test.py`.

Hai log lịch sử có vector chế độ khác nhau. Phép đối chiếu này chứng minh giới hạn của marker, chưa chứng minh cả cặp lịch sử đạt A1.

#### Phép đo 2 — Đúng checkout, đúng N, vẫn sai khối lượng

Đây là phản chứng quyết định.

`.claude/dev/doc_receipt_thu_hoi_test.py:584,1640–1656,1877,1896` đã có sẵn chế độ con nhẹ dùng trong ca E2E. Chế độ này thu hẹp mỗi bảng đột biến còn một dòng và bỏ ca E2E lồng.

Tôi dùng đúng hai biến của chế độ con hiện có, `DRTH_KHONG_E2E=1` và `DRTH_E2E_NHE=1`. Trên B và a4, chạy đoạn kiểm nhóm nguyên văn, sau đó gọi `chay_moi` chỉ với bộ `doc_receipt_thu_hoi_test.py`, dùng `_chay_that`, `ke_hoach` và `doc_so_worker` thật. Không tạo mã đột biến mới.

| Quan sát | B nhắm đích | a4 nhắm đích | Log a4 đầy đủ |
|---|---:|---:|---:|
| So dòng kiểm nhóm | rc 0 | rc 0 | — |
| N | 2 | 2 | 2 |
| Ca | 295/295 | 295/295 | 296/296 |
| Đột biến | **2/2** | **2/2** | **344/344** |
| `che_do` | `day_du` | `day_du` | `day_du` |
| Marker registry | ĐẠT rc=0 | ĐẠT rc=0 | ĐẠT rc=0 |
| Thời gian bộ | 15,068 s | 15,142 s | 148,114 s |

Hai lệnh Python nhắm đích đều rc 0.

Nguyên nhân nằm tại `.claude/dev/ci_dang_ky_test.py:839–842,1343–1346,1392,1426–1435`. Bộ này nằm ngoài `NHE`, nên `env_theo_che_do` trả `{}` và hai biến nội bộ được kế thừa. Registry ghi `day_du` theo kế hoạch, còn regex tại dòng 58 nhận mọi tổng dương tự khớp.

A1 chỉ đối chiếu tên ca của `phan_chung()`, marker cấp bộ và trường chế độ. Cả ba đều không phân biệt được trường hợp này. Dù hai phía cùng chạy nhẹ, mẫu vẫn sai khối lượng. Khi chỉ một phía chạy nhẹ, phép so tốc độ còn có thể bị lệch.

Đây là trạng thái có thật trong mã nền. Tôi chưa chạy A5 trọn và không kết luận rằng log a4 được cung cấp từng mắc lỗi này.

**Đề nghị sửa chung**

- Khóa `HEAD` và tree của từng lượt vào đúng B hoặc T, kiểm checkout sạch và xác minh G đúng nội dung đã định.
- Kiểm giá trị worker thực, trạng thái mảnh và gom, đối chiếu `N` trong JSON sau chạy.
- Quy định môi trường đo sạch đối với các biến điều khiển nội bộ của bộ test, rà cả nhóm biến chọn mã nguồn, chọn ca và chế độ nhẹ.
- Đối chiếu marker nghiệp vụ có số ca và số đột biến của các bộ, với ngoại lệ hợp lệ được định nghĩa trước. Dùng chính chế độ con E2E vừa đo làm đối chứng âm.

Các phép kiểm nghiệm thu này có thể thực hiện bằng lệnh ngoài checkout, giữ nguyên write set một tệp.

### G07 · P3 · `nested-process-cleanup`

**Vị trí** — `ops/specs/wp1963-r3.md:44,138–141,225,233`.

`rg -n 'BIEN_MOC|start_new_session|_pid_song|_chay_co_lap' .claude/dev/ci_dang_ky_test.py` trả rc 0.

- Dòng 1323–1335 tìm tiến trình theo nhóm hoặc dấu môi trường.
- Dòng 1343–1352 tạo dấu ngẫu nhiên và session mới.
- Dòng 4466–4490 và 4689 có lời gọi cách ly lồng trong phản chứng.

Phép đo bổ sung bằng `python3 -B`, gọi `_chay_co_lap` hai tầng chỉ để quan sát định danh, trả rc 0 ở cả hai tầng.

```text
same group False
same tag False
same tmp False
```

Khi tầng ngoài bị dừng, hai dấu nhận dạng của nó không bảo đảm tìm lại hết hậu duệ tầng trong. Chưa đo sự cố dừng giữa chừng và chưa thấy bằng chứng sự cố này trong a4.

Đặc tả đã khai giới hạn chính xác. Giữ P3 theo yêu cầu của lượt review.

**Đề nghị sửa** — Bổ sung phép kiểm thu hồi hai tầng, có tiến trình bên cạnh làm đối chứng. Nếu giữ giới hạn, xử lý P3 theo ADR-0060 M1 và trạng thái chuyển tiếp ADR-0067 trước merge.

### G09 · P2 · `ruff-evidence-scope`

**Vị trí** — `ops/specs/wp1963-r3.md:191,196,200`.

Dòng 200 khẳng định `ruff check --select F` không cảnh báo. Lệnh nguyên văn ở gốc bản thử cho kết quả khác.

Tôi đặt Ruff 0.17.8 lên đầu `PATH` như A5 yêu cầu, tắt cache bằng `RUFF_NO_CACHE=true`, rồi đo độc lập trên B và a4.

| Lệnh | B | a4 |
|---|---:|---:|
| `python3 -m ruff check --select F` | rc 1, 10.260 lỗi | rc 1, 10.260 lỗi |
| `ruff check --select F` | Cùng đầu ra với lệnh module qua phép so | rc 1, 10.260 lỗi |
| `ruff check --select F .claude/dev/ci_dang_ky_test.py` | rc 0 | rc 0 |

`cmp` trên đầu ra kiểm toàn kho của B và a4 trả rc 0. SHA-256 của đầu ra là `8cdfb9119de509e011124f22637a06c741e1aa92f7d16461d06392f5a9dc0cd3`.

Trong môi trường review ban đầu, `ruff` trên `PATH` là 0.16.9, còn `python3 -m ruff` là 0.17.8. Bản 0.16.9 báo 10.262 lỗi trên a4.

A6 dùng tiêu chí **không thêm cảnh báo**, và bản thử đạt tiêu chí delta này. Lời khai không cảnh báo ở dòng 200 sai với phạm vi lệnh đã in. PROTOCOL §8.2 yêu cầu ghi đúng command, scope, phiên bản và rc của bare lint.

**Đề nghị sửa** — Ghi đầy đủ đường dẫn tệp trong lời khai lint sạch. Nếu giữ lệnh quét toàn kho ở A6, ghi riêng rc nền, rc bản thử và delta bằng 0. Tách kết quả `loi_ruff_ci()` khỏi lint.

## 3. Bảng lớp

L1 là `21261f41fd0bdba42c2f30c78d9b36ba97239be2`. L2 là `b166ef4497b2f43acaa7404729b58b3b62983035`. L3 là SHA review hiện tại.

| `class_slug` | ID lượt này | Mức mở | Nguồn | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---|
| `sample-group-classification` | G01 | P2 | r1, L1, L2, L3 | Khóa checkout, môi trường và khối lượng thực. Đối chứng thiếu G, checkout cũ, sai N và chế độ con nhẹ. |
| `nested-process-cleanup` | G07 | P3 | L1, L2, L3 | Đo thu hồi hai tầng và bảo toàn tiến trình bên cạnh. |
| `packet-mission-issue-type` | — | Đóng | L2, L3 | Đọc kiểu YAML và đối chiếu §3.2. Đã xác nhận số nguyên 1963. |
| `ruff-evidence-scope` | G09 | P2 | L3 | Ghi đúng phạm vi, phiên bản, rc và delta. Chạy lại cả lệnh toàn kho và một tệp. |

**4 lớp trong bảng lượt này, 3 lớp mở, 3 finding mở.** G09 là lớp mới. G01 có nhiều biểu hiện cùng nguyên nhân nên giữ chung một slug.

Đã rà lại năm lớp đóng ở L2. Không có bằng chứng cần tái mở G02–G06 trong phạm vi đã đo.

Theo ADR-0069 Q4, G01 đã xuất hiện ba lần trong chuỗi có bản ghi, bốn lần nếu cộng lịch sử r1 theo dòng 215. G07 xuất hiện lần thứ ba. Cả hai cần mục sổ `xet_lai_cach_lam` mới neo lượt này. Comment `8114318829` của lượt trước không thay được mục sổ mới.

## 4. Kết quả kiểm độc lập

### Số đo

`python3 -B ops/specs/wp1963/do/uoc_luong.py` trả rc 0. Băm script và JSON khớp đặc tả. Tôi trích lại các trường từ bảy log gốc, cả bảy bản ghi khớp.

| Run | Trước bộ đầu | Chuỗi bộ | Cộng | Cận giảm | Chiếm suất |
|---|---:|---:|---:|---:|---:|
| 51927446990 | 18,6 | 21,2 | 39,8 | 18,6 | 9,3 |
| 51931139992 | 19,8 | 22,9 | 42,7 | 19,8 | 10,0 |
| 51935722430 | 22,1 | 34,7 | 56,8 | 22,1 | 10,6 |
| 52013394838 | 30,3 | 40,8 | 71,1 | 30,3 | 14,9 |
| 52035467304 | 18,4 | 27,2 | 45,6 | 18,4 | 9,5 |
| 52035540931 | 37,0 | 73,9 | 110,8 | 37,0 | 18,6 |
| 52046080900 | 21,8 | 32,4 | 54,2 | 21,8 | 10,9 |

Đơn vị phút. Trung vị tính lại từ mốc thời gian gốc là 21,7742 phút. Hai khoảng làm tròn 9–19 và 18–37 đúng theo mô phỏng.

Năm PR, hai push, N=2, bốn CPU logic. Năm lượt có 2276 tên ca, hai lượt có 2277. Hiệu tập tên đúng một ca `wp1460-hop-dong-lenh-kiem-dot-bien`.

### Bản thử và A2–A4

| Phép đo | Kết quả |
|---|---|
| `git -C a4 diff --numstat 9446129 HEAD` | Một tệp, +167/-9 |
| `git diff --check 9446129 HEAD` trên a4 | rc 0 |
| `ca_wp1963` | 24/24 đạt |
| `dot_bien_wp1963` | Nền xanh, 15/15 đúng tập |
| Đối chiếu riêng cột ca đích của A3 | Khớp 15/15 |
| Thời gian hai hàm | 6,069 giây |
| Mười tổ hợp CLI thật | Đều rc 2, không in tổng hoặc phản chứng |
| Tập tên mới độc lập | 44 tên, khớp hoàn toàn log a4 |
| `loi_ruff_ci()` | 3 chốt, 0 lỗi ở B và a4 |
| `loi_workflow_dot_bien_du()` | `[]` ở B và a4 |
| `bam_gate_registry()` | Khớp ghim ở B và a4 |
| `c80`, `a130`, `k01`, `k02`, `k03` | 5/5 trên mỗi cây, rc 0 |

Log a4 có sẵn xác nhận rc 0, cả lượt 2265 giây, phản chứng 1256,048 giây, chuỗi bộ 2264,696 giây. Hai phía bắt đầu cách nhau 4 mili giây. Đủ 29 bộ rc 0 và 2321 tên ca duy nhất.

RAM cao nhất trong 453 mẫu là 4768 MiB, khoảng 4,7 GiB. Không mẫu nào ghi nhận swap.

### Cơ chế và audit

- **Trạng thái ghi.** Rà registry và 29 bộ chưa phát hiện đường ghi chung trực tiếp giữa phản chứng và các bộ vào checkout, Git index, HOME hoặc cổng cố định. Các HTTP server tìm thấy dùng cổng 0. Fixture Git của phản chứng dựng trong thư mục tạm. `os.environ`, `DA_NOI`, `stdout` và `_NHO_1460` được tách theo tiến trình. `nap_ban_sao` chia sẻ cache trong cùng tiến trình.
- **Thời gian.** Các ca tại `ci_dang_ky_test.py:4455–4490`, `doc_receipt_thu_hoi_test.py:1210–1230` và `launcher_agy_api_test.py:187–197` có ngưỡng phụ thuộc tải. Chưa đo đủ số lượt để kết luận hết chập chờn.
- **Bộ nhận.** Phát lại phần phản chứng của bảy log lịch sử qua `nhan_phan_chung` đều được nhận. Log a2 bị từ chối vì thiếu 36 dòng ca. Log a4 được nhận. Giới hạn tự nhất quán đã khai tại dòng 234 là chính xác.
- **Bên đọc log.** `ops/danh_gia_gate.py:41,94–100` nhận a4 và bác a2. `ops/ci_provenance.py:185–190,363–384` đọc `MOI` và `bang_chung_xanh`. `ops/specs/wp1434-r3/do/thu_thap.py:226–258` đọc bản ghi thời gian. Chưa phát hiện consumer hoạt động bắt buộc thứ tự phản chứng cũ.
- **Băm.** Registry ghi băm động của chính tệp tại dòng 1846 và tính lại tại dòng 2780. Chưa phát hiện chốt ghim toàn tệp cần sửa ngoài write set.
- **Audit tuần.** Job `dot-bien-du` có hạn 150 phút. `ke_hoach(None, manh=BO_MANH)` cho nhẹ, đủ, đủ, đủ. Hợp đồng tám mảnh và gom vẫn khớp. Hạn 5400 giây của phản chứng con có thể trở thành điểm dừng mới khi tải cao. Chưa có bằng chứng audit trọn để định lượng rủi ro đó.

### Phạm vi và quản trị

- **r1 → r3.** Băm r1 khớp. Đối chiếu 68 dòng r1 với bảng thay đổi r3 cho thấy các thay đổi chính về kích hoạt CI, số suất, cô lập, thu hồi, thứ tự, môi trường và cỡ mẫu đã được công bố. G01 vẫn còn ở nghĩa vụ chứng minh khối lượng tương đương.
- **B.** Bốn đường dẫn bảo vệ không đổi giữa mốc soạn và SHA review. Điều kiện này chưa đủ xác minh khối lượng thực theo G01. Chưa xác minh master và CI tại thời điểm cấp lease.
- **E5.** Phân loại thận trọng phù hợp ADR-0067. Vẫn cần chủ kho duyệt băm, cấp lease, audit và duyệt merge neo SHA theo thẩm quyền áp dụng.
- **Windows.** `required` theo M3 bước 2 vì chạm `.claude/dev/**`. `doc_so_worker(..., 'nt')` trả 1. Phải có hai lượt B/T trên Windows thật theo M3, danh sách ID và kết quả từng ca, cộng Windows CI.
- **`full_mutant_audit`.** `required` theo M9. Cần bằng chứng trên đúng T hoặc lời miễn hợp lệ ghi riêng.
- **Kích thước.** Bản thử dưới cả trần sensitive cũ và mới. Hai OID ADR-0053 và ADR-0055 đều qua phép kiểm tồn tại, vắng ở cha thứ nhất và thuộc first-parent của `origin/master` cục bộ. Chưa xác minh điều kiện ref vừa fetch.
- **Lịch sử.** `packet_loop.py kiem-verdict` trên `dac_ta-2.json` với tiền nhiệm `dac_ta-1.json` trả rc 0. R3 đã dùng một lượt review đặc tả của revision này. Nếu cần revision thứ tư, áp điều kiện thu hẹp hoặc tách của ADR-0069 Q3.

## 5. Trạng thái bằng chứng

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Băm, bảy số đo, đối chiếu log gốc, chuỗi verdict, 24 ca, 15 đột biến, 10 CLI, năm ca consumer, ghim workflow, Ruff một tệp và delta toàn kho |
| `failed` | Khả năng phân biệt khối lượng thực của A1/A5, lời khai Ruff toàn kho không cảnh báo |
| `skipped` | Không ghi nhận trong các phép thử nhắm đích đã gọi |
| `not_run` | Trọn `phan_chung()`, trọn `--chay`, selftest, doctrine-scan, A5, Windows thật, CI và audit trọn |
| `not_measured` | Authority trực tuyến, B khi cấp lease, CPU toàn cây, độ ổn định dưới tải và thu hồi đầy đủ qua hai tầng |

Không sửa checkout, không commit, không gọi mạng. HEAD, tree, băm index và băm đặc tả giữ nguyên. `git diff` và `git diff --cached` đều rc 0. Không quan sát thấy tệp untracked hoặc ignored mới.

**Chưa đủ điều kiện đóng băng r3.** Hai điểm chặn là G01 và G09.

KET_LUAN: changes_requested

# wp2250 · Review mã lượt 5

**Không phát hiện lỗi phát sinh khi ghép bản vá K2 với wp2192 và wp2175.** Không có finding mới. Còn 0 P0, 0 P1, 0 P2 và 7 P3 từ lượt 4. Phạm vi chỉ gồm ảnh hưởng của đổi base tới bản vá đã review.

## ĐỊNH DANH ĐÃ KIỂM

| Mốc | Kết quả |
|---|---|
| Kho và nhánh | `ducthangho/tra-luat` · `agent/wp2250-r1-g1-google_antigravity` |
| HEAD và reviewed_sha | `28ea453a0d97623a89c832efba3ff467c93ccd8a` |
| Tree | `7e94c672b374c175ebc79447da73be40eb799ff7` |
| Cha duy nhất, base và start_from_sha của lease | `348a37d0b7e7f96db4254baa15b71e022d976170` |
| Base review ban đầu | `af10b8cc5de743a3cf2b470a6de3b00ddf4a711d` |
| Ứng viên lượt 4 | `86267affe370a9469a57d8204a7d7e24e35cc6cb` |
| Đặc tả | [ops/specs/wp2250.md r3](https://github.com/ducthangho/tra-luat/blob/44302cdc3f86ad7d286f0924f3d05ab08b492c6d/ops/specs/wp2250.md) · `ops/wp2250-spec-r1` · blob `f06898d4b64028cadcc104673910b0c65eeab665` |
| SHA-256 đặc tả | `8379f0cf9565e21d33e9be154655e3ff344a6f0c16cdaa461a0930b9e24f0420` · trùng blob tại `../sp2232`, bản `../rv5-ho-so/wp2250.md`, quyết định đóng băng và lease |
| Lease | [wp2250-r1-g1-google_antigravity](https://github.com/ducthangho/tra-luat/blob/9a81ba00e0b14299ada9058b88b18d47678a4529/ops/leases/wp2250-r1-g1-google_antigravity.yaml) · blob `7182f0a468380746b7918d67ebc3ba7ba5cd1d1a` · trường revision 3, generation 1 · hiệu lực từ 07:32:44Z ngày 01-01 đến 07:32:44Z ngày 02-01-2027 |
| Reviewer | `openai_codex / openai / codex_cli / machine` · run `3826c1d6698f4f09812bd99d25663f76` · sandbox `workspace-write`, giữ checkout chỉ đọc |
| Executor theo lease | `google_antigravity / gemini / antigravity / machine/local` · bước 0 trên ASUS theo chỉ thị. Chưa có bằng chứng runtime độc lập về model và session của Executor. |

Đã đọc [khối thí điểm](https://github.com/ducthangho/tra-luat/issues/2250#issuecomment-8274311943), [quyết định r3](https://github.com/ducthangho/tra-luat/issues/2250#issuecomment-8275988053) và [bản chiếu lease](https://github.com/ducthangho/tra-luat/issues/2250#issuecomment-8276251225). Quyết định r3 và lease xác nhận băm sau khi soạn bản `proposed`. Lượt 5 theo chỉ thị `prompt.snapshot` băm `e296503965be0e9f99eb7a06bd9883e5893c9d3fec7d08a981f23ff3964d3c24` khớp run và checkpoint. `ops/lease_publish.py:125–127` chấp nhận cách ghi cũ `machine/local` của Codex CLI. Run thực tế ghi `machine`.

Classifier và lease cùng là `sensitive`. Diff khớp effective write set và băm của lease, gồm `.claude/dev/packet_loop.py` +52/−16 và `.claude/dev/packet_loop_test.py` +390/−9. Theo ADR-0060 M3, bước 1 không khớp làn lưu trữ, bước 2 khớp cả hai đường dẫn `.claude/dev/**`, dừng ở **required**. Hàm phân loại cho cùng kết quả. M9 áp dụng. Miễn đo theo chỉ thị được ghi riêng bên dưới.

## ĐỐI CHIẾU LƯỢT TRƯỚC

[Review lượt 4](https://github.com/ducthangho/tra-luat/issues/2250#issuecomment-8274997469) và `/tmp/wp2250-m4/ma-4.json` cùng neo `86267af`. SHA-256 JSON là `d9b1d7b51767e9af3e501053278b6b3855728e3af04dcd802bda04a21b6f0832`. Các JSON lượt 1–4 trùng byte với hồ sơ trong commit đặc tả. `combined.patch` và `registry.log` cho thấy các hàm, ca K2 liên quan vẫn giữ nguyên. Theo phạm vi lượt 5, giữ từng P3 của [#2201](https://github.com/ducthangho/tra-luat/issues/2201), không đo lại phản chứng cũ.

| ID | Nhãn | Mức | Phần còn thiếu |
|---|---|---|---|
| F14 | CHƯA VÁ | P3 | Đảo thứ tự các run khi chọn B |
| F18 | CHƯA VÁ | P3 | Đối chứng rc riêng cho rev-parse, ls-remote, cat-file |
| F19 | CHƯA VÁ | P3 | Đúng biên hết hạn và giá trị timeout |
| F20 | CHƯA VÁ | P3 | Bỏ riêng từng loại ngoại lệ trong _git_do |
| F21 | CHƯA VÁ | P3 | Bản ghi thừa hoặc trường thừa của header ls-tree tại tip |
| F22 | CHƯA VÁ | P3 | Ref, OID, rc và hướng dẫn trong thông báo chặn |
| F23 | CHƯA VÁ | P3 | Biên GIT_PREFIX và hai tên biến có chỉ số rỗng |

## FINDINGS

**Không có F24.** Không phát hiện cho qua sai, chặn oan, trả sai hoặc ca xanh giả do ghép mã.

- **Bản vá và thay đổi giữa hai base.** Patch-id K2 ở cả hai base là `dc15fbc800c054c9f567f5b445fc5419f1cf5f96`. Hai diff giữa các base và giữa các ứng viên trong `.claude/dev/` cùng patch-id `9d785a921eaae961522957a96b4e298801b1ddf9`. Chỉ có #2253 (`4a92bff`) và #2237 (`348a37d`) trên first-parent ở phạm vi ấy. Cả hai cặp diff trùng cả khoảng trắng sau khi loại OID trên dòng index và vị trí bắt đầu hunk. Áp bản vá r4 lên base lease và áp thay đổi hai PR lên r4 trong hai bản sao riêng đều khớp từng byte với HEAD ở bốn tệp đổi và `packet_loop_test_manh.py`.
- **K2 và comment.** `packet_loop.py:3308–3339,4295–4312,4349–4354` đọc danh sách miễn riêng, chạy K2 với ngữ cảnh PR và B của run được chọn, quyết định chạy K2b từ kết quả thô rồi mới áp miễn. Trong 40 lần gọi CLI, miễn riêng K2 vẫn chặn K2b khi workflow sai. Miễn riêng K2b vẫn chặn K2. Miễn đủ hai mốc có hiệu lực theo cả hai thứ tự. Lý do mâu thuẫn bị từ chối.
- **Fixture và parser.** `packet_loop_test.py:9383–9466,22983–22989,23121–23128` giữ đường không cờ và một cờ. Với H sửa workflow, 22 lần thử bổ sung qua `_p2192_km` và `_c1106` kiểm comment gộp, tách, cả sáu hoán vị và bỏ từng miễn K5/K6/K7. Khi master đổi workflow, cả sáu hoán vị vẫn trả 12 thiếu K2. Khi master giữ nguyên, cả sáu trả 0.
- **Sổ ca và đột biến.** Sổ gốc có 2.145 tên ca riêng và 2.489 khóa đột biến. Linux chọn 2.144 ca trước khi chia mảnh. Hai nhóm thêm 15 và 10 ca, 62 và 8 đột biến, không trùng khóa. Hai khóa `k2g2156_bo_rev_list_wf` và `k2g2156_bo_full_history` đã được bỏ từ r4. Không có khóa cũ nào bị cả hai bên cùng sửa. 105 đột biến tập trung cùng `m1174_legacy_env_isolation` và `mc_tac_gia_bo` đều đăng ký một lần, mỗi mỏ neo xuất hiện đúng một lần. Mọi khóa giữ lại có số lần khớp neo như bên nguồn.
- **Chấm đột biến.** Bốn băm trong `case_cham2181_khoa` khớp theo AST. `_legacy_main` khớp base lease. `tt_manh.py` liệt kê ba đối chứng nhưng bỏ tên đối chứng thứ tư của mỗi `m2192_*` trong dòng `KE_DOI_CHUNG`. Kết quả chấm ở `packet_loop_test.py:12918–12922,24013` có đủ bốn. Tự ghi kết quả của cả tám đột biến và bỏ từng đối chứng bổ sung khỏi bản sao kết quả đều làm bộ chấm báo thiếu. Giới hạn này chỉ ảnh hưởng bản kê ngoài checkout. Hàm `ky_ban_ghi_luot` mà hai tệp nhập từ launcher giữ nguyên qua #2237.

## BẢNG LỚP

Nguồn là các finding P3 ở lượt 3 (`4648541b219d23489a32a2cb1d2ee0adbf58b51a`) và lượt 4 nêu trên. F14 đã có từ lượt 2. Còn 3 lớp với 7 biểu hiện. Không có lớp mới hoặc tái mở.

| class_slug | Finding | Cao nhất còn mở | Hướng xử lý và cách kiểm đóng lớp ở #2201 |
|---|---|---|---|
| `doi-chung-va-do-phu-r1` | F14, F19, F20, F21, F23 | P3 | Đổi từng đầu vào trong ca chọn run, thời gian, ngoại lệ, ls-tree và môi trường. Dùng đồng hồ cố định, đòi đúng ca đích đỏ và đối chứng xanh để tách nguyên nhân. |
| `k2-phan-loai-loi-git` | F18 | P3 | Đổi riêng rc trong `_k2b_loi_va_argv`, giữ stdout và kiểm lệnh cuối để lỗi dữ liệu không che sai phân loại. |
| `dieu-kien-va-dau-ra-ca-comment` | F22 | P3 | Kiểm từng trường ref, OID, rc và chỉ dẫn trên nhánh tương ứng. Đòi bắt hoán đổi trường mà vẫn cho phép sửa câu chữ. |

Tỷ lệ đóng lớp 3→4 là 1/4, 4→5 là 0/3. Lượt 5 chỉ xác minh ghép mã. Hai tỷ lệ liên tiếp dưới 50% chạm ngưỡng dừng theo ADR-0069 Q4.4 nếu áp nguyên quy tắc chung. [Quyết định thí điểm](https://github.com/ducthangho/tra-luat/issues/2250#issuecomment-8274311943) giữ công việc trong #2250 và không mở packet kế nhiệm. Báo điều phối mốc này riêng. Đã dùng 5/5 lời gọi Codex review mã, không mở thêm vòng hoặc tự quyết định merge.

## TỰ ĐO

Linux x86_64, Python 3.13.18, Git 2.43.0, core.abbrev 7, Ruff 0.17.8. Lệnh chạy ở gốc checkout, trừ khi ghi khác. `D=/tmp/wp2250-m5`, `S=/tmp/claude-0/s/434947052215/scratchpad/sp2232`, `GIT_OPTIONAL_LOCKS=0`, `PYTHONDONTWRITEBYTECODE=1`, `TMPDIR=$D/tmp`, `RUFF_CACHE_DIR=$D/ruff-cache`. Các kho thử chỉ dùng remote trên đĩa.

| Lệnh | rc | Kết quả và log trong D |
|---|---|---|
| `python3 "$D/check.py"`, `git diff 348a37d HEAD \| git patch-id --stable`, `git diff --check 348a37d HEAD` | 0 từng lệnh | `preflight.log`, `m4.patch`, `m5.patch`, `drift.patch`, `combined.patch`. Kiểm ancestry, bốn tệp canh base và hai chiều áp bản vá. |
| `python3 "$S/ops/specs/wp2250/tt_manh.py" k2g2156_ k2g2210_ wp2192_ < /dev/null` | 0 | `focus.log` lúc 09:21:46Z ghi `TT_MANH: rc=0 ca=47 dot_bien=105 luot=105`. 107 lượt ca đích đỏ, 323 lượt đối chứng xanh. |
| `python3 -B "$D/interact.py"` và `python3 -B "$D/fixture.py"` | 0, 0 | `interact.log` 40/40 và `fixture.log` 22/22 đúng rc cùng tập mốc. |
| `python3 -B "$D/registry.py"` và `python3 -B "$D/trace.py"` | 0, 0 | `registry.log`, `trace.log`. 7/7 ca bổ sung đạt, chấm lại 2 đột biến K2 và 8 của wp2192. N2 với ca HEAD trên nền trả AssertionError đúng rc 12 và thông báo `tệp workflow đã đổi trên master`, trên HEAD đạt. |
| `python3 -m ruff check --select F --output-format concise .claude/dev/packet_loop.py .claude/dev/packet_loop_test.py` tại bản sao base và HEAD | 1, 1 | `ruff-base.log`, `ruff-head.log`. Cùng 3 F841 ở tệp chính, 8 F401, 2 F541, 3 F811 ở tệp test. |
| `python3 "$D/ruff_delta.py"` và `python3 -B -c 'import runpy,sys; e,n=runpy.run_path(".claude/dev/ci_dang_ky_test.py")["loi_ruff_ci"]();print("RUFF_CONTRACT",n,e);sys.exit(bool(e) or not n)'` | 0, 0 | `ruff-delta.log` không thêm hay mất lỗi theo tệp, cột, mã, thông báo và nội dung dòng. `contract.log` ghi `RUFF_CONTRACT 3 []`. |
| `python3 -B "$D/verify.py"`, `python3 -B "$D/verdict.py"` | 0, 0 | `verify.log`, `verdict.log`. Đối chiếu tập ca, đột biến, đối chứng, lịch sử và SHA. |
| `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2250-m5/ma-5.json --truoc /tmp/wp2250-m4/ma-4.json` | 0 | `kiem-verdict.log` ghi `kiem-verdict HỢP LỆ: wp2250 ma-5 ket_luan=approve`. |
| `python3 "$D/snap.py" "$D/before"`, tương tự với `after`, rồi `cmp "$D/before" "$D/after"` | 0 từng lệnh | `snap.before`, `snap.after`. Cùng SHA-256 `788e58a61e1ffd0363f6c60defa1c1445117995e9977e2cf8e18c7d81b556770` cho hai cây gộp. |

- **passed** — định danh, ghép lại, bộ tập trung, N2, N3 delta, N4, kiểm pin/probe, 62 lượt CLI, sổ ca, BAM, đối chứng, verdict và snapshot. N1 có 22 + 15 + 10 ca và 35 + 62 + 8 đột biến. Con số 97 trong mô tả N1 ứng với riêng K2.
- **failed** — bare Ruff trả 1 cả hai bên. Hai lần đầu chạy phép kiểm phụ của reviewer cũng trả 1 do giả định sai rằng r4 giữ mọi khóa cũ và do dùng `splitlines()` làm lệch vị trí dòng AST. Đã sửa phép đo trong scratch, dùng danh sách xóa thực tế và `ast.get_source_segment`, rồi chạy lại đạt. Xem `registry-initial.log` và `registry-lines.log`.
- **skipped** — 0 ca trong bộ tập trung.
- **not_run** — miễn CI Windows, đo Windows, full mutant audit và full selftest trong lượt này. Không chạy CI thật hoặc N5 trên PR. Các phép thử CLI đều dùng fixture.
- **not_measured** — model và effort thực phục vụ theo launcher là `KHONG_DO_DUOC` khi đang chạy. Chưa có rc terminal và băm stdout cuối của launcher, xác nhận runtime Executor hoặc số giờ chờ giữa các phiên. Snapshot bao gồm HEAD, tree, diff, index, tracked, untracked, ignored và nội dung tệp của cả `rvm1` và `sp2232`. So hai mốc chỉ xác nhận không có thay đổi quan sát được giữa hai bản chụp.

## VERDICT

**Approve review mã lượt 5** trên `28ea453a0d97623a89c832efba3ff467c93ccd8a` cho phạm vi ghép mã. Tệp `/tmp/wp2250-m5/ma-5.json` có SHA-256 `2aeff98ed07fef53c6e5c1a658da076e96c456932f75367bdc264c8531d0fe62`.

CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu xử lý 7 P3 theo M1 trên đúng SHA, bằng chứng cổng trước push, CI và N5, receipt xác minh assurance và duyệt merge của chủ kho. Không tự miễn, đăng GitHub, push hay merge.

KET_LUAN: approve

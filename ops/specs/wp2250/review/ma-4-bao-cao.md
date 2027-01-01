# Review mã wp2250 · lượt 4 · phạm vi hẹp

**F17 đã vá thật.** Không phát hiện lỗi mới trong r3 → r4 và các điểm tương tác được giao. Còn 0 P0, 0 P1, 0 P2 và 7 P3. Khi workflow đổi, r3 và r4 đều trả 12 nhưng chỉ r4 chỉ ra đúng commit gây chặn trong cả hai trường hợp trùng tên.

## ĐỊNH DANH ĐÃ KIỂM

| Mốc | Kết quả |
|---|---|
| Kho và checkout | `ducthangho/tra-luat` · `m1-k2-base-b` · `/tmp/claude-0/s/434947052215/scratchpad/rvm1` |
| Base nghiệm thu | `af10b8cc5de743a3cf2b470a6de3b00ddf4a711d` |
| Cha r3 | `4648541b219d23489a32a2cb1d2ee0adbf58b51a` |
| HEAD r4 và reviewed_sha | `86267affe370a9469a57d8204a7d7e24e35cc6cb` |
| Tree | `9790ea0d813894b7bcbcc741053246b341bdd53d` |
| Patch-id ổn định từ base | `dc15fbc800c054c9f567f5b445fc5419f1cf5f96` |
| SHA-256 diff từ base | `a9b8f98cfbbfbe37da243ff1aae23e3802cddc0a7bd1fe5fcb034b956d6e3c75` khớp `../m1-r4.patch` |
| SHA-256 diff r3 → r4 | `81f975a87182c9426e75e96065ebbb7c07d3d520f2dc47d24142b53c2a70d1a4` |
| SHA-256 chỉ thị | `b93156b4c375d5560c3c33e1a6c7b4df6478fb269e1c75086a4bd6388935f827` khớp run, checkpoint và bản chỉ thị cục bộ |
| Reviewer độc lập | `openai_codex / codex_cli / machine` · họ `openai` · run `41ed6f16c2e441f29cdc3e977d6e28e8` · sandbox `workspace-write`, checkout được dùng chỉ đọc |

Đọc lại [Issue #2250](https://github.com/ducthangho/tra-luat/issues/2250), [quyết định thí điểm](https://github.com/ducthangho/tra-luat/issues/2250#issuecomment-8274311943) và [bản chiếu lượt 3](https://github.com/ducthangho/tra-luat/issues/2250#issuecomment-8274757448) cùng hồ sơ r3 tại máy. Lượt 4 do chủ kho giao xác minh mã ở SHA cục bộ. r4 là lần sửa ứng viên. Patch-id dùng đối chiếu nội dung. Không có spec_hash hay generation của lease thi công trong bộ chỉ thị này. Không cấp quyền sửa kho, đăng GitHub hay merge. Trailer của HEAD ghi Claude, phiên `session_015Gtxrc81NPbVKkL5rgy99i`. Chưa xác thực runtime Executor bằng receipt độc lập.

Phạm vi đúng hai tệp của Issue. Từ r3, `.claude/dev/packet_loop.py` đổi +3/−2 và `.claude/dev/packet_loop_test.py` đổi +21/−10. Tổng +24/−12. Classifier của `ops/lease_publish.py` trả `sensitive`. ADR-0060 M3 bước 1 không khớp làn lưu trữ. Bước 2 khớp cả hai tệp trong `.claude/dev/**`, dừng ở **required**. Hàm `_phan_loai_windows` cho cùng kết quả. M9 áp dụng.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn `/tmp/wp2250-m3/ma-3.json` có SHA-256 `263dd8eb8dd3078d99735dc77b0596bd8b5807f3a371436b374d940f7ea5ac28`. Tên log dưới đây tính từ `/tmp/wp2250-m4/`. Bảy P3 được đối chiếu theo diff và giữ nguyên theo chỉ thị. Không đo lại các phản chứng P3 cũ.

| ID | Nhãn | Mức | Bằng chứng hoặc phần còn thiếu |
|---|---|---|---|
| F17 | ĐÃ VÁ THẬT | P2 đã đóng | Cả 6 ô trùng tên và 3 đối chứng không trùng đều đúng trên r4. Xem bảng dưới. |
| F14 | CHƯA VÁ | P3 | Chưa đảo thứ tự các run. |
| F18 | CHƯA VÁ | P3 | Chưa bao phủ các dấu rc của ba lệnh Git. |
| F19 | CHƯA VÁ | P3 | Chưa kiểm đủ biên bằng hạn và giá trị timeout. |
| F20 | CHƯA VÁ | P3 | Chưa thử bỏ riêng từng loại ngoại lệ. |
| F21 | CHƯA VÁ | P3 | Chưa chốt số bản ghi và số trường header. |
| F22 | CHƯA VÁ | P3 | Chưa kiểm đủ ref, OID, rc và chỉ dẫn trong thông báo. |
| F23 | CHƯA VÁ | P3 | Chưa chốt biên danh sách biến môi trường. |

**Phản chứng F17.** Bản sao `f17.py` đổi mốc SHA, trỏ vào bản sao HEAD và đòi kết quả đã sửa. Với B = M = `c340116a06ddb0fb27a9a90b90fe79519fcb9cbc` và H = `86e386155bc6c9c82e0fa0f0e3ce39ca11a4c936`, thư mục `<B>..<B>/report.md` được Git theo dõi. Kho sạch. Bỏ dấu phân cách làm Git trả 128 với `both revision and filename`. Có dấu phân cách, Git trả 0 với tập rỗng. CLI r4 trả 0.

| Trạng thái | P ∩ Q | r3 khi trùng P hoặc Q | r4 trùng P | r4 trùng Q | r4 tên thêm .txt |
|---|---|---|---|---|---|
| M = B | ∅ | 12, lỗi tập tương ứng | 0 | 0 | 0 |
| M con B, giữ workflow | {M} | 12, lỗi tập tương ứng | 0 | 0 | 0 |
| M con B, đổi workflow | {M} | 12, lỗi tập tương ứng | 12, đúng M | 12, đúng M | 12, đúng M |

Với P, H chứa `<B>..<M>/report.md`. Với Q, checkout sạch ở con của H chứa `<H>..<M>/report.md`, ref PR vẫn là H. Tên dùng OID đầy đủ. `ranges/results.jsonl` khớp dữ liệu r3 cho cả 27 lượt CLI trên r3, r4 và đối chứng `separated` từ lượt 3. Khi M = `df842b2886862a88bdb4f419598326cfb44b6e52`, r4 nêu đúng workflow, M, B, H và nhánh, không báo `KHÔNG ĐO ĐƯỢC`. `range_check.log` xác nhận cả gốc checkout lẫn `docs/`.

## FINDINGS

Không có finding mới từ F24. Không mở lại các phần đã xét ở lượt 1–3.

- **Spec.** `packet_loop.py:3293–3305` có đúng hai lời gọi `tap`. P truyền `rev-list --ancestry-path B..M --`, Q truyền `rev-list H..M --`. Không có đường dẫn sau dấu phân cách. `argv.jsonl` xác nhận các lệnh giữ đúng thư mục, thứ tự và `sach=True`. Có 8 lời gọi khi giao rỗng, 9 khi cần so M với B.
- **Standards/Security.** `packet_loop_test.py:23447–23462,23549,23558–23596` có kỳ vọng argv khớp Git thật. Hai thư mục được theo dõi trên checkout sạch. Bỏ riêng dấu của P hay Q làm đúng nhánh `trung_p` hoặc `trung_q` đỏ cùng ca argv. Cả bốn bản thử đặt dấu trước khoảng hoặc thêm đường dẫn sau dấu đều bị ca argv bắt. Tất cả 16 đột biến chạm hai dòng gọi có mỏ neo duy nhất. Tám đột biến Q cập nhật giữ nguyên tác động và ca đích của r3. Từng ca đích đỏ do sai quyết định, ca trùng tên vẫn xanh. Không thấy ca báo xanh giả trong phạm vi được giao.

## BẢNG LỚP

Nguồn của cả bốn lớp là r3 trên SHA cha trong bảng định danh. Tỷ lệ đóng r3 → r4 là 1/4 = 25%. Còn 3 lớp, 7 biểu hiện P3. Không có lớp mới hay tái mở. Giữ lịch sử review mã riêng của #2250 theo quyết định thí điểm, không cộng lần lặp từ #2243. Không mở thêm vòng vá.

| class_slug | ID | Mức mở cao nhất | Hướng chung, phép kiểm đóng lớp và rủi ro |
|---|---|---|---|
| `k2-phan-cach-revision-duong-dan` | F17 | Đóng | Kết thúc cả hai khoảng bằng `--`. Giữ tập commit và chẩn đoán đúng khi trùng tên. Ca argv bắt cả việc vô tình lọc đường dẫn. |
| `doi-chung-va-do-phu-r1` | F14, F19, F20, F21, F23 | P3 | Trong các ca chọn run, môi trường và argv, đổi từng điều kiện. Giữ ánh xạ run khi đảo, dùng giờ cố định, thử từng ngoại lệ, thêm bản ghi hoặc trường thừa và tên biến sát biên. Đòi bắt từng đột biến r3, tránh làm sai nhiều đầu vào cùng lúc. |
| `k2-phan-loai-loi-git` | F18 | P3 | Tại `_k2b_loi_va_argv`, đổi rc riêng cho rev-parse, ls-remote, cat-file. Giữ stdout và kiểm lệnh cuối để lỗi dữ liệu không che sai phân loại. |
| `dieu-kien-va-dau-ra-ca-comment` | F22 | P3 | Tại ca kích hoạt từng nhánh chặn, kiểm đúng ref, OID, rc và ý hướng dẫn. Bắt hoán đổi trường mà vẫn cho phép đổi câu chữ. |

## TỰ ĐO

Linux x86_64, Python 3.13.18, Git 2.43.0, core.abbrev 7, Ruff 0.17.8. Đặt `D=/tmp/wp2250-m4`, `GIT_OPTIONAL_LOCKS=0`, `PYTHONDONTWRITEBYTECODE=1`, `RUFF_CACHE_DIR=$D/ruff-cache`, `TMPDIR=$D/tmp`. Các kho thử dùng remote trên đĩa. Mã thoát dưới đây là của lệnh đo. Bảng trên và log ghi riêng mã thoát bên trong từng thử nghiệm.

| Lệnh | rc | Kết quả |
|---|---|---|
| `python3 -B "$D/preflight.py"`, `git diff af10b8c HEAD` qua `git patch-id --stable`, `git diff --check` từ base và từ r3 tới HEAD | 0 từng lệnh | `preflight.log`, `diff.patch`, `diff4.patch`, hai tệp numstat. Đã kiểm byte của hai tệp so blob. |
| `git archive HEAD .claude/dev` và tương tự với `HEAD^`, giải bằng tar ngoài checkout | 0 từng lệnh | Bản sao r4, r3. Hai tệp base lấy từ `git cat-file blob`. |
| `python3 -B "$D/prepare.py"`, sau đó chạy `python3 -B "$D/<tên>.py"` với f17, ranges, range_check, anchors, controls | 0 từng lệnh | Log cùng tên. 27 CLI trong ranges. Kiểm bổ sung 24 lượt ở mức hàm và 12 CLI trên cùng 6 tình huống. |
| `python3 /tmp/claude-0/s/434947052215/scratchpad/rvm1-tt_manh.py k2g2156_ k2g2210_ < /dev/null` | 0 | `focus.log` ghi `TT_MANH: rc=0 ca=37 dot_bien=97 luot=97` lúc 06:33:00Z. |
| `python3 -B "$D/check_focus.py"` | 0 | 37/37 ca, 97/97 đột biến bị bắt, 291 lượt đối chứng khác họ xanh. Giữ đủ tên ca và đích r3. Thêm 1 ca và 2 đột biến. |
| `python3 -m ruff check --select F --output-format concise .claude/dev/packet_loop{,_test}.py` ở HEAD và `$D/base` | 1, 1 | Bare lint failed cả hai. Mỗi bên có 8 F401, 3 F841, 3 F811, 2 F541. |
| `python3 -B "$D/ruff_delta.py"` | 0 | Delta 0 khi so đa tập gồm tệp, cột, mã, thông báo và nội dung dòng. |
| `python3 -B -c 'import runpy,sys; e,n=runpy.run_path(".claude/dev/ci_dang_ky_test.py")["loi_ruff_ci"]();print("RUFF_CONTRACT",n,e);sys.exit(bool(e) or not n)'` | 0 | Pin và probe riêng, `RUFF_CONTRACT 3 []`. |
| `python3 -B "$D/make.py"` rồi `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2250-m4/ma-4.json --truoc /tmp/wp2250-m3/ma-3.json` | 0, 0 | `kiem-verdict HỢP LỆ: wp2250 ma-4 ket_luan=approve`. |
| `python3 -B "$D/snapshot.py" "$D/before"` và tương tự với after, rồi `cmp "$D/before" "$D/after"` | 0 từng lệnh | 22.937 tệp gồm Git. SHA-256 cả hai danh sách `afbc20c9df98d3e78b121272a468eb071709b9f8d396a92eeb0c92b192060cf7`. |

- **passed** — định danh, diff, phản chứng, bộ tập trung, so delta, kiểm pin và probe, kiểm verdict và so snapshot.
- **failed** — bare Ruff trả 1 trên HEAD và base. Không có lỗi F mới.
- **skipped** — 0 ca trong bộ tập trung.
- **not_run** — Windows CI, đo trên máy Windows, full mutant audit và full selftest theo chỉ thị. Không chạy CI thật.
- **not_measured** — chưa có receipt terminal của launcher, băm stdout sau khi đóng luồng và bằng chứng runtime độc lập của Executor. Model và effort phục vụ theo launcher là `KHONG_DO_DUOC` khi ghi báo cáo. Chưa đo thời gian chờ giữa các phiên. Hai snapshot cho thấy HEAD, tree, index, diff, untracked, ignored và nội dung tệp không đổi ở hai mốc. Thư mục ignored `.codex/` có sẵn. Hai mốc không chứng minh lịch sử mọi thao tác giữa chúng.

## VERDICT

**Approve review mã lượt 4** trên `86267affe370a9469a57d8204a7d7e24e35cc6cb` trong phạm vi đã giao. `/tmp/wp2250-m4/ma-4.json` có SHA-256 `d9b1d7b51767e9af3e501053278b6b3855728e3af04dcd802bda04a21b6f0832`.

CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu xử lý 7 P3 theo M1 trên đúng SHA, bằng chứng cổng trước push, Windows, CI, full mutant audit, receipt xác minh assurance và duyệt merge của chủ kho. Bảy P3 vẫn mở theo #2201. Không tự miễn hoặc đăng thay người giữ.

KET_LUAN: approve

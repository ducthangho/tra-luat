# Verdict review mã lượt 5: PR #1849 (`agy-hai-che-do-b-api`)

Còn một P2 mở nên kết luận là `changes_requested`. Mười trong 11 finding lượt 4 đã vá thật. F4 hết kịch bản cũ, nhưng bản vá sinh một lỗ mới cùng lớp (P3).

## Định danh và mỏ neo

- **HEAD:** `bbe94e33e1ff9ed998d590692b68af030b94eff4`, tree `1b1c05a38c80e3b490eb6e7fe3494ce3b13d4f74`. Đầu và cuối lượt giống nhau, `git status --short --ignored` rỗng.
- **Nền:** `79714f4311b04cc885468dead4b4c70dec325dde`. Toàn PR 20 tệp, +3329/−374. Bản vá sau lượt 4 gồm 15 tệp, 4 commit. `git diff --check` không báo gì.
- **Assurance:** đặc tả khai `review_class: sensitive`. Reviewer và người viết bản vá cùng họ model Claude, nên với phần bản vá, lượt này chỉ đạt mức cùng provider (PROTOCOL §8), không phải `cross_approved`.
- **Trần:** đặc tả khai `tran_dung_som: ADR-0069`. Đây là lượt mã thứ 5 trên trần 5, nên cần thêm lượt mã thì áp Q3 (tách).

## Bằng chứng tự đo (Windows 11, Python 3.12)

"Bản sao" là cây trong scratch. Trước khi đo, mọi tệp có trên đĩa khớp blob git của HEAD, trừ 3 tệp `.cmd` do quy tắc CRLF.

| Lệnh | Kết quả |
|---|---|
| `launcher_agy_run_test.py` | rc 0, 8/8 ca, 31/31 đột biến |
| `launcher_agy_test.py` | 18/18 ca, 72/72 đột biến |
| `agy_route_test.py` | 20/20 ca, 62/62 đột biến; 2 đột biến chỉ POSIX bị bỏ qua |
| `launcher_agy_api_test.py`, 3 lượt trọn bộ | **2 lượt đỏ ở t08**, 1 lượt xanh (9/9, 22/22) |
| Lặp riêng t08, đợt máy chậm | 8/10 đạt; bản `ecd0429c` đo cùng đợt 10/10 |
| Lặp riêng t08, đợt máy nhanh | 25/25; hai tiến trình song song 15/15 mỗi bên |
| Thời gian bước kiểm trước wrapper | đợt chậm: trung vị 0,19 s, tối đa 0,86 s; đợt nhanh: tối đa 0,08 s |
| `ops/cloud_agent_creds_test.py` | 58/58 ca, 121/121 đột biến; 11 ca POSIX bị bỏ qua |
| `release-verify --strict` | `ok=true`, 188/188, `package_hash` khớp |
| `test-fragments-check` | `status: current` |
| Bản sao: `golden-test` | rc 0, 20 ca, 0 đỏ |
| Bản sao: `workflow-audit`, `determinism-audit`, `doc-claims-check` (đều `--strict`), `ci_phamvi --kiem-bam` | đều rc 0, nền cũng rc 0 |
| Bản sao: 15 ca `r1000_*`, `r291_docs_ngoai_goi`, `r357_agents_ngoai_goi` | 17/17 PASS |
| Bản sao: fragment `wp1808_agent_creds_b2_b5` | 3/3 lượt đạt |
| `launcher_test.py --lap-ca` cho t117, t145, t146, t147, t148, r1757_cach_ly | mỗi ca 1/1 |
| Doctor với một biến env có byte không phải UTF-8 (đồ giả) | HEAD ném `UnicodeEncodeError` tại `launcher.py:5141`; nền rc 0 |

### Ba thay đổi ngoài 11 finding

- **(a) `lenh_doctor` thôi xoá `_XAC_THUC_ENV_BAM`: không làm yếu chốt.**
  - Bỏ dòng `.clear()` của bảng bằng chứng thì t148 đỏ, tức đột biến bị giết. Bỏ dòng ấy nhưng xoá thêm bảng băm thì t148 xanh, đúng như chú thích trong mã.
  - Bảng băm cũ không gây tái dùng sai, vì bảng bằng chứng đã xoá và hai bảng được ghi liền nhau.
- **(b) Chặn ở mọi vị trí trong argv: không chặn nhầm ngoài phần tài liệu đã khai.**
  - Phần đã khai gồm prompt nhắc `agy_route.py` và token đúng bằng `agy`. Lệnh hợp lệ với `codex`, `claude`, `git log -- .agy` và nhánh `--claude` đều qua.
  - Còn một lỗ ở dạng `//bin/agy` (F4).
- **(c) Hạn ca con treo từ 250 lên 2000 ms, con ngủ 30 s: chặt hơn trước.**
  - Với cấu hình cũ, wrapper trả về sau 5,27 s và con thoát mã 0, tức con tự hết giờ ngủ chứ không bị giết. Với cấu hình mới, con thoát mã 1, tức bị giết thật.
  - Ca vẫn đòi rc 124, `buoc=timeout`, `da_chay_cli` và `rc_cli` là None.

## Đối chiếu lượt trước

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F1 | ĐÃ VÁ THẬT | `release-verify --strict` đạt 188/188, không thừa, không thiếu; manifest không có tệp ngoài git |
| F2 | ĐÃ VÁ THẬT | `r291`, `r357` PASS với số 188; `golden-test`, `determinism-audit` rc 0 trên cây khớp blob |
| F3 | ĐÃ VÁ THẬT | 15/15 ca `r1000_*` PASS; phần `--gemini` chuyển sang fragment, 3/3 lượt đạt |
| F4 | VÁ SINH LỖI MỚI | `C:\fake\agy.exe` nay tách đúng trên mọi nền, nhưng `PureWindowsPath("//bin/agy").name` là chuỗi rỗng, còn nền tách ra `agy` |
| F5 | ĐÃ VÁ THẬT | Mọi dạng đã thử đều bị chặn rc 2: lệnh bọc, `pythonw`, `python3.13t`, `py -V:`, `python -i`, `uv run`, `--g=1`, `-m scripts.tl` |
| F6 | ĐÃ VÁ THẬT | 13 tên biến mồi, kể cả chữ thường, Vertex và ADC, không lọt vào `--version`, `models`, `/usage`; ba bản luật lọc cho cùng kết quả |
| F7 | ĐÃ VÁ THẬT | Dưới sàn, `.env` nhà và `apiKey` trong settings đều ra rc 2 và 0 wrapper; t09 phủ thêm vắng biến nhà, binary đổi, thiếu router. Bản vá sinh F12, khác lớp |
| F8 | ĐÃ VÁ THẬT | `KEY: v`, `export<TAB>`, BOM, UTF-16, CR đơn và `<cwd>/.gemini/.env` đều bị chặn; dòng chú thích không bị chặn nhầm |
| F9 | ĐÃ VÁ THẬT | Mọi giá trị bắt đầu bằng `-` bị chặn, kể cả dạng `=`; đối số hợp lệ qua |
| F10 | ĐÃ VÁ THẬT | Mọi tổ hợp cờ, tệp, biến còn `api` hoặc biến rỗng ra rc 2 và nêu đúng nguồn |
| F11 | ĐÃ VÁ THẬT | Đoạn A0.4e của `RUNBOOK.md` và mục agy của `GOI_AGENT_DA_NEN.md` khớp mã về sàn, thứ tự và bộ lọc |

## Finding

### F12 · P2 · `han-ca-test-khong-tru-buoc-kiem-truoc` · `.claude/dev/launcher_agy_api_test.py:215, 186`

- **Nguyên nhân:** bản vá F7 thêm bước kiểm nguồn, chạy `--version` và băm binary vào cùng hạn với wrapper. t08 vẫn giữ hạn 0,6 s và t06 vẫn giữ 1,0 s.
- **Kịch bản hỏng:** khi bước kiểm trước tốn quá 0,6 s (đã đo tới 0,86 s), hàm trả `het han truoc khi goi wrapper`, mã 124. t08 đòi 125 nên đỏ dù mã đúng.
- **Hậu quả:**
  - Bộ này đỏ 2/3 lượt trọn bộ trên máy Windows dùng để review.
  - Nó đã đăng ký trong `gate-registry`, nơi hai bộ test chạy song song, nên có thể làm đỏ CI. Nó cũng có thể đỏ trong lượt Windows bắt buộc của M3.
- **Mất răng:**
  - Đột biến `che_loi_don_cay` có thể được tính là bị giết chỉ vì hết giờ.
  - Ca `treo_con` của t06 có thể đạt mà wrapper chưa chạy.
- **Hint (cả lớp):** với các ca đo hành vi sau khi gọi wrapper, thay `_kiem_truoc_thu_agy_api` bằng bản trả ngay, hoặc nâng hạn lên vài giây. Đồng thời khẳng định wrapper đã chạy (`pidf` hoặc `log` tồn tại) trước khi xét mã thoát.

### F4 · P3 · `ten-lenh-tach-theo-nen-chay` · `.claude/dev/launcher.py:225`

- **Kịch bản hỏng:** trên POSIX, đường dẫn đúng dạng `//a/b` là hợp lệ, ví dụ ghép `"$PREFIX/bin/claude"` khi `PREFIX=/`. `PureWindowsPath` coi nó là gốc UNC nên tên lệnh thành rỗng.
- **Hậu quả:**
  - `launcher run -- //bin/agy -p hi` qua chốt 3c.
  - `//bin/claude` và `//opt/codex` bị suy là `khong`: mất probe `claude_trust`, mất kiểm `ANTHROPIC_BASE_URL`, `run.json` ghi `local_process`.
  - `//bin/bash` lọt chốt vỏ shell. Ở nền, `Path(...).name` nhận đúng cả bốn tên.
- **Mức P3** vì dạng đường dẫn hiếm. `//usr/bin/agy` vẫn bị chặn.
- **Hint:** tách bằng `re.split(r"[\\/]", s)[-1]` thay cho `PureWindowsPath`. Thêm `//bin/agy`, `//bin/claude` vào ca t03 cùng một đột biến quay về `PureWindowsPath`.

### F13 · P3 · `bam-env-nem-voi-surrogate` · `.claude/dev/launcher.py:5139-5142` (gọi ở 6550); `.claude/dev/agy_route.py:296`

- **Kịch bản hỏng:** trên POSIX, một biến môi trường bất kỳ chứa byte không phải UTF-8 được Python đọc thành ký tự surrogate. `_bam_env_agy` mã hoá UTF-8 chặt nên ném `UnicodeEncodeError`, ngoài mọi `try` của `lenh_doctor`.
- **Hậu quả:** cả `doctor` chết bằng traceback thay vì in báo cáo, trong khi nền chạy rc 0. `agy_route.py exec` ném ngoại lệ thay vì trả rc 2.
- **Phạm vi:** có từ trước bản vá lượt 4, do PR này đưa vào.
- **Hint:** dùng `.encode("utf-8", "surrogatepass")` ở cả hai hàm băm, thêm một ca với giá trị `"\udce9"`.

## Bảng lớp

| Lớp | Finding | Trạng thái | Mức cao nhất còn mở | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `han-ca-test-khong-tru-buoc-kiem-truoc` | F12 | mở | P2 | Lặp t06, t08 với bước kiểm trước bị làm chậm 1 s vẫn xanh, wrapper đã chạy |
| `ten-lenh-tach-theo-nen-chay` | F4 | mở | P3 | Dạng `//a/b` cho đúng tên với agy, claude, codex, bash |
| `bam-env-nem-voi-surrogate` | F13 | mở | P3 | Doctor và `exec` không ném với giá trị surrogate |
| `kiem-ke-goi-lech-cay-git` | không còn | đóng | | `release-verify --strict`, golden |
| `selftest-r1000-hop-dong-gemini-cu` | không còn | đóng | | 15 ca `r1000_*` |
| `chot-run-mo-khi-gap-dang-la` | không còn | đóng | | Bộ run, 31 đột biến |
| `env-sub-chua-loc-du-khoa` | không còn | đóng | | So ba bản luật lọc |
| `thu-agy-api-bo-kiem-nguon-va-san` | không còn | đóng | | t09 |
| `kiem-nguon-b6-bo-sot-dang` | không còn | đóng | | Bộ router |
| `co-cam-bi-nuot-lam-gia-tri` | không còn | đóng | | Bộ router |
| `thu-tu-cu-chua-api-bi-che` | không còn | đóng | | Bộ router |
| `tai-lieu-agy-lech-ma` | không còn | đóng | | Đối chiếu tài liệu với mã |

## Windows M3

- **Bước 1:** không khớp, PR không thuộc làn lưu trữ.
- **Bước 2:** khớp, nên phân loại là **`required`**. Diff chạm `.claude/dev/**` và `.claude/hooks/session-start.sh`, và đặc tả khai `windows: required`. Dừng ở đây.
- **M9:** `full_mutant_audit` bắt buộc, vì diff chạm `.claude/dev/**` và `ops/**/*.py`.
- Các phép đo của tôi không thay lượt cặp nền và ứng viên theo M3(a).

## Chưa đo

- **POSIX thật:** các ca và đột biến chỉ POSIX bị bỏ qua. F4 dựa trên so `PurePosixPath` với `PureWindowsPath`. F13 dựa trên env giả có surrogate.
- **`ci_dang_ky_test.py`:** quá hạn 460 s, rc 124, không có đầu ra. Tôi chỉ đọc diff hai dòng đăng ký và đối chiếu mẫu với dòng in thật.
- **Trọn bộ:** `launcher_test.py`, `bien_nhan_v2_test.py` và selftest không chạy trọn theo giới hạn được giao. Với `ops/bien_nhan_v2.py`, tôi chỉ đọc mã: hai bảng nó đọc từ launcher không đổi.
- **Nguyên nhân máy chậm ở đợt t08 đỏ:** không đo được tải CPU.
- **`~/.env` và `~/.gemini/antigravity-cli/.env`:** bước kiểm nguồn không coi là bẩn khi `cwd` ở ngoài nhà. Hai tệp này ngoài danh mục của phương án 9, và chưa biết agy thật có nạp không. Nên đo ở P0 trước khi mở đường gửi prompt.
- **Lời gọi thật:** không gọi agy, Drive hay API Gemini.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "agy-hai-che-do-b-api",
  "loai": "ma",
  "luot": 5,
  "doi_tuong": "bbe94e33e1ff9ed998d590692b68af030b94eff4",
  "luc": "2026-12-23T14:17:53Z",
  "reviewer": {"provider": "anthropic_claude", "model_family": "claude"},
  "nguon": "stdout phiên review",
  "ket_luan": "changes_requested",
  "findings": [
    {"id": "F4", "class_slug": "ten-lenh-tach-theo-nen-chay", "muc": "P3"},
    {"id": "F12", "class_slug": "han-ca-test-khong-tru-buoc-kiem-truoc", "muc": "P2"},
    {"id": "F13", "class_slug": "bam-env-nem-voi-surrogate", "muc": "P3"}
  ],
  "bang_lop": [
    {"class_slug": "kiem-ke-goi-lech-cay-git", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "selftest-r1000-hop-dong-gemini-cu", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "ten-lenh-tach-theo-nen-chay", "finding_ids": ["F4"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "chot-run-mo-khi-gap-dang-la", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "env-sub-chua-loc-du-khoa", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "thu-agy-api-bo-kiem-nguon-va-san", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "kiem-nguon-b6-bo-sot-dang", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "co-cam-bi-nuot-lam-gia-tri", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "thu-tu-cu-chua-api-bi-che", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "tai-lieu-agy-lech-ma", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "han-ca-test-khong-tru-buoc-kiem-truoc", "finding_ids": ["F12"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "bam-env-nem-voi-surrogate", "finding_ids": ["F13"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"}
  ],
  "doi_chieu": [
    {"finding_id_truoc": "F1", "class_slug": "kiem-ke-goi-lech-cay-git", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "release-verify --strict ok=true, 188/188, extra_files và missing rỗng, package_hash khớp"},
    {"finding_id_truoc": "F2", "class_slug": "kiem-ke-goi-lech-cay-git", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "r291 và r357 PASS với số 188; golden-test 20 ca 0 đỏ và determinism-audit --strict rc 0 trên bản sao khớp blob HEAD"},
    {"finding_id_truoc": "F3", "class_slug": "selftest-r1000-hop-dong-gemini-cu", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "15/15 ca r1000 PASS trên bản sao HEAD; fragment wp1808_agent_creds_b2_b5 đạt 3/3 lượt"},
    {"finding_id_truoc": "F4", "class_slug": "ten-lenh-tach-theo-nen-chay", "nhan": "VÁ SINH LỖI MỚI", "bang_chung": "Đường dẫn Windows nay tách đúng trên mọi nền, nhưng PureWindowsPath('//bin/agy').name là chuỗi rỗng nên chốt cho qua; //bin/claude, //opt/codex, //bin/bash cũng mất tên, trong khi nền nhận đúng"},
    {"finding_id_truoc": "F5", "class_slug": "chot-run-mo-khi-gap-dang-la", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "Mọi dạng lệnh bọc, trình thông dịch và cờ Python lạ, --g=1, -m scripts.tl đều chặn rc 2; bộ run 8/8 ca, 31/31 đột biến"},
    {"finding_id_truoc": "F6", "class_slug": "env-sub-chua-loc-du-khoa", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "13 tên biến mồi không lọt vào --version, models, /usage; ba bản luật lọc cho cùng kết quả trên lưới tổ hợp tên"},
    {"finding_id_truoc": "F7", "class_slug": "thu-agy-api-bo-kiem-nguon-va-san", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "Dưới sàn, .env nhà, apiKey trong settings đều rc 2 và 0 wrapper; t09 phủ vắng biến nhà, binary đổi, thiếu router; bản vá sinh F12 thuộc lớp khác"},
    {"finding_id_truoc": "F8", "class_slug": "kiem-nguon-b6-bo-sot-dang", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "Dạng KEY: v, export TAB, BOM, UTF-16, CR đơn và cwd/.gemini/.env đều bị chặn; dòng chú thích không bị chặn nhầm"},
    {"finding_id_truoc": "F9", "class_slug": "co-cam-bi-nuot-lam-gia-tri", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "Mọi giá trị bắt đầu bằng gạch bị chặn, kể cả dạng dấu bằng; đối số hợp lệ cho qua"},
    {"finding_id_truoc": "F10", "class_slug": "thu-tu-cu-chua-api-bi-che", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "Mọi tổ hợp cờ, tệp, biến còn api hoặc biến rỗng ra rc 2 và nêu đúng nguồn"},
    {"finding_id_truoc": "F11", "class_slug": "tai-lieu-agy-lech-ma", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "Đoạn A0.4e của RUNBOOK và mục agy của GOI_AGENT_DA_NEN khớp mã về sàn 1.5.16, thứ tự hiệu lực và bộ lọc khoá; doc-claims-check --strict rc 0"}
  ]
}
```

KET_LUAN: changes_requested
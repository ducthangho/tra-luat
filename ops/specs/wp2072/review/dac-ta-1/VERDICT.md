# Review đặc tả WP2072 r1 — lượt 1

**Kết luận đề nghị sửa đặc tả trước khi đóng băng.** Có 2 finding P1 và 8 finding P2. Không có P0.

Ba quyết định của chủ kho đã được thể hiện trong patch. Những vấn đề còn mở nằm ở cách áp dụng, các hướng dẫn cũ còn mâu thuẫn và khả năng nghiệm thu xanh giả.

## 1. Mốc review

| Trường | Giá trị |
|---|---|
| Packet | `wp2072`, revision 1, generation 1 |
| reviewed_sha | `e240f2a1f0dee498fa71ebfd6c44b89bdffdfc68` |
| reviewed_tree | `4df9f6b504ff294c10cd36a86d7b32a60d83d075` |
| Baseline | `125fca1122cca342f62256484c9a2b18934fd5e0` |
| spec_sha256 | `cd8524ef57d8fb0b30f9f9528ba9f714fd7d4cc5e296d1a95fe93f4e735310ff` |
| Provider | `openai_codex`, họ model `openai` |
| Surface / transport | `codex_service` / `machine` |
| Model | GPT-6 theo nhận dạng phiên. Model ID phục vụ và effort độc lập `KHONG_DO_DUOC` |
| Run | `917efed9` theo đường dẫn assignment |
| Môi trường | Linux x86_64, Python 3.13.18, Git 2.43.0, `core.abbrev=7` |
| Review | Độc lập, hai trục Spec và Standards/Security |

Đã đối chiếu blob Git với bản tại máy của cả ba tệp bằng `git cat-file blob` và `sha256sum`. Băm đều khớp, gồm cả hai băm công bố trong đặc tả.

Đây là review đặc tả trước đóng băng. Không xác nhận lease thi công hay approval của chủ kho.

## 2. Kết quả tự đo

Dựng hai clone riêng ngoài checkout đang review, cùng checkout baseline và cùng cấu hình Git. Áp patch vào một clone.

| Phép đo | rc | Kết quả |
|---|---:|---|
| `git diff --check HEAD^ HEAD` trên commit đặc tả | 0 | Đạt |
| `git apply --check van-ban.patch` | 0 | Áp sạch |
| `git apply --index van-ban.patch` | 0 | Đạt |
| `git diff --cached --check` | 0 | Đạt |
| `git diff --cached --numstat` | 0 | 6 tệp, +113/−20 |
| `packet_loop.py adr-song --root .` | 0 | 71 ADR, 71 dòng §20, khớp 1–1 |
| `packet_loop.py doctrine-scan --root .` | 0 | 21 tệp, 0 chỗ chép doctrine |
| `_inv_kiem_protocol(Path('.'))` | 0 | 7 đơn vị khoá, danh sách lỗi `[]` |
| `scripts/tl.py doc-claims-check --strict` | 0 | `ok=true`, 138 tệp, 0 cờ cứng, 393 advisory |
| Cùng ba cổng trên baseline | 0 | 70 ADR, 21 tệp doctrine, 137 tệp tài liệu, 0 cờ cứng, 393 advisory |
| `kiem.py` với T bằng B | 1 | `TRUOT` đúng dự kiến |
| `kiem.py` với T bằng commit đặc tả | 1 | `TRUOT` đúng dự kiến |
| Tám ca nhắm đích của `packet_loop_test.py` | 0 | 8/8 đạt |

Tree sau áp patch, **chưa điền ba trường duyệt**, là `9ea589c08db5d89b85e2cdbaac7bf8ca27723c08`. Dựng độc lập bằng `git read-tree` và `git apply --cached` cho cùng tree.

Tám ca đã chạy qua `packet_loop_test.CASES` với `Ctx` riêng gồm `adr_song_KHO_THAT_xanh`, `adr_song_thieu_dong_thi_do`, `adr_song_ban_sao_roi_duoc_tha`, `adr_song_kho_that_thieu_thu_muc_thi_do`, `doctrine_scan_repo_that_sach`, `doctrine_scan_chep_tron_5_1_bi_chan`, `doctrine_scan_bat_doctrine_THAT_tu_protocol`, `doctrine_scan_con_tro_thuan_tuy_xanh`.

## 3. Findings

### F01 · P1 · `a1-nguon-doi-chieu`

**`ops/specs/wp2072/kiem.py:16–17,29–30,35–52` và `ops/specs/wp2072-r1.md:62,82`**

A1 có thể trả `DAT` cho văn bản khác văn bản được duyệt.

- Patch được đọc trực tiếp từ đối số, không kiểm băm đã công bố.
- Băm đặc tả được tính từ tệp do người gọi đưa vào, không đối chiếu với băm authoritative bên ngoài.
- Ngày và URL duyệt được lấy từ chính T rồi đưa vào cây kỳ vọng. Regex chỉ kiểm hình dạng ngày và URL. Không xác minh ngày lịch, comment thực tế, người duyệt hay nội dung duyệt.

**Bằng chứng.** `rg -n 'sha256|fullmatch|khop.groups|apply' ops/specs/wp2072/kiem.py` và đọc AST bằng `python -B` cho đúng một lời gọi `sha256`, ở dòng 30, áp cho `dac_ta`. Dòng 42 dùng nguyên `va`, dòng 44 dùng `khop.groups()`. Hai phép kiểm âm ở trên đều trả 1 nhưng không đo được các sai lệch này.

Khi B, patch và đặc tả đều đúng nguồn, phép so tree bảo vệ tốt phần văn bản cố định. Hai trường ngày và URL vẫn tự đối chiếu.

**Đề nghị sửa.** Ghim đầu vào bằng nguồn OID/path/hash đã xác minh. Đọc ngày và URL kỳ vọng từ biên nhận duyệt độc lập. Nếu để phần xác minh comment ở thủ tục riêng, A1 phải đòi cả biên nhận ấy. Bổ sung ca âm riêng cho từng đầu vào và từng trường duyệt. Tránh nhúng băm tự tham chiếu vào chính tệp đặc tả.

### F02 · P1 · `t2-dieu-kien-day`

**`ops/specs/wp2072/van-ban.patch:207–212,224–239`**

Q1 bước 6 chỉ quy định quay lại khi đỏ **và phải sửa mã**. Bước 7 bảo ghi rc, SHA rồi đẩy. Q3 cho ghi `not_measured` khi thiếu log B nhưng không quy định kết quả ấy có chặn hay không.

Còn thiếu quyết định cho bộ nặng bị gián đoạn, thiếu báo cáo từng ca, không chạy được, thay đổi danh sách ca không có giải thích, hoặc đỏ chưa rõ nguyên nhân nhưng chưa có bản vá.

**Bằng chứng.** `nl -ba docs/adr/0072-*.md` trên cây đã áp, dòng 23–28 và 40–55. Đối chiếu PROTOCOL dòng 758, 1078–1080, 1146–1158, 1348. Các nghĩa vụ hiện hành yêu cầu bằng chứng dương và phân biệt thiếu bằng chứng với đạt. Q1 chưa nối đầy đủ các nhánh kết quả vào điều kiện push.

**Đề nghị sửa.** Đặt điều kiện cho bước 7 là mọi cổng bắt buộc tại máy đã đạt trên đúng SHA hoặc có miễn hợp lệ. Xác định rõ phép so log B là tiêu chí bắt buộc hay thông tin bổ sung. Kiểm bằng bảng tình huống xanh, đỏ, thiếu log, thiếu ca, skipped, timeout và đổi SHA. Tránh biến thiếu log tham khảo thành chặn oan nếu chủ kho chỉ yêu cầu đo để biết.

### F03 · P2 · `ranh-gioi-bo-nang`

**`ops/specs/wp2072-r1.md:84–87`, `ops/specs/wp2072/van-ban.patch:208–219`**

Đặc tả tuyên bố không chạy bộ nặng tại máy vì diff không sửa phần mà bộ ấy đo. Chính bộ `packet_loop_test.py` lại đọc và kiểm các tài liệu vừa sửa.

**Bằng chứng.** Gọi `ops.ci_duong_nhanh.phan_loai_packet_loop('pull_request', paths)` trên diff sáu tệp, rc 0, trả `chay` và nhận diện bốn tệp phụ thuộc. Các ca ở `.claude/dev/packet_loop_test.py:1589–1633,3040–3048` đọc protocol và ADR thật. Các ca nhắm đích tương ứng đã chạy đạt.

Q2 cũng chưa định nghĩa rõ bộ nào thuộc loại nặng, cách xác định ngưỡng hai phút và cách xử lý bộ không có đường chạy từng ca.

**Đề nghị sửa.** Phân biệt bộ kiểm hành vi mã với ca kiểm tài liệu trong bộ lớn. Ghi danh sách ca T1 của WP2072, căn cứ miễn chạy toàn bộ local và nghĩa vụ CI còn giữ. Kiểm cả trường hợp một bộ lớn đọc tài liệu nhưng chỉ có vài ca liên quan. Tránh để mọi sửa tài liệu tự động kéo toàn bộ suite hoặc tự động được miễn mọi phép đo.

### F04 · P2 · `luat-cu-truoc-review`

**`ops/specs/wp2072/van-ban.patch:47–52,100–129,214–220`**

Sau áp patch vẫn còn các chỉ dẫn có thể khiến executor chạy full trước approve.

| Vị trí sau áp | Nội dung còn vướng |
|---|---|
| `.claude/skills/soan-spec/SKILL.md:120–128` | Vừa thêm thứ tự mới, ngay sau đó vẫn bắt chạy thử trên nền mọi tiêu chí đo được trước đóng băng, nêu đích danh selftest. |
| `docs/PROTOCOL_DA_PHIEN.md:858–860` | Yêu cầu chạy thử bộ cổng trong sandbox trước khi giao mirror, chưa giới hạn theo T1. |
| `docs/PROTOCOL_DA_PHIEN.md:1234–1248` | Worker gate vẫn mô tả chạy toàn bộ fragment cùng legacy harness. §13 dòng 1426 lại đặt worker gate T1 trước review. |
| `docs/THE_VONG_VA_REVIEW.md:28` | Câu chưa chạy selftest hay bộ nặng không dẫn ngoại lệ tái hiện finding của Q2. |

**Bằng chứng.** `rg -n 'selftest|worker gate|chạy thử bộ|legacy harness|Trước khi đóng băng'` trên các tệp trên, rc 0. Đọc cả đoạn cho thấy các mệnh lệnh vẫn còn nguyên.

**Đề nghị sửa.** Giới hạn phép thử trước đóng băng và bootstrap ở các phép kiểm nhẹ. Phân biệt worker local T1 với worker CI chạy đủ. Dẫn ngoại lệ Q2 ở thẻ và ghi đúng trạng thái thực chạy trong handoff khi dùng ngoại lệ. Kiểm một lượt review bình thường và một lượt cần tái hiện finding bằng full. Giữ nguyên cổng CI và T3–T5.

### F05 · P2 · `ci-sai-thoi-diem`

**`ops/specs/wp2072/van-ban.patch:19,24–35,123–128` và `ops/specs/wp2072-r1.md:77`**

`gate-targeted.md` sau áp vẫn yêu cầu đọc CI run ở bước 1, trước handoff và trước push. Bước 4 tải artifact sau push, bước 5 lại yêu cầu fallback `/gate` ở T2, vốn diễn ra trước push.

**Bằng chứng.** `nl -ba .claude/commands/gate-targeted.md` dòng 11–25. `sed -n '10,14p;349,359p;391,398p' .github/workflows/ci.yml` cho thấy push tự động chỉ trên `master`, lượt PR có chạy selftest nhưng không sinh evidence exact-identity này. `.claude/commands/gate.md:56` chạy lại selftest khi gọi `/gate`.

Vì vậy đường thông thường có thể đòi artifact không tồn tại hoặc chạy selftest lần thứ hai.

**Đề nghị sửa.** Tách rõ ba thời điểm T1, T2 và sau push. Chọn fallback trước khi thực hiện T2, tính selftest trong `/gate` là lượt T2 khi áp dụng. Sau push chỉ tái dùng artifact ở event thực sự phát nó. Kiểm riêng PR, push master và dispatch. Không coi thiếu artifact dự kiến ở PR là bằng chứng CI đạt hoặc lỗi cần chạy lại local vô điều kiện.

### F06 · P2 · `doi-chung-ma-nen`

**`ops/specs/wp2072/van-ban.patch:47–48,222–241`**

Q3 chưa khép phạm vi phép so B/T.

- Chưa định nghĩa B cho mọi packet có continuation base, baseline nghiệm thu và master hiện hành khác nhau.
- Chưa chỉ rõ cách so ca có cùng ID nhưng đã đổi nội dung, chế độ hoặc điều kiện chạy giữa B và T.
- Câu chỉ packet đo phần trăm nhanh hơn mới đo cả B/T xung đột với các nghĩa vụ bắt buộc đo cặp được giữ ở cuối Q3 nếu đọc theo nghĩa tuyệt đối.
- `soan-spec` mới hướng dẫn không đòi cặp ngoài mục tiêu tốc độ, thiếu ngoại lệ M3, nợ CI và hợp đồng đã đóng băng.

**Bằng chứng.** `sed -n '268,294p' docs/PROTOCOL_DA_PHIEN.md`, `sed -n '43,64p' docs/adr/0060-*.md`, `nl -ba CLAUDE.md` dòng 331–339 và 1151–1152, đối chiếu ADR-0072 dòng 38–57. M3(a) bắt buộc hai lượt cùng máy. `CLAUDE.md` giữ phép đo delta dựng hai vế cùng lệnh và câu chạy lại trên `origin/master` khi gate đỏ.

**Đề nghị sửa.** Định nghĩa B theo từng mục đích đo, ghim OID, ghi điều kiện tương đương ca và chữ ký lỗi. Phân biệt phép đo chẩn đoán local với M3, CI và phép đo tốc độ. Giới hạn câu trong `CLAUDE.md` theo đúng phạm vi deploy hoặc delta. Kiểm ca đổi nội dung cùng ID và ca phụ thuộc thứ tự. Tránh kết luận đỏ sẵn chỉ từ tên ca trùng nhau.

### F07 · P2 · `chuyen-tiep-trang-thai`

**`ops/specs/wp2072/van-ban.patch:136,144,210–211,249–254`**

Phạm vi hiệu lực chưa nhất quán. ADR-0072 chỉ áp đường thủ công, nhưng §10.1, §13 và dòng §20 mới không cùng ghi giới hạn ấy. Chưa có chỉ dẫn cho packet đang dùng đường state khi T2 đỏ sau approve.

**Bằng chứng.** `rg -n '"accepted":|st\\["state"\\] = .*approve' .claude/dev/packet_loop.py` cho dòng 232 và 1305. State `accepted` không có cạnh đi ra. PROTOCOL §10.2.3 dòng 1198–1206 còn dẫn lỗi selftest/gate do packet về §12(b), vốn dành cho push thêm vì CI đỏ.

**Đề nghị sửa.** Ghi cùng phạm vi chuyển tiếp ở §10.1, §13 và §20. Nêu đường dừng, handoff và thẩm quyền xử lý khi máy chưa hỗ trợ quay lại. Tách T2 đỏ trước push khỏi CI đỏ sau push. Kiểm hai đường thủ công và state, giữ lịch sử bộ đếm. Không cần sửa `packet_loop.py` trong packet này.

### F08 · P2 · `nghiem-thu-thieu-dau-duong`

**`ops/specs/wp2072-r1.md:82–85`, `ops/specs/wp2072/kiem.py:1–4`**

A2 chỉ đòi rc 0 cho các scanner. A3 chưa ghi cách chứng minh thứ tự và số lần chạy. A4 chỉ ghi CI xanh trên T, chưa tách PR head khỏi checkout của job. Docstring `kiem.py` tự nhận kiểm A1 và A2 nhưng chương trình không chạy A2.

**Bằng chứng.** `sed -n '2105,2118p' .claude/dev/packet_loop.py` cho thấy `adr-song` có đường bỏ qua trả 0. Hai ca `adr_song_ban_sao_roi_duoc_tha` và `adr_song_kho_that_thieu_thu_muc_thi_do` đều đạt khi tự chạy. Đọc `kiem.py:28–56` xác nhận chỉ có bốn phép kiểm A1. Workflow dòng 349–358 phân biệt cây merge PR với head.

**Đề nghị sửa.** A2 đòi marker dương, số tệp có nghĩa và `ok=true` của doc-claims. A3 đòi rc 0, N/N dương, SHA và mốc thời gian approve → selftest → push. A4 dẫn rõ §10.2.2–§10.2.3 và waiver. Sửa docstring. Ghi trường hợp làm đỏ từng tiêu chí theo L3 của `soan-spec`. Tránh ghim cứng tổng số ADR khi B có thể dịch chuyển.

### F09 · P2 · `nguon-hieu-luc-va-tham-quyen`

**`ops/specs/wp2072-r1.md:48,78,95–97`, `ops/specs/wp2072/van-ban.patch:144,243–244,258`**

Có ba lời khai cần sửa về hiệu lực và thẩm quyền.

1. ADR-0054 đã đóng băng, chưa từng kích hoạt. Không thể dùng câu của nó làm căn cứ rằng hiện nay bản nháp được phép đẩy. Nguồn đang có hiệu lực là ADR-0062 N3–N4 và §12(c).
2. Hook `duyet_truoc_push.py` được mô tả là chỉ nhắc. Hook đã bật thực sự chặn khi thiếu hồ sơ SHA. Nó chấp nhận cả hồ sơ lý do nên chưa cưỡng chế toàn bộ Q1.
3. Đặc tả xác định E5 nhưng gom duyệt băm vào E2 và chưa ghi riêng nghĩa vụ chủ kho audit đối với packet E5.

**Bằng chứng.** Đọc `docs/adr/0062-*.md:16–18`, `docs/adr/0067-*.md:41–55,219–229`, `.githooks/pre-push:365–372`, `.githooks/duyet_truoc_push.py:37–48`. Nhánh thiếu hồ sơ trả lỗi và pre-push trả 1.

**Đề nghị sửa.** Dẫn nguồn luật hiện hành, giới hạn Q4 cho nhánh đúng phạm vi sổ sách, mô tả chính xác hook và phân biệt E5 với E2 chuyển tiếp. Kiểm nhánh đặc tả thuần, nhánh trộn tệp sản phẩm, thiếu hồ sơ và hồ sơ lý do. Tránh tạo ngoại lệ push bằng tên nhánh.

### F10 · P2 · `can-cu-so-do`

**`ops/specs/wp2072-r1.md:34–36,52–58,106–107`, `ops/specs/wp2072/van-ban.patch:191–197,256–263`**

Số liệu nền được dùng làm mốc quyết định xét lại Q1 nhưng thiếu nguồn tái lập. Tiêu chí sau 60 ngày cũng chưa định nghĩa mẫu khi chưa đủ 20 packet. Lời khai `0 cổng` thiếu bảng đo từng vị trí theo L6(e).

**Bằng chứng.** `git grep -l -E '2491[.,]5|2[.]491,5|3329[.,]9|1,54 lượt|109 nhánh' HEAD -- ops` chỉ tìm được đặc tả và patch của WP2072. `git rev-parse --verify '182b61e1^{commit}'` xác nhận commit #2052 tồn tại, không xác nhận thời lượng. Tổng hai thời lượng là 97 phút 1,4 giây, phần chuẩn bị để thành 98 phút chưa có log đối chiếu.

Đã tự chạy `grep -Ec 'ADR-0072|wp2072'` trên từng vị trí §20.

| Vị trí | Số dòng | rc |
|---|---:|---:|
| `ops/lease_publish.py` | 0 | 1 |
| `.claude/dev/packet_loop.py` | 0 | 1 |
| `.claude/dev/launcher.py` | 0 | 1 |
| `.claude/dev/gate_lifecycle.py` | 0 | 1 |
| `.github/workflows/ci.yml` | 0 | 1 |
| `.github/workflows/ops-publish-lease.yml` | 0 | 1 |
| `ops/kiem_dong_wp_mo_lai.py` | 0 | 1 |
| `.github/workflows/ops-kiem-dong-wp.yml` | 0 | 1 |

Phép grep xác nhận không nhắc tên. Nó chưa chứng minh không có cơ chế tương đương.

**Đề nghị sửa.** Dẫn biên nhận hoặc câu lệnh và tập dữ liệu nguồn, định nghĩa đơn vị đếm, thời điểm chốt mẫu, mẫu dưới 20 packet và cách tính tỷ lệ. Ghi rõ phạm vi chưa đo. Bổ sung bảng L6(e) trong đặc tả. Kiểm trường hợp hết 60 ngày trước khi đủ mẫu để không tạo kết luận tùy người đọc.

## 4. Bảng lớp

Nguồn chung cho mọi dòng là lượt `dac_ta` 1, SHA `e240f2a1f0dee498fa71ebfd6c44b89bdffdfc68`. Tất cả các lớp dưới đây đang mở.

| class_slug | ID | Mức cao nhất | Vá chung và phép kiểm đóng lớp |
|---|---|---|---|
| `a1-nguon-doi-chieu` | F01 | P1 | Ghim nguồn độc lập, kiểm riêng từng đầu vào và trường duyệt |
| `t2-dieu-kien-day` | F02 | P1 | Bảng quyết định đầy đủ cho kết quả T2 và quyền push |
| `ranh-gioi-bo-nang` | F03 | P2 | Phân loại suite, ca liên quan và điều kiện chạy local |
| `luat-cu-truoc-review` | F04 | P2 | Đối chiếu mọi điểm gọi cổng với T1, T2 và ngoại lệ |
| `ci-sai-thoi-diem` | F05 | P2 | Kiểm thứ tự và khả năng có artifact theo event |
| `doi-chung-ma-nen` | F06 | P2 | Ghim B, kiểm tính tương đương và ngoại lệ đo cặp |
| `chuyen-tiep-trang-thai` | F07 | P2 | Kiểm đường thủ công và state khi T2 đỏ |
| `nghiem-thu-thieu-dau-duong` | F08 | P2 | Marker dương và điều kiện đỏ riêng A1–A4 |
| `nguon-hieu-luc-va-tham-quyen` | F09 | P2 | Đối chiếu luật đang hiệu lực, hook và E5 |
| `can-cu-so-do` | F10 | P2 | Tái lập số liệu, mẫu xét lại và phạm vi cưỡng chế |

**Tổng cộng 10 lớp, 10 finding.** Lượt đầu chưa có đối chiếu lượt trước. Tỷ lệ hội tụ `N/A`.

## 5. Write set, Windows, mutant và kích thước

Đã gọi trực tiếp `_tinh_lop_tu_write_set`, `_phan_loai_windows`, `_cham_m9` và classifier CI trên hai diff riêng.

| Phạm vi | Review Class | Windows M3 | M9 | Kích thước |
|---|---|---|---|---|
| Diff thi công theo patch | `sensitive` | `not_required`, bước 3 | Không bắt buộc | 6 tệp, +113/−20 |
| Diff commit đặc tả đang review | `sensitive` | `required`, bước 2 | Bắt buộc nếu đi qua PR thuộc M9 | 3 tệp, +438/−0 |

**A4 khai đúng cho diff thi công sáu tệp.** Không được mang kết luận ấy sang diff ba tệp đặc tả có `ops/specs/wp2072/kiem.py`. Tệp này thêm các dòng chứa `subprocess`.

Sáu đường dẫn thi công khớp chính xác `TEP` của bộ kiểm. Cả sáu đều được classifier xếp `sensitive`. Hai OID khai của ADR-0053 và ADR-0055 đạt phép kiểm tồn tại tệp, chưa có ở cha thứ nhất và thuộc lịch sử first-parent của `origin/master` trong bản sao được cấp. Không thực hiện fetch mới.

Diff dự kiến nằm trong trần ADR-0053 nhưng đã dùng hết sáu suất tệp. Các sửa đổi chính nêu trên có thể thực hiện trong các tệp đã khai và hai hiện vật đặc tả. Nếu quyết định sửa trực tiếp thêm `gate.md` hay adapter khác thì phải xét lại write set và trần trước review tiếp theo.

Không tìm thấy yêu cầu ngược trực tiếp về thứ tự mới trong sáu adapter `work-packet`, `cross-review`, `land-packets` của hai nền. Phép so môi trường cùng SHA trong adapter cross-review và các nghĩa vụ Windows riêng vẫn có giá trị. Checklist release có trình tự riêng, cần giữ ranh giới với nhánh mã packet.

## 6. Giới hạn và trạng thái cuối

- **Passed:** áp patch, kiểm diff, ba scanner tài liệu, bảy đơn vị khoá và tám ca nhắm đích.
- **Failed:** hai phép thử âm A1 trả rc 1 đúng kỳ vọng. Không có cổng tài liệu dương nào thất bại.
- **Skipped:** không có ca nhắm đích bị bỏ qua.
- **Not run:** selftest toàn bộ, bộ nặng, Windows, mutant audit, CI, LIVE.
- **Not measured:** A1 dương trên T đã điền approval thật, comment chủ kho, số liệu CI từ xa, ref mới nhất, closure và lease thực tế. Kho chưa có tệp policy closure §5 tại đường dẫn quy định, phù hợp nợ đã ghi trong ADR-0068.

HEAD, tree, băm index và băm tổng nội dung checkout đầu–cuối đều giữ nguyên. `git diff --exit-code` và `git diff --cached --exit-code` cùng rc 0. Sandbox thực tế `workspace-write`, mọi phép áp và chỉ mục thử nằm ngoài checkout được giao. Không commit, không gọi mạng, không ghi GitHub.

KET_LUAN: changes_requested

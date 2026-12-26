# VERDICT — #1985 · REVIEW ĐẶC TẢ r1 · lượt 1

**Đề nghị sửa đặc tả trước khi đóng băng.** Có **1 P1, 4 P2, 1 P3**, thuộc 5 lớp nguyên nhân. Không có P0.

## 1. Định danh và phạm vi

| Trường | Giá trị tự đo |
|---|---|
| Repository | `ducthangho/tra-luat` |
| `reviewed_sha` | `77f762cf368c160c6a97263ad1357a79e1dd4f27` |
| Tree | `6cd1debb0e183a0a94b288d51b24e4f7581d9323` |
| `continuation_base` | `208b803df8d413d38f8573ee4e435879140b2f1f` |
| `spec_sha256` | `47806664ec60a82e9fc4730716d077c60f5bb549d0b32f5a9ff3eba8b344bcb1` |
| Đối tượng | `kiem-dong-wp-spec-ref`, r1, `nhap`, chưa có mã triển khai |
| Provider / surface / transport | `openai_codex` / `codex_service` / `machine` |
| Họ model | `openai`, model cụ thể và effort chưa đo được bằng receipt |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, PyYAML 6.0.3, sandbox read-only |

HEAD đúng SHA được giao, cha trực tiếp đúng `continuation_base`. Diff chỉ thêm 85 dòng của đặc tả. Snapshot đầu và cuối sạch, kể cả untracked và ignored. Không sửa tệp.

## 2. Bảng finding

Các số dòng trong cột **Chỗ** thuộc `ops/specs/kiem-dong-wp-spec-ref-r1.md`.

| ID | class_slug | Mức | Chỗ | Bằng chứng tự đo | Đề xuất sửa |
|---|---|---|---|---|---|
| F01 | `spec-ref-source-semantics` | **P1** | 24–27, 39–42 | `doc_blob` tại `ops/kiem_dong_wp_gate.py:338–347` bắt buộc OID là commit, tra đường dẫn literal, đúng một blob mode `100644` hoặc `100755`. Tôi dùng chính tree `6cd1deb…` của HEAD. `git show <tree>:<spec_path>` đọc được byte đúng băm, trong khi `doc_dac_ta` trả `KHONG_DO_DUOC`. Q1 hiện cho phép cách triển khai lọt trường hợp này. | Ghi đủ điều kiện kiểu object, mode, đường dẫn literal, nguồn duy nhất là OID ghim và cấm fallback. Phân biệt nguồn không đọc được với blob đọc được nhưng lệch băm. |
| F02 | `spec-ref-source-semantics` | **P2** | 24–27, 39–42 | Bộ thu kiểm `spec_hash` dạng 64 hex thường và `spec_path` sạch trước ref. Khóa `spec_sha256_required` vắng được phép, có giá trị `null` bị bác. Đo trực tiếp cho kết quả lần lượt `OK` và `DO/spec_hash_lech`. Q1 chưa nói rõ tính tùy chọn, thứ tự và đầy đủ điều kiện đường dẫn. | Đóng băng thứ tự kiểm sau nhánh vắng `spec_ref`. Ghi chính xác điều kiện `ls.get("spec_sha256_required", spec_hash) == spec_hash` và vị từ đường dẫn của bộ thu. |
| F03 | `spec-ref-acceptance-coverage` | **P2** | 67–73 | N2 dùng văn bản tự do, đã thất bại ngay ở regex. Bỏ `check-ref-format` vẫn có thể qua N2–N7. Tôi đo `refs/heads/a..b@<HEAD>` qua regex, `git check-ref-format` rc 1, bộ thu trả `spec_ref_sai`. Bảng cũng thiếu ca phân biệt commit/tree, mode, đường dẫn bẩn, khóa thiếu với `null`, và nguồn fallback. | Bổ sung ma trận đối chứng cho từng điều kiện Q1, gồm ref qua regex nhưng Git bác, OID tree, symlink, đường dẫn bẩn, khóa tùy chọn và hai nguồn có nội dung khác nhau. Mỗi nhánh chặn cần ca giết đột biến tương ứng. |
| F04 | `acceptance-observation` | **P2** | 67–73 | N1 lấy tổng N/N làm bằng chứng cho một hành vi cụ thể. N3 chỉ đòi vắng thông báo. N6 chỉ đòi có thông báo miễn. N7 với fixture D4 hiện có thêm mỗi `spec_ref` sẽ nhận `khong_doc_duoc_dac_ta` vì thiếu `spec_hash` và `spec_path`. Ngoài ra cổng thực in `THIẾU  D4` và `MIỄN  D4` với **hai khoảng trắng** bên trong. | Quy định fixture nền hợp lệ, đầu ra đúng kênh, rc và kết luận cuối. N7 dùng cùng lease đầy đủ cho hai phép đo độc lập. N6 kiểm cả hiệu lực miễn và đối chứng miễn sai neo. Chuẩn hóa cách so khoảng trắng. |
| F05 | `windows-m3-evidence` | **P2** | 75 | N9 chỉ yêu cầu ca mới đạt và không đỏ mới. ADR-0060 M3(a)–(c) đòi hai SHA cùng máy trong một lệnh, tập ID và kết quả đầy đủ, xử lý `skipped`/`not_run`, đối chiếu tập đỏ và quyết định chủ kho khi đỏ trong write set. Harness tại `packet_loop_test.py:12723–12734` còn loại `BoQua` khỏi mẫu số N/N. | Ràng buộc N9 trực tiếp với toàn bộ M3(a)–(c), giữ kết quả từng ID trên cả hai SHA và bằng chứng Windows thật bổ sung cho CI. |
| F06 | `baseline-population-evidence` | **P3** | 30–35, 48 | Workspace có 1.110 ref thuộc hai nhóm khai báo, 1.205 blob lease phân biệt. Quét bằng `doc_yaml` đo được 598 blob có ref, 361 sai dạng, 80 issue, cao nhất #1599, 46 blob không đọc được. Không tái lập được tổng 1.627/1.557/853/425/100. Hơn nữa, đếm mọi blob sai không chứng minh workflow đã chặn từng packet vì `tim_lease` còn loại bản cũ và chọn lease cuối. | Ghi snapshot ref, lệnh, bộ đọc YAML, số blob bỏ qua và giới hạn suy luận. Tách thống kê lịch sử khỏi số packet thực sự bị chặn. Bỏ khẳng định tuyệt đối nếu thiếu readback. |

## 3. Đối chiếu mục 1 và Q1

**Xác nhận lỗi nền chính.** `cmd_kiem_dong_wp` tại `.claude/dev/packet_loop.py:4353–4408` không kiểm `spec_ref`, `spec_sha256_required`, `spec_path` hay byte đặc tả của lease. `spec_hash` ở D1 là trường của biên bản M8.

Tôi đọc được blob lease thật `2378c1aedc14d83732b4f0bf93712fe7b63152b5` của `wp1554-r5-g1-claude`, đúng chuỗi sai dạng mà đặc tả trích.

Phép thử trong bộ nhớ dùng lease đó, M8 dựng hợp lệ và cô lập D2b/D5 để đo riêng D4 cho kết quả sau.

| Đầu vào | Bộ thu `doc_dac_ta` | Cổng tay hiện tại |
|---|---|---|
| Lease #1554 r5 | `DO/spec_ref_sai` | rc 0, `ĐÓNG ĐƯỢC WP` |
| `spec_ref: null` | `DO/spec_ref_sai` khi các trường trước hợp lệ | rc 0 |
| Lease thiếu hash/path | `KHONG_DO_DUOC` | rc 0 |
| Lease chưa hết hạn | — | rc 12, `THIẾU  D4 lease:` |

Đây là phép đo cô lập trên SHA được giao. Hai workflow run lịch sử và comment miễn của #1554 chưa được xác minh độc lập trong workspace.

### Luật cần chốt cho Q1

| Điều kiện | Luật thực tế của bộ thu | Đánh giá r1 |
|---|---|---|
| Không có khóa `spec_ref` | Bộ thu vẫn kiểm hash/path, tìm lần lượt head hợp lệ, commit lease, master | Q1 trả `None` phù hợp mục tiêu tương thích D4. Cần ghi rõ ngoại lệ này khi tuyên bố tương đương. |
| `spec_hash` | Chuỗi đúng `[0-9a-f]{64}` | Thiếu |
| `spec_path` | Chuỗi bằng chính nó sau `strip()`, không `\`, không ký tự điều khiển `00–1f`, `7f–9f`, không thành phần rỗng, `.` hoặc `..` | Chưa đủ cụ thể |
| `spec_ref` | Kiểu chuỗi, `fullmatch` đúng regex mục 1, có khóa nhưng `null` là sai | Regex đúng, thiếu ràng buộc kiểu tường minh |
| `check-ref-format` | Kiểm phần ref, rc 0 đạt, rc 1 sai ref, lỗi Git khác là không đo được | Đúng ý chính |
| `spec_sha256_required` | Vắng được phép, có thì phải bằng `spec_hash` | Mơ hồ |
| Đọc nguồn | Chỉ commit OID ghim, tệp thường, literal path, SHA-256 byte gốc | Thiếu điều kiện F01 |
| Ref còn tồn tại trên máy chủ | Bộ thu không đòi ref còn tồn tại hoặc đang trỏ tới OID ấy | Không thêm điều kiện này |

Đã đo ref tên không tồn tại nhưng đúng định dạng, ghim HEAD, blob đúng băm và không có `spec_sha256_required` thì bộ thu vẫn nhận.

## 4. Q2, fixture và miễn D4

**Không tìm thấy fixture hiện có của `kiem-dong-wp` mang `spec_ref`.**

- `_d1106_kho` tại `packet_loop_test.py:9466–9495` tạo lease chỉ có `lease_id`, `packet_id`, `generation`, `lease_until`.
- `_d1106_chay`, các ca D2b và `_mdw_ca` dùng lại fixture này. Ca YAML thô ở dòng 9589 cũng không có ref.
- Các vị trí có `spec_ref` trong tệp test thuộc các luồng khác, gồm #1187 và #1174.

Vì vậy, nếu giữ nhánh trả `None` khi vắng khóa, chưa thấy ca D4 hiện hữu nào phải sửa fixture. Có thể cập nhật mục 7 bằng kết quả rà soát này. Chưa có mã mới để đo hồi quy thực thi.

**Q2 tương thích cơ chế miễn hiện hành** với ba điều kiện triển khai sau.

1. Đặt lời gọi trong `if not sai` tại dòng 4375, độc lập với kết quả kiểm lease D4 cũ.
2. Nối lý do thô `D4 spec_ref: …` vào `thieu`, để bộ in hiện tại thêm `THIẾU` hoặc `MIỄN`.
3. Giữ nguyên `MIEN_MA_D`, bảng phụ thuộc và neo `merge_commit`.

Tôi gọi trực tiếp `_ap_mien` với hai lỗi `D4 lease:` và `D4 spec_ref:`. Miễn D4 loại cả hai khỏi danh sách thiếu, in hai dòng miễn và ghi mã `D4` đúng một lần. Khi D1 hỏng và chỉ miễn D1, danh sách thiếu vẫn có `D4: không chạy vì D1 không đạt`.

Q4 phân biệt đúng hai đường miễn. Bộ thu gọi `doc_dac_ta` ở dòng 811 trước khi thu `mien_cong` ở dòng 813. Miễn D4 không vượt qua lỗi ref của bộ thu.

## 5. Kiểm từng ca nghiệm thu

| Ca | Đánh giá | Phản chứng cần chốt |
|---|---|---|
| N1 | Chưa đủ | Ca riêng không ref, thiếu cả hash/path như fixture cũ, rc 0 và không có lỗi ref. Ép kiểm cả lease không ref phải làm ca đỏ. |
| N2 | Đủ để bắt bỏ lời gọi | Giữ các trường khác hợp lệ. Đòi rc 12 và đúng lý do ref. Thêm ca riêng cho `check-ref-format`. |
| N3 | Chưa đủ | Đòi rc 0, dòng đóng thành công. OID ghim chứa bản đúng, HEAD chứa bản khác. Đột biến đọc HEAD phải đỏ. |
| N4 | Đúng hướng | Tách hai ca, mỗi ca chỉ sai một phép so. Đòi rc 12 và lý do tương ứng. Bỏ từng phép so phải giết đúng ca. |
| N5 | Chưa đủ chặt | Đòi rc 12, đúng dòng `KHÔNG ĐO ĐƯỢC`. Để HEAD có bản đúng nhằm bắt fallback. Thêm đối chứng OID tồn tại nhưng sai kiểu. |
| N6 | Chưa đủ | Miễn hợp lệ phải rc 0, có `CÓ MIỄN: D4`, không còn `THIẾU D4`. Sai neo hoặc sai tác giả phải rc 12. |
| N7 | Có nguy cơ đo sai nhánh | Dùng cùng lease đầy đủ. Gọi `doc_dac_ta` và cổng tay độc lập. Đột biến chỉ thay ref thành hợp lệ phải đổi kết quả cả hai phía. |
| N8 | Phù hợp tiêu chí delta | So danh sách diagnostic trên nền và ứng viên, tránh chỉ so số lượng. |
| N9 | Thiếu điều kiện M3 | Sửa theo F05. |

Đặc biệt, N7 không thể dựa vào việc bộ thu tự gọi cổng sau khi phát hiện ref sai. Luồng `quyet_dinh` dừng trước `goi_cong` trong trường hợp đó.

## 6. Write set, trần, Windows và H1

| Hạng mục | Kết luận |
|---|---|
| Write set | **Phù hợp.** Hai tệp đủ cho hàm D4 và test. N7 có thể đọc hoặc gọi bộ thu hiện hữu mà không sửa nó. |
| Review Class | **`sensitive` đúng.** Gọi `_tinh_lop_tu_write_set` cho từng tệp và cả tập đều trả `sensitive`. Áp assurance §8. |
| Trần 250 dòng thêm | **Phù hợp.** Chặt hơn trần ADR-0053 và cả trần cũ ADR-0044. Chưa có diff triển khai để xác nhận thực đạt. |
| H1 | **Đạt.** Dòng 17 đúng `# kiem-dong-wp-spec-ref r1 — <tên>`. Gọi `_spec_merge` với lease kiểm thử ghim HEAD trả đúng byte đặc tả. |
| M9 | Diff triển khai dự kiến chạm `.claude/dev/**`, nên `full_mutant_audit` bắt buộc trước merge theo M9. |

### Phân loại Windows theo đúng thứ tự M3

1. **Bước 1 không khớp.** Packet không thuộc làn lưu trữ M8.
2. **Bước 2 khớp.** Đặc tả khai `windows: required` tại dòng 13. Cả hai tệp triển khai cũng thuộc `.claude/dev/**`.

**Dừng tại bước 2. Windows = `required`.** Không xét miễn tài liệu ở bước 3. Tôi gọi `_phan_loai_windows` trên chính diff `HEAD^..HEAD` chỉ có tệp Markdown và nhận `required`.

## 7. Bảng lớp — ADR-0068 Q1, PROTOCOL §8.3

Nguồn chung cho mọi lớp là review `dac_ta`, lượt 1, SHA `77f762cf368c160c6a97263ad1357a79e1dd4f27`.

| class_slug | Finding IDs | Trạng thái | Mức cao nhất mở | Phạm vi quét, cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---|
| `spec-ref-source-semantics` | F01, F02 | Mở | P1 | Đã đối chiếu Q1–Q4 với `_duong_sach`, `doc_blob`, `doc_dac_ta`, `_spec_merge`. Chốt đầy đủ hợp đồng nhánh có ref. Đóng khi ma trận đầu vào cho kết quả tương ứng bộ thu và ngoại lệ legacy được ghi rõ. |
| `spec-ref-acceptance-coverage` | F03 | Mở | P2 | Đã quét N1–N7 và các đối chứng hiện hữu của bộ thu. Bổ sung ca phân biệt từng nhánh. Đóng khi bỏ từng chốt đều có ca đích bắt được. |
| `acceptance-observation` | F04 | Mở | P2 | Đã quét N1–N9, fixture, định dạng stderr, rc và luồng miễn. Chuẩn hóa điều kiện quan sát. Đóng khi từng ca phân biệt được đúng nguyên nhân, kể cả lỗi fixture hoặc chết trước nhánh đích. |
| `windows-m3-evidence` | F05 | Mở | P2 | Đã đối chiếu khai báo Windows, N9, classifier và harness với M3(a)–(c). Đóng khi đặc tả ràng buộc đủ bằng chứng và không cho phép skip thành đạt. |
| `baseline-population-evidence` | F06 | Mở | P3 | Đã quét hai namespace ref cục bộ, blob lease, nguồn #1554 và logic chọn lease cuối. Đóng khi số liệu tái lập được hoặc giới hạn được khai rõ và bỏ suy luận vượt bằng chứng. |

**Tổng cộng 5 lớp mở, 6 finding.** Lượt đầu, chưa có finding cũ để đối chiếu.

## 8. Biên bản phép đo và giới hạn

| Trạng thái | Lệnh hoặc phép đo | rc và bằng chứng |
|---|---|---|
| `passed` | `git rev-parse HEAD 'HEAD^{tree}'`, `git diff --numstat HEAD^ HEAD`, `git status --porcelain=v1 --untracked-files=all --ignored=matching` | 0, đúng SHA/tree, `85 0`, cây sạch |
| `passed` | `sha256sum ops/specs/kiem-dong-wp-spec-ref-r1.md` | 0, băm như mục 1 |
| `passed` | `python -B -` với probe `doc_dac_ta`, `_ap_mien`, `cmd_kiem_dong_wp`, `_spec_merge`, classifier | 0, kết quả dương và âm như trên. Git của bộ thu dùng pipe trong bộ nhớ để tránh tạo tệp tạm. |
| `passed` | `git for-each-ref` và `python -B -` với `_quet`, `doc_yaml`, regex và `check-ref-format` | 0, số liệu tại F06 chỉ đại diện tập ref cục bộ |
| `failed` | `python -B -m ruff check --no-cache --select F .claude/dev/packet_loop.py .claude/dev/packet_loop_test.py --statistics` | 1, Ruff 0.17.8 báo 16 lỗi nền. So JSON từng tệp trên hai SHA có cùng diagnostic, delta 0. |
| `skipped` | Không có phép đo đã chạy nào được tính đạt từ trạng thái skip | — |
| `not_run` | Toàn suite, mutant của bản vá, Windows thật, CI, Ruff pin/probe contract | Chưa có bản triển khai. Không cấp bằng chứng pass cho các gate này. |
| `not_measured` | Hai workflow run lịch sử, readback miễn #1554, snapshot đủ 1.627 ref | Không đủ dữ liệu trong workspace để xác nhận độc lập |

**Chốt lượt 1.** Lỗi nền là có thật, hướng đưa phép kiểm vào D4 phù hợp, H1 và phân loại packet đạt. F01–F05 còn mở nên chưa đạt ngưỡng approval của ADR-0060 M1.

KET_LUAN: request_changes

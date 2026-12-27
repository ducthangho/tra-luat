# VERDICT — `kiem-dong-wp-spec-ref-3` r1 · lượt 1 · Issue #1985

**Đề nghị sửa đặc tả trước khi đóng băng.** Còn 1 P2 và 1 P3 thuộc hai lớp kế thừa. Hướng chuyển việc đánh giá độ đủ của đột biến sang review mã là khả thi. Điểm chặn là N3 chưa phân biệt được bằng chứng của workflow M9 với phép đo đột biến trên mã mới.

## 1. Neo review

| Thuộc tính | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| `reviewed_sha` | `592da85fedd9c79ae73c1a5182a0a3a777f3240d` |
| Tree | `894c756de81e2ca89ff96f10e9c4c30b4ae293ef` |
| `continuation_base` | `208b803df8d413d38f8573ee4e435879140b2f1f` |
| Đặc tả | `ops/specs/kiem-dong-wp-spec-ref-3-r1.md` |
| Blob Git | `9b14f1be13783ab154fd270319747a7e71e0d12c` |
| SHA-256 | `4dc61916995d9b18476cab640a528f99d3a9d685873b6e335dd64b44ebd0e7eb` |
| Revision | 1, `nhap` |
| Review Class | `sensitive`, khớp classifier |
| Reviewer | `openai_codex / codex_service / machine` |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, sandbox read-only |
| Windows | **`required`** |

Đã đối chiếu [Issue #1985](https://github.com/ducthangho/tra-luat/issues/1985) và [mục sổ quyết định tách lần hai](https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8108138527). SHA và băm đặc tả khớp.

Ref tiền nhiệm đã trỏ đúng `131f790b2abd936169412bf872c6b0214b055c5d`. Tôi đọc trực tiếp ba verdict bằng `git show` và đọc thêm ba verdict của packet đầu tại `7937c91ee390819824282222c645c9739e6f0c38`. Không cần fetch.

Đây là review đặc tả trước thi công. Chưa có generation, lease thi công hoặc mã ứng viên để nghiệm thu. Model và effort phục vụ theo receipt launcher là `KHONG_DO_DUOC`.

## 2. Bảng finding

| ID | class_slug | Mức | Vị trí | Finding và đề xuất |
|---|---|---|---|---|
| F03 | `spec-ref-acceptance-coverage` | **P2** | N3, dòng 111–114 | N3 yêu cầu `full_mutant_audit` trên helper và đoạn D4 mới, nhưng workflow M9 hiện hành không chạy bảng đột biến của `packet_loop_test.py`. Cần tách nghĩa vụ M9 khỏi phép đo độc lập của reviewer mã, buộc ghi bằng chứng đột biến trên exact SHA và kết quả xử lý mọi đột biến sống hoặc chưa đo được. |
| F10 | `acceptance-observation` | **P3** | N2, dòng 103–110 | Ánh xạ ngoại lệ NUL đã đúng. Tuy nhiên câu yêu cầu hàng NUL và đối chứng `\x01` vẫn cho phép cả hai hàng bị bác ngay tại regex. Cần chốt hai hàng cùng tiền điều kiện hợp lệ, chỉ khác ký tự đang xét, với hai kết luận mong đợi phân biệt. |

## 3. F03 — N3 và phạm vi thực tế của M9

Tôi đã lần theo cả đường chạy CI, registry, bộ chia mảnh và harness đột biến.

| Nguồn | Kết quả tự đo |
|---|---|
| `.github/workflows/ci-dot-bien-du.yml:86–91` | Chạy `ci_dang_ky_test.py --chay` |
| `.claude/dev/ci_dang_ky_test.py:108–115,1395–1414` | `packet_loop_test.py` thuộc `DA_NOI`, vắng trong `MOI` |
| `ke_hoach(None, manh="ops/nhanh_don_duoc_test.py")` | Không có `packet_loop_test.py` |
| `.github/workflows/ci.yml:1135–1137,1190` | Chạy các mảnh ca nền, tách bảng đột biến sang workflow khác |
| `.github/workflows/packet-loop-dot-bien.yml:3–9,44–45` | Workflow riêng chạy bảng đột biến qua `PACKET_LOOP_DOT_BIEN` |
| `.claude/dev/packet_loop_test_manh.py:71–86` | Khi không chọn pha đột biến, tập đột biến chạy là rỗng |

Kết quả probe Python, rc 0:

```text
test in DA_NOI MOI plan True False False
W paths []
workflows with runner: ['ci.yml', 'packet-loop-dot-bien.yml']
```

Do đó, ngay cả khi Executor đăng ký đột biến mới vào `MUTANTS` trong write set, biên nhận M9 xanh vẫn chưa chứng minh các đột biến ấy đã chạy. Đột biến do reviewer tự dựng trong scratch càng cần bằng chứng riêng.

Tôi cũng thử trong bộ nhớ hai biến thể trên logic bộ thu để kiểm tra khả năng phân biệt của phép đo.

| Biến thể | #1554 | Ref hợp lệ | Ref `a@b` | Ref `a..b` |
|---|---|---|---|---|
| Nguyên bản | `spec_ref_sai` | Nhận | `spec_ref_sai` | `spec_ref_sai` |
| Bỏ riêng điều kiện cấm `@` | `spec_ref_sai` | Nhận | Nhận | `spec_ref_sai` |

Đây là ví dụ cho thấy vì sao quyết định giao reviewer mã tự dựng đột biến có giá trị. Tôi không yêu cầu đưa danh mục đột biến trở lại đặc tả.

**Phép kiểm đóng F03** là N3 quy định được hai nghĩa vụ độc lập:

1. Reviewer mã tự xác định phạm vi đột biến trên Q1–Q2, chạy trên test thật của exact SHA, ghi nguyên bản, biến thể, ca phân biệt, kết quả và đối chứng. Mọi đột biến sống, tín dụng giả hoặc chưa đo được phải có kết luận xử lý trong verdict mã.
2. Chạy `full_mutant_audit` theo đúng phạm vi và cơ chế bằng chứng M9/K7 hiện hành trước merge.

Cách này giữ nguyên write set và quyết định của chủ kho. Không cần sửa workflow.

**ADR-0069 Q2:** Việc tính finding đột biến sống vào vòng review mã là đúng. Các trần năm vòng review mã, năm lời gọi Codex review mã và các trục review đặc tả vẫn độc lập. Không cần tạo thêm một vòng review đặc tả để duyệt danh mục đột biến.

## 4. F10 — NUL, ngoại lệ và tính phân biệt của N2

Tôi đưa dữ liệu qua cả `doc_yaml` và `_yaml_cay`, xác nhận hai bộ đọc dựng cùng giá trị. Tôi giữ logic `doc_dac_ta`, `git` và `quyet_dinh` của bộ thu, thay phần tệp tạm và readback bằng adapter trong bộ nhớ. Git được gọi thật trên checkout chỉ đọc.

| Đầu vào | `doc_dac_ta` | `_git_do` | Quyết định bộ thu |
|---|---|---:|---|
| Ref chứa `\x00` | `ValueError` | −1 | `KHONG_DO_DUOC/loi_bat_ngo` |
| Ref chứa `\x01` | `Do(spec_ref_sai)` | 1 | `DO/spec_ref_sai` |
| Ref chứa surrogate `U+D800` | `UnicodeEncodeError` | −1 | `KHONG_DO_DUOC/loi_bat_ngo` |
| Path chứa surrogate `U+D800` | `UnicodeEncodeError` | −1 | `KHONG_DO_DUOC/loi_bat_ngo` |
| Path chứa NUL | `KhongDoDuoc` | Không tới Git | `KHONG_DO_DUOC/khong_doc_duoc_dac_ta` |
| Hash chứa NUL | `KhongDoDuoc` | Không tới Git | `KHONG_DO_DUOC/khong_doc_duoc_dac_ta` |
| Ref dài 135.052 ký tự | `KhongDoDuoc` | −1 | `KHONG_DO_DUOC/git_loi` |

### Giới hạn bắt ngoại lệ

**Đạt đối với các đường vận chuyển Git đã kiểm tra.**

`packet_loop.py:2614–2625` đã bắt `OSError`, `subprocess.SubprocessError` và `ValueError`, trả `(-1, b"")`. `UnicodeEncodeError` là lớp con của `ValueError`.

Vì thế helper kiểm rc đúng Q1 đã xử lý được các ca trên. Việc bắt thêm `ValueError` và `OSError` quanh `_git_do` là dư ở implementation hiện hành nhưng an toàn. Không có căn cứ yêu cầu bắt rộng `Exception`.

Câu về mọi lease YAML nên được hiểu trong phạm vi mapping đã qua bộ đọc của `cmd_kiem_dong_wp`. Lỗi dựng YAML trước D4 thuộc đường xử lý hiện hữu.

### Phản chứng còn lại

Tôi đo số lần gọi Git và thử biến thể bác NUL ngay bằng `spec_ref_sai`.

| Phần tên nhánh | Số lần gọi Git của bộ thu | Nguyên bản | Biến thể bác NUL sai |
|---|---:|---|---|
| `a\x00b` | 1 | `KHÔNG ĐO ĐƯỢC` | `spec_ref_sai` |
| `a\x01b` | 1 | `spec_ref_sai` | `spec_ref_sai` |
| `a@\x00b` | 0 | `spec_ref_sai` | `spec_ref_sai` |
| `a@\x01b` | 0 | `spec_ref_sai` | `spec_ref_sai` |

Hai hàng cuối vẫn có chính xác cặp ký tự N2 yêu cầu và hai phía vẫn đồng nhất. Tuy nhiên biến thể sai còn sống vì ký tự `@` làm regex bác trước.

**Phép kiểm đóng F10:** yêu cầu cặp ref hợp lệ ngoài đúng một ký tự thay đổi, những trường trước Q1.3 cùng đạt, hàng NUL cho `KHÔNG ĐO ĐƯỢC`, hàng `\x01` cho `spec_ref_sai`. Ngoại lệ bất ngờ ở fixture hoặc ở hàng dự kiến nhận phải được báo riêng, tránh hợp thức hóa lỗi thiết lập bằng nhánh ánh xạ ngoại lệ.

## 5. Đối chiếu Q1 với bộ thu

**Đạt về hợp đồng hành vi.**

Đã đối chiếu `ops/kiem_dong_wp_gate.py:68–73,134–148,338–347,370–395`.

| Điều kiện | Kết quả |
|---|---|
| Vắng khóa `spec_ref` | Ngoại lệ chủ ý được ghi rõ |
| Q1.1 | Khớp kiểu chính xác, `fullmatch`, 64 hex thường |
| Q1.2 | Khớp `_duong_sach`, `strip`, hai dải điều khiển và thành phần đường dẫn cấm |
| Q1.3 | Khớp regex, kiểu chuỗi và phân biệt rc 0, 1, khác |
| Q1.4 | Khớp khóa vắng, bằng, khác và `null` |
| Q1.5 | Khớp OID duy nhất, commit, literal path, một entry, mode blob, rc và SHA-256 |

Đã thử thêm `null`, bool, số nguyên, danh sách, mapping, bytes, số thực và chuỗi có LF cuối trên từng trường. Không thấy lệch phân loại.

Các phép đo thứ tự quyết định:

| Đồng thời hỏng | Kết quả |
|---|---|
| Path bẩn và ref sai | `KhongDoDuoc` |
| Ref sai và required hash lệch | `spec_ref_sai` |
| Required hash lệch và OID vắng | `spec_hash_lech` |
| OID vắng, required hash đúng | `KhongDoDuoc` |
| Blob có thật, băm lệch | `spec_hash_lech` |

Đã đọc thành công blob thật mode `100644`, `100755` và bác thư mục `040000`. Checkout tại SHA này không có symlink `120000` để đo trực tiếp.

Thứ tự trình bày `strip()` và `_duong_sach` trong Q1.2 khác thứ tự gọi của bộ thu. Hai phép thuần, cùng kết luận lỗi. Không mở finding.

## 6. N1, Q2 và hồi quy D4

**Đạt về cấu trúc và khả năng quan sát.**

Đã đọc blob lease thật #1554 `2378c1aedc14d83732b4f0bf93712fe7b63152b5`. Bộ thu trả `spec_ref_sai`. Nếu chỉ thêm chuỗi ref ấy vào fixture thiếu `spec_hash` và `spec_path`, kết quả là `KhongDoDuoc`. N1 yêu cầu đúng mã nên phát hiện được lỗi dựng fixture này.

Tôi chạy `cmd_kiem_dong_wp` trong bộ nhớ, bổ sung lời gọi mô phỏng Q2 bằng logic bộ thu, giữ kiểm D3 bằng Git thật, kiểm lease D4, phân tích miễn, định dạng đầu ra và rc. Mô phỏng I/O, D2b và D5.

| Tình huống | rc | THIẾU D4 | MIỄN D4 | `CÓ MIỄN: D4` |
|---|---:|---:|---:|---:|
| Vắng khóa ref | 0 | 0 | 0 | 0 |
| Ref hợp lệ | 0 | 0 | 0 | 0 |
| Chỉ lỗi #1554 | 12 | 1 | 0 | 0 |
| Chỉ lỗi lease | 12 | 1 | 0 | 0 |
| Lỗi kép | 12 | 2 | 0 | 0 |
| Lỗi kép, miễn đúng | 0 | 0 | 2 | 1 |
| Lỗi kép, miễn sai neo | 12 | 2 | 0 | 0 |
| Lỗi kép, miễn sai tác giả | 12 | 2 | 0 | 0 |

Cả tám tình huống đều đạt assertion stdout/stderr tương ứng với rc.

Các biến thể bỏ kiểm spec, luôn báo `spec_ref_sai` và luôn báo `KHÔNG ĐO ĐƯỢC` đều tạo khác biệt quan sát được bằng các ca N1.

`_doc_mien_cong` và `_ap_mien` tại `packet_loop.py:3506–3544` xử lý nhiều lỗi cùng mã D4, chỉ khử trùng mã trong dòng tổng kết. Q2 không cần thay `MIEN_MA_D`.

Quét AST và các vùng fixture `_d1106_kho`, `_d1106_chay`, D2b, `_mdw_ca`, cùng các test ngoài tệp liên quan đến `kiem-dong-wp`, chưa thấy ca hiện hữu truyền `spec_ref` vào cổng thật mà Q2 sẽ làm đổi kết quả. Hồi quy của implementation tương lai vẫn chưa đo được.

## 7. Mục 5b và ADR-0069

**Đạt Q3 về tập lớp và số lần kế thừa.**

Đếm lại sáu verdict lịch sử:

| class_slug | Packet đầu, số lượt có finding | Packet thứ hai, số lượt có finding | Tổng lượt thực | Số tính theo cơ chế kế thừa cuối packet thứ hai | Mang sang packet này |
|---|---:|---:|---:|---:|---:|
| `spec-ref-acceptance-coverage` | 3 | 3 | 6 | 5 | 2 |
| `acceptance-observation` | 3 | 2 | 5 | 4 | 2 |
| `windows-m3-evidence` | 3 | 0 | 3 | 2 | 2 |
| `spec-ref-source-semantics` | 2 | 0 | 2 | 2 | 2 |
| `baseline-population-evidence` | 2 | 0 | 2 | 2 | 2 |

Mục 5b mang đủ năm lớp, mỗi lớp đúng hai lần. `packet_id` mới và đặc tả mới đúng hướng tách Q3.2.

Có một điểm trình bày cần lưu ý khi chỉnh đặc tả. Cột “lần ở hai packet trước” đang trộn số lượt thực và số tính sau khi áp kế thừa. Hai lớp đầu ghi 5 và 4 theo số đếm có kế thừa, lớp Windows ghi 3 theo số lượt thực. Nên phân biệt hai đại lượng như bảng trên. Điều này không làm sai số khởi đầu của packet mới.

Hai lớp có finding lượt này đều đạt lần xuất hiện thứ ba theo Q4. Mỗi lớp cần mục sổ `xet_lai_cach_lam` mới neo đúng lượt này trước khi tiếp tục vá. Có thể dùng chung một mục sổ nếu đáp ứng Q6.

Chưa chạm dừng cứng Q4.3. Tỷ lệ hội tụ lượt đầu là `N/A`.

### Kiểm lại số đo nền

Quét ref cục bộ bằng `_quet` và `doc_yaml`, giữ Git đọc thật:

| Ref | Blob lease phân biệt | Có `spec_ref` | Sai regex | Issue | Lỗi đọc |
|---:|---:|---:|---:|---:|---:|
| 1.113 | 1.205 | 598 | 361 | 80 | 46 |

Kết quả phù hợp cách giới hạn ý nghĩa thống kê ở mục 1. Không suy số packet thật sự bị chặn từ số blob.

## 8. Write set, trần kích thước và H1

**Trần 450 dòng thêm khả thi có điều kiện.**

- `_tinh_lop_tu_write_set` trả `sensitive` cho từng tệp và cả hai tệp.
- `_d1106_kho` tại `packet_loop_test.py:9466–9496` hỗ trợ kho Git tạm, OID và nhiều mode.
- `_mdw_ca` tại dòng 21195 hỗ trợ fixture miễn D4.
- `_phan_loai_giet` và harness tại dòng 5575, 12790–12837 có sẵn cơ chế phân biệt tín dụng giả, đối chứng và đột biến sống.

Có thể tái sử dụng fixture, tham số hóa ma trận và nhập bộ thu độc lập. Chưa thấy nhu cầu bắt buộc mở rộng write set. Cần đo `git diff --numstat` trên mã thật trước review mã.

Trần kích thước ADR-0053 là trục riêng với bốn trục Q2 của ADR-0069.

**H1 đạt.** `_spec_merge` đọc lại đúng 11.637 byte, khớp `packet_id`, revision, SHA-256 và LF.

```markdown
# kiem-dong-wp-spec-ref-3 r1 — `kiem-dong-wp` kiểm `spec_ref` của lease cuối như bộ thu của workflow đóng WP
```

Ba OID khai ADR-0053, ADR-0055 và ADR-0060 đều có tệp tại commit, vắng tại cha thứ nhất và thuộc first-parent `origin/master` cục bộ.

## 9. Chốt Windows theo ADR-0060 M3

1. **Bước 1 không khớp.** Diff có `ops/specs/kiem-dong-wp-spec-ref-3-r1.md`, ngoài làn lưu trữ M8.
2. **Bước 2 khớp, dừng.** Dòng 13 khai `windows: required`. Hai tệp thi công dự kiến cũng thuộc `.claude/dev/**`.

`_phan_loai_windows` trên diff thật trả `required`. Không xét bước miễn tài liệu hoặc `unknown`.

**Windows = `required`.**

N5 dẫn đúng M3(a)–(c), M4 và xác định mọi ca mới là bắt buộc. Chưa chạy Windows thật. Không áp ngoại lệ M3(a.1) của #1748.

## 10. Bảng lớp lượt 1

Nguồn lượt này là `592da85fedd9c79ae73c1a5182a0a3a777f3240d`. Nguồn lịch sử gần nhất là verdict tiền nhiệm lượt 3 trên `7cbb6102aa320b82c33f5dab68e55d9f871295fe`, lưu tại `131f790b2abd936169412bf872c6b0214b055c5d`.

| class_slug | Finding IDs | Trạng thái | Mức cao nhất mở | Lần tính cả kế thừa | Cách vá chung và phép kiểm đóng lớp |
|---|---|---|---|---:|---|
| `spec-ref-acceptance-coverage` | F03 | Mở | P2 | 3 | Tách bằng chứng review đột biến trên mã thật khỏi biên nhận M9. Kiểm lại đường chạy registry, workflow và nghĩa vụ ghi kết quả từng đột biến tại review mã. |
| `acceptance-observation` | F10 | Mở | P3 | 3 | Ràng buộc tiền điều kiện và kết luận độc lập của cặp NUL, `\x01`. Kiểm biến thể bác NUL sai phải bị phát hiện và ca bị regex che không được tính. |

**Tổng cộng 2 lớp mở, 2 finding mở, 0 P0, 0 P1, 1 P2, 1 P3.**

Ba lớp kế thừa còn lại không phát sinh finding trong lượt này. Đây là lượt đầu của `packet_id` mới, `doi_chieu` theo Q5 là rỗng.

## 11. Biên bản phép đo

| Trạng thái | Lệnh hoặc phép đo | rc và bằng chứng |
|---|---|---|
| `passed` | `git rev-parse HEAD HEAD^{tree}` | 0, đúng SHA và tree đầu/cuối |
| `passed` | `git show`, `git cat-file`, `sha256sum` | 0, đọc đủ sáu verdict lịch sử, blob #1554 và đặc tả |
| `passed` | `git diff --check HEAD^ HEAD` | 0 |
| `passed` | `git diff --numstat HEAD^ HEAD` | 0, một tệp đặc tả, 141 dòng thêm |
| `passed` | `git diff --exit-code HEAD^ HEAD --` trên ba tệp mã liên quan | 0, mã nền không đổi |
| `passed` | `python -B` kiểm classifier, `_spec_merge`, `_phan_loai_windows`, AST, OID | 0, kết quả tại mục 5–9 |
| `passed` | `python -B` kiểm `loi_ruff_ci()` | 0, ba hợp đồng, không lỗi |
| `passed` | `python -B` đo YAML, Git, `doc_dac_ta`, `quyet_dinh` | 0, tái hiện ngoại lệ và phản chứng F10 |
| `passed` | `python -B` đo tám tình huống D4 trong bộ nhớ | 0, đủ tám kết quả và assertion |
| `passed` | `python -B` kiểm `DA_NOI`, `MOI`, `ke_hoach` và biến thể trong bộ nhớ | 0, xác nhận cơ chế F03 |
| `passed` | `git for-each-ref`, `_quet`, `doc_yaml` | 0, 1.205 blob phân biệt |
| `failed` | Không có lệnh kiểm thất bại | — |
| `skipped` | Không có | — |
| `not_run` | Hồi quy mã triển khai, bare Ruff N4, Windows thật, CI, `full_mutant_audit`, numstat triển khai | Chưa có mã ứng viên |

Snapshot đầu/cuối của tracked, index, untracked và ignored đều sạch. Không sửa tệp, cập nhật ref, ghi Issue hoặc gọi LIVE. Các phản chứng trong bộ nhớ là bằng chứng review đặc tả, chưa chứng minh implementation tương lai đạt nghiệm thu.

KET_LUAN: request_changes

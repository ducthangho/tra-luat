# Review mã wp2188 r3 — lượt 1

**Approve.** Không phát hiện finding P0–P3 trong phạm vi được giao.

Đã ghi [ket-qua.json](sandbox:/tmp/claude-0/s/589887527048/scratchpad/rv88/runs/8b104472/ket-qua.json). Validator `kiem-verdict` trả **HỢP LỆ**, rc 0.

## A. Bảng finding

| ID | Mức | class_slug | Tệp và dòng | Sai gì, tái hiện, cách vá |
|---|---|---|---|---|
| — | — | — | — | Không phát hiện finding mới hoặc tái mở. |

## B. Bảng lớp

| class_slug | Finding lượt này | Cao nhất còn mở | Trạng thái | Bằng chứng |
|---|---|---|---|---|
| `acceptance-observation` | Không | — | Không tái mở | G1, G2, A3 và chín đột biến đều đạt yêu cầu. |
| `nghiem-thu-ket-qua-chay` | Không | — | Không tái mở | Kết quả thực đo phù hợp giới hạn nghiệm thu r3. |

Đây là lượt review mã đầu tiên. Theo ADR-0069 Q5, `bang_lop` và `doi_chieu` trong JSON đều rỗng.

## C. Đã đo và giới hạn

### Định danh

| Hạng mục | Giá trị |
|---|---|
| Reviewed SHA | `02b3c8420d8dc42430f0d985f1e1a8f39be65c0b` |
| Tree | `e340df420e7da9cd2f659ff24672c1a430271015` |
| Base | `60404e6a4815962d81a3a197362996f137bd251d` |
| Revision/generation | r3/g1 |
| Review Class | `sensitive` |
| Lease | [wp2188-r3-g1-claude](https://github.com/ducthangho/tra-luat/issues/2188#issuecomment-8230830462) |

Đã xác minh [quyết định chủ kho](https://github.com/ducthangho/tra-luat/issues/2188#issuecomment-8230441187) giao Claude thi công thay Antigravity. Hai băm SHA-256 của đặc tả và bản vá đều khớp.

### Nghiệm thu

| Phép kiểm | Trạng thái | Kết quả |
|---|---|---|
| A1 · `git diff`, `cmp`, `git diff --check` | `passed` | rc 0, đúng hai blob, +165/+1, bản vá khớp từng byte |
| A2 · khối `a2` | `passed` | rc 0, 80/80 đạt, 0 bỏ qua, 53/53 đột biến đúng tên |
| A3 · khối `a3` | `passed` | 8/8 đường trả rc 1 đúng tên, 3/3 bản hỏng bị bắt |
| A3b · khối `a3b` trên B | `passed` | `gộp: 1`, `nền: 1/1 đạt`, rc 0 |
| A4 · `ci_duong_nhanh_test.py --mot-ca` | `passed` | t100–t103 đều rc 0 |
| `idiom_py_test.py` | `passed` | rc 0, 7/7 ca, 9/9 đột biến |
| `packet_loop.py doctrine-scan` | `passed` | rc 0, 21 tệp sạch |
| Ruff pin/probe | `passed` | rc 0, 3 hợp đồng, 0 lỗi |
| Ruff 0.17.8 `check --no-cache --select F` | `failed` | B và T cùng rc 1, cùng 13 lỗi, không tăng |

**Giới hạn môi trường A2.** Hai lượt đầu bị dừng rc 137 do áp lực bộ nhớ. Một lượt thu gọn thiếu fixture PR #1440, đạt 79/80 và được dừng. Lượt hoàn chỉnh dùng sparse checkout đúng SHA, giữ các fixture cần thiết và dọn dữ liệu tạm sau từng đột biến đã chấm. Khối nghiệm thu giữ nguyên.

### Phản chứng độc lập

- G1 đạt 140/140 và G2 đạt 10/10 phép thử trùng tên. Không ca nào chạy trước khi báo lỗi.
- Cả 32 lượt mảnh bằng cờ hoặc biến môi trường đều bắt tên trùng. Gom sổ sạch đạt với 16 bản ghi và 2.112 ca bắt buộc.
- Chín `t2188_*` đều làm đỏ đúng ca đích bằng `AssertionError`, mỗi đột biến giữ xanh ba đối chứng. Lỗi giàn `OSError` và `RuntimeError` đều bị phân loại `TIN_DUNG_GIA`.
- Đảo thứ tự hai ca mới, thay môi trường CI và chạy lặp đều khôi phục `CASES`, `os.environ`, `sys.path`, `sys.argv`. Không thấy dữ liệu tạm sót ngoài fixture của hai ca mới. Các đối chứng cũ có tạo thư mục `tl-doctor-*`.
- Bộ chọn lượt đêm phân mỗi đột biến mới vào đúng một mảnh. Đã kiểm tra cả 13 mỏ neo đột biến hiện có của bộ chia mảnh.

### Chưa chạy

`not_run` gồm selftest trọn bộ, launcher_test trọn bộ, toàn sổ ca, toàn bảng đột biến, Windows, full mutant audit, CI PR và CI hậu merge. Chưa có bằng chứng `gate-packet-loop` trên PR.

Môi trường Linux, Python 3.12.3, Git 2.43.0. Reviewer `openai_codex / codex_cli / machine`, họ `openai`, run `8b104472e53c4ddc841a6b67f322c2cd`. Model và effort phục vụ theo receipt hiện có là `KHONG_DO_DUOC`. Sandbox `workspace-write`.

Snapshot đầu/cuối khớp HEAD, tree, nội dung tracked, index, untracked và ignored. Không quan sát thấy thay đổi trong checkout review giữa hai mốc. Không push hoặc ghi lên GitHub.

## D. Windows theo ADR-0060 M3

1. Diff mã không thuộc làn lưu trữ M8.
2. Khớp `required` vì chạm `.claude/dev/**`. Dừng tại bước này.

**Windows `required`.** Classifier xác nhận M3 `required`, M9 `True`.

Chủ kho đã miễn CI Windows, phép đo Windows và full mutant audit. Chưa thấy dòng miễn neo đúng SHA ứng viên trên #2188 nên chưa ghi `owner_waived`. CI hậu merge vẫn phải chạy và xử lý kết quả đỏ.

Verdict này duyệt mã trên đúng SHA nêu trên. Chưa xác nhận đủ điều kiện merge.

KET_LUAN: approve

# REVIEW MÃ wp2130 — lượt 1

**Approve nội dung hai ADR trên H.** Không phát hiện P0, P1, P2 hoặc P3 mới trong diff. Có hai vướng mắc điều phối ngoài diff cần xử lý trước khi sử dụng verdict để chuyển trạng thái.

## ĐỊNH DANH

| Thuộc tính | Kết quả xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `agent/wp2130-r3-g1-google_antigravity` |
| `reviewed_sha` | `84141ff536eb423b109eec0bb721cb3e05e076f7` |
| Tree H | `eca116e887255f52063f7b3f5accf1c8df542dc8` |
| Base, cha trực tiếp | `82cec991191d436ff5d2133abd31df8851af2cf5` |
| Spec revision | r3 |
| Spec commit | `c7510156e13658c488014fb47ae6741b95ba3a27` |
| Spec blob | `bc61045ff99ce0d0f9b688757e25252bc0d3b7a7` |
| SHA-256 đã kiểm | `679018bbccc077f0c10fbe3fa118621f7836018f636172b7ee92539cdd347efb` |
| Lease commit | `1a8d2f25ec683dd37cc100c9c1a6c506d3206d24` |
| Generation | 1 |
| Review Class | `sensitive` |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Run ID | `2daa1afe17d94cdbb6180ed9d4cec1c5` |
| Sandbox | `workspace-write`, giữ checkout được giao chỉ đọc |

Đã kiểm băm trước khi đọc đặc tả. Fetch trực tiếp nhánh đặc tả từ GitHub và đối chiếu lại cho cùng OID, cùng bytes. `_spec_merge` xác nhận nguồn đặc tả hợp lệ.

[Mission #2139](https://github.com/ducthangho/tra-luat/issues/2139) có event và projection `running`, cùng `plan_hash`. [Lease đăng trên #2130](https://github.com/ducthangho/tra-luat/issues/2130#issuecomment-8178413978) khớp dữ liệu YAML trong Git.

Executor được khai `google_antigravity / gemini / antigravity / machine/local`. Tôi xác minh được nội dung H khớp bản thử. Danh tính thực thi của Executor và model/effort thực phục vụ của Reviewer chưa có đủ biên nhận để xác minh độc lập.

## ĐO

Môi trường Linux, Python 3.13.18, Git 2.43.0, Pandoc 3.1.3, `core.abbrev=7`.

| Phép đo | Lệnh | rc | Kết quả |
|---|---|---:|---|
| N1 | `git checkout --detach <base>` | 0 | Đúng base lease |
| N1 | `git apply /tmp/wp2130-m1/ban-thu.diff` | 0 | Áp sạch |
| N1 | `git add -A` | 0 | Đúng hai tệp |
| N1 | `git write-tree` | 0 | `eca116e887255f52063f7b3f5accf1c8df542dc8` |
| N1 | `git rev-parse H^{tree}` và `cmp` | 0 | Hai cây bằng nhau |
| N2 | `python3 .claude/dev/packet_loop.py adr-song --root .` | 0 | Sạch |
| N2 | `python3 .claude/dev/packet_loop.py doctrine-scan --root .` | 0 | Sạch |
| Strict | `python3 scripts/tl.py doc-claims-check --strict` | 2 → 0 | Đạt sau bổ sung object lịch sử |
| Diff | `git diff --check <base> <H>` | 0 | Sạch |
| N3 | CI PR trên H | — | `not_measured`, chưa có PR |

Dòng kết luận N2 nguyên văn:

```text
adr-song: sạch — 72 ADR trên đĩa, 72 dòng trong §20, khớp 1–1 (tha thiếu trạng thái: ['0016'])
doctrine-scan: sạch — đã quét 21 tệp, 0 chỗ chép doctrine
```

**Strict.** Lần đầu rc 2 vì clone thiếu commit `f4b1b5aeb5fe2cd987b7d452775aaf9ff67cf3cd` được dẫn tại ADR-0060:79. Đã fetch tag `luu-tru/wp1748-t-g2` vào clone tạm, xác nhận đúng commit rồi chạy lại trên H. Kết quả `ok=true`, 139 tệp, 0 lỗi cứng, 394 advisory, không lớp nào bị bỏ qua.

### Phản chứng

| Đột biến trong clone riêng | Kết quả |
|---|---|
| Thay `_Generated` bằng `_Xenerated` | Tree `2c8a3b0265ef5660a920766bac0db3403f46c6db`, N1 phát hiện |
| Làm mất nhãn trạng thái ADR-0069 | `adr-song` rc 9 |
| Đổi khoảng trắng tại `INV-01` | `doctrine-scan` rc 9 |

### Write set

| Tệp | Thêm | Xóa |
|---|---:|---:|
| `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md` | 19 | 2 |
| `docs/adr/0069-dung-som-vong-va.md` | 2 | 1 |
| **Tổng** | **21** | **3** |

Không có tệp ngoài write set. Băm tập đường dẫn khớp lease:

`f8f7d06df22d54095e7acd4cda48dc2539e3e0aa6630faa82644b461e9ac32d1`

Classifier trả `sensitive` cho từng tệp và cả tập. Hai tệp không đổi giữa base soạn đặc tả `848aa39` và base lease.

### Windows — ADR-0060 M3

| Bước | Kết quả |
|---|---|
| 1. Làn lưu trữ M8 | Không khớp |
| 2. Đường dẫn, dòng mã nhạy nền hoặc đặc tả khai `windows: required` | Không khớp |
| 3. Toàn bộ diff là Markdown trong `docs/**` | Khớp, dừng |

**Phân loại M3 theo diff và đặc tả là `not_required`.** `_phan_loai_windows` xác nhận. Đối chứng thêm dòng `windows: required` vào đặc tả cho kết quả `required`. `_cham_m9` trả `False`.

Lease dòng 63 khai riêng `windows: required`. Giữ yêu cầu chặt hơn của lease cho đến khi điều phối giải quyết mâu thuẫn được ghi bên dưới. Không sử dụng lời miễn.

## FINDINGS

**Trong phạm vi mã H có 0 finding mới.**

### Kiểm ngữ nghĩa

- **ADR-0067:212–226.** Hậu tố chính xác dài 58 byte, cắt đúng một lần ở cuối. Chuỗi lệch, phần dư và chữ ký lặp tiếp tục chịu luật đọc thân.
- **ADR-0067:222–223.** Sau khi cắt, trường hợp luật cũ chưa quyết rõ chưa được công nhận. Thân không có chữ ký giữ cách xét cũ.
- **ADR-0067:224–230.** Mốc áp dụng là lần đọc kể từ commit land trên first-parent master, gồm comment cũ. Thời điểm, sửa, bác, hạn, thu hồi và quyết định đã xử lý giữ nguyên. Không phát hiện mâu thuẫn với nguyên tắc không hồi tố.
- **Ba câu trỏ** tại ADR-0067:63,187–188 và ADR-0069:111–112 đều trỏ đúng mục, kể cả sau khi render Markdown. Q6 giữ nguyên năm điều kiện neo.
- Quét 126 tệp Markdown trên mỗi cây base và H. Chỉ ADR-0067 chứa định nghĩa hậu tố mới.

### Bằng chứng tự đo

| Phép thử | Kết quả |
|---|---|
| 14 comment thật trong `do/rb/` | 14/14 còn đúng một khối YAML chứa mapping 12 khóa |
| LF còn lại sau cắt | 8 mẫu không LF, 6 mẫu một LF |
| 464 biến thể thay hoặc xóa một ký tự hậu tố | Không cắt nhầm trên các mẫu thử |
| Chữ ký lặp | Cắt một lần, giữ chữ ký dư |
| Thiếu rào đóng, định nghĩa liên kết sau rào | GFM vẫn có thể hiện một khối. Quy tắc chưa công nhận xử lý đúng trường hợp mơ hồ |
| Hai mục sổ #2130 | Đúng thời điểm, chưa sửa, không thấy dòng bác |

Đã đối chiếu trực tiếp [neo lượt 1](https://github.com/ducthangho/tra-luat/issues/2130#issuecomment-8161325285) và [neo lượt 2](https://github.com/ducthangho/tra-luat/issues/2130#issuecomment-8161749479) với bản lưu. Cả hai khớp. Không áp sớm M1 để công nhận hình dạng neo lượt 1.

### Bàn giao điều phối ngoài diff

Hai vấn đề sau cần xử lý riêng, không yêu cầu sửa hai ADR của H.

1. **Mâu thuẫn về miễn cổng.** [Mission #2139](https://github.com/ducthangho/tra-luat/issues/2139) cấm dùng miễn Windows, full mutant audit và CI hậu merge. Lease dòng 79 lại yêu cầu ghi miễn K6/K7. Đã tính lại `plan_hash` và đối chiếu lease trên GitHub. Điều phối cần thống nhất hồ sơ theo Mission đã duyệt, kiểm lại từng yêu cầu và tránh ghi `owner_waived` khi không có căn cứ.
2. **Thiếu handoff công khai neo H.** Tại `2026-12-29T08:47:28Z`, đọc lại đủ 8 comment và thân [Issue #2130](https://github.com/ducthangho/tra-luat/issues/2130), chưa thấy H, `head_sha`, `tested_sha` hay handoff theo protocol §7. Điều phối cần bổ sung và xác minh hồ sơ trước khi công nhận transition, giữ nguyên thời điểm thực tế.

P3 `W2130-D4-F1` — `day-dac-ta-truoc-approve` của review đặc tả vẫn cần xử lý theo M1. Lượt review mã này không tự đóng hoặc miễn P3 ấy.

## BẢNG LỚP

Đã kiểm lại cả bảy JSON lịch sử bằng `kiem-verdict`, đều rc 0. Nguồn kế thừa là `wp2124` tại `d185db24f62f89398b3a354da353a3457730b497` và bốn lượt đặc tả `wp2130` tại commit nguồn đã nêu.

| `class_slug` | Nguồn | Finding mã lượt 1 | Phép kiểm |
|---|---|---|---|
| `mien-ci-hau-merge-thieu-neo` | wp2124 L1–3 | Không | Diff không sửa thủ tục hậu merge |
| `thieu-chot-tham-quyen-e5` | wp2124 L1–3 | Không | Giữ QĐ2–QĐ5, audit và duyệt merge riêng |
| `kiem-than-sai-bien-rao` | wp2124 L1–3, wp2130 ĐT1–2 | Không | 14 mẫu, biên rào, phần dư, chữ ký lặp |
| `delta-doc-claims-sai-truong` | wp2124 L1–3 | Không | Cổng strict chuẩn, 0 lỗi cứng |
| `hoi-e2-khong-thieu-nguon-luc` | wp2124 L2–3 | Không | Không thêm điểm hỏi |
| `hop-dong-packet-thieu-truong` | wp2124 L1–2 | Không | `_spec_merge`, revision, generation, write set |
| `chu-ky-dung-mot-chuoi` | H | Không | Hậu tố 58 byte, 464 biến thể |
| `hoi-to-thieu-moc-hieu-luc` | wp2124 L1, H | Không | Mốc first-parent và quyền đã mất |
| `pham-vi-cau-luat` | H | Không | Ba câu trỏ, một nguồn định nghĩa |
| `cay-va-pham-vi-diff` | H | Không | N1, hai tệp, +21/−3 |

**Tổng cộng 10 lớp đã xét, 0 lớp mở và 0 biểu hiện mới trong diff.** Lớp `kiem-than-sai-bien-rao` giữ lịch sử bốn lần xuất hiện. Không kích hoạt lần thứ năm. Hội tụ review mã lượt đầu là `N/A`.

## Trạng thái bằng chứng

- `passed` — định danh, băm, write set, N1, N2, strict sau bổ sung object, kiểm lịch sử và validator.
- `failed` — strict lần đầu do thiếu object lịch sử, đã xác định nguyên nhân.
- `skipped` — không có trong các phép đo đã chạy.
- `not_run` — selftest toàn bộ, Ruff, Windows, full mutant audit.
- `not_measured` — N3, CI master, biên nhận kết thúc launcher và assurance thực thi đầy đủ.

Snapshot đầu/cuối khớp HEAD, tree, index, diff, untracked, ignored và băm tổng nội dung. Không có delta quan sát được tại hai mốc. Đã dọn hai clone tạm. Không sửa checkout được giao, không push, không đăng GitHub, không gọi LIVE.

## Bản ghi verdict_lop.v1

**Đường dẫn** `/tmp/wp2130-m1/ma-1.json`

**SHA-256** `488dd02198ffc01f86c1c1b9c74a17054882ca10aac0661a2c5f3ff32c43b427`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2130-m1/ma-1.json

kiem-verdict HỢP LỆ: wp2130 ma-1 ket_luan=approve
rc=0
```

`bang_lop` và `doi_chieu` trong JSON rỗng đúng ADR-0069 Q5 vì đây là lượt mã đầu tiên và không có finding trong diff.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu** xử lý hồ sơ điều phối nêu trên, gate sau approve, N3, connector, xử lý P3 cũ, audit E5 và duyệt merge của chủ kho neo H.

KET_LUAN: approve

## ĐỊNH DANH

**Review mã K4 lượt 1 — wp2172 r2 g1 — APPROVE**

| Trường | Kết quả |
|---|---|
| `reviewed_sha` | `05df836582744cb2e756bd89cc11ba0947ad005a` |
| Tree H | `7b87c993b8fa9f41cc76b0163c26e8db709fbb4b` |
| Base | `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9` |
| Commit đặc tả | `0acde9e8325fa0477055a4abf2878204a8f735cd` |
| SHA-256 đặc tả đã kiểm | `5e70d5f18bd36cc53df03cb72bd56e57fce4890599bf2fb28d722e31b2807520` |
| Lease | `wp2172-r2-g1-google_antigravity` |
| Review Class | `sensitive` |
| Reviewer | `openai_codex / codex_cli / machine` |
| Run ID | `17d9edbe5371440c895d350bfd93ed0f` |
| Model/effort thực phục vụ | `KHONG_DO_DUOC` |
| Trục review | `spec`, `standards_security` |

Đã kiểm SHA-256 trước khi đọc đặc tả. `_spec_merge` nhận đúng blob r2. Không sử dụng r3 làm tiêu chí nghiệm thu.

Executor theo lease là `google_antigravity / gemini / antigravity / machine/local`. Git ghi author và committer là Claude. Không thể xác minh độc lập quyền shell của Executor từ commit.

## ĐO

Môi trường Linux x86_64, Python 3.13.18, Git 2.43.0, root, `umask 0022`. Các phép N2/N3 chạy nguyên bản `chay2.sh` ngoài sandbox sau khi được phép, với `capsh` hạ ba capability theo đặc tả.

### N1 — passed

Trong clone sạch của base, chạy lần lượt:

```bash
git apply "$DO/ban-thu.diff"
git add -A
git write-tree
git rev-parse "$H^{tree}"
```

Cả bốn lệnh `rc 0`. Hai tree cùng bằng `7b87c993b8fa9f41cc76b0163c26e8db709fbb4b`.

`git diff -U1 "$B" "$H" | cmp - "$DO/ban-thu.diff"` trả `rc 0`. Diff trùng từng byte với bản thử.

### N2 — passed, 8/8 lượt tập trung

Mỗi lượt dùng clone mới, theo lệnh `bash "$DO/chay2.sh" <bản> <nhãn> <tệp test> [--mot-ca <ca>]`.

| Tệp test và đối số | ro, rc | rw, rc | Bằng chứng cả hai bản |
|---|---:|---:|---|
| `.claude/dev/idiom_py_test.py` | 0 | 0 | `TỔNG: ĐẠT`, 7 ca, 0 bỏ qua, 9 đột biến |
| `ops/canh_do_lien_tiep_test.py` | 0 | 0 | 55/55 ca, 122/122 đột biến, `TONG: DAT` |
| `ops/gate_output_doi_chieu_test.py --mot-ca a123_thu_tu_va_dinh_dang` | 0 | 0 | Log đúng một byte `0a` |
| `ops/gate_output_doi_chieu_test.py --mot-ca w14_dung_muc_kiem_ho_so_thu_muc` | 0 | 0 | Log đúng một byte `0a` |

Đã kiểm riêng tên bản, nhãn, mã thoát và nội dung từng cặp `.rc`/`.log`. Cả tám log trùng từng byte với hồ sơ trước review.

### N3 — passed, 4/4 đột biến, 5/5 lượt

Mỗi đột biến trả đúng một câu về bản cũ, neo khớp duy nhất, `git diff --numstat H` đúng `+1/−1`. Chạy cùng lệnh N2 trên clone `ro` riêng cho từng lượt.

| Đột biến | Lượt | rc test | Chữ ký tự đo |
|---|---|---:|---|
| `m_s1` | idiom | 1 | `PermissionError` tại `cross-review/SKILL.md`, khung `main` dòng 420, `p.write_text(_ap_dot_bien(...))` |
| `m_s3` | a123 | 4 | `HONG:a123_thu_tu_va_dinh_dang:PermissionError:` |
| `m_s3` | w14 | 4 | `HONG:w14_dung_muc_kiem_ho_so_thu_muc:PermissionError:` |
| `m_s4a` | canh | 1 | `PermissionError`, `chay_dot_bien` dòng 687, `shutil.copyfile(p, ...)` |
| `m_s4b` | canh | 1 | `PermissionError`, `chay_dot_bien` dòng 689, `(g / Y).write_text(_chuan(), ...)` |

Hai lượt S3 cùng kết thúc bằng `pr9001-thu-provenance/danh-gia-gate-output-44669622916.txt`. Hai lượt S4 cùng kết thúc bằng `.github/workflows/canh-do-lien-tiep.yml`.

Cả năm chữ ký khớp mục 5 đặc tả. Mã thoát trong bảng lấy từ trường thứ ba của `.rc`. Script bao ngoài trả `rc 0` cho cả 13 lượt N2/N3 hoàn chỉnh.

### Kiểm bổ sung

| Phép kiểm | rc | Kết quả |
|---|---:|---|
| `git diff --check "$B" "$H"` | 0 | Sạch |
| Classifier `_tinh_lop_tu_write_set` | 0 | `sensitive` |
| Ruff pin/probe `loi_ruff_ci()` | 0 | 3 kiểm tra, 0 lỗi |
| `python3 -B -m ruff check --no-cache --select F` trên ba tệp | 0 | Ruff 0.17.8, sạch |
| Phản chứng nội dung, mode, inode và symlink trong scratch | 0 | Đạt |

Một lần tiền kiểm ban đầu của `chay2.sh` trả `rc 3`, `KHONG_DO_DUOC` vì `/tmp/.git` của sandbox. Đã tách kết quả này và dựng clone mới. Cả 13 lượt chính đều có tiền kiểm thư mục tạm sạch.

## FINDINGS

**0 P0 · 0 P1 · 0 P2 · 0 P3 trong diff H.**

### Quét lớp sao chép tệp

| Vị trí | Kết quả |
|---|---|
| `.claude/dev/idiom_py_test.py:340` | 8 tệp giữ nguyên byte, inode độc lập, mode `0444 → 0644`. |
| `ops/gate_output_doi_chieu_test.py:485` | 258 tệp thuộc ba fixture giữ nguyên byte. `symlinks=True` được bảo toàn. Phản chứng với liên kết hợp lệ và liên kết đứt đều đạt. |
| `ops/canh_do_lien_tiep_test.py:685,687` | Kiểm 21 lần chép. Đích đã tồn tại duy nhất là `canh-do-lien-tiep.yml`, do S4a tạo với quyền ghi. |

Quét AST cả ba tệp tìm được năm lời gọi `shutil.copy` còn lại tại `gate_output_doi_chieu_test.py:305,437,731,1857,2124`. Nguồn đều là fixture tạm đã được tạo mới hoặc sao chép qua `ho_so_tam`. Không phát hiện đường nào còn truyền mode chỉ đọc từ checkout tới tệp cần ghi.

`copyfile` bỏ metadata tệp nguồn. S3 vẫn sao chép metadata thư mục và giữ symlink theo `copytree`. Không phát hiện ca kiểm thử phụ thuộc vào timestamp hoặc quyền ghi cũ của tệp nguồn.

### Write set và commit

Đúng ba tệp của lease, `+4/−4`, không đổi mode Git, không có tệp ngoài phạm vi. Băm write set khớp `111ee12b200c446af8fa59414eaf296098a373b7ae508b6d081c3802794f27e6`.

Commit có tên Antigravity và Claude trong thông tin phối hợp, không ghi định danh model cụ thể hoặc phiên bản model. Không có marker bỏ CI.

### Bàn giao riêng cho điều phối

Lease trên commit `90625b3f38e7911cc355682fd34a96f62e1f437a` có sai lệch đã tồn tại ngoài diff H.

Tại `ops/leases/wp2172-r2-g1-google_antigravity.yaml:89,94`, YAML coi `#2172` là phần mở đầu chú thích. Hai nghĩa vụ sau khi parse chỉ còn:

- `bản ghi M8 trên`
- `kiem-dong-wp rc 0 từ origin/master rồi đóng`

Đã tự đo bằng `yaml.safe_load`, `_yaml_cay`, `_yaml_safe_load` và bản chiếu `dung_than`. Tổng cộng 5/6 chuỗi `land_obligations` khác đặc tả, trong đó hai chuỗi mất nội dung. `lease_publish.py check` vẫn trả `rc 0`.

Đề nghị điều phối xử lý sai lệch hồ sơ này trước push, bảo toàn sáu giá trị của đặc tả khi tuần tự hóa YAML và kiểm lại sau parse. Thử nghiệm trong bộ nhớ với `yaml.safe_dump` giữ đủ 6/6 giá trị.

Tôi tách sai lệch trên khỏi finding mã K4 vì nó thuộc ref lease riêng, đã tồn tại trước H và nằm ngoài write set của ứng viên. Verdict này chỉ duyệt nội dung mã tại H.

## BẢNG LỚP

Nguồn kế thừa theo r2 mục 7. Phạm vi đối chiếu là review mã lượt 1 trên H.

| `class_slug` | Finding lượt này | Bằng chứng |
|---|---|---|
| `mien-ci-hau-merge-thieu-neo` | Không | H không thay quy tắc CI hậu merge. |
| `dot-bien-khong-khoa-diem-thay` | Không | Bốn neo duy nhất, mỗi đột biến `+1/−1`, đúng chữ ký. |
| `goc-tam-lam-do-gia-launcher` | Không | Tách lần tiền kiểm lỗi môi trường, 13 lượt chính sạch. |
| `mien-thieu-dieu-kien-ghi-ho` | Không | Giữ đường E, không tự nhận miễn đã hoàn tất. |
| `dong-ky-vong-duong` | Không | Bốn log `--mot-ca` dương đúng byte `0a`. |
| `doi-base-bo-sot-dau-vao` | Không | Ba tệp không đổi giữa `dca610b`, `5cba795` và base lease. N1 dựng lại trên base lease. |
| `doi-chieu-thieu-dinh-danh-luot-do` | Không | Đủ 13 cặp `.rc`/`.log`, đúng bản, nhãn và SHA. |
| `lich-do-khong-phan-tang` | Không | Đúng lịch kiểm tập trung ADR-0072. |
| `hop-dong-packet-thieu-mission` | Không trong H | Mission #2170, r2/g1, băm và phạm vi khớp. Sai lệch YAML của ref lease đã bàn giao riêng ở trên. |

Chín lớp kế thừa đã quét. Không có lớp finding mã mở hoặc biểu hiện mới trong H. Tỷ lệ hội tụ chưa áp dụng cho lượt mã đầu tiên.

## WINDOWS VÀ TRẠNG THÁI GATE

**Windows `required` theo ADR-0060 M3.** Bước 1 không khớp làn lưu trữ. Bước 2 khớp `.claude/dev/**`, dừng tại đây. `_phan_loai_windows` trả `required`, `_cham_m9` trả `True`.

- `passed` — N1, N2 tập trung, N3 và các kiểm bổ sung.
- `failed` — không có phép nghiệm thu mã nào.
- `skipped` — không có trong 13 lượt chính.
- `not_run` — gate-output trọn bộ ro/rw, selftest, N4, Windows và full mutant audit.
- `not_measured` — tiền kiểm ban đầu bị mount sandbox chặn, model/effort thực phục vụ và bằng chứng GitHub trực tuyến.

Windows và full mutant audit giữ đường miễn E theo đặc tả, chưa ghi `owner_waived` khi thiếu xác nhận neo H.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE:** thiếu kiểm sau approve, đối soát hồ sơ lease, CI PR, connector, bằng chứng miễn neo H, `kiem-merge` và thẩm quyền M7.

## BẢN GHI VERDICT

Tệp `/tmp/wp2172-m1/ma-1.json` đã ghi đúng `verdict_lop.v1`. Theo ADR-0069 Q5, `findings`, `bang_lop` và `doi_chieu` trong JSON đều rỗng vì đây là lượt mã đầu tiên và không có finding mã.

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2172-m1/ma-1.json
kiem-verdict HỢP LỆ: wp2172 ma-1 ket_luan=approve
rc=0
```

SHA-256 của bản ghi là `8f6bd016308904b38a65a3be7b5c9a3794adc62e1eb72f1ae3a08e9cacaa128c`.

Đã dọn toàn bộ clone và fixture tạm. Xác nhận ngoài sandbox không còn `/tmp/.git`. Checkout đầu và cuối cùng SHA, tree, index sạch và băm nội dung 20.703 tệp giống nhau. Không đăng GitHub, không sửa repository.

KET_LUAN: approve

verdict: changes_requested
reviewed_sha: eaa902f0cf80cbecfe0eb3ee0d348648ad155ed4
base_sha: 0ebd9fb76bb022c948828cd01e5e3484403f527d
spec_sha256: af9543ff21aa7d000c1ea8f1841d6d037b057855f9f8b50d0ffcb6c0e272d76a
reviewed_tree: bb988c02d1a5d95501d230df4233600eae53e23a

Packet `wp2244-p2f`, r2/g1, mã lượt 2, phân lớp `sensitive`. Reviewer Codex, OpenAI, họ model OpenAI/GPT, Codex CLI tại máy. Executor Antigravity, họ Gemini theo lease. Phạm vi đo Linux x86_64, Git 2.43.0, Python 3.13.18 và 3.11.18. Review độc lập, chỉ đọc hai checkout. Kết luận áp đúng T. A1 khớp bản vá đóng băng. Còn một lỗi chặn trong ca nghiệm thu gói sao lưu, được ghi với ID cũ và biểu hiện mới theo ADR-0069 Q5.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Ma/1 xét `b7dc313af92636ba382a640cd8be0c12319b3f6d`. Hai commit đều có đúng cha B. `git diff --numstat <ma1> T` chỉ có `ops/don_rac_test.py +8/−3`. Script bọc ở cả hai commit có blob `309fca2f5f8a49545a210da6b0c45b9a1483d86d`.

| Finding cũ | Nhãn PROTOCOL §8 | Bằng chứng tự kiểm |
|---|---|---|
| F06 · P2 · `nghiem-thu-khong-phu-tung-chot` | **VÁ SINH LỖI MỚI** | Chạy ca `r2244j` của blob ma/1 với `boc-hard-link.py` cho rc 0. Cùng bọc giả, ca của T cho rc 3 tại `lien-ket skip-worktree`, hiện loại tar `b'1'`. Ca T với bọc thật xanh trên hai Python. Như vậy chốt loại thực sự bắt hard link. Diff cùng dòng cho thấy r2 thay phép so nguyên văn đích bằng phép đổi mọi dấu gạch chéo ngược, kể cả trên POSIX; đích sai có thể lọt qua chốt mới (F07). Giữ F06 trong bản ghi theo Q5. |

Đối chiếu thêm phần r2 sửa bên cạnh F06. Dùng `boc-chi-doi-ten.py`, ma/1 `r2244i` rc 0; T `r2244i` rc 3 tại đối chứng `con-tren-dia` và T `r2244j` rc 3 tại `thu-muc skip-worktree`, dù biên nhận ghi `da_lam`. T dòng 3250 và 3285 kiểm cả tên sót trong thư mục cha, đúng câu “xoá hết”.

## FINDING

**F06 · P2 · `nghiem-thu-khong-phu-tung-chot` (mang sang theo ADR-0069 Q5).** Đối chứng đã xác nhận biểu hiện hard link của ma/1 được xử lý. F07 ghi biểu hiện mới do cùng lượt sửa chốt xác nhận liên kết trong tar. Hai ID biểu diễn một lỗi nghiệm thu còn chặn ở ma/2.

**F07 · P2 · `nghiem-thu-khong-phu-tung-chot` · điều nghiệm thu (4).** `ops/don_rac_test.py:3264,3292` đổi `\` thành `/` ở cả đích mẫu lẫn đích trong tar trên mọi hệ. Trên POSIX, dấu `\` là ký tự trong tên. Chẳng hạn, với đích gốc `/tmp/mau/ngoai`, mục tar loại symlink mang chuỗi đích `\tmp\mau\ngoai` vẫn thoả `issym()` và đẳng thức sau `replace`. Khi bung, Python 3.11 và 3.13 đều chuyển thẳng `tarinfo.linkname` vào `os.symlink` (`tarfile.py:2657` và `:2735`), nên đích ấy trở thành một tên tương đối sai trên POSIX. Việc đọc lại byte của `ngoai/b` ở dòng 3293 chỉ xác nhận tệp ngoài cây còn nguyên. So với phép so chuỗi của ma/1, đây là một lỗ mới ở vế “đúng đích cũ” của bảng r2. Script bọc và phép kiểm của nó ở dòng 182 giữ nguyên từng byte so với ma/1; finding này thuộc ca kiểm. Cách đóng lớp là giữ `issym()` và đối chiếu đích đúng ngữ nghĩa hệ tệp, so nguyên văn trên POSIX. **CHỜ ĐIỀU PHỐI ĐO** — chạy `r2244j` trên Linux với mục tar vẫn là symlink nhưng có đích bị đổi dấu `/` thành `\`, rồi xác nhận ca đỏ tại vế kiểm đích.

## BẢNG LỚP

| `class_slug` | Lịch sử và hiện trạng | Phép kiểm đóng lớp |
|---|---|---|
| `nghiem-thu-khong-phu-tung-chot` | Mở P2 · F06 mang từ ma/1 và F07 mới ở ma/2. Một lớp mở, một biểu hiện mới. Số lần xuất hiện 3 → 4, gồm hai lần kế thừa. | Đối chiếu đặc tả từng vế và chạy ca chuẩn cùng ba đối chứng độc lập: chỉ đổi tên, hard link, symlink sai đích. |
| `pham-vi-chot-giu-thu-muc` | Hai lần kế thừa. Quét P0/P1 ở ma/2, không có finding. | `r2244b/e/f/g`, thứ tự chốt, ảnh cây và lý do giữ. |
| `ban-sao-luu-khong-phuc-hoi-du` | Hai lần kế thừa. Quét đường P2 ở ma/2, không có finding mới về mã chạy. | `r2244h/i/j`, so byte index và đối chiếu hai đường tar/diff, `soi10`–`soi13`. |

Bảy lớp kế thừa còn lại giữ số đếm 2, không có finding lượt này. Đối chiếu tên và trạng thái với mục `hinh_dang_ke_thua`; năm lớp khai vào 0 vẫn ở 0. Sổ `ho-so/p2f-so-xet-lai-1.yaml` đúng SHA và băm đặc tả ma/1. ADR-0069 Q4/Q6 yêu cầu mục sổ xét lại mới neo ma/2 trước khi đi tiếp. Một lần chuyển tiếp cùng loại đã quan sát có 0 lớp đóng trong 1 lớp mở hợp nhất; mốc hai lần liên tiếp chưa đạt. Lần xuất hiện thứ tư chưa chạm ngưỡng năm của Q4.

## BẢNG SĂN

| Hướng | Bằng chứng |
|---|---|
| Nguồn đóng băng và phạm vi | Hai OID checkout khớp, T có đúng cha B. SHA-256 của hai tệp khớp khai báo. Blob đặc tả tại ref đã ghim trong lease là `29d6a75c4d150cdb28f509db500fc6ea0d023f52`; blob bản vá tại cùng ref khớp tệp cục bộ. A1 dựng đúng cây từ B; đối chứng B cho `A1 DO`. Git diff đúng hai tệp của lease. `ops/don_rac.py` giữ blob `2583802d1ca5891f94890b302071bc61483c93ee`. |
| P0, lỗi đọc và ưu tiên chốt | Bọc dòng 260–272 xét liên kết ngoài, nguồn dùng chung rồi phần sót; `Giu` có đường ghi riêng, lỗi đọc đi về công cụ. Ca a/b/e xanh trên T. Bọc nền đỏ ở b/e với phần sót `D8.doc_loi` hoặc `se_lam`. |
| P1, giới hạn duyệt cây và điểm gọi | Bọc dòng 55–70 bỏ mục gốc đúng tên `.git` cho clone/worktree, so không phân biệt hoa thường các tên giữ, dùng stat không theo liên kết và bỏ junction. Dòng 240–252 chạy sau chốt cũ và sau hỏi tuổi ở đường thư mục thường; `finally` trả hàm cũ. f/g đo worktree, tên lạ, phạm vi packet, không đi qua liên kết, junction giả và truyền đúng lỗi. |
| P2, phần sửa bị che và bản chỉ còn trong index | Bọc dòng 211–230 dựng hai index bỏ mốc giờ, đọc bản chép của index thật, lấy hiệu cho phần bị che và giao cho bản đã add rồi lệch đĩa. h/i đo cờ, mốc giờ, quyền theo `core.filemode`, gitlink, worktree, bản staged mất trên đĩa, cùng ảnh cây và byte index. `soi10` bắt split-index/sparse có bản đã add và tên byte lạ; `soi11` giữ cả hai mẫu index có ba stage và giữ nguyên byte. |
| P2, vật thế chỗ và phần có thể khôi phục | `soi12` cho ba mẫu index như HEAD được gỡ cùng `a/note.txt` trong tar, mẫu có bản đã add được giữ; `soi13` trên T và B cho cả symlink và thư mục thế chỗ đã add đi vào `diff.patch` rồi gỡ. j đo hai cờ, hai dạng thế chỗ và đối chứng đã add. |
| Ca kiểm và bằng chứng độc lập với biên nhận | Đọc cả b/e/f/g/h/i/j theo từng hàng của đặc tả; đối chiếu loại tar, đích, byte, index, thứ tự và tên sót. `boc-chi-doi-ten.py` xác nhận i/j kiểm mất tên sót, `boc-hard-link.py` xác nhận j kiểm loại. Đọc biểu thức đích ở j phát hiện F07. |
| Sai khác đặc tả r1 → r2 | Băm r1 tự kiểm `b731415b4f9ec85f66d31e2c2b8c0fc493e9fdc2ec01d6bfacb6dd5c82cae854` khớp sổ ma/1. Đọc toàn bộ diff r1/r2. Đúng revision, biên nhận lịch sử, bản vá A1, blob, +341 dòng, số lớp sau ma/1 và bổ sung “xoá hết” cho i. Câu r2 về đúng loại/đích nêu đúng yêu cầu, nhưng vế đích của triển khai ca j có khe F07. |
| Tính toàn vẹn danh sách kiểm | Nạp hai tệp để đọc ba bảng, không gọi suite. `CA` 125 → 130, thêm đúng f–j, giữ tất cả ca cũ. `DOT_BIEN` 362 → 384, thêm 24, chỉ bỏ hai mục được đặc tả công bố (`r2244_sot_khong_go`, `r2244_sot_xoa_sau_khi_hong`) và đổi neo `r2244_nuot_loi_thu_muc`. Tập `r2244_` 20 → 42. `TU_KIEM` 15 → 15, từng hàng giữ nguyên. Thứ tự các mục còn lại giữ nguyên, không trùng ID ở cả ba bảng. |

## BẢNG ĐO

| Lệnh / phạm vi | Mã thoát và bằng chứng |
|---|---|
| `git rev-list --parents -n 1 HEAD` tại T, `git rev-parse HEAD` tại B, `sha256sum wp2244-p2f-r2.md noi-dung-r2.patch` | rc 0, đúng T/B và hai băm. Băm bản vá `4aacd20980b08e088e5c201e019c8b7e39c78f94bb89f49bf0e44f42fec76f4a`. |
| `bash a1.sh <cay-kho tuyệt đối> B T <patch tuyệt đối>`; chạy lại với B ở chỗ T | Cả hai rc 0 theo hợp đồng A1. Dương `A1 DAT bb988c02d1a5d95501d230df4233600eae53e23a`. Âm `A1 DO: T co cay e3a7042475d7b72687480f7fbb84d30f308b4bde, dung ra bb988c02d1a5d95501d230df4233600eae53e23a`. |
| `{python3,/usr/bin/python3.11} -B ops/don_rac_test.py --mot-ca <ca>` chạy song song tại T | 10/10 ca a–j rc 0 trên từng Python, tổng 20/20. |
| Cùng lệnh kèm `DON_RAC_BOC` trỏ `do-san/boc-M.py` | b/e/f/h/i/j rc 3 với `DO:<ca>`. g rc 4 với `HONG` vì B thiếu `ben_trong`, đúng giới hạn A2. `cmp` xác nhận bọc nền trùng byte với B. |
| Cùng lệnh với `boc-chi-doi-ten.py` hoặc `boc-hard-link.py` | Chỉ đổi tên: i/j rc 3 trên T. Hard link: j rc 3 trên T. Bản test lấy từ blob ma/1: i với bọc chỉ đổi tên và j với bọc hard link đều rc 0. |
| `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` tại T | rc 0, `42 / 42`, không có dòng `XAU`. Harness chỉ tính `GIET` khi đúng tín hiệu đỏ của ca đích. |
| `PY311=/usr/bin/python3.11 python3 -B -I ops/bien_dich_py311.py` tại T | rc 0, `bien_dich_py311: 112/112`. |
| `ruff check --no-cache --select F` trên hai tệp và `git diff --check B T` | Cả hai rc 0; Ruff 0.16.9 in `All checks passed!`. Diff đúng `+80/−23` và `+261/−7`. Hai tệp, 341 dòng thêm; OID khai trong đặc tả qua đủ phép kiểm ADR-0053 trên bản clone đầy đủ và ref master cục bộ được cấp. Trần áp 6 tệp / 450 dòng thêm. |
| `python3 -B ../do-san/soi{10,11,12,13}.py` tại T, chạy từng script; chạy lại soi10/12/13 với bọc B | Script rc 0. `soi10` tự in một lượt apply rc 4 ở cả B và T, xem mục ngoài ranh giới; rc của script bao ngoài không đổi kết quả đó. `soi11` giữ cả hai ca ba stage. Đường tar và diff quan sát như bảng săn. |
| A3, `scripts/tl.py --selftest`, Linux CI của PR | `not_run` tại lượt này. A3 và selftest ở pha sau approve theo ADR-0072 và đặc tả. |
| CI Windows, cặp đo Windows, full mutant audit, CI hậu merge | `not_run`; có miễn của chủ kho theo kế hoạch. |

## CHỐT WINDOWS

ADR-0060 M3 bước 1 không áp vì đây là nhánh mã của packet. Dừng ở bước 2, `required` theo `windows: required` trong đặc tả và lease, đồng thời diff thêm/sửa dòng `os.name` trong Python. Miễn CI Windows, đo Windows, `full_mutant_audit` và CI hậu merge theo Issue #2100, comment `8148417511`, chép ở đặc tả và LEASE M‑3. Phép đo Windows `not_run`, chưa có kết quả Windows để kết luận (a)–(c) và biên nhận miễn cho kế hoạch cần neo lại ở đúng SHA được approve. Junction mới được đo bằng đồ giả Linux; quyền thực thi tắt mới đo qua cấu hình Git trên Linux.

## NGOÀI RANH GIỚI

- G2, G3, G4, gốc clone lồng trong chỗ sao lưu và đường `xoa_cay` như B, thuộc nợ #2133 theo đặc tả. Phép duyệt P1 nhận theo tên; kho trần và mục trong `.git` của chính ứng viên là giới hạn đã khai.
- `soi10` mẫu sparse có tệp sửa báo `bản dựng lại từ sao lưu lệch thư mục gốc` ở cả B và T, index quan sát vẫn giữ. Đây là đường dựng lại bản sao lưu hiện hữu của công cụ, không phải lỗi mới của chốt P2.
- `soi12` mẫu thay một tệp bằng thư mục sau khi đã add báo `Not a directory` trong đường sao lưu ở B; T chặn sớm ở `may.sua_bi_che`. Vật thế chỗ đã được add là hai bố trí khác, cho gói hợp lệ trên cả hai cây theo `soi13`.
- `git diff --binary HEAD` ở đường sao lưu thiếu `--`, tình huống clone bẩn có tệp tên `HEAD` đã khai. Phép P2 mới có dấu phân cách và h có đối chứng clone sạch mang tên `HEAD`.
- Việc đổi lịch hoặc đưa script vào máy thuộc các phần kế tiếp. Phân loại và số đo thực tế trên máy chủ kho, ASUS và Windows dùng trạng thái trong đặc tả.

## GHI NHẬN

- So lease, bảng mục tiêu, sổ xét lại và thay đổi r1 → r2 tại máy. Thẩm quyền E4 và lần miễn lấy từ đặc tả đóng băng và lease. Đây là verdict review mã trước push, quyền merge thuộc chủ kho theo ADR-0067 và ADR-0060.
- `TMPDIR` đặt dưới sandbox cho đo Python. `a1.sh` làm sạch môi trường bằng `env -i`, nên hai clone tạm của riêng A1 dùng `/tmp` mặc định. Kiểm lại `git --no-optional-locks status --porcelain --ignored` ở hai checkout, đều sạch. Không gọi mạng, không push.
- `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict ma-2.json --truoc ho-so/p2f-review/verdict_lop/ma-1.json` rc 0, in `kiem-verdict HỢP LỆ: wp2244-p2f ma-2 ket_luan=changes_requested`.

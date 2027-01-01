verdict: approve
reviewed_sha: 35a4aa77c407e0306819f917dacc2b57942fa960
T: 334ef0913b73d3e61a2f7abd5e77c5d6280132c7
master: 519d305f4426569695a30c21fa3d7be67ff2cb07
spec_sha256: b2ada46a22a1ba4c3d1f5db0fbfcc9af7a0d9ee939c4b1267c9b9a05b9fcc992
tree: a3c6d7deeae8c5778292a69f61d6e4994a19a87f
base_sha: b890a24b26be7a3602904ea2f1eb4107c1aed50e
luc: 2027-01-01T07:17:37Z

Packet wp2244 r4/g1, lượt mã ma/2. Reviewer độc lập Codex GPT-6, OpenAI, API với shell cục bộ.

Đã xác minh H có đúng hai cha theo thứ tự T và master, T có đúng một cha B, B là tổ tiên của master. Hai checkout sạch trước và sau phép đo. Băm đặc tả khớp lời gọi, lease và blob `bc7ff8b82fb889f6691bc32f36b15aaa8a88f1fe` ở commit đặc tả ghi trong lease. Bản vá khớp SHA-256 `c56119712d560b0627acc5a68679aa1815219602b839891573e08a40761e86de`. Lease khớp r4/g1, vai trò, base và write set. Băm write set là `0c06e8ccbd3da7317e8fee345f715d500d394efe9dd782c6c79b2b3dfb556d7c`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng tự kiểm trên H |
|---|---|---|
| F01 · `pham-vi-chon-bo-ci` · P3 | **CHƯA VÁ** | Registry trên B, master và H cùng blob `4571135e100e840d6424f5bc32faefcfdea8e910`. Gọi `doc_diff_chon` và `chon_bo` cho diff chỉ có wrapper, đích `master` bỏ bộ, đích `mission/a` chọn bộ. Với diff thật master–H, bộ được chọn vì có `ops/don_rac_test.py`. Mệnh đề tổng quát về PR chỉ sửa wrapper trong đặc tả vẫn thiếu điều kiện. |
| F02 · `nghiem-thu-khong-phu-tung-chot` · P3 | **CHƯA VÁ** | Đọc `ops/don_rac_test.py:2936–2940` trên H. Fixture là thư mục rỗng ngoài gốc, được truyền thẳng vào handler với loại `clone`. Chạy riêng `r2244b` rc 0, xác nhận `giu/may.lien_ket` và handler gốc không được gọi. Đặc tả vẫn mô tả fixture đó là một clone. |

Điều phối cần xin chủ kho miễn hai P3, giữ slug và neo đầy đủ SHA H theo ADR-0060 M1/K5.

## FINDING

**0 P0, 0 P1, 0 P2, 2 P3 còn mở.** Hai mục mở là F01 và F02 đã đối chiếu ở trên. Lượt gộp master không phát sinh finding.

Đối chiếu bốn điều nghiệm thu. Diff từ M tới wrapper trên H khớp từng byte khối diff trong đặc tả. Chốt `a.hong` và các đường gỡ giữ đúng cơ chế trên T. Sáu ca nhắm đích đều đạt. Hai chênh lệch giữa mô tả và phép đo vẫn ở mức P3 như lượt trước.

## BẢNG LỚP

| class_slug | Finding | Trạng thái | Số lần xuất hiện Q4 | Phạm vi quét |
|---|---|---|---:|---|
| `pham-vi-chot-giu-thu-muc` | — | Đóng từ r2 | 3 | Clone, worktree, thư mục thường, mục đủ hạn, phần sót và thao tác sau vòng. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | — | Đóng từ r3 | 4 | Lỗi bị ném lại, lỗi được handler ghi, biên nhận và mã thoát. |
| `nghiem-thu-khong-phu-tung-chot` | F02 | Mở P3 | 4 | Năm ca mới, ba bảng đăng ký và fixture ngoài gốc. |
| `xoa-tac-dong-dich-lien-ket` | — | Đã quét | 2 | Phân giải gốc, ngoại lệ worktree và gọi chốt ngoài gốc. |
| `kho-muon-doi-tuong-khong-duoc-giu` | — | Đã quét | 2 | Alternates, gitfile và clone đối chứng. |
| `ban-sao-luu-khong-phuc-hoi-du` | — | Đã quét | 2 | Byte trong tar, áp patch, gói lệch và lỗi khi đổi tên. |
| `chay-kho-khong-co-bien-ghi-ro` | — | Đã quét | 2 | Biên nhận chạy khô, phần sót và lượt dừng. |
| `neo-commit-bi-xoa-cung-clone` | — | Đã quét | 2 | Quyết định theo neo, commit mồ côi và ref trong gương. |
| `pham-vi-tham-quyen-xoa` | — | Đã quét | 2 | Write set, lease, E4 và bước chuyển lịch. |
| `pham-vi-chon-bo-ci` | F01 | Mở P3 | 0 | Diff thật, diff chỉ wrapper, đích PR và phụ thuộc từ master. |

Số lần xuất hiện lấy theo hồ sơ ma/1 và lịch sử trong đặc tả. ADR-0069 Q4 chỉ tăng số đếm ở lượt có kết luận khác `approve`.

## BẢNG SĂN

| Hướng | Đối chiếu trên H |
|---|---|
| Cây sau gộp | Diff nhị phân đầy đủ master–H và B–T trùng từng byte, gồm cả mode và OID. Mọi đường dẫn ngoài hai tệp lease khớp cây master. |
| Công cụ gốc và đường gỡ | `ops/don_rac.py` giữ blob `2583802d1ca5891f94890b302071bc61483c93ee` trên B, T, master và H. `ops/lease_publish.py` và workflow lịch cũng giữ nguyên qua đợt gộp. `ops/don_rac_may_boc.py:186–215` đặt `a.hong` trước khi ném lại. Vòng lịch của công cụ giữ mục đủ hạn và thư mục thường sau lỗi đọc, chốt của wrapper giữ phần sót, và vòng dừng trước xoá nhánh, prune và dọn sao lưu quá hạn. Xem `ops/don_rac.py:928–1036`. |
| Hạ tầng ca kiểm từ master | `ops/bash_nen.py` là phụ thuộc thật. Ca cũ `l02_workflow_mac_dinh_chay_kho` gọi `tim_bash` ở `ops/don_rac_test.py:1016`. Diff master chỉ đổi hạn ratchet `_NGAY_GO` dùng trong `quet`. `tim_bash` giữ nguyên thân hàm. Các thay đổi trong `ops/cong_cu_test.py` và `ops/canh_do_lien_tiep_test.py` thuộc fixture và đột biến riêng, không được hai tệp packet nạp. |
| Chọn bộ CI | Workflow CI chính và registry giữ cùng blob. Chạy hàm chọn trên master–H trả `True` vì có tệp test. Chạy trên B–master cũng trả `True`, lần lượt báo `RELEASE_MANIFEST.json` theo luật tệp gốc, `ops/bash_nen.py` theo phụ thuộc và `ops/cong_cu_test.py` theo tiền tố chung. Ba đường dẫn này thuộc master, nằm ngoài diff PR master–H. `loi_phu_thuoc()` trả `[]`. |
| Hai fixture đổi theo năm | Merge #2248 đổi fixture năm cứng thành năm tương đối tại đúng hai ca `r11_omnibus_canonical_amends_other` và `r16_review_queue_groups`, đồng thời cập nhật golden và manifest. Các tệp đó cùng 13 tệp kỹ năng điều khiển máy ở delta master nằm ngoài tuyến chạy của sáu ca. |
| Nguồn dùng chung và gốc thật | `r2244a` kiểm kho nguồn của alternates và gitfile, cùng byte của clone đổi tên. `r2244b` kiểm mục đủ hạn, thư mục thường, phần sót ở gốc thứ hai và 12 chẩn đoán thiếu tên khi nạp. **CHỜ ĐIỀU PHỐI ĐO** nếu cần kiểm symlink/junction qua bộ liệt kê thật và xác nhận ngoại lệ với worktree ngoài gốc clone. |
| REST giả lập và quyết định dọn | `r2244c` kiểm yêu cầu GET, không phát sinh yêu cầu ghi, và số lần dựng lại gương. `r2244d` kiểm trạng thái và mã của 11 bố trí chạy khô, hai mã thoát và commit mồ côi. |
| Dữ liệu và điểm dừng | `r2244e` kiểm dữ liệu tar, khôi phục patch, giữ cây khi gói lệch hoặc đổi tên lỗi, và xử lý phần sót. `r1997a` đi đường công cụ gốc. **CHỜ ĐIỀU PHỐI ĐO** nếu cần đối chứng M/H với một clone có thể đổi tên đứng sau mục đủ hạn mang tag riêng. |
| Quyền và kích thước | Classifier trả `sensitive`. Hai tệp, 449 dòng thêm và 4 dòng xoá nằm trong trần 6 tệp, 450 dòng thêm của ADR-0053. Lease định phạm vi E4 theo ADR-0067. Yêu cầu bảo toàn dữ liệu máy áp theo ADR-0070 D8. |

## BẢNG ĐO

Linux x86_64, Python 3.13.18, Git 2.43.0, Ruff 0.17.8. Phiên xuất `TMPDIR="$PWD/tmp"`. A1 tự làm sạch môi trường nên dùng `mktemp` mặc định dưới `/tmp`. Sau phép đo, scratch trong sandbox khoảng 100 KiB và clone chia sẻ object của A1 khoảng 3,1 MiB.

| Kiểm | Kết quả |
|---|---|
| `git diff --no-ext-diff --no-textconv --binary --full-index` với hai cặp, rồi `cmp` | **passed**, rc 0. Hai diff cùng SHA-256 `3a5a8b2bbc0963753b8347ad88778e10027780677b39ee4a90639d746a58cd72`. |
| `git diff --check` trên B–T và master–H | **passed**, cả hai rc 0. |
| `python3 -B -m ruff check --no-cache --select F ops/don_rac_may_boc.py ops/don_rac_test.py` trên H | **passed**, rc 0, `All checks passed!`. |
| `bash a1.sh <cay-kho tuyệt đối> <B> <T> <bản vá tuyệt đối>` | **passed**, rc 0, `A1 DAT cac001b7fe60dae61378c822b4c975dbfed80b5f`. |
| `diff -u --label M --label T`, rồi `cmp` với khối diff của đặc tả | **passed**, `diff` rc 1 vì có thay đổi đã khai, `cmp` rc 0. |
| `python3 -B ops/don_rac_test.py --mot-ca r2244a_giu_kho_dang_cho_dung_chung` trên H | **passed**, rc 0. |
| `python3 -B ops/don_rac_test.py --mot-ca r2244b_thu_muc_hong_va_lien_ket_ra_ngoai` trên H | **passed**, rc 0. |
| `python3 -B ops/don_rac_test.py --mot-ca r2244c_doc_github_va_guong` trên H | **passed**, rc 0. |
| `python3 -B ops/don_rac_test.py --mot-ca r2244d_cung_quyet_dinh_voi_cong_cu` trên H | **passed**, rc 0. |
| `python3 -B ops/don_rac_test.py --mot-ca r2244e_sao_luu_va_go` trên H | **passed**, rc 0. |
| `python3 -B ops/don_rac_test.py --mot-ca r1997a_gap_thu_muc_hong_thi_chi_doi_ten` trên H | **passed**, rc 0. Sáu lệnh chạy song song trong `cay-kho`. |
| A2 bổ sung trên T | Theo `do-san/a2.log`, 20/20 đột biến nhắm đích bị giết. `do-san/b-M.log` ghi đối chứng `r2244b` đỏ đúng kỳ vọng với M. |
| Trọn bộ `don_rac_test` | **not_run** ở ma/2. `do-san/tron-bo-don_rac-T.log` ghi `TONG: DAT`, 125/125 ca, 362/362 đột biến chính, 15/15 tự kiểm. Hai tệp packet và công cụ gốc ở T và H có cùng blob. Log neo T. |
| `scripts/tl.py --selftest` | **not_run** ở ma/2. `do-san/selftest-H.log` ghi 1794/1794. Log B và T trùng từng byte, cùng 1778/1794. Log master ghi 1780/1794, thiếu đúng hai ca đổi theo năm so với tập đỏ ở B và T. |
| Required checks Linux trên H | **not_run** tại lượt review offline. Các cổng PR vẫn theo lease và ADR-0060. |

## CHỐT WINDOWS

1. M3 bước 1 không khớp. Bản gộp đưa mã và ca kiểm theo lease vào ứng viên.
2. M3 bước 2 khớp. Đặc tả khai `windows: required`, và diff Python thêm dòng chứa `os.name`, `pathlib` và `encoding=`. Dừng tại bước 2. Hàm `_phan_loai_windows` chạy trên master–H trả **`required`**.
3. Đo Windows M3(a–c), CI Windows và kiểm toán đủ đột biến **not_run** theo miễn cấp kế hoạch ghi trong đặc tả và lease, Issue #2100 comment 8148417511. `_cham_m9` trả `True` vì packet sửa Python trong `ops/`. Cần ghi miễn K6, K7 và miễn CI hậu merge đã nêu trong lease, neo đúng SHA H.

## NGOÀI RANH GIỚI

- M và H cùng nhận diện phần sót bằng tiền tố `.dang-xoa-`. Chủ kho đã chốt phần 2 sửa việc thiếu bằng chứng sao lưu trước khi gỡ loại thư mục này, theo `ho-so/PHAN-2.md`.
- #2133 theo dõi các hạn chế đã có ở M về phạm vi và lỗi quét nguồn dùng chung, đường dẫn dài, cờ chỉ đọc và callback `os.chmod`. Đăng ký wrapper vào bảng phụ thuộc, đưa `chay-may.ps1` vào kho và chuyển lịch hai máy thuộc phần 2 hoặc 3 theo đặc tả.

## GHI NHẬN

- Hồ sơ điều phối quy 14 ca đỏ chung ở B, T và master cho `/tmp/.git` rỗng lúc đo các log đó, rồi ghi H xanh sau khi bỏ thư mục ấy. Sandbox ma/2 cũng có điểm mount `/tmp/.git` rỗng. Sáu ca độc lập chạy dưới `TMPDIR` của sandbox đều đạt. Kết quả 1794/1794 và quy nguyên nhân của 14 ca là bằng chứng do điều phối cung cấp.
- `r2244e` ghi fixture bằng `write_text` với xuống dòng mặc định rồi so byte LF trong tar. **CHỜ ĐIỀU PHỐI ĐO** khi có lượt Windows, theo ghi nhận kế thừa. Miễn đo của packet này áp dụng như trên.
- Review offline hoàn tất trên H. Việc dùng bằng chứng trọn bộ theo ADR-0072 và §10.1 cần xét đúng SHA và môi trường. Điều kiện push/merge theo lease vẫn gồm các kiểm bắt buộc, các miễn neo H và duyệt merge của chủ kho vì E4.

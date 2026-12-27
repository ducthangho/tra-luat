verdict: changes_requested
reviewed_sha: 32dd8b5f4062d66660e614fe5d5437a0a08e37ee
spec_sha256: bfadb47fb97e51b2ce3ed1e0a1cd3b187eee10ced4c2def5a230c9b3452da093

## Neo và môi trường

HEAD và SHA-256 trên đĩa và trong commit khớp. OpenAI Codex, họ GPT, Codex CLI, transport machine, Linux. Review offline, hai checkout đầu vào chỉ đọc. Thử nghiệm ghi trong `.tmp-wp2002-r3/`, đặt `TMPDIR` tại đó và giới hạn Git ở giao thức `file`.

## Kết luận tạm trước bộ đầy đủ

Ba ca mới xanh trên T, đỏ đúng ba tiền tố A2 trên B. Bốn mảnh nhắm đích ghi 39/39 đột biến bị giết đúng ca; ba phản chứng r2 đều bị ít nhất một ca chặn. Ba biến thể bổ sung cùng xanh qua z01–z03, gồm đường đọc chế độ qua `Path`, đường gọi qua bí danh và một so sánh dễ dãi khi máy chủ vừa đổi nhiều kiểu ref. A1 đạt cây chuẩn và đỏ riêng với cây sai, mode sai. A3 cho cùng kết quả B/T, đỏ với hai đối chứng. A4 phân biệt được lỗi từng lệnh và mất biên nhận trên fixture. Classifier trên B..T trả `required` ở bước 2 M3 do dòng `read_text(encoding="utf-8")` của z03. Tạm đề nghị `changes_requested`; đang đối chứng hậu quả và đo bộ đầy đủ.

Cây của commit đặc tả là `2a5b2ae43a94174829b26b21911770084c00d338`. B dựng là `d63215c045779c4596acecd7f025d1543e4e62c8`, cùng cây với commit đặc tả. T dựng là `1cda12da0b3d0724e9d88cd669310b3ad4b43582`, cây `043a561998706d1d9accf064fbfe9db8182b6f1f`. Đây là hai mốc thử của lượt đặc tả, trước lease và trước H thật.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F01 P2 · `nghiem-thu-khong-phu-tung-chot` | **VÁ HỜ** | Chạy từng bản sao qua z01/z02/z03: `stale_pr` rc **3/3/3** (canh đọc `sys.argv`, rồi AST bắt tên `sys`), `retry_error_apply` **3/0/3** (chốt ở lỗi `ls-remote`, rồi AST), `cap_one` **0/0/3** (AST bắt hai dòng gán `a.lenh`). Đối chứng độc lập trên kho cục bộ xác nhận lại hậu quả của cả ba. Tuy vậy, cả ba ca xanh với ba biến thể bổ sung. Một biến thể xoá nhánh có lease còn hạn, một biến thể đóng PR từ gương lệch. Mục *Phạm vi bảo đảm* đúng khi giao A1 và review mã xác minh T và gọi ba ca là ca hồi quy. Câu suy từ z03 rằng thân hàm không có đường đọc chế độ vẫn quá rộng. |

## G1–G3 đối chiếu với mã T

- **G1.** `dung_guong` chạy tối đa ba vòng cho `nhanh` và `pr`. Vòng quyết định theo `a.lenh`; các cờ `--packet`, đợt, trần, chạy khô, `--ap-dung` không tham gia. Mỗi vòng thực hiện `fetch -q --prune --force` với cả refspec nhánh và tag, rồi `ls-remote --heads`, rồi đọc `refs/heads` trong gương. Hai tập mới được dựng mỗi vòng. Bằng nhau thì trả ngay, không nghỉ. Hết ba lần lệch thì ném `Dung(3)`, tính hai hiệu từ vòng cuối và cắt từng bên ở năm mục như B. `TienDo` gọi phép đo trước API đầu tiên. `main` trả mã lỗi trước phần ghi biên nhận.
- **G2.** Hai vế vẫn là tập đầy đủ các cặp (tên, SHA), so bằng nhau nên bắt thiếu, thừa lẫn đổi SHA. Điều kiện chấp nhận của T tương đương phủ định điều kiện dừng của B trong mỗi vòng. Cả ba lệnh Git vẫn đi qua `git_ra`, mã Git khác 0 sinh `Dung(3)` và thoát ngay. Không có nhánh bắt lỗi ở vòng lặp, không hỏi GitHub khi đo thất bại. Chốt D5.4/D5.5 và hai đường PR chạy sau phép đo, mã giữ nguyên. `KHÔNG ĐO ĐƯỢC` dạng ref/object hỏng sâu trên nguồn từ xa. Để đối chiếu cần một nguồn có thể làm hỏng dữ liệu ở giai đoạn nhận ref hoặc mở object, rồi so vết và mã dừng B/T.
- **G3.** Lõi `may` vẫn chạy một vòng với mọi cờ hợp lệ. Thông điệp lệch cùng giá trị với B. Tiền tố lỗi Git do chương trình soạn không chứa `gương lệch`, còn đối số và stderr của Git được chép vào, đúng ngoại lệ đã ghi. Bộ bọc giữ tối đa ba lần gọi lõi khi thấy cụm này. Thử trực tiếp và qua bọc, kể cả `may --ap-dung`, lỗi Git thường, trùng chuỗi stderr và REST giả, B/T cho cùng kết quả. Cả A3 và phản chứng chạy trên Linux với cùng `boc.py`.

## BẢNG LỚP

| class_slug | Finding | Trạng thái | Phạm vi quét |
|---|---|---|---|
| `nghiem-thu-khong-phu-tung-chot` | F01 | Mở · P2 | Đường CLI → parser → caller → phép đo → hành động. Đã quét số lần, thứ tự, lỗi Git, fetch/prune/tag, nhánh thiếu/thừa/đổi SHA và lệch hỗn hợp, đọc cờ trực tiếp và gián tiếp, truyền đối số, thông điệp và hiệu ứng trên biên nhận, nhánh, lease, PR. |
| `phan-loai-cong-windows-sai` | F04 | Mở · P2 | Toàn bộ diff B..T, đường dẫn, keyword, khai YAML, thứ tự M3, K6 với bằng chứng giả lập xanh/thiếu và comment `not_required`, đối chiếu nhật ký ASUS. Cùng lớp với F07 ở wp1995, tái xuất từ dòng mới của z03. |
| `pham-vi-tham-quyen-xoa` | F02 | Đóng ở lượt trước | Đối chiếu lịch và hậu merge, D1/D3–D9, CAS, điều kiện PR, trần đếm lần thử xoá, điều kiện làm thật và thẩm quyền. |
| `phan-biet-loi-git-voi-guong-lech` | F03 | Đóng ở lượt trước | Đo trực tiếp và qua bọc, lỗi Git có và không có chuỗi trùng, fallback REST giả, A3 đỏ với cả đổi tín hiệu và đổi số lần. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien`, `kho-muon-doi-tuong-khong-duoc-giu`, `xoa-tac-dong-dich-lien-ket`, `ban-sao-luu-khong-phuc-hoi-du`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone`, `pham-vi-chot-giu-thu-muc` | — | Không mở finding | Rà luồng sau phép đo, chốt ứng viên, đường chạy khô, gỡ thư mục, sao lưu và bảo toàn đối tượng theo diff chỉ đổi `dung_guong`; đối chứng CAS/PR/sao lưu B/T và bộ đầy đủ trên T. |

Theo lịch sử trong đặc tả, F01 là lần thứ năm của lớp (hai lần kế thừa và ba verdict wp2002), dừng cứng theo ADR-0069 Q4.3, chuyển đường tách ở Q3.2. Xét riêng trần revision, r3 cũng là revision thứ ba đã review. Lượt review xuất biên bản tại sandbox. Sổ Issue, quyền và trạng thái từ xa **KHÔNG ĐO ĐƯỢC** offline.

## FINDING

### F01 · P2 · `nghiem-thu-khong-phu-tung-chot` · z03 và phép đo hồi quy G1/G2

z03 so danh sách tên tự do và chỉ đếm lời gọi khi đích hiện ra là tên `dung_guong`. Nó không giới hạn lời gọi qua thuộc tính của tên được phép hay đếm tham chiếu tới hàm. z01/z02 chặn nhiều truy cập qua `a` và `sys.argv`, nhưng không kích hoạt mọi tổ hợp. Chạy `python3 -B mutations.py <tên>` và `python3 -B probe.py <tên>` từ `.tmp-wp2002-r3`; cả ba biến thể dưới đây cho z01/z02/z03 **0/0/0**.

- `argv_via_path`: thêm vào phép so một nhánh chỉ nhìn `--toi-da 1` qua `Path("/proc/self/cmdline").read_bytes()`. Khi chạy `nhanh --ap-dung --toi-da 1`, tạo nhánh chứa lease còn hạn cho `x` giữa fetch và ls-remote. B rc 3, giữ `x`, 0 API. T đo lại, ghi `giu/D5.4` và giữ `x`. Biến thể dùng gương cũ, ghi `da_lam` và xoá `x`, dù CAS kiểm đúng SHA của chính `x`. Đường đọc nằm ngay trong thân hàm, dùng `Path` đã được phép và không sửa helper, parser, hay tên toàn cục lúc chạy.
- `mixed_drift`: phép so chấp nhận cả trường hợp hai hiệu tập có tên khác nhau. Giữa fetch và ls-remote, xoá một nhánh, thêm một nhánh và đổi SHA head PR #5 sang commit chưa gộp, GitHub giả còn báo SHA cũ. B rc 3, không API. T rc 0, #5 `khong_do_duoc`, còn mở. Biến thể rc 0, ghi `da_lam` và gửi `PATCH repos/o/r/pulls/5`. Hai chiều thiếu/thừa riêng và đổi SHA đơn lẻ không kích hoạt điều kiện đó.
- `call_alias`: cho caller giữ bí danh `do_guong = dung_guong` và dùng bí danh với namespace mới khi `--toi-da 1`, trong khi đường thường vẫn gọi `dung_guong(a)`. Với một lần lệch, T đo lại và xoá ứng viên đã gộp. Biến thể dừng rc 3, cùng kết quả với B. AST vẫn chỉ thấy một lời gọi trực tiếp.

Mức P2 dựa trên việc phép nghiệm thu có thể bỏ lọt một phép xoá sai và một phép đóng PR sai có thể tái hiện. Cả ba biến thể chỉ có trong bản sao thử. Blob T đọc đúng ba đối số và chỉ chấp nhận hai tập bằng nhau.

**Vá theo lớp.** Giới hạn lời khai tới đúng những đường đã đo. Tách phép so và quyết định khỏi I/O để kiểm thuộc tính trên các tổ hợp lệch đồng thời, rồi truyền đích danh dữ liệu từ parser. Với kiểm tra tĩnh, cấm lấy hàm làm giá trị ngoài lời gọi đã duyệt và duyệt cả các thuộc tính/lời gọi cho phép. Thêm ca đầu cuối cho trần 1 với lease mới và ca PR với lệch hỗn hợp. Ví dụ chốt tách riêng:

```python
def guong_khop(may_chu, cuc_bo):
    return may_chu == cuc_bo

assert not guong_khop({("x", "sha-moi"), ("moi", "sha")}, {("x", "sha-cu"), ("cu", "sha")})
```

### F04 · P2 · `phan-loai-cong-windows-sai` · M3 và K6

Đặc tả khai `unknown`, đề nghị bước 4 và hướng xin chủ kho ghi `windows: <H> not_required`. Nhưng z03 thêm ở `ops/don_rac_test.py:1598` dòng `ast.parse(MA["don_rac"].read_text(encoding="utf-8"))`. M3 xét cả tệp kiểm thử Python và khớp ngay ở bước 2. `python3 -B -W ignore::SyntaxWarning windows.py` đo chính B..T được `required` với một dòng kích hoạt. Chạy `kiem-merge` trong fixture với đúng dòng ấy, không có biên nhận Windows, trả rc 12 ở K6 cả khi có comment `not_required` đúng H. Nếu làm theo đặc tả, đội thi công sẽ chuẩn bị sai bằng chứng bắt buộc và K6 vẫn đỏ. Nhật ký ASUS chỉ có z01/z02 với blob kiểm thử trước bản đóng băng, không đủ thay phép đo M3.

**Vá theo lớp.** Chạy classifier trên diff đóng băng trước khi ghi YAML, tiêu chí và bảng quyền. Với bản đóng băng này, khai `windows: required`, ghi cặp B/T và hồ sơ trên Windows theo M3, Windows CI và biên nhận ứng viên đúng H cho K6. Sửa hàng thẩm quyền cho ca đỏ thuộc write set và đường miễn đúng H nếu cần. Đối chứng với riêng dòng mới cho thấy khi thay `read_text(encoding="utf-8")` bằng `read_bytes()`, fixture mới trở về `unknown`. Nếu đổi blob theo phương án đó, phải đo lại classifier trên toàn diff mới trước khi chốt Windows.

### Giới hạn có sẵn ở B

- Tag thay giữa fetch và đọc heads: `probe.py scope` xoá tag lưu trữ của nhánh chưa gộp ngay sau fetch trên máy chủ giả. Heads vẫn khớp. B và T cùng rc 0, cùng ghi `da_lam`, cuối phép thử cả nhánh và tag đều vắng. Bản vá giữ phép so heads, và đặc tả đã ghi giới hạn này.
- CAS bảo vệ SHA của nhánh bị xoá. Đóng PR vẫn gửi số PR, nên GitHub không kiểm lại SHA trong PATCH; đường toàn kho so SHA gương trước khi đóng, đường packet không so SHA như phần ngoài phạm vi đã nêu. `may` trùng cụm báo lỗi trong stderr vẫn retry qua bọc, và lỗi/giới hạn của fallback REST nằm ngoài thay đổi này.

## BẢNG SĂN

Chạy các lệnh trong bảng từ `.tmp-wp2002-r3/`, với `TMPDIR` trỏ đến thư mục đó, `GIT_ALLOW_PROTOCOL=file`. Các phép xoá và đóng chỉ dùng remote bare cục bộ và GitHub giả. Nhật ký nằm cạnh các script.

| Hướng | Lệnh | Kết quả thực |
|---|---|---|
| Neo nội dung và mode | `bash a1.sh <kho-fixture> <B> <T> <patch>`, lặp với cây sai và mode sai | `A1 DAT 043a561998706d1d9accf064fbfe9db8182b6f1f`; `A1 DO: T co cay 2a5b2ae43a94174829b26b21911770084c00d338, dung ra 043a561998706d1d9accf064fbfe9db8182b6f1f`; `A1 DO: mode sai o 65c20f18bd6b9c00f777886d16b90403773151ed: 100644` rồi `100755`. Cả ba rc 0 theo hợp đồng. |
| Chốt số lần đo, tập ref, lỗi và stdout trên B/T | `python3 -B cay-T/ops/don_rac_test.py --mot-ca <z01/z02/z03>`, sau đó đặt `DON_RAC_MA="$PWD/cay-kho/ops/don_rac.py"` | T rc 0/0/0. B rc 3/3/3 với `DO:z01_guong_lech_thi_do_lai:nhanh  them lệch 1`, `DO:z02_moi_che_do_do_lai_nhu_nhau:nhanh {'them': ('--toi-da', '100')} khô: lệch 2`, `DO:z03_phep_do_khong_co_duong_doc_che_do:dung_guong đọc ['guong', 'remote']`. Không có `HONG:`. |
| Lỗi cũ đo lại sau Git lỗi | `python3 -B mutations.py retry_error_apply`; `python3 -B probe.py retry_error_apply` | Chốt rc 3/0/3. Git `ls-remote` rc 128. B/T rc 3, không biên nhận, API 0, giữ `x`. Mutant rc 0, API 5, `da_lam`, `x` biến mất. |
| Cùng tên, khác SHA ở phép đo đầu | `python3 -B mutations.py stale_pr`; `python3 -B probe.py stale_pr` | Chốt rc 3/3/3. B dừng trước API, T `khong_do_duoc`, PR #5 còn mở. Mutant `da_lam`, `PATCH repos/o/r/pulls/5`, #5 đóng. |
| Đường đối số hoặc đọc cờ ngoài namespace | `python3 -B mutations.py cap_one` và lặp với `call_alias`, `argv_via_path`; `python3 -B probe.py <tên>` | `cap_one` đỏ rc 0/0/3; bí danh xanh 0/0/0 nhưng bỏ retry. `Path` xanh 0/0/0 nhưng probe cho `x_con=False`, `muc=('da_lam', None)`; B giữ `x`, T `('giu','D5.4')`, cũng giữ `x`. |
| Lệch hỗn hợp và PR | `python3 -B mutations.py mixed_drift`; `python3 -B probe.py mixed_drift` | Chốt rc 0/0/0. B rc 3, API 0. T rc 0, `khong_do_duoc` và #5 còn mở. Mutant rc 0, `da_lam`, #5 đóng, `PATCH repos/o/r/pulls/5`. |
| Bộ bọc A3 và tín hiệu retry | `python3 -B a3.py ../boc.py cay-T/ops/don_rac.py`, và B; `python3 -B mutations.py may_three` và `no_signal` | B và T cùng `A3 DAT [(0, True, 1), (0, True, 2), (0, True, 3), (3, False, 3)]`. `may_three` in `A3 DO`, ô cuối `(0, True, 4)`. `no_signal` in `A3 DO`, ba ô lệch `(3, False, 1)`. Các script A3 rc 0. |
| `may --ap-dung` trực tiếp và qua bọc | `python3 -B probe.py may` | B/T cùng kết quả. Trực tiếp với 0/1/2/3 lần lệch: `[(0,True,1),(3,False,1),(3,False,1),(3,False,1)]`; qua bọc như A3. Lỗi Git thường dừng rc 3 sau một lần, API 0; trùng chuỗi stderr qua bọc đo ba lần. `gh` lỗi trực tiếp rc 3, REST 0; qua bọc rc 0, có biên nhận, GH=2 và REST=2 giả. |
| CAS, hai phạm vi PR và phục hồi sao lưu | `python3 -B cay-T/ops/don_rac_test.py --mot-ca <ca>` với lần lượt mã B/T, các ca `h9_cas_va_loi_khac`, `p10_dong_pr_cu_cua_packet`, `p11_lich_dong_pr_da_gop_va_fork`, `m14_sao_luu_phuc_hoi_du` | Tám rc 0. |
| Trần đếm xoá và tag đổi giữa phép đo | `python3 -B probe.py scope` | Cả B/T rc 0 với `--toi-da 1`, tạo ba tag, giữ x/y theo D5.3 và chỉ xoá z. Ở phản chứng tag đổi sau fetch, B/T cùng `rc=0 ('da_lam', None) x_con=False tag_con=False`. |
| A4 phát hiện lỗi bước lịch | `python3 -B probe.py a4` | `ok rc=0 [nhanh,pr] [nhanh.json,pr.json] A4=DAT`; `nhanh-do rc=3 [nhanh] [] A4=DO`; `pr-do rc=3 [nhanh,pr] [nhanh.json] A4=DO`; `pr-thieu rc=0 [nhanh,pr] [nhanh.json] A4=DO`. |
| M3, K6 và M9 | `python3 -B -W ignore::SyntaxWarning windows.py` | `B/T required M9: True`. K6 ở fixture r3 rc 12 khi thiếu chứng cứ, cả khi có comment chủ kho `not_required`; biên nhận xanh đúng SHA giả lập rc 0. Khi thay dòng bằng `read_bytes()`, vắng comment rc 12 do `unknown`, comment đúng H rc 0. |

## BẢNG ĐO

| Mục | Kết quả |
|---|---|
| A1 · nội dung | **Đạt trên cây dựng.** Khối Bash trong đặc tả trùng byte với `a1-02d.sh` sau khi thay bốn chỗ điền bằng `"$@"`. SHA-256 patch `b469dc02b584acce9dbdcc827f39612d40b6defd766989869a2093521f0a57b3`. Blob B `c0f3a3952c790909ae5fadfff800106139cf9e22`, `0a61eeceb4f87e0ffcba16b5e59b0044034b761e`, blob T `d9227af2f4515cf577c3d3460a8b0667c038b1ca`, `43186c7cbef6f5e1602980a7da1a7ad71d3167c4`, bốn mode `100644`. Đối chứng sai nội dung và sai mode đều đỏ. Shim `mktemp` chỉ chọn thư mục sandbox vì `env -i` xoá `TMPDIR`. |
| A2 · ba ca và 39 mutant mới | **Đạt số và đối chứng.** `python3 -B ../manh.py cay-T <i> 4 z`: mảnh 0 ca 1/1, mutant 10/10; mảnh 1 ca 1/1, mutant 10/10; mảnh 2 ca 1/1, mutant 9/9; mảnh 3 ca 0/0, mutant 10/10. Bốn rc 0, không `HONG`. Ba mutant của lượt trước đều đỏ. F01 ghi phần nằm ngoài sức bắt của chốt và hậu quả. |
| A2 · bộ đầy đủ | **Đạt trên bản sao đầy đủ của T.** `python3 -B ../manh.py full-T <i> 4` chạy bốn mảnh song song sau kết luận tạm. Theo thứ tự ca, đột biến, tự kiểm: mảnh 0 20/20, 46/46, 2/2; mảnh 1 20/20, 46/46, 2/2; mảnh 2 19/19, 47/47, 2/2; mảnh 3 19/19, 47/47, 1/1. Tổng **78/78 ca, 186/186 đột biến chính, 7/7 tự kiểm**, bốn rc 0, không mục `HONG`. Các tổng khớp bốn dòng chuẩn của A2 qua đường cộng mảnh. |
| A2 · lint, diff, CI | Ruff `0.17.8` khớp bản CI ghim. `python3 -B -m ruff check --no-cache --select F <hai tệp>` in `All checks passed!`, rc 0; `git -C full-T diff --check HEAD^ HEAD` rc 0. `scripts/tl.py --selftest` bỏ theo yêu cầu. CI trên PR, `full_mutant_audit` K7, connector, audit người và H thật **KHÔNG ĐO ĐƯỢC** offline. |
| A3 · bộ bọc | **Đạt trên T và B.** Trích khối Python nguyên văn. Đối chứng số lần và tín hiệu đều làm nó in `A3 DO`, dù rc runner vẫn 0. |
| A4 · sau land | **KHÔNG ĐO ĐƯỢC sau land.** Workflow dùng runner Ubuntu, checkout `github.sha`, chung một bước `set -euo pipefail`, upload `out/` với `if: always()`. Thử thân bước với remote cục bộ, lịch chạy khô, ghi lệnh và tiêm lỗi. Thấy lỗi riêng của từng lệnh và cả riêng trường hợp rc 0 mà mất biên nhận. A4 chưa đến mốc đo và không chặn merge. |
| Kích thước | **Đạt.** `git -C full-T diff --numstat HEAD^ HEAD` in `13 12 ops/don_rac.py` và `221 1 ops/don_rac_test.py`: 2 tệp, 234 dòng thêm, dưới 6/450. Neo ADR-0053 `8ab100793df9831505f495543a74044b91c2c9ab` có blob của ADR, cha thứ nhất chưa có, và nằm trên first-parent của `origin/master` cục bộ. Độ mới của ref từ xa **KHÔNG ĐO ĐƯỢC** offline. |
| `pham_vi_e` | Hai entrypoint production đúng như bảng: lịch trên Ubuntu và các lệnh dọn sau merge trong skill `land-packets`. Giữ phạm vi hành vi B; thay đổi là được tiếp tục sau khi một phép đo mới khớp. D5.4/D5.5 và D7 vẫn áp. D9 xếp xoá theo D5, tạo tag theo D4 ra ngoài E4; phạm vi tag toàn kho của lịch rộng hơn nhánh hồ sơ D4 đã được ghi ở đặc tả DON-RAC-C (`wp1793-r2.md` tại `663f9fd5538d9cbbf3831c0233b3cc27e567f869`, 613 tag dự kiến, Q1 về bật làm thật, merge `01c8fdab071802e04f86d05b03970ca6ace7c759`). Bản vá không thêm điểm gọi, sửa quyền, hoặc đổi/xoá tag. Trần đếm một lượt thử xoá, phép đo cho ba tag khi hai nhánh còn PR mở. |
| Bảng việc cần chủ kho | ADR-0067 QĐ2 yêu cầu plan Mission đã duyệt bao trùm để tự đóng băng. Nội dung plan #1506 hiện hành và tiền đề packet vắng trong plan **KHÔNG ĐO ĐƯỢC** offline. Cổng lease hiện chỉ cho `ducthangho`, kiểm `granted_by` và actor khi có. Audit người là một đường K4 nếu dùng. M7 neo H và bao trùm dọn hậu merge. Miễn cổng đòi đúng chủ kho, mã, neo và lý do. Riêng hàng K6 khai sai đường do F04; cần bằng chứng Windows đúng H hoặc miễn hợp lệ. Chưa có bằng chứng live về lease, audit, duyệt hoặc miễn. |

## CHỐT WINDOWS

`windows: required` theo ADR-0060 M3 bước 2 trên B..T.

1. Bước 1 không khớp. Hai tệp mã trong `ops/`, ngoài làn lưu trữ.
2. Bước 2 khớp trên dòng thêm `ast.parse(MA["don_rac"].read_text(encoding="utf-8"))` của z03. Classifier thực trả `required` khi đưa vào nguyên đặc tả khai `unknown`. Dừng tại bước 2.

M3 yêu cầu đo cặp B/T trên máy Windows của chủ kho, với tập test và kết quả theo M3(a–c), cộng Windows CI. K6 cần chứng cứ ứng viên đúng H. Nhật ký ASUS ghi đúng blob mã T và kết quả z01/z02 2/2, nhưng blob test `047a2aa43d7ae3145ec98b1c21e3b76ffda5d1af` khác blob đóng băng và không có z03. Kho cục bộ thiếu blob thử đó nên không đối chiếu độc lập được lời khai hai ca y hệt. Windows và CI trên chính H **KHÔNG ĐO ĐƯỢC** trong lượt offline này.

## Kết luận

Hai P2 còn mở (F01, F04), không có P0, P1 hay P3 mở. Bộ đầy đủ đạt trên cây dựng T. Hai checkout đầu vào giữ nguyên HEAD và sạch theo `git status --porcelain`. Biên nhận `dac_ta-3.json` được `kiem-verdict --truoc …` xác nhận rc 0, `kiem-verdict HỢP LỆ: wp2002 dac_ta-3 ket_luan=changes_requested`. Tệp `ket-qua.json` là bản chép nguyên byte của biên nhận này.

KET_LUAN: changes_requested

verdict: changes_requested
reviewed_sha: 54ba68202368dcd4d5b6f85552e5e449c0454a9c
spec_sha256: 0dbd278efcbe493d98df7c19492b9c70dc845e7345e5ca794ceb8eac7deed4a2

## Neo và môi trường

HEAD và commit gần nhất sửa đặc tả đều là `54ba68202368dcd4d5b6f85552e5e449c0454a9c`, cây `a72841984df176fd367e9a4fb5b2e4827013edb3`. SHA-256 tệp đặc tả và bản vá khớp giá trị chỉ định. OpenAI Codex, họ GPT, Codex CLI, transport machine, Linux. Hai checkout đầu vào chỉ đọc. Thử nghiệm dùng bản sao dưới `.tmp-wp2003/`, `TMPDIR` trong sandbox và Git giao thức file.

## Kết luận tạm trước bộ đầy đủ

Tạm kết luận `changes_requested`. `z01` xanh trên T, đỏ đúng tiền tố A2 trên B, giết 36/36 đột biến khai báo. Biến thể `stale_return` xanh trong ô `nhanh --toi-da 100 --ap-dung` dù gương thực dùng còn lệch ở lần hỏi GitHub đầu tiên, trái điều kiện được hứa cho ô này. Đối chứng làm thật trên máy chủ Git cục bộ: B dừng trước API; T giữ nhánh theo D5.4; biến thể xoá nhánh. A1 đạt cây đúng và đỏ trên cây sai, mode sai. A3 đạt trên B/T và đỏ trên hai đối chứng. Classifier trả `unknown`, chốt `not_required` theo bước 4 M3. Ghi kết luận này trước khi chạy bốn mảnh đầy đủ.

## ĐỐI CHIẾU PACKET TRƯỚC

| Finding của wp2002 lượt 3 | Xử lý trong wp2003 | Bằng chứng tự đo |
|---|---|---|
| F01 · `nghiem-thu-khong-phu-tung-chot` · `mixed_drift` | Đã xử đúng phần lệch hỗn hợp. | `python3 -B probe.py z01 mixed` trả rc 3, `DO:z01_guong_lech_thi_do_lai:nhanh  lon lệch 1`. Danh sách `z_*` có `z_lech_hon_hop_van_nhan`, cả 36 mục đều `GIET` qua bốn mảnh. |
| F01 · cùng lớp · `argv_via_path`, `call_alias` | Đã thu lời hứa đúng như bảng kế thừa. Hai biến thể vẫn lọt ở `--toi-da 1`, giá trị ngoài ma trận. Ghi nhận phạm vi đã thu theo quyết định của chủ kho. | Registry T có `z01` và 36 đột biến `z_*`. `python3 -B probe.py z01 argv_via_path call_alias` cho rc của ca 0/0. Phép đo mới về gương thực dùng thuộc một ô có trong ma trận hiện tại, xem F01 bên dưới. |
| F04 · `phan-loai-cong-windows-sai` | Đã xử. | `bash a1-windows.sh` cho `B/T unknown hits = [] M9 = True`. Thêm lại từ khoá `encoding=` trong cùng tệp kiểm thử ở cây đối chứng thì `required`. |

Mã sản xuất ở wp2002 r3 và T đều neo blob `d9227af2f4515cf577c3d3460a8b0667c038b1ca`. Đối chiếu ở đây là với packet tiền nhiệm. Bản ghi ADR-0069 Q5 của wp2003 có `doi_chieu: []` vì đây là lượt 1.

## G1–G3 đối chiếu với mã T

- **G1.** `ops/don_rac.py:136–157` khởi tạo gương nếu cần một lần. Mỗi vòng chạy `fetch -q --prune --force` cho heads và tags, `ls-remote --heads` và đọc `refs/heads`, dựng hai tập (tên, SHA) mới. Vòng lặp chọn 1 hoặc 3 lần theo `a.lenh`. Các cờ chạy khô, áp dụng, packet, đợt và trần vẫn đi qua cùng `TienDo`. Khớp thì trả ngay chính `g`; lệch thì về fetch kế tiếp ngay. Lệch cả ba ném `Dung(3)`, hai hiệu tập của lần cuối lấy tối đa năm mục mỗi bên, giữ đúng mẫu của B. `main` thoát trước ghi biên nhận. Ghi vết qua CLI và đối chứng 1/2/4 vòng xác nhận thứ tự và cận. T thử làm thật với lease mới nhận giữa fetch và `ls-remote` cho `giu/D5.4`, giữ nguyên nhánh; B dừng rc 3.
- **G2.** B dùng `!=` để dừng, T dùng `==` để trả. Mỗi lần đo vẫn yêu cầu hai tập bằng nhau, bao gồm nhánh thừa, thiếu lẫn cùng tên khác SHA. Lỗi rc Git ở fetch, `ls-remote` hoặc đọc ref được `git_ra` đổi thành `Dung(3)`, vòng không bắt lỗi và `TienDo` chưa gọi GitHub. CAS nhánh theo SHA, quét lease D5.4, kiểm hiện vật D5.8 và hai đường D7 giữ nguyên. Kiểm chứng ở output nhắm đích và ca CAS/PR của cả B/T.
- **G3.** `may` trực tiếp luôn một phép đo. Thông điệp lệch giữ nguyên dạng và ranh giới tối đa năm mục cho mỗi vế. Tiền tố lỗi do công cụ tạo không mang tín hiệu lệch, đối số và stderr của Git vẫn được chép vào lỗi. `boc.py` tối đa ba lần gọi lõi khi `e.ly_do` có đúng cụm `gương lệch`; lỗi GET qua `gh` được bọc thử REST ẩn danh. B/T trực tiếp và qua bọc giống nhau, cả chạy khô và `--ap-dung`. Lỗi fetch thường dừng sau một lần; giả stderr chứa tín hiệu thì bọc gọi ba lần. Lỗi `gh` trực tiếp dừng rc 3, bọc cho rc 0 với REST giả. Đây là phép đo Linux chạy cùng mã bộ bọc.

## BẢNG LỚP

| class_slug | Finding | Trạng thái | Phạm vi quét |
|---|---|---|---|
| `nghiem-thu-khong-phu-tung-chot` | F01 | Mở · P2 | CLI đến caller và gương thực dùng; vết lỗi Git, tín hiệu, biên nhận, nhánh/tag/PR; chia mảnh 36 đột biến, đối chứng lease và phép đo đúng điểm gọi đầu tiên. |
| `a1-phan-loai-thieu-tep` | F02 | Mở · P3 | Tệp sai, mode sai, cây thiếu tệp, hợp đồng dòng kết quả và trường hợp lỗi tiền kiểm. Chốt vẫn fail-closed. |
| `mo-ta-trung-che-do-z01` | F03 | Mở · P3 | Đếm riêng cấu hình CLI và cách chạy fixture; quét các hàng toàn kho, packet, chạy khô và áp dụng. |
| `phan-loai-cong-windows-sai` | — | Đã xử từ packet trước | Đọc cả diff B..T và khai YAML theo thứ tự M3, đối chứng từ khoá và ràng buộc K6. |
| `pham-vi-tham-quyen-xoa` | — | Không mở finding | D5, D6, D7, D9, lịch và hậu merge, CAS, giới hạn nhánh và phạm vi tạo tag hiện hành. |
| `phan-biet-loi-git-voi-guong-lech` | — | Không mở finding | Lỗi Git qua CLI, qua bọc có và không có chuỗi trùng; A3 với các đối chứng. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien`, `kho-muon-doi-tuong-khong-duoc-giu`, `xoa-tac-dong-dich-lien-ket`, `ban-sao-luu-khong-phuc-hoi-du`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone`, `pham-vi-chot-giu-thu-muc` | — | Không mở finding | Mã ứng viên, PR và thư mục sau bước đo giữ nguyên trong diff. Đối chiếu ca cũ nhắm đích, bộ bọc và bộ đầy đủ. |

F01 thuộc lớp kế thừa với hai lần xuất hiện. Biên nhận lượt này làm lớp đến lần thứ ba theo ADR-0069 Q3–Q4. Phiên giữ việc xét lại cách làm và ghi mục sổ neo đúng lượt. Lượt offline này không đo được trạng thái sổ từ xa.

## FINDING

### F01 · P2 · `nghiem-thu-khong-phu-tung-chot` · z01 đo thư mục chỉ định thay vì gương thực dùng

Đặc tả ở mục *Mọi chế độ khác* hứa gương thực dùng phải khớp tại lần đầu hỏi GitHub, trong đó có ô `nhanh --toi-da 100 --ap-dung`, thêm nhánh ở lần đo đầu. Callback `gh` tại `ops/don_rac_test.py:1506–1510` chỉ ghi `G` và ngắt. Điều kiện ở dòng 1553 đọc cứng `k.t / "guong"` sau khi `main` trả về. Nó không quan sát gương được đặt vào `TienDo.g` tại `ops/don_rac.py:165`.

Trong `.tmp-wp2003/`, `python3 -B probe.py make` tạo biến thể `stale_return` trên bản sao. Biến thể đo lại và cập nhật đủ gương đã chỉ định, nhưng trả bản sao cũ cho `nhanh --ap-dung`. `python3 -B probe.py z01 stale_return` cho rc 0; `python3 -B z-guard.py` quan sát `TienDo.g` ngay trong callback và cho rc 3, `DO:…:nhanh --toi-da 100 --ap-dung them lệch 1: gương thực dùng không khớp tại G`, còn T rc 0.

`python3 -B probe.py lease` cho thấy hậu quả trên kho bare thử: nhánh đã gộp `x` giữ nguyên SHA, một ref lease mới giữ `x` xuất hiện giữa fetch và `ls-remote`. B rc 3, không API, giữ `x`. T rc 0, ghi `giu/D5.4`, giữ `x`. Biến thể rc 0, ghi `da_lam`, `x_exists False` dù lease vẫn còn trên máy chủ. CAS trên chính `x` không bắt được lease mới ở ref khác. Mã T thật trả chính gương đã so khớp. Finding nằm ở điều kiện của một ô đã hứa, không yêu cầu thêm ô hay mở rộng bảng 36 đột biến.

**Vá theo lớp.** Ghi lại đường dẫn thực đặt trên đối tượng tiêu thụ gương khi dựng `TienDo`. Kiểm nhánh/tag của chính gương đó trong callback `gh`, trước khi ngắt ở lần đầu. Dùng cùng chốt cho mọi ô đến được G. Đối chứng trên bản sao cho T xanh và biến thể đỏ đúng ô.

```python
def gan_va_ghi(td, ten, gia_tri):
    gan_goc(td, ten, gia_tri)
    if ten == "g":
        guong_dung.append(gia_tri)

def gh(duong, *_):
    if "G" not in vet:
        bang(guong_dung and ref(guong_dung[-1]) == ref(k.mc),
             "gương thực dùng không khớp tại lần hỏi đầu tiên")
    # Tiếp tục ghi vết và trả kết quả giả của ca.
```

### F02 · P3 · `a1-phan-loai-thieu-tep` · A1 sai cây do thiếu cả hai tệp lại báo không đo được

`bash a1-windows.sh` với B hợp lệ, T là commit bỏ cả hai tệp trong write set cho `missing rc=1` và không in `A1 DO`. `git ls-tree T` đo được tập rỗng, rồi `[ -n "$m" ]` thoát theo `-e` trước khi so cây. Theo hướng dẫn đọc output đây là “không đo được”, dù cây sai xác định được. Chốt không báo đạt. Cho nhánh kiểm mode in `A1 DO` khi thiếu mỗi đường dẫn hoặc để bước so cây xử phần thiếu.

### F03 · P3 · `mo-ta-trung-che-do-z01` · số cấu hình CLI ở phần “Mọi chế độ khác”

`z-guard.py` ghi 11 cấu hình dừng ở G; `pr` toàn kho chạy khô đã có ở phần chạy đến hết. Có 10 cấu hình CLI khác phần đầu. Viết “11 cấu hình thử dừng ở G, gồm `pr` chạy khô được lặp lại” để đọc đúng số và phạm vi. `nhanh --ap-dung` không có trần hợp lệ với parser nằm ngoài danh sách cấu hình đã liệt kê riêng.

## BẢNG SĂN

Các lệnh chạy từ `.tmp-wp2003/`, với `TMPDIR="$PWD/tmp"`, `GIT_ALLOW_PROTOCOL=file` và Python `-B`. Gh và mọi đích ghi đều là fixture. Nhật ký từng lệnh nằm trong `logs/`.

| Hướng | Lệnh | Output thực |
|---|---|---|
| Neo nội dung, mode sai và cây thiếu tệp | `bash a1-windows.sh` | `A1 DAT 1ff0d5e07b56d9c7ca85b1b46a38b04a6498704c` rc 0; cây sai `A1 DO: T co cay a72841984df176fd367e9a4fb5b2e4827013edb3, dung ra 1ff0d5e07b56d9c7ca85b1b46a38b04a6498704c` rc 0; mode sai `A1 DO: mode sai o 24b389e922ffffc8f601ea68cd9d595d3b01563d: 100644` rồi `100755`, rc 0; thiếu cả hai `missing rc=1`. |
| Ranh giới CLI, thứ tự và số vòng, ngắt khi lỗi Git | `python3 -B cay-T/ops/don_rac_test.py --mot-ca z01_guong_lech_thi_do_lai`, lặp với `DON_RAC_MA="$PWD/../cay-kho/ops/don_rac.py"`; `python3 -B ../manh.py cay-T <i> 4 z` | T rc 0, B rc 3 với `DO:z01_guong_lech_thi_do_lai:nhanh  them lệch 1 hỏng '': rc=3, ('FLR', '')`; bốn mảnh đều rc 0, mỗi mảnh 9/9 đột biến. |
| Lệch hỗn hợp, SHA và tập tên | `python3 -B probe.py z01 mixed` | `mixed rc=3 DO:z01_guong_lech_thi_do_lai:nhanh  lon lệch 1 hỏng '': rc=0, ('FLR', 'G')`. |
| Dùng nhầm gương sau phép đo | `python3 -B probe.py z01 stale_return`; `python3 -B z-guard.py`; `python3 -B probe.py lease` | Ca gốc `stale_return rc=0`; ca quan sát tại G in `stale_return.py rc=3 DO:…:nhanh --toi-da 100 --ap-dung them lệch 1: gương thực dùng không khớp tại G`. B/T/biến thể có `x_exists True/True/False`, `GH 0/2/5`. |
| Hai tầng đo của `may`, A3 và đối chứng | `python3 -B a3.py ../boc.py <đường-dẫn-mã>` với B, T, `mutants/may_three.py`, `mutants/no_signal.py` | B/T `A3 DAT [(0, True, 1), (0, True, 2), (0, True, 3), (3, False, 3)]`; ba vòng ở lõi cho `A3 DO`, ô cuối `(0, True, 4)`; mất tín hiệu cho `A3 DO`, các ô có lệch `(3, False, 1)`. Bốn runner rc 0 theo hợp đồng. |
| Biên lỗi Git và fallback REST, `may` trực tiếp/qua bọc | `python3 -B probe.py may` | B/T cho cùng các tuple (rc, biên nhận, fetch, ls-remote, gh, REST) ở cả hai mode. Fetch thường hỏng `(3, False, 1, 0, 0, 0)`. Có tín hiệu ở stderr qua bọc `(3, False, 3, 0, 0, 0)`. Lỗi gh trực tiếp `(3, False, 1, 1, 1, 0)`, qua bọc `(0, True, 1, 1, 2, 2)`. |
| CAS nhánh, PR toàn kho và packet, phục hồi, trần xoá | `python3 -B cay-T/ops/don_rac_test.py --mot-ca <ca>` trên B/T với `h9_cas_va_loi_khac`, `p10_dong_pr_cu_cua_packet`, `p11_lich_dong_pr_da_gop_va_fork`, `m14_sao_luu_phuc_hoi_du`, `h4_toi_da_cu_nhat_truoc` | 10 lần rc 0. |
| Trần xoá so với tag và giới hạn tag đổi giữa lần đo | `python3 -B scope-extra.py` | B/T cùng `tran rc=0`: tạo ba tag, giữ x/y theo D5.3 và chỉ xoá z. B/T cùng `tag drift rc=0 ('da_lam', None) x_exists False tag_exists False` khi chỉ tag đổi sau fetch. |
| Đường xanh/đỏ của bước lịch | `python3 -B a4.py` | `ok rc=0 ['nhanh', 'pr'] ['nhanh.json', 'pr.json'] A4=DAT`; `nhanh-do rc=3 ['nhanh'] [] A4=DO`; `pr-do rc=3 ['nhanh', 'pr'] ['nhanh.json'] A4=DO`; `pr-thieu rc=0 ['nhanh', 'pr'] ['nhanh.json'] A4=DO`. |
| M3, K6 và K7 | `bash a1-windows.sh`; `python3 -B -W ignore::SyntaxWarning k6.py` | `B/T unknown hits = [] M9 = True`. K6 fixture thiếu chốt hoặc chốt lệch H rc 12; comment chủ kho đúng H rc 0; cùng comment đối với diff thêm `encoding=` rc 12 ở K6; thiếu chứng cứ K7 rc 12 ở K7. |

## BẢNG ĐO

| Mục | Kết quả |
|---|---|
| A1 · nội dung | Đạt trên cây đúng. Khối Bash trùng hoàn toàn sau khi thay bốn chỗ điền bằng `"$@"`. Patch SHA-256 `349f7b09623be51c0ba43fbf8598910a1791b1eca4d8ada280623dee3cba1b58`. B dựng `cee6cc0ba6e2c2bf9a23372d9f443d2629287fdb`, cây `a72841984df176fd367e9a4fb5b2e4827013edb3`; T dựng `9f4342c16bfa9b3f002e8b264c10647fded5e660`, cây `1ff0d5e07b56d9c7ca85b1b46a38b04a6498704c`. Hai blob B `c0f3a3952c790909ae5fadfff800106139cf9e22`, `0a61eeceb4f87e0ffcba16b5e59b0044034b761e`; hai blob T `d9227af2f4515cf577c3d3460a8b0667c038b1ca`, `45cc470dbb348294425938164e81e4752843cc2a`; cả bốn mode `100644`. Dùng shim `mktemp` chỉ để giữ tệp tạm trong sandbox qua `env -i`. Cây sai và mode sai lên đúng dòng đỏ. Cây thiếu cả hai fail-closed sai nhãn, xem F02. |
| A2 · z01 và đột biến mới | T rc 0, B rc 3, stdout đúng tiền tố hai dấu cách A2, không có `HONG:`. Ca/đột biến/tự kiểm theo mảnh 0: 1/1 · 9/9 · 0/0; mảnh 1, 2 và 3: 0/0 · 9/9 · 0/0 mỗi mảnh. 36/36 đột biến khai báo đỏ đúng ca. Hợp đồng quan sát gương ở ô làm thật còn F01. |
| A2 · bộ đầy đủ | Đạt trên bản sao T. Theo thứ tự ca, đột biến chính và tự kiểm, mảnh 0 19/19 · 46/46 · 2/2, rc 0; mảnh 1 19/19 · 46/46 · 2/2, rc 0; mảnh 2 19/19 · 46/46 · 1/1, rc 0; mảnh 3 19/19 · 45/45 · 2/2, rc 0. Không có mục HONG. Tổng **76/76 ca, 183/183 đột biến chính, 7/7 tự kiểm**. |
| A2 · lint và CI | Ruff ghim `0.17.8`, `All checks passed!` rc 0 với `--no-cache --select F` trên hai tệp. `git diff --check B T` rc 0. `scripts/tl.py --selftest` bỏ theo yêu cầu. CI PR, `full_mutant_audit` thực trên H, connector và audit người **KHÔNG ĐO ĐƯỢC** offline. K7 đỏ đúng khi thiếu chứng cứ ở fixture. |
| A3 · bộ bọc | Đạt. Chạy khối `a3.py` trích nguyên văn trên B/T với `boc.py`; phép đối chứng đổi tín hiệu hoặc cho lõi `may` đo ba lần đều in `A3 DO`. |
| A4 · sau land | **KHÔNG ĐO ĐƯỢC** sau land. Workflow Ubuntu checkout `github.sha`, `set -euo pipefail`, upload `out/` với `if: always()`. Thân bước trên remote cục bộ và gh giả phân biệt được từng lệnh lỗi và trường hợp rc 0 mà mất biên nhận. A4 không chặn merge. |
| Kích thước | Đạt. `git diff --numstat B T` cho `13 12 ops/don_rac.py` và `122 1 ops/don_rac_test.py`, 2 tệp, 135 dòng thêm, dưới trần 6/450. Neo `8ab100793df9831505f495543a74044b91c2c9ab` có blob ADR-0053, cha chưa có, nằm trên first-parent `origin/master` cục bộ. Độ mới của ref từ xa **KHÔNG ĐO ĐƯỢC**. |
| `pham_vi_e` | Giữ hai điểm gọi đã khai: workflow lịch trên Ubuntu và hậu merge qua `land-packets`. Thay đổi duy nhất trong mã thật là tiếp tục sau khi đo lại và khớp. Chốt D5, CAS và hai đường D7 áp như B. ADR-0070 D9 xếp xoá theo D5 và đặt tag theo D4 ngoài E4. Phạm vi tag của lịch rộng hơn nhóm nhánh hồ sơ D4 đã có từ DON-RAC-C, đặc tả `wp1793-r2.md` tại `663f9fd5538d9cbbf3831c0233b3cc27e567f869` ghi dự kiến 613 tag và Q1 về bật làm thật, merge `01c8fdab071802e04f86d05b03970ca6ace7c759`. Bản vá giữ phạm vi này, không đổi quyền và không đưa thêm thao tác xoá hoặc dời tag. |
| Bảng việc cần chủ kho | QĐ2 chỉ cho tự đóng băng khi Mission đã duyệt hướng bao trùm việc. Tiền đề packet vắng trong plan #1506 **KHÔNG ĐO ĐƯỢC** offline. Cổng cấp lease giữ danh sách `ducthangho` và kiểm quyền người cấp. K4 nhận audit người đúng H nếu dùng đường đó; K6 fixture xác nhận đúng comment chính chủ neo H; M7 còn duyệt đúng SHA và bao trùm dọn hậu merge. Miễn cổng đòi quyền và neo, mã, lý do theo ADR-0060. E5 không phát sinh thay đổi mã chốt hay danh sách thẩm quyền. |

## CHỐT WINDOWS

**`windows: not_required`**, theo ADR-0060 M3 bước 4 trên diff mã B..T.

1. Bước 1 không khớp: hai tệp `ops/*.py` ngoài làn M8.
2. Bước 2 không khớp: hai đường dẫn không nằm trong nhóm phải đo Windows, không dòng thêm/sửa nào mang từ khoá M3, đặc tả khai `unknown`. Classifier thực trả `unknown` trên toàn diff. Đối chứng `encoding=` chuyển sang `required`.
3. Bước 3 không khớp: hai tệp mã Python ngoài nhóm tài liệu và bản ghi thụ động.
4. Chốt `not_required`: vòng lặp mới dành cho `nhanh` và `pr` ở lịch Ubuntu và các lời gọi hậu merge qua shell. Vòng dùng lại ba lệnh Git, cách parse và xử lý lỗi có sẵn. Đường `may` hai máy Windows gọi vẫn đo đúng một lần ở lõi; A3 và đối chứng lỗi/bọc B/T khớp. Chốt này áp cho nội dung đóng băng đã đo.

K6 vẫn trả `unknown` trên máy và đòi comment chủ kho `windows: <H> not_required` đúng SHA ứng viên. Fixture xác nhận việc thiếu comment hoặc comment lệch H không làm K6 xanh. Runner Windows và biên nhận CI của H thật **KHÔNG ĐO ĐƯỢC** offline.

## GHI NHẬN

- `argv_via_path`, `call_alias` và biến thể `cap_one` chỉ kích hoạt tại `--toi-da 1`; `z01` rc 0 ở cả ba. Giá trị này nằm ngoài ma trận đã đóng băng, dù CLI hợp lệ. Đo ở `--toi-da 100` của F01 là một trường hợp khác, đúng ô đã hứa.
- Giới hạn có sẵn ở B: heads là tập dùng để quyết định thành công. Tags được fetch cùng lượt, thay đổi riêng của tag sau fetch không được phát hiện. Đối chứng `scope-extra.py` gỡ tag trên remote bare ngay sau fetch. Cả B/T cùng ghi `da_lam` và remote thử mất cả tag lẫn nhánh. Sau khi hai tập heads đã khớp, CAS chỉ bảo vệ SHA của nhánh bị xoá. PR toàn kho so SHA đầu PR với gương trước khi gọi API; đường packet dựa vào phạm vi và bằng chứng land, API đóng theo số PR. Giới hạn giữ nguyên trong mỗi phép đo của T và được ghi ở mục ngoài phạm vi.
- Ref/truyền object hỏng sâu **KHÔNG ĐO ĐƯỢC** trong lượt này. Muốn đo cần một máy chủ Git cục bộ trả lỗi ở bước nhận hoặc đọc object trong lần fetch thứ hai sau một lần lệch thật, rồi kiểm cả rc, stderr, biên nhận, vết API và tập refs. Phép đo đã làm tiêm kết quả Git rc 128 tại ba chỗ của từng lần đo như ma trận.
- Tần suất máy chủ lệch ba lần liên tiếp, trạng thái plan Mission, lease, uỷ quyền, CI và lần chạy lịch sau land **KHÔNG ĐO ĐƯỢC** offline. Các phép đỏ của K6/K7 và A4 dùng dữ liệu fixture.

## Kết luận

Một P2 và hai P3 mở. Bộ kiểm `don_rac_test.py` chia bốn mảnh đạt trên Linux, A3 đạt và phân loại Windows đã chốt theo bước 4. Mã T giữ nhánh có lease mới trong đối chứng. F01 yêu cầu chốt đo chính gương thực dùng ở ô làm thật. Hai checkout đầu vào giữ nguyên HEAD và sạch.

`python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-1.json` trả rc 0 và in `kiem-verdict HỢP LỆ: wp2003 dac_ta-1 ket_luan=changes_requested`. Tệp kết quả của lượt là bản sao nguyên byte của biên nhận.

KET_LUAN: changes_requested

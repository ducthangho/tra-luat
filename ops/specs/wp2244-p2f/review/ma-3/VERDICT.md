verdict: changes_requested
reviewed_sha: d64430aa92b72e81186307efae95a29c4369b9f3
base_sha: 0ebd9fb76bb022c948828cd01e5e3484403f527d
spec_sha256: 03012fd54b09e8d36db608c0c384bac77e06241f5027019371b68fa53e7bc08a
tree_sha: 9430c42741d8ce09f79c9e4b96fca865827bba27
packet: wp2244-p2f r3 g1 · ma/3
reviewer: openai_codex · GPT-6 · Codex tại máy · machine/local

Bản vá SHA-256 `3e5bba5f20d4f21176c30c45b1f43d05df4229f6dbe2c012ef9a81921418e475`. T có đúng một cha B. Hai băm khớp bản đóng băng và đối tượng tại commit cấp đặc tả trong lease. A1 tự dựng lại đúng tree T, đối chứng thay T bằng B in `A1 DO`. Hai blob của write set khớp bảng đặc tả.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn PROTOCOL §8 | Bằng chứng tự đo |
|---|---|---|
| F06 · `nghiem-thu-khong-phu-tung-chot` | **ĐÃ VÁ THẬT** | Với `boc-hard-link.py`, ca j lấy từ blob ma/1 trả rc 0. Ca j của T trả rc 3 tại `lien-ket skip-worktree`, ảnh bung thiếu mục `d`. `boc-tep-thay-lk.py` cũng trả rc 3 tại đó và ảnh bung hiện `d` là tệp thường. Bọc thật đạt trên cả hai Python. |
| F07 · `nghiem-thu-khong-phu-tung-chot` | **ĐÃ VÁ THẬT** | Với `boc-dich-sai.py`, ca j lấy từ blob ma/2 trả rc 0, ca j của T trả rc 3 tại `lien-ket skip-worktree`. Ảnh bung ghi nguyên chuỗi đích dùng dấu gạch chéo ngược trên POSIX. `cay_du` dùng `os.readlink`, và phép so ở dòng 3289–3290 giữ nguyên chuỗi đích. |

Hai bản ca cũ được lấy bằng `git show` vào thư mục tạm và chạy với cùng công cụ của T. Diff ma/2 → T giữ nguyên blob script bọc và chỉ sửa ca j (+5/−7). Bọc chỉ đổi tên làm i và j đỏ ở chốt quét thư mục cha dù đã có biên nhận `da_lam`.

## FINDING

### F08 · P2 · `nghiem-thu-khong-phu-tung-chot` · điều nghiệm thu (4)

`wp2244-p2f-r3.md:247` yêu cầu đích của liên kết còn nguyên. Ở `ops/don_rac_test.py:3262–3276`, ca j tạo thư mục đích `ngoai` với tệp `b`; các ảnh trước khi dọn chỉ bao phủ từng clone. Phép so ở dòng 3289–3290 bao phủ cây bung và giá trị đích của symlink `d`. Với cây đích thật, dòng 3291 chỉ đọc `ngoai/b` và so byte. Nếu lượt áp dụng thêm một mục vào `ngoai`, hoặc thay `ngoai/b` bằng một symlink đọc ra cùng byte, toàn bộ các chốt đó vẫn đạt. Vì vậy A2 chưa xác nhận cây đích của liên kết được giữ nguyên.

Chốt có thể dùng `cay_du(ngoai)` trước khi dọn và đối chiếu sau từng lượt để bắt thay đổi về mục, loại và byte. Đây là khoảng trống của ca kiểm đã có ở ma/2; F06 và F07 vẫn đóng theo các phản chứng riêng ở trên. **CHỜ ĐIỀU PHỐI ĐO** — chạy j với bọc đối chứng thêm một tệp vào `ngoai` trong lượt áp dụng, giữ nguyên `ngoai/b` và gói, để xác nhận hiện tượng suy từ mã.

## BẢNG LỚP

| `class_slug` | Kết quả lượt ma/3 | Bằng chứng và số lần |
|---|---|---|
| `nghiem-thu-khong-phu-tung-chot` | Mở P2 · F08. F06, F07 đóng. | Quét b/e/f/g/h/i/j theo từng hàng của bảng mục tiêu. Đối chứng gói sai loại, sai đích, thiếu tệp, sai byte, tệp thay liên kết và chỉ đổi tên đều đỏ ở chốt tương ứng. Còn vế bảo toàn cây đích trong j. Hai lần kế thừa và ba lượt mã có finding, tổng 5. |
| `pham-vi-chot-giu-thu-muc` | Không có finding lượt này. | P0/P1 qua b/e/f/g, so thứ tự chốt, lý do giữ, phạm vi duyệt và đường lỗi. Giữ số đếm 2 kế thừa. |
| `ban-sao-luu-khong-phuc-hoi-du` | Không có finding mới về mã chạy. | P2 qua h/i/j, soi10–13; so byte index và hai đường gói tar/diff. Giữ số đếm 2 kế thừa. |

Bảy lớp khác khai kế thừa 2 và năm lớp khai kế thừa 0 giữ nguyên số đếm. Hai mục sổ xét lại của ma/1 và ma/2 khớp lớp, lượt, SHA và băm đặc tả đã lưu. Với F08, lớp nghiệm thu đạt lần thứ năm. ADR-0069 Q3.2 và Q4.3 áp dụng dừng cứng, tách phần còn lại. Sổ ma/1 và ma/2 ghi các lần xét lại đã qua.

## BẢNG SĂN

| Hướng độc lập | Bằng chứng |
|---|---|
| Nguồn đóng băng và phạm vi ghi | Hai HEAD và cha duy nhất khớp, hai SHA-256 khớp, hai blob mode `100644` khớp. A1 đối chứng dương và âm cho hai cây khác nhau. Chỉ hai tệp trong lease, blob công cụ `ops/don_rac.py` là `2583802d1ca5891f94890b302071bc61483c93ee` ở cả B và T. |
| P0 và ưu tiên khi có lỗi đọc | Bọc dòng 256–273 kiểm liên kết, nguồn dùng chung rồi phần sót. a/b/e xanh trên T; bọc B cho `D8.doc_loi` ở mẫu b và `se_lam` ở mẫu e. Lõi dòng 764–789 có các nhánh chặn trước khi chuyển thư mục cho bọc. |
| P1 và ranh giới duyệt | Dòng 55–70 xét tên trước, bỏ đúng `.git` của ứng viên ở gốc, dùng stat không theo symlink và bỏ junction. Dòng 240–252 chạy sau chốt gốc hoặc sau kiểm tuổi và trả lại hàm bằng `finally`. f/g đo worktree, tên byte lạ, phạm vi packet, đích ngoài cây, junction giả và hai lỗi đọc. |
| P2 và index | Dòng 211–230 đọc bản chép index thật, dựng lại index HEAD và index từ `ls-files` theo NUL. h/i đo cờ, mốc giờ, mode, gitlink, staged, worktree và byte index. soi10 bắt staged ở split index, sparse và tên lạ; soi11 giữ hai mẫu xung đột ba stage ở cả hai lượt. |
| P2 và vật thế chỗ | soi12 trên T gỡ ba mẫu với `a/note.txt` ở tar, giữ mẫu có bản staged. soi13 trên B và T đưa symlink và thư mục thế chỗ đã stage vào `diff.patch` rồi gỡ. j đo thêm cả hai cờ ở đường tar và hai bố trí đã add ở đường giữ. |
| Độ phủ nghiệm thu, ảnh và trạng thái | Đọc toàn bộ b/e/f/g/h/i/j và đối chiếu từng vế trong bảng. i/j bắt tên sót với bọc chỉ đổi tên. Năm bọc làm hỏng tar làm j đỏ. Hai trạng thái của j dùng ảnh cây và byte index ở các mẫu yêu cầu. Đường xác nhận ảnh cây đích còn thiếu như F08. |
| Bảng đăng ký | Nạp ba bảng ở B và T. `CA` 125 → 130, thêm f–j. `DOT_BIEN` 362 → 384, thêm 24, bỏ đúng hai mục đã duyệt `r2244_sot_khong_go` và `r2244_sot_xoa_sau_khi_hong`, đổi đúng neo `r2244_nuot_loi_thu_muc`; nhóm `r2244_` 20 → 42. `TU_KIEM` 15 → 15, từng mục nguyên vẹn. ID chung giữ thứ tự và cả ba bảng không trùng ID. |
| Thay đổi đặc tả r2 → r3 | Blob r2 có băm `af9543ff21aa7d000c1ea8f1841d6d037b057855f9f8b50d0ffcb6c0e272d76a` khớp sổ ma/2. Diff cập nhật revision, lịch sử, tên và băm bản vá, blob test, lệnh A1, số dòng và số lần lớp. Câu về kết quả bung gói khớp ca j và phản chứng. Câu giữ đích nằm nguyên từ r2, còn thiếu phép đo cả cây đích theo F08. |

## BẢNG ĐO

| Lệnh / phạm vi | Kết quả |
|---|---|
| `git rev-list --parents -n 1 HEAD`, `git rev-parse HEAD`, `sha256sum wp2244-p2f-r3.md noi-dung-r3.patch` | rc 0. OID và băm khớp. Đọc lại spec blob và băm bản vá tại commit cấp đặc tả trong lease. |
| `bash a1.sh <cay-kho tuyệt đối> B T <bản vá tuyệt đối>` và đối chứng dùng B thay T | Cùng rc 0 theo giao diện A1. T in `A1 DAT 9430c42741d8ce09f79c9e4b96fca865827bba27`. B in `A1 DO` với cây quan sát `e3a7042475d7b72687480f7fbb84d30f308b4bde`. |
| `{python3,/usr/bin/python3.11} -B ops/don_rac_test.py --mot-ca <ca>` tại T, chạy song song | Python 3.13.18 và 3.11.18, mỗi bản 10/10 rc 0, tổng 20/20. |
| Bảy ca A2 tại T với `DON_RAC_BOC=.../do-san/boc-M.py` | Bọc nền trùng byte với B qua `cmp` rc 0. b/e/f/h/i/j rc 3 tại chốt ca; g rc 4 do thiếu `ben_trong`, như A2 dự kiến. |
| Các bọc đối chứng khác tại T | Chỉ đổi tên làm i/j rc 3 ở chốt xoá hết. Hard link, sai đích, thiếu tệp, sai byte và tệp thay liên kết đều làm j rc 3 tại chốt ảnh bung. |
| `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0` tại T | rc 0, `42 / 42`, không có dòng `XAU`. Chỉ tín hiệu đúng của ca đích mới được tính `GIET`. |
| `PY311=/usr/bin/python3.11 python3 -I -B ops/bien_dich_py311.py` | rc 0, `bien_dich_py311: 112/112`. |
| `python3 -B -m ruff check --no-cache --select F` trên hai tệp và `git diff --check B T` | Cả hai rc 0. Ruff 0.17.8 in `All checks passed!`. Numstat +80/−23 và +259/−7. Băm write set khớp lease. Hai tệp và 339 dòng thêm nằm dưới trần ADR-0053 với OID land kiểm trên lịch sử đầy đủ và ref master cục bộ được cấp. |
| `python3 -B ../do-san/soi10.py`, `soi11.py`, `soi12.py`, `soi13.py` tại T | Tất cả chương trình đo thoát rc 0 và in kết quả như Bảng săn. soi10 ghi riêng lượt apply báo rc 4, xem Ngoài ranh giới. soi12/13 với bọc B rc 0. soi12 giữ mẫu có bản staged do lỗi `Not a directory` ở đường sao lưu nền, T giữ sớm với `may.sua_bi_che`. |
| A3, full suite, `scripts/tl.py --selftest`, Linux CI | `not_run`. ADR-0072 và đặc tả đặt sau approve. |
| CI Windows, đo Windows, full mutant audit, CI hậu merge | `not_run`, có miễn theo kế hoạch. |

## CHỐT WINDOWS

M3 bước 1 xét làn lưu trữ M8; đây là packet mã. Dừng ở bước 2 với **`required`** vì đặc tả và lease khai `windows: required`, đồng thời diff có dòng Python dùng `os.name`. Trạng thái phép đo là `not_run`. Chủ kho miễn CI Windows, đo Windows, full mutant audit và CI hậu merge theo Issue #2100, comment `8148417511`, được chép vào đặc tả và LEASE M-3. Biên nhận K6 của lần land cần neo SHA được duyệt. Junction trong g là đồ giả; `core.filemode` tắt trong h được kiểm bằng cấu hình Git trên Linux.

## NGOÀI RANH GIỚI

- G2, G3, G4, đường `xoa_cay` và gốc clone lồng trong chỗ sao lưu thuộc các giới hạn của đặc tả hoặc nợ #2133. P1 nhận kho bằng tên `.git`, ngoại lệ kho trần và mục trong `.git` của chính ứng viên đã được khai.
- Phần sót bị lõi phân loại theo tên chờ hoặc chặn vì lỗi đọc trước khi giao qua bọc thuộc hành vi cũ. **CHỜ ĐIỀU PHỐI ĐO** — kiểm biên nhận cho phần sót có hậu tố chờ và mất `.git` để phân biệt đường lõi với đường P0.
- Đường sao lưu hiện hữu dùng `git diff --binary HEAD` thiếu dấu phân cách cho trường hợp tệp tên `HEAD`; chốt P2 có dấu phân cách và h có đối chứng clone sạch với tên đó.
- soi10 ở T gặp lỗi dựng lại bản sao lưu cho mẫu sparse có tệp sửa. Hồ sơ ma/2 ghi cùng lỗi ở B; kết quả quan sát ở T thuộc đường sao lưu cũ.
- Chép script và đổi lịch thuộc gói sau. Số liệu ASUS và Windows lấy theo giới hạn ghi trong đặc tả.

## GHI NHẬN

- Review trước push, quyền duyệt merge theo ADR-0060 và ADR-0067. Cả hai checkout dùng chỉ đọc; các ca dùng kho và dịch vụ giả cục bộ. Tệp tạm của Python nằm dưới `tmp/`. A1 dùng `env -i` nên hai clone chia sẻ riêng của nó dùng `/tmp` mặc định.
- Bằng chứng Windows, audit được miễn và cổng pha sau vẫn mang trạng thái `not_run`.
- Hai checkout sạch khi kiểm lại HEAD và `git status --porcelain --ignored`. Bản ghi JSON qua `kiem-verdict` với ma/2 và được sao y vào đường dẫn kết quả.

KET_LUAN: changes_requested

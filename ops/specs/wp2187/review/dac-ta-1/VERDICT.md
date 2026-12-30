verdict: changes_requested
reviewed_sha: 74612135fb59ea435d984227fc5c3cb0aca4ad66
spec_sha256: eed4955dcab8082c611bfec4e7c3fb16a0233eb655dd7eadf0935119cca23382

# wp2187 r1 · Review đặc tả lượt 1

HEAD của `cay-kho`, commit của tệp đặc tả và SHA-256 của byte trong checkout lẫn trong commit đều khớp. B là `60404e6a4815962d81a3a197362996f137bd251d`. T mẫu là `356f859a9515f7f5ef5d27def2f47af557630c7e`, có đúng một cha là B.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding của wp2101, đặc tả lượt 4 | Đối chiếu | Bằng chứng |
|---|---|---|
| F01 · P2 · `mo-rong-pham-vi-khi-thu-hep` | **ĐÃ VÁ THẬT** | F01 cũ nêu việc r4 khai thu hẹp theo Q3.1 trong khi bổ sung chốt biến trỏ mã và nút mô phỏng. `wp2101/so-tach.yaml` chấm dứt wp2101 ở r4 và chuyển phần còn lại sang #2187 theo Q3.2. `ISSUE-2187.md` ghi việc chủ kho duyệt mở packet mới khi đã được hỏi về cả phần chặn biến trỏ mã, m14f và m18g. Đặc tả mới công bố cả ba nhóm lọc trong G6 và khôi phục hai sửa đổi G7, khớp T:39–50,1793–1804,2221,2355–2366 và diff kế nhiệm. Dòng 46 về revision mới khi lệch nền áp cho wp2187 r1 với trần mới của Q2. |

## FINDING

### F01 · P2 · `nghiem-thu-khong-phu-tung-chot`

[Lỗi ở B, mục (5)](cay-kho/ops/specs/wp2187-r1.md#lỗi-ở-b) khai rằng `GIT_OBJECT_DIRECTORY` nằm trong nhóm làm đổi kho ngoài trong phép đo Linux khi bỏ lọc. Bố trí đo được giao là T với riêng vế lọc `GIT_*` bị bỏ. `x22` đưa `GIT_OBJECT_DIRECTORY` trỏ vào `.git/objects` của kho đối chứng trong vùng tạm và chạy `n01` (T:2353–2363). [Log đối chứng, dòng 17](do-san/doi-chung-x22.log) ghi `['GIT_OBJECT_DIRECTORY'] kho ngoai giu rc 4`. Giữ nguyên bộ lọc thì kho giữ nguyên và ca con trả 0. Như vậy chốt mã thoát phân biệt được cấu hình này trong lần đo hiện có. Lời khai hiện tại khiến người nghiệm thu ghi nhận thêm một trường hợp đã đo được tác động ghi ra kho đối chứng. Đây là sai lệch về kết quả đo theo điều (3) của ranh giới nghiệm thu.

**Quét và vá theo lớp.** Đối chiếu toàn bộ chín bộ biến, phép so năm biến trỏ mã, tổng ca, mẫu đột biến và tự kiểm với mã và hồ sơ. Khi bỏ lọc, `GIT_INDEX_FILE`, `GIT_DIR` đứng riêng, `GIT_TRACE` và `DON_RAC_TEST_CAS` làm đổi byte. `GIT_OBJECT_DIRECTORY` và cặp `GIT_DIR` + `GIT_WORK_TREE` giữ byte, cùng trả 4. `PUSH_LOI`, `LS_DOI`, `LS_THEM` giữ byte và trả 3 khi bỏ vế mô phỏng. Khi bỏ vế biến trỏ mã, chín cấu hình vẫn đạt, còn chốt `MA == GOC_MA` thất bại. Các số ca và đột biến khớp. Sửa mục (5), G6 và lời tóm tắt đối chứng theo cùng bảng kết quả, ghi riêng thay đổi byte và mã thoát theo cấu hình. Nếu muốn giữ lời khai đã quan sát thao tác ghi với `GIT_OBJECT_DIRECTORY`, đo cấu hình này trên kho đối chứng mới, độc lập với cấu hình trước, rồi lưu chế độ lọc, trạng thái byte trước/sau và mã thoát. **CHỜ ĐIỀU PHỐI ĐO** cho phép đo bổ sung đó.

## BẢNG LỚP

| Lớp | Số lần ở wp2101 lúc tách | Số lần vào wp2187 → hết lượt 1 | Finding và trạng thái |
|---|---:|---:|---|
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | 2 | 2 → 2 | — |
| `phan-giai-lenh-gia` | 2 | 2 → 2 | — |
| `nghiem-thu-khong-phu-tung-chot` | 3 | 2 → 3 | F01 · mở P2 |
| `xoa-tac-dong-dich-lien-ket` | 2 | 2 → 2 | — |
| `nhan-dang-loi-windows-m14` | 2 | 2 → 2 | — |
| `kho-muon-doi-tuong-khong-duoc-giu` | 2 | 2 → 2 | — |
| `ban-sao-luu-khong-phuc-hoi-du` | 2 | 2 → 2 | — |
| `chay-kho-khong-co-bien-ghi-ro` | 2 | 2 → 2 | — |
| `neo-commit-bi-xoa-cung-clone` | 2 | 2 → 2 | — |
| `pham-vi-chot-giu-thu-muc` | 2 | 2 → 2 | — |
| `co-lap-moi-truong-git-bo-kiem` | 2 | 2 → 2 | — |
| `khoi-dong-khi-thieu-git` | 1 | 0 → 0 | — |
| `khai-sai-lich-su-lop-ke-thua` | 1 | 0 → 0 | — |
| `mo-rong-pham-vi-khi-thu-hep` | 1 | 0 → 0 | F01 cũ đã vá thật |

Tổng mở **0 P0, 0 P1, 1 P2, 0 P3**, một lớp với một biểu hiện. Đếm từ mười lớp vào wp2101 theo `wp2101-r1.md` và bốn JSON Q5 của wp2101. Q3.2 chuyển 11 lớp có ít nhất hai lần sang wp2187, với đúng hai lần mỗi lớp. F01 hiện tại dùng slug của F04 wp2101 lượt 2 vì cùng sai lệch giữa lời khai số đo và bằng chứng phủ chốt. Đóng lớp bằng đối chiếu lại từng cấu hình và chốt với log của revision sửa. Lần xuất hiện thứ ba cần mục sổ `xet_lai_cach_lam` mới neo `wp2187`, `dac_ta`, lượt 1 theo Q4/Q6. Chưa lớp nào chạm lần 5. Lượt này tính một lời gọi và một revision đặc tả trên wp2187.

## BẢNG SĂN

| Hướng | Bằng chứng và kết quả |
|---|---|
| Cây đóng băng và mã dọn ở B | A1 xác nhận bản vá chỉ đổi bộ kiểm, hai blob và mode khớp bảng. Blob runtime chung chứa `xoa_chi_doc`, `go_clone`, cơ chế đổi tên chờ và các chốt kiểm kho của wp2167. Lịch sử B có merge #2174 của wp2165 và #2171 của wp2167. |
| G1 · Bảng mã, kết thúc dòng và đặt giờ | B ghi stub bằng encoding mặc định. Mã hóa trực tiếp `GH_GIA` của B bằng cp1258 và cp1252 đều cho `UnicodeEncodeError` tại U+1ECD. B ghi m16 bằng `write_text` và truyền `follow_symlinks=False` thẳng khi đặt giờ. T:3284–3286 bật lại UTF-8 cho bộ kiểm. T:292–297 gỡ biến này khi phóng công cụ trên Windows, còn `z01` và các ca nạp tại chỗ dùng tiến trình của bộ kiểm. T:1114–1140 có đủ ba nhánh đặt giờ. T:1869 cố định LF cho m16. T:1020,1027 cũng cố định LF cho stub shell của l02 và đọc dấu UTF-8. |
| G2 · Lệnh giả và Git vắng | B dựa vào shebang, rồi `execv` để gọi Git thật. T:42 ghim Git tuyệt đối hoặc giữ `None`. T:157–184 chạy stub qua Python theo đường dẫn tuyệt đối ở cả hai nhánh `runpy` và `chen`. Windows dùng `subprocess.run` chờ Git thật. Mất stub thì ghi fd 2, thoát 97 và `Kho.chay` chuyển thành `RuntimeError` (T:298–299). T:200–212,2752–2754 ghim Git cho `z01` và cấm gh trần. `z01` đạt và `ci1` đạt trên cả B/T khi PATH thiếu Git. |
| G3 · Mất từng stub | T:2302–2341 thử tám tổ hợp tên/lần chạy/`chen`. Tự kiểm lệnh trần qua đầu ra, trên Linux kiểm đúng bốn dấu rồi xóa. Chấm đúng thông điệp, số biên nhận và dấu vắng. Nhánh Windows dùng bản sao `hostname.exe` và hai chốt sau lúc mất stub như mục Giới hạn đã biết. `x20` đạt trên Linux. |
| G4 · Symlink và phân hạng | B gọi trực tiếp `.symlink_to`. T:1105–1111 gom về một điểm. Ba nơi dùng gồm `m12b`, `m14e` sau phần giả WinDLL, và `m18b` trước khi tiêm `os.symlink`. T:2370–2383 thử cả 1314 và 5 trên hai ca, qua `main` chế độ từng ca và qua lượt tổng rút gọn. T:3271–3310 cho rc 5 với 1314, rc 4 với lỗi vô can khác và lượt tổng đỏ nếu có ca không đạt. Cả bốn ca liên quan đạt trên Linux. |
| G5 · Gỡ clone và phục hồi | B chưa bọc rmtree ở m14. T:1630–1648 lấy `winerror` ngay từ ngoại lệ, kiểm đường dẫn chuẩn hóa với `strict=True`, dùng `lstat` kiểm tệp thường và bit ghi, mặc định `chỗ khác`, ghi đè rồi ném lại. T:1662–1681 chấm biên nhận, byte phục hồi và manifest trước khi chấm rc, trạng thái, clone còn hay mất và chẩn đoán gỡ. `m14` đạt và hai đột biến đích đều `GIET` theo log. |
| G6 · Lọc biến Git và nút mô phỏng | T:39–41 lọc trước khi chạy Git hoặc đọc `MA`. Đã lần `g`, `g_ok`, `PopenGhim`, `Kho.chay` → `GIT_GIA`, D5 và tiến trình con. `ENV_GIT` và `env_them` được ghép sau, nên r2162a vẫn đưa cấu hình chủ ý tới chốt K1, h9 vẫn đo CAS/lỗi push và n01 giữ hai biến lỗi liệt kê ref. `x22`, `h9`, `n01`, `n07b` và `c22` đều đạt. Sai lệch về tác động ghi trong log đối chứng nằm ở F01. |
| G6 · Đích mã đột biến | Năm tên lọc lúc nạp khớp `MA`, `GOC_MA` và `BIEN_MA`. T:3234–3268 chạy mã gốc và bản đột biến trong hai lần gọi cùng ca, đưa đường dẫn qua biến tương ứng. `--mot-ca` vẫn nhận đường dẫn này như đã khai. T:2364–2366 dùng tiến trình không có `--mot-ca` để kiểm cả năm tên. Đối chứng bỏ vế này cho lỗi riêng ở phép so `MA == GOC_MA`. |
| G7 · m14f và m18g | Diff kế nhiệm giữ G1–G6 và thêm hai sửa đổi hành vi. T:1793–1804 dùng `rmtree`, `xoa_chi_doc` và `dem_tep` thật cho c2, giữ giả lập trên c1. T:2221 dùng `bo.as_posix()` để thay dòng worktree. m14f, m16 và m18g đều đạt trên Linux. |
| Đăng ký ca và đường wp2167 | Nạp B/T bằng `runpy.run_path` để so bảng, không gọi `main`. B/T có 114/117 ca, giữ đầy đủ thứ tự cũ và thêm x20, x22, x21. `DOT_BIEN` và `TU_KIEM` giống từng mục, tên duy nhất trong mỗi bảng và ca đích đều có đăng ký. Chín thân ca `r2162*` trùng AST với B. r2162b gọi `Kho.chay` trực tiếp, tám ca kia tới đó qua `chay_may` trực tiếp hoặc qua helper. r2162d kiểm chế độ khô và áp dụng, chấm clone thứ hai còn. Tự chạy cả chín ca đều đạt. |
| Số đo và giới hạn | `db-a2.py --dem` trích 17 ID và 65 đột biến. So từng cặp ID/ca đích khớp 65 dòng `GIET`. T:3234–3268 cho phép đột biến năm đích và luôn chạy trực tiếp bộ kiểm, phù hợp với giới hạn về x20/x22. Hồ sơ lịch sử Windows chỉ có báo cáo dẫn lại từ phiên wp2167. |
| Luật và phạm vi kế nhiệm | Kiểm lịch sử hai lần kế thừa, sổ tách và diff kế nhiệm. Tự gọi bộ phân loại M3 và M9 trên B/T. Kiểm kích thước và thẩm quyền trong bảng đo, Chốt Windows và Ghi nhận. |

## BẢNG ĐO

| Phép | Kết quả |
|---|---|
| Băm bản vá | `5ce53769a5815e156b5b1ce82455332dc3dbc70007cd1868499a05c2ad824edc`. |
| A1 · T | `bash a1.sh <cay-T> <B> <T> <bản vá>` với đường dẫn thư mục và bản vá tuyệt đối, rc 0, `A1 DAT b0a6232f02a1959faa47d1189ec99b7054f90649`. Blob bộ kiểm `299bdca430d9e87dd24393f1c5b7aca1bc40ab47` → `16eb235c7c4a15e170a7b03acdf9f7f65266a774`. Blob mã dọn `68743b33ec63eb858b1a2610f399cd0a042ebba1` ở cả hai bên. Mode đều `100644`. |
| A1 · B đối chứng âm | `bash a1.sh <cay-B> <B> <B> <bản vá>`, rc 0, `A1 DO: T co cay 68163490f134bb6148801a5ebf30a27cc671e7f2, dung ra b0a6232f02a1959faa47d1189ec99b7054f90649`. A1 chấm theo dòng kết quả. |
| A2 · T | Chạy từng ID bằng `python3 -B ops/don_rac_test.py --mot-ca <ID>`, song song tối đa bốn tiến trình. Rc 0 cho đủ 17 ID A2 gồm `n01`, `l02`, `m12b`, `m14`, `m14e`, `m14f`, `m16`, `m18b`, `m18g`, `x20`, `x21`, `x22`, `h9`, `n07b`, `r2162a`, `z01`, `ci1`. |
| Ca bổ sung · T | `r2162d_git_doc_dung_thu_muc` cùng đợt A2, rc 0. Chạy riêng song song `r2162b/c/e/f/g/h/i` và `c22_cong_goi_d5`, cả tám rc 0. |
| Kiểm rẻ | `ci1_mau_dang_ky_duong_va_am` rc 0 ở B và T với Python tuyệt đối và `PATH=/khong-co`. Ruff 0.17.8 đúng pin trong CI, `--no-cache --select F` sạch. `git diff --check B T` rc 0. |
| Kích thước | Một tệp `ops/don_rac_test.py`, +216/−25. OID khai cho ADR-0053 có đúng tệp tại commit land và chưa có ở cha thứ nhất, nằm trên first-parent của `origin/master` cục bộ trong clone không shallow. Không fetch trong lượt offline. Diff dưới cả trần 6 tệp/450 dòng thêm và trần dự phòng 3 tệp/300 dòng thêm. |
| Ca và đột biến · log điều phối | `ca.log` ghi 117/117 ca và 326 đột biến đăng ký. `dot-bien.log` ghi 65/65 đột biến mẫu A2 bị giết đúng lý do và 15/15 tự kiểm. 261 đột biến ngoài mẫu. Bốn ca A2 có 0 đột biến đích là n07b, x20, x21, x22. |
| Đối chứng x22 · log điều phối | Giữ lọc thì kho đối chứng giữ byte qua cả chín cấu hình và ca con trả 0. Khi bỏ các vế, đọc từng dòng để phân biệt byte và rc như F01. `dc4.py` chuyển sang in kết quả và đi tiếp, cập nhật ảnh trước cho từng cấu hình, nên rc tổng 0 ở hai khối giữa không phải kết quả của x22 với chốt nguyên bản. |
| A3 | `not_run` cho lượt tổng Linux, selftest của `scripts/tl.py` và CI PR theo cổng sau approve. |

## CHỐT WINDOWS

1. **M3 bước 1.** Diff mã bộ kiểm thuộc làn thường.
2. **M3 bước 2.** Hunk Python thêm hoặc đổi các dòng chứa `os.name`, `subprocess`, `encoding=` và `os.sep`. Đặc tả khai `windows: required`. Gọi `_phan_loai_windows(B,T,spec)` trả `required`, kết thúc phân loại tại bước 2.
3. **M3(a), (b), (c).** Cặp B/T native của packet chưa đo. Vì vậy chưa có tập đỏ để so bao hàm và chưa có quyết định về ca đỏ trong write set. Chốt **required, được miễn đo, chưa đo** theo quyết định kế hoạch được giao. Báo cáo wp2167 ghi m14f/m16/m18g từng trả 3 → 0 với bản sửa riêng và stub/hạ tầng khác. Để xác minh lịch sử độc lập, đối chiếu log gốc theo ID, SHA và cấu hình máy. **CHỜ ĐIỀU PHỐI ĐO** nếu cần xác nhận số lịch sử. [Căn cứ miễn của kế hoạch](https://github.com/ducthangho/tra-luat/issues/2100#issuecomment-8148417511)
4. **M9, M10 và mốc merge.** `_cham_m9` trả true. Quyết định kế hoạch cũng miễn CI Windows, full mutant audit và CI hậu merge. Blob đặc tả thiếu dòng kích hoạt `dieu_kien_merge: ADR-0060@<oid>` theo M10, nên đọc nhánh luật cũ cho hiệu lực merge. Đã chốt phân loại theo M3 cho lượt review này theo yêu cầu. Cổng hiện tại vẫn gọi K6/K7. Lời miễn cấp kế hoạch cần được ghi/neo theo thủ tục và cổng áp dụng ở SHA H thực, cùng mốc CI hậu merge tương ứng. H mẫu chưa phải H của một phiên merge. Full mutant audit được miễn là cổng CI riêng. A3 vẫn đòi lượt tổng nội bộ Linux trên SHA ứng viên.

## NGOÀI RANH GIỚI

- #2133 · x20 có thể quan sát thêm thao tác chỉ ghi trong fixture trước khi gặp stub bị thiếu, hoặc thêm dấu lệnh lạ trên Windows. Hai chốt Windows hiện có đúng phạm vi đã khai.
- #2133 · Chẩn đoán m14 với ngoại lệ tên tệp tương đối hoặc thiếu tên trên Windows. Đo giá trị `filename` và `loi_go` trong ca gỡ native nếu cần mở rộng chẩn đoán. **CHỜ ĐIỀU PHỐI ĐO**.

## GHI NHẬN

- Đọc `ISSUE-2187.md` như dữ liệu. Nội dung #2187 và sổ tách phù hợp về phạm vi. Hồ sơ giao việc dùng quyết định miễn cấp kế hoạch và ghi việc neo lại ở H. Review kiểm đặc tả và bản vá trên đầu vào cục bộ.
- Write set nằm ngoài E4/E5. Theo ADR-0067 QĐ2, QĐ4 và QĐ5, đóng băng, cấp lease và tự merge có điều kiện thẩm quyền riêng. Cổng lease cục bộ đang kiểm `granted_by`. Hồ sơ cục bộ chưa xác nhận comment duyệt `plan_hash` Mission #1506, ủy quyền cấp lease còn hiệu lực hoặc audit uỷ quyền/neo H. Đọc dòng 113 theo điều kiện và mốc chuyển tiếp thực tế khi cấp lease và merge.
- Dùng Linux 6.18.44-fc-v5796, Python 3.13.18 và Git 2.43.0. Đặt `TMPDIR=$PWD/tmp` từ gốc sandbox. Lệnh A1 có sẵn xóa biến này bằng `env -i` nên bản clone tạm của A1 nằm trong vùng tạm mặc định. Sandbox đo khoảng 56 MB, dưới 1 GB. Ba checkout sạch.
- Bảng Markdown ghi đối chiếu finding của packet tiền nhiệm. JSON có `doi_chieu: []` và chỉ ghi lớp F01 hiện mở theo Q5 cho lượt 1 của wp2187.

KET_LUAN: changes_requested

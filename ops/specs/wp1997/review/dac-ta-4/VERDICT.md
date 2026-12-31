verdict: changes_requested
reviewed_sha: dd05385b925e0fe32b5e567fd1766ee9818b6c56
spec_sha256: 1f07931d9a907f102ba04f47f6fb9829a98fe60ea0bda9fe8966b1aebfccdf0d

Đã xác minh HEAD, SHA-256 tệp làm việc và SHA-256 nội dung tại commit.

## ĐỐI CHIẾU LƯỢT TRƯỚC

**F03 · ĐÃ VÁ THẬT** (`bien-nhan-lan-voi-chan-doan`). Tự chạy `do-luong.py` trên B và T với cấu hình giao, rồi lặp lại sau khi bỏ `PYTHONUNBUFFERED=1`. Với fd 2 đóng, T cho JSON nguyên tài liệu và mã 3, cả hai đích. Với fd 2 gộp, stdout có bộ đệm của T bắt đầu bằng JSON rồi mới tới `DỪNG [3]`. Khi ghi tệp riêng, cả bốn tổ hợp đều cho tệp JSON nguyên tài liệu. T vẫn giao JSON trước khi ghi vào stderr lỗi. `r1997c` đạt, gồm luồng stdout có bộ đệm và đường traceback cho ngoại lệ ngoài `Dung`. Fallback G5 đã được đưa ra khỏi r4 theo Q3. Hai biểu hiện còn trong phạm vi của F03 đã đóng. Phép đo có bộ đệm đồng thời phát hiện lời khai riêng về mã thoát sai, ghi ở F04. [B](tmp/do-luong-B-r4-dem.log) · [T](tmp/do-luong-T-r4-dem.log) · [A2](tmp/a2-r4.log)

## FINDING

### F04 · P2 · `ma-thoat-khi-ghi-luong-loi` · Điều (3)

Đặc tả dòng 98, 102 và 111 nêu mã tiến trình là 1 khi fd 2 trỏ `/dev/full`. Tự chạy đúng `do-luong.py` với mặc định CPython bằng `env -u PYTHONUNBUFFERED python3 -B …`: trên cả B và T, hai tổ hợp `/dev/full` trả **120**. Sau khi clone chờ `a` đã bị xoá và lượt dừng ở clone HEAD hỏng, T giao JSON nguyên tài liệu với `dung.ma=3` ở cả stdout và tệp. Biên nhận vẫn đọc được, nhưng lịch hoặc trình gọi dựa vào đặc tả sẽ không nhận diện lỗi I/O qua mã 1. Khi giữ `PYTHONUNBUFFERED=1` của sandbox, đủ tám hàng trên mỗi cây khớp log giao từng byte, gồm mã 1 ở hai hàng này. Bảng đặc tả thiếu điều kiện môi trường của số đo.

Cùng lớp, `do-bo-tri.py` với bộ đệm mặc định cho `dung-stderr` mã 120 trên B và T, T có tệp biên nhận. `stdout-full` trên đường chạy xong cũng trả 120 và vắng biên nhận trên cả hai cây. Dòng 110 còn khẳng định mã 1 tuyệt đối cho lượt đang dừng khi đích hỏng. `HEAD + tệp biên nhận hỏng` xác nhận đường `IsADirectoryError`; đích stdout hỏng đi qua `write/flush` khác với `Path.write_text`. Trên CPython có bộ đệm, lỗi xả luồng khi đóng trình thông dịch có thể đổi mã thành 120, kể cả khi mã trong biên nhận đã được xác định. G4 cần áp cùng điều kiện đó cho ngoại lệ ngoài `Dung` khi traceback gặp luồng lỗi. [CLI B](tmp/do-luong-B-r4-dem.log) · [CLI T](tmp/do-luong-T-r4-dem.log) · [Bố trí B](tmp/do-bo-tri-B-r4-dem.log) · [Bố trí T](tmp/do-bo-tri-T-r4-dem.log)

**Vá theo lớp.** Ghi rõ điều kiện đệm của bảng đo, thêm kết quả mặc định và diễn đạt thống nhất hợp đồng mã thoát khi gặp lỗi ghi hoặc xả ở mọi đích. Phân biệt `dung.ma` trong JSON với mã thoát tiến trình. Nếu hợp đồng cần giữ mã 1 cố định, xử lý lỗi ghi và lỗi xả trước khi trình thông dịch đóng luồng. Đo lại cả hai đích biên nhận, cả mặc định lẫn không đệm, giữ các đối chứng fd 2 mở, đóng và gộp để xác nhận F03.

## BẢNG LỚP

| `class_slug` | Lượt 4 và căn cứ | Kế thừa + L1 + L2 + L3 + L4 |
|---|---|---:|
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F01 đóng ở L3. Điều kiện G1/G3 khớp nhánh mã và ma trận. | 2 + 1 + 1 + 0 + 0 = 4 |
| `pham-vi-chot-giu-thu-muc` | F02 đóng ở L2. Xét và xoá tại chỗ trước G1. `b-truoc-loi`, `b-sau-loi` và `thu-tu` đạt đối chứng. | 2 + 1 + 0 + 0 + 0 = 3 |
| `kho-muon-doi-tuong-khong-duoc-giu` | Quét `dung_chung --ap-dung` và đường G2. Rủi ro alternates đã nêu tại #1996 và GHI NHẬN. | 2 + 0 + 0 + 0 + 0 = 2 |
| `xoa-tac-dong-dich-lien-ket` | Quét nhánh bỏ qua symlink khi lập ứng viên, `lk` và phân nhánh rename/remove. | 2 + 0 + 0 + 0 + 0 = 2 |
| `nghiem-thu-khong-phu-tung-chot` | Quét A1, A2, ca và neo đột biến. Sai lệch công bố mã thoát thuộc F04, phép kiểm đóng lớp ở đó. | 2 + 0 + 0 + 0 + 0 = 2 |
| `ban-sao-luu-khong-phuc-hoi-du` | Quét đối chứng `m18d/e`, đọc lại bản sao trước khi gỡ. G2 chặn gọi đường này. | 2 + 0 + 0 + 0 + 0 = 2 |
| `chay-kho-khong-co-bien-ghi-ro` | Quét `r1997a` chạy khô và thật, cùng chốt `bien_nhan.muc` ở G4. | 2 + 0 + 0 + 0 + 0 = 2 |
| `neo-commit-bi-xoa-cung-clone` | Quét `neo_may_chu`, `chot_them`, `thu-tu` và commit riêng của clone kế tiếp. | 2 + 0 + 0 + 0 + 0 = 2 |
| `bien-nhan-lan-voi-chan-doan` | F03 đóng ở L4. Đối chứng fd 2 đóng và gộp, đích tệp riêng, stdout có bộ đệm, ngoại lệ `Dung` và ngoài `Dung`. | 0 + 0 + 0 + 1 + 0 = 1 |
| `ma-thoat-khi-ghi-luong-loi` | F04 · P2 mở ở L4 trên đặc tả `dd05385b`. Chốt bằng đối chứng đệm ở cả hai đích theo phần FINDING. | 0 + 0 + 0 + 0 + 1 = 1 |

0 P0, 0 P1, **1 P2**, 0 P3. Một finding đang mở thuộc một lớp mới, 0 lớp tái mở. F03 và F04 có hai kết quả quan sát khác nhau. F03 ở thứ tự và tính toàn vẹn của biên nhận, đã đạt phép kiểm mặc định. F04 ở mã thoát sau lỗi I/O và khi CPython đóng luồng, xảy ra cả khi JSON nguyên tài liệu. Các lượt 1→2, 2→3, 3→4 đóng lần lượt 1/2, 1/1, 1/1 lớp mở. Q4 chưa có lớp xuất hiện năm lần hay hai chuyển tiếp liên tiếp dưới 50%. Bảng JSON Q5 gồm lớp mở từ lượt liền trước và lớp có finding lượt này.

## BẢNG SĂN

| Hướng | Bằng chứng và kết quả |
|---|---|
| Điều kiện G1 và phân loại G3 | `lenh_may:763–789` chỉ bắt ba loại ngoại lệ thoát khỏi lời gọi `xu_ly_git` cho ứng viên chưa chờ. Có `--packet` thì ném lại. Lý do cắt 300 ký tự. `D8.neo`, `D8.dau`, `D8.cho_xoa`, `D8.giu`, `loi` tự ghi và trả về. Các lời gọi cho mục chờ đủ hạn, thư mục thường và ngoại lệ khác vẫn dừng khi ném ra. `r2162i` và `m12f` đạt. |
| Thứ tự và bất biến xoá | Tiền đo, tập ứng viên và thứ tự (worktree trước, từng gốc theo thứ tự tham số, mục con đã sort) giữ nguyên. Mục đủ hạn trước chốt vẫn đi qua `cay_git_dung`, `chot_them` và gỡ như B. Sau G1, mục chờ đủ hạn và thư mục thường chỉ ghi `giu/D8.doc_loi`; mục chờ hỏng hoặc chưa đủ hạn vẫn nhận `D8.cho_xoa`. `p_goc=None` chỉ tới `os.rename` hoặc `git worktree move`, bỏ nhánh sao lưu trước khi gỡ. `Dung(3)` đứng trước dọn nhánh, prune và gói cũ. Không thấy đường xoá ứng viên, nhánh cục bộ hay gói cũ thêm so với B cho cùng trạng thái đầu lượt. `fetch --prune` trên gương do công cụ quản lý chạy trước G1 ở cả B và T. `r1997a`, `b-truoc-loi` và `b-sau-loi` xác nhận các đường chính. |
| `--giu` và ma trận G1 | HEAD/ref được đọc ở 890–891, chốt đường dẫn app ở 901–903, rồi mới tra `--giu` ở 904–907, trước index/status và đọc tag ứng viên. Một khi tới phép tra và khớp thì ghi `D8.giu`. 10/10 hàng khớp; b còn khi chốt, b mất và giữ mã 0 khi index/tag + giữ, khóa worktree giữ mã 4 và b vẫn mất khi không chạm chốt. Hai hàng đích tệp hỏng khớp phần lỗi đích. |
| G4, dừng sau tác động | Các đường rename hoặc gỡ, xoá thư mục thường, ref và gói cũ đều gọi `bn.them` sau thao tác ở 934–943, 979–986, 1008–1009, 1032–1036. Một số lỗi thao tác được ghi ngay là `loi`. `main:1103–1119` bắt `Exception` trong đúng hai bước, xuất khi danh sách mục có dữ liệu, giữ `Dung.ma` và đưa ngoại lệ khác về 3 khi ghi tốt. Lỗi đối số và khởi tạo biên nhận ở trước handler. Hai lệnh `nhanh/pr` không sinh `dung` trên đường dừng. Bốn bố trí T có thêm biên nhận sau tác động. `worktree prune` vốn không ghi dòng riêng. Không thấy đường dừng sau tác động trong sử dụng thông thường làm biên nhận vắng ngoài giới hạn. |
| Điều khiển stdout/stderr | `_utf8` dùng luồng bỏ đi khi fd 2 đóng, `ghi_bien_nhan` ghi cả tệp trước khi trở về hoặc xả stdout trước traceback và `DỪNG`. Lệnh con lấy cả hai luồng bằng `capture_output`. Đường quét lease cho `may --packet` đọc YAML ở `_quet_lease_toan_kho`; cảnh báo lớp lease tại `_kiem_lop_review` thuộc bước kiểm lease khác. Phép đo cùng script ở hai chế độ đệm đóng F03 và mở F04. **CHỜ ĐIỀU PHỐI ĐO** kết hợp lỗi ghi stdout khi đã xoá và sau đó dừng, cùng trường hợp ngoại lệ ngoài `Dung` khi stderr bị lỗi với đích biên nhận tốt. |
| Giới hạn về đích lỗi và ngắt | `HEAD + tệp biên nhận hỏng` ném `IsADirectoryError` lúc đang xử lý dừng; `khoá + tệp biên nhận hỏng` ném lỗi cùng loại lúc xuất biên nhận của lượt đã chạy hết. Đích lỗi không có fallback G5. `stdout-full` xác nhận đường chạy hết không có JSON và có lỗi ghi, với mã phụ thuộc đệm. `KeyboardInterrupt` và ngắt ngoài `Exception` nằm ngoài handler. **CHỜ ĐIỀU PHỐI ĐO** ngắt sau một rename và trước khi xuất biên nhận nếu cần số đo cho giới hạn. |
| Hai nơi đọc `don_rac.v1` | `thu_don_rac:518–530` bỏ lượt khô, packet khác hoặc `dot:null` đúng kiểu, nên tệp JSON `may` mang `dung` không che biên nhận đợt 1/2. D5 ở `.claude/dev/packet_loop.py:4527–4532` bác đầu vào `may` do đúng tập và thứ tự khóa, kèm yêu cầu `dot` 1/2. Tự chạy `doc-bien-nhan.py` cho packet null và 1997, có đối chứng giữ đợt 1. D10 của ADR-0070 vẫn dùng biên nhận hai đợt của `nhanh`. |
| Lỗi ở B và phạm vi bộ bọc | Đo không bọc trên B xác nhận ba dạng lỗi cho mã 3, không JSON, `z` còn nguyên. HEAD hỏng với `--ap-dung` đổi tên `a` ở B trước khi dừng, `z` chỉ được đổi tên ở T. Log có bọc giao khớp mã, thứ tự và kết luận 12/12 cặp sau bỏ thời lượng. **CHỜ ĐIỀU PHỐI ĐO** bộ bọc thực với mục chờ đủ hạn đứng sau HEAD lỗi, để đo trực tiếp lời khai bộ bọc đi tới bước xoá thật. |
| Worktree sau chốt và trần đường dẫn | `git worktree move` là đường đổi tên riêng ở 693–701, ca worktree khóa cho `loi` tại chỗ. `hong[:5]` giới hạn đường dẫn và `len(hong)` cho số mục. **CHỜ ĐIỀU PHỐI ĐO** hơn năm mục chạm chốt với worktree lỗi ở đầu nhóm worktree, một worktree hợp lệ đứng sau, rồi clone và mục chờ đủ hạn. Đo cả khô và thật. |
| G6 và đăng ký bộ kiểm | `CA` 117→119, `DOT_BIEN` 326→340, `TU_KIEM` 15→15. So mục, thứ tự và thân AST 117 ca cũ. Mọi neo duy nhất và ca đích tồn tại trên B/T. Cả 14 đột biến mới nhắm ca A2, đúng hai nhắm `m12f`. Không chạy A3 trong review. |

## BẢNG ĐO

Reviewer `openai_codex`, GPT-6, Codex API qua sandbox shell cục bộ. Linux `6.18.44-fc-v5796`, CPython `3.13.18`, Git `2.43.0`. Các phép đo dùng remote Git cục bộ và gh giả. Các script bố trí chạy với ký commit/tag tắt riêng trong môi trường test. `TMPDIR=$PWD/tmp`, dung lượng scratch dưới 1 GB. A1 tự xoá môi trường bằng `env -i`, nên `mktemp` của A1 dùng thư mục tạm mặc định hệ thống.

| Kiểm | Lệnh, neo và kết quả |
|---|---|
| Đặc tả và bản vá | `git rev-parse HEAD` và `git log -1 -- ops/specs/wp1997-r4.md` cho `dd05385b925e0fe32b5e567fd1766ee9818b6c56`, tree `1791696b7b67600eb3f2e4cc260063b4f192ce06`. SHA-256 tệp và nội dung tại commit khớp đầu verdict. SHA-256 patch `99c4fbc31d0908d3ac53b25512f62947663ea01c21b7f1f4dc977434976a7fba`. |
| A1 | `bash a1.sh <cay-T> <B> <T> <bản vá>` với đường dẫn tuyệt đối, rc 0, `A1 DAT 8e95cfa4a41627421c02d36bc5aab1546b772dda`, khớp log giao. Hai cặp blob và mode `100644` khớp. B `29fca3371366f1aa76cbd8a33228b6721a3329fc`, tree `9c7fe48aeb90b43d87f4d3b590429a1c68508364`. T mẫu `f0127377600ca6ecbcd066376e80f1b6dd38b618` có đúng một cha là B. [Log](tmp/a1-r4.log) |
| A2 · 15 ca và kiểm rẻ | Lấy danh sách bằng `db-a2.py … --dem`, chạy `python3 -B ops/don_rac_test.py --mot-ca <ID>` trong `cay-T` với bốn tiến trình song song. 15/15 rc 0. `python3 -B -m ruff check --no-cache --select F ops/don_rac.py ops/don_rac_test.py` và `git diff --check B T` đạt, rc 0. [Ca](tmp/a2-r4.log) |
| A2 · đột biến đích | Tự chạy `python3 -B ../db-a2.py ../cay-kho/ops/specs/wp1997-r4.md` tại T, rc 0. 85/85 đột biến đích bị giết đúng lý do, gồm 14/14 mới. 15/15 tự kiểm đúng phân hạng. Log khớp từng byte với bản giao. [Log giao](do-san/dot-bien.log) · [Tự chạy](tmp/dot-bien-r4.log) |
| Sổ kiểm G6 | Đối chiếu đăng ký B/T, AST các ca cũ, neo và đích của 326/340 đột biến chính và 15 tự kiểm trên mỗi cây. `ca.log` đã giao có đủ đúng 119 ID riêng biệt của T, tất cả rc 0. [Đăng ký](tmp/registry-r4.log) · [Log giao](do-san/ca.log) |
| Ma trận G1 | `python3 -B cay-kho/ops/specs/wp1997/do-chot-g1.py <don_rac.py>` trả 0 ở cả B/T. Log khớp từng byte với `do-chot-g1-B.log` và `do-chot-g1-T-r4.log`. Giữ nguyên còn/mất của `b` ở 12/12 bố trí. [B](tmp/do-chot-g1-B-r4.log) · [T](tmp/do-chot-g1-T-r4.log) |
| Luồng CLI, hai chế độ | `python3 -B cay-kho/ops/specs/wp1997/do-luong.py <don_rac.py>` trả 0 cho script trên B/T, cả khi giữ `PYTHONUNBUFFERED=1` lẫn khi dùng `env -u PYTHONUNBUFFERED`. Khi giữ biến, log khớp từng byte với log ghim. Khi bỏ biến, sáu hàng giống hệt mỗi cây, hai hàng `/dev/full` đổi rc của CLI từ 1 sang 120. [B không đệm](tmp/do-luong-B-r4.log) · [T không đệm](tmp/do-luong-T-r4.log) · [B mặc định](tmp/do-luong-B-r4-dem.log) · [T mặc định](tmp/do-luong-T-r4-dem.log) |
| Bố trí | `python3 -B cay-kho/ops/specs/wp1997/do-bo-tri.py <don_rac.py>` trả 0 cho script trên mỗi cây. Các trạng thái còn/mất a/b/z như nhau ở 11/11 bố trí. T thêm biên nhận ở `b-truoc-loi`, `b-sau-loi`, `dung-stderr`, `dung-stderr-doi-chung`. Bỏ `PYTHONUNBUFFERED` và chạy lại xác nhận khác mã ở đích luồng lỗi. [B](tmp/do-bo-tri-B-r4.log) · [T](tmp/do-bo-tri-T-r4.log) · [B mặc định](tmp/do-bo-tri-B-r4-dem.log) · [T mặc định](tmp/do-bo-tri-T-r4-dem.log) |
| Công cụ gốc và bộ bọc | `python3 -B cay-kho/ops/specs/wp1997/do-goc-va-boc.py <don_rac.py>` không bọc, rc 0 trên B/T. 12/12 cặp có bọc khớp kết quả khi so log giao bỏ thời lượng, gồm 10 lượt khô và hai lượt thật. Chạy lại với bộ bọc là `not_run`, đầu vào có băm và log của bộ bọc. [Gốc B](tmp/do-goc-va-boc-B-r4.log) · [Gốc T](tmp/do-goc-va-boc-T-r4.log) · [Bọc B](do-san/do-B-boc.log) · [Bọc T](do-san/do-T-boc.log) |
| Bộ đọc và Windows | `python3 -B doc-bien-nhan.py` rc 0, khớp log giao từng byte. Windows `required`, M9 `True`, collector và D5 cho đúng bốn kết quả đối chứng. [Log](tmp/doc-bien-nhan-r4.log) |
| Kích thước | `git diff --numstat B T`: `ops/don_rac.py` +37/−6 và `ops/don_rac_test.py` +74/−0. Hai tệp đúng write set. Token ADR-0053 duy nhất, commit `8ab100793df9831505f495543a74044b91c2c9ab` có ADR, cha đầu chưa có, commit thuộc first-parent của `origin/master` cục bộ trong kho không shallow. Độ mới từ fetch là `not_run` do offline. 111 dòng thêm, đạt cả trần dự phòng 3 tệp/300 dòng và trần 6 tệp/450 dòng. |
| A3 | `not_run` theo ADR-0072. Ca đầy đủ, toàn bộ đột biến chính, selftest và CI Linux thuộc cổng sau approve, trên SHA ứng viên thật. |

## CHỐT WINDOWS

1. M3 bước 1. Diff là hai tệp Python vận hành trong `ops/`, ngoài làn lưu trữ M8.
2. M3 bước 2. Đặc tả có `windows: required`; diff mã cũng thêm dòng chứa `encoding=`. Dừng tại **required**; kết quả máy phân loại đồng nhất.
3. M9 áp vì có `ops/**/*.py`. Đo Windows, CI Windows, full mutant audit và CI hậu merge hiện ghi `not_run`, theo miễn trừ kế hoạch #2100 comment 8148417511 trong hồ sơ giao. Biên nhận miễn trên SHA ứng viên thật còn thiếu. M3 và M9 vẫn giữ phân loại `required` theo ADR-0060. Miễn có hiệu lực theo đúng bước/mã cổng, đúng neo và có lý do, gồm K6/K7 cho phép đo Windows và full mutant audit.

## NGOÀI RANH GIỚI

- Chuyển #2133 các bố trí hiếm về đường dẫn cần quote trong porcelain, đường dẫn chứa byte ngoài UTF-8, gốc clone lặp hay trùng sau `resolve`. Gốc lặp có thể nhân số mục chạm chốt theo số lượt xét. Byte tên lạ có thể bị thay ký tự khi stdout dùng `errors=replace` hoặc làm đích tệp không mã hoá được. **CHỜ ĐIỀU PHỐI ĐO** hai gốc alias cùng clone hỏng và đối chứng hai clone độc lập, kèm một tên thực có byte không mã hoá được.
- Chuyển #2133 đích tệp biên nhận trỏ nhầm tệp dữ liệu trực tiếp hoặc qua symlink/hardlink. Nhánh ghi khi dừng của T làm mới đích mà B chưa mở trên đường tương ứng. **CHỜ ĐIỀU PHỐI ĐO** đặt `--bien-nhan` trùng tệp dữ liệu của clone sau chốt, có đối chứng đích riêng và so byte trước/sau.
- G5 và fallback khi đích hỏng thuộc packet sau của #1997. Giới hạn không có biên nhận khi bị ngắt ngoài `Exception`, hay metadata riêng của `worktree prune`, đã ghi trong đặc tả. Đường dài/gỡ dở Windows, bỏ bộ bọc và giữ kho cho mượn có phần việc riêng.

## GHI NHẬN

- Ranh giới loại trừ một gián đoạn đáng kể khi dùng Git bình thường. Sau G1, T vẫn có thể đổi tên clone cấp đối tượng cho một clone khác được tạo bằng `git clone --shared`, trong khi B đã dừng. Kho đi mượn khi đó có đường alternates cũ và có thể mất khả năng đọc đối tượng cho đến khi khôi phục tên hoặc sửa liên kết. Phép đo `dung_chung --ap-dung` xác nhận công cụ đổi tên kho cấp đối tượng. Probe chỉ hỏi `rev-parse HEAD` ở kho mượn, nên chưa kiểm đọc nội dung đối tượng. **CHỜ ĐIỀU PHỐI ĐO** đặt clone lỗi trước kho cấp đối tượng, đặt kho mượn ngoài gốc dọn rồi so `cat-file` B/T. Giới hạn này thuộc #1996.
- `E4` đúng vì sửa quyết định của lệnh dọn có thể xoá trên máy chủ kho. Diff không chạm E5. Đồng ý bắt đầu #1997 và giữ công việc tại máy là mốc giao việc. Duyệt băm, cấp lease và duyệt SHA merge là các quyết định E4 riêng theo ADR-0067 QĐ2/4/5. Hồ sơ offline chưa xác minh readback chủ kho, lease ứng viên hoặc miễn theo SHA. 
- Q2 theo hồ sơ giao: r1 có 2/2 lời gọi gồm lần đứt, r2 và r3 mỗi revision 1/2, r4 dùng 1/2 theo đường thu hẹp, 0 lượt review mã. `so-thu-hep.yaml` ghi bỏ G5 và giao phần này sang packet kế nhiệm. R4 giữ G1–G4 và G6, sửa xuất luồng trong G4. Theo Q3 mục 1 không có r5. Các sổ `so-xet-lai-1/2/3.yaml` và bản ghi L1–L3 có ở cây giao. Nội dung sổ cho thấy việc xét lại, nhưng đường dẫn tương đối trong `can_cu.url` và thiếu readback comment không chứng minh neo Q6.
- Đã đọc chỉ thị từ snapshot. Cả ba cây vẫn sạch sau phép đo cục bộ.

Biên nhận dac_ta-4.json qua kiem-verdict cùng bản ghi lượt 3, rc 0. Bản giao ket-qua.json và bản sao ở gốc sandbox khớp từng byte.

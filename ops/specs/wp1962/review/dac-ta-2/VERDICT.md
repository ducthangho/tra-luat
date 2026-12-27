verdict: changes_requested
reviewed_sha: 0aa6e207e8931595ce90c9e95fae8a8c1ea668f6
spec_sha256: d090820414101fda4a6082ce848c94894a24d6127df30735c8c97333fbf5bcd5

Đầu vào: HEAD, SHA-256 của bản làm việc và SHA-256 của blob đặc tả cùng khớp. Bản vá khớp SHA-256 đã khai. Review đặc tả r2, lượt 2, Codex độc lập (GPT, `openai_codex / codex_cli / machine`), trên Linux, ngoại tuyến.

## Kết luận tạm trước bộ đầy đủ

`changes_requested`. Hai lớp cần phản chứng thêm là đường phân giải lệnh trên Windows (gồm lượt nền do A3 yêu cầu) và ranh giới nhận dạng lỗi xóa của `m14`. A1 đã phân biệt cây đúng, cây sai nội dung và cây sai mode. Kết luận này được ghi trước khi khởi chạy bốn mảnh đầy đủ.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding cũ | Lớp | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| F01 | `phan-giai-lenh-gia` | VÁ HỜ | `probe.py chot` đo được T dừng ở mã riêng 97 khi mất từng stub trong cùng tiến trình, không tạo biên nhận hay chạy `finally`. `extra.py zpath` vẫn thấy 504 lời gọi Git trần trong `z01` qua `lease_publish`. Lượt nền A3 còn gọi được lệnh ngoài fixture khi stub không thực thi được. |
| F02 | `khong-do-duoc-qua-luot-day-du` | ĐÃ VÁ THẬT | `probe.py score` tiêm 1314 vào ca thật. `--mot-ca` trả 5, `--chi-ca` ra 1/1 rc 0, lượt đầy đủ giữ 1/2, `TONG: DO`, rc 1. WinError 5 vẫn là `HONG` rc 4. Hai đột biến tay làm sai mẫu số đều bị `x21` bắt. |
| F03 | `mat-tin-hieu-m14-truoc-bien-nhan` | ĐÃ VÁ THẬT | `probe.py thu` tiêm `Dung(4)` trước biên nhận. T trả 3, có lý do gốc, cùng hạng chốt như B. Bỏ mục `thu_muc` ở biên nhận rc 0: B ra `HONG` 4, T ra `DO` 3. Cả B và T qua ca gốc. |
| F04 | `bang-chung-windows-ghep-cap` | ĐÃ VÁ THẬT | A3 nay quy định B rồi T trong một lệnh, ghi OID/tree/blob, tập ID, từng mã thoát và chẩn đoán. `probe.py dem` đối chiếu bộ đăng ký Linux với nhật ký cung cấp: nền đúng 95 ID, ứng viên đúng 97 ID, mọi ca khác 0 có dòng chẩn đoán. Đặc tả ghi riêng M3 chưa xanh và yêu cầu đo lại trên T chính thức. Nhật ký sớm thiếu OID/tree ứng viên và tree nền, như ghi ở CHỐT WINDOWS. |
| F05 | `nhan-dang-loi-windows-m14` | VÁ HỜ | `probe.py nhan` bác lại đúng đối chứng cũ `moi.txt`, nhưng chấp nhận cùng lỗi với `.git/objects/../../moi.txt`. Một đối tượng thực nằm trong `.git/objects` dưới thư mục `O'Neil` lại bị phân loại `chỗ khác`. |
| F06 | `mo-ta-dau-ra-chi-ca` | ĐÃ VÁ THẬT | `probe.py score` đo `--chi-ca` in dòng có ngoặc vuông trước `CA:`, không có `TONG:`. `--mot-ca` in dòng trần và đưa ra mã riêng. G6 khớp. |
| F07 | `pham-vi-nhom-14-ca` | ĐÃ VÁ THẬT | `probe.py gio` chạy đúng 14 ID của #1962 cộng 10 ID `m12c…m12l`. B lỗi 24/24 ở `follow_symlinks` mô phỏng, T lỗi 0/24. Đặc tả gọi đúng 14 ca là nhóm Issue ngày 26-12 và ghi rõ 10 ca thêm sau. |

Đóng 5/7 lớp cũ. Lượt này có 0 P0, 0 P1, 3 P2 và 0 P3 mở.

## BẢNG LỚP

| class_slug | Finding hiện tại | Trạng thái | Mức cao nhất còn mở |
|---|---|---|---|
| phan-giai-lenh-gia | F01 | mở | P2 |
| khong-do-duoc-qua-luot-day-du |  | đóng |  |
| mat-tin-hieu-m14-truoc-bien-nhan |  | đóng |  |
| bang-chung-windows-ghep-cap |  | đóng |  |
| nhan-dang-loi-windows-m14 | F05 | mở | P2 |
| mo-ta-dau-ra-chi-ca |  | đóng |  |
| pham-vi-nhom-14-ca |  | đóng |  |
| a1-chap-nhan-mode-sai-cua-nen | F08 | mở | P2 |

## FINDING

### F01 · P2 · phan-giai-lenh-gia

**G2/G3/A3.** T đã chặn từng lời gọi ở nhánh `Kho.chay`, gồm `chen`. Đường trực tiếp của `z01` còn hở qua mô-đun được nạp. `ops/don_rac_test.py:1981` ghim Git cho `m.git`. `m.main` còn gọi `TienDo.__init__` → `nap_lease_publish` → `_quet_lease_toan_kho` → `lease_publish.GOI_GIT` tại `ops/lease_publish.py:92`. Nhánh này gọi Git trần, kế thừa Git config của máy. Tái hiện bằng `python3 -B .review1962/extra.py zpath`. Sau khi import T đã chọn Git, đặt một Git ghi nhật ký đứng đầu PATH. `z01` vẫn rc 0, Git ngoài lựa chọn ban đầu nhận 24 lệnh `for-each-ref` và 480 lệnh `ls-tree`, tất cả với `env=None`. Ca có thể báo đạt khi đã dùng executable hoặc config khác với fixture. Đây là đường đọc kho cục bộ đã có ở B và G2 của r2 khai đã đóng đường này.

A3 yêu cầu chạy cả B nguyên bản trên Windows có quyền symlink. B có thể dựng fixture khi bảng mã cho phép, nhưng khi không khởi chạy được stub theo shebang thì bộ kiểm có thể chọn lệnh trên PATH ngoài fixture. `extra.py bwrite` mô phỏng hành vi đó bằng cách giữ tệp stub nhưng bỏ quyền thực thi trên Linux, đặt một `gh` giả bên ngoài fixture rồi chạy đúng ca `n12_pr_doi_giua_chung`. B vẫn đạt rc 0 và nạp lệnh ngoài 20 lần, trong đó có 2 đối số dạng `PATCH` đóng PR. T đạt rc 0, 0 lần gọi ngoài. Tất cả lời gọi đi vào bản ghi cục bộ và trạng thái giả. Hậu quả nếu làm theo A3 trên máy có CLI thật là ca của B có thể gửi yêu cầu ra ngoài fixture. Trong `x20` của T, cả hai tệp canh ở `la/` cũng không có đuôi thực thi cho Windows. Khi chốt hỏng, ca canh có thể chạm executable thật trước khi báo đỏ. Phân giải executable Windows và điều kiện credential thực **KHÔNG ĐO ĐƯỢC** ở lượt Linux.

Quét cả lớp: `Kho.chay` chặn ba tuyến chữ ký trong `don_rac.py` (`git`, `gh`, `git apply`) và đường gọi Git qua `lease_publish` trong cùng tiến trình; `chen` của #2036 đi qua cùng hook. Git của fixture qua `g`, stub Git và thao tác Git đích danh ở `z01` cố ý dùng Git cục bộ đã chọn. `d58e` nhập hàm thuần và sinh 0 tiến trình. `l02` dùng Bash với `python3` giả và `l03` đi nhánh chỉ in nếu có PowerShell. `c22` gọi cổng D5 trong subprocess riêng có `_git_do` dùng Git trần với kho fixture cục bộ. Tuyến `c22` có sẵn ở B và nằm ngoài cam kết chạy `don_rac.py` của G2.

**Vá theo lớp.** Đặt bộ phân giải ở biên subprocess cho toàn bộ `z01`, kể cả mô-đun import sau, và ghim đường dẫn Git tuyệt đối ngay khi chọn. Nền A3 cần một môi trường cô lập có shim Windows thực thi được cho từng tên, Git đã ghim giới hạn fixture, và chặn đường ra ngoài trước khi khởi tạo ca. Đối chứng Windows cho `x20` cần dùng executable canh mà cơ chế phân giải gốc của Windows thực sự chọn được, kiểm bằng một lần gọi vô hại trước khi tiêm lỗi, trong cùng môi trường cô lập. Ví dụ phần phân giải dùng trong `z01`:

```python
if argv[0] == "git":
    argv = [git_fixture_abs, *argv[1:]]
    kwargs["env"] = {**os.environ, **(kwargs.get("env") or {}), **ENV_GIT}
```

### F05 · P2 · nhan-dang-loi-windows-m14

**G7/A3.** Bộ phân loại ở `ops/don_rac_test.py:1434–1437` xét tổ tiên theo cú pháp qua `Path.is_relative_to`. Trong `python3 -B .review1962/probe.py nhan`, chỉ thay gỡ clone bằng lỗi mô phỏng và mô phỏng kiểm thuộc tính chỉ đọc trong tiến trình quan sát. Sao lưu, khôi phục và biên nhận chạy thật. Đường `.git/objects/../../moi.txt` trỏ tới tệp người dùng ngoài `.git/objects`, nhưng cho đúng tiền tố A3, rc ca 3, rc công cụ 4 và `ghi_chu` có `[WinError 5]`. Với 96 ca khác xanh, phép đọc A3 hiện hành chấp nhận ca lỗi khác này như lỗi #2039. Cùng lỗi với đường trực tiếp tới `moi.txt` bị bác, và WinError 32 cũng bị bác.

Cùng lớp, regex chỉ nhận nháy đơn. Một tệp đối tượng dưới thư mục `O'Neil` cho đường dẫn hợp lệ trong nháy kép, nhưng ra `vướng chỗ khác`. Chuỗi có hai tên dạng `'cũ' -> 'mới'` làm `ast.literal_eval` ném `SyntaxError`, ca thành `HONG` 4 và mất thông điệp sao lưu. `don_rac.py` còn cắt chuỗi ở 300 ký tự, nên dữ liệu lỗi có thể thiếu đường dẫn đầy đủ. Lỗi Windows thật và thuộc tính tệp bản địa **KHÔNG ĐO ĐƯỢC**.

**Vá theo lớp.** Đọc `winerror` và `filename` có cấu trúc từ ngoại lệ bằng phép quan sát trong ca, hoặc phân tích đúng một literal có nháy đơn/kép và bắt lỗi cú pháp. Chuẩn hóa đường dẫn trước khi so, kiểm nó nằm trong `.git/objects` thực của clone và đo cờ chỉ đọc trên Windows. Trường hợp không đủ chứng cứ phải giữ chốt `DO` với mô tả phân loại khác để A3 bác. Thêm đối chứng dấu nháy, `..`, đường dẫn bị cắt và cùng mã lỗi ngoài thư mục đối tượng. Ví dụ phần so đường dẫn, sau khi đã lấy được đường dẫn tệp từ ngoại lệ:

```python
goc = clone.resolve(strict=True) / ".git" / "objects"
tep = Path(filename).resolve(strict=True)
dung_doi_tuong = (
    tep.is_relative_to(goc)
    and tep.is_file()
    and bool(tep.stat().st_file_attributes & stat.FILE_ATTRIBUTE_READONLY)
)
```

### F08 · P2 · a1-chap-nhan-mode-sai-cua-nen

**A1.** Đặc tả đóng băng T ở mode `100644`, nhưng trước khi áp patch chỉ xác nhận blob ở B. `bash .review1962/a1.sh` đưa vào B và T cùng có mode `100755` và giữ đúng blob B/T đã khai. Git báo `warning: ops/don_rac_test.py has type 100755, expected 100644`. Khối A1 vẫn in `A1 DAT cccbc42962679ec373f5c86526f62ba8984aca3c`, rc 0. Khi chỉ T sai mode trên B thật, A1 in `A1 DO`. Nếu một thay đổi trên master làm trôi mode trước lúc cấp lease, B vẫn hợp lệ theo điều kiện blob và A1 có thể chấp nhận cây T khác mode đã đóng băng. Cặp B/T đang review đều có mode 100644.

**Vá theo lớp.** Kiểm trực tiếp mode và blob của cả hai cây. Vẫn so toàn bộ tree để bắt tệp ngoài write set. Nếu T sai mode hoặc blob thì in `A1 DO` dù hai tree khớp. Ví dụ thêm vị từ độc lập trước nhánh in đạt:

```bash
read -r mode loai blob _ <<< "$(git ls-tree "$T" -- "$tep")"
if [ "$mode $loai $blob" != '100644 blob a46cd46b9dc186566e7f9ab94622812a99214c91' ]; then
    echo "A1 DO: mode hay blob cua $tep sai"
    exit 0
fi
```

## BẢNG SĂN

Các lệnh chạy từ gốc sandbox. Với lệnh Python đo bộ kiểm, nạp `source .review1962/env.sh` để đặt TMPDIR trong sandbox, chặn giao thức Git ngoài `file` và chặn `gh` máy bằng một lệnh ghi dấu cục bộ. A1 chạy đúng khối đặc tả, với một shim `mktemp` đặt temp trong sandbox vì khối `env -i` bỏ TMPDIR.

| Hướng | Lệnh | Đầu ra thực |
|---|---|---|
| Định danh spec, bản vá và hai cây | `git -C cay-kho rev-parse HEAD HEAD^{tree}`, `sha256sum cay-kho/ops/specs/wp1962-r2.md cay-kho/ops/specs/wp1962/noi-dung-r2.patch`, `git -C cay-T ls-tree HEAD ops/don_rac.py ops/don_rac_test.py` | Spec `0aa6e207…`, tree `50ebaa98…`; băm spec `d0908204…`, băm patch `53cc8872…`; T `100644 d1afb9df…` và `100644 a46cd46b…`. |
| A1, kiểm cây và mode | `bash .review1962/a1.sh` | `A1 DAT 59a47072…`, sai nội dung `A1 DO` tree `53247d30…`, sai mode chỉ T `A1 DO` tree `cccbc429…`, sai mode B và T `A1 DAT cccbc429…` kèm cảnh báo 100755. Cả bốn rc 0. |
| G1, giờ tệp và nhóm 24 ID | `python3 -B .review1962/probe.py gio` | Có hỗ trợ: đích 100, symlink 200. Không hỗ trợ: tệp thường 300, symlink 200, `RuntimeError`. B lỗi 24/24, T lỗi 0/24. |
| G2, Git trần và config | `python3 -B .review1962/extra.py zpath` | `z01` rc 0, canary PATH 504 lần: 24 `for-each-ref`, 480 `ls-tree`, `env=None`. |
| G2/G3, stub biến mất và nền A3 | `python3 -B .review1962/probe.py chot`, `python3 -B .review1962/extra.py bwrite` | Mất từng stub trong cùng tiến trình T: `thieu lenh gia gh/git`, không tiếp tục và không có biên nhận. Mô phỏng B không chạy được stub: `n12` rc 0, canary gh 20 lời gọi, 2 `PATCH`. T rc 0, 0 lời gọi ngoài. |
| Quét ca gọi trực tiếp | `python3 -B .review1962/probe.py zed` | `d58e` 0 Popen, `z01` 3.399 Git gồm 2.895 ghim và 504 trần, `c22` 26 Git ghim ở tiến trình cha và 1 subprocess cổng, `l02` 5 subprocess, `l03` 0 vì không có `pwsh`. Cả năm ca rc 0. |
| G4, bảng mã | `python3 -B .review1962/extra.py ma` | Mã hóa stub sang cp1258 ném `UnicodeEncodeError`. Mô phỏng Windows: bộ kiểm chạy lại với `PYTHONUTF8=1`, giữ rc con 5, tiến trình công cụ nhận env đã bỏ `PYTHONUTF8`. |
| G5/G6, mẫu số và mã thoát | `python3 -B .review1962/probe.py score` | 1314: rc 5 cho một ca, `CA: 1/1 dat` rc 0 cho `--chi-ca`, `CA: 1/2 dat` và `TONG: DO` rc 1 cho đầy đủ. WinError 5: một ca rc 4, hai chế độ tổng rc 1. |
| G7, chốt m14 và byte m16 | `python3 -B .review1962/probe.py thu`, `python3 -B .review1962/extra.py newline` | B/T m14 và m16 gốc đều rc 0. T thiếu biên nhận hoặc mục đều rc 3. Ép `du_lieu.txt` qua CRLF: B rc 3 `gói thiếu dữ liệu`, T rc 0. |
| G7/A3, các lỗi xóa có thể phân biệt | `python3 -B .review1962/probe.py nhan` | Dấu lỗi đã biết khớp. `moi.txt` và WinError 32 bị bác. `.git/objects/../../moi.txt` bị nhận nhầm. `O'Neil` ra `vướng chỗ khác`, hai tên trong lỗi ra `HONG` 4. T bình thường rc 0 không khớp mẫu A3. |
| Nối PR #2036 | `python3 -B .review1962/probe.py integrate` | 9/9 khai báo ca thêm từ PR, 43/43 đột biến mới còn đăng ký. Mọi tuple đột biến và tự kiểm B bằng T. `n14`, `n12`, `m12j`, `m12k` rc 0 ở cả B và T. |
| A2, đột biến nhắm đích | `python3 -B .review1962/target.py .review1962/T <i>` với `i=0…3` | 10/10, 10/10, 10/10, 9/9 `GIET`. Hàm `chay_dot_bien` gọi đúng `--mot-ca` với `DON_RAC_MA`. |
| A2, đột biến tay | `python3 -B .review1962/manual.py` | Cả 5 bản đều rc 3 và đúng tiền tố `DO:x20…` hoặc `DO:x21…`. Bỏ lọc và lọc sai lượt đều bị bắt. |
| A3, đối chiếu ID và chốt | `python3 -B .review1962/probe.py dem`, `python3 -B .review1962/probe.py phan_loai` | B `{0:5,4:90}`, T `{0:96,3:1}`, đúng ID từng cây. Chỉ có một dòng `HEAD=` cho nền, m14 là ca đỏ duy nhất ở T. Classifier Windows `required` cả khi bỏ dòng khai, M9 `True`. |
| A3, đối chứng kết quả ghép | `python3 -B .review1962/a3.py` | Mẫu nhật ký `True`. 97 xanh, một skip, WinError 32, vướng chỗ khác và thiếu ID đều `False`. Đầu ra sai về tệp người dùng ở F05 vẫn cho `True`. Chỉ đối chiếu điều kiện kết quả, không xác nhận OID/tree. |

## BẢNG ĐO

### G1–G7

| Điều khoản | Đối chiếu bản vá |
|---|---|
| G1 | `dat_gio` giữ `follow_symlinks=False` khi được hỗ trợ. Nhánh dự phòng gọi utime thường cho tệp thường và báo lỗi ở symlink. Đường cuối của `dung_may` vẫn đặt giờ gốc clone vừa dựng như B. Quan sát G1 trên Linux và nhánh dự phòng mô phỏng, chưa thử junction hay cạnh tranh đổi đường dẫn trên Windows. |
| G2 | Wrapper chặn ba dạng gọi hiện tại của `don_rac.py` và các lời gọi trần từ mô-đun nạp trong tiến trình `Kho.chay`, kể cả các biến thể `chen`. Stub Git dùng `subprocess.run` và đợi mã thoát ở nhánh Windows, giữ `execv` ở Linux. `z01` còn một tuyến đã đo trong F01. |
| G3 | Mất từng stub tại lần gọi tiếp theo ra mã 97 trước khi thực thi lệnh đang xét. `Kho.chay` ném `RuntimeError`. `x20` bao ma trận 2 tên × 2 thời điểm giữa các lượt × 2 chế độ `chen`. Lệnh canh của ca thiếu dạng chạy Windows, xem F01. |
| G4 | `main` chạy lại khi Windows và UTF-8 mode tắt. `Kho.chay` bỏ biến `PYTHONUTF8` thêm ở ngoài. `z01` và ca thực thi nội tiến trình dùng bảng mã của bộ kiểm. Phép đo chỉ xác nhận cơ chế biến môi trường và kết quả log với Python 3.13.1 / cp1258 của ASUS. |
| G5 | Chỉ 1314 từ đúng lời gọi `symlink_to` đổi thành `KhongDoDuoc` rc 5. Chỉ `--chi-ca` loại khỏi mẫu số, lượt đầy đủ đỏ. Mã 5 từ ca đích đột biến cũng không được phân hạng `GIET`. Docstring lớp `KhongDoDuoc` mô tả việc trừ mẫu số và phần điều kiện nằm ở `main`. |
| G6 | Tập đăng ký 97 ca. `--chi-ca` đi qua cả tập, bỏ đột biến, in dòng có ngoặc vuông cho từng mã khác 0 rồi `CA:`. Đường đầy đủ vẫn có bốn dòng tổng, `--mot-ca` giữ giao diện riêng. |
| G7 | `m14` giữ đòi hỏi của B: rc 0 cho ca đạt, mục `da_lam`, clone biến mất, có `ban_va`, khôi phục khớp từng byte và đủ bốn tên manifest. Biên nhận hoặc mục thiếu làm chốt đỏ. Nhánh định danh lỗi xem F05. `m16` giữ kiểm xóa t1, chính xác byte trong tar, và giữ t2 với `D8.dau`; đầu vào nay là byte LF trên mọi nền. |

### Điều kiện A1–A3 và số liệu

- **A1.** Bản vá có một tệp, băm `53cc8872e64a4b8abf15e20fdc5a2a6e51d79a8f5971f07a5b13c5e80ae15215`. B dựng `34c83847f1674000c1f44230870a23ccc4b1e6cf`, tree `8605b280a2c52697118ec85755b4cef10ad2307a`. T dựng `054f383d60e23ea379cddd5a9073e51cdf9f8abd`, tree `59a47072d9dd1fe8613d37cca09b0d06bbb926c5`. Cả hai bản dựng có `don_rac.py` blob `d1afb9df86cf933cf8b1c5ce617ee1744857fa1a` và bộ kiểm mode `100644` với blob đúng từng vế. A1 đúng trên cặp này, còn phản chứng mode ở F08. Tree commit đặc tả là `50ebaa98b58e82124c2e31cc47f194dd86c7a2b8`.
- **A2.** Đạt kiểm đích 39/39 và đột biến tay 5/5. `python3 -B -m ruff check --no-cache --select F .review1962/T/ops/don_rac_test.py`, bản ghim 0.17.8, rc 0 và `All checks passed!`. `git -C .review1962/T diff --check HEAD^ HEAD` rc 0. B đăng ký 95 ca, 246 đột biến chính, 7 tự kiểm. T giữ nguyên bộ đột biến và thêm đúng `x20`, `x21`. Tổng bốn mảnh ở cuối verdict. `scripts/tl.py --selftest` không chạy theo yêu cầu lượt review. CI, connector và `full_mutant_audit` trên head chính thức **KHÔNG ĐO ĐƯỢC**.
- **A3.** Nhật ký 27-12-2026 ghi một lệnh trên ASUS, Windows 10.0.26300.0, Python 3.13.1, Git 2.55.0.windows.5, cp1258. Nền 5/95, 90 ca lỗi dựng fixture vì mã hóa. Ứng viên 96/97, duy nhất `m14` rc 3, công cụ rc 4, trạng thái `loi`, `[WinError 5]`, không có rc 5. Lượt 99/99 dùng blob khác của #2039. Đối chứng mô phỏng A3 bác toàn xanh với runtime cũ, mã Windows khác và đường ngoài đối tượng ghi trực tiếp; false positive còn mở ở F05. Lệnh chạy nguyên bản A3 và lỗi bản địa **KHÔNG ĐO ĐƯỢC** ở Linux.

| Nhóm 14 ca #1962 | Đối chiếu |
|---|---|
| `m12`, `m12b`, `m13`, `m13b`–`m13f`, `m14b`, `m14c`, `m16b`, `k03` | 12 ID rc 0 trên nhật ký ứng viên. |
| `m16` | rc 0 trên nhật ký ứng viên. B tái hiện đỏ khi ép CRLF ở Linux, T đạt. Nhật ký không có lượt trung gian Windows chỉ bỏ riêng G7 để kiểm thời điểm “đạt ngay”. |
| `m14` | rc 3 trên ASUS theo log, đủ thông tin chẩn đoán trong dòng giao. Linux gốc rc 0 trên B/T. Lỗi và kế hoạch tách khớp dữ liệu #1997 mục 1 và #2039. |

### Bộ đầy đủ trên bản sao T

Bốn tiến trình chạy song song với `python3 -B manh.py .review1962/T <i> 4`. Mỗi mảnh trả rc 0 và in một dòng `XONG`. `python3 -B .review1962/sum_full.py` cộng số liệu từ log gốc, kiểm mã thoát và xác nhận không có dòng `HONG`.

| Mảnh | Ca | Đột biến chính bị giết đúng lý do | Tự kiểm đúng hạng |
|---|---:|---:|---:|
| 0 | 25/25 | 61/61 | 2/2 |
| 1 | 24/24 | 62/62 | 2/2 |
| 2 | 24/24 | 62/62 | 1/1 |
| 3 | 24/24 | 61/61 | 2/2 |
| Tổng | 97/97 | 246/246 | 7/7 |

## CHỐT WINDOWS

Theo ADR-0060 M3, bước 1 không áp vì đây là bản vá mã test. Bước 2 khớp ngay theo dòng thay đổi chứa `subprocess`, `os.name`, `encoding=` và khai `windows: required`. Không xét đến các nhánh sau. Phép gọi classifier cục bộ trả `required` cả có và không có dòng khai. M9 bắt buộc `full_mutant_audit` vì diff chạm `ops/*.py`.

1. **M3(a), chưa xanh.** Chứng cứ sớm ghép cặp cùng máy có 95/97 ID đúng từng cây và đầy đủ chẩn đoán ca khác 0. Có 90 lỗi setup ở nền. Nhật ký chỉ ghi HEAD nền, ghi hai blob từng lượt nhưng không ghi tree nền hay OID và tree T. Lượt `t62` là checkout nền có chép tệp như lời mở đầu, chưa phải cặp Git OID chính thức theo A3/M4. Không dùng ngoại lệ M3(a.1) của #1748.
2. **M3(b), đối chiếu chẩn đoán.** Tập đỏ trên bản ghi T đúng một ID và là tập con của tập đỏ trên bản ghi B. B đỏ ở khâu setup nên so tập chỉ là quan sát, không làm xanh (a).
3. **M3(c), ca đỏ trong write set.** `m14` được định nghĩa trong `ops/don_rac_test.py`. Giữ trạng thái failed. Sau khi phân loại được đúng lỗi và có head chính thức, chủ kho quyết hay miễn, neo đúng H theo M3/ADR-0067 E2, tách khỏi nghiệm thu A3. Hồ sơ không có lời quyết/miễn ấy. Chưa đo Windows CI, Windows không quyền symlink, phân giải native và lỗi xoá native ở lượt reviewer này.

Việc tách sửa lỗi runtime sang #1997 / #2039 trung thực về phạm vi. Đặc tả gọi rõ `m14` còn đỏ, không bỏ qua và chỉ chấp nhận một hình dạng lỗi A3. Lượt `--chi-ca` của T theo số liệu ASUS sẽ đỏ 96/97, rc 1; chạy riêng `m14` rc 3. Hình dạng lỗi hiện tại chưa đủ đặc hiệu ở F05. Dữ liệu Issue giải thích hai máy đang dùng bộ bọc ngoài kho, nhưng tình trạng bộ bọc thực tế **KHÔNG ĐO ĐƯỢC** offline.

## GHI NHẬN

- PR #2036 đã nằm trong cha B của T. Diff của T giữ nguyên `ops/don_rac.py`, các ca phân giải tên/SHA mới và danh sách đột biến mới. Hai ca PR/SHA dùng `chen` đã chạy ở cả B và T. `--nhanh` tên trần vẫn lấy SHA trên bare fixture trước khi cho tool chạy.
- Kích thước đo được +133/-17, 1 tệp, dưới trần sensitive 450 dòng thêm và 6 tệp. Classifier lease trả `sensitive`. Hai OID khai ADR-0053 và ADR-0055 đúng tệp ADR tại commit land và có trên first-parent `origin/master` cục bộ. ADR-0069 land ở `60a72f9` và có khai trong đặc tả. Q2 có trần 5 vòng review mã, 5 lời gọi Codex review mã, 2 lời gọi Codex review đặc tả mỗi revision và 3 revision đã review theo đường thường, trần thấp hơn thắng. Lượt này là đặc tả lượt 2 toàn packet, trên r2. Hồ sơ cục bộ có r1/lượt 1 và lượt này; chưa thấy lớp đạt lần thứ ba. Tỷ lệ đóng 5/7 cho chuyển tiếp hiện tại. Bộ đếm và đường state từ xa **KHÔNG ĐO ĐƯỢC**.
- Issue #1962 lưu lời giao việc. Plan Mission #1506, comment duyệt băm, lease thật và checkpoint duyệt merge **KHÔNG ĐO ĐƯỢC**. QĐ2 ADR-0067 chỉ cho tự đóng băng khi đủ điều kiện trong hướng Mission đã duyệt; đường xin duyệt băm ở đặc tả phù hợp chứng cứ khai. Cổng `granted_by` đang đọc danh sách chỉ có `ducthangho`. Giữ duyệt M7 đúng H theo đường hiện hành và áp thẩm quyền M3/K6 riêng. Write set không đổi lịch hoặc thẩm quyền. Nếu phép chạy kiểm thoát ra CLI như F01, nhận định về E4 phải xét lại trên hành vi thực tế.
- ADR-0070 mô tả dọn hai đợt sau land và lịch dự phòng. Packet chỉ đổi bộ kiểm, không đổi lệnh dọn, điều kiện đóng WP hoặc lịch. `c22` và phụ thuộc Bash/PowerShell nằm trong phạm vi ghi nhận ở B. Hai cây nguồn được đối xử chỉ đọc. Mọi Git ghi ref của ca chạy trong fixture cục bộ và các bản sao `--shared` đặt trong sandbox. Không gọi GitHub. Lượng dùng quan sát khoảng 1,8 GB tính cả hai cây nguồn.

Hai cây nguồn và bản sao T sạch qua `git status --porcelain=v1`, HEAD nguồn khớp lúc nhận. Canary `gh` bên ngoài fixture của bộ đầy đủ không ghi lời gọi.

Lệnh `kiem-verdict dac_ta-2.json` trả rc 12 vì lượt 2 bắt buộc có `--truoc`. Chạy lại với `--truoc cay-kho/ops/specs/wp1962/review/verdict_lop/dac_ta-1.json` trả rc 0, in `kiem-verdict HỢP LỆ: wp1962 dac_ta-2 ket_luan=changes_requested`. Bản `ket-qua.json` ở đường bàn giao trùng byte với `dac_ta-2.json` và qua cùng phép kiểm.

KET_LUAN: changes_requested

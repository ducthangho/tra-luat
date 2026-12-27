verdict: blocked
reviewed_sha: 0aa6e207e8931595ce90c9e95fae8a8c1ea668f6
spec_sha256: aca932b1a0a6c6ffed16951da3e4de91dfd7b5e8dfb5e0aa3478306146daa320

Kết luận tạm trước khi chạy đủ bộ: changes_requested. Đã xác minh commit, băm đặc tả và băm bản vá. Tối thiểu hai lớp chặn: tác động quyền qua liên kết cứng ngoài loại đối tượng đã nêu, và A1 xanh giả khi mode ở cả B và T cùng sai. Các ca m14* 5/5, đột biến chi_doc 8/8. Đã chạy A1 với hai cây gốc, cây sai nội dung và các tổ hợp sai mode. Windows required, số đo ASUS khớp blob nhưng chưa neo OID/tree A3. Các phép săn khác tiếp tục trong lúc chạy bộ đầy đủ.

## BẢNG LỚP

Nguồn lượt này là đặc tả wp2039 r1 ở `reviewed_sha` trên và bản vá đóng băng SHA-256 `291bacc9b1412323e31597cb91d5c83eaa858b9184cdf4fe57eba80967873ec0`. Có 5 lớp mở, 5 finding, 0 P0, 0 P1, 4 P2 và 1 P3.

| Lớp | Finding, mức mở | Lịch sử và diện đã quét | Cách vá chung và điều kiện đóng |
| --- | --- | --- | --- |
| `xoa-tac-dong-dich-lien-ket` | F01, P2 | Kế thừa 2 lần, wp1901 F05. Xét gitfile, symlink tệp/thư mục, junction, tag reparse, hardlink thường và Git object, thư mục con, submodule, thay đổi tên giữa hai phép đo. | Chốt loại và danh tính ngay ở đối tượng bị ghi, khai phạm vi chia sẻ thuộc tính. Đóng khi đối chứng ổn định lẫn đổi tên và hardlink của tệp ngoài .git đạt theo hợp đồng đã duyệt. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F02, P2 | Kế thừa 2 lần. Xét tệp biến mất, lỗi quyền, sao lưu hỏng và thứ tự ghi biên nhận. | Bỏ qua mục con biến mất, vẫn ghi lỗi cho lỗi quyền thật và giữ đường dẫn sao lưu. Đo đối chứng B/T sau một lần gỡ thành công và một lần quét lỗi. |
| `chuyen-doi-duong-dan-xoa-dai` | F03, P2 | Có 1 lượt ở wp1901, dưới ngưỡng kế thừa Q3. Xét dựng đường dẫn từ gốc .git tới lstat/listdir/chmod và lối rename/rmtree của bộ bọc. | Giữ đường gỡ vốn đạt dưới bộ bọc. Đóng bằng đối chứng B/T trên Windows cho đường dài do .git tạo ra, ngoài ca clone ngắn. |
| `nghiem-thu-khong-phu-tung-chot` | F04, P2 | Kế thừa 2 lần, gồm các đối chứng mode ở wp1901 lượt 2. Thử cây đúng, lệch nội dung, lệch mode một và hai bên, kiểm G2/G3 bằng đột biến, đối chiếu đầu ra A2/A3. | Neo cả mode lẫn blob, thêm phản chứng âm vào các chốt G2/G3, chấm A2 bằng cả tổng và số lượng, lưu cặp OID/tree vào A3. |
| `khai-sai-lich-su-lop-ke-thua` | F05, P3 | Lớp mới. Đếm theo từng bản ghi `verdict_lop.v1` nguồn. | Sửa danh mục hoặc dẫn bản ghi nguồn hợp lệ. Đóng khi danh mục khớp Q3. |

Lượt 1 của wp2039, nên đối chiếu lượt trước cùng loại rỗng. Theo ADR-0068 Q1 và ADR-0069 Q4/Q6, khi dùng verdict này, phiên điều phối ghi mục sổ `xet_lai_cach_lam` neo lượt cho ba lớp kế thừa tái xuất hiện ở F01, F02, F04. Đây là lần tính thứ ba của mỗi lớp. Ngưỡng lần thứ năm chưa chạm.

## FINDING

### F01 · P2 · `xoa-tac-dong-dich-lien-ket` · G1, G2, Giới hạn đã biết

Ở `ops/don_rac.py:704–713`, mọi mục ngoài nhánh thư mục và nhánh symlink/tag đều có thể đi tới `chmod`. Tên hardlink bất kỳ trong `.git`, kể cả `.git/hooks/probe` hay tệp cấu hình, dùng chung thuộc tính với tên còn lại trên cùng ổ. G1 nói tệp chỉ đọc ngoài `.git` không bị đụng và phần giới hạn chỉ nêu đối tượng Git hai kho dùng chung. Với hardlink từ `.git` tới một tệp dữ liệu bên ngoài, T bỏ cờ của dữ liệu đó trước khi thử gỡ. Nếu tên thứ hai nằm ở cây làm việc, T có thể gỡ luôn clone mà theo câu G1 phải dừng vì tệp đó chỉ đọc. B trần không gọi `chmod`. Bộ bọc B có callback riêng, gọi sau lỗi gỡ.

`tmp/san.py` tạo hai tên cho một tệp thường, đặt chỉ đọc, gọi T với nhánh Windows giả và đo tên ngoài thành writable, `links 2`. Một vấn đề danh tính khác cùng lớp nằm giữa `lstat` và `chmod`: `tmp/edge.py` mô phỏng thư mục cha bị thay bằng symlink trong khoảng này, và đo đích bên ngoài đổi quyền ngay cả khi cấm theo liên kết ở thành phần cuối. Đây là phản chứng cơ chế trên cây tạm. Các phép mô phỏng đo bit ghi POSIX. Thuộc tính mà bản vá sửa trên Windows là cờ chỉ đọc DOS. Windows thật với junction đổi đồng thời và các reparse point ngoài symlink/junction **KHÔNG ĐO ĐƯỢC**. Junction ổn định có tag và symlink ổn định được bỏ qua. Đường `elif` cũng thiếu `S_ISREG`, thể hiện trên FIFO mô phỏng Linux. Ca đó chỉ kiểm điều kiện loại tệp trong mã.

Đề xuất sửa theo danh tính tệp. Lọc tệp thường và mọi reparse point bằng thuộc tính trước khi mở. Neo việc duyệt và sửa thuộc tính vào handle đã kiểm, giữ các thư mục cha cố định hoặc mở từng thư mục tương đối với handle cha. Áp phép loại reparse cho từng nút, kể cả gốc `.git`. Với hardlink, đặc tả cần định nghĩa ngoại lệ theo **mọi** tên dùng chung thuộc tính, hoặc chính sách giữ tệp nhiều link, với phép đo cho clone Git dùng chung đối tượng mà packet muốn gỡ. Chỉ thêm `follow_symlinks=False` ở lá vẫn để lại vấn đề ở đường dẫn cha. Phép lọc tối thiểu ở chỗ phân loại có dạng sau, trước bước sửa thuộc tính an toàn theo handle.

```python
elif stat.S_ISREG(st.st_mode) and not st.st_mode & stat.S_IWRITE:
    bo_co_cho_tep_da_xac_minh(...)
```

### F02 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · G3

Quét bổ sung abort cả ứng viên khi một mục con biến mất sau `listdir`, kể cả khi cây còn lại có thể gỡ. `tmp/san.py` làm tệp `.git/probe-file` biến mất ngay sau khi lấy danh sách. B gỡ được, rc 0 và `da_lam`. T dừng trước rmtree, rc 4, `loi` và còn clone dù đã sao lưu. Kịch bản là mô phỏng có kiểm soát của một mục con bị tiến trình khác dọn. G3 ghi đúng biên nhận OSError như mã vá. Hồi quy là mở thêm đường báo lỗi và bỏ gỡ với một tên đã biến mất. Khi tiêm `PermissionError` thật sự cho lượt quét, T ghi `loi`, giữ `ban_va` và không thử rmtree, đúng nhánh G3 đã khai. Tiêm lỗi sao lưu thì cả hai ghi `loi` không có `ban_va`, marker vẫn chỉ đọc.

Giới hạn hiện nói các tệp còn lại đều đã mất cờ khi gỡ dừng. Quét bị ngắt có thể để một phần giữ cờ và một phần mất cờ. `tmp/edge.py` đo `PermissionError first True last False`. Sửa theo pha. Bỏ qua đúng `FileNotFoundError` của mục con ở các điểm đọc/duyệt/sửa, giữ lỗi quyền thật và kiểm riêng trường hợp gốc `.git` bị mất. Ghi rõ khác biệt giữa quét dở và gỡ dở. Đối chứng phải kiểm đồng thời rc, mục biên nhận, `ban_va`, dấu vết xoá và quyền của tệp chưa quét.

```python
except FileNotFoundError:
    if x == git_root:
        raise
    continue
```

### F03 · P2 · `chuyen-doi-duong-dan-xoa-dai` · G4, ngoài phạm vi

Bộ bọc xử lý sẵn đường dài phía gỡ bằng `dai(p)` cho rename và rmtree, nhưng T chạy `lstat/listdir/chmod` trên đường Windows thường trước khi tới `boc.xoa_cay` (`ops/don_rac.py:704–713,764–765`, `boc.py:27–45,55`). Nếu Win32 từ chối đường dài không có tiền tố ở một mục sâu dưới `.git`, T báo `loi`, để lại clone ban đầu và có thể đã đổi cờ các mục trước đó. B dưới bộ bọc có thể gỡ ở điều kiện này. `tmp/san.py` tiêm `ENAMETOOLONG` cho lượt quét trước gỡ. B+bộ bọc có `rc=0`, một lời gọi 1 đối số và clone biến mất. T+bộ bọc có `rc=4`, vẫn có bản sao lưu, clone còn, 0 lời gọi. Clone ngắn gỡ được với một đối số vị trí ở cả hai phía. Đây là phép đo tuyến điều khiển trên Linux, không phải phép đo Win32. Để đo trên Windows, dùng hai clone đủ D8 trên cùng máy, đặt một đường dài dưới thư mục phụ trong `.git` mà Git không cần đọc, rồi chạy B và T qua cùng bộ bọc khi Win32 chỉ nhận đường mở rộng ở độ dài đó. Máy thật với chính sách long path và đường .git vượt ngưỡng **KHÔNG ĐO ĐƯỢC**.

Đề xuất giữ nguyên năng lực bộ bọc đã cung cấp, ví dụ chuẩn hoá đường Windows ngay tại gốc lượt quét theo cùng quy ước đường đã hỗ trợ. Bổ sung một ca cặp B/T dưới `boc.py` có đường nội bộ buộc đi qua xử lý đường dài. Đường dài của công cụ trần và việc sửa/thay bộ bọc vẫn thuộc #1997.

### F04 · P2 · `nghiem-thu-khong-phu-tung-chot` · A1, G5

A1 xác nhận hai blob B nhưng bỏ mode của B. `git apply --cached` cảnh báo và giữ mode hiện có. Đổi riêng `ops/don_rac.py` thành 100755 ở **cả** B và T (blob giữ nguyên) cho `A1 DAT 98947783662053c0a27f2729fa5c7a5d209c39eb`, trái bảng mode 100644 của đặc tả. T sai mode với B đúng, và T sai nội dung, đều đỏ. Hệ quả của biến thể hai phía là cổng cho qua một cây có quyền thực thi khác phạm vi đã đóng băng. `tmp/a1.py` dựng cây bằng `git update-index --cacheinfo` và chạy nguyên khối A1.

Ca G5 hiện tại không phủ các lỗi cùng lớp kiểm chốt. Trên Linux, bỏ riêng điều kiện `st_reparse_tag` mà vẫn kiểm `S_ISLNK` sống qua `m14d`. Nhật ký ASUS có ca junction thật với code hiện hành. Ca đó hữu ích, phần đóng góp độc lập của nhánh tag trên Windows **KHÔNG ĐO ĐƯỢC** tại đây. Cho chmod thêm thư mục chỉ đọc cũng sống qua `m14d`. Trong `m14e`, gọi helper khi sao lưu ném lỗi hoặc nuốt OSError của helper đều sống. Hai biến thể có thể lần lượt đổi quyền khi chưa có sao lưu và báo gỡ cả khi tiền kiểm lỗi, trái G3. Đối chứng “không chmod tệp nào” chết đúng chốt.

Sửa A1 bằng cách kiểm mode của hai đường dẫn trên cả hai commit, in đỏ rõ ràng rồi mới so cây. Thêm fixture thư mục chỉ đọc, tag reparse mô phỏng trên Linux với đích riêng, sao lưu lỗi và tiền kiểm lỗi. Mỗi ca cần làm biến thể tương ứng chết đúng chốt, kèm chạy junction trên Windows. Đối chứng A2/A3 ở bảng đo cho thấy các vế đếm và tập ca cũng cần được giữ khi sửa đặc tả.

```bash
for x in "$B" "$T"; do
  for p in ops/don_rac.py ops/don_rac_test.py; do
    if [ "$(git ls-tree --format='%(objectmode)' "$x" -- "$p")" != 100644 ]; then
      echo "A1 DO: mode $x $p"
      exit 0
    fi
  done
done
```

### F05 · P3 · `khai-sai-lich-su-lop-ke-thua` · hinh_dang_ke_thua

Dòng 108 khai `pham-vi-tham-quyen-xoa` là lớp lặp đủ hai lần ở wp1901. Ba bản ghi nguồn cho 0 lần với slug đó và 8 lớp đủ điều kiện, khớp `wp1901/DUNG-VA-TACH.md`. `pham-vi-chot-giu-thu-muc` là slug khác, có 2 lần và đã nằm trong danh sách. Bỏ mục thừa hoặc dẫn các bản ghi hợp lệ và bảng nối slug nếu thực sự có thêm lịch sử.

## BẢNG SĂN

Mọi lệnh chạy từ gốc sandbox với `TMPDIR="$PWD/tmp"`. Các phép tiêm lỗi chỉ dùng kho thử cục bộ, không có dịch vụ mạng.

| Hướng | Lệnh chạy | Đầu ra quan sát |
| --- | --- | --- |
| Danh tính và kích thước | `git -C tmp/a1-src diff --raw B T` và `git -C tmp/a1-src diff --numstat B T` với B/T là hai OID ở bảng đo | Hai dòng `:100644 100644`; `19 0 ops/don_rac.py`, `61 0 ops/don_rac_test.py`. |
| Gitfile và gốc symlink | `python3 -B tmp/san.py` | `gitfile True external gitdir False`; symlink gốc tới thư mục và tới tệp đều `external writable False`. |
| Thư mục chỉ đọc, submodule và junction | `python3 -B tmp/san.py` | `submodule writable True directory writable False junction child writable False`; junction ở đây dùng `st_reparse_tag=0xA0000003` mô phỏng. |
| Danh tính hardlink và loại tệp | `python3 -B tmp/san.py` | `non-object hardlink external writable True links 2`; `Linux FIFO simulation writable True`. |
| Đổi thư mục cha giữa kiểm và ghi | `python3 -B tmp/edge.py` | `ancestor replacement between lstat and chmod: link True external writable True`. |
| Tệp biến mất, lỗi quyền và lỗi sao lưu | `python3 -B tmp/san.py`, `python3 -B tmp/edge.py` | `B disappears: rc=0 state=da_lam backup=True exists=False`; `T disappears: rc=4 state=loi backup=True exists=True`; T bị từ chối quyền ghi `loi` và còn bản sao lưu. Cả hai lỗi sao lưu giữ marker chỉ đọc. `interrupted scan: PermissionError first True last False`. |
| Gỡ qua bộ bọc | `python3 -B tmp/san.py`, `python3 -B tmp/kiem-them.py` | `T wrapped: rc=0 state=da_lam backup=True exists=False arity=1 0`. Khi tiêm tên dài, B vẫn `arity=1 0`, T `rc=4 ... exists=True arity=-`. `boc.dai` sinh tiền tố `\\?\` cho đường ổ đĩa Windows mô phỏng. |
| Mốc nội dung và mode A1 | `python3 -B tmp/a1.py` | Cây gốc `A1 DAT 428be588cdaef396391fce005673d124e448ab75`. Sai nội dung hoặc T sai mode với B chuẩn: `A1 DO`. B và T cùng sai: `A1 DAT 98947783662053c0a27f2729fa5c7a5d209c39eb`, cùng cảnh báo `has type 100755, expected 100644`. Cả các dòng đạt và đỏ có rc 0 theo đặc tả. |
| Đột biến bổ sung độc lập | `python3 -B tmp/phan-chung.py` | `drop_reparse_tag`, `change_readonly_dirs`, `clear_even_if_backup_fails`, `ignore_prepass_error` đều `SONG_SOT` trên Linux. `skip_every_file GIET DO:m14d_go_co_chi_doc_dung_cho:còn tệp chỉ đọc trong .git`. |
| A2 và A3, đường đỏ | `python3 -B tmp/phan-chung.py`, `python3 -B tmp/kiem-them.py` | A2 tiêm ca đỏ: rc 1 `CA: 98/99 dat`, `TONG: DO`; tiêm đột biến sống: rc 1 `253/254`, `TONG: DO`. Bỏ một đăng ký vẫn in `TONG: DAT`, mẫu số lần lượt 98 và 253 nên vế số lượng của A2 bắt được. A3: skip T, thiếu ID T, B xanh bất thường, hoặc B sai lý do đều `False`. |
| Đối chiếu lớp kế thừa | `python3 -B tmp/kiem-them.py` | `pham-vi-tham-quyen-xoa: 0`, 8 slug đủ ngưỡng Q3. |

Quét theo từng mục tiêu. G1 có một lời gọi ngay trước `rmtree`, xử lý gitfile như tệp thường và không đọc đích `gitdir:`. Thư mục con chỉ đọc được duyệt khi đọc được và không bị chmod. Metadata submodule đã hấp thụ trong `.git/modules` được quét như các tệp thường khác, thư mục làm việc submodule ở ngoài vùng quét. Đường ngoại lệ về các tên dùng chung ở F01 khiến câu “tệp chỉ đọc ngoài .git không đụng” quá rộng. Với tệp ngoài .git không dùng chung danh tính, helper không đổi quyền. Câu “gỡ vẫn dừng như B” đúng khi nói đường trần, còn callback bộ bọc vốn có thể gỡ cờ khi retry.

G2 bỏ symlink và tag reparse nhìn thấy ở lúc `lstat`. Các giới hạn về danh tính và lần đo tag có ở F01/F04. G3 giữ bố trí của mọi chốt D8 và sao lưu. Clone giữ và chạy khô được `m14e` kiểm, lỗi sao lưu và quyền được tiêm riêng. Linux thực đi qua return đầu hàm. G4 đúng giao diện một đối số và qua được với clone ngắn. F03 ghi chiều tương thích còn thiếu. G5 có đúng hai ca mới và tám đột biến đăng ký như bảng đặc tả. Phần hở kiểm được bằng đột biến nằm ở F04.

## BẢNG ĐO

| Phép đo | Lệnh hoặc nguồn | Kết quả |
| --- | --- | --- |
| Đặc tả | `git -C cay-kho rev-parse HEAD`, `git -C cay-kho show HEAD:ops/specs/wp2039-r1.md` qua `sha256sum`, rồi `sha256sum` trên tệp checkout | Khớp commit `0aa6e207e8931595ce90c9e95fae8a8c1ea668f6` và SHA-256 ở đầu verdict. Tree commit đặc tả `50ebaa98b58e82124c2e31cc47f194dd86c7a2b8`. |
| B và T cục bộ | `git -C tmp/a1-src rev-parse <OID>^{tree}`, `git -C tmp/a1-src diff --raw B T` | B `054f383d60e23ea379cddd5a9073e51cdf9f8abd`, tree `59a47072d9dd1fe8613d37cca09b0d06bbb926c5`. T `0f1ea4163229fcb8a7def1462dde196539b03002`, tree `428be588cdaef396391fce005673d124e448ab75`, cha B. Cả 4 blob đúng bảng đặc tả, mode cả hai 100644. Đây là cặp dựng nội dung trong sandbox, chưa có biên nhận lease coi chúng là OID triển khai. |
| Băm bản vá | `git -C cay-kho show HEAD:ops/specs/wp2039/noi-dung-r1.patch` qua `sha256sum` và SHA-256 tệp checkout | Hai cách khớp digest đã khai. |
| Linux nhắm đích | `python3 -B manh.py cay-T <i> 4 m14,chi_doc`, bốn mảnh đồng thời | Mảnh 0 ca 2/2, đột biến 2/2. Mảnh 1, 2, 3 mỗi mảnh ca 1/1, đột biến 2/2. Tổng 5/5 và 8/8. |
| A1 | `python3 -B tmp/a1.py` | Cặp dựng nội dung đạt. Đối chứng mode hai phía xanh giả, F04. Bản sửa A1 chỉ trong scratch (`python3 -B tmp/a1-mode.py`) giữ cây gốc đạt và in `A1 DO: mode … ops/don_rac.py` cho cả ba biến thể mode. |
| Ruff | `python3 -B -m ruff check --no-cache --select F cay-T/ops/don_rac.py cay-T/ops/don_rac_test.py`, bản 0.17.8 | rc 0, `All checks passed!`. Khớp ghim trong CI. |
| Kiểm khoảng trắng | `git -C tmp/a1-src diff --check 054f383d60e23ea379cddd5a9073e51cdf9f8abd 0f1ea4163229fcb8a7def1462dde196539b03002` | rc 0, stdout rỗng. |
| A2 đầy đủ tại chỗ | `python3 -B manh.py cay-T <i> 4`, bốn mảnh đồng thời | Đợi bốn mảnh, xem kết quả cuối bảng. |
| A2 phần còn lại | `scripts/tl.py --selftest`; CI PR, `full_mutant_audit` và connector | Selftest không chạy theo chỉ thị lượt review. Ba bằng chứng bên ngoài **KHÔNG ĐO ĐƯỢC** tại đây. |
| A3 | Nhật ký `cay-kho/ops/specs/wp1962/windows-asus-20261227-r2.txt`, đọc bởi `tmp/phan-chung.py` và `tmp/kiem-them.py` | Vế số ca và lý do đỏ có bằng chứng; A3 đúng OID/tree **KHÔNG ĐO ĐƯỢC**, chi tiết ở mục kế. |

## CHỐT WINDOWS

1. M3 bước 1. Đối tượng là bản vá chạy được trong `ops/`, không thuộc làn lưu trữ.
2. M3 bước 2. **required**. Diff thêm `os.name` trong Python và đặc tả khai `windows: required`. Đã gọi `_phan_loai_windows` trên B/T cục bộ và được `required` cả khi bỏ dòng khai khỏi dữ liệu đầu vào. Dừng phân loại tại bước 2.
3. M3(a) chưa đủ bằng chứng. Nhật ký ASUS ghi cùng một lệnh, Windows 10.0.26300.0, Python 3.13.1, Git 2.55.0.windows.5, cp1258. Ba lượt là nền 5/95, wp1962 96/97 và wp2039 99/99. Cặp liên quan là hai lượt cuối. Bốn blob khớp và cả hai tập ID khớp danh sách test của từng bản. B chỉ đỏ `m14_sao_luu_phuc_hoi_du=3`; dòng ra có “vướng tệp chỉ đọc trong .git/objects”, `[WinError 5]`, công cụ rc 4, mục `loi` có `ban_va`. T mọi ID đều rc 0. Nhật ký mô tả checkout nền rồi chép tệp và so blob ở mỗi lượt. Thiếu OID và tree cho hai lượt sau, nên không khép được A3 và M3(a) trên exact B/T.
4. M3(b) đối chiếu riêng trên số liệu blob đã lưu: tập đỏ T rỗng, nằm trong tập đỏ B. M3(c) không có ca T đỏ trong write set trên dữ liệu ấy. Hai nhận xét không thay vế (a). Cổng Windows chưa xanh. Phiên không có máy Windows để đo live hay xác minh ACL, tên dài Win32, đồng thời đổi junction hoặc các reparse point đặc thù. Các hình dạng đó **KHÔNG ĐO ĐƯỢC** tại đây.

## GHI NHẬN

- Review đặc tả độc lập, OpenAI Codex, `codex_cli`, transport `machine`. Linux x86_64, Python 3.13.18, Git 2.43.0. Dữ liệu Windows chỉ từ nhật ký cho sẵn và mô phỏng được ghi nhãn. Không tái báo lỗi của wp1962 hay lấy lượt nền cũ làm B.
- B giữ nguyên những rủi ro vốn có ngoài đường mới, gồm kho cho mượn dữ liệu, xoá dở, xử lý sau lỗi và số phận sao lưu. Không suy việc quét .git thành thay đổi các vị từ giữ D8 hay quyền của ref. Gỡ worktree vẫn gọi `git worktree remove`; thư mục thường và sao lưu cũ vẫn ở các hàm riêng. Phạm vi loại trừ phù hợp phần lớn. F01, F02 và F03 ghi chỗ vá làm thay đổi hậu quả hoặc làm hẹp hành vi sẵn có.
- Write set đúng hai tệp khai. Classifier `lease_publish._tinh_lop_tu_write_set` cũng trả `sensitive`. ADR-0053 và ADR-0055 đều qua ba phép nhận OID trên lịch sử cục bộ không shallow. Ref `origin/master` được giao là `34c83847f1674000c1f44230870a23ccc4b1e6cf`; không xác minh freshness từ xa. Trần kích thước 6 tệp/450 dòng thêm, kết quả 2/80. Theo ADR-0069 Q2, trần trên là 5 vòng review mã, 5 lần gọi Codex review mã, 2 lần gọi Codex review đặc tả mỗi revision, 3 revision đã review và lối thu hẹp ở Q3. Lượt này là lần gọi review đặc tả thứ nhất của r1 trong hồ sơ được giao. Dòng khai ADR-0055 không nâng các trần Q2. ADR-0062 N1 áp ADR-0060 dù không có dòng khai M10.
- Nguồn được giao cho thấy #2039 là chỉ đạo mở bản sửa tách từ #1997, và Issue #2039 ở trạng thái proposed. Chưa có bằng chứng băm đã duyệt, lease hay duyệt merge. Không suy quyền tự đóng băng hay tự cấp lease từ Mission #1506. Đọc ADR-0067 QĐ2/QĐ5 cùng hồ sơ chủ kho khi điều phối bước sau. G3 giữ chốt D8 và diff không đổi cơ chế thẩm quyền E5. Lời khai E4 cần đối chiếu tác động ngoài ứng viên ở F01 trước khi đóng băng. Không suy việc đã duyệt gỡ clone theo D8 thành quyền đổi thuộc tính mọi tệp bên ngoài.
- Scratch chính cho A1 dùng `git clone --shared --no-checkout`. Bản giao cay-T có alternate lồng trỏ tới `/dev/shm/w/N62/.git/objects` không tồn tại. Bản scratch lấy B qua alternate đọc được, nhập đúng năm object riêng của T, bảo toàn OID/tree gốc. Vì khối A1 dùng `env -i`, reviewer ghim một shim `mktemp` trong PATH để mọi thư mục tạo ra ở `$PWD/tmp`; nội dung khối A1 lấy nguyên byte trừ bốn chỗ giữ đối số. Đột biến của bộ thử và dữ liệu tiêm lỗi nằm trong tmp. Blob và mode của ba cây được giao giữ nguyên. Không push, không dùng GitHub.

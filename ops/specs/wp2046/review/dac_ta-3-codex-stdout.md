# REVIEW ĐẶC TẢ wp2046 — lượt 3

**Đề nghị sửa đặc tả r3.** Còn **4 finding mở thuộc 4 lớp**, gồm 1 P1, 2 P2 và 1 P3. Bản thử sửa đúng lỗi ở cả S1–S4. Những điểm chặn duyệt nằm ở phạm vi miễn D2, cách dựng cây kỳ vọng và phép kiểm output đột biến.

| Định danh | Kết quả xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2046-spec-r1` |
| `reviewed_sha` | `5ce4da3ae418c24b198ef21e8fa7084144d33f2f` |
| Tree | `24d2239c5c7f15acebad6528b71e00769fef4dee` |
| Base | `70b62c38b9b7f78fd896bdbb399b8a793f141885` |
| Spec blob | `3267254bf0213c410fac677b1f796d774bbcbbe5` |
| SHA-256 r3 | `8ea7e610f0aa07366e0ea5b9e6d8100604aa2caa54a29f863437592395335606` |
| Review Class | `sensitive`, classifier xác nhận cả bốn tệp |
| Trạng thái | `proposed`, chưa đóng băng, chưa có generation/lease |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Run | `96e390eb6bbd4fc39b5113daac2dd40f` |

Băm blob và bản checkout khớp. Reviewer độc lập, giữ checkout chỉ đọc. Sandbox thực tế là `workspace-write`. Các lượt cần `capsh` chạy ngoài sandbox sau khi được cấp quyền. Model và effort phục vụ theo receipt hiện có là `KHONG_DO_DUOC`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 2 là `1bca49312332c3dd349de0c848ab9abe5e3faed1`, SHA-256 đặc tả `b103f646aa601aeba2100af44724f5ded5302811a1029e2ff63878c01e48a788`. Đã kiểm lại băm và tính hợp lệ của bản ghi lượt 2.

| Finding | Phân loại | Bằng chứng tự đo trên r3 |
|---|---|---|
| D1-F1 | **VÁ HỜ** | Đúng M đã giải quyết trường hợp CI master đỏ. Tuy nhiên, miễn D2 vẫn có thể che `N8=failed`, mục nghiệm thu ngoài danh sách hoặc `gate_output=not_measured`. Đã tái hiện với D5 hoạt động và đủ hai biên nhận. |
| D1-F2 | **VÁ SINH LỖI MỚI** | So nguyên cây loại đúng cả bốn phản chứng `158d02f`, `7ddbc79`, `fcc0dbb`, `18caff2`. Nhưng lệnh dựng mới tại N4 trả rc 128 và tại N3 trả rc 2 trên cả bốn clone sạch vì thiếu hiện vật của nhánh đặc tả. |
| D1-F4 | **ĐÃ VÁ THẬT** | N6/N7 neo H, N8 xác nhận sau merge trên M. Fixture đúng H trả rc 0. Thiếu một dòng, sai H, sai tác giả hoặc K2 đỏ đều rc 12. `thu_mien` loại dòng trong khối rào. |
| D1-F10 | **ĐÃ VÁ THẬT** | Ba ca `r484_g7` đạt 3/3 khi gốc sạch. Đặt `.git` ở chính `$TMPDIR`, ở cha hoặc symlink hỏng tại `$TMPDIR` đều bị probe mới chặn, rc 1. Cả chín lượt chẩn đoán tương ứng tái hiện đúng `OSError`. |
| D2-F1 | **VÁ SINH LỖI MỚI** | Bộ kiểm nguyên văn đếm đúng `[HONG:` là 2/0/2. Tuy nhiên, thêm dòng thừa hoặc traceback vào từng output đích của M_S3 vẫn được `kiem_tat_ca.sh` nhận `23/23`, trái N3. |
| D2-F2 | **ĐÃ VÁ THẬT** | Ruff 0.17.8 trên base và H cùng rc 1, năm F841, `cmp` rc 0. Phản chứng `18caff2` làm dịch năm dòng, `cmp` rc 1. Thiếu Ruff làm stdout rỗng nhưng không qua điều kiện phiên bản và dấu dương. |

### Sáu lớp đã đóng ở lượt 2

Cả sáu vẫn đóng theo phạm vi finding gốc.

| Finding | Bằng chứng kiểm lại |
|---|---|
| D1-F3 | N1/N2 đạt đủ mười lượt. M_S2 và M_S3 đỏ đúng ID. Đổi tên ca bỏ qua trong log launcher làm bộ kiểm trả rc 1. Tên ca không tồn tại trả rc 2. |
| D1-F5 | Diff `0880408..70b62c3` ở protocol là +39/−11, bốn tệp mã không đổi. Dựng lại `8f5b480`, chỉ thêm bốn dòng tài liệu, idiom còn 6/7 và rc 1. Điều kiện mọi tệp ở §7.1 bao phủ trường hợp này. |
| D1-F6 | §6b giữ phân tầng theo ADR-0072. Tự chạy đủ các ca tập trung và hai bộ nhanh, không cần chạy trọn hai bộ chậm. |
| D1-F7 | Đối chiếu độc lập được 29/29 log gốc bằng đúng khóa TSV. Bảng nền có 30 lượt, 16 bộ, bốn timeout và hai ô thiếu đúng như §6a. |
| D1-F8 | S2 gọi `_r886_kiem` tại 13798, 13800, 13802. M_S4 lỗi tại 687, phản chứng `b76b460` lỗi tại 689. Mode hai tệp shell lần lượt là 100644 và 100755. |
| D1-F9 | `git diff --check` base..r3 và r2..r3 đều rc 0. `git apply --check` với hiện vật bên ngoài clone trả rc 0. Diff `-U1` dựng lại khớp từng byte. |

Tỷ lệ đóng lớp lượt này là **3/6 = 50%**. Lượt trước là 6/10 = 60%. Chưa chạm điều kiện dừng cứng do hai chuyển tiếp liên tiếp dưới 50%.

Hai lớp đã xuất hiện lần thứ ba, phải xử lý checkpoint theo ADR-0069 Q4.

## FINDINGS

### D1-F1 — P1 — `mien-ci-hau-merge-thieu-neo`

**Vị trí** `ops/specs/wp2046.md:222–234,236–253,310`, `.claude/dev/packet_loop.py:4139–4158,4407–4449`.

Mô tả bốn thành phần của D2 ở dòng 222–224 đúng với mã cổng. Quy tắc kiểm độc lập trước khi xin miễn vẫn chưa bao phủ toàn bộ điều kiện ấy.

**Biểu hiện 1. Phạm vi `nghiem_thu` còn hở.**

Dòng 229–231 cấm miễn khi N1–N5, CI PR hay check bắt buộc có giá trị khác `passed`. Chưa đòi đối chiếu tập khóa đầy đủ và chưa quy định từ chối mọi mục khác mang giá trị đỏ.

Tự đo bằng `kiem-dong-wp` thật, fixture có D5 hoạt động và hai biên nhận hợp lệ.

| CI master | Nghiệm thu | Không miễn | Miễn D2 đúng M |
|---|---|---:|---:|
| success | Đủ, đúng trạng thái | 0 | 0 |
| failure | Đủ, đúng trạng thái | 12 | 0 |
| failure | `N1=failed` | 12 | **0** |
| failure | `N8=failed` | 12 | **0** |
| failure | Thêm `other=failed` | 12 | **0** |
| failure | Thêm `other=not_measured` | 12 | **0** |
| success | Bỏ khóa N3 | **0** | **0** |

R3 đã cấm rõ trường hợp N1 đỏ bằng kỷ luật điều phối. Các trường hợp mục ngoài danh sách, N8 đỏ và thiếu khóa cần quy tắc tương ứng.

**Biểu hiện 2. CI master đỏ và `landed: false`.**

N8 vế 1 cho phép CI master `failure`. Vế 2 chỉ cho miễn `landed: false` khi GraphQL bị chặn. Trong khi đó ADR-0060 M7 và protocol §10.2.4 yêu cầu giữ trạng thái chưa landed khi hậu kiểm thất bại.

Fixture `landed=false` với miễn D2 trả rc 0. R3 chưa xác định đường xử lý khi nguyên nhân chưa landed chính là CI master đỏ, dù GraphQL đo được.

**Biểu hiện 3. D2b có thể không chạy.**

| `gate_output` | Miễn D2 đúng M | Dấu dương D2b |
|---|---:|---|
| `passed`, đủ nguồn | 0 | Có |
| `passed`, thiếu nguồn | 12 | Không |
| `owner_waived`, thiếu nguồn | 12 | Không |
| `not_measured` | **0** | Không |
| `failed` | **0** | Không |

`_d2b_kiem` trả danh sách rỗng khi trạng thái nằm ngoài `passed` và `owner_waived`. Dòng 232 đòi D2b phải đạt, nhưng vế 2 có thể nhận mốc chưa đo mà không phân biệt `gate_output`.

Đối chứng bổ sung cho kết quả rc 12 khi sai tree D3, sai lease D4 hoặc thiếu biên nhận D5. Miễn D2 không che ba cổng này.

**Đề xuất sửa**

- Tại N8, quy định tập khóa nghiệm thu bắt buộc, trạng thái hợp lệ từng khóa và từ chối mọi mục đỏ, thiếu hoặc chưa đo ngoài phạm vi miễn được quyết định rõ.
- Ghi riêng kết quả gốc CI master, disposition miễn và trạng thái landed. Nêu rõ đường xử lý `landed=false` do CI master đỏ.
- Yêu cầu bằng chứng `D2b ĐẠT` khi D2b bắt buộc. Không suy từ rc tổng.
- Khoá bằng ma trận trên, đặc biệt các ca `N8=failed`, mục ngoài danh sách, thiếu N3 và `gate_output=not_measured`.

Rủi ro khi vá là mở rộng lời miễn của chủ kho sang nghiệm thu hoặc provenance chưa được miễn. Có thể xử lý bằng kiểm cơ học trong hồ sơ điều phối, giữ nguyên cổng sản phẩm.

### D1-F2 — P2 — `dot-bien-khong-khoa-diem-thay`

**Vị trí** `ops/specs/wp2046.md:91,129–130,179–195,208–212,318–323`.

So nguyên cây đã khóa đúng vị trí thay. Cách dựng cây kỳ vọng theo nguyên văn lại không thực thi được trên clone sạch mà đặc tả yêu cầu.

**Tự đo**

| Lệnh hoặc thao tác | Kết quả |
|---|---|
| `git apply ops/specs/wp2046/do/ban-thu.diff` trên B sạch | rc 128, thiếu tệp |
| `python3 -B ops/specs/wp2046/do/dung_m.py <tên>` trên H sạch | rc 2 cả bốn lần |
| Chép `ban-thu.diff` vào clone B rồi thực hiện N4 | Tree `2043e650cc23c300305686f3ca1c4ce6615ac5da`, thêm tệp thứ năm |
| Chép `dung_m.py` vào clone H rồi dựng M_S1 | Tree `8e1078209b691d3c129c6ea7ae5d63a3c1c3a052`, thêm tệp thứ hai |
| Đọc hai hiện vật từ checkout r3 bên ngoài clone | Cả năm tree khớp |

Nguyên nhân là §4 đặt hồ sơ ở nhánh đặc tả riêng. `git add -A` thu cả hiện vật nếu người chạy chép chúng vào cây đo.

Tôi đã dựng độc lập lần thứ hai bằng `git read-tree`, thay đúng sáu câu M1 trong blob, `git hash-object`, `git update-index --cacheinfo` và `git write-tree`. Kết quả cũng khớp 5/5.

Với base đã giao, **các OID kỳ vọng đúng và kết quả thay sáu câu xác định duy nhất**. Lỗi nằm ở trình tự dựng được công bố, đặc biệt khi §7.1 yêu cầu tính lại OID trên base mới.

**Đề xuất sửa**

Tại N3, N4 và §7 bước 1, xác định thư mục hiện vật ngoài clone từ đúng OID đặc tả đã kiểm. Chạy lệnh tương đương sau, với `$DO` là đường dẫn tuyệt đối ấy.

```bash
git apply "$DO/ban-thu.diff"
python3 -B "$DO/dung_m.py" <tên>
```

Hai lệnh thuộc hai bước dựng riêng. Giữ `git add -A`, kiểm tree và cha duy nhất như hiện tại.

Khoá bằng clone sạch không có `ops/specs/wp2046/`, năm OID đúng và trường hợp chép nhầm hiện vật vào cây đo. Tránh lấy script từ nhánh động hoặc để chính hiện vật đo làm thay đổi cây kỳ vọng.

### D2-F1 — P2 — `dong-ky-vong-duong`

**Vị trí** `ops/specs/wp2046.md:139–145,200–202,271–283`, `ops/specs/wp2046/do/kiem_tat_ca.sh:32–34`.

`kiem_out.py` thực hiện đúng ba phép so nguyên văn. Tuy nhiên, cách ghép các phép cho M_S3 chưa chứng minh yêu cầu *output đúng một dòng theo mẫu*.

`--mau … 1`, `--dau 'HONG:' 1` và `--dau 'DO:' 0` vẫn nhận các dòng khác không có hai tiền tố đó.

**Tự đo trên bản sao riêng của cả hai log M_S3.**

| Thay đổi từng log | rc | Tổng |
|---|---:|---|
| Giữ nguyên | 0 | 23/23 |
| Thêm `EXTRA` | **0** | **23/23** |
| Thêm dòng đầu `Traceback (most recent call last):` | **0** | **23/23** |
| Thêm dòng rỗng | **0** | **23/23** |
| Thêm `DO: error` | 1 | 22/23 |
| Lặp dòng HONG | 1 | 22/23 |
| Đổi ID ca | 1 | 22/23 |

Cả hai ca `a123` và `w14` cho cùng kết quả. Hai log gốc đều thực sự chỉ có một dòng hợp lệ.

**Đề xuất sửa**

Bổ sung phép kiểm toàn bộ output cho M_S3 trong `kiem_out.py` và dùng nó ở `kiem_tat_ca.sh`. Có thể bỏ đúng một LF cuối nếu đặc tả cho phép, sau đó kiểm phần còn lại không chứa LF và khớp mẫu đầy đủ.

Khoá bằng cả hai log gốc, dòng thừa trước/sau, dòng rỗng, CRLF, sai ID và trường hợp thiếu LF cuối. Tránh dùng `strip()` vì nó có thể xoá dấu vết của output thừa.

### D3-F1 — P3 — `tra-rc-tsv-khong-khop-khoa`

**Vị trí** `ops/specs/wp2046/do/kiem_tat_ca.sh:6,14–35`, `ops/specs/wp2046.md:272,281–283`.

Hàm `R()` thực sự đọc rc từ TSV. Nó dùng `index($2,k)` và lấy dòng khớp đầu tiên nên có thể nhận rc của một khóa khác hoặc bỏ qua dữ liệu trùng trái nhau.

**Tự đo**

| Dữ liệu TSV của bản sao | rc script | Tổng |
|---|---:|---|
| Giữ nguyên | 0 | 23/23 |
| Đổi rc thật của cả 23 lượt thành 97 | 1 | 0/23 |
| Đổi cả 23 khóa thành khóa cũ nối thêm `4` | **0** | **23/23** |
| Mỗi khóa có hai dòng, dòng đầu đúng và dòng sau rc 97 | **0** | **23/23** |
| Khóa gần giống đứng trước khóa thật mang rc 97 | **0** | **23/23** |
| Đảo thứ tự hai dòng trên | 1 | 0/23 |

Đối chứng riêng cho `m_gate/a123` cũng cho thấy đổi thành `a1234` vẫn đạt. Xóa dòng thật hoặc để rc rỗng làm script trả rc 1.

Xếp P3 vì 29 log và các khóa TSV hiện có đã được kiểm độc lập, đều đối chiếu được. Đây là lỗi của bộ tra rc mới, phạm vi riêng với finding lịch sử D1-F7.

**Đề xuất sửa**

So bằng chính xác cặp `(ban, tep)` hoặc `(ban, ca)` và chỉ nhận khi có đúng một dòng. Truyền tên tệp đầy đủ thay cho chuỗi con. Khoá bằng các trường hợp thiếu, trùng, khác hậu tố và đảo thứ tự trên.

Cần giữ phân biệt giữa ID rút gọn `a123`, `w14`, `l886` của TSV và tên ca đầy đủ của log để tránh làm hỏng ánh xạ hợp lệ hiện nay.

## BẢNG LỚP

Nguồn các lượt được neo như sau.

- L1 — `272bd0f4f053f0d3ca9748ff80026bf734c8d968`
- L2 — `1bca49312332c3dd349de0c848ab9abe5e3faed1`
- L3 — `5ce4da3ae418c24b198ef21e8fa7084144d33f2f`

| `class_slug` | Finding | Mức mở | Nguồn | Cách vá chung và phép kiểm đóng |
|---|---|---|---|---|
| `mien-ci-hau-merge-thieu-neo` | D1-F1 | P1 | L1–L3 | Kiểm toàn bộ nghiệm thu, trạng thái landed, D2b và ma trận miễn |
| `dot-bien-khong-khoa-diem-thay` | D1-F2 | P2 | L1–L3 | Dựng từ nguồn ngoài clone, kiểm năm tree và mọi phản chứng lệch cây |
| `tong-so-khong-chung-minh-ca-dich` | D1-F3 | Đóng | L1–L3 | ID ca, chữ ký lỗi, hành vi âm/dương và skip |
| `mien-thieu-dieu-kien-ghi-ho` | D1-F4 | Đóng | L1–L3 | Neo H/M, quyết định, nhãn, readback và trạng thái thật |
| `doi-base-bo-sot-dau-vao` | D1-F5 | Đóng | L1–L3 | Đổi riêng tài liệu, đo lại theo §7 |
| `lich-do-khong-phan-tang` | D1-F6 | Đóng | L1–L3 | Ca tập trung và lịch ADR-0072 |
| `doi-chieu-thieu-dinh-danh-luot-do` | D1-F7 | Đóng | L1–L3 | Ma trận lịch sử, timeout và 29 log |
| `mo-ta-sai-co-che-chep` | D1-F8 | Đóng | L1–L3 | Vị trí gọi, mode và traceback |
| `khoang-trang-trong-diff-thu` | D1-F9 | Đóng | L1–L3 | Apply và diff-check |
| `goc-tam-lam-do-gia-launcher` | D1-F10 | Đóng | L1–L3 | Gốc sạch, cha, chính TMPDIR và symlink hỏng |
| `dong-ky-vong-duong` | D2-F1 | P2 | L2–L3 | So nguyên văn và kiểm toàn bộ output M_S3 |
| `ruff-delta` | D2-F2 | Đóng | L2–L3 | Phiên bản, rc, dấu dương, cmp và dịch dòng |
| `tra-rc-tsv-khong-khop-khoa` | D3-F1 | P3 | L3 | So khóa chính xác, duy nhất và độc lập thứ tự |
| `ca-test-phu-thuoc-mode-tep-cua-checkout` | — | Không | L1–L3 | Quét AST, đối chứng B/H và bốn mutant |
| `oid-land-va-tran` | — | Không | L1–L3 | Hai OID, ba phép đo hiệu lực, kích thước |
| `pham-vi-va-phan-vai` | — | Không | L1–L3 | Classifier, bốn đường dẫn và authority |
| `phan-loai-windows-m9` | — | Không | L1–L3 | M3 bước 2 và M9 |
| `lich-su-lop` | — | Không | L1–L3 | Đếm Q4, kiểm lịch sử và schema Q5 |

Tổng cộng **18 lớp đã xét, 4 lớp mở, 4 finding mở**. Các biểu hiện cùng cơ chế được ghi chung trong từng finding.

### Lịch sử và điều kiện dừng

Đếm từ hai JSON trước theo ADR-0069 Q4 xác nhận bảng §10 của r3 đúng. Trước lượt này có bốn lớp xuất hiện hai lần và tám lớp xuất hiện một lần.

Sau lượt này, hai lớp sau đạt ba lần xuất hiện.

```text
lop=mien-ci-hau-merge-thieu-neo loai=dac_ta luot=3
lop=dot-bien-khong-khoa-diem-thay loai=dac_ta luot=3
```

Phiên điều phối phải dừng vá, xét lại cách làm và ghi mục sổ `xet_lai_cach_lam` mới neo lượt này theo Q4 và Q6. Phần tự xét lại ghi trước verdict ở §10 không thay được mục sổ neo lượt 3.

Đây là revision thứ ba đã qua review. Nếu cần sửa đặc tả để review revision tiếp theo, áp ADR-0069 Q3, chọn thu hẹp đúng điều kiện của revision thứ tư hoặc tách packet. Giữ lịch sử kế thừa của các lớp đủ điều kiện. Chưa có lớp nào đến lần thứ năm.

## TỰ ĐO

### 1. Preflight

Linux, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, UID 0, umask 022, `core.abbrev=7`.

| Phép đo | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree} origin/master` | 0 | Khớp ba OID |
| `sha256sum ops/specs/wp2046.md` | 0 | Khớp SHA-256 r3 |
| `git show HEAD:ops/specs/wp2046.md \| sha256sum` | 0 | Khớp checkout |
| ADR-0053, `cat-file -e L:path`, `L^1:path`, first-parent | 0/128/0 | Đạt |
| ADR-0055, cùng ba phép đo | 0/128/0 | Đạt |
| `_tinh_lop_tu_write_set` | 0 | Cả bốn tệp `sensitive` |
| `ai-dang-giu` trên clone ref được giao | 0 | Bốn tệp đều `NGƯỜI_GIỮ 0` |
| `git diff --check origin/master HEAD` | 0 | Không lỗi |
| `git diff --check HEAD^ HEAD` | 0 | Không lỗi |

Clone không shallow. Kiểm ref dùng bản sao được giao, chưa xác minh toàn bộ ref GitHub hiện hành. Kết quả người giữ không thay tiền kiểm cấp lease.

### 2. M1, N3 và N4

Quét AST trên base tìm thấy 38 lời gọi chép kèm mode, phân bố 1/29/6/2. Sáu câu M1 khớp nguyên văn, thụt lề 8/4/4/8/12/12. S2a và S2b xuất hiện nguyên dòng tương ứng hai và ba lần.

Đã dựng lại các commit thử bằng hiện vật và metadata cũ sau khi kiểm tree và cha. Mỗi invocation chạy trên clone mới.

```bash
git clone --no-checkout --shared <nguồn> <clone>
git config core.abbrev 7
git checkout --detach <OID>
git apply --check "$DO/ban-thu.diff"
git apply "$DO/ban-thu.diff"
git add -A
git write-tree
git diff --check <base> <H>
```

Với mutant, dùng clone sạch H rồi chạy `python3 -B "$DO/dung_m.py" <tên>`, `git add -A`, `git write-tree`, `git rev-list --parents -n1 M`.

Các lệnh trên rc 0 khi `$DO` trỏ tới hiện vật ngoài clone. Kết quả chạy nguyên văn đường dẫn tương đối đã ghi tại D1-F2.

| Cây | SHA commit thử | Tree tự dựng |
|---|---|---|
| H | `f2650ba24953116b28f63669e93effdc5e3e3341` | `daab5b872678514767275f2dc77d41ff7ec61cd3` |
| M_S1 | `caf25438c15dd87b41a39e565778e5a194e6c1ea` | `9d0f5efe2d774239e09755515df7b7f998863f0a` |
| M_S2 | `9d8e50be128c20c2431981556a5dfa27056ccbf5` | `523aeec52461a7c0a6dadc779e7b013c65c5d87c` |
| M_S3 | `afe08b2337d17d852ef9b3158cfba60b3fada39e` | `78f40dcb91cc82a4efb7fc47c85e02f9ab5a3d04` |
| M_S4 | `4dda9e454aab14e8858d9ee2b2831250d30d8abf` | `eb0dc4d1933b72c65c209ce39b44f51d6afc9809` |

Cả năm tree khớp đặc tả. Bốn mutant đều có đúng một cha là H và đúng một cặp câu thay. H có đúng bốn path, +6/−6, dưới trần ADR-0053.

### 3. N1, N2 và đối chứng base

Áp dụng điều kiện tiên quyết `tempfile.gettempdir()` của r3 ngay trước mỗi lượt. Chỉ chạy `chmod` cho bản `ro`.

```bash
find . -path ./.git -prune -o -type f -exec chmod a-w {} +
capsh --drop=cap_dac_override,cap_dac_read_search,cap_fowner -- \
  -c "PYTHONDONTWRITEBYTECODE=1 python3 <T> <ĐỐI> < /dev/null"
```

`capsh` trong sandbox trả rc 1 do thiếu `CAP_SETPCAP`. Ngoài sandbox, probe bỏ ba capability thành công. Đã loại 18 lượt bị chặn trước khi thực thi do `/tmp/.git`, sau đó đo lại đủ 18 lượt trên clone mới.

| Bộ hoặc ca | B rw | B ro | H rw, N1 | H ro, N2 |
|---|---:|---:|---:|---:|
| idiom, trọn bộ | 0 | 1 | 0 | 0 |
| launcher, `r886_n3` | 0 | 1 | 0 | 0 |
| gate_output, `a123` | 0 | 4 | 0 | 0 |
| gate_output, `w14` | 0 | 4 | 0 | 0 |
| canh_do, trọn bộ | 0 | 1 | 0 | 0 |

N1/N2 tập trung đạt **10/10 lượt**. Idiom 7/7, bỏ qua 0. Canh_do 55/55, 122/122 đột biến đúng lý do. Launcher 1/1 qua, không bỏ qua. Cả bốn output dương của hai ca gate_output đều đúng một byte LF.

### 4. N3 và phản chứng kế thừa

| Mutant | rc | Bằng chứng |
|---|---:|---|
| M_S1 | 1 | Đúng `PermissionError`, hậu tố `cross-review/SKILL.md` |
| M_S2 | 1 | Đúng `r886_n3`, `cong_cu.py`, 0/1 qua |
| M_S3 | 4/4 | Đúng `a123`, `w14`, mỗi output một dòng và đúng hậu tố tệp đánh giá |
| M_S4 | 1 | Đúng YAML, lỗi tại dòng 687 |

Đã dựng lại đúng OID của các phản chứng cũ.

| Phản chứng | Kết quả tự đo |
|---|---|
| `158d02f` | S1 kèm `CONTEXT.md` UTF-16, rc 1 đúng hậu tố. Tree `9f0fa7b…` lệch M_S1, bị loại. |
| `7ddbc79` | S2b sai vị trí, rc 1 tại `bash_nen.py`. Tree `5a797dd…` lệch H. |
| `fcc0dbb` | Dòng `#` nằm trong token `STRING`, AST đổi, ca đích rc 0. Tree `4d968ff…` lệch H. |
| `18caff2` | Token `COMMENT`, AST giữ nguyên, ca đích rc 0. Tree `9ff4049…` lệch H, `cmp` rc 1. |
| `b76b460` | Cùng hậu tố YAML nhưng lỗi tại 689. Tree lệch M_S4. |
| `dd40520` | Đổi thêm mode. Tree lệch H. |
| `577fe7e` | Hai ca đích rc 0/0, tree lệch M_S3. |
| `9c06881` | Hoàn nguyên S2b, rc 1 tại `bash_nen.py`, tree lệch M_S2. |
| `8f5b480` | Chỉ đổi tài liệu, idiom rc 1, 6/7. §7 bước 1 yêu cầu đo lại. |

### 5. Bộ kiểm output

Chạy `python3 -I kiem_out.py OUT RC_THUC RC_KY_VONG …`.

| Phản chứng | rc |
|---|---:|
| RC rỗng | 2 |
| Tệp không tồn tại | 2 |
| CRLF so với nguyên dòng LF | 1 |
| Dòng cuối không LF, nội dung đúng | 0 |
| Lặp dòng khi yêu cầu đúng một | 1 |
| Mẫu có phần giữa rỗng | 1 |
| Mẫu đúng, không LF cuối | 0 |
| `--chi-lf` với đúng LF | 0 |
| `--chi-lf` với CRLF, rỗng, `x`, hai LF | 1 từng trường hợp |
| UTF-8 không hợp lệ | 2 |

`grep -c '^[HONG:'` trả rc 2 trên cả ba log. Phép so tiền tố nguyên văn cho đúng 2/0/2 dòng trên `ro`, `thu-ro`, `m_gate`.

`bash kiem_tat_ca.sh` trên hiện vật gốc trả rc 0, `TONG: 23/23`. Output khớp từng byte với `kiem_tat_ca.txt`, SHA-256 `65ecbfeb8d3afefd8ae5549a1d7770251f123638706233bdb6c4ddf64beeb24e`.

Đối chiếu độc lập toàn bộ **29/29 log** đạt. Script tổng hợp chỉ xét 23 lượt. Sáu lượt còn lại gồm bốn log nền `rw` và hai mutant trọn bộ M_S2/M_S3.

### 6. N5, Windows và M9

`python3 -m ruff check --select F --output-format concise <bốn tệp>` trả rc 1 ở cả B và H, cùng năm F841.

`cmp` trả rc 0. SHA-256 chung `4a96a8ccfaaa9e6d1ee3b1efc4a0ff6bfd8bbc705626ff4dc3472cd59327bb39`.

Probe hợp đồng Ruff của `ci_dang_ky_test.py` trả ba kiểm tra, không lỗi. Bare lint đỏ tuyệt đối, delta 0.

**Windows theo ADR-0060 M3**

1. Không thuộc làn lưu trữ M8.
2. Diff mã chạm `.claude/dev/**`, nên `required`. Dừng tại bước 2.

Diff nhánh đặc tả cũng khớp bước 2 vì có tệp shell. `_phan_loai_windows` trả `required` cho cả hai diff. `_cham_m9` trả `True` cho cả hai.

N6/N7 đã quy định đủ cơ chế xác nhận miễn đúng H, điều kiện ghi hộ và readback. Không yêu cầu đo Windows hoặc full mutant audit tại lượt này. Chưa có H thực tế để xác minh lời miễn bền. N8 còn D1-F1.

### 7. Tổng hợp bằng chứng và giới hạn

- **passed** — M1, N1/N2 tập trung, năm invocation âm N3, năm OID cây dựng độc lập, N5 theo delta, 29 log gốc, kiểm schema verdict.
- **failed** — lệnh N3/N4 theo đường dẫn tương đối, các phản chứng nhận sai output và khóa TSV, kiểm phạm vi miễn D2 chưa đủ. Bare Ruff rc 1 ở cả hai phía.
- **skipped** — không có ca đích tự chạy bị bỏ qua. Hai ca bỏ qua trong launcher trọn bộ chỉ thuộc log được giao.
- **not_run** — trọn bộ hai bộ chậm, Windows, full mutant audit, CI PR, CI hậu merge và selftest toàn kho.
- **not_measured** — authority thực tế của H/M tương lai, toàn bộ ref GitHub hiện hành và model/effort phục vụ theo receipt.

Đã xác minh lại mã thoát, SHA, tree và băm output của **47 lượt tự đo**. Evidence lưu tại `/tmp/wp2046-d3/`, gồm `measured.tsv`, `shipped.tsv`, `build.log`, `tree.log`, `gates.log`, `d5.log`, `logs.out` và `tsv.log`.

Snapshot đầu/cuối khớp, `cmp` rc 0. HEAD, tree, index, nội dung và mode tracked không đổi. Danh sách untracked và ignored không có delta quan sát được. Đã dọn toàn bộ clone tạm. Kiểm tra cuối ngoài sandbox xác nhận `/tmp/.git` vắng mặt, `ls` rc 2, `lexists=False`.

## BẢN GHI VERDICT

`/tmp/wp2046-d3/dac_ta-3.json`

SHA-256 `a604b9fc4465c641db1025192878dca643e74eeabfbd2e8ee7145c1a50099d85`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2046-d3/dac_ta-3.json --truoc ops/specs/wp2046/review/verdict_lop/dac_ta-2.json

kiem-verdict HỢP LỆ: wp2046 dac_ta-3 ket_luan=changes_requested
rc=0
```

JSON có sáu đối chiếu, ba finding mang sang, một finding mới và bảy dòng bảng lớp theo ADR-0069 Q5. Bảng báo cáo gồm đủ 18 lớp đã xét.

KET_LUAN: request_changes

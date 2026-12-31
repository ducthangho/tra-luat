# REVIEW ĐẶC TẢ wp2210 r3 — Lượt 3

**Đề nghị `request_changes` và dừng cứng wp2210 theo ADR-0069 Q4.** Còn 5 finding thuộc 5 lớp, gồm 3 P2 và 2 P3. Lớp `doi-chung-va-do-phu-r1` đã xuất hiện lần thứ năm.

M1 cho kết luận đúng trên toàn bộ đồ thị đã đo trong phạm vi bảo đảm. Tiêu chí nghiệm thu (g) vẫn nhận một lượt có năm đột biến bị bỏ qua.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đã đối chiếu r2 tại `81a7a1287e7c63a34cfb28f42f30af3a91895207` với r3 tại `c14ec5f29ec7e8d4f0400fe020c62becfc3a0c84`.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F38 | **ĐÃ VÁ THẬT** | (h) nhận đúng `SONG,SONG → SONG,GIET`. Từ chối COUNT=0, `BO_QUA`, `TIN_DUNG_GIA` và thiếu ID. F41 là biểu hiện khác của cùng lớp tại (g). |
| F39 | **VÁ SINH LỖI MỚI** | Bốn điểm cũ đã sửa. Việc tách nhóm `GIT_ICASE_PATHSPECS` tạo ra bốn trạng thái nhưng lời dẫn vẫn ghi ba. Còn sai khác về số dòng và độ phủ A9. |
| F40 | **ĐÃ VÁ THẬT** | `doi_chung.py` dọn hết hai bản sao và các kho fixture trên mọi đường đã thử. F44 cùng lớp nằm ở lệnh (g). |

### F38 — Chạy lại phản chứng

Tôi dựng lại A19 và A20 trên bản sao M1, dùng bộ chấm gốc và thay đổi có kiểm soát kết quả A19 dưới đột biến.

| Kết quả | Script r2, rc | Script r3, rc | r3 trên `f2745ad`, rc |
|---|---:|---:|---:|
| Đối chứng đúng, COUNT=1 | 0 | 0 | 0 |
| COUNT=0, cả hai ca chết | 1 | 1 | 1 |
| `BoQua` có nguyên nhân `OSError` | 0 | 1 | 1 |
| CLI sập, `TIN_DUNG_GIA` | 0 | 1 | 1 |
| Thiếu khóa A19 trong kết quả | 0 | 1 | 1 |

Tự kiểm `--tu-kiem` đạt 8/8. Tôi còn thử ba kết quả âm tại cả bốn vị trí của cặp kết quả nền và đột biến. Đủ 12/12 trường hợp bị từ chối.

### F39 — Bốn biểu hiện cũ

- A19(ii) thực sự dùng chỉ số 10. `chi_giu_mot_chu_so` cho lượt (i) rc 0, lượt (ii) rc 12 tại `ls-remote`.
- R3 có đúng 41 ID qua `ca_dang_ky` và `chia`. Bỏ A20 khỏi hiện vật mảnh làm `lenh_gom` trả rc 1.
- A13(ii) bắt được `danh_sach_cu`, `bo_sach_tip`, `giu_bien_git` và `bo_sach`.
- So cây `d45294a` với HEAD xác nhận `doi_chung.py` và `doi_chung_tu_kiem.log` là hai tệp mới.

### F40 — Đếm hiện vật còn lại

| Phép đo trong `TMPDIR` riêng | r2 | r3 |
|---|---:|---:|
| `dc2210-*` sau đối chứng đúng | 2 | 0 |
| `.git` sau đối chứng đúng | 5 | 0 |
| `dc2210-*` sau từng phản chứng âm | 2 | 0 |
| `.git` sau từng phản chứng âm | 4–5 | 0 |

Mỗi tiến trình vẫn có một `tl-doctor-*` của bộ test nền, đúng giới hạn đã khai.

### Ba finding của wp2206 r3

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F29 | **ĐÃ VÁ THẬT** | (g) rc 0, 19/19, `TỔNG: ĐẠT`, 31 lượt. Cô lập khi vào `doi` làm `git add -A` rc 128 trước callback. Cô lập trước `_k2g_chay` cho A1 đạt và hoàn nguyên môi trường. |
| F33 | **ĐÃ VÁ THẬT** | Đột biến cũ giữ COUNT sai chết ở kiểm kho nông. Hai đột biến mới chết tại `ls-remote`. A20 sống dưới COUNT=1 và chết dưới COUNT=0. |
| F36 | **ĐÃ VÁ THẬT** | Bỏ sạch riêng tại `cat-file`, `merge-base`, `ls-tree` tip lần lượt cho 20/20, 19/20, 19/20 ca đạt. A11 và A13 bắt đúng hai lời gọi sau. Hai đột biến giữ riêng namespace và shallow đều đổi màu. |

## FINDINGS

### F41 — P2 — `doi-chung-va-do-phu-r1`

**Tiêu chí (g) cho đạt khi năm đột biến bị bỏ qua.**

Vị trí `ops/specs/wp2210.md:302–308`, `do/tt_manh.py:23–28`, `.claude/dev/packet_loop_test.py:12815,12912–12918,16358–16360`.

Dòng `BỎ QUA: 0` chỉ đếm lượt nền. `luot=31` đếm số lần gọi bộ chạy đột biến. Bộ chấm hiện hành không cộng `BoQua` của nhóm K2 vào tổng lỗi, đồng thời không in `ok` cho đột biến ấy.

Trong bản sao thử nghiệm, tôi cho A11 ném `BoQua` có nguyên nhân `OSError` riêng khi chạy đột biến trong môi trường (g).

```python
if os.getenv("GIT_NAMESPACE") == "previous" and c.script != CANONICAL:
    raise BoQua("đối chứng bỏ qua khi chạy đột biến") from OSError("fixture")
```

Kết quả trên cả hai mốc Git:

```text
nền: 19/19 đạt · BỎ QUA: 0
TỔNG: ĐẠT
TT_MANH: rc=0 ca=19 dot_bien=31 luot=31
```

Rc 0, đủ ba dòng mà (g) đòi. Tuy nhiên chỉ **26/31** đột biến có `ok`. Năm đột biến có dòng `BỎ QUA` là `bo_sach`, `bo_sach_merge_base`, `bo_sach_nong`, `giu_bien_git`, `giu_git_shallow_file`.

Cùng bản thử trên base vẫn đạt ba diff, điều kiện (d)–(f) và (h). Như vậy toàn bộ tám điều kiện có thể đạt dù thiếu bằng chứng dương.

Đây là lỗ của tiêu chí đọc log. Bộ chấm đã báo chính xác việc bỏ qua, khác cơ chế ngoại lệ thường bị chấm `GIET` đã giao #2201.

**Đề xuất cho packet kế nhiệm.** Bổ sung vào (g) phép so đủ tập tên `ok`, tái dùng tệp kỳ vọng hiện có.

```bash
grep '^k2g2210_' "$DO/ky_vong_ok.txt" |
  grep -vx 'k2g2210_bo_cau_chan' > ok_g.txt

grep -oE '^  ok  k2g2210_[^ ]+' tt_bien.log |
  awk '{print $2}' | sort | diff - ok_g.txt
```

Tôi đã thử phép so này.

| Bản thử | Base | `f2745ad` |
|---|---:|---:|
| M1 đúng, 31 `ok` | 0 | 0 |
| A11 bị bỏ qua, 26 `ok` | 1 | 1 |

Giữ phép kiểm tập tên để tránh lỗi bù số bằng một dòng trùng. Không cần sửa bộ chấm chung.

### F42 — P2 — `dieu-kien-dung-som`

**Đặc tả đặt sai điều kiện dừng cứng theo tỷ lệ hội tụ.**

Vị trí `ops/specs/wp2210.md:371–382`, đối chiếu `docs/adr/0069-dung-som-vong-va.md:65–76`.

Dòng 381 khẳng định tỷ lệ lượt 2 → 3 dưới 50% cũng là dừng cứng, ngay sau khi ghi lượt trước đạt 50%.

Q4 mục 4 đòi **hai chuyển tiếp liên tiếp đều dưới 50%**.

| Hai tỷ lệ | Dừng theo Q4 mục 4 |
|---|---|
| 50%, 33,33% | Không |
| 50%, 0% | Không |
| 0%, 40% | Có |

Tự đếm JSON xác nhận wp2210 lượt 1 → 2 là 1/2, còn wp2206 là 0/5 rồi 2/5.

**Đề xuất.** Bỏ lời diễn giải sai ở mục 7, dẫn trực tiếp Q4 và ghi riêng tỷ lệ quan sát được. Kiểm các biên trên, đặc biệt giá trị đúng 50%. Tránh gộp tín hiệu hội tụ với trần revision hoặc lần xuất hiện thứ năm.

Lượt này thực tế vẫn dừng cứng do F41.

### F43 — P2 — `neo-so-xet-lai-cach-lam`

**Hai comment được mục 7 nhận là mục sổ không đáp ứng ADR-0069 Q6.**

Vị trí `ops/specs/wp2210.md:369,380`, ADR-0069 Q6 và ADR-0067 mục Sổ quyết định uỷ quyền.

Tôi đọc trực tiếp bốn comment của #2210 qua GitHub API, cắt chữ ký tự nối theo ADR-0067, phân tích khối YAML và đối chiếu tập khóa.

| Comment | Số khóa | `phep_do` hợp lệ | `can_cu` có vai `review` |
|---|---:|---|---|
| [8247734818](https://github.com/ducthangho/tra-luat/issues/2210#issuecomment-8247734818) | 6/12 | Không | Không |
| [8248091032](https://github.com/ducthangho/tra-luat/issues/2210#issuecomment-8248091032) | 7/12 | Không | Không |

Cả hai thiếu 10 khóa bắt buộc, gồm `schema`, `packet`, `revision`, `sha`, `spec_sha256`, `phep_do`, `kiem_e`, `nguoi_quyet`, `hoan_tac`, `luc`. Cả hai có văn xuôi dư ngoài khối YAML và không có chuỗi neo `lop=… loai=dac_ta luot=…` theo Q6.

Thời điểm đăng nằm trong cửa sổ tương ứng và `updated_at` bằng `created_at`. Các điều kiện hình dạng và nội dung vẫn không đạt.

Quét thêm [comment dừng của #2206](https://github.com/ducthangho/tra-luat/issues/2206#issuecomment-8244576923) cho thấy `loai: dung_cung`, cũng không phải mục sổ `loai: khac` mà Q3 quy định cho quyết định tách.

**Đề xuất.** Phiên điều phối ghi nhận thiếu hụt lịch sử và dùng đúng schema cho quyết định tiếp theo. Kiểm đủ 12 khóa, kiểu, vai bằng chứng, neo từng lớp, thời gian và văn bản ngoài khối. Không sửa hoặc ghi lùi thời điểm comment để hợp thức hóa các lượt cũ. Q6 không cho một comment đăng sau lượt kế tiếp thay thế mốc đã mất.

### F39 — P3 — `moc-do-va-bo-dem`

**Lời khai số lượng và độ phủ còn không đồng bộ.**

Vị trí `ops/specs/wp2210.md:17,193,217–219,392–396`.

| Lời khai | Kết quả tự đo |
|---|---|
| Dòng 17 ghi bốn dòng tổng | Năm dòng vật lý, gồm một dòng nền, hai dòng đỏ, một dòng tổng và một dòng `TT_MANH` |
| Dòng 193 ghép `bo_graft_file` với cả ba lượt A9 | Chỉ lượt (i), (ii) đổi màu khi chạy riêng |
| Dòng 392 ghi ba trạng thái | Liệt kê bốn nhóm (a), (b), (c), (d) |

Phản chứng A9 qua `_k2g_chay`:

| Đột biến | A9(i) | A9(ii) | A9(iii) |
|---|---|---|---|
| `bo_graft_file` | GIẾT | GIẾT | **SỐNG** |
| `uu_tien_graft_thua_ke` | SỐNG | SỐNG | GIẾT |
| `bo_sach` | GIẾT | GIẾT | GIẾT |

Ở A9(iii), bước lọc trước đó đã loại `GIT_GRAFT_FILE` thừa kế. Bỏ riêng phép đặt `os.devnull` vẫn đọc đồ thị thật vì không có `info/grafts`. K2 trả rc 12 với đủ `phai2`.

Khi chạy chung, `bo_graft_file` đã bị giết ngay ở lượt (i). Vì vậy ghi nhận theo ID đúng, lời khai theo từng lượt chưa đúng.

Ngoài ra, dòng 17 ghi giờ đo `07:58Z` trong khi commit r3 có cả author date và committer date `07:55:31Z`. Tôi tái lập được kết quả đo, chưa xác minh được thời điểm đã khai.

**Đề xuất.** Đồng bộ số trạng thái, phân biệt số dòng với nhóm kết quả, ghi chính xác lượt phân biệt từng đột biến và neo thời gian theo log thật. Kiểm riêng từng lượt trước khi kết luận độ phủ. Tránh suy độ phủ toàn bộ lượt con từ một dòng `ok` của ID chung.

### F44 — P3 — `don-thu-muc-tam`

**Lệnh (g) vẫn để lại thư mục tạm.**

Vị trí `ops/specs/wp2210.md:304`.

`GIT_INDEX_FILE="$(mktemp -d)/khong/index"` mất đường dẫn thư mục vừa tạo sau khi lệnh kết thúc.

Tôi chạy với `TMPDIR` riêng trên cả base và master mới. Mỗi lượt còn đúng một thư mục `tmp.*` rỗng ngoài `tl-doctor-*`.

**Đề xuất.** Giữ đường dẫn trong biến và dọn bằng `trap` trong subshell. Tôi đã thử cách này trên bản mô phỏng master mới, còn 0 thư mục `tmp.*`. Thử riêng các đường thoát 0, 1 và 12 đều giữ nguyên rc. Cần giữ thư mục con `khong` ở trạng thái chưa tồn tại để không làm yếu phản chứng F29.

## BẢNG LỚP

Tôi tự đếm 15 JSON của năm packet tiền nhiệm và hai JSON trước của wp2210. Áp Q3 tại từng lần chuyển packet, mỗi lớp chỉ tính một lần trong một lượt không approve.

Nguồn lịch sử lần lượt là `3f96807`, `f180b70`, `7c6b1b3`, `6ff981d`, `d45294a`, `afddae0` và `37dae1e`.

| `class_slug` | 2182 | 2191 | 2196 | 2200 | 2206 | Vào 2210 | L1 | L2 | L3 | Trạng thái |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `doi-chung-va-do-phu-r1` | 3 | 5 | 5 | 3 | 5 | 2 | 3 | 4 | **5** | F38 đóng, F41 P2 |
| `moc-do-va-bo-dem` | 3 | 5 | 4 | 4 | 5 | 2 | 2 | 3 | **4** | F39 P3 |
| `don-thu-muc-tam` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | **2** | F40 đóng, F44 P3 |
| `dieu-kien-dung-som` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **1** | F42 P2 |
| `neo-so-xet-lai-cach-lam` | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | **1** | F43 P2 |
| `neo-va-ngu-nghia-dot-bien` | 1 | 3 | 5 | 5 | 5 | 2 | 3 | 3 | 3 | F37 đóng |
| `k2-nguon-goc-nhanh-dich` | 3 | 5 | 3 | 2 | 4 | 2 | 2 | 2 | 2 | Giới hạn #2197 |
| `phan-chung-kiem-tra-chung` | 3 | 5 | 2 | 4 | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `dieu-kien-va-dau-ra-ca-comment` | 2 | 5 | 5 | 3 | 2 | 2 | 2 | 2 | 2 | Nợ #2201 |
| `k2-lich-su-theo-duong-dan` | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `muc-tieu-va-pham-vi` | 1 | 0 | 0 | 0 | 2 | 2 | 2 | 2 | 2 | Không phát sinh |
| `tuong-thich-gop-comment` | 3 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | Ngoài phạm vi |
| `ke-thua-lop` | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | Không kế thừa |

Hai lớp `mien-sai-moc-va-neo`, `tham-quyen-cong-merge` từng xuất hiện một lần ở wp2182. Không kế thừa.

Mục 7 khai đúng chín lớp kế thừa.

### Phép kiểm đóng lớp

| Lớp đang mở | Cách vá chung và điều kiện đóng |
|---|---|
| `doi-chung-va-do-phu-r1` | Đòi bằng chứng dương từng đột biến ở mọi lượt bắt buộc. Từ chối bỏ qua, thiếu ID, tín dụng giả. |
| `moc-do-va-bo-dem` | So số đếm, từng lượt gọi, từng tên và nguồn log với hiện vật thật. |
| `don-thu-muc-tam` | Dọn theo vòng đời phép đo, kiểm số thư mục trên cả đường thành công và thất bại. |
| `dieu-kien-dung-som` | Đối chiếu từng ngưỡng với Q4, thử đúng biên 50% và hai chuyển tiếp liên tiếp. |
| `neo-so-xet-lai-cach-lam` | Kiểm đủ Q6 trên comment đã đọc lại, tách bằng chứng lịch sử thiếu khỏi quyết định mới. |

**Hội tụ theo lớp**

- Lượt 1 → 2 đạt 1/2 = 50%.
- Lượt 2 → 3 đạt 0/3 = 0%. F38 và F40 đã đóng từng finding, nhưng hai lớp tương ứng vẫn còn F41 và F44.
- Hai lớp mới là `dieu-kien-dung-som` và `neo-so-xet-lai-cach-lam`.

**Dừng cứng theo Q4 mục 3** vì `doi-chung-va-do-phu-r1` đạt lần 5. Tỷ lệ hội tụ riêng chưa tạo hai chuyển tiếp liên tiếp dưới 50%.

Theo Q3 mục 2, wp2210 dừng, không review tiếp và không merge. Việc còn lại chuyển sang packet kế nhiệm. Không ghi sổ để tiếp tục vá wp2210.

## TỰ ĐO

### 1. Định danh và preflight

| Trường | Kết quả |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2210-spec-r1` |
| `reviewed_sha` | `c14ec5f29ec7e8d4f0400fe020c62becfc3a0c84` |
| Tree | `b0b01300f8c47277dca9d9826b542ed03c31252f` |
| Base | `f99f9a6e69b9ecd56f935a75f0cb0c349a645b57` |
| Base tree | `6585b2c173cc7626cbdfff3a149b4f53e2ca983c` |
| Blob đặc tả | `91989bbbc74e86a238fa38734a7736c34d86bc5d` |
| SHA-256 | `c1e8b783cf0bd3415794af10a65f44b5659a9e395af4ee4cd0f38b0823b02d47` |
| Revision | 3, `proposed`, chưa có generation thi công |
| Review Class | `sensitive`, classifier xác nhận |
| Reviewer | `openai_codex / codex_cli / machine` |
| Model family | `openai` |
| Session | `01a2cb18-ed03-7573-94be-5492a8d206ac` |
| Run | `c965c95e` |
| Model/effort phục vụ | `KHONG_DO_DUOC` từ receipt hoàn tất |
| Môi trường | Linux, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, `core.abbrev=7` |
| Sandbox | `workspace-write`, checkout được đối xử chỉ đọc |

Kiểm băm trước khi đọc đặc tả. Blob HEAD và tệp tại chỗ khớp nhau. Merge-base đúng base được giao.

Write set thi công dự kiến gồm `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py`. Diff ba tệp mã được giao đọc giữa base và HEAD rỗng, rc 0.

Đã chạy hai phép đối chiếu lịch sử:

```bash
git diff refs/remotes/origin/ops/wp2206-spec-r1:ops/specs/wp2206.md HEAD:ops/specs/wp2210.md
git diff 81a7a12 HEAD -- ops/specs/wp2210.md ops/specs/wp2210/do
```

Cả hai rc 0. Băm năm revision lịch sử ở mục 10 đều khớp. Hai OID kích hoạt ADR-0053 và ADR-0055 qua đủ ba phép xác minh.

### 2. Nền và master mới

Fetch thành công trong clone riêng, rc 0.

- Master `f2745ad606ee57d4f5b1373d442837b263d1bc08`.
- Tree `f6fb7628d85a5519f05417dfdd670394c010e65b`.
- Base là tổ tiên, `merge-base --is-ancestor` rc 0.
- Diff chỉ có `packet_loop_test.py`, +277/−32.

Chạy `python3 "$DO/tt_manh.py" k2g2156_` và ba lệnh diff nguyên văn mục 5.

| Phép đo | Base | Master mới |
|---|---:|---:|
| Rc `tt_manh.py` | 1 | 1 |
| Nền | 22/22 | 22/22 |
| Bỏ qua | 0 | 0 |
| Đột biến / lượt | 34/34 | 34/34 |
| `TỔNG: 2 lỗi` | Có | Có |
| Diff bản kê | rc 1, 87 dòng | rc 1, 87 dòng |
| Diff đỏ | rc 0, 0 dòng | rc 0, 0 dòng |
| Diff `ok` | rc 1, 34 dòng | rc 1, 34 dòng |

Hai đột biến đỏ đúng nguyên văn:

- `k2g2156_bo_loc_event`
- `k2g2156_bo_schema_prs`

Chạy lại `dung_ky_vong.py` ngoài checkout rồi `cmp` từng tệp, cả ba rc 0. Bản kê có 41 ca, 64 đột biến, 64 dòng đối chứng, 0 dòng đối chứng vắng. Danh sách `ok` có 62 tên.

Lời khai về kết quả đo lại trên master mới đúng. Số liệu lịch sử 150 commit thay đổi theo ref như dự kiến.

### 3. Mô phỏng M1 qua `_k2g_chay`

Tôi dựng M1 trong bản sao tạm, giữ luồng `_c1106`, `_k2g_chay`, `chay_suite` và bộ chấm hiện hành. Đăng ký đủ 19 ca mới và 32 đột biến theo bảng mục 5.

Ký hiệu W là rc 12 với `phai2="tệp workflow đã đổi trên master"`. B là rc 12 với `phai2` báo workflow vắng tại `base.sha`. Đ là rc 0 với chuỗi đạt và không có `K2 CI`.

| Ca | Kết quả từng lượt | Đột biến đích đổi màu |
|---|---|---:|
| A1 | Đ | 1/1 |
| A2 | W | 1/1 |
| A3 | W | 1/1 |
| A4 | Đ | 1/1 |
| A5 | W | 1/1 |
| A6 | W | 1/1 |
| A7 | W | 1/1 |
| A8 | Đ | 1/1 |
| A9 | W, W, W | 3/3 |
| A10 | W, W | 5/5 |
| A11 | W | 5/5 |
| A12 | B | 1/1 |
| A13 | W, W | 5/5 |
| A14 | Đ, Đ | 2/2 |
| A15 | W, W | 2/2 |
| A16 | Đ | 1/1 |
| A17 | W | 1/1 |
| A18 | W, W | 5/5 |
| A19 | Đ, Đ | 3/3 |
| A20 | Đ | 1/1 |

Đủ **28 lượt fixture, 20 ID và 42/42 quan hệ đột biến–ca đích**. Từng mỏ neo mới xuất hiện đúng một lần trong M1 mô phỏng.

Ở A18, dưới đột biến đọc nhầm tip, K2 cho qua đúng thiết kế. K0 có thể tiếp tục làm CLI trả rc 12. Việc đòi đúng chuỗi K2 và `phai2` vẫn phát hiện được sai khác.

Lần dựng thử đầu của tôi làm A5 đỏ khi checkout lại nhánh `pr` sau thay đổi mode. Tôi bỏ thao tác checkout thừa trong fixture tạm, đo lại toàn bộ nhóm và xác nhận `chi_blob` chết đúng tính chất cần kiểm.

### 4. Tám điều kiện và R1

| Điều kiện trên M1 mô phỏng | Base | Master mới |
|---|---|---|
| (a)–(c), ba diff | 0/0/0 | 0/0/0 |
| (d) nền | 41/41, bỏ qua 0 | 41/41, bỏ qua 0 |
| (e) tổng | 2 lỗi | 2 lỗi |
| (f) `TT_MANH` | rc 1, 41/64/64 | rc 1, 41/64/64 |
| (g) môi trường có biến | rc 0, 19/19, 31/31 | rc 0, 19/19, 31/31 |
| (h) đối chứng | rc 0 | rc 0 |

R1 đạt trong mô phỏng. Đủ 22 ca cũ, 30 đột biến cũ `ok`, gồm cả bốn mỏ neo đổi, và hai dòng đỏ cũ khớp nguyên văn.

Phản chứng F41 cho thấy tám điều kiện trên vẫn chưa đủ để chứng minh mọi lượt bắt buộc thực sự được chấm.

### 5. Môi trường dựng sẵn và phản chứng độc lập

`moi_truong_sach.sh` rc 0 với cấu hình Git toàn cục cô lập. Lần đầu dùng cấu hình máy gặp lỗi ký commit fixture, rc 128. Tôi đo lại trong thư mục mới với `GIT_CONFIG_GLOBAL=/dev/null`.

| Phép đo | Thừa kế | Môi trường M1 |
|---|---|---|
| Graft tại gốc | 1 | 2 |
| Graft tại worktree/sub | 1 | 2 |
| Graft ngoài kho | 1 | 2 |
| Replace cha M | 1 | 2 |
| Replace với `core.useReplaceRefs=true` | — | 2 |
| Replace cây B | Cây thay thế | Cây thật |
| Shallow thừa kế | true, 1 | false, 2 |
| Namespace | B | M |
| `GIT_DIR` | B | M |

**Phản chứng độc lập thứ nhất.** Trên A18, đặt `GIT_CONFIG_PARAMETERS` với `remote.origin.uploadpack` chọn namespace x. M1 đọc tip B và cho qua. Bỏ riêng `GIT_CONFIG_PARAMETERS` khôi phục kết luận chặn. Trường hợp này thuộc #2197 theo quyết định chủ kho, không tính finding.

**Phản chứng độc lập thứ hai.** Giữ riêng `GIT_OBJECT_DIRECTORY` hoặc `GIT_GLOB_PATHSPECS` trong môi trường M1, cả 28 lượt fixture hiện tại vẫn cho kết luận cũ. Khi đặt thêm biến tương ứng, biến thể sai đổi kết quả kiểm kho hoặc `ls-tree`, còn M1 giữ đúng kết luận. Giới hạn lọc từng tên này đã khai ở mục 8.

Bỏ riêng `GIT_CONFIG_PARAMETERS`, `GIT_CONFIG_GLOBAL` hoặc `GIT_SSH_COMMAND` cũng không bị 20 ca hiện tại bắt. Không ghi nhận chúng thành finding mới trong phạm vi đã giao.

### 6. Các phép đo bổ sung

| Lệnh / phép đo | Kết quả |
|---|---|
| `k2_giao.py` với bốn cấu hình | rc 0 cả bốn. 2.250 bộ, giao hai lệnh lệch 0, lệnh gộp lệch 446 |
| `k2_canh.py` | rc 0, 30/30, đủ 16 đột biến đổi màu |
| `k2_lich_su.py` trên base | rc 0, 150 commit, 50/17/17, lệch 33 |
| `k2_lich_su.py` trên master mới | rc 0, 150 commit, 49/16/16, lệch 33 |
| R3 mô phỏng đủ 16 mảnh | rc 0 trên cả hai mốc |
| R3 mô phỏng thiếu A20 | rc 1 trên cả hai mốc |
| R3 mô phỏng `bo_qua/skipped` | rc 0, `GOM: KHÔNG ĐO` |
| `doctrine-scan --root .` | rc 0, 21 tệp, 0 lỗi |
| `adr-song --root .` | rc 0, 72/72 |
| `git diff --check 81a7a12 HEAD` | rc 0 |
| `git diff --check` riêng wp2210 so base | rc 0 |
| `git diff --check origin/master HEAD` | rc 2, khoảng trắng cuối dòng tại báo cáo wp2206 lượt 1 dòng 273 |
| Ruff `--no-cache --select F` | rc 1 trên cả hai mốc. F841=3, F401=8, F541=2, F811=3 |

Ba ca hiện hành `cong_c_k6_diff_loi`, `cong_c_d3_git_loi`, `cong_c_k1_git_loi` đều đạt trong mô phỏng.

Bản mô phỏng cuối có hai tệp, +272/−19. Đây là phép thử tính khả thi của R2. R2 trên mã thi công thật chưa đo.

### 7. Windows và giới hạn bằng chứng

**Windows `required` theo ADR-0060 M3.**

1. Diff không thuộc làn lưu trữ M8.
2. Diff có `moi_truong_sach.sh` và mã Python thuộc diện M3. Write set thi công cũng chạm `.claude/dev/**`. Dừng tại bước 2.

Classifier `_phan_loai_windows` trả `required` và `_cham_m9` trả `True` trên cả phạm vi từ base, từ `d45294a` và từ r2.

| Trạng thái | Phạm vi |
|---|---|
| `passed` | Định danh, băm, chín lớp kế thừa, phép giao, ba tệp kỳ vọng, M1 mô phỏng, R1, R3 mô phỏng, phản chứng đóng F38 và F40 |
| `failed` | F39, F41–F44, hai đột biến nền đã khai, Ruff nền, `diff --check` toàn nhánh |
| `skipped` | 0 ca trong lượt chuẩn. Năm đột biến bị bỏ qua có chủ đích trong phản chứng F41 |
| `not_run` | Windows thật, full mutant audit, selftest trọn bộ, CI GitHub, R2 và Ruff trên mã thi công thật |
| `not_measured` | Model/effort phục vụ từ receipt hoàn tất, thời điểm thực tế của phép đo ghi `07:58Z`, xác thực GitHub qua chính script môi trường M1 |

Không đăng GitHub. Đã dọn toàn bộ bản sao và fixture tạm của lượt này. `/tmp/.git` là mount `tmpfs` chỉ đọc có sẵn từ đầu và vẫn rỗng.

HEAD, tree, SHA-256 đặc tả và băm tập tệp tracked đầu–cuối khớp nhau. Không có delta tracked, untracked hoặc ignored quan sát được tại hai mốc.

## VERDICT MÁY ĐỌC

Đã ghi `/tmp/wp2210-d3/dac_ta-3.json`, 3.103 byte.

SHA-256 `0c75fd70c28ab1b7ffcec0b5c597d4f8aa7b3cf935fa6425303d3cfdd2679d3a`

```bash
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2210-d3/dac_ta-3.json --truoc ops/specs/wp2210/review/verdict_lop/dac_ta-2.json
```

```text
kiem-verdict HỢP LỆ: wp2210 dac_ta-3 ket_luan=changes_requested
```

**Rc 0.** Tổng cộng 0 P0, 0 P1, 3 P2, 2 P3. Dừng cứng theo ADR-0069 Q4 mục 3.

KET_LUAN: request_changes

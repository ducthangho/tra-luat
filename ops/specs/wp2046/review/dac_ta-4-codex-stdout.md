# REVIEW ĐẶC TẢ wp2046 — lượt 4

**Đề nghị sửa.** Còn 6 finding mở thuộc 6 lớp, gồm 1 P1, 4 P2 và 1 P3. Bản thử sửa đúng lỗi S1, S3, S4. Các điểm chặn duyệt nằm ở phạm vi miễn D2, quy trình đo lại khi base thay đổi và tính đầy đủ của hồ sơ.

| Định danh | Kết quả xác minh |
|---|---|
| Repository | `ducthangho/tra-luat` |
| Branch | `ops/wp2046-spec-r1`, checkout detached HEAD cùng OID |
| `reviewed_sha` | `9974ca478a6dff78eb05d0ba570c4a0d6d519c1d` |
| Tree | `31b73e86ddff0ca9b5126a59d4794659468a8f31` |
| Base | `70b62c38b9b7f78fd896bdbb399b8a793f141885` |
| Spec blob | `d4c47735bb6e9f35872838a5af511cb6248ab956` |
| SHA-256 r4 | `8d5c1e9560a5c7610deaee147ecb955b10758424d54cfb4ad2efdafd3aa41daa` |
| Review Class | `sensitive`, classifier xác nhận cả ba tệp |
| Trạng thái | `proposed`, chưa đóng băng, chưa có generation/lease |
| Reviewer | `openai_codex / openai / codex_cli / machine` |
| Run | `c4589074df6542148cb281cdcd9734c5` |

Băm blob và bản checkout khớp. Reviewer độc lập, giữ checkout chỉ đọc. Sandbox thực tế `workspace-write`. Các phép đo cần `capsh` chạy ngoài sandbox sau khi được cấp quyền. Model và effort thực sự phục vụ theo receipt hiện có là `KHONG_DO_DUOC`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 3 là `5ce4da3ae418c24b198ef21e8fa7084144d33f2f`, SHA-256 đặc tả `8ea7e610f0aa07366e0ea5b9e6d8100604aa2caa54a29f863437592395335606`. Đã kiểm băm và schema của cả ba lượt trước.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| D1-F1 | **VÁ HỜ** | Bộ kiểm mới chặn đúng N8 đỏ, khóa thừa, thiếu N3 và `gate_output=failed`. Tuy nhiên, nợ chỉ nhắc một run ID khác chứa ID cần tìm vẫn qua cả hai cổng, rc 0. |
| D1-F2 | **ĐÃ VÁ THẬT** | `$DO` tuyệt đối ngoài clone. Dựng trực tiếp và dựng độc lập bằng Git index đều khớp 4/4 tree. Ba mutant đúng cha H và đúng vị trí thay. |
| D2-F1 | **ĐÃ VÁ THẬT** | Cả 32 phản chứng trên bốn log đích đều bị bác, rc 1, `21/22`. Log gốc đạt `22/22`. |
| D3-F1 | **ĐÃ VÁ THẬT** | Hậu tố, trùng dòng, thiếu khóa, rc sai đều bị bác. Khóa gần giống đứng trước hoặc sau và đảo thứ tự bảng không ảnh hưởng khóa thật. |

**Tỷ lệ đóng lớp 3/4 = 75%.**

Kiểm tra chín lớp đã đóng trước lượt này cho thấy D1-F3, D1-F4, D1-F8, D1-F9, D1-F10 và D2-F2 vẫn đóng. D1-F5, D1-F6 và D1-F7 tái mở với biểu hiện trên r4, trình bày dưới đây.

## FINDINGS

### D1-F1 — P1 — `mien-ci-hau-merge-thieu-neo`

**Vị trí** `ops/specs/wp2046.md:219–241,249–250`, `do/kiem_m8.py:43–50`.

Đã chạy 30 fixture độc lập, có D5 hoạt động và hai biên nhận dọn hợp lệ, trừ ca cố ý bỏ D5. Mỗi fixture chạy `kiem_m8.py` trước, sau đó đo riêng `kiem-dong-wp` có và không có miễn D2 giả lập neo M.

| Trường hợp | `kiem_m8` | Không miễn | Miễn D2 | D2b ĐẠT |
|---|---:|---:|---:|---|
| Đủ điều kiện, CI success | 0 | 0 | 0 | Có |
| CI failure, `landed=false`, có nợ | 0 | 12 | 0 | Có |
| CI failure, `landed=true` | 1 | 12 | 0 | Có |
| `N8=failed` | 1 | 12 | 0 | Có |
| `other=failed` | 1 | 12 | 0 | Có |
| `other=not_measured` | 1 | 12 | 0 | Có |
| Thiếu N3, CI success | 1 | 0 | 0 | Có |
| `gate_output=failed` | 1 | 12 | 0 | Không |
| `gate_output=not_measured` | 0 | 12 | 0 | Không |
| `gate_output=passed`, thiếu nguồn | 0 | 12 | 12 | Không |
| Nợ nhắc run khác có chung tiền tố | **0** | 12 | **0** | Có |
| Nợ nhắc run khác có chung hậu tố | **0** | 12 | **0** | Có |

**Biểu hiện 1 — neo sai run vẫn đạt.**

Với `ci_master.run_id = 44669622916`, cả hai giá trị sau đều được nhận.

```text
CI master run 446696229160 issue #9999
CI master run 144669622916 issue #9999
```

Nguyên nhân là phép `str(rid) in x` ở dòng 46. Cả hai trường hợp đều không nhắc đúng run theo N8 mục 5. Đối chứng `44669622917` và danh sách nợ rỗng bị bác, rc 1.

**Biểu hiện 2 — giới hạn của khóa phạm vi bằng máy.**

Các fixture sau cũng qua bộ kiểm và cổng có miễn D2, cùng rc 0.

- Nợ chỉ chứa `run 44669622916`, không có Issue nợ.
- Nợ ghi rõ job đỏ của `ops/canh_do_lien_tiep_test.py`.
- `windows.ci_pr` ghi `required check failed` hoặc `owner_waived`.
- CI success, bốn mốc passed nhưng `landed=false`.
- `gate_output=not_measured` khi GraphQL vẫn dùng được.

Một số trường hợp đã bị câu chữ của r4 cấm và còn cần đối chiếu thủ công. Bộ kiểm hiện tại chưa chứng minh được các điều kiện ấy.

**D2b.** Phân biệt `passed` và `not_measured` trong r4 đúng với hành vi cổng. Sai tree D3, sai lease D4, thiếu D5, sai neo hoặc sai người đăng đều trả rc 12 dù có miễn D2.

**Gợi ý vá**

- Sửa N8 và `kiem_m8.py` để so run ID nguyên vẹn, tốt nhất dùng trường dữ liệu có kiểu xác định.
- Ghi căn cứ xác định job đỏ có liên quan, Issue nợ và nguyên nhân các mốc chưa đo. Tách rõ điều kiện máy kiểm và điều kiện người lập M8 phải xác nhận.
- Khóa bằng ma trận trên, đặc biệt hai ID dài hơn.
- Tránh mở rộng phạm vi miễn sang CI PR, lỗi của chính packet hoặc trạng thái chưa landed chưa có căn cứ.

### D1-F5 — P2 — `doi-base-bo-sot-dau-vao`

**Vị trí** `ops/specs/wp2046.md:323–329`, `do/chay2.sh:4–11`, `do/kiem_tat_ca.sh:4–8`.

§7 đã yêu cầu đo lại khi bất kỳ tệp nào của base thay đổi. Tuy nhiên, kết quả đo mới không được nối vào bộ tổng hợp theo trình tự đã công bố.

**Tự đo**

Dựng commit thử `65254bb48bf5131afee00db07f567709b67c2f6e`, chỉ thêm bốn dòng trong `docs/PROTOCOL_DA_PHIEN.md`. Ba tệp write set không đổi. `git apply --check` vẫn rc 0.

| Phép đo | Kết quả |
|---|---|
| `bash "$DO/chay2.sh" base-rw idiom .claude/dev/idiom_py_test.py` | Wrapper rc 0, dữ liệu rc 1 |
| Log mới | `nền: 6/7 đạt · BỎ QUA: 0` |
| `bash "$DO/kiem_tat_ca.sh"` | **rc 0, `TONG: 22/22`** |
| `cmp` với báo cáo r4 cũ | rc 0 |
| Đưa đúng log và rc mới vào bản sao bộ tổng hợp | rc 1, `21/22` |

`chay2.sh` ghi vào `kq/`. `kiem_tat_ca.sh` chuyển về thư mục chứa script rồi đọc cố định `do-r4.tsv` và `log-r4/`.

**Gợi ý vá**

Cho bộ tổng hợp nhận thư mục bằng chứng của lượt đo hiện tại, kiểm đủ khóa, SHA và log tương ứng. Khóa bằng phản chứng chỉ thay tài liệu trên. Giữ `$DO` bất biến để tránh ghi đè bằng chứng r4 và tránh dùng lại bằng chứng của base cũ.

### D1-F6 — P2 — `lich-do-khong-phan-tang`

**Vị trí** `ops/specs/wp2046.md:309–321,325–329`, `do/viec-r4.txt:5–10`.

Khi base đổi, bước trước lease yêu cầu chạy lại toàn bộ `viec-r4.txt`. Hai dòng 5–6 gọi trọn bộ `gate_output_doi_chieu_test.py`, dù có ca đích gọi riêng.

**Tự đo**

- TSV r4 ghi hai lượt trọn bộ lần lượt 356,2 và 356,7 giây.
- Hai ca gọi riêng đạt cả `rw` và `ro` trên H.
- M_S3 làm từng ca đỏ rc 4, đúng ID và chữ ký.

Lịch này đưa bộ nặng trở lại trước approve mã, trái thứ tự ADR-0072 Q2 khi không có ngoại lệ cần chạy cả bộ.

**Gợi ý vá**

Tách ma trận đo tập trung trước approve khỏi ma trận trọn bộ sau approve. Kiểm danh sách lệnh từng giai đoạn và số khóa kỳ vọng riêng. Duy trì nghĩa vụ đo trọn bộ ở đúng bước sau approve, tránh dùng kết quả ca riêng để thay nghiệm thu cuối.

### D1-F7 — P2 — `doi-chieu-thieu-dinh-danh-luot-do`

**Vị trí** `ops/specs/wp2046.md:138–145,273–278`, `do/chay2.sh:6`, `do/kiem_tat_ca.sh:4–8`.

§6a khai có output điều kiện tiên quyết của cả 22 lượt, đều `/tmp []`. Commit được giao không chứa các tệp ấy.

**Tự đo**

| Phép đo | Kết quả |
|---|---|
| `git ls-tree -r --name-only HEAD …/log-r4` | 22 `.log`, **0 `.tmp`** |
| Đọc blob `thu-ro.idiom.tmp` | rc 128 |
| `git check-ignore -v …/thu-ro.idiom.tmp` | `.gitignore:8:*.tmp` |
| Bộ tổng hợp trên hồ sơ được giao | rc 0, `22/22` |
| Thêm 22 `.tmp` có nội dung `/tmp ['/tmp/.git']` vào bản sao | **rc 0, `22/22`** |

Tự đo lại 20 lượt tập trung đều có tiền kiểm `/tmp []`. Hai lượt trọn bộ `gate_output` chưa được xác minh độc lập về tiền kiểm.

**Gợi ý vá**

Lưu kết quả tiền kiểm bằng đuôi tệp không bị bỏ qua hoặc trong bảng bằng chứng có khóa lượt rõ ràng. Bộ tổng hợp phải từ chối tiền kiểm thiếu hoặc đỏ. Khóa bằng ba trường hợp có, thiếu, sai. Không dựng lại bằng chứng lịch sử chưa lưu từ kết quả chạy mới.

### D4-F1 — P2 — `muc-so-khong-dung-khuon`

**Vị trí** `ops/specs/wp2046.md:14–16,360–361`, ADR-0067 mục *Sổ quyết định uỷ quyền*, ADR-0069 Q6.

Đã đọc toàn bộ comment của [Issue #2046](https://github.com/ducthangho/tra-luat/issues/2046) qua GitHub và kiểm lại bằng REST.

| Comment | Loại | UTC tạo | YAML bên trong |
|---|---|---|---|
| [8158395939](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158395939) | `xet_lai_cach_lam` D1-F1 | 17:23:07 | Đạt |
| [8158396479](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158396479) | `xet_lai_cach_lam` D1-F2 | 17:23:08 | Đạt |
| [8158396979](https://github.com/ducthangho/tra-luat/issues/2046#issuecomment-8158396979) | `khac`, thu hẹp | 17:23:09 | Đạt |

Cả ba comment ngày 28-12-2026 có đúng 12 khóa trong mapping, SHA và băm đúng kiểu, đúng nguồn review, `updated_at == created_at`, không có comment `bac:`. Hai mục xét lại neo đúng `dac_ta-3`.

Tuy nhiên, cả ba thân comment đều có phần dư sau hàng rào YAML.

```text
---
_Generated by [Claude Code](https://claude.ai/code)_
```

Theo cách đọc chặt điều kiện toàn thân comment của ADR-0067 và Q6, **chưa đủ căn cứ công nhận ba mục sổ hợp lệ**. Phép kiểm toàn thân thất bại cả 3/3, dù mapping bên trong đạt.

**Gợi ý vá**

Kiểm toàn bộ `.body` sau khi đăng, bao gồm phần chữ ký tự động. Bổ sung ca khóa cho YAML trần, đúng một khối rào và khối rào có văn bản dư. Đối chiếu lại tính hợp lệ của các neo lịch sử theo Q6. Không sửa thời gian hoặc coi comment bổ sung sau lượt 4 là neo hợp lệ cho lượt 3.

### D4-F2 — P3 — `lich-su-lop`

**Vị trí** `ops/specs/wp2046.md:356–371`.

Bảng số lần xuất hiện sau lượt 3 đúng. Đoạn kết luận kế thừa chỉ nêu hai lớp ở mức 3, trong khi ADR-0069 Q3 áp cho mọi lớp đã xuất hiện từ hai lần.

Tự đếm ba JSON trước cho **năm lớp đủ ngưỡng**, gồm hai lớp ở mức 3 và ba lớp ở mức 2.

[Issue #2121](https://github.com/ducthangho/tra-luat/issues/2121) có câu bao quát các lớp khác đạt ngưỡng khi mở packet. Điều này giảm rủi ro bỏ sót, nhưng phần diễn giải §10 vẫn chưa đầy đủ.

**Gợi ý vá**

Dẫn điều kiện kế thừa trực tiếp từ Q3 và sinh danh sách từ toàn bộ lịch sử JSON. Kiểm cả lớp đã đóng và lớp tái mở. Tránh dùng tập lớp đang mở hoặc chỉ những lớp đã đạt ba lần để tính kế thừa.

## BẢNG LỚP

Nguồn các lượt được neo theo Git OID đầy đủ.

| Lượt | SHA |
|---|---|
| L1 | `272bd0f4f053f0d3ca9748ff80026bf734c8d968` |
| L2 | `1bca49312332c3dd349de0c848ab9abe5e3faed1` |
| L3 | `5ce4da3ae418c24b198ef21e8fa7084144d33f2f` |
| L4 | `9974ca478a6dff78eb05d0ba570c4a0d6d519c1d` |

Cột lượt chỉ ghi lượt xuất hiện finding theo Q4.

| `class_slug` | Finding | Mức mở | Lượt | Q4 | Cách vá và phép kiểm đóng |
|---|---|---|---|---:|---|
| `mien-ci-hau-merge-thieu-neo` | D1-F1 | P1 | 1,2,3,4 | 4 | Neo run chính xác, ma trận D2 và D2b |
| `dot-bien-khong-khoa-diem-thay` | D1-F2 | Đóng | 1,2,3 | 3 | `$DO` ngoài clone, bốn tree và cha mutant |
| `tong-so-khong-chung-minh-ca-dich` | D1-F3 | Đóng | 1 | 1 | ID, chữ ký và đối chứng từng ca |
| `mien-thieu-dieu-kien-ghi-ho` | D1-F4 | Đóng | 1,2 | 2 | Neo H/M, xác nhận, readback |
| `doi-base-bo-sot-dau-vao` | D1-F5 | P2 | 1,4 | 2 | Nối đúng log mới, đổi riêng tài liệu |
| `lich-do-khong-phan-tang` | D1-F6 | P2 | 1,4 | 2 | Loại bộ nặng khỏi lịch trước approve |
| `doi-chieu-thieu-dinh-danh-luot-do` | D1-F7 | P2 | 1,4 | 2 | Tiền kiểm từng lượt, bằng chứng thiếu và sai |
| `mo-ta-sai-co-che-chep` | D1-F8 | Đóng | 1 | 1 | AST, vị trí chép và traceback |
| `khoang-trang-trong-diff-thu` | D1-F9 | Đóng | 1 | 1 | Apply, diff-check và so byte |
| `goc-tam-lam-do-gia-launcher` | D1-F10 | Đóng | 1,2 | 2 | Probe gốc tạm và tổ tiên |
| `dong-ky-vong-duong` | D2-F1 | Đóng | 2,3 | 2 | Kiểm toàn bộ output, 32 phản chứng |
| `ruff-delta` | D2-F2 | Đóng | 2 | 1 | Phiên bản, rc, dấu dương, cmp |
| `tra-rc-tsv-khong-khop-khoa` | D3-F1 | Đóng | 3 | 1 | Khóa duy nhất, độc lập thứ tự |
| `muc-so-khong-dung-khuon` | D4-F1 | P2 | 4 | 1 | Kiểm toàn thân comment và Q6 |
| `lich-su-lop` | D4-F2 | P3 | 4 | 1 | Đếm toàn lịch sử, kế thừa Q3 |
| `ca-test-phu-thuoc-mode-tep-cua-checkout` | — | Không | — | 0 | AST và đối chứng B/H/M |
| `oid-land-va-tran` | — | Không | — | 0 | OID hiệu lực và kích thước |
| `pham-vi-va-phan-vai` | — | Không | — | 0 | Classifier, ba path, authority |
| `phan-loai-windows-m9` | — | Không | — | 0 | M3 bước 2 và M9 |

**Tổng cộng 19 lớp đã xét, 6 lớp mở, 6 finding mở.** Một finding mang sang, ba finding tái mở, hai finding mới.

### ADR-0069 Q3 và Q4

So sánh nguyên từng dòng mục tiêu của r3 và r4.

- R3 có `{T1,T2,T3,T4}`.
- R4 có `{T1,T3,T4}`.
- Hiệu bị loại là `{T2}`. Hiệu thêm rỗng.
- [#2121](https://github.com/ducthangho/tra-luat/issues/2121) ghi nhận S2 và `r1187_doc_anchors`.

**Điều kiện thu hẹp về tập mục tiêu đạt.** Điều kiện hồ sơ quyết định còn D4-F1.

Ba chuyển tiếp hội tụ lần lượt là `6/10 = 60%`, `3/6 = 50%`, `3/4 = 75%`. Chưa có hai chuyển tiếp liên tiếp dưới 50%.

D1-F1 đạt lần xuất hiện thứ tư. Phải dừng vá, xét lại cách làm và ghi mục sổ mới cho đúng lượt này.

```text
lop=mien-ci-hau-merge-thieu-neo loai=dac_ta luot=4
```

Chưa có lớp đạt lần thứ năm. Sau lượt này có tám lớp đủ ngưỡng kế thừa Q3, gồm D1-F1, D1-F2, D1-F4, D1-F5, D1-F6, D1-F7, D1-F10 và D2-F1.

Đây là lời gọi review đặc tả thứ nhất trên r4 theo lịch sử được giao. R4 còn tối đa một lời gọi và không có r5. Nếu việc xử lý finding cần revision mới thì áp Q3 mục 2, dừng `wp2046` và tách packet.

## TỰ ĐO

### 1. Preflight

Linux, Python 3.13.18, Git 2.43.0, Ruff 0.17.8, UID 0, umask 022, `core.abbrev=7`.

| Phép đo | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree} origin/master` | 0 | Khớp |
| `sha256sum ops/specs/wp2046.md` | 0 | Khớp r4 |
| `git show HEAD:ops/specs/wp2046.md \| sha256sum` | 0 | Khớp checkout |
| ADR-0053, ba phép kiểm OID land | 0/128/0 | Đạt |
| ADR-0055, ba phép kiểm OID land | 0/128/0 | Đạt |
| `_tinh_lop_tu_write_set` | 0 | Ba tệp `sensitive` |
| `git diff --check origin/master HEAD` | 0 | Sạch |
| `git diff --check HEAD^ HEAD` | 0 | Sạch |
| `kiem-verdict` L1–L3 | 0 từng lượt | Hợp lệ |
| `git ls-remote origin refs/heads/master` | 0 | Đúng base |

`ai-dang-giu` ban đầu rc 12 vì sandbox chặn mạng, sau đó rc 12 do clone được giao thiếu ref. Đã dựng clone riêng không shallow, có 381 ref `origin` được liệt kê, và chạy lại.

```text
.claude/dev/idiom_py_test.py       rc=0  NGƯỜI_GIỮ 0
ops/gate_output_doi_chieu_test.py  rc=0  NGƯỜI_GIỮ 0
ops/canh_do_lien_tiep_test.py      rc=0  NGƯỜI_GIỮ 0
```

Đây là kết quả tại thời điểm review, không thay tiền kiểm lúc cấp lease.

### 2. M1, N3 và N4

Quét AST trên base xác nhận 38 lời gọi chép kèm mode, phân bố 1/29/6/2. Bốn câu thuộc r4 có thụt lề 8/8/12/12.

```bash
git clone --shared --no-checkout <nguồn> <clone>
git config core.abbrev 7
git checkout --detach <OID>
git apply --check "$DO/ban-thu.diff"
git apply "$DO/ban-thu.diff"
git add -A
git write-tree
```

Mutant dựng trên clone sạch H bằng `python3 -B "$DO/dung_m.py" <tên>`, sau đó kiểm cây và cha bằng Git. Các bước dựng rc 0.

| Cây | Commit thử tự dựng | Tree tự đo |
|---|---|---|
| H | `f15a022f15915d7236af849e9702b05b49d59450` | `5c7fed3fdf79f803883953eca2a2643e99353974` |
| M_S1 | `0c23475df3a07de712e6bee9f8a212b1a69467aa` | `4a5f43bc7d136f2b2a04b49dd02babed05003a22` |
| M_S3 | `85d1e5181233bc888b1913eef106973696c214d2` | `92db20e779defa4383044dc0ed0f6c7691d29db8` |
| M_S4 | `bf527ccce0215b4cfa8246929fd168c02cba5cb9` | `1f2670884ec606f1d3aac2879747f4579d18d0e6` |

Dựng độc lập bằng `git read-tree`, thay câu theo bảng M1, `git hash-object`, `git update-index --cacheinfo`, `git write-tree` cũng khớp cả bốn OID.

Đảo riêng S4b cho tree `69c4e13909c4e13650394c62215ef748558bb11f`, bị loại đúng.

Diff H đúng ba tệp, +4/−4. `git diff -U1` khớp từng byte với `ban-thu.diff`. Dưới trần ADR-0053.

### 3. N1, N2 và N3

Mỗi invocation trên clone mới. `$DO` tuyệt đối trỏ checkout đặc tả đã kiểm băm.

```bash
find . -path ./.git -prune -o -type f -exec chmod a-w {} +
capsh --drop=cap_dac_override,cap_dac_read_search,cap_fowner -- \
  -c "PYTHONDONTWRITEBYTECODE=1 python3 <T> <ĐỐI> < /dev/null"
```

Chỉ dùng `chmod` cho bản `ro`.

Probe trong sandbox rc 1 vì thiếu `CAP_SETPCAP` và thấy `/tmp/.git`. Probe ngoài sandbox rc 0. Cả 20 lượt đo hợp lệ đều ghi `/tmp []`.

| Bộ hoặc ca | B rw | B ro | H rw | H ro | Mutant ro |
|---|---:|---:|---:|---:|---:|
| idiom | 0 | 1 | 0 | 0 | 1 |
| canh_do | 0 | 1 | 0 | 0 | 1 |
| a123 | 0 | 4 | 0 | 0 | 4 |
| w14 | 0 | 4 | 0 | 0 | 4 |

**20/20 lượt khớp tiêu chí tương ứng.**

- Idiom trên H đạt 7/7, bỏ qua 0.
- Canh_do trên H đạt 55/55, 122/122 mutant đúng lý do.
- Hai ca S3 dương có output đúng một byte LF.
- M_S1 đỏ đúng `cross-review/SKILL.md`.
- M_S3 đỏ đúng từng ID và hậu tố tệp đánh giá.
- M_S4 đỏ đúng YAML tại dòng 687.

### 4. Bộ kiểm output và TSV

| Lệnh | rc | Kết quả |
|---|---:|---|
| `bash "$DO/kiem_tat_ca.sh"` | 0 | `TONG: 22/22` |
| `bash "$DO/phan_chung_r4.sh" "$B"` | 0 | `TONG: 21/21` |
| `python3 -I "$DO/kiem_m8_thu.py"` | 0 | `TONG: 20/20` |

Cả ba output khớp từng byte với hiện vật công bố.

Tự kiểm độc lập 22/22 log gốc và 20/20 log tự chạy về rc, ID và marker. Giới hạn bằng chứng tiền kiểm được ghi tại D1-F7.

| Phản chứng | rc | Tổng |
|---|---:|---|
| EXTRA, Traceback, dòng trống, CRLF, sai ID, thiếu LF, lặp dòng, CR giữa dòng | 1 từng ca | 21/22 |
| Đổi hậu tố cả 22 khóa | 1 | 0/22 |
| Trùng cùng rc hoặc khác rc, cả hai thứ tự | 1 | 0/22 |
| Khóa gần giống đứng trước hoặc sau | 0 | 22/22 |
| Khóa thật sai rc, khóa gần giống đúng rc | 1 | 0/22 |
| Đảo ngược TSV | 0 | 22/22 |
| Thiếu một khóa | 1 | 21/22 |
| Mọi rc rỗng hoặc đổi thành 97 | 1 | 0/22 |

### 5. N5, Windows và M9

```bash
python3 -m ruff --version
python3 -m ruff check --select F --output-format concise \
  .claude/dev/idiom_py_test.py \
  ops/gate_output_doi_chieu_test.py \
  ops/canh_do_lien_tiep_test.py
cmp ruff-B.txt ruff-H.txt
```

Base và H cùng Ruff 0.17.8, lint rc 0, stdout đúng `All checks passed!` kèm một LF. `cmp` rc 0.

SHA-256 chung `82b3e6a6c090a57601d22943bd23fca9218d1031dbe5a7b754092f9a156b4f18`.

Probe hợp đồng Ruff của `ci_dang_ky_test.py` trả ba kiểm tra, không lỗi.

**Windows theo ADR-0060 M3**

1. Không thuộc làn lưu trữ M8.
2. Diff mã chạm `.claude/dev/**`. Phân loại `required`, dừng tại bước 2.

Diff đặc tả cũng khớp bước 2 vì có tệp shell. `_phan_loai_windows` trả `required` và `_cham_m9` trả `True` cho cả hai phạm vi.

Fixture `kiem-merge` với đủ hai dòng miễn đúng H trả rc 0. Thiếu một dòng, sai H, sai người đăng hoặc K2 đỏ trả rc 12. K7 có run đỏ vẫn nhận dòng miễn, rc 0, đúng giới hạn mà r4 ghi tại dòng 259–261.

Không yêu cầu chạy Windows hoặc full mutant audit trong lượt này.

### 6. Tổng hợp trạng thái và giới hạn

- **passed** — Dựng bốn tree, N1–N3 tập trung, N4, N5, đối chứng output và TSV, kiểm schema verdict.
- **failed** — Phạm vi miễn D2, liên kết dữ liệu khi base đổi, bằng chứng tiền kiểm và điều kiện toàn thân comment Q6.
- **skipped** — Không có ca đích tự chạy bị bỏ qua.
- **not_run** — Trọn bộ `gate_output`, Windows, full mutant audit, selftest toàn kho và CI.
- **not_measured** — Tiền kiểm gốc của 22 lượt công bố, authority H/M tương lai, model và effort phục vụ theo receipt.

Bằng chứng giữ tại `/tmp/wp2046-d4/`, gồm `build.log`, `measured.tsv`, `measured/`, `gates.log`, `details.log`, `outputs.log`, `verify.log`, `history4.log` và `merge-matrix.log`.

Snapshot đầu/cuối khớp về HEAD, tree, index, diff, băm hiện vật và danh sách untracked/ignored. Không có delta quan sát được tại hai mốc. Đã dọn toàn bộ clone tạm. Kiểm tra cuối ngoài sandbox xác nhận `/tmp/.git` có `lexists=False`, rc 0.

## BẢN GHI VERDICT

`/tmp/wp2046-d4/dac_ta-4.json`

SHA-256 `996f6dba07716e57ff44eda069ebc958a071aeb1bdac1753129c8955fe328a87`

```text
python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2046-d4/dac_ta-4.json --truoc ops/specs/wp2046/review/verdict_lop/dac_ta-3.json

kiem-verdict HỢP LỆ: wp2046 dac_ta-4 ket_luan=changes_requested
rc=0
```

JSON có bốn đối chiếu, sáu finding và chín dòng `bang_lop` đúng giới hạn schema Q5. Bảng báo cáo phía trên gồm đủ 19 lớp đã xét.

KET_LUAN: request_changes

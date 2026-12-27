# Review mã · kiem-dong-wp-spec-ref-4 · r2 · lượt 1

## Đối tượng đã kiểm

- `reviewed_sha` = `16771de3aa0cc7fce72bf54e229d0a98b8db7f94` (H, detached), tree `ebbeaeef07cba0f77b449e22008cbb2232030b9b`. `git -C clone rev-parse HEAD` và `sha256sum spec.md` đều rc 0. SHA-256 đặc tả `e4bce0e9bb05656e78e51106aac1eea62c2ce33338296e3c98d203967a82aa51` khớp bản được giao.
- `git -C clone rev-parse origin/master HEAD^` cùng trả `5ffa0ac99a422550e68fe8f741a25913b918bb5d` (B). `git merge-base --is-ancestor` xác nhận `208b803df8d413d38f8573ee4e435879140b2f1f` (C, continuation_base) là tổ tiên của B, rc 0.
- `git -C clone diff 5ffa0ac..HEAD` chỉ thêm 38 dòng `.claude/dev/packet_loop.py` và 191 dòng `.claude/dev/packet_loop_test.py`. Trên cùng hai tệp, `git diff --numstat 208b803..HEAD` cho +56/−7 và +227/−0, tổng thêm 283 ≤ 450 (sensitive). Q3, Q4 đạt về phạm vi. Không sửa bộ thu, workflow, lease cũ, tài liệu hay thêm chuyển tiếp. Bộ thu cũng không có diff từ C đến H.
- Reviewer độc lập `openai_codex`, họ `openai`, GPT-6, phiên Codex dùng shell cục bộ, trao đổi bằng tệp ngoại tuyến. Linux, Python 3.13.18, Git 2.43.0, ruff 0.17.8. Cây ban đầu sạch. Tất cả bản sao và kho thử đặt ngoài `clone`.

## Windows · N5 và phần việc trước merge

**M3 = required.** Theo thứ tự ADR-0060, bước 1 không khớp vì đây là diff mã, không thuộc làn lưu trữ M8. Bước 2 khớp cả hai tệp dưới `.claude/dev/**`, dòng mới có `subprocess` và `encoding=`, đặc tả cũng khai `windows: required`. Dừng tại 2, không dùng bước 3 hay 4. Windows **not_run** ở lượt review này. Lượt riêng phải theo M4 (clone nền riêng, nhập bundle, đối chiếu commit/tree/cha), rồi M3(a) chạy B và H cùng máy, cùng một lệnh, đủ ID và kết quả bắt buộc kể cả mọi ca mới trên H, không thiếu/lỗi setup/skip/not_run, H chạy >0 ca. Tiếp đến (b) tập đỏ H ⊆ tập đỏ B, (c) đỏ trong write set do chủ kho quyết. Ngoại lệ #1748 không áp dụng. Windows CI riêng.

N3 nghĩa vụ 2 **not_run** trong review này. Hai tệp chạm M9, cần `full_mutant_audit` đúng H theo K7 hoặc miễn của chủ kho trước merge. Không suy ra kết quả M9 từ phép đo N3.1 bên dưới.

## Đối chứng tại H

Chạy đúng đoạn Python trong prompt từ `clone`, `PYTHONDONTWRITEBYTECODE=1`, `T.chay_suite(T.CANONICAL, Path(tempfile.mkdtemp()), {n for n, _ in T.CASES if n.startswith("sr1985")})`. rc trình chạy 0. Đã kiểm từng giá trị trả về, 12/12 là `None`, 0 failed, 0 skipped. Có SyntaxWarning chuỗi escape tại dòng 3851 của test, ngoài diff.

| ID đầy đủ | Kết quả |
|---|---|
| sr1985_n2_dong_nhat_bo_thu | passed |
| sr1985_tiem_loi_git | passed |
| sr1985_n1_khong_khoa | passed |
| sr1985_n1_dung | passed |
| sr1985_n1_1554 | passed |
| sr1985_n1_head_khac | passed |
| sr1985_n1_bam_lech | passed |
| sr1985_n1_kep | passed |
| sr1985_n1_chi_lease | passed |
| sr1985_n1_mien_kep | passed |
| sr1985_n1_mien_sai_neo | passed |
| sr1985_n1_mien_sai_tac_gia | passed |

## N4 · so đa tập Ruff

`python3 -m ruff --version` trả 0, `ruff 0.17.8`. Chạy `python3 -m ruff check --select F --output-format json .claude/dev/packet_loop.py .claude/dev/packet_loop_test.py` với `RUFF_NO_CACHE=true`. Trích từng cặp blob bằng `git show SHA:tệp` vào cùng hai đường dẫn tạm để giữ nguyên cả `filename`. Dùng Counter trực tiếp trên bộ ba `(code, filename, message)`. Chạy lại tại H trong clone, kết quả theo tên tệp, mã, thông báo và vị trí giống bản trích.

| Mốc | rc lint | F841 (mã) | F401 / F541 / F811 (test) | Tổng | Thêm / mất so với mốc khi lên H |
|---|---:|---:|---:|---:|---:|
| C · 208b803 | 1 | 3 | 8 / 2 / 3 | 16 | 3 / 3 |
| B · 5ffa0ac | 1 | 3 | 8 / 2 / 3 | 16 | 0 / 0 |
| H · 16771de | 1 | 3 | 8 / 2 / 3 | 16 | 0 / 0 |

**N4 theo đúng chữ không đạt so với C.** Không có chẩn đoán mới do diff B→H. Cả ba chênh lệch là F811 trong `packet_loop_test.py`, cùng mẫu ``Redefinition of unused `lock_fd` from line N: `lock_fd` redefined here``. Số N nằm ngay trong message nên bỏ trường location vẫn còn delta.

| N tại C → B = H | Dòng báo lỗi C → B = H |
|---|---|
| 13131 → 13167 | 13141 → 13177 |
| 13607 → 13643 | 13617 → 13653 |
| 13755 → 13791 | 13764 → 13800 |

`git diff -U0 208b803..5ffa0ac -- .claude/dev/packet_loop_test.py` thêm 14 + 15 + 7 dòng trước ba khai báo. B→H chỉ chèn sau dòng 21294. Không tự chuẩn hoá hoặc đổi nền nghiệm thu. Cần chốt riêng cách xử lý độ lệch có sẵn này. Kiểm pin/probe của workflow ngoài N4, not_run.

## Q1–Q4 · hành vi của mã tại H

Đã đọc cả hai tệp của diff. Các dòng dưới đây là dòng tại H, P là `.claude/dev/packet_loop.py`, G là `ops/kiem_dong_wp_gate.py`, T là `.claude/dev/packet_loop_test.py`. KĐĐ viết gọn cho `KHÔNG ĐO ĐƯỢC`. Phiên chạy được ghi là `codex_cli`, transport `machine`.

| Bước | P | G | Đối chiếu và bằng chứng |
|---|---|---|---|
| Vắng khoá | 4368–4370 | 372–377, 384–387 | P trả None, không gọi Git. Trên kho thử không có bản ở nguồn dự phòng, G trả KhongDoDuoc. Đây là khác biệt được Q1 chỉ định. Có khoá null vẫn đi qua 1, 2 rồi bị bác ở 3. |
| 1 | 4371–4372 | 68–69, 373–374 | Cùng đòi đúng str, fullmatch 64 hex thường. Bốn hàng sai dừng ngay với KĐĐ, không gọi Git. |
| 2 | 4373–4375 | 72–73, 375–376 | Cùng kiểm str, strip, dấu chéo ngược, C0, DEL, C1, thành phần rỗng, chấm đơn và chấm đôi. P so strip trước các kiểm tra nội dung, G làm sau. Trên str hai phép thuần cho cùng kết quả và lý do chung khi hỏng. Cả 9 hàng bác không gọi Git. |
| 3 | 4376–4381 | 377–380, 134–148 | Cùng fullmatch namespace heads, phần nhánh, OID 40 hex thường. Cùng kiểm định dạng ref, không đòi ref tồn tại. Không khớp hoặc rc 1 → spec_ref_sai, rc 0 đi tiếp, ngoài tập → KĐĐ. NUL được xử lý ở hai tầng khác nhau, chi tiết bên dưới. |
| 4 | 4382–4383 | 381–382 | Cùng dùng `get("spec_sha256_required", bam)` và so giá trị. Vắng hoặc bằng đi tiếp. Null và khác trả spec_hash_lech trước khi đọc commit. |
| 5 | 4384–4397 | 338–347, 383, 389–395 | Chỉ m[2]. Cả hai đòi cat-file -t thành công và commit, ls-tree literal -z đúng một blob mode 100644 hoặc 100755, cat-file blob thành công mới băm byte nguyên. Sai nguồn/mode/số mục/rc → KĐĐ, lệch byte → spec_hash_lech, byte đúng → G trả byte và P trả None. P tách NUL của stdout ls-tree trước kiểm rc nhưng không dùng mục khi rc lỗi. Không dự phòng khi ghim. |
| Q2 | 4405–4409, 4417–4457 | 811–815 | D4 trong `if not sai:` của D1. Hai if riêng cho lease và lý do khác None. Dòng mới bắt đầu `D4 spec_ref:`, qua cùng `_ap_mien` (3527–3544), mã vẫn là D4. G đọc đặc tả trước cổng, nên miễn D4 không miễn bước đọc của workflow. Q3–Q4 giữ hai đường miễn đã có. |

**Đo bổ sung tại H.** Python 3 dùng `T._d1106_kho`, `T._sr_commit`, `T._sr_nap` và `T._sr_ls` trên kho thật. Gọi độc lập G/P, ghi thứ tự lệnh bằng hàm bọc chuyển tiếp tới `P._git_do` thật. Script rc 0. Ghép các hàng có sẵn theo từng cặp bên dưới để thử nhiều lỗi. Kết quả này là phản chứng của reviewer, tách khỏi điểm giết N3 của test ở H.

| Hai lỗi đồng thời | Kết quả đầu tiên tại P | Số lệnh Git P |
|---|---|---:|
| b1_hoa + b2_so | KĐĐ do spec_hash | 0 |
| b2_khoang + b3_null | KĐĐ do spec_path | 0 |
| b3_null + b4_null | spec_ref_sai | 0 |
| b4_null + b5_vang | spec_hash_lech | 1 |

G cho cùng nhóm lý do. Tại CLI, `_d1106_chay` với b3_x01 và thiếu revision chỉ in thiếu D1, với landed=false in thiếu D2 và D4, cả hai rc 12. Với D1 hợp lệ, b3_nul, b3_x01, b4_null, b5_vang, b5_tep_vang đều rc 12 với đúng một D4 tương ứng, nhan rc 0.

**Ngoại lệ và giới hạn.** P:3413 và G:166 nạp cùng kiểu giá trị cho 40 mẫu thử qua YAML (mỗi trường trong bốn trường lần lượt nhận null, bool, int, float, hai list, hai dict, bytes, set). P không ném, G/P đồng nhất, phân bố 10 KĐĐ do hash, 10 KĐĐ do path, 10 spec_ref_sai, 10 spec_hash_lech. Tiêm lần lượt ValueError, OSError, TimeoutExpired từ subprocess.run vào từng lệnh 1–4 trên hàng nhận. Cả 12/12 trả KĐĐ, dừng đúng lệnh. P:2614–2624 bắt các lỗi vận chuyển, trả (−1, b""). Không có catch-all trong hàm mới. G:142 bắt OSError/SubprocessError, còn ValueError từ NUL tới G:819–820 thành KHONG_DO_DUOC/loi_bat_ngo. G:32,134–148 dùng tệp tạm, stdin tách riêng và hạn Git 120 s, P thu qua pipe với hạn mặc định 300 s. Vì vậy cùng thao tác chậm có thể hết hạn ở hai thời điểm khác nhau. Q1 quy định cách xử lý rc và dùng _git_do hiện hữu, không yêu cầu đồng bộ thời hạn. Chưa quan sát ngoại lệ thoát D4 trên dữ liệu đã đo. Đây không phải chứng minh vét cạn mọi giá trị YAML hay mọi sự cố môi trường.

## N1 · ca có mặt và điều thật sự được kiểm

T:21432–21483 dựng kho Git tạm bằng `_d1106_kho` (T:9466), ghi YAML và gọi CLI thật bằng `run`. Mỗi hàng so rc qua `_doi`, kiểm chuỗi thành công trên stdout khi và chỉ khi rc 0, chuỗi chưa đóng trên stderr khi rc 12. Tiếp đó so danh sách đã gộp khoảng trắng, thay merge OID bằng M, bao gồm cả dòng kết luận. Các trường hợp sau đều xanh.

| Hậu tố sau sr1985_n1_ | rc | Quan sát được đối chiếu |
|---|---:|---|
| khong_khoa | 0 | Lease không có khoá spec_ref, không dòng thiếu |
| dung, head_khac | 0 | Spec ghim hợp lệ, ở head_khac đường dẫn ấy trên HEAD chứa byte khác |
| 1554 | 12 | Một THIẾU D4 spec_ref, spec_ref_sai. So `_SR_1554` với giá trị YAML lấy bằng `git show 9269ce305e607f6ab9e14ea39c57375c12532914:ops/leases/wp1554-r5-g1-claude.yaml` cho True |
| bam_lech | 12 | Một THIẾU D4 spec_ref, spec_hash_lech do byte |
| kep | 12 | Hai THIẾU D4 theo thứ tự lease chưa hết hạn rồi spec_ref sai, kết luận thiếu D4 hai lần |
| chi_lease | 12 | Chỉ thiếu D4 lease, cùng 1554 tạo hai đối chứng đơn |
| mien_kep | 0 | Hai MIỄN D4 đúng lý do, kết luận CÓ MIỄN một mã D4 |
| mien_sai_neo, mien_sai_tac_gia | 12 | Hai THIẾU D4, không MIỄN |

Mọi ca dựng các mốc khác D4 ở trạng thái đạt. So danh sách loại được dòng THIẾU hoặc MIỄN của mốc khác. Không suy ra từ đây rằng test có đếm riêng số lần gọi từng mốc. **Đủ tình huống tối thiểu, chưa kiểm trọn điều kiện “toàn bộ dòng D4”** vì bộ lọc T:21454 bỏ cả dòng D4 không có một trong ba từ khoá. Xem F04 và D16–D17.

## N2 · đối chiếu và phân loại ngoại lệ

T:21384–21406 gọi G.doc_dac_ta với `str(w), dict(ls), "0"*40, "", "refs/heads/master"` và P._kiem_spec_ref với `w, dict(ls)`. OID lease và master không được dùng khi ghim. T:21302–21319 dựng commit, tree, blob thường và executable, tag, symlink, gitlink bằng Git thật. Đã tự đếm và chạy lại 36/36 hàng có khoá, trên cùng kho với hai bản sao mapping.

| Bước | Hàng bác | Hàng nhận hoặc đường đi tiếp |
|---|---|---|
| 1 | 4 gồm chữ hoa, LF cuối, số, vắng | nhan dùng sha256 thường đúng 64 ký tự |
| 2 | 9 gồm ba thành phần cấm, strip, chéo ngược, DEL, C1, số, vắng | nhan và nhan_100755 có đường dẫn sạch |
| 3 | 8 gồm null, số, #1554, sai namespace, OID ngắn, Git bác, x01, NUL | nhan và nhan_ref_dai khớp regex, Git rc 0. Nhánh không cần tồn tại |
| 4 | 2 gồm null và chuỗi khác | nhan thiếu khoá required, nhan_req_bang có khoá bằng |
| 5 | 9 gồm OID vắng, tree, blob, tag, tệp vắng, thư mục, symlink, gitlink, băm lệch | nhan và nhan_100755 qua cả hai mode, đúng một mục và byte khớp |

Đủ cấu trúc tối thiểu và các nhánh nhận nêu trong Q1. 4 byte đúng ↔ None, 7 Do(spec_ref_sai), 3 Do(spec_hash_lech), 21 KhongDoDuoc, 1 ValueError ↔ KĐĐ. Hai hàng b3_nul và b3_x01 **chỉ** khác ký tự giữa a và b, cùng OID commit hợp lệ (lần đo `78cdd7b751b89da0f2a48b812bb1a1644b78078c`), các trường trước giống nhau và đạt. Bên G, NUL ném ValueError còn x01 cho Do(spec_ref_sai). Bên P, rc −1 → KĐĐ và rc 1 → spec_ref_sai. T:21409–21429 là ca riêng tiêm bảy tình huống sau đối chứng không tiêm.

**Thử cơ chế báo lỗi riêng.** Đo bằng `chay_suite` trên bản sao H, thay tạm từng hàm trong tiến trình thử, hoàn nguyên sau mỗi lượt. Lỗi nạp module và RuntimeError của G tại hàng nhận nhan đều cho `_TinDungGia` có CliSapDo. OSError khi dựng kho ở `_g` hiện riêng dạng `str` “OSError: fixture”, không thành KĐĐ và không được tính giết. RuntimeError do G ném ở b3_nul hay b1_hoa vẫn cho ca xanh vì T:21398–21401 quy mọi ngoại lệ khác ở hàng bác về KĐĐ theo tầng quyet_dinh. Cách ánh xạ đó theo N2, riêng ca xanh không chứng minh loại ngoại lệ thực tế. Đã đo trực tiếp từng kết quả ở trên. Ngoại lệ từ P được T:21374–21375 bắt riêng, làm assertion đỏ. **Còn hở ở cách nhận mã** bằng startswith và khả năng phân biệt các nhánh, xem F01–F04.

## N3 · nghĩa vụ 1 · bảng đo tại H

**114 đột biến, 65 giết, 48 sống, 1 tín dụng giả, 0 chưa đo được.** Chọn các nhánh trả về, từng điều kiện và ranh giới của Q1.1–5, thứ tự, việc dừng sớm, nguồn và đối số Git, cùng vị trí gọi, điều kiện, mã, số dòng Q2. Đây là tập đã đo, không tuyên bố bao hết mọi biến thể có thể viết.

- Xác minh byte mã và test bằng `git show HEAD:tệp`. Với mỗi biến thể, sao chép cả thư mục `.claude/dev` vào thư mục tạm mới, thay một điểm như hàng tương ứng trong P, giữ launcher. Dùng Python 3, tắt bytecode, import T từ H, gọi `T.chay_suite(script_ban_sao, tmp, tap_id)`. G lấy từ clone. Đối chứng cả H trực tiếp lẫn bản sao nguyên vẹn đều xanh 12/12.
- Đã chạy đủ 12 ID trên từng biến thể. Với một số biến thể Q1, chạy N2 và tiêm trước rồi bổ sung 10 ca CLI trên bản sao cùng phép thay. Các trình đo rc 0. Tổng 1.368 cặp biến thể–ID cho 1.219 xanh và 149 đỏ. Một hàng chỉ nêu một ca phân biệt. “Cùng ca xanh” là đúng ID cột bên, kết quả None trên H. “12 xanh” bao gồm đủ ID nêu ở bảng đối chứng. Chỉ chấm trên test có sẵn ở H, không cộng điểm từ phép đo bổ sung của reviewer.
- Đã đọc loại và thông điệp lỗi, loại rc ngoài 0/12, sự cố trước D4 và ngoại lệ không bắt. H01, P01, R01 là assertion có chủ đích ở T:21375 về hợp đồng không ném ra D4. Ngoại lệ đã được _sr_pl_ket bắt và chuyển thành AssertionError trong N2. Tách số này ra thì có 62 giết bằng sai kết quả và 3 bằng assertion bắt ngoại lệ. B12 dùng assertion sai kết quả của ls_hai. A01 dù T trả str có chữ AssertionError vẫn là CLI sập rc 1, không tính. Không có _TinDungGia trong 1.368 cặp.
- “Vá F…” chỉ đến finding cần sửa test. Mọi hàng sống hay tín dụng giả đều có nơi xử lý. Không tự miễn. Các phép thử đường dẫn bất thường chỉ dùng đầu vào có sẵn trong _SR_BANG.

### Khoá spec_ref

| ID · dòng P | Nguyên bản | Biến thể | Ca đỏ và điểm phân biệt | Kết quả | Đối chứng H | Xử lý |
|---|---|---|---|---|---|---|
| A01 · 4368 | `vắng spec_ref → None` | bỏ | `sr1985_n1_khong_khoa` · rc 1 | tín dụng giả | cùng ca xanh | vá F04 |
| A02 · 4368 | `"spec_ref" not in ls` | `not ls.get("spec_ref")` | `sr1985_n2_dong_nhat_bo_thu` · b3_null | giết | cùng ca xanh | — |
| A03 · 4368 | `"spec_ref" not in ls` | `"spec_ref" not in ls or "spec_hash" not in ls` | `sr1985_n2_dong_nhat_bo_thu` · b1_vang | giết | cùng ca xanh | — |
| A04 · 4368 | `"spec_ref" not in ls` | `"spec_ref" not in ls or "spec_path" not in ls` | `sr1985_n2_dong_nhat_bo_thu` · b2_vang | giết | cùng ca xanh | — |
| A05 · 4369 | `return None` | `return "KHÔNG ĐO ĐƯỢC"` | `sr1985_n1_khong_khoa` · rc 12 | giết | cùng ca xanh | — |
| A06 · 4368 | `"spec_ref" not in ls` | `"spec_ref" not in ls and "spec_sha256_required" not in ls` | Không có (12 xanh) | sống | 12 xanh | vá F01 |

### Q1.1 · hash

| ID · dòng P | Nguyên bản | Biến thể | Ca đỏ và điểm phân biệt | Kết quả | Đối chứng H | Xử lý |
|---|---|---|---|---|---|---|
| H01 · 4371 | `type(bam) is str and` | bỏ vế | `sr1985_n2_dong_nhat_bo_thu` · b1_so · bắt TypeError | giết | cùng ca xanh | — |
| H02 · 4371 | `and re.fullmatch(r"[0-9a-f]{64}", bam)` | bỏ vế | `sr1985_n2_dong_nhat_bo_thu` · b1_hoa | giết | cùng ca xanh | — |
| H03 · 4371 | `re.fullmatch` | `re.match` | `sr1985_n2_dong_nhat_bo_thu` · b1_xuong_dong | giết | cùng ca xanh | — |
| H04 · 4371 | `0-9a-f` | `0-9A-Fa-f` | `sr1985_n2_dong_nhat_bo_thu` · b1_hoa | giết | cùng ca xanh | — |
| H05 · 4371 | `{64}` | `{63,65}` | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| H06 · 4371 | `[0-9a-f]` | `[a-z0-9]` | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| H07 · 4372 | `KĐĐ · hash` | `return None` | `sr1985_n2_dong_nhat_bo_thu` · b1_hoa | giết | cùng ca xanh | — |
| H08 · 4371 | `kiểu bam sai → bác` | `kiểu sai → None` | `sr1985_n2_dong_nhat_bo_thu` · b1_so | giết | cùng ca xanh | — |

### Q1.2 · path

| ID · dòng P | Nguyên bản | Biến thể | Ca đỏ và điểm phân biệt | Kết quả | Đối chứng H | Xử lý |
|---|---|---|---|---|---|---|
| P01 · 4373 | `type(duong) is str and` | bỏ vế | `sr1985_n2_dong_nhat_bo_thu` · b2_so · bắt AttributeError | giết | cùng ca xanh | — |
| P02 · 4373 | `duong == duong.strip() and` | bỏ vế | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| P03 · 4373 | `"\\" not in duong and` | bỏ vế | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| P04 · 4373 | `and not re.search(r"[\x00-\x1f\x7f-\x9f]", duong)` | bỏ vế | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| P05 · 4373 | `\x00-\x1f` | bỏ vế | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| P06 · 4373 | `\x7f-\x9f` | bỏ vế | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| P07 · 4373 | `\x7f-\x9f` | `\x80-\x9f` | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| P08 · 4373 | `\x7f-\x9f` | `\x7f` | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| P09 · 4374 | `tập thành phần cấm` | `bỏ ""` | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| P10 · 4374 | `tập thành phần cấm` | `bỏ "."` | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| P11 · 4374 | `tập thành phần cấm` | `bỏ ".."` | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| P12 · 4374 | `kiểm đủ tập thành phần cấm` | bỏ | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| P13 · 4375 | `KĐĐ · path` | `return None` | `sr1985_n2_dong_nhat_bo_thu` · b2_cham_cham | giết | cùng ca xanh | — |
| P14 · 4373 | `kiểu duong sai → bác` | `kiểu sai → None` | `sr1985_n2_dong_nhat_bo_thu` · b2_so | giết | cùng ca xanh | — |

### Q1.3 · ref

| ID · dòng P | Nguyên bản | Biến thể | Ca đỏ và điểm phân biệt | Kết quả | Đối chứng H | Xử lý |
|---|---|---|---|---|---|---|
| R01 · 4376 | `if type(ref) is str else None` | bỏ vế | `sr1985_n2_dong_nhat_bo_thu` · b3_null · bắt TypeError | giết | cùng ca xanh | — |
| R02 · 4376 | `regex Q1.3` | `re.fullmatch(r"(.+)@(.+)", ref)` | `sr1985_n2_dong_nhat_bo_thu` · b3_khong_heads | giết | cùng ca xanh | — |
| R03 · 4376 | `refs/heads/` | `refs/[^/]+/` | `sr1985_n2_dong_nhat_bo_thu` · b3_khong_heads | giết | cùng ca xanh | — |
| R04 · 4376 | `cấm \s trong regex` | bỏ vế | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| R05 · 4376 | `cấm @ trong phần nhánh` | bỏ vế | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| R06 · 4376 | `cấm dấu hai chấm trong regex` | bỏ vế | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| R07 · 4376 | `cấm dấu chéo ngược trong regex` | bỏ vế | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| R08 · 4376 | `{40}` | `{39,40}` | `sr1985_n2_dong_nhat_bo_thu` · b3_oid_ngan | giết | cùng ca xanh | — |
| R09 · 4376 | `[0-9a-f]` | `[0-9a-fA-F]` | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| R10 · 4376 | `re.fullmatch` | `re.match` | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| R11 · 4377 | `_git_do(root, "check-ref-format", m[1])[0]` | `0` | `sr1985_n2_dong_nhat_bo_thu` · b3_format | giết | cùng ca xanh | — |
| R12 · 4378 | `(0, 1)` | `(0,)` | `sr1985_n2_dong_nhat_bo_thu` · b3_null | giết | cùng ca xanh | — |
| R13 · 4378 | `(0, 1)` | `(0, 1, 128)` | `sr1985_tiem_loi_git` · ref_128 | giết | cùng ca xanh | — |
| R14 · 4378 | `(0, 1)` | `(0, 1, -1)` | `sr1985_n2_dong_nhat_bo_thu` · b3_nul | giết | cùng ca xanh | — |
| R15 · 4378 | `rc ngoài (0,1) → KĐĐ` | bỏ | `sr1985_n2_dong_nhat_bo_thu` · b3_nul | giết | cùng ca xanh | — |
| R16 · 4379 | `KĐĐ · rc ref` | `return None` | `sr1985_n2_dong_nhat_bo_thu` · b3_nul | giết | cùng ca xanh | — |
| R17 · 4381 | `spec_ref_sai` | `spec_hash_lech` | `sr1985_n2_dong_nhat_bo_thu` · b3_null | giết | cùng ca xanh | — |
| R18 · 4376 | `[^\s@:\\]+` | `[a-zA-Z0-9_./-]+` | `sr1985_n2_dong_nhat_bo_thu` · b3_nul | giết | cùng ca xanh | — |
| R19 · 4376 | `[0-9a-f]` | `[a-z0-9]` | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| R20 · 4376 | `re.fullmatch` | `re.search` | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| R21 · 4380 | `if rc:` | `if not m:` | `sr1985_n2_dong_nhat_bo_thu` · b3_format | giết | cùng ca xanh | — |
| R22 · 4376 | `kiểu ref sai → bác` | `kiểu sai → None` | `sr1985_n2_dong_nhat_bo_thu` · b3_null | giết | cùng ca xanh | — |

### Q1.4 · required

| ID · dòng P | Nguyên bản | Biến thể | Ca đỏ và điểm phân biệt | Kết quả | Đối chứng H | Xử lý |
|---|---|---|---|---|---|---|
| Q01 · 4382 | `ls.get("spec_sha256_required", bam)` | `ls.get("spec_sha256_required")` | `sr1985_n2_dong_nhat_bo_thu` · nhan | giết | cùng ca xanh | — |
| Q02 · 4382 | `ls.get("spec_sha256_required", bam)` | `(ls.get("spec_sha256_required") or bam)` | `sr1985_n2_dong_nhat_bo_thu` · b4_null | giết | cùng ca xanh | — |
| Q03 · 4382 | `kiểm required` | bỏ | `sr1985_n2_dong_nhat_bo_thu` · b4_null | giết | cùng ca xanh | — |
| Q04 · 4383 | `spec_hash_lech` | `spec_ref_sai` | `sr1985_n2_dong_nhat_bo_thu` · b4_null | giết | cùng ca xanh | — |
| Q05 · 4382 | `!=` | `is not` | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| Q06 · 4383 | `spec_hash_lech` | `spec_hash_lech_khac` | Không có (12 xanh) | sống | 12 xanh | vá F04 |
| Q07 · 4383 | `required bằng → Q1.5` | `required bằng → None` | Không có (12 xanh) | sống | 12 xanh | vá F01 |

### Q1.5 · nguồn, mode, số mục, rc và byte

| ID · dòng P | Nguyên bản | Biến thể | Ca đỏ và điểm phân biệt | Kết quả | Đối chứng H | Xử lý |
|---|---|---|---|---|---|---|
| B01 · 4384 | `cat-file -t và kiểm kết quả` | bỏ | `sr1985_n2_dong_nhat_bo_thu` · b5_tree | giết | cùng ca xanh | — |
| B02 · 4385 | `rc != 0 or` | bỏ vế | Không có (12 xanh) | sống | 12 xanh | vá F02 |
| B03 · 4385 | `or loai.strip() != b"commit"` | bỏ vế | `sr1985_n2_dong_nhat_bo_thu` · b5_tree | giết | cùng ca xanh | — |
| B04 · 4385 | `!= b"commit"` | `not in (b"commit", b"tag")` | `sr1985_n2_dong_nhat_bo_thu` · b5_tag | giết | cùng ca xanh | — |
| B05 · 4385 | `!= b"commit"` | `not in (b"commit", b"tree")` | `sr1985_n2_dong_nhat_bo_thu` · b5_tree | giết | cùng ca xanh | — |
| B06 · 4385 | `!= b"commit"` | `not in (b"commit", b"blob")` | Không có (12 xanh) | sống | 12 xanh | vá F02 |
| B07 · 4387 | `"--literal-pathspecs",` | bỏ vế | Không có (12 xanh) | sống | 12 xanh | vá F02 |
| B08 · 4387 | `"-z",` | bỏ vế | `sr1985_n2_dong_nhat_bo_thu` · nhan | giết | cùng ca xanh | — |
| B09 · 4387 | `m[2]` | `"HEAD"` | `sr1985_n2_dong_nhat_bo_thu` · nhan | giết | cùng ca xanh | — |
| B10 · 4389 | `rc == 0 and` | bỏ vế | `sr1985_tiem_loi_git` · ls_128 | giết | cùng ca xanh | — |
| B11 · 4389 | `len(muc) == 1` | `len(muc) >= 1` | `sr1985_tiem_loi_git` · ls_hai | giết | cùng ca xanh | — |
| B12 · 4389 | `and len(muc) == 1` | bỏ vế | `sr1985_tiem_loi_git` · ls_hai | giết | cùng ca xanh | — |
| B13 · 4389 | `100644\|100755` | `100644` | `sr1985_n2_dong_nhat_bo_thu` · nhan_100755 | giết | cùng ca xanh | — |
| B14 · 4389 | `100644\|100755` | `100755` | `sr1985_n2_dong_nhat_bo_thu` · nhan | giết | cùng ca xanh | — |
| B15 · 4389 | `100644\|100755` | `[0-9]{6}` | `sr1985_n2_dong_nhat_bo_thu` · b5_symlink | giết | cùng ca xanh | — |
| B16 · 4389 | `100644\|100755` | `100644\|100755\|120000` | `sr1985_n2_dong_nhat_bo_thu` · b5_symlink | giết | cùng ca xanh | — |
| B17 · 4389 | `blob` | `[a-z]+` | Không có (12 xanh) | sống | 12 xanh | vá F02 |
| B18 · 4389 | `(?:100644\|100755) blob` | `[0-9]{6} [a-z]+` | `sr1985_n2_dong_nhat_bo_thu` · b5_symlink | giết | cùng ca xanh | — |
| B19 · 4393 | `kiểm rc cat-file blob` | bỏ | `sr1985_tiem_loi_git` · blob_am | giết | cùng ca xanh | — |
| B20 · 4393 | `!= 0` | `< 0` | `sr1985_tiem_loi_git` · blob_1 | giết | cùng ca xanh | — |
| B21 · 4393 | `!= 0` | `> 0` | `sr1985_tiem_loi_git` · blob_am | giết | cùng ca xanh | — |
| B22 · 4395 | `so sha256 blob` | bỏ | `sr1985_n2_dong_nhat_bo_thu` · b5_bam_lech | giết | cùng ca xanh | — |
| B23 · 4396 | `spec_hash_lech` | `spec_ref_sai` | `sr1985_n2_dong_nhat_bo_thu` · b5_bam_lech | giết | cùng ca xanh | — |
| B24 · 4386 | `KĐĐ · commit` | `return None` | `sr1985_n2_dong_nhat_bo_thu` · b5_vang | giết | cùng ca xanh | — |
| B25 · 4391 | `KĐĐ · ls-tree` | `return None` | `sr1985_n2_dong_nhat_bo_thu` · b5_tep_vang | giết | cùng ca xanh | — |
| B26 · 4394 | `KĐĐ · rc blob` | `return None` | `sr1985_tiem_loi_git` · blob_am | giết | cùng ca xanh | — |
| B27 · 4385 | `rc != 0` | `rc < 0` | Không có (12 xanh) | sống | 12 xanh | vá F02 |
| B28 · 4389 | `rc == 0` | `rc <= 0` | Không có (12 xanh) | sống | 12 xanh | vá F02 |
| B29 · 4387 | `m[2]` | `"refs/heads/master"` | `sr1985_n2_dong_nhat_bo_thu` · nhan | giết | cùng ca xanh | — |
| B30 · 4387 | `ls-tree OID ghim` | `thử thêm HEAD khi stdout rỗng` | Không có (12 xanh) | sống | 12 xanh | vá F02 |
| B31 · 4393 | `rc blob rồi so băm` | `so băm rồi rc` | Không có (12 xanh) | sống | 12 xanh | vá F02 |
| B32 · 4384 | `m[2]` | `"HEAD"` | `sr1985_n2_dong_nhat_bo_thu` · b5_tree | giết | cùng ca xanh | — |
| B33 · 4395 | `hashlib.sha256(b)` | `hashlib.sha256(b.rstrip())` | `sr1985_n2_dong_nhat_bo_thu` · nhan | giết | cùng ca xanh | — |
| B34 · 4387 | `"--",` | bỏ vế | Không có (12 xanh) | sống | 12 xanh | vá F02 |
| B35 · 4389 | `(?:100644\|100755) blob` | `(?:100644\|100755\|040000) (?:blob\|tree)` | Không có (12 xanh) | sống | 12 xanh | vá F02 |
| B36 · 4389 | `(?:100644\|100755) blob` | `(?:100644\|100755\|160000) (?:blob\|commit)` | Không có (12 xanh) | sống | 12 xanh | vá F02 |

### Q1 · đổi thứ tự nguyên khối, giữ return None cuối hàm

| ID · dòng P | Nguyên bản | Biến thể | Ca đỏ và điểm phân biệt | Kết quả | Đối chứng H | Xử lý |
|---|---|---|---|---|---|---|
| O01 · 4371 | `Q1.1 → Q1.2` | `Q1.2 → Q1.1` | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| O02 · 4373 | `Q1.2 → Q1.3` | `Q1.3 → Q1.2` | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| O03 · 4376 | `Q1.3 → Q1.4` | `Q1.4 → Q1.3` | Không có (12 xanh) | sống | 12 xanh | vá F01 |
| O04 · 4382 | `Q1.4 → Q1.5` | `Q1.5 → Q1.4` | Không có (12 xanh) | sống | 12 xanh | vá F01 |

### Q2 · lệnh gọi và dòng D4

| ID · dòng P | Nguyên bản | Biến thể | Ca đỏ và điểm phân biệt | Kết quả | Đối chứng H | Xử lý |
|---|---|---|---|---|---|---|
| D01 · 4435 | `gọi và ghi D4 spec_ref` | bỏ | `sr1985_n1_1554` · rc 0 | giết | cùng ca xanh | — |
| D02 · 4435 | `gọi trong if not sai` | `đưa cả 2 dòng ra sau khối` | Không có (12 xanh) | sống | 12 xanh | vá F03 |
| D03 · 4435 | `if (ly_do` | `elif (ly_do` | `sr1985_n1_kep` · lệch dòng | giết | cùng ca xanh | — |
| D04 · 4436 | `D4 spec_ref:` | `D3 spec_ref:` | `sr1985_n1_1554` · lệch dòng | giết | cùng ca xanh | — |
| D05 · 4436 | `D4 spec_ref:` | `D4 ref:` | `sr1985_n1_1554` · lệch dòng | giết | cùng ca xanh | — |
| D06 · 4435 | `is not None:` | `is not None and not ly_do.startswith("KHÔNG ĐO ĐƯỢC"):` | Không có (12 xanh) | sống | 12 xanh | vá F03 |
| D07 · 4435 | `is not None:` | `is not None and "spec_sha256_required" not in ls:` | Không có (12 xanh) | sống | 12 xanh | vá F03 |
| D08 · 4435 | `if (ly_do` | `if not thieu and (ly_do` | `sr1985_n1_kep` · lệch dòng | giết | cùng ca xanh | — |
| D09 · 4436 | `{ly_do}` | `luôn in spec_ref_sai` | `sr1985_n1_1554` · lệch dòng | giết | cùng ca xanh | — |
| D10 · 4436 | `{ly_do}` | `{ly_do}\nD4 thêm` | `sr1985_n1_mien_kep` · lệch dòng | giết | cùng ca xanh | — |
| D11 · 4435 | `is not None:` | `is not None and ls.get("spec_ref") is not None:` | Không có (12 xanh) | sống | 12 xanh | vá F03 |
| D12 · 4436 | `1 dòng D4 spec_ref` | `lặp 2 lần` | `sr1985_n1_1554` · lệch dòng | giết | cùng ca xanh | — |
| D13 · 4435 | `if (ly_do` | `if bb["landed"] and (ly_do` | Không có (12 xanh) | sống | 12 xanh | vá F03 |
| D14 · 4435 | `spec_ref_sai` | `spec_ref_sai_v2` | `sr1985_n1_1554` · lệch dòng | giết | cùng ca xanh | — |
| D15 · 4435 | `giữ KĐĐ tại D4` | `D4 KĐĐ → spec_ref_sai` | Không có (12 xanh) | sống | 12 xanh | vá F03 |
| D16 · 4436 | `chỉ ghi thieu` | `in thêm dòng D4 trần trên stderr` | Không có (12 xanh) | sống | 12 xanh | vá F04 |
| D17 · 4436 | `chỉ ghi thieu` | `in thêm dòng D4 trần trên stdout` | Không có (12 xanh) | sống | 12 xanh | vá F04 |

## Findings và phép đo phân biệt bổ sung

### F01 · P2 · `spec-ref-acceptance-coverage` · Ma trận chưa phân biệt điều kiện đầu tiên hỏng

**T:21335–21368, 21384–21406.** Mỗi hàng chủ yếu chỉ đổi một trường. Các nhánh sai dễ trả cùng nhóm lý do ở một bước muộn hơn. 28 biến thể sống ở phần khoá, bước 1–4 và thứ tự. Dưới đây là kết quả khi chạy thêm cùng fixture trên H và trên bản sao mang đúng biến thể đã nêu.

- A06 vẫn xanh khi đổi điều kiện vắng khoá thành đòi vắng cả required. Trên mapping vắng spec_ref nhưng có required, P gốc trả None, A06 ném KeyError. Nên thêm ca trực tiếp chỉ cho P vì G có chủ đích dò nguồn khi thiếu khoá.
- H05, H06 cho qua hash 63 ký tự hoặc 64 ký tự có chữ thường ngoài hex. H dừng trước Git, hai biến thể gọi đủ 4 lệnh rồi mới trả spec_hash_lech. Thêm cận độ dài và ký tự ngoài tập.
- P02–P12 đều xanh. Nhiều hàng b2 nếu lọt kiểm tra vẫn thất bại khi tìm tệp ở bước 5. Ghép chính các hàng b2 hiện có với b3_null, H trả KĐĐ do đường dẫn còn P02–P04 và P06–P12 trên hàng tương ứng trả spec_ref_sai. P05 không có hàng spec_path chứa C0, đã đếm được 0. Nên thêm đại diện C0 nội bộ và kiểm rằng Git chưa được gọi. Dùng lại các đường dẫn bất thường đã có, không cần dựng đường dẫn thoát cây.
- R04, R05, R09, R10, R20 trả None lần lượt với khoảng trắng Unicode không ngắt, ký tự @ giữa tên nhánh, OID viết hoa, hậu tố và tiền tố thừa. R19 trả KĐĐ khi thay chữ số cuối bằng ký tự ngoài hex. Cả sáu mẫu trên H đều trả spec_ref_sai trước Git. R06 và R07 có thể bị Git bác tiếp cùng mã nếu regex bỏ sót dấu hai chấm hay chéo ngược. Kiểm không gọi Git khi regex đã phải bác.
- Q05 sống vì nhan_req_bang dùng chung đối tượng `_SR_H` cho cả hai khoá, đã đo phép `is` ra True. Sau một vòng YAML, hai chuỗi bằng nhau nhưng khác đối tượng, H nhận còn Q05 trả spec_hash_lech. Với required bằng và b5_vang, H trả KĐĐ còn Q07 trả None. Cần cả hai tổ hợp.
- O01–O04 đều sống. Trên bốn cặp lỗi đã nêu ở phần Q1, O01 đổi lý do từ hash sang path nhưng cùng KĐĐ, O02 trả spec_ref_sai, O03 trả spec_hash_lech, O04 trả KĐĐ sau hai lệnh thay vì spec_hash_lech sau một lệnh. Thêm hàng nhiều lỗi, so lý do cụ thể hoặc dấu vết dừng khi cùng mã. Không đổi thứ tự của mã gốc.

### F02 · P2 · `spec-ref-acceptance-coverage` · Tiêm lỗi Git trúng hai lệnh và thiếu đối chứng nguồn

**T:21348–21367, 21409–21429.** 11 biến thể sống. Đáng chú ý nhất là B02. Bỏ riêng `rc != 0 or` ở P:4385 vẫn qua cả 12 ca. Bọc ghi dấu vết ngay trong lượt loai_am của `sr1985_tiem_loi_git` cho kết quả sau.

| Bản | check-ref-format | cat-file -t | ls-tree | cat-file blob | Kết quả ca |
|---|---:|---|---:|---|---|
| H | 0 | −1, stdout commit | dừng | dừng | xanh |
| B02 | 0 | −1, stdout commit | 0 | −1, stdout commit | xanh |

T:21422 kiểm `lenh in a` nên `"cat-file"` khớp cả hai. Khi chỉ tiêm vào cặp đối số `("cat-file", "-t")`, giữ stdout hợp lệ, H trả KĐĐ còn B02 trả None với rc −1 và B27 trả None với rc 128. Tương tự, tiêm −1 chỉ vào ls-tree làm B28 nhận thay vì KĐĐ. Tiêm rc 1 kèm byte khác vào cat-file blob làm B31 báo spec_hash_lech thay vì KĐĐ. Hai hàng lỗi blob có sẵn đều dùng byte đúng, không phát hiện việc băm trước khi kiểm rc.

Cùng lớp còn các điểm sau.

- B06 cho blob qua kiểm commit, số lệnh ở b5_blob tăng 2 → 3. B35 và B36 cho thư mục hoặc gitlink lọt tiếp, số lệnh tăng 3 → 4, cat-file blob rc 128. Cả ba vẫn KĐĐ. Với B17, tiêm một dòng ls-tree sai **kiểu** nhưng giữ mode thường và OID blob thật cho H trả KĐĐ và B17 trả None. Đây là đầu ra giả lập ngoài ma trận Git thật.
- B07, B34 vẫn nhận hàng nhan. Đã bọc lệnh và thấy lần lượt mất `--literal-pathspecs` và `--`. Nên đối chiếu argv khi chuyển tiếp tới Git thật.
- B30 thử thêm HEAD nếu ls-tree không có mục. Đặt đúng byte tại HEAD cho đường dẫn có sẵn của b5_tep_vang, giữ tệp vắng ở OID ghim. H dừng sau ba lệnh với KĐĐ, B30 đi năm lệnh và trả None. Ca head_khac hiện có thử chiều tệp ghim đúng, không phân biệt chiều này.

**Đề xuất vá chung.** Chỉ tiêm một lần vào đúng lệnh và đối số, ghi số lần tiêm, đối chiếu chuỗi lệnh, rc âm/dương và điểm dừng. Với lệnh đọc blob thất bại, dùng cả byte khớp và lệch, kiểm không băm stdout lỗi. Thêm đối chứng nguồn ngược ở kho thật. Giữ phần giả lập tách khỏi N2.

### F03 · P2 · `spec-ref-acceptance-coverage` · Sáu nhánh tích hợp D4 chưa có ca phân biệt

**T:21467–21483, P:4422–4438.** Ma trận gọi trực tiếp hàm nên không thấy việc CLI bỏ qua hoặc đổi lý do. Ở N1, D1 và D2 luôn đạt, không có ca KĐĐ, ref null hay required sai. Đã chạy CLI trên hai bản với cùng kho và mapping, đo được các chênh lệch sau.

| Biến thể | Thay đổi đầu vào so với ca nhận | H | Biến thể |
|---|---|---|---|
| D02 | thiếu revision ở M8 và b3_x01 | rc 12 chỉ D1 | rc 12 D1 và D4 |
| D06 | b3_nul | rc 12 D4 KĐĐ | rc 0 |
| D07 | b4_null | rc 12 D4 spec_hash_lech | rc 0 |
| D11 | b3_null | rc 12 D4 spec_ref_sai | rc 0 |
| D13 | landed=false và b3_x01 | rc 12 D2 và D4 | rc 12 chỉ D2 |
| D15 | b3_nul | rc 12 D4 KĐĐ | rc 12 D4 spec_ref_sai |

Thêm ca CLI có D1 đạt cho từng nhóm kết quả và khoá hiện diện, kiểm đủ mã và dòng. Dành ca tích hợp riêng ngoài nhóm N1 tối thiểu cho D1 sai và D2 sai để kiểm vị trí trong khối. Giữ ca kép lease và các đối chứng miễn đã giết D03, D08.

### F04 · P2 · `acceptance-observation` · Bộ so bỏ lọt dòng D4, nhận nhầm mã và không phân biệt CLI sập

**T:21370–21381, 21449–21456, 262–264, 9294–9307.** Đã quét cả hai luồng, mã lý do và đường phân loại lỗi. Có 3 biến thể sống và 1 tín dụng giả.

- D16, D17 in thêm một dòng `D4 thêm` sau append trên stderr hoặc stdout. Cả 12 ca đều xanh ở từng bản. Chạy CLI với b3_x01 cho thấy đúng dòng thừa bên cạnh dòng THIẾU D4, rc vẫn 12. T:21454 chỉ giữ dòng có THIẾU, MIỄN hoặc ĐÓNG ĐƯỢC. So tất cả dòng D4 trên cả hai luồng cùng các dòng kết luận, kể cả dòng D4 trần hoặc sai nhãn. Giữ so đúng số lượng, thứ tự và chuẩn hoá khoảng trắng.
- Q06 thay mã bước 4 bằng `spec_hash_lech_khac`. Với b4_null hàm thật ở bản đột biến trả đúng chuỗi sai đó, nhưng T:21379 dùng startswith nên N2 chấp nhận. So trọn mã trước dấu phân tách cho hai mã Do. Chỉ KĐĐ được phép so tiền tố. D14 cho thấy nhánh #1554 qua CLI đã phân biệt được đuôi mã sai.
- A01 bỏ hẳn nhánh vắng khoá, CLI ném KeyError, `sr1985_n1_khong_khoa` báo `str` chứa AssertionError đòi 0 được 1 và traceback. Đó là **tín dụng giả** theo N3. Ngược lại A05 trả lý do sai có kiểm soát, rc 12, ca này giết hợp lệ. Nên phân loại riêng rc ngoài 0/12 và lỗi dựng fixture trước khi so rc kỳ vọng. Thêm ca có tên gọi P trực tiếp qua bộ kiểm không ném cho mapping thiếu khoá, tách khỏi so G. Đã thử thêm bằng _sr_pl_ket, H trả None còn A01 và A06 bị bắt bằng assertion KeyError. Không đưa ca thêm này vào điểm N3.

### F05 · P2 · `ruff-baseline-drift` · N4 không đạt theo nền ghi trong đặc tả

**Đặc tả §5 N4, T:13177, 13653, 13800.** Đây là vướng mắc nghiệm thu có sẵn trên B. Đa tập bắt buộc H = C sai đúng ba phần tử mỗi chiều ở F811 như bảng N4, trong khi H = B đúng từng phần tử. Xếp P2 vì tiêu chí đóng băng chưa đạt. Không quy ba cảnh báo này cho thay đổi #1985.

Đề nghị trình chủ kho xử lý riêng delta số dòng đã đo, qua miễn đúng phạm vi hoặc sửa tiêu chí theo thẩm quyền rồi đo lại. Có thể chốt so B và H, giữ bảng C→B làm bằng chứng. Không tự đổi mốc, dời mã cũ hoặc thêm noqa để làm khớp kết quả. Chưa có miễn trong phạm vi review.

## Bảng lớp · ADR-0068 Q1, ADR-0060 M1–M2

Mọi dòng lấy nguồn review mã lượt 1 trên H = `16771de3aa0cc7fce72bf54e229d0a98b8db7f94`. Đếm riêng 5 finding, 3 lớp mở. 49 kết quả N3 cần xử lý là biểu hiện kiểm thử, không phải 49 lỗi độc lập trên mã sản phẩm. Ba delta F811 thuộc cùng một nguyên nhân nền.

| class_slug | IDs và phạm vi đã quét | Trạng thái · mức cao nhất | Cách vá chung và phép kiểm đóng |
|---|---|---|---|
| spec-ref-acceptance-coverage | F01, F02, F03 · 28 + 11 + 6 biến thể sống, toàn bộ Q1–Q2 | mo · P2 | Bổ sung tổ hợp có thể phân biệt đầu vào, bước dừng và vị trí gọi, tiêm đúng một lệnh. Chạy lại cả ca nhận và bác, cả hai chiều nguồn, 4 cặp thứ tự và CLI. Từng biến thể phải có assertion phân biệt hợp lệ hoặc miễn được chủ kho chốt |
| acceptance-observation | F04 · 3 sống và 1 tín dụng giả, cả hai luồng, mã hàm, rc, ngoại lệ | mo · P2 | So nguyên mã và mọi dòng D4, tách lỗi hạ tầng. Chạy lại A01, D16, D17, Q06, giữ đối chứng A05 và D14, không tính CLI sập |
| ruff-baseline-drift | F05 · 3 thông báo F811, toàn bộ 16 chẩn đoán trên mỗi mốc | mo · P2 | Giải quyết mốc N4 đúng thẩm quyền. Đo nguyên đa tập trên hai tệp theo mốc được duyệt, ghi riêng miễn nếu có |

Lượt mã đầu tiên, `doi_chieu=[]`, chưa có chuyển tiếp cùng loại để đo tỷ lệ đóng. Hai slug đầu giữ nguyên từ §5b đặc tả. Mỗi lớp có hai lần kế thừa, lượt này cộng một lần mỗi lớp dù có nhiều finding. Theo ADR-0069 Q4, đã tới ngưỡng phải xét lại cách làm và ghi mục sổ `xet_lai_cach_lam` mới cho mỗi lớp neo `(ma, 1)` trước khi vá tiếp. Khi tính tổng, điều phối cần cộng các lượt khác loại đủ điều kiện theo Q4. Không suy ra dừng cứng chỉ từ hai lần kế thừa cộng lượt này. Phiên chỉ đọc không đăng sổ hoặc thay đổi trạng thái kho.

## Kết luận

**changes_requested** trên H. 0 P0, 0 P1, 5 P2, 0 P3 mở. Chưa thấy sai hành vi Q1–Q4 trong mã gốc trên các ca đã đo. Các lỗi ở phép kiểm làm lọt cả biến thể có thể trả rc 0 khi phải thiếu D4. N4 còn lệch nền. Cần xử lý F01–F05 trước khi xét lại approval. Windows M3 required ở bước 2 và M9 là hai nghĩa vụ riêng chưa chạy trong lượt này. Toàn suite ngoài sr1985 và CI cũng not_run.

Đã kiểm lại `git status --porcelain --ignored`, `git diff --exit-code`, `git diff --cached --exit-code`, `git diff --check 5ffa0ac..HEAD` đều rc 0 và không có đầu ra. HEAD/tree/cha, băm spec và băm danh sách index `git ls-files -s | sha256sum` giữ nguyên, băm index `e348284e96d2214bc555c10d0d27e5812fcc034147722ac115b73b58f8dee126`. So SHA-256 của P, T, launcher và G trước và sau đột biến đều khớp. Sandbox workspace-write, áp dụng chỉ đọc với clone, cache và dữ liệu thử ngoài clone. Các mốc so chỉ xác nhận không có thay đổi quan sát được ở hai đầu. Không push nhánh được giao hay gọi dịch vụ ngoài.

KET_LUAN: changes_requested

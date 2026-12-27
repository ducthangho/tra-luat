tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
---
kieu: dac_ta_packet
packet: KIEM-DONG-WP-SPEC-REF-5
packet_id: kiem-dong-wp-spec-ref-5
revision: 1
packet_issue: 1985
review_class: sensitive
continuation_base: 2278d5f22ea790f456366485956441d1ad76b5ce
windows: required
trang_thai: nhap
---

# kiem-dong-wp-spec-ref-5 r1 — `kiem-dong-wp` kiểm `spec_ref` như bộ thu, nghiệm thu bằng bảng ca hữu hạn

**`nguon_cap_viec`:** https://github.com/ducthangho/tra-luat/issues/1985. Chủ kho mở packet ngày 26-12-2026 trong phiên
`session_015Gtxrcf3umP9p6Gtbm8ooN` ("Đồng ý, mở packet theo đề xuất"). Chủ kho chọn hướng của packet này ngày 27-12-2026:
chốt N1/N2 thành bảng ca hữu hạn, dùng chung một hằng regex, cho dựng lại từ bundle H3.

**Kế nhiệm lần bốn.** `kiem-dong-wp-spec-ref-4` r2 dừng cứng sau review mã lượt 3 (báo cáo
https://github.com/ducthangho/tra-luat/issues/1985#issuecomment-8110796174 và đính chính ngay sau nó,
issuecomment-8110883985). Hai lớp kế thừa tới lần tính thứ năm, và hai chuyển tiếp liền dưới 50% (`ADR-0069` Q4 mục 3
và 4). Mã sản phẩm (`_kiem_spec_ref` và lời gọi trong D4) chưa lượt nào thấy sai hành vi so với Q1–Q4; mọi finding nằm ở
độ phủ và cách chấm của test. Gốc của vòng không hội tụ qua bốn packet: N1/N2 viết mở ("phủ mỗi bước", "mọi tập giá trị
nhận"), nên lượt review nào cũng tìm thêm được một phía ranh giới. Packet này đóng phạm vi chấm bằng bảng ca liệt kê trước
(mục 5) và quy tắc chấm (Q7).

Nguồn đọc của packet trước, định danh bằng băm, tên nhánh chỉ để tìm:
- đặc tả `-4` r2: `ops/specs/kiem-dong-wp-spec-ref-4-r2.md`, commit `9d3414bf40fee978ebe259d5bef9970fba774b38`, sha256
  `e4bce0e9bb05656e78e51106aac1eea62c2ce33338296e3c98d203967a82aa51` (nhánh `ops/kiem-dong-wp-spec-ref-4-spec-r1`);
- verdict review mã lượt 3: `ops/reviews/kiem-dong-wp-spec-ref-4-r2-review-3-codex/VERDICT.md`, blob
  `58e4d3289096ff31b55daf91e7bdbcde3350ee91`, sha256 `c23aeb203e72797666f3fb292bc0c31880f17dcd20bbabba37ec5304f1cf0a7a`, ở
  commit `39d2de0787deb2b6abe687671c589acd6750f1fc` (nhánh `ops/kiem-dong-wp-spec-ref-4-r2-review`). Mọi ID đột biến A·H·P·R·Q·B·O·D
  (lượt 1), X (lượt 2), Y và C (lượt 3) trong đặc tả này là ID của bảng N3 ở tệp ấy;
- bundle mã `ops/specs/kiem-dong-wp-spec-ref-4/ma-dung-cung-H3.bundle` ở cùng commit, chứa ref
  `refs/heads/agent/kiem-dong-wp-spec-ref-4-r2-g1-claude` → H3 `1c43b0b0223992cee2753667ef19204732d37815`, đòi tiền đề
  `5ffa0ac99a422550e68fe8f741a25913b918bb5d`.

## 1. Phép đo nền (đo 27-12-2026, 06:10–06:25Z, Linux, git 2.43.0, Python 3.13.18, ruff 0.17.8)

- `continuation_base` `2278d5f` là đầu `origin/master` lúc soạn. Nó có ba tệp `.claude/dev/packet_loop.py`
  (`5ac5cfd`), `.claude/dev/packet_loop_test.py` (`9865ca5`) và `ops/kiem_dong_wp_gate.py` (`38e8fe0`) trùng blob với
  `9bf300c` (merge PR #2021 của #1991); 23 commit `9bf300c..2278d5f` chỉ thêm tệp dưới `ops/`. CI master của `2278d5f`:
  ghi ở mục 7, đo lại trước mỗi bước công bố.
- Bộ thu `ops/kiem_dong_wp_gate.py` `doc_dac_ta`/`doc_blob`: như mục 1 của đặc tả `-4` r2, không đổi từ `208b803` (blob
  `38e8fe0`).
- `cmd_kiem_dong_wp` của `continuation_base` **không** đọc `spec_ref`. Ca thật #1554 như đặc tả `-4` r2 mục 1.
- Regex `spec_ref` đã có một bản trong `packet_loop.py`, ở `_spec_merge` (dòng 3575 của `continuation_base`):
  `re.fullmatch(r"refs/heads/[^\s@:\\]+@([0-9a-f]{40})", ref)`. Ba đột biến `r1187_ref_abbreviated`, `r1187_ref_uppercase`,
  `r1187_ref_tags` của `packet_loop_test.py` neo vào chuỗi ấy.
- Bundle H3 cherry-pick sạch lên `9bf300c` (cùng blob write set với `2278d5f`): `git cherry-pick 5ffa0ac..H3` rc 0, ba commit,
  `git diff --numstat` +38/−0 `packet_loop.py`, +313/−0 `packet_loop_test.py`, tổng +351.
- Trên bản cherry-pick ấy: 21/21 ca `sr1985_*` đạt; ca có sẵn `moc_dot_bien_phai_khop_DUNG_MOT_CHO` **đỏ**
  (`r1187_ref_abbreviated` và `r1187_ref_uppercase`: mốc `@([0-9a-f]{40})", ref)` khớp 2 chỗ, đòi 1) vì `_kiem_spec_ref` chép
  lại regex. Trên `continuation_base` ca ấy đạt. Đây là màu "chưa làm" của N7.
- Ruff F (`RUFF_NO_CACHE=true python3 -m ruff check --select F --output-format json` trên hai tệp write set) ở
  `continuation_base`: rc 1, 16 thông báo (`packet_loop.py` 3 F841; `packet_loop_test.py` 8 F401, 2 F541, 3 F811). Bản
  cherry-pick H3: đa tập `(code, filename, message)` thêm 0, mất 0.

## 2. Quyết định

- **Q1–Q4** giữ nguyên văn mục 2 của đặc tả `-4` r2 (blob ở trên), các mục đã hội tụ qua hai lượt review đặc tả và ba lượt
  review mã: Q1 hàm `_kiem_spec_ref(root, ls) -> str | None` và năm bước theo đúng thứ tự của bộ thu; Q2 gọi trong khối
  `if not sai:` của D4, độc lập với phép kiểm lease D4 cũ, thêm dòng `THIẾU` mở đầu `D4 spec_ref:`; Q3 bộ thu không đổi; Q4
  không chuyển tiếp, không hồi tố. Mọi chỗ đặc tả này nói "Q1.n" là bước n của Q1 ấy.
- **Q5. Một hằng regex `spec_ref`.** `packet_loop.py` có đúng **một** literal regex chứa `refs/heads/[^\s@:\\]+`, ở một hằng
  mức module. `_spec_merge` và `_kiem_spec_ref` cùng dùng hằng ấy; không hàm nào viết lại mẫu. Hằng có thể bắt hai nhóm (ref,
  OID); khi ấy `_spec_merge` đổi chỉ số nhóm cho khớp và **giữ nguyên hành vi** (mọi ca `kiem-merge` có sẵn, kể cả
  `r1187_ref_*`, giữ kết quả của `continuation_base`). Ba đột biến `r1187_ref_*` trong `MUTANTS` được neo lại vào hằng ấy, mỗi
  mốc khớp đúng một chỗ, giữ nguyên danh sách ca đích (`r1187_ref_short`, `r1187_ref_upper`, `r1187_ref_tag`).
- **Q6. Dựng lại từ bundle H3.** Executor được phép nhập bundle H3 (sau `git bundle verify`), cherry-pick ba commit
  `5ffa0ac..1c43b0b` lên `continuation_base`, rồi sửa tiếp theo đặc tả này. Nghĩa vụ đối chiếu, ghi trong handoff:
  (a) OID ba commit nhập được và `git bundle verify` rc 0; (b) `git diff` giữa bản cherry-pick và H3 giới hạn ở write set chỉ
  khác do nền (không có hunk nào ngoài phần master đã đổi); (c) mọi thay đổi sau cherry-pick chiếu được vào một hàng của mục 5
  hay một quyết định Q5–Q7; (d) mục 5 liệt kê tên hàng thật trong mã ứng viên, và mọi hàng của H3 (76 hàng N2, 12 hàng tiêm,
  18 ca CLI, 1 ca gọi D4) vẫn có mặt với cùng kết quả mong đợi, trừ khi mục 5 ghi đổi.
- **Q7. Phạm vi chấm của review mã.** Reviewer mã chấm theo đúng các bảng ở mục 5 cộng ba loại lỗi dưới đây. Một finding P0–P2
  chỉ được mở khi có ít nhất một trong:
  1. một hàng của bảng N1, N2, I, G hay HT không có ca khoá, hoặc ca khoá không đòi đúng kết quả mong đợi của hàng (đo bằng chạy
     ca, hay bằng một đột biến của bảng DB sống hoặc chỉ có tín dụng giả);
  2. một đột biến của bảng DB không bị giết theo luật giết ở N3;
  3. sai hành vi sản phẩm có phản chứng: một mapping lease và một kho git cụ thể, chạy được trên SHA ứng viên, làm
     `_kiem_spec_ref` cho kết luận khác Q1 hay khác `doc_dac_ta` theo ánh xạ N2, hoặc làm D4 khác Q2;
  4. vi phạm N4–N7, write set, trần kích thước, hay một ca có sẵn của `packet_loop_test.py` đổi từ đạt sang đỏ.
  Đột biến hay ranh giới **ngoài** các bảng mà không kèm phản chứng loại 3 không phải finding, không có mức và không vào bảng
  lớp. Reviewer ghi chúng ở mục riêng "Quan sát ngoài phạm vi chấm" của verdict, làm đầu vào cho packet sau; chúng không chặn
  approve. Đây là quyết định chủ kho đã chọn cho packet này, không phải nới luật review chung.

## 3. `write_set`

1. `.claude/dev/packet_loop.py`
2. `.claude/dev/packet_loop_test.py`

Trần theo `ADR-0053` (dòng khai ở đầu tệp): ≤ 6 tệp và ≤ 450 dòng thêm theo `git diff --numstat continuation_base..H`. Nền
đo được: bản cherry-pick H3 là +351. Phần thêm dự kiến của mục 5 (4 hàng N2, 3 hàng tiêm, 7 ca CLI, sửa miền rc của ca gọi
D4, ca HT, Q5) ước +60 tới +100. Executor gom hàng vào bảng tham số hoá có sẵn (`_SR_BANG`, bảng tiêm, `CASES`). Đo trước
review; nếu vượt 450 thì dừng **trước** review và xin khối `nang_tran` của `ADR-0053` (E2, quyền nâng trần thuộc chủ kho).

## 4. `ngoai_pham_vi`

`ops/kiem_dong_wp_gate.py`, `ops/kiem_dong_wp_mo_lai.py`, `.github/workflows/*`, mọi tệp lease, mọi ADR và `docs/`,
`kiem-merge` ngoài phần Q5 chạm vào `_spec_merge`. Không thêm các đột biến của bảng DB vào `MUTANTS` (bảng DB do reviewer chạy
theo N3; thêm vào `MUTANTS` sẽ vượt trần kích thước). Không sửa selftest `scripts/tl.py`.

## 5. `nghiem_thu`

Ký hiệu chung. KĐĐ là `KHÔNG ĐO ĐƯỢC`. Mỗi hàng ghi đầu vào, kết quả mong đợi và ca khoá. Kho tạm dựng bằng git thật như H3
(`_sr_kho_nho`, `_sr_n1_kho`). **Mã bước** (như `_SR_BANG` của H3) quy ra bộ ba (kết luận của `_kiem_spec_ref`, số lệnh
`_git_do`, số lần gọi `hashlib.sha256`):

| mã bước | kết luận | lệnh git | băm |
|---|---|---:|---:|
| `0` | `None` (vắng khoá `spec_ref`) | 0 | 0 |
| `1` | KĐĐ, lý do bước 1 | 0 | 0 |
| `2` | KĐĐ, lý do bước 2 | 0 | 0 |
| `3` | `spec_ref_sai` trước git | 0 | 0 |
| `3g` | `spec_ref_sai`, `check-ref-format` rc 1 | 1 | 0 |
| `3:<rc>` | KĐĐ, `check-ref-format` trả mã `<rc>` | 1 | 0 |
| `4` | `spec_hash_lech` ở required | 1 | 0 |
| `5t:<rc>` | KĐĐ, `cat-file -t` không ra commit (rc `<rc>`) | 2 | 0 |
| `5l:<rc>` | KĐĐ, `ls-tree` không ra đúng một tệp thường (rc `<rc>`) | 3 | 0 |
| `5b:<rc>` | KĐĐ, `cat-file blob` trả mã `<rc>` | 4 | 0 |
| `5h` | `spec_hash_lech` ở byte blob | 4 | 1 |
| `None` (nhận) | `None` | 4 | 1 |

Với hàng N2, kết luận của bộ thu `doc_dac_ta(root, ls, lease_oid, "", master)` trên cùng kho phải ánh xạ về cùng kết luận
như N2 của đặc tả `-4` r2: `Do(spec_ref_sai)`↔`spec_ref_sai`, `Do(spec_hash_lech)`↔`spec_hash_lech`, `KhongDoDuoc`↔KĐĐ,
byte↔`None`, ngoại lệ khác mà bộ thu không tự bắt ↔ KĐĐ; và chuỗi argv git của `_kiem_spec_ref` phải bằng chuỗi argv của bộ
thu (cách so như H3). Ngoại lệ ở fixture hay ở hàng dự kiến nhận là `CliSapDo`, không phải đỏ.

### N1 — bảng CLI (`cmd_kiem_dong_wp` trên kho tạm thật)

Mỗi hàng là một ca `sr1985_n1_<hậu tố>`. Ca đòi rc; `ĐÓNG ĐƯỢC WP` trên stdout khi và chỉ khi rc 0; `CHƯA ĐÓNG ĐƯỢC WP: thiếu …`
trên stderr khi rc 12; và **đúng tập dòng** chứa `THIẾU`, `MIỄN`, `ĐÓNG ĐƯỢC` hay `D4` trên cả hai luồng, gộp khoảng trắng, thay
OID merge bằng `M`. rc ngoài {0, 12}, ngoại lệ khi chạy CLI, hay lỗi dựng kho là `CliSapDo`. Ký hiệu dòng: `D4L` =
`THIẾU D4 lease: không khớp lease_cuoi/packet/generation hoặc lease_until chưa qua`; `D4S(x)` = `THIẾU D4 spec_ref: <lý do bước
x>`; `C4` = `CHƯA ĐÓNG ĐƯỢC WP: thiếu D4`; `C44` = `CHƯA ĐÓNG ĐƯỢC WP: thiếu D4; D4`; `OK` = `ĐÓNG ĐƯỢC WP P — merge M`.
"Lease đúng" là lease có `spec_hash`, `spec_path`, `spec_ref` hợp lệ trỏ OID ghim chứa đúng byte đặc tả, `lease_until` đã qua,
`lease_id`/`packet_id`/`generation` khớp biên bản. "1554" là chuỗi `spec_ref` thật của lease `wp1554-r5-g1-claude`.

| hậu tố | đầu vào (so với lease đúng) | rc | dòng mong đợi |
|---|---|---:|---|
| `khong_khoa` | bỏ cả ba khoá `spec_*` | 0 | `OK` |
| `dung` | lease đúng | 0 | `OK` |
| `head_khac` | lease đúng; HEAD kho tạm chứa byte khác ở `spec_path` | 0 | `OK` |
| `1554` | `spec_ref` = 1554 | 12 | `D4S(3)`, `C4` |
| `null` | `spec_ref: null` | 12 | `D4S(3)`, `C4` |
| `hash_vang` | bỏ `spec_hash` | 12 | `D4S(1)`, `C4` |
| `path_sai` | `spec_path: ../s.md` | 12 | `D4S(2)`, `C4` |
| `path_vang` (mới) | bỏ `spec_path` | 12 | `D4S(2)`, `C4` |
| `req_null` | `spec_sha256_required: null` | 12 | `D4S(4)`, `C4` |
| `req_khac` | `spec_sha256_required` = 64 chữ `b` | 12 | `D4S(4)`, `C4` |
| `kdd` | `spec_ref` trỏ OID `0`×40 | 12 | `D4S(5t:128)` với OID ấy, `C4` |
| `bam_lech` | `spec_path` trỏ tệp có byte khác | 12 | `D4S(5h)`, `C4` |
| `kep` | `spec_ref` = 1554; `lease_until` chưa qua | 12 | `D4L`, `D4S(3)`, `C44` |
| `chi_lease` | lease đúng; `lease_until` chưa qua | 12 | `D4L`, `C4` |
| `kep_lease_id` (mới) | `spec_ref` = 1554; `lease_id` khác `lease_cuoi` | 12 | `D4L`, `D4S(3)`, `C44` |
| `kep_packet_id` (mới) | `spec_ref` = 1554; `packet_id` khác biên bản | 12 | `D4L`, `D4S(3)`, `C44` |
| `kep_generation` (mới) | `spec_ref` = 1554; `generation: 2` khác biên bản | 12 | `D4L`, `D4S(3)`, `C44` |
| `chi_lease_id` (mới) | lease đúng; `lease_id` khác `lease_cuoi` | 12 | `D4L`, `C4` |
| `chi_packet_id` (mới) | lease đúng; `packet_id` khác biên bản | 12 | `D4L`, `C4` |
| `chi_generation` (mới) | lease đúng; `generation: 2` khác biên bản | 12 | `D4L`, `C4` |
| `d1_sai` | `spec_ref` = 1554; biên bản thiếu `revision` | 12 | `THIẾU D1 trường M8: thiếu hoặc sai kiểu ['revision']`, `CHƯA ĐÓNG ĐƯỢC WP: thiếu D1` |
| `d2_sai` | `spec_ref` = 1554; biên bản `landed: false` | 12 | dòng `THIẾU D2 …` của H3, `D4S(3)`, `CHƯA ĐÓNG ĐƯỢC WP: thiếu D2; D4` |
| `mien_kep` | như `kep`, comment `mien_cong: M D4 — chu kho mien` của `ducthangho` | 0 | hai dòng `MIỄN D4 …` (lease, spec_ref), `ĐÓNG ĐƯỢC WP P (CÓ MIỄN: D4) — merge M` |
| `mien_sai_neo` | như `mien_kep`, comment neo OID `0`×40 | 12 | `D4L`, `D4S(3)`, `C44` |
| `mien_sai_tac_gia` | như `mien_kep`, comment của tác giả khác | 12 | `D4L`, `D4S(3)`, `C44` |

Nguyên văn dòng của 18 hàng không ghi "(mới)" là nguyên văn của H3 (`CASES` cuối `packet_loop_test.py` ở `1c43b0b`); bảy hàng
mới theo cùng khuôn. Ở mọi hàng, không có dòng `THIẾU` của mốc nào khác D4 (trừ `d1_sai`, `d2_sai` như ghi). Đã đo trên
`continuation_base`: `_d5_don_rac` chỉ đọc `packet_issue` của lease, D2b không đọc lease, nên đổi `lease_id`, `packet_id`,
`generation` chỉ chạm D4.

### N2 — bảng ma trận `sr1985_n2_dong_nhat_bo_thu` (gọi trực tiếp `_kiem_spec_ref` và bộ thu)

Lease mặc định của hàng: `spec_hash` = sha256 của `# đặc tả\n`, `spec_path: ops/specs/s.md`, `spec_ref:
refs/heads/ops/spec@<C>` (C là commit fixture). Cột "đầu vào" ghi phần đổi; `vắng` là bỏ khoá; `<C>`, `<T>`, `<B>`, `<TAG>` là
OID commit, tree, blob, tag của fixture; `C[:39]` là 39 ký tự đầu. Mỗi hàng đòi bộ ba của mã bước và kết luận bộ thu theo ánh
xạ ở đầu mục 5. 76 hàng đầu là `_SR_BANG` của H3, giữ nguyên tên, đầu vào và mã bước.

| hàng | đầu vào | mã bước |
|---|---|---|
| `vang_khoa` | `spec_ref` vắng | `0` |
| `vang_khoa_co_req` | `spec_ref` vắng, `spec_sha256_required` = 64 chữ `b` | `0` |
| `nhan` | — | nhận |
| `nhan_req_bang` | `spec_sha256_required` = bản sao (khác đối tượng) của `spec_hash` | nhận |
| `nhan_100755` | `spec_path: x/exec.md` (mode 100755) | nhận |
| `nhan_ref_dai` | nhánh `refs/heads/a/b-c_d.e` | nhận |
| `nhan_ref_dau` | nhánh `refs/heads/đúng` | nhận |
| `nhan_ref_hoa` | nhánh `refs/heads/Test.LOCK` | nhận |
| `nhan_hoa_crlf` | `spec_path: ops/specs/Case.md` (byte `# A\r\nb\r\n`), hash của byte ấy | nhận |
| `nhan_rong` (mới) | `spec_path` trỏ một tệp 0 byte mode 100644 trong fixture, `spec_hash` = sha256 của byte rỗng | nhận |
| `b1_hoa` · `b1_xuong_dong` · `b1_63` · `b1_65` · `b1_g` · `b1_khoang_dau` · `b1_khoang_cuoi` · `b1_so` · `b1_vang` | `spec_hash`: chữ hoa · thêm `\n` · 63 ký tự · thêm `0` · ký tự cuối `g` · thêm cách đầu · thêm cách cuối · số `1` · vắng | `1` |
| `b1_ff10` (mới) | `spec_hash` = 63 ký tự đầu của hash đúng + `\uff10` (chữ số 0 toàn chiều rộng), dài 64 | `1` |
| `o12` | `spec_hash: 1`, `spec_path: ../s.md` | `1` |
| `b2_cham_cham` · `b2_cham` · `b2_rong` · `b2_khoang` · `b2_khoang_dau` · `b2_cheo` | `spec_path`: `../s.md` · `ops/./s.md` · `ops//s.md` · thêm cách cuối · thêm cách đầu · `ops\specs\s.md` | `2` |
| `b2_00` · `b2_c0` · `b2_1f` · `b2_7f` · `b2_c1` · `b2_9f` · `b2_so` · `b2_vang` | `spec_path` chứa `\x00` · `\x01` · `\x1f` · `\x7f` · `\x85` · `\x9f` · số `5` · vắng | `2` |
| `o23` | `spec_path: ../s.md`, `spec_ref: null` | `2` |
| `b5_cach` · `b5_a0` · `b5_ba_cham` · `b5_cham_dau` | `spec_path`: `ops/specs/a b.md` · chứa `\xa0` · `ops/.../s.md` · `ops/.s.md` (qua bước 2, vắng ở commit) | `5l:0` |
| `b3_null` · `b3_so` · `b3_1554` | `spec_ref`: `null` · `1` · chuỗi 1554 | `3` |
| `b3_khong_heads` · `b3_nhanh_rong` | nhánh `refs/tags/x` · `refs/heads/` | `3` |
| `b3_oid_ngan` · `b3_oid_g` · `b3_oid_hoa` | `refs/heads/a@` + `C[:39]` · `C[:39]+"g"` · `C` chữ hoa | `3` |
| `b3_oid_ff10` (mới) | `refs/heads/a@` + `C[:39]` + `\uff10` (dài 40) | `3` |
| `b3_ns_hoa` (mới) | `refs/Heads/ops/spec@<C>` (chỉ đổi hoa namespace, giữ OID đúng) | `3` |
| `b3_hau_to` · `b3_tien_to` | `refs/heads/a@<C>0` · `xrefs/heads/a@<C>` | `3` |
| `b3_cach` · `b3_tab` · `b3_nbsp` · `b3_a_cong` · `b3_hai_cham` · `b3_cheo` | nhánh `refs/heads/a<c>b` với `<c>` = cách · `\t` · `\u00a0` · `@` · `:` · `\` | `3` |
| `o34` | `spec_ref: null`, `spec_sha256_required: null` | `3` |
| `b3_lock` · `b3_format` · `b3_x01` | nhánh `refs/heads/test.lock` · `refs/heads/a..b` · `refs/heads/a\x01b` | `3g` |
| `b3_nul` | nhánh `refs/heads/a\x00b` (cùng OID và trường trước với `b3_x01`, chỉ khác một ký tự) | `3:-1` |
| `b4_null` · `b4_khac` · `b4_hoa` · `b4_khoang` | `spec_sha256_required`: `null` · 64 chữ `b` · hash chữ hoa · hash thêm cách cuối | `4` |
| `o45` | `spec_sha256_required: null`, `spec_ref` trỏ OID `0`×40 | `4` |
| `b5_vang` · `b5_req_vang` | `spec_ref` trỏ OID `0`×40 · cùng, kèm required bằng hash | `5t:128` |
| `b5_tree` · `b5_blob` · `b5_tag` | `spec_ref` trỏ `<T>` · `<B>` · `<TAG>` | `5t:0` |
| `b5_hoa_thuong` | `spec_path: ops/specs/case.md` (commit chỉ có `Case.md`) | `5l:0` |
| `b5_tep_vang` · `b5_thu_muc` · `b5_symlink` · `b5_gitlink` | `spec_path`: `ops/specs/khong.md` · `ops/specs` · `x/lnk` (120000) · `x/sub` (160000) | `5l:0` |
| `b5_crlf_lf` | `spec_path: ops/specs/Case.md`, hash của byte đã đổi CRLF thành LF | `5h` |
| `b5_bam_lech` | `spec_path: ops/specs/khac.md` | `5h` |

Tổng: 76 hàng của H3 và 4 hàng mới, 80 hàng. Hàng `nhan_rong` thêm một tệp vào fixture; OID fixture đổi theo, không hàng nào ghi
cứng OID.

### I — bảng tiêm lỗi git `sr1985_tiem_loi_git`

Tiêm vào **đúng một** lời gọi `_git_do` có argv bắt đầu bằng tiền tố ghi ở cột, **đúng một lần**, trên lease `nhan`. Ca đòi bộ ba
của mã bước và số lần tiêm bằng 1. "stdout thật" là stdout của lệnh git thật cùng lời gọi. 12 hàng đầu là của H3.

| hàng | lệnh bị tiêm | thay (rc, stdout) | mã bước |
|---|---|---|---|
| `ref_128` | `check-ref-format` | (128, stdout thật) | `3:128` |
| `ref_am` | `check-ref-format` | (−1, rỗng) | `3:-1` |
| `loai_am` | `cat-file -t` | (−1, `commit\n`) | `5t:-1` |
| `loai_khong_xd` | `cat-file -t` | (0, `commit`) | nhận |
| `loai_128` | `cat-file -t` | (128, `commit\n`) | `5t:128` |
| `loai_1_dung` (mới) | `cat-file -t` | (1, `commit\n`) | `5t:1` |
| `ls_am` | `--literal-pathspecs ls-tree` | (−1, stdout thật) | `5l:-1` |
| `ls_128` | `--literal-pathspecs ls-tree` | (128, stdout thật) | `5l:128` |
| `ls_1_dung` (mới) | `--literal-pathspecs ls-tree` | (1, stdout thật) | `5l:1` |
| `ls_hai` | `--literal-pathspecs ls-tree` | (0, stdout thật lặp hai lần) | `5l:0` |
| `ls_kieu` | `--literal-pathspecs ls-tree` | (0, stdout thật, ` blob ` thay bằng ` tree `) | `5l:0` |
| `blob_am_khop` | `cat-file blob` | (−1, byte đúng) | `5b:-1` |
| `blob_1_lech` | `cat-file blob` | (1, `x`) | `5b:1` |
| `blob_1_khop` (mới) | `cat-file blob` | (1, byte đúng) | `5b:1` |
| `blob_128_rong` | `cat-file blob` | (128, rỗng) | `5b:128` |

### G — bảng điều kiện gọi `sr1985_goi_d4`

Ca chạy `cmd_kiem_dong_wp` trong tiến trình, đếm lời gọi `_kiem_spec_ref` bằng hàm bọc chuyển tiếp hàm thật (hoàn nguyên trong
`finally`). **Trước khi so**, rc ngoài {0, 12} (kể cả `SystemExit` mang mã khác 0 và 12) và mọi ngoại lệ khác là `CliSapDo`.

| hàng | đầu vào | (rc, số lời gọi) |
|---|---|---|
| `d1_hong` | lease đúng, biên bản thiếu `revision` | (12, 0) |
| `d1_dat` | lease đúng, biên bản đủ | (0, 1) |

### HT — bảng chấm hạ tầng `sr1985_cham_ha_tang` (ca mới)

Ca tự kiểm cách chấm. Mỗi hàng tiêm một lỗi hạ tầng trong tiến trình (hoàn nguyên trong `finally`), chạy các ID ở cột "ID" qua
`chay_suite` của chính `packet_loop_test.py`, và đòi `_phan_loai_giet` của từng kết quả ở cột cuối. N2 = `sr1985_n2_dong_nhat_bo_thu`,
I = `sr1985_tiem_loi_git`, G = `sr1985_goi_d4`. Cơ chế tiêm do executor chọn; lỗi phải xảy ra ở đúng điểm ghi ở cột hai.

| hàng | lỗi tiêm | ID | phân loại mong đợi |
|---|---|---|---|
| `ht_g_os` | hàm chạy git của fixture (`_g` của H3) ném `OSError` | N2, I, G, `sr1985_n1_dung` | `TIN_DUNG_GIA` mỗi ID |
| `ht_g_cpe` | hàm ấy ném `CalledProcessError(128)` | N2, I, G, `sr1985_n1_dung` | `TIN_DUNG_GIA` mỗi ID |
| `ht_g_unicode` | hàm ấy ném `UnicodeDecodeError` | N2, I, G, `sr1985_n1_dung` | `TIN_DUNG_GIA` mỗi ID |
| `ht_mkdtemp` | `tempfile.mkdtemp` ném `OSError(28)` khi dựng fixture | N2, I, G, `sr1985_n1_dung` | `TIN_DUNG_GIA` mỗi ID |
| `ht_nap` | nạp module bộ thu hay `c.script` hỏng | N2, I, G | `TIN_DUNG_GIA` mỗi ID |
| `ht_ghi_yaml` | ghi tệp YAML hay comment của fixture ném `OSError` | G, `sr1985_n1_dung` | `TIN_DUNG_GIA` mỗi ID |
| `ht_run` | `run` của `packet_loop_test.py` ném `OSError` | `sr1985_n1_1554` | `TIN_DUNG_GIA` |
| `ht_sha256` | biến môi trường `GIT_DEFAULT_HASH=sha256` trong lúc chạy | N2, I, G, `sr1985_n1_dung` | không ID nào `GIET` (mỗi ID `SONG` hay `TIN_DUNG_GIA`) |

Lượt 3 của `-4` đo được hai "GIET sai" ở `ht_g_unicode` và `ht_mkdtemp` (N2 và I trả chuỗi lỗi hạ tầng trước phép so). Ca này
chưa có ở H3 (màu "chưa làm" là vắng ca); trên ứng viên nó phải đạt cả tám hàng.

### DB — bảng đột biến (luật giết ở N3)

155 đột biến của verdict lượt 3, giữ ID và nghĩa. "Nguyên bản" và "biến thể" chép từ verdict (dòng mã tính trên H3; trên ứng
viên áp vào chỗ cùng nghĩa, kể cả hằng Q5 khi đột biến sửa regex `spec_ref`). Cột cuối là **ca giết bắt buộc**: ca ma trận
(N2, I) ghi kèm tên hàng phải xuất hiện trong thông điệp assertion; CLI ghi hậu tố của `sr1985_n1_`; G là `sr1985_goi_d4` kèm
hàng. Mười hàng "(hàng mới)" là các đột biến sống ở lượt 3 (F01–F03), giết bằng hàng mới của bảng N1, N2, I. Y15–Y17 là đối
chứng chấm (F04): `sr1985_goi_d4` phải ra `TIN_DUNG_GIA`, không `GIET`, và X08 phải vẫn `GIET`. C01–C05 là đối chứng trung tính,
không chấm.

| ID | nguyên bản | biến thể | ca giết bắt buộc |
|---|---|---|---|
| A01 | `vắng spec_ref → None` | bỏ | N2 `vang_khoa` |
| A02 | `"spec_ref" not in ls` | `not ls.get("spec_ref")` | N2 `b3_null` |
| A03 | `"spec_ref" not in ls` | `"spec_ref" not in ls or "spec_hash" not in ls` | N2 `b1_vang` |
| A04 | `"spec_ref" not in ls` | `"spec_ref" not in ls or "spec_path" not in ls` | N2 `b2_vang` |
| A05 | `return None` | `return "KHÔNG ĐO ĐƯỢC"` | CLI `khong_khoa` |
| A06 | `"spec_ref" not in ls` | `"spec_ref" not in ls and "spec_sha256_required" not in ls` | N2 `vang_khoa_co_req` |
| H01 | `type(bam) is str and` | bỏ vế | N2 `b1_so` |
| H02 | `and re.fullmatch(r"[0-9a-f]{64}", bam)` | bỏ vế | N2 `b1_hoa` |
| H03 | `re.fullmatch` | `re.match` | N2 `b1_xuong_dong` |
| H04 | `0-9a-f` | `0-9A-Fa-f` | N2 `b1_hoa` |
| H05 | `{64}` | `{63,65}` | N2 `b1_63` |
| H06 | `[0-9a-f]` | `[a-z0-9]` | N2 `b1_g` |
| H07 | `KĐĐ · hash` | `return None` | N2 `b1_hoa` |
| H08 | `kiểu bam sai → bác` | `kiểu sai → None` | N2 `b1_so` |
| P01 | `type(duong) is str and` | bỏ vế | N2 `b2_so` |
| P02 | `duong == duong.strip() and` | bỏ vế | N2 `b2_khoang` |
| P03 | `"\\" not in duong and` | bỏ vế | N2 `b2_cheo` |
| P04 | `and not re.search(r"[\x00-\x1f\x7f-\x9f]", duong)` | bỏ vế | N2 `b2_00` |
| P05 | `\x00-\x1f` | bỏ vế | N2 `b2_00` |
| P06 | `\x7f-\x9f` | bỏ vế | N2 `b2_7f` |
| P07 | `\x7f-\x9f` | `\x80-\x9f` | N2 `b2_7f` |
| P08 | `\x7f-\x9f` | `\x7f` | N2 `b2_c1` |
| P09 | `tập thành phần cấm` | `bỏ ""` | N2 `b2_rong` |
| P10 | `tập thành phần cấm` | `bỏ "."` | N2 `b2_cham` |
| P11 | `tập thành phần cấm` | `bỏ ".."` | N2 `b2_cham_cham` |
| P12 | `kiểm đủ tập thành phần cấm` | bỏ | N2 `b2_cham_cham` |
| P13 | `KĐĐ · path` | `return None` | N2 `b2_cham_cham` |
| P14 | `kiểu duong sai → bác` | `kiểu sai → None` | N2 `b2_so` |
| R01 | `if type(ref) is str else None` | bỏ vế | N2 `b3_null` |
| R02 | `regex Q1.3` | `re.fullmatch(r"(.+)@(.+)", ref)` | N2 `b3_1554` |
| R03 | `refs/heads/` | `refs/[^/]+/` | N2 `b3_khong_heads` |
| R04 | `cấm \s trong regex` | bỏ vế | N2 `b3_cach` |
| R05 | `cấm @ trong phần nhánh` | bỏ vế | N2 `b3_a_cong` |
| R06 | `cấm dấu hai chấm trong regex` | bỏ vế | N2 `b3_hai_cham` |
| R07 | `cấm dấu chéo ngược trong regex` | bỏ vế | N2 `b3_cheo` |
| R08 | `{40}` | `{39,40}` | N2 `b3_oid_ngan` |
| R09 | `[0-9a-f]` | `[0-9a-fA-F]` | N2 `b3_oid_hoa` |
| R10 | `re.fullmatch` | `re.match` | N2 `b3_hau_to` |
| R11 | `_git_do(root, "check-ref-format", m[1])[0]` | `0` | N2 `nhan` |
| R12 | `(0, 1)` | `(0,)` | N2 `b3_lock` |
| R13 | `(0, 1)` | `(0, 1, 128)` | I `ref_128` |
| R14 | `(0, 1)` | `(0, 1, -1)` | N2 `b3_nul` |
| R15 | `rc ngoài (0,1) → KĐĐ` | bỏ | N2 `b3_nul` |
| R16 | `KĐĐ · rc ref` | `return None` | N2 `b3_nul` |
| R17 | `spec_ref_sai` | `spec_hash_lech` | N2 `b3_lock` |
| R18 | `[^\s@:\\]+` | `[a-zA-Z0-9_./-]+` | N2 `nhan_ref_dau` |
| R19 | `[0-9a-f]` | `[a-z0-9]` | N2 `b3_oid_g` |
| R20 | `re.fullmatch` | `re.search` | N2 `b3_hau_to` |
| R21 | `if rc:` | `if not m:` | N2 `b3_lock` |
| R22 | `kiểu ref sai → bác` | `kiểu sai → None` | N2 `b3_null` |
| Q01 | `ls.get("spec_sha256_required", bam)` | `ls.get("spec_sha256_required")` | N2 `nhan` |
| Q02 | `ls.get("spec_sha256_required", bam)` | `(ls.get("spec_sha256_required") or bam)` | N2 `b4_null` |
| Q03 | `kiểm required` | bỏ | N2 `b4_null` |
| Q04 | `spec_hash_lech` | `spec_ref_sai` | N2 `b4_null` |
| Q05 | `!=` | `is not` | N2 `nhan_req_bang` |
| Q06 | `spec_hash_lech` | `spec_hash_lech_khac` | N2 `b4_null` |
| Q07 | `required bằng → Q1.5` | `required bằng → None` | N2 `b5_req_vang` |
| B01 | `cat-file -t và kiểm kết quả` | bỏ | N2 `nhan` |
| B02 | `rc != 0 or` | bỏ vế | I `loai_am` |
| B03 | `or loai.strip() != b"commit"` | bỏ vế | N2 `b5_tree` |
| B04 | `!= b"commit"` | `not in (b"commit", b"tag")` | N2 `b5_tag` |
| B05 | `!= b"commit"` | `not in (b"commit", b"tree")` | N2 `b5_tree` |
| B06 | `!= b"commit"` | `not in (b"commit", b"blob")` | N2 `b5_blob` |
| B07 | `"--literal-pathspecs",` | bỏ vế | N2 `nhan` |
| B08 | `"-z",` | bỏ vế | N2 `nhan` |
| B09 | `m[2]` | `"HEAD"` | N2 `nhan` |
| B10 | `rc == 0 and` | bỏ vế | I `ls_am` |
| B11 | `len(muc) == 1` | `len(muc) >= 1` | I `ls_hai` |
| B12 | `and len(muc) == 1` | bỏ vế | I `ls_hai` |
| B13 | `100644\\|100755` | `100644` | N2 `nhan_100755` |
| B14 | `100644\\|100755` | `100755` | N2 `nhan` |
| B15 | `100644\\|100755` | `[0-9]{6}` | N2 `b5_symlink` |
| B16 | `100644\\|100755` | `100644\\|100755\\|120000` | N2 `b5_symlink` |
| B17 | `blob` | `[a-z]+` | I `ls_kieu` |
| B18 | `(?:100644\\|100755) blob` | `[0-9]{6} [a-z]+` | N2 `b5_thu_muc` |
| B19 | `kiểm rc cat-file blob` | bỏ | I `blob_am_khop` |
| B20 | `!= 0` | `< 0` | I `blob_1_lech` |
| B21 | `!= 0` | `> 0` | I `blob_am_khop` |
| B22 | `so sha256 blob` | bỏ | N2 `b5_bam_lech` |
| B23 | `spec_hash_lech` | `spec_ref_sai` | N2 `b5_crlf_lf` |
| B24 | `KĐĐ · commit` | `return None` | N2 `b5_vang` |
| B25 | `KĐĐ · ls-tree` | `return None` | N2 `b5_hoa_thuong` |
| B26 | `KĐĐ · rc blob` | `return None` | I `blob_am_khop` |
| B27 | `rc != 0` | `rc < 0` | I `loai_128` |
| B28 | `rc == 0` | `rc <= 0` | I `ls_am` |
| B29 | `m[2]` | `"refs/heads/master"` | N2 `nhan` |
| B30 | `ls-tree OID ghim` | `thử thêm HEAD khi stdout rỗng` | N2 `b5_tep_vang` |
| B31 | `rc blob rồi so băm` | `so băm rồi rc` | I `blob_1_lech` |
| B32 | `m[2]` | `"HEAD"` | N2 `nhan` |
| B33 | `hashlib.sha256(b)` | `hashlib.sha256(b.rstrip())` | N2 `nhan` |
| B34 | `"--",` | bỏ vế | N2 `nhan` |
| B35 | `(?:100644\\|100755) blob` | `(?:100644\\|100755\\|040000) (?:blob\\|tree)` | N2 `b5_thu_muc` |
| B36 | `(?:100644\\|100755) blob` | `(?:100644\\|100755\\|160000) (?:blob\\|commit)` | N2 `b5_gitlink` |
| O01 | `Q1.1 → Q1.2` | `Q1.2 → Q1.1` | N2 `o12` |
| O02 | `Q1.2 → Q1.3` | `Q1.3 → Q1.2` | N2 `o23` |
| O03 | `Q1.3 → Q1.4` | `Q1.4 → Q1.3` | N2 `o34` |
| O04 | `Q1.4 → Q1.5` | `Q1.5 → Q1.4` | N2 `o45` |
| D01 | `gọi và ghi D4 spec_ref` | bỏ | CLI `1554` |
| D02 | `gọi trong if not sai` | `đưa cả 2 dòng ra sau khối` | CLI `d1_sai` |
| D03 | `if (ly_do` | `elif (ly_do` | CLI `kep` |
| D04 | `D4 spec_ref:` | `D3 spec_ref:` | CLI `1554` |
| D05 | `D4 spec_ref:` | `D4 ref:` | CLI `1554` |
| D06 | `is not None:` | `is not None and not ly_do.startswith("KHÔNG ĐO ĐƯỢC"):` | CLI `kdd` |
| D07 | `is not None:` | `is not None and "spec_sha256_required" not in ls:` | CLI `req_null` |
| D08 | `if (ly_do` | `if not thieu and (ly_do` | CLI `kep` |
| D09 | `{ly_do}` | `luôn in spec_ref_sai` | CLI `1554` |
| D10 | `{ly_do}` | `{ly_do}\nD4 thêm` | CLI `mien_kep` |
| D11 | `is not None:` | `is not None and ls.get("spec_ref") is not None:` | CLI `null` |
| D12 | `1 dòng D4 spec_ref` | `lặp 2 lần` | CLI `1554` |
| D13 | `if (ly_do` | `if bb["landed"] and (ly_do` | CLI `d2_sai` |
| D14 | `spec_ref_sai` | `spec_ref_sai_v2` | CLI `1554` |
| D15 | `giữ KĐĐ tại D4` | `D4 KĐĐ → spec_ref_sai` | CLI `kdd` |
| D16 | `chỉ ghi thieu` | `in thêm dòng D4 trần trên stderr` | CLI `1554` |
| D17 | `chỉ ghi thieu` | `in thêm dòng D4 trần trên stdout` | CLI `1554` |
| X01 | `{64}` | `{64,65}` | N2 `b1_65` |
| X02 | `strip()` | `rstrip()` | N2 `b2_khoang_dau` |
| X03 | `str và regex` | `thêm ref.isascii()` | N2 `nhan_ref_dau` |
| X04 | `so required trực tiếp` | so sau str(value).lower() | N2 `b4_hoa` |
| X05 | `tính băm sau rc` | `tính digest trước rc, so sau` | I `blob_am_khop` |
| X06 | `gọi không phụ thuộc required` | `chỉ gọi nếu get(required) is None` | CLI `req_khac` |
| X07 | `gọi khi D1 đạt` | `thêm điều kiện ls.get("spec_hash")` | CLI `hash_vang` |
| X08 | `gọi trong if not sai` | `gọi trước if, ghi lỗi vẫn bên trong` | G `d1_hong` |
| X09 | `rc != 0` | `rc != 0 and b` | I `blob_128_rong` |
| X10 | `duong` | `duong.lower()` | N2 `nhan_hoa_crlf` |
| X11 | `băm byte gốc` | `đổi CRLF thành LF trước băm` | N2 `nhan_hoa_crlf` |
| X12 | `m[2]` | `m[2][:12]` | N2 `nhan` |
| X13 | `m[1]` | `m[1].lower()` | N2 `nhan_ref_hoa` |
| X14 | `duong` | `luôn ops/specs/s.md` | N2 `nhan_100755` |
| X15 | `OID blob đủ` | `OID blob rút còn 12 ký tự` | N2 `nhan` |
| X16 | `!= bam` | `== bam` | N2 `nhan` |
| Y01 | `hash [0-9a-f]` | `hash [\da-f]` | N2 `b1_ff10` (hàng mới) |
| Y02 | `OID [0-9a-f]` | `OID [\da-f]` | N2 `b3_oid_ff10` (hàng mới) |
| Y03 | `refs/heads/` | `(?i:refs/heads/)` | N2 `b3_ns_hoa` (hàng mới) |
| Y04 | `nhánh dùng +` | `nhánh dùng *` | N2 `b3_nhanh_rong` |
| Y05 | `rc != 0` | `rc not in (0, 1)` | I `loai_1_dung` (hàng mới) |
| Y06 | `rc == 0` | `rc in (0, 1)` | I `ls_1_dung` (hàng mới) |
| Y07 | `rc != 0` | `rc not in (0, 1)` | I `blob_1_lech` |
| Y08 | `rc != 0` | `rc != 0 or not b` | N2 `nhan_rong` (hàng mới) |
| Y09 | `if (ly_do` | `if ls.get("spec_path") and (ly_do` | CLI `path_vang` (hàng mới) |
| Y10 | `if (ly_do` | `if ls.get("lease_id") == bb["lease_cuoi"] and (ly_do` | CLI `kep_lease_id` (hàng mới) |
| Y11 | `if (ly_do` | `if ls.get("packet_id") == bb["packet"] and (ly_do` | CLI `kep_packet_id` (hàng mới) |
| Y12 | `if (ly_do` | `if ls.get("generation") == bb["generation"] and (ly_do` | CLI `kep_generation` (hàng mới) |
| Y13 | `if (ly_do` | `if ls.get("spec_ref") and (ly_do` | CLI `null` |
| Y14 | `if (ly_do` | `if het and (ly_do` | CLI `kep` |
| Y18 | `ls-tree m[2]` | `ls-tree m[1]` | N2 `nhan` |
| Y19 | `loai.strip() != b"commit"` | `loai != b"commit\n"` | I `loai_khong_xd` |
| Y20 | `if m else 1` | `if m else 0` | N2 `b3_null` |
| Y15 | `Gọi helper` | `Chèn raise SystemExit(2) trước gọi` | đối chứng chấm: `sr1985_goi_d4` phải ra TIN_DUNG_GIA, không GIET |
| Y16 | `Gọi helper` | `Chèn return 1 trước gọi` | đối chứng chấm: `sr1985_goi_d4` phải ra TIN_DUNG_GIA, không GIET |
| Y17 | `Gọi helper` | `Chèn raise RuntimeError trước gọi` | đối chứng chấm: `sr1985_goi_d4` phải ra TIN_DUNG_GIA, không GIET |
| C01 | của lease | trong lease ở lý do hash | trung tính, không chấm |
| C02 | của lease | trong lease ở lý do ref | trung tính, không chấm |
| C03 | khoảng trắng đơn | tăng khoảng trắng giữa các từ | trung tính, không chấm |
| C04 | rc != 0 | rc với rc nguyên | trung tính, không chấm |
| C05 | in đủ OID | chỉ in 12 ký tự đầu trong lý do KĐĐ | trung tính, không chấm |

Tổng: 155 hàng (A 6, H 8, P 14, R 22, Q 7, B 36, O 4, D 17, X 16, Y 20, C 5); 147 hàng hành vi, 3 đối chứng chấm, 5 trung tính.

### N3 — đột biến: hai nghĩa vụ độc lập, phạm vi là bảng DB

1. **Reviewer mã** chạy đủ 150 hàng hành vi và đối chứng chấm của bảng DB trên đúng SHA ứng viên, mỗi biến thể trên một bản sao
   riêng của `.claude/dev` (không sửa clone), tắt ghi bytecode. Verdict ghi cho mỗi hàng: kết quả (`GIET`, `SONG`,
   `TIN_DUNG_GIA`), ca và hàng giết. **Luật giết:** đột biến bị giết khi ca giết bắt buộc trả lỗi assertion (chuỗi lỗi không phải
   `_TinDungGia`, không phải `CliSapDo`); với ca ma trận, thông điệp assertion nêu ít nhất một hàng của bảng ấy mà kết quả dưới
   đột biến khác kết quả mong đợi. Hàng ghi ở cột cuối là hàng đã phân biệt được ở lượt 3, dùng để tái hiện; một hàng khác của
   cùng bảng cũng đủ. Ngoại lệ chưa bắt, rc ngoài {0, 12}, CLI sập và chết trước D4 không tính. Y15–Y17 đạt khi `sr1985_goi_d4`
   ra `TIN_DUNG_GIA`; X08 phải ra `GIET`. Reviewer được chạy thêm đột biến ngoài bảng; kết quả của chúng theo Q7.
2. **`full_mutant_audit`** theo đúng phạm vi và cơ chế bằng chứng hiện hành của `ADR-0060` M9 và cổng K7, trước merge, trừ khi
   chủ kho miễn. Nghĩa vụ này không thay nghĩa vụ 1: M9 không chạy bảng đột biến của `packet_loop_test.py`
   (`.claude/dev/ci_dang_ky_test.py` xếp tệp ấy vào `DA_NOI`).

Đột biến làm tiêu chí N1, N2, I, G, HT đổi màu: chính bảng DB. Trên H3, đo ở lượt 3: Y01–Y03, Y05, Y06,
Y08–Y12 sống (màu "chưa làm"), Y15 và Y16 bị chấm `GIET` (tín dụng giả).

### N4 — ruff

`RUFF_NO_CACHE=true python -m ruff check --select F --output-format json` trên hai tệp write set: đa tập `(code, filename,
message)` của ứng viên bằng của `continuation_base` (16 thông báo, mục 1). Đỏ khi thêm hay mất một phần tử. Nếu nền thực dùng
đổi (merge master mới) thì so với nền mới và ghi SHA.

### N5 — Windows

Theo nguyên văn `ADR-0060` M3(a)–(c) và M4; mọi ca mới (`sr1985_*`) là ca bắt buộc. Phân loại M3 dừng ở bước đầu tiên khớp.

### N6 — chạy đủ suite trước mọi lượt review mã

Trước **mỗi** lượt review mã, executor chạy mọi ca của `CASES` trong `packet_loop_test.py` (16 mảnh `python
.claude/dev/packet_loop_test_manh.py --manh i/16`, i = 0…15, cộng hai ca `CA_DAI` chạy riêng) trên ứng viên và trên
`continuation_base`, cùng máy, hai vế dựng trong **một** lệnh. Đạt khi tập ID đỏ của ứng viên nằm trong tập ID đỏ của nền và số
ID của ứng viên bằng số ID của nền cộng số ca mới. Handoff ghi lệnh, rc, số ID và tập ID đỏ mỗi vế. Reviewer đối chiếu SHA và số
đếm của bằng chứng, và tự chạy lại ít nhất nhóm `sr1985_*`, `moc_dot_bien_phai_khop_DUNG_MOT_CHO`, `moc_kiem_TU_NO_co_rang` và mọi
ca `r1187_*`. Đỏ khi một ca có sẵn đổi từ đạt sang đỏ. Ba lượt review của `-4` chỉ chạy nhóm `sr1985_*` nên không thấy
hồi quy ở N7.

### N7 — một hằng regex (Q5)

- **Vế dương:** `grep -cF 'refs/heads/[^\s@:\\]+' .claude/dev/packet_loop.py` = 1; và theo AST, thân `_spec_merge` lẫn thân
  `_kiem_spec_ref` đều có một tham chiếu tới hằng ấy, không hàm nào gọi `re.*` với literal chứa `refs/heads/`.
- **Vế âm trên nền cũ:** bản cherry-pick H3 cho `grep -cF` = 2 (mục 1).
- `moc_dot_bien_phai_khop_DUNG_MOT_CHO` đạt trên ứng viên (bản cherry-pick H3: đỏ).
- Ba đột biến `r1187_ref_abbreviated`, `r1187_ref_uppercase`, `r1187_ref_tags`, áp bằng `replace(mốc, thay, 1)` của chính bảng
  `MUTANTS` ứng viên lên bản sao, làm ca đích của chúng đỏ bằng assertion.
- Đột biến kiểm: chép lại literal vào `_kiem_spec_ref` ⇒ `grep -cF` = 2 và ca mốc đỏ.

## 5b. `hinh_dang_ke_thua` (`ADR-0069` Q3)

Mỗi lớp có từ hai lần xuất hiện ở packet cũ tính là đã có **hai** lần ở packet này. Lần kế tiếp (lần tính thứ ba) cần mục sổ
`xet_lai_cach_lam` mới neo đúng lượt; lần tính thứ năm là dừng cứng. Đếm chung mọi `loai` (đặc tả và mã). Số lần thật ở `-4`
đếm từ `verdict_lop` ma-1..3 (nhánh `ops/kiem-dong-wp-spec-ref-4-r2-review` @ `39d2de0`) và hai verdict review đặc tả của `-4`
(nhánh `ops/kiem-dong-wp-spec-ref-4-spec-r1`).

| class_slug | `-spec-ref` | `-2` tính / thật | `-3` tính / thật | `-4` tính / thật | tính ở packet này | trạng thái cuối ở `-4` |
|---|---:|---:|---:|---:|---:|---|
| `spec-ref-acceptance-coverage` | 3 | 5 / 3 | 3 / 1 | 5 / 3 (ma 1, 2, 3) | **2** | mở · P2 (F01–F03 lượt 3) |
| `acceptance-observation` | 3 | 4 / 2 | 3 / 1 | 5 / 3 (ma 1, 2, 3) | **2** | mở · P2 (F04 lượt 3) |
| `windows-m3-evidence` | 3 | đóng | — | 2 / 0 | 2 | đóng |
| `spec-ref-source-semantics` | 2 | — | — | 2 / 0 | 2 | đóng |
| `baseline-population-evidence` | 2 | — | — | 2 / 0 | 2 | đóng |
| `ruff-baseline-drift` | — | — | — | 1 / 1 (ma 1) | không kế thừa (< 2) | đóng (miễn N4, issuecomment-8109963753) |
| `adr0069-inheritance-count` | — | — | — | 1 / 1 (đặc tả 1) | không kế thừa (< 2) | đóng |

Cách vá chung của hai lớp mở, theo bảng lớp lượt 3: `spec-ref-acceptance-coverage` đóng bằng các hàng mới của N1, N2, I (mười
đột biến sống của DB); `acceptance-observation` đóng bằng miền rc trước phép so ở G và ranh giới hạ tầng kiểm ở HT. Hội tụ
`|F|/|U|` (`ADR-0069` Q4 mục 4) tính lại từ chuỗi lượt của packet này, theo từng `loai`.

## 6. `luat_dung`

- Theo PROTOCOL §12 và `ADR-0069` Q2–Q4 (trần vòng, lời gọi, revision; lớp lặp; hội tụ). Chạm trần hay dừng cứng thì tách theo
  `ADR-0069` Q3; không `nang_tran` trên bốn trục của Q2, không hỏi chủ kho.
- Trần kích thước `ADR-0053` (mục 3): vượt thì dừng trước review; nâng trần là E2.
- Executor không tự hạ Review Class, không mở rộng `write_set`; cần thêm tệp là E2 (quyền mở rộng write set thuộc chủ kho).

## 6b. `pham_vi_e`

Không chạm E4, E5. Đặc tả không đảo quyết định nào của chủ kho: Q1–Q4 giữ nguyên bản đã duyệt băm của `-4` r2; Q5–Q7 và bảng ca
là hướng chủ kho chọn cho packet này (mục đầu). Đặc tả này chờ chủ kho duyệt băm; người soạn không tự đóng băng.

## 7. `chua_do_duoc`

- CI master của `continuation_base` `2278d5f`: lúc soạn (06:20Z) workflow `gate` đang `queued`, của `9bf300c` đang `in_progress`.
  Đo lại trước review đặc tả và trước khi đóng băng; ghi kết quả vào handoff.
- Thời gian chạy thêm của ca `sr1985_cham_ha_tang` và bảy ca CLI mới: chưa đo.
- Số dòng thêm thật sau mục 5: ước ở mục 3, đo khi thi công.
- Số packet thật sự bị workflow chặn vì `spec_ref`: như mục 1 của đặc tả `-4` r2, `KHÔNG ĐO ĐƯỢC` ở đây.
- Kết quả trên Windows của mọi ca mới: chưa chạy (N5).

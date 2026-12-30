## ĐỐI CHIẾU LƯỢT TRƯỚC

**Yêu cầu sửa.** Đã xác nhận 4/5 finding cũ được vá thật. Còn 7 finding mở thuộc 2 lớp, gồm 3 P2 và 4 P3.

Đã ghi [ket-qua.json](sandbox:/tmp/claude-0/s/589887527048/scratchpad/rv80/runs/d2742f1c/ket-qua.json). Lệnh `kiem-verdict` với `--truoc` bản ghi lượt 1 trả **HỢP LỆ**, rc 0.

Nguồn đối chiếu là lượt 1 tại `299e9c6d6d6fd105713fd675d8d4657abf733d73`.

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| F01 | ĐÃ VÁ THẬT | Thêm một `wp1174_windows_claim_rejected` hoặc hai `wp1174_x`. B giữ nguyên 2112 tên. T thoát lỗi và nêu tên tại `ca_dang_ky`, mảnh và job gom đang chạy. |
| F02 | ĐÃ VÁ THẬT | Ba đột biến chỉ xét nhóm đầu, bỏ họ `cong_d2b_` và đặt chốt trước bộ lọc đều làm `trung2180_chay_suite` đỏ bằng `Chot2180`. |
| F03 | **VÁ HỜ** | Thay bằng `so[2:]` gây 92/1086 sổ sai. Cắt thông báo còn hai tên gây 90/1086 sổ sai. Tuy nhiên, cắt danh sách còn ba tên vẫn qua ca kiểm và làm mất tên thứ tư. |
| F04 | ĐÃ VÁ THẬT | Thay hai ID như lượt 1, kể cả khi ghép với các lỗi G1, G2 và tên trùng bị lọc nền, đều bị kiểm blob bác với rc 2. F06 là đường khác khi blob vẫn khớp. |
| F05 | ĐÃ VÁ THẬT | Đếm được 70 ca gọi trực tiếp và một ca qua module đột biến. Đúng 12 đột biến cũ sửa thân `chay_suite`. Hai mục chọn sai ở r1 đã được loại. |

## A. Bảng finding

Quy ước `Spec` là `ops/specs/wp2180-r2.md`, `Đo` là `ops/specs/wp2180/do.py`, `Test` và `Mảnh` là hai tệp kiểm thử trên cây T.

| ID | Mức | class_slug | Tệp:dòng | Sai gì, phép đo tái hiện và cách vá |
|---|---|---|---|---|
| F03 | P3 | `acceptance-observation` | Mảnh:37–39 · Test:23312–23327 | Thêm `[:3]` sau phép tính `sorted(...)` của `trung`. Ca G2 vẫn xanh, sổ `abcdabcd` chỉ báo `a,b,c`. Lỗi xảy ra khi có từ bốn nhóm trùng, bộ chấm vẫn đỏ nhưng thông báo thiếu. Bổ sung phép thử số nhóm vượt giới hạn của sổ ba tên. |
| F06 | P2 | `nghiem-thu-ket-qua-chay` | Đo:65–89 · Spec:98 | Hai blob đúng vẫn có thể nạp bytecode cũ. Tôi tạo cache timestamp từ phiên bản cùng kích thước, cùng giây sửa, trong đó hai thân ca chỉ in dấu nhận biết, rồi khôi phục đúng nguồn T. A2 thực chạy in cả hai dấu nhưng vẫn báo 73/73, 22/22, rc 0. Dùng tiến trình với thư mục cache riêng mới, hoặc nạp trực tiếp từ bytes đã xác minh. Kiểm bằng cache cũ và đối chứng cache sạch. |
| F07 | P2 | `acceptance-observation` | Test:9302–9308,23263–23276 | Thay phép duyệt để đếm tên bằng `dict.fromkeys(CASES)`. Ca G1 vẫn xanh. Đăng ký hai lần chính cùng một cặp `(tên, hàm)` cho `SONG` vì hai bản bị gộp trước khi đếm. Đây là lỗi có thể xảy ra khi một danh sách đăng ký được nối hai lần. Bổ sung sổ dùng chung đối tượng hàm, giữ cả đối chứng hai hàm khác nhau. |
| F08 | P2 | `acceptance-observation` | Mảnh:36–53 · Test:23312–23322 | Loại `WINDOWS_ONLY` khỏi `trung` vẫn qua ca G2. Thêm một bản `luong_canonical_chay_that` vào sổ thật trả 2114 tên bình thường. Ngoài ra, bỏ toàn bộ `wp1174_` khỏi danh sách trả về vẫn xanh dù chỉ còn 2005 tên. So tập và thứ tự đầy đủ của sổ thật, thử từng họ có lọc nền với đúng hai bản. |
| F09 | P3 | `acceptance-observation` | Test:9306–9308,23267–23275 | Ca G1 bỏ lọt hai biến thể. Thêm điều kiện `chi_chay is None or ten in chi_chay` làm bộ lọc rỗng bỏ qua chốt trùng. Đổi `_TinDungGia` thành `CliSapDo` vẫn xanh vì cùng được phân loại `TIN_DUNG_GIA`. Biến thể đầu ảnh hưởng caller truyền tập rỗng, biến thể sau sai kiểu kết quả đã cam kết. Thêm `set()` và kiểm đúng kiểu. |
| F10 | P3 | `nghiem-thu-ket-qua-chay` | Spec:68,94–95 · Test:23274–23276,23312 · Mảnh:137–140,174 | Lời khai rộng hơn phép đo. G2 chỉ xét 1086/1092 sổ nhỏ. G1 qua `main()` trên Linux không thấy `wp1174_windows_claim_rejected`. Mảnh đột biến đêm cũng không gọi `ca_dang_ky`. Sửa phạm vi từng lời khai và bổ sung phép đo riêng nếu muốn giữ lời khẳng định hiện tại. |
| F11 | P3 | `acceptance-observation` | Mảnh:36–53 · Test:23303–23315 | Chuyển nhánh thoát lỗi xuống sau `main()`, vẫn giữ danh sách tên gốc để tính trùng. Ca G2 vẫn xanh. Với `aa`, `main()` đã chạy một lần trước khi báo lỗi. Sai thứ tự G2 cam kết và có thể phát sinh tác dụng phụ trước khi chặn. Dùng bộ đếm lời gọi, đòi bằng 0 khi có trùng. |

### Phản chứng quan trọng của F06

Hai lượt A2 đều chạy đúng giới hạn được giao.

| Phép đo | T sạch | T có cache cũ |
|---|---:|---:|
| Blob hai tệp | Khớp | Khớp |
| Tree | `c552a2d…` | `c552a2d…` |
| Nền | 73/73 | 73/73 |
| Bỏ qua được báo | 0 | 0 |
| Đột biến `ok` | 22/22 | 22/22 |
| Mã thoát | 0 | 0 |
| Thân G2 và `r1187_failure_oldguard` thực sự được chạy | Có | Không |

Đầu ra thực tế của lượt thứ hai:

```text
PROBE oldguard skipped
PROBE G2 skipped
nền: 73/73 đạt · BỎ QUA: 0
ĐO: 73 ca, nền [('73', '73', '0')] · 22/22 đột biến ok, không ok: [] · rc bộ chia mảnh 0
```

`-B` ngăn ghi bytecode. Phép thử xác nhận Python vẫn đọc cache hiện có. Chạy probe nạp module với `-X pycache_prefix` trỏ vào thư mục trống làm cả hai dấu nhận biết biến mất.

Đây là phản chứng trong cây riêng có cache cũ. Lượt A2 trên cây sạch đã thực sự đạt.

### Giới hạn của G1 và G2

- Trên T nguyên bản, chưa tìm thấy đường để hai tên trùng trong đầu vào thực nhận của `chay_suite` trở thành đạt, hoặc để `ca_dang_ky` trả bình thường khi sổ gốc trùng.
- Đột biến bỏ riêng `wp1174_windows_claim_rejected` bị bắt khi gọi trực tiếp ca G1, nhưng qua `M.chay` lại đạt 1/1, rc 0. Nguyên nhân là bộ lọc nền đã loại tên này.
- Với hai bản `wp1174_windows_claim_rejected`, thử đường `--dot-bien 11/16` và giới hạn còn một đột biến sản phẩm thuộc mảnh ấy cho rc 0, số lần gọi G2 bằng 0. Đây là giới hạn của đường đột biến đêm. Mảnh bắt buộc của CI PR và job gom đang chạy vẫn chặn đúng.

Không yêu cầu thay cách chấm nhánh chung, nhóm `cong_c_k4v_`, xử lý ca vắng hoặc `BoQua` thuộc #2181.

## B. Bảng lớp

Nguồn lượt này là `wp2180/dac_ta-2`, SHA `94d51f617870fde0548dc7ff45e7912caaf32437`.

| class_slug | Finding | Cao nhất | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `acceptance-observation` | F03, F07, F08, F09, F11 | P2 | Mở | Kiểm độc lập kiểu kết quả, số lần gọi, tên và thứ tự đầy đủ. Bao gồm đăng ký cùng hàm, bộ lọc rỗng, nhiều nhóm trùng và sổ thật có lọc nền. |
| `nghiem-thu-ket-qua-chay` | F06, F10 | P2 | Mở | Bảo đảm nội dung thực thi khớp nguồn ghim, thử cache cũ và đối chiếu từng lời khai với tập ca thực sự được đo. |

**Tỷ lệ hội tụ theo lớp là 0/2 = 0%.** Cả hai lớp còn mở. Không có lớp mới hoặc lớp tái mở.

Đối chiếu ba bản ghi wp2176 xác nhận hai lớp này đều được kế thừa với hai lần xuất hiện. Lượt hiện tại là **lần thứ tư** của mỗi lớp theo ADR-0069 Q3–Q4.

Phiên điều phối phải dừng vá để xét lại cách làm và ghi mục sổ mới neo `dac_ta-2` trước lượt tiếp theo. Mục sổ neo lượt 1 không thay thế được. Chưa chạm lần thứ năm hoặc hai chuyển tiếp liên tiếp dưới 50%.

`lien-ket-mission` được kế thừa đúng. Không phát hiện finding mới thuộc `pham-vi-mien-cua-chu-kho`.

## C. Đã đo và giới hạn

### Định danh và toàn vẹn

| Hạng mục | Giá trị |
|---|---|
| Reviewed SHA | `94d51f617870fde0548dc7ff45e7912caaf32437` |
| Reviewed tree | `76c195c1fb848dc52167b45116e29cb79bd92eda` |
| B | `60404e6a4815962d81a3a197362996f137bd251d` |
| Tree T | `c552a2d6a72654de50e5fa43553c6abbee43db75` |
| SHA-256 đặc tả | `255e8948c4435cc41839fab78acabae4dc1fb4433fdb2f864bd9c9c6d9a34506` |
| SHA-256 bản vá | `cef5613d103810b41a075762eca33d985c96f5d8f12217f959fec1f3c7781484` |
| SHA-256 công cụ đo | `b55b03ffd3ec1b9bc6d49b1889db1cae8a77ef8bb141f7115b740ab7b74a7439` |
| SHA-256 bản ghi verdict | `f426fcbaa152049136c529723b059937a0eb4175fab061177ed6425f3861d3e1` |

Ba băm đầu vào khớp cả checkout và Git blob. Snapshot đầu/cuối khớp HEAD, tree, index và băm nội dung tracked. Không quan sát thấy delta tracked, untracked hoặc ignored trong checkout được review.

### A1 và số đếm

`git apply --index`, `git diff --cached --check B` và kiểm hai blob đều rc 0.

| Tệp | Thêm/xóa | Blob T |
|---|---:|---|
| `packet_loop_test.py` | +128/−1 | `b1677b1828096f930ef946eb1081a408ae778929` |
| `packet_loop_test_manh.py` | +4/−0 | `948461d7b7baa4861a81f7ed7d929861b02ec2f8` |

Đúng hai tệp, **132 dòng thêm**, trong trần ADR-0053.

| Chỉ số | B | T |
|---|---:|---:|
| Ca đăng ký | 2113 | 2115 |
| Tên riêng | 2113 | 2115 |
| Sau lọc Linux | 2112 | 2114 |
| Thuộc 16 mảnh bắt buộc | 2110 | 2112 |
| Tổng đột biến | 2392 | 2401 |
| Đột biến nhắm tệp kiểm thử | 103 | 112 |

A2 chọn đúng 71 + 2 ca và 12 + 9 + 1 đột biến.

Duyệt tĩnh kết hợp đếm lời gọi khi chạy xác nhận đủ 71 ca trong phạm vi đã chọn. Ca gọi qua module là `dot_bien_test_khai_bao_chay_va_giet_dung_ca`. Ngoại lệ tìm được ngoài nhóm là `wp1174_gate_required_skip`, thuộc họ đã khai để CI chạy. Quét vị trí thay thế của 112 đột biến nhắm test cho hiệu đối xứng rỗng với tập 21 đột biến sửa `chay_suite`.

### Bảng “Lỗi ở B”

Tiêm bản hỏng đứng trước bản lành, cô lập lượt nền và giữ AC 18/19.

| Cửa | B | T |
|---|---|---|
| `_legacy_main` | rc 0, 1/1 đạt | rc 1, 0/1, nêu tên và `TRÙNG 2 lần` |
| `ca_dang_ky`, tên thường | Trả một tên | Thoát lỗi, nêu tên |
| `ca_dang_ky`, tên bị lọc trên Linux | Trả nguyên 2112 tên | Thoát lỗi, nêu tên |

Bảng trong đặc tả đúng.

### Trạng thái phép kiểm

| Trạng thái | Lệnh hoặc phạm vi | Kết quả |
|---|---|---|
| `passed` | `TMPDIR=…/tmpdia …/v312/bin/python -B ops/specs/wp2180/do.py /dev/shm/w80r/2/T` | rc 0, 73/73 ca, 22/22 đột biến. |
| `passed` | B chỉ thêm hai ca mới | Cả hai đỏ bằng `Chot2180` đúng dự kiến. |
| `passed` | `ops/ci_duong_nhanh_test.py --mot-ca` cho t100–t103 | Bốn ca rc 0. |
| `passed` | `.claude/dev/idiom_py_test.py` | rc 0, `TỔNG: ĐẠT`. |
| `passed` | `packet_loop.py doctrine-scan --root .` | rc 0, 21 tệp, 0 vi phạm. |
| `passed` | `python3 .claude/dev/packet_loop.py kiem-verdict … --truoc …/dac_ta-1.json` | rc 0, `HỢP LỆ`. |
| `failed` | Phản chứng độ phủ và tính đầy đủ của A2 | Tái hiện các finding trong bảng A. |
| `failed` | `k2g2156_bo_loc_event`, `k2g2156_bo_schema_prs` | Ba lượt mỗi bên B và T, đều rc 1 cùng chữ ký `VẪN XANH`. Xác nhận lỗi nền #2177 ngoài A2. |
| `skipped` | A2 sạch | 0 ca. |
| `not_run` | Trọn sổ ca, trọn bảng đột biến, launcher_test, selftest, Windows, full mutant audit, CI | Theo phạm vi review và lời miễn. |
| `not_measured` | GitHub trực tuyến, PR hiện hành, CI thực tế, miễn neo SHA thật | Review offline. Chưa có commit ứng viên mã hoặc merge thật. |

`git diff --check HEAD^ HEAD` trên commit đặc tả trả rc 2 vì bốn dòng ngữ cảnh trống trong tệp patch. Dùng cấu hình whitespace của `ci_duong_nhanh.py` trả rc 0. Diff mã B–T sạch.

### Quy trình và lời miễn

- H1 qua `_spec_merge`. YAML có `mission_issue` nguyên 2180, revision 2, generation 1. Đặc tả và lease g2 của wp2159 cùng khai 2159, băm khớp.
- Classifier trả `sensitive`. Hai OID ADR-0053 và ADR-0055 qua kiểm introduction, parent và first-parent trên mirror không shallow. Dòng ADR-0069 đúng mẫu.
- `ai-dang-giu` trên cây thử dựng 574 nhánh từ refs được cấp trả rc 0 và 0 người giữ cho cả hai đường dẫn.
- `luat_dung`, khai E5 và lịch sử kế thừa phù hợp. Đây là lời gọi review đặc tả thứ nhất của r2.
- K6 và K7 nhận đúng hai dòng miễn neo H qua bộ đọc comment.
- Fixture D2 với CI master `failure` trả rc 12 khi không miễn hoặc miễn neo H. Miễn neo M trả rc 0. Đổi thêm `landed=False` vẫn trả rc 0 khi miễn D2. Vì vậy phải giữ điều kiện kiểm riêng ba thành phần còn lại tại Spec:48.
- Phạm vi miễn Windows, full mutant audit và CI hậu merge phù hợp nguyên văn được giao. CI hậu merge vẫn chạy và kết quả đỏ vẫn phải xử lý.

Môi trường Linux x86_64, Git 2.43.0, Python đo ca 3.12.3, Python validator 3.13.18. Reviewer `openai_codex / codex_cli / machine`, họ `openai`, run `d2742f1c8a5049f8b84714396a6b0484`. Model và effort phục vụ thực tế `KHONG_DO_DUOC` từ receipt hiện có. Sandbox `workspace-write`, hai cây thử ngoài checkout được review.

## D. Windows theo ADR-0060 M3

1. Không thuộc làn lưu trữ M8.
2. Khớp `required` vì diff mã chạm `.claude/dev/**`. Dừng tại bước này.

**Windows `required`.** Classifier thực trả `required` và M9 trả `True` cho cả commit đặc tả và cây T. Chủ kho đã miễn CI Windows, đo trên máy Windows và full mutant audit theo chỉ thị. Ghi `owner_waived` khi có đúng neo SHA.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE** vì còn ba P2 mở, bốn P3 mở và chưa có phê duyệt theo E5.

KET_LUAN: changes_requested

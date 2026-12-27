# Review đặc tả #1535 — r1, lượt 1

**Đề nghị sửa đặc tả trước khi đóng băng.** Có 6 finding thuộc 6 lớp, gồm 1 P1 và 5 P2. Vấn đề chính là phạm vi miễn trừ rộng hơn mục tiêu đã khai và hai đường CI xử lý khác nhau khi miễn trừ trở thành thừa.

| Thuộc tính | Kết quả xác minh |
|---|---|
| `reviewed_sha` | `a4587802d58a8c11ff8d195fe8213d0ef047cd3f` |
| Tree | `145014e531aac258f297d251f24a5b1ee7829e50` |
| Base lúc soạn | `9446129966eefc534a5d2bf8ffb9f84b328a0524` |
| SHA-256 đặc tả | `913b4b7aa5cb94464d18ea1b234aac9b55dea138ed70a2b6336453aaf654cb79` |
| Revision / generation | 1 / 1, chưa cấp lease |
| Review Class | `sensitive`, khớp classifier |
| Reviewer | `openai_codex / codex_cli / machine` |
| Môi trường | Linux x86_64, Python 3.13.18, PyYAML 6.0.3, Git 2.43.0, Codex CLI 0.180.0 |
| Run | `a02f96ca`, model phục vụ và effort chưa có bằng chứng đo độc lập |

Hash blob đặc tả và bản trong checkout khớp nhau. Checkout detached tại đúng SHA, `core.abbrev=7`, kho không shallow. Phiên review không sửa tệp, không gọi mạng, không commit.

## Findings

### F01 · P1 · `mien-tru-theo-duong-dan-che-loi-moi`

**Vị trí** `ops/specs/wp1535-r1.md:15,57,66,78,97,110`

Mục tiêu tuyệt đối ở dòng 15 không đạt được với thiết kế miễn trừ hiện tại. Hai đường dẫn được miễn sẽ tiếp tục nhận `MIEN_TRU` khi phát sinh vi phạm L-6 khác. A3 và A5 vẫn có thể xanh vì tập tên và số lượng miễn trừ không đổi.

**Bằng chứng tự đo**

- `nl -ba ops/kiem_ho_so_land.py`, dòng 129–148, xác nhận mọi `TRUOT` tại đường dẫn được miễn đều chuyển thành `MIEN_TRU`. Không có phép so khóa trượt hay băm nội dung.
- Gọi `kiem(Path('.'), {})` bằng `python3 -B` cho 108 `DAT`, 76 `BO_QUA`, 2 `TRUOT`, rc 1. Gọi cùng hàm với hằng lấy từ `git -C <b35> show HEAD:ops/kiem_ho_so_land.py` cho 108 `DAT`, 76 `BO_QUA`, 2 `MIEN_TRU`, rc 0.
- `sha256sum ops/land/pr{1510,1614}*land-evidence.yaml` xác nhận có thể neo chính xác hai hiện vật hiện hành.

Đây là giới hạn có sẵn của #752, được ghi rõ tại `ops/specs/no-p3-cong-cu-ho-so-r4.md:512-513`. WP1535 mở rộng tác động của nó sang hai hồ sơ đang `landed: true`.

**Đề nghị sửa** Ghim miễn trừ theo đường dẫn và SHA-256 của hồ sơ đã được chủ kho duyệt. Bổ sung nghiệm thu cho trường hợp nội dung thay đổi, lỗi L-6 khác xuất hiện và hồ sơ đã được sửa đúng. Điều chỉnh B2 tương ứng để tránh đỏ giả trên cây tạm. Nếu chủ kho quyết định giữ miễn theo tên, phải thu hẹp objective và ghi rõ quyền miễn mọi lỗi tương lai tại hai đường dẫn ấy trong E5.

### F02 · P2 · `mien-tru-thua-lech-hai-duong-ci`

**Vị trí** `ops/specs/wp1535-r1.md:56-58,64,70,78-85`

A3(d) đòi đỏ khi hồ sơ đã đạt nhưng hằng miễn trừ còn giữ tên. Đường nhanh chỉ xét mã thoát của CLI. CLI hiện hành trả 0 khi hồ sơ được miễn đã đạt hoặc chuyển sang `BO_QUA`, miễn tệp vẫn tồn tại và không còn lỗi khác.

Do đó, một PR chỉ sửa hồ sơ có thể qua đường nhanh, rồi khiến các PR mã tiếp theo đỏ ở `gate-registry`.

**Bằng chứng tự đo**

- `nl -ba ops/kiem_ho_so_land.py`, dòng 134–148, không có điều kiện lỗi cho mục miễn trừ không được sử dụng.
- `sed -n '751,780p;1128,1141p' .github/workflows/ci.yml` xác nhận đường nhanh bỏ `test registry`.
- Gọi `phan_loai_tu_diff` trên đường dẫn `pr1614` cho `duong_nhanh`, thêm bốn đường dẫn write set cho `day_du`.
- Chính `pr672` trên nền đang minh họa trạng thái miễn trừ không sử dụng mà không phát sinh `LOI`.

**Đề nghị sửa** Dùng chung điều kiện kiểm tập miễn trừ thực dùng cho cả hai đường. Bổ sung đối chứng A3(d) qua `kiem-re` thật và trường hợp chuyển sang `BO_QUA`. Nếu giữ hợp đồng mã thoát CLI cũ, thực hiện kiểm bổ sung tại hàm bọc đường nhanh.

### F03 · P2 · `base-hop-le-thieu-bat-bien-phu-thuoc`

**Vị trí** `ops/specs/wp1535-r1.md:36,58-63,76-98`

Hai điều kiện hợp lệ của B chưa bảo đảm những tiền đề mà A1–A6 dựa vào.

- Không kiểm `MIEN_TRU` thực dùng trên B. Hồ sơ `pr672` có thể trở lại trạng thái trượt nhưng được miễn, trong khi vẫn có đúng hai dòng `TRUOT` đã nêu. Gỡ hằng ở T khi đó làm A5 đỏ, ngoài khả năng sửa dữ liệu của write set.
- Không xác minh lại đường gọi trong workflow, đăng ký `MOI`, hay sự tồn tại và hợp đồng của các ca nền mà đặc tả yêu cầu giữ.

**Bằng chứng tự đo**

`git diff --name-only 9446129 HEAD -- ops/ci_duong_nhanh.py ops/kiem_ho_so_land.py ops/kiem_ho_so_land_test.py` rỗng, rc 0. Đọc registry bằng `runpy.run_path` cho bộ test L-6 thuộc `MOI`, ngoài `CACH_LY`, `NHE` và `MOI_WINDOWS`. Đây là các tiền đề đúng tại mốc soạn nhưng chưa thuộc phép kiểm B.

**Đề nghị sửa** Yêu cầu B có rc 1, đúng hai lỗi `authorization_url`, không `LOI`, không miễn trừ thực dùng, có hồ sơ đạt. Kiểm lại đăng ký và đường gọi CI cùng các ca, đột biến và điểm nối cần thiết trước khi cấp lease. Có thể kiểm theo hành vi để tránh buộc revision mới vì thay đổi không liên quan.

### F04 · P2 · `loi-khai-trang-thai-pr672`

**Vị trí** `ops/specs/wp1535-r1.md:51`

Lời khai `pr672` hiện ra `DAT` sai.

**Bằng chứng tự đo**

```text
python3 -B ops/kiem_ho_so_land.py --root . | grep pr672
BO_QUA ops/land/pr672-wp574-land-evidence.yaml
— trang_thai_packet.landed = False, không phải True;
không khối landed_<ngày> nào landed True
```

CLI rc 1 do hai hồ sơ khác, `grep` rc 0. `git log --oneline -- ops/land/pr672*` cho commit `d42713c` hạ trạng thái landed. Kiểm hai khóa mức gốc bằng `_menh_de_truot` vẫn trả cả `authorized_head_sha` và `authorization_url`.

**Đề nghị sửa** Ghi đúng `BO_QUA`, dẫn đính chính wp748 r24. Giữ quyết định gỡ mục miễn trừ vì hiện không được sử dụng. Sửa cả chú thích tương ứng khi thi công, do bản thử cũng ghi nhầm hồ sơ này đã đạt.

### F05 · P2 · `moc-thoi-gian-lich-su-ho-so`

**Vị trí** `ops/specs/wp1535-r1.md:52`

Lời khai không có hồ sơ nào được thêm hay sửa từ ngày 04-12-2026 bỏ sót ba hồ sơ vào chính ngày đó.

**Bằng chứng tự đo**

```bash
git log --first-parent --diff-filter=AM --format='%h %cI' \
  --name-status --since=2026-12-04T00:00:00Z 9446129 \
  -- 'ops/land/*-land-evidence.yaml'
```

Lệnh rc 0.

| Commit | Giờ ngày 04-12, UTC+7 | Thay đổi |
|---|---|---|
| `146a3c1` | 09:17:22 | Thêm `pr1597` |
| `eb2a3f9` | 10:34:09 | Thêm `pr1614` |
| `6927936` | 10:54:57 | Thêm `pr1618` |

`git log --first-parent 6927936..9446129 -- '*-land-evidence.yaml'` rỗng, rc 0.

**Đề nghị sửa** Neo lời khai vào khoảng sau `6927936f1016e4f3d3aba566ddabea46abe3d02d` đến mốc soạn. Giữ đơn vị đếm là tệp khớp glob, vì các thư mục provenance vẫn được bổ sung trong tháng 12.

### F06 · P2 · `nghiem-thu-chua-chung-minh-dung-duong-chay`

**Vị trí** `ops/specs/wp1535-r1.md:59,76-85,98`

A2 và A3 chưa khóa đủ nguyên nhân khiến ca đỏ và việc ca mới thực sự được chạy trong bộ đăng ký.

**Bằng chứng tự đo**

- `ops/ci_duong_nhanh_test.py:2577-2590` chỉ kiểm rc khác 0 và dấu riêng xuất hiện. Điều này không tự chứng minh validator nguồn đã đạt đối với DO7.
- `ops/ci_duong_nhanh_test.py:2362-2370` cho thấy `t58` chỉ kiểm dạng chung của dòng ủy nhiệm. Chạy `python3 -B ops/ci_duong_nhanh_test.py --mot-ca t58_bang_uy_nhiem_phu_dung_buoc_bi_bo` trên nền chưa có DO7 vẫn rc 0.
- `ops/kiem_ho_so_land_test.py:401-414` chỉ chạy ca có trong `CA`. Hàm `bang_chung_xanh` của registry chấp nhận cả `11/11` và `12/12`, tự đo trả `True` cho cả hai. Việc gọi riêng ca A3 chưa chứng minh nó được nối vào `CA`.
- Chính `main()` của bộ L-6 chuyển mọi ngoại lệ thành `DO`, nên lỗi dựng cây cũng có thể cho tên ca đỏ mong đợi.

**Đề nghị sửa** Đòi A2 có bằng chứng riêng validator nguồn rc 0, `t58` kiểm đúng ánh xạ DO4 và DO7. A3 phải chạy qua entrypoint của bộ test, xác nhận ca mới xuất hiện đúng một lần trong `CA` và từng phản chứng đỏ do đúng điều kiện nghiệp vụ. A6 đối chiếu tập ID thực chạy giữa B và T. Giữ số tổng động để không khóa nhầm thay đổi hợp lệ của B.

## Bảng lớp

Nguồn chung của cả sáu lớp là lượt 1, SHA `a4587802d58a8c11ff8d195fe8213d0ef047cd3f`.

| `class_slug` | ID | Mức mở | Cách vá và phép kiểm đóng lớp |
|---|---|---|---|
| `mien-tru-theo-duong-dan-che-loi-moi` | F01 | P1 | Chốt phạm vi E5, kiểm thay đổi nội dung và lỗi mới của từng hồ sơ |
| `mien-tru-thua-lech-hai-duong-ci` | F02 | P2 | Chung điều kiện miễn trừ, A3(d) đổi màu trên cả hai đường |
| `base-hop-le-thieu-bat-bien-phu-thuoc` | F03 | P2 | Kiểm dữ liệu, registry, workflow và điểm nối tại B |
| `loi-khai-trang-thai-pr672` | F04 | P2 | Đối chiếu CLI và trạng thái YAML thực |
| `moc-thoi-gian-lich-su-ho-so` | F05 | P2 | Đo lịch sử first-parent trên khoảng commit xác định |
| `nghiem-thu-chua-chung-minh-dung-duong-chay` | F06 | P2 | Kiểm đăng ký, nguyên nhân đỏ và bằng chứng thực thi độc lập |

Tổng 6 lớp, 6 finding. Chưa có lượt trước để đối chiếu hoặc tính tỷ lệ hội tụ.

## Các hướng đã kiểm còn lại

| Hướng | Kết quả |
|---|---|
| PR chạm mã và hồ sơ | `day_du`. Registry chạy bộ L-6 trên cây checkout. Chưa thấy đường bỏ lọt hồ sơ đúng glob, ngoài miễn trừ, khi giữ nguyên các cổng như thiết kế. |
| Đổi tên tệp | Đổi tên vẫn khớp glob thì tiếp tục được quét. Đổi ra ngoài glob, xuống thư mục con hoặc đổi đuôi thì L-6 không xét. Đây là giới hạn có sẵn của #752, được khóa bởi `ca_b2b_pham_vi`. |
| Cây tạm thiếu hồ sơ | Chưa tìm thấy nơi khác chạy toàn bộ `kiem_ho_so_land_test.py` trên cây tối thiểu. `dung_cay_tam` của bộ đường nhanh dựng tệp giữ chỗ để kiểm registry. Đột biến wp981 gọi riêng `_wp981_ket_qua`. |
| A1, A4 | Khả thi trong write set. `t142` đã kiểm tập hàm và số lần gọi. Sáu đột biến tương ứng năm thay đổi hành vi, trong đó bỏ lời gọi được đo qua hai ca đích. |
| A5, A6 | Khả thi tại mốc soạn, với các điểm cần sửa ở F01–F03 và F06. PR sửa bốn tệp mã được phân loại `day_du`. |
| #752 và wp981 | #752 B3 cấm thêm hồ sơ trượt vào hằng trong phạm vi packet ấy. wp981 r2 M3 giữ nguyên hằng. WP1535 có thể thay quyết định về hằng bằng phê duyệt E5 mới, cần ghi rõ phần thay thế và giữ nguyên luật nhận diện kiểu a/b. |
| Lý do miễn trừ | Readback cục bộ khớp tài khoản `merged_by` và thời điểm hai PR. Ba comment `ducthangho` của #1510 đều sau merge. #1614 chỉ có comment connector. Comment `7396359983` nhận `d4dca55`, không duyệt merge head `47929a7`. Chưa thấy URL duyệt trước merge trong nguồn được giao. `merged_by` chỉ xác minh tài khoản thực hiện. |
| Tiền lệ #1533 | `git log --first-parent` xác nhận `7346ea0` đưa bản sửa `pr1379` vào master. Hồ sơ dẫn comment xác nhận lại `7171861776`. |
| Write set và kích thước | `git -C <b35> diff --numstat HEAD^ HEAD` xác nhận đúng bốn tệp, +77/-14. Nằm trong trần ADR-0053 nếu xác minh lại hiệu lực OID trên ref mới lúc cấp lease. |
| E5 | Phân loại đúng. Hai job đều thuộc `CHECK_BAT_BUOC` tại `.claude/dev/packet_loop.py:2591`. Ruleset GitHub hiện hành chưa đo được offline. Cần chủ kho duyệt băm, audit và duyệt merge đúng SHA. |
| Windows | **`required`**, M3 bước 1 không khớp làn lưu trữ, bước 2 khớp khai báo `windows: required`. |
| `full_mutant_audit` | **`required`**, M9 vì write set chứa `ops/*.py`. |

## Bảng đo và giới hạn

| Trạng thái | Phép đo | Bằng chứng |
|---|---|---|
| `passed` | `git diff --check HEAD^ HEAD` | rc 0 |
| `passed` | `python3 -B ops/land_evidence_nguon.py --root . --tep ...` trên `pr1510`, `pr1614`, `pr672` | rc 0, 3 đạt, 0 vi phạm |
| `passed` | `python3 -B ops/ci_duong_nhanh_test.py --mot-ca <tên>` | `t01`, `t02`, `t58`, `y08`, `k01` đều rc 0 trên nền |
| `passed` | Ruff pin/probe qua `loi_ruff_ci()` | rc 0, 3 vị trí, 0 lỗi |
| `failed` | `python3 -B ops/kiem_ho_so_land.py --root .` | rc 1, 108/110, 0 miễn trừ, đúng hai lỗi URL, 1,638 giây |
| `skipped` | Các ca nhắm đích đã gọi | Không có ca bị bỏ qua |
| `not_run` | Hai suite đầy đủ, selftest, bare Ruff lint, toàn bộ đột biến, CI, Windows, connector | Giới hạn review đặc tả, chưa có T |
| `not_run` | `ai-dang-giu`, fetch và xác minh GitHub trực tiếp | Lệnh kiểm lease gọi `ls-remote`, trái yêu cầu offline |

Bản thử `525ceea321f39a9a4960cde56cea0b33c75d52c6` chỉ được dùng để đối chiếu diff và cấu trúc. Hai OID ADR-0053/0055 khớp lịch sử first-parent cục bộ, nhưng `origin/master` trong sandbox cũ hơn mốc soạn 71 commit theo `git rev-list --left-right --count HEAD^...origin/master`. Chưa thể xác nhận điều kiện ref vừa fetch.

HEAD và tree cuối phiên khớp đầu phiên. Diff và index đều rỗng, rc 0. Thư mục ignored `.codex/` có sẵn, không phát hiện tệp mới.

KET_LUAN: changes_requested

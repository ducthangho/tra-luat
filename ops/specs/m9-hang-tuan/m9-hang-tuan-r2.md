---
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
quy_trinh_ci: ADR-0072
cap_lease: ADR-0073
schema_version: 1
packet_id: m9-hang-tuan
packet_issue: null
revision: 2
status: proposed
base_sha: 8bd1021c655162fa8d6641519eba51a5e683ef53
ban_ma_sha256: 6e88fdd60fa3a38a701ffd38c60339bb2ef5c4817c06c8070d4af26c99e79916
spec_hash: null
review_class: sensitive
risk: sensitive
environment: local
depends_on: []
hinh_dang_ke_thua: khong_ap_dung
---

# [m9-hang-tuan] Lượt thử đột biến đủ (`full_mutant_audit`) chạy mỗi tuần một lần, chỉ còn bắt buộc trên PR chạm bốn tệp (r2)

`packet_issue` để trống vì Issue chưa mở; số Issue ghi ở lease và ở comment duyệt băm, không sửa tệp này.

## nguon_cap_viec

Chủ kho, 31-12-2026, trong cuộc gọi (giờ Việt Nam):

- 20:33: "Rồi thế còn cái việc mà không phải là Git registry mà là tất cả các cái bộ test khác của CI rồi self test rồi full mutant audit chẳng hạn, tất cả bộ test dài thì cũng đều có nguyên tắc đó." Nguyên tắc: động vào đâu thì kiểm ở đấy.
- 20:34, về lượt chạy đủ của mọi bộ vào một giờ cố định: "Một tuần một lần thôi."

Đây là lời chọn hướng. Duyệt băm, cấp lease và merge hỏi riêng.

## 1. Hiện trạng (đo 31-12-2026)

- `ADR-0060` M9 đòi một lượt `ci-dot-bien-du.yml` xanh trên đúng head với mọi PR chạm `.claude/dev/**`, `ops/**/*.py` hoặc `.github/workflows/**`. Cổng K7 của `kiem-merge` cưỡng chế điều đó; đường thoát duy nhất là dòng miễn của chủ kho cho từng SHA.
- 60 lượt gần nhất của workflow ấy (04-12 tới 31-12-2026, REST): 56 lượt gọi tay: 43 xanh, 12 bị huỷ, 1 đang chạy, không lượt nào đỏ. Trung vị của lượt xanh **72 phút**, dài nhất 108 phút. Tổng máy của 8 lượt xanh gần nhất: 284 tới 322 phút mỗi lượt.
- 72 phút dài hơn cả lượt CI của PR (trung vị khoảng 59 phút với PR có mã, khoảng 27 phút sau hai gói `registry-chon-bo` và `ci-nghi-buoc`). Không bỏ yêu cầu này thì PR có mã không thể xuống dưới 72 phút.
- Workflow ấy đã có lịch mỗi tuần (thứ Bảy 19:17 UTC, tức 02:17 Chủ nhật giờ Việt Nam); `canh-tuoi-audit.yml` chạy 6 giờ một lần và báo ở lượt canh kế tiếp khi lượt tuần đỏ, khi lượt tuần vắng quá 12 giờ, hay khi biên nhận xanh gần nhất quá 8 ngày.

Lượt audit gồm hai phần: trọn sổ `gate-registry` ở chế độ đủ (29 bộ), và 8 mảnh đột biến đủ của `ops/nhanh_don_duoc_test.py`. Phần PR đã tự chạy, và phần chỉ audit chạy:

| PR chạm | CI của PR đã chạy đột biến của bộ ấy chưa |
|---|---|
| tệp nguồn hay test của một bộ trong sổ, trừ bốn bộ chế độ nhẹ | rồi, đủ |
| `ops/nhanh_don_duoc.py`, `ops/nhanh_don_duoc_test.py` | mới có ca đích (`gate-nhanh-manh`); ma trận đủ chỉ audit có |
| `.claude/dev/ci_dang_ky_test.py` (sổ và bộ chọn) | mới có phần chung và chín bộ đọc sổ; đủ 29 bộ chỉ audit có |
| `ops-danh-gia-gate.yml`, `ops/specs/wp1473-r2.md` (đầu vào của `ci_provenance_test`) | chưa; chỉ audit có |
| `packet_loop`, `launcher` | audit cũng không có: chúng chạy ở `packet-loop-dot-bien.yml` và `launcher-windows.yml` |
| không chạm bộ nào | không cần |

Hai hàng thứ hai và thứ ba là chỗ audit trước merge còn bắt thêm được lỗi: lịch sử có một lần thật, commit a56a321 vá `gop-bo-kiem-nhom` nhờ lượt audit 39738880374. Từ 01-12, trên 173 merge, 0 chạm `nhanh_don_duoc*`, 13 chạm `ci_dang_ky_test.py`, 2 chạm `ci-dot-bien-du.yml`.

## 2. muc_tieu

Bản vá đã viết sẵn ở `ban-ma-r2.patch` cạnh tệp này (`ban_ma_sha256` ở đầu tệp); người thi công áp nguyên văn. Đổi một dòng thì ra revision mới.

- **M1. Vùng bắt buộc của M9 thu về đúng bốn tệp** (hằng `VUNG_M9` của `.claude/dev/packet_loop.py`): `.github/workflows/ci-dot-bien-du.yml`, `.claude/dev/ci_dang_ky_test.py`, `ops/nhanh_don_duoc.py`, `ops/nhanh_don_duoc_test.py`. Hàm `_cham_m9` so đường dẫn bằng nhau, tính cả thêm, xoá, đổi mode, đổi tên ra hay vào, symlink. Đây là những tệp mà PR sửa chúng thì chỉ lượt đủ mới kiểm trọn.
- **M2. Mọi phần còn lại của K7 giữ nguyên:** cách đọc run, job, attempt; dòng miễn của chủ kho; diff không đo được thì chặn. K2b không đổi.
- **M3. `ADR-0060` M9 và mục *Cưỡng chế* sửa cho khớp**, ghi ngày và lời chủ kho, nói rõ bộ nào chạy ở đâu, và thêm luật cho lượt tuần đỏ: phiên điều phối mở gói vá trong 24 giờ, dò các merge từ SHA xanh gần nhất, đóng khung cũ bằng `KHUNG_DONG_TAY` khi lỗi nằm trong mã. Hiện chưa văn bản nào nói ai xử lý lượt tuần đỏ.
- **M4. Đặc tả đang mở:** tiêu chí đòi audit vì viện dẫn M9 (ví dụ A7 của `ci-nghi-buoc`) thì theo M9 mới kể từ khi gói này land; chỉ tiêu chí có lý do riêng mới giữ.
- **M5. `.claude/skills/land-packets/SKILL.md`** nói đúng khi nào cần hai tham số `--dot-bien-du-*`: diff chạm `VUNG_M9`, hoặc K2b chạy lớp `che_do_dich`.

Lịch hằng tuần không đổi.

## 3. write_set

- `.claude/dev/packet_loop.py` (+3, −2)
- `.claude/dev/packet_loop_test.py` (+26, −22)
- `.claude/skills/land-packets/SKILL.md` (+1, −1)
- `docs/adr/0060-dieu-kien-merge-va-moc-ready.md` (+10, −3)

Tổng 40 dòng thêm, 4 tệp, trong trần `ADR-0053`. Không chung tệp với `ci-nghi-buoc`. Lúc cấp lease phải đo lại người giữ `.claude/dev/packet_loop_test.py`: 31-12 lúc 23:06 giờ Việt Nam, lease `wp2208-r1-g1` (PR #2221) đang giữ tệp ấy.

## 4. ngoai_pham_vi

- **Mở rộng lượt tuần cho các bộ chưa có trong đó** (`cong_cu`, `ci_duong_nhanh`, `bien_nhan_v2`, `lease_publish`, `tl selftest`, `packet_loop` ca nền...) và đổi lượt `packet-loop-dot-bien.yml` từ hằng đêm sang hằng tuần: gói sau. Hiện các bộ ấy vẫn chạy đủ ở `push` lên `master`, nên gói này không làm chúng mất lượt đủ.
- **Bỏ lượt đủ ở `push`** và **chỉ chạy đột biến của hàm bị sửa bên trong một bộ:** các gói sau nữa. Điều kiện thứ tự: không gói nào bỏ lượt đủ ở `push` của một bộ trước khi lượt tuần nhận bộ ấy.
- Hai đầu vào của `ci_provenance_test` ở bảng mục 1 không đưa vào vùng: chúng chỉ đổi khi sửa chính công cụ chấm gate hậu merge, và lượt tuần bắt được.
- K2b (8 mảnh `gate-cong-cu`): không đổi. Khi công tắc `TL_GIAM_G5_CHE_DO_DICH` được bật, K2b vẫn tự đòi lượt audit đúng head cho lớp ấy.
- Ba câu chữ còn nói rộng hơn luật mới, không ảnh hưởng cổng: chú thích `ci.yml` (job `gate-nhanh-manh`), chú thích đầu `ci-dot-bien-du.yml`, và dòng in của `ops/nhanh_don_duoc_test.py`. Sửa hai tệp workflow sẽ kéo việc chạy đủ, nên để gói lượt tuần sửa cùng.

## 5. nghiem_thu

| # | Tiêu chí | Đỏ khi | Lúc chạy |
|---|---|---|---|
| A1 | Mọi ca `cong_m9_*`, `cong_b4_*`, `cong_c_*` của `.claude/dev/packet_loop_test.py` cho cùng kết quả trên cây đã vá và trên nền, và mọi ca `cong_m9_*` đạt (máy cloud có ca `cong_b4_*` đỏ sẵn trên nền vì môi trường, nên so theo tên ca) | một ca đỏ mới | trước review |
| A2 | `cong_m9_pham_vi_git`: trên lịch sử Git thật, `ops/x.py`, `packet_loop.py`, `ci.yml`, `canh-tuoi-audit.yml` không kéo audit; bốn tệp của M1 thì có, riêng workflow audit thử đủ sáu dạng đổi. `cong_m9_ranh_gioi_pham_vi`: đường dẫn gần giống, sai hoa thường không kéo | thiếu một trong bốn tệp, hay kéo một trong các đường dẫn đối chứng | trong A1 |
| A3 | Mọi đột biến `m9_*` bị giết đúng ca đích, gồm chín cái mới: mọi mã, mọi workflow, không vùng nào, so tiền tố, so hậu tố, không phân biệt hoa thường, chỉ workflow audit, bỏ `ci_dang_ky_test.py`, bỏ `nhanh_don_duoc_test.py` | một đột biến sống | trước review |
| A4 | `doctrine-scan --root .` sạch; `doc-claims-check` không thêm lỗi so với nền | có dòng lỗi mới | trước review |
| A5 | CI của chính PR xanh. PR này không chạm vùng mới; nhưng `kiem-merge` phải chạy từ checkout `origin/master` (`git checkout --detach origin/master && python3 .claude/dev/packet_loop.py kiem-merge …`), nơi luật cũ còn hiệu lực, nên PR này **vẫn phải** có một lượt audit xanh trên head của nó, hoặc dòng miễn của chủ kho | thiếu lượt | trước merge |
| A6 | PR có mã đầu tiên sau land: `kiem-merge` không báo thiếu K7 dù không có lượt audit | còn báo K7 | sau land |

Windows: `required` theo `ADR-0060` M3, trừ khi chủ kho tự miễn.

## 6. Lệch protocol và hệ quả cần chủ kho duyệt cùng băm

1. `ADR-0060` M9 đổi như M3. `ADR-0067` ghi "agent không được miễn một lượt `full_mutant_audit` bắt buộc": câu ấy giữ nguyên, chỉ còn áp cho PR chạm bốn tệp ở M1.
2. Kế hoạch nguồn của Mission #1172 (r3, r4) có bất biến I1 "Không giảm full audit M9", và cửa Q8b chỉ cho đổi M9 sau một đợt nghiên cứu (C1) cùng quyết định văn bản của chủ kho. Đợt nghiên cứu ấy chưa làm. Lời duyệt băm này là quyết định văn bản, và thay luôn điều kiện chờ C1.
3. Hệ quả: nếu một PR làm yếu chốt của bộ mà nó không chạm, việc đó chỉ lộ ở lượt tuần kế tiếp: muộn nhất khoảng 7 ngày khi lượt tuần có chạy, khoảng 14 ngày khi vắng một lượt, và phải dò trong các merge của tuần. Lượt tuần đỏ không tự chặn merge.
4. Điểm yếu có sẵn của `canh-tuoi-audit`: sau một lượt tuần đỏ thật, dù các tuần sau xanh, nó vẫn báo cho tới khi có PR thêm khung ấy vào `KHUNG_DONG_TAY`. Vì vậy M3 bắt gói vá làm luôn việc ấy. Kênh báo là comment trên Issue #1520; mã tự ghi là chưa đo có ai nhận được.
5. Cộng với `registry-chon-bo` (đã merge) và `ci-nghi-buoc`: 29 bộ của sổ còn lượt đủ ở lượt tuần; mười bước của `ci-nghi-buoc` còn lượt đủ ở `push`. PR sửa chính sổ hay bộ chọn vẫn phải có audit trên head, nhờ M1.
6. Cái giá của M1: khoảng 8% PR (13 trên 173 merge chạm `ci_dang_ky_test.py`, phần lớn để thêm một bộ mới) vẫn chờ khoảng 72 phút. Muốn bớt nữa thì tách bảng sổ khỏi bộ chọn, là gói khác.

## luat_dung

- Trần và lớp lặp: `ADR-0069` Q2 tới Q4. Trần kích thước: `ADR-0053`.
- `master` đổi một tệp trong write set trước khi áp thì áp lại, chạy lại A1 tới A4; không áp nguyên văn được thì ra revision mới.
- E2: thiếu quyền mở Issue, cấp lease hay merge thì dừng và hỏi, kèm băm và head.

## pham_vi_e

Chạm E5 (đổi cổng merge), nên chờ chủ kho duyệt băm.

## Hoàn tác

`git revert` một commit: K7 lại đòi audit trên từng SHA như trước.

## chua_do_duoc

- A5, A6. Windows. Trọn bảng đột biến của `packet_loop_test.py` (chạy ở `packet-loop-dot-bien.yml`).

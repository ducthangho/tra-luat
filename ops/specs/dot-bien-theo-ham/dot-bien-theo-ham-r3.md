---
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
quy_trinh_ci: ADR-0072
cap_lease: ADR-0073
schema_version: 1
packet_id: dot-bien-theo-ham
packet_issue: null
revision: 3
status: proposed
base_sha: d1e2a19f36d401211daef9b47b0bb0aa3f7c7157
ban_ma_sha256: 57b1598e07d13b032666882b0bf0c235fa80c126b1bbdd2c52c02adaef2da7e7
spec_hash: null
review_class: sensitive
risk: sensitive
environment: local
depends_on: []
hinh_dang_ke_thua: khong_ap_dung
---

# [dot-bien-theo-ham] Bốn bộ dài nhất của `gate-registry` chỉ thử lại đột biến của phần bị sửa; lượt đột biến `packet-loop` chạy mỗi tuần (r3)

`packet_issue` để trống vì Issue chưa mở; số Issue ghi ở lease và ở comment duyệt băm, không sửa tệp này.

## nguon_cap_viec

Chủ kho, 31-12-2026, trong cuộc gọi (giờ Việt Nam):

- 20:32: "trong cái bộ anti gravity ấy, thì cũng chỉ chạy những cái gì mà có liên quan tới cái phần sửa thôi. Có làm được như thế không?"
- 20:33: "tất cả các cái bộ test khác của CI rồi self test rồi full mutant audit chẳng hạn, tất cả bộ test dài thì cũng đều có nguyên tắc đó."
- 20:34, về lượt chạy đủ của mọi bộ vào một giờ cố định: "Một tuần một lần thôi."

Đây là lời chọn hướng. Duyệt băm, cấp lease và merge hỏi riêng.

## 1. Hiện trạng (đo 31-12-2026 và 01-01-2027)

- Sau `registry-chon-bo` (#2224), một bộ trong sổ `gate-registry` chỉ chạy khi PR chạm phụ thuộc của nó. Nhưng đã chạy thì chạy trọn bảng đột biến, dù PR chỉ sửa một dòng ở tệp khác. Ví dụ PR chỉ sửa `packet_loop.py` kéo cả 342 đột biến của `don_rac_test`, dù phần lớn không nằm ở phần vừa sửa.
- Bốn bộ của gói này chiếm khoảng 69% tổng giây CPU của các bộ trong sổ, đo trên các merge từ 01-12-2026: `don_rac_test`, `gate_output_doi_chieu_test`, `land_evidence_nguon_test`, `agy_route_test`. Gần hết thời gian của chúng là vòng đột biến; ca nền của bốn bộ chỉ mất khoảng 330, 120, 105 và 16 giây.
- Vòng đột biến và hai ca dài của `packet_loop_test.py` chạy hằng đêm ở `packet-loop-dot-bien.yml`, không chặn merge.

## 2. muc_tieu

Bản vá đã viết sẵn ở `ban-ma-r3.patch` cạnh tệp này (`ban_ma_sha256` ở đầu tệp); người thi công áp nguyên văn. Đổi một dòng thì ra revision mới.

- **M1. Mô-đun chọn `ops/chon_dot_bien.py`.** `loc()` nhận bảng đột biến của bộ và SHA gốc ở biến `TL_CHON_DOT_BIEN`, so bản ở SHA gốc với bản trên cây bằng cây cú pháp theo từng tên mức mô-đun. Chú thích, dòng trống và lời mô tả đầu tệp không tính là sửa. Một mục phải chạy khi có ít nhất một điều:
  1. hàm, lớp hay câu mức mô-đun chứa neo của nó trong tệp đích bị sửa, hoặc dùng thẳng một giá trị mức mô-đun bị ảnh hưởng (chính nó đổi, bị xoá, hay dựng bắc cầu từ một thứ vừa đổi, kể cả qua vòng `for` hay lời gọi hàm mức mô-đun);
  2. ca đích, hay một hàm, lớp, giá trị trong tệp bộ mà ca ấy với tới (bắc cầu, theo tên, kể cả tên phương thức hay thuộc tính khai trong lớp), bị sửa hay bị xoá; ca đăng ký lúc chạy, không có `def` để soi, thì chỉ cần tệp bộ bị sửa;
  3. hàng khai mục ấy là mới hay khác bản cũ, hoặc hằng mà hàng ấy dùng bị sửa; mục sinh bằng vòng lặp thì tính theo câu sinh, kể cả khi dữ liệu trong vòng mang sẵn tên mục;
  4. neo không còn đúng một chỗ, để bộ tự báo hỏng như cũ.
- **M2. Không chắc thì chạy đủ.** Chạy trọn bảng khi: không có biến ấy (gọi tay, lượt tuần), giá trị không phải SHA đủ 40 ký tự, git lỗi, tệp đích hay tệp bộ là tệp mới, vắng hoặc không phân tích được, khung chạy đột biến của bộ đổi (`main`; hoặc `chay_dot_bien`, `phan_hang`, `chay_con`, `chay_ca` cùng mọi thứ bốn hàm này với tới, gồm lớp giàn thử), câu khai hay ghi vào `CA` đổi (bỏ hay thêm một ca mà không sửa hàm nào), các câu gán mức mô-đun đổi thứ tự, hay một câu mức mô-đun không gắn tên nào bị sửa. Câu `if __name__ == "__main__"` không tính là nơi dựng giá trị.
- **M3. Bốn bộ gọi `loc()`** trước khi chạy ca nào. Ca nền luôn chạy trọn. Biến bị gỡ khỏi môi trường ngay, nên ca chạy lồng `main()` và tiến trình con vẫn chạy đủ. Bảng tự kiểm bộ phân hạng (`TU_KIEM`) được chọn bằng đúng luật M1. Bảng đột biến rỗng vẫn làm bộ đỏ.
- **M4. Dòng tổng khác hẳn.** Lượt chọn in `DOT BIEN CHON: a/a bi giet dung ly do, bo qua k khong bi cham`; bộ Antigravity nối thêm `, bo qua k khong bi cham`. Sổ không nhận `0/0` kèm bỏ qua 0, vẫn cấm mọi dòng `TONG: DO`, và chỉ nhận dòng ấy khi chính sổ đã xếp bộ vào chế độ `chon`; ở chế độ đủ, dòng ấy làm job đỏ.
- **M5. Sổ `ci_dang_ky_test.py`** đặt chế độ `chon` cho bốn bộ khi đo được diff và diff không chạm vùng chung (`VUNG_CHUNG`) hay chính `ops/chon_dot_bien.py`. SHA gốc là SHA mà sổ đang dùng để chọn bộ. Áp cho PR vào `master` và `push`; PR vào nhánh khác chạy đủ. `ci-dot-bien-du.yml` và `workflow_dispatch` không có diff nên chạy đủ.
- **M6. `ops/chon_dot_bien_test.py`** là bộ mới của sổ, 11 ca và 58 đột biến; luôn chạy đủ mỗi khi nó chạy.
- **M7. `packet-loop-dot-bien.yml`** đổi lịch từ hằng đêm sang `17 19 * * 6` (02:17 Chủ nhật giờ Việt Nam), cùng khung với `ci-dot-bien-du.yml`; tên đổi thành "(hằng tuần)". Gọi tay vẫn được.

## 3. write_set

- `.claude/dev/agy_route_test.py` (+6, −3)
- `.claude/dev/ci_dang_ky_test.py` (+58, −5)
- `.github/workflows/packet-loop-dot-bien.yml` (+2, −2)
- `ops/chon_dot_bien.py` (+178, mới)
- `ops/chon_dot_bien_test.py` (+470, mới)
- `ops/don_rac_test.py` (+7, −4)
- `ops/gate_output_doi_chieu_test.py` (+8, −6)
- `ops/land_evidence_nguon_test.py` (+6, −4)

```yaml
nang_tran:
  ai_nang: ducthangho   # chờ chủ kho duyệt cùng băm này
  can_cu: >-
    `git diff --numstat` của bản vá đóng băng: 8 tệp, 735 dòng thêm, 24 dòng bỏ. 470 dòng là bộ thử của mô-đun mới.
    Tách mô-đun khỏi nơi gọi thì gói đầu land mã không ai dùng, và sổ đỏ vì bộ thử mới phải đăng ký cùng lúc.
    Bớt bộ thì vẫn hơn 450 dòng: bốn chỗ gọi cộng lại chỉ 27 dòng thêm.
  tran_cu: "≤ 6 tệp / ≤ 450 dòng thêm (ADR-0053)"
  tran_moi: "≤ 8 tệp / ≤ 800 dòng thêm"
```

Không chung tệp với `ci-nghi-buoc` (#2228) và `m9-hang-tuan` (#2231). Đo 01-01-2027 lúc 00:12 giờ Việt Nam: không lease còn hạn nào giữ các tệp trên; lúc cấp lease phải đo lại.

## 4. ngoai_pham_vi

- Các bộ còn lại của sổ (`ci_provenance`, `cloud_agent_creds`, `llm_route`, `deepseek_ban_va`, `kiem_dong_wp_*`, `doc_receipt_thu_hoi`, `launcher_agy*`...): cùng cách gọi, gói sau.
- `phan_chung()` của sổ, 8 mảnh `gate-cong-cu`, `gate-packet-loop`, `launcher`: gói sau.
- PR chạm bốn tệp của M9 mới (`m9-hang-tuan`) vẫn phải có lượt đủ trên head.
- Đột biến ở cấp dòng thay vì cấp hàm: không làm, vì một dòng trong hàm có thể đổi ý nghĩa của dòng khác cùng hàm.

## 5. nghiem_thu

| # | Tiêu chí | Đỏ khi | Lúc chạy |
|---|---|---|---|
| A1 | `ops/chon_dot_bien_test.py`: 11 trên 11 ca, 58 trên 58 đột biến bị giết đúng ca đích | ca đỏ, đột biến sống hay chết sai ca | trước review |
| A2 | `ca_chon_bo` đạt hết; `dot_bien_chon_bo` nền sạch và 29 đột biến đỏ đúng tập ca đã khai | lệch tập, hay không áp được | trước review |
| A3 | Đầu tới cuối qua `--chay`: PR sửa một hàm của `agy_route.py` và thêm một chú thích cạnh neo tự kiểm của `land_evidence_nguon.py` thì hai bộ in dòng chọn với đúng số mục `loc()` trả, mục tự kiểm hỏng neo làm bộ `land_evidence_nguon` đỏ ngay ở PR | số mục lệch, hay lỗi tự kiểm không lộ | trước review |
| A4 | Không có biến: bốn bộ in dòng đủ như cũ, mọi đột biến bị giết | dòng `CHON` xuất hiện, hay có đột biến sống | trước review |
| A5 | `phan_chung()` trọn bộ: `PHẢN CHỨNG: N/N đỏ đúng`. Máy không có `actionlint` thì đúng một ca `p651-M4-yaml-tho-goc` lọt, như trên nền | ca khác lọt | trước khi cấp lease |
| A6 | `doctrine-scan` sạch, `doc-claims-check` không thêm lỗi so với nền | có dòng lỗi mới | trước review |
| A7 | CI của chính PR xanh. PR này chạm sổ, nên theo `ADR-0060` M9 (cả bản cũ lẫn bản của `m9-hang-tuan`) phải có một lượt `ci-dot-bien-du.yml` xanh trên head, hoặc dòng miễn của chủ kho | thiếu lượt | trước merge |
| A8 | Canary: PR đầu tiên sau land kéo một trong bốn bộ mà không chạm vùng chung thì log có dòng `DOT BIEN CHON`, và bộ ấy không quá 10 phút khi không đột biến nào bị chạm | thiếu dòng, hay dài hơn | sau land |
| A9 | Lượt `packet-loop-dot-bien.yml` theo lịch đầu tiên sau land bắt đầu trong khung Chủ nhật | chạy đêm khác, hay vắng | sau land |

Windows: `required` theo `ADR-0060` M3, trừ khi chủ kho tự miễn.

Kết quả từng tiêu chí trên bản thử ghi ở `ket-qua-thu.md`.

## 6. Thử lại trên lịch sử

Áp bộ chọn lên các merge từ 01-12-2026 tới d1e2a19 mà bộ tương ứng phải chạy; bảng của từng bộ nạp thật ở đúng merge ấy, gồm cả mục sinh bằng vòng lặp:

| Bộ | Số merge | Đột biến phải chạy trước | Sau | Còn |
|---|---|---|---|---|
| `don_rac_test` | 54 | 8.706 | 2.586 | 30% |
| `gate_output_doi_chieu_test` | 61 | 13.910 | 3.893 | 28% |
| `land_evidence_nguon_test` | 45 | 6.525 | 2.176 | 33% |
| `agy_route_test` | 15 | 1.221 | 1.065 | 87% |

Phần còn lại chủ yếu là 8 tới 14 merge mỗi bộ chạm vùng chung, và vài merge sửa chính khung hay giàn thử của bộ, nên vẫn chạy đủ.

Lịch sử tháng 12 ít PR sửa chính bốn tệp đích. Với loại PR ấy mức giảm rõ hơn: thêm một câu vào `main` của `don_rac.py` chỉ kéo 6 trên 342 đột biến, vào `_kiem_doi_so_exec` của `agy_route.py` 1 trên 95.

Mô phỏng thời gian `gate-registry` trên 179 merge từ 01-12-2026 tới d1e2a19, 103 merge có ít nhất một bộ chạy: trung vị từ 40,8 xuống 6,9 phút, trung bình 31,9 xuống 19,3, và số merge dưới 10 phút từ 34 lên 60. Nhóm 10% dài nhất không đổi, khoảng 63 phút: đó là các PR chạm vùng chung hoặc sửa chính sổ. Đây là mô phỏng bằng thời lượng một lượt đo, không phải cam kết.

## 7. Lệch protocol và hệ quả cần chủ kho duyệt cùng băm

1. **§10.1, bán kính đột biến:** lượt chọn không phải bằng chứng bán kính đủ. Cùng kiểu lệch mà `registry-chon-bo` r3 mục 8 đã xin, nay áp bên trong một bộ. Lượt `push` lên `master` cũng chọn, nên lượt đủ của bốn bộ chỉ còn ở lượt tuần.
2. **Lỗi lộ muộn:** sửa hàm A có thể làm đột biến của hàm B không bị sửa sống sót (ca đích đi qua cả hai). Sửa một tệp phụ trợ không chứa neo nào, ví dụ `ops/lease_publish.py` với `don_rac_test`, thì không đột biến nào chạy lại. PR ấy vẫn xanh; lượt tuần bắt, muộn nhất khoảng 7 ngày, hoặc khoảng 14 ngày khi vắng một lượt. Ca nền vẫn chạy trọn nên lỗi hành vi mà ca nền thấy được thì lộ ngay ở PR.
3. **Theo tên, không theo kiểu:** quan hệ gọi hàm suy từ tên trong mã. Gọi qua chuỗi hay qua một bảng khai (`CA`, `DOT_BIEN`...) thì không thấy; thuộc tính gán qua `self` trong phương thức cũng vậy khi ca chỉ nhận đối tượng qua tham số. Những chỗ ấy chỉ lượt tuần bắt.
4. **Đột biến `packet-loop` từ hằng đêm sang hằng tuần:** lỗi loại này lộ muộn nhất khoảng 7 ngày thay vì 1. `canh_do_lien_tiep.py` chỉ báo sau hai lượt đỏ liền, nên có thể tới lượt tuần thứ hai mới có báo động. Lượt theo lịch bị GitHub bỏ thì không gì báo; hằng đêm thì đêm sau tự bù, hằng tuần thì mất trọn một tuần.
5. **Với `m9-hang-tuan` (#2231):** bảng mục 1 của đặc tả ấy ghi CI của PR đã chạy đủ đột biến của bộ bị chạm. Sau gói này câu ấy không còn đúng với bốn bộ: PR chỉ chạy phần bị chạm, lượt đủ còn ở lượt tuần.
6. Trần kích thước nâng như khối `nang_tran` ở mục 3.

## luat_dung

- Trần và lớp lặp: `ADR-0069` Q2 tới Q4. Trần kích thước: khối `nang_tran`.
- `master` đổi một tệp trong write set trước khi áp thì áp lại, chạy lại A1, A2, A3, A6; không áp nguyên văn được thì ra revision mới.
- E2: thiếu quyền mở Issue, cấp lease hay merge thì dừng và hỏi, kèm băm và head.

## pham_vi_e

Chạm E4 và E5 (đổi cổng CI, lệch §10.1, nâng trần), nên chờ chủ kho duyệt băm.

## Hoàn tác

`git revert` một commit: bốn bộ lại chạy trọn, lịch `packet-loop` về hằng đêm. Cần lượt đủ mà không đổi mã thì gọi tay `ci-dot-bien-du.yml` hoặc `packet-loop-dot-bien.yml` trên ref ấy.

## chua_do_duoc

- A7 tới A9. Windows.
- Thời lượng thật trên runner; số ở mục 6 là mô phỏng.
- Bốn nơi gọi `loc()` chưa có ca tự động riêng; A3 và A4 chạy tay trước review, và mỗi PR kéo bộ ấy đều đi qua chúng.

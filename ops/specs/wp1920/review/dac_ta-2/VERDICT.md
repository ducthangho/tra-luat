Reviewed spec: eb244e9fcf3f80963908e58cc48b08df4f559209dcc4c51606aef1706c12c8fc

### ĐỐI CHIẾU LƯỢT TRƯỚC
- **F01** (`phep-do-nhom-tien-trinh-dua-thu-hoi-hau-due-va-da-nen`) — **ĐÃ VÁ THẬT**: `ops/specs/wp1920-r2.md:27` hạ `[]` thành quan sát của một lần quét, không phải bằng chứng tuyệt đối; `wp1920-r2.md:35` (M1) chỉ nhận `[]` trước hạn; `wp1920-r2.md:61-62` (§5) khai đủ ba giới hạn của `_thanh_vien_nhom` (`.claude/dev/launcher.py:573-608`: nuốt lỗi đọc `/proc/<pid>/stat`, chụp PID một lần có thể sót `fork`, nền POSIX khác Linux/Darwin trả `None` giữ hành vi cũ), nêu rõ `launcher.py` ngoài `write_set` và macOS `killpg` chưa đo. *(Lưu ý nhỏ không chặn: §1 nói `/proc` chưa nhắc nhánh `ps` Darwin; §5 chưa nhắc `ValueError`/`IndexError` tại `launcher.py:586` hay `timeout=15`/thiếu `encoding=` tại `launcher.py:591-592` và chưa lặp lại ở §8.)*
- **F02** (`ngan-sach-han-va-nap-launcher-trong-vong-cho`) — **ĐÃ VÁ THẬT**: `wp1920-r2.md:35` (M1) bắt nạp launcher trước khi tính hạn, giữ đúng tên `_nap_launcher_thu_hoi` (`ops/lease_publish_test.py:5675`) và chỉ nhận `[]` về trước hạn; `wp1920-r2.md:36,44` (M2, A2) thêm nhánh giả và đột biến thứ tư "`[]` về sau hạn". `ban-nhap-wp1920.patch` hunk 1 (nạp trước `han`, kiểm `== [] and time.monotonic() < han`) và hunk 4 (`tran=0.5`, bỏ `troi < 0.3`) khớp M1–M2.
- **F03** (`tieu-chi-windows-m3-khong-hop-le-tren-base`) — **ĐÃ VÁ THẬT**: `wp1920-r2.md:49` (A7) yêu cầu chạy trọn `ops/lease_publish_test.py` ở cả base và ứng viên, cùng máy, một lệnh, xuất danh sách test ID kèm kết quả (`main()` in `>>> vao`/`<<< ra`/`ĐỎ`/`BỎ QUA` từ `ops/lease_publish_test.py:19870`); tách rõ `t313` chỉ đòi ở ứng viên nên tránh `rc=3` `RC_CHON_CA_SAI` (`ops/lease_publish_test.py:19864-19866`); neo M3(a)/M3(b)/M3(c) của `docs/adr/0060-dieu-kien-merge-va-moc-ready.md` và nêu `t313` xanh trên Windows chỉ chứng minh phần giả.
- **F04** (`neo-tieu-chi-dot-bien-va-lenh-do-con-mo-ho`) — **ĐÃ VÁ THẬT**: (a) `wp1920-r2.md:37` (M3) siết tiền tố `loi-thu-hoi: child im lặng`, khớp duy nhất `ops/lease_publish_test.py:19493` và loại `missing` (`:19468`); (b) `wp1920-r2.md:45` (A3) so tập PID `sleep 30` khác `Z` sau với trước lượt đo; (c) `wp1920-r2.md:43` (A1) bổ sung 3 lượt song song và nêu thứ làm đỏ `t131` (A3 — `t131` gọi `_do_doc_im_lang` tại `ops/lease_publish_test.py:6611`, hàm này gọi `_nhom_posix_da_chet` tại `:6509`) và `t313` (A2); (d) `wp1920-r2.md:48` (A6) thêm `ops/lease_publish_test.py` sau `ruff check --select F` và nêu rõ nhánh thi công rẽ thẳng từ `base_sha`.
- **F05** (`sieu-du-lieu-dac-ta-va-luat-loai-tru-chua-chinh-xac`) — **VÁ HỜ**: r2 đã sửa `sys.platform` (`wp1920-r2.md:10`), `create=True` (`:36`), xác nhận chưa có comment bền và chờ chủ kho duyệt băm theo `ADR-0067` quyết định 2 (`:8`), bổ sung `merge 1a7f6aa` (`:59`, chưa kiểm được lịch sử git). Còn hở: dòng E3 (`:72`) vẫn thiếu ba trường bắt buộc của `ADR-0067` (`quyết định nào, bằng chứng, hậu quả nếu giữ nguyên`); §8 (`:78`) ghi giờ gần đúng `13:2xZ` thay vì mốc phút cụ thể.

### Đánh giá A1–A8
| # | Đạt/Đỏ bằng máy | Nhận xét | Kết luận |
|---|---|---|---|
| A1 | Có (`--chi-ca=` ×10 + 3 lượt song song) | `t131`/`t260`/`t308`/`t309`/`t313` đều nối đúng cơ chế; `t131` đỏ bởi A3, `t313` đỏ bởi A2 | Đạt |
| A2 | Có (4 đột biến M1 trên `t313`) | Cả bốn (bỏ hỏi, nhận `None`, luôn `True`, nhận `[]` sau hạn) đều bị `nhom-gia`/`nhom-that` giết | Đạt |
| A3 | Có (`t308` + `t139` + so tập PID) | Tiền tố `loi-thu-hoi: child im lặng` (`:19493`) và `S8 nhóm tiến trình cat-file im lặng còn hậu duệ sống` (`:6509`) khớp; trên container `t139` vẫn đối chiếu được `SAI_KY_VONG` và số giết +1 | Đạt |
| A4 | Có (107/106, sống 3) | Khớp base `ops/lease_publish_test.py:7410-7411` (`106`, `103/3`) + `int(hasattr(os, "killpg"))` | Đạt |
| A5 | Có (`chay_lease_publish_test.sh`, một lệnh) | Base và ứng viên dựng cùng lệnh; tránh hồi quy mới | Đạt |
| A6 | Có | Đủ đường dẫn `ruff`, nêu rõ rẽ từ `base_sha`; `ops/bash_nen.py` có mặt (`packet_loop.py` là viết tắt của `.claude/dev/packet_loop.py`) | Đạt |
| A7 | Có (trọn suite Windows, base rồi ứng viên) | Đúng M3(a)–(c), tách `t313` khỏi base, khai rõ phần thật chỉ Linux. Lưu ý: M3(a) cấm test bắt buộc `skipped` nên đọc kỹ các ca `SO_BO_QUA` sẵn có | Đạt |
| A8 | Có (`gate-ops`, `ci-dot-bien-du.yml`) | Đúng SHA PR | Đạt |

### Phân loại Windows (ADR-0060 M3 đúng thứ tự) và nhãn điều phối
1. Bước 1 (làn lưu trữ M8 chỉ `ops/reviews/**`, `ops/land/**`): không khớp (`write_set` là `ops/lease_publish_test.py`).
2. Bước 2 (`required`): khớp ngay tại đây — đặc tả khai `windows: required`, và bản nháp thêm dòng chứa `subprocess` và `sys.platform` trong `.py`. Dừng tại bước 2.

Chốt: `windows: required` · `review_class: sensitive` (`_tinh_lop_tu_write_set` tại `ops/lease_publish.py:428` trả mặc định `sensitive` cho `ops/lease_publish_test.py`) · `full_mutant_audit: required` (M9) · `pham_vi_e`: **không chạm E4, không chạm E5**. Đặc tả này không thuộc Mission đã duyệt hướng nên vẫn chờ chủ kho duyệt băm theo `ADR-0067` quyết định 2 (`wp1920-r2.md:8`).

### Finding
**F05 · P3 · `sieu-du-lieu-dac-ta-va-luat-loai-tru-chua-chinh-xac`** *(mang sang từ lượt 1)*
- Chỗ: `ops/specs/wp1920-r2.md:72` (§7 `luat_dung`, dòng E3), `:78` (§8 `chua_do_duoc`), `:71` (dòng E2 thiếu nhắc "duyệt băm đặc tả" đã nêu ở `:8`).
- Cơ chế hỏng: câu "Mỗi câu mang theo mức đã dùng, còn thiếu gì và để làm gì" nằm cuối mục E2 (`:71`), không phủ E3 (`:72`). Theo bảng `ADR-0067` và `.claude/skills/soan-spec/SKILL.md` L7(ii), E3 bắt mang theo `quyết định nào, bằng chứng, hậu quả nếu giữ nguyên`. Ngoài ra `:78` ghi giờ gần đúng `13:2xZ` thay vì mốc phút đo thật. Không ảnh hưởng hành vi mã hay khả năng đo A1–A8.
- Cách vá cả lớp: bổ sung ba trường bắt buộc của E3 ngay tại `:72`, ghi rõ mốc phút `HH:MMZ` tại `:78` (và tùy chọn nhắc "duyệt băm đặc tả" ở `:71`). Khi `dac_ta/2` `approve`, theo `ADR-0060` M1 vẫn phải đóng có bằng chứng hoặc chủ kho miễn P3 này neo đúng băm trước khi dùng.

### BẢNG LỚP
| `class_slug` | Findings | Trạng thái | Mức cao nhất | Ghi chú |
|---|---|---|---|---|
| `phep-do-nhom-tien-trinh-dua-thu-hoi-hau-due-va-da-nen` | — | đóng | — | F01 ĐÃ VÁ THẬT |
| `ngan-sach-han-va-nap-launcher-trong-vong-cho` | — | đóng | — | F02 ĐÃ VÁ THẬT |
| `tieu-chi-windows-m3-khong-hop-le-tren-base` | — | đóng | — | F03 ĐÃ VÁ THẬT |
| `neo-tieu-chi-dot-bien-va-lenh-do-con-mo-ho` | — | đóng | — | F04 ĐÃ VÁ THẬT |
| `sieu-du-lieu-dac-ta-va-luat-loai-tru-chua-chinh-xac` | F05 | mở | P3 | VÁ HỜ (E3 thiếu trường bắt buộc; `13:2xZ`) |
| `bien-nhat-quan-dot-bien-va-mau-so-t139` | — | sạch | — | `ops/lease_publish.py:2102`, `t260` `:6509`, `t308` `:19493`, mẫu số 107/106 đúng |
| `nhieu-mock-popen-khi-nap-va-goi-launcher` | — | sạch | — | `_do_doc_im_lang` và `t260` gọi ngoài mock `Popen`; `_kiem_wp1846_batch` lọc `"cat-file"`/`"--batch"` |
| `phan-loai-review-class-m9-pham-vi-e-va-luat-dung-l7` | — | sạch | — | `sensitive`, M9 `required`, `pham_vi_e`, `ADR-0069`, kích thước nháp (+40/−4) dưới trần `ADR-0053` |
| `tinh-xac-dinh-t313-tren-linux-va-windows` | — | sạch | — | `waitid(WNOWAIT)` tất định, `create=True` an toàn trên Windows, `finally` dọn sạch |

### Phần không kiểm được
- Không có lệnh/mạng nên chưa kiểm: tệp gốc `docs/adr/0068-*.md` (chỉ đối chiếu qua `PROTOCOL_DA_PHIEN.md` §1.1/§8.3/§12/§20 và `THE_VONG_VA_REVIEW.md`), lịch sử git (`PR #1836`, `1a7f6aa`, OID land `ADR-0053`/`0055`), danh sách toàn bộ caller khác của `_nhom_posix_da_chet`, toàn bộ `SO_BO_QUA` trên Windows, các dòng 81–539 và 681–7389 của `.claude/dev/launcher.py`, cũng như khả năng `len(CA)` bị ghim ở đoạn chưa đọc của `ops/lease_publish_test.py`.
- Chưa có mã ứng viên; mọi số đo của người soạn trong container (`wp1920-r2.md:78`), Windows, Darwin và hành vi `/bin/sh` ngoài `dash` (liệu lệnh cuối `sleep 30` có bị tối ưu `exec`) đều chưa được đo độc lập.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1920",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "eb244e9fcf3f80963908e58cc48b08df4f559209dcc4c51606aef1706c12c8fc",
  "luc": "2026-12-25T14:49:46Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout của lượt dac_ta/2",
  "ket_luan": "approve",
  "findings": [
    {
      "id": "F05",
      "class_slug": "sieu-du-lieu-dac-ta-va-luat-loai-tru-chua-chinh-xac",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "phep-do-nhom-tien-trinh-dua-thu-hoi-hau-due-va-da-nen",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "ngan-sach-han-va-nap-launcher-trong-vong-cho",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "tieu-chi-windows-m3-khong-hop-le-tren-base",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "neo-tieu-chi-dot-bien-va-lenh-do-con-mo-ho",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "sieu-du-lieu-dac-ta-va-luat-loai-tru-chua-chinh-xac",
      "finding_ids": [
        "F05"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "F01",
      "class_slug": "phep-do-nhom-tien-trinh-dua-thu-hoi-hau-due-va-da-nen",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "wp1920-r2.md:27 hạ [] thành quan sát một lần quét; M1 (:35) chỉ nhận [] trước hạn; §5 (:61-62) khai đủ 3 giới hạn của launcher.py:573-608 và macOS chưa đo."
    },
    {
      "finding_id_truoc": "F02",
      "class_slug": "ngan-sach-han-va-nap-launcher-trong-vong-cho",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "M1 (:35) nạp _nap_launcher_thu_hoi trước hạn và loại [] về sau hạn; M2 (:36) và A2 (:44) thêm nhánh giả và đột biến thứ tư; bản nháp hunk 1 và 4 khớp."
    },
    {
      "finding_id_truoc": "F03",
      "class_slug": "tieu-chi-windows-m3-khong-hop-le-tren-base",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "A7 (:49) chạy trọn ops/lease_publish_test.py ở base và ứng viên trong một lệnh, xuất danh sách ID kèm kết quả, tách t313 khỏi base tránh rc=3 (:19864-19866), nêu rõ phần thật chỉ Linux."
    },
    {
      "finding_id_truoc": "F04",
      "class_slug": "neo-tieu-chi-dot-bien-va-lenh-do-con-mo-ho",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "M3 (:37) siết tiền tố loi-thu-hoi: child im lặng (:19493, loại :19468); A3 (:45) so tập PID sleep 30; A1 (:43) nêu rõ thứ làm t131/t313 đỏ; A6 (:48) thêm đường dẫn ruff và rẽ từ base_sha."
    },
    {
      "finding_id_truoc": "F05",
      "class_slug": "sieu-du-lieu-dac-ta-va-luat-loai-tru-chua-chinh-xac",
      "nhan": "VÁ HỜ",
      "bang_chung": "Đã vá sys.platform (:10), create=True (:36), ADR-0067 QĐ2 (:8), merge 1a7f6aa (:59); nhưng dòng E3 (:72) vẫn thiếu 3 trường bắt buộc ADR-0067 (quyết định nào, bằng chứng, hậu quả nếu giữ nguyên) và §8 (:78) ghi 13:2xZ chưa rõ phút."
    }
  ]
}
```

KET_LUAN: approve

Reviewed commit: c7ba0c5e7630b658828717630045f1e996e1fb12

### 1. Phân loại và phạm vi
- **Windows (`ADR-0060` M3 đúng thứ tự):** (1) Không thuộc làn lưu trữ M8 (diff chạm `ops/lease_publish_test.py`). (2) **Khớp `required`**: đặc tả `wp1920-r2.md:10` khai `windows: required`, và diff thêm dòng chứa `sys.platform` (`ops/lease_publish_test.py:19874`) cùng `subprocess` (`ops/lease_publish_test.py:19877`). Dừng tại bước 2 ⇒ `windows: required`.
- **Nhãn điều phối:** `review_class: sensitive` (`_BANG_LOP` ở `ops/lease_publish.py:61-69` không liệt kê tệp test nên `_tinh_lop_tu_write_set` tại `ops/lease_publish.py:428-449` trả mặc định `sensitive`); `full_mutant_audit: required` (M9, chạm `ops/**/*.py`); `pham_vi_e`: không chạm E4, không chạm E5. Diff: 1 tệp, +44/−3 dòng (dưới ngưỡng 60 dòng dự kiến ở `wp1920-r2.md:54`).

### 2. Đối chiếu M1–M3 và A1–A8
| Mục | Đối chiếu mã / số đo | Kết luận |
|---|---|---|
| M1 | `ops/lease_publish_test.py:6465-6479`: nạp `_nap_launcher_thu_hoi()` trước `han = time.monotonic() + tran`, giữ `tran=1.0`; chỉ `== [] and time.monotonic() < han` mới trả `True`; `None`, `[7]`, `[]` về sau hạn đều không nhận. Không thiếu/thừa/lệch | Khớp |
| M2 | `ops/lease_publish_test.py:19859-19885`: `nhom-gia` 4 nhánh (`[]`, `[7]`, `None`, `[]` tốn 2,0s > 1,0s) với `nap` tốn 5,0s giả và `create=True`; `nhom-that` chỉ chạy Linux, dùng `waitid(WEXITED \| WNOWAIT)` + đối chứng `killpg(p.pid, 0)`, `finally` gửi `killpg(9)` trước `p.wait()` | Khớp |
| M3 | `t139` (`ops/lease_publish_test.py:7375-7378,7420-7422`) dùng `n_nhom = int(hasattr(os, "killpg"))`, đích `t260`, tiền tố `S8 nhóm tiến trình cat-file im lặng còn hậu duệ sống`, mẫu số `106 + n_nhom`, giết `103 + n_nhom`, sống 3. `t308` (`:19527`) chắn `hasattr(os, "killpg")`, tiền tố `loi-thu-hoi: child im lặng` khớp `:19498` (loại `missing` `:19476`) | Khớp |
| A1 | Executor khai 50/50 tuần tự, 15/15 song song xanh; nền `t131`/`t260`/`t308`/`t309` đỏ (chưa tự đo lại) | Chưa tự kiểm |
| A2 | Rà mã xác nhận cả 4 đột biến M1 (và cả dời nạp launcher sau `han`) đều chết ở `nhom-gia`; nếu bỏ `nhom-gia`, đột biến bỏ hỏi và luôn `True` chết ở `nhom-that`. Executor khai khớp | Khớp tĩnh; số đo là lời khai |
| A3 | Rà mã xác nhận `S8-chi-giet-cha` chết đúng tiền tố tại `_do_doc_im_lang` (`:6509`), `chi-giet-cha` chết đúng tiền tố tại `_kiem_wp1846_batch` (`:19498`), cả hai có `finally` thu hồi nhóm (`:6511-6520`, `:19507-19510`). Executor khai không rò `sleep 30` | Khớp tĩnh; số đo là lời khai |
| A4 | Công thức khớp POSIX 107/104/3, Windows 106/103/3. Trong container executor khai 106/100 → 107/101 (+1 giết, cùng 3 sống và 3 tín dụng giả TLS) | Khớp tĩnh; vế xanh POSIX chờ CI |
| A5 | Đang chạy (chưa có kết quả) | Còn thiếu |
| A6 | Executor khai sạch; rà tĩnh không thấy biến/import thừa theo `--select F`, không đổi tệp ngoài `write_set` | Còn thiếu kiểm bằng lệnh |
| A7 | Chưa chạy (Windows `required`) | Còn thiếu |
| A8 | Chưa chạy (`gate-ops` và `ci-dot-bien-du.yml` đúng SHA PR) | Còn thiếu |

### 3. Finding mã và P3 đặc tả mang sang
- **Finding trong diff mã `c7ba0c5e7630b658828717630045f1e996e1fb12`:** không có (0 P0/P1/P2/P3).
- **P3 mang từ `VERDICT-dac_ta-2.md` — F05 (`sieu-du-lieu-dac-ta-va-luat-loai-tru-chua-chinh-xac`):** vẫn **mở** ở đặc tả đã đóng băng (`wp1920-r2.md:72` dòng E3 thiếu ba trường `ADR-0067`; `:78` ghi giờ gần đúng `13:2xZ`; `:71` không nhắc lại "duyệt băm đặc tả" ở `:8`). Chỉ là chữ trong đặc tả, ngoài diff mã, **không quy cho mã**; cần chủ kho miễn neo băm đặc tả hoặc đóng qua revision đặc tả mới (`ADR-0060` M1). Đồng thời `wp1920-r2.md:8` ghi băm đặc tả vẫn chờ chủ kho duyệt (`ADR-0067` QĐ2).

### 4. Kiểm `t313` và rà theo lớp
- **Có thể xanh mà không đo gì?** Không: `nhom-gia` phủ đủ 4 kết quả + kiểm nạp launcher trước `han`; `nhom-that` có đối chứng dương `os.killpg(p.pid, 0)` nên không thể xanh khi thiếu zombie hay khi bỏ sót `sleep 30`. *(Lưu ý nhỏ không tạo finding: `ton=2.0` kiểm sau hạn chứ chưa sát biên `gio[0] == han`; chưa có nhánh giả riêng cho `ProcessLookupError` hoặc đổi trạng thái `[7] → []` qua nhiều nhịp — được phủ gián tiếp ở `nhom-that` sau `killpg(9)` và `t260`/`t308`.)*
- **BẢNG LỚP** (gồm cả lớp sạch; `F05` là mục đặc tả, không đưa vào `bang_lop` JSON của lượt `ma/1`):

| `class_slug` | Finding | Trạng thái | Bằng chứng chính |
|---|---|---|---|
| `phep-do-nhom-tien-trinh-dua-thu-hoi-hau-due-va-da-nen` | — | sạch | `:6465-6479` chỉ nhận `[]` trước hạn; `None` không là đã chết; macOS/POSIX khác giữ hành vi cũ (`wp1920-r2.md:61-63`) |
| `ngan-sach-han-va-nap-launcher-trong-vong-cho` | — | sạch | `_nap_launcher_thu_hoi()` chạy trước `han` (`:6471-6472`); `t313` gán 5,0s giả > `tran=1.0` |
| `dong-ho-gia-va-pham-vi-va-toan-cuc-t313` | — | sạch | `time` nạp cấp module (`:25`); `mock.patch.multiple(time, ...)` chỉ bọc lệnh gọi đồng bộ `_nhom_posix_da_chet(7)` khi cả launcher và `killpg` đều đã giả, tự khôi phục khi thoát `with`; luồng tail `t125` (`:5927-5947`) không gọi `time.sleep` sau `dung.set()` |
| `tuong-thich-windows-create-true-va-phan-loai-m3` | — | sạch | `create=True` tự xoá `os.killpg` khi thoát `with`; `:19874` trả sớm ngoài Linux không dùng `BoQuaNen`/`skip`; khớp A7 và M3(a) |
| `dua-thu-hoi-pid-pgid-va-don-dep-finally` | — | sạch | `waitid(WEXITED \| WNOWAIT)` (`:19879`) giữ PID/PGID không tái dùng; `finally` (`:19885`) gọi `killpg(9)` trước `p.wait()` |
| `bo-sot-hau-due-song-o-ham-do-va-launcher` | — | sạch | `.claude/dev/launcher.py:573-608` bỏ `Z`, so `int(sau[2]) == pgid`; `sleep 30 & exit 0` giữ nguyên `pgrp`; giới hạn `launcher.py` đã khai ngoài phạm vi (`wp1920-r2.md:61-62`) |
| `bien-nhat-quan-dot-bien-va-mau-so-t139` | — | sạch | `ops/lease_publish.py:2102` khớp chuỗi neo; `t139` 107/104/3 (POSIX) và 106/103/3 (Windows); `t308` khớp `:19498` |
| `nhieu-mock-popen-va-caller-nhom-tien-trinh` | — | sạch | Các chỗ gọi đã đọc (`:6509`, `:15800`, `:19457`, `:19872,19880,19882`); `_do_doc_im_lang` gọi ngoài mock `Popen`, `_kiem_wp1846_batch` lọc `"cat-file"`/`"--batch"` |
| `phan-loai-windows-review-class-m9-va-pham-vi-e` | — | sạch | `windows: required`, `sensitive`, M9 `required`, không chạm E4/E5, +44/−3 dòng |
| `sieu-du-lieu-dac-ta-va-luat-loai-tru-chua-chinh-xac` | F05 (đặc tả) | mở ở đặc tả | Ngoài diff mã, không quy cho commit; chờ miễn/đóng neo băm đặc tả |

### 5. Phần không kiểm được và phép đo còn thiếu
- Không có lệnh/tìm kiếm toàn tệp/mạng nên chưa kiểm độc lập: các đoạn chưa đọc của `ops/lease_publish_test.py` (801–5659, 6671–7249, 7436–15199, 16600–19199) để quét toàn bộ nơi gọi `_nhom_posix_da_chet`, nơi ghim `len(CA)` hay quét mã tệp test; tính duy nhất (`count == 1`) của `getattr(os, "killpg")(p.pid, 9)` trên toàn bộ `ops/lease_publish.py` (chỉ đọc `:1-120`, `:340-460`, `:2080-2135`); tệp gốc `docs/adr/0068-*.md` và `0067-*.md` (chỉ đối chiếu qua `docs/PROTOCOL_DA_PHIEN.md`, `docs/THE_VONG_VA_REVIEW.md`, `docs/adr/0060-dieu-kien-merge-va-moc-ready.md`).
- Chưa đo hành vi `/bin/sh` ngoài `dash` (liệu `sleep 30` cuối script của `_tao_git_im_lang`/`_git_tra_loi_roi` có bị tối ưu `exec`) và macOS.
- Phép đo còn thiếu/chưa kiểm lại: A1–A4, A6 (mới là lời khai executor), A5 (đang chạy), A7 (Windows, chưa chạy) và A8 (`gate-ops`, `ci-dot-bien-du.yml`, chưa chạy). Chưa đủ điều kiện merge cho tới khi A5–A8 đạt và xử lý xong F05/duyệt băm đặc tả.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1920",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "c7ba0c5e7630b658828717630045f1e996e1fb12",
  "luc": "2026-12-26T01:47:19Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout của lượt ma/1",
  "ket_luan": "approve",
  "findings": [],
  "bang_lop": [],
  "doi_chieu": []
}
```

KET_LUAN: approve

Reviewed spec: b2754eaa5f64de7b6ae430ac7330b082f40cf7eefa427d8789beeef49215c97e

### Đã đọc
- Đặc tả [wp1920-r1.md](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/ops/specs/wp1920-r1.md) (trọn 77 dòng) và bản nháp [ban-nhap-wp1920.patch](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/goi/ban-nhap-wp1920.patch) (87 dòng; chỉ dùng kiểm tính thi công).
- Mã nền: toàn bộ [lease_publish.py](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/ops/lease_publish.py) (3.876 dòng); `.claude/dev/` [launcher.py](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/.claude/dev/launcher.py) (dòng 1–800, gồm `_thanh_vien_nhom` tại 552–608 và `_cho_cay_chet_truoc_bam`); các vùng liên quan trong [lease_publish_test.py](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/ops/lease_publish_test.py) (`_nap_launcher_thu_hoi`, `_do_doc_im_lang`, `_nhom_posix_da_chet`, `t125`, `t131`, `t139`, `t192`, `t220`, `t260`, `_dot_bien_wp1846`, `_kiem_wp1846_batch`, `t308`, `t309`, `_AMB_DOT_BIEN`, `_U8_DOT_BIEN`, `main`) và [chay_lease_publish_test.sh](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/ops/chay_lease_publish_test.sh).
- Luật: [THE_VONG_VA_REVIEW.md](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/docs/THE_VONG_VA_REVIEW.md), [PROTOCOL_DA_PHIEN.md](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/docs/PROTOCOL_DA_PHIEN.md) (trọn tệp), [SKILL.md](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/.claude/skills/soan-spec/SKILL.md) (L1–L7), [CLAUDE.md](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/CLAUDE.md) và các ADR [0053](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md), [0055](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/docs/adr/0055-tran-loi-goi-codex-len-muoi.md), [0060](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/docs/adr/0060-dieu-kien-merge-va-moc-ready.md), [0067](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md), [0069](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/docs/adr/0069-dung-som-vong-va.md).

### Đánh giá tiêu chí A1–A8
| # | Phân biệt ĐẠT/ĐỎ bằng máy | Xanh giả | Đỏ vô can | Kết luận |
|---|---|---|---|---|
| A1 | Có (`--chi-ca=` × 10 lượt) | Không (phần `t313` thật giữ zombie bằng `waitid(WNOWAIT)`) | Có: nạp lạnh `launcher.py` ăn vào hạn `0.3s` của `t313` (F02); thiếu nêu thứ làm `t131`/`t313` đỏ (F04) | Sửa F02, F04 |
| A2 | Có (ba đột biến M1) | Không với 3 đột biến nêu; nhưng `nhom-gia` bỏ qua đối số `pid`, chỉ `nhom-that` bắt truyền sai `pid` | Có: nạp lạnh `launcher.py` trong `t313` (F02) | Sửa F02 |
| A3 | Khá rõ (`t308` + `t139` + dò `sleep 30`) | Tiền tố `loi-thu-hoi` khớp cả chốt `missing` (`:19468`) lẫn `child im lặng`/`EOF` (`:19493`) (F04); trên container `t139` dừng ở `:7408` trước `:7409`, nhưng `GIET` 100→101 (cùng 3 lỗi TLS) chỉ tăng ở nhánh `thuc == "GIET"` (`:7403`) | Dò `sleep 30` không lọc theo phiên/nhóm có thể đỏ vì tiến trình ngoài (F04) | Sửa F04 |
| A4 | Có (107/106, sống 3) | Không (đã đếm tay base `t139`: 38 A0 + 46 `amb-m*` + 22 `u8-m*` = 106, 103 giết / 3 sống) | Đã ghi rõ trên container đo số giết +1; CI đo vế xanh | Đạt |
| A5 | Có (base và ứng viên dựng 1 lệnh qua `chay_lease_publish_test.sh`) | Không | `t125` chạy 2 suite song song làm khuếch đại nguy cơ đỏ oan `troi < 0.3` của `t313` (F02) | Sửa F02 |
| A6 | Có | Không | Thiếu đường dẫn `ruff`; `git diff --name-only` so `base_sha` `c404dd5c` sẽ đỏ nếu nhánh thi công mang theo `ops/specs/wp1920-r1.md` (F04) | Sửa F04 |
| A7 | **Lỗi** | Nếu chỉ chạy 6 ca mà khai đạt M3(a) | `t313` chưa có trên base ⇒ `--chi-ca=t313_` trả `rc=3` (F03) | **Sửa F03 (P2)** |
| A8 | Có (`gate-ops`, `ci-dot-bien-du.yml` đúng SHA PR) | Không (lưu ý `ci.yml` chưa đọc) | Không rõ từ mã đã đọc | Đạt (chưa kiểm workflow) |

### Phân loại Windows (ADR-0060 M3 đúng thứ tự) và nhãn điều phối
1. Bước 1 (làn lưu trữ M8 chỉ `ops/reviews/**`, `ops/land/**`): **không khớp** (`write_set` = `ops/lease_publish_test.py`).
2. Bước 2 (`required`): **khớp ngay tại đây** — đặc tả khai `windows: required`, và dòng thêm trong `t313` ở bản nháp chứa `subprocess` và `sys.platform` trong tệp `.py`. Dừng ở bước 2.

Chốt nhãn: `windows: required` · `review_class: sensitive` (`_tinh_lop_tu_write_set` rơi về mặc định `sensitive` cho `ops/lease_publish_test.py`) · `full_mutant_audit: required` (M9, chạm `ops/**/*.py`) · `pham_vi_e`: **không chạm E4, không chạm E5**.

### Findings

**F01 · P2 · `phep-do-nhom-tien-trinh-dua-thu-hoi-hau-due-va-da-nen`**
- Chỗ trong đặc tả: [wp1920-r1.md](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/ops/specs/wp1920-r1.md) §1, §3 M1, §5, §8.
- Cơ chế hỏng: Đặc tả coi `_thanh_vien_nhom(pgid) == []` là *"chứng minh được nhóm không còn tiến trình nào ngoài zombie"*. Mã nền `.claude/dev/` [launcher.py:573–608](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/.claude/dev/launcher.py#L573-L608) có ba lỗ hợp đồng (nợ sẵn, `launcher.py` ngoài `write_set`): (1) dòng 586–587 `except (OSError, ValueError, IndexError): continue` nuốt cả `PermissionError`/`EIO`/lỗi định dạng thành "đã chết", có thể trả `[]` khi tiến trình sống không đọc được `stat`; (2) `Path("/proc").iterdir()` (dòng 573) chỉ chụp PID một lần, nếu tiến trình A kịp `fork` con B rồi thoát thành `Z` trước khi vòng lặp đọc `/proc/A/stat`, hàm trả `[]` dù B còn sống; (3) nền POSIX khác Linux/Darwin trả `None` (dòng 608) nên M1 luôn chờ đủ 1,0s rồi trả `False` với nhóm chỉ còn zombie; còn Darwin chạy `ps` với `timeout=15` (dòng 591–592), không đặt `encoding=`, và dưới `t308` (`duong_windows=True`) chạy trong lúc `select.select` bị patch thành `cam` (chưa đo, *suy luận*: an toàn nếu `select.poll` có mặt). Khả năng nổ lỗi (1)–(2) trong chính lượt `wp1920` (cùng UID, `sleep 30` không `fork` thêm) là *suy luận*. Các trạng thái khác `Z` trên Linux (`R/S/D/T/t/W/I/X`) và không mở đầu bằng `Z` trên Darwin đều fail-closed.
- Cách vá cả lớp: Thu hẹp phát biểu ở §1/M1 (chỉ khẳng định không còn thành viên khác `Z` quan sát được ở lần quét cùng UID), khai rõ ba giới hạn trên ở §5/§8 (mở việc kế nhiệm riêng cho `launcher.py:586` nếu cần phân biệt `FileNotFoundError`/`ProcessLookupError` với `PermissionError`).

**F02 · P2 · `ngan-sach-han-va-nap-launcher-trong-vong-cho`**
- Chỗ trong đặc tả: [wp1920-r1.md](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/ops/specs/wp1920-r1.md) §3 M1–M2, §4 A1–A2 (bản nháp [ban-nhap-wp1920.patch](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/goi/ban-nhap-wp1920.patch) hunk 1 và 4).
- Cơ chế hỏng: `_nap_launcher_thu_hoi()` ([lease_publish_test.py](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/ops/lease_publish_test.py)) không cache, mỗi lần gọi lại biên dịch và `exec_module` toàn bộ 7.450 dòng `launcher.py`. Bản nháp gọi nó *bên trong* hạn `han = time.monotonic() + tran` và kiểm `== []` *trước* `time.monotonic() >= han` (ngược với `_cho_cay_chet_truoc_bam` ở [launcher.py](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/.claude/dev/launcher.py)). Ở `t313` (`tran=0.3`, kiểm `troi < 0.3`), lượt nạp lạnh (`--chi-ca=t313_`) hoặc chạy song song hai suite trong `t125` có thể đỏ oan vì nạp mô-đun ăn hết `0.3s`; đồng thời hàm có thể trả `True` sau khi đã vượt hạn (đặc biệt trên Darwin với `ps timeout=15`).
- Cách vá cả lớp: Bổ sung vào M1: kiểm `time.monotonic() < han` sau khi `_thanh_vien_nhom` trả `[]` (chưa đạt hạn mới trả `True`). Bổ sung vào M2: hâm nóng `_nap_launcher_thu_hoi()` trước `t0` trong `t313` (hoặc cache *bên trong* `_nap_launcher_thu_hoi`, không bỏ qua tên hàm này kẻo phá `mock.patch.dict` ở `t313` và `t220`).

**F03 · P2 · `tieu-chi-windows-m3-khong-hop-le-tren-base`**
- Chỗ trong đặc tả: [wp1920-r1.md](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/ops/specs/wp1920-r1.md) §4 A7.
- Cơ chế hỏng: Hai chỗ trái luật hoặc không chạy được khi thi hành nguyên văn: (1) `t313` chưa tồn tại trên `base` `c404dd5c`; gọi `--chi-ca=t313_` trên base kích hoạt nhánh `chon-ca SAI` trả `rc=3` trong `main()` của [lease_publish_test.py](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/ops/lease_publish_test.py), vi phạm điều kiện không lỗi setup của M3(a); (2) [0060-dieu-kien-merge-va-moc-ready.md](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/docs/adr/0060-dieu-kien-merge-va-moc-ready.md) M3(a) đòi *"mỗi lượt chạy trọn tập test bắt buộc"*, trong khi A7 chỉ nêu 6 ca (bỏ `t125`, `t154`, `t193`, `t220` — riêng `t220` dùng chung `_nap_launcher_thu_hoi`) và chưa nêu rõ vì sao tập ấy thay trọn suite, cũng chưa nêu rõ phần thật của `t313` chỉ chạy trên Linux nên `QUA` trên Windows không chứng minh phát hiện zombie.
- Cách vá cả lớp: Sửa A7 tách rõ tập chạy trên `base` (không đòi `t313` trên base) và chọn một trong hai: chạy trọn `ops/lease_publish_test.py` trên Windows đúng M3(a), hoặc khai tường minh phạm vi thu hẹp và xin đường miễn/ghi nhận phù hợp ADR-0060; kèm ghi rõ phần thật của `t313` chỉ đo trên Linux.

**F04 · P3 · `neo-tieu-chi-dot-bien-va-lenh-do-con-mo-ho`**
- Chỗ trong đặc tả: §3 M3, §4 A1, A3, A6.
- Cơ chế hỏng: (a) Tiền tố `loi-thu-hoi` trong `t308` khớp cả `missing` ([lease_publish_test.py:19468](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1920/ops/lease_publish_test.py#L19468)) lẫn `child im lặng`/`EOF` (`:19493`); nên siết thành `loi-thu-hoi: child im lặng`. (b) A3 không nêu lệnh/phạm vi dò `sleep 30` (dễ đỏ vì tiến trình ngoài suite); ngoài ra `_git_tra_loi_roi` (`:19412`) không tự chốt `bool(chau0)` như `t260` (trên shell tối ưu `exec` lệnh cuối có thể khiến `p.kill()` giết luôn `sleep 30` — *suy luận*). (c) A1 bỏ trống thứ làm `t131`/`t313` đỏ. (d) A6 thiếu đường dẫn `ops/lease_publish_test.py` sau `ruff check --select F`, và `git diff --name-only` so `base_sha` `c404dd5c` cần nói rõ nhánh thi công rẽ từ `c404dd5c` (không mang `ops/specs/wp1920-r1.md` như `999826e2`).
- Cách vá cả lớp: Siết tiền tố, neo phạm vi dò `sleep 30`, ghi đủ đường dẫn lệnh A6 và gốc nhánh thi công.

**F05 · P3 · `sieu-du-lieu-dac-ta-va-luat-loai-tru-chua-chinh-xac`**
- Chỗ trong đặc tả: đầu tệp (`nguon_cap_viec`, `windows`), §3 M2, §5, §7, §8.
- Cơ chế hỏng: (a) Dòng `windows: required` chỉ nêu `subprocess`, thiếu `sys.platform` (cũng thêm trong `t313`, không đổi kết luận M3). (b) M2 không nhắc `create=True` khi mock `os.killpg` trên Windows (bản nháp có). (c) §8 `t139 giết 100 → 101` thiếu giờ đo. (d) §7 `luat_dung` dẫn chung ADR-0067 thay vì liệt kê ngắn trường bắt buộc mang theo của E2/E3. (e) `nguon_cap_viec` chép lời chủ kho không kèm URL comment bền hay `plan_hash` Mission đã duyệt — theo ADR-0067 QĐ2, đặc tả này phải chờ chủ kho duyệt băm. (f) §5 gán việc sửa phần suy từ chữ của `t131` cho wp1833 (PR #1836); mã nền hiện chỉ xác nhận kiểm việc giết không còn suy từ chữ (`_do_doc_im_lang:6505,6509` dùng `poll()` và `_nhom_posix_da_chet`), còn docstring `t131:6529–6533` ghi packet `#676` dời kiểm trước-spawn sang `t192`.
- Cách vá cả lớp: Đồng bộ lý do M3, ghi giờ đo ở §8, nêu đầu vào E2/E3, dẫn URL nguồn giao việc (hoặc xác nhận chờ chủ kho duyệt băm) và sửa/kiểm lại chú dẫn PR #1836.

### BẢNG LỚP
| `class_slug` | Findings | Trạng thái | Mức cao nhất | Nguồn |
|---|---|---|---|---|
| `phep-do-nhom-tien-trinh-dua-thu-hoi-hau-due-va-da-nen` | F01 | mở | P2 | §1, M1, §5, §8; `launcher.py:573–608` |
| `ngan-sach-han-va-nap-launcher-trong-vong-cho` | F02 | mở | P2 | M1–M2, A1–A2; `ban-nhap-wp1920.patch` |
| `tieu-chi-windows-m3-khong-hop-le-tren-base` | F03 | mở | P2 | A7; ADR-0060 M3(a) |
| `neo-tieu-chi-dot-bien-va-lenh-do-con-mo-ho` | F04 | mở | P3 | M3, A1, A3, A6 |
| `sieu-du-lieu-dac-ta-va-luat-loai-tru-chua-chinh-xac` | F05 | mở | P3 | đầu tệp, M2, §5, §7, §8 |
| `bien-nhat-quan-dot-bien-va-mau-so-t139` | — | sạch | — | `getattr(os, "killpg")(p.pid, 9)` duy nhất tại `lease_publish.py:2102`; `t260` chết đúng tiền tố `:6509`; tương đương Windows; mẫu số 106→107/106 đúng |
| `nhieu-mock-popen-khi-nap-va-goi-launcher` | — | sạch | — | `_do_doc_im_lang:6501–6509` và `t260` gọi ngoài mock `Popen`; `_kiem_wp1846_batch:19451` lọc `"cat-file" in a[0] and "--batch" in a[0]` nên `ps` Darwin không làm nhiễu `mo` |
| `phan-loai-review-class-m9-pham-vi-e-va-luat-dung-l7` | — | sạch | — | `sensitive`, M9 `required`, `pham_vi_e`, `tran_dung_som: ADR-0069`, L1/L2/L4/L7 và trần ADR-0053 (+40/−4 nháp) khớp |
| `tinh-xac-dinh-t313-tren-linux-va-windows` | — | sạch | — | `waitid(WNOWAIT)` giữ zombie tất định không phụ thuộc PID 1, `finally` dọn sạch; `create=True` tự gỡ trên Windows; `t131` đã kiểm giết bằng `poll()` + hàm đo nhóm |

### Phần không kiểm được
- Không chạy lệnh/mạng nên chưa kiểm: OID land của ADR-0053/ADR-0055 trên `origin/master`, lịch sử git (#1832, wp1833/PR #1836, tên slug cũ trong biên nhận wp1832/wp1833), và grep toàn repo cho mọi caller khác của `_nhom_posix_da_chet`.
- Chưa đọc tệp gốc của ADR-0057, 0058, 0059, 0068 (chỉ đọc phần tóm trong `PROTOCOL_DA_PHIEN.md` và `THE_VONG_VA_REVIEW.md`), dòng 801–7450 của `launcher.py` (không xác minh được liệu có tác dụng phụ mức module khi nạp), `.github/workflows/ci.yml` và `ci-dot-bien-du.yml`.
- Không chạy thử ứng viên (chưa có mã), nên số đo của người soạn trong container (`t139` 100→101, A1–A3), Windows, Darwin và hành vi `/bin/sh` ngoài `dash` chưa được đo.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1920",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "b2754eaa5f64de7b6ae430ac7330b082f40cf7eefa427d8789beeef49215c97e",
  "luc": "2026-12-25T13:09:44Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout của lượt dac_ta/1",
  "ket_luan": "changes_requested",
  "findings": [
    {"id": "F01", "class_slug": "phep-do-nhom-tien-trinh-dua-thu-hoi-hau-due-va-da-nen", "muc": "P2"},
    {"id": "F02", "class_slug": "ngan-sach-han-va-nap-launcher-trong-vong-cho", "muc": "P2"},
    {"id": "F03", "class_slug": "tieu-chi-windows-m3-khong-hop-le-tren-base", "muc": "P2"},
    {"id": "F04", "class_slug": "neo-tieu-chi-dot-bien-va-lenh-do-con-mo-ho", "muc": "P3"},
    {"id": "F05", "class_slug": "sieu-du-lieu-dac-ta-va-luat-loai-tru-chua-chinh-xac", "muc": "P3"}
  ],
  "bang_lop": [
    {"class_slug": "phep-do-nhom-tien-trinh-dua-thu-hoi-hau-due-va-da-nen", "finding_ids": ["F01"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "ngan-sach-han-va-nap-launcher-trong-vong-cho", "finding_ids": ["F02"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "tieu-chi-windows-m3-khong-hop-le-tren-base", "finding_ids": ["F03"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "neo-tieu-chi-dot-bien-va-lenh-do-con-mo-ho", "finding_ids": ["F04"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "sieu-du-lieu-dac-ta-va-luat-loai-tru-chua-chinh-xac", "finding_ids": ["F05"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"}
  ],
  "doi_chieu": []
}
```

KET_LUAN: changes_requested

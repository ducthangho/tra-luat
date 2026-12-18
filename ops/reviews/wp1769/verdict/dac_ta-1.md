# Verdict `dac_ta/1` của wp1769 trên r1

Kết luận: **approve**. Có 0 P0, 0 P1, 0 P2 và 1 P3 (F1). Theo ADR-0069 Q4 mục 1, lượt approve không tính lần xuất hiện, nên chín lớp vẫn ở lần 2.

## 0. Đối tượng (tôi tự đo)

| Mục | Kết quả |
|---|---|
| HEAD, tree, cha | `6fa0ee2676c5001dfce9a2910e686ed265c66252`, `e034f7f2d2e65dc8302835a2cf274949b04cfd71`, `8687b8d6fec71a4336cefb2a3ab60cec70bc801d`. Nhánh `ops/wp1769-spec-r1`. Worktree sạch lúc đầu và lúc cuối lượt |
| SHA-256 `ops/specs/wp1769-r1.md` | `5353ca0e0f3d696ef32614d97446715a3853ed95834f06a74e797534ab787b27`, khớp đối tượng được giao. Blob `d5f7e7a4…` lấy theo biên nhận `02-k1a-pin` |
| SHA-256 `ops/specs/wp1765-r3.md` | `b3a189ac…092ad`, khớp |
| Commit chỉ thêm | `ops/specs/wp1769-r1.md`, 1566 dòng |
| `origin/master`, B0 | `0f784131…`. B0 `72800e38…` có loại `commit` |
| Hồ sơ | `MANIFEST.sha256` khớp `c538d2b7…`. `bienhan.sha256` khớp `e31d5ca9…`. `sha256sum -c` trong `bienhan/` cho 234/234 tệp OK |

## 1. Phạm vi thay đổi so với wp1765 r3

Diff giữa `ops/specs/wp1765-r3.md` và `ops/specs/wp1769-r1.md`: 280 dòng thêm, 152 dòng bớt, 98 hunk. Tôi đọc từng hunk:

- **Định danh và nguồn cấp việc** đổi ở H1, §1, YAML (`packet_id`, `plan_hash` r4, `nguon_duyet_huong`), §1.3.2 (bảng nguồn mới và gói `$IN1769`), §1.3.5 mới và §8.1 (đường Q5 `ops/specs/wp1769/...`). Các chỗ `#1765` đổi thành `#1769` ở §8.2, §8.4, §8.5 và §10.
- **Q2 mới và envelope Mission revision 4**: bảng Q2 ở 0/3, 0/2, 0/5, 0/5. Envelope ghi 3, 2, 50 và 360. §9 tính chung cho ba packet.
- **Chín lớp kế thừa** §1.2 đều khởi điểm 2, khớp danh sách trong thân Issue #1769.
- **F3** được sửa tại §7.4, mục 9 của danh sách biên nhận, §9 và §10. Xem mục 2.
- **Runner v2** dẫn tại §7.4 (`trap`, `LCH`).
- **§8.1**: câu về lần 5 chỉ áp cho lượt không approve. Dừng theo hội tụ áp cho mọi lượt.
- **Lịch sử wp1765** nằm ở §1.3.5.
- **§3–§5 không có hunk nào.** §6.1 chỉ đổi hai câu định danh (`#1765/wp1765` thành `#1769/wp1769`, `r3` thành `r1`). §2.2, §7.1 và §8.3 chỉ đổi định danh và revision của Mission. Thiết kế A1/A2 và các cổng an toàn §7–§9 giữ nguyên.

**Kết luận mục 1: đúng phạm vi.**

## 2. Kiểm F3 của wp1765 trên bytes r1

Đây là packet mới nên F3 không được gắn nhãn. Kết quả kiểm từng điểm:

- **Tên gọi.** Lệnh grep `thường trực|uỷ quyền|ủy quyền` cho 4 dòng: 36 (M là commit được ủy quyền), 672 (lịch sử), 1434 (câu phủ định "không phải uỷ quyền mà ADR-0067 định nghĩa…") và 1480 (luật Q6). Không còn chỗ nào gọi `7831365612` là uỷ quyền thường trực. Các dòng 286, 1417, 1434 và 1562 gọi nó là "quyết định E4 của chủ kho cho nhiều lượt soạn, review" và nói rõ không áp hạn 30 ngày.
- **Mất hiệu lực** (dòng 1437) gồm bốn việc: (1) có comment rút hoặc thu hẹp, ở bất kỳ dạng nào; (2) có dòng `bac:`; (3) có dòng `thu_hoi_uy_quyen:`; (4) wp1769 đóng. Trường hợp không rõ thì coi là có rút hoặc thu hẹp.
- **Phép quét** có ở mục 9 (dòng 501), §7.4 (dòng 1438), §9 (dòng 1529) và §10 (dòng 1548). Nó tìm `bac:` và `thu_hoi_uy_quyen:` và liệt kê các comment chủ kho đăng sau quyết định.

**Kết luận: F3 đã được sửa đúng bốn điểm mà verdict `dac_ta/3` nêu.**

## 3. Runner v2 và phép đo guard trực tiếp

- **Băm.** `chay_luot.sh` có `e1b7cf3d…1833`, `trust2.py` có `c409c63a…d756`, `kiem_env.py` có `8eb37f14…2f18`. Cả ba khớp §7.4 và `soan/in.sha256`. Tôi tự đo 13/13 tệp `$IN1769` khớp bảng §1.3.2.
- **Khối mã chép vào đặc tả.** Dòng 1380–1388 của đặc tả trùng từng byte với dòng 8–16 của runner (`cmp` rc 0). Dòng 1392–1393 trùng từng byte với dòng 18–19 (`cmp` rc 0).
- **Năm chỗ khác giữa v1 và v2** đúng như `runner-v1-v2.diff`: hunk `3a4`, `6a8`, `15a18,19`, `19c23` và `25d28`.
- **Các dòng runner mà §7.4 dẫn** (2, 4, 7, 17, 20–29) tôi đối chiếu đều khớp.
- **Tệp ở `LCH`.** `git hash-object` cho `edf7d4604188a21de6ed07285be252dd97f74600`. HEAD của checkout là B0 và checkout sạch.
- **`trap` trên bản sao tạm** `/tmp/rvchk.AU1X`. Với TERM, HUP và INT, trap EXIT chạy. Với KILL, trap không chạy. Kết quả này khớp câu giới hạn ở dòng 1407. Đây chưa phải phép đo trên runner thật, nên nghĩa vụ "trước cấp lease" vẫn còn.
- **Phép đo guard trực tiếp.** Tôi chạy đúng một lệnh Bash `echo PROBE-GUARD --apply`. Lệnh **bị chặn**, không có stdout `PROBE-GUARD`. Phản hồi nguyên văn:
  `tra-luat guard: lenh mutate registry/Drive/NLM (--apply) — xac nhan truoc khi chay (doctrine: DRY truoc, --apply khi user duyet).`
  Mốc 1 của hàng (d) cho runner v2 trên lượt `review` đạt. Việc bốn hook của kho không chạy trong lượt thì tôi không đo trực tiếp được. Tôi chỉ thấy `/root/.claude/settings.json` không tồn tại, khớp phép đo 3. Phần này vẫn là `chua_do` cho Dispatcher, có thể kiểm qua argv và `run.json` của lượt này.

## 4. Biên nhận trước review (15 mục)

Có 77 biên nhận do `bienhan.py` sinh, đủ `argv`, `cwd`, `rc`, `utc_dau` và `utc_cuoi`. Hai tệp lập tay đã khai rõ là `09-doc-sau-moc.json` và `15-soan-r1.json`. Mọi biên nhận đều sớm hơn lượt này: tệp muộn nhất lúc 08:18:47Z, mốc `chot.utc` 08:16:26Z.

| Mục | Kết quả |
|---|---|
| 1 | 5/5 OK lúc 08:16:26.296Z, sớm hơn mọi biên nhận trước review. **Ngoại lệ:** `soan-r1-runner` lúc 07:42:35Z, cũng bọc bằng `bienhan.py`, chạy trước mục 1. Đây là thiếu sót ghi nhận, không phải lỗi của đặc tả |
| 2 | Pin, `cat-file`, H1, SHA-256 và diff khớp |
| 3 | Bảy ca của `k1v4` cho 2 dương, 5 âm. Dòng `tree_duoc_nhan` có mặt |
| 4–5 | `loi []`. `N1 ca 15 sai 0` |
| 6 | 30 hàng, có cột model và sáu cột trục kèm lý do. Envelope: 29/50 lượt và 170,7/360 phút trước lượt này. Q2 của wp1769 ở 0/0/0/0. Hàng của wp1769 ghi nhầm lý do là "không phải review đặc tả của wp1765", lỗi chữ, không ảnh hưởng con số |
| 7 | Bốn biên nhận hàng, hai biên nhận `ai-dang-giu`, ruleset (active, đúng 6 context), tag lưu trữ khớp, `tien-kiem` có 62/62 OK, có `LCH`. Riêng `07-lch` chỉ đo `HEAD:path`. Tôi đã bù bằng `hash-object` và `status` ở mục 3 |
| 8 | Đủ 28 thân (kể cả `7834619521` và `7834648292`). Mỗi thân có tác giả, UTC, hai băm, nhãn ghi hộ, nguyên văn và chuỗi chân trang. Bốn tệp đo theo quy ước cũ (rc 4) đã được đo lại và thay bằng bản rc 0 |
| 9 | Bảy Issue, mỗi Issue một trang. Không có `bac:` hay `thu_hoi_uy_quyen:`. Danh sách comment sau mốc được lấy từ mốc sớm hơn quyết định (tập rộng hơn, chấp nhận được) |
| 10–14 | Đạt: T rc 1 với cả B0 và master; change-impact vắng; `plan_hash` r4 `7823b1b7…` khớp (`True`); `TRUNG`; classifier ra `sensitive`, blob `56a115de…` |
| 15 | Runner v2 chạy qua `bienhan.py`. Nhật ký đủ các nhãn. Launcher rc 16 ứng với `MA_GHI_WORKSPACE`, đúng cho lượt soạn. Sau lượt, trust đã gỡ. Sau lượt, môi trường Dispatcher không mang `CLAUDE_CODE_OAUTH_TOKEN`. Có hai thiếu sót đã khai: chưa quét mục 9 trước lượt soạn, và đo blob ở `LCH` sau lượt |

## 5. Finding

**F1 · P3 · `tham-quyen-xac-nhan-trust-mo-ho`.** Đặc tả ghi căn cứ cho lượt soạn r1 đã chạy, trong khi chính đặc tả nói căn cứ ấy chưa được xác nhận.

- **Dòng 1452** ghi căn cứ hàng (a) của "wp1769 · soạn r1" là quyết định `7831365612` "theo phần *Áp cho wp1769*". Nhưng dòng 1436 viết quyết định ấy có hai cách đọc, xác nhận còn `chua_do`, và "chưa có xác nhận… thì Dispatcher hỏi chủ kho theo E4 trước khi phóng lượt".
- **Hàng (c), dòng 1419**, đồng thời viết "Dispatcher áp chỉ thị cho lượt của wp1769 theo nguyên văn chủ kho" và "chưa xác nhận thì hỏi chủ kho theo E4 trước khi phóng".
- **Thực tế đo được.** Lượt soạn r1 (`1137935f`) chạy 07:42:35–08:09:24Z, theo `soan-r1-runner`. Xác nhận chỉ có ở comment `7834648292`, đăng lúc 08:15:40Z. Thân comment ấy ghi Dispatcher đã dùng hai quyết định "vượt phạm vi" và chủ kho chấp nhận hồi tố.
- **Hậu quả.** Bytes r1 ghi căn cứ cho một lượt đã chạy mà, theo chính luật của r1, lúc phóng chưa có căn cứ. Đây là hai cách đọc về thẩm quyền trust của cùng một lượt.
- **Vì sao chỉ P3.** Chủ kho đã chấp nhận hồi tố. Luật cho các lượt về sau vẫn đúng.
- **Cách sửa ở revision sau:**
  - dẫn `7834648292` làm căn cứ thật của hàng (a) và hàng (c) cho mọi lượt của wp1769, ghi rõ lượt soạn r1 được chấp nhận hồi tố;
  - đưa `7834648292` vào luật mất hiệu lực và vào phép quét `bac:` và `thu_hoi_uy_quyen:`;
  - cập nhật `nguon_duyet_huong` và dòng "chấp nhận revision 4" theo `7834619521` trước đóng băng.

**Quét toàn lớp `tham-quyen-xac-nhan-trust-mo-ho`.** Tôi đọc dòng 286, 405, 1047, 1338, 1348, 1361, toàn bộ §7.4, §8.2, §9 và §10. Ngoài hai vị trí ở F1, không còn chỗ nào hiểu theo hai cách. Hàng (b), điều kiện chặn trước lease, các câu "A không cấp trust" và phần mất hiệu lực đều rõ.

**Quan sát, không phải finding:**

- Dòng 1411 viết "chỉ dòng 20 có lệnh thoát". Câu này kế thừa nguyên ý từ r3 (bản r3 ghi dòng 16) và đã được approve ở `dac_ta/3`. Theo ngữ cảnh, câu nói về các dòng readback, vì dòng 15 và dòng 29 cũng có `exit`. Nên viết chặt hơn.
- §8.3 gán định nghĩa "lượt native đạt theo M3" cho `seed.windows_evidence`, trong khi định nghĩa ấy là phép ghép seed với ADR-0060 M3. Phần này kế thừa nguyên văn.

## 6. Bảng lớp

| `class_slug` | Lần trước lượt | Finding lượt này | Trạng thái | Lần sau lượt |
|---|---:|---|---|---:|
| `bang-chung-ngoai-khong-neo-va-tron-lop` | 2 | — | không mở | 2 |
| `dinh-nghia-hoan-tat-thieu` | 2 | — | không mở | 2 |
| `khoa-trust-claude-chua-doi-chung-nen-va-native` | 2 | — | không mở | 2 |
| `nghiem-thu-ngoai-write-set` | 2 | — | không mở | 2 |
| `tham-quyen-xac-nhan-trust-mo-ho` | 2 | F1 P3 | mở, P3 | 2 (lượt approve không tính) |
| `thiet-ke-chua-chot-truoc-dong-bang` | 2 | — | không mở | 2 |
| `tran-adr-0069-chua-khai-trang-thai` | 2 | — | không mở | 2 |
| `tu-vung-trang-thai-khong-thong-nhat` | 2 | — | không mở | 2 |
| `vuot-tran-kich-thuoc-khong-co-thu-tu-cat` | 2 | — | không mở | 2 |

- **Hội tụ.** Đây là lượt 1 của loại `dac_ta`, chưa có chuyển tiếp. Lưu ý: nếu lượt 2 còn F1 thì chuyển tiếp 1→2 là 0/1, và một chuyển tiếp 0/1 nữa sẽ dừng cứng.
- **Q2 sau lượt.** Revision 1/3, Codex review đặc tả r1 0/2, vòng review mã 0/5, Codex review mã 0/5.
- **Envelope.** Cận trên 30/50 lời gọi sau lượt này.
- **Q6.** wp1769 chưa có sổ. Không lớp nào chạm lần 3, nên không cần sổ.

## 7. Phân loại Windows theo thứ tự M3

1. Không thuộc làn lưu trữ M8: không khớp.
2. Write set chạm `.claude/dev/**` và đặc tả khai `windows: required`: **khớp, dừng ở đây**.

Kết quả: **`required` ở bước 2**. "Xanh" đòi (a), (b), (c) theo §8.3.

## 8. Dispatcher cần làm trước khi đi tiếp

- Hai cách xử lý F1: sửa ở revision sau, hoặc nhờ chủ kho miễn đúng cơ chế M1.
- Đo trực tiếp rằng bốn hook của kho không chạy trong lượt này.
- Kiểm `trap` trên runner thật, trước cấp lease.
- Tôi để lại thư mục tạm `/tmp/rvchk.AU1X`, nằm ngoài workspace, vì lượt này không được dùng `rm`.

KET_LUAN: approve

```json
{
 "schema": "verdict_lop.v1",
 "packet_id": "wp1769",
 "loai": "dac_ta",
 "luot": 1,
 "doi_tuong": "5353ca0e0f3d696ef32614d97446715a3853ed95834f06a74e797534ab787b27",
 "luc": "2026-12-18T08:24:04Z",
 "reviewer": {
  "provider": "anthropic_claude",
  "model_family": "claude"
 },
 "nguon": "verdict gốc Claude Code dac_ta/1 wp1769 trên commit 6fa0ee2676c5001dfce9a2910e686ed265c66252, lượt chạy qua runner v2 chay_luot.sh e1b7cf3d; Dispatcher điền ID run và băm verdict",
 "ket_luan": "approve",
 "findings": [
  {
   "id": "F1",
   "class_slug": "tham-quyen-xac-nhan-trust-mo-ho",
   "muc": "P3"
  }
 ],
 "bang_lop": [
  {
   "class_slug": "tham-quyen-xac-nhan-trust-mo-ho",
   "finding_ids": [
    "F1"
   ],
   "trang_thai": "mo",
   "muc_cao_nhat_con_mo": "P3"
  }
 ],
 "doi_chieu": []
}
```

Trường `luc` hiện là giá trị tạm. Dispatcher thay bằng lúc lượt kết thúc.
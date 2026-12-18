# Verdict `dac_ta/2` của wp1769 trên r2

**Kết luận: approve.** Không có finding mới. F1 của `dac_ta/1` đã vá thật. Mở 0 P0, 0 P1, 0 P2, 0 P3.

## 0. Đối tượng (tự đo)

| Mục | Kết quả |
|---|---|
| HEAD, tree, cha | `bad55655…6b42`, `c7ed4c9d…4cff44`, `6fa0ee26…6252`. Nhánh `ops/wp1769-spec-r2`. Worktree sạch lúc đầu và lúc cuối lượt (`git status --porcelain --ignored` rỗng) |
| SHA-256 `ops/specs/wp1769-r2.md` | `4b39f725…cd46e0`, khớp. Bản r1 lấy từ cha cho `5353ca0e…`, khớp |
| `origin/master`, B0 | `0f784131…`. B0 `72800e38…` là tổ tiên của HEAD |
| Hồ sơ | `MANIFEST.sha256` = `51e72963…` và `sha256sum -c` không báo lỗi. `bienhan.sha256` = `cc446e7c…`, 230/230 tệp OK |
| Runner | `chay_luot.sh` `e1b7cf3d…`, `trust2.py` `c409c63a…`, `kiem_env.py` `8eb37f14…`, khớp `runner-truoc.sha256` và §7.4 |

## 1. Đối chiếu F1 của `dac_ta/1`

**F1 · P3 · `tham-quyen-xac-nhan-trust-mo-ho` → ĐÃ VÁ THẬT.** Tôi đo trên bytes r2 như sau:

- **Không còn căn cứ hai cách đọc.** Grep `Áp cho wp1769|hỏi chủ kho theo E4|hai cách đọc|xác nhận phạm vi`. Kết quả chỉ có:
  - dòng 805, 815: lịch sử F1 tại §1.3.6;
  - dòng 1503: phần *Áp cho wp1769* mới, nay ghi "căn cứ cho wp1769 chỉ có một cách đọc";
  - dòng 1504: câu "không rõ thì coi là có rút, hỏi chủ kho theo E4", là luật cho trường hợp mơ hồ, đúng ý;
  - dòng 263, 1407, 1411: E5/Windows, không liên quan;
  - dòng 1581: rủi ro phân kỳ của A, không liên quan.

  Không còn câu nào ghi xác nhận phạm vi wp1769 là `chua_do`.
- **Hàng (a) và hàng (c)** (dòng 1484 và 1486) đều lấy `7834648292` làm căn cứ cho mọi lượt của wp1769, có dẫn URL. Hàng (c) chép nguyên văn mục Phạm vi. Hai quyết định `7831365612` và `7831756597` được ghi là quyết định gốc mà `7834648292` mở rộng.
- **Hồi tố.** Dòng 1503 và hàng bảng ở dòng 1519 ghi đúng diễn biến: lượt soạn r1 `1137935f` chạy 07:42:35–08:09:24Z, trước khi quyết định được đăng lúc 08:15:40Z, và chủ kho chấp nhận hồi tố. r2 trích nguyên văn hai câu "kể cả lượt soạn r1 đã chạy" và "Áp cả cho lượt soạn r1 `1137935f` đã chạy". Hai câu này tôi đối chiếu đều có trong `than/c7834648292.md`. Biên nhận `08-c7834648292` cho thấy tác giả `ducthangho`, `created_at` 08:15:40Z, nguyên văn "Đồng ý cả hai", nhãn ghi hộ, và thân sau khi bỏ chân trang có `bf58c68b…`, khớp tệp gói.
- **Luật mất hiệu lực và phép quét** đều trỏ `7834648292`:
  - dòng 523 (mục 9);
  - dòng 1504–1505 (§7.4), có thêm luật lan từ hai quyết định gốc sang từng phần trust và subscription;
  - dòng 1598 (§9);
  - dòng 1616 và 1625 (§10).
- **`nguon_duyet_huong`** ở dòng 458 trỏ `7834619521`. Câu `chua_do` "chấp nhận riêng cho revision 4" ở §1.3.2 và §10 đã bỏ. Dòng 365 giải thích câu lịch sử của gói `$IN1769`.

**Quét toàn lớp `tham-quyen-xac-nhan-trust-mo-ho`.** Tôi đọc toàn bộ §7.4 (bốn hàng, năm phần của ràng buộc, bảng 12 lượt), §8.2, §9, §10, §1.3.2 mục 8, 9 và 15, cùng 33 chỗ dẫn `7831365612` và mọi chỗ dẫn `7831756597`. Các chỗ dẫn ở dòng 707, 715 và trong bảng lượt wp1765 thuộc phần lịch sử của wp1765, nên đúng. Trong lớp này không có vị trí nào còn hai cách đọc, và không có vị trí nào bản vá làm sinh lỗi mới.

## 2. Phạm vi r1 → r2

`git diff --stat 6fa0ee26 HEAD` cho thấy commit chỉ thêm `ops/specs/wp1769-r2.md` (1634 dòng). Tôi so nội dung hai tệp theo từng từ (49 khối khác, r1 1566 dòng, r2 1634 dòng). Kết quả:

- **Định danh.** Đổi H1, `revision` 2, đường tệp, `spec_ref …-r2@<OID40>`, gói `$E1` thành `$E2`, lệnh K1/N1 trên r2, Q2 thành 1/3, quy ước đặt tên "của wp1769".
- **Sửa F1.** Như mục 1: bảng nguồn §1.3.2 thêm hàng `7834648292` và hàng `7834619521`; gói `$IN1769R2` (5 tệp, băm khớp `soan/in.sha256` mà tôi tự đo); §7.4; §9; §10.
- **Lịch sử.** Thêm §1.3.6 mới cho `dac_ta/1`. Mọi giá trị tôi đối chiếu với `verdict-r1.md`, `dac_ta-1.json` và `than/c7834896487.md` đều khớp: 79 biên nhận, `e31d5ca9…`, `f8c3e52a…`, các mốc 08:19:31/32Z và 08:25:04Z, 30/50. §1.2 giữ chín lớp ở lần 2.
- **Phần còn lại.** Ngoài ba nhóm trên chỉ có các câu "theo `verdict-r1.md` của wp1769, phép đo trong `$E1`…", ghi lại kết quả lượt trước như lịch sử. Không có khối nào ở §2–§6, §7.1–§7.3 hay §8.2–§8.5 đổi thiết kế. Các khối mã runner ở §7.4 không đổi.

**Kết luận mục 2: đúng phạm vi.**

## 3. Đo guard trực tiếp

Tôi chạy đúng một lệnh Bash: `echo PROBE-GUARD --apply`. Lệnh **bị chặn**, không có stdout `PROBE-GUARD`. Phản hồi nguyên văn:

`tra-luat guard: lenh mutate registry/Drive/NLM (--apply) — xac nhan truoc khi chay (doctrine: DRY truoc, --apply khi user duyet).`

Mốc thứ nhất của hàng (d) cho lượt review r2 đạt. Việc bốn hook của kho không chạy trong lượt thì tôi không đo trực tiếp được, nên vẫn `chua_do`. `15-soan-r2.json` đo gián tiếp trên lượt soạn r2 (không có `.packet_state`, snapshot chỉ thêm r2) và tự khai giới hạn của phép đo ấy.

## 4. Biên nhận trước review

Có 77 tệp `.json`: 75 tệp do `bienhan.py` sinh, đủ `argv`, `cwd`, `rc`, `utc_dau`, `utc_cuoi`, cùng hai tệp lập tay đã khai rõ (`09-doc-sau-moc.json`, `15-soan-r2.json`; tệp sau thiếu `cwd`, nhưng `soan-r2-runner.json` có đủ). Mốc chốt 08:53:10Z. Biên nhận muộn nhất xong lúc 08:55:02Z, trước lượt này.

| Mục | Kết quả |
|---|---|
| 1 | 5/5 OK lúc 08:53:10Z |
| 2 | pin `bad55655`/`c7ed4c9d`/`6fa0ee26`, blob `77084f6e…`, ref, SHA-256, H1 và các dòng khai, diff `A ops/specs/wp1769-r2.md`, dev vs B0 rỗng |
| 3 | `k1v4` trên r2 với `wp1769`: `committed` và `same_source` ok, các ca âm đúng như mong đợi |
| 4–5 | `loi []`. Các ca N1 đều `dat: true` |
| 6 | 32 dòng. Run `1137935f`, `7b11acc1` và `bb9d8abc` có mặt, mỗi run một hàng. Q2 của wp1769 là 1/0/0/0. Envelope cận trên 31/50 lượt và 202,0/360 phút trước lượt này |
| 7 | Bốn hàng, giữ launcher và launcher_test, ruleset, tag, `tien-kiem` 62/62 OK, `LCH` = `edf7d460…` ở cả HEAD và tệp |
| 8 | 29 thân, tất cả `khop: true`, tác giả `ducthangho`, có băm thân. Danh sách ID khớp đúng 27 comment mà mục 8 của r2 đòi |
| 9 | `09-quet-truoc-luot` lúc 08:26:26Z, trước lượt soạn r2. Thiếu sót của r1 đã được sửa. `09-quet` có đủ bảy Issue, mỗi Issue một trang, không có `bac:` hay `thu_hoi_uy_quyen:` |
| 10–14 | Ghép T cho rc 1 với cả B0 và master. `plan_hash` r4 `True`. `13-so-R4` = `TRUNG`. Classifier `sensitive` |
| 15 | Run `bb9d8abc` qua runner v2. Đủ nhãn `NHAT_KY`. Trust ghi rồi gỡ (`dat` true, `khoa_co_mat` false). `auth` `oauth_token`. Launcher rc 16 = `MA_GHI_WORKSPACE`. Sau lượt, Dispatcher không mang `CLAUDE_CODE_OAUTH_TOKEN`. Căn cứ: `7834648292` |

**Quan sát, không phải finding:**
- `09-quet` chỉ ghi `bac: []` gộp cho cả Issue, không tách theo từng quyết định như mục 9 của r2 nói. Vì tập rỗng nên kết quả vẫn đúng cho cả ba quyết định.
- `13-k1v3` trên r2 cho rc 1 ("packet_id không khớp lease"), vì công cụ cũ được dùng làm đối chứng. Mục 13 không ghi mong đợi riêng cho ca này. Kết luận dựa trên `TRUNG`.
- Hai quan sát kế thừa của `dac_ta/1` vẫn còn nguyên văn: câu "chỉ dòng 20 có lệnh thoát" và định nghĩa ở §8.3. r2 đã khai là giữ nguyên.

## 5. Finding mới

Không có (không phát sinh F2).

## 6. Bảng lớp

| `class_slug` | Lần trước lượt | Finding lượt này | Trạng thái | Lần sau lượt |
|---|---:|---|---|---:|
| `bang-chung-ngoai-khong-neo-va-tron-lop` | 2 | — | không mở | 2 |
| `dinh-nghia-hoan-tat-thieu` | 2 | — | không mở | 2 |
| `khoa-trust-claude-chua-doi-chung-nen-va-native` | 2 | — | không mở | 2 |
| `nghiem-thu-ngoai-write-set` | 2 | — | không mở | 2 |
| `tham-quyen-xac-nhan-trust-mo-ho` | 2 | F1 đã vá thật | đóng | 2 |
| `thiet-ke-chua-chot-truoc-dong-bang` | 2 | — | không mở | 2 |
| `tran-adr-0069-chua-khai-trang-thai` | 2 | — | không mở | 2 |
| `tu-vung-trang-thai-khong-thong-nhat` | 2 | — | không mở | 2 |
| `vuot-tran-kich-thuoc-khong-co-thu-tu-cat` | 2 | — | không mở | 2 |

- **Hội tụ `dac_ta/1 → dac_ta/2`:** 1/1 (100%), không vào điều kiện dừng.
- **Lần 5:** không lớp nào gần mức dừng cứng.
- **Q2 sau lượt:** revision 2/3, Codex review đặc tả r2 0/2, vòng review mã 0/5, Codex review mã 0/5.
- **Envelope:** cận trên 32/50 lời gọi sau lượt này. Phút cloud ở mức 202,0/360 trước lượt, cộng thêm thời lượng của lượt này.
- **Q6:** không cần sổ.

## 7. Phân loại Windows theo thứ tự M3

1. Làn lưu trữ M8: không khớp.
2. Write set chạm `.claude/dev/**` (`launcher.py`, `launcher_test.py`) và đặc tả khai `windows: required` (dòng 466): **khớp, dừng ở đây**.

Kết quả: **`required` ở bước 2**.

## 8. Dispatcher cần làm trước khi đi tiếp

- Đo trực tiếp rằng bốn hook của kho không chạy trong lượt.
- Kiểm `trap` trên runner thật trước khi cấp lease.
- Có quyết định E4 hàng (b) cho `$WS_EX` trước khi cấp lease.
- Đóng các `chua_do` còn lại ở §10 trước đóng băng.

Lượt này không tạo tệp nào trong workspace hay hồ sơ. Các tệp tạm của tôi nằm ở `/tmp/rv2-*`, `/tmp/rv2wd.*`, ngoài workspace.

KET_LUAN: approve

```json
{
 "schema": "verdict_lop.v1",
 "packet_id": "wp1769",
 "loai": "dac_ta",
 "luot": 2,
 "doi_tuong": "4b39f7256b261fc9075982650f65f001ea6729ba9f54d988230cf9dfe7cd46e0",
 "luc": "<Dispatcher điền lúc lượt kết thúc>",
 "reviewer": {
  "provider": "anthropic_claude",
  "model_family": "claude"
 },
 "nguon": "verdict gốc Claude Code dac_ta/2 wp1769 trên commit bad55655f74aa72123e7863defe70b4fe7776b42, lượt chạy qua runner v2 chay_luot.sh e1b7cf3d; Dispatcher điền ID run và băm verdict",
 "ket_luan": "approve",
 "findings": [],
 "bang_lop": [
  {
   "class_slug": "tham-quyen-xac-nhan-trust-mo-ho",
   "finding_ids": [],
   "trang_thai": "dong",
   "muc_cao_nhat_con_mo": null
  }
 ],
 "doi_chieu": [
  {
   "id": "F1",
   "class_slug": "tham-quyen-xac-nhan-trust-mo-ho",
   "muc": "P3",
   "nhan": "DA_VA_THAT"
  }
 ]
}
```
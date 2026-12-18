# Review độc lập đặc tả #1765 · `wp1765` r1 · `dac_ta/1` (sensitive)

**Kết luận: changes_requested.** Có một finding mới mức P2 (F1, lớp `tham-quyen-xac-nhan-trust-mo-ho`), nên chưa đủ điều kiện approve. Không có P0, P1 hay P3. Lớp `tham-quyen-xac-nhan-trust-mo-ho` lên lần 3, nên cần một sổ Q6 trên #1765 trước r2. Hồ sơ biên nhận trước review còn thiếu nhiều mục mà chính r1 bắt buộc (xem §4). Các mục này không phải finding trên bytes, nhưng phải bổ sung trước khi dùng verdict này.

## 0. Định danh tôi tự kiểm

| Mục | Giá trị tôi đo | Khớp |
|---|---|---|
| HEAD / tree / nhánh | `89fd3caa…4302` / `2ab190ac…11e2` / `ops/wp1765-spec-r1` | ✓ |
| Cha / ông | `d4e0c7b0…` (05:07:56Z) / `6b9102bf…` (R4, 02:26:12Z); commit r1 lúc 05:20:02Z | ✓ |
| `sha256(ops/specs/wp1765-r1.md)` | `2f35c14b…8f1f`, đo trên cả tệp và `git show HEAD:` | ✓ |
| Blob r1 | `534dc48c…` (`k1a-pin.stdout`) | ✓ |
| `origin/master` | `0f784131…` | ✓ |
| `MANIFEST.sha256` | băm `7cb2992f…`; `sha256sum -c` cho 132/132 tệp OK | ✓ |
| `tools.sha256`, `nguon.sha256`, `bienhan2.sha256` | 5/5, 14/14, 37/37 OK; stdout/stderr của 33 biên nhận khớp băm trong JSON | ✓ |
| Workspace | `git status --porcelain` = 0 dòng trước và sau review | ✓ |

## 1. Đối chiếu lượt trước

Đây là `dac_ta/1` của wp1765, nên `doi_chieu: []`. F46–F50 thuộc wp1757. Tôi chỉ dùng chúng để định hướng quét lớp:

- **F50.** L317 tuyên bố rõ: trần Q2 mới, không nâng trục nào, không có ngoại lệ, và các câu ở §8.1 L1167 và §9 L1214 áp nguyên văn. Lỗi cũ không tái xuất.
- **F46 (N1).** Xem §3 bên dưới.
- **F49 (K1).** Xem §5 bên dưới.
- **F48 (Windows).** §8.3 L1185–1189 chỉ đổi cách dẫn sang "Mission #1759 revision 2".
- **F41–F45.** Không có hunk nào chạm các vùng này.

## 2. Phạm vi r1 so với wp1757 R4 (việc 1)

`diff` R4→r1 có 51 hunk. Tôi xếp chúng vào các nhóm sau:

- **Định danh.** L1, L7, L9, L15–20, L36 (thêm `wp1757` vào danh sách dừng), YAML L336–340, Q5 L1161, sổ L1169, M8 L1197 và L1207 chuyển sang #1765.
- **Nguồn cấp việc, Executor Fable và assurance.** L19, L27–30, L313–315, L1159.
- **Q2 mới và envelope.** L33, L317–330, L1155, §9 L1215. Đúng hướng MCR: bốn trục bắt đầu từ 0, lời gọi agent và phút cloud không bắt đầu lại.
- **Chín lớp, mỗi lớp khởi điểm 2.** L76–90 và L1165, khớp ADR-0069 Q3 L60–63 và Q4 mục 2–3. Mọi lớp của wp1757 đều ≥ 2 nên cả chín lớp đủ điều kiện kế thừa. Danh sách khớp từng slug với Issue #1765 và `mcr-1759-01`.
- **F50 ở lại wp1757.** L90, L445.
- **§2.2 và §10 theo tiền kiểm và thứ tự tích hợp.** L799–820, L1089, L1177, L1239.
- **Lịch sử.** §1.3.3 mới: bảng R4 cũ được chuyển xuống thành lịch sử.
- **Nghĩa vụ trước review.** L393–423, L1222, L1226–1237.
- **K1 v4.** L399, L409–411, L545–549, L1229.

Phần thiết kế A1/A2 (§3–§6), các cổng §7, §8.2–§8.5 và §9 không đổi, chỉ trừ bốn câu làm rõ:

- L875: `r1757_` là tên ca, không phải ID packet.
- L1077: 370 dòng không liên quan Q2.
- L1089 và L1177: ghi số đo tiền kiểm là lời khai.

Không có phần nào bị bỏ ngoài phạm vi giao.

## 3. Giá trị và URL r1 dẫn, đối chiếu với nguồn (việc 2a)

| Giá trị trong r1 | Nguồn hoặc phép đo | Kết quả |
|---|---|---|
| MCR SHA-256 `abc74e14…` (L19, L276, L300) | `mcr-sha.stdout`, `nguon/mcr-1759-01.yaml` | ✓ |
| `plan_hash` `b452b7d3…` (L280, L339) | `mission-r2.stdout` `… True` | ✓ |
| Các trường Mission ở L310 | `nguon/mission-r2.yaml` | ✓ |
| Sổ tách `luc` 04:44:45Z, đính chính 04:45:29Z (L282–283) | `created_at` trong `c7830460583`, `c7830473798`; `updated_at` bằng `created_at` | ✓ |
| ID Mission đã đính chính `7830454538` (L288) | `so-dinh-chinh-id.md` | ✓ |
| Probe `run.json` `22903218…`, 04:47:40–45Z, rc 0, HEAD `0f784131` (L313) | `soan/run-62e714e4-probe.json` | ✓ |
| ID đầy đủ của probe | `q2-runs`: `62e714e499a2448d9b8f0e684a9fd9db` | ✓ (r1 ghi `chua_do`) |
| 14 băm `$IN` (L294–307) | `nguon.sha256` | ✓ 14/14 |
| §1.3.3: `body_sha256` `0ca89b35…`, Common Launch AG `e4feda60…`, 03:50:08–04:17:01Z, `910c189b…`, `35dbeba8…` | `wp1757-sodb.md`, `wp1757-ag-public.md` | ✓ |
| Hai tag lưu trữ (L443) | `master.stdout`: `6b9102bf…`, `0d0bdde8…` | ✓ |
| Blob `launcher.py`, `launcher_test.py` và `packet_loop.py` tại B0 | `git ls-tree`: `edf7d460`, `d176e4dc`; `packet_loop.py` có sha256 `d048b204…` khớp `dau_vao` của biên nhận K1 | ✓ |
| §2.2 L803–812 | Khớp từng ý với `tien-kiem-8-2.md` và `thu-tu-tich-hop.md` | ✓ (lời khai) |
| L330 "9 lời gọi model" | Đúng là chép từ tiền kiểm. Trong 13 run của `q2-runs`, chỉ 8 run có `agent ≠ khong`; 5 run `review1757r4-ag` là `local_process` | Lời khai, chưa tách được |

## 4. Biên nhận trước review (việc 2b)

**Đạt.**

- 33 biên nhận đều có đủ `argv`, `cwd`, `rc` thật, `utc_dau`/`utc_cuoi`, `dau_vao` và băm stdout/stderr.
- Tất cả nằm trong khoảng 05:20:23–05:21:03Z. Khoảng này sau commit r1 (05:20:02Z), sau `chot2.utc` (05:20:23Z) và trước lượt review này (khoảng 05:26Z).
- Hai lần đo hỏng được giữ lại và đã có lần đo thay:
  - `k1a-h1-sigpipe` (rc 141) được thay bằng `k1a-h1` (rc 0).
  - `giu-*-che-rc` (rc của `grep` che `CHAN [12]`) được thay bằng `giu-*` (rc 0, `NGƯỜI_GIỮ 0`).
- Các mục 1–5 ở L397–401 đều có biên nhận.

**Còn thiếu so với L395–405, L820 và L1226–1235.** r1 tự ghi "thiếu biên nhận thì dừng trước review".

1. **Đọc lại GitHub chưa đủ.**
   - Các biên nhận `c78304…` chỉ lấy `id`, `created_at` và `updated_at`.
   - Trường `body_sha256_kem_LF=` in ra rỗng, vì jq chỉ in nhãn mà không tính băm.
   - Chưa có nguyên văn, tác giả, nhãn ghi hộ hay băm thân của yêu cầu ghi hộ, quyết định duyệt, chấp nhận r2, thứ tự tích hợp, probe và thân Issue #1765.
   - Lệnh quét `bac:` thiếu `--paginate` và chỉ quét #1759, #1757, #1765. L812 và L820 còn đòi #1738, #1748 và #1740.
2. **Q2 và envelope.** Chưa có bảng tổng. Các gốc truyền cho `q2.py` thiếu run R1 của wp1757 (`wp/WP1757/wp1757-r1/…`) và run AG Desktop `e4feda60`. L330 và §9 L1215 ghi "chưa đếm đủ thì không dùng thêm ngân sách". Ước lượng thô của tôi là khoảng 22–25 trên 30 lời gọi, nên dư địa còn hẹp.
3. **§2.2 L820, đo lại trước review r1.**
   - Chưa đọc lại PR #1572 và #1726.
   - Chưa chạy `merge-tree` cho T.
   - change-impact mới đo trên `origin/master`, chưa đo trên B0 (L367).
4. **Các mục L1233–1235 chưa có biên nhận.**
   - 62 biên nhận của tiền kiểm.
   - Băm lại Protocol và sáu ADR trên master.
   - Bốn hàng nghĩa vụ ở §1.4.
5. **Neo phép đo.**
   - Đối chứng `k1-doichung/` không có biên nhận `bienhan.py` (argv, rc, UTC). Tôi đã tự tái lập ở §5.
   - `classifier` import `lease_publish` từ cây làm việc ở `/home/user/tra-luat` (HEAD không ghi), nhưng in blob của `origin/master`.

## 5. Sửa của Dispatcher: k1v3 → k1v4 (việc 3)

`diff k1v3.py k1v4.py` cho thấy ba chỗ đổi:

- docstring;
- `PID` lấy từ `argv[4]`, mặc định `wp1757`, đưa vào `lease.packet_id`;
- H1 dựng thành `'WP'+PID[2:]` cho `tag`, `uppercase` và `revision`.

Bảy ca, thứ tự ca và chuỗi kỳ vọng giữ nguyên. Tôi chạy `python3 -I -B` trên bản sao tạm ngoài workspace, với `DEV` = `.claude/dev` lấy từ B0, `origin/master` = `0f784131` và clone không nông.

| Lần chạy | rc | Kết quả |
|---|---:|---|
| k1v3 trên r1 | 1 | `committed` → `spec packet_id không khớp lease`, khớp `k1v3-do` |
| k1v4 trên r1, `wp1765` | 0 | 2 dương, 5 âm, mọi ca `loai_spec = commit`, `conflict_at_H` ra `khac`; bỏ `utc` thì trùng từng dòng với `bienhan/k1v4.stdout` |
| k1v3 và k1v4 (mặc định hoặc `wp1757`) trên R4 `6b9102bf` | 0, 0, 0 | Ba đầu ra trùng nhau khi bỏ `utc`; trùng `k1v3.out` và `k1v4b.out` của Dispatcher |

Kết luận: sửa này giữ nguyên ca và kỳ vọng. Mô tả ở L545 đúng, kể cả nhãn `K1v3` trên dòng tổng kết. Nợ ghim tree (`spec_ref_tree_duoc_nhan`, kết quả `ok`) vẫn còn, ngoài write set, và đã được ghi ở L421.

N1 trên bytes r1: `n1check` cho rc 0, `loi []`, sha256 `2f35c14b…`. `n1cases` cho rc 0 và `N1 ca 15 sai 0`, stdout trùng từng byte với biên nhận.

## 6. Findings

### F1 · P2 · `tham-quyen-xac-nhan-trust-mo-ho` (mới)

**Lỗi.** r1 đổi Executor sang `claude_fable` (L27–28, YAML L346). Với Executor họ Claude, Common Launch chỉ phóng được khi probe `claude_trust` của launcher B0 đạt trên checkout của Executor. Tức là phải có mục `hasTrustDialogAccepted: true` cho đúng workspace thi công. Bằng chứng:

- run soạn r1 `47ac0c9f` có `claude_trust: DAT`, "Claude trust=true", trên `fable-soan/ws`;
- probe `62e714e4` cũng vậy;
- comment probe ghi đây là mục trust chủ kho cho phép một lượt và đã gỡ sau lượt.

r1 không khai:

- ai quyết việc ghi trust cho checkout của Executor (lượt thi công và lượt soạn), theo E nào của ADR-0067;
- phạm vi: checkout, profile, phiên, thời hạn;
- cách gỡ, readback `~/.claude.json` và hoàn tác.

r1 cũng không đưa việc này vào điều kiện §8.2 L1179 trước lease. Các câu hiện có kéo về các hướng khác nhau:

- L313 chỉ nói về trust của probe.
- L1122 ghi hồ sơ #1736 "không cấp … xác nhận trust mới".
- L1132 ghi "không tạo trust để làm xanh đối chứng".
- §7.3 L1145 ghi quyết định E5 phải nói "không cấp trust".

**Hậu quả.** Có hai cách đọc:

- Executor bị cấm có trust, nên lượt thi công bị `CHAN 15` và kế hoạch không chạy được.
- Dispatcher tự ghi trust như ở lượt soạn, không có căn cứ trong đặc tả.

Cả hai đúng dạng lỗi của lớp kế thừa. Hồ sơ hiện không có căn cứ ủy quyền cho mục trust của lượt soạn r1. R4 không có vấn đề này vì Executor khi đó là `codex`. Lỗi sinh ra từ chính thay đổi trong phạm vi r1.

**Vì sao là P2, không phải P1.** Thiếu trust thì hệ thống chặn (fail-closed). A vẫn bất hoạt và các phép thử dùng profile tiêm (L877 "Không dùng profile thật"). Tuy vậy, đây là quyền trust chưa chốt trước đóng băng trên class `sensitive`.

**Cách đóng (r2).**

- Thêm ở §7.3 hoặc §8.2 một nghĩa vụ riêng: quyết định E4 của chủ kho (ghi hộ và readback theo ADR-0067) cho đúng khóa `projects[<đường tuyệt đối checkout Executor>]`, profile và phiên, kèm thời hạn, lệnh ghi, lệnh gỡ sau lượt và readback.
- Tách rõ "A không cấp trust" (nói về mã) khỏi trust vận hành của Executor.
- Ghi rằng trust của Executor không phải đối chứng nguồn §7 và không phải căn cứ E5.
- Đặt quyết định này làm điều kiện chặn trước lease. Áp cùng luật cho các lượt Claude cần ghi trust ở review và soạn.

**Quét cả lớp.**

- §7.3 L1143–1145 (E4/E5 của thiết kế), §7.2 (miễn N1) và L1239–1241 (E4 không kế thừa) vẫn chặt.
- Quyết định thứ tự tích hợp được giới hạn đúng ở L816 và L820.
- L1237: chấp nhận Mission r2 không cấp quyền.
- Không có chỗ nào khác trong lớp.

### Không phải finding: dữ kiện cho Dispatcher

1. Bổ sung các biên nhận ở §4 mục 1–5 trước khi dùng verdict này hoặc chuyển sang Antigravity. Riêng envelope phải được đếm đủ trước lời gọi tiếp theo, theo L330 và §9.
2. Ghi sổ `xet_lai_cach_lam` trên #1765 cho `lop=tham-quyen-xac-nhan-trust-mo-ho loai=dac_ta luot=1` trước khi soạn r2.
3. Xác minh căn cứ ủy quyền cho mục trust của lượt soạn `47ac0c9f`.
4. Tách "9 lời gọi model" theo từng run (L330).

## 7. Bảng chín lớp

| Lớp | Lần khởi điểm | Lượt này | Lần sau `dac_ta/1` | Kết quả quét |
|---|---:|---|---:|---|
| `tham-quyen-xac-nhan-trust-mo-ho` | 2 | F1 (P2) | **3** (cần Q6) | Mở P2 |
| `bang-chung-ngoai-khong-neo-va-tron-lop` | 2 | — | 2 | Đạt trên bytes: mọi giá trị dẫn khớp nguồn; K1 và N1 tái lập. Thiếu biên nhận ở §4 là việc của Dispatcher |
| `dinh-nghia-hoan-tat-thieu` | 2 | — | 2 | Đạt: §8.3–§8.5 không đổi, M8 trên #1765 |
| `khoa-trust-claude-chua-doi-chung-nen-va-native` | 2 | — | 2 | Đạt: §7.1–§7.2 không đổi; fixture tiêm home (L846–928) |
| `nghiem-thu-ngoai-write-set` | 2 | — | 2 | Đạt: hai đường exact ở YAML L343–344 khớp `seed.write_set` |
| `thiet-ke-chua-chot-truoc-dong-bang` | 2 | — | 2 | Đạt: hợp đồng YAML khớp Mission r2; `claude_fable` đã có tiền lệ lease trên master |
| `tran-adr-0069-chua-khai-trang-thai` | 2 | — | 2 | Đạt: dòng khai L3–5; Q2 bốn trục 0, không ngoại lệ, khớp §8.1 và §9 |
| `tu-vung-trang-thai-khong-thong-nhat` | 2 | — | 2 | Đạt: `chua_do` dùng nhất quán; không đưa nhãn vào schema |
| `vuot-tran-kich-thuoc-khong-co-thu-tu-cat` | 2 | — | 2 | Đạt: §6.1 giữ thứ tự cắt; L1077 tách rõ 370 dòng với Q2 |

- Không lớp nào chạm lần 5. Hội tụ: đây là lượt 1 nên chưa có chuyển tiếp.
- Q2 sau lượt này: revision 1/3, Codex review đặc tả r1 0/2, vòng mã 0/5, Codex mã 0/5.

## 8. Phân loại Windows theo đúng thứ tự M3

Tôi dùng `_phan_loai_windows` của `packet_loop.py` tại B0 (sha256 `d048b204…`).

**Commit đặc tả `6b9102bf..89fd3caa` (cũng như `d4e0c7b0..89fd3caa`):**
1. Có phải làn lưu trữ không? Không, vì `ops/specs/` không thuộc `ops/reviews|ops/land`.
2. Có khớp `^windows: required$` không? Khớp đúng 1 dòng (L348). Dừng tại bước này.
3. Kết quả: **`required`**. Đối chứng: thay dòng khai thì hàm trả `not_required` ở bước 3.

**Ứng viên H của wp1765:**
1. Không phải làn lưu trữ.
2. Diff chạm `.claude/dev/` và có khai `windows: required`.
3. Kết quả: **`required`**.

Lượt "native đạt" đi theo (a) → (b) → (c) trên Desktop hoặc ASUS của chủ kho (§8.3).

## 9. Giới hạn

- Không gọi mạng, không gọi model khác. Mọi số liệu GitHub lấy từ biên nhận trong hồ sơ.
- Tôi không đọc được các `run.json` của wp1757 hay 62 biên nhận của tiền kiểm.
- Các thử nghiệm chạy trên bản sao tạm ngoài workspace. Lệnh xoá `/tmp/rvk1.Z6Mt`, `/tmp/r1.md` và `/tmp/r4.md` bị từ chối quyền, nên các tệp này còn lại.
- Verdict này không đóng băng đặc tả, không cấp lease và không thay lượt Antigravity hay E5.

KET_LUAN: changes_requested

```json
{
 "schema": "verdict_lop.v1",
 "packet_id": "wp1765",
 "loai": "dac_ta",
 "luot": 1,
 "doi_tuong": "2f35c14b3c03fae1ec68f7e8e7bd0a8fbab3b6906bc70b5a1d46adca48918f1f",
 "luc": "2026-12-18T05:30:00Z",
 "reviewer": {
  "provider": "anthropic_claude",
  "model_family": "claude"
 },
 "nguon": "stdout phiên reviewer Claude Code dac_ta/1 wp1765 trên 89fd3caa25563b063ccbcb4ebb719e7362c14302 (run_id do Dispatcher gán)",
 "ket_luan": "changes_requested",
 "findings": [
  {
   "id": "F1",
   "class_slug": "tham-quyen-xac-nhan-trust-mo-ho",
   "muc": "P2"
  }
 ],
 "bang_lop": [
  {
   "class_slug": "tham-quyen-xac-nhan-trust-mo-ho",
   "finding_ids": [
    "F1"
   ],
   "trang_thai": "mo",
   "muc_cao_nhat_con_mo": "P2"
  }
 ],
 "doi_chieu": []
}
```
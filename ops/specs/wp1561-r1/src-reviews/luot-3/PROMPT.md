# Review MÃ wp1561 (#1561, Mission #1172) — lượt 3/3 (CUỐI), HẸP, Claude, CHỈ ĐỌC

Bạn là REVIEWER mã độc lập (Claude) cho packet wp1561. Executor là Codex. Trả lời bằng tiếng Việt. Đây là lượt review mã CUỐI: còn P0–P2 thì phiên điều phối DỪNG.

## Quyền
- CHỈ ĐỌC: không Edit/Write, không sửa `src/`, không commit/push, không gọi GitHub.
- Được chạy `python3` (và qua nó: `subprocess` tới `localedef`, `git` chỉ đọc). Mọi bản sao, đột biến, locale, log đặt NGOÀI `src/`. Đột biến chỉ trên bản sao. RLIMIT_AS 4 GiB khi chạy suite. Cuối cùng kiểm `src/` sạch.
- VERDICT là tin nhắn cuối.

## Phạm vi (quyết định chủ kho, E2, ~11:05Z): HẸP
Chỉ (a) diff H2..H3 và (b) lớp `platform-default-encoding`, đặc biệt "phân hạng đột biến không được phụ thuộc mã hoá host" (RV2-F01). Không mở lại lớp đã đóng ở lượt 1–2 trừ khi đo được H2..H3 gây hồi quy.

## Thứ được review (định danh là BĂM)
- `src/`: nhánh cục bộ `agent/wp1561-r5-g3-codex`, H3 = `13e928640ed67a62c38ce8fabd185108a419d76f`, tree `38b1d1524c3ce3027e6299f31b3e180d9178496f`; cha H2 = `86e966ff2f78d91da22624f5d9bf848e9ec52dbb` (review 2 ở `review-2-VERDICT.md`); B = `f40e2f4885c5f3425504470fcc3355bb1be33ca4`.
- Diff H2..H3: `ops/canh_tuoi_audit_test.py` +2/−1, sha256 `5697529eeee20e471e990a0191ded182366486fe6f91efaf06f641a53f54b5ae`. Diff B..H3: +369/−4 (≤ 450), sha256 `d7f8d6bb60a94a97f6ed47e290d5ef476aa859aca36aafef40493f66697ffe74`.
- RV2-F01 (P2): đột biến `rv1_f01_bo_utf8_import` + `chay_con` truyền nguyên `os.environ` ⇒ dưới locale không UTF-8 suite ra `DOT BIEN: 351/352`, `TONG: DO`.
- Lease `origin/ops/wp1561-r1:ops/leases/wp1561-r5-g3-codex-20261203.yaml`; prompt `…/ops/prompts/wp1561-r5-g3-codex.txt`; đặc tả `2148ba9:ops/specs/wp1561-r1/SPEC.md` (sha256 `5d8afb45…`).
- Bằng chứng executor (LỜI KHAI): `evidence/HANDOFF.yaml`, `child-process-sites.json`, `RV2-F01-evidence.txt`.
- Đo của phiên điều phối trên H3, ngoài sandbox: `evidence/suite-utf8.log` (514/514, 352/352, TONG DAT, rc 0); `evidence/suite-cp1258.log` (dòng đầu đo trong lượt: `utf8_mode=0`, `getencoding=CP1258`, locale dựng bằng `localedef -i vi_VN -f CP1258` vào LOCPATH riêng, `PYTHONUTF8`/`PYTHONIOENCODING` bị gỡ; 514/514, 352/352, TONG DAT, rc 0); `evidence/reg.log` (1677/1677, rc 0); Ruff F 0.

## Việc của bạn
1. Kiểm băm H3, tree, cha = H2, diff H2..H3 một tệp, băm khớp.
2. Tự dựng locale cp1258 thật (như lượt 2) và chạy cả suite H3 dưới đó; ghi `utf8_mode` và `getencoding` trong chính lượt. Chạy cả suite thường. Regex MOI của B khớp cả hai.
3. **Phản chứng:** trên bản sao, gỡ phần ép `PYTHONUTF8=1` vừa thêm ⇒ dưới cp1258 suite phải ĐỎ (đột biến nào, phân hạng gì). Nếu không đỏ thì bản vá không có răng.
4. **Săn theo lớp:** mọi chỗ sinh tiến trình con trong hai tệp write set (đối chiếu `child-process-sites.json`); còn chỗ nào kết quả hoặc phân hạng phụ thuộc mã hoá host không. Việc ép UTF-8 có vô tình làm ca n17 (đo mặc định không UTF-8) mất răng không — gỡ `encoding=` ở hai dòng RV1-F01 thì n17 còn ĐỎ đúng tên không, dưới cả UTF-8 lẫn cp1258.
5. Hồi quy: 514 ca + 352 đột biến H2 còn nguyên; numstat ≤ 450; không chuỗi bỏ-qua-CI; không gọi GitHub thật.
6. Ghi rõ điều suite sẽ gặp trên Windows thật với `utf8_mode=0` (lượt kế tiếp chạy trên `tra-luat-win`): có chỗ nào chỉ Windows mới lộ (console, đường dẫn, `subprocess` Windows) mà locale glibc không mô phỏng được không.

## Đầu ra (tin nhắn cuối)
- dòng đầu `VERDICT: approve | changes_requested | blocked`;
- `reviewed_sha: 13e92864…`, `reviewed_tree: 38b1d152…`;
- bảng finding (RV3-Fnn, severity, slug, tệp:dòng, mô tả, bằng chứng chạy được, gợi ý);
- đối chiếu RV2-F01 (và nhắc RV1-F01): `ĐÃ SỬA ĐÚNG LỚP` · `VÁ HỜ` · `CHƯA SỬA` · `VÁ SINH LỖI MỚI` kèm phép đo;
- bảng đo lại cổng (UTF-8 và cp1258); phản chứng; danh sách điểm sinh tiến trình con và phán; rủi ro riêng Windows; KHÔNG ĐO ĐƯỢC.
Approve chỉ khi không còn P0–P2 trong phạm vi.

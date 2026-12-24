tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# wp1813 r2 — Ghép bản sửa dừng cây Windows lên nền sau #1861 và vá hai chỗ lệch do ghép

```yaml
schema_version: 1
packet_id: wp1813
packet_issue: 1813
mission_issue: khong_co
revision: 2
generation: 2
spec_hash: <SHA-256 byte gốc của tệp, ghi ngoài tệp khi đóng băng>
objective: Đưa bản sửa r1252, t62, r927, F-08, F-09 của wp1813 r1 lên nền master sau PR #1861, không làm hỏng các đường mới của launcher trên Windows.
write_set:
  - {type: exact, path: .claude/dev/launcher.py}
  - {type: exact, path: .claude/dev/launcher_test.py}
  - {type: exact, path: .claude/dev/launcher_agy_test.py}
  - {type: exact, path: .claude/dev/launcher_agy_run_test.py}
depends_on: [wp1860]
executor: claude
reviewer: google_antigravity
environment: cloud
risk: sensitive
review_class: sensitive
windows: required
acceptance_criteria: [A1, A2, A3, A4, A5, A6, A7, A8, A9]
```

## nguon_cap_viec và mốc

- Nguồn: [#1813](https://github.com/ducthangho/tra-luat/issues/1813), [r1](https://github.com/ducthangho/tra-luat/blob/d25d31cc4ed8f79c365d5c47da4a0365aef998bd/ops/specs/wp1813-r1.md) SHA-256 `97d50eac966a551c1e98dead7e8f9ed72e76bb674090e166f109529819e8f78b`. r1 lại dẫn [đặc tả cha wp1803 r3 g4](https://github.com/ducthangho/tra-luat/blob/25e65bfd15815a7aef2b2cf41fa63fda0caac1d3/ops/specs/wp1803-r3-g4.md) SHA-256 `e90fcc98b1d5c3080346ac4b538d6e7f9d74cf153350e79f4a7be7a1d3398b15`. Chủ kho cho soạn r2 ngày 24-12-2026.
- Vì sao có r2: nền, write set, executor và trần kích thước đều đổi (PROTOCOL §3.2).
- **T1** là ứng viên của r1: `d3b17797fe53044ea2363dec975d209c6c8a64bf`, tree `51d37ee6e1f325dc69f266da47cfaf8495ef275f`, nền `deda408bd3a2056063ca2eacb62d7a9d11852971`, bundle SHA-256 `c4aaf5923d25052a03b883fba0a76b5d78c0065e12893898fd2e64bd11d4510e`. Review ma/2 approve T1. M3 của T1 chưa xanh. T1 chưa từng được đẩy.
- **B** là merge commit đưa `3462ce95e8c94bdcb75cf1bd4c635df985a0e4b9` (PR #1861) vào first-parent `master`. Commit này chưa có lúc soạn, nên OID được ghi vào `base_sha` của lease khi cấp. B hợp lệ khi bốn tệp của write set ở B có đúng blob sau (đo 24-12-2026 02:04 giờ Việt Nam trên `3462ce95`):

| Tệp | Blob |
|---|---|
| `.claude/dev/launcher.py` | `29fc78363deb3dba3ca2c9feeefccca1fcb033fc` |
| `.claude/dev/launcher_test.py` | `df25591ab3195239db2c0eff009d10cdfa12019a` |
| `.claude/dev/launcher_agy_test.py` | `6fba1586b5c9704f150d109b47f3c598e63ff1d0` |
| `.claude/dev/launcher_agy_run_test.py` | `8b71ca1a5b0e8ff9e348e3538335c77b621c9ecb` |

- Blob lệch, hoặc PR #1861 merge ở head khác: không cấp lease theo r2, phát hành revision mới. Trên `master` `c0ee6eed` lúc soạn, bốn tệp còn nguyên như ở `6ed46e2c`.
- **T** là ứng viên mới, tạo sau khi có lease: B, rồi ghép T1, rồi phần vá của mục tiêu 2 và 3. Diff nghiệm thu là `B..T`.
- Bản ghép thử trước lease (`67a7ec96`, tree `19875498`) và phương án `phuong-an-ghep-1813.md` nằm ở máy của phiên soạn, chỉ để tham khảo. Số đo trên đó là chẩn đoán, không tính vào nghiệm thu.

## muc_tieu

1. Mang nguyên phần sửa của T1 lên B, trong `.claude/dev/launcher.py` và `.claude/dev/launcher_test.py`. Không viết lại logic đã qua ma/2.
2. **L1**, `.claude/dev/launcher.py`: `_chay_agy_doctor` gọi `_giet_windows(p.pid, job=job)` không có khoá. Sau khi ghép T1, thiếu khoá và thiếu Job Object thì `_giet_windows` từ chối, tiến trình con sống tiếp. Phải truyền khoá danh tính của `p`. Khi không đo được khoá thì dừng mẹ qua chính handle `Popen` đang giữ, không dừng theo PID.
3. **L1**, `.claude/dev/launcher_agy_test.py`: thêm ca khoá lại L1 cho cả hai trường hợp có khoá và không có khoá, kèm đột biến; sửa chữ ký hàm giả trong đột biến `rlagy_treo` đang neo vào lời gọi cũ.
4. **L2**, `.claude/dev/launcher_agy_run_test.py`: tiến trình giả `_P` không có handle Windows nên `lenh_run` ném `AttributeError` ở bước cho con chạy tiếp. Sửa ca giả, không sửa launcher để chiều ca giả.

## ngoai_pham_vi

- `_chay_agy_doctor` và `_chay_thu_agy_api` vẫn sinh con chạy ngay rồi mới gán Job Object. `thu-agy-api` vẫn nhận kết quả dọn chỉ từ taskkill khi thiếu job. Hai điểm này có sẵn ở B, không do T1 sinh ra; để packet sau.
- Đồ gá Windows cho các ca đang bỏ qua (#1823, #1824), chẩn đoán runner (#1817), lỗi `r1122`.
- Không sửa harness M3, `packet_loop.py`, ADR, workflow hay chính sách bỏ qua ca. Không LIVE, không deploy.

## nghiem_thu

Mọi tiêu chí đo trên T mới. Không dùng lại số của T1 hay của bản ghép thử. Mỗi lượt lặp là một lần `--lap-ca <ID> --lan 1`; giữ stdout, stderr, rc, nhật ký và `run.json` của mọi lượt, kể cả lượt đỏ. H và F hiểu như r1: H là `runner.build_env` của harness r7e với Python venv, F là Python hệ thống với PATH đầy đủ.

- **A1** r1252, t62, r927 mỗi ca 20 lượt ở H và 20 lượt ở F trên DESKTOP-T9R33P2. r1252 và t62 phải 20/20 qua. r927 phải 20/20 bỏ qua ở đúng nhánh sau kiểm effort, đúng nguyên văn lý do ghi ở r1. ĐỎ khi có bất kỳ lượt nào khác.
- **A2** Đổi kỳ vọng `xhigh` thành `low` làm r927 đỏ `TinHieuChotCa` ở H và F. ĐỎ khi đột biến vẫn qua, hay chết vì lỗi khác.
- **A3** Các đột biến A3 của r1 bị giết đúng ca đích bằng `TinHieuChotCa`: xoá `snapshot_ket_qua`, bỏ gán job (H và F), trả 124 khi còn hậu duệ, gỡ cfg venv (H). ĐỎ khi một đột biến sống hay chết ở ca khác.
- **A4** Trọn `launcher_test.py` trên Linux ở B và T, cùng máy, có nhật ký. ĐỎ khi mất ID của B, có ID đỏ hoặc bỏ qua mới, hoặc nhật ký thiếu dòng kết thúc.
- **A5** Một cặp Windows B rồi T, cùng máy, cùng một lệnh, đủ ID: trọn `launcher_test.py`, và ba bộ `launcher_agy_test.py`, `launcher_agy_run_test.py`, `launcher_agy_api_test.py`. Báo bảng từng ID. Cách đọc ở mục dưới. ĐỎ khi thiếu ID, có ID đỏ mới, có ID chuyển từ qua sang bỏ qua, hay một bộ agy không in đủ dòng `N/N ca QUA · M/M dot bien GIET`.
- **A6 · F-08** Như A6 của r1, gồm đối chứng timing: `between` 124 khi không có hậu duệ mới và cây đã chết, `masked` 125, `held` 124, mỗi loại 3 lượt. Đột biến bỏ kiểm hậu duệ mới phải làm ca r1813 đỏ.
- **A7 · F-09** Như A7 của r1: không phát tín hiệu theo PID vào cây lạ khi khoá mẹ lệch, có job rỗng, job lỗi hay không có job. Đột biến bỏ đối chiếu khoá và bỏ ghim handle phải làm ca r1813 đỏ.
- **A8 · L1, L2**
  - Ca mới trong `launcher_agy_test.py` đỏ ở chốt của chính nó khi: gọi lại `_giet_windows` không khoá; hoặc bỏ nhánh dừng mẹ khi không đo được khoá.
  - Trên Windows thật, gọi `_chay_agy_doctor` với con ngủ 12 giây, hạn 1 giây, `_job_windows` trả `None`, 3 lượt có khoá và 3 lượt với `_khoa_danh_tinh` trả `None`: con phải đã thoát khi hàm trả về. ĐỎ khi còn một lượt con sống. Phép đo này trên B ghép T1 chưa vá phải ra "con còn sống", nếu không thì phép đo không có răng.
  - `launcher_agy_run_test.py` chạy hết trên Windows. ĐỎ khi dừng giữa chừng, như ở B ghép T1 chưa vá.
- **A9 · ghép đúng** Với hai tệp của T1, tập dòng `+/-` của `B..T` bằng tập dòng `+/-` của `deda408b..T1`, trừ phần L1 trong `_chay_agy_doctor`. `python scripts/tl.py --selftest` ở T không có ca đỏ nào ngoài các ca đỏ ở B cùng môi trường; `git diff --check B T` rc=0. ĐỎ khi có dòng khác ngoài phần trừ. Gate selftest N/N trước khi đẩy vẫn theo PROTOCOL §12, không thay bằng tiêu chí này.

## Cách đọc số đo Windows

- Đo ngày 21-12-2026 trên nền cũ có 111 ID bỏ qua ở cả hai bên. Cả 111 ID đều qua trên Linux ở bản ghép thử (đo 24-12-2026). Trong đó có 14 ID mà [review #1817](https://github.com/ducthangho/tra-luat/blob/4fd0656ad0af3aa6c275e5317f599ec6d278125b/ops/reviews/wp1817-r2-g1-ma1/blocked-cases.md) nêu là thiếu đồ gá Windows, không phải ca chỉ có trên POSIX.
- Vì vậy M3(a) và cổng K6 sẽ không xanh kể cả khi A5 đạt. Đặc tả này không nới M3, không coi bỏ qua là qua, không dùng M3(a.1) của #1748, và không bớt ID khỏi báo cáo Windows để cổng xanh.
- Khi A5 đạt, phiên trình chủ kho bảng từng ID: kết quả ở B, ở T, lý do bỏ qua, kết quả Linux của cùng ID trên đúng T, và đánh dấu 14 ID trên cùng các ID mà review #1823 đã nêu. Chủ kho quyết có miễn K6 cho đúng SHA hay không (E2). Không miễn thì packet dừng ở `blocked`.
- Trước khi đo: khoá máy rỗng, ổ C và F mỗi ổ trống từ 5 GiB, bộ nhớ còn cấp phát được từ 4 GiB liên tục 5 phút, thư mục tạm ở F, dựng thử venv kèm pip thành công một lần. Thiếu điều kiện thì chưa đo. Ghi tài nguyên trong suốt lượt.
- Mỗi cặp A5 cần chủ kho cấp suất (E2). Cặp hỏng vì tài nguyên được giữ nguyên trong hồ sơ, không ghép với cặp khác.

## nang_tran

```yaml
nang_tran:
  ai_nang: ducthangho
  can_cu: "git diff --numstat của bản ghép thử so với nền có 3462ce95, đo 24-12-2026 02:06 giờ Việt Nam: 4 tệp, +535/-48. Riêng T1 là +510/-43. Phần thêm chỉ sinh ra khi ghép T1 với mã agy mới, tách ra trước hay sau đều để master hỏng trên Windows. Chừa 25 dòng cho vá sau review."
  tran_cu: {tep: 6, dong_them: 450}
  tran_moi: {tep: 6, dong_them: 560}
```

Khối này có hiệu lực khi chủ kho duyệt băm đặc tả, và được chép vào lease. Không đổi trần vòng review, lời gọi hay revision.

## luat_dung và pham_vi_e

- Điểm dừng có sẵn: PROTOCOL §4, §5, §12; ADR-0053; ADR-0055; ADR-0057, ADR-0058, ADR-0059 (khoá và tải máy); ADR-0060 M3 đến M9; ADR-0068; ADR-0069 Q2 đến Q4.
- **E2**: duyệt băm và `nang_tran`; cấp lease; suất đo A5; máy Windows offline quá hạn; quyết K6, và K3 khi connector Codex hết quota. Mỗi lần hỏi nêu mức đã dùng, còn thiếu gì và để làm gì.
- A5 đỏ ở ca ngoài mục tiêu, như `r1122`: dừng, giữ hồ sơ, trình E2. Không vá thêm vào packet này.
- `pham_vi_e`: không chạm E4, E5. Duyệt merge theo ADR-0060 M7, neo SHA.
- Không ghi mã vào nhánh của packet trước khi lease hợp lệ. Trước khi cấp lease, quét người giữ cho cả bốn tệp. Merge xong thì rút lease ngay sau dọn đợt 1 theo ADR-0070.

## hinh_dang_ke_thua

- Bộ đếm tính theo `packet_id`, r2 không đặt lại: review mã đã dùng 2 trên 5 vòng (ma/1 `changes_requested`, ma/2 `approve`), Codex review 0. Lượt kế là ma/3, có `doi_chieu` với ma/2.
- `phong-thu-giet-windows-sot-hau-due`: mang 2 lần từ wp1803 (ma/2, ma/5), chưa xuất hiện ở wp1813. Lần xuất hiện kế là lần ba, cần mục sổ `xet_lai_cach_lam` theo ADR-0069 Q4.
- `giet-anh-chup-windows-khong-doi-chieu-khoa-me`: một lần ở wp1803 ma/5, một lần ở wp1813 ma/1; ma/2 đã đóng.
- `kiem-thu-va-dot-bien-bo-sot-nhanh-khong-job`: một lần ở ma/1; ma/2 đã đóng. L1 gần với lớp này: ca cũ không bắt được nhánh thiếu job của `doctor`.
- L1 và L2 do phiên soạn tự tìm khi ghép thử, chưa phải finding của lượt review nào.

## chua_do_duoc

- Mọi tiêu chí A1 đến A9 trên T mới. OID của B. CI, `full_mutant_audit` và connector.
- Nhánh L1 không đo được khoá chỉ mới chạy bằng hàm giả trên Linux, chưa chạy trên Windows thật.
- Nguyên nhân `r1122` đỏ ngày 21-12-2026. Chi phí của các lượt Antigravity.

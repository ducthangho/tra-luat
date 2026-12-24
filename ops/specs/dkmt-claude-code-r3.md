tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
---
kieu: dac_ta_packet
packet_id: dkmt-claude-code
revision: 3
packet_issue: 1870
trang_thai: nhap   # đóng băng khi review độc lập approve VÀ chủ kho duyệt băm kèm khối nang_tran ở mục 7
---

# dkmt-claude-code r3 — skill điều khiển máy tính chạy tốt trong Claude Code

> **Đặc tả này viết SAU mã.** Mã ở PR #1863 đã xong và đã qua bốn lượt review trước khi có đặc tả. Chủ kho cho lập bổ
> sung ngày 24-12-2026 ("Miễn K3, cho lập bổ sung và review đặc tả"). Nó mô tả ứng viên đã có để cổng và người duyệt có
> chỗ neo; nó không chứng minh mã từng được làm theo một đặc tả đóng băng trước. Nó không cấp quyền ghi và không duyệt merge.

- `executor`: `claude` (subscription).
- `reviewer_provider`: `google_antigravity`; `model_family: gemini`; `execution_surface: antigravity`;
  `transport: machine/local` (`launcher.py run` và `agy_route.py exec` trên máy ASUS); model yêu cầu `gemini-helium-high`.
- `nguon_cap_viec`: yêu cầu trực tiếp của chủ kho trong phiên Claude Code ngày 23-12-2026, tiếp theo PR #1844. Không có
  dòng kế hoạch. Lời ấy **chưa có URL bền**; chỗ ghi lại gần nhất là Issue #1870 và mô tả PR #1863.
- `review_class`: `sensitive` (đo bằng `_tinh_lop_tu_write_set` trên 19 đường dẫn, 24-12-2026).
- `immutable_baseline`: `72a409fc6b83d89cae023f547bcf449ad2facd66`.
- `reviewed_candidate`: `0536f52d0053aafc4b93b814699b61cf2d4dfcb2`.
- `environment`: phát triển trên Linux (cloud); đo thêm trên Windows (ASUS).

## 1. Phép đo nền (baseline `72a409f`)

| đo gì | kết quả | đo lúc, bằng gì |
|---|---|---|
| Claude Code đọc skill ở `.claude/skills` | baseline chỉ có bản ở `.agents/skills`, nên phiên trong kho dùng plugin 4.0 cũ | `git show 72a409f:.claude/skills/dieu-khien-may-tinh/SKILL.md` rc 128 |
| container cloud mới, từ lúc gọi tới kết quả đầu tiên | khoảng 33 s, trong đó build Rust 30 s (một lần đo) | 23-12-2026; không lưu log, giờ chính xác không còn |
| ASUS gọi chính nó, cả lệnh `dkmt-router` | 529–1596 ms, vòng qua relay | 23-12-2026, ép relay trên bản `f0649f2`; không lưu log |
| bộ test của ứng viên chạy trên mã baseline | Linux 177/1608 ca đạt; Windows 176/1596 ca đạt | Linux 24-12-2026 (giờ không lưu); Windows 03:26Z 24-12-2026, lượt ở N10 |
| phản hồi lỗi mang tên máy khác | bị coi là "chưa chạy" rồi chuyển kênh | các ca `wrong_pc:*` đỏ trên baseline |

## 2. Quyết định đã chốt

| mã | quyết định | ai |
|---|---|---|
| Q1 | Kiểm danh tính máy ở một hàm duy nhất trong mỗi bộ định tuyến, thay vì vá từng đường gọi. Lý do: lớp `danh-tinh-may-bi-bo-qua-tren-phan-hoi-loi` lặp ở ba lượt review. | phiên |
| Q2 | Đường tắt loopback cần đủ ba điều: tên máy khớp hoàn toàn, tệp trạng thái do chính máy ghi, cổng tự xưng đúng tên trước khi nhận khóa. | phiên |
| Q3 | Không chống tiến trình cục bộ cố tình giả tên máy; không kiểm chủ sở hữu hay symlink của tệp trạng thái. Máy đích là máy một người dùng. | phiên |
| Q4 | Miễn bốn P3 `r4:E1`–`r4:E4` và mốc K3 cho đúng ứng viên trên. | chủ kho, PR #1863 comment 8017427355 (chép ở mục 12) |

Ký hiệu: `r4:E1`–`r4:E4` là finding P3 của lượt review mã 4. `E1`–`E5` đứng một mình là danh sách đóng của `ADR-0067`.

## 3. `write_set`

Thư mục gốc của 18 đường dẫn đầu là `.agents/skills/dieu-khien-may-tinh/`:

1. `.agents/skills/dieu-khien-may-tinh/.gitignore`
2. `.agents/skills/dieu-khien-may-tinh/SKILL.md`
3. `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md`
4. `.agents/skills/dieu-khien-may-tinh/references/setup.md`
5. `.agents/skills/dieu-khien-may-tinh/rust/common/netroute.rs`
6. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
7. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/config.rs`
8. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/doctor.rs`
9. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/http_pool.rs`
10. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/main.rs`
11. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/mcp_stdio.rs`
12. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/router.rs`
13. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/ui.rs`
14. `.agents/skills/dieu-khien-may-tinh/scripts/build-rust.sh`
15. `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs`
16. `.agents/skills/dieu-khien-may-tinh/scripts/dc-router.py`
17. `.agents/skills/dieu-khien-may-tinh/scripts/dkmt`
18. `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py`
19. `.claude/skills/dieu-khien-may-tinh/SKILL.md`

Đặc tả và lease không nằm trong PR #1863; thêm chúng vào đó sẽ đổi SHA đã review.

## 4. `ngoai_pham_vi`

- `r4:E1`–`r4:E4` (P3 đã miễn). Để PR sau.
- `scripts/devtunnel-host.ps1` (`Test-McpHealth`) gửi khóa trước khi hỏi tên cổng. Cùng lớp `xac-minh-cong-loopback`,
  có từ baseline, chưa sửa. Để PR sau.
- Đường tắt loopback cho `dc-mcp-server.mjs`; `dkmt-router mcp-stdio` đã có.
- Cài lại `dkmt-hostd` trên từng máy, gỡ plugin 4.0 trên claude.ai: việc của chủ kho sau merge.

## 5. `muc_tieu`

1. Claude Code trong kho nạp bản mới (tệp 2, 4, 19).
2. `dkmt` trả lời ngay bằng `dc-router.py` khi chưa có bản Rust, và build ở nền qua `build-rust.sh --router-only` (chỉ
   build bộ định tuyến, không chép vào `scripts/`); bản Rust chỉ được dùng khi khớp mã nguồn; trình build không nhận
   khóa của phiên (tệp 1, 14, 17).
3. Máy gọi chính nó đi loopback theo Q2, ở bản Python và bản Rust, kể cả `dkmt-router mcp-stdio` (tệp 5, 7, 11, 12, 16;
   tệp 8 và 13 đổi theo vì `read_host_state` chuyển sang `config.rs`).
4. Câu trả lời mang tên máy khác dừng ở mọi kênh và mọi mã HTTP, ở bản Rust, Python và máy chủ MCP Node; bản Node đọc
   thân không phải JSON thành `null` thay vì ném lỗi, để vẫn xét được tên máy (tệp 8, 9, 11, 12, 15, 16).
5. Không gửi khóa tới cổng loopback chưa xưng đúng tên, ở bộ định tuyến, `doctor` và `dkmt-hostd` (tệp 5, 6, 7, 8, 16).
6. Bản Rust và Python cho cùng kết quả và mã thoát (tệp 10, 12, 16); `sanitize_text` của bản Rust chỉ che giá trị bí mật
   dài từ 4 ký tự, như bản Python (tệp 7).
7. Tài liệu khớp hành vi, trừ `r4:E4`; ghi thêm rằng không dùng đích `musl` (tệp 2, 3, 4, 19).
8. Có bộ test cho các mục tiêu 2–7, trừ các phần liệt kê ngay dưới bảng tiêu chí ở mục 6 (tệp 18, và unit test Rust ở tệp 6).

## 6. `nghiem_thu`

Lệnh chung cho N2–N8: `python3 scripts/test_dkmt.py --router <dkmt-router>`, chạy từ thư mục gốc của skill, đòi `N/N`, rc 0,
**không** có `--python-only` và log **không** có dòng `SKIP` nào (thiếu `node` thì 144 ca `node-mcp` bị bỏ mà rc vẫn 0).
Tên ca viết theo dạng `<bản>:<ca>`.

| # | mục tiêu | tiêu chí | đỏ khi |
|---|---|---|---|
| N1 | 1 | kiểm tay, không nằm trong lệnh chung: `.claude/skills/dieu-khien-may-tinh/SKILL.md` tồn tại; frontmatter đọc bằng YAML có `name` và `description`; mọi đường dẫn `.agents/skills/…` trong tệp có thật | xóa tệp, hỏng frontmatter hoặc trỏ tới đường dẫn không có |
| N2 | 2 | 10 ca `launcher:*` đạt (chỉ chạy trên POSIX), gồm `first_call_does_not_wait`, `changed_source_is_not_served_by_old_binary`, `build_never_sees_keys` | `dkmt` chờ build, dùng bản cũ, hoặc truyền khóa cho build |
| N3 | 3 | `py:` và `rust:` của `used_local`, `other_pc`, `state_of_other_pc`, `forced_devtunnel`, `disabled`, `dead_port` đạt | bỏ một điều kiện của Q2, hoặc bỏ công tắc |
| N4 | 3 | `refused_then_relay_once` và `lost_reply_is_exit_4:*`: chỉ gửi lại khi chắc chắn chưa chạy; mất phản hồi trả mã `4` | gửi lại sau khi mất phản hồi |
| N5 | 4 | 1512 ca `wrong_pc:*` đạt: `py` và `rust` mỗi bản 8 đường, `rust-mcp` 3 đường, `node-mcp` 2 đường, mỗi đường 72 ca. Lệnh `call`: mã `3`, MCP `-32003`, không kênh nào khác nhận lệnh. `list_devices`: mã `0`, máy ấy ghi `blocked-wrong-pc` hoặc `Misconfigured (Wrong PC)` | một đường bắt lỗi này như lỗi thường: đổi lớp cha của `WrongPc` trong `dc-router.py` từ `BaseException` sang `IdentityConfigError` làm đỏ 432 trong 720 ca `wrong_pc` của `py` và `node-mcp` (`--python-only`, 03:39Z 24-12-2026) |
| N6 | 5 | `port_owner:*`, `port_taken_by_*` ở cả `py` và `rust`; `doctor_checks_who_answers` chỉ có ở `rust`; `health_probe_sends_the_secret_only_to_a_bridge` của `dkmt-hostd` chạy bằng lệnh của N9 | gửi khóa trước khi hỏi tên |
| N7 | 6 | `health:*`, `help_and_version` đạt ở cả hai bản trên hai nền; `relay_401_renews_the_token_once` đạt ở cả hai bản, chỉ trên POSIX | một bản trả trạng thái hay mã thoát khác bản kia |
| N8 | 7 | `docs:loopback` đạt | đổi hạn 0,75 s trong mã; hoặc bỏ hạn ấy, tên công tắc hay mã lỗi khỏi tài liệu. **Không** đỏ khi chỉ đổi tên công tắc trong mã; N3 ca `disabled` bắt việc đó |
| N9 | 8 | `cargo test --locked` của `dkmt-router` và `dkmt-hostd` rc 0 | một ca đỏ |
| N10 | 3–8 | Windows theo `ADR-0060` M3 (diff là `required` vì chạm `*.sh`): baseline và ứng viên chạy trên **cùng máy, trong cùng một lệnh**; mỗi lượt có danh sách ID kèm kết quả; không ca nào bị bỏ hay chưa chạy; mọi ca của ứng viên đạt | ứng viên có ca đỏ, có ca `SKIP`, thiếu danh sách ID, hoặc chạy 0 ca |
| N11 | 2 | đo tay, trên một bản chép của skill với `HOME` trống: `bash scripts/build-rust.sh --router-only --no-daemon` rc 0, tạo `~/.dkmt/bin/dkmt-router`, không tạo `dkmt-hostd`, không thêm tệp nào vào thư mục skill | build cả `dkmt-hostd`, hoặc chép vào `scripts/` |
| N12 | 6 | đo tay: chèn tạm một unit test vào bản chép của `config.rs`, đòi `sanitize_text` giữ nguyên bí mật 3 ký tự và che bí mật 4 ký tự | đổi `s.len() >= 4` về `!s.is_empty()` |
| N13 | 7 | đo tay: `references/devtunnel.md` có đúng một dòng dặn không dùng đích `x86_64-unknown-linux-musl` | xóa dòng ấy |

N11–N13 **không có ca test tự động trong kho**: `launcher:*` thay `build-rust.sh` bằng một bản giả, không ca nào gọi
`sanitize_text` với giá trị ngắn hơn 4 ký tự, và `docs:loopback` chỉ đọc mục loopback. Ai sửa các chỗ ấy về sau sẽ không
bị bộ test chặn. Phần tài liệu còn lại của mục tiêu 1 và 7 (tệp 2, 3, 4, 19 ngoài mục loopback) cũng chỉ được kiểm bằng
review; tệp 1 (`.gitignore`) không có phép đo.

N10 không phủ những gì chỉ chạy trên POSIX: mọi ca `launcher:*` (mục tiêu 2) và `relay_401_renews_the_token_once`. Ứng
viên không có ca đỏ nên `ADR-0060` M3(b) và M3(c) không kích hoạt.

Trạng thái trên ứng viên `0536f52`, đo ngày 24-12-2026:

| tiêu chí | kết quả |
|---|---|
| N1 | đạt, 03:38Z: tệp có, frontmatter đủ hai khóa, 2/2 đường dẫn có thật |
| N2–N8, Linux, có `node` | 1608/1608 ca, 0 `SKIP` (giờ không lưu) |
| N9, Linux | 29/29 ca `dkmt-router`, 18/18 ca `dkmt-hostd` (giờ không lưu) |
| N10, Windows, máy ASUS, 03:26–03:31Z, `node` v24.18.1 | baseline 176/1596 ca đạt; ứng viên 1596/1596 ca đạt, 0 `SKIP`; cargo 29/29 và 18/18. Hai bản dùng cùng `test_dkmt.py` của ứng viên. Danh sách ID: `cand.tsv` sha256 `89d8ad13ac3f1f51ed7bafbfa3a4de626a1ac60167155459cda4bd52864d6409`, `base.tsv` sha256 `8e9967791ea402b2f7ce7fd8f10926d4212ddbc4d3bf9fd6765951022d4b042c` |
| N11 | đạt trên Linux, 03:51Z: rc 0, chỉ có `dkmt-router`, 0 tệp mới trong thư mục skill |
| N12 | đạt trên Linux, 03:51Z; đột biến ở cột "đỏ khi" làm ca đỏ |
| N13 | đạt, 03:51Z: 1 dòng |

`test_dkmt.py` tự nó chỉ in ca đỏ và tổng; danh sách ID của N10 do một lớp bọc ghi kết quả từng ca, không sửa bộ test.

Giới hạn đã biết của N6: đột biến cho bản Python nhận cổng khai hai tên máy (`names.pop()` khi có nhiều tên) chỉ bị bắt ở 3
trong 6 hạt giống (`PYTHONHASHSEED` 0–5, lần lượt sống, sống, chết, chết, sống, chết; 03:38Z 24-12-2026). Mã của ứng viên
đúng; ca test này yếu. Để PR sau.

## 7. `nang_tran`

Diff thực tế vượt trần kích thước `sensitive`. Khối dưới là **đề nghị**, chưa có hiệu lực cho tới khi chủ kho duyệt.

```yaml
nang_tran:
  ai_nang: CHUA_CO   # chờ chủ kho ducthangho duyệt
  can_cu: >
    git diff --numstat 72a409f 0536f52 = 19 tệp, 1813 thêm, 707 xóa. Trong đó 652 dòng thêm là test. Mã đã viết xong trước
    khi có đặc tả. Tách bây giờ phải review và đo lại từng phần, trong khi quy tắc danh tính máy phải đổi cùng lúc ở ba bộ
    định tuyến để chúng không lệch nhau.
  tran_cu: 6 tệp / 450 dòng thêm
  tran_moi: 19 tệp / 1813 dòng thêm
```

Kích thước diff không nằm trong bốn trục của `ADR-0069` Q2, nên khối này đi theo `ADR-0053`; Q3 của `ADR-0069` không cấm nó.

## 8. `luat_dung`

- Điểm dừng của `docs/PROTOCOL_DA_PHIEN.md` §12 và `ADR-0069` Q2–Q4, dẫn chứ không chép.
- E2: chủ kho duyệt khối `nang_tran`. Đã dùng 19 tệp và 1813 dòng thêm; trần 6 và 450; vượt 13 tệp và 1363 dòng.
  Để khỏi tách một PR đã xong mã và bốn lượt review (`can_cu` ở mục 7).
- E4: chủ kho duyệt băm đặc tả (mục 9), và sau đó duyệt merge (mục 12).

## 9. `pham_vi_e`

E5: không chạm; diff không sửa danh sách thẩm quyền, mã cổng lease hay cổng merge. E4: khai là **chạm** theo hướng chặt,
vì packet đổi cách chương trình gửi khóa điều khiển máy và chạy lệnh trên máy khác; `ADR-0067` dặn không rõ thì coi là
thuộc. Vì vậy đặc tả chờ chủ kho duyệt băm; phiên không tự đóng băng.

## 10. `hinh_dang_ke_thua`

Không phải packet khắc phục, nhưng bốn lượt review mã đã chạy trước đặc tả. Các lượt không approve là 1, 2 và 3:

| lớp | lượt xuất hiện khi chưa approve | số lần |
|---|---|---|
| `danh-tinh-may-bi-bo-qua-tren-phan-hoi-loi` | 1, 2, 3 | 3 |
| `dkmt-phan-tich-lenh-va-build` | 1, 2, 3 | 3 |
| `test-khong-du-rang` | 1, 2, 3 | 3 |
| `tai-lieu-lech-hanh-vi` | 1, 2, 3 | 3 |
| `xac-minh-cong-loopback` | 1, 2, 3 | 3 |
| `rust-python-lech-hanh-vi` | 1, 3 | 2 |
| `khoa-lo-ra-ngoai` | 1 | 1 |

Đếm theo `ADR-0069` Q4 mục 1 và Q5 ràng buộc 1: finding cũ mà lượt sau gán nhãn khác `ĐÃ VÁ THẬT` cũng là finding của lượt
sau. Vì vậy `xac-minh-cong-loopback` có mặt ở lượt 3 (`F1 — VÁ HỜ`, `N2 — CHƯA VÁ`), dù lượt ấy không liệt kê lại nó trong
các phát hiện `D1`–`D6` và bảng lớp của lượt 4 chỉ đếm 2.

Năm lớp đầu chạm ngưỡng xét lại của `ADR-0069` Q4 ở lượt 3. Cách làm đã được đổi trước lượt 4 (Q1, bảng lệnh của `dkmt`,
bảng test chung, một chỗ mô tả loopback, kiểm chặt câu trả lời khi hỏi tên cổng), và lượt 4 approve với bốn P3.

## 11. `chua_do_duoc`

- Bằng chứng CI đủ mốc theo protocol §10.2.2 (mốc định nghĩa workflow cần GraphQL).
- Bản ghi `verdict_lop.v1` của lượt review mã 1–4 **chưa có**. Lập được từ verdict gốc còn lưu, với `luc` là giờ thật của
  từng lượt.
- Mục sổ `xet_lai_cach_lam` cho lượt 3, của cả năm lớp ấy, **chưa có và không lập bù đúng chuẩn được**: `ADR-0069` Q6 vế 4 đòi comment ấy ra
  đời trước lượt 4, mà lượt 4 đã xong. Đặc tả và dòng khai `ADR-0069` cũng chỉ có sau lượt 4. Ghi nhận là thiếu sót thủ
  tục, không ghi lùi ngày. `ADR-0069` tự khai luật này hiện là kỷ luật, chưa có cổng.
- Connector Codex không review được trên ứng viên (hết hạn mức, 02:17Z 24-12-2026).
- Một lượt chạy riêng ứng viên trên ASUS trước đó (1596/1596) không giữ khóa máy theo `ADR-0057`; không dùng làm bằng chứng.

## 12. Điều người duyệt merge cần biết

`ADR-0060` áp mặc định theo `ADR-0062` N1, nên đặc tả không khai dòng `dieu_kien_merge`. Trạng thái các mốc của
`packet_loop.py kiem-merge` cho `0536f52`, lúc soạn r3. Lệnh ấy **chưa chạy trọn**; riêng K2b, K6 và K7 đã đo
bằng cách gọi hàm tương ứng trong `packet_loop.py` của `origin/master` lúc 03:51Z 24-12-2026:

| mốc | cần gì | trạng thái |
|---|---|---|
| K0 | `--base` là tổ tiên của head và của `origin/master`, khác head; đầu PR đúng SHA | với base `72a409f`: cả ba vế đạt, đo bằng git lúc 03:51Z |
| K1 | đặc tả đúng băm, đọc từ `spec_ref: refs/heads/<nhánh>@<oid40>` ghi trong lease (`ADR-0063`), ngoài PR #1863; chạy trong clone đầy đủ (không nông) có `origin/master` mới | chờ duyệt băm và lease |
| K2 | CI của đúng SHA | gate run 51439659961: 39/39 job xanh; chưa gom đủ mốc §10.2.2 |
| K2b | làn G5; tự chạy khi K2 đạt | hàm của cổng trả `du` trên run ấy, tức G5 chạy đủ |
| K3 | connector Codex | chủ kho đã miễn |
| K4 | review offline approve, dạng máy đọc được | lượt 4 approve trên đúng SHA nhưng dòng cuối là `VERDICT: approve`, khác `KET_LUAN: approve` mà cổng đọc |
| K5 | bốn P3 được miễn bằng một dòng `mien_p3` khớp đúng tập ID | đã có dòng `E1,E2,E3,E4`; khớp khi truyền `--p3-offline` với đúng bốn ID ấy. Slug, lý do và hướng xử lý mà `ADR-0060` M1 đòi nằm ở comment 8017303189 |
| K6 | Windows; hàm của cổng xếp diff là `required` | số đo ở N10; cần chuyển thành tệp cho `--windows-json`. Cổng chỉ đọc lượt của ứng viên; lượt baseline của M3 phải kiểm tay bằng `base.tsv` |
| K7 | `full_mutant_audit` | không bắt buộc: hàm của cổng trả "không chạm" vùng `ADR-0060` M9 |

Hai dòng đang có trong comment 8017427355, nguyên văn:

```text
mien_cong: 0536f52d0053aafc4b93b814699b61cf2d4dfcb2 K3 — connector Codex báo hết hạn mức review, chủ kho miễn mốc connector cho SHA này
mien_p3: 0536f52d0053aafc4b93b814699b61cf2d4dfcb2 E1,E2,E3,E4
```

K4 có hai đường. Đường miễn thuộc E2 nên chủ kho quyết; không miễn thì đi đường thứ hai:

- **Miễn K4** (thuộc E2: thiếu điều kiện mà chỉ chủ kho cho được). Cổng chỉ đọc một comment, nên lời miễn mới phải chứa lại cả
  hai dòng trên, với danh sách mốc `K3,K4`. Nội dung review vẫn có: lượt 4 đã approve trên đúng SHA.
- **Review mã thêm một lượt** đúng dạng. Đó là vòng 5 trên trần 5 của `ADR-0069` Q2. Không approve mà còn cần vòng nữa thì
  packet phải tách theo Q3; trần này không nâng được. Nếu lượt ấy dùng `verdict_lop.v1`, ID của P3 đổi thành
  `offline:<id>` và dòng `mien_p3` phải viết lại; khi ấy không truyền thêm `--p3-offline`, vì cổng gộp cả hai tập.

Miễn K4 không miễn mốc nào khác, và không lời miễn nào ở đây là duyệt merge. Vì packet chạm E4 (mục 9), `ADR-0067` quyết
định 4 đòi chủ kho duyệt merge neo đúng SHA `0536f52d0053aafc4b93b814699b61cf2d4dfcb2`; phiên không được tự merge.

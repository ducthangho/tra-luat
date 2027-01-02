# wp1642-hop-thu r1 — Phong bì bàn giao và hộp thư, không kèm lệnh đăng

tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587

- `packet_id`: `wp1642-hop-thu`, revision 1, generation 1
- `packet_issue`: chưa có. Mở sau khi chủ kho duyệt MCR-1642-55; số Issue ghi vào lease và comment kích hoạt.
- `nguon_cap_viec`: `ops/missions/mission-1642-r54.yaml`, packet `wp1642-hop-thu`. Thay cho wp1643 đã huỷ.
- `review_class`: `sensitive`
- Nền: `00e216565654515ce00e8fbd8f8046323ea84d82` (đầu master lúc 04:22Z ngày 02-01-2027). PR nhắm `mission/1642/integration`.

## Cam kết

Một sự kiện là một phong bì bất biến, định danh bằng `(repo, issue, event_id)`.

1. Phong bì đi bằng tệp hay qua Issue đều cho bên nhận cùng nội dung và cùng `sha256`, thứ tự hai kênh không đổi kết quả.
2. Nhận một phong bì nhiều lần, từ một hay hai kênh, hộp thư chỉ có một bản ghi và `inbox` chỉ trả một việc.
3. Hai phong bì khác nhau của cùng sự kiện là mâu thuẫn. Cả hai được lưu. Từ lúc đó mọi lần nhận sự kiện ấy đều bị từ chối.
4. Công cụ chỉ báo đã nhận sau khi đã ghi xong bản ghi.

Công cụ **không đăng** lên Issue và **không hứa** Issue chỉ có một comment. Người gửi đăng tệp phong bì bằng `gh api`. Mất phản hồi thì đăng lại đúng tệp ấy; comment thừa vô hại theo cam kết 2.

## muc_tieu

1. `ops/ban_giao.py`: ba lệnh. `prepare` ghi tệp phong bì. `receive` lưu phong bì nhận trực tiếp rồi mới báo `received`. `inbox` đọc mọi trang comment của một Issue, lưu phong bì vào hộp thư, trả các việc của đúng vai.
2. `ops/ban_giao.py`, luật đọc Issue: chỉ nhận comment của người trong `--actor` và bắt đầu bằng dấu hiệu phong bì. Comment ấy đã bị sửa, sai địa chỉ, sai mã số hay sai cú pháp thì cả lệnh dừng và không lưu gì. Phong bì ghi địa chỉ của repo hay Issue khác thì bỏ qua.
3. `ops/ban_giao.py`, luật ghi tệp: bản ghi xuất hiện trọn vẹn hoặc không xuất hiện, không bao giờ đè lên nội dung khác. Ghi lỗi, kể cả lỗi hai lần liên tiếp, thì báo đúng lỗi gốc và không để lại tệp tạm.
4. `ops/ban_giao_test.py`: bộ thử cho các mục trên.
5. `.claude/skills/work-packet/SKILL.md`: bốn lệnh mẫu chạy được. `.agents/skills/work-packet/SKILL.md`: con trỏ tới mục ấy.
6. `.github/workflows/ci.yml` chạy bộ thử ở bước riêng. `.claude/dev/ci_dang_ky_test.py` đăng ký nó.

## write_set

```text
.agents/skills/work-packet/SKILL.md
.claude/dev/ci_dang_ky_test.py
.claude/skills/work-packet/SKILL.md
.github/workflows/ci.yml
ops/ban_giao.py
ops/ban_giao_test.py
```

```yaml
nang_tran:
  ai_nang: ducthangho
  can_cu: Bản nháp đo được 6 tệp, +450/-1, vừa đúng trần, nên bản vá đầu tiên sau review sẽ vượt. Hai tệp chính là một mã và bộ thử của nó, không tách được. Có hiệu lực khi chủ kho duyệt MCR-1642-55.
  tran_cu: 6 tệp và +450 dòng (ADR-0053)
  tran_moi: 6 tệp và +600 dòng, chỉ cho packet này
```

## ngoai_pham_vi

- Lệnh đăng, receipt, dấu đã gửi, bằng chứng thời điểm của lần gửi. Đây là nơi sinh bốn trong năm lỗi cuối của wp1643.
- Kho bundle, đăng ký quyền, take/resume, đổi executor: của wp1644 tới wp1647.
- Chống người có quyền ghi vào hộp thư sửa hay xoá tệp bằng tay.

## Giới hạn đã chốt, không tính là lỗi

1. `inbox` không thấy một sự kiện thì không chứng minh được nó chưa được đăng. Danh sách GitHub có thể trễ.
2. Comment bị xoá trước khi đọc thì không để lại dấu vết. Mâu thuẫn chỉ bị phát hiện khi cả hai phong bì đã tới hộp thư hay cùng có trên Issue.
3. Hai tiến trình nhận hai phong bì mâu thuẫn cùng lúc: cả hai được lưu, ít nhất một bên báo lỗi. Bên kia có thể đã báo `received` trước khi mâu thuẫn hiện ra; lần nhận sau bị từ chối.
4. Một comment hỏng hay bị sửa của người được phép chặn `inbox` của Issue ấy cho tới khi comment bị xoá. Chọn dừng thay vì bỏ qua để không im lặng làm mất một lần bàn giao.
5. Sập máy trên Windows: dữ liệu tệp đã xuống đĩa nhưng mục thư mục có thể mất. Nhận lại từ Issue hay tệp gốc.
6. Tiến trình bị giết giữa lúc ghi có thể để lại một tệp `tmp*` trong hộp thư. Tệp ấy không được đọc.
7. Hộp thư phải ở ổ đĩa có hard link. Không có thì lệnh báo lỗi, không báo đã nhận.

## nghiem_thu

Mỗi mục ghi thứ làm nó đỏ. Mục 1 tới 4 chạy trước review; mục 5, 6 chạy sau khi approve, trước khi đẩy; mục 7 sau khi đẩy. Không mục nào cần chạy mã nền, trừ ca đỏ theo ADR-0072 Q3.

1. `python ops/ban_giao_test.py` rc 0 trên Linux và Windows. Ca phải có: byte giữ nguyên qua `prepare` và `receive`; 1, 2 và 120 bản trùng, hai thứ tự kênh; mâu thuẫn về thân, `work_id`, vai, ở từng kênh, kèm một sự kiện đăng sau vẫn được lưu; người lạ, comment rỗng, địa chỉ khác; comment bị sửa và dữ liệu hỏng thì không lưu gì; ghi thiếu byte, ghi lỗi một và hai lần; chết ngay trước khi công bố bản ghi; hai tiến trình ghi cùng lúc, giống và khác nội dung; bốn lệnh mẫu trong tài liệu.
2. Đột biến trên Linux: `python -B wp1642-hop-thu-r1-dot-bien.py <cây> <tạm>` in `DAT`, rc 0. Bản gốc phải xanh và cả 62 đột biến phải đỏ bằng assertion. Đột biến sống, chỉ chết vì lỗi chạy, treo hay mất chỗ sửa đều làm script in `HONG`. Ứng viên đổi dòng mà script neo vào thì cập nhật script cùng lượt và ghi diff vào work order.
3. `doctrine-scan`, `idiom_py_test.py`, `ruff check --select F` trên hai tệp mới, `actionlint .github/workflows/ci.yml`: rc 0.
4. `.claude/dev/ci_dang_ky_test.py` rc 0. Bỏ dòng đăng ký hay bỏ bước CI thì bộ này đỏ.
5. Các phép kiểm của bất biến (a) ở PROTOCOL §12, có selftest trọn bộ; `golden-test`; `release-verify RELEASE_MANIFEST.json --strict`; `ci_phamvi_test.py`.
6. Thử kênh thật, một lần: `prepare` một phong bì có chữ Việt, dòng CRLF và hai dòng trống cuối; đăng hai lần lên Issue của packet bằng lệnh mẫu; `inbox` trả đúng một việc với `sha256` bằng của `prepare`. Lệch `sha256` là đỏ: kênh Issue không giữ nguyên byte.
7. CI Ubuntu và Windows xanh trên đúng head.

Lỗ hổng của bộ thử mà mã vẫn đúng cam kết thì ghi P3, nêu đột biến cụ thể. Lỗi làm sai một cam kết, mất phong bì hay báo đã nhận khi chưa lưu thì từ P2 trở lên. Mức cuối cùng do reviewer định.

## Cách làm

- Executor: Antigravity qua thuê bao, tối đa 3 lượt: một lượt thi công, hai lượt vá. Điểm bắt đầu là bản nháp của phiên điều phối (`wp1642-hop-thu-r1-ban-nhap.patch`, áp lên nền, cho tree `1369b53099ff3f8940ab49d47fa10f8627fdd10c`). Bản nháp là tài liệu tham khảo; Executor đối chiếu từng mục với đặc tả và chịu trách nhiệm về kết quả.
- Codex: tối đa 2 lượt đọc đặc tả trước khi cấp lease, 3 lượt đọc mã tại máy, 1 lượt connector trên PR. Chỉ gọi lượt sau khi cần. Tổng lượt đọc mã là 4, dưới trần của ADR-0069.
- Đặc tả chỉ được đóng băng khi lượt đọc đặc tả approve. Phải sửa thì ra revision mới và trình lại băm.
- Một lần đẩy sau approve. PR giữ nháp cho tới khi đủ điều kiện của ADR-0060.

## luat_dung

- Các điểm dừng của PROTOCOL §12, ADR-0060 và ADR-0069.
- Hết 3 lượt đọc mã tại máy hay 3 lượt Antigravity mà chưa approve: dừng hẳn, không xin thêm lượt (E2, vì bước kế tiếp cần quyền của chủ kho).

## pham_vi_e

Không chạm E4 và E5: không đổi cổng lease, cổng merge, danh sách thẩm quyền, LIVE hay secrets. Đặc tả vẫn cần chủ kho duyệt băm vì nó thay một packet chủ kho đã huỷ.

## hinh_dang_ke_thua

Mang từ wp1643, theo ADR-0069 Q3. Sáu lớp đầu mỗi lớp tính là đã xuất hiện hai lần; xuất hiện lần thứ ba trong packet này là dừng cứng.

| Lớp | Packet này xử lý thế nào |
|---|---|
| `handoff-retry-dedup` | Bỏ lời hứa đăng một lần. Gộp trùng ở bên nhận |
| `handoff-mutation-coverage` | 62 đột biến chạy được, gồm ca hai tiến trình |
| `handoff-receipt-evidence` | Bỏ receipt |
| `handoff-shared-inbox` | Cam kết 1 tới 3 |
| `issue-comment-identity` | Mục tiêu 2 |
| `handoff-write-cleanup` | Mục tiêu 3; có ca ghi lỗi hai lần. Ở wp1643 mới thấy một lần, tính hai cho chắc |

## chua_do_duoc

- Bản nháp chưa chạy trên Windows.
- Kênh Issue thật có giữ nguyên CRLF và dòng trống cuối hay không. Chỉ đo được ở nghiệm thu 6.
- `golden-test`, selftest trọn bộ và CI trên bản nháp.

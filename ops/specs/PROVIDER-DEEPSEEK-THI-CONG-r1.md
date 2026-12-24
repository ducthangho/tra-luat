tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# PROVIDER-DEEPSEEK-THI-CONG r1: DeepSeek làm executor, chỉ soạn bản vá

- `packet_id`: `PROVIDER-DEEPSEEK-THI-CONG`
- `packet_issue`: 1899
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `ops/lease_publish.py` trên write set ở §3, đo 20:05Z 24-12-2026)
- `windows`: `required` (`ADR-0060` M3: chạm `.claude/dev/**`)
- Nền: `origin/master` `679d621a0f2a48bc47a15afc313e052aace76070`. Số đo §1 lấy trên `9e72107b9b027d2e367b0bed6ae0238a442b4428`; giữa hai commit không tệp nào của §3 và không ADR nào đổi (20:12Z 24-12-2026).

Viết tắt: **cổng lease** = `ops/lease_publish.py`; **máy trạng thái** = `.claude/dev/packet_loop.py`; **bộ bốn** = provider, họ model, execution surface, transport.

## 1. nguon_cap_viec

Issue #1899, mở theo lời chủ kho trong chat ngày 24-12-2026: "Mở Issue DeepSeek". Các quyết định đã chốt, cùng ngày, cùng phiên:

| Mã | Quyết định của chủ kho |
|---|---|
| Q1 | DeepSeek chỉ soạn bản vá dạng văn bản, không chạy lệnh |
| Q2 | DeepSeek đứng tên executor trong lease |
| Q3 | Dùng được cho cả packet `sensitive` |
| Q5 | Chỉ giao packet dự kiến thêm tối đa 100 dòng; xem lại sau 3 packet thật |
| Q6 | Chia hai packet: #1899 lo luật và hai cổng; packet sau lo công cụ và biên nhận |
| Q7 | Claude chỉ áp bản vá, chạy test, commit, không sửa chữ nào; sau 2 lần sửa chưa đạt thì dừng và cấp lease mới cho Claude |
| Q8 | Theo `ADR-0045`: chủ kho chỉ định trong từng lease, reviewer là Antigravity, có người đọc lại trước merge |

Phép đo làm căn cứ nằm ở Issue #1899: 14/18 lượt đạt theo lượt chạy ban đầu, 15/18 nếu thay một lượt bị thiếu tài liệu bằng lượt chạy lại; bốn packet sửa nhỏ đạt 12/12.

### Phép đo nền (24-12-2026, UTC)

| Điều đo | Kết quả trên nền | Lúc |
|---|---|---|
| Cổng lease nhận `provider: deepseek` | không, mã 8 "provider không hợp lệ" | 20:07Z |
| Máy trạng thái `init --executor deepseek` | không, mã 2 "provider phải thuộc" | 20:07Z |
| Write set nào được cổng xếp dưới `sensitive` | không có: `_BANG_LOP` chỉ có giá trị `sensitive`, đường ngoài bảng mặc định `sensitive` | 20:05Z |
| Cổng nào kiểm luật `ADR-0045` | không (dòng `ADR-0045` ở §20 protocol ghi "0 cổng") | 20:00Z |
| `record-lease --lease-ref` có gọi cổng lease | có, nên điều kiện mới của cổng lease có hiệu lực ở cả hai nơi | 20:07Z |
| `ADR-0071` trên mọi nhánh của kho | chưa nhánh nào dùng số này (đệm nhánh khớp máy chủ, thiếu 0) | 19:58Z |
| Lease còn hiệu lực giữ một trong sáu tệp của §3 (`ai-dang-giu`, từng tệp, mọi nhánh) | 0 người giữ, mã 0 cả sáu | 20:13Z |
| PR đang mở chạm sáu tệp ấy | #1726 và #1623 (`packet_loop_test.py`), #1185 (hai tệp cổng lease); không PR nào có lease còn hiệu lực trên các tệp ấy | 20:12Z |

Bản thử của §2 đã dựng ngoài kho và chạy bảng ca §6: nền lệch 18 ca, bản thử lệch 0. Đây là lời khai của người soạn; người thi công phải tự chạy lại.

## 2. Hợp đồng

### 2.1 Danh tính
1. Provider mới tên `deepseek`. Bộ bốn duy nhất hợp lệ: `deepseek`, `deepseek`, `api_ban_va`, `machine`. `api_ban_va` nghĩa là gọi API, nhận văn bản, không có công cụ.
2. Lease và state có executor `deepseek` phải khai đủ họ model, surface, transport, như luật đang có cho `google_antigravity`. Lease `role: reviewer` (kể cả reviewer `human`) có `executor: deepseek` phải khai đủ ba trường `executor_*`.
3. Chỉ provider `deepseek` được khai họ `deepseek`. Antigravity, Claude, Codex khai họ ấy thì bị từ chối. `MODEL_FAMILIES` giữ nguyên ba họ, vì đó là tập họ Antigravity phục vụ được.

### 2.2 Vai
4. `deepseek` chỉ giữ vai executor. Từ chối khi: lease có provider `deepseek` với `role` khác `executor`; lease nào có `reviewer: deepseek`; `init` có `--reviewer deepseek`; state có ngữ cảnh lease với reviewer `deepseek`.

### 2.3 Điều kiện của lease executor `deepseek`
5. `du_kien_dong_them`: số nguyên từ 1 đến 100. `true`, chuỗi và số thực bị từ chối.
6. `chi_dinh_executor`: đúng chuỗi `deepseek@ADR-0071`. Đây là vết đọc được bằng máy của việc chủ kho chỉ định, theo `ADR-0045`.
7. `reviewer: google_antigravity`.
8. Ba điều kiện áp cho MỌI lease executor `deepseek`, không rẽ theo lớp review, vì cổng hiện xếp mọi write set là `sensitive` (§1).
9. Lease của provider khác không bị đòi ba trường ấy.

### 2.4 Mã thoát

| Vi phạm | Cổng lease | Máy trạng thái |
|---|---|---|
| Thiếu hoặc sai bộ bốn, mượn họ `deepseek` | 8 | 2 |
| Sai vai | 10 | 4 |
| `du_kien_dong_them` sai | 8 | qua cổng lease, mã 7 |
| `chi_dinh_executor` hay `reviewer` sai | 10 | qua cổng lease, mã 7 |
| `granted_by: deepseek` | 4 (chốt sẵn có) | 7 (chốt sẵn có) |
| State thiếu danh tính executor `deepseek` | không áp dụng | 8 |

Mỗi thông báo từ chối của điều 4 tới 7 phải nêu chữ `deepseek`; điều 5 tới 7 nêu cả tên trường sai.

### 2.5 `ADR-0071`
Tệp `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`, `Trạng thái: Accepted`, dẫn comment chủ kho duyệt băm của đặc tả này. Nội dung bắt buộc:
- a. **Cách làm.** DeepSeek nhận văn bản, trả bản vá; không chạy lệnh, không có quyền vào kho, không đọc tệp ngoài thứ được gửi.
- b. **Ai viết mã.** Phiên Claude áp bản vá nguyên văn, chạy test, commit và gửi lại log. Phiên không sửa nội dung bản vá. Cần sửa tay một chữ thì packet không còn là của DeepSeek: dừng, cấp lease mới cho Claude.
- c. **Số lần gọi.** Mỗi lease tối đa ba lời gọi DeepSeek: một lần soạn, hai lần sửa, tính cả lần sửa sau review. Hết mà chưa đạt thì dừng như điều b.
- d. **Gửi gì.** Gửi kèm mọi ADR mà đặc tả viện dẫn. Vòng sửa chạy mọi ca cũ của tệp test trong write set, không chỉ ca mới. Chỉ gửi nội dung đã có trên kho công khai và log test đã qua `scripts/pkg_secret_scan.py`; không gửi bí mật, hồ sơ dự thảo hay tài liệu nội bộ.
- e. **Cỡ việc.** Trần 100 dòng của §2.3 áp cho số DỰ KIẾN. Dòng thêm thật ghi vào evidence; vượt thì ghi rõ, không tự dừng.
- f. **Điều kiện lease** ở §2.3, và quan hệ với `ADR-0041`, `ADR-0045`: mở thêm một executor ngoại lệ, không đổi mặc định Claude Executor, không tính vào trần 30% của Codex.
- g. **Người đọc lại.** Trước merge có người đọc lại như `ADR-0045`; lượt duyệt merge của chủ kho neo SHA (`ADR-0060` M7) là lượt đọc ấy. Packet DeepSeek không đi đường tự merge của `ADR-0067`.
- h. **Khi nào dùng được.** Không cấp lease `deepseek` cho tới khi packet kế tiếp (công cụ và biên nhận) land. Trước đó cổng biên nhận chưa biết họ `deepseek`, nên `record-review` từ chối, mã 11.
- i. **Xem lại.** Sau ba packet DeepSeek đã land hoặc đã dừng, chủ kho xem lại; trước lần xem lại không cấp lease thứ tư.
- k. **Cổng nào đọc.** Điều 1 tới 9 có cổng. Điều b, c, d, e, g, h, i: 0 cổng lúc land, là kỷ luật cho tới khi packet kế tiếp đưa phần đo được vào công cụ.

### 2.6 `docs/PROTOCOL_DA_PHIEN.md`
- Mục đầu tệp về danh tính Antigravity: thêm một đoạn cho `deepseek` gồm bộ bốn, chỉ vai executor, trỏ `ADR-0071`.
- Bốn danh sách provider của **executor** nhận thêm `deepseek`: `executor:` của Packet (§3.2), `executor:` và `provider:` của Lease (§4), `provider:` của handoff Executor, `executor:` của `successors`. Dòng `model_family:` của Lease và của handoff Executor nhận thêm `deepseek`.
- Danh sách provider của **reviewer** giữ nguyên.
- §20 bảng A: một dòng `ADR-0071`, cột cổng ghi hàm kiểm của cổng lease và máy trạng thái.

## 3. write_set

1. `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`
2. `docs/PROTOCOL_DA_PHIEN.md`
3. `ops/lease_publish.py`
4. `ops/lease_publish_test.py`
5. `.claude/dev/packet_loop.py`
6. `.claude/dev/packet_loop_test.py`

Kích thước dự kiến: 6 tệp, khoảng 330 dòng thêm; hai tệp mã của bản thử thêm 59 dòng (`git diff --numstat`, 20:12Z). Trong trần `ADR-0053`, không cần `nang_tran`.

## 4. ngoai_pham_vi

- Công cụ gửi đặc tả, áp bản vá, đo số lần gọi: packet kế tiếp (Q6).
- `ops/bien_nhan_v2.py`, `HO_CANON` của máy trạng thái và `.claude/dev/launcher.py`: packet kế tiếp. Thêm họ mới vào `HO_CANON` lúc này làm mọi `record-review` có biên nhận dừng ở mã 11, vì nó phải là tập con của miền họ trong `ops/bien_nhan_v2.py`.
- Hai cửa `_1174_*` của máy trạng thái có nhận `--reviewer`: chỉ phục vụ packet 1174 hoặc packet đã ghi danh với danh tính cố định, không nhận packet mới tự do.
- Chốt `ANTHROPIC_BASE_URL` của #1774: không đổi. DeepSeek không chạy qua `claude`.
- Dòng `Trạng thái` của `ADR-0041`, `ADR-0045`: không sửa; quan hệ ghi ở `ADR-0071`.

## 5. muc_tieu

1. (`ops/lease_publish.py`) §2.1, §2.2, §2.3, §2.4 cột cổng lease.
2. (`ops/lease_publish_test.py`) ca cho mọi dòng L của §6.
3. (`.claude/dev/packet_loop.py`) §2.1, §2.2, §2.4 cột máy trạng thái.
4. (`.claude/dev/packet_loop_test.py`) ca cho mọi dòng P của §6.
5. (`docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`) §2.5.
6. (`docs/PROTOCOL_DA_PHIEN.md`) §2.6.

## 6. nghiem_thu

**Luật chung cho ca âm.** Trên nền, nhiều ca âm đã ra đúng mã vì một lý do khác ("provider không hợp lệ"). Vì vậy mỗi ca âm phải dựng từ lease hay state hợp lệ của cùng bảng, đổi đúng một điều, và kiểm cả mã thoát lẫn một đoạn thông báo nêu đúng lý do. Lease hợp lệ ấy phải được chứng minh ra mã 0 trong cùng ca.

### 6.1 Cổng lease (mục tiêu 1, 2)

| Ca | Đầu vào | Mã | Đột biến làm ca đỏ |
|---|---|---|---|
| L01 | lease executor `deepseek` hợp lệ, `du_kien_dong_them` 100; và 1 | 0 | trần 99; sàn 2 |
| L02 | lease reviewer Antigravity, `executor: deepseek`, đủ `executor_*` | 0 | bỏ `deepseek` khỏi bảng provider |
| L03 | lease reviewer `human`, `executor: deepseek`, đủ `executor_*` | 0 | như trên |
| L04 | L01 bỏ lần lượt họ, surface, transport | 8 | bỏ `deepseek` khỏi nhóm phải khai đủ |
| L05 | L01 với họ `openai`, `claude`, `gemini`; surface `claude_code`; transport `machine/local` | 8 | nới bảng surface; nới bảng transport |
| L06 | L02 và L03 bỏ lần lượt từng trường `executor_*` (6 ca) | 8 | bỏ chốt `executor_model_family` ở lease reviewer |
| L07 | provider `deepseek` với `role: reviewer`; với `role: land_operator` | 10 | bỏ vế `role` |
| L08 | executor `claude`, `reviewer: deepseek` | 10 | bỏ vế `reviewer` |
| L09 | Antigravity khai họ `deepseek`; Claude khai họ `deepseek`; L01 với `reviewer_model_family: deepseek` | 8 | thêm `deepseek` vào `MODEL_FAMILIES` |
| L10 | `du_kien_dong_them` vắng, 0, −1, 101, `true`, `"50"`, `50.0` | 8 | trần 101; sàn 0; `isinstance` thay `type(...) is int`; nhận số thực |
| L11 | `chi_dinh_executor` vắng, `claude@ADR-0071`, `deepseek`, `true` | 10 | bỏ chốt; chỉ đòi có mặt |
| L12 | reviewer `claude`; không có reviewer | 10 | bỏ chốt reviewer |
| L13 | `granted_by: deepseek` | 4 | bỏ `deepseek` khỏi bảng provider |
| L14 | lease executor Antigravity và Claude hợp lệ, không có ba trường của §2.3 | 0 | áp điều kiện cho mọi provider |
| L15 | lease `deepseek` thiếu `chi_dinh_executor`, ở cả hai trạng thái chưa đăng và đã đăng: thêm một vế vào bảng bốn vế của `t190` | 10 | bỏ qua điều kiện khi `bo_qua_han` |

`t191` tự liệt kê mọi lời gọi `_kiem_*` trong `kiem()` và đòi `t190` phủ từng cái, nên thiếu L15 thì `t191` đỏ (đo trên bản thử: đỏ khi thiếu, xanh khi có).

### 6.2 Máy trạng thái (mục tiêu 3, 4)

| Ca | Đầu vào | Mã | Đột biến làm ca đỏ |
|---|---|---|---|
| P01 | `init` executor `deepseek`, reviewer Antigravity, đủ bộ bốn | 0 | bỏ `deepseek` khỏi bảng provider |
| P02 | P01 bỏ lần lượt họ, surface, transport | 2 | bỏ `deepseek` khỏi nhóm phải khai đủ |
| P03 | P01 với họ `openai` | 2 | bỏ phép so họ với provider |
| P04 | `init` executor `claude`, reviewer `deepseek` đủ bộ bốn | 4 | bỏ chốt vai; `init` không truyền vai |
| P05 | `init` executor Antigravity khai họ `deepseek` | 2 | thêm `deepseek` vào `MODEL_FAMILIES` |
| P06 | lệnh `status` trên state có ngữ cảnh lease: executor `deepseek` nhận; reviewer `deepseek`, và Antigravity họ `deepseek`, bị từ chối | 0; 8; 8 | bỏ vế reviewer; bỏ vế nhận `deepseek` |
| P07 | sau `record-lease --lease-ref` với lease L01: `begin-attempt` đúng bộ bốn; thiếu; họ sai; state bị xoá `executor_identity` | 0; 2; 2; 8 | chốt "thiếu identity" chỉ còn cho Antigravity |
| P08 | `record-lease --lease-ref` với lease L01 bỏ `chi_dinh_executor` | 7 | cổng lease bỏ gọi hàm điều kiện |
| P09 | đi tiếp P07 tới `reviewing` rồi `record-review` có biên nhận họ `deepseek` | 11, state giữ nguyên từng byte, không traceback | bỏ khối `if loi:` cuối phép kiểm biên nhận |

P09 đo điều h của §2.5: packet DeepSeek chưa đi hết vòng được trước khi packet kế tiếp land. Packet kế tiếp sẽ đổi ca này thành mã 0.

### 6.3 Đột biến
Mỗi đột biến ghi trong hai bảng chạy trên bản sao, và phải làm đỏ ca cùng dòng bằng assertion của chính ca đó. Người thi công đăng ký chúng theo cơ chế sẵn có của từng tệp test.

### 6.4 Tài liệu (mục tiêu 5, 6)

| Tiêu chí | Lệnh | Nền | Sau vá | Đỏ khi |
|---|---|---|---|---|
| A1 | `packet_loop.py adr-song --root .` | 69 ADR, 69 dòng | 70 ADR, 70 dòng, khớp 1–1 | quên dòng §20 hoặc quên tệp ADR |
| A2 | `packet_loop.py doctrine-scan --root .` | sạch | sạch | adapter chép luật |
| A3 | đếm dòng khớp `^\s*(executor\|provider):.*deepseek` trong protocol | 0 | 5, đúng năm trường nêu ở §2.6 | sót một danh sách, hoặc thêm nhầm vào danh sách reviewer |
| A4 | đếm dòng khớp `^\s*model_family:.*deepseek` trong protocol | 0 | 2 | sót Lease hoặc handoff |
| A5 | đếm dòng khớp `^\s*reviewer:.*deepseek` trong protocol | 0 | 0 | cho DeepSeek làm reviewer |
| A6 | reviewer đối chiếu `ADR-0071` với từng điểm a tới k của §2.5 | không có tệp | đủ 10 điểm | thiếu hoặc nói khác một điểm |

A6 là phép đọc của reviewer, không có máy đo.

### 6.5 Không hồi quy
- Trọn `ops/lease_publish_test.py` và `.claude/dev/packet_loop_test.py`: so delta với nền trên cùng máy, không thêm ca đỏ. CI của PR chạy đủ hai bộ trên Ubuntu; M3 đòi thêm lượt Windows.
- `python3 -m ruff check --select F` trên hai tệp mã: delta 0 so nền.

## 7. luat_dung

- Trần và lớp lặp: `ADR-0069` Q2, Q3, Q4. Trần kích thước: `ADR-0053`; vượt mà không chia được thì hỏi theo E2.
- Vòng review và approve: `ADR-0060` M1, protocol §12.
- Packet này và packet kế tiếp không chung lease. Không có điểm hỏi nào khác.

## 8. pham_vi_e

- **E5: có chạm.** Packet đổi cổng cấp lease và mở thêm một executor. Vì vậy chủ kho duyệt băm đặc tả và duyệt merge neo SHA; không tự đóng băng, không tự merge.
- **E4: không chạm.** Không ghi dữ liệu LIVE, không gọi API có phí trong packet này.

## 9. hinh_dang_ke_thua

Packet này không nhận việc còn lại của #1770 hay #1771; phần ấy đã sang #1774 và đã land. Nhưng cùng chủ đề DeepSeek, nên người soạn tự áp luật chặt hơn: năm lớp từng lặp ở hai packet ấy được tính là đã có hai lần xuất hiện, như `ADR-0069` Q3 tính cho packet kế nhiệm.

| Lớp | Phần của đặc tả này phải tránh nó |
|---|---|
| `loi-phep-do-thanh-dat` | luật chung của §6: ca âm phải kèm ca dương và lý do đúng |
| `bang-chung-kiem-trong` | A3 tới A5 đòi con số đúng, không đòi "không lỗi" |
| `ca-khong-do-dau-ra-hop-dong` | P01 tới P09 đi qua dòng lệnh thật; P06 sửa state rồi đọc lại bằng lệnh `status` |
| `huong-dan-goi-agent-khong-dong-bo` | không sửa hướng dẫn gọi agent trong packet này (§4) |
| `hoan-tac-cach-ly-thieu-trang-thai` | không có vùng cách ly |

## 10. chua_do_duoc

- Bộ `ops/lease_publish_test.py` đã chạy trọn trên bản thử (350 ca, Ubuntu, xong 20:21Z). Đỏ `t131`, `t260`, `t308`, `t309`: bốn ca này chạy riêng cũng đỏ trên nền, cùng máy. Đỏ thứ năm là `t191`, đã xử ở L15.
- Bộ `.claude/dev/packet_loop_test.py`: mới chạy 162 trên 2026 ca, là các nhóm về danh tính, lease và biên nhận; 162/162 đạt. Phần còn lại chưa chạy trên bản thử.
- Hành vi trên Windows: chưa chạy; đo ở lượt CI Windows của PR.
- `chi_dinh_executor` chỉ là lời khai trong lease. Cổng không chứng minh được chủ kho đã gõ dòng ấy; thứ neo thẩm quyền vẫn là đường cấp lease hiện có.
- `du_kien_dong_them` là ước lượng. Cổng không so với diff thật.
- Chất lượng DeepSeek trên packet thật: chưa có packet nào; điều i của §2.5 đặt lần xem lại.

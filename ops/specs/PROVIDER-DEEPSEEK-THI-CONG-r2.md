tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# PROVIDER-DEEPSEEK-THI-CONG r2: DeepSeek làm executor, chỉ soạn bản vá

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

Lời chủ kho ngày 24-12-2026, sau review r1, là căn cứ đóng băng và cấp lease ở §8: "Sau khi đặc tả xanh thì đóng băng. Lặp vá, thi công theo phân lớp tới khi approve. Merge và các bước tới đóng theo quy trình".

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

**Sáu vị trí cổng của §20 protocol trên nền** (24-12-2026, đo lại 00:05Z 25-12). Lệnh, chạy cho từng tệp: `grep -ciE 'deepseek|ADR-0045|ADR-0071|chi_dinh_executor|du_kien_dong_them' <tệp>`

| Tệp | Nền | Bản thử |
|---|---:|---|
| `ops/lease_publish.py` | 0 | có, `_kiem_deepseek` |
| `.claude/dev/packet_loop.py` | 0 | có, `_ds_hop_le` và ba lệnh ở §2.4 |
| `.claude/dev/launcher.py` | 0 | 0 |
| `.claude/dev/gate_lifecycle.py` | 0 | 0 |
| `.github/workflows/ci.yml` | 0 | 0 |
| `.github/workflows/ops-publish-lease.yml` | 0 | 0 |

Hai tệp đầu của bản thử có nhắc `deepseek`, nên câu "0 cổng" của từng điều ở §2.5(k) dựa trên việc đọc hàm: không hàm nào nêu ở cột phải đọc điều ấy.

Bản thử của §2 đã dựng ngoài kho, gồm cả tài liệu. Mọi con số ở §6 lấy từ bản thử ấy. Đó là lời khai của người soạn; người thi công phải tự chạy lại.

## 2. Hợp đồng

### 2.1 Danh tính
1. Provider mới tên `deepseek`. Bộ bốn duy nhất hợp lệ: `deepseek`, `deepseek`, `api_ban_va`, `machine`. `api_ban_va` nghĩa là gọi API, nhận văn bản, không có công cụ.
2. Bộ bốn phải được KHAI đủ: ở lease executor là bốn trường gốc; ở lease `role: reviewer` có `executor: deepseek` (reviewer Antigravity hay `human`) là `executor` và ba trường `executor_*`; ở máy trạng thái là các cờ của `init` và `begin-attempt`.
3. Chỉ provider `deepseek` được khai họ `deepseek`, ở mọi trường họ model của lease và state. `MODEL_FAMILIES` giữ nguyên ba họ, vì đó là tập họ Antigravity phục vụ được.

### 2.2 Vai
4. `deepseek` chỉ giữ vai executor, và reviewer của nó chỉ là `google_antigravity` (lease reviewer nhận thêm `human`). Luật này áp cho mọi cách khai: `provider` vắng, `role` vắng hay lạ, chữ hoa thường khác nhau.
5. Máy trạng thái giữ luật ấy ở mọi lần đọc state, không phụ thuộc `luat_adr0054`. State và lease không nhắc `deepseek` ở trường danh tính nào thì hành vi không đổi.

### 2.3 Điều kiện của lease executor `deepseek`
6. `du_kien_dong_them`: số nguyên từ 1 đến 100. `true`, chuỗi và số thực bị từ chối.
7. `chi_dinh_executor`: đúng chuỗi `deepseek@ADR-0071`. Đây là vết đọc được bằng máy của việc chủ kho chỉ định, theo `ADR-0045`.
8. `reviewer: google_antigravity`.
9. Ba điều kiện áp cho MỌI lease executor `deepseek`, không rẽ theo lớp review, vì cổng hiện xếp mọi write set là `sensitive` (§1). Lease của provider khác không bị đòi ba trường ấy.
10. Packet executor `deepseek` chỉ ghi lease bằng `record-lease --lease-ref`, vì đường cũ (`--lease-id`, `--granted-by`) không đọc tệp lease nên không thấy ba điều kiện.

### 2.4 Chốt và mã thoát

**Cổng lease.** Một hàm `_kiem_deepseek(lease)`, gọi thẳng từ thân `kiem()`, ngay trước `_kiem_provider_identity`. Nó đọc giá trị khai, không đọc giá trị suy ra. Chốt chạy theo thứ tự này, chốt đầu tiên sai thì dừng:

| Thứ tự | Vi phạm | Mã | Thông báo chứa |
|---|---|---:|---|
| 1 | `reviewer` là deepseek; hoặc `role: reviewer` với `provider` là deepseek | 10 | deepseek không giữ vai reviewer |
| 2 | họ `deepseek` đi với provider khác, ở một trong ba trường họ | 8 | chỉ đi với provider deepseek |
| – | `provider` và `executor` đều không phải deepseek: trả về, các chốt sau không chạy | | |
| 3 | `role` không phải `executor` hay `reviewer`, kể cả vắng | 10 | lease deepseek cần role |
| 4 | `role: reviewer` mà `provider` không phải `google_antigravity` hay `human` | 10 | deepseek chỉ được google_antigravity hoặc human |
| 5 | thiếu hay sai một trường của bộ bốn, kể cả `provider` và `executor` không cùng là `deepseek` | 8 | deepseek cần `<trường>` |
| 6 | `du_kien_dong_them` sai (từ đây chỉ lease executor) | 8 | `du_kien_dong_them` |
| 7 | `chi_dinh_executor` sai | 10 | deepseek cần chi_dinh_executor |
| 8 | `reviewer` không phải `google_antigravity` | 10 | deepseek cần reviewer |

`granted_by: deepseek` ra 4 nhờ chốt sẵn có, vì `deepseek` nay nằm trong danh sách provider.

**Máy trạng thái.**

| Chỗ | Vi phạm | Mã |
|---|---|---:|
| `init`, `begin-attempt` | thiếu bộ bốn; họ không hợp provider | 2 |
| `init` | `--reviewer deepseek`; hoặc executor `deepseek` với reviewer khác `google_antigravity` | 4 |
| `record-lease --lease-ref` | cổng lease từ chối (mọi dòng của bảng trên) | 7 |
| `record-lease` đường cũ | executor `deepseek` | 7 |
| mọi lần đọc state, vị từ `_ds_hop_le` trong `_load` | sai vai, sai bộ bốn, mượn họ, reviewer khác Antigravity, hoặc thiếu ngữ cảnh lease khi đã qua `awaiting_lease` | 8 |
| `record-review` | executor `deepseek` khi `HO_CANON` chưa có họ `deepseek` | 11 |

Chốt của `record-review` đứng trước mọi lần tra `HO_CANON` và trước khi đổi state, trên cả luồng mặc định lẫn luồng `ADR-0054`, có hay không có biên nhận.

### 2.5 `ADR-0071`
Tệp `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`, `Trạng thái: Accepted`, dẫn comment chủ kho duyệt băm của đặc tả này. Nội dung bắt buộc:
- a. **Cách làm.** DeepSeek nhận văn bản, trả bản vá; không chạy lệnh, không có quyền vào kho, không đọc tệp ngoài thứ được gửi.
- b. **Ai viết mã.** Phiên Claude áp bản vá nguyên văn, chạy test, commit và gửi lại log. Phiên không sửa nội dung bản vá. Cần sửa tay một chữ thì packet không còn là của DeepSeek: dừng, cấp lease mới cho Claude.
- c. **Số lần gọi.** Mỗi lease tối đa ba lời gọi DeepSeek: một lần soạn, hai lần sửa, tính cả lần sửa sau review. Hết mà chưa đạt thì dừng như điều b.
- d. **Gửi gì.** Gửi kèm mọi ADR mà đặc tả viện dẫn. Vòng sửa chạy mọi ca cũ của tệp test trong write set, không chỉ ca mới. Chỉ gửi nội dung đã có trên kho công khai và log test đã qua `scripts/pkg_secret_scan.py`; không gửi bí mật, hồ sơ dự thảo hay tài liệu nội bộ.
- e. **Cỡ việc.** Trần 100 dòng của §2.3 áp cho số DỰ KIẾN. Dòng thêm thật ghi vào evidence; vượt thì ghi rõ, không tự dừng.
- f. **Điều kiện lease** ở §2.3, và quan hệ với `ADR-0041`, `ADR-0045`: mở thêm một executor ngoại lệ, không đổi mặc định Claude Executor. Ngân sách DeepSeek nằm ngoài mẫu số Claude cộng Codex của `ADR-0041`; tỷ lệ 70/30 của cặp ấy giữ nguyên.
- g. **Người đọc lại.** Trước merge có người đọc lại như `ADR-0045`; lượt duyệt merge của chủ kho neo SHA (`ADR-0060` M7) là lượt đọc ấy. Packet DeepSeek không đi đường tự merge của `ADR-0067`.
- h. **Khi nào dùng được.** Không cấp lease `deepseek` cho tới khi packet kế tiếp (công cụ và biên nhận) land. Vế này là kỷ luật: cổng lease vẫn nhận một lease `deepseek` đúng mẫu. Cổng máy chỉ chặn ở `record-review`, mã 11 (§2.4). Packet kế tiếp thêm họ `deepseek` vào `HO_CANON` thì chốt ấy tự hết.
- i. **Xem lại.** Sau ba packet DeepSeek đã land hoặc đã dừng, chủ kho xem lại; trước lần xem lại không cấp lease thứ tư.
- k. **Cổng nào đọc.** Có cổng: §2.1, §2.2, §2.3 và vế ghi review của điều h. Điều b, c, d, e, g, i, phần còn lại của điều a và h, và vế ngân sách của điều f: 0 cổng lúc land (phép đo ở §1), là kỷ luật cho tới khi packet kế tiếp đưa phần đo được vào công cụ.

### 2.6 `docs/PROTOCOL_DA_PHIEN.md`
- Mục đầu tệp về danh tính Antigravity: thêm một đoạn cho `deepseek` gồm bộ bốn, chỉ vai executor, trỏ `ADR-0071`.
- Danh sách provider của **executor** nhận thêm `deepseek` ở năm chỗ: `executor:` của Packet (§3.2), `executor:` và `provider:` của Lease (§4), `provider:` của handoff Executor, `executor:` của `successors`. Dòng `model_family:` của Lease và của handoff Executor nhận thêm `deepseek`.
- Giữ nguyên, không có `deepseek`: `reviewer:` của Lease và của `hint_provenance`; `provider:` và `model_family:` của Reviewer evidence và Land evidence.
- §4, khối Lease và văn xuôi: chú thích `execution_surface`, `transport` nêu giá trị của `deepseek`; thêm `du_kien_dong_them`, `chi_dinh_executor`; nêu `reviewer: google_antigravity`; lease Reviewer có `executor: deepseek` khai đủ ba trường `executor_*`.
- §7, câu về `land_operator`: `deepseek` cũng không có quyền ấy.
- §20 bảng A: thêm dòng `ADR-0071`, cột cổng nêu các hàm ở §2.4 và trỏ điều k cho phần 0 cổng. Dòng `ADR-0045` đổi cột cổng: riêng executor `deepseek` có `_kiem_deepseek`, executor khác vẫn 0 cổng.

## 3. write_set

1. `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`
2. `docs/PROTOCOL_DA_PHIEN.md`
3. `ops/lease_publish.py`
4. `ops/lease_publish_test.py`
5. `.claude/dev/packet_loop.py`
6. `.claude/dev/packet_loop_test.py`

Kích thước dự kiến: 6 tệp, 389 dòng thêm, đo trên bản thử (`git diff --numstat`, 00:27Z 25-12-2026): cổng lease 48, test của nó 101, máy trạng thái 33, test của nó 146, protocol 24, ADR 37. Trong trần `ADR-0053`, còn 61 dòng; không cần `nang_tran`.

## 4. ngoai_pham_vi

- Công cụ gửi đặc tả, áp bản vá, đo số lần gọi: packet kế tiếp (Q6).
- `ops/bien_nhan_v2.py`, `HO_CANON` của máy trạng thái và `.claude/dev/launcher.py`: packet kế tiếp. Thêm họ mới vào `HO_CANON` lúc này làm mọi `record-review` có biên nhận dừng ở mã 11, vì nó phải là tập con của miền họ trong `ops/bien_nhan_v2.py`.
- Hai cửa `_1174_*` của máy trạng thái có nhận `--reviewer`: chỉ phục vụ packet 1174 hoặc packet đã ghi danh với danh tính cố định, không nhận packet mới tự do.
- Chốt `ANTHROPIC_BASE_URL` của #1774: không đổi. DeepSeek không chạy qua `claude`.
- Dòng `Trạng thái` của `ADR-0041`, `ADR-0045`: không sửa; quan hệ ghi ở `ADR-0071`.

## 5. muc_tieu

1. (`ops/lease_publish.py`) §2.1, §2.2, §2.3, §2.4 cột cổng lease.
2. (`ops/lease_publish_test.py`) ca và đột biến của §6.1.
3. (`.claude/dev/packet_loop.py`) §2.1, §2.2, §2.4 cột máy trạng thái.
4. (`.claude/dev/packet_loop_test.py`) ca và đột biến của §6.2.
5. (`docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`) §2.5.
6. (`docs/PROTOCOL_DA_PHIEN.md`) §2.6.

## 6. nghiem_thu

**Cách lập bảng.** Mỗi ca và mỗi đột biến dưới đây đã chạy trên bản thử trước khi viết vào đây. Mỗi ca âm dựng từ một gốc hợp lệ chạy ra 0 trong cùng bảng, đổi đúng một trường; chỗ phải đổi một nhóm trường thì ghi chữ "nhóm". Mỗi ca âm kiểm cả mã lẫn đoạn thông báo ở §2.4. Một đột biến chỉ tính là giết khi ca nêu cạnh nó đỏ bằng assertion của chính ca ấy.

Cột "Nền" là mã trên nền 679d621. Dấu `*` nghĩa là mã khác, hoặc cùng mã nhưng sai lý do.

### 6.1 Cổng lease (mục tiêu 1, 2)

Gốc: `ds` lease executor deepseek; `rv`, `hu` lease reviewer Antigravity và `human` của executor deepseek; `cl`, `ag` lease executor Claude, Antigravity; `cu` là `cl` bỏ `provider` và `executor`; `vo_vai` là `cl` có `role` rỗng.

| Ca | Đầu vào | Mã | Nền | Đột biến giết |
|---|---|---:|---|---|
| L01 | `ds` với 100 dòng; với 1 dòng | 0 | 8* | bỏ provider; bỏ surface; so họ theo `MODEL_FAMILIES`; trần 99; sàn 2 |
| L02 | `rv` | 0 | 8* | đòi điều kiện §2.3 ở lease reviewer |
| L03 | `hu` | 0 | 8* | chỉ nhận reviewer Antigravity |
| L04 | `ds` bỏ lần lượt họ, surface, transport | 8 | 8* | ba đột biến, mỗi trường một |
| L05 | `ds` với họ `openai`; surface `claude_code`; transport `machine/local` | 8 | 8* | gọi `_kiem_deepseek` sau chốt danh tính chung |
| L06 | `rv` và `hu` bỏ lần lượt từng trường `executor_*` (6 ca) | 8 | 8* | ba đột biến, mỗi trường một |
| L07 | `ds` với `role` là `reviewer`, `land_operator`, rỗng; `vo_vai` với `executor` là `deepseek`, `DeepSeek` | 10 | 8*, 8*, 8*, 0*, 0* | bỏ vế provider giữ vai reviewer; bỏ chốt `role`; `role` rỗng được qua; phân biệt hoa thường |
| L08 | `cl`, `cu`, `hu` với `reviewer: deepseek`; `rv` với `provider: deepseek` | 10 | 8*, 0*, 8*, 8* | bỏ vế `reviewer` |
| L09 | họ `deepseek` ở: `model_family` của `cu`, `ag`, `cl`; `reviewer_model_family` của `cu`, `ds`; `executor_model_family` của `cl` | 8 | `cu` 0*, 0*; `cl` executor 0*; còn lại 8* | ba đột biến, mỗi trường họ một |
| L10 | `du_kien_dong_them` vắng, 0, −1, 101, `true`, `"50"`, `50.0` | 8 | 8* | sàn 0; trần 101; `isinstance`; nhận số thực |
| L11 | `chi_dinh_executor` vắng, `claude@ADR-0071`, `deepseek`, `true` | 10 | 8* | bỏ chốt; có mặt là đủ |
| L12 | `ds` không có reviewer (nhóm bốn trường reviewer); reviewer `claude` (nhóm ba trường reviewer) | 10 | 8* | bỏ chốt reviewer; vắng reviewer được qua |
| L13 | `cl` với `granted_by: deepseek`, thông báo "là tên một provider" | 4 | 4* | chốt người cấp không thấy `deepseek` |
| L14 | `cl`, `ag`, `cu`, `vo_vai`, không trường nào của §2.3 | 0 | 0 | áp điều kiện cho mọi provider |
| L15 | mọi ca trên, chạy lại ở nhánh "đã đăng" (`bo_qua_han=True`) | như trên | không đo riêng | bỏ `_kiem_deepseek` khi `bo_qua_han` |
| L16 | `rv` đổi sang reviewer Claude; sang Codex (nhóm danh tính) | 10 | 8* | mọi provider review được |
| L17 | `ds` bỏ `executor`; `ds` với provider Claude (nhóm provider và họ) | 8 | 8* | `executor` vắng được qua; `provider` lệch được qua |

Kết quả: 53 đầu vào, bản thử lệch 0; nền chỉ đúng 4, là bốn đầu vào của L14 (00:08Z 25-12-2026). 36/36 đột biến giết đúng ca (00:27Z).

Nơi đăng ký: một ca mới `t312` của `ops/lease_publish_test.py` gọi `_dot_bien_wp1846`, cơ chế sẵn có đòi mốc khớp đúng một chỗ và đòi tên ca chết. Không thêm vào danh mục của `t139`; mẫu số 106 của nó không đổi (đã chạy). Ca phải gọi `kiem()` qua `_kiem_sach`, và ca `ds1899_*` của máy trạng thái phải chạy tiến trình con với `GITHUB_ACTOR` rỗng: bản đầu của bản thử quên việc này và `t125` đỏ.

`t190` nhận thêm một vế: lease `deepseek` thiếu `chi_dinh_executor`, ở trạng thái chưa đăng và đã đăng, đều ra 10. Thiếu vế ấy thì `t191` đỏ `_kiem_deepseek …: KHONG_CHAM`; bỏ chốt khi đã đăng thì `t190` đỏ "mong rc=10, nhận rc=9". Cả hai đã chạy.

### 6.2 Máy trạng thái (mục tiêu 3, 4)

Mọi ca đi qua dòng lệnh thật. Trên nền, cả bảy ca test đỏ ngay ở `init` với mã 2 "provider phải thuộc", nên nền không phân biệt được từng dòng.

| Ca | Đầu vào | Mã | Đột biến giết |
|---|---|---:|---|
| P01 | `init` executor `deepseek`, reviewer Antigravity; rồi `status` khi chưa có lease | 0 | bỏ provider; đòi ngữ cảnh lease ngay từ `init` |
| P02 | P01 bỏ lần lượt họ, surface, transport | 2 | không đòi đủ bộ bốn |
| P03 | P01 với họ `openai` | 2 | bỏ phép so họ |
| P04 | `init` với reviewer `deepseek`; `init` executor `deepseek`, reviewer `claude` | 4 | hai đột biến, mỗi vế một |
| P05 | `init` executor Antigravity khai họ `deepseek` | 2 | thêm `deepseek` vào `MODEL_FAMILIES` |
| P06 | `status` trên state hợp lệ của luồng mặc định: 0. Đổi một chỗ: ngữ cảnh lease vắng, có reviewer `deepseek` (nhóm bộ bốn), reviewer họ `deepseek`, reviewer Claude (nhóm provider và họ), executor họ `openai`; `executor_identity` vắng, thiếu surface; `reviewer_identity` họ `deepseek`; `reviewer` là `deepseek`, là `claude`; `executor` là `claude` | 0; 8 cho cả 11 | mười một đột biến trên `_ds_hop_le` và chỗ gọi nó: không gọi; chỉ gọi khi `luat_adr0054`; bỏ từng vế |
| P07 | sau `record-lease --lease-ref`: `begin-attempt` thiếu danh tính; họ `openai`; đủ bộ bốn | 2; 2; 0 | không đòi đủ; bỏ phép so họ; ngữ cảnh lease không nhận họ `deepseek` |
| P08 | `record-lease --lease-ref` với lease thiếu `chi_dinh_executor` | 7 | `r812_bo_h_check` của bảng `MUTANTS`: bỏ lời gọi cổng lease trong máy trạng thái |
| P09 | tới `reviewing` rồi `record-review`: không biên nhận, biên nhận họ `deepseek`, biên nhận họ `claude`; trên luồng mặc định và luồng `ADR-0054` | 11 cả sáu, đúng thông báo, state nguyên từng byte, không traceback | bỏ chốt; chỉ chặn luồng `ADR-0054`; chỉ chặn luồng mặc định |
| P10 | `record-lease` đường cũ | 7, state nguyên từng byte | mở lại đường cũ |

Kết quả: bảy ca test (`ds1899_init`, `_state`, `_begin`, `_lease_sai`, `_duong_cu`, `_review_mac_dinh`, `_review_0054`) đạt 7/7, nền 0/7. 24/24 đột biến giết đúng ca: 23 đột biến `ds_*` mới và `r812_bo_h_check` có sẵn, nhận thêm ca đích P08 (00:27Z 25-12-2026).

Nơi đăng ký: `CASES` và `MUTANTS` của `.claude/dev/packet_loop_test.py`.

P09 giữ điều h của §2.5: packet DeepSeek chưa ghi được review trước khi packet kế tiếp land. Packet kế tiếp sẽ đổi ca này.

### 6.3 Tài liệu (mục tiêu 5, 6)

| Tiêu chí | Lệnh | Nền | Bản thử | Đột biến đã chạy, đều đỏ |
|---|---|---|---|---|
| A1 | `packet_loop.py adr-song --root .` | sạch, 69 ADR, 69 dòng | sạch, 70 và 70 | bỏ dòng §20: mã 9; bỏ tệp ADR: mã 9 |
| A2 | `packet_loop.py doctrine-scan --root .` | sạch | sạch, 20 tệp | cổng sẵn có, không thử đột biến riêng |
| A3 | script dưới: bảy vị trí dương có `deepseek` | mã 1, thiếu cả bảy | đạt | bỏ `deepseek` ở từng vị trí: 7/7 |
| A4 | cùng script: sáu vị trí âm có mặt và không có `deepseek` | có mặt đủ sáu, không có `deepseek` | đạt | thêm `deepseek` vào từng vị trí: 6/6 |
| A5 | cùng script: chữ bắt buộc ở §4, cột cổng của hai dòng ADR ở §20 | thiếu cả sáu | đạt | bỏ câu lease Reviewer; bỏ `chi_dinh_executor`; trả dòng `ADR-0045` về 0 cổng; bỏ dòng `ADR-0071`: 4/4 |
| A6 | reviewer đối chiếu `ADR-0071` với từng điểm của §2.5 | không có tệp | đủ 10 điểm | phép đọc của reviewer, không có máy đo |

Phản chứng của r1: bỏ `deepseek` khỏi `successors` rồi thêm vào `provider:` của Reviewer evidence. Tổng số dòng không đổi, script vẫn đỏ và nêu đúng hai chỗ: thiếu `7/executor/executor`, thừa `7/reviewer/provider`.

Script neo theo tiêu đề mục và `role:` của khối yaml, không theo số dòng. Chạy: `python3 <tệp chứa script> docs/PROTOCOL_DA_PHIEN.md`, đạt khi mã 0 và in `ĐẠT`.

```python
import re, sys
DUONG = {"3.2/-/executor", "4/executor/executor", "4/executor/provider", "4/executor/model_family",
         "7/executor/provider", "7/executor/model_family", "7/executor/executor"}
AM = {"4/executor/reviewer", "7/executor/reviewer", "7/reviewer/provider", "7/reviewer/model_family",
      "7/land_operator/provider", "7/land_operator/model_family"}
co, khong, muc, vb = [], [], "0", open(sys.argv[1], encoding="utf-8").read()
for doan in re.split(r"(?m)^(?=#{2,3} |```)", vb):
    if m := re.match(r"#{2,3} (\d+(?:\.\d+)?)", doan):
        muc = m[1]
    if not doan.startswith("```yaml"):
        continue
    vai = re.search(r"(?m)^role: *(\w+)", doan)
    for m in re.finditer(r"(?m)^ *(?:- )?(executor|provider|model_family|reviewer): *([^#\n]*)", doan):
        (co if "deepseek" in m[2] else khong).append(f"{muc}/{vai[1] if vai else '-'}/{m[1]}")
lease = re.search(r"(?ms)^## 4\..*?(?=^## )", vb)[0]
dong = {ma: "".join(re.findall(rf"(?m)^\| `{ma}` \|.*$", vb)) for ma in ("ADR-0045", "ADR-0071")}
chu = [x for x in ("api_ban_va", "du_kien_dong_them", "chi_dinh_executor", "`executor: deepseek`") if x not in lease]
chu += [ma for ma, x in dong.items() if "_kiem_deepseek" not in x]
dat = not chu and sorted(co) == sorted(DUONG) and AM <= set(khong)
print("ĐẠT" if dat else "ĐỎ", "| thiếu", sorted(DUONG - set(co)), "| thừa", sorted(set(co) - DUONG), "| vắng", sorted(AM - set(khong) - set(co)), "| thiếu chữ", chu)
sys.exit(not dat)
```

### 6.4 Không hồi quy
- Trọn `ops/lease_publish_test.py` và `.claude/dev/packet_loop_test.py`: so delta với nền trên cùng máy, không thêm ca đỏ. CI của PR chạy đủ hai bộ trên Ubuntu; M3 đòi thêm lượt Windows.
- `python3 -m ruff check --select F` trên bốn tệp mã và test: delta 0 so nền. Bản thử đã đạt.

## 7. luat_dung

- Trần và lớp lặp: `ADR-0069` Q2, Q3, Q4. Trần kích thước: `ADR-0053`; vượt mà không chia được thì hỏi theo E2, mang theo: mức đã dùng, còn thiếu bao nhiêu, để làm gì.
- Vòng review và approve: `ADR-0060` M1, protocol §12.
- Packet này và packet kế tiếp không chung lease. Không có điểm hỏi nào khác.

## 8. pham_vi_e

- **E5: có chạm.** Packet đổi cổng cấp lease và mở thêm một executor. Bốn hệ quả theo `ADR-0067`:
  - QĐ2: chủ kho duyệt băm đặc tả. Lời ngày 24-12-2026 ở §1 là lệnh đóng băng khi review đặc tả approve; comment đóng băng ghi băm và dẫn lời ấy.
  - QĐ3: chủ kho audit, mức `human_audited`; không dùng `delegated_audited`.
  - QĐ4: chủ kho duyệt merge neo SHA; không tự merge.
  - QĐ5: chủ kho cấp lease, không dùng uỷ quyền thường trực. Lời ngày 24-12-2026 là lệnh thi công cho packet này; lease dẫn URL bản ghi của lời ấy.
- **E4: không chạm.** Không ghi dữ liệu LIVE, không gọi API có phí trong packet này.

## 9. hinh_dang_ke_thua

Packet này không nhận việc còn lại của #1770 hay #1771; phần ấy đã sang #1774 và đã land. Nhưng cùng chủ đề DeepSeek, nên người soạn tự áp luật chặt hơn: năm lớp từng lặp ở hai packet ấy được tính là đã có hai lần xuất hiện, như `ADR-0069` Q3 tính cho packet kế nhiệm.

Số lần gồm hai lần kế thừa và lượt review 1 của r1. Đếm theo `ADR-0069` Q4.

| Lớp | Số lần | Phần của đặc tả này phải tránh nó |
|---|---:|---|
| `loi-phep-do-thanh-dat` | 3 | xét lại cách làm: bảng §6 lập từ kết quả đã chạy, mỗi vế một đột biến, ca âm kiểm cả lý do |
| `bang-chung-kiem-trong` | 3 | xét lại cách làm: A3 tới A5 kiểm từng vị trí bằng script đã chạy, "0 cổng" có lệnh và sáu kết quả |
| `ca-khong-do-dau-ra-hop-dong` | 2 | P01 tới P10 đi qua dòng lệnh thật; P06 sửa state rồi đọc lại bằng `status` |
| `huong-dan-goi-agent-khong-dong-bo` | 2 | không sửa hướng dẫn gọi agent trong packet này (§4) |
| `hoan-tac-cach-ly-thieu-trang-thai` | 2 | không có vùng cách ly |
| `lo-vai-va-danh-tinh-hai-cong` | 1 | mọi luật về `deepseek` ở cổng lease nằm trong một hàm; máy trạng thái có một vị từ ở `_load` |
| `cong-bien-nhan-luong-ngu-va-ho-canon` | 1 | một chốt ở `record-review` cho cả hai luồng |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | 1 | §2.6 liệt kê từng vị trí, A3 tới A5 đo; §8 đủ bốn hệ quả |

Hai lớp ở lần thứ ba cần mỗi lớp một mục sổ `xet_lai_cach_lam` neo đúng lượt review 1. Phiên điều phối đăng.

## 10. chua_do_duoc

- Trọn `ops/lease_publish_test.py` trên bản thử, Ubuntu, 25-12-2026: 347/351, đỏ `t131`, `t260`, `t308`, `t309`; nền cùng máy cùng cách chạy: 346/350, đỏ đúng bốn ca ấy. Delta 0. Hai con số lấy từ hai lượt chạy trọn bộ bên trong `t125`; `t125` đạt ở cả hai cây.
- Trọn `.claude/dev/packet_loop_test.py` trên bản thử (chia ba tiến trình, xong 00:49Z 25-12-2026): 2033 ca, 1994 đạt, 37 ca chỉ chạy trên Windows bị bỏ qua, 2 đỏ. Hai ca đỏ `wp1174_profile_native_linux` và `luong_canonical_chay_that` chạy riêng cũng đỏ trên nền. Bộ này chưa chạy trọn trên nền. Sau lượt ấy chỉ có một dòng test của `ds1899_*` đổi (`GITHUB_ACTOR` rỗng); đã chạy lại 158 ca nhóm `ds1899`, `r812` và ca kiểm mốc đột biến, đạt cả.
- Trọn bảng `MUTANTS` có sẵn của `.claude/dev/packet_loop_test.py`: chưa chạy; mới chạy 23 đột biến mới và `r812_bo_h_check`.
- Hai lượt trọn bộ trên chạy khi tài liệu còn là bản nền. Sau khi đặt `ADR-0071` và protocol sửa thử vào bản thử, đã chạy lại `adr-song`, `doctrine-scan`, script §6.3 và 172 ca đọc protocol hay ADR của `packet_loop_test.py`; đạt cả.
- Hành vi trên Windows: chưa chạy; đo ở lượt CI Windows của PR.
- `chi_dinh_executor` chỉ là lời khai trong lease. Cổng không chứng minh được chủ kho đã gõ dòng ấy; thứ neo thẩm quyền vẫn là đường cấp lease hiện có.
- `du_kien_dong_them` là ước lượng. Cổng không so với diff thật.
- Chất lượng DeepSeek trên packet thật: chưa có packet nào; điều i của §2.5 đặt lần xem lại.
- Vế "không cấp lease trước khi packet kế tiếp land" của điều h: không có cổng.

## 11. Đổi so với r1

| Finding | Lớp | Chỗ vá |
|---|---|---|
| S01 | `lo-vai-va-danh-tinh-hai-cong` | §2.2, §2.4 bảng cổng lease; L07, L08, L09, L16, L17 |
| S02 | `lo-vai-va-danh-tinh-hai-cong` | §2.2 điều 5, §2.3 điều 10, §2.4 bảng máy trạng thái; P04, P06, P10 |
| S03 | `cong-bien-nhan-luong-ngu-va-ho-canon` | §2.4 dòng `record-review`, §2.5 điều h và k; P09 trên hai luồng |
| S04 | `loi-phep-do-thanh-dat` | §6 đầu mục, bảng §6.1 và §6.2; L06, L12, L13, L15, P06, P07, P08; nơi đăng ký đột biến |
| S05 | `bang-chung-kiem-trong` | §6.3 A3 tới A5 và script; §1 bảng sáu vị trí cổng; §2.5 điều k |
| S06 | `thieu-dong-bo-protocol-va-luat-quan-tri` | §7 dòng E2; §8 bốn hệ quả E5 |
| S07 | `thieu-dong-bo-protocol-va-luat-quan-tri` | §2.6 mục §4 và dòng `ADR-0045`; §2.5 điều f; A5 |

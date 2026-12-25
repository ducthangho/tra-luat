tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# PROVIDER-DEEPSEEK-CONG-CU r1: công cụ gửi yêu cầu cho DeepSeek, áp bản vá, ghi biên nhận

- `packet_id`: `PROVIDER-DEEPSEEK-CONG-CU`
- `packet_issue`: 1927
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `ops/lease_publish.py` trên write set ở §3, đo 12:55Z 25-12-2026)
- `windows`: `required` (`ADR-0060` M3 bước 2: chạm `.claude/dev/**`)
- Nền: `origin/master` `c404dd5` (đủ 40 ký tự ở lease). Mọi số đo dưới đây lấy ngày 25-12-2026, giờ UTC.

## 1. nguon_cap_viec

Kế nhiệm #1899, quyết định Q6 của chủ kho: packet luật trước, công cụ và biên nhận sau. Chủ kho cho mở packet này trong chat ngày 25-12-2026: "Có, mình muốn như vậy."

Phần còn lại của #1899 đụng 9 tới 10 tệp, vượt trần 6 tệp của `ADR-0053`, nên chia hai:

| Packet | Việc |
|---|---|
| Packet này | công cụ, bộ ca, đăng ký CI, `ADR-0071`, một dòng tài liệu |
| Packet biên nhận (sau) | họ `deepseek` trong `ops/bien_nhan_v2.py`, `HO_CANON` của `.claude/dev/packet_loop.py`, các ca P09 của #1899 |

Thứ tự này an toàn: khi mới có công cụ, lệnh `goi` tự dừng vì `HO_CANON` chưa có họ `deepseek` (§2.3).

Quyết định của chủ kho ở #1899 mà công cụ phải giữ: DeepSeek chỉ soạn bản vá; Claude áp nguyên văn, chạy test, commit; một lần soạn và hai lần sửa; chỉ gửi nội dung đã công khai và log đã quét.

### Phép đo nền

| Điều đo | Kết quả | Lúc |
|---|---|---|
| Lease còn hiệu lực giữ một tệp của §3 (`ai-dang-giu`, mọi nhánh, đệm nhánh khớp máy chủ) | 0 người giữ, mã 0 cả năm; đo lại trước khi cấp lease | 12:52Z tới 13:00Z |
| API trả lời qua proxy của môi trường khi header mang chữ giả | có, mã 200, dạng SSE, có `finish_reason`, `usage`, `model` | 12:54Z |
| Bản vá thật theo dạng §2.4, ba việc nhỏ trên ba tệp của kho | 3/3 tách và áp được, đúng yêu cầu; mỗi lượt khoảng 3 giây | 12:57Z |
| Kích thước hai tệp lớn nhất có thể nằm trong write set | `packet_loop.py` 521.155 byte, `packet_loop_test.py` 1.572.765 byte: cần gửi theo đoạn | 12:54Z |

## 2. Hợp đồng

Tệp `ops/deepseek_ban_va.py`, ba lệnh `goi`, `ap`, `kiem`. Cả ba nhận `--lease origin/<nhánh>:ops/leases/<tên>.yaml`, `--ho-so <worktree nhánh hồ sơ>`, `--goc <kho>` (mặc định là kho chứa công cụ).

### 2.1 Đọc lease (dùng chung)
1. `git fetch` mọi nhánh, lấy đầu nhánh lease từ `ls-remote`, dựng worktree tạm tại commit ấy.
2. Lease phải có `role: executor`, `provider: deepseek`, qua `kiem_github` của `ops/lease_publish.py` với kết quả "đã đăng" (mã 9 của cổng ấy). Mọi mã khác, kể cả chưa đăng, là từ chối. Như vậy công cụ không chép luật nào của cổng lease.
3. `goi` và `ap` đòi lease còn hạn; `kiem` thì không, vì nó chạy được sau land.
4. Nền là `start_from_sha`, vắng thì `base_sha`; phải là tổ tiên của `origin/master`.
5. Đặc tả đọc tại commit lease, băm phải bằng `spec_hash`. `write_set`, `packet_id`, `lease_id` phải sạch, vì chúng thành đường dẫn.

### 2.2 Nội dung gửi
1. Đặc tả; danh sách write set; mọi tệp write set ở nền; mọi tệp `docs/adr/NNNN-*.md` mà đặc tả viện dẫn. ADR được viện dẫn mà nền không có đúng một tệp thì từ chối.
2. `--tep P` gửi thêm một tệp của nền. `--doan P:A-B` gửi đoạn thay cho cả tệp.
3. Mọi thứ trên đọc từ object git của commit trên origin. Sửa trong cây làm việc không lọt vào yêu cầu.
4. `--log` là đường duy nhất cho chữ ngoài git (log test, góp ý review). Log qua `scripts/pkg_secret_scan.py`, không chứa giá trị của biến môi trường có tên gợi bí mật, dài tối đa 400.000 byte.
5. Không đọc khoá API. Header mang chữ giả cố định; proxy của môi trường thay. Thiếu khoá thì API trả lỗi và lệnh ra mã 10.

### 2.3 Đếm lượt và biên nhận
1. Mỗi lời gọi có thư mục `ops/specs/<packet_id>/deepseek/<lease_id>/goi-N/` trong `--ho-so`: `bien_nhan.json`, `tra_loi.txt`, `log-*.txt`.
2. Biên nhận `deepseek_goi.v1` ghi trước khi chạm mạng với `trang_thai: dang_goi`, nên tiến trình chết giữa chừng vẫn mất lượt.
3. Trạng thái cuối: `xong` (`finish_reason: stop`), `bi_cat` (`length`), `dut` (còn lại), `api_tu_choi` (lỗi HTTP, hoặc yêu cầu chưa gửi xong). Chỉ `api_tu_choi` không tính lượt. Đây là cách hiểu điều c của `ADR-0071`; packet ghi nó vào ADR.
4. Đã có ba lượt tính thì từ chối, mã 9, không chạm API.
5. Lượt sau chỉ chạy khi mọi lượt tính trước đó đã ở trên origin, nguyên byte. Origin có lượt mà hồ sơ thiếu, hoặc biên nhận khác bản trên origin: từ chối.
6. Lượt sửa bắt buộc có `--log`; lượt soạn đầu không nhận `--log`. Lượt sửa kể lại đủ hội thoại: yêu cầu, từng câu trả lời `xong`, từng log.
7. `goi` dừng khi `HO_CANON` trên `origin/master` chưa có họ `deepseek` (điều h).

### 2.4 Bản vá
1. Dạng cụm: `TEP`, `TIM`, `THAY`, `HET`, mỗi dòng dấu mở đầu bằng `@@` cộng 8 ký tự hex suy từ `lease_id`. Dấu sai chỗ, cụm cụt, không có cụm nào: từ chối cả bản vá.
2. Mỗi lượt trả TOÀN BỘ bản vá so với nền. Các cụm áp lần lượt.
3. `TIM` phải khớp trọn dòng, đúng một chỗ. `TIM` rỗng chỉ cho tệp chưa có. Tệp ngoài write set, tệp có CR, bản vá không đổi gì: từ chối.
4. `ap`: worktree phải sạch; ghi đúng kết quả tính từ nền cho mọi tệp write set, nên bản vá lượt sau không chồng lên lượt trước.
5. `kiem --commit SHA`: đạt khi mọi tệp write set của commit bằng nền cộng bản vá của lượt tính cuối cùng, và commit không đổi tệp nào ngoài write set. In `deepseek_kiem.v1` có số dòng thêm thật và số dự kiến.
6. `ap` và `kiem` đòi `tra_loi.txt` khớp băm trong biên nhận.

### 2.5 Mã thoát
0 đạt · 2 sai đối số · 4 lease hoặc hồ sơ không cho phép · 7 nội dung không được gửi · 9 hết lượt · 10 API từ chối · 11 lượt gọi không dùng được · 12 bản vá sai dạng hoặc không áp được · 13 commit khác bản vá.

### 2.6 `ADR-0071` và tài liệu
- Điều c: thêm câu nói lời gọi nào không tính (§2.3 mục 3).
- Điều h: "packet kế tiếp" thành hai packet, công cụ rồi biên nhận.
- Điều k: nêu điều nào nay do công cụ đọc, và nói rõ công cụ chỉ giữ được khi phiên gọi API qua nó.
- `docs/prompts/MANUAL_SUCCESSOR_HANDOFF_D0.md`: danh sách provider của `executor` thêm `deepseek`.

## 3. write_set

1. `ops/deepseek_ban_va.py`
2. `ops/deepseek_ban_va_test.py`
3. `.claude/dev/ci_dang_ky_test.py`
4. `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`
5. `docs/prompts/MANUAL_SUCCESSOR_HANDOFF_D0.md`

Bản thử: 414, 363, 1, 8 và 1 dòng thêm, tổng 787 (`git diff --numstat`, 13:04Z), chép ở `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch` của nhánh đặc tả. Vượt 450 của `ADR-0053`:

```yaml
nang_tran:
  ai_nang: ducthangho   # CHƯA DUYỆT; chỉ có hiệu lực khi chủ kho duyệt băm đặc tả này kèm khối này
  can_cu: >-
    Hai tệp mới của một công cụ chiếm 777 trong 787 dòng. Tách goi khỏi ap và kiem thì mỗi nửa vẫn cần phần đọc lease, đọc hồ sơ
    và giàn kho git cùng API giả; nửa goi ước tính còn khoảng 600 dòng, vẫn vượt 450. Diff trên tệp có sẵn chỉ 10 dòng.
    Tiền lệ cùng loại: #1878, 1.549 dòng, 3 tệp.
  tran_cu: 6 tệp / 450 dòng thêm (ADR-0053)
  tran_moi: 5 tệp / 900 dòng thêm
```

## 4. ngoai_pham_vi

- `ops/bien_nhan_v2.py`, `HO_CANON`, `.claude/dev/packet_loop_test.py`: packet biên nhận.
- `.claude/dev/launcher.py`: không cần. `launcher run` bọc tiến trình agent; ở đây là một lời gọi HTTP, biên nhận do công cụ ghi.
- Điều i của `ADR-0071` (không cấp lease thứ tư trước lần xem lại), điều f vế chủ kho chỉ định: vẫn là kỷ luật.
- Chạy test: phiên Claude chạy và lấy log. Công cụ không chạy mã do DeepSeek soạn.
- Xoá tệp, đổi mode, tệp nhị phân: không nhận trong bản vá.
- Cấp lease `deepseek` thật: chỉ sau khi packet biên nhận land.

## 5. muc_tieu

1. (`ops/deepseek_ban_va.py`) §2.1 tới §2.5.
2. (`ops/deepseek_ban_va_test.py`) các ca và đột biến của §6.
3. (`.claude/dev/ci_dang_ky_test.py`) đăng ký bộ ca để job `gate-registry` chạy.
4. (`docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`) §2.6.
5. (`docs/prompts/MANUAL_SUCCESSOR_HANDOFF_D0.md`) §2.6.

## 6. nghiem_thu

Mỗi ca chạy trên kho git tạm có origin bare thật, cổng lease thật và bộ quét bí mật thật. API giả ghi mọi yêu cầu nhận được; ca đọc nhật ký ấy. Đột biến chỉ tính là giết khi ca nêu cạnh nó đỏ bằng assertion mang đúng tên ca.

| Ca | Đo gì | Đột biến phải làm nó đỏ |
|---|---|---|
| `goi_du` | §2.2 mục 1, 5; các trường biên nhận; không gửi tệp ngoài danh sách | bỏ ADR; dùng khoá từ môi trường |
| `ba_luot` | §2.3 mục 4, 5, 6; hội thoại đủ ở lượt 3; lượt 4 không chạm API | trần 4; bỏ đòi đã đẩy; bỏ đòi log; chỉ kể lượt cuối; bỏ log cũ |
| `log_luot_dau` | lượt đầu không nhận log | nhận log |
| `tinh_luot` | §2.3 mục 2, 3: HTTP 402, lỗi nối, bị cắt, đứt, bản vá không áp được | tính cả từ chối; chỉ tính lượt xong; ghi sau mạng; `length` thành xong; đứt thành xong; lỗi nối tính lượt |
| `so_tren_origin` | §2.3 mục 5 | bỏ quét origin; bỏ so biên nhận |
| `log_bi_mat` | §2.2 mục 4, ba vế; không chạm API khi bị chặn | ba đột biến, mỗi vế một |
| `nguon_cong_khai` | §2.1 mục 4, §2.2 mục 3 | bỏ phép tổ tiên; đọc cây làm việc |
| `lease_sai` | §2.1 mục 2, 3, 5, chín đầu vào, kể cả YAML hỏng không được sập; không chạm API | bỏ hạn; bỏ cổng lease; chưa đăng vẫn qua; mọi provider; mọi vai; bỏ `spec_hash`; bỏ phép đường dẫn; bỏ dạng tên; lease hỏng làm sập |
| `ho_canon` | §2.3 mục 7, kể cả khi chữ `deepseek` chỉ nằm trong chú thích | bỏ chốt; khớp cả chú thích |
| `nguon_yeu_cau` | §2.2 mục 1, 2; ADR thiếu; CR; đường dẫn bẩn | bốn đột biến, mỗi vế một |
| `ban_va_sai` | §2.4 mục 1, 3, chín bản vá sai; hai cụm áp lần lượt; dòng dữ liệu mở đầu bằng `@@` | ngoài write set; nhiều chỗ; khớp giữa dòng; ghi đè tệp cũ; không đổi gì; bản vá cụt |
| `ap_kiem` | §2.4 mục 4, 5, 6 | bỏ đòi sạch; để lại tệp của lượt trước; bỏ so nội dung; bỏ so ngoài write set; bỏ băm |

Tiêu chí:

| Mã | Phép đo | Nền | Bản thử (13:04Z) | Làm nó đỏ |
|---|---|---|---|---|
| T1 | `python ops/deepseek_ban_va_test.py` | không có tệp | `12/12 ca QUA · 47/47 dot bien GIET`, 16 giây | bất kỳ đột biến nào trong bảng |
| T2 | `python .claude/dev/ci_dang_ky_test.py`: dòng `ĐĂNG KÝ` có hai số bằng nhau | 42/42 | 43/43 | bỏ dòng đăng ký khi tệp test còn |
| T3 | `packet_loop.py adr-song` và `doctrine-scan` | sạch | sạch | cổng sẵn có, không thử đột biến riêng |
| T4 | `ruff check --select F` trên ba tệp mã | delta 0 | delta 0 | biến không dùng |
| T5 | reviewer đối chiếu bốn điểm của §2.6 với hai tệp tài liệu, và điều k với mã | chưa sửa | đủ bốn | phép đọc của reviewer, không có máy đo |
| T6 | số dòng thêm của PR, `git diff --numstat` | không áp dụng | 787 | vượt 900 thì dừng trước review |

## 7. luat_dung

- Trần và lớp lặp: `ADR-0069` Q2, Q3, Q4. Trần kích thước: khối `nang_tran` ở §3.
- Vòng review và approve: `ADR-0060` M1, protocol §12.
- Điểm hỏi chủ kho: E2 cho `nang_tran`; E4 cho duyệt băm, cấp lease, audit và merge (§8). E1, E3 theo `ADR-0067` khi phát sinh.

## 8. pham_vi_e

- **E4: coi là chạm.** Công cụ gửi nội dung kho tới một dịch vụ ngoài khi được chạy. Nội dung ấy đã công khai, nhưng gửi rồi thì không thu lại được, nên khai theo hướng chặt.
- **E5: không chạm.** Không sửa cổng cấp lease, cổng merge hay danh sách người có thẩm quyền. Điều c của `ADR-0071` có thêm câu giải thích cách đếm; chủ kho duyệt câu ấy cùng lúc duyệt băm.
- Hệ quả theo `ADR-0067`: chủ kho duyệt băm sau khi review approve; chủ kho cấp lease; audit `human_audited`; chủ kho duyệt merge neo SHA, không tự merge.
- Hỏi duyệt băm, `nang_tran` và cấp lease trong một lượt. Mang theo: băm; năm tệp và số dòng; lệnh `goi` là hành động ra ngoài, đích là `api.deepseek.com`, không hoàn tác được phần đã gửi; cần 787 dòng trên trần cũ 450.
- Review và test của packet này không gọi API thật.

## 9. hinh_dang_ke_thua

#1899 hoàn tất bình thường, không dừng cứng và không tách theo `ADR-0069` Q3, nên không lớp nào mang số đếm sang. Các lớp từng lặp ở đó vẫn là điểm phải soi:

| Lớp ở #1899 (số lần) | Chỗ packet này tránh |
|---|---|
| `loi-phep-do-thanh-dat` (3), `bang-chung-kiem-trong` (3) | §6 lập từ kết quả đã chạy; ca âm kiểm cả mã lẫn thông báo |
| `ca-khong-do-dau-ra-hop-dong` (2) | mười một ca đi qua `main()`; `ban_va_sai` gọi thẳng `tinh_dich`, hàm mà cả ba lệnh dùng |
| `lo-vai-va-danh-tinh-hai-cong` (2) | không chép luật danh tính; gọi cổng lease thật |
| `thieu-dong-bo-protocol-va-luat-quan-tri` (2) | T5; protocol không cần sửa vì §20 chỉ trỏ `ADR-0071` |

## 10. chua_do_duoc

- Windows: chưa chạy bộ ca; đo theo `ADR-0060` M3.
- Chất lượng bản vá trên packet thật: chưa có packet nào. Ba lượt gọi thử chỉ đo dạng cụm.
- Kho có đang công khai không: công cụ không tự kiểm, nó chỉ kiểm commit nằm trên `origin/master` hay nhánh lease.
- Phiên gọi API không qua công cụ, hoặc xoá biên nhận trước khi đẩy: không gì phát hiện.
- Hai phiên gọi cùng lúc từ hai máy: lần đẩy sau sẽ xung đột, nhưng lời gọi thừa đã xảy ra.
- Bộ quét bí mật chỉ biết sáu mẫu và giá trị biến môi trường; bí mật dạng khác trong log do phiên tự soát.
- API có giữ nguyên dạng SSE và `finish_reason` hay không là việc của nhà cung cấp; đổi thì lượt ra `dut`, mã 11.

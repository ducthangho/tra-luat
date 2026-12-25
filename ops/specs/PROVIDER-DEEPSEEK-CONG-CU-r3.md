tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# PROVIDER-DEEPSEEK-CONG-CU r3: công cụ gửi yêu cầu cho DeepSeek, áp bản vá, ghi biên nhận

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
| Bản chiếu dựng lại từ tệp lease (`dung_than`) so với comment bot thật, trên lease `wp1899-r3-g1-claude` | bản lúc đăng: khớp; bản đã sửa khi rút: lệch | 13:58Z |
| `urllib` khi máy chủ nhận trọn yêu cầu rồi đóng, không dòng trạng thái | ném `RemoteDisconnected`, không phải `URLError`: `do_open` chỉ bọc `h.request()`, không bọc `getresponse()` | 13:58Z |
| `.gitattributes` của kho | `* text=auto eol=lf`: checkout trên Windows ra LF dù `core.autocrlf` bật | 13:58Z |
| Kích thước hai tệp lớn nhất có thể nằm trong write set | `packet_loop.py` 521.155 byte, `packet_loop_test.py` 1.572.765 byte: cần gửi theo đoạn | 12:54Z |

## 2. Hợp đồng

Tệp `ops/deepseek_ban_va.py`, ba lệnh `goi`, `ap`, `kiem`. Cả ba nhận `--lease origin/<nhánh>:ops/leases/<tên>.yaml`, `--ho-so <worktree nhánh hồ sơ>`, `--goc <kho>` (mặc định là kho chứa công cụ).

### 2.1 Đọc lease (một hàm `doc_lease`, dùng chung)
1. `remote.origin.url` phải là `github.com/ducthangho/tra-luat`. `git fetch --prune` mọi nhánh và tag `luu-tru/*`, để nhánh hay tag đã xoá trên máy chủ không còn được tin, lấy đầu nhánh lease từ `ls-remote`, dựng worktree tạm tại commit ấy. Tệp lease phải là tệp thường.
2. `role: executor`, `provider: deepseek`, và qua `kiem()` của `ops/lease_publish.py` (bỏ riêng chốt hạn, kiểm ở mục 4).
3. **Lease là bản đã đăng.** `dung_than(lease)` phải bằng từng chữ một comment của `github-actions[bot]` trên Packet Issue của kho chuẩn, đọc qua `gh api` với `GH_HOST` ghim `github.com` và tên kho ghim trong mã, không lấy từ biến môi trường; trang lệch dạng coi như không có comment; chỉ chuẩn hoá xuống dòng và khoảng trắng hai đầu. Chưa đăng, người khác đăng, hay tệp bị sửa sau khi đăng (nới `write_set`, đổi hạn, rút lease) đều bị từ chối.
4. **Lease còn hiệu lực**, chỉ với `goi` và `ap`, đủ ba vế:
   - còn hạn theo `lease_expires_at_utc`, trường mà cổng lease đọc; `lease_until` không ai đọc nên công cụ cũng không;
   - mọi bản mang cùng `lease_id`, ở mọi đường và mọi ref mà cổng lease quét, giống hệt nhau. Bản bị thay, bị rút hay bị sửa trên một nhánh làm bản gốc còn sót ở nhánh khác mất hiệu lực, dù lease thay nó đã hết hạn;
   - với từng tệp write set, `ai-dang-giu` của cổng lease trả đúng `NGƯỜI_GIỮ 1: <lease_id>`. Lệnh ấy là luật của kho về lease chồng nhau và sổ thu hồi, và nó từ chối khi nhánh cục bộ tụt sau origin.
5. `kiem` chạy được sau land: không đòi mục 4, và nhận `--lease <OID40>:<đường>` để trỏ đúng bản lúc đăng khi tệp đã bị sửa lúc rút. `goi`, `ap` không nhận dạng ấy.
6. Kiểu chặt, không ép kiểu: `write_set` là danh sách chuỗi đường dẫn sạch; `effective_write_set` nếu có phải bằng `write_set`; `spec_path` sạch; `packet_id`, `lease_id` khớp `[A-Za-z0-9][A-Za-z0-9_-]{0,99}`, vì chúng thành đường dẫn.
7. Nền là `start_from_sha`, vắng thì `base_sha`; phải nằm trong lịch sử `origin/master` (`rev-list nền --not origin/master` rỗng; mọi lệnh git chạy với `--no-replace-objects`). Đặc tả đọc tại commit lease, băm phải bằng `spec_hash`.

### 2.2 Nội dung gửi
1. Đặc tả; danh sách write set; mọi tệp write set ở nền; mọi tệp `docs/adr/NNNN-*.md` mà đặc tả viện dẫn. ADR được viện dẫn mà nền không có đúng một tệp thì từ chối.
2. `--tep P` gửi thêm một tệp của nền. `--doan P:A-B` gửi đoạn thay cho cả tệp.
3. Mọi thứ trên, và mọi câu trả lời hay log của lượt trước, đọc từ object git đã ở trên origin. Sửa trong cây làm việc không lọt vào yêu cầu. Đặc tả nằm trên nhánh lease của origin, tức đã công khai, nên không quét lại.
4. `--log` là đường duy nhất cho chữ chưa ở trên origin (log test, góp ý review). Mọi log qua `scripts/pkg_secret_scan.py`; không chứa giá trị dài từ 8 ký tự của biến môi trường có tên khớp `TOKEN SECRET PASS KEY PAT CRED AUTH COOKIE` (`PATH` không tính); tổng các log của một lượt tối đa 400.000 byte. Log lưu và gửi ở dạng LF.
5. Không đọc khoá API. Header mang chữ giả cố định; proxy của môi trường thay. Thiếu khoá thì API trả lỗi và lệnh ra mã 10.
6. Biên nhận và màn hình chỉ có mã HTTP hoặc tên lớp lỗi, không có thân lỗi của API hay proxy. Không đi theo chuyển hướng HTTP.

### 2.3 Đếm lượt và biên nhận
1. Mỗi lời gọi có thư mục `ops/specs/<packet_id>/deepseek/<lease_id>/goi-N/`: `bien_nhan.json` (`deepseek_goi.v1`), `tra_loi.txt`, `log-*.txt`. `goi` là số thư mục; `luot` là số lượt tính, 1 tới 3.
2. **Sổ là origin, không phải ổ đĩa.** `doc_so` hợp thư mục của lease trên MỌI nhánh origin và mọi tag `luu-tru/*`, đọc nội dung từ object git. Hai ref giữ hai bản khác nhau của cùng một `goi-N`, số không liền mạch, có mục lạ, hay đường ấy không phải thư mục: từ chối. `--ho-so` có tệp chưa đẩy hoặc khác bản trên origin: từ chối. Luật này áp cho cả ba lệnh, nên lượt nào cũng phải đẩy trước lệnh kế tiếp.
3. Trong mỗi `goi-N`, tập tệp và băm của `tra_loi.txt`, từng log phải khớp biên nhận, mọi tệp là UTF-8; biên nhận phải đúng `schema`, `lease_id`, `nen`, `goi` và có `trang_thai` cuối thuộc tập đóng ở mục 5. Lệch, thiếu khoá hay JSON hỏng: lượt ấy là `hong`, vẫn tính, không dùng được, không được kể lại.
4. Thư mục của lượt dựng đủ trong thư mục tạm rồi đổi tên một lần, với `trang_thai: dang_goi`, TRƯỚC khi chạm mạng. Lỗi đĩa trước lúc ấy không mất lượt; tiến trình chết sau lúc ấy thì mất.
5. Trạng thái cuối: `xong` (`finish_reason: stop`), `bi_cat` (`length`), `api_tu_choi`, `dut` (mọi thứ khác). `api_tu_choi` chỉ gồm HTTP 4xx trừ 408 và 499, và lỗi chắc chắn chưa nối được: không phân giải được tên, bị từ chối nối, chứng chỉ sai, proxy từ chối mở đường hầm. HTTP 3xx, 5xx, 408, 499, hết giờ hay đứt trong hoặc sau khi gửi đều là `dut`. Chỉ `api_tu_choi` không tính lượt. Đây là cách hiểu điều c của `ADR-0071`; packet ghi nó vào ADR.
6. Đã có ba lượt tính thì từ chối, mã 9, không chạm API.
7. Lượt sửa bắt buộc có `--log`; lượt soạn đầu không nhận `--log`. Lượt sửa kể lại đủ hội thoại: yêu cầu, từng log, từng câu trả lời `xong`.
8. `goi` dừng khi `HO_CANON` trên `origin/master` chưa có họ `deepseek` (điều h).

### 2.4 Bản vá
1. Dạng cụm: `TEP`, `TIM`, `THAY`, `HET`, mỗi dòng dấu là `@@` cộng 8 ký tự hex suy từ `lease_id`, một dấu cách, rồi từ khoá, không thừa ký tự nào. Dấu sai chỗ, cụm cụt, dòng `TEP` không có cụm, không có cụm nào, có CR hay NUL ở bất kỳ đâu: từ chối cả bản vá.
2. Mỗi lượt trả TOÀN BỘ bản vá so với nền. Các cụm áp lần lượt.
3. `TIM` phải khớp trọn dòng, đúng một chỗ. `TIM` rỗng khi và chỉ khi tệp chưa có. Tệp ngoài write set, bản vá không đổi gì, hay để lại tệp rỗng: từ chối.
4. Tệp write set ở nền phải là tệp thường, UTF-8, LF, không rỗng, kết thúc bằng xuống dòng; không thì `goi` từ chối TRƯỚC khi gọi API. Nhờ vậy mọi bản vá diễn tả được đúng từng byte, không cần sửa ngầm cuối tệp.
5. `ap`: worktree phải sạch; ghi đúng kết quả tính từ nền cho mọi tệp write set, nên bản vá lượt sau không chồng lên lượt trước. Tên tệp hiểu theo nghĩa đen, kể cả khi có ký tự glob.
6. `kiem --commit SHA`: đạt khi mọi tệp write set của commit, cả mode, bằng nền cộng bản vá của lượt tính cuối cùng, và commit không đổi tệp nào ngoài write set. In `deepseek_kiem.v1` có số dòng thêm thật và số dự kiến.

### 2.5 Mã thoát
0 đạt · 2 sai đối số · 4 lease hoặc hồ sơ không cho phép · 7 nội dung không được gửi · 9 hết lượt · 10 API từ chối · 11 lượt gọi không dùng được · 12 bản vá sai dạng hoặc không áp được · 13 commit khác bản vá.

### 2.6 `ADR-0071` và tài liệu
- Điều c: thêm câu nói lời gọi nào không tính (§2.3 mục 5).
- Điều h: "packet kế tiếp" thành hai packet, công cụ rồi biên nhận.
- Điều k: nêu từng vế nay do công cụ đọc, ba điều kiện để các vế ấy có nghĩa (gọi API qua công cụ; không bỏ hay xoá biên nhận; chạy `kiem` trên đúng commit cuối trước khi hỏi duyệt merge, vì không cổng merge nào gọi nó), và từng vế còn là kỷ luật.
- `docs/prompts/MANUAL_SUCCESSOR_HANDOFF_D0.md`: danh sách provider của `executor` và dòng `model_family` thêm `deepseek`, khớp protocol §7.

## 3. write_set

1. `ops/deepseek_ban_va.py`
2. `ops/deepseek_ban_va_test.py`
3. `.claude/dev/ci_dang_ky_test.py`
4. `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`
5. `docs/prompts/MANUAL_SUCCESSOR_HANDOFF_D0.md`

Bản thử: 460, 563, 1, 10 và 2 dòng thêm, tổng 1.036 (`git diff --numstat`, 14:27Z), chép ở `ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch` của nhánh đặc tả. Vượt trần 450 của `ADR-0053` 586 dòng:

```yaml
nang_tran:
  ai_nang: ducthangho   # CHƯA DUYỆT; chỉ có hiệu lực khi chủ kho duyệt băm đặc tả này kèm khối này
  can_cu: >-
    Hai tệp mới của một công cụ chiếm 1.023 trong 1.036 dòng. Tách goi khỏi ap và kiem thì mỗi nửa vẫn cần phần đọc lease, đọc hồ sơ
    và giàn kho git cùng API giả; nửa goi ước tính còn khoảng 800 dòng, vẫn vượt 450. Diff trên tệp có sẵn chỉ 13 dòng.
    Tiền lệ cùng loại: #1878, 1.549 dòng, 3 tệp.
  tran_cu: 6 tệp / 450 dòng thêm (ADR-0053)
  tran_moi: 5 tệp / 1.200 dòng thêm
```

Khối này chép nguyên vào lease (`ADR-0053`).

## 4. ngoai_pham_vi

- `ops/bien_nhan_v2.py`, `HO_CANON`, `.claude/dev/packet_loop_test.py`: packet biên nhận.
- `.claude/dev/launcher.py`: không cần. `launcher run` bọc tiến trình agent; ở đây là một lời gọi HTTP, biên nhận do công cụ ghi.
- Điều i của `ADR-0071` (không cấp lease thứ tư trước lần xem lại), điều f vế chủ kho chỉ định: vẫn là kỷ luật.
- Chạy test: phiên Claude chạy và lấy log. Công cụ không chạy mã do DeepSeek soạn.
- Xoá tệp, đổi mode, tệp nhị phân, tệp rỗng, tệp không kết thúc bằng xuống dòng: không nhận. Packet cần chúng thì không hợp với DeepSeek.
- Cấp lease `deepseek` thật: chỉ sau khi packet biên nhận land.

## 5. muc_tieu

1. (`ops/deepseek_ban_va.py`) §2.1 tới §2.5.
2. (`ops/deepseek_ban_va_test.py`) các ca và đột biến của §6.
3. (`.claude/dev/ci_dang_ky_test.py`) đăng ký bộ ca để job `gate-registry` chạy.
4. (`docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`) §2.6.
5. (`docs/prompts/MANUAL_SUCCESSOR_HANDOFF_D0.md`) §2.6.

## 6. nghiem_thu

Mỗi ca chạy trên kho git tạm có origin bare thật; cổng lease (`kiem`, `ai-dang-giu`, `dung_than`) và bộ quét bí mật là bản thật của kho. Đồ giả giữ trạng thái: API giả ghi mọi yêu cầu nhận được, `gh` giả trả đúng các comment đã đăng. Ca chỉ khẳng định ở luồng chính; luồng máy chủ giả chỉ ghi điều nó thấy. Đột biến chỉ tính là giết khi ca nêu cạnh nó đỏ bằng assertion mang đúng tên ca.

Ma trận vế của §2, ca, đột biến (tên đột biến như trong bộ ca):

| Vế | Ca | Đột biến |
|---|---|---|
| 2.1.1 origin, nhánh không tồn tại | `lease_sai` | `bo_chot_origin` |
| 2.1.2 vai, provider, cổng lease, YAML hỏng không sập | `lease_sai` | `moi_vai` `moi_provider` `bo_cong_lease` `lease_hong_sap` |
| 2.1.3 bản đã đăng: chưa đăng, người khác đăng, sửa sau khi đăng, trang lệch dạng, biến môi trường trỏ kho và host khác | `lease_sai` | `bo_ban_chieu` `ai_dang_cung_duoc` `trang_lech_sap` `gh_host_la` |
| 2.1.4 hạn; bản gốc còn ở nhánh khác sau khi lease bị rút, hoặc bị thay bởi lease đã hết hạn; lease chồng | `lease_sai` `sau_land` | `bo_han` `ap_bo_han` `bo_ban_khac` `bo_nguoi_giu` |
| 2.1.5 `kiem` sau land; `goi` không nhận OID | `sau_land` `lease_sai` | `kiem_doi_han` `goi_nhan_oid` |
| 2.1.6 kiểu chặt | `lease_sai` | `ws_chuoi` `bo_duong_ws` `bo_duong_spec` `bo_effective` `bo_dang_ten` `bo_dang_lease_id` |
| 2.1.7 nền công khai, kể cả commit rời bị `git replace` che; rơi về `base_sha` (vế đạt); `spec_hash` | `nguon_cong_khai` `lease_sai` | `bo_to_tien` `bo_base_sha` `bo_spec_hash` |
| 2.2.1 tệp và ADR gửi đi; ADR thiếu, trùng | `goi_du` `nguon_yeu_cau` | `bo_adr` `adr_thieu_duoc_qua` `adr_trung_duoc_qua` |
| 2.2.2 `--tep`, `--doan` | `nguon_yeu_cau` | `bo_vuot_cuoi` `bo_duong_them` |
| 2.2.3 đọc object git | `nguon_cong_khai` `ho_so` | `doc_cay_lam_viec` `bo_so_cuc_bo` |
| 2.2.4 quét log, biến môi trường, trần tổng đúng biên, LF | `log_bi_mat` `ba_luot` | `bo_quet_bi_mat` `bo_quet_env` `env_12` `bo_tran_log` `tran_log_lech_mot` `log_giu_cr` |
| 2.2.5 khoá giả | `goi_du` | `khoa_that` |
| 2.2.6 không ghi thân lỗi; không đi theo 302 | `tinh_luot` `loi_may_chu` | `ghi_than_loi` `theo_chuyen_huong` |
| 2.3.1 trọn tập khoá của biên nhận | `goi_du` | giết chung với `bo_adr` qua trường `nguon` |
| 2.3.2 sổ trên origin: chưa đẩy, sửa, lệch nhánh, thiếu số, hồ sơ cục bộ rỗng, chỉ còn ở tag, tag đã xoá, đường không phải thư mục | `ho_so` `ba_luot` | `bo_so_cuc_bo` `bo_lech_nhanh` `bo_lien_tuc` `bo_tag_luu_tru` `bo_prune` `bo_loai_cay` |
| 2.3.3 `hong`: sửa `tra_loi.txt`, sửa log, JSON hỏng, thiếu từng khoá; vẫn tính, không kể lại, không sập | `ho_so` | `bo_bam_ho_so` `bo_trang_thai` `bo_khoa_schema` `bo_khoa_goi` |
| 2.3.4 giữ lượt trước mạng | `tinh_luot` | `ghi_sau_mang` |
| 2.3.5 phân loại trạng thái: 302, 402, 408, 429, 499, 504; bốn loại lỗi nối và lỗi gửi; bị cắt; đứt sau khi gửi; lý do lạ, không lý do | `tinh_luot` `loi_may_chu` `dut_sau_khi_gui` | `tinh_ca_tu_choi` `chi_tinh_luot_xong` `cut_thanh_xong` `la_thanh_xong` `mien_3xx` `mien_5xx` `mien_408` `mien_499` `loi_noi_tinh_luot` `mien_moi_urlerror` `tunnel_tinh_luot` `dut_khong_tinh` |
| 2.3.6 trần | `ba_luot` `tinh_luot` | `tran_4` |
| 2.3.7 log và hội thoại | `ba_luot` `log_luot_dau` | `bo_doi_log` `nhan_log_luot_dau` `bo_lich_su` `bo_log_cu` `bo_tra_loi_cu` |
| 2.3.8 `HO_CANON`, kể cả chữ trong chú thích | `ho_canon` | `bo_ho_canon` `ho_canon_ca_chu_thich` |
| 2.4.1 dạng cụm, CR, NUL, dấu của lease khác | `ban_va_sai` `nguon_yeu_cau` | `nhan_cum_cut` `nhan_tep_treo_cuoi` `nhan_tep_treo_giua` `noi_dong_dau` `bo_chot_nul` `bo_chot_cr` |
| 2.4.2, 2.4.3 áp lần lượt, khớp, write set | `ban_va_sai` | `khop_nhieu_cho` `khop_giua_dong` `bo_chot_tim_rong` `bo_chot_ws` `khong_doi_duoc_qua` `de_tep_rong` |
| 2.4.4 cuối tệp | `nguon_yeu_cau` `ban_va_sai` | `bo_xuong_dong_cuoi` |
| 2.4.5 `ap`, tên tệp có `[` | `ap_kiem` | `bo_chot_sach` `de_lai_tep_luot_truoc` |
| 2.4.6 `kiem`, kể cả đổi mode | `ap_kiem` | `kiem_bo_noi_dung` `kiem_bo_mode` `kiem_bo_ngoai_ws` `kiem_moi_chu` |

Tiêu chí:

| Mã | Phép đo | Nền | Bản thử (14:27Z) | Làm nó đỏ |
|---|---|---|---|---|
| T1 | `python ops/deepseek_ban_va_test.py` | không có tệp | `15/15 ca QUA · 89/89 dot bien GIET`, hai lượt liền cùng kết quả, mỗi lượt dưới một phút | bất kỳ đột biến nào trong ma trận |
| T2 | `python .claude/dev/ci_dang_ky_test.py`: dòng `ĐĂNG KÝ` có hai số bằng nhau | 42/42 | 43/43 | bỏ dòng đăng ký khi tệp test còn |
| T3 | `packet_loop.py adr-song` và `doctrine-scan` | sạch | sạch | cổng sẵn có, không thử đột biến riêng |
| T4 | `ruff check --select F` trên ba tệp mã | delta 0 | delta 0 | biến không dùng |
| T5 | reviewer đối chiếu từng vế "do công cụ đọc" ở điều k với một dòng của ma trận trên, từng điều kiện và vế kỷ luật ở điều k với §10, câu mới của điều c với §2.3 mục 5, và danh sách provider, `model_family` của tệp D0 với protocol §7 | chưa sửa | khớp | một vế ở điều k không có dòng trong ma trận; phép đọc của reviewer, không có máy đo |
| T6 | số dòng thêm của PR, `git diff --numstat` | không áp dụng | 1.036 | vượt 1.200 thì dừng trước review |

## 7. luat_dung

- Trần và lớp lặp: `ADR-0069` Q2, Q3, Q4. Trần kích thước: khối `nang_tran` ở §3.
- Vòng review và approve: `ADR-0060` M1, protocol §12.
- Điểm hỏi chủ kho: E2 cho `nang_tran`; E4 và E5 cho duyệt băm, cấp lease, audit và merge (§8). E1, E3 theo `ADR-0067` khi phát sinh.

## 8. pham_vi_e

- **E4: coi là chạm.** Lệnh `python ops/deepseek_ban_va.py goi --lease … --ho-so … --model …` gửi nội dung kho tới `api.deepseek.com`. Nội dung ấy đã công khai, nhưng gửi rồi thì không thu lại được, nên khai theo hướng chặt.
- **E5: coi là chạm.** Packet không sửa cổng cấp lease, cổng merge hay danh sách người có thẩm quyền. Nhưng nó thêm vào điều c của `ADR-0071` (Accepted) một ngoại lệ cho cách đếm trần ba lời gọi, và không rõ thì khai là chạm.
- Hệ quả theo `ADR-0067`: QĐ2, chủ kho duyệt băm sau khi review approve; QĐ3, vì chạm E5 nên audit là `human_audited`; QĐ4, chủ kho duyệt merge neo SHA, không tự merge; QĐ5, chủ kho cấp lease.
- Hỏi duyệt băm, `nang_tran` và cấp lease trong một lượt. Mang theo: băm; năm tệp và số dòng; diff của `ADR-0071` và lý do (điều c chưa nói lời gọi hỏng có tính hay không, nên một lỗi mạng có thể ăn hết ba lượt); lệnh, đích và việc không hoàn tác được phần đã gửi; không ai được thêm quyền; trần cũ 450, cần 1.036 tức vượt 586, xin 1.200 để có chỗ vá sau review mã.
- Review và test của packet này không gọi API thật.

## 9. hinh_dang_ke_thua

#1899 hoàn tất bình thường, không dừng cứng và không tách theo `ADR-0069` Q3, nên không lớp nào mang số đếm sang. Các lớp từng lặp ở đó vẫn là điểm phải soi:

| Lớp ở #1899 (số lần) | Chỗ packet này tránh |
|---|---|
| `loi-phep-do-thanh-dat` (3), `bang-chung-kiem-trong` (3) | §6 lập từ kết quả đã chạy; ca âm kiểm cả mã lẫn thông báo |
| `ca-khong-do-dau-ra-hop-dong` (2) | mười bốn ca đi qua `main()`; `ban_va_sai` gọi thẳng `tinh_dich`, hàm mà cả ba lệnh dùng |
| `lo-vai-va-danh-tinh-hai-cong` (2) | không chép luật danh tính; gọi cổng lease thật |
| `thieu-dong-bo-protocol-va-luat-quan-tri` (2) | §6 T5; protocol không cần sửa vì §20 chỉ trỏ `ADR-0071` |

## 10. chua_do_duoc

- Windows: chưa chạy bộ ca; đo theo `ADR-0060` M3.
- Chất lượng bản vá trên packet thật: chưa có packet nào. Ba lượt gọi thử chỉ đo dạng cụm.
- Kho có đang công khai không: công cụ không tự kiểm, nó chỉ kiểm commit nằm trên `origin/master` hay nhánh lease.
- Phiên gọi API không qua công cụ, bỏ biên nhận trước khi đẩy, hay xoá nó khỏi mọi nhánh và tag trên origin: không gì phát hiện.
- Không cổng merge nào gọi `kiem`; phiên phải chạy nó trên commit cuối và chép kết quả vào evidence.
- Đặc tả đã đẩy lên nhánh lease thì không quét bí mật nữa: nó đã công khai trước khi công cụ chạy.
- Sổ thu hồi (`ops/thu-hoi/`): hôm nay `ai-dang-giu` từ chối khi sổ không rỗng. Khi kho kích hoạt sổ, vế này theo đúng luật mà `ai-dang-giu` áp lúc ấy.
- Hai phiên gọi cùng lúc từ hai máy: `doc_so` từ chối khi hai nhánh giữ hai bản khác nhau, nhưng lời gọi thừa đã xảy ra.
- Bộ quét bí mật chỉ biết sáu mẫu của `scripts/pkg_secret_scan.py` và giá trị biến môi trường dài từ 8 ký tự; bí mật dạng khác trong log do phiên tự soát.
- API có đếm tiền cho yêu cầu 4xx hay không: chưa đo; công cụ chỉ đếm lời gọi, không đếm tiền.
- API có giữ nguyên dạng SSE và `finish_reason` hay không là việc của nhà cung cấp; đổi thì lượt ra `dut`, mã 11.

## 11. Đổi so với r2

| Finding | Lớp | Chỗ vá |
|---|---|---|
| C01 | `lease-rc9-khong-bao-dam-hieu-luc` | §2.1 mục 4: đòi mọi bản cùng `lease_id` giống hệt nhau, nên không cần liệt kê từng cách một lease mất hiệu lực; mục 1, 3: `--prune`, tệp thường, ghim `GH_HOST`, trang lệch dạng |
| C02 | `toan-ven-ho-so-va-ro-ri-ngoai-git` | §2.1 mục 7: phép tổ tiên đi qua cùng hàm git với phép đọc; §2.2 mục 6: không đi theo chuyển hướng. `urllib` vốn không gửi lại thân POST khi gặp 307, nó ném `HTTPError`; ca dùng 302, là loại nó có đi theo |
| C03 | `dem-luot-va-an-toan-api-call` | §2.3 mục 2, 3, 5: tag lưu trữ, `--prune`, lược đồ biên nhận, danh sách ĐÓNG các lỗi được miễn thay cho mọi `URLError`, thêm 499 |
| C04 | `ap-ban-va-khong-nguyen-van-va-eol` | đã đóng ở lượt 2; thêm chốt không để lại tệp rỗng |
| C05 | `ca-khong-do-dau-ra-hop-dong` | §6: đủ bảy vế lượt 2 nêu; 14 ca thành 15, 71 đột biến thành 89. Hạn lease trong ca là một giá trị cố định cho cả tiến trình: bản trước tính lại từng giây nên một đột biến lúc chết lúc sống |
| C06 | `thieu-dong-bo-protocol-va-luat-quan-tri` | §2.6, §8, §10: ba điều kiện và các vế kỷ luật của điều k; câu điều c khớp §2.3 mục 5; lý do sửa điều c |

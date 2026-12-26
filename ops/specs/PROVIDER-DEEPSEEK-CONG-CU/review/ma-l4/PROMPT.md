# Review mã lượt 4 (lượt cuối trước khi mở PR nháp): PROVIDER-DEEPSEEK-CONG-CU r3 g3 (Issue #1927)

Bạn là reviewer độc lập (họ OpenAI), không có quyền ghi vào kho. Đây là review MÃ. Thư mục làm việc là clone kho tại đúng SHA ứng viên 52461dec23e750d3180ac662e40c1e0c51a61e6a (nền 4e60843d51c9a9a5e2e2b955744ee73531c6ef53). Chưa push.
Bạn ĐƯỢC chạy lệnh để đo: bộ ca (python3 ops/deepseek_ban_va_test.py, khoảng 2 tới 5 phút tuỳ tải máy), phản chứng tự viết, đột biến. Mọi tệp bạn tạo đặt trong /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap; muốn sửa mã để thử thì sao chép cây sang đó. KHÔNG sửa, commit hay đổi gì trong thư mục làm việc. KHÔNG push, KHÔNG gọi gh, KHÔNG gọi API nào ngoài mạng, KHÔNG đọc hay in biến môi trường, khoá, token, ~/.codex, ~/.claude, ~/.config. Dẫn chứng dạng tệp:dòng. Mỗi finding P2 trở lên phải kèm phản chứng bạn đã chạy và kết quả của nó.

## Đối tượng
- Mã mới: ops/deepseek_ban_va.py (536 dòng), ops/deepseek_ban_va_test.py (650 dòng).
- Tài liệu sửa: docs/adr/0071-deepseek-executor-chi-soan-ban-va.md (điều c, h, k), docs/prompts/MANUAL_SUCCESSOR_HANDOFF_D0.md (dòng model_family và executor).
- Đặc tả đã đóng băng, chủ kho duyệt băm 816a454d1da641d83583daf94cb882a6d41e018f6b51a7b82054592e40188a80: chép ở cuối prompt này là các mục 2 và 6; toàn văn ở /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/dac-ta-r3.md. Đặc tả không phải đối tượng review.
- Mã nền dùng tới: ops/lease_publish.py (kiem, dung_than, _doc_yaml, _doc_gh, _doc_han, ai-dang-giu), scripts/pkg_secret_scan.py, .claude/dev/packet_loop.py (HO_CANON).
- Tệp thứ năm: .claude/dev/ci_dang_ky_test.py, thêm một dòng.
- Hai P3 mang sang từ review đặc tả lượt 3 (lượt 1 đã xét): C01 (lease-rc9-khong-bao-dam-hieu-luc: bản lease ở tag, git replace) và C05 (ca-khong-do-dau-ra-hop-dong: do_GET, hai lỗi nối, symlink). Kiểm chúng đã vá thật trong mã chưa.

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068)
1. Theo TỪNG LỚP: nêu bất biến; liệt kê MỌI chỗ trong mã nó có thể vỡ; kiểm từng chỗ; gộp mọi biểu hiện cùng cơ chế vào một finding; báo hết trong lượt này.
2. Mỗi finding một class_slug ổn định; trùng cơ chế với các lượt đặc tả thì dùng lại slug: lease-rc9-khong-bao-dam-hieu-luc, toan-ven-ho-so-va-ro-ri-ngoai-git, dem-luot-va-an-toan-api-call, ap-ban-va-khong-nguyen-van-va-eol, ca-khong-do-dau-ra-hop-dong, thieu-dong-bo-protocol-va-luat-quan-tri.
3. Phạm vi đe doạ: phiên điều phối làm đúng quy trình nhưng có thể nhầm; máy chủ, mạng, đĩa có thể lỗi. Người cố ý sửa công cụ, giả mạo bot trong chính kho hay xoá ref trên origin nằm ngoài.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. P2 trở lên phải nêu được đầu vào cụ thể và hành vi sai cụ thể trong mã này; gợi ý phong cách hay phòng xa là P3.
5. Mỗi finding P2 trở lên có đề xuất vá cho cả lớp và ca kèm đột biến.

## ĐỐI CHIẾU LƯỢT TRƯỚC
Lượt 3 review f800b76c4bc10842ef7306df918d6a033efc76ad: approve, 0 finding (hồ sơ: /tmp/claude-0/s/017973176297/scratchpad/spec/ops/specs/PROVIDER-DEEPSEEK-CONG-CU/review/ma-l3/VERDICT.md, chỉ để tham khảo). Không có finding nào để xếp nhãn nên `doi_chieu` là mảng rỗng.
Từ đó tới SHA này có đúng ba thay đổi:
1. Ca `lease_sai`: đầu vào đường dẫn có dấu hai chấm đổi từ `a:b` thành `x/a:b`. Lý do: trên Windows, git tự từ chối `a:b` (rc khác 0) nên đột biến `duong_hai_cham` sống; với `x/a:b` thì ca ấy trên Windows cho 33/33 đột biến bị giết.
2. Merge master 4e60843d51c9a9a5e2e2b955744ee73531c6ef53 vào nhánh (không xung đột). Diff của packet: git diff 4e60843d51c9a9a5e2e2b955744ee73531c6ef53 52461dec23e750d3180ac662e40c1e0c51a61e6a, đúng năm tệp, 1.199 dòng thêm (trần chủ kho duyệt: 5 tệp, 1.200 dòng).
3. Một dòng đăng ký bộ ca vào bảng MOI của .claude/dev/ci_dang_ky_test.py. Bộ ca được gọi trong CI qua `python .claude/dev/ci_dang_ky_test.py --chay` (job gate-registry). Kiểm: mẫu có bắt đúng dòng tổng kết không, có nhận oan đầu ra hỏng không (ví dụ 16/17), khoá có trùng không.
Kiểm ba thay đổi ấy, tương tác với master mới (đặc biệt docs/adr/0060, docs/PROTOCOL_DA_PHIEN.md, ops/lease_publish_test.py, .claude/dev/launcher.py), rồi toàn bộ diff cuối. Mức chấm theo đúng định nghĩa.
Đã biết và đã khai: sửa tay biên nhận rồi đẩy thì không phát hiện được (cố ý giả mạo, ngoài phạm vi); bo_quyen và ap_cha_symlink chỉ chạy trên POSIX; bộ ca lâu hơn mốc "dưới một phút" ở T1 của đặc tả; cặp đo Windows chính thức cho SHA này đang chạy riêng.
Trần kích thước còn 1 dòng: đề xuất vá nên thay chỗ có sẵn.

## Điểm cần soi
- _ban_lease: phân tích đầu ra cat-file --batch, rev-list --objects với tree; có bỏ sót hay đọc lệch lease nào không; có chặn oan lease hợp lệ không.
- doc_so, lenh_goi: đường nào gọi được lượt thứ tư, mất lượt oan, hay sập bằng traceback.
- goi_api: phân loại trạng thái, SSE, surrogate; có ghi gì nhạy cảm không.
- tach_ban_va, tinh_dich, lenh_ap, lenh_kiem: byte ra có đúng byte DeepSeek viết không; kiem có đạt oan không; đếm dòng thêm bằng đầu hunk có đúng không.
- Windows: đường dẫn, xuống dòng, đổi tên thư mục, tệp đang mở, mã hoá.
- Bộ ca: ca nào xanh mà không đo gì, đột biến nào chết vì lý do khác.
- ADR-0071 điều c, h, k khớp mã không.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: SHA đã review; phân loại Windows theo ADR-0060 M3 (đi đúng thứ tự các bước, nêu bước khớp); bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp sạch; từng finding (id từ M08, trừ khi finding cũ còn CHƯA VÁ hay VÁ HỜ thì theo luật id của ADR-0069, mức, class_slug, tệp:dòng, cơ chế, đầu vào gây lỗi, đề xuất vá); Đã kiểm và sạch; Không đo được.
Bản ghi máy đọc: GHI vào tệp kết quả (đường dẫn nêu trong lệnh gọi bạn) đúng một đối tượng JSON, là bản ghi verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id `PROVIDER-DEEPSEEK-CONG-CU`, loai `ma`, luot 4, doi_tuong `52461dec23e750d3180ac662e40c1e0c51a61e6a`, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider `codex`, model_family `openai`}, nguon `stdout`, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng các lớp có finding (không có finding thì mảng rỗng; bảng lớp đầy đủ, kể cả lớp sạch, vẫn phải có trong phần chữ), doi_chieu là mảng rỗng (đọc docs/adr/0069-dung-som-vong-va.md cho tên khoá). Không thêm khoá nào khác. In lại đúng đối tượng ấy trong một khối rào json.
DÒNG CUỐI CÙNG của câu trả lời, đứng riêng, sau khối json, đúng một trong hai: KET_LUAN: approve hoặc KET_LUAN: changes_requested

# Đặc tả r3, mục 2 và 6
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


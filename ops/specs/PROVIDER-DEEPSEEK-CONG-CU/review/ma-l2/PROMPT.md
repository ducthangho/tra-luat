# Review mã lượt 2: PROVIDER-DEEPSEEK-CONG-CU r3 g1 (Issue #1927)

Bạn là reviewer độc lập (họ OpenAI), không có quyền ghi vào kho. Đây là review MÃ. Thư mục làm việc là clone kho tại đúng SHA ứng viên 6cf01a77ad4e27b19eb9833a00af49740f26619c (nền c404dd5c7673b923dd0a7e37f5acb8da66468a68). Chưa push.
Bạn ĐƯỢC chạy lệnh để đo: bộ ca (python3 ops/deepseek_ban_va_test.py, khoảng 60 tới 90 giây), phản chứng tự viết, đột biến. Mọi tệp bạn tạo đặt trong /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap; muốn sửa mã để thử thì sao chép cây sang đó. KHÔNG sửa, commit hay đổi gì trong thư mục làm việc. KHÔNG push, KHÔNG gọi gh, KHÔNG gọi API nào ngoài mạng, KHÔNG đọc hay in biến môi trường, khoá, token, ~/.codex, ~/.claude, ~/.config. Dẫn chứng dạng tệp:dòng. Mỗi finding P2 trở lên phải kèm phản chứng bạn đã chạy và kết quả của nó.

## Đối tượng
- Mã mới: ops/deepseek_ban_va.py (526 dòng), ops/deepseek_ban_va_test.py (647 dòng).
- Tài liệu sửa: docs/adr/0071-deepseek-executor-chi-soan-ban-va.md (điều c, h, k), docs/prompts/MANUAL_SUCCESSOR_HANDOFF_D0.md (dòng model_family và executor).
- Đặc tả đã đóng băng, chủ kho duyệt băm 816a454d1da641d83583daf94cb882a6d41e018f6b51a7b82054592e40188a80: chép ở cuối prompt này là các mục 2 và 6. Đặc tả không phải đối tượng review.
- Mã nền dùng tới: ops/lease_publish.py (kiem, dung_than, _doc_yaml, _doc_gh, _doc_han, ai-dang-giu), scripts/pkg_secret_scan.py, .claude/dev/packet_loop.py (HO_CANON).
- Tệp thứ năm của write set, .claude/dev/ci_dang_ky_test.py, CHƯA sửa vì đang thuộc lease của packet khác; đừng báo việc thiếu dòng đăng ký. Lượt review cuối sẽ gồm nó.
- Hai P3 mang sang từ review đặc tả lượt 3 (lượt 1 đã xét): C01 (lease-rc9-khong-bao-dam-hieu-luc: bản lease ở tag, git replace) và C05 (ca-khong-do-dau-ra-hop-dong: do_GET, hai lỗi nối, symlink). Kiểm chúng đã vá thật trong mã chưa.

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068)
1. Theo TỪNG LỚP: nêu bất biến; liệt kê MỌI chỗ trong mã nó có thể vỡ; kiểm từng chỗ; gộp mọi biểu hiện cùng cơ chế vào một finding; báo hết trong lượt này.
2. Mỗi finding một class_slug ổn định; trùng cơ chế với các lượt đặc tả thì dùng lại slug: lease-rc9-khong-bao-dam-hieu-luc, toan-ven-ho-so-va-ro-ri-ngoai-git, dem-luot-va-an-toan-api-call, ap-ban-va-khong-nguyen-van-va-eol, ca-khong-do-dau-ra-hop-dong, thieu-dong-bo-protocol-va-luat-quan-tri.
3. Phạm vi đe doạ: phiên điều phối làm đúng quy trình nhưng có thể nhầm; máy chủ, mạng, đĩa có thể lỗi. Người cố ý sửa công cụ, giả mạo bot trong chính kho hay xoá ref trên origin nằm ngoài.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. P2 trở lên phải nêu được đầu vào cụ thể và hành vi sai cụ thể trong mã này; gợi ý phong cách hay phòng xa là P3.
5. Mỗi finding P2 trở lên có đề xuất vá cho cả lớp và ca kèm đột biến.

## ĐỐI CHIẾU LƯỢT TRƯỚC (bắt buộc, làm trước)
Lượt 1 review bc9d1cd788f066b85bf26cb2a1d5fac0a9df586d, kết luận changes_requested với M01 tới M05; nguyên văn ở cuối prompt. Diff bản vá: git diff bc9d1cd788f066b85bf26cb2a1d5fac0a9df586d 6cf01a77ad4e27b19eb9833a00af49740f26619c.
Trước khi kết luận, xếp TỪNG finding M01 tới M05 vào đúng một nhãn: CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI, ĐÃ VÁ THẬT, kèm phản chứng bạn tự chạy lại trên SHA mới. Đừng nhận lời khai của người vá.
Phạm vi lượt này: năm finding cũ; hồi quy do bản vá sinh ra; và lỗi còn lại của cả hai tệp mã. Lượt sau chỉ nên còn việc xác nhận, nên hãy báo hết trong lượt này.
Người vá khai (cần kiểm): lượt bị API từ chối cố ý không được kể lại vào hội thoại, công cụ in một dòng báo; bốn chỗ trong ap chưa có đột biến riêng (đọc lại byte, chặn thư mục cha symlink, xoá symlink đích, quy --cay về gốc); sửa tay luot hay đoạn trong nguon rồi đẩy thì không phát hiện được, coi là cố ý giả mạo nên ngoài phạm vi; Windows thật chưa đo trên SHA này.
Trần kích thước chủ kho duyệt là 1.200 dòng thêm, hiện 1.185: đề xuất vá nên gọn, gộp hay thay chỗ có sẵn thay vì chồng thêm chốt.

## Điểm cần soi
- _ban_lease: phân tích đầu ra cat-file --batch, rev-list --objects với tree; có bỏ sót hay đọc lệch lease nào không; có chặn oan lease hợp lệ không.
- doc_so, lenh_goi: đường nào gọi được lượt thứ tư, mất lượt oan, hay sập bằng traceback.
- goi_api: phân loại trạng thái, SSE, surrogate; có ghi gì nhạy cảm không.
- tach_ban_va, tinh_dich, lenh_ap, lenh_kiem: byte ra có đúng byte DeepSeek viết không; kiem có đạt oan không; đếm dòng thêm bằng đầu hunk có đúng không.
- Windows: đường dẫn, xuống dòng, đổi tên thư mục, tệp đang mở, mã hoá.
- Bộ ca: ca nào xanh mà không đo gì, đột biến nào chết vì lý do khác.
- ADR-0071 điều c, h, k khớp mã không.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: SHA đã review; phân loại Windows theo ADR-0060 M3 (đi đúng thứ tự các bước, nêu bước khớp); bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp sạch; từng finding (id từ M06, trừ khi finding cũ còn CHƯA VÁ hay VÁ HỜ thì theo luật id của ADR-0069, mức, class_slug, tệp:dòng, cơ chế, đầu vào gây lỗi, đề xuất vá); Đã kiểm và sạch; Không đo được.
Bản ghi máy đọc: GHI vào tệp kết quả (đường dẫn nêu trong lệnh gọi bạn) đúng một đối tượng JSON, là bản ghi verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id `PROVIDER-DEEPSEEK-CONG-CU`, loai `ma`, luot 2, doi_tuong `6cf01a77ad4e27b19eb9833a00af49740f26619c`, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider `codex`, model_family `openai`}, nguon `stdout`, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng các lớp có finding, doi_chieu gồm đúng một dòng cho từng finding M01 tới M05 của lượt 1 theo dạng ADR-0069 Q5 (đọc docs/adr/0069-dung-som-vong-va.md cho tên khoá và tên nhãn). Không thêm khoá nào khác. In lại đúng đối tượng ấy trong một khối rào json.
DÒNG CUỐI CÙNG của câu trả lời, đứng riêng, sau khối json, đúng một trong hai: KET_LUAN: approve hoặc KET_LUAN: changes_requested

# Nguyên văn verdict lượt 1

VERDICT: changes_requested

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/f7ba0ab9/ket-qua.json). Cổng `kiem-verdict` xác nhận **HỢP LỆ**, mã thoát `0`.

SHA đã review: `bc9d1cd788f066b85bf26cb2a1d5fac0a9df586d`  
Tree: `bb50a3a506a0bebee31eb115a5c085cc38c7343f`  
Nền: `c404dd5c7673b923dd0a7e37f5acb8da66468a68`

Reviewer: `codex/openai`; execution surface `codex_service`; transport `machine`. Review Class do classifier tính: `sensitive`. HEAD/tree và trạng thái Git đầu–cuối khớp; không sửa checkout.

**Windows theo ADR-0060 M3:** bước 1 không khớp làn lưu trữ; bước 2 khớp vì mã mới có `subprocess`, `pathlib`, `encoding=` ⇒ **required**, dừng ở bước 2. Chưa đo Windows.

Bảng lớp dưới đây đếm điểm kiểm theo hàm, nhóm ca hoặc điều khoản; không phải số nhánh đã phủ động.

| class_slug | Bất biến | Điểm đã quét | Finding | Trạng thái | Mức mở cao nhất |
|---|---|---:|---|---|---|
| lease-rc9-khong-bao-dam-hieu-luc | Đọc đủ mọi bản lease, chỉ dùng bản còn hiệu lực | 5 | M01 | Mở | P2 |
| toan-ven-ho-so-va-ro-ri-ngoai-git | Hồ sơ tuân thủ cấu trúc, nguồn và mã hóa đã chốt | 7 | M02 | Mở | P2 |
| ap-ban-va-khong-nguyen-van-va-eol | Byte, mode, đối tượng commit và số dòng được kiểm chính xác | 4 | M03 | Mở | P2 |
| dem-luot-va-an-toan-api-call | Đếm lượt đúng và kể lại đầy đủ hội thoại | 5 | M04 | Mở | P2 |
| ca-khong-do-dau-ra-hop-dong | Ca và đột biến đo đúng hành vi hợp đồng | 8 | M05 | Mở | P2 |
| thieu-dong-bo-protocol-va-luat-quan-tri | ADR-0071 c/h/k và D0 khớp đặc tả | 4 | — | Sạch trong phạm vi review | — |

**M01 — P2 — `lease-rc9-khong-bao-dam-hieu-luc`**

Vị trí: [ops/deepseek_ban_va.py:99](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va.py:99), cùng tệp dòng 100–106.

`rev-list --objects` khử trùng theo OID trước khi mã lọc đuôi YAML. Vì thế, một blob có nhiều tên có thể chỉ xuất hiện dưới tên không phải YAML. Bộ lọc `lease_id.encode() in than` còn bỏ qua cách biểu diễn YAML/JSON tương đương.

Phản chứng đã chạy:

- Tag lưu trữ chứa lease `L1` đã `withdrawn` ở `l.yaml`, đồng thời chứa bản sao cùng byte ở `archive.txt`: `_ban_lease` không thấy bản rút; `goi` trả **0**, API giả nhận **1** yêu cầu.
- Biểu diễn ID bằng `"L\u0031"` trong bản rút ở tag cũng cho `goi` trả **0**.

Vá cả lớp bằng cách liệt kê entry của từng tree trước khi khử trùng blob; so ID sau khi parse. Ca bổ sung cần có bản sao khác đuôi và ID biểu diễn tương đương, cùng đối chứng lease hợp lệ. Đột biến phải khôi phục lần lượt việc lọc sau khử trùng và lọc ID bằng byte thô.

**M02 — P2 — `toan-ven-ho-so-va-ro-ri-ngoai-git`**

Vị trí: [ops/deepseek_ban_va.py:174](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va.py:174), đặc biệt dòng 176, 193–206.

Việc duyệt hồ sơ cục bộ bằng `goi-*/*` bỏ sót entry khác; kiểm JSON và đường dẫn cũng chưa bao phủ hợp đồng. Đã đo:

- Thêm `unpublished.txt` ngay dưới thư mục lease: cả `goi`, `ap`, `kiem` vẫn trả **0**.
- Thay thư mục hồ sơ cục bộ bằng tệp thường: `ap` vẫn trả **0**.
- Đổi `bien_nhan.json` sang UTF-16: `ap` vẫn trả **0**, thay vì coi lượt là `hong`.
- Bỏ các trường như `luot`, `nguon`, provider và dấu thời gian: biên nhận vẫn được dùng.
- Entry `extra<TAB>file.txt` trên origin làm `_cay` ném **ValueError** thoát khỏi `main`.

Cần một bộ kiểm chung cho cấu trúc entry, loại tệp, UTF-8 và các trường bắt buộc; phân tách metadata/tên ở TAB đầu tiên. Giữ khả năng hồ sơ cục bộ rỗng nhưng sổ origin vẫn được đếm. Ca đóng lớp phải chạy qua cả ba lệnh; đột biến gồm bỏ duyệt entry lạ, tự nhận UTF-16, bỏ trường bắt buộc và tách mọi TAB.

**M03 — P2 — `ap-ban-va-khong-nguyen-van-va-eol`**

Vị trí: [ops/deepseek_ban_va.py:429](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va.py:429), cùng tệp dòng 441–449.

Ba cửa Git chưa kiểm trực tiếp điều công cụ khẳng định:

- Với `core.autocrlf=true`, `ap` trả **0** nhưng ghi `MOT\r\nhai\r\nba\r\nhai\r\n`, khác byte LF của bản vá.
- Truyền OID của **tree** vào `kiem --commit` vẫn trả **0**, `"khop": true`.
- Với biến thử nghiệm `GIT_DIFF_OPTS=-u3`, cùng commit thêm một dòng bị báo `dong_them: 4`; khi bỏ biến này, kết quả là **1**.

Cần ghi/readback byte nguyên văn, xác nhận object thực sự là commit, và đếm dòng thêm độc lập với context của diff. Ba cửa có cơ chế Git khác nhau nên cần chốt riêng, cùng bộ ca đóng lớp. Đột biến tương ứng: bật lại chuyển đổi checkout, bỏ kiểm object type, và đếm cả context từ hunk header.

**M04 — P2 — `dem-luot-va-an-toan-api-call`**

Vị trí: [ops/deepseek_ban_va.py:386](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va.py:386).

Lượt sửa dựng lại yêu cầu đầu bằng đối số hiện tại, thay vì phục hồi yêu cầu đã gửi. Đã chạy lượt đầu với `--tep b.txt --doan a.txt:2-3`, rồi lượt sửa chỉ có `--log`: cả hai trả **0**, nhưng yêu cầu đầu trong hội thoại mới mất `b.txt` và mất đoạn đã chọn.

Ngoài ra, chuỗi thành công → HTTP 429 kèm log A → sửa kèm log B bỏ hoàn toàn log A, vì vòng kể lại chỉ duyệt `_tinh(so)`.

Cần tách bộ đếm khỏi bộ dựng hội thoại, phục hồi yêu cầu cũ từ nguồn đã neo trên origin và bảo toàn log hợp lệ theo hợp đồng. Ca bổ sung phải so chính xác lịch sử khi đổi/bỏ `--tep`, `--doan` và khi xen lượt bị từ chối; đột biến là dựng lại từ argv mới hoặc lọc lịch sử bằng tập lượt tính.

**M05 — P2 — `ca-khong-do-dau-ra-hop-dong`**

Vị trí: [ops/deepseek_ban_va_test.py:133](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va_test.py:133), cùng tệp dòng 135 và 602–605.

`Ca.chay` đổi ngoại lệ bất kỳ thành kết quả sai rồi phát `TinHieuChotCa`; bộ chấm coi đó là đột biến bị giết đúng ca.

Đã chèn `AttributeError` không liên quan vào đầu `lenh_goi`, gắn ca đích `ba_luot`: `dot_bien` trả **None**, tức ghi nhận **GIẾT**.

Đã kiểm thêm các đột biến hiện có:

- `moi_provider`, `moi_vai`, `ws_chuoi` vẫn từ chối đầu vào sai bằng **rc=4**, nhưng bị tính GIẾT vì câu báo lỗi khác.
- `nhan_symlink` chết tại lỗi hệ điều hành “File name too long”; kết quả này không chứng minh oracle đo đúng chốt mode.

Cần giữ riêng lỗi bất ngờ, assertion về mã thoát và assertion về hành vi; chỉ cấp tín dụng khi đúng thuộc tính đích bị vi phạm. Bổ sung ca tự kiểm với ngoại lệ không liên quan, thay đổi thông báo nhưng giữ hành vi, và đột biến thực sự đổi hành vi. Các chốt dư thừa cần đột biến ghép hoặc ghi nhận tương đương.

**Đối chiếu C01/C05:** các ca tag thông thường, Git replace, `do_GET`, DNS và chứng chỉ đã được bổ sung và chạy đạt. Tuy nhiên C01 còn biểu hiện M01; lớp C05 còn vấn đề M05. Chưa đủ cơ sở đóng hai lớp.

**Đã kiểm và sạch:** dạng cụm, khớp trọn dòng, áp tuần tự, chặn CR/NUL, write set, mode commit, nguồn Git, quét log, các trạng thái HTTP/lỗi nối đã có trong suite và chốt `HO_CANON`. Không báo thiếu đăng ký CI theo phạm vi được giao.

Bằng chứng thực thi trên Linux, Python `3.13.18`, Git `2.43.0`:

| Kiểm tra | Kết quả |
|---|---|
| `python3 -B ops/deepseek_ban_va_test.py` | rc=0; **15/15 ca QUA**; suite báo **110/110 GIẾT**, có giới hạn M05 |
| `python3 -B probes.py`, `probes_more.py`, `probes_final.py` | Mỗi script rc=0; ghi các vi phạm cụ thể ở trên |
| `git diff --check c404dd5c7673b923dd0a7e37f5acb8da66468a68 HEAD` | rc=0 |
| `packet_loop.py kiem-verdict …/ket-qua.json` | rc=0; **HỢP LỆ** |

Các phép đo dùng môi trường `env -i`, dữ liệu giả, origin bare và API loopback. Script và kết quả: [probes.py](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/f7ba0ab9-review/probes.py), [probes.jsonl](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/f7ba0ab9-review/probes.jsonl), [probes_more.jsonl](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/f7ba0ab9-review/probes_more.jsonl), [probes_final.jsonl](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/f7ba0ab9-review/probes_final.jsonl).

**Không đo được / not_run:** Windows native, API/GitHub thật, full CI/selftest, model/effort phục vụ độc lập. Chỉ được cấp trích đoạn đặc tả nên không tái băm toàn văn spec. Không có ca bị `skipped` trong suite đã chạy.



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


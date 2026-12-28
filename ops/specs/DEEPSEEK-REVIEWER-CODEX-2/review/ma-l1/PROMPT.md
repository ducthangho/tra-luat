# Review mã lượt 1: DEEPSEEK-REVIEWER-CODEX-2 r2 g1 (Issue #2113)

Bạn là reviewer độc lập (họ OpenAI), không có quyền ghi vào kho. Đây là review MÃ. Thư mục làm việc là clone kho tại đúng SHA ứng viên 8903af15cda2d36cc9a6aab53b3e8adaeb3e50b0 (nền 70b62c38b9b7f78fd896bdbb399b8a793f141885). Chưa push.
Bạn ĐƯỢC chạy lệnh để đo: ca chọn lọc, phản chứng tự viết, đột biến. Mọi tệp bạn tạo đặt trong /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap; muốn sửa mã để thử thì sao chép cây sang đó. KHÔNG sửa, commit hay đổi gì trong thư mục làm việc. KHÔNG push, KHÔNG gọi gh, KHÔNG gọi API nào ngoài mạng, KHÔNG đọc hay in biến môi trường, khoá, token, ~/.codex, ~/.claude, ~/.config. Dẫn chứng dạng tệp:dòng. Mỗi finding P2 trở lên phải kèm phản chứng bạn đã chạy và kết quả.
Bộ packet_loop_test.py đầy đủ chạy rất lâu, đang chạy riêng ở ngoài: bạn chỉ chạy chọn lọc. Có sẵn trợ giúp /tmp/claude-0/s/017973176297/scratchpad/bnt/loc.py: "python3 loc.py <kho> 0/1 ca ds1899_" (12 ca), "python3 do_t9.py <kho> i/4" (47 đột biến, bác mọi GIẾT nhờ sập) và "python3 do_lease.py <kho>" (63 đột biến cổng lease). bien_nhan_v2_test.py khoảng 4 phút. Đặt PYTHONDONTWRITEBYTECODE=1.

## Đối tượng
- Diff: git diff 70b62c38b9b7f78fd896bdbb399b8a793f141885 8903af15cda2d36cc9a6aab53b3e8adaeb3e50b0, bảy tệp, 284 dòng thêm (trần đã nâng: 7 tệp / 450 dòng).
- Đặc tả đã đóng băng, chủ kho duyệt băm f48eec4a75b94e0e302548b896605807769e14868285c661c205579dea04f3af: chép ở cuối prompt. Đặc tả không phải đối tượng review.
- Luật: docs/adr/0071-deepseek-executor-chi-soan-ban-va.md, docs/PROTOCOL_DA_PHIEN.md, docs/adr/ 0053, 0054, 0060, 0067, 0068, 0069.
- Packet kế nhiệm của #1992, tách theo ADR-0069 Q3 mục 2. Review đặc tả: lượt 1 changes_requested (C01, C02), lượt 2 approve. Hồ sơ #1992 (bốn lượt mã): commit 98fe525438e64461ada69299c61186461b67e6a0, thư mục ops/specs/DEEPSEEK-REVIEWER-CODEX/review.
- M01 của #1992 (bộ đột biến tính một lần sập là GIET) có sẵn trên master, chủ kho đã quyết để ngoài phạm vi, #2114 sửa. Ranh giới ở §4 của đặc tả: biểu hiện của cơ chế ấy trong họ ds1899_* không phải finding ở đây; một đột biến trong bảng §6 thật sự chỉ chết vì sập thì vẫn là finding.
- Nguồn gốc mã: ứng viên là bản thử của đặc tả, sáu tệp trùng blob với 8985d23c của #1992. Executor Claude đối chiếu từng dòng với đặc tả, không sửa gì, và tự nêu ba điểm P3 để bạn tự xét: (a) lease Reviewer khai reviewer_model_family khác model_family vẫn được nhận, B1.4 chỉ nêu ba trường khác; (b) state sửa tay có ngu_canh_lease.reviewer là codex mà họ gemini vẫn qua _ds_hop_le, B2 không đòi họ; (c) con số 0/17 ở T3 là số in ra, thật ra 16 ca đỏ.

## Số đo đã có trên đúng cây này
Đo trên đúng 8903af15cda2d36cc9a6aab53b3e8adaeb3e50b0, Linux:
- lease_publish_test.py trọn bộ 348/353; năm ca đỏ t136 t139 t222 t231 t235 có sẵn ở máy này (Git không báo TLS). t312 50/50, t314 13/13 đột biến.
- Ca ds1899_* 12/12. do_t9.py 47/47. do_lease.py 63 đột biến, 4515 lần gọi, 0 lần sập.
- packet_loop_test_manh.py: mảnh 0 và 1 đạt 152/152 ca; mảnh 2, 3 đang chạy, chưa có kết quả, đừng coi là đạt.
- Executor đổi từng trường trên năm lease gốc: 544362 lease thử, 0 lần sập; lease không nhắc deepseek cho cùng mã và thông báo với nền; 315 lease thật 0 lệch.
- git diff --check, doctrine-scan, adr-song sạch; ruff F không tăng.
Cặp nền/ứng viên Windows đang chạy, chưa có kết quả.

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068)
1. Theo TỪNG LỚP: nêu bất biến; liệt kê MỌI chỗ nó có thể vỡ; kiểm từng chỗ; gộp mọi biểu hiện cùng cơ chế vào một finding; báo hết trong lượt này.
2. Mỗi finding một class_slug ổn định; trùng cơ chế với mục 9 của đặc tả thì dùng đúng slug ở đó.
3. Phạm vi đe doạ: phiên điều phối làm đúng quy trình nhưng có thể nhầm. Người cố ý sửa công cụ hay bịa biên nhận nằm ngoài. Giới hạn đã khai ở mục 10 của đặc tả không phải finding.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. P2 trở lên phải nêu đầu vào cụ thể và hành vi sai cụ thể; phong cách hay phòng xa là P3.
5. Mỗi finding P2 trở lên có đề xuất vá cho cả lớp và ca kèm đột biến.

## Điểm cần soi
- Mỗi cấu hình reviewer trong bảng của điều f có đi hết từ lease, init, record-lease, record-review tới accept không; cấu hình ngoài bảng có lọt ở cửa nào không; hai cổng có lệch nhau không.
- So giá trị thô: trường vắng, rỗng, null, sai kiểu (list, dict, số, bool), thừa khoảng trắng; có đầu vào nào làm sập bằng ngoại lệ khác Chan không.
- Lease và state không nhắc deepseek: hành vi có đổi không.
- T9: có đột biến nào của bảng §6 chỉ chết vì sập mà do_t9.py hay do_lease.py vẫn nhận không.
- Lớp lo-vai-va-danh-tinh-hai-cong kế thừa 2 lần và loi-phep-do-thanh-dat kế thừa 2 lần mỗi lớp (mục 9 của đặc tả).
- Ca t312, t314, ds1899_*: ca nào xanh mà không đo gì; đột biến nào chết vì lý do khác.
- ADR-0071 điều f, k và PROTOCOL: câu nào nói rộng hơn điều mã làm; tài liệu nào khác trong kho nói ngược mà write set bỏ sót.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: SHA đã review; phân loại Windows theo ADR-0060 M3 (đi đúng thứ tự các bước, nêu bước khớp); bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp sạch; từng finding (id từ M02, mức, class_slug, tệp:dòng, cơ chế, đầu vào gây lỗi, đề xuất vá); Đã kiểm và sạch; Không đo được.
Bản ghi máy đọc: GHI vào tệp kết quả (đường dẫn nêu trong lệnh gọi bạn) đúng một đối tượng JSON verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id DEEPSEEK-REVIEWER-CODEX-2, loai ma, luot 1, doi_tuong 8903af15cda2d36cc9a6aab53b3e8adaeb3e50b0, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider codex, model_family openai}, nguon stdout, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng các lớp có finding, doi_chieu [] (lượt 1). Không thêm khoá nào khác. In lại đúng đối tượng ấy trong một khối rào json.
DÒNG CUỐI CÙNG, đứng riêng, đúng một trong hai: KET_LUAN: approve hoặc KET_LUAN: changes_requested


# Đặc tả (toàn văn)
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# DEEPSEEK-REVIEWER-CODEX-2 r2 — cho Codex review packet do DeepSeek thi công (phần mã sản phẩm)

- packet_id: DEEPSEEK-REVIEWER-CODEX-2
- revision: 2 (r1 bị trả ở review đặc tả lượt 1: C01 P2, C02 P3; hồ sơ `ops/specs/DEEPSEEK-REVIEWER-CODEX-2/review/dt-l1/`)
- `packet_issue`: 2113
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `ops/lease_publish.py` trên write set ở §3, đo 13:38Z)
- `windows`: `required` (`ADR-0060` M3 bước 2: chạm `.claude/dev/**`)
- Nền đo: `origin/master` `b11a2ef0c61a5e2313b83a8c7b0773b8367d777b`. Mọi giờ là UTC ngày 28-12-2026, trừ chỗ ghi khác. Nền của packet là commit ghi trong lease.

## 1. nguon_cap_viec

Packet kế nhiệm của #1992, tách theo `ADR-0069` Q3 mục 2. Chủ kho nói trong chat ngày 28-12-2026: "Tách #1992 thành hai packet kế nhiệm theo ADR-0069 Q3 mục 2: (1) mã sản phẩm và ca của nó, lấy từ ung-vien-8985d23.bundle, khai M01 là giới hạn có sẵn trên master và ngoài phạm vi; (2) sửa cách tính GIẾT của họ ds1899 theo danh sách cho phép. Mở Issue, soạn đặc tả packet (1) trước, cho Codex review đặc tả, đạt thì trình tôi mã băm. Chưa thi công."

Packet này là phần (1). Phần (2) là #2114, `DS1899-TINH-GIET-CHO-PHEP`.

Hôm nay `ADR-0071` điều f chỉ cho `google_antigravity` review packet DeepSeek. Ngày 26-12-2026 chủ kho dặn dùng Codex thay Antigravity làm reviewer; packet DeepSeek là loại duy nhất không theo được lời dặn ấy.

**Vì sao #1992 dừng.** Bốn lượt Codex review mã đều `changes_requested` vì đúng một finding, M01 (P2, lớp `loi-phep-do-thanh-dat`), nằm ở cách bộ đột biến phân hạng kết quả. Không lượt nào có finding ở mã sản phẩm. Hồ sơ: `ops/specs/DEEPSEEK-REVIEWER-CODEX/review/` của nhánh `ops/deepseek-reviewer-codex-spec` tại `98fe525438e64461ada69299c61186461b67e6a0`.

### Phép đo nền

| Điều đo | Kết quả | Lúc |
|---|---|---|
| Lease còn hiệu lực giữ một tệp của §3 (`ai-dang-giu`, clone bare mọi nhánh) | chỉ `wp1992-r1-g2-antigravity`, đã rút hạn còn 13:35Z. Đo lại trước khi cấp lease; còn người giữ thì chờ | 13:27Z |
| Lease `deepseek` từng cấp trong `ops/leases/` | 0, nên siết luật không làm hỏng lease nào (đo 27-12) | #1992 |
| Cổng lease, reviewer Codex cho executor `deepseek` | từ chối: `lease deepseek cần reviewer: google_antigravity` | nền |
| M01 trên nền: cài `raise KeyError` vào đầu `_bieu_dien_duong` hay `_ds_duong` của `packet_loop.py`, chạy các ca `ds1899_*` | mỗi hàm 8 ca ra `GIET` sai: `state` `begin` `lease_sai` `review_0054` `review_mac_dinh` `accept` `accept_connector` `mo_lai` | 13:29Z |
| Cùng phép đo trên bản thử | 9 ca: tám ca trên và ca mới `review_codex` | 13:29Z |
| Cổng lease, reviewer Antigravity, `assurance_target: cross_approved_or_human_audited` | nhận, rồi `record-lease` từ chối mã 2 | #1964 lượt 3 |

## 2. Hợp đồng

**Gốc của ba lượt bị bác ở #1964, giữ nguyên từ #1992.** Cửa đầu vòng (lease, `init`, `record-lease`) và cửa cuối vòng (`record-review`, biên nhận) đọc các bảng khác nhau. Mỗi lượt lộ một trường: vắng bề mặt, `machine/local`, rồi `assurance_target`. Packet này không vá thêm một trường; nó quy định trọn cấu hình.

**Bất biến.** Với packet executor `deepseek`, reviewer chỉ có các cấu hình trong bảng. Trường nào vắng, rỗng hay khác bảng thì cửa đầu tiên đọc trường ấy từ chối, và mỗi cấu hình trong bảng ghi được kết quả ở cuối vòng.

| Reviewer | Bề mặt | Vận chuyển | `assurance_target` | Dùng ở |
|---|---|---|---|---|
| `google_antigravity` | `antigravity` | `machine/local` | `cross_approved` | lease Executor, lease Reviewer, `init`, state |
| `codex` | `codex_cli`, `codex_desktop`, `codex_service` | `machine` | `cross_approved` | lease Executor, lease Reviewer, `init`, state |
| `human` | `manual_audit` | `human` | `human_audited` | chỉ lease Reviewer |

Phần bề mặt và vận chuyển của bảng bằng đúng `PROVIDER_HOP_DONG` của `ops/bien_nhan_v2.py` cho ba provider ấy.

**B1. `ops/lease_publish.py`.** Hằng `REVIEWER_DEEPSEEK` là ánh xạ provider sang (vận chuyển, `assurance_target`) cho hai reviewer model. `_kiem_deepseek` áp bảng cho cả lease Executor lẫn lease Reviewer:
1. provider của reviewer phải có trong bảng, đúng cách viết ở bảng; bí danh như `openai_codex` bị từ chối (mã 10);
2. trường danh tính, `role` và `assurance_target` đã khai thì phải là chuỗi không rỗng, không thừa khoảng trắng hai đầu, so trên giá trị thô (mã 8). Lý do: `record-lease` so nguyên văn các trường ấy;
3. bề mặt, vận chuyển, `assurance_target` phải đúng bảng; vắng là sai (mã 8). Thông báo nêu tên trường, giá trị đòi, giá trị nhận;
4. lease Reviewer có khai lại `reviewer`, `reviewer_execution_surface` hay `reviewer_transport` thì phải nói cùng một điều với `provider`, `execution_surface`, `transport`.

Họ của `codex` được vắng hẳn, suy ra `openai`; khai rỗng hay `null` thì bị từ chối. Họ của `google_antigravity` vẫn bắt buộc theo luật chung. Lease không nhắc `deepseek` không đổi hành vi nào, kể cả các giá trị mà cuối vòng không nhận.

**B2. `.claude/dev/packet_loop.py`.** Cùng hằng, giống hệt. `init` nhận reviewer trong hằng (ngoài hằng: mã 4) và đòi bề mặt, đúng vận chuyển (mã 2); `init` không có trường assurance. `_ds_hop_le` đòi mọi chỗ ghi reviewer trong state cùng một provider, đúng bề mặt, vận chuyển, và `assurance_target` của ngữ cảnh lease đúng bảng; sai thì state không hợp lệ, mã 8. `record-lease` không thêm chốt: nó chạy `lease_publish.py check` nên từ chối theo B1 (mã 7). `claude` và `deepseek` vẫn không được làm reviewer.

**B3. Tài liệu.** `ADR-0071` điều f mang bảng ba hàng; điều k nói cổng nào đọc `assurance_target`; `docs/PROTOCOL_DA_PHIEN.md` sửa hai chỗ trỏ về bảng ấy.

**B4. `ops/deepseek_ban_va_test.py`.** Lease mẫu của bộ ca khai thêm `assurance_target: cross_approved`, vì công cụ gọi `kiem()` của cổng lease. Mã của `ops/deepseek_ban_va.py` không đổi.

**Không đổi:** chủ kho chỉ định từng lease `deepseek`, trần 100 dòng dự kiến, audit của chủ kho trước merge. Lượt Codex ở packet DeepSeek tính vào trần lời gọi và phần Codex như mọi packet. Mốc K4 của `kiem-merge` không đọc `assurance_target` của lease, nên đường `human_exact_head_audit.v1` vẫn dùng được khi lease khai `cross_approved`.

## 3. write_set

1. `ops/lease_publish.py`
2. `ops/lease_publish_test.py`
3. `.claude/dev/packet_loop.py`
4. `.claude/dev/packet_loop_test.py`
5. `ops/deepseek_ban_va_test.py`
6. `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`
7. `docs/PROTOCOL_DA_PHIEN.md`

Bản thử chép ở `ops/specs/DEEPSEEK-REVIEWER-CODEX-2/ban-thu-r2.patch` của nhánh đặc tả: commit đầu (`53f8bbc`) của `ung-vien-8985d23.bundle` đặt lên nền mới, `git patch-id` không đổi, cộng một sửa ở `packet_loop_test.py` lấy từ `8985d23c`. Sửa ấy đổi đột biến `ds_init_bo_reviewer_ag` từ dạng làm CLI sập sang dạng sai ngữ nghĩa, và thêm vào `ds1899_init` đầu vào reviewer `claude` khai đủ danh tính. Dòng thêm theo `git diff --numstat`, theo thứ tự trên: 18, 118, 9, 121, 1, 13 và 4, tổng 284 dòng trên 7 tệp. Trừ `packet_loop_test.py`, sáu tệp trùng blob với `8985d23c`, bản Codex review ở lượt cuối của #1992.

```yaml
nang_tran:
  ai_nang: ducthangho   # CHƯA DUYỆT; chỉ có hiệu lực khi chủ kho duyệt băm đặc tả này
  can_cu: >-
    Tệp thứ bảy là một dòng ở ops/deepseek_ban_va_test.py. Thiếu nó thì bộ ca của công cụ DeepSeek đỏ 17/17, vì lease mẫu chưa khai
    assurance_target. Tách dòng ấy ra packet khác thì packet này để master đỏ ở giữa. Số dòng thêm không xin nâng.
  tran_cu: 6 tệp / 450 dòng thêm (ADR-0053)
  tran_moi: 7 tệp / 450 dòng thêm
```

Khối này chép nguyên vào lease (`ADR-0053`).

## 4. ngoai_pham_vi

- **M01 của #1992: bộ đột biến tính một lần sập là `GIET`.** Có sẵn trên master (§1), do #2114 sửa. Cơ chế: CLI bắt ngoại lệ rộng rồi trả mã 7 kèm tên ngoại lệ, ca so mã thoát nên đỏ, và bộ phân hạng tính cái đỏ ấy là giết. Mọi biểu hiện của cơ chế này trong họ `ds1899_*`, kể cả ở ca mới, không phải finding của packet này. Vẫn là finding: một đột biến trong bảng §6 thật sự chết vì sập, vì khi đó phép đo của chính packet này là giả (T9 đo điều ấy); một cơ chế khác biến lỗi thành đạt.

- Lease ngoài packet DeepSeek. Cổng lease vẫn nhận của chúng vài cấu hình mà cuối vòng từ chối (Codex với `machine/local`; `human_audited` với reviewer là model; target kết hợp). Lỗ có trước packet này, áp cho mọi packet; ghi thành nợ `LEASE-NHAN-CAU-HINH-CUOI-VONG-KHONG-NHAN`, gộp nợ `LEASE-CODEX-MACHINE-LOCAL-KHONG-GHI-DUOC` của #1964.
- Trường chung mà `record-lease` đòi còn cổng lease không đòi (`generation`, `branch`, `spec_*`, `prompt_path`, `write_set`, `packet_issue`, `granted_on_instruction`, `required_checks`): như trên, không riêng DeepSeek.
- `ops/bien_nhan_v2.py`, `.claude/dev/launcher.py`, `ops/deepseek_ban_va.py`: không cần sửa.
- `claude` làm reviewer của DeepSeek: không mở. Claude là bên áp bản vá, chạy test và commit.
- Cấp lease `deepseek` thật.
- Các đột biến `t1992_*` và ca `ds1899_tu_kiem_sap` của `8985d23c`: thuộc #2114.

## 5. muc_tieu

1. (`ops/lease_publish.py`) B1.
2. (`ops/lease_publish_test.py`) ca và đột biến của B1; ma trận của bất biến.
3. (`.claude/dev/packet_loop.py`) B2.
4. (`.claude/dev/packet_loop_test.py`) ca và đột biến của B2; chuỗi lệnh thật tới cuối vòng.
5. (`ops/deepseek_ban_va_test.py`) B4.
6. (`docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`) B3.
7. (`docs/PROTOCOL_DA_PHIEN.md`) B3.

## 6. nghiem_thu

Mọi ca và đột biến nêu ở đây đã có trong bản thử. `L…` là hàng của ca `t312`, `M…`, `H1`, `B…` là chốt của ca `t314_wp1992_…`, ở `ops/lease_publish_test.py`. `ds…` ở `.claude/dev/packet_loop_test.py`; đột biến của `_ds_hop_le` mang tiền tố `ds_load_`.

| Vế | Ca | Đột biến phải làm đúng ca ấy đỏ, đúng lý do |
|---|---|---|
| Bất biến ở cổng lease: mọi tổ hợp provider × bề mặt × vận chuyển × `assurance_target` (kể cả vắng, rỗng, bí danh, target kết hợp), hai vai lease; đúng 4 cấu hình được nhận ở lease Executor, 5 ở lease Reviewer | `t314`, chốt `M` | nhận lại `machine/local` ở từng vai; vắng vận chuyển; vắng bề mặt (`codex`, `human`); bỏ chốt assurance ở lease Executor, ở lease Reviewer model, ở lease Reviewer người; bỏ so thô assurance; người ở lease Executor; bề mặt lạ |
| Mỗi cấu hình được nhận dựng ra biên nhận mà `_thieu` không báo lỗi, và báo lỗi khi đổi sang mức assurance kia | `t314`, chốt `B` | nới `PROVIDER_HOP_DONG` một mình cũng làm ca đỏ |
| Hằng hai cổng bằng nhau | `t314`, chốt `H1` | hằng lệch vận chuyển; hằng lệch assurance |
| B1.1, ai được review | `L03` `L12` `L16` `L18` `L19` | gỡ `codex`; thêm `claude`; lease Executor không nhận `codex`; lease Reviewer `codex` bị chặn; bỏ người; bỏ đòi reviewer; lease Reviewer nhận `claude` hay mọi provider |
| B1.2, khoảng trắng và kiểu | `L24` `L25` | bỏ so giá trị thô; rỗng được qua; `null` và số được qua |
| B1.4, khai lại | `L23` | ba đột biến, mỗi trường một |
| Lease ngoài DeepSeek không đổi | `L14` `L22` | siết nhầm vận chuyển vắng, assurance, `machine/local`; áp cho mọi provider |
| B2, `init` và state nhận ai | `ds1899_init` `ds1899_state` | `ds_init_bo_vai` `ds_rv_go_codex` `ds_rv_them_claude` `ds_rv_init_siet_nham` `ds_load_chi_ag` `ds_load_reviewer_lech_nhau` |
| B2, bề mặt và vận chuyển bằng `PROVIDER_HOP_DONG`, mọi tổ hợp | `ds1899_danh_tinh` | `ds_rv_hang_lech` `ds_rv_be_mat_la` `ds_rv_init_nhan_legacy` `ds_rv_init_bo_surface` `ds_load_nhan_legacy` `ds_load_bo_surface` |
| B2, assurance trong state | `ds1899_state` | `ds_rv_hang_lech_assurance` `ds_load_bo_assurance` `ds_load_siet_ngoai_deepseek` |
| `record-lease` từ chối lease sai target (ba mức × hai reviewer) và `reviewer` thừa khoảng trắng: mã 7, state nguyên byte | `ds1899_lease_sai` | các đột biến của B1 ở `t314`, `t312`; ca này đi cổng lease thật |
| Cuối vòng: ba bề mặt Codex đi hết `init` tới `record-review` approve, vào bộ đếm Codex | `ds1899_review_codex` | `ds_rv_go_codex` `ds_rv_init_chi_ag` |
| Cuối vòng: `mo-lai` (`ci-do`, `connector`), `accept` (không và có P3 connector), với Antigravity và `codex_cli`; `mo-lai` và `accept` có P3 connector thử thêm năm biên nhận sai: mã 11, state nguyên byte | `ds1899_mo_lai` `ds1899_accept` `ds1899_accept_connector` | `ds_rv_go_codex` (chết ở `init`); các đột biến của #1991 cho biên nhận sai |

| Mã | Phép đo | Nền | Bản thử | Làm nó đỏ |
|---|---|---|---|---|
| T1 | `python ops/lease_publish_test.py` | CI master xanh; ở máy đo năm ca đỏ (`t136` `t139` `t222` `t231` `t235`) vì Git không báo tên và phiên bản TLS | trọn bộ 348/353, đúng năm ca ấy đỏ (bản thử r1; tệp này không đổi ở r2); `t312` 50/50 và `t314` 13/13 đột biến | đột biến của bảng trên |
| T2 | `packet_loop_test.py`, mọi ca và mọi đột biến | CI master xanh | bốn mảnh `packet_loop_test_manh.py --manh i/4` 2078/2078 ca (bản thử r1); trên r2: ca `ds1899_*` 12/12, đột biến 46/46 `ds_*` và 1/1 `r812_bo_h_check`. Trọn bộ trên r2: đo khi thi công | đột biến `ds_*` |
| T3 | `python ops/deepseek_ban_va_test.py` | 17/17 ca, 166/166 đột biến | như nền | bỏ dòng B4: 0/17 |
| T4 | `python ops/bien_nhan_v2_test.py` | 104/104 ca, 168/168 đột biến (đo 27-12) | như nền (bản thử r1) | tệp không đổi; canh hồi quy |
| T5 | kết quả cổng danh tính trên mọi lease của `ops/leases/`, trước và sau | không áp dụng | 0 lệch trên 315 lease (Codex đo trên cùng blob, #1992 lượt 4) | một luật siết nhầm lease cũ |
| T6 | từng trường danh tính, `role`, assurance × khoảng trắng, sai kiểu, rỗng × năm lease gốc: cổng lease từ chối bằng mã 8 hay 10, không sập | không áp dụng | 872/872 bị chặn; 448 đầu vào ngoài DeepSeek không đổi (Codex đo trên cùng blob, #1992 lượt 4) | bỏ B1.2 |
| T7 | `doctrine-scan`, `adr-song`, `git diff --check`, `ruff --select F` so với nền | sạch | sạch, delta 0 | cổng sẵn có |
| T8 | `git diff --numstat` | không áp dụng | 284 dòng, 7 tệp | vượt trần hay chạm tệp ngoài §3 thì dừng trước review |
| T9 | không đột biến nào của bảng trên được tính giết nhờ sập. `do_t9.py <kho>` (46 `ds_*` và `r812_bo_h_check`) và `do_lease.py <kho>` (63 đột biến của `t312`, `t314`), cả hai ở `ops/specs/DEEPSEEK-REVIEWER-CODEX-2/` của nhánh đặc tả | không áp dụng | `do_t9.py` 47/47, rc 0; `do_lease.py` 63 đột biến, 4515 lần gọi `kiem()`, 0 lần sập, rc 0 | `do_t9.py --tu-kiem` 6/6: bác bản cũ của `ds_init_bo_reviewer_ag` và bốn kiểu sập của M01, nhận bản sai ngữ nghĩa; thêm `--tat-chot` thì tự kiểm đỏ (1/6). `do_lease.py --gay-sap` đỏ |
| T10 | reviewer đối chiếu điều f, k của `ADR-0071` và hai chỗ của protocol với mã | không áp dụng | không áp dụng | một câu nói rộng hơn điều mã làm |
| T11 | Windows: cặp nền và ứng viên cùng máy (`ADR-0060` M3) cho các bộ test của write set | chưa đo | chưa đo | ca đỏ ngoài tập đỏ của nền |

**T9 đo thế nào.** Đột biến, ca đích, đầu vào và bộ phân hạng đều nạp từ `packet_loop_test.py` của chính ứng viên; công cụ in SHA-256 của tệp ấy. Vì không mượn tệp test của bản khác nên không thể đo nhầm một đột biến khác trùng tên, lỗi của T9 ở r1. Công cụ chỉ quan sát: nó ghi mọi lần chạy `packet_loop.py` của từng ca và bác một `GIET` khi ca ấy có dấu sập mà nền không có. Dấu sập là mã thoát ngoài bảng, traceback, `KHÔNG_XÁC_ĐỊNH`, tên ngoại lệ ngoài họ ValueError, hay ca chết không phải vì `AssertionError`. Một ngoại lệ được khai thẳng trong công cụ: `ds_nc_bam_ho` (có từ trước) làm `_nc_hop_le(["gemini"])` ném `TypeError` thay vì trả `False`, và đó chính là hành vi ca `nc_ho` cấm. T9 là phép đo của packet này, không vào kho mã; sửa bộ phân hạng của kho vẫn thuộc #2114.

## 7. luat_dung

- Trần vòng, lời gọi Codex, revision và lớp lặp: `ADR-0069` Q2, Q3, Q4. Trần kích thước: `ADR-0053` và khối `nang_tran` ở §3.
- Vòng review và approve: `ADR-0060` M1, protocol §12.
- Điểm hỏi chủ kho: E5 cho duyệt băm, cấp lease, audit và merge (§8); E2 cho `nang_tran`. E1, E3 theo `ADR-0067` khi phát sinh.

## 8. pham_vi_e

- **E5: chạm.** Packet sửa cổng cấp lease và cho thêm Codex quyền review packet DeepSeek, đổi điều f của `ADR-0071`.
- **E4: không chạm.** Không gọi API, không gửi gì ra ngoài, không xoá ref.
- Hệ quả theo `ADR-0067`: chủ kho duyệt băm sau khi review approve, cấp lease, audit `human_audited` và duyệt merge neo SHA; không tự merge.
- Executor: chủ kho dặn ngày 28-12-2026 "1992 là ca phức tạp, chọn executor ở mức cao hơn". Đề xuất cho lease: Claude ở mức suy luận cao; reviewer Codex nên khác họ. Chủ kho chốt khi cấp lease.
- Hỏi trong một lượt: băm và `nang_tran`. Lease hỏi hay cấp khi bảy tệp không còn người giữ.

## 9. hinh_dang_ke_thua

Theo `ADR-0069` Q3, lớp đã xuất hiện từ hai lần trở lên ở #1992 được tính là đã xuất hiện đúng hai lần ở đây:

| Lớp | Số đếm mang sang | Chỗ packet này tránh |
|---|---:|---|
| `loi-phep-do-thanh-dat` | 2 | cơ chế M01 ra ngoài phạm vi (§4), giao #2114; lượt 1 của đặc tả này là lần xuất hiện thứ ba (C01), có mục sổ `xet_lai_cach_lam` trên #2113; T9 đo thẳng trên đột biến của ứng viên rằng không cái nào giết nhờ sập, ở cả hai cổng; giá trị sai kiểu bị từ chối ở cổng lease, không tới phép tra bảng |
| `lo-vai-va-danh-tinh-hai-cong` | 2 | mang từ #1964 qua #1992; #1992 không có lượt nào nêu lại. §2 quy định trọn cấu hình thay vì từng trường; `t314` và `ds1899_danh_tinh` xét mọi tổ hợp so với `PROVIDER_HOP_DONG` nạp thật; T6 quét từng trường |

Mỗi lần một trong hai lớp xuất hiện lại cần một mục sổ `xet_lai_cach_lam` mới (Q4 mục 2). Các lớp khác từng lặp ở #1899, #1927, #1964, #1991 và vẫn phải soi:

| Lớp | Chỗ packet này tránh |
|---|---|
| `ca-khong-do-dau-ra-hop-dong` | mỗi vế có đột biến riêng chết đúng ô; cuối vòng đi chuỗi lệnh thật, có vế dương |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | T10 |

## 10. chua_do_duoc

- Windows, CI, `full_mutant_audit`: chưa chạy cho bản thử.
- `mo-lai` và `accept` với `codex_desktop`, `codex_service`: mới đo tới `record-review`; hai lệnh ấy không đọc bề mặt khác nhau giữa ba giá trị, nhưng điều đó là đọc mã, chưa phải phép đo.
- Lease Reviewer không đi qua `record-lease`; phần của nó đo bằng cổng lease và `_thieu`, không bằng chuỗi lệnh.
- Người audit không đi qua `init`; hàng `human` của bảng chỉ đo ở lease Reviewer và biên nhận.
- Lease Reviewer `human` cũ có `model_family: null` nay bị từ chối nếu executor là `deepseek`; phải bỏ hẳn trường. Chưa có lease nào như vậy.
- Trường `executor_*` khai mâu thuẫn trong lease Executor không cổng nào đọc, với mọi packet; T6 không thử nghĩa của chúng.
- Chuỗi lệnh thật cho 362 ô sai trường (`record-lease`, `record-review` không từ chối muộn điều cổng lease đã nhận) đo 0 lệch ngày 27-12 trên bản thử của #1992; bản này khác bản ấy ở thứ tự kiểm bề mặt trong `_kiem_deepseek`, một ca `L23` và một câu ở `ADR-0071`. Chưa chạy lại trọn 362 ô.
- Biên nhận kiểm cấu trúc, không chứng minh model nào đã chạy.
- `kiem-merge` không đọc họ model hay provider của reviewer; ai review packet DeepSeek được kiểm ở lease, ở `record-review` và khi chủ kho audit.

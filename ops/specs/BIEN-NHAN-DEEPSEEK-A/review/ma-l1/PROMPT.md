# Review mã lượt 1: BIEN-NHAN-DEEPSEEK-A r1 g1 (Issue #1991)

Bạn là reviewer độc lập (họ OpenAI), không có quyền ghi vào kho. Đây là review MÃ. Thư mục làm việc là clone kho tại đúng SHA ứng viên 5663d06fb309a1d04641136acd5f2e3303f41730 (nền 2d9dfb904ac65e50c9ee12f6a987c4fe4a5f8ef5, một commit). Chưa push.
Bạn ĐƯỢC chạy lệnh để đo: ca chọn lọc, phản chứng tự viết, đột biến. Mọi tệp bạn tạo đặt trong /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap; muốn sửa mã để thử thì sao chép cây sang đó. KHÔNG sửa, commit hay đổi gì trong thư mục làm việc. KHÔNG push, KHÔNG gọi gh, KHÔNG gọi API nào ngoài mạng, KHÔNG đọc hay in biến môi trường, khoá, token, ~/.codex, ~/.claude, ~/.config. Dẫn chứng dạng tệp:dòng. Mỗi finding P2 trở lên phải kèm phản chứng bạn đã chạy và kết quả.
Bộ packet_loop_test.py đầy đủ chạy rất lâu, đang chạy riêng ở ngoài: bạn chỉ chạy chọn lọc. Có sẵn trợ giúp /tmp/claude-0/s/017973176297/scratchpad/bnt/loc.py: "python3 loc.py <kho> 0/1 ca ds1899_" (10 ca) và "python3 loc.py <kho> 0/2 db ds" (đột biến). bien_nhan_v2_test.py khoảng 4 phút. Đặt PYTHONDONTWRITEBYTECODE=1.

## Đối tượng
- Diff: git diff 2d9dfb904ac65e50c9ee12f6a987c4fe4a5f8ef5 5663d06fb309a1d04641136acd5f2e3303f41730, sáu tệp, 233 dòng thêm (trần 6 tệp / 450 dòng).
- Đặc tả đã đóng băng, chủ kho duyệt băm d7d4f94d8248f9c1d561451257dd607fe46f67a729f50b7e2b8abf7993c529e4: chép ở cuối prompt. Đặc tả không phải đối tượng review.
- Luật: docs/adr/0071-deepseek-executor-chi-soan-ban-va.md, docs/PROTOCOL_DA_PHIEN.md, docs/adr/ 0053, 0054, 0060, 0067, 0068, 0069.
- Một P3 mang sang từ review đặc tả lượt 1: C01 (thieu-dong-bo-protocol-va-luat-quan-tri), mốc land trong ADR-0071 điều h và dòng §20 của protocol còn ghi #1964 thay vì #1991. Kiểm nó đã vá thật chưa.

## Số đo đã có trên đúng cây này (bạn tự đo lại phần nào cần)
bien_nhan_v2_test 104/104 ca, 168/168 đột biến; ca ds1899_ 10/10; đột biến ds 34/34; t312 đạt; deepseek_ban_va_test 17/17, 166/166; doctrine-scan, adr-song, git diff --check sạch; ruff --select F delta 0. Chưa có: Windows, bốn mảnh packet_loop_test.

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068)
1. Theo TỪNG LỚP: nêu bất biến; liệt kê MỌI chỗ nó có thể vỡ; kiểm từng chỗ; gộp mọi biểu hiện cùng cơ chế vào một finding; báo hết trong lượt này.
2. Mỗi finding một class_slug ổn định; trùng cơ chế với mục 9 của đặc tả thì dùng đúng slug ở đó.
3. Phạm vi đe doạ: phiên điều phối làm đúng quy trình nhưng có thể nhầm. Người cố ý sửa công cụ hay bịa biên nhận nằm ngoài. Giới hạn đã khai ở mục 10 của đặc tả không phải finding.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. P2 trở lên phải nêu đầu vào cụ thể và hành vi sai cụ thể; phong cách hay phòng xa là P3.
5. Mỗi finding P2 trở lên có đề xuất vá cho cả lớp và ca kèm đột biến.

## Điểm cần soi
- _vai_deepseek và _thieu: biên nhận khai deepseek sai vai hay lệch provider/họ mà vẫn qua; biên nhận hợp lệ bị bắt nhầm; kiểu dữ liệu lạ làm sập.
- packet_loop.py: bỏ ba chốt có còn đường tới lỗi không (họ lạ trong state cũ, lane mặc định, lane ADR-0054, WP1174); tương tác với thay đổi mới của master, nhất là #1993 (K6 của kiem-merge).
- Ca ds1899_*, c102 tới c107: ca nào xanh mà không đo gì; đột biến nào chết vì lý do khác.
- ADR-0071 điều a, h, k và dòng §20: có câu nào nói rộng hơn điều mã làm không; tài liệu hay skill nào khác trong kho còn nói ngược mà write set bỏ sót không.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: SHA đã review; phân loại Windows theo ADR-0060 M3 (đi đúng thứ tự các bước, nêu bước khớp); bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp sạch; ĐỐI CHIẾU C01 (CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng); từng finding (id từ M01, mức, class_slug, tệp:dòng, cơ chế, đầu vào gây lỗi, đề xuất vá); Đã kiểm và sạch; Không đo được.
Bản ghi máy đọc: GHI vào tệp kết quả (đường dẫn nêu trong lệnh gọi bạn) đúng một đối tượng JSON verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id BIEN-NHAN-DEEPSEEK-A, loai ma, luot 1, doi_tuong 5663d06fb309a1d04641136acd5f2e3303f41730, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider codex, model_family openai}, nguon stdout, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng các lớp có finding, doi_chieu []. Không thêm khoá nào khác. In lại đúng đối tượng ấy trong một khối rào json.
DÒNG CUỐI CÙNG, đứng riêng, đúng một trong hai: KET_LUAN: approve hoặc KET_LUAN: changes_requested

# Đặc tả (toàn văn)
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# BIEN-NHAN-DEEPSEEK-A r1 — biên nhận nhận họ deepseek

- packet_id: BIEN-NHAN-DEEPSEEK-A
- revision: 1
- `packet_issue`: 1991
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `ops/lease_publish.py` trên write set ở §3, đo 17:07Z 26-12-2026)
- `windows`: `required` (`ADR-0060` M3 bước 2: chạm `.claude/dev/**`)
- Nền đo: `origin/master` `3a2435b8`. Mọi số đo lấy ngày 26-12-2026, giờ UTC. Nền của packet là commit ghi trong lease.

## 1. nguon_cap_viec

Tách từ #1964 theo `ADR-0069` Q3 mục 2: ba lượt Codex review đặc tả ở đó đều `changes_requested` vì phần B (cho Codex review packet DeepSeek), và dừng cứng theo Q4 mục 4. Packet này là phần A, nội dung không đổi từ bản đã qua lượt 2 và lượt 3 của #1964 mà không còn finding mở. Phần B sang #1992, làm sau khi packet này land.

#1964 kế nhiệm #1927 (nợ ghi trong bản ghi M8 của nó) và #1899. Chủ kho cho mở trong chat ngày 26-12-2026: "Mở Issue packet biên nhận DeepSeek (kế nhiệm #1927), soạn đặc tả r1 và cho review độc lập."

### Phép đo nền

| Điều đo | Kết quả | Lúc |
|---|---|---|
| Lease còn hiệu lực giữ một tệp của §3 (`ai-dang-giu`, clone bare mọi nhánh) | 0 người giữ, cả sáu; đo lại trước khi cấp lease | 17:05Z |
| Biên nhận thật ở `ops/reviews/` có provider hay họ `deepseek` ở vai nào đó | 0 trên 352 | 17:06Z |
| `record-review` với executor `deepseek` | luôn từ chối, mã 11: `HO_CANON chưa có họ deepseek` | ca `ds1899_review_*` của nền |
| Cổng merge `kiem-merge` K4 | không đọc họ model; không phải sửa | 17:06Z |
| PR đang mở chạm cùng tệp | #1726 (`packet_loop_test.py`), nháp, không có lease còn hiệu lực | 17:05Z |

## 2. Hợp đồng

**A1. `ops/bien_nhan_v2.py`, nhận diện họ.** `HO_MODEL_CHO_PHEP` thêm `deepseek`. `_ho_model_cua_ten` trả `deepseek` cho tên chứa chữ ấy, xét sau `claude`, `gpt`, `gemini` để không đổi kết quả của tên nào đang nhận diện được. `HO_MODEL_MAC_DINH` thêm `"deepseek": "deepseek"`: `ADR-0071` điều a cho provider này đúng một họ, như `claude` và `codex`.

**A2. `ops/bien_nhan_v2.py`, vai.** `_thieu` thêm luật, áp cho mọi biên nhận dù khai mức assurance nào (kể cả `assurance_dat` hay không khai):
1. reviewer có provider hoặc họ là `deepseek` thì vi phạm (`ADR-0071` điều a: chỉ giữ vai Executor);
2. ở vai executor, provider `deepseek` và họ `deepseek` phải đi cùng nhau; một bên có mà bên kia khác hay không xác định được thì vi phạm;
3. provider của executor nhận ra không phân biệt hoa thường, nhưng chỉ một cách viết hợp lệ sau khi bỏ khoảng trắng hai đầu: đúng chuỗi `deepseek`, như cổng lease và `record-review` đang so. Viết khác (`DeepSeek`, `DEEPSEEK`) là vi phạm vai với thông báo riêng nêu cách viết đúng; khi đó chưa xét mục 2.
Provider và họ đọc qua đúng bảng nguồn mà phép tra họ đang dùng (`_nguon_tra_model`), bỏ khoảng trắng hai đầu; mục 1 và phép nhận họ không phân biệt hoa thường. Luật xét mọi khoá khai trong bảng, không chỉ khoá đầu: reviewer khai `model_family: gemini` kèm `model: deepseek-chat` là vi phạm. Executor khai provider `deepseek` mà không khai họ thì hợp lệ, vì A1 suy ra họ. Không thêm `deepseek` vào bảng provider của `.claude/dev/launcher.py`: bảng ấy là danh sách cho phép của reviewer.

**A3. `.claude/dev/packet_loop.py`, một nguồn họ.** `HO_CANON` thêm `"deepseek": "deepseek"`, vẫn nằm trên một dòng (lệnh `goi` của `ops/deepseek_ban_va.py` đọc dòng ấy trên `origin/master`). `_nc_hop_le` đòi họ nằm trong `(*HO_CANON,)` thay cho `(*MODEL_FAMILIES, "deepseek")`; dùng tuple chứ không dùng thẳng dict, để họ sai kiểu (như list) vẫn trả về không hợp lệ thay vì ném `TypeError`. Vì thế mọi họ mà ngữ cảnh lease nhận đều có trong `HO_CANON`, và ba chốt tạm của #1899 không còn đường tới: bỏ `_doi_ho_canon`, hai lời gọi nó, và chốt `HO_CANON chưa có họ deepseek` ở `cmd_record_review`.

**A4. Kết quả phải có.** Với packet executor `deepseek`, reviewer `google_antigravity`, `assurance_target: cross_approved`: `record-review` (cả lane `ADR-0054` lẫn lane mặc định), `mo-lai` và `accept` chạy hết như packet khác; ở lane `ADR-0054`, và ở `mo-lai`, `accept` khi có đọc biên nhận, biên nhận khai executor sai provider hay sai họ bị từ chối mã 11, state giữ nguyên từng byte. Lane mặc định không đọc biên nhận, nên không có vế từ chối này.

**A5. Tài liệu.** `ADR-0071` điều h: điều kiện đã đủ từ khi packet này land, và vế từ chối của A4 nói đúng lane; điều k: bỏ hai chốt đã gỡ, thêm `_thieu` của `ops/bien_nhan_v2.py`. Dòng `ADR-0071` ở §20 của `docs/PROTOCOL_DA_PHIEN.md` sửa theo.

### Chuyển tiếp

`packet_loop.py` mới chạy với `ops/bien_nhan_v2.py` cũ trên `origin/master` thì `record-review` của mọi packet lane `ADR-0054` trả mã 11 (`HO_CANON trôi khỏi miền canon`): nó nạp bộ kiểm từ `origin/master`. Nên trước khi packet này land, điều phối dùng `packet_loop.py` của master, kể cả cho chính packet này. Hai tệp land trong cùng một merge, nên sau đó không còn khoảng lệch. Chiều ngược lại (`packet_loop.py` cũ, bộ kiểm mới) chạy được.

## 3. write_set

1. `ops/bien_nhan_v2.py`
2. `ops/bien_nhan_v2_test.py`
3. `.claude/dev/packet_loop.py`
4. `.claude/dev/packet_loop_test.py`
5. `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`
6. `docs/PROTOCOL_DA_PHIEN.md`

Bản thử, dòng thêm theo `git diff --numstat`, chép ở `ops/specs/BIEN-NHAN-DEEPSEEK-A/ban-thu.patch` của nhánh đặc tả: 28, 88, 2, 108, 6 và 1, tổng 233 dòng trên 6 tệp. Nằm trong trần `ADR-0053` (6 tệp / 450 dòng thêm), không cần `nang_tran`.

## 4. ngoai_pham_vi

- `.claude/dev/launcher.py`: không thêm `deepseek` vào bảng provider (§2 A2).
- `ops/deepseek_ban_va.py`: không cần sửa. `goi` tự mở khi dòng `HO_CANON` mới lên master.
- Cấp lease `deepseek` thật: sau khi packet này land, mỗi lease cần chủ kho chỉ định riêng (`ADR-0071` điều f).
- Ai được review packet DeepSeek: giữ nguyên `google_antigravity`, và `human` ở lease Reviewer. Cho thêm Codex là việc của #1992; `ops/lease_publish.py` không sửa ở đây.
- Điều c, d, e, f, g, i của `ADR-0071`: giữ nguyên.
- Đọc biên nhận ở lane mặc định của `record-review`: lane ấy hôm nay không đọc biên nhận cho packet nào.

## 5. muc_tieu

1. (`ops/bien_nhan_v2.py`) A1, A2.
2. (`ops/bien_nhan_v2_test.py`) ca và đột biến của A1, A2 ở §6.
3. (`.claude/dev/packet_loop.py`) A3, A4.
4. (`.claude/dev/packet_loop_test.py`) ca và đột biến của A3, A4.
5. (`docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`) A5.
6. (`docs/PROTOCOL_DA_PHIEN.md`) A5.

## 6. nghiem_thu

Ca `c…`, đột biến `m…` ở `ops/bien_nhan_v2_test.py`; `ds…` ở `.claude/dev/packet_loop_test.py`.

| Vế | Ca | Đột biến phải làm đúng ca ấy đỏ |
|---|---|---|
| A1 | `c102_A1…` | `m158_A1_bo_ho_cho_phep` `m159_A1_bo_ho_mac_dinh` `m160_A1_xet_deepseek_truoc` |
| A2.1, provider của reviewer | `c103_A2…` | `m161_A2_bo_provider_reviewer` `m166_A2_phan_biet_hoa_thuong` |
| A2.1, họ của reviewer, mọi khoá khai | `c104_A2…` | `m162_A2_bo_ho_reviewer` `m167_A2_chi_khoa_dau` |
| A2.2, provider đòi họ | `c105_A2…` | `m163_A2_bo_provider_executor` `m168_A2_ho_la_duoc_qua` |
| A2.2, họ đòi provider | `c106_A2…` | `m164_A2_bo_ho_executor` `m169_A2_vang_provider_duoc_qua` |
| A2.3, cách viết provider | `c107_A2…` | `m170_A2_bo_cach_viet` `m171_A2_cach_viet_kem_lech_ho` `m172_A2_khong_bo_khoang_trang` |
| A2, mọi mức assurance | `c103` tới `c107`, mỗi ca bốn cách khai | `m165_A2_chi_cross_approved` |
| A3 | `ds1899_nc_ho` `ds1899_begin` | `ds_ho_canon_thieu` `ds_ho_canon_sai` `ds_nc_khong_nhan_ho` `ds_nc_nhan_moi_ho` `ds_nc_bam_ho` |
| A4, `record-review` hai lane | `ds1899_review_0054` `ds1899_review_mac_dinh` | `ds_review_chan_lai` `ds_bo_provider_executor` `ds_bo_ho_executor` |
| A4, `mo-lai` với `ci-do` và `connector` | `ds1899_mo_lai` | `ds_bo_provider_executor` `ds_bo_ho_executor` |
| A4, `accept` không và có P3 connector | `ds1899_accept` `ds1899_accept_connector` | `ds_accept_chan_lai`; ca có connector thêm hai đột biến ở dòng trên |

Các ca A4 đi chuỗi lệnh thật từ `init`, không sửa tay state. Mỗi lệnh có đọc biên nhận thử năm biên nhận sai ở executor (họ khác, provider khác, không khai provider, không khai cả hai, họ `deepseek` với provider khác), đòi mã 11 đúng lý do và state giữ nguyên từng byte.

| Mã | Phép đo | Nền | Bản thử | Làm nó đỏ |
|---|---|---|---|---|
| T1 | `python ops/bien_nhan_v2_test.py`: hai số của dòng ca và dòng đột biến bằng nhau, trên clone có đủ object mà biên nhận trỏ tới | 98/98 ca, 153/153 đột biến | 104/104 ca, 168/168 đột biến | đột biến `m158` tới `m172` |
| T2 | `packet_loop_test.py`, mọi ca và mọi đột biến | CI master xanh | ca `ds1899_*` 10/10, đột biến `ds*` 34/34; ca `r812`, `r813`, `r834` 256/256, đột biến của chúng 208/208. Bốn mảnh `packet_loop_test_manh.py --manh i/4` đạt 2037/2037 ca trên bản thử gồm cả phần B của #1964; chưa chạy riêng cho phần A | đột biến `ds*` của bảng trên |
| T3 | `python ops/lease_publish_test.py --chi-ca=t312` | 1/1 ca, 36/36 đột biến | như nền | tệp không đổi; ca này canh luật reviewer giữ nguyên |
| T4 | `_thieu` và họ model trên 352 biên nhận thật, trước và sau khi sửa | không áp dụng | 0 tệp khác nhau | một luật A2 bắt nhầm biên nhận cũ |
| T5 | `python ops/deepseek_ban_va_test.py` | 17/17 ca, 166/166 đột biến | như nền | `HO_CANON` tách thành nhiều dòng thì `goi` thật dừng: người thi công chạy `re.search` của `lenh_goi` trên tệp mới, phải khớp |
| T6 | `doctrine-scan`, `adr-song`, `git diff --check`, `ruff --select F` so với nền | sạch | sạch, delta 0 | cổng sẵn có, không thử đột biến riêng |
| T7 | `git diff --numstat` | không áp dụng | 233 | vượt 450 hay chạm tệp ngoài §3 thì dừng trước review |
| T8 | reviewer đối chiếu điều a, h, k của `ADR-0071` và dòng §20 của protocol với mã | không áp dụng | không áp dụng | một câu nói rộng hơn điều mã làm |
| T9 | Windows: cặp nền và ứng viên cùng máy (`ADR-0060` M3) cho các bộ test của write set | chưa đo | chưa đo | ca đỏ ngoài tập đỏ của nền |

## 7. luat_dung

- Trần vòng, lời gọi Codex, revision và lớp lặp: `ADR-0069` Q2, Q3, Q4. Trần kích thước: `ADR-0053`.
- Vòng review và approve: `ADR-0060` M1, protocol §12.
- Điểm hỏi chủ kho: E5 cho duyệt băm, cấp lease, audit và merge (§8). E1, E3 theo `ADR-0067` khi phát sinh.

## 8. pham_vi_e

- **E5: chạm.** Packet bỏ ba chốt đang chặn mọi kết quả review của packet DeepSeek, tức làm cho đường ấy dùng được. Không sửa cổng cấp lease, cổng merge hay danh sách người có thẩm quyền, nhưng không rõ thì khai là chạm.
- **E4: không chạm.** Không gọi API, không gửi gì ra ngoài, không xoá ref.
- Hệ quả theo `ADR-0067`: chủ kho duyệt băm sau khi review approve, cấp lease, audit `human_audited` và duyệt merge neo SHA; không tự merge.
- Hỏi trong một lượt: băm và cấp lease.

## 9. hinh_dang_ke_thua

Theo `ADR-0069` Q3, lớp đã xuất hiện từ hai lần trở lên ở #1964 được tính là đã xuất hiện đúng hai lần ở đây:

| Lớp | Số đếm mang sang | Chỗ packet này tránh |
|---|---:|---|
| `lo-vai-va-danh-tinh-hai-cong` | 2 | §2 A2 xét cả hai vai, cả provider lẫn họ, mọi khoá khai, một cách viết; packet không thêm danh tính reviewer nào, nên không mở lại chỗ hở của phần B |

Mỗi lần lớp này xuất hiện lại cần một mục sổ `xet_lai_cach_lam` mới (Q4 mục 2). Các lớp khác từng lặp ở #1899, #1927 và vẫn phải soi:

| Lớp | Chỗ packet này tránh |
|---|---|
| `ca-khong-do-dau-ra-hop-dong` | mỗi vế có đột biến riêng; ca A4 đi chuỗi lệnh thật và có vế dương |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | T8 |
| `loi-phep-do-thanh-dat` | A3 bỏ đường `KeyError` bằng cách cho phép nhận họ và phép tra họ dùng chung một bảng |

## 10. chua_do_duoc

- Windows: chưa chạy bộ nào cho bản thử.
- Toàn bộ bảng đột biến của `packet_loop_test.py` và `ci_dang_ky_test.py`: chưa chạy xong trên bản thử; đo ở bước thi công và CI.
- Miền `assurance_target` của cổng lease rộng hơn miền của `record-lease` và `record-review`, với mọi executor: `cross_approved_or_human_audited` qua cổng lease rồi bị `record-lease` từ chối mã 2; `human_audited` với một reviewer là model bị `record-review` từ chối, trừ đường cùng họ có admission của WP1174. Lỗ ấy có trước packet này và packet không đổi nó. Lease `deepseek` dùng `cross_approved`; việc chủ kho audit trước merge đi đường riêng của `kiem-merge` K4.
- Biên nhận kiểm cấu trúc, không chứng minh model nào đã chạy: giới hạn chung của `ops/bien_nhan_v2.py`.
- Provider viết sai cách mà họ cũng lệch thì lượt đầu chỉ báo lỗi cách viết; sửa xong mới thấy lỗi lệch họ. Ở `cross_approved`, luật chung có thể báo thêm rằng không xác định được họ của executor. Biên nhận bị từ chối ở mọi bước.
- Tên model không nhận diện được đứng cạnh một tên `deepseek` thì bị bỏ qua, không thành vi phạm.
- `kiem-merge` không đọc họ model hay provider của reviewer; ai review packet DeepSeek được kiểm ở lease, ở `record-review` và khi chủ kho audit.

## 11. Đổi so với phần A của #1964 r3

Hợp đồng A1 tới A5, ca và đột biến: không đổi. Sửa phạm vi A4 (nêu rõ `cross_approved`), bỏ mọi chỗ nói về phần B, thêm §9 và dòng cuối về `assurance_target` ở §10. C02 (cách viết provider) đã đóng ở lượt 2 của #1964; C03 (lời khai quá rộng về `human_audited`) đã sửa ở §10. Hồ sơ ba lượt: `ops/specs/BIEN-NHAN-DEEPSEEK/review/`.

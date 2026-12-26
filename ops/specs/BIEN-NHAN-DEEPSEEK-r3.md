tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# BIEN-NHAN-DEEPSEEK r3 — biên nhận nhận họ deepseek, và lựa chọn cho Codex review packet DeepSeek

- packet_id: BIEN-NHAN-DEEPSEEK
- revision: 3
- `packet_issue`: 1964
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `ops/lease_publish.py` trên cả hai write set ở §3, đo 17:07Z 26-12-2026)
- `windows`: `required` (`ADR-0060` M3 bước 2: chạm `.claude/dev/**`)
- Nền đo: `origin/master` `3a2435b8`. Mọi số đo lấy ngày 26-12-2026, giờ UTC. Nền của packet là commit ghi trong lease.

## 0. Chủ kho chọn khi duyệt băm

Đặc tả có hai phần. Phần A luôn làm. Phần B chỉ làm khi chủ kho chọn. Lời duyệt phải nói rõ một trong hai; không nói thì phiên hỏi lại, không tự suy:

| Lời duyệt | Việc | Write set | Trần kích thước |
|---|---|---|---|
| `phan_b: khong` | Phần A | 6 tệp, §3 mục 1 tới 6 | `ADR-0053`: 6 tệp / 450 dòng thêm, không cần nâng |
| `phan_b: co` | Phần A và B | 8 tệp, cả §3 | khối `nang_tran` ở §3 |

Lease chép lựa chọn vào trường `phan_b` và `write_set` đúng hàng đã chọn. Phiên soạn đề nghị `phan_b: co`: ngày 26-12-2026 chủ kho đã dặn dùng Codex thay Antigravity làm reviewer; giữ `ADR-0071` như cũ thì packet DeepSeek là loại packet duy nhất không theo được lời dặn ấy.

## 1. nguon_cap_viec

Kế nhiệm #1927 (nợ ghi trong bản ghi M8 của nó) và #1899. Chủ kho cho mở trong chat ngày 26-12-2026: "Mở Issue packet biên nhận DeepSeek (kế nhiệm #1927), soạn đặc tả r1 và cho review độc lập. Đưa việc cho phép Codex review packet do DeepSeek thi công vào đặc tả để tôi quyết khi duyệt băm."

### Phép đo nền

| Điều đo | Kết quả | Lúc |
|---|---|---|
| Lease còn hiệu lực giữ một tệp của §3 (`ai-dang-giu`, clone bare mọi nhánh) | 0 người giữ, cả tám; đo lại trước khi cấp lease | 17:05Z |
| Biên nhận thật ở `ops/reviews/` có provider hay họ `deepseek` ở vai nào đó | 0 trên 352 | 17:06Z |
| `record-review` với executor `deepseek` | luôn từ chối, mã 11: `HO_CANON chưa có họ deepseek` | ca `ds1899_review_*` của nền |
| Cổng merge `kiem-merge` K4 | không đọc họ model; không phải sửa | 17:06Z |
| PR đang mở chạm cùng tệp | #1726 (`packet_loop_test.py`), #1185 (`lease_publish.py` và test); cả hai là nháp, không có lease còn hiệu lực | 17:05Z |

## 2. Hợp đồng

### Phần A: biên nhận nhận họ `deepseek` (luôn làm)

**A1. `ops/bien_nhan_v2.py`, nhận diện họ.** `HO_MODEL_CHO_PHEP` thêm `deepseek`. `_ho_model_cua_ten` trả `deepseek` cho tên chứa chữ ấy, xét sau `claude`, `gpt`, `gemini` để không đổi kết quả của tên nào đang nhận diện được. `HO_MODEL_MAC_DINH` thêm `"deepseek": "deepseek"`: `ADR-0071` điều a cho provider này đúng một họ, như `claude` và `codex`.

**A2. `ops/bien_nhan_v2.py`, vai.** `_thieu` thêm luật, áp cho mọi biên nhận dù khai mức assurance nào (kể cả `assurance_dat` hay không khai):
1. reviewer có provider hoặc họ là `deepseek` thì vi phạm (`ADR-0071` điều a: chỉ giữ vai Executor);
2. ở vai executor, provider `deepseek` và họ `deepseek` phải đi cùng nhau; một bên có mà bên kia khác hay không xác định được thì vi phạm;
3. provider của executor nhận ra không phân biệt hoa thường, nhưng chỉ một cách viết hợp lệ sau khi bỏ khoảng trắng hai đầu: đúng chuỗi `deepseek`, như cổng lease và `record-review` đang so. Viết khác (`DeepSeek`, `DEEPSEEK`) là vi phạm vai với thông báo riêng nêu cách viết đúng; khi đó chưa xét mục 2.
Provider và họ đọc qua đúng bảng nguồn mà phép tra họ đang dùng (`_nguon_tra_model`), bỏ khoảng trắng hai đầu; mục 1 và phép nhận họ không phân biệt hoa thường. Luật xét mọi khoá khai trong bảng, không chỉ khoá đầu: reviewer khai `model_family: gemini` kèm `model: deepseek-chat` là vi phạm. Executor khai provider `deepseek` mà không khai họ thì hợp lệ, vì A1 suy ra họ. Không thêm `deepseek` vào bảng provider của `.claude/dev/launcher.py`: bảng ấy là danh sách cho phép của reviewer.

**A3. `.claude/dev/packet_loop.py`, một nguồn họ.** `HO_CANON` thêm `"deepseek": "deepseek"`, vẫn nằm trên một dòng (lệnh `goi` của `ops/deepseek_ban_va.py` đọc dòng ấy trên `origin/master`). `_nc_hop_le` đòi họ nằm trong `(*HO_CANON,)` thay cho `(*MODEL_FAMILIES, "deepseek")`; dùng tuple chứ không dùng thẳng dict, để họ sai kiểu (như list) vẫn trả về không hợp lệ thay vì ném `TypeError`. Vì thế mọi họ mà ngữ cảnh lease nhận đều có trong `HO_CANON`, và ba chốt tạm của #1899 không còn đường tới: bỏ `_doi_ho_canon`, hai lời gọi nó, và chốt `HO_CANON chưa có họ deepseek` ở `cmd_record_review`.

**A4. Kết quả phải có.** Với packet executor `deepseek`, reviewer `google_antigravity`: `record-review` (cả lane `ADR-0054` lẫn lane mặc định), `mo-lai` và `accept` chạy hết như packet khác; ở lane `ADR-0054`, và ở `mo-lai`, `accept` khi có đọc biên nhận, biên nhận khai executor sai provider hay sai họ bị từ chối mã 11, state giữ nguyên từng byte. Lane mặc định không đọc biên nhận, nên không có vế từ chối này.

**A5. Tài liệu.** `ADR-0071` điều h: điều kiện đã đủ từ khi packet này land, và vế từ chối của A4 nói đúng lane; điều k: bỏ hai chốt đã gỡ, thêm `_thieu` của `ops/bien_nhan_v2.py`. Dòng `ADR-0071` ở §20 của `docs/PROTOCOL_DA_PHIEN.md` sửa theo.

### Phần B: Codex được review packet do DeepSeek thi công (chủ kho chọn)

**Bất biến của phần B.** Với packet executor `deepseek`, tập danh tính (provider, bề mặt, vận chuyển) của reviewer là model mà lease Executor, lease Reviewer, `init` và state đọc lại chấp nhận phải bằng đúng tập mà `PROVIDER_HOP_DONG` của `ops/bien_nhan_v2.py` chấp nhận, xét trên mọi tổ hợp, kể cả khi vắng trường. Nhờ vậy danh tính nào vào được đầu vòng thì ghi được kết quả ở cuối vòng. Tập ấy hôm nay có bốn phần tử: `google_antigravity` với `antigravity` và `machine/local`; `codex` với `codex_cli`, `codex_desktop` hay `codex_service`, đều đi `machine`.

**B1. `ops/lease_publish.py`.** Hằng `REVIEWER_DEEPSEEK` là ánh xạ provider sang vận chuyển: `google_antigravity` → `machine/local`, `codex` → `machine`. `_kiem_deepseek`: lease Executor nhận `reviewer` là một khoá của hằng; lease Reviewer của executor `deepseek` nhận provider là một khoá của hằng hoặc `human`. Một chốt chung cho cả hai vai và cả hai provider: bề mặt phải có, vận chuyển phải đúng giá trị trong hằng; sai hay vắng thì từ chối, nêu tên trường và giá trị đòi. Bề mặt nào hợp lệ do luật chung quyết. Họ của `codex` được vắng, suy ra `openai`. Lease Codex ngoài packet DeepSeek không bị siết thêm.

**B2. `.claude/dev/packet_loop.py`.** Cùng hằng `REVIEWER_DEEPSEEK`, giống hệt. `init` (mã 2) và `_ds_hop_le` (state không hợp lệ, mã 8) áp cùng chốt; mọi chỗ ghi reviewer trong state phải cùng một provider. `claude`, `deepseek` vẫn bị từ chối.

**B3. Tài liệu.** `ADR-0071` điều f, gồm vận chuyển của từng reviewer; `docs/PROTOCOL_DA_PHIEN.md` dòng 17 và 379. Lượt Codex review ở packet DeepSeek vẫn tính vào trần lời gọi và phần Codex như mọi packet; chủ kho vẫn chỉ định từng lease.

### Chuyển tiếp

`packet_loop.py` mới chạy với `ops/bien_nhan_v2.py` cũ trên `origin/master` thì `record-review` của mọi packet lane `ADR-0054` trả mã 11 (`HO_CANON trôi khỏi miền canon`): nó nạp bộ kiểm từ `origin/master`. Nên trước khi packet này land, điều phối dùng `packet_loop.py` của master, kể cả cho chính packet này. Hai tệp land trong cùng một merge, nên sau đó không còn khoảng lệch. Chiều ngược lại (`packet_loop.py` cũ, bộ kiểm mới) chạy được.

## 3. write_set

Phần A:

1. `ops/bien_nhan_v2.py`
2. `ops/bien_nhan_v2_test.py`
3. `.claude/dev/packet_loop.py`
4. `.claude/dev/packet_loop_test.py`
5. `docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`
6. `docs/PROTOCOL_DA_PHIEN.md`

Phần B thêm:

7. `ops/lease_publish.py`
8. `ops/lease_publish_test.py`

Bản thử, dòng thêm theo `git diff --numstat`, chép ở `ops/specs/BIEN-NHAN-DEEPSEEK/` của nhánh đặc tả (`ban-thu-A.patch`; `ban-thu-AB.patch` đã gồm A):

| Tệp | A | A và B |
|---|---:|---:|
| `ops/bien_nhan_v2.py` | 28 | 28 |
| `ops/bien_nhan_v2_test.py` | 88 | 88 |
| `.claude/dev/packet_loop.py` | 2 | 10 |
| `.claude/dev/packet_loop_test.py` | 108 | 172 |
| `docs/adr/0071-…` | 6 | 9 |
| `docs/PROTOCOL_DA_PHIEN.md` | 1 | 3 |
| `ops/lease_publish.py` | 0 | 10 |
| `ops/lease_publish_test.py` | 0 | 75 |
| **Tổng** | **233** | **395** |

Chỉ khi `phan_b: co`:

```yaml
nang_tran:
  ai_nang: ducthangho   # CHƯA DUYỆT; chỉ có hiệu lực khi chủ kho duyệt băm đặc tả này với phan_b: co
  can_cu: >-
    Luật reviewer của deepseek nằm ở hai cổng, mỗi cổng có một bộ test riêng, nên A và B chạm 8 tệp. Tách B thành packet riêng thì
    B sửa lại bốn tệp của A (packet_loop.py, packet_loop_test.py, ADR-0071, protocol) và trả thêm một vòng review, một lượt đo Windows
    cho 162 dòng. Bản thử thêm 395 dòng, còn dưới 450; xin 500 để có chỗ vá sau review mã.
  tran_cu: 6 tệp / 450 dòng thêm (ADR-0053)
  tran_moi: 8 tệp / 500 dòng thêm
```

Khối này chép nguyên vào lease (`ADR-0053`).

## 4. ngoai_pham_vi

- `.claude/dev/launcher.py`: không thêm `deepseek` vào bảng provider (§2 A2).
- `ops/deepseek_ban_va.py`: không cần sửa. `goi` tự mở khi dòng `HO_CANON` mới lên master.
- Cấp lease `deepseek` thật: sau khi packet này land, mỗi lease cần chủ kho chỉ định riêng (`ADR-0071` điều f).
- `claude` làm reviewer của DeepSeek: không mở. Claude là bên áp bản vá, chạy test và commit.
- Điều c, d, e, g, i của `ADR-0071`: giữ nguyên.
- Đọc biên nhận ở lane mặc định của `record-review`: lane ấy hôm nay không đọc biên nhận cho packet nào.

## 5. muc_tieu

1. (`ops/bien_nhan_v2.py`) A1, A2.
2. (`ops/bien_nhan_v2_test.py`) ca và đột biến của A1, A2 ở §6.
3. (`.claude/dev/packet_loop.py`) A3, A4; B2 khi chọn B.
4. (`.claude/dev/packet_loop_test.py`) ca và đột biến của A3, A4; B2 khi chọn B.
5. (`docs/adr/0071-deepseek-executor-chi-soan-ban-va.md`) A5; B3 khi chọn B.
6. (`docs/PROTOCOL_DA_PHIEN.md`) A5; B3 khi chọn B.
7. (`ops/lease_publish.py`) B1, chỉ khi chọn B.
8. (`ops/lease_publish_test.py`) ca và đột biến của B1, chỉ khi chọn B.

## 6. nghiem_thu

Ca `c…`, đột biến `m…` ở `ops/bien_nhan_v2_test.py`; `ds…` ở `.claude/dev/packet_loop_test.py`; `L…` là hàng của ca `t312` ở `ops/lease_publish_test.py`.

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
| B1, ai được review; họ vắng; lease Codex ngoài DeepSeek | `t312`: `L12` `L16` `L18` `L19` `L20` `L22` | gỡ `codex` khỏi hằng; thêm `claude` vào hằng; lease Executor không nhận `codex`; lease Reviewer `codex` bị chặn; lease Reviewer nhận `claude`; siết nhầm lease Codex ngoài DeepSeek |
| Bất biến B, cổng lease: hằng hai cổng bằng nhau; mọi bề mặt × mọi vận chuyển, kể cả vắng, hai vai lease, so với `PROVIDER_HOP_DONG` nạp thật | `t314_wp1964_…` | nhận lại `machine/local` ở lease Executor; ở lease Reviewer; vắng vận chuyển được qua; vắng bề mặt được qua; hằng lệch; bề mặt lạ. Thêm vế ngược: biên nhận nới một mình thì ca cũng đỏ |
| B2, ai được review | `ds1899_init` `ds1899_state` `ds1899_review_codex` | `ds_rv_go_codex` `ds_rv_them_claude` `ds_rv_init_chi_ag` `ds_rv_init_siet_nham` `ds_load_chi_ag` `ds_load_reviewer_lech_nhau` |
| Bất biến B, `init` và state: cùng ma trận, đúng bốn danh tính được nhận | `ds1899_danh_tinh` `ds1899_state` | `ds_rv_hang_lech` `ds_rv_be_mat_la` `ds_rv_init_nhan_legacy` `ds_rv_init_bo_surface` `ds_load_nhan_legacy` `ds_load_bo_surface` |
| Bất biến B, cuối vòng: ba danh tính Codex và danh tính Antigravity đi hết `record-review` | `ds1899_review_codex` `ds1899_review_0054` | `ds_rv_go_codex` `ds_review_chan_lai` |

Các ca A4 đi chuỗi lệnh thật từ `init`, không sửa tay state. Mỗi lệnh có đọc biên nhận thử năm biên nhận sai ở executor (họ khác, provider khác, không khai provider, không khai cả hai, họ `deepseek` với provider khác), đòi mã 11 đúng lý do và state giữ nguyên từng byte.

| Mã | Phép đo | Nền | Bản thử | Làm nó đỏ |
|---|---|---|---|---|
| T1 | `python ops/bien_nhan_v2_test.py`: hai số của dòng ca và dòng đột biến bằng nhau, trên clone có đủ object mà biên nhận trỏ tới | 98/98 ca, 153/153 đột biến | 104/104 ca, 168/168 đột biến, ở cả A lẫn A và B | đột biến `m158` tới `m172` |
| T2 | `packet_loop_test.py`, mọi ca và mọi đột biến | CI master xanh | bốn mảnh `packet_loop_test_manh.py --manh i/4`: 2037/2037 ca, cả bốn mã 0 (A và B). Mảnh 0 phải chạy một mình trong clone sạch với `PYTHONDONTWRITEBYTECODE=1`, vì chốt WP1174 so nội dung checkout trước và sau; đột biến `ds*` 34/34 (A), 44/44 (A và B); đột biến `r812`, `r813`, `r834` 208/208 trên bản thử của r1, chưa chạy lại | đột biến `ds*` của bảng trên |
| T3 | `python ops/lease_publish_test.py`, chỉ khi chọn B | CI master xanh | `t312` 42/42 và `t314` 6/6 đột biến; bộ đầy đủ 348/353, năm ca đỏ (`t136` `t139` `t222` `t231` `t235`) cũng đỏ trên nền cùng lý do: Git ở máy này không báo tên và phiên bản TLS | mười hai đột biến của hai hàng B ở cổng lease |
| T4 | `_thieu` và họ model trên 352 biên nhận thật, trước và sau khi sửa | không áp dụng | 0 tệp khác nhau | một luật A2 bắt nhầm biên nhận cũ |
| T5 | `python ops/deepseek_ban_va_test.py` | 17/17 ca, 166/166 đột biến | như nền | `HO_CANON` tách thành nhiều dòng thì `goi` thật dừng: người thi công chạy `re.search` của `lenh_goi` trên tệp mới, phải khớp |
| T6 | `doctrine-scan`, `adr-song`, `git diff --check`, `ruff --select F` so với nền | sạch | sạch, delta 0 | cổng sẵn có, không thử đột biến riêng |
| T7 | `git diff --numstat` | không áp dụng | 233 (A), 395 (A và B) | vượt trần hay chạm tệp ngoài hàng đã chọn ở §0 thì dừng trước review |
| T8 | reviewer đối chiếu điều a, f, h, k của `ADR-0071` và ba chỗ của protocol với mã | không áp dụng | không áp dụng | một câu nói rộng hơn điều mã làm |
| T9 | Windows: cặp nền và ứng viên cùng máy (`ADR-0060` M3) cho các bộ test của write set | chưa đo | chưa đo | ca đỏ ngoài tập đỏ của nền |

Khi `phan_b: khong`: năm hàng cuối của bảng vế và T3 không áp dụng; `ds1899_init`, `ds1899_state` vẫn chạy và giữ luật cũ, chỉ nhận reviewer `google_antigravity`.

## 7. luat_dung

- Trần vòng, lời gọi Codex, revision và lớp lặp: `ADR-0069` Q2, Q3, Q4. Trần kích thước: §0 và §3.
- Vòng review và approve: `ADR-0060` M1, protocol §12.
- Điểm hỏi chủ kho: E5 cho duyệt băm, lựa chọn ở §0, cấp lease, audit và merge (§8); E2 cho `nang_tran`. E1, E3 theo `ADR-0067` khi phát sinh.

## 8. pham_vi_e

- **E5: chạm.** Phần A bỏ ba chốt đang chặn mọi kết quả review của packet DeepSeek, tức làm cho đường ấy dùng được. Phần B sửa cổng cấp lease và cho thêm Codex quyền review packet DeepSeek, đổi điều f của `ADR-0071`.
- **E4: không chạm.** Không gọi API, không gửi gì ra ngoài, không xoá ref.
- Hệ quả theo `ADR-0067`: chủ kho duyệt băm sau khi review approve, cấp lease, audit `human_audited` và duyệt merge neo SHA; không tự merge.
- Hỏi trong một lượt: băm, lựa chọn ở §0, `nang_tran` nếu chọn B, và cấp lease.

## 9. hinh_dang_ke_thua

#1927 hoàn tất bình thường, không tách theo `ADR-0069` Q3, nên không lớp nào mang số đếm sang. Các lớp từng lặp ở #1899 và #1927 mà packet này dễ gặp lại:

| Lớp | Chỗ packet này tránh |
|---|---|
| `lo-vai-va-danh-tinh-hai-cong` | §2 A2 xét cả hai vai, cả provider lẫn họ, mọi khoá khai; phần B phát biểu bằng một bất biến giữa bốn cửa và biên nhận, khoá bằng ma trận mọi tổ hợp thay vì từng trường |
| `ca-khong-do-dau-ra-hop-dong` | mỗi vế có đột biến riêng; ca A4 đi chuỗi lệnh thật và có vế dương |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | T8 |
| `loi-phep-do-thanh-dat` | A3 bỏ đường `KeyError` bằng cách cho phép nhận họ và phép tra họ dùng chung một bảng |

## 10. chua_do_duoc

- Windows: chưa chạy bộ nào cho bản thử.
- Toàn bộ bảng đột biến của `packet_loop_test.py` và `ci_dang_ky_test.py`: chưa chạy xong trên bản thử; đo ở bước thi công và CI.
- `assurance_target: human_audited` ở lease Executor: `record-review` của một reviewer là model luôn bị từ chối, với mọi executor chứ không riêng DeepSeek. Đó là đường hợp lệ khác: chủ kho audit bằng `human_exact_head_audit.v1` và `kiem-merge` đọc nó ở K4, không qua `record-review`; đo 26-12-2026, 61 tệp lease trong kho khai mức ấy, tính mọi vai. Packet này không đổi.
- Lease Reviewer `human` được để trống bề mặt và vận chuyển theo luật chung, còn biên nhận của người đòi bề mặt. `t314` chỉ so `human` khi cả hai trường được khai.
- Lease Codex ngoài packet DeepSeek vẫn khai được `machine/local`, giá trị mà biên nhận không nhận. Lỗ ấy có trước packet này và nằm ngoài phạm vi; ghi thành nợ `LEASE-CODEX-MACHINE-LOCAL-KHONG-GHI-DUOC`.
- Biên nhận kiểm cấu trúc, không chứng minh model nào đã chạy: giới hạn chung của `ops/bien_nhan_v2.py`.
- Provider viết sai cách mà họ cũng lệch thì lượt đầu chỉ báo lỗi cách viết; sửa xong mới thấy lỗi lệch họ. Ở `cross_approved`, luật chung có thể báo thêm rằng không xác định được họ của executor. Biên nhận bị từ chối ở mọi bước.
- Tên model không nhận diện được đứng cạnh một tên `deepseek` thì bị bỏ qua, không thành vi phạm.
- `kiem-merge` không đọc họ model hay provider của reviewer; ai review packet DeepSeek được kiểm ở lease, ở `record-review` và khi chủ kho audit.

## 11. Đổi so với r2

Hồ sơ lượt 1, lượt 2: `ops/specs/BIEN-NHAN-DEEPSEEK/review/dt-l1/`, `dt-l2/` của nhánh đặc tả (Codex, cả hai `changes_requested`).

| Finding | Lớp | Chỗ vá |
|---|---|---|
| C01 (P2) | `lo-vai-va-danh-tinh-hai-cong` | Hai lượt liền cùng một gốc: cổng đầu vòng và biên nhận cuối vòng đọc hai bảng danh tính khác nhau. r2 vá trường vắng, còn sót giá trị `machine/local`. r3 bỏ cách vá từng trường: §2 phần B nêu bất biến hai tập bằng nhau, B1 và B2 dùng một chốt chung, §6 khoá bằng ma trận mọi tổ hợp so với `PROVIDER_HOP_DONG` nạp thật, cả hai chiều. Các trường khác của lease mà `record-review` đòi khớp đã được thử từng cái; kết quả còn lại khai ở §10 |
| C02 (P3) | `lo-vai-va-danh-tinh-hai-cong` | Đã đóng ở lượt 2; phần A không đổi từ r2 |

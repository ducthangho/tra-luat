VERDICT: changes_requested

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/1a39a828/ket-qua.json), đọc lại và kiểm bằng `kiem-verdict`: **rc=0, HỢP LỆ**. Có **C01 P2** và **C02 P3**.

```text
spec_sha256: 20df3f03359a162139f0e5d4df74131f61fd6cc16fc4a27e736cea5e5b69659b
reviewed_sha: 437748d9cb23afd2b658916e021e8fb32e4b2d3d
reviewed_tree: 6efcb27f9702b5972f16daba8051d389fc8c6ece
```

Reviewer: `codex`, họ `openai`; bề mặt `codex_service`, transport `machine`. Môi trường Linux, Python 3.13.18, Git 2.43.0, sandbox `workspace-write`. Model/effort phục vụ không được đo độc lập. HEAD/tree và trạng thái tracked/untracked của kho nguồn không đổi.

**Bảng lớp**

“Chỗ” dưới đây là cửa, hàm, đoạn đặc tả hoặc nhóm tiêu chí được kiểm; các lớp có thể giao nhau.

| class_slug | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức mở cao nhất |
|---|---|---|---|---|---|
| `lo-vai-va-danh-tinh-hai-cong` | Cấu hình được nhận phải nhất quán xuyên vòng | 10 cửa¹; 764 đầu vào sai | — | Sạch trong phạm vi đo | — |
| `loi-phep-do-thanh-dat` | Lỗi thực thi không được dùng làm bằng chứng giết đột biến | 9 vị trí; 47 đột biến | C01 | Mở | P2 |
| `ca-khong-do-dau-ra-hop-dong` | Ca kiểm đúng đầu ra và có đột biến nhắm đích | 13 hàng nghiệm thu; 12 ca DeepSeek; 63 đột biến lease | — | Sạch về khẳng định hành vi; lỗi tín dụng ở C01 | — |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | Tài liệu khớp hợp đồng và mã | 4 đoạn sửa; quét 13 tệp liên quan | — | Sạch | — |
| `duong-audit-nguoi-va-fallback` | Siết reviewer model giữ các đường audit hợp lệ | 6 điểm đối chiếu; 3 ca tương thích | — | Sạch trong phạm vi đo | — |
| `pham-vi-va-tham-quyen-packet` | Phạm vi, trần và kế thừa được khai đúng | 6 mục đặc tả; 4 ADR | — | Sạch ở mức đặc tả | — |
| `so-dem-dot-bien-khong-khop-pham-vi` | Số đếm phải khớp tập thực sự đo | 4 hàng số liệu | C02 | Mở | P3 |

¹ Hai vai lease, `init`, `_load`, `record-lease`, `begin-attempt`, `record-review`, `mo-lai`, `accept`, `_thieu`.

**C01 — P2 — `loi-phep-do-thanh-dat`: T9 thay cả đột biến, nên bỏ lọt một tín dụng giả trong chính tập nghiệm thu.**

Vị trí: [§6 T9, dòng 140](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DEEPSEEK-REVIEWER-CODEX-2-r1.md:140), [§9, dòng 163](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DEEPSEEK-REVIEWER-CODEX-2-r1.md:163); định nghĩa đột biến trong [bản thử, dòng 308](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DEEPSEEK-REVIEWER-CODEX-2/ban-thu.patch:308).

`ds_init_bo_reviewer_ag` của bản thử bỏ chốt vai nhưng để nguyên phép tra `REVIEWER_DEEPSEEK[a.reviewer]`. Với reviewer `claude`, CLI sập bằng `KeyError`, và bộ chạy vẫn ghi `GIET`.

Tệp test tại `8985d23c` mà T9 yêu cầu thay vào còn **đổi thân chính đột biến ấy**, bổ sung điều kiện membership trước phép tra bảng. Nó cũng bổ sung đầu vào Claude đủ danh tính. Vì thế T9 đang kiểm một đột biến khác dù tên không đổi.

Phản chứng đã chạy bằng [review2113_t9_counterexample.py](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review2113_t9_counterexample.py), **rc=0**:

| Đột biến | Bộ test/phân loại | Kết quả |
|---|---|---|
| Của bản thử | Của bản thử | CLI rc **1**, traceback `KeyError: 'claude'`, vẫn **GIET** |
| Của bản thử | Của `8985d23c` | **TIN_DUNG_GIA** |
| Của `8985d23c` | Của `8985d23c` | CLI rc **0**, sai hành vi mong đợi rc 4, **GIET** hợp lệ |

[Bằng chứng đầy đủ](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review2113-counterexample/results.json). Đối chiếu registry cho thấy đúng **một** định nghĩa khác trong tập 47 tên.

Đây là lỗi đặc tả mức P2: làm đúng T9 vẫn có thể tuyên bố đạt khi đột biến của ứng viên chỉ chết vì sập. Nó thuộc ngoại lệ được giữ lại tại [§4, dòng 91](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DEEPSEEK-REVIEWER-CODEX-2-r1.md:91).

Đề xuất sửa chung tại §6/T9:

- Ghim thân đột biến, ca đích và dữ liệu kiểm của **ứng viên**; bộ phân loại bổ sung chỉ quan sát kết quả.
- Đối chiếu nội dung đột biến, không chỉ tên và tổng số; lệch đối tượng đo phải làm T9 đỏ.
- Sửa đột biến gây sập thành biến thể sai ngữ nghĩa có kiểm soát trong write set hiện có.
- Ca hồi quy giữ nguyên đột biến hiện tại: T9 phải bác; biến thể ngữ nghĩa trả rc 0 phải được tính giết. Thêm đột biến bỏ phép đối chiếu nội dung để chứng minh chốt mới có tác dụng.

Việc sửa bộ phân loại tổng quát vẫn thuộc #2114. Lớp này đã mang số đếm 2; lượt tái xuất này cần mục sổ mới theo §9 và ADR-0069 Q4.

**C02 — P3 — `so-dem-dot-bien-khong-khop-pham-vi`: phép đo M01 thiếu một ca trong số đếm.**

Vị trí: [§1, dòng 31–32](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DEEPSEEK-REVIEWER-CODEX-2-r1.md:31).

Đặc tả khai mỗi phép cài lỗi làm **7 ca trên nền**, **8 ca trên bản thử** nhận `GIET` sai. Đo lại trên cả `_bieu_dien_duong` và `_ds_duong` cho:

| Cây | Số ca nhận `GIET` sai mỗi phép |
|---|---:|
| Nền | **8** |
| Bản thử | **9** |

Ca bị bỏ sót là `ds1899_review_0054`. Các tệp thuộc write set trên HEAD được giao trùng nội dung với nền `b11a2ef0…`; ba ca đối chứng nền đã chạy đều đạt trước khi cài lỗi.

[Bằng chứng nền](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review2113-base-m01/results.json), [bằng chứng bản thử](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review2113-candidate-m01/results.json).

Sửa hai số thành 8/9, thêm tên ca và thời điểm đo; lấy số đếm từ danh sách kết quả thực chạy. Sai số không đổi kết luận **M01 có sẵn trên nền**, nên xếp P3. C01 của đặc tả #1992 về nhãn `ds*` đã được sửa đúng tại T2: **46 `ds_*` + 1 `r812_bo_h_check`**.

**Đã kiểm và sạch**

[Lệnh đầy đủ, mã thoát và đường dẫn kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review2113-evidence.json). Các phép Python dùng `PYTHONDONTWRITEBYTECODE=1`; tệp thử nằm trong `nhap`.

| Lệnh/phép đo | rc | Bằng chứng |
|---|---:|---|
| `lease_publish_test.py --chi-ca=t312_` | 0 | 1/1 ca; 50/50 đột biến đúng chốt |
| `lease_publish_test.py --chi-ca=t314_` | 0 | 1/1 ca; 13/13 đột biến đúng chốt |
| Bộ chọn `ds1899_*` trên bản thử | 0 | 12/12 ca |
| Bộ chọn 47 đột biến của bản thử | 0 | 64 kết quả ca đích; một tín dụng giả ở C01 |
| T9 theo nguyên chỉ dẫn | 0 | 47/47 được phân loại giết, nhưng khác đối tượng đo ở C01 |
| `review2113_identity.py` | 0 | 315 lease cũ không lệch; 764 đầu vào sai bị chặn; 448 đầu vào ngoài DeepSeek không đổi; 6 cấu hình dương qua projection/state |
| Ba ca human audit/WP1174 | 0 | 3/3 đạt |
| Sáu ca biên nhận `c102`–`c107` | 0 | 6/6 đạt |
| Hai ca `deepseek_ban_va`: `lease_sai`, `ap_kiem` | 0 | 2/2 đạt |
| `doctrine-scan`; `adr-song` | 0 mỗi lệnh | 21 tệp sạch; 72 ADR khớp 72 dòng |
| `git apply --check`; `git diff --check` | 0 mỗi lệnh | Bản thử áp sạch; 7 tệp, 281 dòng thêm |
| Ruff pin/probe contract | 0 | 3 phép kiểm, không lỗi |
| `kiem-verdict …/ket-qua.json` | 0 | JSON hợp lệ |

Không thấy đường hợp lệ bị chặn bởi yêu cầu `cross_approved`: các họ reviewer model được phép đều khác DeepSeek; lease Reviewer người vẫn được nhận; K4 human audit không đọc target này; đường same-family của WP1174 được giữ qua các ca tương thích.

Ranh giới loại trừ tại §4 đủ rõ để áp: M01 tổng quát và thiếu sót metadata chung được khai thành nợ; tín dụng giả của chính tập nghiệm thu vẫn phải báo. Không phát hiện tài liệu hay skill hiện hành ngoài write set cần đổi luật reviewer DeepSeek.

Khối `nang_tran` khai rõ chưa được duyệt, phù hợp ADR-0053. E5 và kế thừa lớp phù hợp ADR-0067/0069. **Windows `required`**, theo ADR-0060 M3 bước 2.

**Không đo được / kết quả chưa đạt**

- **Failed:** bare Ruff rc=1 ở cả nền và bản thử, cùng 16 chẩn đoán; delta=0. Script kiểm danh tính lần đầu lỗi thuộc fixture reviewer, đã sửa và chạy lại rc=0.
- **Skipped:** không có trong các ca chọn lọc đã báo đạt.
- **Not_run:** Windows, CI, `full_mutant_audit`, các bộ test đầy đủ và nguyên ma trận T6 gồm 872 trường hợp. Phép quét 764 trường hợp của lượt này có phạm vi riêng.
- Chưa chạy `mo-lai`/`accept` với `codex_desktop`, `codex_service`; giữ giới hạn §10.
- Không xác minh GitHub/lease hiện hành, freshness remote, model/effort phục vụ hay toàn bộ nội dung ignored artifacts. Không dùng các phần chưa đo làm bằng chứng đạt.

KET_LUAN: changes_requested

VERDICT: approve

Review **đặc tả DEEPSEEK-REVIEWER-CODEX-2 r2, lượt 2**: không có finding mở. C01 và C02 đều **ĐÃ VÁ THẬT**.

```text
spec_sha256: f48eec4a75b94e0e302548b896605807769e14868285c661c205579dea04f3af
reviewed_sha: 625cb181ed72137cd76ff6db6ee51bc8ff242bb5
reviewed_tree: 6c0a935aeb530d4bf12e480b01d1d5e49ccff456
```

Reviewer: `codex/openai`, bề mặt `codex_service`, transport `machine`. Linux, Python 3.13.18, Git 2.43.0; sandbox `workspace-write`. Kho nguồn giữ nguyên HEAD/tree và sạch tracked/untracked. Mọi phép thử ghi trong `nhap`.

**Bảng lớp**

“Chỗ” là cửa, hàm hoặc mục đặc tả được kiểm; các lớp có thể giao nhau.

| class_slug | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức mở cao nhất |
|---|---|---|---|---|---|
| `lo-vai-va-danh-tinh-hai-cong` | Cấu hình được nhận nhất quán xuyên vòng | 10 cửa; 764 đầu vào sai | — | Sạch trong phạm vi đo | — |
| `loi-phep-do-thanh-dat` | Đột biến nghiệm thu không nhận tín dụng nhờ sập | 9 vị trí; 110 đột biến | C01 đã đóng | Sạch trong phạm vi §4 | — |
| `ca-khong-do-dau-ra-hop-dong` | Ca đo đúng hành vi và có đột biến nhắm đích | 13 hàng §6; 12 ca DeepSeek | — | Sạch | — |
| `thieu-dong-bo-protocol-va-luat-quan-tri` | Tài liệu và mã cùng hợp đồng | 4 đoạn sửa; quét tài liệu/skill liên quan | — | Sạch | — |
| `duong-audit-nguoi-va-fallback` | Giữ các đường audit hợp lệ | 6 điểm đối chiếu; 3 ca tương thích | — | Sạch trong phạm vi đo | — |
| `pham-vi-va-tham-quyen-packet` | Write set, trần, authority và kế thừa được khai đúng | 6 mục đặc tả và ADR tương ứng | — | Sạch ở mức đặc tả | — |
| `so-dem-dot-bien-khong-khop-pham-vi` | Số đếm khớp tập thực sự đo | 5 lời khai định lượng | C02 đã đóng | Sạch | — |

**ĐỐI CHIẾU LƯỢT TRƯỚC**

**C01 — `loi-phep-do-thanh-dat`: ĐÃ VÁ THẬT.**

[T9 tại đặc tả:140](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DEEPSEEK-REVIEWER-CODEX-2-r2.md:140) hiện đo đột biến, ca đích và dữ liệu của chính ứng viên. Đối chiếu registry với bốn log xác nhận **47 tên riêng biệt, 62 ca đích**, không có tập đích rỗng; băm tệp test ở cả bốn log khớp ứng viên.

Phép đo tự chạy:

- T9: **47/47**, cả bốn mảnh rc=0.
- `--tu-kiem`: **6/6**, rc=0; bác đột biến r1 gây `KeyError` và bốn kiểu sập, nhận đột biến sai ngữ nghĩa r2.
- Thêm `--tat-chot`: **1/6**, rc=1 đúng dự kiến.
- Phần lease: **63 đột biến, 4.515 lần gọi, 0 sập**, rc=0; `--gay-sap` trả rc=1.

[Bằng chứng registry](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-19d8a4e3/t9-registry.json), [đối chứng T9](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-19d8a4e3/selftest.log). Không tìm thấy đột biến trong tập nghiệm thu hiện tại chỉ chết vì sập mà T9 vẫn nhận.

**C02 — `so-dem-dot-bien-khong-khop-pham-vi`: ĐÃ VÁ THẬT.**

[Đặc tả:31](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DEEPSEEK-REVIEWER-CODEX-2-r2.md:31) đã sửa thành **8 ca trên nền, 9 trên bản thử**. Tôi gây `KeyError` riêng tại `_bieu_dien_duong` và `_ds_duong`: cả hai phép đều tái lập đúng các số này, gồm `ds1899_review_0054`; bản thử thêm `ds1899_review_codex`. Đối chứng nền **10/10**, bản thử **12/12** đạt; hai lệnh đo rc=0.

[Bằng chứng nền](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-19d8a4e3/m01-base/results.json), [bằng chứng bản thử](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-19d8a4e3/m01-candidate/results.json).

**Đã kiểm và sạch**

[Lệnh, mã thoát và bằng chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-19d8a4e3/evidence.json). Python dùng `PYTHONDONTWRITEBYTECODE=1`.

| Lệnh/phép đo | rc | Kết quả |
|---|---:|---|
| `do_t9.py candidate i/4`, i=0–3 | 0 mỗi lệnh | 12+12+12+11 đột biến đạt |
| `do_lease.py candidate` | 0 | 50/50 và 13/13 đúng chốt; không sập |
| `probe_m01.py` trên nền và bản thử | 0 mỗi lệnh | Xác nhận M01 có sẵn; số đếm 8/9 |
| `identity.py` | 0 | 315 lease cũ không lệch; 764 đầu vào sai bị chặn; 448 đầu vào ngoài DeepSeek không đổi; 6 cấu hình dương đạt |
| `selected.py` | 0 | 3/3 ca human audit/WP1174 đạt |
| Các ca biên nhận c102–c107 | — | 6/6 đạt trong lượt chọn ban đầu |
| `receipt.py`, chạy lại c14/c40/c76 | 0 | 3/3 đạt sau khi bổ sung ref mặc định cho bản sao |
| `deepseek_selected.py` | 0 | `lease_sai`, `ap_kiem`: 2/2 đạt |
| `doctrine-scan`; `adr-song` | 0 mỗi lệnh | 21 tệp sạch; 72 ADR khớp |
| `git apply --check`; `git diff --check` | 0 mỗi lệnh | Áp sạch; không lỗi whitespace |
| `git diff --numstat` | 0 | Đúng 7 tệp, 284 dòng thêm |
| Ruff pin/probe contract | 0 | 3 phép kiểm, không lỗi |

Sáu tệp ngoài `packet_loop_test.py` trùng blob với `8985d23c`, đúng lời khai §3. Nhãn đếm của C01 đặc tả #1992 cũng đã đúng: **46 `ds_*` + 1 `r812_bo_h_check`**.

[§4:91](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DEEPSEEK-REVIEWER-CODEX-2-r2.md:91) đủ rõ để reviewer mã áp dụng: M01 tổng quát thuộc #2114; tín dụng giả trong chính tập nghiệm thu vẫn phải báo. **Không tuyên bố M01 tổng quát đã được sửa.**

Không thấy yêu cầu `cross_approved` chặn đường hợp lệ: reviewer model được phép khác họ DeepSeek; lease Reviewer người và K4 human audit vẫn tồn tại; các ca WP1174 đạt. Điều f/k và hai đoạn protocol khớp mã; không phát hiện nguồn luật hiện hành ngoài write set cần sửa.

Khối `nang_tran`, E5 và kế thừa lớp phù hợp ADR-0053/0067/0069. **Windows vẫn `required`** theo ADR-0060 M3 bước 2.

**Không đo được và kết quả chưa đạt**

- **Failed:** bare Ruff rc=1 trên cả nền và bản thử, cùng 16 chẩn đoán; delta=0.
- Probe biên nhận ban đầu lỗi selector của reviewer; lượt kế thiếu ref mặc định trong bản sao. Đã sửa thiết lập và chạy lại phần lỗi đạt.
- **Skipped:** không có trong các ca được báo đạt.
- **Not_run:** Windows, CI, `full_mutant_audit`, các bộ test đầy đủ, nguyên ma trận T6 872 trường hợp và 362 chuỗi CLI. Giữ các giới hạn §10 về `codex_desktop`/`codex_service`.
- Không xác minh GitHub/lease hiện hành, freshness remote, model/effort phục vụ độc lập hoặc toàn bộ byte của ignored artifacts.

Đã ghi và đọc lại [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/19d8a4e3/ket-qua.json) theo đúng tập khóa prompt, với hai đối chiếu C01/C02. **Kiểm Q5 chưa đạt, rc=12:** prompt yêu cầu `bang_lop` chỉ chứa lớp có finding hiện tại nên danh sách rỗng; [validator:7809](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop.py:7809) còn yêu cầu hai lớp của `doi_chieu` ở trạng thái đóng. Đây là xung đột yêu cầu đầu ra; không được coi JSON đã qua `kiem-verdict`.

KET_LUAN: approve

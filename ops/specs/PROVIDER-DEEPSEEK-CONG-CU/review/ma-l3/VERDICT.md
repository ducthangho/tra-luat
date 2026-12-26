VERDICT: approve

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/6551ae40/ket-qua.json). Cổng `kiem-verdict --truoc …/c7e50637/ket-qua.json` xác nhận **HỢP LỆ**, rc=0.

SHA đã review: `f800b76c4bc10842ef7306df918d6a033efc76ad`  
Tree: `6494199c5c80966feca756ae1edda5e635db32ad`  
Nền: `c404dd5c7673b923dd0a7e37f5acb8da66468a68`

Băm toàn văn đặc tả khớp `816a454d1da641d83583daf94cb882a6d41e018f6b51a7b82054592e40188a80`. Review Class đo bằng classifier: **sensitive**. Reviewer `codex/openai`; provider runtime `openai_codex`, surface `codex_service`, transport `machine`.

**Windows theo ADR-0060 M3:** bước 1 không khớp làn lưu trữ; bước 2 khớp vì đặc tả khai `required` và mã mới chứa `subprocess`, `pathlib`, `encoding=`. Kết luận **required**, dừng ở bước 2. Windows native chưa đo.

**ĐỐI CHIẾU LƯỢT TRƯỚC**

| Finding | Phân loại | Bằng chứng tự chạy trên SHA mới |
|---|---|---|
| M04 | **ĐÃ VÁ THẬT** | Chuỗi từ chối → thành công → 429/log A → 402/log B → sửa/log C giữ đủ A/B/C, có 6 tin nhắn, `luot=2`; không lặp yêu cầu bị từ chối trước lượt đầu. Đột biến lọc lịch sử theo lượt tính bị giết. Chỗ sửa: [ops/deepseek_ban_va.py:419](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va.py:419). |
| M05 | **ĐÃ VÁ THẬT** | Ngoại lệ trần, assertion sai tên ca và thay câu chữ đều không được tín dụng. Assertion đúng ca/thuộc tính được tính. Đột biến `moi_vai`, `bo_han`, `trang_lech_sap` bị giết; 19 đối chứng tự kiểm đạt. Chỗ sửa: [ops/deepseek_ban_va_test.py:627](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va_test.py:627). |
| M06 | **ĐÃ VÁ THẬT** | Cả ba lệnh từ chối thư mục ngoài Git, thư mục con và kho khác: **9/9 rc=4**, API nhận **0** yêu cầu. Gốc worktree hợp lệ vẫn rc=0. Chỗ sửa: [ops/deepseek_ban_va.py:518](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va.py:518). |
| M07 | **ĐÃ VÁ THẬT** | `--doan` có 5.000 chữ số trả rc=2 trước API; SSE lồng 99.999 tầng trả rc=11, biên nhận `dut`; không ngoại lệ thoát ra. Chỗ sửa: [ops/deepseek_ban_va.py:269](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va.py:269) và [dòng 348](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/deepseek_ban_va.py:348). |

Bằng chứng: [probes.jsonl](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/6551ae40-review/probes.jsonl), [probes_extra.jsonl](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/6551ae40-review/probes_extra.jsonl).

**Bảng lớp**

“Số chỗ” đếm hàm, nhóm ca hoặc điều khoản đã kiểm; không phải số nhánh được phủ động.

| class_slug | Bất biến | Số chỗ | Finding hiện tại | Trạng thái | Mức mở cao nhất |
|---|---|---:|---|---|---|
| lease-rc9-khong-bao-dam-hieu-luc | Đọc đủ bản lease, xác nhận hiệu lực | 8 | — | Sạch | — |
| toan-ven-ho-so-va-ro-ri-ngoai-git | Hồ sơ đúng nguồn, cấu trúc và vị trí | 8 | — | Đóng M06 | — |
| dem-luot-va-an-toan-api-call | Đếm đúng, giữ hội thoại, kiểm soát lỗi | 4 | — | Đóng M04, M07 | — |
| ap-ban-va-khong-nguyen-van-va-eol | Byte, mode, commit và số dòng khớp | 5 | — | Sạch | — |
| ca-khong-do-dau-ra-hop-dong | Ca và bộ chấm đo đúng thuộc tính | 21 | — | Đóng M05 | — |
| thieu-dong-bo-protocol-va-luat-quan-tri | ADR-0071 c/h/k và D0 khớp hợp đồng | 4 | — | Sạch | — |

**Finding mới:** không có.

**Đã kiểm và sạch**

- C01: phép đo riêng đọc đúng **35/35** bản lease, gồm cây lồng, tên Unicode/TAB/xuống dòng và blob dùng chung khác đuôi. Bản rút trong tag bị chặn rc=4 trước API; bản sao hợp lệ trong cây lồng qua chốt lease.
- C05: `do_GET`, phân loại DNS/chứng chỉ và fixture symlink có phép đo hành vi trong bộ ca. Bộ chấm không còn cấp tín dụng từ ngoại lệ trần hoặc thay câu chữ.
- Hồi quy M01–M03: hồ sơ chưa đẩy/hỏng, tag và Git replace, mode, LF, write set, commit không tồn tại và tree OID đều được kiểm. Câu trả lời chứa CR/CRLF được khôi phục nguyên byte sau Git; `ap` vẫn từ chối rc=12.
- Lỗi đĩa trước API không giữ lượt: rc=4, không yêu cầu mạng; thử lại thành công ở lượt 1.
- Diff có **1.198 dòng thêm**, trong trần đã duyệt. Không báo thiếu đăng ký CI theo phạm vi được giao.

| Lệnh/phép đo | Kết quả |
|---|---|
| `python3 -B ops/deepseek_ban_va_test.py` | **passed**, rc=0; **17/17 ca, 166/166 đột biến** |
| `probes.py`, `probes_extra.py` | **passed**, các lượt chạy cuối rc=0 |
| Ruff `--no-cache --select F` trên hai tệp mã | **passed**, rc=0; Ruff 0.17.8 |
| Ruff pin/probe contract | **passed**, rc=0; `RUFF_CONTRACT 3 []` |
| `packet_loop.py adr-song --root …` | **passed**, rc=0; 70/70 ADR |
| `packet_loop.py doctrine-scan --root …` | **passed**, rc=0; 20 tệp, 0 vi phạm |
| `git diff --check BASE HEAD` | **passed**, rc=0 |
| `packet_loop.py kiem-verdict … --truoc …` | **passed**, rc=0; **HỢP LỆ** |

Log: [suite.log](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/6551ae40-review/suite.log), [checks.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/6551ae40-review/checks.json). Script phản chứng lần đầu lỗi đặt tên tham số trong chính script reviewer; đã sửa ở vùng nháp và chạy lại đạt.

**Không đo được:** Windows native, API/GitHub thật và full CI/selftest: `not_run`; model/effort thực phục vụ: `not_measured`. Suite không báo ca `skipped`. Phép đo chạy trên Linux, Python 3.13.18, Git 2.43.0, môi trường thử rỗng được cấp lại dữ liệu giả, origin bare và API loopback.

Không sửa checkout. HEAD/tree, diff/index và danh sách trạng thái đầu–cuối khớp; không đọc nội dung vùng bị cấm. Sandbox thực tế là `workspace-write`.

JSON giữ ba lớp vừa đóng từ lượt trước theo ADR-0069 Q5:

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "PROVIDER-DEEPSEEK-CONG-CU",
  "loai": "ma",
  "luot": 3,
  "doi_tuong": "f800b76c4bc10842ef7306df918d6a033efc76ad",
  "luc": "2026-12-26T06:20:27Z",
  "reviewer": {
    "provider": "codex",
    "model_family": "openai"
  },
  "nguon": "stdout",
  "ket_luan": "approve",
  "findings": [],
  "bang_lop": [
    {
      "class_slug": "dem-luot-va-an-toan-api-call",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "ca-khong-do-dau-ra-hop-dong",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "toan-ven-ho-so-va-ro-ri-ngoai-git",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "M04",
      "class_slug": "dem-luot-va-an-toan-api-call",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "6551ae40-review/probes.jsonl, M04_history: rc=[10,0,10,10,0]; giữ REVIEW-A/B/C, 6 tin nhắn, luot=2; không lặp lượt từ chối đầu. Đột biến ke_theo_luot_tinh bị ca ba_luot giết."
    },
    {
      "finding_id_truoc": "M05",
      "class_slug": "ca-khong-do-dau-ra-hop-dong",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "6551ae40-review/probes.jsonl: ngoại lệ trần, assertion sai ca và đổi chữ đều không được tín dụng; assertion đúng ca/thuộc tính được tính. moi_vai, bo_han, trang_lech_sap bị giết. Suite rc=0: 17/17 ca, 166/166 đột biến; tự kiểm 19 đối chứng đạt."
    },
    {
      "finding_id_truoc": "M06",
      "class_slug": "toan-ven-ho-so-va-ro-ri-ngoai-git",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "6551ae40-review/probes.jsonl, M06_roots: cả goi/ap/kiem từ chối thư mục ngoài Git, thư mục con và kho khác, 9/9 rc=4, API nhận 0 yêu cầu; gốc worktree hợp lệ rc=0."
    },
    {
      "finding_id_truoc": "M07",
      "class_slug": "dem-luot-va-an-toan-api-call",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "6551ae40-review/probes.jsonl, M07_limits: --doan 5000 chữ số rc=2 trước API; SSE lồng 99999 tầng rc=11, biên nhận dut; cả hai không thoát bằng ngoại lệ."
    }
  ]
}
```

KET_LUAN: approve

# PROVIDER-DEEPSEEK-LAUNCHER r1 — launcher nhận diện và ghi đúng danh tính backend DeepSeek, chỉ chạy khi cách ly đạt
packet_id: PROVIDER-DEEPSEEK-LAUNCHER
revision: 1
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required

Trạng thái: `proposed`, CHƯA đóng băng, chưa có lease. Đặc tả không cấp việc (protocol §3.2, §4). Soạn ngày
18-12-2026 (UTC) bằng skill `soan-spec` trong một phiên Claude cloud, qua ba vòng hỏi với chủ kho (Q1–Q10, trả lời
"đồng ý theo khuyến nghị" ở mọi câu; Q10 chọn (a)). Nền đo: `origin/master` `0f784131b` (clone không shallow). Mọi giờ
là UTC ngày 18-12-2026. Đo lại trước mỗi bước công bố (đăng băm, cấp lease, merge) — luật L5.

## 1. `packet_id` · `packet_issue`

- `packet_id`: `PROVIDER-DEEPSEEK-LAUNCHER`
- `packet_issue`: https://github.com/ducthangho/tra-luat/issues/1770

## 2. `nguon_cap_viec`

Chủ kho chỉ đạo trong phiên (18-12-2026 ~09:30Z: "Mở packet thêm provider deepseek vào launcher"), sau bộ đo của
PR #1763 (`ops/eval-mo-hinh/`): DeepSeek V4.1 Flash phát lại 6 packet × 3 lượt, ngang Claude ở vai thi công. Không có
dòng kế hoạch. Đây không phải packet khắc phục.

## 3. Vấn đề (đo 09:5xZ trên nền)

1. **Ghi nhầm danh tính.** `_quyet_dinh_agent` suy provider từ TÊN LỆNH: `claude` ⇒ `anthropic_claude`, có hay không
   khai `--agent claude`. Hàm không đọc `ANTHROPIC_BASE_URL` (đo: chuỗi ấy vắng trong thân hàm; trong cả
   `launcher.py` chỉ có một chỗ, dòng 4909, thuộc phép thử API key Anthropic). Chạy `claude` với
   `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic` thì `run.json` ghi `anthropic_claude` cho một lượt do
   DeepSeek phục vụ — đúng lớp lỗi `ADR-0050` chặn (assurance neo vào họ model thực chạy).
2. **Không khai được DeepSeek.** `--agent deepseek` ⇒ `Chan`: *"chi nhan claude, codex hoac khong"*.
3. **Chạy DeepSeek không cách ly là rò.** Đo trong PR #1763 (đợt 3 lượt, `ket_noi_proxy_loc_dot3.jsonl`): Claude
   Code tự nối máy chủ MCP GitHub khai trong `.mcp.json` của kho (`api.github.com`, `api.githubcopilot.com`) dù có
   `--strict-mcp-config`, 6 lần bị proxy lọc chặn; proxy gốc của container gắn token GitHub thật vào request tới các
   host ấy. Lượt đầu của bộ đo còn để user cách ly đọc được kho chính ~1,5 phút trước khi khoá.

## 4. `review_class`

`sensitive` — đo bằng `_tinh_lop_tu_write_set` của `ops/lease_publish.py` trên write set dưới (09:4xZ).

## 5. `write_set`

```
.claude/dev/launcher.py
.claude/dev/launcher_test.py
.claude/dev/cach_ly.sh
.claude/dev/loc_proxy.py
ops/bien_nhan_v2_test.py
docs/GOI_AGENT_DA_NEN.md
```

Sáu tệp = trần tệp của `ADR-0053`. Ước 380–460 dòng thêm (`git diff --numstat`), trần 450. Vượt thì CẮT mục
`docs/GOI_AGENT_DA_NEN.md` (mục tiêu M6) sang packet sau; không dùng khối `nang_tran`. `ai-dang-giu` trên
`launcher.py`, `lease_publish.py`, `bien_nhan_v2.py` lúc 09:3xZ: `NGƯỜI_GIỮ 0` (chỉ lease hết hạn).

## 6. `ngoai_pham_vi`

- DeepSeek làm executor hay reviewer trong LEASE (`ops/lease_publish.py`), và họ model `deepseek` cho
  `cross_approved` (`ops/bien_nhan_v2.py` `HO_MODEL_*`): đổi quản trị của `ADR-0041`/`ADR-0045`/`ADR-0050`, cần ADR
  riêng — packet sau (chủ kho chọn Q1 (A)).
- Sửa mã cổng `ops/bien_nhan_v2.py`: không cần, vì dòng mới nằm ở `_PROVIDER_NGOAI_CLI` (Q10 (a)).
- CLI `dsh` (DeepSeek Harness): bản xem trước, chưa đo (Q2).
- Cách ly trên Windows/macOS: phép kiểm cần `iptables`, `runuser`, quyền root — nền khác thì launcher CHẶN agent
  `deepseek` (fail-closed), không dựng cách ly tương đương.
- Bộ đo `ops/eval-mo-hinh/` của PR #1763: không chuyển, không sửa; packet chỉ CHÉP hai script sang `.claude/dev/`.

## 7. `muc_tieu`

1. `.claude/dev/launcher.py` —
   a. thêm hàng `("deepseek", "claude_code", "machine")` vào `_PROVIDER_NGOAI_CLI`, sửa chú thích bảng thành "provider
      không nhận diện được bằng tên lệnh"; KHÔNG thêm vào `_TRANSPORT_CONTRACTS` (lý do: `ops/bien_nhan_v2.py:288` đòi
      bộ tên lệnh không rỗng, mà tên `claude` đã thuộc `anthropic_claude`);
   b. thêm `deepseek` vào `AGENT_CHO_PHEP`; ánh xạ agent `deepseek` → provider `deepseek`, surface `claude_code`,
      transport `machine`; DeepSeek CHỈ đến từ lời khai `--agent deepseek`, không bao giờ tự suy;
   c. kiểm host của `ANTHROPIC_BASE_URL` trong MÔI TRƯỜNG MÀ TIẾN TRÌNH CON SẼ NHẬN, hai chiều: agent `claude` (khai
      hoặc suy ra) mà biến được đặt và host khác `api.anthropic.com` ⇒ chặn; agent `deepseek` mà biến vắng hoặc host
      khác `api.deepseek.com` ⇒ chặn. Thông báo chặn nói rõ host đo được và cờ phải khai;
   d. agent `deepseek` chỉ chạy khi phép kiểm cách ly TỪ BÊN TRONG (`cach_ly.sh kiem-trong`, M3) trả `rc=0`; không chạy
      được phép kiểm (nền không phải Linux, thiếu `bash`, rc khác 0) ⇒ chặn.
2. `.claude/dev/launcher_test.py` — các ca của mục 8 kèm đột biến, dùng đồ giả có trạng thái (không cần root,
   `iptables` hay mạng).
3. `.claude/dev/cach_ly.sh` — chép từ PR #1763 (`ops/eval-mo-hinh/code/cach_ly.sh` tại `1b4012932`), đổi đường dẫn
   `loc_proxy.py` sang cùng thư mục, và thêm chế độ `kiem-trong` chạy BÊN TRONG user cách ly: uid ≠ 0; không đọc được
   từng đường dẫn khoá; `HTTPS_PROXY` trỏ cổng proxy lọc; `api.deepseek.com` qua proxy lọc trả 200; `api.github.com`
   qua proxy lọc bị chặn; nối thẳng proxy gốc bị chặn; môi trường không có biến token ngoài giá trị giữ chỗ.
   Danh sách đường dẫn khoá nhận từ biến môi trường, mặc định như bản PR #1763.
4. `.claude/dev/loc_proxy.py` — chép nguyên từ PR #1763 (`ops/eval-mo-hinh/code/loc_proxy.py` tại `1b4012932`).
5. `ops/bien_nhan_v2_test.py` — ca khoá: biên nhận provider `deepseek` (surface `claude_code`, transport `machine`) khai
   `cross_approved` bị cổng TỪ CHỐI, vì họ model của `deepseek` rỗng.
6. `docs/GOI_AGENT_DA_NEN.md` — một mục ngắn: lệnh chạy (`runuser` + `launcher.py run --agent deepseek`), nền được hỗ
   trợ (Linux có root), chính sách dữ liệu (chỉ mã dev-side và văn bản luật đã ban hành; không hồ sơ dự thảo hay tài
   liệu nội bộ — máy chủ DeepSeek ở Trung Quốc), và hiện tượng `.mcp.json` ở mục 3.3.

## 8. `nghiem_thu` (mỗi tiêu chí nêu phép đo làm nó ĐỎ — L3)

Tên ca dùng tiền tố `rds_`; executor đặt tên cụ thể và liệt kê trong biên nhận. Mỗi ca hành vi có ÍT NHẤT một đột
biến trong bảng đột biến của `launcher_test.py` làm ĐÚNG ca ấy đỏ.

| # | mục | tiêu chí | đỏ khi |
|---|---|---|---|
| A1 | 1b | `--agent deepseek` + `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic` + cách ly giả đạt ⇒ lượt chạy; `run.json` ghi provider `deepseek`, surface `claude_code`, transport `machine` | trên NỀN: `Chan` "khong hop le" (đã đo 09:5xZ); đột biến bỏ `deepseek` khỏi `AGENT_CHO_PHEP` |
| A2 | 1c | lệnh `claude`, không `--agent`, host DeepSeek ⇒ chặn, thông báo gợi ý `--agent deepseek` | trên NỀN: được ghi `anthropic_claude` (đã đo); đột biến bỏ chiều kiểm `claude` |
| A3 | 1c | `--agent claude`, host DeepSeek ⇒ chặn | như A2 |
| A4 | 1c | `--agent deepseek`, biến vắng HOẶC host `api.anthropic.com` HOẶC host `api.deepseek.com.evil.example` ⇒ chặn (so host BẰNG NHAU, không `endswith`/chuỗi con — bài học `endswith` ở CLAUDE.md) | đột biến bỏ chiều kiểm `deepseek`; đột biến đổi phép so host thành `in`/`endswith` |
| A5 | 1c | lệnh `claude`, KHÔNG đặt `ANTHROPIC_BASE_URL` ⇒ vẫn `anthropic_claude` như nền (hồi quy) | đột biến chặn mọi lượt `claude` |
| A6 | 1d | `--agent deepseek`, host đúng, `kiem-trong` giả trả `rc=1` ⇒ chặn; giả "không chạy được" (FileNotFoundError/nền không Linux) ⇒ chặn | đột biến bỏ lời gọi probe; đột biến coi lỗi chạy probe là đạt |
| A7 | 1a | `ops/bien_nhan_v2.py` đọc bảng launcher MỚI không lỗi: `bien_nhan_v2_test` delta = 0 so nền (nền đo trên bản sao không lịch sử 09:4xZ: 95/98 ở CẢ nền lẫn bản thêm hàng; đo lại trên checkout đầy đủ) | hàng có sai số cột ⇒ cổng báo lỗi lược đồ |
| A8 | 5 | ca mới trong `bien_nhan_v2_test.py`: biên nhận `deepseek` + `cross_approved` ⇒ bị từ chối | đột biến (trong bảng đột biến của `bien_nhan_v2_test.py`) thêm `"deepseek": "claude"` vào `HO_MODEL_MAC_DINH` làm ca ĐỎ |
| A9 | 3 | `shellcheck .claude/dev/cach_ly.sh` rc=0; `bash cach_ly.sh` không đối số ⇒ rc=2 | thêm một lỗi shellcheck |
| A10 | 3 | phép kiểm thật `kiem-trong` 8/8 dòng `DAT` trên container Linux có root (chạy tay) | khoá `chmod` bị gỡ ⇒ dòng "doc duoc" ĐỎ — xem `chua_do_duoc` |
| A11 | 4 | `python -m ruff check --select F` trên `.claude/dev/loc_proxy.py`: 0 lỗi | thêm một import thừa |
| A12 | 6 | vế dương: mục tài liệu có cụm `--agent deepseek`, `cach_ly.sh kiem-trong` và câu chính sách dữ liệu; đo trên văn bản đã nối dòng trong phạm vi mục (L6 b). Vế âm: không áp dụng — mục MỚI, nền không có nội dung cũ để đòi vắng | xoá câu chính sách ⇒ ĐỎ |

Bất biến (xanh sẵn trên nền; răng đến từ đột biến của chính chúng): `launcher_test.py` N/N trên Linux và trên máy
Windows của chủ kho (`windows: required`, `ADR-0060` M3; trên Windows các ca cách ly phải là CHẶN fail-closed, không
BỎ QUA); `python .claude/dev/packet_loop.py doctrine-scan --root .` rc=0; `python .claude/dev/ci_dang_ky_test.py` theo
lệnh CI hiện hành; ruff F delta 0 trên `launcher.py`; kích thước ≤ 6 tệp và ≤ 450 dòng thêm.

Chạy thử trên nền trước khi đóng băng: A1–A3 ra đúng màu "chưa làm" (đo trực tiếp `_quyet_dinh_agent`, 09:5xZ); A7
nền 95/98 trên bản sao không lịch sử; các ca `rds_` chưa tồn tại (0 kết quả `rg -n "rds_" .claude/dev/launcher_test.py`).

## 9. `luat_dung`

- Điều kiện dừng của `docs/PROTOCOL_DA_PHIEN.md` §12 và trần dừng sớm của `ADR-0069` (dòng khai ở đầu tệp).
- Trần lời gọi Codex theo bảng của `ADR-0055` (dòng khai ở đầu tệp).
- Trần kích thước `ADR-0053`: vượt ⇒ cắt M6; cắt xong vẫn vượt ⇒ **E2** (chạm trần cứng) — mang theo số đo
  `git diff --numstat` và danh sách mục đã cắt.
- Codex không dùng được lúc review (credential chết, hết quota) ⇒ **E2** — mang theo đầu ra `launcher.py doctor`.
- Bằng chứng cho thấy thiết kế Q2 (a) hoặc Q10 (a) không đạt mục tiêu (vd. cổng biên nhận không đọc được hàng mới
  trên checkout đầy đủ) ⇒ **E3** — mang theo phép đo.

## 10. `pham_vi_e`

- **Chạm E5**: thêm `deepseek` vào `_PROVIDER_NGOAI_CLI` khiến `ops/bien_nhan_v2.py` (đọc bảng này) nhận `deepseek`
  vào `PROVIDER_CHO_PHEP` — sửa một danh sách cho phép tương đương của cổng (`ADR-0067`: không rõ thì coi là thuộc).
  Đặc tả này vì vậy chờ CHỦ KHO duyệt băm, không tự đóng băng sau review.
- Không chạm E4: không có thao tác ra ngoài kho; packet không gọi API DeepSeek.

## 11. `hinh_dang_ke_thua`

`khong_ap_dung` — không phải packet khắc phục.

## 12. `chua_do_duoc`

- A10: phép kiểm cách ly thật cần container Linux có root; CI không có. Ai đo: phiên thi công, trên container của
  phiên, trước khi xin review; bằng chứng: đầu ra 8 dòng `DAT` + `rc=0` dán vào biên nhận. Chưa chạy KHÔNG phải đạt.
- A7 trên checkout đầy đủ (có lịch sử git): lần đo 09:4xZ chạy trên bản sao `git archive` không lịch sử, nên 3 ca đỏ
  sẵn ở cả hai vế; delta 0 là kết luận của bản sao ấy, chưa phải của checkout thật.
- Vì sao Claude Code nối MCP của `.mcp.json` dù có `--strict-mcp-config`: chỉ quan sát qua nhật ký proxy, chưa đo cơ
  chế. Packet không sửa hành vi ấy; nó chỉ bảo đảm proxy lọc chặn.
- Hành vi trên Windows của `cach_ly.sh` (không có `runuser`/`iptables`): kỳ vọng launcher chặn fail-closed; đo ở lượt
  Windows bắt buộc.

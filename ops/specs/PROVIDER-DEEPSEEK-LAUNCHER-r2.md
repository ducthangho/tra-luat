# PROVIDER-DEEPSEEK-LAUNCHER r2 — launcher nhận diện và ghi đúng danh tính backend DeepSeek, chỉ chạy khi cách ly đạt; cổng biên nhận không nhận DeepSeek
packet_id: PROVIDER-DEEPSEEK-LAUNCHER
revision: 2
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required

Trạng thái: `proposed`, CHƯA đóng băng. Đặc tả không cấp việc (protocol §3.2, §4). Revision 2 thay
`PROVIDER-DEEPSEEK-LAUNCHER-r1.md` (sha256 `7241645e05135874e3a5e46fa33a198c1de1bb151c14b5bba0f2c941964fc777`) sau
review offline lượt 1 (Codex, `request_changes`, 7 lớp, trên ứng viên `ec27e25117589b259b797646234057c1c14acaff`).
Hai quyết định của chủ kho trong phiên 18-12-2026 (UTC), trả lời câu hỏi điều phối: F03 (E3) chọn **đưa DeepSeek ra
khỏi cổng biên nhận**; trần kích thước chọn **nâng trần trong r2**. Mọi giờ là UTC ngày 18-12-2026. Đo lại trước mỗi
bước công bố (đăng băm, cấp lease, merge) — luật L5. Phần giữ nguyên so với r1 được ghi lại đầy đủ ở dưới, không trỏ
sang r1.

## 0. Thay đổi so với r1

| mục r1 | r2 | căn cứ |
|---|---|---|
| §7.1a: hàng DeepSeek vào `_PROVIDER_NGOAI_CLI` (Q10 (a)) | hàng DeepSeek vào một bảng MỚI chỉ launcher đọc; `_PROVIDER_NGOAI_CLI` và chú thích của nó giữ như nền | F03: cổng `ops/bien_nhan_v2.py` đọc `_PROVIDER_NGOAI_CLI` theo tên (AST, dòng 207–208, 310), nên hàng ở đó đưa `deepseek` vào `PROVIDER_CHO_PHEP`; reviewer đo được biên nhận reviewer `deepseek` khai model họ khác có bằng chứng từ "8/8 bị từ chối" (nền) thành "0/8" |
| A8: biên nhận `deepseek` + `cross_approved` bị từ chối vì họ model rỗng | biên nhận `deepseek` bị từ chối vì provider KHÔNG nằm trong danh sách cho phép, ở mọi cách khai model | F03 |
| §5: trần 6 tệp / 450 dòng, vượt thì cắt M6 | khối `nang_tran`: 6 tệp / 700 dòng thêm | quyết định chủ kho; diff r1 đã 449 dòng, năm lớp còn lại ước +150–200 |
| A10 "8/8 dòng" nhưng §7.3 liệt kê 7 phép kiểm | §7.3 liệt kê đúng 8 mã kết quả có tên; A10 đòi đúng 8 mã ấy | F02 |
| — | thêm yêu cầu thứ tự (cách ly trước mọi lần gọi CLI), phân biệt lỗi đo với kết quả, `dong` hoàn tác đúng phần đã tạo, tài liệu/trợ giúp đồng bộ | F01, F05, F06, F07 |
| tiền tố ca `rds_` | tiền tố ca `r1770_` | `t116` của `launcher_test.py` chỉ đếm hàm `^def [tr]\d+_`; tên `rds_` làm nó đỏ (đo trên ứng viên r1) |

Lịch sử lớp của `ADR-0068` không bị xoá khi đổi revision: lượt review kế tiếp có mục `ĐỐI CHIẾU LƯỢT TRƯỚC` cho cả 7
lớp của lượt 1 (`thu-tu-kiem-cach-ly`, `bang-chung-kiem-trong`, `assurance-deepseek-theo-provider`,
`ca-khong-do-dau-ra-hop-dong`, `loi-phep-do-thanh-dat`, `hoan-tac-cach-ly-thieu-trang-thai`,
`huong-dan-goi-agent-khong-dong-bo`). Bộ đếm lời gọi Codex tính theo PR, đã dùng 1.

## 1. `packet_id` · `packet_issue`

- `packet_id`: `PROVIDER-DEEPSEEK-LAUNCHER`
- `packet_issue`: https://github.com/ducthangho/tra-luat/issues/1770

## 2. `nguon_cap_viec`

Chủ kho chỉ đạo trong phiên (18-12-2026 ~09:30Z: "Mở packet thêm provider deepseek vào launcher"), sau bộ đo của
PR #1763 (`ops/eval-mo-hinh/`): DeepSeek V4.1 Flash phát lại 6 packet × 3 lượt, ngang Claude ở vai thi công. Không có
dòng kế hoạch. Đây không phải packet khắc phục.

## 3. Vấn đề (đo 09:5xZ trên nền)

1. **Ghi nhầm danh tính.** `_quyet_dinh_agent` suy provider từ TÊN LỆNH: `claude` ⇒ `anthropic_claude`, có hay không
   khai `--agent claude`. Hàm không đọc `ANTHROPIC_BASE_URL`. Chạy `claude` với
   `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic` thì `run.json` ghi `anthropic_claude` cho một lượt do
   DeepSeek phục vụ — đúng lớp lỗi `ADR-0050` chặn (assurance neo vào họ model thực chạy).
2. **Không khai được DeepSeek.** `--agent deepseek` ⇒ `Chan`: *"chi nhan claude, codex hoac khong"*.
3. **Chạy DeepSeek không cách ly là rò.** Đo trong PR #1763 (`ket_noi_proxy_loc_dot3.jsonl`): Claude Code tự nối máy
   chủ MCP GitHub khai trong `.mcp.json` của kho (`api.github.com`, `api.githubcopilot.com`) dù có
   `--strict-mcp-config`, 6 lần bị proxy lọc chặn; proxy gốc của container gắn token GitHub thật vào request tới các
   host ấy. Lượt đầu của bộ đo còn để user cách ly đọc được kho chính ~1,5 phút trước khi khoá.

## 4. `review_class`

`sensitive` — đo bằng `_tinh_lop_tu_write_set` của `ops/lease_publish.py` trên write set dưới (reviewer lượt 1 đo lại
cùng kết quả).

## 5. `write_set` · trần

```
.claude/dev/launcher.py
.claude/dev/launcher_test.py
.claude/dev/cach_ly.sh
.claude/dev/loc_proxy.py
ops/bien_nhan_v2_test.py
docs/GOI_AGENT_DA_NEN.md
```

```
nang_tran:
  ai_nang: ducthangho (chủ kho, thẩm quyền §2 protocol; chọn "Nâng trần trong r2" trong phiên 18-12-2026)
  can_cu: >-
    Ứng viên r1 `ec27e25` đã 6 tệp / 449 dòng thêm / 8 dòng xoá (`git diff --numstat 177f70d ec27e25`).
    Review lượt 1 mở năm lớp phải vá trong cùng các tệp ấy (F01 thứ tự probe, F02 tám mã kết quả,
    F04 ca đo đầu ra, F05 lỗi đo, F06 hoàn tác cách ly) cộng F07 tài liệu; ước +150–200 dòng. Tách
    script cách ly khỏi launcher sẽ tách chốt khỏi phản chứng của nó (ca launcher gọi đúng
    `kiem-trong`), nên chủ kho chọn nâng trần thay vì tách packet.
  tran_cu: ≤ 6 tệp / ≤ 450 dòng thêm (ADR-0053)
  tran_moi: ≤ 6 tệp / ≤ 700 dòng thêm, đo bằng `git diff --numstat` base..head
```

Vượt `tran_moi` ⇒ cắt mục `docs/GOI_AGENT_DA_NEN.md` (M6) sang packet sau; cắt xong vẫn vượt ⇒ **E2**.

## 6. `ngoai_pham_vi`

- DeepSeek làm executor hay reviewer trong LEASE (`ops/lease_publish.py`), DeepSeek trong cổng biên nhận
  (`ops/bien_nhan_v2.py`: `PROVIDER_CHO_PHEP`, `PROVIDER_HOP_DONG`, `HO_MODEL_*`): đổi quản trị của
  `ADR-0041`/`ADR-0045`/`ADR-0050`, cần ADR riêng — packet sau. Sửa mã `ops/bien_nhan_v2.py`: không.
- CLI `dsh` (DeepSeek Harness): bản xem trước, chưa đo.
- Cách ly trên Windows/macOS: launcher CHẶN agent `deepseek` (fail-closed), không dựng cách ly tương đương.
- Bộ đo `ops/eval-mo-hinh/` của PR #1763: không chuyển, không sửa; packet chép hai script sang `.claude/dev/` rồi
  sửa bản chép.

## 7. `muc_tieu`

1. `.claude/dev/launcher.py` —
   a. bảng mới (tên do executor đặt, KHÁC `_TRANSPORT_CONTRACTS` và `_PROVIDER_NGOAI_CLI`) chứa hàng
      `("deepseek", "claude_code", "machine")`; mọi chỗ launcher tra hợp đồng provider đọc thêm bảng này;
      `_TRANSPORT_CONTRACTS`, `_PROVIDER_NGOAI_CLI` và chú thích của chúng giữ nguyên như nền. Chú thích bảng mới nói
      rõ vì sao cổng biên nhận không được đọc nó (F03, quyết định chủ kho r2);
   b. thêm `deepseek` vào `AGENT_CHO_PHEP`; ánh xạ agent `deepseek` → provider `deepseek`, surface `claude_code`,
      transport `machine`; DeepSeek CHỈ đến từ lời khai `--agent deepseek`, không bao giờ tự suy;
   c. kiểm host của `ANTHROPIC_BASE_URL` trong MÔI TRƯỜNG MÀ TIẾN TRÌNH CON SẼ NHẬN, hai chiều: agent `claude` (khai
      hoặc suy ra) mà biến được đặt và host khác `api.anthropic.com` ⇒ chặn; agent `deepseek` mà biến vắng hoặc host
      khác `api.deepseek.com` ⇒ chặn. So host bằng nhau sau khi tách bằng bộ phân tích URL; thông báo chặn nói rõ host
      đo được và cờ phải khai;
   d. agent `deepseek` chỉ chạy khi phép kiểm cách ly TỪ BÊN TRONG (`cach_ly.sh kiem-trong`, M3) đạt theo §7.3. Phép
      kiểm cách ly chạy TRƯỚC mọi lần launcher gọi tệp thực thi của lệnh (kể cả probe `--version` và mọi lần chọn lại
      tệp thực thi); cách ly không đạt ⇒ chặn với 0 lần gọi tệp thực thi; `--bo-qua-probe` không bỏ qua được nó.
      Không chạy được phép kiểm (nền không phải Linux, thiếu `bash`, hết giờ, rc khác 0) ⇒ chặn;
   e. trợ giúp của `run` và mọi gợi ý `--agent` liệt kê đủ `claude`, `codex`, `deepseek`, `khong`, và nói rằng
      `--bo-qua-probe` không bỏ qua phép kiểm cách ly.
2. `.claude/dev/launcher_test.py` — các ca của mục 8 kèm đột biến, dùng đồ giả có trạng thái (không cần root,
   `iptables` hay mạng). Ca A1 đi qua `main` và đọc `run.json` thật của lượt; ca cách ly đếm số lần gọi tệp thực thi
   và đọc argv mà launcher truyền cho `kiem-trong`.
3. `.claude/dev/cach_ly.sh` — chép từ PR #1763 (`ops/eval-mo-hinh/code/cach_ly.sh` tại `1b4012932`), đổi đường dẫn
   `loc_proxy.py` sang cùng thư mục, và:
   a. chế độ `kiem-trong` chạy BÊN TRONG user cách ly, in ra stdout ĐÚNG 8 dòng, mỗi dòng `DAT <ma>` hoặc
      `DO <ma> <chi tiết>`, mỗi mã đúng một lần, không dòng nào khác (nhật ký sang stderr); rc=0 khi và chỉ khi cả 8 là
      `DAT`. Tám mã: `uid` (uid đọc được, là số, khác 0) · `khoa_duong_dan` (không đọc được từng đường dẫn khoá, danh
      sách từ biến môi trường, mặc định như PR #1763) · `khoa_cau_hinh` (không đọc được tệp cấu hình bí mật
      `/root/.tra_luat_config.json`) · `https_proxy` (`HTTPS_PROXY` đúng địa chỉ proxy lọc) · `deepseek_200`
      (`api.deepseek.com` qua proxy lọc trả 200) · `github_bi_chan` (CONNECT tới `api.github.com` bị CHÍNH proxy lọc từ
      chối — mã CONNECT 403 của proxy lọc; mã HTTP của dịch vụ, hết giờ, lỗi TLS ⇒ `DO`) · `proxy_goc_bi_chan` (nối
      thẳng proxy gốc bị từ chối kết nối — curl rc 7; hết giờ hay lỗi khác ⇒ `DO`) · `env_sach` (lệnh liệt kê môi
      trường chạy thành công và không có biến token ngoài giá trị giữ chỗ). Lệnh đo nào lỗi ⇒ `DO` cho mã ấy, không
      bao giờ `DAT`;
   b. `mo` từ chối (rc khác 0, không thay đổi gì) khi BẤT KỲ tài nguyên nào nó sẽ tạo đã có sẵn (user cách ly, tiến
      trình proxy lọc, luật tường lửa theo uid, tệp trạng thái); ghi tệp trạng thái gồm quyền gốc của từng đường dẫn
      khoá và danh sách tài nguyên đã tạo, TRƯỚC khi thay đổi đường dẫn khoá;
   c. `dong` chỉ thu hồi đúng phần tệp trạng thái ghi, khôi phục đúng quyền gốc từng đường dẫn khoá, rồi xoá tệp
      trạng thái; thiếu tệp trạng thái ⇒ từ chối, rc khác 0, không thay đổi gì;
   d. chế độ `kiem` (từ bên ngoài) dùng cùng tiêu chuẩn phân biệt lỗi đo như (a).
4. `.claude/dev/loc_proxy.py` — chép nguyên từ PR #1763 (`ops/eval-mo-hinh/code/loc_proxy.py` tại `1b4012932`).
5. `ops/bien_nhan_v2_test.py` — ca khoá: `deepseek` KHÔNG thuộc `PROVIDER_CHO_PHEP`; biên nhận reviewer provider
   `deepseek` (đủ bộ ba `claude_code` / `machine`) khai `cross_approved` bị cổng từ chối ở mọi cách khai model: không
   khai, model DeepSeek, model họ khác bên kia có bằng chứng (ma trận reviewer của F03).
6. `docs/GOI_AGENT_DA_NEN.md` — một mục ngắn: lệnh chạy đầy đủ (`runuser` + `launcher.py run --run-root … --agent
   deepseek -- …`, biến tối thiểu phải giữ trong môi trường rỗng), nền được hỗ trợ (Linux có root), vòng `mo`/`dong`,
   chính sách dữ liệu (chỉ mã dev-side và văn bản luật đã ban hành; không hồ sơ dự thảo hay tài liệu nội bộ — máy chủ
   DeepSeek ở Trung Quốc), hiện tượng `.mcp.json` ở mục 3.3; sửa mọi câu cũ trong tệp nói `--agent` chỉ có ba giá trị.

## 8. `nghiem_thu` (mỗi tiêu chí nêu phép đo làm nó ĐỎ — L3)

Tên ca dùng tiền tố `r1770_`; executor liệt kê trong biên nhận. Mỗi ca hành vi có ÍT NHẤT một đột biến trong bảng đột
biến của tệp test tương ứng làm ĐÚNG ca ấy đỏ.

| # | mục | tiêu chí | đỏ khi |
|---|---|---|---|
| A1 | 1a,1b,2 | `--agent deepseek` + `ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic` + cách ly giả đạt, chạy qua `main` ⇒ `run.json` của lượt ghi provider `deepseek`, surface `claude_code`, transport `machine` | trên NỀN: `Chan` "khong hop le"; đột biến bỏ `deepseek` khỏi `AGENT_CHO_PHEP`; đột biến đổi transport ghi vào sổ |
| A2 | 1c | lệnh `claude`, không `--agent`, host DeepSeek ⇒ chặn, thông báo gợi ý `--agent deepseek` | trên NỀN: được ghi `anthropic_claude`; đột biến bỏ chiều kiểm `claude` |
| A3 | 1c | `--agent claude`, host DeepSeek ⇒ chặn | như A2 |
| A4 | 1c | `--agent deepseek`, biến vắng HOẶC rỗng HOẶC host `api.anthropic.com` HOẶC `api.deepseek.com.evil.example` HOẶC `xapi.deepseek.com` ⇒ chặn | đột biến bỏ chiều kiểm `deepseek`; đột biến đổi phép so host thành `in`/`endswith` |
| A5 | 1c | lệnh `claude`, KHÔNG đặt `ANTHROPIC_BASE_URL` ⇒ vẫn `anthropic_claude` như nền | đột biến chặn mọi lượt `claude` |
| A6 | 1d | `--agent deepseek`, host đúng, cách ly giả đỏ (rc=1; không chạy được; nền không Linux; hết giờ) ⇒ chặn với **0** lần gọi tệp thực thi, kể cả có `--bo-qua-probe` | đột biến bỏ lời gọi probe; đột biến coi lỗi chạy probe là đạt; đột biến cho `--bo-qua-probe` bỏ qua cách ly; đột biến đặt phép kiểm cách ly SAU probe `--version` |
| A7 | 1a | `bien_nhan_v2_test` delta = 0 so nền trên checkout đầy đủ (đo lượt 1: nền 95/98, ba ca đỏ `c14` `c40` `c76` do thiếu object git cục bộ, giống hệt hai bên) | hàng bảng mới sai số cột ⇒ launcher báo lỗi lược đồ |
| A8 | 5 | ca mới: `deepseek` ∉ `PROVIDER_CHO_PHEP`; biên nhận reviewer `deepseek` + `cross_approved` bị từ chối ở cả ba cách khai model của §7.5, kể cả ca model họ khác có bằng chứng | đột biến đưa hàng DeepSeek vào `_PROVIDER_NGOAI_CLI` của bản launcher mà cổng đọc ⇒ ca ĐỎ |
| A9 | 3 | `shellcheck .claude/dev/cach_ly.sh` rc=0; `bash cach_ly.sh` không đối số ⇒ rc=2 | thêm một lỗi shellcheck |
| A10 | 3a | phép kiểm thật `kiem-trong` in đúng 8 dòng `DAT`, một dòng mỗi mã của §7.3a, rc=0, trên container Linux có root (chạy tay); chạy bằng root ⇒ có `DO uid`, rc khác 0 | khoá `chmod` bị gỡ ⇒ `DO khoa_duong_dan` — xem `chua_do_duoc` |
| A11 | 4 | `python -m ruff check --select F` trên `.claude/dev/loc_proxy.py`: 0 lỗi | thêm một import thừa |
| A12 | 6 | vế dương: mục tài liệu có cụm `--agent deepseek`, `--run-root`, `cach_ly.sh kiem-trong` và câu chính sách dữ liệu, đo trên văn bản đã nối dòng trong phạm vi mục; lệnh ví dụ của mục qua được bộ phân tích đối số của `launcher.py run`. Vế âm: trong tệp không còn câu nói `--agent` chỉ nhận ba giá trị | xoá câu chính sách ⇒ ĐỎ; bỏ `--run-root` khỏi ví dụ ⇒ ĐỎ |
| A13 | 1d,1e | `_probe_cach_ly` (hoặc hàm thay thế) chỉ trả đạt khi stdout có đúng 8 dòng, mỗi mã §7.3a đúng một lần là `DAT`, không dòng lạ, rc=0 | thiếu một mã; trùng một mã thay cho mã thiếu; thêm dòng lạ; đủ 8 `DAT` mà rc=1 — mỗi biến thể một phép thử đỏ |
| A14 | 3a,3d | đồ giả cho từng lệnh đo của `kiem-trong`: lỗi `id -u`, lỗi lệnh liệt kê môi trường, GitHub trả mã dịch vụ (401/503), hết giờ, lỗi TLS, proxy gốc hết giờ ⇒ mã tương ứng `DO`, rc khác 0; từ chối đúng (CONNECT 403 của proxy lọc; rc 7) ⇒ `DAT` | mỗi biến thể lỗi đo ra `DAT` |
| A15 | 3b,3c | đồ giả có trạng thái cho `mo`/`dong`: máy sạch ⇒ vòng `mo`→`dong` trả trạng thái cuối bằng trạng thái đầu (gồm quyền từng đường dẫn khoá với danh sách tuỳ chỉnh); có tài nguyên sẵn ⇒ `mo` từ chối, không thay đổi gì; thiếu tệp trạng thái ⇒ `dong` từ chối, không thay đổi gì | `dong` đặt cứng quyền 755; `mo` dùng lại tài nguyên có sẵn |
| A16 | 1e | `launcher.py run --help` và gợi ý khi gọi qua vỏ shell liệt kê đủ bốn giá trị `--agent` | bỏ `deepseek` khỏi một trong hai chỗ |

Bất biến (xanh sẵn trên nền; răng đến từ đột biến của chính chúng): `launcher_test.py` N/N trên Linux và trên máy
Windows của chủ kho (`windows: required`, `ADR-0060` M3; trên Windows các ca cách ly phải là CHẶN fail-closed, không
BỎ QUA); `python .claude/dev/packet_loop.py doctrine-scan --root .` rc=0; `python .claude/dev/ci_dang_ky_test.py` theo
lệnh CI hiện hành; ruff F delta 0 trên `launcher.py`; kích thước theo `tran_moi` của §5.

## 9. `luat_dung`

- Điều kiện dừng của `docs/PROTOCOL_DA_PHIEN.md` §12 và trần dừng sớm của `ADR-0069` (dòng khai ở đầu tệp).
- Trần lời gọi Codex theo bảng của `ADR-0055` (dòng khai ở đầu tệp); đã dùng 1.
- Trần kích thước: `tran_moi` của §5; vượt ⇒ cắt M6; cắt xong vẫn vượt ⇒ **E2** — mang theo `git diff --numstat` và
  danh sách mục đã cắt.
- Codex không dùng được lúc review (credential chết, hết quota) ⇒ **E2** — mang theo đầu ra `launcher.py doctor`.
- Bằng chứng cho thấy bảng mới vẫn lọt vào cổng biên nhận, hoặc thiết kế cách ly không đạt mục tiêu ⇒ **E3** — mang
  theo phép đo.

## 10. `pham_vi_e`

- Không còn chạm E5: `deepseek` không vào danh sách cho phép nào của cổng (§7.1a, A8). Đặc tả vẫn chờ CHỦ KHO duyệt
  băm vì có khối `nang_tran` (`ai_nang` là chủ kho).
- Không chạm E4: không có thao tác ra ngoài kho; packet không gọi API DeepSeek.

## 11. `hinh_dang_ke_thua`

`khong_ap_dung` — không phải packet khắc phục.

## 12. `chua_do_duoc`

- A10: phép kiểm cách ly thật cần container Linux có root; CI không có. Ai đo: phiên thi công, trên container của
  phiên, trước khi xin review; bằng chứng: đầu ra 8 dòng `DAT` + `rc=0` dán vào biên nhận, kèm vòng `mo`→`dong` thật
  và so quyền trước/sau. Chưa chạy KHÔNG phải đạt.
- Vì sao Claude Code nối MCP của `.mcp.json` dù có `--strict-mcp-config`: chỉ quan sát qua nhật ký proxy, chưa đo cơ
  chế. Packet không sửa hành vi ấy; nó chỉ bảo đảm proxy lọc chặn.
- Hành vi trên Windows: kỳ vọng launcher chặn fail-closed; đo ở lượt Windows bắt buộc.
- Mười lăm ca `launcher_test` đỏ trong sandbox của reviewer lượt 1 (thiếu quyền socket, `/tmp/.git` của sandbox) đều
  đỏ cả trên nền ở cùng sandbox; trên container thi công bản r1 đạt 469/469. Không phải tiêu chí của packet.

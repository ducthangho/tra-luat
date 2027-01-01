# REVIEW MÃ lượt 5 (HẸP: ghép với wp2192) của packet wp2250 (Issue #2250), chỉ đọc

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

## Định danh
- Kho `ducthangho/tra-luat`, workspace này, nhánh `agent/wp2250-r1-g1-google_antigravity`, HEAD = 28ea453a0d97623a89c832efba3ff467c93ccd8a (commit
  do executor Agy tạo trên ASUS ở Bước 0 của đặc tả r3). Cha = base của lease `348a37d0b7e7f96db4254baa15b71e022d976170`.
- Đặc tả: `ops/specs/wp2250.md` r3 ở nhánh `ops/wp2250-spec-r1` commit `44302cd`, sha256 `8379f0cf…0420` (bản sao ở `/tmp/claude-0/s/434947052215/scratchpad/rv5-ho-so/wp2250.md`).
- Bản vá đã được bạn (Codex) approve ở review mã lượt 4 trên r4 `86267af` (base `af10b8c`), patch-id
  `dc15fbc800c054c9f567f5b445fc5419f1cf5f96`. Hồ sơ lượt 1–4: `/tmp/wp2250-m1 … /tmp/wp2250-m4`.
- Lời gọi Codex thứ năm của wp2250, chủ kho duyệt 01-01-2027 với phạm vi HẸP dưới đây (Issue #2250, khối thí điểm comment 8274311943).

## Phạm vi — chỉ một câu hỏi
Giữa base review (`af10b8c`) và base lease (`348a37d`), master nhận PR #2253 của `wp2192` (`4a92bff`): đổi `_dong_chu_kho`,
`_doc_mien_cong`, hai cờ `--chu-kho-comment` nay lặp được (`action="append"`), `_legacy_main`, `case_cham2181_khoa`, thêm 10 ca `wp2192_*`
và 8 đột biến `m2192_*` trong `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py`; và PR #2237 của `wp2175` (chỉ `launcher.py`,
`launcher_test.py`). **Bản vá K2 ghép với thay đổi ấy có sinh lỗi không?**
- Xác minh HEAD đúng là bản vá đã review áp lên `348a37d`: `git diff 348a37d HEAD | git patch-id --stable` = `dc15fbc8…`, và
  `git diff 86267af HEAD -- .claude/dev/` chỉ chứa đúng thay đổi của PR #2253/#2237 (đối chiếu với `git diff af10b8c 348a37d`).
- Điểm tương tác cần xét: `_kiem_ci` (nơi K2 được gọi) với cách `--chu-kho-comment` giờ là danh sách; các fixture `_k2g_chay`/`_c1106`
  của ca `k2g2156_*`/`k2g2210_*` khi parser đổi; bảng `MUTANTS`/`CASES` (trùng khoá, mỏ neo một lần); `_legacy_main` và `BAM`.
- Không review lại luật K2 hay phần đã xét ở lượt 1–4.

## Tiêu chí mức (chủ kho duyệt)
P1: mã HEAD cho qua sai trên đầu vào hợp lệ. P2: mã HEAD chặn oan hoặc trả sai trên đầu vào hợp lệ bạn dựng và chạy được, hoặc một ca báo
xanh khi chính mã HEAD hỏng. P3: đột biến sống mà mã HEAD vẫn đúng (chuyển vào #2201). Bảy P3 của lượt 3–4 (F14, F18–F23): ghi CHƯA VÁ, P3,
giữ class_slug, không đo lại.

## Đo
- `python3 /tmp/claude-0/s/434947052215/scratchpad/sp2232/ops/specs/wp2250/tt_manh.py k2g2156_ k2g2210_ wp2192_ < /dev/null` — phiên điều phối đo: ``2027-01-01T09:12:45Z`: `TT_MANH: rc=0 ca=47 dot_bien=105 luot=105``. Đo lại.
- Ruff delta HEAD so base lease = 0 (`python3 -m ruff check --select F --output-format concise` hai tệp).
- Phản chứng dựng trên bản sao tạm; không sửa checkout này. Miễn: CI Windows, đo Windows, full mutant audit, full selftest.

## Đầu ra
Báo cáo tiếng Việt: ĐỊNH DANH ĐÃ KIỂM · ĐỐI CHIẾU LƯỢT TRƯỚC · FINDINGS · BẢNG LỚP · TỰ ĐO · VERDICT. Verdict máy đọc
`/tmp/wp2250-m5/ma-5.json` (packet_id wp2250, loai ma, luot 5, doi_tuong = HEAD, finding mới từ F24), kiểm bằng
`python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2250-m5/ma-5.json --truoc /tmp/wp2250-m4/ma-4.json`.
Dòng cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.

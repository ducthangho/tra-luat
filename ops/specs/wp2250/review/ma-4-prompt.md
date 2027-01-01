# REVIEW MÃ lượt 4 (HẸP) của packet wp2250 (Issue #2250), chỉ đọc

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

## Định danh
- Kho `ducthangho/tra-luat`, workspace này, nhánh cục bộ `m1-k2-base-b`, HEAD = 86267affe370a9469a57d8204a7d7e24e35cc6cb (r4).
  Cha là r3 `4648541b219d23489a32a2cb1d2ee0adbf58b51a`; base = `af10b8cc5de743a3cf2b470a6de3b00ddf4a711d`.
- patch-id ổn định của `git diff af10b8c HEAD`: dc15fbc800c054c9f567f5b445fc5419f1cf5f96.
- Lời gọi Codex thứ tư của wp2250, chủ kho duyệt 01-01-2027 với phạm vi HẸP dưới đây. Packet thí điểm theo Issue #2250 comment 8274311943.

## Phạm vi — chỉ hai câu hỏi
1. **F17 (lượt 3, P2, `k2-phan-cach-revision-duong-dan`) đã vá thật chưa?** Diff r3 → r4: `git diff 4648541 HEAD` (+24/−12). Chạy lại
   phản chứng của chính bạn ở `/tmp/wp2250-m3/` (`f17.py`, `ranges/`, `range_check.log`) trên HEAD mới, cả vị trí P lẫn Q, cả ba
   trạng thái trong bảng của bạn (M = B; M con B giữ wf; M con B đổi wf).
2. **Diff r3 → r4 có sinh lỗi mới không?** Chỉ xét dòng mã và ca trong diff ấy cùng điểm tương tác trực tiếp của chúng (lời gọi `tap`,
   mỏ neo các đột biến `tap("Q", …)` đã sửa, kỳ vọng argv). Không review lại phần đã xét ở lượt 1–3.

## Tiêu chí mức (chủ kho duyệt, giữ từ lượt 3)
- P1: mã HEAD cho qua sai trên đầu vào hợp lệ. P2: mã HEAD chặn oan hoặc trả sai `KHÔNG ĐO ĐƯỢC` trên đầu vào hợp lệ bạn dựng và chạy
  được, hoặc một ca báo xanh khi chính mã HEAD hỏng. P3: đột biến sống mà mã HEAD vẫn đúng (chuyển vào #2201).
- ĐỐI CHIẾU LƯỢT TRƯỚC: xếp F17 theo bốn nhãn kèm bằng chứng tự đo. Bảy P3 của lượt 3 (F14, F18–F23) không thuộc phạm vi vá của r4:
  ghi chúng là CHƯA VÁ, mức P3, giữ nguyên class_slug, không cần đo lại.

## Đo
- Bộ tập trung: `python3 /tmp/claude-0/s/434947052215/scratchpad/rvm1-tt_manh.py k2g2156_ k2g2210_ < /dev/null`
  Phiên điều phối đo `2027-01-01T06:24:59Z`: `TT_MANH: rc=0 ca=37 dot_bien=97 luot=97`. Đo lại, đừng nhận lời.
- Ruff delta so base = 0: `python3 -m ruff check --select F --output-format concise .claude/dev/packet_loop{,_test}.py` trên HEAD và base.
- Phản chứng dựng trên bản sao tạm. Không sửa checkout này. Miễn: CI Windows, đo trên Windows, full mutant audit, full selftest.

## Đầu ra
Báo cáo tiếng Việt: ĐỊNH DANH ĐÃ KIỂM · ĐỐI CHIẾU LƯỢT TRƯỚC · FINDINGS · BẢNG LỚP · TỰ ĐO · VERDICT. Ghi verdict máy đọc ra
`/tmp/wp2250-m4/ma-4.json` (packet_id wp2250, loai ma, luot 4, doi_tuong = HEAD 86267affe370a9469a57d8204a7d7e24e35cc6cb, finding mới
từ F24), kiểm bằng `python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2250-m4/ma-4.json --truoc /tmp/wp2250-m3/ma-3.json`.
Dòng cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.

# Giao việc executor — packet `dot-a-rang` r2 g2 (#1569)

Bạn là EXECUTOR DUY NHẤT của packet `dot-a-rang`, revision 2, generation 2, Issue
https://github.com/ducthangho/tra-luat/issues/1569. Reviewer là Claude, chỉ đọc, do phiên điều phối gọi sau khi bạn bàn giao.
Bạn KHÔNG tự review, KHÔNG push, KHÔNG mở PR, KHÔNG merge, KHÔNG gọi workflow GitHub.

**Quy ước đường dẫn:** trong tệp này `ra/` nghĩa là
`/tmp/claude-0/-home-user-tra-luat/cb39e949-45ab-5475-a00b-c971889891ff/scratchpad/r1569/exec1/ra/` và `tl-r1/` nghĩa là
`/tmp/claude-0/-home-user-tra-luat/cb39e949-45ab-5475-a00b-c971889891ff/scratchpad/r1569/exec1/tl-r1/` (đọc được, không cần ghi).
`repo/` là thư mục làm việc hiện tại.

## Nguồn có thẩm quyền

- Đặc tả đóng băng: `ra/spec/dot-a-rang-r2.md` (sha256 `6a91b6c29cf42599626cae72dcbb20c973df5546ce5e60890d62a9957518a719`; cùng
  bytes với `ops/specs/dot-a-rang-r2.md` tại commit `a1738521ede9591fc01021d64d4e76723249c0b9` trên nhánh `ops/dot-a-rang-r2-lease`).
  Đọc TOÀN BỘ trước khi sửa. Đặc tả thắng lời giao việc này; mâu thuẫn ⇒ dừng, ghi vào handoff.
- Tồn kho 30 ID: `ra/spec/dot-a-rang-r2.ton-kho.tsv`. Kho hồi quy: `ra/spec/dot-a-rang-r2.kho-A.jsonl`.
- Lease: `dot-a-rang-r2-g2-codex` (nhánh `ops/dot-a-rang-r2-lease` @ `c3cb832`). Write set ĐÚNG MỘT tệp:
  `ops/gate_output_doi_chieu_test.py`. Trần: ≤ 300 dòng thêm theo `git diff --numstat 5fbf6db...HEAD`.
- Luật 9 trên base đã đo sẵn (phiên điều phối, lệnh `do`, `HOAN_TAT`): `ra/nen-5fbf6db/kq.jsonl`, `manifest.jsonl`, `do.log`.
  **Đính chính đặc tả §1.2:** chuỗi `2e11a528…` mà đặc tả gọi là "Manifest sha256" là trường `neo.manifest` ở dòng đầu
  `kq.jsonl` (băm do bộ quét tự tính), KHÔNG phải sha256 của tệp `manifest.jsonl` (tệp ấy sha256 `2f909ea5…`). Dùng
  `neo.manifest` để đối chiếu.
- Tư liệu generation 1 (chỉ tham khảo, base CŨ `26a6e2a`): `tl-r1/` — bundle `dot-a-rang-bed77bf.bundle`, `bang_23_id.md`,
  `bang_nghia_vu.md`, các script đo (`do_tuong_duong.py`, `doi_chung_duong.py`, `phan_chung.py`). Mọi lập luận và số trong đó đo
  trên module cũ; bạn phải đọc lại từng lập luận trên module base r2 trước khi dùng.

## Workspace

- Repo: thư mục làm việc hiện tại (`repo/`), branch `codex/dot-a-rang-r2-g2`, HEAD `5fbf6db913338ea02f50a6222e8cc1ab926e3b80`,
  cây sạch, clone đầy đủ, `core.abbrev 7`. Chỉ sửa `ops/gate_output_doi_chieu_test.py`.
- Thư mục ghi hiện vật: `ra/` (đường dẫn tuyệt đối trong `--add-dir`). Ghi mọi số đo, bảng, script tự viết vào đây,
  không vào repo.
- Linux, Python 3.13.18. Bộ quét ghim: `ops/reviews/wp1236-r10-soan/quet_dot_bien.py` (sha256 `1b3e4a9e…`). Khi chạy bộ quét
  PHẢI đặt `PYTHONPATH=<gốc repo>/ops`.
- Thời gian: bộ test cặp A chạy khoảng 7 phút một lượt; luật 9 đầy đủ (`do`, 1062 đột biến, `--song-song 4`) khoảng 90 phút.
  Để lặp nhanh, dùng `chay` trên một manifest con chỉ gồm các dòng của 30 ID tồn kho (lọc từ `ra/nen-5fbf6db/manifest.jsonl`
  theo `id`; dòng phải giữ nguyên `src`). Trước khi bàn giao, chạy `do` đầy đủ trên HEAD một lần và lưu `kq.jsonl` vào `ra/`.

## Việc phải làm

1. **R4-01 (§2.1, §3 Q1–Q4 của đặc tả).** Thêm hằng năm bộ đối số chép từ bảng §1.1, viết bằng `chr(...)` hoặc chuỗi thoát ASCII
   (không chép U+2028/U+2029 nguyên văn). Đòi CẢ BA nguồn (AST, `BO_SINH_MONG`, lời gọi thực) bằng đúng hằng ấy. Mỗi phản chứng
   Q1–Q4 là ca trong bộ test, đỏ bằng tín hiệu chốt của đúng ca đích (`DO:<tên ca>:`), bản nguyên vẹn xanh. Xác nhận lại từng
   ký tự bằng `repr` đọc từ tệp test tại base trước khi chép.
2. **30 ID (§2.2).** Mỗi ID kết thúc ở đúng một trạng thái: `GIET` trên head (bộ quét phân hạng `GIET`) hoặc `TUONG_DUONG` có lập
   luận theo ID (tập kiểu thực, mọi caller, phép thử chạy được). ID `VO_CAN` `g:kiem_v4:385:42` BẮT BUỘC `GIET` đúng lý do. Không
   có trạng thái thứ ba. Phát hiện module sai ⇒ ghi phát hiện, không sửa module, xếp mục chờ quyết định.
3. **Không tụt hạng (§2.3):** 0 đột biến `GIET` ở base chuyển hạng khác ở head.
4. Commit tại chỗ trên branch `codex/dot-a-rang-r2-g2` (một hoặc vài commit, thông điệp tiếng Việt mô tả việc, không đưa tên
   model). KHÔNG push.

## Nghiệm thu bạn tự đo trước khi bàn giao (đặc tả §5, trên đúng HEAD cuối)

Ghi lệnh, rc và dòng kết quả vào `ra/nghiem-thu.txt`:
1. `python3 -B ops/gate_output_doi_chieu_test.py` (bốn dòng hợp đồng, N/N bằng nhau).
2. `python3 -B ops/land_evidence_nguon_test.py`.
3. `python3 -B ops/land_evidence_nguon.py --root .` ⇒ `TỔNG: ĐẠT`.
4. `python3 scripts/tl.py --selftest` ⇒ N/N.
5. `python3 -m ruff check --select F ops/gate_output_doi_chieu_test.py` so với base (delta 0).
6. `git diff --check 5fbf6db HEAD` rc 0; `git diff --numstat 5fbf6db...HEAD` chỉ một tệp, ≤ 300 dòng thêm.
7. Luật 9 `do` đầy đủ trên HEAD (lưu `ra/dau-head/kq.jsonl` và log), so với `ra/nen-5fbf6db/kq.jsonl`: bảng chuyển hạng theo ID,
   0 `GIET` → hạng khác, trạng thái từng ID trong 30 ID.
8. Thời gian §4: ba cặp xen kẽ base/head, công bố mọi mẫu (nếu thiếu thời gian, ghi rõ chưa đo; phiên điều phối sẽ đo).

## Bàn giao (Định nghĩa xong)

Ghi `ra/handoff.yaml` gồm: packet, revision, generation, base `5fbf6db…`, head SHA 40 ký tự, tree, danh sách commit, numstat,
kết quả 8 bước trên, đường dẫn hiện vật. Ghi `ra/bang-30-id.md` (ID, hạng base, hạng head, ca giết hoặc lập luận + phép thử,
dòng tổng cộng lại đúng 30) và `ra/bang-nghia-vu.md` (nghĩa vụ → mệnh đề/ca → phản chứng → kết quả). Xuất
`git bundle create ra/dot-a-rang-<head7>.bundle 5fbf6db..codex/dot-a-rang-r2-g2`.

Câu trả lời cuối của bạn kết thúc bằng đúng một dòng dạng:
`KET_QUA: xong head=<sha40>` hoặc `KET_QUA: dung ly_do=<một câu>` (khi dừng vì mâu thuẫn, vượt trần, đụng tệp ngoài write set).

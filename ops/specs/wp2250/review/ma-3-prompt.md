# REVIEW MÃ lượt 3 của packet wp2250 (Issue #2250), chỉ đọc

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

## Định danh
- Kho `ducthangho/tra-luat`, workspace này, nhánh cục bộ `m1-k2-base-b`, HEAD = 4648541b219d23489a32a2cb1d2ee0adbf58b51a (r3; cha là r2 a69a2bf, ông là r1 30415a1).
- Base = af10b8cc5de743a3cf2b470a6de3b00ddf4a711d (`origin/master` lúc 04:46Z 01-01-2027). Xem thay đổi: `git diff af10b8c HEAD`.
- patch-id ổn định của diff: adb0d81cd5593a54c3df231627b5d0793ae3bf65 (`git diff af10b8c HEAD | git patch-id --stable`).
- Kế nhiệm #2243 (dừng cứng ở review ĐẶC TẢ lượt 3). Khác biệt cách làm: lần này review chạy trên MÃ, không trên văn xuôi.

## Lượt trước
Review mã lượt 2 trên r2 (`a69a2bf`): request_changes, F04 và F11–F16. Báo cáo ở `/tmp/wp2250-m2/` (bao-cao.md, ma-2.json, ma-tran.md và
các script đo của chính bạn); lượt 1 ở `/tmp/wp2250-m1/`. Bắt buộc mục **ĐỐI CHIẾU LƯỢT TRƯỚC**: xếp TỪNG F04, F11, F12, F13, F14, F15, F16
vào CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo (chạy lại script phản chứng lượt 2 của bạn trên HEAD mới).
Thay đổi r2 → r3: `git diff a69a2bf HEAD`. Lời gọi Codex thứ ba của wp2250, chủ kho duyệt 01-01-2027.

## TIÊU CHÍ MỨC — quyết định của chủ kho cho lượt này (thay cho mục "Câu hỏi của lượt này" ở dưới chỗ nào khác)
- **P1**: mã HEAD cho qua sai (một commit sau B, ngoài tổ tiên H, mang wf khác B mà không bị chặn) trên một đầu vào hợp lệ.
- **P2**: mã HEAD chặn oan, hoặc trả sai quyết định / sai `KHÔNG ĐO ĐƯỢC`, trên một đầu vào hợp lệ mà bạn dựng được và chạy được; hoặc một
  ca hiện có báo xanh khi chính mã HEAD hỏng (ca tự nói dối).
- **P3**: một đột biến sống qua bộ ca mà mã HEAD vẫn đúng. Vẫn ghi đủ đột biến, dòng mã và đầu vào phân biệt; phiên điều phối chuyển các
  mục này vào nợ giàn test #2201. Không nâng một đột biến sống lên P2 nếu không chỉ ra được mã HEAD sai.
- Approve khi 0 P0, 0 P1, 0 P2 mở.

## Luật K2 cần kiểm (nợ #2182, giữ nguyên từ wp2196 r3)
B = `pull_requests[0].base.sha` của run đã qua `_khop_pr_run`. `P` = `git rev-list --ancestry-path B..M_tip`,
`Q` = `git rev-list H..M_tip`, `ds = P ∩ Q`. Mọi commit C trong `ds` phải cho `ls-tree -z --full-tree C -- <wf>` giống hệt byte của B;
khác thì chặn. M_tip đọc bằng `ls-remote`. Mọi lời gọi Git của K2 chạy trong môi trường sạch: bỏ mọi biến `GIT_*` thừa kế trừ danh sách giữ
(vận chuyển và kênh cấu hình), rồi đặt `GIT_NO_REPLACE_OBJECTS=1`, `GIT_GRAFT_FILE=os.devnull`. `_git_do(..., sach=False)` phải giữ
nguyên hành vi cũ ở mọi chỗ gọi khác.

## Câu hỏi của lượt này — chỉ hai
1. **Mã có đúng luật trên không?** Đọc thẳng `_git_env_sach`, `_git_do`, `_kiem_phien_ban_wf`: mọi đối số của hai lệnh `rev-list`,
   phép giao, phép so, thứ tự chốt, thông điệp, và việc mọi lời gọi Git của K2 đi qua `g`. Cho qua sai (một commit sau B, ngoài tổ tiên H,
   mang wf khác B mà không bị chặn) là P1. Chặn oan một trường hợp luật cho qua là P2.
2. **Ca và đột biến có đủ cho CHÍNH mã này không?** Với mỗi điều kiện, đối số, nhánh rẽ của mã đã viết: có ca nào đổi màu khi nó bị bỏ
   hay đổi không. Chỗ nào thiếu thì nêu đúng dòng mã và đột biến sống được, kèm phép đo bạn đã chạy.

**Không phải finding ở lượt này** (ghi vào mục Ghi chú nếu muốn): một cách cài đặt KHÁC mà mã này không dùng; kênh cấu hình Git (#2197);
ca cho lỗi Git chọn lọc — rc khác 0 của `rev-list`/`ls-tree`, dòng không phải OID (#2201). Nếu chính mã xử lý các lỗi ấy sai (ví dụ cho
qua thay vì `KHÔNG ĐO ĐƯỢC`) thì ĐÓ là finding.

## Đo
- Bộ tập trung (ở gốc workspace, `core.abbrev` 7 đã ghim): `python3 /tmp/claude-0/s/434947052215/scratchpad/rvm1-tt_manh.py k2g2156_ k2g2210_ < /dev/null`
  Phiên điều phối đo `2027-01-01T06:00:16Z`: `TT_MANH: rc=0 ca=36 dot_bien=95 luot=95`. Đo lại, đừng nhận lời.
- Ruff, tiêu chí delta so base = 0: `python3 -m ruff check --select F --output-format concise .claude/dev/packet_loop{,_test}.py`
  trên HEAD và trên `af10b8c` (dựng bản sao tạm cho base).
- Đối chứng ngược: ca `k2g2210_nhanh_phu_truoc_b_cho_qua` phải ĐỎ khi thay `packet_loop.py` bằng bản của `af10b8c` (phiên điều phối đo: đỏ,
  `rc=12` "tệp workflow đã đổi").
- Phản chứng của bạn: dựng trên bản sao tạm (đột biến mã, đồ thị mới bằng khuôn `_k2g_chay`/`_c1106`). Không sửa checkout này.
- Miễn theo chỉ thị chủ kho 28-12-2026: CI Windows, đo trên máy Windows, full mutant audit, full selftest. Chỉ test tập trung.

## Đầu ra
Báo cáo tiếng Việt: ĐỊNH DANH ĐÃ KIỂM · ĐỐI CHIẾU LƯỢT TRƯỚC · FINDINGS (mỗi finding: mã F01…, mức, class_slug, vị trí `tệp:dòng`, phép đo, đề xuất) ·
BẢNG LỚP · TỰ ĐO (lệnh, rc, kết quả) · VERDICT. Ghi verdict máy đọc ra `/tmp/wp2250-m3/ma-3.json`
(packet_id wp2250, loai ma, luot 3, doi_tuong = HEAD 4648541b219d23489a32a2cb1d2ee0adbf58b51a, finding mới từ F17), kiểm bằng
`python3 .claude/dev/packet_loop.py kiem-verdict /tmp/wp2250-m3/ma-3.json --truoc /tmp/wp2250-m2/ma-2.json`. Dòng cuối cùng đúng một trong hai:
`KET_LUAN: approve` hoặc `KET_LUAN: request_changes`.

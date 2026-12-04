# Bổ sung bước 7 — kết quả bộ quét ghim (executor g1, sau bàn giao)

Ghi lúc 2026-12-04T08:46:12Z. Chỉ thư mục `quet/`; không tệp nào của write set.

## Ứng viên `9e1e3cba6550caf0f14eb783b553a36cca4ab2c0` — XONG

- `9e1e3cb/kq.jsonl`: 1030 dòng, sha256 `4853d8aaf6e55e92f11e4a63c2aec90097648179be6c3cb26c4feef0e0e57faf`
- `9e1e3cb/diem-dung.jsonl`: 1030 dòng, sha256 `5114fe6ff0afeb3ded846a0906c84b48c63e6f7cf89d3c527afffc4c17e6dbd3`
- dòng tổng: `TONG 1029 · GIET 1000 · SONG_SACH 28 · CHI_LOI_VO_CAN 1 · LOI_CHAY 0`
- `rc=0 giay=95 sha=9e1e3cba6550caf0f14eb783b553a36cca4ab2c0 lenh=quet_dot_bien.py `
- `HOAN_TAT neo={"cong_cu": "1b3e4a9e0a4608b9fd6c62e1de99bf509cfd8cb96bedb4d956bac681fc1b9c0c", "goc": "4507d4a99fc57013cd7a31c44d2b227fa31edfc…` (đủ ở `9e1e3cb/b7-quet-uv.log`)
- `XONG quetuv 2026-12-04T07:46:37Z`

Đối chiếu bằng khoá nội dung (`so-9e1e3cb/`, công cụ `cong_cu/so_quet.py` của commit trước): GIET → hạng khác = **0** với base `f40e2f4`,
`4ff8491`, `b866b42` và `432b8cb`. So `432b8cb` (cùng mã sản phẩm): 1014 khoá nối hết; `c2:_ten:139:8`, `f:_ten:139:8`,
`b:chon_provenance:153:37:ve1` SONG → GIET (ba đột biến của W06, giết ở w27), `b:kiem_v4:385:15:ve0` VO_CAN → GIET. Đột biến chỉ có ở ứng viên mà không
GIET (so base): `g:_thu_muc_dung_ten:309:52` và `j1:chon_provenance:160:77`, cả hai đã khai tương đương từ lượt 1. Mốc `7991e83`: KHÔNG ĐO ĐƯỢC tới khi
lượt quét của mốc xong.

## Mốc `7991e8301d847dd0c472f154c8ef1af3988244f4` — ĐANG CHẠY lúc ghi

- `7991e83/diem-dung.jsonl`: 864 dòng (gồm 1 dòng neo) / 1035 đột biến, sha256 `9943e515e4798cc1092aca9c0aa0d10e9f16bdc09cbbcf4001b42db6b58a2e0c`
- Tiếp tục từ điểm dừng: `cong_cu/quet_tiep.py <clone 7991e83> <thư mục có tat_ca.jsonl và diem-dung.jsonl> 2`; manifest ở `7991e83/tat_ca.jsonl.xz` (commit
  trước, giải nén trước khi dùng). Điểm dừng chỉ nhận lại khi neo khớp (CPython 3.13.18, băm công cụ/module/test/manifest).

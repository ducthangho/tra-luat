# ADR-0070 — Dọn rác hai đợt quanh nhả lease sau land, và lịch dọn dự phòng

- **Trạng thái:** Accepted (2026-12-18, chủ kho `ducthangho` duyệt `spec_hash` `0fa316ab43a956864e0926b383f650ae7ad401c31c55817857de3d509bbbd881` của đặc tả `DON-RAC-A` r2 trên Issue #1507: https://github.com/ducthangho/tra-luat/issues/1507#issuecomment-7844686499)

## Bối cảnh

Chỉ đạo chủ kho ngày 24-11-2026 (Mission #1506): dọn worktree, nhánh, PR ngay sau khi merge, land và ghi sổ; chưa dọn
được thì đặt lịch dọn; chủ kho không phải dọn tay nữa. Đo trên máy chủ lúc 12:55Z ngày 18-12-2026 (so tập
`ls-remote --heads` với bộ đệm: 615/615, thiếu 0): 11 nhánh nằm trọn trong master; 604 nhánh không, trong đó 530 thuộc
`ops/**` và 554 không gắn PR nào; chỉ 5/604 có tag `luu-tru/*` trỏ đúng đầu nhánh. Nhánh `ops/**` chứa lease, đặc tả và
verdict không bao giờ vào master, nên luật "chỉ xoá nhánh nằm trọn trong master" không dọn được chúng; còn xoá chúng
trước khi ghi nhả lease thì `ai-dang-giu` mất dấu lease. Ngày 18-12-2026 chủ kho chọn dọn hai đợt quanh nhả lease.

## Quyết định

**D1 — Thứ tự hậu merge.** `bang_chung_hau_merge` → `ghi_so` (bản ghi M8 đọc lại khớp) → `don_rac_dot_1` → `nha_lease`
(có ghi lại) → `don_rac_dot_2` → biên nhận dọn trỏ URL bản ghi M8 → `kiem-dong-wp` → `dong_wp`. Lần duyệt M7 của
`ADR-0060` bao gồm cả hai đợt.

**D2 — Không chặn `landed`.** Đợt nào thất bại hay không làm được (máy offline, thiếu quyền, chốt không đo được) thì
ghi `chuyen_lich` kèm lý do trong biên nhận; phần đó thuộc lịch dọn D6. `landed`, Packet complete, Mission complete
không chờ dọn. Đóng WP cần biên nhận dọn D10 đủ hai đợt; mục nào chưa làm thì `chuyen_lich`.

**D3 — Đợt 1 (trước nhả lease).** Scratch, clone, worktree, thư mục máy Windows theo `ADR-0057` của packet (theo D8);
nhánh cục bộ; nhánh mã remote của packet mà mọi commit đã nằm trong nhánh mặc định (theo D5); PR thế hệ cũ (theo D7).
Không đụng nhánh `ops/**` chứa lease, đặc tả hay verdict.

**D4 — Đợt 2 (sau nhả lease).** Với mỗi nhánh `ops/**` của packet chứa lease, đặc tả hay verdict: tạo tag
`luu-tru/<tên nhánh>` trên máy chủ trỏ đúng đầu nhánh, đọc lại tag từ máy chủ, rồi xoá nhánh theo D5. Xoá trước khi ghi
nhả lease thì `ai-dang-giu` mất dấu lease, nên đợt 2 luôn sau `nha_lease`.

**D5 — Luật xoá nhánh** (đủ cả, thiếu một là không xoá):
(1) mọi commit của nhánh đã nằm trong nhánh mặc định, HOẶC có tag `luu-tru/*` trên máy chủ trỏ đúng đầu nhánh;
(2) không phải nhánh mặc định, không thuộc `luu-tru/**`;
(3) không là head hay base của PR đang mở;
(4) không lease còn hạn và chưa bị thay nào khai nhánh ấy ở `branch:` hay có tệp lease nằm trên nhánh ấy, quét NGAY sau
khi fetch đủ `refs/heads/*` của máy chủ và so TẬP cặp (tên, SHA) của `ls-remote --heads` với bộ đệm — lệch hay không đo
được thì không xoá;
(5) xoá bằng CAS neo SHA đã đo;
(6) ba trạng thái có · không · KHÔNG ĐO ĐƯỢC, không đo được thì không xoá;
(7) mọi tệp `ops/leases/*` trên nhánh mà lease của nó chưa nhả đều có CÙNG blob trên nhánh mặc định (lease nằm trên
nhánh mã chưa vào master thì nhánh ấy chỉ xoá ở đợt 2);
(8) trên TOÀN KHO — thân và comment của mọi Issue, PR (ứng viên lấy bằng REST `search/issues` theo tên nhánh, rồi lọc
tại chỗ) và tệp trên nhánh mặc định (`git grep`) — không chỗ nào dẫn hiện vật bằng URL theo TÊN nhánh (`/blob/<nhánh>/`, `/tree/<nhánh>/`); có thì giữ nhánh, ghi `chuyen_lich`; tìm không đo được thì không
xoá. Bản ghi M8 và biên nhận D10 dẫn hiện vật bằng permalink SHA.

**D6 — Lịch dọn dự phòng.** (a) Workflow GitHub chạy mỗi ngày trên runner GitHub, quét toàn kho, làm đợt 2 cho packet
đã đóng và xoá nhánh theo D5, đóng PR theo D7; chạy được khi máy chủ kho tắt. Lượt quét toàn kho không xoá và không tạo
tag cho nhánh có commit đầu nhánh chưa đủ 7 ngày, tính từ ngày committer tới `luc_utc` của biên nhận: gồm cả ngày ở tương
lai và nhánh đã nằm trong nhánh mặc định; ngày không đọc được thì cũng không xoá. Hai đợt D3, D4 của một packet không
xét tuổi (#1929). (b) Task Windows trên máy chủ kho mỗi ngày
và lúc đăng nhập, `StartWhenAvailable`, lượt lỡ chạy bù; dọn theo D8.

**D7 — Đóng PR.** Khi packet land: đóng mọi PR khác còn mở của cùng packet, comment "thay bởi #X (đã land)". Lịch dọn:
đóng PR mở mà mọi commit của head đã nằm trong nhánh mặc định. Không đóng PR nào khác.

**D8 — Dọn trên máy.** Gỡ worktree hay clone khi: HEAD và mọi nhánh cục bộ đã nằm trên ref hay tag **của máy chủ** (tag
cục bộ hay remote-tracking ref trong chính clone sắp gỡ không tính); không tệp nào đổi trong 24 giờ; không thuộc phiên
app Claude chưa lưu trữ; không trong danh sách giữ. Thay đổi chưa commit lưu bản vá (diff gồm cả tệp bị xoá, danh sách
và gói tệp chưa theo dõi) vào thư mục sao lưu **ngoài** thư mục sắp gỡ, đọc lại được rồi mới gỡ; tệp chưa theo dõi tổng
quá 30 MB thì **giữ nguyên thư mục**, ghi `chuyen_lich`. Bản vá quá 90 ngày tự xoá. Không dừng tiến trình của ai.

**D9 — Không phải E4.** Xoá nhánh theo D5 và tạo tag `luu-tru/*` theo D4, bằng công cụ dọn của kho hay bằng
`.github/workflows/ops-don-ref.yml`, không là E4. Xoá hay dời tag, và xoá ref ngoài D5, vẫn là E4.

**D10 — Biên nhận `don_rac.v1`.** Đăng lên Issue của WP, đọc lại khớp: `ban_ghi_m8` (URL), `nha_lease` (commit rút hạn
hay bia mộ của lease cuối, đọc lại từ máy chủ), thời điểm UTC từng đợt, từng ref đã xoá kèm SHA, từng tag đã tạo kèm SHA,
từng PR đã đóng, từng thư mục đã gỡ kèm đường dẫn bản vá, từng mục bị giữ kèm chốt giữ, mục `chuyen_lich` kèm lý do,
mục không đo được.

**D11 — Vai.** Executor không xoá nhánh, tag hay worktree (`HANH_VI_CHAN` của `.claude/dev/packet_loop.py` giữ nguyên).
Hai đợt thuộc Land Operator; lịch dọn đóng vai reconciler của protocol §2.

**D12 — Thay thế.** `ADR-0060` M7/M8 và `ADR-0067` (`hau_merge`, ví dụ E4) sửa thẳng cùng ADR này. Phần giữ nhánh/PR
30 ngày của `ADR-0028` và câu tương ứng ở protocol §4 bị thay bởi D1–D7. Câu "Dọn máy là việc của chủ kho." của
`ADR-0058`, `ADR-0059` bị thu hẹp: phần trong D8 do lịch dọn làm. Ba ADR này ghi chú ở protocol §20, tệp không sửa.

**D13 — Hiệu lực.** Từ commit land của ADR này, không hồi tố. Cổng `kiem-dong-wp` đòi biên nhận D10 từ land của
`DON-RAC-B`; công cụ và lịch dọn từ land `DON-RAC-B`, `DON-RAC-C` (Mission #1506). Trước đó Land Operator dọn tay theo
D3–D8 hoặc ghi `chuyen_lich`.

## Phương án bị loại

- **Dọn một lần sau nhả lease, chỉ xoá nhánh nằm trọn trong master** (đặc tả r1): không dọn được 530 nhánh `ops/**`
  chứa lease và verdict, vì chúng không bao giờ vào master.
- **Xoá nhánh `ops/**` trước khi ghi nhả lease:** `ai-dang-giu` mất dấu lease đang ghi dở.

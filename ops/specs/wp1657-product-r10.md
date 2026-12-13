# WP1657 r10 — Công bố riêng snapshot sản phẩm đã kiểm sau khi đóng PR cũ

packet_id: wp1657
revision: 10
generation: 13
nguon_cap_viec: ops/missions/mission-1634-r16.yaml:50
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587

## Làm gì trong generation 13

Giữ lịch sử của PR #1662 đã đóng theo M5, không xóa hoặc thay đổi nhánh cũ. Chỉ chuẩn bị một lần đẩy chính cho đúng sản phẩm c2f8b18a9d98da434d84da36d441cb76b2394618, tree 9d1db904769c9ded71a8bd24327ce60b0394a1d7. Base so delta là e5d738647f8566453322a47c7dc56486a9bc96d9. Cho phép này không cấp writer sửa byte hay reviewer model mới. Bốn file sản phẩm gồm .claude/dev/launcher_test.py, .claude/dev/packet_loop_test.py, ops/cai_actionlint.sh và ops/ci_provenance_test.py. Driver f4eeb86077ee0a58c07c4be2f75aa2f85587470c và bốn tệp delta của nó không thuộc lần đẩy này.

Đọc lại biên nhận human audit đúng sản phẩm #1657 comment 7592451035 và job 150900199292. Chạy kiểm quyền/overlap live đúng lúc, kiểm §12(a) trên đúng SHA c2, chọn target mà base so diff là e5 thực, không cherry-pick tự động trên một base khác rồi dùng lại audit. Đặt intent duy nhất, kiểm ref trước/sau, sổ sáu lần công bố lịch sử giữ nguyên. Khi scope, review, cổng hoặc quyền còn thiếu thì để 0/1 chưa tiêu; không force hoặc đổi head khác. Ref mục tiêu mới agent/wp1657-g13-ci-product-c2f8b18a. Ghi rõ PR so sánh bốn tệp nếu base là agent/wp1657-ci-e5d73864. PR chính thức vào mission/1634/integration theo §5 cần cây/base/phụ thuộc A→B→C thích hợp; không đưa toàn lịch sử vào integration theo quyền chỉ bốn tệp. Nếu không thể mở đúng một PR theo các điều kiện này thì giữ bước ấy ở trạng thái chờ.

Không phát full CI, workflow thủ công, model, merge hay rollout. Không dùng scope hoặc human audit từ driver cho sản phẩm trên SHA mới. Lịch sử M5 của PR cũ 1 chính + 2 thêm và tổng packet 6 lần phải mang theo sang generation mới. Chỉ một lần đẩy chính mới được chủ kho chấp thuận, các lần bổ sung ở generation mới chưa được cấp.

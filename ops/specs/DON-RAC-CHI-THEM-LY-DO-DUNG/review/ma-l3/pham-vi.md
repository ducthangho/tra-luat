# Phạm vi review mã lượt 3 — DON-RAC-CHI-THEM-LY-DO-DUNG

Ứng viên: 287fb35560af55962bd53a344800e33770422dfb.
Tree: 2dd9be803ffdd86dee580ca05d32c10f1bd5721c.
Nền: 9dbca2751c5aef61d3ad2f127313a064a1f289ab.
Đặc tả r2/g2 theo assignment; blob ở a751199601f217552bef3f89d20cdc862ea071f9:ops/specs/DON-RAC-CHI-THEM-LY-DO-DUNG-r2.md,
SHA-256 9eef2794ff736b0759a6de0a6992fa35304f059a658c554d1839b04b86c5c05f.

Số chỗ là số mục kiểm dưới đây; không phải số dòng, số lần gọi hay lời khẳng định đã thử mọi trạng thái.
Đường dẫn và số dòng mã đều trỏ ứng viên. Mỗi mục bao gồm nơi thực thi và bên gọi liên quan.

## don-dieu-quyen-don-toan-luot — 12 mục

1. Chỉ thêm mã, +59/-0; toàn bộ lời gọi cũ được giữ trong diff.
2. main:1085–1091: K1 trước dispatch, Dung dừng trước ghi biên nhận.
3. dung_guong:174–198: K2/K3 sau dựng gương, trước fetch.
4. lenh_may:730–774: thứ tự worktree, clone, nhánh và sao lưu.
5. xu_ly_git:869–907: mọi chốt cũ vẫn đứng trước chốt thêm.
6. xu_ly_git:908–916: chỉ p_goc khác None mới gọi K5–K7.
7. xu_ly_git:917–926: sao lưu/xoá và phạm vi except OSError nằm sau chốt.
8. doi_ten_hay_go:690–698, go_clone:831: hai đường gỡ đều về một caller ở dòng 922.
9. xu_ly_nhanh_cuc_bo:972–992: K8 chỉ dừng, không giữ rồi đi tiếp.
10. worktree prune:994–997: chốt giữ worktree chờ bị mất .git của nền còn nguyên.
11. xu_ly_thuong:929–969, xu_ly_sao_luu_cu:1000–1019: các đường xoá khác thuộc phạm vi loại trừ đã khai.
12. r2162i:1498, m18a:1859 và T4 chọn lọc: dừng cũ, đổi tên, hành vi sau mục đang xét.

## neo-nguon-ref-may-chu — 8 mục

1. K1 kiem_moi_truong:92–99 và main:1087: danh sách Git cộng namespace, trừ đúng hai biến cấu hình.
2. gitdir_cua:85–89: resolve riêng .git, không tin gitdir do tìm kho tổ tiên trả ra.
3. dung_kho:78–82: rc, tồn tại thư mục và samefile.
4. K2 dung_guong:183–184: đúng gương trước fetch.
5. K3 kiem_guong:102–110: ref prefix có dấu /, HEAD nhánh, info/grafts.
6. K4 lenh_may:733–734: đúng .git của --kho.
7. K5 chot_them:859–860 và caller:908: đúng .git của mục xoá thật.
8. K8 xu_ly_nhanh_cuc_bo:985–987: ref đầy đủ của nhánh mặc định trong gương, rc và count.

## neo-hop-dong-doi-tuong — 7 mục

1. neo_may_chu:582–600: vai trò chốt commit cũ.
2. chot_them:862: tập SHA trực tiếp của refs/heads/ và refs/tags/.
3. chot_them:863–865: không bóc tag; kiểu tag/tree/blob.
4. chot_them:865: commit riêng worktree phải có trong lịch sử, không bắt trỏ trực tiếp.
5. chot_them:861: refs/worktree/.
6. chot_them:861: refs/bisect/.
7. chot_them:861: refs/rewritten/.

## oracle-dot-bien-dung-nguyen-nhan — 14 mục

1. _cham_2162:1345: tách tín hiệu chốt và lỗi vô can.
2. _dung_2162:1356: đối chứng phải đi qua các chốt trước khi tạo lỗi.
3–11. Từng ca r2162a, b, c, d, e, f, g, h, i: fixture, đối chứng, assert và đột biến đích.
12. y04:881: dọn ref replace của lượt trước, giữ phép đo ngày trên đúng SHA.
13. DOT_BIEN:2895–2915: toàn bộ 21 đột biến mới, neo duy nhất, kết quả và nguyên nhân.
14. TU_KIEM:3027–3030: tám đối chứng lỗi vô can; không được tính là GIET.

C02 đã vá thật: r2162b không chết ở lời dừng K3 cho fixture đầu, mà tới fixture thu_muc và chết vì ref kho khác đổi.
Đổi lời thông báo K2 vẫn SONG_SOT; r2162a bỏ K1 chết tại GIT_INDEX_FILE không dừng; r2162g giữ-rồi-đi-tiếp chết ở che;
r2162h bỏ K4 chết vì xoá nhánh kho chứa. Đối chiếu bản thử r2 giữ đủ fixture và kiểm rc/tên biến/tên kho/hướng dựng lại.

## tuong-thich-kho-hop-le — 8 mục

1. Kho thường, đúng/sai gitdir: dung_kho:78.
2. Unicode/khoảng trắng trong đường dẫn: dung_kho:81, gitdir_cua:88.
3. Gitdir tách rời: gitdir_cua:85.
4. Worktree liên kết: chot_them:856 và gitdir_cua:85.
5. Bí danh symlink trên Linux: samefile:82.
6. --kho trỏ thư mục con: lenh_may:732–734.
7. Windows chữ hoa thường, slash, 8.3 và junction: đọc cách dùng samefile, resolve và chốt nền cay_git_dung:722; chưa đo native.
8. Windows đường dài, UNC/subst: đọc cùng các điểm trên; chưa đo native, không coi là xanh.

## kho-khong-doc-duoc-va-bien-nhan — 7 mục

1. chay/git:61–68: OSError từ tiến trình.
2. git_ra:71–75: Git rc khác 0 thành Dung(3).
3. dung_kho:82: lỗi stat/samefile.
4. gitdir_cua:85–89: thư mục không còn đọc được.
5. kiem_moi_truong:97: giải mã danh sách biến.
6. kiem_guong:105: đọc HEAD lỗi.
7. main:1086–1097 và xu_ly_git:917: ngoại lệ ngoài Dung không bị nuốt để đi tiếp.

Bốn phép tiêm lỗi cho rc=1/traceback, không biên nhận, hai ứng viên còn. Đây là đường tự sập đã được đặc tả §2 cho phép.

## pham-vi-tham-quyen-ke-thua — 6 mục

1. Exact head/tree, hai cha merge, nền và snapshot đầu/cuối.
2. Nguồn spec, SHA-256; r2/g2 từ assignment hiện hành. Không truy GitHub/lease live.
3. Write set hai tệp; +279/-1 tổng, riêng production +59/-0; trong cả trần cũ lẫn trần khai.
4. Classifier trả sensitive; mô hình threat và các loại trừ của spec.
5. Reviewer codex/openai; codex_service/machine; Linux Python 3.13.18, Git 2.43.0, Ruff 0.17.8.
6. Hai lượt mã trước không finding; C02 của lượt đặc tả được đối chiếu riêng; ADR-0060 M3 dừng ở bước 2 required.

## Phép đo và giới hạn

- targeted.json/log: 17 ca, 21 đột biến, 8 đối chứng; runner rc=0.
- probes.py/json/log: 45 phép kiểm; runner rc=0.
- faults_and_ancestors.py và faults-and-ancestors.json/log: 7 phép kiểm; runner rc=0.
- t4-selected.json/log: ba ca, 12 lời gọi giống, 2 dừng sớm, 9 lượt áp dụng, 75 quan sát xoá/đổi tên; không vi phạm, không ca không đo được; runner rc=0.
- checks.json: lệnh và rc riêng cho diff check, Ruff F, doctrine-scan, adr-song và snapshot.
- Không chạy trọn suite/selftest, 305 đột biến cũ, 7 tự kiểm cũ, T4 đầy đủ, T4a/T4b, Windows T5/T6, CI, Ruff pin/probe.
- T4 chỉ so tập thay đổi và bốn trường biên nhận; kết luận về thứ tự còn dựa vào diff và luồng điều khiển.
- Sandbox là workspace-write, quyền reviewer read-only theo assignment. Snapshot không có delta tracked/untracked và danh sách ignored;
  không đọc nội dung .codex, không chứng minh chưa từng có thay đổi rồi hoàn nguyên giữa hai snapshot.
- Model/effort phục vụ và authority/lease live không được đo độc lập; không suy từ tài khoản hay công cụ đăng kết quả.

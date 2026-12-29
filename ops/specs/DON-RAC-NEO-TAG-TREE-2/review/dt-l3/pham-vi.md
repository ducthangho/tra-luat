# Phạm vi review đặc tả r3 — b5240a0d

Nguồn chỉ đọc: HEAD 7ce60c4ac526a4278cb3bbb819fb895807e8c565, tree ca13b597a6c0eeb50bbe86fbcf43fb285b8a007e.
Đặc tả ops/specs/DON-RAC-NEO-TAG-TREE-2-r3.md: sha256 0c351d2976d506d2226bf16d361d6a50a0d8a360f138bcba908c4dc068fbc032.
Đây là review đặc tả theo assignment, chưa có generation/lease thi công để nghiệm thu mã. Classifier thực chạy: sensitive.
Provider codex, model_family openai, execution_surface codex_service, transport machine; run b5240a0d. Model/effort phục vụ không đo độc lập.
Một clone --shared trong candidate, áp đúng ban-thu-r3.patch; +23/-7 ops/don_rac.py, +154/-0 ops/don_rac_test.py.
Mã nền hai tệp tại HEAD giống 82cec991191d436ff5d2133abd31df8851af2cf5 (git diff rỗng). Không sửa kho nguồn.

Số chỗ dưới đây đếm từng mục hợp đồng, hàm hoặc nhóm ca được liệt kê; không đếm số dòng hay số tổ hợp fixture.
Các tên hàm tham chiếu ops/don_rac.py hoặc ops/don_rac_test.py của candidate. Spec là bản r3 nói trên.

## neo-hop-dong-doi-tuong — 9 chỗ

1. Spec B1, dòng 43: OID ref trực tiếp, không bóc tag.
2. Spec B2, dòng 45: non-commit không trực tiếp phải giữ.
3. Spec B3, dòng 47: commit nằm trong lịch sử thật.
4. Spec dòng 49: đối tượng khác tên ref.
5. Spec dòng 53: annotated tag riêng hoặc bị dời/xoá.
6. neo_may_chu: tập shas và shas - may_chu.
7. _tag_neo: đối chứng trước khi thêm tag.
8. Nhóm m13n1/m13n2: 5 cấu hình máy chủ, 7 cấu hình riêng.
9. m13n3: lightweight tag đã xoá, commit tổ tiên.

Sạch với kho được nhận diện đúng. object-edges.jsonl bổ sung namespace, tag lồng, xoá/dời tag và object cục bộ thiếu.

## neo-nguon-ref-may-chu — 17 chỗ

1. Spec B0 dòng 40: lọc môi trường toàn công cụ.
2. Spec B0 dòng 41: so gốc cây.
3. Spec B3 dòng 47: heads/tags và lịch sử thật.
4. Spec §4 dòng 66–71: các đường được để lại #2146.
5. main: xoá biến GIT_* không có trong danh sách cho phép.
6. git/git_ra: mọi lời gọi kế thừa môi trường và tự dò kho từ -C.
7. dung_guong: fetch/prune/force, so heads.
8. TienDo._tag_commit: phân loại/bóc tag ở tiền kiểm.
9. TienDo.nam_tron: lịch sử cho D5/D7.
10. neo_may_chu: đầu clone, đầu gương, cat-file và rev-list.
11. lenh_may: worktree/clone, phân loại ứng viên.
12. xu_ly_git: các bước trước và sau D8.neo.
13. xu_ly_nhanh_cuc_bo: origin/master và xoá nhánh cục bộ.
14. lenh_nhanh/xet_xoa: tạo tag lưu trữ, D5.1 và CAS.
15. lenh_pr/chung_minh_land: quyết định theo lịch sử.
16. Nhóm m13n4/m13n5: mirror và biến chọn kho.
17. quet_env.py: 24 cấu hình x commit/blob; chỉ quét riêng lẻ, không có core.worktree cục bộ của kho cha cùng .git hỏng, và không kiểm bảo toàn lịch sử ở nhanh/pr/nhánh cục bộ.

C01 còn mở P2. Hai biểu hiện: identity kho còn sai dù show-toplevel khớp; bộ lọc B0 tái bật replace/grafts ở các consumer ngoài neo_may_chu.

## oracle-dot-bien-dung-nguyen-nhan — 13 chỗ

1. Spec §6 dòng 93–101: kết cục, rc, đối chứng và giới hạn.
2. _qua_neo.
3. _tag_neo.
4. m13n1.
5. m13n2.
6. m13n3.
7. m13n4.
8. m13n5.
9. Kho.chay/chay_may.
10. chay_ca.
11. phan_hang.
12. chay_dot_bien.
13. DOT_BIEN/TU_KIEM.

Sạch: focused.jsonl có 14 mutant GIET và 20 đối chứng TIN_DUNG_GIA. Không yêu cầu phân biệt hai lỗi có cùng kết cục biên nhận.

## neo-thu-thap-head-ref — 7 chỗ

1. Spec dòng 36: giữ cách gom.
2. Spec dòng 69,73: worktree riêng, pseudo-ref/reflog.
3. neo_may_chu: HEAD + refs, worktree chỉ HEAD/nhánh.
4. lenh_may: worktree list và các gốc clone.
5. xu_ly_git: D8.worktree trước neo.
6. m12d_clone_con_worktree_lien_ket.
7. m13c/m13d: tag riêng, stash.

Không tăng nợ thu thập ngoài C01. Clone có linked worktree vẫn bị giữ; HEAD/ref riêng của worktree và reflog là nợ nền đã khai.

## tag-khong-commit-khong-dung — 6 chỗ

1. Spec B2 dòng 45.
2. Spec B3 dòng 47, lỗi hỏi lịch sử.
3. TienDo.__init__.
4. TienDo._tag_commit.
5. neo_may_chu.
6. m13n1/m13n2 và object_edges.

Sạch trong phép đo tag hợp lệ; lỗi rev-list vẫn raise Dung(3) theo đọc mã. Không tuyên bố đã tiêm mọi kiểu hỏng Git.

## b1-guong-va-kho-hong — 5 chỗ

1. Spec dòng 55: bỏ đọc object cục bộ khi đã neo trực tiếp.
2. Spec §10 dòng 134–140: giới hạn hỏng/shallow.
3. neo_may_chu.
4. xu_ly_git: status/lỗi trước khi gỡ.
5. sao_luu_git: diff/archive/readback.

Thiếu object annotated tag cục bộ đã có ref máy chủ vẫn được gỡ, đúng khai báo. Không đo hỏng byte commit-graph hay object store máy chủ; không mở rộng kết luận sang chúng. .git chọn nhầm kho thuộc C01.

## tham-quyen-ke-thua-va-nen — 9 chỗ

1. Spec §3: đúng hai tệp, 177 dòng thêm.
2. Spec §5: mục tiêu và vị trí sửa.
3. Spec T3: boolean False/True đo được, không phải chỉ tỷ lệ thời gian.
4. Spec T4/T5: Windows paired và từng clone đối chiếu độc lập; Windows chưa đo.
5. Spec §7: luật dừng và mã E.
6. Spec §8: E4 có, E5 không; vẫn cần duyệt băm/SHA của chủ kho.
7. Spec §9: lịch sử mang sang 2/4/2; C01 lượt này là lần 5 của lớp nguồn.
8. _tinh_lop_tu_write_set: thực chạy sensitive.
9. ADR-0053,0060,0067,0068,0069,0070 và L1–L7: phạm vi/đếm/gate/hợp đồng.

Windows M3: bước 1 không khớp (không làn lưu trữ); bước 2 khớp vì spec khai required, dừng ở bước 2.
ADR-0069 Q4: lượt này cần dừng cứng/tách theo Q3.2; không tự mở lượt vá mới ở packet này.

## Lệnh và kết quả tự đo

Mọi script chạy với môi trường tự dựng sau, không đọc/in môi trường hay cấu hình riêng của người dùng:

```sh
env -i PATH=/usr/local/bin:/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null TMPDIR=/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-b5240a0d/tmp python3 -B SCRIPT
```

SCRIPT là đường dẫn tuyệt đối dưới thư mục này. Mỗi lần tối đa 2 worker test và 1 phép đo độc lập.

| SCRIPT | rc | bằng chứng |
|---|---:|---|
| focused.py | 0 | 54/54: 15 ca, 14 mutant, 20 đối chứng, 5 màu nền khớp; focused.jsonl |
| quet_env_2.py candidate/ops | 0 | 48/48 giữ D8.neo, rc từng lượt 0; quet-env.log; chỉ đổi worker 5 thành 2 |
| provenance_repro.py | 0 | 20/20 khớp kỳ vọng A/B, có tái hiện lỗi; provenance-repro.jsonl |
| preserve_history.py | 0 | 27/27 khớp kỳ vọng A/B, có 9 kết cục sai ở r3; preserve-history.jsonl |
| object_edges.py | 0 | 10/10; object-edges.jsonl |

Mã thoát 0 của hai script phản chứng có nghĩa tái hiện được khác biệt, KHÔNG phải sản phẩm hết lỗi.
provenance_repro: guard ở neo xác minh resolve-git-dir với absolute-git-dir. Bỏ guard là mutant đã chạy; 4/4 trường hợp riêng bị gỡ sai. Bốn đối chứng hợp lệ qua: thường, Unicode, separate gitdir, linked worktree.
preserve_history: giữ ba biến có giá trị an toàn trong fixture phục hồi 9/9 hành vi nền. Bỏ phần giữ biến (r3) làm sai 9/9. Đây là bằng chứng định hướng, không là bản vá hoàn chỉnh để áp vào production.
Hai lần đầu dựng preserve_history sai đối số packet/dot/lease, harness rc1; log riêng initial-error/second-error. Đã sửa riêng harness rồi chạy lại; không tính hai lần ấy vào pass.

gates.jsonl ghi đầy đủ command/rc/output: diff --check, Ruff F no-cache trên hai tệp, doctrine-scan, adr-song đều rc0. Không chạy Ruff pin/probe contract.
Không chạy trọn T2, T3 trên snapshot đầy đủ của phép đo kho thật, Windows T4/T5 hoặc CI. Không dùng log do-dac.txt làm kết quả tự chạy.

## Giới hạn quan sát

Sandbox workspace-write; kho nguồn được giữ read-only bằng phạm vi thao tác, không tự khai là mount chỉ đọc. Snapshot so HEAD/tree, status gồm ignored/untracked, diff/index và hash byte của ignored launcher.cpython-313.pyc có sẵn. Không có delta tại hai mốc không chứng minh chưa từng ghi rồi hoàn nguyên. Không kiểm danh tính reviewer/executor qua mạng hoặc model/effort serving.

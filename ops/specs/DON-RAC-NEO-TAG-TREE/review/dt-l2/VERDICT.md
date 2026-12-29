VERDICT: changes_requested

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/1ec1377f/ket-qua.json). Lệnh `packet_loop.py kiem-verdict … --truoc …/dac_ta-1.json` trả **rc=0, HỢP LỆ**.

Review đặc tả r2, không phải approval mã thi công:

- HEAD: `9fd475377a0531658b2300c799115d08db5f32aa`
- Tree: `634f8065527af8b473287866c69a38bd070e7` — giá trị đầy đủ được ghi dưới đây.
- Tree đầy đủ: `634f8065527af8b473287377866c69a38bd070e7`
- Băm đặc tả: `f139a407fd33b0a8efbf17588c2cf0c39af81377f072f32154b1cbebde3c7399`
- Reviewer: `provider=codex`, `model_family=openai`, `execution_surface=codex_service`, `transport=machine`. Model/effort phục vụ thực tế không đo độc lập.
- Môi trường: Linux, Python 3.13.18, Git 2.43.0. Bản thử và phép đo nằm trong `nhap/review-2140-r2`.

**Bảng lớp**

“Số chỗ” đếm mục hợp đồng, hàm hoặc nhóm kiểm được liệt kê ngay dưới bảng.

| class_slug | Bất biến | Số chỗ | Finding | Trạng thái | Mức mở cao nhất |
|---|---|---:|---|---|---|
| `neo-hop-dong-doi-tuong` | Hợp đồng phải phân biệt bảo toàn đối tượng với bảo toàn tên ref. | 8 | C01 | Mở | P3 |
| `neo-nguon-ref-may-chu` | Bằng chứng neo chỉ đến từ heads/tags máy chủ. | 9 | — | Đóng | — |
| `oracle-dot-bien-dung-nguyen-nhan` | Lỗi vô can không được tính là giết đột biến đúng nguyên nhân. | 9 | C03 | Mở | P2 |
| `neo-thu-thap-head-ref` | Tập đối tượng cần bảo vệ không bỏ sót ref riêng của thư mục bị gỡ. | 5 | C04 | Mở | P3 |
| `tag-khong-commit-khong-dung` | Tag hợp lệ trỏ tree/blob không làm dừng cả lượt. | 5 | — | Sạch | — |
| `b1-guong-va-kho-hong` | B1 dùng gương đã đồng bộ và khai đúng hệ quả bỏ đọc đối tượng cục bộ. | 5 | — | Sạch trong phạm vi đo | — |
| `tham-quyen-ke-thua-va-nen` | Phạm vi, authority, kế thừa và Windows phù hợp ADR. | 7 | — | Sạch về hợp đồng | — |

Phạm vi đã quét:

- **Đối tượng:** bất biến §2, B1, B2, “Hệ quả chủ ý”, `neo_may_chu`, `_tag_neo`, `m13n1`, `m13n2`.
- **Nguồn ref:** B1, B4, `dung_guong`, `TienDo._ref`, `TienDo.nam_tron`, `neo_may_chu`, `xu_ly_nhanh_cuc_bo`, `m13n3`, `m13n4`.
- **Oracle:** §6, `Kho.chay`, `chay_may`, `_may_neo`, `chay_ca`, `phan_hang`, `chay_dot_bien`, `DOT_BIEN`, `TU_KIEM`.
- **Thu thập:** §2 “Không đổi”, `neo_may_chu`, `lenh_may`, `xu_ly_git`, nhóm ca m12/m13/m15.
- **Tag không phải commit:** B3, `TienDo.__init__`, `_tag_commit`, `neo_may_chu`, `lenh_may`.
- **Gương/kho hỏng:** B1 và “Khác biệt nhỏ”, `dung_guong`, `neo_may_chu`, `xu_ly_git`, `sao_luu_git`.
- **Quy trình:** §3, §6, §7, §8, §9, classifier và nhóm ADR được giao.

**Windows:** M3 bước 1 không khớp: đây không phải làn lưu trữ M8. Bước 2 khớp vì đặc tả khai `windows: required` tại dòng 11. Dừng ở bước 2: **required**; không áp dụng bước miễn tài liệu.

**C03 — P2 — `oracle-dot-bien-dung-nguyen-nhan`: chứa SHA chưa chứng minh lỗi phát sinh tại chốt đang đo.**

Chỗ trong đặc tả: [r2:81](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE-r2.md:81). Bản thử thực hiện đúng quy tắc này tại [patch:67](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE/ban-thu-r2.patch:67).

Đã tiêm `Dung(3, "UNRELATED_IO_BEFORE_NEO " + SHA_tag)` vào đầu `xu_ly_git`, trước khi gọi `neo_may_chu`. Trên kho Git thật, cả m13n1 và m13n2 đều bị chấm **GIET**, dù lỗi chưa đi tới chốt neo. Xem [extra_probes.jsonl:5](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r2/extra_probes.jsonl:5).

Bốn đối chứng mới chỉ kiểm lỗi không chứa SHA. Chúng chưa bảo đảm lời khai “đúng lý do”. Khác lượt trước, r2 đã đưa chính quy tắc nhận diện yếu này vào đặc tả; làm đúng đặc tả vẫn phân hạng sai, nên xếp **P2**.

Đề xuất sửa tập trung tại §6 và `_may_neo`: nhận diện lỗi đích bằng dấu hiệu cụ thể của lỗi B3, gồm loại lỗi và đối tượng; các lỗi khác phải thành lỗi vô can. Thêm đối chứng có SHA trước chốt, đồng thời giữ đột biến `neo_khong_commit_thi_dung`.

Đã thử một bộ nhận diện cụ thể trong **bản test riêng**: hai lỗi vô can chuyển thành `TIN_DUNG_GIA`, còn `neo_khong_commit_thi_dung` và `neo_boc_tag_ve_commit` vẫn là `GIET`; driver **rc=0**. [Bằng chứng A/B](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r2/oracle_ab.jsonl:1). Khi vá cần tránh nhận diện quá hẹp làm bỏ sót chính lỗi B3 cần bắt.

**C01 — P3 — `neo-hop-dong-doi-tuong`: mô tả mới hứa giữ cả những tag nhẹ mà B1/B2 cho phép gỡ.**

Chỗ trong đặc tả: [r2:46](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE-r2.md:46): clone còn giữ tag mà máy chủ đã xoá hoặc dời “nay bị giữ”.

Phản chứng: tạo tag nhẹ `removed` trỏ commit `master`, clone, rồi xoá tag trên máy chủ. Commit vẫn được `master` giữ. `may --ap-dung` trả **rc=0**, ghi `da_lam` và gỡ clone. [extra_probes.jsonl:4](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r2/extra_probes.jsonl:4).

Hành vi này đúng B1/B2; câu mô tả hệ quả quá rộng. Lỗi mất đối tượng annotated tag của lượt trước đã sửa.

Đề xuất sửa câu này thành “giữ khi đối tượng đích không còn được neo theo B1/B2”, phân biệt rõ tên tag với đối tượng tag. Ca đối chứng cần giữ cả hai phía: tag nhẹ trỏ commit đã neo được gỡ; annotated tag riêng bị giữ. Đột biến quay lại bóc annotated tag về commit phải làm phía thứ hai đỏ. Không đổi B1/B2 chỉ để khớp câu mô tả, vì sẽ giữ thừa clone.

**C04 — P3 — `neo-thu-thap-head-ref`: worktree liên kết có ref riêng bị bỏ sót.**

Chỗ trong đặc tả: [r2:44](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE-r2.md:44). Mã nền tại [don_rac.py:544](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:544) chỉ gom HEAD và nhánh checkout của worktree.

Đã đo ba namespace: `refs/worktree/*`, `refs/bisect/*`, `refs/rewritten/*`. Mỗi ref giữ commit riêng chưa có trên máy chủ, HEAD đã neo. Cả nền và r2 đều trả `neo=True`; lệnh gỡ worktree với **rc=0**, không sao lưu, làm mất ref riêng. Object vẫn còn trong kho đối tượng chung tại thời điểm đo; không kết luận object đã bị xoá ngay. Đối chứng `refs/stash` chung vẫn còn nguyên. [worktree_matrix.jsonl:1](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r2/worktree_matrix.jsonl:1).

Xếp **P3** vì đây là lỗi nền trong cách thu thập mà đặc tả chủ ý giữ nguyên, không phải hồi quy B1/B2.

Đề xuất làm rõ ngoại lệ ở §2/§10 hoặc đưa việc xử lý vào phạm vi revision tiếp theo. Nếu sửa, tập trung tại phần gom ref của `neo_may_chu`: xét ref riêng của worktree, không kéo toàn bộ ref chung vào. Ca khoá gồm ba namespace trên và đối chứng stash chung; đột biến trở lại “chỉ HEAD/nhánh checkout” phải làm đỏ. Rủi ro là giữ thừa worktree vì dữ liệu thuộc kho chung.

**ĐỐI CHIẾU LƯỢT TRƯỚC**

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| C01 | **VÁ SINH LỖI MỚI** | Tag chú thích riêng và tag lồng đều được giữ: [probe.jsonl:7](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r2/probe.jsonl:7). Lỗi dữ liệu cũ đã sửa; câu hệ quả mới tại dòng 46 sai với tag nhẹ, còn P3. |
| C02 | **ĐÃ VÁ THẬT** | Ref dư trong gương không còn neo clone; `origin/master` cục bộ sai không còn làm xoá nhánh riêng: [probe.jsonl:5](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r2/probe.jsonl:5). Hai đột biến quay lại hành vi cũ đều `GIET`. |
| C03 | **VÁ HỜ** | Bốn lỗi không chứa SHA được phân hạng đúng, nhưng hai lỗi vô can có SHA vẫn thành `GIET`; phản chứng và đối chứng A/B nêu trên. |

**Đã kiểm và sạch**

- **99/99 ca**, **11/11 đột biến nhắm đích** và **11/11 đối chứng có sẵn** đạt. Bốn m13n trên nền đều đỏ bằng tín hiệu chốt, **rc=3**.
- HEAD rời, stash, tag lồng riêng, tracking ref riêng, notes, replace, HEAD riêng của worktree và clone nông có commit riêng đều được giữ đúng.
- Commit tổ tiên chỉ được tag máy chủ giữ vẫn neo được. Tag tree/blob không làm dừng lượt; clone thứ hai được xử lý.
- Tag máy chủ bị xoá/dời được đồng bộ. Tag lớp trong chỉ được tag lớp ngoài giữ bị giữ thừa đúng chủ ý.
- Thiếu đối tượng tag cục bộ đã có trên máy chủ: B1 cho qua. Thiếu HEAD: chốt sau dừng **rc=3**, clone còn nguyên.
- `git diff --check`, Ruff F, `doctrine-scan`, `adr-song`: **passed, rc=0**. Patch đúng hai tệp, **89 dòng thêm**; classifier trả `sensitive`.
- E4 khai chạm, E5 khai không chạm phù hợp ADR-0067/D9. §9 không phải kế nhiệm sau dừng cứng; lịch sử ba lớp lượt trước được giữ.
- T5 có điều kiện đỏ cụ thể, nhưng phải đối chiếu từng clone với dữ liệu riêng đã đo; tổng `3/15` và rc=0 không đủ làm oracle.

Lệnh, mã thoát và kết quả được lưu trong [execution.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r2/execution.json) và [checks.jsonl](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r2/checks.jsonl).

**Không đo được**

Toàn bộ 254 đột biến, T3 trên clone đầy đủ kho thật, Windows T4/T5 và CI: **not_run trong phiên này**. Không nâng log được cung cấp thành bằng chứng độc lập.

Script kiểm kho hỏng phiên bản đầu trả **rc=1** vì chưa bắt ngoại lệ nền; bản thứ hai ghi nhận ngoại lệ đúng và chạy đủ. Kết quả đầu không được tính pass.

HEAD/tree cuối không đổi, diff/index rỗng, không có tệp untracked mới. Có cache ignored mang thời gian trước phiên; không có băm đầu phiên để khẳng định bất biến byte của cache.

KET_LUAN: changes_requested

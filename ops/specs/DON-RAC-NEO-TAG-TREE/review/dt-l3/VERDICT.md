VERDICT: changes_requested

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/6c93f526/ket-qua.json). `packet_loop.py kiem-verdict … --truoc …/dac_ta-2.json` trả **rc=0, HỢP LỆ**. Còn **C03 P2** và **C05 P3**.

Review đặc tả r3, neo tại:

- HEAD: `057d9b7580663156002cadf90d17a3f02531de24`
- Tree: `31ff94104d7d0af30fc6072fc8cd3855e13b538d`
- SHA-256 đặc tả: `0c3a2ee3d62252fc2cae0b3d7e44ff6193627cafac7729c01a511b41565e0de2`
- Reviewer: `codex`, họ `openai`, `execution_surface=codex_service`, `transport=machine`, run `6c93f526`. Model/effort phục vụ không đo độc lập.
- Môi trường: Linux, Python 3.13.18, Git 2.43.0; sandbox `workspace-write`. Phép thử và hiện vật nằm trong `nhap/review-2140-r3`.

**Bảng lớp**

“Số chỗ” đếm mục hợp đồng, hàm hoặc nhóm kiểm liệt kê dưới bảng.

| class_slug | Bất biến | Số chỗ | Finding | Trạng thái | Mức mở cao nhất |
|---|---|---:|---|---|---|
| `neo-hop-dong-doi-tuong` | Bảo toàn đối tượng, phân biệt với tên ref. | 9 | C01 đã đóng | Đóng | — |
| `neo-nguon-ref-may-chu` | Bằng chứng neo phải phản ánh lịch sử thật của máy chủ. | 12 | C05 | Tái mở | P3 |
| `oracle-dot-bien-dung-nguyen-nhan` | Lỗi vô can không được tính là giết đúng nguyên nhân. | 12 | C03 | Mở | P2 |
| `neo-thu-thap-head-ref` | Không bỏ sót ref riêng bị mất theo thư mục. | 7 | C04 đã đóng | Đóng | — |
| `tag-khong-commit-khong-dung` | Tag tree/blob hợp lệ không làm dừng lượt. | 5 | — | Sạch | — |
| `b1-guong-va-kho-hong` | Khai đúng hệ quả B1 khi đối tượng cục bộ hỏng. | 5 | — | Sạch trong phạm vi đo | — |
| `tham-quyen-ke-thua-va-nen` | Phạm vi, authority, kế thừa và Windows phù hợp ADR. | 7 | — | Sạch về hợp đồng | — |

Phạm vi đã quét:

- **Đối tượng:** bất biến §2, B1, B2, hệ quả chủ ý; `neo_may_chu`, `_tag_neo`, m13n1, m13n2, m13n5.
- **Nguồn:** B1, B4, §9; `dung_guong`, `_ref`, `_tag_commit`, `nam_tron`, `chung_minh_land`, `neo_may_chu`, `xu_ly_nhanh_cuc_bo`, m13n3, m13n4.
- **Oracle:** §6; `Kho.chay`, `chay_may`, `_may_neo`, `_tag_neo`, m13n3, m13n6, `chay_ca`, `phan_hang`, `chay_dot_bien`, `DOT_BIEN`, `TU_KIEM`.
- **Thu thập:** B5, ngoại phạm vi; `neo_may_chu`, `lenh_may`, `xu_ly_git`, nhóm m12/m13, m13n6.
- **Tag:** B3; `TienDo.__init__`, `_tag_commit`, `neo_may_chu`, `lenh_may`.
- **Kho hỏng:** “Khác biệt nhỏ”; `dung_guong`, `neo_may_chu`, `xu_ly_git`, `sao_luu_git`.
- **Quy trình:** §3, §6–§9; classifier và nhóm ADR được giao.

**Windows:** M3 bước 1 không khớp vì không thuộc làn lưu trữ M8. Bước 2 khớp bởi đặc tả khai `windows: required` tại dòng 11. Dừng ở bước 2: **required**.

**C03 — P2 — `oracle-dot-bien-dung-nguyen-nhan`: vị trí hàm vẫn chưa chứng minh nguyên nhân.**

Chỗ trong đặc tả: [r3:89](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE-r3.md:89), đối chứng tại dòng 90. Bản thử thực hiện quy tắc ấy tại [patch:66](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE/ban-thu-r3.patch:66).

Đã chạy hai loại lỗi vô can ngay trước bước đọc ref gương trong `neo_may_chu`:

1. Chỉ ném `Dung` khi clone đã có tag.
2. Chỉ ném `Dung` khi `td.a.ap_dung=True`, không phụ thuộc loại đối tượng.

Cả hai đều vượt đối chứng chạy khô trước khi thêm tag. Khi chạy thật, wrapper đánh dấu mọi `Dung` thoát khỏi hàm, nên **cả m13n1 và m13n2 đều chấm `GIET`**: bốn kết quả sai. [Bằng chứng và cặp neo/thay đã chạy](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r3/oracle-probes.jsonl:1). Lệnh `python3 oracle_probes.py` trả **rc=0**.

Cùng lớp còn một biểu hiện ở bản thử: [patch:121](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE/ban-thu-r3.patch:121) dùng `bang()` cho đối chứng m13n3. Tiêm lỗi khiến `con_moi` luôn đúng thì clone bị giữ bởi `D8.tuoi` **trước khi xoá nhánh máy chủ**, nhưng vẫn bị chấm `GIET`. [Bằng chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r3/oracle-probes.jsonl:5). Biểu hiện riêng này thuộc P3 vì dòng 90 của đặc tả đã yêu cầu đúng.

**Đề xuất vá cả lớp:** sửa §6 và oracle chung để ghi nhận thao tác/đối tượng đang kiểm cùng kết quả phân loại hoặc bóc tag; chỉ phát tín hiệu chốt khi chứng minh lỗi thuộc quyết định B1–B3. `Dung` chung phải là lỗi vô can. Đối chứng cần cùng chế độ áp dụng; m13n3 phải ném `RuntimeError` khi tiền điều kiện không đạt.

Thêm bốn đối chứng lỗi có điều kiện trên và đối chứng `D8.tuoi`, đều phải thành `TIN_DUNG_GIA`; giữ các đột biến B3 thật ở hạng `GIET`. Rủi ro cần kiểm là nhận diện quá hẹp, làm bỏ sót lỗi B3 thật.

**C05 — P3 — `neo-nguon-ref-may-chu`: ref lọc đúng nhưng lịch sử gương vẫn bị thay thế.**

Chỗ trong đặc tả: [B4, r3:43](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE-r3.md:43), lời khai quét lớp tại dòng 127. Hai phép hỏi lịch sử trong bản thử ở [patch:36](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-NEO-TAG-TREE/ban-thu-r3.patch:36) và dòng 54.

`--branches --tags` chỉ chọn đầu ref; Git vẫn áp dụng `refs/replace` và `info/grafts`. `dung_guong` giữ lại hai dạng thay thế lịch sử này.

Đã dựng kho Git thật với hai nhánh phân kỳ, để lại lần lượt một replacement hoặc graft trong gương, rồi xoá nhánh cũ và thu gom đối tượng không còn được giữ trên máy chủ:

- Máy chủ **không còn đối tượng** của nhánh cũ.
- Gương vẫn tính `rev-list --count … = 0`.
- `may --ap-dung` trả **rc=0**, gỡ clone, xoá nhánh cục bộ và không tạo sao lưu.

[Bằng chứng hai biến thể](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r3/mirror-history-matrix.jsonl:1). Không kết luận đối tượng đã mất khỏi mọi bản sao: gương vẫn còn đối tượng.

**Xếp P3** vì B4 đã yêu cầu đúng; bản thử chưa thực hiện trọn yêu cầu.

**Đề xuất vá chung:** kiểm tính nguyên bản của lịch sử tại `dung_guong`, từ chối gương có replacement/graft trước khi dùng làm bằng chứng. Cách này cũng bao phủ các nơi dùng lịch sử chung như `nam_tron` và `chung_minh_land`, thay vì chỉ sửa hai biểu hiện.

Đã thử chốt này bằng wrapper trong phép đo riêng: hai gương bị thay thế dừng **rc=3**, clone và nhánh còn; gương sạch xử lý đúng, clone không có dữ liệu riêng được gỡ. Đột biến bỏ chốt phải tái hiện hai hành vi sai. [Đối chứng A/B](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r3/mirror-history-matrix.jsonl:2). Rủi ro là giữ thừa toàn lượt khi gương còn metadata chẩn đoán; cần khai rõ hành vi đó.

**ĐỐI CHIẾU LƯỢT TRƯỚC**

| Finding | Nhãn | Bằng chứng tự đo trên r3 |
|---|---|---|
| C01 | **ĐÃ VÁ THẬT** | m13n2 và m13n5 đạt; tag nhẹ có commit đã neo được gỡ, annotated tag riêng và tag lồng được giữ. [Ca](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r3/checks.jsonl:65), [đối tượng riêng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r3/probe.jsonl:7). |
| C03 | **VÁ HỜ** | Đối chứng có sẵn đạt, nhưng bốn lỗi vô can có điều kiện vẫn thành `GIET`, như phản chứng trên. |
| C04 | **ĐÃ VÁ THẬT** | Cả ba namespace riêng đều chuyển từ `baseline_neo=true` sang `candidate_neo=false`, worktree được giữ; stash chung vẫn tồn tại sau khi gỡ worktree. [Ma trận](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r3/worktree_matrix.jsonl:1). |

Đóng **2/3 lớp mở của lượt trước**. C05 tái mở lớp nguồn ref, không tính vào tử số. C03 xuất hiện lần thứ ba: áp ADR-0069 Q4, cần xét lại cách làm và mục sổ mới trước vòng vá tiếp. Nếu cần revision tiếp theo, áp đường thu hẹp hoặc tách của Q3.

**Đã kiểm và sạch**

- **Passed:** `python3 run_checks.py`, **rc=0**: 101/101 ca, 14/14 đột biến nhắm đích, 17/17 tự kiểm. [Kết quả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r3/checks-summary.json).
- T1 trên mã nền: năm ca đỏ bằng tín hiệu chốt **rc=3**; m13n5 **rc=0**, đúng màu dự kiến.
- HEAD rời, stash, tracking ref riêng, notes, replace cục bộ, HEAD riêng của worktree và clone nông có commit riêng đều được giữ. Clone có worktree liên kết được giữ bởi `D8.worktree`.
- Tag tree/blob, kể cả tag lồng trên máy chủ, không làm dừng lượt. Tag máy chủ bị xoá/dời được đồng bộ. Thiếu đối tượng tag cục bộ đã neo cho qua B1; thiếu HEAD khiến chốt sau dừng **rc=3**, clone còn. [Phép đo biên](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r3/edge-probes.jsonl:1).
- `git diff --check`, Ruff F, `doctrine-scan`, `adr-song`: **passed, rc=0**. Classifier trả `sensitive`; bản thử đúng hai tệp, 132 dòng thêm. [Lệnh và output](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r3/gates.jsonl:7).
- E4 khai chạm, E5 khai không chạm phù hợp ADR-0067. §9 `khong_ap_dung` phù hợp vì đây chưa phải packet kế nhiệm sau dừng cứng. T5 có điều kiện đỏ cụ thể; khi thi công phải đối chiếu từng clone, không chỉ tổng `3/15`.

**Không đo được**

- **Failed:** tính đúng nguyên nhân của oracle C03; hành vi bản thử trong hai tình huống C05.
- **Skipped:** không có trong tập phép đo đã chạy.
- **Not_run:** toàn bộ 257 đột biến; T3 với đầy đủ tập ref của phép đo kho thật; Windows T4/T5; CI. Log được cung cấp không được nâng thành bằng chứng tự đo.

Snapshot đầu/cuối của **20.730 tệp**, gồm ignored, khớp; HEAD/tree không đổi, diff và index rỗng. Đây là bằng chứng không có delta giữa hai mốc. [Đối chiếu snapshot](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2140-r3/snapshot-compare.json).

KET_LUAN: changes_requested

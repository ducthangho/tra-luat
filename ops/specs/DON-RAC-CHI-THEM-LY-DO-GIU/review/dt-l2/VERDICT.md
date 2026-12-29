VERDICT: changes_requested

Đã ghi [ket-qua.json](/tmp/claude-0/s/017973176297/scratchpad/rvc/runs/0f79cfc5/ket-qua.json). Lệnh `kiem-verdict … --truoc …/dac_ta-1.json` trả **rc=0, HỢP LỆ**. Còn **2 finding P2**.

Review tại HEAD `5ed42096b72e1193cc0629f3b7f7e248f628f2b6`, tree `20d2f2a6c9d84fc477060186076483f96f40d8d7`; băm đặc tả khớp yêu cầu. Reviewer: `codex / openai / codex_service / machine`. Môi trường: Linux, Python 3.13.18, Git 2.43.0. Kho nguồn giữ nguyên.

**Bảng lớp**

“Số chỗ” đếm các đơn vị được liệt kê trong [phạm vi kiểm](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0f79cfc5/pham-vi.md:1).

| class_slug | Bất biến | Số chỗ | Finding | Trạng thái | Mức mở |
|---|---|---:|---|---|---|
| `don-dieu-quyen-don-toan-luot` | Việc ứng viên làm là tập con của nền trên cả lượt. | 18 | C01 | Mở | P2 |
| `neo-nguon-ref-may-chu` | Các kiểm nguồn thực hiện đúng phạm vi K1–K8 khai báo. | 12 | — | Không finding riêng | — |
| `neo-hop-dong-doi-tuong` | Phân biệt đúng đối tượng, kiểu và namespace ref. | 9 | — | Sạch trong phạm vi đo | — |
| `oracle-dot-bien-dung-nguyen-nhan` | Thước nghiệm thu phát hiện đúng vi phạm P và lỗi không đo được. | 22 | C02 | Mở | P2 |
| `kho-khong-doc-duoc-va-bien-nhan` | Kho không đọc được có kết cục đúng hợp đồng. | 7 | — | Không finding riêng | — |
| `tuong-thich-kho-hop-le` | Đường hợp lệ ngoài hệ quả chủ ý giữ hành vi nền. | 9 | — | Linux sạch; Windows chưa đo | — |
| `pham-vi-tham-quyen-ke-thua` | Phạm vi, quyền và lịch sử lớp theo luật nguồn. | 8 | — | Không finding riêng | — |

**Windows:** ADR-0060 M3 bước 1 không khớp: đây không phải làn lưu trữ. Bước 2 khớp vì đặc tả khai `windows: required`. Dừng tại bước 2: **required**; T5/T6 chưa đo.

**ĐỐI CHIẾU LƯỢT TRƯỚC**

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| C01 | **VÁ HỜ** | Bốn biến thể cũ nay đều dừng rc=3 ở cả hai bản, giữ clone sau, nhánh và sao lưu; [script đối chiếu rc=0](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0f79cfc5/doi_chieu_c01.jsonl:1). Tuy nhiên, việc giữ một mục vẫn thay đổi trạng thái mà mục sau quan sát; các phản chứng dưới đây tiếp tục phá P. |
| C02 | **VÁ HỜ** | [T4a đạt 6/6, rc=0](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0f79cfc5/t4a.log:1): lỗi dựng ca và không có lời gọi đã bị bắt. Nhưng T4 vẫn báo đạt trên phản chứng K8 có hai lượt áp dụng cùng rc=0 và tập xoá khác nhau. |

**C01 — P2 — `don-dieu-quyen-don-toan-luot`**

Chỗ đặc tả: [P và luật đặt chỗ, dòng 27–30](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU-r2.md:27), cùng lời bảo đảm ở [§4:63](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU-r2.md:63).

Đặt kiểm sau chốt cuối **của từng mục** không bảo toàn hành vi **giữa các mục**. Khi K6 hoặc K8 giữ một đối tượng mà nền xoá, lệnh nền ở bước sau đọc một trạng thái khác.

Đã chạy bốn phản chứng bằng kho Git thật, khôi phục cùng trạng thái trước mỗi bản:

| Trạng thái | Mã nền | Bản thử r2 |
|---|---|---|
| `--goc-clone` lặp cùng gốc | Xoá `c1`, gặp lại nó thì dừng rc=3 | Giữ `c1`, chạy hết rc=0; xoá thêm `c2`, nhánh và sao lưu cũ |
| Hai gốc là alias của nhau | Như trên | Như trên |
| Gitdir của `c2` nằm trong `c1` | Xoá `c1`, không đọc được `c2`, dừng rc=3 | Giữ `c1`, tiếp tục xoá `c2`, nhánh và sao lưu |
| Nhánh cục bộ `origin/master` che remote-tracking ref đã cũ | Xoá `origin/master`, giữ `zzz`, rc=0 | K8 giữ `origin/master`, sau đó xoá `zzz`, rc=0 |

Bằng chứng: [gốc lặp/alias và đối chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0f79cfc5/phan_chung.jsonl:1), [gitdir phụ thuộc](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0f79cfc5/gitdir-phu-thuoc.jsonl:1), [K8](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0f79cfc5/phan_chung_k8.jsonl:1). Các script phản chứng đều rc=0.

Cơ chế nằm ở [vòng ứng viên](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:675) và [vòng xoá nhánh cục bộ](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py:796). Ca K8 không có ngoại lệ, lỗi sao lưu hay tác nhân đồng thời; giới hạn tại §10:129 không bao phủ nó.

**Đề xuất vá cả lớp:** sửa chính sách chung tại §2 và bộ điều phối lượt `may`: phương án bảo thủ là dừng mọi thao tác tiếp theo ngay khi K6/K7/K8 giữ khác nền. Chỉ cho tiếp tục khi chứng minh được các quyết định sau không phụ thuộc thay đổi trạng thái đó. Chỉ khử trùng gốc clone không đóng được lớp.

**Ca và đột biến:** giữ cả bốn biến thể cùng đối chứng không có phụ thuộc; kiểm tập thao tác thực tế. Đột biến đổi quyết định dừng toàn lượt thành `return`/`continue` cục bộ phải làm ca đỏ. Rủi ro của cách vá bảo thủ là dừng nhiều hơn, cần khai thành hệ quả chủ ý.

**C02 — P2 — `oracle-dot-bien-dung-nguyen-nhan`**

Chỗ đặc tả: [T4/T4a, dòng 99–100](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU-r2.md:99).

[T4:31](/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/specs/DON-RAC-CHI-THEM-LY-DO-GIU/do_don_dieu.py:31) luôn ép `ap=False`; dòng kế chỉ thu `se_lam`. Vì vậy nó không quan sát việc xoá mục trước làm thay đổi quyết định ở mục sau.

Trên chính phản chứng K8:

| Phép đo | Kết quả |
|---|---|
| T4 r2 nguyên bản | **rc=0**, `so=1`, `muc=1`, `vi_pham=[]` |
| Probe trong scratch: so hai lượt áp dụng, thu `da_lam`, vẫn khôi phục trạng thái | **rc=3**, phát hiện xoá thêm `zzz`; cả hai công cụ rc=0 |

[Bằng chứng xanh giả](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0f79cfc5/thu_thuoc_k8.jsonl:1) và [probe bắt vi phạm](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0f79cfc5/thu_thuoc_k8_applied.jsonl:1). Đây là thiếu phép đo cho tương tác trạng thái, vượt ngoài giới hạn “lỗi giữa chừng khi sao lưu” đã khai.

**Đề xuất vá cả lớp:** tập trung tại `do_don_dieu.py`: bổ sung phép so áp dụng thật trên fixture cô lập, phục hồi cùng trạng thái giữa hai bản; thu cả thao tác đã xảy ra khi lượt dừng không có biên nhận. Giữ kết quả chạy khô riêng.

**Ca và đột biến:** thêm ca K8 và các phụ thuộc thư mục của C01 vào phép thử thước. Đột biến ép lại `ap=False`/chỉ đọc `se_lam` phải bị phát hiện; phép thử hiện tại đã cho cặp **0 → 3**. Rủi ro cần kiểm là phục hồi fixture thiếu gitdir, symlink hoặc trạng thái GitHub giả, làm hai đầu vào khác nhau.

**Đã kiểm và sạch**

- T1 trên nền: tám ca đỏ đúng tín hiệu chốt; `r2162i` xanh.
- Ứng viên: **104/104 ca**, **19/19 đột biến mới**, **8/8 đối chứng mới** đạt; [runner rc=0](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0f79cfc5/do_ca.jsonl:1).
- T4 đầy đủ tái lập đúng số công bố: 104 ca, 146 cặp so, 200 mục, rc=0. Kết quả này không đóng C02.
- Sáu dạng kho hợp lệ trên Linux và chín tổ hợp ref riêng/tag/tree/blob đạt.
- Diff đúng hai tệp; mã sản phẩm **+64/−0**. `diff --check`, Ruff F không cache, `doctrine-scan`, `adr-song` đều rc=0.
- §8 khai E4/E5 phù hợp; §9 giữ lịch sử đúng. C02 lần này là lần xuất hiện thứ **4**, cần mục sổ `xet_lai_cach_lam` mới theo ADR-0069 Q4.

Lệnh đầy đủ, mã thoát và bằng chứng dương nằm trong [bảng bằng chứng](/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0f79cfc5/bang-chung.json:1).

**Không đo được**

- **Failed:** bất biến P và khả năng T4 phát hiện vi phạm áp dụng nêu trên.
- **Not_run:** 246 đột biến cũ, 7 tự kiểm cũ; Windows T5/T6; CI; xác thực thật; Ruff pin/probe.
- **Skipped:** không chủ động bỏ ca; harness không xuất trạng thái skipped riêng.
- Chưa đo mạng/ổ `subst`, thay đổi đồng thời, model/effort phục vụ bằng chứng độc lập, authority GitHub hoặc snapshot byte ignored đầu phiên.

KET_LUAN: changes_requested

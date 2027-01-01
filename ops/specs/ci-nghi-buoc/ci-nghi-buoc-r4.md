---
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
quy_trinh_ci: ADR-0072
cap_lease: ADR-0073
schema_version: 1
packet_id: ci-nghi-buoc
packet_issue: 2228
revision: 4
status: proposed
base_sha: d1e2a19f36d401211daef9b47b0bb0aa3f7c7157
ban_ma_sha256: 7be984ac1307e4e46d628b87b81ebf918345d1c5dfe38fe49762c0e338a2562d
spec_hash: null
review_class: sensitive
risk: sensitive
environment: local
depends_on: []
hinh_dang_ke_thua: khong_ap_dung
---

# [ci-nghi-buoc] Mười bước selftest của `gate` và `gate-ops` chỉ chạy khi PR chạm phần chúng kiểm (r4)

Bản r4 thay r3 (băm 0e7d0fa6, chủ kho duyệt 31-12-2026). Review mã lượt 1 (Antigravity) tìm ra một P2: danh sách mục cấp một so bằng tiền tố, nên tệp lạ ở gốc kho có tên bắt đầu giống tệp đã biết (ví dụ `.mcp.json.txt`) vẫn cho nghỉ bước, trái M2. r4 chỉ vá chỗ ấy, thêm một chốt nhỏ ở `y17`, và sửa hai câu khai F15, F16. Phạm vi, write set, bảng phụ thuộc và `ci.yml` không đổi.

## nguon_cap_viec

Chủ kho, 31-12-2026, 17:49 giờ Việt Nam, nói với phiên soạn đặc tả: "vậy em giả lại cho anh toàn bộ CI và self-test. Và đấy, cái nguyên tắc của anh, động vào đâu thì ta kiểm ở đấy. Ta không kiểm những thứ cố định mà chạy đi chạy lại không có gì thay đổi hết." Mục tiêu chủ kho nêu lúc 17:50: thời gian kiểm khoảng 10% thời gian một PR, "tới đến 10 phút là anh thấy kinh lắm rồi". Lúc 20:33 chủ kho nói thêm nguyên tắc ấy áp cho mọi bộ kiểm dài, kể cả bên trong từng bộ, và lúc 20:34, về lượt chạy đủ: "Một tuần một lần thôi." Hai ý sau thuộc các gói kế tiếp, xem mục 6.

Đây là lời chọn hướng. Duyệt băm, cấp lease và merge hỏi riêng.

## 1. Số đo nền (REST của Actions, đọc 31-12-2026, 10:55Z tới 11:35Z)

Đơn vị đếm là lượt `ci.yml` của PR, Ubuntu, xanh, từ 20-12 tới 31-12-2026: 189 lượt, trong đó 152 lượt đi đường đầy đủ (`day_du`), 37 lượt đi đường nhanh hồ sơ (`duong_nhanh`). "Phải chạy" là số lượt mà diff chạm bảng ở mục 3, tính bằng chính hàm của bản vá cộng luật ở M7.

| Nhóm | Bước trong `ci.yml` | Lượt đã chạy | Trung vị mỗi lượt | Phải chạy |
|---|---|---:|---:|---:|
| `phan_loai` | `ci-duong-nhanh selftest` | 189 | 980 giây | 59 |
| `lease` | `lease-publish selftest` | 152 | 689 giây | 78 |
| `eol` | `eol-policy selftest` | 152 | 358 giây | 16 |
| `bien_nhan` | `bien-nhan v2 selftest` | 189 | 348 giây | 41 |
| `tl` | `tl selftest (luot PR)` | 152 | 340 giây | 63 |
| `phat_hanh` | `bundled-fragment check`, `determinism-audit`, `golden-test`, `ci-phamvi selftest` | 152 | 202 giây | 15 |
| `vong_doi_gate` | `bo ca gate chay TRONG cgroup` | 152 | 80 giây | 13 |

Trên 152 lượt `day_du`, trung vị thời gian job (mô phỏng bằng thời lượng thật của từng bước, bỏ bước không phải chạy): `gate` từ 22,3 xuống 8,7 phút, `gate-ops` từ 36,6 xuống 12,9 phút. Tổng máy của 189 lượt: 50.606 xuống 45.017 phút, tức khoảng 30 phút máy mỗi lượt.

**Gói này một mình không rút thời gian chờ của PR**: trung vị vẫn 50,5 phút, vì `gate-registry` là job xong cuối. Khi gói `registry-chon-bo` cũng đã land thì trung vị chờ của 189 lượt là khoảng 27 phút có gói này, khoảng 38 phút nếu không có (bảng phụ thuộc của bản r3 gói ấy). Phần còn lại khi ấy là 8 mảnh `gate-cong-cu`, xem mục 6. Đây là mô phỏng, không phải cam kết.

## 2. muc_tieu

Bản vá đã viết sẵn và đóng băng ở `ban-ma-r4.patch` cạnh tệp này (`ban_ma_sha256` ở đầu tệp); người thi công áp nguyên văn. Tiền lệ: #2157. Đổi một dòng của bản vá thì phải ra revision mới.

- **M1. Bảng `NHOM_NGHI`** trong `ops/ci_duong_nhanh.py`: 7 nhóm, mỗi nhóm một danh sách tiền tố đường dẫn mà selftest của nhóm đọc (mục 3). `NGHI_CHUNG` là vùng chung: chạm `ci.yml`, `ops/cai_*`, `ops/ci_duong_nhanh.py` hay `ops/cong_cu.*` thì không nhóm nào được nghỉ.
- **M2. Hàm thuần `phan_loai_nghi(su_kien, doi, nhanh_dich, mac_dinh)`** trả `(giá trị, lý do)`. Giá trị là `,the,the,` các nhóm mà không tệp đổi nào chạm, theo thứ tự của bảng. Giá trị rỗng, tức chạy hết, khi: sự kiện khác `pull_request`; PR vào nhánh khác nhánh mặc định; diff rỗng, không đo được hay có đường dẫn lạ; chạm `NGHI_CHUNG`; hoặc chạm một mục cấp một chưa có trong `CAP_MOT_DA_BIET`, so bằng đúng cả tên (`.mcp.json.txt`, `requirements-dev.txt`, `VERSION_extra/` đều là lạ) (gói phát hành nhận tệp theo danh sách loại trừ, nên tệp hay thư mục mới ở gốc kho có thể vào gói). Luật nhánh đích giống `phan_loai_launcher` của #2151: check bắt buộc gắn với SHA, nên lượt của một PR vào nhánh khác không được thay lượt của PR vào `master`.
- **M3. Output `nghi`** của job `chuan-bi`, ghi sau `launcher`. Lỗi nội bộ của bộ phân loại hay bước phân loại không chạy thì output rỗng hoặc vắng, tức chạy hết. Cây có symlink treo ở bất kỳ đâu thì output cũng rỗng, vì ca `t82` của nhóm `lease` chép cả cây và đỏ với symlink ấy. Log của `chuan-bi` in một dòng `NGHI:` nêu nhóm nào nghỉ, nhóm nào chạy và vì tệp nào.
- **M4. Mười bước ở mục 1** thêm `!contains(needs.chuan-bi.outputs.nghi, ',<nhóm>,')` vào `if:`, nối bằng `&&` với điều kiện sẵn có. Không job nào đổi `if:` cấp job, không job nào biến mất: `gate` và `gate-ops` vẫn khởi động và báo kết quả ở mọi PR.
- **M5. Luật này không bao giờ làm bước nào nghỉ ở `push` và `workflow_dispatch`**, vì bước ở M7 chỉ chạy với `pull_request`. Mỗi merge có mã vẫn có một lượt đủ mười bước trừ `tl selftest (luot PR)`, bước vốn chỉ dành cho PR (lượt `push` có bước `tl selftest` riêng, không đổi). Đó là lớp bắt lỗi cho chỗ bảng khai thiếu. Đường nhanh hồ sơ (`che_do`, #674) giữ nguyên: merge chỉ có hồ sơ vẫn bỏ tám bước như hiện nay.
- **M6. Hai bước đang chạy ở cả PR chỉ có hồ sơ** (`ci-duong-nhanh selftest`, `bien-nhan v2 selftest`) cũng theo luật này.
- **M7. Mã PR vừa sửa không tự miễn cho chính nó.** Job `chuan-bi` có thêm bước shell `nguon-hai`, không đọc `ops/ci_duong_nhanh.py`: nó kiểm `HEAD^2` đúng là head của PR, diff khác rỗng, và diff không chạm `.github/workflows/ci.yml` hay `ops/ci_duong_nhanh*`. Đủ cả ba thì output cấp job `nghi` mới lấy giá trị của bộ phân loại; thiếu một thì rỗng. Vì vậy PR sửa bộ phân loại, bộ test của nó hay `ci.yml` luôn chạy đủ, kể cả khi bản sửa làm hỏng chính hàm phân loại.
- **M8. `gate` và `gate-ops` mỗi job in một dòng** nêu nhóm nào đang nghỉ (giá trị `nghi`; rỗng là chạy hết). Lý do từng nhóm in ở log của `chuan-bi`.

Các bước sau giữ nguyên, chạy ở mọi PR có mã: `G5 kiem ban ke cong cu + T1..T8` (có phép quét lời gọi `bash` trên cây thật), `py_compile`, `bien dich Python 3.11`, `eol-policy survey`, `doc-claims-check`, `workflow-audit`, `release-check`, `release-verify`, `release-bundle`, `idiom-ba-ten`, `pre-push`, `don-ref`, `don-nhanh`. Đó là phép kiểm trên chính nội dung PR, hoặc dưới 25 giây một bước.

## 3. Bảng phụ thuộc

Bảng đầy đủ nằm trong bản vá. "Nhóm gói" là `scripts/`, `references/`, `templates/`, `agents/`, `.github/checks/`, các tệp gói phát hành ở gốc kho, `.gitattributes`, `.gitignore`, `.editorconfig`, và bốn tài liệu gốc `AGENTS.md`, `CONTEXT.md`, `INSTALL.md`, `README.md`.

| Nhóm | Chạm một trong các đường này thì chạy |
|---|---|
| `phan_loai` | `ops/ci_duong_nhanh*`, `ops/lease_publish*`, `.github/workflows/`, `.claude/dev/packet_loop*`, `.claude/dev/launcher.py`, `.claude/dev/ci_dang_ky_test.py`, `ops/kiem_ho_so_land*`, `ops/land_evidence_nguon*`, `ops/cong_cu_test.py`, `ops/bash_nen.py`, `ops/bien_dich_py311.py`, `ops/specs/wp1448-r2/`, và ba hồ sơ mẫu ca `t56` đọc: `ops/reviews/wp461-review-1-codex-verdict*`, `ops/land/pr1614-wp1604*`, `ops/land/pr909-wp748*` |
| `bien_nhan` | `ops/bien_nhan_v2*`, `docs/PROTOCOL_DA_PHIEN.md`, `AGENTS.md`, `ops/KE_HOACH_THI_CONG_DA_PROVIDER.md`, `.claude/dev/launcher.py`, `ops/reviews/`, `ops/land/pr933-wp929-provenance/` |
| `lease` | `ops/lease_publish*`, `ops/chay_lease_publish_test.sh`, `ops/environment/`, `.github/workflows/`, `.claude/dev/launcher.py`, `.claude/dev/launcher_test.py`, `.claude/dev/packet_loop.py`, `ops/bien_nhan_v2.py`, `ops/bash_nen.py`, `ops/NO_KY_THUAT.md`, `AGENTS.md`, `docs/PROTOCOL_DA_PHIEN.md`, `ops/leases/`, `ops/reviews/`, `ops/prompts/`, `ops/specs/`, `ops/acceptance/wp1160-perf/` |
| `vong_doi_gate` | `.claude/dev/gate_lifecycle*` |
| `eol` | nhóm gói, `.githooks/` |
| `phat_hanh` | nhóm gói |
| `tl` | nhóm gói, `docs/`, `rasoat/`, `CLAUDE.md`, `.claude/agents/`, `.github/workflows/`, `.claude/dev/launcher.py`, `.claude/dev/packet_loop.py`, `ops/bash_nen.py`, `ops/bien_nhan_v2.py`, `ops/lease_publish*` |

Cách đo, bốn phép:

- **Cây cô lập (phép quyết định, A10):** `kiem-cay-co-lap.py` cạnh tệp này dựng một bản sao kho chỉ còn tệp nhóm khai cộng `NGHI_CHUNG`, giữ lịch sử Git, rồi chạy trọn selftest của nhóm. Phụ thuộc bị quên thì đỏ, kể cả khi selftest chỉ hỏi "tệp có tồn tại không".
- **Thời điểm đọc (atime):** đặt atime của mọi tệp về mốc cũ trên một bản sao kho, chạy selftest, lấy mọi tệp có atime mới.
- **Móc `open` của Python từng ca:** dùng cho `phan_loai`, vì vài ca của bộ này chép hay quét cả cây.
- **Đọc mã:** đường dẫn viết thẳng và `import` trong selftest và tệp đích.

Bốn điểm bảng cố ý không khai:

- (a) `phan_loai` chạy thử `kiem-re` trên cây thật nên đọc `ops/land/`, `ops/leases/`, `ops/reviews/`, `ops/prompts/`, `ops/specs/`. Dữ liệu ấy có cổng khác giữ: ở PR hồ sơ là chính bước `kiem-re`; ở PR có mã, `ops/land/` do `kiem_ho_so_land_test` và `land_evidence_nguon_test` trong `gate-registry` kiểm (gói `registry-chon-bo` vẫn khai `ops/land/` cho hai bộ ấy), bốn thư mục còn lại do nhóm `lease` kiểm.
- (b) `eol` và một số ca của `phan_loai`, `lease` chép cả cây để thử đột biến; nội dung tệp không liên quan không đổi kết quả. Ngoại lệ là symlink treo, đã chặn ở M3.
- (c) `.gitattributes` trong thư mục con chỉ được Git mở khi duyệt cây.
- (d) `ci-phamvi selftest` đòi vài mục gốc kho (`CLAUDE.md`, `docs/`, `ops/`...) phải tồn tại. Bước `ci_phamvi.py --kiem-bam` chạy ở mọi PR có mã kiểm đúng điều ấy.

## 4. Thử lại trên lịch sử

- **327 lượt `ci.yml` có kết luận xanh hoặc đỏ từ 20-12 tới 31-12-2026** (PR, push và dispatch): 7 lượt đỏ ở một trong mười bước này. Theo luật mới 5 lượt vẫn chạy đúng bước ấy. 2 lượt còn lại (52237927553, 51963964575) đỏ ở ca `t56` vì một lệnh con quá giờ, trong khi chính lệnh ấy (`doc-claims-check strict`) xanh ở job `gate` cùng lượt: báo động giả, không phải lỗi của PR.
- Không lượt nào đỏ vì chính thay đổi trong diff mà luật mới bỏ qua. Mẫu nhỏ, chỉ 5 lượt.

## 5. write_set

- `.github/workflows/ci.yml` (+39, −11)
- `ops/ci_duong_nhanh.py` (+49, −1)
- `ops/ci_duong_nhanh_test.py` (+212, −55)

Đo bằng `git diff --numstat` trên `base_sha`; tổng 300 dòng thêm, 3 tệp, trong trần của `ADR-0053`. Lease `ci-nghi-buoc-r3-g1` của chính gói này đang giữ ba tệp; lúc cấp lease mới phải đo lại. `registry-chon-bo` chỉ sửa `.claude/dev/ci_dang_ky_test.py`, không chung tệp với gói này; hai gói land trước sau thế nào cũng được.

## 6. ngoai_pham_vi

- **8 mảnh `gate-cong-cu` (165 phút máy mỗi lượt, mảnh chậm nhất trung vị 26 phút).** Điều kiện K2b của `kiem-merge` (`.claude/dev/packet_loop.py`, #1462) đòi 8 mảnh `success` trên đúng head; bỏ mảnh mà không đổi gì khác thì mọi PR có mã sẽ bị `kiem-merge` chặn. K2b có sẵn công tắc `TL_GIAM_G5_BO_MOI`, nhưng phiên cloud không đọc được công tắc ấy (403, ghi ở `ops/specs/wp1462-r1/RUNBOOK_CONG_TAC.md`). Đây là PR3 của kế hoạch nguồn r3, Mission #1172, và là gói kế tiếp, có đặc tả riêng.
- `gate-registry`: gói `registry-chon-bo`. `gate-nhanh-manh`: 7 phút máy, không nằm trên đường găng.
- #1721 (chạy `tl selftest` nhiều tiến trình): không trùng; sau gói này bước ấy chạy ở 63 trên 152 lượt. #1968, #1972 là gói đo, #999 là PR nháp chạy nhẹ: không gói nào sửa mười bước này.
- `ops/danh_gia_gate.py` gọi tay trên một lượt PR có bước nghỉ sẽ báo `not_measured: thieu buoc`. Đường tự động của nó chỉ đọc lượt `push`, nên không đổi.
- **Lượt đủ sau mỗi merge (`push`) vẫn còn ở gói này.** Chủ kho muốn lượt đủ chỉ chạy mỗi tuần một lần; bỏ lượt đủ sau merge phải sửa cả nơi đọc lượt ấy (`danh_gia_gate`, hồ sơ land) và gom mọi bộ vào lượt hằng tuần, nên là gói sau.
- **Chỉ chạy ca và đột biến liên quan bên trong một bộ:** gói sau.
- Lịch hằng tuần, ruleset, `launcher-windows.yml`: không đổi. PR gắn nhãn `windows` cũng nghỉ các bước ấy trên nhánh Windows, xem mục 8 điểm 7. Không thêm lượt hằng đêm.
- `.claude/dev/chay-cong-windows_test.ps1` ghim dấu vân các job của `ci.yml`. Không workflow nào gọi bộ này và #2157 đã đổi `ci.yml` mà không ghim lại, nên dấu vân của `gate` lệch từ trước. Gói này không sửa nó.

## 7. nghiem_thu

| # | Tiêu chí | Đỏ khi | Lúc chạy |
|---|---|---|---|
| A1 | `python ops/ci_duong_nhanh_test.py --mot-ca <ca>` cho mọi ca của bộ, gồm bốn ca mới `y17`, `tng1`, `tng2`, `tng3` | một ca rc khác 0 | trước review |
| A2 | Mọi đột biến của bộ (792, trong đó 27 cái mới tên `ng_*`) bị giết đúng ca đích. r3 đã chạy trọn 790; r4 chạy lại trước review những cái tên `ng_*` hay có ca đích `tng1`, `tng2`, `y17`, trọn bộ chạy ở `gate-ops` của PR (A6) | một đột biến sống hay bị giết sai lý do | trước review |
| A3 | `y17`: tập bước mang `nghi` trong `ci.yml` bằng đúng bảng viết tay của bộ test, và mọi tệp bước ấy gọi nằm trong nhóm của nó | sửa selftest mà selftest không chạy, thẻ gắn nhầm bước | trong A1 |
| A4 | `tng1`: từng tiền tố ở mục 3 đều kéo đúng nhóm chạy; mọi trường hợp fail-closed ở M2 trả rỗng. `tng2`: symlink treo thì rỗng. `tng3`: chạy thật thân shell của `nguon-hai` trên kho Git tạm, bảy tình huống | thiếu một tiền tố, hay một đường rò | trong A1 |
| A5 | `loi_g5_workflow`, `loi_gate_nhanh`, `loi_vung_thiet_lap`, `loi_env_registry`, `loi_ruff_ci`, `loi_ci_dispatch_windows`, `kiem` của `.claude/dev/ci_dang_ky_test.py` trên cây đã vá đều rỗng | có dòng lỗi | trước review |
| A6 | CI của chính PR (chạm `ci.yml` nên chạy hết): năm job bắt buộc xanh, log `chuan-bi` có `NGHI: khong nhom nao vi`, và `gate`, `gate-ops` in giá trị rỗng | thiếu dòng, hay job đỏ | sau khi đẩy, trước merge |
| A7 | `full_mutant_audit` (`ci-dot-bien-du.yml` gọi tay) xanh trên đúng SHA ứng viên, theo `ADR-0060` M9 vì diff chạm `ops/**/*.py` | thiếu lượt hoặc đỏ | sau khi đẩy, trước merge |
| A8 | Canary: PR đầu tiên sau land không chạm nhóm nào thì mười bước `skipped`, `gate` dưới 12 phút, `gate-ops` dưới 5 phút, cả hai xanh | bước vẫn chạy, hay job đỏ | sau land; tới lúc ấy là `chưa đo được` |
| A9 | Lượt `push` `master` có mã đầu tiên sau land: chín bước chạy, `tl selftest (luot PR)` `skipped` | một bước khác `skipped` | sau land |
| A10 | `python3 kiem-cay-co-lap.py <kho đã vá> <nhóm>` xanh cho cả bảy nhóm, trừ ngoại lệ khai tên ở `ket-qua-thu.md`; chạy lại nhóm `lease` với `--bo ops/bash_nen.py` thì có ca đỏ mới, so theo TÊN ca với cây đầy đủ (máy thiếu công cụ thì cây đầy đủ cũng có ca đỏ sẵn, không so mã thoát) | một ca chỉ đỏ trên cây cô lập mà không có trong ngoại lệ; hay cố ý bỏ một phụ thuộc mà không ca nào đỏ thêm | trước review |

Windows: `required` theo `ADR-0060` M3, trừ khi chủ kho tự miễn. Bước shell mới chỉ chạy ở `chuan-bi`, là job Ubuntu.

Kết quả trên bản vá ghi ở `ket-qua-thu.md` cạnh tệp này, để số đo không làm đổi băm.

## 8. Lệch protocol cần chủ kho duyệt cùng băm

Gói này xin lệch §10.1 ở các điểm dưới, chỉ cho bảy nhóm ở mục 3, theo nguyên tắc chủ kho nêu ở `nguon_cap_viec`. Tiền lệ: `packet_loop` (#1343) và `launcher` (#2151).

1. **Chạy bóng 2 tới 4 tuần trước khi bật bộ chọn:** thay bằng phép thử trên 327 lượt cũ (mục 4) và cây cô lập (A10).
2. **Đường dẫn chưa ánh xạ thì chạy đủ:** nay chỉ mục cấp một lạ kéo tất cả. Tệp trong thư mục đã biết mà không nhóm nào khai thì không kéo nhóm nào.
3. **Đổi security, workflow, runner, catalog, shared fixture hay trạng thái chung, release, manifest, package, EOL hay gate policy thì chạy đủ:** nay chỉ `NGHI_CHUNG` kéo tất cả; các tệp khác chỉ kéo nhóm khai chúng.
4. **`skipped` không phải evidence, phải có kết quả dương:** bước nghỉ hiện là `skipped` trong một job `success`. Thay cho kết quả dương là dòng lý do ở `chuan-bi` và dòng in ở hai job (M8); không có aggregator kiểm lại từng bước.
5. **Harness phải tách thành nhóm cô lập trước khi bật bộ chọn:** gói này chọn theo cả bước, mỗi bước là một tiến trình riêng; bên trong từng selftest chưa tách thêm.
6. **Chốt "bước gọi test của packet không bị bỏ" (`y09`, nợ Q6-i của #674)** được nới: `ci-duong-nhanh selftest` nay nghỉ khi PR không chạm phần nó kiểm. Chú thích trong `ci.yml` sửa theo.
7. **T3, chạy đủ selftest và release gate cho đúng SHA sắp land:** lượt CI của PR, tức lượt dùng làm bằng chứng land, nay có thể thiếu tới mười bước nghỉ. Các release gate (`release-check`, `release-verify`, `release-bundle`) vẫn chạy. Lượt đủ mười bước dời sang `push` ngay sau merge, và lượt ấy chỉ chạy Ubuntu: PR gắn nhãn `windows` mà nghỉ bước trên nhánh Windows thì không có lượt nào bù, muốn đủ phải gọi tay `ci.yml`.

Giữ nguyên, không lệch: T2 tại máy (theo `ADR-0072`); đổi chính bộ chọn thì chạy đủ (M7); bộ phân loại lỗi hay không đọc được thì chạy đủ (M3); T4, tức lượt `push` có mã trên `master`, chạy đủ (M5).

Hệ quả phải biết trước khi duyệt: nếu bảng khai thiếu một phụ thuộc thì PR gây lỗi vẫn xanh, và lỗi lộ ở lượt `push` ngay sau merge, tức `master` đỏ khoảng một giờ sau và phải có PR sửa. Người cố ý sửa `ci.yml` để bỏ bước thì vẫn bỏ được như hiện nay; lớp chặn việc ấy là review.

## luat_dung

- Trần và lớp lặp: `ADR-0069` Q2 tới Q4. Trần kích thước: `ADR-0053`.
- `master` đổi một trong ba tệp trước khi áp bản vá thì áp lại, chạy lại A1, A2, A5 và ra revision mới nếu bản vá không áp nguyên văn được.
- E2: thiếu quyền mở Issue, cấp lease hay merge thì dừng và hỏi, kèm băm và head.

## pham_vi_e

Chạm E5 (đổi cổng CI và lệch §10.1), nên chờ chủ kho duyệt băm.

## Hoàn tác

`git revert` một commit. Khẩn cấp: gọi tay `ci.yml` trên ref cần kiểm với `che_do=day_du` (chạy đủ, kể cả Windows).

## Mục riêng chờ chủ kho chọn, KHÔNG thuộc gói này

`ops/tool_manager/` có 11 tệp `test_*.py` mà không workflow hay sổ nào gọi, vì sổ chỉ tìm `*_test.py`. Gói này không thêm chúng vào CI. Chủ kho chọn sau, bằng một gói riêng: (1) thêm và chỉ chạy khi PR chạm `ops/tool_manager/`; hoặc (2) để như hiện nay.

## chua_do_duoc

- Thời lượng thật trên CI sau vá (A8, A9).
- Phép đo tệp đọc trên runner của GitHub: các phép ở mục 3 chạy trên máy cloud Linux không có `actionlint`, `shellcheck`, `pwsh`, nên ca cần ba công cụ ấy đỏ ở đó và có thể đọc thêm tệp.
- Windows.

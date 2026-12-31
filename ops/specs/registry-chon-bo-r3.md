---
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
quy_trinh_ci: ADR-0072
cap_lease: ADR-0073
schema_version: 1
packet_id: registry-chon-bo
packet_issue: null
revision: 3
status: proposed
base_sha: d5ed5b2e5dc880415ba2ba3fc8f3b46cfb74574e
spec_hash: null
review_class: sensitive
hinh_dang_ke_thua: khong_ap_dung
---

# [registry-chon-bo] `gate-registry` chỉ chạy bộ kiểm mà thay đổi chạm tới (r3)

`packet_issue` để trống vì Issue chưa mở; số Issue ghi ở lease và ở comment duyệt băm, không sửa tệp này.

## nguon_cap_viec

Chủ kho, 31-12-2026, 17:48 giờ Việt Nam, nói với phiên soạn đặc tả: "cái nguyên tắc của anh ấy là trong cái CI và trong các cái thứ self test các thứ chẳng hạn ấy, động vào cái gì thì ta sửa cái đấy. Chứ không thể nào có chuyện rằng là ta cứ kiểm tra nhưng không sửa cái gì thì ta vẫn kiểm tra." Trước đó chủ kho đồng ý cho bốn bộ Antigravity chỉ chạy khi PR sửa launcher hay phần gọi Antigravity, và thêm bộ DeepSeek.

Đây là lời chọn hướng. Duyệt băm, cấp lease và merge hỏi riêng.

## 1. Số đo nền (đo 31-12-2026, 10:46Z tới 11:20Z)

- Job `gate-registry (ubuntu-latest)` trên 19 lượt PR gần nhất có chạy sổ: trung vị 50 phút, là job kết thúc cuối cùng ở 18 trên 19 lượt. Nguồn: REST của Actions và dòng `CI_DANG_KY_THOI_GIAN` trong log.
- Sổ `MOI` có 29 bộ. Trung vị thời lượng: `don_rac_test` 2.304 giây, `cloud_agent_creds_test` 527, `gate_output_doi_chieu_test` 470, `land_evidence_nguon_test` 424, `ci_provenance_test` 387 (đã ở chế độ nhẹ), `llm_route_test` 276, `canh_tuoi_audit_test` 239, `doc_receipt_thu_hoi_test` 219, `agy_route_test` 218, `deepseek_ban_va_test` 191. Các bộ còn lại dưới 100 giây.
- `phan_chung()` (tự kiểm chính sổ) chạy song song với các bộ: 1.183 tới 2.613 giây ở 8 lượt có dòng `CI_DANG_KY_PHAN_CHUNG`. Bỏ hết 29 bộ mà vẫn chạy nó thì job còn khoảng 20 tới 44 phút, nên nó phải theo cùng nguyên tắc.
- Lượt đủ hằng tuần `ci-dot-bien-du.yml` không có biến diff nên chạy đủ 29 bộ (vòng đột biến của `nhanh_don_duoc_test` ở 8 job mảnh). Ba lượt lịch gần nhất (12, 19 và 26-12-2026) đều `success`.

## 2. muc_tieu

Mọi mục nằm trong `.claude/dev/ci_dang_ky_test.py`.

1. **Bảng `PHU_THUOC`**: mỗi bộ của `MOI` có đúng một mục, liệt kê tệp hay tiền tố (kết thúc bằng `/`) mà bộ mở trên cây đang kiểm. Chính bộ và tệp đích cùng tên (`X_test.py` và `X.py`) tự cộng. Nội dung bảng ở mục 3.
2. **`chon_bo(doi)`**: một bộ chạy khi và chỉ khi diff chạm phụ thuộc của nó hoặc chạm vùng chung hiện có (`_cham_vung` với `VUNG_CHUNG`: `ci.yml`, `requirements.txt`, `ops/cai_*`, `ops/cong_cu*`, tệp ở gốc kho ngoài `GOC_TAI_LIEU`). Diff rỗng, diff không đo được, hay bộ thiếu mục đều chạy.
3. **`can_phan_chung(doi)`**: `phan_chung()` chỉ chạy khi diff chạm sổ này, các tệp nó đọc (`PHU_THUOC_PHAN_CHUNG`) hoặc vùng chung; diff rỗng hay không đo được thì chạy. Tiền kiểm của `--chay` (đăng ký, hợp đồng workflow, Ruff, G5, băm job, bảng phụ thuộc) vẫn chạy ở mọi lượt, nên bộ mới quên đăng ký hoặc quên khai phụ thuộc vẫn làm job đỏ ngay ở PR ấy.
4. **`doc_diff_chon()`**: PR vào nhánh khác `master` coi như không đo được diff, tức chạy đủ. Lý do như `launcher` (#2151): K2 của `kiem-merge` lấy run mới nhất trên head, không lọc theo PR. Chỉ việc chọn bộ theo luật này; chế độ đủ hay nhẹ vẫn theo `doc_diff()`, nên PR ấy chạy đủ 29 bộ mà không chạy thêm vòng đột biến so với hiện nay. Đọc `GITHUB_BASE_REF` là biến mặc định của Actions nên `ci.yml` không đổi.
5. **`loi_phu_thuoc()`** nối vào tiền kiểm: bộ thiếu mục, mục thừa, hoặc đường không có trên cây đều ĐỎ.
6. **Nối vào `--chay`** qua `lap_lich()`: in đúng một dòng `CI_DANG_KY_CHON <bộ>: chay|bo_qua — <lý do>` cho từng bộ, một dòng cho `phan_chung`, một dòng tổng `chay=a bo_qua=b so=29`. `chay_moi` và `loi_json_thoi_gian` nhận tập đã chọn. Dòng cuối của log vẫn là `TỔNG: ĐẠT` hay `TỔNG: ĐỎ`, nên `ops/danh_gia_gate.py` đọc như cũ.
7. **Ca và đột biến** `ca_chon_bo`, `dot_bien_chon_bo` nối vào `phan_chung()`.

Chế độ đủ hay nhẹ của bốn bộ trong `NHE` giữ nguyên ở mọi loại PR: `ke_hoach()` không đổi, vẫn nhận `doc_diff()`, chỉ áp cho bộ được chọn. Hai chú thích cũ trong sổ nói `phan_chung` và ca nền "chạy mọi lượt" được sửa theo. Vùng đột biến của bốn bộ ấy nằm trọn trong mục `PHU_THUOC` tương ứng.

Luật áp cho cả `pull_request` và `push`. `doc_diff()` hiện có đã đòi `before` là tổ tiên của `after` khi `push`; không đạt thì chạy đủ. `workflow_dispatch` luôn chạy đủ.

## 3. Bảng phụ thuộc

Đường viết tắt: `PL` là `D/packet_loop.py` cùng `D/launcher.py` (tệp trước import tệp sau), `D/` là `.claude/dev/`, `W/` là `.github/workflows/`, `HD/` là `ops/specs/wp1460-r1/hop_dong/`, `CDK` là `.claude/dev/ci_dang_ky_test.py`. Không ghi lại chính bộ và tệp đích cùng tên.

| Bộ | Phụ thuộc thêm |
|---|---|
| `doc_receipt_thu_hoi_test` | `D/doc_receipt_thu_hoi_git.py`, `CDK`, `W/ops-thu-hoi-admission.yml`, `ops/lease_publish.py` |
| `agy_route_test` | `ops/cloud_agent_creds.py` |
| `launcher_agy_test` | `D/launcher.py`, `D/agy_route.py`, `ops/cloud_agent_creds.py`, `scripts/tl_core/agent_creds_id.py` |
| `launcher_agy_api_test` | `D/launcher.py`, `D/agy_route.py`, `ops/cloud_agent_creds.py` |
| `launcher_agy_run_test` | `D/launcher.py` |
| `mcp_github_doc_test` | `D/launcher.py` |
| `llm_route_test` | `scripts/docx_markup.py`, `scripts/tl_core/__init__.py`, `scripts/tl_core/ingest_engine.py` |
| `pretooluse_guard_test` | `scripts/` |
| `subagent_ghi_detect_test` | `.claude/settings.json` |
| `kiem_ho_so_land_test` | `ops/land/` |
| `codex_cloud_setup_test` | `ops/codex_cloud_setup.sh`, `ops/bash_nen.py` |
| `land_evidence_nguon_test` | `ops/gate_output_doi_chieu.py`, `ops/gate_output_doi_chieu_test.py`, `ops/land/`, `CDK` |
| `don_rac_test` | `ops/lease_publish.py`, `ops/don_rac_lich_windows.ps1`, `ops/bash_nen.py`, `PL`, `CDK`, `W/ops-don-rac-lich.yml` |
| `ci_provenance_test` | `CDK`, `ops/bash_nen.py`, `W/ops-do-workflow-definition.yml`, `W/ci-dot-bien-du.yml`, `W/launcher-windows.yml`, `W/ops-danh-gia-gate.yml`, `ops/specs/wp1473-r2.md`, `HD/` |
| `danh_gia_gate_test` | `CDK`, `W/`, `ops/ci_provenance.py`, `ops/gate_output_doi_chieu.py`, `ops/land/pr1378-wp1319-provenance/`, `ops/specs/wp1473-r2.md` |
| `cloud_agent_creds_test` | `.claude/hooks/session-start.sh`, `.claude/settings.json`, `ops/bash_nen.py`, `references/Code.2.21.2p.gs`, `references/Code.2.21.2q.gs`, `scripts/_fallback/gas.py`, `scripts/gas.py`, `scripts/gws_cred_store.py`, `scripts/tl.py`, `scripts/tl_gws.py`, `ops/specs/cloud-setup-p2b-wire-r2.md` |
| `gate_output_doi_chieu_test` | `ops/ci_provenance.py`, `ops/danh_gia_gate.py`, `ops/danh_gia_gate_test.py`, `ops/land_evidence_nguon_test.py`, `ops/land_evidence_nguon.py`, `D/packet_loop.py`, `ops/kiem_ho_so_land.py`, `CDK`, `ops/land/`, `ops/specs/wp1473-r2.md` |
| `canh_tuoi_audit_test` | `W/canh-tuoi-audit.yml`, `HD/` |
| `canh_do_lien_tiep_test` | `CDK`, `W/` |
| `deepseek_ban_va_test` | `ops/lease_publish.py`, `scripts/pkg_secret_scan.py`, `D/packet_loop.py` |
| `kiem_dong_wp_gate_test` | `PL`, `CDK` |
| `kiem_dong_wp_mo_lai_test` | `ops/kiem_dong_wp_gate.py`, `ops/kiem_dong_wp_gate_test.py`, `PL`, `CDK`, `W/ops-kiem-dong-wp.yml` |
| `wp1633_wire_control_test`, `chon_reviewer_test`, `gh_readback_test`, `mcp_gh_test`, `probe_mang_test`, `nhanh_don_duoc_test`, `kiem_nhan_hint_test` | không có |
| `phan_chung()` | `CDK`, `W/ci-dot-bien-du.yml`, `W/launcher-windows.yml`, `ops/bash_nen.py`, `HD/` |

Cách đo, bốn phép độc lập:

- **Theo dấu:** chạy bộ dưới `strace -f` (openat, execve, getdents64), lấy mọi tệp của kho được mở. Bộ nặng chỉ theo dấu 170 giây đầu, nên phép này một mình chưa đủ.
- **Đọc mã:** hằng đường dẫn trong bộ và trong tệp đích, để bắt chỗ phép theo dấu chưa đi tới.
- **Cây cô lập:** clone mà cây làm việc chỉ có phụ thuộc đã khai và vùng chung, chạy trọn bộ. Khai thiếu tệp thì bộ đỏ. Kết quả ở mục 7.
- **Quét chữ:** mọi chuỗi trong bộ và tệp đích trùng đường dẫn hay tên tệp của kho mà bảng không khai được đọc tay; chỗ còn lại đều là dữ liệu giả lập.

**Ràng buộc khi viết bảng:** khoá `ops/danh_gia_gate_test.py` và `ops/canh_do_lien_tiep_test.py` không được mở đầu dòng. Hai bộ ấy neo vào đúng một dòng bắt đầu bằng khoá của mình ở sổ `MOI`; thêm dòng thứ hai là đỏ.

Review đặc tả lượt 1 tìm ra bảy bộ khai thiếu ở r1, gồm cả phụ thuộc bắc cầu qua `packet_loop.py`. Lượt 2 tìm ra ràng buộc trên và điểm (đ). Bảng này đã bổ sung.

Bảng là mức tối thiểu. Người thi công được thêm phụ thuộc khi A6 hay review mã chỉ ra chỗ khai thiếu, và ghi vào bàn giao; thêm chỉ làm bộ chạy nhiều hơn. Bớt phụ thuộc hay đổi luật chọn thì phải ra revision mới.

Năm điểm bảng cố ý không khai: (a) `danh_gia_gate_test` gọi `kiem()` trên cây thật nên đọc danh sách `*_test.py`; phần ấy do tiền kiểm chạy mọi lượt phủ. (b) Vài bộ đọc đối tượng Git ở commit cố định (`git show`, `git archive`); đối tượng ấy bất biến. (c) `.gitignore` và `.gitattributes` ở gốc đã thuộc vùng chung; bản ở thư mục con chỉ được Git mở khi duyệt cây. (d) `t11` của `pretooluse_guard_test` chạy `ruff check … .` trên cả cây để chứng minh cờ ghi tệp có thật; kết quả của nó không phụ thuộc nội dung tệp nào. (đ) `land_evidence_nguon_test` (ca `c11`) đòi các tệp mà hồ sơ `ops/land/` trích dẫn còn tồn tại; nội dung của chúng không đổi kết quả. PR xoá hay đổi tên một tệp như vậy ngoài phụ thuộc đã khai thì lượt hằng tuần mới bắt.

## 4. Thử lại trên lịch sử (đo 11:15Z)

- **118 merge vào `master` từ 20-12-2026:** 111 lượt đi qua registry. Theo luật mới, 55 lượt không cần bộ nào, 8 lượt chạy đủ 29 bộ, 14 lượt cần `phan_chung()`. Mô phỏng N=2 bằng trung vị thời lượng ở mục 1: trung bình từ 48 xuống khoảng 16 phút một lượt, và 68 trên 111 lượt dưới 10 phút. 43 lượt còn lại đều chạm phụ thuộc của `don_rac_test`, bộ dài nhất. Đây là mô phỏng, không phải cam kết.
- **Riêng bốn bộ Antigravity và bộ DeepSeek:** bỏ năm bộ này chỉ rút khoảng 4,5 phút (3,4 tới 5,0) vì `don_rac_test` là đường găng.
- **14 lượt `gate-registry` đỏ từ 01-12-2026 còn đọc được:** 7 lượt đỏ do chính thay đổi trong diff, luật mới đều vẫn chạy đúng bộ ấy. 1 lượt do bộ chưa đăng ký, tiền kiểm vẫn bắt. 3 lượt đỏ không liên quan tới diff: luật mới bỏ qua hai lần #2209, còn lần tiến trình con còn sống của `kiem_dong_wp_gate_test` vẫn chạy vì diff ấy sửa `launcher.py`. 3 lượt là Windows hết giờ, không có bộ nào đỏ.

## 5. write_set

- `.claude/dev/ci_dang_ky_test.py` (bản thử: +174, −9 theo `git diff --numstat`; trong trần của `ADR-0053`).

Không lease nào còn hạn giữ tệp này (quét nhánh `ops/*-lease` lúc 11:16Z). PR #1652 và #1175 đang mở có chạm tệp; ai merge sau thì hoà lại. #2209 giữ `ops/don_rac_test.py`, không giao. #1963 P3 (đo chạy song song hai pha của sổ) chưa cấp lease; gói này đổi đầu vào của phép đo ấy nên nên land trước.

## 6. ngoai_pham_vi

- Các job khác của `ci.yml` (`gate`, `gate-ops`, `gate-cong-cu`, `gate-packet-loop`, `gate-nhanh-manh`): việc riêng.
- `ci.yml`, `ci-dot-bien-du.yml` và cài đặt check bắt buộc: không đổi. Job `gate-registry` vẫn khởi động và báo kết quả ở mọi PR.
- Thêm lượt chạy hằng đêm: chủ kho không yêu cầu.
- Rút ngắn `don_rac_test` khi nó thật sự phải chạy, và cắt đường bắc cầu `launcher.py` → `packet_loop.py` → `don_rac_test` (10 trên 43 lượt ở mục 4).
- Tự phát hiện bảng khai thiếu: gói kế nhiệm đề xuất là lượt hằng tuần chạy mỗi bộ trên cây cô lập như A6. Tới lúc đó việc khai đủ dựa vào review và lượt đủ hằng tuần.

## 7. nghiem_thu

| # | Tiêu chí | Đỏ khi | Lúc chạy |
|---|---|---|---|
| A1 | `ca_chon_bo`: đủ 19 ca đạt trên bản thật | bất kỳ ca nào đỏ | trước review |
| A2 | `dot_bien_chon_bo`: nền sạch và 12 đột biến, mỗi đột biến đỏ đúng tập ca đã khai | đột biến sống, đỏ lệch tập, hoặc không áp được | trước review |
| A3 | `--chay` với PR chỉ sửa `CONTEXT.md`: `chay=0 bo_qua=29 so=29`, `phan_chung: bo_qua`, dòng cuối `TỔNG: ĐẠT`, rc 0 | có bộ chạy, thiếu dòng, hay rc khác 0 | trước review |
| A4 | `--chay` với PR chỉ sửa `ops/deepseek_ban_va.py`: đúng một bộ chạy và đạt | số bộ khác 1 | trước review |
| A5 | PR vào nhánh khác `master`, và `workflow_dispatch`: đủ 29 bộ và `phan_chung` | có bộ `bo_qua` | trước review, bằng ca `nhanh-dich`, `lich-du`, `nhanh-khac-du-bo-giu-che-do` |
| A6 | Cây cô lập: mỗi bộ trong 29 bộ đạt mọi ca nền trên cây chỉ có phụ thuộc đã khai và vùng chung; bộ đọc sổ chạy trên sổ đã vá. Ba ngoại lệ: cây của `danh_gia_gate_test` có thêm mọi `*_test.py` (điểm (a) mục 3); cây của `land_evidence_nguon_test` có thêm tệp được trích dẫn (điểm (đ)); vòng đột biến không bắt buộc ở bốn bộ `NHE` và ở các bộ nặng, tệp kết quả ghi rõ bộ nào chưa chạy vòng ấy | bộ nào đỏ mà trên cây đầy đủ lại xanh | trước khi cấp lease |
| A7 | `phan_chung()` trọn bộ: `PHẢN CHỨNG: N/N đỏ đúng`, rc 0 | có `LỌT` hay hai số lệch | sau approve |
| A8 | Chín bộ đọc sổ này (`doc_receipt_thu_hoi`, `don_rac`, `ci_provenance`, `danh_gia_gate`, `canh_do_lien_tiep`, `gate_output_doi_chieu`, `land_evidence_nguon`, `kiem_dong_wp_gate`, `kiem_dong_wp_mo_lai`) xanh trên cây đã vá | bộ nào đỏ | sau approve |
| A9 | Canary: PR đầu tiên sau land không chạm phụ thuộc nào thì `gate-registry` dưới 5 phút và xanh | dài hơn hoặc đỏ | sau land, Dispatcher đọc log; tới lúc ấy là `chưa đo được` |
| A10 | Lượt `ci-dot-bien-du.yml` đầu tiên sau land: `chay=29 bo_qua=0`, `phan_chung: chay`, xanh | số khác 29 hoặc đỏ | sau land, gọi tay trên `master` ngay sau merge, không đợi lịch |
| A11 | `full_mutant_audit` (`ci-dot-bien-du.yml` gọi tay) xanh trên đúng SHA ứng viên, theo `ADR-0060` M9 vì diff chạm `.claude/dev/**`: `chay=29 bo_qua=0` | thiếu lượt hoặc đỏ | sau khi đẩy, trước merge |

Kết quả từng tiêu chí trên bản thử ghi ở tệp `ket-qua-thu.md` đi kèm đặc tả và đăng cùng băm trên Issue, để số đo không làm đổi băm.

PR mang gói này chạm chính sổ, nên `phan_chung()` và chín bộ đọc sổ sẽ chạy trên CI của nó.

## 8. Lệch protocol cần chủ kho duyệt cùng băm

Gói này xin lệch bốn điểm của §10.1, chỉ cho sổ `MOI` và `phan_chung()` của `gate-registry`, theo nguyên tắc chủ kho nêu ở `nguon_cap_viec`. Tiền lệ: #643, #647 và #651 đã cho bốn bộ bỏ vòng đột biến theo diff.

1. **Thời gian chạy bóng 2 tới 4 tuần trước khi bật bộ chọn:** thay bằng phép thử trên 118 merge và 14 lượt đỏ (mục 4).
2. **Đường dẫn chưa ánh xạ thì chạy đủ:** nay không kéo bộ nào chạy.
3. **Đổi workflow, security, shared fixture, EOL, gate policy hay chính bộ chọn thì chạy đủ:** nay chỉ chạy đủ khi chạm vùng chung (`ci.yml`, `requirements.txt`, `ops/cai_*`, `ops/cong_cu*`, tệp gốc kho). Các tệp khác thuộc nhóm ấy, kể cả runner, catalog, trạng thái chung và release, manifest hay package (ví dụ `scripts/tl_core/release.py`), chỉ kéo đúng bộ khai chúng; sửa chính sổ thì chạy `phan_chung()` và chín bộ đọc sổ.
4. **T3 và T4, chạy đủ khi land và trên `master`:** lượt PR dùng làm bằng chứng land và lượt `push` vào `master` đều chọn bộ theo diff. T2 không đổi: gọi `--chay` tại máy, không có biến diff, vẫn chạy đủ.

Hệ quả phải biết trước khi duyệt:

- Bảng khai thiếu một phụ thuộc, hoặc phiên bản công cụ trên runner đổi, thì lỗi lộ ở lượt hằng tuần (muộn nhất bảy ngày) hay ở PR kế tiếp chạm bộ ấy, không lộ ngay ở PR gây ra.
- `gate-registry` xanh ở commit mới nhất của `master` không chứng minh lượt đỏ trước đó đã được sửa: commit không chạm bộ đỏ thì không chạy lại bộ đỏ. Muốn biết, đọc lượt gần nhất có dòng `CI_DANG_KY_CHON <bộ>: chay`, hoặc lượt hằng tuần.

## luat_dung

- Trần và lớp lặp: `ADR-0069` Q2 tới Q4. Trần kích thước: `ADR-0053`.
- E2: thiếu quyền mở Issue, cấp lease hay merge thì dừng và hỏi, kèm băm và head.

## pham_vi_e

Chạm E4 và E5 (đổi cổng CI và lệch §10.1), nên chờ chủ kho duyệt băm.

## Hoàn tác

`git revert` một commit trên một tệp. Khẩn cấp: chạy `ci-dot-bien-du.yml` bằng tay trên ref cần kiểm để có lượt đủ mà không đổi mã.

## chua_do_duoc

- Thời lượng thật trên CI sau vá (A9, A10).
- Windows: cùng luật chọn, nhưng chưa chạy trên runner Windows.
- Lượt đỏ đã được chạy lại thành xanh không còn trong danh sách 14 lượt ở mục 4.

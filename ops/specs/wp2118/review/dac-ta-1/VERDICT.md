Thông tin lượt review:
- Vai trò: Reviewer độc lập, phiên mới chỉ đọc (review ĐẶC TẢ `wp2118` r1 lượt 1 — không phải review mã, không đòi có mã thi công).
- Danh tính: `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local`.
- Tác giả đặc tả: `openai` (Codex).
- `base_sha`: `70b62c38b9b7f78fd896bdbb399b8a793f141885`
- `reviewed_sha`: `bdacac1abe447b03322401d3142bf3817a8c3102`
- `tree`: `aed77d7e6b24330f6e6cf2aa86dc1ce0d18d8ba3`
- `spec_sha256`: `97ea705a3f154949efea2a9db3ca25982f3332c69842156e4bcfea910f06f61e`
- `review_class`: `sensitive` (khớp `ops/lease_publish.py` `_BANG_LOP` cho `.claude/dev/launcher.py`).

## Phân loại Windows theo đúng thứ tự ADR-0060 M3
1. Nhánh đặc tả hiện tại (`ops/specs/wp2118-r1.md`, 1 tệp `*.md`, +217/-0):
   - Bước 1 (làn lưu trữ M8): không khớp (`ops/specs/**` không thuộc làn lưu trữ).
   - Bước 2 (`required`): không khớp (chỉ chạm `*.md`, không chạm vùng mã/workflow, không khai `windows: required`).
   - Bước 3 (`not_required`): khớp (toàn bộ diff là `*.md` dưới `ops/specs/**`) ⇒ **`not_required`** (dừng tại bước 3).
2. Packet mã dự kiến (`.claude/dev/launcher.py`, `.claude/dev/launcher_test.py`):
   - Bước 1 (làn lưu trữ M8): không khớp.
   - Bước 2 (`required`): khớp (chạm `.claude/dev/**`) ⇒ **`required`** (dừng tại bước 2; `M9` `full_mutant_audit` cũng bắt buộc trước miễn).

## Đã tự đo vs chưa đo được
- **Đã tự đo (read-only trên bản sao clone)**:
  - `HEAD`, `HEAD^{tree}`, `git status --short` (sạch), `git diff --stat` (1 tệp, +217), `git diff --check` (`rc=0`), EOL `ops/specs/wp2118-r1.md` (17.364 byte, 0 CR, 217 LF).
  - SHA-256 của `ops/specs/wp2118-r1.md` và `spec.md` đều bằng `97ea705a3f154949efea2a9db3ca25982f3332c69842156e4bcfea910f06f61e`.
  - Ba phép đo OID land trên clone không shallow (`--is-shallow-repository` = `false`): `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` và `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` đều đạt (`cur=0`, `^1=128`, có mặt trong `rev-list --first-parent` của `B`); `tran_dung_som: ADR-0069` khớp Q1.
  - Đối chiếu mã nguồn thật tại `B`: `.claude/dev/agy_route.py`, `.claude/dev/launcher.py` (`lenh_run`, `lenh_status`, `lenh_stop`, `_ghi_so`, `ky_ban_ghi_luot`, `_quyet_dinh_agent`, `_kiem_lenh_agy_run`), `.claude/dev/packet_loop.py` (`_kiem_bang_chung_may`, `k4`, `k6`, `k7`, `_doc_mien_cong`, `_MIEN_RE`), `.githooks/duyet_truoc_push.py`, `ops/bien_nhan_v2.py`, `ops/lease_publish.py`, cấu trúc `@ca`/`DOT_BIEN` trong `.claude/dev/launcher_test.py`.
- **Không tự đo (chỉ đọc hồ sơ cung cấp hoặc ngoài khả năng phiên offline)**:
  - Kết quả 5 ca nền trong `evidence.txt` (`t23`, `t50`, `t51`, `r484_g8`, `r387_m2`) và bản trích trường `f85c31a9`/`face3432`: chỉ đọc, không chạy lại và không đọc log riêng.
  - Nội dung trực tiếp trên Issue `#2118`, comment `#1967#issuecomment-8143879438`, nguyên văn miễn cổng trên GitHub và phép quét 375 nhánh `ai-dang-giu`: chưa xác minh vì không có mạng.

## Findings

### F1 — `spec-agy-route-whitespace-ambiguity` — **P2**
- **Vị trí**: `ops/specs/wp2118-r1.md` §3 DNS mục 1 (dòng 109–110), §3 Hạn mức dòng 1–2 (dòng 117–119), và `nghiem_thu` A2 (dòng 154–159).
- **Cơ chế**: Đặc tả dùng bốn cụm `"không trắng"` (`tên nhóm không trắng`, `giá trị không trắng` cho `han_muc=` và `nguon_thu_tu=`, `phần sau không trắng`, `S không trắng`) nhưng không định nghĩa đó là *non-blank* (`bool(v.strip())`, cho phép dấu cách nội bộ) hay *không chứa whitespace* (`\S+`). Trong `.claude/dev/agy_route.py` thực tế trên `B`:
  - `NHOM_MAC_DINH = "Gemini Models"` (dòng 35) **chứa dấu cách**;
  - cả bốn giá trị `thu_tu_hieu_luc()` trả về (dòng 90, 94, 96, 97) — `"co --thu-tu"`, `f"tep {path}"`, `f"bien {BIEN_THU_TU}"`, `"mac dinh"` — đều **chứa dấu cách**;
  - dòng 531 in `agy_route: duong=sub nhom={nhom} han_muc={han_muc} nguon_thu_tu={nguon}`; dòng 527 in `agy_route: khong duong nao dung duoc truoc khi chay (thu tu {','.join(thu_tu)}, nguon: {nguon})`.
  Nếu bên thi công đọc `"không trắng"` thành `\S+`, cả hai nhãn `agy_bao_loi_dns` và `agy_bao_thieu_han_muc` sẽ từ chối 100% lượt chạy thật của `agy_route.py` (kể cả cấu hình mặc định `Gemini Models` / `mac dinh`), và rơi về `con_thoat_loi`. Ngay cả khi đọc thành `strip() != ""`, đặc tả vẫn chưa tách luật *token đơn không khoảng trắng* (`han_muc=`) với *chuỗi non-blank có thể chứa dấu cách nội bộ* (`nhom=`, `nguon_thu_tu=`, `S`, phần sau `het han muc: `), chưa chốt khoảng trắng thừa quanh dấu phân cách (vd `han_muc=0.5  nguon_thu_tu=...` hoặc va chạm đường dẫn chứa ` han_muc=`/` nguon_thu_tu=`). Đồng thời `A2` không bắt buộc fixture dương có dấu cách trong `nhom=`, `nguon_thu_tu=`, `S` nên bộ test có thể xanh giả dù gãy trên log thật.
- **Cách sửa toàn lớp**: Chuẩn hoá định nghĩa khoảng trắng cho mọi trường phân tích `agy_route:` ở §3 (ghi rõ trường nào là *non-blank, cho phép dấu cách ASCII bên trong*, trường nào là *token không chứa whitespace*; quy định dấu phân cách và xử lý fail-closed khi va chạm token ` han_muc=`/` nguon_thu_tu=` hoặc đệm thừa đầu/cuối). Bổ sung vào `A2` fixture dương theo đúng dạng `NHOM_MAC_DINH = "Gemini Models"` cùng đủ bốn dạng `nguon` (`mac dinh`, `co --thu-tu`, `bien TL_AGY_ORDER`, `tep <path có dấu cách>`), kèm fixture âm chỉ gồm khoảng trắng / đệm sai biên.

### F2 — `spec-json-and-line-boundary-precision` — **P3**
- **Vị trí**: `ops/specs/wp2118-r1.md` §3 DNS mục 2 (dòng 111–114).
- **Cơ chế**: Cụm `"Đúng tiền tố AGY_ERROR:  rồi một JSON object duy nhất"` chưa nói rõ có từ chối khoảng trắng ASCII dư trước `{` hoặc sau `}` trên cùng dòng hay không (`json.loads` mặc định chấp nhận). Cụm `"short_error phải là chuỗi một dòng"` chưa chốt chỉ cấm CR/LF hay cấm mọi ký tự tách dòng của Python `splitlines()` / Unicode (`\x0b`, `\x0c`, `\x1c`–`\x1e`, `\x85`, `\u2028`, `\u2029`).
- **Cách sửa toàn lớp**: Chốt rõ luật biên dòng và đệm khoảng trắng cho mọi giá trị có cấu trúc trích từ `stderr.log` (phần sau `AGY_ERROR: ` phải bắt đầu bằng `{` và kết thúc bằng `}` hay được phép đệm; định nghĩa tường minh tập ký tự cấm cho ràng buộc “một dòng”).

### F3 — `spec-signed-output-diff-wording` — **P3**
- **Vị trí**: `ops/specs/wp2118-r1.md` §4 (dòng 133–138).
- **Cơ chế**: Dòng 133–134 đòi gán `ly_do_dung` trước khi tính chữ ký cuối khi có khóa ký, nhưng dòng 137–138 lại ghi `"Giữ nguyên stdout JSON một tài liệu và status theo ID, chỉ cho phép giá trị ly_do_dung thay đổi trong miền."` Khi `khoa_ky` có mặt, `chu_ky` bắt buộc đổi theo `ly_do_dung` — câu tuyệt đối trên mâu thuẫn nhẹ với yêu cầu ký lại trong cùng mục và có thể làm test so diff nghiêm báo sai.
- **Cách sửa toàn lớp**: Trên toàn bộ §4 và `A3`, ghi thống nhất delta cho phép trên bản ghi/JSON/status theo ID là `{ly_do_dung}` khi không có khóa ký và `{ly_do_dung, chu_ky}` khi có `khoa_ky` (cộng dòng `ly do     :` sẵn có ở stdout thường).

### F4 — `spec-waiver-line-coverage` — **P3**
- **Vị trí**: `ops/specs/wp2118-r1.md` *Miễn cổng* (dòng 213–214).
- **Cơ chế**: Cú pháp `mien_cong: <HEAD40> K6,K7 — ...` và `mien_cong: <MERGE40> D2 — ...` khớp `_MIEN_RE` của `packet_loop.py` (dòng 3493). Tuy nhiên câu `"Ghi riêng miễn đo Windows."` không nêu rõ có dùng dòng máy đọc `windows: <HEAD40> mien` (`packet_loop.py` dòng 4012, dùng trong đo thô `k6` trước bước áp miễn `K6`) hay chỉ là câu ghi chú người đọc; tương tự chưa nói rõ không cần `full_mutant_audit: <HEAD40> mien` (`packet_loop.py` dòng 4024) vì đã dùng `mien_cong:` cho `K7`.
- **Cách sửa toàn lớp**: Trong mục *Miễn cổng*, mọi mốc/vế phụ được miễn nên ghi rõ chuỗi máy đọc chính xác (hoặc nói thẳng là không cần dòng cũ vì `mien_cong:` đã phủ).

## Bảng lớp

| Nhóm kiểm | `class_slug` | Số finding | Mức cao nhất mở | Trạng thái | Ghi chú |
|---|---|---:|---|---|---|
| Định danh | `spec-identity-ok` | 0 | — | sach | Khớp `B`, `T`, `tree`, `spec_sha256`, 3 phép đo OID `ADR-0053`/`0055`, `ADR-0069`, `sensitive`. |
| Tính khả thi / Ca phản chứng | `spec-agy-route-whitespace-ambiguity` | 1 | **P2** | mo | F1: mơ hồ `"không trắng"` đối nghịch giá trị có dấu cách thật trong `agy_route.py`; thiếu fixture `A2`. |
| Dữ liệu hỏng / Tính khả thi | `spec-json-and-line-boundary-precision` | 1 | **P3** | mo | F2: đệm khoảng trắng quanh JSON và tập ký tự của `"một dòng"`. |
| Luồng băm và ký / Tương thích consumer | `spec-signed-output-diff-wording` | 1 | **P3** | mo | F3: câu chỉ cho phép đổi `ly_do_dung` bỏ sót `chu_ky` khi có `khoa_ky`. |
| Ưu tiên trạng thái | `spec-state-precedence-ok` | 0 | — | sach | Khớp các nhánh thoát của `lenh_run` (bao gồm `tam.go()`/`trust_tam_chua_go`, `da_dung`, `bi_ngat`, `qua_han`, `ma_thoat` thật âm POSIX vs Windows). |
| Rò dữ liệu | `spec-data-leak-ok` | 0 | — | sach | Nhãn đóng ASCII, không nối log/JSON thô, không thông tin riêng trong spec. |
| Tương thích consumer | `spec-consumer-compat-ok` | 0 | — | sach | Khớp `_kiem_bang_chung_may`, `K4`, `duyet_truoc_push.py`, `ops/bien_nhan_v2.py`, `lenh_status` (ngoài lưu ý chữ ký ở F3). |
| Cổng và trần | `spec-waiver-line-coverage` | 1 | **P3** | mo | F4: làm rõ dòng `windows: <HEAD40> mien` vs `mien_cong:` `K6,K7`; lưu ý điều phối ghi `verdict_lop.v1` theo `ADR-0069` Q5. |

Tổng finding mở: **0 P0, 0 P1, 1 P2, 3 P3**. Chưa đạt điều kiện approve (còn 1 P2 mở là F1).

KET_LUAN: changes_requested

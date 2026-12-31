## 1. Xác minh đối tượng

| Mục | Giá trị đo được | Khớp prompt |
|---|---|---|
| `git rev-parse HEAD` | `4c5f338492503a135e327fb67462387790671d9a` | ✔ |
| `HEAD^{tree}` | `3d54490faffad5718bd8863d21119c115a7f4fb9` | ✔ |
| sha256 `ops/specs/wp2184-r1.md` | `5d2a609d…4347ec` | ✔ |
| Diff so với `f99f9a6` | 1 tệp (`ops/specs/wp2184-r1.md`, +167) | ✔ |

Tôi chỉ đọc repo, không sửa và không tạo tệp nào trong đó. Để kiểm thuật toán, tôi chép thuật toán M1 đúng như đặc tả mô tả ra một thư mục nháp ngoài repo (`%TEMP%\r2184`) và chạy trên các ca biên. Máy này có PyYAML 6.0.3, không phải 6.0.5.

## 2. Đánh giá M1–M3, A1–A4, Windows/M9

**M1, vị trí gắn chốt: đúng.**
- Chỉ ba chỗ gọi `_doc_yaml`: `lenh_check`, `lenh_body`, `lenh_kiem_github` (`ops/lease_publish.py:2803`, `:2823`, `:2829`).
- Workflow gọi `kiem-github`, rồi `check`, rồi `body`, cả ba qua `_doc_yaml`. Dòng đọc `packet_issue` bằng `yaml.safe_load` trần (`ops-publish-lease.yml:234`) chạy sau `check` nên không mở đường vòng.
- `ai-dang-giu` và `con-tro-treo` đi qua `_yaml_theo_blob` (`:854`), còn `t23` dùng `yaml.safe_load` trực tiếp (`lease_publish_test.py:1314`). Gắn chốt ở `_doc_yaml` không làm vỡ chúng. `t53` và `t258` cũng không bị ảnh hưởng, vì thuật toán không dùng `subprocess`.

**M1, thuật toán.** Chạy trên 315 lease của `ops/leases/`: không lỗi scan hay compose nào, đúng 2 vết trong `land_obligations` (wp1509-r2-g2, wp1509-r3-g3) và 23 vết ở trường khác, khớp số đặc tả khai ở §1.2.
- Mark của `yaml.scan` và `yaml.compose` khớp nhau trên CRLF, tiếng Việt nhiều dòng, flow nhiều dòng và mapping lồng.
- Năm ca prompt nêu đều không báo oan: chú thích sau khoá, `other: # trong`, flow có nháy `'x #7'`, URL `#2172`, anchor/alias.
- Các ca âm tính giả nêu ở F4.

**M2: đúng.** Mã thoát và danh sách `RC_*` khớp các dòng 44–52.

**M3, gác `spec_ref` ra ngoài phạm vi: lý do đứng được.**
- (1) Workflow chỉ checkout head được đẩy và `git fetch --no-tags origin "$MAC_DINH"` (dòng 105).
- (2) `t53` chạy `check` với `PATH` rỗng.
- Hai lý do này đủ. Lý do (3) trích tệp không có trên HEAD (xem F5).

**A1–A4: chưa đủ chặt.** Có fixture không phân tích được và có một đột biến tương đương (F1).

**Windows và M9:** kết quả `required` có thể đúng, nhưng căn cứ không theo thứ tự M3 (F2). Đoạn "quyền miễn cổng" cũng có vấn đề (F3).

**Metadata:** ba dòng khai đầu tệp đúng mẫu. Hai OID là commit có thật và trùng với 176 và 195 đặc tả khác. Đặc tả không chép con số trần nào của ADR-0053.

## 3. Các finding

**F1 · `nghiem_thu_khong_phan_biet_chot` · P2**

Cơ chế chung: một số ca nghiệm thu không thể phân biệt có chốt mới hay không có.

- (a) Fixture A1 `- {muc: dong #2172}` và fixture A2 `cam_tuyet_doi: [Khong cham #668]` bị **ParserError** ngay ở PyYAML. Trong flow trên một dòng, `#…` nuốt luôn dấu `}` hoặc `]`. Hai ca này rơi vào nhánh có sẵn "YAML hỏng" (rc 8). Vì vậy:
  - đột biến 1 (gỡ lời gọi chốt) không bị chúng giết;
  - yêu cầu "thông điệp nêu đường dẫn trường" không thể đạt trên hai ca này.
- (b) Đột biến 5 ("bỏ `not node.style`") là **đột biến tương đương**:
  - bảng ứng viên chỉ nhận `ScalarToken` có `plain=True`;
  - nhánh giá trị rỗng đòi tag null;
  - nên scalar có nháy không bao giờ khớp.
  - Đo: bản có đột biến cho đầu ra giống hệt bản gốc trên cả 25 ca. Yêu cầu "0 sống" của A4 vì thế không đạt được.

Hướng sửa cả lớp:
- Chỉ dùng fixture mà `yaml.safe_load` phân tích được; dạng flow phải viết nhiều dòng (`{muc: dong #2172\n}`, `[x #668\n]`).
- Thay đột biến 5 bằng một đột biến có răng, ví dụ bỏ điều kiện `tok.plain` hoặc bỏ điều kiện tag null.
- Kèm phép tự kiểm: mỗi ca dương phải đỏ khi gỡ lời gọi chốt (đột biến 1), và không được đỏ vì lỗi phân tích YAML có sẵn.

**F2 · `phan_loai_windows_sai_can_cu_m3` · P2**

Vị trí: §4. M3 bắt dừng ở bước đầu tiên khớp.
- Bước 1 (làn lưu trữ) không được xét.
- Bước 2 không có tiêu chí "tệp thuộc tập chạy trên runner Windows". `ops/*.py` không nằm trong danh sách đường dẫn của bước 2. Vế token chỉ khớp nếu diff tương lai có thêm dòng chứa `encoding=`, `subprocess`, `pathlib`…, điều này chưa chắc. Khối YAML cũng không có dòng `windows: required`, trong khi các đặc tả khác có (ví dụ `kiem-dong-wp-gate-a1-r1.md:13`). Nếu bản vá không chứa token nào, kết quả sẽ là `unknown`, và `unknown` chưa chốt thì chặn.
- M9 cũng nêu căn cứ "cổng đăng lease, sensitive" thay vì đúng luật "`ops/**/*.py`".

Hướng sửa: viết phân loại theo đúng bước 1→2→3→4 và thêm `windows: required` vào khối YAML. Ghi căn cứ M9 bằng chính luật `ops/**/*.py`.

**F3 · `mien_cong_dat_truoc_khong_neo` · P2**

Vị trí: §4, gạch đầu dòng thứ ba.
- Đặc tả dặn "ghi đúng dòng `mien_cong: <HEAD40> K6,K7 — …`" cho một HEAD chưa tồn tại, viện "kế hoạch CI bản sửa 2" mà không trích nguồn (không comment, không neo).
- ADR-0060 mục *Quyền miễn của chủ kho*: chỉ chủ kho đăng; agent ghi hộ khi chủ kho nói rõ bước và neo trong phiên.
- Đặt sẵn lời miễn trong đặc tả thực chất là để executor tự miễn cho mình.

Hướng sửa: bỏ đoạn này, hoặc thay bằng con trỏ tới comment cụ thể của chủ kho kèm ghi rõ rằng dòng miễn do chủ kho (hoặc agent ghi hộ theo ADR-0067) đăng sau khi có HEAD.

**F4 · `am_tinh_gia_cu_phap_bien` · P3**

Đo được các ca lọt chốt:
- `- &a #2172 x` và `- !!str #2172 x` trong `land_obligations`, và `ghi_chu: &x #2172`: chú thích nằm sau token Anchor/Tag, mà hai loại token này không có trong bảng ứng viên. `!!str` rỗng còn mang tag str, không phải null.
- Khoá tường minh `? k #2172`: đặc tả cố ý không duyệt khoá.
- Alias `land_obligations: *b`: vì `da_tham` chỉ thăm mỗi nút một lần, nút chỉ được xét theo đường đi đầu tiên (`base.[0]`), nên Luật 1 không áp; chú thích dạng `# chữ` lọt.

Lời khai "mọi chú thích" của Luật 1 rộng hơn hành vi thực. Hướng sửa: thêm Anchor/Tag vào bảng ứng viên và khớp nút rỗng bằng `end_mark.index`; hoặc khai thẳng các miễn trừ này và thêm ca khoá hành vi.

**F5 · `can_cu_khong_khop_do` · P3**
- §M3(3) trích `ops/specs/wp2159-r1.md` và `ops/specs/wp2172.md`, nhưng cả hai **không có trên HEAD hay `origin/master`**.
- §M1.2 lập luận "không duyệt khoá, nhờ vậy `land_obligations: # …` không bị bắt oan" là sai cơ chế. Chú thích ấy nằm trong khoảng hở sau `ValueToken`, không sau scalar khoá, nên có duyệt khoá cũng không bị bắt.
- A1 đòi `land_obligations.[5]`, nhưng tag `luu-tru/ops/wp2172-r2-g1-lease` không có trong clone này, nên chỉ số đó **KHÔNG ĐO ĐƯỢC** ở đây.

Hướng sửa: neo mọi tệp trích dẫn theo băm hoặc ref, và sửa lại câu lập luận.

**F6 · `hanh_vi_bien_chua_khai` · P3**
- Đặc tả không nói `yaml.scan`/`yaml.compose` ném lỗi thì xử lý thế nào. Ví dụ: văn bản `CSafeLoader` nhận được mà `SafeLoader` từ chối, ngoài những dạng `_YAML_LECH` đã biết. Khi đó traceback thô thoát ra (rc ≠ 8), trái với chú thích ở `_doc_yaml`.
- Chốt mới chạy trước `_do_dau_da_dang`. Một lease **đã đăng** rồi bị sửa (ví dụ thêm bia mộ) mà còn vết `#<số>` sẽ ra rc 8 thay vì rc 9. Hướng chặn này nhất quán với luật #589, nhưng phải khai ra và khoá bằng ca test.

Hướng sửa: bọc lỗi thành `Chan(RC_NOI_DUNG)`, và khai thứ tự rc 8 so với rc 9 kèm một ca `r2184_*`.

## 4. Bảng lớp

| ID | class_slug | Mức | Trạng thái |
|---|---|---|---|
| F1 | `nghiem_thu_khong_phan_biet_chot` | P2 | mở |
| F2 | `phan_loai_windows_sai_can_cu_m3` | P2 | mở |
| F3 | `mien_cong_dat_truoc_khong_neo` | P2 | mở |
| F4 | `am_tinh_gia_cu_phap_bien` | P3 | mở |
| F5 | `can_cu_khong_khop_do` | P3 | mở |
| F6 | `hanh_vi_bien_chua_khai` | P3 | mở |

## 5. Phân loại Windows theo ADR-0060 M3

1. Làn lưu trữ (M8)? Không.
2. Đường dẫn: `ops/lease_publish.py` và `ops/lease_publish_test.py` không thuộc danh sách của bước 2. Token (`encoding=`, `subprocess`, `pathlib`…): chưa biết trước diff, nhưng gần như chắc có, vì ca test CLI dùng `chay(...)` và ghi fixture với `encoding="utf-8"`. Đặc tả không khai `windows: required`.
3. Không áp, vì có tệp `*.py`.
4. Không cần xét.

Reviewer chốt **`required`** (reviewer được nâng mức), kèm yêu cầu ghi dòng `windows: required` vào đặc tả (F2). M9: **`full_mutant_audit` bắt buộc**, vì diff chạm `ops/**/*.py`.

KET_LUAN: changes_requested

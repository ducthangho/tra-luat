tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
---
packet_id: agy-hai-che-do-b-api
packet_issue: 1808
revision: 1
review_class: sensitive
executor: codex
model: gpt-6.3-astra
model_family: openai
execution_surface: codex_service
transport: machine
environment: cloud
reviewer: google_antigravity
reviewer_model_family: gemini
reviewer_execution_surface: antigravity
reviewer_transport: machine/local
assurance_target: cross_approved
windows: required
full_mutant_audit: true
depends_on: [1807]
---

# agy-hai-che-do-b-api r1 — Doctor kiểm tra cấu hình API và hạn mức đăng nhập Google

## 1. Nguồn cấp việc và phép đo nền

`nguon_cap_viec` — [#1808](https://github.com/ducthangho/tra-luat/issues/1808) kế nhiệm [quyết định tách #1807](https://github.com/ducthangho/tra-luat/issues/1807#issuecomment-7882174239), mục 4 của [R4](https://github.com/ducthangho/tra-luat/blob/075b9db80a9810915b125acd8dad153bda998b8c/ops/specs/agy-hai-che-do-b-r4.md). #1807 đã đóng sau [M8](https://github.com/ducthangho/tra-luat/issues/1807#issuecomment-7900351359) và [D10](https://github.com/ducthangho/tra-luat/issues/1807#issuecomment-7900621047). Không lấy Q3, Q4 cũ về hạn mức và tệp .enc thay cho quyết định trong #1808.

Nền nghiệm thu dự kiến và mốc bắt đầu dự kiến là `30866b0807c382ffc6df4141e51f3938b1680bb0` (merge PR #1812). Ghi riêng mốc thực tế khi cấp lease theo §3.2.1. Không dịch nền để che diff. Các số đo dưới đây tại 03:34–03:37 UTC ngày 21-12-2026 trên nền này, phải đo lại theo L5 trước mỗi công bố.

- Classifier `ops/lease_publish.py` trả sensitive. Kho không shallow. Cả hai OID đầu tệp nằm trên first-parent master và là điểm thêm ADR tương ứng, tệp có ở commit và không có ở cha thứ nhất.
- Fetch toàn bộ heads rồi chạy `python3 ops/lease_publish.py ai-dang-giu --root . <tệp>` riêng từng đường dẫn mục 3. Lúc 03:34 UTC `launcher.py` có một người giữ `wp1803-r3-g4-codex` (hạn ghi 03:25:27 UTC ngày 22-12-2026, rc 11). Hai tệp kia đều không người giữ (rc 0). Trước khi xin lease cần đo được NGƯỜI_GIỮ 0 và rc 0 ở cả ba, không suy từ thời hạn.
- Hai mục agy hiện có trong KHA_NANG là antigravity (sub) và agy-thu-tu. Hai mục mới chưa có. `launcher_agy_test.py` cũ thay mọi phép đo trừ hai mục cũ bằng hàm giả và cấm hai tên mới tại San.doctor. Bộ nền qua 6/6 ca và giết 18/18 đột biến. t117 và từng t145–t148 chạy riêng với --lan 1 đều qua. doc-claims-check mục N13 trên nền không có cờ. Các kết quả này chưa chứng minh tính năng mới.
- `_ma_doctor([], [], True, [])` trả 0, thêm một mục chưa chứng minh thì trả 13. Vì vậy đưa hai chẩn đoán tuỳ chọn vào danh sách chặn sẽ làm thay đổi lối ra cũ ngay khi chưa kiểm sống.

[Quyết định riêng về executor](https://github.com/ducthangho/tra-luat/issues/1808#issuecomment-7900738308) đặt Codex và reviewer khác họ theo ADR-0045. Chưa cấp quyền ghi. Trước thi công, điều phối xác minh ngân sách ADR-0041 và thẩm quyền, ghi ngoại lệ sensitive do chủ kho ký trong lease đúng băm, kiểm check và đọc ngược bản công bố theo §4. Không kế thừa tỷ lệ, miễn cổng hay phê duyệt của #1807. Giữ human readback và M7 theo đúng SHA. Ghi model yêu cầu tách khỏi chứng cứ model phục vụ theo ADR-0065.

## 2. Hợp đồng hành vi

### 2.1. Hai chẩn đoán bổ sung

Hiển thị trong text và mảng JSON `kha_nang`. Giữ nguyên từng ký tự bản ghi antigravity cũ, các mỏ neo đột biến cũ, phép lọc khoá và cách ly bộ đệm của #1807. Không dùng kết quả CONG_CU hay bộ đệm sub cho hai chẩn đoán mới. Đặt chúng sau các phép đo khả năng cũ. Chỉ hai mục mới là thông tin bổ sung, không tham gia quyết định mã thoát hay ok, ok_kha_dung, thieu_bat_buoc, chua_xac_thuc, chua_chung_minh, kể cả khi hết ngân sách. Không nới danh sách trạng thái được coi là đã chứng minh. Cùng dữ liệu cũ phải cho cùng kết luận với và không có --doi-kha-dung. Không để nhãn mới khiến người đọc tưởng đã xác minh đường khác.

Dùng snapshot của doctor, không sửa env cha hoặc settings. Dùng bộ tìm agy của launcher, chọn đường dẫn cụ thể đầu tiên theo thứ tự của nó, không lấy lệnh tuỳ ý từ cấu hình thử nghiệm. Thiếu binary ⇒ THIEU. Có binary nhưng không nạp được agy_route cạnh launcher hoặc thiếu giao diện cần cho mục nào ⇒ mục ấy KHONG_DO_DUOC kèm lý do an toàn. Các mục khác tiếp tục. Không có --kiem-song, riêng hai mục mới không chạy lệnh con, không tải, giải mã hay truy cập mạng. Không hứa toàn bộ doctor ngoại tuyến vì CONG_CU và sub cũ vẫn có thể chạy models.

### 2.2. antigravity-api

- Dùng `agy_route.dung_env(env, "api")` để chọn nhánh trực tiếp. Có GEMINI_API_KEY sau chuẩn hoá nghĩa là TL_GEMINI_API_KEY khác trắng. Chỉ báo CO_CREDENTIAL, ghi nguồn TL_GEMINI_API_KEY, chưa kiểm sống. Không lấy GEMINI_API_KEY hay GOOGLE_API_KEY có sẵn làm bằng chứng. Không lấy biến thể chữ thường làm nguồn mới trên POSIX.
- Nếu không có đường trực tiếp, xét điều kiện của `scripts/tl_gws.py::cmd_agent_creds_exec`. Cần TL_MASTER_KEY có cấu hình, file ID hiệu lực từ `TL_AGENT_CREDS_FILEID or AGENT_CREDS_FILEID` và điểm vào scripts/tl.py trong kho. Dùng chính hằng của mô-đun cạnh scripts/tl.py, không chép ID, không gọi hàm giải mã hay kiểm độ mạnh đường ghi. Kiểm rỗng theo phép chọn nhánh của trình đọc, không cắt hay hiển thị giá trị. Nếu không xác định được nguồn mặc định khi cần ⇒ KHONG_DO_DUOC. Thiếu điều kiện ⇒ CHUA_XAC_THUC. Đủ ⇒ CO_CREDENTIAL kèm nguồn agent-creds-exec --gemini và ghi rõ chỉ đủ cấu hình, chưa xác nhận có khoá hợp lệ. Không dùng sự tồn tại, đọc hay ghi tệp tl_agent_creds.enc. Không để lỗi nhánh phụ làm hỏng đường trực tiếp.
- Khi --kiem-song và có cấu hình, chạy đúng một lần `[agy, "--settings", route.SETTINGS_API, "models"]` với env đường api, không shell. Nhánh trực tiếp chỉ mang GEMINI_API_KEY trong bộ ba tên khoá của A. Nhánh gián tiếp dùng env đã bỏ cả ba tên, thêm tiền tố `[sys.executable, <scripts/tl.py tuyệt đối>, "agent-creds-exec", "--gemini", "--"]` để trình có sẵn tự cấp khoá. Không bỏ --settings vì có thể đo nhầm phiên đăng nhập Google. Không gọi model sinh nội dung, không thử đường khác nếu lỗi.
- Chỉ rc 0 và stdout models có nội dung khác trắng ⇒ DUNG_DUOC. Không lấy stderr thông báo của wrapper làm bằng chứng. Lệnh trả rc khác 0 ⇒ giữ CO_CREDENTIAL kèm kiểm sống không thành công. Quá hạn, lỗi khởi chạy hoặc rc 0 thiếu bằng chứng ⇒ KHONG_DO_DUOC. Không đưa stdout, stderr, lỗi thô, URL, ID hay bí mật vào mô tả. Không in, ghi log, truyền qua argv hay đọc giá trị bí mật để chẩn đoán. Chỉ các hàm có sẵn thực hiện xử lý credential, không tạo bộ đọc mới.

### 2.3. agy-han-muc

Khi chưa kiểm sống trả CO_MAT và hướng dẫn thêm --kiem-song. Khi kiểm sống, gọi `agy_route.kiem_sub(agy, env, None)` một lần cho nhóm mặc định. Dùng đường sub đã bỏ ba khoá, models trước /usage. Không gọi /usage riêng, không gọi API. Không sao chép thuật toán chọn nhóm hoặc ngưỡng. Xét kết quả theo thứ tự sau.

1. Cấu hình hỏng, ngoại lệ, thiếu trường, nhóm không hợp lệ khi có số, hạn mức không đo được (kể cả dung=True với han_muc=KHONG_DO_DUOC), số không hữu hạn hoặc ngoài [0,1] ⇒ KHONG_DO_DUOC. Không in ly_do thô. Nếu models không xác nhận được sub thì cũng không biết hạn mức, trả KHONG_DO_DUOC, không suy là hết.
2. Với hạn mức số hợp lệ do hàm A trả dưới dạng chuỗi, nhóm mặc định Gemini Models và dung=False do bằng hoặc dưới sàn ⇒ CO_MAT kèm “het han muc”, nhóm và phần còn lại. Tôn trọng quyết định của A trước khi làm tròn chuỗi, không so lại giá trị đã làm tròn.
3. Cùng điều kiện với dung=True ⇒ DUNG_DUOC, tên nhóm và phần còn lại. Không lấy kết quả định tuyến tiếp tục dùng sub làm bằng chứng có số liệu.

Cả hai mục phải tôn trọng hạn chung `het_han` của doctor. Khi không còn thời gian thì không gọi thêm. Không mở rộng trần, không để cấu hình vô hạn, âm hoặc NaN dẫn tới treo. Mỗi lệnh sống có hạn hữu hạn, stdin đóng, không chờ EOF vô hạn. Nếu hàm A có hạn riêng dài hơn phần còn lại, bao phép đo bằng tiến trình có hạn theo ngân sách còn lại, dọn cây khi quá hạn và đợi thu hồi. Không thay biến toàn cục của A. Trên Windows dùng tệp tạm cho đầu ra có nguy cơ bị cháu giữ ống. Chỉ dùng nhãn và lý do đã kiểm soát.

## 3. write_set

- `.claude/dev/launcher.py`
- `.claude/dev/launcher_agy_test.py`
- `docs/GOI_AGENT_DA_NEN.md`

Đặc tả và biên nhận là hồ sơ riêng theo protocol §12(c).

## 4. ngoai_pham_vi

Không sửa agy_route.py, scripts/tl.py, scripts/tl_gws.py, trình quản lý credential, launcher_test.py, ci_dang_ky_test.py, CI, hook, cổng hoặc quyền. Không làm packet C, không sửa cài đặt cloud, thêm cờ hay đổi lựa chọn đường thực thi. Không thay đổi hành vi probe sub, agy-thu-tu, bảng CONG_CU hoặc bộ đệm cũ. Không chạy kiểm sống bằng tài khoản thật trong review và bộ tự kiểm.

## 5. muc_tieu

1. `.claude/dev/launcher.py` thêm antigravity-api theo §2.1–2.2.
2. `.claude/dev/launcher.py` thêm agy-han-muc theo §2.1 và §2.3.
3. `.claude/dev/launcher_agy_test.py` mở rộng ca kiểm thử và đột biến, giữ chốt cũ có hiệu lực.
4. `docs/GOI_AGENT_DA_NEN.md` giải thích bốn mục và giới hạn phép đo, phân biệt doctor với agy_route exec.

## 6. nghiem_thu

Nghiệm thu trên đúng head ứng viên và nền theo protocol §10, §12. Mỗi ca chạy với HOME, cấu hình, CLI và dữ liệu giả cô lập, không cần credential thật. Chỉ ghi tên biến, argv không bí mật, PID và kết quả so khớp trong tiến trình giả. Không đưa canary vào log lỗi. N12 là phép đo riêng của điều phối.

| ID và mục tiêu | Phép đo và kết quả bắt buộc | Phản chứng phải đỏ |
|---|---|---|
| N3 · 1,3 | Không kiểm sống. Có agy, thử khoá TL hợp lệ, trắng, vắng, chỉ khoá Google/Gemini ngoài TL, có và không .enc rỗng, master thiếu hoặc có, ID chỉ định hoặc mặc định, cả hai ID thiếu, cả hai nguồn đủ. So nhãn và nguồn theo §2.2. Không lệnh con hay truy cập mạng từ hai mục mới. | Bỏ ưu tiên TL, dùng tệp .enc, bỏ xét master, bỏ ID mặc định, cấp nhãn chỉ vì có ID hay gọi CLI sớm. |
| N4 · 1,3 | Với --kiem-song, dùng CLI giả và wrapper giả có nhật ký riêng. So toàn bộ argv và tập tên khoá, phân biệt biến không phải khoá. Nhánh trực tiếp xác nhận bằng canary, nhánh kia chỉ nhận khoá do wrapper giả cấp. Mỗi nhánh kiểm rc 0 có dữ liệu, rc khác 0, rc 0 chỉ khoảng trắng, stderr riêng, không gọi được và timeout. Thiếu cấu hình không được thử. | Bỏ --settings, đổi provider, sai tiền tố, trộn nguồn, dùng lại kết quả sub, coi stderr hay rc 0 trống là đủ, gọi hai lần hoặc tự chuyển đường sau lỗi. |
| N6 · 2,3 | Không cờ thì CO_MAT khi có agy, không chạy probe của mục. Có cờ thì đo bằng CLI giả qua hàm A, xác nhận models trước /usage, không có tên khoá kể cả biến thể. Kiểm 0, đúng sàn, lớn hơn sàn, nhóm mặc định, nhiều bucket, models lỗi không gọi /usage, /usage lỗi hoặc treo, JSON hỏng, thiếu nhóm, sai kiểu, NaN, cấu hình hỏng. Kiểm riêng kết quả dung=True nhưng han_muc=KHONG_DO_DUOC. | Đảo thứ tự, giữ khoá, bỏ đọc sàn, nâng nhãn chỉ dựa vào dung hoặc hạ lỗi đo thành hết hạn mức. |
| N7 · 1,2,3 | Giả lập không có agy, mất agy_route, thiếu từng hàm cần cho mục mới, hỏng nguồn ID mặc định. Kiểm cả hai chế độ và kết thúc doctor. Sub vẫn lọc khoá khi thiếu mô-đun, agy-thu-tu giữ nhãn #1807. | Thiếu CLI báo có cấu hình, một lỗi làm hỏng mục độc lập hoặc bỏ cơ chế dự phòng. |
| N8 · 1,2,3 | Chạy riêng t117, t145–t148 bằng `python3 .claude/dev/launcher_test.py --lap-ca <tên đầy đủ> --lan 1`, tất cả đạt. Chạy trọn launcher_test.py và --dot-bien trên cùng điều kiện hai SHA, so từng ID, không thêm đỏ hay đột biến sống. Đối chiếu nguyên văn các chuỗi cũ. | Đổi bản ghi antigravity, bỏ cách ly cache, trùng mỏ neo hoặc làm một ca cũ từ đạt thành lỗi. |
| N9 · 3 | Chạy `python3 .claude/dev/launcher_agy_test.py` và `python3 .claude/dev/ci_dang_ky_test.py`, rc 0. Đối chiếu số ca và số đột biến thật với một dòng tổng theo regex MOI sẵn có, UTF-8 kể cả PYTHONIOENCODING=ascii. Không thay regex. | Số 0, sai một cặp, thiếu đột biến hoặc thừa hậu tố. Mẫu là giao thức một dòng, kiểm fullmatch, không nối đoạn văn. |
| N10 · 1,2,3 | Doctor đầy đủ ở JSON và text. Giữ callable thật cho cả bốn mục trong San, đếm theo từng tên trong kha_nang trước khi chuyển thành dict. Cập nhật chốt cấm tên cũ, tách log lời gọi sub, API, hạn mức và CONG_CU. So với nền cả hai cờ độc lập và kết hợp, gồm hết ngân sách, chỉ lỗi ở hai mục mới và lỗi ở mục cũ. Không đổi mã thoát hoặc trạng thái tổng hợp của các mục cũ. Quét canary giả ở cả hai luồng và mọi đường lỗi. | Mất, trùng hoặc giả lập luôn hàm mới, làm sai rc 0/12/13, che lỗi cũ, bỏ phân nhánh hết giờ, lộ canary trong mô tả hay lỗi. |
| N11 · 3 | Giữ độ phủ các ca và đột biến cũ. Mỗi quyết định chính ở N3–N7 và N10 có đột biến chạy trên bản sao và tín hiệu TinHieuChotCa đúng ca, đúng điểm. Tách thời gian khởi động, mô phỏng chậm và treo, dọn mọi PID cả khi lỗi, không gọi API thật. | Ép một đột biến sống, sai tín hiệu, lỗi cú pháp, lỗi giàn, tiến trình con còn sống hoặc timeout hạ tầng mà vẫn báo đạt. |
| N12 · 1,2,3 | Điều phối Windows trên ASUS qua Desktop Commander theo ADR-0057–0059. Khoá hợp lệ, đúng SHA, có phiên Google và cấu hình TL. Chạy `python .claude/dev/launcher.py doctor --json` không --kiem-song. Đúng bốn tên mỗi tên một lần, sub DUNG_DUOC có nhãn sub, thứ tự khớp hàm A, API CO_CREDENTIAL nguồn TL, hạn mức CO_MAT chưa đo. Bộ kiểm che bí mật ở máy chỉ xuất kết luận. Cặp M3 cùng máy, cùng lệnh cho hai SHA phải gồm cả launcher, bộ agy và sổ CI. | Sai nhãn, lộ khoá, thiếu ID bắt buộc, thiếu báo cáo, thêm ca đỏ. Thiếu điều kiện thì KHÔNG ĐO ĐƯỢC, không ghi đạt. |
| N13 · 4 | Chạy `python3 scripts/tl.py doc-claims-check --path docs/GOI_AGENT_DA_NEN.md --strict --json`, rc 0 và không cờ. Đọc từng đoạn mục agy, so với hành vi thực của bốn tên, ví dụ có và không cờ, nguồn trực tiếp và gián tiếp, sàn, hết và không đo được. Giới hạn câu “KHÔNG gọi mạng” cạnh mục agy vào đúng mục anthropic-api. Phân biệt hành vi exec và doctor. | Xoá một tên, đổi hậu tố thành “có cấu hình là dùng được”, coi tệp .enc cục bộ là đủ, nói mọi probe đều ngoại tuyến hoặc nhầm không đo được với hết hạn mức. So nghĩa qua cả đoạn, đổi ngắt dòng hoặc viết số bằng chữ vẫn phải nhận ra. |

## 7. nang_tran

Rỗng. Ước tính ngày 21-12-2026 trước thi công, ba tệp sản phẩm, khoảng 370–430 dòng thêm. Đo lại bằng git diff --numstat trên phạm vi thật trước review. Nếu vượt kích thước, xử lý theo ADR-0053. Không tăng trần bốn trục ADR-0069. Dự kiến một lượt review đặc tả độc lập đầu tiên bằng Antigravity, không dùng Codex tự review. Công bố số đã dùng, dự trữ và giới hạn ở từng bước.

## 8. luat_dung

Áp protocol §4, §8, §12, ADR-0060/0062, ADR-0067, ADR-0068 và ADR-0069 Q2–Q6. E1 khi bế tắc sau khi xét lại, E2 khi thiếu tài nguyên hoặc quyền ngoài các trục dừng sớm, E3 khi bằng chứng đảo ngược chỉ đạo. Chờ lease theo §4. Dừng và tách hoặc thu hẹp theo Q3 khi chạm trần, không đặt thêm ngoại lệ. Review offline đúng SHA và bất biến §12(a) trước push. Mở PR nháp, M3 bắt buộc theo bước 2, M9 bắt buộc. Ghi nhận K1 bằng cách thử bộ đọc đặc tả canonical trên blob thật và đối chứng revision sai. Không dùng miễn K1/K6 của #1807.

## 9. pham_vi_e

Không đổi thẩm quyền hay cổng, không E5. Phạm vi soạn, review chỉ đọc và thi công giả lập không E4. Không cấp quyền đọc hoặc ghi bí mật. N12 là đo kiểm trên máy chủ kho, chỉ theo điều kiện đã cho phép. Nếu cần truy cập secrets, thay cấu hình thật, thực hiện hành động ngoài quyền hoặc không rõ E4/E5 thì dừng trước bước đó theo ADR-0067.

## 10. hinh_dang_ke_thua

Kiểm ngày 21-12-2026 trên [bảy biên nhận Q5 của #1807](https://github.com/ducthangho/tra-luat/tree/e2870892f154a69040b391869f53814ba0ad38b4/ops/specs/agy-hai-che-do-b/review/verdict_lop). Không lớp nào xuất hiện ở hai lượt không approve trở lên. Tập lớp phải mang số đếm hai theo Q3 rỗng. Không xoá lịch sử. Mỗi lớp dưới đây đã xuất hiện một lượt không approve ở packet cha.

- Đặc tả lượt 1. l2-thieu-tep-trong-write-set, quyet-dinh-q7a-khong-kha-thi, l3-n12-thieu-phep-do-do, l5-so-do-lease-da-troi. Đối chiếu mục 1, 3, N8 và N12.
- Đặc tả lượt 3. F1 q4-n3-sai-co-che-agent-creds → §2.2 và N3–N4. F2 q3-han-muc-nang-nhan-khong-do-duoc → §2.3 và N6. F3 l1-dem-muc-va-loi-import-mau-thuan → N7, N10. F4 luat-dung-mau-thuan-adr0069-va-adr0067 → mục 7–8. F5 executor-codex-sensitive-thieu-ngoai-le-adr0045 → mục 1. F6 l3-thieu-tieu-chi-va-nhanh-am → N3–N7 và N13. F7 n8-thieu-t148-trong-lenh-nham-dich → N8.
- Mã lượt 1. cli-gia-timeout-race-windows, stdout-utf8-phu-thuoc-tac-dung-phu-import, cam-tra-bo-dem-va-xac-minh-pid-mong → N8–N11. Giữ cách đo thời gian khởi động độc lập, kiểm tín hiệu lỗi hạ tầng và đợi PID kết thúc.

## 11. chua_do_duoc

Chưa có lease #1808, ứng viên, số dòng thật, bằng chứng hành vi mới, kết quả Windows, review mã hoặc CI. Quyết định executor không tự duyệt ngân sách hay băm. Trạng thái đóng băng theo hồ sơ Issue neo đúng băm. Review Antigravity ưu tiên subscription trước API theo chỉ thị chủ kho ngày 21-12-2026. Dùng thứ tự sub,api theo cơ chế của A và ghi đường thực chạy, không tự đổi cấu hình bền hoặc thử lại qua API sau khi lượt review đã bắt đầu.

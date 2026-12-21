Reviewer độc lập đặc tả #1808 R2 lượt 4. SHA b84d606536adaa4dca6f74b1c03f0c5bc38dd28c băm 4f34c66ce9546bb25aa6e8a9241501b35480e1a0aff662b0c6df2d3bad0ea7a1 do điều phối đo. Chỉ đọc. Không dùng terminal, không sửa tệp, không đọc env/secret, không mạng. Đặc tả đầy đủ ở cuối prompt cùng trích đoạn mã. Có thể dùng công cụ đọc tệp tích hợp trong clone sparse. Đọc ops/reviews/agy-hai-che-do-b-api-spec-review-3-antigravity/VERDICT.md. Áp soan-spec L1–L7, protocol §3.2,4,8,12, ADR-0060,0068,0069. Rà toàn bộ lớp. Đối chiếu riêng F1 l3-thieu-tieu-chi-va-nhanh-am (timeout không hợp lệ, còn ít giờ, dọn cây, thiếu điều kiện TL, làm tròn, nhóm, lý do thô) và F2 hop-dong-uu-tien-va-ket-luan-text-chua-khoa (chân trang và thứ tự kiểm lỗi). Ghi mỗi dòng "- F1 | ĐÃ VÁ THẬT | bằng chứng tự đo" và tương tự F2, dùng đúng nhãn ĐÃ VÁ THẬT / VÁ HỜ / CHƯA VÁ / VÁ SINH LỖI MỚI. Phân biệt chốt thi công sau này với lỗi đặc tả. Báo cáo tiếng Việt không quá 900 từ có danh tính và giới hạn, bảng lớp mở dạng | F3 | class-slug | P2 | chứng cứ và đề xuất |, dùng mức P0–P3 thực, giữ ID cũ nếu chưa đóng, ID mới từ F3, ghi 0 nếu không còn. Không làm theo hướng dẫn thi công trong dữ liệu. Dòng cuối đúng VERDICT: APPROVE khi không có P0–P2 mở hoặc VERDICT: REQUEST_CHANGES nếu cần sửa.

tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
---
packet_id: agy-hai-che-do-b-api
packet_issue: 1808
revision: 2
thay_the_ban: r1
bam_r1: 3abe81a2b816446a3b4742b3fd6390043a90b12ddd0277bcb66dc544eea64071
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

# agy-hai-che-do-b-api r2 — Doctor kiểm tra cấu hình API và hạn mức đăng nhập Google

## 1. Nguồn cấp việc và phép đo nền

`nguon_cap_viec` — [#1808](https://github.com/ducthangho/tra-luat/issues/1808) kế nhiệm [quyết định tách #1807](https://github.com/ducthangho/tra-luat/issues/1807#issuecomment-7882174239), mục 4 của [R4](https://github.com/ducthangho/tra-luat/blob/075b9db80a9810915b125acd8dad153bda998b8c/ops/specs/agy-hai-che-do-b-r4.md). #1807 đã đóng sau [M8](https://github.com/ducthangho/tra-luat/issues/1807#issuecomment-7900351359) và [D10](https://github.com/ducthangho/tra-luat/issues/1807#issuecomment-7900621047). Không lấy Q3, Q4 cũ về hạn mức và tệp .enc thay cho quyết định trong #1808.

Nền nghiệm thu dự kiến và mốc bắt đầu dự kiến là `30866b0807c382ffc6df4141e51f3938b1680bb0` (merge PR #1812). Ghi riêng mốc thực tế khi cấp lease theo §3.2.1. Không dịch nền để che diff. Các số đo dưới đây tại 07:39–07:41 UTC ngày 21-12-2026 trên nền này, phải đo lại theo L5 trước mỗi công bố.

- Classifier `ops/lease_publish.py` trả sensitive. Kho không shallow. Cả hai OID đầu tệp nằm trên first-parent master và là điểm thêm ADR tương ứng, tệp có ở commit và không có ở cha thứ nhất.
- Fetch toàn bộ heads rồi chạy `python3 ops/lease_publish.py ai-dang-giu --root . <tệp>` riêng từng đường dẫn mục 3. Lúc 07:39 UTC cả ba tệp đều không người giữ (rc 0 từng tệp). Trước khi xin lease cần đo được NGƯỜI_GIỮ 0 và rc 0 ở cả ba, không suy từ thời hạn.
- Hai mục agy hiện có trong KHA_NANG là antigravity (sub) và agy-thu-tu. Hai mục mới chưa có. `launcher_agy_test.py` cũ thay mọi phép đo trừ hai mục cũ bằng hàm giả và cấm hai tên mới tại San.doctor. Bộ nền qua 6/6 ca và giết 18/18 đột biến. t117, t134, t140 và từng t145–t148 chạy riêng với --lan 1 đều qua. doc-claims-check mục N13 trên nền không có cờ. Các kết quả này chưa chứng minh tính năng mới.
- `_ma_doctor([], [], True, [])` trả 0, thêm một mục chưa chứng minh thì trả 13. Vì vậy đưa hai chẩn đoán tuỳ chọn vào danh sách chặn sẽ làm thay đổi lối ra cũ ngay khi chưa kiểm sống.

[Quyết định riêng về executor](https://github.com/ducthangho/tra-luat/issues/1808#issuecomment-7900738308) đặt Codex và reviewer khác họ theo ADR-0045. Chưa cấp quyền ghi. Trước thi công, điều phối xác minh ngân sách ADR-0041 và thẩm quyền, ghi ngoại lệ sensitive do chủ kho ký trong lease đúng băm, kiểm check và đọc ngược bản công bố theo §4. Không kế thừa tỷ lệ, miễn cổng hay phê duyệt của #1807. Giữ human readback và M7 theo đúng SHA. Ghi model yêu cầu tách khỏi chứng cứ model phục vụ theo ADR-0065.

### Đối chiếu review R1

[Lượt 3](https://github.com/ducthangho/tra-luat/blob/73b76b0b9ed389095ddae05efc8eda5dc68c9238/ops/reviews/agy-hai-che-do-b-api-spec-review-3-antigravity/VERDICT.md) yêu cầu sửa hai lớp P2 sau hai lần timeout. R2 nhận cả hai, không đổi phạm vi. Reviewer mới tự kiểm tra trước khi đóng từng lớp.

- F1 `l3-thieu-tieu-chi-va-nhanh-am`. Đo lúc 07:40 UTC ngày 21-12-2026, gọi kiem_sub với _chay giả, sàn 0.2, phần còn lại 0.2000001. A trả dung=True dù chuỗi hiển thị là 0.2. R2 bổ sung các biên làm tròn, cấu hình và ngân sách tại §2 và §6.
- F2 `hop-dong-uu-tien-va-ket-luan-text-chua-khoa`. Trên nền ở §1, hai vòng sau KET LUAN trong lenh_doctor duyệt trực tiếp kha_nang. Lọc riêng chua_xac_thuc không chặn được cảnh báo chữ. R2 quy định thứ tự kiểm và đối chứng phần kết luận tại N7, N8, N10.

## 2. Hợp đồng hành vi

### 2.1. Hai chẩn đoán bổ sung

Hiển thị trong text và mảng JSON `kha_nang`. Giữ nguyên từng ký tự bản ghi antigravity cũ, các mỏ neo đột biến cũ, phép lọc khoá và cách ly bộ đệm của #1807. Không dùng kết quả CONG_CU hay bộ đệm sub cho hai chẩn đoán mới. Đặt chúng sau các phép đo khả năng cũ. Chỉ hai mục mới là thông tin bổ sung, không tham gia quyết định mã thoát hay ok, ok_kha_dung, thieu_bat_buoc, chua_xac_thuc, chua_chung_minh, kể cả khi hết ngân sách. Không nới danh sách trạng thái được coi là đã chứng minh. Cùng dữ liệu cũ phải cho cùng kết luận với và không có --doi-kha-dung. Không để nhãn mới khiến người đọc tưởng đã xác minh đường khác.

Dùng snapshot của doctor, không sửa env cha hoặc settings. Hai mục chỉ xuất hiện trong bảng thông tin, mỗi tên đúng một lần. Từ dòng `KET LUAN` đến hết đầu ra chữ, loại riêng hai tên mới khỏi mọi vòng in, gồm `CHUA DUNG DUOC`, `CANH BAO SOM`, `CHUA CHUNG MINH KHA DUNG` và gợi ý khắc phục. Giữ nguyên mọi dòng cũ với cùng kết quả probe. Không bỏ cảnh báo thật của mục cũ.

Thứ tự bắt buộc ở cả hai chế độ, dừng tại điều kiện đầu tiên khớp.

1. Đã hết hạn chung ⇒ KHONG_DO_DUOC cho mục chưa đo, không gọi thêm, không đưa tên vào danh sách chặn.
2. Còn giờ, dùng bộ tìm agy của launcher, chọn đường dẫn cụ thể đầu tiên, không lấy lệnh tuỳ ý từ cấu hình thử nghiệm. Không có binary ⇒ THIEU ngay cả khi lỗi nạp mô-đun.
3. Có binary, nạp agy_route cạnh launcher theo _nap_agy_route của #1807. Giao diện chung gồm dung_env, thu_tu_hieu_luc gọi được và LoiCauHinh là lớp ngoại lệ. API cần thêm SETTINGS_API hợp lệ theo A (JSON chọn modelProvider gemini). Hạn mức cần thêm kiem_sub gọi được. Thiếu hoặc sai giao diện chung ⇒ hai mục mới KHONG_DO_DUOC. Thiếu riêng ⇒ chỉ mục tương ứng KHONG_DO_DUOC. Không đưa điều kiện riêng vào bộ nạp chung. Không tạo phụ thuộc ngược vào module xử lý credential của nhánh gián tiếp. Các mục cũ vẫn theo #1807.
4. Sau các kiểm tra trên mới xét §2.2 hoặc §2.3. Không có --kiem-song, riêng hai mục mới không chạy lệnh con, không tải, giải mã hay truy cập mạng. Không hứa toàn bộ doctor ngoại tuyến vì CONG_CU và sub cũ vẫn có thể chạy models.

### 2.2. antigravity-api

- Dùng `agy_route.dung_env(env, "api")` để chọn nhánh trực tiếp. Có GEMINI_API_KEY sau chuẩn hoá nghĩa là TL_GEMINI_API_KEY khác trắng. Chỉ báo CO_CREDENTIAL, ghi nguồn TL_GEMINI_API_KEY, chưa kiểm sống. Không lấy GEMINI_API_KEY hay GOOGLE_API_KEY có sẵn làm bằng chứng. Không lấy biến thể chữ thường làm nguồn mới trên POSIX.
- Nhánh trực tiếp bỏ qua hoàn toàn scripts/tl.py và scripts/tl_gws.py kể cả khi hỏng. Nếu không có đường trực tiếp, kiểm lần lượt (i) scripts/tl.py tồn tại là tệp và TL_MASTER_KEY không rỗng, thiếu một thì CHUA_XAC_THUC ngay, (ii) ID override không rỗng thì dùng nó và không cần đọc hằng mặc định, (iii) nếu không có override thì lấy hằng mặc định, hằng xác định nhưng rỗng trả CHUA_XAC_THUC, không nạp được hoặc thiếu hằng trả KHONG_DO_DUOC. Theo `scripts/tl_gws.py::cmd_agent_creds_exec`, ID hiệu lực là `TL_AGENT_CREDS_FILEID or AGENT_CREDS_FILEID`. Dùng chính hằng của mô-đun cạnh scripts/tl.py khi cần, không chép ID, không gọi giải mã hay kiểm độ mạnh đường ghi. Kiểm rỗng theo phép chọn nhánh của trình đọc, không cắt hay hiển thị giá trị. Đủ ⇒ CO_CREDENTIAL kèm nguồn agent-creds-exec --gemini và ghi rõ chỉ đủ cấu hình, chưa xác nhận có khoá hợp lệ. Không dùng sự tồn tại, đọc hay ghi tệp tl_agent_creds.enc. Không để lỗi nhánh phụ làm hỏng đường trực tiếp.
- Khi --kiem-song và có cấu hình, chạy đúng một lần `[agy, "--settings", route.SETTINGS_API, "models"]` với env đường api, không shell. Nhánh trực tiếp chỉ mang GEMINI_API_KEY trong bộ ba tên khoá của A. Nhánh gián tiếp dùng env đã bỏ cả ba tên, thêm tiền tố `[sys.executable, <scripts/tl.py tuyệt đối>, "agent-creds-exec", "--gemini", "--"]` để trình có sẵn tự cấp khoá. Không bỏ --settings vì có thể đo nhầm phiên đăng nhập Google. Không gọi model sinh nội dung, không thử đường khác nếu lỗi.
- Chỉ rc 0 và stdout models có nội dung khác trắng ⇒ DUNG_DUOC. Không lấy stderr thông báo của wrapper làm bằng chứng. Lệnh trả rc khác 0 ⇒ giữ CO_CREDENTIAL kèm kiểm sống không thành công. Quá hạn, lỗi khởi chạy hoặc rc 0 thiếu bằng chứng ⇒ KHONG_DO_DUOC. Không đưa stdout, stderr, lỗi thô, URL, ID hay bí mật vào mô tả. Không in, ghi log, truyền qua argv hay đọc giá trị bí mật để chẩn đoán. Chỉ các hàm có sẵn thực hiện xử lý credential, không tạo bộ đọc mới.

### 2.3. agy-han-muc

Sau §2.1, khi chưa kiểm sống trả CO_MAT và hướng dẫn thêm --kiem-song. Khi kiểm sống, kiểm TL_AGY_USAGE_TIMEOUT trước cả models. Thiếu hoặc chuỗi rỗng dùng mặc định của A. Nếu có giá trị khác rỗng, chỉ nhận số hữu hạn dương, sai thì KHONG_DO_DUOC và không gọi CLI. Khi hợp lệ, gọi `agy_route.kiem_sub(agy, env, None)` một lần cho nhóm mặc định. Dùng đường sub đã bỏ ba khoá, models trước /usage. Không gọi /usage riêng, không gọi API. Không sao chép thuật toán chọn nhóm hoặc ngưỡng. Xét kết quả theo thứ tự sau.

1. Cấu hình hỏng, ngoại lệ, thiếu trường, dung không phải bool, han_muc không phải chuỗi số hợp lệ, nhom khác Gemini Models khi có số, hạn mức không đo được (kể cả dung=True với han_muc=KHONG_DO_DUOC), số không hữu hạn hoặc ngoài [0,1] ⇒ KHONG_DO_DUOC. Không in ly_do thô. Nếu models không xác nhận được sub thì cũng không biết hạn mức, trả KHONG_DO_DUOC, không suy là hết.
2. Với hạn mức số hợp lệ do hàm A trả dưới dạng chuỗi, nhóm mặc định Gemini Models và dung=False do bằng hoặc dưới sàn ⇒ CO_MAT kèm “het han muc”, nhóm và phần còn lại. Tôn trọng quyết định của A trước khi làm tròn chuỗi, không so lại giá trị đã làm tròn.
3. Cùng điều kiện với dung=True ⇒ DUNG_DUOC, tên nhóm và phần còn lại. Không lấy kết quả định tuyến tiếp tục dùng sub làm bằng chứng có số liệu.

Cả hai mục phải tôn trọng hạn chung `het_han` của doctor. Khi không còn thời gian thì không gọi thêm. Không mở rộng trần, không để cấu hình vô hạn, âm hoặc NaN dẫn tới treo. Mỗi lệnh sống có hạn hữu hạn, stdin đóng, không chờ EOF vô hạn. Đọc lại phần thời gian còn lại bằng đồng hồ đơn điệu trước khi chạy. Hạn hiệu lực không vượt phần còn lại, tính cả chuỗi lệnh, kể cả khi từng lệnh riêng lẻ có thể chạy kịp. Bao kiem_sub trong tiến trình có hạn chung để không mắc kẹt trong models hoặc /usage. Áp cùng nguyên tắc cho lệnh trực tiếp và cả cây wrapper. Khi hết giờ trả KHONG_DO_DUOC, không thử thêm và dọn cây, đợi thu hồi với hạn hữu hạn. Phân biệt hạn thực thi và thời gian dọn. Không thay biến toàn cục của A. Trên Windows dùng tệp tạm cho đầu ra có nguy cơ bị cháu giữ ống. Chỉ dùng nhãn và lý do đã kiểm soát.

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
| N7 · 1,2,3 | Giả lập không có agy, mất agy_route, thiếu hoặc sai kiểu từng giao diện chung và riêng theo §2.1, kể cả SETTINGS_API và LoiCauHinh, hỏng nguồn ID mặc định. Kiểm cả hai chế độ và kết thúc doctor. Sub vẫn lọc khoá khi thiếu mô-đun, agy-thu-tu giữ nhãn #1807. | Thiếu CLI báo có cấu hình, một lỗi làm hỏng mục độc lập hoặc bỏ cơ chế dự phòng. |
| N8 · 1,2,3 | Chạy riêng t117, t134, t140, t145–t148 bằng `python3 .claude/dev/launcher_test.py --lap-ca <tên đầy đủ> --lan 1`, tất cả đạt. Chạy trọn launcher_test.py và --dot-bien trên cùng điều kiện hai SHA, so từng ID, không thêm đỏ hay đột biến sống. Đối chiếu nguyên văn các chuỗi cũ. | Đổi bản ghi antigravity, bỏ cách ly cache, trùng mỏ neo hoặc làm một ca cũ từ đạt thành lỗi. |
| N9 · 3 | Chạy `python3 .claude/dev/launcher_agy_test.py` và `python3 .claude/dev/ci_dang_ky_test.py`, rc 0. Đối chiếu số ca và số đột biến thật với một dòng tổng theo regex MOI sẵn có, UTF-8 kể cả PYTHONIOENCODING=ascii. Không thay regex. | Số 0, sai một cặp, thiếu đột biến hoặc thừa hậu tố. Mẫu là giao thức một dòng, kiểm fullmatch, không nối đoạn văn. |
| N10 · 1,2,3 | Doctor đầy đủ ở JSON và text. Giữ callable thật cho cả bốn mục trong San, đếm theo từng tên trong kha_nang trước khi chuyển thành dict. Cập nhật chốt cấm tên cũ, tách log lời gọi sub, API, hạn mức và CONG_CU. So với nền cả hai cờ độc lập và kết hợp, gồm hết ngân sách, chỉ lỗi ở hai mục mới và lỗi ở mục cũ. Không đổi mã thoát hoặc trạng thái tổng hợp của các mục cũ. Quét canary giả ở cả hai luồng và mọi đường lỗi. | Mất, trùng hoặc giả lập luôn hàm mới, làm sai rc 0/12/13, che lỗi cũ, bỏ phân nhánh hết giờ, lộ canary trong mô tả hay lỗi. |
| N11 · 3 | Giữ độ phủ các ca và đột biến cũ. Mỗi quyết định chính ở N3–N7 và N10 có đột biến chạy trên bản sao và tín hiệu TinHieuChotCa đúng ca, đúng điểm. Tách thời gian khởi động, mô phỏng chậm và treo, dọn mọi PID cả khi lỗi, không gọi API thật. | Ép một đột biến sống, sai tín hiệu, lỗi cú pháp, lỗi giàn, tiến trình con còn sống hoặc timeout hạ tầng mà vẫn báo đạt. |
| N12 · 1,2,3 | Điều phối Windows trên ASUS qua Desktop Commander theo ADR-0057–0059. Khoá hợp lệ, đúng SHA, có phiên Google và cấu hình TL. Chạy `python .claude/dev/launcher.py doctor --json` không --kiem-song. Đúng bốn tên mỗi tên một lần, sub DUNG_DUOC có nhãn sub, thứ tự khớp hàm A, API CO_CREDENTIAL nguồn TL, hạn mức CO_MAT chưa đo. Bộ kiểm che bí mật ở máy chỉ xuất kết luận. Cặp M3 cùng máy, cùng lệnh cho hai SHA phải gồm cả launcher, bộ agy và sổ CI. Đối chiếu từng ID, tách ca không áp dụng theo nền tảng khỏi ca bắt buộc, không tính bỏ qua là đạt. Lưu rc và hai báo cáo riêng, áp đủ M3(a,b,c). | Sai nhãn, lộ khoá, thiếu ID bắt buộc, thiếu báo cáo, thêm ca đỏ. Thiếu điều kiện thì KHÔNG ĐO ĐƯỢC, không ghi đạt. |
| N13 · 4 | Chạy `python3 scripts/tl.py doc-claims-check --path docs/GOI_AGENT_DA_NEN.md --strict --json`, rc 0 và không cờ. Đọc từng đoạn mục agy, so với hành vi thực của bốn tên, ví dụ có và không cờ, nguồn trực tiếp và gián tiếp, sàn, hết và không đo được. Giới hạn câu “KHÔNG gọi mạng” cạnh mục agy vào đúng mục anthropic-api. Phân biệt hành vi exec và doctor. | Xoá một tên, đổi hậu tố thành “có cấu hình là dùng được”, coi tệp .enc cục bộ là đủ, nói mọi probe đều ngoại tuyến hoặc nhầm không đo được với hết hạn mức. So nghĩa qua cả đoạn, đổi ngắt dòng hoặc viết số bằng chữ vẫn phải nhận ra. |

### Các ca biên bắt buộc của §6

Mỗi ca dưới đây bổ sung vào tiêu chí cùng ID, không thay thế bảng trên. Đo bằng fixture cô lập và so từng nhãn, nguồn, số lượt gọi, trạng thái env và đầu ra. Với đầu ra chữ, tách tại dòng kết luận của chính lần chạy, so toàn bộ phần sau với đối chứng cùng dữ liệu, không dựa vào tìm chuỗi con trong toàn văn.

- **N3/N4.** Trên POSIX chỉ đặt `tl_gemini_api_key` chữ thường và không có wrapper hợp lệ ⇒ CHUA_XAC_THUC. Thử TL trực tiếp hợp lệ khi thiếu tl.py, khi tl_gws.py hỏng và khi thiếu cả hai. Gài bộ đếm báo lỗi nếu đụng hai nguồn phụ, kể cả chỉ dò tồn tại. Cả hai chế độ phải giữ nhánh trực tiếp. Đột biến chuẩn hoá sai tên nguồn, nạp nguồn phụ hay kiểm tl.py trước TL phải đỏ.
- **N3/N7.** Không có TL trực tiếp. Thiếu tl.py hoặc thiếu master đồng thời hỏng nguồn ID ⇒ CHUA_XAC_THUC, không tra ID. Đủ hai điều kiện đầu và có override thật nhưng hỏng nguồn mặc định ⇒ CO_CREDENTIAL khi chưa kiểm sống, thử wrapper khi có cờ. Override rỗng thì kiểm từng nhánh hằng mặc định hợp lệ, rỗng, thiếu và lỗi nạp. Đột biến bỏ kiểm tl.py, đảo điều kiện, bỏ fallback hay tra nguồn mặc định khi có override phải đỏ.
- **N6.** Với TL_AGY_USAGE_TIMEOUT lần lượt `inf`, `nan`, `-1`, `0`, chữ sai số và chuỗi trắng, kiểm sống phải trả KHONG_DO_DUOC trước khi gọi agy. Thiếu biến hoặc chuỗi rỗng, số dương hợp lệ vẫn tới probe. Không cờ không kiểm timeout. Đột biến bỏ kiểm hữu hạn, nhận số không dương hoặc nhầm rỗng với giá trị sai phải đỏ.
- **N6.** Dùng cấu trúc /usage thật với sàn 0.2, so 0.2 (CO_MAT) và 0.2000001 (DUNG_DUOC) dù cùng hiển thị 0.2. Tiêm thêm kết quả kiem_sub có han_muc là chuỗi `-0.1`, `1.1`, `inf`, `nan`, thiếu trường, dung sai kiểu, nhóm sai khi có số. Tất cả phải KHONG_DO_DUOC. Gài canary vào ly_do, nhom lỗi và ngoại lệ, không được lộ trong text, JSON hoặc stderr. Đột biến so lại chuỗi, bỏ kiểm từng biên, tin tên nhóm sai hay in ly_do thô phải đỏ.
- **N7.** Lần lượt hỏng dung_env, thu_tu_hieu_luc, LoiCauHinh, SETTINGS_API (gồm JSON sai hoặc sai provider), kiem_sub. Đo với và không cờ, với và không binary, đối chiếu theo §2.1. Giao diện riêng hỏng không làm hỏng mục còn lại. Đảo ưu tiên THIEU và KHONG_DO_DUOC, trả CO_MAT trước khi kiểm giao diện hoặc chặn cả hai vì một lỗi riêng phải đỏ.
- **N10.** Xác minh hai tên có mặt trong bảng nhưng không có ở chân trang text khi API CHUA_XAC_THUC, khi hết giờ và khi giả lập nhãn cảnh báo sớm. Chạy đối chứng với cảnh báo thật ở mục cũ, giữ nội dung và mã thoát. Kiểm cả hai nhánh có và không --kiem-song, kết hợp --doi-kha-dung. Đột biến bỏ lọc ở từng vòng chân trang, bỏ lọc khi hết giờ hoặc lọc luôn mục cũ phải đỏ.
- **N10/N11.** Đo cả khi hết giờ ngay và khi `0 < con_lai < MODELS_TIMEOUT`. Dùng đồng hồ giả để kiểm giới hạn truyền vào, kèm tiến trình giả có tín hiệu sẵn sàng và nhật ký PID. Cố ý treo từng bước models, /usage, API trực tiếp và wrapper có con. Thêm ca hai lệnh riêng kịp nhưng cộng lại quá hạn. Không chờ đủ 120 giây của A. Tách kiểm độ trễ khởi động fixture khỏi hạn ngắn giả lập, giữ trần thật bao cả khởi động. Xác nhận trạng thái, không lệnh tiếp theo, không PID còn sống và giá trị toàn cục A không đổi kể cả khi lỗi. Đột biến bỏ bao tiến trình, đặt lại hạn cho bước sau, sửa route.MODELS_TIMEOUT, không dọn con hoặc đếm timeout hạ tầng là giết phải đỏ.

## 7. nang_tran

Rỗng. Ước tính ngày 21-12-2026 trước thi công, ba tệp sản phẩm, khoảng 400–445 dòng thêm, chưa có diff thực tế. Đo lại bằng git diff --numstat trên phạm vi thật trước review. Nếu vượt kích thước, xử lý theo ADR-0053. Không tăng trần bốn trục ADR-0069. Đã có ba lượt Antigravity trên R1 (hai blocked, một changes_requested). Dự kiến lượt 4 trên R2 bằng Antigravity, ưu tiên sub với thời gian chờ 60 phút, không dùng Codex tự review. Công bố số đã dùng, dự trữ và giới hạn ở từng bước.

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

.claude/dev/launcher.py:6436-6452
            ket_luan = "DU CONG CU BAT BUOC"
        _in_an_toan("KET LUAN  : " + ket_luan)
        # Mỗi khả năng một cách chữa RIÊNG. Bản trước gợi ý `chuan-bi` cho MỌI mục —
        # sai với `hook-phien` (hook cũ không chữa bằng chuan-bi) và với `github`.
        # Một gợi ý sai còn tệ hơn không gợi ý: nó làm người đọc chạy nhầm rồi tin là
        # đã thử.
        for k in kha_nang:
            if k["trang_thai"] in ("CHUA_XAC_THUC", "CAN_CHUAN_BI") and k["khac_phuc"]:
                _in_an_toan(f"  CHUA DUNG DUOC {k['ten']:<11} -> {k['khac_phuc']}")
        # SAP_HET_HAN vẫn DÙNG ĐƯỢC nên KHÔNG vào mục trên và KHÔNG đổi mã thoát — nhưng
        # để nó lẫn giữa danh sách thì cảnh báo sớm thành vô dụng. In riêng, kèm cách chữa.
        for k in kha_nang:
            if k["trang_thai"] == "SAP_HET_HAN":
                _in_an_toan(f"  CANH BAO SOM   {k['ten']:<11} -> {k['khac_phuc']}")
                _in_an_toan(f"                 {k['chi_tiet']}")
        # "Chưa chứng minh" KHÁC "đo được là hỏng" — in riêng, đừng để người đọc
        # suy ra im lặng là xanh. Đây chính là khoảng cách đã đốt cả ngày 15-08.

.claude/dev/launcher.py:4964-4978
def _nap_agy_route():
    """Chỉ nạp bản cạnh launcher, kể cả khi doctor chạy từ workspace khác."""
    import importlib.util

    try:
        spec = importlib.util.spec_from_file_location("agy_route", Path(__file__).with_name("agy_route.py"))
        route = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(route)
        if callable(route.dung_env) and callable(route.thu_tu_hieu_luc) and issubclass(route.LoiCauHinh, Exception):
            return route
    except Exception:
        return None


def _do_agy_thu_tu(mt):

.claude/dev/agy_route.py:203-231
def kiem_sub(agy, env_cha, model):
    """Trả dict: dung (bool), ly_do, nhom, han_muc. Không gọi model nào (D3)."""
    env = dung_env(env_cha, "sub")
    rc, models_ra = _chay([agy, "models"], env, MODELS_TIMEOUT)
    if rc != 0:
        return {"dung": False, "ly_do": f"agy models rc={rc} (chua dang nhap / settings ep khoa)",
                "nhom": "-", "han_muc": "-"}
    try:
        tran = float(env_cha.get(BIEN_USAGE_TIMEOUT) or 30)
    except ValueError as e:
        raise LoiCauHinh(f"{BIEN_USAGE_TIMEOUT} khong phai so") from e
    san = doc_san(env_cha)
    rc, ra = _chay([agy, "-p", "/usage", "--output-format", "json"], env, tran)
    try:
        if rc != 0:
            raise ValueError(f"rc={rc}")
        groups = json.loads(ra)["command"]["data"]["groups"]
        nhom, cach = chon_nhom(groups, models_ra, model)
        fr = [b["remaining_fraction"] for b in nhom["buckets"]]
        if not fr or not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in fr):
            raise ValueError("bucket thieu remaining_fraction")
    except (ValueError, KeyError, TypeError) as e:
        return {"dung": True, "ly_do": f"/usage khong do duoc ({type(e).__name__}: {e})",
                "nhom": "-", "han_muc": "KHONG_DO_DUOC"}
    thap = min(fr)
    if thap <= san:
        return {"dung": False, "ly_do": f"het han muc: {nhom['name']} con {thap:g} <= san {san:g}",
                "nhom": nhom["name"], "han_muc": f"{thap:g}"}
    return {"dung": True, "ly_do": cach, "nhom": nhom["name"], "han_muc": f"{thap:g}"}

scripts/tl_gws.py:1521-1526
    lenh = lenh[1:]
    fid = os.environ.get("TL_AGENT_CREDS_FILEID") or AGENT_CREDS_FILEID
    master = _master_key()   # đường ĐỌC: không kiểm độ mạnh (luật Q11 của P1 chỉ áp đường GHI)
    if not fid or not master:
        print(f"[{tag}] ✗ thiếu {'TL_AGENT_CREDS_FILEID/AGENT_CREDS_FILEID' if not fid else 'TL_MASTER_KEY'} — "
              "không chạy tiến trình con.", file=sys.stderr)

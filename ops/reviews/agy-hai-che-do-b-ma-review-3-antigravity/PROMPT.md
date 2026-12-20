Review mã độc lập lượt 3 #1807 R4/g1, cùng SHA đã được review ở lượt 2. Lượt này đo lại trên clone sạch qua launcher để tạo biên nhận K4, cần kiểm lại toàn bộ diff độc lập. Phiên Antigravity Gemini, chỉ đọc, không truy cập env/bí mật, không gọi mạng, không sửa tệp, không dùng kill. Theo ADR-0060, ADR-0068, ADR-0069. Ghi SHA, kết quả, mức giới hạn, M3, bảng lớp có class_slug dấu gạch ngang, mức P0–P3 và mục ĐỐI CHIẾU LƯỢT TRƯỚC (lượt 2 không còn finding mở). Nếu có lỗi nêu bằng chứng và phản chứng. Đọc tệp bằng công cụ tích hợp. Nếu chạy shell chỉ dùng lệnh riêng rẽ đúng nguyên văn dưới đây. Đặc tả nguyên băm do bên điều phối đính kèm cuối prompt, không có sẵn trong cây. K1 đã được chủ kho miễn riêng, không miễn M3. Đừng coi cổng CI, Windows và phê duyệt còn chờ là lỗi mã. Không dùng câu kết luận cũ để tự kết luận.
git rev-parse HEAD
git diff 119bb69bdd89f30ad730d882351a0cddcdccc3a4 c351f6dd26437d8e6d53b3f3528c4630074ebb4e
git diff --check 119bb69bdd89f30ad730d882351a0cddcdccc3a4 c351f6dd26437d8e6d53b3f3528c4630074ebb4e
git diff --numstat 119bb69bdd89f30ad730d882351a0cddcdccc3a4 c351f6dd26437d8e6d53b3f3528c4630074ebb4e
python3 -B .claude/dev/launcher_agy_test.py
Yêu cầu HEAD c351f6dd26437d8e6d53b3f3528c4630074ebb4e. Đọc cả thay đổi và bối cảnh liên quan. Báo cáo tiếng Việt tối đa 1100 từ. Dòng cuối DUY NHẤT đúng "KET_LUAN: approve" nếu 0 P0–P2 mở, hoặc "KET_LUAN: changes_requested" nếu còn lỗi, không dùng markdown cho dòng cuối.
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
---
kieu: dac_ta_packet
packet: AGY-HAI-CHE-DO-B
packet_id: agy-hai-che-do-b
packet_issue: 1807
ban: r4
thay_the_ban: r3
bam_r3: 4599fbfed7646725309bea82aec4e60c7935176f4074cc52a0012841515a23f5
trang_thai: nhap
review_class: sensitive
executor: codex
environment: cloud
model_family: openai
execution_surface: codex_service
transport: machine
reviewer: google_antigravity
reviewer_provider: google_antigravity
reviewer_model_family: gemini
reviewer_execution_surface: antigravity
reviewer_transport: machine/local
assurance_target: cross_approved
---

# Doctor kiểm tra đăng nhập Google và thứ tự chọn đường của agy

Chỉ thị giao Codex tại [bàn giao #1807](https://github.com/ducthangho/tra-luat/blob/a08ef81e5d19b1cd5a6510b846e49a3004a3d5ad/ops/prompts/handoff-agy-hai-che-do-b-codex-20261220.md) là căn cứ đề xuất ngoại lệ ADR-0045. Trước thi công, bắt buộc chủ kho chỉ định tường minh trong lease sensitive, ký ngoại lệ cho đúng packet và băm, dispatcher kiểm trần ADR-0041 và chạy ops/lease_publish.py check thành công với dữ liệu thật. Không tự ký, không tự cấp quyền từ đặc tả hay từ verdict. Giữ đúng bề mặt thực thi, ghi bằng chứng họ model theo ADR-0065, review mã độc lập khác họ theo §8, thêm human readback trước land theo ADR-0045. Nếu chưa đủ điều kiện thì chặn ở bước cấp lease.

## 1. Nền và phép đo

Nguồn cấp việc (`nguon_cap_viec`) là quyết định [thu hẹp #1807](https://github.com/ducthangho/tra-luat/issues/1807#issuecomment-7882174239), kế thừa mục 2 D8 của `ops/specs/agy-hai-che-do-a-r8.md`. Phụ thuộc #1802 đã land qua #1801. Nền dự kiến `119bb69bdd89f30ad730d882351a0cddcdccc3a4`. Đo lại trước mỗi công bố theo L5. Giữ mốc nghiệm thu theo §3.2.1.

Đo ngày 20-12-2026, 06:50–06:52 UTC trên nền trên. `launcher.py` có một mục khả năng `antigravity`. Hàm `_do_antigravity` dùng env gốc và tra bộ đệm theo đường dẫn và lệnh, không phân biệt env. `launcher_test.py` t145–t148 và bảng đột biến quanh dòng 18888 khoá tên, chuỗi nguồn và số lần gọi khi môi trường không đổi. `agy_route.py` có sẵn `dung_env` và `thu_tu_hieu_luc`. Classifier `ops.lease_publish._tinh_lop_tu_write_set` trả sensitive cho phạm vi dưới đây.

Đo bằng `ai-dang-giu` từng tệp sau fetch toàn bộ nhánh ngày 20-12-2026 lúc 06:50 UTC. Công cụ báo `wp1803-r3-g2-codex` giữ launcher.py tới 21-12-2026 06:42:13 UTC, `agy-hai-che-do-a-r8-g1-claude` trên ci_dang_ky_test.py tới 20-12-2026 08:49:49 UTC dù A đã land, không có người giữ launcher_agy_test.py. Đây là ảnh chụp lịch sử. Trước khi xin lease, fetch lại mọi heads và chạy `python3 ops/lease_publish.py ai-dang-giu --root . <tệp>` riêng cho từng tệp mục 3. Cần NGƯỜI_GIỮ 0 trên từng đường dẫn, lỗi đo thì chặn.

Các ca t145–t148 trên nền nói trên đều đạt 1/1 khi chạy riêng bằng --lap-ca và --lan 1 ngày 20-12-2026 lúc 06:54 UTC. Đây là kết quả nền, phải chạy lại trên ứng viên.

## 2. Quyết định kỹ thuật

- Giữ nguyên từng ký tự mục antigravity trong KHA_NANG và mọi dòng mà bảng đột biến cũ trích. Chèn bước gỡ khoá ngay sau `mt = _env_da_chuan(moi_truong)` trong `_do_antigravity`. Tạo env con bằng `agy_route.dung_env(mt, "sub")`. Khi nạp mô-đun lỗi, tự lọc cùng bộ tên GEMINI_API_KEY, GOOGLE_API_KEY, TL_GEMINI_API_KEY bất kể hoa thường, kể cả biến rỗng. Không sửa env cha, không đọc giá trị khoá để chẩn đoán, không in khoá. Tìm CLI và chạy cả models lẫn --version bằng env đã lọc.
- Nếu bỏ ít nhất một tên, không tra bộ đệm cho probe sub, kể cả khi CONG_CU thành công. Nếu không bỏ tên nào, dùng lại kết quả cùng lượt như trước. Có thể tách phép tra thành hàm phụ có nhánh chỉ vào khi env không đổi, giữ nguyên cả thụt dòng của câu tra. Không xoá hay thay bộ đệm chung để né phép tra. Giữ phân loại cũ, thêm nhãn `sub (dang nhap Google)` vào mô tả kết quả sub, giữ số model và thông tin PATH. Không thay bản ghi tĩnh KHA_NANG cũ.
- Thêm duy nhất `agy-thu-tu` ở KHA_NANG. Gọi `agy_route.thu_tu_hieu_luc(None, env)`, nối tuple bằng dấu phẩy rồi thêm nguồn trong ngoặc, trả DUNG_DUOC. Nếu lỗi nạp hoặc LoiCauHinh, trả KHONG_DO_DUOC kèm lý do an toàn, không in dữ liệu cấu hình thô. Không chạy agy ở mục này, kể cả với --kiem-song. Không thêm probe /usage.

## 3. write_set

Phạm vi sản phẩm, mỗi tệp một dòng. Đặc tả và biên nhận thuộc nhánh sổ sách độc lập theo §12(c).

- `.claude/dev/launcher.py`
- `.claude/dev/launcher_agy_test.py` (mới)
- `.claude/dev/ci_dang_ky_test.py` (chỉ thêm một mục một dòng trong MOI)

## 4. ngoai_pham_vi

Chuyển mục tiêu r3 số 2, phần hạn mức của 4 và toàn bộ 8 sang [#1808](https://github.com/ducthangho/tra-luat/issues/1808). #1808 tiếp nhận cả N3, N4, N6 và phần đo API, hạn mức của N7, N10, N12. Chủ kho đã sửa Q3, Q4 ngày 20-12-2026 theo #1808. Không dùng sự tồn tại của tệp .enc làm bằng chứng cấu hình. Hạn mức không đo được phải báo KHONG_DO_DUOC. R4 không triển khai hai mục này, không sửa docs/GOI_AGENT_DA_NEN.md.
Không sửa launcher_test.py, agy_route.py, cloud_agent_creds.py hay cài đặt nhà cung cấp. Giữ LAM_DUOC_VIEC, quy tắc mã thoát và --doi-kha-dung. Không thay đường CONG_CU.

## 5. muc_tieu

Giữ số thứ tự gốc để đối chiếu với r3. Năm mục tiêu còn lại sau thu hẹp theo ADR-0069 Q3.

M1. `.claude/dev/launcher.py` đo sub theo mục 2, kể cả cách ly bộ đệm khi gỡ biến.
M3. `.claude/dev/launcher.py` thêm hàm `_do_agy_thu_tu` và dòng agy-thu-tu.
M5. `.claude/dev/launcher.py` nạp agy_route an toàn và xử lý lỗi như mục 2.
M6. `.claude/dev/launcher_agy_test.py` bộ ca rlagy_*, bảng đột biến và dòng tổng.
M7. `.claude/dev/ci_dang_ky_test.py` đăng ký bộ mới trong MOI.

## 6. nghiem_thu

Đo trên SHA ứng viên, lưu rc và SHA. Dùng env cô lập, CLI giả ghi argv, PID và tên biến, không ghi giá trị. Với mỗi ca, dọn cả cây tiến trình giả kể cả khi timeout, dùng tệp tạm cho đầu ra trên Windows. Mỗi phép thử sau thất bại nếu bất kỳ kỳ vọng nào sai.

- N1 (1,6). Với từng tên ở mục 2 riêng, biến thể hoa thường, biến rỗng và tổ hợp cả ba, models chỉ thành công kèm đầu ra khi có biến khoá, nếu không trả rc khác 0. --version trả rc 0 kèm phiên bản. Mong CO_MAT, cả hai probe không nhận tên khoá, env cha còn nguyên. Đột biến bỏ lọc từng tên hoặc chỉ lọc chữ hoa phải đỏ.
- N2 (1,6). Khi env đã gỡ, models rc 0 kèm hai dòng model thì DUNG_DUOC, đúng số model và nhãn sub. Đầu ra trống hoặc timeout thì KHONG_DO_DUOC, thiếu CLI thì THIEU. Đảo nhãn hoặc bỏ sub phải đỏ.
- N5 (3,6). Tệp TL_AGY_ORDER_FILE không tồn tại, không biến thứ tự ⇒ `sub,api (mac dinh)`. Thêm TL_AGY_ORDER=api,sub ⇒ `api,sub (bien TL_AGY_ORDER)`. Tệp hợp lệ chứa {"thu_tu":"sub"} thắng biến, kết quả `sub (tep <đường dẫn thực>)`. Tệp JSON hỏng hoặc giá trị thứ tự sai ⇒ KHONG_DO_DUOC kể cả có nguồn thấp hơn hợp lệ. Kiểm cả hai chế độ, nhật ký gọi riêng mục này rỗng. Bỏ đọc tệp, nuốt lỗi hoặc gọi CLI phải đỏ.
- N6b (1,6). Chạy doctor đầy đủ với CLI giả N1, mỗi tên khoá riêng rồi cả ba. CONG_CU ghi xac_thuc_ok=true, sub CO_MAT, models chạy lại không khoá, --version có đầu ra. Bổ sung phép đo trực tiếp bằng bộ đệm giả báo lỗi khi tra để bắt cả đọc rồi bỏ kết quả. Không có biến thì t148 phải giữ đúng một lần models mỗi lượt. Đột biến đọc cache vô điều kiện hoặc luôn bỏ cache phải đỏ.
- N7 (5,6). Làm hỏng đường nạp mô-đun trong bản sao tạm. Doctor vẫn xuất JSON đủ, agy-thu-tu KHONG_DO_DUOC có lý do, sub vẫn qua N1 và N2. Bỏ bắt lỗi nạp hoặc lọc dự phòng phải đỏ.
- N8 (1,3,5). Chạy `python3 .claude/dev/launcher_test.py --lap-ca <tên đầy đủ> --lan 1` riêng t145, t146, t147, t148 lấy tên từ nền. Tất cả phải qua. Chạy cả bộ trên nền và ứng viên cùng điều kiện, không có ca đỏ mới hoặc đột biến cũ sống thêm. Đổi tên antigravity hoặc phá chuỗi trích phải đỏ.
- N9 (6,7). Chạy `python3 .claude/dev/ci_dang_ky_test.py` và `python3 .claude/dev/launcher_agy_test.py`. Cần cả hai rc 0 và đúng một dòng tổng theo mẫu agy_route_test trong MOI thay tên thành launcher_agy. Kiểm fullmatch trên từng dòng đơn, không áp quy tắc nối đoạn Markdown vì đây là giao thức stdout. Nhận `launcher_agy tests: 2/2 ca QUA · 3/3 dot bien GIET`. Từ chối số 0, lệch từng cặp, sai hậu tố, thiếu phần đột biến, xuống dòng giữa chừng hoặc thêm chữ. Đối chiếu số đếm thật với số ca và đột biến chạy.
- N10 (1,3,5,6). Phân tích JSON doctor bằng trình đọc JSON, đối chiếu theo tên ở mảng kha_nang với cả hai chế độ trên fixture giả. antigravity và agy-thu-tu mỗi tên đúng một lần, không thêm antigravity-api hay agy-han-muc. Không rò chuỗi canary giả ra stdout, stderr. Bỏ, lặp mục hoặc in canary phải đỏ.
- N11 (6). Mọi đột biến của bộ mới phải bị giết bởi đúng ca và tín hiệu kiểm chứng TinHieuChotCa như packet A. Lỗi hạ tầng, lỗi cú pháp, timeout không tính giết. Để một đột biến sống phải khiến bộ trả khác 0. Sau bộ không còn con cháu chạy.
- N12 (1,3). Phiên điều phối Windows thực hiện qua Desktop Commander trên ASUS theo ADR-0057 khi có khoá máy hợp lệ, tại đúng SHA ứng viên, phiên Google đã đăng nhập và TL_GEMINI_API_KEY đã cấu hình. Chạy `python .claude/dev/launcher.py doctor --json` không --kiem-song. Kiểm số mục như N10, sub DUNG_DUOC có nhãn sub, thứ tự và nguồn đúng cấu hình máy theo hàm A. Sai một điều hoặc rò khoá thì đỏ. Dùng kiểm tra che bí mật tại máy, chỉ lưu kết quả đạt/trượt, không xuất giá trị. Máy bận, offline, thiếu điều kiện hoặc không kiểm được thì KHÔNG ĐO ĐƯỢC, không tính đạt.

## 7. nang_tran

Rỗng vì chưa có đề xuất vượt kích thước. Đo git diff --numstat trên phạm vi sản phẩm trước review theo ADR-0053. Các trục ADR-0069 Q2 tuân Q3, không nâng trần.

## 8. luat_dung

Áp protocol §12, ADR-0068 và ADR-0069 Q2–Q6. R4 là lần thu hẹp cuối, nếu cần revision nữa thì tách theo Q3, không có r5. Giữ lịch sử lớp qua các revision. Áp E1 khi bế tắc sau xét lại, E2 khi thiếu tài nguyên ngoài các trục Q2, E3 khi có bằng chứng đảo chỉ đạo theo ADR-0067. Xung đột lease chặn thi công theo §4, tự nó không phải E3.

## 9. pham_vi_e

Không chạm E4, E5. Không đọc hay ghi bí mật trong quá trình soạn, kiểm thử giả lập và review. Không thay cổng hay thẩm quyền. Nếu cần thao tác thuộc E4, E5 thì dừng trước thao tác đó.

## 10. hinh_dang_ke_thua

khong_ap_dung cho kế thừa từ packet khác vì vẫn là #1807. Giữ mọi lượt review r1–r3 tại ops/reviews/agy-hai-che-do-b-spec-review-{1,2,3}-antigravity/VERDICT.md. Đối chiếu r3 ngày 20-12-2026 theo mã gốc. F1 và F2 chuyển #1808 với quyết định sửa của chủ kho. F3 đồng bộ số mục và N7. F4 sửa mục 7–8. F5 chốt ràng buộc lease và N12. F6 bổ sung N1 và N6b, chuyển ca API và tài liệu cùng mục tiêu. F7 bổ sung t148 ở N8. Việc chuyển phạm vi không chứng minh đã vá mã.

## 11. chua_do_duoc

Chưa có ứng viên, kết quả N1–N12 thuộc phạm vi r4, diff thực tế, kiểm lease mới hay phép đo Windows. Chưa xác nhận quyền truy cập ASUS từ cloud. Chỉ dùng review trên đúng SHA và băm. PR giữ draft, merge cần chủ kho duyệt đúng SHA theo bàn giao.

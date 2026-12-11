# WP1663 r19 — Sửa hai lớp còn mở và đổi executor

dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
windows: required
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab

Dự thảo xét duyệt kế nhiệm r18, SHA-256 `f488a6eb9d52cabd685ad22a9d337f2ed5a3b092acb34fa8d485d15c526268dc`, commit `e438fcf6ebbc49caa0b5b7dc8b14142cc747e205`. Kế thừa đặc tả r17, SHA-256 `6ccdb7775610526bc057a2dd0e5b6c2e02e553ab169547dbfb3e7e53c37346f1`, trừ các điểm r18 và r19 thay rõ. [r18](https://github.com/ducthangho/tra-luat/blob/e438fcf6ebbc49caa0b5b7dc8b14142cc747e205/ops/specs/wp1663-thi-cong-r18.md) · [r17](https://github.com/ducthangho/tra-luat/blob/8acfacb1ba5f4ab50f851992af8b827c23840c0e/ops/specs/wp1663-thi-cong-r17.md)

## Đầu vào và phạm vi

- Nền `0587d3c5656ab32fd494bb92cd9d0db3a1475193`, tree `d31f1cbc41ba2b639fea179f0c0d5c1e7205b430`. Đầu vào `5974ec82dea6ee4dbaeaee18683078db0cb1f21a`, tree `4e6fa6e0b475a002373b265811b9466fa9d3ed00`, bundle SHA-256 `42ddad54efde6b00813d50fbd664788f1159e627232d809947c7033d5fcd8d27`.
- Giữ trần cộng dồn 12 đường dẫn và 4.500 dòng thêm so với nền. Phần sửa từ ứng viên g19 chỉ được ghi `.claude/dev/chay-cong-windows.ps1` và `.claude/dev/chay-cong-windows_test.ps1`. So blob của mười tệp còn lại với g19. Chỉ kiến nghị thêm phạm vi hoặc trần khi có diff và số đo cho thấy cần thay.
- Đổi writer sang Claude Code Opus 5.5 High trên Desktop trong checkout riêng. Astra XHigh là reviewer khác họ với writer. Giữ reviewer thứ hai ở phiên độc lập với writer và Astra, có receipt exact head. Lựa chọn thứ hai dự kiến Claude Code Opus 5.5 High nếu quota và runtime cho phép, với mức assurance đúng cho cùng họ. Audit chủ kho và duyệt merge exact SHA vẫn theo r18.
- Nguồn cấp quyền là quyết định r19 đã duyệt và lease kế nhiệm thay g19. Bootstrap checkout nguồn trước thi công. Xác minh bundle, parent, tree, trust của CLI, receipt và phạm vi trước khi mở phiên ghi. Commit ứng viên kế nhiệm có đúng một cha `0587d3c5656ab32fd494bb92cd9d0db3a1475193`.

## Hai lớp cần khép

### `parser-artifact-provisioning`

G16-W2, G17-W7 và Claude F1/F3. Chốt kết quả chuẩn bị và timestamp một lần. Hạn cạn sau khi chuẩn bị xong được ghi tại pha chưa khởi động. Đồng hồ công việc tính cả khởi tạo lẫn bàn giao. Khi có quyết định thu hồi, dùng một hạn tuyệt đối phù hợp phần ngân sách cleanup còn lại. Báo cáo, yêu cầu dừng, quan sát kết thúc, dọn stage và thoát runtime cùng nằm trong hạn đó. Giữ lý do công việc và lý do cleanup riêng. Khi có bằng chứng xác nhận cây đã tự kết thúc, phân loại theo tình trạng đã xác nhận. Đối chứng một cây còn hoạt động khi yêu cầu dừng thất bại phải giữ kết quả lỗi.

Đo native trên Windows và POSIX với fixture tổng hợp tại từng mốc `initialize`, `before-launch`, `launch`, `handshake` và `stage-cleanup`, cùng các đối chứng xác minh và tạo thư mục đã có ở r17. Ở mỗi ca, controller độc lập ghi bằng chứng thao tác đã vào trạng thái giữ trước quyết định. Tại mốc quan sát wrapper thoát, controller xác nhận đủ hai điều kiện của r17: tín hiệu vẫn giữ và thao tác chưa tự hoàn tất. Ghi việc thu hồi cưỡng bức thành bằng chứng riêng với việc thao tác tự thoát. Controller chỉ nhả sau khi quan sát wrapper đã thoát hoặc đã ghi ca thất bại vì hết hạn. Thiếu bằng chứng cho một điều kiện, hoặc thao tác tự hết hạn và kết thúc khi tín hiệu vẫn giữ, đều làm ca thất bại. Ghi mốc chuẩn bị duy nhất, số pha được phép mở, kết quả chặn đầu ra muộn và thời điểm thoát. So thời điểm thoát với hạn cleanup còn lại, tính cả đuôi runtime. Đối chứng trạng thái phân biệt cây đã tự kết thúc có xác nhận, yêu cầu dừng lỗi khi cây còn sống và trạng thái dừng chưa xác minh.

G16-W3. Lượt chỉ được nhận vị trí công bố thuộc namespace riêng do lượt tạo và chứng minh kiểm soát độc quyền trước khi bước công bố khởi chạy. Áp dụng hậu điều r18 `receipt.json` vắng mặt sau công bố lỗi trong namespace thuộc lượt. Một vị trí ngoài quyền sở hữu hoặc đã bị người khác chiếm thì bị từ chối ở bước nhận vị trí. Ghi lỗi và lý do, giữ nguyên hiện vật của người khác. Chỉ công bố thành công khi đọc lại đúng định danh và hash tại tên đã báo. Đo đối chứng dương ở namespace thuộc lượt, lỗi công bố trong namespace do lượt sở hữu và vị trí bị từ chối bằng fixture tổng hợp. Nếu hai nền tảng chưa chứng minh được hậu điều này bằng primitive trong hai tệp được cấp, ghi bằng chứng và chốt đổi thiết kế trước khi mở scope hoặc đổi acceptance.

### `parser-directory-object-identity`

G17-D1 và Claude F2. Gắn quyền sử dụng với cùng đối tượng đã được xác minh xuyên qua việc stager và child mở stage, thao tác dọn stage đệ quy và toàn bộ thao tác công bố biên nhận. Tại từng ranh giới, chỉ mở thao tác khi chứng minh được đối tượng được dùng là đối tượng do lượt sở hữu. Khi chưa chứng minh được ownership, ghi lý do và hiện vật cần phục hồi. Trên mỗi OS, kiểm dương thao tác thành công trên đối tượng thuộc lượt và kiểm âm bằng adapter/fixture tổng hợp báo đối tượng thay thế. Đối chiếu rằng hiện vật đối chứng giữ nguyên và thao tác ghi hoặc xóa không khởi chạy trên đối tượng ngoài quyền sở hữu. Kiểm nhận dạng và hash của kết quả công bố ở chính tên đã báo.

Kiểm chênh lệch giữa hai verdict theo slug cũ và giữ mức cao nhất của các biểu hiện chưa khép. Bằng chứng thiếu được ghi đúng trạng thái. Hai lớp mirror selector và môi trường console giữ tiêu chí g19. [Verdict Astra](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7622212732) · [Verdict Claude](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7622593265)

## Trình tự và ngân sách

1. Review độc lập chính thiết kế r19, chốt điều kiện nghiệm thu và điểm thiếu bằng chứng. Đóng băng r19 sau khi đủ thẩm quyền.
2. Vá từng lớp trong cùng ứng viên và chạy đúng worker gate theo tier của Protocol. Handoff diff và bằng chứng trực tiếp để rà kỹ thuật trước phép đo Windows đầy đủ. Thay quy định thứ tự ở r17 mục Đo và bàn giao thành rà kỹ thuật trước và hoàn tất nghiệm thu trước verdict chính thức. Có finding kỹ thuật thì quay về vòng vá. Kiểm chính lớp và phản chứng theo Protocol §8.3.
3. Khi rà kỹ thuật qua, đo Windows M3 cho ứng viên ổn định, bằng bundle đã xác minh theo M4. Hai reviewer cuối cùng cùng xác nhận biên nhận M3 trên commit, tree và bundle đã được chốt trước khi ra approve. Nếu launcher cho phép chuyển bằng chứng vào đúng phiên review đang mở, dùng cơ chế đó. Nếu cần mở một phiên review mã mới, kiểm allowance đã cấp trước. Không dùng phiên bổ sung để đặt lại bộ đếm. Trong trường hợp launcher chỉ hỗ trợ đọc bộ bằng chứng đã đủ, chạy M3 trước cặp verdict chính thức sau bước rà kỹ thuật. Cổng trước push dùng đúng SHA, rồi mở PR draft và chạy CI. Mốc bỏ draft đối chiếu CI, connector, M1 bao gồm xử lý từng P3 bằng bằng chứng hoặc miễn exact SHA, và M3 bắt buộc.

Tách sổ review thiết kế và review mã. Mốc thời điểm g19 là 24/24 verdict mã hợp lệ và 19/20 lời gọi Codex review bắt đầu sinh output. Đề nghị E2 lên 26 verdict mã và 21 lời gọi Codex cho hai verdict trên ứng viên kế nhiệm, một lượt Astra và một lượt connector nếu code đủ điều kiện qua offline. Đọc lại quyết định có thẩm quyền trước khi phát sinh lượt mới. [Mốc 24/20](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7611936830) · [Đề nghị kế nhiệm](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7622658312)

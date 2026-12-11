# WP1663 r17 — Giới hạn thời gian chuẩn bị biên nhận Windows

Issue canonical https://github.com/ducthangho/tra-luat/issues/1663
Repo canonical ducthangho/tra-luat, ID 1289195917.
Nền 0587d3c5656ab32fd494bb92cd9d0db3a1475193, tree d31f1cbc41ba2b639fea179f0c0d5c1e7205b430.
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
windows: required
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab

## Thẩm quyền và phạm vi

R14 kế thừa bản r13 ở commit `319c19e740e95a25ede358faed29d1c9029751c7`, SHA-256 `596ad2c9c8da31edb8473b3ffa5c24b134ddb34d27968141f9e61578ee3546c9`. Ứng viên đầu vào `00d309c297d4dd545b588f69c6a9913eb37ad7fc`, tree `48a316b11d8fd3fd9bef697ccd1ba57b520dab83`, 3.247 dòng thêm, SHA-256 bundle `bc02fffaeb61ae8b97223d6bf9eb50a47853340d2aeb6beb82680e6368efe34f`. Giữ quy trình E5, nguồn artifact, commit nền và manifest Windows của r13. [Ứng viên và M4](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7605825616)

R15 kế thừa nguyên bản r14 ở commit `2f84d1f992b994182672595d0d36c3851b2f8c25`, SHA-256 `dd959915c2b1a0423494920f7d37c2124600fb10cea6322cde98c21bc4159c8e`. Ứng viên r14 dùng làm đầu vào sửa là `afd95723d8f99ad0b394138997bfde8d1394f25f`, tree `804133f6ed4519204b39003e5207a92ca3dff499`, bundle SHA-256 `c4a122ca2699e0d10ba9ef5616d0afbcc3ffbc1961d9299f9de82b25d7e91990`. [Biên nhận review](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7608403051)

Chủ kho `ducthangho` duyệt SHA-256 của chính bản r17 và phạm vi E5 trước khi công bố lease kế nhiệm. Quét lại các ref canonical cho toàn bộ phạm vi, kiểm tra writer trước đã dừng và đọc lại biên nhận công bố. Cổng merge vẫn cần audit và duyệt exact head riêng.

R16 kế thừa đúng đặc tả r15 SHA-256 `ab17fe38ae6a852e3a72e97dba647febec403905d300bbd2d184909920bad2e7` và giữ phần nghiệm thu đã duyệt. R16 chỉ điều chỉnh trần kích thước do bản vá đo trong scratch vượt 3.750 dòng sau khi thực hiện ca cùng lớp. [Review và quyết định r15](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7609229141)

R17 kế thừa nguyên bản r16 ở commit e169cdb620eadbceb95dfa4fafa6355f71ddbf98, SHA-256 7852d9c20a8abe8bd9bd9ccd89d3c89d660c783ccee66d4cedd8802310319c36. Bản nháp sau hai verdict trên g16 thêm 3.984 dòng, vượt trần 3.900 dòng. SHA-256 patch nháp 7920fd70d1748b94ae8695a3a484cfecd122078ab43c62fd1f995119317c9b1d. Giữ nền, 12 đường dẫn cộng dồn, delta chỉ hai tệp PowerShell và các mốc nghiệm thu. Ứng viên g16 để đối chiếu là 15b05ff0fb9d871eb9d4559da2f16b68db49e7fe, tree 97f6a6e81c106d5b3b80c3d491f92d074d1edc33. [Verdict g16](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7611868084) · [Biên nhận nháp](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7612853621)

Phạm vi ghi tối đa 12 đường dẫn, với trần 4.200 dòng thêm so với nền bất biến.

- `docs/adr/0060-dieu-kien-merge-va-moc-ready.md`
- `.claude/dev/packet_loop.py`
- `.claude/dev/packet_loop_test.py`
- `.claude/dev/packet_loop_markdown.py`
- `.claude/dev/packet_loop_markdown_html.mjs`
- `.claude/dev/packet_loop_markdown_lock.json`
- `.claude/dev/packet_loop_markdown_stage.py`
- `.github/workflows/ci.yml`
- `.github/workflows/packet-loop-dot-bien.yml`
- `ops/ci_duong_nhanh_test.py`
- `.claude/dev/chay-cong-windows.ps1`
- `.claude/dev/chay-cong-windows_test.ps1`

```yaml
nang_tran:
  ai_nang: "Chủ kho ducthangho, duyệt exact SHA-256 r17 và lease E5 kế nhiệm trên #1663"
  can_cu: >-
    Bản vá nháp đo 3984 dòng thêm trên nền đã duyệt. Giữ hai lớp sửa, tất cả fixture,
    12 đường dẫn cộng dồn và chỉ hai tệp Windows thay đổi so với ứng viên g16.
    Bộ chạy và fixture dùng chung hợp đồng thời hạn, kết quả và thu hồi. Land riêng từng tệp sẽ làm bộ kiểm thử đo một hợp đồng khác mã được chạy.
    Phần dư 216 dòng chỉ dành cho hai lớp parser-artifact-provisioning và windows-mirror-case-selection cùng các phản chứng của chúng trong hai tệp PowerShell. Vượt 4.200 thì dừng trước review mã theo ADR-0044.
  tran_cu: "ADR-0053 là 6 tệp/450 dòng; trần riêng r16 đã cấp là 12 tệp/3900 dòng thêm"
  tran_moi: "WP1663 r17, 12 tệp và 4200 dòng thêm"
```

Writer Codex Sol High trên Desktop. Astra XHigh và Claude Code Opus 5.5 High review mã độc lập qua launcher trên cùng exact head, tree và bundle theo ADR-0060 và ADR-0068. Áp dụng ngân sách theo comment có thẩm quyền đã đọc lại trên #1663. Tại mỗi lần cấp lease và mở review, đối chiếu actor ducthangho, SHA-256 body 56f86f6348c9ccb9976c081802795bf6e8702eeb5728314fc5ab5bb90306e82b, created_at và updated_at đều là 2026-12-11T06:16:00Z, cùng bộ đếm đã dùng. Chỉ dùng giới hạn ghi trong comment đó. [Biên nhận ngân sách](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7611936830) Kiểm bộ đếm từ biên nhận launcher trước lượt gọi tiếp theo và ghi riêng review thiết kế.

## R17 — Giới hạn thời gian chuẩn bị biên nhận

G16-W2 còn mở. Ở bản nháp g16, lượt chuẩn bị với 450 ms còn lại trả về sau 631 ms. PowerShell thoát sau 5.077 ms và fixture trả RC1. Không có setup, stager hoặc selftest khởi chạy. Chặn lượt mới chỉ chứng minh một phần của yêu cầu. [Biên nhận](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7612853621) · [Checkpoint ADR-0068](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7613018735). Trước cấp lease, đọc lại actor ducthangho, SHA-256 body 310bb5438c48044e6b7a16803139b8a4cdaf8a933f90e629c167798efe1ad9ed, loại xet_lai_cach_lam, can_cu có vai review và đủ năm khóa kiem_e. Mục sổ chỉ là quyết định xét lại cách làm.

### Hạn công việc và quyền chuẩn bị

- Tính xác minh checkout, thư mục tạm, khởi động bộ chuẩn bị và tạo nơi ghi biên nhận vào cùng hạn monotonic của cổng. Cho phép một tiến trình chuẩn bị cô lập với cơ chế thu hồi toàn cây. Nếu dùng cơ chế trong tiến trình, cơ chế ấy phải vượt đúng phản chứng bị khóa như tiến trình riêng, gồm chứng minh wrapper đã thoát khi fixture chưa nhả thao tác và không tiếp nhận được kết quả muộn.
- Với tiến trình riêng, giữ process handle từ lúc tạo và thời điểm tạo tiến trình làm danh tính. Gắn cây vào Job Object trên Windows hoặc nhóm tiến trình riêng trên POSIX trước khi cho phép thực hiện công việc chuẩn bị. Dùng đúng executable PowerShell đã xác định, không nạp profile, với mã chuẩn bị cố định do chính wrapper cung cấp. Đối số chỉ mang dữ liệu, không ghi script chạy vào thư mục tạm. Quyền giới hạn ở phạm vi thao tác, không yêu cầu tạo token Windows hay đổi quyền tài khoản. Chỉ đọc đường dẫn cần xác minh và tạo thư mục riêng dưới đích thật đã xác minh ngoài checkout. Giữ ACL Windows và quyền Unix, xác minh đích thật, danh tính thư mục và liên kết theo r16.
- Chỉ mở setup, stager hoặc selftest sau khi xác minh vị trí, quyền và kết quả đúng invocation và còn hạn. Kết quả đến muộn không được sử dụng để sinh bước sau hay xuất bản biên nhận. Mọi nhánh chuẩn bị thất bại đều có 0 lượt sinh ba bước đó.
- Bảng dưới phân loại giai đoạn chuẩn bị. Wrapper chọn trước tên thư mục riêng của lượt trước khi gọi bộ chuẩn bị và giữ tên kể cả khi nó chưa được tạo. Nếu chưa có vị trí đã xác minh thì không xuất bản biên nhận. Dòng console và hàng kết quả tổng ghi reason của công việc và reason cleanup riêng, kết quả dừng, tên dự kiến và đích đã xác minh nếu có. Khi chưa xác minh dừng, ghi thêm PID và giờ tạo của worker được giữ bằng handle, hoặc định danh Job. Người vận hành chỉ phục hồi thư mục riêng của invocation trong gốc đã xác minh sau khi xác nhận danh tính và tình trạng sử dụng. Không xóa theo một đường dẫn chưa xác minh.

| Kết quả chuẩn bị | Trạng thái công việc | Reason |
| --- | --- | --- |
| Vị trí bị từ chối theo quy tắc | ĐỎ | receipt_location |
| Xác minh vị trí lỗi vì nguyên nhân khác quá hạn | ĐỎ | receipt_location_error |
| Hết hạn trước khi xác minh xong | KHÔNG ĐO ĐƯỢC | preparation_timeout |
| Đã xác nhận thu hồi thất bại | ĐỎ | preparation_cleanup_failed |
| Chưa xác minh đã dừng và chưa có lỗi thu hồi được xác nhận | KHÔNG ĐO ĐƯỢC, giữ đích riêng nếu có | preparation_cleanup_unconfirmed |

Khi vừa quá hạn vừa chưa xác minh dừng, ghi preparation_timeout ở reason công việc và preparation_cleanup_unconfirmed ở reason cleanup. Nhánh trong tiến trình dùng cùng bảng. Nếu wrapper chưa thể tự xác minh dừng thì ghi chưa xác minh, controller chỉ xác nhận kết quả thu hồi trong bằng chứng khi đã thấy đúng wrapper thoát.

### Bằng chứng thời gian

- Controller và wrapper dùng chung đồng hồ monotonic của hệ điều hành và cùng phép đổi đơn vị. Chốt mốc bắt đầu ngay trước khi thực hiện chuẩn bị. Mốc ra quyết định phải đến trong thời gian công việc còn lại cộng sai số bộ đếm. Sai số lấy giá trị chậm nhất của 5 lượt đo bộ đếm trên cùng máy và cùng mức tải, chỉ chờ bộ đếm, không khởi động worker. Sai số vượt 100 ms thì lượt phép đo thành không đo được. Khởi động worker và xác minh vị trí vẫn tính vào hạn công việc.
- Dùng một ngân sách cleanup tối đa 10.000 ms cho cả thu hồi bộ chuẩn bị, tiến trình các pha và dọn stage của cùng cổng. Trừ thời gian cleanup đã dùng trước khi chạy phần cleanup tiếp theo, không cấp lại ngân sách. Ghi mốc bắt đầu thu hồi, thao tác thu hồi, kết quả xác minh danh tính và trạng thái dừng, thời điểm wrapper thoát và thời gian dùng vào mỗi phần. Trong fixture quá hạn, thời gian từ quyết định tới khi wrapper thoát phải nằm trong thời gian thu hồi và ghi kết quả đã đo, dưới trần cleanup chung. Chỉ tính thao tác thu hồi có bằng chứng và ghi kết quả của chính lượt vào khoảng này, không tính chờ thao tác chậm tự xong. Sau bản ghi cuối, phần thoát runtime tối đa 250 ms, được đo riêng và nằm trong cùng trần cleanup. Chứng minh không dùng một thời gian chờ hết tự nhiên để làm mốc đã thu hồi.
- Nghiệm thu bắt buộc ở Desktop trên exact head: một lượt vị trí hợp lệ và đúng hạn, một lượt vị trí bị từ chối, và hai lượt giữ thao tác chuẩn bị kẹt ở xác minh và ở tạo thư mục. Fixture dùng controller tách khỏi wrapper. Trước mốc ra quyết định, controller phải ghi bằng chứng dương thao tác cần đo đã vào trạng thái giữ. Controller giữ tín hiệu khóa qua hạn công việc, sai số và trần cleanup, hoặc chỉ nhả sau khi đo được wrapper đã thoát. Chỉ tính ca đạt nếu lúc xác nhận wrapper thoát, controller chứng minh tín hiệu vẫn khóa và thao tác chưa tự hoàn tất. Thiếu một trong hai bằng chứng thì ca đỏ. Tác động thu hồi tiến trình được xác minh tách với việc tự hoàn tất. Cơ chế giữ do controller áp dụng ngoài tiến trình, hoặc qua điểm đo đã có trong byte của ứng viên do controller kích hoạt và không đáp ứng hủy hợp tác của wrapper. Điểm đo chỉ đọc tín hiệu kích hoạt tại chính thao tác bị giữ. Logic quyết định và thu hồi của wrapper không đổi theo tín hiệu này. Lượt Desktop bắt buộc chạy wrapper nguyên byte đã so SHA-256 với exact head, không viết lại hàm hay chèn mã vào wrapper. Nếu hết trần mà wrapper vẫn chạy, ghi ca đỏ, bộ điều khiển kết thúc fixture của nó và lưu log. Đo riêng 0 lượt setup/stager/selftest, thời điểm quyết định, thời điểm thu hồi, wrapper thoát và việc không có kết quả công bố muộn. Giữ ca đồng hồ sát hạn. Dùng fixture mô phỏng cho thu hồi thất bại xác định và chưa xác minh được đã dừng, để đo bảng trạng thái và đích riêng. Trước khi ghi lượt ứng viên đạt, dùng cùng controller và chứng minh giữ thật để đo một đối chứng âm cho mỗi điểm, xác minh và tạo thư mục. Dùng bản nháp g16 đã lưu hoặc mutation cô lập chỉ thay cách chờ cho thao tác kẹt tự hết. Mỗi đối chứng phải đỏ vì giới hạn từ quyết định đến thoát hoặc bằng chứng thu hồi, cùng với phép đo xác nhận thao tác thật sự bị giữ. Lưu định danh, hash, RC và điểm đỏ của đối chứng. Chỉ lượt ứng viên mới chạy nguyên byte exact head mới có thể cấp bằng chứng đạt.
- Đo POSIX trên runner Linux cô lập của phiên, PowerShell 7.6.10 linux-x64. Archive upstream có SHA-256 e261cabc91c78a9afe8d1e5f24731ab0d38204735ab2ec94b0af55102652e10d, executable pwsh có SHA-256 292d0d8573eaeaf44685c1b454a2d14d68f6c91d1eff42e484c73c72ba235695. Ghim hai hàm băm trước khi chạy. Dùng wrapper nguyên byte đã so exact head; mỗi điểm xác minh và tạo thư mục đều có cùng bằng chứng giữ và thu hồi như Desktop, cùng đối chứng âm đỏ vì giới hạn thoát hoặc thu hồi. Nếu dùng cơ chế trong tiến trình, chứng minh thoát tương đương khi fixture còn giữ thật. Nếu runner và bản PowerShell đã xác minh chưa sẵn sàng, ghi KHÔNG ĐO ĐƯỢC và chặn push. Giữ cả đối chứng Unix t16/t18. Ghi log các ca r17 bắt buộc vào biên nhận cổng trước push với SHA và tree ứng viên. M3/M4 tiếp tục dùng manifest 14 ID của r16. Giữ đối chứng xuất bản biên nhận và chọn ID.

## Bổ sung nghiệm thu r15

So với ứng viên r14 chỉ ghi `.claude/dev/chay-cong-windows.ps1` và `.claude/dev/chay-cong-windows_test.ps1`. Các mục r14 dưới đây tiếp tục áp dụng. Ghim `core.abbrev=7` ở các checkout Windows cô lập trước cổng trước push. [Đối chứng môi trường và ngân sách](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7608524277)

## Lớp `parser-artifact-provisioning`

G14-W1 và G14-W2 là một lớp. R15D-1 và R15D-2 yêu cầu đo đầy đủ các nhánh cùng lớp. Dùng một hạn monotonic tính bằng mili giây, từ lúc bắt đầu cổng packet-loop qua setup, staging, selftest và xả đầu ra. Tính thời gian còn lại trước mỗi bước. Giá trị bằng hoặc dưới 0 chặn bước ngay với `started=false` khi chưa chạy. Thời gian dưới một giây giữ đúng đơn vị mili giây, không rơi vào nhánh dùng hạn mặc định và không thêm sàn chờ xả sau hạn. Xác nhận dọn tiến trình thuộc lượt có ngân sách riêng, được ghi tách với thời gian chờ công việc.

Tiến trình giám sát PowerShell chọn vị trí duy nhất cho biên nhận trong cây bên ngoài checkout. Xác minh cả đường dẫn khai báo và đích thật, gồm liên kết và junction. Dùng vị trí riêng của lượt đã được xác minh trước khi bắt đầu setup. Nếu vị trí không xác minh được hoặc nằm trong checkout, không sinh setup, stager hoặc selftest. Bước chuẩn bị biên nhận tuân theo bảng r17, gồm kết quả, reason và thông tin cần ghi ở console và hàng kết quả tổng. Biên nhận giữ mã thoát thật, trạng thái từng bước, nguyên nhân, thời hạn và kết quả cleanup. Chỉ cấp stage khi đủ bốn pin và chỉ đặt biến stage cho selftest. Giữ stage khi tiến trình còn có thể dùng.

Đánh giá kết quả theo thứ tự dưới đây. Khi nhiều điều kiện cùng xảy ra, `ĐỎ` ưu tiên trước `KHÔNG ĐO ĐƯỢC`, sau đó mới đến `ĐẠT`. Có lỗi ghi biên nhận hoặc lỗi dọn đã xác nhận thì kết quả là `ĐỎ` kể cả khi bước trước quá hạn. Tiến trình còn sống và vì thế chưa dọn là trạng thái giữ stage, chưa phải lỗi dọn. RC khác 0 của một tiến trình tự thoát, đọc được và xác nhận chưa gửi lệnh dừng, luôn là `ĐỎ`, kể cả lúc đọc được RC thì đã đến hoặc qua hạn. RC phát sinh từ việc yêu cầu dừng, hoặc RC chưa xác định được nguồn, vẫn lưu nguyên và dùng trạng thái `KHÔNG ĐO ĐƯỢC` của bước quá hạn. Trạng thái cuối được tính từ các quan sát và kết quả dọn ở một điểm. Ghi nguyên tử biên nhận vào tên cuối cùng bằng file tạm cùng thư mục. Nếu ghi thất bại, không có `receipt.json` ở tên cuối, và chỉ dòng console cùng hàng kết quả tổng ghi lỗi `ĐỎ`.

| Điều kiện | Setup | Stager | Selftest |
| --- | --- | --- | --- |
| Vị trí biên nhận bị từ chối hoặc xác minh lỗi vì nguyên nhân khác quá hạn | `ĐỎ`, không sinh | Không sinh | Không sinh |
| Quá hạn chuẩn bị biên nhận | Áp bảng trạng thái r17, không sinh | Không sinh | Không sinh |
| Hết thời gian trước khi bắt đầu | `KHÔNG ĐO ĐƯỢC`, không sinh | `KHÔNG ĐO ĐƯỢC`, không sinh | `KHÔNG ĐO ĐƯỢC`, không sinh |
| Không khởi động được khi còn hạn | `KHÔNG ĐO ĐƯỢC` | `KHÔNG ĐO ĐƯỢC` | `KHÔNG ĐO ĐƯỢC` |
| Không đọc được RC | `KHÔNG ĐO ĐƯỢC` | `KHÔNG ĐO ĐƯỢC` | `KHÔNG ĐO ĐƯỢC` |
| Tự thoát RC khác 0 trước hoặc sau hạn, chưa gửi lệnh dừng | `ĐỎ` | `ĐỎ` | `ĐỎ` |
| Quá hạn trong khi chạy hoặc trong lúc dừng, ngoài trường hợp tự thoát RC khác 0 | `KHÔNG ĐO ĐƯỢC` | `KHÔNG ĐO ĐƯỢC` | `KHÔNG ĐO ĐƯỢC` |
| RC 0 nhưng xả chưa xong, hoặc đầu ra không thể đọc để xác nhận | `KHÔNG ĐO ĐƯỢC` | `KHÔNG ĐO ĐƯỢC` | `KHÔNG ĐO ĐƯỢC` |
| RC khác 0 của tiến trình tự thoát, chưa gửi lệnh dừng, còn xả chưa xong | `ĐỎ` | `ĐỎ` | `ĐỎ` |
| RC 0, đầu ra đọc được và đầy đủ nhưng chứng cứ bắt buộc thiếu hoặc sai | `ĐỎ` nếu thiếu hoặc sai JSON setup | `ĐỎ` nếu thiếu hoặc sai dòng xác minh stage hoặc pin | Áp tiêu chí selftest hiện hành |
| RC 0 và xả xong trong hạn, đủ chứng cứ của bước | Tiếp tục nếu còn hạn | Tiếp tục nếu còn hạn | `ĐẠT` khi dọn và ghi thành công |
| Dọn stage đủ điều kiện dọn mà lỗi, hoặc xuất bản biên nhận lỗi | `ĐỎ` theo ưu tiên | `ĐỎ` theo ưu tiên | `ĐỎ` theo ưu tiên |

Dùng bảng dữ liệu fixture vô hại cho từng cặp bước và trạng thái áp dụng, gồm khởi động thất bại, RC không đọc được, RC 0 xả chưa xong và tự thoát RC khác 0 sau hạn khi chưa gửi lệnh dừng. Kiểm cặp lỗi cùng lúc, gồm quá hạn kèm dọn lỗi và xả chưa xong kèm lỗi ghi. Với trường hợp còn sống, kiểm stage giữ nguyên và trạng thái cleanup. Đo biên nhận và cổng bằng cùng hàng kỳ vọng. Khi biên nhận không xuất bản được thì đối chiếu cả dòng console, hàng kết quả và khẳng định không có `receipt.json` ở tên cuối. Đo từ chối thư mục tạm nằm trong checkout và đường dẫn ngoài checkout có đích trỏ vào checkout. Hai ca này phải báo `ĐỎ` và không sinh setup. Dùng ngày giờ và bộ đếm giả cho ba giao điểm dưới một giây để tránh phụ thuộc lịch tiến trình. Giữ ca dương ở ba chế độ, thiếu hoặc sai pin, hai bước cộng dồn hết hạn, và môi trường tách của các cổng khác. Tái dùng fixture t11, t16, t18, t19, t37 khi phù hợp. Ghi rõ các nhánh xả chỉ mô phỏng trên Windows nếu fixture thật không có trên nền đó. Đo thêm entrypoint thật với các pin production.

## Lớp `windows-mirror-case-selection`

G14-T1 yêu cầu so tập ID nhận vào với tập đã thực thi khi `-ChiCa` được truyền, dùng cùng quy tắc so chữ hoa/thường của selector. Phân biệt tham số vắng và tham số có giá trị rỗng. ID rỗng, lạ hoặc thiếu làm lượt đo thất bại và báo cụ thể. Chạy toàn bộ khi không truyền tham số. Đo tập hợp lệ, hỗn hợp có ID lạ, tập chỉ có ID lạ, tham số rỗng và đường mặc định. Xác nhận đầu ra ghi chính xác các ca đã chạy.

## Đo và bàn giao

So phát hiện theo lớp và theo các ID vừa nêu. Ghi `git diff --name-only afd95723d8f99ad0b394138997bfde8d1394f25f..<H>` và xác minh chỉ có hai tệp Windows đã liệt kê. Đo `git diff --numstat 0587d3c5656ab32fd494bb92cd9d0db3a1475193 <H>` cùng giới hạn 12 tệp và 4.200 dòng thêm. Giữ biên nhận nháp 3.647 dòng, số đo bản g15 sau khi hoàn thành ca cùng lớp và các đối chứng chốt thời hạn. Phần dự trữ chỉ dành cho hai lớp parser-artifact-provisioning và windows-mirror-case-selection cùng các phản chứng của chúng trong hai tệp đã duyệt. Giữ log g14, kể cả lần launcher Astra trả `MemoryError` khi hoàn tất biên nhận. So capacity Desktop và trạng thái khoá riêng trước lượt mới. Chờ các phép đo nặng của phiên kết thúc trước khi mở hai lượt reviewer độc lập. Ghim prompt qua bản chụp của launcher. Dùng cùng exact head/tree/bundle cho review theo lớp. Kết quả g14 có thể dùng để đối chứng, còn điều kiện push trên ứng viên kế nhiệm cần biên nhận cổng trước push, M3/M4 và hai verdict trên đúng commit. Tiếp tục ghi `t30` và `t101` Windows theo kết quả thật, phân biệt với 14 ID bắt buộc. Giữ lượt RC2 và 135 biên nhận #1641.

## Hai lớp r13 kế thừa

### manifest-validation

R16-2 là phép so nhãn liên kết tham chiếu. CommonMark chỉ thu gọn dấu cách thường, tab, CR và LF tại đường so nhãn và dùng Unicode case fold. Bản dựng nội bộ Comrak v1.4.0 tách phép chuẩn hóa này tại nơi nhập định nghĩa và lookup liên kết. Helper chung cho footnote và caller khác còn dùng cùng contract. Byte nguồn ban đầu, vị trí XML, phân tích HTML Parse5, ngữ pháp của năm consumer và các ca đã đóng từ r11 tiếp tục theo r12. Đóng R16-2 bằng ca văn bản thường sai khác space/NBSP ở quyết định thật, ca hai phía có cùng NBSP, ca cùng space, tab, CRLF, Unicode case fold và first-definition precedence.

Nguồn Comrak tarball chính thức SHA-256 `3987c0f16bd07f5dc1aaf7744f8a2190e2320892070dcd03f2c130dc51fc7129`, patch nội bộ SHA-256 `10e2611570112bc4e66b2e36edf75562011f262ffb9e859814d55f56486e5f01`, Cargo.lock SHA-256 `31ae72dbf5372ec2c77ab237e13170084b3a12a2bbd94d204efe8bd0bf9c5d27`. Build Rust 1.89.0 với `--offline --locked --release --bin comrak --no-default-features --features cli,syntect-fancy --jobs 2` trong thư mục cô lập. Cargo lấy source theo checksum trong lock trước lượt build offline. Linux dùng toolchain GNU archive SHA-256 `c4f2796b10ee886001f0799bc40caea38746403a33c379d77878c4f4683f9b51`, Rust std musl SHA-256 `b098c201e26a4810536efd13f1c265ae340463cd477ad8a073b89be98d3f1f9f` và target `x86_64-unknown-linux-musl`. Windows dùng toolchain archive SHA-256 `2ff21a2b312fae4a732c02866d270cdab2109741671ba35855d884351e9ac9b8` và công cụ liên kết ghi theo biên nhận dựng. Giữ BSD-2-Clause và thông báo giấy phép của các gói đã dùng. Parser là bản dựng nội bộ dựa trên nguồn upstream, ghi đúng loại provenance.

Build Windows đặt `RUSTFLAGS=-Cdlltool=<absolute pinned MSYS2 dlltool.exe>` và dùng `x86_64-w64-mingw32-gcc.exe` từ Rust portable làm linker. Bảng SHA-256 cho binutils và năm gói DLL đi kèm có SHA-256 `d3aee1ae9abeb0f1f5691f34c3f8eb2c887d42e71eae38a05a5116bfa5eea67f`. Sau build, phép đo Windows chạy với `PATH` chỉ còn thư mục hệ điều hành. Build proof dùng thư mục scratch, process env và cache riêng.

| Artifact nội bộ | Target | SHA-256 | Biên nhận proof |
| --- | --- | --- | --- |
| `comrak-1.4.0-wp1663-linux-x64` | x86_64-unknown-linux-musl, static PIE | `da0b01c93e6cf714f3ce7724b75a2f883d046549e95381de9385485c287b2983` | `e65eb65ec4ae43893a6fbd9cab4a2919676fafb5f149d2ac6ee7074f57904100` |
| `comrak-1.4.0-wp1663-windows-x64.exe` | x86_64-pc-windows-gnu | `3369e8ad6d6cb3153c6e149c5994f1506cc152b1d61ccd50267c3742d3e025e8` | `c5dcb39d4f27a5739298830436d8d1e0bc5f617c907ee7906bd6b54c7b043c81` |

Phương án công bố dùng đúng hai binary trong bảng, bản vá `comrak-wp1663-reference-normalization.patch` đã ghim và biên nhận cùng thông báo giấy phép trong release công khai `wp1663-comrak-r13` của repo canonical `ducthangho/tra-luat`. Comrak `COPYING` có SHA-256 `27293e2353ce5d83e07331ffc423051908b062787d148193b8927d50d9873bd5`. Chủ kho phê duyệt rõ công bố artifact đúng băm trong quyết định r13. Người vận hành đối chiếu repo ID, release tag, từng tên, byte tải về và băm ngay sau công bố. Các URL dùng tiền tố cố định `https://github.com/ducthangho/tra-luat/releases/download/wp1663-comrak-r13/` với tên trong bảng. CI tải công khai qua HTTPS, kiểm SHA-256 trước stage và chạy runner theo r12. Parser nhận cấu hình stage cục bộ đã xác minh và môi trường con allowlist như r12. Khi thiếu artifact hoặc sai băm, dừng trước khi đưa code qua gate. Lưu source archive, patch, Cargo.lock, compiler, target, command, binary và license trong biên nhận dựng. Giữ quy trình E5 về push code, audit và merge độc lập với công bố binary dependency.

### parser-artifact-provisioning

Giữ SHA-256 Node 24.19.0 và Parse5/entities như r12. Với **duy nhất** Node Linux tarball đã ghim, xác minh đầy đủ đường dẫn chuẩn hóa của tất cả member, root, tên trùng, kiểu và giới hạn tài nguyên. Các symlink có tên chính xác `bin/corepack`, `bin/npm`, `bin/npx` dưới root đã ghim được ghi nhận là metadata và bỏ qua. Hai đối tượng được đọc là file thường `bin/node` và `LICENSE` đúng root và đúng định danh. Reject hardlink, kiểu không thuộc hợp đồng, link ở phần tiêu thụ và link khác ba tên trên. Chỉ stream hai file thường vào thư mục stage mới. Giữ các kiểm hiện hành với tarball Parse5/entities và verify executable trước khi chạy. Đo stager production mới trên exact head cùng Node executable hash `bc17c508ffeed0ec622934f9b7fa72f8e78da65350e63c3eceb56fa688aa5e12`. Hai phép thử cô lập đã có cùng inventory digest `1851a2e20727dfd09a1296b244d775fe57b7aa92b2e456432ef1580d26ebc244`, không có link trong cây staging.

## Hợp đồng kiểm thử và review

Kế thừa năm điểm dùng parser và mọi đối chứng r12. Đo lại trên exact candidate sau tích hợp, trên hai OS và cùng điều kiện. Đối chiếu 652 ví dụ CommonMark, 21 probe Markdown, 7 probe HTML và các ca nhãn mới. Đo Windows trong một lượt có khóa và M4 rồi 14 ca common ở mỗi vế, dùng payload manifest dưới đây. Review đủ bảng lớp của verdict gần nhất, status subclass, test path và exact-diff, cả hai reviewer chạy trên cùng SHA/tree/bundle. Audit mutation và CI/M9 dùng exact head và shard topology đã chốt. Phép thử parser r13 và số đo g12 chỉ là đầu vào đánh giá.

## Lớp phân tích đặc tả và đếm dòng activation

- Claude Code `de5fc473` trên đúng commit đầu vào kết luận approve phần mã với P0/P1/P2 đều 0 và một P3 mở. SHA-256 văn bản verdict `c7f7fadc7f3897596a94994291776d95f5b4af006cf5a9d4eae4356fbd2c1b31`.
- Dùng cùng bộ chia dòng vật lý của parser nguồn cho phép đếm marker ADR đã có. Đối chiếu LF, CRLF và CR đơn với cùng nội dung logic. Giữ quy tắc đúng một marker literal hiện hành, giữ đối chứng kiểu dòng hỗn hợp, lặp và sai ngữ pháp, kiểm tính liên tục trên first-parent và giữ định tuyến khi không có marker.
- Thay đổi ở `packet_loop.py` và `packet_loop_test.py` trong phạm vi r13. Dùng fixture Markdown cô lập với đầu vào tổng hợp. Reviewer xác minh bằng chứng tại chỗ quyết định và kiểm tách lớp so với sửa CI.

## Lớp chuẩn bị artifact và ràng buộc cấu trúc CI

- `y13_khoa_topology_cua_ci_yml_ngoai_than_run` đạt trên nền và đỏ trên ứng viên tại bước chỉ số 8 của `gate-packet-loop-manh`. `t101_packet_loop_manh_phan_hoach_dung_tap_bat_buoc` đạt trên cả hai.
- `loi_g5_workflow` trả danh sách lỗi rỗng trên cả hai vế. Giữ `.claude/dev/ci_dang_ky_test.py` ngoài phạm vi.
- Phép kiểm Windows t32 ghi thêm hai lệnh chưa có gương cho `Chuẩn bị parser packet-loop từ artifact đã ghim`, và dấu vân tay `gate-packet-loop-manh` đổi từ `c386d4cf83f3` sang `7ac25a233100`. Lỗi `don-ref selftest` và dấu vân `gate-ops` xuất hiện ở cả hai vế. Ghi riêng các kết quả đó theo điều kiện M3 đang áp dụng và đối chiếu commit nền hiện hành khi chốt scope.
- Đề xuất thêm ba đường dẫn vào lease kế nhiệm, sau review thiết kế và rà xung đột canonical.
  - `ops/ci_duong_nhanh_test.py` ghim đúng tên, vị trí, khóa và thân lệnh của bước staging. Giữ phép kiểm thứ tự, phép kiểm lệnh selftest, topology 16 mảnh và cách gộp.
  - `.claude/dev/chay-cong-windows.ps1` nhận tham số `-PacketLoopArtifactDir <đường dẫn tuyệt đối>` cho cả lần gọi mặc định, `-Muc nhanh` và `-Muc day-du`. Người đo chuẩn bị một thư mục ngoài checkout, gồm đủ bốn tệp đúng tên và pin trong `packet_loop_markdown_lock.json`: Comrak Windows từ release `wp1663-comrak-r13`, `node.exe` từ Node.js 24.19.0 Windows x64, `parse5-7.3.0.tgz` và `entities-6.0.1.tgz` từ npm. Bước chuẩn bị thư mục và biên nhận nguồn là phần tương ứng với `fetch-ci` của workflow. Entrypoint đọc các artifact đã nạp sẵn và vận hành ngoại tuyến.
  - Tạo stage mới dưới thư mục tạm riêng, ngoài checkout, theo đúng platform của tiến trình. Gọi lệnh `stage` của stager production bằng Python đã ghim, giữ các kiểm canonical path, kiểu tệp, hash, nội dung gói và inventory. Kiểm trước khi sinh tiến trình packet-loop. Khi thiếu tham số, thiếu tệp, sai hash, hoặc stage thất bại, lưu lỗi và mã thoát thật nếu đã gọi stager rồi đánh dấu cổng packet-loop chưa đạt. Bước selftest chưa được khởi chạy trong các trường hợp đó.
  - Dọn biến `PACKET_LOOP_MARKDOWN_STAGE` kế thừa khỏi môi trường tiến trình con. Chỉ cấp lại đường dẫn stage vừa xác minh cho tiến trình selftest packet-loop của lượt này. Giữ nguyên môi trường của các cổng khác, lưu lock SHA-256, inventory SHA-256, mã thoát staging và mã thoát selftest thực với nguồn hiện vật bên ngoài cây. Giải phóng stage do chính lượt chạy tạo sau khi child đã kết thúc và giữ lại biên nhận.
  - `.claude/dev/chay-cong-windows_test.ps1` đối chiếu gương thực thi trước khi thay đúng pin job phát sinh. Đo t32 và ca hành vi riêng cho chuẩn bị/parser trên Windows. Chứng minh thứ tự chuẩn bị trước kiểm thử và cơ chế chuyển lỗi khi đầu vào không đủ.
- Duy trì fetch HTTPS và checksums r13 trên CI, lệnh parser được ghim, luồng CI hiện hành và luồng mutation ban đêm. Trong t32, đối chiếu từng lệnh `fetch-ci` và `stage` với nguồn đã chuẩn bị ở Desktop và lần chạy stager thực tế trước khi ghi đúng pin `gate-packet-loop-manh`. Giữ tên và hành vi selftest đầy đủ của Windows. Đo entrypoint mặc định, `nhanh` và `day-du` với fixture cô lập, gồm đầu vào đủ, thiếu và sai hash, rồi đo entrypoint thực với artifact production đúng pin. Kiểm cấu trúc CI trên nền và ứng viên, actionlint, stage hai hệ, M3/M4 và review theo lớp exact commit/tree/bundle.

### Đồng bộ gương Windows với điều kiện Linux hiện hành

Commit `6ffdab185eaa794a633b12b82a59b5266de23120` thêm `don-ref selftest (chốt xoá ref)` dưới điều kiện `runner.os == 'Linux'`. Hai chẩn đoán t32 về tên bước này và pin `gate-ops` đã có trên nền, trước thay đổi staging của #1663. Trong hai tệp gương Windows thuộc phạm vi đề xuất, khai đúng tên bước và điều kiện Linux của workflow. Đối chiếu toàn job `gate-ops` trên commit nền và ứng viên trước khi cập nhật đúng pin của job. Lệnh Linux và điều kiện CI được bảo toàn. Chạy đầy đủ t32 và kiểm bộ t30/t34/t35 cùng bằng chứng runtime staging.

Đo trên exact ứng viên bộ 652 CommonMark, 21 đối chứng Markdown, 7 đối chứng HTML, các ca nhãn và Windows strict đủ 22. Lưu biên nhận stage production đúng pin. Trước khi lấy khóa Desktop, dùng absolute Python 3.12 cô lập và kiểm import thành công `PyYAML==6.0.3` cùng `jsonschema==4.26.0`. Giữ lượt RC 2 trước đó làm chẩn đoán riêng.

## Làm rõ theo hai verdict r5

- P3-1: dùng cách diễn giải header nhất quán với cách đọc body. Với Content-Length hợp lệ, đọc đủ đúng số byte thuộc body, chặn thiếu byte hoặc byte dư quan sát được trong buffer bằng phép kiểm không chờ. Body đầy đủ được xử lý theo ranh giới framing của HTTP, kể cả khi peer còn giữ kết nối. Với chunked, chỉ hoàn tất sau framing và trailer hợp lệ, áp cùng trần lên byte body đã bỏ framing. Với response HTTPS close-delimited, chỉ TLS close_notify hợp lệ kết thúc body. EOF đột ngột ở tầng vận chuyển trả lỗi dù JSON đã đủ và parse được. Hai mock ngoại tuyến trả chính xác cùng bytes JSON, một kết thúc bằng close_notify và một kết thúc đột ngột. Kết quả tương ứng là đạt và lỗi framing. Đóng kết nối riêng sau mỗi GET, không tái sử dụng kết nối. Ghi rõ phép kiểm byte dư quan sát được không đo byte đến sau khi kết nối đã đóng. Ca dương bao gồm Content-Length đầy đủ khi peer còn mở, chunked hoàn tất hợp lệ và close-delimited đúng trần. Ca âm bao gồm framing chunk và trailer sai, header mâu thuẫn, thiếu byte, byte dư đã có và vượt trần một byte. Mọi mẫu chạy ngoại tuyến.
- P3-2: giữ hạn tối đa 10 giây cho toàn bộ GET theo một đồng hồ monotonic, tính cả khởi động, thiết lập kết nối và đọc. Caller trả lỗi khi hết hạn và báo hủy. Chỉ worker sở hữu thao tác đóng có thể chặn. Test cả response còn gắn với connection và response đã tách. Sau hạn, không mở lại kết nối hoặc bắt đầu gửi yêu cầu mang xác thực. Ca đồng hồ giả cho TLS setup tiếp tục sau mốc hết hạn. Khẳng định caller đã trả lỗi, chưa bắt đầu bất kỳ lần gửi có xác thực nào và cleanup worker bị giữ vẫn không thể giữ caller. Chạy đối chứng với response còn gắn và đã tách khỏi connection. Ngân sách Git độc lập với thời gian HTTP. Giữ đối chứng redirect khác host, sai repo trước mọi GET và che token trên cả lỗi.
- P3-4 và nguồn đặc tả: đối chiếu độc lập nguồn đặc tả và tổ tiên của ứng viên, từ chối nguồn bắt đầu từ phần lịch sử ứng viên chưa có trên canonical. Dùng một quy tắc quét Markdown nhất quán cho manifest và trạng thái comment. Trong strict admission, đếm khai báo M10 trong byte thô và xác minh đúng một dòng hợp lệ được hiển thị. Trước activation, K1 giữ nguyên kết quả trên đặc tả legacy hợp lệ có zero khai báo M10 và kiểm zero GET. Đối chứng nguồn giữ nguyên bytes đặc tả: commit metadata được lease neo độc lập đạt, còn commit nguồn phát sinh từ lịch sử chỉ có ở ứng viên bị chặn. Giữ lịch sử first-parent và mọi điều kiện kích hoạt của r5.
- UTC RFC 3339 dạng Z: giữ so sánh phần thập phân theo độ chính xác gốc. Chấp nhận `:60Z` và phần lẻ của giây nhuận dương chỉ tại ngày UTC đã công bố trong danh sách lịch sử IERS được ghim và ghi nguồn trong mã, với thứ tự giữa giây 59 và phút kế tiếp. Từ chối `:60` ở ngày hoặc vị trí không hợp lệ và ngày chưa có trong danh sách. Không đọc dữ liệu cập nhật từ mạng trong validator. Kiểm cả mốc hợp lệ 2016-12-31 và mốc không được công bố. Đường legacy giữ hành vi parse hiện hành.
- P3-3 và P3-5: ghi test trong registry cho thiếu trường lock digest, từng lỗi riêng ID/login của measurement, subprocess xanh tách nhóm và tham chiếu sai vai. Bổ sung cả bốn ca HTTP đã đo ngoại tuyến trên r5 vào registry của ứng viên r6. Dùng bằng chứng r5 để dẫn nguồn, đo M3 và review lại trên đúng SHA ứng viên r6.

## Một hợp đồng dùng chung với #1641

| Mục | Thiết kế #1641 dual-run-v1 | #1663 r3 thi công |
| --- | --- | --- |
| Role/schema | base, candidate; exact anchor, manifest, M4, runs, per-test raw digest | Dùng chính hợp đồng này. Chỉ triển khai tập con nghiêm ngặt: common ở cả hai vế, hai trường authority null. Không thêm định dạng thứ hai. |
| Authority | Owner canonical xác nhận operator/auditor và host bằng admission; đối chiếu archive và receipt | Dùng chuỗi admission, operator measurement và archive của hợp đồng đó. Strict chỉ gọi authenticated GET repo và comment canonical theo ID. GET list issue comments của #1641 dành cho extension exception và không dùng trong strict. Không dùng endpoint do receipt chỉ định. Từ chối sai repo/issue/tác giả/hash, comment sửa hoặc không đọc được. |
| Activation | Marker windows_receipt_contract: dual-run-v1 trên first-parent master và ADR pin | Chỉ một marker cùng cơ chế M10. #1663 không phát hành marker, không bật luồng live và không chốt allowlist khi land. Việc bật strict là bước riêng trong một thay đổi activation đã review có allowlist đóng; khi đó chỉ bật strict. Nếu marker đã land trước khi freeze #1663, dừng và review lại với bản canonical. Một commit chưa land không thể kích hoạt route. |
| Legacy | Danh sách đóng, neo object phát hành lease | Dùng cùng kiểu allowlist theo tuple và raw lease blob của hồ sơ #1641, tự lập danh sách từ quan sát canonical sát activation; không lấy allowlist ứng viên, không thêm sau land. Legacy chạy offline không đổi, route mới lỗi không fallback. |
| Quan hệ và giới hạn | Thiết kế điều kiện riêng cho một số ca vắng trên nền | #1663 chỉ xử lý các ca hiện diện trên cả hai. #1641 là packet riêng, không sửa spec hoặc mã của nó. Mọi extension phải thêm qua review riêng dưới một hợp đồng canonical. Không miễn J4. |

## M10, vai trò và kiểm bằng chứng

Ghim 40-hex của ADR trong spec mà lease đã xác thực. Chọn nhánh bằng quy tắc first-parent của P3-4 bên dưới; điểm vào hiện hành của #1663 tiếp tục qua cổng legacy. Cả strict và legacy phải so tên repo chuẩn hóa từ --repo, nếu được cung cấp, với origin canonical theo P3-2. Khi có allowlist legacy sau activation, tên đã so phải khớp cả allowlist. Pin cũ hợp lệ phải có tuple và Git blob trùng allowlist đã đóng tại activation. #1663 tự đi qua cổng cũ. Khi kiểm merge tác nghiệp, dùng validator từ canonical master đã xác thực; validator mới của ứng viên chỉ chạy selftest với fixtures ngoại tuyến. Không có cờ hoặc giá trị fixture cho phép tự chọn dữ liệu giả trong nhánh live.

- Role chính xác base rồi candidate; mỗi vai có git commit/tree, started_at, ended_at, subprocesses, tests. Choices test chính thức chỉ passed/failed, giữ nguyên lỗi gốc; skip, not_run, setup và bằng chứng thiếu chặn. Ghép theo (role,test_id), cả hai tập phải đúng manifest từ spec, giữ RC thật và raw digest, strict chỉ suite common; gặp suite new ở manifest thì trả lỗi, kể cả có đủ dữ liệu hoặc khai đã chạy. Hai vế chạy dưới một máy/khóa/invocation, xác minh M4 trước đo. Tiêu chí M3(a) kiểm định danh, đủ dữ liệu, tính toàn vẹn; M3(b) kiểm tập ca đỏ ứng viên là tập con của ca đỏ nền. Trong strict, sau M3(a)/(b), validator dừng chặn ngay nếu ứng viên còn bất kỳ ca đỏ. Có thể báo đường thuộc write set để phục vụ xét theo M3(c), nhưng validator này không ra quyết định M3(c) và không ghi kết quả thành passed. Việc xét theo thẩm quyền hiện hành được ghi độc lập trên exact head. Không đổi điểm của legacy hoặc tuyên bố M3(c) đã được cài khi chưa có route được review.
- Schema kế thừa nguyên trường strict trong phụ lục nguồn: manifest, dual-run-v1, measurement, archive, admission. Giữ --windows-json envelope {measurement_comment_id,receipt}, receipt là chuỗi JSON được giải mã rồi băm theo byte UTF-8. Giữ hai trường lease m3_admission_comment_id và m3_admission_body_sha256. Chỉ role base/candidate. authority_comment_id và authority_body_sha256 đều null. Admission phải xuất phát từ lease và comment chủ kho, xác nhận operator, auditor độc lập, host. Measurement và archive xuất phát từ operator được duyệt, byte UTF-8 và SHA-256 kiểm trên nguồn canonical. Cấm trường dư, khóa JSON trùng, thời gian không hợp lệ và dùng candidate làm nguồn pin. Chỉ hỗ trợ repo cá nhân có repository.owner.id/login xác minh live; nếu kho tổ chức hoặc định uỷ quyền thì dừng và review riêng. So issue_url với issue canonical. Dùng GH_TOKEN từ môi trường cho GitHub API canonical, không cache và không ghi token. Giới hạn HTTP và điều kiện nhận nguồn được chốt ở P3-1 và P3-2 bên dưới. Giới hạn tối đa 4096 ID manifest. Strict chỉ đọc tài nguyên theo ID. #1663 không đụng API khi kiểm legacy hoặc test mock.

## Lược đồ dữ liệu strict

Dùng JSON UTF-8, không bọc Markdown, từ chối trường dư, khóa trùng và số phi JSON. Băm SHA-256 trên đúng bytes UTF-8, không tái tuần tự hoá. UTC theo RFC3339 dạng Z, so bằng thời điểm đã parse. ID số phải là số nguyên JSON dương, bool bị từ chối. ID chuỗi dùng bảng ký tự [A-Za-z0-9_.-]+. Git OID là 40 hex thường, SHA-256 là 64 hex thường. gitIdentity = {commit,tree}. anchor = {repo_id,issue,revision,generation,spec_sha256,base:gitIdentity,head:gitIdentity}. Anchor và trường m4 đối chiếu Git object thật vào đúng repo/ref; receipt không tự xác lập neo. Áp dụng quy tắc đọc byte và giải mã nguồn ở P3-1.

- Frozen manifest is exactly one JSON block identified as windows_manifest in the spec blob, a nonempty array of objects {test_id,suite,path,capability,base_paths}. Strict chỉ suite common. Capability is a nonempty stable identifier in the test-ID alphabet that names the checked behavior. Path and base_paths are normalized repo-relative Git paths using slash separators, with no empty, dot or dot-dot component, backslash or absolute prefix. test_id is globally unique in manifest; base_paths contains unique entries, must be empty in strict. Reject drive-letter prefixes such as C: and any colon in the path. Bind manifest_sha256 to the raw block payload bytes. Scope mapping and alternative entry points are independently reviewed before admission.
- dual-run-v1 = {schema,anchor,manifest_sha256,host_id,invocation_id,locked_at,released_at,m4,runs,authority_comment_id,authority_body_sha256}. Authority fields both null for strict. host_id and invocation_id are nonempty strings matching the test-ID alphabet. m4 = {bundle_sha256,base_remote_ref,head_parents,prerequisites,verified_at}; parent and prerequisite arrays contain Git commit OIDs, no duplicates. Verify exact identities and parents against Git objects. base_remote_ref is full refs path.
- Each run is {role,git,started_at,ended_at,subprocesses,tests}. Exactly base and candidate, in that order. Require locked_at <= m4.verified_at <= base.started_at <= base.ended_at <= candidate.started_at <= candidate.ended_at <= released_at; each subprocess interval is ordered and contained within its run. Git equals corresponding anchor. Subprocess = {subprocess_id,suite,started_at,ended_at,rc,stdout_sha256,stderr_sha256}. RC là số nguyên JSON. Quan hệ RC với từng subprocess thực hiện theo P3-5. Each test = {test_id,suite,subprocess_id,status,reason,evidence_sha256}. passed/failed have matching suite subprocess in run, reason null and evidence_sha256 equal to the raw result record digest indexed by (role,test_id) in the operator archive inventory. Strict chỉ có suite common và status passed/failed. Mỗi subprocess phải có ít nhất một hàng đã chạy. Mỗi role phải có đúng tập ID trong manifest.
- m3-desktop-measurement-v1 = {schema,anchor,manifest_sha256,host_id,invocation_id,receipt_sha256,evidence_comment_id,evidence_sha256}. --windows-json is an envelope {measurement_comment_id,receipt}, where receipt is a UTF-8 JSON string with the dual-run-v1 keys above. Verify digest over the decoded receipt string's exact UTF-8 bytes. evidence_sha256 binds operator archive inventory containing M4, lock, subprocess and log digests. Reject unknown nested fields. Operator publishes after hashing. Consumer reads exact owner-approved operator identity and the archive inventory independently of executor.
- m3-desktop-archive-v1 = {schema,anchor,host_id,invocation_id,lock_host_id,lock_log_sha256,m4,subprocesses,results}. m4 equals the receipt's m4 object; subprocesses list {role,subprocess} with exact equality to the flattened receipt subprocesses. results list {role,test_id,evidence_sha256}, unique key (role,test_id), exactly the set of executed rows. These digests bind the corresponding raw per-test record bytes.
- m3-admission-v1 = {schema,repo_id,issue,revision,generation,spec_sha256,adr_oid,operator_id,operator_login,auditor_id,auditor_login,host_id}. Khớp repo_id với ID repo canonical đã đọc, issue với lease.packet_issue, revision/generation với lease, spec_sha256 với lease.spec_hash và adr_oid với pin ADR duy nhất. Xác minh spec_path/spec_ref, spec_source_oid/spec_blob rồi băm bytes đúng Git blob. Lease strict tham chiếu comment admission qua m3_admission_comment_id và m3_admission_body_sha256.
- Truy xuất có xác thực đúng bốn tài nguyên canonical trong lượt strict hợp lệ gồm GET /repos/{owner}/{repo} và GET /repos/{owner}/{repo}/issues/comments/{id} cho admission, measurement và archive. Kiểm cả login và numeric ID của tác giả, issue_url canonical và created_at bằng updated_at. Neo admission vào tác giả là chủ repo cá nhân, measurement và archive vào operator được admission xác nhận. Áp dụng đối chiếu danh tính, host và log khóa theo P3-3. Nếu API lỗi, thiếu dữ liệu hoặc pin sai, chặn nhánh strict. Không chuyển về legacy.

## Tiêu chí chấp nhận theo năm lớp P3

R3 kế thừa review đặc tả `992bc788`, bảng lớp `ae933190` và verdict r2 `aba38873`. Các tiêu chí này chi tiết hóa tập con strict của dual-run-v1. Mọi kiểm tra âm bên dưới chỉ dùng fixture ngoại tuyến. Review r2 có thể đóng phần quy tắc còn mơ hồ của đặc tả. Chỉ review trên ứng viên exact SHA mới được đóng phần triển khai từng P3.

### P3-1 — `raw-body-digest-and-cap`

- Đọc HTTP body theo từng khối, đếm số byte thực tế trước giải mã JSON. Yêu cầu biểu diễn identity để cùng áp giới hạn trên bytes HTTP body đã bỏ framing và bytes đưa vào JSON parser. Từ chối Content-Encoding khác identity, kể cả khi chưa vượt trần. Chấp nhận tối đa 1.048.576 byte ở mỗi response. Kiểm trước khi nối từng khối vào bộ đệm; đọc kiểm phần tiếp theo khi đã chạm giới hạn, dừng ngay khi phát hiện byte thứ 1.048.577. Đóng luồng khi hoàn tất ranh giới framing hoặc gặp lỗi. Với Content-Length, từ chối giá trị không hợp lệ, vượt trần, hoặc lệch số byte theo quy tắc quan sát ở phần R6. Với chunked đọc hết framing hợp lệ. Với close-delimited đọc đến EOF hợp lệ. Body lỗi đọc, UTF-8 lỗi hoặc không đúng JSON bị chặn.
- Giải mã đúng một JSON envelope từ REST. Sau khi xác minh metadata canonical, băm bytes UTF-8 của giá trị chuỗi `body` đã được JSON envelope giải mã, giữ nguyên khoảng trắng, xuống dòng và code point. So digest admission với `m3_admission_body_sha256` đã neo trong lease. So digest archive với `evidence_sha256` đã neo trong measurement. Xác minh `receipt_sha256` riêng trên bytes UTF-8 của chuỗi `receipt` đã giải mã từ input envelope. Cấm ép kiểu, chuẩn hóa văn bản hoặc serialize lại nội dung trước khi băm. Chuỗi chứa surrogate lẻ bị từ chối khi encode UTF-8 strict.
- Đóng lớp trên candidate bằng ca dương đúng trần và ca âm vượt một byte, có và không có Content-Length, header thấp hơn số byte, lỗi đọc, nội dung UTF-8 lỗi, và digest lệch do riêng một khoảng trắng hoặc xuống dòng. Mock ghi nhận số byte chuyển vào parser, luồng được đóng và JSON decoder nhận đúng một lần các response hợp lệ.

### P3-2 — `http-redirect-credential-isolation`

- Trước mọi GET, lấy repo từ remote `origin` canonical. Chuẩn hóa owner/repo từ origin GitHub và `--repo` nếu có, so không phân biệt hoa thường theo GitHub, bỏ hậu tố Git `.git` ở origin. Với #1663, tên phải khớp `ducthangho/tra-luat`; khi có `--repo` thì hai tên phải đồng thời khớp nhau. Repo khác, origin không giải được về GitHub canonical hoặc `--repo` lệch đều chặn với zero GET strict. Sau đối chiếu local, khóa client vào HTTPS `api.github.com`, cổng mặc định 443. Tạo đường dẫn từ định danh đã đối chiếu theo đúng hai mẫu route đã khai. GET repository phải trả đúng tên canonical và numeric ID đã pin trước khi đọc bất kỳ comment. Nếu lệch, dừng ở request đầu tiên. Không nhận URL từ receipt, comment hoặc cấu hình gửi báo cáo. Tắt mọi redirect tự động trước request đầu tiên. Bất kỳ HTTP 3xx hoặc status khác 200 đều chặn tại request đó, kể cả redirect cùng host. Không retry. Áp thời hạn tối đa 10 giây theo đồng hồ monotonic cho toàn bộ mỗi GET, gồm đọc body. Thành công chỉ có bốn request đã nêu. Lỗi dừng sớm ở request vi phạm.
- Chỉ lấy GH_TOKEN cho header của bốn GET canonical; không đưa vào URI, body, argv, log hoặc lỗi. Giữ lỗi trả về đủ định danh bước và loại lỗi, tránh phản chiếu dữ liệu header. Đóng lớp bằng mock xác minh zero request tiếp theo khi gặp 3xx cùng host hay khác host, timeout giữa luồng, không lộ token giả trong output, zero request trên legacy, và hai ca repo âm gồm `--repo` lệch origin với zero GET, numeric ID khác với đúng một GET repository và zero GET comment. Không kiểm bằng mạng thật trong bộ fixture.

### P3-3 — `role-separation-and-lock-host`

- Xác minh cả ID số dương lẫn login của operator và auditor theo admission do chủ kho canonical xác thực. Bắt buộc `operator_id != auditor_id` và login sau chuẩn hóa theo GitHub phải khác nhau. Khớp đồng thời ID và login thực tế của operator ở comment measurement và archive. Giữ các ràng buộc tách vai khác theo ADR. Việc kiểm K6 xác minh liên kết admission, tác giả, archive và digest. Người audit độc lập đối chiếu thêm danh tính và log gốc ngoài đường GET K6.
- So cùng một `host_id` giữa admission, measurement, receipt, archive và `archive.lock_host_id`; so invocation giữa measurement, receipt và archive. Archive ràng buộc bytes lock log qua `lock_log_sha256` đúng 64 hex thường. K6 xác minh trường digest có đúng dạng, kiểm host/invocation từ archive của operator đã xác thực và kiểm digest của nguyên văn archive. Khi audit M8, người audit độc lập đối chiếu bytes log gốc, digest, host và invocation; đây là công việc của vai audit theo quy trình hiện hành. Không thêm schema proof, đầu vào CLI, quyền đọc hoặc phép GET riêng cho audit trong #1663.
- Đóng lớp bằng bộ ca đổi riêng ID, đổi riêng login, trùng ID dù hai login khác hoặc trùng login dù hai ID khác, cùng và khác chữ hoa. Thay riêng host ở từng khâu và riêng invocation ở từng khâu có trường đó. Thêm phản chứng cho thiếu hoặc sai dạng trường `lock_log_sha256` trong archive, và cho digest archive sai sau khi thay digest lock log. Khâu audit log gốc thuộc hồ sơ M8, nằm ngoài điều kiện đóng lớp của selftest K6 trên candidate.

### P3-4 — `non-shallow-first-parent-adr-activation`

- Đọc canonical refs trước lần kiểm, xác minh repo non-shallow, đọc được dãy first-parent đầy đủ và pin ADR xuất hiện trên dãy đó trước khi đọc blob của pin. Áp ba phép đo M10/ADR-0053 gồm xác nhận commit giới thiệu ADR. Trong strict admission và đặc tả đã xác thực, yêu cầu đúng một dòng `dieu_kien_merge` hợp lệ theo M10. Dòng lặp lại vẫn chặn. Đọc lịch sử blob ADR canonical từ commit giới thiệu ADR đến master trên chính dãy first-parent. Mỗi trạng thái blob ADR có thể mang tối đa một dòng marker `windows_receipt_contract: dual-run-v1`; dòng chứa khóa marker sai dạng, sai giá trị hoặc trùng là lỗi. Lần xuất hiện hợp lệ đầu tiên ở commit activation đã land thiết lập mốc kích hoạt, không cần tín hiệu phụ. Sau mốc đó, mọi blob ADR trên dãy đến master phải giữ đúng một marker hợp lệ, kể cả khi ADR có thay đổi nội dung khác. Nếu marker biến mất hoặc sai ở một commit sau mốc, chặn kể cả khi commit sau đó thêm lại. Chỉ khi toàn bộ lịch sử canonical đọc được và chưa có marker nào thì coi là trước kích hoạt. Marker riêng trong candidate, lease, receipt hoặc cờ CLI không chọn route. Tránh truy vấn HTTP mới trên đường legacy.
- R3 vẫn là thiết kế cổng chuẩn bị. Khi canonical chưa kích hoạt, đường legacy hiện hành tiếp tục vận hành; quyền grandfather cụ thể chỉ do packet activation duyệt và đóng tại thời điểm land. Sau khi kích hoạt, chọn legacy chỉ bằng đúng tuple và blob lease canonical đã có trong allowlist đóng. Mọi lỗi khi đã vào strict giữ nguyên kết quả chặn.
- Đóng lớp bằng repo fixture first-parent đầy đủ chưa có marker và vẫn chạy legacy, một lịch sử có marker hợp lệ liên tục từ activation, một lịch sử có marker hợp lệ ở commit activation rồi mất marker trên canonical, và một lịch sử thêm lại marker sau khi từng mất. Thêm đối chứng repo shallow, pin chỉ ở non-first-parent, duplicate pin, marker chỉ ở candidate, marker trùng hoặc sai ở canonical, legacy dương đúng tuple/blob, legacy âm đổi blob và strict lỗi không gọi legacy. Giữ nguyên test hành vi của lane K6 trước kích hoạt.

### P3-5 — `subprocess-rc-test-row-coupling`

- Cho từng vai, `subprocess_id` phải duy nhất trong vai. Mỗi hàng test liên kết đúng một subprocess cùng vai và suite, qua cặp `(role, subprocess_id)`. Chặn liên kết thiếu, không xác định, lệch vai/suite hoặc subprocess rỗng. Hai vai có thể dùng lại cùng chuỗi ID vì tra cứu trong phạm vi từng vai. Archive phải khớp cả vai lẫn bản ghi subprocess.
- Sau khi kiểm danh mục và tính toàn vẹn từng hàng, lập kết quả mong đợi theo từng subprocess. RC phải là số nguyên JSON, 0 khi mọi hàng của subprocess đó là `passed`, 1 khi có ít nhất một `failed` và các hàng còn lại đều thuộc `passed` hoặc `failed`. Giá trị khác, bool, dữ liệu thiếu và lỗi thiết lập đều chặn. Làm phép kiểm này trước khi xét tập ca đỏ theo M3(b). Một báo cáo có candidate còn bất kỳ ca đỏ bị chặn sau M3(a)/(b), giữ nguyên các hàng đã đo.
- Ca dương có nhiều subprocess khác nhau với RC 0 hợp lệ ở hai vai, cùng một chuỗi ID dùng lại giữa hai vai. Thêm ca base gồm cả subprocess RC 0 và RC 1 để chứng minh chỉ các hàng đúng nhóm được tính. Ca âm gồm RC 0 cho nhóm có fail, RC 1 cho nhóm toàn pass, trùng ID trong cùng vai, lẫn vai hoặc suite, orphan, subprocess rỗng và RC boolean. Ca base và candidate cùng có ca đỏ hợp lệ phải qua phép so tập của M3(b) rồi bị chặn tại strict do candidate còn đỏ.

## Bộ ca Windows của #1663

Toàn bộ 14 ID thuộc họ cong_c_k6 trong registry nền. Mỗi ID đối chiếu trong registry và chạy trên hai vai bằng cùng lệnh đã pin. Hai lượt tiền kiểm nền 7 + 7 chỉ làm bằng chứng đủ danh sách và khả năng chạy. Trình điều phối tách bằng chứng ngoài repo, ví dụ các dữ liệu dùng cho review, khỏi write set mã bên trên. Nếu bổ sung tác động đến shared parser hoặc entry point khác, duyệt lại tập ca trước khi đo.

```windows_manifest
[
  {"test_id":"cong_c_k6_dev_thieu","suite":"common","path":".claude/dev/packet_loop_test.py","capability":"k6.dev_thieu","base_paths":[]},
  {"test_id":"cong_c_k6_dev_xanh","suite":"common","path":".claude/dev/packet_loop_test.py","capability":"k6.dev_xanh","base_paths":[]},
  {"test_id":"cong_c_k6_diff_loi","suite":"common","path":".claude/dev/packet_loop_test.py","capability":"k6.diff_loi","base_paths":[]},
  {"test_id":"cong_c_k6_land_py_unknown","suite":"common","path":".claude/dev/packet_loop_test.py","capability":"k6.land_py_unknown","base_paths":[]},
  {"test_id":"cong_c_k6_luu_tru","suite":"common","path":".claude/dev/packet_loop_test.py","capability":"k6.luu_tru","base_paths":[]},
  {"test_id":"cong_c_k6_md_chu_khoa","suite":"common","path":".claude/dev/packet_loop_test.py","capability":"k6.md_chu_khoa","base_paths":[]},
  {"test_id":"cong_c_k6_mien","suite":"common","path":".claude/dev/packet_loop_test.py","capability":"k6.mien","base_paths":[]},
  {"test_id":"cong_c_k6_ps1_docs","suite":"common","path":".claude/dev/packet_loop_test.py","capability":"k6.ps1_docs","base_paths":[]},
  {"test_id":"cong_c_k6_rong","suite":"common","path":".claude/dev/packet_loop_test.py","capability":"k6.rong","base_paths":[]},
  {"test_id":"cong_c_k6_skipped","suite":"common","path":".claude/dev/packet_loop_test.py","capability":"k6.skipped","base_paths":[]},
  {"test_id":"cong_c_k6_symlink","suite":"common","path":".claude/dev/packet_loop_test.py","capability":"k6.symlink","base_paths":[]},
  {"test_id":"cong_c_k6_thieu_id","suite":"common","path":".claude/dev/packet_loop_test.py","capability":"k6.thieu_id","base_paths":[]},
  {"test_id":"cong_c_k6_tu_khoa_py","suite":"common","path":".claude/dev/packet_loop_test.py","capability":"k6.tu_khoa_py","base_paths":[]},
  {"test_id":"cong_c_k6_unknown_chot","suite":"common","path":".claude/dev/packet_loop_test.py","capability":"k6.unknown_chot","base_paths":[]}
]
```

Băm payload từ byte đầu của dấu [ đến byte cuối của dấu ], không chứa fence. Tạo file runner ID từ mảng test_id của manifest, giữ thứ tự, đối chiếu danh sách exact và pin SHA-256 byte file đầu vào trong plan. Hai băm phục vụ hai ràng buộc riêng.

## Lệnh nghiệm thu và bàn giao

Dùng Desktop cô lập, PIN riêng cho executable PowerShell, Python 3.12 và Git canonical. Tạo plan từ ngoài checkout. Neo hai checkout vào commit/tree tương ứng, khóa revision đặc tả, pin registry, source, launcher của hai vai và hash bundle ứng viên. Verifier M4 xác định nền GitHub và xác nhận bundle, commit, cha, tree, prerequisites trên exact candidate trước khi test. Ghi và đối chiếu lại pool nguồn, lệnh, pin executable, thời gian, trạng thái máy, khóa chung, Job cleanup, bộ snapshot trước/sau và raw journal theo từng cặp vai và ID. Không sửa file khi checkout đang được đo. Chỉ dùng các module staging đã đối chiếu SHA-256.

```powershell
& $PinnedPowerShell -NoProfile -File $PinnedWrapper -LockPath $SharedLock -Python $PinnedPython -PythonSha256 $PythonSHA -Runner $PinnedPairedRunner -RunnerSha256 $RunnerSHA -Plan $PinnedPlan -PlanSha256 $PlanSHA
```

Wrapper là bootstrap-lock.ps1 và runner là wp1663-paired-preflight.py. Người đo ghi lệnh exact có đường dẫn tuyệt đối, hash binary và plan theo lần đo. Mọi trường log môi trường phục vụ audit giữ trong kho hiện vật được cấp quyền. Runtime RC0 chỉ chứng minh đã thu đủ bằng chứng chẩn đoán. Để dùng cho K6 hiện hành, người đo độc lập so bốn snapshot, M4, raw job proof và hash từng hàng; kiểm M3(a)/(b)/(c), rồi mới lập payload legacy đúng head. Không ghi ca setup, ca thiếu hoặc ca đỏ thành passed. Nếu còn ca đỏ thuộc write set thì giữ nguyên raw rows và xét M3(c) theo thẩm quyền hiện hành. Ca mới ứng viên là selftest offline, nằm ngoài hai vế bắt buộc.

| Tệp nguồn runner | SHA-256 |
| --- | --- |
| bootstrap-lock.ps1 | `530745a5f1535e86ce0276b1cf3b9e01908a2bc0df3ceebeb62876b8732d95ba` |
| bootstrap-m4.py | `a1689ea7bb8126e403cda366c595d86f096389dff1d3751a2e681511a6611e38` |
| bootstrap-results-r2.py | `5ca3238a37922253198688b6ea66e4e057b316969ae089cba70a281b47927882` |
| windows-case-driver-r4.py | `26ff0fac7b4216153291ad74d1564cbe941d6085de95a123fee36f8fa7421fb4` |
| adapter-r3.py | `ada9e7c717d98b3d367919636d8e29e98703c7f7e3eafceb9aa316562f4de39b` |
| checkout-snapshot.py | `d41448aaa0becc6e88545840b18b1d780a9bb6869b20e94bc2ab0faa7c8f7070` |
| observe-job.py | `fda04061a8d721f5825e6ae97aaf2fc78289f6d17702fb463c66680ac9c4360c` |
| receipt-check.py | `bafc67ed91d4e91d7657f612764c450a9228d5f542cdf55749a6481b888084b9` |
| wp1663-paired-preflight.py | `a0795667d5596ba477eb162feec848be3523e556b860b85f2e29f2f16a903202` |

Biên nhận preflight hai commit lịch sử lưu riêng. Đủ runtime trên Desktop là điều kiện trước freeze. Preflight không cấp kết quả Windows cho candidate. CI/M9, M12, review connector, hai reviewer độc lập theo lớp trên cùng candidate, owner audit và exact SHA approval tiếp tục theo ADR-0060/0067/0068. Sau land đọc lại master, ghi sổ, rút lease và dọn checkout riêng theo quy trình.

## Tương thích và hồi quy

Khoanh route legacy bằng canonical/history như trên. Rà callers của lệnh cong-c trước khi thi công, giữ input và output tương thích hiện hành, kiểm mẫu offline #1242 với đối chứng thiếu M9 và mẫu lịch sử #1127 bị chặn do spec_ref symbolic. Không đưa mẫu hết hạn vào allowlist. Tập allowlist chính thức chỉ lập ở packet activation từ lease canonical còn hợp lệ; thông tin fixture giữ riêng.

| ID đề xuất | Dữ liệu giả và tiêu chí |
| --- | --- |
| wp1663_k6_strict_complete | Đúng 2 vai, đủ ID, khớp digest và quan hệ nguồn; báo đủ bằng chứng qua validator thuần. |
| wp1663_k6_strict_case_set | Tách từng biến thể thiếu, dư, trùng ID ở mỗi vai; strict chứa suite new hoặc authority khác null; sai vai, vắng một vế. Mỗi biến thể trả lỗi đúng lớp. |
| wp1663_k6_strict_git_identity | Sai commit/tree, cha, bundle, prerequisite, spec, manifest, generation, host hoặc invocation, và sai thứ tự locked_at/released_at. Đổi một trường của schema hoặc một giá trị Git đã neo rồi xác nhận phải bị chặn. |
| wp1663_k6_strict_result | Sai RC theo subprocess, thời gian subprocess ngoài khoảng của vai, digest subprocess hoặc hàng test lệch archive, skip/not_run/lỗi setup, đỏ mới và đỏ ứng viên còn treo. Không phát báo cáo xanh. |
| wp1663_k6_strict_source | Sai issue, lệch --repo/origin hoặc numeric repo ID, sai authority, operator, auditor, body hash, endpoint, nguồn không đọc được hoặc comment bị sửa. Kiểm strict chỉ gọi đúng bốn GET canonical để đọc repo, admission, measurement và archive. |
| wp1663_k6_strict_activation | Từ chối thiếu/trùng/sai pin, trạng thái lịch sử không đủ, lệch slug, marker do ứng viên cấp hoặc marker trùng. Lỗi strict không chuyển sang legacy. #1663 không đưa marker live vào ADR. |
| wp1663_k6_legacy_compatible | Cổng đang dùng đọc lại dữ liệu legacy và giữ kết quả. Test trên fixture offline, xác minh không gọi API mới khi legacy được chọn. |
| wp1663_k6_strict_size_and_json | Cấm key trùng, field dư, thời gian sai và body vượt 1 MiB. Tập ID từ chối trên 4096 và giới hạn body độc lập dù số ID chưa chạm trần. |

Các ca này chỉ thuộc tập selftest ứng viên. M3 dùng tập chung pin riêng. Kết quả mô phỏng không cấp biên nhận Windows, không gọi GitHub thật. M12 và review sensitive phải đo trên exact SHA sau thi công.

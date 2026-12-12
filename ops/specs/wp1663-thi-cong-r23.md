# WP1663 r23 — Ràng buộc quyền sở hữu, thời hạn và bằng chứng hoàn tất

dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
windows: required
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab

## Căn cứ và phạm vi cố định

Kế thừa nguyên văn các tiêu chí nghiệm thu và các điều kiện an toàn của [r22 lượt 3](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7645051409), tệp `ops/specs/wp1663-thi-cong-r22.md` tại `26e652f98e03131979a064105f9f6600f8d16dc0`, SHA-256 `6ba14fb3ab8ea8f5788b81d60e0f0e4d400a2b2c2959af3c00c852d0276f14e4`. Các thay đổi của r23 chỉ gồm đầu vào, dự toán, cách thực hiện và phép kiểm bổ sung bên dưới. Giữ chính xác hai lớp lỗi đang theo dõi và hai lớp đã đóng ở phạm vi mã nguồn. Không chuyển phê duyệt hay biên nhận sang SHA khác.

Đầu vào để dựng lại từ bảy blob được phép sửa là [g25](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7652696969), commit cục bộ `934704417d91290be4b1ea3c746d9657721b357a`, tree `e4eed9710385abcadea1879cb7a9dfb1c42869f4`, băm bundle `99346c941acc508b38ed38d4799d5e5c1c2e8eb22018a17428a0cefebca33aa2`. Nền và cha duy nhất giữ `0587d3c5656ab32fd494bb92cd9d0db3a1475193`. Đối chiếu blob bảy đường dẫn kế thừa với g22 `cd729892033287eacdb73aa7b0598e90c8cdea27`. Giữ danh sách đường dẫn cộng dồn theo [lease g25](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7652060520), băm write set `24a7537841fda1b747791bc2b7340e490194269624bffdf64832e0589c5b658d`. Bảy tệp cho phép sửa dưới `.claude/dev/` là `packet_loop_parser_runner.py`, `packet_loop_parser_runner_test.py`, `chay-cong-windows.ps1`, `chay-cong-windows_test.ps1`, `packet_loop_markdown_stage.py`, `packet_loop_markdown.py` và `packet_loop_test.py`. Không thêm đường dẫn. Quét toàn ref và xác nhận lại sáu điều kiện drift trước thi công, không miễn kiểm sau tích hợp.

## Trần đã duyệt, chờ quyền thi công

Ngoại lệ đã duyệt cho r22 là 14 đường dẫn và +5.200 dòng. Mốc mặc định ADR-0053 được ghi riêng trong khối dưới.

```yaml
nang_tran:
  ai_nang: ducthangho
  can_cu: "https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7652990117 — G25 đo bằng git diff --numstat từ nền đã thêm 5200 dòng. Ước lượng sau hai verdict là 145–250 dòng, phương án chọn dự tính thêm 188 dòng. Giữ nguyên 14 đường dẫn."
  tran_cu: "6 đường dẫn, +450 dòng theo ADR-0053"
  tran_moi: "14 đường dẫn, +5400 dòng từ nền"
```

Giữ nguyên ngân sách review đã duyệt, không đặt lại số lần đã dùng. Nếu không đủ, dừng trước review, báo số đo từng tệp. Không nén nhiều câu lệnh thành một dòng để vừa trần. Không được bỏ ca hay hạ yêu cầu native. Chỉ được ghi sau khi có review thiết kế độc lập, quyết định E5 của chủ kho neo đúng băm r23 và lease kế nhiệm có biên nhận. Không thay validator dùng chung hoặc tự tạo profile đã duyệt.

## Hợp đồng sau checkpoint

[Advisory Opus](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7652817904) F1–F10 được nhóm theo hai lớp dưới đây. F1 là điều kiện đầu vào cho cả hai lớp. Phải biên dịch toàn bộ năm tệp Python bằng chính Python mục tiêu với `compile(bytes, name, "exec")`, parse cả hai PowerShell, chạy kiểm thử runner bằng đường vào thực có đường dẫn import hợp lệ trên bản cô lập, kiểm mã trả về và số ca đã đến. Chặn khi lỗi, kể cả trường hợp đọc AST thành công. Kiểm chứng âm bằng bản runner g25 trả RC 1 tại dòng 447 và dương bằng mã đã sửa. Hai lượt dùng cùng interpreter. Giữ nguyên g25.

### parser-directory-object-identity

Dùng một hồ sơ sở hữu có định danh thực từ lúc tạo đến lúc đóng. Mỗi thư mục run và stage phải do bên cấp tạo và giữ đối tượng từ đầu. Nếu hệ điều hành không cung cấp thao tác nguyên tử, bên cấp phải chứng minh quyền tạo độc quyền trong thư mục cha đã giữ và ngăn mọi tác nhân khác thay mục tới khi xác nhận định danh. Nếu thiếu điều kiện, từ chối trước khi phát quyền. Dữ liệu ghi từng thành viên do bên ghi xác nhận, gồm đường dẫn tương đối, ID và băm nội dung, đệ quy cả hai hệ. Bên giám sát đối chiếu độc lập sau khi kết thúc ghi. Không lấy danh sách lúc dọn làm chứng cứ sở hữu. Dùng ràng buộc tường minh cho cả hai parser, cả Comrak trực tiếp và caller thay cho suy đoán qua tên.

Khi tạo dở, thiếu xác nhận niêm phong hoặc có thành viên lạ, giữ nguyên cả vùng để phục hồi có kiểm soát. Không dọn theo tên, không tự nhận thành viên lạ, không kết luận vùng đã biến mất. Tách trạng thái chưa xác nhận khỏi vùng trống thực sự. Nếu đã tạo dở nhưng xác minh được đầy đủ bằng sổ ghi và đối tượng gốc, bên cấp hoàn tác đúng phần vừa tạo và xác minh từng tên trước khi kết luận. Mốc ưu tiên khi mâu thuẫn là giữ nguyên nếu không chứng minh được sở hữu. WSL2 xác nhận đúng đối tượng cấp ban đầu. Caller đọc đúng byte đã được bảo vệ từ lần kiểm ID và băm. Ca dương phải quan sát đủ hai parser và dọn đúng vùng. Ca âm thêm thành viên ngoài danh sách, hỏng trước seal và thay đổi ở cấp con phải giữ nguyên đối chứng.

### parser-artifact-provisioning

Tách kiểm thử thuần, fixture native và phép nghiệm thu profile. T37 thử trên nguồn bất biến đã ghim. Mọi dữ liệu sinh theo lượt ở thư mục fixture riêng, không sinh commit mới để xin vào profile cũ. Ghim đầy đủ HEAD, tree và byte thực của các tệp được chạy, gồm `packet_loop.py`, runner, wrapper, parser, lock, driver và consumer. Từ chối khi thiếu hoặc lệch băm trước khi có tác dụng. Không cấp quyền sửa nguồn pin và trạng thái cho worker. Tách bên cấp, bên giám sát trạng thái, bên ghi và bên đọc đúng r22. Xác minh từng quyền hiệu lực độc lập. Nếu lab không có tài khoản hay profile đủ điều kiện, ghi thiếu và chặn hàng native.

Một bản ghi theo run, profile và hạn C đi từ admission tới kết luận. Cố định trước thao tác đầu tiên. Gắn biên nhận từng pha vào cùng lượt, có số thứ tự riêng cho mỗi lần quan sát. Chỉ kết luận khỏe khi có bằng chứng độc lập khớp toàn bộ, kể cả tạo, niêm phong, đọc, dọn stage, dừng actor, đóng handle và thoát thật. Xác nhận công bố trước C−1.000 ms. Mọi quyết định thu hồi phải có xác nhận dương của đúng một bên, kết quả đóng và kiểm vắng từng tên trước C−250 ms. Dùng một đồng hồ qua finish, settle và caller. Cấm cộng thêm hạn hoặc chờ đồng bộ sau C. Thiếu, muộn, trùng, sai định danh hoặc quan sát trái nhau đều giữ chặn bền. Không hạ cấp trường hợp dọn lỗi sang idle. Chứng minh cả trường hợp tốt và hỏng, kể cả khi trạng thái công bố và dọn không đồng nhất. Giữ đối chứng thời gian 450+350 ms theo r22, dùng observer độc lập đo từng điểm giữ và nhả trên cùng invocation.

## Đối chiếu Astra và nghiệm thu

Theo [Astra g25](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7652990117) và [checkpoint](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7653004982), hai lần chuyển tiếp 0/2. Review mã kế tiếp đối chiếu đủ 12 hàng của Astra và F1–F10 của Opus bằng bốn nhãn Protocol §8 rồi kết luận trên toàn lớp theo §8.3. Dùng bảng thay đổi để ưu tiên đọc và kiểm các caller, kể cả điểm gọi động. Không loại khỏi phạm vi những phần không thay đổi có liên quan.

- Đối tượng và dữ liệu. Trước khi phát quyền, kiểm toàn bộ build không thiếu mục, kể cả launcher được import, định danh volume thực chứa vùng làm việc và quyền hiệu lực các vai. Kết nối claim theo đúng đối tượng cấp trước mọi hiệu ứng của worker. Chỉ khởi tạo kênh điều khiển tối thiểu và lưu marker bảo vệ để nhận claim trước khi tạo stage hoặc khởi động công việc. Không phát tên tới caller khi observer cuối chưa xác nhận. Giữ bảo vệ suốt lượt đọc của caller đúng vai và quyền. Lỗi sau kiểm buộc thu hồi và không được ghi khỏe.
- Kiểm quyết định. Bảng bằng chứng bắt buộc theo từng đường đi được xác định trước khi quan sát. Trường hợp không phát hành vẫn cần đúng hạn, xác nhận wrapper, stage, kết thúc và quan sát không phát sinh tên. Khi thu hồi phải có xác nhận đã dừng các bên liên quan trước hành động, nhận bàn giao đầu tiên, đóng hết các tham chiếu đã cấp và kiểm vắng hai tên phân biệt đúng danh mục gốc. Kiểm riêng từng trường âm, thiếu, lệch thứ tự, quan sát muộn, đóng hỏng, mất bản ghi wrapper, danh mục chỉ còn một tên hoặc không có C. Tất cả đều phải chặn. Đo cả tình huống exit trong hạn nhưng xác nhận cuối lúc C+4 s. Không đợi lại trọn kỳ khi nhận sai số thứ tự. Bằng chứng khi khôi phục profile phải đi qua quy trình độc lập r22.
- Kiểm tích hợp. Tách các mô phỏng khỏi đường dương native. T37 dùng đúng nguồn, công cụ và lock đã ghim. Xác minh liên kết từ caller thật tới hai parser, bao gồm kiểm Git của tiến trình con bằng cấu hình riêng hợp lệ trong lab. T38 dùng cùng hạn C, không dùng hạn mới của fixture để thay kết quả thật. Giữ đủ 23 ca vòng đời, 13 ca dữ liệu lỗi và hai đối chứng dương, các ca từ chối, t37–t39 và toàn bộ điểm giữ từ r19. Phải chỉ ra ID và log từng điểm giữ, kể cả phép đo gộp và các nhánh không được chạy. Thiếu một ID thì chưa đạt.
- Trình tự. Fable 5.2 High thi công qua launcher Desktop sau cấp lease. Có thể làm song song tiền kiểm và đọc phần đã niêm. Phát hiện chuyển ngay tới executor theo lớp. Giữ nguyên từng SHA bị review và dùng vùng soạn thảo riêng. Sau kiểm tra bắt buộc, Astra XHigh độc lập và Opus 5.5 High advisory đọc cùng commit, tree, bộ chứng cứ. Trước kết luận cuối phải đạt worker đầy đủ theo Protocol §10. Không chạy M4 và M3 chính thức trên bản kỹ thuật còn đỏ. Khi đủ điều kiện, M4 xác minh bundle và M3 chạy cặp nền/ứng viên cùng máy Desktop, khóa, lệnh và 14 ID theo r22. Dùng biên nhận exact SHA cho review cuối và các cổng ADR-0060/0062. CI/M9, audit và land E5 theo quyền riêng. Bảo toàn RC2 và 135 biên nhận cũ.

## Ràng buộc thi công bổ sung từ Fable sau verdict Astra

Lượt Fable `368c9804d8b74c268f878205336c02bd`, SHA-256 biên nhận `030dcc844efc1caad724bb8823c25d012a5c8100c15d77af0b2f1aefd43681bf`. Dự toán mới 145–250 dòng trước khi thu gọn 5–15 dòng. Dự toán cũ đã được thay thế. Mốc cao có thể vượt 35–45 dòng. Đo theo Git thường xuyên, dừng khi không thể đạt trong 5.400. Dùng lại mã kiểm danh tính, quy tắc chốt kết quả và bảng đối chứng giữa hai hệ điều hành. Giữ đủ các nhánh native riêng. Không dùng tổng số dòng ròng thay số dòng thêm.

1. Chốt bản ghi ngay khi tạo và kiểm đệ quy theo hồ sơ ghi. Đòi kiểu giá trị đúng ở mọi trường, kể cả nhãn xác nhận. Đối chứng cả trước lần liệt kê đầu và sau seal. Lỗi giao tiếp hoặc sai kiểu tại seal đặt trạng thái giữ nguyên trước đường dọn. Phép kiểm 7 ca mô phỏng ở thiết kế trước chỉ mô tả điều kiện cần. Quy tắc nghiêm hơn ở đây yêu cầu giữ nguyên toàn vùng khi thiếu xác nhận.
2. T38 mô phỏng chỉ có giá trị kiểm điều phối. Để chứng minh quyền đối tượng và một đồng hồ, bắt buộc đường native độc lập với keeper thật, qua wrapper thật và cùng C, không thay bằng mô phỏng hay phát lại dấu vết đã chép. Phục hồi `stage-cleanup` tại release của keeper, đo đủ cả bảy điểm giữ của r19 và các ca gộp. Kiểm cả handle vùng và việc không đổi hạn lúc ghi hoặc nhận lặp. Chạy `python -B .claude/dev/packet_loop_parser_runner_test.py` từ đúng checkout bằng Python đã ghim, không dùng tùy chọn làm mất import module cạnh tệp. Đo một lượt khỏe và một lần cấp lại đủ các bước có quan sát độc lập trên profile lab.
3. Chọn checkout WSL2 cô lập thuộc tài khoản thực thi lab, được provisioner đối chiếu byte, HEAD và tree rồi bảo vệ chỉ đọc trước khi dùng. Kiểm Git ở đúng tiến trình con với môi trường sau khi chuẩn hóa. Không dựa vào cấu hình global của người dùng. Không sửa quyền trên checkout có sẵn. Trên Windows, dùng tài khoản worker lab riêng đã được provisioner cấp quyền tối thiểu, tách khỏi tài khoản quản lý pin và registry. Kiểm từng quyền hiệu lực trước khi dùng. Không kế thừa quyền quản trị, không tạo hoặc tự cấp tài khoản. Không đủ điều kiện hệ điều hành thì ghi chặn ngay trước phép đo liên quan.

## Đối chiếu lượt thiết kế liền trước và dự toán theo phương án đã chọn

R23 lượt 1 băm `be714fb7cb39cefbc07d139c6bf3b7edb0caa0050edeadc0cfa46a9e87e55bd2`, Astra XHigh `4cacb50a994f468ba062d36f18ab95a0`, verdict `8245801f6e7e3b82eb31a5129b94294fb9f8beff2a461c91f936413816d29f87`. Một P2 về tính khả thi của `parser-artifact-provisioning`. Lượt 2 thay dự toán trước, sửa mốc ADR-0053 và đặt phép kiểm quyết định bên dưới. Yêu cầu reviewer phân loại lại theo đúng bốn nhãn ở phạm vi thiết kế. Cả hai lớp vẫn mở ở phạm vi mã.

Lựa chọn cố định để thi công và đo trong bảy tệp hiện có:

- **Windows.** Dùng đúng đường tạo actor được quản lý hiện có trong runner, áp riêng chính sách worker hạn chế trước khi cho wrapper làm việc. Dùng năng lực đã được xác minh của lab, không thêm dịch vụ hoặc đăng nhập tài khoản trong mã. Bên cấp và giữ registry nằm ngoài wrapper. Dùng lại cơ chế hiện có để kiểm token nhưng có ma trận quyền riêng cho worker và reader. Kiểm dương worker ghi được vào đúng vùng làm việc, reader chỉ đọc được biên nhận, cả hai không sửa pin hay registry. Chạy ở ca dương của runner test trên NTFS và t37 qua đường thông thường. Dừng nếu thiếu bằng chứng. Chi phí dự tính 26 dòng trong runner và 4 dòng cho hàng kiểm quyền, trong tổng bên dưới.
- **WSL2.** Chọn bản sao checkout cô lập đúng UID của worker và xác minh byte trước khi bảo vệ chỉ đọc. Chỉ dùng cấu hình Git riêng của fixture, kể cả khi child đặt lại biến cấu hình. Không thêm ngoại lệ tin cậy Git toàn máy. Kiểm HEAD, tree và trạng thái từ child thật sau khởi tạo môi trường ở t37 WSL2. Dự tính 8 dòng xác nhận checkout, 5 dòng từ điểm gọi trực tiếp và 4 dòng harness. Bản sao do lab chuẩn bị theo r22, không tạo trình cài mới.
- **T38.** Giữ kiểm strict mode, điều phối và hợp đồng dữ liệu của adapter ở tầng mô phỏng. Không nhận bằng chứng custody hay thời hạn từ mô phỏng. Ma trận native ở runner test trên cả NTFS và WSL2 dùng lifecycle và keeper thật, có quan sát riêng và ca gộp. T37 trên cả hai hệ gọi wrapper thật, kiểm khép kín từ grant tới caller, với parser và pin thật của bộ fixture. Khi chạy t38 bổ sung phép gọi đường native của runner test và kiểm số ca đã tới kể cả hold `stage-cleanup`. Đo các hold xuyên suốt wrapper tại nhánh tích hợp native của harness với cùng C. Không đổi mock thành dấu qua cho nhánh này. Tận dụng bảng ca chung giữa hai OS. Dự tính 24 dòng trong runner cho observer độc lập, 10 dòng kiểm kết quả và 8 dòng nối harness.

| Tệp trong .claude/dev | Điểm sửa và phép đo | Dự tính thêm so với phần đã tính trên g25 |
| --- | --- | ---: |
| packet_loop_parser_runner.py | Tạo và giữ inventory, cập nhật seal 34, quyền Windows 26, checkout WSL2 8, observer 24, quyết định cuối và hạn 16, build và volume 5, sửa compile 1 | 114 |
| packet_loop_parser_runner_test.py | Ma trận quyền 4, các hàng native/hold 10, phản chứng định danh và khôi phục sức khỏe dùng bảng hiện có 8 | 22 |
| chay-cong-windows.ps1 | Grant và kiểm đúng seal 6, bảo toàn lỗi và trả caller 5, hạn chung 5 | 16 |
| chay-cong-windows_test.ps1 | Git child 4, nối native 8, giữ t37 trên nguồn ghim và xác nhận dương/âm 6 | 18 |
| packet_loop_markdown_stage.py | Session theo binding, đối chiếu inventory do stager cấp | 9 |
| packet_loop_markdown.py | Dùng giao diện session chung và chuyển bằng chứng tới hai parser | 4 |
| packet_loop_test.py | Đường gọi trực tiếp và kiểm môi trường sau khi child chuẩn hóa | 5 |
| Tổng | 114 + 22 + 16 + 18 + 9 + 4 + 5 | 188 |

Dự toán chọn 188 trong khoảng 145–250, cho tổng tạm 5.388 và 12 dòng dự phòng. Không trừ trước phần tiết kiệm. Đây là phương án dùng chung các primitive hiện có, tránh viết lại hệ cấp quyền hoặc dựng thêm một hệ kiểm native trong PowerShell. Ghi số cộng dồn thực từ `git diff --numstat 0587d3c5656ab32fd494bb92cd9d0db3a1475193 HEAD` sau từng nhóm thay đổi tại bản dựng riêng. Đo thêm từ index trước commit. Dừng trước review nếu vượt trần, hoặc nếu không đủ khả năng cung cấp bất kỳ đối chứng nào trong quyền đã giao. Không lấy số dự toán làm bằng chứng đạt.

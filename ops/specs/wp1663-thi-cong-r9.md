# WP1663 r9 — Đặc tả thi công

Issue canonical https://github.com/ducthangho/tra-luat/issues/1663
Repo canonical ducthangho/tra-luat, ID 1289195917.
Nền 0587d3c5656ab32fd494bb92cd9d0db3a1475193, tree d31f1cbc41ba2b639fea179f0c0d5c1e7205b430.
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
windows: required
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab

## Sửa đổi từ r8

R9 giữ nguyên yêu cầu, nền, ba tệp, tiêu chí Windows, reviewer và điều kiện activation đã duyệt ở r8 SHA-256 `15bdcd1abbc8f7c6ceab455b23f88d5a77fee2ddd769a39f0c44e47f745121d4`. Chỉ nâng trần dòng thêm lên **2.150**, để hoàn thành lớp `manifest-validation` được Astra `f0cc879a` ghi trên exact `bb99ea9`. Cấp lease kế nhiệm g9 cho cùng Codex Sol High trên Desktop. Áp quyền chủ kho đã giao nâng trần khi cần cho đúng phần thay đổi này. Các trần lượt review dùng hồ sơ #1663, giữ nguyên số đã dùng.

## Mục đích và phạm vi ghi

Giữ nguyên cổng K6 đang có hiệu lực. Bổ sung validator cho biên nhận Windows theo từng ID, cùng hợp đồng dual-run-v1 với #1641. Bản này đưa phần kiểm chuẩn bị vào canonical, quyền tác nghiệp vẫn đi qua cổng hiện hành. Một packet activation riêng phải duyệt mốc first-parent và tập lease legacy trước khi mở luồng mới. Phạm vi ghi mã gồm đúng ba tệp.

- `docs/adr/0060-dieu-kien-merge-va-moc-ready.md`
- `.claude/dev/packet_loop.py`
- `.claude/dev/packet_loop_test.py`

ADR ghi nhận hợp đồng chuẩn bị, quy tắc kích hoạt và nội dung hoãn kích hoạt. Không thêm marker kích hoạt trong diff này. M3 hiện hành tiếp tục đòi base và candidate chạy toàn bộ tập bắt buộc trong cùng lệnh trên Windows. Không sửa lease issuer, workflow, gateway runner hoặc các hồ sơ #1641/#1661. RC2, J4 và 135 biên nhận cũ giữ nguyên.

Đây là E5 theo ADR-0067 vì đổi mã cổng merge. Thay đổi chuẩn bị chưa mở quyền mới. Khi có activation độc lập, validator chỉ tin chủ kho canonical để chỉ định operator và auditor theo admission. Trước freeze, chủ kho duyệt SHA-256 byte đặc tả sau khi review độc lập đạt. Cấp lease E5 cần chỉ thị riêng của chủ kho đối với đúng đặc tả, nền và phạm vi trên, có biên nhận GitHub đọc lại được. Trước lease, đọc lại canonical và quét toàn bộ ba đường dẫn. Nếu nền, pin ADR, phạm vi hoặc tình trạng activation thay đổi, cập nhật revision và review lại phần bị ảnh hưởng. Audit E5 và quyết định merge neo exact head do chủ kho thực hiện.

## Executor và lease kế nhiệm r9

R9 giữ Codex CLI GPT-6.2 Sol High trên Desktop. Astra XHigh ở phiên độc lập review theo lớp trước. Claude Code Opus 5.5 High là reviewer chính thức khác nền theo ADR-0045. Hai verdict mã cùng neo exact commit, tree và bundle theo M5/M12. Giữ human readback, audit E5 và quyết định merge riêng trên exact head.

Chủ kho yêu cầu tiếp tục vá theo quy trình và cho phép nâng trần khi cần trong chỉ thị được ghi vào #1663. Cấp lease kế nhiệm g9 cho đúng E5 đã chỉ định, trên ba tệp và nền hiện hành, sau kiểm độc lập exact bản r9. Xác minh writer g8 đã kết thúc, quét các ref thay đổi và chốt đúng phạm vi ghi. G9 thay g8 hai chiều. Tạo checkout sạch từ nền nghiệm thu đã ghim rồi áp exact diff của ứng viên cục bộ `bb99ea958d68dd4eee470d821d3873aefdc7f008`, tree `17e994186a4da43df0994014a0f53f60eaa98d81`, diff SHA-256 `959ee9f802781de3e9feedc8dfb4326b2a9803cb1fff77893608dce278ce62df`, bundle SHA-256 `7ed2c739edbcd4334d0772381eabfbd8af7c1318d461777e727e111b1b89a117`.

| Mốc | Commit | Tree |
| --- | --- | --- |
| Nền bất biến cho nghiệm thu và tính diff | `0587d3c5656ab32fd494bb92cd9d0db3a1475193` | `d31f1cbc41ba2b639fea179f0c0d5c1e7205b430` |
| Ứng viên g9 duy nhất để nối tiếp | `bb99ea958d68dd4eee470d821d3873aefdc7f008` | `17e994186a4da43df0994014a0f53f60eaa98d81` |
| Ứng viên g6 (biên nhận lịch sử) | `d3a8f42e70674ba7ede53823e4d42914610c1f53` | `cef9840a8f2f618a2b0fc1c2c19a3d458629d50e` |

Ứng viên g6 có full-index patch SHA-256 `69469d4b937874692e73a1ec7ab5cb0f5e8444639667ef048e8a2971ecc5bab3` và bundle SHA-256 `cea65341fde5f859b7a28935a53559f8d32921410c33014414e922f39fe6800e`. Đây là ứng viên được review, chưa được approve. Đã xác minh lại diff, commit và tree trong một checkout Git tự chứa lấy từ canonical, đầy đủ lịch sử, sau khi một kho object phụ của checkout trước không còn truy cập được. Giữ biên nhận này làm lịch sử. Các phép đọc và nối tiếp g9 dùng checkout tự chứa neo đúng bb99ea9.

## Trần thi công

Chủ kho chỉ thị “Tiếp tục vá theo quy trình tới approve. Nâng trần khi cần, không hỏi lại.” [Biên nhận chỉ thị](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7581408382). Lượt g8 `7b962cdc` ghi nhận bản nháp dùng 2.117 dòng thêm tính từ nền, vượt trần cũ 67 dòng. Giữ 20 dòng kiểm thử mới. Ngay cả khi bỏ phần kiểm thử đó, bản nháp vẫn dùng 2.097 dòng. Executor giữ nguyên checkout ở bản vào và loại bỏ nguồn nháp sau phép đo. Đây là ước lượng đã đo của lượt thi công, chưa phải biên nhận ứng viên.

Áp **2.150 dòng thêm** cho ba tệp đã duyệt. Chênh 33 dòng so với bản nháp dành cho hiệu chỉnh sau kiểm. Đo lại từ chính nền bất biến khi có commit mã. Chốt cả năm biểu hiện còn mở trong cùng lớp. M3 Desktop, fixture và Astra review theo lớp phải dùng đúng commit mới. Giữ nguyên yêu cầu nghiêm ngặt và các ca trước.

```yaml
nang_tran:
  ai_nang: "Chủ kho ducthangho theo chỉ thị nâng trần khi cần, Issue #1663 comment 7581408382"
  can_cu: >-
    Ngoại lệ r8 dùng ba tệp và 2.050 dòng thêm. Executor g8 7b962cdc đo nháp 2.117 dòng thêm, gồm 20 dòng kiểm thử. Giữ đủ
    kiểm thử và ba tệp để xử lý lớp manifest-validation trên bb99ea9 sau
    Astra f0cc879a. Handoff stdout SHA-256 72927f80eb7af2399e8b46880bbdb5e13e3bc2f8e980a768d9b4fdfb91f2d000.
  tran_cu: "6 tệp, tối đa 450 dòng thêm theo ADR-0053"
  tran_moi: "WP1663 r9, đúng ba tệp, tối đa 2150 dòng thêm"
```

## Xử lý theo lớp sau verdict Astra 3caa79d2

- `git-source-provenance` (A1, A2, P2). K6 strict phải dùng một bối cảnh đã xác minh gồm repo, OID master hiện hành, đúng baseline lease, head, và nguồn đặc tả. Chốt bối cảnh trước mọi quyết định strict miễn Windows và dùng cùng Git reader cùng OID đã xác minh khi đọc ADR-0063 và so bản đặc tả trong candidate. Dùng dữ liệu thử nghiệm để kiểm lệch baseline khi thay đổi vốn được miễn Windows. Kiểm bản sao candidate vắng, khớp bytes và lệch bytes so với nguồn độc lập, có đối chứng nơi Git reader thường trả thông tin khác. Giữ ca master tracking chuyển sau khi so ref, mốc từ canonical đã chốt, nguồn độc lập đạt, nguồn candidate-only bị chặn, legacy trước kích hoạt và các quyền grandfather đã pin riêng. Mọi ca xác định được trước REST phải kiểm zero REST.
- `manifest-validation` (G6-3, A3, A4, A5, P2/P3). Các nơi đọc strict dùng chung kết quả nhận dạng văn bản theo vị trí: fence, span literal có thể qua dòng, code thụt dòng, HTML/comment và đoạn hiển thị thường. Giữ ranh giới dòng vật lý, khoảng trắng và tiền tố hiển thị cần để phân tích grammar K1. Giữ số lần khai M10 trên bytes thô bắt buộc, băm manifest từ bytes gốc của khối hợp lệ. Bất kỳ khai báo bị che đều không tạo quyền. Một khai báo hiển thị sai cú pháp hoặc xung đột vẫn bị K1 từ chối theo ADR-0063, kể cả khi có heading hợp lệ. Ca dương và đối chứng đi qua từng consumer cụ thể: manifest và đúng băm, M10, marker activation, định danh gói K1 và phân loại Windows. Giữ các ca N1 và F3 đóng/mở comment cũ, ca hiển thị và ca thụt dòng, và quy tắc legacy trước kích hoạt. Không thêm dependency parser vào write set.
- `mutation-anchor-uniqueness` (A6, P2). Kiểm toàn bộ registry bằng `_moc_khop_sai` trên bytes chính xác với kết quả rỗng. Khôi phục đúng một mốc có ngữ cảnh và giữ đúng đích kiểm cho bảy ID đã đo: `bien_nhan_bo_nhanh_valueerror`, `r1187_drop_ref_format`, `r1187_read_fenced_example`, `r1187_ref_tags`, `b4_bo_header_accept`, `b4_bo_header_user_agent`, `b4_bo_header_phien_ban`. Không miễn mốc lặp hoặc bỏ ca cần thiết. Chạy các kiểm trực tiếp đã đăng ký của bảy mốc để xác nhận chúng vẫn đo hành vi cũ. Tách kết quả đếm mốc, kết quả fixture, full mutant audit và M9 theo điều đo được trên exact head.
- Giữ hai lớp Astra đã đóng trên g6 gồm kết nối HTTPS canonical cho ref và phân biệt content trong diff hunk, cùng B4, K1 legacy, source provenance và toàn bộ ca đối chứng trước. Đọc bảng lớp và từng finding ở lượt ngay trước, ghi rõ lớp đóng hoặc mở theo ADR-0068. 44/44 ở `d3a8f42` là lịch sử, không tái dùng làm kết quả trên mã mới. M3 chính thức vẫn cần cả hai vế Desktop trong một invocation, M4, cleanup và biên nhận theo từng ID.

### Vòng 12 trên bb99ea9

Astra `f0cc879a` còn G6-3, A3, A4, A5 và R8-1 trong lớp `manifest-validation`. Giữ các kết luận đã đóng G8-1, R8-2, A1/A2/A6. Dùng một kết quả quét có vị trí nguồn cho cả năm nơi sử dụng, phân biệt vùng nội tuyến và HTML opaque, giữ cột phần nối tiếp của list và áp grammar K1 trên chính spelling gốc. Các fixture Markdown thông thường phải xác nhận cả hiển thị và vùng minh họa. Dữ liệu không xác định được cần chẩn đoán bảo thủ ở luồng strict khi có ảnh hưởng đến đánh giá. Giữ các biên nhận cũ theo exact SHA. [Verdict](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7581153158)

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

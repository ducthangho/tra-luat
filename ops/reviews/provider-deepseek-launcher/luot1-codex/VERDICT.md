VERDICT: request_changes

# PROVIDER-DEEPSEEK-LAUNCHER r1 · #1770 · g1 · lượt 1/10

- reviewed_sha `ec27e25117589b259b797646234057c1c14acaff` (H), tree `2db71f9250c8d6e6140833a9e54afa5682b96464`.
- Nền `177f70dbe5e2b56fcf2b66e26e847d88a65403b8` (B), tree `4f600f74eb559bacb1dbbb724c7d15dd83e99f41`. `git merge-base B H` trả về B. HEAD được giao ở trạng thái detached.
- `sha256sum SPEC.md` khớp `7241645e05135874e3a5e46fa33a198c1de1bb151c14b5bba0f2c941964fc777`, blob `3d5eeafd5942ec656fc4d56dc16a860bbef34b41`. Dùng bản theo băm và lease g1 dù lời dẫn trong bản này vẫn ghi proposed. `PROMPT.md` và snapshot trùng byte.
- `git diff B H | sha256sum` khớp diff.patch `ce5a3efc7fb20c5274e6229db3b383cc2824eab89d54daade2c4a335d553c89f`. `git diff --numstat B H` khớp cả sáu tệp được phép, +449/−8, dưới trần 450. Băm tập đường dẫn chuẩn hoá `5dedd29bc1cfa8fdd29ca5f53a14cb929744cccfad7a09a842cfaac952609404` khớp lease. `lease_publish._tinh_lop_tu_write_set` trả `sensitive`.
- Reviewer `openai_codex / codex_cli / machine`, run `c9a69d3d172641dbb2fe6f951a0f89d9` theo `runs/c9a69d3d/run.json`. Model và effort phục vụ từng yêu cầu ở thời điểm review là `KHONG_DO_DUOC`. Lease ghi executor Claude, `claude_code / machine/local`, chưa đo độc lập phiên executor. Đo offline trên Linux, Python 3.13.18, Git 2.43.0, sandbox workspace-write. Chỉ đọc cây được giao, chạy thử trên các bản sao Git cục bộ ngoài kho, checkout detached B/H, không gọi API DeepSeek hay thực hiện tác vụ LIVE. Đây là lượt đầu, chưa có finding cũ để đối chiếu.

**Windows theo ADR-0060 M3 — required.** Bước 1 không khớp vì đây là thay đổi chạy agent, ngoài làn lưu trữ M8. Bước 2 khớp cả `.claude/dev/**`, `*.sh`, dòng mã nền tảng/subprocess và khai báo bắt buộc trong đặc tả. Dừng ở bước 2. Chưa có hai lượt B/H trên cùng máy Windows chủ kho với kết quả từng ID. M3(a.1) chỉ áp cho #1748.

## Bảng lớp

Nguồn chung của từng dòng là lượt 1, H ở trên. Áp ADR-0060 M1/M2 và ADR-0068 Q1. **7 lớp mở với 21 biểu hiện.** Có 5 lớp P1 và 2 lớp P2. Không có P0 hoặc P3. M1 chưa đạt.

| class_slug | Mức | Số biểu hiện | Trạng thái | Finding · cách vá và phép kiểm đóng lớp |
|---|---|---:|---|---|
| `thu-tu-kiem-cach-ly` | P1 | 2 | Mở | F01 · Đưa cách ly lên trước cả lần gọi kiểm phiên bản đầu và mọi lần thử lại. Khi đỏ phải có 0 lần gọi CLI. |
| `bang-chung-kiem-trong` | P1 | 3 | Mở | F02 · Thống nhất số và danh tính từng kết quả giữa shell, launcher, test và tài liệu. Thử đủ, thiếu, trùng và thừa. |
| `assurance-deepseek-theo-provider` | P1 | 1 | Mở · E3 | F03 · Phân định quyền theo provider trước khi suy họ model. Cần quyết định về phạm vi sửa cổng. So B/H cho cả hai vai. |
| `ca-khong-do-dau-ra-hop-dong` | P2 | 3 | Mở | F04 · Đo sổ của lượt chạy, lệnh kiểm thực tế và bộ ba biên nhận. Ba đột biến riêng từng đầu ra phải làm đỏ đúng ca. |
| `loi-phep-do-thanh-dat` | P1 | 4 | Mở | F05 · Phân biệt lỗi đo với kết quả hợp lệ của từng phép kiểm. Lỗi hạ tầng phải làm đỏ. |
| `hoan-tac-cach-ly-thieu-trang-thai` | P1 | 4 | Mở | F06 · Ghi nhận tài nguyên tạo mới và quyền gốc. So trạng thái ban đầu với sau khi gỡ, kể cả tài nguyên có sẵn. |
| `huong-dan-goi-agent-khong-dong-bo` | P2 | 4 | Mở | F07 · Đồng bộ câu lệnh, danh sách agent, ngoại lệ của probe và trợ giúp. Thử ví dụ qua parser. |

## Findings

### F01 · `thu-tu-kiem-cach-ly` · P1

`.claude/dev/launcher.py:1592–1595,1661–1681,2764,2922–2925`, `.claude/dev/launcher_test.py:15446–15461`. Theo §7.1d, trước khi chạy agent phải có kết quả cách ly đạt. Hiện `_probe_spawn` chạy chính tệp thực thi với `--version` trước `_probe_cach_ly`. Vòng chọn lại tệp cũng gọi `_probe_spawn` trước chốt này. Kết quả đỏ chặn được lệnh chính nhưng lúc đó CLI đã chạy. Điều này cũng áp dụng cho nhánh hệ điều hành không hỗ trợ.

**Đo.** Chạy `PYTHONPATH=.claude/dev python` với `launcher_test.San`, `tao_repo`, `tao_claude_gia`, `_RDS_DS`. Gọi `launcher.main` với `run --workspace W --run-root R --agent deepseek [--bo-qua-probe fixture] -- <claude giả> -c <in biến URL>`. Ghi thứ tự bằng hàm bọc gọi lại `_probe_spawn` thật và probe cách ly giả có trạng thái. Trình đo rc=0, bốn lượt cho kết quả sau.

| Cách ly giả | Có lý do bỏ qua | Thứ tự quan sát | rc và bằng chứng |
|---|---|---|---|
| DO | không / có | version DAT → kiem-trong DO | Cả hai rc=15, sổ `hong`, giai đoạn `probe`, pid null, không có stdout lệnh chính |
| DAT | không / có | version DAT → kiem-trong DAT | Cả hai rc=0, sổ `xong`, đúng bộ ba A1, con nhận đúng URL |

Kiểm thêm vòng chọn tệp bằng `chay_cac_probe`, với ứng viên đầu giả báo ENOENT và ứng viên thứ hai báo DAT. Thứ tự đo được là version → version → kiem-trong, mã chặn 15.

**Vá và đóng lớp.** Chốt ngay khi biết agent cần cách ly, trước lần gọi CLI đầu tiên. Vẫn ghi lỗi probe vào sổ. Dùng bộ đếm lời gọi trong ca A6, kiểm không có lần nào khi đỏ, kể cả có lý do bỏ qua và nền không hỗ trợ. Khi đạt, kiểm cả thứ tự và lần chọn lại tệp. Ca hiện chỉ so mã lỗi cuối.

### F02 · `bang-chung-kiem-trong` · P1

`SPEC.md:111,146–147`, `LEASE.yaml:89`, `.claude/dev/cach_ly.sh:59–81`, `.claude/dev/launcher.py:1634–1655`, `.claude/dev/launcher_test.py:15465–15485`, `docs/GOI_AGENT_DA_NEN.md:34`. Có ba sai khác trong cùng hợp đồng đầu ra.

1. Script gộp mọi đường dẫn thành một kết quả, phát bảy dòng. Launcher ấn định 7, ca dương lấy chính hằng đó làm đáp án và tài liệu ghi 7. Đặc tả và điều kiện M-3 của lease đòi 8. Do đó launcher bác luôn mẫu đủ tám dòng theo văn bản đóng băng. §7.3 liệt kê bảy nhóm kiểm, cần thống nhất cách tách kết quả với A10.
2. Hàm chỉ đếm tiền tố nên không xác nhận có kết quả riêng cho từng mục. Một dòng trùng có thể thay cho mục thiếu.
3. Dòng phụ ngoài hai tiền tố bị bỏ qua trước khi đếm, kể cả khi hợp đồng của script nói “Đúng 7 dòng”.

**Đo.** `PYTHONPATH=.claude/dev python`, dùng `_probe_cach_ly(chay=gia, nen="linux")` với `subprocess.CompletedProcess` như ca ở dòng 15469, độc lập với hằng của launcher. Trình đo rc=0. Với rc giả 0, 0 hoặc 6 dòng trả DO, 7 dòng trả DAT, 8 dòng trả DO (`DAT 8/7`). Sáu kết quả khác nhau cộng một bản lặp trả DAT. Bảy kết quả cộng một dòng log trả DAT. Bảy kết quả cộng một DO trả DO. Đủ bảy nhưng rc giả 1 trả DO. Chưa hề dùng kết quả giả để công nhận A10 thật.

**Vá và đóng lớp.** Chốt danh sách mã kết quả độc lập, đối chiếu đúng một dòng cho mỗi mã, từ chối dữ liệu bất ngờ, để log riêng ở stderr. Đáp ứng tám dòng bằng cách tách một kiểm tra thực sự có sẵn, chẳng hạn kết quả đọc tệp cấu hình và nhóm đường dẫn cấu hình được. Nếu giữ bảy phải giải quyết chênh lệch đặc tả/lease theo thẩm quyền. Thêm đối chứng cố định vào test, đo lại thật trên Linux. Không tính việc thiếu hạ tầng tại phiên review là lỗi của diff.

### F03 · `assurance-deepseek-theo-provider` · P1 · E3 theo §9

`.claude/dev/launcher.py:190–195`, `ops/bien_nhan_v2_test.py:2247–2259,4392–4398`, `ops/bien_nhan_v2.py:188–196,421–455,712–719,751–793,1517` (consumer không đổi). Hàng mới đưa reviewer DeepSeek vào hợp đồng. Cổng ưu tiên họ/model khai tường minh, chỉ tra họ mặc định khi thiếu khai báo. Vì thế họ mặc định rỗng không đủ bảo đảm mệnh đề “không bao giờ cross_approved” của c102 và tài liệu dòng 30. Có **một thay đổi so nền ở vai reviewer**. Hành vi tương tự ở vai executor đã tồn tại trên B, không tính thêm lỗi mới.

**Đo.** Trên mỗi bản B và H, chạy `PYTHONPATH=ops python` với `bien_nhan_v2_test.v2_du()` và gọi `bnv2._thieu` trong bộ nhớ, rc trình đo 0 cả hai bên. Kiểm bộ ba `deepseek / claude_code / machine`, đối chiếu mẫu c102 với đối chứng bằng chứng model của c58/c60 và hai vị trí khai của c62. Đã quét bốn trường tên/họ tại hai vị trí, ở cả hai vai. Không tạo hoặc gửi biên nhận thật.

| Mẫu kiểm `cross_approved` | Reviewer B → H | Executor B → H |
|---|---|---|
| Không khai model hoặc model DeepSeek | Từ chối → từ chối | Từ chối → từ chối |
| Đối chứng model cùng họ bên kia | Từ chối → từ chối | Từ chối → từ chối |
| Đối chứng model có bằng chứng và khác họ bên kia | 8/8 bị từ chối → **0/8 bị từ chối** | 0/8 bị từ chối → 0/8 bị từ chối |

Đây là kết quả kiểm cấu trúc. Danh sách lỗi rỗng chưa cấp quyền merge hay chứng minh có lượt review thật. `_dot_bien(chi={"m158_ho_model_deepseek_thanh_claude"})` giết đúng c102, đối chứng c18 đạt. Ở mẫu thiếu model, sau đột biến cổng vẫn từ chối vì hai phía cùng họ Claude. Test đỏ do đổi lý do. Phép đo này chỉ bảo vệ nhánh mặc định.

**Vá và đóng lớp.** Q10(a) không bảo đảm mục tiêu ở §7.5. Báo điều phối theo E3 kèm bảng trên. §6 loại sửa cổng và thêm họ model khỏi r1. Cần phương án được phê duyệt để giới hạn assurance của provider độc lập với khai báo họ, hoặc tách việc nhận provider vào cổng cho đến khi xử lý được chính sách. Không tự sửa `ops/bien_nhan_v2.py` ngoài phạm vi. Đóng lớp khi cả ma trận đều từ chối DeepSeek đúng lý do và các cặp đã được cho phép vẫn đạt.

### F04 · `ca-khong-do-dau-ra-hop-dong` · P2

Ba ca kiểm trạng thái trung gian nhưng bỏ qua đầu ra mà tiêu chí nêu. Trên H, chạy `PYTHONPATH=.claude/dev python` với từng bản sao `launcher.py` tạm, đặt `launcher_test.LAUNCHER_DANG_DUNG` vào bản sao, gọi `chay_bo_ca` trên cả sáu ca `r1770_`. Với biên nhận dùng `PYTHONPATH=ops python`, thay riêng bảng hợp đồng trong bộ nhớ rồi gọi `_chay_1(c102…)`. Hai trình đo rc=0.

| Quan sát | Thay đổi độc lập đã chạy | Kết quả |
|---|---|---|
| A1 · `.claude/dev/launcher_test.py:15379–15401` dừng ở dict và probe | Chỉ đổi transport thành `test-mutant` khi ghi sổ thành công của DeepSeek, `launcher.py:2814` | 6/6 vẫn qua. Đo lại như F01, rc=0, cả hai sổ thành công ghi sai thật. |
| A6 · `.claude/dev/launcher_test.py:15465–15486` bỏ qua argv của hàm giả | Chỉ đổi tên chế độ shell tại `launcher.py:1645` thành một chế độ không tồn tại | 6/6 vẫn qua. Đối chứng đảo trạng thái dương của hàm, chỉ còn 5/6, đỏ đúng ca probe. |
| A8 · `ops/bien_nhan_v2_test.py:2251–2258` thiếu `transport` | Chỉ đổi vận chuyển của DeepSeek trong hợp đồng thành `machine/local` | c102 vẫn `qua`. Cổng chỉ so trường này khi có mặt, `ops/bien_nhan_v2.py:447–456`. |

Thêm phép đối chiếu F02, đổi riêng hằng 7 thành 8 cũng cho 6/6 dù script không đổi. **Cách vá chung** là lấy kỳ vọng độc lập ngay ở nơi tiêu thụ. Cho CLI giả chạy qua `main`, đọc đúng `run.json`, dùng hàm giả ghi lại argv và số lần gọi, kiểm lệnh và trạng thái riêng. Khai đủ bộ ba ở c102, thêm đối chứng sai vận chuyển. Đưa các thay đổi trên vào bảng đột biến có ca đích và đối chứng.

### F05 · `loi-phep-do-thanh-dat` · P1

`.claude/dev/cach_ly.sh:44–55,62,70–80`, đối chiếu `.claude/dev/loc_proxy.py:53–57`. Cả `kiem` và `kiem-trong` bỏ mã thoát curl. Phép kiểm GitHub chỉ đòi mã HTTP khác 200, trong khi phản hồi 401 từ dịch vụ chưa chứng minh proxy lọc từ chối CONNECT. Phép kiểm proxy gốc chỉ đòi 000. Không nhận được mã HTTP cũng có thể do lỗi TLS hoặc hết thời gian. Từ đó script có thể báo đạt khi chưa xác định được nguyên nhân.

**Đo.** Gọi `python` chạy `bash -s` trên thân `kiem_trong` trích từ H, thay lệnh đo bằng hàm giả, đường dẫn bằng fixture tạm không tồn tại, chỉ dùng trạng thái số, không nối mạng. Giữ các kết quả khác ở mức đạt. Với GitHub, các cặp (HTTP, rc curl) (401, 0), (503, 0), (000, 28) đều ra 7 DAT và rc script 0. Với phép đo proxy gốc, (000, 60) và (000, 28) cũng ra 7 DAT và rc 0. Đối chứng 200 ở một trong hai phép kiểm đều ra 6 DAT, 1 DO, rc 1. Nhánh `kiem` được đối chiếu bằng mã.

Quét các phép kiểm còn lại bằng cùng bộ giả. Hai trường hợp khác cùng cơ chế là `id -u` lỗi (chuỗi rỗng được coi là khác 0) và lệnh `env` lỗi (đường ống đếm 0). Lần lượt cho mỗi lệnh trả 1, không có stdout, cả hai lần script vẫn in 7 DAT, rc 0. Đối chứng UID 0, một đường dẫn đọc được, hoặc thiếu dữ liệu cổng gốc đều cho 1 DO, rc 1.

**Vá và đóng lớp.** Đọc UID một lần, đòi giá trị số hợp lệ và kiểm thành công của lệnh liệt kê môi trường trước khi đếm. Hai chế độ dùng chung tiêu chuẩn xác nhận từng kết quả. Bảo toàn mã lỗi, đo riêng mã phản hồi CONNECT của proxy lọc và phân biệt không kết nối được với lỗi ở bước sau. Proxy trong bản sao phát 403 và ghi `TU_CHOI`, có thể đối chiếu nhật ký để xác nhận. Không đủ dữ kiện thì báo DO. Thêm đối chứng cho từ chối đúng, phản hồi dịch vụ, lỗi TLS và timeout bằng đồ giả.

### F06 · `hoan-tac-cach-ly-thieu-trang-thai` · P1

`.claude/dev/cach_ly.sh:13–35,84–95`. `mo` có thể dùng lại trạng thái sẵn có, nhưng `dong` không biết phần nào do lượt này tạo. Bốn nhóm bị ảnh hưởng gồm tài khoản (dùng lại nhưng khi gỡ vẫn dừng toàn bộ tiến trình và xoá user), tiến trình proxy (tìm và dừng theo mẫu chung), luật iptables/ip6tables (bỏ qua tạo nếu đã có nhưng vẫn xoá khi gỡ) và quyền thư mục. Phần cuối đặc biệt liên quan thay đổi mới. `mo` nhận cả danh sách `CACH_LY_KHOA`, còn `dong` chỉ đặt 755 cho một đường dẫn cố định. Quyền ban đầu của kho có thể khác 755, thư mục tuỳ chỉnh không được khôi phục.

**Đo tĩnh.** `git diff 1b4012932:ops/eval-mo-hinh/code/cach_ly.sh HEAD:.claude/dev/cach_ly.sh` xác nhận phần gỡ kế thừa nguyên từ bộ đo cũ. Dùng `python` tách văn bản tại `dong() {`, đếm cả hai phía, rc=0. Trước/sau lần lượt có 6/0 lần nhắc KHOA, 1/0 useradd, 0/1 userdel, 1/0 pgrep, 0/2 pkill. Ba lần kiểm luật tương ứng ba lệnh gỡ. Chỉ có một điều kiện trong phần gỡ, kiểm sự tồn tại của tài khoản. Không thao tác tài khoản, quyền hoặc tường lửa thật.

**Vá và đóng lớp.** Lưu trạng thái ban đầu và quyền sở hữu tài nguyên của từng lượt, chỉ thu hồi phần đã tạo. Nếu không hỗ trợ dùng lại, dừng trước khi thay đổi tài nguyên đã có. Kiểm vòng mở/gỡ bằng đồ giả có trạng thái cho máy sạch, máy có tài nguyên trước, danh sách đường dẫn tuỳ chỉnh và mở dở dang. So trạng thái cuối với đầu. Đề xuất này áp dụng cho bản trong launcher, giữ nguyên bộ đo PR #1763.

### F07 · `huong-dan-goi-agent-khong-dong-bo` · P2

`docs/GOI_AGENT_DA_NEN.md:27–36,491–507,513`, `.claude/dev/launcher.py:278–286,6372,6385–6388`. Quét toàn bộ các chỗ nói về `--agent`, `--run-root` và `--bo-qua-probe` trong cả hai tệp. Có bốn chỗ lệch.

1. Ví dụ mới đặt `--` ngay sau `--agent deepseek`, thiếu `--run-root` bắt buộc. Sau `--`, các đối số thuộc về tiến trình con. Phần `env -i` cũng cần chỉ rõ các biến phải truyền lại để lệnh có thể dùng được.
2. Dòng 506 vẫn khẳng định chỉ có ba giá trị, mâu thuẫn mục mới.
3. Trợ giúp `run` vẫn nêu ba giá trị và nói chung rằng có lý do thì chạy tiếp khi probe hỏng, thiếu ngoại lệ cách ly.
4. Gợi ý khi gọi qua shell bỏ sót DeepSeek. Lỗi khai giá trị không hợp lệ ở dòng 279 đã liệt kê đúng cả bốn.

**Đo.** `python .claude/dev/launcher.py run --agent deepseek -- claude` trả 2, lỗi thiếu `--run-root`, dừng ở parser. `python .claude/dev/launcher.py run --help` trả 0, in danh sách cũ. `python .claude/dev/launcher.py run --run-root R -- bash` trả 2, chỉ gợi ý `claude|codex` và `khong`. Mẫu cờ đầy đủ với CLI giả qua được parser trong F01.

**Vá và đóng lớp.** Bổ sung run root ghi được bên ngoài kho trước `--`, liệt kê biến tối thiểu cần giữ trong môi trường rỗng. Sửa mục tham chiếu và cả hai lời nhắc của CLI theo cùng danh sách agent. Kiểm lại ví dụ bằng parser và ca đối chứng khi probe đỏ. A12 kiểm các cụm từ một mình chưa phát hiện mâu thuẫn này.

## Đối chiếu đặc tả

Snapshot yêu cầu A1–A10. Bản đã kiểm băm có thêm A11 và A12, nên bảng bao gồm cả hai. “Đạt ca” chỉ kết luận cho phép thử đã nêu.

| Mục | Kết quả tự đo trên H |
|---|---|
| A1 | Đạt với CLI và cách ly giả, đọc sổ thật thấy `deepseek / claude_code / machine`. B từ chối agent, mã 2. Thiếu kiểm sổ trong ca của H, xem F04. |
| A2 | Đạt. Lệnh Claude suy từ tên và host DeepSeek trả 2, nêu host và gợi ý `--agent deepseek`. B nhận thành Anthropic. |
| A3 | Đạt. Khai Claude tường minh. H trả 2 và gợi ý đúng, B vẫn ghi Anthropic. |
| A4 | Đạt. Thiếu biến, rỗng, host Anthropic và hai biến thể sai host đã có trong fixture đều trả 2. |
| A5 | Đạt. Biến vắng hoặc đúng host giữ `anthropic_claude / claude_code / machine/local` và probe trust. |
| A6 | Các ca rc=1, không có bash, giả lập win32 đều chặn. Đo thêm TimeoutExpired và darwin cũng DO. Lệnh chính không chạy khi cách ly đỏ. Thứ tự gọi CLI và chất lượng bằng chứng chưa đạt §7.1d, xem F01–F02 và F05. |
| A7 | Đạt tiêu chí delta 0, cả hai lượt vẫn rc=1. Nguồn provider đọc đúng, đổi riêng hàng DeepSeek còn hai cột trong bộ nhớ làm `_provider_chinh_tac()` báo hàng 5 có 2 cột, đòi 3. |
| A8 | c102 qua, m158 giết đúng ca. Không đạt mệnh đề chung về assurance, xem F03. Thiếu trường vận chuyển ở fixture, xem F04. |
| A9 | Đạt. ShellCheck 0.9.0 rc=0, gọi không đối số ra hướng dẫn và rc=2. |
| A10 | Chưa đo thật. Bằng chứng 7 dòng mà executor khai không đủ 8 dòng theo bản đóng băng. Chênh lệch đo được ở F02. |
| A11 | Đạt. Ruff 0.15.15, nhóm F, không lỗi trên bản sao proxy. |
| A12 | Đạt phép tìm trong mục mới sau nối dòng, bỏ câu chính sách làm phép kiểm thất bại. Chưa đạt tính dùng được của lệnh ở §7.6, xem F07. |

**Các giới hạn §6 và §7.** So `git diff --name-status B H` và đọc toàn bộ diff sáu tệp. Không sửa vai trong lease, không sửa `ops/lease_publish.py`, `ops/bien_nhan_v2.py` hoặc bảng họ model. Tác động gián tiếp vào cổng qua danh sách provider được khai E5, mức assurance xem F03. Không thêm CLI `dsh`, không thêm DeepSeek vào `_TRANSPORT_CONTRACTS`, không tự suy DeepSeek từ tên lệnh. Không dựng cách ly Windows/macOS. Không chuyển hay sửa `ops/eval-mo-hinh/`. Không thay workflow, không có sửa ngoài tập đã cấp. Chênh lệch tên ca `r1770_` so với `rds_` đúng như đã khai. `launcher_test.py:4189–4198` đòi số hàm theo mẫu `[tr]\d+_` bằng số đã đăng ký. Không tính chênh lệch này là finding.

## Đã kiểm và sạch

- `git diff --check B H` rc=0. Bản đặc tả đọc bằng `git show` ở commit lease `159ca2d197eaac8f3bebbdfcd65a2d3f3acda53c` cùng SHA-256 với bản được giao. Bảng provider §7.1a và chú thích đã đổi đúng. `git rev-parse 1b4012932:ops/eval-mo-hinh/code/loc_proxy.py HEAD:.claude/dev/loc_proxy.py` trả cùng blob `8815399401a7a0c0db4c52a7fdd1b3937dd9931e`. Proxy dùng danh sách host so bằng nhau cho CONNECT. Đường dẫn lấy proxy cùng thư mục đã có trong script nguồn. Script mới thêm lưu cổng gốc để dùng trong `kiem-trong`.
- `PYTHONPATH=.claude/dev python` gọi `_quyet_dinh_agent` trên B/H bằng môi trường giả. H so `urlsplit(...).hostname` với hằng, không so chuỗi con. Kiểm cả hai host, chữ hoa được chuẩn hoá, dấu chấm cuối bị bác. IDN mẫu và dạng punycode khác hai host đều bị bác. Cổng 443 và userinfo tách khỏi host, scheme khác vẫn qua nếu hostname đúng. Hàm không đòi HTTPS, không kiểm hợp lệ của cổng, không tự chuyển IDN sang IDNA. §7.1c chỉ đòi so host. Không coi kết quả này là chứng nhận URL hoặc đích mạng cuối. Biến rỗng/trắng được coi như vắng.
- Với lệnh Claude trực tiếp và bốn đuôi shim, cả hai nhánh khai/suy Claude đều chặn host DeepSeek. Theo quy tắc có từ B tại `launcher.py:270–289`, khai báo agent tường minh thắng tên lệnh. Phép kiểm chỉ ràng buộc agent đã quyết định, không xác minh được mâu thuẫn giữa lời khai một agent khác và chương trình thực, cũng không quan sát môi trường do wrapper tự thay đổi sau khi được gọi. Đã đối chiếu ma trận hiện hành `r1335`. Đường `run` trực tiếp kế thừa URL như F01. Trên H, mọi quyết định `--agent deepseek` được nhận đều có `probe_can=("cach_ly",)`.
- `python .claude/dev/launcher_test.py --lap-ca <tên> --lan 1` trên từng hàm `r1770_*` tại dòng 15379, 15405, 15418, 15432, 15446, 15465 và `t116_moi_ham_ca_phai_duoc_DANG_KY_bang_decorator`. Bảy lệnh đều rc=0, từng ca 1/1, không bỏ qua. `PYTHONPATH=.claude/dev python` lọc `launcher_test.DOT_BIEN` theo tên `r1770_`, đặt hai bảng hook/harness rỗng rồi gọi `chay_dot_bien()`. Đủ 10/10 giết đúng ca, trả về (0 hỏng, 0 không đo được), rc=0. Các đối chứng bổ sung ở F04.
- `python ops/bien_nhan_v2_test.py` chạy trọn hai bên. Lượt dùng để kết luận giữ nguyên ref từ cây giao, xác nhận bằng `diff` của `git show-ref` rc=0. Lần thử với clone cục bộ thông thường thiếu ref mặc định nên đã đo lại trên bản sao giữ nguyên ref. Hai lượt đo lại đều có 2/2 ca tự kiểm đạt.

| Lượt | rc | Ca đạt | Đột biến thường giết đúng đích | Có đối chứng | SHA-256 log gộp |
|---|---:|---:|---:|---:|---|
| B | 1 | 95/98 | 153/153 | 135/153 | `09ce11028990a048c0f89da9dab4156c574fb9973f5e5284dcf1a86423d2aa5b` |
| H | 1 | 96/99 | 154/154 | 136/154 | `58f04e801b48bcc4ed735718c63a638ea570c08ffc6ff20d924ee03ca1e2af00` |

Ba ca đỏ c14, c40, c76 trùng nhau, so các dòng lỗi bằng `diff -u` rc=0. `git cat-file -e <OID>^{commit}` trả 128 cho cả `4bc94325e647ee5e32373f3af30b8f83b98a90fa` và `0bf2a8a7a094d9df0a84eec807c5c5e5d89d87c2`, dù `git rev-parse --is-shallow-repository` trả false. Không quy nợ này cho H.

- `shellcheck .claude/dev/cach_ly.sh` rc=0. `bash .claude/dev/cach_ly.sh` rc=2 như yêu cầu. Thêm lỗi trích dẫn trên bản sao làm ShellCheck trả 1, SC2086. `python -m ruff check --no-cache --select F` trên `launcher.py` ở B và H, và `loc_proxy.py` ở H, cả ba rc=0. Thêm import thừa vào bản sao proxy làm Ruff trả 1, F401.
- `python .claude/dev/packet_loop.py doctrine-scan --root .` rc=0, 12 tệp, 0 chỗ chép doctrine. A12 dùng `python` cắt theo hai tiêu đề cấp 2, nối khoảng trắng, xác nhận 8/8 cụm về lệnh, probe, nền, chính sách, Trung Quốc, runuser, MCP và cờ strict. Bỏ câu chính sách trong bộ nhớ làm kết quả chuyển sang False.

## Không đo được

- **A10 thật và CLI thật.** Không dựng hay tháo cách ly hệ thống, không gọi API. Các số 7 DAT, 3 DO khi là root, 2 DO khi dùng proxy gốc và lượt thật rc=0 chỉ là lời khai của executor. Phép đo fixture ở F01 và F05 không thay được nghiệm thu này.
- **Windows.** `not_run` trên máy của chủ kho. Giả lập nền ở A6 chỉ kiểm nhánh Python. Theo M3(a) thiếu kết quả B/H trên cùng máy, nên chưa thể đối chiếu tập đỏ theo (b) hay chuyển ca đỏ trong write set cho chủ kho theo (c).
- **CI và điều kiện merge.** Không có lần đo CI thật, connector hay `full_mutant_audit` trên H trong phiên offline. M9 áp dụng vì diff chạm `.claude/dev/**` và tệp Python trong `ops/`. Cần kết quả riêng trên đúng SHA.

## Kiểm tra toàn bộ trên Linux

- Lượt đầu `python .claude/dev/launcher_test.py --nhat-ky <tệp ngoài kho>` trên H, rc=1, đạt 445/461 ca đã chạy trong 471 ca, 16 đỏ và 10 bỏ qua. Sáu ca mới và t116 đều qua. Từng ID đỏ cũng đỏ trên B khi gọi `--lap-ca <ID> --lan 1` cùng môi trường. Lượt này đặt `GIT_OPTIONAL_LOCKS=0`, làm ca r1252 kiểm cập nhật index không quan sát được thay đổi. Tám ca cần `pypdf==3.17.4` bỏ qua ở lượt đầu đã đạt 8/8 khi chạy riêng từ wheel trong cache với `PIP_NO_INDEX=1` và `PIP_FIND_LINKS` trỏ vào thư mục tạm. Hai ca còn lại cần Windows.
- Đã chạy lại 16 ID trên B khi bỏ thiết lập `GIT_OPTIONAL_LOCKS`. Ca `r1252_bo_dem_stat_lam_moi_truoc_chup` qua, 15 ID còn lại vẫn đỏ. `/tmp/.git` tồn tại trong sandbox, các fixture tạo Codex home bên dưới gặp kiểm tra tổ tiên Git. r858 và t86 chuyển sang `/var/tmp` rồi gặp Errno 30. Yêu cầu chạy lại riêng hai ca ngoài sandbox bị từ chối với thông báo `approval request failed`, không có kết quả ngoài sandbox.
- **Lượt H dùng để kết luận** chạy trọn cùng lệnh trên bản sao giữ nguyên ref, Git mặc định và wheel cục bộ. Kết quả **454/469** ca đã chạy, tổng 471, **15 đỏ**, 2 bỏ qua, rc=1. Ca r1252 đạt. Hai ca dành cho Windows là `t62_qua_han_ma_khong_giet_het_cay_phai_tra_125` và `r484_g4_windows_sid_alias_identity`. 6/6 ca r1770 và t116 đạt cả trong lượt trọn. SHA-256 log gộp `be3ef3ff273cfcb38f4b60a30999f0add27080f06b60dedebb23921039eec092`.
- Không tái lập được lời khai 469/469 trong sandbox. So ID từ nhật ký H với lượt chạy nhắm đích trên B, hiệu hai tập đỏ rỗng. Không gán 15 lỗi này cho diff, cũng không công nhận bất biến Linux xanh. Không chạy trọn launcher trên B.

<details>
<summary>15 ID đỏ trên H và cùng đỏ khi chạy riêng trên B</summary>

- `r858_goc_tam_tranh_to_tien_co_git`
- `t86_chuan_bi_nhan_ca_base64_lan_json_tho_va_tu_choi_rac`
- `r484_g2_doctor_doc_dung_home_da_materialize`
- `r484_g2_schema_truoc_freshness_va_home_materialize`
- `r484_g2_child_khong_nhan_snapshot_va_rac_chan_truoc_probe`
- `r484_g2_storage_kernel_guardrails`
- `r484_g2_recovery_probe_rollback_va_snapshot_moi`
- `r484_g2_probe_isolated_marker_va_refresh`
- `r484_g2_hook_shell_scrub_truoc_probe`
- `r484_g8_hook_scrub_kin_voi_bash_env`
- `r484_g7_materializer_khong_ghi_duoc_trang_thai_noi_dung_ly_do`
- `r484_g7_tu_choi_ghi_dung_ban_da_probe`
- `r484_g7_auth_doi_truoc_khi_thay_thi_giu_ban_moi`
- `r1335_khop_hai_cua_15_to_hop`
- `r1335_hanh_vi_codex_theo_agent_da_quyet`

</details>

**Tính toàn vẹn.** Trước và sau đo launcher, HEAD và tree của `cay-kho/` khớp H, `git status --porcelain --ignored -uall` rỗng. `git diff --quiet` và `git diff --cached --quiet` rc=0. Hai danh sách `git ls-files -z | xargs -0 sha256sum` trùng từng byte cho 19.986 tệp, SHA-256 danh sách `84159dcc9dc54ce8298355694e654d882c8af360398d965ef9b1a3c21c819e2d`. Băm `git ls-files --stage` cũng giữ nguyên. Fixture launcher sinh tệp ignored `.claude/.packet_state/session-start.ran` trên bản sao tạm. Cây được giao không có tệp đó. Đối chiếu hai mốc chỉ chứng minh không có chênh lệch quan sát được.

### Bất biến đăng ký CI

Lệnh `python .claude/dev/ci_dang_ky_test.py --chay` trên bản sao H kết thúc **rc=1, 14/21 bộ con đạt, 7 bộ đỏ**. Chạy với `GIT_OPTIONAL_LOCKS=0`, mô phỏng diff pull_request B→H theo `.github/workflows/ci.yml:1117–1126` với 2 worker và tách mảnh `ops/nhanh_don_duoc_test.py`. Không khai kết quả job gộp trên máy cục bộ. Bộ kiểm ghi nhận 36/36 mục, 4/4 hợp đồng launcher Windows, 3/3 hợp đồng Ruff CI và 2.276/2.276 phản chứng đúng. Đây là kiểm hợp đồng trong workflow, không thay lượt chạy Windows hay kết quả từng bộ con.

- `ops/wp1633_wire_control_test.py` rc=1, thiếu `/usr/bin/ssh-keygen`. Gọi lại trên B bằng `ci_dang_ky_test._chay_that(WP1633)` cũng rc=1, cùng FileNotFoundError.
- `python -B .claude/dev/mcp_gh_test.py` rc=1, 38/42 ở cả B và H. A5, A6-302, A6-303, A7 đều báo PermissionError trong nhóm ca dùng máy chủ HTTP cục bộ. Lần xin chạy lại riêng bộ này ngoài sandbox cũng trả `approval request failed`.
- `.claude/hooks/pretooluse_guard_test.py` rc=1, 41/44 khi `ruff` trên PATH là 0.16.9. `python -m ruff` ở phép đo A11 lại là 0.15.15. Chạy riêng `PATH=/usr/local/bin:$PATH PRETOOLUSE_GUARD_KHONG_DOT_BIEN=1 python .claude/hooks/pretooluse_guard_test.py` với đúng bản 0.15.15 ở đầu PATH, B và H cùng 44/44, rc=0. Kết quả gốc của lệnh tổng vẫn là đỏ.
- `ops/codex_cloud_setup_test.py` rc=1, 12/13. Đột biến `source_cung_chay_main` gặp TimeoutExpired. Bộ điều phối báo còn tiến trình con khi bộ thoát. Hai tệp script và test trùng byte B/H. Chưa chứng minh nguyên nhân trên B, không tính là hồi quy của sáu tệp.
- `ops/cloud_agent_creds_test.py` đạt 51/66, 85/143 đột biến, rc=1. Nhật ký có PermissionError và lỗi thư mục tạm dưới `/tmp/.git`. `ops/canh_tuoi_audit_test.py` đạt 513/514, rc=1, ca `n16_socket_that` báo PermissionError. `ops/canh_do_lien_tiep_test.py` đạt 54/55, rc=1, ca `transport_that` báo PermissionError. Không có lượt trọn B cho ba bộ này. SHA-256 log gộp của lệnh đăng ký `210d660191e5d9a8eb75d620ad7dca7ef7143b04549af90a3181482f71b0c158`.

## Kết luận

**CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu** phê duyệt offline trên SHA cuối, đóng các lớp P1/P2, bằng chứng A10 đúng hợp đồng, launcher Linux N/N, hai lượt Windows bắt buộc, kiểm tra đăng ký đạt, CI bắt buộc theo lease, kiểm toán đột biến M9, đối chiếu connector và duyệt của chủ kho theo M7. F03 cần đưa về điều phối theo E3 trước khi chọn cách sửa vì cổng nằm ngoài phạm vi r1. Bản hiện tại chỉ còn dư một dòng thêm so với trần. Theo §5 và §9, nếu vượt thì tách mục tài liệu M6, đo lại và xử lý E2 nếu vẫn vượt. Không nâng trần hay tự đổi tiêu chí.

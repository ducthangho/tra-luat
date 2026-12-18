VERDICT: request_changes

# #1770 · PROVIDER-DEEPSEEK-LAUNCHER r2 · g1 · review offline lượt 2

- reviewed_sha `bed0aa50a24c5930f4066a23c133be85969081b3` (H, detached), tree `4d8c23227f26b4309509556e3bd14d5655f9e9ef`.
- Nền B `177f70dbe5e2b56fcf2b66e26e847d88a65403b8`, lượt 1 L `ec27e25117589b259b797646234057c1c14acaff`. Lý do gọi lại là kiểm bảy lớp và thay đổi đặc tả r2.
- `sha256sum SPEC.md` cho `022460cdd86f766024fc8509b0aac982467ef41e21caee3489e3a41230e0f0d5`, blob `4baec40decea2fa58265c73b81a2db9264d3508a`. Khớp snapshot và lease `provider-deepseek-r2-g1-claude`. Dùng xác nhận đóng băng trong hồ sơ giao việc dù phần đầu văn bản còn chữ proposed.
- Tự đối chiếu `git diff B H`, `git diff L H` bằng `cmp` với hai patch, cả hai rc=0. `git diff --check B H` rc=0. Đúng 6 tệp, +620/−14, trong trần §5, còn 80 dòng thêm. Băm danh sách chuẩn hoá `5dedd29bc1cfa8fdd29ca5f53a14cb929744cccfad7a09a842cfaac952609404`, `ops.lease_publish._tinh_lop_tu_write_set` trả `sensitive`.
- Reviewer Codex (GPT-6, OpenAI). `runs/d2d9c498/run.json` ghi `openai_codex / codex_cli / machine`, run `d2d9c498a622455bbf15c1932cafca9c`. Không có phép đo riêng về model và effort phục vụ từng yêu cầu. Executor theo lease là Claude trên Claude Code. Không xác minh độc lập được phiên executor hay danh tính người đăng. Không cấp assurance hoặc uỷ quyền merge.
- ADR-0060 M3 bước 1 không khớp làn lưu trữ. Bước 2 khớp `.claude/dev/**`, `*.sh`, thay đổi liên quan nền tảng và khai báo đặc tả. Dừng tại bước 2, **Windows required**. Cần hai lượt B/H cùng lệnh trên máy chủ kho, kết quả theo ID đầy đủ, rồi xét tập đỏ và đưa ca đỏ thuộc write set cho chủ kho. Ngoại lệ #1748 không áp dụng. M9 đòi `full_mutant_audit`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là F01–F07 trong `VERDICT_LUOT1.md` trên L. Dưới đây là phép đo độc lập trên H, dùng B và L làm đối chứng khi cần. Mọi lệnh thử ghi ra bản sao hoặc thư mục tạm ngoài checkout. Không gọi dịch vụ thật.

| ID · class_slug | Nhãn | Bằng chứng tự đo và giới hạn |
|---|---|---|
| F01 · `thu-tu-kiem-cach-ly` | ĐÃ VÁ THẬT | Qua `main` với CLI giả, rc=1 của bash, thiếu bash, hết giờ, win32, darwin × có/không lý do bỏ probe cho 10/10 lượt rc=15, không gọi version, không chạy con, sổ hong, PID null. Hai lượt đạt ghi đúng danh tính và con nhận đúng URL. Ép chọn lại trong `chay_cac_probe` cho thứ tự DAT → version → version, DO → 15. Kết luận về thứ tự, nền ngoài Linux chỉ mô phỏng. |
| F02 · `bang-chung-kiem-trong` | VÁ HỜ | Tám mã đúng, cả khi đảo thứ tự, đều DAT. Thiếu, trùng thay thiếu, mã lạ, log, DO, rỗng, rc=1 đều bị bác. Nhưng thêm dòng trắng vẫn DAT và chạy con 2/2 lần. A10 thật chưa đo. |
| F03 · `assurance-deepseek-theo-provider` | ĐÃ VÁ THẬT | Với reviewer DeepSeek khác họ có bằng chứng, số bị bác B → L → H là 8/8 → 0/8 → 8/8. H bác cả 8/8 vì provider ngoài danh sách, đối chứng Codex hợp lệ 8/8. Ba cấu hình còn lại cũng bị bác. Đường executor tồn tại y nguyên trên B, tách riêng bên dưới. Đã kiểm phần thay đổi ở cổng theo quyết định r2. |
| F04 · `ca-khong-do-dau-ra-hop-dong` | VÁ HỜ | Chỉ sửa transport lúc ghi sổ làm A1 đỏ, đổi chế độ gọi shell làm A13 đỏ, cho lọt từng mẫu reviewer làm c102 đỏ 3/3. Nhưng đổi chương trình chạy shell, bỏ nhánh mặc định theo nền, bỏ thao tác tạo luật, gỡ proxy hoặc gọi kiểm ngoài vẫn qua ca tương ứng. Hai ca shell trả lý do bỏ qua trên nhánh win32. |
| F05 · `loi-phep-do-thanh-dat` | VÁ HỜ | `id` và `env` hỏng, mã dịch vụ, TLS thông thường và timeout thông thường đã DO. Lỗi lọc môi trường và cặp kết quả CONNECT mâu thuẫn với lỗi đo vẫn cho rc=0. Xác nhận `kiem` chuyển tiếp cùng kết quả qua runuser giả. |
| F06 · `hoan-tac-cach-ly-thieu-trang-thai` | VÁ SINH LỖI MỚI | Vòng sạch trả 751/705, bốn đối chứng có sẵn trả 3 và không đổi. Còn sót luật theo UID. Bản vá ghi trạng thái nhưng có thể ghi thiếu quyền, xoá trạng thái sau lỗi gỡ, xoá cả tệp có trước và yêu cầu xoá home chứa sổ của ví dụ. Có đo cả mở dở. Chưa tháo hệ thống thật. |
| F07 · `huong-dan-goi-agent-khong-dong-bo` | VÁ SINH LỖI MỚI | Parser nhận lệnh, bỏ run root trả 2. Help, gợi ý shell và danh sách ở dòng 519 đều đủ bốn giá trị. Giải thích PATH mới trái cả `_thuc_thi` lẫn dòng 521. Ví dụ và vòng đời sổ chưa khớp. Các gợi ý không nói về ngoại lệ bỏ probe. |

## Bảng lớp

Số ở cột biểu hiện là nhóm hành vi **còn mở** trên H, không cộng lặp theo số đầu vào hay số lần chạy. Mức trong ngoặc của lớp đóng là mức cũ. F01–F07 giữ nguyên ID từ L. F08, F09 lần đầu ghi nhận thành lớp ở lượt này.

| class_slug | Mức | Số biểu hiện | Trạng thái | ID, cách vá và phép đóng |
|---|---|---:|---|---|
| `thu-tu-kiem-cach-ly` | — (P1) | 0 | Đóng | F01 · Giữ chốt trước spawn và kiểm cả vòng thử lại khi DO/DAT. |
| `bang-chung-kiem-trong` | P1 | 1 | Mở | F02 · So từng dòng nguyên dạng, thử thêm dòng trắng. |
| `assurance-deepseek-theo-provider` | — (P1) | 0 | Đóng | F03 · Giữ bảng riêng, chạy lại ma trận hai vai với đối chứng hợp lệ. |
| `ca-khong-do-dau-ra-hop-dong` | P2 | 5 | Mở | F04 · Đo kết quả tại nơi tiêu thụ của A6/A13, A14, A15, A16 và nhánh ngoài Linux. |
| `loi-phep-do-thanh-dat` | P1 | 3 | Mở | F05 · Phân biệt lỗi lệnh với giá trị, thử đồng thời stdout và rc. |
| `hoan-tac-cach-ly-thieu-trang-thai` | P1 | 5 | Mở | F06 · Theo dõi từng tài nguyên, so hai ảnh chụp và thử gỡ lại sau lỗi. |
| `huong-dan-goi-agent-khong-dong-bo` | P2 | 3 | Mở | F07 · Đối chiếu tra PATH, nơi lưu sổ và gợi ý CLI với lệnh thật. |
| `dot-bien-shell-do-vi-thieu-tep` | P2 | 1 | Mở mới | F08 · Dựng cùng bố cục cho hai bản, bản giữ nguyên phải qua. |
| `host-claude-gop-rong-voi-vang` | P2 | 1 | Mở mới | F09 · Tách key vắng khỏi giá trị không có host, kiểm cả hai cách chọn Claude. |

Có 9 lớp trong bảng, 7 mở với 19 nhóm biểu hiện (3 P1 và 4 P2 tính theo lớp, 0 P0, 0 P3). F04 là thiếu quan sát ngay cả khi dựng đủ tệp. F08 là sai cách chấm của giàn dùng chung dù ca có thể phát hiện đúng lỗi khi chạy trực tiếp. Hai cơ chế có phép đóng độc lập. F06 đo tác động của script, F07 đo hướng dẫn sử dụng.

Theo §12, U gồm cả bảy slug lượt 1, F gồm F01, F03. **2/7 = 28,6%**. Năm lớp mang sang lần hai, không lớp đóng rồi tái mở. F08 và F09 không vào tử số. Đây là một chuyển tiếp dưới 50%, chưa đủ hai lần liên tiếp. Hồ sơ ghi số gọi 2/10 theo ADR-0055. `SPEC.md` còn khai `tran_dung_som: ADR-0069` nên Q1–Q2 áp trần thấp hơn, **lời gọi review mã thứ 2/5** theo số lượt được giao. Không reset theo revision. Trên đường state, năm ID F02, F04–F07 lặp hai lần đã chạm chốt Q4 và `packet_loop.py:3334–3339` nếu ghi nhận đủ hai lượt với ngưỡng mặc định. Cần dừng và bàn giao bằng chứng, không đổi ID để tránh chốt. Không có phép đọc state điều phối trong gói này. Bản ghi Q5 để chuyển cho điều phối có mã kết luận `changes_requested` ở phụ lục. Không ghi vào repo.

## Findings trên H

Theo §9 cần chuyển E3 kèm F05–F06. Chưa có bằng chứng đủ để coi thiết kế cách ly hiện tại đạt mục tiêu. Các số dòng sau tính trên H. Tên tệp ngắn `launcher.py`, `launcher_test.py`, `cach_ly.sh` nằm trong `.claude/dev/`. Các đoạn Python có thể chạy từ bản sao của H bằng `PYTHONPATH=.claude/dev:ops python`. Các thử nghiệm bổ sung chỉ thay đổi bản sao tạm, đối tượng trong bộ nhớ hoặc đồ giả. Không dùng endpoint thật.

### F02 · `bang-chung-kiem-trong` · P1

`launcher.py:1657–1663`, `launcher_test.py:15459–15486`. Bộ phân tích bỏ dòng trống trước khi đếm và tách từ trước khi so. Tám mã có đủ nhưng sai định dạng stdout vẫn được chứng nhận đủ bằng chứng. A13 và §7.3a yêu cầu đúng tám dòng.

```python
import launcher as m, subprocess as sp
codes = "uid khoa_duong_dan khoa_cau_hinh https_proxy deepseek_200 github_bi_chan proxy_goc_bi_chan env_sach".split()
good = "".join(f"DAT {c}\n" for c in codes)
for extra in ("", "\n", "   \n", "log\n"):
    def fake(a, **kw):
        return sp.CompletedProcess(a, 0, good + extra, "")
    print(len((good + extra).splitlines()), m._probe_cach_ly(chay=fake, nen="linux"))
```

Trình đo rc=0. Lần lượt 8 DAT, **9 DAT, 9 DAT**, 9 DO (số dòng và kết luận). Đặt dòng toàn dấu cách giữa hai mã cũng qua. Thay dấu cách sau DAT bằng tab cũng được chấp nhận. Qua `main` với thêm dòng rỗng, có và không có lý do bỏ probe, cả hai rc=0, con đã ghi dấu chạy. Không phải trường hợp chỉ có ký tự xuống dòng kết thúc dòng thứ tám.

**Vá chung.** Đếm trên danh sách dòng trước mọi chuẩn hoá, đối chiếu đa tập nguyên dòng với tám chuỗi chuẩn, đồng thời đòi rc=0. Thử thêm dòng rỗng ở đầu, giữa, cuối và dòng lạ. Giữ đối chứng đổi thứ tự và một xuống dòng cuối để tránh chặn nhầm đầu ra hợp lệ.

### F04 · `ca-khong-do-dau-ra-hop-dong` · P2

`launcher_test.py:15374–15405,15449–15578`, đối chiếu `ops/bien_nhan_v2_test.py:2246–2263,4397–4404`.

**Đo độc lập.** Trình đo Python rc=0. Với từng thay đổi riêng, tạo bản sao trong `TemporaryDirectory`, đặt `launcher_test.LAUNCHER_DANG_DUNG` hoặc `CACH_LY_DANG_DUNG` vào bản sao bằng `unittest.mock.patch.object`, gọi trực tiếp hàm ca đích. Bản shell luôn có tên gốc và có proxy bên cạnh để tách F08. Dùng `_chay_1(c102_deepseek_ngoai_cong_bien_nhan)` khi đổi kết quả `_thieu` trong bộ nhớ cho từng mẫu. Các đối chứng ở lượt 1 đã đổi kết quả như mong muốn, nhưng có năm khoảng trống.

| Nhóm | Thử trên bản sao | Đo được |
|---|---|---|
| A6/A13, nối từ launcher tới shell | Chỉ đổi `kiem-trong` thành `kiem` thì đỏ. Chỉ đổi chương trình đầu argv khỏi `bash`, hoặc chỉ ép Linux khi không truyền `nen` | Hai bản sau vẫn qua ca `r1770_probe_cach_ly_doi_bang_chung_duong`. Dòng 15486 chỉ xem hai phần tử cuối lần đầu. A6 thay toàn bộ probe bằng dict, A13 luôn chỉ định nền. |
| A14, ngữ nghĩa phép đo | Lần lượt cho kiểm 200 hoặc kiểm HTTPS luôn đạt, nhận thêm 503, làm `kiem` ngoài trả 0 vô điều kiện | Cả bốn bản đều qua `r1770_kiem_trong_loi_do_la_DO`. Không mô phỏng TLS, 503 hoặc lỗi curl của DeepSeek trong bảng ca. Đồ giả 401 trả 401 ở trường CONNECT, không mô hình hoá riêng mã dịch vụ sau CONNECT. |
| A15, trạng thái | Lần lượt bỏ tạo luật, bỏ thu hồi proxy, bỏ từ chối tệp trạng thái sẵn, bỏ gọi `kiem` cuối `mo` | 4/4 bản vẫn qua `r1770_mo_dong_hoan_tac_dung_phan_da_tao`. Chỉ việc có user được kiểm lúc mở, luật chỉ được kiểm rỗng sau gỡ. `nohup`, `runuser`, `pkill` giả không tạo hiệu ứng tương ứng. Chỉ có user trong ca tài nguyên sẵn. |
| A16 và §7.1e | Bỏ `--agent khong` trong gợi ý shell hoặc bỏ câu không cho bỏ qua cách ly trong help | Hai bản vẫn qua `r1770_tro_giup_liet_ke_deepseek`. Đối chứng bỏ DeepSeek trong help bị bắt. |
| Bất biến ngoài Linux | `with patch.object(t.sys,"platform","win32"):` gọi A14, A15 trực tiếp | Cả hai trả chuỗi `chi Linux: cach_ly.sh can bash + coreutils GNU`, tức skip. A1 chạy với DAT cưỡng bức, A6 với DO cưỡng bức. A13 kiểm nhánh win32 tường minh, chưa đo từ `main` theo nền thực. Đây là bằng chứng về đường mã, chưa phải kết quả Windows. |

**Vá chung.** Ghi nhận argv đầy đủ, lệnh gọi con, sổ và ảnh trạng thái từ chỗ sử dụng thực. Với A6, tiêm lỗi vào tác vụ chạy shell, để probe tự quyết theo nền. Với A14–A15, dùng cùng đồ giả có trạng thái cho công cụ hệ thống, tách HTTP/CONNECT/rc, kiểm cả lúc mở lẫn sau gỡ, lần lượt đặt trước từng tài nguyên và kiểm đường ngoài. Trên nền không Linux, đo đường chặn thật, không tính skip thành đạt. Kiểm đủ bốn giá trị lẫn ngoại lệ cách ly ở A16. Khoá bằng các biến thể còn sống ở trên với ca dương không thay đổi. Tránh chạy nhầm lệnh đặc quyền thật khi đồ giả thiếu lệnh.

### F05 · `loi-phep-do-thanh-dat` · P1 · E3

`cach_ly.sh:56–60,67–68,74–90`, `launcher_test.py:15489–15537`. Có ba nơi phân loại kết quả sai.

1. Dòng 79 chỉ xét `m=403`, bỏ rc dù đã thu nó. Giả lập cặp CONNECT 403 đi kèm timeout 28 hoặc lỗi TLS 60 đều ra **8 DAT, rc=0**. Đối chứng 403/56 của đồ giả đạt, 000/28, 000/60, 200/0, 401/0 và 503/0 đều DO đúng mã. Hai cặp mâu thuẫn kiểm hợp đồng phân loại lỗi, chưa chứng minh curl thật tạo ra từng cặp ấy.
2. Dòng 88 dùng đường ống với `|| true`. Chỉ làm grep đầu trả 2, grep đếm đọc đầu vào rỗng và in 0, kết quả **DAT env_sach, rc=0**. Đây là lỗi đo, không có bằng chứng phép lọc thành công. Đối chứng `env` trả 1 cho DO, biến thử không phải giá trị giữ chỗ cũng DO, giá trị giữ chỗ hợp lệ thì DAT.
3. Dòng 68 kiểm khác chuỗi đơn `0`. UID giả `00` là số 0 vẫn cho **DAT uid, rc=0**. Đây là biên của đặc tả số, không khẳng định GNU id thường in dạng này. UID rỗng, không phải số hay `0` đều DO.

**Lệnh tái đo.** Dùng `PYTHONPATH=.claude/dev python` trên bản sao H với các lệnh giả của chính ca, mã thoát trình đo 0. Ví dụ tối thiểu cho hai lỗi đầu và biên UID như sau.

```python
import launcher_test as t
with t.San() as s:
    for kw in ({}, {"GIA_CONNECT_RC":"28"}, {"GIA_CONNECT_RC":"60"}, {"GIA_UID":"00"}):
        r = t._r1770_sh(s, "kiem-trong", **kw)
        print(r.returncode, r.stdout.count("DAT "))
    g = s / "bin" / "grep"
    g.write_text('#!/bin/bash\nif [ "$1" = -iE ]; then exit 2; fi\nexec /usr/bin/grep "$@"\n')
    g.chmod(0o755)
    r = t._r1770_sh(s, "kiem-trong")
    print(r.returncode, r.stdout.count("DAT "))
```

Cả năm lần đều `0 8`. Đã thay riêng runuser giả bằng bộ chuyển argv, kiểm `-u evalagent -- env -i`, chỉ đưa PATH về bin giả và truyền tham số mô phỏng, gọi bản script `mo` đã cài trong thư mục tạm. `kiem` và `kiem-trong` trùng stdout và rc 5/5 lần (đạt, UID 0, env lỗi, TLS với 000, timeout với 403). Lỗi cuối đi qua cả hai chế độ. Mẫu DeepSeek HTTP 200/rc 28 và 503/0, proxy gốc rc 28, 60 hoặc 0 đều DO. Chỉ rc 7 đạt trong nhóm proxy gốc đã thử.

**Vá chung.** Giữ và kiểm riêng trạng thái từng công cụ, phân biệt grep không khớp với grep lỗi hoặc duyệt bản chụp môi trường thành công trực tiếp. Xét UID theo giá trị thập phân. Chốt tổ hợp bằng chứng CONNECT và lỗi curl đúng nghĩa với bản curl hỗ trợ, cho DO nếu không xác định được. Không ép riêng rc=0 cho CONNECT bị từ chối vì đối chứng hợp lệ có rc khác 0. Bổ sung các cặp trên cho cả hai chế độ. Theo §9 chuyển điều phối E3 kèm kết quả dương giả, chưa suy diễn có sự cố thật.

### F06 · `hoan-tac-cach-ly-thieu-trang-thai` · P1 · E3

`cach_ly.sh:18–24,26–53,94–109`, `launcher_test.py:15489–15519,15541–15563`. Việc ghi nhận tập tài nguyên và kiểm tra thành công chưa bao trùm cả vòng đời. Chỉ ghi một dòng `luat UID` **trước** khi ba phép thêm luật hoàn thành. Tệp được cài, thư mục `runs` và tình trạng home không có bản ghi sở hữu tương ứng. Thu hồi một số phần không cần có dòng trong tệp trạng thái.

**Đo.** `PYTHONPATH=.claude/dev python`, gọi `t._r1770_sh(s, mode, **kw)` trong `t.San()` riêng cho mỗi hàng, trình đo rc=0. Tạo hai thư mục k/q quyền 751/705, đặt `CACH_LY_KHOA` là danh sách ấy, `CACH_LY_GOC` là `s/eval`. Khởi tạo đồ giả bằng `dong` khi chưa có trạng thái và tạo hai sổ luật rỗng trong `s/tt` trước khi so. So đường dẫn tương đối, mode và nội dung trước, sau mở, sau gỡ. Không dùng tài khoản hay luật hệ thống thật.

| Nhóm | Biến thể và vị trí | Kết quả H |
|---|---|---|
| 1. Phát hiện xung đột | Dòng 29–34 chỉ dò OUTPUT IPv4 theo cổng. Chuẩn bị riêng một luật REJECT theo UID giả 4321 không có cổng ở sổ IPv4 hoặc IPv6. Thử riêng lệnh liệt kê trả 2. | **Cả ba lần mo trả 0**, sửa quyền và tạo tài nguyên. Đồ giả xoá cả dòng trùng khi gỡ. Chỉ kết luận chắc chắn về việc mở sai, vì grep của đồ giả xoá mọi bản trùng, khác cách xoá từng luật thật. Đối chứng user, proxy, tệp trạng thái, luật có cổng lần lượt trả 3, trạng thái không đổi. |
| 2. Tệp và thư mục có trước | Dòng 35–45,49–50,104–107. Đặt trước bốn tệp đích và `loc_proxy.log` có nội dung đánh dấu. Thử riêng `runs` rỗng mode 750. | mo/dong đều 0. Bốn tệp `ca.crt`, `loc_proxy.py`, `cach_ly.sh`, `proxy_goc_cong` biến mất, log cũ mất nội dung. `runs` có trước bị xoá. Ngay cả vòng sạch còn `eval/loc_proxy.log` và thư mục cha. Giữ nhật ký có chủ đích ở dòng 106 nhưng cần tách nơi giữ bằng chứng khỏi trạng thái phải hoàn nguyên theo A15. |
| 3. Thu quyền gốc | Dòng 37 bọc `stat` trong `echo`. Cho `stat` giả thoát 1, không stdout. | mo vẫn 0, hai dòng `quyen` thiếu mode, hai quyền bị đổi thành 750/700. dong trả 1 ở chmod, cả hai quyền vẫn sai. Đối chứng vòng sạch 751/705 → 750/700 → 751/705, trạng thái ghi cả hai mode trước lúc khoá. |
| 4. Gỡ dở vẫn báo xong | Dòng 98–108 bỏ lỗi kill và xoá luật, không kiểm rc của `tac` trong process substitution. Cho cả hai lệnh xoá luật trả 2, hoặc chỉ cho `tac` trả 1. | **dong trả 0, in `da go`, xoá tệp trạng thái** trong cả hai lần. Lần đầu cả hai sổ luật còn dòng. Lần sau còn cả user. Không còn dữ liệu cho lượt gỡ tiếp. Khi chỉ làm hỏng lệnh thêm IPv6, mo trả 1, ghi chung `luat 4321`, gỡ với đồ giả hiện tại trả 0 và phục hồi được. Không suy từ đó rằng mọi bước mở dở đều an toàn. |
| 5. Home và sổ lượt chạy | Dòng 40,101 tạo home dưới GOC rồi `userdel -r`. Tài liệu dòng 40–43 đặt run root trong đó. | Đồ giả bổ sung ghi argv cho thấy `-m -d <GOC>/home -s /bin/bash evalagent` rồi `-r evalagent`. Mô phỏng thao tác gỡ bằng dời home sang nơi lưu tạm. Sau dong rc=0, tệp đánh dấu `home/runs/fixture/run.json` chỉ còn trong bản lưu của đồ giả. `strings /usr/sbin/userdel` xác nhận nghĩa cờ -r là xoá home và mail spool. Chưa chạy userdel thật. |

Ví dụ tối thiểu cho nhóm 4, dùng đúng các công cụ giả của kho.

```python
import launcher_test as t
with t.San() as s:
    kw = {"CACH_LY_GOC": str(s / "eval")}
    print(t._r1770_sh(s, "mo", **kw).returncode)
    tac = s / "bin" / "tac"
    tac.write_text("#!/bin/bash\nexit 1\n")
    tac.chmod(0o755)
    z = t._r1770_sh(s, "dong", **kw)
    print(z.returncode, z.stdout.strip(), (s/"tt/user").exists(),
          (s/"eval/cach_ly.trang_thai").exists())
```

Đối chứng thiếu trạng thái với `runs` và `ca.crt` sẵn có trả 3 và ảnh chụp không đổi.

**Vá chung.** Trước khi ghi, xác minh từng đích và quyền gốc, xác định UID dự kiến và kiểm cả hai họ luật. Không coi lỗi liệt kê là tập rỗng. Đăng ký độc quyền thư mục và trạng thái, lưu từng bước đã hoàn thành cùng định danh cụ thể của tài nguyên, không nhận vơ tệp hay home có sẵn. Khi gỡ, xác minh đúng tài nguyên, kiểm kết quả từng bước, giữ phần chưa gỡ trong trạng thái và trả lỗi nếu chưa xong. Tách log và sổ cần giữ khỏi vùng tạm. Đo cả hai vòng sạch liên tiếp, từng trường hợp có trước, ngắt giữa từng bước và gỡ lại sau khi khắc phục lỗi. Cần phân biệt mục đã gỡ với việc không đọc được trạng thái, tránh gỡ lặp nhầm tài nguyên khác.

### F07 · `huong-dan-goi-agent-khong-dong-bo` · P2

`docs/GOI_AGENT_DA_NEN.md:33–47,519–526`, `launcher.py:326–362,376–381,2847–2849`, `cach_ly.sh:40,101`.

- Câu giải thích ở dòng 46–47 phủ nhận việc tìm tệp theo PATH của con, trái dòng 521 và mã. `PYTHONPATH=.claude/dev python` với `s=t.San()` qua context manager, `c=t.tao_claude_gia(s)`, `w=t.tao_repo(s)`, gọi `m._thuc_thi("claude",str(w),path)["thuc_thi_duong_dan"]`. Với `path=str(s)` trả đúng tệp c, với `path=str(w)` trả None, trình đo rc=0. Lý do có thể cần đường dẫn tuyệt đối là khác PATH giữa shell gọi và môi trường rỗng đã dựng.
- Ví dụ dùng `/opt/eval/home/runs` mà không cảnh báo gỡ home. Parser chấp nhận lệnh nhưng phép đo F06.5 cho thấy có thể mất chính bằng chứng đầu cuối. `/opt/eval/runs` ở script có mode 711, không mặc định coi user cách ly ghi được tại đó.

- §7.1e yêu cầu cả trợ giúp và gợi ý về agent nêu ngoại lệ cách ly. `python .claude/dev/launcher.py run --run-root R --agent fixture -- claude` và `python .claude/dev/launcher.py run --run-root R -- bash` đều trả 2. Cả hai thông báo liệt kê đủ bốn lựa chọn theo A16, nhưng không thông báo giới hạn của `--bo-qua-probe`. Chỉ help nêu rõ ngoại lệ ấy (`launcher.py:284,289–291,6396–6400`). Đã tách thông báo chẩn đoán lặp cờ ở dòng 2757 khỏi nhóm gợi ý lựa chọn.

**Vá chung.** Dùng chung lời nhắc đủ lựa chọn và ngoại lệ, kiểm nội dung cả hai lỗi lẫn help. Sửa lý do chọn đường dẫn. Dùng nơi lưu ngoài kho, ngoài home bị thu hồi, có quyền ghi phù hợp, hoặc chỉ cách lưu bằng chứng trước khi gỡ. Thử ví dụ từ PATH có và không có CLI, đối chiếu sổ sau dong. Không mở rộng quyền ghi của cả thư mục hạ tầng. Giữ các kiểm tra ngược cho `--run-root` và chính sách dữ liệu ở A12.

### F08 · `dot-bien-shell-do-vi-thieu-tep` · P2 · mới

`launcher_test.py:15548–15562,18679–18684,19349–19354,19420–19463`, `cach_ly.sh:16,42`. Loại đích mới `cach_ly` ghi bản sao tên `hook_db_NN.sh` vào thư mục không chứa `loc_proxy.py` và `cach_ly.sh`. Khi A15 gọi mo, lệnh install tìm hai tên gốc bên cạnh script. Nó thất bại trước khi thử phần lớn hành vi cần đo. Ca chuyển lỗi dựng môi trường này thành `TinHieuChotCa`. Nhánh HOOK tính tín hiệu đó là giết mà không có lượt chạy bản trung tính cùng bố cục. Khôi phục con trỏ trong finally là đúng nhưng không phát hiện sai lệch này.

**Phép thử mới**, chạy riêng bằng `PYTHONPATH=.claude/dev python`.

```python
import launcher_test as t
target = "r1770_mo_dong_hoan_tac_dung_phan_da_tao"
t.DOT_BIEN = []
t.DOT_BIEN_HARNESS = []
t.DOT_BIEN_HOOK = [("review_neutral", ("set -euo pipefail", "set -euo pipefail"), [target], "cach_ly")]
print(t.chay_dot_bien())
```

rc=0, **`review_neutral OK giet 1/1`, `(0, 0)`** dù byte trước và sau y hệt. Chạy trực tiếp ca với bản sao trung tính tên như giàn cho lỗi `mo: 1 … install: cannot stat` cả hai tệp. Chỉ thêm proxy còn lỗi thiếu `cach_ly.sh`.

Đo lại **cả bảy** hàng shell. Với mỗi `(ten,(cu,moi),ids,"cach_ly")`, tạo thư mục riêng, chép proxy cạnh script tên gốc, chạy với nội dung gốc rồi với `src.replace(cu,moi)` trên cùng đường dẫn, đặt `t.CACH_LY_DANG_DUNG` tạm bằng `patch.object`, gọi đúng `fn` trong `t.CA` theo `ids`. Trình đo rc=0.

| Ca đích | Bản gốc | Bản sửa, đúng bố cục |
|---|---|---|
| A14, lỗi đo | 4/4 qua | 4/4 đỏ ở GitHub, proxy gốc, UID và env tương ứng |
| A15, quyền cứng | qua | đỏ khi gỡ cho 755/755 |
| A15, tái dùng user | qua | đỏ khi mo trả 0 với user sẵn |
| A15, `r1770_sh_dong_khong_tep_van_go` | qua | **vẫn qua**. Lần dong đầu chạy khi thư mục `s/eval` chưa có, `touch "$TT"` trong đột biến thất bại nên vẫn đi vào nhánh trả 3. |

Chạy chính thức sau lọc `DOT_BIEN` và `DOT_BIEN_HOOK` theo `row[0].startswith("r1770_")`, đặt `DOT_BIEN_HARNESS=[]`, gọi `chay_dot_bien()` in **15 + 7 = 22 OK**, trả `(0,0)`, con trỏ script khôi phục đúng. Có ba kết quả A15 sai nguyên nhân. Khi đo lại đúng bố cục chỉ xác nhận được **15 + 6 = 21/22**, vẫn có ít nhất một đột biến thực sự làm đỏ mỗi ca khi chạy trực tiếp.

**Vá chung.** Tạo thư mục riêng cho từng cặp, dựng phụ thuộc và tên thật nhất quán, bắt buộc ca trung tính đạt trước khi tính tín hiệu đột biến. Dừng với kết quả không đo được nếu bước dựng hỏng. Thử ca trung tính trên, bỏ từng tệp phụ thuộc và thử các bản sửa có hiệu ứng. Riêng ca thiếu trạng thái cần có GOC tồn tại, có dữ liệu đánh dấu và thiếu duy nhất tệp trạng thái, so cả rc và ảnh sau thao tác. Không dùng chung tệp đã sửa cho hàng kế tiếp.

### F09 · `host-claude-gop-rong-voi-vang` · P2 · mới

`launcher.py:228–248,294,2759`, `launcher_test.py:15408–15446`. Theo §7.1c, điều kiện miễn cho Claude là biến **không đặt**. Dòng 230–232 gộp thiếu biến, giá trị rỗng và toàn khoảng trắng thành None nên hai trường hợp sau cũng được miễn trong khi biến vẫn có trong môi trường con. Hành vi này đã có ở L, nay ghi nhận riêng khi đối chiếu nghĩa “được đặt” với A5. Không có bằng chứng CLI thật sẽ chọn một backend cụ thể từ giá trị rỗng.

**Đo.** `PYTHONPATH=.claude/dev python`, gọi `m._quyet_dinh_agent(["claude"], agent, env)` cho `agent` là None và `"claude"`, rồi chạy lại qua `main` với `t.tao_repo`, `t.tao_claude_gia`, trust giả DAT, đọc sổ và để con ghi `repr(os.getenv("ANTHROPIC_BASE_URL"))` ra tệp tạm. Trình đo rc=0. Biến có mặt bằng `''` hoặc hai dấu cách cho **4/4 rc=0**, cả bốn sổ ghi `anthropic_claude`, con nhận nguyên giá trị. Biến vắng và host Anthropic đúng 4/4 rc=0. Host DeepSeek 2/2 rc=2, không sinh con.

**Vá chung.** Phân biệt không có khoá với giá trị không tách được host. Khi có khoá, đòi đúng host đã quy định cho cả hai agent, thông báo giá trị host đo được và hướng khai báo. Khoá bằng ma trận trên cho khai và suy, giữ đối chứng A5 để không chặn Claude thông thường.

## Đối chiếu từng tiêu chí r2

“Đạt” ở đây chỉ áp dụng cho phép đo trong hàng. Bất biến nền tảng và chất lượng kiểm thử xét riêng, đặc biệt F04 và F08.

| Mục | Kết luận | Bằng chứng và đối chứng |
|---|---|---|
| A1 | Đạt | B trả Chan 2. H qua `main`, URL đúng và giả lập đủ mã. Sổ thành công ghi `deepseek / claude_code / machine`, con chạy. Cấm tên agent hay đổi transport trong bảng đều giết ca. Chỉ thay trường transport khi ghi sổ ở dòng 2825 cũng giết đúng ca, mặc dù rc lệnh vẫn 0. |
| A2 | Đạt | Claude suy từ tên và host DeepSeek, H trả 2 kèm host đo được và `--agent deepseek`. B vẫn trả provider Anthropic. |
| A3 | Đạt | Khai Claude tường minh với host DeepSeek cũng bị chặn. Tổng 10/10 cho hai cách chọn × tên trần hoặc bốn đuôi shim. Đột biến bỏ chiều kiểm Claude đỏ. |
| A4 | Đạt | Trên H, vắng, rỗng, host Anthropic, hai host gần giống nêu trong A4 đều Chan 2. Đúng host thì qua. Đột biến bỏ kiểm và so chuỗi con đều đỏ. |
| A5 | Đạt | Claude không đặt biến và đúng host giữ `anthropic_claude / claude_code / machine/local`, ép chặn tất cả Claude bị bắt. F09 là nhánh đã đặt nhưng rỗng, ngoài mẫu A5. |
| A6 | Đạt qua mô phỏng, còn nợ Windows | 10/10 lượt âm qua `main` ở F01. Có lý do bỏ probe cũng 0 lần gọi CLI. Đổi thứ tự, bỏ probe, bỏ qua hoặc coi lỗi là đạt đều bị bắt. Nợ quan sát của ca tại F04. |
| A7 | Đạt delta | 0 ID chung đổi kết quả giữa B và H. Thêm c102 đạt. Đối chứng thay hàng mới còn hai cột trong bộ nhớ gây `ValueError: not enough values to unpack (expected 3, got 2)` khi chọn DeepSeek. Không có kiểm lược đồ bảng mới ở cổng. |
| A8 | Đạt | Không có trong danh sách hay hợp đồng cổng. c102 đủ bộ ba, 3/3 nhánh bị bác đúng lý do. m158 giết c102 có c18 đối chứng. Di chuyển hàng thật trên bản sao cũng giết. Xem F03 bên dưới. |
| A9 | Đạt | `shellcheck .claude/dev/cach_ly.sh` 0.9.0 rc=0. `bash .claude/dev/cach_ly.sh` không đối số rc=2. Bỏ ngoặc kép ở dòng 36 trên bản sao, SC2086 rc=1. |
| A10 | Chưa đo thật | Đồ giả chuẩn 8 DAT, UID 0 chỉ DO uid, một đường dẫn đọc được chỉ DO khoa_duong_dan, từng ca âm rc=1. Chưa có vòng thật đầy đủ theo §12. |
| A11 | Đạt | `python -m ruff check --no-cache --select F .claude/dev/loc_proxy.py` rc=0, 0 lỗi. Thêm import thừa trên bản sao rc=1 F401. |
| A12 | Đạt các vế văn bản và parser | Nối khoảng trắng giữa hai tiêu đề cấp 2. Đủ cờ, lệnh kiểm, nền, dữ liệu, Trung Quốc và MCP. `shlex.split` sau nối lệnh, `build_parser().parse_args` từ run nhận root và agent. Bỏ cờ cùng giá trị trả 2, bỏ chính sách làm kiểm văn bản sai. Quét toàn tệp không còn danh sách ba giá trị. F07 ghi sai khác khi sử dụng. |
| A13 | Không đạt | Bốn biến thể đỏ bắt buộc đều bị bác nhưng thêm dòng trắng vẫn báo DAT. F02. |
| A14 | Không đạt | Kết quả chuẩn và các lỗi rời đúng, riêng lọc lỗi hay tín hiệu mâu thuẫn còn đạt sai. Bảng ca thiếu phép đo bắt buộc. F04, F05. |
| A15 | Không đạt | Tài nguyên sẵn, lỗi gỡ, ảnh cuối và cách chấm không đạt như F04, F06, F08. |
| A16 | Đạt đầu ra | `python .claude/dev/launcher.py run --help` rc=0 liệt kê bốn giá trị và ngoại lệ. `python .claude/dev/launcher.py run --run-root R -- bash` rc=2 gợi ý đủ bốn. Dòng 284 cũng đủ. Ca kiểm chưa bao phủ trọn thông báo, F04. |

### Bốn giới hạn §6

1. **Lease và cổng.** `git diff B H -- ops/lease_publish.py ops/bien_nhan_v2.py` rỗng. Không đổi quyền cấp việc hay họ model. Chỉ thêm ca và đột biến trong tệp test của cổng. Đo ảnh hưởng gián tiếp ở F03.
2. **CLI dsh.** Không thêm tích hợp, ánh xạ hay lệnh dsh. Lệnh trong ví dụ vẫn là Claude Code.
3. **Windows/macOS.** Không dựng hạ tầng cho hai nền này. Nhánh từ chối ở `launcher.py:1649–1651` được thử cả hai nền mô phỏng, chưa có lượt Windows thật.
4. **Bộ đo #1763.** Không sửa hay chuyển `ops/eval-mo-hinh/`. So với blob nguồn tại `1b4012932`, bản shell mới +95/−49 theo diff hai blob. Bản proxy trùng byte. Hạ tầng được đặt trong `.claude/dev/`, script lấy tệp cùng thư mục.

## Đã kiểm và sạch

### F01 và F03

- F01. `PYTHONPATH=.claude/dev python` dùng `San`, `tao_repo`, `tao_claude_gia`, thay riêng tác vụ chay của `_probe_cach_ly` bằng CompletedProcess hay ngoại lệ, giữ nguyên cách phân loại. Ghi thứ tự với hàm bọc `_probe_spawn`, CLI giả ghi dấu và URL. Kiểm cả nhánh ENOENT với ứng viên kế tiếp ở `launcher.py:1681–1685`. Đã quét đường `lenh_run` tới `_phong`. Không có lần gọi CLI trước chốt trên đường đã kiểm. Quyết định agent và định danh đọc cùng môi trường kế thừa của lệnh trực tiếp. Không suy diễn hành vi wrapper tự thay môi trường sau đó.
- F03. Quét tên bảng và nơi tra hợp đồng trong toàn launcher. Hai bảng cũ và chú thích trùng B. `_kiem_bang_transport` chỉ lập chỉ mục tên CLI. Nhánh tra provider tại 295–301 đọc thêm bảng riêng, `_dinh_danh_van_chuyen` và `lenh_run` qua cùng hàm. Không khai agent mà tên lệnh là deepseek trả `khong / local_process`. Cổng đọc AST theo tên ở `ops/bien_nhan_v2.py:206–210,305–318,390–393`, không đọc bảng riêng. B và H cùng bảy định danh kể cả bí danh, `PROVIDER_NGUON_HONG is None`.
- `PYTHONPATH=ops python` trên B, L, H. Dùng `bien_nhan_v2_test.v2_du()`, `bnv2._thieu`, `cross_approved`, bộ ba đầy đủ. Đặt từng trường `model_family`, `ho_model`, `canonical_model`, `model` ở khối danh tính hoặc cấp ngoài, đúng tiền tố của vai, kèm `do_may` và ref giả cho mẫu có bằng chứng. Lấy nguồn L bằng `git show` và `git archive` gồm cả AGENTS và PROTOCOL, xác nhận nguồn không lỗi trước khi tính. Trình đo rc=0.

| Tập kết quả cấu trúc | B | L | H |
|---|---:|---:|---:|
| Reviewer DeepSeek, không khai hoặc khai DeepSeek | Bác cả hai | Bác cả hai | Bác cả hai vì provider |
| Reviewer DeepSeek, cùng họ với executor | Bác 8/8 | Bác 8/8 | Bác 8/8 vì provider |
| Reviewer DeepSeek, khác họ có bằng chứng | Bác 8/8 | Bác 0/8 | Bác 8/8 vì provider |
| Reviewer Codex hợp lệ, khác họ | Qua 8/8 | Qua 8/8 | Qua 8/8 |
| Executor DeepSeek, khác họ có bằng chứng | Qua 8/8 | Qua 8/8 | Qua 8/8 |

Đường **executor** vẫn tồn tại ở `ops/bien_nhan_v2.py:406–456,712–720,751–793`. Kiểm danh sách áp cho reviewer, còn executor có thể suy họ từ khai báo model. Đây là giới hạn có sẵn trên B, không phải tác động của bảng mới. A8 và quyết định F03 r2 bảo vệ đường reviewer. Không kết luận mọi vai đều bị cấm tại mọi tầng, không đề nghị sửa cổng ngoài §6. Kết quả cấu trúc rỗng không cấp quyền executor theo lease hay chứng minh một review thật.

- `_dot_bien(chi={"m158_cong_doc_hang_deepseek"})` cho `giet_that`, c18 đạt khi bản đột biến còn hiệu lực. m158 mô phỏng thêm hàng vào kết quả đọc bảng. Tôi còn di chuyển chính hàng ở nguồn launcher tạm sang `_PROVIDER_NGOAI_CLI`, nạp lại cổng. Nguồn vẫn hợp lệ, thành viên False → True, c102 `qua` → `giet_that`. Cho qua riêng từng mẫu mà không đổi danh sách vẫn làm c102 đỏ cả ba lần.
- `python ops/bien_nhan_v2_test.py`, cả hai rc=1. B 95/98, 153/153 đột biến thường, 135 có đối chứng. H 96/99, 154/154, 136 có đối chứng. Cả hai 2/2 tự kiểm. `diff -u` các dòng đỏ rc=0, cùng c14, c40, c76. `git cat-file -e <OID>^{commit}` trả 128 cho `4bc94325e647ee5e32373f3af30b8f83b98a90fa` và `0bf2a8a7a094d9df0a84eec807c5c5e5d89d87c2` dù kho không shallow. Không có hồi quy đo được trong A7. SHA-256 log B `09ce11028990a048c0f89da9dab4156c574fb9973f5e5284dcf1a86423d2aa5b`, H `7f7d57e81edc28a24924f08a10d508102f63cfdab0ed8863c9290bf4fa443460`.

### Các kiểm tra khác

- `git show d81c5b7fa7af50b69b2ac683daebd9849d07c5e8:ops/specs/PROVIDER-DEEPSEEK-LAUNCHER-r2.md | sha256sum` trùng băm đầu báo cáo. `git merge-base --is-ancestor B H` rc=0. `git diff --numstat B H` trùng `numstat.txt`. `packet_loop._phan_loai_windows` trả required và `_cham_m9` trả True. Chỉ đối chiếu các ref có sẵn, không fetch.
- `git show 1b4012932:ops/eval-mo-hinh/code/loc_proxy.py | cmp - .claude/dev/loc_proxy.py` rc=0, cùng blob `8815399401a7a0c0db4c52a7fdd1b3937dd9931e`. `python -m ruff` 0.15.15, `check --no-cache --select F .claude/dev/launcher.py` rc=0 trên B và H, delta 0. Kiểm hợp đồng Ruff trong CI ghi riêng.
- `python .claude/dev/packet_loop.py doctrine-scan --root .` rc=0, 12 tệp, 0 chỗ chép doctrine.
- `python .claude/dev/launcher_test.py --lap-ca <tên> --lan 1` trên từng hàm bắt đầu bằng `r1770_` và `t116_moi_ham_ca_phai_duoc_DANG_KY_bang_decorator`, 10 lệnh đều rc=0, 1/1, không bỏ qua. Cả chín ca mới cũng đạt trong lượt trọn. Kết quả này không đóng các khoảng trống đã tự đo.

## Các bộ chạy trọn trên Linux

Môi trường Python 3.13.18, Git 2.43.0, sandbox workspace-write. Sao chép độc lập bằng `cp -a` ngoài checkout, chuyển riêng bản nền về B detached. `git show-ref | sha256sum` giống nhau trên B và H. Tắt bytecode, đặt cache ngoài cây, dùng Git mặc định cho test. Với launcher dùng `PIP_NO_INDEX=1`, `PIP_FIND_LINKS` trỏ thư mục tạm chứa wheel pypdf 3.17.4 từ cache, ưu tiên `/usr/local/bin` trên PATH.

### Launcher

`python -u .claude/dev/launcher_test.py --nhat-ky <nhật-ký-ngoài-cây>` cho kết quả sau. Mã thoát trong báo cáo là của test, không lấy mã của tác vụ lưu log.

| Cây | rc | Đạt / đã chạy | Tổng | Hỏng | Bỏ qua | SHA-256 nhật ký theo ID |
|---|---:|---:|---:|---:|---:|---|
| B | 1 | 448/463 | 465 | 15 | 2 | `b4779fc6a0d607d22bb3492a6c386b7658726bd91ba61090f7c0cab884bd653d` |
| H | 1 | 457/472 | 474 | 15 | 2 | `0b01e05bb33d6b362dc1e3b754e5dc7d32b13a83113524e7b616c5a6d7777d46` |

Đối chiếu các dòng `<<< ra` theo tên và trạng thái. Không mất ID, 465/465 ID chung cùng trạng thái, thêm đúng 9 ID r1770 đạt. Mỗi bên có 9 LOI, 6 HONG. Hai ca bỏ qua là `t62_qua_han_ma_khong_giet_het_cay_phai_tra_125` và `r484_g4_windows_sid_alias_identity`. Không tái lập được 472/472 trong môi trường này, không ghi nhận hồi quy mới theo tập ID.

<details>
<summary>15 ID đỏ trùng nhau trên B và H</summary>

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

Sandbox có `/tmp/.git`. Nhiều fixture Codex báo home ở trong repo, hai ca r858/t86 chọn `/var/tmp` rồi gặp Errno 30. Hệ thống duyệt tự động đã từ chối yêu cầu chạy lại riêng hai ca này trên bản sao ngoài sandbox với thông báo `approval request failed`, không nêu lý do chi tiết hơn. Không có kết quả ngoài sandbox. Trên bản sao launcher phát sinh tệp ignored `.claude/.packet_state/session-start.ran`.

### Đột biến launcher

`python -u .claude/dev/launcher_test.py --dot-bien` trên H **rc=1, 822/836** theo bộ chấm, 7 không đo được trên Linux trong 843 mục. SHA-256 log `5a39c822538da22d48caef75ade4c32908ae043b5a6cee35c6088ea598e33ca9`. Các con số tổng giữ nguyên như lệnh in ra, bao gồm ba lần chấm A15 sai nguyên nhân ở F08. Bộ chấm in 22/22 OK cho nhóm r1770 ngay trong lượt trọn.

Đã lấy tên cả 14 hàng SAI, lọc ba bảng đột biến theo đúng tên rồi gọi `chay_dot_bien()` ở B và H. Cả hai đều trả 12 hỏng/0 bỏ qua ở nhóm sản phẩm và 2 hỏng/0 bỏ qua ở nhóm kiểm giàn. Có 13 hàng đỏ ngay ở bản chưa sửa trong các nhóm r1335, r484, r858 và t86. Hàng còn lại `r26_rv5_codex_env_guard` sống cả hai bên vì môi trường đã có đúng giá trị RUST_LOG mà ca yêu cầu. Chạy riêng hàng ấy qua `env -u RUST_LOG PYTHONPATH=.claude/dev python` cho 1/1 giết và `(0,0)` trên B và H. Không chạy toàn bảng đột biến B. Không tái lập 836/836 của executor.

### Đăng ký CI

Chạy `python -u .claude/dev/ci_dang_ky_test.py --chay` trên bản sao H, theo `.github/workflows/ci.yml:1117–1126`. Mô phỏng `CI_DANG_KY_SU_KIEN=pull_request`, `CI_DANG_KY_GOC=B` và `CI_DANG_KY_DAU=H` bằng OID đầy đủ, `CI_DANG_KY_WORKERS=2`, `CI_DANG_KY_DOT_BIEN_MANH=ops/nhanh_don_duoc_test.py`. Không khai kết quả job gộp. PATH ưu tiên Ruff 0.15.15. Đăng ký 36/36, hợp đồng launcher Windows 4/4, hợp đồng Ruff CI 3/3, 2.276/2.276 phản chứng đúng. Riêng wp1460 ghi 387/387 giết đúng lý do, 9/9 tự kiểm và 323/323 ca đích đạt trên bản sao không đổi. Bỏ qua một phép kiểm hợp đồng có năm tệp đầu vào trùng byte với B.

Đối chứng chọn sáu bộ con đã đỏ khi review L, gọi riêng `ci_dang_ky_test._chay_that(path)` trên B. Cả sáu tệp test này trùng byte với H. Không chạy trọn lệnh đăng ký trên B.

Kết quả H **rc=1, 15/21 bộ con đạt**, đúng sáu bộ đỏ trên B khi chạy riêng. SHA-256 log H `17625fe389a264531e5cdd06a0a54110ad3c32ec89d87c4ff29ef20e763fc800`. Không coi đăng ký xanh chỉ vì số mục và phản chứng đầy đủ.

| Bộ con | Kết quả đo cả B lẫn H, rc=1 |
|---|---|
| `ops/wp1633_wire_control_test.py` | FileNotFoundError, thiếu `/usr/bin/ssh-keygen`. |
| `.claude/dev/mcp_gh_test.py` | 38/42, PermissionError ở A5, A6-302, A6-303, A7. |
| `ops/codex_cloud_setup_test.py` | 12/13, `source_cung_chay_main` TimeoutExpired. Bộ điều phối báo còn tiến trình con sau khi thoát. |
| `ops/cloud_agent_creds_test.py` | 51/66, 85/143 đột biến. Trùng tên lỗi, có PermissionError. |
| `ops/canh_tuoi_audit_test.py` | 513/514, 348/352 đột biến, `n16_socket_that` PermissionError. |
| `ops/canh_do_lien_tiep_test.py` | 54/55, 119/122 đột biến, `transport_that` PermissionError. |

### Toàn vẹn checkout

Ảnh đầu và cuối trên `cay-kho/` với `GIT_OPTIONAL_LOCKS=0` so bằng `cmp` rc=0. HEAD và tree không đổi, `git status --porcelain --ignored -uall` rỗng, `git diff --quiet` và `git diff --cached --quiet` đều rc=0. `git ls-files -z | xargs -0 sha256sum | sha256sum` trên 19.986 tệp cho `0ed702d5a8fdb9f9d718f35f47dae0bdb35135407b5b0f0966e108ee6954b4fb`. Băm `git ls-files --stage` là `7e1d3293388104069e975204e3e1446dda61fac68a2cc0cd11a801b5b6a609a1`. Băm tệp index cũng không đổi. Hai mốc chỉ chứng minh không có chênh lệch quan sát được. `PROMPT.md` trùng byte với snapshot.

## Không đo được

- **A10 thật và vòng đời đầy đủ theo §12.** Phiên có UID 0, lệnh iptables và tài khoản evalagent hiện hữu, nhưng `CapEff` toàn 0. Không dựng, đổi hay thu hồi hạ tầng thật trong review chỉ đọc. Không gọi API DeepSeek, không chạy Claude Code thật. Hồ sơ executor nêu 8 DAT, root 7 DO, tháo khoá có DO, sổ đúng danh tính và số lượt cho/chặn của proxy. Đó là lời khai, không có lần đo độc lập trong review này. Hồ sơ cũng xác nhận chưa chạy dong thật. Cần bằng chứng tám dòng và rc cùng ảnh trước/sau một vòng mở–gỡ thật, kể cả quyền và nơi giữ sổ. Không đồng nhất mô phỏng curl hay runuser với kết nối thật.
- **Windows required, not_run.** Chưa có hai lượt trên cùng máy của chủ kho. Không thể xác nhận M3(a), chưa có dữ liệu xét (b) và (c). Cần kết quả theo ID và bằng chứng chặn DeepSeek trên nền thực. Hai nhánh trả chuỗi bỏ qua trong F04 không thay được phép đo này. Không chạy macOS thật.
- **Merge và phạm vi offline.** Không đo CI thật trên GitHub, connector, full_mutant_audit của M9 hoặc duyệt merge của chủ kho. Không push, không đăng nhận xét, không chuyển state. Biên nhận CI từ máy khác không được suy ra từ log local. Không dùng lời khai executor để đánh dấu phần thiếu là đạt.

## Kết luận

**CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu** đóng 3 lớp P1 và 4 lớp P2, bằng chứng A10 và vòng hoàn tác thật, bộ launcher N/N, kết quả Windows bắt buộc và các cổng còn thiếu trên SHA cuối. Chuyển điều phối E3 theo §9 với F05–F06. Theo ADR-0060 M1 không approve. Dùng trần §5 khi tính bản vá, nếu vượt phải xét cắt phần tài liệu M6 rồi đo lại như đặc tả. Không tự mở rộng write set hoặc thay đổi cổng biên nhận.

## Phụ lục · ADR-0069 Q5

<details>
<summary>Bản ghi ma-2.json để điều phối lưu cùng ma-1.json</summary>

Đã gọi `packet_loop._vl_noi_tai` trên bản ghi dưới và so từng cặp ID/slug tiền nhiệm với `VERDICT_LUOT1.md`. Kết quả 7 lớp mở và 7/7 cặp khớp. Gói không có ma-1.json gốc để chạy trọn `kiem-verdict --truoc` và đối chiếu thời điểm của hai bản ghi. Không dựng thời điểm giả cho lượt 1.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "PROVIDER-DEEPSEEK-LAUNCHER",
  "loai": "ma",
  "luot": 2,
  "doi_tuong": "bed0aa50a24c5930f4066a23c133be85969081b3",
  "luc": "2026-12-18T12:47:05Z",
  "reviewer": {"provider": "openai_codex", "model_family": "openai"},
  "nguon": "runs/d2d9c498 · out/VERDICT.md",
  "ket_luan": "changes_requested",
  "findings": [
    {"id": "F02", "class_slug": "bang-chung-kiem-trong", "muc": "P1"},
    {"id": "F04", "class_slug": "ca-khong-do-dau-ra-hop-dong", "muc": "P2"},
    {"id": "F05", "class_slug": "loi-phep-do-thanh-dat", "muc": "P1"},
    {"id": "F06", "class_slug": "hoan-tac-cach-ly-thieu-trang-thai", "muc": "P1"},
    {"id": "F07", "class_slug": "huong-dan-goi-agent-khong-dong-bo", "muc": "P2"},
    {"id": "F08", "class_slug": "dot-bien-shell-do-vi-thieu-tep", "muc": "P2"},
    {"id": "F09", "class_slug": "host-claude-gop-rong-voi-vang", "muc": "P2"}
  ],
  "bang_lop": [
    {"class_slug": "thu-tu-kiem-cach-ly", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "bang-chung-kiem-trong", "finding_ids": ["F02"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "assurance-deepseek-theo-provider", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "ca-khong-do-dau-ra-hop-dong", "finding_ids": ["F04"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "loi-phep-do-thanh-dat", "finding_ids": ["F05"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "hoan-tac-cach-ly-thieu-trang-thai", "finding_ids": ["F06"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "huong-dan-goi-agent-khong-dong-bo", "finding_ids": ["F07"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "dot-bien-shell-do-vi-thieu-tep", "finding_ids": ["F08"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "host-claude-gop-rong-voi-vang", "finding_ids": ["F09"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"}
  ],
  "doi_chieu": [
    {"finding_id_truoc": "F01", "class_slug": "thu-tu-kiem-cach-ly", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "Qua `main` với CLI giả, rc=1 của bash, thiếu bash, hết giờ, win32, darwin × có/không lý do bỏ probe cho 10/10 lượt rc=15, không gọi version, không chạy con, sổ hong, PID null. Hai lượt đạt ghi đúng danh tính và con nhận đúng URL. Ép chọn lại trong `chay_cac_probe` cho thứ tự DAT → version → version, DO → 15. Kết luận về thứ tự, nền ngoài Linux chỉ mô phỏng."},
    {"finding_id_truoc": "F02", "class_slug": "bang-chung-kiem-trong", "nhan": "VÁ HỜ", "bang_chung": "Tám mã đúng, cả khi đảo thứ tự, đều DAT. Thiếu, trùng thay thiếu, mã lạ, log, DO, rỗng, rc=1 đều bị bác. Nhưng thêm dòng trắng vẫn DAT và chạy con 2/2 lần. A10 thật chưa đo."},
    {"finding_id_truoc": "F03", "class_slug": "assurance-deepseek-theo-provider", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "Với reviewer DeepSeek khác họ có bằng chứng, số bị bác B → L → H là 8/8 → 0/8 → 8/8. H bác cả 8/8 vì provider ngoài danh sách, đối chứng Codex hợp lệ 8/8. Ba cấu hình còn lại cũng bị bác. Đường executor tồn tại y nguyên trên B, tách riêng bên dưới. Đã kiểm phần thay đổi ở cổng theo quyết định r2."},
    {"finding_id_truoc": "F04", "class_slug": "ca-khong-do-dau-ra-hop-dong", "nhan": "VÁ HỜ", "bang_chung": "Chỉ sửa transport lúc ghi sổ làm A1 đỏ, đổi chế độ gọi shell làm A13 đỏ, cho lọt từng mẫu reviewer làm c102 đỏ 3/3. Nhưng đổi chương trình chạy shell, bỏ nhánh mặc định theo nền, bỏ thao tác tạo luật, gỡ proxy hoặc gọi kiểm ngoài vẫn qua ca tương ứng. Hai ca shell trả lý do bỏ qua trên nhánh win32."},
    {"finding_id_truoc": "F05", "class_slug": "loi-phep-do-thanh-dat", "nhan": "VÁ HỜ", "bang_chung": "`id` và `env` hỏng, mã dịch vụ, TLS thông thường và timeout thông thường đã DO. Lỗi lọc môi trường và cặp kết quả CONNECT mâu thuẫn với lỗi đo vẫn cho rc=0. Xác nhận `kiem` chuyển tiếp cùng kết quả qua runuser giả."},
    {"finding_id_truoc": "F06", "class_slug": "hoan-tac-cach-ly-thieu-trang-thai", "nhan": "VÁ SINH LỖI MỚI", "bang_chung": "Vòng sạch trả 751/705, bốn đối chứng có sẵn trả 3 và không đổi. Còn sót luật theo UID. Bản vá ghi trạng thái nhưng có thể ghi thiếu quyền, xoá trạng thái sau lỗi gỡ, xoá cả tệp có trước và yêu cầu xoá home chứa sổ của ví dụ. Có đo cả mở dở. Chưa tháo hệ thống thật."},
    {"finding_id_truoc": "F07", "class_slug": "huong-dan-goi-agent-khong-dong-bo", "nhan": "VÁ SINH LỖI MỚI", "bang_chung": "Parser nhận lệnh, bỏ run root trả 2. Help, gợi ý shell và danh sách ở dòng 519 đều đủ bốn giá trị. Giải thích PATH mới trái cả `_thuc_thi` lẫn dòng 521. Ví dụ và vòng đời sổ chưa khớp. Các gợi ý không nói về ngoại lệ bỏ probe."}
  ]
}
```

</details>

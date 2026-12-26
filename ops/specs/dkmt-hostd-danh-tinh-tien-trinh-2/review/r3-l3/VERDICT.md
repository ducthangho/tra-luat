VERDICT: changes_requested

# Review đặc tả lượt 3 — Issue #1875

**SHA-256 đặc tả tự tính:** `a5b58c21e2d1c1c0c9ed5d9bdd3d2d68e3192a87965d9db472c97a86bfcfc416`

**Kết quả:** 0 P0, 2 P1, 3 P2, 1 P3. Có 6 finding thuộc 5 lớp.

Hai lỗi P1 đã tái hiện trên Linux. Khi mất khả năng đọc giờ khởi động, bản thử có thể quên host đang phục vụ và mở thêm host thứ hai. Khi hai lệnh dừng chạy xen kẽ, lệnh đã kiểm tra host cũ có thể tắt host mới.

**Dừng cứng theo ADR-0069 Q4.** Lớp S11 xuất hiện lần thứ năm sau khi tính kế thừa. Hai chuyển tiếp liên tiếp cũng có tỷ lệ đóng lớp 0/1. Packet hiện tại phải tách theo Q3 mục 2.

## 1. Phạm vi và nhận dạng

| Thuộc tính | Giá trị tự kiểm |
|---|---|
| Packet | `dkmt-hostd-danh-tinh-tien-trinh-2` |
| Revision | 3 |
| Loại review | `dac_ta`, lượt 3 |
| Branch | `ops/dkmt-hostd-danh-tinh` |
| `reviewed_sha` | `65c669c5bf2f0e8e49f003db9f4965f709767b1e` |
| Tree | `4d29f291a1cd324ed4cdaea4134ada00cc59a96a` |
| Nền | `93ada135f6b702c21e6f30efd1395b044def4b2a` |
| Blob đặc tả | `65ef5f53694ce9451cd4da47313d0c0fb08a8d77` |
| SHA-256 bản thử | `25dee7bc8529710e197ed28a52f24d059a90dc62369566f9d6ff5d0e992d92a3` |
| Review Class | `sensitive`, khớp classifier trên 6 đường dẫn |
| Windows | `required` |
| Provider | `openai_codex` |
| Model family | `gpt` |
| Execution surface | `codex_cli` |
| Transport | `machine` |
| Run ID | `ebf51be68eab42f5ab0992d6b2c20502` |
| Sandbox | `workspace-write`, checkout được đối xử chỉ đọc |
| Môi trường | Linux x86_64, Cargo 1.83.0, Node v22.24.0 |

Nguồn đặc tả là `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r3.md` tại `reviewed_sha`. Băm blob Git và bản checkout khớp nhau, khớp chỉ thị.

Đây là review đặc tả trước khi cấp lease thi công. Không có generation thi công được cấp hoặc suy ra từ lượt này.

Trong báo cáo, `r3` và `r2` chỉ hai tệp đặc tả tương ứng. Số dòng `supervisor.rs` mặc định tính trên bản sao đã áp `ban-thu.patch`. Các đường dẫn Rust và PowerShell tính từ `.agents/skills/dieu-khien-may-tinh/`.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn đối chiếu là `review/r2-l2/VERDICT.md` và `review/verdict_lop/dac_ta-2.json`. SHA-256 r2 tự tính là `e495a11a1fa95061c8844a5ef9955c45529e79675785f77dba0dea6885472491`, khớp biên nhận.

| Finding trước | `class_slug` | Nhãn |
|---|---|---|
| S11 | `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | **VÁ SINH LỖI MỚI** |

Kết quả đối chiếu từng biểu hiện của S11 lượt 2:

| Biểu hiện cũ | Kết quả tự kiểm trên r3 |
|---|---|
| T3 thiếu tên đúng ở nơi cài lạ | R3 dòng 22–26 bỏ điều kiện nơi cài. `same_process` dòng 832–838 không còn phân loại bằng đường dẫn. Biểu hiện cũ hết đối tượng áp dụng. |
| T6 thiếu ca cổng bận rồi trống | R3 dòng 22–27 bỏ bước giữ cổng riêng của `start`. Việc giữ cổng thuộc `claim_host` và `hold_port` dòng 1752–1792. Biểu hiện cũ hết đối tượng áp dụng. |
| Khai sai độ phủ `status`, `refresh-token`, nhận lại tunnel | Đã có kiểm tra trực tiếp ở `g23`, dòng 3307–3316. Tôi chạy lại `status_bo_gio`, `refresh_bo_gio`, `nhan_lai_bo_gio` và cả ba đều làm `g23` đỏ. |
| Độ phủ sau khi viết lại §2 và §6 | Phát sinh khoảng trống mới. Tôi tìm được 13 đột biến qua đủ 64 ca Rust gốc, sau đó viết 9 ca đối chứng bắt đủ 13. Phép đo tay dòng 137 cũng thiếu bước khôi phục PID. |

Hai nhánh cũ được bỏ theo thiết kế mới, một nhánh đã được kiểm trực tiếp. Theo PROTOCOL §8.3, chừng đó chưa đủ đóng lớp khi còn biểu hiện mới cùng cơ chế.

**Đếm hội tụ**

| Chuyển tiếp | U | F | Tỷ lệ |
|---|---:|---:|---:|
| Lượt 1 → 2 | 1 | 0 | 0% |
| Lượt 2 → 3 | 1 | 0 | 0% |

Tôi đọc lại bốn bản ghi tiền nhiệm tại commit `11d657ef8ec375e2481005124a54451925a2af6e`. Ba lớp kế thừa có số lần xuất hiện thực tế lần lượt là 4, 3, 2. Theo ADR-0069 Q3, mỗi lớp chuyển sang packet này với số đếm 2.

S11 có tổng `2 + 1 + 1 + 1 = 5`. Hai điều kiện dừng cứng của Q4 mục 3 và mục 4 cùng đạt.

## 3. Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | Từng nghĩa vụ §2 có phép đo phân biệt đúng và sai hoặc được khai rõ chưa đo. | 5 nhóm T, 1 phép đo tay, 40 đột biến Linux, 7 đột biến Windows đọc mã, 15 đột biến bổ sung | S11 | mo | P2 |
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | Mỗi lần ghi hoặc xoá bảo toàn cặp PID và giờ, thời hạn và thứ tự dừng khớp hợp đồng. | 2 nơi ghi, 4 nơi xoá, 3 lời gọi chờ chung, 1 vòng chờ dừng êm | S15 | mo | P2 |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | Mất khả năng quan sát một tiến trình còn sống không làm mất dấu nó rồi tạo bản thứ hai. | 7 nơi hỏi ở §2.2, hàm chờ và 2 nhánh quan sát nền tảng | S16 | mo | P1 |
| `tat-nham-tien-trinh` | Mọi thao tác kết thúc phải tác động đúng tiến trình đã được xác minh. | 2 đường dừng host, 2 đường tắt tunnel, 2 đường tắt child và 3 cơ chế kết thúc | S17 | mo | P1 |
| `tuan-thu-luat-dac-ta-va-quan-tri` | Đặc tả khai trung thực phạm vi, số đo, quyền quyết định, nguồn kế thừa và điều kiện dừng. | L1–L7, 6 ADR được giao, 6 đường dẫn, 6 biên nhận trước lượt này | S18, S19 | mo | P2 |

Không mở thêm slug. Các phát hiện mới vẫn thuộc năm cơ chế được giao quét.

## 4. Chi tiết finding

### S16 · P1 · `mac-ket-khong-ro-va-tu-dong-hoi-phuc`

**Mất khả năng đọc giờ bị đồng nhất với tiến trình đã hết.**

**Chỗ:** r3 dòng 57, 63–69, 105, 112–114, 165. `supervisor.rs` dòng 769–778, 805–835, 1263–1264, 1338–1382, 1487–1505, 1683–1703.

**Cơ chế**

Trên Linux, dòng 810 dùng `unwrap_or_default()` khi đọc `boot_id`. Nếu `/proc/<pid>/stat` đọc được nhưng `boot_id` lỗi, hàm `look` vẫn trả kết quả với giờ rỗng. Khi tệp chứa giờ hợp lệ, dòng 834 so giờ đã ghi với chuỗi rỗng và trả `false`.

Trên Windows, dòng 777 cũng tạo giờ rỗng nếu `GetProcessTimes` thất bại. Ngoài ra, dòng 778 vẫn phụ thuộc kết quả `image_unless_ended` ngay cả khi đã lấy được giờ.

Các nơi gọi diễn giải `false` thành tiến trình không còn chạy. Hệ quả lan sang quyết định xoá, từ chối thay cấu hình và mở tunnel.

**Bằng chứng tự đo**

Tôi dùng host `direct` thật của bản thử, Desktop Commander giả của `test_dkmt.py`, cổng và tệp trạng thái riêng. Bản đối chứng chỉ thay nguồn đọc `boot_id` bằng đường dẫn không tồn tại để gây lỗi đọc. PID, nội dung `stat`, tiến trình và tệp ban đầu vẫn hợp lệ.

| Trạng thái đầu và thao tác | Kết quả |
|---|---|
| Host PID 593 có giờ đúng, chạy `stop --force` khi đọc `boot_id` lỗi | `rc=0`, tệp thành PID 0, mất giờ, host 593 vẫn trả lời |
| Host PID 622 có giờ đúng, chạy `start` đổi cổng khi đọc `boot_id` lỗi | `rc=0`, host 641 được mở, cả 622 và 641 đều sống, host cũ vẫn trả lời |
| Tunnel thử đang sống, có giờ đúng, đọc bình thường | `TunnelReady=true` |
| Cùng tunnel, chỉ làm lỗi đọc `boot_id` | `TunnelReady=false`, sau `stop` nhận `rc=0`, PID bị xoá nhưng tiến trình còn sống |
| Khôi phục cặp và chạy bản đọc bình thường | `stop` kết thúc đúng tiến trình |

Đã dọn các tiến trình thử. Trường hợp này khác giới hạn r3 dòng 105. Tiến trình vẫn mở và quan sát được, chỉ nguồn giờ bị lỗi. Cũng khác dòng 165, vì việc ghi giờ ban đầu đã thành công.

**Đề xuất vá cả lớp**

Trong packet kế nhiệm, phân biệt tối thiểu ba kết quả quan sát có ý nghĩa cho người gọi:

- Xác nhận đúng tiến trình.
- Xác nhận đã hết hoặc thuộc tiến trình khác.
- Không thu đủ dữ liệu để kết luận.

Với tệp đã có giờ, kết quả thứ ba cần giữ cặp, báo lỗi có vai và PID, ngăn thay cấu hình hoặc mở thêm bản khác. Phải áp dụng cùng quyết định cho các bước chờ, ghi, xoá và nhận lại tunnel.

**Đột biến khoá lớp**

Gây lỗi đọc `boot_id` sau khi đã ghi cặp đúng. Trên Windows, mô phỏng riêng thất bại lấy giờ sau khi mở được handle. Kiểm từng vai và từng lệnh. Đột biến đổi kết quả thiếu dữ liệu thành `false` phải làm đỏ ca giữ PID, ca không sinh host mới và ca không mở tunnel thứ hai.

### S17 · P1 · `tat-nham-tien-trinh`

**Yêu cầu dừng êm có thể kết thúc host khác với host vừa kiểm tra.**

**Chỗ:** r3 dòng 47, 63–75, 85, 102–108, 112. `supervisor.rs` dòng 687–703, 886–915, 1216–1218, 1355–1356, 1486–1496. `http_server.rs` dòng 580–585, 668–675.

**Cơ chế**

`stop_bridge` xác minh cặp tiến trình ở dòng 892. Sau đó nó gửi `POST /shutdown` đến cổng ở dòng 896. Cặp đã kiểm tra không đi cùng yêu cầu dừng.

Một host thay thế có thể tiếp quản cùng cổng và dùng tiếp `local_secret` của cấu hình. Khi nhận yêu cầu, `http_server.rs` thực sự đóng bridge rồi kết thúc tiến trình. Lời khai ở r3 dòng 47 rằng đường dừng êm không tắt ai vì thế không đủ căn cứ.

**Bằng chứng tự đo**

Tôi thêm điểm tạm dừng vào bản sao ngay sau phép xác minh ở dòng 892. Không thay điều kiện nhận diện hoặc nội dung yêu cầu dừng.

1. Lệnh `stop` thứ nhất xác minh host A, PID 559, rồi tạm dừng.
2. Lệnh `stop` thứ hai kết thúc A bình thường.
3. `start` mở host B, PID 583, trên cùng cổng. Giờ khởi động khác A. Host B trả lời được lệnh thử.
4. Cho lệnh thứ nhất tiếp tục.

Kết quả:

```text
stop 1 checked old 559 True
after stop 2 and start 583 True True
stop 1 rc 0 stored PID 583 new gone True
```

Lệnh thứ nhất trả thành công và làm host B thoát. Cặp của B vẫn còn trên đĩa do điều kiện xoá đã so đúng cặp.

Đây là khoảng đua trên đường dừng êm. Giới hạn Linux giữa kiểm tra và `kill -9` ở §4 không bao phủ nó.

**Đề xuất vá cả lớp**

Ràng buộc thao tác dừng với đúng phiên bản host đã được xác minh. Có thể tuần tự hoá thao tác thay host và dừng host, hoặc để phía nhận xác nhận danh tính phiên bản trước khi thực hiện dừng. Nếu cần đổi hợp đồng phía nhận, phải khai `http_server.rs` trong write set của packet kế nhiệm.

**Đột biến khoá lớp**

Giữ ca xen kẽ A → B trên cùng cổng. Khi lệnh cũ tiếp tục, B phải còn phục vụ và cặp của B phải còn nguyên. Bỏ ràng buộc danh tính tại thời điểm thực hiện dừng phải làm ca đỏ. Chạy cho cả `stop` và nhánh thay host của `start`.

### S11 · P2 · `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang`

**Bộ nghiệm thu vẫn thiếu phép kiểm cho nhiều nghĩa vụ mới ở §2.**

**Chỗ:** r3 dòng 53–85, 119–137, 161–166. `supervisor.rs` dòng 92–102, 832–874, 906, 1355–1365, 1486–1505, 1699–1707, 1908–1914, 2009–2011, 2061–2088, 3210–3337.

**Cơ chế**

T1 kiểm tiến trình thật nhưng chưa phân biệt đầy đủ các thành phần của thời điểm khởi động. T2 dùng máy giả nên không kiểm toàn bộ đường truyền danh tính trong các tổ hợp lệnh. T3 không ghi nhận thời lượng chờ, đồng thời lần chạy lại chưa có trạng thái đầu đúng như lời khai.

Tôi chạy riêng 15 đột biến bổ sung trên toàn bộ 64 ca Rust. Hai đối chứng âm bị bắt. Mười ba đột biến còn lại đều nhận `rc=0`, 64/64.

Sau đó tôi bổ sung chín ca trong bản sao độc lập. Bản thử đạt 9/9. Từng đột biến sống sót đều làm đúng ca bổ sung đỏ, `rc=101`.

| Nghĩa vụ | Đột biến qua bộ gốc | Ca bổ sung làm đỏ |
|---|---|---|
| 50 lần chờ | `looks == 50` → `looks == 10` | `ab_time` |
| Khoảng chờ 100 ms | `Duration::from_millis(100)` → `Duration::ZERO` trong hàm chờ | `ab_time` |
| Giữ nguyên hai trường giờ PowerShell | Xoá cả hai trường cũ khi cập nhật | `ab_legacy` |
| Không dùng giờ PowerShell để nhận diện | Ưu tiên giờ PowerShell khác 0 cho host | `ab_legacy` |
| `stop --force` truyền đúng giờ | Bỏ giờ host riêng khi `force` | `ab_force` |
| `start --force` truyền đúng giờ | Bỏ giờ host riêng khi `opts.force` | `ab_force` |
| Chờ sau dừng êm vẫn dùng giờ | Vòng chờ sau HTTP 200 chỉ xét tên | `ab_late` |
| Chạy lại khi tunnel đã thực sự hết | Báo lỗi nếu tunnel có giờ đã hết và host đã được xoá | `ab_retry` |
| Tunnel ghi đè phải so cặp đã thấy | `st.tunnel() == seen` → chỉ so PID | `ab_reread` |
| Tunnel nhận biết bản ghi của chính nó | `st.tunnel() != me` → chỉ so PID | `ab_reread` |
| So đầy đủ định danh Linux | Chỉ so trường ticks, bỏ `boot_id` khi so | `ab_boot` |
| Không tắt chính tiến trình gọi | Bỏ chặn PID của chính mình, dùng chốt thử trước khi phát tín hiệu | `ab_self` |
| PID 0 luôn không chạy | Trả một ảnh `node` giả cho PID 0 | `ab_zero` |

Hai đột biến đối chứng bị bộ gốc bắt:

- `status_control` làm `g23` đỏ, 63/64.
- `tunnel_before_bridge_saved` làm `g11` và `g23` đỏ, 62/64.

**Hai biểu hiện cần lưu ý riêng**

1. **Ca chạy lại T3 chưa dựng đúng trạng thái.** Dòng 3334 chỉ xoá danh sách `stuck`. Theo dòng 1908–1914, PID vẫn còn trong `alive`. Lệnh thứ hai có thể tắt lại tiến trình. Ca này chưa chứng minh hành vi khi tiến trình đã hết trước lần chạy lại như r3 dòng 83 và 125.
2. **Phép đo tay dòng 137 thiếu PID.** Tôi chạy trình tự tương ứng trên Linux với host thử `direct` thật. Sau khi sửa sai giờ rồi `stop --force`, tệp đã có `mcpPid=0` và mất `mcpStartId`. Chỉ khôi phục giờ rồi chạy `stop` cho `rc=0`, host PID 559 vẫn phục vụ. Khôi phục cả PID và giờ ban đầu rồi `stop` mới kết thúc host.

Phép đo tay còn có khả năng phát hiện đột biến `stop_force` nếu kiểm đúng sự sống của host ngay sau lần dừng đầu. Tôi không tính khả năng ấy thành bằng chứng Windows đã đo.

**Đề xuất vá cả lớp**

Lập bảng nghĩa vụ theo từng trường, vai, quyết định, thời điểm đọc lại và trạng thái đầu. Cho máy giả ghi cả số lần lẫn thời lượng chờ. Dùng dữ liệu lệch độc lập của từng vai, hai trường PowerShell khác 0, giờ cùng ticks khác `boot_id`, PID trùng với giờ vừa bị thay và trường hợp tiến trình tự hết trước lần thử lại.

Phép đo tay phải lưu bản sao trạng thái ban đầu, xác minh host thử còn phục vụ, khôi phục đúng cặp trước lần dừng cuối, kiểm sự sống độc lập với trạng thái ghi trên đĩa và có bước dọn dẹp.

**Đột biến khoá lớp**

Giữ 13 đột biến trong bảng thành phản chứng riêng. Mỗi đột biến phải làm đỏ đúng phép so tương ứng. Tiếp tục giữ 40 đột biến Linux hiện có và đo bảy đột biến Windows trên máy thật.

### S15 · P2 · `dong-bo-tep-trang-thai-va-thu-tu-tat`

**Cam kết lỗi sau 5 giây không khớp trình tự thực hiện dừng êm.**

**Chỗ:** r3 dòng 37, 77–85, 125. `references/devtunnel.md` dòng 52 của bản thử. `supervisor.rs` dòng 37–42, 302–303, 865–875, 886–916, 1487–1489 và 3420–3422. `http_server.rs` dòng 30.

**Cơ chế**

Với `stop` không có `--force`, `stop_bridge` đã có thời hạn riêng. Sau khi nhận HTTP 200, vòng chờ của nó có `EXIT_WAIT = 3 × (5 + 2) = 21` giây.

Vòng chờ chung 50 × 100 ms chỉ bắt đầu sau khi `stop_bridge` trả thành công. Trường hợp host vẫn sống có thể nằm trong vòng chờ 21 giây, hoặc trả lỗi trực tiếp từ vòng ấy.

**Bằng chứng tự đo**

Tôi dùng tiến trình `node` thử, trả lời dừng thành công ngay và tự thoát sau 6,2 giây. Tệp có đúng PID và giờ.

```text
t=5.2s; node rc None stop rc None unchanged True
elapsed 6.24 node rc 0 stop rc 0 stored pid 0 error
```

Ở giây 5,2 host vẫn sống, lệnh chưa báo lỗi. Đến giây 6,24 lệnh trả thành công và xoá PID. Kết quả trái lời hứa cho người dùng ở dòng 37 và dòng tài liệu mới.

`g24` không phát hiện việc này vì `Fake::stop_bridge` dòng 2077–2088 không thực hiện vòng chờ sau HTTP 200.

**Đề xuất vá cả lớp**

Chốt riêng thời hạn phản hồi dừng êm, thời hạn tiến trình thoát sau khi đồng ý dừng, thời hạn sau thao tác tắt cứng và thời hạn cho tunnel. Đồng bộ đặc tả, tài liệu và các ca thử với cùng điểm bắt đầu tính thời gian. Nếu giữ thời hạn 21 giây của nền, phải sửa lời hứa 5 giây cho đúng phạm vi.

**Đột biến khoá lớp**

Dùng host thử tự thoát trước và sau ngưỡng 5 giây nhưng vẫn trước 21 giây. Kiểm mã thoát, khoảng thời gian, cặp còn trên đĩa và tình trạng tunnel. Thay thời hạn hoặc chuyển điểm bắt đầu tính phải làm đúng ca đỏ.

### S18 · P2 · `tuan-thu-luat-dac-ta-va-quan-tri`

**Thiếu nhận diện E3 khi đảo quyết định xử lý tunnel không rõ danh tính.**

**Chỗ:** r2 dòng 32, 81, 120, 132–139. `review/r2-l2/PROMPT.md` dòng 21. R3 dòng 18–22, 34–43, 63–69, 105, 139–147. ADR-0067 dòng 28, 42–47. `soan-spec` L7 dòng 137–145.

**Cơ chế**

R2 ghi quyết định chủ kho ngày 24-12-2026 rằng tunnel không rõ thì giữ nguyên và báo lỗi. Chỉ thị lượt 2 xác nhận lại quyết định đó.

R3 bỏ kết quả không rõ, kể cả khi thiếu dữ liệu quan sát. Nguồn giao việc ngày 26-12 được trích ở dòng 43 yêu cầu viết lại và gửi review. Trong phạm vi hồ sơ được giao, tôi chưa thấy quyết định mới chấp nhận việc thay đổi hành vi này.

Danh sách đưa chủ kho duyệt ở §0.1 chưa nêu hậu quả mất PID và mở thêm host hoặc tunnel mà S16 đã đo. §7–§8 chỉ nêu E4 và E5.

**Kịch bản cụ thể**

Tunnel vẫn sống, tệp có cặp đúng, nguồn đọc giờ tạm lỗi. Quyết định đã ghi ở r2 yêu cầu giữ trạng thái và báo lỗi. Bản thử r3 trả `rc=0`, xoá PID và để tunnel sống. Phép đo `tunnel.py` của reviewer đã tái hiện đúng chuyển tiếp này.

**Đề xuất vá cả lớp**

Ghi rõ quyết định cũ, thay đổi dự kiến, bằng chứng, hậu quả và mã E3 trong hồ sơ kế nhiệm. Nếu đã có quyết định thay thế, dẫn nguồn bền. Giữ E4 cho thao tác trên máy thật và đưa điều kiện thao tác ấy về mục phạm vi tương ứng theo L7.

**Đột biến khoá lớp**

Đối chiếu từng quyết định có nguồn ở r2 với hành vi kế nhiệm. Bỏ dòng nhận diện thay đổi hoặc thay bằng lời khai không có quyền quyết định mới phải làm phần kiểm authority không đạt.

### S19 · P3 · `tuan-thu-luat-dac-ta-va-quan-tri`

**Một số lời khai hiện trạng cần phân biệt rõ đơn vị đếm và thao tác thực tế.**

**Chỗ:** r3 dòng 18, 106, 151–159. `scripts/devtunnel-host.ps1` dòng 664–671, 1009–1020, 1086–1097. `soan-spec` L1, L4 và L5.

**Bằng chứng**

- Hồ sơ trước lượt này có 4 lượt review của #1867 và 2 lượt của #1875. Tổng thực tế là 6 lượt. Con số 4 ở §9 là số sau khi quy đổi kế thừa. Dòng 18 đang dùng cách diễn đạt dễ hiểu thành tổng lượt của hai packet.
- Dòng 106 viết PowerShell `stop` chỉ đặt PID về 0. Dòng 669–670 của script còn đặt hai trường `*StartFileTimeUtc` về 0 nếu trường tồn tại. Hai trường `*StartId` mới không được xử lý trong nhánh ấy.
- Bảng số đếm §9 thiếu thời điểm đo ngay cạnh số theo L5.

**Đề xuất vá cả lớp**

Tách số lượt thực tế khỏi số quy đổi, ghi thời điểm đối chiếu và mô tả đủ thao tác PowerShell trên trường cũ và trường mới. Không cần sửa PowerShell cho finding này.

**Đột biến khoá lớp**

Thay số quy đổi thành số thực tế hoặc bỏ một nhóm trường bị PowerShell thay đổi. Phép đối chiếu với sáu JSON lịch sử và các phép gán của script phải phát hiện sai khác.

## 5. Lệnh đã chạy và kết quả

Mọi bản sao, chương trình thử, log, cache và `CARGO_TARGET_DIR` của reviewer nằm dưới `w75/nhap`. Các lệnh Cargo dùng toolchain `+1.83.0` và `--offline`.

### Passed

| Lệnh hoặc phép đo | rc | Bằng chứng dương |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree} HEAD^` | 0 | Khớp ba OID ở mục 1 |
| `git show HEAD:<spec> \| sha256sum` và `sha256sum <spec>` | 0 | Hai băm khớp băm được giao |
| `git diff --exit-code c404dd5c 93ada13 -- .agents/skills/dieu-khien-may-tinh` | 0 | Không có thay đổi skill giữa hai mốc |
| `_tinh_lop_tu_write_set` qua `python3 -B` | 0 | 6 đường dẫn, `sensitive` |
| `git apply --check --whitespace=error ban-thu.patch` | 0 | Áp được nguyên bản |
| `git apply ban-thu.patch` trên bản sao nền | 0 | Áp thành công |
| `git diff --numstat` trên bản sao | 0 | `supervisor.rs` +343/−111, tài liệu +1/−0 |
| `git diff --check` trên bản sao đã áp | 0 | Không lỗi khoảng trắng của thay đổi sản phẩm |
| `cargo +1.83.0 test --offline --locked` trên nền hostd | 0 | 61/61 |
| `cargo +1.83.0 test --offline --locked` trên bản thử hostd | 0 | 64/64 |
| `cargo +1.83.0 test --offline --locked -- supervisor` × 10 | 0 từng lượt | 25/25 từng lượt, không ignore |
| `cargo +1.83.0 build --offline --locked` | 0 | Dựng được hostd Linux |
| `python3 -B dot-bien.py <rust> <scratch>` | 0 | 40/40 đột biến bị đúng ca đích bắt |
| `cargo +1.83.0 test --locked --offline --target x86_64-pc-windows-gnu --no-run` | 0 | Dịch và liên kết được tệp test Windows |
| `python3 -B dot-bien-windows.py` trên bản sao riêng, sau đó dịch chéo `--no-run` | 0 | Áp dụng được các neo, dịch được bản có 7 lựa chọn đột biến |
| `python3 -B more.py <rust>` | 0 | Chạy đủ 15 đột biến bổ sung, 13 sống, 2 bị bắt |
| `python3 -B ab.py <rust>` | 0 | Bản thử 9/9, 13 bản đột biến đều đỏ đúng ca bổ sung |
| `python3 -B delay.py` | 0 | Tái hiện S15 |
| `python3 -B manual.py <test_dkmt.py>` | 0 | Tái hiện S11 và S16 |
| `python3 -B tunnel.py` | 0 | Tái hiện S16 trên vai tunnel |
| `python3 -B interleave.py <test_dkmt.py>` | 0 | Tái hiện S17 |
| `python3 -B .claude/dev/packet_loop.py doctrine-scan --root .` | 0 | 20 tệp, 0 chỗ chép doctrine |
| Probe `ci_dang_ky_test.py` bằng `loi_ruff_ci()` | 0 | `RUFF_CONTRACT 3 []` |
| `packet_loop.py kiem-verdict ...dac_ta-2.json --truoc ...dac_ta-1.json` | 0 | Biên nhận lượt trước hợp lệ |
| `packet_loop.py kiem-verdict ket-qua.json --truoc ...dac_ta-2.json` | 0 | `HỢP LỆ`, `dac_ta-3`, `changes_requested` |

Mã thoát 0 ở các script phản chứng chứng minh phép đo đã chạy xong. Kết quả hành vi sai được ghi riêng tại từng finding.

### Failed

| Lệnh | rc | Kết quả và phạm vi |
|---|---:|---|
| `python3 -B scripts/test_dkmt.py --hostd <hostd-thử>` lần đầu | 1 | 2070/2072, thiếu bản sao tài liệu adapter Claude và lệch checksum |
| Cùng lệnh sau khi bổ sung đúng tài liệu nền vào scratch | 1 | 2071/2072, chỉ còn `bin:matches_its_sums`. Khớp lời khai r3 về bản thử chưa dựng lại `bin/` |
| `cargo +1.83.0 test --offline --locked --manifest-path rust/dkmt-router/Cargo.toml` | 101 | 29/30 trên cả nền lẫn bản thử. `cloud::tests::git_guard_checks_every_ancestor` gặp `.git` có sẵn ở thư mục scratch |
| `python3 -B scripts/tl.py --selftest` trên clone riêng đã áp bản thử | 1 | 1780/1794. 14 ca đỏ thuộc nhóm `r973`, `wp433`, `wp727`. Chưa có phép đo đối chứng toàn bộ selftest trên nền để quy nguyên nhân |
| `python3 -B -m ruff check --no-cache --select F scripts/tl.py` | 1 | Ruff 0.17.8 báo 12 F821. Kết quả lint trùng từng byte với bản nền, delta 0 |
| `git diff --check HEAD^ HEAD` trên commit hồ sơ | 2 | 16 dòng khoảng trắng cuối dòng và cảnh báo dòng trống cuối tệp trong `ban-thu.patch`. Khi áp patch, diff sản phẩm sạch |
| `git rev-parse --verify refs/remotes/origin/master` | 128 | Clone được giao không có ref này |

### Skipped

- Không có ca bị bỏ qua trong các lượt Rust Linux hostd đã công bố 61/61, 64/64 và 25/25.
- Không tính phép dịch chéo Windows thành ca hành vi đã đạt.

### Not run

- Windows thật, mười lượt Windows liên tiếp, bảy đột biến chạy thật trên Windows.
- Phép đo trực tiếp trên hai máy chủ kho.
- Dựng release bằng container và `build-release.sh --check`.
- CI GitHub, kiểm lease live, quyền merge và các bước deploy.

Các phép đo trên nằm ngoài capability hoặc phạm vi review đặc tả được cấp.

## 6. Đã kiểm và sạch

### Ghi và xoá cặp PID, giờ

- `HostState::bridge`, `tunnel`, `set_bridge`, `set_tunnel` tại dòng 91–102 đóng gói đúng cặp.
- `claim_host` ghi chính nó tại dòng 1789.
- `tunnel_round` ghi tunnel vừa mở tại dòng 1695–1703.
- `start` xoá có điều kiện bằng cả cặp tại dòng 1372–1377.
- `stop` xoá có điều kiện bằng cả cặp tại dòng 1490–1494 và 1500–1504.
- Bốn đột biến chỉ so PID khi xoá đều bị `g23` bắt.
- Không tìm thấy phép gán trực tiếp PID riêng lẻ trong mã sản xuất Rust của bản thử.
- Hai trường `*StartFileTimeUtc` không được dùng để nhận diện trong bản thử.

### Nhận diện và tắt cứng

- `g22` chạy với tiến trình `node` thật, kiểm giờ đúng, giờ sai, không có giờ và trạng thái đã hết.
- `image_from_stat` đọc trường 22 đúng trên Linux. `g21` giữ quy tắc `Z` kết hợp số luồng.
- Mã Windows dòng 845–853 dùng cùng giá trị `Process` cho quan sát và kết thúc, có `PROCESS_TERMINATE`. Không còn gọi `taskkill.exe` trong đường này.
- Cả hai nhánh `stop_tracked` chặn PID của chính tiến trình gọi.
- Khoảng đua giữa kiểm tra và `kill -9` trên Linux đã được khai ở §4.
- Nhánh tệp thiếu giờ vẫn xét tên như nền. Rủi ro nhận nhầm với tệp cũ đã được khai. Giới hạn đó cũng cần được hiểu là áp dụng cho bản ghi mới bị thiếu giờ theo dòng 57.

### Độ phủ đã xác nhận

Đếm độc lập các đột biến đi kèm:

| Ca đích | Số đột biến Linux | Kết quả |
|---|---:|---|
| `g22` | 9 | 9 bị bắt |
| `g23` | 25 | 25 bị bắt |
| `g24` | 4 | 4 bị bắt |
| `g21` | 1 | 1 bị bắt |
| `g6` | 1 | 1 bị bắt |
| **Tổng** | **40** | **40 bị bắt** |

Đếm mã Windows được 7 tên đột biến riêng. Chỉ xác nhận cấu trúc và khả năng dịch.

### Quản trị, write set và trần

- Ba dòng khai đầu tệp đúng mẫu. Không có dòng khai `ADR-0052` cạnh `ADR-0055`.
- Hai OID của ADR-0053 và ADR-0055 có tệp ADR tại commit khai, không có tại cha thứ nhất, cùng nằm trên chuỗi first-parent của nền được giao.
- Các phép `git cat-file -e` tương ứng trả 0 và 128 đúng điều kiện có và chưa có tệp. Kiểm first-parent trên nền trả 0.
- Số đo `SHA256SUMS` của PR #1924 là +5/−5. Dự kiến `343 + 1 + 5 = 349` dòng thêm trên 6 tệp khớp §3. Dự kiến nằm trong ngưỡng ADR-0053 nếu đủ điều kiện hiệu lực OID. Hiện chưa thể xác nhận phép kiểm ref mới fetch.
- Lớp hiệu lực `sensitive` đúng theo `ops/lease_publish.py`.
- Lịch sử kế thừa ở bảng §9 đúng sau khi quy đổi.
- Không có thay đổi mã sản phẩm giữa HEAD được giao với cha thứ nhất. Diff HEAD gồm 14 tệp hồ sơ đặc tả.

### Phân loại Windows theo ADR-0060 M3

1. Không thuộc làn lưu trữ M8.
2. Đặc tả khai `windows: required`, đồng thời hồ sơ chứa script Python dùng `subprocess`.

Dừng tại bước 2. **Windows `required`.** Không áp dụng bước miễn tài liệu.

## 7. Không đo được

1. Hành vi thực trên Windows, bao gồm quyền mở handle, đổi tên `.exe`, thời điểm tiến trình thực sự kết thúc, lỗi lấy giờ và các ca riêng của Windows.
2. Việc PID được hệ điều hành cấp lại thật. T1 sử dụng giờ lấy từ một tiến trình khác.
3. Tần suất tự nhiên của lỗi đọc `boot_id` hoặc `GetProcessTimes`. S16 là phép gây lỗi có kiểm soát trên Linux.
4. Tần suất tự nhiên của trình tự xen kẽ trong S17. Phép thử đã cưỡng bức thứ tự bằng điểm tạm dừng trong bản sao.
5. Bản dựng cuối cùng và đối chiếu byte với release.
6. `origin/master` mới fetch theo đúng phép thứ ba của ADR-0053 và ADR-0055. Chỉ thị cấm gọi GitHub nên không fetch. Không công nhận phép kiểm cục bộ thay thế đầy đủ điều kiện đó.
7. Các comment sổ `xet_lai_cach_lam`, quyết định thay thế của chủ kho, lease, ngân sách lời gọi và authority mới nhất trên GitHub.
8. Model và effort thực sự phục vụ từng request, mã thoát cuối của launcher và băm stdout sau khi run kết thúc. Nhận dạng provider, surface, transport lấy từ `run.json` của chính lượt này.
9. Nguyên nhân đầy đủ của 14 ca `tl.py --selftest` đỏ khi chạy trong scratch. Không kết luận các lỗi ấy do bản thử gây ra.

## 8. Quyết định và bàn giao

**Không đóng băng r3. Dừng packet hiện tại và tách theo ADR-0069 Q3 mục 2.**

Hướng chia đề xuất cho phiên điều phối:

1. Tách phần quan sát danh tính và xử lý thiếu dữ liệu, bao gồm S16 và các ca nhận diện thuộc S11.
2. Tách phần điều phối dừng và thay phiên bản host, bao gồm S17, S15 và các ca thứ tự, thời hạn thuộc S11.
3. Đưa quyết định E3, phạm vi E4, số liệu và kế thừa đúng vào đặc tả kế nhiệm. Không dùng việc tách để xoá lịch sử lớp.

Không ghi sổ nhằm tiếp tục review packet cũ sau lần xuất hiện thứ năm. Việc chọn và ghi quyết định tách thuộc phiên điều phối. Tôi không gọi GitHub, không sửa checkout, không commit, không merge và không deploy.

Kiểm tra cuối lúc 05:31:46 UTC ngày 26-12-2026 xác nhận HEAD và tree giữ nguyên, diff/index sạch, không phát sinh tệp untracked. Trạng thái ignored `.codex/` giống lúc đầu.

**Bản ghi JSON đã ghi và kiểm hợp lệ**

- Tệp ` /tmp/claude-0/s/862171019894/scratchpad/w75/runs/ebf51be6/ket-qua.json` 
- Kích thước 2.559 byte.
- SHA-256 `cd80fe3ca024c3db4efca1d48387fe959a4c74c88a17e732bcf61f5cb884fa4d`.
- `kiem-verdict` trả `rc=0`.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-danh-tinh-tien-trinh-2",
  "loai": "dac_ta",
  "luot": 3,
  "doi_tuong": "a5b58c21e2d1c1c0c9ed5d9bdd3d2d68e3192a87965d9db472c97a86bfcfc416",
  "luc": "2026-12-26T05:31:35Z",
  "reviewer": {
    "provider": "openai_codex",
    "model_family": "gpt"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "S11",
      "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang",
      "muc": "P2"
    },
    {
      "id": "S15",
      "class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat",
      "muc": "P2"
    },
    {
      "id": "S16",
      "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc",
      "muc": "P1"
    },
    {
      "id": "S17",
      "class_slug": "tat-nham-tien-trinh",
      "muc": "P1"
    },
    {
      "id": "S18",
      "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri",
      "muc": "P2"
    },
    {
      "id": "S19",
      "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang",
      "finding_ids": ["S11"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat",
      "finding_ids": ["S15"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc",
      "finding_ids": ["S16"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "tat-nham-tien-trinh",
      "finding_ids": ["S17"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri",
      "finding_ids": ["S18", "S19"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "S11",
      "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "r3:22–28 bỏ hai nhánh nơi cài và giữ cổng riêng. g23 bắt cả ba đột biến bỏ giờ ở status, refresh-token và nhận lại tunnel. Trên Linux, 40/40 đột biến kèm theo bị bắt nhưng 13 đột biến bổ sung vẫn đạt 64/64. Chín ca đối chứng đạt 9/9 trên bản thử và bắt đủ 13. Ở r3:137, chỉ trả lại giờ sau stop --force để PID bằng 0, host thử vẫn sống. Khôi phục cả cặp mới dừng được."
    }
  ]
}
```

KET_LUAN: changes_requested

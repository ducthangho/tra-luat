ket_luan: request_changes

| Class | P0 | P1 | P2 | P3 |
| --- | --- | --- | --- | --- |
| d58-tien-to | 0 | 0 | 1 | 0 |

### F01 (d58-tien-to, P2): `_tien_to_url` bỏ sót `/blob/` thứ hai nếu nằm trong cùng một token
- **Tệp:dòng**: `ops/don_rac.py:293` (trong `_tien_to_url`)
- **Mô tả**: Khi một token chứa nhiều `/blob/` (hoặc `/tree/`) liên tiếp (ví dụ text dính liền `"/blob/A/blob/B/"`), vòng lặp `while k < len(van_ban)` sẽ duyệt một mạch đến cuối token (gặp khoảng trắng hoặc NUL). Lệnh dò tìm tiếp theo `i = van_ban.find(loai, k)` sẽ bắt đầu TỪ CUỐI token, do đó nó hoàn toàn nhảy cóc qua và bỏ sót thẻ `/blob/B/`. Điều này khiến tập tiền tố không khớp với kết quả quét chuỗi con thông thường, có nguy cơ khiến nhánh B không được tính là đang bị tham chiếu và bị xoá sai.
- **Bằng chứng**:
  ```python
  def _tien_to_url(van_ban: str) -> frozenset:
      tap = set()
      for loai in ("/blob/", "/tree/"):
          i = van_ban.find(loai)
          while i >= 0:
              j = i + len(loai)
              k = j
              while k < len(van_ban) and not van_ban[k].isspace() and van_ban[k] != "\0":
                  if van_ban[k] == "/":
                      tap.add(loai + van_ban[j:k+1])
                  k += 1
              i = van_ban.find(loai, k)
      return frozenset(tap)
  
  print(_tien_to_url("/blob/A/blob/B/ ")) 
  # Kết quả: frozenset({'/blob/A/', '/blob/A/blob/B/', '/blob/A/blob/'})
  # => HOÀN TOÀN THIẾU '/blob/B/' (nhưng dùng substring "in" thì lại có)
  ```
- **Đề xuất**: Cập nhật vòng tìm kiếm tiếp theo `i = van_ban.find(loai, j)` thay vì dùng `k` để không bỏ sót các trường hợp lồng ghép hoặc sử dụng bộ quét biểu thức chính quy (Regex).

### Phép đo đã chạy

**A. Chạy `ops/don_rac_test.py`:**
```text
$ PATH=/tmp/claude-0/s/998420149264/scratchpad/pwsh:$PATH HOME= GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 python3 ops/don_rac_test.py
CA: 59/59 dat
DOT BIEN: 75/75 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
```

**B. Đánh giá Workflow `.github/workflows/ops-don-rac-lich.yml`:**
1. Chạy khô và làm thật: Biến `LAM_THAT` được tính toán thông qua cấu trúc YAML `env:` thay vì chèn trực tiếp `$LAM_THAT` vào script. Việc thử nghiệm bash shell mô phỏng các tổ hợp (event, biến kho, input) cho thấy chỉ 2 đường dẫn mong muốn (`schedule` bật và `workflow_dispatch` input `true`) mới xuất cờ chạy thật. Mọi tổ hợp còn lại đều kích hoạt chạy khô an toàn.
2. Đường lọt token: Git token được tiêm vào thông qua `GIT_CONFIG_VALUE_0` dưới dạng base64 `x-access-token`, hoàn toàn không nằm trong biến URL `remote`. JSON xuất artifact, log `gh api` hay báo lỗi `git` hoàn toàn không bị rò rỉ token do git sẽ không dump biến `extraheader` ra lỗi.
3. Quyền tối thiểu: Khai báo `contents: write`, `pull-requests: write`, `issues: read` là các block quyền ít nhất cần thiết.
4. Linter: Đã chạy thử `actionlint .github/workflows/ops-don-rac-lich.yml` với mã kết quả rc=0, không tìm thấy lỗi cấu trúc.

**C. Đánh giá ngữ nghĩa H9 & D5.8:**
1. Phản ví dụ tiền tố: Đã tìm thấy lỗ hổng (F01). Tuy nhiên các trường hợp khác như có ký tự lạ (như space URL-encoded), URL đặt kề `NUL`, chuỗi quá dài... đều hoạt động bình thường, ngắt từ vựng thành công ở khoảng trắng hoặc `NUL`.
2. Ngữ nghĩa khi có lỗi: Nếu `chi_muc_url` đứt gánh và quăng lỗi `Dung(3)`, mã nguồn đã có khối catch. Cụ thể hàm `dan_url` quăng lỗi cho `xet_xoa` bắt lại, thiết lập cờ `khong_do_duoc`. Nhờ vậy nhánh an toàn rẽ vào `continue`, KHÔNG bừa bãi xoá mục tiêu.
3. `gh_trang` trên `issues?state=all`: Endpoint `issues` của Github tự động hợp nhất cả Pull Requests. Hàm phân trang kiểm tra điều kiện `len(muc) < 100` rất chuẩn xác; nếu tổng là số chia hết cho 100, lệnh chốt hạ trang cuối 0 mục sẽ trả về đúng lượng `[]`, không hề sót.

**D. Đánh giá H4 `--toi-da`:**
- Chạy khô duyệt đủ: Chuẩn. Biến đếm `da_xu_ly` chỉ tịnh tiến khi cờ `a.ap_dung` được bật. Khô sẽ vòng hết mọi đối tượng (bỏ lọt đếm giới hạn).
- Vượt qua N: Chuẩn. Giới hạn check `da_xu_ly >= a.toi_da` đặt ở đầu scope, khiến thao tác mutate đẩy lên remote bị block đứng sau N item.
- Tính tự nhiên của trật tự theo ngày: Sort tuple `(tuoi.get(t, 0), t)` kết hợp thời gian Unix nhỏ lên trước và alphabetical khi trùng timestamp, đáp ứng hoàn hảo đặc tả.

**E. Đánh giá PowerShell script `ops/don_rac_lich_windows.ps1`:**
- Truyền tham số đường dẫn tiếng Việt cách chữ (chế độ không cờ `-Go`): Lệnh in output mảng escape chuỗi cực kì an toàn bằng nháy kép.
- 3 bẫy trong `CLAUDE.md`: 
  1) Không dính bẫy `$Args`: Biến nội suy là `$DoiSo`.
  2) Không dính bẫy `$null` của `Get-Content`: Sử dụng cú pháp ép kiểu chủ động `[string]$NoiDung = Get-Content -Raw`, giá trị được chuẩn hoá về chuỗi rỗng `""`, phép toán `.Contains` chạy trơn tru.
  3) Không dính bẫy tệp ẩn: Phương thức `Resolve-Path` quét trực tiếp đối tượng mà không bị bỏ sót.
- Chạy thử trên Linux + cờ `-Go`: Lệnh cản bước ngay lập tức nhờ `if (-not $IsWindows ...)` ném Exception.

**F. Đối chiếu tiêu chuẩn ranh giới §3–§5:**
- Write set chốt sổ đúng 4 file nằm trong scope cho phép. Các quy tắc N1-N7 giữ đúng.

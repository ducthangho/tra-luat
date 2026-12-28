tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# wp1967-nen r2 — Bộ kiểm đường nhanh chạy mỗi ca trên bản gốc một lần

```yaml
schema_version: 1
packet_id: wp1967-nen
packet_issue: 1967
mission_issue: 1967
revision: 2
generation: 1
spec_hash: <SHA-256 byte gốc của tệp, ghi ngoài tệp khi đóng băng>
objective: Trong ops/ci_duong_nhanh_test.py, chay_tap_dot_bien chạy mỗi ca đích trên bản gốc đúng một lần trong cây tạm riêng rồi đối chiếu trước khi cấp GIET (chấp nhận có chủ đích việc giảm độ nhạy phát hiện ca chập chờn và hết hạn nhất thời ở pha nền); mọi ca nền không xanh, hết hạn, ném ngoại lệ, lỗi dựng cây hay thiếu kết quả đều làm đột biến dùng nó thành HONG mà không làm gãy phần còn lại của tập.
write_set:
  - {type: exact, path: ops/ci_duong_nhanh_test.py}
depends_on: [wp2054]
executor: google_antigravity
reviewer: codex
environment: cloud
risk: sensitive
review_class: sensitive
windows: required
full_mutant_audit: required
acceptance_criteria: [A1, A2, A3a, A3b, A4, A5]
```

## nguon_cap_viec và mốc

- Nguồn: [#1967](https://github.com/ducthangho/tra-luat/issues/1967), việc 4 của kế hoạch CI bản sửa 2. Chủ kho duyệt kế hoạch và cho soạn bản thu nhỏ ngày 28-12-2026 (giờ Việt Nam), đồng thời giao Antigravity làm Executor/điều phối và Codex làm Reviewer (`#1967` comment `issuecomment-8127037261`). Duyệt soạn không phải cấp lease.
- Packet kế nhiệm `wp1967-nen` (trên cùng Issue `#1967`) được tách từ `wp1967` theo `ADR-0069` Q3 mục 2 (mục sổ xét lại cách làm [`#issuecomment-8135284266`](https://github.com/ducthangho/tra-luat/issues/1967#issuecomment-8135284266) và mục sổ tách [`#issuecomment-8135284665`](https://github.com/ducthangho/tra-luat/issues/1967#issuecomment-8135284665)) sau khi chủ kho chỉ đạo chuyển xử lý `#1967` sang phiên `b8ca87ce` ngày 28-12-2026 (07:56 giờ Việt Nam). `wp1967` đã dừng hẳn (không review mới, không merge); đặc tả `wp1967-nen` r2 (thay trọn r1 chưa đẩy) kế thừa đúng phần việc còn lại và giải quyết nốt hai finding P2 cuối cùng (`F05`, `F07`) của lượt `dac_ta` 4 (`3d649899`).
- **B** là đầu `master` lúc cấp lease, ghi vào `base_sha`; **T** là ứng viên.
- Mốc lúc soạn r2 (đo lúc 08:15 ngày 28-12-2026 giờ VN / `2026-12-28T01:15Z`): `origin/master` = `8aec4bc87e43cac11123010365650a0eeca369c4` (blob `ops/ci_duong_nhanh_test.py` là `c68f776bbd17ed6e176af517eeac668e2701fcf0`, giữ nguyên như mốc `00bc351473072cbc6087374c7e3cd7db77aed15a` sau merge PR `#2073` của `wp2054`). Trước khi cấp lease bắt buộc chạy `ops/lease_publish.py ai-dang-giu` trên đủ ref remote để xác nhận 0 người giữ `ops/ci_duong_nhanh_test.py` (tại mốc soạn, `wp2030-la-r4-g1-claude` đang giữ `ops/ci_duong_nhanh_test.py` còn hạn).
- **Kiểm tương thích nền B với bản thử (preflight):** không dùng đường dẫn tương đối trong cây B (vì bản thử chỉ nằm ở commit đặc tả). Trích bản thử từ đúng OID commit đặc tả ra thư mục tạm **ngoài `<B>`**:
  1. `git -C <kho> show <SPEC_OID>:ops/specs/wp1967-nen/ban-thu.patch > <tam>/ban-thu.patch`
  2. Kiểm `sha256sum <tam>/ban-thu.patch` khớp `69fa980011a7ce33244f97a8e5527632ce9170e3c91f56c962e83e51cbf0a9e6`. Lỗi trích hoặc lệch băm là `KHÔNG ĐO ĐƯỢC` (thiếu/sai hiện vật đặc tả, không kết luận xung đột nền).
  3. Chạy `git -C <B> apply --check <tam>/ban-thu.patch`: `rc=0` là B tương thích bản thử; `rc=1` là xung đột nền (cần lập revision mới); mã khác là `KHÔNG ĐO ĐƯỢC`.
  Đã thử sạch trên `00bc351473072cbc6087374c7e3cd7db77aed15a` (`rc=0`, không fuzz).

## Nguyên nhân và số đo

`chay_mot_dot_bien` hiện chạy từng ca đích trên bản gốc chưa sửa, áp đột biến lên cây tạm, rồi chạy lại ca ấy trên bản sửa.

- **Số đếm trên mốc `00bc351473072cbc6087374c7e3cd7db77aed15a`** (đo `2026-12-27T18:52Z`, sau merge `#2073`): `ops/ci_duong_nhanh_test.py` có **146** ca, **657** đột biến chính (637 đột biến một đích, 20 đột biến hai đích), **677** lượt đích nhưng chỉ **140** ca đích khác nhau ⇒ **537** lượt nền lặp lại. Có **103** ca xuất hiện từ 2 lần trở lên, trong đó `t56_dau_do_bi_bat_tren_duong_nhanh` xuất hiện 6 lần, `t146_han_t56_theo_so_canh` 12 lần, `t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo` 48 lần.
- **Số đo thời gian lịch sử trên nền tiền nhiệm `125fca1122cca342f62256484c9a2b18934fd5e0`** (trước `#2073`: 645 đột biến, 665 lượt đích, 139 ca đích; máy cloud Linux 4 nhân, 27-12-2026, `ops/specs/wp1967-nen/do_nen.py`, SHA-256 `5b66150039f5c83b3de722ad43d3916d0806ea7fd7bc26139561c73470f8b8ed`):

| | giây tiến trình |
|---|---:|
| 665 lượt nền lặp (thời gian từng ca nhân số lần lặp) | 1.286 |
| 139 lượt nền, mỗi ca một lần | 234 |
| riêng `t56_dau_do_bi_bat_tren_duong_nhanh`, 6 lượt | 764 |

Chia cho bốn luồng, phần giảm ước tính khoảng ~4,4 phút trên máy ấy (ước tính, không phải cam kết). Bước này trên CI master trước `#2073`: 23,5, 21,4 và 27,0 phút (job `161084976448`, `161076126365`, `161038205511`), trong đó pha đột biến 19,4, 17,8 và 22,4 phút. PR chỉ có hồ sơ bỏ pha đột biến nên không hưởng lợi. Chưa chạy lại `do_nen.py` hay trọn bộ trên `00bc3514` ở bước soạn đặc tả.

## muc_tieu

Mọi mục sửa trong đúng một tệp `ops/ci_duong_nhanh_test.py`.

1. `chay_tap_dot_bien` chạy mỗi ca đích khác nhau có trong `CA` trên bản gốc **đúng một lần**, trong cây tạm riêng dựng mới bằng `dung_cay_tam({})`, trên cùng `ThreadPoolExecutor` (tối đa bốn việc).
2. Xử lý lỗi nền trọn vòng đời: `dung_cay_tam` bọc phần dựng cây sau `mkdtemp` trong `try/except Exception` để xoá sạch thư mục dựng dở trước khi ném tiếp; `chay_nen` bọc cả `dung_cay_tam({})`, `chay_con` và `shutil.rmtree` trong `try/except/finally`; `chay_tap_dot_bien` bọc `f.result()` của từng Future nền trong `try/except Exception` để lỗi dựng cây hay lỗi Future chỉ làm các đột biến dùng ca đích đó thành `HONG`, không làm gãy các đột biến độc lập khác.
3. Trước khi cộng một đột biến vào số bị giết, `chay_tap_dot_bien` đối chiếu kết quả nền của **từng** ca đích của nó qua `ly_do_nen_hong`: mã thoát khác 0, kênh dấu hết hạn không rỗng, ném ngoại lệ hay thiếu kết quả (`None`) đều làm đột biến ấy thành `HONG` kèm lý do, bất kể lượt trên bản sửa ra gì.
4. `chay_mot_dot_bien` gọi trực tiếp giữ nguyên hành vi mặc định (`nen_o_ngoai=False`): tự chạy nền trước khi sửa, nền không xanh là `HONG`. Bộ tự kiểm phân hạng (`TU_KIEM_DOT_BIEN`) và các ca sẵn có tiếp tục đi đường này. Chỉ `chay_tap_dot_bien` truyền `nen_o_ngoai=True`.
5. Lượt trên bản sửa giữ nguyên hoàn toàn: cây riêng cho từng đột biến, chạy đủ từng ca đích theo đúng thứ tự và bội số (kể cả đích trùng), giữ luật `phan_hang` và luật `HET_HAN` thắng hạng tổng.
6. Bảo toàn toàn bộ mã ngoài vùng cho phép (`dung_cay_tam` chỉ thêm lớp bọc dọn cây dở, `chay_mot_dot_bien`, `chay_tap_dot_bien`, `DOT_BIEN`, cùng ca mới `t1967_nen_chay_mot_lan_va_van_chan_giet` và các helper `ly_do_nen_hong`, `chay_nen`, `_T1967` hoặc `_wp1967_*` không trùng tên cũ): không đổi bất kỳ ca cũ nào trong `CA`, không đổi `DOT_BIEN` cũ, `MAU_RC`, `TU_KIEM_DOT_BIEN`, `tu_kiem_phan_hang`, `phan_hang`, `chay_con`, `main`, hạn giờ, định dạng dòng in hay chế độ `chi_ca`. Hai ngoại lệ dịch chuyển/đổi neo duy nhất sang `ly_do_nen_hong` đều được kiểm AST: `test_go_kiem_chung_ban_goc` (`if rc != 0 or het:` → `if False:`) và đột biến bỏ kiểm hết hạn nền của gói 1599 (`if rc != 0 or het:` → `if rc != 0:`).

Bản thử (`ops/specs/wp1967-nen/ban-thu.patch`) là gợi ý. Executor dùng nguyên hay viết lại đều được, miễn đạt đủ nghiệm thu và nằm trong vùng AST cho phép của A3a.

## Đánh đổi có chủ đích và phạm vi tương đương

- **Đánh đổi có chủ đích về ca chập chờn và hết hạn nhất thời:** chạy mỗi ca đích trên bản gốc đúng một lần thay vì lặp lại theo từng đột biến (103 ca dùng nhiều lần trên `00bc3514`, như `t56` 6 lần, `t146` 12 lần, `t98b` 48 lần) làm **giảm độ nhạy phát hiện ca chập chờn và hết hạn nhất thời** ở pha nền. Minh hoạ toán học (không phải tỷ lệ chập chờn đo của kho): với xác suất đỏ độc lập giả định 1%/lượt, xác suất thấy ít nhất một lượt nền đỏ giảm từ 5,85% (6 lượt) và 38,27% (48 lượt) xuống 1,00% (1 lượt). Không khẳng định cơ chế mới tương đương thống kê hay chỉ nghiêng về phía đỏ. Đánh đổi này được chốt có chủ đích vì: (a) mỗi ca trong `CA` vẫn chạy riêng một lượt độc lập ở pha `CA` đầu `main()` trước `chay_tap_dot_bien`; (b) một lượt nền hỏng duy nhất vẫn đánh `HONG` mọi đột biến cùng ca đích; (c) điều kiện tiên quyết "ca đích xanh trên bản gốc" vẫn được kiểm trước khi cấp `GIET`; (d) đường gọi trực tiếp `chay_mot_dot_bien` giữ nguyên. **Chủ kho duyệt `spec_hash` đặc tả này đồng nghĩa chấp nhận rõ đánh đổi giảm độ nhạy ca chập chờn nói trên.**
- **Phạm vi đo bất biến cây tạm (`do_cay.py`):** `ops/specs/wp1967-nen/do_cay.py` (SHA-256 `4c4904d06e13ec5a3466d7c907c12f90051969cc232a3440180bb89ac6632da9`) chạy từng ca đích trên bản gốc, kiểm đồng thời `rc == 0`, kênh dấu hết hạn rỗng, không ngoại lệ và nội dung + mode tệp bên trong cây tạm `dung_cay_tam({})` không đổi; từ chối danh sách rỗng hoặc tên ca không hợp lệ bằng `rc=2`, trả `rc=1` nếu có ca không xanh hoặc đổi cây. Phép đo này **chỉ chứng minh bất biến bên trong cây tạm**, không chứng minh toàn bộ trạng thái ngoài cây (ví dụ `t56` dựng rồi dọn worktree git tạm ngoài cây qua `tempfile.mkdtemp`). Khi thi công phải chạy lại `do_cay.py` trên nền B thực (sau `wp2054`) trên đủ tập ca đích của B và xác nhận `rc=0`, `KET QUA: DAT`.

## ngoai_pham_vi

- Chạy các nhóm của `gate-ops` cùng lúc, `.github/workflows/**`: cần sửa thứ tự bước và chốt topology; xét riêng sau khi có số đo của packet này.
- Phép nền lặp ở bộ test khác (`ops/lease_publish_test.py`, `ops/bien_nhan_v2_test.py`): packet riêng nếu đo thấy đáng.
- Rút ngắn chính `t56`, đổi hạn `t56` (đã xử ở `#2054`), đổi số luồng đồng thời, hay chữa ca chập chờn.

## nghiem_thu

Trước review mã, trên T, Linux, chỉ chạy kiểm tra tập trung:

- **A1 · ca mới và ca tự kiểm sẵn có.** `t1967_nen_chay_mot_lan_va_van_chan_giet` chạy `chay_tap_dot_bien` thật với `chay_con` giả đọc dấu riêng từng đột biến trong cây tạm. Đòi đủ:
  1. mỗi ca đích chạy trên bản gốc đúng một lần dù nhiều đột biến dùng chung; cây nền riêng và tách khỏi mọi cây đột biến; mọi cây tạm được xoá sau khi xong;
  2. ghi nhận chuỗi đích theo từng cây sửa và khẳng định đủ số lần, đúng thứ tự, đúng bội số (kể cả đích trùng `(a, a)`), mỗi đột biến có cây riêng;
  3. hạng tổng trên bản sửa giữ đúng `SONG_SOT` và ưu tiên `HET_HAN` thắng hạng tổng;
  4. nền đỏ, nền `rc=0` có dấu hết hạn, nền ném ngoại lệ trong `chay_con`, ca đích thứ hai không xanh đều ra `HONG` kèm đúng lý do; nền xanh thì `GIET`;
  5. thiếu kết quả nền (`None`) và ngoại lệ Future đều kiểm qua `chay_tap_dot_bien` thật (cộng kiểm trực tiếp `ly_do_nen_hong(a, None)` bổ sung), không làm gãy đột biến độc lập;
  6. lỗi dựng cây `dung_cay_tam` giữa chừng (sau `mkdtemp`) dọn sạch thư mục dựng dở, đánh `HONG` đột biến liên quan trong khi đột biến độc lập vẫn `GIET`;
  7. gọi trực tiếp `chay_mot_dot_bien` mặc định (không truyền `nen_o_ngoai`) vẫn chạy nền trước khi sửa và trả `HONG` với thông điệp riêng phân biệt với `t97`.
  Các ca sẵn `t56d`, `t94`–`t94d`, `t95`, `t96`, `t97`, `t98`, `t98b`, `t98c`, `t99`, `t146` đều đạt `rc=0`.

- **A2 · đột biến và biên nhận hai chiều (§10.2.3).** Tám đột biến mới cùng `test_go_kiem_chung_ban_goc` (9 đột biến) đều bị giết 9/9 qua `chay_tap_dot_bien`, KÈM biên nhận dương (baseline T xanh từng ca đích) và biên nhận âm riêng cho từng đột biến qua `chay_con` (`rc=3`, dấu `DO:<ten_ca>:<thong_diep>`, kênh hết hạn rỗng; `test_go_kiem_chung_ban_goc` chết ở `t97`, `test_callee_mac_dinh_bo_nen` chết ở `t1967` với thông điệp khác hẳn):

| đột biến | ca đích phải đỏ |
|---|---|
| `test_go_kiem_chung_ban_goc` (có sẵn, đổi neo) | `t97_harness_khong_cap_giet_khi_khong_co_bang_chung_duong` |
| `test_nen_het_han_van_coi_la_xanh` | `t1967_nen_chay_mot_lan_va_van_chan_giet` |
| `test_nen_thieu_ket_qua_coi_la_xanh` | `t1967_nen_chay_mot_lan_va_van_chan_giet` |
| `test_nen_ngoai_le_coi_la_xanh` | `t1967_nen_chay_mot_lan_va_van_chan_giet` |
| `test_dung_cay_nen_loi_khong_don` | `t1967_nen_chay_mot_lan_va_van_chan_giet` |
| `test_lay_nen_bo_bat_ngoai_le_future` | `t1967_nen_chay_mot_lan_va_van_chan_giet` |
| `test_caller_bo_doi_chieu_nen` | `t1967_nen_chay_mot_lan_va_van_chan_giet` |
| `test_caller_van_lap_nen` | `t1967_nen_chay_mot_lan_va_van_chan_giet` |
| `test_callee_mac_dinh_bo_nen` | `t1967_nen_chay_mot_lan_va_van_chan_giet` |

- **A3a · bảo toàn toàn tệp và hiệu lực đột biến trên T.** Trích `ops/specs/wp1967-nen/so.py` (SHA-256 `5a336afe713c1a246804ec9230111cd3f742448c480c043ec8a152f211420d27`) từ commit đặc tả ra thư mục tạm ngoài cây, chạy `python3 -B <tam>/so.py a3a <kho> <B> <T>` ra `rc=0` và `KET QUA: DAT`. Công cụ kiểm đủ: chỉ một tệp đổi; bảo toàn AST mọi lệnh cấp mô-đun ngoài vùng cho phép và hình dạng `dung_cay_tam`; đối chiếu chữ ký runtime đầy đủ (`co_code`, `co_exceptiontable`, hằng số đệ quy, tên biến, cờ, tham số, dòng đầu, `__defaults__`, `__kwdefaults__` và `__closure__ is None`) của **toàn bộ hàm cấp mô-đun** trong AST nguồn T (gồm mọi ca `CA`, toàn bộ hàm helper ngoài vùng sửa, cả 3 hàm `@contextlib.contextmanager` kiểm code object wrapper, liên kết closure `func is __wrapped__` qua `inspect.getclosurevars` cùng toàn bộ chữ ký hàm bên trong, tám hàm lõi và bắt buộc có mặt hai helper mới `ly_do_nen_hong`, `chay_nen`) với AST nguồn T (và đối chiếu bytecode + bảng ngoại lệ + tham số mặc định với AST nguồn B cho toàn bộ hàm ngoài vùng sửa); mọi ca cũ còn đủ đúng thứ tự và T thêm đúng 1 ca; mọi đột biến cũ khi áp thật lên **T** đều làm đổi tệp và khớp chữ ký sai biệt có neo vị trí — tách rõ hai phạm vi: (i) với vùng ngoài danh sách được sửa, khoá chặt tên hàm/nút AST bao (gồm decorator), **độ lệch dòng tương đối**, dòng sửa nguyên văn giữ thụt lề và ngữ cảnh ±2 dòng; (ii) với hàm được phép sửa có sẵn (`dung_cay_tam`, `chay_mot_dot_bien`, `chay_tap_dot_bien`), khoá tên hàm/nút AST bao, dòng sửa nguyên văn giữ thụt lề và ngữ cảnh dòng liền kề ±1 (không khoá độ lệch dòng tuyệt đối để cho phép dịch chuyển dòng hợp lệ do thêm docstring/vòng bọc); hai ánh xạ dịch chuyển/đổi neo sang `ly_do_nen_hong` được kiểm AST rõ (`test_go_kiem_chung_ban_goc`: `if rc != 0 or het:` → `if False:`, và đột biến bỏ kiểm hết hạn nền của gói 1599: `if rc != 0 or het:` → `if rc != 0:`); 8 đột biến mới phân biệt từng đôi và parse được AST; dòng `KIEM KE:` của T khớp giá trị tính độc lập từ AST của T; bộ tự kiểm phân hạng không đổi. Đã đo đỏ với: `T == B`, bốn đột biến làm yếu helper/loader/runner/`phan_hang` có sẵn (`test_bo_patch_dict_o_helper_fixture`, `test_loader_bo_kiem_khoa_trung`, `test_runner_khong_goi_ca`, và đột biến bỏ kiểm hết hạn ở `phan_hang` của gói 1599), làm yếu `dung_cay_tam`, đổi nhầm neo sang vị trí cùng văn bản khác vị trí (`@ca_tu_kiem` từ `t96` sang `t97`, xóa `return 2` khác trong `main`, xóa `os.unlink(kenh)` ở vị trí khác), thay `phan_hang` lúc nạp runtime, truyền trực tiếp biến thể runner, biến thể đổi tham số mặc định `test_callee_mac_dinh_bo_nen`, biến thể đổi helper `test_bo_patch_dict_o_helper_fixture` bản gốc B thiếu helper mới và wrapper `@contextlib.contextmanager` tách liên kết closure `func` khỏi `__wrapped__` vào `kiem_rang_buoc_runtime`, đổi sai điều kiện ánh xạ dịch chuyển/đổi neo, thêm helper ngoài danh sách, rút rỗng ca cũ.

- **A4 · phạm vi và tiền đề nền.** `git diff --name-only B T` ra đúng một dòng `ops/ci_duong_nhanh_test.py`; `git diff --check B T` rc 0; `ruff check --no-cache --select F ops/ci_duong_nhanh_test.py` rc 0; kích thước trong trần của `docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md`; chạy `python3 -B <tam>/do_cay.py` (SHA-256 `4c4904d06e13ec5a3466d7c907c12f90051969cc232a3440180bb89ac6632da9`) trên nền B thực ra `rc=0` và `KET QUA: DAT`.

Sau approve, trước push, trên đúng T:

- **A3b · trọn bộ một lượt T qua trình chạy ghim băm.** Trên bản sao sạch đứng đúng `HEAD == T`: chạy `python3 -B <tam>/so.py a3b <kho> <B> <T> --ra-log <tệp_ngoài_kho>` ra `rc=0` và `KET QUA: DAT`. Lệnh con `a3b` không nhận log ngoài, từ chối `--ra-log` rỗng hoặc nằm trong kho (`rc=2`), tự chạy lại `a3a`, tự xác minh `HEAD == T`, `HEAD^{tree} == tree(T)` và `git status --porcelain` rỗng cả trước và sau chạy (không qua pipe), tự chạy `python3 -B ops/ci_duong_nhanh_test.py` ở chế độ đầy đủ (gỡ `CI_DUONG_NHANH_CHE_DO`, `CI_DUONG_NHANH_CAY`), đòi `rc=0` cùng đúng 1 dòng khớp đầy đủ cho từng họ tổng kết (`CA:`, `DOT BIEN:`, `KIEM KE:`, `TU KIEM PHAN HANG:`, `TONG:`) — trong đó dòng `KIEM KE:` được đối chiếu từng ký tự với giá trị tính độc lập từ AST của T ở A3a (đủ tên từng nhóm ca, số ca từng nhóm, tổng ca, từng tệp đột biến và tổng đột biến), 0 dòng lỗi/bỏ qua — và xuất log + biên nhận JSON `<ra-log>.receipt.json` (`head`, `tree`, `command`, `rc`, `elapsed_s`, `log_sha256`, `dong_kiem_ke`). Đã đo đỏ bộ đọc log với các phản chứng sai số/sai nhóm (`test_dong_kiem_ke_lech_so`, `test_dong_kiem_ke_bo_dot_bien_mot_tep`, `test_main_in_kiem_ke_bi_doi`), thiếu/trùng/thêm dòng `KIEM KE:`, log rỗng và `rc != 0`. Không chạy trọn bộ trên B; ca nào đỏ mới chạy riêng ca ấy trên B. Ghi số giây của T, không khẳng định phần trăm nhanh hơn.
- `scripts/tl.py --selftest` N/N một lượt trên đúng T theo bất biến (a) ở PROTOCOL §12.

Sau push:

- **A5 · cổng PR, provenance, Windows và đột biến đủ.**
  - **CI Ubuntu (K2 qua `packet_loop.py kiem-merge`):** đủ năm context bắt buộc theo nguồn canonical `.claude/dev/packet_loop.py` (`CHECK_BAT_BUOC`: `gate (ubuntu-latest)`, `gate-cong-cu-gop (ubuntu-latest)`, `gate-ops (ubuntu-latest)`, `gate-packet-loop (ubuntu-latest)`, `gate-registry (ubuntu-latest)`) đều `success` trên đúng head T.
  - **Closure `required_checks` bổ sung của lease (đối chiếu độc lập ngoài `kiem-merge`, theo quy tắc chọn bằng chứng mới nhất I7):** do `packet_loop.py kiem-merge` hiện chỉ truyền `CHECK_BAT_BUOC` mà chưa đọc phần `required_checks` bổ sung trong lease (như job `kiem-lease-pr` của `.github/workflows/lease-pr.yml`), phiên phải đọc lại trực tiếp qua GitHub API/CLI (`gh api` / `gh run view`) mọi cặp `[workflow, job]` bổ sung thuộc closure của lease và áp **đúng quy tắc chọn bằng chứng I7 của `_kiem_ci` trong `.claude/dev/packet_loop.py` (dòng 3097–3142)**: với mỗi cặp bổ sung trên exact head SHA T, bắt buộc chọn **run mới nhất**, **attempt mới nhất của run đó**, **job mới nhất**, **app**, **suite** và **check-run mới nhất**, đối chiếu đủ workflow path, job name, check-run ID, exact head SHA T, run ID và run attempt với kết luận `success`. Không được dùng run hoặc attempt xanh cũ khi đã có rerun mới hơn chưa xanh (cùng quy tắc với `r834_rerun_dang_chay`, `r834_jobs_attempt_moi_hon`, `r834_check_vang`, `r834_check_app_khac` trong `packet_loop_test.py`), không ghép bằng chứng từ nhiều attempt thành một lần đạt (xử lý rerun riêng một số job theo PROTOCOL §10.2.3). Thiếu dữ liệu để xác định lần mới nhất, thiếu bất kỳ cặp bổ sung nào trong closure, hoặc trạng thái khác `success` (kể cả `skipped`, `pending`, hay chạy trên SHA khác) ⇒ **A5 ĐỎ**.
  - **Bốn mốc provenance (PROTOCOL §10.2.2):** tách và dẫn nguồn đủ `Run` (repo, run ID, attempt, event, run head SHA), `Checkout` (SHA thực chạy, parents, tree từ checkout/log/artifact), `Workflow definition` (repo/path, exact commit OID, blob OID, SHA-256), và `Gate output` (job/check-run/context, runner/OS/runtime, command/rc, dấu dương, artifact ID/hash).
  - **Windows local (ADR-0060 M3 / K6):** `required` theo M3 bước 2 (đặc tả khai `windows: required` và diff thêm dòng chứa `encoding=` trong tệp `.py`). Phải có cặp B và T trên cùng máy Windows chủ kho, dựng trong cùng một lệnh, cùng lệnh chạy, danh sách test ID và kết quả theo M3. Lưu ý chỉ `.github/workflows/ci.yml` (job `gate-ops`, điều kiện `runner.os == 'Linux'`) thực thi `ops/ci_duong_nhanh_test.py`; còn `.claude/dev/chay-cong-windows.ps1` (dòng 684) khai rõ `KHÔNG CHẠY` cho `ci-duong-nhanh selftest` (không dùng kết quả script Windows làm bằng chứng đã chạy bộ test đường nhanh). Windows local đo bộ cổng Windows bắt buộc của M3 và **không** thay thế Windows CI hay provenance Linux.
  - **Windows CI:** nếu có chạy trên PR/dispatch thì tách riêng kết quả và provenance, không gộp vào Windows local hay `gate-ops (ubuntu-latest)`.
  - **Full mutant audit (ADR-0060 M9 / K7):** bắt buộc vì diff chạm `ops/**/*.py`; cần một run `ci-dot-bien-du.yml` `success` trên đúng head T với mọi job `success`.
  - **Quyền miễn của chủ kho:** mọi miễn mốc cổng tuân đúng ADR-0060 *Quyền miễn của chủ kho* (`mien_cong:`, `windows: <head> mien`, `full_mutant_audit: <head> mien`, `mien_gate_output:`), ghi `owner_waived`/`MIỄN`, không bao giờ ghi `passed`.

## Kích thước

Đo trên bản thử đối với nền `8aec4bc87e43cac11123010365650a0eeca369c4` (cùng blob `ops/ci_duong_nhanh_test.py` `c68f776bbd17ed6e176af517eeac668e2701fcf0` như `00bc3514`) bằng `git diff --numstat`: **1 tệp, +192/-24**, nằm trong trần `sensitive` quy định tại `docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md`.

## luat_dung và pham_vi_e

- Điểm dừng sẵn có: PROTOCOL §3.2.1, §4, §8, §10.2, §12; ADR-0053; ADR-0055; ADR-0060 M1–M12; ADR-0067; ADR-0068; `docs/adr/0069-dung-som-vong-va.md`.
- **Ưu tiên `docs/adr/0069-dung-som-vong-va.md` Q2–Q4 (không chép ngưỡng, tách rõ hai lối ra):** trên mọi trục trần của Q2 và mọi điều kiện dừng cứng của Q4, **không dùng `nang_tran` và không hỏi E2 để xin thêm trần**.
  - **Khi chạm trần ở Q2:** riêng trục revision đặc tả đã qua review, phiên tự chọn đường **thu hẹp theo Q3 mục 1** (bỏ ít nhất một mục `muc_tieu`, không thêm mục nào; phần bỏ ra thành packet kế nhiệm) hoặc **tách theo Q3 mục 2**; trên các trục trần còn lại của Q2 (vòng review mã, lời gọi Codex review mã, lời gọi Codex review đặc tả mỗi revision), **bắt buộc tách theo Q3 mục 2**.
  - **Khi gặp dừng cứng ở Q4** (điều kiện lớp lặp hoặc điều kiện hội tụ theo Q4, độc lập với trần còn lại): **bắt buộc tách theo Q3 mục 2** — không dùng đường thu hẹp Q3 mục 1, không ghi sổ để đi tiếp.
  - Mọi quyết định thu hẹp hay tách theo Q3 đều ghi mục sổ `uy_quyen_quyet_dinh.v1` theo `ADR-0067`.
- **Phân biệt mã E2 và E5 khi xin miễn cổng (dẫn chiếu `docs/PROTOCOL_DA_PHIEN.md` §10.2.3, dòng 1169–1175 và 1213–1222):**
  | Trạng thái cổng / check | Đường xử lý | Mã thẩm quyền | Điều kiện giữ nguyên |
  |---|---|---|---|
  | `not_run`, `not_measured`, `skipped` | Đường E §10.2.3 (`windows: <head> mien`, `full_mutant_audit: <head> mien`, `mien_gate_output:` theo ADR-0060) | **E2** | Ghi `owner_waived`/`MIỄN`, không ghi `passed`; neo đúng exact SHA |
  | Required check đã **`failed`** | Dòng `mien_cong:` có `K2` của chủ kho theo ADR-0060 *Quyền miễn của chủ kho* và §10.2.3 dòng 1220–1221 | **E5** | Giữ nguyên kết quả gốc `failed`, yêu cầu miễn đúng cổng, đúng exact SHA |
- **Phạm vi E2 hợp lệ khác (ADR-0067):** thiếu tài nguyên hoặc quyền mà luật hiện hành cho phép (máy Windows offline quá hạn, thiếu quota/credential Codex, thiếu quyền mở Issue kế nhiệm, hoặc cần lượt đo vượt allowance §10.2.3); **không** dùng E2 để xin miễn required check đã `failed` hay xin nâng trần Q2.
- **`pham_vi_e`:** không chạm E4. Coi là chạm **E5** (thay đổi cơ chế tự kiểm của check bắt buộc `gate-ops`; không rõ coi là chạm theo ADR-0067). Vì E5, các mốc sau cần chủ kho (mang mã E5): duyệt băm đặc tả (kèm chấp nhận đánh đổi ca chập chờn ở trên), cấp lease, audit, xin miễn required check đã `failed` bằng `mien_cong:` có `K2`, và duyệt merge neo SHA theo ADR-0060 M7.
- Hoàn tác: revert một commit một tệp.

## hinh_dang_ke_thua

Packet kế nhiệm `wp1967-nen` tách từ `wp1967` theo `docs/adr/0069-dung-som-vong-va.md` Q3 mục 2 (mục sổ `xet_lai_cach_lam` [`#issuecomment-8135284266`](https://github.com/ducthangho/tra-luat/issues/1967#issuecomment-8135284266) và mục sổ tách `khac` [`#issuecomment-8135284665`](https://github.com/ducthangho/tra-luat/issues/1967#issuecomment-8135284665)). Trong `wp1967`, bốn lớp đã có từ hai lần xuất hiện trở lên qua các lượt `dac_ta` 2–4 (`dac_ta-2.json`, `dac_ta-3.json` và run `3d649899336c48179598335412fbd46a` lượt 4) được kế thừa vào `wp1967-nen` theo ngoại lệ Q3 (mỗi lớp mang sẵn đúng 2 lần xuất hiện nền; mọi lần xuất hiện mới trong `wp1967-nen` đều đòi mục sổ `xet_lai_cach_lam` và tuân ngưỡng dừng cứng của Q4):

- `so-khong-bao-toan-hieu-luc` (3 lần ở `wp1967`, mở lại ở lượt 1 `wp1967-nen` — đã có mục sổ `xet_lai_cach_lam` [`#issuecomment-8136128101`](https://github.com/ducthangho/tra-luat/issues/1967#issuecomment-8136128101) neo `loai=dac_ta luot=1`; mở lại ở lượt 2 r1 `42f1f183` — đã có mục sổ `xet_lai_cach_lam` [`#issuecomment-8136411308`](https://github.com/ducthangho/tra-luat/issues/1967#issuecomment-8136411308) neo `loai=dac_ta luot=2`; r2 bổ sung kiểm liên kết closure `func is __wrapped__` cho cả 3 wrapper `@contextlib.contextmanager`)
- `a5-thieu-context-va-provenance` (3 lần ở `wp1967`, tái mở F12 ở lượt 2 `wp1967-nen` r1 — đã có mục sổ `xet_lai_cach_lam` [`#issuecomment-8136411308`](https://github.com/ducthangho/tra-luat/issues/1967#issuecomment-8136411308) neo `loai=dac_ta luot=2`; r2 đã sửa rõ `ci.yml` chạy trên Linux còn `chay-cong-windows.ps1` khai `KHÔNG CHẠY`)
- `log-a3b-khong-neo-lan-chay` (2 lần ở `wp1967`, đã đóng ở lượt 4; giữ nguyên cơ chế kiểm kê AST độc lập)
- `e2-trai-tran-dung-som` (2 lần ở `wp1967`, đã đóng ở lượt 4; giữ nguyên ranh giới Q2–Q4 và E2/E5)

## chua_do_duoc

- Trọn bộ `ops/ci_duong_nhanh_test.py`, `do_nen.py` và `do_cay.py` toàn tập 140 ca đích trên nền `8aec4bc87e43cac11123010365650a0eeca369c4` (ở bước soạn r2 mới đo mẫu 6 ca `do_cay.py` gồm `t146`, 14 ca tự kiểm nhắm đích và 9 đột biến A2).
- Số phút tiết kiệm thực tế trên runner GitHub sau merge (tốc độ runner dao động nên một lượt không kết luận được).
- Đường Windows (M3) và full mutant audit (`ci-dot-bien-du.yml`, M9) trên ứng viên T tương lai.
- Mọi tiêu chí A1–A5 trên ứng viên T thực sau khi cấp lease.

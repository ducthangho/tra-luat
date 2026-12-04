Review độc lập wp1553 r3 g1, vòng 2, trên **7991e8301d847dd0c472f154c8ef1af3988244f4**, tree **aba3039d0f299504cd2ced6fea7e982f5ee7b3ea**. SPEC SHA-256: `2e83c11bfabe33880f750d3efa80cacda949868ce226000198a13461c09c3852`. Chuỗi cha khớp, diff đúng bốn tệp, **+550/−92**, đúng trần lease. Không sửa `repo/`, không gọi mạng, không commit/push. Script, bản sao và log nằm trong `work/`.

Có **1 finding P2, W04**, thuộc lớp cũ **`module-a-ket-luan-phu-thuoc-nen`**. Không có P0/P1/P3 mới. W02 và W03 của lượt 1 đã vá thật; W01 chỉ vá một phần.

**W04 — `_ten` bỏ readback chưa xác minh trước phép đếm duy nhất, làm từ chối thành cho miễn.** Vị trí: `ops/gate_output_doi_chieu.py:138–140,320–323`. Dùng đúng dữ liệu của ca `w06`: có hai readback hợp lệ về tên, nên phải trả `["readback"]`. Khi readback thứ hai có một hardlink `mirror` trong cùng thư mục, `_ten` loại cả nó và `mirror`, để lại đúng một readback; ứng viên trả `[]` ở cả `kiem_mien` và `kiem_ho_so`. Base và lượt 1 đều vẫn từ chối. Không có race trong phép đo hardlink thật này.

Cùng kết quả sai xảy ra khi `lstat` của readback thứ hai ném `PermissionError`, trả `st_ino=0`, hoặc tên ấy tham gia cặp bí danh của seam hiện hữu. Phép đo dùng `_bi_danh` của chính bộ test còn xác nhận: thêm tên phụ đuôi dấu chấm hoặc khoảng trắng, bản cũ từ chối cả native lẫn seam; H từ chối native nhưng **cho miễn dưới seam**. Đây là biểu hiện mới của lớp W01, không tách slug để làm đẹp tỷ lệ.

Bằng chứng chạy được:

- `python3 -B work/probe_readback.py` — rc 0; [log](logs/probe_readback.log). Ca `w06` hiện hữu, chỉ thêm hardlink khi tạo readback thứ hai: base `DAT`, prior `DAT`, H `TinHieuChotCa: hai readback (nullcontext)`.
- `python3 -B work/probe_alias_cardinality.py` — rc 0; [log](logs/probe_alias_cardinality.log). Cả ba cặp bí danh hiện hữu: base/prior `native=[readback], seam=[readback]`; H `native=[readback], seam=[]`.

Hướng sửa: giữ danh mục thô cùng trạng thái xác minh; không coi tên chưa đo được là vắng trước phép đếm “đúng một readback”. Từ chối khi còn tên khớp mẫu mơ hồ/không xác minh được, rồi mới đếm. Thêm biến thể w06 cho trường hợp hỗn hợp một readback còn lại và một readback bị lọc; đo API/CLI độc lập và giữ các chốt W01 hiện có. Không đơn giản bỏ chốt định danh.

**L8: `can_chu_kho`.** Đây là thay đổi hợp đồng so mục 3.3.2: từ tập tên nguyên văn thành tập được lọc theo định danh. Nó từ chối cả tên tốt trong cặp bí danh, hardlink cùng thư mục và tên không có inode. Hardlink không nằm trong ngoại lệ mục 11; mục 14 không cho phép tự thêm chính sách ấy. Phép đo trên fixture dương: base/prior vẫn `passed` sau khi thêm hardlink thông thường; H thành `not_measured/OSError` ([log](logs/probe_cases.log)). Cần chốt phương án qua thẩm quyền thiết kế/E5; việc đặc tả r3 đã được duyệt không tự duyệt thay đổi này. W04 cũng bác lời khai “mọi hệ quả chỉ theo chiều fail-closed”.

TOCTOU chưa đóng: `_ten` bỏ định danh sau kiểm, `_tep_trong` trả `Path`, rồi các consumer mở lại bằng tên; không giữ descriptor hoặc đối chiếu `fstat`. `os.walk → _ten → _loai → read_bytes` cũng không nguyên tử. Đây là giới hạn có trước xác định từ mã; không dựng nội dung tấn công và không ghi thêm finding hồi quy vì chưa có phép đo chứng minh bản vá tạo ra nó. Các lỗi thông thường ở chốt walk được `kiem_tep` chuyển thành `not_measured`; riêng việc mất thông tin ở nhánh miễn là W04.

Chi phí trên 182 hồ sơ: R3 base **13,216 s**, H **13,504 s**, output giống từng byte. Consumer trên cùng dữ liệu, chỉ thay bytes module nạp ở vế base: **9,444 → 10,069 s**, cả hai rc 0. Chưa thấy chậm bất thường; máy có các test khác chạy đồng thời, chưa đo Windows hay thư mục rất lớn. Một thử nghiệm `--root work/base` dùng cây hỗ trợ symlink làm L1 đỏ do đường nguồn ra ngoài gốc đã được loại khỏi so sánh; log giữ nguyên, không coi đó là hồi quy.

| Lớp lượt 1 | Nhãn lượt 2 | Bằng chứng chính |
|---|---|---|
| `module-a-ket-luan-phu-thuoc-nen` | `VA_MOT_PHAN` | w13–w22 và mutant riêng đạt, nhưng W04 tái hiện |
| `ca-mo-hinh-thay-do-ban-dia` | `DA_VA_THAT` | w20 dùng tên thường; hai mutant chết ở đúng `DO:w20`, lần 1 và lần 2 |
| `ca-duong-vao-khong-doc-lap` | `DA_VA_THAT` | w09 CLI, w08 API, w21 CLI alias có ID và lượt mutant độc lập |
| `archive-loc-mat-du-lieu-kiem` | `KHONG_DO_DUOC` | Không thấy tái mở trên Linux: D2b 20/20, 79/79 mutant; chưa tự đo P312 chưa vá/Windows thật để khẳng định đóng toàn bộ |
| `seam-khong-co-rang` | `DA_VA_THAT` | w02/w03/w05/w07/w09 đỏ đúng tín hiệu trên base; w13–w19/w21 đỏ trên prior, xanh trên H |
| `ca-windows-bo-qua-im-lang` | `KHONG_DO_DUOC` | `CHI_POSIX` rỗng, ca symlink chạy Linux; Windows chỉ có bản chép lời khai, thiếu phép phục hồi skip riêng |

U = ba lớp còn mở ở lượt 1; F = W02/W03, **2/3 = 66,67%**. Không có lớp mới hay lớp tái mở đã chứng minh; W04 là biểu hiện mới trong lớp đang mở. Hai nhãn `KHONG_DO_DUOC` không được diễn giải thành tái mở hoặc đã đóng trên mọi nền. Chưa có hai chuyển tiếp liên tiếp dưới 50%.

| Phép đo độc lập | Kết quả |
|---|---|
| Module | rc 0; CA 75/75; DOT BIEN 203/203; TU KIEM PHAN HANG DAT; TONG DAT |
| Consumer test | rc 0; CA 40/40; DOT BIEN 145/145; TU KIEM PHAN HANG DAT; TONG DAT |
| `land_evidence_nguon --root .` | rc 0; 157 đạt + 25 miễn = 182; 0 vi phạm; 0 không đo được; TỔNG ĐẠT |
| `cong_d2b_*` | rc 0; 20/20 ca, có ID; 79/79 đột biến giết đúng ca và đối chứng |
| Đột biến module `w_` | rc 0; 45/45, từng dòng assertion ở `logs/module_mutants.log` |
| R3 | Base/H cùng rc 1 do hồ sơ đỏ có sẵn; 182 hồ sơ, 302 dòng mỗi bên, giống từng byte |
| `git diff --check` | rc 0, stdout rỗng |
| Ruff F | Base/H đều 0/0/3/13 trên bốn tệp; delta 0 |
| `r1187_spec_packet_type` | Base/H đều rc 1; `TIN_DUNG_GIA`, `CliSapDo`, 0/1; không hồi quy, không tự miễn bước 4 |

Bộ quét ghim đã hoàn tất trong phạm vi bốn hàm đổi: AST base 56 GIET; lượt 1 75 GIET/1 SONG; H 88 GIET/1 SONG. Đột biến SONG chung chỉ đổi `is not None` thành `!= None` với kết quả `Path | None`, tương đương trong miền của hàm; chi tiết ở `scan_comparison.json`. Cộng kho ghim 8/6/6 đột biến base/lượt 1/H, cả 20 lượt GIET. Không có cặp đối ứng GIET chuyển sang hạng khác trong phạm vi đo; neo mất được ghi ledger, không tính thành GIET. Tập con này không thay toàn bộ bước 7 hay M9.

**M3 Windows và M9 `full_mutant_audit`: đều `required`.** Lời khai Windows khớp các nhánh mã và probe inode đã mô tả, nhưng chỉ là bản chép tay; chưa có base Windows đủ tập/ID cùng lệnh theo M3(a), Windows CI hay M9 đúng head. Vế nền Windows do điều phối đo riêng. Máy review chỉ có Python 3.12.3 đã vá và 3.13.18 đã vá; không có P312 chưa vá, không tải mạng. Không dùng mô hình Linux thay Windows thật.

CHƯA ĐỦ ĐIỀU KIỆN MERGE: còn W04 P2; L8 cần chốt thiết kế; M3/Windows CI và M9 chưa đủ bằng chứng; bước 4 đỏ sẵn chưa có quyết định xử lý. Packet đang đúng trần 550 dòng thêm; nếu sửa cần tăng số dòng thì executor phải đi E2, không dùng trần làm lý do bỏ finding.

Validator: `python3 kiem_verdict_lop.py work/VERDICT.json --vong 2` — HOP_LE; stdout ở `kiem_verdict.txt`. Kiểm cuối HEAD/tree không đổi, source bytes không đổi, status sạch.

KET_LUAN: changes_requested

# Review đặc tả lượt 3 · kiem-dong-wp-spec-ref-7 · #1985

**changes_requested** · 0 P0, 0 P1, 2 P2, 0 P3. F04 đã đóng. F05 đưa `acceptance-observation` đến lần tính 5. **Dừng cứng và tách packet** theo ADR-0069 Q4.3 và Q3.2. Không review tiếp hay merge packet này.

## Đối tượng và phạm vi

Review sensitive trước thi công, ADR-0060 M1–M3, ADR-0068 Q1 và ADR-0069. Đã kiểm SHA-256 PROMPT.md trước khi đọc. HEAD tách tại `b80030d06b5a70209efcda9ed8d52249bc923527`. Đã kiểm trước khi đọc `ops/specs/kiem-dong-wp-spec-ref-7-r3.md`, blob `5cdd14aba0d9a0010c4e23c5f97fed4c624c42f9`, SHA-256 `9067262c311c8eaac49a3e1c1cb312c8cd31bb6ac9111a2f203b2b8285118c4a`. Dòng đặc tả theo r3, dòng mã theo 49300f3. Thử độc lập trên Linux Python 3.13.18 trong scratch. Không sửa clone, không gọi mạng ngoài hay ghi sổ.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu VERDICT lượt 2 và dac_ta-2.json, cùng lịch sử lượt 1.

| ID | class_slug | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| F04 | acceptance-observation | ĐÃ VÁ THẬT | Một OSError(24) dưới bộ ghi ở từng N2, I, G và CLI con N1 đều ra TIN_DUNG_GIA. Gỡ điều kiện đếm bằng HT-D12 trả GIET cho cả ba phép chép và cả năm hàng HT. Bỏ tiêm đạt 29/29. F05 xảy ra khi đọc tệp sau D4, độc lập với khởi chạy Git. |

Cài Q9 trước ánh xạ, Q10 tại chỗ và Q12 bọc run, Popen.__init__, communicate, wait trong cha và qua sitecustomize ở con, phục hồi trong finally. Với phép chép, thay Popen._execute_child đúng một lần khi ngăn xếp có _git_do và argv khớp lệnh. N1 thay trong con. Mỗi lỗi nổi qua __init__ và run ghi hai dòng. Tiêm HT ngay trong run ghi đúng một dòng mỗi hàng.

| Ca | Lệnh | Khi tiêm trên bản thử | Chép trên D12 |
|---|---|---|---|
| N2 | check-ref-format | TIN_DUNG_GIA, nhan rc −1 | GIET |
| I | ls-tree | TIN_DUNG_GIA, loai_khong_xd rc −1 | GIET |
| G | check-ref-format | TIN_DUNG_GIA, d1_dat 12/1 | GIET |
| n1_dung | check-ref-format | TIN_DUNG_GIA, rc 12 thay 0 | GIET qua ht_spawn_n1 |

HT 24 hàng đạt khi chạy sạch. Cả ba bản sao đều đỏ bằng ChotSr1985 của sr1985_cham_ha_tang. Tập hàng đỏ thực đo dưới đây có giao rỗng với cột cấm.

| Bản sao | Hàng đỏ, bỏ ht_spawn_ | Quan sát |
|---|---|---|
| D12 | n2, i, g, n1, het_gio | GIET trên N2, I, G, n1_dung, N2 |
| D13 | n1 | 0 dòng, SONG |
| D14 | het_gio | 0 dòng, GIET |

I đạt 15 hàng. ref_am, loai_am, ls_am, blob_am_khop đều trả KĐĐ −1 đúng lệnh, băm 0, tiêm 1. X08 GIET ở d1_hong 12/1 thay 12/0. Y15, Y16, Y17 đều TIN_DUNG_GIA lần lượt vì rc 2, rc 1, RuntimeError. A01 GIET ở vang_khoa với KeyError, A02 GIET ở b3_null. D10 sạch GIET đúng vì dòng D4 thêm.

## Finding

| ID | class_slug | Mức | Vị trí | Phản chứng và hướng xử lý cho packet kế nhiệm |
|---|---|---|---|---|
| F05 | acceptance-observation | P2 | Q12 232–268, N1 370–372, DB 645, N3 699–707 | Đường 12 là lỗi đọc comment miễn trong CLI đã chạy. Ba ca GIET với 0 dòng ghi trên sản phẩm nguyên vẹn. Phân biệt lỗi đọc đầu vào với kết luận cổng trước khi chấm mọi ca N1. Kiểm bằng ba ca này và D10 sạch. |
| F06 | review-scope-invariant | P2 | Q7 190–203, Q8 207–212, Q12 232–241, Q11(c) 278, N3 701–707 | Q7.3 và câu loại trừ cùng dừng ở Q11. Bỏ bọc communicate vẫn qua HT và G. Đưa Q12 vào cả hai danh sách và ghi rõ điều kiện 0 dòng bổ sung cho Q8 tại N3. |

### F05 · Phản chứng chạy được

Trong scratch, chạy `source ./env && python3 probe.py` sau khi dựng bản thử. Để tái hiện riêng, nối đoạn sau vào cuối sitecustomize.py của Q12 trước khi chạy CLI, giữ nguyên bộ ghi. Chạy riêng từng ID sr1985_n1_mien_kep, sr1985_n1_mien_sai_neo, sr1985_n1_mien_sai_tac_gia qua chay_suite. Mỗi con tự gỡ điểm tiêm khi trúng.

```python
import sys
from pathlib import Path
rb = Path.read_bytes
def read(p):
    if p.name == "cmt.json" and sys._getframe(1).f_code.co_name == "_doc_json":
        Path.read_bytes = rb
        raise OSError(5, "EIO")
    return rb(p)
Path.read_bytes = read
```

Fixture đã ghi thành công. packet_loop.py gọi _doc_mien_cong sau D4, qua _dong_chu_kho (3477) đến _doc_json (2991) với RC_GATE = 12 (90). OSError thành stderr `KHÔNG ĐO ĐƯỢC: …/cmt.json: OSError: [Errno 5] EIO` và rc 12. packet_loop_test.py 21548–21556 chấp nhận miền rc, ném đúng ChotSr1985 vì mien_kep đòi 0 hoặc hai hàng kia thiếu kết luận cuối. Cả ba GIET, không có lỗi subprocess. Trên D10 cũng GIET chỉ vì rc 12, trước phép so dòng D4. N3 loại lỗi hạ tầng nên đây là tín dụng giả ngay tại hàng DB có tên.

Đã rà các đường 1–11 theo nơi phát sinh và nơi chuyển lỗi. Dựng và nạp có CliSapDo, hàng nhận có Q9, hàng từ chối và Git thật có bộ ghi, BoQua và sai loại/tên/cause có Q10/Q8, OID có _sr_oid40. Đường 8 chỉ bắt lỗi chạy CLI hay rc lạ. Đọc bb.yaml và ls.yaml hỏng đi RC_ARG, lỗi đo D2b đi RC_STATE, riêng comment đi RC_GATE. Cả ba hàng có comment đều trúng. Nên ghi nhận lỗi I/O ở đầu vào CLI xuyên suốt lượt đo, không loại mọi rc 12 hoặc mọi thông báo KĐĐ vì có hàng mong đợi chính kết quả đó.

### F06 · Phạm vi review

Trên bản sao trong bộ nhớ, bỏ riêng tên `"communicate",` khỏi danh sách bọc Popen. Đặt hàm dò ở communicate trước khi chạy G. Khi check-ref-format gọi nó, phép so danh tính với chính hàm dò trả [True], chứng minh không có lớp bọc Q12. Chạy HT và G riêng đều trả None (scratch/scope.py). Q11(c) vẫn cho phép hunk bộ ghi, không kiểm đủ từng hàm. Q7.1–2 kiểm bảng và đối chứng, Q7.4–5 kiểm bằng chứng và phạm vi sửa. Không có căn cứ trực tiếp trong Q7.3 để chấm riêng vi phạm cấu trúc này. Câu của Q12 về đường GIET mới cũng không bao phủ thiếu lớp bọc khi chưa có GIET sai. Đây là cùng gốc với F02 lượt 1, tái xuất khi thêm Q12. Q9–Q11 vẫn nằm đủ ở cả hai vị trí.

## Bảng lớp

| class_slug | finding_ids | trạng thái | mức cao nhất còn mở | lần tính | cách kiểm đóng |
|---|---|---|---|---|---|
| acceptance-observation | [F05] | mo | P2 | 2 kế thừa + F03 + F04 + F05 = 5 | Bảo toàn F04, EIO cả ba hàng mất tín dụng, D10 sạch vẫn GIET đúng dòng |
| review-scope-invariant | [F06] | mo | P2 | 0 kế thừa + F02 + F06 = 2 | Cả hai danh sách bao phủ Q12, bản bỏ communicate bị chấm được |

Hội tụ theo lớp lượt 1→2 là 2/3, lượt 2→3 là 0/1. F04 đóng nhưng lớp vẫn mở. Kiểm mục 5b qua lịch sử -6 ở 58ee368 và 125de79. Các lượt đặc tả có F01, F02, rỗng, lượt mã có F01 và F02 tính một lần. Tổng 2+1+1+0+1=5, chuyển 2. Bốn lớp spec-ref-acceptance-coverage, baseline-population-evidence, windows-m3-evidence, spec-ref-source-semantics giữ 2. Mục 5b đúng đến hết lượt 2. Theo Q3–Q4, chuyển cả sáu lớp đủ ngưỡng sang packet kế nhiệm, mỗi lớp tính 2. Phiên điều phối ghi quyết định tách loại khac, không dùng mục sổ xét lại để tiếp tục -7. Không áp ngoại lệ thu hẹp revision 4 khi đã dừng cứng.

## Kiểm phần còn lại

- Diff -U0 efcbd0b → b80030d có 13 khối. Ngoài revision, tiêu đề, ngắt dòng 31–32 và cập nhật lịch sử 5b, các sửa nằm ở khai báo thay đổi, số đo, Q12, Q11(c), HT và số đối chứng N3, N6. Không thấy sửa hành vi sản phẩm ngoài khai báo. N6 thêm số ID và hiệu hai chiều, vẫn so bằng nhau các tập cũ. Cụm “tám hàng HT mới” dòng 741 và mục 7 còn theo r2, dùng tổng hiện hành 11+8+5 ở 524–525.
- Script bản sao -7 dòng 843 băm 93116366…ff96d. Cả hai chế độ trên r3 rc 0, N2 76+4, I 12+3, N1 18+7, DB 155 ID riêng, lệch 0. Tự kiểm đạt 38 bản làm méo. HT đo riêng.
- Băm -4 r2, -6 r3 và verdict mã -6 khớp nguồn. Bundle 5e49b046…1204be930 verify đạt. Cherry-pick 00e522e..49300f3 lên cc8e782 trong scratch với ký commit tắt cục bộ sau lỗi dịch vụ ký. Patch-id stable lần lượt b9a210db, fabd5efd, f190aef4, 70ff39e6, gộp 6671605153a7ef568a726b0937b1965643779461 đúng Q11.
- Bản thử ban đầu +481. Gộp dòng và lưu mã sitecustomize dưới dạng chuỗi một dòng, đo lại +44/−2 và +406/−8, **+450/450**, diff --check sạch. Khác số dòng xóa và cách gộp của tác giả, riêng dòng chuỗi dài 685 ký tự ASCII. Đã chạy lại 29/29, F04, HT-D12–14 và EIO trên bản gộp. Đây là phép thử khả thi về số dòng, chưa chứng minh chất lượng mã thi công. Ruff 0.16.9 sẵn có khác 0.17.8, --select F cùng đa tập 16 thông báo trên nền và thử, F811 lock_fd tại 13179, 13655, 13802.
- Dòng 161, 289–294 và 885 nói **vượt** 450 mới dừng trước review. Đúng 450 với hai tệp vẫn trong ADR-0053. Vượt thì thiết kế lại hoặc cần chủ kho nâng trần kích thước E2 với khối đủ bốn trường trong đặc tả và lease. ADR-0069 Q3 chỉ thay đường nâng trên bốn trục Q2. Không dùng E2 kích thước để vượt dừng cứng.
- Rà khai báo, danh tính P0 và lease từng lượt, Q1–Q5, Q6 lịch sử, Q11, write set, N1–N7, phạm vi E và luật dừng. Không thấy thêm lớp mở. P0 vẫn đòi bằng chứng họ phục vụ độc lập cờ CLI. N3 tách 147 hành vi, 3 đối chứng chấm, 5 trung tính khỏi M9.
- **Windows M3** bước 1 không thuộc làn lưu trữ M8. Bước 2 khớp windows required và write set .claude/dev/**. Dừng tại bước 2, **required**. Áp M3(a)–(c), M4 và mọi ca mới khi có ứng viên.
- Chưa chạy Windows, agy P0 thực, CI, toàn suite hai nền hoặc toàn bộ 150 biến thể review mã. Chưa xác minh comment ngoài mạng hay nền sau #1992. Không coi các phép thử này là biên nhận thi công.

KET_LUAN: changes_requested

# Review đặc tả lượt 2 · kiem-dong-wp-spec-ref-7 r2 · #1985

**changes_requested** · 0 P0, 0 P1, 1 P2, 0 P3. Ba finding r1 đã được sửa. F04 cho thấy một lỗi khởi chạy Git vẫn được tính là giết đột biến trên cả bốn nhóm ca hành vi.

## Đối tượng và phạm vi

Review sensitive, ADR-0060 M1–M3, ADR-0068 Q1 và ADR-0069 Q3–Q5. Đã kiểm SHA-256 PROMPT.md trước khi đọc. HEAD tách rời `efcbd0bf227f67802169b36c4ac2746265fec65f`. Trước khi đọc `ops/specs/kiem-dong-wp-spec-ref-7-r2.md` đã xác nhận blob `674e26eefe91fddff135f04aba9e143d4ea6aed1` và SHA-256 `4631f622aae833726dae5a1e28269dfa2841ee31589275aa9688ff465315a0ed`. Số dòng đặc tả dưới đây theo r2. Chỉ dựng thử trong scratch, Linux Python 3.13.18. Đây là review đặc tả trước thi công.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn r1 tại ec08e15, VERDICT.md và dac_ta-1.json trong HEAD được giao.

| ID | class_slug | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| F01 | executor-identity-evidence | ĐÃ VÁ THẬT | Dòng 96–110 buộc cả P0.1, P0.2 và thi công đối chiếu đủ bốn trường với lease. Thử parser cho ba kết quả None, claude và gemini. Không kết quả CLI nào tự đủ chứng minh họ phục vụ. |
| F02 | review-scope-invariant | ĐÃ VÁ THẬT | Dòng 184 và 189 cùng áp Q1–Q5, Q8–Q11. Thử thay chốt Q9 bằng `raise CliSapDo("x") from None` vẫn ra `TIN_DUNG_GIA CliSapDo: x`. Mất tên hàng, loại và cause nay trực tiếp phạm Q7.3 qua Q9. Q11 thay Q6. |
| F03 | acceptance-observation | ĐÃ VÁ THẬT | Dòng 214, 675–680. Hai chuyển trạng thái riêng trên ID cũ đều qua N6 cũ và trượt N6 mới như bảng dưới. F04 là cơ chế có sẵn ở đường chạy Git, độc lập với phép so N6. |

**Danh tính.** Đọc PROTOCOL phần đầu, §3.2, §8, launcher.py 3265–3364, 3387 và agy_route.py 355–378, 422 trở đi. Chỉ gọi hai hàm kiểm đối số với `-p P0`, rồi thêm lần lượt `--model claude-sonnet-4` và `--model gemini-3-pro`. Cùng khuôn exec đường sub, launcher trả khong_co hoặc khai_bao_cli. Nhóm mặc định không chứng minh model. Vế 4 cấm cờ khác họ, đòi gemini thực phục vụ, do_may có nguồn hoặc khai_co_audit có xác nhận, hiện vật và ghi rõ yếu hơn. Thiếu, lệch hay khong_do_duoc đều dừng. P0.2 so đúng dict, đã đo trên bản thử được `{"sr1985_n1_dung": None}`. Chưa gọi agy hay xác nhận khả năng chạy trên Desktop.

**Đo N6.** Nạp CASES từ cc8e782 và bản thử trên đầu nhập, 2050 và 2079 ID, hiệu nền trừ thử rỗng, thêm 29. Dùng thân ca kiểm soát để cô lập runner, giữ lọc Linux của main và nhánh WINDOWS_ONLY. Cả hai loại wp1174_windows_claim_rejected, còn 2049 và 2078. Cả hai trả BoQua cho luong_canonical_chay_that. Gọi a = anh_doctor_lam_moi, S = tập chỉ gồm luong_canonical_chay_that.

| Thân ca a trên nền → thử | Đỏ | BO_QUA | N6 cũ, kể cả số ID | N6 mới |
|---|---|---|---|---|
| trả None → ném BoQua từ OSError | ∅ → ∅ | S → S ∪ {a} | đạt | trượt |
| ném AssertionError → trả None | {a} → ∅ | S → S | đạt | trượt |

Đã kiểm riêng số ID vì câu thay thế ở 675 không lặp lại công thức cộng 29. Khi ghi bằng chứng nên ghi cả hiệu tập ID để phân biệt ID biến mất với ID đạt. Q11(c,d) vẫn khóa thay đổi danh sách ca trên đầu nhập. Sáu lượt cô lập runner trước và sau Q10 trên 2050 ID ngoài tiền tố, với None, BoQua trần, BoQua từ OSError hay CliSapDo, AssertionError và ValueError, đều trùng kiểu và chuỗi kết quả.

## Finding

| ID | class_slug | Mức | Vị trí | Phản chứng | Đề xuất |
|---|---|---|---|---|---|
| F04 | acceptance-observation | P2 | Q8–Q11 dòng 195–230, HT 412–460, N3 637–645 | Không đổi sản phẩm, làm một lần khởi chạy Git trong _git_do ném OSError(24). Cả N2, I, G, N1 đều ra GIET dù N3 loại lỗi hạ tầng. Q9 chỉ bảo vệ bộ thu, Q10 chỉ xử lý BoQua. Q11(c) chưa cho sửa đường này. | Bổ sung phép kiểm của reviewer N3 trên bản sao đo, ghi riêng lỗi vận chuyển Git thực trước khi _git_do đổi thành rc. Hủy tín dụng của lượt lỗi, chạy lại sạch. Nếu đặt chốt trong test thì mở đúng hunk Q11(c) và đo lại trần. |

### Tái hiện F04

Tại 49300f3, packet_loop.py 2612–2623 bắt OSError và trả (-1, b""). Đây là phản ứng KĐĐ đúng của sản phẩm theo Q1. Thông tin về lỗi khởi chạy mất trước khi test so kết quả. Tại packet_loop_test.py của bản thử, _sr_pl_do 21392 chuyển tiếp lời gọi thật, N2 và I gom sai lệch, G 21563 chấp nhận miền rc 0/12, N1 21538 cũng vậy. ChotSr1985 đúng tên và không còn cause CliSapDo. Nhánh runner cấp GIET. Đây là phản chứng cho luật chấm N3 trên chính hàng có trong bảng, thuộc Q7.3.

Trên bản thử Q9–Q10, nạp packet_loop_test.py thành T. Với từng ID, đặt tmp là Path thư mục riêng, đặt cmd theo bảng, rồi chạy đoạn sau trong tiến trình test cho N2, I, G.

```python
import subprocess, sys
real, hit = subprocess.run, []
def fail(argv, *a, **kw):
    if not hit and sys._getframe(1).f_code.co_name == "_git_do" and cmd in argv:
        hit.append(argv)
        raise OSError(24, "Too many open files")
    return real(argv, *a, **kw)
subprocess.run = fail
try:
    v = T.chay_suite(T.CANONICAL, tmp, {id_ca})[id_ca]
finally:
    subprocess.run = real
assert len(hit) == 1
print(T._phan_loai_giet(v), v)
```

Với N1, đặt phần cài fail trong sitecustomize.py của riêng tiến trình con qua env_extra PYTHONPATH của run, hoàn nguyên subprocess.run ngay lần trúng và in EMFILE vào stderr. Đã thấy EMFILE trong thông điệp. Không tiêm ở fixture, bộ thu hay vào kết quả giả của bảng I.

| ID sau sr1985_ | cmd lần đầu | Quan sát khi không có đột biến |
|---|---|---|
| n2_dong_nhat_bo_thu | check-ref-format | GIET, nhan, bộ thu nhận, helper KĐĐ rc -1 |
| tiem_loi_git | ls-tree | GIET, loai_khong_xd, ls-tree rc -1, băm 0, tiêm theo bảng đúng 1 |
| goi_d4 | check-ref-format | GIET, d1_dat, rc 12/1 lời gọi thay cho 0/1 |
| n1_dung | check-ref-format | GIET, rc 12 thay cho 0, THIẾU D4 spec_ref, KĐĐ rc -1 |

Chốt chung cần phân biệt lỗi phát sinh khi chạy tiến trình với rc âm chủ ý trong bảng I. Không loại mọi KĐĐ hay mọi rc 12. Phép kiểm đóng cần làm cả bốn ca mất tín dụng khi tiêm, đạt khi bỏ tiêm, vẫn giữ các hàng I, ngoại lệ hành vi của chính helper và đối chứng X08, Y15–Y17. N1 cần quan sát trong tiến trình con vì wrapper ở cha không thấy Git của CLI.

## Bảng lớp

| class_slug | finding_ids lượt 2 | trạng thái | mức cao nhất còn mở | lần tính | nguồn, cách vá và phép kiểm đóng |
|---|---|---|---|---|---|
| executor-identity-evidence | [] | dong | null | 1 | r1 F01 → r2 vế 4, đối chiếu lease và ba đầu vào CLI ở trên |
| review-scope-invariant | [] | dong | null | 1 | r1 F02 → r2 Q7, cùng danh sách ở hai nơi, phản chứng mất cause |
| acceptance-observation | [F04] | mo | P2 | 4 | r1 F03 đã đóng qua N6, r2 F04 có bốn biểu hiện, kiểm vận chuyển trước khi cấp điểm như trên |

ADR-0068 INV-12, PROTOCOL §8.3 và §12. Ba lớp trước, hai lớp đóng, một lớp mở. Hội tụ theo lớp 2/3, không tính đóng acceptance-observation chỉ vì F03 đã sửa. Mục 5b đúng tại thời điểm sau lượt 1. Đọc -6 r3 tại d3f97cc và các bản ghi ở 58ee368, 125de79, thấy lần lượt F01, F02, rỗng, F01 cùng F02 của một lượt mã. Lớp này tính 2+1+1+0+1=5 ở -6, mang 2 sang -7. Bốn lớp còn lại của bảng kế thừa giữ 2, review-scope-invariant chỉ có một lần ở -5. Sau lượt 1 của -7 là 3, 1, 1 theo thứ tự bảng đếm 5b. **F04 đưa acceptance-observation lên lần 4. Dừng vá để xét lại cách làm và ghi mục sổ xet_lai_cach_lam mới neo dac_ta 2 theo Q4/Q6.** Lần 5 dừng cứng. Chưa xác minh sổ ngoài mạng.

## Kiểm bản thử và phần còn lại

- Diff -U0 r1 → r2 có 12 khối. Ngoài các sửa đã khai ở 57–68 có cập nhật revision, tiêu đề và bổ sung số đo +437 của reviewer ở 147–148. Đây là cập nhật hành chính và bằng chứng, không thêm nghĩa vụ nghiệm thu. Băm -4 r2 tại 9d3414b khớp e4bce0e9…aa51, -6 r3 khớp ab4d5046…e039, verdict mã khớp 1cf10e3e…a71176.
- Script 5c băm 93116366…ff96d chạy trên r2 rc 0, N2 76+4, I 12+3, N1 18+7, DB 155 riêng, lệch 0. --tu-kiem rc 0, đạt 38 bản làm méo. HT đo riêng.
- Hai bundle cùng 5e49b046…1204be930, verify rc 0. Cherry-pick 00e522e..49300f3 lên cc8e782 trong scratch ra 2ddd85c031f8a39f1654925d3cb0dc5526b70340, diff .claude/dev với 49300f3 rỗng. OID nguồn 3f5f8ec, 12b0792, 4a0d628, 49300f3 đúng thứ tự. So đủ patch-id stable từng cặp đều bằng nhau, lần lượt b9a210db, fabd5efd, f190aef4, 70ff39e6, gộp 6671605153a7ef568a726b0937b1965643779461.
- Bản nhập +418. Bản thử chỉ thêm xét hàng nhận trước ánh xạ, sửa tại chỗ except BoQua và thêm tám hàng HT. Hai tệp +44/−2 và +396/−7, tổng 440/450, diff --check sạch. Cao hơn dự kiến 430–437. Ruff 0.16.9 có sẵn, khác 0.17.8 mục 1. Cùng --no-cache --select F --output-format json trên nền, đầu nhập, bản thử, đều rc 1 và cùng đa tập 16 thông báo sau chuẩn hóa đường dẫn. Đo riêng ba cặp dòng khai → location.row đều 13169→13179, 13645→13655, 13793→13802. N4 đọc cùng Q10 dòng 216–218.
- 29/29 ID đạt, gồm HT 19 hàng. Tiêm OSError đầu ở G._chay của bộ thu cho N2 TIN_DUNG_GIA, CliSapDo ghi nhan và KhongDoDuoc, cause đúng KhongDoDuoc. BoQua tại _g cho N2 và I cùng TIN_DUNG_GIA. Bảy bản sao trong bộ nhớ đều làm HT đỏ bằng ChotSr1985 của chính nó. Tách tên hàng và ID trong thông điệp được bảng sau.

| Đối chứng | Tập đỏ thực đo, bỏ ht_ | Giao với cột cấm |
|---|---|---|
| D5 | bo_thu_os1…4, bo_thu_rc128, bo_thu_rc1 trên N2 | ∅ |
| D6 | boqua, boqua_os trên N2 và I | ∅ |
| D7 | boqua_os trên N2 và I | ∅ |
| D8 | bo_thu_rc1 trên N2 | ∅ |
| D9 | bo_thu_os1…4, bo_thu_rc128 trên N2 | ∅ |
| D10 | boqua trên N2 và I | ∅ |
| D11 | bo_thu_os1 trên N2, tiêm 0 lần và SONG | ∅ |

Bốn dòng khai, frontmatter, write set và giới hạn sensitive phù hợp nền tạm. Q1–Q4 giữ thứ tự kiểm và D4, Q5/N7 giữ regex chung và mốc, Q6 lịch sử. Q7 vẫn giới hạn độ phủ theo bảng. N3 tách 147 hành vi, 3 đối chứng chấm và 5 trung tính khỏi M9. Không thấy thay đổi khác ở N1, N2, I, G, DB, N5, N7, phạm vi E hay luật dừng.

**Windows M3** bước 1 không thuộc làn lưu trữ M8. Bước 2 khớp windows: required và write set .claude/dev/**. Dừng ở bước 2, **required**. Áp M3(a)–(c), M4 và mọi ca mới trên ứng viên.

**Chưa đo được.** Chưa chạy Windows, P0 thực, CI, toàn suite hai nền hoặc 150 biến thể N3 của review mã. Giữ mục 7, đo lại nền sau #1992, Q11 và N4, review lại khi đổi băm. Không gọi mạng ngoài, không sửa clone, không đăng sổ.

KET_LUAN: changes_requested

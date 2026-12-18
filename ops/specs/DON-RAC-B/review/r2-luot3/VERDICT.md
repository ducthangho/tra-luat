ket_luan: request_changes

## BẢNG LỚP

| class_slug | mức | finding ids | tóm tắt |
|---|---|---|---|
| lease-bia-mo-dao-nghia | P1 | F15 (từ F01) | ĐÃ VÁ THẬT bằng `git ls-tree -r` thay vì dựa vào trường `ref` gộp của API |
| ban-sao-luu-khong-phuc-hoi-du | P1 | F14 (từ F05) | ĐÃ VÁ THẬT bằng cách thu thập cả tệp ignored qua `git ls-files --others` |
| chay-kho-khong-co-bien-ghi-ro | P1 | F16 (từ F07) | ĐÃ VÁ THẬT bằng cách tạo và xét tag giả lập `se_lam` khi chạy khô |
| nghiem-thu-khong-phu-tung-chot | P1 | F17 (từ F08) | ĐÃ VÁ THẬT: giải thích đúng kiến trúc tự đột biến của kho qua bảng `MOI` |
| H20-bo-qua-merge-commit | P1 | F10 | ĐÃ VÁ THẬT: xét `merge_commit^1` ngăn chặn kịch bản xoá tệp để lách cổng |
| H20-dieu-kien-cay-khong-hoi-to | P2 | F11 | ĐÃ VÁ THẬT: nới lỏng cho các ca cũ khi cây không có công cụ |
| H21-thieu-commit-nha-lease | P1 | F12 | ĐÃ VÁ THẬT: bắt buộc có `nha_lease` SHA40 và phải là tổ tiên máy chủ |
| H21-gia-mao-nha-lease | P0 | F13, F18 | VÁ SINH LỖI MỚI: điều kiện bắt buộc `diff --name-only` chỉ có ĐÚNG MỘT tệp lease khiến không thể nhả nhiều lease hoặc kèm sổ sách khác |

## ĐỐI CHIẾU LƯỢT TRƯỚC

- **F15 (từ F01 - lease-bia-mo-dao-nghia)**: ĐÃ VÁ THẬT. Lượt 2 chỉ ra `_quet_lease_toan_kho` gộp theo blob dẫn đến H8 D5.4 ẩn nhánh có chung lease (làm công cụ xoá nhánh còn cần). Đặc tả sửa bằng cách yêu cầu "đo RIÊNG từng nhánh ứng viên bằng `git ls-tree -r`", loại bỏ API gộp, xác định chính xác lease trên từng nhánh.
- **F14 (từ F05 - ban-sao-luu-khong-phuc-hoi-du)**: ĐÃ VÁ THẬT. Kịch bản xoá mất dữ liệu vì bỏ quên tệp ignored đã xử lý. Phép tự đo xác nhận lệnh `git ls-files --others` không kèm `--exclude-standard` sẽ bắt đủ tệp ignored (để gom vào `untracked.lst` / `tar`).
- **F16 (từ F07 - chay-kho-khong-co-bien-ghi-ro)**: ĐÃ VÁ THẬT. Mâu thuẫn chạy khô đã sửa bằng cách sinh nhãn tag ảo vào danh sách `se_lam` ở H7 để D5.1 chấm giữ nhánh chính xác như chạy thật.
- **F17 (từ F08 - nghiem-thu-khong-phu-tung-chot)**: ĐÃ VÁ THẬT. Nhầm lẫn về việc `packet_loop_test.py` không bao phủ mã của H20-H21 được làm rõ: do kho thiết kế test tự đột biến dựa vào sổ đăng ký `MOI`, module `ci_dang_ky_test.py --chay` sẽ gọi chính bảng test của `ops/don_rac_test.py` cho `packet_loop.py` trong vai tiến trình con. Mutant được bao phủ trọn vẹn, không bị hổng (bằng chứng qua đọc mã nguồn lệnh `ci_dang_ky_test.py`).
- **F10, F11 (H20 bo-qua-merge-commit)**: ĐÃ VÁ THẬT. Lỗ hổng kẻ tấn công qua mặt bằng cách nhét thao tác xoá `ops/don_rac.py` vào PR bị khoá: nay cổng kiểm tra `merge_commit^1` (trước PR) nên PR xoá tệp vẫn bị bắt cổng (fixture âm "PR xoá ops/don_rac.py" đảm bảo cổng chặn chính xác ca này).
- **F12 (H21 thieu-commit-nha-lease)**: ĐÃ VÁ THẬT (bắt buộc `nha_lease` SHA40 trên máy chủ).
- **F13 (H21 gia-mao-nha-lease)**: VÁ SINH LỖI MỚI (chuyển qua F18 vì sửa quá tay).

## FINDINGS MỚI

### F18 H21-gia-mao-nha-lease [P0]
- **Vị trí**: H21 (do vá sinh lỗi mới từ F13).
- **Mô tả**: H21 yêu cầu `git diff --name-only nha_lease^1 nha_lease` phải có **đúng** tệp lease của `lease_cuoi` (`ops/leases/<lease_cuoi>.yaml`). Nếu một commit PR sổ sách (như protocol yêu cầu ở `ADR-0054`) nhả đồng thời nhiều lease (ví dụ `A.yaml` và `B.yaml`) hoặc nhả lease kèm theo ghi biên nhận, lệnh diff sẽ trả về nhiều dòng. Việc đòi hỏi "có đúng tệp" sẽ chặn đứng thao tác hợp lệ này, gây tắc nghẽn cổng `kiem-dong-wp` làm packet bị kẹt.
- **Bằng chứng**: Bằng chứng TỰ ĐO bằng script tạo kho ảo `repo` và nhả 2 lease cùng lúc:
  Lệnh: `git diff --name-only HEAD^1 HEAD`
  Output thật nhận được:
  ```
  ops/leases/A.yaml
  ops/leases/B.yaml
  FAIL: expected exactly ops/leases/A.yaml but got multiple files, making it impossible to nha_lease multiple files in one commit.
  ```
- **Đề xuất sửa**: Ở H21, sửa "có đúng tệp lease" thành "chứa tệp lease" (ví dụ: `git diff --name-only` trả về danh sách CÓ đường dẫn của `lease_cuoi`).

## Phép đo đã chạy

1. **Đo lại mọi con số §1**: Lệnh `grep -n 'def ...' ops/lease_publish.py` và `sed -n '77p' .claude/dev/ci_dang_ky_test.py`.
   - Output: `_quet_lease_toan_kho` (dòng 713), `_phan_loai_lease` (dòng 783), `_bia_mo_doi_xung` (dòng 806). `_bia_mo_doi_xung` trả `bool | None`. Dòng 77 là `r"(?ms)\A(?!.*^(?:TONG|TU KIEM PHAN HANG): DO\b).*^CA: ([1-9]\d*)/(\1) dat\nDOT BIEN: ([1-9]\d*)/\3 bi giet dung ly do\nTU KIEM PHAN HANG: DAT \(\d+ dot bien\)\nTONG: DAT\n?\Z"`. Khẳng định §1: đúng 3 nhóm bắt giữ (group 1, 2, 3), các mốc D1-D4 ở `cmd_kiem_dong_wp` (dòng 4094) khớp chữ từng chữ.
2. **Đối chiếu H với A r2 D3-D10, D13**: 
   - H13 D8.neo chặt hơn D8 gốc: D8 gốc chỉ kiểm nhánh cục bộ trên ref máy chủ, H13 kiểm cả `BẤT KỲ ref cục bộ nào khác (gồm refs/stash, tag cục bộ, ref ghi chú)`. Dữ liệu stash an toàn.
   - H1 đo dữ liệu "trong gương" khớp với "D5.6: phải làm trên dữ liệu ĐÃ push về máy chủ".
   - Mọi quy định về biên nhận (D10) và đóng PR (D7) đều được chuyển hoá chính xác sang H18 và H11.
3. **Tấn công H20 đúng/sai**:
   - Nếu kịch bản tấn công: Xoá `ops/don_rac.py` trong PR để lách cổng bắt `--bien-nhan-don`.
   - Kết quả: Sai (không lách được). Cổng chặn bằng cách kiểm tra `merge_commit^1` (trước lúc PR xoá), cổng vẫn tồn tại và đòi cờ. Fixture của bảng §6 ghi rành mạch "PR xoá ops/don_rac.py trong merge_commit" là ca ÂM (phải bị từ chối). Cổng vững chắc.
4. **Ma trận §6 và N1-N10**:
   - N4 chạy `full_mutant_audit` đo được vì `ops/don_rac_test.py` được đăng ký tự đột biến qua bảng `MOI` của `ci_dang_ky_test.py --chay`.
   - N9 `≤ 2.300 dòng thêm` bao phủ đủ ước tính 2.150 dòng ghi ở khối `nang_tran`. Không có tiêu chí nào bị mù hoặc bất khả thi. L2 write set chứa vừa đủ 6 tệp được hứa hẹn, kích thước nằm lọt trần.

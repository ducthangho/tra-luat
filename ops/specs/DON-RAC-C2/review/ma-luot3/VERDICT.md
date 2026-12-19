ket_luan: approve

### Bảng lớp
| Lớp | P0 | P1 | P2 | P3 |
|---|---|---|---|---|
| `idiom-py-thieu-gan` | 0 | 0 | 0 | 0 |

### Findings
- Không có lỗi (0 P0, P1, P2) cho lớp `idiom-py-thieu-gan`. Diff cho thấy chỉ sửa đúng 1 dòng khai báo `PY` vào khối rào chứa `$PY` cuối cùng trong `.claude/skills/land-packets/SKILL.md`.
- Các khối rào khác có sử dụng `$PY` đều đã được kiểm tra và có dòng khai báo `PY` đầy đủ.
- Mục đối chiếu lượt trước: F01, F02 vẫn giữ nguyên trạng thái ĐÃ VÁ THẬT (file `.py` không thay đổi so với lượt trước, chứng minh qua phép đo D).

### Phép đo đã chạy

**A. Xác nhận diff so với lượt trước (chỉ đổi dòng gán PY)**
```bash
$ git diff --stat 525f3c1ba1a382544e299ef382121971d4e9857e..HEAD
 .claude/skills/land-packets/SKILL.md | 1 +
 1 file changed, 1 insertion(+)

$ git diff 525f3c1ba1a382544e299ef382121971d4e9857e..HEAD
diff --git a/.claude/skills/land-packets/SKILL.md b/.claude/skills/land-packets/SKILL.md
index 996d47d..bc620ac 100644
--- a/.claude/skills/land-packets/SKILL.md
+++ b/.claude/skills/land-packets/SKILL.md
@@ -69,6 +69,7 @@ Thứ tự và luật: `ADR-0070`. Đây chỉ là lệnh. Tệp lease và đặ
 (#1778, #1783: lease vào master với hạn gốc, phải mở PR #1787 mới rút được).
 
 ```bash
+PY="$(command -v python3 || command -v python || command -v py)"   # CLAUDE.md: nhận CẢ BA tên
 R=ducthangho/tra-luat; REMOTE=https://github.com/$R.git; G="$SCRATCH/guong.git"; M8=<URL comment M8>
 "$PY" ops/don_rac.py nhanh --repo $R --remote $REMOTE --guong "$G" --packet <N> --ban-ghi-m8 "$M8" --dot 1 --bien-nhan "$SCRATCH/dot1.json" --ap-dung
 # rút hạn lease trên nhánh lease (hạn mới = giờ commit + vài phút, có khối thu_hoi_bang_rut_han), push, chờ ops-publish-lease xanh
```

**B. Kiểm tra CI gate `idiom_py_test` (dòng TỔNG và chẩn đoán)**
```bash
$ python3 .claude/dev/idiom_py_test.py
nền: 7/7 đạt · BỎ QUA: 0
CHẨN ĐOÁN (không phải cổng): 1274 lời gọi trần NGOÀI phạm vi — nợ `no-idiom-ba-ten-tai-lieu-song`

tự chứng minh KHÔNG RỖNG (ca đích ĐỎ · nền vẫn phải xanh trước đó):
  ok  drop-name → giết ['ba_nen_path', 'hop_dong_khoi']
  ok  drop-py-assign → giết ['hop_dong_khoi']
  ok  late-py-assign → giết ['hop_dong_khoi']
  ok  restore-one-bare-python → giết ['khong_con_goi_tran']
  ok  hop_dong_bo_kiem_dang → giết ['vi_tu_hop_dong_co_rang']
  ok  hop_dong_bo_kiem_thu_tu → giết ['vi_tu_hop_dong_co_rang']
  ok  pham_vi_thu_hep_ve_rong → giết ['pham_vi_khong_rong']
  ok  vi_tu_goi_tran_luon_rong → giết ['vi_tu_goi_tran_co_rang']
  ok  vi_tu_goi_tran_luon_to → giết ['vi_tu_goi_tran_co_rang']

SỐ LIỆU (đếm bằng máy):
  ca              : 7
  bỏ qua          : 0
  đột biến        : 9
  tệp trong phạm vi: 7
TỔNG: ĐẠT
```
*(Quét thủ công bằng lệnh `cat` cho thấy có 3 khối rào chứa `$PY` trong `SKILL.md` và tất cả đều đã được gán `PY="..."` đầy đủ.)*

**C. Kiểm tra doctrine-scan**
```bash
$ python3 .claude/dev/packet_loop.py doctrine-scan --root .
doctrine-scan: sạch — đã quét 12 tệp, 0 chỗ chép doctrine
```

**D. Chứng minh không đổi file `.py` so với lượt 2 (F01, F02 vẫn được vá thật)**
```bash
$ git diff 525f3c1ba1a382544e299ef382121971d4e9857e..HEAD -- '*.py'
(Không có output —> mã Python hoàn toàn không thay đổi)
```
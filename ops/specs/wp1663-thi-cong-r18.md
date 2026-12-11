# WP1663 r18 — Đề nghị E2 cho trần dòng

R18 kế thừa đặc tả r17 ở commit `8acfacb1ba5f4ab50f851992af8b827c23840c0e`, blob `ee3a41bb442e144426624528828295ea789c4a05`, SHA-256 `6ccdb7775610526bc057a2dd0e5b6c2e02e553ab169547dbfb3e7e53c37346f1`. R18 chỉ thay quy định trần 4.200 dòng và khối `nang_tran` của r17 bằng nội dung dưới đây. Mọi điều kiện về bằng chứng, Windows M3/M4, kiểm tra Linux, ngân sách review, người thực hiện, hai reviewer và exact-head audit lấy từ r17. [Đặc tả r17](https://github.com/ducthangho/tra-luat/blob/8acfacb1ba5f4ab50f851992af8b827c23840c0e/ops/specs/wp1663-thi-cong-r17.md)

Trần đề nghị là 12 đường dẫn cộng dồn và 4.500 dòng thêm trên nền `0587d3c5656ab32fd494bb92cd9d0db3a1475193`, tree `d31f1cbc41ba2b639fea179f0c0d5c1e7205b430`. Phần sửa từ ứng viên g17 giới hạn ở `.claude/dev/chay-cong-windows.ps1` và `.claude/dev/chay-cong-windows_test.ps1` theo phạm vi r17.

```yaml
nang_tran:
  ai_nang: "Chủ kho ducthangho duyệt SHA-256 của đề nghị E2 trên #1663"
  tran_cu: "r17, 12 đường dẫn và 4200 dòng thêm"
  tran_moi: "r18, 12 đường dẫn và 4500 dòng thêm"
  can_cu: >-
    Lượt g18 c80ff5ab6f014e27abae594a7aabad99 đo bản sửa rộng hơn ở 4373 dòng thêm
    và 95 dòng xóa, vượt 173 dòng. SHA-256 patch do writer ghi trong stdout của launcher là
    690862c51303267c8a8eb4324037968c6004648d8800289ec8cd27222025b17d.
    Bản đúng 4200 dòng vẫn còn các finding G16-W2, G16-W3, G16-W5, G17-W7 và G17-D1.
    127 dòng dự phòng dành cho bằng chứng hoặc chỉnh sửa cùng cơ chế trong hai tệp PowerShell đã nêu.
```

Dùng bản nháp rộng hơn làm đầu vào sau khi xác minh hash và kiểm tra điều kiện lease kế nhiệm. Lập commit ứng viên từ nền đã ghim. Chạy các cổng và review độc lập trên đúng commit, tree và bundle. Biên nhận chẩn đoán g18 là dữ liệu đầu vào cho review và vẫn phải đối chiếu với kết quả trên commit ứng viên. [Lượt thi công g18](https://github.com/ducthangho/tra-luat/issues/1663#issuecomment-7616483402)

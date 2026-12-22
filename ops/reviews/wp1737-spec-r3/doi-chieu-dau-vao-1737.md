# Đối chiếu đầu vào packet T1 #1737

tran_dung_som: ADR-0069

Bản đối chiếu cục bộ cho người điều phối. Đặc tả sản phẩm R3 giữ nguyên bytes. Các trường quy trình của packet phải được ghi vào hồ sơ GitHub theo protocol trước khi thi công.

```yaml
issue: 1737
review_class: sensitive
spec_r3_sha256: 19c2c17650636028a48bea2dba85e82f37aae20ddb6ed34fcc8b0a539c27eba1
base_quan_sat: 30866b0807c382ffc6df4141e51f3938b1680bb0
write_set_du_kien:
  - .claude/dev/launcher.py
  - .claude/dev/launcher_test.py
hinh_dang_ke_thua:
  - bang-chung-ngoai-khong-neo-va-tron-lop
  - dinh-nghia-hoan-tat-thieu
  - khoa-trust-claude-chua-doi-chung-nen-va-native
  - nghiem-thu-ngoai-write-set
  - tham-quyen-xac-nhan-trust-mo-ho
  - thiet-ke-chua-chot-truoc-dong-bang
  - tran-adr-0069-chua-khai-trang-thai
  - tu-vung-trang-thai-khong-thong-nhat
  - vuot-tran-kich-thuoc-khong-co-thu-tu-cat
```

Nguồn danh sách lớp và yêu cầu riêng của packet là [#1737](https://github.com/ducthangho/tra-luat/issues/1737). Dùng mục sổ Q6 mới, neo vào đúng lượt, cho lần tái xuất thứ nhất và thứ hai của mỗi lớp kế thừa. Dừng cứng ở lần thứ ba theo Q3. Đối chiếu ADR-0060, 0062, 0067, 0068 và 0069 trước khi lập hồ sơ chính thức.

| Việc cần xác minh khi mở packet | Bằng chứng hoặc điều kiện |
| --- | --- |
| Quyền thực thi | Yêu cầu thi công của anh Thắng đã ghi trong hồ sơ R3. Cần hồ sơ chính thức có đúng ID packet, thế hệ, nguồn spec, base và lease. Issue #1737 hiện mô tả đề xuất. |
| Khoanh thay đổi | T1 chỉ thêm đường đọc. Chốt trước spawn thuộc #1740. Hướng dẫn vận hành thuộc #1718. Giới hạn kích thước phải chốt trên base đã quét, cùng thứ tự cắt khi sát trần. |
| Chốt profile | Đối chiếu #1736/F17 và bộ đọc A hiện thực. Veto biến override kể cả rỗng. Thử trường hợp có trust native ở profile khác và JSON thiếu entry ở profile launcher thực sự đọc. |
| Provenance và review | Đính biên nhận R3 của hai tuyến bằng SHA. Verdict triển khai độc lập neo HEAD ứng viên cùng biên nhận Windows và Linux. Ghi finding theo lớp và chính xác lớp nào tái xuất. |
| Cổng lease | Kiểm 2026-12-21T15:13:54Z, master vẫn ở base quan sát và ref lease #1808 vẫn là `af09fe79de8e06a73d2ee4e0f0806d1080a32bff`. Cần quét lại refs và cả write set lúc nhả lease. |

Tách hồ sơ này khỏi R3 để giữ nguyên bản đặc tả sản phẩm đã được hai reviewer xác nhận. Ghi các cổng nghiệm thu và giới hạn còn thiếu trong packet, rồi xác minh quy trình chấp nhận tổ hợp hồ sơ và đúng nguồn đặc tả trước khi nhận lease.

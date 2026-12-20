```yaml
schema: uy_quyen_quyet_dinh.v1
loai: xet_lai_cach_lam
packet: wp1777
revision: 2
sha: "668c84776623331d8b518e4686fa80c8d5dc43a9"
spec_sha256: "b3ec78c356dcb381c0bc225865edeaaae4accd0cc960bf6a29b1f5e77dc0e767"
can_cu:
  - {vai: review, url: "https://github.com/ducthangho/tra-luat/issues/1777#issuecomment-7881086429"}
  - {vai: luat, url: "https://github.com/ducthangho/tra-luat/blob/master/docs/adr/0069-dung-som-vong-va.md"}
  - {vai: chu_kho, url: "chủ kho chỉ đạo trong phiên: ghi mục sổ lần 4 rồi soạn r3 theo danh sách cho phép hình dạng trace2"}
phep_do:
  - lenh: "đếm theo ADR-0069 Q3/Q4: kế thừa 2 từ wp1773 cộng dac_ta/1 (Q5 c0fa6e81) và dac_ta/2 (Q5 7950857eb381682aeca0e086a47549175bfa76fe)"
    rc: 0
    ket_qua: "lop=snapshot-observation-domain loai=dac_ta luot=2 dem=4"
kiem_e: {E1: khong, E2: khong, E3: khong, E4: khong, E5: khong}
nguoi_quyet: {provider: claude, model_family: claude, session_id: session_015GtxrZUtPK8AEZW6QvcVtz}
hoan_tac: "chủ kho bác thì r3 theo cách làm của r2; mục sổ này ghi dòng bac:"
luc: "2026-12-20T05:21:47Z"
```

Cách làm mới cho r3 (lần 4 của lớp ở wp1777; **lần 5 là dừng cứng**; r3 là revision cuối theo Q2). Hình dạng lỗi lặp lại: L kiểm **từng thuộc tính chọn lọc** của trace2 (r1: tiền tố, PID; r2: R1–R9) và mỗi lượt reviewer tìm được thuộc tính chưa kiểm (dac_ta/2: 13 đường lách). Đổi từ danh sách cấm sang **danh sách cho phép toàn bộ hình dạng**: (1) Dispatcher **đo hình dạng chuẩn tắc** của trace2 cho ba loại lệnh (liệt kê, cạnh, discovery) trên Git 2.43 Linux và Git 2.56 Windows (DESKTOP-T9R33P2): chuỗi loại sự kiện của từng tiến trình, tập khóa và kiểu của từng loại, quan hệ cha con, thứ tự; (2) L so trace với hình dạng ấy — mọi sự kiện, mọi khóa, đúng kiểu, `argv` gốc bằng đúng lệnh L chạy, `child_start.argv` bằng đúng chuỗi upload-pack tới P, `time` so bằng `datetime` và không giảm theo thứ tự dòng, mọi thứ ngoài danh sách là 12; (3) T so PID kernel với **trace mà L đọc**, tách khỏi đối chiếu bản lưu; (4) trước khi viết, chạy trên prototype **đủ 13 phản chứng RT-L của dac_ta/2**, ma trận cũ, bảng đột biến mới và t258, t270–t292.

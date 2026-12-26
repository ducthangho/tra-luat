# Bản nháp cuối của wp1946 (chưa thi công, chưa merge)

Chủ kho quyết ngày 26-12-2026: dừng hẳn việc sửa năm ca TLS, giữ lại hồ sơ review và bản nháp cuối.

- `ban-nhap-cuoi.patch`, sha256 `d91f34104b77f9b1cc225aaf9a6ea4090f914c56a4f43602d48e3bb7250b5377`: chỉ sửa `ops/lease_publish_test.py` (+88/−4). Áp sạch lên master `dfe55b83c7556d3698198184fbec92e4e54749e1`.
- So với đặc tả r3 (`ops/specs/wp1946-r3.md`), bản này thêm chốt `os.access` cho F02 và dời một dòng import xuống sau phép đo.
- Đã đo trong container Claude Code trên web: sáu ca `t136`, `t139`, `t222`, `t231`, `t235`, `t314` xanh; 20 trên 20 cách phá hàm mới đều làm `t314` đỏ. Trọn suite 353/353 là của bản ngay trước hai chỗ sửa trên.
- Chưa đo: trọn suite của chính bản này, phản chứng F02 trên máy hai bản Git, Windows, CI. Chưa có review nào trên bản này.
- Không có lease hay thẩm quyền thi công. Muốn làm lại phải mở packet mới.

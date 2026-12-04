# WP1624 — Revision thi công r2, wire và bản ghi

dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
windows: required

Đặc tả hành vi duy nhất là v11, SHA-256 988f8c6458583e367888711d3579f4e84a7ea6e243108e471057d84d5c2844b7. Revision này chia phạm vi thi công theo quyết định chủ kho, không đổi hành vi v11. Thi công module wire và closed schema, dùng khóa giả. Cổng cấp lease, ledger, kích hoạt và tích hợp CLI thuộc các packet kế nhiệm.

nang_tran:
  ai_nang: ducthangho
  can_cu: https://github.com/ducthangho/tra-luat/issues/1624#issuecomment-7403480353
  tran_cu: {tep: 6, dong_them: 450}
  tran_moi: {tep: 6, dong_them: 1000}

Checkpoint r1/g1 đo +440/-0 trên ba tệp. Bản đó không là ứng viên và chỉ được dùng làm đầu vào chỉ đọc sau khi xác nhận nguồn. Bắt đầu từ base hiện hành do dispatcher chốt và quét effective write set trước lease. R2 không hồi sinh lease r1/g1.

Phạm vi ghi đề nghị:
- ops/wp1615_lease_wire.py
- ops/wp1615_lease_wire_test.py
- ops/specs/wp1624-local-lease-v2.md

Nghiệm thu module: byte canonical và giới hạn, schema closed, thiếu/trùng/trường thừa, băm payload/envelope, namespace/chữ ký giả, pin template trống và ca pin framing. Module không tự cấp quyền. Đo Windows cùng máy hai lượt nền/ứng viên theo M3 với test ID và RC. Hai reviewer độc lập qua launcher trên cùng commit/tree trước push theo ADR-0060 M12, giữ bảng lớp theo ADR-0068@0fc97916ed5a505ff5d7ad8adf106949432684c0. Kiểm diff, numstat, giới hạn và các ca ngoài phạm vi chưa đo; ADR-0060 M9 áp dụng cho cổng CI. Chưa có thẩm quyền live hoặc #1615.

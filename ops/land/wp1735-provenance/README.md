# #1735 · PR #1742 · kiểm chứng sau merge

Commit `0f784131b83d3d4e15b47ffed9690677773d1beb` vào master giữ nguyên tree `c07a84619c18738bb010a371f233f7f73e055d02` của PR #1741 và #1742.

- [CI master](https://github.com/ducthangho/tra-luat/actions/runs/49973420670), push, attempt 1. Run và checkout 39/39 đạt. Log từng job lấy từ ZIP logs attempt 1 theo tên job duy nhất, xem mapping.json.
- [Workflow definition](https://github.com/ducthangho/tra-luat/actions/runs/49979019289), artifact 17082465417. Cũng đã đo bằng GraphQL tại Cloud.
- [Gate output](https://github.com/ducthangho/tra-luat/actions/runs/49978822604), artifact 17081452654. Cả hai ZIP do GitHub Connector tải, SHA-256 khớp API. Đánh giá v4 từ CI trùng từng byte với bản đối chiếu tại Cloud. Dùng trường danh_gia và kiem_tep cho 39/39 job. Giữ nguyên not_measured của bộ thu thô ở từng job.
- [Duyệt land](https://github.com/ducthangho/tra-luat/issues/1735#issuecomment-7794722506) và [biên nhận](https://github.com/ducthangho/tra-luat/issues/1735#issuecomment-7794760667). Không dùng miễn trừ trên master.
- [Ngoại lệ PR](https://github.com/ducthangho/tra-luat/issues/1735#issuecomment-7794547425). Hai lần thu-hoi 49962412296 và 49973191557 đều lỗi khởi động, 0 job. Admission A0 chưa là required check. Kiểm riêng bằng mã canonical ghi TAP_THU_HOI_RONG trên cùng S/H/T.
- [Review](https://github.com/ducthangho/tra-luat/issues/1735#issuecomment-7794660866). Kết luận giới hạn ở bảng tĩnh, giữ chặn runtime và mục chưa đo.

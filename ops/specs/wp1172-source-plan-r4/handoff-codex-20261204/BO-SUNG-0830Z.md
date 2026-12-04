# Bổ sung 08:30Z 04-12 — so ba vế Windows theo TÊN (N2 báo, điều phối chưa tự đo lại)

Nguồn: tin của N2 `session_015GtxrcVQUG6jMhjTW3bXYg` lúc 08:30:49Z. Lúc so, 2/3 run đã xong.

| Loại | Ca | Nền f40e2f4 (47278124581) | H6 1858504 (47280292775) | Master 764b59d (47265753806) |
|---|---|---|---|---|
| Đỏ sẵn | 16 ca packet_loop: wp1174 ×2, wp1315 ×12, wp1350 ×2 (cùng tên, cùng mảnh) | đỏ | đỏ | đỏ |
| Đã sửa trên master | `r380_llm_khai_niem_bien_dau_vao` (tl selftest) | đỏ | đỏ | xanh |
| Mới do packet | `gate-registry` `k5/goc-mode-4` (tên `con`) | **chưa đo xong** | đỏ | **chưa đo xong** |

- Dòng cuối mới chỉ đúng khi `gate-registry` của nền VÀ master đã xong và không đỏ ở ca ấy. Trước đó, đọc là «đỏ trên H6, chưa có đối chứng», không phải «mới do packet» đã chứng minh.
- Comment 7401502737 trên #1607 CHƯA sửa; sửa sau khi đủ ba vế.
- N2 đã thêm mục 6 vào handoff riêng của mình; bản mới có sha256 `f0818574d2e3a43d98747f29c09ca5253afe4ef071bfce10820de8da0595a8c2`, khác bản `00a4cdff…` lưu ở thư mục này. Bản mới KHÔNG có trong kho (chỉ ở container N2). Nội dung mục 6 đúng như bảng trên; nếu chủ kho có bản mới thì đối chiếu băm, không có thì dùng bảng này.

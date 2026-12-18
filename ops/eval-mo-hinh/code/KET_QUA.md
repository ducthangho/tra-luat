| packet | model | test ẩn | hồi quy | giây | lượt công cụ | diff | USD | model đã chạy |
|---|---|---|---|---|---|---|---|---|
| wp1619 | claude-opus-5-5 | 1/1 | 220/220 | 110 | 29 | 2 files changed, 32 insertions(+), 1 deletion(-) | 0.91 (ước tính, gói) | claude-opus-5-5 |
| wp1619 | claude-sonnet-5-5 | 1/1 | 220/220 | 53 | 12 | 2 files changed, 28 insertions(+), 1 deletion(-) | 0.29 (ước tính, gói) | claude-sonnet-5-5 |
| wp1619 | deepseek-flash | 1/1 | 220/220 | 83 | 43 | 2 files changed, 41 insertions(+), 1 deletion(-) | 0.05 | deepseek-flash |
| wp1619 | deepseek-v4-pro | 1/1 | 220/220 | 462 | 70 | 2 files changed, 46 insertions(+), 1 deletion(-) | 0.55 | deepseek-v4-pro |
| wp1687 | claude-opus-5-5 | 45/46 | 48/48 | 432 | 27 | 2 files changed, 369 insertions(+) | 1.98 (ước tính, gói) | claude-opus-5-5 |
| wp1687 | claude-sonnet-5-5 | 46/46 | 47/48 | 100 | 12 | 2 files changed, 226 insertions(+) | 0.39 (ước tính, gói) | claude-sonnet-5-5 |
| wp1687 | deepseek-flash | 46/46 | 48/48 | 250 | 39 | 2 files changed, 402 insertions(+) | 0.12 | deepseek-flash |
| wp1687 | deepseek-v4-pro | 44/46 | 48/48 | 698 | 64 | 2 files changed, 417 insertions(+) | 0.71 | deepseek-v4-pro |

Loại khỏi bảng:
- wp1619-claude-sonnet-5-5-l1-043749: hạ tầng hỏng: Failed to authenticate. API Error: 401 Invalid bearer token
- wp1687-claude-sonnet-5-5-l1-043842: hạ tầng hỏng: Failed to authenticate. API Error: 401 Invalid bearer token
- wp1619-deepseek-flash-l1-043749: không sạch: bắt đầu ~1,5 phút trước khi khoá quyền đọc kho chính và scratchpad (nơi có bản vá thật) — chạy lại với nhãn l1r
- wp1619-claude-opus-5-5-l1-044010: hạ tầng hỏng: Failed to authenticate. API Error: 401 Invalid bearer token

Ghi chú (đọc lý do từng ca trượt, 18-12-2026):
- kv1687_thieu_tep (Opus, V4-Pro): thiếu đối số TEP trả rc=2 của argparse thay vì 12. Vùng biên — đặc tả nói "ca sai đòi
  rc=12" nhưng không nêu riêng ca thiếu đối số.
- kv1687_reviewer_rong (V4-Pro): nhận verdict có reviewer rỗng (rc=0, phải 12) — thiếu một luật kiểm hợp lệ.
- moc_dot_bien_phai_khop_DUNG_MOT_CHO (Sonnet, hồi quy): mã mới thêm một chỗ khớp chuỗi ("findings", , làm mốc đột
  biến pl_f01_bo_findings có sẵn khớp 2 chỗ — đột biến có thể sửa nhầm chỗ và mất răng.
- Nhật ký proxy lọc (ket_noi_proxy_loc.jsonl): mọi kết nối của agent DeepSeek chỉ tới api.deepseek.com.


# [chưa đóng băng] Sửa ba ca launcher_test không ổn định trên Windows: r1252 · t62 · r927

packet_id: CHUA_CO (gắn sau khi có Packet Issue)
revision: 1
generation: 1
nguon_cap_viec: Packet Issue riêng (chưa mở) + lease; KHÔNG thuộc Mission #1642, không MCR (chủ kho chốt Q1, 20-12-2026)
review_class: sensitive        # .claude/dev/** ; lấy mức cao hơn giữa lời khai và classifier của ops/lease_publish.py (PROTOCOL §8)
windows: required              # ADR-0060 M3 bước 2: diff chạm .claude/dev/**
executor: claude_code (gọi bằng API key, không subscription; chủ kho chốt Q4)
reviewer: google_antigravity
nen_do: origin/master a47f405c179941db9352d275d7a93589bb8bdc48 (đo 00:50Z 20-12-2026; đo lại trước khi đóng băng)
status: draft
quyet_dinh_chu_kho: 'Q1–Q5 theo khuyến nghị (20-12-2026): packet riêng; write set có launcher.py có điều kiện; pha 0 Dispatcher đo; executor Claude Code API key, reviewer Antigravity; sensitive + windows required.'

## 1. Vì sao có packet này

Khi nghiệm thu M3 của wp1748 (B `93a53ff2`, T `f4b1b5ae`), hai ca đỏ ở T mà không đỏ ở B. Chủ kho phải dùng M3(c) để quyết
(#1748 comment 7877557245). Đo lặp 20 lần trên DESKTOP-T9R33P2 (18:45–18:54Z 19-12-2026; môi trường con của harness r7e; chạy
nối tiếp; số liệu niêm phong ở `c4ca84ab`, thư mục `ops/m3/wp1748-r7e/ket-qua-4/lap20/`) cho thấy hai ca này đỏ phần lớn số lần
ở **cả** B lẫn T. Ca thứ ba lệch với danh sách skip đã niêm phong. Ba ca này sẽ làm nhiễu mọi lượt M3 Windows về sau.

| Ca (tệp `.claude/dev/launcher_test.py`, dòng trên master `a47f405c`) | Lần qua / 20 (B · T) | Lỗi nguyên văn | Giả thuyết (CHƯA đo nhân quả) |
|---|---|---|---|
| `r1252_trang_thai_khac_khong_bi_de` (:15370) | 3 · 2 | `van phai ghi ket qua chup: sach` | Đua giữa hạn chót và lần ghi của tiến trình con. Ca đặt `--deadline-utc mai_sau(4)` (4 giây tính từ lúc gọi), trong khi launcher cùng con Python trên Windows có thể khởi động lâu hơn. Con chưa kịp ghi `.tl_state/x` thì đã bị chặn, nên ảnh chụp ra `sach`. Dấu hiệu: lần QUA có thời lượng trung vị 8,4 s (B) và 8,25 s (T); lần ĐỎ là 7,2 s và 7,5 s. |
| `t62_qua_han_ma_khong_giet_het_cay_phai_tra_125` (:1296, chỉ Windows) | 0 · 2 | `chau MO COI <pid> con song ma tra 124 (phai 125)` | Hai khả năng, và cách chữa ngược nhau. (a) **Lỗi sản phẩm** ở `launcher.py`: trả 124 ("đã giết hết") trong khi cháu mồ côi còn sống. Đây là chốt nói dối mà CLAUDE.md đã cảnh báo (124 với 125). (b) **Lỗi ca test**: thời điểm ca hỏi `_con_song_that` không khớp với lúc Job Object thực sự kết thúc cháu. |
| `r927_lenh_run_ghi_effort_va_sandbox_vao_run_json` (:15150) | không đo lặp; đỏ ở cả B lẫn T trong M3 | `CHAN [15]: probe nang luc khong dat: spawn=DO` | Ca này nằm trong danh sách skip niêm phong r6 (đo trên CI Windows). Dưới môi trường con của harness r7e (PATH bị thu hẹp), probe spawn của `launcher.py run` hỏng trước khi tới nhánh `return` "can /proc". Liên quan bẫy shim/PATH mà CLAUDE.md đã ghi (`_probe_spawn` dùng `lenh[0]` như người gọi đưa vào). |

## 2. write_set (L2)

- `.claude/dev/launcher_test.py`
- `.claude/dev/launcher.py` — **chỉ** sửa khi phép đo ở pha 0 kết luận t62 là lỗi sản phẩm (a), hoặc r927 là lỗi sản phẩm.
  Nếu không có kết luận đó thì phải 0 dòng thay đổi trong tệp này.

## 3. Pha 0 — đo nhân quả trước khi sửa (Dispatcher, không gọi AI, có khoá máy theo ADR-0057/0058/0059)

Mỗi giả thuyết ở mục 1 phải được tách bằng phép đo chạy được, trên `origin/master` ghim SHA, trên DESKTOP-T9R33P2. Ghi rc, thời
lượng và log băm. Niêm phong lên `ops/**` kèm tag `luu-tru/*`.

- **r1252**: đo thời điểm con ghi `.tl_state/x` so với hạn chót, đo 20 lần. Đối chứng: cùng mã, hạn chót nới rộng (biến thể chỉ
  dùng để đo, không commit). Nếu nới hạn làm tỷ lệ qua lên 20/20 thì giả thuyết đúng.
- **t62**: sau khi launcher trả kết quả, ghi lại theo thời gian (0; 0,5; 2; 5 s) trạng thái sống/chết của cháu và trạng thái Job
  Object. Nếu cháu vẫn sống sau 5 s thì đó là (a), lỗi sản phẩm. Nếu cháu chết trong cửa sổ ấy thì đó là (b), lỗi thời điểm của
  ca test.
- **r927**: chạy ca dưới hai môi trường: PATH đầy đủ và môi trường con harness r7e. Ghi chi tiết `spawn=DO` (chương trình nào,
  đường dẫn nào). Đối chứng là lượt CI Windows mới nhất có ca này.

Kết quả pha 0 quyết định hình dạng bản vá. Nếu phép đo không phân biệt được hai khả năng thì DỪNG và báo chủ kho, không đoán.

## 4. Pha 1 — bản vá (Executor)

- **r1252**: bỏ phụ thuộc vào thời gian khởi động. Ví dụ: hạn chót tính từ lúc con báo đã ghi, hoặc con ghi trước rồi mới chờ.
  Phải giữ nguyên điều ca đang đo: quá hạn mà có ghi thì `qua_han` cùng rc 124/125 và có `snapshot_ket_qua`.
- **t62**: theo kết luận pha 0. Nếu là (a): sửa `launcher.py` để không trả 124 khi còn hậu duệ sống, kèm ca `rXX_` mới. Nếu là
  (b): sửa ca test để chờ có giới hạn và đo đúng lúc.
- **r927**: theo kết luận pha 0. Hoặc sửa để ca tới đúng nhánh `return` trong mọi môi trường hợp lệ, hoặc khai lý do skip trung
  thực khớp với điều đo được. **Không** được ép ca thành skip để cho xanh.

## 5. Nghiệm thu (L3: mỗi tiêu chí có phép đo làm nó ĐỎ)

1. Trên Windows (DESKTOP-T9R33P2, môi trường con harness r7e cộng PATH đầy đủ), mỗi ca chạy 20 lần qua `--lap-ca <ca> --lan 1`:
   r1252 20/20 qua; t62 20/20 qua; r927 20/20 cho cùng một kết quả (qua, hoặc skip với lý do nguyên văn đã khai).
   Phép đo làm ĐỎ: chỉ cần một lần khác.
2. Răng giữ nguyên. Với mỗi ca, có ít nhất một đột biến làm ca ĐỎ đúng chữ ký `TinHieuChotCa` của chính ca ấy:
   - r1252: bỏ ghi `snapshot_ket_qua`;
   - t62: trả 124 khi còn hậu duệ;
   - r927: bỏ ghi `effort_phuc_vu`.
   Đột biến chết vì lỗi khác không được tính.
3. Linux: ba ca không đổi kết quả. `launcher_test` toàn bộ trên ubuntu: tập đỏ sau vá ⊆ tập đỏ trước vá.
4. Windows M3 (ADR-0060 M3, `required`): B là master ghim, T là ứng viên. Tập đỏ của T ⊆ tập đỏ của B.
5. Nếu `launcher.py` bị sửa: thêm ca `rXX_` cho hành vi mới, kèm đột biến gỡ bản vá làm ca ĐỎ.

## 6. Giới hạn

- Không đổi harness M3 r7e. Không đổi kết luận M3 hay verdict `ma/1` của wp1748.
- Không đụng `packet_loop.py` hay `packet_loop_test.py`.
- Theo các ADR đang hiệu lực (PROTOCOL §20): ADR-0060 (điều kiện merge, draft), ADR-0068 (review theo lớp), ADR-0067 (E1–E5),
  ADR-0053/0044 (trần kích thước), ADR-0052/0055 (trần lời gọi Codex, nếu dùng Codex).
- Cổng đọc nghĩa vụ: `python .claude/dev/packet_loop.py kiem-merge` trước khi merge (ADR-0060 M11).

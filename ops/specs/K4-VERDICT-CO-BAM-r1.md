# K4-VERDICT-CO-BAM r1 — K4 nhận kết luận review offline từ tệp `verdict_lop.v1` có băm do launcher neo trong `run.json`
packet_id: K4-VERDICT-CO-BAM
revision: 1
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required

Trạng thái: `proposed`, CHƯA đóng băng, chưa có lease. Đặc tả không cấp việc (protocol §3.2, §4). Mọi giờ là UTC
ngày 19-12-2026. Nền đo: `origin/master` `9b76f86` (đo 15:00Z). Đo lại trước mỗi bước công bố (luật L5 của
`.claude/skills/soan-spec/SKILL.md`). Các quyết định Q1–Q12 dưới đây do chủ kho chọn trong phiên
`session_015GtxraFkPSaDHtQF83oYdM` ("Q1-Q7: theo khuyến nghị", "Q8-Q12: theo khuyến nghị").

## 1. `packet_id` · `packet_issue`

- `packet_id`: `K4-VERDICT-CO-BAM`
- `packet_issue`: https://github.com/ducthangho/tra-luat/issues/1695 (Q1: dùng #1695, chỉ phần K4; tiêu đề Issue sửa cho
  đúng phạm vi khi đăng băm)

## 2. `nguon_cap_viec`

Nợ 2 `K4-DONG-CUOI-STDOUT-KHONG-CHIU-MARKDOWN` của đề xuất #1695 (tách từ bản ghi M8 của wp1683,
https://github.com/ducthangho/tra-luat/issues/1683#issuecomment-7670309225), cộng ca thứ hai #1774
(https://github.com/ducthangho/tra-luat/issues/1695#issuecomment-7869205992). Không phải packet khắc phục một packet đã land.

## 3. Vấn đề (đo trên nền `9b76f86`)

1. `kiem-merge` K4, đường review model (`.claude/dev/packet_loop.py`, hàm `k4` trong `cmd_kiem_merge`, dòng 3926–3942 lúc
   đo): đạt khi `run.json` có `head == H`, `trang_thai == "xong"`, `ma_thoat == 0`, `stdout_sha256` khớp tệp stdout, VÀ dòng
   không rỗng cuối cùng của stdout, sau `strip()`, bằng đúng chuỗi `KET_LUAN: approve`.
2. Ca wp1683 (13-12): Codex approve thật nhưng in `**KET_LUAN: approve**` ⇒ K4 đỏ; tốn thêm một lời gọi Codex chỉ để có
   dòng cuối đúng chuỗi.
3. Ca #1774 (19-12): Google Antigravity gọi bằng `agy -p … --output-format json` ghi stdout là MỘT dòng JSON (khoá
   `conversation_id, status, response, duration_seconds, num_turns, usage`); trường `response` (2937 ký tự) không có dòng
   nào chứa `KET_LUAN`. Kết luận nằm trong tệp verdict reviewer tự ghi (`verdict_lop.v1`, `"ket_luan": "approve"`). K4 đỏ
   với mọi cách gọi hiện có; chủ kho phải miễn K4 rồi merge `6bf7c6e`.
4. `run.json` của launcher không có trường nào ghi tệp kết quả: đo trên run `e83564b0` (lượt review #1774) có 46 khoá,
   không khoá nào là tệp đầu ra hay verdict.
5. Nợ `ADR-0069-VERDICT-CHEP-TAY` (`docs/adr/0069-dung-som-vong-va.md`): bản ghi `verdict_lop.v1` do phiên điều phối chép
   thì không có gì chứng minh nó khớp lượt review. Packet này cho một đường chứng minh (băm do launcher ghi lúc lượt kết
   thúc), nhưng KHÔNG bắt buộc mọi bản ghi `verdict_lop.v1` đi đường ấy (xem §6).
6. Bộ kiểm nội tại `_vl_noi_tai` (`.claude/dev/packet_loop.py`, dòng 7638 lúc đo) đã từ chối `ket_luan: approve` khi còn
   lớp mở mức P0–P2.

## 4. `review_class`

`sensitive`: chạm `.claude/dev/**` và đổi điều kiện merge K4 (E5 của `ADR-0067`).

## 5. `write_set`

- `.claude/dev/launcher.py`
- `.claude/dev/launcher_test.py`
- `.claude/dev/packet_loop.py`
- `.claude/dev/packet_loop_test.py`
- `docs/GOI_AGENT_DA_NEN.md`

Ước tính lúc soạn (chưa đo trên bản vá): khoảng 300 dòng thêm trên 5 tệp, dưới trần `ADR-0053`; không khối `nang_tran`.
Đo thật mà vượt trần thì cắt mục 5 (tài liệu) trước (Q5).

## 6. `ngoai_pham_vi`

- Phần K6 của #1695 (`K6-UNKNOWN-KHONG-NHAN-LUOT-WINDOWS`): #1641 và #1663 đã nhận (Q1).
- Đường audit người trước push trên Packet Issue: đề xuất #1582.
- Không bỏ đường cũ (dòng cuối stdout) (Q4).
- Không bắt buộc mọi bản ghi `verdict_lop.v1` phải có băm neo; `kiem-verdict` giữ nguyên hành vi.
- Không kiểm họ model của reviewer so với executor (Q11; xem §12).
- Không sửa prompt, skill hay adapter review; người gọi tự thêm cờ mới khi dùng.

## 7. `muc_tieu`

1. `.claude/dev/launcher.py` — lệnh `run` nhận cờ `--ket-qua-tep <đường dẫn>` (tuỳ chọn):
   - (1a) lúc khởi chạy, đường dẫn được resolve thành tuyệt đối; nếu đường dẫn ấy ĐÃ tồn tại (kể cả symlink treo) thì
     `Chan` mã 2 trước mọi probe và trước khi sinh tiến trình con (Q8);
   - (1b) sau khi tiến trình con thoát, nếu đường dẫn là tệp thường (không symlink) thì `run.json` ghi
     `ket_qua_tep` (đường dẫn tuyệt đối đã resolve), `ket_qua_sha256` (sha256 nội dung), `ket_qua_byte`, và
     `ket_qua_trang_thai: "co"`; nếu vắng thì `ket_qua_trang_thai: "vang"`, nếu là symlink hay không phải tệp thường thì
     `"khong_hop_le"`, hai trường băm/byte là `null` (Q8);
   - (1c) `ma_thoat` của lượt không đổi vì trạng thái tệp kết quả (Q8);
   - (1d) không khai cờ thì `run.json` không có bốn khoá `ket_qua_*` (giữ nguyên dạng cũ);
   - (1e) vị trí tệp không bị giới hạn vào workspace (Q9).
2. `.claude/dev/launcher_test.py` — các ca `r1695_*` cho mục tiêu 1, mỗi ca kèm đột biến (§8).
3. `.claude/dev/packet_loop.py` — `kiem-merge`:
   - (3a) cờ mới `--offline-ket-qua <tệp>`; có cờ ấy thì `--offline-stdout` không bắt buộc (Q12);
   - (3b) đường mới đạt khi: `run.json` có `head == H`, `trang_thai == "xong"`, `ma_thoat` kiểu int bằng 0,
     `ket_qua_trang_thai == "co"`, `ket_qua_sha256` bằng sha256 của tệp đưa vào; tệp là JSON hợp lệ qua `_vl_noi_tai`;
     `schema == "verdict_lop.v1"`, `loai == "ma"`, `packet_id` bằng `packet_id` của lease, `doi_tuong == H`,
     `ket_luan == "approve"` (Q3, Q11);
   - (3c) finding `muc == "P3"` của lớp `trang_thai == "mo"` trong bản ghi được thêm vào tập P3 mà K5 xét, khoá
     `("offline", id)` (Q10);
   - (3d) đưa cả `--offline-ket-qua` lẫn `--offline-stdout` thì cả hai đường đều phải đạt; một đường đỏ là K4 đỏ (Q4);
   - (3e) đường cũ (chỉ `--offline-run-json` + `--offline-stdout`) giữ đúng hành vi cũ (Q4);
   - (3f) đường audit người (`--human-audit-comment`) không đổi.
4. `.claude/dev/packet_loop_test.py` — các ca `cong_c_k4v_*` cho mục tiêu 3, mỗi ca kèm đột biến (§8).
5. `docs/GOI_AGENT_DA_NEN.md` — một đoạn mô tả `--ket-qua-tep`: tệp phải vắng lúc khởi chạy, bốn khoá ghi vào `run.json`,
   và cách đưa sang `kiem-merge --offline-ket-qua`.

## 8. `nghiem_thu`

Mỗi tiêu chí: phép đo, rồi đột biến làm nó ĐỎ. Đột biến chạy trên bản sao, tính là giết khi ca đích đỏ bằng
`TinHieuChotCa` của chính ca ấy (không tín dụng giả).

| id | mục tiêu | phép đo | đột biến phải làm đỏ |
|---|---|---|---|
| B1 | 1a | `main run --ket-qua-tep P` khi P đã là tệp, và khi P là symlink treo ⇒ rc 2, 0 lần gọi `_probe_spawn`, 0 lần gọi `_phong`, không thư mục lượt | bỏ chốt tồn tại; dùng `exists()` thay `lexists()` (symlink treo lọt); đặt chốt sau `_phong` |
| B2 | 1b | con ghi P rồi thoát 0 ⇒ `run.json` có `ket_qua_trang_thai == "co"`, `ket_qua_sha256` bằng sha256 đo lại, `ket_qua_byte` đúng, `ket_qua_tep` tuyệt đối | băm trước khi con thoát; băm đường dẫn thay vì nội dung; ghi đường dẫn tương đối |
| B3 | 1b | con không ghi P ⇒ `"vang"`, băm `null`; con tạo P là symlink tới tệp có nội dung ⇒ `"khong_hop_le"`, băm `null` | theo symlink khi băm; coi vắng là `"co"` với băm rỗng |
| B4 | 1c | con thoát 3 và có ghi P ⇒ `ma_thoat == 3`, `ket_qua_trang_thai == "co"`; con thoát 0 không ghi P ⇒ `ma_thoat == 0` | đổi `ma_thoat` khi tệp vắng |
| B5 | 1d | không khai cờ ⇒ tập khoá `run.json` không chứa khoá nào bắt đầu bằng `ket_qua_` | luôn ghi bốn khoá |
| B6 | 1e | P nằm ngoài workspace ⇒ chạy bình thường, `"co"` | chặn P ngoài workspace |
| C1 | 3a, 3b | fixture hợp lệ (run.json có `ket_qua_*`, tệp `verdict_lop.v1` approve, `doi_tuong == H`, `packet_id` khớp lease), KHÔNG có `--offline-stdout` ⇒ K4 đạt | bỏ nhánh đường mới; vẫn đòi `--offline-stdout` |
| C2 | 3b | lần lượt: băm lệch một byte; `ket_qua_trang_thai` là `vang`; `doi_tuong` khác H; `packet_id` khác lease; `loai == "dac_ta"`; `ket_luan == "changes_requested"`; `schema` sai; JSON hỏng; bản ghi approve còn lớp mở P2 (bị `_vl_noi_tai` từ chối); `run.json` `ma_thoat` là `True`; `head` khác H ⇒ mỗi ca K4 đỏ | bỏ từng phép so tương ứng (mỗi phép một đột biến); bỏ gọi `_vl_noi_tai` |
| C3 | 3c | bản ghi approve có một lớp mở P3 (id `F07`), không `mien_p3` ⇒ K5 đỏ nêu `offline:F07`; thêm dòng `mien_p3: <H> offline:F07` của chủ kho ⇒ K5 đạt | không đẩy P3 vào tập; đẩy cả lớp đã đóng |
| C4 | 3d | đưa cả hai đường: tệp approve + stdout dòng cuối `changes_requested` ⇒ K4 đỏ; tệp `changes_requested` + stdout `KET_LUAN: approve` ⇒ K4 đỏ; cả hai approve ⇒ đạt | `or` thay cho `and` giữa hai đường |
| C5 | 3e | ba ca có sẵn `cong_c_k4_head`, `cong_c_k4_ma_thoat`, `cong_c_k4_stdout` vẫn đỏ đúng chỗ; fixture cũ hợp lệ (chỉ stdout) vẫn đạt | — (canh hồi quy; răng từ ba ca cũ) |
| C6 | 3b | phản chứng: stdout JSON một dòng mà trường `response` chứa chuỗi `\nKET_LUAN: approve` (dạng ca #1774) và KHÔNG có `--offline-ket-qua` ⇒ K4 đỏ | nới phép so dòng cuối sang "chứa chuỗi" |
| D1 | 5 | đo ngoài giàn: đoạn tài liệu nêu đủ bốn tên khoá `ket_qua_tep`, `ket_qua_sha256`, `ket_qua_byte`, `ket_qua_trang_thai` và cờ `--offline-ket-qua`, đo trên văn bản đã gộp khoảng trắng trong TỪNG đoạn; nền `9b76f86` cho 0 | xoá một tên khoá khỏi bản sao ⇒ đỏ |
| G1 | mọi mục | `launcher_test.py` và `packet_loop_test.py` N/N; `--dot-bien` trọn bảng không đột biến nào sống; ruff F delta so master = 0; `doctrine-scan` rc 0 | — |
| G2 | mọi mục | Windows M3 cặp nền/ứng viên trên máy chủ kho (`ADR-0057`); `full_mutant_audit` M9 (`ci-dot-bien-du.yml`) trên exact head | — |

Chạy thử trên nền trước khi đóng băng: B1–B6, C1, C3, C4, C6, D1 phải ra màu "chưa làm" (cờ chưa tồn tại ⇒ lỗi tham số
hoặc 0 khớp); C5 xanh trên nền là đúng.

## 9. `tran_*`

Các dòng khai ở đầu tệp: `ADR-0055` (trần lời gọi), `ADR-0053` (trần kích thước `sensitive`), `ADR-0069` (dừng sớm).
Không khối `nang_tran`.

## 10. `luat_dung`

- Điểm dừng của `docs/PROTOCOL_DA_PHIEN.md` §12 và trần của `ADR-0069`; không chép lại, không hạ ngưỡng.
- E2: duyệt băm đặc tả này, cấp lease, duyệt merge (M7) — quyền của chủ kho.
- E3: nếu lúc thi công phát hiện phải chạm tệp ngoài `write_set`, hay phải đổi một quyết định Q1–Q12.

## 11. `pham_vi_e`

Chạm E5 (`ADR-0067`): đổi điều kiện merge K4. Không chạm E4. Đặc tả chờ chủ kho duyệt băm.

## 12. `hinh_dang_ke_thua`

`khong_ap_dung`: không phải packet khắc phục. Lớp liên quan đã ghi ở nguồn: `K4-DONG-CUOI-STDOUT-KHONG-CHIU-MARKDOWN`
(2 ca: wp1683, #1774).

## 13. Thứ tự và lease

- `.claude/dev/packet_loop.py` đang bị giữ bởi lease `wp1796-r1-g1-claude` (#1796) tới 2026-12-20T05:51:27Z và
  `mien-cong-k-r6-g1-claude` (#1788) tới 2026-12-19T17:18:34Z; `packet_loop_test.py` bởi `mien-cong-k-r6-g1-claude`;
  `launcher.py`, `launcher_test.py` không ai giữ (đo `ops/lease_publish.py ai-dang-giu` lúc 15:00Z).
- Q6: đóng băng đặc tả trước; cấp lease sau khi các lease trên nhả, base là master lúc ấy. Đo lại `ai-dang-giu` cho cả năm
  tệp ngay trước khi cấp.
- Executor Claude Opus; reviewer Google Antigravity (họ gemini) qua `launcher.py run` (Q7).

## 14. `chua_do_duoc`

- Họ model thật sự phục vụ lượt review: launcher không đo được; K4 không kiểm (Q11). Biên nhận review vẫn theo
  `ops/bien_nhan_v2.py`.
- Kích thước diff thật: chỉ có ước tính (§5).
- Tệp kết quả vẫn có thể do tiến trình khác (không phải reviewer) ghi trong lúc lượt chạy, nếu nó biết đường dẫn: launcher
  chỉ chứng minh tệp xuất hiện SAU lúc khởi chạy và được băm lúc lượt kết thúc, không chứng minh ai ghi.
- Hành vi trên Windows của chốt symlink treo (B1) và phân loại `khong_hop_le` (B3): chỉ đo được ở lượt M3 trên máy chủ kho.

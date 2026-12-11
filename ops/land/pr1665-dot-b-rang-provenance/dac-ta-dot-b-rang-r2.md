tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587

# dot-b-rang r2 — chốt danh tính 128 giá trị ASCII (R4-02) và phân hạng 187 đột biến không bị giết của ops/land_evidence_nguon.py trên master sau đợt C (đặc tả đóng băng)

## Định danh

- packet_id: dot-b-rang
- revision: 2
- Thay r1: sha256 `ed6778213a8e325489d548d67d01e9d3c019e5d8c79cb8f4871e97ffb732f029`, blob `6f6bd693`,
  commit `590fcfb` trên nhánh `ops/dot-b-rang-lease`.
- Packet Issue: #1570. Generation 2. Executor: Codex (Codex CLI, container Linux do phiên điều phối mở). Reviewer: Claude, khác
  provider với executor. Review Class `sensitive`: tệp là bộ test của cổng land `ops/land_evidence_nguon.py`.
- Căn cứ:
  - quyết định chủ kho ghi hộ trên #1570, issuecomment-7369346576 (2026-12-03): executor generation mới là Codex, reviewer khác
    Codex; hai ID `map_khong_trung` là `TUONG_DUONG` (§2.3);
  - lý do nâng revision: PR #1591 (wp1473 đợt C, merge `f40e2f4`) đã sửa cả `ops/land_evidence_nguon.py` lẫn
    `ops/land_evidence_nguon_test.py`; tiền đề của r1 (module sha256 `a104a7d9…`, tồn kho 186 ID) không còn đúng.
  Nợ gốc vẫn như r1: `BO-SINH-BAT-BIEN-R4-chot-dich-doc-lap` phần R4-02 (#1539 issuecomment-7198178108; verdict
  `ops/reviews/bo-sinh-bat-bien-r1-ma-4-codex/VERDICT.md`, mục `R4-02`) và mục nợ 3 trong thân #1539.
- Base thi công: `origin/master` `24d624aa0e043119f8998031c6e70a76e8274b28` (merge PR #1517).
  `ops/land_evidence_nguon.py` sha256 `47db3cf8a776940356bc3497b7f44c1b9d3f573918bf47d8f104fe41852d6691`;
  `ops/land_evidence_nguon_test.py` sha256 `f4731a60d875132ca70eaaa676cf21be7175f91c331baccaec27c4fabba4ef29`; bộ quét ghim
  `ops/reviews/wp1236-r10-soan/quet_dot_bien.py` sha256 `1b3e4a9e0a4608b9fd6c62e1de99bf509cfd8cb96bedb4d956bac681fc1b9c0c`.
- Base đo: số đo §1.2 chạy trên `f40e2f4885c5f3425504470fcc3355bb1be33ca4` (merge PR #1591), Linux, Python 3.13.18. Từ đó tới
  base thi công, `git diff --name-only f40e2f4 24d624a -- 'ops/*.py' 'ops/reviews/wp1236-r10-soan/*'` rỗng, và năm tệp trong
  vòng đo có blob y hệt ở hai commit: `ops/land_evidence_nguon.py` `89c41cf`, `ops/land_evidence_nguon_test.py` `be54db3`,
  `ops/gate_output_doi_chieu_test.py` `d17ec03`, `ops/gate_output_doi_chieu.py` `5d45aa1`, bộ quét `13acd3b`. Bước 7 §5 vẫn đo
  lại base trên base thi công.

## 1. Vấn đề

### 1.1 R4-02

Không đổi so với r1 §1.1. Chốt miền của `c37` dựng `vu_tru = [*map(chr, range(128)), ...]` rồi chỉ kiểm category ở `vu_tru[128:]`
và tổng số giá trị, số ô. Danh tính của 128 phần tử đầu không được kiểm: thay U+0000 hay U+007F bằng U+0081 vẫn lọt `c37`/`c39`.

### 1.2 Đột biến không bị giết của cặp B

Luật 9 trên base đo (cặp `ops/land_evidence_nguon.py` / `ops/land_evidence_nguon_test.py`; kho hồi quy RỖNG, tệp 0 byte):
695 đột biến, 508 `GIET`, **172 `SONG`**, **15 `VO_CAN`**, 0 `LOI_CHAY`. Manifest sha256
`a4ed8c0ef485c295387268ce1a7b3c38cb6f309ae1717eb77a0292e088210452` (sinh bằng lệnh `do` của bộ quét). Danh sách 187 ID ở
`ops/specs/dot-b-rang-r2.ton-kho.tsv` (sha256 `08d74e06c6c62ee29912ecc76b4cc53cf16533d9d294da95e8e7f124d70b490b`; cột id, hạng, toán tử, dòng, sha256 nguồn đột biến, có trong tồn kho r1
hay không).

Điều kiện đo, công bố để người đo lại không đọc nhầm:
- **Phải đặt `PYTHONPATH=<gốc clone>/ops`.** Các ca `wc*` mà đợt C thêm vào bộ test làm `from gate_output_doi_chieu_test import …`.
  Bộ quét chạy test qua `spec_from_file_location`, nên `ops/` không nằm trên `sys.path`; không đặt biến thì baseline có 3 ca `HONG`
  (`ModuleNotFoundError`) và bộ quét trả `KHONG_DO_DUOC` rc 2. Đặt biến thì baseline đạt 52/52. Bộ quét ghim không sửa.
- Số trên được ghép từ 5 khúc 139 dòng của chính manifest ấy, chạy bằng lệnh `chay` của bộ quét (`--song-song 4`), vì một lệnh
  `do` trọn vẹn vượt trần thời gian của phiên. Ghép năm khúc ra đúng băm manifest; mỗi khúc in `TAP_CON` kèm neo, cùng băm công cụ,
  test, module.
- Va chạm biến đã biết, không ảnh hưởng phân hạng: trong lượt đo cặp B, `GATE_OUTPUT_DOI_CHIEU_MA` trỏ bản đột biến của module B,
  và khi các ca `wc*` import `gate_output_doi_chieu_test`, biến `MA` mức module của bộ test A cũng trỏ theo. Ba hàm được import
  (`mau_c`, `kiem_id_c`, `tong_wave_c`) và bao đóng gọi của chúng (`bang`, `ca`) không đọc `MA` (đo bằng AST trên base). Ghi thành
  nợ của master, không thuộc packet này.

Đối chiếu với r1 (theo ID; ID mang số dòng nên đổi tên khi dòng dịch): 164 ID của tồn kho r1 còn không bị giết trên base
r2 với đúng ID cũ; 23 ID không có trong r1, cả 23 đều ở dòng 407 trở đi (vùng đợt C sửa, gồm mã mới và ID r1 đổi tên
vì dịch dòng); 22 ID của r1 vắng trong tồn kho r2, trong đó 20 ID ở dòng 452 trở đi không còn trong manifest r2 (đổi tên vì
dịch dòng) và 2 ID `i4:RE_MOC:luong_tu@30 {2}→*`, `i5:RE_MOC:escape@28 \d→.` nay bị giết ngay trên base. Phân bố theo toán tử và
theo hàm: executor đếm lại từ tệp tồn kho; con số trong đặc tả chỉ để định hướng.

### 1.3 Ứng viên của generation 1

Executor generation 1 (Claude) đã làm ứng viên `6e5750ec21f4c131f5804f2a8d439bc0e161db57` trên base r1 (bundle base64 trong
#1570 issuecomment-7212193772, sha256 `10e0e0304b71ec9a8b02ee609392e0b8c6b61e07e13cd099b0272d3c2cc0594c`; bảng 186 ID ở
issuecomment-7212194161). Ứng viên chưa qua review nào. Cherry-pick nó lên base thi công `24d624a` áp sạch (phiên điều phối
đo: tree `58cbd34e964aec5f05119ad3074182ad3f14ddf9`, `ops/land_evidence_nguon_test.py` +136 −1). Executor generation 2 ĐƯỢC dùng nó làm điểm xuất phát, nhưng chịu trách nhiệm như mã của mình: mọi lập luận
`TUONG_DUONG`/`NGOAI_HOP_DONG` kế thừa phải được đọc lại trên module của base r2, vì số dòng và mã quanh đó có thể đã đổi.

## 2. Hành vi bắt buộc

1. **R4-02.** Chốt miền của `c37` đòi DANH TÍNH của phần ASCII: tập 128 phần tử đầu của `vu_tru` bằng đúng
   `{chr(i) for i in range(128)}`, so với một hằng hoặc biểu thức dựng độc lập với chính `vu_tru`. Danh tính phần ngoài ASCII
   giữ chốt category hiện có.
2. **Đột biến không bị giết.** Mỗi ID trong `ops/specs/dot-b-rang-r2.ton-kho.tsv` phải kết thúc ở đúng MỘT trong ba trạng thái:
   - `GIET` khi chạy lại luật 9 trên head: một ca của `ops/land_evidence_nguon_test.py` đỏ ĐÚNG LÝ DO (bộ quét phân hạng `GIET`).
     Với ID ở hạng `VO_CAN` tại base, đây là đích mặc định: ca phải chết bằng tín hiệu chốt của ca, không bằng ngoại lệ vô can.
   - `TUONG_DUONG`: không đầu vào nào phân biệt được hành vi quan sát được của module (giá trị trả về, ngoại lệ, stdout, stderr,
     rc) giữa bản gốc và bản đột biến. Handoff ghi lập luận theo từng ID, kèm phép thử chạy được nếu có. Ví dụ: `x is None` →
     `x == None` chỉ tương đương khi mọi kiểu thực của `x` tại vị trí ấy không ghi đè `__eq__`; phải nêu tập kiểu ấy.
   - `NGOAI_HOP_DONG`: CHỈ cho đột biến làm đổi văn bản tự do của một dòng chẩn đoán (thường là `g`, đôi khi `i*` trên chuỗi
     định dạng), khi phần bị đổi không thuộc hợp đồng đầu ra mà bất kỳ consumer nào dựa vào. Handoff phải ghi cho ID ấy: (a) dòng
     ra bị đổi trước và sau; (b) danh sách consumer của đầu ra module trong kho, liệt kê bằng phép tìm toàn kho có ghi lệnh
     (tối thiểu xét `ops/gate_output_doi_chieu.py`, `ops/ci_duong_nhanh.py`, `.claude/dev/ci_dang_ky_test.py`, `.github/workflows/`,
     `docs/PROTOCOL_DA_PHIEN.md`); (c) với từng consumer, vì sao nó không đọc phần bị đổi. Phần đầu dòng mang nhãn luật (`L1`…`L8`,
     `ĐẠT`, `ĐỎ`, `KHÔNG ĐO ĐƯỢC`, `MIỄN TRỪ`, `TỔNG:`), mã thoát và các trường có cấu trúc (đường dẫn, khoá YAML, số đếm) LUÔN thuộc
     hợp đồng: đột biến chạm chúng không được xếp `NGOAI_HOP_DONG`.
   Không có trạng thái thứ tư. "Khó giết" không phải lý do. Nếu một đột biến cho thấy module SAI (hành vi đột biến mới đúng đặc
   tả gốc), executor ghi nó thành phát hiện trong handoff, KHÔNG sửa module (ngoài write set), và xếp ID ấy vào mục chờ quyết định.
3. **Ngoại lệ do chủ kho quyết, đúng hai ID, không mở rộng:** `d:map_khong_trung:285:39` và `d:map_khong_trung:288:48` được xếp
   `TUONG_DUONG` theo hợp đồng L4 (quyết định ghi hộ issuecomment-7369346576; lập luận và phép thử ở bảng 186 ID của generation 1,
   issuecomment-7212194161). Hai ID này giữ nguyên tên trên base r2. Handoff ghi chúng vào bảng với cột lập luận trỏ quyết định ấy.
   Bất kỳ ID nào khác, kể cả đột biến cùng loại ở chỗ khác, KHÔNG được viện dẫn ngoại lệ này.
4. Không đột biến nào đang `GIET` ở base chuyển sang hạng khác ở head (luật 9, cặp B).
5. Ca mới bám nhãn và trường có cấu trúc của đầu ra, không bám nguyên văn câu chẩn đoán, trừ khi đặc tả gốc của luật quy định
   nguyên văn. Mục đích: không biến văn bản tự do thành hợp đồng chỉ để giết đột biến `g`.

## 3. Phản chứng bắt buộc (là ca trong bộ test)

`DOT_BIEN` của bộ test đột biến MODULE, nên răng của chốt R4-02 đo bằng CA. Mỗi phản chứng phải đỏ bằng tín hiệu chốt của đúng
ca đích (rc 3 kèm `DO:<tên ca>:`), không phải lỗi vô can (rc 4); bản nguyên vẹn phải xanh; phép sửa chỉ trong bộ nhớ, neo văn bản
xuất hiện đúng một lần.

| # | Phản chứng | Ca phải đỏ |
|---|---|---|
| P1 | Thay U+0000 bằng U+0081 trong phần ASCII của `vu_tru` (giữ số giá trị và số ô) | `c37` |
| P2 | Thay U+007F bằng U+0081 (`range(127)` rồi U+0081) | `c37` |
| P3 | Thay một ký tự ASCII giữa khoảng (ví dụ U+0041) bằng một ký tự ngoài ASCII chưa có trong `vu_tru` | `c37` |
| P4 | Bản sao nguyên vẹn đi cùng đường | xanh |

Phản chứng có sẵn của `c36`, `c37`, `c39`, `c40` và mọi ca đợt C (`wc*`) giữ nguyên hành vi.

## 4. Không đổi

- Không sửa `ops/land_evidence_nguon.py` hay tệp nào ngoài write set.
- Tên các ca hiện có giữ nguyên. Hợp đồng đầu ra của bộ test giữ nguyên dạng và thứ tự như trên base: khối đợt C
  (`WAVE C: ID … · CA n/n · DOT BIEN m/m` rồi `TONG: DAT`), sau đó bốn dòng `CA: N/N dat` · `DOT BIEN: M/M bi giet dung ly do` ·
  `TU KIEM PHAN HANG: DAT (…)` · `TONG: DAT`; consumer `MOI` trong `.claude/dev/ci_dang_ky_test.py`.
- Thời gian: đo bộ test trên base và head trong cùng một lệnh, cùng máy, Linux, ba cặp xen kẽ thứ tự, công bố mọi mẫu. Chấp
  nhận khi trung vị delta ≤ 60 giây và không mẫu nào vượt 120 giây so mẫu base cùng cặp.

## 5. Nghiệm thu

Đo trên đúng SHA ứng viên, clone đầy đủ (không nông), `core.abbrev 7`. Hai vế base/head dựng (clone, checkout) trong cùng một
lệnh; các lượt chạy dài được tách lệnh.

1. `python3 -B ops/land_evidence_nguon_test.py`: rc 0, đủ các dòng hợp đồng §4 với hai số bằng nhau ở mỗi dòng `N/N`.
2. `python3 -B ops/gate_output_doi_chieu_test.py`: rc 0, đủ dòng hợp đồng (bộ này import module cặp B).
3. `python3 -B ops/land_evidence_nguon.py --root .`: `TỔNG: ĐẠT`.
4. `python scripts/tl.py --selftest`: N/N hai số bằng nhau.
5. `python3 -m ruff check --select F ops/land_evidence_nguon_test.py`: delta so base bằng 0.
6. `git diff --check` rc 0; `git diff --numstat <base>...<head>` chỉ tệp write set, trong trần §7.
7. Luật 9 cặp B trên base và head, cùng bộ quét ghim, cùng kho rỗng, `PYTHONPATH=<gốc clone>/ops`: 0 `GIET` → hạng khác; mỗi ID
   của tồn kho §1.2 là `GIET` trên head hoặc có mục `TUONG_DUONG` / `NGOAI_HOP_DONG` trong bảng handoff. Được chạy bằng `do` một
   lần hoặc bằng `chay` theo khúc của chính manifest ấy (ghép lại phải ra đúng băm manifest, đủ mọi ID, 0 `LOI_CHAY`). Phiên điều
   phối đo lại bước này độc lập trên đúng SHA ứng viên. Luật 9 cặp A KHÔNG chạy ở packet này.
8. Handoff kèm bảng nghĩa vụ → mệnh đề/ca → phản chứng, và bảng 187 ID: hạng ở base, hạng ở head, ca giết hoặc lập luận.
   Kèm một dòng tổng: số `GIET`, `TUONG_DUONG`, `NGOAI_HOP_DONG`, chờ quyết định, cộng lại đúng 187.

## 6. Review theo lớp, CI, Windows, thẩm quyền

- Review mã: reviewer Claude, chỉ đọc, mỗi lượt là một tiến trình MỚI do phiên điều phối gọi qua `launcher.py run`, theo §8.3 và
  ADR-0060 M2: mỗi finding một slug lớp, quét mọi biểu hiện cùng lớp trước khi báo, bảng lớp có slug, biểu hiện, mức cao nhất,
  cách vá chung, phép đóng. Executor vá theo LỚP: liệt kê hết đường vào của lớp trước khi vá, mỗi đường một ca và một phản chứng
  riêng.
- Lớp đã biết và slug dự kiến: `nghiem-thu-khong-co-lap-chot-dich` (lịch sử #1539); `dot-bien-song-chua-phan-hang`;
  `phan-hang-ngoai-hop-dong-khong-du-bang-chung` (xếp `NGOAI_HOP_DONG` thiếu danh sách consumer hoặc chạm phần thuộc hợp đồng);
  `lap-luan-ke-thua-chua-doc-lai` (lập luận của generation 1 chép sang mà không đọc lại trên module base r2).
- Reviewer được kiểm mẫu: chọn ngẫu nhiên các ID `TUONG_DUONG` và `NGOAI_HOP_DONG`, tự tìm đầu vào phân biệt hoặc consumer bị bỏ sót.
- Trần packet: tối đa 4 lời gọi review mã (tính cả lượt bị cắt). Executor là Codex nên lời gọi Codex review của packet là 0; dòng
  khai ADR-0055 giữ để trần không đổi nếu phải gọi review Codex. Chạm trần mà chưa approve ⇒ dừng, hỏi chủ kho E2.
- Push và PR theo ADR-0060 M5/M12: executor commit tại chỗ, bàn giao bundle trên Packet Issue, chỉ push khi điều phối báo review
  offline approve đúng SHA; PR mở draft; connector gọi khi còn draft (M6).
- M3 Windows: reviewer phân loại theo diff thật (ADR-0060 M3 bước 2). Nếu `required`, phiên điều phối chạy Windows local
  TẬP TRUNG (chỉ bước 1–3 của §5) trên base và head.
- M9: diff chạm `ops/**/*.py` ⇒ cần `ci-dot-bien-du.yml` trên đúng head; phiên điều phối gọi.
- Phạm vi E: chỉ sửa tệp test; E1–E5 đều `khong`. Audit trước merge: audit uỷ quyền ADR-0067 (`delegated_audited`). Merge cần
  lần duyệt M7 của chủ kho neo đúng SHA. ID ở mục chờ quyết định (§2.2) cần chủ kho quyết trước merge.

## 7. Write set (không glob) và trần

- `ops/land_evidence_nguon_test.py`

Trần: 1 tệp, không quá 420 dòng thêm theo `git diff --numstat <base>...<head>` (dưới trần sensitive ADR-0053). Vượt thì dừng
trước review, báo E2. Đụng tệp ngoài write set thì dừng, ghi vào handoff.

## 8. Chưa đo được và ngoài phạm vi

- Hành vi trên Windows của ca mới: chưa đo khi soạn.
- Đột biến ngoài tập toán tử của bộ quét ghim: không thuộc nghĩa vụ §2.2.
- Cặp A (`ops/gate_output_doi_chieu.py`): packet #1569, đang nhường write set cho wp1553 r3.
- Va chạm `GATE_OUTPUT_DOI_CHIEU_MA` giữa bộ test A và B khi đo luật 9 cặp B (§1.2): nợ của master, báo #1236.
- Cổng land không kiểm `SHA256SUMS`: #1473.

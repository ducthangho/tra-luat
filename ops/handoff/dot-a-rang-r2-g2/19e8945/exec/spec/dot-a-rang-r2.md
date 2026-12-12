tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587

# dot-a-rang r2 — chốt danh tính năm bộ đối số độc lập (R4-01) và phân hạng 30 đột biến không bị giết của ops/gate_output_doi_chieu.py trên master sau wp1553 r3 (đặc tả đóng băng)

## Định danh

- packet_id: dot-a-rang
- revision: 2
- Thay r1: sha256 `e7b014137810ab14a8b0c27482ccdcf387de06665cf57f716f31d48d58e224e6`, blob `1cee4c11`,
  commit `cc9547c` trên nhánh `ops/dot-a-rang-lease`.
- Packet Issue: #1569. Generation 2. Executor: Codex (Codex CLI, container Linux do phiên điều phối mở). Reviewer: Claude, khác
  provider với executor. Review Class `sensitive`: tệp là bộ test của module cổng land đợt A.
- Căn cứ:
  - quyết định chủ kho ghi hộ trên #1569, issuecomment-7607700193 (2026-12-11): mở lại #1569 thành generation 2; executor Codex,
    reviewer Claude; ứng viên `bed77bf` của r1 được đưa làm tư liệu tham khảo;
  - quyết định 7369350318 (2026-12-03): mở lại thì dùng generation mới, rebase lên kết quả packet gộp wp1553 r3, đo lại tồn kho;
  - lý do nâng revision: packet gộp wp1553 r3 (#1552, #1553; đóng 2026-12-04) đã sửa cả `ops/gate_output_doi_chieu.py` lẫn
    `ops/gate_output_doi_chieu_test.py` (`git diff --stat 26a6e2a 5fbf6db`: +1049 −87 trên hai tệp); tồn kho 23 ID của r1 đo
    trên base cũ không còn đúng.
  Nợ gốc vẫn như r1: `BO-SINH-BAT-BIEN-R4-chot-dich-doc-lap` phần R4-01 (#1539 issuecomment-7198178108; verdict
  `ops/reviews/bo-sinh-bat-bien-r1-ma-4-codex/VERDICT.md`, nay ở tag `luu-tru/nhanh/ops/bo-sinh-bat-bien-lease`) và các đột biến
  không bị giết của cặp A.
- Base thi công và base đo: `origin/master` `5fbf6db913338ea02f50a6222e8cc1ab926e3b80` (merge PR #1665).
  `ops/gate_output_doi_chieu.py` blob `244280e4`, sha256 `4507d4a99fc57013cd7a31c44d2b227fa31edfcdf8b575cd9390f66bf586bedf`;
  `ops/gate_output_doi_chieu_test.py` blob `d12ba873`, sha256 `ddff3b959142460da22b52451f03918acd4b9e72d1016aeb43f9e52975134688`;
  bộ quét ghim `ops/reviews/wp1236-r10-soan/quet_dot_bien.py` blob `13acd3be`, sha256
  `1b3e4a9e0a4608b9fd6c62e1de99bf509cfd8cb96bedb4d956bac681fc1b9c0c`. Linux, Python 3.13.18.

## 1. Vấn đề

### 1.1 R4-01

Không đổi so với r1 §1.1, phiên điều phối đọc lại trên base r2: `BO_SINH_MONG` có đúng năm bộ của bảng dưới, và `kiem_bo_sinh`
vẫn so ba nguồn danh tính (tập đọc bằng AST từ các lời gọi `_mau_loai_unicode(...)` trong các ca `aNNN_`, hằng `BO_SINH_MONG`, tập
lời gọi thực) mà cả ba đều lấy từ mã của chính tệp test. Một đột biến đổi ĐỒNG THỜI lời gọi trong ca và hằng `BO_SINH_MONG` làm
mất một bộ bắt buộc mà `a135`/`a136` vẫn xanh. Chưa có hằng nào chép từ đặc tả.

Năm bộ đối số bắt buộc (nguyên văn từ §1 của đặc tả `bo-sinh-bat-bien` r1, blob `a47f5bfb` tại `d22fe11`):

| # | `cam` | `bo_loai` | số phần tử | category vắng |
|---|---|---|---:|---|
| 1 | `"—"` | rỗng | 31 | không |
| 2 | `""` | `Cs` | 30 | `Cs` |
| 3 | `"\n\r\v\f\x1c\x1d\x1e\x85" + chr(0x2028) + chr(0x2029) + " \t"` | rỗng | 29 | `Zl`, `Zp` |
| 4 | `""` | rỗng | 31 | không |
| 5 | `"\r\n"` | `Cs` | 30 | `Cs` |

Chuỗi `cam` của bộ 3 viết theo cú pháp biểu thức Python, đúng như `BO_SINH_MONG[2][0]` tại base: tám ký tự điều khiển, U+2028 (ký
tự duy nhất của `Zl`), U+2029 (ký tự duy nhất của `Zp`), một dấu cách U+0020 và một tab. So danh tính `bo_loai` theo TẬP. Executor
xác nhận lại từng ký tự (`repr`) bằng cách đọc chính tệp test tại base trước khi chép thành hằng, và viết hằng bằng `chr(...)` hoặc
chuỗi thoát ASCII, không chép ký tự U+2028/U+2029 nguyên văn vào mã.

### 1.2 Đột biến không bị giết của cặp A

Luật 9 trên base r2, lệnh `do` của bộ quét ghim, một lượt trọn vẹn, `--song-song 4`, `PYTHONPATH=<gốc clone>/ops` (cặp
`ops/gate_output_doi_chieu.py` / `ops/gate_output_doi_chieu_test.py`; kho hồi quy `ops/specs/dot-a-rang-r2.kho-A.jsonl`, sha256
`191225cac93a5bec155cc9116911022b334df5d7b6f0bf6094632973b82af740`, cùng nội dung kho r1): 1062 đột biến (927 sinh từ module,
135 từ kho), 1032 `GIET`, **29 `SONG`**, **1 `VO_CAN`**, 0 `LOI_CHAY`, in `HOAN_TAT`. Manifest sha256
`2e11a528093de5c6ff1d69f283128c9bd0481def52bb5b3298c5aaf691ddf6b9`; `kq.jsonl` sha256
`1a0344c811b3800fb1a9d2cda3449d69471b3259f3087e57eb6b8839fef03af6`. Danh sách 30 ID ở `ops/specs/dot-a-rang-r2.ton-kho.tsv`
(sha256 `b34968780f2842905be1866fbf77de79e28f9a20d944113edb802e1d47d12103`; cột id, hạng, toán tử, dòng, sha256 nguồn đột biến,
ID r1 tương ứng hoặc `moi`).

Đối chiếu với r1: cả 23 ID của r1 còn không bị giết: 12 giữ nguyên ID, 11 ID mang số dòng đổi tên vì dịch dòng (ghép theo toán tử và hàm, cột
cuối của tệp tồn kho); 7 ID mới:
- `g:kiem_v4:385:42` (`VO_CAN`): khoá `d['bo_sinh']` thành `d['bo_sinh~']`; năm ca `w12`, `w15`, `w16`… chết bằng `KeyError`
  thay vì tín hiệu chốt;
- `g:_thu_muc_dung_ten:309:52`: đường dẫn canh `p / '\x00'` thành `p / '\x00~'`;
- `h2:BO_SINH_V4_PHU`, `k3:_kiem_tep:203:75`: tập `BO_SINH_V4_PHU` thêm phần tử, và phép thuộc tập thành phép chứa chuỗi con;
- `j1:chon_provenance:160:77`, `j1:kiem_v4:384:51`, `j1:kiem_v4:385:15`: `is`/`is not None` thành `==`/`!=`.

Kho hồi quy: 135/201 mục áp được trên base r2; 66 mục `KHONG_AP_DUNG` (neo không còn đúng một lần). 53 mục trong số ấy đã
`KHONG_AP_DUNG` từ base r1 `26a6e2a`; 13 mục mới mất neo sau wp1553 r3 (`delete_return_214`, `delete_return_97`,
`producer_version_{0,1,2}`, `r7_dotpath_raw`, `reason_97_23`, `reason_97_70`, `reason_complete_102_26`, `reason_complete_99_15`,
`set_remove_BO_SINH_{0,1,2}`). Mục `KHONG_AP_DUNG` KHÔNG thuộc nghĩa vụ packet này (§8).

### 1.3 Tư liệu của generation 1

Executor generation 1 (Claude) để lại ứng viên `bed77bfacd78f6212c8799b048a931196d56b3a5` trên base r1 `26a6e2a` (+49 −4), chưa
qua review nào, cùng bảng 23 ID (0 `GIET`, 23 `TUONG_DUONG`) và các script đo, đóng gói trong #1569 issuecomment-7372667966
(`tu_lieu.tar.gz` sha256 `f83d49d13b02c81ccdc80764dcc2871c6b9662ab92b9db105bd19a8d2818d7a4`). Executor generation 2 ĐƯỢC đọc
tư liệu ấy để tham khảo, nhưng chịu trách nhiệm như mã của mình: mọi lập luận `TUONG_DUONG` kế thừa phải được đọc lại trên module
của base r2, vì số dòng, kiểu dữ liệu và caller quanh đó có thể đã đổi.

## 2. Hành vi bắt buộc

1. **R4-01.** Thêm vào test một hằng ghi năm bộ đối số của bảng §1.1, chép từ đặc tả này, không dựng từ AST, từ
   `BO_SINH_MONG` hay từ lời gọi thực. `kiem_bo_sinh` (hoặc ca mới) đòi CẢ BA nguồn hiện có bằng ĐÚNG hằng ấy: bằng tập, đúng
   năm phần tử, không thừa không thiếu. Lệch ở bất kỳ nguồn nào ⇒ ca đích đỏ.
2. **Đột biến không bị giết.** Mỗi ID trong `ops/specs/dot-a-rang-r2.ton-kho.tsv` phải kết thúc ở đúng MỘT trong hai trạng thái:
   - `GIET` khi chạy lại luật 9 trên head: một ca của `ops/gate_output_doi_chieu_test.py` đỏ ĐÚNG LÝ DO (bộ quét phân hạng
     `GIET`). Với ID ở hạng `VO_CAN` tại base, đây là đích bắt buộc: ca phải chết bằng tín hiệu chốt của ca, không bằng ngoại lệ
     vô can.
   - `TUONG_DUONG` (không áp cho ID `VO_CAN`): không đầu vào nào phân biệt được hành vi quan sát được của module (giá trị trả về,
     ngoại lệ, stdout, stderr, rc) giữa bản gốc và bản đột biến. Handoff ghi lập luận theo từng ID, kèm phép thử chạy được nếu
     có. Ví dụ: `x is None` → `x == None` chỉ tương đương khi mọi kiểu thực của `x` tại vị trí ấy không ghi đè `__eq__`; phải nêu
     tập kiểu ấy và mọi caller.
   Không có trạng thái thứ ba. "Khó giết" không phải lý do. Nếu một đột biến cho thấy module SAI (hành vi đột biến mới đúng đặc tả
   gốc), executor ghi nó thành phát hiện trong handoff, KHÔNG sửa module (ngoài write set), và xếp ID ấy vào mục chờ quyết định.
3. Không đột biến nào đang `GIET` ở base chuyển sang hạng khác ở head (luật 9, cặp A).
4. Ca mới bám nhãn và trường có cấu trúc của đầu ra, không bám nguyên văn câu chẩn đoán, trừ khi đặc tả gốc của luật quy định
   nguyên văn.

## 3. Phản chứng bắt buộc (là ca trong bộ test)

`DOT_BIEN` của bộ test đột biến MODULE, không đột biến tệp test, nên răng của chốt R4-01 đo bằng CA. Mỗi phản chứng phải đỏ
bằng tín hiệu chốt của đúng ca đích (rc 3 kèm `DO:<tên ca>:`), không phải lỗi vô can (rc 4); bản nguyên vẹn phải xanh; phép
sửa chỉ trong bộ nhớ, neo văn bản xuất hiện đúng một lần.

| # | Phản chứng | Ca phải đỏ |
|---|---|---|
| Q1 | Đổi đồng thời lời gọi trong ca và `BO_SINH_MONG` ở từng bộ 1..5 (mỗi bộ một biến thể; giữ năm phần tử, chỉ đổi danh tính) | ca đích của §2.1 |
| Q2 | Bỏ một bộ ở cả hai nơi; thêm một bộ thứ sáu ở cả hai nơi | ca đích của §2.1 |
| Q3 | Hằng của §2.1 bị dựng lại từ `BO_SINH_MONG`, từ AST hoặc từ lời gọi thực | ca đích của §2.1 |
| Q4 | Bản sao nguyên vẹn đi cùng đường | xanh |

Các phản chứng có sẵn của `a136` (năm bộ sinh giả sai tại từng bộ, bỏ/lặp/thay một bộ của `BO_SINH_MONG`, AST không đọc
được ⇒ đỏ) và mọi ca của wp1553 r3 giữ nguyên hành vi.

## 4. Không đổi

- Không sửa `ops/gate_output_doi_chieu.py` hay tệp nào ngoài write set.
- Tên các ca hiện có giữ nguyên. Hợp đồng đầu ra bốn dòng (`CA: N/N dat` · `DOT BIEN: M/M bi giet dung ly do` ·
  `TU KIEM PHAN HANG: DAT (…)` · `TONG: DAT`) giữ nguyên dạng và thứ tự; consumer `MOI` trong `.claude/dev/ci_dang_ky_test.py`.
- Thời gian: base đo 426 giây (một lượt, phiên điều phối). Đo bộ test trên base và head trong cùng một lệnh, cùng máy, Linux, ba
  cặp xen kẽ thứ tự, công bố mọi mẫu. Chấp nhận khi trung vị delta ≤ 60 giây và không mẫu nào vượt 120 giây so mẫu base cùng cặp.

## 5. Nghiệm thu

Đo trên đúng SHA ứng viên, clone đầy đủ (không nông), `core.abbrev 7`. Hai vế base/head dựng (clone, checkout) trong cùng một
lệnh; các lượt chạy dài được tách lệnh.

1. `python3 -B ops/gate_output_doi_chieu_test.py`: rc 0, đủ bốn dòng hợp đồng với hai số bằng nhau ở mỗi dòng `N/N`.
2. `python3 -B ops/land_evidence_nguon_test.py`: rc 0, đủ dòng hợp đồng (bộ này tái dùng bộ sinh của tệp đợt A).
3. `python3 -B ops/land_evidence_nguon.py --root .`: `TỔNG: ĐẠT`.
4. `python scripts/tl.py --selftest`: N/N hai số bằng nhau.
5. `python3 -m ruff check --select F ops/gate_output_doi_chieu_test.py`: delta so base bằng 0.
6. `git diff --check` rc 0; `git diff --numstat <base>...<head>` chỉ tệp write set, trong trần §7.
7. Luật 9 cặp A trên base và head, cùng bộ quét ghim, cùng kho `ops/specs/dot-a-rang-r2.kho-A.jsonl`,
   `PYTHONPATH=<gốc clone>/ops`: 0 `GIET` → hạng khác; mỗi ID của tồn kho §1.2 là `GIET` trên head hoặc có mục `TUONG_DUONG` trong
   bảng handoff; ID `VO_CAN` phải là `GIET`. Được chạy bằng `do` một lần hoặc bằng `chay` theo khúc của chính manifest ấy (ghép lại
   phải ra đúng băm manifest, đủ mọi ID, 0 `LOI_CHAY`). Phiên điều phối đo lại bước này độc lập trên đúng SHA ứng viên. Luật 9 cặp B
   KHÔNG chạy ở packet này: write set không chạm cặp B.
8. Handoff kèm bảng nghĩa vụ → mệnh đề/ca → phản chứng, và bảng 30 ID: hạng ở base, hạng ở head, ca giết hoặc lập luận. Kèm một
   dòng tổng: số `GIET`, `TUONG_DUONG`, chờ quyết định, cộng lại đúng 30.

## 6. Review theo lớp, CI, Windows, thẩm quyền

- Review mã: reviewer Claude, chỉ đọc, mỗi lượt là một tiến trình MỚI do phiên điều phối gọi qua `launcher.py run`, theo §8.3 và
  ADR-0060 M2: mỗi finding một slug lớp, quét mọi biểu hiện cùng lớp trước khi báo, bảng lớp có slug, biểu hiện, mức cao nhất,
  cách vá chung, phép đóng. Executor vá theo LỚP: liệt kê hết đường vào của lớp trước khi vá, mỗi đường một ca và một phản chứng
  riêng.
- Lớp đã biết và slug dự kiến: `nghiem-thu-khong-co-lap-chot-dich` (lịch sử #1539); `dot-bien-song-chua-phan-hang`;
  `lap-luan-ke-thua-chua-doc-lai` (lập luận của generation 1 chép sang mà không đọc lại trên module base r2);
  `vo-can-xep-tuong-duong` (ID `VO_CAN` được xếp `TUONG_DUONG` thay vì giết đúng lý do).
- Reviewer được kiểm mẫu: chọn ngẫu nhiên các ID `TUONG_DUONG`, tự tìm đầu vào phân biệt hoặc caller bị bỏ sót.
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

- `ops/gate_output_doi_chieu_test.py`

Trần: 1 tệp, không quá 300 dòng thêm theo `git diff --numstat <base>...<head>` (dưới trần sensitive ADR-0053). Vượt thì dừng
trước review, báo E2. Đụng tệp ngoài write set thì dừng, ghi vào handoff.

## 8. Chưa đo được và ngoài phạm vi

- Hành vi trên Windows của ca mới: chưa đo khi soạn.
- Đột biến ngoài tập toán tử của bộ quét ghim: không thuộc nghĩa vụ §2.2.
- 66 mục kho hồi quy `KHONG_AP_DUNG` trên base r2 (13 mục mới sau wp1553 r3, liệt kê ở §1.2): chưa ai chứng minh chốt tương ứng
  đã bỏ hay đã có đột biến thay thế. Nợ của kho hồi quy wp1236, không thuộc packet này; báo #1236.
- Cặp B (`ops/land_evidence_nguon.py`): packet #1570, đã land ở `5fbf6db`.

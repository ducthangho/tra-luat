VERDICT: REQUEST_CHANGES
Reviewed commit: 3a8d0ce1ad61b46d76d87c77f2aebb1a2a1e5739

# Packet #1604 r6/g1 · lượt review 8 · lời gọi 9/10

- Checkout detached `ducthangho/tra-luat`, tree `e7d0e2161b69efcba32d69d54e9d96cc7584a047`. Base `24d624aa0e043119f8998031c6e70a76e8274b28`, tree `23a2ac6ad30e16acd36058367738ada9244782b5`, là tổ tiên của HEAD. Cả 42 đường dẫn thay đổi nằm trong 147 mục của lease. Băm SHA-256 của write set theo công thức trong lease là `aebc49fc50e51f59f85efd14c5760fcad281e7d5f1bb9bc5bcb378be91aacda8`.
- Spec r6 có blob `4714f4fa146b61ba07996a164137a534156fd356`. Bản local và blob cùng có SHA-256 `f5c25d6dceb8707c941983d1c9f769a08e7fa68b8d940bd3016011142daa92bc`, khớp lease r6/g1. Lease r5 ghi r6 thay thế. Review Class `sensitive`.
- Reviewer độc lập `openai_codex / codex_cli / machine`; launcher run `e516523efbb149e98986a697c35ccf25` và checkpoint khớp HEAD và băm prompt `9d68a67975aab3e2e9ffff04a81f2f497609c4b8c2ccf0d566727279b72e86e6`. Executor `claude / claude_code / machine/local` theo lease. Môi trường Linux x86-64, Codex CLI 0.172.0, Python 3.13.18, Unicode 15.1.0, Git 2.43.0, sandbox `workspace-write`. Model và effort phục vụ `KHONG_DO_DUOC` từ metadata trong run.

## Đối chiếu lượt trước

| Finding trên `82e49fec3ff33c96b474b65212e62cf7cbd4dbce` | Phép đo ở HEAD |
|---|---|
| F1 · `ranh-gioi-tu-noi` | **ĐÃ VÁ THẬT.** Prompt mà handler gửi vào stub nói rõ phải bỏ qua từ nối trong ngoặc kép. Với từng cặp nháy thẳng/cong và từng từ `gồm`/`bao gồm` bên trong cụm, khai tách trong ngoặc trả rc 5, `[1]`; khai đúng theo nguồn trả rc 0, `[]`. Đo cả TXT, DOCX và số hiệu dùng lát trích xuất giả. |
| F2 · `cat-nham-tu-dau-dinh-nghia` | **VÁ SINH LỖI MỚI.** Trên cả ba đường, phản hồi `Là ai?` và `là Là ai?` cho nguồn `Tên tiết mục là Là ai?` nay cùng trả rc 0, giữ `Là ai?`. Phản chứng F1 dưới đây cho thấy hai lớp nối tiếp có thể cùng bỏ tiền tố. Trường hợp chữ thật viết thường vẫn mất trước phép so. |
| F3 · `dot-bien-khong-do-dung-chot` | **ĐÃ VÁ THẬT cho biểu hiện tab.** Đầu vào `Hồ sơ bao\tgồm tài liệu.` cho cặp lệch `([], [1])` với cách tách đúng/sai ở HEAD. Đột biến chính xác từ lượt trước đổi cặp thành `([1], [])` và phát `TinHieuChotCa` từ `ca_wp1604_luot5` với thông báo về tab. F3 lượt này ghi một biểu hiện khác của cùng lớp. |

## F1 · P1 · `cat-nham-tu-dau-dinh-nghia` · hai lần cắt tiền tố làm phản hồi sai vượt phép so

`scripts/tl_core/llm_route.py:503`, `:2046`, `:2295`.

`tach_khai_niem` chuyển định nghĩa qua `chuan_hoa_khai_niem` trước. Với phản hồi `là Là tài liệu.` cho nguồn `Hồ sơ là tài liệu.`, bước này bỏ `là` đầu tiên. Phép so ở HEAD tiếp tục bỏ `Là` và cho `lech == []`. Phép so trực tiếp trên phản hồi gốc trả `[1]` ở cả hai commit. Trên lượt 7 và base, đường ghép hai bước cũng trả `[1]`. Ở HEAD, CLI trả rc 0 với một lượt stub và xuất định nghĩa đã cắt thành `tài liệu.`.

```python
from llm_route import chuan_hoa_khai_niem, lech_nguyen_van

vb = "Điều 3.\n1. Hồ sơ là tài liệu."
k = dict(stt=1, thuat_ngu="Hồ sơ", tu_noi="là", dinh_nghia="là Là tài liệu.")
print(lech_nguyen_van([dict(k)], vb))       # [1]
ds = chuan_hoa_khai_niem([dict(k)])
print(ds[0]["dinh_nghia"])                  # Là tài liệu.
print(lech_nguyen_van(ds, vb))              # [] ở HEAD, [1] ở lượt 7
print(ds[0]["dinh_nghia"])                  # tài liệu. ở HEAD
```

Cùng kết quả rc 0, `[]` với `là là tài liệu.`, `gồm gồm tài liệu.` và `bao gồm Bao Gồm tài liệu.` khi từ nối nguồn tương ứng. Đối chứng `Là Là tài liệu.` và `là bản sao.` với nguồn `Hồ sơ là tài liệu.` đều rc 5, `[1]`. Chiều ngược lại, nguồn `Tên tiết mục: Là là ai?` và phản hồi nguyên văn `là ai?` trả rc 5, `[1]` trên cả ba đường. Gọi thẳng phép so với phản hồi ấy trả `[]`. Đây là chữ thật bị bước chuẩn hóa bỏ trước khi bộ so thấy nó.

**Đề xuất sửa.** Giữ định nghĩa gốc đến bước đối chiếu trong `tach_khai_niem`/`lech_nguyen_van`. Dùng một chỗ để kiểm nguyên văn rồi thử bỏ tối đa một từ nối dư, và chỉ cập nhật giá trị xuất sau khi cả thuật ngữ, từ nối và định nghĩa khớp với nguồn. Giữ các ca chép đúng mở đầu bằng `Là` và `là`, ca lặp một tiền tố vẫn đạt, ca lặp hai tiền tố và ca phần còn lại sai bị chặn. Đột biến gọi lại bước cắt tiền tố trước phép so phải bị ca đối chứng hai tiền tố bắt. Đo cả `gồm` và `bao gồm` để giữ hành vi viết hoa đã chốt.

## F2 · P2 · `tien-kiem-tu-noi-thieu-ve` · vế thuật ngữ của khoản DOCX có thể chỉ là nhãn gõ tay

`scripts/tl_core/llm_route.py:1690`, `:1964`, `:1978`.

Trong một khoản DOCX đánh số tự động cấp 0 có chữ đoạn `a. gồm tài liệu.`, toàn bộ vế trái là nhãn điểm dạng chữ. `_RE_SO_GO_TAY_DOCX` tại bộ đọc chỉ bắt số. `_hai_ve` thấy chữ `a`, tính vế trái là có nội dung và tiền kiểm cho qua. Biểu hiện này nằm ở vế trái trên đoạn **cấp khoản**. Nợ §3 r6 mô tả chữ của **điểm cấp con** đánh số tự động, mở bằng nhãn gõ tay rồi chỉ còn dấu câu.

```python
from llm_route import doc_dieu_cau_truc, lech_nguyen_van, van_ban_truoc_model
from llm_route_test import lam_docx, p_docx

doc = lam_docx(p_docx("Điều 3."), p_docx("a. gồm tài liệu.", 1))
vb, khoan = doc_dieu_cau_truc(doc, 3)
kn = [dict(stt=1, thuat_ngu="a.", tu_noi="gồm", dinh_nghia="tài liệu.")]
print(van_ban_truoc_model(vb, khoan)[1])    # None
print(lech_nguyen_van(kn, vb, khoan))      # []
```

Chạy handler với DOCX có `w:ilvl=0`, rồi thay `a.` bằng `(a)`, `aa.`, `a.a.`, và đổi từ nối giữa `gồm` và `bao gồm`. Cả tám kết hợp đều rc 0, một lượt stub, `[]`. Cùng chữ trên TXT trả rc 2, không vào stub. Trên base, DOCX `a. gồm tài liệu.` trả rc 5, `[1]`; `a. là tài liệu.` cho thấy dạng cũ đã lọt với `là`. Hai đối chứng ở HEAD là `? gồm tài liệu.` bị chặn trước stub và `A gồm tài liệu.` đạt.

**Đề xuất sửa.** Ở `_hai_ve`, khi xét đủ nội dung vế trái của đoạn cấp khoản, loại ca mà toàn vế trái chỉ khớp một nhãn điểm gõ tay theo ngữ pháp nhãn hiện có. Dùng cùng kết quả cho tiền kiểm và bộ so. Phản chứng cần đòi rc 2 và 0 lượt stub với các nhãn trên; đối chứng thuật ngữ ngắn `A` cần rc 0. Đột biến bỏ riêng điều kiện nhãn vế trái phải phát `TinHieuChotCa`. Chỉ kiểm nhãn bọc trọn vế trái để tránh gạt thuật ngữ có nội dung đứng cạnh dấu câu hoặc thay đổi cách đo giá trị số trong điểm.

## F3 · P3 · `dot-bien-khong-do-dung-chot` · phép đo bỏ từ nối viết hoa chỉ khóa `là`

`scripts/tl_core/llm_route.py:2046`, `scripts/tl_core/llm_route_test.py:2484`, `:3149`.

Đột biến đã đăng ký bỏ cả nhánh dự phòng bị giết bởi ca `X: Là`. Đột biến hẹp hơn dưới đây giữ nhánh đó cho `là` và làm mất dự phòng cho hai từ nối mới. Chạy trên bản sao tạm cho kết quả 68/68 ca gốc qua.

```diff
-                if dn != dn_nguon and tu in TU_NOI:
+                if dn != dn_nguon and tu == "là":
```

| Văn bản sau tiêu đề Điều 3 | Định nghĩa phản hồi, khóa `tu_noi` khớp nguồn | HEAD | Đột biến |
|---|---|---|---|
| `1. Hồ sơ gồm tài liệu.` | `Gồm tài liệu.` | `[]` | `[1]` |
| `1. Hồ sơ bao gồm tài liệu.` | `BAO GỒM tài liệu.` | `[]` | `[1]` |
| Cả hai mẫu | `tài liệu.` | `[]` | `[]` |

**Đề xuất sửa.** Thêm các mẫu trên vào ca đích của quy tắc bỏ tiền tố lặp và đăng ký đột biến hẹp. Khóa kèm mẫu có hai tiền tố và mẫu khác nội dung như F1 để việc bổ sung đối chứng viết hoa giữ đúng giới hạn bỏ một tiền tố. Đã chạy ca đề xuất bằng `bang`: HEAD qua, đột biến phát `TinHieuChotCa` với `Tu noi 'gồm', dau dinh nghia 'Gồm tài liệu.': lech [1]`. Dạng `bao gồm` được đo riêng trên đột biến và cũng trả `[1]`.

## Bảng lớp

| Lớp | Finding lượt này | Mức mở | Nguồn | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `ranh-gioi-tu-noi` | Đã đóng biểu hiện của lượt 7 | — | Lượt 1 F1 `dd40fa0`, lượt 3 F1 `f8f0ad6`, lượt 7 F1 `82e49fe` | Prompt và phép so đồng nhất trên bốn cặp nháy/từ nối, ba đường handler. |
| `cat-nham-tu-dau-dinh-nghia` | F1 | P1 | Lượt 7 F2 `82e49fe`, lượt này | So bản chưa cắt trước. Chạy cặp một/hai tiền tố, chữ thật ở đầu và hậu tố sai qua handler. |
| `tien-kiem-tu-noi-thieu-ve` | F2 | P2 | Lượt 1 F4 `dd40fa0`, lượt 4 F1 `b646a56`, lượt 6 F2 `3c09bbd` và lượt này | Ca vế trái chỉ là nhãn cấp khoản chặn trước stub. Giữ đối chứng thuật ngữ ngắn và điểm có giá trị số. |
| `dot-bien-khong-do-dung-chot` | F3 | P3 | Lượt 1 F5 `dd40fa0`, lượt 6 F3 `3c09bbd`, lượt 7 F3 `82e49fe` và lượt này | Đột biến chỉ còn dự phòng cho `là` chết bởi ca đích `gồm`/`bao gồm`. |

Lượt này có 3 lớp mở và 3 finding. Đối chiếu §12, chuyển tiếp 7→8 đóng 1/3 lớp của lượt 7. Chuyển tiếp 6→7 đóng 0/3 theo bảng ở verdict trước: hai lớp được chuyển phạm vi, lớp đột biến có biểu hiện mới dù ca ngân sách đã qua. Đây là tín hiệu Review Rescue Checkpoint.

## Bằng chứng thực thi

Scratch `/tmp/wp1604-r8-e516523e/` chứa diff gốc, diff lượt vá, probe và log. Lệnh Python qua wrapper `python -B <scratch>/offline.py <script> [args]` xác nhận sandbox trả `EPERM` với socket IPv4 và IPv6 trước khi chạy. Các probe dùng handler thật, phản hồi model giả và lát trích xuất giả trên đường số hiệu. Gate CLI chạy trên hai checkout scratch có tree khớp Git và `core.abbrev=7`. Cache bytecode tắt, tệp tạm ngoài checkout được review.

| Trạng thái | Lệnh | Rc và bằng chứng dương |
|---|---|---|
| `passed` | `python scripts/tl_core/llm_route_test.py` | 0, **68/68 ca**, **357/357 đột biến**. Ca nguồn 8 khoản với ba kết quả lưu nằm trong suite này. |
| `passed` | `python -B <scratch>/mutations.py` | 0, **62/62** đột biến `wp1604_*` đã đăng ký phát `TinHieuChotCa` tại ca đích. Kiểm lại riêng đột biến tab từ lượt 7 thu được 67/68 ca qua, ca đích hỏng đúng vì tab. |
| `passed` | `python -B <scratch>/probe.py <scratch>/probe-head head`, lặp trên base với `probe-base base` | 0 từng lần. Xác nhận rc, số lần gọi stub và phép so được ghi trong F1–F2 và bảng đối chiếu. |
| `passed` | `python -B <scratch>/layer_probe.py` và `python -B <scratch>/case_mutant.py` | 0 từng lần. Tái hiện đúng hiệu ứng ghép hai tầng và đột biến hẹp trong F3. |
| `passed` | `git -c core.abbrev=7 diff --check <base> HEAD` và `git -c core.abbrev=7 diff --check <head-lượt-7> HEAD` | 0 từng lần, không có chẩn đoán. |
| `passed` | `python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` | 0, `ok=true`, 187/187 tệp, `package_hash_match=true`. |
| `passed` | `python scripts/tl.py workflow-audit --strict --json` | 0, `ok=true`, 26 thẻ, 0 lỗi. |
| `passed` | `python scripts/tl.py golden-test --json` | 0, `ok=true`, 20/20 ca. |
| `passed` | `python scripts/tl.py determinism-audit --strict --json` | 0, `ok=true`, 15 phép kiểm. |
| `passed` | `python scripts/tl.py doc-claims-check --strict --json` | 0, `ok=true`, 133 tệp, 0 cờ cứng, `layers_skipped={}`. |
| `passed` | `python -B -c` nạp `.claude/dev/ci_dang_ky_test.py` bằng `runpy.run_path` và gọi `loi_ruff_ci()` | 0, `RUFF_CONTRACT 3 []`. |
| `passed` | `python -m ruff check --no-cache --select F scripts/tl_core/llm_route.py scripts/tl_core/llm_route_test.py` | 0, Ruff 0.15.15. |
| `failed` lint gốc, `passed` tiêu chí delta | `python -m ruff check --no-cache --select F --output-format json scripts/tl.py` | Rc 1 trên cả hai cây, 12/12 chẩn đoán giống nhau sau khi chuẩn hóa tên tệp, delta 0. |
| `failed` | `python scripts/tl.py --selftest` ở HEAD và base | Rc 1 mỗi cây, HEAD **1776/1792**, base **1774/1790**. Cùng 16 dòng `[FAIL]`, đối chiếu bằng `diff -u` rc 0. Hai ca mới `r1604_*` đều `[OK]` ở HEAD. |
| `skipped` | Gate địa phương trong bảng | 0 gate báo bỏ qua. |
| `not_run` | GitHub CI, Windows native, LIVE, model thật, quét lại 558 văn bản nền | Phạm vi offline. |
| `not_measured` | Remote HEAD sau freeze, rc cuối launcher và băm stdout launcher, model/effort phục vụ | Metadata launcher còn `dang_chay` khi đọc. |

Băm SHA-256 của hiện vật chính trong scratch.

| Tệp trong scratch | SHA-256 |
|---|---|
| `from-base.diff` | `cfb130b29ae1cc73274f2bc68cf43e4c6412e11bbcdddfb351616f7b79a51f26` |
| `from-review7.diff` | `06c4812caaa7ec8e753726be26758bb15f06a3684b979464c59d4e0bca27fe1d` |
| `numstat.txt` | `8c02fe1bd0c9dfd4b5cc99c6968cd39b2e72edb6c7687885677c1a311df754dc` |
| `llm_route_test.log` | `7592bf3aed1c00b88e756e544649d129878ade90b3ba4dbbc3936562bbe4c6dc` |
| `mutations.log` | `2769dbfd062e3af8966c0aa1dd793da3faeddaede041fec30277e5990162726d` |
| `head-probe.log` | `c089410bc37f111b754b04b9e96d38964c8b0466ad02b44a6efb35e4e05016ae` |
| `base-probe.log` | `0d0f337deb58f2e05a0478fc70234da3b5a6089a1b311db01def8a27f4eae898` |
| `layer_probe.log` | `c3b3d0d8e4c3d03c1a5facf257ffcf25aa53eb74240b401efb7f0a9c201e8874` |
| `case_mutant.log` | `d1ca2eb2d10a77a3634414ff431624a2eeadfbdaf0ebad5893a8d9e651c30008` |
| `extra.log` | `9b44e565c58403d9f3d3c39c8c9b3d91ddac9419b7e4d37a0ad58fc8f4eb3045` |
| `head-selftest.log` | `187b7a9202b3e2ebcb7922b259e1ecd8d5c18c731343926524ec9d592557ed28` |
| `base-selftest.log` | `07a121e937314feea77318e6a0c2fb839d7f8cacf03f363440081fec5dc38ef8` |
| `head-selftest-failures.txt` | `017f0c94148e1084568fab6af349b3fd3f8d4b91a57d813eefb1811f5b75367f` |

HEAD, tree, diff tracked, index, untracked và ignored được đối chiếu ở hai mốc. Thư mục ignored `.codex/` có sẵn và danh sách tệp trong đó rỗng tại cả hai mốc. Delta checkout quan sát được là `.review/VERDICT.md`. Phép kiểm chỉ quan sát hai snapshot.

## Tổng kết finding

| Mức | Số finding |
|---|---:|
| P0 | 0 |
| P1 | 1 |
| P2 | 1 |
| P3 | 1 |
| **Tổng** | **3** |

## Trọng tâm đã kiểm và chưa thấy lỗi trong các đối chứng

- Các khoản có hai token ngoài ngoặc dạng `gồm … là`, `gồm …: Là`, `bao gồm …,là` bị chặn trước stub. Token trong ngoặc lồng hoặc cụm trích dẫn được bỏ qua. Dạng `,gồm:`, `: Là` và `bao\tgồm` qua với đáp án đúng. DOCX có phần tử `w:tab` giữa hai tiếng cũng qua với cách tách đúng và trả `[1]` với cách tách `Hồ sơ bao` / `gồm`. `Là` thiếu dấu hai chấm và dấu hai chấm không mở từ nối bị chặn. Đường thô tiếp tục chặn nhãn nội dòng sau từ nối mới và sau `là:`.
- `_thuat_ngu_nhan` chỉ thêm ruột cho một cặp nháy thẳng hoặc cong bọc trọn thuật ngữ. Nhiều cụm, cặp trộn kiểu, ruột trắng, ruột chứa nháy kép và phần chữ ngoài cặp đều chỉ nhận chuỗi gốc.
- Thân NFD đi vào prompt dưới dạng NFC và phép so nhận phản hồi NFC trên cả ba đường đo. Tiêu đề NFD được đọc trên TXT và DOCX. Quét Unicode 15.1.0 tìm được các ánh xạ một ký tự từ ngoài danh sách cho phép vào trong gồm U+037E → `;`, U+0387 → `·`, U+1FEF → U+0060, U+212A → `K` và U+212B → `Å`. Không thấy ánh xạ thành ngoặc, dấu hai chấm, dấu phẩy, chữ số hay dấu kết khoản thô. U+037E thành `;` giống nhau ở prompt và phép so; khoản chứa thêm token thứ hai sau dấu ấy vẫn bị chặn.
- Tiền kiểm chặn khoản không xác định được ranh giới, phần vế chỉ có dấu câu, dấu tổ hợp không ghép được và U+2019 đứng rời. U+2019 nằm giữa hai chữ được nhận. Trong DOCX, điểm đánh số tự động với chữ `?` bị chặn, chữ `1.5.` hoặc `1,5.` được nhận. Ca ngân sách bắt đúng lý do vượt trần; khi bỏ riêng phép đo ngân sách, ca đích phát `TinHieuChotCa` vì lý do chặn đổi.

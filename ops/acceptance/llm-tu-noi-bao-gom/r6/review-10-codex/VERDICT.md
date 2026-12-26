VERDICT: REQUEST_CHANGES
Reviewed commit: 936c94ced0ab1c1d104d345606be639fc5de21ff

# Packet #1604 r6/g1 · lượt review 9 · lời gọi 10/10

- Checkout detached của `ducthangho/tra-luat`, tree `94938f9853a565a2c2951bbdd65d38e092f45a59`. Nền nghiệm thu và continuation base trong lease là `24d624aa0e043119f8998031c6e70a76e8274b28`, tree `23a2ac6ad30e16acd36058367738ada9244782b5`. `git merge-base --is-ancestor` trả rc 0. Commit cha trực tiếp là head lượt 8 `3a8d0ce1ad61b46d76d87c77f2aebb1a2a1e5739`.
- Spec do prompt chỉ định tại `ops/specs/llm-tu-noi-bao-gom-r6.md`, blob `4714f4fa146b61ba07996a164137a534156fd356` tại reviewed commit. Bản local và blob có cùng SHA-256 `f5c25d6dceb8707c941983d1c9f769a08e7fa68b8d940bd3016011142daa92bc`, khớp lease r6/g1. Lease còn hạn đến `2026-12-03T22:50:54Z`. Bia mộ r4 trỏ r5, r5 trỏ r6. Cả 45 đường dẫn thay đổi từ nền nằm trong 147 đường dẫn lease. Băm write set theo công thức trong lease khớp `aebc49fc50e51f59f85efd14c5760fcad281e7d5f1bb9bc5bcb378be91aacda8`. Review Class `sensitive`.
- Reviewer độc lập `openai_codex / codex_cli / machine` theo metadata launcher run `538e25715dfe42509eef64ac773ee27f`. Checkpoint khớp head và SHA-256 của toàn bộ prompt `7125028a5e1cbf36fb3ef785c55b42809cee4a92ddf7ce2823b584251446da6d`. Executor `claude / claude_code / machine/local` theo lease. Môi trường Linux x86-64, Codex CLI 0.172.0, Python 3.13.18, Unicode 15.1.0, Git 2.43.0. Sandbox `workspace-write` theo cấu hình phiên. Model và effort phục vụ `KHONG_DO_DUOC` từ metadata quan sát được.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding tại `3a8d0ce1ad61b46d76d87c77f2aebb1a2a1e5739` | Kết quả tự đo tại head |
|---|---|
| F1 · `cat-nham-tu-dau-dinh-nghia` | **ĐÃ VÁ THẬT.** Với `Hồ sơ là tài liệu.`, các phản hồi `là Là tài liệu.`, `là là tài liệu.`, `Là Là tài liệu.` và `là bản sao.` đều rc 5, `[1]`. Lặp hai tiền tố ở `gồm` và `bao gồm` cũng rc 5. Một tiền tố dư `Gồm` hoặc `BAO GỒM` vẫn rc 0 và xuất `tài liệu.`. Hai bản chép `Là ai?`, `là Là ai?` cùng xuất `Là ai?` cho nguồn `Tên tiết mục là Là ai?`. Nguồn `Tên tiết mục: Là là ai?` nhận bản chép `là ai?`. Đã chạy trên TXT, DOCX và lát trích xuất giả của đường số hiệu. |
| F2 · `tien-kiem-tu-noi-thieu-ve` | **VÁ SINH LỖI MỚI.** Tám tổ hợp DOCX cấp khoản từ `a.`, `(a)`, `aa.`, `a.a.` với `gồm` / `bao gồm` đều rc 2, 0 lượt stub. `A`, `Tp.`, `A1`, `3`, `1.5` và `(1,5)` vẫn rc 0 với bản chép đúng. `-3` và `(1.5)` nay bị chặn, xem F1. |
| F3 · `dot-bien-khong-do-dung-chot` | **ĐÃ VÁ THẬT.** Thay đúng `tu in TU_NOI` bằng `tu == "là"` tại nhánh bỏ tiền tố làm `ca_wp1604_luot5` phát `TinHieuChotCa` tại phản hồi `Gồm tài liệu.`. Khi tắt riêng từng từ nối, hai ca `Gồm` và `BAO GỒM` mỗi ca phát tín hiệu riêng. Đột biến hẹp cho phép bỏ hai lần khi một lần chưa khớp phát tín hiệu tại chính `là Là tài liệu.`. |

## F1 · P2 · `tien-kiem-tu-noi-thieu-ve` · nhãn điểm dùng chung chặn thuật ngữ số hợp lệ trong DOCX

`scripts/tl_core/llm_route.py:538`, `:1952`, `:1968`.

`_chi_nhan` áp ngữ pháp nhãn điểm vào toàn vế trái. Ngữ pháp này cũng khớp một số biểu thức số có nghĩa, gồm số âm `-3` và số hiệu công thức `(1.5)`. Với một khoản đánh số tự động cấp 0 có đủ hai vế, tiền kiểm báo thiếu vế và trả rc 2. Hai ca đã đạt trên cả base và head lượt 8. Đây là vế trái của **khoản cấp 0**, với lời định nghĩa có nội dung. Hai ngoại lệ §3 r6 về chữ của điểm cấp con và bộ chọn Điều đều nằm ngoài ca này.

```python
from llm_route import doc_dieu_cau_truc, lech_nguyen_van, van_ban_truoc_model
from llm_route_test import lam_docx, p_docx

for term, definition in (
    ("-3", "mức nhiệt âm ba độ C."),
    ("(1.5)", "số hiệu của công thức thứ năm."),
):
    doc = lam_docx(p_docx("Điều 3."), p_docx(f"{term} là {definition}", 1))
    vb, khoan = doc_dieu_cau_truc(doc, 3)
    kn = [dict(stt=1, thuat_ngu=term, tu_noi="là", dinh_nghia=definition)]
    print(van_ban_truoc_model(vb, khoan)[1])  # head báo khoản [1], lượt 8 trả None
    print(lech_nguyen_van(kn, vb, khoan))     # head [1], lượt 8 []
```

Handler tại head trả `(rc 2, 0 lượt stub)` cho hai thân khoản trên. Với các giá trị số này và từ nối `là`, handler trên bản nền và head lượt 8 cũng đã đo rc 0, một lượt stub, `[]` bằng fixture cùng cấu trúc. Trên head, `(1,5)` và `1.5` đạt, còn `(1.5)` bị chặn với cả ba từ nối.

**Đề xuất sửa.** Thu hẹp `_chi_nhan` tại vế trái để giữ những dạng giá trị đã hỗ trợ, và khóa bằng ca DOCX qua handler. Một thử nghiệm trong bộ nhớ cho qua số nguyên có dấu âm và số thập phân có ngoặc. Hai ca trên trở lại rc 0, `[]`, và `a. gồm tài liệu.` vẫn rc 2 trước stub. Khóa thêm các nhãn lượt 8 và các đối chứng số/chữ ngắn. Khi một chuỗi có thể là cả giá trị và nhãn chép tay, cách sửa cần chốt rõ chính sách cho trường hợp trùng hình dạng để tránh nhận lại nhãn trống.

## F2 · P2 · `ranh-gioi-tu-noi` · nháy lửng giữa hai chữ tạo token từ nối giả

`scripts/tl_core/llm_route.py:1832`, `:1919`, `:1927`.

Theo §2.6, U+2019 giữa hai chữ cái là nháy lửng trong một từ. Chốt dấu phân cách nhận tên `O’Là`, nhưng bộ đếm ở §2.1 thấy U+2019 là biên và đếm `Là` bên trong tên thành token thứ hai. Tương tự, `G’Gồm` làm khoản có một từ nối `bao gồm` bị báo mơ hồ.

```python
from llm_route import _dem_ung_vien, _dong_mo_ho, lech_nguyen_van, van_ban_truoc_model

for tu, ten in (("gồm", "O’Là"), ("bao gồm", "G’Gồm")):
    dn = f"tài liệu mang tên {ten}."
    than = f"Danh mục {tu} {dn}"
    vb = "Điều 3.\n1. " + than
    kn = [dict(stt=1, thuat_ngu="Danh mục", tu_noi=tu, dinh_nghia=dn)]
    print(_dong_mo_ho(than), _dem_ung_vien(than))  # False, 2
    print(van_ban_truoc_model(vb)[1])              # báo khoản [1]
    print(lech_nguyen_van(kn, vb))                 # [1]
```

Với cả hai mẫu, handler TXT, DOCX và đường số hiệu dùng lát trích xuất giả đều rc 2, 0 lượt stub. Đổi tên thành `O’Le` hoặc `G’Le` cho rc 0, `[]`. Đối chứng `Danh mục gồm tài liệu, là mẫu lưu.` có hai token riêng và bị chặn đúng.

**Đề xuất sửa.** Dùng cùng quy tắc nhận nháy lửng trong phép đếm, giữ nguyên văn bản và các offset dùng để tách. Thử nghiệm trong bộ nhớ thay riêng nháy lửng nội từ bằng một ký tự thuộc từ trên bản chiếu đếm. Hai mẫu trên đạt rc 0, `[]` trên cả ba đường, prompt giữ nguyên tên và mẫu có hai token riêng vẫn rc 2. Thêm đột biến trả về cách đếm cũ, để chính ca tên có U+2019 bắt. Giữ ca dấu nháy đứng rời và từ nối đứng sát dấu phẩy để việc sửa biên từ giữ hành vi chặn hiện có.

## Bảng lớp

| Lớp | Biểu hiện lượt này | Mức cao nhất còn mở | Nguồn | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `tien-kiem-tu-noi-thieu-ve` | F1 · vế trái có số âm hoặc số thập phân có ngoặc bị tính là nhãn | P2 | Lượt 1 F4 `dd40fa0`, lượt 4 F1 `b646a56`, lượt 6 F2 `3c09bbd`, lượt 8 F2 `3a8d0ce1` và lượt này | Thử số, viết tắt, nhãn thật và vế chỉ có dấu câu qua DOCX. Đo rc và số lượt stub. |
| `ranh-gioi-tu-noi` | F2 · dấu U+2019 nội từ làm đếm sai với `gồm` và `bao gồm` | P2 | Lượt 1 F1 `dd40fa0`, lượt 3 F1 `f8f0ad6`, lượt 7 F1 `82e49fe`, lớp tái mở ở lượt này | Đếm token theo biên từ đã khai. Đo tên có nháy lửng, hai token thật, nháy đứng rời và cụm trích dẫn trên ba đường. |
| `cat-nham-tu-dau-dinh-nghia` | Biểu hiện lượt 8 đã đóng | — | Lượt 7 F2 `82e49fe`, lượt 8 F1 `3a8d0ce1` | Chữ thật ở đầu giữ nguyên, một tiền tố dư được sửa và hai tiền tố bị từ chối. |
| `dot-bien-khong-do-dung-chot` | Biểu hiện lượt 8 đã đóng | — | Lượt 6 F3 `3c09bbd`, lượt 7 F3 `82e49fe`, lượt 8 F3 `3a8d0ce1` | Đột biến bỏ hỗ trợ tiền tố viết hoa cho từng từ nối mới chết ở ca đích. |

Đóng 2/3 lớp còn mở của lượt 8. Có 2 lớp mở với 2 finding. Lời gọi này chạm trần 10/10 của Packet, còn finding P2 nên áp Review Rescue Checkpoint theo protocol §12.

## Bằng chứng thực thi

Scratch ngoài checkout tại `/tmp/wp1604-r9-review.GjZVHXqn/`. `<scratch>` trong bảng chỉ đường dẫn này. Phép đo handler dùng model stub, lát trích xuất giả trên đường số hiệu và tệp DOCX sinh từ fixture OOXML. Wrapper `offline.py` chặn socket IPv4 và IPv6 của tiến trình Python, có probe `EPERM` trước mỗi phép đo qua wrapper. Các gate CLI chạy trên clone scratch có cùng HEAD/tree và `core.abbrev=7`. Cache bytecode được tắt.

| Trạng thái | Lệnh | Rc và bằng chứng |
|---|---|---|
| `passed` | `python scripts/tl_core/llm_route_test.py` | 0, **68/68 ca, 359/359 đột biến**. Ca Điều 3 với 8 khoản và 3 kết quả lưu nằm trong bộ này. |
| `passed` | `python -B <scratch>/offline.py <scratch>/mutations.py` với `PYTHONPATH=scripts/tl_core` | 0, **64/64** đột biến `wp1604_*` phát `TinHieuChotCa` từ ca đã đăng ký. Ba đột biến hẹp về hai tiền tố và hai từ nối viết hoa cũng phát đúng tín hiệu. |
| `passed` | `python -B <scratch>/offline.py <scratch>/probe.py <tree>` tại head, lượt 8, base | 0 mỗi cây. Log ghi rc handler, số lần stub, danh sách lệch, định nghĩa xuất và trạng thái ghi `--out` cho từng ca. |
| `passed` | `python -B <scratch>/offline.py <scratch>/proof.py <head>` | 0, `HEAD_MATRIX_OK` và `PROTOTYPES_OK`; xác nhận ma trận đối chứng và chạy thử hai hướng sửa trong bộ nhớ. |
| `passed` | `git diff --check 24d624a HEAD` và `git diff --check 3a8d0ce1 HEAD` | 0 mỗi lệnh, đầu ra rỗng. |
| `passed` | `python scripts/tl.py release-verify RELEASE_MANIFEST.json --strict --json` | 0, `ok=true`, 187/187, `package_hash_match=true`. |
| `passed` | `python scripts/tl.py workflow-audit --strict --json` | 0, `ok=true`, 26 thẻ, 0 lỗi. |
| `passed` | `python scripts/tl.py golden-test --json` | 0, `ok=true`, 20/20. |
| `passed` | `python scripts/tl.py determinism-audit --strict --json` | 0, `ok=true`, 15 phép kiểm. |
| `passed` | `python scripts/tl.py doc-claims-check --strict --json` | 0, `ok=true`, 133 tệp, 0 cờ cứng, `layers_skipped={}`. |
| `passed` | `python -B` nạp `.claude/dev/ci_dang_ky_test.py` qua `runpy.run_path` rồi gọi `loi_ruff_ci()` | 0, `RUFF_CONTRACT 3 []`. |
| `failed` lint gốc, `passed` tiêu chí delta | `python -m ruff check --no-cache --select F --output-format json` trên `scripts/tl.py` và trên bốn tệp Python đổi, hai cây base và head | Ruff 0.15.15, rc 1 mỗi lượt. Tập chẩn đoán theo tệp/mã/thông điệp trùng nhau, 12 trên facade và 4804 trên nhóm bốn tệp ở mỗi cây. `llm_route.py` và `llm_route_test.py` đều 0 chẩn đoán. Delta 0. |
| `failed` | `python scripts/tl.py --selftest` ở head và base, qua wrapper offline | Rc 1 mỗi cây. Head **1776/1792**, base **1774/1790**. Hai ca `r1604_*` đều `[OK]`. Hai cây có cùng 16 dòng `[FAIL]`, `diff -u <scratch>/head-selftest-failures.txt <scratch>/base-selftest-failures.txt` rc 0. |
| `skipped` | Gate trong bảng | 0 gate báo skipped. |
| `not_run` | GitHub CI, Windows native, LIVE, model thật, quét lại 558 văn bản | Phạm vi offline được giao. |
| `not_measured` | Remote HEAD sau freeze, model/effort phục vụ, rc cuối và SHA-256 stdout launcher | Metadata launcher còn `dang_chay` khi đọc. |

SHA-256 các hiện vật chính trong scratch.

| Tệp | SHA-256 |
|---|---|
| `start-baseline.diff` | `7c17c8ee8b2c913423a2c20518559852a14032d3817fd6b6035164d0dc622129` |
| `start-remediation.diff` | `7f6d227f63ffed842eaf7bc1c2ab18d570053a8f0a5fd83a5330e77350b151fb` |
| `start-numstat` | `e5e1677a899018210aa0cad23cf70de05a64ae57e32b8e7890a95cfbea12a320` |
| `llm_route_test.log` | `325f70c58b43ae162dda2a6b77af3c814bd1eb6bf7986042eb8a659c8dc2db61` |
| `mutations.log` | `9ca0cb35556b353bc7626047d1625e79e68d52bdaa68df42b847136d3c34d82d` |
| `probe-head.log` | `0603e323564685c728f08ace3b97b970e8b715248e9473b41577631ab8133512` |
| `probe-prev.log` | `cd1beb3d1160e4e276ecffdc4d9e3d439ccc19cd2d3839493a41bec877395e0d` |
| `probe-base.log` | `b971aebf478b016775f745269798ee258e09a6403699485184266f77e7751a4f` |
| `edge-head.log` | `27557e74ec3df41eac9f934b886971dacc5a8dc19af14e4ae00719298bd66864` |
| `proof.log` | `28a3d07737acc079137d5e03170d8fea64f19910aa4f6e07b05c319d840e43a6` |
| `head-selftest.log` | `022ec3c73db793f8c6dcec1eba27221464bd73e768ea55abba964bc0413b6318` |
| `base-selftest.log` | `c8fad1bb1e520d24ebabf9bae90c44a36b79b4732b3b8ad30518f58d43104662` |
| `head-selftest-failures.txt` | `61125ed4f043f6355a08df7821247b7dfb6bd28b9ba394026196c3c0c6904eb5` |

Đầu/cuối phiên xác minh HEAD/tree, diff tracked, index, untracked và ignored. `.codex/` là thư mục ignored có sẵn và rỗng. Delta checkout quan sát được là `.review/VERDICT.md`. Hai snapshot chỉ chứng minh delta quan sát được tại hai mốc.

## Tổng kết finding

| Mức | Số finding |
|---|---:|
| P0 | 0 |
| P1 | 0 |
| P2 | 2 |
| P3 | 0 |
| **Tổng** | **2** |

## Trọng tâm đã kiểm và chưa thấy lỗi trong các đối chứng

- Hai token riêng ngoài ngoặc ở các dạng `gồm … là` và `gồm …, là` chặn trước stub. Từ nối nằm trong một cặp ngoặc kép thẳng/cong hoặc ngoặc tròn được bỏ qua. Các mẫu `: Là`, `,bao gồm:` và `bao\tgồm` đạt với bản chép đúng. Dấu hai chấm đứng trước phần chữ không mở từ nối bị chặn. Mẫu thô có nhãn nội dòng sau dạng từ nối mới tiếp tục bị chặn.
- Bỏ một cặp ngoặc kép bọc trọn thuật ngữ đạt khi ruột khớp nguồn. Đổi `Hồ sơ loại A` thành `Hồ sơ loại B` trả rc 5, `[1]`. Ngoặc lồng cùng kiểu và guillemet bị bộ đọc DOCX chặn trước stub.
- Thân NFD được đưa vào prompt ở dạng NFC và bản chép NFC đạt trên ba đường. Tiêu đề NFD đọc đúng trên TXT và DOCX. Quét các code point Unicode 15.1.0 thấy năm ánh xạ một ký tự ngoài danh sách vào trong là U+037E → `;`, U+0387 → `·`, U+1FEF → U+0060, U+212A → `K` và U+212B → `Å`. Không ánh xạ nào tạo ngoặc, dấu hai chấm, dấu phẩy, chữ số hay dấu kết khoản thô. Mẫu U+037E được đưa thành `;` nhất quán ở prompt và phép so.
- Tiền kiểm chặn nguồn thô mơ hồ, ký tự vô hình ngoài danh sách, và nháy lửng đứng rời. Mẫu `Investigator’s` đạt. DOCX có chữ điểm chỉ gồm `?` bị chặn, chữ điểm `1.5.` đạt. Ca ngân sách bắt đúng lý do vượt trần khi toàn bộ ký tự thuộc danh sách cho phép.

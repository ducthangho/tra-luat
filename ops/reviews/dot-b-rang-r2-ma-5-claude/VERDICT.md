VERDICT: approve · reviewed_sha: e972cc04361c02c586a50448b5c9ddb763ade537

# Review mã lượt 5/5 (lượt xác nhận, không đổi mã) — packet `dot-b-rang` r2 g4 (#1570)

Reviewer độc lập, chỉ đọc. `<rv5>` dưới đây là thư mục review của lượt này (nơi có `PROMPT.md`, `dau-vao/`, `out/`). Mọi tệp tôi
tạo nằm dưới `<rv5>/out/`. Clone không bị sửa (mục 1).

**Kết luận.** Không có finding. HEAD, cây và bytes tệp test đúng là thứ lượt 4 đã approve. Errata của đặc tả chỉ tách dòng khai
`revision`, không đổi yêu cầu nào. Bộ test đầy đủ chạy một lần trên HEAD: rc 0, bốn cặp `N/N` đều hai số bằng nhau. Không kết
luận nào về mã trong verdict lượt 4 sai đi trên HEAD. `approve` phủ phần review mã của đúng SHA này trên base `0587d3c`; các phần
tôi không đo được nêu ở mục 5.

## 1. HEAD, bytes tệp test, cây sạch: ĐẠT (`<rv5>/out/danh_tinh.log`, `<rv5>/out/clone_sau_chay.log`)

| Phép kiểm | Kết quả đo |
|---|---|
| `git rev-parse HEAD` / `HEAD^{tree}` | `e972cc04361c02c586a50448b5c9ddb763ade537` / `f69103a3b9c0191da019a5633f68f24e8f6ee2d5` (tree trùng `head_tree` của handoff) |
| Base | `HEAD~3` = `git merge-base HEAD 0587d3c` = `origin/master` của clone = `0587d3c5656ab32fd494bb92cd9d0db3a1475193`; 3 commit (`a59bbce`, `c1d8f03`, `e972cc0`); clone không nông, `core.abbrev` 7 |
| `git diff --name-status 0587d3c...HEAD` | `M ops/land_evidence_nguon_test.py`: một tệp |
| `git diff --numstat 0587d3c...HEAD` | `169 0 ops/land_evidence_nguon_test.py` |
| `git diff --check 0587d3c...HEAD` | rc 0 |
| `sha256sum ops/land_evidence_nguon_test.py` | `c99d9627e2824d193685a90c38145cb208fbd90a6a513caa6301792822f69072` ở cây làm việc và ở `git show HEAD:`; blob `60a21633…8c61` ở `HEAD`, cây làm việc và `ung-vien-g2` |
| Cây sạch, trước và sau lượt chạy | `git status --porcelain --ignored --untracked-files=all` chỉ có `!! .claude/.packet_state/session-start.ran`; `git diff --quiet`, `git diff --cached --quiet`, `git diff --quiet HEAD --` đều rc 0 |
| Sau lượt chạy | Không tệp nào trong clone mới hơn mốc tôi đặt trước khi chạy (`find . -newer <rv5>/out/moc-truoc-chay`, trừ `.git/objects`); không có `__pycache__` hay `.pyc`; `.git/index` giữ mtime 2026-12-10T14:33:25Z; thư mục tạm của lượt chạy (`<rv5>/out/tmp/run1`) rỗng |

Hai điều khai cho đủ:

- `session-start.ran` (tệp bị ignore) do hook phiên ghi lúc 00:00:25Z, trước lệnh đầu tiên của tôi; mtime thư mục gốc clone cũng là
  thời điểm ấy.
- Thư mục `.git` có mtime 00:01:23Z, trùng lúc tôi gọi `git status` và `git diff --quiet` lần đầu. Tôi suy từ thời điểm rằng đó là
  khoá index tuỳ chọn của git (tạo rồi xoá `index.lock`); bytes `.git/index` không đổi. Từ đó tôi chạy git với
  `GIT_OPTIONAL_LOCKS=0`.

## 2. Errata của đặc tả chỉ đổi dòng khai `revision`: ĐẠT (`<rv5>/out/spec_diff.log`)

Băm hai tệp: gốc `698c93fd436db1a2f1109727cd080e5bab4f7cd856c58496f227cc0ca618a470`, errata
`8a1d90d8d9ed7a30f9de4df7903a9ba1696267d4b45829108e9ff5650a94c42c`, khớp đề bài. Toàn bộ `diff` (rc 1):

```
10,11c10,12
< - revision: 2 (thay r1, sha256 `ed6778213a8e325489d548d67d01e9d3c019e5d8c79cb8f4871e97ffb732f029`, blob `6f6bd693`,
<   commit `590fcfb` trên nhánh `ops/dot-b-rang-lease`).
---
> - revision: 2
> - Thay r1: sha256 `ed6778213a8e325489d548d67d01e9d3c019e5d8c79cb8f4871e97ffb732f029`, blob `6f6bd693`,
>   commit `590fcfb` trên nhánh `ops/dot-b-rang-lease`.
```

| Phép kiểm | Kết quả |
|---|---|
| Dòng 1–9 của hai tệp | cùng sha256 `250d32be…8a21` (ba dòng khai ADR, tiêu đề H1, `packet_id`) |
| Gốc từ dòng 12, errata từ dòng 13 | cùng 164 dòng, cùng sha256 `86aa5275…4cb6` |
| Đảo errata về gốc bằng hai phép thay, mỗi neo xuất hiện đúng một lần | ra đúng bytes gốc, sha256 `698c93fd…a470` |
| So theo từ (2368 và 2369 từ) | đúng hai chỗ khác: `(thay r1,` thành `- Thay r1:`, và dấu `).` cuối chú thích thành `.` |
| Giá trị khai | `packet_id: dot-b-rang` và `revision` bằng 2 ở cả hai bản; ba dữ kiện của chú thích (sha256 `ed677821…f029`, blob `6f6bd693`, commit `590fcfb` trên `ops/dot-b-rang-lease`) giữ nguyên |

Không yêu cầu nào đổi: §1 tới §8 nằm trọn trong phần đuôi trùng từng byte. Mọi tiêu chí lượt 4 dùng (§2.1–§2.5, bảng P1–P4 của
§3, hợp đồng đầu ra và ngưỡng thời gian §4, tám bước §5, §6, write set và trần 420 dòng §7) vì thế còn nguyên văn.

Errata đạt đúng mục đích nó khai. Tôi chép phép kiểm ngữ pháp danh tính của `_spec_merge` (`.claude/dev/packet_loop.py:3509–3533`)
vào `<rv5>/out/scripts/k1_ngu_phap.py` và áp lên văn bản thô của hai tệp: bản gốc dừng ở dòng 10 với đúng thông điệp trong
`kiem-merge-truoc.txt` (`spec identity declaration sai grammar`); bản errata qua, cho `packet_id=dot-b-rang`, `revision=2`. Đây là
bản chép của biểu thức chính quy, không phải cổng thật: không có lease, không gọi git.

## 3. Bộ test đầy đủ trên HEAD, đúng một lượt: ĐẠT (`<rv5>/out/run1.stdout`, `run1.stderr`, `run1.rc`, `run1.truoc.log`)

```
$ git rev-parse HEAD; sha256sum ops/land_evidence_nguon_test.py
e972cc04361c02c586a50448b5c9ddb763ade537
c99d9627e2824d193685a90c38145cb208fbd90a6a513caa6301792822f69072  ops/land_evidence_nguon_test.py
$ env -u LAND_EVIDENCE_NGUON_MA -u GATE_OUTPUT_DOI_CHIEU_MA TMPDIR=<rv5>/out/tmp/run1 PYTHONDONTWRITEBYTECODE=1 \
    python3 -B ops/land_evidence_nguon_test.py
WAVE C: ID 12 · CA 12/12 · DOT BIEN 14/14
TONG: DAT
CA: 44/44 dat
DOT BIEN: 145/145 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
--- stderr (0 byte)
rc=0 wall=349s (2026-12-11T00:01:30Z tới 00:07:19Z)
```

Bằng chứng dương: bốn cặp `N/N` đều hai số bằng nhau và lớn hơn 0 (12/12, 14/14, 44/44, 145/145); sáu dòng hợp đồng §4 đủ và
đúng thứ tự; không dòng `[…]` cảnh báo nào. stdout có sha256 `88849222…2b99` và khớp biểu thức consumer `MOI` ở
`.claude/dev/ci_dang_ky_test.py:74` với nhóm bắt `44`, `44`, `145`. Sáu dòng này trùng từng dòng với mục 3.1 của lượt 4;
`buoc_5_1.head` của handoff khai cùng số (44/44, 145/145). Hai biến môi trường mà bộ test dùng để trỏ module khác đều không được
đặt. Python 3.13.18, PyYAML 6.0.3, Linux. Con số 349 giây không phải mẫu thời gian của §4.

Tôi không gọi tệp test thêm lần nào khác, kể cả dạng `--mot-ca`.

## 4. Verdict lượt 4 đối chiếu với HEAD: không kết luận nào về mã sai đi (`<rv5>/out/doi_chieu_luot4.log`)

Tệp `VERDICT-luot4.md` tôi nhận có sha256 `b6054e4a6902def13b1db8e116023962248213caa8734c34e93ffff5cc3de32d`, trùng từng byte với
`../out/VERDICT.md` cạnh clone (đầu ra gốc của lượt 4) và trùng `verdict_sha256` của lượt 4 trong `handoff-g3.yaml`. Tôi đã đọc
trọn. Các phép rẻ được đo lại; các phép đắt (luật 9 trên 5 ID, vi sai 58 ID, răng R4-02 11 biến thể) không lặp lại, vì bytes của
tệp test, module B, bộ quét và cặp A mà chúng phụ thuộc không đổi.

| Điều lượt 4 khai | Đo lại ở lượt này | Kết quả |
|---|---|---|
| §0 danh tính, base, blob tệp test | mục 1 | trùng |
| §0 module B `47db3cf8…6691`, bộ quét `1b3e4a9e…c0c`, test B của base `f4731a60…ef29`; cặp A `4507d4a9…bedf`, `ddff3b95…4688` | `sha256sum` và `git show <commit>:<tệp> \| sha256sum` ở `24d624a`, `0587d3c`, `HEAD` | trùng; module B và bộ quét giống nhau ở cả ba commit |
| §1 `git range-diff 24d624a..6e16e0f 0587d3c..HEAD` | chạy lại | ba cặp `=`, rc 0 |
| §1 `patch-id --stable` | chạy lại | ba cặp trùng: `8b4e64cc…`, `ffaeddfe…`, `b18106cf…` |
| §1 patch cũ và patch mới, bỏ dòng `index` | chạy lại | 0 dòng khác |
| §1 giữa hai base: 102 commit, 379 tệp dưới `ops/`; cặp A `81 19` và `636 59`; cặp B và bộ quét rỗng | chạy lại | trùng |
| §2.1 c41–c44 chỉ dùng module câm | đọc `:182–328`: `db_cli` gọi `cay()` với `doi_chieu` mặc định `L8_CAM`; c44 dùng module câm riêng | đúng |
| §2.1 chốt `:1138`, P1–P4 `:1208–1219` | đọc mã | chốt so `set(vu_tru[:128])` với `{chr(i) for i in range(128)}`, dựng độc lập với `vu_tru` (§2.1 đặc tả); P1–P3 đòi rc 3, 0 ô và tiền tố `DO:<c37>:mien_ascii:`; P4 đòi rc 0 và 648 ô |
| §2.2 module B chạm cặp A ở `ops/land_evidence_nguon.py:470–496` | `grep -n` | số dòng đúng: `:470` nạp module, `:476` `kiem_ho_so`, `:481`, `:487` `is not None`, `:490` `kiem_v4`, `:496` |
| §2.3 consumer: 791 tệp ở `24d624a`, 793 ở `0587d3c`; 91 tệp `.py` ở cả hai | `git grep -l -I -E 'land_evidence_nguon\|land-evidence-nguon' <commit> -- .` | trùng; hai tệp mới đúng là hai bản ghi của PR #1605; trên `HEAD` vẫn 793 và 91 |
| §3.1 lượt chạy đầy đủ | mục 3 | sáu dòng trùng |
| §4 các dòng thêm có `subprocess` ở `:184`, `:235`, `:292`, `:303` | `git diff -U0` và `grep -n` | đúng bốn dòng ấy |
| §7.1 neo bộ quét gồm năm khoá, không khoá nào băm cặp A (`quet_dot_bien.py:305–313`) | đọc mã | đúng |

Những chỗ trong verdict lượt 4 nay đã khác, không chỗ nào thuộc mã:

1. **Tiêu đề "lượt 4/4 (lời gọi cuối)".** Đề bài nói chủ kho đã nâng trần lên 5 cho đúng lượt này. Tôi không xác minh được quyết
   định ấy (cấm mạng).
2. **Đặc tả.** Lượt 4 neo bản `698c93fd…a470`; nay có errata `8a1d90d8…c42c`. Tiêu chí không đổi (mục 2).
3. **Mục 6 "chưa đo được".** `handoff-g3.yaml` khai phiên điều phối đã đo đủ, và số khai khớp điều lượt 4 đòi: vế head 637 `GIET`
   và 58 `SONG`, 58 ấy là đúng 21 `TUONG_DUONG` + 37 `NGOAI_HOP_DONG`; vế base 508/172/15 như §1.2 đặc tả; 0 `GIET` sang hạng
   khác. Số học của bảng chuyển hạng đóng: 508 + 114 + 15 + 58 = 695 và 114 + 15 = 129. Selftest 1792/1792 hai vế; thời gian
   trung vị +3,631 giây và mẫu lớn nhất +10,098 giây, trong ngưỡng §4; §5.2 82/82 và 247/247 hai vế; ruff delta 0; Windows M3
   6/6 lượt rc 0 trên `0587d3c` và `e972cc0`. Tôi chỉ kiểm tính nhất quán của các con số này, không đo lại.
4. **Bảng lớp, slug `ky-vong-duong-dan-khong-chinh-tac`.** Phần `chua_do_duoc: Windows gốc` nay có số đo Windows của phiên điều
   phối (ứng viên `CA 44/44`). Reviewer vẫn chưa đo Windows.
5. **Ghi nhận 7.1 và 7.3.** Handoff khai đã dùng tệp `--ra` mới và mang số đo của base mới.

## 5. Bảng lớp và phần không phủ

Lượt này: **0 finding mới, 0 lớp có finding mở, 0 biểu hiện mở.** Sáu slug của các lượt trước giữ trạng thái đóng như bảng mục 5
của lượt 4; tôi không mở lại và không thêm lớp nào.

Chưa đo được, verdict này không thay:

1. **Cổng K1 thật với lease mới.** `_spec_merge` so sha256 của blob đặc tả với `spec_hash` của lease (`packet_loop.py:3492`),
   trước cả phép kiểm ngữ pháp. `handoff-g3.yaml` ghi `generation: 3` và `spec_hash: 698c93fd…a470`, tức bản gốc. Lease của
   generation 4 không nằm trong đầu vào của tôi, và blob errata không có trong clone. Nếu lease mà cổng đọc chưa mang
   `8a1d90d8…c42c`, K1 sẽ dừng ở phép so băm ấy.
2. **Quyết định nâng trần 4 lên 5** và trạng thái từ xa (master hiện tại, head của PR #1665): không gọi mạng.
3. **Các số đo của phiên điều phối** trong `handoff-g3.yaml` (luật 9 đủ 695, selftest, thời gian, §5.2, ruff, Windows M3, M9).
4. **Windows:** container Linux.

Ghi nhận khác, không tính finding:

1. Bảng đề bài ghi băm verdict lượt 4 là `b6054e4a…e5711`. Băm thật của tệp kết thúc bằng `…5cc3de32d`. Tệp trùng từng byte với
   đầu ra gốc của lượt 4 và với băm đủ 64 ký tự trong handoff, nên tôi coi đây là lỗi chép phần đuôi trong đề bài.
2. Tôi không sửa tệp nào trong clone, không commit, không push, không gọi mạng hay agent khác, không chạy `scripts/tl.py`, không
   đọc secrets.

KET_LUAN: approve

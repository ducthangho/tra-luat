# wp1683 r2 g1 · Review mã độc lập lượt 2

**approve** cho mã tại `255a84157fc01c887472a6d509cba09cd2ca3442`. Có **0 P0, 0 P1, 0 P2 và 1 P3 mở**. R1-F1 đã đóng. P3 mới R2-F1 nằm ở lời giải thích về khôi phục môi trường. Thời điểm kết luận `2026-12-13T04:28:27Z`.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu** bằng chứng đóng R2-F1 hoặc miễn P3 của chủ kho neo đúng SHA, kết quả Windows local M3, đối chiếu PR head, CI PR đủ các mốc, N9 trên đúng head, review connector và xử lý finding của nó, biên nhận review đúng SHA và chủ kho duyệt SHA theo M7/E5. Đây là review offline trước push theo M12.

| Mục | Nguồn kiểm tại chỗ |
|---|---|
| Kho · lớp | `ducthangho/tra-luat` · `sensitive` · lease `origin/ops/wp1683-lease:ops/leases/wp1683-r2-g1-claude.yaml` |
| reviewed_sha H · detached HEAD | `255a84157fc01c887472a6d509cba09cd2ca3442` |
| tree(H) | `01f330921422d3da31d22303810837a91fae72f3` |
| P · cha của H · mã lượt 1 | `fd16ac698b907df76946af7924a3b98e8831a027` |
| B · cha của P · base và origin/master cục bộ | `cabcfffeb99c25bfeb84e0bb2eed031b98f0bd92` |
| Đặc tả r2 | `a132550680cca52b5cb76da49cfee90495923766:ops/specs/wp1683.md` · blob `02b78a2e34005dfd86259fffeb6b312410df768a` |
| SHA-256 đã kiểm trước khi đọc SPEC.md | `1473abec446b329e5984ed0e48e76e17e3862384e66010d0a6377d9d9c86584b` |
| Cây N1 | `00ae2ca75691212bb57000accc40c33a6993c93a` |
| Executor theo lease | `claude/claude`, `claude_code`, `machine/local`, `session_015GtxrZLX6kapqVuph5gZeM`. Chưa xác thực độc lập runtime của executor. |
| Reviewer | `openai/codex`, phiên Codex độc lập, Bash cục bộ qua API, gói `runs/192f4ac6/prompt.snapshot`. Sandbox `workspace-write`, mạng hạn chế. Model và effort phục vụ từng request, ID phiên ngoài gói, rc và băm stdout của launcher là `KHONG_DO_DUOC`. Mức đích `cross_approved` cần biên nhận §8.1. |

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Nguồn và finding | class_slug | Nhãn | Bằng chứng tự đo trên H |
|---|---|---|---|
| `luot-1/ma-1.json` · P · R1-F1 · P3 | `khoi-phuc-moi-truong-thieu-khi-loi-ghi` | **ĐÃ VÁ THẬT** | 3/3 lỗi đặt không để lệch biến nào, `wc17` đạt 3/3. 3/3 lỗi trả chỉ còn biến bị từ chối. Cả sáu đều báo `HONG`, rc 4. Sau lỗi đặt `GIT_DIR`, `m37` lại giết đúng ca. |

Quy ước G là `ops/gate_output_doi_chieu.py` và T là `ops/gate_output_doi_chieu_test.py`. Ở T:2596–2600 và 2636–2640, mỗi lần gán có một callback đã giữ tên và giá trị cũ. `None` được trả bằng xoá, chuỗi rỗng được gán lại. `ExitStack` chạy các callback theo thứ tự ngược ngay cả khi có lỗi. Tiêu chí của lượt 1 ở `luot-1/VERDICT.md:76` là báo lỗi và vẫn thử trả các biến khác khi một thao tác trả bị từ chối. H đáp ứng cả hai vế.

### Tiêm lỗi và đối chứng

Đo trong hai bản sao riêng. `P` lấy từ `git archive HEAD^`, kèm bản sao `.git` để đọc các commit cố định. Khi kiểm bản P dùng `git diff --exit-code HEAD^ -- "$T" "$G" ops/ci_provenance.py ops/danh_gia_gate.py`, vì HEAD của bản sao lịch sử trỏ H. H lấy bằng `cp -a cay-kho "$D/H"`. So T với blob của mỗi phiên bản bằng `git show "$obj:$T" | cmp - "$T"`, rc 0 cho cả hai. Các lệnh dưới đây chạy từ gốc giao việc, `D=$PWD/out/do`. Ban đầu PATH dùng được, hai biến Git vắng.

```bash
for r in P H; do
  sed -n '44,70p' luot-1/VERDICT.md | (cd "$D/$r" && python3 -B -)
done
```

Đây là nguyên văn đoạn Python lượt 1, SHA-256 `556a819e9baa3edb3a692bafd652d91918ba304b1deb5b0b5df65ed77eaa6b08`. Chương trình rc 0 mỗi bản. Hook đếm `os.putenv` và `os.unsetenv` theo tên biến, ném một `OSError` đúng lần chỉ định. Mỗi ô ghi **các biến còn lệch ngay khi wx05 trả về**, trước khi trình đo tự dọn. Cả 12 lần wx05 đều trả `4 HONG:wx05_bam_byte_nguyen_trang:OSError: loi thu`.

| Lần ghi gặp lỗi | P | H | rc wc17 tiếp theo P → H |
|---|---|---|---|
| 1 · đặt PATH | ∅ | ∅ | 0 → 0 |
| 1 · đặt GIT_DIR | PATH | ∅ | 4 → 0 |
| 1 · đặt GIT_WORK_TREE | PATH, GIT_DIR | ∅ | 4 → 0 |
| 2 · trả PATH | cả ba | PATH | 4 → 4 |
| 2 · trả GIT_DIR | GIT_DIR, GIT_WORK_TREE | GIT_DIR | 4 → 4 |
| 2 · trả GIT_WORK_TREE | GIT_WORK_TREE | GIT_WORK_TREE | 4 → 4 |

Ba dòng trả đo thêm wc17 bằng cách gọi `t.chay_ca("wc17_bam_phu")` ngay sau wx05. Trong bộ đầy đủ, Wave C chạy trước wx05. Để đo phần chạy sau wx05, tôi gọi trong cùng tiến trình `t._XANH.clear()` rồi `t.chay_dot_bien(*next(d for d in t.DOT_BIEN if d[0].startswith("m37_")))`, ghi rc của `chay_con` trước khi trả môi trường. Trình đo Python rc 0.

| Điều kiện | rc ca gốc / đột biến của m37 | Kết quả |
|---|---|---|
| P, lỗi đặt GIT_DIR | 4 / không chạy | `HONG:a102_ca_kho_tai_base:FileNotFoundError` do PATH rỗng |
| H, lỗi đặt GIT_DIR | 0 / 3 | `GIET DO:a102_ca_kho_tai_base:cả kho tại base: 66 tệp` |
| H, lỗi trả PATH, GIT_DIR, GIT_WORK_TREE lần lượt | 4, 3, 3 / đều không chạy | Cả ba bị xếp `HONG` vì ca gốc hỏng. PATH rỗng làm mất lệnh git. Từng biến Git còn sai làm git trả 128. |
| P và H, môi trường đã trả đúng | 0 / 3 mỗi bản | `GIET` đúng a102 |

### Quét cả lớp

Chạy `git diff -U0 HEAD^^...HEAD`, `rg -n 'os\.environ|putenv|tempfile\.tempdir|patch\.|finally:|setattr|redirect_|callback' "$G" "$T"` và duyệt `ast.walk(ast.parse(...))` cho gán thuộc tính, chỉ mục, thao tác sửa và hoàn nguyên ở cả hai tệp, rc 0. Đối chiếu định nghĩa hàm bằng `ast.dump` giữa B và H.

- G chỉ thêm phần tử tập hợp. Trong diff, toàn bộ ghi rồi trả trạng thái tiến trình tập trung ở `wx05` và `_tra_bien`. Các lệnh con dùng `env=dict(os.environ, …)`. Hai tệp tạm LF, CRLF nằm trong `TemporaryDirectory`.
- Đã kiểm các điểm cũ của T gồm `tam` và `tam_rieng` (41–61), `ntfs` (1623–1632), `w10` (1755–1764), `w20` (1909–1913), `w29` (2062–2093), các khối `patch.object`, `patch.dict` và chuyển hướng luồng. Không điểm nào trong số này đổi từ B. Việc định cấu hình luồng lúc nạp và cache của giàn có từ trước.
- `python3 -B -` gọi `t.chay_ca` lần lượt cho w02, w10, w20, w28, w29, wc17, wx03–05 và so trạng thái trước/sau. 9/9 rc 0, không lệch môi trường, thư mục tạm, hàm hệ thống được thay, `MODULE_SEP` hoặc luồng. Ném `ValueError` trong thân từng khối `ntfs`, `an_so`, `listdir_loi`, `tam_rieng` cũng trả đúng 4/4. Trình đo rc 0.

| Đo mở rộng trên bản sao bằng `python3 -B -` | rc | Quan sát |
|---|---|---|
| `itertools.product((None, "", "gia_tri_cu"), repeat=3)`, bọc `t.bam_byte`, lần lượt không lỗi hoặc ném `OSError` ở một trong bốn lần gọi | trình 0, ca 0 × 27 và 4 × 108 | 135/135 trả đúng cả ba biến và `tempfile.tempdir`. Các thư mục thử đều được dọn. |
| Cùng 27 trạng thái, hook trên từng biến ở lần ghi 1–4, gồm cả tệp thứ hai | trình 0, ca 4 × 324 | 162 lỗi đặt không để lệch biến. 162 lỗi trả không làm lệch biến khác. Từng lượt khôi phục đúng `tempfile.tempdir`. |
| Từ nền ban đầu, từ chối đồng thời từng cặp hoặc cả ba khi trả ở tệp 1 rồi tệp 2 | trình 0, ca 4 × 8 | Mọi lần trả đã đăng ký đều được thử. Tập biến sai đúng bằng tập bị từ chối. |
| Bọc `type(os.environ).__setitem__` để ghi xong rồi mới ném một lần cho từng biến. Đối chứng chuyển đăng ký callback xuống sau gán, vẫn giữ giá trị cũ | trình 0, ca 4 × 6 | H giữ đúng 3/3. Bản đảo thứ tự để sai chính biến vừa ghi 3/3. |

## Finding mới

### R2-F1 · P3 · `chu-thich-khoi-phuc-vuot-bao-dam`

**T:2634–2635, `wx05_bam_byte_nguyen_trang`.** Chú thích mới kết luận “không biến nào bị bỏ lại sai sau ca này”. Khi từ chối lần ghi PATH thứ hai, phép đo trên H in `2 PATH 4 HONG:wx05_bam_byte_nguyen_trang:OSError: loi thu ['PATH']`. Cả wc17 và ca gốc của m37 mất lệnh git. Hai biến Git cũng có phản chứng riêng ở bảng trên. Người đọc có thể dựa vào câu này để tiếp tục dùng môi trường sau khi dọn dẹp thất bại. Mức P3 vì phát biểu sai ở chú thích, còn chương trình báo lỗi rõ và không tính nhầm đột biến đạt.

- **Phạm vi và cách sửa.** Đọc toàn bộ chú thích và docstring thêm từ B và từ P bằng `git diff -U0`, tìm thêm `rg -n 'không biến nào|khôi phục|trả lại|trả về như cũ|ExitStack|sau ca|hoàn nguyên' "$G" "$T"`, rc 0. Chỉ cặp dòng trên hứa quá mức về lỗi trả. Thu hẹp câu đó để nêu rằng mọi callback đã đăng ký vẫn được thử, thao tác bị từ chối có thể để lại chính biến ấy sai và ca báo lỗi.
- **Kiểm đóng và rủi ro.** Đọc lại chú thích với sáu kết quả tiêm lỗi, đặc biệt lần 2 của từng biến. Trên bản sao H có lịch sử, bỏ riêng hai dòng bằng `b"".join(lines[:2633]+lines[2635:])` với `lines=T.read_bytes().splitlines(True)`. So `ast.dump(ast.parse(...))` và chạy lại đoạn lượt 1 trước/sau đều cho kết quả giống nhau, rc 0. Phép so ban đầu trên bản không có Git không dùng được cho wc17, đã đo lại cả hai vế với Git. Thay đổi chú thích không có đột biến hành vi tương ứng. Đối chứng đảo thứ tự callback ở trên kiểm cơ chế. Tránh nuốt ngoại lệ dọn dẹp vì có thể làm ca xanh khi môi trường sai.

## Bảng lớp · ADR-0068 Q1, INV-12 và ADR-0069 Q5

| class_slug | Nguồn, ID và biểu hiện | Trạng thái, mức cao nhất còn mở | Cơ chế và kiểm đóng |
|---|---|---|---|
| `khoi-phuc-moi-truong-thieu-khi-loi-ghi` | Mã 1 · P · R1-F1 · 2 biểu hiện, gián đoạn lúc đặt và bỏ qua biến khác lúc trả | Đóng trên H · không còn ID mở | Đăng ký trước từng lần gán, trả độc lập. Sáu lỗi cũ, wc17, m37 và ma trận mở rộng xác nhận. |
| `chu-thich-khoi-phuc-vuot-bao-dam` | Mã 2 · H · R2-F1 · 1 phát biểu sai ở T:2635 | Mở · P3 | Nêu đúng giới hạn của thao tác trả, so lời mô tả với phép đo khi từ chối từng biến. |

Lượt này xét 2 lớp, đóng 1 và mở mới 1. Có 1 finding hiện hành với 1 biểu hiện. R1-F1 xét việc bỏ qua các thao tác còn lại. R2-F1 xét lời hứa về kết quả của chính thao tác bị từ chối. Không có lỗi thực thi mới cùng cơ chế với R1-F1.

- Hội tụ mã 1 → 2 đạt **1/1 = 100%** theo §12. Không có hai chuyển tiếp thấp. Theo ADR-0069 Q4, hai lượt mã đều `approve` nên không tăng số lần xuất hiện để tính ngưỡng lớp lặp.
- Đây là vòng vá riêng P3 và số lớp P3 mở **1 → 1**. Theo M1 và hàng checkpoint của ADR-0067, phiên giữ việc dừng vòng vá P3, xét lại cách làm và ghi `xet_lai_cach_lam`. K5 tại `.claude/dev/packet_loop.py:3896–3898` vẫn đòi miễn của chủ kho cho P3 chưa đóng. Không tự miễn hoặc ghi sổ ngoài gói offline. Nếu thay SHA, cần review lại.

## Bảng phép đo độc lập

Linux · Python 3.13.18 · Git 2.43.0 · `core.abbrev=7` · `core.autocrlf=false`. Lệnh Git mặc định tại `cay-kho/`. Đặt `GIT_OPTIONAL_LOCKS=0`, `PYTHONDONTWRITEBYTECODE=1`, `TMPDIR`, `TMP`, `TEMP` và cache dưới `out/`. Bỏ `GATE_OUTPUT_DOI_CHIEU_MA`, `WP1473_C_SINH`, `GIT_DIR`, `GIT_WORK_TREE` khi đo nền. Các bản sao B, P, bản H dùng cho N3/N4/N11 và cây N1 được dựng bằng `git archive "$ref" | tar -xf - -C "$dir"`, rc 0. Các phép cần lịch sử dùng bản sao có Git như đã ghi.

```bash
G=ops/gate_output_doi_chieu.py
T=ops/gate_output_doi_chieu_test.py
```

| Mục và lệnh | rc | Kết quả |
|---|---:|---|
| `sha256sum SPEC.md` tại gốc, `git show a132550:ops/specs/wp1683.md \| sha256sum` | 0, 0 | Trùng băm ghi ở đầu và trong lease r2 g1. |
| `git rev-parse HEAD HEAD^{tree} HEAD^ HEAD^^ origin/master 00ae2ca a132550 a132550:ops/specs/wp1683.md` · `git rev-parse --is-shallow-repository` | 0 | Đúng các OID ở bảng nguồn, lịch sử đầy đủ. |
| N7 · `git diff --name-only HEAD^^...HEAD` · `git diff --numstat HEAD^^...HEAD` · `git diff --check HEAD^^...HEAD` | 0 | Đúng G +1/−0 và T +78/−0. Tổng 2 tệp, +79 dưới trần. `lease_publish._tinh_lop_tu_write_set([G,T])` trả `sensitive`, rc 0. |
| `git diff HEAD^^...HEAD \| cmp - ../diff.patch` · cùng phép cho `HEAD^...HEAD` với `diff-tu-luot-1.patch` và `--numstat` B…H với `numstat.txt` | 0 từng lệnh | Khớp cả ba. Riêng P…H chỉ T +13/−9. |
| N8 · `python3 -m ruff --version` · `python3 -m ruff check --select F "$G" "$T"` tại B và H | 0, 0, 0 | Ruff 0.15.15, `All checks passed!` cả hai, F 0 → 0, delta 0. |
| Hợp đồng cài Ruff CI riêng · `python3 -B -c 'import sys; sys.path.insert(0,".claude/dev"); import ci_dang_ky_test as c; print(c.loi_ruff_ci())'` | 0, 0 | B và H cùng `([], 3)`. |
| T1–T3 · `git rev-list --first-parent 0acf8ce..HEAD -- ops/ci_provenance.py` · `git show "$ref:ops/ci_provenance.py" \| sha256sum` tại 0acf8ce, 32fda8a, HEAD · `sha256sum ops/{ci_provenance,danh_gia_gate}.py` | 0 | Một lần đổi tại `32fda8a7e636ea21a04825069238cc3963128816`. Ba băm collector lần lượt C0, C1, C1. Đĩa H có C1 và S. |
| M4 · `git ls-files --eol -- ops/{ci_provenance,danh_gia_gate}.py` | 0 | Cả hai `i/lf w/lf attr/text=auto eol=lf`. |

```text
C0 = c1345d987ea511d08f2321e6286c93e899cad8a4f8f695e4a9bb58d8eb6d0cfd
C1 = 7a66625d38416a16a83abdcc644311e52cece82313230d6c5225468e59d151ac
S  = 1b32989c74f2eb6e3d793956ed84be294fc2724248a72c7982a328aa2679f41f
```

**Phạm vi E5.** Quét `BO_SINH`, chuỗi 64 hex và các chỗ dùng SHA-256 trong G. Hai tệp ghim trong lớp `allowlist-ghim-bam-tep-khac-khong-canh-head` được kiểm tại T:2604–2613. Tập ở G:36–39 bằng đúng {C0, C1}, S giữ nhãn v4. G:198–205 nay chấp nhận C1 làm `ci_provenance_sha256` cho hồ sơ v4. Không đổi phần còn lại của K1–K8. Gate không đọc lại log thật. Chưa quét các module khác theo §11 đặc tả.

### N1 · Hồ sơ thật trên 00ae2ca

Tại bản sao cây N1, chỉ đổi G. Dòng đầu tệp đánh giá ghi S, `provenance.yaml:2594` ghi C1. Mỗi lần chạy cùng lệnh K dưới đây.

```bash
python3 ops/gate_output_doi_chieu.py kiem-tep ops/land/pr1679-wp1627-provenance/danh-gia-gate-output-48988380214.txt --provenance ops/land/pr1679-wp1627-provenance
```

| Chuẩn bị rồi chạy K | rc chuẩn bị / K | Dòng đầu |
|---|---:|---|
| `cmp "$D/B/$G" "$G"` trên cây 00ae2ca nguyên trạng | 0 / 3 | `not_measured … v4_phu_thuoc_la` |
| `git -C "$D/H" show "HEAD:$G" > "$G"` và so blob | 0 / 0 | `passed ops/land/pr1679-wp1627-provenance/danh-gia-gate-output-48988380214.txt -` |
| `sed '/^    "7a66625d38416a16a83abdcc644311e52cece82313230d6c5225468e59d151ac",/d' "$D/H/$G" > "$G"` và so B | 0 / 3 | `not_measured … v4_phu_thuoc_la` |

### N2, N5, N6 · Đăng ký và phân hạng

| Lệnh tại H | rc | Kết quả |
|---|---:|---|
| `python3 -B "$T" --mot-ca wx03_bam_phu_head` | 0 | Đạt, dòng trống |
| `python3 -B "$T" --mot-ca wx04_bam_sinh_head` | 0 | Đạt, dòng trống |
| `python3 -B "$T" --mot-ca wx05_bam_byte_nguyen_trang` | 0 | Đạt, dòng trống |
| `python3 -B "$T" --mot-ca wc17_bam_phu` | 0 | Đạt, dòng trống |
| `python3 -B "$T" --wave-c` | 0 | `WAVE C: ID 16 · CA 16/16 · DOT BIEN 17/17`, `TONG: DAT` |
| `python3 -B "$T"` trên bản sao H có Git | 0 | Wave C như trên, `CA: 83/83 dat`, `DOT BIEN: 247/247 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (2 dot bien)`, `TONG: DAT` |
| `sed '$d' EVIDENCE-full-suite.txt \| cmp - "$D/full.out"` tại gốc và `sha256sum "$D/full.out"` | 0 | Bỏ dòng rc riêng, khớp 205 byte, stderr rỗng. Băm `5e08445a532937ebb229433a619cac34a6c58bb3f641b34213602c2bc64bcb25`. |
| `ci_dang_ky_test.bang_chung_xanh(out, c.MOI[T])` theo mẫu ở dòng 78 | 0 | True trên kết quả thật. Đổi riêng 82/83, 246/247 hoặc tự kiểm DO đều False. |

Trong bản sao H, `python3 -B -` nạp `gate_output_doi_chieu_test as t` từ `ops`, gọi `t.kiem_id_hai_tep()` rồi `t.chay_dot_bien(*d)` cho từng dòng dưới của `t.bien_doi_c()`, bọc `t.chay_con` để đọc rc. Trình đo rc 0. Mỗi neo và tiền tố đích khớp đúng một lần. C.x01 nằm ở tệp đối ứng, C.x02–04 ở T:2661–2663. wx05 chạy ngoài Wave C.

| Đột biến | rc gốc / con | Phân hạng và đối chứng |
|---|---:|---|
| `wx03_bo_bam_head` · thay C1 bằng 64 ký tự e | 0 / 3 | `GIET DO:wx03_bam_phu_head:sha256 ops/ci_provenance.py = 7a66625d…`. wx04 và wc17 đều 0. |
| `wx04_bo_bam_sinh_head` · thay S bằng 64 ký tự d, giữ v4 | 0 / 3 | `GIET DO:wx04_bam_sinh_head:sha256 ops/danh_gia_gate.py = 1b32989c…`. wx03 và wc17 đều 0. Đổi riêng nhãn S thành v3 cũng cho wx04 rc 3, wx05 rc 3, wx03 rc 0. |
| `wc17_bo_bam_phu` · thay C0 | 0 / 3 | `GIET DO:wc17_bam_phu:{'c1345d98…'}`. wx03 và wx04 đều 0. Hàm wc17 giữ nguyên từ B. |
| `wc01_bo_v4`, `wc16_bo_bam_sinh` | 0 / 3 mỗi ca | `GIET` đúng wc01 và wc16. |

### N3, N4, N10, N11 · Đọc byte trên bản sao H không có Git

Chạy `python3 -B "$T" --mot-ca "$ten"` riêng cho từng tên đầy đủ ở bảng trên. Mỗi lần chỉ đổi một tệp, trả lại byte gốc trong `finally`. So lại cả bốn tệp bằng `cmp` với H đều rc 0. Với `p=Path("ops")/ten_tep`, `b=p.read_bytes()`, cột rc ghi theo thứ tự **ca HEAD của tệp đổi / ca HEAD còn lại / wx05**.

| Lệnh áp lần lượt cho collector và bộ sinh | rc mỗi bộ | Kết quả chính |
|---|---:|---|
| N3 · `p.write_bytes(b+b'# wp1683\n')` | 3 / 0 / 3 | `DO:wx03_bam_phu_head:…a38e8638…`, `DO:wx04_bam_sinh_head:…7ab555d7…`. wx05 bắt sai băm LF của đúng tệp. |
| N4 · `p.rename(p.with_suffix(".off"))` | 3 / 0 / 3 | `DO:wx03_bam_phu_head:KHÔNG ĐO ĐƯỢC` hoặc `DO:wx04_bam_sinh_head:KHÔNG ĐO ĐƯỢC`. wx05 cũng báo thiếu đúng fixture. |
| M4 · `p.write_bytes(b.replace(b'\n',b'\r\n'))` | 3 / 0 / 3 | Sai băm CRLF lần lượt `1fac050e…` và `c092153c…`. wx05 bắt fixture không phải LF thuần. |

**N10.** Bọc `t.bam_byte` như phép đo 27 trạng thái bên trên, so `p.read_bytes()`, `hashlib.sha256` và kết quả `thuoc` trong từng lượt. Cả bốn lần đọc đúng thứ tự LF/CRLF cho hai thư mục riêng. Collector 70.758/71.888 byte và bộ sinh 11.713/11.950 byte đều cho thành viên True/False. Khi đọc, PATH rỗng, cả hai đường Git không tồn tại. Dùng `patch.object(tempfile,"TemporaryDirectory",...)` thêm cấp giữa, đặt `.git` lần lượt tại thư mục thử, cấp giữa, gốc `tam()` rồi bỏ hẳn, wx05 trả 3, 3, 3, 0. Ba ca đỏ đều báo `có .git trên đường`.

**N11.** Trong T, xác nhận đúng một neo `return hashlib.sha256(p.read_bytes()).hexdigest()` ở dòng 2580. Dùng `t.write_bytes(original.replace(neo, thay))` với từng dòng sau, độc lập, rồi chạy `python3 -B "$T" --mot-ca wx05_bam_byte_nguyen_trang`.

```python
# N11a
return hashlib.sha256(p.read_text(encoding="utf-8").encode()).hexdigest()
# N11b
return hashlib.sha256(subprocess.run(["git", "hash-object", str(p)], capture_output=True, check=True).stdout).hexdigest()
```

| Ca | rc | Dòng đo |
|---|---:|---|
| N11a | 3 | `DO:wx05_bam_byte_nguyen_trang:ci_provenance.py: bản CRLF phải ra băm byte của chính nó, khác LF, không thuộc danh sách` |
| N11b | 3 | `DO:wx05_bam_byte_nguyen_trang:KHÔNG ĐO ĐƯỢC /tmp/claude-0/s/551469343454/scratchpad/rv-ma-2/out/do/tam/godc_tam_vf1fftly/godc_bam_y3kicykt/lf: [Errno 2] No such file or directory: 'git'` |
| N11c · nguyên trạng trước và sau | 0 từng ca | wx05, wx03, wx04 đều xanh. Riêng N11a trên hai tệp LF, wx03 và wx04 cũng xanh. |

## Windows M3 · required

Đo `git diff --name-only HEAD^^...HEAD` và `git diff -U0 HEAD^^...HEAD`, lọc dòng thêm bỏ tiêu đề `+++` rồi tìm từng chuỗi bước 2 bằng Python. Chạy lại cho P…H. Lệnh và bộ lọc rc 0, kết quả lần lượt `M3 79 []` và `M3 13 []`.

1. Hai tệp mã thuộc làn thường. Cây lưu trữ chỉ dùng để đo N1.
2. Không khớp đuôi hoặc vùng bắt buộc. Không dòng mới nào chứa `os.name`, `sys.platform`, `platform.system`, `subprocess`, `encoding=`, `os.sep` hay `pathlib`. Đếm `^windows: required` trong đặc tả bằng awk được 0, rc 0. Đột biến tay ngoài diff.
3. Hai tệp Python trong `ops/` đều ngoài nhóm miễn.
4. **Reviewer chốt `required`.** wx05 thay và trả PATH cùng hai biến Git, phân giải đường dẫn tạm và kiểm tra byte LF/CRLF. T:41–49 ghi tiền lệ WinError 206. Chưa có phép đo các thao tác ấy trên máy Windows của chủ kho. Cần so B/H cùng máy trong cùng lệnh, đủ test ID và kết quả theo M3.

## Giới hạn và kiểm tra đầu cuối

- **N9 / M9 chưa đo, chưa đạt.** Cả hai đường dẫn thuộc diện `full_mutant_audit`. Sau push cần `ci-dot-bien-du.yml` thành công trên H và mọi job thành công. Windows, CI PR, connector và cổng trước push `scripts/tl.py --selftest` là `not_run` trong lượt review này. Không push, không gọi GitHub.
- `git status --porcelain=v1 --ignored --untracked-files=all`, `git diff --exit-code`, `git diff --cached --exit-code`, `git rev-parse HEAD HEAD^{tree} HEAD^` và `sha256sum .git/index` đều rc 0. Trạng thái rỗng, H/tree/P không đổi, index cùng băm `5b90d5f8139819f3c7b8142a52f3aa35eef3a3b7cdf1c11f2562b7ee8bea46d6`.
- Trước và sau các phép thử, với từng cây `cay-kho`, `kho.git` chạy `find "$root" -type f -print0 | sort -z | xargs -0 sha256sum | sha256sum` và `find "$root" -printf '%m %y %p %l\0' | sort -z | sha256sum`. Hai bản tổng hợp khớp theo `cmp`, rc 0, SHA-256 `d7677e013520c23bcd81ba5ca36b1a07e20340cd923518ada245a33bb9b3340e`. Phép này chỉ so hai mốc, không phát hiện ghi rồi hoàn nguyên giữa chúng. Tệp tạm và cache của phép đo nằm dưới `out/`.

KET_LUAN: approve

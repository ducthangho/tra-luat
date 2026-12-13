# wp1683 r2 g1 · Review mã độc lập lượt 3

**approve** trên `362a5135d5a05457722fb2e0d404bfc01063fd7d`. Có **0 P0, 0 P1, 0 P2 và 1 P3 mở**. R2-F1 còn ở lời giải thích về `PATH`. AST của hai tệp trùng với lượt 2. Thời điểm kết luận `2026-12-13T04:40:45Z`.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu** bằng chứng đóng R2-F1 hoặc miễn P3 của chủ kho trên đúng SHA, biên nhận review độc lập, Windows local M3, đối chiếu PR head, đủ các mốc CI PR, N9, review connector kèm xử lý finding và chủ kho duyệt SHA theo M7/E5. Đây là lượt offline trước push theo M12.

| Mốc | Giá trị đã đối chiếu |
|---|---|
| Kho và lớp | `ducthangho/tra-luat` · `sensitive` · lease `origin/ops/wp1683-lease:ops/leases/wp1683-r2-g1-claude.yaml` |
| H · reviewed_sha · detached HEAD | `362a5135d5a05457722fb2e0d404bfc01063fd7d` |
| tree(H) | `26871d6d2f3bc2a162b4b5b483d039b547209c0e` |
| P · H^ · lượt 2 | `255a84157fc01c887472a6d509cba09cd2ca3442` |
| A · H^^ · lượt 1 | `fd16ac698b907df76946af7924a3b98e8831a027` |
| B · H^^^ · base · origin/master cục bộ | `cabcfffeb99c25bfeb84e0bb2eed031b98f0bd92` |
| Đặc tả r2 của lease | `a132550680cca52b5cb76da49cfee90495923766:ops/specs/wp1683.md` · blob `02b78a2e34005dfd86259fffeb6b312410df768a` |
| SHA-256 của `SPEC.md` và blob | `1473abec446b329e5984ed0e48e76e17e3862384e66010d0a6377d9d9c86584b` |

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Nguồn và ID | class_slug | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| `luot-truoc/ma-2.json` và `luot-truoc/VERDICT-2.md` · P · R2-F1 · P3 | `chu-thich-khoi-phuc-vuot-bao-dam` | **VÁ SINH LỖI MỚI** | H đã bỏ câu “không biến nào bị bỏ lại sai”. Câu thay thế tại `ops/gate_output_doi_chieu_test.py:2635–2636` khẳng định biến bị từ chối trả luôn “còn sai”. Trong 162 lần từ chối trả đơn trên H, 144 lần đúng như mô tả, 18 lần không biến nào lệch. Cả 162 lần đều `HONG`, rc 4. |

**R2-F1 · P3 mang sang.** Câu mới mô tả đúng thứ tự đăng ký, việc thử các callback còn lại và tín hiệu lỗi. Riêng kết luận về giá trị cuối của biến đã đảo từ một khẳng định tuyệt đối sang khẳng định ngược lại. Khi `PATH` ban đầu là `""`, giá trị tạm cũng là `""`. Từ chối gán lại `""` để nguyên giá trị đúng. Đây là tình huống câu cũ mô tả đúng và câu mới mô tả sai. Sai lệch nằm ở chú thích, cùng vị trí và nguyên nhân với R2-F1. Mức P3 vì người đọc có thể chẩn đoán nhầm trạng thái sau lỗi, trong khi chương trình vẫn báo lỗi rõ.

**Cách đóng.** Tại dòng 2636, đổi “còn sai” thành “có thể còn sai”. Giữ cảnh báo `HONG` và không dựa vào môi trường sau lỗi. Chạy lại đối chứng `PATH` rỗng và có giá trị, kiểm cả hai lượt trả của cả ba biến. Trên bản sao, tôi đã thử `before.replace('# còn sai'.encode(), '# có thể còn sai'.encode())` đúng một chỗ. AST bằng nhau và `cmp` kết quả 24 phép thử dưới đây trả 0. Sửa lời giải thích không cần đổi cơ chế dọn dẹp. Nuốt ngoại lệ lúc trả sẽ có nguy cơ cho ca qua khi môi trường đã lệch.

### Tái hiện và đối chứng

Đặt `G=ops/gate_output_doi_chieu.py`, `T=ops/gate_output_doi_chieu_test.py`. Trên từng bản sao A, P, H, tôi dựng lại phép đo theo `luot-truoc/VERDICT-2.md` bằng `sys.addaudithook`, đếm chung `os.putenv` và `os.unsetenv` cho từng tên biến. Gói chỉ có JSON của lượt 1 nên tôi dùng mô tả ở lượt 2 và chạy trực tiếp mã A. Đếm trong mỗi lần gọi `wx05`. Lần ghi 1 và 2 là đặt và trả cho collector. Lần ghi 3 và 4 là đặt và trả cho bộ sinh. Như vậy lần trả thứ hai cũng được kiểm riêng.

Ban đầu `PATH` dùng được, hai biến Git vắng. Bảng ghi tập biến lệch **ngay sau wx05**, trước khi trình đo dọn. Ký hiệu Pth, D, W lần lượt là `PATH`, `GIT_DIR`, `GIT_WORK_TREE`. Từng hàng cho cùng kết quả ở cả hai tệp. Ở cả 36 lần tiêm lỗi, wx05 trả `4 HONG:wx05_bam_byte_nguyen_trang:OSError: loi thu`. Không tiêm lỗi, cả ba bản đều trả 0, không lệch biến.

| Lần ghi trên biến bị từ chối | A | P | H | rc `wc17_bam_phu` ngay sau đó, A → P → H |
|---|---|---|---|---|
| 1 hoặc 3 · đặt Pth | ∅ | ∅ | ∅ | 0 → 0 → 0 |
| 1 hoặc 3 · đặt D | Pth | ∅ | ∅ | 4 → 0 → 0 |
| 1 hoặc 3 · đặt W | Pth, D | ∅ | ∅ | 4 → 0 → 0 |
| 2 hoặc 4 · trả Pth | Pth, D, W | Pth | Pth | 4 → 4 → 4 |
| 2 hoặc 4 · trả D | D, W | D | D | 4 → 4 → 4 |
| 2 hoặc 4 · trả W | W | W | W | 4 → 4 → 4 |

Ở H, khi đã đặt đủ ba biến, dù từ chối trả biến nào, vết gọi vẫn có đủ W → D → Pth. Khi đặt lỗi giữa chừng, `ExitStack` chỉ thử các callback đã đăng ký. Với biến ban đầu vắng và đặt không thành, `pop(k, None)` có thể không cần gọi `unsetenv`. Đã kiểm riêng bằng cách bọc `_tra_bien`.

| Phép đo bằng `python3 -B -` trên bản sao | rc trình đo / ca | Kết quả |
|---|---|---|
| Hook trên A, P, H như bảng trên, rồi `t.chay_ca("wc17_bam_phu")` | 0 mỗi bản / như bảng | Bản ghi stdout gồm vết gọi và kết quả P, H khớp theo `cmp`, rc 0. |
| P và H, `itertools.product((None, "", "gia_tri_cu"), repeat=3)` × 3 biến × 4 lần ghi | 0 / 324 ca rc 4 mỗi bản | 162 lỗi đặt đều trả đúng. Trong 162 lỗi trả, 108 lỗi của hai biến Git và 36 lỗi PATH để lệch đúng biến đó. **9 ở lần 2 và 9 ở lần 4** có PATH vốn rỗng, tập lệch ∅. Không lần nào làm lệch biến khác. |
| P và H, cùng 27 trạng thái, không lỗi hoặc bọc `bam_byte` ném `OSError` ở từng lần đọc 1–4 | 0 / 27 ca rc 0 và 108 ca rc 4 mỗi bản | Đủ 135 lần trả đúng môi trường và `tempfile.tempdir`, thư mục thử đã dọn. |
| P và H, nền thông thường, từ chối từng cặp hoặc cả ba lần trả ở mỗi tệp | 0 / 8 ca rc 4 mỗi bản | Mỗi lần đều thử đủ ba thao tác trả, tập lệch đúng bằng tập bị từ chối. |
| H, từ chối cả đặt lẫn trả trên cùng biến đã có giá trị, từng tệp | 0 / 6 ca rc 4 | Lệnh đặt chưa đổi giá trị, lệnh trả cũng thất bại. Cả ba biến vẫn khớp ban đầu. |
| H, chạy con bằng `sys.executable` để đọc môi trường kế thừa sau lỗi trả PATH ở lần 2 và 4 | 0 / wx05 4, con 0 | Tiến trình con nhận PATH rỗng, cả hai biến Git vắng ở cả hai nền. Chỉ nền PATH vốn khác rỗng bị lệch. |
| `t._XANH.clear()` rồi `t.chay_dot_bien(*next(d for d in t.DOT_BIEN if d[0].startswith("m37_")))` trong cùng tiến trình sau wx05 | 0 mỗi bản / ca gốc và đột biến | Không lỗi, cả A/P/H `GIET` đúng a102 (0/3). Sau lỗi đặt GIT_DIR, A `HONG` (gốc 4), P và H `GIET` (0/3). Sau lỗi trả lần ghi 2 của Pth, D, W ở H, ca gốc lần lượt 4, 3, 3. Cả ba `HONG`, chưa chạy đột biến. |

Đoạn tái hiện 24 ca sau chạy bằng `python3 -B -` tại bản sao H, bỏ `GIT_DIR` và `GIT_WORK_TREE` trước khi chạy. Trình đo rc 0. Hai dòng `False PATH 2 4 []` và `False PATH 4 4 []` đối chứng với `True PATH 2 4 ['PATH']` và `True PATH 4 4 ['PATH']`.

```python
import os, sys
sys.path.insert(0, "ops")
import gate_output_doi_chieu_test as t
keys = ("PATH", "GIT_DIR", "GIT_WORK_TREE")
def values():
    return tuple(os.environ.get(k) for k in keys)
def hook(event, args):
    global count
    if event in ("os.putenv", "os.unsetenv") and os.fsdecode(args[0]) == key:
        count += 1
        if count == n:
            raise OSError("loi thu")
key = None
path = os.environ["PATH"]
sys.addaudithook(hook)
for initial in (path, ""):
    os.environ["PATH"] = initial
    for name in keys:
        for n in (1, 2, 3, 4):
            before = values()
            key, count = name, 0
            try:
                rc, msg = t.chay_ca("wx05_bam_byte_nguyen_trang")
                after = values()
                assert count >= n and rc == 4 and msg.startswith("HONG:")
                diff = [k for k, a, b in zip(keys, before, after) if a != b]
                print(bool(initial), name, n, rc, diff)
            finally:
                key = None
                for k, v in zip(keys, before):
                    if v is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = v
os.environ["PATH"] = path
```

## Finding mới

Không có finding độc lập mới mang ID `R3-Fn`. Biểu hiện trong câu thay thế được tính một lần dưới R2-F1 theo ADR-0069 Q5.

## Bảng lớp · INV-12

| class_slug | Nguồn và biểu hiện | ID hiện hành | Trạng thái và mức cao nhất còn mở | Cách vá chung và kiểm đóng |
|---|---|---|---|---|
| `chu-thich-khoi-phuc-vuot-bao-dam` | Mã 2 · P → mã 3 · H. Một phát biểu tại T:2635–2636 | R2-F1 | Mở · P3 | Chỉ khẳng định thao tác được thử, kết quả trả có thể sai. Đối chiếu trạng thái đầu trùng và khác giá trị tạm, cả lần ghi 2 và 4. |

Có 1 lớp mở, 1 finding, 1 biểu hiện, 0 lớp mới và 0 lớp tái mở. R1-F1 (`khoi-phuc-moi-truong-thieu-khi-loi-ghi`) đã đóng ở lượt 2. Các phép thử A/P/H không cho thấy tái phát nên lớp đó không vào bảng Q5 lượt này.

- Hội tụ theo §12, cùng loại `ma`, lượt 1 → 2 đạt 1/1 và lượt 2 → 3 đạt 0/1. Chưa có hai chuyển tiếp liên tiếp dưới 50%. Ba verdict mã đều `approve` nên không cộng lần xuất hiện theo ADR-0069 Q4. Hai bản ghi `dac_ta` ở ref đặc tả không có slug này.
- **Dừng vòng vá riêng P3 để xét lại cách làm.** Số lớp P3 mở 1 → 1. Theo M1 và hàng checkpoint ADR-0067, phiên giữ việc ghi `xet_lai_cach_lam`. Tại H, K5 của `.claude/dev/packet_loop.py:3895–3898` vẫn đòi miễn P3 của chủ kho nếu chưa đóng. Không tự miễn, không ghi sổ ngoài gói. Đổi SHA thì phải review lại.

## Quét cả lớp trên diff

Tôi đối chiếu số dòng được thêm từ `git diff -U0` với `tokenize.COMMENT` và vị trí docstring từ `ast.walk` trên cả G và T, rồi đọc từng câu với mã và phép thử. Đã tìm thêm `rg -n 'không biến nào|khôi phục|trả lại|trả về như cũ|ExitStack|sau ca|hoàn nguyên|lệnh trả|os\.environ' "$G" "$T"`, rc 0. B…H có 7 dòng chú thích và 2 docstring. P…H chỉ có ba dòng chú thích trong hàng cuối.

| Vị trí | Phát biểu và kết quả kiểm |
|---|---|
| G:38, T:2574 | Hai nơi cùng ghi nguồn băm collector. `git show 32fda8a:ops/ci_provenance.py` cho C1. Đây là merge #1679 của wp1627. |
| T:2572–2573 | Tiêu chí là thành viên danh sách trên cây được chạy. N3 làm đỏ cho cả hai băm lạ. Đối chứng `git show 0acf8ce:ops/ci_provenance.py > ops/ci_provenance.py` trên bản sao cho wx03/04/05 cùng rc 0 vì C0 vẫn được phép theo M1. Đọc “để lần đổi … ĐỎ” trong điều kiện băm chưa được phép ở ngay vế trước. |
| T:2578 | `bam_byte` chỉ dùng `read_bytes()` và SHA-256. N4 đo lỗi đọc, N10–N11 phân biệt LF, CRLF và việc gọi Git. |
| T:2617 | Kiểm trực tiếp bốn lần đọc của wx05 cùng đường dẫn và môi trường trong lúc đọc. N10 đúng cho cả hai tệp. |
| T:2634–2636 | Đã đối chiếu cả nhánh gán lại, xoá biến, từng tệp và nhiều thao tác trả cùng lỗi. Còn đúng một phát biểu vượt bằng chứng, R2-F1. |

Trong hai tệp, nơi mới thay đổi môi trường tiến trình là T:2596–2600, 2637–2641. T:46,55 nói về `tempfile.tempdir`. Các chỗ truyền `env=dict(os.environ, …)` chỉ đặt môi trường cho tiến trình con. Các dòng cũ T:8,86 về `bang()` đã có ở B cùng một chỗ ném trực tiếp `TinHieuChotCa`. Khi đánh giá lỗi đọc ở H tôi dựa vào đường ném thực tế T:2582,2624 và cách phân hạng T:2380–2389.

## Bảng phép đo độc lập

Linux, Python 3.13.18, Git 2.43.0, `core.abbrev=7`, `core.autocrlf=false`. Các lệnh đọc Git dùng `GIT_OPTIONAL_LOCKS=0`. Bản sao, tệp tạm và cache nằm trong `D` tạo bằng `tempfile.TemporaryDirectory` dưới `out/`. Đặt `PYTHONDONTWRITEBYTECODE=1`, `RUFF_NO_CACHE=true`, bỏ `GATE_OUTPUT_DOI_CHIEU_MA`, `WP1473_C_SINH`, `GIT_DIR` và `GIT_WORK_TREE` khi đo nền. Các biến H, P, A, B là SHA ở bảng đầu.

| Lệnh và phạm vi | rc | Kết quả |
|---|---:|---|
| `sha256sum SPEC.md` và `git show a132550:ops/specs/wp1683.md \| cmp - ../SPEC.md` từ đúng gốc tương ứng | 0 | Khớp lease r2 g1. Dùng blob đã đóng băng trên nhánh đặc tả. |
| `git rev-parse HEAD HEAD^{tree} HEAD^ HEAD^^ HEAD^^^ origin/master`, `git rev-parse --is-shallow-repository`, `git branch --show-current` | 0 | Đúng bảng đầu, `false`, tên nhánh trống. |
| `git diff "$B...$H" \| cmp - ../diff.patch` và `git diff "$P...$H" \| cmp - ../diff-tu-luot-2.patch` | 0, 0 | Khớp từng byte. |
| N7 · `git diff --name-only`, `git diff --numstat`, `git diff --check` với từng khoảng trên | 0 | B…H đúng G +1/−0 và T +79/−0, tổng 2 tệp và 80 dòng thêm, trong trần 6/450. P…H chỉ T +3/−2. |
| `python3 -B -` gọi `lease_publish._tinh_lop_tu_write_set([G,T])` và băm JSON thu gọn của tên tệp đã casefold, sắp thứ tự | 0 | `sensitive`, băm `72a283a2e6469c1b681dd82050b95fa2a5f7c0ce64d7a5bde6d514eddc79daa0` khớp lease. |
| `cp -a cay-kho "$D/H"`, `git archive "$ref" ops \| tar -xf - -C "$dir"` ở B, A, P và H không Git. A, P chép thêm `.git` từ bản H và `git diff --exit-code "$ref" -- "$G" "$T" ops/ci_provenance.py ops/danh_gia_gate.py` | 0 | Bản chạy đủ có lịch sử đúng H. Trên A, P so tệp với ref tương ứng vì HEAD của thư mục Git chép sang vẫn trỏ H. |
| `python3 -B -` so `ast.dump(ast.parse(b, type_comments=True), include_attributes=False)` và cặp loại, nội dung token sau khi bỏ `COMMENT`, `NL` | 0 | P = H ở cả G (4.631 token) và T (34.301). G trùng byte. T trùng byte sau khi bỏ dòng 2634–2635 ở P và 2634–2636 ở H. SHA-256 bản dump T ở cả hai là `d1a33db75e16f25b1125a4ad35dc172cf99eeb816365d36409e31bd904ea276d`. |
| N8 · `python3 -B -m ruff --version` và `python3 -m ruff check --select F "$G" "$T"` tại B, P, H | 0 từng lệnh | Ruff 0.15.15. Cả ba in `All checks passed!`, F = 0, delta B → H và P → H đều 0. |
| Hợp đồng cài và kiểm phiên bản Ruff trong CI · `python3 -B -c 'import sys; sys.path.insert(0,".claude/dev"); import ci_dang_ky_test as c; print(c.loi_ruff_ci())'` tại B, H | 0, 0 | Cùng `([], 3)`. B có thêm `.claude/dev` và `.github/workflows` lấy bằng `git archive`. |
| `git rev-list --first-parent 0acf8ce..HEAD -- ops/ci_provenance.py` và `git show "$ref:ops/ci_provenance.py" \| sha256sum` tại 0acf8ce, 32fda8a, H | 0 | Duy nhất `32fda8a7e636ea21a04825069238cc3963128816`. Băm theo thứ tự C0, C1, C1. |
| `sha256sum ops/{ci_provenance,danh_gia_gate}.py`, `git ls-files --eol -- ops/{ci_provenance,danh_gia_gate}.py` | 0 | C1, S. Cả hai `i/lf w/lf attr/text=auto eol=lf`. |

```text
C0 = c1345d987ea511d08f2321e6286c93e899cad8a4f8f695e4a9bb58d8eb6d0cfd
C1 = 7a66625d38416a16a83abdcc644311e52cece82313230d6c5225468e59d151ac
S  = 1b32989c74f2eb6e3d793956ed84be294fc2724248a72c7982a328aa2679f41f
```

**E5 và phạm vi cấp quyền.** G:36–39 có đúng {C0, C1}. G:198–205 chấp nhận thêm C1 ở trường `ci_provenance_sha256` của hồ sơ v4. S vẫn là khoá v4. Qua quét `BO_SINH`, các băm và nơi dùng SHA-256 trong G, hai tệp được ghim của lớp `allowlist-ghim-bam-tep-khac-khong-canh-head` đều có ca kiểm HEAD. Phần còn lại của K1–K8 không đổi. Cổng không đọc lại log thật. Chưa quét module khác theo §11 đặc tả.

### N1 · Hồ sơ thật

Dựng cây `00ae2ca75691212bb57000accc40c33a6993c93a` bằng `git archive 00ae2ca | tar -xf - -C "$D/N1"`, rc 0. Đầu tệp đánh giá ghi S, `provenance.yaml:2594` ghi C1. Lệnh K chạy trong cây này ở cả ba trạng thái.

```bash
python3 ops/gate_output_doi_chieu.py kiem-tep ops/land/pr1679-wp1627-provenance/danh-gia-gate-output-48988380214.txt --provenance ops/land/pr1679-wp1627-provenance
```

| Chuẩn bị và chạy K | rc chuẩn bị / K | Dòng đầu |
|---|---|---|
| Nguyên trạng, `cmp "$D/B/$G" "$G"` | 0 / 3 | `not_measured … v4_phu_thuoc_la` |
| `git -C "$D/H" show "HEAD:$G" > "$G"`, so lại với H | 0 / 0 | `passed ops/land/pr1679-wp1627-provenance/danh-gia-gate-output-48988380214.txt -` |
| `sed '/^    "7a66625d38416a16a83abdcc644311e52cece82313230d6c5225468e59d151ac",/d' "$D/H/$G" > "$G"`, so lại với B | 0 / 3 | `not_measured … v4_phu_thuoc_la` |

### N2, N5, N6 · Chạy trên bản sao H có Git

| Lệnh | rc | Kết quả |
|---|---:|---|
| `python3 -B ops/gate_output_doi_chieu_test.py --wave-c` | 0 | `WAVE C: ID 16 · CA 16/16 · DOT BIEN 17/17`, `TONG: DAT` |
| `python3 -B ops/gate_output_doi_chieu_test.py --mot-ca wx03_bam_phu_head` | 0 | Đạt, dòng trống |
| `python3 -B ops/gate_output_doi_chieu_test.py --mot-ca wx04_bam_sinh_head` | 0 | Đạt, dòng trống |
| `python3 -B ops/gate_output_doi_chieu_test.py --mot-ca wx05_bam_byte_nguyen_trang` | 0 | Đạt, dòng trống. wx05 chạy riêng ngoài Wave C. |
| `python3 -B "$T" --mot-ca wc17_bam_phu` | 0 | Đạt. So `ast.get_source_segment` của wc17 giữa B và H thấy nguyên văn. |
| `python3 -B "$T"` | 0 | Wave C như trên, `CA: 83/83 dat`, `DOT BIEN: 247/247 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (2 dot bien)`, `TONG: DAT` |
| `sha256sum "$D/full.out"` và `python3 -B -` gọi `ci_dang_ky_test.bang_chung_xanh(txt,c.MOI[T])` | 0 | stdout 205 byte, SHA-256 `5e08445a532937ebb229433a619cac34a6c58bb3f641b34213602c2bc64bcb25`, stderr rỗng. Mẫu dòng 78 nhận kết quả thật. Đổi riêng thành 82/83, 246/247 hay tự kiểm DO đều bị từ chối. |

`python3 -B -` nạp `gate_output_doi_chieu_test as t`, gọi `t.kiem_id_hai_tep()` và `t.chay_dot_bien(*d)` từ `t.bien_doi_c()`, ghi rc qua `t.chay_con`. Trình đo rc 0. C.x03 và C.x04 không trùng ID. Mỗi neo khớp đúng một lần.

| Đột biến | rc gốc / con | Phân hạng và đối chứng |
|---|---|---|
| `wx03_bo_bam_head` thay C1 bằng 64 chữ e | 0 / 3 | `GIET DO:wx03_bam_phu_head:sha256 ops/ci_provenance.py = 7a66625d…`. wx04, wc17 cùng 0. |
| `wx04_bo_bam_sinh_head` thay S bằng 64 chữ d, giữ nhãn v4 | 0 / 3 | `GIET DO:wx04_bam_sinh_head:sha256 ops/danh_gia_gate.py = 1b32989c…`. wx03, wc17 cùng 0. Chỉ đổi nhãn S thành v3 cũng cho wx04, wx05 cùng 3. |
| `wc17_bo_bam_phu` thay C0 | 0 / 3 | `GIET DO:wc17_bam_phu:…c1345d98…`. wx03, wx04, wx05 cùng 0. |
| `wc01_bo_v4`, `wc16_bo_bam_sinh` | 0 / 3 mỗi ca | `GIET` đúng wc01, wc16. |

### N3, N4, N10, N11 · Bản sao không có Git

Tại `$D/thu`, đặt `GIT_CEILING_DIRECTORIES` đến `out/`. `git rev-parse --show-toplevel` trả 128 như dự kiến. Lần kiểm thiết lập đầu đã dừng trước khi chạy ca vì xét cả `.git` của workspace phía trên `out/`. Đã kiểm lại tới biên `out/` và kiểm riêng đường tới gốc tạm như N10.

Chạy `python3 -B "$T" --mot-ca "$ten"` cho từng tên đầy đủ ở trên, mỗi lần chỉ đổi một tệp. Với `p` lần lượt là `Path("ops/ci_provenance.py")` và `Path("ops/danh_gia_gate.py")`, `b=p.read_bytes()`. Trình Python rc 0. Khôi phục trong `finally`, `cmp` cả bốn tệp với H cùng rc 0.

| Thao tác | rc ca đích / ca HEAD kia / wx05 cho mỗi tệp | Kết quả |
|---|---|---|
| N3 · `p.write_bytes(b+b'# wp1683\n')` | 3 / 0 / 3 | `DO:wx03_bam_phu_head:…a38e8638…` và `DO:wx04_bam_sinh_head:…7ab555d7…`. |
| N4 · `p.rename(p.with_suffix('.off'))` | 3 / 0 / 3 | `DO:wx03_bam_phu_head:KHÔNG ĐO ĐƯỢC` và `DO:wx04_bam_sinh_head:KHÔNG ĐO ĐƯỢC` kèm đúng tệp thiếu. |
| M4 · `p.write_bytes(b.replace(b'\n', b'\r\n'))` | 3 / 0 / 3 | Băm đổi thành `1fac050e…` và `c092153c…`. wx05 bắt fixture không phải LF thuần. |

**N10.** Dùng `python3 -B -`, bọc `bam_byte` và cho `subprocess.Popen` ném lỗi nếu được gọi. Trình đo và wx05 cùng rc 0. Hai thư mục riêng, bốn lần băm đúng byte. LF/CRLF lần lượt 70.758/71.888 byte ở collector và 11.713/11.950 byte ở bộ sinh. Cả hai cặp đều có kết quả thành viên True/False. Khi đọc, PATH rỗng, hai đường Git không tồn tại. Dùng `patch.object(tempfile, "TemporaryDirectory", …)` chèn `.git` ở thư mục thử, cấp giữa, gốc `tam()` rồi bỏ hẳn. wx05 lần lượt rc 3, 3, 3, 0. Ba lần đầu cùng báo `có .git trên đường`.

**N11.** Trên bản sao, dùng `test.write_bytes(src.replace(anchor,new))` với `test=Path("ops/gate_output_doi_chieu_test.py")`, `src=test.read_bytes()` và neo duy nhất `return hashlib.sha256(p.read_bytes()).hexdigest()`. Hai dòng thay lần lượt, độc lập, rồi chạy `python3 -B "$T" --mot-ca wx05_bam_byte_nguyen_trang`.

```python
return hashlib.sha256(p.read_text(encoding="utf-8").encode()).hexdigest()
return hashlib.sha256(subprocess.run(["git", "hash-object", str(p)], capture_output=True, check=True).stdout).hexdigest()
```

| Biến thể | rc | Dòng đo |
|---|---:|---|
| N11a · qua văn bản | 3 | `DO:wx05_bam_byte_nguyen_trang:ci_provenance.py: bản CRLF phải ra băm byte của chính nó, khác LF, không thuộc danh sách` |
| N11b · gọi Git | 3 | `DO:wx05_bam_byte_nguyen_trang:KHÔNG ĐO ĐƯỢC /tmp/claude-0/s/551469343454/scratchpad/rv-ma-3/out/do-kgpsog5w/tam/godc_tam_qdce9wav/godc_bam_9j1q_a4g/lf: [Errno 2] No such file or directory: 'git'` |
| N11c · nguyên trạng trước và sau | 0 từng ca | wx05, wx03 và wx04 đều đạt. Trên LF, riêng N11a vẫn cho wx03 và wx04 đạt. |

## Windows M3 · required

1. Diff B…H thuộc làn mã thông thường. Cây lưu trữ chỉ dùng để đo N1.
2. Không khớp đường dẫn hay đuôi bắt buộc. Từ `git diff -U0`, bỏ dòng tiêu đề và xét các dòng thêm chứa `os.name`, `sys.platform`, `platform.system`, `subprocess`, `encoding=`, `os.sep` hoặc `pathlib`. Bộ lọc Python rc 0, khớp 0/80 trên B…H và 0/3 trên P…H. Đặc tả không khai `windows: required`.
3. Hai tệp Python trong `ops/` đều ngoài phạm vi miễn. `packet_loop._phan_loai_windows` trả `unknown` cho cả hai khoảng, trình Python rc 0.
4. **Reviewer chốt `required`** cho B…H. wx05 thay biến môi trường tiến trình, phân giải đường dẫn tạm và kiểm byte LF/CRLF. T:41–49 ghi tiền lệ WinError 206. Chỉ P…H thay chú thích, toàn bộ thay đổi từ B vẫn cần kiểm trên Windows. Chưa có lượt B/H cùng máy Windows của chủ kho trong cùng lệnh, đủ ID và kết quả. K6 hiện còn yêu cầu xử lý `unknown` theo bảng chuyển tiếp ADR-0067. Không tự miễn.

## Phạm vi và kiểm tra cuối

- **N9 chưa đo, chưa đạt.** `packet_loop._cham_m9(Path.cwd(), B, H)` trả `True`, rc 0. Cần `ci-dot-bien-du.yml` thành công tại H và tất cả job thành công. Windows, CI PR, connector và `scripts/tl.py --selftest` trước push đều `not_run` trong lượt này. Không push, không gọi GitHub. Các ref trong gói chỉ xác nhận trạng thái cục bộ.
- Executor theo lease là `claude/claude`, `claude_code`, `machine/local`, `session_015GtxrZLX6kapqVuph5gZeM`. Reviewer độc lập `openai/codex`, qua API với Bash cục bộ, gói `runs/983c0255/prompt.snapshot`, sandbox `workspace-write`, mạng hạn chế. Model, effort phục vụ từng yêu cầu, ID phiên bên ngoài gói và biên nhận launcher (bề mặt gọi cụ thể, rc, SHA-256 stdout) là `KHONG_DO_DUOC` trong lượt này. Mức `cross_approved` cần đối chiếu biên nhận §8.1.
- Trước và sau phép đo, `git status --porcelain=v1 --ignored --untracked-files=all` rỗng, `git diff --exit-code` và `git diff --cached --exit-code` rc 0, HEAD/tree/cha và băm `.git/index` giữ nguyên. Với mỗi cây `cay-kho`, `kho.git`, chạy `find "$root" -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum` và `find "$root" -printf '%m %y %p %l\0' | LC_ALL=C sort -z | sha256sum`. `cmp` hai bản tổng hợp gồm cả băm đặc tả, các diff và hiện vật lượt trước trả 0. SHA-256 chung `bea1da9a60b215c0735e9b5e96dfb60438bdd98a674dd9fe90d3bd7c8f99cba9`. Phép so chỉ phát hiện chênh lệch giữa hai mốc, không phát hiện ghi rồi hoàn nguyên ở giữa.

KET_LUAN: approve

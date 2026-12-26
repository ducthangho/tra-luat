# wp1683 r2 g1 · Review mã độc lập lượt 4

**approve** trên `0a61ccbe182aaf2436cec66f827d96feaea785ed` lúc `2026-12-13T05:44:30Z`. Còn mở **0 P0, 0 P1, 0 P2, 0 P3**. R2-F1 đã đóng bằng phép đo. Khi hệ thống từ chối khôi phục, ca vẫn báo lỗi dù giá trị cuối có thể trùng giá trị ban đầu. Chú thích mới mô tả đúng cả hai kết quả.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu** biên nhận review độc lập, bằng chứng Windows local M3 và xử lý K6, đối chiếu PR head với SHA được duyệt, đủ mốc CI PR, N9 trên đúng SHA, review connector và xử lý finding, cùng phê duyệt của chủ kho theo M7/E5. Đây là review mã offline trước push theo M12.

| Mốc | Giá trị xác minh cục bộ |
|---|---|
| Kho, lớp | `ducthangho/tra-luat`, `sensitive`, lease `origin/ops/wp1683-lease:ops/leases/wp1683-r2-g1-claude.yaml` |
| H · reviewed_sha · HEAD tách rời | `0a61ccbe182aaf2436cec66f827d96feaea785ed` |
| tree(H) | `ba6cd207783e302dcdd324fe0841bfe9a29c7214` |
| P · H^ · lượt 3 | `362a5135d5a05457722fb2e0d404bfc01063fd7d` |
| L · H~2 · lượt 2 | `255a84157fc01c887472a6d509cba09cd2ca3442` |
| A · H~3 · lượt 1 | `fd16ac698b907df76946af7924a3b98e8831a027` |
| B · H~4 · base · origin/master | `cabcfffeb99c25bfeb84e0bb2eed031b98f0bd92` |
| Đặc tả theo lease | `a132550680cca52b5cb76da49cfee90495923766:ops/specs/wp1683.md`, blob `02b78a2e34005dfd86259fffeb6b312410df768a` |
| SHA-256 của đặc tả r2 | `1473abec446b329e5984ed0e48e76e17e3862384e66010d0a6377d9d9c86584b` |

Trong báo cáo, `G=ops/gate_output_doi_chieu.py` và `T=ops/gate_output_doi_chieu_test.py`. Các số dòng thuộc H nếu không ghi mốc khác.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Nguồn | ID và mức cũ | class_slug | Nhãn | Bằng chứng tự đo trên H |
|---|---|---|---|---|
| `luot-truoc/ma-3.json`, `luot-truoc/VERDICT-3.md` tại P | R2-F1 · P3 | `chu-thich-khoi-phuc-vuot-bao-dam` | **ĐÃ VÁ THẬT** | T:2634–2636 đổi “còn sai” thành “có thể còn sai”. Trong 162 lần từ chối trả một biến, 144 lần đúng biến ấy còn lệch, 18 lần không biến nào lệch. Mọi lần đều báo `HONG` rc 4. Kết quả bao gồm lần trả thứ hai của cả ba biến. |

### Phép tiêm lỗi

Tôi dùng `sys.addaudithook` đếm chung `os.putenv` và `os.unsetenv` **theo từng tên biến, trong mỗi lần gọi wx05**. Từ chối đúng thao tác được chọn bằng `OSError("loi thu")`. Lần ghi 1 và 2 là đặt và trả khi thử `ci_provenance.py`. Lần ghi 3 và 4 là đặt và trả khi thử `danh_gia_gate.py`. So cả sự hiện diện và giá trị ngay khi `chay_ca` trả về, trước khi trình đo dọn môi trường.

Mỗi biến khởi đầu ở một trong ba trạng thái vắng, chuỗi rỗng, `gia_tri_cu`. Có 27 tổ hợp × 3 biến × 4 lần ghi = 324 lần tiêm riêng trên mỗi bản L, P, H. Cả 324 lần trên H đều trả `4 HONG:wx05_bam_byte_nguyen_trang:OSError: loi thu`. Bảng đếm số lần **còn lệch / không lệch** trong 27 tổ hợp của mỗi ô.

| Tên biến | Đặt lần 1 | Trả lần 1 | Đặt lần 2 | Trả lần 2 |
|---|---:|---:|---:|---:|
| `PATH` | 0 / 27 | 18 / 9 | 0 / 27 | 18 / 9 |
| `GIT_DIR` | 0 / 27 | 27 / 0 | 0 / 27 | 27 / 0 |
| `GIT_WORK_TREE` | 0 / 27 | 27 / 0 | 0 / 27 | 27 / 0 |

Trong 18 trường hợp trả lỗi mà không lệch, `PATH` đã là `""`, trùng giá trị tạm. Khi `PATH` ban đầu vắng, chuỗi rỗng vẫn là một thay đổi. Mỗi lần từ chối trả đều thử đủ ba callback, theo thứ tự `GIT_WORK_TREE` → `GIT_DIR` → `PATH`. Lỗi đặt giữa chừng chỉ kích hoạt các callback đã đăng ký, kể cả callback của chính biến vừa đặt lỗi. Biến ban đầu vắng và chưa đặt thành công có thể được xử lý bằng `pop(k, None)` mà không gọi `unsetenv`, nên tôi ghi cả vết gọi `_tra_bien`.

### Đối chứng qua bốn lượt

Nguồn bổ sung lấy bằng `git show 893c318:ops/reviews/wp1683-ma-$i-codex/VERDICT.md` ở ref cục bộ, lưu tạm thành `$D/v$i.md`. Tệp lượt 3 khớp từng byte với bản được giao. So với ba JSON được giao, bản lưu trong ref chỉ đổi đường dẫn `nguon`. Không dùng kết luận lưu sẵn làm kết quả chạy.

| Lệnh hoặc thao tác đo trên bản sao | rc trình đo / rc ca | Kết quả |
|---|---|---|
| `sed -n '44,70p' "$D/v1.md" \| python3 -B -` trên A, L, P, H, cũng là đoạn lượt 2 dùng lại | 0 mỗi bản / 6 ca wx05 rc 4 mỗi bản | Nền PATH dùng được, hai biến Git vắng. Trên A, lỗi đặt biến Git thứ nhất làm lệch PATH, lỗi đặt biến Git thứ hai làm lệch cả PATH và GIT_DIR. Trên L, P, H cả ba lỗi đặt đều không để lệch biến. |
| `sed -n '58,92p' "$D/v3.md" \| python3 -B -` trên A, L, P, H | 0 mỗi bản / 24 ca wx05 rc 4 mỗi bản | Thử PATH dùng được và PATH rỗng. Ở cả hai lần trả trên A, từ chối PATH khi ban đầu dùng được làm lệch cả ba biến, từ chối GIT_DIR làm lệch thêm GIT_WORK_TREE. Trên H, chỉ biến bị từ chối có thể lệch. Với cả hai đoạn, `cmp` stdout L ↔ H và P ↔ H đều rc 0. |
| `python3 -B -` với đoạn tái hiện dưới đây, trên L, P, H | 0 từng bản / 324 ca rc 4 mỗi bản | Ba bảng đếm trùng nhau theo `cmp` rc 0. Chú thích ở L khẳng định luôn trả đúng. Ở P, câu thay thế khẳng định biến bị từ chối chắc chắn còn sai. H đã bỏ cả hai khẳng định tuyệt đối. |
| `python3 -B "$D/tiem.py"` bọc `ExitStack.callback`, `_tra_bien`, `bam_byte` và theo dõi sự kiện ghi trên L, P, H | 0 mỗi bản / 27 × rc 0, 108 × rc 4 mỗi bản | 27 nền, không lỗi hoặc lỗi ở từng lần băm 1–4. Cả 135 lần đều trả đúng môi trường và `tempfile.tempdir`, dọn xong thư mục thử. Vết đăng ký trước từng lần gán và thứ tự trả ngược đúng cả khi tiêm 324 lỗi ghi. |
| Cùng trình đo, lỗi trả đồng thời từng cặp và cả ba biến trên mỗi tệp, rồi lỗi cả đặt và trả cùng biến đã có giá trị | 0 / 8 và 6 ca đều rc 4 | Tám ca nhiều lỗi trả chỉ lệch những biến bị từ chối. Sáu ca lỗi kép chưa đổi giá trị lúc đặt nên không lệch. So môi trường qua `sys.executable -B -c` sau từng lỗi trả đơn ở hai nền PATH cho cả hai tệp, 12/12 tiến trình con khớp quan sát của cha. |
| Gọi ngay `t.chay_ca("wc17_bam_phu")`, xóa cache `t._XANH.clear()` trước `t.chay_dot_bien(*next(d for d in t.DOT_BIEN if d[0].startswith("m37_")))` | trình 0 / ca như cột sau | Nền PATH dùng được, cả hai tệp. Sau lỗi đặt GIT_DIR, A có wc17 và ca gốc a102 cùng rc 4. H có wc17 rc 0, m37 `GIET` đúng a102 (0/3). Sau lỗi trả PATH, GIT_DIR, GIT_WORK_TREE trên H, wc17 đều rc 4, ca gốc a102 lần lượt 4, 3, 3 nên m37 `HONG`. Có cơ sở cảnh báo về môi trường sau lỗi. |
| `python3 -B -` bọc `type(os.environ).__setitem__`, gán xong mới ném, rồi đối chứng chuyển đăng ký xuống sau gán, giữ giá trị cũ | 0 / 12 ca rc 4 | H không lệch 6/6. Bản đảo thứ tự lệch chính biến đó 6/6. Lần dựng thử đầu dừng ở assert (rc 1) vì đếm cả thao tác xoá như gán. Đã sửa trình đo để chỉ đếm gán giá trị tạm và chạy lại đủ hai tệp. |

Đoạn tái hiện bảng 324 lần tiêm, chạy từ gốc bản sao bằng `python3 -B -` với hai biến Git ban đầu vắng.

```python
import os, sys, itertools, collections
sys.path.insert(0, "ops")
import gate_output_doi_chieu_test as t
keys = ("PATH", "GIT_DIR", "GIT_WORK_TREE")
def values():
    return tuple(os.getenv(k) for k in keys)
def reset(vs):
    for k, v in zip(keys, vs):
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
def hook(event, args):
    global count
    if event in ("os.putenv", "os.unsetenv") and os.fsdecode(args[0]) == target:
        count += 1
        if count == n:
            raise OSError("loi thu")
target, original, totals = None, values(), collections.Counter()
sys.addaudithook(hook)
try:
    for initial in itertools.product((None, "", "gia_tri_cu"), repeat=3):
        for name, n in itertools.product(keys, range(1, 5)):
            reset(initial)
            target, count = name, 0
            try:
                rc, line = t.chay_ca("wx05_bam_byte_nguyen_trang")
                assert count >= n and rc == 4 and line.startswith("HONG:wx05_")
                delta = tuple(k for k, a, b in zip(keys, initial, values()) if a != b)
                totals[n, name, delta] += 1
            finally:
                target = None
finally:
    reset(original)
print(sorted(totals.items()))
```

## Finding mới

Không có finding mới `R4-Fn`. Không còn P3 cần miễn trên H. Việc hệ thống có thể từ chối khôi phục một biến vẫn là giới hạn có thật. Chú thích đã nêu rõ giới hạn và ca báo lỗi thay vì cho qua.

## Bảng lớp · INV-12

| class_slug | Nguồn, biểu hiện | ID mở lượt 4 | Trạng thái và mức cao nhất còn mở | Cách vá chung và kiểm đóng |
|---|---|---|---|---|
| `chu-thich-khoi-phuc-vuot-bao-dam` | R2-F1 từ L, còn mở tại P, một phát biểu ở T:2635–2636 | ∅ | `dong` · `null` | Phân biệt thao tác được thử với giá trị sau lỗi. Đã thử giá trị ban đầu trùng và khác giá trị tạm, lỗi đặt, lỗi trả ở hai tệp và quét mọi lời hứa mới. |

Một lớp cần đối chiếu, một biểu hiện đã đóng, 0 lớp mở, 0 biểu hiện mở, 0 lớp mới, 0 lớp tái mở. Lớp `khoi-phuc-moi-truong-thieu-khi-loi-ghi` của R1-F1 đã đóng ở L, phép đối chứng không cho thấy tái phát. Theo Q5, lớp này không có hàng trong JSON lượt 4.

Hội tụ theo §12 và ADR-0069 Q4 trên chuỗi `ma` là 1/1 → 0/1 → **1/1**. Lớp P3 mở giảm từ 1 xuống 0. Không có hai chuyển tiếp liên tiếp dưới 50%. Các lượt mã đều `approve` nên không cộng lần xuất hiện theo Q4. Hai bản ghi `dac_ta` ở `893c318` không có slug R2-F1. Lý do đo lại là H đổi sau lượt 3 để xử lý R2-F1 theo mốc `issuecomment-7666797070` ghi trong đề bài và commit. Không xác minh comment trực tuyến.

## Quét cả lớp trên diff

Tôi lấy số dòng thêm từ `git diff -U0`, đối chiếu với `tokenize.COMMENT` và docstring của module, lớp, hàm trong `ast.walk` rồi đọc từng phát biểu. Trình Python rc 0. B…H có 7 dòng chú thích và 2 docstring. P…H chỉ có chú thích T:2636.

| Vị trí | Đối chiếu mã và phép đo |
|---|---|
| G:38, T:2574 | Cả hai ghi đúng băm của `ops/ci_provenance.py` tại `32fda8a`, merge #1679 của wp1627. |
| T:2572–2573 | Điều kiện là băm **thuộc danh sách** trên cây chạy. N3 bắt cả hai thay đổi chưa được phép. Thay riêng collector bằng blob `0acf8ce` đã được phép, wx03/04/05 đều rc 0, đúng M1. |
| T:2578 | Hàm `bam_byte` băm `read_bytes()`, chuyển `OSError` thành `TinHieuChotCa`. N4, N10 và N11 xác nhận đường lỗi, EOL và khả năng chạy độc lập với Git. |
| T:2617 | Đã xem môi trường và byte ngay tại cả bốn lần băm, kiểm cả hai thư mục tạm và chèn `.git` để đối chứng. |
| T:2634–2636 | Đăng ký trước gán, thử đủ callback đã đăng ký, biến bị từ chối có thể còn sai, ca báo `HONG`. Đã kiểm cả nhánh gán lại và xoá biến. |

Đã dò thêm bằng `rg -n 'không biến nào|khôi phục|trả lại|trả về như cũ|ExitStack|sau ca|hoàn nguyên|lệnh trả|os\.environ|TinHieuChotCa\(' "$G" "$T"` (rc 0). Ghi và trả biến mới chỉ ở T:2596–2600 và 2637–2641. T:46,55 nói về `tempfile.tempdir`. Các lệnh `env=dict(os.environ, …)` truyền bản sao cho tiến trình con. Câu có sẵn ở T:8,86 về chỉ `bang()` ném tín hiệu vốn đã có ngoại lệ tại base. Tôi đối chiếu trực tiếp T:2380–2389,2582,2624 để xác định `DO` hay `HONG`.

## Bảng phép đo độc lập

Linux x86_64, Python 3.13.18, Git 2.43.0, `core.abbrev=7`, `core.autocrlf=false`. Đặt `D=$PWD/out/do`, `GIT_OPTIONAL_LOCKS=0`, `PYTHONDONTWRITEBYTECODE=1`, `RUFF_NO_CACHE=true`. Tệp tạm và cache nằm dưới D. Bỏ `GATE_OUTPUT_DOI_CHIEU_MA`, `WP1473_C_SINH`, `GIT_DIR`, `GIT_WORK_TREE` trước khi thử. Các bản sao và trình đo tạm dưới D được dọn sau khi kiểm tra.

| Lệnh và phạm vi | rc | Kết quả |
|---|---:|---|
| `sha256sum SPEC.md`, `git show a132550:ops/specs/wp1683.md \| cmp - ../SPEC.md` | 0 | Khớp blob và băm đã ghim trong lease r2 g1. |
| `git rev-parse HEAD HEAD^{tree} HEAD^ HEAD^^ HEAD^^^ HEAD^^^^ origin/master`, `git branch --show-current`, `git rev-parse --is-shallow-repository` | 0 | Đúng bảng đầu, không tên nhánh, clone đầy đủ. |
| `git diff "$B...$H" \| cmp - ../diff.patch`, tương tự `"$P...$H"` với `../diff-tu-luot-3.patch` | 0, 0 | Hai diff khớp từng byte. |
| N7 · `git diff --name-only`, `git diff --numstat`, `git diff --check` trên hai khoảng | 0 | B…H đúng G +1/−0 và T +79/−0, tổng 2 tệp và 80 dòng thêm, trong trần 6/450. P…H chỉ T +1/−1. |
| `cp -a cay-kho "$D/H"`, `git archive "$ref" ops .claude/dev .github/workflows \| tar -xf - -C "$dir"` cho B, A, L, P | 0 | Bản H đủ Git. A/L/P dùng bản sao thư mục Git của H để đọc lịch sử cố định, xác minh nội dung bằng `git diff --exit-code "$ref" -- ops .claude/dev .github/workflows` tại từng bản, rc 0. |
| `python3 -B -` gọi `lease_publish._tinh_lop_tu_write_set(names)`, băm JSON thu gọn của danh sách đường dẫn đã casefold và sắp xếp | 0 | `sensitive`, `72a283a2e6469c1b681dd82050b95fa2a5f7c0ce64d7a5bde6d514eddc79daa0` khớp lease. |
| `python3 -B -` so `ast.dump(ast.parse(src, type_comments=True), include_attributes=True)` và dãy loại/nội dung token chỉ bỏ `COMMENT` từ P tới H | 0 | Hai AST bằng nhau cả vị trí. G trùng byte. T trùng byte sau đúng một phép thay `# còn sai` → `# có thể còn sai`. G có 4.694 token, T có 35.171. SHA-256 của dump T bỏ thuộc tính vị trí ở cả hai là `d1a33db75e16f25b1125a4ad35dc172cf99eeb816365d36409e31bd904ea276d`. |
| N8 · `python3 -B -m ruff --version`, `python3 -m ruff check --select F "$G" "$T"` trên B, P, H | 0 từng lệnh | Ruff 0.15.15, cả ba `All checks passed!`, F = 0. Delta B → H và P → H đều 0. |
| Kiểm riêng cài đặt và kiểm phiên bản Ruff trong CI · `python3 -B -c 'import sys;sys.path.insert(0,".claude/dev");import ci_dang_ky_test as c;print(c.loi_ruff_ci())'` | 0 mỗi bản | B, P, H cùng `([], 3)`. |
| `git rev-list --first-parent 0acf8ce..HEAD -- ops/ci_provenance.py`, `git show "$ref:ops/ci_provenance.py" \| sha256sum` ở 0acf8ce, 32fda8a, H | 0 | Chỉ `32fda8a7e636ea21a04825069238cc3963128816` đổi collector. Băm lần lượt C0, C1, C1. |
| `git ls-files --eol -- ops/{ci_provenance,danh_gia_gate}.py`, `sha256sum ops/{ci_provenance,danh_gia_gate}.py` | 0 | Cả hai `i/lf w/lf attr/text=auto eol=lf`, băm C1 và S. |

```text
C0 = c1345d987ea511d08f2321e6286c93e899cad8a4f8f695e4a9bb58d8eb6d0cfd
C1 = 7a66625d38416a16a83abdcc644311e52cece82313230d6c5225468e59d151ac
S  = 1b32989c74f2eb6e3d793956ed84be294fc2724248a72c7982a328aa2679f41f
```

**Phạm vi E5.** Kiểm `BO_SINH_V4_PHU == {C0, C1}` và `BO_SINH[S] == "v4"` khi nạp module, rc 0. G:198–205 chấp nhận thêm C1 trong `ci_provenance_sha256` cho hồ sơ v4, giữ C0. Điều kiện còn lại của K1–K8 không đổi. Cổng kiểm tính khớp với provenance, không đọc log thật. Đã rà các băm và nơi dùng SHA-256 trong G. Cả hai tệp được ghim thuộc lớp `allowlist-ghim-bam-tep-khac-khong-canh-head` đều có ca đo trên cây hiện tại.

### N1 · Hồ sơ thật

Dựng `00ae2ca75691212bb57000accc40c33a6993c93a` bằng `git archive 00ae2ca | tar -xf - -C "$D/N1"` (rc 0). Tại đó chạy cùng lệnh ở ba trạng thái.

```bash
q=ops/land/pr1679-wp1627-provenance
python3 "$G" kiem-tep "$q/danh-gia-gate-output-48988380214.txt" --provenance "$q"
```

| Chuẩn bị | rc chuẩn bị / cổng | Dòng đầu |
|---|---|---|
| Nguyên trạng, `cmp "$G" "$D/B/$G"` | 0 / 3 | `not_measured … v4_phu_thuoc_la` |
| `git -C "$D/H" show "HEAD:$G" > "$G"`, so lại với H | 0 / 0 | `passed ops/land/pr1679-wp1627-provenance/danh-gia-gate-output-48988380214.txt -` |
| `sed '/^    "7a66625d38416a16a83abdcc644311e52cece82313230d6c5225468e59d151ac",/d' "$D/H/$G" > "$G"`, so lại với B | 0 / 3 | `not_measured … v4_phu_thuoc_la` |

### N2, N5, N6 · Bản H có Git

| Lệnh | rc | Kết quả |
|---|---:|---|
| `python3 -B ops/gate_output_doi_chieu_test.py --wave-c` | 0 | `WAVE C: ID 16 · CA 16/16 · DOT BIEN 17/17`, `TONG: DAT` |
| `python3 -B ops/gate_output_doi_chieu_test.py --mot-ca wx03_bam_phu_head` | 0 | Đạt, chỉ in dòng trống. |
| `python3 -B ops/gate_output_doi_chieu_test.py --mot-ca wx04_bam_sinh_head` | 0 | Đạt, chỉ in dòng trống. |
| `python3 -B ops/gate_output_doi_chieu_test.py --mot-ca wx05_bam_byte_nguyen_trang` | 0 | Đạt, chỉ in dòng trống. Đây là ca tự kiểm ngoài Wave C. |
| `python3 -B "$T" --mot-ca wc17_bam_phu` | 0 | Đạt. So `ast.get_source_segment` ở B và H, thân hàm giữ nguyên. |
| `python3 -B "$T"` | 0 | Wave C đạt, `CA: 83/83 dat`, `DOT BIEN: 247/247 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (2 dot bien)`, `TONG: DAT`. |
| `python3 -B -` gọi `ci_dang_ky_test.bang_chung_xanh(txt, c.MOI[T])` | 0 | Regex dòng 78 nhận stdout thật (205 byte, SHA-256 `5e08445a532937ebb229433a619cac34a6c58bb3f641b34213602c2bc64bcb25`, stderr rỗng). Các bản đổi riêng sang 82/83, 246/247 hoặc tự kiểm DO đều bị từ chối. |

Dùng `python3 -B -` gọi `t.kiem_id_hai_tep()` và `t.chay_dot_bien(*d)` với `d` từ `t.bien_doi_c()`, ghi rc qua `t.chay_con` (trình đo rc 0). C.x03 và C.x04 không trùng ID. Các neo dưới đây đều khớp đúng một lần.

| Đột biến | rc gốc / con | Phân hạng và đối chứng |
|---|---|---|
| `wx03_bo_bam_head` thay C1 bằng 64 chữ e | 0 / 3 | `GIET DO:wx03_bam_phu_head:sha256 ops/ci_provenance.py = 7a66625d…`. wx04, wc17 cùng 0, wx05 trả 3. |
| `wx04_bo_bam_sinh_head` thay S bằng 64 chữ d, giữ v4 | 0 / 3 | `GIET DO:wx04_bam_sinh_head:sha256 ops/danh_gia_gate.py = 1b32989c…`. wx03, wc17 cùng 0, wx05 trả 3. Chỉ đổi nhãn S sang v3 cũng cho cùng bốn rc. |
| `wc17_bo_bam_phu` thay C0 | 0 / 3 | `GIET DO:wc17_bam_phu:…c1345d98…`. wx03, wx04, wx05 cùng 0. |
| `wc01_bo_v4`, `wc16_bo_bam_sinh` | 0 / 3 mỗi cặp | `GIET` đúng wc01, wc16. |

### N3, N4, N10, N11 · Bản sao không Git

`git archive "$H" ops | tar -xf - -C "$D/thu"` rc 0. Tại đó với `GIT_CEILING_DIRECTORIES="$D"`, `git rev-parse --show-toplevel` trả 128 như dự kiến. Chạy `python3 -B "$T" --mot-ca "$ten"` cho từng tên đầy đủ wx03, wx04, wx05. Mỗi lần chỉ đổi một tệp, với `p` là đường dẫn của tệp và `b=p.read_bytes()`. Trình đo `python3 -B "$D/ngoai.py"` rc 0. Tệp được khôi phục trong `finally`, `cmp` G, T và hai tệp ghim với H đều rc 0.

| Thao tác | rc wx03 / wx04 / wx05 khi đổi collector | rc wx03 / wx04 / wx05 khi đổi bộ sinh | Tín hiệu |
|---|---|---|---|
| Không sửa | 0 / 0 / 0 | 0 / 0 / 0 | Đạt |
| N3 · `p.write_bytes(b+b'# wp1683\n')` | 3 / 0 / 3 | 0 / 3 / 3 | `DO:wx03_bam_phu_head:sha256 ops/ci_provenance.py = a38e8638…`, `DO:wx04_bam_sinh_head:sha256 ops/danh_gia_gate.py = 7ab555d7…` |
| N4 · `p.rename(p.with_suffix('.off'))` | 3 / 0 / 3 | 0 / 3 / 3 | `DO:wx03_bam_phu_head:KHÔNG ĐO ĐƯỢC` và `DO:wx04_bam_sinh_head:KHÔNG ĐO ĐƯỢC` kèm tệp thiếu |
| M4 · `p.write_bytes(b.replace(b'\n',b'\r\n'))` | 3 / 0 / 3 | 0 / 3 / 3 | Băm `1fac050e…` và `c092153c…`. wx05 báo fixture không phải LF thuần. |

**N10.** `python3 -B -` bọc `bam_byte` và chặn `subprocess.Popen`, trình đo và wx05 đều rc 0, số lần gọi Popen bằng 0. Hai thư mục riêng. Cả bốn lần đo có PATH rỗng, GIT_DIR và GIT_WORK_TREE trỏ đúng hai đường dẫn không tồn tại. LF/CRLF lần lượt 70.758/71.888 byte cho collector và 11.713/11.950 byte cho bộ sinh. Bốn băm khớp SHA-256 độc lập, mỗi cặp có kết quả thành viên True/False. Chèn `.git` ở thư mục thử, cấp giữa, gốc `tam()` rồi bỏ hẳn cho rc 3, 3, 3, 0. Ép sai từng kết quả băm trong bốn lần đọc hoặc thêm riêng băm CRLF vào danh sách tương ứng cho 6/6 ca `DO` rc 3 đúng tệp, đúng vế.

**N11.** Với `test=Path(T)`, `src=test.read_bytes()`, chạy `test.write_bytes(src.replace(anchor, rep))` trên bản sao, mỗi lần thay neo duy nhất `return hashlib.sha256(p.read_bytes()).hexdigest()` bằng một trong hai dòng dưới rồi chạy `python3 -B "$T" --mot-ca wx05_bam_byte_nguyen_trang`.

```python
return hashlib.sha256(p.read_text(encoding="utf-8").encode()).hexdigest()
return hashlib.sha256(subprocess.run(["git", "hash-object", str(p)], capture_output=True, check=True).stdout).hexdigest()
```

| Biến thể | rc wx05 | Dòng đo |
|---|---:|---|
| N11a · qua văn bản | 3 | `DO:wx05_bam_byte_nguyen_trang:ci_provenance.py: bản CRLF phải ra băm byte của chính nó, khác LF, không thuộc danh sách` |
| N11b · gọi Git | 3 | `DO:wx05_bam_byte_nguyen_trang:KHÔNG ĐO ĐƯỢC /tmp/claude-0/s/551469343454/scratchpad/rv-ma-4/out/do/tam/godc_tam_dp85w5j8/godc_bam_onr1hw4e/lf: [Errno 2] No such file or directory: 'git'` |
| N11c · nguyên trạng trước và sau | 0 | wx03, wx04 cũng rc 0. Riêng N11a, wx03 và wx04 vẫn xanh trên LF. |

## Windows M3 · required

1. B…H là thay đổi mã, ngoài làn lưu trữ.
2. Không khớp đường dẫn, đuôi tệp hay khai báo `windows: required`. Trên các dòng thêm từ `git diff -U0`, bộ lọc `WIN_TU_KHOA` của M3 không khớp dòng nào trong 80 dòng B…H và 1 dòng P…H.
3. Hai tệp Python trong `ops/` đều ngoài diện miễn. `python3 -B -` gọi `packet_loop._phan_loai_windows(Path.cwd(), b, H, spec)` với b là B rồi P, rc 0, cùng trả `unknown`.
4. **Chốt required cho B…H.** wx05 đổi môi trường tiến trình, phân giải đường dẫn tạm và kiểm byte LF/CRLF. T:41–49 ghi tiền lệ WinError 206. Việc P…H chỉ đổi chú thích không loại các thao tác ấy khỏi diff toàn gói. Windows local `not_run`, còn cần hai lượt B/H cùng máy chủ kho trong một lệnh, đủ ID và kết quả. K6 ở `.claude/dev/packet_loop.py` vẫn đòi chủ kho xử lý nhánh `unknown` theo chuyển tiếp ADR-0067. Không tự miễn.

## Giới hạn và kiểm tra cuối

- **N9 chưa đo, chưa đạt.** `packet_loop._cham_m9(Path.cwd(), B, H)` trả `True`, trình Python rc 0. Cần `ci-dot-bien-du.yml` thành công trên H và mọi job thành công. CI PR, connector, Windows và `scripts/tl.py --selftest` trước push đều `not_run` trong lượt này. Không quét danh sách ghim ở module khác theo §11 đặc tả. Không push, không gọi GitHub.
- Executor theo lease là `claude/claude`, `claude_code`, `machine/local`, `session_015GtxrZLX6kapqVuph5gZeM`. Reviewer độc lập `openai/codex`, Codex qua API, transport máy với Bash cục bộ, run `e598e35c` theo đường dẫn prompt, sandbox `workspace-write`, mạng hạn chế. Bề mặt launcher bên ngoài, model và effort thực phục vụ từng yêu cầu, ID phiên ngoài gói, rc và `stdout_sha256` của launcher là `KHONG_DO_DUOC` từ đây. Cần đối chiếu biên nhận §8.1 để xác lập `cross_approved`.
- Đầu và cuối, `git status --porcelain=v1 --ignored --untracked-files=all` rỗng, `git diff --exit-code` và `git diff --cached --exit-code` cùng rc 0. HEAD, tree, cha và băm index giữ nguyên. Với `cay-kho` và `kho.git`, băm nội dung bằng `find "$dir" -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum`, băm đường dẫn, mode, loại và đích liên kết bằng `find "$dir" -printf '%m %y %p %l\0' | LC_ALL=C sort -z | sha256sum`. `cmp` hai bản tổng hợp gồm cả đầu vào review trả 0, cùng SHA-256 `04d8517ac2f6110da6e77cb7936f856ca81011f905e22014646c95608febb037`. Phép so hai mốc không phát hiện ghi rồi hoàn nguyên ở giữa.

KET_LUAN: approve

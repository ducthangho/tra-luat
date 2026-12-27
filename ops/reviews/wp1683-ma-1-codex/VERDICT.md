# wp1683 r2 · Review mã độc lập lần 1

**approve** cho nội dung mã tại `fd16ac698b907df76946af7924a3b98e8831a027`. Có 0 P0, 0 P1, 0 P2 và **1 P3 mở**. Lúc kết luận `2026-12-13T04:10:10Z`.

Ứng viên thêm đúng băm collector của wp1627 và giữ băm cũ. Với cùng hồ sơ thật, chỉ thêm băm này đã đổi kết quả từ `not_measured` sang `passed`. Hai ca HEAD bắt đúng tệp bị đổi hoặc thiếu. Ca đối chiếu byte bắt được cả hai đột biến N11. R1-F1 chỉ xuất hiện khi thao tác ghi biến môi trường gặp lỗi. Khi đó ca đã báo `HONG`, không cho kết quả xanh giả. Đây là lý do tôi xếp P3 và duyệt mã theo ngưỡng của lượt này.

**CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu** bằng chứng đóng R1-F1 hoặc quyết định miễn của chủ kho đúng slug và SHA theo M1/E2, Windows local theo M3, đối chiếu PR head với SHA đã duyệt, CI PR đủ các mốc, N9, review connector trên đúng commit và chủ kho duyệt SHA theo M7/E5. Không tự miễn P3. Nếu giữ nguyên SHA và xin miễn trước push, cần ghi quyết định của chủ kho trên Packet Issue. Nếu sửa mã, SHA mới phải được review lại.

## Phạm vi và nguồn

| Mục | Giá trị |
|---|---|
| Kho, lượt | `ducthangho/tra-luat` · `wp1683` · `ma` 1 · `sensitive` · offline trước push |
| reviewed_sha | `fd16ac698b907df76946af7924a3b98e8831a027` |
| tree | `7d74d251bf820240708c0ca8ed4621a3a90d0a78` |
| base, cũng là cha và `origin/master` cục bộ | `cabcfffeb99c25bfeb84e0bb2eed031b98f0bd92` |
| Đặc tả | `a132550680cca52b5cb76da49cfee90495923766:ops/specs/wp1683.md` · blob `02b78a2e34005dfd86259fffeb6b312410df768a` |
| SHA-256 đã kiểm trước khi đọc | `1473abec446b329e5984ed0e48e76e17e3862384e66010d0a6377d9d9c86584b` |
| Cây N1 | `00ae2ca75691212bb57000accc40c33a6993c93a` |
| Executor theo lease | `origin/ops/wp1683-lease:ops/leases/wp1683-r2-g1-claude.yaml` khai `claude/claude`, `claude_code`, `machine/local`, `session_015GtxrZLX6kapqVuph5gZeM`. Chưa xác thực độc lập runtime của executor. |
| Reviewer | `openai/codex`, phiên Codex riêng, lệnh Bash cục bộ qua API, gói `runs/1a3ee500/prompt.snapshot`. Model và effort phục vụ từng request, ID runtime độc lập với tên thư mục, rc và băm stdout của launcher ngoài phiên là `KHONG_DO_DUOC`. Mức đích `cross_approved` cần biên nhận chạy theo §8.1. |
| Cô lập | Sandbox `workspace-write`, mạng hạn chế. Chỉ đọc `cay-kho/` và `kho.git/`, mọi tệp tạm và cache đặt dưới `out/`. Không push hay liên hệ GitHub. |

## Finding

### R1-F1 · P3 · `khoi-phuc-moi-truong-thieu-khi-loi-ghi`

**`ops/gate_output_doi_chieu_test.py:2627–2636`** · `wx05_bam_byte_nguyen_trang`. Lệnh `os.environ.update` ở dòng 2628 ghi lần lượt ba biến trước khi vào `try`. Nếu ghi `GIT_DIR` thất bại, `PATH` đã rỗng. Nếu ghi `GIT_WORK_TREE` thất bại, cả `PATH` và `GIT_DIR` bị đổi. Khi dọn dẹp, lỗi ở một lần gán hoặc xoá cũng làm vòng lặp dừng, bỏ qua các biến sau.

`chay_ca` bắt ngoại lệ và trả 4, nên tiến trình có thể chạy tiếp với môi trường sai. Tôi dùng lỗi một lần ở API ghi biến để tái hiện. Với Git hoạt động ban đầu, gọi tiếp `wc17_bam_phu` trong cùng tiến trình cho `HONG:wc17_bam_phu:FileNotFoundError: [Errno 2] No such file or directory: 'git'`. Tôi chủ động gọi wc17 sau wx05 để đo ảnh hưởng trong cùng tiến trình. Trong thứ tự đầy đủ, Wave C chạy trước `wx05`. Phần chịu ảnh hưởng phía sau là vòng đột biến ở dòng 2780, ví dụ `m37_khong_prov_lay_dong_tong` cần `git archive` qua `a102`.

| Phép đo trên bản sao có lịch sử Git | rc | Kết quả chính |
|---|---:|---|
| Đoạn Python dưới đây, gây lỗi lúc đặt lần lượt PATH, GIT_DIR, GIT_WORK_TREE | chương trình 0, mỗi wx05 4 | `HONG:wx05_bam_byte_nguyen_trang:OSError: loi thu`. Tập biến còn khác lần lượt là ∅, PATH, PATH + GIT_DIR. `wc17` tiếp theo có rc 0, 4, 4. |
| Cùng lệnh, gây lỗi ở lần ghi/xoá thứ hai của mỗi biến, tức lúc khôi phục | mỗi wx05 4 | Còn khác lần lượt cả ba, hai biến Git, chỉ GIT_WORK_TREE. |
| Sau lỗi đặt GIT_DIR, gọi `t.chay_dot_bien(*next(d for d in t.DOT_BIEN if d[0].startswith("m37_")))` với cache `_XANH` trống | ca gốc 4 | `HONG ca đích không xanh trên bản gốc (rc=4): HONG:a102_ca_kho_tai_base:FileNotFoundError`. Không được tính GIẾT. |
| Cùng phép đo sau khôi phục môi trường | gốc 0, đột biến 3 | `GIET DO:a102_ca_kho_tai_base:cả kho tại base: 66 tệp` |
| Đối chứng trên bản thử, đăng ký từng thao tác khôi phục qua `contextlib.ExitStack` trước lần ghi đầu rồi chạy lại các phép trên | chương trình 0, lỗi chủ động vẫn 4 | Lỗi khi đặt không để lại biến nào, `wc17` 0 cả ba, `m37` GIẾT. Lỗi khi khôi phục chỉ còn chính biến bị từ chối. 135/135 phép đo thông thường và lỗi băm vẫn đạt. |

**Tái hiện** trong bản sao H có `.git`, với `PATH` dùng được, hai biến Git ban đầu vắng. Lệnh chỉ gây lỗi trong tiến trình Python riêng. Mỗi lượt đo xong đều trả môi trường về trạng thái đầu.

```bash
python3 -B - <<'PY'
import os, sys
sys.path.insert(0, "ops")
import gate_output_doi_chieu_test as t
keys = ("PATH", "GIT_DIR", "GIT_WORK_TREE")
orig = {k: os.getenv(k) for k in keys}
todo = {}
def fail_once(event, args):
    if event in ("os.putenv", "os.unsetenv"):
        k = os.fsdecode(args[0])
        if k in todo:
            todo[k] -= 1
            if not todo[k]:
                todo.clear()
                raise OSError("loi thu")
sys.addaudithook(fail_once)
for n in (1, 2):
    for key in keys:
        todo[key] = n
        rc, line = t.chay_ca("wx05_bam_byte_nguyen_trang")
        print(n, key, rc, line, [k for k in keys if os.getenv(k) != orig[k]])
        if n == 1:
            print("wc17", *t.chay_ca("wc17_bam_phu"))
        for k, v in orig.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
PY
```

**Cách đóng lớp**

Đưa cả lần ghi đầu vào phạm vi bảo vệ, khôi phục từng biến độc lập và báo lỗi nếu không khôi phục được. Đo lại các điểm lỗi trên cùng các ca xanh, ca lỗi băm và `m37`. Nếu hệ điều hành từ chối chính thao tác trả một biến, vẫn phải thử trả các biến còn lại. Đối chứng chỉ chạy trong `out/`, chưa thay đổi ứng viên.

## Bảng lớp theo §8.3 và INV-12

| class_slug | ID, biểu hiện và mức mở cao nhất | Nguồn và phạm vi quét | Cách vá chung và phép kiểm đóng |
|---|---|---|---|
| `khoi-phuc-moi-truong-thieu-khi-loi-ghi` | R1-F1 · gián đoạn lúc đặt và lúc khôi phục · **P3 mở** | mã 1, `fd16ac6`. `rg -n 'os\.environ\|putenv\|tempfile\.tempdir' ops/gate_output_doi_chieu{,_test}.py` và đọc AST, rc 0. Chỉ wx05 ghi trực tiếp ba biến. Các lệnh con khác truyền bản sao. `tam_rieng` khôi phục `tempfile.tempdir` trong các ca đã đo. | Khôi phục độc lập từ trước khi đặt. Kiểm sáu điểm lỗi, biến không bị từ chối phải trở về trạng thái đầu, kiểm `wc17` và `m37` như trên. |

Một lớp mở, một finding, hai biểu hiện. Lượt mã đầu tiên nên `doi_chieu=[]`, chưa có chuyển tiếp tính tỷ lệ hội tụ. Hai lớp sau là phạm vi kiểm chứng của đặc tả, không thêm vào `bang_lop` của lượt mã theo Q5.

- `allowlist-ghim-bam-tep-khac-khong-canh-head` · Quét `BO_SINH`, `BO_SINH_V4_PHU`, các literal 64 hex và các điểm dùng SHA-256 trong toàn module. Có hai tệp được ghim. Hai ca mới đo cả hai, còn các băm của hồ sơ và log được so với dữ liệu của từng run. Chưa quét module khác theo §11.
- `nghiem-thu-chua-khoa-hop-dong-byte-khong-git` · Đã xem `dac_ta-1.json` tại `a132550` và `dac_ta-2.json` tại `origin/ops/wp1683-spec-r1`. P2 của lượt đặc tả 1 đã đóng ở r2. N10–N11 dưới đây đo lại hợp đồng đọc byte. R1-F1 liên quan đến việc trả môi trường sau lỗi ghi.

## Các phép đo độc lập

Chạy trên Linux với Python 3.13.18, Git đủ lịch sử, `core.abbrev=7`, `core.autocrlf=false`. Đặt `GIT_OPTIONAL_LOCKS=0`, `PYTHONDONTWRITEBYTECODE=1`, `TMPDIR=$PWD/out/tam` và `RUFF_CACHE_DIR=$TMPDIR/ruff` từ thư mục giao việc. Bỏ hai biến ghi đè `GATE_OUTPUT_DOI_CHIEU_MA`, `WP1473_C_SINH` ở nền. Các lệnh Git mặc định chạy tại `cay-kho/`. Quy ước `H=HEAD`, `B=HEAD^`, `G=ops/gate_output_doi_chieu.py`, `T=ops/gate_output_doi_chieu_test.py`. Các dòng `DO:` dưới đây rút gọn đường dẫn hoặc băm khi cần.

### T1–T4, N7 và N8

| Mục tiêu | Vị trí trong diff | Đối chiếu |
|---|---|---|
| T1 | G:38 | Thêm C1, giữ C0. N1 đo trên hồ sơ thật. |
| T2 | T:2596–2599, 2658, 2687 | `C.x03` gọi hàm băm chung với collector, kiểm thành viên tập phụ, có đột biến đích riêng. |
| T3 | T:2602–2605, 2659, 2688 | `C.x04` gọi cùng hàm với bộ sinh và đòi nhãn v4. Đã thử mất khoá và đổi riêng nhãn. |
| T4 | T:2577–2593, 2608–2639 | `wx05` kiểm hai tệp trên LF/CRLF. N10–N11 đạt trong điều kiện mô tả. R1-F1 ghi ngoại lệ khi chính việc ghi môi trường bị lỗi. |

| Phép đo, lệnh | rc | Kết quả chính |
|---|---:|---|
| `sha256sum SPEC.md` ở thư mục giao việc, rồi `git show a132550:ops/specs/wp1683.md \| sha256sum` | 0, 0 | Cùng băm `1473abec…c86584b` ghi đầy đủ ở đầu. |
| `git rev-parse HEAD HEAD^{tree} HEAD^ 00ae2ca a132550` · `git rev-parse --is-shallow-repository` · `git config core.abbrev` | 0 | Đúng năm OID ở bảng nguồn, `false`, `7`. |
| N7 · `git diff --name-only HEAD^...HEAD` · `git diff --numstat HEAD^...HEAD` | 0 | Chỉ `ops/gate_output_doi_chieu.py` +1/−0 và `ops/gate_output_doi_chieu_test.py` +74/−0. |
| `git diff HEAD^...HEAD \| cmp - ../diff.patch` · `git diff --check HEAD^...HEAD` · so `--numstat` bằng `cmp` | 0 | Không chênh lệch. `lease_publish._tinh_lop_tu_write_set([G,T])` trả `sensitive`, rc 0. |
| T1 · `git rev-list --first-parent 0acf8ce..HEAD -- ops/ci_provenance.py` · `git show "$ref:ops/ci_provenance.py" \| sha256sum` với `0acf8ce`, `32fda8a`, `HEAD` | 0 | Đúng một lần đổi, `32fda8a7e636ea21a04825069238cc3963128816`. Băm cũ C0 và mới C1 ở dưới. HEAD trùng C1. |
| T1–T3 · `sha256sum ops/{ci_provenance,danh_gia_gate}.py` · `git show HEAD:ops/danh_gia_gate.py \| sha256sum` · `rg -n 'BO_SINH\|[0-9a-f]{64}\|sha256' "$G"` | 0 | Trên đĩa C1 và S, blob bộ sinh cũng là S. Dòng 32–39 giữ nguyên `BO_SINH[S] == "v4"`, tập phụ bằng đúng `{C0,C1}`. |
| T4 · `git check-attr text eol -- ops/{ci_provenance,danh_gia_gate}.py` · `git ls-files --eol -- ops/{ci_provenance,danh_gia_gate}.py` | 0 | Cả hai `i/lf w/lf attr/text=auto eol=lf`. |
| N8 · `python3 -m ruff --version` · `python3 -m ruff check --select F "$G" "$T"` trong cây B và H | 0, 0, 0 | `ruff 0.15.15`. Hai lượt `All checks passed!`, F = 0 → 0, delta 0. |
| Hợp đồng Ruff CI riêng · `python3 -B -c 'import sys; sys.path.insert(0,".claude/dev"); import ci_dang_ky_test as c; print(c.loi_ruff_ci())'` trong B và H | 0, 0 | `([], 3)` ở cả hai. Kiểm cấu trúc cài đặt, probe và thứ tự trong YAML. |

```text
C0 = c1345d987ea511d08f2321e6286c93e899cad8a4f8f695e4a9bb58d8eb6d0cfd
C1 = 7a66625d38416a16a83abdcc644311e52cece82313230d6c5225468e59d151ac
S  = 1b32989c74f2eb6e3d793956ed84be294fc2724248a72c7982a328aa2679f41f
```

**Quyền được thêm theo E5.** Ở nhánh v4 dòng 198–205, hồ sơ khai `ci_provenance_sha256` bằng C1 nay được qua phép kiểm thành viên. Hồ sơ cũ C0 vẫn hợp lệ. Không đổi các chốt còn lại K1–K8, không tự cấp quyền cho collector tương lai. CLI tự nêu giới hạn rằng nó không đọc lại log thật.

### N1 · Một thay đổi trên cùng cây

Dựng ba bản riêng dưới `$TMPDIR` bằng `git archive "$ref" | tar -xf - -C "$dir"` cho `00ae2ca` → `land`, H → `ban`, B → `nen` (rc 0). Đối chiếu blob với `cmp` (rc 0). Các lần N1 chỉ thay `$G` trong `land`. Dòng 1 của tệp đánh giá ghi S, dòng 2594 của `provenance.yaml` ghi C1. Lệnh K chạy ở `land` là

```bash
python3 ops/gate_output_doi_chieu.py kiem-tep ops/land/pr1679-wp1627-provenance/danh-gia-gate-output-48988380214.txt --provenance ops/land/pr1679-wp1627-provenance
```

| Lệnh chuẩn bị từ checkout, sau đó chạy K | rc chuẩn bị / K | Dòng đầu |
|---|---:|---|
| `git show "HEAD^:$G" > "$TMPDIR/land/$G"` | 0 / 3 | `not_measured …/danh-gia-gate-output-48988380214.txt v4_phu_thuoc_la` |
| `git show "HEAD:$G" > "$TMPDIR/land/$G"` | 0 / 0 | `passed …/danh-gia-gate-output-48988380214.txt -` |
| `sed '/^    "7a66625d38416a16a83abdcc644311e52cece82313230d6c5225468e59d151ac",/d' "$G" > "$TMPDIR/land/$G"` | 0 / 3 | `not_measured …/danh-gia-gate-output-48988380214.txt v4_phu_thuoc_la`. Bản bỏ C1 trùng từng byte với B. |

### N2, N5, N6 · Đăng ký, ca đích và phân hạng

| Lệnh trên H | rc | Dòng chính |
|---|---:|---|
| `python3 -B "$T" --mot-ca wx03_bam_phu_head` | 0 | Dòng trống, đạt. |
| `python3 -B "$T" --mot-ca wx04_bam_sinh_head` | 0 | Dòng trống, đạt. |
| `python3 -B "$T" --mot-ca wx05_bam_byte_nguyen_trang` | 0 | Dòng trống, đạt. |
| `python3 -B "$T" --mot-ca wc17_bam_phu` | 0 | Dòng trống, đạt. |
| `python3 -B "$T" --wave-c` | 0 | `WAVE C: ID 16 · CA 16/16 · DOT BIEN 17/17` · `TONG: DAT` |
| `python3 -B "$T"` đầy đủ | 0 | Cùng dòng Wave C, `CA: 83/83 dat`, `DOT BIEN: 247/247 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (2 dot bien)`, `TONG: DAT`. |
| `sed '$d' EVIDENCE-full-suite.txt \| cmp - "$TMPDIR/full.out"` ở gốc giao việc · `sha256sum "$TMPDIR/full.out"` | 0 | Bỏ dòng ghi rc riêng của executor rồi so, khớp 205 byte, stderr 0 byte. SHA-256 `5e08445a532937ebb229433a619cac34a6c58bb3f641b34213602c2bc64bcb25`. |
| `c.bang_chung_xanh(stdout,c.MOI["ops/gate_output_doi_chieu_test.py"])` trong Python, `c=ci_dang_ky_test` dòng 78 | 0 | `True`. Thay riêng 82/83, 246/247 hoặc tự kiểm DO cho `False` cả ba lần. |

Với `sys.path.insert(0,"ops")` và `import gate_output_doi_chieu_test as t`, chạy `t.kiem_id_hai_tep()` (rc 0), duyệt `t.bien_doi_c()` rồi gọi `t.chay_dot_bien(*d)` cho từng dòng dưới đây. Đo riêng rc con bằng `t.chay_con(ten_ca,ban_db)` trên bản thay neo ở `out/`, đối chiếu `t.phan_hang(rc,ra,ten_ca)`. Chương trình đo trả 0. Mỗi neo xuất hiện một lần trong G, mỗi tiền tố đích khớp đúng một ca. Bản gốc từng đích đều rc 0.

| Đột biến / lệnh đối chứng | rc con | Dòng chính và đối chứng không đích |
|---|---:|---|
| `wx03_bo_bam_head`, thay C1 bằng 64 ký tự e, giữ bốn dấu cách, ngoặc kép và dấu phẩy | 3 | `GIET DO:wx03_bam_phu_head:sha256 ops/ci_provenance.py = 7a66625d… không thuộc BO_SINH_V4_PHU`. wx04 và wc17 đều 0. |
| `wx04_bo_bam_sinh_head`, thay khoá S bằng 64 ký tự d, giữ nhãn v4 | 3 | `GIET DO:wx04_bam_sinh_head:sha256 ops/danh_gia_gate.py = 1b32989c… không là khoá v4 của BO_SINH`. wx03 và wc17 đều 0. |
| `wc17_bo_bam_phu`, rồi thử riêng xoá C0 | 3, 3 | `GIET DO:wc17_bam_phu:{'c1345d98…'}`. wx03 vẫn 0. `ast.get_source_segment` so B/H cho wc17, wc16 và `bam_first_parent` giống nhau. |
| `wc01_bo_v4` và `wc16_bo_bam_sinh` | 3, 3 | `GIET DO:wc01_passed:…bo_sinh_la` và `GIET DO:wc16_bam_sinh:{'1b32989c…'}`. Hai đột biến cũ cùng xoá mục S, khác đích. |
| Chỉ đổi nhãn S từ v4 sang v3 | wx04 3, wx05 3, wx03 0 | `DO:wx04_bam_sinh_head:…không là khoá v4`, wx05 đỏ ở LF của bộ sinh. |
| Cho module thử ném `ValueError("vo can")` lúc nạp | 4 cả ba | `HONG:wx0…:ValueError: vo can`, hạng `TIN_DUNG_GIA`, không đếm GIẾT. |
| Test H nạp G của B qua `GATE_OUTPUT_DOI_CHIEU_MA` | wx03 3, wx04 0, wx05 3, wc17 0 | Thiếu C1, `DO:wx03_bam_phu_head`, `DO:wx05_bam_byte_nguyen_trang:ci_provenance.py: bản LF…`. Trên chính B, đếm định nghĩa ba ca và `bam_byte` cho 0. |

`C_PHU_HEAD` có một định nghĩa (2574) và một chỗ dùng (2687), khác `C_PHU` (2399). `C_SINH` (2398) còn dùng trong fixture cũ. `C.x01` ở tệp đối ứng, `C.x02–04` ở tệp này. Thử thêm lại `C.x01` hoặc `C.x02` vào `MA_TRAN` trên bản sao rồi gọi `kiem_id_hai_tep()` đều ném `TinHieuChotCa`. `wx05` có trong `CA`, chạy ở phần ngoài Wave C theo N10.

**Lưu ý khi đổi băm về sau.** Thử nối dòng vào từng tệp rồi cho phép thêm băm mới trên bản sao. Ca HEAD tương ứng và wx05 đều 0, đột biến còn trỏ băm cũ trả `SONG_SOT`. Trỏ riêng neo của đột biến HEAD vào băm vừa thêm cho `GIET`, rc con 3. Cần giữ các neo lịch sử riêng khi làm packet kế tiếp. Trên H hiện tại các neo đúng N2.

### N3, N4, N10 và N11 · Bản sao trong `out/`

Bắt đầu với `ban` từ H, chưa có `.git`. Dùng `python3 -B "$T" --mot-ca "$ten"` cho mỗi ca, tên đầy đủ như bảng N6. Mỗi lần thử chỉ đổi một tệp rồi trả lại byte gốc trong `finally`. Dùng `p=Path("ops")/ten_tep`, `b=p.read_bytes()`. Sau nhóm này mới sao chép `.git` từ checkout vào `ban` để chạy đối chứng có Git cho R1-F1.

| Biến đổi và ca chạy | rc | Dòng chính |
|---|---:|---|
| N11c · nguyên trạng, wx03, wx04, wx05 trước và sau | 0 cả sáu | Chỉ có dòng trống. |
| N3 · `p.write_bytes(b+b'# wp1683\n')` trên `ci_provenance.py`, chạy wx03 | 3 | `DO:wx03_bam_phu_head:sha256 ops/ci_provenance.py = a38e8638… không thuộc BO_SINH_V4_PHU` |
| N3 · cùng lệnh trên `danh_gia_gate.py`, chạy wx04 | 3 | `DO:wx04_bam_sinh_head:sha256 ops/danh_gia_gate.py = 7ab555d7… không là khoá v4 của BO_SINH` |
| N4 · `p.rename(p.with_suffix(".off"))` với collector, chạy wx03 | 3 | `DO:wx03_bam_phu_head:KHÔNG ĐO ĐƯỢC …/ops/ci_provenance.py: [Errno 2]` |
| N4 · cùng lệnh với bộ sinh, chạy wx04 | 3 | `DO:wx04_bam_sinh_head:KHÔNG ĐO ĐƯỢC …/ops/danh_gia_gate.py: [Errno 2]` |
| M4 · `p.write_bytes(b.replace(b'\n',b'\r\n'))`, lần lượt wx03, wx04 đúng tệp | 3, 3 | `DO:wx03_bam_phu_head:…1fac050e…`, `DO:wx04_bam_sinh_head:…c092153c…`. wx05 báo `fixture … không phải LF thuần`. |
| N3/N4/M4 · cùng sáu lần đổi, chạy ca HEAD của tệp còn lại và wx05 | 0 / 3 | Ca còn lại luôn đạt. wx05 bắt đúng tên tệp, lần lượt sai băm LF, `KHÔNG ĐO ĐƯỢC fixture` hoặc sai EOL. |
| N11a · thay biểu thức băm như A dưới đây rồi chạy wx05 | 3 | `DO:wx05_bam_byte_nguyen_trang:ci_provenance.py: bản CRLF phải ra băm byte của chính nó, khác LF, không thuộc danh sách`. wx03, wx04 trên LF vẫn 0. |
| N11b · thay như B dưới đây rồi chạy wx05 | 3 | `DO:wx05_bam_byte_nguyen_trang:KHÔNG ĐO ĐƯỢC …/lf: [Errno 2] No such file or directory: 'git'` |
| Chỉ dùng A khi `p.stat().st_size < 20000` để sai riêng bộ sinh | 3 | `DO:wx05_bam_byte_nguyen_trang:danh_gia_gate.py: bản CRLF phải ra băm byte của chính nó, khác LF, không thuộc danh sách` |
| Lần lượt thêm băm CRLF vào tập phụ hoặc vào `BO_SINH` nhãn v4, rồi chạy wx05 | 3, 3 | `DO:wx05_bam_byte_nguyen_trang:…: bản CRLF…` đúng từng tên. wx03 và wx04 đều 0. |

**Đột biến tay N11.** Trong bản sao T, thay duy nhất `return hashlib.sha256(p.read_bytes()).hexdigest()` ở dòng 2580 bằng từng dòng sau, độc lập. Dùng bản T gốc làm điểm xuất phát của mỗi lần thử.

```python
# A
return hashlib.sha256(p.read_text(encoding="utf-8").encode()).hexdigest()
# B
return hashlib.sha256(subprocess.run(["git", "hash-object", str(p)], capture_output=True, check=True).stdout).hexdigest()
```

**Đo đủ bốn lượt đọc.** Dùng `python3 -B`, bọc `t.bam_byte` bằng `unittest.mock.patch.object` để ghi lại đối số, so `p.read_bytes()` với byte kỳ vọng, kiểm môi trường rồi gọi hàm gốc. Chạy `t.chay_ca("wx05_bam_byte_nguyen_trang")` cho từng tổ hợp bên dưới. Gốc tạm là thư mục riêng `Path(t.tam()).resolve()` (dòng 41–61, 2612).

| Lệnh hoặc phép đo | rc | Kết quả chính |
|---|---:|---|
| `hashlib.sha256(b).hexdigest()` với LF và CRLF từng tệp, kiểm `thuoc(t.G(),h)` | 0 | Collector 70.758/71.888 byte, C1 / `1fac050ee37559408d4f4cee6989aa69f6372bcbab353d58ef2ed7d3c91f5b75`. Bộ sinh 11.713/11.950 byte, S / `c092153c15b93b2d8b2159fc229695b02e22717442ab5f977c9c6636619ee73d`. Cả hai đều True/False. |
| `itertools.product((None,"","gia_tri_cu"), repeat=3)`, None là biến vắng, lặp ca thành công và ném `OSError` tại từng lượt gọi hàm băm | trình đo 0, ca 0 × 27 và 4 × 108 | 135/135 trả đúng môi trường và `tempfile.tempdir`. Mỗi lượt thành công có hai thư mục mới riêng biệt, bốn lần đọc đúng byte, PATH rỗng và hai đường Git không tồn tại. Lỗi băm chủ động trả `HONG`. |
| Bọc `TemporaryDirectory` để có thêm một cấp giữa và đặt dấu `.git` lần lượt ở thư mục thử, cấp giữa, gốc riêng, ngay trên gốc, hoặc không đặt | 3, 3, 3, 0, 0 | `DO:wx05_bam_byte_nguyen_trang:có .git trên đường …` ở ba vị trí đầu. Dòng 2622–2624 xét hai đầu và các cha trung gian. Phía trên gốc riêng nằm ngoài đoạn N10. Không suy rộng thành mọi cấp đến gốc ổ đĩa. |
| Đối chứng sửa `for ten, thuoc in TEP_GHIM:` thành `for ten, thuoc in ():`, chạy wx05 | 0 | Bỏ cả vòng thì ca xanh rỗng. Trên H, tuple cố định ở dòng 2593 có đúng hai cặp. Đã quan sát đủ bốn lần đọc và gây đỏ riêng từng tệp. N10 không yêu cầu ca tự phát hiện việc xoá thân kiểm thử của chính nó. |

### Windows M3 · `required`

Chạy `git diff --name-only HEAD^...HEAD` và `git diff -U0 HEAD^...HEAD`, rc 0. Lọc dòng thêm, bỏ tiêu đề `+++`, đếm bằng Python với `re.search` theo danh sách ở bước 2, rc 0, kết quả `M3 75 []`. Đếm dòng khai `^windows: required` trong SPEC bằng `awk`, rc 0, kết quả 0.

1. Không thuộc làn lưu trữ M8. Cây lưu trữ chỉ dùng làm dữ liệu N1.
2. Hai đường dẫn `ops/*.py` không khớp các đuôi hay vùng bắt buộc ở bước này. Không có dòng mới nào chứa `os.name`, `sys.platform`, `platform.system`, `subprocess`, `encoding=`, `os.sep` hay `pathlib`. Đặc tả không khai bắt buộc. Các đột biến N11 của reviewer ở ngoài diff.
3. Hai tệp Python trên nằm ngoài các nhóm được miễn.
4. **Reviewer chốt `required`.** Phần test mới thay PATH của tiến trình, phân giải đường dẫn tạm, kiểm tra các thư mục cha và đo EOL checkout. Chính bộ test này đã ghi nhận WinError 206 với thư mục tạm ở dòng 41–49. Thuộc tính LF và các phép thử CRLF trên Linux chưa xác nhận hành vi đường dẫn và môi trường trên Windows. Cần so B/H trên máy Windows của chủ kho theo M3 trước khi công nhận mốc đó.

## Giới hạn và đối chiếu đầu cuối

- **N9 chưa đo, chưa đạt.** Cả hai đường dẫn thuộc M9. Sau push cần run `ci-dot-bien-du.yml` đúng H và tất cả job thành công. Các phép đo cục bộ chỉ xác nhận bộ kiểm thử của tệp. Chưa đo Windows, CI PR, connector hay quyết định của chủ kho trên H.
- Đầu và cuối, chạy `git status --porcelain=v1 --ignored --untracked-files=all`, `git diff --exit-code`, `git diff --cached --exit-code`, `git rev-parse HEAD HEAD^{tree} HEAD^` và `sha256sum cay-kho/.git/index`. Tất cả rc 0, không có dòng trạng thái, cùng H/tree/B và cùng băm index `55df4536f4f3755b897d9004c97eec7d534e8ed7d8f20f2c9ebcc5dfc8911294`.
- Đo từ gốc giao việc cho cả `cay-kho` và `kho.git` bằng `find "$root" -type f -print0 | sort -z | xargs -0 sha256sum | sha256sum`, kèm danh sách `find "$root" -printf '%m %y %p %l\0'` sắp theo byte, và băm SPEC, diff, numstat, evidence. `cmp` hai snapshot rc 0, cùng SHA-256 `679d303ff967aba641415a7284f64461cf642551a0ffd9e792836496bee78599`. Chỉ chứng minh không thấy chênh lệch ở hai mốc. Phép đo không phát hiện được một lần ghi rồi hoàn nguyên giữa hai mốc.

KET_LUAN: approve

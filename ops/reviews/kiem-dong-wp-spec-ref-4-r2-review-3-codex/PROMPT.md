# Review mã offline — packet `kiem-dong-wp-spec-ref-4` revision 2, lượt 3

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.

## Đối tượng
- Kho ducthangho/tra-luat, bản làm việc `./clone`, detached tại **H3 = `1c43b0b0223992cee2753667ef19204732d37815`**.
  Kiểm `git -C clone rev-parse HEAD` bằng H3 trước; lệch thì dừng. Cha của H3 là H2 = `6b586aa169e96dfdcc5c8af93111ebac1f991da3`
  (đối tượng lượt 2); cha của H2 là H1 = `16771de3aa0cc7fce72bf54e229d0a98b8db7f94` (lượt 1). Nền thực dùng `origin/master` = `5ffa0ac99a422550e68fe8f741a25913b918bb5d`; `continuation_base` `208b803`.
  Diff toàn packet: `git -C clone diff 5ffa0ac..H3`; diff của bản vá lượt này: `git -C clone diff H2..H3` (chỉ test).
- Đặc tả đóng băng `./spec.md`, sha256 `e4bce0e9bb05656e78e51106aac1eea62c2ce33338296e3c98d203967a82aa51` (kiểm trước).
- Lượt 2 (lượt liền trước): `./luot2/VERDICT.md` và `./luot2/ma-2.json`. Đọc kỹ, đặc biệt F01–F04, X01–X16, C01–C05 và bảng N3.
  Lượt 1 đã đóng F05 (lớp `ruff-baseline-drift`) ở lượt 2 theo miễn N4.
- Hồ sơ trên Issue #1985 (chỉ để đọc, đã chép nguyên ý vào đây, không cần mạng). Lượt 1 ở `./luot1/` nếu cần đối chiếu:
  - Mục sổ `xet_lai_cach_lam` (issuecomment-8109848175), neo lượt mã 1 cho hai lớp `spec-ref-acceptance-coverage` và
    `acceptance-observation` (lần tính thứ 3 của mỗi lớp theo §5b đặc tả). Cách làm mới: mỗi hàng N2 khai BƯỚC DỪNG của Q1; ca so
    nguyên văn lý do và chuỗi lệnh git (argv) của `_kiem_spec_ref`; tiêm lỗi nhắm đúng một lệnh, đếm số lần tiêm; N1 so mọi dòng
    chứa `D4` trên cả hai luồng; rc ngoài {0, 12} là CLI sập; thêm ca CLI null/required null/KHÔNG ĐO ĐƯỢC/D1 hỏng/D2 hỏng.
  - Chủ kho miễn N4 theo nguyên văn (ghi hộ, issuecomment-8109977596): *"chấp nhận phép đo ruff F là đa tập (code, filename,
    message) của ứng viên bằng của nền thực dùng origin/master 5ffa0ac99a422550e68fe8f741a25913b918bb5d, thay cho continuation_base
    208b803. Lý do: master đã sửa hai tệp của write set ở PR #1993; ba thông báo F811 chỉ lệch số dòng do master, không do packet."*
    Đo N4 theo tiêu chí đã miễn này (so với 5ffa0ac) và kết luận F05 theo đó.
  - Mục sổ `xet_lai_cach_lam` lượt 2 (issuecomment-8110298130), lần tính thứ 4 của hai lớp. Cách làm mới: lập bảng ranh giới cho
    từng điều kiện con của Q1 với hàng bác và hàng nhận ở cả hai phía; đếm số lần băm của `_kiem_spec_ref`; ca trong tiến trình
    đếm lời gọi `_kiem_spec_ref` khi D1 hỏng/đạt; ca CLI cho mọi bước bác có khoá; lỗi dựng kho và kho không OID40 là CliSapDo.
- Lưu ý đếm lớp (ADR-0069 Q4, §5b): hai lớp `spec-ref-acceptance-coverage` và `acceptance-observation` đang ở lần tính 4. Nếu lượt
  này có finding thuộc một trong hai lớp thì đó là lần tính 5: dừng cứng, packet tách. Vì vậy hãy phân lớp chính xác, và chỉ báo
  finding P0–P2 khi có bằng chứng tự đo; không gộp hay tách lớp để né hay để ép ngưỡng. Độ nhạy câu chữ (kiểu C01–C05) là lựa chọn đã
  ghi sổ, không phải finding. Finding P3 (nit) không chặn approve.

## Việc phải làm
1. ĐỐI CHIẾU LƯỢT TRƯỚC: xếp từng F01–F04 của lượt 2 vào một trong bốn nhãn, kèm bằng chứng tự đo trên H3 (chạy lại mọi đột biến của
   lượt 1 và lượt 2 — gồm X01–X16 — với cùng ý nghĩa, và các phép đo † của lượt 2: GIT_DEFAULT_HASH=sha256, lỗi `_g`).
2. Review lại toàn diff `5ffa0ac..H3` theo Q1–Q4 và N1–N2 như lượt 1; tìm lỗi mới do bản vá sinh ra (vd ca tự đúng theo chính bảng
   kỳ vọng của nó mà không đo hành vi, hàm `_sr_doi` dựng kỳ vọng sai cùng chiều với mã, kỳ vọng bám chuỗi đến mức đột biến vô hại
   cũng giết, ca phụ thuộc thứ tự/nền).
3. N3 nghĩa vụ 1 (bắt buộc): bảng đột biến đầy đủ trên H3 như lượt 1 (nguyên bản · biến thể · ca phân biệt · kết quả · đối chứng),
   gồm mọi đột biến lượt 1 và các đột biến mới bạn thấy cần. Cách chạy ca:
   ```
   cd clone && PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
   import sys, tempfile; from pathlib import Path
   sys.path.insert(0, ".claude/dev"); import packet_loop_test as T
   k = T.chay_suite(T.CANONICAL, Path(tempfile.mkdtemp()), {n for n, _ in T.CASES if n.startswith("sr1985")})
   [print(n, "OK" if v is None else f"DO {type(v).__name__}: {v}") for n, v in k.items()]
   PY
   ```
   Đột biến: chép cả `.claude/dev` sang thư mục tạm, sửa bản sao, truyền `script` là bản sao `packet_loop.py`. Kết quả `str` = giết;
   `_TinDungGia` = không tính. Không sửa tệp trong `clone`. Đầu vào đường dẫn bất thường đã có trong `_SR_BANG`; đừng tự soạn chuỗi
   dựng đường dẫn thoát cây — cần thì mô tả bằng lời.
4. N4 theo miễn của chủ kho: `python3 -m ruff check --select F --output-format json` hai tệp, đa tập H3 so 5ffa0ac.
5. M3: phân loại theo đúng thứ tự ADR-0060 M3 (lượt Windows chạy riêng sau review).

## Đầu ra
- `./out/VERDICT.md` ghi tăng dần, có mục `ĐỐI CHIẾU LƯỢT TRƯỚC`, findings, bảng lớp, bảng đột biến N3, N1/N2/N4, M3.
- `verdict_lop.v1` vào `{KET_QUA_FILE}`: `packet_id`="kiem-dong-wp-spec-ref-4", `loai`="ma", `luot`=3, `doi_tuong`=H3,
  `luc` UTC hiện tại, `reviewer`={"provider":"openai_codex","model_family":"openai"}, `nguon`="out/VERDICT.md", `doi_chieu` phủ
  đúng F01–F04 của lượt 2 (giữ `id` và `class_slug`; finding không phải ĐÃ VÁ THẬT thì mang sang `findings` cùng id). Tự kiểm:
  `python3 clone/.claude/dev/packet_loop.py kiem-verdict {KET_QUA_FILE} --truoc luot2/ma-2.json` phải rc 0.
- Không sửa `clone`, không push, không gọi mạng ngoài test.

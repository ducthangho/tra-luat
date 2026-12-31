verdict: changes_requested
reviewed_sha: 1a870743924a3b71934cf412848ca73860e54481
spec_sha256: 30cd0cce1535e2045908a63790ae9c9f6f071e51c2dd00e858decc3390c7ac64

## Kết luận tạm trước bộ đầy đủ

Đã xác minh HEAD của checkout đặc tả và SHA-256 của tệp, cả trên đĩa lẫn trong object commit. Hai ca z xanh trên T (rc 0). Trên mã B, cả hai đỏ đúng tiền tố (rc 3), không phải lỗi dựng ca. Đang phản chứng phạm vi canh của G1–G3. Chốt tạm Windows là `not_required`, bước 4 M3: hai tệp Python, không khớp từ khóa của bước 2, không thuộc diện tài liệu của bước 3. Verdict ở đầu giữ `blocked` trong khi đo.

## Neo và phạm vi review

- `git -C cay-kho rev-parse HEAD` trả đúng `1a870743924a3b71934cf412848ca73860e54481`. SHA-256 của tệp đặc tả trên đĩa và của blob đọc qua commit đều đúng `30cd0cce1535e2045908a63790ae9c9f6f071e51c2dd00e858decc3390c7ac64`.
- SHA-256 của bản vá đúng `58cc4c19188eb582fc496d6464ed98c2de8c2f517c2de495e25ab6189cd8855d`. B dựng là `d03e284e469675ee5b90cb92afc7a91934f862f7`. T dựng là `919b41eda6858d14c1292a94132a2fe485cdc461`, cây `e18688d2ad34c81f12bd85bf74c5513ed926f893`. Cả bốn blob và hai mode 100644 ở mỗi cây khớp bảng. Mã B ở `cay-kho` trùng blob B dựng.
- Review độc lập bằng OpenAI Codex, họ GPT, qua Codex CLI, transport machine, trên Linux. Git thử nghiệm bị giới hạn ở giao thức `file`. Thư mục tạm, fixture và log ở `review-wp2002/`. Bản A1 xóa môi trường nên dùng shim `mktemp` trên PATH để đặt đúng thư mục tạm.

## ĐỐI CHIẾU PACKET TRƯỚC

| wp1995 | Kết luận và bằng chứng tự đo |
|---|---|
| F05 P2 | **VÁ HỜ theo lớp.** Hai biểu hiện cũ đã có đối chứng đỏ. Đổi cụm `gương lệch` làm A3 in `A3 DO`; đột biến bỏ đo lại khi làm thật trong bảng bị z02 giết. Hai ca mới qua trên T và đỏ đúng tiền tố trên B, bốn mảnh z giết 25/25. Tuy vậy, cả hai ca cho qua biến thể chấp nhận SHA lệch riêng ở `pr --ap-dung`; phép thử độc lập làm biến thể đóng PR #5 mà B và T đều giữ mở. Còn chỗ trống ở `--toi-da 100` của lịch và ở packet chạy khô. Xem F01. |
| F06 P3 | **VÁ HỜ ở bảng phạm vi.** Phân biệt PR đã vá thật. Với head SHA không khớp, B/T toàn kho ghi `khong_do_duoc`, còn B/T `--packet --land-pr` ghi `se_lam` cho #12. Mô tả trần đặt tag còn sai nếu hiểu trần áp cho số nhánh được đặt tag. B/T với `--toi-da 1` vẫn tạo hai tag cho hai nhánh được D5.3 giữ. Xem F02. |
| F07 P2 | **ĐÃ VÁ THẬT.** Tự dựng lại wp1995 r3 từ B và patch cũ, xác nhận cùng blob mã `d9227af2…`; classifier trả `required` với dòng thêm `read_text(encoding="utf-8")`. wp2002 trên đúng B..T trả `unknown`, không có dòng mới chứa từ khóa M3, và K6 đi đúng nhánh đòi chốt chủ kho. |

Đây là lượt 1 của wp2002. Trường `doi_chieu` của bản ghi máy để rỗng. Căn cứ mục kế thừa và ADR-0069 Q4, F01 và F02 mỗi lớp đến lần xuất hiện thứ ba. Mỗi lớp cần mục sổ xét lại cách làm neo đúng lượt trước khi tiếp tục vá. Tình trạng sổ trên Issue **KHÔNG ĐO ĐƯỢC** offline.

## BẢNG LỚP

| class_slug | Finding | Trạng thái | Phạm vi đã quét |
|---|---|---|---|
| `nghiem-thu-khong-phu-tung-chot` | F01 | Mở, P2 | Vết fetch/so ref, lệch thêm/mất/đổi SHA, tag, dừng do lỗi Git, biên nhận, GitHub, tín hiệu, toàn kho/packet, chạy khô/làm thật, cờ của workflow và A1–A4. |
| `pham-vi-tham-quyen-xoa` | F02 | Mở, P3 | D1/D3–D9, nơi gọi và các cờ thật, chốt CAS, cả hai đường đóng PR, giới hạn tạo tag, bảng quyền chủ kho. |
| `phan-biet-loi-git-voi-guong-lech` | F03 | Mở, P3 | Cách `git_ra` kết hợp đối số và stderr với `Dung`, điều kiện substring trong `boc.py`, đường gọi trực tiếp và qua bọc. |
| `phan-loai-cong-windows-sai` | F07 wp1995 | Đóng trong đối chiếu | Diff, từ khóa, đối chứng patch cũ và nhánh K6. |

Các lớp kế thừa liên quan chọn và gỡ thư mục, sao lưu, neo và trạng thái ứng viên không mở lại. Diff mã chỉ ở `dung_guong`; đường `may` và REST được đối chiếu B/T bên dưới.

## FINDING

### F01 · P2 · `nghiem-thu-khong-phu-tung-chot` · G1–G2 và A2

[Ma trận z01](cay-T/ops/don_rac_test.py#L1484) kiểm thêm, mất và đổi SHA ở đường chạy khô toàn kho. [z02](cay-T/ops/don_rac_test.py#L1546) làm thật ở năm cách gọi, song chỉ thêm nhánh `zz*` trỏ master và không truyền `--toi-da` của lịch. Hai ca vì vậy không bảo vệ chốt so SHA ở đường thật, cũng bỏ hở việc đo lại ở packet chạy khô và lịch có trần.

- **Đóng PR từ gương cũ.** Trong bản sao, thêm nhánh chấp nhận khi hai tập tên bằng nhau riêng ở `pr --ap-dung`. Hai ca z cùng rc 0. Tái hiện bằng `python3 -B review-wp2002/hunt.py extra`: tạo PR #5 với head cũ đã gộp, đổi ref máy chủ sang commit chưa gộp ngay sau fetch, giữ SHA cũ trong phản hồi của GitHub giả. B ra rc 3, không PATCH. T fetch lại, ra `khong_do_duoc`, không PATCH. Biến thể nhận gương cũ, gửi PATCH và ghi `da_lam`. Mã T đóng băng vượt qua phản chứng này, còn A2 hiện vẫn cho qua biến thể.
- **Mất đo lại ở chế độ có thật.** `hunt.py cap` đổi số lần đo thành một khi có `--toi-da`. Hai ca z cùng rc 0. Trên đúng `nhanh --ap-dung --toi-da 100` với một lần lệch, T rc 0, có biên nhận, xoá nhánh `x` đã gộp. Biến thể rc 3, không biên nhận, giữ `x`. `hunt.py extra` cũng đo biến thể chỉ tắt đo lại ở packet chạy khô: `nhanh --packet --dot 1` sau một lần lệch trên T rc 0 và có biên nhận, trên biến thể rc 3 và không biên nhận. Cả hai ca z đều bỏ lọt biến thể này.
- **Cùng lớp, mức nhẹ hơn.** `z01` kiểm chuỗi thông báo con. Đột biến nối hậu tố vào thông điệp lệch vẫn qua cả hai ca. Nếu đặc tả cần cả dòng nguyên văn, chuẩn hóa newline rồi so cả dòng. Câu “tập ... bằng đúng tập trên máy chủ” ở z01 nên ghi “tập ứng viên, trừ nhánh mặc định”; mã ca kiểm đúng tập con này.

Vá theo lớp bằng cách ghép kiểu thay đổi ref với chế độ CLI tại nơi tiêu thụ gương. Với `pr --ap-dung`, giữ SHA cũ trong fixture GitHub và đổi đầu nhánh sang commit chưa gộp. Với lịch dùng đúng `--ap-dung --toi-da 100`. Chạy ba đường packet cả khi có và khi thiếu `--ap-dung`. Giữ đối chứng khớp ngay, lệch rồi khớp, và hết ba lần. Chốt tối thiểu của hàng PR đổi SHA:

```python
bang(rc == 0 and tt(bn, "pr", "#5") == ("khong_do_duoc", None), "dùng SHA gương cũ")
bang(k.st["pulls"]["5"]["state"] == "open", "PR bị đóng")
bang(not any(x.startswith("PATCH ") for x in k.st["log"]), "gọi PATCH khi head đã đổi")
```

### F02 · P3 · `pham-vi-tham-quyen-xoa` · bảng `pham_vi_e`

Cụm “trong trần mỗi lượt” ở [hàng lịch](cay-kho/ops/specs/wp2002-r1.md#L178) đặt cạnh mô tả tag. [Mã](cay-T/ops/don_rac.py#L389) chặn ứng viên sau khi bộ đếm đạt trần, nhưng chỉ tăng bộ đếm ngay trước lần thử push xoá nhánh. Tag có thể được tạo trước khi D5.3/D5.4 hoặc chốt khác giữ nhánh. Trong kho giả, với hai nhánh đang là head của PR mở, `--toi-da 1` cho hai tag `da_lam` và hai nhánh `giu/D5.3` ở cả B và T. Ghi rõ trần tính lượt thử xoá nhánh và một nhánh đã đặt tag vẫn có thể bị giữ. Phân biệt này mô tả hành vi đang có.

### F03 · P3 · `phan-biet-loi-git-voi-guong-lech` · câu chữ G3

**Có sẵn ở B.** G3 nói lỗi Git không được mang cụm `gương lệch`. [`git_ra`](cay-T/ops/don_rac.py#L68) đưa stderr và đối số của Git vào thông điệp, còn [bộ bọc](boc.py#L75) dò chuỗi con trong toàn bộ lý do. Khi Git giả trả rc 128 và stderr `remote: gương lệch (fixture)`, cả B/T trực tiếp dừng sau một phép đo, còn qua bộ bọc đều đo ba lần, rc 3, không biên nhận, không gọi GitHub. Hợp đồng hiện có phân biệt được dòng thông báo tự sinh với lỗi Git thông thường. Ghi rõ ngoại lệ trùng chuỗi và chuyển việc dùng tín hiệu có cấu trúc sang đường bộ bọc của #1997.

## ĐỐI CHIẾU G1–G3

| Điều | Đối chiếu với T |
|---|---|
| G1 · thứ tự, điều kiện và trần | `dung_guong` fetch với prune và force, lấy heads và tags, đọc `ls-remote --heads`, đọc heads của gương, so rồi dùng ngay nếu khớp. Với `nhanh` và `pr` có tối đa ba phép đo tổng cộng và không có lệnh chờ. `TienDo` gọi cùng hàm trước khi hỏi GitHub ở mọi chế độ. z01 đo vết `FLR` đến `FLRFLRFLR`, z02 làm thật ở năm đường, phép thử thêm xác nhận packet chạy khô và lịch có trần. |
| G1 · cạn số lần | Chính biểu thức thông báo của B, lấy tập thiếu/thừa ở lần cuối và hiển thị tối đa năm phần tử mỗi bên. z01/z02 xác nhận rc 3, không ghi biên nhận mới, không hỏi GitHub. z02 xác nhận máy chủ chỉ khác ba ref do fixture thêm. |
| G2 · không dùng heads lệch | So hai tập đầy đủ `(tên, SHA)` hai chiều. Trong phép thử đổi SHA khi chạy `pr --ap-dung`, T làm mới gương, giữ PR mở. Tag được fetch lại nhưng chỉ heads là tập được xác minh trên máy chủ, đúng phạm vi nêu ở đặc tả. |
| G2 · lỗi Git | Mỗi lệnh của chu kỳ dùng `git_ra`. Mã thoát Git khác 0 ném `Dung(3)` ra khỏi vòng, trước khi `TienDo` gọi GitHub. z01 đo lỗi ở F/L/R cho từng lần hợp lệ với các lần trước đã lệch. |
| G3 · `may` trực tiếp | B/T cùng một phép đo. Lệch dẫn rc 3 với cùng tín hiệu; lỗi Git thường cũng dừng rc 3. Khi gương khớp và `gh` lỗi, B/T đều dừng sau lần gọi GitHub đầu, không REST và không biên nhận. |
| G3 · `may` qua bọc | A3 của B/T cùng `[(0, True, 1), (0, True, 2), (0, True, 3), (3, False, 3)]`. Khi lệch lần đầu rồi khớp, probe cho B/T cùng hai lần đo. Khi `gh` hỏng, cả hai gọi REST giả và xong với một phép đo. Trường hợp stderr chứa chính cụm tín hiệu là giới hạn có sẵn ở F03. |

Biên an toàn có sẵn ở B: Git chỉ đối chiếu tags qua lần fetch, và ref có thể đổi sau lúc so heads. Xoá nhánh neo SHA bằng `--force-with-lease`. Đóng PR gửi PATCH theo số PR; đường lịch đối chiếu SHA GitHub với gương trước khi quyết định, đường packet dùng bằng chứng land và phạm vi lease. Lượt review này **KHÔNG ĐO ĐƯỢC** phản hồi thực của GitHub khi ref đổi sau khi gương đã khớp. Dữ liệu refs/objects hỏng phức tạp **KHÔNG ĐO ĐƯỢC**; hướng phản chứng là ép Git lỗi khi mở object hoặc khi liệt kê refs rồi kiểm B/T dừng trước API và không tạo biên nhận mới.

## BẢNG SĂN

Lệnh chạy từ gốc sandbox. Trong các phép đo Git đặt `TMPDIR=$PWD/review-wp2002/tmp` và `GIT_ALLOW_PROTOCOL=file`. Log đầy đủ nằm ở `review-wp2002/logs/`.

| Hướng | Lệnh | Output thật, trích |
|---|---|---|
| Đối chứng âm trên B | `DON_RAC_MA="$PWD/cay-kho/ops/don_rac.py" python3 -B cay-T/ops/don_rac_test.py --mot-ca <từng-ca-z>` | `DO:z01_guong_lech_thi_do_lai:nhanh them lệch 1 hỏng '': rc=3, ('FLR', '')`; `DO:z02_moi_che_do_do_lai_nhu_nhau:nhanh {} lệch 2: rc=3, khác lượt khớp ngay`. Cả hai rc 3. |
| Lỗi dựng ca khác lỗi chốt | `bash review-wp2002/controls.sh` | `HONG:z01_guong_lech_thi_do_lai:FileNotFoundError`; `A2 setup-error control rc=4`. |
| Dùng SHA cũ ở đường đóng PR thật | `python3 -B review-wp2002/hunt.py mut` và `python3 -B review-wp2002/hunt.py extra` | `MUT apply_sha z01 rc=0`, `MUT apply_sha z02 rc=0`. `race B rc=3 ... PR5=open PATCH=0`; `race T rc=0 ... PR5=open PATCH=0 receipt=('khong_do_duoc', None)`; `race apply_sha rc=0 ... PR5=closed PATCH=1 receipt=('da_lam', None)`. |
| Packet chạy khô sau lần lệch | `python3 -B review-wp2002/hunt.py mut` và `python3 -B review-wp2002/hunt.py extra` | Hai ca đột biến rc 0. `dry-packet T rc=0 receipt=True GH=2`; `dry-packet dry_packet mutant rc=3 receipt=False GH=0`. |
| Đúng cờ lịch làm thật | `python3 -B review-wp2002/hunt.py cap` | Hai ca đột biến rc 0. `schedule-cap T rc=0 receipt=True x_exists=False GH=5`; `schedule-cap schedule_cap mutant rc=3 receipt=False x_exists=True GH=0`. |
| Hành vi bọc khi lệch và khi `gh` hỏng | `python3 -B review-wp2002/hunt.py may` | B/T trực tiếp `drift rc=3 receipt=False trace=FL REST=0`; qua bọc `drift rc=0 receipt=True trace=FLFLGG REST=2`. Với lỗi `gh`, trực tiếp `rc=3 ... trace=FLG REST=0`; qua bọc `rc=0 ... trace=FLGG REST=2`. |
| Lỗi Git thường và lỗi chứa tín hiệu | `python3 -B review-wp2002/hunt.py may` | B/T qua bọc, lỗi thường `rc=3 receipt=False trace=FL REST=0 phrase=False`; lỗi chứa cụm `rc=3 receipt=False trace=FLFLFL REST=0 phrase=True`. |
| Phạm vi PR hậu merge và trần tag | `python3 -B review-wp2002/hunt.py extra` | B/T toàn kho `#12=('khong_do_duoc', None)`, packet `#12=('se_lam', None)`. Cùng `tag cap ... [('luu-tru/x', 'da_lam', None), ('x', 'giu', 'D5.3'), ('luu-tru/y', 'da_lam', None), ('y', 'giu', 'D5.3')]`. |
| A1 đúng, sai cây và sai mode | `bash review-wp2002/accept.sh` | `A1 cmp = MATCH (4 placeholders)`; `A1 DAT e18688d2ad34c81f12bd85bf74c5513ed926f893`; `A1 DO: T co cay 072c6d0f5988c16d6d87d8f64d4166b011991bd8, dung ra e18688d2ad34c81f12bd85bf74c5513ed926f893`; `A1 DO: mode sai ...: 100644\n100755`. Ba lượt rc 0, đúng hợp đồng đọc stdout. |
| Tín hiệu A3 và giới hạn tầng bọc | `bash review-wp2002/controls.sh` | `A3 DO [(0, True, 1), (3, False, 1), (3, False, 1), (3, False, 1)]` khi mất cụm. Mã T cho `may` tự đo ba lần in `A3 DO [(0, True, 1), (0, True, 2), (0, True, 3), (0, True, 4)]`. |
| A4 đỏ theo hai lệnh và theo artifact thiếu | `python3 -B review-wp2002/measure.py schedule` | `A4 fixture none step_rc=0 receipts=['nhanh.json', 'pr.json'] verdict=DAT`; lỗi nhanh `step_rc=3 receipts=[]`; lỗi pr `step_rc=3 receipts=['nhanh.json']`; mất biên nhận pr dù rc 0 vẫn `verdict=DO`. |
| M3 và K6 | `python3 -B review-wp2002/measure.py windows` và `bash review-wp2002/controls.sh` | `M3 new line hits []`, `M3 actual unknown`, `M3 control required required`, `wp1995 control classifier required`, `K6 no_owner rc=12`, `K6 owner_not_required rc=0`, `M9 path trigger True`. |

## BẢNG ĐO

| Mục | Trạng thái và bằng chứng |
|---|---|
| A1 | **Đạt trên T dựng.** So byte khối Bash sau khi thay đúng bốn chỗ điền bằng `"$@"` trùng `a1-02.sh`. Thử đúng/sai cây/sai mode ở bản sao, lần lượt DAT/DO/DO. |
| A2 · hai ca và 25 đột biến mới | **Đạt phép đo đã ghi.** Hai lệnh `python3 -B cay-T/ops/don_rac_test.py --mot-ca …` trên T rc 0; khi trỏ mã B, rc 3 và đúng tiền tố. Bốn tiến trình song song `python3 -B manh.py cay-T <i> 4 z` trả ca lần lượt 1/1, 1/1, 0/0, 0/0 và đột biến 6/6, 6/6, 7/7, 6/6. Tổng 2/2 và 25/25; mọi mảnh rc 0 và không có dòng `HONG`. Hạn chế của nghiệm thu ở F01. |
| A2 · bộ đầy đủ | **Đạt trên T dựng.** Sau kết luận tạm, chạy song song `python3 -B manh.py cay-T <i> 4`. Mảnh 0: 20/20 ca, 43/43 đột biến, 1/1 tự kiểm. Mảnh 1–3 mỗi mảnh: 19/19 ca, 43/43 đột biến, 2/2 tự kiểm. Tổng **77/77 ca, 172/172 đột biến, 7/7 tự kiểm**, bốn rc 0, không có mục hỏng. Đây là nhánh nghiệm thu chia mảnh. |
| A2 · lint, diff và CI | Ruff `0.17.8` khớp bản CI ghim. `python3 -B -m ruff check --no-cache --select F cay-T/ops/don_rac.py cay-T/ops/don_rac_test.py` in `All checks passed!`. `git -C cay-T diff --check HEAD^ HEAD` rc 0. `scripts/tl.py --selftest` được bỏ theo chỉ thị lượt này. CI trên PR, `full_mutant_audit` của K7, connector và audit người trên H thật **KHÔNG ĐO ĐƯỢC** offline. |
| A3 | **Đạt.** Chạy nguyên khối Python của đặc tả với `boc.py`, ra `A3 DAT [(0, True, 1), (0, True, 2), (0, True, 3), (3, False, 3)]`. Đối chứng B cho cùng kết quả. Hai biến thể ở bảng săn in DO dù tiến trình script kết thúc bình thường. |
| A4 | **KHÔNG ĐO ĐƯỢC sau land.** Workflow checkout `github.sha`, hai lệnh cùng bước `set -euo pipefail`, upload `out/` kể cả khi bước lỗi. Lấy đúng khối bước làm phép thử Linux với remote cục bộ, GitHub giả và chạy khô. Hai lỗi bước và thiếu một biên nhận đều làm điều kiện đỏ. Cần lượt lịch thật đầu tiên mới có số đo hậu land. |
| Kích thước | **Đạt.** `git -C cay-T diff --numstat HEAD^ HEAD` ra `13 12 ops/don_rac.py` và `127 1 ops/don_rac_test.py`, đúng hai tệp và 140 dòng thêm. ADR-0053 cho 6/450, OID đã khai có tệp ADR (rc 0), cha thứ nhất chưa có (rc 128), clone không shallow và OID có trong first-parent của snapshot `origin/master`. Độ mới của ref **KHÔNG ĐO ĐƯỢC** offline. |
| `pham_vi_e` | Diff chỉ đổi số lần thử tiền đo. D5.4 tiếp tục đòi gương khớp, D5.5 giữ CAS, D6/D7 là đường lịch và M7/D1/D3/D4/D7 là đường hậu merge. Việc tạo tag lịch rộng hơn tập nhánh hồ sơ D4 đã có trong DON-RAC-C, có căn cứ Q1 ở đặc tả `wp1793-r2.md` tại `663f9fd5…`. Không mở thêm thao tác E4 hay đổi quyền E5. Ranh giới của cờ trần ghi ở F02. |
| Việc cần chủ kho | QĐ2 của ADR-0067 đặt điều kiện Mission đã duyệt cho tự đóng băng. Việc plan #1506 hiện có wp2002 và các comment quyền thật **KHÔNG ĐO ĐƯỢC** offline. `NGUOI_CO_THAM_QUYEN` của `lease_publish.py` hiện chỉ có `ducthangho`. Hàng cấp lease, audit uỷ quyền và tự merge trong ADR-0067 đợi cổng chuyển tiếp. Audit người là một đường K4 khi sử dụng, duyệt merge theo M7 neo đúng H. Miễn cổng cần comment của chủ kho với mã, neo và lý do. Thử được K6 theo bảng săn, còn chốt và biên nhận chủ kho thực **KHÔNG ĐO ĐƯỢC**. |

## CHỐT WINDOWS

`windows: not_required` theo ADR-0060 M3 bước 4, trên đúng B..T.

1. Bước 1 không khớp, đây là diff hai tệp Python ngoài làn lưu trữ.
2. Bước 2 không khớp. Không có đường dẫn thuộc nhóm bắt buộc, không có dòng thêm hoặc sửa chứa từ khóa M3, và đặc tả khai `unknown`.
3. Bước 3 không khớp vì hai tệp đều là mã `ops/*.py`.
4. Classifier trả `unknown`. Hai lệnh có đường thực thi thay đổi chạy trong lịch Ubuntu và shell hậu merge. Vòng lặp chỉ lặp các lệnh Git hiện có. `may`, đường hai máy Windows đang dùng, vẫn đo một lần trong mã, và A3 xác nhận hành vi qua bộ bọc trên Linux. Nhật ký ASUS kèm đặc tả mang đúng hai blob T và blob mã B, ghi 2/2 trên T và 0/2 trên B cho hai ca mới. Lượt này chỉ đối chiếu nhật ký có sẵn, không đo lại trên máy Windows.

K6 trên diff này vẫn cần dòng `windows: <H> not_required` của chủ kho trên H thật. Phép thử chỉ dùng comment fixture và xác nhận cổng chuyển từ rc 12 sang 0.

## Kết luận

`changes_requested` theo M1. Có 0 P0, 0 P1, 1 P2 và 2 P3 mở. Cả hai checkout sạch ở lần đọc cuối.

Biên nhận `dac_ta-1.json` qua `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-1.json` với rc 0. Bản `ket-qua.json` tại đường dẫn người gọi chỉ định trùng byte với biên nhận.

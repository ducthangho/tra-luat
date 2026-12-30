# Review mã lượt 3: DON-RAC-CHI-THEM-LY-DO-DUNG r2 g2 (Issue #2167)

Áp ADR-0060 và ADR-0068 của repo này. Bạn là reviewer độc lập (họ OpenAI), không có quyền ghi vào kho. Đây là review MÃ. Thư mục làm việc là clone kho tại đúng SHA ứng viên 287fb35560af55962bd53a344800e33770422dfb: commit merge master 9dbca2751c5aef61d3ad2f127313a064a1f289ab vào 864589e9eed8dc73c62a47bd3500af319039f41a. Chưa push.
Bạn ĐƯỢC chạy lệnh để đo: ca chọn lọc, phản chứng tự viết, đột biến. Mọi tệp bạn tạo đặt trong /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap; muốn sửa mã để thử thì dùng git clone --shared sang đó (đúng một bản, đừng chép cả .git; ổ đĩa còn khoảng 7 GB). KHÔNG sửa, commit hay đổi gì trong thư mục làm việc. KHÔNG push, KHÔNG gọi gh, KHÔNG gọi API nào ngoài mạng, KHÔNG đọc hay in biến môi trường, khoá, token, ~/.codex, ~/.claude, ~/.config. Dẫn chứng dạng tệp:dòng. Máy 4 nhân: chạy tối đa 3 tiến trình song song. Đặt PYTHONDONTWRITEBYTECODE=1.

## Đối tượng
- Diff: git diff 9dbca2751c5aef61d3ad2f127313a064a1f289ab 287fb35560af55962bd53a344800e33770422dfb, hai tệp: ops/don_rac.py thêm 59 dòng, xoá 0; ops/don_rac_test.py thêm 220, xoá 1.
- Đặc tả r2 đã đóng băng, chủ kho duyệt băm 9eef2794ff736b0759a6de0a6992fa35304f059a658c554d1839b04b86c5c05f: chép ở cuối prompt, và ở commit a751199601f217552bef3f89d20cdc862ea071f9 (đã có trong clone). Đặc tả không phải đối tượng review.
- Công cụ đo ở cùng commit ấy, thư mục ops/specs/DON-RAC-CHI-THEM-LY-DO-DUNG: do_don_dieu.py OPS MA_NEN [REGEX_CA] (T4, khoảng hai phút), do_don_dieu_thu.py (T4a), do_bien_gio.py (T4b), do_ca.py KHO, do_dot_bien.py KHO (khoảng tám phút). MA_NEN là tệp ops/don_rac.py của 9dbca2751c5aef61d3ad2f127313a064a1f289ab, đặt cạnh lease_publish.py và bien_nhan_v2.py cùng commit. Một ca: python3 ops/don_rac_test.py --mot-ca TEN.
- Luật: docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md; docs/PROTOCOL_DA_PHIEN.md; docs/adr/ 0053, 0060, 0067, 0068, 0069, 0072.
- Lịch sử: lượt mã 1 và 2 approve 0 finding, trên mã theo r1 (864589e9 và 4f0016ba). #2165 vào master trước và đổi lượt đầu thành đổi tên, nên có r2. Lượt đặc tả 2 approve với C02 (P3, oracle-dot-bien-dung-nguyen-nhan): r2162b chấm theo nguyên văn một câu lỗi. ops/don_rac.py ở SHA này giống từng byte với bản thử bạn đã đọc ở lượt ấy; tệp test khác bản thử ở r2162a, b, g, h và một chú thích của e.

## Số đo đã có
Trên bản thử r2: 114/114 ca, 326/326 đột biến, 15/15 tự kiểm, T4 rc 0 (197 giống hệt, 22 dừng sớm, 0 vi phạm), T4a 9/9, T4b 12/12. Trên đúng SHA này: 114/114 ca, 21/21 đột biến r2162, 8/8 tự kiểm r2162, ruff F, git diff --check, doctrine-scan, adr-song sạch. Theo ADR-0072 Q1, selftest, trọn đột biến, T4 và Windows chạy sau approve trên đúng SHA: not_run không phải finding.

## Cách làm: REVIEW THEO PHÂN LỚP
1. Theo TỪNG LỚP: nêu bất biến; liệt kê MỌI chỗ nó có thể vỡ; kiểm từng chỗ; gộp mọi biểu hiện cùng cơ chế vào một finding; báo hết trong lượt này.
2. Mỗi finding một class_slug ổn định; trùng cơ chế với mục 9 của đặc tả thì dùng đúng slug ở đó.
3. Phạm vi đe doạ: người vận hành và lịch dọn chạy đúng quy trình nhưng có thể nhầm. Người cố ý phá kho gương nằm ngoài. Giới hạn đã khai ở đặc tả không phải finding.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. P2 trở lên phải nêu đầu vào cụ thể và hành vi sai cụ thể, kèm phản chứng đã chạy; phong cách hay phòng xa là P3.
5. Mỗi finding P2 trở lên có đề xuất vá cho cả lớp và ca kèm đột biến.

## Điểm cần soi
- Tương tác với #2165: K5 tới K7 chỉ hỏi khi p_goc có giá trị; còn đường xoá thật nào không đi qua chúng không.
- Bản sửa C02 và ba ca cùng lớp (r2162a, g, h): đột biến nay có chết ở đúng tình huống gây hại không, ca có mất độ phủ gì so với bản thử không.
- Từng phép kiểm K1 tới K8 trong mã có đúng điều đặc tả khai không, đúng thứ tự không; bất biến P có giữ trong phạm vi đặc tả khai không.
- Phép kiểm mới có lệnh git nào ghi vào kho hay làm mới index không; có ngoại lệ nào khác Dung thoát ra làm đổi mã thoát không (OSError, giải mã, thư mục biến mất giữa chừng).
- Windows: so đường dẫn (samefile, chữ hoa thường, gạch chéo, tên ngắn 8.3, junction), tên có dấu, đường dài.
- Ca nào xanh mà không đo gì; đột biến nào chết vì lý do khác.
- Chú thích nào nói rộng hơn điều mã làm.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: SHA đã review; phân loại Windows theo ADR-0060 M3 (đi đúng thứ tự các bước, nêu bước khớp); bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp sạch; ĐỐI CHIẾU LƯỢT TRƯỚC (hai lượt mã trước không có finding; xếp C02 của lượt đặc tả 2: CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng); từng finding (id từ M01, mức, class_slug, tệp:dòng, cơ chế, đầu vào gây lỗi, đề xuất vá); Đã kiểm và sạch; Không đo được.
Bản ghi máy đọc: GHI vào tệp kết quả KET_QUA_FILE được giao đúng một đối tượng JSON verdict_lop.v1 (ADR-0069 Q5): schema, packet_id DON-RAC-CHI-THEM-LY-DO-DUNG, loai ma, luot 3, doi_tuong 287fb35560af55962bd53a344800e33770422dfb, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider codex, model_family openai}, nguon stdout, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng các lớp có finding, doi_chieu []. Không thêm khoá nào khác. Kiểm bằng python3 .claude/dev/packet_loop.py kiem-verdict TỆP, phải rc 0.
DÒNG CUỐI CÙNG, đứng riêng: KET_LUAN: approve hoặc KET_LUAN: changes_requested

# Đặc tả (toàn văn)
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# DON-RAC-CHI-THEM-LY-DO-DUNG r2 — công cụ dọn dừng khi git đọc sai kho hay sai lịch sử

- packet_id: DON-RAC-CHI-THEM-LY-DO-DUNG
- revision: 2
- `packet_issue`: 2167
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `ops/lease_publish.py` trên write set ở §3)
- `windows`: `required` (`ADR-0060` M3 bước 2, do đặc tả khai: lệnh `may` chạy chủ yếu trên máy Windows)
- Nền đo: `origin/master` `9dbca2751c5aef61d3ad2f127313a064a1f289ab` (sau #2165, PR #2174), ngày 30-12-2026 UTC. Nền của packet là commit ghi trong lease.
- Kế nhiệm #2162 (hết ba bản đặc tả). Hồ sơ: nhánh `ops/don-rac-chi-them-ly-do-giu-spec`, commit `00c3483a2b8fc1da05e1aa1befe8ed23624ddae0`.

## 1. nguon_cap_viec

#2167, #2162, Mission #1506, `ADR-0070` D5, D8. Chủ kho nói trong chat: "tạo package để sửa các vấn đề nêu trên." (29-12-2026), rồi "Mở packet kế nhiệm" (30-12-2026, giờ Việt Nam).

**Lỗi.** Tám ca ở §6 tái hiện trên mã nền: khi git bị dẫn sang kho khác, đọc lịch sử bị thay thế, hay công cụ hỏi nhầm nguồn, `ops/don_rac.py` gỡ thư mục còn thứ riêng, xoá nhánh chưa gộp, hoặc `fetch` ghi đè ref của một kho khác. Mọi ca cần trạng thái hiếm; chưa thấy trên máy thật.

**Khác #2140, #2145, #2146.** Ba packet ấy ĐỔI cách công cụ gọi git hay cách nó kết luận, nên mỗi bản vá sinh thêm một đường gỡ nhầm. Packet này chỉ THÊM phép kiểm; không lời gọi git nào đang có bị sửa hay bỏ.

Hai bản đầu của #2162 cho phép "giữ một mục rồi đi tiếp"; giữ một mục làm trạng thái mà các mục sau nhìn thấy khác đi, nên bản thứ ba bỏ hẳn kết cục ấy: phép kiểm mới chỉ có thể DỪNG cả lượt. Lượt review cuối của #2162 không còn finding nào về mã, chỉ còn một finding về lời cam kết: thêm phép kiểm làm lượt chậm hơn, nên chốt đọc đồng hồ có thể đã qua ngưỡng. Packet này giữ nguyên cách làm và mã, và nói đúng phạm vi của cam kết.

**Vì sao có bản 2.** Bản 1 (sha256 `9ceb0129528de083a06b0b3a1a73a9f8849400c33aff03fc8de74f1f927e9b8a`) đã được duyệt và thi công ở PR #2171; Codex approve cả đặc tả lẫn mã. Chủ kho chọn cho #2174 (#2165) vào trước ("Merge 2174 trước", 30-12-2026). #2165 đổi chính chỗ packet này chạm: lượt đầu chỉ ĐỔI TÊN thư mục, đủ 15 ngày mới xoá thật. Bản 1 viết "trước khi sao lưu và gỡ" khi chưa có lượt đổi tên. Ghép nguyên văn thì ca `m18a` của #2165 đỏ: ca ấy đòi worktree có commit riêng vẫn được đổi tên, vì đổi tên không làm mất gì. Bản 2 nói rõ K5, K6, K7 chỉ hỏi ở lượt xoá thật, bỏ phần của K5 mà #2165 đã kiểm, và sửa câu kể nhầm chốt bảy ngày (C01, P3 của lượt review bản 1).

## 2. Hợp đồng

**Bất biến P.** Xét một lượt chạy của mã nền và một lượt chạy của bản mới, từ cùng một trạng thái đầu vào, trong đó mỗi bước của mã cũ nhận CÙNG giá trị từ bên ngoài: đồng hồ, câu trả lời của máy chủ git và của GitHub. Khi ấy bản mới hoặc làm giống hệt mã nền (cùng việc, cùng thứ tự, cùng biên nhận, cùng mã thoát), hoặc dừng sớm hơn; khi dừng, các việc nó đã làm là đoạn đầu của chuỗi việc mã nền làm.

**P không nói gì khi giá trị bên ngoài khác nhau.** Phép kiểm thêm tốn thời gian (đo được khoảng 0,1 giây với kho nhỏ, lâu hơn với kho lớn), nên ở bản mới các chốt đọc đồng hồ được hỏi muộn hơn: chốt 24 giờ của clone, worktree và thư mục thường, sao lưu quá 90 ngày, hạn lease. (Chốt 7 ngày của nhánh và chốt 15 ngày của thư mục chờ xoá so với giờ đầu lượt, đọc trước mọi phép kiểm thêm, nên không đổi.) Thứ nào còn thiếu đúng khoảng ấy để qua ngưỡng thì bản mới có thể xoá trong khi mã nền, chạy cùng lúc, còn giữ; các mục xét sau vì thế cũng có thể khác. Đây là điều chấp nhận: thứ bị xoá đã qua ngưỡng của `ADR-0070` thật, y như khi mã nền được khởi động muộn hơn chừng ấy. Packet không sửa ngưỡng nào và không bỏ chốt nào.

Trong phạm vi ấy P đúng vì ba điều, mỗi điều soi được trên diff:

1. Không dòng nào có sẵn bị xoá hay sửa.
2. Phép kiểm thêm chỉ đọc (`git rev-parse`, `for-each-ref`, `rev-list`, và đọc tệp của gương). Chúng không ghi gì, và không đổi giá trị nào mà mã cũ còn đọc sau đó.
3. Phép kiểm không đạt thì chỉ ném `Dung`, là đường dừng sẵn có; từ chỗ ném tới `main` không nơi nào bắt nó. Phép kiểm tự sập vì lỗi khác thì lượt cũng kết thúc tại đó. Không có `return`, `continue` hay trạng thái "giữ" nào do chúng tạo ra.

Các phép kiểm thêm, là danh sách ĐÓNG:

| Mã | Khi nào kiểm | Điều kiện | Không đạt thì |
|---|---|---|---|
| K1 | đầu mọi lệnh | môi trường không có biến nào trong danh sách `git rev-parse --local-env-vars` của chính git, thêm `GIT_NAMESPACE`, trừ `GIT_CONFIG_PARAMETERS` và `GIT_CONFIG_COUNT` | dừng, rc 2, nêu tên biến |
| K2 | trước khi `fetch` vào gương | thư mục git mà git đọc khi chạy ở gương chính là thư mục gương | dừng, rc 3 |
| K3 | ngay sau K2 | gương chỉ có ref dưới `refs/heads/` và `refs/tags/`; HEAD trỏ một nhánh; không có `info/grafts` | dừng, rc 3, nêu thứ lạ |
| K4 | đầu lệnh `may` | thư mục git mà git đọc khi chạy ở `--kho` chính là thứ `.git` của `--kho` trỏ tới | dừng, rc 3 |
| K5 | với từng clone, worktree ở lượt XOÁ THẬT (tên đã mang dấu chờ của #2165 và đủ 15 ngày): sau chốt cuối cùng của mã nền, trước khi sao lưu và xoá | thư mục git mà git đọc khi chạy ở thư mục ấy chính là thứ `.git` của nó trỏ tới. (Gốc cây làm việc thì #2165 đã kiểm, lệch là giữ) | dừng, rc 3, nêu tên thư mục và cách chữa |
| K6 | ngay sau K5 | mọi đối tượng KHÔNG phải commit mà ref của clone trỏ tới (tag có chú thích, cây, tệp) phải được một ref dưới `refs/heads/` hay `refs/tags/` của gương trỏ thẳng; không bóc tag về commit. Commit thì chốt cũ đã xét | dừng, rc 3, nêu thư mục và đối tượng |
| K7 | ngay sau K5, với worktree liên kết | ref riêng của nó (`refs/worktree/`, `refs/bisect/`, `refs/rewritten/`): như K6; riêng commit thì phải nằm trong lịch sử của một ref như thế | dừng, rc 3, nêu thư mục và đối tượng |
| K8 | sau điều kiện cũ (`origin/*` cục bộ) của từng nhánh cục bộ | gương cũng nói nhánh nằm trọn trong nhánh mặc định | dừng, rc 3, nêu tên nhánh |

**Lượt đổi tên không hỏi K5, K6, K7.** Đổi tên giữ nguyên mọi tệp, ref, stash và reflog, và đổi lại được. Thư mục có vấn đề vì thế chỉ được báo khi tới lượt xoá, tức sau 15 ngày; đánh đổi này giữ đúng hành vi #2165 đã duyệt. K1 tới K4 và K8 vẫn hỏi ở mọi lượt.

**Không đổi:** mọi lời gọi git, chốt, ngưỡng, thứ tự, sao lưu, định dạng biên nhận và tham số đang có.

**Hệ quả chủ ý.**

- **Dừng nhiều hơn.** Trạng thái lạ ở một thư mục hay một nhánh chặn cả phần còn lại của lượt, và chặn lại ở mọi lượt sau cho tới khi người vận hành xử lý. Chọn như vậy vì "giữ rồi đi tiếp" đã hai lần sinh đường xoá nhầm. Lời dừng nêu đích danh thứ gây dừng và cách chữa.
- Dừng giữa lượt thì không có biên nhận cho phần đã làm. Mã nền cũng thế ở mọi chỗ nó dừng; packet không đổi điều đó.
- Các tình huống hợp lệ mà nay dừng: chạy từ hook git hay alias (git đặt `GIT_DIR`, `GIT_PREFIX`); `--kho` trỏ vào thư mục con; thư mục đủ hạn xoá có tag có chú thích mà máy chủ không còn trỏ tới, hay worktree đủ hạn xoá có ref riêng trỏ commit máy chủ không có. Lịch trên máy Windows và workflow lịch không đặt các biến ấy và truyền gốc kho.
- Thứ đang làm mã nền dừng thì vẫn làm dừng; thứ mã nền giữ rồi đi tiếp (thư mục chờ mà gốc cây git báo là chỗ khác, hay mất `.git`) thì vẫn giữ rồi đi tiếp.
- Bộ bọc `don_rac_may_boc.py` trên máy Desktop, nằm ngoài kho, bắt lời dừng của từng thư mục rồi đi tiếp và thay hẳn chốt neo. K5 tới K7 không có hiệu lực "dừng cả lượt" khi chạy qua nó. Lịch dọn đang tắt; phải bỏ hay sửa bộ bọc trước khi bật lại.

## 3. write_set

1. `ops/don_rac.py`
2. `ops/don_rac_test.py`

Bản thử: `ops/specs/DON-RAC-CHI-THEM-LY-DO-DUNG/ban-thu-r2.patch` của nhánh đặc tả, 271 dòng thêm (59 mã, 212 test); phần mã không xoá và không sửa dòng nào có sẵn. Trong trần của `ADR-0053`, không xin nâng.

## 4. ngoai_pham_vi

Packet **không khai là đã đóng mọi đường gỡ nhầm**. Nó đóng tám phép kiểm ở §2. Những thứ dưới đây mã nền đã tin và packet không kiểm. Bất biến P chỉ bảo đảm rằng trong một lượt với cùng giá trị bên ngoài, bản mới không làm việc nào mà mã nền không làm:

- Đồng hồ: xem đoạn "P không nói gì" ở §2.
- Cấu hình git của người vận hành, gồm `insteadOf`, `pushInsteadOf`, `includeIf`: có thể đổi máy chủ mà lệnh đọc hay ghi tới (#2146, C04).
- Kho đối tượng, `commit-graph`, tệp `shallow` của gương; `git`, `gh` trong `PATH`; trả lời của GitHub API; trạng thái đổi giữa lúc kiểm và lúc làm.
- Lịch sử bị thay thế trong kho cục bộ: riêng nó không đủ để xoá nhánh, vì K8 hỏi thêm gương đã qua K3.
- Nội dung chỉ có trong index mà sao lưu không gói; submodule; HEAD giả; reflog.
- Tốc độ của chốt neo. Lỗi Windows và lịch dọn máy (#1901). Sửa `ADR-0070`.

## 5. muc_tieu

1. (`ops/don_rac.py`) K1 trong `main`; K2, K3 trong `dung_guong`; K4 trong `lenh_may`; K5, K6, K7 trong hàm mới `chot_them`, gọi ở một chỗ trong `xu_ly_git`, chỉ khi là lượt xoá thật (`p_goc` có giá trị); K8 trong `xu_ly_nhanh_cuc_bo`.
2. (`ops/don_rac_test.py`) chín ca, hai mươi mốt đột biến, tám đối chứng lỗi vô can ở §6. Ca `y04` có sẵn thêm một bước dọn ref thay thế do chính nó để lại từ lượt trước, vì nay gương như thế làm dừng; điều nó đo không đổi.

## 6. nghiem_thu

Ca dùng kho git thật của bộ test và chạy đúng dòng lệnh của công cụ.

| Kiểm | Ca | Đột biến phải làm ca ấy đỏ bằng `TinHieuChotCa` (tiền tố `r2162_`) |
|---|---|---|
| P | `r2162i`: thư mục làm mã nền dừng ở lượt đổi tên (tag có chú thích trỏ cây, gitfile hỏng, `core.bare`) ⇒ vẫn dừng rc 3; clone đủ hạn xoá xét sau, nhánh cục bộ đã gộp và sao lưu quá hạn đều còn. Đối chứng không có lỗi thì dọn hết | `hoi_som` |
| Chỉ hỏi ở lượt xoá thật | `m18a` có sẵn của #2165: worktree có commit riêng vẫn được đổi tên; `r2162e`: lượt xoá thì dừng | `kiem_ca_luot_doi_ten` `khong_kiem_luot_xoa` |
| K1 | `r2162a`: bốn cách đặt biến ⇒ dừng và nêu tên biến; biến cấu hình và `GIT_EDITOR` ⇒ chạy bình thường | `bo_kiem_moi_truong` `bo_namespace` `cam_ca_cau_hinh` |
| K2 | `r2162b`: gương hỏng nằm trong kho khác; gương chứa `.git` là thư mục hay tệp ⇒ dừng, ref của kho kia nguyên vẹn | `bo_kiem_guong_dung_kho` |
| K3 | `r2162c`: ref dư, ref tên đúng `refs/tags`, HEAD rời, `refs/replace`, `info/grafts` ⇒ dừng | `bo_kiem_guong` `bo_ref_la` `ref_la_thieu_gach` `bo_head_roi` `bo_grafts` |
| K4 | `r2162h`: `--kho` hỏng nằm trong kho khác ⇒ dừng, nhánh của kho kia còn | `bo_kiem_kho_chinh` |
| K5 | `r2162d`: thư mục đủ hạn xoá có `.git` hỏng, nằm trong kho mà `core.worktree` trỏ đúng nó ⇒ dừng, cả chạy khô lẫn áp dụng; thư mục xét sau còn nguyên | `bo_kiem_thu_muc` `tin_gitdir_git_bao` |
| K6 | `r2162e`: tag có chú thích và tag lồng chỉ có ở máy ⇒ dừng, thư mục xét sau (đủ hạn xoá) còn nguyên; tag có chú thích của máy chủ không làm dừng | `khong_xet_kieu` `thu_muc_giu_roi_di_tiep` |
| K7 | `r2162f`: ba kiểu ref riêng ⇒ dừng, thư mục xét sau còn nguyên | `bo_ref_rieng` `bo_hoi_lich_su` |
| K8 | `r2162g`: `origin/master` cục bộ sai; nhánh cục bộ tên `origin/master` che ref theo dõi (phản chứng của lượt 2) ⇒ dừng, nhánh cần giữ còn; đối chứng thì xoá được nhánh đã gộp | `nhanh_cb_bo_hoi_guong` `nhanh_cb_giu_roi_di_tiep` |

**Khi nào được tính là giết.** Ở `r2162c` tới `r2162f`, kết cục đúng là dừng với đúng mã thoát và đúng chữ trong lời dừng. Lượt chạy hết với rc 0 là chốt hỏng. Dừng vì lý do khác là lỗi vô can, ném `RuntimeError`: ca vẫn đỏ nhưng không đột biến nào được tính là giết. `r2162a`, `b`, `h` đo thẳng việc dừng hay ref của kho kia; `r2162g`, `i` có đối chứng, đối chứng hỏng là lỗi vô can. `TU_KIEM` thêm tám đối chứng phải ra `TIN_DUNG_GIA`: chốt 24 giờ luôn chặn, và mã thoát sai sau khi đã ghi biên nhận, cho mỗi ca `r2162c` tới `r2162f`.

| Mã | Phép đo | Nền | Bản thử | Làm nó đỏ |
|---|---|---|---|---|
| T1 | chín ca `r2162*` | tám ca đỏ bằng tín hiệu chốt; `r2162i` xanh, khoá hành vi sẵn có | 9/9 xanh | một phép kiểm của §2 không được giữ |
| T2 | trọn `ops/don_rac_test.py` | 105 ca, 305 đột biến, 7 tự kiểm (đếm từ tệp nền) | 114/114 ca, 326/326 đột biến, tự kiểm 15/15; chạy bằng `do_ca.py`, `do_dot_bien.py` (cùng hàm chấm, nhiều luồng) | hồi quy, hay một đột biến không ra đúng hạng |
| T3 | P, tĩnh: `git diff` của `ops/don_rac.py` | không áp dụng | 59 dòng thêm, 0 dòng xoá hay sửa; phần thêm không có `return`, `continue`, `bn.them` nào thuộc đường không đạt | một dòng có sẵn bị xoá hay sửa; phép kiểm không đạt mà không ném `Dung` |
| T4 | P, động: `do_don_dieu.py`. Mỗi lần một ca của bộ test gọi công cụ, chạy ĐÚNG lời gọi ấy bằng cả hai bản, kể cả áp dụng thật, mỗi bản trên một ảnh chụp như nhau. So mã thoát, biên nhận và việc đã xảy ra: đường dẫn, ref của máy chủ và của từng kho, trạng thái PR và Issue, trước và sau. Tên chờ công cụ vừa đặt có giờ và mã ngẫu nhiên nên được chuẩn hoá trước khi so | không áp dụng | rc 0: 114 ca, 89 ca có gọi công cụ; 197 lời gọi giống hệt, 22 lời gọi dừng sớm; 109 lượt áp dụng thật, nền xoá, đổi tên hay đóng 470 thứ; 0 vi phạm, 0 ca không đo được | rc 3: hai bản khác nhau mà không phải bản thử dừng sớm với phần việc nằm trong phần việc của nền; hay dừng sớm ngoài các ca `r2162a` tới `r2162h`. rc 4: một ca hỏng ở bất cứ đâu, hay không lượt nào thật sự xoá gì |
| T4a | `do_don_dieu_thu.py`, thử chính thước T4 | không áp dụng | 9/9: không hỏng gì ⇒ 0; giữ thư mục rồi đi tiếp, giữ nhánh rồi đi tiếp, hỏi sớm rồi đi tiếp, bỏ một chốt cũ, dừng ngoài danh sách, sai mã thoát ⇒ 3; ca hỏng trước lời gọi, không gọi lần nào ⇒ 4 | một dòng `SAI` |
| T4b | P và ngưỡng: `do_bien_gio.py`. Sáu chỗ đọc đồng hồ (đổi tên clone 24 giờ, xoá thật clone 24 giờ, xoá thật đủ 15 ngày, thư mục thường 24 giờ, sao lưu 90 ngày, hạn lease), đồng hồ ghim một giây trước và một giây sau ngưỡng, áp dụng thật | trước ngưỡng giữ, sau ngưỡng đổi tên hay xoá | 12/12: như nền, biên nhận như nhau | hai bản khác nhau ở cùng một giờ ghim; hay bản thử làm trước ngưỡng |
| T5 | Windows: cặp nền và ứng viên cùng máy (`ADR-0060` M3), trọn bộ ca, đột biến và tự kiểm. Bộ ca không chạy được trên Windows vì `gh`, `git` giả là script không đuôi và `os.utime(follow_symlinks=False)` không có (nợ #2101), nên cả hai bản cùng chạy trong một giàn ngoài kho, chép ở `gian-windows/`: shim `gh.exe`, `git.exe` gọi đúng script giả của ca, và `sitecustomize.py` thay `os.utime`, `os.execv`. Giàn không chạm `ops/don_rac.py` | không giàn 29/98 trên `5cba795b`; có giàn 96/98 trên `c2bd2a89`; trên nền của bản 2 chưa đo | chưa đo | ca đỏ ngoài tập đỏ của nền; một ca `r2162*` không chạy hay đỏ; một đột biến `r2162_*` không ra đúng hạng |
| T6 | Windows: `may` chạy khô bằng hai bản trên cùng thư mục clone thật, trong đó có ít nhất một clone và một worktree đã đổi tên, đủ hạn, đi tới được phép kiểm thêm (nền ghi `se_lam`) | chưa đo | chưa đo | hai biên nhận khác nhau ở (loại, đích, trạng thái, mã). Ứng viên dừng thì không tính là đạt: xử lý thứ gây dừng rồi đo lại. Ghi thêm thời gian chạy của mỗi bản |
| T7 | `git diff --check`, `ruff --select F`, `doctrine-scan`, `adr-song` | sạch | sạch | cổng sẵn có |

## 7. luat_dung

- Trần vòng, revision và lớp lặp: `ADR-0069` Q2, Q3, Q4. Trần kích thước: `ADR-0053`.
- Vòng review và approve: `ADR-0060` M1, protocol §12.
- Điểm hỏi chủ kho: E1, E2, E3 theo `ADR-0067` khi phát sinh.

## 8. pham_vi_e

- **E4: khai là chạm.** Packet sửa công cụ gỡ thư mục, xoá nhánh, đóng PR, tuy chỉ theo hướng giữ nhiều hơn. Chủ kho duyệt băm và duyệt merge neo SHA.
- **E5: không chạm.**

## 9. hinh_dang_ke_thua

| Lớp | Số đếm mang sang | Chỗ packet này tránh |
|---|---:|---|
| `neo-nguon-ref-may-chu` | 2 (mang từ #2146 qua #2162; không xuất hiện ở #2162) | không sửa lời gọi git nào; phạm vi là danh sách đóng tám phép kiểm |
| `oracle-dot-bien-dung-nguyen-nhan` | 2 (bốn ở #2162, tính là hai theo `ADR-0069` Q3; lượt cuối đã đóng) | T4 so việc đã xảy ra của lượt áp dụng thật; có phép thử riêng (T4a) |
| `don-dieu-quyen-don-toan-luot` | 2 (ba ở #2162, tính là hai) | phép kiểm mới chỉ dừng; P nêu rõ giả thiết về đồng hồ và câu trả lời từ bên ngoài, và nêu hệ quả khi giả thiết không đúng; T4b đo ở hai bên ngưỡng |
| `neo-hop-dong-doi-tuong` | 2 (mang từ #2140; không xuất hiện ở #2145, #2146) | K6 nói về đối tượng, không nói về tên ref |

## 10. chua_do_duoc

- Windows (T5, T6) và CI.
- `samefile` trên đường dẫn mạng hay ổ `subst`: chưa thử; không so được thì dừng hoặc giữ.
- P nói về MỘT lượt từ một trạng thái đầu vào. Nó không nói về hai lượt nối tiếp, hay trạng thái bị bên khác đổi trong lúc chạy. T4 không ghim đồng hồ; các ca của nó ở xa ngưỡng.
- Thư mục thường (`xu_ly_thuong`) không là kho git nên K5 tới K7 không áp; #2165 cũng không đổi cách xoá nó.
- Phép kiểm thêm mất bao lâu trên Windows với kho thật: đo ở T6.
- T4 chỉ phủ các trạng thái mà bộ test dựng ra.

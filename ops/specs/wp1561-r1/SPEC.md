# wp1561 r1 — OOS-01: lưới an toàn pha đánh giá giữ lượt đã đánh giá (LUOI-AN-TOAN-GIU-LUOT)
packet_id: wp1561
revision: 1
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
mission_issue: 1172
packet_issue: 1561
risk: sensitive
review_class: sensitive
executor: claude
environment: cloud (Linux)

## Trạng thái

Bản r1, chưa đóng băng. Chờ chủ kho duyệt băm, qua phiên điều phối Mission. Chưa có lease, chưa có mã.

Ba dòng khai ở đầu tệp đã đo lúc `2026-12-03T01:3xZ`, trên kho không shallow (`git rev-parse --is-shallow-repository` = `false`). Với mỗi cặp (OID, tệp ADR):
- `git cat-file -e <OID>:<tệp>` rc 0;
- `git cat-file -e <OID>^:<tệp>` rc 128;
- `git rev-list --first-parent origin/master` (đầu `f40e2f4`) chứa OID đúng 1 lần.

Ba cặp đã đo:
- `8ab1007…` với `docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md`;
- `d2e3052…` với `docs/adr/0055-tran-loi-goi-codex-len-muoi.md`;
- `36d7c5d…` với `docs/adr/0060-dieu-kien-merge-va-moc-ready.md`.

Không có dòng khai `ADR-0052`. Trước khi đóng băng phải đo lại.

## nguon_cap_viec

- Packet Issue #1561. Nguồn là finding **OOS-01** (P2 có điều kiện) của review mã Codex lượt 5 cho wp1494/B2: `refs/heads/ops/wp1494-r1:ops/specs/wp1494-r1/src-reviews/luot-5/VERDICT.md`, mục "Ngoài phạm vi, có sẵn".
- Quyết định chủ kho sau hậu kiểm ADR-0060 của B2: đính chính M8 https://github.com/ducthangho/tra-luat/issues/1494#issuecomment-7196507884, mục `xu_ly_chu_kho.OOS-01`. Theo ADR-0060 M1, P2 phải được VÁ, không miễn được.
- Hàng đợi Mission: #1561 đi sau N2 (Mission r128, theo điều phối).

## Đặc tả gốc mà packet này sửa hành vi

`ops/specs/wp1494-r1/SPEC.md` r5 (sha256 `345520e1…`, `refs/heads/ops/wp1494-r1@a819291`) có hai chỗ liên quan:
- mục 3, gạch "Lưới an toàn của pha đánh giá": ngoại lệ thoát ra cho trạng thái tổng `khong_do_duoc`, mã `danh_gia_nem:<module>.<qualname>`, `dong_den` không tiến, pha ghi VẪN chạy;
- mục 6 "Báo cáo": mỗi khung xét phải có phán quyết gộp và danh sách lượt.

Hai đòi hỏi này đụng nhau ở đường lưới an toàn. Mã hiện tại dựng `khung: {}`, nên mất các lượt đã đánh giá xong. Packet này giữ NGUYÊN kết luận của mục 3 và làm đúng nghĩa vụ báo cáo của mục 6 trên đường ấy. Mọi luật khác của wp1494 r5 giữ nguyên.

## Lớp nguyên nhân

`evaluation-report-evidence-dropped` (slug giữ nguyên từ wp1494):
- lần 1 là RV4-F01, đường cạn `TRAN_GIAI_NEN_TONG`, đã vá ở wp1494 g5 (`6ffb936`);
- lần 2 là OOS-01 (đường lưới an toàn), chính là packet này.

### Các đường của lớp, đo trên `f40e2f4`

Đo bằng đọc mã `ops/canh_tuoi_audit.py`, sha256 `14b5bea0…`. Mọi lời khai dưới đây phải được executor ĐO LẠI. Executor phải liệt kê thêm đường mới nếu có, không lấy danh sách này làm trần.

| id | đường | hành vi hiện tại | thuộc lớp? |
|---|---|---|---|
| L1 | ngoại lệ thoát từ `_phan_luot` của lượt thứ k ≥ 2 trong vòng E (`_danh_gia`), sau khi k−1 lượt đã xong | lưới an toàn (`chay`, dòng 960–963) dựng `kq` mới với `"khung": {}`, mất k−1 lượt | **CÓ** |
| L2 | ngoại lệ thoát từ phần gộp khung sau vòng E (`_gop`, dựng `kq["khung"]`) | như L1, mất mọi lượt | **CÓ** (ca `n2_luoi_an_toan` tiêm đúng ở `_gop` nhưng không kiểm `khung`) |
| L3 | ngoại lệ thoát từ phần sau khi đã dựng khung (`_da_dong`, vòng `dong_den`, luật S2–S9, chọn `sha_audit`) | như L1, mất cả khung đã dựng | **CÓ** |
| L4 | ngoại lệ thoát trong lượt đang đánh giá (giữa T1–T7 của lượt k) | phép con đã đo của lượt k mất cùng với các lượt trước | **CÓ** (phần lượt k: xem mục tiêu 2) |
| L5 | ngoại lệ thoát TRƯỚC vòng E (T4 `t4_hop_dong`, D1 `_liet_ke`, `HINH_D1`, tính R) | `khung: {}`, nhưng chưa có lượt nào đánh giá nên không có gì để mất | KHÔNG, là ca đối chứng |
| L6 | sáu đường `return s1(...)` trước vòng E | `khung: {}`, chưa có lượt nào | KHÔNG, là ca đối chứng |
| L7 | đường cạn `TRAN_GIAI_NEN_TONG` (`c.can_tn`, `rv4:*`) | giữ lượt đã xong (đã vá ở wp1494 g5) | KHÔNG, là ca đối chứng hồi quy |
| L8 | cạn `NGAN_SACH_DANH_GIA` (`d14` trong `chay`) | `kq.update(...)` giữ nguyên `kq["khung"]` đang có | KHÔNG |
| L9 | ngoại lệ ngay trong phần dựng lại báo cáo của lưới (mã mới của packet này) | chưa tồn tại | **CÓ**, đường mới do bản vá sinh ra; phải fail-closed |

## write_set

1. `ops/canh_tuoi_audit.py`
2. `ops/canh_tuoi_audit_test.py`

Không đụng `.claude/dev/ci_dang_ky_test.py`. Mục `MOI` của `ops/canh_tuoi_audit_test.py` (regex bốn dòng cuối) giữ nguyên, nên không giao write set với N2. Đã đo trên `f40e2f4`: tệp này có một dòng thêm so với `695916e` do packet khác. Không đụng workflow, không đụng đặc tả wp1494.

## ngoai_pham_vi

- Đổi luật kết luận của S1 hay của lưới (vẫn `khong_do_duoc` / `danh_gia_nem:…`). Lý do: chủ kho chỉ quyết vá phần báo cáo; kết luận đã đúng.
- Đổi định dạng nhịp tim hay giao thức ghi (W0–W8). Lý do: ngoài lớp; nhịp tim chỉ mang đầu mã.
- Đổi đường cạn `TRAN_GIAI_NEN_TONG` (L7). Lý do: đã vá ở wp1494 g5; chỉ thêm ca đối chứng hồi quy.
- RV5-F01 (P3, `mutant-oracles-non-discriminating`, `ops/canh_tuoi_audit_test.py:927`). Lý do: chủ kho đã miễn hậu merge (7198265698). Executor ĐƯỢC siết phép so ấy nếu cùng đụng dòng đó, nhưng không bắt buộc. Không gộp slug.
- Pha mở `urllib open()`: rủi ro tồn dư đã miễn (7162892740).

## muc_tieu

Mỗi mục tiêu chiếu vào một đường dẫn của write set.

1. (`ops/canh_tuoi_audit.py`) **Một thay đổi chung đóng L1–L4:** pha đánh giá ghi tiến độ vào một nơi mà lưới an toàn đọc được, gồm danh sách lượt E theo thứ tự, khung của từng lượt, kết quả mỗi lượt ĐÃ XONG, và lượt đang đánh giá. Khi bắt ngoại lệ, lưới dựng báo cáo từ tiến độ ấy, KHÔNG gọi lại mã đánh giá (`_phan_luot`, `_gop`, luật S, chọn SHA). Báo cáo ấy có:
   - mỗi khung xét (F, P, R; khung `KHUNG_DONG_TAY` giữ `dong_tay` và lý do) liệt kê lượt của nó;
   - lượt đã xong giữ NGUYÊN bản ghi đã đo (phán quyết, mã, phép con);
   - lượt đang đánh giá có phán quyết `khong_do_duoc`, mã = mã lưới `danh_gia_nem:<module>.<qualname>`, phép con nào đã đo xong thì giữ (mục tiêu 2);
   - lượt chưa đánh giá dùng khuôn `_luot_trong`, phán quyết `khong_do_duoc`, cùng mã lưới;
   - mỗi khung không đóng tay có gộp `khong_do_duoc` (lưới không tin phép gộp vì chính mã gộp có thể là nơi nổ — L2).
2. (`ops/canh_tuoi_audit.py`) **L4:** phép con của lượt đang đánh giá đã có kết quả trước khi nổ thì được giữ trong bản ghi lượt ấy. Thứ tự và tên phép con theo mục 4 wp1494 r5. Không làm được mà không đổi cấu trúc `_phan_luot` quá mức thì executor ghi lý do cơ chế trong handoff. Khi ấy lượt đang đánh giá chỉ mang khuôn `_luot_trong`, vẫn có phán quyết và mã như mục tiêu 1. Lựa chọn nào cũng phải có ca khoá.
3. (`ops/canh_tuoi_audit.py`) **Fail-closed, không đổi:** trên đường lưới, trạng thái tổng giữ `khong_do_duoc` và `ma_chi_tiet` = `danh_gia_nem:<module>.<qualname>`. Ngoài ra:
   - `sha_audit` = `null`, `dong_den` = `dong_den₀`, `nghia_vu` = `[]`;
   - mã thoát theo mục 9 wp1494 r5 (1 khi pha ghi không lỗi);
   - pha ghi vẫn chạy;
   - lượt `dat` được giữ KHÔNG BAO GIỜ chọn SHA, làm `fresh` hay tiến `dong_den`.
   Cạn ngân sách `d14` sau lưới vẫn thắng như hiện tại.
4. (`ops/canh_tuoi_audit.py`) **L9:** phần dựng lại báo cáo của lưới nằm trong khối bắt riêng. Nếu chính nó nổ thì báo cáo rơi về `khung: {}` và có một trường báo cáo mới, `luoi_an_toan`, mang giá trị `dung_lai_nem:<module>.<qualname>`. Trên đường dựng lại thành công, `luoi_an_toan` = `giu_luot`. Trên mọi đường không qua lưới thì không có trường này. Kết luận vẫn như mục tiêu 3, mã thoát vẫn theo mục 9, pha ghi vẫn chạy. Trường `luoi_an_toan` chỉ nằm trong báo cáo (mục 6 wp1494), không vào nhịp tim.
5. (`ops/canh_tuoi_audit_test.py`) Ca khoá và đột biến cho mỗi đường thuộc lớp (L1, L2, L3, L4, L9) và ca đối chứng cho L5, L7. Theo đúng khung kiểm `TinHieuChotCa` hiện có. Bốn dòng cuối vẫn khớp regex `MOI` hiện tại với số bằng nhau.

## nghiem_thu

Phép đo chạy trên clone sạch, `.git` là thư mục, `git config core.abbrev 7`. Lời gọi transport đều giả. Ca nào cũng neo bằng tên.

| # | tiêu chí | phép đo ĐỎ nó (L3) |
|---|---|---|
| 1 | **L1, bắt buộc theo Issue:** `n2_nem_sau_hai_luot`. Fixture có ≥ 3 lượt trong E, hai lượt đầu `dat`. Tiêm `LoiTiem` khi `_phan_luot` được gọi lần THỨ BA. Ca đòi: báo cáo có đúng hai lượt đầu với phán quyết `dat` và phép con như ca không tiêm; lượt thứ ba có phán quyết `khong_do_duoc`, mã `danh_gia_nem:` + `MA_TIEM`; S = (`khong_do_duoc`, `danh_gia_nem`); `sha_audit` null; `dong_den` = `dong_den_truoc`; ≥ 1 PATCH; mã thoát 1 | đột biến `l1_khung_rong` (lưới dựng lại `"khung": {}` như `f40e2f4`) ⇒ ca ĐỎ bằng `TinHieuChotCa` của chính nó. Chạy ca trên mã `f40e2f4` cũng phải ĐỎ (ghi rc trong handoff) |
| 2 | **L1 fail-closed:** cùng fixture, nhưng cả hai lượt giữ lại thuộc khung F và đều `dat` (đây là đầu vào mà luật thường sẽ cho `fresh`). Ca đòi S1, `sha_audit` null, `dong_den` không tiến | đột biến `l1_chon_sha` (lưới lấy `sha_audit` từ lượt `dat` được giữ) và đột biến `l1_tien_dong_den` ⇒ ca ĐỎ, mỗi đột biến bởi ca đích của nó |
| 3 | **L2:** `n2_nem_trong_gop`, tiêm ở `_gop` sau khi mọi lượt xong. Mọi lượt có mặt với phán quyết đã đo, mọi khung không đóng tay có gộp `khong_do_duoc`. Ca `n2_luoi_an_toan` hiện có được giữ, và nếu có kiểm `khung` thì kiểm theo luật mới | `l2_khung_rong` ⇒ ĐỎ; đột biến `l2_goi_lai_gop` (lưới gọi lại `_gop`) ⇒ ngoại lệ lan, ca ĐỎ đúng tên |
| 4 | **L3:** `n2_nem_sau_khung`, tiêm ở một hàm của luật S hay chọn SHA, sau khi `kq["khung"]` đã dựng. Mọi lượt có mặt | `l3_khung_rong` ⇒ ĐỎ |
| 5 | **L4:** `n2_nem_giua_luot`, tiêm ở một phép con sau T1 của lượt thứ hai. Đòi: lượt 1 nguyên vẹn; lượt 2 `khong_do_duoc` với mã lưới, và theo lựa chọn của mục tiêu 2, hoặc giữ T1 đã đo, hoặc mang khuôn `_luot_trong`, khai rõ trong handoff | đột biến bỏ lượt đang đánh giá khỏi báo cáo ⇒ ĐỎ; nếu chọn giữ phép con thì thêm đột biến làm rỗng phép con đã đo ⇒ ĐỎ |
| 6 | **L9:** `n2_nem_dung_lai`, tiêm đồng thời ở pha đánh giá và ở bước dựng lại. Đòi: `khung` = {}, `luoi_an_toan` bắt đầu bằng `dung_lai_nem:`, S1, mã thoát 1, ≥ 1 PATCH, không ngoại lệ lan ra | đột biến gỡ khối bắt riêng của bước dựng lại ⇒ ngoại lệ lan, 0 PATCH, ca ĐỎ đúng tên; đột biến đặt `luoi_an_toan` = `giu_luot` trên đường này ⇒ ĐỎ |
| 7 | **Đối chứng L5:** `n2_nem_truoc_luot`, tiêm ở T4 hay D1. `khung` = {} và `luoi_an_toan` = `giu_luot` (không bịa lượt nào) | đột biến dựng lượt từ D1 khi chưa đánh giá ⇒ ĐỎ |
| 8 | **Đối chứng L7, hồi quy:** các ca `n2_can_tn_*` và đột biến `rv4_*`, `f04_*` vẫn đạt và bị giết như trên `f40e2f4` | chạy toàn bộ bộ test; số ca và đột biến cũ không giảm |
| 9 | **Đường không qua lưới không mang `luoi_an_toan`:** một ca luật thường (`fresh`) và một ca S1 không qua lưới, đòi không có khoá ấy | đột biến luôn ghi `luoi_an_toan` ⇒ ĐỎ |
| 10 | Bộ test: `python3 ops/canh_tuoi_audit_test.py` rc 0. Bốn dòng cuối khớp regex `MOI` đăng ký ở `.claude/dev/ci_dang_ky_test.py` trên base (đọc từ tệp, không chép tay), với `CA: N/N` và `DOT BIEN: M/M` bằng nhau. N lớn hơn 481 và M lớn hơn 293 (số đo trên `695916e` lúc 2026-12-03T01:30Z, trùng `f40e2f4` cho hai tệp đích). Mỗi đột biến MỚI bị giết bởi `TinHieuChotCa` của chính ca đích | đột biến bất kỳ ở trên còn sống ⇒ `DOT BIEN` không bằng nhau ⇒ ĐỎ |
| 11 | `python3 .claude/dev/ci_dang_ky_test.py` đạt N/N trên head (tệp không đổi) | khi chạy |
| 12 | Ruff F (`python3 -m ruff check --select F`, 0.15.15): delta 0 so với base trên hai tệp | khi chạy |
| 13 | Write set đúng hai tệp. `git diff --numstat <base> <H>` ≤ 6 tệp và ≤ 450 dòng thêm (trần mặc định `sensitive`, ADR-0053). Không có chuỗi đánh dấu bỏ-qua-CI trong tệp hay commit message | numstat vượt ⇒ DỪNG trước review, theo ADR-0053 |
| 14 | **M9:** diff chạm `ops/**/*.py`, nên K7 đòi một lượt `ci-dot-bien-du.yml` `success` trên đúng H, hoặc dòng miễn `full_mutant_audit: <H> mien` của chủ kho (ADR-0060 M9) | `kiem-merge` K7 THIẾU |
| 15 | **M3 Windows:** theo ADR-0060 M3, diff chỉ chạm `ops/*.py`. Nếu dòng thêm không chứa từ khoá của bước 2 thì phân loại là `unknown`, và reviewer phải chốt `required` hay `not_required` kèm lý do | `kiem-merge` K6 THIẾU |
| 16 | **`kiem-merge` khai ĐỦ đầu vào:** mọi P3 còn mở từ review offline phải truyền `--p3-offline`. Bài học `gate-input-under-declared` của wp1494, đính chính M8 7196507884 | đo lại thiếu `--p3-offline` mà vẫn rc 0 ⇒ ghi lệch |

Không tiêu chí nào khớp chuỗi trên văn bản tự do, nên L6 không áp dụng. Các phép so đều trên giá trị JSON của báo cáo hay trên số đếm của bộ test.

## Kích thước

Ước lượng: mã +40–80 dòng, test +150–250 dòng (5 nhóm ca, khoảng 10 đột biến), tổng 2 tệp. Tham chiếu: bản vá cùng lớp RV4-F01 ở wp1494 g5 là `ops/canh_tuoi_audit.py` +16/−5, test +30. Dự kiến dưới trần mặc định `sensitive` của ADR-0053 (6 tệp / 450 dòng thêm), nên không có khối `nang_tran`. Vượt trần thì DỪNG, theo ADR-0053.

## Ngân sách (đề xuất của điều phối Mission)

| hạng mục | trần |
|---|---|
| executor attempts | 3 |
| review mã Codex | 3 |
| review đặc tả | 2 |
| connector | 2 |
| CI PR Ubuntu | 3 |
| CI rerun | 1 |
| full_m9 | 1 (ADR-0060 M9) |
| Windows | theo M3 (tiêu chí 15) |

Trần lời gọi Codex theo ADR-0055 (dòng khai ở đầu tệp). Không đặt ngân sách mềm.

## Quy trình

Theo ADR-0060:
- M5 (một lần push chính sau khi review offline approve);
- M6 (PR draft, gọi connector bằng `@codex review` khi còn draft);
- M12 (audit đúng head trước push, qua Issue giữ chỗ);
- M8 (sổ hoàn tất đăng trên #1561; hồ sơ land đi làn lưu trữ hằng tuần, không mở PR riêng).

Executor commit cục bộ, KHÔNG push. Executor và reviewer phải đọc `.claude/skills/work-packet/SKILL.md` hay `.claude/skills/cross-review/SKILL.md`, cùng `docs/PROTOCOL_DA_PHIEN.md` §7/§8/§8.3/§12 và ADR-0060/0062/0063, TRƯỚC khi làm.

Theo §8.3, M2, executor vá theo LỚP, đóng mọi đường, mỗi đường một ca và một đột biến riêng. Reviewer quét toàn lớp trước khi báo, không lấy bảng L1–L9 làm trần.

## luat_dung

- `docs/PROTOCOL_DA_PHIEN.md` §12: dừng khi cùng một hình dạng lỗi lặp 3 lần. Khi cần chủ kho quyết hướng thì mang mã **E1**, kèm gốc rễ, các phương án đã thử và một đề xuất.
- ADR-0053: vượt trần kích thước ⇒ dừng trước review. Xin `nang_tran` mang mã **E2** (mức đã dùng, còn thiếu bao nhiêu, để làm gì).
- ADR-0055 và bảng ngân sách trên: chạm trần lời gọi, trần executor hay trần CI ⇒ dừng. Xin nâng trần mang mã **E2**.
- ADR-0060 M1: còn P0–P2 mở ⇒ không merge. P3 mở chỉ qua đóng có bằng chứng hoặc miễn của chủ kho (comment có dòng `mien_p3:`).
- Phát hiện bằng chứng mâu thuẫn với quyết định của chủ kho, ví dụ không thể giữ lượt mà vẫn fail-closed ⇒ **E3**.

## pham_vi_e

Không chạm E4, không chạm E5. Không có hành động ra ngoài kho, không đổi thẩm quyền, không sửa cổng lease hay merge.

## hinh_dang_ke_thua

Chép từ biên nhận wp1494: `src-reviews/luot-1..5`, đính chính M8 7196507884.

| lớp | số lần xuất hiện trong wp1494 | trạng thái |
|---|---|---|
| `evaluation-report-evidence-dropped` | 2 (RV4-F01 lượt 4 · OOS-01 lượt 5) | RV4-F01 đã sửa đúng lớp; OOS-01 là packet này. Lần thứ 3 xuất hiện ⇒ §12 |
| `mutant-oracles-non-discriminating` | 4 (F03 lượt 1 · F03 lượt 2 · RV3-F03 lượt 3 · RV5-F01 lượt 5) | đã ≥ 3 lần ở packet tiền nhiệm. Packet này viết thêm ca và đột biến trên cùng tệp test, nên reviewer phải soi lớp này ngay lượt đầu, và mọi đột biến mới phải bị giết bởi `TinHieuChotCa` của chính ca đích |
| `bounded-evaluation-order-dependent` | 3 (F02 lượt 1 · F02 lượt 2 · RV3-F03 phần biên) | không thuộc phạm vi, nhưng bản vá không được thêm thao tác I/O vào đường lưới |
| `gate-input-under-declared` (của điều phối) | 2 (`kiem-merge` thiếu `--p3-offline`; `kiem-dong-wp` nắn `nghiem_thu`) | tiêu chí 16 |
| `agent-recorded-debt`, `precedent-over-rule` (của điều phối) | 2 + 2 | quy trình ở mục trên |

## chua_do_duoc

- Hành vi trên GitHub thật: lưới chỉ chạy khi có lỗi lập trình. Không tiêm được lên lượt `schedule` thật, nên nghiệm thu chỉ trên transport giả.
- Windows: chờ M3 phân loại.
- Ước lượng kích thước là SUY từ bản vá cùng lớp, chưa đo.
- Lựa chọn của mục tiêu 2 (giữ phép con hay chỉ khuôn) do executor đo và chọn. Đặc tả không đoán trước.

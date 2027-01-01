---
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
quy_trinh_ci: ADR-0072
cap_lease: ADR-0073
schema_version: 1
packet_id: cong-cu-nghi-dot-bien
packet_issue: 2259
revision: 4
status: proposed
base_sha: 0ebd9fb76bb022c948828cd01e5e3484403f527d
ban_ma_sha256: 6472fd81f5d4c11b4576c455327696f67ae5f75715163d8a7d07b42742b1624b
spec_hash: null
review_class: sensitive
risk: sensitive
environment: local
depends_on: [2228]
hinh_dang_ke_thua: khong_ap_dung
---

# cong-cu-nghi-dot-bien r4 — Tám mảnh `gate-cong-cu` nghỉ ở lượt PR không chạm phần chúng đo

r4 thu hẹp r3 theo `ADR-0069` Q3: bỏ M6 (lượt đủ hằng tuần), M8 (bộ đánh giá log), và sau lượt review 4 thì bỏ cả việc cho lượt `push` nghỉ. Chỉ lượt PR được nghỉ; lượt `push` có mã sau merge vẫn chạy đủ 499 đột biến như hôm nay. Vì vậy gói này không cần lượt đủ hằng tuần và không chờ `cong-cu-luot-tuan` (#2260). Đây là revision cuối. Mục 9 ghi cách vá bốn finding còn mở sau lượt 4.

## nguon_cap_viec

Chủ kho, 01-01-2027, trả lời đề xuất của phiên: "Đồng ý, mở Issue thu gọn gate-cong-cu theo nguyên tắc #2251 và soạn đặc tả. Codex review tại máy tới khi approve trong trần ADR-0069, đẩy một lần rồi trình tôi duyệt băm. Giữ các miễn cổng của kế hoạch CI. Chưa cấp lease, chờ #2241 merge."

Đây là lời chọn hướng và cho soạn đặc tả. Duyệt băm, cấp lease và merge hỏi riêng. Nguyên tắc của #2251: ca nền luôn chạy trọn, PR chỉ thử lại đột biến của phần bị sửa, không chắc thì chạy đủ, vẫn có lượt đủ ở nơi khác. Ở #2251 lượt đủ là hằng tuần; ở đây là lượt `push` ngay sau merge.

## 1. Hiện trạng (đo 01-01-2027)

- `ops/cong_cu_test.py` có 61 ca và 499 đột biến. Mọi PR có mã và mọi lượt `push` có mã lên `master` chạy đủ 499 đột biến trên 8 job `gate-cong-cu`: trung vị 176 phút máy mỗi lượt, mảnh lâu nhất trung vị 27 phút.
- Ca nền, cổng cây thật và bảng tự kiểm chạy thêm một lần nữa ở job bắt buộc `gate`, khoảng 5 phút.
- Tệp bị đột biến và các tệp phụ thuộc mà từng hàng khai, gộp cả bảng lại là 9 tệp. Dò lệnh mở tệp của Python trên trọn ca nền và trên trọn 62 đột biến của mảnh 3: ngoài 9 tệp ấy, chỉ `t16` và `t18` đọc nội dung tệp khác của kho (chúng quét `.claude/dev`, `ops` và tên tệp trong `scripts`). Hai ca ấy vẫn chạy trên cây thật ở job `gate` của mọi PR có mã.
- Từ 20-12-2026 (giờ Việt Nam) tới 70d6748 có 138 merge. Theo luật đường nhanh của `ops/ci_duong_nhanh.py` thì 9 merge là hồ sơ, 129 merge chạy đầy đủ. Trong 129 merge ấy, 98 merge có diff đủ điều kiện nghỉ theo mục 2, 31 merge phải chạy đủ.

## 2. muc_tieu

Bản vá đã viết sẵn ở `ban-ma-r4.patch` cạnh tệp này (`ban_ma_sha256` ở đầu tệp); người thi công áp nguyên văn. Đổi một dòng thì ra revision mới.

- **M1. Tệp bọc `ops/cong_cu_chon.py`** đứng trước lệnh cũ ở hai job `gate-cong-cu` và `gate-cong-cu-gop`. Chỉ có hai mức: cả bảng chạy đủ bằng đúng lệnh cũ, hoặc cả bảng nghỉ. `ops/cong_cu_test.py` không đổi một byte.
- **M2. Chỉ xét nghỉ khi mọi tệp đổi nằm trong danh sách được phép:** mười thư mục `.agents`, `.claude`, `agents`, `changelog.d`, `docs`, `ops`, `rasoat`, `references`, `scripts`, `templates`, cộng tệp `.md` tên viết hoa và `VERSION` ở gốc. Tên bắt đầu bằng dấu chấm ở mọi tầng bên trong (`.gitattributes`, `.gitignore`) thì không được. Vì vậy workflow, manifest, `.githooks`, `requirements.txt`, tệp cấu hình ở gốc và đường dẫn chưa ai biết đều chạy đủ. Trong danh sách ấy, vẫn chạy đủ nếu PR chạm:
  - **vùng**: tệp đích và phụ thuộc của mọi hàng trong `DOT_BIEN` (đọc từ chính bảng lúc chạy, không chép tay), cộng `ops/cong_cu_test.py` và `ops/cong_cu_chon.py`. Hiện là 10 mục;
  - **tệp của kho được nạp cùng bảng** (đọc từ `sys.modules` sau khi nạp bảng);
  - **danh sách mục nạp được trong `ops/`**: thêm hay bớt bất kỳ thư mục nào ngay trong `ops/`, hay bất kỳ tệp nào ngay trong `ops/` mang hậu tố mà Python nạp được. Tệp `__init__` ở thư mục con trực tiếp của `ops/` cũng tính là một mục. Mục mới có thể chiếm chỗ một mô-đun mà bộ thử import, và luật này không đoán theo tên.
- **M3. Chỉ lượt PR vào nhánh mặc định được nghỉ, và so với hai mốc rồi lấy hợp:** SHA gốc của sự kiện, và cha thứ nhất của HEAD, tức nhánh mặc định lúc GitHub ghép PR. `ci.yml` để trống SHA gốc ở `push`, gọi tay và PR vào nhánh khác; trống thì chạy đủ. Không chắc cũng chạy đủ: SHA gốc hay số run sai dạng, git lỗi, diff rỗng, bảng không đọc được, rỗng hay tự thoát lúc nạp, kho có liên kết hay submodule ở bất kỳ đâu trong một trong ba cây, bộ biến `CONG_CU_TEST_*` khác đúng bộ của job mảnh, Windows. Đổi tên tệp ra khỏi vùng vẫn tính là chạm.
- **M4. Mảnh nghỉ** ghi một phiếu (số run, HEAD, SHA gốc, số đột biến, băm của vùng, số mảnh) và in `MẢNH NGHỈ k/8: KHÔNG phải bằng chứng bán kính`. Job gom in `GOM NGHỈ 8/8: KHÔNG phải bằng chứng bán kính`. Số đột biến chỉ nằm trong phiếu; không dòng nghỉ nào mang số.
- **M5. Job gom tự tính lại** quyết định từ diff của chính nó. Có phiếu nghỉ thì đòi đủ năm điều: `needs.gate-cong-cu.result` là `success`, chế độ `day_du`, không có biến `CONG_CU_TEST_*` nào khác, thư mục phiếu không phải liên kết, và đủ tám phiếu đúng từng byte. Thiếu, thừa, phiếu của run khác, phiếu là liên kết, lẫn phiếu nghỉ với mảnh đủ, hay gom tính ra phải chạy đủ thì ĐỎ. Phiếu không neo attempt: trong một run, HEAD và sự kiện không đổi, nên nút "chạy lại job hỏng" vẫn dùng được phiếu cũ; mảnh nào chạy lại mà hỏng thì kết luận của job mảnh không còn là `success` và gom đỏ. Không có phiếu nghỉ nào thì gom bằng lệnh cũ, kể cả đường nhanh của PR hồ sơ.
- **M7. Khoá:** `ci_dang_ky_test.py` và `ci_duong_nhanh_test.py` ghim lệnh, biến môi trường và checkout mới của hai job; `ops/cong_cu_chon_test.py` là bộ mới của sổ (13 ca, 77 đột biến). Ca `c09` ghim nguyên biểu thức SHA gốc trong `ci.yml`, nên cho lượt `push` nghỉ trở lại thì đỏ.

## 3. write_set

- `.claude/dev/ci_dang_ky_test.py` (+12, −6)
- `.github/workflows/ci.yml` (+9, −2)
- `ops/ci_duong_nhanh_test.py` (+7, −4)
- `ops/cong_cu_chon.py` (+137, mới)
- `ops/cong_cu_chon_test.py` (+461, mới)

```yaml
nang_tran:
  ai_nang: ducthangho   # chờ chủ kho duyệt cùng băm này
  can_cu: >-
    `git diff --numstat` của bản vá đóng băng: 5 tệp, 626 dòng thêm, 12 dòng bỏ. 461 dòng là bộ thử của tệp bọc.
    Tệp bọc không có bộ thử thì không vào sổ CI được; hai bộ khoá workflow phải đổi cùng lúc với `ci.yml`, nếu không `gate` đỏ ngay.
  tran_cu: "≤ 6 tệp / ≤ 450 dòng thêm (ADR-0053)"
  tran_moi: "≤ 6 tệp / ≤ 650 dòng thêm"
```

Chung `.github/workflows/ci.yml` và `ops/ci_duong_nhanh_test.py` với `ci-nghi-buoc` (#2228, PR #2241), nên lease chỉ xin sau khi PR ấy merge. Bản vá này áp sạch trên `base_sha`, và trên cây ghép `base_sha` với PR ấy, cả ở head hiện tại `9de7c1d` lẫn ở bản sửa `7416ebc` (thêm hai commit chưa đẩy). Đo lease 01-01-2027 lúc 18:05 giờ Việt Nam: `ci-nghi-buoc-r4-g1-claude` giữ `ci.yml` và `ci_duong_nhanh_test.py`; `wp1851-r3-g1-claude` (PR #2247) giữ `ci_dang_ky_test.py` tới 09:57 ngày 02-01; hai tệp mới chưa có trên kho. Lúc xin lease phải đo lại.

## 4. ngoai_pham_vi

- Chọn từng đột biến theo hàm hay theo hàng như #2251. Bảng này sinh bằng câu lệnh và tự khoá bằng băm; mức cả bảng đơn giản hơn nhiều mà đã phủ 98 trên 129 merge.
- Bớt số ca cho mỗi đột biến (#1968). PR chạm vùng vẫn tốn như cũ.
- Job `gate`, `gate-registry`, `gate-ops`, `launcher`, `gate-packet-loop`.
- Cho lượt `push` lên `master` nghỉ. Muốn vậy phải có lượt đủ định kỳ và đổi bộ đánh giá log; để cho một gói khác, nếu chủ kho còn cần.
- `.claude/dev/chay-cong-windows.ps1`: script gọi tay, chạy bộ này trọn một lượt, không đổi nghĩa.

## 5. nghiem_thu

| # | Tiêu chí | Đỏ khi | Lúc chạy |
|---|---|---|---|
| A1 | `ops/cong_cu_chon_test.py`: 13 trên 13 ca, 77 trên 77 đột biến bị giết đúng ca đích | ca đỏ, đột biến sống hay chết sai ca | trước review |
| A2 | Bộ đánh giá log không đổi và không nhận nhầm: đưa dòng `MẢNH NGHỈ`, `GOM NGHỈ` vào `danh_gia` của `ops/danh_gia_gate.py` thì ra `not_measured` | ra `passed` | trước review |
| A3 | `ops/ci_duong_nhanh_test.py`: trọn ca; 111 đột biến nhắm `ci.yml` bị giết đúng ca; neo của cả 798 đột biến còn áp được | lệch một khoá của workflow | trước review; trọn 798 ở CI của PR |
| A4 | Sổ: `loi_g5_workflow`, `kiem`, `loi_phu_thuoc`, `loi_ruff_ci` rỗng; `actionlint` sạch trên `ci.yml` | có lỗi | trước review |
| A5 | `ops/cong_cu_test.py` ở chế độ của job `gate`: 61 trên 61 ca, cổng cây thật đạt | ca đỏ | trước review |
| A6 | Đầu tới cuối trên kho thật: PR sửa `.claude/dev/launcher.py` và `CLAUDE.md` thì tám mảnh nghỉ, gom đạt; bỏ một phiếu, đổi số run, job mảnh không `success` hay thư mục phiếu là liên kết thì gom đỏ; thêm `ops/yaml.py`, `ops/lease_publish_test/__init__.py`, một workflow mới, `ops/.gitattributes`, tệp trong `.githooks`, `RELEASE_MANIFEST.json` hay thư mục lạ thì chạy đủ; thêm `ops/la.py`, `ops/yaml.notes.py`, `ops/json.bak/README.md` hay `ops/canary/__init__.py` cũng chạy đủ; thêm `ops/specs/la.py` hay `docs/a.md` thì nghỉ; không có thư mục mảnh ở `day_du` thì gom đỏ; đường nhanh không đổi | kết quả khác | trước review |
| A7 | `phan_chung()` của sổ: `PHẢN CHỨNG: N/N đỏ đúng`, hoặc không lọt thêm ca nào so với nền | lọt ca mới | trước khi cấp lease |
| A8 | CI của chính PR xanh. PR này chạm vùng, nên chạy đủ 499 đột biến qua tệp bọc, log có dòng `G5 CHON: chạy đủ (KhongDo: PR chạm …)` | thiếu dòng, hay đỏ | trước merge |
| A9 | Canary: lượt CI của PR vào `master` đầu tiên sau land mà tám job `gate-cong-cu` Ubuntu thật sự chạy (không `skipped`) và phép tính tại máy trả ra phiếu. Phép tính: checkout sạch đúng commit mà bước checkout của lượt ấy in ra, rồi `python3 -c "import sys; sys.path.insert(0,'ops'); import cong_cu_chon as c; print(c.quyet_dinh('.', '<base.sha của sự kiện>', '<run_id>'))"` trong tiến trình mới, trước khi đọc dòng `G5 CHON`. Trả lý do thay cho phiếu, hay không lấy được commit ấy, thì lượt ấy không phải canary, xét lượt sau. Ở canary: tám mảnh in `MẢNH NGHỈ`, gom in `GOM NGHỈ 8/8`, mỗi job dưới 3 phút | thiếu dòng hay dài hơn | sau land |
| A10 | Đối chứng của A9, không cần phép tính: lượt `push` của chính merge commit gói này. Cả tám mảnh có dòng `G5 CHON: chạy đủ (KhongDo: CONG_CU_CHON_GOC vắng`, và gom in `SỐ LIỆU GOM` với đủ 499 đột biến | có dòng NGHỈ, hay thiếu số | ngay sau land |

Miễn theo hướng chủ kho đã nêu cho mọi packet của kế hoạch CI: CI Windows, đo trên máy Windows, full mutant audit, CI hậu merge. Câu này chưa phải là miễn cho một SHA: trước merge, PR của gói phải có comment của chủ kho, hoặc comment ghi hộ dẫn lời chủ kho, mang hai dòng `windows: <SHA> mien` và `full_mutant_audit: <SHA> mien` với đúng head (`ADR-0060` M3, M9). CI hậu merge vẫn chạy để lưu kết quả, đỏ vẫn phải xử lý; A10 đọc chính lượt ấy.

Kết quả từng tiêu chí trên bản thử ghi ở `ket-qua-thu.md`.

## 6. Dự kiến

Đây là phép tính trên lịch sử, không phải cam kết.

- 98 trên 129 merge chạy đầy đủ (76%) có diff đủ điều kiện nghỉ. Mỗi lượt PR như vậy còn khoảng 6 phút máy cho tám job thay cho khoảng 176: ở run 53114533757 phần ngoài bước G5 của mỗi job mất 23 tới 46 giây, cộng vài giây đọc bảng. Tiết kiệm khoảng 170 phút máy mỗi lượt PR thuộc nhóm ấy; PR đẩy nhiều lần thì mỗi lần đều được tính.
- Lượt `push` sau merge không giảm phút nào.
- PR phải chạy đủ nhiều hơn con số lịch sử một ít khi `master` đi tiếp giữa lúc mở PR và lúc chạy, vì diff được so với cả hai mốc.
- Thời gian chờ của PR chỉ giảm khi `gate-registry` và `gate-ops` không còn là job xong cuối. Trên 52 lượt xanh từ 30-12, bỏ hai job ấy ra thì `gate-cong-cu-gop` là job xong cuối ở 45 lượt, trung vị 28,6 phút.

## 7. Lệch protocol và hệ quả cần chủ kho duyệt cùng băm

1. **§10.1, chọn test:** xin lệch trọn đoạn chọn test của §10.1 (danh sách loại thay đổi phải chạy đủ, và 2 tới 4 tuần chạy bóng trước khi bật bộ chọn), chỉ cho hai nhóm job `gate-cong-cu` và `gate-cong-cu-gop` ở lượt PR. Thay vào đó là đúng luật M2 và M3, không có ngoại lệ nào khác. Nghĩa là một PR sửa chính sách gate, bộ chọn của cổng khác, mã phát hành, hook hay mã an ninh mà không chạm vùng thì hai nhóm job này vẫn nghỉ. Lý do: 499 đột biến ấy đo `ops/cong_cu.py`, bộ cài công cụ và các tệp của vùng, không đo các tệp kia. Các job khác của PR giữ nguyên. Lượt nghỉ không phải bằng chứng bán kính, nên ở tầng T3 của §10.1 phần bán kính G5 của PR ấy là chưa đo trước merge, không phải đạt; lượt `push` sau merge đo đủ (T4). Tầng T2 không đổi: lệnh chạy tại máy gọi thẳng `ops/cong_cu_test.py` và vẫn chạy đủ. Ví dụ đã đo cho từng loại ở `ket-qua-thu.md`.
2. **Hai bộ chọn độc lập.** Bộ phân loại ở job `chuan-bi` quyết định job có khởi động không; PR chỉ có hồ sơ thì nó cho tám mảnh `skipped` như hôm nay, chưa tới tệp bọc. Khi bộ ấy lỗi, nó trả `day_du`, tám mảnh khởi động, rồi tệp bọc tự đo diff bằng git và vẫn có thể cho nghỉ. Lỗi của chính tệp bọc thì luôn là chạy đủ.
3. **Lỗi lộ muộn hơn một bước:** từ lượt PR sang lượt `push` ngay sau merge. Phần có thể lộ muộn hẹp: PR không chạm vùng thì tệp bị đột biến, bộ thử và các phụ thuộc đã khai y hệt `master`. Còn lại là thứ không nằm trong kho (ảnh máy của GitHub, bản công cụ tải về lúc chạy, lỗi chập chờn), và một đột biến đổi màu vì `t16`, `t18` đọc tệp khác của kho trong khi chính hai ca ấy vẫn xanh ở nền.
4. **Bán kính hỏng trên `master` không còn chặn PR không chạm vùng.** Người thấy là lượt `push`. Ca nền đỏ thì vẫn chặn mọi PR như cũ.
5. **K2b của `kiem-merge` (#1462) đổi nghĩa.** Luật ấy xếp "G5 đủ" theo tên bước và kết luận `success` của tám job, không đọc log. Gói này giữ tên bước, nên lượt nghỉ vẫn được xếp là đủ, công tắc `TL_GIAM_G5_BO_MOI` không canh lớp giảm này, và cờ `--siet-g5-du` (đòi G5 đủ trên đúng head) cũng nhận lượt nghỉ. Phương án kia là đổi tên bước và thêm một lớp mới vào `packet_loop.py`; khi ấy `kiem-merge` cần đọc công tắc mà phiên cloud không đọc được, nên mọi PR nghỉ sẽ kẹt ở bước merge. Khuyến nghị: giữ tên bước và chấp nhận đổi nghĩa.
6. **Bộ đánh giá log** (`ops/danh_gia_gate.py`) chỉ tự chạy cho lượt `push` của `master`, là lượt vẫn chạy đủ, nên hồ sơ land không đổi. Ai gọi tay nó trên một lượt PR đã nghỉ thì hai nhóm job ra `not_measured`.
7. **Giới hạn còn lại của vùng:** PR sửa nội dung một tệp có sẵn mà bảng không khai và không nạp cùng bảng, nhưng bộ thử vẫn đọc, thì tệp bọc không thấy. Ca nền ở job `gate` vẫn chạy trên cây thật của PR; lượt `push` bắt phần còn lại.
8. Trần kích thước nâng như khối `nang_tran` ở mục 3.

## luat_dung

- Trần và lớp lặp: `ADR-0069` Q2 tới Q4. Trần kích thước: khối `nang_tran`.
- `master` đổi một tệp trong write set trước khi áp, kể cả do #2241: áp lại, chạy lại A1 tới A6. Không áp nguyên văn được thì ra revision mới.
- E2: thiếu quyền cấp lease hay merge thì dừng và hỏi, kèm băm và head.

## pham_vi_e

Chạm E4 và E5 (đổi cổng CI, lệch §10.1, đổi nghĩa K2b, nâng trần), nên chờ chủ kho duyệt băm.

## Hoàn tác

`git revert` một commit: tám mảnh lại chạy đủ ở mọi PR có mã. Cần một lượt đủ cho một ref mà không đổi mã thì gọi tay `ci.yml` với `che_do=day_du` và `runner_set=windows-and-ubuntu`.

## chua_do_duoc

- A8 tới A10. Windows. Vận chuyển artifact qua nhiều attempt trên Actions thật.
- Thời lượng thật của mảnh nghỉ trên runner; số ở mục 6 suy từ thời lượng các bước cài hiện nay.
- Tệp mà tiến trình con không phải Python mở (bash, git, actionlint) không nằm trong phép dò ở mục 1, và phép dò ấy chỉ phủ một trong tám mảnh.

## Số lần xuất hiện của lớp

Sau lượt 4: `phu-thuoc-thuc` 4, `ngoai-le-gate` 4, `dieu-kien-chon-canary` 2, `mau-lich-su` 2. Mục sổ xét lại cách làm: lượt 3 ở https://github.com/ducthangho/tra-luat/issues/2259#issuecomment-8279970216, lượt 4 ở https://github.com/ducthangho/tra-luat/issues/2259#issuecomment-8280956206. Theo `ADR-0069` Q3, lần thứ năm của một lớp là dừng cứng.

## 9. Đối chiếu lượt 4

Lượt 4 xếp F05, F06, F12 là đã vá thật, và F01, F03, F04, F08, F09, F10 không thụt lùi. F05, F06 thuộc phần đã rời gói (bộ đánh giá log, lượt tuần).

| Finding | Lớp | Cách làm lại |
|---|---|---|
| F02 | `phu-thuoc-thuc` | bỏ hẳn việc đoán tên mô-đun. Kho có liên kết hay submodule thì chạy đủ; thêm hay bớt một mục nạp được ngay trong `ops/` thì chạy đủ, kể cả tệp `__init__` mới trong thư mục có sẵn; so trên cả ba cây (HEAD và hai mốc). Ca `c11`, `c12`, mười hai đột biến |
| F07 | `ngoai-le-gate` | bỏ bảng liệt kê loại; xin lệch trọn đoạn chọn test cho đúng hai nhóm job ở lượt PR, thay bằng M2 và M3. Khai hai bộ chọn độc lập ở mục 7 điểm 2 |
| F11 | `dieu-kien-chon-canary` | A10 là lượt `push` của chính merge commit, không cần chọn; A9 đòi job thật sự chạy, đúng commit, đúng số run, tiến trình mới, và lý do thay cho phiếu thì không phải canary |
| F13 | `mau-lich-su` | lượt `push` không còn nghỉ; mục 1 ghi "có mã"; mục 6 chỉ tính phút của lượt PR |

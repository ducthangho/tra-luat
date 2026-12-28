tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# wp2030-do-lai r2 — Ca t20zn gọi lại có giới hạn đúng lời gọi hệ thống bị ELOOP oan của nhân Linux

```yaml
schema_version: 1
packet_id: wp2030-do-lai
packet_issue: 2030
mission_issue: null
revision: 2
generation: 1
spec_hash: <SHA-256 byte gốc của tệp, ghi ngoài tệp khi đóng băng>
objective: Khi chốt chạy trong ca t20zn, một lời gọi hệ thống trả ELOOP trên chuỗi dài hơn 20 symlink được gọi lại tối đa bốn lần; lỗi khác và ELOOP lặp lại vẫn làm ca đỏ.
write_set:
  - {type: exact, path: ops/ci_duong_nhanh_test.py}
depends_on: [wp2030-la, wp1967-nen]
executor: claude
reviewer: codex
environment: cloud
risk: sensitive
review_class: sensitive
windows: required
full_mutant_audit: required
acceptance_criteria: [A1, A2, A3, A4, A5]
```

## nguon_cap_viec và mốc

- Nguồn: [#2030](https://github.com/ducthangho/tra-luat/issues/2030). Chủ kho yêu cầu ngày 28-12-2026 (giờ Việt Nam), trong phiên `session_015GtxrYj3uUHT32jLxxg6Bn`: "Ghi nguyên nhân và cách tái hiện t20zn lên #2030. Soạn đặc tả bản vá chỉ sửa ca test: đo lại có giới hạn khi dòng thừa là ELOOP, kèm ca kiểm và đột biến. Codex review đặc tả xong thì báo tôi duyệt băm. Chờ wp1967-nen trả lease rồi mới xin cấp lease."
- Đặc tả này không phải lease và không cho phép bắt đầu thi công.
- **B** là đầu `master` lúc cấp lease, ghi vào `base_sha`; **T** là ứng viên; diff nghiệm thu là `B..T`.
- Mốc lúc soạn, đo 28-12-2026: `2856e874792548aa388e255fc1ac7dc3dfac2d86`; blob `ops/ci_duong_nhanh_test.py` là `d751f36c61216426ba343baaf21da5db761273a4`, `ops/ci_duong_nhanh.py` là `c3e7944c742825350f338f79325ef394dbf07bc5`.
- Tệp của `write_set` đang do lease `wp1967-nen-r2-g1-antigravity` giữ, hạn `2026-12-29T02:32:55Z`. Chỉ xin lease khi `ops/lease_publish.py ai-dang-giu` ra `NGƯỜI_GIỮ 0` cho tệp ấy. wp1967-nen sẽ đổi tệp, nên đặc tả ghim **nội dung bản vá**, không ghim blob của tệp test.
- **B hợp lệ** khi đủ hai điều: `git rev-parse <B>:ops/ci_duong_nhanh.py` ra đúng blob ở trên; và bản vá ghim đặt được lên B bằng `git apply --3way`, rc 0, `git ls-files -u` rỗng, ra đúng băm dòng đổi. Sai một điều thì phát hành revision mới, không gỡ xung đột bằng tay.
- **Định danh:** packet độc lập, không thuộc Mission nào, nên `mission_issue` là `null`. `wp2030-do-lai` theo tiền lệ `wp2030-la` (cùng Issue, đã đi hết lease, `kiem-merge`, `kiem-dong-wp`); lease, sổ và mọi bản ghi dùng nguyên ID này. Đường `_1174_human_evidence` của `packet_loop.py` đòi ID dạng `wp<số>` và một tệp admission riêng; packet không đi đường ấy, `human_audited` ghi bằng lời duyệt của chủ kho neo SHA như wp2030-la.
- **Quan hệ với wp2030-la:** packet ấy đã xong và đóng được, mục tiêu của nó là phần kiểm lá của chốt. Packet này là việc mới, không phải phần tách hay kế nhiệm theo ADR-0069 Q3, nên không dùng ID mới để đặt lại trần nào đang chạm.
- **r2 thay r1** (`f1a440115f48c605f8febd82548f471a4b20589405870d79389891a91ca3f39f`, Codex review lượt 1 `changes_requested`, 3 P1 và 5 P2; verdict ở `ops/specs/wp2030-do-lai/review/`). r1 đo lại cả danh sách kết quả của chốt, nên che được EIO thật ở `is_dir` và một lần kết quả TREO sai. r2 bỏ cách ấy, gọi lại ở đúng lời gọi hệ thống. Bản vá của r1 chỉ còn ở commit `07e721ab1995944f9b9bacca87d110058609784f`.

## Nguyên nhân

Bằng chứng và cách tái hiện: [`issuecomment-8141102038`](https://github.com/ducthangho/tra-luat/issues/2030#issuecomment-8141102038). Tóm tắt:

- Nhân Linux trước 7.4 thử phân giải đường dẫn bằng lượt nhanh trước. Lượt ấy hỏng giữa chừng, chẳng hạn vì có mount hay umount trên máy, thì nhân làm lại mà không đặt lại bộ đếm symlink. Một đường dẫn hợp lệ có 21 đến 40 symlink vì thế có thể bị đếm hai lần, vượt trần 40 và ra `ELOOP` oan.
- `t20zn` phải dựng chuỗi hơn 40 symlink để có một chuỗi quá giới hạn thật, nên các đường 21 đến 40 symlink luôn có mặt. Không né được bằng cách đổi fixture.
- Trong 104 lần chạy ca dưới mount liên tục (tất cả đỏ), dòng thừa có ba dạng: 69 dòng `OSError[ELOOP/40] tai os.walk`, 60 dòng `OSError[ELOOP/40] tai os.stat`, và 69 dòng `OSError[khong_ro/None] tai DirEntry.is_dir (la)`. Dạng thứ ba là lỗi ở `DirEntry.is_dir` mà `os.walk` nuốt mất errno (giới hạn đã khai ở wp2030-la); 54 trong 104 lần có dạng này. Lên tới kết quả của chốt thì không còn phân biệt được nó với lỗi đọc thật, nên phải bắt ở chỗ lỗi phát sinh. Mọi dòng thừa có đường dẫn từ 21 đến 40 mắt.
- Lần đỏ gốc ở lượt `52035161783` không ghi errno. Nó khớp cơ chế này về lớp ngoại lệ, số symlink và bản nhân, không phải bằng chứng trực tiếp.

## muc_tieu

Mọi mục nằm trong `ops/ci_duong_nhanh_test.py`.

1. Bộ bao `goi_lai_khi_eloop_oan()`: trong khối `with`, `os.stat`, `os.lstat`, `os.scandir` và `DirEntry.is_dir` ném ELOOP trên đường dẫn kết thúc bằng ít nhất 21 mắt `/l` thì gọi lại chính lời gọi ấy, tổng cộng tối đa năm lần gọi. errno khác, đường dẫn khác, hay ELOOP ở cả năm lần thì ném nguyên ngoại lệ. Không nghỉ, không đụng kết quả của chốt.
2. `t20zn` chạy chốt trong khối ấy, đúng một lần cho mỗi nhánh. Fixture, hai nhánh `xuoi` và `nguoc`, `chep_nhu_t82` và điều kiện "đúng một dòng TREO từ đầu chuỗi" giữ nguyên.
3. Ca mới `t2030_eloop_oan_chi_goi_lai_dung_loi_goi` và mười tám đột biến `eloop_*`.

Vì sao không che lỗi thật: ELOOP do chuỗi quá 40 symlink lặp lại ở mọi lần gọi nên vẫn tới chốt; lỗi khác không bao giờ được gọi lại; chốt không chạy lại nên một kết quả sai của chốt, dù chỉ một lần, vẫn làm ca đỏ. Chốt `kiem_symlink_treo_ca_cay` không đổi: cổng thật gặp ELOOP oan vẫn đỏ như trước.

## Bản vá ghim

Bản vá là `ops/specs/wp2030-do-lai/ban-va.patch` ở cùng commit với đặc tả, SHA-256 `c1d9fed225b2f393993f8fa7771c0d698169d32aa4e7003dbade90954bd82c4e`. Executor đặt đúng bản vá ấy lên B, không sửa thêm gì.

- **Đồng nhất cây (điều kiện chính):** dựng cây kỳ vọng trong index tạm từ B rồi so với cây của T; hai OID phải bằng nhau.

  ```bash
  git worktree add --detach <tạm> <B> && git -C <tạm> apply --3way --index <ban-va.patch> && git -C <tạm> write-tree && git rev-parse '<T>^{tree}'
  ```

- **Băm dòng đổi (đối chiếu qua các nền):**

  ```bash
  git diff --no-ext-diff --no-color -U0 <B> <T> -- ops/ci_duong_nhanh_test.py | sed '1,/^+++ /d' | grep -E '^[+-]' | sha256sum
  ```

  phải ra `21a8dac18782160493eddfc5a283e92a8e20709887e0faba97deed5fc657c491`.

Đã đo bằng đúng `git apply --3way`: rc 0 trên mốc và trên mốc có đặt sẵn bản thử của wp1967-nen (`effaa1a5977b129f1f0cbee458026e3a634e77f3:ops/specs/wp1967-nen/ban-thu.patch`, SHA-256 `69fa980011a7ce33244f97a8e5527632ce9170e3c91f56c962e83e51cbf0a9e6`, nhánh `ops/wp1967-nen-r2-spec`), hai nền ra cùng băm dòng đổi.

## ngoai_pham_vi

- `ops/ci_duong_nhanh.py`: chốt không thử lại và không đổi cách in lỗi. Cây của kho không có chuỗi quá 20 symlink nên chốt chưa gặp lỗi này ngoài ca test.
- Lỗi của nhân: không vá, không đòi bản nhân.
- `chep_nhu_t82` không được bọc: ca chỉ đòi nó vấp, và ELOOP oan cũng là vấp.
- Năm lần gọi liên tiếp đều dính ELOOP oan: ca vẫn đỏ. Không thấy ở phép đo nào, kể cả dưới mount liên tục.
- Dấu vết của các lần gọi lại: bộ chạy bỏ đầu ra của ca đạt, nên không tới được log CI.
- Các ca symlink khác: đo dưới cùng điều kiện, `t20zi` đến `t20zm`, `t20zo`, `t144`, `t145` mỗi ca 6 lần, 0 đỏ.

## nghiem_thu

Đo trên T, Linux, trừ chỗ ghi khác.

- **A1 · ca mới.** `python3 -B ops/ci_duong_nhanh_test.py --mot-ca t2030_eloop_oan_chi_goi_lai_dung_loi_goi` rc 0. Ca so đúng errno ném ra và số lần gọi:
  - ở cả bốn nơi gọi, đường 32 mắt, chín chuỗi lỗi: không lỗi; ELOOP một, bốn, năm, chín lần; EIO ngay; EIO sau một ELOOP; EIO sau bốn ELOOP; EMFILE;
  - ở cả bốn nơi gọi, một ELOOP trên đường 1 và 20 mắt (ném ngay), 21, 33, 40, 41 mắt (gọi lại một lần), và đường không kết thúc bằng chuỗi `/l` (ném ngay);
  - `t20zn` thật với chốt thật, lỗi tiêm ở tầng `os` chỉ trong lúc chốt chạy, tại `os.stat`, `os.scandir`, `DirEntry.is_dir`: ELOOP một lần thì đạt, ELOOP mãi thì đỏ, EIO một lần thì đỏ. Phần này không đếm số lần gọi, nên ELOOP oan có thật trên máy không làm ca đỏ. Trên Windows bỏ phần này vì đường dẫn ở đó không bao giờ khớp mẫu.
- **A2 · đột biến.** Mỗi đột biến trên chính tệp test bị ca `t2030` giết đúng lý do:

  | # | tên | đột biến |
  |---|---|---|
  | E1 | `eloop_mot_lan_goi` | không gọi lại |
  | E2 | `eloop_bon_lan_goi` | trần 4 thay cho 5 |
  | E3 | `eloop_sau_lan_goi` | trần 6 thay cho 5 |
  | E4 | `eloop_moi_errno` | gọi lại với mọi errno |
  | E5 | `eloop_loi_khac_tu_lan_hai` | chỉ xét errno ở lần đầu |
  | E6 | `eloop_khong_xet_duong` | gọi lại với mọi đường dẫn |
  | E7 | `eloop_nguong_20` | ngưỡng 20 mắt |
  | E8 | `eloop_nguong_22` | ngưỡng 22 mắt |
  | E9 | `eloop_chan_tren_32` | chỉ nhận tới 32 mắt |
  | E10 | `eloop_chan_tren_40` | chỉ nhận tới 40 mắt |
  | E11 | `eloop_khop_dau_duong` | không đòi đường dẫn kết thúc bằng chuỗi `/l` |
  | E12 | `eloop_nuot_khi_het_lan` | hết lần thì nuốt ELOOP |
  | E13 | `eloop_bo_stat` | không bọc `os.stat` |
  | E14 | `eloop_bo_lstat` | không bọc `os.lstat` |
  | E15 | `eloop_bo_scandir` | không bọc `os.scandir` |
  | E16 | `eloop_bo_is_dir` | không bọc `DirEntry.is_dir` |
  | E17 | `eloop_t20zn_khong_boc` | `t20zn` không dùng bộ gọi lại |
  | E18 | `eloop_t20zn_loc_dong` | `t20zn` bỏ mọi dòng không phải TREO |

- **A3 · hành vi cũ giữ nguyên.** Chạy trọn `ops/ci_duong_nhanh_test.py` ở T: rc 0, `TONG: DAT`, mọi ca đạt, mọi đột biến bị giết; so với B thêm đúng 1 ca và 18 đột biến (mốc lúc soạn: 147 ca, 680 đột biến). Nếu wp1967-nen đã land thì B có số khác; vẫn đòi đúng phần thêm này. Không ca hay đột biến nào của B bị xoá, đổi tên hay đổi kỳ vọng.
- **A4 · tái hiện.** Trên Linux có quyền root và nhân còn lỗi: `python3 ops/specs/wp2030-do-lai/do_tai_hien.py <cây B> <cây T> 30 0.05 <tệp>` rc 0 (SHA-256 của script `0dbee1eb8faf0032b5647efba0b021975d32c9f606a424dffa4096142bc7c3ae`). Script chạy xen kẽ hai cây, đếm số lần mount thật, lưu đầu ra từng lượt, và chỉ tính B "đỏ vì ELOOP" khi mọi dòng không đo được đúng dạng ở mục *Nguyên nhân*. Rc 1 là T có lượt không đạt: tiêu chí đỏ, không chạy lại để lấy kết quả khác. Rc 3 là không kết luận được: tìm lý do, chạy lại với nhiều lượt hơn, và mọi lượt T đỏ ở lần nào cũng tính.
- **A5 · phạm vi và cổng.** Cây của T đồng nhất và băm dòng đổi đúng theo mục *Bản vá ghim*; `git diff --name-only B T` ra đúng một tệp; `git diff --check B T` rc 0; `python3 -m ruff check --select F ops/ci_duong_nhanh_test.py` không thêm cảnh báo so với B; `python .claude/dev/packet_loop.py doctrine-scan --root .` rc 0 và in `sạch` kèm số tệp lớn hơn 0; `python scripts/tl.py --selftest` đạt N/N. CI của PR xanh trên đúng T. Windows và `full_mutant_audit` là `required`; bước nào chủ kho miễn thì phải có lời miễn neo đúng SHA và ghi là miễn, không ghi là đạt.

## Kích thước và bản thử

Bản thử là chính bản vá ghim đặt trên mốc; đo 28-12-2026, Linux, Python 3.13, nhân `6.18.44-fc-v5796`:

- `git diff --numstat`: +170/-1, một tệp, dưới trần của ADR-0053. `git diff --check` rc 0, `ruff --select F` sạch.
- 18/18 đột biến `eloop_*` bị giết đúng ca. Bộ kiểm kê: 148 ca, 698 đột biến, không tên nào trùng.
- 148/148 ca đạt, mỗi ca một tiến trình riêng bằng `--mot-ca`.
- Tái hiện bằng `do_tai_hien.py`:

  | nghỉ giữa hai lần mount | số lần mount | bản mốc | bản thử |
  |---|---:|---|---|
  | 0 giây | 4.667 | đỏ vì ELOOP 12/12 | đạt 12/12 |
  | 0,05 giây | 818 | đỏ vì ELOOP 4/30 | đạt 30/30 |

- Đặt trên bản thử của wp1967-nen: `t2030` và `t1967_nen_chay_mot_lan_va_van_chan_giet` rc 0.

## luat_dung và pham_vi_e

- Điểm dừng có sẵn: PROTOCOL §3.2.1, §4, §8, §12; ADR-0053; ADR-0055; ADR-0060 M1 đến M12; ADR-0068; ADR-0069.
- E2: duyệt băm, cấp lease, `human_audited`, duyệt merge neo SHA theo ADR-0060 M7, lời miễn mốc cổng nếu có, và quyết định đóng #2030 sau khi packet land (điều kiện đóng của Issue đòi errno từ một lần đỏ thật hoặc quyết định của chủ kho).
- `pham_vi_e`: không chạm E4. Coi là chạm **E5**, vì tệp test là một phần của check bắt buộc `gate-ops` và packet làm một ca bớt đỏ khi nhân trả ELOOP oan. Packet không thuộc Mission nào, nên chờ chủ kho duyệt băm.

## hinh_dang_ke_thua

Bài học chép từ wp2030-la: ghim blob của tệp mà packet khác đang giữ làm đặc tả phải ra revision mới hai lần (r3, r4), nên ở đây ghim nội dung bản vá.

Lớp của chính packet này, sau review đặc tả lượt 1, mỗi lớp xuất hiện 1 lần:

| lớp | cách vá ở r2 |
|---|---|
| `ghep-ban-va` | dời chỗ chèn đột biến; đo ghép bằng đúng `git apply --3way` |
| `mat-errno` | bắt lỗi ở lời gọi hệ thống, nơi errno còn nguyên; EIO ở `is_dir` có ca kiểm |
| `bat-bien-treo` | chốt chỉ chạy một lần, không còn đo lại kết quả |
| `dem-lan-do` | phần tích hợp không đếm số lần gọi |
| `do-phu-mau` | biên 1, 20, 21, 33, 40, 41 mắt; EIO từ lần thứ hai; đột biến chặn miền trên |
| `chung-cu-tai-hien` | script A4 phân loại từng lượt, đếm mount, lưu đầu ra |
| `dong-nhat-cay` | so OID cây kỳ vọng với cây của T |
| `dinh-danh-packet` | `mission_issue: null`, ghi rõ định danh và quan hệ với wp2030-la |

## chua_do_duoc

- Trên Windows: chưa chạy bản thử. Đường dẫn ở đó dùng dấu `\` nên không khớp mẫu và không lời gọi nào được gọi lại; phần đơn vị của `t2030` dùng đường dẫn dựng sẵn.
- Trọn 698 đột biến trên bản thử; đo trên T theo A3.
- Tiến trình nào đã mount hay umount trên máy CI ở lần đỏ gốc, và bản nhân 7.0 của Ubuntu có tự vá lỗi hay không.
- Mọi tiêu chí trên T; CI, connector, `human_audited`.

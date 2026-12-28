tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# wp2030-do-lai r1 — Ca t20zn đo lại có giới hạn khi dòng thừa là ELOOP oan của nhân Linux

```yaml
schema_version: 1
packet_id: wp2030-do-lai
packet_issue: 2030
mission_issue: khong_co
revision: 1
generation: 1
spec_hash: <SHA-256 byte gốc của tệp, ghi ngoài tệp khi đóng băng>
objective: Ca t20zn đo lại tối đa năm lần khi dòng thừa là ELOOP oan của nhân Linux; lỗi thật, lỗi khác và ELOOP lặp lại vẫn làm ca đỏ.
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
- **B hợp lệ** khi đủ hai điều: `git rev-parse <B>:ops/ci_duong_nhanh.py` ra đúng blob ở trên; và bản vá đặt được lên B bằng `git apply --3way` rc 0, không xung đột, ra đúng băm dòng đổi ở mục *Bản vá ghim*. Sai một điều thì phát hành revision mới, không gỡ xung đột bằng tay.

## Nguyên nhân

Bằng chứng và cách tái hiện: [`issuecomment-8141102038`](https://github.com/ducthangho/tra-luat/issues/2030#issuecomment-8141102038). Tóm tắt:

- Nhân Linux trước 7.4 thử phân giải đường dẫn bằng lượt nhanh trước. Lượt ấy hỏng giữa chừng, chẳng hạn vì có mount hay umount trên máy, thì nhân làm lại mà không đặt lại bộ đếm symlink. Một đường dẫn hợp lệ có 21 đến 40 symlink vì thế có thể bị đếm hai lần, vượt trần 40 và ra `ELOOP` oan.
- `t20zn` phải dựng chuỗi hơn 40 symlink để có một chuỗi quá giới hạn thật, nên các đường 21 đến 40 symlink luôn có mặt. Không né được bằng cách đổi fixture.
- Trong 104 lần chạy ca dưới mount liên tục (tất cả đỏ), dòng thừa có ba dạng: 69 dòng `OSError[ELOOP/40] tai os.walk`, 60 dòng `OSError[ELOOP/40] tai os.stat`, và 69 dòng `OSError[khong_ro/None] tai DirEntry.is_dir (la)`. Dạng thứ ba cùng nguyên nhân: `os.walk` hỏi `is_dir`, gặp lỗi thì nuốt mất errno (giới hạn đã khai ở wp2030-la). Không lần nào có hơn một dòng TREO.
- **Điểm rộng hơn câu chữ của chủ kho, cần chủ kho biết khi duyệt băm:** dạng thứ ba không mang chữ ELOOP. Nếu không nhận nó thì khoảng một phần ba số lần lỗi vẫn làm ca đỏ. Đặc tả nhận dạng này, và chỉ khi đường dẫn kết thúc bằng ít nhất 21 mắt `/l`.
- Lần đỏ gốc ở lượt `52035161783` không ghi errno. Nó khớp cơ chế này về lớp ngoại lệ, số symlink và bản nhân, không phải bằng chứng trực tiếp.

## muc_tieu

Mọi mục nằm trong `ops/ci_duong_nhanh_test.py`.

1. Mẫu `DONG_ELOOP_OAN` nhận đúng ba dạng dòng ở mục *Nguyên nhân*, khớp trọn dòng, với đường dẫn kết thúc bằng ít nhất 21 mắt `/l`.
2. Hàm `do_lai_khi_eloop(do, lan=5, nghi=time.sleep)` gọi `do()` và đo lại khi có ít nhất một dòng khớp mẫu và mọi dòng còn lại là dòng TREO. Tối đa năm lần đo, nghỉ 0,5 giây giữa hai lần. Trả nguyên danh sách của lần đo cuối, không lọc dòng nào.
3. `t20zn` lấy kết quả chốt qua hàm ấy. Fixture, hai nhánh `xuoi` và `nguoc`, và điều kiện "đúng một dòng TREO từ đầu chuỗi" giữ nguyên.
4. Ca mới `t2030_eloop_oan_do_lai_co_gioi_han` và mười tám đột biến `eloop_*`.

Chốt `kiem_symlink_treo_ca_cay` không đổi: cổng thật gặp ELOOP oan vẫn đỏ như trước.

## Bản vá ghim

Bản vá là `ops/specs/wp2030-do-lai/ban-va.patch` ở cùng commit với đặc tả, SHA-256 `9829fde01fd95188aa16d787dd03dedba8d3913f4cb9082f2f64a84d7ce9dfb6`. Executor đặt đúng bản vá ấy lên B, không sửa thêm dòng nào.

Băm dòng đổi, không phụ thuộc số dòng và ngữ cảnh:

```bash
git diff --no-ext-diff --no-color -U0 <B> <T> -- ops/ci_duong_nhanh_test.py | sed '1,/^+++ /d' | grep -E '^[+-]' | sha256sum
```

phải ra `5ad50c37ae7fba97e8a77a8237e008b07061b4045ecd5084385dd124bcb9a7df`. Đã đo ra cùng băm này trên mốc và trên mốc có đặt sẵn bản thử của wp1967-nen (`effaa1a5977b129f1f0cbee458026e3a634e77f3:ops/specs/wp1967-nen/ban-thu.patch`).

## ngoai_pham_vi

- `ops/ci_duong_nhanh.py`: chốt không thử lại và không đổi cách in lỗi. Cây của kho không có chuỗi quá 20 symlink nên chốt chưa gặp lỗi này ngoài ca test.
- Lỗi của nhân: không vá, không đòi bản nhân.
- ELOOP oan ở `os.stat (la)`, `os.lstat (la)` hay hiện thành dòng TREO lạ: chưa thấy ở phép đo nào, và là hình dạng một lỗi thật cũng có thể mang. Ca đỏ ngay.
- Máy có mount liên tục không nghỉ: cả năm lần đo đều dính, ca vẫn đỏ.
- In dấu vết khi phải đo lại mà cuối cùng đạt: bộ chạy bỏ đầu ra của ca đạt, nên dấu ấy không tới được log CI.
- Các ca symlink khác: đo dưới cùng điều kiện, `t20zi` đến `t20zm`, `t20zo`, `t144`, `t145` mỗi ca 6 lần, 0 đỏ.

## nghiem_thu

Đo trên T, Linux, trừ chỗ ghi khác.

- **A1 · ca mới.** `python3 -B ops/ci_duong_nhanh_test.py --mot-ca t2030_eloop_oan_do_lai_co_gioi_han` rc 0. Ca so bằng nhau cả danh sách trả về, số lần đo và các lần nghỉ:
  - mỗi dạng ELOOP oan, có hay không kèm dòng TREO, kể cả số errno 62 và đúng 21 mắt: đo lại đúng một lần rồi đạt;
  - bốn lần oan rồi sạch: đạt ở lần thứ năm; oan mãi: dừng ở lần thứ năm và trả nguyên danh sách;
  - 14 danh sách không được đo lại: rỗng, một hay hai dòng TREO, 20 mắt, `os.stat (la)`, `os.lstat (la)`, `khong_ro/None` ở `os.walk`, EIO, EMFILE, dòng EIO có chuỗi ELOOP nằm trong đường dẫn, ELOOP kèm EIO, ELOOP kèm dòng LA, ELOOP kèm dòng VONG;
  - `t20zn` thật, chèn thêm dòng vào kết quả của chốt: chèn một lần thì đạt với hai lần đo mỗi nhánh; chèn mãi thì đỏ sau năm lần; chèn EIO thì đỏ ngay lần đầu.
- **A2 · đột biến.** Mỗi đột biến trên chính tệp test bị ca `t2030` giết đúng lý do:

  | # | tên | đột biến |
  |---|---|---|
  | E1 | `eloop_bo_do_lai` | chỉ đo một lần |
  | E2 | `eloop_bot_mot_lan` | trần 4 thay cho 5 |
  | E3 | `eloop_them_mot_lan` | trần 6 thay cho 5 |
  | E4 | `eloop_moi_errno` | mọi errno ở `os.walk`, `os.stat` là ELOOP oan |
  | E5 | `eloop_bo_noi_walk` | bỏ nơi gọi `os.walk` |
  | E6 | `eloop_bo_noi_stat` | bỏ nơi gọi `os.stat` |
  | E7 | `eloop_bo_noi_is_dir` | bỏ dạng `DirEntry.is_dir (la)` |
  | E8 | `eloop_them_noi_la` | nhận thêm `os.stat (la)`, `os.lstat (la)` |
  | E9 | `eloop_khong_ro_moi_noi` | `khong_ro/None` ở mọi nơi gọi |
  | E10 | `eloop_nguong_20` | ngưỡng 20 symlink |
  | E11 | `eloop_nguong_22` | ngưỡng 22 symlink |
  | E12 | `eloop_khop_giua_dong` | khớp giữa dòng thay cho trọn dòng |
  | E13 | `eloop_bo_xet_dong_khac` | đo lại dù có dòng lỗi khác |
  | E14 | `eloop_loc_dong_khi_het_lan` | hết lần thì bỏ dòng ELOOP khỏi kết quả |
  | E15 | `eloop_loc_dong_khong_do_lai` | bỏ dòng ELOOP ngay, không đo lại |
  | E16 | `eloop_bo_nghi` | không nghỉ giữa hai lần |
  | E17 | `eloop_t20zn_khong_do_lai` | `t20zn` gọi thẳng chốt |
  | E18 | `eloop_t20zn_loc_eloop` | `t20zn` bỏ dòng ELOOP, không đo lại |

- **A3 · hành vi cũ giữ nguyên.** Chạy trọn `ops/ci_duong_nhanh_test.py` ở T: rc 0, `TONG: DAT`, mọi ca đạt, mọi đột biến bị giết; so với B thêm đúng 1 ca và 18 đột biến (mốc lúc soạn: 147 ca, 680 đột biến). Không ca hay đột biến nào của B bị xoá, đổi tên hay đổi kỳ vọng.
- **A4 · tái hiện.** Trên Linux có quyền root và nhân còn lỗi, chạy `t20zn` của B và của T cùng lúc, cùng nhịp một lần mount rồi umount, nghỉ 0,05 giây, mỗi bên ít nhất 25 lần: B đỏ ít nhất 1 lần, T đỏ 0 lần. B đỏ 0 lần thì phép đo không kết luận được, tăng số lần rồi đo lại.
- **A5 · phạm vi và cổng.** Băm dòng đổi đúng mục *Bản vá ghim*; `git diff --name-only B T` ra đúng một tệp; `git diff --check B T` rc 0; `python3 -m ruff check --select F ops/ci_duong_nhanh_test.py` không thêm cảnh báo so với B; `python .claude/dev/packet_loop.py doctrine-scan --root .` rc 0 và in `sạch` kèm số tệp lớn hơn 0; `python scripts/tl.py --selftest` đạt N/N. CI của PR xanh trên đúng T. Windows và `full_mutant_audit` là `required`; bước nào chủ kho miễn thì phải có lời miễn neo đúng SHA và ghi là miễn, không ghi là đạt.

## Kích thước và bản thử

Bản thử là chính bản vá ghim đặt trên mốc; đo 28-12-2026, Linux, Python 3.13, nhân `6.18.44-fc-v5796`:

- `git diff --numstat`: +93/-1, một tệp, dưới trần của ADR-0053. `git diff --check` rc 0, `ruff --select F` sạch.
- `t2030` và `t20zn` rc 0. 18/18 đột biến `eloop_*` bị giết đúng ca. 17 đột biến cũ khớp tên `chuoi_khu_trung` hay `symlink_treo` vẫn bị giết.
- Bộ kiểm kê: 148 ca, 698 đột biến, không tên đột biến nào trùng. Lượt chạy trọn 148 ca chưa xong lúc viết đặc tả; đo trên T theo A3.
- Tái hiện, hai bản chạy cùng lúc, cùng nhịp mount:

  | nghỉ giữa hai lần mount | bản mốc | bản thử |
  |---|---|---|
  | 0,2 giây | đỏ 1/29 | đỏ 0/27 |
  | 0,05 giây | đỏ 6/32 | đỏ 0/29 |

- Đặt trên bản thử của wp1967-nen: `t2030` và `t1967_nen_chay_mot_lan_va_van_chan_giet` rc 0.

## luat_dung và pham_vi_e

- Điểm dừng có sẵn: PROTOCOL §3.2.1, §4, §8, §12; ADR-0053; ADR-0055; ADR-0060 M1 đến M12; ADR-0068; ADR-0069.
- E2: duyệt băm, cấp lease, `human_audited`, duyệt merge neo SHA theo ADR-0060 M7, lời miễn mốc cổng nếu có, và quyết định đóng #2030 sau khi packet land (điều kiện đóng của Issue đòi errno từ một lần đỏ thật hoặc quyết định của chủ kho).
- `pham_vi_e`: không chạm E4. Coi là chạm **E5**, vì tệp test là một phần của check bắt buộc `gate-ops` và packet làm một ca bớt đỏ trong điều kiện hẹp đã nêu. Packet không thuộc Mission nào, nên chờ chủ kho duyệt băm.

## hinh_dang_ke_thua

Packet mới trên cùng Issue với wp2030-la, `packet_id` mới, mục tiêu khác (nguyên nhân gốc, không phải phần nợ). Không lớp lỗi nào của wp2030-la đã gây dừng. Bài học chép sang: ghim blob của tệp mà packet khác đang giữ làm đặc tả phải ra revision mới hai lần (wp2030-la r3, r4), nên ở đây ghim nội dung bản vá.

## chua_do_duoc

- Trên Windows: chưa chạy bản thử. Đường dẫn ở đó in bằng dấu `\\` nên mẫu không khớp và `t20zn` không bao giờ đo lại; ca `t2030` chỉ dùng chuỗi dựng sẵn cho phần mẫu, còn phần chạy `t20zn` thật cần quyền tạo symlink như ca gốc.
- Trọn 148 ca và 698 đột biến trên bản thử; đo trên T theo A3.
- Tiến trình nào đã mount hay umount trên máy CI ở lần đỏ gốc, và bản nhân 7.0 của Ubuntu có tự vá lỗi hay không.
- Mọi tiêu chí trên T; CI, connector, `human_audited`.

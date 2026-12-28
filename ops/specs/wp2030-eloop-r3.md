tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# wp2030-eloop r3 — Ca t20zn gọi lại có giới hạn đúng lời gọi hệ thống bị ELOOP oan của nhân Linux

```yaml
schema_version: 1
packet_id: wp2030-eloop
packet_issue: 2030
mission_issue: null
revision: 3
generation: 1
spec_hash: <SHA-256 byte gốc của tệp, ghi ngoài tệp khi đóng băng>
objective: Trong lúc chốt chạy ở ca t20zn, lời gọi hệ thống trả ELOOP trên đường kết thúc bằng hơn 20 symlink được gọi lại tối đa bốn lần; lỗi khác không được gọi lại, và điều kiện đạt của t20zn giữ nguyên.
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
acceptance_criteria: [A1, A2, A3, A4]
```

## nguon_cap_viec và mốc

- Nguồn: [#2030](https://github.com/ducthangho/tra-luat/issues/2030). Chủ kho yêu cầu ngày 28-12-2026 (giờ Việt Nam), trong phiên `session_015GtxrYj3uUHT32jLxxg6Bn`: "Ghi nguyên nhân và cách tái hiện t20zn lên #2030. Soạn đặc tả bản vá chỉ sửa ca test: đo lại có giới hạn khi dòng thừa là ELOOP, kèm ca kiểm và đột biến. Codex review đặc tả xong thì báo tôi duyệt băm. Chờ wp1967-nen trả lease rồi mới xin cấp lease."
- Đặc tả này không phải lease và không cho phép bắt đầu thi công.
- **B** là đầu `master` lúc cấp lease, ghi vào `base_sha`; **T** là ứng viên; diff nghiệm thu là `B..T`.
- Mốc lúc soạn, đo 28-12-2026: `2856e874792548aa388e255fc1ac7dc3dfac2d86`; hai blob dưới đây y nguyên ở `6a066a7`: `ops/ci_duong_nhanh_test.py` là `d751f36c61216426ba343baaf21da5db761273a4`, `ops/ci_duong_nhanh.py` là `c3e7944c742825350f338f79325ef394dbf07bc5`.
- Tệp của `write_set` đang do lease `wp1967-nen-r2-g1-antigravity` giữ, hạn `2026-12-29T02:32:55Z`. Chỉ xin lease khi `ops/lease_publish.py ai-dang-giu` ra `NGƯỜI_GIỮ 0` cho tệp ấy. wp1967-nen sẽ đổi tệp, nên đặc tả ghim **nội dung bản vá**, không ghim blob của tệp test.
- **B hợp lệ** khi đủ hai điều: `git rev-parse <B>:ops/ci_duong_nhanh.py` ra đúng blob ở trên; và bản vá ghim đặt được lên B bằng `git apply --3way`, rc 0, `git ls-files -u` rỗng, ra đúng băm dòng đổi. Sai một điều thì phát hành revision mới, không gỡ xung đột bằng tay.
- **Định danh:** packet độc lập, không thuộc Mission nào, nên `mission_issue` là `null`. ID theo tiền lệ `wp2030-la` (cùng Issue, đã đi hết lease, `kiem-merge`, `kiem-dong-wp`). Packet không đi đường `_1174_human_evidence`; `human_audited` ghi bằng lời duyệt của chủ kho neo SHA.
- **r3 thay r2** (`ab009d197c7b641527d9f0f0ee0303f6ceb9d1bb8069dcf684a2f863de010346`, commit `983a39acac3297867d2406a326a1489a0ba5f096`; Codex lượt 2 `changes_requested`, 1 P2 lớp `do-phu-mau`). Ca kiểm lấy mẫu tên thư mục và nơi gọi nên mẫu nào cũng còn chỗ hở; cách làm được xét lại: https://github.com/ducthangho/tra-luat/issues/2030#issuecomment-8144277915. Khác r2:
  - hàm quyết định không còn nhận nơi gọi, nên bốn nơi gọi dùng chung một luật; `boc_os()` không nhận tham số;
  - `t2030a` quét hết miền đầu vào qua chính bốn lời gọi của `os`, thay cho lưới hai tên thư mục và một nơi gọi;
  - `t2030b` tiêm lỗi đơn vào từng lời gọi đủ dài của chốt, mỗi lời gọi một lượt chạy riêng.
- r2 thay r1 (`e24ff92ee5c75362620f6f8f50ac2458f67d53f0b127ef9757a181fd5280023c`, commit `b8c93693fefa69a7bd3391fe0d19978790b52a6e`; Codex lượt 1, 3 P2; xét lại cách làm: https://github.com/ducthangho/tra-luat/issues/2030#issuecomment-8143860946): chỉ lần mở `scandir` được gọi lại; bỏ tiêu chí chạy tải mount khỏi nghiệm thu. Verdict hai lượt ở `ops/specs/wp2030-eloop/review/`.
- **Packet kế nhiệm của `wp2030-do-lai`** theo `ADR-0069` Q3 mục 2. Packet ấy đã dừng sau ba revision, ba lượt Codex `changes_requested`; đặc tả và verdict ở `ops/specs/wp2030-do-lai*`. Sổ: xét lại cách làm https://github.com/ducthangho/tra-luat/issues/2030#issuecomment-8143522223, quyết định tách https://github.com/ducthangho/tra-luat/issues/2030#issuecomment-8143522610.

## Nguyên nhân

Bằng chứng và cách tái hiện: [`issuecomment-8141102038`](https://github.com/ducthangho/tra-luat/issues/2030#issuecomment-8141102038). Tóm tắt:

- Nhân Linux trước 7.4 thử phân giải đường dẫn bằng lượt nhanh trước. Lượt ấy hỏng giữa chừng, chẳng hạn vì có mount hay umount trên máy, thì nhân làm lại mà không đặt lại bộ đếm symlink. Một đường dẫn hợp lệ có 21 đến 40 symlink vì thế có thể bị đếm hai lần, vượt trần 40 và ra `ELOOP` oan.
- `t20zn` phải dựng chuỗi hơn 40 symlink để có một chuỗi quá giới hạn thật, nên các đường 21 đến 40 symlink luôn có mặt. Không né được bằng cách đổi fixture.
- Trong 104 lần chạy ca dưới mount liên tục (tất cả đỏ), dòng thừa có ba dạng: 69 dòng `OSError[ELOOP/40] tai os.walk`, 60 dòng `OSError[ELOOP/40] tai os.stat`, và 69 dòng `OSError[khong_ro/None] tai DirEntry.is_dir (la)`. Dạng thứ ba là lỗi ở `DirEntry.is_dir` mà `os.walk` nuốt mất errno (giới hạn đã khai ở wp2030-la); 54 trong 104 lần có dạng này. Lên tới kết quả của chốt thì không còn phân biệt được nó với lỗi đọc thật, nên phải bắt ở chỗ lỗi phát sinh. Mọi dòng thừa có đường dẫn từ 21 đến 40 mắt.
- Lần đỏ gốc ở lượt `52035161783` không ghi errno. Nó khớp cơ chế này về lớp ngoại lệ, số symlink và bản nhân, không phải bằng chứng trực tiếp.

## muc_tieu

Mọi mục nằm trong `ops/ci_duong_nhanh_test.py`.

1. Hàm `goi_lai_khi_eloop_oan(duong, ham)`: gọi `ham()`; nó ném ELOOP mà `duong` kết thúc bằng ít nhất 21 mắt `/l` thì gọi lại, tổng cộng tối đa năm lần gọi. errno khác, đường khác, hay ELOOP ở cả năm lần thì ném nguyên đối tượng ngoại lệ. Không nghỉ.
2. Vỏ bọc `boc_os()`: trong khối `with`, `os.stat`, `os.lstat`, lần mở `os.scandir` và `DirEntry.is_dir` đi qua `goi_lai_khi_eloop_oan`. Đọc từng mục và đóng thư mục đi thẳng tới hệ điều hành. Chỉ dành cho chốt chạy trên fixture; mục quét là vỏ bọc, không phải `os.DirEntry`.
3. `t20zn` chạy chốt trong `boc_os()`, đúng một lần cho mỗi nhánh. Fixture, hai nhánh `xuoi` và `nguoc`, `chep_nhu_t82` và điều kiện "đúng một dòng TREO từ đầu chuỗi" giữ nguyên.
4. Ba ca mới `t2030a`, `t2030b`, `t2030c` và 31 đột biến `eloop_*`.

Bảo đảm gì và không bảo đảm gì:

- Lỗi khác ELOOP, và mọi lỗi lúc đọc tiếp hay đóng một thư mục đã mở, không bao giờ được gọi lại, nên tới chốt như trước.
- Chốt chỉ chạy một lần mỗi nhánh, nên một kết quả sai của chốt không bị thay bằng kết quả sau.
- ELOOP lặp lại đủ năm lần thì ngoại lệ tới nguyên nơi gọi. Sau đó `t20zn` đạt hay đỏ là do điều kiện cũ của ca. ELOOP thật ở mắt 41 là một phần của kết quả đạt bình thường: chính nó sinh ra dòng TREO.
- Giới hạn có sẵn, giữ nguyên: điều kiện cũ nhận dòng TREO từ đầu chuỗi ở bất kỳ số mắt nào, vì giới hạn phân giải khác nhau theo hệ điều hành. Nếu `is_dir` và `stat` cùng ELOOP suốt ở một mắt sớm hơn thì trước và sau bản vá ca đều đạt. Bản vá không làm điều kiện này rộng hay hẹp đi; siết nó là việc ngoài yêu cầu.

Chốt `kiem_symlink_treo_ca_cay` không đổi: cổng thật gặp ELOOP oan vẫn đỏ như trước.

## Bản vá ghim

Bản vá là `ops/specs/wp2030-eloop/ban-va.patch` ở cùng commit với đặc tả, SHA-256 `535fe5620ad66796c6cd059320901012ce55b54f837af2060c9f442e4e25cd72`. Executor đặt đúng bản vá ấy lên B, không sửa thêm gì.

- **Đồng nhất cây (điều kiện chính):** dựng cây kỳ vọng trong index tạm từ B rồi so với cây của T; hai OID phải bằng nhau.

  ```bash
  git worktree add --detach <tạm> <B> && git -C <tạm> apply --3way --index <ban-va.patch> && git -C <tạm> write-tree && git rev-parse '<T>^{tree}'
  ```

- **Băm dòng đổi (đối chiếu qua các nền):**

  ```bash
  git diff --no-ext-diff --no-color -U0 <B> <T> -- ops/ci_duong_nhanh_test.py | sed '1,/^+++ /d' | grep -E '^[+-]' | sha256sum
  ```

  phải ra `17a99600dd16f74bda824745d077dedb7aa1a1bb04bd8d3739d820b2c6844661`.

Đã đo bằng đúng `git apply --3way`: rc 0 trên mốc và trên mốc có đặt sẵn bản thử của wp1967-nen (`effaa1a5977b129f1f0cbee458026e3a634e77f3:ops/specs/wp1967-nen/ban-thu.patch`, SHA-256 `69fa980011a7ce33244f97a8e5527632ce9170e3c91f56c962e83e51cbf0a9e6`, nhánh `ops/wp1967-nen-r2-spec`), hai nền ra cùng băm dòng đổi.

## ngoai_pham_vi

- `ops/ci_duong_nhanh.py`: chốt không thử lại và không đổi cách in lỗi. Cây của kho không có chuỗi quá 20 symlink nên chốt chưa gặp lỗi này ngoài ca test.
- Lỗi của nhân: không vá, không đòi bản nhân.
- `chep_nhu_t82` không được bọc: ca chỉ đòi nó vấp, và ELOOP oan cũng là vấp.
- Năm lần gọi liên tiếp đều dính ELOOP oan ở một nơi gọi: ca vẫn có thể đỏ. Không thấy ở phép đo nào, kể cả dưới mount liên tục.
- Dấu vết của các lần gọi lại: bộ chạy bỏ đầu ra của ca đạt, nên không tới được log CI.
- Các ca symlink khác: đo dưới cùng điều kiện, `t20zi` đến `t20zm`, `t20zo`, `t144`, `t145` mỗi ca 6 lần, 0 đỏ.

## nghiem_thu

Đo trên T, Linux, trừ chỗ ghi khác.

- **A1 · ca mới.** Mỗi ca dưới đây rc 0 khi chạy bằng `python3 -B ops/ci_duong_nhanh_test.py --mot-ca <ca>`:
  - `t2030a_boc_os_goi_lai_dung_tren_ca_mien`: gọi qua chính `os.stat`, `os.lstat`, `os.scandir` và `DirEntry.is_dir` trong một khối `boc_os()`, lời gọi thật là đồ giả ném chuỗi lỗi cho trước. Hai lưới, mỗi lưới nhân với bốn nơi gọi: (1) 65 tên thư mục `d00` đến `d64` (mọi tên fixture của `t20zn` sinh ra, cả Windows) × số mắt từ 0 đến 41 × mười ba chuỗi lỗi (0 đến 6 lần ELOOP; 0 đến 4 lần ELOOP rồi EIO; một lỗi không có errno), cộng bốn đường không kết thúc bằng chuỗi `/l`; (2) mọi errno khác ELOOP mà `errno.errorcode` của máy có, đứng sau 0 đến 4 lần ELOOP, × số mắt từ 0 đến 41 ở `d02`. Mỗi ô so số lần gọi, đường mà lời gọi thật nhận, và giá trị trả về hay ngoại lệ phải là chính đối tượng mong đợi.
  - `t2030b_boc_os_khong_doi_loi_goi_cua_chot`: chốt thật trên một chuỗi 41 thư mục **thật** tên `l` và một chuỗi 29 thư mục thật có symlink treo ở cuối. Không đường nào đi qua symlink đã phân giải nên nhân không thể ra ELOOP oan, ca không chập chờn. Nhật ký mọi lời gọi thật (nơi gọi, đường, thứ tự, đọc từng mục, đóng) khi có và không có vỏ bọc phải bằng nhau. Rồi với từng cặp (nơi gọi, đường từ 21 mắt trở lên) trong nhật ký ấy, trừ `close`, chạy riêng một lượt có một lỗi ELOOP và một lượt có một lỗi EIO ở đúng lời gọi đó: ELOOP ở `stat`, `lstat`, `scandir`, `is_dir` cho kết quả như không lỗi; mọi ô khác cho cả kết quả lẫn nhật ký như không bọc.
  - `t2030c_t20zn_goi_chot_mot_lan_va_giu_dieu_kien`: `t20zn` với chốt giả, một ô mọi nhánh đúng và tám kết quả sai ở từng nhánh (rỗng, chỉ dòng lỗi, sai đầu chuỗi, sai đuôi đường, sai loại, thêm dòng lỗi trước hay sau, hai dòng TREO). Mỗi nhánh gọi chốt đúng một lần, trong khối `boc_os()`, và đỏ đúng ở nhánh sai.
- **A2 · đột biến.** Mỗi đột biến trên chính tệp test bị đúng ca đích giết đúng lý do:

  | # | tên | đột biến | ca đích |
  |---|---|---|---|
  | E1 | `eloop_mot_lan_goi` | không gọi lại | `t2030a` |
  | E2 | `eloop_bon_lan_goi` | trần 4 thay cho 5 | `t2030a` |
  | E3 | `eloop_sau_lan_goi` | trần 6 thay cho 5 | `t2030a` |
  | E4 | `eloop_moi_errno` | gọi lại với mọi errno | `t2030a` |
  | E5 | `eloop_loi_khac_o_lan_ba` | không xét errno ở lần thứ ba | `t2030a` |
  | E6 | `eloop_loi_khac_o_mat_sau` | không xét errno khi sâu hơn 21 mắt | `t2030a` |
  | E7 | `eloop_nhan_ca_eacces` | gọi lại cả với EACCES | `t2030a` |
  | E8 | `eloop_khong_xet_duong` | gọi lại với mọi đường dẫn | `t2030a` |
  | E9 | `eloop_nguong_20` | ngưỡng 20 mắt | `t2030a` |
  | E10 | `eloop_nguong_22` | ngưỡng 22 mắt | `t2030a` |
  | E11 | `eloop_chan_tren_40` | chỉ nhận tới 40 mắt | `t2030a` |
  | E12 | `eloop_hai_lan_o_mat_39` | chỉ gọi lại một lần ở 39 mắt | `t2030a` |
  | E13 | `eloop_chi_hai_thu_muc` | chỉ gọi lại dưới `d02` và `d39` | `t2030a` |
  | E14 | `eloop_khop_giua_duong` | đếm cả chuỗi `/l` không nằm ở cuối đường dẫn | `t2030a` |
  | E15 | `eloop_nuot_khi_het_lan` | hết lần thì nuốt ELOOP | `t2030a` |
  | E16 | `eloop_doi_ngoai_le` | ném ngoại lệ mới cùng errno | `t2030a` |
  | E17 | `eloop_bo_stat` | không bọc `os.stat` | `t2030a` |
  | E18 | `eloop_bo_lstat` | không bọc `os.lstat` | `t2030a` |
  | E19 | `eloop_lstat_sai_duong` | `os.lstat` thật nhận đường khác | `t2030a` |
  | E20 | `eloop_bo_scandir` | không bọc `os.scandir` | `t2030a` |
  | E21 | `eloop_boc_scandir_hai_lan` | riêng `os.scandir` bọc hai lớp, tới 25 lần gọi | `t2030a` |
  | E22 | `eloop_bo_is_dir` | không bọc `DirEntry.is_dir` | `t2030a` |
  | E23 | `eloop_is_dir_duong_cha` | `is_dir` xét đường của thư mục cha | `t2030a` |
  | E24 | `eloop_khong_dong` | không đóng thư mục khi hết khối `with` | `t2030b` |
  | E25 | `eloop_goi_lai_khi_doc` | gọi lại cả lúc đọc mục | `t2030b` |
  | E26 | `eloop_t20zn_khong_boc` | `t20zn` không dùng vỏ bọc | `t2030c` |
  | E27 | `eloop_t20zn_boc_mot_nhanh` | `t20zn` không bọc nhánh `nguoc` | `t2030c` |
  | E28 | `eloop_t20zn_goi_chot_hai_lan` | `t20zn` gọi chốt thêm một lần | `t2030c` |
  | E29 | `eloop_t20zn_loc_dong` | `t20zn` bỏ mọi dòng không phải TREO | `t2030c` |
  | E30 | `eloop_t20zn_nhan_nhieu_treo` | `t20zn` nhận nhiều dòng TREO | `t2030c` |
  | E31 | `eloop_t20zn_bo_nhanh_nguoc` | `t20zn` không xét kết quả nhánh `nguoc` | `t2030c` |

- **A3 · hành vi cũ giữ nguyên.** Chạy trọn `ops/ci_duong_nhanh_test.py` ở T: rc 0, `TONG: DAT`, không ở chế độ chỉ chạy ca, mọi ca đạt, mọi đột biến bị giết; so với B thêm đúng 3 ca và 31 đột biến (mốc lúc soạn: 147 ca, 680 đột biến). Nếu wp1967-nen đã land thì B có số khác; vẫn đòi đúng phần thêm này. Không ca hay đột biến nào của B bị xoá, đổi tên hay đổi kỳ vọng.
- **A4 · phạm vi và cổng.** Cây của T đồng nhất và băm dòng đổi đúng theo mục *Bản vá ghim*; `git diff --name-only B T` ra đúng một tệp; `git diff --check B T` rc 0; `python3 -m ruff check --select F ops/ci_duong_nhanh_test.py` không thêm cảnh báo so với B; `python .claude/dev/packet_loop.py doctrine-scan --root .` rc 0 và in `sạch` kèm số tệp lớn hơn 0; `python scripts/tl.py --selftest` đạt N/N. CI của PR xanh trên đúng T. Windows và `full_mutant_audit` là `required`; bước nào chủ kho miễn thì phải có lời miễn neo đúng SHA và ghi là miễn, không ghi là đạt.

## Kích thước và bản thử

Bản thử là chính bản vá ghim đặt trên mốc; đo 28-12-2026, Linux, Python 3.13, nhân `6.18.44-fc-v5796`:

- `git diff --numstat`: +225/-1, một tệp, dưới trần của ADR-0053. `git diff --check` rc 0, `ruff --select F` sạch.
- 31/31 đột biến `eloop_*` bị giết đúng ca. Bộ kiểm kê: 150 ca, 711 đột biến.
- 150/150 ca đạt, mỗi ca một tiến trình riêng bằng `--mot-ca`.
- Ba ca mới rc 0 trên Python 3.11, 3.12 và 3.13.
- Dưới mount/umount liên tục (`ops/specs/wp2030-eloop/do_mount.sh`, nhật ký ở `ops/specs/wp2030-eloop/do/`): bản mốc đỏ 10/10 lượt, trong đó 6 lượt có dòng ghi thẳng `ELOOP/40` và 4 lượt chỉ có dòng `is_dir` đã mất errno; bản thử đạt 30/30 lượt. Lượt ít mount nhất có 191 và 315 lần. Đây là bằng chứng của người soạn, không phải tiêu chí: T có cùng nội dung bản vá theo A4, và A1 kiểm hành vi ấy một cách xác định.
- Đặt trên bản thử của wp1967-nen: ba ca `t2030*` và `t1967_nen_chay_mot_lan_va_van_chan_giet` rc 0.

## luat_dung và pham_vi_e

- Điểm dừng có sẵn: PROTOCOL §3.2.1, §4, §8, §12; ADR-0053; ADR-0055; ADR-0060 M1 đến M12; ADR-0068; ADR-0069.
- E2: duyệt băm, cấp lease, `human_audited`, duyệt merge neo SHA theo ADR-0060 M7, lời miễn mốc cổng nếu có, và quyết định đóng #2030 sau khi packet land (điều kiện đóng của Issue đòi errno từ một lần đỏ thật hoặc quyết định của chủ kho).
- `pham_vi_e`: không chạm E4. Coi là chạm **E5**, vì tệp test là một phần của check bắt buộc `gate-ops` và packet làm một ca bớt đỏ khi nhân trả ELOOP oan. Packet không thuộc Mission nào, nên chờ chủ kho duyệt băm.

## hinh_dang_ke_thua

Bài học chép từ wp2030-la: ghim blob của tệp mà packet khác đang giữ làm đặc tả phải ra revision mới hai lần (r3, r4), nên ở đây ghim nội dung bản vá.

Kế thừa từ `wp2030-do-lai` theo `ADR-0069` Q3. Lớp đã có từ hai lần trở lên được tính là đúng hai lần; mỗi lần xuất hiện ở packet này cần một mục sổ mới:

| lớp | tính khi kế thừa | sau lượt 1 | sau lượt 2 | cách làm ở r3 |
|---|---:|---:|---:|---|
| `do-phu-mau` | 2 | 3 | 4 | quét hết miền qua bốn lời gọi của `os`; tiêm lỗi đơn vào từng lời gọi của chốt |
| `chung-cu-tai-hien` | 2 | 3 | 3 | đã đóng ở lượt 2; giữ nguyên |
| `giao-dien-bo-bao` | 2 | 3 | 3 | đã đóng ở lượt 2; giữ nguyên thứ tự lời gọi |
| `bat-bien-treo` | 2 | 2 | 2 | đã đóng; giữ nguyên lời khai phạm vi bảo đảm |

Năm lớp xuất hiện một lần ở packet cũ đều đã đóng: `ghep-ban-va`, `mat-errno`, `dem-lan-do`, `dong-nhat-cay`, `dinh-danh-packet`.

## chua_do_duoc

- Trên Windows: chưa chạy bản thử. Đường dẫn ở đó dùng dấu `\` nên không khớp mẫu và không lời gọi nào được gọi lại; `t2030a` dùng đường dẫn dựng sẵn, `t2030b` khai sẵn rằng không gọi lại khi dấu phân cách không phải `/`.
- Trọn 711 đột biến trên bản thử; đo trên T theo A3.
- Tiến trình nào đã mount hay umount trên máy CI ở lần đỏ gốc, và bản nhân 7.0 của Ubuntu có tự vá lỗi hay không.
- Mọi tiêu chí trên T; CI, connector, `human_audited`.

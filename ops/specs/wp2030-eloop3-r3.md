tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# wp2030-eloop3 r3 — Ca t20zn gọi lại có giới hạn đúng lời gọi hệ thống bị ELOOP oan của nhân Linux

```yaml
schema_version: 1
packet_id: wp2030-eloop3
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
- Mốc lúc soạn, đo 28-12-2026: đầu `master` là `0880408e1f24dc91027d0df2446ce6c5e166eb26`, đã có mã của wp1967-nen (PR #2094). Ở đó `ops/ci_duong_nhanh_test.py` là `f6cdcdd0d30ecb6c1db6e440f4ef3995088cc265`, `ops/ci_duong_nhanh.py` là `c3e7944c742825350f338f79325ef394dbf07bc5`.
- wp1967-nen đã land nhưng lease `wp1967-nen-r2-g1-antigravity` vẫn giữ tệp của `write_set`, hạn `2026-12-29T02:32:55Z`. Chỉ xin lease khi `ops/lease_publish.py ai-dang-giu` ra `NGƯỜI_GIỮ 0` cho tệp ấy. Đặc tả ghim **nội dung bản vá**, không ghim blob của tệp test, để master đi tiếp không làm hỏng đặc tả.
- **B hợp lệ** khi đủ hai điều: `git rev-parse <B>:ops/ci_duong_nhanh.py` ra đúng blob ở trên; và bản vá ghim đặt được lên B bằng `git apply --3way`, rc 0, `git ls-files -u` rỗng, ra đúng băm dòng đổi. Sai một điều thì phát hành revision mới, không gỡ xung đột bằng tay.
- **Định danh:** packet độc lập, không thuộc Mission nào, nên `mission_issue` là `null`. ID theo tiền lệ `wp2030-la` (cùng Issue, đã đi hết lease, `kiem-merge`, `kiem-dong-wp`). Packet không đi đường `_1174_human_evidence`; `human_audited` ghi bằng lời duyệt của chủ kho neo SHA.
- **r3 thay r2** (`d2723f0f59a7abf3e6933d3a7584107c197bc997c60f5e901c47dff47ad34d6f`, commit `764bee5daef3bed072e1fc507bd033507b917de2`; Codex lượt 2 `changes_requested`, 1 P2 lớp `do-phu-mau`). Xét lại cách làm: https://github.com/ducthangho/tra-luat/issues/2030#issuecomment-8147989319. Khác r2, chỉ ở `t2030c`:
  - đồ giả ghi nhật ký **trước** rồi mới quan sát; quan sát hỏng thì ghi thành dữ liệu, không ném vào `t20zn`. Ở r2, chụp cây hỏng thì `t20zn` bắt lỗi ấy là giấu được cả lần gọi;
  - đồ giả nhận mọi đối số và ghi cả đối số lạ, cả lời gọi hàm khác của module;
  - thêm ô chốt hay phép kiểm fixture ném ELOOP, EIO, `RuntimeError`, và so mọi trường của ngoại lệ đi ra; năm đột biến mới.
- r2 thay r1 (`b2cdff3d8db7960ce26f6a2b4fcf1d4dd07e31f01fc775632dffbf03bc450f46`, commit `3657a38705956d76f1d7c1b709c59ff436ff2606`; Codex lượt 1 `changes_requested`, 2 P2 lớp `do-phu-mau`; verdict ở `ops/specs/wp2030-eloop3/review/`). Xét lại cách làm: https://github.com/ducthangho/tra-luat/issues/2030#issuecomment-8147629223. Khác r1:
  - ảnh chụp cây ghi riêng loại của từng mục (lấy từ `lstat`), đích symlink nguyên văn, và cả thư mục gốc; không đọc được thư mục nào thì ca hỏng chứ không bỏ qua. Trước đó thư mục và symlink có đích `thu muc` cùng một giá trị;
  - A1 nói đúng phạm vi lấy dòng lỗi thật của `t2030c`; ba đột biến mới.
- **Packet kế nhiệm của `wp2030-eloop2`** theo `ADR-0069` Q4 mục 3, mục 4 và Q3 mục 2: lớp `do-phu-mau` xuất hiện lần thứ năm sau kế thừa ở Codex lượt 3. Chủ kho chọn trong phiên: "Tách packet, giữ t2030c". Sổ tách: https://github.com/ducthangho/tra-luat/issues/2030#issuecomment-8146654739. Đặc tả và verdict các packet trước ở `ops/specs/wp2030-eloop2*`, `ops/specs/wp2030-eloop*`, `ops/specs/wp2030-do-lai*`.
- **Khác `wp2030-eloop2` r3, tính cả r2 và r3** (`d10d5808d63b507ee8a6b4cc0ec2ec493e4ca36a39397216d49a1369345cee5c`, commit `8eeb6b585a2f7890249498a0da553843e4b42a20`): chỉ `t2030c` và mười hai đột biến mới của nó. Đoạn vá (`goi_lai_khi_eloop_oan`, `_Muc`, `_LuotQuet`, `boc_os`, chỗ dùng trong `t20zn`), `t2030a` và `t2030b` y từng byte.
- **Đổi cách làm ở `t2030c`.** Các lần hở trước cùng một gốc: ca kiểm tự gán nhãn cho thứ nó chưa nhìn (đếm số lần gọi rồi gọi đó là nhánh, đọc thông điệp rồi gọi đó là đạt). Nay mọi thứ `t20zn` làm vào một nhật ký theo thứ tự, lần kiểm fixture và lần gọi chốt kèm ảnh chụp cây thật nhận được; nhật ký so bằng tuyệt đối với nhật ký viết sẵn.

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
4. Ba ca mới `t2030a`, `t2030b`, `t2030c` và 54 đột biến `eloop_*`.

Bảo đảm gì và không bảo đảm gì:

- Lỗi khác ELOOP, và mọi lỗi lúc đọc tiếp hay đóng một thư mục đã mở, không bao giờ được gọi lại, nên tới chốt như trước.
- Chốt chỉ chạy một lần mỗi nhánh, nên một kết quả sai của chốt không bị thay bằng kết quả sau.
- ELOOP lặp lại đủ năm lần thì ngoại lệ tới nguyên nơi gọi. Sau đó `t20zn` đạt hay đỏ là do điều kiện cũ của ca. ELOOP thật ở mắt 41 là một phần của kết quả đạt bình thường: chính nó sinh ra dòng TREO.
- Giới hạn có sẵn, giữ nguyên: điều kiện cũ nhận dòng TREO từ đầu chuỗi ở bất kỳ số mắt nào, vì giới hạn phân giải khác nhau theo hệ điều hành. Nếu `is_dir` và `stat` cùng ELOOP suốt ở một mắt sớm hơn thì trước và sau bản vá ca đều đạt. Bản vá không làm điều kiện này rộng hay hẹp đi; siết nó là việc ngoài yêu cầu.

Chốt `kiem_symlink_treo_ca_cay` không đổi: cổng thật gặp ELOOP oan vẫn đỏ như trước.

## Ca kiểm so những gì

Hai thứ khác nhau, đừng gộp. **Mã đúng nội dung** do A4 khoá: cây của T phải bằng cây dựng từ bản vá ghim. **Ca kiểm** để lần sửa sau không làm hỏng hành vi; ca kiểm chỉ hứa đúng các phép so dưới đây, không hứa bắt mọi thay đổi nghĩ ra được.

1. `t2030a`, từng ô của hai lưới ở A1: số lần gọi thật; đường mà lời gọi thật nhận; trả về hay ném; chính đối tượng trả về hay ném; kiểu, `args`, `errno`, `strerror`, `filename`, `filename2` của ngoại lệ.
2. `t2030b`, không lỗi và với một chỗ lỗi ở từng lời gọi thật của chốt: các dòng chốt trả về hoặc ngoại lệ thoát ra (cùng các trường như trên), và nhật ký lời gọi theo thứ tự.
3. `t2030c`, từng ô ở A1: `t20zn` đạt, đỏ, hay để lọt chính ngoại lệ của chốt hay của phép kiểm fixture với mọi trường còn nguyên; và toàn bộ nhật ký theo thứ tự: nạp module, kiểm fixture kèm cây, vào `boc_os()`, gọi chốt kèm cây, ra khỏi `boc_os()`, và mọi hàm khác được gọi trên module ấy. Lần gọi nào cũng vào nhật ký trước khi có gì có thể hỏng, kể cả gọi với đối số lạ hay đường không đọc được. *Cây* là mọi mục từ thư mục gốc trở xuống với loại của nó, thêm nội dung nếu là tệp thường và đích nguyên văn nếu là symlink (chỉ đổi dấu phân cách của máy thành `/`), so với hai cây viết sẵn cho chuỗi xuôi và chuỗi ngược.

Ngoài phạm vi: thay đổi của `t20zn` chỉ lộ ra với một kết quả chốt hay kết quả kiểm fixture không nằm trong các ô của `t2030c`, hoặc không đụng tới thứ nào trong nhật ký ấy (chẳng hạn tự nạp chốt bằng đường khác `nap_module`); hai chỗ lỗi trở lên trong cùng một lượt chốt; đường trên 41 mắt (Linux không sinh ra); ngoại lệ không phải `OSError` từ hệ điều hành.

## Bản vá ghim

Bản vá là `ops/specs/wp2030-eloop3/ban-va.patch` ở cùng commit với đặc tả, SHA-256 `3121ae9a867b73a7010cbe549705da7c16ef81bdbed0f460af3d56050267f2aa`. Executor đặt đúng bản vá ấy lên B, không sửa thêm gì.

- **Đồng nhất cây (điều kiện chính):** dựng cây kỳ vọng trong index tạm từ B rồi so với cây của T; hai OID phải bằng nhau.

  ```bash
  git worktree add --detach <tạm> <B> && git -C <tạm> apply --3way --index <ban-va.patch> && git -C <tạm> write-tree && git rev-parse '<T>^{tree}'
  ```

- **Băm dòng đổi (đối chiếu qua các nền):**

  ```bash
  git diff --no-ext-diff --no-color -U0 <B> <T> -- ops/ci_duong_nhanh_test.py | sed '1,/^+++ /d' | grep -E '^[+-]' | sha256sum
  ```

  phải ra `2f2e26e2164391528580d4f22239d90338435ecf0db52587c9b7a16cdaed8be2`.

Đã đo bằng đúng `git apply --3way`: rc 0 trên mốc và trên `2856e874792548aa388e255fc1ac7dc3dfac2d86` (trước khi wp1967-nen land); hai nền ra cùng băm dòng đổi.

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
  - `t2030a_boc_os_goi_lai_dung_tren_ca_luoi`: gọi qua chính `os.stat`, `os.lstat`, `os.scandir`, `DirEntry.is_dir`, việc đọc mục và việc đóng trong một khối `boc_os()`; lời gọi thật là đồ giả ném chuỗi lỗi cho trước. Chín nơi: bốn nơi được gọi lại; đọc mục thứ nhất, thứ hai, thứ ba; đóng; đóng khi trong khối `with` có ngoại lệ khác. Hai lưới, mỗi lưới nhân với chín nơi và với lỗi có hay không có `filename`: (1) 65 tên thư mục `d00` đến `d64` (mọi tên fixture của `t20zn` sinh ra, cả Windows) × số mắt từ 0 đến 41 × mười ba chuỗi lỗi (0 đến 6 lần ELOOP; 0 đến 4 lần ELOOP rồi EIO; một lỗi không có errno), cộng bốn đường không kết thúc bằng chuỗi `/l`; (2) mọi errno khác ELOOP mà `errno.errorcode` của máy có, đứng sau 0 đến 4 lần ELOOP, × số mắt từ 0 đến 41 ở `d02`. Mỗi ô so số lần gọi, đường mà lời gọi thật nhận, trả về hay ném, chính đối tượng ấy, và mọi trường dữ liệu của ngoại lệ so với ảnh chụp trước lời gọi.
  - `t2030b_boc_os_khong_doi_loi_goi_cua_chot`: chốt thật trên một chuỗi 41 thư mục **thật** tên `l` và một chuỗi 29 thư mục thật có symlink treo ở cuối. Không đường nào đi qua symlink đã phân giải nên nhân không thể ra ELOOP oan, ca không chập chờn. Nhật ký mọi lời gọi thật (nơi gọi, đường, thứ tự, đọc từng mục kể cả lần hết mục, đóng) khi có và không có vỏ bọc phải bằng nhau. Rồi với **từng vị trí** trong nhật ký ấy, chạy riêng ba lượt có lỗi bắt đầu từ đúng lời gọi đó: ELOOP; EIO; ELOOP rồi EIO ở lời gọi kế tiếp. Ở bốn nơi được gọi lại với đường từ 21 mắt trở lên, lần ELOOP đầu phải biến mất khỏi kết quả và chỉ thêm đúng một dòng vào nhật ký; ở mọi vị trí khác, cả kết quả (hay ngoại lệ thoát ra) lẫn nhật ký phải như không bọc.
  - `t2030c_t20zn_goi_chot_mot_lan_va_giu_dieu_kien`: `t20zn` thật, dựng cây thật, với `nap_module`, `boc_os`, `chep_nhu_t82` và chốt là đồ giả ghi nhật ký; chốt giả chọn kết quả theo cây nó nhận, cây lạ thì trả dòng lạ. Dòng lỗi thật lấy từ chốt thật chạy trên một cây nhỏ (hai thư mục, một tệp, một symlink thư mục): lần lượt từng lời gọi **đi qua `goi_lai_khi_eloop_oan`**, tức `os.stat`, `os.lstat`, lần mở `os.scandir` và `DirEntry.is_dir`, ném ELOOP, rồi ném EIO. Trên Linux đó là 15 trong 28 lời gọi của cây nhỏ; 13 lần đọc mục và đóng thư mục không bị tiêm ở đây, vì `t2030b` đã tiêm vào mọi lần đọc và đóng của chốt trên cây của nó. Giữ mọi dòng khác nhau, và phải có đủ ba nơi `os.walk`, `os.stat`, `DirEntry.is_dir (la)`. Các ô, mỗi ô đổi ở đúng một nhánh:
    - phải đạt: cả hai nhánh đúng; dòng đúng ở 1, 20, 21, 40 và số mắt lớn nhất của chuỗi;
    - phải đỏ: fixture không vượt giới hạn; kết quả rỗng; dòng đúng lặp hai lần; và mỗi dòng sai đứng một mình, sau hay trước dòng đúng. Dòng sai gồm: đầu chuỗi khác (năm tên, trừ tên đúng), tên thêm chữ, không có mắt nào, thừa đuôi, thừa đầu, từng loại dòng khác TREO, từng dòng lỗi thật;
    - chốt, hay phép kiểm fixture, ném `OSError` (EIO, ELOOP) hoặc `RuntimeError`: chính đối tượng ấy đi ra, mọi trường còn nguyên.

    Nhật ký phải bằng nhật ký viết sẵn: nạp module một lần; mỗi nhánh theo thứ tự xuôi rồi ngược kiểm fixture, vào khối, gọi chốt, ra khối, mỗi việc đúng một lần; nhánh sai thì dừng ngay ở đó.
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
  | E25 | `eloop_goi_lai_khi_doc` | gọi lại cả lúc đọc mục | `t2030a` |
  | E26 | `eloop_nuot_loi_doc_sau_muc_dau` | lỗi khi đọc tiếp sau mục đầu thành hết thư mục | `t2030a` |
  | E27 | `eloop_nuot_loi_dong` | nuốt lỗi lúc đóng thư mục | `t2030a` |
  | E28 | `eloop_loi_khac_co_filename` | sau ELOOP, gọi lại cả lỗi khác nếu có `filename` | `t2030a` |
  | E29 | `eloop_is_dir_tra_ve_loi` | `is_dir` trả về ngoại lệ thay vì ném | `t2030a` |
  | E30 | `eloop_dong_mat_filename` | lỗi lúc đóng mất `filename` | `t2030a` |
  | E31 | `eloop_t20zn_chay_lai_khi_loi` | `t20zn` chạy lại chốt khi có dòng ELOOP của `os.walk` | `t2030c` |
  | E32 | `eloop_t20zn_chay_lai_khi_loi_o_thu_muc` | `t20zn` chạy lại chốt khi dòng lỗi của `os.walk` không ở đường `/l` | `t2030c` |
  | E33 | `eloop_t20zn_chay_lai_khi_stat_loi` | như trên, với `os.stat` | `t2030c` |
  | E34 | `eloop_t20zn_do_thong_diep_rong` | `t20zn` thêm điều kiện, đỏ với thông điệp rỗng | `t2030c` |
  | E35 | `eloop_t20zn_goi_chot_ngoai_boc` | `t20zn` gọi chốt sau khi đã ra khỏi `boc_os` | `t2030c` |
  | E36 | `eloop_t20zn_nuot_loi_chot` | `t20zn` bỏ qua nhánh khi chốt ném `OSError` | `t2030c` |
  | E37 | `eloop_t20zn_hai_nhanh_cung_xuoi` | `t20zn` dựng cả hai chuỗi theo chiều xuôi | `t2030c` |
  | E38 | `eloop_t20zn_dung_sai_cay` | như trên, nhưng vẫn đảo tên | `t2030c` |
  | E39 | `eloop_t20zn_nhan_dau_bat_ky` | `t20zn` nhận dòng TREO từ đầu chuỗi khác | `t2030c` |
  | E40 | `eloop_t20zn_bo_kiem_fixture` | `t20zn` không đòi fixture vượt giới hạn | `t2030c` |
  | E41 | `eloop_t20zn_doi_loai_luc_kiem_fixture` | `t20zn` thay thư mục cuối bằng symlink khi kiểm fixture, rồi trả lại | `t2030c` |
  | E42 | `eloop_t20zn_doi_loai_luc_goi_chot` | như trên, khi gọi chốt | `t2030c` |
  | E43 | `eloop_t20zn_doi_dich_tuong_duong` | `t20zn` viết đích symlink kiểu khác, cùng nơi tới | `t2030c` |
  | E44 | `eloop_t20zn_kiem_fixture_them_o_duong_hong` | `t20zn` kiểm fixture thêm một lần ở đường quá 40 mắt, nuốt lỗi | `t2030c` |
  | E45 | `eloop_t20zn_goi_chot_them_o_duong_hong` | như trên, với chốt | `t2030c` |
  | E46 | `eloop_t20zn_goi_chot_them_sai_doi_so` | `t20zn` gọi chốt thêm với đối số lạ, nuốt lỗi | `t2030c` |
  | E47 | `eloop_t20zn_chay_lai_khi_chot_nem_eloop` | `t20zn` chạy lại chốt khi chốt ném ELOOP | `t2030c` |
  | E48 | `eloop_t20zn_nuot_loi_kiem_fixture` | `t20zn` bỏ qua lỗi lúc kiểm fixture | `t2030c` |
  | E49 | `eloop_t20zn_khong_boc` | `t20zn` không dùng vỏ bọc | `t2030c` |
  | E50 | `eloop_t20zn_boc_mot_nhanh` | `t20zn` không bọc nhánh `nguoc` | `t2030c` |
  | E51 | `eloop_t20zn_goi_chot_hai_lan` | `t20zn` gọi chốt thêm một lần | `t2030c` |
  | E52 | `eloop_t20zn_loc_dong` | `t20zn` bỏ mọi dòng không phải TREO | `t2030c` |
  | E53 | `eloop_t20zn_nhan_nhieu_treo` | `t20zn` nhận nhiều dòng TREO | `t2030c` |
  | E54 | `eloop_t20zn_bo_nhanh_nguoc` | `t20zn` không xét kết quả nhánh `nguoc` | `t2030c` |

- **A3 · hành vi cũ giữ nguyên.** Trên T: mọi ca của tệp đạt, mỗi ca một tiến trình bằng `--mot-ca`; mọi đột biến `eloop_*` bị giết; so với B thêm đúng 3 ca và 54 đột biến (mốc lúc soạn: 148 ca, 688 đột biến). Không ca hay đột biến nào của B bị xoá, đổi tên hay đổi kỳ vọng. Trọn bộ đột biến không chạy ở máy: phần ấy thuộc `full_mutant_audit`, chủ kho đã miễn (mục *Lời miễn*).
- **A4 · phạm vi và cổng.** Cây của T đồng nhất và băm dòng đổi đúng theo mục *Bản vá ghim*; `git diff --name-only B T` ra đúng một tệp; `git diff --check B T` rc 0; `python3 -m ruff check --select F ops/ci_duong_nhanh_test.py` không thêm cảnh báo so với B; `python .claude/dev/packet_loop.py doctrine-scan --root .` rc 0 và in `sạch` kèm số tệp lớn hơn 0; `python scripts/tl.py --selftest` đạt N/N. CI Ubuntu của PR xanh trên đúng T. Bốn mốc chủ kho đã miễn ghi là miễn, không ghi là đạt.

## Lời miễn

Chủ kho nói trong phiên ngày 28-12-2026: "Miễn cho mọi packet của kế hoạch này: CI Windows, đo trên máy Windows, full mutant audit, CI hậu merge. CI hậu merge vẫn chạy để lưu kết quả, đỏ vẫn phải xử lý. Vòng vá, review và sau merge chỉ chạy test tập trung."

- `windows: required` và `full_mutant_audit: required` ở đầu tệp là kết quả phân loại theo ADR-0060 M3 và M9, giữ nguyên. Lời miễn không đổi phân loại, chỉ miễn bước đo.
- Lời miễn chỉ có hiệu lực với cổng khi có dòng `mien_cong:` neo đúng SHA (ADR-0060, *Quyền miễn của chủ kho*). Lúc này chưa có T, nên phiên điều phối ghi hộ dòng ấy lên PR khi có SHA cuối, dẫn lời trên.
- CI hậu merge vẫn chạy và lưu kết quả; đỏ thì xử lý.

## Kích thước và bản thử

Bản thử là chính bản vá ghim đặt trên mốc; đo 28-12-2026, Linux, Python 3.13, nhân `6.18.44-fc-v5796`:

- `git diff --numstat`: +362/-1, một tệp, dưới trần của ADR-0053. `git diff --check` rc 0, `ruff --select F` sạch.
- 54/54 đột biến `eloop_*` bị giết đúng ca. Bộ kiểm kê: 151 ca, 742 đột biến.
- 151/151 ca đạt, mỗi ca một tiến trình riêng bằng `--mot-ca`.
- Ba ca mới rc 0 trên Python 3.11, 3.12 và 3.13.
- 98 đột biến thử thêm ngoài danh sách, gồm mọi kiểu Codex nêu ở các lượt trước, đều bị giết; đột biến thứ 99 (đọc thêm một lần khi thư mục đã hết mục) tương đương, vì iterator đã hết không gọi hệ điều hành nữa.
- Dưới mount/umount liên tục (`ops/specs/wp2030-eloop/do_mount.sh`, nhật ký ở `ops/specs/wp2030-eloop3/do/`): bản mốc đỏ 10/10 lượt (8 lượt có dòng ghi thẳng `ELOOP/40`, 2 lượt chỉ có dòng `is_dir` đã mất errno, ít nhất 181 lần mount mỗi lượt); bản thử đạt 30/30 lượt (ít nhất 345 lần mount mỗi lượt). Đây là bằng chứng của người soạn, không phải tiêu chí: T có cùng nội dung bản vá theo A4, và A1 kiểm hành vi ấy một cách xác định.

So trước và sau bản vá, cùng máy:

| Chiều đo | Trước | Sau |
|---|---:|---:|
| `t20zn` đỏ dưới mount/umount liên tục | 10/10 lượt | 0/30 lượt |
| Thời gian `t20zn`, trung vị 5 lần | 0,81 giây | 0,82 giây |
| Số lời gọi hệ thống khi chạy `t20zn` (`strace -f -c`) | 65825 | 65844 |
| Số ca trong tệp | 148 | 151 |
| Thời gian ba ca mới, chạy nối tiếp | không có | 12,7 giây |
| Số đột biến | 688 | 742 |
| Số dòng của tệp test | 6567 | 6928 |

## luat_dung và pham_vi_e

- Điểm dừng có sẵn: PROTOCOL §3.2.1, §4, §8, §12; ADR-0053; ADR-0055; ADR-0060 M1 đến M12; ADR-0068; ADR-0069.
- E2: duyệt băm, cấp lease, `human_audited`, duyệt merge neo SHA theo ADR-0060 M7, lời miễn mốc cổng nếu có, và quyết định đóng #2030 sau khi packet land (điều kiện đóng của Issue đòi errno từ một lần đỏ thật hoặc quyết định của chủ kho).
- `pham_vi_e`: không chạm E4. Coi là chạm **E5**, vì tệp test là một phần của check bắt buộc `gate-ops` và packet làm một ca bớt đỏ khi nhân trả ELOOP oan. Packet không thuộc Mission nào, nên chờ chủ kho duyệt băm.

## hinh_dang_ke_thua

Bài học chép từ wp2030-la: ghim blob của tệp mà packet khác đang giữ làm đặc tả phải ra revision mới hai lần (r3, r4), nên ở đây ghim nội dung bản vá.

Kế thừa từ `wp2030-eloop2` theo `ADR-0069` Q3. Lớp đã có từ hai lần trở lên được tính là đúng hai lần; mỗi lần xuất hiện ở packet này cần một mục sổ mới, và lần thứ ba ở đây là dừng cứng:

| lớp | số lần ở packet cũ | tính khi kế thừa | sau lượt 1 | sau lượt 2 | cách làm ở r3 |
|---|---:|---:|---:|---:|---|
| `do-phu-mau` | 5 | 2 | 3 | 4 | ghi trước rồi mới quan sát; lỗi quan sát là dữ liệu, không lọt vào mã đang kiểm |
| `chung-cu-tai-hien` | 2 | 2 | 2 | 2 | đã đóng; số đo mount chỉ là bằng chứng của người soạn |
| `giao-dien-bo-bao` | 2 | 2 | 2 | 2 | đã đóng; đoạn vá không đổi |
| `bat-bien-treo` | 2 | 2 | 2 | 2 | đã đóng; giữ nguyên lời khai phạm vi bảo đảm |

Năm lớp xuất hiện một lần ở `wp2030-do-lai` đều đã đóng: `ghep-ban-va`, `mat-errno`, `dem-lan-do`, `dong-nhat-cay`, `dinh-danh-packet`.

## chua_do_duoc

- Trên Windows: chưa chạy bản thử, và chủ kho đã miễn phép đo này. Đường dẫn ở đó dùng dấu `\` nên không khớp mẫu và không lời gọi nào được gọi lại; `t2030a` dùng đường dẫn dựng sẵn, `t2030b` khai sẵn rằng không gọi lại khi dấu phân cách không phải `/`; `t2030c` đổi `os.sep` trong đích symlink thành `/` trước khi so, và mỗi ô dựng tới hai cây 65 thư mục nên ở đó sẽ chậm hơn 4 giây đo trên Linux.
- Trọn 742 đột biến: chưa chạy trên bản thử, và chủ kho đã miễn.
- Tiến trình nào đã mount hay umount trên máy CI ở lần đỏ gốc, và bản nhân 7.0 của Ubuntu có tự vá lỗi hay không.
- Mọi tiêu chí trên T; CI, connector, `human_audited`.

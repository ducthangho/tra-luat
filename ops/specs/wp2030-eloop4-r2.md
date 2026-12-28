tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# wp2030-eloop4 r2 — Ca t20zn gọi lại có giới hạn đúng lời gọi hệ thống bị ELOOP oan của nhân Linux

```yaml
schema_version: 1
packet_id: wp2030-eloop4
packet_issue: 2030
mission_issue: null
revision: 2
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
- **r2 thay r1** (`96529fcdb41defd01712f8fe28db16c5b51d478f22efe226b64b6f5dd62a76f0`, commit `7b6cdbae72172cd740385bce035075a4d8c08bfd`; Codex lượt 1 `changes_requested`, 2 P2 lớp `do-phu-mau`, cả hai là lời khai rộng hơn phép đo). Xét lại cách làm: https://github.com/ducthangho/tra-luat/issues/2030#issuecomment-8149199036. Khác r1:
  - f13: bảng đối chiếu xếp lại theo đúng hành vi mà đột biến phá, và nêu tên phần không có đột biến;
  - f14: docstring của `_anh_loi`, `t2030a`, `t2030b`, `t2030c` chỉ tả thứ được so. Mã không đổi: hai bản cùng cây cú pháp khi bỏ docstring.
- **Packet kế nhiệm của `wp2030-eloop3`** theo `ADR-0069` Q4 mục 3, mục 4 và Q3 mục 2: lớp `do-phu-mau` xuất hiện lần thứ năm sau kế thừa ở Codex lượt 3. Chủ kho quyết trong phiên: "Tách packet kế nhiệm, giữ t2030c nhưng chỉ hứa bắt danh sách đột biến đã ghim." Sổ tách: https://github.com/ducthangho/tra-luat/issues/2030#issuecomment-8148777734. Đặc tả và verdict các packet trước ở `ops/specs/wp2030-eloop3*`, `ops/specs/wp2030-eloop2*`, `ops/specs/wp2030-eloop*`, `ops/specs/wp2030-do-lai*`.
- **Đổi phạm vi lời hứa.** Các packet trước hứa ca kiểm so mọi thứ `t20zn` làm. Ở đây lời hứa là danh sách đột biến ghim ở A2, theo quyết định trên của chủ kho; xem *Ca kiểm hứa gì*.
- **Khác `wp2030-eloop3` r3** (`34c8efe5368579078cfad15a032ed9e2663d75ff7d3df8e0447da62042758a92`, commit `c5e07300286815be6c84feece3ccbcc67d6a4ab8`): đoạn vá (`goi_lai_khi_eloop_oan`, `_Muc`, `_LuotQuet`, `boc_os`, chỗ dùng trong `t20zn`) y từng byte; `t2030b` chỉ đổi docstring. Bốn finding của lượt 3 đều sửa:
  - f05: phương thức giả nhận `self` chỉ theo vị trí, nên lời gọi có đối số tên `self` cũng vào nhật ký (E49);
  - f10: đồ giả chỉ ghi khi hàm khác của module được gọi, không ghi khi mới đọc tên (E50);
  - f11: ảnh ngoại lệ so bằng `repr`, nên đổi kiểu errno cũng bị thấy (E51); `t2030a` chỉ chụp ảnh của ngoại lệ phải đi ra;
  - f12: mục *Lời miễn* ghi đủ điều kiện tác giả và neo.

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
4. Ba ca mới `t2030a`, `t2030b`, `t2030c` và 57 đột biến `eloop_*`.

Bảo đảm gì và không bảo đảm gì:

- Lỗi khác ELOOP, và mọi lỗi lúc đọc tiếp hay đóng một thư mục đã mở, không bao giờ được gọi lại, nên tới chốt như trước.
- Chốt chỉ chạy một lần mỗi nhánh, nên một kết quả sai của chốt không bị thay bằng kết quả sau.
- ELOOP lặp lại đủ năm lần thì ngoại lệ tới nguyên nơi gọi. Sau đó `t20zn` đạt hay đỏ là do điều kiện cũ của ca. ELOOP thật ở mắt 41 là một phần của kết quả đạt bình thường: chính nó sinh ra dòng TREO.
- Giới hạn có sẵn, giữ nguyên: điều kiện cũ nhận dòng TREO từ đầu chuỗi ở bất kỳ số mắt nào, vì giới hạn phân giải khác nhau theo hệ điều hành. Nếu `is_dir` và `stat` cùng ELOOP suốt ở một mắt sớm hơn thì trước và sau bản vá ca đều đạt. Bản vá không làm điều kiện này rộng hay hẹp đi; siết nó là việc ngoài yêu cầu.

Chốt `kiem_symlink_treo_ca_cay` không đổi: cổng thật gặp ELOOP oan vẫn đỏ như trước.

## Ca kiểm hứa gì

- **Mã đúng nội dung** do A4 khoá: cây của T phải bằng cây dựng từ bản vá ghim.
- **Ca kiểm** để lần sửa sau không làm hỏng hành vi. Lời hứa của chúng đúng bằng bảng A2: mỗi đột biến trong bảng bị đúng ca đích giết. Không hứa bắt thay đổi nào ngoài bảng; phần ấy do review của lần sửa đó lo. Đây là phạm vi chủ kho đã chọn.
- Phần tả từng ca ở A1 là cách ca làm việc, không phải lời hứa thêm.

Hai loại bảo đảm, không trộn nhau:

- **Phần có đột biến ghim**: bảng dưới, xếp theo hành vi mà đột biến phá. Đây là lời hứa của ca kiểm.
- **Phần không có đột biến ghim**: chỉ do A4 bảo đảm trên T, ca kiểm không hứa gì cho lần sửa sau. Gồm: không nghỉ giữa các lần gọi; `chep_nhu_t82` và lời gọi thẳng `os` trong thân `t20zn` giữ nguyên; và hành vi khác không có tên trong bảng. Bốn đột biến đã biết là sống, đều do Codex nêu ở lượt 1: nghỉ 0,001 giây trước lần gọi thứ năm; `t20zn` gọi thêm `os.stat` trên đường không tồn tại rồi bắt lỗi; `t20zn` gọi thêm `boc_os()` mà không vào khối; gắn `add_note` vào ngoại lệ trước khi ném lại.

| Hành vi bị phá | Đột biến |
|---|---|
| Số lần gọi lại: tới bốn, không hơn | E1, E2, E3, E12, E21 |
| Chỉ gọi lại khi errno là ELOOP | E4, E5, E6, E7, E28 |
| Gọi lại khi và chỉ khi đường kết thúc bằng từ 21 mắt `/l` | E8, E9, E10, E11, E13, E14 |
| Hết năm lần thì ném, không nuốt | E15 |
| Ngoại lệ đi ra là đúng đối tượng ấy, được ném chứ không trả về, `errno` và `filename` còn nguyên | E16, E29, E30, E51 |
| Đủ bốn nơi được bọc, với đúng đường | E17, E18, E19, E20, E22, E23 |
| Đọc mục và đóng không gọi lại, không nuốt lỗi; hết khối thì đóng | E24, E25, E26, E27 |
| `t20zn` gọi chốt đúng một lần mỗi nhánh | E31, E32, E33, E45, E46, E47, E49, E54 |
| `t20zn` gọi chốt trong `boc_os()` | E35, E52, E53 |
| `t20zn` không gọi hàm khác của module | E50 |
| `t20zn` kiểm fixture một lần mỗi nhánh, không bỏ qua kết quả hay lỗi | E40, E44, E48 |
| `t20zn` đưa đúng hai cây `xuoi` và `nguoc` | E37, E38, E41, E42, E43 |
| `t20zn` giữ điều kiện đạt và không nuốt lỗi của chốt | E34, E36, E39, E55, E56, E57 |

## Bản vá ghim

Bản vá là `ops/specs/wp2030-eloop4/ban-va.patch` ở cùng commit với đặc tả, SHA-256 `5fe520b80493e2ba8778210047a1c1835b56deb84726c1441273865b7489110e`. Executor đặt đúng bản vá ấy lên B, không sửa thêm gì.

- **Đồng nhất cây (điều kiện chính):** dựng cây kỳ vọng trong index tạm từ B rồi so với cây của T; hai OID phải bằng nhau.

  ```bash
  git worktree add --detach <tạm> <B> && git -C <tạm> apply --3way --index <ban-va.patch> && git -C <tạm> write-tree && git rev-parse '<T>^{tree}'
  ```

- **Băm dòng đổi (đối chiếu qua các nền):**

  ```bash
  git diff --no-ext-diff --no-color -U0 <B> <T> -- ops/ci_duong_nhanh_test.py | sed '1,/^+++ /d' | grep -E '^[+-]' | sha256sum
  ```

  phải ra `f61a2b7b145640f2d981b1fe85e0fad869c7992efae8f804853abdc945b14923`.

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

- **A1 · ca mới.** Mỗi ca dưới đây rc 0 khi chạy bằng `python3 -B ops/ci_duong_nhanh_test.py --mot-ca <ca>`. Phần tả là cách ca làm việc; lời hứa là A2:
  - `t2030a_boc_os_goi_lai_dung_tren_ca_luoi`: gọi qua chính `os.stat`, `os.lstat`, `os.scandir`, `DirEntry.is_dir`, việc đọc mục và việc đóng trong một khối `boc_os()`; lời gọi thật là đồ giả ném chuỗi lỗi cho trước. Chín nơi: bốn nơi được gọi lại; đọc mục thứ nhất, thứ hai, thứ ba; đóng; đóng khi trong khối `with` có ngoại lệ khác. Hai lưới, mỗi lưới nhân với chín nơi và với lỗi có hay không có `filename`: (1) 65 tên thư mục `d00` đến `d64` (mọi tên fixture của `t20zn` sinh ra, cả Windows) × số mắt từ 0 đến 41 × mười ba chuỗi lỗi (0 đến 6 lần ELOOP; 0 đến 4 lần ELOOP rồi EIO; một lỗi không có errno), cộng bốn đường không kết thúc bằng chuỗi `/l`; (2) mọi errno khác ELOOP mà `errno.errorcode` của máy có, đứng sau 0 đến 4 lần ELOOP, × số mắt từ 0 đến 41 ở `d02`. Mỗi ô so số lần gọi, đường mà lời gọi thật nhận, trả về hay ném, chính đối tượng ấy, và kiểu, `args`, `errno`, `strerror`, `filename`, `filename2` của ngoại lệ so bằng `repr` với ảnh chụp trước lời gọi.
  - `t2030b_boc_os_khong_doi_loi_goi_cua_chot`: chốt thật trên một chuỗi 41 thư mục **thật** tên `l` và một chuỗi 29 thư mục thật có symlink treo ở cuối. Không đường nào đi qua symlink đã phân giải nên nhân không thể ra ELOOP oan, ca không chập chờn. Nhật ký lời gọi qua `os.stat`, `os.lstat`, `os.scandir`, `DirEntry.is_dir`, đọc mục (kể cả lần hết mục) và đóng, gồm nơi gọi, đường và thứ tự, khi có và không có vỏ bọc phải bằng nhau. Rồi với **từng vị trí** trong nhật ký ấy, chạy riêng ba lượt có lỗi bắt đầu từ đúng lời gọi đó: ELOOP; EIO; ELOOP rồi EIO ở lời gọi kế tiếp. Ở bốn nơi được gọi lại với đường từ 21 mắt trở lên, lần ELOOP đầu phải biến mất khỏi kết quả và chỉ thêm đúng một dòng vào nhật ký; ở mọi vị trí khác, cả kết quả (hay ngoại lệ thoát ra) lẫn nhật ký phải như không bọc.
  - `t2030c_t20zn_goi_chot_mot_lan_va_giu_dieu_kien`: `t20zn` thật, dựng cây thật, với `nap_module`, `boc_os`, `chep_nhu_t82` và chốt là đồ giả ghi nhật ký; chốt giả chọn kết quả theo cây nó nhận, cây lạ thì trả dòng lạ. Dòng lỗi thật lấy từ chốt thật chạy trên một cây nhỏ (hai thư mục, một tệp, một symlink thư mục): lần lượt từng lời gọi **đi qua `goi_lai_khi_eloop_oan`**, tức `os.stat`, `os.lstat`, lần mở `os.scandir` và `DirEntry.is_dir`, ném ELOOP, rồi ném EIO. Trên Linux đó là 15 trong 28 lời gọi của cây nhỏ; 13 lần đọc mục và đóng thư mục không bị tiêm ở đây, vì `t2030b` đã tiêm vào mọi lần đọc và đóng của chốt trên cây của nó. Giữ mọi dòng khác nhau, và phải có đủ ba nơi `os.walk`, `os.stat`, `DirEntry.is_dir (la)`. Các ô, mỗi ô đổi ở đúng một nhánh:
    - phải đạt: cả hai nhánh đúng; dòng đúng ở 1, 20, 21, 40 và số mắt lớn nhất của chuỗi;
    - phải đỏ: fixture không vượt giới hạn; kết quả rỗng; dòng đúng lặp hai lần; và mỗi dòng sai đứng một mình, sau hay trước dòng đúng. Dòng sai gồm: đầu chuỗi khác (năm tên, trừ tên đúng), tên thêm chữ, không có mắt nào, thừa đuôi, thừa đầu, từng loại dòng khác TREO, từng dòng lỗi thật;
    - chốt, hay phép kiểm fixture, ném `OSError` (EIO, ELOOP) hoặc `RuntimeError`: chính đối tượng ấy đi ra, sáu trường nói trên còn nguyên.

    Nhật ký chỉ ghi việc đi qua đồ giả: nạp module, kiểm fixture, vào khối, gọi hàm của module, ra khối; lời gọi thẳng `os` trong `t20zn` không được ghi. Nhật ký phải bằng nhật ký viết sẵn: nạp module một lần; mỗi nhánh theo thứ tự xuôi rồi ngược kiểm fixture, vào khối, gọi chốt, ra khối, mỗi việc đúng một lần; nhánh sai thì dừng ngay ở đó.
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
  | E49 | `eloop_t20zn_goi_chot_them_doi_so_self` | `t20zn` gọi chốt thêm với đối số tên `self`, nuốt lỗi | `t2030c` |
  | E50 | `eloop_t20zn_goi_ham_khac_cua_module` | `t20zn` gọi thêm hàm khác của module | `t2030c` |
  | E51 | `eloop_doi_kieu_errno` | đổi kiểu errno của ngoại lệ đi ra | `t2030a` |
  | E52 | `eloop_t20zn_khong_boc` | `t20zn` không dùng vỏ bọc | `t2030c` |
  | E53 | `eloop_t20zn_boc_mot_nhanh` | `t20zn` không bọc nhánh `nguoc` | `t2030c` |
  | E54 | `eloop_t20zn_goi_chot_hai_lan` | `t20zn` gọi chốt thêm một lần | `t2030c` |
  | E55 | `eloop_t20zn_loc_dong` | `t20zn` bỏ mọi dòng không phải TREO | `t2030c` |
  | E56 | `eloop_t20zn_nhan_nhieu_treo` | `t20zn` nhận nhiều dòng TREO | `t2030c` |
  | E57 | `eloop_t20zn_bo_nhanh_nguoc` | `t20zn` không xét kết quả nhánh `nguoc` | `t2030c` |

- **A3 · hành vi cũ giữ nguyên.** Trên T: mọi ca của tệp đạt, mỗi ca một tiến trình bằng `--mot-ca`; mọi đột biến `eloop_*` bị giết; so với B thêm đúng 3 ca và 57 đột biến (mốc lúc soạn: 148 ca, 688 đột biến). Không ca hay đột biến nào của B bị xoá, đổi tên hay đổi kỳ vọng. Trọn bộ đột biến không chạy ở máy: phần ấy thuộc `full_mutant_audit`, chủ kho đã miễn (mục *Lời miễn*).
- **A4 · phạm vi và cổng.** Cây của T đồng nhất và băm dòng đổi đúng theo mục *Bản vá ghim*; `git diff --name-only B T` ra đúng một tệp; `git diff --check B T` rc 0; `python3 -m ruff check --select F ops/ci_duong_nhanh_test.py` không thêm cảnh báo so với B; `python .claude/dev/packet_loop.py doctrine-scan --root .` rc 0 và in `sạch` kèm số tệp lớn hơn 0; `python scripts/tl.py --selftest` đạt N/N. CI Ubuntu của PR xanh trên đúng T. Bốn mốc chủ kho đã miễn ghi là miễn, không ghi là đạt.

## Lời miễn

Chủ kho nói trong phiên ngày 28-12-2026: "Miễn cho mọi packet của kế hoạch này: CI Windows, đo trên máy Windows, full mutant audit, CI hậu merge. CI hậu merge vẫn chạy để lưu kết quả, đỏ vẫn phải xử lý. Vòng vá, review và sau merge chỉ chạy test tập trung."

- `windows: required` và `full_mutant_audit: required` ở đầu tệp là kết quả phân loại theo ADR-0060 M3 và M9, giữ nguyên. Lời miễn không đổi phân loại, chỉ miễn bước đo.
- Theo ADR-0060 mục *Quyền miễn của chủ kho*, cổng chỉ nhận dòng `mien_cong: <SHA 40 ký tự> <mã> — <lý do>` trong comment của tài khoản chủ kho, và SHA phải đúng: mốc K của `kiem-merge` neo head H của PR; mốc D của `kiem-dong-wp` neo `merge_commit` của bản ghi M8, một SHA khác H. Bước không có cổng đo thì dùng `mien_buoc:`.
- Lúc này chưa có H, nên lời trên chưa miễn được mốc nào của cổng. Khi có H, và sau này khi có `merge_commit`, phiên điều phối đưa chủ kho đúng dòng cần đăng kèm SHA và mã; chủ kho tự đăng, hoặc nói rõ bước và neo để phiên ghi hộ bằng tài khoản ấy. Chưa có dòng hợp lệ thì mốc vẫn là chưa đạt.
- Lời miễn không gồm CI Ubuntu của PR.
- CI hậu merge vẫn chạy và lưu kết quả; đỏ thì xử lý.

## Kích thước và bản thử

Bản thử là chính bản vá ghim đặt trên mốc; đo 28-12-2026, Linux, Python 3.13, nhân `6.18.44-fc-v5796`:

- `git diff --numstat`: +364/-1, một tệp, dưới trần của ADR-0053. `git diff --check` rc 0, `ruff --select F` sạch.
- 57/57 đột biến `eloop_*` bị giết đúng ca. Bộ kiểm kê: 151 ca, 745 đột biến.
- 151/151 ca đạt, mỗi ca một tiến trình riêng bằng `--mot-ca`.
- Ba ca mới rc 0 trên Python 3.11, 3.12 và 3.13.
- 98 đột biến thử thêm ngoài danh sách đều bị giết; đột biến thứ 99 (đọc thêm một lần khi thư mục đã hết mục) tương đương, vì iterator đã hết không gọi hệ điều hành nữa.
- Dưới mount/umount liên tục (`ops/specs/wp2030-eloop/do_mount.sh`, nhật ký ở `ops/specs/wp2030-eloop4/do/`): bản mốc đỏ 10/10 lượt (8 lượt có dòng ghi thẳng `ELOOP/40`, 2 lượt chỉ có dòng `is_dir` đã mất errno, ít nhất 181 lần mount mỗi lượt); bản thử đạt 30/30 lượt (ít nhất 340 lần mount mỗi lượt). Đây là bằng chứng của người soạn, không phải tiêu chí: T có cùng nội dung bản vá theo A4, và A1 kiểm hành vi ấy một cách xác định.

So trước và sau bản vá, cùng máy:

| Chiều đo | Trước | Sau |
|---|---:|---:|
| `t20zn` đỏ dưới mount/umount liên tục | 10/10 lượt | 0/30 lượt |
| Thời gian `t20zn`, trung vị 9 lần đo xen kẽ | 0,81 giây | 0,83 giây |
| Số lời gọi hệ thống khi chạy `t20zn` (`strace -f -c`) | 65825 | 65845 |
| Số ca trong tệp | 148 | 151 |
| Thời gian ba ca mới, chạy nối tiếp | không có | 13,1 giây |
| Số đột biến | 688 | 745 |
| Số dòng của tệp test | 6567 | 6930 |

## luat_dung và pham_vi_e

- Điểm dừng có sẵn: PROTOCOL §3.2.1, §4, §8, §12; ADR-0053; ADR-0055; ADR-0060 M1 đến M12; ADR-0068; ADR-0069.
- E2: duyệt băm, cấp lease, `human_audited`, duyệt merge neo SHA theo ADR-0060 M7, lời miễn mốc cổng nếu có, và quyết định đóng #2030 sau khi packet land (điều kiện đóng của Issue đòi errno từ một lần đỏ thật hoặc quyết định của chủ kho).
- `pham_vi_e`: không chạm E4. Coi là chạm **E5**, vì tệp test là một phần của check bắt buộc `gate-ops` và packet làm một ca bớt đỏ khi nhân trả ELOOP oan. Packet không thuộc Mission nào, nên chờ chủ kho duyệt băm.

## hinh_dang_ke_thua

Bài học chép từ wp2030-la: ghim blob của tệp mà packet khác đang giữ làm đặc tả phải ra revision mới hai lần (r3, r4), nên ở đây ghim nội dung bản vá.

Kế thừa từ `wp2030-eloop3` theo `ADR-0069` Q3. Lớp đã có từ hai lần trở lên được tính là đúng hai lần; mỗi lần xuất hiện ở packet này cần một mục sổ mới, và lần thứ ba ở đây là dừng cứng:

| lớp | số lần ở packet cũ | tính khi kế thừa | sau lượt 1 | cách làm ở r2 |
|---|---:|---:|---:|---|
| `do-phu-mau` | 5 | 2 | 3 | lời hứa là danh sách đột biến ghim, bảng xếp theo hành vi bị phá, phần không có đột biến được nêu tên; docstring chỉ tả thứ được so |
| `chung-cu-tai-hien` | 2 | 2 | 2 | đã đóng; số đo mount chỉ là bằng chứng của người soạn |
| `giao-dien-bo-bao` | 2 | 2 | 2 | đã đóng; đoạn vá không đổi |
| `bat-bien-treo` | 2 | 2 | 2 | đã đóng; giữ nguyên lời khai phạm vi bảo đảm |

`neo-mien-cong` xuất hiện một lần ở `wp2030-eloop3`, nên không kế thừa; đã sửa ở mục *Lời miễn*.

Năm lớp xuất hiện một lần ở `wp2030-do-lai` đều đã đóng: `ghep-ban-va`, `mat-errno`, `dem-lan-do`, `dong-nhat-cay`, `dinh-danh-packet`.

## chua_do_duoc

- Trên Windows: chưa chạy bản thử, và chủ kho đã miễn phép đo này. Đường dẫn ở đó dùng dấu `\` nên không khớp mẫu và không lời gọi nào được gọi lại; `t2030a` dùng đường dẫn dựng sẵn, `t2030b` khai sẵn rằng không gọi lại khi dấu phân cách không phải `/`; `t2030c` đổi `os.sep` trong đích symlink thành `/` trước khi so, và mỗi ô dựng tới hai cây 65 thư mục nên ở đó sẽ chậm hơn 4 giây đo trên Linux.
- Trọn 745 đột biến: chưa chạy trên bản thử, và chủ kho đã miễn.
- Tiến trình nào đã mount hay umount trên máy CI ở lần đỏ gốc, và bản nhân 7.0 của Ubuntu có tự vá lỗi hay không.
- Mọi tiêu chí trên T; CI, connector, `human_audited`.

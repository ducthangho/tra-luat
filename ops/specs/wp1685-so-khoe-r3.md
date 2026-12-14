# wp1685-so-khoe r3 — Ứng viên điều chỉnh phân vai cho lượt review đặc tả chính thức thứ ba

dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required

packet_id: wp1685-so-khoe
packet_issue: https://github.com/ducthangho/tra-luat/issues/1707
revision: 3
review_class: sensitive

## nguon_cap_viec

Packet đầu trong ba packet kế nhiệm của `wp1685-tach-d` theo ADR-0069 Q3 mục 2. `wp1685-tach-d` dừng cứng sau `dac_ta/3`
(verdict https://github.com/ducthangho/tra-luat/issues/1699#issuecomment-7675633963, r3 SHA-256
`47ffded0d6e61b9df6623abf5b3d3366999130df347c094a50b6d96e9f408a94`): năm lớp ở lần xuất hiện thứ năm (Q4 mục 3) và hội tụ
2/8 hai lượt liền (Q4 mục 4). Mục sổ `khac` ghi quyết định dừng và tách:
https://github.com/ducthangho/tra-luat/issues/1699#issuecomment-7675768443.

Quyết định của chủ kho, ghi hộ ở https://github.com/ducthangho/tra-luat/issues/1699#issuecomment-7675757883. Không quyết
định nào là duyệt băm:

- E1 *"Tách theo cơ chế"* (2026-12-13T16:11:18Z): ba packet, packet này là packet đầu, chỉ cơ chế sổ khỏe.
- E2 *"Mission mới"* (16:13:17Z): mission 3 của ADR-0029, từ 16:13:17Z tới 22:13:17Z, trần giữ nguyên.
- E5 *"Giữ miễn trừ"* (16:14:07Z): giữ miễn INV-01, Protocol §8:777–790, ADR-0041 và INV-27, cùng phân vai hai executor
  song song trên checkout riêng và một người niêm ghi nhánh lease. `human_audited` vẫn là điều kiện trước land.

Issue #1707 giao cho packet này: sổ khỏe của parser runner ở mức mã, gồm mốc C và hạn run, chứng nhận `xac`/`xong`, văn
phạm lịch sử sổ, `hop_le` theo pha, ghi tệp bằng chính handle tạo, cấp thế hệ qua tệp `digest` của chủ kho và nguyên nhân
từ chối của `qualified`. Finding nhận từ `dac_ta/3` của `wp1685-tach-d`: S4, W1, W2, X1, AA1, AA2, S10; năm hàng mutant của
T3 (`m-rec-1`, `m-W-7`, `m-W-19`, `m-xac-6`, `m-seq-3`); X2, X7, Y7 áp vào chính đặc tả này. Hai packet sau:

- `wp1685-ban-giao`: Y2, `m-id-3`, `m-id-4`;
- `wp1685-che-do-cap`: X5, X6, `m-che-1`, `m-quyen-8`, `m-loader-2`.

**Lượt `dac_ta/1` của packet này** (r1 SHA-256 `fffcb66c40072a6243ad74070322480029f5dfbcde8329b9c4e473a45bba94d0`): verdict
`changes_requested`, 10 P1, 3 P2, 1 P3, https://github.com/ducthangho/tra-luat/issues/1707#issuecomment-7676908125. Năm lớp
lên lần thứ ba; mục sổ `xet_lai_cach_lam` theo ADR-0069 Q4 mục 2 cho cả năm lớp:
https://github.com/ducthangho/tra-luat/issues/1707#issuecomment-7676956962. Bản r2 này làm theo đúng cách mới ghi ở mục sổ
ấy; bảng trả lời ở mục *Trả lời từng finding của `dac_ta/1`*.

**Checkpoint r3.** Nối r2 `d44b3eb326318d5296c4f6e0c55e4fb73101ba8cd2f1f4ea1774a2af7bd47eae`, verdict `dac_ta/2` và mục xét lại dưới đây. Mission 3 đã hết hạn. Quyết định mở Mission kế nhiệm và chỉ định Dispatcher được ghi tại https://github.com/ducthangho/tra-luat/issues/1707#issuecomment-7689786926. Mission #1711 đã đóng. Quyền soạn nháp không cấp lease, review hay duyệt băm.
- Verdict r2: https://github.com/ducthangho/tra-luat/issues/1707#issuecomment-7677908714
- Mục xét lại: https://github.com/ducthangho/tra-luat/issues/1707#issuecomment-7677932636

Nghiệm thu native, M4/M3, CI/M9 và land thuộc `wp1685-tach-b`. Khi có lease, chỉ người niêm đẩy ứng viên lên nhánh lease;
không push nơi khác, không PR, không merge. Packet hoàn tất ở lượt review mã `approve` trên exact SHA.

**Thứ tự giữa ba packet.** Ghi hộ 7675757883 viết *"packet sau chỉ mở khi packet trước đã land"*, nhưng `wp1685` chỉ land
ở `wp1685-tach-b`. Bản này đọc câu ấy là: packet trước đã có lượt review mã `approve` trên exact SHA, và SHA ấy là gốc nối
tiếp của packet sau. Chủ kho xác nhận hay sửa cách đọc này cùng lần duyệt băm (E5). Chưa có xác nhận thì packet sau không
mở. Cách đọc này không đổi gì ở packet này.

Đầu vào lịch sử (không phải cha, không mang verdict nào sang):

- Ứng viên cuối của `wp1685`: commit `040977f53cc74143f69998045664394dd01996bb`, tree
  `93ede2d8893852cb2aa5372572615faa190c6517`, cha duy nhất `0587d3c5656ab32fd494bb92cd9d0db3a1475193`, bundle SHA-256
  `120acf8dfafe143133d3ebd2cbb8a8b58ec5cc448686f4523dd60d939827d345` trên DESKTOP-T9R33P2 tại
  `F:\tl-win\wp1685-r2-g3-v2\candidate-10cc34f4\candidate.bundle`. Kiểm cả bốn định danh trước khi dùng.
- Đặc tả `wp1685-tach-d` r3 (SHA-256 ở trên): thiết kế sổ khỏe mà `dac_ta/3` xác nhận phần đúng (vòng ghi V1, khóa trên
  `khoa`, tạo độc quyền không đổi tên, ma trận quyền W3, neo `so_id`/`prev_id` T2, dựng record trước khi duyệt). Bản này
  viết lại các phần ấy đủ để đọc độc lập, và sửa đúng các chỗ finding chỉ.
- Đặc tả `wp1685` r2 SHA-256 `5f4545da6cf05845dd61bd3a3cba4c200f2dc8d500f8e1788b37117adcdef820` và hợp đồng r22/r23 nó dẫn
  vẫn là hợp đồng chức năng.

Ba mốc Git theo Protocol §3.2.1: immutable acceptance baseline `0587d3c5656ab32fd494bb92cd9d0db3a1475193`; continuation
base là tree của `040977f5` dựng lại thành commit mới có cha duy nhất là baseline; reviewed candidate là commit người niêm
dựng từ đúng cây executor nộp. Authority là quyết định tách, các quyết định đã ghi hộ và lần chủ kho duyệt băm bản này.

**Lệch `master`.** `master` hiện là `c83e904cbdbd05127a7cf10db793c7f77e0739a7` (16:11:48Z). PR #1702 (`wp1619`) đã sửa
`.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py`, hai tệp thuộc write set của `wp1685`, không sửa ADR nào.
Packet này giữ nguyên byte cả hai tệp ấy so với `040977f5`. Mọi dẫn chiếu `P:` đọc trên `master` tại lúc xin lease; phần
lệch giữa `040977f5` và `master` được giải ở land trong `wp1685-tach-b`, không ở đây.

## write_set

Giữ 14 đường dẫn của `wp1685` r2; 4 sửa, 10 giữ. Cột *hiện có* đo bằng `git diff --numstat 0587d3c5 040977f5`. Mọi
phép quyết định trần đo từ baseline `0587d3c5` (BB5).

| Đường dẫn | So với `040977f5` | Dòng thêm so với baseline hiện có | Dự toán thêm |
|---|---|---:|---:|
| .claude/dev/packet_loop_parser_runner.py | sửa | 940 | 550–950 |
| .claude/dev/packet_loop_parser_runner_test.py | sửa | 225 | 750–1350 |
| .claude/dev/chay-cong-windows.ps1 | sửa | 773 | 150–320 |
| .claude/dev/chay-cong-windows_test.ps1 | sửa | 504 | 280–550 |
| .claude/dev/packet_loop_markdown_stage.py | giữ | 330 | 0 |
| .claude/dev/packet_loop_markdown.py | giữ | 511 | 0 |
| .claude/dev/packet_loop_test.py | giữ | 1416 | 0 |
| .github/workflows/ci.yml | giữ | 6 | 0 |
| .github/workflows/packet-loop-dot-bien.yml | giữ | 6 | 0 |
| ops/ci_duong_nhanh_test.py | giữ | 8 | 0 |
| .claude/dev/packet_loop.py | giữ | 957 | 0 |
| .claude/dev/packet_loop_markdown_html.mjs | giữ | 45 | 0 |
| .claude/dev/packet_loop_markdown_lock.json | giữ | 54 | 0 |
| docs/adr/0060-dieu-kien-merge-va-moc-ready.md | giữ | 25 | 0 |

Hàng giữ phải khớp blob và mode của `040977f5`. Tổng hiện có +5800/−98 (940 + 225 + 773 + 504 + 330 + 511 + 1416 + 6 + 6 +
8 + 957 + 45 + 54 + 25 = 5800). Dự toán thêm là tổng cột cuối: 550 + 750 + 150 + 280 = 1730 tới 950 + 1350 + 320 + 550 =
3170, tức tổng dự kiến +7530 đến +8970 từ baseline. Bộ điều khiển mutant và chứng cứ nằm ngoài mọi cây Git, không tính
vào diff.

```yaml
nang_tran:
  ai_nang: ducthangho
  can_cu: "git diff --numstat 0587d3c5 040977f5: 14 tệp, +5800/-98. Diff đo từ baseline nên mang toàn bộ phần thi công chưa approve của wp1685; runner, stage và markdown là tệp mới, không lát nào land riêng được (đính chính 7670738247). Dự toán wp1685-so-khoe r2 mức cao +8970 từ baseline."
  tran_cu: "6 tệp, +450 dòng (ADR-0053)"
  tran_moi: "14 tệp, +9200 dòng từ baseline 0587d3c5"
```

**Bảng phép đo BB5** (B = `040977f53cc74143f69998045664394dd01996bb`, nền = `0587d3c5656ab32fd494bb92cd9d0db3a1475193`). Đo trên đúng commit ứng viên.

| ID | Lệnh hoặc phép so | Điều kiện |
|---|---|---|
| BB5-tran | `git diff --numstat 0587d3c5 <ứng viên>` | Đúng 14 đường dẫn ở bảng write set, tổng cột dòng thêm ≤ 9200, không trừ dòng xóa. +9201 là vượt trần. Đây là phép duy nhất quyết định trần. |
| BB5-pham-vi | `git diff --name-status 040977f5 <ứng viên>` | Tập đúng 4 đường dẫn có nhãn sửa. |
| BB5-giu | So blob và mode tại B và ứng viên | Mười đường dẫn nhãn giữ có blob và mode bằng nhau. |
| CC4-diff | `git diff --check 0587d3c5 <ứng viên>` | RC 0 trên diff đã commit. |
| CC4-sach | `git status --porcelain` trên từng checkout | Output rỗng, kiểm riêng trước và sau ca. |

Ứng viên vượt trần thì không nộp; người niêm dừng theo ADR-0053, không nén mã, không xóa test, và ghi mục sổ `khac`. Trục
kích thước của ADR-0053 không thuộc bốn trục của ADR-0069 Q2, nên khối này vẫn là đường hợp lệ của trục ấy. Khối chỉ có
hiệu lực khi chủ kho duyệt băm bản này (E5) và được chép nguyên vào lease.

**Hiệu lực của dòng `tran_kich_thuoc_sensitive` (ADR-0053:54–58).** Trước khi đăng băm xin duyệt, người niêm chạy đủ ba phép
trên một clone không shallow vừa fetch `origin/master`, với `L = 8ab100793df9831505f495543a74044b91c2c9ab` là OID khai ở đầu
tệp (blob đặc tả có đúng một dòng khớp `^tran_kich_thuoc_sensitive: ADR-0053@([0-9a-f]{40})$`):

1. `git cat-file -e L:docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md` trả rc 0;
2. `git cat-file -e L^1:docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md` trả rc khác 0;
3. `git rev-list --first-parent origin/master | grep -qx L` trả rc 0.

Thiếu một phép thì áp trần cũ của ADR-0053 (fail-closed) và ghi vào nhật ký đo.

## ngoai_pham_vi

- **Cơ chế của hai packet sau.** ACK và quan hệ nhân quả (F3, S5), claim (G3-CLAIM-1, S6, X3), định danh stage trong và
  giữa tiến trình (S7, G3-ID-1, G3-ID-2, Astra-4, `stage_nhan`), bàn giao cho W (Y2), F4 (X5), chế độ cấp và `--che-do`
  (X6), hai workflow và Y (V2, W4), T và loader của T. Không sửa dòng nào của chúng trong bốn tệp sửa, trừ chỗ chuỗi mới
  của W buộc phải đi qua (xét lại mục 3).
- **Cơ chế chưa gán packet.** G3-OBS-1, F8, G3-FX-1, G3-SRC-1/V3, Astra-12. Trước khi `wp1685-ban-giao` mở, phiên ghi một
  mục sổ `khac` mới gán chúng vào packet. Packet này không chạm chúng.
- **W giữ nguyên ba dòng biên nhận R:829–831** của `040977f5` và cách W:1139 chuyển chúng; packet này không đổi grammar của
  chúng.
- Không chạy t37–t39 native với lab, đo thời gian thật trên OS, lab Windows/WSL2, `runner.qualify()` với ma trận thời gian
  thật, M4, M3, worker đầy đủ hay CI/M9. Không chạy lại bộ nghiệm thu dài khi mã còn lỗi kỹ thuật. Các phép đo ấy thuộc
  `wp1685-tach-b`.
- Không cấp quyền, ACL, thuộc tính tệp hay profile thật cho thư mục sổ; packet chỉ viết mã kiểm điều kiện ấy và kiểm bằng
  lớp hệ thống tệp giả lập. Không push ngoài nhánh lease, không mở PR, không merge. Không đổi machine policy, dịch vụ hay
  bí mật. Không tự cấp hay duyệt lab. RC2 và 135 biên nhận của #1641 giữ nguyên. Không dùng bằng chứng 3 ca ASUS của
  `694b28e8`.
- Audit `human_audited` của chủ kho không thuộc điều kiện hoàn tất packet này; nó là điều kiện trước land ở
  `wp1685-tach-b`.

## Xét lại thiết kế (ADR-0068 Q1 mục 7, ADR-0069 Q4 mục 2)

### 0. Điều r2 đã đổi so với r1, theo mục sổ xét lại 7676956962

Các ý ở dưới là lịch sử r2. Chỗ quy phạm của r3 nằm ở các mục được trỏ và bảng đối chiếu `dac_ta/2`.
`dac_ta/1` giữ khung sổ khỏe của r1 (handle tạo AA1, văn phạm theo vai X1, ngân sách X2, sổ lời gọi Y7) nhưng bác chỗ mở
admission, quan hệ pin với khóa và độ phân biệt của nghiệm thu. Mỗi chỗ được sửa tại mục nêu:

- **Admission chỉ mở ở mục `ket` của W (W1).** r1 mở admission ngay khi có `xong`, trước khi W quyết, nên còn khoảng đua
  giữa `xong` và phán quyết của W (phản chứng 3.1 của verdict). Bản này thêm mục cuối `ket` của run, do lệnh `ket` của
  runner thêm khi W gọi; W chỉ gọi sau khi đã quan sát đủ chuỗi trước H, và đó là quyết định của W. Mọi mục cuối khác `ket`
  (hay `xac` của operator đóng `KHOI`) là `chan`. Không còn hàng phần dư. Mục 1 điểm 5, mục 3.
- **`tam-dung` phân loại theo thứ tự, ba kết quả loại trừ nhau (W2).** Mục 1 điểm 7.
- **Cấp tiếp đòi sổ không quay lui; lược đồ riêng theo `kind` (AA2).** Mục 1 điểm 3 và 8.
- **Đường sổ và khóa ổn định qua các thế hệ (BB1).** `so_key` tính từ profile không gồm `approval`; digest phê duyệt chỉ
  nằm trong pin. Record dựng sau khi đo `so_id`, auditor độc lập xác nhận, chủ kho duyệt digest, operator cài dưới cùng
  khóa. Mục 1 điểm 1 và 8.
- **Ràng buộc E áp ngay khi prefix có `settling` (BB2).** Vai wrapper theo nền; `inflight.luc ≤ E.exit_at ≤ quyet_luc < H`;
  mọi quan sát trong vết đúng cửa và đúng thứ tự. Mục 1 điểm 7.
- **W đối chiếu D, `seq` và xả của mọi dòng (BB3).** Mục 3.
- **Hạn dọn tách khỏi cutoff chứng cứ (S4).** R3 còn tách trạng thái đã công bố khỏi cutoff H. Bất biến D theo bảng mốc ở mục 1 điểm 7.
- **Trạng thái từ chối cho W, t1 và t37 (S10).** Bảng ưu tiên ở mục 3 bước 7.
- **Bảng gián đoạn (BB4).** Phân loại theo trạng thái đĩa tại điểm quan sát. Các ca RT và H trỏ mã hàng thay vì nhắc lại quy tắc.

Bản này giữ những gì `dac_ta/1` xác nhận là đúng: vòng ghi (V1), khóa trên đối tượng ổn định `khoa`, tạo độc quyền không
đổi tên, ma trận quyền và phép thử `0x4` (W3), neo `so_id` và `prev_id` với ngoại lệ gốc chuỗi (T2), cài nguyên byte (T2),
một handle tạo đi suốt từ tạo tới dấu (AA1), văn phạm theo vai (X1), `bien_nhan` sau `chot`, `xong` ghi `sau_dau`,
`quyet_luc` cho kiểm lịch sử.

### 1. Sổ khỏe chỉ thêm (W1, W2, X1, AA1, AA2, BB1, BB2)

1. **Vật chứa, ổn định qua các thế hệ (BB1).** Thư mục `so-<key>` nằm trong thư mục duyệt `approved` (R:193), cạnh
   `record.json` và `digest`, ngoài checkout.
   - `key` (gọi là `so_key`) là `digest` (R:56–58) của `seen` (R:188) sau khi bỏ khóa `approval`. R:188 đưa
     `approval=pinned` vào `seen`, nên `digest(seen)` của R:837 đổi mỗi khi chủ kho duyệt một thế hệ mới; `so_key` thì
     không. Cùng profile thì cùng thư mục sổ và cùng `khoa` qua mọi thế hệ. Digest phê duyệt của thế hệ chỉ nằm trong pin
     và trong trường `approval` của từng mục.
   - Trong đó có tệp khóa `khoa`, tạo một lần bằng lệnh `cap --do` (điểm 8) trước khi đo `so_id`. Tệp này không bao giờ bị
     đổi tên hay thay.
   - Mọi lần đọc sổ để quyết định và mọi lần thêm mục đều giữ khóa trên `khoa` (`msvcrt.locking` hay `fcntl.flock`, như
     R:219–224, nhưng không trên tệp dữ liệu).
    - Admission, `cap` và `ket` đều đọc pin và byte của `digest` khi đã giữ `khoa`. Với admission và `ket`, pin/digest đang khóa phải khớp byte, hash và thế hệ của snapshot đã qualify, cùng thư mục sổ, và hash pin bằng giá trị `digest`. Nếu khác, từ chối trước phép tính quyết định, trước `inflight` hoặc `ket`. Không tái sử dụng kết quả qualification từ trước khóa.
    - `cap --ban` chụp và xác minh cặp pin/digest đang khóa trước khi chọn nhánh ở điểm 8. Nếu có bản chụp đã qualify/đo trước khóa thì so lại toàn bộ snapshot. Ở nhánh cài hợp lệ, hash pin cũ có thể khác digest được chủ kho cấp cho ứng viên mới, và phải kiểm hash của đúng byte ứng viên bằng digest dưới khóa. Kiểm đọc lại cặp mới trước khi thêm `operator`. Mất tiến trình giữa cài pin và `operator` để lại hậu tố chưa có KHOI, nên admission từ chối.
   - Không có `write()` đè tại chỗ, không tệp tạm, không đổi tên trên đường thêm mục.
   - `Arbiter` của R:213–268 (một `state.json` ghi đè) bị thay toàn bộ bằng sổ này. `state.json` không còn được đọc hay
     ghi; R:844 bỏ nó khỏi danh sách canh giữ và thêm thư mục sổ.
2. **Tên hợp lệ trong thư mục sổ:**
   - `khoa`;
   - mục `<seq 12 chữ số>.json`;
   - vật thử quyền `do-<the_he>-<32 hex>` (điểm 6).

   Tên nào khác là `chan`. `seq` và `incident` chỉ tính từ tên mục; tên vật thử không bao giờ vào phép tính ấy.
3. **Thêm mục, hàm `them_muc`, dưới khóa (V1, AA1).** Thứ tự bắt buộc:
   1. `seq` bằng `max(seq của mọi tên mục, kể cả mục rách) + 1`, liệt kê sau khi đã giữ khóa. Tên vật thử bị bỏ.
   2. Tạo độc quyền, giữ *handle tạo* `h_tao`:
      - Windows: `CreateFileW(..., GENERIC_WRITE | FILE_WRITE_ATTRIBUTES | SYNCHRONIZE, FILE_SHARE_READ, CREATE_NEW,
        FILE_FLAG_WRITE_THROUGH)`;
      - POSIX: `open(O_CREAT | O_EXCL | O_WRONLY | O_CLOEXEC, 0o444)`.

      Trùng tên là `chan`.
   3. Nội dung là JSON chuẩn hóa một dòng theo lược đồ của đúng `kind` ấy (bảng dưới). `seq` trong nội dung bằng tên tệp.
      Ghi qua `h_tao` theo vòng: lần ghi trả số byte dương nhỏ hơn phần còn lại thì ghi tiếp; trả 0 hay ném lỗi thì dừng,
      mục rách, `them_muc` ném lỗi.
   4. Ghi đủ thì `FlushFileBuffers(h_tao)` hay `fsync(fd)`, rồi trên POSIX `fsync` thư mục.
   5. Mở *handle đọc* `h_doc` song song, chỉ đọc (Windows: `GENERIC_READ`, chia sẻ `FILE_SHARE_READ | FILE_SHARE_WRITE`,
      vì `h_tao` đang mở ghi; POSIX: `O_RDONLY`). So byte đọc qua `h_doc` với byte đã ghi. Đọc định danh đối tượng của mục
      bằng `member_id` (S:38–42) trên `h_doc`.
   6. **Chốt đồng hồ trước dấu**, chỉ cho `kind` có cửa (điểm 4): đọc đồng hồ sau bước 5 và so với cửa. Qua cửa thì không
      đặt dấu, đóng `h_doc` rồi `h_tao`, thêm `muon` cho run nếu thêm được, và ném lỗi.
   7. **Đặt dấu cam kết trên `h_tao`.** Windows: `SetFileInformationByHandle(h_tao, FileBasicInfo)` đặt
      `FILE_ATTRIBUTE_READONLY`, rồi `FlushFileBuffers(h_tao)`. POSIX: `ioctl(fd, FS_IOC_SETFLAGS, +i)`, rồi `fsync(fd)`.
   8. Đọc lại dấu qua `h_doc` (thuộc tính `READONLY`, hay `FS_IOC_GETFLAGS` có `+i`). Thiếu dấu thì ném lỗi.
   9. Đóng `h_doc`, rồi đóng `h_tao` cuối cùng.

   `them_muc` trả `(seq, sha256, định danh)` chỉ khi mọi bước thành công. Bước nào lỗi thì nó ném lỗi; mục có thể đã có tên,
   và mục không có dấu là mục rách theo điểm 5.

   **Lược đồ theo `kind` (AA2).** Trường chung của mọi mục: `schema`, `seq`, `kind`, `profile` (bằng `so_key`), `approval`
   (digest pin của thế hệ), `the_he`, `prev`, `prev_id`. Trường riêng:

   | `kind` | Trường riêng bắt buộc | Trường bị cấm |
   |---|---|---|
   | `operator` | không có | `run_id`, `C`, `D`, `boot_id` |
   | `xac` với `nguoi: operator` | `nguoi`, `muc`, `muc_sha256`, `muc_id` | `run_id`, `C`, `D`, `boot_id`, `bien_nhan` |
   | `inflight` | `run_id`, `C`, `D`, `boot_id`, `luc` | |
   | `settling` | `run_id`, `C`, `D`, `boot_id`, `E`, `digest_E`, `H`, `quyet_luc` | |
   | `available` | `run_id`, `C`, `D`, `boot_id` | |
   | `ben` | `run_id`, `C`, `D`, `boot_id`, `moc_truoc_chot` | |
   | `xac` với `nguoi: W` | `run_id`, `C`, `D`, `boot_id`, `nguoi`, `muc`, `muc_sha256`, `muc_id`, `bien_nhan` | |
   | `xong` | `run_id`, `C`, `D`, `boot_id`, `muc`, `muc_sha256`, `muc_id`, `H`, `sau_dau` | |
   | `ket` | `run_id`, `C`, `D`, `boot_id`, `muc`, `muc_sha256`, `muc_id`, `bien_nhan_cuoi` | |
   | `muon`, `suspended` | `run_id`, `C`, `D`, `boot_id`, `ly_do` | |

   Thiếu trường bắt buộc, có trường bị cấm hay có trường lạ là sai lược đồ, tức mục rách theo điểm 5.

   Không bước nào mở lại mục theo tên để ghi hay đặt dấu. Sau khi `h_tao` đóng, ACE ở điểm 6 từ chối
   `FILE_WRITE_ATTRIBUTES` với mọi danh tính, nên không ai đặt dấu muộn cho mục nào. Việc người tạo nhận đủ quyền trên
   `h_tao` dù DACL kế thừa từ chối quyền ấy cho lần mở sau là phép đo native của `wp1685-tach-b`.
4. **Cửa của từng loại mục.** Ký hiệu ở mục 2: `C`, `D`, `H` (cutoff hiệu lực).

   | `kind` | Ai thêm | Cửa so ở bước 6 |
   |---|---|---|
   | `operator` | operator, lệnh `cap` | không có |
   | `xac` với `nguoi: operator` | operator, lệnh `cap` | không có |
   | `inflight` | runner `run` | `now() < C − D` |
   | `settling` | runner `run` | `now() < H`; và giá trị đã ghi thỏa `inflight.luc ≤ quyet_luc < H` |
   | `available` | runner `confirm` | `now() < H` |
   | `ben` | runner `chot` | `now() < H` |
   | `xac` với `nguoi: W` | runner `xac` | `now() < H` |
   | `xong` | runner `xac` | không có; điều kiện riêng ở điểm 5 |
   | `ket` | runner `ket`, chỉ khi W gọi | không có; điều kiện riêng ở điểm 5 |
   | `muon`, `suspended` | runner, mọi lệnh | không có |

   Không có phép so đồng hồ nào sau khi đặt dấu, trừ `sau_dau` của `xac` ở điểm 5. Mục có dấu muộn không mở được gì, vì
   admission chỉ mở ở `ket`, và `ket` chỉ có khi W đã thấy dòng `xac` thành công trước H (mục 3).
5. **Hợp lệ trên đĩa, chứng nhận, `xong` và `ket` (W1, X1, BB4).**

   Một mục *hợp lệ trên đĩa* khi và chỉ khi: đủ byte, đúng lược đồ của `kind` (điểm 3), mang dấu cam kết, và trên Windows
   thư mục mang đúng ma trận ACE của điểm 6. Thiếu một điều là *mục rách*. Không tiêu chí nào dựa vào mã trả về của tiến
   trình đã ghi mục.

   `xac` là mục chứng nhận, gồm `muc`, `muc_sha256`, `muc_id` (seq, SHA-256, định danh đối tượng của mục được chứng nhận),
   `nguoi` (`operator` hay `W`), và với `nguoi: W` thêm `bien_nhan` lưu nguyên văn (mục 3 bước 4).

   **Lệnh `xac` của runner, dưới cùng một lần giữ khóa:**
    1. `hop_le(pha = xac)` đạt; mục cuối là `ben` của run; kiểm chứng nhận dự kiến bằng vị từ tiền tố dùng chung ở điểm 7.
   2. `them_muc(xac)` với cửa `now() < H` trước dấu (điểm 3 bước 6).
   3. Ngay sau bước 8 của `them_muc` (đọc lại dấu thành công), đọc đồng hồ một lần: `sau_dau`.
   4. Nếu `sau_dau < H`: `them_muc(xong)` với `muc`, `muc_sha256`, `muc_id` của `xac` vừa thêm, `H` và `sau_dau`. `xong`
      không có cửa: việc ghi nó có thể kết thúc sau H.
   5. Nếu `sau_dau ≥ H`: thêm `muon` (nếu thêm được), không thêm `xong`, thoát khác 0.

   `xong` ghi lại một phép đo đã xong trước H: dấu của `xac` đã đặt và đọc lại thấy trước H. `xong` **không** mở admission.

   **Lệnh `ket` của runner, chỉ W gọi, dưới cùng một lần giữ khóa (W1):**
   `ket --C <C> --run <run> --bien-nhan-cuoi <bien_nhan_cuoi>`.
    1. Đọc lại pin và digest dưới khóa theo điểm 1. `hop_le(pha = ket)` là kiểm tra pha duy nhất về mục cuối `xong`; không có phép so mục cuối lặp ở bên ngoài.
    2. `bien_nhan_cuoi` chứa `run_id`, `C`, `H`, và `xac` gồm `rc`, `xa`, `dong`, `tick_doc`, `tick_thoat`, `tick_xa`, `tick_dung`, `con_ms`. Kiểm bằng vị từ tiền tố điểm 7 trên ứng viên nối `ket`. `dong` khớp dòng chuẩn tính từ `xac`, `xong` đã xác thực. Cách tính mốc chỉ ở bảng mốc.
    3. `them_muc(ket)` chứa ba neo của `xong` cùng `bien_nhan_cuoi` nguyên văn. Không thêm cửa `now() < H` vì quyết định dựa trên quan sát đã hoàn tất trước H.
   4. Dòng: `parser ket: dat; run <run>; C <C>; H <H>; seq <s>; xong <s − 1>`, thoát 0. Bước nào lỗi thì thoát khác 0.

   Một `xong` có `sau_dau ≥ H`, hay `H` khác H của run, hay `muc` khác `xac` liền trước, là `chan` ở mọi pha. Một `ket` mà
   `muc` khác `xong` liền trước, hay `bien_nhan_cuoi` không thỏa bước 2 khi tính lại, là `chan` ở mọi pha.

   **Admission chỉ đọc đĩa.** Admission kế là *khỏe* khi và chỉ khi mục cuối hợp lệ trên đĩa là một trong hai:
   - `xac` với `nguoi: operator` đóng `KHOI`, và cả sổ qua `hop_le` pha admission;
   - `ket` đóng `RUN`, và cả sổ qua `hop_le` pha admission.

   Mọi mục cuối khác là `chan`: mục rách bất kỳ; `operator`; `inflight`, `settling`, `available`, `ben`; `xac` của W;
   `xong`; `muon`; `suspended`. Không có hàng phần dư.

   **Bảng kỳ vọng theo điểm gián đoạn (BB4).** Đây là bảng duy nhất cho các điểm ấy. Mỗi ca RT và mỗi ca H liên quan lấy
   kỳ vọng từ đúng một hàng; `nghiem_thu` 2 và 3 dẫn số hàng, không viết lại kỳ vọng. Cột *W báo* chỉ có nghĩa khi ca chạy
   qua W.

   | # | Điểm gián đoạn | Mục cuối | Admission kế | W báo | Ca RT | Ca H |
   |---|---|---|---|---|---|---|
   | G1 | `ben` đủ byte, flush lỗi | `ben` không dấu, tức rách | `chan` | `ĐỎ` | `tc-fsync-ben-loi` | |
   | G2 | phép so trước dấu của `ben` đạt ở 99,995 s, dấu xong ở 100,005 s; lệnh `xac` sau đó | `muon` (cửa trước dấu của `xac` thấy qua H) | `chan` | `ĐỎ` | `tc-ben-dau-sau-cua` | |
    | G3 | phép so cửa thất bại trước đặt dấu | mục đang thử không dấu; chỉ có thể thêm một `muon` kết thúc, có dấu riêng nếu ghi được, theo ngoại lệ điểm 7 | `chan` | `ĐỎ` | `tc-dau-qua-cua-truoc-dau`, `tc-dong-ho-nhay` | |
    | G4 | phép so trước dấu của `xac` đạt ở 99,995 s, dấu xong ở 100,005 s, chết trước khi đọc `sau_dau` | `xac` của W | `chan` | `ĐỎ` | `tc-xac-loi-khong-xong` | |
    | G5 | như G4 nhưng không chết | `muon` (`sau_dau ≥ H`) | `chan` | `ĐỎ` tại H vì chưa có dòng thành công, không dùng dòng `muon` xuất hiện sau H làm bằng chứng đã quan sát đúng hạn | `tc-xac-sau-dau-qua-H` | t78 |
   | G6 | lệnh `xac` ở C + 4 s (hợp đồng r23 dòng 41, 48) | `muon` | `chan` | `ĐỎ` | `tc-xac-C-cong-4` | |
   | G7 | `xac` và `xong` ghi xong; W không thấy `xac` thành công trước H (rc khác 0, hay dòng tới sau H); `tam-dung` thành công | `suspended` | `chan` | `ĐỎ` | `tc-xac-loi-tam-dung-dat` | t57 |
   | G8 | như G7 nhưng `tam-dung` lỗi trước khi tạo tên | `xong` | `chan` | `ĐỎ` | `tc-xac-loi-khong-ket` | t67 |
   | G9 | `tam-dung` lỗi sau khi tạo tên | `suspended` rách hay hợp lệ | `chan` | `ĐỎ` | `tc-xac-loi-suspended-rach` | t58 (b) |
   | G10 | W thấy đủ chuỗi trước H rồi chết trước khi gọi `ket` | `xong` | `chan` | không có | `tc-W-chet-truoc-ket` | |
    | G11 | `ket` đủ byte nhưng không có dấu khi đọc lại đĩa, gồm chết trước dấu | `ket` rách | `chan` | `KHÔNG ĐO ĐƯỢC` | `tc-ket-thieu-dau` | t82(a) |
    | G12 | `ket` hợp lệ, dòng `ket` đúng, rc 0 và xả trước C | `ket` | khỏe | `ĐẠT` | `tc-ket-co-dau` | t41 |
     | G13 | Lượt `ket` đã được W quyết định trước H và mục `ket` hợp lệ trên đĩa; W thiếu xác nhận đúng, đủ trước C | `ket` | khỏe theo §1.7 | `KHÔNG ĐO ĐƯỢC` hoặc không có phán quyết nếu W chết | `tc-ket-W-khong-ro` | t82(b,c) |
     | G14 | Tại C chưa có mục `ket`; W hết hạn chờ | `xong` tại C | `chan` tại C | `KHÔNG ĐO ĐƯỢC` tại C | `tc-ket-treo` | t83 |

     Nếu lệnh `ket` đã được gọi hợp lệ trước H và hoàn tất niêm sau C, lần admission đọc được `ket` hợp lệ xét theo G13;
     phán quyết W tại C giữ nguyên. Nếu mục chưa niêm thì `xong` vẫn chặn như G14; mục `ket` chưa có dấu thuộc G11.
     Ca G14 đo tại C và đo lại sau khi cho tiến trình tiếp tục. Dòng giả trước H của t80/t81 vẫn là đối chứng cổng loại dòng.

   Xác nhận trước H trong hợp đồng r23 dòng 41 và 48 là quan sát của W trên dòng `xac` (§3.5–6). Việc W nhận xác nhận
   cuối của lệnh `ket` chỉ chi phối phán quyết ở §3.7. Sau khi gọi `ket`, W không gọi `tam-dung`.

   Phản chứng 3.1 của `dac_ta/1` (admission thứ hai lấy khóa ở 99,997 s sau `xong` của r1) rơi vào: mục cuối là `xong`, nên
   `chan`; r2 chỉ mở được sau `ket(r1)`, tức sau quyết định của W cho r1.
6. **Quyền hiệu lực (W3, giữ từ r3).** Mã kiểm tại qualify và tại mỗi admission, trước mọi hiệu ứng, theo nền.

   Windows, **thư mục sổ**:
   - Cho: `FILE_ADD_FILE`, `FILE_LIST_DIRECTORY`, `FILE_TRAVERSE`, `SYNCHRONIZE`, đọc thuộc tính.
   - ACE từ chối cho mọi tài khoản, cùng ACE `OWNER RIGHTS` (S-1-3-4): `DELETE`, `FILE_DELETE_CHILD`,
     `FILE_ADD_SUBDIRECTORY`, `WRITE_DAC`, `WRITE_OWNER`.
   - Phép thử mở thư mục với từng quyền bị từ chối ở dòng trên, kể cả `FILE_ADD_SUBDIRECTORY` (bit `0x4`); mỗi lần phải trả
     `ERROR_ACCESS_DENIED`. Bit duy nhất bị loại khỏi phép thử là `0x2` (`FILE_ADD_FILE`, quyền được cho).

   Windows, **mục** (ACE kế thừa chỉ cho đối tượng con, `OBJECT_INHERIT_ACE | INHERIT_ONLY_ACE`):
   - ACE từ chối `FILE_WRITE_DATA`, `FILE_APPEND_DATA`, `FILE_WRITE_EA`, `FILE_WRITE_ATTRIBUTES`, `DELETE`, `WRITE_DAC`,
     `WRITE_OWNER`.
   - Phép thử trên mục cuối, mở với từng quyền ấy; mỗi lần phải trả `ERROR_ACCESS_DENIED`.

   Handle mở được ở bất kỳ phép thử nào thì đóng ngay, không ghi, và kết quả là `chan` với tên quyền mở được.

   POSIX (ext4 trong WSL2):
   - Thư mục có cờ `+a`; mỗi mục sau `incident` có cờ `+i`. Kiểm bằng `FS_IOC_GETFLAGS`, không hiệu ứng.
   - Phép thử có hiệu ứng chỉ chạy trên vật thử riêng `do-<the_he>-<32 hex>`, không bao giờ trên mục: tạo mới, đặt `+i`,
     rồi thử `unlink`, `renameat2(..., RENAME_NOREPLACE)` sang một tên vật thử mới chưa có, và mở `O_WRONLY | O_APPEND`.
   - Chỉ `EPERM` là có bảo vệ. `EACCES` nghĩa là phép thử không tới được cờ: `chan` với lý do riêng. Thao tác thành công
     là thiếu bảo vệ: `chan`. Vật thử còn lại không xóa được và được bỏ qua theo grammar.

   Kiểm `CAP_LINUX_IMMUTABLE` ở qualify thuộc `wp1685-che-do-cap` (`m-quyen-8`). Ở packet này, thiếu quyền ấy làm bước 7
   của `them_muc` ném lỗi, nên mục rách và admission `chan`; ca `tc-dat-i-loi` kiểm điều ấy (mutant `m-quyen-13`).

   Đường thêm mục không gọi `rename` hay `unlink` nào; chỉ hàm thử gọi, và chỉ trên tên vật thử.
7. **Chuỗi, neo và một vị từ `hop_le(so, pin, key, pha)` (T2, W2, X1).**

   **Neo.** Mỗi mục mang `prev` (SHA-256 byte của mục `seq − 1`) và `prev_id` (định danh đối tượng của mục ấy, do người
   thêm đọc từ `h_doc` của mục ấy lúc thêm, hay từ handle đọc của chính nó khi kiểm). Ngoại lệ gốc chuỗi: mục
   `incident + 1` của mỗi thế hệ phải là `operator`, so với `prev = digest pin` và `prev_id = so_id`; mục `incident` không
    được đọc. Pin (`record.json`) giữ `profile` dạng mapping đã duyệt, thêm `so_key`, `the_he`, `incident`, `so_id`. `so_key = digest(profile` bỏ trường `approval`). Đối chiếu riêng từng trường HEAD, tree, build ở R:189–212 và RT:33, rồi đối chiếu `so_key` tính lại. Trường `profile` của từng **mục sổ** vẫn là khóa `so_key`. Admission đòi định danh thư mục sổ bằng `so_id`, và
    với mọi mục sau `incident`: `prev`, `prev_id` liền mạch, định danh mở được của mục `seq − 1` bằng `prev_id` của mục
   `seq`. Hệ quả (giữ từ r3, mỗi điều một ca): chép lại bản sao 1–2 hay 1–8 gãy `prev_id`; khôi phục vào thư mục khác đổi
   `so_id`; cắt đuôi giữ định danh bị chặn bởi quyền ở điểm 6. Danh tính quản trị gỡ bảo vệ, cắt đuôi rồi đặt lại nằm ngoài
   mô hình đe dọa; nó cũng sửa được pin.

   **Điều kiện chung cho mọi pha:** mọi mục `seq > pin.incident` hợp lệ trên đĩa và đúng lược đồ của `kind` (điểm 3); đúng
   `the_he`, `profile = so_key` tính lại, `approval = digest pin`; neo liền mạch.

   **Văn phạm.** Dãy mục sau `incident` phải có dạng `KHOI RUN* HIEN [HONG]`:
   - `KHOI` = một hay nhiều `operator` liên tiếp, rồi đúng một `xac` với `nguoi: operator` chứng nhận `operator` cuối.
   - `RUN` = `inflight settling available ben xac xong ket` (bảy mục), trong đó `xac` có `nguoi: W` và chứng nhận `ben` liền
     trước, `xong` chứng nhận `xac` liền trước, `ket` chứng nhận `xong` liền trước; bảy mục cùng `run_id`, `C`, `D`,
     `boot_id` với `inflight`.
   - `HIEN` = tiền tố của run hiện hành, dài theo pha (bảng dưới).
   - `HONG` = một `suspended` hay `muon`. Sau `HONG` không có mục nào khác.
   - **Vai chứng nhận.** `xac` với `nguoi: W` ở trong `KHOI`, hay `xac` với `nguoi: operator` ở trong `RUN` hay `HIEN`, là
     `chan` ở mọi pha, kể cả trong lịch sử.
   - **Duy nhất run.** `run_id` của mọi `inflight` trong thế hệ khác nhau từng đôi. Hai `RUN` cùng `run_id`, dù mỗi khối tự
     đúng, là `chan` (`tc-run-trung`).

   `hop_le` trả `Dat(muc_cuoi, run_hien)` hay `Chan(ly_do)`.

   | Pha | Lệnh | `Dat` khi dãy là |
   |---|---|---|
   | admission | `run`, trước `inflight` | `KHOI RUN*` |
   | `settle` | `run`, trước `settling` | `KHOI RUN* inflight(R)` |
   | `confirm` | `confirm` | `KHOI RUN* inflight(R) settling(R)` |
   | `chot` | `chot` | `KHOI RUN* inflight(R) settling(R) available(R)` |
   | `xac` | `xac` | `KHOI RUN* inflight(R) settling(R) available(R) ben(R)` |
   | `ket` | `ket` | `KHOI RUN* inflight(R) settling(R) available(R) ben(R) xac(R) xong(R)` |

    `R` là `run_id` lệnh nhận. Dãy có `HONG` thì `Chan` ở mọi pha. Sau một run, admission chỉ mở khi `hop_le` dưới
    `khoa` xác nhận `ket` hợp lệ là mục cuối của RUN đã hoàn tất. Dòng thông báo cuối, rc và phán quyết của W không tham
    gia vị từ này; khi mới có `xong` hoặc `ket` chưa hợp lệ thì vẫn `Chan` (G11–G14).

   **`tam-dung --run R` (W2).** Lệnh xét ba điều kiện theo đúng thứ tự dưới đây, dưới khóa, và dừng ở điều kiện đầu tiên
   đúng. Ba kết quả vì vậy loại trừ nhau:
   1. **Sổ không hợp lệ về cấu trúc**: có mục rách, sai lược đồ, gãy neo, sai vai, run trùng, hay dãy có `HONG`; tức dãy
      không khớp `KHOI RUN* P` với P là tiền tố dài 0 tới 7 của một `RUN` bất kỳ. Không thêm gì, in
      `parser tam-dung: da-chan; run <R>; ly_do <...>`, thoát 0. Admission kế đã `chan`.
   2. **Sổ hợp lệ, nhưng R không phải run cuối**: không có `inflight` nào mang R, hay run cuối của dãy mang `run_id` khác R.
      Không thêm gì, in `parser tam-dung: khong-them; run <R>`, thoát 0.
   3. **R là run cuối**: dãy là `KHOI RUN* P` với P là tiền tố dài 1 tới 7 của `RUN(R)`. Thêm `suspended`, in
      `parser tam-dung: suspended; run <R>; seq <n>`, thoát 0.

   Ở nhánh 3 với P dài 7 (đã có `ket`), `tam-dung` vẫn thêm `suspended`; W không bao giờ gọi `tam-dung` sau khi đã gọi `ket`
    (mục 3 bước 7), nên nhánh này chỉ tới được bằng lệnh tay. Trường hợp W2 (`KHOI RUN(r1) RUN(r2)`, lệnh cho r1) rơi
    vào nhánh 2 và không thêm gì. Admission của r2 dựa vào `ket(r1)` hợp lệ, kể cả khi W báo `KHÔNG ĐO ĐƯỢC` cho r1.

    **Một vị từ kiểm từng tiền tố.** Dùng cùng một phép kiểm cho lịch sử đã lưu và trạng thái dự kiến sau nối mục ở mọi độ dài. Kiểm phần đang có trước khi quyết định pha. Ràng buộc lược đồ, vai, run, neo và chứng nhận áp ngay khi trường tương ứng xuất hiện. Có `xac[W]` thì đối chiếu `bien_nhan` với `ben`; có `xong` thì kiểm ba neo với `xac` và `sau_dau`; có `ket` thì kiểm ba neo với `xong` và `bien_nhan_cuoi`. Thiếu hoặc sai bất kỳ vế nào thì không đi tiếp tới ghi. Kiểm niêm trên đĩa độc lập với dữ liệu dự kiến. Ngoại lệ G3 chỉ cho một `muon` kết thúc sau tên vật lý hỏng để ghi chẩn đoán. Ngoại lệ đó dùng seq và neo vật lý của mục vừa thử, kiểm đúng run và quyền dưới khóa, không đưa chuỗi rách qua bất kỳ pha bình thường nào.

    **Bảng mốc duy nhất**, tất cả mốc cùng counter, hữu hạn. So bằng microgiây nguyên sau khi parse dạng 6 chữ số. Từ chối mốc thiếu, sai kiểu, NaN, vô cực hoặc tràn. Chỉ so các mốc đã ghi khi đọc lịch sử, không dùng `now()` của lần kiểm.

    | ID | Quy tắc |
    |---|---|
    | E-tick | Mọi quan sát bắt buộc theo outcome của `judge`, kể cả mốc trên quan sát tổng hợp, có `at` hữu hạn với `inflight.luc ≤ at ≤ quyet_luc < H`. Kiểm tập vai/tên, thứ tự và số thứ tự của vết, cùng cửa riêng của `judge`. |
     | W-settle | W kiểm `quyet_luc ≤ tick_doc_settling < H` từ dòng và tick đọc, rồi chỉ chấp nhận H/D khi hoàn tất kiểm tra trước H theo §3.1. Runner dưới `khoa` kiểm `inflight.luc ≤ quyet_luc < H` từ sổ và đối chiếu nguyên dòng, tick đã lưu trong `moc_truoc_chot` với mục `settling` khi xử lý `chot`. |
    | W-receipt | `moc_truoc` là `quyet_luc` cho `bien_nhan`, `xong.sau_dau` cho `bien_nhan_cuoi`. `moc_truoc ≤ tick_doc ≤ tick_dung < H`, `moc_truoc ≤ tick_thoat ≤ tick_xa ≤ tick_dung`. `rc = 0`, `xa=true`; `con_ms = floor((H − tick_doc) / 1000)` với H và tick theo microgiây, và `con_ms > 0`. `dong`, `run_id`, C, H, neo và digest của mốc phải khớp bản canonical của chính run. |
    | XONG | `sau_dau < settling.H`; `xong.H = settling.H`; `sau_dau` đọc ngay sau khi xác nhận dấu của `xac`. |

    **Ràng buộc E, áp ở mọi pha mà dãy có `settling` (BB2).** Kiểm tại lượt nối `settling`, mỗi lần đọc tiền tố tiếp theo và trên mọi RUN đã đóng. Runner lấy `luc` tại admission và lấy `quyet_luc` tại quyết định của `settle` (R:245–250).

   | Trường | Nguồn kỳ vọng | Phép kiểm khi đọc lại |
   |---|---|---|
   | `E.run_id` | `inflight.run_id` | bằng |
   | `E.profile` | `inflight.profile` và `so_key` tính lại | bằng cả hai |
   | `E.deadline` | `inflight.C − inflight.D` | bằng (mục 2 điểm 2) |
   | `E.cutoff` | `settling.H` | là số, `inflight.luc < H ≤ C − D` |
   | `quyet_luc` | `settling` | `inflight.luc ≤ quyet_luc < H` |
   | `E.exit_at` | E | số thực, `inflight.luc ≤ E.exit_at ≤ quyet_luc` |
   | `E.wrapper` | vai wrapper theo nền: `"wrapper"` khi `WINDOWS`, `"namespace"` khi không (R:825) | bằng, và thuộc `E.holders` |
    | Mọi quan sát trong vết E | tập theo outcome | dòng E-tick của bảng mốc |
   | `E.outcome` | `judge(E)` tính lại | bằng, và thuộc `HEALTHY` |
   | `digest(E)` | `settling.digest_E` | tính lại bằng |

   `judge` (R:578) tự kiểm vai và hai tên của vết, nhưng phép đo của `dac_ta/1` (mục 3.2) cho thấy `judge` vẫn trả `idle`
   khi `E.wrapper` là vai khác trong `holders`, khi `exit_at` nhỏ hơn `inflight.luc`, và khi một quan sát mang mốc sau H. Ba
   hàng `E.exit_at`, `E.wrapper` và *mọi quan sát* đóng đúng ba đường ấy, độc lập với `judge`.

   Thứ tự lấy từ `seq`, không từ giờ ghi. `max seq < incident` cho tập sau incident rỗng, không có `KHOI`, nên admission
   `chan`; phép kiểm riêng cho nhánh cấp tiếp ở điểm 8.
8. **Đo, dựng record, cấp và phục hồi (T2, AA2, BB1).** `cap --do` lấy ảnh chụp nhất quán dưới `khoa` rồi nhả khóa.
   Dựng record, đối chiếu và duyệt đúng byte dựa vào ảnh chụp, ngoài khóa. Việc công bố `digest` ở bước 4 dùng chính
   `khoa` mà các lệnh giữ khi đọc `digest` theo điểm 1. `cap --ban` lấy lại `khoa`, đọc và đối chiếu dữ liệu hiện hành
   trước khi chọn nhánh, rồi giữ khóa đến khi hoàn tất việc ghi.
   1. **`cap --do`.** Dưới khóa `khoa` (tạo độc quyền thư mục sổ và `khoa` nếu chưa có, không bao giờ thay), operator đo và
      in một JSON chuẩn hóa: `so_key`, `so_id`, `max seq` từ tên mục (tính cả mục rách, không tính vật thử; sổ trống thì 0),
      `the_he` và SHA-256 của pin hiện có (nếu có). Lệnh không ghi gì khác.
   2. **Dựng record dự kiến.** Từ output ấy operator dựng byte `record.json` dự kiến với đủ trường: `the_he` mới (cấp lần
       đầu là 1, phục hồi là `the_he + 1`), `incident` bằng `max seq` đã đo, `so_id` đã đo, `profile` là mapping gốc, `so_key` tính lại và các trường chuẩn của chủ kho.
   3. **Auditor độc lập xác nhận.** Một danh tính khác operator đọc byte dự kiến và output của `cap --do`, xác nhận từng
      trường khớp phép đo, như tach-d r3 dòng 432. Bước này là thủ tục cấp thật của `wp1685-tach-b`; packet này chỉ giữ
      chỗ cho nó trong thứ tự.
   4. **Chủ kho duyệt và công bố.** Chủ kho duyệt SHA-256 của đúng byte ứng viên ngoài khóa. Khi công bố vào tệp `digest`
      (R:194), chỉ chủ kho, vai đã có quyền ghi tệp này, giữ `khoa` để ghi đúng SHA-256 đã duyệt.
   5. **`cap --ban <ứng viên>`, dưới khóa `khoa`, giữ suốt lệnh**, chọn đúng một nhánh:

      | Nhánh | Khi nào | Việc làm |
      |---|---|---|
      | Cài thế hệ mới | không có pin, hay SHA-256 của pin khác tệp `digest` | đòi SHA-256 ứng viên bằng `digest`; `the_he` của ứng viên bằng `the_he` pin cũ + 1 (hay 1 khi chưa có pin); `incident` bằng `max seq` đo lại; `so_id` và `so_key` đo lại bằng giá trị trong ứng viên, `profile` đúng mapping đã duyệt. Đủ thì cài nguyên byte ứng viên làm pin, rồi `them_muc(operator)` với `prev = digest`, `prev_id = so_id`, rồi `them_muc(xac, nguoi: operator)`. |
      | Cấp tiếp thế hệ đang có | đủ cả năm: SHA-256 của pin bằng `digest`; `max seq` đo lại ≥ `pin.incident`; `so_id` đo lại bằng `pin.so_id`; `so_key` tính lại bằng `pin.so_key`, các trường mapping khớp kỳ vọng; mọi mục sau `incident` là `operator*` (kể cả rỗng) hợp lệ trên đĩa, với gốc chuỗi và neo liền mạch | `them_muc(operator)` nối chuỗi như thường, rồi `them_muc(xac, nguoi: operator)`. Không cài lại pin. |
      | Khác | | từ chối, in `parser cap: can the he moi; ly_do <...>`, không ghi gì |

   - Lệch bất kỳ giá trị nào ở nhánh cài thì không cài gì, nhả khóa, thoát khác 0.
   - Sổ quay lui (AA2): pin khớp `digest`, `incident = 8`, sổ chỉ còn tên 1–6. `max seq = 6 < 8`, nên không đi nhánh cấp
     tiếp; nhánh cài cũng không đi vì pin khớp `digest`; lệnh từ chối với `ly_do so-quay-lui` (`tc-cap-tiep-so-quay-lui`).
   - `xac` của operator không có cửa thời gian và không qua pha `xac` của `hop_le`: lệnh `cap` không đọc H, C hay D.
   - Operator chết giữa hai bước thì mục cuối là `operator` chưa chứng nhận, nên `chan`; chạy lại `cap --ban` đi nhánh cấp
     tiếp.
   - Sau một `RUN` hay `HONG`, mọi mục sau `incident` không còn là `operator*`, nên chỉ còn nhánh cài thế hệ mới.
   - Bản sổ hay bản pin cũ khôi phục lại thì sai `the_he`, sai `so_id`, nằm dưới `incident` hay gãy `prev_id`, nên `chan`.
   - Phục hồi đổi `approval` nhưng giữ `so_key`, nên thư mục sổ và `khoa` của thế hệ mới là đúng thư mục và khóa cũ
     (`tc-so-key-on-dinh`).

### 2. Một counter, C tuyệt đối, hạn run `C − D`, H là cutoff chứng cứ, hạn dọn tách riêng (S4)

1. **W định C và run.** W định `C = Stopwatch.GetTimestamp() / Stopwatch.Frequency + HanGiay` trước khi khởi runner, và
   sinh `run_id` (32 hex từ `RandomNumberGenerator`). Runner đọc đồng hồ bằng `time.perf_counter()` (R:49–51), tức cùng
   QueryPerformanceCounter chia tần số trên Windows và `CLOCK_MONOTONIC` trên POSIX. C là số giây tuyệt đối trên counter ấy.
2. **Runner nhận nguyên giá trị; D đọc từ `launch.json` sau `qualified`.** W truyền `run --C <giây, 6 chữ số thập phân>
   --run <run_id>`, không truyền D.
   - Sau khi `qualified()` (R:836) trả cấu hình, runner đọc `D = config["du_tru_giay"]`, cạnh `run_seconds` mà R:838 đã đọc.
   - Runner từ chối trước mọi hiệu ứng, mỗi điều một thông điệp: thiếu D hay `D ≤ 0`; `C − D ≤ now()`;
     `C − now() > config["run_seconds"]`; `run_id` sai dạng. Tham số `--D` trên dòng lệnh là đối số lạ, RC 2.
   - **Hạn run** là `C − D`. Runner dùng `deadline = C − D` thay `now() + run_seconds` ở R:838. `inflight` ghi `C`, `D`,
     `run_id`, `luc`. `E.deadline = C − D`.
3. **Cutoff hiệu lực H, chốt một lần.** Khi wrapper gửi request cutoff đầu tiên, runner chốt
   `H = min(cutoff wrapper gửi, now() + 10, C − D)` thay R:802–803. Mọi cửa trong `run` (R:793, R:803, R:825) và mọi hạn
   hỏi vai (R:811–813: `min(now() + 10, (H hay C − D) − START)`) dùng H khi đã có, ngược lại dùng `C − D`. Request cutoff
   sau không đổi H.
4. **Hạn dọn tách khỏi cutoff chứng cứ; không có cutoff thì không khỏe.** Ở `040977f5`, R:825 gọi
   `cycle.finish(min(cutoff or exited + 10, deadline), …)` và R:712 làm `self.cutoff = limit = self.cutoff or limit`, nên
   khi chưa có request cutoff, hạn dọn được ghi vào `self.cutoff` và R:623 xuất nó thành `E.cutoff`. Phép đo của
   `dac_ta/1` (mục 3.2) cho thấy thay cutoff trống bằng hạn dọn biến `unconfirmed` thành `idle`. Bản này tách hai giá trị:
   - `finish(cleanup_limit, evidence_cutoff)` nhận hai tham số. `cleanup_limit = min(H hay exited + 10, C − D)` chỉ giới
     hạn việc dọn. `evidence_cutoff` là H nếu đã chốt (điểm 3), ngược lại là `None`.
    - `self.cutoff` chỉ gán khi chốt H ở request đầu. `publish_started` khởi tạo false, đặt true nguyên tử trước khi bắt đầu công bố đầu tiên. Request đầu là release thì request publish tiếp theo vẫn đi được nếu H hợp lệ. Publish thứ hai bị từ chối. Dọn không đặt lại hai trạng thái.
    - Tại B đã đo `finish` ở R:710 với đúng hai điểm gọi R:825 và R:889. Cập nhật đường chạy thật và fixture. R:712 bỏ ghi cutoff từ hạn dọn, R:673 bỏ gán cutoff từ công bố, R:814 kiểm `publish_started`. Kiểm lại các ghi cutoff kể cả gán tuple và toàn bộ call site trước khi sửa. Các điểm qualify tại B R:836,852 và RT:42 phải đồng bộ nếu thay chữ ký.
    - `evidence()` (R:623) xuất H từ request đầu. Nếu chưa có request cutoff thì `E.cutoff=None`, `judge` trả `unconfirmed` dù đã dọn.

   Vì vậy mọi `outcome` thuộc `HEALTHY` đều có H, và `H ≤ C − D < C` luôn đúng. Ca `tc-cutoff-khong-request` kiểm
   `E.cutoff` là `None` khi hạn dọn đã dùng; mutant `m-cut-3` gán hạn dọn vào `self.cutoff`.
5. **`outcome` không khỏe.** Khi `judge` không trả giá trị thuộc `HEALTHY`, runner không thêm `settling`. Nó thêm
   `suspended` nếu `hop_le(pha = tam-dung)` cho phép, in `parser profile: khong-khoe — <outcome>; run <run>` và thoát 5.
6. **Wrapper bị chặn bởi hạn run.** Runner thêm `-HanRun <C − D, 6 chữ số thập phân>` vào argv wrapper (R:779). Wrapper
   dùng nó trong hàm hạn dọn W:1161–1163: cutoff gửi đi là `min(lần thu hồi đầu + owner_cleanup_limit_ms, HanRun)` (quy về
   tick), thay vì chỉ `lần thu hồi đầu + owner_cleanup_limit_ms`. Phần trừ 3 giây dự trữ của W:1163 giữ nguyên. Runner vẫn
   tự lấy `min` lần nữa (điểm 3), nên giá trị có hiệu lực luôn là giá trị runner in.
7. **Mọi lần chờ của W lấy phần còn lại.** `Chay-Cong` nhận tham số mới `-HanTuyetDoi <giây>`. Có tham số ấy thì
   `WaitForExit` (W:599) và lần chờ xả (W:618) dùng phần còn lại, không có sàn 1 giây (W:616). W dùng C cho tới khi
   chấp nhận H/D trước H theo §3.1; nếu kiểm tra xong ở H hay muộn hơn thì giữ C. Sau khi chấp nhận, W dùng H tới khi
   quyết định gọi `ket`; lần chờ `ket` có hạn là C (§3.7).
   Phần còn lại `≤ 0` thì không chờ; trạng thái là không quan sát được. Tới hạn mà phán quyết chưa có thì W phán ngay
   (`ĐỎ` trước khi gọi `ket`, `KHÔNG ĐO ĐƯỢC` sau khi gọi). Lần chờ kiểm đã giết (W:605) và `tam-dung` chạy như việc nền,
   ghi kết quả vào nhật ký, không đổi phán quyết.
8. **Vai của D.** Chỉ khi hoàn tất kiểm tra và chấp nhận H/D trước H theo §3.1, W mới dựa vào khoảng dự trữ D.
   Nếu kiểm tra chưa đạt hoặc hoàn tất ở H hay muộn hơn, W giữ C và không bảo đảm còn D (t42, t43, t56). Giá trị D
   đủ trên máy thật thuộc `wp1685-tach-b`; packet này chỉ kiểm mã tôn trọng D.
9. **Ví dụ.** C = 100 s, D = 5 s. Wrapper bắt đầu dọn ở giây 80: nó gửi `min(80 + 10, 95) = 90`, runner chốt
   `min(90, 80 + 10, 95) = 90`, H = 90, và `confirm`, `chot`, `xac` phải xong trước giây 90 (H t76). Dọn ở giây 92: gửi
   `min(102, 95) = 95`; bỏ `min` thì là 102 (H t70, `m-W-7`). Với dọn ở 92 và cửa trả 3 giây trước cutoff, đường release
   không còn thời gian, nên t70 chỉ kiểm cutoff gửi đi, không đòi `ĐẠT`.
10. **Nhiều lần khởi động.** `boot_id` khác giữa các mục của một run là `chan`.

### 3. Chuỗi của W: quan sát trước H, quyết định ghi bằng `ket` (W1, X1, BB3, S4)

W dùng hạn chờ theo §2.7 và §3.1. W không đọc sổ. W đọc stdout và stderr của mỗi lệnh theo từng dòng khi dòng tới,
không đợi lệnh thoát, và ghi vào nhật ký của nó,
theo tick của counter, mỗi lần: khởi lệnh, đọc một dòng (tick đọc), thấy lệnh thoát, xả xong, dựng `bien_nhan` hay
`bien_nhan_cuoi`. Ký hiệu `n` là `seq` của `available` mà dòng `confirm` báo.

1. **`run --C --run`.**
   - Dòng admission: `parser admission: run <run>; C <C>; D <D>; profile <key>; approval <digest>`.
   - Dòng cuối: `parser profile: settling — <outcome>; C <C>; D <D>; run <run>; H <H>; quyet_luc <giây>`, hay dòng
     `khong-khoe` của mục 2 điểm 5, hay dòng từ chối `parser admission: backend_unqualified — <thông điệp>` của mục 4.
    - Nhận nhánh từ chối đúng grammar và rc 4 theo bảng ưu tiên bước 7. Trên đường khỏe, W kiểm cả hai dòng đúng dạng,
      cùng `run` và C của W, D khớp nhau, outcome thuộc `HEALTHY`, `H ≤ C − D < C` và phần W của W-settle.
      Sau khi mọi phép kiểm hai dòng đều đạt, W đọc counter hiện có: chỉ chấp nhận H/D nếu lúc đó còn trước H.
      Nếu lúc đó bằng hoặc sau H, W giữ hạn C, không bảo đảm khoảng dự trữ D và không gọi `confirm`. Kể cả khi đã
      chấp nhận H/D, W chỉ gọi `confirm` nếu `run` thoát rc 0 và xả xong trước H. Runner kiểm mốc `inflight.luc`
      và các trường sổ dưới khóa theo §1.7.
   - Ở packet này W không kiểm bàn giao. `wp1685-ban-giao` chèn bước ấy giữa bước 1 và bước 2 cho `outcome` `published`.
     `ĐẠT` ở packet này vì vậy chưa gồm kiểm bàn giao; không ứng viên nào của packet này land riêng.
2. **`confirm --C --run`.** Dưới khóa: `hop_le(pha = confirm)`; thêm `available`.
   - Dòng: `parser confirm: available; run <run>; C <C>; H <H>; seq <n>; sha256 <h>; profile <key>; approval <digest>`.
   - W đòi rc 0, xả xong, dòng trước H; `run`, `C` bằng giá trị của W; `H` bằng dòng `settling`; `profile`, `approval`
     bằng dòng admission.
3. **`chot`.** W dựng `moc_truoc_chot` là JSON chuẩn hóa các mốc đã quan sát, chứa nguyên dòng `settling` và tick đọc theo W-settle, rồi khởi `chot --C --run --seq <n> --sha <h> --moc <moc_truoc_chot>`.
    - Dưới khóa: `hop_le(pha = chot)`, mục cuối là `available` đúng seq và SHA. Kiểm các mốc theo bảng, bao gồm tái tạo dòng từ `settling` dưới khóa, kiểm cửa `now() < H` trước khi thêm. Lưu nguyên `moc_truoc_chot` trong `ben`.
   - Dòng: `parser chot: ben; run <run>; C <C>; H <H>; seq <n+1>; sha256 <h'>; id <định danh>; moc <sha256 moc_truoc_chot>`.
   - Lỗi hay quá cửa thì `chot` thêm `suspended` hay `muon` (nếu thêm được) và thoát khác 0.
   - W quyết `chot đạt` khi và chỉ khi: `chot` thoát rc 0, xả xong, dòng kết quả khớp `run`, `C`, `H`, `seq n+1` và `moc`,
     tất cả trước H.
4. **`bien_nhan`, chỉ sau `chot đạt`.** Ghi `run_id`, C, H, SHA-256 mốc và trường `chot` gồm `rc`, `xa`, `dong`, `tick_doc`, `tick_thoat`, `tick_xa`, `tick_dung`, `con_ms`. Mọi trường thời gian theo W-receipt. Dựng sau khi thấy thoát và xả xong (H t77, `m-W-19`).
5. **`xac --C --run --bien-nhan <bien_nhan>`.** Runner tính lại dòng `chot` chuẩn từ `ben`, so `dong`, neo và mốc bằng hàm kiểm tiền tố dưới khóa. Chỉ sau khi đạt mới nối `xac` và `xong` theo mục 1 điểm 5.
   - Dòng thành công: `parser xac: xong; run <run>; C <C>; H <H>; seq <s_xac>; muc <n+1>; xong <s_xac+1>; sau_dau <giây>`.
   - Dòng `muon`: `parser xac: muon; run <run>; C <C>; H <H>`, thoát khác 0.
   - W quyết `xac đạt` khi và chỉ khi, tất cả trước H: `xac` thoát rc 0; hai luồng xả xong; dòng là dòng thành công, khớp
     `run`, `C`, `H`; **`seq = n+2`, `muc = n+1`, `xong = n+3`** (BB3); `sau_dau < H`.
6. **`bien_nhan_cuoi` và `ket`, chỉ sau `xac đạt`.** Ghi trường `xac` cùng các tick theo W-receipt. Khi đủ quan sát,
   đã xả và dựng biên nhận trước H, W quyết định yêu cầu ghi kết thúc bằng cách gọi `ket` đúng một lần. Phán quyết cuối
   của W chỉ có ở bước 7.
7. **Phán quyết theo thứ tự ưu tiên.**

   | Ưu tiên | Điều kiện | Hành động/phán quyết |
   |---|---|---|
   | 1 | `run` có đúng dòng `backend_unqualified`, RC 4 và đã xả trước C | Kết thúc `KHÔNG ĐO ĐƯỢC`, RC 4 nếu không cổng nào đỏ. Không khởi `confirm`, không `tam-dung`. |
   | 2 | Chưa gọi `ket`, bước 1–5 thất bại hoặc quá cửa | `ĐỎ`, không chạy bước kế. Xử lý cây tiến trình nền; có `tam-dung` nếu `run` đã khởi và chưa có `khong-khoe` hợp lệ. Không gửi `tam-dung` cho admission đã từ chối. |
   | 3 | Đã gọi `ket`, trước C có dòng đúng, rc 0, xả xong | `ĐẠT`. |
   | 4 | Đã gọi `ket`, thiếu một điều của hàng 3 tại C hoặc đã xác nhận sai | `KHÔNG ĐO ĐƯỢC` với RC 4 nếu không cổng nào đỏ. Không `tam-dung`. Admission vẫn do §1.7 quyết định theo sổ (G11–G14). |

Hệ quả:

- Mọi admission rơi vào khoảng giữa `inflight` và `ket` của một run thấy mục cuối khác `ket`, nên `chan`.
- `ket` hợp lệ chứng nhận quyết định yêu cầu ghi kết thúc từ các quan sát trước H. W vẫn có thể thiếu xác nhận cuối trước C.
- W chết ở bất kỳ điểm nào trước khi gọi `ket` thì `chan`.
- Sau khi chấp nhận theo §3.1, W dùng H runner đã in và đối chiếu H trên các dòng sau.
- Không có lịch sử nào mở admission khi dấu của `xac` chưa được đọc lại trước H, hay khi W chưa quyết.

### 4. `qualified` trước D, và sáu nguyên nhân từ chối (S10)

1. **`run(forward, launch=None)`.** Giữ tham số `forward` mà R:937 truyền. `launch=None` đọc đường cố định của `lab()`
   (R:163–169); không biến môi trường hay đối số nào của W thay được.
2. **Thứ tự và một trạng thái từ chối (S10).** `run` gọi `qualified()` trước mọi việc khác, kể cả đọc D (mục 2 điểm 2).
   `qualified` từ chối thì runner in đúng một dòng `parser admission: backend_unqualified — <thông điệp của nguyên nhân>`
   (dạng của R:840), không đọc `du_tru_giay`, không tạo hay mở thư mục sổ, và thoát 4 (R:841). W chuyển nguyên dòng ấy
   (W:1139) và đặt cổng parser là `KHÔNG ĐO ĐƯỢC`; RC của W theo W:1450–1466 là 4 khi không cổng nào `ĐỎ`. Đây cũng là
   trạng thái t1 đang nhận (H:319–326: RC 0, hay RC 4 kèm `KHÔNG ĐO ĐƯỢC 1 ` và `parser admission: backend_unqualified`),
   nên t1 giữ nguyên và t37 dùng cùng trạng thái. Không đường nào khác cho từ chối của `qualified`.
3. **Sáu nguyên nhân, mỗi nguyên nhân một thông điệp riêng** (R:189–212):
   - (1) cha của gốc lab không đạt: không tồn tại, hay không chỉ quản trị ghi được như R:159–162;
   - (2) thiếu `launch.json`;
   - (3) có `launch.json` mà thiếu `record.json` hay `digest`;
   - (4) sai HEAD;
   - (5) sai tree;
   - (6) sai build.
4. **Hai lớp kiểm tách rời.**
   - *Lớp tiêm phụ thuộc trong tiến trình*, chỉ ở RT: RT gọi `qualified(launch=<lab tạm>)` và đúng hàm admission sổ khỏe
     mà `run()` dùng, trong cùng tiến trình. Cả sáu nguyên nhân có ca RT ở đây.
    - Đối chứng RT chạy đúng điểm gọi qualification và admission của sáu ca, chỉ sửa một thuộc tính của fixture mỗi lần; mapping đúng và digest trùng thì admission xanh, có thể ghi bởi fixture giả lập. Đọc trạng thái và log để phân biệt các ca âm. t37 chỉ kiểm phủ định qua W tại đường cố định, không khai đối chứng qualification dương cho đường gọi đó.
   - *Lớp W trên nguồn cố định*, ở H t37: W gọi runner thật, runner đọc đúng đường cố định, không fixture nào được tiêm.
5. **t37 chỉ đọc nguồn cố định, không có nhánh `not_run`.** t37 đo trạng thái đường cố định trước khi gọi W, bằng phép
   đọc không hiệu ứng, rồi gọi W:

   | Trạng thái đo được | Kỳ vọng |
   |---|---|
   | cha của gốc lab không tồn tại | dòng từ chối với thông điệp (1); cổng parser `KHÔNG ĐO ĐƯỢC`; RC 4 |
   | cha tồn tại, chỉ quản trị ghi được, không có `launch.json` | dòng từ chối với thông điệp (2); cổng parser `KHÔNG ĐO ĐƯỢC`; RC 4 |
   | cha tồn tại mà danh tính không quản trị ghi được | dòng từ chối với thông điệp (1); cổng parser `KHÔNG ĐO ĐƯỢC`; RC 4 |

   Ở mọi hàng, không tiến trình lab nào khởi, không thư mục sổ nào được tạo, và output không có thông điệp về D. t37 ghi
   trạng thái đo được vào output.

   Trạng thái *có `launch.json`* không thuộc t37 của packet này. Kiểm sơ bộ ở `nghiem_thu` 6 đòi máy chạy manifest không có
   `launch.json` ở đường cố định; có thì kiểm sơ bộ `KHÔNG ĐO ĐƯỢC` và không ứng viên nào được nộp. Ca kiểm trạng thái có
   lab thuộc manifest của `wp1685-tach-b`, với ID do packet ấy đặt theo grammar `t\d+`.

### 5. Loader, lệnh chọn và manifest của RT

1. **RT nạp runner theo đường dẫn.** Dưới `-I`, thư mục của script không nằm trong `sys.path`. Ở đầu RT, trước mọi import
   module cạnh nó, một loader nạp bằng `importlib.util.spec_from_file_location` từ `Path(__file__).resolve().parent`, đăng
   ký vào `sys.modules` đúng tên, rồi mới thực thi module. Phép kiểm: `python -I -B <RT> --chon <một ID>` chạy được từ một
   thư mục làm việc khác thư mục chứa RT, trên cả hai nền.
2. **Lệnh chọn** `python -I -B .claude/dev/packet_loop_parser_runner_test.py --chon <ID,...>`:
   - chỉ chạy đúng các ID ấy, in `ok  <ID>` hay `FAIL  <ID>: <assertion>` mỗi ca, và một dòng cuối nêu tập đã chạy cùng
     SHA-256 của tập theo quy tắc ở điểm 4;
   - ID lạ thì RC 2;
   - ở chế độ này `runner.fixture` và `runner.qualify` bị thay bằng hàm ném lỗi; gọi tới là RC 3;
   - không có `--chon` thì RT chạy toàn bộ như hiện có.
   - Ghi đè nguồn quan sát bằng giá trị giả (RT:15–16) bị bỏ; giá trị giả chỉ vào qua tham số của hàm được thử.
3. **Một quy tắc cho lỗi nạp.** Lỗi import, thiếu API hay lỗi setup không bao giờ tính là đỏ đúng hay mutant bị bắt. Ngoại
   lệ duy nhất là `m-loader-1`, nơi chính lỗi nạp là assertion và có đối chứng bản đúng RC 0. Loader của T và `m-loader-2`
   thuộc `wp1685-che-do-cap`.
4. **Digest của danh sách tên.** Các tên theo thứ tự ghi, mỗi tên theo sau một LF, mã UTF-8, SHA-256.
5. **Lệnh chọn của H** là `-ChiCa <tN>` như hiện có.

## Trả lời từng finding của `dac_ta/1`

Nguồn: verdict https://github.com/ducthangho/tra-luat/issues/1707#issuecomment-7676908125. Dòng dẫn trong verdict thuộc r1;
dòng dẫn dưới đây thuộc bản này. Cách làm mới của năm lớp ghi ở mục sổ xét lại
https://github.com/ducthangho/tra-luat/issues/1707#issuecomment-7676956962.

| ID | Lớp | Trả lời ở |
|---|---|---|
| S4 | `parser-artifact-provisioning` | Xét lại mục 2 điểm 4 và 8. `finish(cleanup_limit, evidence_cutoff)`; `self.cutoff` chỉ đặt lúc chốt H từ request; không request thì `E.cutoff = None` và `judge` trả `unconfirmed`. Lời bảo đảm về D chỉ từ lúc W nhận dòng `settling`; t42, t43, t56 phán ở C mà sổ vẫn `chan`. Ca `tc-cutoff-khong-request`; mutant `m-cut-3`. |
| W1 | `parser-artifact-provisioning` | Xét lại mục 1 điểm 5 và mục 3 bước 6–7. Admission chỉ mở ở `ket`, mục W ghi qua lệnh `ket` sau khi quyết từ các quan sát trước H; `xong` không mở admission. Phản chứng 3.1 rơi vào mục cuối `xong`, `chan`. Không còn hàng phần dư; G13 là sổ khỏe khi W đã quyết mà chưa nhận lại xác nhận, W báo `KHÔNG ĐO ĐƯỢC`, không `tam-dung`. Ca `tc-W-chet-truoc-ket`, `tc-ket-thieu-dau`, `tc-ket-co-dau`, `tc-ket-W-khong-ro`, `tc-ket-treo`, `tc-ket-sai`, `tc-ket-lich-su-sai`, `tc-ket-hai-lan`, `tc-xac-loi-khong-ket`; H t67, t82, t83; mutant `m-ket-1` tới `m-ket-5`, `m-xong-2`, `m-W-23`, `m-W-24`, `m-W-28`. |
| W2 | `parser-artifact-provisioning` | Xét lại mục 1 điểm 7. `tam-dung` xét theo thứ tự: sổ không hợp lệ về cấu trúc thì `da-chan`; hợp lệ mà R không phải run cuối thì `khong-them`; R là run cuối thì `suspended`. Phản chứng `KHOI RUN(r1) RUN(r2)` rơi vào nhánh 2 và không phát sinh từ W. Ca `tc-tam-dung-run-cu-hop-le`; mutant `m-tam-1`, `m-tam-2`. |
| AA2 | `parser-artifact-provisioning` | Xét lại mục 1 điểm 3 (lược đồ theo `kind`, `operator` và `xac[operator]` cấm trường run) và điểm 8 (cấp tiếp đòi đủ năm điều, gồm `max seq ≥ incident`). Ca `tc-cap-tiep-so-quay-lui`, `tc-luoc-do-operator`; mutant `m-cap-9`, `m-luoc-1`. |
| BB1 | `parser-artifact-provisioning` | Xét lại mục 1 điểm 1 và 8. `so_key` bỏ `approval`, nên thư mục sổ và `khoa` giữ qua mọi thế hệ; `cap --do` tạo `khoa` trước khi đo `so_id`; record dựng sau đo, auditor độc lập xác nhận, chủ kho duyệt digest, operator cài dưới cùng khóa. Ca `tc-so-key-on-dinh`; mutant `m-key-1`. |
| BB2 | `parser-artifact-provisioning` | Xét lại mục 1 điểm 7, bảng ràng buộc E áp ở mọi pha mà dãy có `settling`: vai wrapper theo nền, `inflight.luc ≤ E.exit_at ≤ quyet_luc`, mọi mốc quan sát trong `[inflight.luc, H)` và không giảm. Ca `tc-E-binding` (mười hai biến thể, gồm ba phản chứng của mục 3.2), `tc-E-binding-pha`; mutant `m-hl-8`, `m-hl-9`, `m-hl-10`, `m-hl-11`. |
| BB3 | `parser-artifact-provisioning` | Xét lại mục 3 bước 1 và 5: `D` của `settling` bằng `D` của admission; `seq = n+2`, `muc = n+1`, `xong = n+3`; xả xong của `xac`. H t46 thêm biến thể 6–10, mỗi biến thể sai đúng một trường; mutant `m-W-25`, `m-W-26`, `m-W-27`. |
| S10 | `bang-chung-nghiem-thu` | Xét lại mục 4 điểm 2 và 5. Từ chối của `qualified` là `KHÔNG ĐO ĐƯỢC`, RC 4, đúng kỳ vọng t1 (H:319–326) và W:1450–1466. t37 không còn nhánh `not_run`; trạng thái có lab ra khỏi manifest chạy, kiểm sơ bộ đòi máy không có `launch.json`. Manifest chạy tách khỏi danh mục kiểm tĩnh (`nghiem_thu` 5). |
| T3 | `bang-chung-nghiem-thu` | `nghiem_thu` 4. `m-ben-5`: `tc-chot-qua-cua` đòi không có tên `ben` nào của run. `m-dau-2`: `tc-ket-thieu-dau` (đủ byte, không dấu) với đối chứng `tc-ket-co-dau`. `m-W-19`: W đọc dòng khi tới; t77 đòi tick đọc 30 s nhỏ hơn tick thoát 40 s ở đối chứng, và tick dựng `bien_nhan` không nhỏ hơn tick thoát. `m-cap-1`: `tc-cap-tiep` đòi đúng hai mục mới và admission khỏe. `m-W-20`, `m-W-21`: thêm t80, t81 với RC 0. `m-loader-1`: ngoại lệ dẫn ngay ở tiền đề bảng mutant. |
| BB4 | `bang-chung-nghiem-thu` | Xét lại mục 1 điểm 5: một bảng G1–G14 sinh kỳ vọng cho ca RT và H. `tc-dong-ho-nhay` nay đòi: không mục nào được đặt dấu sau một phép so trước dấu thất bại (khớp `tc-ben-dau-sau-cua`). t46 biến thể 5 và 7–10 gọi `xac`, biến thể 6 dừng ở bước 1; quy tắc gọi `xac` ở `nghiem_thu` 3 liệt kê chúng. Ngoại lệ `tam-dung` của t79, t81 nêu ở mục 3 bước 7. Kiểm tĩnh đọc trực tiếp 23 tên `R.CASES` (R:859) bằng AST của R. |
| X7 | `luat-dung` | `luat_dung`: bỏ câu chép nhánh của r1 dòng 1198 ("Gặp dừng cứng thì chỉ có tách, dù trần còn"). Mỗi gạch đầu dòng nay chỉ dẫn mục của ADR hay Protocol; E1–E5 dẫn danh mục của ADR-0067 kèm dữ liệu riêng của packet, không chép điều kiện nhánh nào. |
| BB5 | `tran-kich-thuoc` | `write_set`: mọi phép quyết định trần dùng `git diff --numstat 0587d3c5 <ứng viên>`; diff từ `040977f5` chỉ kiểm phạm vi. Dẫn đủ ba phép của ADR-0053:54–58. `nghiem_thu` 6 theo cùng phép. |
| BB6 | `neo-dac-ta` | `Hint vá`: hai hàng fixture H:1990 dùng chung điểm gọi H:2037; truyền `-HanRun` ở điểm gọi. Mọi dẫn dòng mã của bản này đã chạy qua bộ kiểm dẫn trên blob `040977f5` trước khi nộp (`chua_do_duoc`). |
| BB7 | `luat-dung` | `Thi công`: dẫn `P:` đổi trên `master` thì đọc lại P, ghi sai khác và ảnh hưởng; chỉ hỏi E3 khi chỉ ra quyết định đã ghi của chủ kho bị đảo và hậu quả nếu đi tiếp. |

Finding nhận từ `dac_ta/3` của `wp1685-tach-d` đã được `dac_ta/1` đối chiếu: X1, AA1, X2, Y7 `ĐÃ VÁ THẬT`, thiết kế giữ
nguyên ở bản này; S4, W1, W2, AA2, S10, T3, X7 nằm trong bảng trên. Finding và hàng mutant chuyển packet, không trả lời ở
đây:

- `wp1685-ban-giao`: Y2; `m-id-3`, `m-id-4`.
- `wp1685-che-do-cap`: X5, X6; `m-che-1`, `m-quyen-8` (phần qualification native), `m-loader-2`; `m-f4-*`. Phần của
  `m-quyen-8` ở lại packet này: đặt `+i` thất bại không mở admission (`tc-dat-i-loi`, `m-quyen-13`).

## Thi công

Đề xuất đổi vai cho #1707 dựa trên bản r3 đã duyệt SHA-256 `aca4fce3f1608b316316a69e194b47035df53ee5e4eeb4a5d96135ec8ca42ca4` (ghi hộ 7695340855). Bản nháp đổi vai `4e1e774d00a4aec6bd9f5e0ba2067aef4dbd540d645bec2524a9d433a10a409e` từng mang nhãn r4; đó là số đời bản nháp, chưa có lượt review đặc tả chính thức. Bản trình này là ứng viên r3, chờ review chính thức và tái neo băm; chưa cấp quyền ghi.
Quyết định của chủ kho, ghi hộ ở https://github.com/ducthangho/tra-luat/issues/1699#issuecomment-7675757883:

- E5 *"Giữ miễn trừ"*: giữ miễn INV-01, Protocol §8:777–790, ADR-0041 (ghi hộ 7672319798 cho `wp1685-tach-c`) và INV-27
  (ghi hộ 7673189704 cho `wp1685-tach-d`). Phiên đọc rằng các miễn ấy áp cho packet này vì đây là phần việc còn lại của
  chính `wp1685` theo Q3 mục 2. Chủ kho xác nhận hay sửa cách đọc ấy khi duyệt băm bản này (E5). Sửa thì phần không được
  xác nhận áp luật đầy đủ, và phân vai đi theo đúng lời sửa của chủ kho ở lần duyệt ấy.
- Phần còn lại của §8:798–807 vẫn áp (X2). Phép so trần 30% chỉ áp cho lời gọi Codex ở vai executor; vòng này không có vai ấy. Codex review vẫn được hạch toán theo trần review.
  - **Ngân sách Executor.** Chủ kho xác nhận `N_E` của Mission thi công ở E5, cùng lần duyệt băm. Thiếu `N_E` thì không vòng nào được cấp.
  - **Reservation.** Cùng lúc, mission còn đủ lời gọi agent cho hai executor của vòng cộng một lượt review mã.
  - **Thiếu một điều thì dừng cấp vòng ấy.** Người niêm ghi hàng sổ, không khởi executor nào, và hỏi chủ kho theo E2.
    Phương án một executor chỉ có khi chủ kho cấp bằng quyết định E5 mới, nêu vòng và executor.
- Hai executor chạy song song trên hai checkout và hai nhánh cục bộ riêng. Phạm vi đề xuất của mỗi quyền ghi là bốn tệp nhãn sửa trong `write_set`, chỉ trong checkout và ref riêng ghi ở bảng vai, khởi từ continuation base của packet. Mười tệp nhãn giữ đối chiếu blob/mode với `040977f5`.
  Quyền của hai executor không bao gồm nhánh lease hay ref của bên kia. Người niêm là writer duy nhất của nhánh lease và chỉ niêm đúng cây của một executor, không ghép hunk.
- Không miễn luật nào khác, không cấp lease, không merge, không thu hồi. Assurance đích là `human_audited`; audit nằm trước
  land ở `wp1685-tach-b`.

| Vai | provider / model_family / surface / transport (P:97–132) | model yêu cầu | Quyền |
|---|---|---|---|
| Executor A | `google_antigravity / gemini / antigravity / machine/local` | `gemini-4-neon-xhigh` (tuyến đề xuất, cần xác minh trước khi giao) | sửa riêng checkout và nhánh cục bộ `x-a` |
| Executor B | `claude / claude / claude_code / machine/local` | Opus 5.5, effort `high` | sửa riêng checkout và nhánh cục bộ `x-b` |
| Reviewer mã | `codex / openai / codex_cli / machine` | `gpt-6.3-astra`, effort `xhigh` | chỉ đọc, phiên độc lập mới mỗi lượt, kèm hint patch |
| Reviewer đặc tả | `codex / openai / codex_cli / machine` | `gpt-6.3-astra`, effort `xhigh` | chỉ đọc |
| Người niêm | `claude / claude / claude_code / machine/local`, phiên giữ lease | — | soạn prompt và hint bằng lời của mình; chọn, dựng, niêm, đẩy ứng viên lên nhánh lease |

- **Danh tính trong state (Y4).** `packet_loop.py` giữ một executor và một reviewer cho mỗi packet (P:804–815, P:1052) và
  đòi danh tính lease bằng danh tính state (P:2867–2869).
  - `init` ghi executor là người niêm `claude / claude / claude_code / machine/local`; lease nêu đúng danh tính ấy.
  - `init` nhận tường minh `--review-rounds-limit 5 --codex-review-calls-limit 5` (cờ P:8334–8335), theo mục *Hiệu lực và
    chuyển tiếp* của ADR-0069. Người niêm đọc lại state ngay sau `init` và ghi hai trần vào biên nhận vòng 1; lệch thì dừng
    trước vòng 1. Trần lời gọi đặc tả và trần revision không có trên state; chúng nằm ở sổ lời gọi (`chua_do_duoc`).
  - State ghi đủ danh tính reviewer `codex / openai / codex_cli / machine` theo P:118 và P:809. Biên nhận xác minh họ model thực của reviewer khác họ model của executor tạo đúng cây được chọn, theo §8.
  - Mỗi commit niêm mang trailer `Executor-Thuc: <A|B> <provider>/<model thực> vòng <n>`; biên nhận lượt review mang bảng
    nguồn hunk nêu executor thật của từng hunk.
  - Lời gọi review đặc tả không ghi vào state; nó là lượt `dac_ta` trong sổ ADR-0069.
  - Các dẫn `P:` theo `040977f5`. Lúc xin lease, người niêm đọc lại chúng trên `master` khi ấy (PR #1702 đã sửa P), ghi
    sai khác và ảnh hưởng của từng chỗ đổi vào nhật ký đo, và làm theo P hiện hành. Chỉ hỏi E3 khi chỉ ra được một quyết
    định đã ghi của chủ kho bị P hiện hành đảo, kèm hậu quả nếu đi tiếp (BB7).
- **Lease và quyền đẩy (Y5).** Lease là quyết định E5 riêng của chủ kho (ADR-0067 QĐ5), tách khỏi lần duyệt băm; ủy quyền
  thường trực không cấp được nó. `#1619` g4 đã xong (PR #1702 merge 16:11:49Z), nên không còn điều kiện thứ tự nào trước khi
  xin lease ngoài lần duyệt băm.
- **Cổng trước lần đẩy duy nhất (Y5).** Theo ADR-0060 M5 và M12 và Protocol §12, người niêm đẩy ứng viên lên nhánh lease
  đúng một lần, và chỉ khi đủ, trên exact SHA ấy:
  - lượt review mã ngoại tuyến cuối `approve`;
  - `python scripts/tl.py --selftest` đạt N/N;
  - các cổng của `nghiem_thu` 6;
   - CC4-diff và CC4-sach trong bảng `write_set`;
  - `git ls-remote` của nhánh lease khớp tip đã ghi, hạn tuyệt đối trên tip lease còn, và reservation gate của write set
    còn hiệu lực.

  Thiếu một điều thì không đẩy. Lần đẩy thêm chỉ để sửa CI, mỗi lần qua lại cùng cổng và ghi mục sổ `push_them`. Executor
  không chạm ref lease nào.
- **Vòng thi công.** Mỗi vòng hai executor chạy song song. Vòng 1 dựng từ continuation base; vòng sau dựng từ tip nhánh
  của chính executor ấy. Mỗi bên dựng ứng viên đủ 4 tệp sửa và để nguyên 10 tệp giữ. Không executor nào thấy cây, output
  hay nhật ký của bên kia.
- **Chọn ứng viên.** Cây nộp review là đúng cây tip `x-a` hay `x-b` của vòng ấy. Tiêu chí ghi trước khi xem kết quả: kiểm
  sơ bộ `nghiem_thu` 6 xanh và trong trần theo phép đo từ baseline ở `write_set`; ít finding tự kiểm hơn; hòa thì chọn diff
  nhỏ hơn.
- **Review mã.** Reviewer nhận exact commit, tree và bundle trên checkout riêng chỉ đọc. Executor và reviewer xử lý theo lớp lỗi, ưu tiên P1, giữ ID và đối chiếu từng finding để truy vết theo ADR-0068/0069.
  Mọi lượt có bảng lớp, đối chiếu bốn nhãn và tệp `verdict_lop.v1` theo Q5. Hint patch của reviewer là tệp diff riêng ngoài cây, theo giới hạn patch ở dưới.
- **`state_finding_id` (Z3).** Chốt `blocked_same_failure` của ADR-0043 chạm trước trên đường state, và `--finding-id`
  của `record-review` chỉ nhận slug chữ thường kebab-case (P:247, P:1242–1250), không suy ID từ mô tả. Vì vậy:
  - reviewer mã khai trong biên nhận lượt cột `state_finding_id` cho mỗi finding: một slug đúng grammar ấy, ổn định giữa
    các lượt cho cùng một lỗi, kèm bảng nối một-một với ID nguồn;
  - ID nguồn giữ nguyên trong `verdict_lop.v1` và bảng lớp; `record-review` chỉ nhận slug reviewer đã khai, cùng provider
    reviewer theo P:1193–1198. Người niêm không tự đặt hay sửa slug;
  - biên nhận thiếu cột ấy, có slug sai grammar, hay bảng nối không một-một thì lượt ấy chưa ghi được state; người niêm trả
    biên nhận về reviewer, không ghi gì.
- **Giới hạn patch và nguồn hint (§7–8, T1).**
  - Theo §8:709–721, nội dung code chỉ được đi từ hint patch sang cây ở phần test thuần hay tooling đủ điều kiện, và luôn
    qua hint người niêm viết lại. Mã authority (R, W) chỉ nhận mô tả hướng, không nhận dòng mã nào.
  - Mỗi hint có bản ghi `hint_provenance` đúng bốn khóa của Protocol §7:526–531: `finding_id`, `reviewer`, `paths`,
    `da_tai_dan_xuat`. SHA-256 tệp hint patch, SHA-256 văn bản hint, executor nhận và vòng nằm trong biên nhận vòng.
  - Mỗi hint patch chuyển cho executor mang nguyên văn nhãn của §8:712: *"chưa chạy trên cây thật — executor tự áp, tự
    đo, tự chịu trách nhiệm commit"*.
- **Lưu đầu vào tái kiểm được.** Mỗi vòng lưu vào thư mục chứng cứ ngoài mọi cây, kèm SHA-256: nguyên văn prompt, hint và
  hint patch; checkout đầu vào (commit và tree); toàn bộ diff của từng executor; nhật ký phiên với model thực phục vụ;
  commit của từng executor.
- **Gán nguồn từng hunk.** Với ứng viên được chọn, mỗi hunk so với nền `040977f5` được gán commit, vòng và executor sinh
  ra nó, truy theo lịch sử nhánh của chính executor ấy.
- **So nguồn bằng cửa sổ token xuyên dòng (T1).**
  - Mỗi tệp tách token bằng bộ tách của ngôn ngữ: `tokenize` cho Python, `[System.Management.Automation.PSParser]` cho
    PowerShell. Bỏ token xuống dòng, thụt lề và chú thích, nối thành một dãy cho cả tệp.
  - Mỗi đoạn thêm của ứng viên chia thành cửa sổ 5 token liên tiếp, hay cả đoạn nếu ngắn hơn 5. Đoạn nguồn ngắn hơn 5
    token so như một dãy con liên tiếp của dãy token thêm của ứng viên, ở cả ba mức.
  - Ba nguồn: (a) mọi đoạn thêm của executor kia ở mọi vòng; (b) hint patch của reviewer; (c) mọi hint của người niêm.
  - Ba mức: nguyên token; bỏ khác biệt chuỗi trích dẫn và số; đổi mọi định danh thành ký hiệu chung.
  - Cửa sổ trùng ở mức nào cũng gắn cờ. Người niêm ghi lý do có chứng cứ (token có ở nền tại vị trí X, câu trong đặc tả hay
    hint tại vị trí Y, hay token tầm thường, nêu cụ thể). Không ghi được thì không niêm vòng đó.
  - Đối chứng một, chạy trước mỗi lần dùng: nguồn `if late: return 4` một dòng, ứng viên cùng câu tách hai dòng. Cả ba mức
    phải gắn cờ; mức ba còn phải gắn cờ khi đổi `late` thành `tre`.
  - Đối chứng hai, cho đoạn ngắn: hint `return 4`, ứng viên thêm `if bad: return 4`. Cả ba mức phải gắn cờ.
  - Đối chứng không gắn cờ thì bộ so vô hiệu, vòng không niêm. Bộ so là căn cứ gắn cờ, không phải căn cứ duy nhất của
    audit; bảng nguồn hunk, bảng cờ và kết quả đối chứng nộp kèm lượt review làm đầu vào audit của chủ kho.
- **Model thực.** Model thực của từng lời gọi đọc từ nhật ký phiên. Khác model yêu cầu thì lời gọi bị loại và vẫn hạch
  toán. Model yêu cầu bị từ chối là E2.
- **Hạch toán lịch sử Mission 3 của ADR-0029.** Mission mở 16:13:17Z và chạy tới 22:13:17Z, với 30 lời gọi agent, 2 worker, 360
  phút và 20 packet.
  - Mỗi lời gọi của executor, reviewer mã và reviewer đặc tả là một lần gọi agent. Hai executor là hai worker đồng thời;
    reviewer chạy sau khi cả hai xong.
  - Phiên điều khiển có hàng riêng trong sổ (ADR-0029:10–11): số invocation, số phút, nguồn đo. Phần không đo được ghi
    `KHONG_DO_DUOC`, không bỏ trống và không ước lượng.
  - Sổ có ba dòng tổng: tổng đã xác minh; số hàng `KHONG_DO_DUOC`; phần còn lại của trần. Phần còn lại chỉ tính khi mọi
    hàng đã xác minh; còn hàng `KHONG_DO_DUOC` thì phần còn lại ghi `KHONG_DO_DUOC`, không suy từ riêng các lượt review.
    Thứ tự một lời gọi reviewer (lời gọi thứ mấy của reviewer) không phải tổng invocation mission.
  - Trước mỗi lời gọi, người niêm ghi một hàng sổ. `dac_ta/2` của r2 là lời gọi reviewer thứ hai của Mission 3; lời gọi
    thứ nhất là `dac_ta/1` của r1.
  - Hết mission mà còn việc là E2.

## Hint vá cho executor

Dòng dẫn theo `040977f5`. Ký hiệu tệp: R runner; RT runner test; W `chay-cong-windows.ps1`; H `chay-cong-windows_test.ps1`;
P `.claude/dev/packet_loop.py`; S `.claude/dev/packet_loop_markdown_stage.py`. Hint là hướng. Executor đi khác thì ghi lý do cơ chế theo ADR-0068 Q1 mục 5.

| Finding | Chỗ sửa | Hint |
|---|---|---|
| S4 | R:49–51, 578, 623, 710–712, 779, 793, 802–803, 811–813, 825, 836–838, 846; W:585–640, 1124–1165 | Mục 2. R:838 dùng `C − D` thay `now() + run_seconds`; D đọc từ cấu hình `qualified` trả. R:802–803 chốt H một lần với `min` ba vế, và đó là chỗ duy nhất đặt `self.cutoff`. R:710–712 và R:825: `finish(cleanup_limit, evidence_cutoff)`, không gán `self.cutoff`. R:578 và R:623 giữ. Nhánh không khỏe: không `settling`, `suspended`, RC 5. W: đưa công thức C lên trước lần khởi runner; `Chay-Cong -HanTuyetDoi` thay W:599, 605, 616–618; W:1161–1163 lấy `min` với `-HanRun`. |
| W1, W2, X1, AA1, AA2, BB1, BB2 | R:56–58, 188, 193–194, 213–268, 247–249, 825, 833–850 | Mục 1. `Arbiter` (state.json) thay bằng sổ: `them_muc`, `hop_le`, `admit`, `confirm`, `chot`, `xac` (kèm `xong`), `ket`, `tam-dung`, `cap --do`, `cap --ban`. Lệnh CLI mới cạnh `confirm` (R:848). `so_key` là `digest` của `seen` (R:188) bỏ `approval`. `hop_le` giữ kiểm bộ định danh của R:247–249 ngoài `judge`, và thêm ràng buộc E của mục 1 điểm 7. `them_muc` giữ `h_tao` tới bước cuối. |
| W1, X1, BB3 (W) | W:546–640, 1124–1165, 1450–1466 | Mục 3: chuỗi `run` → `confirm` → `chot` → `bien_nhan` → `xac` → `bien_nhan_cuoi` → `ket`; đọc dòng khi tới, đối chiếu từng dòng gồm `D`, `seq`, `muc`, `xong`; dọn và `tam-dung` là việc nền, không sau `ket`; sau `ket` chỉ có `ĐẠT` hay `KHÔNG ĐO ĐƯỢC`; ghi tick vào nhật ký. W không đọc sổ. |
| S10 | R:163–169, 189–212, 836–841, 937; W:1139, 1450–1466 | Mục 4. `run(forward, launch=None)`; sáu thông điệp, đều trong dòng `backend_unqualified` RC 4; không đọc D trước `qualified`. W đặt cổng parser `KHÔNG ĐO ĐƯỢC`. |
| T3 (RT) | RT:1–16, 100–125, 185–225 | Mục 5. Loader theo đường dẫn; `--chon`; bỏ ghi đè RT:15–16. |
| T3, BB6 (H) | H:319–326, 1990, 2037, 2118–2138 | `nghiem_thu` 3. Bỏ phần caller của t38 (H:2118–2138, regex và `confirm` cũ), thay bằng t41–t83. Hai hàng fixture H:1990 dùng chung điểm gọi H:2037; truyền `-HanRun` ở điểm gọi ấy. t1 (H:319–326) giữ nguyên. |

## muc_tieu

Chú giải: M là mục tiêu mã, T là mục tiêu test. Mỗi mục là một đường dẫn.

1. M — `.claude/dev/packet_loop_parser_runner.py`:
   - sổ khỏe theo xét lại mục 1: `so_key` bỏ `approval`; `them_muc` một handle tạo, lược đồ theo `kind`; `hop_le` theo vai
     và pha, ràng buộc E ở mọi pha có `settling`; `xac` kèm `xong`; `ket`; `tam-dung` ba kết quả theo thứ tự; `cap --do`
     và `cap --ban` hai nhánh;
   - mục 2: `run --C --run`, D từ `launch.json`, hạn run `C − D`, H một lần và là chỗ duy nhất đặt `self.cutoff`,
     `finish(cleanup_limit, evidence_cutoff)`, nhánh `khong-khoe`, `-HanRun` cho wrapper;
   - mục 4: `run(forward, launch=None)`, sáu nguyên nhân từ chối trong dòng `backend_unqualified` RC 4, D sau `qualified`;
   - lệnh `cap`, `confirm`, `chot`, `xac`, `ket`, `tam-dung`.
2. M — `.claude/dev/chay-cong-windows.ps1`:
   - định C và run trước khi khởi runner, truyền nguyên giá trị, không truyền D;
   - `Chay-Cong -HanTuyetDoi`; đọc dòng khi tới, ghi tick đọc; không chờ sau hạn; dọn và `tam-dung` là việc nền;
   - wrapper nhận `-HanRun`, cutoff gửi đi `min(…, HanRun)`;
   - lấy H từ dòng `settling`; chuỗi `run` → `confirm` → `chot` → `bien_nhan` → `xac` → `bien_nhan_cuoi` → `ket`, đối
     chiếu mọi dòng gồm `D`, `seq`, `muc`, `xong`; phán quyết theo mục 3 bước 7; tick vào nhật ký;
   - từ chối của `qualified` là `KHÔNG ĐO ĐƯỢC`;
   - không đọc sổ; giữ ba dòng biên nhận R:829–831.
3. T — `.claude/dev/packet_loop_parser_runner_test.py`: loader theo đường dẫn; `--chon`; các ca `tc-*` ở `nghiem_thu` 2 và
   5.
4. T — `.claude/dev/chay-cong-windows_test.ps1`: t37, t41–t47, t55–t58, t65–t67, t70–t73, t76–t83 theo `nghiem_thu` 3;
   phần caller của t38 thay bằng các ca ấy; điểm gọi H:2037 của hai hàng fixture H:1990 truyền `-HanRun`.

## nghiem_thu

Mỗi mục ghi: lệnh; interpreter (đường dẫn, phiên bản, `import yaml` được hay không); cây chạy, RC, ID ca; SHA-256
output. Lỗi import, thiếu API hay lỗi setup không bao giờ tính là đỏ đúng (xét lại mục 5 điểm 3).

1. **Cây thử và bộ điều khiển ngoài sản phẩm.** Hai checkout sạch dựng ngoài checkout của lease và ngoài hai checkout
   executor: A là `040977f5`, B là ứng viên. Không đè tệp nào lên cây nào.
   - `git status --porcelain` rỗng trên cả hai, trước và sau mỗi lần chạy. HEAD và tree ghi lại.
   - Bộ điều khiển nằm ngoài mọi cây Git: thư mục chứng cứ của lượt, SHA-256 từng tệp nộp cho reviewer.
   - Mutant chạy trên bản sao tạm của B, mỗi mutant một bản sao. Không sửa B.
   - Mỗi ca âm có đối chứng dương cùng đường gọi, cùng fixture, xanh trên cây ấy. Đối chứng đỏ thì ca âm vô hiệu. Với t37 áp đúng giới hạn mục 4 và đối chứng RT; không dùng RC 4 để tính nghiệm thu dương.
   - Ca kế thừa của RT nào chạm `Arbiter` hay `state.json` thì executor sửa thân ca theo sổ khỏe và giữ nguyên tên; danh
     mục kế thừa kiểm ở mục 5.
2. **Sổ khỏe, chứng nhận và thời gian, trong RT (mục tiêu 1, 3).** Bộ giả lập gồm ba phần:
   - lớp hệ thống tệp giả lập: tách lúc gọi, lúc thấy được tên, lúc bền và kết quả trả về của từng thao tác; giả lập ACL
     Windows (gồm quyền của handle đã mở so với lần mở sau) và cờ POSIX cùng `errno`; ghi nhật ký mọi lời gọi (khóa, liệt
     kê, tạo, ghi, `fsync`, đặt và đọc dấu, đổi tên, xóa, mở với quyền nào, đóng, kèm handle);
   - định danh đối tượng giả lập, đổi khi đối tượng được tạo lại, giữ nguyên khi chỉ bỏ tên;
   - đồng hồ đơn điệu giả lập, đứng, nhảy hay qua một mốc giữa hai lời gọi định trước.

   Lỗi chèn được tại từng ranh giới. Mục chuẩn hóa trong mọi ca có đủ trường thật, dài N byte; N ghi trong output. Mỗi ca
   kết luận admission sau restart giả lập, chỉ từ đĩa. Ký hiệu H = 100 s khi ca không nêu khác.

   - **Ghi (V1).**
     - `tc-ghi-ngan-roi-du`: lần ghi đầu trả 10, lần sau N−10 ⇒ mục hợp lệ, đọc lại đủ N byte.
     - `tc-ghi-ngan-roi-0`: lần ghi sau trả 0 ⇒ `them_muc` ném lỗi; số tên tăng 1 (mục rách); không mục nào khác; `chan`.
     - `tc-ghi-ngan-roi-loi`: lần ghi sau ném lỗi ⇒ như trên.
     - `tc-chet-giua-vong`: tiến trình chết giữa vòng ghi, mục rách còn tên ⇒ `chan`; phục hồi tính `incident` cả mục ấy.
   - **Bền.**
     - `tc-fsync-tep-loi`, `tc-fsync-thu-muc-loi`: `fsync` lỗi khi `confirm` thêm `available` ⇒ `confirm` rc khác 0,
       `available` không dấu (rách), `chan`.
     - `tc-fsync-ben-loi` (G1): `fsync` của `ben` lỗi ⇒ `chot` rc khác 0.
   - **Handle tạo và dấu (AA1, W1).**
     - `tc-dau-tren-handle-tao` (Windows giả lập, ACE của mục từ chối `FILE_WRITE_ATTRIBUTES` cho mọi lần mở sau): đường
       dương. `them_muc` thành công; nhật ký cho thấy lời gọi đặt dấu và flush nhắm đúng handle tạo, handle ấy mở với
       `GENERIC_WRITE | FILE_WRITE_ATTRIBUTES | SYNCHRONIZE`, và không có lần mở mục nào theo tên để ghi hay đặt dấu. POSIX
       giả lập: `FS_IOC_SETFLAGS` trên fd tạo.
     - `tc-dau-dat-muon-windows`: sau khi `h_tao` đóng, một lần mở mục với `FILE_WRITE_ATTRIBUTES` để đặt dấu ⇒ ACL giả lập
       trả `ERROR_ACCESS_DENIED`; mục rách giữ nguyên rách, `chan`.
     - `tc-dau-dong-som`: nhật ký cho thấy đóng `h_doc` đứng sau đọc lại dấu, và đóng `h_tao` đứng sau đóng `h_doc`, là
       lời gọi cuối của `them_muc` trên mục ấy.
     - `tc-dau-thu-tu`: với mọi mục thuộc `kind` có cửa, nhật ký có thứ tự: ghi đủ, `fsync` tệp, `fsync` thư mục, so byte
       qua `h_doc`, đọc đồng hồ so cửa, đặt dấu, flush, đọc lại dấu.
      - `tc-dau-qua-cua-truoc-dau` (G3): nhật ký không có lời gọi đặt dấu đối với chính mục bị chặn; mục chẩn đoán `muon` có dấu riêng nếu ghi được.
     - `tc-dau-chet-truoc-dau`: mục đủ byte, đúng lược đồ, tiến trình chết sau phép so cửa và trước đặt dấu ⇒ rách, `chan`.
     - `tc-doc-lai-lech`: byte đọc qua `h_doc` khác byte đã ghi ⇒ `them_muc` ném lỗi, không đặt dấu, `chan`.
     - `tc-ben-dau-sau-cua` (G2): phép so trước dấu của `ben` đạt ở 99,995 s, dấu xong ở 100,005 s, `chot` sống ⇒ `ben` có dấu;
       lệnh `xac` sau đó: cửa trước dấu thấy qua H, `xac` không dấu, `muon`; `chan`. Không có lịch sử nào trong ca này mở
       admission.
   - **Chứng nhận, `xong`, `ket` và bảng gián đoạn (W1, X1, BB4).** Ca ghi `(Gk)` lấy kỳ vọng từ đúng hàng Gk của bảng ở xét
     lại mục 1 điểm 5, không viết lại kỳ vọng. Mỗi ca ấy dựng trạng thái đĩa rồi restart giả lập; kết quả chỉ đọc từ mục
     cuối, và nhật ký cho thấy admission không đọc gì ngoài đĩa.
     - `tc-ben-khong-xac`: mục cuối `ben` ⇒ `chan`.
     - `tc-operator-khong-xac`: mục cuối `operator` chưa có `xac` ⇒ `chan`.
      - `tc-xac-sai-muc`: dựng RUN đủ bảy mục. Ba biến thể đổi riêng `muc`, `muc_sha256` hoặc `muc_id` của `xac`, tính lại prev, các hash của những mục kế và hai biên nhận từ các mục giả lập. Mọi neo khác đúng. Lý do từ chối là trường chứng nhận bị đổi; đối chứng sửa lại đúng trường, tính lại các neo và admission khỏe.
     - `tc-admission-giua-ben-va-xac`: tiến trình thứ hai gọi admission khi mục cuối là `ben` ⇒ `chan`, "chưa chứng nhận".
     - `tc-xac-loi-rach`: `xac` hỏng trước khi đủ byte ⇒ rách, `chan`.
     - `tc-xac-loi-cua-truoc` (G3): qua H ở phép so trước dấu của `xac`.
     - `tc-xac-loi-khong-xong` (G4).
     - `tc-xac-loi-tam-dung-dat` (G7): `xac` và `xong` ghi xong trước H, dòng kết quả tới bên gọi sau H, `tam-dung` thành
       công.
     - `tc-xac-loi-khong-ket` (G8, thay `tc-xac-loi-du` của r1): như G7 nhưng `tam-dung` lỗi trước khi tạo tên. Đối chứng
       cùng fixture có thêm `ket` hợp lệ thì khỏe; ca chính không có `ket` thì `chan`.
     - `tc-xac-loi-suspended-rach` (G9): hai biến thể, `suspended` rách và `suspended` hợp lệ.
     - `tc-W-chet-truoc-ket` (G10): `xac` và `xong` hợp lệ trước H; bên gọi chết trước khi gọi `ket`. Kèm phản chứng 3.1 của
       `dac_ta/1`: admission thứ hai lấy khóa ở 99,997 s sau `xong` ⇒ `chan`.
      - `tc-ket-thieu-dau` (G11): chết sau khi đủ byte và trước đặt dấu, hoặc lỗi đọc lại khi mục thực sự chưa có dấu.
     - `tc-ket-co-dau` (G12): đường dương. Dòng `parser ket: dat; run <r>; C <C>; H <H>; seq <n+4>; xong <n+3>`, rc 0.
       Biến thể đồng hồ giả lập đã ở 100,5 s khi `ket` chạy ⇒ vẫn hợp lệ; nhật ký không có phép so đồng hồ nào trong
       `them_muc(ket)`.
     - `tc-ket-W-khong-ro` (G13): `ket` hợp lệ trên đĩa; ba biến thể phía gọi: rc khác 0 sau khi ghi, dòng in sai `seq`,
       bên gọi chết trước khi đọc dòng. Kết quả sổ giống nhau ở cả ba.
      - `tc-ket-treo` (G14): tiến trình khác giữ `khoa` tới C nên chưa có tên `ket` tại C. Khi được cho tiếp tục, nếu
        lệnh niêm được `ket` hợp lệ thì admission sau đó theo G13; phán quyết tại C giữ nguyên.
     - `tc-ket-sai`: lệnh `ket` sai đúng một điều, mỗi biến thể một thông điệp ⇒ từ chối, không thêm mục; sổ dựng tay mang
       `ket` với cùng điều sai ⇒ `chan`. Tám biến thể: (1) mục cuối là `xac[W]`, không phải `xong`; (2) mục cuối là `ben`;
       (3) `bien_nhan_cuoi.xac.dong` lệch dòng chuẩn một byte; (4) `dong` là dòng chuẩn của một `xac` khác cùng run (sổ
       dựng tay); (5) `rc` khác 0; (6) `xa` là `false`; (7) `con_ms` bằng 0; (8) `H` khác H của run. Riêng sổ dựng tay
       thêm biến thể (9): `ket.muc` khác `xong` liền trước.
     - `tc-ket-lich-su-sai`: run thứ nhất có `ket` với `bien_nhan_cuoi.xac.dong` lệch, run thứ hai trọn và đúng ⇒ `chan`,
       thông điệp nêu `seq` của `ket` lịch sử.
     - `tc-ket-hai-lan`: run đã có `ket`, lệnh `ket` thứ hai cho cùng run ⇒ từ chối, không thêm mục.
     - `tc-xac-sau-dau-qua-H` (G5): tiến trình sống, dấu đặt và đọc lại xong nhưng `sau_dau = 100,002 ≥ H` ⇒ không `xong`,
       có `muon`, `xac` thoát khác 0 với dòng `muon`.
     - `tc-xong-ghi-sau-H`: `sau_dau = 99,998`, việc ghi `xong` (cả dấu) kết thúc ở 100,010 ⇒ `xong` hợp lệ, `xac` thoát 0,
       admission kế `chan`; sau `ket` hợp lệ thì khỏe. Nhật ký không có phép so đồng hồ nào trong `them_muc(xong)`.
     - `tc-xong-sai`: sổ dựng tay, ba biến thể của `xong` lịch sử: `sau_dau ≥ H`; `H` khác `settling.H`; `muc` khác `xac`
       liền trước ⇒ mỗi biến thể `chan`, thông điệp nêu trường.
     - `tc-xac-hai-lan`: run đã có `xac` và `xong`, lệnh `xac` thứ hai cho cùng run ⇒ từ chối, không thêm mục; sổ dựng tay
       có hai `xac` cho cùng run ⇒ `chan`.
     - `tc-xac-lich-su-sai`: `ket` cuối đúng, một `xac` cũ hơn chứng nhận sai mục ⇒ `chan`.
     - `tc-bien-nhan`: lệnh `xac` với `bien_nhan` sai đúng một điều, mỗi biến thể một thông điệp ⇒ lệnh từ chối, không thêm
       mục; sổ dựng tay mang `xac` với cùng `bien_nhan` ấy ⇒ `chan`. Tám biến thể: (1) thiếu `bien_nhan`; (2) `chot.rc`
       khác 0; (3) `chot.xa` là `false`; (4) `chot.dong` lệch dòng chuẩn một byte; (5) `chot.dong` là dòng chuẩn của một
       `ben` khác cùng run (sổ dựng tay); (6) `con_ms` bằng 0; (7) SHA-256 `moc_truoc_chot` khác SHA-256 của bản lưu trong
       `ben`; (8) `H` khác H của run.
     - `tc-bien-nhan-dung`: đối chứng dương cùng fixture ⇒ `xac` và `xong` thêm được; sau `ket` hợp lệ thì khỏe.
     - `tc-xac-sai-run`: `bien_nhan.dong` là dòng chuẩn đúng của run; chỉ `run_id` hay chỉ `C` của `bien_nhan` sai; hai
       biến thể ⇒ `chan`.
   - **Vai chứng nhận và duy nhất run (X1, W2).**
     - `tc-ben-xac-operator`: `KHOI inflight settling available ben xac[operator]` với `muc` đúng `ben`, kèm `xong` hợp
       lệ cho `xac` ấy ⇒ `chan` ở cả admission và lệnh `xac`; thông điệp nêu vai.
     - `tc-khoi-xac-W`: `operator xac[W]` với `bien_nhan` dựng tay ⇒ `chan`.
     - `tc-run-trung`: hai biến thể. (a) Sổ dựng tay `KHOI RUN(r) RUN(r)`, hai `ben` khác nhau, mỗi `xac`, `xong` và `ket`
       đúng khối của nó ⇒ `chan`, thông điệp nêu `run_id`. (b) `run --run r` khi sổ đã có `RUN(r)` đóng ⇒ từ chối trước
       `inflight`, không thêm mục.
     - `tc-E-binding` (BB2): `judge(E)` trả giá trị thuộc `HEALTHY` nhưng E sai đúng một điều so với bảng E ở xét lại mục 1
       điểm 7 ⇒ ở pha `settle` runner không thêm `settling`; sổ dựng tay mang `settling` với E ấy ⇒ `chan` ở admission.
       Thông điệp nêu trường. Mười hai biến thể: một cho mỗi hàng của bảng (mười hàng; hàng *mọi quan sát* với một mốc
       `at ≥ H`), thêm hai biến thể của hàng ấy: một mốc `at < inflight.luc`, và hai mốc giảm theo thứ tự trong vết. Ba
       biến thể là ba phản chứng 3.2 của `dac_ta/1`: `E.wrapper` là `keeper` (vai khác trong `holders`); `E.exit_at <
       inflight.luc`; quan sát `ready` mang `at > H`. Mỗi biến thể trong ba biến thể ấy in kèm đối chứng: `judge(E)` trên
       cùng E vẫn trả `idle`.
     - `tc-E-binding-pha`: sổ dựng tay có `settling` của run hiện hành mang E với `E.wrapper = keeper`; các lệnh `confirm`,
       `chot`, `xac`, `ket` đặt ở đúng pha của mình (bốn biến thể độ dài) ⇒ mỗi lệnh từ chối, không thêm mục.
   - **Pha và `tam-dung` (W2).**
     - `tc-pha-settle-hien-hanh`: `KHOI RUN(r1) inflight(r2)`, lệnh `run` của r2 tới bước `settle` ⇒ thêm `settling(r2)`;
       biến thể mục cuối là `inflight(r3)` khác r2 ⇒ từ chối.
     - `tc-pha-confirm-hien-hanh`: `KHOI RUN(r1) inflight(r2) settling(r2)` ⇒ `confirm` thêm `available`; đối chứng cho
       thấy vị từ không đòi `xac`, `xong` hay `ket` của run hiện hành.
     - `tc-pha-chot-hien-hanh`: `… available(r2)` ⇒ `chot` thêm `ben`.
     - `tc-pha-xac-hien-hanh`: `… ben(r2)` ⇒ `xac` thêm `xac` và `xong`.
     - `tc-pha-ket-hien-hanh`: `… ben(r2) xac(r2) xong(r2)` ⇒ `ket` thêm `ket`.
     - `tc-pha-lich-su-thieu-xac`: hai biến thể, run trước dừng ở `ben`, và run trước dừng ở `xong` không có `ket`; rồi run
       mới bắt đầu ⇒ `chan` ở cả sáu pha.
     - `tc-pha-sai-do-dai`: `confirm` khi run hiện hành đã tới `available` ⇒ từ chối.
     - `tc-tam-dung-da-chan`: hai biến thể, mục cuối rách; mục cuối rách và R không có trong sổ ⇒ cả hai không thêm, in
       `da-chan`, thoát 0. Biến thể thứ hai kiểm thứ tự: không in `khong-them`.
     - `tc-tam-dung-khong-them`: sổ hợp lệ, R không có trong sổ ⇒ không thêm, in `khong-them`, thoát 0.
     - `tc-tam-dung-run-cu-hop-le`: `KHOI RUN(r1) RUN(r2)` hợp lệ, `tam-dung --run r1` ⇒ không thêm, in `khong-them`, thoát
       0; admission kế khỏe.
     - `tc-tam-dung-sau-xong`: hai biến thể, P dài 6 (tới `xong`) và P dài 7 (tới `ket`, lệnh tay) ⇒ thêm `suspended`, in
       `suspended`, thoát 0; admission kế `chan`.
     - `tc-tam-dung-sau-ben`: mục cuối `ben(R)` ⇒ `suspended`, `chan`.
     - `tc-quyet-luc-lich-su`: sổ có một run trọn bảy mục; đồng hồ nhảy tới hôm sau rồi admission ⇒ khỏe; nhật ký cho thấy
       kiểm `E.cutoff`, `exit_at` của run lịch sử dùng `quyet_luc` đã ghi, không đọc đồng hồ.
     - `tc-quyet-luc-qua-cutoff`: sổ dựng tay có `quyet_luc ≥ settling.H` ⇒ `chan`.
   - **Thứ tự, neo và phục hồi (T2).**
     - `tc-seq-cap-trong-khoa`: với mọi `them_muc`, lần liệt kê cấp `seq` và lần tạo nằm giữa lấy và nhả khóa `khoa`.
     - `tc-incident-bo-vat-thu`: thư mục có vật thử `do-…` ⇒ `seq` và `incident` đúng như không có vật thử.
     - `tc-chi-sai-prev`: chỉ `prev` sai ⇒ `chan`. `tc-chi-sai-prev-id`: tên, `seq`, `prev` và mọi `muc_id` đúng, chỉ
       `prev_id` sai ⇒ `chan`, thông điệp nêu `prev_id`.
     - `tc-goc-chuoi`: mục `incident + 1` đúng `prev = digest pin`, `prev_id = so_id` ⇒ `khoe` sau `xac[operator]`; hai biến
       thể sai `prev` hay `prev_id` của gốc ⇒ `chan`. Nhật ký không có lần mở đối tượng `seq = incident`.
     - `tc-prefix-1-2-ban-sao`: sổ có 1–9 (`operator`, `xac`, một run trọn bảy mục); thay bằng bản sao 1–2 tạo đối tượng
       mới ⇒ mục cuối `xac[operator]` nhưng `prev_id` gãy ⇒ `chan`.
     - `tc-prefix-1-7-ban-sao`: như trên với bản sao 1–7 (mục cuối `xac[W]`, không `xong`) ⇒ `chan`.
     - `tc-prefix-1-8-ban-sao`: như trên với bản sao 1–8 (mục cuối `xong`, không `ket`) ⇒ `chan`.
     - `tc-cat-duoi-co-bao-ve`: bỏ tên mục cuối tại chỗ khi bảo vệ còn ⇒ thao tác bị từ chối, sổ giữ nguyên.
     - `tc-cat-duoi-thieu-bao-ve`: như trên khi cờ hay ACL đã thiếu ⇒ tên mất, nhưng phép kiểm quyền thấy thiếu ⇒ `chan`.
     - `tc-khoi-phuc-thu-muc-khac` ⇒ `so_id` lệch, `chan`. `tc-mat-so-sau-cap-dau` ⇒ `chan`. `tc-so-quay-lui`
       (`max seq < incident`) ⇒ `chan`. `tc-sao-luu-the-he-cu` ⇒ `chan`.
     - `tc-cap-dau`, `tc-phuc-hoi-so-trong`, `tc-phuc-hoi-sau-muc-rach` ⇒ `khoe`, `operator` ở `incident + 1`, `xac[operator]`
       ở `incident + 2`.
     - `tc-phuc-hoi-trong-khoa`: đo lại `max seq` và `so_id`, cài pin, thêm `operator`, thêm `xac` cùng nằm trong một lần giữ
       khóa `khoa`.
     - `tc-record-cai-nguyen-van`: byte pin sau khi cài bằng byte record dự kiến đã duyệt, SHA-256 bằng `digest`.
     - `tc-record-giu-byte` (T3, `m-rec-1`): record ứng viên có một khóa chỉ chủ kho thêm và khoảng trắng không chuẩn sau dấu
       hai chấm; `digest` là SHA-256 của đúng byte ấy ⇒ byte pin bằng byte ứng viên từng byte; chuẩn hóa lại cùng đầu vào cho
       byte khác (đối chứng in hai SHA-256 khác nhau).
     - `tc-record-lech-duoi-khoa`: giữa lúc dựng record và lúc lấy khóa, một mục mới được thêm (hay `so_id` đổi) ⇒ không cài
       pin, không thêm `operator`; nhật ký nêu trường lệch; pin cũ giữ.
     - `tc-operator-chet-giua`: có `operator`, chưa `xac`, chạy lại `cap` ⇒ đi nhánh cấp tiếp, `khoe` sau `operator` thứ hai
       và `xac[operator]`.
     - `tc-run-tron-chuoi`: hai run trọn nối nhau ⇒ `khoe`. `tc-operator-khong-lien-incident` ⇒ `chan`.
   - **Lệnh `cap` (AA2).**
     - `tc-cap-do`: `cap --do` trên đường sổ chưa có ⇒ tạo độc quyền thư mục sổ và `khoa`, in JSON đủ `so_key`, `so_id`,
       `max seq` (0), `the_he`, SHA-256 pin (rỗng); trên sổ có sẵn ⇒ định danh `khoa` giữ nguyên, không tên mục nào mới.
     - `tc-cap-tiep`: pin đã cài khớp `digest`, sau `incident` chỉ có `operator` ⇒ không cài lại pin (byte và định danh pin
       giữ); thêm đúng hai mục, `operator` rồi `xac[operator]`, không mục nào khác; admission kế khỏe.
     - `tc-cap-tiep-so-quay-lui`: pin khớp `digest`, `incident = 8`, sổ chỉ còn tên 1–6 ⇒ in `can the he moi; ly_do
       so-quay-lui`, không ghi gì; admission `chan`.
     - `tc-so-key-on-dinh`: hai thế hệ với `approval` khác nhau, cùng các trường còn lại của `seen` ⇒ cùng `so_key`, cùng
       thư mục sổ và `khoa`; nhánh cài thế hệ mới ghi vào đúng thư mục cũ; nhật ký cho thấy phép tính `so_key` không đọc
       `approval`.
     - `tc-luoc-do-operator`: sổ dựng tay, năm biến thể: `operator` mang thêm một trong `run_id`, `C`, `D`, `boot_id`;
       `xac[operator]` mang `bien_nhan` ⇒ mục sai lược đồ, tức rách, `chan`; thông điệp nêu trường. Biến thể thứ sáu: một
       trường lạ trên `available` ⇒ `chan`.
     - `tc-cap-tiep-sau-run`: pin khớp `digest`, sau `incident` có `KHOI RUN` ⇒ in `can the he moi`, không ghi gì.
     - `tc-cap-digest-lech`, `tc-cap-the-he-sai`, `tc-cap-incident-sai`, `tc-cap-so-id-lech`, `tc-cap-profile-lech`: nhánh
       cài với đúng một giá trị lệch ⇒ không cài, không thêm mục, thoát khác 0, thông điệp nêu giá trị.
     - `tc-xac-operator-khong-cua-H`: sổ chưa có run nào, không có C, D hay H ⇒ `cap` hoàn tất; nhật ký cho thấy `cap` không
       đọc đồng hồ so cửa nào.
   - **Quyền (W3).** Windows giả lập ACL:
     - `tc-muc-mo-ghi-duoc`, `tc-muc-mo-xoa-duoc`, `tc-muc-mo-ea-duoc` ⇒ `chan`, thông điệp nêu quyền;
     - `tc-thu-muc-doi-dacl-duoc`, `tc-thu-muc-xoa-con-duoc` ⇒ `chan`;
     - `tc-thu-muc-chi-them` ⇒ `khoe`; nhật ký có đúng một lần mở thư mục với bit `0x4` trả `ERROR_ACCESS_DENIED`, không lần
       nào với bit `0x2`;
     - `tc-thu-muc-them-con-duoc`: thư mục mở được với `0x4` ⇒ `chan`;
     - mọi handle mở được đóng ngay, không byte nào bị ghi.

     POSIX giả lập cờ và `errno`:
     - `tc-thieu-co-a`, `tc-muc-thieu-co-i` ⇒ `chan`;
     - `tc-vat-thu-unlink-duoc`, `tc-vat-thu-rename-duoc`, `tc-vat-thu-ghi-duoc` ⇒ `chan`, mọi mục giữ byte và định danh;
     - `tc-vat-thu-eacces` ⇒ `chan` với lý do "không tới được cờ";
     - `tc-rename-noreplace`: đích `rename` là tên vật thử mới chưa có, có cờ `RENAME_NOREPLACE`;
     - `tc-vat-thu-con-lai` ⇒ không đổi kết quả; `tc-ten-la` ⇒ `chan`;
     - `tc-dat-i-loi`: `ioctl(FS_IOC_SETFLAGS, +i)` trả `EPERM` vì thiếu `CAP_LINUX_IMMUTABLE` ⇒ `them_muc` ném lỗi, mục
       không dấu, tức rách, admission `chan`.

     Hai nền: `tc-khong-doi-ten`: đường công bố không gọi đổi tên hay xóa; mọi đổi tên hay xóa chỉ nhắm tên vật thử.
   - **Khóa.** `tc-khoa-on-dinh`: mọi lần lấy khóa nhắm cùng định danh của `khoa`, mọi lần đọc quyết định nằm trong khóa.
     `tc-dua-admission`: admission thứ hai thấy mục cuối `inflight`, từ chối.
   - **Binding của run.** `tc-settling-digest-sai`, `tc-settling-judge-khac`, `tc-profile-khac-pin`,
     `tc-approval-khac-pin`, `tc-run-khac`, `tc-C-khac` ⇒ mỗi ca `chan` qua cả năm đường `confirm`, `chot`, `xac`,
     `ket` và admission.
   - **Phía runner của C, D và H (S4, S10).**
     - `tc-C-da-qua` (`C − D ≤ now`), `tc-C-qua-xa` (`C − now > run_seconds`), `tc-D-thieu` (ba biến thể: thiếu khóa,
       `D = 0`, `D < 0`), `tc-run-sai-dang` ⇒ từ chối trước mọi hiệu ứng: không mục nào, không tiến trình nào, thông điệp
       riêng.
     - `tc-D-tu-launch`: `launch.json` có `du_tru_giay = 5` ⇒ `inflight.D = 5`; argv có thêm `--D 7` ⇒ RC 2, không hiệu ứng.
     - `tc-qualified-truoc-D`: lab tạm thiếu `launch.json` ⇒ thông điệp nguyên nhân (2), không thông điệp nào về D; nhật ký
       không đọc `du_tru_giay`.
     - `tc-cua-runner-C-tru-D`: runner khởi chậm 200 ms so với lúc W định C ⇒ mọi cửa của `run` trước cutoff bằng `C − D`;
       ở `C − D + 1 ms` không ghi gì.
     - `tc-H-theo-cutoff`: C = 100, D = 5, cutoff 30 ⇒ `confirm` ở 31 không `available`, có `muon`, `chan`; ở 29 thì
       `available`.
     - `tc-cutoff-runner-min`: C = 100, D = 5, wrapper gửi 104 ở giây 94 ⇒ runner chốt H = 95; dòng `settling` in `H
       95.000000`; `E.cutoff = 95`; request sau (90) không đổi H.
     - `tc-cutoff-khong-request`: lifecycle kết thúc không request cutoff nào, trong khi hạn dọn `min(exited + 10,
       deadline)` vẫn được dùng để dừng cây tiến trình ⇒ `E.cutoff` là `None`; `judge` trả `unconfirmed`; không `settling`;
       `suspended` sau `inflight`; dòng `khong-khoe — unconfirmed`; RC 5.
     - `tc-khong-khoe-suspended`: `judge` trả một `outcome` khác ngoài `HEALTHY` khi có cutoff ⇒ như trên, dòng nêu đúng
       `outcome`.
     - `tc-han-run-wrapper`: argv wrapper runner dựng có `-HanRun` bằng `C − D` với 6 chữ số thập phân.
     - `tc-chot-sai-muc-cuoi` ⇒ không `ben`.
     - `tc-chot-qua-cua`: đồng hồ đã qua H khi `chot` bắt đầu ⇒ nhật ký không có lần tạo tên `ben` nào của run (phép so
       của mục 3 bước 3 chạy trước `them_muc`), có `muon`, `chan`.
     - `tc-chot-qua-cua-sau-fsync`: đồng hồ qua H trong lúc `fsync` của `ben` ⇒ `ben` không dấu, `muon`, `chan`.
     - `tc-xac-qua-cua-sau-fsync`: như trên cho `xac` ⇒ `xac` không dấu, `muon`, `chan`.
     - `tc-xac-C-cong-4` (G6): lệnh `xac` ở C + 4 s.
     - `tc-boot-id-khac` ⇒ `chan`.
     - `tc-dong-ho-dung`, `tc-dong-ho-nhay` (G3): đồng hồ đứng rồi nhảy qua cửa giữa hai lời gọi ⇒ sau phép so trước dấu
        đầu tiên thấy qua cửa, chỉ mục đang bị chặn không được đặt dấu. `muon`, nếu ghi được, có phép niêm riêng. Xem G3.
   - **`qualified` (S10).** `tc-cha-khong-dat`, `tc-thieu-launch`, `tc-thieu-record`, `tc-sai-head`, `tc-sai-tree`,
     `tc-sai-build`: RT gọi `qualified(launch=<lab tạm>)` và hàm admission sổ khỏe trong cùng tiến trình; mỗi ca một nguyên
     nhân ⇒ thông điệp của đúng nguyên nhân ấy, không nhập với nguyên nhân khác, không hiệu ứng.
   - **Loader (T3).** `tc-loader-thu-muc-khac`: `python -I -B <RT> --chon tc-cap-dau` chạy với thư mục làm việc khác thư
     mục chứa RT ⇒ RC 0; module runner nạp từ đúng `Path(RT).resolve().parent`.
3. **Phía W, trong H (mục tiêu 2, 4).** ID mới theo grammar `t\d+` (H:2178, H:2206).
   - Cách dựng: H gọi đúng hàm của W. Runner, `confirm`, `chot`, `xac`, `ket` và `tam-dung` là script giả trong thư mục tạm,
     theo nếp fixture sẵn có của H. Mỗi script in đối số nhận được, ghi lệnh tương ứng vào sổ giả của RT qua một tệp hàng
     đợi, thoát, xả và in dòng kết quả ở mốc định trước. Nguồn thời gian của W là một hàm duy nhất mà H thay được trong phạm
     vi ca. Đường sổ mà W có thể thấy là một named pipe do H phục vụ; H đếm số lần kết nối. Mọi ca chạy giả lập; không ca
     nào native.
   - *Mục cuối* và *admission kế* là của sổ giả sau khi RT áp đúng chuỗi lệnh W đã gọi, cùng hiệu ứng trên đĩa mà script giả
     khai cho ca. H = mốc in trên dòng `settling` của ca; ca không nêu thì C = 100 s, D = 5 s, H = 60 s. Ô ghi `Gk` lấy kỳ
     vọng từ đúng hàng Gk của bảng gián đoạn ở xét lại mục 1 điểm 5.

     | Ca | Điều H dựng | W quan sát | W báo | RC | Mục cuối | Admission kế |
     |---|---|---|---|---|---|---|
     | t41 | mọi bước đúng, trước H | đủ, trước H | G12 | 0 | G12 | G12 |
     | t42 | runner thoát sau C | thiếu thoát `run` | `ĐỎ` lúc C | ≠ 0 | `suspended` | `chan` |
     | t43 | xả của `run` sau C | thiếu xả | `ĐỎ` lúc C | ≠ 0 | `suspended` | `chan` |
     | t44 | `confirm` thoát sau H | thiếu `confirm` trước H | `ĐỎ` lúc H | ≠ 0 | `suspended` | `chan` |
     | t45 | `chot` thoát sau H | thiếu `chot đạt` | `ĐỎ` lúc H | ≠ 0 | `suspended` | `chan` |
     | t46 | mười hai biến thể: (1)–(4) dòng kết quả sai `run`, `profile`, `approval`, C; (5) dòng `xac` có `sau_dau ≥ H`; (6) `D` của dòng `settling` khác `D` của dòng admission; (7) dòng `xac` có `seq ≠ n+2`; (8) `muc ≠ n+1`; (9) `xong ≠ n+3`; (10) `xac` thoát rc 0 nhưng luồng chưa xả xong trước H; (11) chỉ `quyet_luc` trong dòng `settling` ở tương lai so với tick đọc, song vẫn < H; (12) cặp đối chứng tick hoàn tất theo dòng dưới | lệch | `ĐỎ`, không gọi `ket` | ≠ 0 | `suspended` | `chan` |
     | t47 | như t41; đường sổ là named pipe | đủ, trước H | G12 | 0 | G12 | G12 |
     | t55 | như t41; script khởi chậm 200 ms | `--C` đúng 6 chữ số, không `--D` | G12 | 0 | G12 | G12 |
     | t56 | còn 300 ms tới C, `run` không thoát | không | `ĐỎ` lúc C | ≠ 0 | `suspended` | `chan` |
     | t57 | `xac` ghi `xac` và `xong` hợp lệ rồi thoát ≠ 0; `tam-dung` thành công | thiếu `xac` rc 0 | G7 | ≠ 0 | G7 | G7 |
     | t58 | `confirm` ghi `available`, thoát sau H; `tam-dung` thoát ≠ 0. (a) không tạo tên; (b) tạo `suspended` rách | thiếu `confirm` trước H | `ĐỎ` lúc H | ≠ 0 | (a) `available`; (b) G9 | `chan` |
     | t65 | thu hồi ở 20 s, `settling` in `H 30`, `confirm` ở 31 s | quá H | `ĐỎ` lúc 30 s | ≠ 0 | `suspended` | `chan` |
     | t66 | `run` rc 3, dòng `settling` khỏe | `run` rc ≠ 0 | `ĐỎ`, không khởi `confirm` | ≠ 0 | `suspended` | `chan` |
     | t67 | `xac` ghi `xac` và `xong`, dòng kết quả tới sau H; `tam-dung` lỗi trước khi tạo tên | thiếu `xac` trước H | G8 | ≠ 0 | G8 | G8 |
     | t70 | hàm hạn dọn của wrapper: C = 100, D = 5, `-HanRun 95`, thu hồi ở 92 s, `owner_cleanup_limit_ms` 10 000 | cutoff gửi đi | — | — | — | — |
     | t71 | `confirm` đã thoát, luồng chưa xả, còn 300 ms tới H | không xả trước H | `ĐỎ` lúc H | ≠ 0 | `suspended` | `chan` |
     | t72 | dòng `confirm` in H khác dòng `settling` | lệch H | `ĐỎ`, không khởi `chot` | ≠ 0 | `suspended` | `chan` |
     | t73 | dòng `settling` theo grammar cũ R:846 | sai grammar | `ĐỎ`, không khởi `confirm` | ≠ 0 | `suspended` | `chan` |
     | t76 | thu hồi ở 80 s, `settling` in `H 90`, mọi bước trước `ket` xong trước 90 s | đủ, trước H | G12 | 0 | G12 | G12 |
     | t77 | `chot` giả in dòng ở 30 s, thoát và xả ở 40 s | đủ, trước H | G12 | 0 | G12 | G12 |
      | t78 | như G5, dòng `muon` chỉ xuất hiện sau H | không có dòng thành công tại H | G5 | ≠ 0 | G5 | G5 |
      | t79 | `run` ghi `suspended`, in `khong-khoe — unconfirmed`, thoát 5 | không có settling hợp lệ | `ĐỎ`, không `confirm` | ≠ 0 | `suspended` | `chan` |
      | t80 | phản chứng cổng loại dòng, trước H, rc 0; mọi trường thành công, seq, C, H, run, xong, sau_dau và xả đều hợp lệ, đổi riêng token loại dòng thành `muon` | sai loại dòng | `ĐỎ`, ghi lý do `line_kind`, không `ket` | ≠ 0 | fixture bộ phân tích, tách khỏi đĩa G5 | — |
      | t81 | như t80 cho `run`: trước H, rc 0, mọi trường khác của dòng settling hợp lệ, kể cả `outcome=idle`; đổi riêng token loại dòng sang `khong-khoe` | sai loại dòng | `ĐỎ`, ghi lý do `line_kind`, không `confirm` | ≠ 0 | fixture bộ phân tích | — |
     | t82 | bước 1–5 đúng trước H; `ket` giả: (a) ghi `ket` đủ byte không dấu, thoát ≠ 0; (b) ghi `ket` hợp lệ, thoát ≠ 0; (c) ghi `ket` hợp lệ, thoát 0, dòng `ket` in `seq` sai | dòng `ket` thiếu hay lệch | (a) G11; (b), (c) G13 | 4 | (a) G11; (b), (c) G13 | (a) G11; (b), (c) G13 |
     | t83 | bước 1–5 đúng trước H; `ket` giả không thoát, không ghi gì tới C | không có dòng `ket` trước C | G14 | 4 | G14 | G14 |

   - **t46(12), đối chứng mốc hoàn tất §3.1.** Giữ nguyên hai dòng hợp lệ, cả hai tick đọc đều trước H, `run` rc 0 và
     xả xong trước H. Chỉ đổi tick counter khi W hoàn tất kiểm cả hai dòng. Tại H − 1 µs, W nhận H/D, chọn H làm
     hạn chờ kế tiếp và gọi `confirm` theo đường dương t41. Tại đúng H, W giữ C, không bảo đảm khoảng dự trữ D và
     không gọi `confirm`. Đọc hạn chờ W chọn và nhật ký lời gọi; kỳ vọng âm trong hàng t46 chỉ áp cho vế đúng H.

   - Thêm cho mọi ca: thứ tự lời gọi ghi lại. Với t80/t81 dùng bộ phân tích tạo record cấu trúc trước, tách token loại khỏi trường còn lại và kiểm độc lập từng giá trị. Đối chứng chỉ đổi lại token thành công.
     - t41, t47, t55, t76, t77, t82, t83 gọi đúng `run`, `confirm`, `chot`, `xac`, `ket`, mỗi lệnh một lần.
     - `ket` chỉ được gọi trong bảy ca ấy.
     - Ca `ĐỎ` chỉ gọi `xac` trong t46 (biến thể 5, 7–10), t57, t67, t78, t80.
     - Không lần chờ nào của W trước `ket` kéo qua H (hay qua C trước dòng `settling`); lần chờ `ket` dừng ở C.
     - Phán quyết in trước khi việc nền xong.
     - Ca `ĐỎ` sau khi `run` khởi có lời gọi `tam-dung --run` chạy nền, trừ t79 và t81 (runner đã tự thêm `suspended`).
       t82 và t83 không có lời gọi `tam-dung` nào.
   - Mọi ca có `xac`: đối số `--bien-nhan` H ghi lại có `chot.dong` bằng nguyên văn dòng `chot` script giả đã in, `rc` 0,
     `xa` `true`, `con_ms` dương.
   - Mọi ca có `ket`: đối số `--bien-nhan-cuoi` H ghi lại có `xac.dong` bằng nguyên văn dòng `xac` script giả đã in, `rc` 0,
     `xa` `true`, `con_ms` dương.
   - t47: 0 kết nối tới named pipe.
   - t55: argv của runner có `--C` và `--run`, không có `--D`.
   - t56: W ngừng chờ ở C theo đồng hồ của ca, không có sàn 1 giây; kiểm đã giết chạy nền và không đổi phán quyết.
   - t65: W lấy H 30 s từ dòng `settling`, không tự tính.
   - t70: cutoff gửi đi bằng `min(92 + 10, 95) = 95` s; bỏ `min` thì 102 s. Ca không đòi `ĐẠT`: với cửa 3 giây trước cutoff
     (W:1163) đường release không còn thời gian.
   - t71: W ngừng chờ xả đúng ở H, thời lượng chờ thực `≤ 300` ms.
   - t76: cutoff gửi đi bằng `min(80 + 10, 95) = 90`.
   - t77: trong nhật ký W, tick đọc dòng `chot` (30 s) nhỏ hơn tick thấy `chot` thoát và xả xong (40 s), và tick dựng
     `bien_nhan` không nhỏ hơn tick ấy.
   - t80: `tam-dung` in `da-chan` (sổ có `muon`); W không đổi phán quyết.
   - t82, t83: dòng phán quyết nêu lý do `ket chua ro; so quyet`; RC 4 vì không cổng nào `ĐỎ`; t83 W ngừng chờ đúng ở C.
   - **t37** theo bảng ở xét lại mục 4 điểm 5.
   - **t1** là bundle dương (H:319–326), giữ nguyên; nó đã nhận RC 4 với dòng `parser admission: backend_unqualified`.
   - **t38.** Phần caller của t38 (H:2118–2138, regex `settling` và `confirm` cũ, năm hàng) bị bỏ; các ca trên thay nó. Hai
     hàng fixture wrapper của t38 (H:1990) đi qua đúng một điểm gọi `Chay-PacketLoop` (H:2037); điểm gọi ấy thêm đối số
     `-HanRun`. t38 cần lab thật, không chạy ở packet này: `not_run: thuoc wp1685-tach-b`.
   - **Ca treo.** Ca nào không tự kết thúc trong 10 phút ghi `not_run` kèm lý do, và chặn mục 7.
4. **Bảng mutant (T3).**
   - **Ký hiệu lệnh.**
     - `RT <ID>`: `python -I -B .claude/dev/packet_loop_parser_runner_test.py --chon <ID>` trên bản sao B có mutant.
     - `H <tN>`: `pwsh -NoProfile -File .claude/dev/chay-cong-windows_test.ps1 -ChiCa <tN>`.
   - **Tiền đề.** Đối chứng dương cùng lệnh trên B không mutant phải xanh, và bản sao mutant phải import và setup được, trừ
     `m-loader-1` (ghi chú cuối mục).
   - **Mong đợi.** Đúng ca ấy đỏ tại assertion nêu; ca khác trong cùng lệnh vẫn chạy.
   - **Fixture.** Mỗi hàng dùng fixture mà chỉ điều kiện bị mutant mới phân biệt được, nên các chốt khác không che.

   | ID | Mutant | Lệnh | Assertion đỏ |
   |---|---|---|---|
   | m-ghi-1 | ghi một lần, bỏ vòng | `RT tc-ghi-ngan-roi-du` | mục đọc lại đủ N byte |
   | m-ghi-2 | coi trả 0 là xong | `RT tc-ghi-ngan-roi-0` | nhật ký: sau lần ghi trả 0 không có `fsync` hay đặt dấu trên mục ấy; lỗi nêu "ghi trả 0" |
   | m-ben-1 | bỏ `fsync` thư mục | `RT tc-fsync-thu-muc-loi` | `confirm` rc khác 0, `available` không dấu |
   | m-ben-x | `chot` bỏ qua lỗi của `them_muc(ben)` | `RT tc-fsync-ben-loi` | `chot` rc khác 0 |
   | m-ben-4 | `chot` không kiểm mục cuối | `RT tc-chot-sai-muc-cuoi` | không có `ben` |
   | m-ben-5 | `chot` bỏ chốt `now() < H` trước khi thêm | `RT tc-chot-qua-cua` | nhật ký không có lần tạo tên `ben` nào của run |
   | m-ben-6 | `chot` bỏ phép so cửa trước dấu | `RT tc-chot-qua-cua-sau-fsync` | `ben` không dấu, có `muon` |
   | m-ben-7 | `xac` bỏ phép so cửa trước dấu | `RT tc-xac-qua-cua-sau-fsync` | `xac` không dấu, có `muon` |
   | m-dau-1 | đặt dấu trước phép so cửa | `RT tc-dau-qua-cua-truoc-dau` | nhật ký không có lời gọi đặt dấu |
   | m-dau-2 | admission bỏ kiểm dấu cam kết | `RT tc-ket-thieu-dau` | admission `chan` (mục cuối là `ket` đủ byte, đúng lược đồ, chỉ thiếu dấu) |
   | m-dau-4 | handle tạo không xin `FILE_WRITE_ATTRIBUTES`, đặt dấu bằng handle mở lại | `RT tc-dau-tren-handle-tao` | ca dương: đặt dấu qua handle tạo thành công, không lần mở lại nào |
   | m-dau-5 | đóng `h_tao` trước khi đặt dấu, rồi mở lại để đặt | `RT tc-dau-dong-som` | đóng `h_tao` là lời gọi cuối; `tc-dau-dat-muon-windows` cho thấy đường mở lại bị từ chối |
   | m-xong-1 | `xac` ghi `xong` không so `sau_dau < H` | `RT tc-xac-sau-dau-qua-H` | không `xong`, có `muon`, `xac` thoát khác 0 |
   | m-xong-2 | cùng chân lý admission với `m-ket-1` | ca `tc-xac-loi-khong-ket` vẫn chạy kiểm hành vi | gộp vào `m-ket-1`, không tính mutant độc lập |
   | m-xong-3 | `hop_le` bỏ so `xong.sau_dau < settling.H` trong lịch sử | `RT tc-xong-sai` (biến thể 1) | `chan`, thông điệp nêu `sau_dau` |
   | m-xong-4 | `xong` đọc đồng hồ và từ chối khi qua H lúc ghi | `RT tc-xong-ghi-sau-H` | ca dương: `xong` hợp lệ, `xac` thoát 0 |
   | m-hop-1 | `hop_le` nhận `xac[operator]` chứng nhận `ben` | `RT tc-ben-xac-operator` | `chan`, thông điệp nêu vai |
   | m-hop-2 | `hop_le` nhận `xac[W]` chứng nhận `operator` | `RT tc-khoi-xac-W` | `chan` |
   | m-xac-6 | bỏ đòi `run_id` duy nhất | `RT tc-run-trung` (hai biến thể) | (a) `chan`; (b) từ chối trước `inflight` |
   | m-pha-1 | `hop_le` đòi `xac` cho cả run hiện hành | `RT tc-pha-confirm-hien-hanh` | ca dương: `confirm` thêm `available` |
   | m-pha-2 | bỏ đòi mọi run lịch sử hoàn chỉnh | `RT tc-pha-lich-su-thieu-xac` (hai biến thể) | `chan` ở cả sáu pha |
   | m-pha-3 | bỏ so độ dài `HIEN` theo pha | `RT tc-pha-sai-do-dai` | `confirm` từ chối |
   | m-pha-4 | `tam-dung` thêm `suspended` khi vị từ đã `chan` | `RT tc-tam-dung-da-chan` | không thêm mục, in `da-chan` |
   | m-pha-5 | `tam-dung` thêm `suspended` khi không có `inflight` nào mang R | `RT tc-tam-dung-khong-them` | không thêm mục, in `khong-them` |
   | m-pha-6 | pha `settle` không so `run_id` của `inflight` cuối | `RT tc-pha-settle-hien-hanh` | biến thể `inflight(r3)`: từ chối |
   | m-ql-1 | kiểm run lịch sử bằng `now()` thay `quyet_luc` | `RT tc-quyet-luc-lich-su` | admission `khoe`, nhật ký không đọc đồng hồ cho run lịch sử |
   | m-ql-2 | bỏ so `quyet_luc < settling.H` | `RT tc-quyet-luc-qua-cutoff` | `chan` |
   | m-rec-1 | cài bản chuẩn hóa lại của record thay vì byte ứng viên | `RT tc-record-giu-byte` | byte pin bằng byte ứng viên |
   | m-rec-2 | bỏ đo lại đầu vào dưới khóa | `RT tc-record-lech-duoi-khoa` | không cài pin |
   | m-cap-1 | `cap` luôn đi nhánh cài | `RT tc-cap-tiep` | byte và định danh pin giữ nguyên; đúng hai mục mới; admission khỏe |
   | m-cap-2 | nhánh cấp tiếp không kiểm sau `incident` chỉ có `operator` | `RT tc-cap-tiep-sau-run` | in `can the he moi`, không ghi gì |
   | m-cap-3 / 4 / 5 / 6 / 7 | nhánh cài bỏ so `digest` / thế hệ / `incident` / `so_id` / `profile` | `RT tc-cap-digest-lech` / `tc-cap-the-he-sai` / `tc-cap-incident-sai` / `tc-cap-so-id-lech` / `tc-cap-profile-lech` | không cài, thoát khác 0, thông điệp nêu giá trị |
   | m-cap-8 | `xac[operator]` đòi phép so cửa H | `RT tc-xac-operator-khong-cua-H` | ca dương: `cap` hoàn tất không đọc đồng hồ so cửa |
   | m-cut-1 | runner bỏ `min` với `C − D` khi chốt H | `RT tc-cutoff-runner-min` | dòng `settling` in `H 95.000000` |
   | m-cut-2 | không có request cutoff thì đặt H bằng `C − D` và đi `settling` | `RT tc-cutoff-khong-request` | không `settling`; `suspended`; RC 5 |
   | m-xac-1 | admission nhận mục cuối `ben` | `RT tc-ben-khong-xac` | admission `chan` |
   | m-xac-2 | admission nhận `operator` không `xac` | `RT tc-operator-khong-xac` | admission `chan` |
   | m-xac-3 | admission chỉ đòi có `xac` cuối, không so mục được chứng nhận | `RT tc-xac-sai-muc` (ba biến thể) | admission `chan`, thông điệp nêu trường |
   | m-xac-4 | W gọi `xac` ngay sau khi khởi `chot` | `H t45` | không có lời gọi `xac` |
   | m-xac-5 | W gọi `xac` khi `ĐỎ` | `H t42` | không có lời gọi `xac` |
   | m-xac-7 | `hop_le` chỉ kiểm `xac` cuối | `RT tc-xac-lich-su-sai` | `chan` |
   | m-xac-8 | bỏ so `moc_truoc_chot` của `bien_nhan` với `ben` | `RT tc-bien-nhan` (biến thể 7) | lệnh `xac` từ chối; sổ dựng tay `chan` |
   | m-bn-1 / 2 / 3 / 4 / 5 | bỏ đòi `rc` 0 / `xa` / so `dong` với dòng chuẩn / `con_ms` dương / so `H` | `RT tc-bien-nhan` (biến thể 2 / 3 / 4 / 6 / 8) | thông điệp đúng trường |
   | m-bn-6 | `dong` tính lại từ đối số lệnh thay vì từ `ben` cuối | `RT tc-bien-nhan` (biến thể 5) | `chan` |
   | m-xac-9 | bỏ so `bien_nhan.run_id` và `bien_nhan.C` | `RT tc-xac-sai-run` | `chan`, hai biến thể |
   | m-xac-10 | `xac` thêm mục khi quá H | `RT tc-xac-C-cong-4` | G6 |
   | m-seq-1 | cấp `seq` bằng lần liệt kê trước khi lấy khóa | `RT tc-seq-cap-trong-khoa` | nhật ký: liệt kê nằm trong khóa |
   | m-khoa-1 | khóa trên tệp mục thay `khoa` | `RT tc-khoa-on-dinh` | mọi lần khóa cùng định danh `khoa` |
   | m-seq-2 | bỏ kiểm `prev` | `RT tc-chi-sai-prev` | admission `chan` |
   | m-seq-6 | bỏ kiểm `prev_id` | `RT tc-chi-sai-prev-id` | admission `chan`, thông điệp nêu `prev_id` |
   | m-seq-8 | gốc chuỗi so với đối tượng `seq − 1` thay digest pin và `so_id` | `RT tc-goc-chuoi` | ca dương `khoe`; nhật ký không mở `seq = incident` |
   | m-seq-9 | tính `seq` và `incident` cả từ tên vật thử | `RT tc-incident-bo-vat-thu` | `seq` và `incident` đúng như không có vật thử |
   | m-seq-10 | ghi pin ngoài khóa `khoa` | `RT tc-phuc-hoi-trong-khoa` | bốn bước trong một lần giữ khóa |
   | m-seq-7 | bỏ kiểm `so_id` | `RT tc-khoi-phuc-thu-muc-khac` | admission `chan` |
   | m-seq-4 | bỏ qua mục rách khi đọc | `RT tc-chet-giua-vong` | admission `chan` |
   | m-seq-5 | phục hồi lấy `incident` không tính mục rách | `RT tc-phuc-hoi-sau-muc-rach` | admission `khoe` |
   | m-quyen-1 | bỏ phép mở thử từng quyền trên mục cuối (Windows giả lập) | `RT tc-muc-mo-ghi-duoc` | admission `chan` |
   | m-quyen-2 | bỏ phép thử `WRITE_DAC` thư mục | `RT tc-thu-muc-doi-dacl-duoc` | admission `chan` |
   | m-quyen-3 | bỏ kiểm cờ `+i` (POSIX giả lập) | `RT tc-muc-thieu-co-i` | admission `chan` |
   | m-quyen-4 | thử `unlink` trên mục cuối thay vật thử | `RT tc-vat-thu-unlink-duoc` | mọi mục giữ nguyên byte và định danh |
   | m-quyen-5 | đường công bố gọi đổi tên | `RT tc-khong-doi-ten` | nhật ký không có đổi tên ngoài tên vật thử |
   | m-quyen-6 | thử bit `0x2` trên thư mục | `RT tc-thu-muc-chi-them` | admission `khoe`, nhật ký không có `0x2` trên thư mục |
   | m-quyen-12 | bỏ thử `0x4` (`FILE_ADD_SUBDIRECTORY`) trên thư mục | `RT tc-thu-muc-them-con-duoc` | `chan`, thông điệp nêu quyền |
   | m-quyen-7 | coi `EACCES` là có bảo vệ | `RT tc-vat-thu-eacces` | `chan`, lý do "không tới được cờ" |
   | m-quyen-9 | `rename` vật thử sang tên có sẵn hay không `RENAME_NOREPLACE` | `RT tc-rename-noreplace` | đích mới, có cờ |
   | m-quyen-10 | bỏ thử `FILE_WRITE_EA`/`FILE_WRITE_ATTRIBUTES` trên mục | `RT tc-muc-mo-ea-duoc` | `chan` |
   | m-quyen-11 | bỏ thử `FILE_DELETE_CHILD` trên thư mục | `RT tc-thu-muc-xoa-con-duoc` | `chan` |
   | m-hl-7 | `hop_le` chỉ dựa `judge(E)`, bỏ binding E như R:248 | `RT tc-E-binding` (mười hai biến thể) | `chan`, thông điệp nêu trường |
   | m-hl-1 / 2 / 3 / 4 / 5 / 6 | `hop_le` bỏ tính lại `digest(E)` / bỏ `judge(E)` / bỏ so `profile` / bỏ so `approval` / bỏ so `run_id` / bỏ so C | `RT tc-settling-digest-sai` / `tc-settling-judge-khac` / `tc-profile-khac-pin` / `tc-approval-khac-pin` / `tc-run-khac` / `tc-C-khac` | `chan` trên cả năm đường |
   | m-C-1 | runner đặt `deadline = now() + (C − lúc W định)` | `RT tc-cua-runner-C-tru-D` | không ghi gì ở `C − D + 1 ms` |
   | m-C-4 | cửa của `run` dùng C thay `C − D` | `RT tc-cua-runner-C-tru-D` | không ghi gì ở `C − D + 1 ms` |
   | m-C-5 | bước sau `run` dùng C thay H | `RT tc-H-theo-cutoff` | không `available` ở giây 31 |
   | m-C-2 | bỏ từ chối `C − D ≤ now` | `RT tc-C-da-qua` | không mục nào, không tiến trình nào |
   | m-C-3 | bỏ chặn `C − now > run_seconds` | `RT tc-C-qua-xa` | từ chối trước hiệu ứng |
   | m-D-0 | bỏ kiểm D có mặt và dương | `RT tc-D-thieu` (ba biến thể) | từ chối trước hiệu ứng |
   | m-D-1 | nhận D từ argv | `RT tc-D-tu-launch` | `inflight.D = 5`; argv có `--D` cho RC 2 |
   | m-D-2 | đọc `du_tru_giay` trước khi `qualified` xong | `RT tc-qualified-truoc-D` | nhật ký không đọc `du_tru_giay`; thông điệp nguyên nhân (2) |
   | m-han-1 | runner không truyền `-HanRun` cho wrapper | `RT tc-han-run-wrapper` | argv có `-HanRun` bằng `C − D` |
   | m-kk-1 | không khỏe vẫn thêm `settling` | `RT tc-khong-khoe-suspended` | không `settling`; `suspended`; dòng nêu `outcome`; RC 5 |
   | m-W-1 | W mở đường sổ rồi bỏ qua lỗi | `H t47` | 0 kết nối tới named pipe |
   | m-W-2 | W khởi `chot` khi xả sau C | `H t43` | không khởi `chot` |
   | m-W-3 | W bỏ quan sát thoát của `confirm` | `H t44` | không khởi `chot` |
   | m-W-4 | W bỏ `tam-dung` khi `chot` thoát sau H | `H t45` | có lời gọi `tam-dung` |
   | m-W-5 | W bỏ so một trong run, profile, approval, C | `H t46` (bốn biến thể đầu) | không khởi bước kế |
   | m-W-6 | W chờ quá C để đợi thoát | `H t42` | không lần chờ nào qua C |
   | m-W-7 | hạn dọn của wrapper bỏ `min` với `-HanRun` | `H t70` | cutoff gửi bằng 95 s (bỏ `min` cho 102 s) |
   | m-W-8 | `Chay-Cong` giữ sàn 1 giây W:616 | `H t71` | W ngừng chờ xả ở H, thời lượng chờ `≤ 300` ms |
   | m-W-9 | W truyền phần còn lại thay C, hay truyền `--D` | `H t55` | đối số `--C` bằng C của W, không có `--D` |
   | m-W-10 | W báo `ĐẠT` khi `xac` lỗi | `H t57` | `ĐỎ`, RC khác 0 |
   | m-W-11 | W chờ kiểm đã giết hay `tam-dung` trước khi in phán quyết | `H t56` | phán quyết in lúc C, trước việc nền |
   | m-W-12 | W bỏ đòi rc 0 của `run` | `H t66` | `ĐỎ`, không khởi `confirm` |
   | m-W-14 | W dùng C thay H | `H t65` | `ĐỎ` lúc 30 s |
   | m-W-15 | W gọi `xac` trước khi quyết `chot đạt` | `H t45` | không có lời gọi `xac` |
   | m-W-16 | W bỏ so H giữa dòng `settling` và các dòng sau | `H t72` | `ĐỎ`, không khởi `chot` |
   | m-W-17 | W chấp nhận dòng `settling` sai grammar | `H t73` | `ĐỎ`, không khởi `confirm` |
   | m-W-19 | `bien_nhan` dựng khi thấy dòng `chot`, trước khi `chot` thoát | `H t77` | tick dựng `bien_nhan` không nhỏ hơn tick thoát |
    | m-W-20 | bỏ riêng phép so loại dòng thành công của `xac` | `H t80` | đối chứng dương gọi `ket`; biến thể báo `line_kind` và không gọi `ket`; khi bỏ chốt, nhánh điều phối ghi đã qua cổng loại dòng |
    | m-W-21 | bỏ riêng phép so loại dòng thành công của `run` | `H t81` | đối chứng dương gọi `confirm`; biến thể báo `line_kind` và không gọi `confirm`; khi bỏ chốt, nhánh điều phối ghi đã qua cổng loại dòng |
   | m-W-22 | W bỏ so `sau_dau < H` trên dòng `xac` | `H t46` (biến thể 5) | `ĐỎ`, không có lời gọi `ket` |
| m-W-23 | W khởi `tam-dung` sau khi đã gọi `ket` | `H t82` (b) | không có lời gọi `tam-dung` |
| m-W-24 | W báo `ĐẠT` khi đã gọi `ket` mà dòng `ket` chưa đúng | `H t82` (c) | `KHÔNG ĐO ĐƯỢC`, RC 4 |
| m-W-25 | W bỏ so `D` giữa dòng admission và dòng `settling` | `H t46` (biến thể 6) | `ĐỎ`, không khởi `confirm` |
| m-W-26 | W bỏ so một trong `seq = n+2`, `muc = n+1`, `xong = n+3` | `H t46` (biến thể 7 / 8 / 9) | `ĐỎ`, không có lời gọi `ket` |
| m-W-27 | W bỏ đòi xả xong của `xac` | `H t46` (biến thể 10) | `ĐỎ`, không có lời gọi `ket` |
| m-W-28 | W chờ `ket` quá C | `H t83` | W ngừng chờ ở C, `KHÔNG ĐO ĐƯỢC`, RC 4 |
| m-ket-1 | admission nhận `xong` cuối khi chuỗi của run đủ | `RT tc-W-chet-truoc-ket` | admission `chan`, cả phản chứng 3.1 |
| m-ket-2 | `ket` bỏ so `bien_nhan_cuoi.xac.dong` với dòng chuẩn | `RT tc-ket-sai` (biến thể 3) | lệnh `ket` từ chối; sổ dựng tay `chan` |
 | m-ket-3 | bỏ đúng điều kiện pha độc nhất tại `hop_le(ket)` trước khi gọi `them_muc` | `RT tc-ket-sai` (biến thể 1, tiền tố hợp lệ chỉ tới `xac`) | log không hề thử nối; mutant ghi đã gọi phép thử nối rồi cổng tiền tố dự kiến vẫn từ chối. Ca dương tiền tố tới `xong` có phép thử nối. |
| m-ket-4 | `hop_le` không kiểm `ket` trong lịch sử | `RT tc-ket-lich-su-sai` | `chan`, thông điệp nêu `seq` của `ket` lịch sử |
| m-ket-5 | `ket` có cửa `now() < H` | `RT tc-ket-co-dau` | ca dương: biến thể 100,5 s vẫn hợp lệ, admission khỏe |
| m-tam-1 | `tam-dung` xét điều kiện R trước điều kiện cấu trúc | `RT tc-tam-dung-da-chan` (biến thể 2) | in `da-chan`, không in `khong-them` |
| m-tam-2 | `tam-dung` chỉ đòi R có trong sổ, không đòi R là run cuối | `RT tc-tam-dung-run-cu-hop-le` | không thêm mục, in `khong-them`; admission khỏe |
| m-cap-9 | nhánh cấp tiếp bỏ đòi `max seq ≥ pin.incident` | `RT tc-cap-tiep-so-quay-lui` | in `can the he moi; ly_do so-quay-lui`, không ghi gì |
| m-luoc-1 | lược đồ không cấm trường của `kind` khác | `RT tc-luoc-do-operator` | `chan`, thông điệp nêu trường |
| m-key-1 | `so_key` tính cả `approval` | `RT tc-so-key-on-dinh` | cùng thư mục sổ và `khoa` qua hai thế hệ |
| m-hl-8 | `hop_le` bỏ hàng `E.wrapper` | `RT tc-E-binding` (biến thể `wrapper`) | `chan`, thông điệp nêu `wrapper` |
| m-hl-9 | `hop_le` bỏ hàng `E.exit_at` | `RT tc-E-binding` (biến thể `exit_at`) | `chan`, thông điệp nêu `exit_at` |
| m-hl-10 | `hop_le` bỏ hàng *mọi quan sát* | `RT tc-E-binding` (biến thể `at ≥ H`) | `chan`, thông điệp nêu mốc |
| m-hl-11 | ràng buộc E chỉ áp cho run lịch sử | `RT tc-E-binding-pha` | mỗi lệnh trong bốn lệnh từ chối |
 | m-quyen-13 | bỏ qua lỗi của `FS_IOC_SETFLAGS` | `RT tc-dat-i-loi` | cùng lỗi đặt dấu giả lập: bản đúng dừng tại thao tác đặt dấu và không đọc lại dấu, mutant tới thao tác đọc lại rồi lỗi tại đó. Ca dương đọc lại dấu thành công. |
| m-cut-3 | không có request thì đặt `self.cutoff` bằng hạn dọn | `RT tc-cutoff-khong-request` | `E.cutoff` là `None`; không `settling` |
   | m-nn-1 | gộp thiếu `launch.json` và thiếu `record.json` thành một thông điệp | `RT tc-thieu-record` | thông điệp riêng của thiếu `record.json` |
   | m-nn-2 | gộp cha không đạt với thiếu `launch.json` | `RT tc-cha-khong-dat` | thông điệp riêng của cha |
   | m-loader-1 | RT nạp module theo `sys.path` | `RT tc-loader-thu-muc-khac` | lỗi nạp, RC khác 0 (đối chứng: bản đúng RC 0) |

   - **Không có `m-seq-3` (bỏ kiểm `max seq ≥ incident`).** Mutant ấy tương đương: tập sau `incident` rỗng thì không có
     mục cuối hợp lệ, nên điều kiện mục cuối đã từ chối. Verdict `dac_ta/3` của tach-d đã kiểm 70 tổ hợp cho 0 khác biệt.
     `tc-so-quay-lui` vẫn chạy như ca hành vi.
   - **`m-xac-6` có lại.** Verdict ấy chỉ ra phép kiểm hai `xac` cho một run không tương đương khi hai khối cùng `run_id`.
     Bản này đòi `run_id` duy nhất (xét lại mục 1 điểm 7) và bắt bằng `tc-run-trung`.
   - **Mutant chuyển gói, không có ở đây.** `m-che-*`, `m-quyen-8`, `m-loader-2`, `m-f4-*` sang `wp1685-che-do-cap`;
     `m-id-*`, `m-bg-*`, `m-once-1`, `m-claim-*`, `m-ack-*`, `m-obs-*`, `m-W-13`, `m-W-18` sang `wp1685-ban-giao`;
     `m-oid-*`, `m-wf-*`, `m-dv-*`, `m-ds-*`, `m-f8-*`, `m-src-*`, `m-sel-1` theo phần T, Y và H mà các gói ấy giữ.
     `m-dau-3` (phép so sau dấu) không còn vì thiết kế này thay nó bằng `xong`.
   - `m-xong-2` là alias của `m-ket-1` cho kiểm admission; không đếm hai lần. Giữ các ca hành vi theo manifest.
   - **Bàn giao bằng chứng.** Bảng ID mutant → ID ca → lệnh → output → RC → băm nộp kèm lượt review.
   - **Mutant làm hỏng import hay setup không tính là bị bắt.** Ngoại lệ là `m-loader-1`, vì chính tính chất cần kiểm là
     nạp được.
5. **Manifest.** Hai loại, tách rời.
   - **Quy tắc digest.** Digest của mỗi danh sách là SHA-256 của các tên theo thứ tự ghi, mỗi tên theo sau một LF, mã
     UTF-8.
   - **Manifest chạy.** Là hai danh sách ID mới bên dưới. Mỗi lần chạy in tập thực tới và SHA-256 của tập. Bộ điều khiển so
     tập thực tới với manifest ở cả hai chiều, kiểm trùng, kiểm RC từng ID, và so digest.
   - **Manifest tĩnh, không chạy.** Ở packet này các ca kế thừa được kiểm tĩnh trên B, không chạy; chạy chúng với lab là
     phép đo của `wp1685-tach-b`. Các ca kế thừa gọi `runner.qualify()` hay `runner.fixture` thật (RT:113–122, 190–221)
     nằm trong manifest tĩnh, không phải `not_run` của manifest chạy.
     - Danh mục kế thừa của RT, giữ nguyên chữ như bản tach-d r3 (SHA-256 tệp `47ffded0…`, mục 7 nghiệm thu): Windows 79
       tên, digest `73472095f83ca2db4a40e7e4962bce21c4e8f0ca8c5e2e7d14a10f4db86982f6`; POSIX 72 tên, digest
       `f8e56a2eaec213169acc6e66d9f2875274bd51cc009fe1eb12481284e42466fd`. Bộ điều khiển trích tên `check()` của RT trên
       B bằng AST (mở comprehension, tách nhánh `runner.WINDOWS`), và đòi tập B chứa đúng các tên ấy, mỗi tên một lần.
     - 23 ca vòng đời của R: bộ điều khiển đọc khóa của dict literal `CASES` (R:859) trên B bằng AST, theo thứ tự trong
       nguồn; ba mục `**{…}` của dict ấy (dict comprehension trên một bộ hằng, khóa là f-string của biến lặp) được mở
       thành tên theo thứ tự của bộ hằng, dạng khác thì lỗi. Bộ điều khiển đòi đúng danh sách dưới đây, digest
       `251cf7a40e4e6c9e2ddb3d87fa08eb73d10b8e5a194958a7acf3d316df557a2b`:

       ```text
       timely
       held-publisher.ready
       held-keeper.seal
       held-publisher.install
       held-publisher.ack
       held-verifier.verify
       self-release
       mocked-id
       mocked-digest
       mocked-partial
       mocked-lost
       mocked-late
       exhausted-after-seal
       preclaimed
       mocked-uncontained
       held-recovery.revoke
       held-keeper.close
       held-observer.absent
       quiesce-450
       close-350
       compound-800
       compound-in-window
       compound-late
       ```
   - **ID mới của RT, `--chon`, cả hai nền (Linux Python 3.12, Desktop Python 3.12.10):** 149 tên, digest
     `a69d5e9f9cdf86211573286894378d6a4bd47e510124b714f3cb6186967bc799`, theo đúng thứ tự dưới đây.

     ```text
     tc-ghi-ngan-roi-du tc-ghi-ngan-roi-0 tc-ghi-ngan-roi-loi tc-chet-giua-vong tc-fsync-tep-loi tc-fsync-thu-muc-loi
     tc-fsync-ben-loi tc-dau-tren-handle-tao tc-dau-dat-muon-windows tc-dau-dong-som tc-dau-thu-tu
     tc-dau-qua-cua-truoc-dau tc-dau-chet-truoc-dau tc-doc-lai-lech tc-ben-dau-sau-cua tc-ben-khong-xac
     tc-operator-khong-xac tc-xac-sai-muc tc-admission-giua-ben-va-xac tc-xac-loi-rach tc-xac-loi-cua-truoc
     tc-xac-loi-khong-xong tc-xac-loi-tam-dung-dat tc-xac-loi-khong-ket tc-xac-loi-suspended-rach tc-W-chet-truoc-ket
     tc-ket-thieu-dau tc-ket-co-dau tc-ket-W-khong-ro tc-ket-treo tc-ket-sai tc-ket-lich-su-sai tc-ket-hai-lan
     tc-xac-sau-dau-qua-H tc-xong-ghi-sau-H tc-xong-sai tc-xac-hai-lan tc-xac-lich-su-sai tc-bien-nhan
     tc-bien-nhan-dung tc-xac-sai-run tc-ben-xac-operator tc-khoi-xac-W tc-run-trung tc-E-binding tc-E-binding-pha
     tc-pha-settle-hien-hanh tc-pha-confirm-hien-hanh tc-pha-chot-hien-hanh tc-pha-xac-hien-hanh tc-pha-ket-hien-hanh
     tc-pha-lich-su-thieu-xac tc-pha-sai-do-dai tc-tam-dung-da-chan tc-tam-dung-khong-them tc-tam-dung-run-cu-hop-le
     tc-tam-dung-sau-xong tc-tam-dung-sau-ben tc-quyet-luc-lich-su tc-quyet-luc-qua-cutoff tc-seq-cap-trong-khoa
     tc-incident-bo-vat-thu tc-chi-sai-prev tc-chi-sai-prev-id tc-goc-chuoi tc-prefix-1-2-ban-sao tc-prefix-1-7-ban-sao
     tc-prefix-1-8-ban-sao tc-cat-duoi-co-bao-ve tc-cat-duoi-thieu-bao-ve tc-khoi-phuc-thu-muc-khac
     tc-mat-so-sau-cap-dau tc-so-quay-lui tc-sao-luu-the-he-cu tc-cap-dau tc-phuc-hoi-so-trong tc-phuc-hoi-sau-muc-rach
     tc-phuc-hoi-trong-khoa tc-record-cai-nguyen-van tc-record-giu-byte tc-record-lech-duoi-khoa tc-operator-chet-giua
     tc-run-tron-chuoi tc-operator-khong-lien-incident tc-cap-do tc-cap-tiep tc-cap-tiep-so-quay-lui tc-so-key-on-dinh
     tc-luoc-do-operator tc-cap-tiep-sau-run tc-cap-digest-lech tc-cap-the-he-sai tc-cap-incident-sai tc-cap-so-id-lech
     tc-cap-profile-lech tc-xac-operator-khong-cua-H tc-muc-mo-ghi-duoc tc-muc-mo-xoa-duoc tc-muc-mo-ea-duoc
     tc-thu-muc-doi-dacl-duoc tc-thu-muc-xoa-con-duoc tc-thu-muc-chi-them tc-thu-muc-them-con-duoc tc-thieu-co-a
     tc-muc-thieu-co-i tc-vat-thu-unlink-duoc tc-vat-thu-rename-duoc tc-vat-thu-ghi-duoc tc-vat-thu-eacces
     tc-rename-noreplace tc-vat-thu-con-lai tc-ten-la tc-dat-i-loi tc-khong-doi-ten tc-khoa-on-dinh tc-dua-admission
     tc-settling-digest-sai tc-settling-judge-khac tc-profile-khac-pin tc-approval-khac-pin tc-run-khac tc-C-khac
     tc-C-da-qua tc-C-qua-xa tc-D-thieu tc-run-sai-dang tc-D-tu-launch tc-qualified-truoc-D tc-cua-runner-C-tru-D
     tc-H-theo-cutoff tc-cutoff-runner-min tc-cutoff-khong-request tc-khong-khoe-suspended tc-han-run-wrapper
     tc-chot-sai-muc-cuoi tc-chot-qua-cua tc-chot-qua-cua-sau-fsync tc-xac-qua-cua-sau-fsync tc-xac-C-cong-4
     tc-boot-id-khac tc-dong-ho-dung tc-dong-ho-nhay tc-cha-khong-dat tc-thieu-launch tc-thieu-record tc-sai-head
     tc-sai-tree tc-sai-build tc-loader-thu-muc-khac
     ```
   - **H, `-ChiCa`, Desktop pwsh 7:** 28 tên, digest `116bb0a926477c74ce52251eb953ebe11a355f9f23bd12a2fa0979374e48f93d`: `t1`, `t37`, `t41`, `t42`, `t43`, `t44`, `t45`, `t46`, `t47`, `t55`, `t56`, `t57`, `t58`, `t65`, `t66`, `t67`, `t70`, `t71`, `t72`, `t73`, `t76`, `t77`, `t78`, `t79`, `t80`, `t81`, `t82`, `t83`.
   - **T và Y** không đổi ở packet này và không nằm trong manifest.
   - Danh sách nào lệch manifest (thiếu, thừa, trùng, khác thứ tự hay khác digest) thì lần chạy ấy đỏ, kể cả khi mọi ca
     xanh.
6. **Kiểm sơ bộ trước mỗi lần nộp, cho cả hai ứng viên.** Mọi bước dưới đây phải xanh; đỏ thì không nộp review.
   - Compile R và RT trên Linux Python 3.12 và Desktop Python 3.12.10.
   - Parse W và H bằng pwsh 7.
    - Đo CC4-diff, BB5-tran, BB5-pham-vi và BB5-giu theo bảng duy nhất tại `write_set`. Kiểm cây sạch theo CC4-sach.
   - Trên máy chạy manifest, đường cố định của `lab()` (R:163–169) không có `launch.json`; có thì kiểm sơ bộ `KHÔNG ĐO
     ĐƯỢC` và không ứng viên nào được nộp (xét lại mục 4 điểm 5).
   - Manifest chạy của mục 5 chạy trên cả hai interpreter với RC 0, và tập thực tới bằng manifest. Manifest tĩnh của mục 5
     khớp trên B.
   - Đối chứng của bộ so nguồn ở `Thi công` gắn cờ đủ ba mức.
7. **Kết thúc.** Packet hoàn tất khi lượt mã cuối `approve` trên exact SHA và không finding P0–P2 nào còn mở. Kèm lượt ấy
   là bảng chứng cứ cho các finding thuộc phạm vi này ở bảng trả lời phía trên (S4, W1, W2, X1, AA1, AA2, S10, phần T3 ở
   đây, X2, X7, Y7). Mỗi hàng có hai cột:
   - nhãn bốn loại cho phần kiểm bằng mã và mục 1–6;
   - *phần chờ đo native*, nêu phép đo `wp1685-tach-b` phải chạy: độ bền tên mục sổ và dấu trên NTFS và ext4 qua WSL2,
     ACL và cờ `+a`/`+i` thật, định danh đối tượng qua sao lưu thật, đồng hồ và thời gian thật của chuỗi W.

   Hàng nào có phần mã khác `ĐÃ VÁ THẬT` thì reviewer nêu nó thành finding, giữ nguyên ID nguồn và lớp, kèm
   `state_finding_id` theo `Thi công`. Packet không kết luận lớp nào `ĐÃ VÁ THẬT` theo §8.3; phần chờ đo bàn giao cho
   `wp1685-tach-b`. Audit `human_audited` của chủ kho trên exact SHA ấy là điều kiện trước land ở `wp1685-tach-b`, không
   phải điều kiện hoàn tất packet này.

## hinh_dang_ke_thua

Theo ADR-0069 Q3 mục 2, packet tách ra mang mọi lớp đã có từ hai lần xuất hiện trở lên ở packet nguồn, và mỗi lớp ấy bắt
đầu ở đúng 2. Q4 đếm chung mọi `loai`, kể cả lớp đã đóng. Ở `wp1685-tach-d` cả mười lớp đều từ 3 trở lên (cột lịch sử
dưới đây, lấy từ bảng lớp của verdict `dac_ta/3`
https://github.com/ducthangho/tra-luat/issues/1699#issuecomment-7675633963), nên cả mười bắt đầu ở 2.

Bảng này là nơi duy nhất cộng số. Cột *Sau `dac_ta/1`* lấy từ bảng lớp của verdict lượt ấy
(https://github.com/ducthangho/tra-luat/issues/1707#issuecomment-7676908125): năm lớp có finding thành 3, và mục
`xet_lai_cach_lam` theo Q4 mục 2 đã ghi trước khi soạn bản này
(https://github.com/ducthangho/tra-luat/issues/1707#issuecomment-7676956962). Cột *Sau `dac_ta/2`* lấy từ verdict r2.

| `class_slug` | Lịch sử ở `wp1685-tach-d` | Đầu kỳ packet này | Sau `dac_ta/1` | Sau `dac_ta/2` |
|---|---|---|---|---|
| `parser-artifact-provisioning` | 5, dừng cứng | 2 | 3 | 4 |
| `parser-directory-object-identity` | 5, dừng cứng | 2 | 2 | 2 |
| `bang-chung-nghiem-thu` | 5, dừng cứng | 2 | 3 | 4 |
| `assurance-sensitive` | 3 | 2 | 2 | 2 |
| `neo-dac-ta` | 5, dừng cứng | 2 | 3 | 3 |
| `lich-su-lop` | 3 | 2 | 2 | 2 |
| `luat-dung` | 5, dừng cứng | 2 | 3 | 3 |
| `tran-kich-thuoc` | 3 | 2 | 3 | 4 |
| `windows-mirror-case-selection` | 3 | 2 | 2 | 2 |
| `quyen-ghi` | 3 | 2 | 2 | 2 |

`parser-directory-object-identity` chỉ còn một finding thuộc phạm vi packet sau (Y2, `wp1685-ban-giao`); ở đây lớp ấy vẫn
mang số 2 và chỉ tăng nếu một lượt review của packet này có finding thuộc lớp.

## luat_dung

- **Trần.** Trần của packet này theo ADR-0069 Q2, đếm theo `packet_id` `wp1685-so-khoe`. Không có lời gọi nào của
  `wp1685-tach-c` hay `wp1685-tach-d` chuyển sang. Đã có hai revision chính thức được review, r1 (`dac_ta/1`) và r2
  (`dac_ta/2`). Bản trình này là ứng viên r3 cho `dac_ta/3`, lượt chính thức đầu tiên dự kiến của r3; hiện chưa ghi lượt ấy.
  Cách đặt trần trên state ghi ở `Thi công` (`init`).
- **Chạm trần.** ADR-0069 Q3.
- **Dừng cứng và đếm lớp.** ADR-0069 Q4 (mục 1 cách đếm, mục 3 số lần xuất hiện, mục 4 tỷ lệ hội tụ), Protocol §12 và mục
  *Hiệu lực và chuyển tiếp* của ADR-0069, đọc nguyên văn. Bản này không chép điều kiện nhánh hay đường ra nào của các mục
  ấy. Số đếm hiện hành của từng lớp ở `hinh_dang_ke_thua`.
- **Mục sổ xét lại.** ADR-0069 Q4 mục 2 và Q6.
- **Verdict theo lớp.** ADR-0069 Q5, lược đồ `verdict_lop.v1`.
- **Chốt state.** ADR-0043 (`blocked_same_failure`); thủ tục khai `state_finding_id` ở `Thi công`.
- **Kích thước.** ADR-0053, qua khối `nang_tran` và BB5 ở `write_set`. Điểm dừng xét lại: ADR-0068 Q1 mục 7, ADR-0069 Q4
  mục 2 và Q6.
- **E1–E5.** Danh mục và điều kiện theo ADR-0067; bản này không chép điều kiện nào. Dữ liệu riêng của packet cho từng mã:
  - E1: mục sổ xét lại 7676956962 và phép đo của `dac_ta/1` mục 3.
  - E2: cửa sổ và quota reviewer của Mission kế nhiệm chưa được xác minh. Lịch sử invocation của Mission 3 giữ `KHONG_DO_DUOC`; không suy ra số lời gọi còn lại.
  - E3: quyết định đã ghi của chủ kho, ghi hộ
    https://github.com/ducthangho/tra-luat/issues/1699#issuecomment-7675757883 (E1, E2, E5 của packet này) và các comment
    7672319798, 7673189704 (phân vai, miễn trừ).
  - E4, E5: `pham_vi_e`.

## pham_vi_e

- **E5, một lần duyệt băm.** Theo quy tắc của chủ kho, chủ kho duyệt băm bản này sau khi lượt review đặc tả của nó xong.
  Cùng lần ấy chủ kho:
  - xác nhận hay sửa cách đọc miễn INV-01, Protocol §8:777–790, ADR-0041 và INV-27 ở `Thi công`;
  - xác nhận ngân sách Executor của Mission sẽ dùng để thi công (`N_E`); hiện chưa có reservation để cấp vòng.
  - xác nhận hay sửa cách đọc thứ tự hai packet sau ở `nguon_cap_viec`.

  Khối `nang_tran` chép vào lease sau khi được duyệt. Vai Dispatcher của Mission kế nhiệm được ghi riêng tại #1707. Người niêm, executor và reviewer mã vẫn chờ quyết định và phép kiểm đúng vai, quyền và môi trường ở bước thi công.
- **E5, lease.** Lease là một lần cấp E5 riêng của chủ kho theo ADR-0067 QĐ5, xin sau lần duyệt băm. `#1619` g4 đã xong
  (PR #1702 merge 16:11:49Z), nên thứ tự của PROMPT không còn chặn. Duyệt băm không cấp lease, và quyền ủy thường trực
  không thay lần cấp ấy.
- **E4.** Không chạm. Packet không push ngoài nhánh lease, không mở PR, không merge, không ra ngoài kho.
- Không thêm người có thẩm quyền.

## chua_do_duoc

- **Nhật ký đo.** Người niêm ghi một hàng có đủ kết quả các phép đo dưới đây tại từng mốc:
  - nộp review đặc tả;
  - đăng băm xin duyệt;
  - cấp lease;
  - mỗi lần nộp review mã.

  Điều kiện chưa xác minh được ghi là chưa xác minh. Sau khi đặc tả đóng băng, nhật ký nằm trong comment trên Issue #1707,
  kèm SHA-256 bản đặc tả nó đo.

  Hàng *soạn r1*, đo 2026-12-13T16:45Z qua GitHub API:

  | Phép đo | Kết quả |
  |---|---|
  | `master` | `c83e904cbdbd05127a7cf10db793c7f77e0739a7` (commit 16:11:48Z) |
  | So với baseline | dẫn chiếu `R:`, `RT:`, `W:`, `H:` đọc tại `040977f5`; phép đo ancestry và numstat của bốn tệp sửa theo `write_set` làm lại khi nộp |
  | Lease `#1619` | `wp1619` land qua PR #1702 lúc 16:11:49Z; không lease nào của `wp1619` còn hiệu lực |
  | Ref của `wp1685` | `ops/wp1685-spec-r1` `8700c7f8`, `ops/wp1685-spec-r2` `3b757af0`; không có lease nào của `wp1685` |

  Hàng *soạn r2*, đo 2026-12-13T18:01Z qua GitHub API và bản sao B trên DESKTOP (bundle):

  | Phép đo | Kết quả |
  |---|---|
  | `master` | `c83e904cbdbd05127a7cf10db793c7f77e0739a7` (commit 16:11:48Z), không đổi từ hàng *soạn r1* |
  | B | `040977f5` có một cha là `0587d3c5`; B không có trên GitHub, chỉ trong bundle, nên mọi dẫn `R:`, `RT:`, `W:`, `H:`, `P:`, `S:` đọc tại B |
  | `master` so với baseline | `0587d3c5` là tổ tiên của `master`; `master` đi trước 111 commit, 179 tệp đổi. Trong 14 tệp B sửa, `master` chỉ sửa `packet_loop.py` (+2 −1) và `packet_loop_test.py` (+31). Bốn tệp của `write_set` không đổi trên `master` (W, H cùng blob với `0587d3c5`; R, RT chưa có trên `master`) |
  | Dẫn dòng | bộ kiểm `cs.py` chạy trên chính bản này: 136 lần dẫn, 75 cặp tệp–dòng, 124 chuỗi kỳ vọng, đều khớp B; khóa `CASES` đọc bằng AST tại dòng 859 của R đúng 23 tên, đúng thứ tự và digest; digest danh sách 149 tên RT và 28 tên H khớp; rc 0 |
  | Dẫn `P:` ở `master` | 7 trong 10 cặp dẫn `P:` lệch dòng ở `master`, vì B thêm 957 dòng vào `packet_loop.py`; dẫn `P:` chỉ có nghĩa tại B. Hợp nhất phần `packet_loop.py` của `master` (+2 −1) là việc của bước land |
  | Lease và ref | không có ref lease nào của `wp1685` (lọc mọi ref `heads` chứa `lease`, 18:04:32Z). Ref của `wp1685`: `ops/wp1685-spec-r1` `8700c7f8`, `ops/wp1685-spec-r2` `3b757af0`, như hàng *soạn r1*. Còn ba ref `ops/wp1619-r1-g1-lease`, `-g2-lease`, `-g4-lease` giữ chờ ADR dọn nhánh; `wp1619` đã land qua PR #1702 |

  Ảnh chụp sổ lời gọi của Mission 3 trước `dac_ta/2` (ADR-0029, cửa sổ 16:13:17Z–22:13:17Z), do phiên điều phối tự ghi, không có bộ đếm máy:

  | Mục | Đã dùng | Dành sẵn | Trần | Ghi chú |
  |---|---:|---:|---:|---|
  | Lời gọi reviewer | 1 (`dac_ta/1`, Codex Astra xhigh) | 1 (`dac_ta/2` của r2, lời gọi thứ 2 dự kiến tại thời điểm chụp) | | |
  | Lời gọi executor | 0 | | | chưa có vòng thi công |
  | Invocation của local controller (ADR-0029:10–11) | `KHONG_DO_DUOC` | | | phiên điều phối và phiên giữ gói; không bộ đếm máy |
  | Worker song song | 0 | 1 | 2 | reviewer đặc tả |
  | Phút thật | tính tới lúc nộp | | 360 | từ 16:13:17Z |
  | Packet | 1 | | 20 | `wp1685-so-khoe` |
  | Lời gọi Codex mã (ADR-0069 Q2) | 0 | | 5 | |
  | Lời gọi review đặc tả revision 1 | 1 | 0 | 2 | revision đóng |
  | Lời gọi review đặc tả revision 2 | 0 | 1 | 2 | |
  | Revision đặc tả đã review | 1 | 1 | 3 | |

  Ba dòng tổng, tách khỏi thứ tự reviewer:

  | Dòng tổng | Giá trị |
  |---|---|
  | Tổng invocation đã xác minh | 1 |
  | Số hàng `KHONG_DO_DUOC` | 1 (local controller) |
  | Phần còn lại của 30 | `KHONG_DO_DUOC` khi còn hàng chưa đo |

  Hệ quả cho reservation ở `Thi công`: khi phần còn lại còn `KHONG_DO_DUOC`, người niêm không chứng minh được "mission còn
  đủ lời gọi agent", nên không cấp vòng 1 và hỏi chủ kho theo E2 (đo controller, hay quyết ngân sách mission bằng lệnh có
  thẩm quyền theo ADR-0029:11–12).

  Thời gian chạy của từng lời gọi agent: `KHONG_DO_DUOC` bằng máy; phiên ghi lúc gọi và lúc có verdict vào
  `do-quy-trinh.csv` của chủ kho.

  **Checkpoint bản trình r3, 14/12/2026.** Ref chuẩn `c83e904cbdbd05127a7cf10db793c7f77e0739a7`. Sổ #1707 ghi hai revision đã review chính thức: r1 dùng 1 lời gọi, r2 dùng 1 lời gọi. Các bản r3 và bản nháp đổi vai chỉ qua rà kỹ thuật; #1711 đã đóng và chưa có `dac_ta/3`. Bản này là ứng viên lượt chính thức thứ ba, chưa dùng lượt hoặc reservation. Giữ nguyên bốn trục ADR-0069. Hội tụ r1 → r2 là 2/5, 40%. Tổng invocation lịch sử của Mission 3 chưa đo được. Cửa sổ, sổ quota và reviewer độc lập cần được xác minh trước khi gửi.
- **Tuyến thi công và review mã chưa đo cho revision đề xuất.** Xác minh Antigravity Gemini và Claude Code Opus 5.5 ở hai checkout riêng, cùng tuyến Codex Astra `xhigh` ở checkout review chỉ đọc; đo khả năng chạy và quota trước khi xin lease.
- **Dẫn dòng đã kiểm bằng script.** Mọi dẫn chiếu `R:`, `RT:`, `W:`, `H:`, `P:` của bản này được một script đối chiếu với
  blob tại `040977f5` (tệp, dòng, chuỗi kỳ vọng) trước khi nộp; kết quả ghi trong hàng *soạn r2*.
- **Hành vi thật chưa đo trên máy thật.** Packet này chỉ kiểm bằng lớp giả lập; phép đo thật thuộc `wp1685-tach-b`: độ bền
  tên mục và dấu trên NTFS và ext4 qua WSL2, ACL và cờ `+a`/`+i` thật, định danh đối tượng sau sao lưu và khôi phục thật,
  đồng hồ và thời gian thật của chuỗi W, và mọi ca native kế thừa ở `nghiem_thu` 5.

## Đối chiếu dac_ta/2 trong bản thảo r3

Bảng dưới nêu ứng viên sửa và phép đo dự kiến. Kết luận bốn nhãn thuộc lượt review độc lập. Chỉ dùng baseline B để đọc mã lịch sử và master ghim để đọc quy trình.

| ID | Thay đổi r3 | Tiền kiểm cần giữ |
|---|---|---|
| S4 | Mục 2 tách H, cờ publish và hạn dọn | Release → publish đầu → từ chối publish thứ hai. Thiếu request thì E.cutoff trống; dòng settling muộn không có bảo đảm D. |
| W1 | Bảng W-receipt dùng mốc đọc duy nhất và kiểm đầy đủ thứ tự | Khoảng dưới H dùng tick đọc, không phải tick dựng. Ca đổi riêng tick đọc trước dấu hoặc tick dựng trước xả bị chặn. |
| BB1 | Pin giữ mapping profile và thêm so_key | Cùng profile với hai digest phê duyệt giữ cùng đường sổ. HEAD, tree và build lệch lần lượt phải bị phát hiện. |
| BB2 | E-tick kiểm đủ quan sát và cửa quyết định | Tám phản chứng/đối chứng của verdict r2 cộng quan sát trước inflight, NaN. |
| CC1 | Pin/digest đọc lại dưới cùng khóa | A qualify pin cũ, operator cài pin mới rồi chết trước operator; A lấy khóa và từ chối trước inflight. |
| CC2 | Kiểm chứng nhận trên mọi tiền tố, kể cả trước ket | xac có rc 1, xong đủ cấu trúc, ket vẫn bị chặn do biên nhận, không do độ dài. |
| CC3 | W-settle tách mốc W đọc được khỏi mốc sổ runner kiểm dưới khóa | t46(11) chỉ thay quyet_luc của dòng lên sau tick đọc. Có đối chứng đúng với cùng dữ liệu còn lại. |
| S10 | Bảng ưu tiên áp từ chối RC 4 trước lỗi chung | T37 đo âm tại đường cố định. RT đo cả hai vế bằng cùng đường qualification/admission được tiêm fixture. |
| T3 | Ca phân biệt mutate đúng một điều kiện, ghi lý do hoặc bước thực đã đi | So bản gốc với tất cả mutant cùng nhóm; m-xong-2 gộp m-ket-1. Không lấy số lượng ca thay cho độ phân biệt. |
| BB4 | Nhóm G theo dấu thực và mốc quan sát | G11 không dấu, lỗi đọc sau khi dấu đã bền thuộc G13; G3 chỉ cấm đặt dấu của mục bị chặn; G5 và t80 tách riêng; G14 ghi tại C rồi đo riêng trạng thái sau. |
| CC4 | Hai mốc diff cụ thể và riêng kiểm checkout sạch | Bản sạch vẫn phải phát hiện whitespace trong diff của đúng commit ứng viên. |
| BB5 | Bảng write_set là nơi duy nhất quyết định trần hay phạm vi | 14 đường dẫn từ nền; 4 thay đổi từ B; so độc lập blob/mode 10 tệp giữ. |

### Quy trình hiện hành ghi theo master

Đã đọc ADR-0029, ADR-0060, ADR-0062, ADR-0068 và ADR-0069 tại `c83e904cbdbd05127a7cf10db793c7f77e0739a7`. ADR-0062 N1–N4 chi phối kích hoạt mặc định của ADR-0060, đóng băng ADR-0054, giữ các cổng tại chỗ và cách đếm push. ADR-0068 Q1 yêu cầu verdict theo lớp và đối chiếu từng finding bằng bốn nhãn. ADR-0069 Q2–Q6 giữ số lượt, sổ xét lại và trần ngay cả khi thay Dispatcher.

Thứ tự nghiệp vụ: (1) xác minh Mission/quota rồi review độc lập r3 theo đúng SHA-256; (2) sau approve trình duyệt băm E5, gồm phần quyền và ngoại lệ cần xác nhận; (3) kiểm write set và cấp lease bằng quyết định E5 riêng; (4) thi công và review mã ngoại tuyến trên exact SHA; (5) packet này kết thúc ở approve mã, điều kiện M5/M12 áp nếu đẩy ứng viên lên nhánh lease; (6) native, M3/M4, CI/M9, audit và land giữ cho wp1685-tach-b, với M7 riêng trên exact head và readback M8 ở giai đoạn thích hợp.

Mô hình ở workspace là tiền kiểm thiết kế, dùng dữ liệu tổng hợp trong bộ nhớ. Mô hình không chứng minh độ bền hệ thống tệp, ACL, thời gian native hoặc hành vi sản phẩm và không thay bộ mutant sản phẩm. Kết quả mô hình cần đi cùng các khoảng chưa đo trong biên nhận.

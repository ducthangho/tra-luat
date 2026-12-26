verdict: changes_requested
reviewed_sha: 0812dc0f45edffbce6df5bc55763ea04f9ccada3
spec_sha256: 058f9333e824e0d6218aaf5afc4b82a18d8e13bfa1488c9d86ddb169cb689a1a

## Kết luận tạm trước bộ đầy đủ

T chấp nhận phản hồi REST báo đã đóng nhưng thiếu hoặc sai số Issue, hoặc là PR. Chạy khô với thư mục đủ tuổi cho `se_lam`, B với cùng `gh` lỗi dừng rc 3. Qua bộ bọc, gương lệch dai dẳng đo 9 lần, và REST trả 403 ở nhánh mặc định gây hai GET thay vì một. Ba ca mới đều xanh trên T và đỏ đúng tín hiệu trên B. Các điểm này cần revision đặc tả và bản vá mới. Kết quả bộ Linux sau đó được ghi ở BẢNG ĐO.

## Mỏ neo và phạm vi

- Đặc tả trong worktree và tại commit cùng băm như trên. Tree của commit review là `e77e7c45e8be216291861a2cdc75b5b1911e353e`. B dùng cây này trong phép đo. Mã T được đo tại commit dựng cục bộ `bb99c0362fd37121794eaef22720cc8e216b3905`, tree `bfc9a2d2eb7eb50ae15c8a08ec709a66d932cf3e`. Đây là cây dựng để review nội dung, chưa phải B/T có lease.
- Bản vá có SHA-256 `5989b22615cef2f52ae5bfafaa22eaf8e67081e664e30c1d322bd90896258a65`. Hai blob ở B là `c0f3a3952c790909ae5fadfff800106139cf9e22` và `0a61eeceb4f87e0ffcba16b5e59b0044034b761e`. Hai blob ở T là `6b27f460d7e9c62e0f1e7f18e2b4bfc19b621eae` và `4a2c452365846301a6c7b9106790f901f5154829`. Mode cả bốn là `100644`, theo A1.
- Reviewer độc lập `openai_codex`, họ `gpt`, GPT-6, `codex_cli`, transport `machine` theo bản ghi lượt. Linux, CPython 3.13.18, thêm 3.11.18 cho kiểm chứng JSON. Bản sao và `TMPDIR` nằm dưới `review-scratch/`. Hai cây nguồn dùng chỉ đọc. Các phép đo REST dùng phản hồi giả, Git dùng kho cục bộ. Các phản chứng về gỡ chỉ chạy khô.

## BẢNG LỚP

| class_slug | Finding | Mức mở cao nhất | Nguồn, quét lớp và phép kiểm đóng |
|---|---|---|---|
| `rest-khong-xac-minh-doi-tuong` | F01 | P1 | Mới. Quét nhánh mặc định, Issue thiếu/sai định danh, PR cùng số và chuyển hướng. Đóng khi đối chứng đúng vẫn chạy, đối chứng sai giữ thư mục hoặc dừng trước tiền đo. |
| `long-vong-thu-lai` | F02 | P2 | Mới. Quét giới hạn gương của B/T có/không bộ bọc, lỗi Git và GET ở cả hai pha. Đóng khi mỗi lớp gọi chỉ còn một bên nắm lần thử và test đếm lệnh thực. |
| `loi-doc-github-khong-duoc-xu-ly` | F03 | P2 | Kế thừa F22 wp1901, đã xuất hiện một lần. Quét lỗi từ mở kết nối, đọc thân, UTF-8 và JSON ở hai pha. Đóng khi lỗi đã biết được chuẩn hoá tại adapter và lỗi ở một Issue vẫn để biên nhận cho mục khác. |
| `phan-loai-loi-va-trang-thai-tung-ung-vien` | F04 | P2 | Kế thừa hai lần. Quét Issue mở, thiếu/sai `state`, không phải object, lỗi giao vận. Đóng khi phân biệt Issue mở với chưa biết trạng thái. |
| `nghiem-thu-khong-phu-tung-chot` | F05 | P2 | Kế thừa hai lần, gồm F23 wp1901. Quét A1–A5, gh khỏe/hỏng, gương khớp sớm, phân hạng mutant, biên nhận và cặp Windows. Đóng khi đối chứng làm từng chốt đỏ và giữ riêng Windows CI. |
| `pham-vi-tham-quyen-xoa` | F06 | P2 | Mới. Quét hậu quả D5/D7/D8, E2/E4/E5, duyệt băm, lease, audit và merge. Đóng khi đặc tả xác định phạm vi theo hậu quả đã kiểm chứng và ghi đúng thẩm quyền. |

6 finding mở thuộc 6 lớp. Theo ADR-0069 Q3–Q6, hai lớp kế thừa hai lần ở F04/F05 đến lần xuất hiện thứ ba khi tính cả lịch sử kế thừa. Mỗi lớp cần mục `xet_lai_cach_lam` neo lượt này do phiên điều phối ghi. Đây là lượt kế nhiệm đầu tiên của hai lớp, chưa tới lần thứ ba trong wp1995 (lần thứ năm theo Q4). Sáu lớp kế thừa còn lại đã được so phạm vi thay đổi và chốt liên quan, chưa có finding mới cùng cơ chế trong lượt này.

## FINDING

### F01 · P1 · `rest-khong-xac-minh-doi-tuong` · G2, G3, pham_vi_e

Sau khi `gh` lỗi, adapter ở T 94–109 chỉ xác nhận JSON là object. Nhánh mặc định được kiểm truthiness ở 186–191. Issue được coi là đóng chỉ từ `state` ở 737–744. Với dấu Issue 9 và thư mục hơn 24 giờ, phản hồi chỉ có `state: closed`, sai `number` hoặc mang `pull_request` đều cho `se_lam`. B với `gh` lỗi dừng rc 3. Phép đo chuyển hướng cũng cho `se_lam` sau khi urllib tự gọi một URL ngoài host dự kiến. Đây là bằng chứng yếu hơn điều kiện “Issue đã đóng”.

Đường nhánh cũng dùng chung giả định. Trong kho thử, HEAD của remote là `master`, clone đang checkout `x`, `origin/x` chứa `master`. REST trả `default_branch: x` thì T ghi `se_lam` cho chính nhánh cục bộ `master`. B khi `gh` khỏe trả `master` thì không lên mục này, B khi `gh` hỏng dừng rc 3. T cũng đi qua tiền đo với `default_branch: true` hoặc tên ref không tồn tại. Nếu chạy thật, nhánh sai đi tới `git update-ref -d` (T 784), thư mục sai đi tới sao lưu và `rmtree` (T 759–761) khi đủ các chốt còn lại. Hai quan sát đều là chạy khô.

Ràng buộc REST vào đúng endpoint và định danh trả lời. Chặn chuyển hướng nếu hợp đồng là một GET tới URL đã định. Kiểm kiểu và đối chiếu nhánh mặc định với HEAD có symref của remote trong cùng tiền đo, rồi dừng nếu thiếu hoặc bất đồng. Với Issue, kiểm kho và số đã yêu cầu, từ chối PR. Ví dụ cho chốt số và loại (cùng với kiểm kho và `state` ở F04):

```python
if type(obj.get("number")) is not int or obj["number"] != expected or "pull_request" in obj:
    raise Dung(3, "REST không xác nhận đúng Issue")
```

Thêm ca nhánh `master` không được đánh dấu dù `x` là ref hợp lệ, và ca Issue sai số/loại/đích trả `khong_do_duoc/D8.dau` dù JSON nói đã đóng.

### F02 · P2 · `long-vong-thu-lai` · G1, G2, A4

`boc.py:74–82` gọi lại gương tối đa ba lượt. Hàm nó gọi ở T 165–177 tự đo tối đa ba lần. Lệch dai dẳng cho 9 fetch và 9 `ls-remote` trên T có bộ bọc, so với 3/3 trên B có bộ bọc. T không bọc dừng đúng sau 3/3. Ở đối chứng chỉ khớp lần thứ tư, T có bộ bọc tiếp tục và ra rc 0 có biên nhận, còn B có bộ bọc và T trực tiếp đều rc 3 sau ba lần và không biên nhận. Khi T bọc gặp REST 403, lớp `gh` của bộ bọc đã gọi REST rồi ném `Dung`. T bắt lại và gửi GET thứ hai cho cùng phép đọc. Phản chứng đo hai GET ở cửa repo và rc 3. Nếu chỉ Issue trả 403, T có bộ bọc gửi hai GET cho Issue, T trực tiếp gửi một, cả hai vẫn ghi `khong_do_duoc/D8.dau`. Trên T không bọc, phép thử chuyển hướng đo thêm một GET ngoài host ở cửa Issue (F01). Các đường này làm tăng lượt fetch hay quota REST đúng lúc phép đọc đang lỗi.

Chỉ định một bên sở hữu việc thử lại cho cả giới hạn gương và đường dự phòng GET. Nếu bộ bọc vẫn dùng với B, có thể thêm chuyển tiếp theo khả năng đã công bố của mã, chẳng hạn `if not getattr(m, "DON_RAC_OWNS_READ_RETRIES", False): ...` trước khi gắn hai hàm bọc. Đồng bộ bản chuyển tiếp với A4, hoặc giới hạn dẫn nhập mã mới tới nơi có đúng một tầng xử lý. Dùng opener không theo 3xx cho hợp đồng một GET. Đếm fetch và GET cả khi bọc, gồm ref khớp lần 1, lệch hết giới hạn, Git lỗi, HTTP 403/429 và 3xx.

### F03 · P2 · `loi-doc-github-khong-duoc-xu-ly` · G3, F22 wp1901

Trên T trực tiếp, `IncompleteRead` từ `read()` hiện đi đúng cả hai pha. `RecursionError` từ bộ giải JSON vẫn thoát qua T 108 và `main` 863–884. Trong phép đo một object lồng sâu, cả CPython 3.13.18 và 3.11.18 đều mất biên nhận ở pha Issue và thoát ngoại lệ ở pha repo thay vì rc 3. Khi ứng viên đầu đã được ghi vào biên nhận trong bộ nhớ, lỗi ở ứng viên thứ hai cũng làm mất biên nhận cả lượt. Chạy thật sẽ mất dấu các mục đã thao tác trước đó. File log chỉ ghi kết quả chạy khô. Bộ bọc còn làm `IncompleteRead` thoát ngoài G3 như đặc tả §65 đã ghi, xem phần lỗi kế thừa.

Chuẩn hóa lỗi tại một adapter cho cả kết nối, thân và parse. Bắt `RecursionError` quanh parse và giới hạn kích thước/thể thức thân trước khi cấp quyền dựa trên dữ liệu. Ví dụ cho phần giải mã:

```python
try:
    obj = json.loads(body.decode("utf-8"))
except (ValueError, RecursionError) as exc:
    raise Dung(3, f"REST trả JSON không đọc được: {exc}") from None
```

Khi giới hạn thân, phải phân biệt đọc đầy đủ với thân bị cắt và giữ các ngoại lệ giao vận đã bắt. Kiểm cả hai pha và cặp hai ứng viên: mục đầu có kết quả, mục lỗi là `khong_do_duoc/D8.dau`, biên nhận vẫn ghi được.

### F04 · P2 · `phan-loai-loi-va-trang-thai-tung-ung-vien` · G3

REST trả đúng số Issue, nhưng không có `state` hoặc `state: pending`, hiện được ghi `giu/D8.dau` với lời “Issue chưa đóng”, giống một Issue đã xác nhận mở. Cả hai giữ thư mục, nhưng biên nhận báo một trạng thái chưa đo được thành kết luận về Issue. Biên nhận mất tín hiệu cần điều tra hoặc đo lại. Phản chứng `rest` cho rc 0 và `giu/D8.dau` ở cả hai phản hồi, trong khi lỗi UTF-8 và object sai hình cho `khong_do_duoc/D8.dau`.

Sau khi xác nhận đúng Issue, biểu diễn ba trạng thái riêng trong adapter hoặc ở đường gọi. Ví dụ `if obj.get("state") not in ("open", "closed"): raise Dung(3, "không đọc được trạng thái Issue")`. Giữ `open` ở `giu`, lỗi trường bắt buộc ở `khong_do_duoc`. Canh cả biên nhận của ứng viên kế tiếp.

### F05 · P2 · `nghiem-thu-khong-phu-tung-chot` · A2–A4

Bộ ca mới kiểm đúng các đột biến khai trong bảng, nhưng `w01` chỉ làm khớp ở lần 3 hoặc không khớp lần nào. Đột biến bắt buộc đợi tới lần 3 qua cả `w01` và `n01`. Đối chứng riêng trên gương đã khớp đo 1 `ls-remote` ở T và 3 ở đột biến. `w02` và `w03` luôn làm `gh` hỏng, nên hai ca cũng cho qua đột biến bỏ hẳn `gh`. Phản hồi `w02` trộn `default_branch` và `state` trong cùng object cho cả hai endpoint, nên đột biến coi mọi trạng thái ngoài `open` là đóng qua cả hai ca. `w03` không xác nhận vắng biên nhận ở lỗi tiền đo và chỉ dựng một ứng viên, nên chưa đo chốt vẫn xét mục kế tiếp. A4 đường thành công không đo số lần thử chồng của F02. Nếu các đột biến này lọt qua A2/A3/A4, công cụ có thể vượt giới hạn thử lại, bỏ đường chính dù `gh` đang khỏe, hoặc coi trạng thái chưa biết là đủ điều kiện gỡ.

Mở rộng ca bằng ma trận nhỏ cho từng endpoint: `gh` khỏe và 0 GET, `gh` lỗi và 1 GET, GET lỗi thì kiểm rc, biên nhận và từng ứng viên. Dùng đúng schema của từng endpoint, thêm ref khớp lần 1 và lần 2, lỗi `fetch`/`ls-remote`, và ca bọc có lỗi. Chạy ít nhất ba đột biến sống sót ở trên trên các đối chứng mới và yêu cầu tín hiệu `DO:<ca>:`. Với chia mảnh, gom kết quả từ tất cả `XONG` và chặn nếu có `HONG`; bản runner hiện trả rc 0 ngay cả khi các ca dưới B đỏ. Giữ bằng chứng cặp Windows và Windows CI trên đúng SHA như A3.

### F06 · P2 · `pham-vi-tham-quyen-xoa` · pham_vi_e, E2

§115–118 suy “không chạm E4” từ việc test chạy khô và mệnh đề điều kiện xoá không đổi. F01 cho thấy thay đổi đường chứng minh điều kiện gỡ thực tế. Lệnh chịu ảnh hưởng là `don_rac.py may --ap-dung` với nhánh cục bộ và thư mục dưới gốc clone đã cấu hình. Sao lưu thư mục có thể giúp khôi phục tệp, nhưng không bảo đảm khôi phục nguyên trạng thao tác và ref. ADR-0070 D9 chỉ loại rõ dọn nhánh theo D5 và tạo tag theo D4 khỏi E4. Hồ sơ wp1901 r4 §187 đánh giá gỡ thư mục thật là E4. Dùng kết luận “không chạm E4” ở r1 có thể đưa chính thay đổi này qua nhánh uỷ quyền tự cấp lease/merge cho trường hợp không E4 trong ADR-0067 QĐ4–5.

Xác minh và ghi lại phạm vi theo hậu quả khi chạy thật, với đích, cách hoàn tác và căn cứ uỷ quyền. Khi còn phản chứng F01 hoặc chưa làm rõ quyền cho đường gỡ này, giữ bước chủ kho duyệt neo SHA theo E4. Không có diff đổi thẩm quyền cổng hay danh sách người có quyền, nên E5 không phát sinh. Tách căn cứ cho từng mục §115: phê duyệt băm vì thiếu phạm vi đã được duyệt theo QĐ2 là điều kiện riêng, không gắn nhãn E2 cho mọi quyết định. E2 dành cho thiếu máy/quota/quyền, như Windows offline quá hạn hoặc cổng chỉ chủ kho có quyền. Lease theo QĐ5 nếu thật sự phủ packet và write set đã được quét, nếu không phải lấy quyền tương ứng. Miễn cổng, audit và quyết định merge dùng đúng loại biên nhận và đúng SHA. Không có readback Issue để xác minh ngoại tuyến phạm vi plan hoặc uỷ quyền hiện tại.

## Đối chiếu G1–G4

| Mục | Đối chiếu với T |
|---|---|
| G1 | T 156–177: fetch cả heads/tags có prune/force, đọc `ls-remote --heads`, so nguyên tập cặp tên/SHA như B. Ra khỏi vòng ngay lần khớp, 3 lần tối đa và không sleep trong hàm. Lệch cả ba ném `Dung(3)`, không có biên nhận. Lỗi lệnh Git không được bắt để thử lại. Ba lệnh đều dựng `TienDo`. Khi dùng bộ bọc, giới hạn G1 sai theo F02. |
| G2 | T 94–109, 186, 738: `may` dùng `gh` trước, khi `Dung` mới tạo Request GET tới API với Accept/User-Agent, không đặt Authorization. `nhanh` và `pr` gọi `gh` trực tiếp, không đi vào REST dự phòng. w02 kiểm URL/phương thức/header tại chỗ gọi. Mệnh đề đúng một GET tới host ấy không giữ khi urllib theo redirect hoặc bộ bọc đã thử REST (F01–F02). |
| G3 | T 108–109 chuẩn hóa lỗi thông thường. Lỗi ở tiền đo tới `main` và ra rc 3 trước vòng thư mục. Lỗi Issue đã chuẩn hóa được bắt ở T 739–741, giữ mục và vẫn có biên nhận, kể cả khi còn mục kế. JSON lồng quá sâu thoát ngoại lệ (F03). Object có trường sai có thể bị coi là đủ điều kiện hoặc bị ghi nhầm loại trạng thái (F01, F04). |
| G4 | T 190 bỏ `gh_trang(.../pulls)` trong `may` ở cả đường lịch và `--packet`. `may --packet` lấy nhánh theo lease, không đọc `pr_mo`. `nhanh` dùng danh sách ở D5, `pr` dùng trong cả hai chế độ. Đối chứng cho danh sách PR lỗi làm B rc 3 nhưng T vẫn xét đúng Issue. |

## Phân loại lỗi REST và lỗi đã có ở B

- `urlopen`: `URLError`, `HTTPError` (gồm 403/429 và 4xx/5xx sau xử lý redirect), DNS, TLS xác thực, timeout và lỗi kết nối thông thường đi qua `OSError`. `InvalidURL`, lỗi status line/header như `BadStatusLine` hay `LineTooLong` thuộc `HTTPException`. `RemoteDisconnected` cũng thuộc `HTTPException` và `OSError` qua các lớp nền.
- `read()`: `IncompleteRead` khi thân thiếu, kể cả chunk bị ngắt, nằm trong `HTTPException`. Timeout/reset/TLS đi qua `OSError`. Đã đo phản hồi thật của `http.client.HTTPResponse` với thân rỗng và Content-Length vượt cỡ trên hai CPython, kết quả vẫn được chuyển sang `Dung`. Không kết luận mọi phiên bản Python hay giới hạn tài nguyên đều giống nhau.
- Sau `read()`: UTF-8 sai, JSON cú pháp sai và giá trị ngoài object đi qua `ValueError`. `RecursionError` đã đo lọt ở cả hai pha. Đọc không giới hạn cũng có thể cạn bộ nhớ (`MemoryError`) hoặc bị hệ điều hành dừng. **KHÔNG ĐO ĐƯỢC** đường cần thân thực sự lớn/áp lực bộ nhớ an toàn trong lượt này. Chuyển hướng là phản hồi được thư viện theo mặc định, không phải ngoại lệ. Object có `state: closed` nhưng thiếu/sai số, là PR, hoặc đến từ đích khác đã cho `se_lam`.
- Có sẵn ở B: tag đổi sau fetch nằm ngoài tập so heads, gương không được khóa giữa so sánh và đọc sau đó, `gh` trả JSON hợp lệ sai kiểu hoặc sai trường có thể đã làm mất kết quả hoặc dẫn đến đo sai. F01/F04 xét việc T đưa cùng điểm yếu sang đường REST mới khi B trực tiếp đã dừng. Qua bộ bọc, lỗi `IncompleteRead` có thể thoát cả ở B lẫn T; §65 đã khai rõ. Riêng lỗi lớp bị nhân lần thử trên T có bộ bọc là F02.
- Với mạng, kho thật, nội dung đồng thời ở máy chủ và dữ liệu cần dựng hỏng phức tạp, chỉ đối chiếu cơ chế. **KHÔNG ĐO ĐƯỢC** phản hồi GitHub thật khi chuyển kho/Issue, giới hạn tài nguyên sản xuất, hay các lỗi hệ thống tệp Windows đã tách sang packet khác.

## BẢNG SĂN

Lệnh chạy từ gốc sandbox, với `TMPDIR=$PWD/review-scratch/tmp`. Dòng trích lấy từ log của phép đo. `rc=0` của chương trình đối chứng nghĩa là chương trình đo đã chạy xong; kết quả thao tác và biên nhận nằm trên từng dòng tương ứng.

| Hướng độc lập | Lệnh | Output thật, trích |
|---|---|---|
| Gương khớp / lệch / Git lỗi, có và không có bộ bọc | `python3 -B review-scratch/probe.py mirror` | `MIRROR T match (0, [('giu', 'D8.dau')]) fetch 1 ls-remote 1` · `MIRROR T fetch-error (3, 'no-receipt') fetch 1 ls-remote 0` · `MIRROR T ls-remote-error (3, 'no-receipt') fetch 1 ls-remote 1` · `MIRROR T+boc permanent-mismatch (3, 'no-receipt') fetch 9 ls-remote 9` |
| Nội dung và mode | `bash review-scratch/a1.sh` | `cmp A1 rc=0` · `dung: A1 DAT bfc9a2d2eb7eb50ae15c8a08ec709a66d932cf3e` · `cay-sai: A1 DO: T co cay c23af3a368856dfbd090dc23138268a70f6ca5b6, dung ra bfc9a2d2eb7eb50ae15c8a08ec709a66d932cf3e` · `mode-sai: A1 DO: mode sai o 1bac85069ab49bf21f92dcc9bfac1077d659babb: 100644`, dòng tiếp `100755` |
| Định danh và trạng thái Issue | `python3 -B review-scratch/probe.py rest` | `REST issue-wrong-number T (0, [('se_lam', None)]) B (3, 'no-receipt')` · `REST issue-actually-pr T (0, [('se_lam', None)]) B (3, 'no-receipt')` · `REST issue-missing-state T (0, [('giu', 'D8.dau')]) B (3, 'no-receipt')` |
| Nhánh mặc định đúng nhưng REST báo ref khác | `python3 -B review-scratch/edge.py default` | `BRANCH remote refs/heads/master local refs/heads/x` · `BRANCH T gh-fails x (0, [('giu', 'D8.dau'), ('se_lam', None)])` · `BRANCH targets ['master']` |
| Giới hạn GET và đích sau 3xx | `python3 -B review-scratch/edge.py redirect` | `REDIRECT T (0, [('se_lam', None)]) [('GET', 'api.github.com', '/repos/o/r'), ('GET', 'api.github.com', '/repos/o/r/issues/9'), ('GET', 'example.invalid', '/elsewhere')]` |
| Phân loại ngoại lệ ở hai pha | `python3 -B review-scratch/edge.py boundary` và `/usr/bin/python3.11 -B review-scratch/edge.py boundary` | Hai bản đều ra `BOUNDARY deep-JSON repo ('RecursionError', 'no-receipt')` và `BOUNDARY deep-JSON issue ('RecursionError', 'no-receipt')`. Đối chứng `BOUNDARY urlopen-invalid-url issue (0, [('khong_do_duoc', 'D8.dau')])`. |
| Lỗi Issue ở đầu/cuối vòng | `python3 -B review-scratch/edge.py two-issues` | `TWO bad-first (0, [('khong_do_duoc', 'D8.dau'), ('se_lam', None)]) directories ['t', 'z']` · `TWO deep-last ('RecursionError', 'no-receipt') directories ['t', 'z']` |
| G4 với gh khỏe và danh sách PR lỗi | `python3 -B review-scratch/edge.py g4` | `G4 B (3, 'no-receipt') ['repos/o/r', 'repos/o/r/pulls?state=open&per_page=100&page=1']` · `G4 T (0, [('giu', 'D8.dau')]) ['repos/o/r', 'repos/o/r/issues/9']` |
| Đột biến thêm ngoài 11 đột biến mới | `python3 -B review-scratch/probe.py mutations` | `MUTANT retry_after_first_match n01_so_tap_ten_va_sha SONG_SOT` · `MUTANT skip_gh_first w02_gh_hong_thi_may_doc_an_danh SONG_SOT` · `MUTANT ignore_bad_state w03_rest_an_danh_cung_hong SONG_SOT` · `ORACLE first-match ls-remote 1` · `ORACLE first-match mutant (0, [('giu', 'D8.dau')]) ls-remote 3` |
| T tương thích bộ bọc ở ca chuẩn, khác khi REST lỗi | `python3 -B review-scratch/probe.py a4` | `A4/wrapper T+boc success (0, [('giu', 'D8.tuoi')]) GET [('repo', 'GET', False), ('issue', 'GET', False)]` · `A4/wrapper T+boc urlopen-http-error (3, 'no-receipt') GET [('repo', 'GET', False), ('repo', 'GET', False)]` |
| A5 hai lệnh theo thứ tự workflow | `python3 -B review-scratch/edge.py a5` | `A5 matching nhanh rc 0 receipt True` · `A5 matching pr rc 0 receipt True` · `A5 persistent-mismatch nhanh rc 3 receipt False` · `A5 persistent-mismatch pr not_run` |

## BẢNG ĐO

| Tiêu chí | Trạng thái và bằng chứng |
|---|---|
| A1 | **Đạt nội dung.** Khối trong đặc tả khớp từng byte với script khi thay bốn chỗ điền cuối bằng `"$@"`. Kho cục bộ độc lập có đối tượng B và T. Cây đúng ra `A1 DAT`, cây thêm tệp, cây sai mode, cây thiếu tệp đều ra `A1 DO`. Cả bốn rc 0 theo hợp đồng đọc dòng. Bản A1 có `env -i`, nên đặt shim `mktemp` trên PATH để thư mục tạm nằm trong sandbox. Shim gọi đúng binary hệ thống và chỉ đặt lại TMPDIR. |
| A2, từng ca | **Đạt đối chứng.** `python3 -B cay-T/ops/don_rac_test.py --mot-ca <ID>`, rồi lần lượt đặt `DON_RAC_MA=$PWD/cay-kho/ops/don_rac.py` cho cùng lệnh. w01/w02/w03 trên T đều rc 0; trên B cả ba rc 3 với `DO:w01_guong_lech_thi_fetch_lai:nhanh: rc=3 mong 0`, `DO:w02_gh_hong_thi_may_doc_an_danh:may: rc=3 mong 0`, `DO:w03_rest_an_danh_cung_hong:may: rc=3 mong 0`. |
| A2, đột biến mới | **Đạt các đối chứng đã khai.** `python3 -B manh.py cay-T <i> 4 w` chạy đồng thời bốn mảnh. Tổng 3/3 ca và 17/17 đột biến mang tiền tố w, gồm đúng 11 mới và 6 đã có. Cả bốn rc 0, không có `HONG`. Ba đột biến tự thêm sống ở các ca liên quan, xem F05. |
| A2, bộ đầy đủ | **Đạt trên cây dựng cục bộ.** Sau khi ghi kết luận tạm, chạy đồng thời `python3 -B manh.py cay-T <i> 4`. Các bộ (ca, đột biến, tự kiểm) theo mảnh là (20/20, 39/39, 2/2), (20/20, 39/39, 2/2), (19/19, 40/40, 2/2), (19/19, 40/40, 1/1). Tổng 78/78, 158/158, 7/7. Mỗi rc 0, không có `HONG`. Lấy tổng từ `XONG` của bốn mảnh theo lựa chọn chia mảnh của A2. |
| A2, lint và cổng ngoài phiên | Ruff đúng bản CI ghim 0.17.8. `python3 -B -m ruff check --no-cache --select F cay-T/ops/don_rac.py cay-T/ops/don_rac_test.py` ra `All checks passed!`, rc 0. `git diff --check B T` rc 0. `scripts/tl.py --selftest` theo chỉ thị lượt review là **không chạy**. CI PR, `full_mutant_audit` theo đúng run/SHA, connector/audit chính thức **KHÔNG ĐO ĐƯỢC**. Mã cổng địa phương phân loại `M9/K7 True` trên diff. Bộ test cục bộ chưa thay K7. |
| A3 | **KHÔNG ĐO ĐƯỢC nghiệm thu.** Log soạn ASUS có đúng ba ID T đạt/B đỏ, nhưng không có SHA commit B/T, mã thoát từng ca hay dòng `DO:<tên ca>:`. Chi tiết dưới CHỐT WINDOWS. |
| A4 | **Đạt ca chuẩn cục bộ.** `python3 -B boc.py "$PWD/cay-T/ops/don_rac.py" may --help` ra `usage: don_rac.py may`, rc 0. Với repo bare cục bộ, `gh` giả thoát 4 và hai phản hồi REST giả, T có/không bộ bọc cùng rc 0, một mục `giu/D8.tuoi`; B trực tiếp rc 3 và không biên nhận. Có phản chứng ngoài ca chuẩn ở F02. A4 trên kho thật **KHÔNG ĐO ĐƯỢC**. |
| A5 | **KHÔNG ĐO ĐƯỢC sau land.** Thay thế cục bộ cho thấy gương khớp thì cả hai rc 0 và có hai biên nhận, gương lệch dai dẳng thì `nhanh` rc 3 và không biên nhận. Hai lệnh nằm trong cùng một bước workflow với `set -e`, nên `pr` ở phản chứng là `not_run`. A5 đỏ trong trường hợp lệch này. Tách lỗi khác gương theo lý do và ghi đúng trạng thái lệnh thứ hai. Một lượt lịch khớp ngay chứng minh sức khỏe lượt đó, còn chốt tải lại đã có đối chứng đỏ riêng. |
| Kích thước | **Đạt.** Bản vá và diff cây cùng in `36 15 ops/don_rac.py`, `115 1 ops/don_rac_test.py`: 2 tệp, +151/-16. OID ghi cho ADR-0053 qua ba phép đo (tệp có tại commit, không có tại cha, commit là tổ tiên của mốc review). Dưới 6 tệp/+450, và cũng dưới trần cũ 3 tệp/+300. Không cần `nang_tran`. |
| Thẩm quyền | **Cần sửa.** Xem F06. Không ghi nhận duyệt băm, lease, miễn, audit hoặc quyền merge từ số đo cục bộ. |

## CHỐT WINDOWS

1. Phân loại ADR-0060 M3 theo thứ tự. B..T đổi hai tệp mã `ops/*.py`, nên bước 1 (làn lưu trữ) không khớp. Bước 2 khớp `windows: required` và dòng thêm có `encoding=`. Dừng ở **required**. Hàm `_phan_loai_windows` cũng in `M3 required`.
2. M3(a) chưa xanh. Log ASUS ghi Windows 10.0.26300.0, Python 3.13.1, Git 2.55.0.windows.5 và `LongPaths=1`. Ba blob trong log khớp B/T đã đóng băng. T có 3 dòng `DAT w0…`, B có 3 dòng `DO w0…`. Đây là bằng chứng soạn hữu ích, nhưng thiếu SHA commit B/T theo A3, thiếu mã thoát từng ca và không có dòng `DO:<tên ca>:` ở B. Log cũng chưa đủ để xác nhận cùng một lệnh đúng khuôn nghiệm thu. Tệp đang cho mốc UTC 26-12 trong thân, dù tên tệp ghi 20261227. Không có Windows trong sandbox.
3. Dừng phán định ở (a). Nếu chỉ tính nhãn của log soạn, tập đỏ T rỗng và nằm trong tập đỏ B. Đây chưa phải kết quả M3(b) cho exact B/T, nên chưa có kết luận (c) từ một cặp nghiệm thu hợp lệ. K6 cần JSON ứng viên với đúng SHA, `os: Windows` và các ID `passed` (hoặc dòng miễn của chủ kho); K6 không tự xác nhận phần nền M3(a). A3 cần lưu đủ bằng chứng cho cả hai. Windows CI là nghĩa vụ riêng. Workflow PR thông thường chọn Ubuntu nếu thiếu nhãn `windows`; trên SHA thật cần chứng cứ CI Windows áp dụng hoặc miễn hợp lệ. Không có chứng cứ nào trong lượt ngoại tuyến này.

KET_LUAN: changes_requested

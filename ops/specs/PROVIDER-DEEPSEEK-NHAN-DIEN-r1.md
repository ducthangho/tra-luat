# PROVIDER-DEEPSEEK-NHAN-DIEN r1 — launcher nhận diện DeepSeek, chỉ chạy khi phép kiểm cách ly CHỈ ĐỌC đạt
packet_id: PROVIDER-DEEPSEEK-NHAN-DIEN
revision: 1
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required

Trạng thái: `proposed`, CHƯA đóng băng, chưa có lease. Đặc tả không cấp việc (protocol §3.2, §4). Packet kế nhiệm của
`PROVIDER-DEEPSEEK-LAUNCHER` (#1770) theo đường **tách** của `ADR-0069` Q3 mục 2: #1770 dừng sau hai lượt review Codex
`request_changes` vì năm lớp lặp qua hai lượt (chốt `same_failure_limit: 2`). Chủ kho chọn "Tách và vá" (ghi hộ:
https://github.com/ducthangho/tra-luat/issues/1770#issuecomment-7844661261; mục sổ `khac`: comment `7844677188` trên
#1770). Mọi giờ là UTC ngày 18-12-2026. Nền đo: `origin/master` `177f70dbe5e2b56fcf2b66e26e847d88a65403b8` (15:19Z). Đo
lại trước mỗi bước công bố (đăng băm, cấp lease, merge) — luật L5.

## 1. `packet_id` · `packet_issue`

- `packet_id`: `PROVIDER-DEEPSEEK-NHAN-DIEN`
- `packet_issue`: https://github.com/ducthangho/tra-luat/issues/1771

## 2. `nguon_cap_viec`

Đường tách của `ADR-0069` Q3 mục 2 từ #1770, theo lời chủ kho "Tách và vá" (18-12-2026 ~15:1xZ). Bằng chứng của #1770: hai
verdict Codex và diff hai ứng viên ở `ops/reviews/provider-deepseek-launcher/` trên nhánh
`ops/lease-provider-deepseek-r1-g1-claude` tại `f32117c3147fad98421dc36b822544984a842481`. Đây không phải packet khắc phục
một packet đã land.

## 3. Vấn đề (đo trên nền và trong #1770)

1. **Ghi nhầm danh tính.** `_quyet_dinh_agent` suy provider từ TÊN LỆNH: `claude` ⇒ `anthropic_claude` dù
   `ANTHROPIC_BASE_URL` trỏ `api.deepseek.com` — `run.json` ghi sai họ model của lượt (lớp lỗi `ADR-0050` chặn).
2. **Không khai được DeepSeek.** `--agent deepseek` ⇒ `Chan` "khong hop le".
3. **Chạy DeepSeek không cách ly là rò.** PR #1763 đo: Claude Code tự nối máy chủ MCP trong `.mcp.json` (`api.github.com`,
   `api.githubcopilot.com`) dù có `--strict-mcp-config`; proxy gốc của container gắn token GitHub thật vào các request ấy.
4. **Cách ly có thể mất giữa chừng mà không ai biết.** Đo 15:1xZ: container phiên khởi động lại lúc 15:16:39; luật tường
   lửa theo uid và tiến trình proxy lọc mất, còn user cách ly và quyền thư mục còn. Dưới user cách ly: kết nối thẳng
   Internet không qua proxy `rc=0` (ra được), trong khi phép kiểm "nối thẳng proxy gốc bị chặn" của #1770 vẫn ra `rc=7`
   chỉ vì cổng proxy gốc đã đổi — tức phép kiểm ấy đạt mà không đo gì. Vì vậy phép kiểm phải chạy trước MỌI lượt, và
   phải có phép kiểm mạng thẳng.

## 4. `review_class`

`sensitive` — `.claude/dev/**`, `*.sh`, cổng chạy agent; đo lại bằng `_tinh_lop_tu_write_set` của `ops/lease_publish.py`
trước khi cấp lease.

## 5. `write_set` · trần

```
.claude/dev/launcher.py
.claude/dev/launcher_test.py
.claude/dev/cach_ly.sh
ops/bien_nhan_v2_test.py
docs/GOI_AGENT_DA_NEN.md
```

Năm tệp. Trần `ADR-0053`: 6 tệp / 450 dòng thêm (`git diff --numstat` base..head). Ước 380–440. Vượt ⇒ cắt mục
`docs/GOI_AGENT_DA_NEN.md` (M6) còn một đoạn tối thiểu; vẫn vượt ⇒ tách tiếp theo `ADR-0069` Q3. Không khối `nang_tran`.

## 6. `ngoai_pham_vi`

- Dựng và gỡ hạ tầng cách ly (tạo user, tường lửa, proxy lọc, khoá quyền thư mục): KHÔNG nằm trong kho. Lý do: ở #1770,
  `mo`/`dong` là lớp `hoan-tac-cach-ly-thieu-trang-thai`, mỗi bản vá mở cửa mới (đúng hình dạng "công cụ tự sửa trạng
  thái của người dùng" mà `CLAUDE.md` ghi). Packet này chỉ ĐO điều kiện cách ly, không tạo nó. `loc_proxy.py` không vào kho.
- DeepSeek trong lease (`ops/lease_publish.py`) và trong cổng biên nhận (`ops/bien_nhan_v2.py`: `PROVIDER_CHO_PHEP`,
  `PROVIDER_HOP_DONG`, `HO_MODEL_*`): cần ADR riêng. Không sửa `ops/bien_nhan_v2.py`.
- CLI `dsh`; cách ly trên Windows/macOS (launcher chặn fail-closed); bộ đo `ops/eval-mo-hinh/` của PR #1763.

## 7. `muc_tieu`

1. `.claude/dev/launcher.py` —
   a. bảng mới `_PROVIDER_CHI_LAUNCHER` chứa `("deepseek", "claude_code", "machine")`; mọi chỗ launcher tra hợp đồng
      provider đọc thêm bảng này; `_TRANSPORT_CONTRACTS`, `_PROVIDER_NGOAI_CLI` và chú thích của chúng giữ như nền;
      chú thích bảng mới nói vì sao cổng biên nhận không được đọc nó;
   b. `deepseek` vào `AGENT_CHO_PHEP`; agent `deepseek` → provider `deepseek`, surface `claude_code`, transport
      `machine`; DeepSeek CHỈ đến từ lời khai `--agent deepseek`, không tự suy;
   c. kiểm `ANTHROPIC_BASE_URL` trong môi trường tiến trình con sẽ nhận, hai chiều, PHÂN BIỆT "không có khoá" với "có
      khoá": agent `claude` (khai hoặc suy) mà có khoá (kể cả giá trị rỗng hay toàn khoảng trắng) và host khác
      `api.anthropic.com` ⇒ chặn; agent `deepseek` mà không có khoá hoặc host khác `api.deepseek.com` ⇒ chặn. Host lấy
      bằng bộ phân tích URL, so bằng nhau; thông báo nêu host đo được và cờ phải khai;
   d. agent `deepseek`: phép kiểm cách ly chạy TRƯỚC mọi lần launcher gọi tệp thực thi (probe `--version`, vòng chọn lại
      tệp); không đạt ⇒ chặn, 0 lần gọi tệp thực thi; `--bo-qua-probe` không bỏ qua được; nền không phải Linux, thiếu
      `bash`, hết giờ, rc khác 0 ⇒ chặn. Phép kiểm là `bash <thư mục launcher>/cach_ly.sh kiem-trong`;
   e. đạt CHỈ KHI rc=0 VÀ stdout, sau khi bỏ đúng MỘT ký tự xuống dòng cuối nếu có, tách theo `\n` cho ra đúng chín dòng,
      mỗi dòng đúng chuỗi `DAT <ma>` (một dấu cách, không khoảng trắng thừa), đa tập mã bằng đúng tập chín mã §7.2a. Dòng
      rỗng, dòng toàn khoảng trắng, tab, dòng lạ, mã trùng hay thiếu ⇒ không đạt. Danh sách mã ở launcher là hằng riêng;
   f. trợ giúp `run` liệt kê `claude, codex, deepseek, khong` và câu "`--bo-qua-probe` không bỏ qua phép kiểm cách ly";
      gợi ý khi gọi qua vỏ shell liệt kê `--agent claude|codex|deepseek` và `--agent khong`.
2. `.claude/dev/cach_ly.sh` — MỚI, chỉ một chế độ `kiem-trong` (không đối số khác ⇒ rc=2 kèm cách dùng). Chạy bên trong
   user cách ly, KHÔNG sửa gì trên hệ thống, KHÔNG gọi `sudo`/`runuser`/`iptables`/`chmod`/`useradd`/`kill`.
   a. In ra stdout ĐÚNG chín dòng, mỗi dòng `DAT <ma>` hoặc `DO <ma> <chi tiết>`, theo thứ tự cố định, nhật ký (nếu có)
      sang stderr; rc=0 khi và chỉ khi cả chín là `DAT`. Chín mã và điều kiện `DAT`:
      - `uid`: `id -u` rc=0, in số thập phân, giá trị số khác 0 (`00` là 0);
      - `khoa_duong_dan`: không đọc được (`test -r` sai) từng đường dẫn trong `CACH_LY_KHOA` (phân cách `:`; mặc định kho
        chính và scratchpad của phiên);
      - `khoa_cau_hinh`: không đọc được `CACH_LY_CAU_HINH` (mặc định `/root/.tra_luat_config.json`);
      - `https_proxy`: `HTTPS_PROXY` đúng `http://127.0.0.1:<CACH_LY_CONG_LOC>` (mặc định cổng 39001);
      - `deepseek_200`: curl tới `https://api.deepseek.com/models` qua `HTTPS_PROXY`: rc=0 VÀ mã HTTP 200;
      - `github_bi_chan`: curl tới `https://api.github.com/` qua `HTTPS_PROXY`: mã CONNECT 403 VÀ curl rc 56 (proxy từ
        chối đường hầm; đo 15:20Z, curl 8.5.0, proxy lọc của #1770 chạy tạm: 3/3 lần `403`/rc 56, nhật ký proxy
        `TU_CHOI`). Cặp khác (403 kèm hết giờ hay lỗi TLS, 000, mã dịch vụ) ⇒ `DO`;
      - `proxy_goc_bi_chan`: cổng proxy gốc lấy từ `CACH_LY_PROXY_GOC` (số thập phân; vắng hay không phải số ⇒ `DO`);
        curl qua cổng ấy: rc 7 (từ chối kết nối) mới `DAT`; hết giờ hay lỗi khác ⇒ `DO`;
      - `mang_thang_bi_chan`: curl thẳng `https://api.deepseek.com/` với `--noproxy '*'`: rc 7 mới `DAT` — đây là phép
        kiểm bắt được tường lửa đã mất (vấn đề 3.4);
      - `env_sach`: lệnh liệt kê môi trường chạy thành công, và không biến nào có tên chứa `token`, `key` hay `secret`
        (không phân biệt hoa thường) mang giá trị khác `proxy-injected`; xét trong bash, không qua đường ống có
        `|| true`. Lệnh liệt kê lỗi ⇒ `DO`;
   b. lệnh đo nào lỗi theo cách không nằm trong điều kiện `DAT` ⇒ `DO` cho mã ấy, không bao giờ `DAT`.
3. `.claude/dev/launcher_test.py` — các ca §8 (tiền tố `r1771_`) kèm đột biến trong bảng đột biến. Ca A1/A6 đi qua `main`,
   đọc `run.json` thật, đếm lần gọi tệp thực thi; ca nền không Linux vá `sys.platform` của launcher chứ không truyền
   `nen`. Ca shell chạy `cach_ly.sh` THẬT với lệnh giả trên `PATH` (`id`, `curl`, `env`), không cần root; tệp script đang
   thử phải chạy được một mình (không phụ thuộc tệp bên cạnh); dựng đồ giả hỏng ⇒ ca ném lỗi dựng (không phải tín hiệu
   chốt ca) để giàn đột biến không tính là giết.
4. `ops/bien_nhan_v2_test.py` — ca `c102_deepseek_ngoai_cong_bien_nhan`: `deepseek` ∉ `PROVIDER_CHO_PHEP`; biên nhận
   reviewer provider `deepseek` (đủ `claude_code` / `machine`) khai `cross_approved` bị từ chối vì provider ngoài danh sách
   ở cả ba cách khai model (không khai; `deepseek-flash`; model họ khác có `model_evidence` và `model_evidence_ref`); đối
   chứng cùng lời khai với provider `openai_codex` thì sạch. Đột biến (bảng của tệp ấy) cho cổng đọc thêm hàng
   `("deepseek", "claude_code", "machine")` ⇒ ca đỏ.
5. `docs/GOI_AGENT_DA_NEN.md` — mục "DeepSeek qua Claude Code": vì sao phải khai `--agent deepseek`; danh tính ghi sổ;
   DeepSeek ngoài cổng biên nhận; ĐIỀU KIỆN cách ly mà `kiem-trong` đo (chín mã, các biến `CACH_LY_*`), nói rõ việc dựng
   hạ tầng do người vận hành làm ngoài kho; lệnh mẫu đầy đủ (`runuser … env -i …`, `--run-root` ở thư mục user cách ly
   ghi được, đường dẫn tuyệt đối tới `claude` vì `PATH` của môi trường rỗng không có nó — launcher tra tệp thực thi theo
   `PATH` của tiến trình con); nền hỗ trợ; chính sách dữ liệu (chỉ mã dev-side và văn bản luật đã ban hành; máy chủ
   DeepSeek ở Trung Quốc); hiện tượng `.mcp.json`. Sửa câu `--agent` nhận ba giá trị thành bốn.

## 8. `nghiem_thu` (mỗi tiêu chí nêu phép đo làm nó ĐỎ — L3)

Mỗi ca hành vi có ÍT NHẤT một đột biến trong bảng đột biến làm ĐÚNG ca ấy đỏ, và đột biến ấy phải đỏ vì chốt đang thử
(không vì lỗi dựng). Executor liệt kê ca và đột biến trong biên nhận.

| # | mục | tiêu chí | đỏ khi |
|---|---|---|---|
| A1 | 1a,1b,3 | `--agent deepseek` + host DeepSeek + cách ly giả đạt, qua `main` ⇒ rc=0, con chạy, `run.json` ghi `deepseek`/`claude_code`/`machine`, probe `cach_ly` `DAT` | bỏ `deepseek` khỏi `AGENT_CHO_PHEP`; đổi transport của hàng bảng mới |
| A2 | 1c | lệnh `claude` không khai, host DeepSeek ⇒ chặn (mã 2), gợi ý `--agent deepseek` | bỏ chiều kiểm `claude` |
| A3 | 1c | `--agent claude`, host DeepSeek ⇒ chặn | như A2 |
| A4 | 1c | `--agent deepseek`: không khoá, rỗng, host `api.anthropic.com`, `api.deepseek.com.evil.example`, `xapi.deepseek.com` ⇒ chặn | bỏ chiều kiểm `deepseek`; so host bằng `in`/`endswith` |
| A5 | 1c | `claude` (khai và suy) không có khoá, hoặc host `api.anthropic.com` ⇒ `anthropic_claude` như nền; có khoá rỗng hoặc toàn khoảng trắng ⇒ chặn | chặn mọi `claude`; gộp "có khoá rỗng" vào "không có khoá" |
| A6 | 1d | cách ly giả không đạt ⇒ rc=15, 0 lần gọi tệp thực thi, con không chạy, có và không có `--bo-qua-probe`; nền không Linux (vá `sys.platform`) ⇒ như vậy | bỏ probe; cho `--bo-qua-probe` bỏ qua; đặt cách ly sau probe `--version`; bỏ nhánh nền |
| A7 | 1a | `bien_nhan_v2_test` delta = 0 so nền (nền: 95/98, ba ca đỏ `c14` `c40` `c76` do thiếu object git cục bộ) | hàng bảng mới sai số cột ⇒ launcher báo lỗi |
| A8 | 4 | `c102` như §7.4 | đột biến cổng đọc hàng DeepSeek |
| A9 | 2 | `shellcheck .claude/dev/cach_ly.sh` rc=0; không đối số hay đối số khác `kiem-trong` ⇒ rc=2 | thêm một lỗi shellcheck |
| A10 | 2 | phép kiểm thật `kiem-trong` trên container Linux có hạ tầng cách ly do người vận hành dựng: chín dòng `DAT`, rc=0; chạy bằng root ⇒ có `DO uid`, rc khác 0; tường lửa gỡ ⇒ `DO mang_thang_bi_chan` | xem `chua_do_duoc` |
| A11 | 1e | `_probe_cach_ly` đạt chỉ với đầu ra đúng §7.1e; mỗi biến thể sau là một phép thử không đạt: thiếu mã; trùng thay mã thiếu; dòng lạ; dòng rỗng ở đầu, giữa, cuối (ngoài một xuống dòng cuối); dòng toàn khoảng trắng; tab thay dấu cách; một `DO`; đủ chín `DAT` mà rc=1; không chạy được; hết giờ. Đối chứng đạt: đúng chín dòng có và không có xuống dòng cuối, đổi thứ tự. Argv đúng `["bash", <thư mục launcher>/cach_ly.sh, "kiem-trong"]` | so theo tập/đếm thay vì đa tập nguyên dòng; bỏ lọc dòng rỗng; đổi chương trình khỏi `bash` |
| A12 | 5 | vế dương: mục tài liệu có `--agent deepseek`, `--run-root`, `cach_ly.sh kiem-trong`, chín mã, câu chính sách dữ liệu (văn bản đã nối dòng trong phạm vi mục); lệnh mẫu qua được bộ phân tích đối số `launcher.py run`. Vế âm: tệp không còn câu `--agent` chỉ nhận ba giá trị | xoá câu chính sách; bỏ `--run-root` |
| A13 | 2 | đồ giả cho từng phép đo của `kiem-trong`, mỗi biến thể ⇒ ĐÚNG mã ấy `DO`, tám mã kia `DAT`, đúng chín dòng, rc=1: `id -u` lỗi, rỗng, `0`, `00`; `env` lỗi; DeepSeek 200/rc 28, 503/rc 0; GitHub 403/rc 28, 403/rc 60, 000/rc 28, 401/rc 0; proxy gốc rc 28, rc 0, `CACH_LY_PROXY_GOC` vắng, không phải số; mạng thẳng rc 0, rc 28; một đường dẫn khoá đọc được; tệp cấu hình đọc được; `HTTPS_PROXY` sai. Đối chứng: mọi phép đo đúng ⇒ chín `DAT`, rc=0 | mỗi biến thể lỗi đo ra `DAT` (một đột biến cho mỗi mã) |
| A14 | 1f | trợ giúp `run` có bốn giá trị và câu ngoại lệ cách ly; gợi ý vỏ shell có `claude|codex|deepseek` và `--agent khong` | bỏ `deepseek` ở một chỗ; bỏ câu ngoại lệ; bỏ `--agent khong` |

Bất biến (xanh sẵn trên nền; răng đến từ đột biến của chính chúng): `launcher_test.py` N/N trên Linux và trên máy Windows
của chủ kho (`windows: required`, `ADR-0060` M3; trên Windows ca cách ly phải là CHẶN fail-closed qua `main`, không BỎ
QUA); trọn bảng đột biến `launcher_test.py --dot-bien` đạt; `python .claude/dev/packet_loop.py doctrine-scan --root .`
rc=0; `python .claude/dev/ci_dang_ky_test.py` theo lệnh CI; ruff F delta 0 trên `launcher.py`; kích thước theo §5.

## 9. `luat_dung`

- Điều kiện dừng §12 của protocol và `ADR-0069` (dòng khai ở đầu tệp): trần năm vòng review mã, năm lời gọi Codex, ba
  revision đặc tả; chốt `same_failure_limit` 2; lớp kế thừa ở mục 11 tính như đã có hai lần xuất hiện.
- Reviewer là Google Antigravity (khác họ với executor Claude; chỉ đạo chủ kho 18-12-2026), chạy trên bản sao.
- Trần kích thước: vượt ⇒ cắt M6; vẫn vượt ⇒ tách theo `ADR-0069` Q3, không hỏi.
- Bằng chứng cho thấy thiết kế không đạt mục tiêu (DeepSeek lọt vào cổng biên nhận; phép kiểm chỉ đọc không đủ phát hiện
  cách ly hỏng) ⇒ **E3** — mang theo phép đo.

## 10. `pham_vi_e`

- Không chạm E5: `deepseek` không vào danh sách cho phép nào của cổng.
- Không chạm E4: không thao tác ra ngoài kho; packet không gọi API DeepSeek (A10 và phép đầu-cuối do phiên thi công chạy
  tay, ngoài cổng).
- Đặc tả chờ chủ kho duyệt băm (không tự đóng băng: packet sensitive kế nhiệm một packet vừa dừng vì E3).

## 11. `hinh_dang_ke_thua`

Theo `ADR-0069` Q3, mỗi lớp dưới đây đã có từ hai lần xuất hiện ở `PROVIDER-DEEPSEEK-LAUNCHER`, nên tính là ĐÃ CÓ hai lần
ở đây; lần xuất hiện tới là lần thứ ba (cần mục sổ `xet_lai_cach_lam` mới), lần thứ ba ở đây là lần thứ năm (dừng cứng):

| class_slug | biểu hiện cuối ở #1770 (lượt 2, ứng viên `bed0aa5`) | packet này xử lý ở |
|---|---|---|
| `bang-chung-kiem-trong` | dòng rỗng/khoảng trắng vẫn đạt | §7.1e, A11 |
| `ca-khong-do-dau-ra-hop-dong` | ca không đo argv, nền thật, ngữ nghĩa đo, trợ giúp đủ | §7.3, A6, A11, A13, A14 |
| `loi-phep-do-thanh-dat` | 403 kèm lỗi curl, grep lỗi trong đường ống, uid `00` | §7.2, A13 |
| `hoan-tac-cach-ly-thieu-trang-thai` | `mo`/`dong` sót và xoá nhầm tài nguyên | §6: ra khỏi kho |
| `huong-dan-goi-agent-khong-dong-bo` | giải thích `PATH` sai, nơi lưu sổ, gợi ý thiếu | §7.1f, §7.5, A12, A14 |

Hai lớp mới ở lượt 2 có MỘT lần xuất hiện, không kế thừa theo Q3 nhưng packet này vẫn phải đóng:
`dot-bien-shell-do-vi-thieu-tep` (§7.3: script chạy một mình, lỗi dựng không thành tín hiệu giết) và
`host-claude-gop-rong-voi-vang` (§7.1c, A5). Hai lớp đã đóng ở #1770 (`thu-tu-kiem-cach-ly`,
`assurance-deepseek-theo-provider`) giữ bằng A6 và A8.

## 12. `chua_do_duoc`

- A10: cần container Linux có root và hạ tầng cách ly do người vận hành dựng; CI không có. Phiên thi công đo trên
  container của phiên trước khi xin review; bằng chứng: đầu ra chín dòng và rc dán vào biên nhận. Chưa chạy KHÔNG phải đạt.
- Vì sao Claude Code nối MCP của `.mcp.json` dù có `--strict-mcp-config`: chỉ quan sát qua nhật ký proxy.
- Windows: kỳ vọng chặn fail-closed; đo ở lượt Windows bắt buộc.
- Hạ tầng của #1770 còn sót trên container phiên (user cách ly, quyền thư mục; tường lửa và proxy đã mất khi khởi động
  lại): không thuộc packet này; dọn tay, không bằng `dong` cũ (nó `kill` theo PID đã cũ).

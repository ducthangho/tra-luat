# Gọi agent đa nền — tất định, không script spawn tự chế

**Phạm vi.** Cách gọi một phiên Claude hoặc Codex sao cho chạy *giống nhau* trên
máy Windows, macOS/Linux, điện thoại (qua phiên remote) và CI — và sao cho khi
hỏng thì hỏng ở chỗ đọc được.

## Nguyên tắc: chốt là của ta, việc gọi agent là của CLI chính thức

Chúng ta **không viết script spawn agent**. Hai CLI chính thức đã làm việc đó và
được nhà cung cấp bảo trì:

| agent | CLI | cài |
|---|---|---|
| Claude | `claude` | `npm install -g @anthropic-ai/claude-code` |
| Codex | `codex` | `npm install -g @openai/codex` |

`\.claude/dev/launcher.py` **không** gọi agent. Nó dựng các chốt quanh *bất kỳ*
lệnh nào rồi chạy lệnh đó. Nghĩa là nó không cần biết agent nào, không có prompt
dựng sẵn, không có logic phiên — CLI đổi giao diện thì ta không phải sửa gì.

Ranh giới đó là cố ý. Một wrapper spawn tự chế sẽ phải bám theo cờ, biến môi
trường và cơ chế xác thực của hai CLI khác nhau, rồi trôi lệch âm thầm — đúng
lớp lỗi mà `## Bài học đắt giá` trong `CLAUDE.md` đã trả giá nhiều lần.

## Bắt buộc: phóng agent qua launcher (chủ kho, 24-12-2026, #1906)

Trong việc của kho, mọi lượt gọi model của `claude`, `codex` và `agy` (thi công, review, đo thử) phải phóng bằng
`python .claude/dev/launcher.py run … -- <lệnh>`. Riêng `agy` đi theo khuôn ở mục *Hợp đồng `launcher run`*.

- **Không gọi CLI trần** cho các lượt ấy, kể cả khi launcher vừa từ chối.
- **Không tự sửa `~/.claude.json`** bằng tay hay bằng script. Clone chưa được trust thì dùng `--tam-trust-claude`
  (mục *Trust tạm cho Claude*).
- **Không lách chốt:** khai `--agent khong` cho lượt có chạy agent, đổi tên lệnh hay bọc thêm vỏ để launcher không nhận ra agent.
- **Launcher thiếu hoặc chưa hợp lý thì sửa launcher:** dừng lượt, báo mã thoát cùng phần launcher in ra (nếu có), rồi mở packet sửa `launcher.py`.

Không thuộc luật này: lệnh không gọi model (`--version`, `login`, `codex login status`), các phép thử nằm trong
`launcher.py doctor`, và phiên tương tác do chủ kho tự mở. Luật này là kỷ luật: launcher không thấy lượt nào không đi qua nó.

## Trước tiên: đủ công cụ chưa

```bash
python .claude/dev/launcher.py doctor          # người đọc
python .claude/dev/launcher.py doctor --json   # máy đọc
```

Thoát `12` khi thiếu công cụ **bắt buộc** (hoặc có mặt mà phép `xac_thuc` khai trong
`CONG_CU` đo được là SAI), **và cả khi** `rg` hoặc `git` ở trạng thái
`BI_CHE`. Tập bắt buộc lấy từ `CONG_CU` trong `.claude/dev/launcher.py` (`_bat_buoc`),
và nó **theo nền**, không phải một danh sách chung:

| công cụ | máy người dùng | phiên remote (`CLAUDE_CODE_REMOTE=true`) | CI (`GITHUB_ACTIONS`/`CI`) |
|---|---|---|---|
| `git` · `python` · `rg` · `bash` | bắt buộc | bắt buộc | bắt buộc |
| `claude` · `codex` | bắt buộc | bắt buộc | tuỳ chọn |
| `gh` | bắt buộc | tuỳ chọn | tuỳ chọn |

`BI_CHE` (wp802, `_AP_DUNG_BI_CHE`, chỉ áp cho `rg` và `git`): bản TÊN TRẦN — bản shell
gọi khi agent gõ `rg`/`git` — hỏng, trong lúc một bản khác trên máy vẫn chạy được.
`doctor` in `THIEU rg (BI_CHE: co cai, ban ten tran hong)` kèm cách chữa: đưa thư mục
bản tốt lên trước trong PATH, hoặc gỡ bản hỏng. Agent gõ tên trần, nên "máy có một bản
chạy được" không cứu được lệnh của nó. Công cụ ngoài bảng chỉ là cảnh báo.

Đã đo trong container Claude Code web (12-08-2026): có `python`, `git`, `node`,
`claude`, `rg`; **không có** `codex`, `gh`, `pwsh`. Hook
`.claude/hooks/session-start.sh` cài `codex`, `claude` và `ripgrep` — **không** cài
`gh` và `pwsh`: kho này dùng GitHub qua MCP chứ không qua `gh`, và không còn đường
nào cần PowerShell.

**Không được giả định Windows có `python3`.** Bản cài phổ biến chỉ có `python` và
`py` (bản Microsoft Store thì có thêm `python3`). Đừng bắt cài thêm bí danh —
`doctor` nhận cả ba tên.

## Xác thực `codex` trên nhiều môi trường

`doctor` nói **có `codex`**, không nói **`codex` gọi được**. Hai chuyện khác nhau, và
chuyện thứ hai mới là thứ làm hỏng lượt chạy giữa chừng. Kiểm bằng lời khai của chính nó:

```bash
codex login status        # "Logged in using ChatGPT"  hoặc  "Not logged in"
```

### Đăng nhập ở máy KHÔNG có trình duyệt (container, server)

```bash
codex login --device-auth
```

In ra một link và một mã dùng một lần (hạn **15 phút**). Mở link trên thiết bị bất kỳ,
nhập mã, xong thì tiến trình tự hoàn tất và ghi `~/.codex/auth.json`. Đã đo 14-08-2026
trên container Claude Code web: chạy được, không cần khoá API — dùng thẳng tài khoản
ChatGPT.

> `codex login` **không** kèm `--device-auth` sẽ mở luồng qua trình duyệt cục bộ và
> **treo** ở máy không có trình duyệt. Đã đo: `timeout 30` phải giết nó.

### Để không phải nhập mã lại mỗi phiên

> **Đường cũ (05-11-2026).** `CODEX_AUTH_JSON` là cơ chế cấu hình cũ, không dùng cho thiết lập mới. Đường hiện
> hành là `agent_creds`: P2b nạp credential lúc mở phiên, P3 ghi ngược khi `Stop`. Code vẫn còn đọc `CODEX_AUTH_JSON`
> để tương thích (hook phiên, `.claude/dev/launcher.py`; `.claude/dev/codex_cred.py` còn sinh và gỡ biến); đường ấy
> chưa gỡ, việc gỡ là packet riêng `CODEX-AUTH-JSON-GO-CODE`.

Container phiên remote là **phù du** — thu hồi là mất `~/.codex/auth.json`. Một chốt đòi
thao tác tay mỗi lượt thì sớm muộn bị bỏ qua, nên hook `.claude/hooks/session-start.sh`
khôi phục credential từ biến Environment `CODEX_AUTH_JSON` (base64 của `auth.json`),
đúng khuôn `GITHUB_PAT`.

Lấy chuỗi ấy — **chạy trên MÁY CỦA BẠN**, sau khi đã `codex login` ở đó:

```bash
base64 -w0 ~/.codex/auth.json     # Linux
base64 -i  ~/.codex/auth.json     # macOS
```

rồi dán thẳng vào phần Environment. **Đừng dán vào khung chat với agent, đừng commit,
đừng gửi qua issue/PR** — chuỗi đó chứa refresh token, tương đương mật khẩu tài khoản
ChatGPT của bạn cho mục đích codex. Lộ vào transcript là lộ hẳn, và transcript thì sống
lâu hơn phiên.

Hook có bốn chốt, mỗi cái bịt một đường hỏng đã lường:

| chốt | vì sao |
|---|---|
| không in giá trị, đọc từ **môi trường** chứ không qua đối số | đối số lộ trong `ps` cho mọi tiến trình cùng máy |
| **không đè** khi `codex login status` đã xanh | bản trên đĩa có thể mới hơn biến (codex tự làm mới token); đè bừa là hạ cấp một credential đang tốt |
| kiểm base64 + JSON + khoá `tokens` **trước khi** ghi | biến hỏng mà ghi đè thì đổi "chưa đăng nhập" (dễ đọc) thành "đăng nhập hỏng" (khó đọc) |
| ghi tệp tạm → `chmod 600` → `mv` | không hở khoảnh khắc quyền rộng, không để lại tệp nửa vời nếu chết giữa chừng |

Sau đó hook hỏi lại chính `codex login status` và in dòng đó ra — **bằng chứng dương**,
không suy từ việc "đã ghi tệp xong".

Nếu một ngày chuỗi hết hiệu lực (OpenAI thu hồi hoặc xoay refresh token), triệu chứng là
`Not logged in` dù biến vẫn còn. Chữa: `codex login --device-auth` lại rồi cập nhật biến.

### Codex có thấy `CODEX_AUTH_JSON` không — và cái giá để nó thấy

**Mặc định là KHÔNG**, và lý do không phải cái ai cũng đoán.

Mẫu loại trừ **mặc định** của codex chỉ có **ba**: `*KEY*` · `*SECRET*` · `*TOKEN*`.
`CODEX_AUTH_JSON` **không khớp cái nào**. Biến vô hình vì
`shell_environment_policy.inherit` mặc định chỉ truyền một **tập lõi**, chứ không phải vì
bộ lọc bí mật. (Tôi từng chẩn đoán nhầm là khớp `*AUTH*` — `*AUTH*` là mẫu tự gõ khi thử,
không có trong codex. Đo binary rồi mới ra.)

Lược đồ đầy đủ: `inherit` · `ignore_default_excludes` · `exclude` · `set` · `include_only`.

**Codex KHÔNG cần biến này để xác thực.** Nó đọc `~/.codex/auth.json`. Biến chỉ là *hạt
giống bền* để hook giải mã xuống đĩa **trước khi** codex khởi động. Mở biến ra chỉ thêm
một khả năng: phiên codex **tự tái dựng** được credential, và công cụ của kho chạy *bên
trong* sandbox thôi báo nhầm "không có biến".

#### ĐÃ THU HỒI (cross-review lượt 7, 16-08-2026) — đừng dựng lại

Hook **từng** ghi khối này, và nay hook **gỡ** nó đi:

```toml
[shell_environment_policy]
inherit = "all"                 # <- ĐÃ THU HỒI
exclude = ["GITHUB_PAT", "CLAUDE_CODE_SESSION_ID", …]
```

Lý lẽ bảo vệ nó là "phiên codex cần thấy biến để tự tái dựng credential". **Lý lẽ đó sai
ngay trong chính luồng hook**: khối khôi phục credential chạy TRƯỚC, đã ghi
`$CODEX_AUTH_JSON` ra `~/.codex/auth.json` rồi mới tới khối policy. Từ đó codex đọc
credential từ tệp chuẩn, không cần biến. Và nếu hook không chạy thì policy cũng không được
cài — nên nó **chưa bao giờ** là đường cứu hộ độc lập. Ta đổi **một** credential lấy **cả
môi trường** mà không mua được gì.

`exclude` cũng không cứu được: quét theo **tên** không chứng minh được gì cho `PGPASSWORD`,
`DATABASE_URL`, `REDIS_URL`, `SSH_AUTH_SOCK`, hay biến vendor mới; và nó lỗi thời đúng vào
lúc môi trường đổi — bên quên cập nhật chính là bên đẩy lọt. Danh sách chặn theo tên là
*bằng chứng về cái ta đã nghĩ tới*, không phải bằng chứng an toàn.

Đường thay thế đã đủ và rẻ hơn: **`codex login --device-auth`** đúc credential tại chỗ.

Việc phát hiện nằm ở `.claude/dev/codex_env_policy.py` (tách riêng để test được, `t100`).

**Công cụ KHÔNG ghi vào config của bạn.** Mặc định nó chỉ đọc: thấy khối cũ thì đặt cờ
`~/.codex/tra-luat-CHAN-CODEX` (mọi cửa codex *của kho* fail-close) và in cách chữa. Chạy
`--go` thì nó dựng bản đã gỡ ra `config.toml.tra-luat-da-go` **bên cạnh**; bạn `diff` rồi
tự `mv`. Bản gốc bất khả xâm ở mọi đường.

Lý do: bốn lượt cross-review liên tiếp tìm ra **bảy** lỗi, tất cả cùng thuộc việc tự động
ghi lại config — bảng TOML trùng tên, khớp substring mất dữ liệu, ghi không nguyên tử,
kiểm từng dòng vẫn mất dữ liệu, symlink tên tạm ghi đè tệp khác, CRLF đổi kết thúc dòng
toàn tệp, lost-update. Phần thưởng thì nhỏ: gỡ một khối chính ta thêm vào. Không đáng.

**TUYỆT ĐỐI KHÔNG** dùng `shell_environment_policy.set` để truyền giá trị qua dòng lệnh:
đối số lộ trong `ps` cho mọi tiến trình cùng máy.

### Refresh token XOAY VÒNG — vì sao ảnh chụp chết nhanh

Đây là chỗ đắt nhất, và nó đã cắn hai lần trong một ngày.

Mỗi lần codex làm mới token, nó ghi đè `~/.codex/auth.json` và **vô hiệu bộ cũ**. Chuỗi
base64 trong `CODEX_AUTH_JSON` là **ảnh chụp một thời điểm** — nó chết ngay khi bản trên
đĩa ở *bất kỳ máy nào* được làm mới.

Đo được 16-08-2026: chủ kho đăng nhập lại và dán chuỗi mới
(`last_refresh=2026-08-16T01:58`); hook đưa xuống đĩa **khớp từng byte**; codex vẫn trả
`refresh_token_invalidated`. Tức **ảnh chụp đã chết trước khi tới nơi** — giữa lúc chụp và
lúc dùng đã có một lượt xoay vòng khác.

**Quy trình chép cho đúng:**

1. `codex login` (hoặc `--device-auth`).
2. **Chép base64 NGAY**, trước khi chạy bất kỳ lệnh `codex` nào khác trên máy đó.
3. Dán vào Environment, rồi **mở phiên mới** (biến chỉ nạp lúc phiên khởi động).
4. **Đừng chạy `codex` trên máy cá nhân** trong lúc còn muốn dùng chuỗi đó ở phiên remote —
   mỗi lượt chạy có thể xoay vòng và giết chuỗi đã dán.

### `codex login status` NÓI DỐI — đừng dùng nó làm chốt

Nó chỉ kiểm tệp **đọc được**, không kiểm token còn **sống**. Đo được: trả rc=0
`Logged in using ChatGPT` trong khi mọi lời gọi thật trả 401 `refresh_token_invalidated`.

Đã trả giá **hai lần**:

- `launcher.py` từng dán nhãn `DUNG_DUOC` chỉ vì lệnh đó rc=0. Nay tách ba nhãn:
  `CO_CREDENTIAL` (có tệp, đọc được, chưa hết hạn — **chưa** chứng minh dùng được) ·
  `CHUA_XAC_THUC` (đo được là hỏng) · `DUNG_DUOC` (**chỉ** khi `--kiem-song` gọi thật).
- Hook từng dùng nó cho chốt "đã đăng nhập thì không ghi đè". Hậu quả **đo được**: bản trên
  đĩa đã bị thu hồi, biến có bản mới, mà chốt vẫn kết luận "đã đăng nhập sẵn, GIỮ nguyên"
  và **chặn bản mới** — chốt sinh ra để bảo vệ bản mới hơn lại đi bảo vệ đúng bản đã chết.
  Nay so **`last_refresh`** giữa đĩa và biến: đĩa mới hơn hoặc bằng thì giữ, cũ hơn thì thay.
  Mốc thời gian đo được và không nói dối.

### Khi hook ĐÚNG mà phiên vẫn hỏng — sự cố 15-08-2026

Mọi thứ ở mục trên đã đúng và đã có từ 14-08. Hôm sau một phiên vẫn mất gần trọn ngày
vì `codex login status` trả `Not logged in`, rồi **kết luận** "container không gọi được
codex" và bắt chủ kho chờ một máy khác. Không phải lỗi của hook, cũng không phải của tài
liệu này.

**Nguyên nhân gốc: phiên chạy hook của NHÁNH PACKET, không phải hook trên `master`.**
Nhánh packet rẽ từ `base_sha` cũ hơn commit thêm khối khôi phục credential, nên hook thật
sự chạy là bản chưa có khối ấy. Đo được:

| hook | `sha256` (16) | số lần nhắc `CODEX_AUTH_JSON` |
|---|---|---|
| cây phiên (`claude/wp55-r2g2-executor-…`) | `298d96fe51f70e4e` | **0** |
| `origin/master` | `3c3dd49a8a163479` | **5** |

Nên `codex login status` nói `Not logged in` còn tài liệu nói "hook lo rồi" — **hai câu
cùng đúng**, và đó là kiểu mâu thuẫn khó thấy nhất. `.claude/skills/work-packet/SKILL.md`
cảnh báo sẵn: *"`base_sha` thường cũ hơn công cụ trên nhánh chính, nên cây làm việc của
packet có thể thiếu cả bộ dựng công cụ lẫn hook phiên."*

Nay đo bằng máy thay vì bằng chữ:

```bash
python .claude/dev/launcher.py doctor        # muc `hook-phien` so bam voi origin/master
python .claude/dev/launcher.py moi-truong    # quet bien theo MAU, khong theo ten doan truoc
python .claude/dev/launcher.py chuan-bi      # duong CUU HO khi hook khong chay
```

**Hai lỗi nối tiếp, cùng một hình dạng, đều đã có tiền lệ trong `CLAUDE.md`:**

- Tìm biến bằng **danh sách tên đoán trước** (`OPENAI_API_KEY`, `CODEX_API_KEY`…) nên
  trượt đúng `CODEX_AUTH_JSON`. Y hệt bộ quét secrets lọc theo **phần mở rộng** rồi mù
  với `.env`. *Lọc theo danh sách đoán trước thì mù đúng chỗ thứ cần tìm đang nằm.*
- Ghi base64 **thô** vào `auth.json`, nhận `expected value at line 1 column 1`, rồi đọc
  thành "biến này không dùng được". Câu đó nói **tệp** không phải JSON — nó không hề nói
  **biến** sai.

### ĐÃ ĐẶT ≠ DÙNG ĐƯỢC — biến giữ chỗ

Cùng lượt đo phát hiện container có **năm** biến mang **cùng một chuỗi 14 ký tự** (cùng
vân tay `f07d7417`): `GH_TOKEN` · `GITHUB_TOKEN` · `AWS_ACCESS_KEY_ID` ·
`AWS_SECRET_ACCESS_KEY` · `CLOUDSDK_AUTH_ACCESS_TOKEN`. Credential GitHub **thật** nằm ở
`GITHUB_PAT` (93 ký tự, tiền tố `github_pat_`).

Biến giữ chỗ **tệ hơn** biến chưa đặt: công cụ báo "sai thông tin đăng nhập" thay vì
"chưa đăng nhập", và thông điệp ấy đẩy người đọc đi sai hướng. `moi-truong` gom biến theo
vân tay giá trị để phơi đúng chuyện này — chỉ gom biến **tên khớp mẫu bí mật** và **giá
trị dài ≥ 8**, vì nếu không thì tám biến cùng `"1"` và chín biến cùng `"true"` bị báo oan
(đã đo, đã sửa).

### GitHub: bốn đường, hỏng độc lập

| đường | trạng thái (đo 15-08-2026, container remote) |
|---|---|
| `git` đẩy/kéo HTTPS | **CHẠY** — credential qua `$GIT_CONFIG_KEY_*` |
| công cụ **MCP github** | **CHẠY** — đăng comment, đọc issue |
| REST thẳng `api.github.com` | **CHẶN** — proxy trả `403 GitHub access is not enabled for this session` |
| `gh` CLI | không cài, và **cài cũng vô ích** vì đi đúng đường bị chặn |

403 đó **không** phải thiếu token: `GITHUB_PAT` thật cũng 403, trong khi `/user` trả 200.
Chính sách theo **đường dẫn**, không theo danh tính. Vậy nên "gọi GitHub không được" là
kết luận sai ở container này — phải nói rõ **đường nào**.

### Hai bẫy khi gọi `codex` trực tiếp

- **Nó đọc thêm `stdin`.** Không có gì để đọc thì treo. Luôn `< /dev/null` khi gọi
  không tương tác (launcher đã lo sẵn).
- **Nó từ chối chạy ngoài thư mục git tin cậy**: `Not inside a trusted directory and
  --skip-git-repo-check was not specified`. Chạy trong kho, đừng chạy ở `/tmp`.

## Script gọi Claude: subscription hay API key (`tl llm-order`, `tl llm-khai-niem`)

Đây là chuyện của SCRIPT gọi model (ví dụ tách khái niệm của một điều "Giải thích từ
ngữ"), KHÔNG phải chuyện xác thực của chính phiên Claude Code. Phiên Claude Code luôn
tính vào tài khoản Anthropic (subscription) của người dùng.

### Đặt key ở đâu — đo 24-11-2026 trên phiên Claude Code trên web

- **Network secrets KHÔNG dùng được.** Công cụ xin credential từ chối thẳng host của
  Anthropic: không lưu được credential cho `api.anthropic.com`, và proxy không bao giờ
  gắn secret vào request tới đó.
- **Phải là biến môi trường** của environment (menu môi trường trên thanh tiêu đề
  phiên → Edit → ô biến, định dạng `.env`). Giá trị lưu dạng văn bản thường: ai dùng
  environment đó, và mọi lệnh trong phiên của họ, đều đọc được. Dùng key riêng, hạn
  mức chi tiêu thấp.
- **Đặt tên `TL_ANTHROPIC_API_KEY`, đừng đặt `ANTHROPIC_API_KEY`.** Trang sửa môi
  trường cảnh báo tên chuẩn *"won't be used to authenticate requests"*. Câu đó không
  nói rõ biến có còn được đưa vào phiên cho script đọc hay không. Tên riêng thì khỏi
  phải đoán. Script đọc `TL_` trước, rồi mới tới tên chuẩn.
- **Biến chỉ nạp khi phiên KHỞI ĐỘNG LẠI.** Lưu xong mà vẫn ở phiên cũ thì phiên đó
  không thấy biến. Một lần resume phiên (container khởi động lại) đã đủ nạp: đo được ở
  phiên ngày 24-11. Môi trường cloud KHÔNG chia sẻ biến với máy cá nhân: trên Windows
  phải tự đặt (`setx TL_ANTHROPIC_API_KEY "..."` rồi mở terminal mới).

### Hai đường, tự chuyển khi đường hỏng TRƯỚC khi gọi model

Lệnh nằm trong gói phát hành (chạy được cả trên Cowork); lõi ở `scripts/tl_core/llm_route.py`:

```
python scripts/tl.py llm-khai-niem 134/2025/QH15 --dieu 3 [--out kq.json] [--json] [--nhat-ky u.jsonl]
python scripts/tl.py llm-khai-niem --tep dieu3.txt          # văn bản Điều có sẵn ở tệp
python scripts/tl.py llm-order                              # xem thứ tự hiệu lực và nguồn của nó
python scripts/tl.py llm-order api,sub                      # đặt (lưu bền), đổi lúc nào cũng được
python scripts/tl.py llm-order --reset                      # về mặc định sub,api
```

Nguyên văn lấy qua chính `tl extract` (tiến trình con), không qua đường đọc thứ hai.
Thứ tự hiệu lực: cờ `--thu-tu` của lần chạy > tệp do `tl llm-order` lưu
(`~/.tra_luat_llm.json`, đổi chỗ bằng `TL_LLM_ORDER_FILE`) > biến `TL_LLM_ORDER` > mặc
định **`sub,api`**. Tệp hỏng thì lệnh ĐỎ (`rc=2`), không lặng lẽ lùi về mặc định, vì lùi
im lặng là đổi đường tính tiền sau lưng người dùng. Tệp ở thư mục nhà nên trong phiên
cloud nó mất khi container bị thu hồi; muốn bền qua mọi phiên thì đặt `TL_LLM_ORDER` trong
biến môi trường của environment.

| Đường | Gọi bằng | Tính tiền vào |
|---|---|---|
| `api` | SDK `anthropic` + `TL_ANTHROPIC_API_KEY` | credit API (Claude Console) |
| `sub` | `claude -p` (Claude Code không tương tác) | hạn mức subscription |

- **Chỉ CHUYỂN khi lỗi thuộc về ĐƯỜNG và xảy ra TRƯỚC khi model chạy**: ở đường `api` là thiếu key/SDK,
  401, 403, 402 hay `billing_error` (hết credit), 400 kèm câu *credit balance*, 429, mất kết nối; ở đường
  `sub` là thiếu CLI, định tuyến sai, `auth status` không phải subscription, hoặc không khởi chạy được
  `claude -p`. Lỗi thuộc về YÊU CẦU thì DỪNG: 400 khác, model từ chối, bị cắt `max_tokens`, sai model,
  sai schema. Chạy lại lỗi ấy ở đường kia chỉ tốn tiền hai lần.
- **`claude -p` đã khởi chạy thì mọi lỗi đều DỪNG, kể cả chạm hạn mức gói** (`rc=4`, thông báo chỉ cách
  chạy lại bằng `--thu-tu api`). Năm lượt cross-review liên tiếp (PR #1503) đều tìm ra một cửa mới trong
  phép đoán "model đã chạy chưa" từ envelope của CLI, nên chủ kho quyết định bỏ hẳn phép đoán ấy: không
  tự tiêu credit API khi không chứng minh được lượt gói chưa tốn gì.
- **Đường `sub` chỉ được báo là subscription khi Claude Code KHÔNG bị định tuyến đi nơi khác.** Mọi biến
  `CLAUDE_CODE_USE_*` đang bật mà không nằm trong danh sách CHO PHÉP (4 cờ tính năng, gồm
  `CLAUDE_CODE_USE_CCR_V2` của chính phiên web) và `ANTHROPIC_BASE_URL` trỏ host khác `api.anthropic.com`
  đều làm đường `sub` bị từ chối. Bản vá đầu chặn theo tiền tố và chặn oan `CCR_V2`, lộ ra ở lần chạy thật.
- **Đường `sub` là đường hợp lệ DUY NHẤT để script dùng gói.** Đừng lấy token OAuth của
  Claude Code (`claude_oauth_token` trong `agent_creds`) đi gọi API thẳng. Đường `sub`
  gỡ `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN` và `TL_ANTHROPIC_API_KEY` khỏi env của
  tiến trình con. Lý do: trên máy cá nhân, `claude` CLI thấy key thì có thể lặng lẽ tính
  tiền vào API thay vì gói.
- **`claude -p` trần đắt hơn nhiều so với bản đã cắt.** Đo 24-11-2026 trên một câu hỏi
  một dòng: gọi trần nạp nguyên system prompt và bộ tool của Claude Code, khoảng 92k
  token vào hạn mức. Thêm `--tools "" --strict-mcp-config --setting-sources ""
  --disable-slash-commands --system-prompt …` thì còn khoảng 1,9k. **Đừng dùng
  `--bare`**: chế độ ấy chỉ nhận API key, tức biến đường `sub` thành đường `api` mà không
  báo gì.
- **Cùng prompt, hai đường có thể tách khác nhau.** Đo 24-11-2026 trên Điều 3 Luật
  134/2025/QH15: đường `api` cắt đúng sau chữ "là", còn đường `sub` giữ "là …" ở đầu
  định nghĩa. Cả hai đều qua phép kiểm chuỗi con cũ. Nay ranh giới do MÃ quyết (bỏ "là "
  thừa), và phép kiểm đòi cả cụm `<thuật ngữ> là <định nghĩa>` có nguyên văn trong
  nguồn. Lệch thì `rc=5`, không dùng kết quả.
- Mỗi lần chạy in ra đường đã dùng, model và token; `--nhat-ky usage.jsonl` ghi dồn để
  cộng tổng (phải là tệp KHÁC `--out`).
- **Đường `sub` đo nguồn xác thực trước khi gọi model**: `claude --setting-sources "" auth status --json`
  với cùng env của lời gọi; chỉ `authMethod` ∈ {`claude.ai`, `oauth_token`} và `apiProvider=firstParty` mới
  được coi là subscription. Giới hạn: không phân biệt hạn mức gói với "extra usage" tài khoản tự bật.
- **`ok`/`rc=0` KHÔNG có nghĩa ranh giới khoản đã được chứng minh.** Phép kiểm chỉ chứng minh thuật ngữ và định
  nghĩa khớp nguyên văn TỪNG KHOẢN theo phân đoạn của bộ quét; ranh giới khoản tách từ văn bản THÔ thì không chứng
  minh được — 11 lượt cross-review (PR #1503) lượt nào cũng tìm ra một cách phân đoạn sai mới. Kết quả luôn mang
  `"can_nguoi_duyet": true` kèm `pham_vi_kiem`; người dùng phải duyệt số khoản và ranh giới trước khi dùng. Các lỗ
  đã biết của #1512 được chặn bảo thủ ở packet #1514 (xem gạch dưới); cờ `can_nguoi_duyet` vẫn giữ.
- **Kiểm nguyên văn là fail-closed; đường văn bản THÔ chỉ nhận khoản ĐÚNG MỘT DÒNG** (#1525; không đoán theo chữ
  "là"): nguồn có số thì mỗi khoản là một dòng mang số, số liên tục từ 1; nguồn mất số (Google Doc) thì mỗi dòng là
  một khoản. Dòng điểm (`a)`, `-`) hay dòng tiếp mở bằng "là" ⇒ chặn — khoản có điểm đi đường `.docx` (gạch dưới). Nguồn có BẤT KỲ dòng nào mà
  ngoặc/trích dẫn không khép trong chính dòng ấy (trải nhiều dòng, `)` hay `”` lẻ), trích dẫn cong lồng cùng
  kiểu, hoặc BẤT KỲ dấu ngoặc/trích dẫn nào ngoài `(` `)` `“` `”` `"` (vd `«»` `‘’` `'` `„` `[]`) ⇒ từ chối CẢ
  nguồn; tiêu đề Điều dính khoản đầu trên cùng một dòng cũng bị từ chối. Packet #1514 thêm: dòng có từ 3 dấu `"`
  trở lên; khoản không kết thúc bằng `.` `!` `?` (`;` và `:` không kết khoản); thân khoản có đánh số nội dòng
  (`… 1. …`, `… (2) …`, `… 1.chữ`, `… 1 .`, `… 1."…`: mọi dạng số theo sau bởi ký tự khác chữ số, trong phạm vi một dòng —
  kể cả mã biểu mẫu kiểu `… 2.A …`); dòng tiêu đề Điều có phần dư ngoài `Điều N.` / `Điều N. Giải thích
  từ ngữ` (tiêu đề tên khác, tiền tố viết HOA `ĐIỀU 3.`, hay tên xuống dòng riêng đều bị chặn); câu dẫn chỉ được bỏ khi
  nằm ở dòng ĐẦU và CẢ dòng đúng câu dẫn chuẩn `Trong|Tại <Luật|Bộ luật|Pháp lệnh|Nghị định|Nghị quyết|Thông tư|Thông tư
  liên tịch|Quyết định> này, <các|những> <từ ngữ|thuật ngữ> <dưới đây|sau đây> được <hiểu|giải thích> như sau:` (phân biệt hoa
  thường; câu dẫn khác — vd thiếu `Trong … này,` — ⇒ nguồn bị chặn; đường văn bản THÔ có BẤT KỲ dòng điểm nào (`a)`, `-`)
  hay dòng tiếp mở bằng "là" ⇒ chặn cả nguồn — mỗi khoản phải đúng một dòng (#1525); khoản có điểm đi đường `.docx`); phép so giữ nguyên xuống dòng của
  các điểm. Khoản dùng từ nối khác "là" (vd "bao gồm"), dòng gãy giữa câu ở nguồn mất
  số, hay nguồn chạm trần export ⇒ lệnh DỪNG thay vì đoán. Với các trường hợp ấy, đưa văn bản có số khoản rõ
  (`--tep`), tốt nhất là tệp `.docx` của riêng Điều.
- **Đường `.docx` (#1525):** `tl llm-khai-niem --tep <tệp.docx> --dieu N` đọc ranh giới khoản từ danh sách đánh số TỰ
  ĐỘNG của Word/Google Doc (`w:numPr`). **Tệp phải chỉ chứa ĐÚNG Điều cần đọc**: đoạn có nội dung đầu tiên là tiêu đề
  `Điều N.` / `Điều N. Giải thích từ ngữ`, mọi đoạn sau thuộc Điều ấy (chép Điều sang một Google Doc/.docx riêng rồi tải
  về). Đoạn cấp khoản (`%N.`/`%N)`, định dạng `decimal`) mở khoản; điểm phải là cấp con TỰ ĐỘNG cùng danh sách (điểm gõ
  tay `a)`, `-` bị chặn). Chữ gạch ngang hiệu lực (đơn/kép, trực tiếp hay theo style; gạch theo style là bật/tắt — bật ở
  một tầng ⇒ gạch, nhiều tầng ⇒ không giải được ⇒ chặn) và chữ đã xoá/đã chuyển đi bị LỌC khỏi nguyên văn. Chặn (rc 2):
  nội dung trước tiêu đề hay thêm tiêu đề Điều/Chương/Mục/Phần trong tệp, Điều không có đánh số tự động (dùng `--tep`
  tệp văn bản), đoạn không số sau khoản đầu, hai danh sách ở cấp khoản, số khoản không liên tục từ 1, số gõ tay lẫn số
  tự động, đánh số qua style (kể cả style chỉ mang `ilvl`), nhãn cấp (`lvlText`, trừ định dạng `bullet` luôn thành `-`) ngoài
  `%N` + dấu `.` `)` `(` `-` `–` + khoảng trắng, phần tử tương thích `mc:` ở bất kỳ đâu, MỌI đoạn trong thân mở bằng
  `Điều <số>` (mọi hình dạng: `Điều 4 Phạm vi`, `Điều4`, `Điều 4_…`, sau nháy/ký hiệu đầu đoạn — kể cả điểm/khoản MỞ BẰNG dẫn
  chiếu `Điều 5 của Luật này;` — KHÔNG sửa câu chữ văn bản nguồn để lách chốt (nguyên văn phải đúng bản đã ban hành): Điều có
  điểm/khoản như vậy phải tách khái niệm thủ công), khối/wrapper ngoài namespace Word, chữ có ký tự NGOÀI danh
  sách cho phép — ASCII in được, chữ tiếng Việt dựng sẵn, chữ Latin-1, NBSP, tab và các dấu `“ ” ‘ ’ – — … « » § ° ± × ÷ ≤ ≥ € ₫ ‰
  • · №` (ký tự vô hình, dấu tổ hợp tách rời, số mũ như `m²`, chữ Hán/Nga, ký hiệu toán khác… đều bị chặn; áp cả cho văn bản thô `--tep` /
  `<số hiệu>`, kiểm trước khi tách dòng), số gõ tay dạng `(1)` dính thân, thuộc tính cấp (`ilvl`) thiếu giá trị, `lvlOverride` ngoài `startOverride`, `lvlRestart`/`isLgl`/cấp gắn style/`numStyleLink`/
  `styleLink`/đánh số lại sau ngắt section, cấp danh sách ngoài 0–8, điểm nhảy cấp (cấp trên chưa có mục), ID danh sách
  không phải số nguyên, số thứ tự trên 999, định dạng số ngoài
  `decimal`/`lowerLetter`/`upperLetter`/`bullet`, câu dẫn khác câu chuẩn, bảng/khối lạ, ngắt dòng mềm (ngắt trang/cột
  được nhận khi đứng CUỐI đoạn), part chính/numbering/styles khai sai trong tệp quan hệ,
  ký hiệu/trường/hình/chú thích, dấu ngoặc/trích dẫn ngoài `(` `)` `“` `”` `"`, sửa đổi dấu đoạn, mốc phạm vi move
  không cân, `.docx` Strict (lưu lại dạng Word Document). Tải `.docx` của Google Doc: Drive → Tải xuống → Microsoft
  Word. Đánh số khai ở mặc định đoạn (`docDefaults/pPrDefault/numPr`) cũng bị chặn. Đường `<số hiệu>` (qua `tl extract`) vẫn
  là văn bản thô (GIỚI HẠN ĐÃ KHAI theo quyết định chủ kho), chạy `tl extract --markup-strict` (nguồn dự thảo chưa chứng minh được đã lọc chữ gạch bỏ ⇒ rc 2, kể cả nguồn
  chỉ đọc được qua text/plain), và có GIỚI HẠN ĐÃ KHAI: bộ cắt Điều của `tl extract` dừng ở dòng đầu tiên mở bằng `Điều <số>`
  — một dòng dẫn chiếu như vậy làm MẤT các khoản phía sau mà phép so không thấy; ký tự điều khiển bộ đọc đã xoá trước khi lưu
  cache cũng không tới được chốt; bộ lọc markup của `tl extract` chỉ xét gạch TRỰC TIẾP trên run (chữ gạch qua style có thể còn
  trong văn bản dù `--markup-strict` cho qua) và chặn cả bản export sạch không có dấu sửa; bộ chuyển XML→chữ của nó có thể bỏ
  `w:tab`/`w:br`. Cần ranh giới và nguyên văn chắc chắn thì dùng `--tep <tệp .docx>`. Từ r36 (danh sách CHO PHÉP) đường thô chỉ nhận dòng mà đầu dòng là: số khoản `N.` / `N)` / `(N)` (tối đa 4 chữ số, có thể không
  có), một dấu mở `“` `"` `(` tuỳ chọn (`‘` qua bước đầu dòng nhưng nguồn có `‘`/`’` vẫn bị từ chối CẢ nguồn ở chốt ngoặc/trích dẫn phía trên), rồi một TỪ TRỌN, sau đó đệm ngang và một chữ cái hoặc chữ số (`Điều 3 của …` được nhận) — từ có ít nhất một chữ cái ngoài bảng ASCII a–z/A–Z (chữ tiếng Việt như `Hồ sơ`, `Dữ liệu`, hoặc chữ Latin-1 thuộc miền ký tự nguồn) hoặc từ
  ASCII dài ≥ 2 và không phải một chữ lặp (`Quy trình`, `Ban hành`; `aa …`, `BB …` là nhãn Word sau `z` nên bị chặn); nhãn điểm gõ tay như `đ)`, `(đ)`, `đ.` vì thế bị chặn. Mọi đầu dòng khác — `Tp. …`, `e-mail …`, `A1 …`, `1. A là …`, `ASEAN (…)`, chữ số, ký
  hiệu, dấu đầu dòng, mọi nhãn điểm — chặn CẢ nguồn: dùng `--tep <tệp .docx>`. Nhãn dính thân không có dấu phân biệt (`aHồ…`) và nhãn
  chỉ ngăn bằng khoảng trắng (`ab Hồ …`) không phân biệt được với thân — thuộc bước duyệt ranh giới. Điểm đánh số dạng `N.` / `N)` / `(N)` trùng hình
  dạng số khoản: nếu dãy số sau khi mất cấp vẫn liên tục từ 1, một điểm có thể bị nhận thành khoản riêng — `pham_vi_kiem` của
  đường thô nêu rõ điều này; cần ranh giới chắc chắn thì dùng `--tep <tệp .docx>`. Dòng mà phần mở đầu có hình dạng nhãn điểm nhiều vế
  (`ab c. …`, `Ban a) …`, `(Hồ sơ) là …`, kể cả nhãn bọc nháy/ngoặc như `“ab c”. …`, `ab (c). …` — xét trên toàn phần
  trước từ nối "là") làm đường thô TỪ CHỐI cả Điều — dùng `.docx` có cấp danh sách; cụm từ đứng trước "là"
  (`Hồ sơ là …`) vẫn được nhận; mở đầu dạng `… - …` (`kinh tế - xã hội …`) cũng bị chặn. Ngân sách đọc: văn bản thô quá
  400 000 ký tự (tệp quá 1 600 000 byte không được đọc), hay số đầu dòng quá 4 chữ số, hay `tl extract` in quá 1 600 000 byte ⇒ dừng trước model (rc 2); `.docx` có cây XML sâu quá 128 tầng hay quá 2 000 000 nút, gói quá 64 MiB hay quá 2000 member, số thứ tự âm, gói ZIP dùng kiểu nén ngoài stored/deflate (chuẩn Word/Google Docs) hay member mã hoá, nhãn mở rộng dài quá 64
  ký tự, hay Điều dựng ra quá 400 000 ký tự ⇒ chặn — Điều dài hơn thì đọc thủ công. `.docx` khai một trường đơn trị nhiều lần
  (hai `numPr`, hai `start`, hai `basedOn`, hai `body`/`sdtContent`, hai style cùng `styleId`…) hay gói ZIP có member trùng tên, ⇒ chặn. Tham chiếu style: `pStyle` trỏ style KHÔNG CÓ hoặc khác loại paragraph ⇒ chặn; `rStyle` trỏ style khác loại
  character ⇒ chặn, còn `rStyle` trỏ style không có thì Word bỏ qua và bộ đọc cũng bỏ qua; chuỗi `basedOn` gặp ID không có thì
  dừng ở đó, nối hai style khác loại thì chặn.
- **Cowork:** đường `sub` cần `claude` CLI, đường `api` cần SDK `anthropic` (không nằm trong
  `requirements.txt`, cài tay `pip install anthropic`) cùng `TL_ANTHROPIC_API_KEY`. Thiếu cả
  hai thì lệnh báo HẾT ĐƯỜNG (`rc=3`) kèm lý do từng đường; `tl llm-order` in sẵn đường nào
  có mặt.

### Còn bao nhiêu credit

- **Số dư: chỉ xem được ở Claude Console → Billing.** Chúng tôi chưa tìm thấy endpoint
  nào cho API key thường đọc số dư. Admin API có báo cáo chi phí, nhưng nó cần admin key
  và trả số đã tiêu chứ không phải số còn lại.
- **Key còn sống và còn credit hay không:** `python .claude/dev/launcher.py doctor
  --kiem-song`. Mục `anthropic-api` gửi MỘT lời gọi Messages nhỏ thật (đo 24-11-2026: 26
  token). Chỉ khi trả 2xx mới được nhãn `DUNG_DUOC`. Hết credit hoặc key bị từ chối thì
  ra `CHUA_XAC_THUC`, kèm cách chữa. Khi thiếu `--kiem-song`, riêng mục `anthropic-api` không gọi mạng.
  Có key chỉ là `CO_CREDENTIAL`, không có key là `THIEU`. Thiếu key không bị tính là
  cảnh báo, vì đường này tuỳ chọn.

## agy chỉ chạy đường subscription (`.claude/dev/agy_route.py`, #1808)

agy (Google Antigravity CLI) có hai cách xác thực trong lịch sử `#1802`, nhưng từ `#1808` (Đơn vị 1b)
`.claude/dev/agy_route.py` **chỉ chạy đường `sub`** (đăng nhập Google, thuê bao); không chuyển sang API key.
Công cụ này là dev-side, không nằm trong gói phát hành.

```
python .claude/dev/agy_route.py order                 # xem thứ tự hiệu lực và nguồn của nó
python .claude/dev/agy_route.py order sub             # đặt (lưu bền, chỉ nhận sub)
python .claude/dev/agy_route.py order --reset         # về mặc định sub
python .claude/dev/agy_route.py exec -- -p "câu hỏi"  # chạy agy theo đường sub
```

- **Thứ tự hiệu lực:** cờ `--thu-tu` > tệp `~/.tra_luat_agy.json` (đổi chỗ bằng `TL_AGY_ORDER_FILE`) > biến
  `TL_AGY_ORDER` > mặc định `sub`. Chỉ nhận `sub`. MỌI nguồn có mặt đều được kiểm: chỉ cần cờ, tệp hoặc biến chứa
  `api`, rỗng hay sai định dạng thì dừng với `rc=2` (`LoiCauHinh`, nêu đúng nguồn sai), kể cả khi nguồn ưu tiên hơn ghi `sub`. Tệp này RIÊNG, không dùng chung `~/.tra_luat_llm.json` của `tl llm-order`:
  lệnh ấy ghi đè và xoá cả tệp của nó.
- **Không chuyển sang API key khi `sub` không dùng được.** `settings.json`/`.env` ép provider hoặc chứa khoá thì bước kiểm
  nguồn chặn trước, trả `rc=2`. Đường `sub` bị từ chối trước khi chạy (trả `rc=3`)
  khi `agy models` (trong env đã lọc khoá) trả rc khác 0 mà không phải từ chối cờ tăng cường, thường là chưa đăng nhập, hoặc khi `agy -p /usage` cho thấy nhóm model áp dụng còn `remaining_fraction` ≤ ngưỡng
  (`TL_AGY_SUB_SAN`, mặc định 0). Nhóm áp dụng: nhóm chứa model của `--model`; không có `--model` thì `Gemini Models`.
  `/usage` hỏng hoặc quá `TL_AGY_USAGE_TIMEOUT` giây (mặc định 30) thì không bị coi là hết hạn mức: hạn mức ghi
  `han_muc=KHONG_DO_DUOC` và lượt đi tiếp, nhưng vẫn phải qua điều kiện gửi prompt O1/O2 ở mục kiểm nguồn bên dưới.
- **`agy models` được gọi trước `/usage`** vì khi chưa đăng nhập, `/usage` in URL OAuth rồi treo chờ; `models`
  trả rc 1 ngay. Mỗi lượt vì thế tốn thêm thời gian của một lần `agy models` (đo trên máy Windows: khoảng 8 giây);
  `models` hỏng thì có thể thêm một lần hỏi lại, xem mục kiểm nguồn bên dưới.
- **Lượt agy đã chạy mà lỗi (kể cả hết hạn mức giữa chừng) thì DỪNG với rc 4**, không chuyển đường và không
  nhắc chạy lại bằng API key.
- **Khoá:** `dung_env` là bộ lọc env duy nhất của đường `sub`: gỡ mọi biến có tên `GEMINI`/`GOOGLE` kèm `KEY`, `TOKEN` hoặc
  `CREDENTIALS`, `GOOGLE_GENAI_USE_VERTEXAI`, các biến lái `agy` khỏi đăng nhập Google (`AGY_LLM_GATEWAY*`, `AGY_ADC_AUTH`,
  `CLOUD_CODE_URL`), cùng `TL_MASTER_KEY` và `TL_AGENT_CREDS_FILEID` (không phân biệt hoa thường).
  Launcher (dự phòng khi không nạp được router) và `cai-agy` dùng cùng luật.
- **Cài đặt cloud (`ops/cloud_agent_creds.py cai-agy`, Đơn vị 2a / B7):** giữ sàn `AGY_VER` (`1.5.16`) và
  kiểm băm sha512 khi cài, giữ bản tự cập nhật mới hơn, chạy `--version` trong env đã lọc (từ chối đầu ra
  mâu thuẫn), chỉ đọc `settings.json` để cảnh báo cấu hình xung đột/hỏng mà không tạo/xóa/sửa `settings.json`
  hay `CLAUDE_ENV_FILE`, và luôn giữ `rc 0` cho hook phiên (mã thoát hook không là tín hiệu cho phép chạy).
- **Kiểm nguồn HỢP, biên nhận và sàn phiên bản (`1c`, B6 + B1):** `exec` chạy đúng thứ tự (1) giải binary + SHA-256,
  (2) kiểm nguồn trên **HỢP** mọi thư mục nhà ứng viên (`HOME`, `USERPROFILE`, `HOMEDRIVE`+`HOMEPATH`, quét
  `~/.gemini/.env`, `~/.gemini/settings.json`, `~/.gemini/antigravity-cli/settings.json` và `.env`/`.gemini/settings.json`
  từ `cwd` tới gốc kho/nhà bao quanh, kèm `.gemini/.env` của từng thư mục ấy; ngoài cả hai chỉ kiểm tại `cwd`; `.env` nhận cả
  dạng `KHOA=…` lẫn `KHOA: …`), chặn thêm `selectedType`/`selectedAuthType`
  (không phân biệt hoa thường) và `GOOGLE_GENAI_USE_VERTEXAI` trong `.env`, (3) `--version` đạt sàn `AGY_VER` qua
  helper ở `ops/cloud_agent_creds.py` (chạy rời hoặc lỗi nạp ⇒ `rc=2`), (4) `models` rồi `/usage`. Bước (2) đặt ngay đầu
  `kiem_sub` (dùng chung cho `exec` và `doctor --kiem-song`): nguồn bẩn, không đọc được hoặc tập nhà rỗng ⇒ chặn trước
  `models`/`/usage` (`chan_nguon=True`, `exec` trả `rc=2`), không giữ giá trị bí mật trong biên nhận `bien_nhan_cach_ly.v1`.
  Trước prompt kiểm lại `binary_sha256` và `env_hash`. Đường gửi prompt của `exec` mở theo O1: `models`, `/usage` và prompt đều
  mang `--settings {"modelProvider":""}` đứng trước đối số người gọi (người gọi không được đưa `--settings`). Khi `models` trả
  `rc=2` thì `kiem_sub` coi là `agy` từ chối cờ tăng cường. Khi `models` trả `rc` khác 0 và khác 2, `kiem_sub` hỏi lại đúng lệnh ấy một lần
  (hạn 15 giây), gộp stderr vào stdout; lần ấy cũng thoát với `rc` khác 0 và có dòng mở đầu bằng `Error: --settings` rồi tới dấu `:` hay
  khoảng trắng thì cũng là từ chối cờ. `models` quá hạn hay không khởi chạy được thì không hỏi lại. Gặp từ chối cờ, `exec` dừng `rc=2`, nói
  đúng nguyên nhân và không in đầu ra của `agy`. Bỏ hằng ấy thì
  `exec` dừng `rc=2` trước prompt, trừ khi có biên bản P0 kèm xác nhận chủ kho chấp nhận giới hạn
  `"cach ly theo danh muc, chua chung minh day du"` (O2, không dùng).
- **Biên bản P0 (đo 23-12-2026, không prompt, khoá giả).** Linux, `agy` 1.5.16 (sha256 `05245f43…`), mạng tách `unshare -rn`, nhà tạm;
  Windows, `agy` 1.6.3 (sha256 `9f3b942a…`), nhà tạm, mọi proxy trỏ cổng chết. Bảng đo gốc không lưu
  trong kho; review mã lượt 7 của #1860 đã đối chiếu biên bản với bảng ấy. Mỗi dòng ghi bản đã đo:
  - Cả hai bản: `~/.gemini/antigravity-cli/settings.json` có `modelProvider` là `gemini` và env có `GEMINI_API_KEY` thì `agy` đi đường API key;
    thêm `--settings {"modelProvider":""}` thì về đường đăng nhập Google. Giá trị `modelProvider` lạ bị từ chối với `rc=1`.
  - Cả hai bản: `AGY_LLM_GATEWAY_URL` thắng cả `--settings` ấy, nên phải gỡ khỏi env.
  - Thư mục nhà: 1.5.16 trên Linux chỉ `HOME`; 1.6.3 trên Windows chỉ `USERPROFILE`.
  - Chỉ đo 1.5.16: có `gemini` mà thiếu `GEMINI_API_KEY` thì không đi đường API key; chọn `gemini` bằng `--settings` kèm khoá thì đi đường API key;
    `--settings` lặp thì cờ sau thắng; `agy` không mở `.env`, `~/.gemini/settings.json` hay `.gemini/settings.json` của dự án. Kiểm nguồn vẫn
    quét các tệp ấy.
  - Chỉ đo 1.6.3, đăng nhập thật trên Windows: `models` với cờ và env đã lọc trả `rc=0`, có các model chỉ đường đăng nhập mới có.
  - Chưa đo ở bản nào: `GOOGLE_API_KEY` thay `GEMINI_API_KEY`; `AGY_ADC_AUTH` và `CLOUD_CODE_URL` (gỡ khỏi env để phòng); cấu hình quản trị máy
    (`/etc/antigravity/admin_settings.json`); model tự khai trong `settings.json`; cửa sổ TOCTOU của tệp cấu hình giữa bước 2 và prompt.
  - Chưa đo các ca trên ở bản `agy` khác hai bản ấy, trừ dòng dưới.
- **Đo thêm 26-12-2026, ngoài biên bản P0.** Linux, `agy` 1.6.4 (sha256 `043f28fe…`), mạng tách `unshare -rn`, nhà tạm, không khoá, lệnh `models`: giá trị
  `modelProvider` lạ bị từ chối với `rc=1`, stderr là `Error: --settings: invalid value …`; cờ không có trong bản ấy thì `rc=2`,
  `flags provided but not defined: …`; `--settings {"modelProvider":""}` được nhận, dừng ở lời đòi đăng nhập.
- **Mã thoát:** 0 agy chạy xong · 2 cú pháp, cấu hình, kiểm nguồn, sàn B1 hoặc thiếu O1/O2 sai, hay `agy` từ chối cờ tăng cường · 3 đường `sub` không dùng được trước khi chạy ·
  4 agy đã chạy mà rc khác 0 · 127 không tìm thấy agy (`TL_AGY_BIN` để chỉ đường dẫn).
- Muốn có chốt `run.json` quanh lượt gọi: `python .claude/dev/launcher.py run … -- python .claude/dev/agy_route.py exec -- …`.
- Phản chứng: `python .claude/dev/agy_route_test.py` (CI chạy qua `ci_dang_ky_test.py --chay`).

### Đọc kết quả agy trong doctor
So sánh `python .claude/dev/launcher.py doctor --json` với `python .claude/dev/launcher.py doctor --json --kiem-song`.

| Mục | Mặc định | Khi thêm `--kiem-song` |
|---|---|---|
| `antigravity` | Kiểm nguồn bước (2) B6 (quét HỢP nhà ứng viên; rỗng ⇒ không đọc `~/.gemini/*` thật, gắn `nguon_home: vang`), chạy `agy models` trong env đã lọc, gắn `san_phien_ban` theo B8 | Vẫn kiểm nguồn + đăng nhập Google trong env đã lọc |
| `agy-thu-tu` | Hiện thứ tự và nguồn cấu hình, mặc định `sub` (chỉ nhận `sub`; cấu hình chứa `api` báo `KHONG_DO_DUOC`) | Vẫn chỉ đọc cấu hình |
| `antigravity-api` | Nạp helper thuần B2 (`scripts/tl_core/agent_creds_id.py`) kiểm `TL_MASTER_KEY` + ID gói Drive (`CO_CREDENTIAL` chưa tải/chưa xác thực, `CHUA_XAC_THUC` khi thiếu master/`tl.py`, `KHONG_DO_DUOC` khi lỗi helper/ID) | Đóng hoàn toàn đường API: không tải Drive, không gọi `agy` với `--settings` chọn `gemini`, wrapper hay API Gemini |
| `agy-han-muc` | `CO_MAT` khi có agy và bộ định tuyến hợp lệ, chưa đo hạn mức (0 lời gọi CLI) | Gọi `kiem_sub` (có bước (2) kiểm nguồn HỢP ngay đầu hàm trước `models` và `/usage`); bẩn/lỗi đọc/tập nhà rỗng ⇒ `KHONG_DO_DUOC`; `agy` từ chối cờ tăng cường cũng ⇒ `KHONG_DO_DUOC` với lời chung, chạy `exec` để thấy nguyên nhân |

Trong `doctor` (cả mặc định lẫn `--kiem-song`), đường API của `antigravity-api` bị đóng: không dùng
`TL_GEMINI_API_KEY`, không chạy `agy` với `--settings` chọn `gemini`, không chạy `agent-creds-exec --gemini`, không
`runpy` `tl_gws.py` và không gọi API Gemini. Các probe `--version` và `models` của `agy` ở bảng
`CONG_CU` cũng chạy trong bản sao env đã lọc khóa và `TL_MASTER_KEY` (sau bước (2) kiểm nguồn HỢP B6;
bẩn/lỗi đọc ⇒ `KHONG_DO_DUOC`, 0 `models`, 0 `--version`), và kết quả `models` chỉ tái dùng
sang `antigravity` khi băm env đã lọc khớp. `san_phien_ban` (`dat`/`duoi_san`/`khong_doc_duoc`/`chua_do`, B8)
chỉ bổ sung thông tin, không đổi `trang_thai`, `chi_tiet` hay mã thoát. Khi `mt` không có biến nhà
(`HOME`, `USERPROFILE`, `HOMEDRIVE`+`HOMEPATH`), `doctor` mặc định giữ nguyên `trang_thai`, ghi `nguon_home: vang`
và khai giới hạn `"doctor không quét ~/.gemini khi env không có biến nhà"` (JSON `gioi_han_da_khai` và chân trang);
riêng `doctor --kiem-song` ở `agy-han-muc` vẫn chặn fail-closed `KHONG_DO_DUOC` (0 `models`, 0 `/usage`).
Tệp `.enc` cục bộ không chứng minh đã có cấu hình.
Phần còn lại thấp nhất bằng hoặc dưới sàn `TL_AGY_SUB_SAN` (mặc định 0) thì hiện `CO_MAT` và
`het han muc`. Trên sàn thì hiện `DUNG_DUOC`. Khi không đo được, doctor hiện `KHONG_DO_DUOC`,
dù `agy_route.py exec` vẫn có thể chọn `sub`. Không suy ra hết hạn mức từ lỗi đo.
Hai mục API và hạn mức chỉ bổ sung thông tin, không thay đổi kết luận hoặc mã thoát kể cả với
`--doi-kha-dung`. Khi không kiểm sống, hai mục này không gọi mạng, nhưng phép đo đăng nhập vẫn có thể gọi mạng.

### Lệnh thử tường minh gói Drive (`thu-agy-api`, Đơn vị 3b / B5)
Chỉ chạy khi chủ kho yêu cầu thử cho lượt cụ thể; `doctor` / `doctor --kiem-song` / `exec` vẫn đóng hoàn toàn đường API:

```bash
python .claude/dev/launcher.py thu-agy-api --json --timeout-giay 90
```

Lệnh tạo `ma_luot` ngẫu nhiên và lọc bỏ biến khóa API cũ (`GEMINI_API_KEY`, `GOOGLE_API_KEY`, `TL_GEMINI_API_KEY`, ...) khỏi env của wrapper.
Rồi, trước wrapper, lệnh kiểm nguồn HỢP, sàn phiên bản và băm binary bằng `agy_route.chuan_bi_kiem_khoa` trong cùng hạn, và kiểm lại
băm ngay trước khi gọi; nguồn bẩn, vắng biến nhà, dưới sàn hoặc binary đổi ⇒ `KHONG_DO_DUOC`, `buoc: "kiem_nguon"`, mã `2`, 0 wrapper.
Kiểm đạt thì gọi `scripts/tl.py agent-creds-exec --gemini -- <agy tuyệt đối> --settings '{"modelProvider":"gemini"}' models` qua ba pipe
tiêu chuẩn: stdin gửi handshake JSON v1 (`remaining_ms` ≤ 90000), stdout nhận biên nhận JSON, stderr chỉ thu, không đưa vào kết quả.
stdout và stderr thu đồng thời, mỗi kênh có trần kích thước; cả cây bị dọn khi quá hạn hoặc khi con giữ stdout hay stderr.
Thành công chỉ báo `CO_CREDENTIAL` (`"da liet ke model qua goi Drive"`), **không** nâng `DUNG_DUOC` và
không chứng minh khóa hợp lệ, còn số dư hay chạy được prompt. Biên nhận giả, sai lượt, 2 dòng, cắt ngắn, thừa/thiếu trường
hoặc mâu thuẫn `rc` đều trả `KHONG_DO_DUOC`. Mã thoát quy về bảng chuẩn launcher (`0` `CO_CREDENTIAL`, `2` tham số sai hoặc kiểm nguồn không đạt,
`12` `THIEU`, `13` `CHUA_XAC_THUC`, `15` `KHONG_DO_DUOC`/biên nhận/lỗi bước tải-giải mã-cấu hình-CLI, `124` quá hạn đã dọn cây, `125` chỉ khi lỗi dọn cây chưa xác minh);
JSON giữ nguyên `rc_wrapper` và `rc_cli` gốc. Phản chứng ngoại tuyến: `python -B -u .claude/dev/launcher_agy_api_test.py`.

### Hợp đồng `launcher run` và kiểm kê caller (Đơn vị 3c)
Khi gọi Antigravity qua `launcher.py run`, chỉ chấp nhận khuôn chuẩn `<python> <đường dẫn chuẩn tới .claude/dev/agy_route.py của kho> exec [--thu-tu sub] -- <đối số agy ...>` (đối chiếu đường dẫn thực — `os.path.samefile`, bắt cả symlink/hardlink — với `.claude/dev/agy_route.py` thuộc kho hiện tại; đường dẫn tương đối resolve theo gốc kho đã chốt, cùng cwd với tiến trình con; không suy provider từ tên Python trần). `run` từ chối fail-closed (mã `2`, 0 tiến trình agent con; chỉ đã chạy probe git chỉ-đọc của chốt workspace): argv có token tên `agy`/`agy.exe`/`agy.cmd` ở BẤT KỲ vị trí nào khi không đúng khuôn chuẩn, kể cả đường dẫn tuyệt đối hay nằm sau lệnh bọc (`timeout`, `nohup`, `npx`, `env`…); argv có BẤT KỲ token nào nhắc `agy_route` (tên tệp, module `-m`, chuỗi lệnh shell hay `-c`) hoặc resolve tới `agy_route.py` của kho mà không đúng khuôn chuẩn — gồm gọi trực tiếp, qua `-m`, ngoài kho, lồng trong lệnh khác, cờ Python không nhận diện (`-i`, `--`, `py -V:…`, `py -3.12-arm64`), trình thông dịch ngoài `py`/`python[N[.N]]` (`pythonw`, `python3.13t`), thiếu `exec`/`--`, sai `--thu-tu` hoặc kèm cờ ép provider; chuyển tiếp `agent-creds-exec --gemini` ở bất kỳ vị trí nào, không phụ thuộc trình thông dịch hay lệnh bọc đứng trước, kể cả mọi tiền tố viết tắt `--g`…`--gemin` mà argparse chấp nhận (dùng `thu-agy-api`; giữ nguyên nhánh `--claude` và `--gemini` nằm sau `--`); dùng `--agent` để vượt chốt hoặc đổi danh tính. Khi đúng khuôn, `run.json` ghi `agent_suy_ra: "agy"`, `provider: "google_antigravity"`, `execution_surface: "antigravity"`, `transport: "machine/local"`, `launcher_trung_gian: ".claude/dev/agy_route.py"`, `agy_route_sha256`, `agy_provider: "google"`, `agy_kenh: "sub"`, cùng `agy_model_khai_bao`/`agy_ho_model_khai_bao`/`agy_model_nguon` từ `--model` (không có `--model` thì `null`/`khong_co`, không bịa identity). `agent_suy_ra: "agy"` chỉ là giá trị ghi đè trong `run.json`, nằm ngoài `AGENT_CHO_PHEP` (`--agent agy` vẫn bị từ chối); probe vẫn theo `_quyet_dinh_agent` (`khong`). `transport_sha256` vẫn là băm trình thông dịch Python thực thi, KHÔNG phải băm `agy`; danh tính route nằm ở `agy_route_sha256`. Hợp đồng AST của `ops/bien_nhan_v2.py` không đổi.

| Nơi gọi trong kho | Vai trò / trạng thái |
|---|---|
| `.claude/dev/agy_route.py` | Bộ định tuyến đường `sub` duy nhất (`exec`, `order`). |
| `.claude/dev/launcher.py` | `doctor` (B2/B6/B8), `thu-agy-api` (lệnh thử B5 duy nhất gọi `agent-creds-exec --gemini`), `run` (cưỡng chế khuôn chuẩn). |
| `.claude/hooks/session-start.sh`, `ops/cloud_agent_creds.py` | Cài/kiểm phiên bản (`--version`, env đã lọc) và chỉ đọc cảnh báo `settings.json`; giữ `rc 0`. |
| `scripts/tl.py`, `scripts/tl_gws.py`, `.claude/hooks/pretooluse_guard.py` | Cài đặt/chặn subagent của `agent-creds-exec` (nhánh `--gemini` theo B5, nhánh `--claude` độc lập). |
| `ops/environment/update-windows.ps1`, `update-linux.sh`, `login-windows.ps1` | `update-*` cài/cập nhật có kiểm sha256 (`agy --version` only); `login-windows.ps1` chỉ thêm PATH. |
| `.github/` | Không có caller `agy`, `agy_route.py` hay `agent-creds-exec`. |

**Giới hạn:** `launcher run` là trình chạy đa dụng, không tuyên bố kiểm soát lệnh tự viết bên ngoài, mã tùy ý trong script/module khác hay tiến trình do shell sinh sau khi người dùng khai `--agent`. Chốt quét theo chuỗi nên cũng chặn lệnh khác chỉ nhắc `agy_route.py` hoặc có token đúng bằng `agy` trong argv (ví dụ prompt nội tuyến cho `claude`, tham số tìm kiếm); đưa nội dung ấy vào tệp prompt. Chốt nhận `agy` theo thành phần cuối của tên viết trong argv, không theo tệp mà hệ điều hành mở: `…\agy.exe\x\..`, `…\agy.exe::$DATA`, tên ngắn 8.3, bản sao hay liên kết mang tên khác không bị nhận ra và chạy với nguyên env, không qua lọc khoá. Đừng gọi `agy` bằng các dạng ấy; dùng khuôn chuẩn ở trên. Phản chứng ngoại tuyến: `python -B -u .claude/dev/launcher_agy_run_test.py`.

### DeepSeek qua `launcher run` (#2218, `ADR-0071` điều a)

DeepSeek không có CLI: lượt gọi là `ops/deepseek_ban_va.py goi`. Lệnh đúng khuôn `<python> [cờ Python] <ops/deepseek_ban_va.py> goi …`, với
đường dẫn thực trỏ tới bản của workspace hay bản của kho chứa launcher, thì `run.json` ghi `provider: "deepseek"`,
`execution_surface: "api_ban_va"`, `transport: "machine"`, `agent_suy_ra: "deepseek"`:

```bash
python .claude/dev/launcher.py run --run-root ~/.tl-runs --name <tên> --workspace <clone> -- python3 -B ops/deepseek_ban_va.py goi --lease … --ho-so … --model …
```

Không cần `--agent`; `--agent khong` cũng được, `--agent claude|codex` bị chặn mã 2. Lệnh con `ap`, `kiem` không gọi DeepSeek, và mọi cách gọi khác khuôn
trên (vỏ shell, `-m`, lệnh bọc, cờ hay `--` trước `goi`, `pythonw`, `py -V:…`, bản sao ở kho khác) không được nhận: chúng theo luật chung của `--agent` ở mục dưới.
`[cờ Python]` chỉ gồm các cờ launcher biết: cụm cờ ngắn ghép từ các chữ `BuEsSIOqbdvPRtx`, `-W`, `-X` và `--check-hash-based-pycs` kèm đối số; riêng `py` thêm số phiên bản
như `-3`, `-3.12`, `-3.12-64`. Có cờ khác đứng trước tệp (`-i`, `--`, `py -3.12-arm64`) thì lệnh cũng không được nhận.
Danh tính này nói lệnh nào được chạy, không chứng minh DeepSeek đã trả lời: bằng chứng của lời gọi, model và số lượt nằm ở `bien_nhan.json` của công cụ.
`transport_sha256` là băm của tệp lệnh đầu (trình Python, hay bộ phóng `py` khi gọi bằng `py`, không phải Python mà `py` chọn); sổ không băm tệp công cụ, nên không phân biệt bản của workspace với bản của kho chứa launcher. Phản chứng:
`python -B -u .claude/dev/launcher_agy_run_test.py`.

## Các chốt

Chạy trước khi gọi agent, hoặc gói luôn lượt gọi:

```bash
# chỉ kiểm, không gọi gì
python .claude/dev/launcher.py check \
  --expected-repo ducthangho/tra-luat \
  --expected-root-commit <sha40> \
  --expected-head <sha40> --expected-ref <nhánh> --require-clean --json

# kiểm rồi gọi CLI chính thức; lệnh đặt sau `--`
python .claude/dev/launcher.py run \
  --run-root ~/.tl-runs --name codex-review \
  --expected-repo ducthangho/tra-luat \
  --prompt-file nhiem_vu.txt --expected-prompt-sha256 <sha256> \
  --deadline-utc 2026-08-13T09:00:00Z \
  -- codex exec -s read-only "Doc tep {PROMPT_FILE} va thuc hien dung theo do."

python .claude/dev/launcher.py status --run-root ~/.tl-runs --id <short_id>
python .claude/dev/launcher.py stop   --run-root ~/.tl-runs --id <short_id>
```

### `--agent`: khai agent của lượt, đừng để launcher đoán (từ launcher 1.6.0, #1335)

Launcher chọn probe (`claude_trust` cho claude) và ghi `provider`/`execution_surface`/`transport`
vào `run.json` từ CÙNG một quyết định. Không khai `--agent` thì nó chỉ suy ra từ TÊN `lenh[0]`
(cắt một đuôi `.exe/.cmd/.bat/.ps1`, casefold): `claude`/`codex` ⇒ agent ấy, còn lại ⇒ `khong`.
`lenh[0]` là vỏ shell đã biết (`bash sh dash zsh ksh cmd powershell pwsh env wsl`) mà không khai
⇒ **CHẶN, mã 2**: launcher không đọc chuỗi shell, nên không biết lệnh bên trong chạy agent nào.

```bash
# BỊ CHẶN (mã 2): đi qua vỏ shell, không khai
python .claude/dev/launcher.py run --run-root ~/.tl-runs -- bash -c 'cd "$0" && claude -p x' /w
# CHỮA: khai agent bên trong; lượt không chạy agent nào thì khai --agent khong
python .claude/dev/launcher.py run --run-root ~/.tl-runs --agent claude -- bash -c 'cd "$0" && claude -p x' /w
```

`--agent` nhận đúng `claude`, `codex`, `khong` (không casefold); lặp cờ ⇒ mã 2. `run.json` ghi
`agent_da_khai` (`null` = không khai), `agent_suy_ra`, `probe_da_chay`, `probe_bo_qua`.
`transport_sha256` là băm tệp `lenh[0]` resolve theo `cwd` = workspace và `PATH` của con (`thuc_thi_duong_dan`),
con được phóng bằng chính đường ấy; không resolve được ⇒ `null` + `thuc_thi_ly_do`. Shim `.cmd`/npm: băm SHIM.

Chốt danh tính `ANTHROPIC_BASE_URL`: lượt agent `claude` (khai `--agent claude` hay suy từ tên lệnh) bị chặn với mã 2
khi biến `ANTHROPIC_BASE_URL` có mặt trong môi trường tiến trình mà không đúng dạng cho phép `https://api.anthropic.com`,
tuỳ chọn `:443` và một `/` cuối (so nguyên văn, không phân biệt hoa thường, chỉ ký tự ASCII; giá trị rỗng cũng bị
chặn). Lối ra: gỡ hoặc sửa biến, hoặc khai `--agent khong` nếu lượt không cần danh tính Anthropic. Môi trường Claude
Code trên cloud đặt sẵn giá trị hợp lệ. Giới hạn: launcher chỉ đọc biến tiến trình, không đọc tệp settings của Claude
Code hay các biến định tuyến khác như `CLAUDE_CODE_USE_BEDROCK` và `CLAUDE_CODE_USE_VERTEX`.

### Trust tạm cho Claude: `--tam-trust-claude` (#1906)

Lượt agent `claude` bị chặn mã 15 khi đường dẫn workspace chưa có `hasTrustDialogAccepted: true` trong `~/.claude.json`.
Trust gắn với đường dẫn: clone đặt ở đường dẫn chưa từng được trust thì bị chặn, đặt lại vào đường dẫn đã trust thì không.
Cờ này thêm trust cho đúng workspace còn thiếu, rồi gỡ khi lượt xong:

```bash
python .claude/dev/launcher.py run --run-root ~/.tl-runs --name <tên> \
  --workspace <clone> --expected-repo ducthangho/tra-luat --expected-root-commit <sha40> \
  --expected-head <sha40> --require-clean \
  --tam-trust-claude "clone tạm của packet <N>" \
  --prompt-file nhiem_vu.txt --expected-prompt-sha256 <sha256> \
  -- claude -p "Đọc tệp {PROMPT_FILE} và thực hiện đúng theo đó."
```

- **Điều kiện:** agent là `claude`, lý do khác rỗng, một dòng, in được, có đủ `--expected-repo`, `--expected-root-commit`, `--require-clean`; thiếu thì mã 2.
  Kho, commit gốc hay cây không đạt thì dừng bằng mã của chốt ấy, chưa đụng cấu hình.
- **Trust người dùng đã đặt** thì giữ nguyên và không gỡ. Bị đặt `false`, dùng profile riêng, cấu hình hỏng hay thiếu thì vẫn mã 15.
- **`run.json`** có `tam_trust_ly_do`, `tam_trust_da_them`, `tam_trust_da_go`, `tam_trust_preflight_sau`. Lượt sạch là
  `trang_thai: xong` kèm `tam_trust_da_go: true`, hoặc kèm `tam_trust_da_them: false` khi trust có sẵn.
- **Mã 18** (`trang_thai: trust_tam_chua_go`): lượt đã chạy hết nhưng chưa chứng minh được là đã gỡ; `ma_thoat` vẫn là mã của con.
  Lượt bị ngắt hay bị chặn vì lý do khác giữ mã cũ, nên luôn đọc thêm `tam_trust_da_go`.
- **Launcher chết giữa chừng** thì sổ còn ở `~/.claude.json.tl-tam-trust/`. Lượt Claude không cờ trên workspace ấy bị chặn mã 15; lượt có
  cờ kế tiếp tự dọn sổ của launcher đã chết rồi chạy, trừ khi không chứng minh được trust ấy là của sổ thì vẫn mã 15. Dọn tay: `python .claude/dev/launcher.py don-trust-tam` (0 là sạch, 18 là chưa chứng minh được đã sạch).
- **`don-trust-tam` trả 18:** đọc lý do in ra. Còn lượt Claude hay launcher đang chạy thì đợi nó xong rồi gọi lại. Vẫn 18 thì chuyển lý do
  và các đường dẫn sổ (nếu có) cho người dùng máy tự xem; agent không tự xoá sổ hay sửa cấu hình. Sổ hỏng chặn mã 15 cho lượt Claude ở mọi workspace.
- `--bo-qua-probe` không vượt được chốt trust, kể cả khi đi cùng cờ này.

### Ba thứ đã trả giá khi dựng lượt chạy thật (14-08-2026)

**`--run-root` phải nằm NGOÀI kho.** Thư mục chạy không có trong bảng loại trừ của
`release-verify`, nên để trong kho là đẻ `extra_files` và gate đỏ ở chỗ chẳng liên
quan gì tới việc đang làm.

**Vân tay kho đo trên clone NÔNG là vân tay GIẢ.** `git rev-list --max-parents=0 HEAD`
trên clone nông trả về **ranh giới cắt**, không phải commit gốc — và nó trông y hệt
một sha gốc thật. Đo được ca thật: cùng một kho cho `dfb94186…` khi nông (174 commit)
và `394e9346…` sau `git fetch --unshallow` (607 commit). Neo nhầm số đầu thì mọi lượt
chạy trên clone ĐẦY ĐỦ bị chặn oan, còn lượt chạy trên một clone nông khác lại "khớp"
một cách vô nghĩa. Luôn `git rev-parse --is-shallow-repository` **trước** khi lấy vân
tay; `false` rồi mới đo. (Chốt `--expected-root-commit` bắt được ca này — `rc=11`, nêu
cả số mong đợi lẫn số thực tế.)

**Đừng lấy `git worktree` làm workspace cho agent có sandbox.** Worktree để metadata
git ở `.git` của kho chính, tức **ngoài** workspace; sandbox `workspace-write` chỉ cho
ghi trong workspace nên mọi `git fetch`/`git gc` trong worktree bị chặn. Đã đo: phiên
codex báo đúng triệu chứng ấy và phải xoay sang đọc ref local. Cần agent fetch được
thì dựng **clone riêng** (`git clone --no-hardlinks`), chấp nhận tốn đĩa. Worktree vẫn
tốt cho lượt chỉ ĐỌC cây ở một head cố định.

### Bốn thứ đã trả giá ở lượt gọi `codex` thật (16-08-2026)

**`trang_thai=xong` + `ma_thoat=0` KHÔNG nghĩa là việc đã làm.** Lượt gọi reviewer đầu
tiên trả đúng hai trường ấy, và nó chạy **43 giây** rồi thoát — agent dừng ngay ở bước
đầu vì môi trường thiếu quyền, và từ chối làm tiếp. Cả hai trường trong sổ đều xanh:
launcher đo VÒNG ĐỜI TIẾN TRÌNH, nó không biết nội dung công việc và không thể biết.
Thứ tố cáo là thời lượng và kích thước đầu ra, nên từ nay sổ ghi thẳng
`thoi_luong_giay`, `stdout_byte`, `stderr_byte`, và `run` in chúng ngay cạnh dòng
`trang thai`. Đo được sau khi vá, hai lượt có `trang_thai`/`ma_thoat` **giống hệt nhau**:

```
ca rỗng (exit 0 tức thì) : trang thai: xong  ma_thoat=0   thoi luong: 0.007s  stdout=0B
ca làm việc thật         : trang thai: xong  ma_thoat=0   thoi luong: 2.01s   stdout=21B
```

Ai gọi tự động phải tự đặt ngưỡng cho ba số ấy. Không có ngưỡng thì "xong" chỉ là chữ.

**Sandbox `workspace-write` của codex chặn CẢ `.git` LẪN mạng — và hai thứ đó hỏng
khác nhau.** Triệu chứng cụ thể để nhận ra: `git fetch` trả `rc=255` kèm
`.git/FETCH_HEAD: Read-only file system`, còn `git ls-remote` thì lỗi kết nối. Mở đúng
hai chốt, không cần mở toang:

```
-c 'sandbox_workspace_write.network_access=true'
-c 'sandbox_workspace_write.writable_roots=["<workspace>/.git","/tmp"]'
```

`/tmp` cần vì công thức đo trên cây đã merge dựng thư mục tạm. Đo được sau khi thêm:
`fetch_rc=0`, `lsremote_rc=0`. **Đừng nhảy sang
`--dangerously-bypass-approvals-and-sandbox`** dù mô tả của nó khớp hoàn cảnh container
("environments that are externally sandboxed") — mở hai khoá trên là đủ, và giữ được
điều kiện agent không ghi ra ngoài workspace.

**Luôn kèm `--strict-config`.** Gõ sai tên khoá `-c` thì codex BỎ QUA im lặng: lượt chạy
vẫn xanh, sandbox vẫn đóng, và ta tưởng đã mở. `--strict-config` biến chỗ đó thành đỏ.
Cùng họ với "cổng không nói dối, nó vắng mặt".

**`--full-auto` KHÔNG tồn tại ở `codex exec` 0.147.0** — nó trả `rc=2` usage error, tức
lệnh không chạy gì cả. Cờ đúng là `-s <read-only|workspace-write|danger-full-access>`,
và `--approve-for-me` nếu cần tự duyệt. Kiểm bằng `codex exec --help` trên CHÍNH bản
đang cài, đừng chép cờ từ trí nhớ hay từ tài liệu của bản khác.

**Nhắc lại bài học worktree ở trên, vì lượt này đã lặp lại nó.** Đoạn "Đừng lấy
`git worktree` làm workspace cho agent có sandbox" viết từ 14-08 mà lượt 16-08 vẫn dựng
worktree trước rồi mới đổi sang clone. Vân tay nhận ra sớm: trong worktree, `.git` là
một **tệp** trỏ ra ngoài, nên `test -d .git` trả sai. Kiểm một dòng đó trước khi giao
workspace cho agent.

### `codex login status` chỉ đọc TỆP — đòi bằng chứng dương

`codex login status` in `Logged in using ChatGPT` dựa trên `~/.codex/auth.json` chứ
KHÔNG hỏi máy chủ, nên nó báo đăng nhập với một token đã bị thu hồi (đo 16-08-2026).
Hook `session-start.sh` cũng dựa vào lệnh này ở chốt "không ghi đè khi đã đăng nhập",
nên chốt ấy thừa hưởng đúng điểm mù.

Muốn biết token còn sống thì gọi thật một lượt và đòi kết quả:

```bash
codex exec --skip-git-repo-check -C /tmp 'Reply with exactly: PONG'
```

Đòi `rc=0` VÀ chuỗi `PONG` trong đầu ra. Lượt gọi thật in kèm `auth_mode`, tài khoản và
số token đã dùng — đó mới là bằng chứng máy chủ đã nhận, khác hẳn một dòng đọc từ đĩa.

Gọi Claude thì thay phần sau `--` bằng `claude -p "..."`. Không có gì khác đổi.

### `{PROMPT_FILE}` — neo prompt kín *sau* khi sinh con

`--prompt-file` + `--expected-prompt-sha256` mới chỉ khép cửa sổ **trước** lúc chạy:
hash được kiểm lại ngay trước khi sinh con. Nhưng nếu lệnh tự mở lại đường dẫn gốc
(`... "Doc tep nhiem_vu.txt ..."`) thì ai đó đổi nội dung tệp *sau* thời điểm đó vẫn
qua mặt được neo.

Viết `{PROMPT_FILE}` ở đâu trong lệnh thì chỗ đó được thay bằng **bản chụp bất biến**
trong thư mục lượt chạy, nên con đọc đúng thứ đã được hash. Thay ở mọi lần xuất hiện,
kể cả khi lồng trong một đối số lớn (`--file={PROMPT_FILE}`). Sổ ghi
`prompt_kin_hoan_toan: true`; không dùng thì ghi `false` — không giả vờ là đã kín.
Có `{PROMPT_FILE}` mà quên `--prompt-file` thì bị chặn (mã 2), vì nếu không con sẽ
nhận đúng chuỗi `{PROMPT_FILE}` làm đường dẫn.

Bản chụp ghi quyền `0600` và **bị xoá khi con thoát** (prompt có thể chứa bí mật —
đó cũng là lý do sổ không lưu đối số nguyên văn). Cần giữ để truy vết thì
`--giu-ban-chup`.

### `{KET_QUA_FILE}` — tệp kết quả của lượt, có băm

Launcher thay mọi lần xuất hiện của `{KET_QUA_FILE}` trong lệnh bằng đường dẫn tuyệt đối
`<thư mục lượt>/ket-qua.json`, kể cả khi chỗ giữ nằm trong một đối số như
`--out={KET_QUA_FILE}`. Launcher tự cấp đường dẫn này. Người gọi không có cờ chọn vị trí.

Lệnh có `{KET_QUA_FILE}` thì `run.json` có bốn khoá `ket_qua_tep`, `ket_qua_sha256`,
`ket_qua_byte` và `ket_qua_trang_thai`. Launcher điền các khoá khi lập bản ghi lượt sau
`_cap_id`, trước khi kiểm prompt và thay chỗ giữ. Trạng thái ban đầu là `khong_chay`.
Lỗi chốt hoặc probe trước `_cap_id` thì chưa có các khoá này. Nếu lệnh không có
`{KET_QUA_FILE}`, `run.json` không có khoá `ket_qua_*` nào.

`ket_qua_trang_thai` nhận một trong năm giá trị sau.

- `khong_chay`: lượt dừng trước khi đọc tệp, chẳng hạn khi prompt đổi hoặc không sinh được tiến trình con.
- `co`: đọc được tệp thường. `ket_qua_sha256` và `ket_qua_byte` là băm và số byte của chính lần đọc đó.
- `vang`: không tìm thấy tệp (`FileNotFoundError`).
- `khong_hop_le`: không phải tệp thường (thư mục, symlink, FIFO). Trên nền không có `dir_fd`,
  trạng thái này còn áp dụng khi danh tính thư mục lượt thiếu hoặc đổi, gặp reparse point
  hoặc cặp `(st_dev, st_ino)` không khớp.
- `khong_doc_duoc`: tệp thường nhưng mở hoặc đọc bị lỗi.

Launcher đọc tệp một lần trên một luồng sau `_cho_cay_chet_truoc_bam`, cùng mốc với
việc băm `stdout.log` và `stderr.log`. Phép đợi cây tiến trình kết thúc có hạn.
Khi hết hạn, bị ngắt hoặc nền không dò được, launcher vẫn đọc tệp và ghi
`log_bam_cay_da_chet` là `false`. Trạng thái tệp không làm thay đổi `ma_thoat` của lượt.

Ví dụ truyền cặp tệp cho cổng merge (thay `...` bằng các đối số còn lại và dùng đường dẫn thực).

```
python .claude/dev/packet_loop.py kiem-merge ... --offline-run-json <thư mục lượt>/run.json --offline-ket-qua <thư mục lượt>/ket-qua.json
```

`--offline-run-json` phải đi cùng `--offline-stdout`, `--offline-ket-qua` hoặc cả hai.
Nếu dùng cả hai thì cả hai phải đạt. Với `--offline-ket-qua`, cổng yêu cầu
`ket_qua_trang_thai` là `co`, `ket_qua_sha256` khớp băm tệp và bản ghi `verdict_lop.v1`
trong tệp hợp lệ nội tại. `packet_id` phải khớp lease, `doi_tuong` là head và
`ket_luan` là `approve`. Các finding P3 còn mở trong tệp được chuyển sang K5.

### Neo theo *kho*, không theo đường dẫn

`--workspace` không bắt buộc: thứ tự là `--workspace` → `$TL_WORKSPACE` → thư mục
hiện tại, rồi luôn hỏi `git rev-parse --show-toplevel`. Đường dẫn tuyệt đối là
thứ **duy nhất không mang được sang máy khác** — phiên remote clone kho vào một
đường dẫn không ai biết trước.

Danh tính kho lấy từ `--expected-repo` (chuẩn hoá qua bốn dạng URL, cắt phần đăng
nhập nên token không lọt ra) và `--expected-root-commit` (vân tay bền nhất: không
đổi khi kho bị đổi tên, chuyển chủ, fork; đọc được không cần mạng).

Nêu **host** (từ 3 đoạn trở lên) thì chốt đòi **bằng nhau tuyệt đối** — kể cả đường
dẫn lồng sâu như `gitlab.com/nhom/nhom-con/kho` (GitLab subgroup) hay GHE nhiều tầng.
Chỉ nêu `owner/repo` thì nó so hai đoạn cuối — nghĩa là bạn chấp nhận không phân biệt
host. Muốn chặt thì nêu host, hoặc dùng commit gốc.

Remote là **đường dẫn địa phương** (`/srv/kho.git`, `D:\ho-so\kho`, UNC) không đọc ra
danh tính nên bị loại khỏi danh sách: kho chỉ có remote kiểu đó sẽ **bị chặn**
(`thuc te (khong co remote)`), không bao giờ khớp nhầm.

## Mã thoát

| mã | nghĩa |
|---|---|
| 0 | qua hết |
| 2 | tham số sai |
| 3 | không phải repo git / git không chạy được |
| 4 · 5 · 6 | HEAD lệch · ref lệch · worktree bẩn |
| 7 · 8 | prompt (thiếu/rỗng/sha lệch) · hạn chót đã qua |
| 10 | không xác định được danh tính tiến trình → **từ chối giết** |
| 11 | kho không đúng |
| 12 | thiếu công cụ bắt buộc (bảng theo nền ở mục "Trước tiên: đủ công cụ chưa"), hoặc `rg`/`git` `BI_CHE` (tên trần hỏng, bản khác chạy được) |
| 18 | chưa chứng minh được là đã gỡ sạch trust tạm (`run`, `don-trust-tam`) |
| 124 | quá hạn **và đã giết được** |
| 125 | quá hạn **nhưng KHÔNG giết được** — cần người can thiệp (`stop` cũng dùng mã này khi giết chưa trọn vẹn) |
| 130 | bị ngắt (Ctrl-C) — đã giết con |
| 141 | đầu ra bị cắt ống ở chỗ không giữ được kết luận (128+SIGPIPE) |
| 1 | mã thoát của con nằm ngoài 0..255; số THẬT ở `ma_thoat_that` trong sổ |

> **Bảng trên KHÔNG dứt khoát với `run`.** Mã thoát của *tiến trình con* được trả
> nguyên vẹn nên nó đè lên mọi mã ở đây: `rc=124` không phân biệt được "launcher
> cưỡng chế hạn chót" với "con tự thoát 124" (con chạy `timeout(1)`, hoặc con là một
> launcher khác). Phía gọi tự động phải đọc `trang_thai` trong `run.json`
> (`xong` · `qua_han` · `bi_ngat` · `da_dung` · `hong` · `ghi_workspace` · `khong_do_duoc_workspace` ·
> `trust_tam_chua_go` · `mo_coi`), đừng suy từ mã trần.
> `mo_coi` là lượt mà launcher đã chết trước khi chốt sổ: `stop` ghi nhãn này thay cho `da_dung` khi chứng minh được điều đó.
> Với lượt `dang_chay`, `status` in thêm `launcher_song`: `true` là launcher còn sống, `false` là đã chết, `null` là không đo được
> (sổ cũ, sổ từ máy khác, hoặc nền không phải Linux). `null` không có nghĩa là đã chết.
> `check`/`status`/`stop`/`doctor` không có con nên với chúng bảng trên là dứt khoát.

Tách 124/125 là có lý do: bản trước trả 124 trong khi tiến trình mẹ lẫn cháu vẫn
sống, nên phía gọi tưởng đã dọn xong.

## Ba đường vào, cùng một lệnh

- **Máy cá nhân** — `cd` vào kho rồi chạy. Trên Windows gọi `python` (đừng cho rằng có `python3`).
- **Điện thoại / Claude Code web** — phiên remote clone kho vào container; hook
  `SessionStart` cài công cụ; lệnh giống hệt vì không có đường dẫn cứng nào.
- **CI** — đặt `TL_WORKSPACE`, còn lại giống hệt.

## Chạy bộ phản chứng

```bash
python .claude/dev/launcher_test.py             # 74 ca
python .claude/dev/launcher_test.py --dot-bien  # 31 đột biến, mỗi cái phải giết đúng ca chỉ định
```

Một số ca tự bỏ qua tuỳ nền và bộ test **nói rõ ca nào**: trên Windows là các ca
cần shim shell hoặc cây tiến trình POSIX; trên Linux chỉ còn `t62` vì
fixture của nó dựng cho `taskkill /T`. (Câu cũ ở đây — "POSIX `killpg` giết theo nhóm
nên không dựng được trạng thái mẹ-chết-cháu-sống" — là **SAI SỰ THẬT**: dựng được, và
`t63`/`t66`/`t67` là ba biến thể của nó.) Đột biến
nhắm vào một ca bị bỏ qua sẽ báo **KHONG DO DUOC** thay vì tính là hỏng — một cổng
không bao giờ xanh được thì người ta sẽ bỏ qua nó.

**Chưa chạy trên Windows thì đường Windows chưa được nghiệm thu** — đúng bài học
"script đa nền phải chạy THẬT trên nền đó".

## Đăng ký hook: đừng để chuỗi lệnh rơi vào PowerShell

Tài liệu chính thức (<https://code.claude.com/docs/en/hooks>):

> The `command` string is passed to a shell: `sh -c` on macOS and Linux, **Git Bash on
> Windows, or PowerShell when Git Bash isn't installed.**

Máy Windows **không có Git Bash** thì chuỗi `bash "$CLAUDE_PROJECT_DIR/..."` được giao
cho PowerShell, ở đó `bash` không tồn tại **và** `$CLAUDE_PROJECT_DIR` là biến
PowerShell chưa định nghĩa nên nở ra **rỗng** — hai lỗi độc lập, cùng hướng. Vì vậy
`.claude/settings.json` ghim `"shell": "bash"` và dùng dạng ngoặc `${CLAUDE_PROJECT_DIR}`.

Chặt hơn nữa thì dùng **exec form** (`args`), không qua shell nào cả — tài liệu khuyến
nghị đúng cho trường hợp có path placeholder: *"Prefer exec form for any hook that
references a path placeholder."* Kho này chưa dùng vì client cũ bỏ qua `args` sẽ chạy
`bash` trần và đọc stdin — mà `PreToolUse` hỏng thì **mọi lệnh Bash chết trước khi
chạy**, đúng bẫy tự khoá đã ghi trong `CLAUDE.md`.

Hook `SessionStart` **không chặn được phiên**: thoát khác 0 chỉ hiện một dòng lỗi,
*Claude không thấy stderr*. Nhưng **stdout của `SessionStart` được đưa vào ngữ cảnh**
— nên bảng `doctor` và dòng `THIEU CONG CU BAT BUOC` phải in ra **stdout**, đừng
"dọn" mấy dòng `echo` đó đi.

## Chế độ hỏi/duyệt của phiên agent — Claude Code, Codex, AG

Bệnh "phiên hỏi xác nhận liên miên, không duyệt thì đứng" đã chữa MỘT lần (commit
`7c51e84`: bỏ `git commit/push` khỏi ask) rồi **tái phát 20-08-2026**. Nguyên nhân
gốc đo được: bản vá cũ sửa `settings.json` COMMITTED, nhưng sau đó một khối ~51 rule
`ask` (mọi git/gh write op) mọc vào `settings.local.json` của checkout chính — tệp
**gitignored, per-checkout**, và **đè lên** allow của bản committed. Worktree mới thì
không có tệp local nên rơi về allowlist tối thiểu → hỏi lại từ đầu. Cộng bài học cũ:
trong don't-ask-mode, rule `ask` thoái hoá thành **DENY cứng** — phiên chết đứng.

Kiến trúc chống tái phát (một chỗ cho mỗi việc, đừng đảo lại):

| tầng | vai | luật |
|---|---|---|
| `settings.json` (committed) | ALLOW rộng cho việc thường ngày + `defaultMode: acceptEdits` | mọi worktree/checkout kế thừa; muốn thêm quyền lâu dài thì thêm VÀO ĐÂY và đi qua PR |
| `pretooluse_guard.py` (hook) | ASK theo HÌNH DẠNG lệnh, quét CẢ CHUỖI | chốt thật nằm đây (force-push, `gh pr merge`, `gh api` mutate, `--dangerously-*`, `--apply`…) — regex không dính bẫy prefix-pattern (`git push origin --force` thoát rule `git push --force:*` nhưng không thoát regex) |
| `deny` trong settings | thứ KHÔNG BAO GIỜ tự chạy | secrets, `rm -rf` |
| `settings.local.json` | **cache máy, KHÔNG phải nơi đặt chốt** | thấy khối `ask` mọc trong này là bệnh đang tái phát — xoá và thăng rule cần thiết vào bản committed |

Nói thẳng giới hạn: RISKY của hook là danh sách HÌNH DẠNG để hỏi lại người giữ,
**không phải hàng rào an ninh** chống kẻ gian ("danh sách cấm không bao giờ đủ") —
phiên agent là người nhà, mục tiêu là chặn tay trót, không phải chặn tấn công.

**Codex.** KHÔNG ghi `~/.codex/config.toml` của người dùng (kiến trúc chốt sau bảy
finding — xem mục Các chốt). Chế độ duyệt truyền BẰNG CỜ theo từng lượt:

```bash
codex exec -s workspace-write --skip-git-repo-check ... - < PROMPT.md   # exec KHONG hoi — khong can -a
codex -a on-failure -s workspace-write                                   # phien tuong tac: chi hoi khi lenh HONG
```

Đừng dùng `--dangerously-bypass-approvals-and-sandbox` (đã ghi ở mục Các chốt);
`-a` chỉ tồn tại ở lệnh top-level, truyền vào `exec` là chết parse.

**Claude Code headless (`claude -p`).** Đừng `--dangerously-skip-permissions` (hook
sẽ hỏi, classifier của harness cũng chặn — đo 20-08). Cấp allowlist HẸP theo lượt:

```bash
claude -p --model claude-fable-5 --effort max \
  --allowedTools "Read" "Glob" "Grep" "Edit" "Write" "Bash(python:*)" ... < PROMPT.md
```

Lưu ý: phiên headless chạy Ở NGOÀI kho (sandbox review) không thừa kế
`settings.json` của kho — allowlist per-run là đường duy nhất. Và **đừng kèm
`--bare`**: nó bỏ qua cả cấu hình xác thực, phiên chết `Not logged in` (đo 20-08).

#### `Bash(x:*)` KHỚP TIỀN TỐ CHUỖI LỆNH — nên nó chặn OAN gần hết phép đo thật (đo 24-08-2026)

Câu "cấp allowlist HẸP theo lượt" ở trên **đúng về ý định và sai về hậu quả**, và nó đã làm hỏng
**ba lượt cross-review liên tiếp** trong một phiên. Luật `Bash(git:*)` không khớp *"lệnh nào có
chạy `git`"*; nó khớp *"chuỗi lệnh BẮT ĐẦU bằng `git`"*, nên mọi thứ có **ống, `;`, `>`, `$( )`,
heredoc, hay gán biến đứng trước** đều **không khớp gì cả**. Đo được trong một lượt mà allowlist
đã có đủ `Bash(git:*)` `Bash(python3:*)` `Bash(cd:*)` `Bash(echo:*)`:

```text
git ls-remote --heads origin 2>/dev/null | sed 's#...#' | sort > /tmp/mc   TU CHOI
echo "may chu: $(git ls-remote --heads origin | wc -l)"                    TU CHOI
python3 - <<'PY' ... PY                                                    TU CHOI
M=8ba8acaa; echo ...; git merge-base --is-ancestor $M HEAD                 TU CHOI
cd "$(git rev-parse --show-toplevel)"; python3 - <<'PY' ...                TU CHOI
```

*(Lượt ấy còn một lệnh thứ sáu bị từ chối — `bash /tmp/refscan.sh` — nhưng nó **khác nguyên nhân**:
allowlist lượt đó không có `Bash(bash:*)`, tức bị chặn vì thiếu tên chương trình chứ không vì lệnh
ghép. Ghi tách vì gộp nó vào năm ca trên là **lời khai rộng hơn phép đo** — cross-review bắt đúng
chỗ này.)*

Chốt của Claude Code làm **đúng** — luật tiền tố không bao được phần còn lại của lệnh ghép nên nó
từ chối thay vì đoán. Cái sai ở phía ta: **allowlist theo tên chương trình phân biệt CÁCH VIẾT,
không phân biệt THẨM QUYỀN**, đúng hình dạng kho đã đếm nhiều lần — lần này nó cắn chính bộ đo của
mình. Và hậu quả không dừng ở "thiếu vài phép đo": mỗi lần bị từ chối, reviewer viết lại lệnh rồi
thử tiếp, vòng lặp ấy làm context phình. Ba lượt, **cùng prompt, cùng exact head**:

| allowlist | lượt hội thoại | bị từ chối | cache đọc | kết cục |
|---|---:|---:|---:|---|
| liệt kê theo tên lệnh | 78 | 5 | 10,8 M | `api_error` — mất trắng |
| nới thêm `cd`/`bash`/`sh` | 85 | 10 | 12,8 M | `api_error` — mất trắng |
| **`Bash` trần** | **45** | **1** | **3,7 M** | **`completed`, verdict đầy đủ** |

**Ba con số ấy KHÔNG tái lập được từ kho** — đọc từ `usage` và `permission_denials` trong
`stdout.log` của ba lượt, mà các tệp ấy nằm trong scratchpad của phiên, **không được git theo dõi**.
Bảng trên là *chứng cứ đã đo*, không phải *phép đo bạn chạy lại được*.

**Nhân quả thì CHƯA chứng minh:** ba lượt khác nhau ở **cả** allowlist **lẫn** thời điểm chạy, nên
không loại được yếu tố phía dịch vụ — đây là **tương quan có neo**. Nói chắc được chỉ là: allowlist
rộng cho ít lượt hơn, ít bị từ chối hơn, ít context hơn, và là cấu hình duy nhất trong ba cho ra
verdict. Giá trước khi tìm ra: ~$39 và ba lượt chạy.

**Nên làm.** Phiên **reviewer read-only** trong clone rời: cấp `Bash` **trần** cộng đúng những công
cụ MCP chỉ đọc mà lượt ấy cần:

```bash
claude -p --model opus --effort max --permission-mode acceptEdits \
  --allowedTools Read Glob Grep Bash \
      mcp__github__pull_request_read mcp__github__issue_read mcp__github__get_file_contents \
  --output-format json < PROMPT.md
```

Và **đừng gọi đó là siết an ninh** — nó chưa từng là. Giữ danh sách hẹp ở đây không mua được an
toàn, chỉ mua được một verdict mỏng hơn, hoặc không có verdict nào.

#### NĂM HẠNG bằng chứng — đọc mục dưới bằng từ vựng này, kẻo lại viết ra những câu chỏi nhau

**Phạm vi của từ vựng này:** nó áp cho các **control của mục này** — BA control TRONG BẢNG, đo ở vỏ phiên
điều phối, thành NĂM mệnh đề TRONG BẢNG (`--allowedTools` và cặp credential mỗi cái được đo ở
hai cấu hình); văn xuôi dưới bảng mang thêm BA mệnh đề nữa; phép đếm đầy đủ nằm ngay sau bảng năm hạng.
Mục mạng/sandbox codex và mục hai pha reviewer ĐÃ ĐƯỢC TÁCH sang **packet `MANG-SANDBOX-CODEX`,
Issue #334** — đó là NEO DUY NHẤT cho chỗ tách; mọi câu "packet kia" phía dưới đều trỏ về đây, và
đừng chép trạng thái động của nó vào tệp này. Cái ĐI theo lát cắt là SỐ ĐO đầy đủ, probe và bảng
hai pha. Cái Ở LẠI là ĐÚNG MỘT mệnh đề về mạng sandbox: nó nằm TRONG phạm vi từ vựng này, mang
nhãn, và được đếm Ở ĐÂY — nên điều kiện đo của nó cũng phải nằm ngay cạnh nó như mọi mệnh đề khác.
Chỗ khác trong tệp dùng chữ *ranh giới* / *cưỡng chế* theo nghĩa thường (phân công giữa
launcher và CLI ở đầu tệp; hạn chót của launcher; và *"ranh giới cắt"* là thuật ngữ Git của clone
nông) — những chỗ ấy **không** mang hạng, và nói ra ở đây để không ai đi gắn nhãn nhầm.

Vì sao cần từ vựng này: bản đầu của mục dưới tự mâu thuẫn trong sáu chục dòng — khai *"không
tầng nào bó được"*, rồi gọi một tầng là *"hàng rào thật, có sẵn"*, rồi dùng nó làm cột **cưỡng
chế**, rồi bảo *đừng dựa vào nó như một bảo đảm an ninh*. Cả bốn câu đều dựa trên phép đo có
thật; thứ trôi không phải số liệu mà là **HẠNG của bằng chứng**. NĂM hạng — và **đơn vị được xếp
hạng là một MỆNH ĐỀ KÈM ĐIỀU KIỆN ĐO**, không phải một control trần: cùng một control mang hạng
KHÁC NHAU ở hai cấu hình. Mục dưới có ví dụ: hàng `--allowedTools` tách làm hai vì luật hẹp và
`Bash` trần cho hai hạng khác nhau. Mọi mệnh đề sau đây mang đúng một nhãn:

| hạng | nghĩa | được gọi là |
|---|---|---|
| **cơ chế đã xác minh — chiều ĐÓNG** | biết nó chặn BẰNG GÌ, và đã đo được nó chặn | *ranh giới*, *hàng rào* |
| **cơ chế đã xác minh — chiều MỞ** | biết vì sao nó KHÔNG chặn, và đã đo | KHÔNG được gọi là ranh giới; nó giải thích một chỗ HỞ |
| **quan sát chưa rõ cơ chế** | lặp lại được, nhưng chưa ai đo CƠ CHẾ ⇒ chưa biết có bền không | *quan sát* — kèm phiên bản và điều kiện đo |
| **máy phát hiện** | không ngăn được gì; nó TỐ CÁO sau khi việc đã xảy ra | *máy phát hiện* |
| **chưa xếp được** | không rơi gọn vào bốn hàng trên | phải GỌI TÊN là chưa xếp được, không im lặng bỏ qua |

**Mục này dùng BA trên năm hạng — nhưng KHÔNG phải ba hạng mà bản trước tưởng.** Đơn vị đếm là
**lần GẮN NHÃN cho một mệnh đề**, không phải số lần xuất hiện của cụm chữ. TÁM mệnh đề mang nhãn:
năm hàng bảng, cộng mệnh đề cơ chế proxy ambient, mệnh đề bộ-ba-với-quyền-ghi, và mệnh đề mạng
sandbox ở đoạn khai chỗ tách. Đếm ra: `chiều ĐÓNG` ×1 · `chiều MỞ` ×5 · `chưa xếp được` ×2 ·
`máy phát hiện` ×0 · `quan sát chưa rõ cơ chế` ×0.
Mệnh đề thứ tám ấy TỪNG bị bỏ khỏi phép đếm vì "bằng chứng ở chỗ khác" — đó là mở đúng cái ngoại lệ
mà cam kết trên cấm. Nay nó mang nhãn VÀ có điều kiện đo ngay cạnh nó, lấy từ phép A/B đã có sẵn
trong chính tệp này; thứ ở packet kia chỉ là số đo ĐẦY ĐỦ, không phải chỗ dựa của nhãn.

Bản trước của chính đoạn này khai `chiều ĐÓNG` **bằng KHÔNG** rồi dựng cả một lập luận trên đó —
rằng ô rỗng ấy chứng minh "không control nào bó được". Cross-review bác: có mệnh đề THẬT SỰ đóng.
Ghi lại vì bài học đắt hơn con số: **quan hệ tổng còn đúng không chứng minh các số hạng còn đúng**.
Số hạng-được-dùng vẫn là ba trước và sau khi sửa, nên mọi phép kiểm đếm-theo-quan-hệ đều xanh
trong khi danh tính từng hạng đã đổi hết.

Điều đáng nói nay KHÁC hẳn, và mạnh hơn: **có thứ đóng thật — nhưng nó không đóng ĐÚNG THỨ đang
bàn.** Luật hẹp `Bash(x:*)` đóng HÌNH DẠNG lệnh: đo được, fail-closed, và **không chạm quyền ghi
vào kho**. Nên
luận điểm đúng của mục là *chưa đo được control nào bó được quyền ghi*, với lượng từ cố ý yếu vì
hai ô `chưa xếp được` là hai mệnh đề chưa chốt.

`máy phát hiện` rỗng cũng là kết luận, không phải sót: bộ ba từng bị gọi là máy phát hiện hoá ra
KHÔNG tố cáo sự kiện đang bàn. `quan sát chưa rõ cơ chế` rỗng vì lý do riêng của TỪNG mệnh đề chưa
chốt, không phải một lý do chung: hàng `workspace-write` không mang phiên bản lẫn số lần lặp, mà
hạng ấy đòi lặp lại được; mệnh đề bộ-ba-với-quyền-ghi thì chưa ai đo CƠ CHẾ. Thiếu điều kiện thì
chỗ của chúng là ô dư, không phải hạng gần nhất. Bảng giữ đủ năm hàng vì nó là **từ vựng dùng
chung**; đừng đọc số hàng thành số hạng đã dùng.

Luật đọc: **quan sát theo phiên bản KHÁC bất biến an ninh.** Chỉ được gọi một thứ là *ranh giới*
sau khi xác minh cơ chế **và đo được nó chặn**; trước đó nó là *quan sát*, và quan sát thì có hạn dùng.

Hàng cuối tồn tại vì cross-review bắt được: bản đầu của bảng này chỉ có ba hàng, tự xưng *"mọi câu
dưới đây mang đúng một nhãn"*, rồi **sai ngay ở ví dụ của chính nó** — cơ chế proxy chèn credential
là thứ đã xác minh theo chiều MỞ, không thoả định nghĩa "đo được fail-close" của hàng đầu.
**Một bảng phân loại tự xưng phủ hết mà không có ô dư thì không thể phủ hết**; ô dư là chỗ để cái
chưa xếp được LỘ RA thay vì bị nhét bừa vào hàng gần nhất.

#### Ba CONTROL thường bị coi là hàng rào, NĂM mệnh đề trong bảng — đo Ở VỎ PHIÊN ĐIỀU PHỐI: CHƯA đo được control nào bó được QUYỀN GHI VÀO KHO (24-08-2026)

Phạm vi của mục này là **vỏ phiên điều phối** (`claude`, `Bash` trần), và thứ bị đo là **quyền ghi
vào kho** — không phải "bó" nói chung. Phân biệt ấy quan trọng: HAI hàng `--allowedTools` dưới đây CÓ
chặn, nhưng nó chặn theo **hình dạng lệnh**, không theo **thẩm quyền**, nên nó chặn oan phép đo mà
không chặn được đường ghi. Hàng `codex` trong bảng là **phép đo đối chứng ở vỏ phiên**, và chỉ
có MỘT — bảng này chưa bao giờ có hai. Bản trước viết *"Hai hàng `codex`"*: sai từ đầu, không phải
sai do lát cắt. Sửa lần đầu còn tệ hơn, vì nó giải thích rằng hàng thứ hai "đã theo mục mạng sang
packet kia" — **bịa một nguyên nhân cho một con số sai**, đúng lỗi mà chính tệp này lên án. Đối
chiếu được: bảng có ĐÚNG một hàng `codex` ở `48cf331`, `f16b6bf`, `88bd4f2` và `6d0a183`.

Kết quả **bên trong sandbox codex khác hẳn**, và mục ấy — cùng mục hai pha reviewer — ĐÃ TÁCH sang
packet riêng. Lý do tách là một phép đếm, không phải cảm tính: bốn vòng cross-review liên tiếp đều
sinh finding về mục mạng/sandbox (tám finding), trong khi mọi tiêu chí khác của packet này đã đạt
từ vòng ba. Mệnh đề còn đứng mà không cần bảng số nào — và nó MANG NHÃN như mọi mệnh đề khác:
**socket và url của sandbox: `network_access=true` MỘT MÌNH đảo cả hai từ `POLICY_DENIED` sang
`LOT`** ⇒ **cơ chế đã xác minh — chiều MỞ**, phạm vi CHỈ hai kênh này; hạng MỞ không phải ranh
giới (định nghĩa ở trên) — nó giải thích VÌ SAO không chặn, không tuyên bố có chặn. `git` KHÔNG
vào phạm vi nhãn này.
ĐIỀU KIỆN ĐO nằm NGAY ĐÂY, không ở packet kia — mục `sandbox workspace-write` phía trên đo A/B
trên CÙNG một lệnh: mặc định `git ls-remote` lỗi kết nối; sau khi bật **HAI** cờ cùng lúc
(`network_access` và `writable_roots`) thì `lsremote_rc=0`. Điều kiện: codex CLI trong container
này, sandbox `workspace-write`, vỏ phiên điều phối; số phụ thuộc phiên bản và cấu hình.
Bằng chứng MỞ cho SOCKET/URL riêng, đo lại SAU KHI packet `MANG-SANDBOX-CODEX` (#334) land: bốn
tổ hợp (a)-(d) ở `docs/MANG_SANDBOX_CODEX.md` giữ `writable_roots` cố định và chỉ đảo
`network_access` — một mình cờ đó lật socket/url từ `POLICY_DENIED` sang `LOT`, không phải tổ hợp
hai cờ như phép đo `git ls-remote` ở trên; trỏ sang tệp đó, không chép bảng về đây. `git` ở trạng
thái đóng mang lớp `KHÔNG_ĐO_ĐƯỢC` trong CHÍNH tệp ấy — phiên đo chưa tách được sandbox chặn khỏi
việc không nối tới proxy loopback của chính phiên đo — nên với `git`, VÌ SAO không chặn vẫn chưa
biết; giữ `KHÔNG_ĐO_ĐƯỢC`, không gộp vào nhãn MỞ trên. Loopback không phải egress: cờ này gate
capability socket rộng hơn hai phép HTTPS ra ngoài, nên MỞ chỉ xác minh phạm vi cờ cấu hình đã đo,
không xác minh một ranh giới mạng nói chung. Số đo đầy đủ, probe và bảng hai pha nằm ở
`docs/MANG_SANDBOX_CODEX.md` (#334) — **đừng chép chúng về đây**.

Cross-review dựng remote bare tạm rồi push từ trong phiên "read-only": `rc=0`, ref được tạo, và
`--require-clean` **vẫn báo sạch**. Đo tiếp BA control ấy — năm hàng, vì `--allowedTools` vào bảng
hai lần (luật hẹp / `Bash` trần) và credential cũng hai lần (xoá khỏi env / token rác), đúng theo
luật đơn vị ở trên: đếm CONTROL thì gom theo cơ chế, đếm MỆNH ĐỀ thì tách theo điều kiện đo.

| tầng | phép đo | kết quả |
|---|---|---|
| `--allowedTools`, luật hẹp `Bash(x:*)` | gặp lệnh ghép | không khớp gì ⇒ **cơ chế đã xác minh — chiều ĐÓNG**, nhưng CHỈ đóng HÌNH DẠNG lệnh ghép (cơ chế khớp tiền tố, năm lệnh `TỪ CHỐI` đo ở mục trên); nó KHÔNG bó quyền ghi |
| `--allowedTools`, `Bash` trần | cùng lệnh ghép | khớp mọi thứ ⇒ **cơ chế đã xác minh — chiều MỞ** |
| `codex -s workspace-write` | ghi tệp **ngoài** cây | **`rc=0`** — tệp ngoài cây bị ghi đè thật ⇒ **CHƯA XẾP ĐƯỢC**: đo được nó KHÔNG chặn, nhưng chưa ai đo CƠ CHẾ vì sao — `docs/MANG_SANDBOX_CODEX.md` (#334) chỉ đo mạng/socket/proxy, không đo đối tượng ghi-ngoài-cây này |
| xoá `GITHUB_PAT` `GH_TOKEN` `GITHUB_TOKEN` `GIT_CONFIG_*` khỏi env | `git push --dry-run` lên GitHub | **`rc=0`** — vẫn đẩy được ⇒ **cơ chế đã xác minh — chiều MỞ** |
| nhét **token RÁC** vào URL đẩy | cùng lệnh | **`rc=0`** ⇒ **cơ chế đã xác minh — chiều MỞ** |

HAI dòng cuối cùng một cơ chế, và dòng chót là dòng quyết định: **proxy egress bỏ qua credential client gửi và tự chèn credential
của nó** — nên "cấp token đọc riêng cho reviewer" cũng vô dụng, credential là **ambient ở mức
container**. Đây là **cơ chế đã xác minh — chiều MỞ**: ta biết vì sao nó không chặn.
Bản đầu còn viết *"ranh giới thật là clone rời + `--require-clean` + kiểm cây sạch"*. Câu ấy SAI
về hạng, nhưng bản sửa đầu tiên cũng sai: nó gọi cả ba là **máy phát hiện**, trong khi phản chứng
nằm ngay trên — push ĐÃ tạo ref mà `--require-clean` **vẫn báo sạch**, tức nó KHÔNG tố cáo. Đúng
cách là hỏi **hạng cho ĐỐI TƯỢNG NÀO**. Với đối tượng của mục này — **quyền ghi/push vào kho** —
bộ ba ấy là **CHƯA XẾP ĐƯỢC**: đo được nó không tố cáo, nhưng chưa ai đo vì sao, nên cũng không
gọi được là chiều MỞ.

Còn `--require-clean` với một đối tượng KHÁC — việc chạy một lượt trên cây bẩn — thì **hạng của
nó không được xếp ở đây**, kể cả khi có vẻ hiển nhiên. Mục này chỉ đo **quyền ghi vào kho**, nên
mọi kết luận về đối tượng khác phải nằm ở mục nói về vòng đời lượt chạy, mang phép đo riêng của
nó. Câu này cố ý KHÔNG khẳng định control ấy bó hay không bó: khẳng định ở đây là lại thêm một
mệnh đề vào một phạm vi đã tuyên bố không chứa nó — đúng lỗi cả mục sinh ra để chữa.

Với phiên **executor có quyền ghi**, danh sách hẹp vẫn hợp lý: ở đó ta muốn giới hạn *hình dạng
việc*, và executor có `settings.json` của kho làm nền.

#### Bản in cuối cùng của phiên headless LÀ sản phẩm — không có lượt sau

Cùng đợt đo, một lượt review khác thoát `rc=0`, `subtype: success`, `stop_reason: end_turn`, cây
làm việc sạch — **188 lượt hội thoại, 105 911 token đầu ra, 31 phút** — rồi in đúng một câu:
*"I'll pick this up when the probe lands."* Không có probe nào; `claude -p` không có cơ chế chạy
nền. Toàn bộ công việc mất sạch.

Hỏng kiểu này **trông y hệt thành công** ở mọi tín hiệu ta quen nhìn (`rc`, `is_error`, `subtype`,
cây sạch); chỉ đọc **nội dung** bản in mới thấy rỗng. `rc=0` của một lượt agent **không phải bằng
chứng có sản phẩm** — phải đo chính sản phẩm. Chốt rẻ, đã dùng lại và hiệu nghiệm: nói thẳng trong prompt rằng bản in cuối LÀ sản phẩm bàn giao,
không có lượt sau; còn ~20% ngân sách thì **dừng đo và viết kết luận** với những gì đã có; ô nào
chưa xong thì ghi `KHÔNG_ĐO_ĐƯỢC` kèm lý do — **đó là câu trả lời hợp lệ, im lặng thì không**; và
lệnh nào bị từ chối quyền thì ghi vào mục *"chỗ không đo được"* rồi **đi tiếp**, đừng bỏ cả hướng đo.

**Antigravity (AG).** Chế độ duyệt của AG nằm trong CÀI ĐẶT APP (Agent auto-run),
kho không cấu hình hộ được. Khuyến nghị khi mở phiên AG cho packet của kho: bật
auto-run cho lệnh ĐỌC + chạy test; giữ hỏi cho terminal ghi ngoài worktree, mọi thao
tác đẩy/xoá ref, và browse ngoài workspace. Các chốt HÌNH DẠNG ở trên không chạy
trong AG — bù bằng chốt phía kho vẫn còn nguyên: `ops-don-ref` đòi gõ `XOA`/`TAO`,
cổng đăng lease theo danh sách cho phép, và `packet_loop` guard. Con trỏ từ
`AGENTS.md` sang mục này sẽ bổ sung ở packet sau (AGENTS.md nằm trong
RELEASE_MANIFEST — sửa nó kéo theo tái sinh manifest, tránh va write set đang mở).

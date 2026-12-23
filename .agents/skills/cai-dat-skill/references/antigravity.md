# Cài đặt và đồng bộ Skill trên Antigravity (Local, Remote Agent & GitHub)

Tài liệu này quy định chi tiết quy trình cài, cập nhật, lưu kho GitHub (như `ducthangho/tra-luat`) và lấy skill xuống cho **Google Antigravity** ở cả hai môi trường **Local** và **Remote Agent**.

---

## 1. Phân biệt Antigravity Local và Antigravity Remote Agent

| Tiêu chí | Antigravity Local (App / IDE / CLI `agy`) | Antigravity Remote Agent (`antigravity.google.com` / `New Project → Remote`) |
|---|---|---|
| Nơi chạy | Trên máy cá nhân hoặc máy Windows kết nối qua Remote Desktop Commander | Trên đám mây cô lập do Google quản lý (tiếp tục chạy kể cả khi tắt máy cá nhân) |
| Đọc ổ đĩa máy cá nhân | Có (`~/.gemini/config/skills`, `~/.agents/skills`, `<workspace>/.agents/skills`) | **Không** đọc được `~/.gemini/` hay `~/.agents/` trên máy cá nhân |
| Cách nạp skill bền vững | Chép vào thư mục Global hoặc `.agents/skills` của workspace | **1.** Qua kho GitHub gắn vào Remote Project (`.agents/skills/<name>`)<br>**2.** Tải thư mục lên **Customizations → Skills** (Personal Skills theo tài khoản)<br>**3.** Đặt vào gốc Cloud Workspace bền vững của từng Remote Project |

Thứ tự ưu tiên nạp trên Antigravity (từ cao xuống thấp, bản ưu tiên cao hơn sẽ đè bản trùng tên):
1. **Workspace Project:** `<workspace>/.agents/skills/<name>/` (tương thích ngược `.agent/skills/`, `_agents/skills/`, `_agent/skills/`).
2. **Khai báo JSON trong dự án:** `skills.json` hoặc `plugins.json`.
3. **Global trên máy:** `~/.gemini/config/skills/<name>/` (chỉ Antigravity) và `~/.agents/skills/<name>/` (chung Antigravity + Codex).
4. **Built-in:** các skill tích hợp sẵn của Antigravity.

---

## 2. Cài đặt lên Antigravity Local

Luôn chạy xem trước (không có `--apply`), kiểm tra thông báo bản trùng, rồi mới thêm `--apply`:

~~~powershell
$inst = 'C:\Users\admin\.agents\skills\cai-dat-skill\scripts\install.py'

# 1) Chỉ cài cho Antigravity trên máy hiện tại (~/.gemini/config/skills/<name>)
python $inst .\goi-skill-hoac.zip --antigravity-local
python $inst .\goi-skill-hoac.zip --antigravity-local --apply

# 2) Cài dùng chung cho cả Antigravity Local và Codex (~/.agents/skills/<name>)
python $inst .\goi-skill-hoac.zip --shared-agents-local --apply

# 3) Cập nhật skill đã tồn tại (bắt buộc sao lưu ra ngoài thư mục skills)
python $inst .\cai-dat-skill --shared-agents-local --update --backup-dir C:\Users\admin\skill-backups --apply
~~~

- Nếu cài lên máy từ xa (ví dụ `ASUS-LAPTOP` hoặc `DESKTOP-T9R33P2`), gọi `list_devices` qua Remote Desktop Commander, đối chiếu đúng `deviceId` và chạy `scripts/install.py` trên đúng máy đó.
- Kiểm tra sau khi cài: trong Antigravity App mở **Customizations → Skills** (hoặc **Plugins → Installed → Skills & Rules**; trong dự án có thể xem tại **Project Settings** khi bật giao diện *Software Engineering*), rồi mở cuộc trò chuyện mới chạy câu `self-test` ngoại tuyến của skill.

---

## 3. Lưu trữ trên kho GitHub (`ducthangho/tra-luat` hoặc kho skill riêng) để dùng cho Remote Agent & lấy xuống dễ dàng

Đưa các skill vào `.agents/skills/<skill-name>/` trên kho GitHub mang lại **hai lợi ích cùng lúc**:
1. **Chạy ngay trên Antigravity Remote Agent & Codex Cloud:** Khi tạo/mở **Remote Project** (`New Project → Remote`) và đính kèm repo GitHub đó, môi trường cloud tự clone repo và nạp tự động mọi skill trong `.agents/skills/` ở mọi phiên mà không phải tải lại khi khởi động.
2. **Làm kho lưu trữ trung tâm để kéo xuống bất kỳ máy nào về sau:** Chỉ cần 1 lệnh `install.py` với nguồn `github:<owner>/<repo>/<skill>` là lấy được đúng skill đó xuống cài vào máy mới hoặc đóng gói ra `.zip` cho ChatGPT.

### 3.1. Quy tắc tương thích đặc thù với kho `ducthangho/tra-luat`

Kho `tra-luat` đã đưa `.agents` vào `_RELEASE_EXCLUDE_DIRS` (ca kiểm `r357_agents_ngoai_goi`), nên các skill đặt trong `.agents/skills/<name>/` **không làm thay đổi `RELEASE_MANIFEST.json`** và không tốn trần 200 tệp của gói phát hành `tra-luat`. Tuy nhiên khi lưu vào `tra-luat` bắt buộc tuân thủ 4 chốt chặn sau:

1. **Văn bản thuần + chuẩn xuống dòng LF (`eol=lf`):** `.githooks/pre-commit` và `.githooks/eol_policy.py` (ADR-0018) chặn tuyệt đối tệp `.zip`, `.enc`, `.env`, `credentials*.json` và kiểm tra LF trong Git index. Luôn dùng cờ `--store-repo` của `scripts/install.py` để tự động loại bỏ tệp rác (`__pycache__`, `.pyc`), từ chối tệp nén nhị phân và chuẩn hóa toàn bộ `.md`, `.py`, `.ps1`, `.json`, `.yaml` sang **LF (`\n`)**.
2. **Kiểm soát dữ liệu riêng tư (`devices.json`, secret):**
   - `install.py` chặn cứng mọi tệp có dấu hiệu chứa khóa/token/secret (`PRIVATE KEY`, `ghp_`, `github_pat_`, `sk-`, `AIza`, `tl_...`).
   - Với gói chứa định danh thiết bị riêng của chủ máy (như `references/devices.json` của `dieu-khien-may-tinh`), `install.py` sẽ từ chối ghi vào cây Git trừ khi kho GitHub đã được xác minh là **Private** (`gh repo view --json isPrivate` trả `true`) và người dùng chủ động truyền `--allow-private-ids`. Nếu muốn chia sẻ cấu trúc skill sang kho chung, hãy thay `devices.json` bằng `devices.example.json` không chứa UUID thật.
3. **Tuân thủ giao thức nhánh/Packet của `tra-luat` (`AGENTS.md`):** Nhánh `master` của `tra-luat` có cổng `pre-push` toàn phần và quy tắc Packet/worktree. Không tự ý commit hay push thẳng lên `master` khi chưa có nhánh/Packet hoặc chỉ thị rõ ràng của chủ kho:
   - Có thể đặt trên nhánh riêng (ví dụ `skills/personal-catalog` hoặc nhánh worktree được chủ kho chỉ định) để lưu trữ/kéo xuống bằng `--ref <tên-nhánh>`, hoặc đưa lên nhánh chính theo đúng quy trình land của kho khi muốn mọi Remote Project gắn nhánh mặc định đều nạp tự động.

### 3.2. Lệnh lưu skill vào kho GitHub (`--store-repo`)

~~~powershell
$inst = 'C:\Users\admin\.agents\skills\cai-dat-skill\scripts\install.py'
$repo = 'D:\Quốc hội\tra-luat'   # hoặc bản clone/worktree được chủ kho chỉ định

# Xem trước (dry-run) trước khi ghi vào <repo>\.agents\skills\cai-dat-skill
python $inst C:\Users\admin\.agents\skills\cai-dat-skill --store-repo $repo

# Ghi thật dạng LF-clean vào <repo>\.agents\skills\cai-dat-skill
python $inst C:\Users\admin\.agents\skills\cai-dat-skill --store-repo $repo --apply

# Với skill có devices.json (CHỈ khi đã xác nhận repo là Private):
python $inst C:\Users\admin\.agents\skills\dieu-khien-may-tinh --store-repo $repo --allow-private-ids --apply
~~~

Sau khi `--store-repo` hoàn tất, kiểm tra `git status` và `.githooks/eol_policy.py --staged` trước khi chủ kho xác nhận commit/push lên nhánh đích.

### 3.3. Lệnh liệt kê và lấy skill từ kho GitHub xuống bất kỳ máy nào về sau

Không cần clone toàn bộ lịch sử kho lớn: `install.py` dùng `git sparse-checkout` trong thư mục tạm để chỉ tải đúng thư mục `.agents/skills/<name>`, kiểm định toàn vẹn rồi cài hoặc xuất `.zip`:

~~~powershell
$inst = '.\scripts\install.py'

# 1) Xem danh sách toàn bộ skill đang lưu trên kho GitHub (nhánh mặc định master hoặc --ref <nhánh>)
python $inst --list-repo github:ducthangho/tra-luat --ref master

# 2) Kéo 1 skill từ GitHub về cài thẳng vào Antigravity Local (~/.gemini/config/skills)
python $inst github:ducthangho/tra-luat/cai-dat-skill --ref master --antigravity-local --apply

# 3) Kéo 1 skill từ GitHub về cài dùng chung cho Antigravity + Codex (~/.agents/skills)
python $inst github:ducthangho/tra-luat/cai-dat-skill --ref master --shared-agents-local --apply

# 4) Kéo 1 skill từ GitHub về và đóng gói thành tệp .zip chuẩn để tải lên ChatGPT
python $inst github:ducthangho/tra-luat/cai-dat-skill --ref master --pack-zip .\cai-dat-skill.zip --apply

# 5) Cập nhật bản local từ bản mới hơn trên GitHub (tự động sao lưu bản cũ)
python $inst github:ducthangho/tra-luat/cai-dat-skill --ref master --shared-agents-local --update --backup-dir .\backups --apply
~~~

*(Nếu máy đã có sẵn bản clone `D:\Quốc hội\tra-luat`, có thể truyền trực tiếp đường dẫn thư mục `D:\Quốc hội\tra-luat\.agents\skills\cai-dat-skill` thay cho `github:...`.)*

---

## 4. Cài Personal Skills trực tiếp lên Antigravity Web cho mọi phiên Remote Agent

Khi muốn một skill cá nhân tự động xuất hiện trong **mọi cuộc trò chuyện Remote Agent** của tài khoản (kể cả các Remote Project không gắn repo `tra-luat`), tải thư mục skill lên giao diện **Personal Skills** của Antigravity:

1. **Kiểm tra giới hạn bắt buộc của Antigravity Cloud (`≤ 2 MiB`, `≤ 100 tệp`, có `SKILL.md`) và lấy mã băm cây thư mục (`tree_sha256`):**
   ~~~powershell
   python .\scripts\install.py C:\Users\admin\.agents\skills\cai-dat-skill --profile antigravity-remote --hash
   ~~~
   Kết quả phải báo `"antigravity_remote_ready": true`.
2. **Tải lên trên trình duyệt (`https://antigravity.google.com`):**
   - Mở `https://antigravity.google.com` → vào **Customizations → Skills** (hoặc **Plugins → Skills**).
   - Nhấn nút **`+` (Add Skill)** và chọn đúng thư mục skill (ví dụ `cai-dat-skill/`).
   - Nếu điều khiển qua Chrome trên Windows đã đăng nhập sẵn, có thể dùng `scripts/windows-uia.ps1 -Site Antigravity` (với `-FolderPath` và `-Sha256 <tree_sha256>`) hoặc `scripts/browser.py antigravity --dir <thư-mục> --sha256 <tree_sha256> --apply` theo [references/windows-uia.md](windows-uia.md) và [references/web.md](web.md). Dừng ngay (`HANDOFF`) nếu trình duyệt yêu cầu đăng nhập Google hoặc xác minh 2 bước.
3. **Xác nhận:** Kiểm tra tên skill hiển thị trong danh sách **Skills** của tài khoản, sau đó mở một phiên Remote Agent mới và gọi câu `self-test` ngoại tuyến của skill.

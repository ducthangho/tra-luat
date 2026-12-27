#Requires -Version 7.1
# ĐÒI pwsh 7.1+, KHÔNG phải Windows PowerShell 5.1 — và đây là phép đo, không phải sở thích:
#   · Tệp này UTF-8 KHÔNG BOM, LF — theo nhóm `scripts/*.ps1` + `tl-setup.ps1` (7 tệp không BOM trên master 8b59185).
#     Kho KHÔNG có một quy ước duy nhất: 5/12 tệp `.ps1` có sẵn (`docs/runbooks/**`) CÓ BOM (đo `git ls-tree` + 3 byte
#     đầu, master 8b59185; nền gốc d553efa: 5/10). PowerShell 5.1 đọc tệp không BOM theo ANSI ⇒ tiếng Việt thành rác.
#   · `$tt.Kill($true)` (giết cả cây tiến trình, dùng cho hạn giờ) chỉ có từ .NET Core 3.0.
#   · `$tt.WaitForExitAsync()` (xả stdout/stderr CÓ HẠN sau khi cổng thoát) chỉ có từ .NET 5 = pwsh 7.1.
#   · `ci.yml` đã gọi `pwsh -NoProfile -File scripts/don-nhanh_test.ps1`, nên pwsh 7 vốn là
#     giả định sẵn có của kho chứ không phải đòi hỏi mới.
<#
.SYNOPSIS
    Chạy các cổng của kho `tra-luat` trên máy Windows — KHÔNG chạm CI.

.DESCRIPTION
    Script này gương lại LỆNH của các bước cổng trong các job `gate*` của `.github/workflows/ci.yml`
    (tên job là cách CI chia máy và trôi theo master: nền gốc d553efa có `gate`, `gate-registry`,
    `gate-packet-loop`; master fc852ff tách thêm `gate-ops`, `gate-cong-cu` (8 mảnh) và `gate-cong-cu-gop` (gom mảnh —
    script chạy `ops/cong_cu_test.py` TRỌN một lượt thay cho mảnh + gom); master f7b76c3 thêm `gate-nhanh-manh` (8 mảnh)
    và `gate-nhanh-gop` — mức `day-du` chạy `ops/nhanh_don_duoc_test.py` TRỌN thay cho mảnh + gom; master 26090fd tách
    `gate-packet-loop` thành `gate-packet-loop-manh` (16 mảnh) + job gom `gate-packet-loop` — script vẫn chạy
    `.claude/dev/packet_loop_test.py` TRỌN thay cho mảnh + gom), nhưng chạy TẠI MÁY. `env:` của bước do script
    làm chủ: khoá chế độ rò từ phiên gọi bị xoá, cùng `PYTHON*` lạ, biến git trỏ kho/cây/index khác, `BASH_ENV` và hàm bash
    export `BASH_FUNC_*` (job CI không có biến nào trong số đó), `test registry` mang env như lượt `pull_request` khi đo
    được diff. Nó KHÔNG gọi
    `workflow_dispatch`, KHÔNG re-run, KHÔNG đẩy gì lên remote, KHÔNG gọi GitHub API.
    Viết ra để tôn chỉ thị `manual_ci_budget: 0` mà vẫn đo được trên nền Windows.

    BA NẾP ĐẶT TRƯỚC KHI ĐO để máy chạy giống CI. Cột phải nói điều gì ĐO ĐƯỢC khi thiếu — chỉ
    `core.abbrev` làm cổng ĐỎ vì máy; hai nếp EOL là hàng rào thứ hai, UTF-8 chỉ làm hỏng nhật ký:

      core.autocrlf=false, core.eol=lf   Gương `ci.yml`. `RELEASE_MANIFEST.json` băm theo LF,
                                         nhưng thứ ép LF lúc checkout là `.gitattributes`
                                         (`* text=auto eol=lf`, ADR-0018) — đo: clone với
                                         autocrlf=true ⇒ 0 tệp CRLF ngoài 3 tệp `*.cmd`,
                                         `release-verify --strict` ok. Hai nếp này là hàng
                                         rào THỨ HAI (tệp bị công cụ ghi lại CRLF vẫn đỏ).
      core.abbrev=7                      Ngưỡng L2 của `doc-claims-check` lấy độ dài SHA
                                         viết tắt từ git. Kho đủ lịch sử tự nới lên 8, mà
                                         8 đúng bằng độ dài tiền tố UUID notebook
                                         (`743ed200`, `45739ff7`…) ⇒ tiền tố bị hô
                                         `SHA_NOT_A_COMMIT`. ĐÃ ĐO trên f2392df: abbrev 8 →
                                         rc=2, 5 cờ L2; abbrev 7 → rc=0, cùng một cây.
                                         (Số 18 trong `ci.yml` r226 là số LỊCH SỬ.)
      UTF-8 ở console                    Nhật ký từng ca in tiếng Việt. Code page 437/1252
                                         làm output thành rác và che mất tên ca đỏ.

.PARAMETER Goc
    Thư mục gốc kho. Mặc định: suy từ vị trí script, rồi tới thư mục hiện hành.

.PARAMETER Muc
    `nhanh`  — bộ cổng cốt lõi (mặc định), đủ để biết một bản vá có làm vỡ gì không.
    `day-du` — gương các bước cổng của các job `gate*` của CI. Bước KHÔNG gương được thì script in `KHÔNG CHẠY` ở
               cuối mức này — năm dòng: cgroup và `ci-duong-nhanh selftest` (chỉ có trên Linux; bước sau có từ master
               7e5958e), EOL base (đòi event `pull_request`), `tl selftest` có bằng chứng exact-identity, `release-verify`
               lane WORKER — cộng hai bước `ci.yml` bỏ trên Windows, `update-linux selftest` ngoài Linux (ci.yml gác
               `RUNNER_OS = Linux` trong thân bước lease-publish), và ba dòng `THAY BẰNG`: mảnh + gom của `cong_cu_test`
               (master từ fc852ff), gom `nhanh_don_duoc` (master từ f7b76c3) và mảnh + gom của packet-loop (master từ
               26090fd) — mức này chạy `ops/cong_cu_test.py` và `ops/nhanh_don_duoc_test.py` TRỌN thay cho mảnh; packet-loop
               chạy TRỌN ở CẢ HAI mức. Bước chỉ chạy ở chế độ `duong_nhanh` (PR chỉ đổi hồ sơ) thì không
               gương: script luôn chạy ĐỦ như lượt push/`workflow_dispatch`. t32 đòi mọi bước `gate*` còn lại có LỆNH
               trong script — mỗi (đích, MỌI đối số sau nó) của `ci.yml` BẰNG đuôi của một mảng/lệnh trong script, kể cả ghim
               phiên bản (`pkg==x.y.z`, `AL_VER`) — hoặc có TÊN ĐÚNG trong một dòng `KHÔNG CHẠY`/`THAY BẰNG`; bước không có đích
               `.py/.sh/.ps1` nào và bước `uses:` lạ phải nằm trong danh sách nếp/cài đặt của t32.

.PARAMETER CaiCongCu
    Cài PyYAML/jsonschema/ruff bản GHIM, rồi `actionlint` (vào `dist/actionlint` của bản clone), `shellcheck`, `rg`
    bằng chính installer của kho. Không có cờ này thì script chỉ ĐO xem công cụ có chưa và báo thiếu.

.PARAMETER ChiTiet
    In toàn bộ output của mọi cổng. Mặc định chỉ in output của cổng ĐỎ.

.PARAMETER HanGiay
    Hạn giờ cho MỘT cổng, tính bằng giây. Mặc định HIỆN HÀNH 14400 = 240 phút (wp1325 r3, owner r50): job
    `gate-packet-loop` (từ master 26090fd là job mảnh `gate-packet-loop-manh`; job gom `gate-packet-loop` còn 10 phút) của `ci.yml` đặt `timeout-minutes: ${{ matrix.os == 'windows-latest' && 240 || 150 }}`
    — Windows 240, Ubuntu 150 — nên trần Windows LỚN NHẤT của các job `gate*` là 240. t9 chỉ nhận số nguyên
    dương hoặc ĐÚNG NGUYÊN VĂN biểu thức ấy (= 240), không eval biểu thức lạ; nâng trần không hứa chữa hiệu năng.
    Lịch sử: trước wp1325 mặc định 9000 = `timeout-minutes: 150` — trần LỚN NHẤT của các job
    `gate*` trên master 1a269f5 (`gate-cong-cu` từ #849; #910 đưa thêm `gate` `gate-ops` `gate-packet-loop`
    `gate-nhanh-manh` `gate-registry` lên 150), t9 đọc `ci.yml` của cây và đòi ≥ (wp923: 6300 → 9000, t9 ĐỎ trên
    1a269f5). Trước đó 6300 = `timeout-minutes: 105` của job `gate-registry` trên master 8b59185. Trước nữa
    5400 (= 90 phút của fc852ff); master nâng lên 105 nên khi merge t9 ĐỎ (đo: cây merge 8b59185 + bản 5400 ⇒
    32/33, chỉ t9) — trần này TRÔI theo master, t9 là chốt bắt nó. Chính
    `ci.yml` ghi lý do: `test registry` chạy tuần tự, 52,15 phút trên ubuntu ⇒ 60 → 90, và "90 KHÔNG đủ
    Windows". Hạn 3600 cũ (= 60 phút của nền gốc d553efa) làm t9 ĐỎ ngay khi merge (đo: cây merge + PR ⇒ chỉ
    t9 ĐỎ), như hạn 900 trước đó: thấp hơn trần CI thì mức mặc định có thể KHÔNG BAO GIỜ ra ĐẠT. Trần ấy chỉ so được khi khối việc
    BẰNG của CI — vì thế `test registry` mang cả `env:` của bước (xem chỗ gọi). Quá hạn thì cổng bị giết và đếm
    là **TREO** — tức `KHÔNG ĐO ĐƯỢC`, KHÔNG phải `ĐẠT`. Cổng đã THOÁT mà CHÁU còn giữ stdout/stderr
    tới hạn thì không giết được gì (cháu đã mồ côi): rc=0 ⇒ `KHÔNG ĐO ĐƯỢC`, rc≠0 ⇒ vẫn `ĐỎ` — rc đọc từ
    chính tiến trình; rc KHÔNG đọc được ⇒ `KHÔNG ĐO ĐƯỢC` ở mọi nhánh. Có tham số này vì `don-nhanh_test.ps1`
    dựng kho git thật cho từng ca và đã ĐO ĐƯỢC một lần treo quá 10 phút; một bộ chạy cục bộ
    không được phép treo vô hạn rồi bắt người ngồi đoán.

.PARAMETER AlVer
    Bản ghim của `actionlint`. Mặc định `1.7.7` — đúng bản mà `ci.yml` ghim.

.PARAMETER PacketLoopArtifactDir
    Thư mục tuyệt đối ngoài checkout, nạp trước bốn artifact đúng pin của nền trong packet_loop_markdown_lock.json.
    Cổng packet-loop cần thư mục này ở mọi mức. Biên nhận staging nằm trong thư mục tạm riêng ngoài checkout.

.PARAMETER ChiPacketLoop
    Chỉ chạy cổng packet-loop, qua cùng đường chuẩn bị, chạy và tổng kết.

.EXAMPLE
    pwsh -NoProfile -File .\.claude\dev\chay-cong-windows.ps1 -CaiCongCu -PacketLoopArtifactDir C:\scratch\parser-artifacts
.EXAMPLE
    pwsh -NoProfile -File .\.claude\dev\chay-cong-windows.ps1 -Muc day-du -ChiTiet -PacketLoopArtifactDir C:\scratch\parser-artifacts
.NOTES
    Gọi bằng `pwsh -File` (tiến trình RIÊNG). Script đổi cwd, PATH, PYTHON* (xoá HẾT rồi đặt bốn biến), AL_*, GIT_CONFIG, xoá
    khoá `env:` của bước cổng, biến git cục bộ của kho, BASH_ENV và BASH_FUNC_* (danh sách ở đầu script) rồi ĐẶT `CI_DANG_KY_*` (kể cả GOC/DAU là SHA lúc chạy), và [Console]::OutputEncoding của tiến
    trình đang chạy nó; gọi thẳng `.\chay-cong-windows.ps1` trong một phiên pwsh thì mọi thay đổi ấy Ở LẠI phiên sau khi
    script kết thúc — một `ci_dang_ky_test.py --chay` gõ tay sau đó trong phiên ấy lấy kế hoạch NHẸ từ SHA CŨ.
#>
[CmdletBinding()]
param(
    [string]$Goc,
    [ValidateSet('nhanh', 'day-du')]
    [string]$Muc = 'nhanh',
    [switch]$CaiCongCu,
    [switch]$ChiTiet,
    [ValidateRange(1, 86400)]
    [int]$HanGiay = 14400,
    [string]$AlVer = '1.7.7',
    [string]$PacketLoopArtifactDir,
    [switch]$ChiPacketLoop,
    [string]$ParserGrant, # Chỉ launcher `packet_loop_parser_runner.py run` truyền: "<kênh>|<nonce>" của grant một lần cho đúng tiến trình này.
    [string]$HanRun # Chỉ launcher truyền cùng -ParserGrant: hạn run C − D (giây trên counter chung, 6 chữ số thập phân). Cutoff wrapper gửi đi không bao giờ vượt nó.
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Continue'   # CỐ Ý: cổng đỏ là DỮ LIỆU, không phải sự cố script.

# ───────────────────────────── tiện ích in ─────────────────────────────
function Noi   { param($s) Write-Host $s }
function Tieu  { param($s) Write-Host ''; Write-Host "── $s " -ForegroundColor Cyan }
function Canh  { param($s) Write-Host "CẢNH BÁO: $s" -ForegroundColor Yellow }
function Loi   { param($s) Write-Host "LỖI: $s" -ForegroundColor Red }

# ───────────────────────────── UTF-8 ─────────────────────────────
try {
    [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
    $OutputEncoding = [System.Text.UTF8Encoding]::new($false)
} catch { Canh "không đặt được console UTF-8: $($_.Exception.Message)" }
# `PYTHON*` của phiên gọi đổi NGỮ NGHĨA mọi cổng Python, và job CI không đặt biến `PYTHON*` nào ngoài bốn biến dưới đây:
# `PYTHONOPTIMIZE` gỡ mọi `assert` trần (đo trên cây merge 163fd5d: `lease_publish_test.py --chi-ca=t33_` với workflow actionlint
# ĐỎ ⇒ rc=0 `1/1 đạt`; đầu-cuối trên 34e7a9d: cổng `assert False` ⇒ ĐẠT, script rc=0). Danh sách CHO PHÉP, không danh sách CẤM:
# xoá HẾT `PYTHON*` (không phân biệt hoa thường — Windows cũng không) rồi đặt đúng bốn biến.
# wp1325 r6: XOÁ bằng CLR null THẬT `[NullString]::Value`, KHÔNG bằng `$null`: bộ gắn đối số của PowerShell đổi `$null` thành `''`
# cho tham số `string` của phương thức .NET, và từ .NET 9 `SetEnvironmentVariable(n, '')` để biến CÓ MẶT/RỖNG thay vì xoá (đo trên
# Windows pwsh 7.6.10/.NET 10.0.15: biến chọn chế độ còn đó ⇒ cổng con thấy nó; git đọc `GIT_DIR=''`). Cả bốn vòng xoá dưới đây.
# t31 khoá bằng bộ ghi ranh giới CLR (thấy null/rỗng đúng như bộ gắn truyền, cả trên .NET 8 nơi `''` vẫn xoá).
foreach ($n in @(Get-ChildItem Env: | Where-Object Name -like 'PYTHON*' | ForEach-Object Name)) {
    [Environment]::SetEnvironmentVariable($n, [NullString]::Value)
}
$env:PYTHONUTF8           = '1'
$env:PYTHONIOENCODING     = 'utf-8'
$env:PYTHONUNBUFFERED     = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
# `env:` của BƯỚC cổng là một phần của lệnh: biến chế độ RÒ từ phiên gọi đổi cổng thành bản NHẸ hơn mà rc vẫn 0 (đo trên cây merge
# 20ec8d5: `CONG_CU_TEST_BAN_KINH=manh` ⇒ `cong_cu_test` rc=0 sau 258 s, bán kính 416 đột biến "GIAO cho job gate-cong-cu" — không
# cổng nào ở đây chạy job ấy). XOÁ mọi khoá `env` mà một job `gate*` của `ci.yml` hay một job của `ci-dot-bien-du.yml` (lượt tuần)
# khai — t30 đọc cả hai tệp và đòi đủ, rồi RÒ từng khoá vào cổng; bước nào CI ĐẶT thì script đặt lại đúng giá trị ấy ở chỗ chạy
# bước (AL_VER; `test registry`). `NHANH_DON_DUOC_MANH` rò (đo trên cây merge: tới registry, `nhanh_don_duoc_test` bỏ chế độ NHẸ để
# chạy MẢNH, registry ĐỎ vì máy) và `CONG_CU_TEST_MANH` rò (đo: `cong_cu_test` rc=0, 26/416 đột biến, bỏ cổng cây thật).
# `CI_DUONG_NHANH_*`: env bước `kiem re` của `gate-ops` (master 7e5958e, packet #674) — script không chạy bước ấy (chỉ có ở chế độ
# `duong_nhanh`), nên xoá như mọi khoá khác (đo: cây merge 7e5958e với ad4e724 ⇒ t30 vế tĩnh ĐỎ, thiếu đúng bốn khoá này).
# CI_DUONG_NHANH_CHE_DO belongs to the Linux harness step; this Windows gate does not run that step.
# wp1325 r4: năm khoá CI khai mà danh sách cũ thiếu (đo: bộ test trên S và Y ⇒ t30 ĐỎ, thiếu đúng năm khoá này) — `CI_DANG_KY_GOP_KQ`
# (env bước `test registry`, kết quả job `gate-nhanh-gop`), `CONG_CU_TEST_GOP_CHE_DO` (bước gom của `gate-cong-cu-gop`),
# `NHANH_DON_DUOC_DICH`/`NHANH_DON_DUOC_DICH_RA` (bước mảnh của `gate-nhanh-manh`) và `NHANH_DON_DUOC_DICH_DU` (lượt tuần
# `ci-dot-bien-du.yml`). Rò `NHANH_DON_DUOC_DICH*` thì cổng `nhanh_don_duoc_test` (chạy TRỌN, xem cuối mức `day-du`) thành MỘT mảnh.
# Xoá ở ĐÂY, trước mọi cổng; `CI_DANG_KY_*` mà script tự đặt vẫn được đặt lại ngay trước `registry test`.
# wp1325 r5: MỌI biến chọn chế độ / kênh bằng chứng mà `main()` của `ops/nhanh_don_duoc_test.py` đọc ở TẦNG ĐỈNH (rà cả họ
# `NHANH_DON_DUOC_*`): `NHANH_DON_DUOC_CHI_TU_KIEM` (chỉ tự kiểm, bỏ ca nền + đột biến, rc=0) và `NHANH_DON_DUOC_KHONG_DOT_BIEN`
# (chỉ ca nền, bỏ đột biến, rc=0) biến lượt TRỌN ở cuối `day-du` thành lượt rút gọn mà vẫn ĐẠT; `NHANH_DON_DUOC_TU_KIEM_CHI_CA`
# (một ca tự kiểm), `NHANH_DON_DUOC_KENH`/`_DAU_PHIEN`/`_MUTANT`/`_LAN_THU` (kênh của lượt con đột biến) và
# `NHANH_DON_DUOC_TU_KIEM_NONCE`/`_TU_KIEM_FILE` (kênh bằng chứng tự kiểm) là đầu vào của tiến trình CON mà chính bộ test tự đặt.
# Không workflow nào khai chúng ⇒ biến của phiên gọi, xoá ở ranh giới. Bộ test tự đặt chúng cho con SAU lúc này (env riêng của
# lượt con) — không bị ảnh hưởng. t30 rò TỪNG biến và đòi đồ giả `nhanh_don_duoc_test` của lượt `day-du` thấy VẮNG.
# wp1361 (master a0702d0; #1343 = 26090fd chia mảnh packet-loop): bốn khoá env mới của hai job packet-loop (đo: bộ test trên a0702d0
# ⇒ t30 ĐỎ, thiếu đúng bốn khoá này) — `PACKET_LOOP_MANH`/`PACKET_LOOP_RA` (bước mảnh của `gate-packet-loop-manh`) và
# `PACKET_LOOP`/`KQ_MANH` (bước gom của `gate-packet-loop`). Chỉ `.claude/dev/packet_loop_test_manh.py` đọc chúng; script chạy
# `.claude/dev/packet_loop_test.py` TRỌN (không qua bộ bọc mảnh) nên xoá như mọi khoá CI khai mà script không đặt.
foreach ($n in 'AL_VER', 'PR_HEAD_SHA', 'EOL_BASE_SHA', 'CONG_CU_TEST_BAN_KINH', 'CONG_CU_TEST_MANH', 'CONG_CU_TEST_MANH_RA',
               'CONG_CU_TEST_GOP_CHE_DO',
               'CI_DANG_KY_WORKERS', 'CI_DANG_KY_SU_KIEN', 'CI_DANG_KY_GOC', 'CI_DANG_KY_DAU', 'CI_DANG_KY_DOT_BIEN_MANH',
               'CI_DANG_KY_GOP_KQ',
               'NHANH_DON_DUOC_MANH', 'NHANH_DON_DUOC_MANH_RA', 'NHANH_DON_DUOC_DICH', 'NHANH_DON_DUOC_DICH_RA',
               'NHANH_DON_DUOC_DICH_DU', 'NHANH_DON_DUOC_CHI_TU_KIEM', 'NHANH_DON_DUOC_KHONG_DOT_BIEN',
               'NHANH_DON_DUOC_TU_KIEM_CHI_CA', 'NHANH_DON_DUOC_KENH', 'NHANH_DON_DUOC_DAU_PHIEN', 'NHANH_DON_DUOC_MUTANT',
               'NHANH_DON_DUOC_LAN_THU', 'NHANH_DON_DUOC_TU_KIEM_NONCE', 'NHANH_DON_DUOC_TU_KIEM_FILE',
               'CI_DUONG_NHANH_SU_KIEN', 'CI_DUONG_NHANH_GOC',
               'CI_DUONG_NHANH_DAU', 'CI_DUONG_NHANH_MERGE', 'CI_DUONG_NHANH_CHE_DO',
               'PACKET_LOOP_MANH', 'PACKET_LOOP_RA', 'PACKET_LOOP', 'KQ_MANH', 'PACKET_LOOP_MARKDOWN_STAGE', 'PACKET_LOOP_MARKDOWN_STAGE_ID') {
    [Environment]::SetEnvironmentVariable($n, [NullString]::Value)
}
# Biến git CỤC BỘ CỦA KHO (đúng tập `git rev-parse --local-env-vars` in ra, trừ `GIT_CONFIG*` — nếp git đọc giá trị CÓ HIỆU LỰC, t13)
# trỏ mọi lệnh git — của script lẫn của cổng con — sang kho/cây/index KHÁC; hook `pre-commit` của `git commit -a` xuất
# `GIT_INDEX_FILE` tuyệt đối. Đo trên 34e7a9d: `GIT_WORK_TREE` trỏ bản sạch ⇒ `git status` đo cây KHÁC ⇒ registry mang env
# `pull_request` trên cây BẨN; `GIT_DIR` trỏ kho khác ⇒ nếp git ghi vào config KHO ẤY. `BASH_ENV`: bash nạp tệp ấy trước mọi cổng
# bash (đo: 3 lần, có lần ngay trước `ops/chay_lease_publish_test.sh`). t31 đọc tập ấy từ git và RÒ từng biến.
foreach ($n in 'GIT_ALTERNATE_OBJECT_DIRECTORIES', 'GIT_OBJECT_DIRECTORY', 'GIT_DIR', 'GIT_WORK_TREE', 'GIT_IMPLICIT_WORK_TREE',
               'GIT_GRAFT_FILE', 'GIT_INDEX_FILE', 'GIT_NO_REPLACE_OBJECTS', 'GIT_REPLACE_REF_BASE', 'GIT_PREFIX', 'GIT_SHALLOW_FILE',
               'GIT_COMMON_DIR', 'BASH_ENV') {
    [Environment]::SetEnvironmentVariable($n, [NullString]::Value)
}
# Hàm bash EXPORT (`BASH_FUNC_<tên>%%`): bash nạp chúng lúc khởi động như `BASH_ENV`, và một hàm che được cả lệnh NỘI TRÚ. Đo trên
# ad4e724 với wrapper lease THẬT (installer giả): hàm `exec` ⇒ dòng `exec … lease_publish_test.py` cuối wrapper thành lời gọi hàm,
# `lease-publish selftest` rc=0 ĐẠT, script rc=0, trong khi bộ test thoát 1. Xoá cả HỌ như `PYTHON*`: không workflow nào khai
# `BASH_FUNC_*` (đo: 0 dòng ở cả ba cây nhánh / merge 163fd5d / merge 7e5958e).
foreach ($n in @(Get-ChildItem Env: | Where-Object Name -like 'BASH_FUNC_*' | ForEach-Object Name)) {
    [Environment]::SetEnvironmentVariable($n, [NullString]::Value)
}

# ───────────────────────────── gốc kho ─────────────────────────────
if (-not $Goc) {
    $Goc = if ($PSScriptRoot) { $PSScriptRoot } else { (Get-Location).Path }
}
$Goc = (Resolve-Path -LiteralPath $Goc).Path
while ($Goc -and -not (Test-Path -LiteralPath (Join-Path $Goc (Join-Path 'ops' 'lease_publish_test.py')))) {
    $cha = Split-Path -Parent $Goc
    if ($cha -eq $Goc -or -not $cha) { break }
    $Goc = $cha
}
# `-LiteralPath`: đường dẫn là DỮ LIỆU — kho nằm dưới `…\[x]\…` thì `-Path` coi `[x]` là lớp ký tự
# và không bao giờ thấy gốc (đo: rc=2 kể cả khi truyền `-Goc` đúng).
if (-not (Test-Path -LiteralPath (Join-Path $Goc (Join-Path 'ops' 'lease_publish_test.py')))) {
    Loi "không tìm thấy gốc kho tra-luat (thiếu ops\lease_publish_test.py). Dùng -Goc <đường dẫn>."
    exit 2
}
# Start-Process diễn giải `-WorkingDirectory` và `-RedirectStandard*` như MẪU (đo: gốc chứa `[1]` ⇒
# "Unable to find the specified file" cho MỌI cổng; `[WildcardPattern]::Escape` cứu được thư mục làm việc
# nhưng KHÔNG cứu được tệp chuyển hướng). Nói đúng nguyên nhân thay vì để mọi cổng KHÔNG KHỞI ĐỘNG ĐƯỢC.
if ([WildcardPattern]::ContainsWildcardCharacters($Goc)) {
    Loi "gốc kho '$Goc' chứa ký tự wildcard ([ ] * ?) — Start-Process coi đường dẫn là MẪU nên không cổng nào chạy được. Dời kho sang đường dẫn không có các ký tự ấy."
    exit 2
}
# `dist/actionlint` (AL_DICH, DẪN TỪ `$Goc`) lên ĐẦU PATH — của script lẫn của `ops/chay_lease_publish_test.sh` (nó tự chèn
# `$AL_DICH` rồi gọi `python` theo TÊN). Gốc chứa dấu phân cách PATH của nền (`:` POSIX, `;` Windows) thì mục ấy VỠ ĐÔI: tiền tố
# lên ĐẦU PATH, phần sau thành mục TƯƠNG ĐỐI (đo: gốc `…/a:b/k` ⇒ PATH0=`…/a`, PATH1=`b/k/dist/actionlint`, AL_DICH không nằm
# trên PATH; `python` giả trong `…/a` ⇒ 6/6 cổng ĐẠT, rc=0). Từ chối như gốc có wildcard.
if ($Goc.Contains([string][IO.Path]::PathSeparator)) {
    Loi "gốc kho '$Goc' chứa dấu phân cách PATH '$([IO.Path]::PathSeparator)' — dist/actionlint lên đầu PATH sẽ vỡ thành hai mục. Dời kho sang đường dẫn không có ký tự ấy."
    exit 2
}
Set-Location -LiteralPath $Goc
Noi "gốc kho: $Goc"

# ───────────────────────────── tìm python ─────────────────────────────
function Tim-Python {
    # KHÔNG dùng mảng lồng: PowerShell LÀM PHẲNG `@(@('py',@('-3.12')))` thành
    # `@('py','-3.12')`, và khi ấy `@dau` splat một CHUỖI chứ không phải mảng.
    $ungVien = @(
        [pscustomobject]@{ Ten = 'py';      Dau = @('-3.12') },
        [pscustomobject]@{ Ten = 'py';      Dau = @('-3')    },
        [pscustomobject]@{ Ten = 'python';  Dau = @()        },
        [pscustomobject]@{ Ten = 'python3'; Dau = @()        }
    )
    foreach ($u in $ungVien) {
        # Trả `.Source` của đúng tệp đã chứng minh (tuyệt đối; mục PATH TƯƠNG ĐỐI cho `rel/python`, tương đối với `$Goc` — cwd
        # không đổi nên vẫn đúng tệp), KHÔNG trả TÊN: sau hàm này script chèn `dist/actionlint` lên ĐẦU
        # PATH, nên `python` theo tên lúc chạy cổng có thể là tệp KHÁC tệp đã kiểm — lớp này đã tái phát ba lần (shim đầu PATH;
        # `<TEMP>/actionlint`; `python` trong `dist/actionlint` ⇒ đo: 6/6 cổng ĐẠT, rc=0).
        $lenh = @(Get-Command $u.Ten -CommandType Application -ErrorAction SilentlyContinue)
        if ($lenh.Count -gt 0) {
            $exe = $lenh[0].Source
            $d = $u.Dau
            # CHỨNG MINH là Python bằng ĐẦU RA, không bằng rc: một shim thoát 0 cho mọi lời gọi
            # qua được `-c "import sys"` rồi làm MỌI cổng Python "ĐẠT" mà không chạy gì (đã đo).
            $ra = @(& $exe @d -c "import sys; print('TLPY=%d.%d.%d' % sys.version_info[:3]); print(sys.executable)" 2>$null)
            if ($LASTEXITCODE -eq 0 -and @($ra -match '^TLPY=3\.\d+\.\d+$').Count -gt 0) {
                return [pscustomobject]@{ Ten = $exe; Dau = $u.Dau; Interpreter = $ra[-1] }
            }
        }
    }
    return $null
}

$py = Tim-Python
if (-not $py) { Loi 'không tìm thấy Python (py / python / python3).'; exit 3 }
$PyTen = $py.Ten; $PyDau = $py.Dau
$ban = (& $PyTen @PyDau -c "import sys; print('%d.%d.%d' % sys.version_info[:3])")
Noi "python : $PyTen $($PyDau -join ' ') → $ban"
if ([string]$ban -notlike '3.12.*') {   # ép [string]: đầu ra RỖNG làm `-notlike` trả mảng rỗng ⇒ im lặng
    Canh "CI ghim Python 3.12, máy này $ban. Khác bản thì một cổng đỏ CHƯA chắc là lỗi mã."
}

# ───────────────────────────── tìm bash — QUA bộ giải dùng chung ─────────────────────────────
# KHÔNG giải theo TÊN: `bash.exe` đầu PATH trên Windows thường là `C:\Windows\System32\bash.exe`
# (bộ phóng WSL — nuốt argv, chạy NỀN KHÁC). `ops/bash_nen.py` quyết bằng NĂNG LỰC (Issue #570)
# và là chỗ DUY NHẤT được giải bash; rc=3 ⇒ KHÔNG ĐO ĐƯỢC, không đoán.
function Tim-Bash {
    $ra = @(& $PyTen @PyDau 'ops/bash_nen.py' 'tim' 2>$null)
    if ($LASTEXITCODE -ne 0 -or $ra.Count -eq 0) { return $null }
    $d = ([string]$ra[-1]).Trim()
    if ($d -and (Test-Path -LiteralPath $d -PathType Leaf)) { return $d }
    return $null
}
$Bash = if (-not $ChiPacketLoop -or $CaiCongCu) { Tim-Bash }
if ($Bash) { Noi "bash   : $Bash" } elseif (-not $ChiPacketLoop) { Canh 'ops/bash_nen.py không tìm được bash LÀM ĐƯỢC VIỆC — các cổng chạy qua bash sẽ bị BỎ QUA (đếm là KHÔNG ĐO ĐƯỢC, không phải ĐẠT).' }

$Pwsh = (Get-Command pwsh -ErrorAction SilentlyContinue)
if (-not $Pwsh) { Canh 'không có pwsh 7 — `don-nhanh_test.ps1` sẽ chạy bằng PowerShell hiện hành.' }

# ───────────────────────────── nếp git cho hash parity ─────────────────────────────
Tieu 'nếp git (bắt buộc cho hash parity)'
# Biến `GIT_CONFIG` (legacy) chỉ tác động lên LỆNH `git config`: có nó thì `--local` ném "only one config file at a time"
# (ghi trượt, rc=129) và `--get` CHỈ đọc tệp ấy, không đọc giá trị mà mọi lệnh git khác dùng (đo: in "→ 7" trong khi
# `rev-parse --short` dài 8). `ci.yml` không đặt biến này — bỏ nó cho tiến trình này và mọi cổng con.
$env:GIT_CONFIG = $null
$cu = @{}
foreach ($k in 'core.autocrlf', 'core.eol', 'core.abbrev') {
    $v = (& git config --local --get $k 2>$null)
    $cu[$k] = if ($LASTEXITCODE -eq 0) { $v } else { '(chưa đặt)' }
}
$muon = [ordered]@{ 'core.autocrlf' = 'false'; 'core.eol' = 'lf'; 'core.abbrev' = '7' }
$nepHong = @()
foreach ($k in $muon.Keys) {
    & git config --local $k $muon[$k]
    # ĐỌC LẠI, đừng tin lời gọi ghi: `.git/config.lock` còn sót ⇒ ghi trượt mà ta vẫn in "→ 7".
    # Và đọc giá trị CÓ HIỆU LỰC (mọi tầng) chứ không đọc lại tầng `--local` vừa ghi: biến
    # `GIT_CONFIG_COUNT/KEY/VALUE`, `--worktree`, `[include]` đè `--local` mà `--local --get` không thấy
    # (đo: in "→ 7" trong khi git dùng 8 ⇒ `doc-claims-check` rc=2, 5 cờ — ĐỎ vì máy mà bị đếm là ĐỎ vì mã).
    $that = (& git config --get $k 2>$null)
    if ($that -ne $muon[$k]) { $nepHong += $k }
    Noi ("  {0,-13} {1} → {2}{3}" -f $k, $cu[$k], $that, $(if ($that -ne $muon[$k]) { '   (KHÔNG ĐẶT ĐƯỢC)' } else { '' }))
    if ($that -ne $muon[$k]) {
        $tang = @(& git config --show-scope --show-origin --get $k 2>$null)
        if ($tang.Count -gt 0) { Noi "      tầng đang thắng: $($tang -join ' ')" }
    }
}
Noi '  (chỉ đổi --local; khôi phục: `git config --local <khoá> <giá trị cũ in bên trái>`, hoặc `--unset` nếu cũ là "(chưa đặt)")'
if ($nepHong.Count -gt 0) {
    Loi ("không đặt được nếp: {0}. Đo trong môi trường sai thì kết quả KHÔNG ĐO ĐƯỢC." -f ($nepHong -join ', '))
    exit 4
}

# CRLF đã nằm trong CÂY LÀM VIỆC thì đổi config KHÔNG cứu được — phải normalize lại.
$eol = (& git ls-files --eol -- 'ops/*.py' 'scripts/*.py' 2>$null)
$crlf = @($eol | Where-Object { $_ -match '\bw/crlf\b' })
if ($crlf.Count -gt 0) {
    Canh "$($crlf.Count) tệp đang là CRLF trong cây làm việc. `release-verify --strict` SẼ ĐỎ và đó là lỗi checkout, không phải lỗi mã."
    Noi  '  Sửa (LƯU Ý: bỏ mọi thay đổi chưa commit):  git rm --cached -r . ; git reset --hard'
}

# ───────────────────────── worktree phụ: cổng sẽ ĐỎ vì CHỖ ĐỨNG ─────────────────────────
# ĐÃ ĐO: chạy trong một `git worktree` liên kết làm `packet_loop_test.py` đỏ SÁU ca với
# `rc=14`, `ly_do_dung: "workspace la git worktree; dung ban clone doc lap"`. Đó là cổng
# TỪ CHỐI ĐÚNG THIẾT KẾ, không phải mã hỏng. Nói trước, để không ai đi săn một con ma.
$gitDir    = (& git rev-parse --git-dir 2>$null)
$gitCommon = (& git rev-parse --git-common-dir 2>$null)
if ($gitDir -and $gitCommon -and ($gitDir -ne $gitCommon)) {
    Canh 'đây là một git worktree LIÊN KẾT. `packet-loop selftest` sẽ ĐỎ rc=14 vì chỗ đứng, không vì mã.'
    Noi  '  Muốn đo thật thì chạy trong bản clone chính, hoặc `git clone` riêng một bản.'
}

# ───────────────────────────── công cụ ─────────────────────────────
# `AL_DICH` RIÊNG của bản clone (như `$RUNNER_TEMP` của job CI), KHÔNG phải TEMP dùng chung: thư mục này lên ĐẦU PATH SAU khi
# Tim-Python đã chứng minh Python, mà `ops/chay_lease_publish_test.sh` chèn `$AL_DICH` lên đầu PATH rồi gọi `python` theo TÊN
# (cổng Python của script từng cũng vậy — nay chạy `.Source` mà Tim-Python đã chứng minh). `GetTempPath()` trên Linux là `/tmp/`
# (1777) ⇒ ai cũng tạo được `/tmp/actionlint`; đặt `python` vào đó là mọi cổng Python ĐẠT mà không chạy gì (đo trên 131c2e7:
# 5/5 ĐẠT, rc=0; đối chứng 4 ĐỎ, rc=1). `dist/` đã bị `.gitignore` và nằm
# trong `_RELEASE_EXCLUDE_DIRS` (đo: 9 cổng quét cây giữ nguyên rc khi có `dist/actionlint`).
$AlDich = Join-Path $Goc (Join-Path 'dist' 'actionlint')
# `dist/` bị `.gitignore`: mọi thứ dưới nó là của MÁY (installer, nhật ký), không phải DỮ LIỆU của nhánh đang đo — mà
# `dist/actionlint` lên ĐẦU PATH của script lẫn wrapper lease (gọi `python` theo tên; `ops/`, ngoài write set). Đo: `python` giả
# theo dõi ở đó ⇒ `lease-publish selftest` ĐẠT dù bộ test thoát 1 (131c2e7, AL_DICH = TEMP: ĐỎ). Hỏi CẢ mục `dist`, KHÔNG phân
# biệt hoa thường: symlink `dist` THEO DÕI (mẫu `dist/` chỉ khớp THƯ MỤC nên nó vào bằng `git add` thường) và `DIST/…` theo dõi
# đều làm `ls-files -- dist/actionlint` RỖNG, còn danh sách CHO PHÉP bên dưới chỉ so TÊN — `actionlint` giả qua symlink ấy lọt cả
# hai (đo trên f1f753b: `cong_cu kiem-tra` ĐẠT, script rc=0; không có actionlint: cổng rc=3 ĐỎ). `GIT_LITERAL_PATHSPECS` làm git từ chối
# `--icase-pathspecs` (rc=128) ⇒ rơi vào nhánh "không hỏi được git", không fail-open.
$alTheoDoi = @(& git --icase-pathspecs ls-files -- 'dist' 2>$null)
if ($LASTEXITCODE -ne 0 -or $alTheoDoi.Count -gt 0) {
    Loi "dist có mục THEO DÕI ($($alTheoDoi -join ', ')) hoặc không hỏi được git — dist/actionlint lên đầu PATH nên không dùng dữ liệu của nhánh."
    exit 2
}
# `dist` CHƯA theo dõi mà là symlink/junction (hoặc không phải thư mục) thì mọi thứ script ghi "vào dist" — nhật ký `dist/cong-windows`,
# installer `dist/actionlint`, hai zip của bước bundle — rơi vào thư mục mà `dist` trỏ tới, có thể NGOÀI kho; và bước bundle `-Muc day-du`
# XOÁ `a.zip`/`b.zip` ở đó trước khi build (Codex PR #602, review 5479765901). Chốt `ls-files` ở trên không thấy (chưa theo dõi), danh sách
# CHO PHÉP chỉ nhìn `dist/actionlint` nên qua khi đích không có thư mục ấy. Đo trên 16522a9: symlink `dist` ⇒ thư mục ngoài kho có
# `cong-windows/` mọc ra, script đi tiếp (t36). Từ chối ở cả ba mục script ghi vào, TRƯỚC mọi lần ghi; `Get-Item -Force` vì thiếu `-Force`
# thì PowerShell bỏ qua mục ẩn, và "có mà không đọc được" cũng là từ chối.
foreach ($dd in @('dist', (Join-Path 'dist' 'actionlint'), (Join-Path 'dist' 'cong-windows'))) {
    $q = Join-Path $Goc $dd
    if (-not (Test-Path -LiteralPath $q)) { continue }
    try { $it = Get-Item -LiteralPath $q -Force -ErrorAction Stop } catch { $it = $null }
    if ($null -eq $it -or -not $it.PSIsContainer -or ($it.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        Loi "$dd là symlink/junction hoặc không phải thư mục thường — script ghi và xoá tệp dưới nó (nhật ký, công cụ, zip), có thể NGOÀI kho. Xoá mục ấy rồi chạy lại."
        exit 2
    }
}
if ($CaiCongCu) {
    Tieu 'cài công cụ bản ghim'
    & $PyTen @PyDau -m pip install --quiet PyYAML==6.0.3 jsonschema==4.26.0 ruff==0.15.15
    if ($LASTEXITCODE -ne 0) { Canh "pip trả rc=$LASTEXITCODE" }
    if ($Bash) {
        $env:AL_VER = $AlVer
        $env:AL_DICH = $AlDich
        & $Bash 'ops/cai_actionlint.sh'
        if ($LASTEXITCODE -ne 0) { Canh "cai_actionlint.sh rc=$LASTEXITCODE" }
        foreach ($t in 'shellcheck', 'rg') {
            & $Bash 'ops/cai_cong_cu.sh' $t
            if ($LASTEXITCODE -ne 0) { Canh "cai_cong_cu.sh $t rc=$LASTEXITCODE" }
        }
    } else {
        Canh 'không có bash — bỏ qua actionlint/shellcheck/rg.'
    }
}
# Danh sách CHO PHÉP theo TÊN, không phải danh sách CẤM: thư mục đầu PATH (của script lẫn wrapper lease) chỉ được chứa TÊN mà
# `ops/cai_actionlint.sh` sinh ra TRÊN NỀN NÀY — không phải hợp của hai nền. Gói ghim 1.7.7: linux/darwin `actionlint LICENSE.txt
# README.md docs man` + `goi.gz goi_giai_nen.tar.gz`; windows `actionlint.exe LICENSE.txt README.md docs man` + `goi.zip
# goi_giai_nen.zip` (đo `unzip -l` gói `7f12f180…`: KHÔNG có `actionlint` không đuôi). Hợp hai nền từng cho `actionlint` không đuôi
# qua trên Windows, mà lượt cài KHÔNG BAO GIỜ giải nén đè tên ấy — và `ops/cai_actionlint.sh` còn chọn nó TRƯỚC `actionlint.exe` để
# đối chiếu bản (đo trên 543f2e8: installer thật, `AL_NEN=Windows`, gói Windows thật, `actionlint` giả in `1.7.7` ⇒ rc=0, băm tệp giả
# không đổi). Nó chặn thứ git KHÔNG thấy: tệp chưa theo dõi, symlink/junction `dist` chưa theo dõi (đo: `python` qua symlink ⇒
# rc=2). Nó KHÔNG chứng minh XUẤT XỨ: một `actionlint[.exe]` (tên của nền này) chưa theo dõi mà installer không ghi (vd. mã của nhánh
# ở một lượt trước) vẫn qua, tới khi một lượt installer THÀNH CÔNG (`-CaiCongCu`, wrapper lease) giải nén đè ĐÚNG tên ấy từ gói đã
# băm (đo trên Linux: GNU tar với gói linux, Info-ZIP `unzip -o` với gói windows — tệp giả lẫn symlink đều bị thay; công cụ giải
# nén trên Windows thật: KHÔNG ĐO ĐƯỢC).
$AlChoPhep = if ($IsWindows) { @('actionlint.exe', 'LICENSE.txt', 'README.md', 'docs', 'man', 'goi.zip', 'goi_giai_nen.zip') }
             else            { @('actionlint', 'LICENSE.txt', 'README.md', 'docs', 'man', 'goi.gz', 'goi_giai_nen.tar.gz') }
if (Test-Path -LiteralPath $AlDich) {
    try { $alLa = @(Get-ChildItem -LiteralPath $AlDich -Force -ErrorAction Stop | Where-Object { $AlChoPhep -cnotcontains $_.Name } | ForEach-Object Name) }
    catch { $alLa = @("(không liệt kê được: $($_.Exception.Message))") }
    if ($alLa.Count -gt 0) {
        Loi "dist/actionlint lên đầu PATH mà chứa thứ installer không sinh ra: $($alLa -join ', '). Xoá thư mục ấy rồi chạy lại (-CaiCongCu cài lại)."
        exit 2
    }
}
# Dấu phân cách của NỀN (không ghim `;`), và không chèn lặp khi PATH đã có sẵn thư mục ấy.
$SepPath = [IO.Path]::PathSeparator
if ((Test-Path -LiteralPath $AlDich) -and (($env:PATH -split [regex]::Escape($SepPath)) -notcontains $AlDich)) {
    $env:PATH = "$AlDich$SepPath$env:PATH"
}
$env:AL_VER  = $AlVer
$env:AL_DICH = $AlDich

# Nhật ký KHÔNG được nằm trong cây đang đo: `.cong-windows/` ở gốc làm `release-verify --strict`
# hô `extra_files` (đo: 12 tệp sau mức `nhanh`) và `release-bundle` đóng chúng vào zip. `dist/`
# vừa nằm trong `_RELEASE_EXCLUDE_DIRS` vừa bị `.gitignore` — cùng chỗ bước bundle x2 ghi zip.
# Tạo SAU hai chốt `dist` ở trên, không trước: `dist` THEO DÕI là dữ liệu của nhánh, `New-Item` qua nó là ghi vào chỗ nhánh
# chọn RỒI mới bị từ chối (đo trên eba9b1d: symlink `dist` theo dõi sang `tools` ⇒ `tools/cong-windows` mọc ra, rồi rc=2).
$NhatKy = if ($ParserGrant) { Join-Path ([IO.Path]::GetTempPath()) 'cong-windows' } else { Join-Path $Goc (Join-Path 'dist' 'cong-windows') } # Lượt được cấp grant chỉ ghi trong vùng launcher cấp, không ghi checkout.
if (-not $ParserGrant) { New-Item -ItemType Directory -Force -Path $NhatKy | Out-Null } # Lượt được cấp grant chỉ tạo nó sau khi claim được nhận (Chay-PacketLoop): trước đó wrapper không để lại gì.

# ───────────────────────────── bộ chạy ─────────────────────────────
$KetQua = New-Object System.Collections.ArrayList
$script:ParserStartupPending = $false

function BatDau-Parser { param([hashtable]$Start, [scriptblock]$ConMs, [switch]$Isolated)
    $info = [Diagnostics.ProcessStartInfo]::new($Start.FilePath)
    $info.UseShellExecute = $false; $info.CreateNoWindow = $true; $info.WorkingDirectory = $Start.WorkingDirectory
    $info.RedirectStandardOutput = $info.RedirectStandardError = $true
    $info.RedirectStandardInput = $true
    $info.StandardInputEncoding = $info.StandardOutputEncoding = [Text.UTF8Encoding]::new($false)
    if ($Isolated) {
        foreach ($arg in $Start.ArgumentList) { $info.ArgumentList.Add($arg) }
        Giu-ParserFixture 'before-launch'
        Kiem-HanParser
        return [Diagnostics.Process]::Start($info)
    }
    # No phase code runs before the latch and, on Unix, setsid. The Windows Job includes the launcher.
    $code = @'
import os, subprocess, sys
marker, *argv = sys.argv[1:]
if marker:
    import ctypes, signal, threading, time
    os.setsid()
    if ctypes.CDLL(None).prctl(36, 1, 0, 0, 0):  # PR_SET_CHILD_SUBREAPER
        sys.exit(2)
    def confirm():
        with open(marker, 'xb'):
            pass
    def stop(*_):
        while True:
            try:
                os.waitpid(-1, os.WNOHANG)
            except ChildProcessError:
                confirm()
                os._exit(1)
            with open(f'/proc/self/task/{os.getpid()}/children') as children:
                for pid in map(int, children.read().split()):
                    try:
                        fd = os.pidfd_open(pid)
                        try:
                            os.waitid(os.P_PIDFD, fd, os.WEXITED | os.WNOHANG | os.WNOWAIT)
                            signal.pidfd_send_signal(fd, signal.SIGKILL)
                        finally:
                            os.close(fd)
                    except (ChildProcessError, ProcessLookupError):
                        pass
            time.sleep(.005)
    signal.signal(signal.SIGTERM, stop)
    def watch():
        # A daemon blocked in buffered I/O can abort Python during shutdown.
        if os.read(0, 1) == b'!':
            os.kill(os.getpid(), signal.SIGTERM)
# Read the latch from the same raw pipe so it cannot buffer the stop byte.
if os.read(0, 1) != b'1':
    sys.exit(2)
if marker:
    threading.Thread(target=watch, daemon=True).start()
rc = subprocess.call([sys.executable, *argv], stdin=subprocess.DEVNULL)
if marker:
    # The phase can fail naturally while this supervisor is still reaping adopted children.
    with open(marker + '.rc', 'x', encoding='ascii') as witness:
        witness.write(str(rc))
    try:
        while True:
            os.waitpid(-1, 0)
    except ChildProcessError:
        confirm()
sys.exit(rc)
'@
    $marker = if (-not $IsWindows) { "/proc/$PID/fd/$($runOwner.handle.DangerousGetHandle())/.tree-$([guid]::NewGuid().ToString('N'))" }
    foreach ($arg in @('-I','-S','-B','-c',$code,[string]$marker) + $Start.ArgumentList) { $info.ArgumentList.Add($arg) }
    $logs = [Collections.Generic.List[IO.FileStream]]::new()
    $p = $job = $null
    try {
        if ($IsWindows) { $job = [ParserGate.PacketLoopPath]::NewJob() }
        foreach ($path in $Start.RedirectStandardOutput, $Start.RedirectStandardError) {
            $logs.Add([IO.File]::Create($path, 4096, [IO.FileOptions]::Asynchronous))
        }
        if ((& $ConMs) -le 0) { throw [TimeoutException]::new() }
        $p = [Diagnostics.Process]::Start($info)
        $owner = Giu-CayParser $p $job
        $pipes = $p.StandardOutput, $p.StandardError
        $drain = try { [Threading.Tasks.Task]::WhenAll([Threading.Tasks.Task[]]@(
            $pipes[0].BaseStream.CopyToAsync($logs[0]), $pipes[1].BaseStream.CopyToAsync($logs[1]))) }
        catch { [Threading.Tasks.Task]::FromException($_.Exception) }
        while (-not $IsWindows -and -not $p.HasExited -and [ParserGate.PacketLoopPath]::getpgid($p.Id) -ne $p.Id) {
            if ((& $ConMs) -le 0) { throw [TimeoutException]::new() }
            [Threading.Thread]::Sleep(1)
        }
        if ((& $ConMs) -le 0) { throw [TimeoutException]::new() }
        $p.StandardInput.AutoFlush = $true
        $p.StandardInput.Write('1')
        @{ Process = $p; Drain = $drain; Job = $job; Owner = $owner; Marker = $marker
            Streams = @($p.StandardInput) + $pipes + $logs.ToArray() }
    } catch {
        if ($job) { $job.Dispose() }
        if ($p) { try { $p.Kill() } catch { }; $p.Dispose() } # Latch remains closed.
        foreach ($log in $logs) { $log.Dispose() }
        throw
    }
}

function Chay-Cong {
    <#
      Đọc mã thoát TỪ CHÍNH TIẾN TRÌNH (`$tt.ExitCode`), không qua `$LASTEXITCODE` và
      tuyệt đối không qua `|`: mã thoát của một pipeline là của PIPELINE, không phải của
      tiến trình — đúng cái bẫy "đọc rc qua pipe" mà doctrine của kho cấm.

      Có HẠN GIỜ vì một cổng treo mà không ai giết thì không phải "chưa xong", nó là
      KHÔNG ĐO ĐƯỢC đội lốt "đang chạy".
    #>
    param([string]$Ten, [string]$Tep, [string[]]$DoiSo,
          [int]$Han = 0, [switch]$BoQua, [string]$LyDoBoQua,
          [double]$HanTuyetDoi = 0) # R3 mục 2 điểm 7: hạn tuyệt đối trên counter chung (giây). Có nó thì chờ thoát và chờ xả chỉ lấy phần còn lại, không sàn 1 giây; phần còn lại ≤ 0 thì không chờ.

    if ($BoQua) {
        Write-Host ("  {0,-42} BỎ QUA — {1}" -f $Ten, $LyDoBoQua) -ForegroundColor Yellow
        [void]$KetQua.Add([pscustomobject]@{ Ten = $Ten; Rc = $null; TrangThai = 'KHÔNG ĐO ĐƯỢC'; NhatKy = '' })
        return
    }
    if ($Han -le 0) { $Han = $HanGiay }
    # `-FilePath` cũng là MẪU với Start-Process, như `-WorkingDirectory` ở chốt gốc kho (đo: Python đã kiểm bằng `&` là
    # `…/p[1]/python`, Start-Process chạy `…/p1/python` ⇒ 6/6 cổng ĐẠT, rc=0; `[WildcardPattern]::Escape` ⇒ "No such file").
    # Đường dẫn công cụ là DỮ LIỆU — Python của Tim-Python, bash của `ops/bash_nen.py`, pwsh — nên CỬA DUY NHẤT tới Start-Process
    # từ chối nó ở đây: tệp được chạy có thể không phải tệp đã kiểm.
    if ([WildcardPattern]::ContainsWildcardCharacters($Tep)) {
        Write-Host ("  {0,-42} KHÔNG KHỞI ĐỘNG ĐƯỢC — '{1}' chứa ký tự wildcard ([ ] * ?): Start-Process coi đường dẫn là MẪU" -f $Ten, $Tep) -ForegroundColor Yellow
        [void]$KetQua.Add([pscustomobject]@{ Ten = $Ten; Rc = $null; TrangThai = 'KHÔNG ĐO ĐƯỢC'; NhatKy = '' })
        return
    }

    $nen  = $Ten -replace '[^\w\.-]', '_'
    $fOut = Join-Path $NhatKy ($nen + '.out')
    $fErr = Join-Path $NhatKy ($nen + '.err')

    $thamSo = @{
        FilePath               = $Tep
        WorkingDirectory       = $Goc
        NoNewWindow            = $true
        PassThru               = $true
        RedirectStandardOutput = $fOut
        RedirectStandardError  = $fErr
    }
    if ($DoiSo -and $DoiSo.Count -gt 0) { $thamSo['ArgumentList'] = $DoiSo }

    $t0 = Get-Date
    try { $tt = Start-Process @thamSo -ErrorAction Stop }
    catch {
        # KHÔNG KHỞI ĐỘNG được ≠ TREO: không có gì chạy, không có gì để giết.
        Write-Host ("  {0,-42} KHÔNG KHỞI ĐỘNG ĐƯỢC — {1}" -f $Ten, $_.Exception.Message) -ForegroundColor Yellow
        [void]$KetQua.Add([pscustomobject]@{ Ten = $Ten; Rc = $null; TrangThai = 'KHÔNG ĐO ĐƯỢC'; NhatKy = '' })
        return
    }
    # Giữ handle NGAY: trên Windows, Start-Process chuyển hướng bằng CreateProcess rồi trả `Process` KHÔNG giữ handle, nên
    # sau khi tiến trình thoát `ExitCode`/`WaitForExitAsync` có thể không đọc được (lỗi đã biết; KHÔNG ĐO ĐƯỢC ở Linux).
    try { $null = $tt.Handle } catch { }
    $conLai = {
        if ($HanTuyetDoi -gt 0) {
            $hUs = Us6 $HanTuyetDoi
            if ($null -eq $hUs) { return 0 }
            [bigint]$F = [Diagnostics.Stopwatch]::Frequency
            [bigint]$phanCon = [bigint]$hUs * $F - [bigint](Doc-TickNguyen) * [bigint]1000000
            if ($phanCon -le 0) { return 0 }
            [bigint]$ms = [bigint]::Divide($phanCon, [bigint]1000 * $F)
            if ($ms -gt [int]::MaxValue) { [int]::MaxValue } else { [int]$ms }
        }
    } # Phần còn lại tới hạn tuyệt đối (số học nguyên, có kiểm tràn), ms; $null khi không có hạn ấy.
    $choMs = & $conLai
    $xong = try { $tt.WaitForExit($(if ($null -ne $choMs) { $choMs } else { $Han * 1000 })) -or $tt.HasExited } catch { $false }

    if (-not $xong) {
        try { $tt.Kill($true) } catch { try { $tt.Kill() } catch { } }
        # "Đã gọi lệnh giết" ≠ "đã chết" (CLAUDE.md, tách 124/125): KIỂM LẠI.
        $chet = $false
        if ($HanTuyetDoi -gt 0) { $nhanGiet = 'ĐÃ YÊU CẦU GIẾT — hạn tuyệt đối không chờ kiểm; kiểm lại là việc nền' } # R3 mục 2 điểm 7: không lần chờ nào kéo qua hạn.
        else {
            try { $chet = $tt.WaitForExit(10000) -and $tt.HasExited } catch { $chet = $false }
            $nhanGiet = if ($chet) { 'ĐÃ GIẾT' } else { 'GIẾT KHÔNG ĐƯỢC — tiến trình CÒN SỐNG, cổng sau có thể bị nhiễu' }
        }
        Write-Host ("  {0,-42} TREO  > {1}s — {2}" -f $Ten, $Han, $nhanGiet) -ForegroundColor Yellow
        [void]$KetQua.Add([pscustomobject]@{ Ten = $Ten; Rc = $null; TrangThai = 'KHÔNG ĐO ĐƯỢC'; NhatKy = $fOut })
        return
    }
    # `WaitForExit()` KHÔNG hạn còn chờ EOF của stdout/stderr, mà Start-Process trên Unix chuyển hướng qua ỐNG
    # (`StartInfo.RedirectStandardOutput=True`): một tiến trình CHÁU còn giữ ống làm nó chờ tới khi cháu chết,
    # vượt `-HanGiay` (đo: cổng thoát sau 0,1 s, cháu ngủ 40 s ⇒ chờ 42 s với HanGiay 5 rồi ĐẠT; cháu sống lâu ⇒
    # treo vô hạn). Xả luồng CÓ HẠN bằng phần hạn còn lại; quá hạn ⇒ cây tiến trình của cổng CHƯA xong ⇒ KHÔNG ĐO ĐƯỢC.
    $rc = try { $tt.ExitCode } catch { $null }
    $conMs = if ($HanTuyetDoi -gt 0) { & $conLai } else { [math]::Max(1000, [int]($Han * 1000 - ((Get-Date) - $t0).TotalMilliseconds)) } # Hạn tuyệt đối: không sàn 1 giây.
    $xa = $false
    try { $xa = $tt.WaitForExitAsync([Threading.CancellationToken]::None).Wait($conMs) } catch { $xa = $false }
    if (-not $xa) {
        Write-Host ("  {0,-42} TREO  > {1}s — tiến trình đã thoát rc={2} nhưng CHÁU còn giữ stdout/stderr (CÒN SỐNG — cổng sau có thể bị nhiễu)" -f $Ten, $Han, $rc) -ForegroundColor Yellow
        # rc ĐÃ đọc từ chính tiến trình: rc≠0 là ĐỎ THẬT. Hạ nó xuống KHÔNG ĐO ĐƯỢC là giấu một cổng đỏ (đo: exit 4 thay
        # vì 1, "ĐỎ 0", log của cổng không in). Chỉ rc=0 (hoặc rc không đọc được) mới chưa kết luận được.
        if ($null -eq $rc -or $rc -eq 0) {
            [void]$KetQua.Add([pscustomobject]@{ Ten = $Ten; Rc = $rc; TrangThai = 'KHÔNG ĐO ĐƯỢC'; NhatKy = $fOut })
            return
        }
    }
    # Thời lượng tính TỚI khi xả xong: cổng chưa xong khi script còn chờ cây tiến trình của nó (đo: cháu 3 s ⇒ in "0.2s").
    $giay = [math]::Round(((Get-Date) - $t0).TotalSeconds, 1)

    # rc KHÔNG đọc được (`ExitCode` = $null — lỗi handle ở trên; getter ném cũng ra $null, kể cả dưới StrictMode) là KHÔNG ĐO ĐƯỢC ở
    # MỌI nhánh, như nhánh xả đã nói: rơi xuống `else` là đếm một lỗi của MÁY thành cổng ĐỎ (đo: `rc=  0.1s ĐỎ`, exit 1).
    $tt2 = if ($null -eq $rc) { 'KHÔNG ĐO ĐƯỢC' } elseif ($rc -eq 0) { 'ĐẠT' } else { 'ĐỎ' }
    $mau = switch ($tt2) { 'ĐẠT' { 'Green' } 'ĐỎ' { 'Red' } default { 'Yellow' } }
    Write-Host ("  {0,-42} rc={1,-4} {2,7}s  {3}" -f $Ten, $(if ($null -eq $rc) { '-' } else { $rc }), $giay, $tt2) -ForegroundColor $mau
    if ($ChiTiet -or $rc -ne 0) {
        foreach ($f in @($fOut, $fErr)) {
            if ((Test-Path -LiteralPath $f) -and (Get-Item -LiteralPath $f).Length -gt 0) {
                Get-Content -LiteralPath $f -Tail $(if ($ChiTiet) { 10000 } else { 40 }) |
                    ForEach-Object { Noi "      | $_" }
            }
        }
    }
    [void]$KetQua.Add([pscustomobject]@{ Ten = $Ten; Rc = $rc; TrangThai = $tt2; NhatKy = $fOut })
}

function Chay-PhaParser { param($phase, $DoiSo, $Child, $ConMs, $CleanupMs)
    $reason = 'start_failed'
    $log = Join-Path $NhatKy (('packet-loop selftest ' + $phase -replace '[^\w\.-]', '_') + '.out')
    $rc = $parser = $naturalRc = $null; $exited = $false
    try {
        if ((& $ConMs) -le 0) { throw [TimeoutException]::new() }
        if ($phase -eq 'child') { $env:PACKET_LOOP_MARKDOWN_STAGE = $r.stage; $env:PACKET_LOOP_MARKDOWN_STAGE_ID = "$($stageOwner.id)|$($r.stage)|$($r['stage_seal'])" } # The explicit binding both parser consumers pass on: the issued object, its path, and the custody record the custodian sealed.
        $parser = BatDau-Parser @{ FilePath = $py.Interpreter; ArgumentList = $DoiSo; WorkingDirectory = $Goc
            RedirectStandardOutput = $log; RedirectStandardError = [IO.Path]::ChangeExtension($log, '.err') } $ConMs
    } catch [TimeoutException] { $reason = 'deadline_before_start' }
    catch { $Child.error = $_.Exception.Message }
    finally {
        if ($phase -eq 'child') { foreach ($name in 'PACKET_LOOP_MARKDOWN_STAGE', 'PACKET_LOOP_MARKDOWN_STAGE_ID') { [Environment]::SetEnvironmentVariable($name, [NullString]::Value) } }
    }

    if ($parser) {
        $Child.started = $true
        $p = $parser.Process
        $exited = try { $p.WaitForExit([math]::Max(0, (& $ConMs))) -or $p.HasExited } catch { $false }
        $rc = if ($exited) { try { $p.ExitCode } catch {} }
        # Sample the phase's own RC before sending any stop request to its supervisor.
        $naturalRc = if ($parser['Marker']) {
            # The supervisor may have created the witness but not written its RC yet.
            $witnessRc = 0
            try { if ([int]::TryParse([IO.File]::ReadAllText($parser.Marker + '.rc'), [ref]$witnessRc)) { $witnessRc } }
            catch {}
        }
        $cleanupWatch = [Diagnostics.Stopwatch]::StartNew()
        Dung-CayParser $p $parser.Job $CleanupMs $Child $parser['Marker'] $ConMs
        $Child.exited = try { $p.HasExited } catch { $false }
        $Child.stop_requested = [bool]$Child['stop_requested_tick']
        if (-not $exited -and $Child.exited) {
            $rc = try { $p.ExitCode } catch {}
            $exited = -not $Child.stop_requested
        }
        $drainMs = if ($Child.stop_requested) { & $CleanupMs } else { [math]::Max(0, (& $ConMs)) }
        $Child.drained = try { $parser.Drain.Wait($drainMs) } catch { $false }
        foreach ($s in $parser.Streams) { try { $s.Dispose() } catch { $Child.drained = $false } }
        if ($parser.Job) { $parser.Job.Dispose() }
        $p.Dispose()
        foreach ($key in $parser.Owner.Keys) { $Child[$key] = $parser.Owner[$key] }
        if ($Child.stop_requested) { $Child.owner_cleanup_ms = $cleanupWatch.ElapsedMilliseconds }
        if ($null -ne $naturalRc) { $rc = $naturalRc }
        $Child.rc = $rc
        $reason = if (-not $exited) { 'execution_timeout' } elseif ($null -eq $rc) { 'exit_code_unavailable' }
            elseif (-not $Child.drained) { 'output_drain_incomplete' } elseif ((& $ConMs) -le 0) { 'deadline_expired' }
            elseif ($rc -ne 0) { 'nonzero_exit' } elseif (-not $Child.stopped) { 'tree_exit_unconfirmed' }
            else {
                try { foreach ($f in $log, [IO.Path]::ChangeExtension($log, '.err')) { [IO.File]::OpenRead($f).Dispose() }; 'completed' }
                catch { 'output_unreadable' }
            }
    }
    $status = if (($exited -or $null -ne $naturalRc) -and $rc -and $rc -ne 0) { 'ĐỎ' }
        elseif ($reason -eq 'completed') { 'ĐẠT' } else { 'KHÔNG ĐO ĐƯỢC' }
    if ($Child['cleanup_reason'] -eq 'preparation_cleanup_failed') { $status = 'ĐỎ' }
    [pscustomobject]@{ Ten = ''; Rc = $rc; TrangThai = $status; NhatKy = $log; Reason = $reason }
}

function Chay-Py { param([string]$Ten, [string[]]$DoiSo)
    Chay-Cong -Ten $Ten -Tep $PyTen -DoiSo ($PyDau + $DoiSo) }

function Chay-Bash { param([string]$Ten, [string[]]$DoiSo)
    if ($Bash) { Chay-Cong -Ten $Ten -Tep $Bash -DoiSo $DoiSo }
    else { Chay-Cong -Ten $Ten -Tep '' -DoiSo @() -BoQua -LyDoBoQua 'không có bash.exe' } }

function Trong-Checkout { param([string]$Path, [string]$Checkout)
    $prefix = $Checkout.TrimEnd([IO.Path]::DirectorySeparatorChar)
    [string]::Equals($Path.TrimEnd([IO.Path]::DirectorySeparatorChar), $prefix, $pathComparison) -or
        $Path.StartsWith($prefix + [IO.Path]::DirectorySeparatorChar, $pathComparison)
}

function DuongDan-That { param([string]$Path)
    Kiem-HanParser
    if ($Leaf -and $Path -ceq $checkout) { Giu-ParserFixture 'resolve' }
    Kiem-HanParser
    [ParserGate.PacketLoopPath]::Resolve($Path, $IsWindows)
}

function Tao-ThuMucParser { param([string]$Path, $Parent)
    $descriptor = $null
    if ($IsWindows) {
        $sid = [Security.Principal.WindowsIdentity]::GetCurrent().User
        # DACL protected; only the current SID has inheritable full access.
        $acl = [Security.AccessControl.RawSecurityDescriptor]::new("D:P(A;OICI;FA;;;$sid)")
        $descriptor = [byte[]]::new($acl.BinaryLength)
        $acl.GetBinaryForm($descriptor, 0)
    }
    Kiem-HanParser
    Giu-ParserFixture 'create'
    Kiem-HanParser
    [ParserGate.PacketLoopPath]::CreatePrivate($Path, $descriptor, $IsWindows, $Parent)
}

function Nap-ParserNative {
    if (-not ('ParserGate.PacketLoopPath' -as [type])) {
        Add-Type -Name PacketLoopPath -Namespace ParserGate -ErrorAction Stop -MemberDefinition @'
[DllImport("libc", SetLastError = true)] public static extern int setsid();
[DllImport("libc")] public static extern int getpgid(int pid);
[DllImport("libc", SetLastError = true)] private static extern int kill(int pid, int signal);
[StructLayout(LayoutKind.Sequential)] private struct BasicLimit {
    internal long PerProcessTime, PerJobTime;
    internal uint Flags;
    internal UIntPtr MinWorkingSet, MaxWorkingSet;
    internal uint ActiveLimit;
    internal UIntPtr Affinity;
    internal uint Priority, Scheduling;
}
[StructLayout(LayoutKind.Sequential)] private struct ExtendedLimit {
    internal BasicLimit Basic;
    internal ulong ReadOps, WriteOps, OtherOps, ReadBytes, WriteBytes, OtherBytes;
    internal UIntPtr ProcessMemory, JobMemory, PeakProcessMemory, PeakJobMemory;
}
[StructLayout(LayoutKind.Sequential)] private struct Accounting {
    internal long User, Kernel, PeriodUser, PeriodKernel;
    internal uint Faults, Total, Active, Terminated;
}
[DllImport("kernel32", CharSet = CharSet.Unicode, SetLastError = true)]
private static extern Microsoft.Win32.SafeHandles.SafeFileHandle CreateJobObject(IntPtr sa, string name);
[DllImport("kernel32", SetLastError = true)] private static extern bool SetInformationJobObject(SafeHandle job, int cls, ref ExtendedLimit data, int size);
[DllImport("kernel32", SetLastError = true)] private static extern bool QueryInformationJobObject(SafeHandle job, int cls, out Accounting data, int size, IntPtr length);
[DllImport("kernel32", SetLastError = true)] public static extern bool AssignProcessToJobObject(SafeHandle job, SafeHandle process);
[DllImport("kernel32", SetLastError = true)] private static extern bool TerminateJobObject(SafeHandle job, uint rc);
public static SafeHandle NewJob() {
    var job = CreateJobObject(IntPtr.Zero, null);
    var limits = new ExtendedLimit();
    limits.Basic.Flags = 0x2000; // Kill on last handle close.
    if (!job.IsInvalid && SetInformationJobObject(job, 9, ref limits, Marshal.SizeOf<ExtendedLimit>())) return job;
    var error = new System.ComponentModel.Win32Exception(Marshal.GetLastWin32Error());
    job.Dispose();
    throw error;
}
public static int Active(SafeHandle job, int pid) {
    if (job != null) return QueryInformationJobObject(job, 1, out var data, Marshal.SizeOf<Accounting>(), IntPtr.Zero) ? (int)data.Active : -1;
    return kill(-pid, 0) == 0 ? 1 : Marshal.GetLastWin32Error() == 3 ? 0 : -1; // ESRCH
}
public static bool Stop(SafeHandle job, int pid) => job != null ? TerminateJobObject(job, 1) : kill(-pid, 9) == 0 || Marshal.GetLastWin32Error() == 3; // ESRCH: the group already exited.
[DllImport("libc")] private static extern IntPtr realpath([MarshalAs(UnmanagedType.LPUTF8Str)] string path, IntPtr output);
[DllImport("libc")] private static extern void free(IntPtr path);
[DllImport("libc")] private static extern int mkdirat(SafeHandle parent, [MarshalAs(UnmanagedType.LPUTF8Str)] string name, uint mode);
[DllImport("libc")] private static extern int openat(SafeHandle parent, [MarshalAs(UnmanagedType.LPUTF8Str)] string name, int flags);
[DllImport("libc")] private static extern uint geteuid();
[DllImport("kernel32", CharSet = CharSet.Unicode)] private static extern Microsoft.Win32.SafeHandles.SafeFileHandle CreateFile(
    string path, uint access, uint share, IntPtr security, uint disposition, uint flags, IntPtr template);
[DllImport("kernel32", CharSet = CharSet.Unicode)] private static extern uint GetFinalPathNameByHandle(
    Microsoft.Win32.SafeHandles.SafeFileHandle file, System.Text.StringBuilder path, uint size, uint flags);
[DllImport("kernel32", SetLastError = true)]
private static extern bool GetFileInformationByHandleEx(SafeHandle file, int cls, byte[] data, uint size);
[DllImport("libc", SetLastError = true)] private static extern int open([MarshalAs(UnmanagedType.LPUTF8Str)] string path, int flags);
[DllImport("libc", SetLastError = true)] private static extern int statx(SafeHandle fd, string path, int flags, uint mask, byte[] data);
public static Microsoft.Win32.SafeHandles.SafeFileHandle Directory(string path, bool windows, uint access, bool file = false) {
    // Preserve the missing-path exception for callers while validating the actual open handle below.
    _ = System.IO.File.GetAttributes(path);
    var handle = windows ? CreateFile(path, access, access == 0 ? 7u : file ? 1u : 3u, IntPtr.Zero, 3, 0x02200000, IntPtr.Zero) // Share checks need data access; a held handle denies rename/delete. A file keeper shares read only.
        : new Microsoft.Win32.SafeHandles.SafeFileHandle(new IntPtr(open(path, 0xb0000)), true); // CLOEXEC | NOFOLLOW | DIRECTORY on Linux
    if (!handle.IsInvalid) {
        if (!windows) return handle;
        var data = new byte[8]; // FILE_ATTRIBUTE_TAG_INFO
        if (GetFileInformationByHandleEx(handle, 9, data, 8) && (BitConverter.ToUInt32(data) & 0x410) == (file ? 0u : 0x10u))
            return handle; // Directory (or the requested ordinary file), with no reparse point.
    }
    handle.Dispose();
    throw new System.IO.IOException("cannot open ordinary directory");
}
public static string Identity(SafeHandle handle, bool windows) {
    var data = new byte[windows ? 24 : 256]; // FILE_ID_INFO or Linux statx
    if (windows && GetFileInformationByHandleEx(handle, 18, data, 24)) return Convert.ToHexString(data);
    if (!windows && statx(handle, "", 0x1000, 0x100, data) == 0 && (BitConverter.ToUInt32(data) & 0x100) != 0)
        return Convert.ToHexString(data, 136, 8) + Convert.ToHexString(data, 32, 8); // device and inode
    throw new System.IO.IOException("cannot identify directory");
}
[StructLayout(LayoutKind.Sequential)] private struct SecurityAttributes {
    internal int Length;
    internal IntPtr Descriptor;
    internal int Inherit;
}
[DllImport("kernel32", EntryPoint = "CreateFileW", CharSet = CharSet.Unicode)] private static extern Microsoft.Win32.SafeHandles.SafeFileHandle CreateHeld(
    string path, uint access, uint share, ref SecurityAttributes security, uint disposition, uint flags, IntPtr template);
public static string Resolve(string path, bool windows) {
    if (!windows) {
        IntPtr resolved = realpath(path, IntPtr.Zero);
        if (resolved == IntPtr.Zero) throw new System.IO.IOException("realpath failed");
        try { return Marshal.PtrToStringUTF8(resolved); }
        finally { free(resolved); }
    }
    using (var file = CreateFile(path, 0, 7, IntPtr.Zero, 3, 0x02000000, IntPtr.Zero)) { // OPEN_EXISTING, BACKUP_SEMANTICS
        var resolved = new System.Text.StringBuilder(32768);
        uint length = file.IsInvalid ? 0 : GetFinalPathNameByHandle(file, resolved, (uint)resolved.Capacity, 0);
        if (resolved.ToString().StartsWith(@"\\?\UNC\", StringComparison.OrdinalIgnoreCase))
            throw new UnauthorizedAccessException("receipt paths must be on a local drive");
        if (length < 7 || length >= resolved.Capacity || resolved[5] != ':' || resolved[6] != '\\')
            throw new System.IO.IOException("cannot resolve a local drive path");
        return resolved.ToString(4, (int)length - 4); // Strip the Win32 extended path prefix.
    }
}
public static Microsoft.Win32.SafeHandles.SafeFileHandle CreatePrivate(string path, byte[] descriptor, bool windows, SafeHandle parent) {
    // Returns a reference to the created object. Windows: from the creating call itself, so no name is opened again to learn what was made.
    // POSIX has no such call: the directory is made and then opened through the held parent, and only when the OS shows that parent as this principal's alone to write, so nothing else can put another object at the name in between. Otherwise nothing is made.
    if (!windows) {
        var data = new byte[256]; // statx of the held parent, asked for type, mode and owner: the owner is at byte 20, the mode at byte 28.
        if (statx(parent, "", 0x1000, 0xb, data) == 0 && BitConverter.ToUInt32(data, 20) == geteuid() && (BitConverter.ToUInt16(data, 28) & 18) == 0 && mkdirat(parent, System.IO.Path.GetFileName(path), 448) == 0)
            return new Microsoft.Win32.SafeHandles.SafeFileHandle(new IntPtr(openat(parent, System.IO.Path.GetFileName(path), 0xb0000)), true); // 0700, then CLOEXEC | NOFOLLOW | DIRECTORY
    } else { // A null descriptor inherits the protected owner-only DACL of the run directory.
        var pinned = GCHandle.Alloc(descriptor ?? new byte[1], GCHandleType.Pinned);
        try {
            var security = new SecurityAttributes { Length = Marshal.SizeOf<SecurityAttributes>(), Descriptor = descriptor == null ? IntPtr.Zero : pinned.AddrOfPinnedObject() };
            var made = CreateHeld(path, 0x80, 7, ref security, 1, 0x03200010, IntPtr.Zero); // CREATE_NEW of a directory: FILE_ATTRIBUTE_DIRECTORY with backup and POSIX semantics
            if (!made.IsInvalid) return made;
        } finally { pinned.Free(); }
    }
    throw new System.IO.IOException("private directory creation failed");
}
'@
    }
}

function Giu-ParserFixture { param([string]$Point, [int]$ProcessId = $PID)
    $pipe = $env:TL_PACKET_PARSER_HOLD
    if ($pipe -cnotmatch "^wp1663-[a-f0-9]{32}-$Point$") { return }
    $client = [IO.Pipes.NamedPipeClientStream]::new('.', $pipe, [IO.Pipes.PipeDirection]::InOut, [IO.Pipes.PipeOptions]::Asynchronous)
    try {
        $client.Connect(2000)
        $identity = [BitConverter]::GetBytes($ProcessId)
        $client.Write($identity, 0, $identity.Length)
        $client.Flush()
        $read = $client.ReadAsync([byte[]]::new(1), 0, 1)
        if (-not $read.Wait(30000) -or $read.Result -ne 1) { try { $client.WriteByte(0x45) } catch {}; throw 'fixture hold ended without release' } # 'E': self-expiry; revocation closes silently.
    } finally { $client.Dispose() }
}

function Kiem-HanParser {
    if ([Diagnostics.Stopwatch]::GetTimestamp() -ge $Deadline) { throw [TimeoutException]::new() }
}

function Mo-ThuMucParser { param($Path, $Identity, [switch]$Pin)
    $handle = [ParserGate.PacketLoopPath]::Directory($Path, $IsWindows, $(if ($Pin) { 0x81 } else { 0 }), $false)
    try {
        $id = [ParserGate.PacketLoopPath]::Identity($handle, $IsWindows)
        $comparison = if ($IsWindows) { [StringComparison]::OrdinalIgnoreCase } else { [StringComparison]::Ordinal }
        if (($Identity -and $id -cne $Identity) -or ($Pin -and
            -not [string]::Equals([ParserGate.PacketLoopPath]::Resolve($Path, $IsWindows), $Path, $comparison))) {
            throw "định danh thư mục đã đổi: $Path"
        }
        @{ handle = $handle; id = $id; path = $(if ($IsWindows) { $Path } else { "/proc/self/fd/$($handle.DangerousGetHandle())" }) }
    } catch { $handle.Dispose(); throw }
}

function ChuanBi-Parser { param($Goc, $Leaf, $Deadline, $Region)
    Kiem-HanParser
    $pathComparison = if ($IsWindows) { [StringComparison]::OrdinalIgnoreCase } else { [StringComparison]::Ordinal }
    $temp = [IO.Path]::GetFullPath([IO.Path]::GetTempPath())
    $checkout = [IO.Path]::GetFullPath($Goc)
    if ((Trong-Checkout $temp $checkout) -or ($IsWindows -and $temp -notmatch '^[a-z]:\\')) { throw [UnauthorizedAccessException]::new('thư mục tạm parser phải nằm ngoài checkout, trên ổ cục bộ') }
    $root = DuongDan-That $checkout
    $parent = DuongDan-That $temp
    if (Trong-Checkout $parent $root) { throw [UnauthorizedAccessException]::new('đích tạm parser phải nằm ngoài checkout') }
    $candidate = [IO.Path]::Combine($parent, $Leaf)
    $over = Mo-ThuMucParser $parent ($Region ?? 'chưa được cấp') # The region the accepted claim named, proven by object ID and held from before the creation until the run's own reference is proven: the run directory is made in that very object (POSIX: through this held reference) or not at all. Without a granted region nothing matches, and nothing is made.
    $made = try { Tao-ThuMucParser $candidate $over.handle } catch { $over.handle.Dispose(); throw } # Held from the creating call until the run's own reference has proven to be that very object.
    try {
        $actual = DuongDan-That $candidate
        if (-not [string]::Equals($actual, $candidate, $pathComparison) -or (Trong-Checkout $actual $root)) { throw [UnauthorizedAccessException]::new('đích biên nhận parser đã đổi') }
        Kiem-HanParser
        $dir = Mo-ThuMucParser $actual ([ParserGate.PacketLoopPath]::Identity($made, $IsWindows))
    } finally { $made.Dispose(); $over.handle.Dispose() }
    @{ leaf = $Leaf; root = $root; directory = $actual; identity = $dir.id; owner = $dir }
}

function Vang-TenParser { param($Path) # Only a definite lookup miss is absence. Access, sharing and pending-delete errors are inconclusive.
    try { $null = [IO.File]::GetAttributes($Path); $false } catch [IO.FileNotFoundException], [IO.DirectoryNotFoundException] { $true } catch { $false }
}
function Goi-RunnerParser { param($Request, [int]$Ms = 15000) # One bounded request to the launcher over its channel. A late or missing reply is a failure, never a wait. One absolute deadline covers the write and every read: an older reply never re-arms it.
    $c = $script:ParserChannel; $Request.seq = ++$c.seq; $line = [Text.Encoding]::UTF8.GetBytes(($Request | ConvertTo-Json -Compress) + "`n")
    $until = [Diagnostics.Stopwatch]::GetTimestamp() + [long]($Ms * ([Diagnostics.Stopwatch]::Frequency / 1000.0))
    $left = { [int][math]::Max(0, [math]::Floor(($until - [Diagnostics.Stopwatch]::GetTimestamp()) * 1000 / [Diagnostics.Stopwatch]::Frequency)) }
    if (-not ($c.stream.WriteAsync($line, 0, $line.Length).Wait((& $left)) -and $c.stream.FlushAsync().Wait((& $left)))) { throw "launcher không nhận '$($Request.op)' trong $Ms ms" }
    do {
        if (-not $c.pending) { $c.pending = $c.reader.ReadLineAsync() }
        if (-not $c.pending.Wait((& $left))) { throw "launcher không trả lời '$($Request.op)' trong $Ms ms" }
        $reply = "$($c.pending.Result)" | ConvertFrom-Json -AsHashtable; $c.pending = $null
    } while ($reply -and $reply['seq'] -ne $Request.seq) # An older reply is dropped, never used.
    if (-not $reply -or $reply['error']) { throw "launcher từ chối '$($Request.op)': $(if ($reply) { $reply.error } else { 'kênh đã đóng' })" } else { $reply }
}
function Nhan-BackendParser { # Admission inside the run, before any effect of it: claim the launcher's single grant, then let the OS confirm principal and time. Returns the grant, whose region the worker must prove before it makes anything; or the text that says why this run may not act.
    try {
        $name, $nonce = $ParserGrant -split '\|'; $me = "$PID" # WSL2: the run UID plus the PID and mount namespaces the provisioner created for this run.
        if ($IsWindows) { $stream = [IO.Pipes.NamedPipeServerStream]::new($name, 'InOut', 1, 'Message', 'Asynchronous') # This process runs lowered and cannot write to an object the launcher makes: it serves the one instance of the pipe under the name the launcher chose, the launcher connects and asks the OS which process serves the end it reached.
            if (-not $stream.WaitForConnectionAsync().Wait(5000)) { throw 'launcher không nối vào kênh trong 5000 ms' } } else {
            $socket = [Net.Sockets.Socket]::new('Unix', 'Stream', 'Unspecified'); $socket.Connect([Net.Sockets.UnixDomainSocketEndPoint]::new($name)); $stream = [Net.Sockets.NetworkStream]::new($socket, $true)
            $me = ((([IO.File]::ReadAllLines('/proc/self/status') -match '^Uid:')[0] -split '\s+')[1], [IO.FileInfo]::new('/proc/self/ns/pid').LinkTarget, [IO.FileInfo]::new('/proc/self/ns/mnt').LinkTarget) -join '|' }
        $script:ParserChannel = @{ stream = $stream; reader = [IO.StreamReader]::new($stream); seq = 0; pending = $null }; $grant = Goi-RunnerParser @{ op = 'hello'; nonce = $nonce } # The launcher starts and measures its roles only once it has accepted this claim, and answers when they are ready. The grant names the object the launcher created and holds for this run by its ID, not by volume prefix or name; WSL2 also learns the provisioner's own stage path here.
        if ($grant.principal -cne $me) { "grant thuộc principal khác: $($grant.principal) ≠ $me" }
        elseif ([Diagnostics.Stopwatch]::GetTimestamp() / [Diagnostics.Stopwatch]::Frequency -ge $grant.expires) { 'grant đã hết hạn' } else { $grant }
    } catch { "không nhận được grant của launcher: $($_.Exception.Message)" }
}

function Giu-CayParser { param($Process, $Job)
    $handle = $Process.SafeHandle
    if ($Job -and -not [ParserGate.PacketLoopPath]::AssignProcessToJobObject($Job, $handle)) {
        throw 'không gắn được tiến trình vào Job Object'
    }
    @{ worker_pid = $Process.Id; worker_created_utc = $Process.StartTime.ToUniversalTime().ToString('o') }
}

function Dem-CayParser { param($Process, $Job)
    if ($Job -or -not $IsWindows) { [ParserGate.PacketLoopPath]::Active($Job, $Process.Id) } else { 0 }
}

function Dung-CayParser { param($Process, $Job, $CleanupMs, $Trace, $Marker, $ConMs)
    $sent = $true
    try {
        if ($Job -and $ConMs -and $Process.HasExited) {
            while ((Dem-CayParser $Process $Job) -gt 0 -and ($con = & $ConMs) -gt 0) {
                [Threading.Thread]::Sleep([math]::Min(10, $con))
            }
        }
        if (-not $Process.HasExited -or (Dem-CayParser $Process $Job) -ne 0) {
            $Trace.stop_requested_tick = [Diagnostics.Stopwatch]::GetTimestamp()
            $limit = & $CleanupMs
            if ($Marker -and -not $Process.HasExited) {
                $Trace.stop_action = 'reap_owned_descendants'
                $Process.StandardInput.Write('!')
            } elseif ($Job -or (-not $IsWindows -and -not $Process.HasExited -and
                [ParserGate.PacketLoopPath]::getpgid($Process.Id) -eq $Process.Id)) {
                $Trace.stop_action = if ($Job) { 'terminate_job' } else { 'kill_process_group' }
                $sent = [ParserGate.PacketLoopPath]::Stop($Job, $Process.Id)
            } elseif (-not $Process.HasExited) {
                $Trace.stop_action = 'kill_before_isolation'
                $Process.Kill()
            }
            $null = $Process.WaitForExit([math]::Min($limit, (& $CleanupMs)))
            while ($sent -and (Dem-CayParser $Process $Job) -gt 0 -and (& $CleanupMs) -gt 0) { [Threading.Thread]::Sleep(1) }
        }
        if ($Process.HasExited -and (Dem-CayParser $Process $Job) -eq 0 -and (-not $Marker -or [IO.File]::Exists($Marker))) {
            $Trace.stopped = $true; $Trace.stop_observed_tick = [Diagnostics.Stopwatch]::GetTimestamp()
        }
        if (-not $Trace['stopped']) { $Trace.cleanup_reason = if ($sent) { 'preparation_cleanup_unconfirmed' } else { 'preparation_cleanup_failed' } } # Confirmed stop wins.
    } catch { $Trace.cleanup_reason = 'preparation_cleanup_unconfirmed'; $Trace.cleanup_error = $_.Exception.Message }
}

function Chay-WorkerParser { param($Path, $Leaf, $CleanupMs, $Trace, $Region)
    $task = $pending = $null
    $state = [hashtable]::Synchronized(@{ canceled = $false; owned = $null; result = $null })
    $deadline = $Trace.start_tick + [long]($Trace.budget_ms * ([Diagnostics.Stopwatch]::Frequency / 1000.0))
    $Trace.reason = 'receipt_location_error'
    try {
        Kiem-HanParser
        $common = 'Nap-ParserNative', 'Kiem-HanParser', 'Mo-ThuMucParser', 'Giu-ParserFixture'
        $worker = $common + 'ChuanBi-Parser', 'Trong-Checkout', 'DuongDan-That', 'Tao-ThuMucParser' # The bounded worker only prepares the run directory. Removing a stage belongs to the launcher's custodian, by held object and never by name.
        $source = { param($Names) (Get-Item -LiteralPath ($Names | ForEach-Object { "function:$_" })).ScriptBlock.Ast.Extent.Text -join "`n" }
        $work = (& $source $worker) + "`n" + @'
$ErrorActionPreference = 'Stop'
if (-not ($line = [Console]::ReadLine())) { exit 2 }
$request = $line | ConvertFrom-Json -AsHashtable
Nap-ParserNative
if (-not $IsWindows -and [ParserGate.PacketLoopPath]::setsid() -ne $PID) { exit 2 }
$result = try {
    Giu-ParserFixture 'handshake'
    ChuanBi-Parser $request.path $request.arg $request.deadline $request.region
}
catch [TimeoutException] { @{ reason = 'preparation_timeout' } }
catch [UnauthorizedAccessException] { @{ reason = 'receipt_location'; error = $_.Exception.Message } }
catch { @{ reason = 'receipt_location_error'; error = $_.Exception.Message } }
$owner = $result['owner']
$result.Remove('owner')
[Console]::WriteLine(($result | ConvertTo-Json -Compress))
if ($owner) { try { $null = [Console]::ReadLine() } finally { $owner.handle.Dispose() } }
'@
        $request = @{ path = $Path; arg = $Leaf; deadline = $deadline; region = $Region } | ConvertTo-Json -Compress
        $task = [powershell]::Create().AddScript({
            param($State, $Leaf, $Deadline, $Program, $Request, $Source)
            [Threading.Thread]::CurrentThread.IsBackground = $true
            $ErrorActionPreference = 'Stop'
            . ([scriptblock]::Create($Source))
            Giu-ParserFixture 'initialize'
            Nap-ParserNative
            $job = if ($IsWindows) { [ParserGate.PacketLoopPath]::NewJob() }
            $State.initialized_tick = [Diagnostics.Stopwatch]::GetTimestamp()
            $process = $location = $null
            $handedOff = $false
            try {
                $State.launch_tick = [Diagnostics.Stopwatch]::GetTimestamp()
                Kiem-HanParser
                $boot = @'
[Console]::InputEncoding = [Console]::OutputEncoding = [Text.Encoding]::UTF8
. ([scriptblock]::Create([Text.Encoding]::Unicode.GetString([Convert]::FromBase64String([Console]::ReadLine()))))
'@ # All the source a worker gets on its command line. It fixes both encodings before anything is read, since setting one later would drop what the reader had already buffered, then takes the worker program as one line from the standard input this supervisor alone holds and runs it in its own scope. The program carries every function the worker needs, the native binding included, and as an argument it is longer than Windows lets a command line be (32,767 characters): the start itself failed. The pipe has no such limit and reaches only the process started here.
                $process = BatDau-Parser @{
                    FilePath = [Diagnostics.Process]::GetCurrentProcess().MainModule.FileName
                    WorkingDirectory = [IO.Path]::GetPathRoot([Environment]::SystemDirectory + [IO.Path]::DirectorySeparatorChar)
                    ArgumentList = @('-NoLogo', '-NoProfile', '-NonInteractive', '-EncodedCommand', [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($boot)))
                } -Isolated
                $owner = Giu-CayParser $process $job
                [Threading.Monitor]::Enter($State.SyncRoot)
                try {
                    if ($State.canceled) { return }
                    $State.owned = @{ process = $process; job = $job; info = $owner }
                    $handedOff = $true
                } finally { [Threading.Monitor]::Exit($State.SyncRoot) }
                Giu-ParserFixture 'launch' $process.Id
                $State.launched_tick = [Diagnostics.Stopwatch]::GetTimestamp()
                $process.StandardInput.AutoFlush = $true
                $null = $process.StandardError.ReadToEndAsync()
                Kiem-HanParser
                $process.StandardInput.WriteLine($Program) # The program, to the process this runspace started and owns, after the same deadline check as the request and before it. A worker that is stopped before this line has received nothing it could run.
                $process.StandardInput.WriteLine($Request)
                $State.worker_released = $true
                $result = $process.StandardOutput.ReadLine() | ConvertFrom-Json -AsHashtable
                if (-not $result) { throw 'thiếu kết quả worker' }
                if ($Leaf -and -not $result.Contains('reason')) {
                    if ($result.leaf -cne $Leaf -or [IO.Path]::GetFileName($result.directory) -cne $Leaf) { throw 'sai invocation' }
                    $location = Mo-ThuMucParser $result.directory $result.identity -Pin # Windows: nobody else may rename or delete the run directory.
                    $process.StandardInput.WriteLine('verified')
                }
                $process.WaitForExit()
                if ($process.ExitCode -ne 0) { throw "worker rc=$($process.ExitCode)" }
                Kiem-HanParser
                [Threading.Monitor]::Enter($State.SyncRoot)
                try {
                    if ($State.canceled) { return }
                    if ($location) { $result.owner = $location; $location = $null }
                    $State.result = $result
                } finally { [Threading.Monitor]::Exit($State.SyncRoot) }
            } finally {
                if ($location) { $location.handle.Dispose() }
                if (-not $handedOff) {
                    if ($job) { $job.Dispose() }
                    if ($process) { $process.StandardInput.Dispose(); $process.Dispose() } # No work was released.
                }
            }
        }).AddArgument($state).AddArgument($Leaf).AddArgument($deadline).AddArgument(
            [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($work))).AddArgument($request).AddArgument(
            (& $source ($common + 'BatDau-Parser' + 'Giu-CayParser')))
        $pending = $task.BeginInvoke()
        $ready = $pending.AsyncWaitHandle
        # No native binding is needed on this thread to decide on time.
        while (-not $pending.IsCompleted) {
            $now = [Diagnostics.Stopwatch]::GetTimestamp()
            if ($now -ge $deadline) { $Trace.decision_tick = $now; throw [TimeoutException]::new() }
            $ms = [int][math]::Floor(($deadline - $now) * 1000 / [Diagnostics.Stopwatch]::Frequency)
            if ($ms -gt 80) { $null = $ready.WaitOne([math]::Min(100, $ms - 80)) }
        }
        $Trace.decision_tick = $now = [Diagnostics.Stopwatch]::GetTimestamp() # The first preparation decision is final.
        if ($now -ge $deadline) { throw [TimeoutException]::new() }
        $null = $task.EndInvoke($pending)
        $Trace.reason = if ($state.result.Contains('reason')) { $state.result.reason } else { 'completed' }
        $Trace.error = $state.result['error']
    } catch {
        if (-not $Trace['decision_tick']) { $Trace.decision_tick = [Diagnostics.Stopwatch]::GetTimestamp() } # One tick decides the reason.
        if ($Trace.decision_tick -ge $deadline) { $Trace.reason = 'preparation_timeout' }
        $Trace.error = $_.Exception.Message
    } finally {
        if ($Trace.reason -ne 'completed') { $null = & $CleanupMs $Trace.decision_tick } # Anchor the absolute cleanup cutoff at the failed decision.
        $don = [Diagnostics.Stopwatch]::StartNew()
        [Threading.Monitor]::Enter($state.SyncRoot)
        try { $state.canceled = $true }
        finally { [Threading.Monitor]::Exit($state.SyncRoot) }
        foreach ($key in 'initialized_tick', 'launch_tick', 'launched_tick') { $Trace[$key] = [long]$state[$key] }
        $Trace.worker_released = [bool]$state['worker_released']
        if ($owned = $state.owned) {
            foreach ($key in $owned.info.Keys) { $Trace[$key] = $owned.info[$key] }
            Dung-CayParser $owned.process $owned.job $CleanupMs $Trace
            if ($owned.job) { $owned.job.Dispose() }
            $owned.process.Dispose()
        } elseif ($pending -and -not $pending.IsCompleted) {
            $Trace.stop_action = 'close_start_latch'; $Trace.supervisor_pid = $PID; $Trace.supervisor_created_utc = [Diagnostics.Process]::GetCurrentProcess().StartTime.ToUniversalTime().ToString('o')
            $Trace.cleanup_reason = 'preparation_cleanup_unconfirmed'
        }
        if ($Leaf) { Noi "  parser decision tick: $($Trace.decision_tick) $($Trace.reason)" } # Console output cannot delay the stop.
        if ($task -and (-not $pending -or $pending.IsCompleted)) { $task.Dispose() }
        elseif ($pending -and -not $state['launched_tick']) { $script:ParserStartupPending = $true }
        $Trace.cleanup_ms = $don.ElapsedMilliseconds
        $Trace.cleanup_end_tick = [Diagnostics.Stopwatch]::GetTimestamp()
    }
    if ($Trace.reason -eq 'completed') { $state.result }
    elseif ($state.result -and $state.result['owner']) { $state.result.owner.handle.Dispose() }
}

# ---- Bên gọi của sổ khỏe (R3 mục 2–3). Một nguồn thời gian; mọi lần chờ lấy phần còn lại tới hạn tuyệt đối; dọn và `tam-dung` là việc nền.
function Doc-TickNguyen { [long][Diagnostics.Stopwatch]::GetTimestamp() } # Nguồn tick nguyên duy nhất trên counter chung mà `time.perf_counter()` của runner đọc; H chỉ thay hàm này.
function Doc-Gio { (Doc-TickNguyen) / [double][Diagnostics.Stopwatch]::Frequency } # Dẫn xuất trực tiếp từ Doc-TickNguyen.
function Moc6 { param([double]$Giay) $Giay.ToString('F6', [cultureinfo]::InvariantCulture) } # Một mốc như runner ghi: 6 chữ số thập phân.
function Us6 { param($Moc) # Microgiây nguyên của một mốc: chuỗi đúng 6 chữ số thập phân, hay số hữu hạn viết lại thành chuỗi ấy. $null cho mốc thiếu, sai kiểu, NaN, vô cực hay tràn: mọi phép so mốc đi qua đây.
    if ($Moc -is [double] -or $Moc -is [int] -or $Moc -is [long]) { if ([double]::IsFinite([double]$Moc) -and $Moc -ge 0 -and $Moc -lt 1e12) { $Moc = Moc6 $Moc } else { return $null } }
    if ($Moc -is [string] -and $Moc -cmatch '^\d{1,12}\.\d{6}$') { [long]($Moc -replace '\.', '') }
}
function Tinh-CutoffDon { param([long]$At, [int]$LimitMs, [string]$HanRun, [double]$Freq = [Diagnostics.Stopwatch]::Frequency)
    # Cutoff dọn wrapper gửi đi, theo tick: min(lần thu hồi đầu + owner_cleanup_limit_ms, HanRun) (R3 mục 2 điểm 6). HanRun không đọc được thì không còn thời gian dọn nào: fail-closed.
    $cutoff = $At + [long]($LimitMs * $Freq / 1000.0)
    if ($HanRun) {
        $han = 0.0
        if (-not [double]::TryParse($HanRun, [Globalization.NumberStyles]::Float, [cultureinfo]::InvariantCulture, [ref]$han) -or -not [double]::IsFinite($han)) { return [long]$At }
        $cutoff = [math]::Min($cutoff, [long][math]::Floor($han * $Freq))
    }
    [long]$cutoff
}
function Doc-DongParser { param([string]$Text)
    # Record cấu trúc của một dòng `parser`: lệnh, token loại (kèm outcome sau ` — `), rồi từng cặp `khóa giá trị` theo thứ tự. Token loại tách khỏi mọi trường còn lại, nên mỗi giá trị được kiểm độc lập (t80, t81). Dòng không theo grammar ấy là $null; khóa trùng hay đoạn sai dạng làm `hop_le` sai.
    $t = $Text.Trim()
    if ($t -cnotmatch '^parser ([\w-]+): (.+)$') { return $null }
    $rec = [ordered]@{ lenh = $Matches[1]; loai = $null; outcome = $null; truong = [ordered]@{}; dong = $t; hop_le = $true; tick = $null }
    $body = $Matches[2]
    if ($rec.lenh -ceq 'admission' -and $body -cmatch '^backend_unqualified — (.+)$') { $rec.loai = 'backend_unqualified'; $rec.outcome = $Matches[1]; return $rec } # The refusal's message is free text.
    $parts = @($body -split '; ')
    if ($rec.lenh -ceq 'admission' -and $parts[0] -cmatch '^run \S+$') { $rec.loai = 'admission' } # The admitted line has no kind token of its own: every segment is a field.
    elseif ($parts[0] -cmatch '^([\w-]+)(?: — (.+))?$') { $rec.loai = $Matches[1]; $rec.outcome = $Matches[2]; $parts = @($parts | Select-Object -Skip 1) }
    else { $rec.hop_le = $false; return $rec }
    foreach ($part in $parts) {
        if ($part -cmatch '^(\w+) (\S+)$' -and -not $rec.truong.Contains($Matches[1])) { $rec.truong[$Matches[1]] = $Matches[2] } else { $rec.hop_le = $false }
    }
    $rec
}
function Goi-LenhParser { param([string]$Ten, [string[]]$DoiSo, [double]$HanTuyetDoi)
    # Một lệnh của runner, chờ không quá hạn tuyệt đối (R3 mục 2 điểm 7): số học nguyên, không sàn 1 giây, không Ceiling; ms == 0 thì xả non-blocking đúng một lượt rồi thoát vòng. Tới hạn thì giết không chờ và chuyển đối tượng tiến trình cho CongBo-KetQuaCaller.
    [bigint]$F = [Diagnostics.Stopwatch]::Frequency
    [bigint]$n0 = Doc-TickNguyen
    $o = [ordered]@{ ten = $Ten; doi_so = $DoiSo; tick_khoi = ([double]$n0 / [double]$F); lines = [Collections.Generic.List[object]]::new(); rc = $null; exited = $false; xa = $false
        tick_thoat = $null; tick_xa = $null; loi = $null; loi_doc = $null; giet = $false; proc = $null }
    $hUs = Us6 $HanTuyetDoi
    if ($null -eq $hUs) { $o.loi = 'deadline_invalid'; return $o }
    if (([bigint]$hUs * $F - $n0 * [bigint]1000000) -le 0) { $o.loi = 'deadline_before_start'; return $o }
    $si = [Diagnostics.ProcessStartInfo]::new($py.Interpreter)
    foreach ($a in @('-I', '-B', '.claude/dev/packet_loop_parser_runner.py') + $DoiSo) { $si.ArgumentList.Add([string]$a) }
    $si.WorkingDirectory = $Goc; $si.UseShellExecute = $false
    $si.RedirectStandardOutput = $true; $si.RedirectStandardError = $true
    $si.StandardOutputEncoding = [Text.UTF8Encoding]::new($false); $si.StandardErrorEncoding = [Text.UTF8Encoding]::new($false)
    try { $p = [Diagnostics.Process]::Start($si) } catch { $o.loi = $_.Exception.Message; return $o }
    try {
        $readers = $p.StandardOutput, $p.StandardError; $names = 'out', 'err'
        $pending = [object[]]@($readers[0].ReadLineAsync(), $readers[1].ReadLineAsync()); $open = [bool[]]@($true, $true)
        while ($true) {
            $moved = $false
            for ($i = 0; $i -lt 2; $i++) {
                if ($open[$i] -and $pending[$i].IsCompleted) {
                    $moved = $true; $errDoc = $null; $line = $null
                    try {
                        $line = $pending[$i].GetAwaiter().GetResult()
                        if ($null -ne $line) { $o.lines.Add([pscustomobject]@{ luong = $names[$i]; text = $line; tick = (Doc-Gio) }); $pending[$i] = $readers[$i].ReadLineAsync() }
                    } catch { $errDoc = $_.Exception }
                    if ($null -ne $errDoc) { $o.loi_doc = "$($o.loi_doc) read_$($names[$i]): $($errDoc.Message)".Trim(); $open[$i] = $false }
                    elseif ($null -eq $line) { $open[$i] = $false }
                }
            }
            if (-not $o.exited -and $p.HasExited) { $o.tick_thoat = Doc-Gio; $o.exited = $true; $o.rc = try { $p.ExitCode } catch { $null } }
            if ($o.exited -and -not ($open[0] -or $open[1])) { if (-not $o.loi_doc) { $o.tick_xa = Doc-Gio; $o.xa = $true }; break }
            [bigint]$phanCon = [bigint]$hUs * $F - [bigint](Doc-TickNguyen) * [bigint]1000000
            if ($phanCon -le 0) { break }
            [bigint]$msBig = [bigint]::Divide($phanCon, [bigint]1000 * $F)
            if ($msBig -eq 0) { break }
            if ($moved) { continue }
            $ms = if ($msBig -gt 50) { 50 } else { [int]$msBig }
            $live = [Threading.Tasks.Task[]]@(for ($i = 0; $i -lt 2; $i++) { if ($open[$i]) { $pending[$i] } })
            if ($live.Count) { $null = [Threading.Tasks.Task]::WaitAny($live, $ms) } else { $null = $p.WaitForExit($ms) }
        }
    } finally {
        if ($o.xa) { $p.Dispose() }
        else { $o.giet = $true; try { $p.Kill($true) } catch { try { $p.Kill() } catch { } }; $o.proc = $p } # Requested, not awaited.
    }
    $o
}
function Goi-NenParser { param([string]$Ten, [string[]]$DoiSo)
    # Việc nền (R3 mục 2 điểm 7, mục 3 bước 7): khởi rồi không chờ. Kết quả vào nhật ký riêng và không đổi phán quyết đã in.
    if ([WildcardPattern]::ContainsWildcardCharacters($py.Interpreter)) { return 'khong-khoi: wildcard trong đường dẫn Python' }
    $log = Join-Path $NhatKy ((('packet-loop ' + $Ten) -replace '[^\w\.-]', '_') + '.out')
    try {
        $null = Start-Process -FilePath $py.Interpreter -ArgumentList (@('-I', '-B', '.claude/dev/packet_loop_parser_runner.py') + $DoiSo) -WorkingDirectory $Goc -NoNewWindow -PassThru `
            -RedirectStandardOutput $log -RedirectStandardError ([IO.Path]::ChangeExtension($log, '.err')) -ErrorAction Stop
        "khoi-nen $log"
    } catch { "khong-khoi: $($_.Exception.Message)" }
}
function Bang-NguyenVan { param([string]$A, [string]$B) [string]::Equals($A, $B, [StringComparison]::Ordinal) }
function Tim-DongParser { param([string[]]$Ra, [string]$Loai) # Vị trí mọi dòng tự xưng `parser <loại>:`, sau khi bỏ mọi ký tự ngoài ASCII in được, nên ký tự ẩn hay khoảng trắng chen trước hoặc trong từ khóa không giấu được nó: dòng ấy là dòng thừa, không phải dòng lạ (Y2).
    for ($i = 0; $i -lt $Ra.Count; $i++) { if ([regex]::Replace($Ra[$i], '[^\x21-\x7E]', '').StartsWith("parser${Loai}:", [StringComparison]::Ordinal)) { $i } }
}
function Kiem-SettlingParser { param([string]$Dong, [string]$C, [string]$D, [string]$Run) # Dòng settling nguyên văn, đúng như runner in: hai dấu cách, bảy trường theo thứ tự, không ký tự nào khác; C, D và run là của lượt này (Y2).
    $moc = '[0-9]{1,12}\.[0-9]{6}'
    $m = [regex]::Match($Dong, "\A  parser profile: settling — (?:published|recovered|idle); C ($moc); D ($moc); run ([0-9a-f]{32}); ban_giao \S+; H $moc; quyet_luc $moc\z")
    $m.Success -and (Bang-NguyenVan $m.Groups[1].Value $C) -and (Bang-NguyenVan $m.Groups[2].Value $D) -and (Bang-NguyenVan $m.Groups[3].Value $Run)
}
function Kiem-BanGiaoParser { param($O, $St, [string]$Run)
    # Bước giữa `run` và `confirm` (Y2): W kiểm chính các byte được giao, theo giá trị; W không mở tên nào. Trả lý do lệch đầu tiên, hoặc $null.
    # Dòng `ban-giao` mang thứ vai keeper trả lời lúc niêm; trường `ban_giao` của dòng settling mang thứ vai observer đọc và thư mục launcher tạo, và được `chot` dựng lại dưới khóa. Run còn nằm trong chính các byte.
    # So nguyên văn, từng ký tự, kể cả hai dấu cách đầu dòng và cuối dòng: -ceq/-cne của PowerShell so theo văn hóa và bỏ qua ký tự ẩn như U+200B. Mỗi trường còn phải đúng dạng chữ số trước khi so.
    $bang = ${function:Bang-NguyenVan}; $khai = [string]$St.truong['ban_giao']; $loai = [string]$St.outcome
    $ra = @($O.lines | Where-Object { $_.luong -eq 'out' } | ForEach-Object { $_.text })
    $viTri = @(Tim-DongParser $ra 'ban-giao')
    if ((& $bang $loai 'recovered') -or (& $bang $loai 'idle')) { if (-not (& $bang $khai 'khong') -or $viTri.Count) { return 'ban_giao_thua' }; return $null }
    if (-not (& $bang $loai 'published')) { return 'ban_giao_dang' }
    if ($viTri.Count -ne 1) { return 'ban_giao_thieu' }
    $id = '(?:[0-9A-F]{32}|[0-9A-F]{48})'
    $m = [regex]::Match($ra[$viTri[0]], "\A  parser ban-giao: published; run ([0-9a-f]{32}); id ($id); parent ($id); bytes ([0-9]{1,9}); sha256 ([0-9a-f]{64}); hex ((?:[0-9a-f]{2})+)\z")
    $k = [regex]::Match($khai, "\A($id):($id):([0-9]{1,9}):([0-9a-f]{64})\z")
    $sau = @(for ($i = 0; $i -lt $ra.Count; $i++) { if (& $bang $ra[$i] $St.nguyen) { $i } })
    if (-not $m.Success -or -not $k.Success -or $sau.Count -ne 1 -or $viTri[0] -gt $sau[0]) { return 'ban_giao_dang' }
    if (-not (& $bang $m.Groups[1].Value $Run)) { return 'ban_giao_run' }
    if (-not (& $bang $m.Groups[2].Value $k.Groups[1].Value)) { return 'ban_giao_id' }
    if (-not (& $bang $m.Groups[3].Value $k.Groups[2].Value)) { return 'ban_giao_parent' }
    $byte = [Convert]::FromHexString($m.Groups[6].Value); $dai = "$($byte.Length)"
    if (-not (& $bang $dai $m.Groups[4].Value) -or -not (& $bang $dai $k.Groups[3].Value)) { return 'ban_giao_bytes' }
    $sha = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($byte)).ToLowerInvariant()
    if (-not (& $bang $sha $m.Groups[5].Value) -or -not (& $bang $sha $k.Groups[4].Value)) { return 'ban_giao_sha256' }
    # UTF-8 giải nghiêm trước (JsonDocument đọc thẳng byte thì bỏ qua BOM và nhận byte hỏng trong chuỗi); bộ đọc JSON từ chối NaN và Infinity; tên đã giải ký tự thoát trước khi đếm, nên `run_id` viết kiểu nào cũng tính.
    try {
        $doc = [Text.Json.JsonDocument]::Parse([Text.UTF8Encoding]::new($false, $true).GetString($byte))
        try { $ten = @($doc.RootElement.EnumerateObject() | Where-Object { [string]::Equals($_.Name, 'run_id', [StringComparison]::Ordinal) }); $trong = if ($ten.Count -eq 1 -and $ten[0].Value.ValueKind -eq 'String') { $ten[0].Value.GetString() } }
        finally { $doc.Dispose() }
    } catch { $trong = $null }
    if ($null -eq $trong -or -not (& $bang $trong $Run)) { return 'ban_giao_run_trong' }
    $null
}
function Chay-ChuoiParser { param([double]$HanGiayRun, [string[]]$Them = @())
    <#
      R3 mục 3. W định C tuyệt đối và run trước khi khởi runner, truyền nguyên giá trị, không truyền D. Quan sát mọi dòng trước H, dựng
      biên nhận chỉ sau khi lệnh đã thoát và xả xong, rồi gọi `ket` đúng một lần. Trước `ket`: lỗi nào cũng ĐỎ, `tam-dung` chạy nền nếu
      `run` đã được nhận và chưa tự báo `khong-khoe`. Sau `ket`: chỉ ĐẠT hay KHÔNG ĐO ĐƯỢC, không `tam-dung`; sổ quyết admission kế.
    #>
    $C = (Doc-Gio) + $HanGiayRun
    $kq = [ordered]@{ C = (Moc6 $C); run = (-join ([Security.Cryptography.RandomNumberGenerator]::GetBytes(16) | ForEach-Object { $_.ToString('x2') }))
        trang_thai = 'ĐỎ'; ly_do = $null; han = $C; H = $null; ket = $false; goi = [Collections.Generic.List[string]]::new()
        nen = [Collections.Generic.List[string]]::new(); nhat_ky = [Collections.Generic.List[string]]::new(); dong = [Collections.Generic.List[string]]::new()
        chua_xa = [Collections.Generic.List[object]]::new() }
    $Cs = $kq.C; $run = $kq.run; $Cu = Us6 $Cs
    $goi = { param([string]$ten, [string[]]$doiSo, [double]$han)
        $kq.goi.Add($ten)
        $o = Goi-LenhParser $ten $doiSo $han
        $kq.nhat_ky.Add("tick $(Moc6 $o.tick_khoi) $ten khởi; hạn $(Moc6 $han)")
        foreach ($l in $o.lines) { $kq.nhat_ky.Add("tick $(Moc6 $l.tick) $ten đọc $($l.luong): $($l.text)"); $kq.dong.Add($l.text) }
        if ($o.exited) { $kq.nhat_ky.Add("tick $(Moc6 $o.tick_thoat) $ten thoát rc=$($o.rc)") }
        if ($o.xa) { $kq.nhat_ky.Add("tick $(Moc6 $o.tick_xa) $ten xả xong") }
        if ($o.loi) { $kq.nhat_ky.Add("$ten không khởi: $($o.loi)") }
        if ($o['loi_doc']) { $kq.nhat_ky.Add("$ten lỗi đọc luồng: $($o.loi_doc)") }
        if ($o.giet) {
            $tGiet = Moc6 (Doc-Gio)
            $kq.nhat_ky.Add("tick $tGiet $ten tới hạn: đã yêu cầu dừng cây; kiểm đã giết là việc nền")
            if ($null -ne $o['proc']) {
                $procId = try { $o.proc.Id } catch { $null }
                $kq.chua_xa.Add([pscustomobject]@{ proc = $o.proc; pid = $procId; tick = $tGiet })
            }
        }
        $o
    }
    $mot = { param($o, [string]$lenh) # Đúng một dòng `parser <lenh>:` trên stdout của lệnh, kèm tick đọc. Thiếu hay nhiều hơn một: $null.
        $hit = @($o.lines | Where-Object { $_.luong -eq 'out' -and $_.text -cmatch "^\s*parser $lenh`: " })
        if ($hit.Count -eq 1) { $rec = Doc-DongParser $hit[0].text; if ($rec) { $rec.tick = $hit[0].tick; $rec.nguyen = $hit[0].text; $rec } }
    }
    $xong = { param($o, [long]$Han) $o.exited -and $null -ne $o.rc -and $o.rc -eq 0 -and $o.xa -and (Us6 (Moc6 $o.tick_xa)) -lt $Han } # rc 0, thoát và xả xong, trước hạn.
    $kipDong = { param($rec, [long]$Han) $rec -and $rec.hop_le -and (Us6 (Moc6 $rec.tick)) -lt $Han }
    $do = { param([string]$why, [bool]$tam)
        $kq.trang_thai = 'ĐỎ'; $kq.ly_do = $why
        $kq.nhat_ky.Add("tick $(Moc6 (Doc-Gio)) phán quyết ĐỎ — $why")
        if ($tam) { $kq.nen.Add('tam-dung') } # Chỉ ghi ý định; CongBo-KetQuaCaller khởi nền sau khi in phán quyết.
        $kq
    }
    $phieu = { param($o, $rec, [double]$dung, [long]$Hu) # Biên nhận của một lệnh (bảng mốc W-receipt): dựng sau khi thấy thoát và xả xong.
        [ordered]@{ rc = [int]$o.rc; xa = $true; dong = $rec.dong; tick_doc = (Moc6 $rec.tick); tick_thoat = (Moc6 $o.tick_thoat); tick_xa = (Moc6 $o.tick_xa)
            tick_dung = (Moc6 $dung); con_ms = [long][math]::Floor(($Hu - (Us6 (Moc6 $rec.tick))) / 1000) }
    }

    # 1. run --C --run: admission, rồi settling (hay khong-khoe, hay từ chối).
    $o = & $goi 'run' (@('run', '--C', $Cs, '--run', $run) + $Them) $C
    $tu = & $mot $o 'admission'
    if ($tu -and $tu.loai -ceq 'backend_unqualified') {
        if ($o.exited -and $o.rc -eq 4 -and $o.xa -and (Us6 (Moc6 $o.tick_xa)) -lt $Cu) { $kq.trang_thai = 'KHÔNG ĐO ĐƯỢC'; $kq.ly_do = 'backend_unqualified'; return $kq }
        return (& $do 'backend_unqualified_khong_tron' $false)
    }
    if ($o.loi) { return (& $do 'run_khong_khoi' $false) } # Nothing started: nothing to suspend.
    if (-not $tu) { return (& $do 'admission_thieu' $true) } # Started, but no admission line seen in time: whether an inflight exists is unknown, so the run is suspended in the background.
    if ($tu.loai -cne 'admission') { return (& $do 'admission' $false) } # An admission refused by the runner itself: no inflight exists.
    $st = & $mot $o 'profile'
    $tam = -not ($st -and $st.loai -ceq 'khong-khoe' -and $st.truong['run'] -ceq $run) # The runner has already suspended the run itself.
    if (-not $st) { return (& $do 'settling_thieu' $tam) }
    if ($st.loai -cne 'settling') { return (& $do $(if ($st.loai -ceq 'khong-khoe' -and $st.hop_le -and @($st.truong.Keys).Count -eq 1) { 'khong_khoe' } else { 'line_kind' }) $tam) }
    $a = $tu.truong; $s = $st.truong
    $Du = Us6 $s['D']; $Hu = Us6 $s['H']; $Qu = Us6 $s['quyet_luc']; $doc = Us6 (Moc6 $st.tick)
    $fine = $tu.hop_le -and $st.hop_le -and ((@($a.Keys) -join ',') -ceq 'run,C,D,profile,approval') -and $a['run'] -ceq $run -and $a['C'] -ceq $Cs -and
        @(Tim-DongParser @($o.lines | Where-Object { $_.luong -eq 'out' } | ForEach-Object { $_.text }) 'profile').Count -eq 1 -and (Kiem-SettlingParser $st.nguyen $Cs $a['D'] $run) -and $null -ne $Du -and $null -ne $Hu -and $null -ne $Qu -and $Du -gt 0 -and
        $Hu -le ($Cu - $Du) -and ($Cu - $Du) -lt $Cu -and $Qu -le $doc -and $doc -lt $Hu # W-settle, phần của W: quyet_luc ≤ tick đọc dòng settling < H.
    if (-not $fine) { return (& $do 'settling_lech' $tam) }
    if ((Us6 (Moc6 (Doc-Gio))) -ge $Hu) { $kq.nhat_ky.Add('kiểm hai dòng xong ở H hay muộn hơn: giữ hạn C, không bảo đảm khoảng dự trữ D'); return (& $do 'H_qua_truoc_chap_nhan' $tam) }
    $Hd = [double]::Parse($s['H'], [cultureinfo]::InvariantCulture); $kq.han = $Hd; $kq.H = $s['H'] # H/D chấp nhận trước H: mọi lần chờ kế tiếp dừng ở H.
    $kq.nhat_ky.Add("tick $(Moc6 (Doc-Gio)) chấp nhận H $($s['H']), D $($s['D'])")
    if (-not (& $xong $o $Hu)) { return (& $do 'run_rc_hay_xa' $tam) }

    # 1b. Bàn giao, trước `confirm`.
    $lech = Kiem-BanGiaoParser $o $st $run
    if ($lech) { return (& $do $lech $tam) }
    $kq.nhat_ky.Add("tick $(Moc6 (Doc-Gio)) bàn giao đạt: $($s['ban_giao'])")

    # 2. confirm.
    $o2 = & $goi 'confirm' @('confirm', '--C', $Cs, '--run', $run) $Hd
    $cf = & $mot $o2 'confirm'
    if (-not (& $xong $o2 $Hu) -or -not (& $kipDong $cf $Hu)) { return (& $do 'confirm' $tam) }
    if ($cf.loai -cne 'available') { return (& $do 'line_kind' $tam) }
    $f = $cf.truong
    if ((@($f.Keys) -join ',') -cne 'run,C,H,seq,sha256,profile,approval' -or $f['run'] -cne $run -or $f['C'] -cne $Cs -or $f['H'] -cne $s['H'] -or $f['seq'] -cnotmatch '^\d{1,12}$' -or
        $f['sha256'] -cnotmatch '^[0-9a-f]{64}$' -or $f['profile'] -cne $a['profile'] -or $f['approval'] -cne $a['approval']) { return (& $do 'confirm_lech' $tam) }
    $n = [long]$f['seq']

    # 3. chot, mang các mốc đã quan sát: nguyên dòng settling và tick đọc nó.
    $moc = [ordered]@{ settling = $st.dong; tick_doc = (Moc6 $st.tick) } | ConvertTo-Json -Compress
    $mocSha = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.UTF8Encoding]::new($false).GetBytes($moc))).ToLowerInvariant()
    $o3 = & $goi 'chot' @('chot', '--C', $Cs, '--run', $run, '--seq', "$n", '--sha', $f['sha256'], '--moc', $moc) $Hd
    $ch = & $mot $o3 'chot'
    if (-not (& $xong $o3 $Hu) -or -not (& $kipDong $ch $Hu)) { return (& $do 'chot' $tam) }
    if ($ch.loai -cne 'ben') { return (& $do 'line_kind' $tam) }
    $g = $ch.truong
    if ((@($g.Keys) -join ',') -cne 'run,C,H,seq,sha256,id,moc' -or $g['run'] -cne $run -or $g['C'] -cne $Cs -or $g['H'] -cne $s['H'] -or $g['seq'] -cne "$($n + 1)" -or $g['moc'] -cne $mocSha) { return (& $do 'chot_lech' $tam) }

    # 4. bien_nhan, chỉ sau `chot đạt`.
    $dung = Doc-Gio
    $bn = [ordered]@{ run_id = $run; C = $Cs; H = $s['H']; moc = $mocSha; chot = (& $phieu $o3 $ch $dung $Hu) }
    $kq.nhat_ky.Add("tick $(Moc6 $dung) dựng bien_nhan")
    if ((Us6 (Moc6 $dung)) -ge $Hu -or $bn.chot.con_ms -le 0) { return (& $do 'bien_nhan_qua_H' $tam) }

    # 5. xac (kèm xong do runner thêm).
    $o4 = & $goi 'xac' @('xac', '--C', $Cs, '--run', $run, '--bien-nhan', ($bn | ConvertTo-Json -Compress -Depth 5)) $Hd
    $xc = & $mot $o4 'xac'
    if (-not (& $xong $o4 $Hu) -or -not (& $kipDong $xc $Hu)) { return (& $do 'xac' $tam) }
    if ($xc.loai -cne 'xong') { return (& $do 'line_kind' $tam) }
    $x = $xc.truong; $sau = Us6 $x['sau_dau']
    if ((@($x.Keys) -join ',') -cne 'run,C,H,seq,muc,xong,sau_dau' -or $x['run'] -cne $run -or $x['C'] -cne $Cs -or $x['H'] -cne $s['H'] -or
        $x['seq'] -cne "$($n + 2)" -or $x['muc'] -cne "$($n + 1)" -or $x['xong'] -cne "$($n + 3)" -or $null -eq $sau -or $sau -ge $Hu) { return (& $do 'xac_lech' $tam) }

    # 6. bien_nhan_cuoi, rồi quyết định ghi kết thúc: `ket` đúng một lần, chờ tới C.
    $dung = Doc-Gio
    $bnc = [ordered]@{ run_id = $run; C = $Cs; H = $s['H']; xac = (& $phieu $o4 $xc $dung $Hu) }
    $kq.nhat_ky.Add("tick $(Moc6 $dung) dựng bien_nhan_cuoi")
    if ((Us6 (Moc6 $dung)) -ge $Hu -or $bnc.xac.con_ms -le 0) { return (& $do 'bien_nhan_cuoi_qua_H' $tam) }
    $kq.ket = $true; $kq.han = $C
    $o5 = & $goi 'ket' @('ket', '--C', $Cs, '--run', $run, '--bien-nhan-cuoi', ($bnc | ConvertTo-Json -Compress -Depth 5)) $C

    # 7. Sau `ket`: ĐẠT hay KHÔNG ĐO ĐƯỢC; không `tam-dung`.
    $kt = & $mot $o5 'ket'
    $k = if ($kt) { $kt.truong }
    if ((& $xong $o5 $Cu) -and (& $kipDong $kt $Cu) -and $kt.loai -ceq 'dat' -and (@($k.Keys) -join ',') -ceq 'run,C,H,seq,xong' -and $k['run'] -ceq $run -and $k['C'] -ceq $Cs -and
        $k['H'] -ceq $s['H'] -and $k['seq'] -ceq "$($n + 4)" -and $k['xong'] -ceq "$($n + 3)") { $kq.trang_thai = 'ĐẠT'; $kq.ly_do = 'ket' }
    else { $kq.trang_thai = 'KHÔNG ĐO ĐƯỢC'; $kq.ly_do = 'ket chua ro; so quyet' }
    $kq.nhat_ky.Add("tick $(Moc6 (Doc-Gio)) phán quyết $($kq.trang_thai) — $($kq.ly_do)")
    $kq
}

function CongBo-KetQuaCaller { param([string]$Ten, $Kq)
    # Đường công bố duy nhất cho nhánh caller (W56 / QD-01): đóng băng scalar, in phán quyết đúng một lần, rồi mới ghi đồng bộ kill-check.log, khởi kiểm dừng nền trong host và gọi tam-dung nhiều nhất một lần.
    $run = [string]$Kq.run; $Cs = [string]$Kq.C; $H = [string]$Kq.H
    $trangThai = [string]$Kq.trang_thai; $lyDo = [string]$Kq.ly_do; $ket = [bool]$Kq.ket
    $chuaXa = @($Kq.chua_xa)
    $coTamDung = (-not $ket) -and ($Kq.nen -contains 'tam-dung') -and ($trangThai -ceq 'ĐỎ')
    $rc = switch ($trangThai) { 'ĐẠT' { 0 } 'KHÔNG ĐO ĐƯỢC' { 4 } default { 1 } }
    $mau = switch ($trangThai) { 'ĐẠT' { 'Green' } 'ĐỎ' { 'Red' } default { 'Yellow' } }
    try { Write-Host ("  {0,-42} rc={1,-4} {2} — {3}" -f $Ten, $rc, $trangThai, $lyDo) -ForegroundColor $mau } catch { } # In đúng một lần; cấm retry dù lỗi một phần.
    $killLog = Join-Path $NhatKy 'packet-loop kill-check.log'
    $killSync = [object]::new()
    foreach ($item in $chuaXa) {
        try {
            [Threading.Monitor]::Enter($killSync)
            try { [IO.File]::AppendAllText($killLog, "tick $($item.tick) run=$run pid=$($item.pid) — đã yêu cầu dừng, chưa xác nhận`n", [Text.UTF8Encoding]::new($false)) }
            finally { [Threading.Monitor]::Exit($killSync) }
        } catch { }
        try {
            $bg = [powershell]::Create().AddScript({
                param($Proc, $LogPath, $RunId, $ProcId, $Sync)
                [Threading.Thread]::CurrentThread.IsBackground = $true
                $xac = 'lỗi kiểm'
                try {
                    if ($null -ne $Proc) {
                        $het = try { $Proc.WaitForExit(1000) -and $Proc.HasExited } catch { $false }
                        $xac = if ($het) { 'đã dừng' } else { 'còn sống' }
                    }
                } catch { $xac = 'lỗi kiểm' }
                finally { try { if ($null -ne $Proc) { $Proc.Dispose() } } catch { } }
                $t = ([Diagnostics.Stopwatch]::GetTimestamp() / [double][Diagnostics.Stopwatch]::Frequency).ToString('F6', [cultureinfo]::InvariantCulture)
                [Threading.Monitor]::Enter($Sync)
                try { [IO.File]::AppendAllText($LogPath, "tick $t run=$RunId pid=$ProcId — $xac`n", [Text.UTF8Encoding]::new($false)) } catch { }
                finally { [Threading.Monitor]::Exit($Sync) }
            }).AddArgument($item.proc).AddArgument($killLog).AddArgument($run).AddArgument($item.pid).AddArgument($killSync)
            $null = $bg.BeginInvoke()
        } catch { try { if ($null -ne $item.proc) { $item.proc.Dispose() } } catch { } }
    }
    if ($coTamDung) { $Kq.nhat_ky.Add("tam-dung --run $run (nền): $(Goi-NenParser 'tam-dung' @('tam-dung', '--run', $run))") }
    $log = Join-Path $NhatKy 'packet-loop caller.log'
    try { [IO.File]::WriteAllLines($log, [string[]]$Kq.nhat_ky) } catch { $log = '' } # Tick của mọi quan sát: khởi lệnh, đọc dòng, thoát, xả, dựng biên nhận.
    $step = [pscustomobject]@{ Ten = $Ten; Rc = $rc; TrangThai = $trangThai; NhatKy = $log; Reason = $lyDo }
    foreach ($line in $Kq.dong) { if ($line -match '^  (packet-loop selftest|parser |biên nhận parser:|    \| )') { Noi $line } } # The receipt lines of the granted gate, as the launcher printed them.
    Noi "  parser caller: $trangThai — $lyDo; run $run; C $Cs; H $H"
    if ($ChiTiet -or $trangThai -ne 'ĐẠT') { foreach ($line in $Kq.nhat_ky) { Noi "      | $line" } }
    [void]$KetQua.Add($step)
    $step
}

function Chay-PacketLoop {
    param([string]$Ten, [string[]]$DoiSo, [scriptblock]$DocMs = {
        [Math]::Floor(([Diagnostics.Stopwatch]::GetTimestamp() - $startTick) * 1000 / [Diagnostics.Stopwatch]::Frequency)
    }, [string]$HanRun)
    if (-not $ParserGrant) { # Without a grant this process is only the launcher's caller. R3 mục 3: W định C và run, gọi chuỗi run → confirm → chot → xac → ket của runner, đọc dòng của từng lệnh khi dòng tới; W không đọc sổ. Sổ, không phải phán quyết này, quyết admission kế.
        $kq = Chay-ChuoiParser $HanGiay (@('-HanGiay', "$HanGiay") + @(if ($PacketLoopArtifactDir) { '-PacketLoopArtifactDir', $PacketLoopArtifactDir }) + @(if ($ChiTiet) { '-ChiTiet' }))
        $null = CongBo-KetQuaCaller $Ten $kq
        return
    }
    $startTick = [Diagnostics.Stopwatch]::GetTimestamp()
    $hanMs = $HanGiay * 1000
    $conMs = { $hanMs - (& $DocMs) }
    $r = [ordered]@{ run_id = $null; deadline_ms = $hanMs; owner_cleanup_limit_ms = 10000; artifacts = $PacketLoopArtifactDir
        stage = $null; lock_sha256 = $null; inventory_sha256 = $null; error = $null }
    $phases = 'setup', 'stager', 'child'
    foreach ($phase in $phases) {
        $r[$phase] = @{ started = $false; exited = $false; stopped = $false; drained = $false; rc = $null; stop_requested = $false
            owner_cleanup_ms = 0; disposition = $null; reason = 'not_run' }
    }

    $phase = 'setup'
    $runDir = $runOwner = $stageOwner = $location = $null
    $pathComparison = if ($IsWindows) { [StringComparison]::OrdinalIgnoreCase } else { [StringComparison]::Ordinal }
    $step = [pscustomobject]@{ Ten = $Ten; Rc = $null; TrangThai = 'ĐỎ'; NhatKy = ''; Reason = 'receipt_location' }
    $leaf = 'packet-loop-' + [guid]::NewGuid().ToString('N')
    $trace = [ordered]@{ leaf = $leaf; verified_directory = $null; start_tick = $startTick
        frequency = [Diagnostics.Stopwatch]::Frequency; budget_ms = $hanMs; reason = $null; cleanup_reason = $null
        stopped = $null; cleanup_ms = 0 }
    $r.preparation = $trace
    # One absolute cutoff C from the first revocation decision. Stop, drain and stage work end by C-3000, the last start of publication. It is confirmed by C-1000, or revoked and observed absent by C-250.
    $cleanup = @{ cutoff = $null; tick = [Diagnostics.Stopwatch]::Frequency / 1000.0; trace = $trace } # Callers shadow $trace.
    $hanRunDon = if ($PSBoundParameters.ContainsKey('HanRun')) { $HanRun } else { $script:HanRun } # R3 mục 2 điểm 6: hạn run C − D của launcher chặn cutoff gửi đi.
    $cleanupMs = { param($At, $Reserve = 3000) if ($null -eq $cleanup.cutoff) {
            $cleanup.trace.cleanup_cutoff_tick = $cleanup.cutoff = Tinh-CutoffDon ($At ?? [Diagnostics.Stopwatch]::GetTimestamp()) $r.owner_cleanup_limit_ms $hanRunDon }
        [int][math]::Max(0, [math]::Floor(($cleanup.cutoff - [Diagnostics.Stopwatch]::GetTimestamp()) / $cleanup.tick) - $Reserve) }
    try {
        $grant = Nhan-BackendParser # The single claim comes first: an unqualified runner is refused before any directory, worker, phase, stage or publication of this run exists.
        if ($grant -is [string]) { $trace.admission = $grant } else { $r.run_id = $grant['run_id']; $location = Chay-WorkerParser $Goc $leaf $cleanupMs $trace $grant.region }
        if ($location) { $runOwner = $location.owner }
        if ($trace.reason -eq 'completed') {
            $trace.verified_directory = $location.directory; $trace.directory_identity = $location.identity
            $location.stage = $grant['stage']
            $null = New-Item -ItemType Directory -Force -Path $NhatKy # The run's log directory, inside the granted region and only now: nothing of this wrapper existed there before its claim was accepted.
            if ((& $conMs) -le 0) { $trace.phase_gate = 'deadline_before_start'; $trace.phase_gate_tick = [Diagnostics.Stopwatch]::GetTimestamp() } # Keep the decision; record later exhaustion apart.
        }
        if ($trace.reason -ne 'completed' -or $trace.cleanup_reason -or $trace['phase_gate'] -or $trace['admission']) {
            $step.Reason = if ($trace.cleanup_reason -eq 'preparation_cleanup_failed') { $trace.cleanup_reason }
                elseif ($trace.reason -in 'receipt_location', 'receipt_location_error', 'preparation_timeout') { $trace.reason }
                elseif ($trace.cleanup_reason) { $trace.cleanup_reason } elseif ($trace['admission']) { 'backend_unqualified' } elseif ($trace['phase_gate']) { $trace.phase_gate } else { $trace.reason }
            if ($step.Reason -in 'preparation_timeout', 'preparation_cleanup_unconfirmed', 'deadline_before_start', 'backend_unqualified') { $step.TrangThai = 'KHÔNG ĐO ĐƯỢC' }
            throw "chuẩn bị biên nhận: $($trace['error']) $($trace['admission'])"
        }
        $root = $location.root; $runDir = $location.directory
        $r.stage = if ($location['stage']) { $r.stage_mount = $true; $location.stage } else { [IO.Path]::Combine($runDir, 'stage') } # A provisioner that mounts the stage in its own directory named that path with the grant: a stage op that fails half-way is then still looked up where it was made.
        $source = if ($PacketLoopArtifactDir) { $PacketLoopArtifactDir } else { '.' }
        if ([IO.Path]::IsPathFullyQualified($source) -and (Trong-Checkout ([IO.Path]::GetFullPath($source)) $Goc)) { $source = '.' }
        $ma = 'import json, sys; from pathlib import Path; p = Path(sys.argv[1]); print(json.dumps(dict(source=str(p.resolve()) if p.is_absolute() else None)))'
        $argsSetup = @('-I', '-S', '-B', '-c', $ma, $source)
        foreach ($phase in $phases) {
            if ($phase -ne 'setup') {
                $step = [pscustomobject]@{ Ten = $Ten; Rc = $null; TrangThai = 'ĐỎ'; NhatKy = ''; Reason = 'verification_failed' }
                (Mo-ThuMucParser $runDir $runOwner.id -Pin).handle.Dispose()
                if ($phase -eq 'child') { (Mo-ThuMucParser $r.stage $stageOwner.id -Pin).handle.Dispose() }
                else { # The provisioner creates the stage (WSL2: mounts it in its own directory), keeps it referenced and issues the identity this open must find. Windows also pins it here.
                    $issued = Goi-RunnerParser @{ op = 'stage'; path = $r.stage; parent = $runOwner.id }; if (-not $issued['identity']) { throw 'provisioner không cấp định danh stage' }
                    $held = Mo-ThuMucParser $r.stage $issued.identity -Pin
                    if ([IO.Directory]::GetFileSystemEntries($held.path)) { $held.handle.Dispose(); throw 'stage vừa tạo đã có dữ liệu lạ' }
                    $stageOwner = $held; $r.stage_identity = $held.id
                }
            }
            $argsPhase = switch ($phase) { setup { $argsSetup } stager { $argsStage + @($r.stage, '--stage-identity', $stageOwner.id) } child { $DoiSo } }
            $step = Chay-PhaParser $phase $argsPhase $r[$phase] $conMs $cleanupMs
            if ($step.TrangThai -eq 'ĐẠT' -and $phase -ne 'child') {
                $logs = $step.NhatKy, ([IO.Path]::ChangeExtension($step.NhatKy, '.err'))
                try { $out = (Get-Content -LiteralPath $logs -TotalCount 2 -ErrorAction Stop) -join "`n" }
                catch { $step.TrangThai = 'KHÔNG ĐO ĐƯỢC'; $step.Reason = 'output_unreadable'; throw }
                if ((& $conMs) -le 0) { $step.TrangThai = 'KHÔNG ĐO ĐƯỢC'; $step.Reason = 'deadline_expired'; break }
                $step.TrangThai = 'ĐỎ'; $step.Reason = 'verification_failed'
                if ($phase -eq 'setup') {
                    $data = $out | ConvertFrom-Json -AsHashtable -ErrorAction Stop
                    $path = if ($data -is [Collections.IDictionary] -and $data.Count -eq 1) { $data['source'] }
                    if ($path -isnot [string] -or -not [IO.Path]::IsPathFullyQualified($path) -or
                        (Trong-Checkout $path $root)) { throw 'cần -PacketLoopArtifactDir tuyệt đối ngoài checkout' }
                    $r.artifacts = $path
                    $argsStage = @('-B', '.claude/dev/packet_loop_markdown_stage.py', 'stage', $path) # The stage path follows once the provisioner has issued it.
                } else {
                    if ($out -cnotmatch '\AMarkdown stage verified: lock ([a-f0-9]{64}), inventory ([a-f0-9]{64}), identity ([A-F0-9]+), custody ([a-f0-9]{64})\r?\n?\z') {
                        throw 'thiếu bằng chứng xác minh stage hoặc pin'
                    }
                    $r.lock_sha256 = $Matches[1]; $r.inventory_sha256 = $Matches[2]; $r.stage_ledger = $Matches[4] # The writer's own record of every member it created: relative path, object ID and content hash.
                    if ($Matches[3] -cne $r['stage_identity']) { $r.stage_identity_error = 'stager báo đối tượng khác stage đã cấp'; throw $r.stage_identity_error } # Retain, do not clean.
                    $sealed = try { Goi-RunnerParser @{ op = 'seal'; identity = $stageOwner.id; ledger = $r.stage_ledger } } catch { $r.stage_identity_error = "provisioner không niêm được stage: $($_.Exception.Message)"; throw $r.stage_identity_error } # Write authority over the staged members ends here, before either parser start: WSL2 remounts read-only, Windows holds every member deny-write. The custodian seals only when what it finds itself, recursively, equals the writer's ledger. A request that fails or is refused marks the stage retained before any cleanup path.
                    if ($sealed['custody'] -isnot [string] -or $sealed.custody -cne 'sealed' -or $sealed['identity'] -isnot [string] -or $sealed.identity -cne $stageOwner.id -or ($sealed['members'] -isnot [long] -and $sealed['members'] -isnot [int]) -or $sealed.members -lt 1 -or $sealed['inventory'] -isnot [string] -or $sealed.inventory -cne $r.stage_ledger) { $r.stage_identity_error = 'provisioner không xác nhận đã niêm đúng stage đã cấp'; throw $r.stage_identity_error } else { $r.stage_seal = $sealed.inventory } # Only a positive answer of the right type in every field, for this very object and this very ledger, starts the child; anything else keeps the stage as it is.
                }
                $step.TrangThai = 'ĐẠT'; $step.Reason = 'completed'
            }
            if ($step.TrangThai -ne 'ĐẠT') {
                if ($phase -eq 'stager' -and $r.stager.drained -and (Get-Content -LiteralPath $step.NhatKy -TotalCount 1 -ErrorAction SilentlyContinue) -cmatch '\AMarkdown stage partial: custody ([a-f0-9]{64})\z') { $r.stage_ledger = $Matches[1] } # A stager that failed half-way still says what it did create. The custodian undoes exactly that at release when it finds nothing else, and retains everything otherwise.
                $detail = if ($phase -eq 'stager' -and $r.stager.drained -and $step.Rc -ne 0) {
                    Get-Content -LiteralPath ([IO.Path]::ChangeExtension($step.NhatKy, '.err')) -Tail 1 -ErrorAction SilentlyContinue
                }
                throw "$phase/$($step.Reason) $detail"
            }
            $r[$phase].disposition = $step.TrangThai; $r[$phase].reason = $step.Reason
        }
    } catch { $r.error = $_.Exception.Message }
    $r[$phase].disposition = $step.TrangThai; $r[$phase].reason = $step.Reason
    $r.setup_rc = $r.setup.rc; $r.stage_rc = $r.stager.rc
    $r.work_elapsed_ms = [math]::Max(0, (& $DocMs) - $trace.cleanup_ms - $r[$phase].owner_cleanup_ms)
    $trace.phases_started = @($phases | Where-Object { $r[$_].started })

    $r.cleanup = $true; $r.cleanup_status = 'removed_or_absent'
    if ($runDir) {
        try {
            $active = [bool](($r.stager, $r.child) | Where-Object { $_.started -and (-not $_.stopped -or -not $_.drained) })
            if ($active) { $r.cleanup = $false; $r.cleanup_status = 'retained_in_use' }
            elseif ($r['stage_identity_error']) { throw $r.stage_identity_error }
            if ($r.cleanup -and $stageOwner) {
                $stageTrace = $r.stage_cleanup = @{ reason = $null; start_tick = [Diagnostics.Stopwatch]::GetTimestamp(); budget_ms = & $cleanupMs } # The cutoff already holds back publication and tail.
                if ($IsWindows) { $shared = Mo-ThuMucParser $r.stage $stageOwner.id; $stageOwner.handle.Dispose(); $stageOwner = $shared } # Trade the pin for a delete-sharing reference: custody stays continuous while the launcher's keeper takes the root over and disposes what it holds. POSIX keeps holding.
                elseif ($r['stage_mount']) { $stageOwner.handle.Dispose() } # A provisioner mount cannot detach while this reference is open; the provisioner itself still holds the object.
                try { Giu-ParserFixture 'stage-cleanup' # The r19 hold at the custodian's release, inside the cleanup cutoff that is already running.
                    $released = Goi-RunnerParser @{ op = 'release'; identity = $stageOwner.id; ledger = $r['stage_ledger']; cutoff = $cleanup.cutoff / [Diagnostics.Stopwatch]::Frequency } (& $cleanupMs) # The custodian alone ends its custody, inside the one cutoff this request names and by C-3000. It removes only what it finds equal to what it sealed (or, when no seal preceded, to the ledger a failed stager left; with neither, only a truly empty stage): a mount is detached, the Windows keeper disposes those members and then the root by handle. Otherwise it refuses and everything is retained. Nothing here removes a stage by name.
                    if ($released['custody'] -isnot [string] -or $released.custody -cne 'gone' -or $released['inventory'] -cne $r['stage_seal']) { throw 'provisioner không xác nhận đã gỡ đúng inventory đã niêm' }; $stageTrace.reason = 'completed' } # What was removed is what was sealed before both parser starts (no digest on either side when no seal preceded).
                finally { $stageTrace.elapsed_ms = [math]::Floor(1000 * ([Diagnostics.Stopwatch]::GetTimestamp() - $stageTrace.start_tick) / $trace.frequency); $stageOwner.handle.Dispose() }
            }
            if ($r.cleanup -and -not (Vang-TenParser $r.stage)) { # Removal counts only once the name is observed absent, also for a stage created but never acquired, and at the provisioner's own path when it made the stage there.
                $r.cleanup = $false; $r.cleanup_status = 'retained_unconfirmed'; $r.recovery_artifact = $r.stage
                if ($step.TrangThai -ne 'ĐỎ') { $step.TrangThai = 'KHÔNG ĐO ĐƯỢC'; $step.Reason = 'cleanup_unconfirmed' }
            }
        } catch {
            $r.cleanup = $false; $r.cleanup_status = 'failed'
            $step.TrangThai = 'ĐỎ'; $step.Reason = 'cleanup_failed'
            $r.error = "$($r.error) Dọn stage: $($_.Exception.Message)"
        }
        $r.disposition = $step.TrangThai; $r.reason = $step.Reason
        try { # Publication belongs to the launcher's supervised roles: this thread sends the record with the one cutoff and waits no longer than that cutoff.
            (Mo-ThuMucParser $runDir $runOwner.id -Pin).handle.Dispose(); $left = & $cleanupMs $null 0; $data = [Convert]::ToHexString([Text.Encoding]::UTF8.GetBytes(($r | ConvertTo-Json -Depth 5 -ErrorAction Stop) + "`n"))
            $null = Goi-RunnerParser @{ op = 'publish'; data = $data; cutoff = $cleanup.cutoff / [Diagnostics.Stopwatch]::Frequency } $left # Confirmed here, announced by the launcher alone: the name and the very bytes reach the caller only after the final independent observation, while the keeper still protects them.
        } catch {
            $step.TrangThai = 'ĐỎ'; $step.Reason = 'receipt_write_failed'
            $r.error = "$($r.error) Ghi biên nhận: $($_.Exception.Message)".Trim()
        }
    } else { try { $null = Goi-RunnerParser @{ op = 'abandon'; cutoff = $cleanup.cutoff / [Diagnostics.Stopwatch]::Frequency } 2000 } catch { } } # Nothing will be published: say so, or the launcher records a silent exit. A cutoff that a failed preparation already fixed goes with it, so the launcher holds the actual exit against the same C.
    if ($stageOwner) { $stageOwner.handle.Dispose() }
    if ($runOwner) { $runOwner.handle.Dispose() }
    $step.Ten = $Ten
    $step | Add-Member -NotePropertyName Preparation -NotePropertyValue $trace
    [void]$KetQua.Add($step)
    $rcText = if ($null -eq $step.Rc -or $step.TrangThai -eq 'KHÔNG ĐO ĐƯỢC') { '-' } else { $step.Rc }
    Noi ("  {0,-42} rc={1}  {2} — {3} {4}" -f $Ten, $rcText, $step.TrangThai, $step.Reason, $r.error)
    Noi ('  parser preparation: ' + ($trace | ConvertTo-Json -Compress))
    if ($step.NhatKy -and ($ChiTiet -or $step.TrangThai -eq 'ĐỎ')) {
        Get-Content -LiteralPath $step.NhatKy, ([IO.Path]::ChangeExtension($step.NhatKy, '.err')) -Tail 40 -ErrorAction SilentlyContinue |
            ForEach-Object { Noi "      | $_" }
    }
}

# ───────────────────────────── bảng cổng ─────────────────────────────
Tieu ('cổng — mức ' + $Muc)

if (-not $ChiPacketLoop) {
Chay-Py   'cong_cu kiem-tra'        @('ops/cong_cu.py', 'kiem-tra', '--json')
Chay-Py   'cong_cu_test'            @('ops/cong_cu_test.py')
# Wrapper lease (`ops/`, ngoài write set) chọn Python THEO TÊN — `python`, rồi `python3`, rồi `py -3` — trên PATH của phiên gọi, KHÔNG
# dùng tệp Tim-Python đã chứng minh. Đo trên 9b8a420 (wrapper THẬT, bộ test giả thoát 1): `python` giả thoát 0 đầu PATH, `python3` thật
# sau nó ⇒ Tim-Python bỏ `python` và chọn `python3`, mà `lease-publish selftest` rc=0 ĐẠT, script rc=0. Hỏi CHÍNH bash ấy theo đúng
# thứ tự của wrapper, rồi đòi bằng chứng dương như Tim-Python; không chứng minh được ⇒ KHÔNG ĐO ĐƯỢC. Phần `AL_DICH` (một cổng chạy
# trước wrapper ghi vào đó) vẫn là phần đã khai CHƯA ĐÓNG ở bộ test. t33 khoá.
$PyLeaseDung = $false
if ($Bash) {
    $raL = @(& $Bash -c 'if command -v python >/dev/null 2>&1; then P=(python); elif command -v python3 >/dev/null 2>&1; then P=(python3); elif command -v py >/dev/null 2>&1; then P=(py -3); else exit 11; fi; exec "${P[@]}" -c "$1"' 'tl-lease' "import sys; print('TLPY=%d.%d.%d' % sys.version_info[:3])" 2>$null)
    $PyLeaseDung = ($LASTEXITCODE -eq 0) -and (@($raL -match '^TLPY=3[.][0-9]+[.][0-9]+$').Count -gt 0)
}
if (-not $Bash -or $PyLeaseDung) { Chay-Bash 'lease-publish selftest'  @('ops/chay_lease_publish_test.sh') }
else { Chay-Cong -Ten 'lease-publish selftest' -Tep '' -DoiSo @() -BoQua -LyDoBoQua 'Python mà wrapper chọn THEO TÊN (python → python3 → py -3) không chứng minh được là Python' }
}
Noi '  THAY BẰNG "Chuẩn bị parser packet-loop từ artifact đã ghim": fetch-ci bằng bốn artifact đã nạp trước; chạy stage production và cấp đường dẫn riêng cho selftest.'
Chay-PacketLoop 'packet-loop selftest' @('.claude/dev/packet_loop_test.py')
if (-not $ChiPacketLoop) {
# Bước `test registry` của master khai `env:` (`CI_DANG_KY_WORKERS: "2"` + sự kiện/GOC/DAU). Vắng ⇒ `doc_diff` KHÔNG ĐO ĐƯỢC ⇒ kế
# hoạch ĐỦ cho cả ba vòng đột biến, `nhanh_don_duoc` không chia mảnh — lượt PR THƯỜNG của CI giao khối việc ấy cho lượt tuần + 4 job
# mảnh, nhưng job `gate-registry` (105 phút trên 8b59185) VẪN chạy nó khi diff không đo được hoặc chạm vùng chung (`workflow_dispatch` — đường chắc
# có lượt Windows, N=1 —; PR chạm `ci.yml`, `requirements.txt`, `ops/cong_cu*`, `ops/cai_*`, tệp gốc NGOÀI bảy tài liệu `GOC_TAI_LIEU`: đo bằng `ke_hoach` THẬT ⇒
# ĐỦ ×3; `README.md`, `CHANGELOG.md` ⇒ NHẸ ×3)
# (đo trên cây merge 20ec8d5: vắng ⇒ ĐỦ ×3; env `pull_request` của chính diff PR ⇒ NHẸ ×3; `nhanh_don_duoc_test` ĐỦ > 540 s, NHẸ 2 s). Gương như lượt `pull_request` CHỈ KHI đo được diff như CI: cây SẠCH (CI đo commit, không đo cây làm việc)
# và HEAD đi TRƯỚC `origin/master`; không thì để vắng ⇒ ĐỦ (fail-closed như chính `doc_diff`). Nhánh gốc d553efa không đọc các biến.
# `git status` TIN cờ index: mục `assume-unchanged` (thẻ thường của `ls-files -v`) / `skip-worktree` (`S`) bị sửa thì status RỖNG mà
# cây làm việc KHÁC commit (đo: sửa `ops/nhanh_don_duoc.py` + `--assume-unchanged` ⇒ status rỗng ⇒ NHẸ; `.claude/settings.json` +
# `--skip-worktree` ⇒ NHẸ cho bộ SGD; không cờ ⇒ ĐỦ). Có mục mang cờ, hoặc không hỏi được git ⇒ không coi là SẠCH.
$env:CI_DANG_KY_WORKERS = '2'
$regGoc = [string](& git rev-parse --verify --quiet 'refs/remotes/origin/master^{commit}' 2>$null)
$regDau = [string](& git rev-parse --verify --quiet 'HEAD^{commit}' 2>$null)
$regBan = @(& git status --porcelain --untracked-files=all 2>$null)
$regSach = ($LASTEXITCODE -eq 0) -and ($regBan.Count -eq 0)
$regCo = @(& git ls-files -v 2>$null)
$regSach = $regSach -and ($LASTEXITCODE -eq 0) -and (@($regCo | Where-Object { $_ -cmatch '^[a-zS] ' }).Count -eq 0)
$regTruoc = if ($regGoc -and $regDau) { [string](& git rev-list --count "$regGoc..$regDau" 2>$null) } else { '' }
if ($regSach -and $regTruoc -match '^[1-9]\d*$') {
    $env:CI_DANG_KY_SU_KIEN = 'pull_request'; $env:CI_DANG_KY_GOC = $regGoc; $env:CI_DANG_KY_DAU = $regDau
} else {
    Canh 'registry test: không đo được diff như CI (cây bẩn hoặc có mục assume-unchanged/skip-worktree, thiếu origin/master, hoặc HEAD không đi trước nó) — kế hoạch ĐỦ (như lượt workflow_dispatch của CI), có thể vượt -HanGiay.'
}
Chay-Py   'registry test'           @('.claude/dev/ci_dang_ky_test.py', '--chay')

# GƯƠNG CẢ `if:` của CI, không chỉ lệnh: `ci.yml` chạy bước này với `if: runner.os != 'Windows'`
# (NỢ CÓ TÊN `don-nhanh-test-chua-chay-duoc-tren-windows`, ops/NO_KY_THUAT.md §10 — bộ test ghim
# PATH POSIX + `gh` giả `#!/bin/sh`). Chạy nó trên Windows là ĐỎ vì NỢ, không vì mã.
if ($IsWindows) {
    Noi '  KHÔNG CHẠY trên Windows (ci.yml cũng không): "don-nhanh selftest" — nợ don-nhanh-test-chua-chay-duoc-tren-windows.'
} else {
    $psExe = if ($Pwsh) { $Pwsh.Source } else { (Get-Process -Id $PID).Path }
    Chay-Cong -Ten 'don-nhanh selftest (ps1)' -Tep $psExe -Han ([math]::Min($HanGiay, 600)) `
              -DoiSo @('-NoProfile', '-File', 'scripts/don-nhanh_test.ps1')
}

if ($Muc -eq 'day-du') {
    Tieu 'cổng — phần còn lại của job gate'

    $tl = @('scripts/tl.py', 'scripts/tl_boot.py', 'scripts/gen_instructions.py',
            'scripts/tl_core/__init__.py', 'scripts/tl_core/deterministic.py',
            'scripts/tl_core/jsonio.py', 'scripts/tl_core/workflow.py',
            'scripts/tl_core/release.py', 'scripts/tl_core/live.py',
            'scripts/tl_core/zip_ingest.py', 'scripts/tl_core/ocr.py',
            'scripts/tl_core/chunking.py', 'scripts/tl_core/command_registry.py')
    Chay-Py 'py_compile'               (@('-m', 'py_compile') + $tl)
    Chay-Py 'codex credential selftest' @('.claude/dev/codex_cred_test.py')
    Chay-Py 'bien-nhan v2 selftest'     @('ops/bien_nhan_v2_test.py')
    Chay-Py 'idiom-ba-ten selftest'     @('.claude/dev/idiom_py_test.py')
    Chay-Py 'eol-policy selftest'       @('.githooks/eol_policy_test.py')
    Chay-Py 'pre-push selftest'         @('.githooks/pre_push_test.py')
    Chay-Py 'gate lifecycle selftest'   @('.claude/dev/gate_lifecycle_test.py')
    Chay-Py 'eol-policy survey'         @('.githooks/eol_policy.py', '--all', '--json')
    Chay-Py 'bundled-fragment check'    @('.github/checks/bundle_fragment_check.py', '--json')
    Chay-Py 'gen_instructions selftest' @('scripts/gen_instructions.py', '--selftest')
    Chay-Py 'command-registry unit'     @('scripts/tl_core/command_registry_test.py')
    Chay-Py 'tl selftest'               @('scripts/tl.py', '--selftest')
    Chay-Py 'workflow-audit strict'     @('scripts/tl.py', 'workflow-audit', '--strict', '--json')
    Chay-Py 'golden-test'               @('scripts/tl.py', 'golden-test', '--json')
    Chay-Py 'doc-claims-check strict'   @('scripts/tl.py', 'doc-claims-check', '--strict', '--json')
    Chay-Py 'determinism-audit strict'  @('scripts/tl.py', 'determinism-audit', '--strict', '--json')
    Chay-Py 'ci-phamvi guard'           @('.github/checks/ci_phamvi.py', '--kiem-bam')
    # `ci.yml`: `if: runner.os != 'Windows'` — nợ `ci-phamvi-test-chua-chay-duoc-tren-windows` (§20).
    if ($IsWindows) { Noi '  KHÔNG CHẠY trên Windows (ci.yml cũng không): "ci-phamvi selftest".' }
    else { Chay-Py 'ci-phamvi selftest' @('.github/checks/ci_phamvi_test.py') }
    Chay-Py 'release-check full'        @('scripts/tl.py', 'release-check', '--full', '--json')
    Chay-Py 'release-verify strict'     @('scripts/tl.py', 'release-verify', 'RELEASE_MANIFEST.json', '--strict', '--json')
    Chay-Py 'tl_boot smoke'             @('scripts/tl_boot.py', '--version')
    # Bước `lease-publish selftest (đo lại setup sau G5)` của `gate-ops` (master từ 36ee6cb) chạy THÊM lệnh này sau wrapper lease, gác
    # bằng `if test "$RUNNER_OS" = Linux` TRONG thân `run:` (không phải `if:` của bước — t6 không thấy). Gương đúng điều kiện ấy:
    # chỉ Linux; ngoài Linux in `KHÔNG CHẠY`. Bộ selftest tự đòi Ubuntu thật — Linux khác thì ĐỎ thật, không đếm là ĐẠT.
    if ($IsLinux) { Chay-Bash 'update-linux selftest' @('ops/environment/update-linux.sh', '--selftest') }
    else { Noi '  KHÔNG CHẠY ngoài Linux (ci.yml gác RUNNER_OS = Linux trong bước lease-publish): "update-linux selftest" — ops/environment/update-linux.sh --selftest.' }
    if ($IsLinux) { Chay-Bash 'don-ref selftest (chốt xoá ref)' @('ops/don_ref_chot_test.sh') }
    else { Noi '  KHÔNG CHẠY ngoài Linux (runner.os == ''Linux''): "don-ref selftest (chốt xoá ref)".' }
    # Job `gate-nhanh-manh` (8 mảnh `targeted_mutant_gate`, env `NHANH_DON_DUOC_DICH=k/8`) + `gate-nhanh-gop` (`--gop-dich manh`)
    # (master từ f7b76c3, WP748): script KHÔNG dựng mảnh + artifact mà chạy `ops/nhanh_don_duoc_test.py` TRỌN một lượt (không biến
    # `NHANH_DON_DUOC_DICH*` lẫn biến rút gọn `NHANH_DON_DUOC_CHI_TU_KIEM`/`_KHONG_DOT_BIEN` — đã xoá ở đầu script), như `cong_cu_test` thay cho mảnh + gom của `gate-cong-cu`. Lượt trọn mạnh hơn mảnh
    # targeted (mọi đột biến chạy đủ ca) và chậm hơn (> 540 s). Bước gom không có đầu vào ⇒ dòng `THAY BẰNG` ở cuối mức này.
    # `registry test` của script KHÔNG mang `CI_DANG_KY_DOT_BIEN_MANH`/`CI_DANG_KY_GOP_KQ` (đã xoá): kế hoạch của nó tự quyết
    # NHẸ/ĐỦ cho `nhanh_don_duoc_test` theo diff, nên lượt trọn ở đây là chỗ DUY NHẤT luôn chạy vòng đột biến ấy.
    Chay-Py 'nhanh_don_duoc_test'       @('ops/nhanh_don_duoc_test.py')

    # release-bundle x2 phải cho CÙNG sha256 — đo tất định, không phải đo "chạy được".
    Tieu 'release-bundle x2 cùng SHA-256'
    New-Item -ItemType Directory -Force -Path (Join-Path $Goc 'dist') | Out-Null
    $za = Join-Path $Goc (Join-Path 'dist' 'a.zip')
    $zb = Join-Path $Goc (Join-Path 'dist' 'b.zip')
    # Zip của LƯỢT TRƯỚC còn nằm đó thì "băm khớp" là đo lượt trước — xoá trước khi build, rồi KIỂM
    # LẠI: "đã gọi lệnh xoá" ≠ "đã mất" (tệp bị khoá/bất biến ⇒ xoá trượt im lặng; đo: ĐẠT bằng băm lượt trước).
    Remove-Item -LiteralPath $za, $zb -Force -ErrorAction SilentlyContinue
    $conCu = @(@($za, $zb) | Where-Object { Test-Path -LiteralPath $_ })
    # Ba trạng thái. MẶC ĐỊNH KHÔNG ĐO ĐƯỢC (zip cũ còn / build không ĐẠT); build ĐẠT thì mặc định ĐỎ,
    # và chỉ một phép băm ĐÃ CHẠY XONG mới lật sang ĐẠT — câu lệnh ném để lại ĐỎ, không để lại giá trị khởi tạo.
    $td = 'KHÔNG ĐO ĐƯỢC'
    if ($conCu.Count -gt 0) {
        Canh "không xoá được zip của lượt trước ($($conCu -join ', ')) — KHÔNG build, tất định KHÔNG ĐO ĐƯỢC."
    } else {
        # Hai lần build đi QUA `Chay-Cong`: cùng hạn giờ, cùng `KHÔNG KHỞI ĐỘNG ĐƯỢC`, rc đọc từ chính
        # tiến trình — đo: gọi bằng `&` thì `-HanGiay 3` vẫn chờ trọn 2×25 s rồi đếm ĐẠT.
        $build = @()
        foreach ($f in 'a', 'b') {
            Chay-Py "release-bundle $f" @('scripts/tl.py', 'release-bundle', '--out', "dist/$f.zip", '--json')
            $build += $KetQua[$KetQua.Count - 1].TrangThai
        }
        if (@($build | Where-Object { $_ -ne 'ĐẠT' }).Count -eq 0) {
            $td = 'ĐỎ'
            try {
                $ha = (Get-FileHash -Algorithm SHA256 -LiteralPath $za -ErrorAction Stop).Hash
                $hb = (Get-FileHash -Algorithm SHA256 -LiteralPath $zb -ErrorAction Stop).Hash
                if ([bool]$ha -and ($ha -eq $hb)) { $td = 'ĐẠT' }
                Noi "      a=$ha"
                Noi "      b=$hb"
            } catch { Canh "release-bundle trả rc=0 mà không băm được zip: $($_.Exception.Message)" }
        }
    }
    $rcB = switch ($td) { 'ĐẠT' { 0 } 'ĐỎ' { 1 } default { $null } }
    Write-Host ("  {0,-42} rc={1,-4} {2}" -f 'release-bundle tất định', $(if ($null -eq $rcB) { '-' } else { $rcB }), $td) `
        -ForegroundColor $(switch ($td) { 'ĐẠT' { 'Green' } 'ĐỎ' { 'Red' } default { 'Yellow' } })
    [void]$KetQua.Add([pscustomobject]@{ Ten = 'release-bundle tất định'; Rc = $rcB; TrangThai = $td; NhatKy = '' })

    Noi ''
    Noi 'KHÔNG CHẠY (chỉ có trên Linux runner): "bo ca gate chay TRONG cgroup duoc uy quyen".'
    Noi 'KHÔNG CHẠY (chỉ có trên Linux runner; master từ 7e5958e): "ci-duong-nhanh selftest (phan loai diff + khoa cau truc if)".'
    Noi 'KHÔNG CHẠY (đòi event pull_request): "PR head contains required EOL base".'
    Noi 'KHÔNG CHẠY (đòi event KHÁC pull_request + gate_lifecycle evidence): "tl selftest (co bang chung exact-identity)".'
    Noi 'KHÔNG CHẠY (đòi ref KHÁC master): "release-verify strict (lane WORKER — manifest TẠM ngoài repo)" — script chạy lane LAND thay vào.'
    Noi 'THAY BẰNG MỘT LƯỢT (master từ fc852ff): "G5 manh ban kinh dot bien (#668)" + "G5 gom manh ban kinh dot bien (#668)" — script chạy ops/cong_cu_test.py TRỌN.'
    Noi 'THAY BẰNG MỘT LƯỢT (master từ f7b76c3): "gộp mảnh nhanh_don_duoc (targeted_mutant_gate)" — không có mảnh để gom; cổng nhanh_don_duoc_test chạy ops/nhanh_don_duoc_test.py TRỌN thay cho 8 mảnh + gom.'
    Noi 'THAY BẰNG MỘT LƯỢT (master từ 26090fd): "packet-loop selftest" (mảnh) + "gom manh packet-loop (so TAP ca; wp1343)" — không có mảnh để gom; cổng packet-loop selftest chạy .claude/dev/packet_loop_test.py TRỌN (đủ ca, gồm cả CA_DAI và bảng đột biến mà CI đẩy sang workflow đêm packet-loop-dot-bien) thay cho 16 mảnh + gom.'
}

}
# ───────────────────────────── tổng kết ─────────────────────────────
Tieu 'tổng kết'
$do   = @($KetQua | Where-Object { $_.TrangThai -eq 'ĐỎ' })
$khong = @($KetQua | Where-Object { $_.TrangThai -eq 'KHÔNG ĐO ĐƯỢC' })
$dat  = @($KetQua | Where-Object { $_.TrangThai -eq 'ĐẠT' })

Noi ("  ĐẠT {0}   ĐỎ {1}   KHÔNG ĐO ĐƯỢC {2}   (tổng {3})" -f $dat.Count, $do.Count, $khong.Count, $KetQua.Count)
foreach ($r in $do)    { Write-Host ("    ĐỎ            {0}  → {1}" -f $r.Ten, $r.NhatKy) -ForegroundColor Red }
foreach ($r in $khong) { Write-Host ("    KHÔNG ĐO ĐƯỢC {0}" -f $r.Ten) -ForegroundColor Yellow }
Noi ''
Noi "  nhật ký đầy đủ: $NhatKy"
Noi '  BA TRẠNG THÁI, không hai: ĐẠT / ĐỎ / KHÔNG ĐO ĐƯỢC (gồm TREO quá hạn và rc không đọc được; cổng đã thoát rc≠0 luôn ĐỎ).'
Noi '  Một cổng không chạy được'
Noi '  KHÔNG phải một cổng đã đạt — script này không bao giờ đếm nó là xanh.'

if ($ChiPacketLoop) { Noi "  parser final tick: $([Diagnostics.Stopwatch]::GetTimestamp())" }
$rc = if ($do.Count) { 1 } elseif ($khong.Count) { 4 } else { 0 }
if ($script:ParserStartupPending) {
    $argv = [Environment]::GetCommandLineArgs()
    $fileArg = [array]::FindIndex($argv, [Predicate[string]]{ param($arg) $arg -match '^-f(?:i(?:le?)?)?$' }) # pwsh accepts -f, -fi, -fil and -file.
    # A standalone wrapper must exit without joining a blocked startup pipeline.
    if ($fileArg -ge 0 -and [IO.Path]::GetFullPath($argv[$fileArg + 1]) -eq $PSCommandPath) { [Environment]::Exit($rc) }
}
exit $rc

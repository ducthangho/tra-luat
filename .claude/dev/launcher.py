#!/usr/bin/env python3
"""launcher.py — gọi agent (Claude/Codex/bất kỳ) một cách TẤT ĐỊNH, đa nền.

VÌ SAO CÓ TỆP NÀY
Bản gốc của các chốt này là hai script PowerShell chạy được đúng một nền: Windows.
Điện thoại và phiên remote không có shell cục bộ, macOS/Linux không có PowerShell
mặc định — nghĩa là các bảo đảm quan trọng nhất (neo HEAD, neo prompt, hạn chót,
giết cả cây tiến trình) chỉ tồn tại ở một chỗ. Tệp này đưa chúng về Python 3, nền
duy nhất đã có mặt ở mọi đường vào của kho này.

BỐN BẪY ĐA NỀN ĐÃ TRẢ GIÁ, và cách tệp này né:

1. `git -C <đường dẫn có dấu>` — Windows PowerShell 5.1 mã hoá đối số lệnh native
   theo codepage ANSI, nên `D:\\Quốc hội\\tra-luat` tới git đã méo và git báo
   "not a git repository" dù thư mục có `.git`. ĐÃ ĐO TRÊN MÁY NGƯỜI DÙNG.
   Ở đây: subprocess nhận list đối số và Windows dùng CreateProcessW (Unicode),
   nên lỗi đó BIẾN MẤT — không phải né, mà là không còn tồn tại.

2. `(& git ...).Trim()` — đầu ra rỗng thành None rồi ném ngay tại đó, khiến dòng
   kiểm mã lỗi bên dưới thành CODE CHẾT. Ở đây mọi lệnh git đi qua `_git()` trả về
   bộ ba (rc, out, err) và rc được kiểm TRƯỚC khi đụng vào chuỗi.

3. rc=0 mà stdout RỖNG (wrapper hỏng, git giả, vỏ bọc doanh nghiệp) — chỉ kiểm rc
   là lọt. Mọi chốt ở đây kiểm CẢ HAI: rc và nội dung.

4. Giết theo PID trần — PID bị tái dùng, giết nhầm tiến trình vô can. Ở đây kèm
   "khoá danh tính" (thời điểm khởi động). KHÔNG lấy được khoá thì TỪ CHỐI giết
   (thoát 10) chứ không giết liều.

MÃ THOÁT — mỗi chốt một mã, để phía gọi xử lý được mà không phải đọc chữ:
  0   qua hết
  2   tham số sai
  3   workspace không phải repo git / git không chạy được
  4   HEAD lệch
  5   ref lệch
  6   worktree bẩn
  7   prompt: thiếu tệp / rỗng / sha lệch
  8   hạn chót đã qua trước khi chạy
  9   va chạm run_id/short_id
  10  không xác định được danh tính tiến trình → từ chối giết
  11  kho không đúng (remote/commit gốc lệch)
  12  thiếu công cụ bắt buộc (xem `doctor`)
  13  công cụ CÓ MẶT nhưng CHƯA DÙNG ĐƯỢC — thiếu xác thực (xem `doctor`, `chuan-bi`)
  14  workspace là git worktree — phải dùng clone độc lập
  15  probe năng lực ĐỎ hoặc KHÔNG ĐO ĐƯỢC
  16  `run --chup-workspace`: lượt chạy ĐÃ GHI vào workspace (`trang_thai=ghi_workspace`)
  17  `run --chup-workspace`: KHÔNG ĐO ĐƯỢC workspace (`trang_thai=khong_do_duoc_workspace`)
  124 quá hạn trong lúc chạy (giống `timeout(1)`) — VÀ đã giết được
  125 quá hạn NHƯNG KHÔNG giết được: tiến trình còn sống, cần người can thiệp
  130 bị ngắt (Ctrl-C) — đã giết con
  141 đầu ra bị cắt ống ở chỗ không giữ được kết luận (128+SIGPIPE)
  1   mã thoát của con nằm ngoài 0..255; số THẬT ở `ma_thoat_that` trong sổ

CẢNH BÁO VỀ CHÍNH BẢNG TRÊN: với `run`, mã thoát của TIẾN TRÌNH CON được trả
nguyên vẹn, nên nó ĐÈ LÊN mọi mã ở đây — `rc=124` không phân biệt được "launcher
cưỡng chế hạn chót" với "con tự thoát 124" (con chạy `timeout(1)`, hoặc con là
một launcher khác). Phía gọi TỰ ĐỘNG phải đọc `trang_thai` trong `run.json`
(`xong` · `qua_han` · `bi_ngat` · `da_dung` · `hong` · `ghi_workspace` ·
`khong_do_duoc_workspace` · `trust_tam_chua_go` · `mo_coi`) chứ đừng suy từ mã trần.
`check`/`status`/`stop`/`doctor` không có con nên bảng trên là dứt khoát.

VÀ `trang_thai` CŨNG KHÔNG ĐỦ — nói thẳng kẻo câu trên bị đọc rộng hơn thực tế.
`xong` chỉ nghĩa là CON ĐÃ THOÁT VỚI MÃ 0, không nghĩa là việc đã làm. Đo được
16-08-2026: một lượt gọi agent trả `trang_thai=xong`, `ma_thoat=0`, mà agent
dừng ngay ở bước đầu và từ chối làm vì môi trường thiếu quyền — nếu người vận
hành dừng ở hai trường ấy thì đã báo "chạy xong, không có gì" cho một lượt chưa
làm gì. Thứ tố cáo là THỜI LƯỢNG (43 giây cho việc lẽ ra hàng chục phút) và
KÍCH THƯỚC ĐẦU RA, nên hai thứ đó nay được ghi thẳng vào sổ: `thoi_luong_giay`,
`stdout_byte`, `stderr_byte`. Cùng họ với bài học "ca có MẶT khác ca có ĐO":
launcher đo VÒNG ĐỜI TIẾN TRÌNH, nó không biết và không thể biết nội dung công
việc. Ai gọi tự động phải tự đặt ngưỡng cho ba số ấy.
"""

from __future__ import annotations

import argparse
import base64
import contextlib
import contextvars
import errno
import functools
import hashlib
import hmac
import json
import math
import os
import platform
import re
import runpy
import secrets
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path

VERSION = "1.6.2"


def ky_ban_ghi_luot(ban_ghi: dict, khoa_hex: str) -> str:
    """Chuẩn hoá và HMAC-SHA256 một bản ghi, bỏ chính trường ``chu_ky``.

    Cơ chế này chống VÔ Ý và chống PHÁT LẠI. Nó KHÔNG chống giả mạo có chủ
    đích, và không thể, chừng nào executor còn cùng principal với launcher.
    Khoá nằm trong state chỉ mua integrity, không mua authenticity.
    """
    than = {k: v for k, v in ban_ghi.items() if k != "chu_ky"}
    # #1252 Codex lượt 2 F7: tên tệp byte lạ (surrogate) không được làm vỡ phép ký; bản ghi thường giữ
    # NGUYÊN byte cũ (`ensure_ascii=False`), nên chữ ký cũ vẫn kiểm được.
    raw = _json_an_toan(than, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hmac.new(bytes.fromhex(khoa_hex), raw, hashlib.sha256).hexdigest()

# launcher-nang-luc: so-dinh-luong module-python hook-phien moi-truong chuan-bi tu-cu probe-qua-han-ba-trang-thai mcp-endpoint van-chuyen-prompt
#
# CÙNG CƠ CHẾ với `# hook-nang-luc:` trong `.claude/hooks/session-start.sh`, áp cho
# CHÍNH TỆP NÀY. Vì sao cần: sự cố 15-08 là hook của nhánh packet cũ hơn hook master;
# 16-08 lặp lại y hệt một tầng khác — một phiên chạy `launcher.py` từ cây đã checkout
# NHÁNH PACKET, nên bản chạy thật THIẾU đúng bản vá vừa land trên master. Sổ lượt chạy
# im lặng không có `thoi_luong_giay`/`stdout_byte`/`stderr_byte`, và người vận hành phải
# tự trừ hai mốc thời gian mới thấy — đúng thứ bản vá ấy sinh ra để khỏi phải làm.
#
# ĐO THEO NĂNG LỰC, KHÔNG THEO BĂM TOÀN TỆP: sửa một dấu phẩy trong chú thích mà chốt
# đỏ thì chốt sẽ bị bỏ qua. Và KHÔNG dùng quan hệ tổ tiên: nhánh packet cũ LÀ tổ tiên
# hợp lệ của master, nên tổ tiên không phân biệt được "cũ nhưng đủ" với "cũ và thiếu".
# Thêm năng lực so với master (nhánh mới hơn) KHÔNG phải lỗi.

MA_OK = 0
MA_THAM_SO = 2
MA_GIT = 3
MA_HEAD = 4
MA_REF = 5
MA_BAN = 6
MA_PROMPT = 7
MA_HAN = 8
MA_VA_CHAM = 9
MA_DANH_TINH = 10
MA_KHO = 11
MA_QUA_HAN = 124
MA_GIET_HUT = 125
MA_THIEU_CONG_CU = 12
MA_CHUA_XAC_THUC = 13
MA_WORKTREE = 14
MA_PROBE = 15
MA_GHI_WORKSPACE = 16        # #1252: run --chup-workspace thấy workspace đổi giữa hai mốc
MA_KHONG_DO_WORKSPACE = 17   # #1252: run --chup-workspace không chứng minh được sạch
MA_TRUST_TAM_CHUA_GO = 18    # wp1906: con đã chạy hết nhưng trust tạm chưa chứng minh được là đã gỡ


# Một provider chỉ có MỘT contract vận chuyển. Tên executable được chuẩn hoá bỏ
# hậu tố shim đa nền trước khi tra bảng; đường dẫn tuyệt đối không làm đổi identity.
_TRANSPORT_CONTRACTS = (
    ("anthropic_claude", ("claude",), "claude_code", "machine/local"),
    ("openai_codex", ("codex",), "codex_cli", "machine"),
    ("openai_api", ("llm",), "llm_cli", "machine"),
    ("google_antigravity", ("agy",), "antigravity", "machine/local"),
)

# Bề mặt KHÔNG đi qua một CLI của launcher nằm ngoài `_TRANSPORT_CONTRACTS`.
# Một provider có thể có cả hàng CLI và ngoài CLI với hai bề mặt khác nhau (Codex).
# Bộ kiểm biên nhận (`ops/bien_nhan_v2.py`) cần nguồn CÓ CẤU TRÚC cho các bề mặt này.
#
# VÌ SAO Ở ĐÂY, và vì sao là BẢNG chứ không phải văn xuôi: cross-review PR #455 đo được
# hai lần liên tiếp rằng một danh sách CHO PHÉP rút từ VĂN BẢN TỰ DO thì nới được bằng
# văn bản tự do — đầu tiên là một dòng chú thích bất kỳ trong tệp này, rồi (sau khi siết
# vào AST) là chính chuỗi `vi_sao` mô tả của một mục `CONG_CU`. Đổi NGUỒN mà giữ nguyên
# HÌNH DẠNG (đọc prose) thì cái lỗ chỉ đổi chỗ. Bảng này là hình dạng đúng: thêm một
# provider phải là một phép sửa CẤU TRÚC, không phải một câu chữ.
#
# (provider, execution_surface, transport) — cùng ba trường với `_TRANSPORT_CONTRACTS`,
# trừ tên lệnh vì không có lệnh nào.
_PROVIDER_NGOAI_CLI = (
    ("openai_chatgpt", "chatgpt_web", "human_mediated"),
    # WP610: Desktop khai đúng bề mặt; không là CLI hoặc bằng chứng model/assurance.
    ("openai_codex", "codex_desktop", "machine"),
    # wp461 r3: Codex chạy như DỊCH VỤ — GitHub App `chatgpt-codex-connector[bot]` (review trên
    # PR) và Codex cloud nói chung. Không CLI, không Desktop; không chứng minh model/effort hay
    # tính độc lập của phiên. Tên máy chốt ở Mission #470 (Q1); định nghĩa ở spec r3 §2.
    ("openai_codex", "codex_service", "machine"),
    # Human Auditor — bộ ba chép từ bảng provider chuyển tiếp
    # (`ops/KE_HOACH_THI_CONG_DA_PROVIDER.md` §2, hàng "Human Auditor"). Cross-review PR #455
    # lượt 7 (`R7-02`) đo được: `human` từng bị bộ kiểm biên nhận chép tay vào tập "KHÔNG hợp
    # đồng" nên bị cấm cả `human_audited` — mức `PROTOCOL §8` dành ĐÚNG cho người audit.
    # Vận chuyển là `human`, KHÔNG phải `human_mediated`: ở đây người LÀ reviewer, không phải
    # người chuyển tiếp đầu ra của một mô hình. Cột ấy là thứ bộ kiểm dùng để phân vùng mức
    # assurance người/mô hình, nên đừng đổi nó khi "dọn cho gọn".
    ("human", "manual_audit", "human"),
)

# BÍ DANH LỊCH SỬ → tên chính tắc. Hiện vật cũ của kho khai `anthropic` và
# `claude_code_cli`; giữ được đọc, nhưng phải CHUẨN HOÁ TRƯỚC mọi phép kiểm theo provider,
# kẻo bí danh thành đường lách quanh chính ràng buộc của tên chính tắc.
_PROVIDER_BI_DANH = (
    ("anthropic", "anthropic_claude"),
)
_BE_MAT_BI_DANH = (
    ("claude_code_cli", "claude_code"),
)


# wp1335 (đặc tả AGENT-DINH-DANH-MOT-NGUON r3): agent của lượt `run` là KHAI BÁO, không ĐOÁN.
# `--agent` so BẰNG NHAU (sau strip, không casefold). Tên lệnh so sau khi cắt ĐÚNG MỘT đuôi shim
# Windows rồi casefold, nên `cmd.exe`/`pwsh.exe`/`wsl.exe` rơi về tên gốc trong `VO_SHELL`.
# Giới hạn đã khai: vỏ shell CHƯA có tên ở đây rơi vào nhánh "còn lại ⇒ khong", như hôm nay.
AGENT_CHO_PHEP = ("claude", "codex", "khong")
HAU_TO_SHIM = (".exe", ".cmd", ".bat", ".ps1")
VO_SHELL = ("bash", "sh", "dash", "zsh", "ksh", "cmd", "powershell", "pwsh", "env", "wsl")
_PROBE_AGENT = {"claude": ("claude_trust",), "codex": (), "khong": ()}
_PROVIDER_AGENT = {"claude": "anthropic_claude", "codex": "openai_codex"}
# #1774 (CLAUDE-BASE-URL-DANH-TINH): lượt agent `claude` chỉ được ghi `anthropic_claude` khi `ANTHROPIC_BASE_URL`
# của tiến trình con VẮNG hoặc đúng dạng dưới. DANH SÁCH CHO PHÉP nguyên văn, không bộ phân tích URL: `urlsplit` của
# Python và `URL` của Node (thứ Claude Code dùng) đọc `\` + `@` khác nhau, nên so host sau khi phân tích là lỗ.
# `re.ASCII` là bắt buộc: thiếu nó `IGNORECASE` gộp U+017F vào `s` và `httpſ://api.anthropic.com` khớp.
_DANG_BASE_URL_ANTHROPIC = re.compile(r"https://api\.anthropic\.com(?::443)?/?", re.IGNORECASE | re.ASCII)
_CHAN_BASE_URL = ("ANTHROPIC_BASE_URL co mat nhung khong khop dang cho phep https://api.anthropic.com[:443][/] "
                  "(gia tri khong in ra): luot nay khong chung minh duoc do Anthropic phuc vu; go hoac sua bien, "
                  "hoac khai --agent khong neu luot khong can danh tinh Anthropic")


def _ten_lenh_chuan(lenh0) -> str:
    # Cắt `/`, `\\` và ổ `C:` trên MỌI nền; không dùng `PureWindowsPath`: nó coi `//bin/agy` là gốc UNC, tên rỗng (#1808 F4).
    # Windows bỏ thành phần `.` và dấu chấm, khoảng trắng cuối tên: `agy.exe\\.`, `agy.exe ` vẫn chạy đúng tệp `agy.exe`.
    ten = re.split(r"[\\/]|^[A-Za-z]:", str(lenh0).rstrip("\\/. "))[-1].casefold()
    for duoi in HAU_TO_SHIM:
        if ten.endswith(duoi):
            return ten[:-len(duoi)]
    return ten


def _kiem_bang_transport(bang=_TRANSPORT_CONTRACTS) -> dict:
    """tên lệnh → contract. Chốt ĐO được (thay chốt chết D4): một tên lệnh thuộc hai provider,
    hoặc một provider có hai dòng, là bảng hỏng ⇒ RuntimeError."""
    theo_lenh, da_co = {}, set()
    for provider, ten_lenh, surface, transport in bang:
        if provider in da_co:
            raise RuntimeError(f"provider co nhieu transport: {provider}")
        da_co.add(provider)
        for ten in ten_lenh:
            if ten in theo_lenh:
                raise RuntimeError(f"ten lenh {ten!r} thuoc hai provider")
            theo_lenh[ten] = {"provider": provider, "execution_surface": surface,
                              "transport": transport}
    return theo_lenh


def _quyet_dinh_agent(lenh: list[str], agent: str | None = None, env=None) -> dict:
    """MỘT nguồn sự thật cho agent của lượt: bộ probe VÀ định danh ghi vào `run.json` đều lấy từ đây.

    `--agent` thắng suy luận từ tên. Không khai: tên chuẩn hoá là `claude`/`codex` ⇒ agent ấy; là
    vỏ shell đã biết ⇒ CHẶN (launcher không đọc chuỗi shell); còn lại ⇒ `khong`."""
    theo_lenh = _kiem_bang_transport()
    ten = _ten_lenh_chuan(lenh[0]) if lenh else ""
    if agent is not None:
        if agent.strip() not in AGENT_CHO_PHEP:
            raise Chan(MA_THAM_SO, f"--agent {agent!r} khong hop le: chi nhan claude, codex hoac khong")
        suy_ra = agent.strip()
    elif ten in ("claude", "codex"):
        suy_ra = ten
    elif ten in VO_SHELL:
        raise Chan(MA_THAM_SO,
                   f"lenh di qua vo shell ({ten}) nen launcher KHONG doc duoc no se chay agent nao; "
                   "them --agent claude|codex; neu luot nay khong chay agent thi khai --agent khong")
    else:
        suy_ra = "khong"
    env = os.environ if env is None else env
    # Khoá CÓ MẶT mà rỗng vẫn là có mặt: không gộp với vắng. Giá trị không in ra (có thể mang userinfo).
    if suy_ra == "claude" and "ANTHROPIC_BASE_URL" in env and not _DANG_BASE_URL_ANTHROPIC.fullmatch(
            env["ANTHROPIC_BASE_URL"]):
        raise Chan(MA_THAM_SO, _CHAN_BASE_URL)
    provider = _PROVIDER_AGENT.get(suy_ra)
    contract = next((c for c in theo_lenh.values() if c["provider"] == provider), None) if provider else (
        theo_lenh[ten] if ten in theo_lenh and theo_lenh[ten]["provider"] not in _PROVIDER_AGENT.values()
        else {"provider": "local_process", "execution_surface": "subprocess", "transport": "machine"})
    con = _PROBE_AGENT[suy_ra]
    return {"agent_da_khai": agent.strip() if agent is not None else None, "agent_suy_ra": suy_ra,
            "probe_can": con, "probe_bo_qua": [t for p in _PROBE_AGENT.values() for t in p if t not in con],
            **contract}


class _ShutilWin311:
    """wp1345: hai thứ `_thuc_thi` cần ở `shutil` mà Python 3.11 KHÔNG có (lane launcher Ubuntu 3.11.18 đỏ 2 ca r1335_*
    vì AttributeError). Đã đọc shutil.py 3.11.18: dòng 1504-1510 chèn `os.curdir` lên đầu PATH mà không hỏi Windows
    (hàm riêng hỏi `NeedCurrentDirectoryForExePath` chỉ có từ 3.12); dòng 1475-1478 lệnh CÓ thư mục chỉ khớp trực
    tiếp, KHÔNG áp PATHEXT. Lệch đã biết: 3.11 không chèn khi PATH đã có "."; ở đây cwd con vẫn đứng đầu."""

    @staticmethod
    def _win_path_needs_curdir(cmd: str, mode: int) -> bool:
        return True

    @staticmethod
    def which(cmd: str) -> str | None:
        # Tên trần với path "<d>;.": đã có "." nên 3.11 không chèn cwd của LAUNCHER lên đầu; chỉ nhận kết quả nằm
        # TRONG d. Giới hạn: d chứa `os.pathsep` ⇒ không tìm thấy (fail-close).
        d, ten = os.path.split(cmd)
        u = shutil.which(ten, path=d + os.pathsep + os.curdir)
        return u if u and os.path.normpath(os.path.dirname(u)) == os.path.normpath(d) else None


def _thuc_thi(lenh0: str, cwd: str, path_con: str | None) -> dict:
    """Resolve `lenh[0]` theo ĐÚNG ngữ cảnh con (`cwd` = workspace, `PATH` của con), `realpath`, rồi
    băm bytes. Không resolve/đọc được ⇒ băm `None` + lý do, KHÔNG lùi về băm hằng.

    Giới hạn đã biết: với shim `.cmd`/`.ps1`/npm, băm là băm của SHIM, không phải bản Node sau nó; và
    sửa NỘI DUNG chính tệp đã băm giữa lúc băm và lúc chạy không bị chặn — chỉ bảo đảm tệp được
    phóng là tệp đã chọn để băm (`lenh_run` phóng bằng đường dẫn trả về ở đây)."""
    s = str(lenh0)
    shutil = globals()["shutil"] if sys.version_info >= (3, 12) else _ShutilWin311   # wp1345: 3.12+ y nguyên
    if platform.system() == "Windows":
        # F6-01 (chủ kho đổi thiết kế 16-11): chọn tệp giao cho `shutil.which`, gọi với lệnh CÓ thư mục cho TỪNG thư
        # mục đã neo theo cwd con (F2): nhánh ấy không chèn cwd của LAUNCHER mà vẫn áp PATHEXT như native. cwd con
        # đứng trước khi Windows đòi, PATH rỗng ⇒ không thư mục nào (như which); mỗi thư mục góp tối đa MỘT ứng viên
        # nên thứ tự cho F4 là thứ tự thư mục (đánh đổi: bỏ ứng viên thứ hai trong cùng thư mục).
        if os.path.dirname(s):
            thu_muc = [os.path.dirname(os.path.join(cwd, s))]
        else:
            p = os.defpath if path_con is None else path_con
            thu_muc = (([cwd] if shutil._win_path_needs_curdir(s, os.F_OK | os.X_OK) else [])
                       + [os.path.join(cwd, d or ".") for d in p.split(os.pathsep)]) if p else []
        ung = [os.path.realpath(u) for d in thu_muc if (u := shutil.which(os.path.join(d, os.path.basename(s))))]
        # N5 lượt 4 (Python 3.12.10 Windows): which bỏ khớp trực tiếp tên không đuôi; đường dẫn TƯỜNG MINH thì khớp
        # trực tiếp, xếp sau đuôi PATHEXT (như which 3.12 cũ và như trước 118a893). Tên trần: chỉ theo which.
        if not ung and os.path.dirname(s) and os.path.isfile(os.path.join(cwd, s)):
            ung = [os.path.realpath(os.path.join(cwd, s))]
    else:
        # F2: MỌI phần tử PATH neo theo cwd của con; phần tử rỗng = cwd của con; PATH vắng = os.defpath.
        ung_vien = [os.path.join(cwd, s)] if os.sep in s or (os.altsep and os.altsep in s) else [
            os.path.join(cwd, d or ".", s) for d in (os.defpath if path_con is None else path_con).split(os.pathsep)]
        ung = [os.path.realpath(u) for u in ung_vien if os.path.isfile(u) and os.access(u, os.X_OK)]
    # Giới hạn (review lượt 5 đo, chủ kho chấp nhận 16-11): ứng viên bị loại khi chọn ở trên (bộ lọc isfile/X_OK,
    # hoặc `which` trên Windows) không góp lỗi (vd. EACCES) vào ưu tiên errno của `chay_cac_probe`.
    if ung:   # F4: ứng viên PATH sau, cho `chay_cac_probe` khi exec ứng viên trước hỏng (như subprocess ở base)
        return {**_bam_thuc_thi(ung[0]), "thuc_thi_ung_vien_sau": ung[1:]}
    return {"transport_sha256": None, "thuc_thi_duong_dan": None,
            "thuc_thi_ly_do": f"khong resolve duoc {s!r} theo cwd workspace va PATH cua con"}


def _bam_thuc_thi(that: str) -> dict:
    try:
        h = hashlib.sha256()
        with open(that, "rb") as f:
            for khoi in iter(lambda: f.read(1 << 20), b""):
                h.update(khoi)
    except OSError as e:
        return {"transport_sha256": None, "thuc_thi_duong_dan": that, "thuc_thi_ly_do": f"khong doc duoc: {type(e).__name__}"}
    return {"transport_sha256": h.hexdigest(), "thuc_thi_duong_dan": that, "thuc_thi_ly_do": None}


def _dinh_danh_van_chuyen(lenh: list[str], agent: str | None = None, cwd: str | None = None) -> dict:
    """Định danh ghi `run.json`: provider/surface/transport TỪ `_quyet_dinh_agent` (không từ đường dẫn),
    `transport_sha256` là băm tệp thực thi đã resolve (`_thuc_thi`), không phải băm contract hằng."""
    qd = _quyet_dinh_agent(lenh, agent)
    tt = _thuc_thi(lenh[0], cwd or os.getcwd(), os.environ.get("PATH")) if lenh else _thuc_thi("", ".", "")
    return {k: qd[k] for k in ("provider", "execution_surface", "transport")} | tt


def _phong(lenh_con: list[str], **kw):
    """Điểm phóng con DUY NHẤT của `lenh_run` (điểm tiêm của ca N3c)."""
    return subprocess.Popen(lenh_con, **kw)

# Bộ đột biến dùng cùng mốc này để không thể trượt từ ~70% phép đo được xuống
# gần 0 mà vẫn xanh. Đặt ở mã được đột biến (không đặt trong chính runner test).
TY_LE_DOT_BIEN_TOI_THIEU_PHAN_MUOI = 7

# (Đã bỏ `KHONG_DOC_DUOC_KHOA`.) Ảnh chụp Windows không còn quét cả máy qua WMI
# rồi mang cờ "không đọc được khoá" đi kèm: nay `_chup_cay` dựng quan hệ cha-con
# bằng Toolhelp32, và CHỈ hỏi khoá danh tính cho các PID ĐÃ nằm trong cây. Phạm
# vi fail-closed vì thế đo thẳng được, không cần cờ mang theo — và một tiến trình
# hệ thống ngoài cây không còn làm hỏng ảnh của cây vô can.

# Trạng thái CUỐI của một lượt chạy — `stop` không được ghi đè lên chúng.
TRANG_THAI_KET_THUC = {"xong", "qua_han", "bi_ngat", "hong", "da_dung",
                       "ghi_workspace", "khong_do_duoc_workspace"} | {"trust_tam_chua_go"} | {"mo_coi"}   # #1252 (Codex F4), wp1906, wp2175

CHU_KY_NHIP_GIAY = 15   # wp2178: chu kỳ ghi tệp `nhip` trong vòng chờ con
_NHIP_RE = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z)(\r?\n)?")

SHA_RE = re.compile(r"^[0-9a-f]{40}$")
# git@host:owner/repo.git  —  dạng kiểu scp, KHÔNG phải URL nên urlparse đọc sai
REMOTE_SCP_RE = re.compile(r"^[\w.+-]+@([^:/]+):(.+)$")
# scheme://[thông-tin-đăng-nhập@]host[:cổng]/owner/repo[.git]
REMOTE_URL_RE = re.compile(r"^[a-zA-Z][\w+.-]*://(?:[^@/]*@)?([^/:]+)(?::\d+)?/(.+)$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


# ---------------------------------------------------------------- tiện ích nền

def _bay_gio() -> datetime:
    return datetime.now(timezone.utc)


def _doc_iso(s: str) -> datetime | None:
    """Đọc mốc thời gian ISO 8601. 'Z' hợp lệ; thiếu múi giờ thì COI LÀ UTC.

    Không đoán múi giờ địa phương: hạn chót là thứ hai phía phải hiểu giống nhau,
    mà máy người dùng và máy chạy phiên remote thường khác múi.
    """
    if not s:
        return None
    t = s.strip().replace("Z", "+00:00")
    try:
        d = datetime.fromisoformat(t)
    except ValueError:
        return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d.astimezone(timezone.utc)


def _git(workspace: str | os.PathLike, *doi_so: str) -> tuple[int, str, str]:
    """Chạy git, trả (rc, stdout, stderr). KHÔNG dùng shell, KHÔNG nối chuỗi.

    Đối số đi dạng list nên đường dẫn có dấu/khoảng trắng an toàn trên mọi nền —
    đây chính là chỗ bản PowerShell gãy.
    """
    if not shutil.which("git"):
        return (127, "", "khong tim thay git trong PATH")
    try:
        # timeout BẮT BUỘC: một `git` treo (ổ mạng, credential helper hỏi mật khẩu,
        # vỏ bọc doanh nghiệp) sẽ treo LUÔN cả đường cưỡng chế hạn chót — đúng thứ
        # mà --deadline-utc tồn tại để bảo đảm. Audit vòng 3: chỉ _phien_ban có timeout.
        p = subprocess.run(["git", "-C", str(workspace), *doi_so],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=120)
    except subprocess.TimeoutExpired:
        return (127, "", "git treo qua 120s")
    except OSError as e:  # git bị xoá giữa chừng, quyền, ...
        return (127, "", str(e))
    return (p.returncode, p.stdout, p.stderr)


def _git_mot_dong(workspace, *doi_so) -> tuple[int, str, str]:
    """Như _git nhưng đòi ĐÚNG một dòng có nội dung.

    rc=0 mà rỗng là ca thật (git giả, wrapper nuốt stdout) và phải bị coi là hỏng —
    nếu chỉ kiểm rc thì chốt thủng đúng ở đây.
    """
    rc, out, err = _git(workspace, *doi_so)
    if rc != 0:
        return (rc, "", err.strip() or out.strip())
    dong = [d for d in out.splitlines() if d.strip()]
    if not dong:
        return (rc, "", "git thoat 0 nhung KHONG in gi")
    return (0, dong[0].strip(), "")


def _chay_van_ban_an_toan(lenh: list[str], *, env: dict[str, str] | None = None,
                          stdin=subprocess.DEVNULL, timeout: float = 30.0,
                          cwd: Path | str | None = None) -> subprocess.CompletedProcess:
    """Chạy tiến trình lấy đầu ra văn bản an toàn đa nền tảng.

    Bắt buộc `encoding="utf-8", errors="replace"` để chống lỗi UnicodeDecodeError
    ('charmap' codec) trên Windows khi tiến trình con in ký tự ngoài code page cp1258/cp1252.
    """
    return subprocess.run(lenh, capture_output=True, text=True,
                          encoding="utf-8", errors="replace",
                          env=env, stdin=stdin, timeout=timeout, cwd=cwd)


def _chay_json_chat_che(lenh: list[str], *, env: dict[str, str] | None = None,
                        stdin=subprocess.DEVNULL, timeout: float = 30.0,
                        cwd: Path | str | None = None) -> tuple[int, dict | list | None, str]:
    """Chạy tiến trình và phân tích JSON nghiêm ngặt từ đầu ra UTF-8.

    Không dùng errors="replace" làm biến dạng dữ liệu cấu trúc máy đọc.
    Trả về: (ma_thoat, parsed_json, thong_bao_loi).
    """
    try:
        p = subprocess.run(lenh, capture_output=True, text=True,
                           encoding="utf-8", errors="strict",
                           env=env, stdin=stdin, timeout=timeout, cwd=cwd)
    except UnicodeDecodeError as e:
        return (-1, None, f"loi giai ma UTF-8: {e}")
    except subprocess.TimeoutExpired:
        return (124, None, f"qua han {timeout}s")
    except (OSError, subprocess.SubprocessError) as e:
        return (-1, None, f"loi tien trinh: {e}")

    if p.returncode != 0:
        return (p.returncode, None, p.stderr.strip() or p.stdout.strip())
    try:
        data = json.loads(p.stdout)
        return (0, data, "")
    except json.JSONDecodeError as e:
        return (-1, None, f"loi phan tich JSON: {e}")


# --------------------------------------------------- danh tính tiến trình (kill an toàn)

def _khoa_danh_tinh(pid: int, *, handle=None) -> str | None:
    """Khoá nhận dạng tiến trình để chống PID tái dùng. None = không xác định được.

    Không có khoá thì tuyệt đối không giết: PID quay vòng, và giết nhầm một tiến
    trình vô can là hỏng nặng hơn nhiều so với để một tiến trình sống thừa.
    """
    he = platform.system()
    try:
        if he == "Linux":
            # wp685 (Q-A.7; quyết định chủ kho, PR #688 comment 5905670017) — comm bị kernel cắt
            # 15 byte nên tên tiếng Việt thành UTF-8 hỏng; read_text() theo locale ném UnicodeDecodeError
            # và hàm trả None cho tiến trình CÒN SỐNG. latin-1 là song ánh byte↔ký tự: không bao giờ ném.
            noi_dung = Path(f"/proc/{pid}/stat").read_text(encoding="latin-1")
            # comm có thể chứa khoảng trắng và dấu ')' -> cắt từ ')' CUỐI CÙNG
            sau = noi_dung[noi_dung.rindex(")") + 2:].split()
            return f"linux:{sau[19]}"  # trường 22 tính từ 1 = starttime
        if he == "Darwin":
            p = subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)],
                               capture_output=True, text=True, timeout=15)
            v = p.stdout.strip()
            return f"darwin:{v}" if v else None
        if he == "Windows":
            # KHÔNG qua PowerShell/WMI. Đã đo 15-08-2026: Get-CimInstance trả
            # Access denied trong sandbox dù chính tiến trình con do ta sinh ra,
            # làm mọi deadline tụt về rc=10. GetProcessTimes chỉ cần quyền query
            # trên đúng PID, không cần dịch vụ WMI hay external tool.
            import ctypes
            from ctypes import wintypes
            k32 = ctypes.WinDLL("kernel32")

            class _FILETIME(ctypes.Structure):
                _fields_ = [("dwLowDateTime", wintypes.DWORD),
                            ("dwHighDateTime", wintypes.DWORD)]

            k32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
            k32.OpenProcess.restype = wintypes.HANDLE
            k32.GetProcessTimes.argtypes = [wintypes.HANDLE,
                                            ctypes.POINTER(_FILETIME),
                                            ctypes.POINTER(_FILETIME),
                                            ctypes.POINTER(_FILETIME),
                                            ctypes.POINTER(_FILETIME)]
            k32.GetProcessTimes.restype = wintypes.BOOL
            k32.CloseHandle.argtypes = [wintypes.HANDLE]
            k32.CloseHandle.restype = wintypes.BOOL
            h = handle or k32.OpenProcess(0x1000, False, int(pid))  # QUERY_LIMITED_INFORMATION
            if not h:
                return None
            try:
                tao, thoat, kernel, user = _FILETIME(), _FILETIME(), _FILETIME(), _FILETIME()
                if not k32.GetProcessTimes(h, ctypes.byref(tao), ctypes.byref(thoat),
                                           ctypes.byref(kernel), ctypes.byref(user)):
                    return None
                ticks = (int(tao.dwHighDateTime) << 32) | int(tao.dwLowDateTime)
                return f"win:{ticks}" if ticks else None
            finally:
                if handle is None:
                    k32.CloseHandle(h)
    except (OSError, ValueError, IndexError):
        return None
    return None


def _thanh_vien_nhom(pgid: int) -> list[int] | None:
    """PID còn SỐNG trong nhóm tiến trình `pgid`. Zombie KHÔNG tính là sống.

    Trả `[]` = đã CHỨNG MINH nhóm rỗng · danh sách = còn người · `None` = KHÔNG
    đo được (và khi đó tuyệt đối không được khẳng định "cả cây đã chết").

    VÌ SAO CẦN (audit vòng 3, đo trên Linux): `_con_song(pid)` chỉ nói về tiến
    trình MẸ. Bản trước thoát vòng chờ ngay khi mẹ chết rồi trả
    KetGiet(True, True, "SIGTERM: da tat ca cay") — nên `killpg(SIGKILL)` bên
    dưới KHÔNG BAO GIỜ được gửi, và một tiến trình CHÁU chỉ cần `SIG_IGN` cho
    SIGTERM là sống sót nguyên vẹn trong khi hạn chót trả 124 ("đã giết được").
    Dựng lại được bằng hai cách, cả hai đều ra 124 với cháu còn sống:
      · cháu gọi setsid() rồi rời nhóm
      · cháu ở NGUYÊN trong nhóm, chỉ phớt lờ SIGTERM  <- ca này nhóm vẫn thấy
    Đúng lớp lỗi mà vòng 2 đã vá cho Windows: "đã gọi lệnh giết" ≠ "đã chết".

    GIỚI HẠN: đây chỉ là bằng chứng theo NHÓM — cháu tự `setsid()` đã rời nhóm
    nên hàm này KHÔNG thấy nó. Phần đó do `_chup_cay` lo (chụp trước khi giết).
    """
    he = platform.system()
    if he == "Linux":
        try:
            ds = [p for p in Path("/proc").iterdir() if p.name.isdigit()]
        except OSError:
            return None
        ra = []
        for p in ds:
            try:
                # wp685 (Q-A.7): giải mã latin-1, comm hỏng không được làm tiến trình sống "biến mất"
                nd = (p / "stat").read_text(encoding="latin-1")
                sau = nd[nd.rindex(")") + 2:].split()
                if sau[0] == "Z":          # zombie = đã chết, chờ thu hồi
                    continue
                if int(sau[2]) == pgid:    # trường 5 tính từ 1 = pgrp
                    ra.append(int(p.name))
            except (OSError, ValueError, IndexError):
                continue   # tiến trình biến mất giữa lúc quét: coi như đã chết
        return ra
    if he == "Darwin":  # không có /proc — hỏi ps, và CÓ timeout
        try:
            p = subprocess.run(["ps", "-A", "-o", "pid=,pgid=,state="],
                               capture_output=True, text=True, timeout=15)
        except (OSError, subprocess.SubprocessError):
            return None
        if p.returncode != 0:
            return None
        ra = []
        for dong in p.stdout.splitlines():
            phan = dong.split()
            if len(phan) < 3:
                continue
            try:
                if int(phan[1]) == pgid and not phan[2].startswith("Z"):
                    ra.append(int(phan[0]))
            except ValueError:
                continue
        return ra
    return None


_HAN_CHO_CAY_TRUOC_BAM_LOG = 10.0   # giây; bằng `bo_loc.ket_thuc(10)`


def _nen_do_cay_truoc_bam() -> bool:
    """#387: CHỖ DUY NHẤT quyết nền nào được đo cây trước khi băm log.

    Packet B: Linux và Windows; Darwin/nền khác chưa đo (nợ `wp387-darwin-chua-do`).
    """
    return platform.system() in ("Linux", "Windows")


def _cho_cay_chet_truoc_bam(pid: int, job, han: float) -> bool:
    """#387: đợi cây của `pid` rỗng trước khi băm log; kết quả thành `log_bam_cay_da_chet` của `run.json`.

    `True` = phép dò trả danh sách rỗng TRONG hạn, trong nhóm tiến trình POSIX (Linux) hoặc trong Job Object được
    theo dõi (Windows); rời nhóm (`setsid`), breakaway, hoặc sinh trong khe giữa `Popen` và lúc gán job nằm ngoài
    phạm vi. `False` = CHƯA chứng minh được: còn thành viên khi hết hạn, lần dò trả về sau hạn (kể cả `[]`), phép
    dò trả `None` (không đo được — trả ngay ở lần dò đó, có thể sau các lần ngủ trước); nền ngoài Linux/Windows
    hoặc Windows không có job thì trả ngay từ đầu (không dò, không ngủ). `KeyboardInterrupt` KHÔNG bị hàm này
    bắt: nó truyền ra, và `lenh_run` bắt rồi ghi `log_bam_cay_da_chet = False`.
    Một deadline monotonic phủ mọi lần dò và mọi lần ngủ; deadline quyết định có dò tiếp, có nhận kết quả, và ngủ
    tối đa bao lâu. Thời gian thực có thể vượt `han` vì phép dò đồng bộ (`/proc` · `QueryInformationJobObject`)
    chạy quá hạn hoặc vì lần ngủ thức dậy muộn — kết quả khi ấy vẫn bị bỏ.
    """
    if not _nen_do_cay_truoc_bam():
        return False
    het = time.monotonic() + han
    while True:
        if het - time.monotonic() <= 0:
            return False
        nhom = _thanh_vien_nhom(pid) if platform.system() == "Linux" else (_pid_trong_job(job) if job is not None else None)  # #387 B: dò theo nền
        if nhom is None:
            return False
        con_sau = het - time.monotonic()
        if con_sau <= 0:
            return False
        if nhom == []:
            return True
        time.sleep(min(0.1, con_sau))


def _chup_cay(pid: int) -> dict[int, str] | None:
    """Ảnh chụp {pid: khoá danh tính} của `pid`, MỌI hậu duệ, và mọi thành viên nhóm.

    PHẢI chụp TRƯỚC khi giết. Cháu đã `setsid()` thì đã rời NHÓM; đến khi mẹ chết
    nó được init nhận nuôi nên mất nốt liên kết CHA — sau thời điểm đó không còn
    đường nào tìm ra nó nữa. Chụp trước là cách duy nhất giữ được danh sách phải
    kiểm, và cũng là cách duy nhất GIẾT được nó (`killpg` không với tới).

    Kèm khoá danh tính từng pid để lúc kiểm/giết lại không đụng nhầm một PID đã
    bị tái dùng — cùng doctrine với `_khoa_danh_tinh`.

    Còn lại đúng một khe không phủ được, nói thẳng: tiến trình sinh ra SAU lúc
    chụp rồi lập tức `setsid()`. Nó không ở trong ảnh, cũng không ở trong nhóm.
    """
    he = platform.system()
    if he == "Linux":
        try:
            ds = [p for p in Path("/proc").iterdir() if p.name.isdigit()]
        except OSError:
            return None
        tt = {}
        for p in ds:
            try:
                # wp685 (Q-A.7): giải mã latin-1, comm hỏng không được làm cháu vắng khỏi ảnh chụp
                nd = (p / "stat").read_text(encoding="latin-1")
                sau = nd[nd.rindex(")") + 2:].split()
                if sau[0] == "Z":                     # zombie = đã chết
                    continue
                tt[int(p.name)] = (int(sau[1]), int(sau[2]), f"linux:{sau[19]}")
            except (OSError, ValueError, IndexError):
                continue
    elif he == "Darwin":
        try:
            p = subprocess.run(["ps", "-A", "-o", "pid=,ppid=,pgid=,state="],
                               capture_output=True, text=True, timeout=15)
        except (OSError, subprocess.SubprocessError):
            return None
        if p.returncode != 0:
            return None
        tt = {}
        for dong in p.stdout.splitlines():
            phan = dong.split()
            if len(phan) < 4 or phan[3].startswith("Z"):
                continue
            try:                                       # ps không cho starttime gọn
                tt[int(phan[0])] = (int(phan[1]), int(phan[2]), "")
            except ValueError:
                continue
    elif he == "Windows":
        # Toolhelp lấy pid/ppid bằng Win32 API, không qua WMI (WMI bị sandbox từ
        # chối). Chỉ lấy khoá thời gian cho CÁC PID TRONG CÂY sau khi duyệt quan
        # hệ cha-con, nên một tiến trình hệ thống không query được không làm hỏng
        # phép đo của cây vô can.
        cha_theo_pid = _cac_pid_cha_windows()
        if cha_theo_pid is None:
            return None
        tt = {q: (cha, 0, "") for q, cha in cha_theo_pid.items()}
    else:
        return None
    con = {}
    for q, (cha, _, _) in tt.items():
        con.setdefault(cha, []).append(q)
    ra, hang = {}, list(con.get(pid, [])) if he == "Windows" and pid not in tt else [pid]
    while hang:                                        # duyệt cây theo liên kết cha
        q = hang.pop()
        if q in ra or q not in tt:
            continue
        ra[q] = tt[q][2]
        hang.extend(con.get(q, []))
    if he != "Windows":       # process group la khai niem POSIX
        for q, (_, nhom, khoa) in tt.items():          # + thành viên nhóm không phải hậu duệ
            if nhom == pid:
                ra.setdefault(q, khoa)
    ra.pop(os.getpid(), None)                          # tuyệt đối không tự giết mình
    # Fail-closed CÓ PHẠM VI, nay đo THẲNG thay vì mang cờ: chỉ các PID ĐÃ nằm
    # trong cây mới bị hỏi khoá danh tính. Hỏi được hết thì ảnh dùng được; một
    # PID trong cây không đọc nổi khoá thì ảnh là "không đo được" (None), chứ
    # KHÔNG phải "cây đã chết". Tiến trình hệ thống ngoài cây không còn ảnh
    # hưởng tới kết luận — đó là điều bản cũ (quét toàn máy) không tách được.
    if he == "Windows":
        cay = set(ra) | {pid}  # kể cả các nút đã mất khi kiểm lại
        for q in list(ra):
            khoa = _khoa_danh_tinh(q)
            # wp1803: chỉ bỏ PID biến mất sau Toolhelp khi cả hai phép dò xác nhận.
            if (khoa is None and (sau := _cac_pid_cha_windows()) is not None
                    and q not in sau and _song_windows(q, None) is False):
                if (cay - ra.keys()) & sau.keys() or any(
                        cha in cay and (c not in cay or cha_theo_pid.get(c) != cha) for c, cha in sau.items()):
                    return None
                del ra[q]
                continue
            if khoa is None:
                return None
            ra[q] = khoa
    return ra


def _cac_pid_cha_windows() -> dict[int, int] | None:
    """Ảnh pid->ppid bằng Toolhelp32; None = không đo được."""
    if platform.system() != "Windows":
        return None
    try:
        import ctypes
        from ctypes import wintypes
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)

        class _PROCESSENTRY32W(ctypes.Structure):
            _fields_ = [("dwSize", wintypes.DWORD),
                        ("cntUsage", wintypes.DWORD),
                        ("th32ProcessID", wintypes.DWORD),
                        ("th32DefaultHeapID", ctypes.c_size_t),
                        ("th32ModuleID", wintypes.DWORD),
                        ("cntThreads", wintypes.DWORD),
                        ("th32ParentProcessID", wintypes.DWORD),
                        ("pcPriClassBase", wintypes.LONG),
                        ("dwFlags", wintypes.DWORD),
                        ("szExeFile", wintypes.WCHAR * 260)]

        k32.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
        k32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
        k32.Process32FirstW.argtypes = [wintypes.HANDLE,
                                        ctypes.POINTER(_PROCESSENTRY32W)]
        k32.Process32FirstW.restype = wintypes.BOOL
        k32.Process32NextW.argtypes = [wintypes.HANDLE,
                                       ctypes.POINTER(_PROCESSENTRY32W)]
        k32.Process32NextW.restype = wintypes.BOOL
        k32.CloseHandle.argtypes = [wintypes.HANDLE]
        k32.CloseHandle.restype = wintypes.BOOL
        snap = k32.CreateToolhelp32Snapshot(0x00000002, 0)  # TH32CS_SNAPPROCESS
        if snap == wintypes.HANDLE(-1).value:
            return None
        try:
            e = _PROCESSENTRY32W()
            e.dwSize = ctypes.sizeof(e)
            if not k32.Process32FirstW(snap, ctypes.byref(e)):
                return None
            ra = {}
            while True:
                ra[int(e.th32ProcessID)] = int(e.th32ParentProcessID)
                if not k32.Process32NextW(snap, ctypes.byref(e)):
                    return ra if ctypes.get_last_error() == 18 else None  # ERROR_NO_MORE_FILES
        finally:
            k32.CloseHandle(snap)
    except (OSError, AttributeError, ValueError):
        return None


def _con_song_dung_khoa(pid: int, khoa: str) -> bool | None:
    """Còn sống VÀ vẫn đúng tiến trình cũ. Khoá rỗng = không có khoá để so."""
    if platform.system() == "Windows":
        return _song_windows(pid, khoa)
    if not _con_song(pid):
        return False
    if not khoa:
        return True
    return _khoa_danh_tinh(pid) == khoa


def _giet_rieng(anh: dict[int, str], tin_hieu: int) -> None:
    """Gửi tín hiệu tới TỪNG pid trong ảnh chụp, có kiểm khoá danh tính trước.

    Cần vì `killpg` không với tới tiến trình đã tự `setsid()` rời nhóm. Kiểm khoá
    nên không bao giờ giết nhầm một PID đã bị tái dùng — đúng chốt số 4 ở đầu tệp.
    """
    for q, khoa in anh.items():
        if q == os.getpid() or not _con_song_dung_khoa(q, khoa):
            continue
        try:
            os.kill(q, tin_hieu)
        except OSError:
            pass


def _song_windows(pid, khoa):
    """Một handle cho cả wait và khóa. None: không được giết, cũng không chứng minh đã chết."""
    import ctypes
    from ctypes import wintypes as w
    try:
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.OpenProcess.argtypes, k.OpenProcess.restype = [w.DWORD, w.BOOL, w.DWORD], w.HANDLE
        k.WaitForSingleObject.argtypes, k.WaitForSingleObject.restype = [w.HANDLE, w.DWORD], w.DWORD
        k.CloseHandle.argtypes, k.CloseHandle.restype = [w.HANDLE], w.BOOL
        h = k.OpenProcess(0x101000, False, pid)  # SYNCHRONIZE | QUERY_LIMITED_INFORMATION
        if not h:
            return False if ctypes.get_last_error() == 87 else None
        try:
            wait = k.WaitForSingleObject(h, 0)
            if wait == 0:  # WAIT_OBJECT_0, kể cả exit code 259 khi Popen còn giữ handle
                return False
            if wait != 258:
                return None
            hien = _khoa_danh_tinh(pid, handle=h)
            return None if not hien else (not khoa or hien == khoa)
        finally:
            k.CloseHandle(h)
    except (OSError, AttributeError):
        return None


def _con_song(pid: int, khoa: str | None = None) -> bool:
    """Tiến trình còn sống không. Dùng để KIỂM SAU khi giết, không đoán.

    `khoa` là khoá danh tính mong đợi. Có nó thì "còn sống" nghĩa là ĐÚNG tiến
    trình cũ còn sống. Thiếu nó, trên Windows hàm này chỉ hỏi được "có tiến trình
    nào mang PID này không" — mà giữa taskkill và lúc kiểm có tới ~2 lần gọi
    powershell (~vài giây, audit vòng 3 đếm được), thừa chỗ để PID bị tái dùng ⇒
    đọc thành "chưa giết được" và trả 125 GIẢ. Fail-closed nên an toàn, nhưng là
    báo động nhầm mà chỉ cần so khoá là hết.

    ZOMBIE PHẢI TÍNH LÀ ĐÃ CHẾT. Con của chính ta, sau khi bị giết, nằm ở trạng
    thái Z cho tới khi được `wait` thu hồi — mà `os.kill(pid, 0)` với zombie vẫn
    THÀNH CÔNG. Bản đầu của hàm này quên điều đó nên báo "khong giet duoc" cho một
    tiến trình đã chết hẳn, và hạn chót trả 125 thay vì 124 (bắt được nhờ t27/t28
    đỏ ngay lượt chạy đầu — đúng việc của phản chứng).
    """
    if platform.system() == "Windows":
        return _song_windows(pid, khoa) is not False
    trang_thai = Path(f"/proc/{pid}/stat")
    # wp685 (ESRCH: PR #679, job 109303373142) — tiến trình biến mất giữa chừng làm phép thăm dò
    # NÉM ProcessLookupError thay vì trả False, và ngoại lệ ấy thoát khỏi _con_song. Phép hỏi
    # chạy ĐÚNG MỘT lần, không thử lại (cross-review lượt 2, lượt 6 trên PR #688).
    # Chỉ bắt họ OSError ở đây: nhóm phân tích, Exception, BaseException thoát nguyên
    # (cross-review lượt 3, lượt 5).
    # #743 (py314-path-exists-nuot-oserror; t156/t157 đỏ trên Python 3.14.6) — từ 3.14
    # `Path.exists()` là `os.path.exists`, NUỐT mọi OSError thành False và không đi qua
    # `Path.stat`, nên hai nhánh dưới chết câm. Thăm dò bằng `stat()` để GIỮ errno:
    # ENOENT/ENOTDIR ⇒ không có tệp; ESRCH ⇒ chết; OSError khác ⇒ chưa kết luận.
    try:
        trang_thai.stat()
        co_tep = True
    except (FileNotFoundError, NotADirectoryError):
        co_tep = False
    except ProcessLookupError:
        return False
    except OSError:
        co_tep = None   # KHÔNG kết luận: không stat được chưa có nghĩa là không đọc được
    if co_tep:
        # Nhánh tệp có giữ nguyên xi (Q-A.3), trừ cách giải mã (Q-A.7: latin-1, PR #688
        # comment 5905670017; cross-review lượt 7, lượt 8).
        try:
            noi_dung = trang_thai.read_text(encoding="latin-1")
            return noi_dung[noi_dung.rindex(")") + 2:].split()[0] != "Z"
        except (OSError, ValueError, IndexError):
            return False
    if co_tep is None:
        # wp685 (zombie: cross-review lượt 1 trên PR #688) — thử đọc nội dung ĐÚNG MỘT lần,
        # zombie vẫn phải tính là đã chết. Đọc lỗi hay nội dung hỏng ⇒ KHÔNG trả False mà rơi
        # về os.kill(pid, 0) bên dưới (cross-review lượt 2, lượt 4: bước kill phải THỰC SỰ được
        # gọi và quyết định). Khối bọc chỉ gồm phép đọc và biểu thức tách theo ')' CUỐI.
        try:
            noi_dung = trang_thai.read_text(encoding="latin-1")
            return noi_dung[noi_dung.rindex(")") + 2:].split()[0] != "Z"
        except (OSError, ValueError, IndexError):
            pass
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True  # tồn tại nhưng khác chủ
    except OSError:
        return False
    if platform.system() == "Darwin":  # không có /proc: hỏi ps
        try:
            p = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)],
                               capture_output=True, text=True, timeout=15)
        except (OSError, subprocess.SubprocessError):
            return True          # không đo được ⇒ KHÔNG dám nói là đã chết
        return not p.stdout.strip().startswith("Z")
    return True


class KetGiet:
    """Kết quả giết, dạng CẤU TRÚC.

    ĐÃ TRẢ GIÁ (audit codex vòng 2): bản trước trả về một CHUỖI rồi hai chỗ gọi đi
    tìm substring "da tat". Nhánh dự phòng ghi "da tat (CON CHAU CO THE CON SONG)"
    — chứa đúng chuỗi đó — nên hạn chót trả 124 trong khi tiến trình CHÁU vẫn sống.
    Giao thức bằng chuỗi tự do là mời lỗi; nay ba sự thật tách bạch:
      me_da_chet  — đã xác nhận tiến trình mẹ biến mất
      ca_cay      — có BẰNG CHỨNG không còn ai sống ngoài mẹ: taskkill /T rc=0
                    (Windows) hoặc nhóm tiến trình đã rỗng (POSIX). Vòng 3 sửa:
                    trước đây POSIX đặt True chỉ vì killpg KHÔNG NÉM LỖI, tức là
                    suy đoán chứ không đo — xem _thanh_vien_nhom.
      mo_ta       — chỉ để người đọc, KHÔNG ai được quyết định dựa vào nó
    """

    def __init__(self, me_da_chet: bool, ca_cay: bool, mo_ta: str, tu_choi: bool = False):
        self.me_da_chet = me_da_chet
        self.ca_cay = ca_cay
        self.mo_ta = mo_ta
        # tu_choi = KHÔNG hề gửi tín hiệu nào (thiếu khoá / khoá lệch). Khác hẳn
        # "đã giết mà chưa trọn vẹn", nên phía gọi trả mã khác nhau: 10 vs 125.
        self.tu_choi = tu_choi

    @property
    def tron_ven(self) -> bool:
        return self.me_da_chet and self.ca_cay

    def __str__(self) -> str:
        return self.mo_ta


def _api_job():
    import ctypes
    from ctypes import wintypes as w
    k = ctypes.windll.kernel32
    if isinstance(k, ctypes.CDLL):
        k = ctypes.WinDLL("kernel32")
        h, d, b, v = w.HANDLE, w.DWORD, w.BOOL, ctypes.c_void_p
        for fn, ret, args in (
            (k.CreateJobObjectW, h, [v, w.LPCWSTR]), (k.CloseHandle, b, [h]),
            (k.SetInformationJobObject, b, [h, d, v, d]), (k.QueryInformationJobObject, b, [h, d, v, d, v]),
            (k.AssignProcessToJobObject, b, [h, h]), (k.OpenProcess, h, [d, b, d]),
            (k.TerminateProcess, b, [h, d]), (k.TerminateJobObject, b, [h, d]),
        ):
            fn.argtypes, fn.restype = args, ret
    return k


def _job_windows(pid: int):
    """Nhốt tiến trình vào một Job Object. Trả handle, hoặc None nếu không được.

    VÌ SAO PHẢI CÓ: `taskkill /T` duyệt cây CHA-CON tại thời điểm chạy, nên một
    tiến trình mà cha đã thoát trước đó (MỒ CÔI) không nằm trong cây và sống sót
    nguyên vẹn. `_chup_cay` cũng đi đúng những liên kết ấy nên bỏ sót y hệt —
    nó chỉ nâng "tin rc=0" thành "kiểm từng pid", không phủ được ca mồ côi.
    Job Object là cơ chế DUY NHẤT trên Windows giữ được cả hậu duệ mồ côi: tiến
    trình con sinh ra đã ở trong job của cha, và ở lại đó kể cả khi cha chết.

    wp1803: dưới venv cũ 19/20 cháu còn sống khi trả 124. Sinh con treo để gán job trước khi chạy.
    """
    if platform.system() != "Windows":
        return None
    job = None
    try:
        import ctypes
        from ctypes import wintypes
        k32 = _api_job()
        job = k32.CreateJobObjectW(None, None)
        if not job:
            return None

        class _GIOI_HAN(ctypes.Structure):
            _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64),
                        ("PerJobUserTimeLimit", ctypes.c_int64),
                        ("LimitFlags", wintypes.DWORD),
                        ("MinimumWorkingSetSize", ctypes.c_size_t),
                        ("MaximumWorkingSetSize", ctypes.c_size_t),
                        ("ActiveProcessLimit", wintypes.DWORD),
                        ("Affinity", ctypes.POINTER(ctypes.c_ulong)),
                        ("PriorityClass", wintypes.DWORD),
                        ("SchedulingClass", wintypes.DWORD)]

        class _IO(ctypes.Structure):
            _fields_ = [("ReadOperationCount", ctypes.c_uint64),
                        ("WriteOperationCount", ctypes.c_uint64),
                        ("OtherOperationCount", ctypes.c_uint64),
                        ("ReadTransferCount", ctypes.c_uint64),
                        ("WriteTransferCount", ctypes.c_uint64),
                        ("OtherTransferCount", ctypes.c_uint64)]

        class _MO_RONG(ctypes.Structure):
            _fields_ = [("BasicLimitInformation", _GIOI_HAN),
                        ("IoInfo", _IO),
                        ("ProcessMemoryLimit", ctypes.c_size_t),
                        ("JobMemoryLimit", ctypes.c_size_t),
                        ("PeakProcessMemoryUsed", ctypes.c_size_t),
                        ("PeakJobMemoryUsed", ctypes.c_size_t)]

        tt = _MO_RONG()
        tt.BasicLimitInformation.LimitFlags = 0x2000   # KILL_ON_JOB_CLOSE
        if not k32.SetInformationJobObject(job, 9, ctypes.byref(tt), ctypes.sizeof(tt)):
            k32.CloseHandle(job)
            return None
        h = k32.OpenProcess(0x1F0FFF, False, int(pid))  # PROCESS_ALL_ACCESS
        if not h:
            k32.CloseHandle(job)
            return None
        try:
            ok = k32.AssignProcessToJobObject(job, h)
        finally:
            k32.CloseHandle(h)
        if not ok:
            k32.CloseHandle(job)
            return None
        return job
    except (OSError, AttributeError, ValueError):
        if job:
            k32.CloseHandle(job)
        return None


_TAO_TREO = 0x00000004   # CREATE_SUSPENDED (winbase.h); `subprocess` chỉ có hằng này từ 3.12+ trên Windows


def _co_sinh_con_windows() -> int:
    """Sinh con treo trong nhóm riêng để gán Job Object trước khi chạy."""
    return getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200) | _TAO_TREO


def _tiep_tuc_tien_trinh(p) -> bool:
    """Popen chỉ còn handle tiến trình nên dùng NtResumeProcess, đòi STATUS_SUCCESS."""
    import ctypes
    return ctypes.windll.ntdll.NtResumeProcess(ctypes.c_void_p(int(p._handle))) == 0


def _nhot_job_roi_tiep_tuc(p):
    """Gán job nếu được. Không tiếp tục được thì giết con treo và báo lỗi."""
    if platform.system() != "Windows":
        return None
    job = _job_windows(p.pid)
    try:
        ok = _tiep_tuc_tien_trinh(p)
    except (OSError, AttributeError, ValueError, TypeError):
        ok = False
    if not ok:
        with contextlib.suppress(OSError):
            p.kill()
        if job is not None:
            with contextlib.suppress(OSError, AttributeError, ValueError):
                _api_job().CloseHandle(job)
        raise OSError("khong cho tien trinh con chay tiep duoc sau khi gan job")
    return job


def _pid_trong_job(job) -> list[int] | None:
    """PID còn trong job. [] = đã chứng minh rỗng · None = không đọc được."""
    try:
        import ctypes
        from ctypes import wintypes
        k32 = _api_job()

        # JOBOBJECT_BASIC_PROCESS_ID_LIST là mảng độ dài biến đổi. Không đóng
        # đinh 512 PID: job lớn hơn sẽ trả ERROR_MORE_DATA; đó là tín hiệu tăng
        # buffer, không phải "job rỗng".
        suc_chua = 64
        for _ in range(8):
            class _DS(ctypes.Structure):
                _fields_ = [("NumberOfAssignedProcesses", wintypes.DWORD),
                            ("NumberOfProcessIdsInList", wintypes.DWORD),
                            ("ProcessIdList", ctypes.c_size_t * suc_chua)]

            ds = _DS()
            if k32.QueryInformationJobObject(job, 3, ctypes.byref(ds),
                                             ctypes.sizeof(ds), None):
                n = int(ds.NumberOfProcessIdsInList)
                if n > suc_chua:
                    return None
                return [int(ds.ProcessIdList[i]) for i in range(n)]
            can = int(ds.NumberOfAssignedProcesses)
            if can <= suc_chua:
                return None
            suc_chua = max(suc_chua * 2, can)
        return None
    except (OSError, AttributeError, ValueError):
        return None


# ------------------------------------------------- #1252: chụp workspace trước/sau

# Spec `ops/specs/launcher-readonly-ignored-r1.md` (#1252): `chot_sach` chỉ đo MỘT mốc trước khi sinh con, không
# đo tệp ignored hay `.git` — #1224 `a8d7350a` (11 tệp) và #1240 `bc004964` (20 tệp) đã lọt qua.
_TEP_DOI_TRAN = 50
_SNAPSHOT_GIOI_HAN = ("chi so hai moc truoc/sau; ghi roi hoan nguyen giua hai moc thi khong thay; "
                      "chau tu setsid hoac sinh truoc khi gan job thi khong chung minh duoc")


def _bieu_dien_chuan(muc) -> bytes:
    """Hàm THUẦN (spec §2.2): mỗi phần tử `(loai, gia_tri, duong_dan_bytes)` một dòng JSON, đường dẫn
    LUÔN mã hoá hex theo một quy tắc — tên có xuống dòng/tab, hay trùng chữ một tiền tố, không thể sinh
    cùng dòng với tên khác (connector P2 4489586579). Sắp theo byte của đường dẫn."""
    return b"".join(
        (json.dumps([loai, gia_tri, duong.hex()], separators=(",", ":")) + "\n").encode("utf-8")
        for loai, gia_tri, duong in sorted(muc, key=lambda x: x[2]))


def _duong_tuong_doi(goc: str, duong: str) -> bytes:
    rel = os.path.relpath(duong, goc)
    if os.sep != "/":
        rel = rel.replace(os.sep, "/")
    return os.fsencode(rel)


def _bam_tep(duong: str) -> str:
    """Connector P2 (PR #1267): mở KHÔNG theo symlink, KHÔNG chặn trên FIFO, rồi xét loại trên CHÍNH fd đã mở —
    hậu duệ còn sống có thể tráo tệp giữa `lstat` và lúc mở."""
    fd = os.open(duong, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0))
    if not stat.S_ISREG(os.fstat(fd).st_mode):
        os.close(fd)
        raise OSError("khong_phai_tep_thuong")
    h = hashlib.sha256()
    with os.fdopen(fd, "rb") as f:
        for khoi in iter(lambda: f.read(1024 * 1024), b""):
            h.update(khoi)
    return h.hexdigest()


def _chup_workspace(goc, loai_tru=None) -> list:
    """Spec §2.2: mọi mục dưới `goc` — gồm `.git/**`, untracked, ignored — trừ ĐÚNG cây con `loai_tru`.
    `F` tệp thường (sha256 nội dung) · `L` symlink (sha256 chuỗi đích, không đi theo) · `D` thư mục ·
    `?` không đọc được (tên lớp ngoại lệ). Tệp đặc biệt (FIFO, socket, thiết bị) KHÔNG được mở — mở
    FIFO là treo — nên vào `?`, tức fail-closed."""
    goc = os.path.realpath(str(goc))
    bo = os.path.realpath(str(loai_tru)) if loai_tru is not None else None
    muc = []

    def loi_liet_ke(e):
        muc.append(("?", type(e).__name__, _duong_tuong_doi(goc, e.filename or goc)))

    for thu_muc, ds_con, ds_tep in os.walk(goc, topdown=True, onerror=loi_liet_ke, followlinks=False):
        giu = []
        for ten in ds_con:
            d = os.path.join(thu_muc, ten)
            if bo is not None and os.path.realpath(d) == bo and not os.path.islink(d):
                continue                                 # cây con --run-root: launcher tự ghi vào đó
            if os.path.islink(d):
                ds_tep.append(ten)                       # symlink tới thư mục: chụp như `L`, không đi vào
                continue
            muc.append(("D", "", _duong_tuong_doi(goc, d)))
            giu.append(ten)
        ds_con[:] = giu
        for ten in ds_tep:
            d = os.path.join(thu_muc, ten)
            rel = _duong_tuong_doi(goc, d)
            try:
                st = os.lstat(d)
                if stat.S_ISLNK(st.st_mode):
                    muc.append(("L", hashlib.sha256(os.fsencode(os.readlink(d))).hexdigest(), rel))
                elif stat.S_ISREG(st.st_mode):
                    muc.append(("F", _bam_tep(d), rel))
                else:
                    muc.append(("?", "tep_dac_biet", rel))
            except OSError as e:
                muc.append(("?", type(e).__name__, rel))
    return muc


def _so_snapshot(truoc: list, sau: list) -> list:
    """`[(duong_bytes, doi)]` sắp theo byte; doi ∈ them · xoa · sua · doi_loai."""
    a = {d: (l, g) for l, g, d in truoc}
    b = {d: (l, g) for l, g, d in sau}
    ra = []
    for d in sorted(set(a) | set(b)):
        if d not in b:
            ra.append((d, "xoa"))
        elif d not in a:
            ra.append((d, "them"))
        elif a[d][0] != b[d][0]:
            ra.append((d, "doi_loai"))
        elif a[d][1] != b[d][1]:
            ra.append((d, "sua"))
    return ra


def _hien_thi_duong(d: bytes) -> str:
    """Spec §2.4: `os.fsdecode`, đơn ánh (Codex F7); surrogate do `_json_an_toan` thoát khi tuần tự hoá."""
    try:
        return os.fsdecode(d)
    except UnicodeDecodeError:          # Windows: fsdecode là utf-8/surrogatepass, không nhận byte lẻ
        return d.decode("utf-8", "surrogateescape")


def _json_an_toan(obj, **kw) -> str:
    """`ensure_ascii=False` cho dễ đọc; chuỗi có surrogate (tên tệp byte lạ) thì `ensure_ascii=True`,
    để tệp UTF-8 và stdout không ném `UnicodeEncodeError`. Cả hai là JSON hợp lệ, `json.loads` hoàn nguyên."""
    s = json.dumps(obj, ensure_ascii=False, **kw)
    try:
        s.encode("utf-8")
        return s
    except UnicodeEncodeError:
        return json.dumps(obj, ensure_ascii=True, **kw)


def _cay_da_chet(pid: int, job) -> bool:
    """Spec §2.3: CHỨNG MINH không còn hậu duệ sống. `p.poll()` (mẹ đã thoát) KHÔNG phải bằng chứng;
    `None` (không đo được) KHÔNG phải rỗng. Windows: `_thanh_vien_nhom` luôn `None`, nên dùng job."""
    he = platform.system()
    if he == "Windows":
        for _ in range(20):   # A10: job Windows cập nhật danh sách TRỄ sau khi con thoát; chờ có hạn, [] mới là bằng chứng
            ds = _pid_trong_job(job) if job is not None else None
            if ds is None or ds == []:
                return ds == []
            time.sleep(0.1)
        return False
    if he in ("Linux", "Darwin"):
        return _thanh_vien_nhom(pid) == []
    return False


def _ket_qua_snapshot(truoc, sau, cay_chet: bool) -> dict:
    """Spec §2.4: thứ tự phân loại chup_loi → cây chưa chứng minh chết → mục `?` → tep_doi → sach.
    `truoc`/`sau` là `(muc, bytes)` hoặc None khi lần chụp ấy ném lỗi."""
    kq = {"chup_workspace": True, "snapshot_gioi_han": _SNAPSHOT_GIOI_HAN,
          "snapshot_truoc_sha256": hashlib.sha256(truoc[1]).hexdigest() if truoc else None,
          "snapshot_sau_sha256": hashlib.sha256(sau[1]).hexdigest() if sau else None,
          "snapshot_so_muc": {"truoc": len(truoc[0]) if truoc else 0, "sau": len(sau[0]) if sau else 0}}
    doi = _so_snapshot(truoc[0], sau[0]) if truoc and sau else []
    kq["tep_doi_tong"] = len(doi)
    kq["tep_doi_bi_cat"] = len(doi) > _TEP_DOI_TRAN
    kq["tep_doi"] = [{"duong_dan": _hien_thi_duong(d), "doi": x} for d, x in doi[:_TEP_DOI_TRAN]]
    if truoc is None or sau is None:
        ket, ly = "khong_do_duoc", "chup_loi"
    elif not cay_chet:
        ket, ly = "khong_do_duoc", "cay_chua_chung_minh_chet"
    elif any(m[0] == "?" for m in truoc[0]) or any(m[0] == "?" for m in sau[0]):
        ket, ly = "khong_do_duoc", "muc_khong_doc_duoc"
    elif doi:
        ket, ly = "ghi_workspace", "tep_doi"
    else:
        ket, ly = "sach", None
    kq["snapshot_ket_qua"] = ket
    kq["snapshot_ly_do"] = ly
    return kq


def _khoa_chup_som(bat: bool, chup_truoc) -> dict:
    """Codex lượt 4–5 F8: mọi đường kết thúc sớm khi bật cờ vẫn đủ khoá §2.4 (`khong_do_duoc`/`chup_loi`)."""
    return {"chup_workspace": True, **_ket_qua_snapshot(chup_truoc, None, False)} if bat else {"chup_workspace": False}


def _danh_tinh(duong):
    """(dev, inode, realpath) của thư mục, `None` nếu không đo được — dùng cho nhánh không có dir_fd."""
    try:
        st = os.stat(duong)
        return (st.st_dev, st.st_ino, os.path.realpath(duong))
    except OSError:
        return None


def _cung_thu_muc(duong, dfd) -> bool:
    """Đường dẫn `duong` hôm nay còn trỏ đúng thư mục đã ghim bằng `dfd` không (dev, inode)."""
    if dfd is None:
        return False
    try:
        a, b = os.stat(duong), os.fstat(dfd)
    except OSError:
        return False
    return (a.st_dev, a.st_ino) == (b.st_dev, b.st_ino)


def _nam_trong(con, cha) -> bool:
    """`con` nằm TRONG `cha` (không phải chính nó) sau `realpath`."""
    try:
        c = os.path.realpath(str(con)); g = os.path.realpath(str(cha))
        return c != g and os.path.commonpath([c, g]) == g
    except ValueError:              # Windows: khác ổ đĩa
        return False


def _chup_an_toan(goc, loai_tru):
    """`(muc, bytes)` hoặc None nếu lần chụp ném lỗi (spec §2.4: `chup_loi`, không traceback)."""
    try:
        muc = _chup_workspace(goc, loai_tru)
        return muc, _bieu_dien_chuan(muc)
    except Exception:   # noqa: BLE001 - mọi lỗi của bộ chụp là KHÔNG ĐO ĐƯỢC, không phải traceback
        return None


# `os.replace` không nằm trong `os.supports_dir_fd` (nó nhận src_dir_fd/dst_dir_fd), nên chỉ hỏi open/unlink:
# hai hàm ấy có dir_fd nghĩa là nền có họ *at(2), tức renameat cũng có.
_CO_DIR_FD = (os.open in os.supports_dir_fd and os.unlink in os.supports_dir_fd
              and hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_DIRECTORY"))


def _mo_thu_muc_luot(duong):
    """Codex lượt 4 F1: mở fd thư mục lượt `O_NOFOLLOW` TRƯỚC khi sinh con — lúc ấy chưa ai đổi được tổ tiên nào —
    rồi giữ nó tới lúc ghi tệp chụp. `None` khi nền không có họ *at(2) (Windows)."""
    if not _CO_DIR_FD:
        return None
    return os.open(duong, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)


_CHO_GIU_KET_QUA, _TEN_KET_QUA = "{KET_QUA_FILE}", "ket-qua.json"   # #1695: launcher CẤP tệp kết quả trong thư mục lượt (Q9)

class _FdGhim(int):
    """#1695 M05: fd thư mục ghim tự đóng khi rời phạm vi trên MỌI đường (kể cả ngoại lệ); `dong()` đóng sớm, một lần."""
    def dong(self):
        if not self.__dict__.setdefault("da_dong", False) and not self.__dict__.update(da_dong=True):
            with contextlib.suppress(OSError):
                os.close(self)
    __del__ = dong


def _doc_fd_tron(fd: int) -> tuple:
    """(sha256, số byte) trên CÙNG một luồng đọc — băm và đếm không lệch nhau."""
    bam, n = hashlib.sha256(), 0
    while khoi := os.read(fd, 1 << 20):
        bam.update(khoi)
        n += len(khoi)
    return bam.hexdigest(), n


def _doc_ket_qua(thu_muc: Path, dfd, danh_tinh_truoc) -> dict:
    """#1695 (1b): `co` · `vang` · `khong_hop_le` · `khong_doc_duoc`, qua thư mục lượt ĐÃ GHIM; không ném (1c)."""
    def kq(tt, bam=None, n=None):
        return {"ket_qua_trang_thai": tt, "ket_qua_sha256": bam, "ket_qua_byte": n}
    fd = None
    try:
        if dfd is not None:
            try:
                fd = os.open(_TEN_KET_QUA, os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_NONBLOCK", 0), dir_fd=dfd)
            except OSError as e:   # ELOOP (symlink), ENXIO…: phân loại bằng lstat TRƯỚC khi gọi là không đọc được
                if isinstance(e, FileNotFoundError):
                    raise
                st_l = os.lstat(_TEN_KET_QUA, dir_fd=dfd)
                return kq("khong_doc_duoc" if stat.S_ISREG(st_l.st_mode) else "khong_hop_le")
        else:   # Windows: không dir_fd ⇒ danh tính thư mục lượt, lstat, rồi so (dev, ino) với fstat
            if danh_tinh_truoc is None or _danh_tinh(thu_muc) != danh_tinh_truoc:
                return kq("khong_hop_le")
            st_l = os.lstat(thu_muc / _TEN_KET_QUA)
            if not stat.S_ISREG(st_l.st_mode) or getattr(st_l, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                return kq("khong_hop_le")
            fd = os.open(thu_muc / _TEN_KET_QUA, os.O_RDONLY | getattr(os, "O_BINARY", 0))
            if (os.fstat(fd).st_dev, os.fstat(fd).st_ino) != (st_l.st_dev, st_l.st_ino):
                return kq("khong_hop_le")
        st_f = os.fstat(fd)
        if not stat.S_ISREG(st_f.st_mode):
            return kq("khong_hop_le")
        return kq("co", *_doc_fd_tron(fd))
    except FileNotFoundError:
        return kq("vang")
    except OSError:
        return kq("khong_doc_duoc")
    finally:
        if fd is not None:
            with contextlib.suppress(OSError):
                os.close(fd)


def _ghi_tep_0600(duong: Path, data: bytes, dfd=None) -> None:
    """Codex F1: KHÔNG mở lại đích (con có thể đặt sẵn symlink/hardlink/tệp 0644); tạo tệp MỚI 0600 rồi `os.replace`."""
    cha = duong.parent
    if _CO_DIR_FD:
        # Codex lượt 2/4 F1: mọi bước tạo/đổi tên/dọn đi qua fd thư mục đã ghim, không qua đường dẫn.
        rieng = dfd is None
        if rieng:
            dfd = _mo_thu_muc_luot(cha)
        tam = f".chup-{secrets.token_hex(8)}"
        try:
            fd = os.open(tam, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=dfd)
            try:
                with os.fdopen(fd, "wb") as f:
                    f.write(data)
                    f.flush()
                    os.fsync(f.fileno())
                os.replace(tam, duong.name, src_dir_fd=dfd, dst_dir_fd=dfd)
            except BaseException:
                with contextlib.suppress(OSError):
                    os.unlink(tam, dir_fd=dfd)
                raise
        finally:
            if rieng:
                os.close(dfd)
        return
    # Windows (không có dir_fd): còn khe giữa kiểm và tạo; launcher chỉ ghi khi đã chứng minh cây chết (lenh_run).
    if cha.is_symlink():
        raise OSError(f"thu muc luot la symlink: {cha}")
    fd, tam = tempfile.mkstemp(prefix=".chup-", dir=str(cha))
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tam, duong)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tam)
        raise


def _ghi_nhip(thu_muc: Path, ban_ghi: dict, dfd_nhip) -> None:
    """wp2178 M1: ghi 21 byte ASCII mốc UTC qua fd thư mục đã ghim; lỗi chỉ đếm vào `nhip_loi`."""
    if _CO_DIR_FD and dfd_nhip is None:
        ban_ghi["nhip_loi"] += 1
        return
    du_lieu = (_bay_gio().strftime("%Y-%m-%dT%H:%M:%SZ") + "\n").encode("ascii")
    try:
        _ghi_tep_0600(thu_muc / "nhip", du_lieu, dfd_nhip)
    except OSError:
        ban_ghi["nhip_loi"] += 1


def _doc_nhip(thu_muc: Path) -> str | None:
    """wp2178 M2: đọc mốc nhịp cuối hợp lệ từ `thu_muc/nhip`, không kiểm trước khi mở."""
    fd = None
    try:
        co = os.O_RDONLY | getattr(os, "O_BINARY", 0)
        co |= getattr(os, "O_NOFOLLOW", 0)
        co |= getattr(os, "O_NONBLOCK", 0)
        fd = os.open(thu_muc / "nhip", co)
        buf = bytearray()
        while len(buf) < 64:
            khoi = os.read(fd, 64 - len(buf))
            if not khoi:
                break
            buf.extend(khoi)
        if len(buf) >= 64:
            return None
        noi_dung = buf.decode("ascii")
    except (OSError, UnicodeDecodeError):
        return None
    finally:
        if fd is not None:
            with contextlib.suppress(OSError):
                os.close(fd)
    khop = _NHIP_RE.fullmatch(noi_dung)
    if khop is None:
        return None
    moc = khop.group(1)
    try:
        datetime.strptime(moc, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return None
    return moc


def _giet_windows(pid: int, khoa: str | None = None,
                  anh: dict[int, str] | None = None, job=None) -> KetGiet:
    """Giết trên Windows: taskkill trước, rồi TerminateProcess nếu vẫn sống.

    ĐÃ ĐO (codex, 12-08-2026): `taskkill /PID x /T /F` trả rc=1 "Access denied"
    ngay cả trên tiến trình do CHÍNH mình sinh ra, trong khi `Stop-Process -Force`
    lại giết được — nghĩa là không được coi taskkill là đường duy nhất. Tệ hơn:
    bản trước trả "taskkill rc=1" mà phía gọi vẫn báo quá-hạn-đã-xử-lý, nên
    tiến trình mẹ LẪN cháu sống tiếp sau hạn chót. Đó là chốt nói dối.

    TerminateProcess qua ctypes không cần tiến trình ngoài nên không dính lớp
    quyền của taskkill.exe; đổi lại nó KHÔNG diệt con cháu, nên khi phải rơi
    xuống nhánh này ta nói thẳng là con cháu có thể còn sống.
    """
    if not khoa or (anh is not None and pid in anh and anh[pid] != khoa):
        if job is None:
            return KetGiet(False, False, "khong dung khoa me", tu_choi=True)
        anh = None  # job vẫn thuộc ta, cả cây theo PID thì không
    if job is None:
        # Ghim mẹ qua taskkill và đường dự phòng, kể cả khi không đo được cây.
        h = None
        try:
            k = _api_job()
            if anh is None or pid in anh:
                h = k.OpenProcess(0x1000, False, pid)
                if h:
                    if _khoa_danh_tinh(pid, handle=h) != khoa:
                        return KetGiet(False, False, "PID me da doi", tu_choi=True)
                    return _giet_khong_job(pid, khoa, anh)
                if _song_windows(pid, None) is not False:
                    return KetGiet(False, False, "khong xac minh duoc me")
            if anh:
                _giet_rieng({q: v for q, v in anh.items() if q != pid}, signal.SIGTERM)
            return KetGiet(True, False, "me da thoat, khong xac nhan duoc cay")
        except (OSError, AttributeError, ValueError) as e:
            return KetGiet(False, False, f"loi xac minh me: {e}")
        finally:
            if h:
                k.CloseHandle(h)
    buoc = []
    if job is not None:
        # Job Object phu duoc ca hau due MO COI, thu ma taskkill /T va anh chup
        # theo lien ket cha-con deu bo sot. Dung no TRUOC, va DOI bang chung:
        # danh sach pid trong job phai RONG.
        try:
            if not _api_job().TerminateJobObject(job, 1):
                raise OSError("TerminateJobObject tra 0")
        except (OSError, AttributeError, ValueError) as e:
            buoc.append(f"TerminateJobObject loi: {e}")
        else:
            time.sleep(0.3)
            con_job = _pid_trong_job(job)
            if con_job == []:
                # Job rỗng không chứng minh hậu duệ ngoài job đã chết.
                if anh is None:
                    return KetGiet(True, False, "job rong, anh chup khong do duoc")
                ngoai = [q for q, k in anh.items() if _con_song_dung_khoa(q, k) is not False]
                if ngoai:
                    _giet_rieng(anh, signal.SIGTERM)       # tren Windows = TerminateProcess
                    return KetGiet(True, False, f"job rong NHUNG con {len(ngoai)} tien trinh ngoai job "
                                                f"{sorted(ngoai)[:5]} - KHONG khang dinh ca cay")
                return KetGiet(True, True, "job: da tat ca cay")
            if con_job:
                buoc.append(f"job con {len(con_job)} tien trinh")
            else:
                buoc.append("job: khong doc duoc danh sach pid")
        # Không chuyển sang taskkill bằng PID khi job lỗi: PID có thể đã tái dùng.
        if anh:
            _giet_rieng(anh, signal.SIGTERM)
        return KetGiet(not _con_song(pid, khoa), False, "; ".join(buoc))


def _giet_khong_job(pid, khoa, anh):
    buoc = []
    try:
        p = subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                           capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=30)
        ma_tk = p.returncode
    except (OSError, subprocess.SubprocessError):
        ma_tk = None             # treo/không chạy được: coi như /T KHÔNG chạy
    buoc.append(f"taskkill rc={ma_tk}")
    # CHỈ taskkill rc=0 mới là bằng chứng CẢ CÂY. rc khác 0 nghĩa là /T không chạy,
    # nên dù mẹ có chết (do nhánh dưới) thì con cháu vẫn CHƯA được xác nhận.
    # `taskkill /T rc=0` KHONG phai bang chung ca cay chet. Nó duyet cay CHA-CON
    # tai thoi diem chay, nen mot tien trinh mà cha đã thoat truoc do (mo coi) KHONG
    # nam trong cay do va song sot nguyen ven. Vòng 2 đã bắt đúng lớp lỗi này ở chỗ
    # khác; ở đây nó nấp sau rc=0. Nay doi bang chung tung pid tu ANH CHUP.
    if ma_tk == 0 and not _con_song(pid, khoa):
        if anh is None:
            return KetGiet(True, False, "; ".join(buoc)
                           + "; me da tat, KHONG chup duoc cay - KHONG khang dinh ca cay")
        _giet_rieng(anh, signal.SIGTERM)       # tren Windows = TerminateProcess
        time.sleep(0.3)
        con_lai = [q for q, k in anh.items() if _con_song_dung_khoa(q, k) is not False]
        if not con_lai:
            return KetGiet(True, True, "; ".join(buoc) + "; ca cay da tat")
        return KetGiet(True, False, "; ".join(buoc)
                       + f"; con {len(con_lai)} tien trinh song {sorted(con_lai)[:5]}")
    try:
        k32 = _api_job()
        PROCESS_TERMINATE = 0x0001
        h = k32.OpenProcess(PROCESS_TERMINATE, False, int(pid))
        if h:
            ok = k32.TerminateProcess(h, 1)
            k32.CloseHandle(h)
            buoc.append(f"TerminateProcess ok={bool(ok)}")
        else:
            buoc.append(f"OpenProcess that bai (err={k32.GetLastError()})")
    except (OSError, AttributeError, ValueError) as e:
        buoc.append(f"ctypes loi: {e}")
    time.sleep(0.3)
    if _con_song(pid, khoa):
        return KetGiet(False, False, "; ".join(buoc) + "; KHONG GIET DUOC")
    buoc.append("me da tat NHUNG CON CHAU CHUA XAC NHAN (taskkill /T that bai)")
    return KetGiet(True, False, "; ".join(buoc))


def _giet_qua_han(pid, khoa, job):
    ket = _giet_cay(pid, khoa, job)
    # stop không có handle job. Riêng run không được xác nhận 124 chỉ từ taskkill.
    if platform.system() == "Windows" and job is None:
        return KetGiet(ket.me_da_chet, False, ket.mo_ta + "; thieu job")
    return ket


def _giet_cay(pid: int, khoa: str | None, job=None) -> KetGiet:
    """Giết tiến trình VÀ con cháu. Trả KetGiet, KHÔNG trả chuỗi.

    Phía gọi quyết định mã thoát bằng `.tron_ven`, nên không còn cách nào để một
    câu mô tả nghe-như-thành-công lọt qua.
    """
    if khoa is None:
        return KetGiet(False, False, "tu choi giet: khong co khoa danh tinh", tu_choi=True)
    hien = _khoa_danh_tinh(pid)
    if hien is None:
        # TIẾN TRÌNH ĐÃ BIẾN MẤT — KHÔNG phải "PID bị tái dùng". Bản trước gộp hai
        # chuyện NGƯỢC NHAU vào một câu và một mã: `stop` một lượt vừa chạy xong
        # bình thường báo "PID da bi tai dung" + rc=10, tức là hô hoán đúng cái
        # mối nguy mà khoá danh tính sinh ra để bắt, trong ca vô hại và PHỔ BIẾN
        # nhất (audit vòng 3: 7/12 lần đua). Chỉ còn con cháu là đáng hỏi.
        # Mỗi nền một PHÉP ĐO cho câu hỏi "còn hậu duệ không", và cả hai chỉ kết
        # luận khi ĐO ĐƯỢC-VÀ-RỖNG (`None` = không đo được, tuyệt đối không đọc
        # thành rỗng — đó là lỗ vòng 7 vừa vá).
        # `_thanh_vien_nhom` là phép đo POSIX (nhóm tiến trình) nên trên Windows nó
        # LUÔN trả None. Hỏi mỗi nó thì Windows không bao giờ chạm được nhánh này:
        # ĐO ĐƯỢC trên windows-latest 13-08, `stop` một lượt ĐÃ KẾT THÚC rơi xuống
        # taskkill trên một PID không còn tồn tại, rc≠0, thành 125 "không giết được"
        # (t69 đỏ). Windows CÓ phép đo tương đương: ảnh chụp. `{}` nghĩa là không
        # tiến trình sống nào nhận `pid` làm tổ tiên, và `hien is None` ở trên đã
        # chứng minh chính `pid` đã tắt.
        if platform.system() == "Windows":
            con = _chup_cay(pid)
            rong = con == {} and job is None
        else:
            con = _thanh_vien_nhom(pid)
            rong = con == []      # [] = đã chứng minh rỗng · None = không đo được
        if rong:
            return KetGiet(True, True, "tien trinh da khong con chay")
    elif hien != khoa:
        return KetGiet(False, False,
                       "tu choi giet: khoa danh tinh KHAC (PID da bi tai dung)",
                       tu_choi=True)
    if platform.system() == "Windows":
        # Chup TRUOC khi giet: sau khi me chet, hau due mo coi khong con duong nao
        # tim lai (cung ly le nhu POSIX, xem `_chup_cay`).
        return _giet_windows(pid, khoa, con if hien is None else _chup_cay(pid), job)
    # POSIX: con được sinh với start_new_session nên pgid == pid, giết cả nhóm.
    # Ảnh chụp phải lấy TRƯỚC phát tín hiệu đầu tiên — sau đó kẻ đã setsid() là
    # không thể tìm lại (xem _chup_cay).
    # CHỐT TRƯỞNG NHÓM — `killpg` nhận PROCESS GROUP ID, còn ta đang cầm PID.
    #
    # Hai số đó chỉ bằng nhau khi tiến trình LÀ TRƯỞNG NHÓM — điều kiện mà
    # `start_new_session=True` lúc sinh con tạo ra. Chú thích ngay trên khai đúng giả
    # định ấy, nhưng KHÔNG AI KIỂM nó tại chỗ giết. Giả định không được kiểm là giả
    # định sẽ sai vào đúng ngày nó đắt nhất.
    #
    # ĐÃ ĐO: với một tiến trình sinh KHÔNG kèm `start_new_session` (pid=26072,
    # pgid=26071), `_giet_cay` gọi thẳng `killpg(26072)` — tức nhắm vào một nhóm
    # KHÔNG PHẢI nhóm của mục tiêu.
    #
    # Trên máy thường pid cỡ vài chục nghìn nên nhóm ấy hầu như không tồn tại và lỗi
    # tan thành `ProcessLookupError`. Trong PID NAMESPACE thì pid chạy từ 1 — và ở đó
    # `killpg(<số nhỏ>)` rất dễ trúng một nhóm CÓ THẬT, kể cả nhóm 1 là nhóm của chính
    # vỏ shell gọi ta. Đó khớp với triệu chứng cross-review đo được ba lượt liền: bộ
    # test chạy xong nhưng lệnh shell kế tiếp không bao giờ chạy.
    #
    # Đây đúng họ lỗi mà tệp này đã dựng chốt khoá-danh-tính để chặn ("PID bị tái dùng,
    # giết nhầm tiến trình vô can"). Chốt cũ hỏi "PID này còn là NGƯỜI CŨ không"; chốt
    # này hỏi "PID này có thật sự là CẢ NHÓM không". Thiếu vế sau thì vế trước không đủ.
    #
    # v1.35.86 (cross-review lượt 6, P1 `chot-truong-nhom-van-fail-open`) — bản vá
    # ĐẦU của chốt này ghi: "KHÔNG đo được `pgid` thì ĐI TIẾP — tiến trình có thể vừa
    # chết". Đó là FAIL-OPEN, và nó bỏ qua chốt ở ĐÚNG ca nguy hiểm nhất.
    #
    # `getpgid` không chỉ ném `ESRCH` (mục tiêu đã chết — vô hại). Nó còn ném `EPERM`
    # khi mục tiêu SỐNG nhưng ở SESSION KHÁC — tức đúng cái ca mà `killpg(pid)` bắn
    # vào nhóm của người vô can. Bản trước không phân biệt được hai ca đó, và vẫn bắn.
    #
    # Doctrine tệp này đã viết rồi: `None` (không đo được) KHÁC `False`. Tôi viết nó
    # vào chỗ khác rồi vi phạm ngay tại dòng vá.
    #
    # Chốt mới: `killpg` CHỈ chạy khi ĐO ĐƯỢC và `pgid == pid`. Không đo được thì
    # KHÔNG mua an toàn bằng cách thôi giết — vẫn giết, nhưng bằng `_giet_rieng` trên
    # ẢNH CHỤP, tức từng pid một CÓ KHOÁ DANH TÍNH. `_chup_cay` phủ chính `pid`, mọi
    # hậu duệ VÀ mọi thành viên nhóm, nên đường này không yếu hơn về tầm với.
    # Khe duy nhất mất đi, nói thẳng: tiến trình GIA NHẬP nhóm SAU lúc chụp — `killpg`
    # với tới, `_giet_rieng` thì không. Đổi một khe hẹp lấy việc thôi bắn vào nhóm 1.
    nhom_that = None
    try:
        nhom_that = os.getpgid(pid)
    except OSError:
        nhom_that = None
    if nhom_that is not None and nhom_that != pid:
        return KetGiet(False, False,
                       f"tu choi giet: pid {pid} KHONG phai truong nhom "
                       f"(pgid={nhom_that}) - killpg({pid}) se nham vao nhom KHAC",
                       tu_choi=True)
    dung_killpg = nhom_that == pid          # CHỈ True khi ĐO ĐƯỢC và bằng nhau

    anh = _chup_cay(pid)
    if not dung_killpg and not anh:
        # Không được `killpg`, mà ảnh chụp cũng rỗng/không đo được ⇒ KHÔNG còn đường
        # giết nào an toàn. Nói thật là không giết được, đừng im lặng không làm gì.
        return KetGiet(False, False,
                       "tu choi giet: pgid KHONG do duoc (khong duoc killpg) va anh "
                       "chup rong/khong do duoc - khong con duong giet an toan",
                       tu_choi=True)

    def _con_lai():
        """Ai còn sống: ảnh chụp (bắt cả kẻ đã rời nhóm) HỢP thành viên nhóm hiện
        tại (bắt cả kẻ sinh sau lúc chụp). None = không đo được ⇒ KHÔNG khẳng định.

        Khi KHÔNG dùng `killpg`, nhóm của `pid` KHÔNG phải đơn vị kế toán của ta —
        ta chưa từng bắn vào nó, và `pid` còn chẳng phải trưởng nhóm — nên phần nhóm
        đóng góp RỖNG. Đây không phải khẳng định "nhóm đã rỗng"; là "nhóm không nằm
        trong phạm vi ta nhận trách nhiệm". Ảnh chụp vẫn phủ cả thành viên nhóm tại
        thời điểm chụp, nên phần bị bỏ đúng bằng khe đã khai ở trên."""
        nhom = _thanh_vien_nhom(pid) if dung_killpg else []
        if nhom is None or anh is None:
            return None
        return {q for q, k in anh.items() if _con_song_dung_khoa(q, k)} | set(nhom)

    if dung_killpg:
        try:
            os.killpg(pid, signal.SIGTERM)
        except (ProcessLookupError, PermissionError, OSError) as e:
            return KetGiet(False, False, f"killpg SIGTERM loi: {e}")
    if anh:
        _giet_rieng(anh, signal.SIGTERM)   # killpg không với tới kẻ đã setsid()
    for _ in range(20):  # 2 giây chờ tự chết tử tế
        time.sleep(0.1)
        # KHÔNG hỏi mỗi _con_song(pid): mẹ chết KHÔNG chứng minh cháu chết. Cũng
        # không killpg(0): nhóm còn tồn tại chừng nào zombie chưa được thu hồi.
        con = _con_lai()
        if con is None:
            # Không đo được: chỉ dám khẳng định về MẸ, ca_cay=False để phía gọi
            # trả 125 chứ không nói dối bằng 124.
            if not _con_song(pid):
                return KetGiet(True, False, "SIGTERM: me da chet, KHONG do duoc cay")
            continue
        if not con:
            return KetGiet(True, True, "SIGTERM: cay da sach")
    if dung_killpg:
        try:
            os.killpg(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass                   # nhóm đã sạch giữa chừng
        except OSError as e:
            return KetGiet(False, False, f"killpg SIGKILL loi: {e}")
    if anh:
        _giet_rieng(anh, signal.SIGKILL)
    time.sleep(0.3)
    # KIỂM LẠI kể cả sau SIGKILL: tiến trình ở trạng thái D (chờ I/O) không chết
    # ngay, và báo "đã tắt" lúc nó còn sống là đúng thứ lỗi vừa bắt được ở Windows.
    con = _con_lai()
    if con is None:
        return KetGiet(not _con_song(pid), False,
                       "SIGKILL: KHONG do duoc cay - KHONG khang dinh ca cay")
    if not con:
        return KetGiet(True, True, "SIGKILL: cay da sach")
    return KetGiet(pid not in con, False,
                   f"SIGKILL: con {len(con)} tien trinh song {sorted(con)[:5]}")


# -------------------------------------------------------------------- các chốt

class Chan(Exception):
    """Một chốt chặn. Mang theo mã thoát để phía gọi phân biệt được."""

    def __init__(self, ma: int, thong_diep: str, probe: dict | None = None):
        super().__init__(thong_diep)
        self.ma = ma
        self.thong_diep = thong_diep
        self.probe = probe


def chot_workspace(ws: str) -> str:
    d = Path(ws).expanduser()
    if not d.is_dir():
        raise Chan(MA_THAM_SO, f"workspace khong phai thu muc: {ws}")
    rc, top, err = _git_mot_dong(d, "rev-parse", "--show-toplevel")
    if rc != 0 or not top:
        raise Chan(MA_GIT, f"khong doc duoc repo tai {d}: {err or 'git that bai'}")
    return str(Path(top).resolve())


def _probe_workspace(ws: str) -> dict:
    git_meta = Path(ws) / ".git"
    try:
        if git_meta.is_file():
            return {"trang_thai": "DO", "chi_tiet": "git worktree", "ma": "git_worktree"}
        if git_meta.is_dir():
            return {"trang_thai": "DAT", "chi_tiet": ".git la thu muc"}
    except OSError as e:
        return {"trang_thai": "KHONG_DO_DUOC", "chi_tiet": type(e).__name__}
    return {"trang_thai": "KHONG_DO_DUOC", "chi_tiet": ".git khong phai tep/thu muc"}


def _probe_ghi(ws: str) -> dict:
    tep = None
    try:
        with tempfile.NamedTemporaryFile(prefix=".launcher-probe-", dir=ws, delete=False) as f:
            tep = Path(f.name)
            f.write(b"LAUNCHER_WRITE_PROBE\n")
            f.flush()
        if tep.read_bytes() != b"LAUNCHER_WRITE_PROBE\n":
            return {"trang_thai": "DO", "chi_tiet": "ghi/readback lech"}
        tep.unlink()
        tep = None
        return {"trang_thai": "DAT", "chi_tiet": "ghi-readback-xoa thanh cong"}
    except OSError as e:
        return {"trang_thai": "DO", "chi_tiet": f"ghi workspace: {type(e).__name__}"}
    finally:
        if tep is not None:
            try:
                tep.unlink()
            except OSError:
                pass


def _probe_spawn(chuong_trinh: str, ws: str) -> dict:
    try:
        p = _chay_van_ban_an_toan([chuong_trinh, "--version"], cwd=ws, timeout=30)
    except (OSError, subprocess.SubprocessError) as e:
        # F4 P2: CHỈ lỗi exec (CPython ném qua errpipe kèm filename = tệp exec) mang errno để chuyển ứng viên;
        # lỗi communicate/pipe/chdir(cwd) không mang filename ấy. Windows: CreateProcess không đặt filename.
        loi_exec = getattr(e, "filename", None) == chuong_trinh
        return {"trang_thai": "DO", "chi_tiet": f"spawn --version: {type(e).__name__}", "errno": e.errno if loi_exec else None}
    ra = (p.stdout or "") + (p.stderr or "")
    if p.returncode == 0 and bool(ra.strip()):
        return {"trang_thai": "DAT", "chi_tiet": f"rc=0; output={len(ra.encode('utf-8'))}B"}
    return {"trang_thai": "DO", "chi_tiet": f"rc={p.returncode}; output={len(ra)} ky tu"}


# wp1884 §2/§3.1: chín cặp đóng của bộ đọc trust; mục `claude_trust` ngoài tập này KHÔNG được sinh cặp thứ 10.
_CAP_TRUST_CLAUDE = frozenset({("DAT", "exact_entry"), ("DO", "explicit_false"), *(("KHONG_DO_DUOC", c) for c in (
    "workspace_invalid", "custom_profile", "profile_mismatch", "config_missing", "config_unreadable", "config_invalid", "entry_missing"))})


def _chuan_hoa_trust_claude(kq) -> dict:
    """Méo dạng (phi-dict, thiếu/phi-chuỗi `trang_thai`/`chi_tiet`, cặp ngoài bảng) ⇒ `config_invalid`; không ném."""
    if (isinstance(kq, dict) and type(kq.get("trang_thai")) is str and type(kq.get("chi_tiet")) is str
            and (kq["trang_thai"], kq["chi_tiet"]) in _CAP_TRUST_CLAUDE):
        return kq
    return {"trang_thai": "KHONG_DO_DUOC", "chi_tiet": "config_invalid"}


def _trust_claude_dat(probe) -> bool:
    """wp1884 §3.2: chỉ `DAT/exact_entry` cho phóng Claude; `--bo-qua-probe` không đổi được điều này."""
    tr = probe.get("claude_trust") if isinstance(probe, dict) else None
    return isinstance(tr, dict) and (tr.get("trang_thai"), tr.get("chi_tiet")) == ("DAT", "exact_entry")


def _probe_trust_claude(ws: str, home: Path | None = None) -> dict:
    # wp1884 §3.1: probe `run` đọc qua bộ đọc ngoại tuyến duy nhất; bộ đọc `.claude.json` cũ song song đã gỡ.
    return _doc_trust_claude(ws, home)


_META_TRUST: contextvars.ContextVar[dict | None] = contextvars.ContextVar("_META_TRUST", default=None)


def _doc_trust_claude(ws, home=None) -> dict:
    """wp1769 A1 / wp1737 T1: bộ đọc trust ngoại tuyến Claude (chín cặp đóng, dừng ở nguyên nhân đầu, không cache/ghi).
    `run` đọc qua `_probe_trust_claude`, `check` không đọc trust; `_META_TRUST` ghi `workspace`/`profile_kind` từ cùng phép quan sát cho `preflight`."""
    def kd(ct, tt="KHONG_DO_DUOC"):
        return {"trang_thai": tt, "chi_tiet": ct}
    def khong_trung(cap):   # khoá trùng ở MỌI object là lỗi dữ liệu, kể cả cùng giá trị
        if len({k for k, _ in cap}) != len(cap):
            raise ValueError("khoa trung")
        return dict(cap)
    loi = (OSError, RuntimeError, ValueError, TypeError)
    try:
        goc = Path(ws).resolve(strict=True)
        hop_le = goc.is_dir()
    except loi:
        hop_le = False
    if not hop_le:
        return kd("workspace_invalid")
    (m_ := _META_TRUST.get()) is not None and m_.update(workspace=str(goc))
    if "CLAUDE_CONFIG_DIR" in os.environ:
        m_ is not None and m_.update(profile_kind="custom")
        return kd("custom_profile")
    m_ is not None and m_.update(profile_kind="default")
    try:
        nha = Path(Path.home() if home is None else home)
        nha_ok = nha.is_absolute() and nha.is_dir()
    except loi:
        nha_ok = False
    if not nha_ok:
        return kd("profile_mismatch")
    try:
        with open(nha / ".claude.json", "rb") as f:
            tho = f.read()
    except FileNotFoundError:
        return kd("config_missing")
    except OSError:
        return kd("config_unreadable")
    try:   # `parse_constant=int`: NaN/Infinity là hằng phi chuẩn, `int` ném ValueError cho cả ba
        du = json.loads(tho.decode("utf-8"), object_pairs_hook=khong_trung, parse_constant=int)
    except (ValueError, RecursionError):
        return kd("config_invalid")
    if not isinstance(du, dict) or not isinstance(du.get("projects", {}), dict):
        return kd("config_invalid")
    if "projects" not in du:
        return kd("entry_missing")
    la_win = platform.system() == "Windows"
    khoa, gap = str(goc), lambda p: p.replace("\\", "/") if la_win else p
    nhom = [v for k, v in du["projects"].items() if gap(k) == gap(khoa)]
    if not nhom:
        return kd("entry_missing")
    if any(not isinstance(v, dict) for v in nhom):
        return kd("config_invalid")
    if any("hasTrustDialogAccepted" not in v for v in nhom):
        return kd("entry_missing" if len(nhom) == 1 else "config_invalid")
    gts = [v["hasTrustDialogAccepted"] for v in nhom]
    if any(type(g) is not bool or g is not gts[0] for g in gts):
        return kd("config_invalid")
    return kd("exact_entry", "DAT") if gts[0] else kd("explicit_false", "DO")


_BIEN_PROFILE_CLAUDE = ("CLAUDE_CONFIG_DIR", "HOME", "USERPROFILE", "HOMEDRIVE", "HOMEPATH")   # wp1885 F19
_LY_DO_TROI_PROFILE = "moi truong profile Claude thay doi giua probe va phong"   # cố định: không tên, không giá trị biến


def _chup_bien_profile(env, windows=None) -> tuple:
    """wp1885 F19: dấu `(tên, có mặt, giá trị)` của 5 biến profile Claude — vắng ≠ chuỗi rỗng ≠ giá trị.
    `os.environ` Windows đã tự gấp hoa thường; mapping thường trên Windows gấp theo `upper()`, trùng khoá ⇒ CONFLICT."""
    win = (platform.system() == "Windows") if windows is None else bool(windows)
    if not win or env is os.environ:
        return tuple((k, k in env, env.get(k)) for k in _BIEN_PROFILE_CLAUDE)
    nhom = {k: [] for k in _BIEN_PROFILE_CLAUDE}
    for ten, gia_tri in env.items():
        nhom.get(str(ten).upper(), []).append(gia_tri)
    return tuple((k, False, None) if not v else (k, True, v[0]) if len(v) == 1 else (k, "CONFLICT", None)
                 for k, v in nhom.items())   # CONFLICT: fail-closed, luôn khác dấu chụp từ os.environ (chỉ mang bool)


# wp1906, `run --tam-trust-claude LY_DO`: sổ `<nhà>/.claude.json.tl-tam-trust/<id>.json` khai Ý ĐỊNH trước mỗi lần sửa cấu hình (`pha`, băm trước `sha_a`, băm sau
# `sha_b`), nên launcher chết ở bước nào thì lượt sau vẫn biết trust là của ta hay của người dùng. `<id>.bak` chỉ để người đọc; máy KHÔNG chép đè nó về.
_KHOA_TRUST, _CHO_KHOA_TRUST_GIAY, _KHOA_CU_GIAY, _GIU_KHOA_TOI_DA_GIAY = "hasTrustDialogAccepted", 10.0, 30.0, 5.0
_KIEU_SO_TRUST = {"goc": str, "pid": int, "khoa": str, "may": str, "co_muc": bool, "co_projects": bool, "pha": str, "sha_a": str, "sha_b": str}


class _LoiTrustTam(Exception): """Lý do cố định, không mang nội dung `.claude.json`."""   # noqa: E701


def _tep_trust(nha: Path) -> tuple[Path, Path]: return nha / ".claude.json", nha / ".claude.json.tl-tam-trust"   # noqa: E704


@contextlib.contextmanager
def _khoa_cau_hinh_claude(tep: Path):
    """Cùng giao thức với Claude Code (proper-lockfile): thư mục `<tệp>.lock`, chủ sống làm mới `mtime`. Khoá quá
    `_KHOA_CU_GIAY` không ai làm mới là khoá mồ côi. Trả hàm hỏi "còn đúng khoá của ta, còn trong hạn giữ"."""
    khoa, het = tep.with_name(tep.name + ".lock"), time.monotonic() + _CHO_KHOA_TRUST_GIAY
    dau = lambda: (lambda s: (s.st_ino, s.st_mtime_ns))(os.stat(khoa))   # noqa: E731
    while True:
        try:
            os.mkdir(khoa)
            cua_ta, bat_dau = dau(), time.monotonic()
            break
        except OSError as e:   # Windows trả PermissionError khi thư mục khoá đang chờ xoá
            if not isinstance(e, (FileExistsError, PermissionError)) or time.monotonic() >= het:
                raise _LoiTrustTam("khong lay duoc khoa .claude.json.lock") from None
            with contextlib.suppress(OSError):
                if time.time() - os.stat(khoa).st_mtime > _KHOA_CU_GIAY: os.rmdir(khoa)   # noqa: E701
            time.sleep(0.05)
    con_giu = lambda han=_GIU_KHOA_TOI_DA_GIAY: dau() == cua_ta and time.monotonic() - bat_dau < han   # noqa: E731
    try:
        yield con_giu
    except (OSError, ValueError, TypeError, AttributeError, RecursionError) as e:
        raise _LoiTrustTam(f"khong sua duoc .claude.json hoac so trust tam: {type(e).__name__}") from None
    finally:
        with contextlib.suppress(OSError):
            if con_giu(float("inf")): os.rmdir(khoa)   # noqa: E701 — bị tiến trình khác chiếm lại thì khoá ấy không còn là của ta


def _doc_cau_hinh_claude(tho: bytes) -> dict:
    def khong_trung(muc):
        if len(dict(muc)) != len(muc): raise ValueError("khoa trung")   # noqa: E701
        return dict(muc)
    du = json.loads(tho.decode("utf-8"), object_pairs_hook=khong_trung, parse_constant=int)
    if not all(isinstance(x, dict) for x in (du, du.get("projects", {}), *du.get("projects", {}).values())):
        raise ValueError("sai dang")
    return du


def _dung_cau_hinh_claude(du: dict) -> bytes:
    moi = json.dumps(du, ensure_ascii=False, indent=2).encode("utf-8")
    if _doc_cau_hinh_claude(moi) != du: raise ValueError("ghi lai lech")   # noqa: E701
    return moi


def _gap_duong(p: str) -> str: return p.replace("\\", "/") if platform.system() == "Windows" else p   # noqa: E704
def _nhom_trust(du: dict, goc: str, chi_dang_bat=False) -> list[str]:
    return [k for k, v in du.get("projects", {}).items() if _gap_duong(k) == _gap_duong(goc) and (not chi_dang_bat or v.get(_KHOA_TRUST) is True)]


def _thay_cau_hinh_claude(tep: Path, tho: bytes, moi: bytes, con_giu) -> None:
    """Thay nguyên tử, chỉ khi khoá còn là của ta và tệp còn đúng byte đã đọc."""
    for con_lai in range(20, -1, -1):
        if not con_giu() or tep.is_symlink() or tep.read_bytes() != tho:
            raise _LoiTrustTam(".claude.json hoac khoa doi trong luc sua")
        try:
            con_giu.da_thay = True
            return _ghi_tep_0600(tep, moi)
        except OSError as e:   # ném trước `os.replace` xong ⇒ tệp chưa đổi. Windows: tệp đang được tiến trình khác mở thì thử lại
            con_giu.da_thay = False
            if not con_lai or not isinstance(e, PermissionError): raise   # noqa: E701
            time.sleep(0.05)


def _dau_cau_hinh_claude(tep: str):
    with contextlib.suppress(OSError): return (lambda s: (s.st_ino, s.st_mtime_ns))(os.stat(tep))   # noqa: E701


def _co_so_trust() -> bool:
    """Không khoá, không đọc cấu hình; không đo được ⇒ coi là CÓ."""
    try:
        return bool(os.lstat(_tep_trust(Path.home())[1]))
    except (OSError, RuntimeError) as e:   # RuntimeError: không có nhà, chốt trust tự chặn
        return not isinstance(e, (FileNotFoundError, RuntimeError))


def _doc_so_trust(nha: Path) -> list[tuple[Path, dict | None]]:
    """Mọi sổ trust tạm; sổ hỏng ⇒ None. Thư mục sổ là liên kết hay không đọc được ⇒ ném."""
    d, ra = _tep_trust(nha)[1], []
    try: st = os.lstat(d)   # noqa: E701
    except FileNotFoundError: return ra   # noqa: E701
    if not stat.S_ISDIR(st.st_mode) or getattr(st, "st_file_attributes", 0) & 0x400:
        raise ValueError("khong phai thu muc that")
    for ten in sorted(x for x in os.listdir(d) if x.endswith(".json")):
        try:
            so = json.loads((d / ten).read_text(encoding="utf-8"))
            dung = type(so) is dict and all(type(so.get(k)) is t and (t is bool or so[k]) for k, t in _KIEU_SO_TRUST.items()) and 0 < so["pid"] < 2**31 and so["pha"] in ("cho_them", "da_them", "cho_go")
        except ValueError:
            dung = False
        ra.append((d / ten, so if dung else None))
    return ra


def _launcher_song(so: dict) -> bool | None:
    """Trạng thái tiến trình launcher: True (sống), False (đã chết), None (không đo được)."""
    pid = so.get("launcher_pid")
    if type(pid) is not int or not (0 < pid < 2**31):
        return None
    khoa = so.get("launcher_khoa_danh_tinh")
    if not isinstance(khoa, str) or not khoa:
        return None
    may, hien_may = so.get("launcher_may"), platform.node()
    if not isinstance(may, str) or not may or not hien_may or may != hien_may:
        return None
    if platform.system() != "Linux":
        return None
    if re.fullmatch(r"linux:[0-9]+", khoa) is None:
        return None
    try:
        noi_dung = Path(f"/proc/{pid}/stat").read_text(encoding="latin-1")
    except (FileNotFoundError, ProcessLookupError):
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except OSError:
            return None
        return None
    except OSError:
        return None
    try:
        sau = noi_dung[noi_dung.rindex(")") + 2:].split()
        trang_thai, starttime = sau[0], sau[19]
    except (ValueError, IndexError):
        return None
    if trang_thai == "Z":
        return False
    if f"linux:{starttime}" != khoa:
        return False
    return True


def _launcher_da_chet(so: dict) -> bool:
    """True chỉ khi CHỨNG MINH được: PID không còn, hoặc PID đã thuộc tiến trình khác. Không đo được ⇒ False."""
    if so["may"] != platform.node(): return False   # noqa: E701
    if platform.system() == "Windows": return _song_windows(so["pid"], so["khoa"]) is False   # noqa: E701
    try: os.kill(so["pid"], 0)   # noqa: E701
    except OSError as e: return isinstance(e, ProcessLookupError)   # noqa: E701
    hien = _khoa_danh_tinh(so["pid"])
    return bool(hien) and hien != so["khoa"]


def _ghi_so_trust(p: Path, so: dict, pha: str, a: bytes, b: bytes) -> None:
    so.update(pha=pha, sha_a=hashlib.sha256(a).hexdigest(), sha_b=hashlib.sha256(b).hexdigest())
    p.parent.mkdir(mode=0o700, exist_ok=True)   # con đang chạy có thể đã xoá thư mục sổ
    _ghi_tep_0600(p, json.dumps(so, ensure_ascii=False).encode("utf-8"))


def _xoa_so_trust(p: Path) -> None:
    p.with_suffix(".bak").unlink(missing_ok=True)   # `.json` xoá sau cùng: không bao giờ còn `.bak` mồ côi
    p.unlink(missing_ok=True)
    with contextlib.suppress(OSError): p.parent.rmdir()   # noqa: E701


def _go_mot_trust_tam(tep: Path, p: Path, so: dict, con_giu, cua_ta=False) -> bool:
    """Gỡ trust mà sổ chứng minh là của ta, đọc lại tệp, rồi xoá sổ. False: trust đang có không chắc của ai, giữ cả hai."""
    tho = tep.read_bytes() if os.path.lexists(tep) else b"{}"
    du = _doc_cau_hinh_claude(tho)
    if bat := _nhom_trust(du, so["goc"], True):
        bam = hashlib.sha256(tho).hexdigest()
        if not (cua_ta or so["pha"] == "da_them" or bam == {"cho_them": so["sha_b"], "cho_go": so["sha_a"]}.get(so["pha"])):
            return False
        pj = du["projects"]
        for k in bat:
            del pj[k][_KHOA_TRUST]
            if not pj[k] and not so["co_muc"]: del pj[k]   # noqa: E701
        if not pj and not so["co_projects"]: del du["projects"]   # noqa: E701
        moi = _dung_cau_hinh_claude(du)
        _ghi_so_trust(p, so, "cho_go", tho, moi)
        _thay_cau_hinh_claude(tep, tho, moi, con_giu)
        if _nhom_trust(_doc_cau_hinh_claude(tep.read_bytes()), so["goc"], True):
            raise ValueError("trust van con")
    with contextlib.suppress(OSError): _xoa_so_trust(p)   # noqa: E701 — trust đã gỡ rồi; sổ xoá không được thì còn trong danh sách sót
    return not os.path.lexists(p)


def _don_trust_tam(nha: Path, con_giu) -> list[tuple[Path, dict | None]]:
    """Gỡ trust của launcher đã CHẾT; trả các sổ còn lại. Người gọi giữ khoá."""
    return [(p, so) for p, so in _doc_so_trust(nha) if not (so and _launcher_da_chet(so) and _go_mot_trust_tam(_tep_trust(nha)[0], p, so, con_giu))]


def _chan_neu_vuong(con: list, goc: str) -> None:
    if any(so is None or _gap_duong(so["goc"]) == _gap_duong(goc) for _, so in con):
        raise _LoiTrustTam("workspace dang co trust tam cua luot khac hoac co so hong; chay `launcher.py don-trust-tam`")


def _chan_dung_ke_trust(ws: str, probe: dict, co_so: bool, tep: str) -> None:
    """Lượt không tự xét sổ. Có thư mục sổ: xét sổ và đọc lại trust trong một lần giữ khoá. Không có: đọc lại không khoá, chỉ nhận khi sau đó vẫn
    không có thư mục sổ và cấu hình chưa đổi từ trước lần đọc (cấp hay gỡ trust tạm nào cũng thay tệp; sổ có trước và mất sau trust)."""
    nha = Path.home()
    try:
        for _ in range(20):
            dau = _dau_cau_hinh_claude(tep)
            with _khoa_cau_hinh_claude(_tep_trust(nha)[0]) if co_so else contextlib.nullcontext():
                if co_so: _chan_neu_vuong(_doc_so_trust(nha), str(Path(ws).resolve()))   # noqa: E701
                probe["claude_trust"] = _probe_trust_claude(ws, nha)
                if not _trust_claude_dat(probe): raise _LoiTrustTam("doc lai trust cua workspace khong con dat")   # noqa: E701
            if co_so or not ((co_so := _co_so_trust()) or dau != _dau_cau_hinh_claude(tep)): return   # noqa: E701
        raise _LoiTrustTam(".claude.json doi lien tuc")
    except _LoiTrustTam as e:
        raise Chan(MA_PROBE, f"trust tam: {e}", probe) from None


class _TrustTam:
    def __init__(self, ly_do: str):
        self.so = {"tam_trust_ly_do": ly_do, "tam_trust_da_them": False, "tam_trust_da_go": None, "tam_trust_preflight_sau": None}
        self.nha = self.goc = self.giu = self.luot = None

    def cap(self, ws: str) -> None:
        """`entry_missing` thì thêm, `exact_entry` thì xét sổ rồi giữ; kết quả khác để chốt trust sẵn có quyết."""
        kq = _probe_trust_claude(ws)
        if kq["chi_tiet"] not in ("entry_missing", "exact_entry"): return   # noqa: E701
        self.nha, self.goc = Path.home(), str(Path(ws).resolve())
        try:
            with _khoa_cau_hinh_claude(_tep_trust(self.nha)[0]) as con_giu:
                _chan_neu_vuong(_don_trust_tam(self.nha, con_giu), self.goc)
                kq = _probe_trust_claude(ws, self.nha)
                if kq["chi_tiet"] == "entry_missing": self._them(con_giu)   # noqa: E701
        except _LoiTrustTam as e:
            raise Chan(MA_PROBE, f"trust tam: {e}", {"claude_trust": kq}) from None

    def _them(self, con_giu) -> None:
        tep, thu_muc = _tep_trust(self.nha)
        tho = tep.read_bytes()
        du = _doc_cau_hinh_claude(tho)
        nhom, toi = _nhom_trust(du, self.goc), _khoa_danh_tinh(os.getpid())
        if not toi or any(_KHOA_TRUST in du["projects"][k] for k in nhom):   # vế hai: có người vừa đặt trust sau lần hỏi, không ghi đè
            raise ValueError("khong do duoc danh tinh launcher, hoac trust vua doi")
        so = {"goc": self.goc, "pid": os.getpid(), "khoa": toi, "may": platform.node(), "co_muc": bool(nhom), "co_projects": "projects" in du}
        du.setdefault("projects", {}).setdefault(nhom[0] if nhom else _gap_duong(self.goc), {})[_KHOA_TRUST] = True
        moi = _dung_cau_hinh_claude(du)
        p, con_giu.da_thay = thu_muc / f"{uuid.uuid4().hex}.json", False
        try:
            _ghi_so_trust(p, so, "cho_them", tho, moi)
            _ghi_tep_0600(p.with_suffix(".bak"), tho)
            _thay_cau_hinh_claude(tep, tho, moi, con_giu)
            self.giu = (p, so)
            _ghi_so_trust(p, so, "da_them", tho, moi)
        except BaseException:   # chưa thay cấu hình ⇒ chỉ bỏ sổ, KHÔNG đụng trust đang có trong tệp (kể cả khi trùng byte với bản của ta)
            if self.giu is None and not (con_giu.da_thay and tep.read_bytes() == moi): _xoa_so_trust(p)   # noqa: E701
            else: self.giu = (p, so)   # noqa: E701
            raise
        finally:
            self.so["tam_trust_da_them"] = self.giu is not None

    def go(self) -> dict:
        """Gỡ, chứng minh bằng đọc lại trong khoá; không ném. Mỗi lượt chỉ thử MỘT lần: sổ, đầu ra và mã thoát nói cùng một kết quả."""
        if self.giu is None: return self.so   # noqa: E701
        tep = _tep_trust(self.nha)[0]
        try:
            with _khoa_cau_hinh_claude(tep) as con_giu:
                _go_mot_trust_tam(tep, *self.giu, con_giu, cua_ta=True)
            self.giu, self.so["tam_trust_da_go"] = None, True
        except (_LoiTrustTam, KeyboardInterrupt) as e:
            self.so["tam_trust_da_go"] = False
            with contextlib.suppress(OSError): print(f"CANH BAO: chua go duoc trust tam Claude ({e}); chay `launcher.py don-trust-tam`", file=sys.stderr)   # noqa: E701
        self.so["tam_trust_preflight_sau"] = _probe_trust_claude(self.goc, self.nha)["chi_tiet"]
        return self.so

    def chot(self) -> None:
        """Lưới cuối của `run`: đường thoát sớm nào chưa thử gỡ thì gỡ, rồi ghi bù vào sổ lượt."""
        if self.giu is not None and self.so["tam_trust_da_go"] is None and self.go() and self.luot:
            thu_muc, khoa_ky = self.luot
            if (so := _doc_so_an_toan(thu_muc)) is not None:   # sổ hỏng: không ghi bù, không che ngoại lệ đang lan
                ban_ghi, ctx = {**so, **self.so}, getattr(self, "_tin_hieu", None)
                _gan_truong_tin_hieu(ban_ghi, ctx)
                with contextlib.suppress(OSError, ValueError, RecursionError):   # không che lỗi gốc; M02: sổ đọc được mà không ký/ghi lại được
                    _ghi_so(thu_muc, ban_ghi, khoa_ky)
                    _dong_bo_so(thu_muc, ban_ghi, khoa_ky, ctx)


def _voi_trust_tam(ham):
    @functools.wraps(ham)
    def boc(a):
        ly_do = getattr(a, "tam_trust_claude", None)
        if ly_do is not None:
            if not ly_do.strip() or not ly_do.isprintable():
                raise Chan(MA_THAM_SO, "--tam-trust-claude can ly do khac rong, mot dong")
            if not (a.expected_repo and a.expected_root_commit and a.require_clean):
                raise Chan(MA_THAM_SO, "--tam-trust-claude chi dung cho clone sach: can --expected-repo, --expected-root-commit, --require-clean")
            a.trust_tam = _TrustTam(ly_do.strip())
            a.trust_tam._tin_hieu = getattr(a, "_tin_hieu", None)
        try:
            return ham(a)
        finally:
            if (ctx := getattr(a, "_tin_hieu", None)) is not None:
                ctx["hoan"] = True
            if ly_do is not None:
                a.trust_tam.chot()
    return boc


def lenh_don_trust_tam(a) -> int:
    con = []
    if _co_so_trust():
        try:
            with _khoa_cau_hinh_claude(_tep_trust(Path.home())[0]) as con_giu:
                con = _don_trust_tam(Path.home(), con_giu)
                con or shutil.rmtree(_tep_trust(Path.home())[1], ignore_errors=True)   # không còn sổ: thư mục rỗng hay tệp ghi dở của lượt chết
        except _LoiTrustTam as e:
            raise Chan(MA_TRUST_TAM_CHUA_GO, f"trust tam: {e}; so con lai: {sorted(map(str, _tep_trust(Path.home())[1].glob('*.json')))}") from None
    for p, _ in con:
        print(f"CON SOT    : {p} (luot dang song, may khac, so hong, hoac khong chac trust cua ai: tu xem roi xoa tep nay)")
    print(f"KET LUAN  : con {len(con)} trust tam")
    return MA_TRUST_TAM_CHUA_GO if con else MA_OK


def _probe_cho_so(ds: dict) -> dict:
    return {ten: {"trang_thai": kq["trang_thai"], "chi_tiet": kq["chi_tiet"]}
            for ten, kq in ds.items()}


def chay_cac_probe(ws: str, lenh: list[str], bo_qua: str | None,
                   qd: dict | None = None, dd: dict | None = None) -> tuple[dict, str | None]:
    # wp1335 T1: tập probe agent lấy từ `_quyet_dinh_agent`, CÙNG nguồn với định danh `run.json`.
    qd = _quyet_dinh_agent(lenh) if qd is None else qd
    ds = {"workspace": _probe_workspace(ws), "ghi": _probe_ghi(ws),
          "spawn": _probe_spawn((dd or {}).get("thuc_thi_duong_dan") or str(lenh[0]), ws)}   # F3
    # F4: điểm CHỌN tệp duy nhất. Như Popen ở base, exec ném OSError với MỌI errno ⇒ ứng viên PATH kế, băm lại
    # (`dd` đổi tại chỗ). Đã exec được mà rc khác 0 hoặc quá hạn thì không có `errno` ⇒ KHÔNG chuyển.
    dau = None   # F4 P3: như CPython, mọi ứng viên hỏng thì báo lỗi exec ĐẦU TIÊN khác ENOENT/ENOTDIR
    while ds["spawn"].get("errno") is not None and (dd or {}).get("thuc_thi_ung_vien_sau"):
        if dau is None and ds["spawn"].get("errno") not in (errno.ENOENT, errno.ENOTDIR):
            dau = (dict(dd), ds["spawn"])
        dd.update(_bam_thuc_thi(dd["thuc_thi_ung_vien_sau"][0]), thuc_thi_ung_vien_sau=dd["thuc_thi_ung_vien_sau"][1:])
        ds["spawn"] = _probe_spawn(dd["thuc_thi_duong_dan"], ws)
    if dau and ds["spawn"].get("errno") is not None:
        dd.update(dau[0]); ds["spawn"] = dau[1]
    if "claude_trust" in qd["probe_can"]:
        ds["claude_trust"] = _chuan_hoa_trust_claude(_probe_trust_claude(ws))   # wp1884: méo dạng không làm vỡ `hong`
    ly_do = bo_qua.strip() if bo_qua is not None else None
    if bo_qua is not None and not ly_do:
        raise Chan(MA_THAM_SO, "--bo-qua-probe bat buoc co ly do khac rong", ds)
    hong = {ten: kq for ten, kq in ds.items() if kq["trang_thai"] != "DAT"}
    if hong and ly_do is None:
        if ds["workspace"].get("ma") == "git_worktree":
            raise Chan(MA_WORKTREE, "workspace la git worktree; dung ban clone doc lap", ds)
        mo_ta = ", ".join(f"{ten}={kq['trang_thai']}" for ten, kq in hong.items())
        raise Chan(MA_PROBE, f"probe nang luc khong dat: {mo_ta}", ds)
    return ds, ly_do


# ------------------------------------------------- nhận diện kho, KHÔNG theo đường dẫn

def _danh_tinh_remote(url: str) -> str | None:
    """URL remote -> 'host/owner/repo'. Trả None nếu không đọc được.

    VÌ SAO KHÔNG SO CHUỖI THÔ: cùng một kho có ít nhất bốn cách viết —
      https://github.com/o/r.git · git@github.com:o/r · ssh://git@github.com/o/r
      · https://x-access-token:<token>@github.com/o/r
    So thô thì cùng một kho ra bốn danh tính khác nhau, và chốt thành vô dụng
    ngay khi ai đó đổi https sang ssh.

    CŨNG LÀ CHỖ RÒ BÍ MẬT: dạng thứ tư có TOKEN nằm ngay trong URL (CI, phiên
    remote hay dùng). Hàm này cắt phần `...@` TRƯỚC khi trả về, nên token không
    bao giờ đi vào stdout/JSON/sổ lượt chạy.
    """
    u = (url or "").strip()
    if not u:
        return None
    m = REMOTE_SCP_RE.match(u) or REMOTE_URL_RE.match(u)
    if not m:
        return None
    host, duong = m.group(1), m.group(2).strip("/")
    if duong.endswith(".git"):
        duong = duong[:-4]
    if not duong:
        return None
    return f"{host.lower()}/{duong}"


def _cac_remote(ws) -> list[str]:
    rc, out, _ = _git(ws, "remote", "-v")
    if rc != 0:
        return []
    ra = []
    for dong in out.splitlines():
        phan = dong.split()
        if len(phan) >= 2:
            d = _danh_tinh_remote(phan[1])
            if d and d not in ra:
                ra.append(d)
    return ra


def _commit_goc(ws) -> list[str]:
    """Commit gốc (không cha). Đây là vân tay BỀN NHẤT của một kho.

    Nó không đổi khi kho bị đổi tên, chuyển chủ, fork, thêm/bớt remote, hay khi
    clone về một đường dẫn khác — và đọc được KHÔNG CẦN MẠNG. Đường dẫn thì đổi
    theo từng máy; remote thì đổi theo cách clone; commit gốc thì không.
    """
    rc, out, _ = _git(ws, "rev-list", "--max-parents=0", "HEAD")
    if rc != 0:
        return []
    return [d.strip() for d in out.splitlines() if d.strip()]


def _kho_khop(thuc_te: str, mong_doi: str) -> bool:
    """So danh tính kho. `thuc_te` luôn dạng 'host/owner/repo'.

    LỖ AN NINH ĐÃ CÓ THẬT (codex đo, 12-08-2026): bản trước dùng
    `r.endswith("/" + can)`, nên `--expected-repo github.com/o/r` KHỚP với remote
    `https://evil.example/github.com/o/r.git`. Một kho do người khác dựng, đặt
    đúng cái tên đường dẫn đó, sẽ qua chốt — chốt nhận diện kho thành vô dụng
    đúng lúc cần nhất.

    Luật nay theo Ý ĐỊNH của người viết:
    · nêu HOST ('github.com/o/r' — đoạn đầu có dấu chấm) ⇒ đòi BẰNG NHAU tuyệt đối.
    · không nêu host ('o/r') ⇒ so N đoạn CUỐI, đúng bằng số đoạn người ta viết.
      Đây là lựa chọn của người dùng: không nói host thì không chặn theo host.
      Muốn chặt thì nêu host, hoặc dùng --expected-root-commit.

    So KHÔNG phân biệt hoa/thường: GitHub coi 'Owner/Repo' và 'owner/repo' là một
    kho, và bản trước chặn oan chính bản clone hợp lệ (codex đo: rc=11).
    """
    t = thuc_te.strip().lower().strip("/")
    m = mong_doi.strip().lower().strip("/")
    if not t or not m:
        return False
    doan_m = m.split("/")
    # Đếm ĐOẠN, không dò dấu chấm. Audit codex bắt được hai lối lách của bản trước:
    # · host không có dấu chấm ('localhost/o/r') bị coi là 'owner/repo' rồi khớp
    #   hậu tố với remote 'evil.example/localhost/o/r' — giả mạo lọt.
    # · một đoạn duy nhất ('r') cũng được nhận, nên bất kỳ chủ nào có kho tên 'r'
    #   đều khớp, dù help ghi rõ phải là owner/repo.
    if len(doan_m) >= 3:
        # ≥3 đoạn = người ta ĐÃ nêu host ⇒ đòi bằng nhau tuyệt đối.
        # KHÔNG bó ở đúng 3 (audit vòng 3): GitLab subgroup và GHE lồng nhau có
        # 4+ đoạn và LÀ danh tính hợp lệ. Bó ở 3 thì `--expected-repo
        # gitlab.com/nhom/nhom-con/kho` bị TỪ CHỐI dù đúng từng ký tự, kèm thông
        # điệp tự mâu thuẫn "mong doi X, thuc te [X]" — người đọc đi tìm lỗi ở
        # remote chứ không ở chốt. Và người dùng GitLab/GHE mất hẳn lựa chọn
        # neo-theo-host. Bằng-nhau-tuyệt-đối nên tính an ninh không đổi.
        return t == m
    if len(doan_m) != 2:
        return False                       # 1 đoạn = viết sai, KHÔNG đoán
    doan_t = t.split("/")
    return len(doan_t) > 2 and doan_t[-2:] == doan_m


def tim_workspace(chi_dinh: str | None) -> str:
    """Tìm gốc repo mà KHÔNG cần ai truyền đường dẫn tuyệt đối.

    Thứ tự: --workspace  ->  $TL_WORKSPACE  ->  thư mục hiện tại.
    Rồi luôn hỏi git `rev-parse --show-toplevel`, nên đứng ở thư mục con cũng ra
    đúng gốc. Đây là thứ chạy giống nhau ở máy bạn, máy đồng nghiệp, và container
    của phiên remote - nơi kho được clone vào một đường dẫn không ai biết trước.
    """
    goc = chi_dinh or os.environ.get("TL_WORKSPACE") or os.getcwd()
    return chot_workspace(goc)


def chot_kho(ws: str, kho_mong_doi: str | None, goc_mong_doi: str | None) -> dict:
    """Neo DANH TÍNH kho, thay cho việc neo đường dẫn."""
    remotes = _cac_remote(ws)
    goc = _commit_goc(ws)
    if kho_mong_doi:
        can = kho_mong_doi.strip().lower().rstrip("/")
        if can.endswith(".git"):
            can = can[:-4]
        khop = any(_kho_khop(r, can) for r in remotes)
        if not khop:
            raise Chan(MA_KHO, f"kho lech: mong doi {can}, thuc te {remotes or '(khong co remote)'}")
    if goc_mong_doi:
        can = goc_mong_doi.strip().lower()
        if not SHA_RE.match(can):
            raise Chan(MA_THAM_SO, f"--expected-root-commit khong phai sha40: {goc_mong_doi}")
        if can not in goc:
            raise Chan(MA_KHO, f"commit goc lech: mong doi {can}, thuc te {goc or '(khong doc duoc)'}")
    return {"remotes": remotes, "commit_goc": goc}


def chot_head(ws: str, mong_doi: str) -> str:
    rc, sha, err = _git_mot_dong(ws, "rev-parse", "HEAD")
    if rc != 0 or not SHA_RE.match(sha):
        raise Chan(MA_GIT, f"khong doc duoc HEAD (rc={rc}): {err or sha!r}")
    if mong_doi and sha != mong_doi.strip().lower():
        raise Chan(MA_HEAD, f"HEAD lech: mong doi {mong_doi}, thuc te {sha}")
    return sha


def chot_ref(ws: str, mong_doi: str | None) -> str:
    rc, ref, err = _git_mot_dong(ws, "rev-parse", "--abbrev-ref", "HEAD")
    if rc != 0 or not ref:
        raise Chan(MA_GIT, f"khong doc duoc ref (rc={rc}): {err}")
    if mong_doi and ref != mong_doi.strip():
        raise Chan(MA_REF, f"ref lech: mong doi {mong_doi}, thuc te {ref}")
    return ref


def chot_sach(ws: str, bat_buoc: bool) -> str:
    rc, out, err = _git(ws, "status", "--porcelain=v1", "--untracked-files=all")
    if rc != 0:
        raise Chan(MA_GIT, f"khong doc duoc trang thai worktree (rc={rc}): {err.strip()}")
    ban = out.strip()
    if bat_buoc and ban:
        so = len(ban.splitlines())
        raise Chan(MA_BAN, f"worktree KHONG sach ({so} muc) - tu choi chay mo ho")
    return ban


def chot_prompt(duong: str | None, sha_mong_doi: str | None) -> str | None:
    """Neo prompt: tệp phải có, không rỗng, và sha256 phải khớp.

    Rỗng bị chặn riêng: một tệp prompt rỗng vẫn có sha256 hợp lệ, nên chỉ so sha
    thì "gửi prompt rỗng" là một lượt chạy hợp lệ về hình thức mà vô nghĩa thật.
    """
    if duong is None and sha_mong_doi is None:
        return None
    if duong is None or sha_mong_doi is None:
        raise Chan(MA_THAM_SO, "phai co CA --prompt-file lan --expected-prompt-sha256")
    p = Path(duong).expanduser()
    if not p.is_file():
        raise Chan(MA_PROMPT, f"khong thay tep prompt: {p}")
    b = p.read_bytes()
    if not b.strip():
        raise Chan(MA_PROMPT, f"tep prompt RONG: {p}")
    sha = hashlib.sha256(b).hexdigest()
    md = sha_mong_doi.strip().lower()
    if not SHA256_RE.match(md):
        raise Chan(MA_THAM_SO, f"--expected-prompt-sha256 khong phai sha256: {sha_mong_doi}")
    if sha != md:
        raise Chan(MA_PROMPT, f"prompt lech: mong doi {md}, thuc te {sha}")
    return sha


def chot_han(han: str | None) -> datetime | None:
    if not han:
        return None
    d = _doc_iso(han)
    if d is None:
        raise Chan(MA_THAM_SO, f"--deadline-utc khong doc duoc: {han}")
    if d <= _bay_gio():
        raise Chan(MA_HAN, f"han chot da qua: {d.isoformat()}")
    return d


def chay_cac_chot(a) -> dict:
    ws = tim_workspace(a.workspace)
    kho = chot_kho(ws, a.expected_repo, a.expected_root_commit)
    head = chot_head(ws, a.expected_head)
    ref = chot_ref(ws, a.expected_ref)
    ban = chot_sach(ws, bool(a.require_clean))
    sha_prompt = chot_prompt(a.prompt_file, a.expected_prompt_sha256)
    han = chot_han(a.deadline_utc)
    return {
        "workspace": ws, "head": head, "ref": ref, **kho,
        "worktree_sach": (ban == ""),
        "so_muc_ban": (0 if not ban else len(ban.splitlines())),
        "prompt_sha256": sha_prompt,
        "deadline_utc": (han.isoformat() if han else None),
    }


# ----------------------------------------------------------------- sổ lượt chạy

def _cap_id(run_root: Path) -> tuple[str, str]:
    """run_id đầy đủ + short_id 8 ký tự, ĐẢM BẢO chưa từng dùng trong run_root.

    Không tin "8 hex thì khó trùng": kho lượt chạy sống lâu, và một short_id trùng
    làm mọi lệnh status/stop trỏ nhầm lượt. Thà thử lại vài lần rồi bỏ cuộc.
    """
    try:
        run_root.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        # --run-root không ghi được: nói ra bằng mã thoát, đừng để traceback thô
        # rơi ra ngoài (audit codex: PermissionError WinError 5 lộ nguyên stack).
        raise Chan(MA_THAM_SO, f"khong dung duoc --run-root {run_root}: {e}") from None
    # Dọn tệp tạm mồ côi TOÀN run_root. Tên tạm riêng theo writer nên không bao
    # giờ bị ghi đè (khác tên cố định cũ vốn tự lành), và writer bị SIGKILL giữa
    # `write_text` và `os.replace` để lại rác vĩnh viễn. Phải quét từ run_root:
    # rác nằm trong thư mục của lượt ĐÃ CHẾT, mà lượt đó không ai ghi lại nữa.
    # Ban chup prompt cung quet o day: xem chu thich `cay_da_chet` trong lenh_run.
    # Khong the giu mot tep chua NOI DUNG PROMPT tren dia vo thoi han chi vi nen
    # do khong do duoc nhom tien trinh.
    try:
        for mau in ("*/run.json.*.tmp", "*/prompt.snapshot"):
            for cu in run_root.glob(mau):
                try:
                    if time.time() - cu.stat().st_mtime > 86400:
                        cu.unlink()
                except OSError:
                    pass
    except OSError:
        pass

    for _ in range(64):
        rid = uuid.uuid4().hex
        sid = rid[:8]
        da_co = {p.name.split("-", 1)[0] for p in run_root.iterdir() if p.is_dir()}
        if sid in da_co:
            continue
        # Thư mục lượt chạy tên ĐÚNG BẰNG short_id, nên `mkdir` không exist_ok
        # CHÍNH LÀ hành vi giành short_id, nguyên tử ở tầng hệ tệp.
        #
        # ĐÃ TRẢ GIÁ HAI LẦN. Bản đầu "quét rồi mkdir" có khe hở giữa hai bước.
        # Bản vá vòng 2 đổi sang mkdir độc quyền và ghi rằng khe hở đã đóng —
        # NHƯNG KHÔNG: lúc đó thư mục tên "{sid}-{rid}", nên mkdir chỉ chặn
        # trùng run_id ĐẦY ĐỦ (uuid4, 2^128 — chưa ai lo). Trùng short_id, thứ
        # làm status/stop trỏ NHẦM lượt, vẫn lọt vì hai bên ra hai tên KHÁC
        # nhau và cả hai mkdir đều thành công (audit vòng 3 ép được bằng cách
        # cho hai luồng quét xong rồi mới mkdir). Bỏ rid khỏi TÊN là sửa ở
        # tầng: không còn cách nào để hai lượt cùng sid cùng tồn tại.
        # run_id đầy đủ vẫn nằm trong run.json và `_tim_luot` vẫn tra được.
        thu_muc = run_root / sid
        try:
            thu_muc.mkdir(parents=False)
        except FileExistsError:
            continue
        except OSError as e:
            raise Chan(MA_THAM_SO, f"khong tao duoc thu muc luot chay: {e}") from None
        return rid, sid
    raise Chan(MA_VA_CHAM, "khong cap duoc short_id khong trung sau 64 lan thu")


def _tom_tat_lenh(lenh: list) -> dict:
    """Tóm tắt lệnh con để ghi sổ — KHÔNG lưu đối số nguyên văn.

    Audit codex: `list(a.lenh)` vào run.json nghĩa là token, API key hay cả prompt
    truyền qua dòng lệnh sẽ nằm lại lâu dài trong sổ, ở một tệp không ai coi là
    chỗ chứa bí mật. Giữ đủ để truy vết (chương trình gì, bao nhiêu đối số) và một
    vân tay để đối chiếu hai lượt chạy có cùng lệnh không — nhưng không phơi nội dung.
    """
    lenh = [str(x) for x in (lenh or [])]
    if not lenh:
        return {"chuong_trinh": None, "so_doi_so": 0, "van_tay": None}
    return {
        "chuong_trinh": Path(lenh[0]).name,
        "so_doi_so": len(lenh) - 1,
        "van_tay": hashlib.sha256("\x00".join(lenh).encode("utf-8")).hexdigest()[:16],
    }


def _ghi_so(thu_muc: Path, ban_ghi: dict, khoa_ky: str | None = None) -> None:
    """Ghi sổ NGUYÊN TỬ: ghi tệp tạm rồi đổi tên.

    Người đọc có thể là phiên khác / điện thoại đang poll; đọc trúng lúc ghi dở sẽ
    thấy JSON cụt. os.replace là nguyên tử trên cả POSIX lẫn Windows.
    """
    thu_muc.mkdir(parents=True, exist_ok=True)
    if khoa_ky:
        ban_ghi["chu_ky"] = ky_ban_ghi_luot(ban_ghi, khoa_ky)
    # Tên tệp tạm phải RIÊNG cho từng người ghi. Dùng chung "run.json.tmp" thì hai
    # tiến trình cùng ghi sẽ đụng nhau — trên Windows là PermissionError WinError 32
    # ngay vòng đầu (audit codex đo được khi stress hai writer).
    tam = thu_muc / f"run.json.{os.getpid()}.{uuid.uuid4().hex[:8]}.tmp"
    try:
        tam.write_text(_json_an_toan(ban_ghi, indent=2), encoding="utf-8")
        os.replace(tam, thu_muc / "run.json")
    finally:
        try:
            tam.unlink()
        except OSError:
            pass


def _doc_so(thu_muc: Path) -> dict | None:
    f = thu_muc / "run.json"
    if not f.is_file():
        return None
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def _doc_so_an_toan(thu_muc: Path) -> dict | None:
    """`_doc_so` cho đường dọn dẹp: UTF-8 hỏng hay JSON không phải `dict`/lồng quá sâu cũng là `None`, không ném."""
    try:
        so = _doc_so(thu_muc)
    except (OSError, ValueError, RecursionError):   # gồm UnicodeDecodeError; JSON lồng quá sâu ném RecursionError
        return None
    return so if isinstance(so, dict) else None


def _tim_luot(run_root: Path, dinh_danh: str) -> Path | None:
    """Tìm theo run_id đầy đủ HOẶC short_id.

    Tên thư mục CHỈ là short_id (xem `_cap_id`), nên run_id đầy đủ phải tra
    trong sổ. Thử khớp tên trước để không phải đọc mọi run.json cho ca thường.
    """
    if not run_root.is_dir():
        return None
    ds = [p for p in sorted(run_root.iterdir()) if p.is_dir()]
    for p in ds:
        if p.name == dinh_danh:
            return p
    for p in ds:
        so = _doc_so(p)
        if so and dinh_danh == so.get("run_id"):
            return p
    return None


# -------------------------------------------------------------------- lệnh chạy

def lenh_check(a) -> int:
    kq = chay_cac_chot(a)
    if a.json:
        print(json.dumps({"ok": True, "version": VERSION, **kq}, ensure_ascii=False))
    else:
        print(f"workspace : {kq['workspace']}")
        print(f"kho       : {', '.join(kq['remotes']) or '(khong co remote)'}")
        print(f"commit goc: {', '.join(c[:7] for c in kq['commit_goc']) or '(khong doc duoc)'}")
        print(f"HEAD      : {kq['head']}")
        print(f"ref       : {kq['ref']}")
        print(f"worktree  : {'sach' if kq['worktree_sach'] else str(kq['so_muc_ban']) + ' muc ban'}")
        if kq["prompt_sha256"]:
            print(f"prompt    : {kq['prompt_sha256']}")
        if kq["deadline_utc"]:
            print(f"han chot  : {kq['deadline_utc']}")
        print("KET LUAN  : QUA HET CHOT")
    return MA_OK


def _kiem_checkpoint(a, kq) -> str | None:
    path = getattr(a, "resume_checkpoint", None)
    expected = getattr(a, "expected_checkpoint_sha256", None)
    if not path and not expected:
        return None
    try:
        if (not path or not expected or not re.fullmatch(r"[0-9a-f]{64}", expected)
                or not a.expected_head or not a.expected_prompt_sha256):
            raise ValueError("missing resume anchors")
        with Path(path).open("rb") as f:
            data = f.read(4097)
        if len(data) > 4096 or hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("checkpoint changed")
        cp = json.loads(data)
        if (not isinstance(cp, dict) or type(cp.get("schema_version")) is not int
                or cp["schema_version"] != 1
                or set(cp) != {"schema_version", "checkpoint_id", "head", "prompt_sha256"}
                or not isinstance(cp["checkpoint_id"], str)
                or not re.fullmatch(r"[0-9a-f]{32}", cp["checkpoint_id"])
                or cp["head"] != kq["head"]
                or cp["prompt_sha256"] != kq["prompt_sha256"]):
            raise ValueError("resume identity mismatch")
        return cp["checkpoint_id"]
    except (OSError, ValueError, TypeError, KeyError, UnicodeError):
        raise Chan(MA_THAM_SO, "Checkpoint/HEAD/prompt không khớp; chưa materialize hoặc resume") from None


# wp748 r25 (#748 issuecomment-6378484722; đo 24-10-2026, codex-cli 0.163.0) — MODEL DO MÁY CHỦ TRẢ cho từng
# response của lượt codex. `--json`, rollout `~/.codex/sessions` và `logs_2.sqlite` đều KHÔNG có nó (rollout chỉ có
# model CẤU HÌNH); chỉ khung `response.created`/`response.completed` mà máy chủ gửi về mới mang `response.model`, và
# khung ấy chỉ lộ ra ở log trace của target `tungstenite::protocol`. Log trace thô chứa thông tin xác thực (đo được:
# 13 dòng nhắc `authorization`), nên: dòng TRACE/DEBUG và mọi dòng nối tiếp của nó KHÔNG BAO GIỜ chạm đĩa — chỉ
# {response_id, model} được giữ trong bộ nhớ. Bật trace hẹp là để giảm lượng đi qua ống; LỌC mới là chốt.
_RUST_LOG_DO_MODEL = "tungstenite::protocol=trace"
# v r25 vòng 3 (cross-review l909d R25-SEC-01/CONTRACT-07; chủ kho chọn 24-10-2026, spec r25 v2): stderr của lượt
# codex là DANH SÁCH CHO PHÉP NGUYÊN VĂN — chỉ dòng trọn vẹn bằng đúng một mục dưới đây được ghi; mọi byte khác
# bị bỏ và chỉ được ĐẾM. Vòng 1 (chặn dòng nhận ra là trace) và vòng 2 (ghi mọi thứ trước dấu hiệu log đầu tiên)
# đều phải ĐOÁN dòng nào nguy hiểm; ở đây không đoán gì: thứ chạm đĩa là hằng số trong mã.
# Đo 24-10-2026 (codex-cli 0.163.0, --json): phần không phải trace của stderr đúng bằng dòng này, 39 byte.
_STDERR_CHO_PHEP = (b"Reading additional input from stdin...",)
# v r26 (cross-review r26a R26-ALLOW-08): so NGUYÊN VĂN cả kết thúc dòng — đúng `\n` hoặc đúng một `\r\n`;
# `rstrip(b"\r\n")` cũ cắt mọi CR/LF nên `…\r\r\n` lọt qua.
_STDERR_CHO_PHEP_DONG = frozenset(x + duoi for x in _STDERR_CHO_PHEP for duoi in (b"\n", b"\r\n"))
_RE_ANSI_B = re.compile(rb"\x1b\[[0-9;?]*[ -/]*[@-~]")
_DAU_NHAN = rb"^\d{4}-\d\d-\d\dT\S+\s+TRACE\s+tungstenite::protocol: Received message "
_RE_KHUNG = re.compile(_DAU_NHAN + rb"(\{.*\})\s*$")
# v r26 vòng 2 (cross-review r26b R25-EVID-05/R26-CLASSIFY-11): MỘT DÒNG VẬT LÝ được phân loại MỘT lần, khi đã đọc
# hết mọi đoạn của nó — vá theo từng đường reviewer chỉ (token ở đầu dòng, rồi token vắt chỗ cắt, rồi sự kiện khác)
# là đúng cái bẫy "vá đúng chỗ được chỉ rồi bỏ sót đường thứ ba". Bốn đường của một dòng:
#   (1) đọc TRỌN trong một đoạn: phân loại theo `type` ĐÃ PARSE (khoá viết bằng escape cũng bắt được); dòng không
#       parse được thì tính MẤT khi có token ứng viên, còn không thì rơi về đường (4) (cross-review r26c R25-EVID-05);
#   (2) nhiều đoạn hoặc cụt ở EOF: token ứng viên ở BẤT KỲ đâu, kể cả vắt qua chỗ cắt, tính MẤT;
#   (3) không có token mà dòng mở đầu bằng header NHẬN và tiền tố xác nhận một sự kiện KHÁC: không tính;
#   (4) header NHẬN có tải trọng JSON (`{` ngay sau header) mà không xác nhận được loại: KHÔNG RÕ — không khai là
#       "mất khung", nhưng vẫn chặn DO_DUOC. Tải trọng KHÔNG mở bằng `{` (Ping/Binary…) không thể là khung response
#       (khung đo được 24-10-2026 luôn là `Received message {…}`), nên không tính — ở CẢ HAI đường đọc trọn/nhiều đoạn.
# Tìm token qua chỗ cắt: bỏ ANSI rồi bỏ MỌI khoảng trắng (token ứng viên khi ấy dài cố định, không còn `\s*` không
# chặn), giữ đuôi `_DUOI_UNG_VIEN` byte của dạng đã gọn sang đoạn sau. Gọn hoá chỉ mở rộng tập khớp — bảo thủ.
_RE_UNG_VIEN_GON = re.compile(rb'"type":"response\.(?:created|completed)"')
_RE_KHOANG_TRANG_B = re.compile(rb"\s+")
_DUOI_UNG_VIEN = 64
_RE_LOAI_DAU = re.compile(_DAU_NHAN + rb'\{\s*"type"\s*:\s*"([^"\\]*)"')
_RE_DAU_JSON = re.compile(_DAU_NHAN + rb"\{")
_TRAN_DAU_DONG = 4096         # trần phần đầu dòng giữ lại để xác nhận loại sự kiện của dòng nhiều đoạn
_TRAN_DONG = 4 << 20          # trần một lần đọc (R25-ROBUST-04)
_SU_KIEN_KHUNG = ("response.created", "response.completed")


def _la_codex(qd: dict) -> bool:
    # wp1335 F1: lọc stderr/RUST_LOG/đo model-sandbox/chờ snapshot theo `_quyet_dinh_agent`, không theo tên.
    return qd["agent_suy_ra"] == "codex"


def _loc_stderr_codex(ong, f_err, ket: list, loi: list, dem: dict | None = None) -> None:
    """Đọc stderr của con codex tới EOF, mỗi lần tối đa `_TRAN_DONG` byte. Chỉ dòng TRỌN VẸN (một đoạn, có xuống
    dòng) bằng nguyên văn một mục `_STDERR_CHO_PHEP_DONG` được ghi vào `f_err`; còn lại bỏ và đếm vào `dem`. Khung
    máy chủ chỉ nhận từ dòng trọn vẹn khớp `_RE_KHUNG` (UTF-8 chặt, id và model khác rỗng): {response_id, model,
    su_kien} vào `ket`, khử trùng theo response_id + model. Dòng bị bỏ mà là khung created/completed đọc không được
    thì đếm dem["mat"], dòng NHẬN không xác định được loại thì dem["khong_ro"] (xem bốn đường ở trên) — cả hai
    đều cấm DO_DUOC. Bộ lọc hỏng thì ghi tên lỗi vào `loi` rồi XẢ ống có giới hạn, không ghi gì."""
    dem = {} if dem is None else dem
    try:
        _loc_tung_dong(ong, f_err, ket, dem)
    except Exception as e:
        loi.append(type(e).__name__)
        with contextlib.suppress(Exception):
            for doan in iter(lambda: ong.read(_TRAN_DONG), b""):
                _dem_bo(dem, doan)   # R26-COUNT-09: byte xả đi vẫn là byte bị bỏ


def _phan_loai_khung(sach: bytes):
    """(khung | None, loại) của MỘT dòng đọc trọn: "nhan" · "ung_vien_hong" (đúng sự kiện mà id/model hỏng) ·
    "khac" (khung parse được, sự kiện khác) · None (không phải khung)."""
    k = _RE_KHUNG.match(sach)
    if not k:
        return None, None
    try:
        ev = json.loads(k.group(1).decode("utf-8"))
    except ValueError:
        return None, None
    # `_RE_KHUNG` bắt `{…}` trọn dòng nên json.loads hoặc trả dict hoặc ném — không cần kiểm kiểu ở đây.
    if ev.get("type") not in _SU_KIEN_KHUNG:
        return None, "khac"
    r = ev.get("response")
    rid, mdl = (r.get("id"), r.get("model")) if isinstance(r, dict) else (None, None)
    if not (isinstance(rid, str) and rid.strip() and isinstance(mdl, str) and mdl.strip()):
        return None, "ung_vien_hong"
    # v r27 (connector P1 #934 r4372912640): effort do MÁY CHỦ trả trong cùng khung; thiếu/sai kiểu ⇒ None, khung
    # vẫn được nhận cho model nhưng chặn DO_DUOC của effort.
    ly = r.get("reasoning")
    eff = ly.get("effort") if isinstance(ly, dict) else None
    eff = eff if isinstance(eff, str) and eff.strip() else None
    return {"response_id": rid, "model": mdl, "su_kien": ev["type"], "effort": eff}, "nhan"


def _dem_effort(dem: dict, eff) -> None:
    """Effort của MỖI khung nhận (kể cả khung trùng id): thiếu thì đếm; giá trị khác nhau giữ theo thứ tự gặp, dạng
    tuple để ảnh chụp `dict(self.dem)` của `ghi_so` không chia sẻ đối tượng đổi được với luồng đọc."""
    if eff is None:
        dem["effort_thieu"] = dem.get("effort_thieu", 0) + 1
    elif eff not in dem.get("effort", ()):
        dem["effort"] = dem.get("effort", ()) + (eff,)


def _dem_bo(dem: dict, doan: bytes) -> None:
    """Một ĐOẠN ĐỌC bị bỏ (không phải một dòng vật lý: dòng dài hơn `_TRAN_DONG` là nhiều đoạn)."""
    dem["dong_bo"] = dem.get("dong_bo", 0) + 1
    dem["byte_bo"] = dem.get("byte_bo", 0) + len(doan)


def _ghi_het(f_err, doan: bytes, dem: dict) -> None:
    """Ghi `doan` tới hết; phần CHƯA ghi được thì đếm là bỏ (R26-COUNT-09 vòng 2). Hợp đồng: `f_err` là tệp KHÔNG
    ĐỆM (`lenh_run` mở `buffering=0`), nên mỗi `write` là một lời gọi hệ thống — hoặc trả số byte đã ghi, hoặc
    ném mà không ghi byte nào của lời gọi ấy; số byte bỏ vì thế là số ĐO, không phải số đoán."""
    da = 0
    try:
        while da < len(doan):
            n = f_err.write(doan[da:])
            if not n:
                raise OSError("write tra 0 byte")
            da += n
    except ValueError:
        _dem_bo(dem, doan[da:])  # tệp đã đóng vì hậu duệ giữ ống quá hạn chờ: bỏ, không ghi lệch chỗ
    except Exception:
        _dem_bo(dem, doan[da:])
        raise


def _ket_dong(dau: bytes, so_doan: int, tron: bool, ung_vien: bool, ket: list, dem: dict) -> None:
    """Phân loại MỘT dòng vật lý đã bị bỏ, khi đã đọc hết các đoạn của nó (bốn đường ở trên)."""
    sach = _RE_ANSI_B.sub(b"", dau)
    if so_doan == 1 and tron:
        m, loai = _phan_loai_khung(sach)
        if m is not None:
            _dem_effort(dem, m.pop("effort", None))
            if not any(x["response_id"] == m["response_id"] and x["model"] == m["model"] for x in ket):
                ket.append(m)
        elif loai == "ung_vien_hong" or ung_vien:
            dem["mat"] = dem.get("mat", 0) + 1
        elif loai is None and _RE_DAU_JSON.match(sach):
            dem["khong_ro"] = dem.get("khong_ro", 0) + 1     # đường (4) của dòng đọc trọn mà không parse được
        return
    if ung_vien:
        dem["mat"] = dem.get("mat", 0) + 1
        return
    k = _RE_LOAI_DAU.match(sach)
    if k:
        try:
            loai = k.group(1).decode("utf-8")
        except UnicodeDecodeError:
            loai = None          # loại không đọc được chặt: KHÔNG xác nhận là sự kiện khác
        # Tiền tố là sự kiện ứng viên thì token gọn thường đã bắt ở `ung_vien` phía trên; còn tới được đây (chỉ dựng
        # được khi gọi thẳng) thì rơi xuống KHÔNG RÕ chứ không tha — chốt đóng, không mở.
        if loai is not None and loai not in _SU_KIEN_KHUNG:
            return
    if _RE_DAU_JSON.match(sach):
        dem["khong_ro"] = dem.get("khong_ro", 0) + 1


def _loc_tung_dong(ong, f_err, ket: list, dem: dict) -> None:
    het_dong = True              # đoạn trước kết thúc bằng xuống dòng: đoạn tới mở một dòng mới
    dau, duoi, ung_vien, so_doan = b"", b"", False, 0
    for doan in iter(lambda: ong.readline(_TRAN_DONG), b""):
        if het_dong:
            dau, duoi, ung_vien, so_doan = b"", b"", False, 0
        het_dong = doan.endswith(b"\n")
        so_doan += 1
        if so_doan == 1 and doan in _STDERR_CHO_PHEP_DONG:      # có trong tập ⇒ đã kết thúc bằng `\n`
            _ghi_het(f_err, doan, dem)
            continue
        _dem_bo(dem, doan)
        if so_doan == 1:
            dau = doan               # dòng một đoạn cần TRỌN đoạn để parse
        else:
            dau += doan[:max(0, _TRAN_DAU_DONG - len(dau))]     # tiền tố có trần, kể cả khi đoạn đầu đã vượt trần
        gon = _RE_KHOANG_TRANG_B.sub(b"", _RE_ANSI_B.sub(b"", duoi + doan))
        ung_vien = ung_vien or bool(_RE_UNG_VIEN_GON.search(gon))
        duoi = gon[-_DUOI_UNG_VIEN:]
        if het_dong:
            _ket_dong(dau, so_doan, True, ung_vien, ket, dem)
    if not het_dong:
        _ket_dong(dau, so_doan, False, ung_vien, ket, dem)


def _ket_luan_model(ket: list, loi: list, con_doc: bool, mat: int = 0, khong_ro: int = 0) -> tuple:
    """(trạng thái, lý do). DO_DUOC chỉ khi CÓ khung, bộ lọc KHÔNG hỏng, đã đọc tới EOF, không mất khung nào và
    không có dòng NHẬN nào không rõ loại."""
    if loi:
        return "KHONG_DO_DUOC", f"bo loc stderr hong ({loi[0]}); phan con lai cua stderr da bi bo"
    if con_doc:
        return "KHONG_DO_DUOC", "ong stderr con mo sau 10s (hau due giu ong); danh sach co the thieu"
    if mat:
        return "KHONG_DO_DUOC", f"{mat} dong giong khung response.created/completed khong doc duoc; danh sach thieu"
    if khong_ro:
        return "KHONG_DO_DUOC", (f"{khong_ro} dong Received message (JSON) khong xac dinh duoc loai su kien; "
                                 "danh sach co the thieu")
    if not ket:
        return "KHONG_DO_DUOC", ("khong thay khung response.created/response.completed nao mang model "
                                 "trong stderr cua con; KHONG suy tu -m hay cau hinh")
    return "DO_DUOC", None


def _ket_luan_effort(tt_model: str, dem: dict) -> tuple:
    """(trạng thái, lý do) của effort (spec r27 §3.1): DO_DUOC chỉ khi model DO_DUOC và MỌI khung nhận mang effort.
    Không suy từ `-c model_reasoning_effort` hay cấu hình — đó là cấu hình yêu cầu, không phải runtime evidence."""
    if tt_model != "DO_DUOC":
        return "KHONG_DO_DUOC", "model phuc vu khong do duoc nen effort khong neo duoc vao khung nao"
    if dem.get("effort_thieu"):
        return "KHONG_DO_DUOC", f"{dem['effort_thieu']} khung khong mang response.reasoning.effort hop le"
    return "DO_DUOC", None


class _BoLocStderr:
    """Toàn bộ trạng thái đo của một lượt codex trong MỘT đối tượng (R25-TEST-03): `lenh_run` chỉ trao đối tượng, nên
    không còn đối số rời nào để một lời gọi lỡ tay thay bằng giá trị rỗng. `ket_thuc` làm ĐÚNG THỨ TỰ chờ có hạn →
    CHỐT trạng thái luồng → đóng tệp (R26-EOF-10): phần đọc xong trong lúc đóng tệp không còn chỗ ghi đúng, nên
    không được tính là đọc tới EOF đúng hạn."""

    def __init__(self, ong, f_err):
        self.ong, self.f_err = ong, f_err
        self.ket: list = []
        self.loi: list = []
        self.dem: dict = {}
        self.con_doc = None      # None = chưa chốt, coi như còn đọc; True/False = chốt lúc join trả về
        self.luong = threading.Thread(target=_loc_stderr_codex, args=(ong, f_err, self.ket, self.loi, self.dem),
                                      daemon=True)

    def bat_dau(self) -> None:
        try:
            self.luong.start()
        except Exception as e:
            # Không sinh được luồng đọc thì không ai đọc ống: con sẽ treo khi ống đầy. Ghi lỗi (cấm DO_DUOC) và ĐÓNG
            # đầu đọc để lần ghi stderr kế tiếp của con nhận EPIPE thay vì chặn.
            self.loi.append(type(e).__name__)
            with contextlib.suppress(Exception):
                self.ong.close()

    def ket_thuc(self, han: float) -> None:
        if self.luong.ident is not None:     # luồng chưa từng chạy (bat_dau hỏng) thì không có gì để chờ
            self.luong.join(timeout=han)
            self.con_doc = self.luong.is_alive()
        self.f_err.close()

    def ghi_so(self, ban_ghi: dict) -> None:
        """Chốt kết quả vào sổ từ MỘT ảnh chụp (R25-RACE-06): trạng thái luồng đã chốt ở `ket_thuc`, rồi mới chụp
        danh sách/lỗi/bộ đếm; trạng thái và các trường ghi sổ suy từ cùng ảnh chụp ấy."""
        con_doc = True if self.con_doc is None else self.con_doc
        ket_s, loi_s, dem_s = list(self.ket), list(self.loi), dict(self.dem)
        tt, ld = _ket_luan_model(ket_s, loi_s, con_doc, dem_s.get("mat", 0), dem_s.get("khong_ro", 0))
        ban_ghi["model_phuc_vu"] = ket_s
        ban_ghi["model_phuc_vu_trang_thai"] = tt
        if ld:
            ban_ghi["model_phuc_vu_ly_do"] = ld
        ban_ghi["stderr_bo_dong"] = dem_s.get("dong_bo", 0)   # số ĐOẠN ĐỌC bị bỏ, xem _dem_bo
        ban_ghi["stderr_bo_byte"] = dem_s.get("byte_bo", 0)
        tt_e, ld_e = _ket_luan_effort(tt, dem_s)
        ban_ghi["effort_phuc_vu"] = list(dem_s.get("effort", ()))
        ban_ghi["effort_phuc_vu_trang_thai"] = tt_e
        if ld_e:
            ban_ghi["effort_phuc_vu_ly_do"] = ld_e


# v r27 (spec r27 §3.2) — SANDBOX THỰC TẾ của lượt codex. Trace không có (đo 25-10-2026); cây tiến trình thì có: lệnh
# của mô hình chạy dưới `bwrap … codex-linux-sandbox --permission-profile <JSON> … -- <lệnh>`. Luồng lấy mẫu chỉ đọc
# `/proc/<pid>/stat` (ppid, starttime) và `/proc/<pid>/cmdline` của HẬU DUỆ — KHÔNG BAO GIỜ `environ` (chứa credential).
# argv chứa lệnh và có thể chứa prompt, nên sổ chỉ giữ phần tử thuộc danh sách cho phép; mọi đường dẫn thành NHÃN
# tương đối với workspace. Giới hạn (ghi vào sổ): lấy mẫu từ ngoài nên lệnh ngắn hơn chu kỳ có thể lọt, và argv[0]
# do tiến trình tự khai.
_SANDBOX_TEN = ("bwrap", "codex-linux-sandbox")
# v r27 vòng 2 (cross-review r27a R27-ALLOW-01/R27-PARSE-02): danh sách cho phép theo NGỮ NGHĨA, không theo cách viết —
# regex nhận mọi chuỗi "trông hợp lệ", nên tên thư mục hay giá trị riêng tư viết bằng chữ thường vẫn lọt. Mọi giá trị ra
# sổ thuộc một tập CỐ ĐỊNH dưới đây; phần còn lại thành "khac". Cú pháp đọc theo BẢNG SỐ ĐỐI SỐ: cờ không có trong bảng
# thì không đoán được giá trị của nó tới đâu ⇒ ngừng và ghi `khong_ro` (chặn DO_DUOC) thay vì suy cờ từ giá trị.
_BWRAP_ARITY = {
    **dict.fromkeys(("--unshare-user", "--unshare-user-try", "--unshare-ipc", "--unshare-pid", "--unshare-net",
                     "--unshare-uts", "--unshare-cgroup", "--unshare-cgroup-try", "--unshare-all", "--share-net",
                     "--new-session", "--die-with-parent", "--as-pid-1", "--clearenv", "--disable-userns",
                     "--assert-userns-disabled"), 0),
    **dict.fromkeys(("--args", "--argv0", "--userns", "--userns2", "--pidns", "--uid", "--gid", "--hostname",
                     "--chdir", "--unsetenv", "--lock-file", "--sync-fd", "--remount-ro", "--exec-label",
                     "--file-label", "--proc", "--dev", "--tmpfs", "--mqueue", "--dir", "--seccomp",
                     "--add-seccomp-fd", "--block-fd", "--userns-block-fd", "--info-fd", "--json-status-fd",
                     "--cap-add", "--cap-drop", "--perms", "--size"), 1),
    **dict.fromkeys(("--setenv", "--bind", "--bind-try", "--dev-bind", "--dev-bind-try", "--ro-bind", "--ro-bind-try",
                     "--bind-fd", "--ro-bind-fd", "--file", "--bind-data", "--ro-bind-data", "--symlink", "--chmod"), 2),
}
_BWRAP_GHI_CO = ("--unshare-user", "--unshare-ipc", "--unshare-pid", "--unshare-net", "--unshare-all", "--share-net",
                 "--new-session", "--die-with-parent")
_BWRAP_GAN = ("--ro-bind", "--bind", "--ro-bind-try", "--bind-try", "--dev-bind", "--dev-bind-try")
_CLS_ARITY = {"--apply-seccomp-then-exec": 0, "--sandbox-policy-cwd": 1, "--command-cwd": 1,
              "--permission-profile": 1}
_DUONG_GIU = ("/", "/tmp", "/dev", "/proc")
_HO_SO_GIA_TRI = {"loai": ("managed", "disabled", "external"), "file_system": ("restricted", "unrestricted"),
                  "access": ("read", "write", "none"), "network": ("restricted", "enabled"),
                  "kind": ("root", "slash_tmp", "tmpdir", "minimal", "current_working_directory")}
_CHU_KY_SANDBOX = 0.2
_SANDBOX_GIOI_HAN = ("lay mau /proc tu ben ngoai moi %ss: lenh ngan hon chu ky co the lot; argv[0] do tien trinh tu khai. "
                     "DO_DUOC = da THAY co che sandbox voi cac co ghi o day, KHONG chung minh moi lenh deu chay trong no. "
                     "Lech danh tinh tien trinh (#1105): chuyen cha khi cha cu da mat/Z va cha moi la to tien da xac thuc "
                     "thi duoc tha; moi lech khac (ke ca chuyen ra ngoai cay hay PID 1) => KHONG_DO_DUOC: "
                     "co the ha nham mot luot binh thuong, khong bao gio khai manh hon phep do")
# #1105 §2.3: năm khoá CỐ ĐỊNH của `sandbox_lech` — chỉ số đếm, không pid/tên/đường dẫn (cùng nguyên tắc R27-ALLOW-01).
_KHOA_LECH = ("chuyen_cha_trong_cay", "chuyen_cha_ngoai_cay", "cha_con_song", "tai_dung", "to_tien_doi")


def _phan_loai_lech(c, cu, moi, cha_cu, chuoi, n_bd, to_tien_hien) -> str:
    """#1105 §2.2 — hàm THUẦN (không đọc /proc, không rẽ theo nền): phân loại MỘT lần lệch danh tính của `c`.

    `cu`/`moi`: (ppid, starttime) đã xác thực / vừa đọc. `cha_cu`: None khi cha cũ P vắng khỏi /proc, hoặc
    (trạng thái, starttime) hiện của P. `chuoi`: ((pid, (ppid, starttime)), ...) đã xác thực từ gốc tới P — kể cả gốc.
    `n_bd`: starttime hiện của cha mới N (None khi N vắng). `to_tien_hien`: {pid: (ppid, starttime) hiện, hoặc None khi
    vắng} của các tổ tiên trong `chuoi` trừ P. Trả "tha" (chuyển cha bình thường, đạt cả ba vế (i)(ii)(iii) của §2.1;
    `_dem` đếm nó vào `chuyen_cha_trong_cay`) hoặc một trong bốn nhãn không tha. `c` nằm TRONG chuỗi ⇒ đó là tổ tiên
    đọc lại bị đổi. Thứ tự khi nhiều điều kiện cùng hỏng (đặc tả r3 §2.3): (i) ⇒ tai_dung; (ii) ⇒ cha_con_song; phần
    đầu (iii) — N là PID 1 / ngoài chuỗi / starttime lệch ⇒ chuyen_cha_ngoai_cay; vế chuỗi ⇒ to_tien_doi; còn lại tha."""
    luu = dict(chuoi)
    if c in luu:
        return "to_tien_doi"
    if moi[1] != cu[1]:
        return "tai_dung"                                                  # hỏng (i)
    p = luu.get(cu[0])
    if cha_cu is not None and cha_cu[0] not in ("Z", "X") and (p is None or cha_cu[1] == p[1]):
        return "cha_con_song"                                              # hỏng (ii)
    n = luu.get(moi[0])
    if moi[0] == 1 or n is None or n_bd != n[1]:
        return "chuyen_cha_ngoai_cay"                                      # hỏng (iii); PID 1 không bao giờ được tha
    # (iii) vế chuỗi — identity-chain-bypass, review offline lượt 1: mọi tổ tiên CÒN SỐNG trừ P phải khớp (ppid,
    # starttime) đã lưu; riêng gốc (đầu chuỗi) chỉ đòi starttime.
    for pid, bo in chuoi:
        hien = to_tien_hien[pid] if pid != cu[0] else None
        if hien is None:
            continue
        if pid == chuoi[0][0]:
            hien = (bo[0], hien[1])
        if hien != bo:
            return "to_tien_doi"
    return "tha"


def _nhan_duong_sb(p, ws: str) -> str:
    """Nhãn CỐ ĐỊNH, không bao giờ chép tên: một trong `_DUONG_GIU`, workspace, trong/tổ tiên workspace, khac."""
    if not isinstance(p, str):
        return "khac"
    if p in _DUONG_GIU:
        return p
    if p == ws:
        return "workspace"
    if p.startswith(ws + "/"):
        return "trong_workspace"
    if ws.startswith(p.rstrip("/") + "/"):
        return "to_tien_workspace"
    return "khac"


def _gia_tri_sb(loai: str, x) -> str:
    return x if x in _HO_SO_GIA_TRI[loai] else "khac"


def _tom_tat_ho_so_sb(js: str, ws: str) -> dict:
    try:
        d = json.loads(js)
    except ValueError:
        return {"loai": "khac"}
    if type(d) is not dict:
        return {"loai": "khac"}
    fs = d.get("file_system") if isinstance(d.get("file_system"), dict) else {}
    muc = []
    for e in fs.get("entries") if isinstance(fs.get("entries"), list) else []:
        p = e.get("path") if isinstance(e, dict) else None
        p = p if isinstance(p, dict) else {}
        if p.get("type") == "special":
            nhan = _gia_tri_sb("kind", (p.get("value") if isinstance(p.get("value"), dict) else {}).get("kind"))
        elif p.get("type") == "path":
            nhan = _nhan_duong_sb(p.get("path"), ws)
        else:
            nhan = "khac"
        muc.append([nhan, _gia_tri_sb("access", e.get("access") if isinstance(e, dict) else None)])
    return {"loai": _gia_tri_sb("loai", d.get("type")), "file_system": _gia_tri_sb("file_system", fs.get("type")),
            "muc": muc, "network": _gia_tri_sb("network", d.get("network"))}


def _doc_tuy_chon(a: list, arity: dict):
    """[(cờ, [đối số])] tới RANH GIỚI LỆNH (`--` hoặc token không phải cờ, ở vị trí cờ), hoặc None khi gặp cờ lạ,
    thiếu đối số, hay không thấy ranh giới. `--` nằm ở vị trí ĐỐI SỐ là giá trị, không phải ranh giới."""
    ra, i = [], 0
    while i < len(a):
        x = a[i]
        if x == "--" or not x.startswith("--"):
            return ra
        n = arity.get(x)
        if n is None or i + n >= len(a):
            return None
        ra.append((x, a[i + 1:i + 1 + n]))
        i += 1 + n
    return None


def _tom_tat_sandbox(argv: list, ws: str):
    """None nếu argv không phải tiến trình sandbox; còn lại bản tóm tắt CHỈ gồm giá trị thuộc tập cố định."""
    if not argv:
        return None
    ten = argv[0].replace("\\", "/").rsplit("/", 1)[-1]
    if ten not in _SANDBOX_TEN:
        return None
    tuy = _doc_tuy_chon(argv[1:], _BWRAP_ARITY if ten == "bwrap" else _CLS_ARITY)
    if tuy is None:
        return {"chuong_trinh": ten, "khong_ro": True}
    co = []
    if ten == "bwrap":
        gan = []
        for x, gt in tuy:
            if x in _BWRAP_GAN:
                gan.append([x, _nhan_duong_sb(gt[1], ws)])
            elif x in _BWRAP_GHI_CO:
                co.append(x)
            elif x == "--cap-drop":
                co.append("--cap-drop=" + ("ALL" if gt[0] == "ALL" else "khac"))
        return {"chuong_trinh": ten, "gan": gan, "co": sorted(set(co))}
    ho_so = None
    for x, gt in tuy:
        if x == "--permission-profile":
            ho_so = _tom_tat_ho_so_sb(gt[0], ws)
        elif gt:
            co.append(x + "=" + _nhan_duong_sb(gt[0], ws))
        else:
            co.append(x)
    return {"chuong_trinh": ten, "co": sorted(set(co)), "permission_profile": ho_so}


def _tach_cmdline(tho: bytes):
    """argv từ `/proc/<pid>/cmdline`: mỗi đối số KẾT THÚC bằng NUL, nên đối số RỖNG ở giữa vẫn là một đối số
    (R27-PARSE-02b — lọc bỏ chuỗi rỗng làm lệch vị trí trước bảng số đối số). Không kết thúc bằng NUL (argv bị
    tiến trình ghi đè hay bị cắt) ⇒ None: ranh giới đối số không tin được."""
    if not tho:
        return []
    if not tho.endswith(b"\0"):
        return None
    return [x.decode("utf-8", "replace") for x in tho[:-1].split(b"\0")]


def _tom_tat_cmdline(tho: bytes, ws: str):
    argv = _tach_cmdline(tho)
    if argv is not None:
        return _tom_tat_sandbox(argv, ws)
    # argv bị ghi đè kiểu setproctitle thường nối bằng dấu cách: chỉ dùng TÊN để nhận ra tiến trình sandbox
    t = _tom_tat_sandbox([tho.split(b"\0")[0].split(b" ")[0].decode("utf-8", "replace")], ws)
    return None if t is None else {"chuong_trinh": t["chuong_trinh"], "khong_ro": True}


def _dem_lenh_stdout(duong) -> tuple:
    """(số command_execution khác nhau, stdout có sự kiện --json nào không). Đọc hỏng ⇒ (0, False)."""
    ids, co_json = set(), False
    try:
        with open(duong, encoding="utf-8", errors="replace") as f:
            for dong in f:
                try:
                    ev = json.loads(dong)
                except ValueError:
                    continue
                if not isinstance(ev, dict) or not isinstance(ev.get("type"), str):
                    continue
                co_json = True
                it = ev.get("item")
                if isinstance(it, dict) and it.get("type") == "command_execution":
                    ids.add(str(it.get("id")))
    except OSError:
        return 0, False
    return len(ids), co_json


class _LayMauSandbox:
    """Lấy mẫu hậu duệ của con codex trong lúc chạy (chỉ Linux). `ghi_so` kết luận từ MỘT ảnh chụp."""

    def __init__(self, pid: int, ws: str):
        self.pid, self.ws = pid, os.path.realpath(ws)
        self.thay: dict = {}
        self.da: set = set()
        self.canh: dict = {}         # pid -> (ppid, starttime) đã xác thực, giữ XUYÊN lượt quét (R27-PID-04f)
        self.chuoi: dict = {}        # pid -> chuỗi tổ tiên đã xác thực từ gốc tới cha, lưu cùng lúc với `canh` (#1105)
        self.lech: dict = dict.fromkeys(_KHOA_LECH, 0)
        self.loi: list = []
        self.con_chay = False
        self.dung = threading.Event()
        self.luong = (threading.Thread(target=self._chay, daemon=True)
                      if platform.system() == "Linux" else None)
        self.goc_bd = None           # starttime của gốc (R27-PID-04)
        if self.luong is not None:
            try:
                goc = self._stat(pid)
            except Exception as e:
                goc = None
                self.loi.append(type(e).__name__)
            # ghim NGAY khi sinh con; không ghim được thì KHÔNG ghim muộn (pid có thể đã có chủ mới) — R27-PID-04b/d
            if goc is None:
                self.loi.append("GocKhongGhimDuoc")
            else:
                self.goc_bd = goc[1]

    def bat_dau(self) -> None:
        if self.luong is None:
            return
        try:
            self.luong.start()       # không sinh được luồng ⇒ không đo được, KHÔNG được thành DO_DUOC
        except Exception as e:
            self.loi.append(type(e).__name__)

    @staticmethod
    def _stat_tt(pid):
        """(trạng thái, ppid, starttime) hoặc None khi tiến trình không còn trong /proc. Lỗi khác (quyền, I/O) NÉM —
        R27-PROC-03: chỉ biến mất mới là bình thường, đọc bị từ chối là không đo được."""
        try:
            st = Path(f"/proc/{pid}/stat").read_bytes()
        except (FileNotFoundError, ProcessLookupError):
            return None
        f = st[st.rindex(b")") + 2:].split()
        return f[0].decode("ascii", "replace"), int(f[1]), f[19]

    @staticmethod
    def _stat(pid):
        t = _LayMauSandbox._stat_tt(pid)
        return None if t is None else t[1:]

    def _dem(self, nhan: str) -> str:
        self.lech["chuyen_cha_trong_cay" if nhan == "tha" else nhan] += 1
        return nhan

    def _lech(self, c, cu, moi, chuoi) -> bool:
        """`c` đổi (ppid, starttime) từ `cu` sang `moi`. Đọc P và N, hỏi `_phan_loai_lech`, đếm. True = chuyển cha
        bình thường: cạnh và chuỗi đã xác thực của `c` chuyển sang N. False = lệch thật, người gọi ghi DanhTinhDoi."""
        p, n = self._stat_tt(cu[0]), self._stat(moi[0])
        hien = {x: self._stat(x) for x, _ in chuoi if x != cu[0]}   # đọc MỚI mọi tổ tiên trừ P (vế chuỗi của (iii))
        if self._dem(_phan_loai_lech(c, cu, moi, None if p is None else (p[0], p[2]), chuoi,
                                     None if n is None else n[1], hien)) != "tha":
            return False
        self.canh[c] = (moi[0], cu[1])
        ids = [x[0] for x in chuoi]
        self.chuoi[c] = chuoi[:ids.index(moi[0]) + 1] if moi[0] in ids else chuoi
        return True

    def _doc_lai_chuoi(self, chuoi) -> str:
        """"khop" | "vang" (một tổ tiên đã biến mất: bỏ nhánh, không lỗi) | "lech" (tổ tiên còn sống mà đổi)."""
        vang = False
        for p, bo in chuoi:
            s = self._stat(p)
            if s is None:
                vang = True
            elif s != bo and self._dem(_phan_loai_lech(p, bo, s, None, chuoi, None, {})) != "tha":
                return "lech"
        return "vang" if vang else "khop"

    def _quet(self) -> None:
        info: dict = {}
        for d in os.listdir("/proc"):
            if d.isdigit():
                st = self._stat(d)
                if st is not None:
                    info[int(d)] = st
        for c, bo in list(self.canh.items()):   # TRƯỚC return vì gốc vắng (04g); cùng starttime, đổi cha ⇒ lệch
            hien = info.get(c)
            if hien is None or hien[1] != bo[1]:
                del self.canh[c]                         # đã biến mất (pid có thể đã có chủ mới)
                self.chuoi.pop(c, None)
            elif hien != bo:
                if not self._lech(c, bo, hien, self.chuoi.get(c, ())):   # #1105: tha chuyển cha bình thường
                    self.loi.append("DanhTinhDoi")
                    return
        goc = info.get(self.pid)
        if goc is None or self.goc_bd is None:
            return                       # gốc đã thoát, hoặc chưa từng ghim được (đã ghi ở __init__)
        if goc[1] != self.goc_bd:
            raise RuntimeError("pid goc da bi tai dung")
        con: dict = {}
        for c, (pp, bd) in info.items():
            con.setdefault(pp, []).append((c, bd))
        # R27-PID-04b/c/d — lịch sử: chủ kho chọn THU HẸP (26-10-2026, sau bốn lượt cùng một lớp lỗi): mỗi mục hàng đợi
        # là chuỗi tổ tiên đã xác thực (gốc trước); con chỉ vào hàng SAU khi chính nó và cả chuỗi được đọc lại khớp ảnh
        # chụp, và MỌI chỗ lệch — kể cả cha thành zombie rồi con bị chuyển cha theo vòng đời bình thường — là KHÔNG ĐO
        # ĐƯỢC. Giá đo được trên Codex thật: 8/9 lượt bị hạ (#1105 S1), cơ chế là tiến trình nền trong bwrap (S5).
        # #1105 (đặc tả launcher-sandbox-lay-mau r2 §2.1) mở lại đúng 04c bằng MỘT quy tắc tha, quyết định ở
        # `_phan_loai_lech`: đổi ppid là chuyển cha bình thường khi (i) con giữ (pid, starttime), (ii) cha cũ vắng / Z / X
        # / đổi starttime, (iii) cha mới thuộc chuỗi tổ tiên đã xác thực và còn khớp danh tính — khi ấy bỏ nhánh trong
        # lượt này (lượt sau thấy con dưới cha mới). Về PID 1 hay ra ngoài cây vẫn KHÔNG ĐO ĐƯỢC. Tổ tiên vắng khi đọc
        # lại chuỗi ⇒ bỏ nhánh, không ghi quan sát; tổ tiên còn sống mà đổi ⇒ lệch. Mọi lệch đếm vào `self.lech`.
        hang = [((self.pid, goc),)]          # (pid, (ppid, starttime)): R27-PID-04e so NGUYÊN bộ, cả cạnh cha
        while hang:
            chuoi = hang.pop()
            cha = chuoi[-1][0]
            for c, bd in con.get(cha, ()):
                try:
                    tho = Path(f"/proc/{c}/cmdline").read_bytes()
                except (FileNotFoundError, ProcessLookupError):
                    continue             # thoát giữa chừng: bình thường
                sau = self._stat(c)
                if sau is None:
                    continue
                if sau != (cha, bd):
                    if not self._lech(c, (cha, bd), sau, chuoi):
                        self.loi.append("DanhTinhDoi")
                        return
                    continue
                kq = self._doc_lai_chuoi(chuoi)
                if kq == "vang":
                    continue
                if kq != "khop":
                    self.loi.append("DanhTinhDoi")
                    return
                hang.append(chuoi + ((c, sau),))
                self.canh[c] = sau
                self.chuoi[c] = chuoi
                # khoá gồm cả cmdline: tiến trình vừa fork chưa exec mang argv của cha, phải xét lại sau exec
                if (c, bd, tho) in self.da:
                    continue
                self.da.add((c, bd, tho))
                t = _tom_tat_cmdline(tho, self.ws)
                if t is not None:
                    k = json.dumps(t, sort_keys=True)
                    self.thay[k] = self.thay.get(k, 0) + 1

    def _chay(self) -> None:
        try:
            while True:
                self._quet()
                if self.dung.wait(_CHU_KY_SANDBOX):
                    break
        except Exception as e:
            self.loi.append(type(e).__name__)

    def ket_thuc(self, han: float) -> None:
        self.dung.set()
        if self.luong is not None and self.luong.ident is not None:
            self.luong.join(han)
            self.con_chay = self.luong.is_alive()

    def ghi_so(self, ban_ghi: dict, stdout_log) -> None:
        thay, loi = dict(self.thay), list(self.loi)
        if self.luong is None:
            tt, ld = "KHONG_DO_DUOC", f"nen {platform.system()} khong do sandbox (chi Linux /proc)"
        elif loi:
            tt, ld = "KHONG_DO_DUOC", f"luong lay mau sandbox hong ({loi[0]})"
        elif self.con_chay:
            tt, ld = "KHONG_DO_DUOC", "luong lay mau sandbox chua dung khi chot so"
        elif any(json.loads(k).get("khong_ro") for k in thay):
            tt, ld = "KHONG_DO_DUOC", "argv tien trinh sandbox khong phan tich duoc theo bang so doi so"
        elif thay:
            tt, ld = "DO_DUOC", None
        else:
            so_lenh, co_json = _dem_lenh_stdout(stdout_log)
            if not co_json:
                tt, ld = "KHONG_DO_DUOC", "stdout khong co su kien --json nao: khong biet co lenh hay khong"
            elif so_lenh:
                tt, ld = "KHONG_DO_DUOC", (f"{so_lenh} command_execution ma khong thay tien trinh sandbox nao "
                                           "(chay ngoai sandbox, hoac ngan hon chu ky lay mau)")
            else:
                tt, ld = "KHONG_THAY_LENH", "stdout khong co command_execution nao"
        ban_ghi["sandbox_quan_sat"] = [dict(json.loads(k), so_lan=n) for k, n in thay.items()]
        ban_ghi["sandbox_lech"] = {k: int(self.lech.get(k, 0)) for k in _KHOA_LECH}
        ban_ghi["sandbox_trang_thai"] = tt
        if ld:
            ban_ghi["sandbox_ly_do"] = ld
        ban_ghi["sandbox_gioi_han"] = _SANDBOX_GIOI_HAN % _CHU_KY_SANDBOX


_PY_TEN_RE = re.compile(r"py|python(?:\d+(?:\.\d+)*)?", re.ASCII)
_PY_CO_DOI_SO = frozenset({"-W", "-X", "--check-hash-based-pycs"})
_PY_CUM_CO_RE = re.compile(r"-[BuEsSIOqbdvPRtx]+", re.ASCII)
_PY_CO_PY_VER = re.compile(r"-\d+(?:\.\d+)*(?:-(?:32|64))?", re.ASCII)
_AGY_CO_CAM = frozenset({"--settings", "--provider", "--model-provider", "--api-key", "--apikey", "--auth", "--auth-type"})
_ROUTE_TEN_RE = re.compile(r"agy_route(?!\w)", re.IGNORECASE)


def _ho_model_agy(model: str) -> str | None:
    t = model.lower().strip()
    if "gemini" in t:
        return "gemini"
    if "claude" in t:
        return "claude"
    if "gpt" in t or "codex" in t or t in ("o1", "o3") or t.startswith(("o1-", "o3-")) or "/o1" in t or "/o3" in t:
        return "gpt"
    return None


def _chan_tl_gemini(ds: list[str]) -> None:
    """Quét TOÀN argv, không cần nhận ra trình thông dịch/lệnh bọc đứng trước (F5 review ma-4)."""
    for i, x in enumerate(ds):
        if x != "agent-creds-exec":
            continue
        for y in ds[i + 1:]:
            if y == "--":
                break
            ten = y.split("=", 1)[0]
            if len(ten) > 2 and "--gemini".startswith(ten):   # subparser nhan viet tat --g/--gem... (P2-2)
                raise Chan(MA_THAM_SO, "tu choi chuyen tiep agent-creds-exec --gemini qua launcher run; dung `launcher.py thu-agy-api`")


def _vi_tri_script(ds: list[str]) -> int:
    """Vị trí tệp script sau các cờ Python đã biết; `len(ds)` khi `ds[0]` không phải Python hoặc không còn token nào."""
    ten0, i = _ten_lenh_chuan(ds[0]), len(ds)
    if _PY_TEN_RE.fullmatch(ten0):
        i = 1
        while i < len(ds):
            fl = ds[i]
            if fl in _PY_CO_DOI_SO:
                i += 2
                continue
            if fl.startswith(("-W", "-X")) and len(fl) > 2:
                i += 1
                continue
            if fl.startswith("--check-hash-based-pycs="):
                i += 1
                continue
            if _PY_CUM_CO_RE.fullmatch(fl) or (ten0 == "py" and _PY_CO_PY_VER.fullmatch(fl)):
                i += 1
                continue
            break
    return i


def _la_goi_deepseek(lenh: list[str], ws: str) -> bool:
    """#2218 (ADR-0071 điều a): đúng khuôn `<python> [cờ] <ops/deepseek_ban_va.py của workspace hay của kho này> goi …`."""
    ds = [str(x) for x in lenh]
    i = _vi_tri_script(ds)
    if ds[i + 1:i + 2] != ["goi"]:
        return False
    for goc in (ws, Path(__file__).resolve().parents[2]):
        with contextlib.suppress(OSError, ValueError):
            if os.path.samefile(os.path.join(ws, ds[i]), os.path.join(goc, "ops", "deepseek_ban_va.py")):
                return True
    return False


def _kiem_lenh_agy_run(lenh: list[str], agent: str | None = None, ws_hint: str | None = None) -> dict | None:
    """#1808 3c: chốt hợp đồng `launcher run` cho Antigravity; trả metadata danh tính hoặc None."""
    if not lenh:
        return None
    ds = [str(x) for x in lenh]
    _chan_tl_gemini(ds)
    i = _vi_tri_script(ds)
    sc = ds[i] if i < len(ds) else ""
    route_that = Path(__file__).resolve().with_name("agy_route.py")
    cwd_goc = os.path.abspath(os.path.expanduser(ws_hint)) if ws_hint else os.getcwd()

    def _la_route(tk: str) -> bool:   # duong dan thuc (ca symlink/hardlink) trung agy_route.py cua kho
        try:
            return os.path.samefile(os.path.join(cwd_goc, tk), route_that)
        except (OSError, ValueError):
            return False
    # P2-1: quet TOAN BO argv; token nao nhac/resolve toi agy_route ma sai khuon chuan => chan.
    nhac = [k for k, tk in enumerate(ds) if _ROUTE_TEN_RE.search(tk) or _la_route(tk)]
    if not nhac:   # khong phai khuon chuan => token ten `agy` o BAT KY vi tri nao (timeout/nohup/npx/env... agy) deu chan (F5)
        if any(_ten_lenh_chuan(tk) == "agy" for tk in ds):
            raise Chan(MA_THAM_SO, "tu choi goi agy tran (ca qua lenh boc) qua launcher run; "
                       "dung khuon: <python> .claude/dev/agy_route.py exec -- ...")
        return None
    if nhac[0] < i or not _la_route(sc):
        raise Chan(MA_THAM_SO, "tu choi argv nhac agy_route sai khuon (truc tiep, -m, ngoai kho, co Python la, lenh khac); "
                   "dung khuon: <python> .claude/dev/agy_route.py exec -- ...")
    if agent is not None:
        raise Chan(MA_THAM_SO, "khong dung --agent khi goi agy_route.py exec qua launcher run")
    sau = ds[i + 1:]
    if not sau or sau[0] != "exec":
        raise Chan(MA_THAM_SO, "agy_route.py qua launcher run chi chap nhan subcommand `exec`")
    j = 1
    while j < len(sau) and sau[j] != "--":
        tk = sau[j]
        if tk == "--thu-tu":
            if j + 1 >= len(sau) or sau[j + 1] != "sub":
                raise Chan(MA_THAM_SO, "agy_route.py exec chi chap nhan --thu-tu sub")
            j += 2
        elif tk.startswith("--thu-tu="):
            if tk.split("=", 1)[1] != "sub":
                raise Chan(MA_THAM_SO, "agy_route.py exec chi chap nhan --thu-tu sub")
            j += 1
        else:
            raise Chan(MA_THAM_SO, f"co khong hop le truoc -- cua agy_route.py exec: {tk}")
    if j >= len(sau) or sau[j] != "--" or j + 1 >= len(sau):
        raise Chan(MA_THAM_SO, "agy_route.py exec bat buoc co `-- <doi so agy ...>`")
    agy_args, model_khai, sau_sep, k = sau[j + 1:], None, False, 0
    while k < len(agy_args):
        x = agy_args[k]
        if not sau_sep and x == "--":
            sau_sep, k = True, k + 1
            continue
        ten_co = x.split("=", 1)[0].lower()
        if ten_co in _AGY_CO_CAM:
            raise Chan(MA_THAM_SO, f"tu choi co ep provider/settings trong agy_route.py exec: {ten_co}")
        if not sau_sep and ten_co == "--model":
            if model_khai is not None:
                raise Chan(MA_THAM_SO, "co --model bi lap trong agy_route.py exec")
            if "=" in x:
                val = x.split("=", 1)[1].strip()
            else:
                if k + 1 >= len(agy_args):
                    raise Chan(MA_THAM_SO, "co --model thieu gia tri")
                val = agy_args[k + 1].strip()
                k += 1
            if not val or val.startswith("-"):
                raise Chan(MA_THAM_SO, "co --model rong hoac sai gia tri")
            model_khai = val
        k += 1
    try:
        route_sha = hashlib.sha256(route_that.read_bytes()).hexdigest()
    except OSError as e:
        raise Chan(MA_THAM_SO, f"khong doc duoc agy_route.py: {type(e).__name__}") from None
    return {
        "launcher_trung_gian": ".claude/dev/agy_route.py",
        "agy_route_sha256": route_sha,
        "agy_provider": "google",
        "agy_kenh": "sub",
        "agy_model_khai_bao": model_khai,
        "agy_ho_model_khai_bao": _ho_model_agy(model_khai) if model_khai else None,
        "agy_model_nguon": "khai_bao_cli" if model_khai else "khong_co",
    }


# #2118: chỉ báo dấu hiệu trong log, không quyết định retry, hoàn lượt hay verdict.
_GIOI_HAN_CHAN_DOAN = 65536
_NGAT_DONG = "\n\r\v\f\x1c\x1d\x1e\x85\u2028\u2029\x00"
_LOI_CON = "con_thoat_loi"


def _gia_tri_route(v: str) -> bool:
    return (bool(v) and v == v.strip() and not any(c.isspace() and c != " " for c in v)
            and " han_muc=" not in v and " nguon_thu_tu=" not in v)


def _loi_dns_agy(raw: str) -> bool:
    def khong_trung(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("khoa trung")
        return obj

    def so_nguyen(v):
        if len(v.lstrip("-")) > 4300:
            raise ValueError("so nguyen qua dai")
        return int(v)

    def so_huu_han(v):
        x = float(v)
        if not math.isfinite(x):
            raise ValueError("so khong huu han")
        return x

    if not raw.startswith("{") or not raw.endswith("}"):
        return False
    try:
        loi = json.loads(raw, object_pairs_hook=khong_trung, parse_constant=int,
                         parse_float=so_huu_han, parse_int=so_nguyen)
    except (ValueError, RecursionError, OverflowError):
        return False
    # Độ sâu mà json.loads nhận tùy bản Python. Không dùng đệ quy để
    # kiểm lại và không suy nguyên nhân từ cây sâu hơn 64 tầng container.
    stack = [(loi, 1)]
    while stack:
        node, depth = stack.pop()
        if depth > 64:
            return False
        values = node.values() if isinstance(node, dict) else node
        stack.extend((v, depth+1) for v in values if isinstance(v, (dict, list)))
    tin = loi.get("short_error")
    dns = "dial tcp: lookup oauth2.googleapis.com: no such host"
    return (loi.get("status") == "UNKNOWN" and loi.get("code_kind") == "grpc"
            and type(loi.get("error_code")) is int and loi["error_code"] == 2
            and loi.get("retryable") is True and isinstance(tin, str)
            and not any(c in tin for c in _NGAT_DONG)
            and (tin == dns or tin.endswith((" " + dns, "\t" + dns))))


def _doc_loi_agy(ma: int, data: bytearray) -> str:
    try:
        van = data.decode("utf-8")
    except UnicodeDecodeError:
        return _LOI_CON
    if not van.endswith("\n"):
        return _LOI_CON
    dong = van.replace("\r\n", "\n")[:-1].split("\n")
    if any(c in van for c in _NGAT_DONG[2:]) or any("\r" in d for d in dong):
        return _LOI_CON
    dau, cuoi = dong[0], dong[-1]
    if ma == 3:
        a = "agy_route: bo qua sub truoc khi chay — het han muc: "
        b = "agy_route: khong duong nao dung duoc truoc khi chay (thu tu sub, nguon: "
        if (len(dong) == 2 and dau.startswith(a) and _gia_tri_route(dau[len(a):])
                and cuoi.startswith(b) and cuoi.endswith(")") and _gia_tri_route(cuoi[len(b):-1])):
            return "agy_bao_thieu_han_muc"
        return _LOI_CON

    dieu_khien = [d for d in dong if d.startswith(("agy_route:", "AGY_ERROR:"))]
    mo = "agy_route: duong=sub nhom="
    loi = "AGY_ERROR: "
    if (len(dieu_khien) != 3 or not dau.startswith(mo) or not dieu_khien[1].startswith(loi)
            or not re.fullmatch(r"agy_route: luot sub da chay va rc=-?[1-9][0-9]* — dung, khong chuyen duong", cuoi)
            or dau.count(" han_muc=") != 1 or dau.count(" nguon_thu_tu=") != 1):
        return _LOI_CON
    nhom, _, duoi = dau[len(mo):].partition(" han_muc=")
    muc, _, nguon = duoi.partition(" nguon_thu_tu=")
    if (_gia_tri_route(nhom) and _gia_tri_route(nguon) and muc and not any(c.isspace() for c in muc)
            and _loi_dns_agy(dieu_khien[1][len(loi):])):
        return "agy_bao_loi_dns"
    return _LOI_CON


def _ghi_ly_do_con(so: dict, stderr: bytearray | None) -> None:
    ma = so.get("ma_thoat")
    if (so.get("provider") not in ("google_antigravity", "openai_codex", "anthropic_claude")
            or so.get("trang_thai") != "xong" or type(ma) is not int or ma == 0
            or so.get("ly_do_dung", False) is not None):
        return
    if os.name == "posix" and ma < 0:
        so["ly_do_dung"] = "con_bi_tin_hieu"
    elif (so["provider"] == "google_antigravity" and ma in (3, 4)
          and so.get("launcher_trung_gian") == ".claude/dev/agy_route.py"
          and so.get("agy_provider") == "google" and so.get("agy_kenh") == "sub"
          and so.get("log_bam_cay_da_chet") is True and stderr is not None
          and type(so.get("stderr_byte")) is int and len(stderr) == so["stderr_byte"]
          and isinstance(so.get("stderr_sha256"), str)
          and SHA256_RE.fullmatch(so["stderr_sha256"])):
        so["ly_do_dung"] = _doc_loi_agy(ma, stderr)
    else:
        so["ly_do_dung"] = _LOI_CON


def _la_posix() -> bool:
    return os.name == "posix"


def _gan_truong_tin_hieu(ban_ghi: dict, ctx: dict | None) -> None:
    if not ctx:
        return
    if ctx["tin_hieu_dau"] in ("SIGTERM", "SIGHUP"):
        ban_ghi["tin_hieu_nhan"] = ctx["tin_hieu_dau"]
    if ctx["tin_hieu_lap"] > 0:
        ban_ghi["tin_hieu_lap"] = ctx["tin_hieu_lap"]
    if ctx["tin_hieu_bo_qua_san"]:
        ban_ghi["tin_hieu_bo_qua_san"] = list(ctx["tin_hieu_bo_qua_san"])
    if ctx["tin_hieu_khong_cai"]:
        ban_ghi["tin_hieu_khong_cai"] = ctx["tin_hieu_khong_cai"]


def _dong_bo_so(thu_muc: Path, ban_ghi: dict, khoa_ky: str | None, ctx: dict | None) -> None:
    """F06: gọi ngay SAU lần ghi sổ chốt; tín hiệu tới sau lần gán trường (kể cả giữa hai lần ghi bù) thì ghi và ký lại, tối đa 8 lượt."""
    for _ in range(8):
        if not ctx or ctx["tin_hieu_lap"] == ban_ghi.get("tin_hieu_lap", 0):
            break
        _gan_truong_tin_hieu(ban_ghi, ctx)
        _ghi_so(thu_muc, ban_ghi, khoa_ky)


def _cai_tin_hieu(ctx: dict) -> None:
    if not _la_posix():
        return
    if threading.current_thread() is not threading.main_thread():
        ctx["tin_hieu_khong_cai"] = "khong_phai_main_thread"
        return
    tap = [("SIGINT", signal.SIGINT, signal.default_int_handler), ("SIGTERM", signal.SIGTERM, signal.SIG_DFL)]
    if (sighup := getattr(signal, "SIGHUP", None)) is not None:
        tap.append(("SIGHUP", sighup, signal.SIG_DFL))
    for ten, sig, mac_dinh in tap:
        cu = signal.getsignal(sig)
        if cu is not mac_dinh:
            ctx["tin_hieu_bo_qua_san"].append(ten)
            continue
        def _xu_ly(_s, _f, _ten=ten):
            if ctx["tin_hieu_dau"] is not None or ctx["tin_hieu_cho"] is not None:   # F07: tín hiệu đầu đã nhận hoặc đang chờ phát lại
                ctx["tin_hieu_lap"] += 1
            elif ctx["hoan_phat_lai"]:
                ctx["tin_hieu_cho"] = _ten
            elif ctx["hoan"]:
                ctx["tin_hieu_lap"] += 1
            else:
                ctx["tin_hieu_dau"] = _ten
                raise KeyboardInterrupt()
        ctx["da_cai"].append((sig, cu))   # TRƯỚC khi cài: tín hiệu tới ngay sau khi cài vẫn được hoàn nguyên
        try:
            signal.signal(sig, _xu_ly)
        except Exception:   # chưa cài được; KeyboardInterrupt thì có thể đã cài, phải giữ mục
            ctx["da_cai"].pop()
            raise


def _tra_tin_hieu(ctx: dict) -> None:
    for sig, cu in ctx["da_cai"]:
        try:
            signal.signal(sig, cu)
        except Exception as e:
            with contextlib.suppress(OSError):
                print(f"CANH BAO: khong tra duoc trinh xu ly tin hieu {sig}: {e}", file=sys.stderr)
    ctx["da_cai"].clear()


def _dong_tai_nguyen_tin_hieu(ctx: dict) -> None:
    for ten, lenh in (("sandbox", lambda x: x.ket_thuc(5)), ("bo_loc", lambda x: x.ket_thuc(10)),
                      ("f_out", lambda x: x.close()), ("f_err", lambda x: x.close()),
                      ("dfd_luot", os.close), ("dfd_kq", lambda x: x.dong())):
        if (gt := ctx.get(ten)) is not None:
            ctx[ten] = None
            with contextlib.suppress(Exception):
                lenh(gt)
    if (gt := ctx.get("dfd_nhip")) is not None:
        ctx["dfd_nhip"] = None
        with contextlib.suppress(Exception):
            gt.dong()


def _tat_hoan_phat_lai(ctx: dict, *, co_loi: bool = False) -> None:
    """Gọi trong `finally:`, TRƯỚC `_phat_lai_tin_hieu`: tắt sau lúc kiểm `tin_hieu_cho` thì mất tín hiệu tới đúng khe ấy."""
    ctx["hoan"] = ctx["hoan"] or co_loi   # F07: lỗi gốc phải lan ra, tín hiệu tới sau chỉ được đếm
    ctx["hoan_phat_lai"] = False
    if co_loi and ctx["tin_hieu_cho"] is not None:
        ctx["tin_hieu_lap"] += 1
        ctx["tin_hieu_cho"] = None


def _phat_lai_tin_hieu(ctx: dict) -> None:
    if ctx["tin_hieu_cho"] is not None and ctx["tin_hieu_dau"] is None:
        ctx["tin_hieu_dau"] = ctx["tin_hieu_cho"]
        ctx["tin_hieu_cho"] = None
        raise KeyboardInterrupt()


@contextlib.contextmanager
def _hoan_tam(ctx: dict):
    """F09: với tín hiệu, mở/đóng fd và ghi/xoá tham chiếu của nó trong `ctx` là MỘT bước; tín hiệu đầu tới giữa chừng phát lại khi rời khối."""
    bat = not (ctx["hoan"] or ctx["hoan_phat_lai"])
    ctx["hoan_phat_lai"] = bat or ctx["hoan_phat_lai"]
    try:
        yield
    finally:
        if bat:
            _tat_hoan_phat_lai(ctx)
            _phat_lai_tin_hieu(ctx)


def _dong_dfd_luot(ctx: dict) -> None:
    with _hoan_tam(ctx):
        fd, ctx["dfd_luot"] = ctx["dfd_luot"], None
        if fd is not None:
            os.close(fd)


def _giet_con_khi_ngat(ctx: dict, so: dict | None = None):
    p, so = ctx["p"], so or {}
    if not (pid := p.pid if p is not None else so.get("pid")):
        return None
    khoa = ctx["khoa"] if ctx["khoa"] is not None else so.get("khoa_danh_tinh")
    if khoa is None and p is not None and p.returncode is None:
        khoa = _khoa_danh_tinh(pid)
    return _giet_cay(pid, khoa, ctx["job"])


def _voi_tin_hieu(ham):
    @functools.wraps(ham)
    def boc(a):
        ctx = dict.fromkeys(("tin_hieu_dau", "tin_hieu_cho", "tin_hieu_khong_cai", "thu_muc", "khoa_ky",
                             "p", "khoa", "job", "f_out", "f_err", "dfd_luot", "dfd_kq", "bo_loc", "sandbox"))
        ctx.update(tin_hieu_lap=0, hoan=False, hoan_phat_lai=False, da_ghi_dang_chay=False,
                   tin_hieu_bo_qua_san=[], da_cai=[])
        a._tin_hieu = ctx
        if not _la_posix():
            return ham(a)
        try:
            return ham(a)
        except KeyboardInterrupt:
            ctx["hoan"], ctx["hoan_phat_lai"] = True, False
            if not ctx["da_ghi_dang_chay"]:
                _dong_tai_nguyen_tin_hieu(ctx)
                raise
            so = _doc_so_an_toan(ctx["thu_muc"])
            dang_chay = so is not None and so.get("trang_thai") == "dang_chay"
            ket = _giet_con_khi_ngat(ctx, so) if so is None or dang_chay else None
            _dong_tai_nguyen_tin_hieu(ctx)
            hong = "doc" if so is None else None   # B1: không tạo lại sổ
            if dang_chay:   # B2; sổ đã chốt (B3) thì giữ nguyên
                so.update({"ly_do_dung": "bi ngat truoc khi sinh con"} if ket is None else {"giet_tron_ven": ket.tron_ven, "ly_do_dung": "bi ngat: " + ket.mo_ta})
                so.update(trang_thai="bi_ngat", ma_thoat=130, ket_thuc_utc=_bay_gio().isoformat())
                _gan_truong_tin_hieu(so, ctx)
                try:
                    _ghi_so(ctx["thu_muc"], so, ctx["khoa_ky"])
                    _dong_bo_so(ctx["thu_muc"], so, ctx["khoa_ky"], ctx)
                except (RecursionError, ValueError):   # M02: `_ghi_so` hỏng trước `os.replace` nên sổ cũ còn nguyên; OSError vẫn lan
                    hong = "ghi"
            if hong:
                with contextlib.suppress(OSError):
                    print(f"CANH BAO: khong {hong} duoc run.json khi xu ly ngat{f' ({ket.mo_ta})' if ket is not None else ''}", file=sys.stderr)
            return 130
        finally:
            ctx["hoan_phat_lai"] = False
            _tra_tin_hieu(ctx)
    return boc


@_voi_tin_hieu
@_voi_trust_tam
def lenh_run(a) -> int:
    ctx = a._tin_hieu
    # Git/probes must never inherit the snapshot, including rejected resumes.
    snapshot = os.environ.pop("CODEX_AUTH_JSON", "")
    if not a.lenh:
        raise Chan(MA_THAM_SO, "thieu lenh de chay (dat sau dau --)")
    if len(getattr(a, "agent", None) or ()) > 1:
        raise Chan(MA_THAM_SO, "--agent bi lap; y dinh khong ro, KHONG doan")
    agent = a.agent[0] if getattr(a, "agent", None) else None
    qd = _quyet_dinh_agent(a.lenh, agent)   # vỏ shell không khai ⇒ chặn TRƯỚC mọi chốt
    so_agent = {"agent_da_khai": qd["agent_da_khai"], "agent_suy_ra": qd["agent_suy_ra"],
                "probe_bo_qua": qd["probe_bo_qua"]}
    tam = getattr(a, "trust_tam", None)   # wp1906: None khi không truyền --tam-trust-claude
    if tam and "claude_trust" not in qd["probe_can"]:
        raise Chan(MA_THAM_SO, "--tam-trust-claude chi dung cho agent claude")
    kq = chay_cac_chot(a)
    resume_id = _kiem_checkpoint(a, kq)
    agy_meta = _kiem_lenh_agy_run(a.lenh, agent, kq["workspace"])   # P3-2: resolve cung cwd voi tien trinh con
    dinh_danh = _dinh_danh_van_chuyen(a.lenh, agent, kq["workspace"])
    if agy_meta:
        dinh_danh.update(provider="google_antigravity", execution_surface="antigravity", transport="machine/local")
        so_agent["agent_suy_ra"] = "agy"
        so_agent.update(agy_meta)
    elif _la_goi_deepseek(a.lenh, kq["workspace"]):
        if qd["agent_suy_ra"] != "khong":
            raise Chan(MA_THAM_SO, "ops/deepseek_ban_va.py goi la luot DeepSeek; bo --agent hoac khai --agent khong")
        dinh_danh.update(provider="deepseek", execution_surface="api_ban_va", transport="machine")
        so_agent["agent_suy_ra"] = "deepseek"
    if snapshot:
        ket = chuan_bi_xac_thuc(that_su=True, snapshot=snapshot)
        snapshot = ""
        if not ket or not all(x.get("ok") for x in ket):
            raise Chan(MA_CHUA_XAC_THUC, "Không chuẩn bị được Codex credential; chưa chạy child"
                       + "".join(f" — {x.get('cach')}" for x in (ket or ()) if not x.get("ok")))
    if _la_codex(qd):
        if _cho_snapshot_hoac_chan():
            raise Chan(MA_CHUA_XAC_THUC, _ly_do_cho_snapshot(_codex_home_hieu_luc()) or _CHO_SNAPSHOT)
    # wp1885 F19: dấu profile chụp TRƯỚC probe (cửa sổ trôi phủ cả lúc probe trust đọc env); chỉ ở biến cục bộ, không vào sổ
    dau_profile = _chup_bien_profile(os.environ) if "claude_trust" in qd["probe_can"] else None
    bo_qua_chan = None   # wp1884 §3.2: lý do bỏ qua của lượt bị chốt trust chặn (None khi `chay_cac_probe` tự chặn)
    xet_ke, tep_ch = "claude_trust" in qd["probe_can"], os.path.expanduser("~/.claude.json")   # ghim đường dẫn: trôi nhà là việc của F19
    co_so, dau_ch = xet_ke and _co_so_trust(), xet_ke and _dau_cau_hinh_claude(tep_ch)
    try:
        tam and tam.cap(kq["workspace"])   # wp1906: cấp TRƯỚC, để chính chốt trust bên dưới xác nhận
        probe, ly_do_bo_qua = chay_cac_probe(kq["workspace"], a.lenh, a.bo_qua_probe, qd, dinh_danh)
        if "claude_trust" in qd["probe_can"] and not _trust_claude_dat(probe):
            probe = {**probe, "claude_trust": _chuan_hoa_trust_claude(probe.get("claude_trust"))}
            bo_qua_chan = ly_do_bo_qua
            raise Chan(MA_PROBE, "probe claude_trust khong dat; khong cho phep bo qua", probe)
        if xet_ke and not (tam and tam.giu) and ((co_so := co_so or _co_so_trust()) or dau_ch != _dau_cau_hinh_claude(tep_ch)):   # wp1906: không dùng ké trust tạm của lượt khác, kể cả lượt có cờ mà không tự thêm trust
            _chan_dung_ke_trust(kq["workspace"], probe, co_so, tep_ch)
    except Chan as e:
        if e.probe is None:
            raise
        run_root = Path(a.run_root).expanduser().resolve()
        rid, sid = _cap_id(run_root)
        luc = _bay_gio().isoformat()
        _ghi_so(run_root / sid, {
            "version": VERSION, "run_id": rid, "short_id": sid, "ten": a.name,
            "lenh": _tom_tat_lenh(a.lenh), "trang_thai": "hong", "giai_doan": "probe",
            "bat_dau_utc": luc, "ket_thuc_utc": luc, "ma_thoat": e.ma,
            "ly_do_dung": e.thong_diep, "pid": None, "khoa_danh_tinh": None,
            **kq, **dinh_danh, **so_agent, "probe_da_chay": sorted(e.probe),
            "probe": _probe_cho_so(e.probe), "bo_qua_probe_ly_do": bo_qua_chan,
            **_khoa_chup_som(getattr(a, "chup_workspace", False), None),   # Codex lượt 5 F8
            **(tam.go() if tam else {}),
        })
        raise
    kq.update(probe=_probe_cho_so(probe), bo_qua_probe_ly_do=ly_do_bo_qua)
    kq["probe_da_chay"] = sorted(probe)
    if bool(a.attempt_state) != bool(a.void_reason):
        raise Chan(MA_THAM_SO, "--attempt-state và --void-reason phải đi cùng nhau")
    khoa_ky = None
    neo = None
    if a.attempt_state:
        try:
            st = json.loads(Path(a.attempt_state).read_text(encoding="utf-8"))
            neo = st["attempt_anchor"]
            if (not st.get("attempt_open") or neo.get("consumed")
                    or not re.fullmatch(r"[0-9a-f]{32}", neo["nonce"])
                    or not re.fullmatch(r"[0-9a-f]{64}", st["hmac_key"])):
                raise ValueError("neo không thuộc lượt đang mở")
            khoa_ky = st["hmac_key"]
        except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as e:
            raise Chan(MA_THAM_SO, f"không đọc được neo lượt từ --attempt-state: {e}") from None
    # resolve() BẮT BUỘC, không phải cho đẹp: con được sinh với cwd=gốc repo, còn
    # launcher có thể đang đứng ở THƯ MỤC CON (tim_workspace quảng cáo đúng điều
    # đó). Với --run-root TƯƠNG ĐỐI, đường dẫn bản chụp thay vào {PROMPT_FILE} là
    # tương đối theo cwd của LAUNCHER nhưng con lại đọc theo cwd của NÓ ⇒ con
    # không thấy tệp. Audit vòng 3 đo được: sổ ghi prompt_kin_hoan_toan=True,
    # con in "No such file or directory", mà lượt chạy vẫn trả rc=0 và "xong" —
    # neo prompt fail-OPEN kèm một lời khẳng định SAI trong sổ.
    run_root = Path(a.run_root).expanduser().resolve()
    rid, sid = _cap_id(run_root)   # _cap_id đã TẠO thư mục (giành chỗ nguyên tử)
    thu_muc = run_root / sid       # tên = short_id: xem `_cap_id`
    ctx["thu_muc"] = thu_muc

    ban_ghi = {
        "version": VERSION, "run_id": rid, "short_id": sid,
        "ten": a.name, "lenh": _tom_tat_lenh(a.lenh), "trang_thai": "dang_chay",
        "bat_dau_utc": _bay_gio().isoformat(), "ket_thuc_utc": None,
        "ma_thoat": None, "ly_do_dung": None, "pid": None, "khoa_danh_tinh": None,
        **kq, **dinh_danh, **so_agent,
        **_khoa_chup_som(bool(getattr(a, "chup_workspace", False)), None),   # F8 kiến trúc: mọi đường thoát sớm đủ khoá
        **(tam.so if tam else {}),
    }
    _lpid = os.getpid()
    _lkhoa = _khoa_danh_tinh(_lpid)
    ban_ghi.update(launcher_pid=_lpid, launcher_khoa_danh_tinh=_lkhoa, launcher_may=platform.node())
    if _lkhoa is None:
        ban_ghi["launcher_khoa_thieu_ly_do"] = "khong doc duoc khoa danh tinh launcher"
    if tam: tam.luot = (thu_muc, khoa_ky)   # noqa: E701
    co_kq = any(_CHO_GIU_KET_QUA in str(x) for x in a.lenh)   # #1695 (1a)/(1d): bốn khoá vào bản ghi TỪ lúc thay chỗ giữ
    if co_kq:
        ban_ghi.update(ket_qua_tep=str(thu_muc / _TEN_KET_QUA), ket_qua_trang_thai="khong_chay", ket_qua_sha256=None, ket_qua_byte=None)
    if neo:
        ban_ghi.update(nonce=neo["nonce"], attempt=neo["attempt"], void_reason=a.void_reason)
    if resume_id:
        ban_ghi["resumed_from_checkpoint"] = resume_id
    if kq.get("prompt_sha256"):
        checkpoint = {"schema_version": 1, "checkpoint_id": rid,
                      "head": kq["head"], "prompt_sha256": kq["prompt_sha256"]}
        data = (json.dumps(checkpoint, sort_keys=True) + "\n").encode("utf-8")
        with (thu_muc / "checkpoint.json").open("xb") as f:
            f.write(data)
        ban_ghi["checkpoint_sha256"] = hashlib.sha256(data).hexdigest()
    _ghi_so(thu_muc, ban_ghi, khoa_ky)
    ctx["khoa_ky"], ctx["da_ghi_dang_chay"] = khoa_ky, True
    _cai_tin_hieu(ctx)
    if ctx["tin_hieu_bo_qua_san"] or ctx["tin_hieu_khong_cai"]:
        _gan_truong_tin_hieu(ban_ghi, ctx)
        _ghi_so(thu_muc, ban_ghi, khoa_ky)

    # --- TOCTOU của prompt. Audit codex đo được: hash xong rồi con vẫn MỞ LẠI
    # đường dẫn gốc, nên đổi nội dung tệp giữa hai thời điểm là qua mặt được neo.
    # Hai lớp: (1) hash LẠI ngay trước khi sinh con — khép cửa sổ giữa kiểm và chạy;
    # (2) nếu lệnh có {PROMPT_FILE} thì con đọc BẢN CHỤP bất biến trong thư mục lượt
    # chạy, khép hẳn cửa sổ SAU khi sinh con. Không dùng {PROMPT_FILE} thì lớp (2)
    # không có — và điều đó được nói thẳng trong sổ, không giả vờ là đã kín.
    lenh_con = [str(x) for x in a.lenh]
    exe = dinh_danh["thuc_thi_duong_dan"]   # T3: phóng ĐÚNG tệp đã băm; #1341 P2: POSIX giữ argv[0] gốc (venv symlink)
    if exe and platform.system() == "Windows": lenh_con[0], exe = exe, None   # noqa: E701 — Windows thay argv[0]
    if kq.get("prompt_sha256"):
        b = Path(a.prompt_file).expanduser().read_bytes()
        if hashlib.sha256(b).hexdigest() != kq["prompt_sha256"]:
            raise Chan(MA_PROMPT, "prompt DOI giua luc kiem va luc chay")
        ban_chup = thu_muc / "prompt.snapshot"
        # 0600 NGAY TỪ LÚC TẠO. `write_bytes` để lại 0644 theo umask, tức là MỌI
        # user đọc được — mà prompt là thứ có thể chứa bí mật, chính vì thế
        # `_tom_tat_lenh` đã bỏ argv ra khỏi sổ. Bỏ argv (phù du) rồi ghi toàn văn
        # prompt ra đĩa world-readable VĨNH VIỄN là mở rộng bề mặt lộ, không phải
        # thu hẹp (audit vòng 3). Thư mục cũng siết 0700.
        _fd = os.open(ban_chup, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(_fd, "wb") as _f:
            _f.write(b)
        try:
            os.chmod(thu_muc, 0o700)
        except OSError:
            pass                 # Windows/ổ lạ không chỉnh được: không phải lý do dừng
        ban_ghi["prompt_ban_chup"] = str(ban_chup)
        if any("{PROMPT_FILE}" in x for x in lenh_con):
            lenh_con = [x.replace("{PROMPT_FILE}", str(ban_chup)) for x in lenh_con]
            ban_ghi["prompt_kin_hoan_toan"] = True
        else:
            ban_ghi["prompt_kin_hoan_toan"] = False
        _ghi_so(thu_muc, ban_ghi, khoa_ky)
    elif any("{PROMPT_FILE}" in x for x in lenh_con):
        # Có chỗ thay mà không có gì để thay: con nhận CHUỖI NGUYÊN VĂN
        # "{PROMPT_FILE}" làm đường dẫn, rc=0, sổ ghi "xong" — người vận hành tin
        # prompt đã được neo còn agent nhận một đường dẫn vô nghĩa. Im lặng ở đây
        # là fail-open, nên chặn hẳn.
        raise Chan(MA_THAM_SO,
                   "lenh co {PROMPT_FILE} nhung khong truyen --prompt-file: "
                   "con se nhan chuoi nguyen van")

    if co_kq:   # #1695 (1a): MỌI lần xuất hiện, mọi đối số, đường dẫn tuyệt đối (run_root đã resolve)
        lenh_con = [x.replace(_CHO_GIU_KET_QUA, ban_ghi["ket_qua_tep"]) for x in lenh_con]
    f_out = ctx["f_out"] = (thu_muc / "stdout.log").open("w", encoding="utf-8")
    do_model = _la_codex(qd)
    # Lượt codex: stderr đi qua ỐNG và bộ lọc danh sách cho phép, tệp mở nhị phân để ghi đúng byte.
    # Không đệm (R26-COUNT-09 vòng 2): mỗi write là một lời gọi hệ thống, nên `_ghi_het` đếm được đúng phần chưa ghi.
    f_err = ctx["f_err"] = (thu_muc / "stderr.log").open("wb" if do_model else "w",
                                          **({"buffering": 0} if do_model else {"encoding": "utf-8"}))
    them = {}
    bo_loc = None
    sandbox = None
    if do_model:
        env = dict(os.environ)
        # GHI ĐÈ, không nối: RUST_LOG thừa kế có thể bật target khác mang credential (R25-SEC-01).
        rust_log_cu = env.get("RUST_LOG")
        env["RUST_LOG"] = _RUST_LOG_DO_MODEL
        if rust_log_cu:
            ban_ghi["model_phuc_vu_rust_log_ke_thua_bi_ghi_de"] = True
        them["env"] = env
    if platform.system() == "Windows":
        them["creationflags"] = _co_sinh_con_windows()   # wp1803: TREO, xem `_nhot_job_roi_tiep_tuc`
    else:
        # nhóm tiến trình riêng: điều kiện CẦN để giết được cả con cháu sau này
        them["start_new_session"] = True
    # #1252 §2.3: mốc chụp đầu SAU mọi chốt/probe — `chot_sach` (git status) đã làm mới bộ đệm stat của
    # `.git/index` (S6) — và ngay trước khi sinh con. Không được dời lên trước `chay_cac_chot` (A17).
    # Codex F3: loại CẢ cây --run-root (spec §2.2), không chỉ thư mục lượt này.
    loai_tru = run_root if _nam_trong(run_root, kq["workspace"]) else None
    chup_truoc = None
    if ban_ghi["chup_workspace"]:
        try:
            chup_truoc = _chup_an_toan(kq["workspace"], loai_tru)
        except KeyboardInterrupt:      # Codex F5: ngắt khi chụp đầu ⇒ chưa sinh con, sổ phải KẾT THÚC
            ban_ghi.update(_ket_qua_snapshot(None, None, False), trang_thai="bi_ngat",
                           ly_do_dung="bi ngat trong luc chup workspace truoc; chua sinh con",
                           ket_thuc_utc=_bay_gio().isoformat())
            _gan_truong_tin_hieu(ban_ghi, ctx)
            _ghi_so(thu_muc, ban_ghi, khoa_ky)
            f_out.close(); f_err.close()
            _dong_bo_so(thu_muc, ban_ghi, khoa_ky, ctx)
            return 130
        han_chup = _doc_iso(kq["deadline_utc"]) if kq["deadline_utc"] else None
        if han_chup is not None and _bay_gio() >= han_chup:   # Codex F6: chụp chậm không được sinh con quá hạn
            ban_ghi.update(_khoa_chup_som(True, chup_truoc))   # Codex lượt 4 F8: đủ khoá snapshot §2.4
            ban_ghi.update(trang_thai="hong", ly_do_dung="han chot da qua sau khi chup workspace; khong sinh con",
                           ket_thuc_utc=_bay_gio().isoformat())
            _ghi_so(thu_muc, ban_ghi, khoa_ky)
            f_out.close(); f_err.close()
            raise Chan(MA_HAN, "han chot da qua sau khi chup workspace; khong sinh con")
    dfd_kq = danh_tinh_kq = None   # #1695 (1a): fd ghim RIÊNG, mở trước fd của khối chụp; ghim lỗi ⇒ không sinh con
    if co_kq:
        try:
            with _hoan_tam(ctx):
                dfd_kq = ctx["dfd_kq"] = _FdGhim(_mo_thu_muc_luot(thu_muc)) if _CO_DIR_FD else None
            if not _CO_DIR_FD and (danh_tinh_kq := _danh_tinh(thu_muc)) is None:
                raise OSError("khong do duoc danh tinh thu muc luot")
        except OSError:
            ban_ghi.update(trang_thai="hong", ly_do_dung="khong ghim duoc thu muc luot cho {KET_QUA_FILE}",
                           ket_thuc_utc=_bay_gio().isoformat(),
                           **_khoa_chup_som(ban_ghi["chup_workspace"], chup_truoc))
            _ghi_so(thu_muc, ban_ghi, khoa_ky)
            f_out.close(); f_err.close()
            raise Chan(MA_THAM_SO, "khong ghim duoc thu muc luot cho {KET_QUA_FILE}") from None
    dfd_luot = None
    danh_tinh_luot = _danh_tinh(thu_muc)   # Connector P2: nhánh dự phòng (không dir_fd) đối chiếu danh tính này
    if ban_ghi["chup_workspace"]:
        with contextlib.suppress(OSError), _hoan_tam(ctx):
            dfd_luot = ctx["dfd_luot"] = _mo_thu_muc_luot(thu_muc)
    if dau_profile is not None:   # wp1885 F19: env con thừa kế phải trùng dấu đã chụp trước probe trust
        env_con = them["env"] if "env" in them else os.environ
        if _chup_bien_profile(env_con) != dau_profile:
            ban_ghi.pop("void_reason", None)   # wp1885 F19: drift tiền phóng không được chứng nhận machine-void
            ban_ghi.update(trang_thai="hong", giai_doan="truoc_phong", ma_thoat=MA_PROBE, ly_do_dung=_LY_DO_TROI_PROFILE,
                           ket_thuc_utc=_bay_gio().isoformat(),
                           **_khoa_chup_som(ban_ghi["chup_workspace"], chup_truoc))   # wp1885 F19 F8
            _ghi_so(thu_muc, ban_ghi, khoa_ky)
            f_out.close(); f_err.close()
            _dong_dfd_luot(ctx)
            if dfd_kq is not None:
                with _hoan_tam(ctx):   # `dong()` chỉ chạy một lần nên không cần xoá tham chiếu trong ctx
                    dfd_kq.dong()
            raise Chan(MA_PROBE, _LY_DO_TROI_PROFILE)
    dfd_nhip = None   # wp2178 M1: mở sau nhánh `dau_profile` để đường thoát ấy không rò fd
    if _CO_DIR_FD:
        with contextlib.suppress(OSError), _hoan_tam(ctx):
            dfd_nhip = ctx["dfd_nhip"] = _FdGhim(_mo_thu_muc_luot(thu_muc))
    ctx["hoan_phat_lai"], sinh_xong = True, False
    p = job = None
    try:
        p = ctx["p"] = _phong(lenh_con, executable=exe, cwd=kq["workspace"],
                             stdout=f_out, stderr=subprocess.PIPE if do_model else f_err,
                             stdin=subprocess.DEVNULL, **them)
        # Nhot con vao Job Object TRUOC khi no chay lenh dau tien: chi job giu duoc hau due
        # mo coi tren Windows (xem `_job_windows`). Tren POSIX tra None, khong anh huong gi.
        job = ctx["job"] = _nhot_job_roi_tiep_tuc(p)
        if do_model:
            bo_loc = _BoLocStderr(p.stderr, f_err)
            ctx["bo_loc"] = bo_loc
            bo_loc.bat_dau()
            sandbox = ctx["sandbox"] = _LayMauSandbox(p.pid, str(kq["workspace"]))
            sandbox.bat_dau()
    except (OSError, ValueError, RuntimeError) as e:
        _tat_hoan_phat_lai(ctx, co_loi=True)
        if p is not None and platform.system() == "Windows":
            if job is not None:
                _api_job().CloseHandle(job)  # KILL_ON_JOB_CLOSE
            with contextlib.suppress(OSError):
                p.kill()
            with contextlib.suppress(OSError, subprocess.TimeoutExpired):
                p.wait(timeout=5)
            if p.stderr:
                with contextlib.suppress(OSError):
                    p.stderr.close()
        if isinstance(e, ValueError):
            ban_ghi.pop("void_reason", None)
        ban_ghi.update(trang_thai="hong", ly_do_dung=f"khong chay duoc lenh: {e}",
                       ket_thuc_utc=_bay_gio().isoformat(),
                       **_khoa_chup_som(ban_ghi["chup_workspace"], chup_truoc))   # Codex lượt 5 F8
        _gan_truong_tin_hieu(ban_ghi, ctx)
        _ghi_so(thu_muc, ban_ghi, khoa_ky)
        _dong_bo_so(thu_muc, ban_ghi, khoa_ky, ctx)
        raise Chan(MA_THAM_SO, f"khong chay duoc lenh: {e}")
    else:
        # Once a child has started, a timeout/nonzero exit does not prove its cause.
        # Keep the requested label for audit, not as a machine-void certificate.
        # The existing consumer rejects a signed record without void_reason.
        requested_void = ban_ghi.pop("void_reason", None)
        if requested_void:
            ban_ghi["void_reason_requested"] = requested_void
        ban_ghi["failure_class"] = "unknown"

        khoa = ctx["khoa"] = _khoa_danh_tinh(p.pid)
        ban_ghi.update(pid=p.pid, khoa_danh_tinh=khoa)
        if platform.system() == "Windows":
            ban_ghi["job_windows"] = job is not None
        if khoa is None:
            # Nói RÕ vì sao thiếu, đừng để phía đọc phải đoán. Con thoát quá nhanh là
            # ca lành; không lấy được khoá cho một tiến trình CÒN SỐNG mới là ca đáng lo.
            ban_ghi["khoa_thieu_ly_do"] = ("con da thoat truoc khi lay duoc khoa"
                                           if p.poll() is not None
                                           else "khong doc duoc danh tinh du tien trinh con song")
        _ghi_so(thu_muc, ban_ghi, khoa_ky)
        sinh_xong = True
    finally:
        _tat_hoan_phat_lai(ctx, co_loi=not sinh_xong)   # F07: chưa xong ở đây tức là khối thoát bằng ngoại lệ
        if not sinh_xong:   # M01: kể cả khi chính `_ghi_so` ném; #1695 M05: đóng TƯỜNG MINH, không chờ traceback
            _dong_tai_nguyen_tin_hieu(ctx)
    _phat_lai_tin_hieu(ctx)
    if not a.json:
        print(f"short_id  : {sid}")
        print(f"run_id    : {rid}")
        print(f"so        : {thu_muc}")

    han = _doc_iso(kq["deadline_utc"]) if kq["deadline_utc"] else None
    qua_han = False
    bi_ngat = False
    try:
        ban_ghi["nhip_loi"] = 0
        _ghi_nhip(thu_muc, ban_ghi, dfd_nhip)
        while True:
            con_lai = None if han is None else (han - _bay_gio()).total_seconds()
            cho = CHU_KY_NHIP_GIAY if con_lai is None else min(CHU_KY_NHIP_GIAY, max(0.0, con_lai))
            try:
                ma = p.wait(timeout=cho)
                break
            except subprocess.TimeoutExpired:
                if han is not None and (han - _bay_gio()).total_seconds() <= 0:
                    qua_han = True
                    ket_giet = _giet_qua_han(p.pid, khoa, job)
                    ban_ghi["ly_do_dung"] = "qua han: " + ket_giet.mo_ta
                    ban_ghi["giet_tron_ven"] = ket_giet.tron_ven
                    # 124 CHỈ khi cả cây đã chết. Mẹ chết mà cháu chưa xác nhận vẫn là
                    # 125: có tiến trình mồ côi đang ghi tiếp vào workspace.
                    ma = MA_QUA_HAN if ket_giet.tron_ven else MA_GIET_HUT
                    try:
                        p.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        pass
                    break
                _ghi_nhip(thu_muc, ban_ghi, dfd_nhip)
    except KeyboardInterrupt:
        ban_ghi["ly_do_dung"] = "bi ngat: " + _giet_cay(p.pid, khoa, job).mo_ta
        bi_ngat = True
        ma = 130
    finally:
        if dfd_nhip is not None:
            ctx["dfd_nhip"] = None
            dfd_nhip.dong()
        f_out.close()
        if sandbox is not None:
            sandbox.ket_thuc(5)
            ctx["sandbox"] = None
        if bo_loc is not None:
            # Hậu duệ còn giữ ống thì EOF không tới: chờ có hạn, CHỐT trạng thái, rồi mới đóng tệp — trong một lời gọi.
            bo_loc.ket_thuc(10)
            ctx["bo_loc"] = None
        else:
            f_err.close()
    if bo_loc is not None:
        bo_loc.ghi_so(ban_ghi)
    if sandbox is not None:
        sandbox.ghi_so(ban_ghi, thu_muc / "stdout.log")
    kq_chup = None
    ngat_khi_chup = False
    if ban_ghi["chup_workspace"]:
        # Codex F5 (lượt 1 + lượt 2): vùng bắt ngắt phủ TỪ chụp sau TỚI hết ghi tệp bằng chứng.
        try:
            cay_chet = _cay_da_chet(p.pid, job)
            chup_sau = _chup_an_toan(kq["workspace"], loai_tru)
            kq_chup = _ket_qua_snapshot(chup_truoc, chup_sau, cay_chet)
            for ten, ban in (("snapshot-truoc.txt", chup_truoc), ("snapshot-sau.txt", chup_sau)):
                if ban is None:
                    continue
                if not cay_chet:       # Codex lượt 2 F1: còn hậu duệ sống thì không ghi gì vào thư mục lượt
                    kq_chup["snapshot_tep_chup_bo_qua"] = "cay_chua_chung_minh_chet"
                    continue
                if not (_cung_thu_muc(thu_muc, dfd_luot) if _CO_DIR_FD
                        else danh_tinh_luot is not None and _danh_tinh(thu_muc) == danh_tinh_luot):   # đường dẫn bị lái
                    kq_chup.update(snapshot_ket_qua="khong_do_duoc", snapshot_ly_do="chup_loi",
                                   snapshot_tep_chup_bo_qua="thu_muc_luot_bi_doi")
                    continue
                try:
                    _ghi_tep_0600(thu_muc / ten, ban[1], dfd_luot)
                except OSError:        # Codex F2: thiếu tệp bằng chứng thì KHÔNG công bố sạch
                    kq_chup.update(snapshot_ket_qua="khong_do_duoc", snapshot_ly_do="chup_loi")
        except KeyboardInterrupt:
            ngat_khi_chup = True
            kq_chup = _ket_qua_snapshot(chup_truoc, None, False)
        finally:
            _dong_dfd_luot(ctx)
        ban_ghi.update(kq_chup)

    if khoa is None and qua_han:
        # không giết được vì không có khoá: nói thẳng, đừng báo "đã dừng"
        ma = MA_DANH_TINH

    # Mã thoát của tiến trình con có thể nằm ngoài 0..255 (Windows trả -1 =
    # 4294967295). Trả thẳng ra thì bị cắt còn 255 hoặc 0 - phía gọi đọc nhầm
    # "hỏng" thành "xong". Giữ số THẬT trong sổ, trả ra một mã hợp lệ.
    ma_that = ma
    if not isinstance(ma, int) or not (0 <= ma <= 255):
        ban_ghi["ma_thoat_that"] = ma
        ma = 1

    # #387: mốc kết thúc lấy TRƯỚC khi đợi cây, nên `ket_thuc_utc`/`thoi_luong_giay` không gồm thời gian đợi. Đợi
    # TRƯỚC phép đọc lại sổ bên dưới, để `stop` hoàn tất trong lúc đợi vẫn được thấy (không mở lại cửa sổ t50).
    ket_thuc = _bay_gio()
    moc_cho = time.monotonic()
    ngat_khi_cho = False
    try:
        log_cay_chet = _cho_cay_chet_truoc_bam(p.pid, job, _HAN_CHO_CAY_TRUOC_BAM_LOG)
    except KeyboardInterrupt:
        log_cay_chet, ngat_khi_cho = False, True
    ban_ghi.update(log_bam_cay_da_chet=log_cay_chet, log_bam_cho_giay=round(time.monotonic() - moc_cho, 3))
    # Có thể `stop` đã ghi "da_dung" trong lúc ta còn chờ. Đừng đè lên quyết định
    # đó: ĐÃ ĐO (codex) - stop ghi da_dung xong runner ghi đè thành "xong", nên
    # sổ nói lượt chạy kết thúc bình thường trong khi thực tế nó bị dừng.
    ctx["hoan"] = True
    so_moi = _doc_so(thu_muc) or {}
    if so_moi.get("trang_thai") in ("da_dung", "mo_coi"):
        ban_ghi["trang_thai"] = so_moi["trang_thai"]
        ban_ghi["ly_do_dung"] = so_moi.get("ly_do_dung") or ban_ghi.get("ly_do_dung")
    else:
        # "xong" nghĩa là CHẠY HẾT. Bản trước để Ctrl-C rơi vào nhánh này: lượt
        # chạy bị ngắt giữa chừng và con bị giết, mà `trang_thai` — đúng trường
        # `status` liệt kê — nói là kết thúc bình thường. Cùng lớp lỗi với t50.
        ban_ghi["trang_thai"] = ("bi_ngat" if bi_ngat
                                 else "qua_han" if qua_han else "xong")
    # #1252 §2.4: chỉ thay `xong`; qua_han/bi_ngat/da_dung giữ nguyên (A8). `ma_thoat` vẫn là mã THẬT.
    if ngat_khi_chup and ban_ghi["trang_thai"] == "xong":
        ban_ghi["trang_thai"] = "bi_ngat"
        ban_ghi["ly_do_dung"] = "bi ngat trong luc chup workspace sau"
        ma = 130
    if kq_chup is not None and ban_ghi["trang_thai"] == "xong":
        if kq_chup["snapshot_ket_qua"] == "ghi_workspace":
            ban_ghi["trang_thai"] = "ghi_workspace"
            ma = MA_GHI_WORKSPACE
        elif kq_chup["snapshot_ket_qua"] == "khong_do_duoc":
            ban_ghi["trang_thai"] = "khong_do_duoc_workspace"
            ma = MA_KHONG_DO_WORKSPACE
    # #387: Ctrl-C trong lúc đợi cây. Cùng quy tắc `ngat_khi_chup`: chỉ thay `xong`, `ma_thoat` vẫn là mã THẬT.
    if ngat_khi_cho and ban_ghi["trang_thai"] == "xong":
        ban_ghi["trang_thai"] = "bi_ngat"
        ban_ghi["ly_do_dung"] = "bi ngat trong luc doi cay truoc khi bam log"
        ma = 130
    # Wrapper thoát KHÔNG có nghĩa bản chụp đã hết việc: nó có thể vừa
    # sinh cháu, và cháu mới là người mở {PROMPT_FILE}. Xoá ngay khi p.wait()
    # trả về tạo một TOCTOU do chính launcher gây ra: sổ báo xong/rc=0
    # nhưng agent đọc trễ nhận ENOENT. Chỉ xoá khi đã CHỨNG MINH nhóm
    # tiến trình rỗng. Không đo được hoặc còn hậu duệ thì giữ bản 0600;
    # làm hỏng lần đọc tệ hơn việc tạm giữ một tệp kín cho tiến trình còn sống.
    # `== []` chu khong `not ...`: [] la DA CHUNG MINH rong, None la KHONG DO
    # DUOC. Tren Windows (va moi nen khong phai Linux/Darwin) _thanh_vien_nhom
    # luon tra None, nen o do dieu kien nay LUON sai va ban chup KHONG BAO GIO
    # bi xoa ngay. Do la lua chon co y (hong lan doc te hon giu mot tep kin),
    # nhung "khong xoa ngay" KHONG duoc thanh "nam lai vinh vien": `_cap_id`
    # quet don ban chup qua han o moi luot chay moi.
    # #387: Linux dùng kết quả đợi ở trên; nền khác giữ nguyên biểu thức cũ (đo một lần, không chờ).
    cay_da_chet = (log_cay_chet and platform.system() != "Windows") if _nen_do_cay_truoc_bam() else (_thanh_vien_nhom(p.pid) == [])
    if (ban_ghi.get("prompt_ban_chup") and not a.giu_ban_chup
            and cay_da_chet):
        try:
            Path(ban_ghi["prompt_ban_chup"]).unlink()
            ban_ghi["prompt_ban_chup_da_xoa"] = True
        except OSError:
            pass
    if not _nen_do_cay_truoc_bam():   # #387: nền khác Linux/Windows giữ mốc ở vị trí cũ, sau phép đo xoá prompt
        ket_thuc = _bay_gio()
    ban_ghi.update(ket_thuc_utc=ket_thuc.isoformat(), ma_thoat=ma_that)
    # wp484 g7 (connector P2 17-10, đo: run `47cf857e` ghi `xong`/0/`unknown`) — nhãn
    # "unknown" gán lúc con vừa sinh là đúng cho lượt chết GIỮA chừng; lượt đã CHẠY HẾT
    # và thoát 0 thì không có failure nào để phân lớp, giữ nhãn là khai sai trong sổ.
    if ban_ghi["trang_thai"] == "xong" and ma_that == 0:
        ban_ghi.pop("failure_class", None)
    # BẰNG CHỨNG ĐỊNH LƯỢNG cho câu "xong" — xem CẢNH BÁO ở đầu tệp. `trang_thai`
    # và `ma_thoat` chỉ nói về vòng đời tiến trình; ba số dưới đây là thứ duy nhất
    # trong sổ phân biệt được "đã làm" với "thoát 0 mà chưa làm gì". Tính ở đây
    # chứ không bắt người đọc tự trừ hai mốc thời gian: một phép tính phải làm tay
    # là một phép tính sẽ bị bỏ qua đúng lúc cần nhất.
    try:
        bat_dau = datetime.fromisoformat(ban_ghi["bat_dau_utc"])
        ban_ghi["thoi_luong_giay"] = round((ket_thuc - bat_dau).total_seconds(), 3)
    except (ValueError, KeyError, TypeError):
        ban_ghi["thoi_luong_giay"] = None    # không đo được thì nói KHÔNG ĐO ĐƯỢC
    if co_kq:   # #1695 (1b): SAU `_cho_cay_chet_truoc_bam`, cùng khối băm log; fd ghim đóng ở đúng một chỗ
        ctx["dfd_kq"] = None   # `finally` dưới giữ quyền đóng; `hoan` đã bật nên tín hiệu không ném vào khe này
        try:
            ban_ghi.update(_doc_ket_qua(thu_muc, dfd_kq, danh_tinh_kq))
        finally:
            if dfd_kq is not None:
                dfd_kq.dong()
    # Cùng lượt đọc với SHA-256. Quá giới hạn thì bỏ toàn bộ mẫu, vẫn băm tới EOF.
    mau_err = bytearray() if agy_meta and ma_that in (3, 4) else None
    ban_ghi["log_bam_luc_utc"] = _bay_gio().isoformat()   # #387: gán NGAY TRƯỚC vòng băm
    for ten, ten_bam, tep in (("stdout_byte", "stdout_sha256", "stdout.log"),
                              ("stderr_byte", "stderr_sha256", "stderr.log")):
        try:
            duong = thu_muc / tep
            ban_ghi[ten] = duong.stat().st_size
            bam = hashlib.sha256()
            with duong.open("rb") as f:
                for khoi in iter(lambda: f.read(1024 * 1024), b""):
                    bam.update(khoi)
                    if tep == "stderr.log" and mau_err is not None:
                        if len(mau_err) + len(khoi) > _GIOI_HAN_CHAN_DOAN:
                            mau_err = None
                        else:
                            mau_err.extend(khoi)
            ban_ghi[ten_bam] = bam.hexdigest()
        except OSError:
            ban_ghi[ten] = None
            ban_ghi[ten_bam] = None
    ban_ghi.update(tam.go() if tam else {})
    _gan_truong_tin_hieu(ban_ghi, ctx)
    if ban_ghi.get("tam_trust_da_go") is False and ban_ghi["trang_thai"] == "xong":
        ban_ghi["trang_thai"], ma = "trust_tam_chua_go", MA_TRUST_TAM_CHUA_GO
    _ghi_ly_do_con(ban_ghi, mau_err)
    _ghi_so(thu_muc, ban_ghi, khoa_ky)
    _dong_bo_so(thu_muc, ban_ghi, khoa_ky, ctx)
    if a.json:
        print(_json_an_toan(ban_ghi))
    else:
        print(f"trang thai: {ban_ghi['trang_thai']}  ma_thoat={ma}")
        # In CẠNH nhau, không để người đọc phải mở sổ mới thấy: "xong ma_thoat=0"
        # đứng một mình là câu dễ tin nhất và cũng dễ sai nhất.
        print(f"thoi luong: {ban_ghi.get('thoi_luong_giay')}s  "
              f"stdout={ban_ghi.get('stdout_byte')}B  "
              f"stderr={ban_ghi.get('stderr_byte')}B")
        if ban_ghi["ly_do_dung"]:
            print(f"ly do     : {ban_ghi['ly_do_dung']}")
    return ma


def lenh_status(a) -> int:
    run_root = Path(a.run_root).expanduser().resolve()   # xem lenh_run
    if a.id:
        thu_muc = _tim_luot(run_root, a.id)
        if thu_muc is None:
            raise Chan(MA_THAM_SO, f"khong thay luot chay: {a.id}")
        so = _doc_so(thu_muc)
        if so is None:
            raise Chan(MA_THAM_SO, f"so luot chay hong: {thu_muc}")
        if so.get("trang_thai") == "dang_chay":
            so = {**so, "launcher_song": _launcher_song(so)}
        if so.get("trang_thai") == "dang_chay":
            so = {**so, "nhip_cuoi_utc": _doc_nhip(thu_muc)}
        _in_an_toan(_json_an_toan(so, indent=2))   # #1252 F7: không để stdout thay byte lạ bằng "?"
        return MA_OK
    ds = []
    hong = False
    if run_root.is_dir():
        for p in sorted(run_root.iterdir()):
            if not p.is_dir():
                continue
            so = _doc_so(p)
            if so:
                muc = {k: so.get(k) for k in
                       ("short_id", "ten", "trang_thai", "ma_thoat", "bat_dau_utc",
                        "thoi_luong_giay", "stdout_byte", "stderr_byte")}
                if so.get("trang_thai") == "dang_chay":
                    muc["launcher_song"] = _launcher_song(so)
                    muc["nhip_cuoi_utc"] = _doc_nhip(p)
                ds.append(muc)
            elif (p / "run.json").exists():
                # Sổ hỏng mà im lặng bỏ qua là fail-open: danh sách rỗng trông
                # hệt như "không có lượt nào". Nói ra, và trả mã khác 0.
                ds.append({"thu_muc": p.name, "loi": "run.json khong doc duoc"})
                hong = True
    _in_an_toan(json.dumps(ds, ensure_ascii=False, indent=2))
    return MA_THAM_SO if hong else MA_OK


def lenh_stop(a) -> int:
    run_root = Path(a.run_root).expanduser().resolve()   # xem lenh_run
    thu_muc = _tim_luot(run_root, a.id)
    if thu_muc is None:
        raise Chan(MA_THAM_SO, f"khong thay luot chay: {a.id}")
    so = _doc_so(thu_muc)
    if so is None:
        raise Chan(MA_THAM_SO, f"so luot chay hong: {thu_muc}")
    pid, khoa = so.get("pid"), so.get("khoa_danh_tinh")
    song = _launcher_song(so) if so.get("trang_thai") == "dang_chay" else None
    if not pid:
        raise Chan(MA_THAM_SO, "so khong co pid")
    if khoa is None:
        # KHÔNG nới thành "đã xong thì trả OK": thiếu khoá nghĩa là KHÔNG ĐO ĐƯỢC
        # gì cả, kể cả việc con cháu đã chết hay chưa. Trên Linux `stop` trả 0 cho
        # lượt đã xong là vì `_giet_cay` ĐO được tiến trình đã biến mất, không phải
        # vì suy ra từ nhãn trong sổ. Vòng 5 đã thử nới chỗ này và nó đụng thẳng
        # t32 — đúng ra thì t32 mới là bên giữ doctrine.
        print("KET LUAN  : TU CHOI - khong co khoa danh tinh, khong giet theo PID tran")
        return MA_DANH_TINH
    # VẪN chạy _giet_cay kể cả khi sổ nói đã kết thúc: nhãn có thể cũ, và chốt
    # danh tính phải được hỏi (t31). Chỉ KHÔNG đổi nhãn của một lượt đã kết thúc —
    # bản trước ghi đè trang_thai="da_dung" lên lượt vừa "xong" bình thường, tức
    # sổ nói nó bị dừng trong khi nó chạy hết. Đúng lớp lỗi mà t50 khoá ở chiều
    # ngược lại (runner đè lên quyết định của stop); chiều này bị bỏ sót.
    ket = _giet_cay(int(pid), khoa)
    if so.get("trang_thai") in TRANG_THAI_KET_THUC:
        print(f"KET LUAN  : luot chay da ket thuc tu truoc "
              f"(trang_thai={so['trang_thai']}); {ket.mo_ta}")
    else:
        mo_coi = song is False
        tt = "mo_coi" if mo_coi else "da_dung"
        ly_do = ("launcher mat truoc khi chot so; " + ket.mo_ta) if mo_coi else ket.mo_ta
        if mo_coi:
            tien_to = "launcher mat truoc khi chot so; "
            nhip = _doc_nhip(thu_muc) or "khong_co"
            ly_do = ly_do.replace(tien_to, f"{tien_to}nhip cuoi {nhip}; ", 1)
        so.update(trang_thai=tt, ly_do_dung=ly_do,
                  giet_tron_ven=ket.tron_ven, ket_thuc_utc=_bay_gio().isoformat())
        _ghi_so(thu_muc, so)
        print(f"KET LUAN  : {ly_do}")
    if ket.tron_ven:
        return MA_OK
    # TỪ CHỐI giết (10) KHÁC đã-giết-mà-chưa-trọn-vẹn (125). Bản trước trả 10 cho
    # cả hai, nên một cảnh báo "còn tiến trình mồ côi" đọc y hệt "không có khoá".
    return MA_DANH_TINH if ket.tu_choi else MA_GIET_HUT


# ------------------------------------------------------------ kiểm công cụ môi trường

# Vì sao có `doctor`: cùng một lệnh phải chạy được ở máy Windows của người dùng,
# ở máy macOS/Linux, và trong container của phiên remote — mà ba nơi đó KHÔNG có
# cùng bộ công cụ. Container Claude Code trên web ĐÃ ĐO ngày 12-08-2026: có
# python/git/node/claude, KHÔNG có codex, gh, pwsh. Thiếu công cụ mà chỉ lộ ra
# giữa chừng thì lượt chạy hỏng ở chỗ khó đọc; hỏi trước thì hỏng ở chỗ dễ đọc.
#
# Bảng này KHÔNG cài gì cả — nó chỉ đo và chỉ ra lệnh cài chính thức. Việc cài do
# hook phiên (.claude/hooks/session-start.sh) hoặc do người dùng làm.
CONG_CU = [
    {"ten": "git", "bat_buoc": True, "ung_vien": ["git"],
     "vi_sao": "moi chot neo HEAD/ref/worktree deu qua git",
     "cai": {"Windows": "winget install --id Git.Git -e",
             "Darwin": "xcode-select --install  (hoac: brew install git)",
             "Linux": "sudo apt-get install -y git"}},
    {"ten": "python", "bat_buoc": True, "ung_vien": ["python3", "python", "py"],
     "vi_sao": "chinh launcher nay chay bang python",
     # Windows KHONG co lenh `python3` (chi `python` va `py`) - dung doi tai lieu
     # bat nguoi ta cai them mot bi danh; nhan CA BA ten la du.
     "cai": {"Windows": "winget install --id Python.Python.3.12 -e",
             "Darwin": "brew install python@3.12",
             "Linux": "sudo apt-get install -y python3"}},
    # `ci: False` — KHÔNG phải nới tay, mà vì một fail-close đặt sai chỗ ở đây TẮT
    # LUÔN PHÉP ĐO. Đã trả giá đúng một lượt: `launcher-windows.yml` chỉ cài `rg` rồi
    # chạy `doctor`; đặt `claude`/`codex` bắt buộc làm `doctor` trả 12 trên CẢ hai nền,
    # và mọi bước sau — 110 ca, 66 đột biến, bốn probe Windows — bị SKIP sạch. Runner CI
    # ĐO chính launcher, nó không chạy phiên agent, nên đòi chuỗi công cụ agent ở đó là
    # đòi sai thứ. Cùng câu kho đã ghi: cổng tự tắt khi thiếu công cụ là cổng không tồn
    # tại đúng lúc nó cần nhất.
    {"ten": "claude", "bat_buoc": {"mac_dinh": True, "remote": True, "ci": False},
     "ung_vien": ["claude"],
     "vi_sao": "CLI chinh thuc de goi phien Claude (khong tu viet script spawn)",
     "cai": {"*": "npm install -g @anthropic-ai/claude-code"},
     # `claude auth status` in JSON co cau truc (`loggedIn`, `authMethod`), tuc
     # co the DOC va doi chieu — khac han `codex login status` ngay duoi.
     "xac_thuc": ["auth", "status"]},
    {"ten": "codex", "bat_buoc": {"mac_dinh": True, "remote": True, "ci": False},
     "ung_vien": ["codex"],
     "vi_sao": "CLI chinh thuc de goi phien Codex (khong tu viet script spawn)",
     "cai": {"*": "npm install -g @openai/codex"}},
    # CO Y KHONG khai `xac_thuc` cho codex, du nhanh nguon co khai `["login","status"]`.
    # CLAUDE.md ghi thang: **`codex login status` NOI DOI** — rc=0 "Logged in" trong khi
    # moi loi goi tra 401, va kho DA TRA GIA HAI lan vi tin no. `_xac_thuc` ket luan
    # "dat" khi rc=0 va co dau ra, dung hai dieu ma ban noi doi thoa man => no bien
    # tin hieu SAI THANH XANH thanh mot cong. Do 17-08-2026 tai container nay:
    # `codex login status` rc=0 "Logged in using ChatGPT" VA `codex exec` that su chay
    # (rc=0) — hai ben DONG Y hom nay. Mot mau dong y KHONG chung minh probe dang tin;
    # kho da do no BAT DONG truoc day. Cong chi duoc dung tin hieu KIEM CHUNG DUOC.
    # Muon do auth cua codex thi phai do bang mot loi goi THAT (vd `codex exec` mot
    # cau lenh re) chu khong hoi `login status` — viec do thuoc buoc 3.
    # rg (ripgrep): codex và Claude Code đều gọi nó để tìm trong mã. Nhanh hơn grep
    # nhiều lần, tôn trọng .gitignore, và đọc UTF-8 đúng — quan trọng với kho tiếng
    # Việt, nơi `findstr` của Windows đọc sai dấu.
    #
    # BẮT BUỘC từ 15-08-2026 (trước đó là tuỳ chọn, lý do cũ: "mọi chốt trong tệp này
    # chạy được khi thiếu nó"). Lý do cũ đúng về LAUNCHER và sai về VIỆC: thiếu `rg`
    # thì lệnh tìm của agent gãy giữa chừng chứ KHÔNG tự lùi về `grep`, nên phiên mất
    # khả năng tra cứu mà không báo lỗi ở chỗ đọc được. Một công cụ mà thiếu nó phiên
    # vẫn "chạy" nhưng làm việc sai thì nguy hơn công cụ thiếu là chết ngay.
    # wp802 (Q5/Q6): PHẢI khớp `rg.cai` của ops/cong_cu.yaml và hook — `r802_bang_cai_rg_khop_cong_cu_yaml`.
    {"ten": "rg", "bat_buoc": True, "ung_vien": ["rg"],
     "vi_sao": "tim trong ma - codex/Claude Code goi rg; findstr doc sai dau tieng Viet",
     "cai": {"Windows": "winget install --id BurntSushi.ripgrep.MSVC -e"
                        " --accept-source-agreements --accept-package-agreements"
                        " --disable-interactivity"
                        " || choco install ripgrep --yes --no-progress",
             "Darwin": "brew install ripgrep",
             "Linux": "sudo apt-get install -y ripgrep"}},
    # bash: `.claude/settings.json` gọi hook qua bash và session-start.sh là bash
    # script. Máy Windows KHÔNG có Git Bash thì hook hỏng, mà doctor cũ vẫn in
    # "DU CONG CU BAT BUOC" — đo thiếu đúng chỗ môi trường phụ thuộc (audit vòng 3).
    {"ten": "bash", "bat_buoc": True, "ung_vien": ["bash"],
     "vi_sao": "hook SessionStart la bash script; Windows can Git Bash",
     "cai": {"Windows": "winget install --id Git.Git -e  (kem Git Bash)",
             "Darwin": "co san", "Linux": "sudo apt-get install -y bash"}},
    # gh — BAT BUOC THEO NEN, khong phai mot bool chung cho moi noi.
    #
    # Day la ket luan cua BUOC 3, va no khac ca hai phia truoc do. Nhanh nguon khai
    # `bat_buoc: True` (ADR-0017: PR/Issue la nguon su that dieu phoi, nen mat `gh`
    # la mat duong du phong). Buoc 2 cua toi ha xuong `False` voi ly do "proxy chan
    # api.github.com" — LY DO AY SAI VE CHI TIET, do lai 17-08-2026 moi ro:
    #
    #   /rate_limit          -> 200, CO header X-GitHub-*   (toi GitHub)
    #   /user                -> 200, CO header X-GitHub-*   (toi GitHub)
    #   /repos/<kho>         -> 403, KHONG header GitHub    (proxy tu sinh)
    #   /repos/<kho>/pulls/N -> 403, KHONG header GitHub    (proxy tu sinh)
    #   co token va khong token: KET QUA Y HET => chinh sach theo DUONG DAN,
    #   khong theo danh tinh (dung nhu CLAUDE.md ghi).
    #
    # Nen su that KHONG phai "gh khong ket noi duoc" ma la mot thu NGUY HIEM HON:
    # `gh auth status` hoi `/user` — duong DUOC PHEP — nen no bao "da xac thuc"
    # ngon lanh, roi MOI lenh viec that (`gh pr view`, `gh api repos/...`) an 403.
    # Mot cong cu qua duoc phep tu kiem ma khong lam noi viec thi TE HON cong cu
    # vang mat: no bien mot loi ha tang thanh mot loi "chac tai quyen token", va
    # nguoi doc di sai huong. Dung ho `codex login status` NOI DOI.
    #
    # Vi vay: BAT BUOC o may nguoi dung (noi gh chay that va la duong du phong
    # thuc su), KHONG bat buoc o phien remote (noi no chi biet noi doi). Mot bool
    # chung se phai sai o mot trong hai noi. `doctor` van LUON do va in ca hai
    # duong REST, de khong ai ket luan tu duong hong.
    {"ten": "gh", "bat_buoc": {"mac_dinh": True, "remote": False, "ci": False},
     "ung_vien": ["gh"],
     "vi_sao": "duong du phong/chan doan GitHub; o remote kho di bang MCP github + git",
     "cai": {"Windows": "winget install --id GitHub.cli -e  (hoac: choco install gh -y)",
             "Darwin": "brew install gh", "Linux": "sudo apt-get install -y gh"}},
    # npm: session-start.sh rẽ nhánh trên `co npm`, không phải trên `node`.
    {"ten": "npm", "bat_buoc": False, "ung_vien": ["npm"],
     "vi_sao": "hook cai hai CLI agent bang npm; co node chua chac co npm",
     "cai": {"Windows": "winget install --id OpenJS.NodeJS.LTS -e",
             "Darwin": "brew install node", "Linux": "sudo apt-get install -y npm"}},
    {"ten": "node", "bat_buoc": False, "ung_vien": ["node"],
     "vi_sao": "can de cai hai CLI tren",
     "cai": {"Windows": "winget install --id OpenJS.NodeJS.LTS -e",
             "Darwin": "brew install node", "Linux": "sudo apt-get install -y nodejs npm"}},
    {"ten": "llm", "bat_buoc": False, "ung_vien": ["llm"],
     "vi_sao": "CLI client goi OpenAI API (provider: openai_api, surface: llm_cli)",
     "cai": {"*": "pip install llm  (hoac: uv tool install llm / brew install llm)"}},
    {"ten": "agy", "bat_buoc": False, "ung_vien": ["agy"],
     "vi_sao": "CLI client cho Google Antigravity (provider: google_antigravity, surface: antigravity)",
     "cai": {"Windows": "irm https://antigravity.google/cli/install.ps1 | iex",
             "Darwin": "curl -fsSL https://antigravity.google/cli/install.sh | bash",
             "Linux": "curl -fsSL https://antigravity.google/cli/install.sh | bash"},
     "xac_thuc": ["models"]},
    {"ten": "actionlint", "bat_buoc": False, "ung_vien": ["actionlint"],
     "vi_sao": "kiem tra cu phap va schema cua GitHub Actions workflow (M1)",
     "cai": {"*": "winget/brew install actionlint, hoac bash ops/cai_actionlint.sh"}},
    {"ten": "shellcheck", "bat_buoc": False, "ung_vien": ["shellcheck"],
     "vi_sao": "tinh huong va bat loi shell script trong kho (M1)",
     "cai": {"*": "winget/brew/apt-get install shellcheck"}},
]

# MODULE PYTHON — bảng RIÊNG, cố ý không nhét vào `CONG_CU`.
#
# `CONG_CU` đo bằng `shutil.which`, tức đo LỆNH TRÊN PATH. PyYAML không có binary
# nào cả: `which pyyaml` không bao giờ thấy gì. Thêm nó vào bảng trên thì `doctor`
# sẽ báo "thiếu" trên MỌI máy, kể cả máy đã cài — một chốt luôn đỏ là chốt sẽ bị bỏ
# qua, và bỏ qua được một chốt thì bỏ qua được cả bảng.
#
# `bat_buoc: False` là ĐO ĐƯỢC chứ không phải nhân nhượng: `launcher.py` KHÔNG import
# yaml (đo 16-08-2026: 0 lần nhắc trong cả tệp). Người cần nó là `ops/lease_publish.py`
# và `ops/lease_publish_test.py`. Đặt bắt buộc sẽ làm `doctor` thoát 12 trên máy chỉ
# gọi agent mà không đụng đường ops — chặn oan, và chặn oan cũng là một dạng nói dối.
#
# VÌ SAO ĐÁNG CÓ MỤC NÀY: thiếu PyYAML thì cổng đăng lease chết bằng `ImportError`
# giữa chừng chứ không nói "thiếu phụ thuộc". `ops/lease_publish.py` đã cố dịch câu
# ấy sang "thiếu PyYAML — `pip install pyyaml`", nhưng chỉ ở nhánh nó chạy được tới;
# hỏi TRƯỚC vẫn rẻ hơn hỏng GIỮA CHỪNG. Từ 16-08-2026 cả `ci.yml` lẫn
# `ops-publish-lease.yml` ghim `PyYAML==6.0.5`, nên máy dev lệch bản với CI là chuyện
# đọc được ngay ở đây thay vì đọc trong log CI.
MODULE_PY = [
    {"ten": "yaml", "goi_la": "PyYAML", "bat_buoc": False,
     "vi_sao": "ops/lease_publish.py + bo phan chung cua no doc/ghi lease bang YAML",
     "cai": {"*": "python -m pip install PyYAML==6.0.5   (dung so voi ci.yml)"}},
]


# HẠN PROBE PHỤ THUỘC NỀN — đo trên `windows-latest` 17-08-2026, KHÔNG phải đoán.
#
# Mốc 8s đặt theo cảm giác trên Linux đã dán nhãn SAI cho hai công cụ có thật và chạy
# được: `gh.EXE` và `npm.CMD` đều báo `KHONG chay duoc: timeout sau 8.0s`. Khởi động
# NGUỘI một `.EXE`/`.CMD` trên runner Windows (Defender quét lần đầu, `.CMD` còn phải
# qua `cmd.exe`) vượt xa 8s. Trên máy người dùng `gh` là BẮT BUỘC, nên mốc ấy làm
# `doctor` đỏ oan đúng chỗ nó phải đáng tin nhất.
#
# Đây là cùng lớp "chạy được ở đây" với hằng số: một con số hợp lý ở nền này là một
# chốt nói dối ở nền kia. Trần TỔNG cũng phải giãn theo, kẻo nới hạn từng probe rồi
# lại đụng trần chung và ra đúng nhãn sai ấy bằng đường khác.
# Bản môi trường ĐÃ CHUẨN HOÁ của lượt `doctor` đang chạy — đặt trong `lenh_doctor`.
# Bảng KHA_NANG gọi `_do_github` qua lambda nên không nhận được tham số; để `None`
# thì probe lại rơi về `os.environ` tức đúng bản giữ chỗ mà ta vừa loại.
_MOI_TRUONG_DA_DOC: dict[str, str] | None = None

# KẾT QUẢ PROBE XÁC THỰC CỦA LƯỢT `doctor` ĐANG CHẠY — khoá (đường dẫn, đối số), giá
# trị là bộ bốn của `_xac_thuc_kem_dau_ra` (ok, mô tả, quá hạn, đầu ra gộp).
# Vì sao có: cross-review PR "#426" (codex, P2 trên `4639462`) — `lenh_doctor` đã chạy
# `agy models` cho bảng `CONG_CU` (`xac_thuc`), rồi `_do_antigravity` ở khối `KHA_NANG`
# chạy lại CÙNG lệnh ấy chỉ để kết luận lại một chuyện đã có bằng chứng. `models` đi
# mạng: lần hai có thể quá hạn/ném trong khi lần một đã dương, và cổng tự lật kết
# luận. Nên mỗi lượt `doctor` chạy probe ĐÚNG MỘT LẦN và mọi phép đo sau đọc lại.
# Chỉ `lenh_doctor` ghi; `lenh_doctor` xoá sạch khi bắt đầu để lượt sau không đọc
# ảnh chụp của lượt trước. Gọi `_do_antigravity` NGOÀI `doctor` thì bảng rỗng và nó
# tự chạy probe như cũ — hợp đồng độc lập của hàm không đổi.
_XAC_THUC_DA_DO: dict[tuple[str, tuple[str, ...]], tuple[bool, str, bool, str]] = {}
_XAC_THUC_ENV_BAM: dict[tuple[str, tuple[str, ...]], str] = {}
_AGY_PHIEN_BAN_DA_DO: str | None = None
_AGY_NGUON_HOME_DA_DO: str | None = None
_GIOI_HAN_HOME_VANG = "doctor không quét ~/.gemini khi env không có biến nhà"

_LA_WINDOWS = platform.system() == "Windows"
PROBE_TIMEOUT_GIAY = 25.0 if _LA_WINDOWS else 8.0


def _tran_doctor() -> float:
    """Trần TỔNG suy từ SỐ PHÉP ĐO, không phải một con số chọn tay.

    Lỗi của bản trước (P2 cross-review PR "#143"): 120s là số tôi chọn cho "có vẻ
    rộng", trong khi bảng có thể chạy 9+ probe `--version` cộng probe auth, mỗi cái
    được phép tới 25s. Một chuỗi khởi động nguội HỢP LỆ ~13–20s là đủ vét sạch 120s
    TRƯỚC KHI đo tới các công cụ cuối bảng — rồi chúng bị báo là thiếu dù KHÔNG cái
    nào vượt hạn riêng. Tức trần tổng biến "hết ngân sách" thành "công cụ hỏng":
    đúng cái nhãn sai mà đợt này vừa đi sửa, chỉ khác đường tới.

    Nên trần phải LỚN LÊN THEO BẢNG. Cộng cả mục `xac_thuc` vì chúng cũng tiêu hạn,
    và cộng biên cho phần đo khả dụng chạy SAU vòng lặp.
    """
    # ĐẾM ĐÚNG SỐ PROBE SẼ CHẠY, không đếm số DÒNG trong bảng (P2 review "#143").
    # `_cac_duong_dan` trả MỌI executable khớp trong PATH — `python` có ba ứng viên
    # (`python3`/`python`/`py`), và một máy có nhiều bản `rg` thì mỗi bản là một
    # probe. Lấy `len(CONG_CU)` là giả định mỗi công cụ đúng một phép đo, tức lại
    # đặt trần theo thứ ta MONG chứ không theo thứ sẽ CHẠY.
    moi_truong = dict(os.environ)
    so_probe = 0
    for c in CONG_CU:
        try:
            n = len(_cac_duong_dan(c, moi_truong))
        except OSError:
            n = len(c.get("ung_vien") or [1])
        so_probe += max(1, n) + (1 if c.get("xac_thuc") else 0)
    return max(30.0, PROBE_TIMEOUT_GIAY * so_probe + 30.0)


def _bat_buoc(c: dict, moi_truong: dict[str, str]) -> bool:
    """Giải `bat_buoc` — bool, hoặc bảng theo NỀN.

    Vì sao cần: "công cụ này có bắt buộc không" KHÔNG có một câu trả lời đúng cho
    mọi nơi. `gh` là đường dự phòng thật trên máy người dùng, và là thứ chỉ biết
    nói dối trong container remote (xem chú thích tại mục `gh`). Ép một bool
    chung thì chắc chắn sai ở một trong hai nền — và cái sai đó là fail-close,
    tức nó CHẶN phiên chứ không chỉ báo nhầm.

    Khoá `remote` đọc `CLAUDE_CODE_REMOTE`, đúng biến mà `session-start.sh` đã
    dùng để quyết có cài gì không — một nguồn, không phải hai.
    """
    bb = c["bat_buoc"]
    if isinstance(bb, bool):
        return bb
    # CI ĐỨNG TRƯỚC `remote`: một runner có thể mang cả hai dấu, mà việc của nó
    # hẹp hơn hẳn — nó ĐO chính launcher, không phải chạy phiên agent.
    if moi_truong.get("GITHUB_ACTIONS") == "true" or moi_truong.get("CI") == "true":
        return bool(bb.get("ci", bb["mac_dinh"]))
    if moi_truong.get("CLAUDE_CODE_REMOTE", "") == "true":
        return bool(bb["remote"])
    return bool(bb["mac_dinh"])


def _doc_moi_truong() -> tuple[dict[str, str], dict]:
    """Chụp môi trường MỘT LẦN, trước khi resolve/chạy bất kỳ công cụ nào.

    Bản công khai chỉ ghi CÓ/KHÔNG và nguồn credential, tuyệt đối không ghi giá
    trị. Bản đầy đủ chỉ truyền cho tiến trình con. `GITHUB_PAT` là tên biến cũ
    của kho; gh chính thức đọc `GH_TOKEN`, nên ánh xạ trong môi trường CON thay
    vì ghi credential xuống đĩa hoặc sửa môi trường cha.

    Thứ tự "đọc env TRƯỚC khi hỏi công cụ" là chốt của bài học 15-08-2026: gặp
    `Not logged in` mà chưa biết công cụ xác thực bằng ĐƯỜNG NÀO thì kết luận
    "không dùng được" là đoán, không phải đo.
    """
    con = dict(os.environ)                 # thao tác đầu tiên: đọc toàn bộ env
    path = con.get("PATH", "")

    # BIẾN GIỮ CHỖ TỆ HƠN BIẾN CHƯA ĐẶT — và ở đây nó đổi hẳn kết luận.
    #
    # Thứ tự "GH_TOKEN trước, GITHUB_PAT sau" là thứ tự ĐÚNG THEO TÀI LIỆU của gh,
    # nhưng SAI trong container này, và đã ĐO 17-08-2026: `GH_TOKEN` `GITHUB_TOKEN`
    # (cùng `AWS_*`, `CLOUDSDK_*`) đều mang CÙNG một chuỗi giữ chỗ 14 ký tự, còn
    # credential GitHub thật nằm ở `GITHUB_PAT` (93 ký tự). Lấy theo thứ tự tài liệu
    # là chọn đúng cái giữ chỗ, rồi báo `nguon_xac_thuc_github: GH_TOKEN` — một dòng
    # đọc như "đã có credential" trong khi công cụ sẽ nhận "sai thông tin đăng nhập".
    # CLAUDE.md ghi sẵn cái bẫy này; nó chỉ lộ ra vì lượt đo đầu tiên in ra dòng ấy.
    #
    # DẤU HIỆU máy đọc được, không cần đoán danh sách tên: một "token GitHub" mà
    # TRÙNG BYTE với một biến chẳng liên quan gì tới GitHub (khoá AWS, token gcloud)
    # thì không phải credential — đó là chuỗi giữ chỗ dùng chung. So bằng `_van_tay`
    # (HMAC khoá phiên) nên KHÔNG bao giờ có giá trị nào rời khỏi tiến trình.
    khong_lien_quan = ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY",
                       "CLOUDSDK_AUTH_ACCESS_TOKEN")
    van_tay_ngoai = {_van_tay(con[t]) for t in khong_lien_quan if con.get(t)}
    giu_cho = []
    nguon_gh = "none"
    for ten in ("GH_TOKEN", "GITHUB_TOKEN", "GITHUB_PAT"):
        v = con.get(ten)
        if not v:
            continue
        if _van_tay(v) in van_tay_ngoai:
            giu_cho.append(ten)          # CHỈ tên, không bao giờ giá trị
            continue
        nguon_gh = ten if ten == "GH_TOKEN" else f"{ten}->GH_TOKEN"
        con["GH_TOKEN"] = v              # ghi đè cả khi GH_TOKEN cũ là giữ chỗ
        break
    if nguon_gh == "none":
        con.pop("GH_TOKEN", None)        # thà KHÔNG có còn hơn có bản giữ chỗ:
        con.pop("GITHUB_TOKEN", None)    # "chưa đăng nhập" đọc đúng, "sai thông
        # tin đăng nhập" đẩy người đọc đi sai hướng.
    con["TL_LAUNCHER_ENV_DA_DOC"] = "1"
    ten_bien = (
        "CODEX_HOME", "CODEX_AUTH_JSON", "OPENAI_API_KEY",
        "ANTHROPIC_API_KEY", "GH_TOKEN", "GITHUB_TOKEN", "GITHUB_PAT",
        "CLAUDE_CODE_REMOTE", "CLAUDE_PROJECT_DIR", "TL_WORKSPACE",
    )
    cong_khai = {
        "da_doc_truoc_cong_cu": True,
        "path_co": bool(path),
        "so_muc_path": len([x for x in path.split(os.pathsep) if x]),
        # CHỈ bool — không bao giờ giá trị. Biến giữ chỗ và biến thật nhìn giống
        # nhau ở đây, đó là chủ ý: `moi-truong` mới là chỗ gom theo vân tay.
        "bien_co": {ten: bool(os.environ.get(ten)) for ten in ten_bien},
        "nguon_xac_thuc_github": nguon_gh,
        # Tên các biến bị loại vì trùng byte với credential không liên quan. Rỗng
        # là "không phát hiện", KHÔNG phải "đã kiểm và sạch" — phép đo này chỉ
        # thấy được chuỗi giữ chỗ nào DÙNG CHUNG với biến khác.
        "bien_giu_cho": giu_cho,
    }
    return con, cong_khai


def _cac_duong_dan(c: dict, moi_truong: dict[str, str]) -> list[tuple[str, str]]:
    """Mọi executable khớp trong PATH chụp sẵn, rồi các vị trí nền chuẩn.

    Trả CẶP `(ten_ung_vien, duong_dan)`, không trả riêng đường dẫn: `doctor` báo
    `goi_bang` = TÊN gọi được (`python` khi máy không có `python3`) và `duong_dan`
    = binary cụ thể. Hai trường trả lời hai câu khác nhau và `t55` ghim trường
    đầu, nên gộp chúng lại là lặng lẽ đổi hợp đồng của một lệnh đã có người gọi.

    `shutil.which('rg')` chỉ trả mục ĐẦU TIÊN. Trên Windows 15-08-2026 mục đó là
    rg của Codex Desktop trong WindowsApps và CreateProcess trả Access denied;
    dừng ở đó che mất bản tốt phía sau. Hàm này giữ thứ tự nhưng không dừng sớm.
    """
    ra: list[tuple[str, str]] = []

    def them(ten: str, duong) -> None:
        if not duong:
            return
        s = str(duong)
        khoa = os.path.normcase(os.path.abspath(s))
        if khoa not in {os.path.normcase(os.path.abspath(x)) for _, x in ra}:
            ra.append((ten, s))

    path = moi_truong.get("PATH", "")
    for ten in c["ung_vien"]:
        for muc in path.split(os.pathsep):
            if not muc:
                continue
            try:   # wp802: không `which` — trên Windows nó chèn cwd vào MỌI `muc` (Codex lượt 3 F6)
                them(ten, _ten_tran_giai_ra(ten, dict(moi_truong, PATH=muc), kieu_bash=False))
            except OSError:
                continue

    if platform.system() == "Windows":
        pf = moi_truong.get("ProgramFiles", r"C:\Program Files")
        local = moi_truong.get("LOCALAPPDATA", "")
        ten0 = c["ung_vien"][0]
        if c["ten"] == "bash":
            them(ten0, Path(pf) / "Git" / "bin" / "bash.exe")
            them(ten0, Path(pf) / "Git" / "usr" / "bin" / "bash.exe")
        elif c["ten"] == "rg" and local:
            them(ten0, Path(local) / "Microsoft" / "WinGet" / "Links" / "rg.exe")
        elif c["ten"] == "gh":
            them(ten0, Path(pf) / "GitHub CLI" / "gh.exe")
        elif c["ten"] == "agy" and local:
            them(ten0, Path(local) / "agy" / "bin" / "agy.exe")
    return [(t, x) for t, x in ra if Path(x).is_file()]


def _ten_tran_giai_ra(ten: str, moi_truong: dict[str, str], kieu_bash: bool = True) -> str | None:
    """Bản bash gọi khi gõ TÊN TRẦN: PATH theo thứ tự, mục RỖNG = cwd (wp802, Codex lượt 1 F1).
    `kieu_bash=False`: thứ tự PATHEXT của `which` (`x.CMD` hơn shim `x`), cho tiến trình native (F6)."""
    duoi = [""]
    if platform.system() == "Windows":   # PATHEXT rỗng ⇒ mặc định, như `which` CPython 3.13 (F6 lượt 4)
        ext = [e.rstrip(".") for e in (moi_truong.get("PATHEXT") or ".COM;.EXE;.BAT;.CMD;.VBS;.JS;.WS;.MSC")
               .split(";") if e]
        duoi = (duoi + ext if kieu_bash else   # native: tên trần CHỈ khi đã mang đuôi PATHEXT, rồi vẫn nối đuôi
                ([""] if any(ten.upper().endswith(e.upper()) for e in ext) else []) + ext)
    for muc in moi_truong.get("PATH", "").split(os.pathsep):
        for d in duoi:
            p = os.path.join(muc or ".", ten + d)
            if os.path.isfile(p) and os.access(p, os.X_OK):
                return os.path.abspath(p)
    return None


def _chay_probe_nhu_shell(lenh: list[str], **kw):
    """`subprocess.run(lenh, **kw)` nhưng CHỌN TỆP theo `execvpe` glibc, kể cả fallback ENOEXEC → `/bin/sh`.

    wp1077 (review độc lập #823 F1): tệp KHÔNG shebang làm kernel trả ENOEXEC; glibc chạy lại bằng `/bin/sh`,
    còn `subprocess` ném OSError (tên có `/`) hoặc THỬ TIẾP bản sau trên PATH — `doctor` gắn BI_CHE oan hoặc đo
    NHẦM công cụ. Hợp đồng là glibc (spec M1); bash chạy lại bằng chính bash nên có thể khác với wrapper bash.
    Tên trần (Codex lượt 2–6): ứng viên là chuỗi glibc `<phần tử>/<tên>` (giữ `/` cuối, tương đối, `..`,
    symlink; phần tử rỗng ⇒ `<tên>`; phần tử quá dài ⇒ như phần tử rỗng, trừ phần tử cuối thì bỏ), theo thứ tự; execve qua `./<tên>` khi chuỗi
    không có `/`. Chỉ EACCES/ENOENT/ESTALE/ENOTDIR/ENODEV/ETIMEDOUT sang ứng viên sau; ENOEXEC ⇒ `/bin/sh`
    chạy CHÍNH chuỗi ấy; lỗi khác (ETXTBSY, ELOOP…) ném ngay; hết ⇒ EACCES nếu từng gặp, không thì lỗi cuối.
    MIỄN TRỪ W-1077-1 (chủ kho, lease g5–g6): shebang qua ứng viên cwd (phần tử rỗng hoặc quá dài) thấy `$0`=`./<tên>`.
    Windows giữ nguyên. PHẠM VI (chủ kho thu hẹp
    31-10-2026): probe CLI của `CONG_CU`/`KHA_NANG`; CHƯA phủ `_git`, `_do_codex_song` — nợ #1083.
    """
    import errno
    if os.name == "nt":
        return subprocess.run(lenh, **kw)
    ten = lenh[0]
    if os.sep in ten:
        ung_vien = [ten]
    else:
        duong = (kw["env"] if kw.get("env") is not None else os.environ).get("PATH", os.defpath)
        tran = min(len(os.fsencode(duong)), 4095) + 1
        phan = duong.split(os.pathsep)   # glibc: phần tử quá dài ⇒ con trỏ dừng ở `:` ⇒ thành phần tử RỖNG (cwd); cuối thì bỏ
        phan = [d if len(os.fsencode(d)) < tran else "" for d in phan[:-1]] + [d for d in phan[-1:] if len(os.fsencode(d)) < tran]
        ung_vien = [f"{d}/{ten}" if d else ten for d in phan]
    tiep = {errno.EACCES, errno.ENOENT, errno.ESTALE, errno.ENOTDIR, errno.ENODEV, errno.ETIMEDOUT}
    eacces = loi = None
    for tep in ung_vien:
        try:
            return subprocess.run(lenh, executable=tep if os.sep in tep else os.curdir + os.sep + tep, **kw)
        except OSError as e:
            if e.errno == errno.ENOEXEC and os.path.isfile("/bin/sh"):
                return subprocess.run(["/bin/sh", tep, *lenh[1:]], **kw)
            if os.sep in ten or e.errno not in tiep:
                raise
            loi, eacces = e, (e if e.errno == errno.EACCES else eacces)
    raise eacces or loi or FileNotFoundError(errno.ENOENT, "khong tim thay", ten)

def _chay_probe_llm(lenh: list[str], *, env=None, timeout: float = 30.0) -> subprocess.CompletedProcess:
    """Y hệt `_chay_van_ban_an_toan` (utf-8/replace, stdin=DEVNULL) nhưng qua `_chay_probe_nhu_shell`.

    wp1077: `_chay_van_ban_an_toan` còn phục vụ đường ngoài `doctor`, nên không đổi nó; chỉ probe
    `llm` của `doctor` đi đường này."""
    return _chay_probe_nhu_shell(lenh, capture_output=True, text=True, encoding="utf-8",
                                 errors="replace", env=env, stdin=subprocess.DEVNULL, timeout=timeout)


def _phien_ban(duong_dan: str, *, env=None,
               timeout=PROBE_TIMEOUT_GIAY) -> tuple[bool, str, bool]:
    """Chạy thử `--version`. Trả (chay_duoc, dong_dau, qua_han).

    `shutil.which()` KHÔNG phải bằng chứng công cụ dùng được — audit codex dựng hai
    tệp RỖNG tên git.exe/python.exe rồi doctor báo xanh; và ngay trên máy đó `rg.exe`
    có trong PATH nhưng chạy ra "Access is denied". Có mặt ≠ chạy được.

    `stdin=DEVNULL`: một công cụ chờ stdin sẽ TREO tới hết deadline thay vì trả
    lời. Cùng họ với bẫy `$Args` (r244) — tiến trình đọc stdin, EOF, rc=0, đầu ra
    rỗng: cổng xanh mà chẳng đo gì.

    `qua_han` là TÍN HIỆU KIỂU riêng, không phải chuỗi để phía gọi dò: TimeoutExpired
    nghĩa là "KHÔNG ĐO ĐƯỢC trong hạn" — khác hẳn "đo được là hỏng" (rc != 0, OSError,
    không in gì). Đây là NGUỒN CHỚP của `t53` (ops/NO_KY_THUAT.md, "doctor chớp"):
    một lượt `--version` hết hạn dưới churn tiến trình từng bị đếm là THIẾU công cụ
    rồi hai phút sau lại đủ — cùng lệnh, cùng máy. Phân loại bằng cách dò chữ
    "timeout" trong mô tả là ĐOÁN, không phải ĐO (bài học phân loại HTTP bằng văn
    bản tự do); nên cờ này phải là phần tử trả về riêng.
    """
    try:
        p = _chay_probe_nhu_shell([duong_dan, "--version"], capture_output=True, text=True,
                           stdin=subprocess.DEVNULL, env=env, timeout=max(0.1, timeout),
                           encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return (False, f"timeout sau {timeout:.1f}s", True)
    except (OSError, subprocess.SubprocessError) as e:
        return (False, str(e)[:120], False)
    ra = (p.stdout or "") + (p.stderr or "")   # nhiều CLI in phiên bản ra stderr
    dong = [d.strip() for d in ra.splitlines() if d.strip()]
    if p.returncode != 0 or not dong:
        return (False, dong[0][:80] if dong else f"rc={p.returncode}, khong in gi", False)
    return (True, dong[0][:80], False)


def _xac_thuc(duong_dan: str, doi_so: list[str], *, env=None,
              timeout=PROBE_TIMEOUT_GIAY) -> tuple[bool, str, bool]:
    """Bọc `_xac_thuc_kem_dau_ra`, bỏ phần tử đầu ra — hợp đồng ba phần tử cho caller
    ngoài. `doctor` KHÔNG gọi hàm này nữa mà gọi thẳng hàm dưới (nó cần đầu ra để
    ghi vào `_XAC_THUC_DA_DO`), nên test muốn giả probe auth của `doctor` phải giả
    `_xac_thuc_kem_dau_ra` (bộ bốn). Ai cần ĐẦU RA của chính probe ấy (đếm dòng,
    chẩn đoán) thì gọi hàm dưới, ĐỪNG chạy lại lệnh."""
    ok, mo_ta, qua_han, _ = _xac_thuc_kem_dau_ra(duong_dan, doi_so, env=env, timeout=timeout)
    return (ok, mo_ta, qua_han)


def _xac_thuc_kem_dau_ra(duong_dan: str, doi_so: list[str], *, env=None,
                         timeout=PROBE_TIMEOUT_GIAY) -> tuple[bool, str, bool, str]:
    """Probe auth không tương tác; không bao giờ trả stdout/stderr có credential.

    Phần tử thứ tư là stdout+stderr GỘP của chính lần chạy này — để caller dùng
    lại thay vì gọi lệnh lần hai. Cross-review PR "#426" (codex, P2 trên
    `15f2dbf`): `_do_antigravity` từng gọi `agy models` thêm một lần chỉ để đếm
    dòng; lần hai ấy đi mạng, quá hạn/OSError sẽ ném thẳng lên `lenh_doctor` và
    lật kết luận thành KHONG_DO_DUOC dù đã có bằng chứng dương trong tay.

    `rc=0` MỘT MÌNH không phải bằng chứng — đúng doctrine "đòi BẰNG CHỨNG DƯƠNG,
    đừng tin rc". Một CLI thiếu subcommand có thể thoát 0 và không in gì; đọc thế
    là "đã xác thực" thì cổng tự bịa ra một kết luận.

    GIỚI HẠN CÓ THẬT, khai thẳng: hàm này chỉ phân biệt được "chạy và có nói gì
    đó" với "không". Nó KHÔNG biết nội dung ấy đúng hay sai, nên một lệnh trả
    rc=0 kèm câu khẳng định SAI (vd `codex login status` — xem chú thích ở
    `CONG_CU`) vẫn qua. Vì thế chỉ gắn `xac_thuc` cho công cụ có đầu ra KIỂM
    CHỨNG ĐƯỢC, đừng gắn đại trà.

    Phần tử thứ ba `qua_han` cùng hợp đồng với `_phien_ban`: quá hạn là "KHÔNG ĐO
    ĐƯỢC trong hạn", không phải "đo được là sai" — probe auth cũng gọi CLI chậm
    (node) nên cũng là một đường chớp của `t53` y như probe `--version`.
    Thông điệp quá hạn cố ý KHÁC chữ với `_phien_ban` để mỗi mỏ neo đột biến
    khớp đúng một chỗ (chốt `moi mau dot bien phai khop DUNG MOT cho`).
    """
    try:
        p = _chay_probe_nhu_shell([duong_dan, *doi_so], capture_output=True, text=True,
                           stdin=subprocess.DEVNULL, env=env, timeout=max(0.1, timeout),
                           encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return (False, f"probe xac thuc timeout sau {timeout:.1f}s", True, "")
    except (OSError, subprocess.SubprocessError) as e:
        return (False, type(e).__name__, False, "")
    dau_ra = (p.stdout or "") + (p.stderr or "")
    co_loi_ra = bool(dau_ra.strip())
    if p.returncode != 0:
        return (False, f"rc={p.returncode}", False, dau_ra)
    if not co_loi_ra:
        return (False, "rc=0 nhung khong co bang chung xac thuc", False, dau_ra)
    return (True, "ok", False, dau_ra)


def _in_an_toan(chuoi: str) -> bool:
    """In một dòng; ống bị đóng thì thôi, KHÔNG đổi kết luận đã tính xong.

    Audit vòng 3: `main` bắt BrokenPipeError rồi trả 141, nên `doctor | head`
    trên môi trường LÀNH cũng ra 141 (20/20 lượt) — phía gọi kiểm `rc != 0` vẫn
    báo "THIEU CONG CU" oan, đúng triệu chứng mà bản vá trước định dẹp; còn lúc
    THIẾU công cụ thì 141 lại nuốt mất mã 12. Mã thoát phải là kết luận, không
    phải chuyện người đọc có chịu đọc hết hay không.
    """
    try:
        print(chuoi)
        return True
    except BrokenPipeError:
        return False


# ------------------------------------------------- BIẾN MÔI TRƯỜNG & KHẢ DỤNG
#
# VÌ SAO CÓ CẢ MẢNG NÀY — sự cố 15-08-2026, mất gần trọn một ngày làm việc.
#
# Phiên điều phối chạy `codex login status`, nhận `Not logged in`, rồi KẾT LUẬN
# "container không gọi được codex" và báo với chủ kho rằng cross-review phải chờ
# một máy khác. Sai. `codex` xác thực qua biến môi trường `CODEX_AUTH_JSON`
# (base64 của chính `auth.json`); giải mã ra `~/.codex/auth.json` là chạy được
# NGAY, và lượt cross-review thứ 11 đã chạy trọn trong chính container đó.
#
# BA lỗi chồng lên nhau, mỗi lỗi một bài học, và cả ba đều đã có tiền lệ trong kho:
#
#   1. Dừng ở MỘT lệnh. `codex login status` nói đúng sự thật của nó — không có
#      `auth.json` trên đĩa — nhưng câu hỏi đúng là "nó xác thực bằng ĐƯỜNG NÀO",
#      không phải "nó đã đăng nhập chưa". `.claude/skills/work-packet/SKILL.md`
#      viết sẵn: "Vắng mặt là một QUAN SÁT; 'môi trường không có' là một KẾT LUẬN."
#
#   2. Tìm biến bằng DANH SÁCH TÊN ĐOÁN TRƯỚC (`OPENAI_API_KEY`, `CODEX_API_KEY`…)
#      nên trượt đúng cái tên thật. Y hệt lỗi bộ quét secrets lọc theo PHẦN MỞ RỘNG
#      rồi mù với `.env` (CLAUDE.md đã ghi). Lọc theo danh sách đoán trước thì mù
#      đúng chỗ thứ cần tìm đang nằm. Ở đây: quét TOÀN BỘ `os.environ` theo MẪU.
#
#   3. Đưa base64 THÔ vào `auth.json`, nhận `expected value at line 1 column 1`,
#      rồi đọc thành "biến này không dùng được" thay vì "mình đưa sai định dạng".
#      `chuan_bi_xac_thuc()` thử CẢ HAI định dạng và khi hỏng thì nói rõ hỏng ở đâu.
#
# LUẬT ĐỌC BIẾN TRƯỚC KHI DÙNG CÔNG CỤ: mọi kết luận "công cụ X không dùng được"
# phải đi sau một lượt quét biến môi trường. `doctor` cưỡng chế bằng cách LUÔN in
# phần biến, kể cả khi mọi công cụ đều xanh.
#
# TUYỆT ĐỐI KHÔNG IN GIÁ TRỊ. Chỉ tên · độ dài · vân tay 8 ký tự. Vân tay có mục
# đích riêng, xem `_nhom_van_tay`.

_RE_BIEN_NHAY_CAM = re.compile(
    r"TOKEN|SECRET|PASSWORD|PASSWD|CREDENTIAL|COOKIE|AUTH|APIKEY|API_KEY"
    r"|ACCESS_KEY|_KEY$|^KEY_|PAT$|_PAT|SESSION",
    re.IGNORECASE,
)

# Biến LIÊN QUAN tới ba khả năng dưới, kể cả khi tên không khớp mẫu bí mật.
_RE_BIEN_LIEN_QUAN = re.compile(
    r"CODEX|CLAUDE|ANTHROPIC|OPENAI|^GH_|GITHUB|GIT_CONFIG", re.IGNORECASE)


# Dưới ngưỡng này, hai biến trùng giá trị không nói lên điều gì — `"1"`, `"true"`,
# `"0"` trùng nhau khắp nơi. Không có credential thật nào ngắn tới mức này.
NGUONG_DO_DAI_BI_MAT = 8


# Khoá NGẪU NHIÊN mỗi tiến trình, KHÔNG BAO GIỜ xuất ra. Xem `_van_tay`.
_KHOA_PHIEN = secrets.token_bytes(32)


def _van_tay(v: str) -> str:
    """Nhãn so sánh NỘI BỘ. TUYỆT ĐỐI KHÔNG ĐƯỢC XUẤT RA NGOÀI.

    Bản trước trả 8 hex đầu của **sha256 trần** VÀ xuất nó ra `moi-truong` /
    `doctor --json` cho mọi biến khớp mẫu, kèm ĐỘ DÀI CHÍNH XÁC. Cross-review
    `deterministic-secret-fingerprint-is-dictionary-oracle` (mức HIGH) chỉ ra đó là
    **oracle từ điển**: với biến có tập ứng viên nhỏ — cờ, token cấu hình, mật khẩu
    yếu — người đọc transcript chỉ cần băm ngoại tuyến từng ứng viên rồi so 32 bit là
    ra giá trị. Digest ổn định còn cho phép NỐI một biến qua nhiều transcript.

    Đau nhất là chỗ này: ngưỡng `NGUONG_DO_DAI_BI_MAT` tôi thêm CHỈ nằm trong
    `_nhom_van_tay`, tức phép GOM — trong khi `van_tay` được XUẤT ở
    `quet_bien_moi_truong`, một chỗ khác hẳn. Đặt chốt đúng chỗ mình đang nghĩ tới,
    rồi xuất dữ liệu ở chỗ mình quên. Và mỉa mai đúng chỗ đáng nhớ: bản vá này sinh
    ra để chống kết luận sai VỀ biến môi trường, rồi tự mở một đường suy ngược GIÁ TRỊ
    biến môi trường.

    Nay dùng HMAC với khoá ngẫu nhiên sống trong đúng một tiến trình. Hệ quả: so sánh
    trong CÙNG một lượt vẫn đúng (thứ duy nhất phép gom cần), còn băm ngoại tuyến và
    nối chéo transcript đều chết vì kẻ đọc không có khoá. Đầu ra người dùng thấy là
    nhãn thứ tự (`nhom-1`), không phải digest.
    """
    return hmac.new(_KHOA_PHIEN, v.encode("utf-8", "replace"),
                    hashlib.sha256).hexdigest()[:8]


def _nhom_van_tay(ten_bien: list[str]) -> dict:
    """Nhóm các biến theo vân tay giá trị. Trả {van_tay: [tên, …]}.

    ĐÂY LÀ PHÉP KIỂM ĐÁNG GIÁ NHẤT TRONG TỆP NÀY, và nó ra đời từ một phép đo.

    Container 15-08-2026 có `GH_TOKEN`, `GITHUB_TOKEN`, `AWS_ACCESS_KEY_ID`,
    `AWS_SECRET_ACCESS_KEY`, `CLOUDSDK_AUTH_ACCESS_TOKEN` — NĂM biến, CÙNG một
    giá trị 14 ký tự, cùng vân tay `f07d7417`. Một chuỗi giữ chỗ. Còn credential
    THẬT của GitHub nằm ở `GITHUB_PAT` (93 ký tự, tiền tố `github_pat_`).

    Hệ quả nếu không có phép kiểm này: `gh auth status` đọc `GH_TOKEN` giữ chỗ rồi
    hỏng, và người đọc kết luận "GitHub không dùng được" — trong khi đường thật vẫn
    mở. ĐÃ ĐẶT ≠ DÙNG ĐƯỢC, và một biến giữ chỗ còn tệ hơn biến chưa đặt: biến chưa
    đặt thì công cụ nói "chưa đăng nhập", biến giữ chỗ thì công cụ nói "sai thông tin
    đăng nhập" — thông điệp đẩy người đọc đi sai hướng.

    Ba biến trở lên trùng vân tay thì gần như chắc chắn là giữ chỗ: hai dịch vụ khác
    nhau không tình cờ cấp cùng một chuỗi.

    HAI ĐIỀU KIỆN LỌC, và chúng có được là nhờ ĐO chứ không nhờ nghĩ ra. Bản đầu chỉ
    nhóm theo vân tay và lập tức báo oan hai nhóm lớn: tám biến cùng vân tay
    `6b86b273` (là sha256 của `"1"`) và chín biến `b5bea41b` (sha256 của `"true"`).
    Đó là CỜ BẬT/TẮT, không phải credential. Giá trị ngắn thì đụng nhau là chuyện
    thường, nên:

      · giá trị phải dài `>= NGUONG_DO_DAI_BI_MAT` — dưới ngưỡng đó, trùng nhau
        không nói lên điều gì;
      · tên phải khớp mẫu bí mật — phép kiểm này chỉ trả lời đúng MỘT câu hỏi
        ("biến credential này có phải chuỗi giữ chỗ không"), nên đừng để nó phán
        về những biến không phải credential.
    """
    nhom: dict = {}
    for t in ten_bien:
        v = os.environ.get(t)
        if v and len(v) >= NGUONG_DO_DAI_BI_MAT and _RE_BIEN_NHAY_CAM.search(t):
            nhom.setdefault(_van_tay(v), []).append(t)
    return nhom


def quet_bien_moi_truong() -> dict:
    """Quét TOÀN BỘ `os.environ` theo MẪU. Không bao giờ trả về giá trị."""
    ten = sorted(k for k in os.environ
                 if _RE_BIEN_NHAY_CAM.search(k) or _RE_BIEN_LIEN_QUAN.search(k))
    nhom = _nhom_van_tay(ten)
    giu_cho = {t for ds in nhom.values() if len(ds) >= 3 for t in ds}
    # Nhãn nhóm THỨ TỰ, không phải digest. Chỉ những nhóm >= 3 mới được đặt tên, vì
    # đó là thứ duy nhất phép kiểm này cần nói ra ("mấy biến này CÙNG một giá trị").
    trung = sorted((k for k, v in nhom.items() if len(v) >= 3), key=lambda k: sorted(nhom[k]))
    nhan = {k: f"nhom-{i}" for i, k in enumerate(trung, 1)}
    thuoc_nhom = {t: nhan[k] for k, ds in nhom.items() if k in nhan for t in ds}

    def _do_dai(v: str) -> str:
        # Độ dài CHÍNH XÁC của một giá trị NGẮN thu hẹp không gian tìm kiếm thêm một
        # bậc nữa, cộng với nhãn nhóm là đủ để đoán. Giá trị dài thì độ dài chính xác
        # vô hại và có ích khi chẩn đoán, nên chỉ gộp ở đầu ngắn.
        n = len(v)
        return str(n) if n >= NGUONG_DO_DAI_BI_MAT else f"<{NGUONG_DO_DAI_BI_MAT}"

    return {
        "so_bien": len(ten),
        "bien": [{"ten": t, "do_dai": _do_dai(os.environ.get(t, "")),
                  "nhom": thuoc_nhom.get(t, ""),
                  "nghi_giu_cho": t in giu_cho}
                 for t in ten],
        # Khoá là NHÃN, không phải băm — không có gì băm ngoại tuyến được nữa.
        "nhom_trung_gia_tri": {nhan[k]: sorted(v) for k, v in nhom.items() if k in nhan},
    }


def _chuan_bi_va_bo_snapshot() -> None:
    """Materialize in this process, then remove the snapshot before any child."""
    if not os.environ.get("CODEX_AUTH_JSON"):
        os.environ.pop("CODEX_AUTH_JSON", None)
        return
    try:
        ket = chuan_bi_xac_thuc(that_su=True)
        if not ket or not all(x.get("ok") for x in ket):
            raise Chan(MA_CHUA_XAC_THUC, "Không chuẩn bị được Codex credential; chưa chạy child"
                       + "".join(f" — {x.get('cach')}" for x in (ket or ()) if not x.get("ok")))
    finally:
        os.environ.pop("CODEX_AUTH_JSON", None)


def _codex_home_hieu_luc() -> Path:
    """Resolve only; standalone doctor must not depend on another dev module."""
    raw = os.environ.get("CODEX_HOME", "")
    home = Path(raw).expanduser() if raw else Path.home() / ".codex"
    if not home.is_absolute() or ".." in home.parts:
        raise OSError("CODEX_HOME must be an absolute path without parent traversal")
    return home


def _cho_snapshot_hoac_chan() -> bool:
    """wp484 g7 (P2 #509 thread XML) — `CODEX_HOME` sai từng rơi ra traceback rc=1 ở
    `credential-status` và `run … codex`, nên người gọi không phân biệt được "cấu hình
    credential hỏng" với "launcher sập". Nay là một `Chan` có mã: KHÔNG ĐO ĐƯỢC ≠ sập."""
    try:
        home = _codex_home_hieu_luc()
    except OSError as e:
        raise Chan(MA_CHUA_XAC_THUC, f"CODEX_HOME không hợp lệ: {e}") from None
    return _dang_cho_snapshot(home)


# r1509 (đo 24-11-2026 trên máy chủ kho): Codex Windows tự đặt DACL bảo vệ trên `~/.codex`
# `(A;OICI;0x1200a9;;;<CodexSandboxUsers>)` — nhóm cục bộ "(managed)" chứa CodexSandboxOffline/Online,
# để lệnh trong sandbox đọc config. Chốt cũ đỏ ở THƯ MỤC ⇒ launcher "chờ snapshot" mãi. Cho phép HẸP:
# chỉ trên THƯ MỤC, chỉ ACE allow, quyền ⊆ đọc/duyệt, SID là alias cục bộ TÊN đúng `CodexSandboxUsers`
# cùng miền máy với người dùng. TỆP (auth.json) KHÔNG được nới: ACE ấy trên tệp nghĩa là lệnh sandbox
# đọc được token — phải sửa ACL tệp (`launcher.py doctor` in lệnh icacls), đừng nới chốt.
_SANDBOX_CODEX_NHOM = "codexsandboxusers"
_SANDBOX_CODEX_QUYEN_DOC = 0x1200A9   # SYNCHRONIZE|READ_CONTROL|FILE_READ_ATTRIBUTES|EXECUTE|READ_EA|READ_DATA
_SDDL_QUYEN_CHU = {"FR": 0x120089, "FX": 0x1200A0, "GR": 0x120089, "GX": 0x1200A0}


def _quyen_sddl(rights: str):
    """Mặt nạ quyền từ trường rights của SDDL; None khi không hiểu (fail-closed)."""
    if re.fullmatch(r"0[xX][0-9a-fA-F]+", rights):
        return int(rights, 16)
    if not rights or len(rights) % 2:
        return None
    mask = 0
    for i in range(0, len(rights), 2):
        bit = _SDDL_QUYEN_CHU.get(rights[i:i + 2])
        if bit is None:
            return None
        mask |= bit
    return mask


def _ace_sandbox_codex_duoc_phep(directory: bool, loai: str, rights: str, sid: str,
                                 ten: str, kieu: int, user_sid: str) -> bool:
    """r1509: ACE của nhóm sandbox Codex chỉ được tha trên thư mục, chỉ đọc, đúng danh tính."""
    if not directory or loai != "A":
        return False
    mask = _quyen_sddl(rights)
    if mask is None or mask & ~_SANDBOX_CODEX_QUYEN_DOC:
        return False
    if (ten or "").casefold() != _SANDBOX_CODEX_NHOM or kieu != 4:   # SidTypeAlias
        return False
    may = user_sid.rsplit("-", 1)[0]
    return (sid.startswith("S-1-5-21-") and sid.rsplit("-", 1)[0] == may
            and sid != user_sid)


# r1511 (đo 26-11-2026, issue #1511 K2a): `codex login` tạo auth.json MỚI (File ID mới), DACL chỉ còn
# ACE THỪA KẾ từ `~/.codex`, gồm `(A;ID;0x1200a9;;;<CodexSandboxUsers>)` ⇒ chốt tệp đỏ đúng, nhưng
# thông báo cũ chung chung. Chỉ NHẬN DIỆN để chỉ dẫn — KHÔNG tha: ca này vẫn ném OSError.
def _ace_sandbox_codex_thua_ke_tren_tep(flags: str, loai: str, rights: str, sid: str,
                                        ten: str, kieu: int, user_sid: str) -> bool:
    """r1511: ACE đọc của nhóm sandbox Codex, THỪA KẾ (cờ ID), xuất hiện trên một TỆP."""
    return "ID" in flags and _ace_sandbox_codex_duoc_phep(True, loai, rights, sid, ten, kieu, user_sid)


def _lenh_sua_acl_tep(user_sid: str) -> str:
    """r1511: lệnh gỡ thừa kế VÀ cấp lại tường minh (chỉ `/inheritance:r` trên tệp toàn ACE thừa kế
    để lại DACL RỖNG). Cấp theo SID nên chạy được cả cmd lẫn PowerShell."""
    return (f'icacls <file> /inheritance:r /grant:r "*{user_sid}:F" "*S-1-5-18:F" "*S-1-5-32-544:F"')


def _ly_do_kho_codex(e: BaseException) -> str:
    """r1511: lý do an toàn để in — chỉ thông điệp do _KhoCodex tự soạn (bắt đầu 'credential'), không bao giờ byte credential."""
    t = str(e)
    return t if t.startswith("credential ") and chr(10) not in t else type(e).__name__


class _KhoCodex:
    """Pinned directory storage. No symlink traversal, broad ACL, or repo writes.

    POSIX uses directory-relative descriptors. Windows pins every ancestor without
    FILE_SHARE_DELETE, opens reparse points themselves, and checks DACLs on handles.
    Native calls are local only; no shell, chmod-as-ACL, or credential subprocess.
    """
    MAX_BYTES = 8 * 1024 * 1024

    def __init__(self, home: Path, create=False, artifact=False):
        self.home = home
        self.stack = contextlib.ExitStack()
        self.fd = None
        self.windows = os.name == "nt"
        try:
            if not home.is_absolute() or ".." in home.parts or home == Path(home.anchor):
                raise OSError("invalid Codex home")
            if self.windows:
                if home.anchor.startswith("\\\\") or any(
                        p.rstrip(" .") != p or ":" in p for p in home.parts[1:]):
                    raise OSError("unsupported Windows Codex home")
                self._win_init()
                current = Path(home.anchor)
                for part in (None, *home.parts[1:]):
                    if part is not None:
                        current /= part
                        if create and not current.exists():
                            with self._win_security(directory=True) as sa:
                                if not self.k.CreateDirectoryW(str(current), self.c.byref(sa)):
                                    raise OSError("cannot create private Codex directory")
                    h = self._win_open(current, directory=True, security=current == home)
                    self.stack.callback(self.k.CloseHandle, h)
                    if (current / ".git").exists() or (current / ".git").is_symlink():
                        raise OSError("Codex home is inside a repository")
                self._win_private(h, directory=True)
            else:
                if not hasattr(os, "O_NOFOLLOW") or os.open not in os.supports_dir_fd:
                    raise OSError("secure directory-relative storage unavailable")
                current = os.open(home.anchor, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
                self.stack.callback(os.close, current)
                for part in (None, *home.parts[1:]):
                    if part is not None:
                        if create:
                            try:
                                os.mkdir(part, mode=0o700, dir_fd=current)
                            except FileExistsError:
                                pass
                        current = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                                          dir_fd=current)
                        self.stack.callback(os.close, current)
                    try:
                        os.stat(".git", dir_fd=current, follow_symlinks=False)
                    except FileNotFoundError:
                        pass
                    else:
                        raise OSError("Codex home is inside a repository")
                info = os.fstat(current)
                private = info.st_uid == os.getuid() and not info.st_mode & 0o022
                sticky_export = (artifact and info.st_uid in (0, os.getuid())
                                 and bool(info.st_mode & stat.S_ISVTX))
                if not private and not sticky_export:
                    raise OSError("Codex directory has unsafe ownership or permissions")
                self.fd = current
        except BaseException:
            self.stack.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.stack.close()

    def _name(self, name):
        if not name or Path(name).name != name or name in (".", "..") or ":" in name:
            raise OSError("invalid credential filename")

    def read(self, name="auth.json"):
        self._name(name)
        try:
            if self.windows:
                import msvcrt
                h = self._win_open(self.home / name)
                try:
                    self._win_private(h)
                    fd = msvcrt.open_osfhandle(h, os.O_RDONLY | os.O_BINARY)
                except BaseException:
                    self.k.CloseHandle(h)
                    raise
            else:
                fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=self.fd)
                info = os.fstat(fd)
                if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                        or info.st_uid != os.getuid() or info.st_mode & 0o077):
                    os.close(fd)
                    raise OSError("credential file has unsafe ownership or permissions")
        except FileNotFoundError:
            return None
        with os.fdopen(fd, "rb") as f:
            data = f.read(self.MAX_BYTES + 1)
        if len(data) > self.MAX_BYTES:
            raise OSError("credential file exceeds size limit")
        return data

    def write(self, name, data, expected):
        self._name(name)
        if len(data) > self.MAX_BYTES:
            raise OSError("credential exceeds size limit")
        if self.read(name) != expected:
            raise OSError("credential changed during preparation")
        temp = "." + name + ".tmp-" + secrets.token_hex(16)
        try:
            if self.windows:
                import msvcrt
                with self._win_security() as sa:
                    h = self._win_open(self.home / temp, create=True, sa=sa)
                try:
                    self._win_private(h)
                    fd = msvcrt.open_osfhandle(h, os.O_WRONLY | os.O_BINARY)
                except BaseException:
                    self.k.CloseHandle(h)
                    raise
            else:
                fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                             0o600, dir_fd=self.fd)
            with os.fdopen(fd, "wb") as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            if self.read(name) != expected:
                raise OSError("credential changed before promotion")
            if self.windows:
                os.replace(self.home / temp, self.home / name)
            else:
                os.replace(temp, name, src_dir_fd=self.fd, dst_dir_fd=self.fd)
                os.fsync(self.fd)
        finally:
            try:
                if self.windows:
                    (self.home / temp).unlink()
                else:
                    os.unlink(temp, dir_fd=self.fd)
            except FileNotFoundError:
                pass

    def _win_init(self):
        import ctypes as c
        from ctypes import wintypes as w
        self.c, self.w = c, w
        self.k = c.WinDLL("kernel32", use_last_error=True)
        self.a = c.WinDLL("advapi32", use_last_error=True)
        V, D, H, B, S = c.c_void_p, w.DWORD, w.HANDLE, w.BOOL, w.LPCWSTR
        for dll, name, args, result in (
            (self.k, "CreateFileW", [S,D,D,V,D,D,H], H),
            (self.k, "CreateDirectoryW", [S,V], B),
            (self.k, "CloseHandle", [H], B),
            (self.k, "GetCurrentProcess", [], H),
            (self.k, "GetFileInformationByHandle", [H,V], B),
            (self.k, "GetFileType", [H], D),
            (self.k, "LocalFree", [V], V),
            (self.a, "OpenProcessToken", [H,D,c.POINTER(H)], B),
            (self.a, "GetTokenInformation", [H,c.c_int,V,D,c.POINTER(D)], B),
            (self.a, "ConvertSidToStringSidW", [V,c.POINTER(w.LPWSTR)], B),
            (self.a, "ConvertStringSidToSidW", [S,c.POINTER(V)], B),
            (self.a, "GetSecurityInfo", [H,c.c_int,D,V,V,V,V,c.POINTER(V)], D),
            (self.a, "ConvertSecurityDescriptorToStringSecurityDescriptorW",
             [V,D,D,c.POINTER(w.LPWSTR),V], B),
            (self.a, "ConvertStringSecurityDescriptorToSecurityDescriptorW",
             [S,D,c.POINTER(V),V], B),
        ):
            fn = getattr(dll, name)
            fn.argtypes, fn.restype = args, result
        token = H()
        if not self.a.OpenProcessToken(self.k.GetCurrentProcess(), 8, c.byref(token)):
            raise OSError("cannot determine credential owner")
        try:
            length = D()
            self.a.GetTokenInformation(token, 1, None, 0, c.byref(length))
            buf = c.create_string_buffer(length.value)
            if not self.a.GetTokenInformation(token, 1, buf, length, c.byref(length)):
                raise OSError("cannot determine credential owner")
            sid = c.cast(buf, c.POINTER(V))[0]
            text = w.LPWSTR()
            if not self.a.ConvertSidToStringSidW(sid, c.byref(text)):
                raise OSError("cannot determine credential owner")
            try:
                self.sid = text.value
            finally:
                self.k.LocalFree(c.cast(text, V))
        finally:
            self.k.CloseHandle(token)

    def _win_open(self, path, directory=False, create=False, sa=None, security=True):
        c, w = self.c, self.w
        # FILE_LIST_DIRECTORY (bit 1) participates in share-access accounting;
        # an attributes-only handle does NOT prevent rename despite share=3.
        access = (0x81 | (0x20000 if security else 0)) if directory else (0x40020000 if create else 0x80020000)
        h = self.k.CreateFileW(str(path), access, 3 if directory else 1,
                               c.byref(sa) if sa is not None else None,
                               1 if create else 3, 0x02000000 | 0x00200000, None)
        if h == c.c_void_p(-1).value:
            error = c.get_last_error()
            if error in (2, 3) and not create:
                raise FileNotFoundError("credential path does not exist")
            raise OSError(error, "cannot open credential path securely")
        class Info(c.Structure):
            _fields_ = [("attrs", w.DWORD), ("times", w.FILETIME * 3),
                        ("volume", w.DWORD), ("size_hi", w.DWORD),
                        ("size_lo", w.DWORD), ("links", w.DWORD),
                        ("index_hi", w.DWORD), ("index_lo", w.DWORD)]
        info = Info()
        if (not self.k.GetFileInformationByHandle(h, c.byref(info))
                or info.attrs & 0x400 or bool(info.attrs & 0x10) != directory
                or self.k.GetFileType(h) != 1 or (not directory and info.links != 1)):
            self.k.CloseHandle(h)
            raise OSError("credential path is a reparse point or non-regular object")
        return h

    def _win_sid(self, value):
        # SDDL may abbreviate a token SID (e.g. local RID 500 -> LA).
        # Compare identity, never accept an alias for every caller.
        c, w = self.c, self.w
        sid, text = c.c_void_p(), w.LPWSTR()
        if not self.a.ConvertStringSidToSidW(value, c.byref(sid)):
            raise OSError("cannot resolve credential ACL principal")
        try:
            if not self.a.ConvertSidToStringSidW(sid, c.byref(text)):
                raise OSError("cannot normalize credential ACL principal")
            return text.value
        finally:
            if text:
                self.k.LocalFree(c.cast(text, c.c_void_p))
            self.k.LocalFree(sid)

    def _win_private(self, handle, directory=False):
        c, w = self.c, self.w
        sd, text = c.c_void_p(), w.LPWSTR()
        if self.a.GetSecurityInfo(handle, 1, 5, None, None, None, None, c.byref(sd)):
            raise OSError("cannot verify credential ACL")
        try:
            if not self.a.ConvertSecurityDescriptorToStringSecurityDescriptorW(
                    sd, 1, 5, c.byref(text), None):
                raise OSError("cannot inspect credential ACL")
            value = text.value
        finally:
            if text:
                self.k.LocalFree(c.cast(text, c.c_void_p))
            self.k.LocalFree(sd)
        owner = re.search(r"O:(.*?)(?=[GDS]:|$)", value)
        acl = re.search(r"D:(.*?)(?=S:|$)", value)
        allowed = {self.sid, "S-1-5-18", "S-1-5-32-544"}
        if (not owner or not acl or "NO_ACCESS_CONTROL" in acl[1]
                or self._win_sid(owner[1]) not in allowed):
            raise OSError("credential owner or DACL is unsafe")
        for ace in re.findall(r"\(([^()]*)\)", acl[1]):
            fields = ace.split(";")
            if len(fields) != 6:
                raise OSError("unsupported credential ACL")
            if "IO" in fields[1] or fields[0] == "D":
                continue
            # Python's private Windows directories use OWNER RIGHTS (OW).
            # It is safe here only because the actual owner was checked above.
            sid = self._win_sid(fields[5])
            if fields[0] == "A" and sid in allowed | {"S-1-3-4"}:
                continue
            ten, kieu = self._win_ten_sid(sid) if fields[0] == "A" else ("", 0)
            if directory and _ace_sandbox_codex_duoc_phep(True, fields[0], fields[2], sid, ten, kieu, self.sid):
                continue
            if not directory and _ace_sandbox_codex_thua_ke_tren_tep(fields[1], fields[0], fields[2], sid,
                                                                     ten, kieu, self.sid):
                raise OSError("credential ACL inherits CodexSandboxUsers read from the Codex home "
                              f"(Codex rewrote the file); fix: {_lenh_sua_acl_tep(self.sid)}")
            raise OSError("credential ACL grants access to another principal"
                          + (f" ({sid}); fix: {_lenh_sua_acl_tep(self.sid)}" if not directory else f" ({sid})"))

    def _win_ten_sid(self, sid_text):
        """(tên, SID_NAME_USE) của một SID cục bộ; lỗi ⇒ ("", 0) để chốt đỏ."""
        c, w = self.c, self.w
        fn = self.a.LookupAccountSidW
        fn.argtypes = [w.LPCWSTR, c.c_void_p, w.LPWSTR, c.POINTER(w.DWORD), w.LPWSTR,
                       c.POINTER(w.DWORD), c.POINTER(c.c_int)]
        fn.restype = w.BOOL
        sid = c.c_void_p()
        if not self.a.ConvertStringSidToSidW(sid_text, c.byref(sid)):
            return "", 0
        try:
            name, dom = c.create_unicode_buffer(256), c.create_unicode_buffer(256)
            n, d, kind = w.DWORD(256), w.DWORD(256), c.c_int()
            if not fn(None, sid, name, c.byref(n), dom, c.byref(d), c.byref(kind)):
                return "", 0
            return name.value, kind.value
        finally:
            self.k.LocalFree(sid)

    @contextlib.contextmanager
    def _win_security(self, directory=False):
        c, w = self.c, self.w
        class SA(c.Structure):
            _fields_ = [("length", w.DWORD), ("descriptor", c.c_void_p),
                        ("inherit", w.BOOL)]
        flags = "OICI" if directory else ""
        sddl = "D:P" + "".join(f"(A;{flags};FA;;;{sid})" for sid in (self.sid, "SY", "BA"))
        sd = c.c_void_p()
        if not self.a.ConvertStringSecurityDescriptorToSecurityDescriptorW(sddl, 1, c.byref(sd), None):
            raise OSError("cannot create private credential ACL")
        try:
            yield SA(c.sizeof(SA), sd, False)
        finally:
            self.k.LocalFree(sd)


_TRUONG_TOKEN_CHUOI = ("id_token", "access_token", "refresh_token", "account_id")


def _doc_auth_bytes(data: bytes) -> dict:
    if len(data) > _KhoCodex.MAX_BYTES:
        raise ValueError("snapshot too large")
    parsed = json.loads(data.decode("utf-8"))
    if not isinstance(parsed, dict) or not isinstance(parsed.get("tokens"), dict):
        raise ValueError("tokens must be an object")
    # codex-cli 0.164 (đo 26-10-2026) thêm `tokens.oauth_provenance` kiểu OBJECT — bản cũ đòi MỌI trường
    # là chuỗi nên từ chối cả credential vừa đúc bằng `--device-auth` (`chuan-bi` HONG, doctor CHUA_XAC_THUC
    # trong khi `codex exec` chạy được). Chỉ ép kiểu cho các trường credential ta THẬT SỰ đọc; trường lạ thì để yên.
    if any(parsed["tokens"].get(k) is not None and not isinstance(parsed["tokens"][k], str)
           for k in _TRUONG_TOKEN_CHUOI):
        raise ValueError("token fields must be strings")
    return parsed


def _credential_id(data: bytes) -> str:
    # Formatting, last_refresh and extra metadata cannot revive a rejected token.
    tokens = _doc_auth_bytes(data)["tokens"]
    # A changed access/id token or account metadata cannot rehabilitate the same
    # rejected refresh token. That is the credential used to renew this snapshot.
    key = "refresh_token" if tokens.get("refresh_token") else "access_token"
    payload = {key: tokens.get(key)}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _doc_rejected(store):
    raw = store.read("credential-recovery.json")
    if raw is None:
        return [], None
    state = json.loads(raw.decode("utf-8"))
    rejected = state.get("rejected") if (isinstance(state, dict)
                and type(state.get("version")) is int and state["version"] == 1) else None
    if (not isinstance(rejected, list) or len(rejected) > 4096
            or any(not isinstance(x, str) or not re.fullmatch(r"[0-9a-f]{64}", x) for x in rejected)):
        raise ValueError("invalid credential recovery state")
    return rejected, raw


def _ghi_rejected(store, identity):
    rejected, raw = _doc_rejected(store)
    if identity in rejected:
        return
    if len(rejected) >= 4096:
        raise OSError("credential recovery history is full")
    rejected.append(identity)
    data = json.dumps({"version": 1, "rejected": rejected}, sort_keys=True).encode("utf-8")
    store.write("credential-recovery.json", data, raw)


def _danh_dau_auth_hong(home: Path, da_probe: bytes | None = None) -> bool:
    """Ghi danh tính credential ĐÃ BỊ TỪ CHỐI vào state.

    wp484 g7 (cross-review Codex lượt 1 F03) — bản trước ĐỌC LẠI `auth.json` sau probe rồi ghi
    danh tính của bản ĐANG có. Tiến trình khác refresh giữa chừng (A bị từ chối, B vừa ghi)
    thì B — chưa từng bị thử — bị chặn, còn A không vào lịch sử. Người gọi có bytes đã probe
    thì truyền vào `da_probe`; `_dang_cho_snapshot` so với bản đang có nên B vẫn đi tiếp."""
    try:
        with _KhoCodex(home) as store:
            data = da_probe if da_probe is not None else store.read()
            if data is None:
                return False
            _ghi_rejected(store, _credential_id(data))
        return True
    except (OSError, ValueError, UnicodeError):
        return False


_CHO_SNAPSHOT = "CHỜ snapshot Codex mới; không lặp credential đã thất bại"


def _ly_do_cho_snapshot(home: Path):
    """None = không phải chờ; chuỗi = lý do chặn. r1511 (cross-review #1534 lượt 1, P2): lỗi đọc kho KHÔNG
    snapshot (auth.json do `codex login` ghi) từng bị nuốt thành câu "CHỜ snapshot" — mất nguyên nhân ACL."""
    try:
        with _KhoCodex(home) as store:
            rejected, _ = _doc_rejected(store)
            data = store.read()
            return _CHO_SNAPSHOT if data is not None and _credential_id(data) in rejected else None
    except FileNotFoundError:
        return None
    except (OSError, ValueError, UnicodeError) as e:
        # unreadable recovery state is not permission to retry
        return f"{_CHO_SNAPSHOT} — {_ly_do_kho_codex(e)}"


def _dang_cho_snapshot(home: Path) -> bool:
    return _ly_do_cho_snapshot(home) is not None


def _probe_snapshot(data: bytes):
    """Use the existing credential probe; promote its refreshed bytes, not the input."""
    import runpy
    helper = Path(__file__).with_name("codex_cred.py")
    if not helper.is_file():
        return None, False
    with tempfile.TemporaryDirectory(prefix="tral-cred-candidate-") as temp:
        home = Path(temp) / "codex"
        with _KhoCodex(home, create=True) as candidate:
            candidate.write("auth.json", data, None)
            ok, reason = runpy.run_path(str(helper))["_kiem_song"](home)
            if not ok:
                return None, reason.startswith("credential BỊ TỪ CHỐI (")
            refreshed = candidate.read()
            if refreshed is None:
                return None, False
            _doc_auth_bytes(refreshed)
            return refreshed, False


def chuan_bi_xac_thuc(that_su: bool = True, snapshot=None) -> list[dict]:
    """Prepare disk credentials, without claiming health from readability/freshness.

    Existing credentials are replaced only after an isolated live probe. Initial
    materialization is structural preparation, not a live-auth success claim.
    All path/storage errors are controlled; errors never contain snapshot bytes.
    """
    raw = os.environ.get("CODEX_AUTH_JSON", "") if snapshot is None else snapshot
    raw = raw.strip()
    if not raw:
        return []
    result = {"ten": "codex", "ok": False, "doi": False}
    try:
        home = _codex_home_hieu_luc()
        result["duong_dan"] = str(home / "auth.json")
        data, parsed = None, None
        if len(raw) <= 2 * _KhoCodex.MAX_BYTES:
            for method in ("base64", "JSON thô"):
                try:
                    value = base64.b64decode(raw, validate=True) if method == "base64" else raw.encode("utf-8")
                    parsed = _doc_auth_bytes(value)
                    data = value
                    break
                except (ValueError, UnicodeError):
                    pass
        if data is None:
            result["cach"] = "HỎNG: đã thử base64 và JSON thô; cần JSON object có tokens object"
            return [result]
        with contextlib.ExitStack() as stack:
            try:
                store = stack.enter_context(_KhoCodex(home))
            except FileNotFoundError:
                if not that_su:
                    result.update(ok=True, doi=True, cach="JSON hợp lệ; thử khan, chưa kiểm quyền đích chưa tồn tại")
                    return [result]
                store = stack.enter_context(_KhoCodex(home, create=True))
            rejected, _ = _doc_rejected(store)
            identity = _credential_id(data)
            if identity in rejected or len(rejected) >= 4096:
                result["cach"] = "CHỜ snapshot mới: credential này đã thất bại hoặc history đã đầy"
                return [result]
            old = store.read()
            old_parsed = _doc_auth_bytes(old) if old is not None else None
            if old == data:
                result.update(ok=True, cach="đã khớp, không đụng; chưa phải bằng chứng sống")
                return [result]
            before = _moc_refresh(old_parsed.get("last_refresh")) if old_parsed else None
            after = _moc_refresh(parsed.get("last_refresh"))
            if before is not None and after is not None and before >= after:
                if _credential_id(old) in rejected:
                    result["cach"] = "CHỜ snapshot mới hơn; không lặp credential đã thất bại"
                    return [result]
                result.update(ok=True, cach="trên đĩa mới hơn hoặc bằng; giữ nguyên, không hạ cấp")
                return [result]
            if not that_su:
                result.update(ok=True, doi=True, cach="thử khan; chưa probe, chưa ghi")
                return [result]
            if old is not None:
                candidate, rejected_auth = _probe_snapshot(data)
                if candidate is None:
                    if rejected_auth:
                        # wp484 g7 (Codex lượt 1 F01, lối thứ ba) — lỗi ghi state từng rơi xuống câu
                        # "HỎNG" chung. Không nhớ hộ được qua tiến trình (nợ chủ kho chấp nhận:
                        # `codex-rejected-state-khong-ghi-duoc`), nhưng phải nói ĐÚNG lý do.
                        try:
                            _ghi_rejected(store, identity)
                        except (OSError, ValueError) as e:
                            result["cach"] = ("CHỜ snapshot mới: auth bị từ chối nhưng KHÔNG ghi được "
                                              f"trạng thái chờ ({type(e).__name__}) — CHẶN; giữ credential cũ")
                            return [result]
                    result["cach"] = ("CHỜ snapshot mới: auth bị từ chối; giữ nguyên credential cũ" if rejected_auth
                                       else "CHƯA ĐO ĐƯỢC probe; giữ nguyên credential cũ, chưa kết luận auth hỏng")
                    return [result]
                refreshed = _doc_auth_bytes(candidate)
                refreshed_time = _moc_refresh(refreshed.get("last_refresh"))
                if before is not None and (refreshed_time is None or refreshed_time < before):
                    result["cach"] = "từ chối snapshot sau probe vì không chứng minh được không hạ cấp"
                    return [result]
                data = candidate
            store.write("auth.json", data, old)
            result.update(ok=True, doi=True, cach="đã chuẩn bị credential an toàn" if old is None else "probe đạt; đã promote")
            return [result]
    except (OSError, ValueError, UnicodeError) as e:
        result["cach"] = ("HỎNG: không đọc/ghi an toàn được credential hoặc state; không chạy child"
                          f" — {_ly_do_kho_codex(e)}")
        return [result]


# Cảnh báo TRƯỚC khi hỏng, không phải sau. Sự cố 15-08-2026: credential bị thu hồi giữa
# chừng, một lượt cross-review đã cấp lease bị mất trắng, và `doctor` chỉ phát hiện SAU
# khi mọi thứ đã 401. Bản vá hôm đó thêm phép kiểm hạn offline — nhưng nó chỉ đỏ khi ĐÃ
# hết hạn, tức vẫn báo muộn.
#
# 24 giờ là con số CHỌN, không phải đo: đủ để người dùng thấy cảnh báo ở phiên kế tiếp và
# kịp chạy `codex login` trước khi nó chặn việc. Ai thấy quá dài/ngắn thì đổi ở ĐÂY, một
# chỗ, và nói rõ vì sao.
NGUONG_CANH_BAO_GIO = 24.0

# `last_refresh` là dấu ẤN THỜI ĐIỂM CHỤP của chuỗi trong biến môi trường. Refresh token
# XOAY VÒNG: mỗi lần codex làm mới, bản trên đĩa đổi và bản cũ bị vô hiệu. Nên một ảnh
# chụp CŨ là dấu hiệu sắp hỏng KỂ CẢ khi `exp` còn xa — đo được 15-08: `access_token` còn
# 199 giờ mà credential đã bị thu hồi, trong khi `last_refresh` đã quá 40 giờ. Đây là tín
# hiệu DUY NHẤT nhìn thấy trước, nên đừng bỏ.
NGUONG_ANH_CHUP_CU_GIO = 24.0


def _moc_refresh(last_refresh):
    """`last_refresh` thành `datetime` CHÍNH XÁC — để MÁY so, không làm tròn.

    Tách khỏi `_tuoi_anh_chup_gio` (làm tròn 0,1h = 6 phút) vì làm tròn rồi so là cách
    hai mốc cách nhau vài phút thành "bằng nhau" (cross-review PR #128).
    """
    if not isinstance(last_refresh, str) or not last_refresh.strip():
        return None
    try:
        moc = datetime.fromisoformat(last_refresh.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return moc.replace(tzinfo=timezone.utc) if moc.tzinfo is None else moc


def _tuoi_anh_chup_gio(last_refresh) -> float | None:
    """Số giờ kể từ `last_refresh`. None = không đọc được, KHÁC với 0."""
    if not isinstance(last_refresh, str) or not last_refresh.strip():
        return None
    t = last_refresh.strip().replace("Z", "+00:00")
    try:
        moc = datetime.fromisoformat(t)
    except ValueError:
        return None
    if moc.tzinfo is None:
        moc = moc.replace(tzinfo=timezone.utc)
    return round((datetime.now(timezone.utc) - moc).total_seconds() / 3600, 1)


# Token NGẮN HẠN THEO THIẾT KẾ — hạn của chúng KHÔNG phải tín hiệu credential sắp chết.
# `id_token` đo được 1.0h ngay sau `codex login --device-auth`, trong khi `access_token`
# còn 240h. Lọc ở HAI nơi: lúc THU THẬP (`_han_token_codex`) và lúc QUYẾT ĐỊNH — vì test
# bơm thẳng vào `gio_con_lai` đã chứng minh lớp quyết định tự nó vẫn tin nếu lọt vào.
_TOKEN_KHONG_XET_HAN = frozenset({"id_token"})

# Tên cờ CHẶN codex — PHẢI khớp `TEN_CO_CHAN` trong `.claude/dev/codex_env_policy.py`.
# Hai tệp, một tên: đổi một bên mà quên bên kia thì chốt an ninh im lặng biến mất, nên
# `t102` khoá bằng cách ĐỌC hằng của tệp kia chứ không chép lại chuỗi.
CO_CHAN_CODEX = "tra-luat-CHAN-CODEX"


def _last_refresh_cua(noi_dung: str):
    """Đọc `last_refresh` từ nội dung auth.json. None nếu không đọc được."""
    try:
        return json.loads(noi_dung).get("last_refresh")
    except Exception:
        return None


def _han_token_codex() -> dict:
    """Đọc HẠN của token trong `~/.codex/auth.json`. KHÔNG in giá trị token.

    Chỉ trả về mốc thời gian và số giờ còn lại — `exp` là một con số, không phải bí mật.
    Không xác thực chữ ký: ta không kiểm token có THẬT, ta chỉ kiểm nó đã HẾT HẠN chưa.
    """
    ra = {"doc_duoc": False, "last_refresh": None, "tuoi_anh_chup_gio": None,
          "gio_con_lai": {}}
    try:
        with _KhoCodex(_codex_home_hieu_luc()) as store:
            data = store.read()
            if data is None:
                return ra
            d = _doc_auth_bytes(data)
    except Exception:
        return ra
    ra["doc_duoc"] = True
    ra["last_refresh"] = d.get("last_refresh") if _moc_refresh(d.get("last_refresh")) else None
    ra["tuoi_anh_chup_gio"] = _tuoi_anh_chup_gio(d.get("last_refresh"))
    for ten, v in (d.get("tokens") or {}).items():
        # BỎ QUA `id_token`: nó NGẮN HẠN THEO THIẾT KẾ (đo được: 1.0h ngay sau
        # `codex login --device-auth`) và được làm mới tự động. Lấy nó làm tín hiệu
        # thì credential VỪA ĐÚC XONG đã bị gắn "sắp hết hạn" — chốt đỏ thường trực,
        # đúng thứ sẽ bị bỏ qua, và tôi đã tự dựng nó vào chính bản vá cảnh báo sớm.
        #
        # Ca 15-08 (`id_token=-39.1h` trên credential đã chết) KHÔNG mất: thứ bắt được
        # nó là TUỔI ẢNH CHỤP 40h, chứ không phải `id_token`. Tín hiệu thật vẫn còn.
        if ten in _TOKEN_KHONG_XET_HAN:
            continue
        if not isinstance(v, str) or v.count(".") != 2:
            continue
        goi = v.split(".")[1]
        goi += "=" * (-len(goi) % 4)
        try:
            exp = json.loads(base64.urlsafe_b64decode(goi)).get("exp")
        except Exception:
            continue
        if isinstance(exp, (int, float)):
            ra["gio_con_lai"][ten] = round((exp - time.time()) / 3600, 1)
    return ra


def _co_chan_codex() -> str | None:
    """Lý do codex đang bị CHẶN, hoặc `None` nếu không bị chặn.

    CHỐT DÙNG CHUNG cho MỌI đường gọi codex do kho cung cấp (cross-review lượt 9,
    HIGH). Bản trước chỉ đọc cờ ở `_do_codex`, nên `_do_codex_song` — đường THẬT SỰ
    chạy `codex exec` — đi thẳng qua. Một chốt mà chỉ một trong hai cửa đọc thì không
    phải chốt; reviewer gọi đúng là "xanh giả với phạm vi nó tự nhận".

    PHẠM VI, khai thẳng: cờ này chặn được các cửa CỦA KHO. Người dùng gõ `codex` ở
    terminal thì KHÔNG có gì đọc cờ — muốn chặn tới đó phải là cơ chế khác (đổi PATH,
    gói bọc), và ta KHÔNG làm thế vì nó lại là thứ sửa môi trường sau lưng người dùng.
    """
    try:
        co = _codex_home_hieu_luc() / CO_CHAN_CODEX
    except (OSError, ValueError):
        return "BI CHAN: CODEX_HOME khong hop le"
    if not co.exists():
        return None
    return (f"BI CHAN: {co} ton tai — config codex con khoi "
            f"shell_environment_policy cu (hoac khong phan loai duoc), "
            f"`inherit=all` co the con hieu luc. Chua: "
            f"`python3 .claude/dev/codex_env_policy.py --go` roi TU thay tep")


def _do_codex_song(han_giay: int = 90, duong_dan: str | None = None) -> tuple[bool, str]:
    """Phép thử SỐNG: gọi `codex` thật và soi lỗi xác thực.

    ĐẮT (tốn quota + mạng) nên KHÔNG chạy mặc định — chỉ khi phía gọi đòi
    `--kiem-song`. Nhưng đây là thứ DUY NHẤT chứng minh được credential còn dùng được:
    refresh token bị THU HỒI phía máy chủ thì không phép kiểm offline nào thấy.

    `duong_dan`: spawn bằng ĐƯỜNG DẪN ĐÃ RESOLVE, không spawn tên trần — xem chú
    thích tại `_do_codex` (Windows: CreateProcess không tra PATHEXT nên tên trần
    "codex" chết FileNotFoundError trong khi `codex.cmd` vẫn nằm ngay trên PATH).
    """
    bi_chan = _co_chan_codex()
    if bi_chan:
        # Đây là cửa THẬT SỰ chạy `codex exec`. Bản trước bỏ sót đúng cửa này.
        return (False, bi_chan)
    home = _codex_home_hieu_luc()
    if _dang_cho_snapshot(home):
        return False, "CHỜ snapshot Codex mới"
    try:
        helper = Path(__file__).with_name("codex_cred.py")
        if not helper.is_file():
            return False, "Thiếu repository codex_cred.py"
        probe = runpy.run_path(str(helper))["_kiem_song"]
        probe.__globals__["HAN_KIEM_SONG_GIAY"] = han_giay
        if duong_dan:
            probe.__globals__["_co_codex"] = lambda: duong_dan
        try:   # F03: danh tính của ĐÚNG bản sắp được probe; đọc không được thì như cũ
            with _KhoCodex(home) as store:
                da_probe = store.read()
        except (OSError, ValueError):
            da_probe = None
        ok, reason = probe(home)
        if not ok and reason.startswith("credential BỊ TỪ CHỐI ("):
            # wp484 g7 (P2 #509 thread XMG) — kết quả ghi trạng thái từng bị NUỐT: không lưu được
            # thì lần gọi sau lại thử đúng credential đã biết là hỏng mà không ai hay. Không ghi
            # được thì không có cách nào nhớ hộ; tối thiểu phải nói ra, và lý do phải khác hẳn.
            if not _danh_dau_auth_hong(home, da_probe):
                return False, (f"KHÔNG ghi được trạng thái chờ snapshot sau khi {reason} — "
                               "CHẶN: sửa CODEX_HOME (quyền/dung lượng) trước khi thử lại")
        return ok, reason
    except (OSError, ValueError, UnicodeError):
        return False, "Không kiểm được credential Codex"



def _do_codex(kiem_song: bool = False,
              bang_chung_song: list | None = None) -> tuple[str, str]:
    """Đo `codex` bằng MÃ THOÁT, không bằng dòng đầu của đầu ra.

    ĐÃ ĐO: `codex login status` trả `rc=1` + `Not logged in` khi chưa xác thực,
    `rc=0` + `Logged in using ChatGPT` khi đã xác thực.

    Bản nháp của chính hàm này đọc `ra[0]` — DÒNG ĐẦU — rồi tìm chữ "not logged in"
    trong đó. Phản chứng bắt được ngay: với `HOME` sạch, `codex` in trước một dòng
    `WARNING: proceeding, even though we could not create PATH aliases: …`, nên dòng
    đầu KHÔNG phải câu trạng thái, phép kiểm trượt, và hàm báo `DUNG_DUOC` cho một
    `codex` CHƯA đăng nhập. Hỏng theo chiều FAIL-OPEN — chiều nguy hiểm, và đúng
    cùng một lỗi với sự cố sáng nay: tin dòng đầu tiên một công cụ nói ra.

    Nay: `rc != 0` là CHƯA XÁC THỰC, dứt khoát; chữ chỉ dùng để giải thích, và tìm
    trong TOÀN BỘ đầu ra chứ không riêng dòng nào.
    """
    duong_codex = shutil.which("codex")
    if not duong_codex:
        return ("THIEU", "chua cai — npm install -g @openai/codex")
    bi_chan = _co_chan_codex()
    if bi_chan:
        return ("CHUA_XAC_THUC", bi_chan)
    if _dang_cho_snapshot(_codex_home_hieu_luc()):   # cổng boolean giữ nguyên (ca cũ thay nó bằng giả)
        return ("CHUA_XAC_THUC", _ly_do_cho_snapshot(_codex_home_hieu_luc()) or _CHO_SNAPSHOT)
    try:
        # Spawn bằng ĐƯỜNG DẪN `which` đã trả, KHÔNG spawn tên trần. ĐO 19-08-2026
        # trên Windows (packet PLAT-M3, #185): `shutil.which` thấy
        # `...\nodejs\codex.CMD` (tra PATHEXT), nhưng CreateProcessW với tên trần
        # "codex" chỉ tự thêm ".exe" ⇒ FileNotFoundError — trong khi bảng `CONG_CU`
        # ngay trên đo CÙNG công cụ bằng đường dẫn resolve và ra version ngon lành.
        # Một `doctor` mà hai probe của nó phân giải cùng một tên ra hai kết quả
        # ngược nhau là doctor tự mâu thuẫn; mọi spawn CLI agent (.cmd shim của
        # npm) phải đi qua đường dẫn resolve.
        p = _chay_probe_nhu_shell([duong_codex, "login", "status"], capture_output=True,
                           text=True, timeout=30, encoding="utf-8", errors="replace")
        ra = ((p.stdout or "") + (p.stderr or ""))
        rc = p.returncode
    except (OSError, subprocess.SubprocessError) as e:
        return ("KHONG_DO_DUOC", f"khong chay duoc: {type(e).__name__}")
    # Câu trạng thái nằm ở đâu cũng được — lọc dòng nhiễu (WARNING/hint) rồi lấy
    # dòng cuối còn lại, vì `codex` in trạng thái SAU các cảnh báo.
    dong = [d.strip() for d in ra.splitlines() if d.strip()
            and not d.strip().upper().startswith(("WARNING", "NOTE", "HINT"))]
    mo_ta = dong[-1][:70] if dong else f"rc={rc}, khong in gi"
    if rc == 0 and "not logged in" not in ra.lower():
        # ĐẾN ĐÂY MỚI CHỈ BIẾT: có tệp credential, đọc được, `codex` không kêu.
        # KHÔNG biết nó còn DÙNG ĐƯỢC.
        #
        # ĐÃ ĐO 15-08-2026, và đây là lần THỨ HAI cùng một lớp lỗi trong đúng hàm này:
        # `codex login status` trả "Logged in using ChatGPT" rc=0 trong khi MỌI lời gọi
        # thật trả 401 `refresh_token_invalidated`. Lệnh ấy chỉ kiểm tệp đọc được, không
        # kiểm token còn sống. Bản trước gọi thẳng trạng thái này là `DUNG_DUOC` — tức
        # NÂNG NHÃN VƯỢT QUÁ BẰNG CHỨNG, đúng cái bệnh đã đốt cả ngày hôm nay.
        #
        # Nay tách làm hai nhãn. `CO_CREDENTIAL` nói đúng thứ đã chứng minh được, và
        # chỉ `--kiem-song` (gọi thật, tốn quota) mới được cấp `DUNG_DUOC`.
        han = _han_token_codex()
        het = [t for t, g in han["gio_con_lai"].items()
               if g <= 0 and t not in _TOKEN_KHONG_XET_HAN]
        chi_tiet = mo_ta
        if han["gio_con_lai"]:
            chi_tiet += " · con " + ", ".join(
                f"{t}={g}h" for t, g in sorted(han["gio_con_lai"].items())
                if t not in _TOKEN_KHONG_XET_HAN)
        if han["last_refresh"]:
            chi_tiet += f" · last_refresh={han['last_refresh']}"
        if het:
            # HẾT HẠN là thứ ĐO ĐƯỢC offline ⇒ dám kết luận.
            return ("CHUA_XAC_THUC", f"token HET HAN: {', '.join(het)} · {chi_tiet}")
        # SẮP hết hạn / ảnh chụp CŨ ⇒ vẫn dùng được NHƯNG phải báo NGAY. Đây là mục
        # 3.1 của phương án chống tái diễn sự cố thu hồi: cảnh báo TRƯỚC, không phải sau.
        sap = [f"{t}={g}h" for t, g in sorted(han["gio_con_lai"].items())
               if 0 < g <= NGUONG_CANH_BAO_GIO and t not in _TOKEN_KHONG_XET_HAN]
        tuoi = han.get("tuoi_anh_chup_gio")
        anh_cu = tuoi is not None and tuoi >= NGUONG_ANH_CHUP_CU_GIO
        if sap or anh_cu:
            vi_sao = []
            if sap:
                vi_sao.append("sap het han: " + ", ".join(sap))
            if anh_cu:
                vi_sao.append(f"anh chup CU {tuoi}h (refresh token xoay vong - ban trong "
                              f"CODEX_AUTH_JSON co the da bi vo hieu)")
            # `--kiem-song` phải chạy KỂ CẢ khi sắp hết hạn. Bản trước trả về ngay ở
            # đây, nên đòi kiểm sống mà KHÔNG BAO GIỜ kiểm — phép đo bị chính cảnh báo
            # nuốt mất. "Sắp hết hạn" và "còn dùng được không" là HAI câu hỏi khác nhau.
            if kiem_song:
                song, ly_do = _do_codex_song(duong_dan=duong_codex)
                if not song:
                    return ("CHUA_XAC_THUC", f"kiem song HONG: {ly_do} · {chi_tiet}")
                vi_sao.append(f"kiem song: {ly_do} (VAN dung duoc)")
                # Nhãn VẪN là SAP_HET_HAN (cảnh báo sớm không được mất), nhưng lời gọi
                # thật đã ĐẠT — báo bằng KÊNH RIÊNG cho tầng gom, đừng để nó dò chữ
                # trong `mo_ta` (phân loại bằng văn bản tự do là ĐOÁN, không phải ĐO).
                if bang_chung_song is not None:
                    bang_chung_song.append(True)
            return ("SAP_HET_HAN", " · ".join(vi_sao) + f" · {chi_tiet}")
        if not kiem_song:
            return ("CO_CREDENTIAL",
                    f"{chi_tiet} · CHUA chung minh dung duoc (them --kiem-song de goi that)")
        song, vi_sao = _do_codex_song(duong_dan=duong_codex)
        if song:
            if bang_chung_song is not None:
                bang_chung_song.append(True)
            return ("DUNG_DUOC", f"{chi_tiet} · kiem song: {vi_sao}")
        return ("CHUA_XAC_THUC", f"kiem song HONG: {vi_sao} · {chi_tiet}")
    if os.environ.get("CODEX_AUTH_JSON"):
        return ("CAN_CHUAN_BI",
                f"chua co auth.json TREN DIA (rc={rc}) nhung CO $CODEX_AUTH_JSON "
                f"— chay `launcher.py chuan-bi`")
    return ("CHUA_XAC_THUC",
            f"rc={rc} · {mo_ta} · khong co $CODEX_AUTH_JSON de dung ra dia")


def _do_claude() -> tuple[str, str]:
    if not shutil.which("claude"):
        return ("THIEU", "chua cai — npm install -g @anthropic-ai/claude-code")
    tep = Path(os.path.expanduser("~/.claude/.credentials.json"))
    # ĐÒI GIÁ TRỊ, không chỉ đòi TÊN. `ANTHROPIC_API_KEY=""` là chỗ giữ chỗ rất phổ
    # biến trong `.env` mẫu; đếm nó là credential thì `DUNG_DUOC` — nhãn DUY NHẤT được
    # tính là đã-chứng-minh — được cấp cho một môi trường KHÔNG có credential nào.
    # Cùng lỗi "CÓ MẶT ≠ DÙNG ĐƯỢC" mà chính tệp này đi chữa.
    bien = [k for k, v in os.environ.items()
            if re.search(r"ANTHROPIC_API_KEY|CLAUDE_CODE_OAUTH_TOKEN", k, re.I)
            and v.strip()]
    if tep.exists():
        return ("DUNG_DUOC", f"credential tren dia ({tep})")
    if bien:
        return ("DUNG_DUOC", "qua bien: " + ", ".join(sorted(bien)))
    return ("CHUA_XAC_THUC", "khong co ~/.claude/.credentials.json va khong co bien")


def _do_openai_llm(moi_truong: dict[str, str] | None = None,
                   kiem_song: bool = False) -> tuple[str, str]:
    """Đo năng lực gọi OpenAI API qua `llm` CLI.

    Giao thức (§4, §5 `ops/OPENAI_LLM_PROVIDER.md`):
      Provider: openai_api
      Execution surface: llm_cli
      Logging: bắt buộc `--no-log`
    Không bao giờ gọi API trả phí trong doctor mặc định; chỉ gọi khi có `--kiem-song`.
    """
    mt = _env_da_chuan(moi_truong)

    if not shutil.which("llm"):
        return ("THIEU", "chua cai llm CLI — pip install llm")

    p_ver = _chay_probe_llm(["llm", "--version"], env=mt, timeout=PROBE_TIMEOUT_GIAY)
    ver = p_ver.stdout.strip() if p_ver.returncode == 0 else "llm"

    # Kiểm tra OPENAI_API_KEY trong môi trường hoặc keys.json của llm
    tok = mt.get("OPENAI_API_KEY", "").strip()
    co_key_file = False
    if not tok:
        try:
            p_k = _chay_probe_llm(["llm", "keys", "list"], env=mt, timeout=PROBE_TIMEOUT_GIAY)
            if p_k.returncode == 0 and "openai" in p_k.stdout.lower():
                co_key_file = True
        except (OSError, subprocess.SubprocessError):
            pass

    if not tok and not co_key_file:
        return ("CHUA_XAC_THUC", f"{ver} · khong co OPENAI_API_KEY va chua co `llm keys set openai`")

    if not kiem_song:
        return ("CO_CREDENTIAL", f"{ver} · co credential OpenAI (chua chung minh dung duoc, them --kiem-song)")

    # Kiểm sống: gọi probe qua prompt không lưu log (--no-log)
    try:
        p_song = _chay_probe_llm(
            ["llm", "prompt", "in ra: ok", "-m", "gpt-4o-mini", "--no-log"],
            env=mt, timeout=30)
    except (OSError, subprocess.SubprocessError) as e:
        return ("KHONG_DO_DUOC", f"kiem song khong chay duoc: {type(e).__name__}")

    if p_song.returncode == 0:
        return ("DUNG_DUOC", f"{ver} · kiem song: thanh cong (gpt-4o-mini)")
    err_msg = p_song.stderr.strip() or p_song.stdout.strip()
    return ("CHUA_XAC_THUC", f"{ver} · kiem song HONG (rc={p_song.returncode}): {err_msg[:60]}")


def _nap_agy_route():
    """Chỉ nạp bản cạnh launcher, kể cả khi doctor chạy từ workspace khác."""
    import importlib.util

    try:
        spec = importlib.util.spec_from_file_location("agy_route", Path(__file__).with_name("agy_route.py"))
        route = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(route)
        if callable(route.dung_env) and callable(route.thu_tu_hieu_luc) and issubclass(route.LoiCauHinh, Exception):
            return route
    except Exception:
        return None


def _do_agy_thu_tu(mt):
    route = _nap_agy_route()
    if route is None:
        return ("KHONG_DO_DUOC", "khong nap duoc agy_route")
    try:
        thu_tu, nguon = route.thu_tu_hieu_luc(None, _env_da_chuan(mt))
    except route.LoiCauHinh:
        return ("KHONG_DO_DUOC", "cau hinh thu tu agy khong hop le")
    return ("DUNG_DUOC", f"{','.join(thu_tu)} ({nguon})")


def _bam_env_agy(mt: dict[str, str]) -> str:
    return hashlib.sha256(
        json.dumps(sorted((str(k), str(v)) for k, v in mt.items()), ensure_ascii=False).encode("utf-8", "surrogatepass")
    ).hexdigest()


def _la_khoa_google(ten: str) -> bool:
    """Cùng luật `agy_route._la_khoa_cam` (có ca so khớp): mọi tên khoá Gemini/Google và biến lái `agy` khỏi đăng nhập Google."""
    ku = ten.upper()
    return ku in ("AGY_ADC_AUTH", "CLOUD_CODE_URL", "GOOGLE_GENAI_USE_VERTEXAI") or ku.startswith("AGY_LLM_GATEWAY") or (("GEMINI" in ku or "GOOGLE" in ku) and any(t in ku for t in ("KEY", "TOKEN", "CREDENTIALS")))


def _env_agy_sub(mt: dict[str, str]) -> dict[str, str]:
    """Bộ lọc là `agy_route.dung_env`; luật dự phòng dưới đây CHỈ dùng khi không nạp/gọi được router."""
    route = _nap_agy_route()
    sub = None
    if route is not None:
        try:
            sub = route.dung_env(mt, "sub")
        except Exception:
            sub = None
    if not isinstance(sub, dict):
        sub = {k: mt[k] for k in mt if not (_la_khoa_google(k) or k.upper() in ("TL_MASTER_KEY", "TL_AGENT_CREDS_FILEID"))}
    return {**sub}   # không phải mapping thì NÉM, không đưa env lạ cho tiến trình con


def _bang_chung_agy(duong_agy, bam_env):
    # Chỉ tái sử dụng bằng chứng cùng lượt khi băm env đã lọc khớp.
    if _XAC_THUC_ENV_BAM.get((duong_agy, ("models",))) == bam_env:
        da_do = _XAC_THUC_DA_DO.get((duong_agy, ("models",)))
        return da_do
    return None


def _nap_helper_tep(ten_mod: str, rel_path: str, ten_ham: tuple[str, ...]):
    """Nạp helper thuần theo đường cố định từ gốc kho, không sửa sys.path."""
    import importlib.util

    try:
        tep = Path(__file__).resolve().parents[2] / rel_path
        spec = importlib.util.spec_from_file_location(ten_mod, tep) if tep.is_file() else None
        if spec is None or spec.loader is None:
            return None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod if all(hasattr(mod, t) for t in ten_ham) else None
    except Exception:
        return None


def _danh_gia_san_phien_ban(pb_chuoi: str | None) -> str:
    """B8: chỉ gắn nhãn sàn phiên bản (`dat`/`duoi_san`/`khong_doc_duoc`/`chua_do`), không đổi trạng thái."""
    if not pb_chuoi:
        return "chua_do"
    mod = _nap_helper_tep("tl_cloud_agent_creds_b1", "ops/cloud_agent_creds.py",
                          ("AGY_VER", "doc_phien_ban", "dat_san"))
    if mod is None:
        return "khong_doc_duoc"
    try:
        bo = mod.doc_phien_ban(pb_chuoi)
        return "khong_doc_duoc" if bo is None else ("dat" if mod.dat_san(bo) else "duoi_san")
    except Exception:
        return "khong_doc_duoc"


def _kiem_nguon_agy_doctor(mt: dict[str, str]) -> dict[str, object]:
    """Bước (2) B6 dùng chung `CONG_CU` `agy` và `KHA_NANG` `antigravity` (quét HỢP)."""
    route = _nap_agy_route()
    if route is None:
        return {"chan": False, "nguon_home": None, "ly_do": ""}
    tap = getattr(route, "tap_thu_muc_nha", None)
    kiem = getattr(route, "kiem_nguon_sub", None)
    if not (callable(tap) and callable(kiem)):
        return {"chan": True, "nguon_home": None, "ly_do": "agy_route thieu kiem_nguon_sub/tap_thu_muc_nha"}
    try:
        if not tap(mt):
            return {"chan": False, "nguon_home": "vang", "ly_do": _GIOI_HAN_HOME_VANG}
        kq = kiem(mt)
        if not isinstance(kq, dict) or not kq.get("sach"):
            ly = kq.get("ly_do") if isinstance(kq, dict) else "loi kiem nguon"
            return {"chan": True, "nguon_home": "da_quet", "ly_do": str(ly or "loi kiem nguon")}
        return {"chan": False, "nguon_home": "sach", "ly_do": ""}
    except Exception as e:
        return {"chan": True, "nguon_home": "loi", "ly_do": f"loi kiem nguon ({type(e).__name__})"}


def _do_antigravity(moi_truong: dict[str, str] | None = None) -> tuple[str, str]:
    global _AGY_NGUON_HOME_DA_DO
    mt = _env_da_chuan(moi_truong)
    kn = _kiem_nguon_agy_doctor(mt)
    _AGY_NGUON_HOME_DA_DO = kn["nguon_home"]  # type: ignore[assignment]
    if kn["chan"]:
        return ("KHONG_DO_DUOC", f"sub (dang nhap Google) · chan nguon: {kn['ly_do']}")
    sub = _env_agy_sub(mt)
    tt, mo_ta = _do_agy_sub(sub, _bam_env_agy(sub))
    return (tt, f"sub (dang nhap Google) · {mo_ta}")


_AGY_BO_SUNG = ("antigravity-api", "agy-han-muc")
_AGY_KHONG_DO = ("KHONG_DO_DUOC", "khong do duoc trong han hoac cau hinh khong hop le")

def _chay_agy_doctor(lenh, env, het_han):
    """Một hạn cho cả cây. Tệp tạm để không chờ EOF khi cháu còn giữ stdout."""
    with tempfile.TemporaryFile() as ra:
        if het_han <= time.monotonic():
            return None, ""
        p = subprocess.Popen(lenh, env=env, stdin=subprocess.DEVNULL, stdout=ra,
                             stderr=subprocess.DEVNULL, start_new_session=os.name != "nt")
        job = _job_windows(p.pid) if os.name == "nt" else None
        try:
            rc = p.wait(timeout=max(0, het_han - time.monotonic()))
        except subprocess.TimeoutExpired:
            # Hạn dọn riêng. POSIX chưa thu hồi trưởng nhóm nên PID chưa tái sử dụng.
            if os.name == "nt":
                _giet_windows(p.pid, _khoa_danh_tinh(p.pid), job=job)
                if p.poll() is None:   # #1813: _giet_windows co the tu choi; handle Popen con ghim PID nen kill dung me
                    with contextlib.suppress(OSError):   # #1888: tien trinh dang tu thoat thi TerminateProcess bao tu choi
                        p.kill()
            else:
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(p.pid, signal.SIGKILL)
            with contextlib.suppress(subprocess.TimeoutExpired):
                p.wait(timeout=3)
            return None, ""
        finally:
            if job is not None:
                import ctypes
                ctypes.windll.kernel32.CloseHandle(ctypes.c_void_p(job))
        if het_han <= time.monotonic():
            return None, ""
        ra.seek(0)
        return rc, ra.read().decode("utf-8", "replace")

def _agy_api(route, agy, mt, ks, het_han):
    tl = Path(__file__).resolve().parents[2] / "scripts" / "tl.py"
    if not tl.is_file() or not (mt.get("TL_MASTER_KEY") or "").strip():
        return ("CHUA_XAC_THUC", "thieu cau hinh API")
    b2 = _nap_helper_tep("tl_agent_creds_id_b2", "scripts/tl_core/agent_creds_id.py",
                         ("doc_mac_dinh", "chon_fileid", "LoiCauHinhId"))
    if b2 is None:
        return ("KHONG_DO_DUOC", "khong nap duoc helper ID")
    try:
        mac_dinh = None if "TL_AGENT_CREDS_FILEID" in mt else b2.doc_mac_dinh(tl.with_name("tl_gws.py"))
        b2.chon_fileid(mt, mac_dinh)
    except b2.LoiCauHinhId as e:
        return ("KHONG_DO_DUOC", str(e))
    except Exception as e:
        return ("KHONG_DO_DUOC", f"loi cau hinh ID ({type(e).__name__})")
    return ("CO_CREDENTIAL", "du dieu kien goi Drive (chua tai, chua xac thuc)")

# Giữ nguyên các trần riêng của A. Tiến trình cha giới hạn cả chuỗi, kể cả nạp Python.
_AGY_KIEM_SUB = """
import json, os, runpy, sys
kiem_sub = runpy.run_path(sys.argv[1])["kiem_sub"]
kq = kiem_sub(sys.argv[2], dict(os.environ), None)
if "ly_do" in kq:
    print(json.dumps([kq["dung"], kq["nhom"], kq["han_muc"], bool(kq.get("chan_nguon"))]))
"""

def _agy_han_muc(route, agy, mt, ks, het_han):
    if not callable(route.kiem_sub):
        return _AGY_KHONG_DO
    if not ks:
        return ("CO_MAT", "chua do han muc dang nhap Google, them --kiem-song")
    tran = mt.get("TL_AGY_USAGE_TIMEOUT")
    if tran and not 0 < float(tran) < float("inf"):
        return _AGY_KHONG_DO
    tep = str(Path(__file__).with_name("agy_route.py"))
    lenh = [sys.executable, "-I", "-c", _AGY_KIEM_SUB, tep, agy]
    rc, ra = _chay_agy_doctor(lenh, route.dung_env(mt, "sub"), het_han)
    if rc != 0:
        return _AGY_KHONG_DO
    phan = json.loads(ra)
    if not isinstance(phan, list) or len(phan) not in (3, 4):
        return _AGY_KHONG_DO
    dung, nhom, so = phan[:3]
    if len(phan) == 4 and phan[3] is True:
        return ("KHONG_DO_DUOC", "chan nguon cau hinh agy")
    if (type(dung) is not bool or nhom != "Gemini Models"
            or not isinstance(so, str) or not 0 <= float(so) <= 1):
        return _AGY_KHONG_DO
    # A quyết định trước khi làm tròn. Chỉ in số đã chuẩn hoá.
    mo = f"Gemini Models con {float(so):g}"
    return ("DUNG_DUOC", mo) if dung else ("CO_MAT", "het han muc · " + mo)

def _do_agy_bo_sung(mt, ks, het_han, api):
    if time.monotonic() >= het_han:
        return _AGY_KHONG_DO
    try:
        mt = _env_da_chuan(mt)
        ds = _cac_duong_dan({"ten": "agy", "ung_vien": ["agy"]}, mt)
        if het_han <= time.monotonic():
            return _AGY_KHONG_DO
        if not ds:
            return ("THIEU", "chua cai agy CLI")
        route = _nap_agy_route()
        if route is None or time.monotonic() >= het_han:
            return _AGY_KHONG_DO
        do = _agy_api if api else _agy_han_muc
        kq = do(route, ds[0][1], mt, ks, het_han)
        return kq if time.monotonic() < het_han else _AGY_KHONG_DO
    except (Exception, SystemExit):
        return _AGY_KHONG_DO

def _do_agy_sub(mt, bam_env):
    """Đo năng lực gọi Antigravity CLI (`agy`) — AG-T0-01B.

    Bốn trạng thái (Spec 6.2):
      DUNG_DUOC: `agy models` rc=0 và có đầu ra (stdout+stderr) — đã xác thực
      CO_MAT: `--version` rc=0 nhưng `models` rc≠0 — đã cài, chưa đăng nhập
      KHONG_DO_DUOC: timeout, OSError, models rc=0 không đầu ra, hoặc cả hai probe thất bại — không làm tròn thành THIEU
      THIEU: không thấy binary, kể cả sau đường lùi PATH trên Windows
    """
    global _AGY_PHIEN_BAN_DA_DO
    candidates = _cac_duong_dan({"ten": "agy", "ung_vien": ["agy"]}, mt)
    if not candidates:
        return ("THIEU", "chua cai agy CLI — irm https://antigravity.google/cli/install.ps1 | iex (Windows) / curl -fsSL https://antigravity.google/cli/install.sh | bash")

    path_items = [p for p in mt.get("PATH", "").split(os.pathsep) if p]
    loi_cuoi = None
    co_mat_str = None
    for _, duong_agy in candidates:
        la_fallback = False
        if platform.system() == "Windows":
            la_fallback = not any(Path(p).resolve() == Path(duong_agy).parent.resolve() for p in path_items if Path(p).exists()) if path_items else True
        duoi_path = " · đã cài, PATH phiên này chưa thấy — mở terminal mới" if la_fallback else ""

        da_do = _bang_chung_agy(duong_agy, bam_env)
        if da_do is not None:
            ok_xt, mo_ta_xt, qua_han_xt, ra_xt = da_do
        else:
            ok_xt, mo_ta_xt, qua_han_xt, ra_xt = _xac_thuc_kem_dau_ra(duong_agy, ["models"], env=mt, timeout=PROBE_TIMEOUT_GIAY)
        if ok_xt:
            # Đếm dòng từ ĐẦU RA CỦA CHÍNH PROBE VỪA CHẠY — không gọi `agy models` lần hai.
            # `models` đi mạng: lần hai quá hạn/OSError sẽ ném lên `lenh_doctor` và lật
            # bằng chứng dương thành KHONG_DO_DUOC (P2 cross-review PR "#426").
            so_dong = len([d for d in ra_xt.splitlines() if d.strip()])
            return ("DUNG_DUOC", f"da xac thuc qua `agy models` ({so_dong} model){duoi_path}")

        if qua_han_xt:
            loi_cuoi = ("KHONG_DO_DUOC", f"probe models timeout sau {PROBE_TIMEOUT_GIAY:.1f}s{duoi_path}")
            continue

        if mo_ta_xt == "rc=0 nhung khong co bang chung xac thuc":
            # Finding 1: models rc=0 nhưng không có đầu ra -> KHONG_DO_DUOC (không làm tròn thành CO_MAT hay DUNG_DUOC)
            loi_cuoi = ("KHONG_DO_DUOC", f"probe models khong co dau ra (rc=0 nhung khong co bang chung xac thuc){duoi_path}")
            continue

        # Probe 2: Nếu models rc != 0 hoặc lỗi khác, probe `--version` (Spec 6.2)
        chay_ver, dong_ver, qua_han_ver = _phien_ban(duong_agy, env=mt, timeout=PROBE_TIMEOUT_GIAY)
        if qua_han_ver:
            loi_cuoi = ("KHONG_DO_DUOC", f"probe --version timeout sau {PROBE_TIMEOUT_GIAY:.1f}s{duoi_path}")
            continue

        if chay_ver:
            _AGY_PHIEN_BAN_DA_DO = dong_ver
            ver_str = dong_ver[:40] if dong_ver else "agy"
            co_mat_str = ("CO_MAT", f"{ver_str} · chua dang nhap — chay `agy` (mo TUI de login){duoi_path}")
        else:
            loi_cuoi = ("KHONG_DO_DUOC", f"probe agy that bai (models: {mo_ta_xt}, --version: {dong_ver}){duoi_path}")

    if co_mat_str:
        return co_mat_str
    if loi_cuoi:
        return loi_cuoi
    return ("KHONG_DO_DUOC", "probe agy khong xac dinh")


_RE_SLUG_GITHUB = re.compile(r"github\.com[:/]+([^/]+/[^/\s]+?)(?:\.git)?/*$")


ANTHROPIC_KEY_BIEN = ("TL_ANTHROPIC_API_KEY", "ANTHROPIC_API_KEY")
ANTHROPIC_MODEL_KIEM_SONG = "claude-haiku-5-5"


def _do_anthropic_api(moi_truong: dict[str, str] | None = None, kiem_song: bool = False,
                      mo=urllib.request.urlopen) -> tuple[str, str]:
    """Đo đường Claude API bằng API key cho SCRIPT (`tl llm-khai-niem`, lõi `scripts/tl_core/llm_route.py`), KHÔNG phải
    xác thực của chính Claude Code.

    Key đọc từ `TL_ANTHROPIC_API_KEY` rồi `ANTHROPIC_API_KEY`. Tên riêng `TL_` vì trang sửa
    môi trường cloud báo `ANTHROPIC_API_KEY` "won't be used to authenticate requests"
    (đo 24-11-2026), và Network secrets không lưu được cho host của Anthropic.

    Mặc định KHÔNG gọi mạng: có key ⇒ `CO_CREDENTIAL` (có mặt ≠ dùng được). `--kiem-song`
    gửi MỘT lời gọi Messages nhỏ thật (tốn token rất ít) — chỉ 2xx mới là `DUNG_DUOC`,
    vì nó chứng minh cả key lẫn còn credit. Số dư credit KHÔNG đọc được bằng API key:
    xem Claude Console > Billing. KHÔNG BAO GIỜ đưa giá trị key vào mô tả.
    """
    mt = _env_da_chuan(moi_truong)
    ten = next((b for b in ANTHROPIC_KEY_BIEN if (mt.get(b) or "").strip()), None)
    if ten is None:
        # `THIEU`, không phải `CHUA_XAC_THUC`: đường này TUỲ CHỌN, mà hook phiên in CANH BAO cho
        # mọi `CHUA_XAC_THUC` — để vậy thì mọi phiên không dùng key mang một cảnh báo thường trực,
        # và chốt đỏ thường trực là chốt bị bỏ qua. Key BỊ TỪ CHỐI / HẾT CREDIT mới cảnh báo.
        return ("THIEU", "chua dat " + " / ".join(ANTHROPIC_KEY_BIEN) + " (tuy chon)")
    if not kiem_song:
        return ("CO_CREDENTIAL", f"co key ({ten}) · chua chung minh dung duoc, them --kiem-song")
    goc = (mt.get("ANTHROPIC_BASE_URL") or "https://api.anthropic.com").rstrip("/")
    than = json.dumps({"model": ANTHROPIC_MODEL_KIEM_SONG, "max_tokens": 16,
                       "output_config": {"effort": "low"},
                       "messages": [{"role": "user", "content": "ok"}]}).encode()
    req = urllib.request.Request(goc + "/v1/messages", data=than, method="POST", headers={
        "x-api-key": mt[ten].strip(), "anthropic-version": "2023-06-01",
        "content-type": "application/json"})
    try:
        with mo(req, timeout=30) as r:
            than_tl = json.loads(r.read() or b"null")
            u = than_tl.get("usage") if isinstance(than_tl, dict) else None
            # BẰNG CHỨNG DƯƠNG, không phải 2xx trần (cross-review PR #1503 F8: gateway trả 200 rỗng hoặc
            # `{"status":"ok"}` từng được dán `DUNG_DUOC`). Đòi đúng một Message có usage số nguyên.
            # Từng điều kiện TÁCH RIÊNG để mỗi cái có đột biến canh riêng (cross-review lượt 2 N8: bỏ riêng
            # kiểm `type` mà t162 vẫn xanh; token âm và model khác từng được dán DUNG_DUOC).
            # Lượt 3 M6: đòi đủ khung một Message thật (id, role, content) — object chỉ có type/model/usage 0+0 không
            # chứng minh một lượt gọi đã được phục vụ.
            # Lượt 4 Q4: mỗi trường khung MỘT điều kiện (mỗi cái một đột biến + một mẫu hỏng riêng trong t162), và
            # `content` phải là danh sách KHÁC RỖNG các khối có `type` chuỗi (khối `text` thì `text` là chuỗi) — mảng
            # chứa `null` hay mảng rỗng kèm 0 token đầu ra từng được dán DUNG_DUOC trong khi SDK từ chối.
            la_dict = isinstance(than_tl, dict)
            noi_dung = than_tl.get("content") if la_dict else None
            co_type = la_dict and than_tl.get("type") == "message"
            co_id = la_dict and isinstance(than_tl.get("id"), str) and than_tl["id"].startswith("msg_")
            co_role = la_dict and than_tl.get("role") == "assistant"
            # Lượt 5 R4: probe KHÔNG khai tools ⇒ Message hợp lệ chỉ có khối `text`; khối loại khác (vd `tool_use` thiếu
            # trường bắt buộc) không phải bằng chứng một lượt đã phục vụ.
            co_content = isinstance(noi_dung, list) and len(noi_dung) > 0 and all(
                isinstance(kh, dict) and kh.get("type") == "text"
                and isinstance(kh.get("text"), str) for kh in noi_dung)
            la_message = co_type and co_id and co_role and co_content
            dung_model = isinstance(than_tl, dict) and than_tl.get("model") == ANTHROPIC_MODEL_KIEM_SONG
            # Token đều phải là số nguyên (không bool) và DƯƠNG: một lượt đã phục vụ thì có cả đầu vào lẫn đầu ra
            # (lượt 4 Q4) — điều kiện "> 0" đã bao luôn token âm.
            co_usage = isinstance(u, dict) and all(
                isinstance(u.get(k), int) and not isinstance(u.get(k), bool)
                for k in ("input_tokens", "output_tokens")) and u.get("input_tokens", 0) > 0
            co_dau_ra = isinstance(u, dict) and isinstance(u.get("output_tokens"), int) and u["output_tokens"] > 0
            if not (la_message and dung_model and co_usage and co_dau_ra):
                return ("KHONG_DO_DUOC", f"key ({ten}) · HTTP {r.status} nhung phan hoi KHONG phai Message cua "
                                         f"{ANTHROPIC_MODEL_KIEM_SONG} co usage hop le — khong chung minh duoc "
                                         "(gateway/proxy?)")
            u = u if isinstance(u, dict) else {}
            mdl = than_tl.get("model") if isinstance(than_tl, dict) else None
            return ("DUNG_DUOC", f"key ({ten}) · kiem song HTTP {r.status} (model tra ve {mdl}, "
                                 f"{u.get('input_tokens')}+{u.get('output_tokens')} token) · "
                                 "so du credit: xem Claude Console > Billing")
    except urllib.error.HTTPError as e:
        try:
            than_loi = json.loads(e.read() or b"null")
        except (ValueError, OSError):
            than_loi = None
        loi = than_loi.get("error") if isinstance(than_loi, dict) else None
        loi = loi if isinstance(loi, dict) else {}
        kieu, tb = str(loi.get("type") or ""), str(loi.get("message") or "")
        if e.code == 402 or kieu == "billing_error" or (e.code == 400 and "credit balance" in tb.lower()):
            return ("CHUA_XAC_THUC", f"key ({ten}) · HET CREDIT (HTTP {e.code}) — nap them o Console > Billing")
        if e.code in (401, 403):
            return ("CHUA_XAC_THUC", f"key ({ten}) · bi tu choi HTTP {e.code} ({kieu or 'khong ro'})")
        return ("KHONG_DO_DUOC", f"key ({ten}) · kiem song HTTP {e.code} ({kieu or 'khong ro'})")
    except (urllib.error.URLError, OSError, ValueError) as e:
        return ("KHONG_DO_DUOC", f"key ({ten}) · kiem song khong chay duoc: {type(e).__name__}")


def _do_rest_github(url: str, timeout: float = 6.0, *, token: str | None = None) -> tuple[str, str, bool]:
    """Đo MỘT đường REST. Trả (`mo`|`chan`|`khong_do_duoc`, mô tả, THAO TÁC THÀNH CÔNG).

    Ba giá trị vì có BA câu hỏi khác nhau, và gộp chúng là lỗi đã trả giá: đường
    có thông không · nó hỏng vì ai · và ta có LÀM ĐƯỢC VIỆC không. Một 404 kho
    riêng tư trả lời "thông" cho câu một và "không" cho câu ba.

    DẤU HIỆU PHÂN BIỆT là HEADER `X-GitHub-*`, KHÔNG phải mã trạng thái. Đo
    17-08-2026: `/repos/<kho>` trả 403 **không header GitHub nào**, còn
    `/rate_limit` và `/user` trả 200 **có** header — nghĩa là 403 kia do PROXY tự
    sinh, phản hồi chưa từng tới GitHub. Phân loại bằng mã trạng thái đơn thuần
    sẽ đọc nhầm nó thành "GitHub từ chối ta", rồi người đọc đi tìm quyền token —
    sai hướng hoàn toàn, vì token KHÔNG đổi gì (đo cả có lẫn không: y hệt).

    Một 4xx CÓ header GitHub vẫn là `mo`: đường tới nơi, chỉ là ta không có
    quyền — hai chuyện khác nhau và phải chữa bằng hai cách khác nhau.

    Trạng thái thứ ba `khong_do_duoc` (mạng hỏng, DNS, quá hạn) KHÔNG được gộp
    vào `chan` — đúng doctrine `None ≠ False`.

    NGOẠI LỆ CỦA "phân loại theo header" (#1313): `HTTPError` KHÔNG header GitHub
    mà mã 5xx (`500 <= mã < 600`) ⇒ `khong_do_duoc`, mô tả `loi truyen tai`, KHÔNG
    phải `chan`. Đo 13-11-2026: 502 không header do đường hầm proxy đứt bị in y
    như 403 chặn theo đường dẫn, vài phút sau REST thông lại. Đây là lựa chọn
    chẩn đoán BẢO THỦ (chưa đủ bằng chứng kết luận chặn), không khẳng định chắc
    chắn là lỗi truyền tải. Mọi 2xx/4xx không header (kể cả 407, 429) vẫn `chan`.
    """
    dau = {"Accept": "application/vnd.github+json"}
    # Credential ĐÃ CHUẨN HOÁ phải đi tới ĐÂY. `_doc_moi_truong` loại bản giữ chỗ và
    # ánh xạ `GITHUB_PAT` thật sang `GH_TOKEN`, nhưng sửa xong mà không nối vào chỗ
    # DÙNG thì bản sửa chỉ nằm trong biến trả về: probe vẫn đi bằng chuỗi giữ chỗ, và
    # một kho RIÊNG TƯ sẽ báo `chan` trong khi PAT thật đọc được (P2 PR "#143").
    if token:
        dau["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=dau)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            co_gh = any(k.lower().startswith("x-github") for k in r.headers)
            return ("mo" if co_gh else "chan",
                    f"HTTP {r.status}" + ("" if co_gh else " (KHONG header GitHub -> proxy tu sinh)"),
                    co_gh and 200 <= int(r.status) < 300)
    except urllib.error.HTTPError as e:
        co_gh = any(k.lower().startswith("x-github") for k in e.headers)
        # 4xx CÓ header GitHub = TỚI NƠI nhưng THAO TÁC HỎNG. `mo` đúng cho câu
        # "đường có thông không"; `thanh_cong=False` đúng cho câu "làm được việc
        # không". Gộp hai câu ấy chính là lỗi P1 mà cross-review bắt trên PR "#143".
        if not co_gh and 500 <= e.code < 600:
            # #1313: 5xx KHÔNG header chưa đủ bằng chứng để nói "proxy chặn".
            return ("khong_do_duoc",
                    f"HTTP {e.code} (KHONG header GitHub, 5xx -> loi truyen tai, KHONG DO DUOC)",
                    False)
        return ("mo" if co_gh else "chan",
                f"HTTP {e.code}" + (" (toi GitHub, thieu quyen)" if co_gh
                                    else " (KHONG header GitHub -> proxy tu sinh)"),
                False)
    except Exception as e:                       # mạng/DNS/quá hạn = KHÔNG ĐO ĐƯỢC
        return ("khong_do_duoc", f"{type(e).__name__}", False)


# --- ĐƯỜNG MCP -------------------------------------------------------------------
# VÌ SAO THÊM. `_do_github` đo `git`, `gh`, `rest` — nhưng đường mà kho THẬT SỰ dùng
# hằng ngày (công cụ `mcp__github__*`) thì KHÔNG nằm trong phép đo nào, và launcher
# chưa từng đọc `.mcp.json` (`grep -c mcp` = 0 trước bản này). Docstring của hàm ấy
# LIỆT KÊ "công cụ MCP github CHẠY" như một dữ kiện đã đo — nhưng đó là quan sát
# đóng băng trong chú thích, không phải phép đo chạy mỗi lượt. Đúng lớp bệnh mà chính
# `_do_github` vừa chữa cho `rest` ("có thể bị chặn" không phải phép đo).

_RE_ANSI = re.compile(r"\x1b\[[0-9;]*m")
_RE_STATUS = re.compile(r"^\s*Status:\s*(.+?)\s*$", re.MULTILINE)
# Ký hiệu trang trí ĐO ĐƯỢC: `√` `×` `⏸`. Cắt mọi thứ KHÔNG phải chữ/số ở đầu.
_RE_TRANG_TRI = re.compile(r"^[^0-9a-z]+")
_MCP_KHOE = ("connected",)                  # khớp ĐÚNG BẰNG, không phải tiền tố
_MCP_HONG = ("failed to connect", "pending approval", "not connected",
             "disconnected", "needs authentication")   # khớp TIỀN TỐ (có đuôi chi tiết)


def _env_da_chuan(mt: dict[str, str] | None) -> dict[str, str]:
    """Trả môi trường ĐÃ CHUẨN HOÁ, không bao giờ trả `None`.

    VÌ SAO LÀ HÀM RIÊNG chứ không chép hai dòng như `_do_github`: chép thì đoạn mã
    TRÙNG KHÍT nhau, mà `chay_dot_bien` thay chỗ khớp ĐẦU TIÊN — nên một đột biến nhắm
    `_do_github` sẽ lặng lẽ nhảy sang bản sao đứng trước nó, và ca đích không chết nữa.
    ĐÃ XẢY RA THẬT ở đúng bản vá này: `probe_github_bo_qua_moi_truong_chuan_hoa` (đột
    biến CÓ SẴN của master, canh `t113`) SỐNG SÓT ngay khi khối MCP được chèn vào phía
    trên. Không dòng logic nào sai — chốt chỉ mất răng vì trùng chữ. Tách hàm làm hai
    chỗ khác mặt nhau, nên mỗi đột biến lại nhắm đúng chỗ nó định nhắm.
    """
    if mt is not None:
        return mt
    if _MOI_TRUONG_DA_DOC is not None:
        return _MOI_TRUONG_DA_DOC
    return _doc_moi_truong()[0]


def _doc_mcp_json(ws: str | None, *, kem_headers: bool = False):
    """`.mcp.json` của DỰ ÁN có khai server `github` không, khai bằng TÊN NÀO, ở URL NÀO.

    Đây là phép đo CÓ MẶT, không phải DÙNG ĐƯỢC — và nói thẳng như vậy ở chỗ dùng.
    Nhưng nó phân biệt được "chưa khai server" (đo được, hỏng thật, chữa được) với
    "đã khai, chưa ai chứng minh nó chạy".

    Mặc định trả `(có_khai, mô_tả, tên_nguyên_văn, url)` để giữ hợp đồng của
    `doctor`. Khi ``kem_headers=True``, trả thêm phần tử thứ năm từ CHÍNH ảnh JSON
    đã dùng để chọn URL; caller HTTP nhờ đó không phải đọc lại tệp rồi ghép hai ảnh.

    `url` LÀ THỨ RIÊNG, và `có_khai` KHÔNG phụ thuộc nó. Hai câu hỏi khác nhau:
    `mcp-cli` chỉ cần TÊN (nó hỏi CLI), `mcp-endpoint` mới cần URL. Gộp lại thì một
    `.mcp.json` khai server kiểu `stdio` (không có `url`, hoàn toàn hợp lệ) sẽ bị
    tuyên là "chưa khai server" — sai, và sai ở phía làm người đọc đi chữa nhầm chỗ.
    URL hỏng/thiếu ⇒ `url is None`, và bên đo endpoint tự khai `khong_do_duoc`.
    """
    # NÓI RÕ ĐỌC Ở GỐC NÀO. `doctor` chạy ngoài repo thì `ws` là None và ta lùi về gốc
    # của chính launcher — hợp lý, nhưng im lặng thì người đọc tưởng đang xem kho họ
    # vừa trỏ tới. Đo một CÂY KHÁC cây người ta hỏi mà không khai là đúng lớp lỗi đã
    # đốt cả buổi ở `refs/pull/*/merge`.
    if ws:
        goc, nguon = Path(ws), "workspace"
    else:
        goc, nguon = Path(__file__).resolve().parents[2], "goc cua launcher (khong co workspace)"
    tep = goc / ".mcp.json"
    rong = (None,) if kem_headers else ()
    if not tep.is_file():
        return (False, f"khong thay .mcp.json o {goc} [{nguon}]", None, None) + rong
    try:
        d = json.loads(tep.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return (False, f".mcp.json [{nguon}] khong doc/parse duoc: {type(e).__name__}", None, None) + rong
    # KIỂM KIỂU BA TẦNG. JSON hợp lệ vẫn có thể sai lược đồ, và mỗi tầng là một
    # finding RIÊNG của cross-review: gốc là mảng ⇒ `d.get` ném AttributeError; bảng
    # server là mảng ⇒ vòng lặp duyệt PHẦN TỬ chứ không duyệt KHOÁ; giá trị của khoá
    # `github` là `null`/chuỗi ⇒ vẫn được tuyên là "đã khai". Cùng một hình dạng lỗi
    # tụt xuống sau mỗi tầng — nên kiểm hết một lượt thay vì vá dần theo báo cáo.
    if not isinstance(d, dict):
        return (False, f".mcp.json [{nguon}] khong phai object o goc (la {type(d).__name__})", None, None) + rong
    # PHÂN BIỆT "KHÔNG CÓ KHOÁ" VỚI "CÓ KHOÁ MÀ GIÁ TRỊ HỎNG": `or` nuốt mọi giá trị
    # FALSY nên `{"mcpServers": null, "servers": {...}}` lặng lẽ rơi sang trường dự
    # phòng rồi tuyên là đã khai — một trường CHÍNH sai kiểu bị trường DỰ PHÒNG che.
    for khoa in ("mcpServers", "servers"):
        if khoa in d:
            srv = d[khoa]
            break
    else:
        return (False, f".mcp.json [{nguon}] khong co khoa `mcpServers` lan `servers`", None, None) + rong
    if not isinstance(srv, dict):
        return (False, f".mcp.json [{nguon}] khoa `{khoa}` khong phai object (la {type(srv).__name__})", None, None) + rong
    # KHỚP CHÍNH XÁC sau chuẩn hoá hoa/thường, KHÔNG khớp chuỗi con: `not-github-backup`
    # từng được tính là "đã khai server github". Danh sách CHO PHÉP, không phải đoán
    # xem còn bao nhiêu cách viết.
    ten = [k for k in srv if k.casefold() == "github"]
    if not ten:
        return (False, (f".mcp.json [{nguon}] KHONG khai server ten dung bang `github` "
                        f"(co: {', '.join(srv) or 'khong co server nao'})"), None, None) + rong
    # NHIỀU TÊN CÙNG KHỚP ⇒ TỪ CHỐI, không chọn theo thứ tự khai báo. `claude mcp get`
    # coi `github` và `GitHub` là HAI server khác nhau (đo được: nó gợi ý "Did you
    # mean"), nên chọn `ten[0]` làm server được đo phụ thuộc THỨ TỰ KHOÁ trong JSON —
    # hai tệp cùng tập server mà đảo thứ tự sẽ cho hai nhãn khác nhau. Một phép đo bất
    # định thì không phải phép đo.
    if len(ten) > 1:
        return (False, (f".mcp.json [{nguon}] khai {len(ten)} server cung khop `github` sau "
                        f"chuan hoa hoa/thuong ({', '.join(sorted(ten))}) — MO HO, khong biet "
                        f"do cai nao; `claude mcp get` coi chung la hai server khac nhau"), None, None) + rong
    xau = [k for k in ten if not isinstance(srv[k], dict)]
    if xau:
        return (False, (f".mcp.json [{nguon}] khai `{', '.join(xau)}` nhung gia tri khong "
                        f"phai object (la {', '.join(type(srv[k]).__name__ for k in xau)})"), None, None) + rong
    # TRẢ TÊN NGUYÊN VĂN, không trả chuỗi dựng sẵn: `claude mcp get` PHÂN BIỆT HOA
    # THƯỜNG — khai `GitHub` rồi hỏi `mcp get github` thì CLI đáp `No MCP server named
    # "github". Did you mean "GitHub"?` và VẪN `rc=0`. Hai nơi phải dùng CÙNG một tên.
    # URL: lấy nếu có, KHÔNG bắt buộc. `str.strip()` trước khi trả để một giá trị
    # toàn khoảng trắng không đi tiếp thành "đã có URL".
    url = srv[ten[0]].get("url")
    url = url.strip() if isinstance(url, str) and url.strip() else None
    # KHONG noi suy `url` NGUYEN VAN vao mo ta. Finding R3 cua luot review 3: mot
    # `.mcp.json` khai `https://user:GOCSPX-abc@host/mcp` lam mo ta CHUA bi mat. Hien
    # caller duy nhat (`_do_github`) vut chuoi nay o nhanh duong nen chua lo ra ngoai —
    # nhung bat bien viet ngay trong `_do_mcp_endpoint` la "KHONG mot nhanh nao duoc mang
    # DU LIEU LAY TU url", va mot ham ben canh dung chuan khac la khau sung da nap dan:
    # them mot caller, hoac ai in truong nay vao JSON cua `doctor`, la lo ngay.
    # Chi in scheme + host — du de nguoi doc biet no tro DI DAU ma khong cho duoc bi mat.
    if url:
        try:
            _p = urllib.parse.urlsplit(url)
            _noi = f"{_p.scheme}://{_p.hostname}" if _p.hostname else "(url khong co ten may)"
        except ValueError:
            _noi = "(url khong phan tich duoc)"
        _duoi = f" @ {_noi}"
    else:
        _duoi = " (khong khai `url`)"
    kq = (True, f".mcp.json [{nguon}] khai server: {ten[0]}" + _duoi, ten[0], url)
    if not kem_headers:
        return kq
    muc = srv[ten[0]]
    headers = muc["headers"] if "headers" in muc else {}
    if not isinstance(headers, dict):
        return (False, f".mcp.json [{nguon}] headers cua `{ten[0]}` khong phai object",
                None, None, None)
    return kq + (headers,)


def _suc_khoe_mcp_github(ten: str = "github",
                         moi_truong: dict[str, str] | None = None) -> tuple[str, str]:
    """Hỏi `claude mcp get <tên>` xem server đang ở trạng thái nào.

    VÌ SAO DÙNG `get` CHỨ KHÔNG `list` — chữa ở TẦNG, không vá thêm biểu thức. Ba bản
    trước đều bổ dòng tóm tắt của `list` bằng dấu phân cách, và cả ba đều sai:
      · dò chuỗi con cả dòng   -> `Disconnected` thành "khoẻ"
      · `rpartition(" - ")`    -> `Connected - 3 tools` thành "hỏng"
      · tiền tố `connected`    -> `Connected (stale)` thành "khoẻ"
    Đo thật mới thấy dòng `list` KHÔNG THỂ bổ đúng, vì phần đứng TRƯỚC dấu phân cách
    là câu lệnh của server, mà câu lệnh chứa được bất cứ thứ gì:

        broken: /nonexistent/binary  - × Failed to connect — ENOENT: ...

    `claude mcp get` trả TRƯỜNG CÓ NHÃN (`Status:`) nên hết phải đoán ranh giới.

    BA TRẠNG THÁI ĐO ĐƯỢC (dựng server MCP thật trong HOME tạm, không đụng config
    người dùng): `√ Connected` · `× Failed to connect` · `⏸ Pending approval`.

    MẶC ĐỊNH LÀ `khong_do_duoc`, KHÔNG phải `hong`: ép mọi chuỗi vào nhị phân tốt/xấu
    chính là cỗ máy sinh ra cả ba lỗi trên. Chỉ chuỗi ĐÃ ĐO mới được phân loại.

    PHẠM VI — phải khai kẻo lại khai rộng hơn thứ đo được. `mcp get` đọc trạng thái
    DUYỆT SERVER `.mcp.json` CHO DỰ ÁN NÀY theo con mắt CLI — tức thứ mà một tiến
    trình `claude` MỚI SINH sẽ gặp — chứ KHÔNG phải công cụ của phiên đang chạy. Hai
    thứ lệch nhau được: đo được `Pending approval` trong khi phiên vẫn gọi
    `mcp__github__*` bình thường (cross-review đo độc lập, xác nhận). Với `launcher.py`
    thì đó ĐÚNG là câu hỏi cần — việc của nó là SINH agent bằng CLI.

    Trả (`khoe` | `hong` | `khong_do_duoc`, chi tiết).
    """
    if not shutil.which("claude"):
        return ("khong_do_duoc", "khong co `claude` de hoi `mcp get`")
    # CHUAN HOA NGAY TAI DAY, khong tin call-site. `subprocess.run(env=None)` KE THUA
    # `os.environ` THO — tuc dung bien GIU CHO ma `_doc_moi_truong` vua loai, dung lop
    # P2 mà #143 đã vá một lần. Bản trước để mặc định `None` đi thẳng xuống, và
    # cross-review lượt 7 hạ đúng nó: đường sản xuất hiện thời có chuẩn hoá trước khi
    # gọi, nên chưa tái phát — nhưng chốt phải bảo vệ HỢP ĐỒNG, không dựa vào việc mọi
    # call-site đều nhớ. Gọi thẳng `_suc_khoe_mcp_github()` theo mặc định là đủ để môi
    # trường thô lọt xuống.
    moi_truong = _env_da_chuan(moi_truong)
    try:
        r = _chay_probe_nhu_shell(["claude", "mcp", "get", ten], capture_output=True, text=True,
                           encoding="utf-8", errors="replace",
                           env=moi_truong, stdin=subprocess.DEVNULL,
                           timeout=PROBE_TIMEOUT_GIAY)
    except (OSError, subprocess.SubprocessError) as e:
        return ("khong_do_duoc", f"`claude mcp get {ten}` khong chay duoc: {type(e).__name__}")
    # LẤY `Status:` ĐẦU TIÊN — lựa chọn CÓ TẢI TRỌNG, không phải tình cờ. Đo được:
    # nội dung do `.mcp.json` kiểm soát CHÈN ĐƯỢC một dòng `Status:` thứ hai (đặt args
    # của server thành chuỗi có xuống dòng ⇒ `grep -c "Status:"` = 2). Bản giả nằm SAU
    # bản thật vì CLI in `Status` trước mọi trường có giá trị do người dùng đặt, và
    # thứ in trước nó (tên server, `Scope:`) thì tên phải casefold ra `github` nên
    # không chứa được xuống dòng. Cross-review dựng lại độc lập và xác nhận.
    kq = _RE_STATUS.search(_RE_ANSI.sub("", r.stdout or ""))
    if not kq:
        return ("khong_do_duoc",
                f"`claude mcp get {ten}` khong in truong `Status:` (rc={r.returncode}) — "
                f"CHU Y rc=0 KHONG co nghia la tim thay: CLI tra rc=0 ca khi bao "
                f'"No MCP server named"')
    tho = kq.group(1)
    chuan = " ".join(_RE_TRANG_TRI.sub("", tho.casefold()).split())
    if chuan in _MCP_KHOE:
        return ("khoe", f"Status: {tho}")
    if chuan.startswith(_MCP_HONG):
        return ("hong", f"Status: {tho}")
    return ("khong_do_duoc", f"trang thai LA, chua tung do: Status: {tho}")


# --- ĐẦU KIA CỦA DÂY MCP ----------------------------------------------------------
# VÌ SAO THÊM (PLAT-M4, #194). Khối trên đo `.mcp.json` + `claude mcp get`, tức CẢ HAI
# đều hỏi phía CLI — DÂY NỐI. Không bước nào chạm tới đầu kia. Đo được: `claude mcp get
# github` trả `Pending approval` trong khi POST `initialize` thẳng tới chính URL ấy trả
# HTTP 200 kèm header GitHub đầy đủ. Một phiên web/điện thoại đọc `mcp=khong` rồi kết
# luận "GitHub bị chặn" và dừng — ĐÃ XẢY RA, mất trọn một lượt — trong khi đường vẫn
# thông. Hai câu hỏi khác nhau thì phải là HAI trường, đúng phép tách mà `_do_github` đã
# làm cho `rest` (`rest-chung` / `rest-kho`).

_MCP_GIAO_THUC = "2025-06-18"


def _do_mcp_endpoint(url: str | None, *, token: str | None = None,
                     timeout: float = PROBE_TIMEOUT_GIAY) -> tuple[str, str, bool]:
    """Một lượt `initialize` JSON-RPC tới endpoint MCP. Trả (`mo`|`chan`|`khong_do_duoc`,
    mô tả, THAO TÁC THÀNH CÔNG).

    PHẠM VI — khai trước kẻo lại tuyên rộng hơn thứ đo được. Nó chứng minh **endpoint
    TRẢ LỜI và token được nhận**; nó KHÔNG chứng minh phiên nào đó gọi được
    `mcp__github__*`, cũng không chứng minh đọc được kho này. Vì vậy `mcp-endpoint`
    CỐ Ý đứng ngoài `LAM_DUOC_VIEC` — cùng hạng `rest-chung`, không cùng hạng
    `rest-kho`. Kho đã ba lần đếm SỰ CÓ MẶT của một đường thay vì KHẢ NĂNG của nó
    (`shutil.which("gh")` · `rest-chung` · `gh auth status`); đây là chỗ thứ tư dễ tái
    phạm nhất.

    `initialize` là HANDSHAKE: không tạo, không sửa, không xoá gì phía máy chủ. Một
    lượt, **không auto-retry** — `doctor` là phép ĐO, không phải nỗ lực kết nối; retry
    làm số đo nhoè và làm một lượt `doctor` dài gấp đôi khi mạng hỏng.

    DẤU HIỆU PHÂN LOẠI LÀ HEADER `X-GitHub-*`, KHÔNG phải mã trạng thái — cùng tiêu chí
    `_do_rest_github` đã trả giá để có: 403 KHÔNG header là proxy tự sinh (phản hồi chưa
    từng tới GitHub), còn 4xx CÓ header là tới nơi nhưng thiếu quyền. Hai chuyện ấy chữa
    bằng hai cách khác hẳn nhau.

    NGOẠI LỆ (#1313), cùng quy tắc với `_do_rest_github`: `HTTPError` KHÔNG header GitHub
    mà mã 5xx (`500 <= mã < 600`) ⇒ `khong_do_duoc`, mô tả `loi truyen tai` — chưa đủ
    bằng chứng để kết luận proxy chặn. 2xx/4xx không header vẫn `chan`.
    """
    # KHÔNG CÓ URL / URL KHÔNG PHẢI HTTP ⇒ CHƯA ĐO ĐƯỢC, không phải HỎNG. Server kiểu
    # `stdio` không có `url` là khai hợp lệ; gọi nó là "hỏng" thì đẩy người đọc đi chữa
    # một thứ không gãy. Và `urlopen` nhận cả `file://` — một `.mcp.json` trỏ `file:///`
    # sẽ biến probe mạng thành lượt ĐỌC ĐĨA, nên chặn theo danh sách CHO PHÉP.
    if not url:
        return ("khong_do_duoc", "`.mcp.json` khong khai `url` cho server nay "
                                 "(server kieu stdio thi dieu do la BINH THUONG)", False)
    # KHOP TIEN TO CHUOI KHONG PHAI PHAN TICH URL — bai hoc PLAT-M4 luot 1 (P2).
    # `https://user:SECRET@host/mcp` qua duoc `startswith`, roi bi mat di NGUYEN VAN vao
    # `req.full_url` VA `req.host`. Nen phan tich CAU TRUC, va bat `userinfo` TRUOC scheme.
    #
    # VA MOT NUA THU HAI, do luot review 2/2 tim ra: doi thu tu THOI VAN CHUA DU.
    # Nhanh `userinfo` chi bat duoc URL PHAN TICH DUOC thanh userinfo. URL MEO —
    # `http:///user:S@h`, `javascript:user:S@h`, `http ://user:S@h`, `http://?u=user:S@h` —
    # khong co `username`/`password`, nen chung roi xuong nhanh scheme/hostname, va hai
    # nhanh ay tung noi suy `{url!r}`: KHONG probe nua nhung VAN lam lo bi mat qua MO TA.
    # Cung HINH DANG voi chinh finding goc, chi doi duong ra.
    # ⇒ LUAT O DAY: KHONG mot nhanh TU CHOI nao duoc mang DU LIEU LAY TU `url`. Ke ca
    # `scheme`: `urlsplit("GOCSPX-abc:x")` cho scheme `gocspx-abc`, tuc chinh bi mat.
    # Chan doan mat do CHINH XAC va duoc lai mot bao dam CAU TRUC — doi ay la co y.
    try:
        p_ep = urllib.parse.urlsplit(str(url))
        chu_ep, may_ep = p_ep.scheme.lower(), p_ep.hostname
        ai_ep = (p_ep.username, p_ep.password)
        # `.port` PHAI duoc doc TRONG `try` nay. Ly do la mot finding cua luot review 3
        # (R1): `urlsplit` chi gan `username`/`password` khi co dau `@`, nen mot bi mat
        # dat o VI TRI PORT — `https://host:GOCSPX-abc/mcp` — di qua het ba chot duoi
        # (khong userinfo, scheme https, co hostname) roi vao thang `Request`.
        # Runtime that KHONG lo: `http.client` nem `InvalidURL` truoc khi mo socket. Nhung
        # do la chot cua NGUOI KHAC, khong phai chot cua ta — cung ho voi bai hoc "cong
        # khong noi doi, no VANG MAT". `.port` la property ném `ValueError` voi port phi
        # so, nen doc no o day la du: ca dong roi vao nhanh `khong_do_duoc` ngay ben duoi,
        # va khong nhanh nao mang du lieu tu `url` ra.
        _ = p_ep.port
    except ValueError as e:
        # Ten LOP ngoai le la tap dong, khong lay tu `url`.
        return ("khong_do_duoc", f"`url` khong phan tich duoc ({type(e).__name__})", False)
    if ai_ep != (None, None):
        return ("khong_do_duoc", "`url` nhung credential trong userinfo — TU CHOI, KHONG "
                                 "probe (bi mat se di vao URL va header Host)", False)
    if chu_ep not in ("http", "https"):
        return ("khong_do_duoc", "`url` khong phai http(s) — scheme ngoai danh sach cho "
                                 "phep (KHONG in `url` ra day: no co the dang cho bi mat)",
                False)
    if not may_ep:
        return ("khong_do_duoc", "`url` khong co ten may (KHONG in `url` ra day: no co the "
                                 "dang cho bi mat)", False)
    dau = {"Content-Type": "application/json",
           "Accept": "application/json, text/event-stream"}
    if token:
        dau["Authorization"] = f"Bearer {token}"
    than = json.dumps({
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": _MCP_GIAO_THUC, "capabilities": {},
                   "clientInfo": {"name": "tra-luat-launcher-doctor", "version": VERSION}},
    }).encode("utf-8")
    req = urllib.request.Request(url, data=than, headers=dau, method="POST")
    # MÔ TẢ KHÔNG BAO GIỜ CHỞ TOKEN. Không nội suy `dau`, không in `req.headers`, và
    # cũng không in thân phản hồi — máy chủ đầu kia quyết định thân ấy, và đã có tiền lệ
    # một chuỗi trong thân bị đọc thành trạng thái.
    # TÊN BIẾN `*_ep` LÀ CÓ CHỦ ĐÍCH (xem chú thích ở nhánh `except` cuối): trùng chữ với
    # `_do_rest_github` thì mọi mẫu đột biến viết cho ĐƯỜNG NÀY sẽ vá nhầm sang đường kia.
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            co_gh_ep = any(k.lower().startswith("x-github") for k in r.headers)
            ma_ep = int(r.status)
            ghi_chu_ep = "" if co_gh_ep else " (KHONG header GitHub -> proxy tu sinh)"
            return (("mo" if co_gh_ep else "chan"), f"HTTP {ma_ep}{ghi_chu_ep}",
                    co_gh_ep and 200 <= ma_ep < 300)
    except urllib.error.HTTPError as e:
        co_gh_ep = any(k.lower().startswith("x-github") for k in e.headers)
        vi_sao_ep = (" (toi GitHub, thieu quyen)" if co_gh_ep
                     else " (KHONG header GitHub -> proxy tu sinh)")
        # #1313, viết KHÁC CHỮ với nhánh cùng nghĩa của `_do_rest_github` (xem `t117`).
        if 500 <= e.code < 600 and not co_gh_ep:
            mo_ta_5xx_ep = f"HTTP {e.code} (5xx, KHONG header GitHub -> loi truyen tai, KHONG DO DUOC)"
            return ("khong_do_duoc", mo_ta_5xx_ep, False)
        # 4xx/5xx: tới nơi hay không thì THAO TÁC vẫn hỏng — hai câu hỏi, hai giá trị.
        return (("mo" if co_gh_ep else "chan"), f"HTTP {e.code}{vi_sao_ep}", False)
    except Exception as e:                       # mạng/DNS/quá hạn = KHÔNG ĐO ĐƯỢC
        # VIẾT KHÁC CHỮ với `_do_rest_github` LÀ CÓ CHỦ ĐÍCH, không phải ngẫu nhiên:
        # `t117` đòi mỗi mẫu đột biến khớp ĐÚNG MỘT chỗ, nên một dòng mới trùng chữ với
        # dòng mà một mutant đang nhắm sẽ tước răng của mutant đó (nó vá nhầm chỗ). Đã
        # ĐỎ thật ở lượt đầu của PLAT-M4 với đúng hai mẫu `rest_*`.
        return ("khong_do_duoc", f"{type(e).__name__} khi POST initialize", False)


def _nhan_duong(ok) -> str:
    """Kết xuất BA trạng thái của một đường: mở · hỏng · CHƯA ĐO ĐƯỢC.

    Bản trước ghi `'OK' if ok else 'khong'`, tức ép mọi thứ vào nhị phân — nên một
    đường KHÔNG ĐO ĐƯỢC hiện ra y hệt một đường ĐÃ ĐO VÀ HỎNG. Đó chính là chỗ
    `None != False` mà kho đã ghi sổ, và nó đắt đúng ở đây: người đọc thấy `mcp=khong`
    sẽ đi chữa server, trong khi sự thật có thể là "máy này không có `claude` để hỏi".

    CÒN MỘT CHỖ CÙNG BỆNH, khai ra để không ai tưởng đã quét hết: nhánh `rest-kho`
    khi không đọc được slug origin tự mô tả là `KHONG DO DUOC` nhưng vẫn đẩy cờ
    `False`. Sửa nó là thay đổi RIÊNG (nó đổi ngữ nghĩa một đường đang tính vào
    `LAM_DUOC_VIEC`), nên bản này KHÔNG đụng — chỉ ghi ra.
    """
    return "chua-do-duoc" if ok is None else ("OK" if ok else "khong")


def _do_github(ws: str | None, moi_truong: dict[str, str] | None = None) -> tuple[str, str]:
    """Đo GitHub theo BA ĐƯỜNG ĐỘC LẬP, vì chúng hỏng độc lập với nhau.

    Đo được 15-08-2026 trong container remote:

      git đẩy/kéo HTTPS   CHẠY  (credential qua $GIT_CONFIG_KEY_*)
      công cụ MCP github  CHẠY  (đăng comment, đọc issue — dùng suốt ngày)
      REST api.github.com CHẶN  403 do PROXY, kèm nguyên văn "GitHub access is not
                                enabled for this session" — KHÔNG phải lỗi của
                                GitHub, KHÔNG phải thiếu token: `GITHUB_PAT` thật
                                cũng 403, mà `/user` lại 200. Chính sách theo
                                ĐƯỜNG DẪN, không theo danh tính.
      gh CLI              KHONG cai

    Vì vậy "gọi GitHub không được" là KẾT LUẬN SAI ở container này: hai trong bốn
    đường vẫn mở. Hàm này trả về ĐƯỜNG NÀO mở, để không ai kết luận theo đường hỏng.
    """
    # LÙI VỀ BẢN ĐÃ CHUẨN HOÁ, KHÔNG VỀ `os.environ` THÔ (P2 review "#143").
    # `_MOI_TRUONG_DA_DOC` chỉ được đặt trong `lenh_doctor`; mọi đường gọi khác
    # (bảng `KHA_NANG` từ lệnh khác, hoặc gọi trực tiếp) sẽ truyền `None`, và lùi
    # về `os.environ` là lùi về ĐÚNG bản giữ chỗ mà `_doc_moi_truong` vừa loại.
    # Sửa một chỗ rồi để đường lùi mang lại cái sai thì chưa sửa.
    if moi_truong is None:
        moi_truong = _MOI_TRUONG_DA_DOC
    if moi_truong is None:
        moi_truong, _ = _doc_moi_truong()
    mt = moi_truong
    tok = mt.get("GH_TOKEN") or None
    duong = []
    if ws:
        rc, out, _ = _git(ws, "ls-remote", "--heads", "origin", "HEAD")
        duong.append(("git", rc == 0, "day/keo HTTPS" if rc == 0 else f"rc={rc}"))
    # `gh` CÓ MẶT không chứng minh gì — `gh auth status` mới hỏi đúng câu "đã đăng nhập
    # chưa" (nó thoát 1 khi có vấn đề xác thực). Bản trước đếm `shutil.which("gh")` là
    # một ĐƯỜNG MỞ, nên ngoài repo thì chỉ cần CÀI `gh` là `any(...)` thành True và
    # GitHub được gắn `DUNG_DUOC` mà không có lấy một đường đã xác thực nào.
    if shutil.which("gh"):
        try:
            pg = _chay_probe_nhu_shell(["gh", "auth", "status"], capture_output=True, text=True,
                                encoding="utf-8", errors="replace",
                                env=mt, stdin=subprocess.DEVNULL, timeout=20)
            duong.append(("gh-cli", pg.returncode == 0,
                          "da xac thuc" if pg.returncode == 0 else f"CHUA xac thuc (rc={pg.returncode})"))
        except (OSError, subprocess.SubprocessError) as e:
            duong.append(("gh-cli", False, f"khong chay duoc: {type(e).__name__}"))
    else:
        duong.append(("gh-cli", False, "chua cai"))

    # --- REST: ĐO, KHÔNG ĐOÁN.
    # Bản trước NỐI THÊM câu "REST truc tiep co the bi proxy chan (403)" vào MỌI kết
    # quả, vô điều kiện. "Có thể" không phải phép đo, và câu ấy đúng/sai tuỳ nền —
    # nó chỉ là ghi chú của một lần quan sát bị đóng băng thành khẳng định. Tệ hơn:
    # docstring khai "đo theo các đường độc lập" trong khi hàm chỉ đo `git` và `gh`,
    # tức PHẠM VI TUYÊN BỐ lớn hơn phạm vi ĐO ĐƯỢC — đúng lỗi kho đã ghi sổ.
    #
    # Hai đường REST cố ý khác nhau, vì chính SỰ KHÁC NHAU giữa chúng mới là kết luận:
    #   · `/rate_limit` — đường proxy CHO PHÉP
    #   · `/repos/<kho>` — đường VIỆC THẬT (đọc PR, issue, nội dung kho)
    # Đo 17-08-2026: đường một `mo`, đường hai `chan`. Nên câu đúng KHÔNG phải
    # "REST bị chặn" mà là "REST bị chặn ĐÚNG CHỖ làm việc", và đó mới là điều đáng
    # nói với người đọc.
    tt_chung, mt_chung, _ = _do_rest_github("https://api.github.com/rate_limit", token=tok)
    # CHẨN ĐOÁN, KHÔNG TÍNH vào kết luận "dùng được" — xem `_tinh_kha_dung` dưới.
    duong.append(("rest-chung", tt_chung == "mo", mt_chung))
    slug = None
    tt_kho = None            # #1313: `None` = `rest-kho` CHƯA ĐO (không đọc được slug)
    if ws:
        rc_u, url_o, _ = _git(ws, "remote", "get-url", "origin")
        if rc_u == 0:
            k = _RE_SLUG_GITHUB.search((url_o or "").strip())
            slug = k.group(1) if k else None
    if slug:
        tt_kho, mt_kho, ok_kho = _do_rest_github(
            f"https://api.github.com/repos/{slug}", token=tok)
        # `ok` ở đây là THAO TÁC THÀNH CÔNG, không phải "đường thông". Một 404 kho
        # riêng tư vẫn là `mo` (tới GitHub) nhưng KHÔNG làm được việc.
        duong.append(("rest-kho", ok_kho, mt_kho if ok_kho else f"{mt_kho} [{tt_kho}]"))
    else:
        # `None` chứ KHÔNG `False`: không đọc được slug là CHƯA ĐO ĐƯỢC, và chi tiết
        # đã tự khai thế — để cờ `False` thì `_nhan_duong` in `rest-kho=khong`, tức
        # nhãn nói NGƯỢC với chi tiết ngay cạnh nó. Người vá bản hoà từng lấy cớ "đổi
        # nó là đổi ngữ nghĩa một đường đang tính vào LAM_DUOC_VIEC" để không sửa;
        # cross-review lượt 7 bác đúng: `any(...)` coi `None` và `False` NHƯ NHAU nên
        # kết luận khả dụng KHÔNG đổi — cái cớ ấy quá rộng, và món nợ là có thật.
        duong.append(("rest-kho", None, "khong doc duoc slug origin -> KHONG DO DUOC"))

    # `gh` mà "đã xác thực" TRONG KHI `rest-kho` bị chặn là bẫy, không phải tin vui:
    # `gh auth status` hỏi `/user` (đường được phép, 200) nên nó tự nhận đăng nhập,
    # rồi MỌI lệnh việc thật (`gh pr view`, `gh api repos/...`) ăn 403. Một công cụ
    # qua được phép tự kiểm mà không làm nổi việc thì tệ hơn công cụ vắng mặt —
    # cùng họ `codex login status`. Nói thẳng ra đây thay vì để người đọc tự vấp.
    # `gh` LÀM ĐƯỢC VIỆC hay không phải đo bằng MỘT THAO TÁC MỨC KHO, không bằng
    # `gh auth status`. Chính phiên này đo được `auth status` hỏi `/user` — đường
    # proxy CHO PHÉP — nên nó xanh trong khi mọi lệnh việc thật 403. Đếm nó là
    # "đường mở" là lần THỨ BA cùng một hình dạng trong kho: trước là
    # `shutil.which("gh")`, rồi `rest-chung`, giờ tới `gh auth status`. Ba lần thì
    # sai nằm ở ĐỊNH NGHĨA, không ở từng bản vá — nên "làm được việc" từ đây neo
    # vào một thao tác kho ĐÃ THÀNH CÔNG, không neo vào probe.
    if shutil.which("gh") and slug:
        try:
            pk = _chay_probe_nhu_shell(["gh", "api", f"repos/{slug}", "--jq", ".full_name"],
                                capture_output=True, text=True,
                                encoding="utf-8", errors="replace", env=mt,
                                stdin=subprocess.DEVNULL, timeout=PROBE_TIMEOUT_GIAY)
            duong.append(("gh-kho", pk.returncode == 0 and bool((pk.stdout or "").strip()),
                          "doc duoc kho" if pk.returncode == 0 else f"rc={pk.returncode}"))
        except (OSError, subprocess.SubprocessError) as e:
            duong.append(("gh-kho", False, type(e).__name__))
    elif shutil.which("gh"):
        duong.append(("gh-kho", False, "khong doc duoc slug origin"))

    # --- MCP: ĐƯỜNG KHO THẬT SỰ DÙNG, và tới bản này mới ĐO thay vì khai trong chú thích.
    # Hai bước tách bạch, vì chúng hỏng khác nhau và chữa khác nhau:
    #   `.mcp.json` chưa khai server  -> phiên agent KHÔNG có công cụ nào, bất kể máy có gì
    #   đã khai nhưng CLI báo xấu     -> hỏng THẬT, chữa được (`claude` rồi duyệt)
    canh_ep = ""
    co_khai, mt_mcp, ten_mcp, url_mcp = _doc_mcp_json(ws)
    if not co_khai:
        duong.append(("mcp-cli", False, mt_mcp))
        # KHÔNG suy "endpoint hỏng" từ "chưa khai server": ta không biết URL nào để hỏi.
        # Đó là CHƯA ĐO ĐƯỢC, và nhãn phải nói đúng thế.
        duong.append(("mcp-endpoint", None, "khong biet URL — .mcp.json chua khai server"))
    else:
        tt_mcp, mt_khoe = _suc_khoe_mcp_github(ten_mcp or "github", mt)
        # BA TRẠNG THÁI, và `khong_do_duoc` PHẢI đọc ra khác `hong` ở phần mô tả — cờ
        # bool không chở nổi `None != False`, nên chữ phải chở.
        # `None` cho "chưa đo được" — KHÔNG phải `False`. Xem chỗ kết xuất bên dưới.
        duong.append(("mcp-cli", None if tt_mcp == "khong_do_duoc" else tt_mcp == "khoe", mt_khoe))
        # ĐẦU KIA CỦA DÂY. Tách hẳn khỏi `mcp-cli` vì hai đường này HỎNG ĐỘC LẬP: CLI
        # chưa duyệt server mà endpoint vẫn trả 200 là ca ĐÃ ĐO ĐƯỢC, không phải giả định.
        tt_ep, mt_ep, ok_ep = _do_mcp_endpoint(url_mcp, token=tok)
        co_ep = None if tt_ep == "khong_do_duoc" else (tt_ep == "mo" and ok_ep)
        duong.append(("mcp-endpoint", co_ep, mt_ep))
        # LÝ DO PHẢI ĐI RA TỚI NGƯỜI ĐỌC, không chỉ nằm trong hàm. ĐO ĐƯỢC ngay ở lượt
        # đầu của PLAT-M4: chuỗi tóm tắt chỉ nối `ten=nhan`, nên 401 CÓ header GitHub
        # (endpoint sống, token sai) và 403 KHÔNG header (proxy chặn) in ra Y HỆT nhau
        # — `mcp-endpoint=khong`. Phân loại đúng ở trong mà kết xuất gộp ở ngoài thì
        # người đọc vẫn đi chữa nhầm chỗ, tức packet này chỉ chữa được nửa đường. Nối
        # thêm mô tả khi cờ KHÔNG phải `True`, đúng khuôn `canh` mà `gh` đã dùng dưới
        # đây; đường xanh thì không thêm chữ, để dòng thường vẫn ngắn.
        if co_ep is not True:
            canh_ep = f" · mcp-endpoint: {mt_ep}"

    gh_ok = next((ok for t, ok, _ in duong if t == "gh-cli"), False)
    # #1313: chỉ nói "bị chặn" khi `rest-kho` ĐÃ ĐO và trạng thái là `chan`. Suy từ cờ
    # `ok` là gộp 404 có header, lỗi mạng, 5xx và "không đọc được slug" vào chữ "chặn".
    kho_chan = tt_kho == "chan"
    canh = " · gh BAO da xac thuc nhung duong kho bi chan -> dung lam duong viec" \
        if (gh_ok and kho_chan) else ""
    # CHỈ ĐƯỜNG LÀM ĐƯỢC VIỆC mới được tính vào `DUNG_DUOC`.
    #
    # `rest-chung` (`/rate_limit`) MỞ trên container này, nhưng nó không đọc nổi một
    # PR nào — đưa nó vào `any(...)` là dán nhãn "GitHub dùng được" cho một phiên
    # không làm nổi việc gì với GitHub. `t103` bắt đúng lỗi này khi tôi vừa thêm
    # đường ấy, và nó là ĐÚNG MỘT lớp với lỗi cũ mà chính `t103` sinh ra để chặn:
    # bản trước đếm `shutil.which("gh")` là một đường mở. Hai lần, hai cái tên khác
    # nhau, cùng một sai lầm — đếm SỰ CÓ MẶT của một đường thay vì KHẢ NĂNG của nó.
    # `gh-cli` ĐÃ BỊ LOẠI khỏi tập này (P1 cross-review PR "#143"): nó chỉ chứng
    # minh ĐÃ XÁC THỰC, không chứng minh làm được việc. `gh-kho` mới là thao tác thật.
    # `mcp-cli` VÀ `mcp-endpoint` CỐ Ý KHÔNG có mặt ở đây, và đây là chỗ dễ thêm nhầm
    # nhất. `mcp-endpoint` mới cám dỗ hơn cả — nó CÓ chạm tới máy chủ thật — nhưng một
    # lượt `initialize` chỉ chứng minh endpoint TRẢ LỜI, y hệt `rate_limit` chứng minh
    # REST trả lời mà không đọc nổi một PR nào. Phép đo MCP hỏi
    # CLI xem server đã được duyệt chưa — nó chứng minh một tiến trình `claude` MỚI
    # SINH sẽ thấy gì, KHÔNG chứng minh phiên nào đó gọi được `mcp__github__*`. Đưa
    # nó vào tập này là lặp đúng lớp lỗi mà chính tập này sinh ra để chặn (đếm SỰ CÓ
    # MẶT của một đường thay vì KHẢ NĂNG của nó — đã ba lần: `which("gh")`,
    # `rest-chung`, `gh auth status`). Bằng chứng đường cuối cùng cho MCP là PHIÊN gọi
    # được `mcp__github__get_me`, và không tiến trình con nào cấp được bằng chứng ấy.
    LAM_DUOC_VIEC = {"git", "gh-kho", "rest-kho"}
    return (("DUNG_DUOC" if any(ok for t, ok, _ in duong if t in LAM_DUOC_VIEC)
             else "CHUA_XAC_THUC"),
            " · ".join(f"{t}={_nhan_duong(ok)}" for t, ok, _ in duong) + canh + canh_ep)


_RE_NANG_LUC_HOOK = re.compile(r"^#\s*hook-nang-luc:\s*(.+)$", re.MULTILINE)
_RE_NANG_LUC_LAUNCHER = re.compile(r"^#\s*launcher-nang-luc:\s*(.+)$", re.MULTILINE)


def _nang_luc_hook(noi_dung: str) -> set:
    """Đọc tập tên năng lực hook khai trong `# hook-nang-luc: …`.

    Hook CŨ không có dòng này ⇒ trả tập RỖNG ⇒ thiếu MỌI năng lực của master. Đó đúng
    là điều cần nói về một nhánh packet rẽ từ base cũ, và là lý do không cần đánh số
    phiên bản: vắng mặt tự nó đã mang đủ nghĩa.
    """
    ra = set()
    for m in _RE_NANG_LUC_HOOK.finditer(noi_dung):
        ra.update(t for t in m.group(1).split() if t)
    return ra


def _do_hook_cu(ws: str | None) -> tuple[str, str]:
    """Hook phiên đang checkout có CŨ HƠN bản trên nhánh chính không?

    ĐÂY LÀ NGUYÊN NHÂN GỐC CỦA SỰ CỐ 15-08-2026, và nó không phải chuyện xác thực.

    `.claude/hooks/session-start.sh` trên `master` ĐÃ khôi phục `CODEX_AUTH_JSON`
    từ 14-08-2026, có bốn chốt viết cẩn thận, và `docs/GOI_AGENT_DA_NEN.md` mô tả
    đúng như vậy. Nhưng phiên hôm đó đứng trên NHÁNH PACKET, rẽ từ `base_sha` CŨ
    HƠN commit ấy — nên hook thật sự chạy là bản cũ, KHÔNG có khối khôi phục. Kết
    quả: `codex login status` nói `Not logged in`, tài liệu nói "hook lo rồi", và
    hai câu đó cùng đúng.

    `.claude/skills/work-packet/SKILL.md` cảnh báo sẵn: "`base_sha` thường cũ hơn
    công cụ trên nhánh chính, nên cây làm việc của packet có thể thiếu cả bộ dựng
    công cụ lẫn hook phiên". Cảnh báo bằng CHỮ không chặn được ai — nên nay đo bằng
    MÁY: so băm hook đang có với hook trên `origin/master`.

    ĐO THEO NĂNG LỰC, KHÔNG THEO BĂM TOÀN TỆP. Bản trước so `sha256` cả tệp và
    cross-review bác đúng: sửa một dấu phẩy trong chú thích cũng làm chốt đỏ, mà chốt
    đỏ vì lý do vô hại là chốt sẽ bị bỏ qua. Câu hỏi đúng không phải "hai tệp có khác
    nhau không" mà là **"bản đang chạy có THIẾU thứ gì không"**.

    Cũng KHÔNG dùng quan hệ tổ tiên commit — reviewer nêu thẳng và đúng: chính nhánh
    packet CŨ mới là thứ cần cảnh báo, mà nó LÀ tổ tiên hợp lệ của master. Tổ tiên tính
    không phân biệt được "cũ nhưng đủ" với "cũ và thiếu".

    Hợp đồng là dòng `# hook-nang-luc: <tên> <tên> …` trong chính hook. So TẬP TÊN:
    thiếu tên nào so với master thì báo đúng tên đó. Hook có THÊM năng lực so với master
    (nhánh mới hơn) KHÔNG phải lỗi.

    KHÔNG gọi mạng. `git show` đọc ref đã fetch; chưa có ref thì nói KHONG_DO_DUOC
    chứ không đoán — một chốt không đo được phải nói là không đo được.
    """
    if not ws:
        return ("KHONG_DO_DUOC", "khong xac dinh duoc workspace")
    duong = Path(ws) / ".claude" / "hooks" / "session-start.sh"
    if not duong.exists():
        return ("CHUA_XAC_THUC", "cay nay KHONG co .claude/hooks/session-start.sh")
    rc, ra, _ = _git(ws, "show", "origin/master:.claude/hooks/session-start.sh")
    if rc != 0 or not ra:
        return ("KHONG_DO_DUOC",
                "chua co origin/master trong cay nay — `git fetch origin master` roi do lai")
    cua_master = _nang_luc_hook(ra)
    if not cua_master:
        # Master chưa khai năng lực nào ⇒ không có gì để so. Nói thẳng là không đo
        # được, đừng tụt về so băm: tụt về sẽ dựng lại đúng cái chốt vừa bị bác.
        return ("KHONG_DO_DUOC",
                "hook tren origin/master chua co dong `# hook-nang-luc:` de doi chieu")
    dang_co = _nang_luc_hook(duong.read_text(encoding="utf-8", errors="replace"))
    thieu = sorted(cua_master - dang_co)
    if not thieu:
        them = sorted(dang_co - cua_master)
        return ("DUNG_DUOC", "du nang luc so voi master"
                + (f" (+{','.join(them)} moi hon)" if them else ""))
    return ("CHUA_XAC_THUC",
            f"hook dang checkout THIEU nang luc: {', '.join(thieu)} — nhanh nay ra tu "
            f"base cu hon; lay hook tu master truoc khi ket luan ve moi truong")


def _nang_luc_launcher(noi_dung: str) -> set:
    """Đọc tập tên năng lực launcher khai trong `# launcher-nang-luc: …`."""
    ra = set()
    for m in _RE_NANG_LUC_LAUNCHER.finditer(noi_dung):
        ra.update(t for t in m.group(1).split() if t)
    return ra


def _do_launcher_cu(ws: str | None) -> tuple[str, str]:
    """Chính `launcher.py` ĐANG CHẠY có cũ hơn bản trên nhánh chính không?

    Cùng lớp với `hook-phien`, và đã trả giá RIÊNG một lần (16-08-2026): một phiên chạy
    `launcher.py` từ cây đang checkout NHÁNH PACKET để gọi reviewer. Bản vá thêm
    `thoi_luong_giay`/`stdout_byte`/`stderr_byte` vào sổ vừa land trên master nhưng KHÔNG
    có trên nhánh ấy, nên sổ lượt chạy thiếu cả ba trường mà không báo gì. Người vận hành
    phải tự trừ `bat_dau_utc` với `ket_thuc_utc` mới phát hiện — đúng việc mà bản vá sinh
    ra để khỏi phải làm.

    Đo TỆP ĐANG CHẠY (`__file__`), không đo tệp trong workspace: hai thứ đó có thể khác
    nhau, và thứ quyết định hành vi là cái đang chạy. Đây cũng là khác biệt so với
    `hook-phien` — hook thì cây quyết định, launcher thì lời gọi quyết định.

    KHÔNG gọi mạng: `git show` đọc ref đã fetch. Chưa có ref thì nói KHONG_DO_DUOC chứ
    không đoán.
    """
    if not ws:
        return ("KHONG_DO_DUOC", "khong xac dinh duoc workspace")
    rc, ra, _ = _git(ws, "show", "origin/master:.claude/dev/launcher.py")
    if rc != 0 or not ra:
        return ("KHONG_DO_DUOC",
                "chua co origin/master trong cay nay — `git fetch origin master` roi do lai")
    cua_master = _nang_luc_launcher(ra)
    if not cua_master:
        return ("KHONG_DO_DUOC",
                "launcher tren origin/master chua co dong `# launcher-nang-luc:` de doi chieu")
    try:
        dang_chay = Path(__file__).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        return ("KHONG_DO_DUOC", f"khong doc duoc chinh tep dang chay: {e}")
    dang_co = _nang_luc_launcher(dang_chay)
    thieu = sorted(cua_master - dang_co)
    if not thieu:
        them = sorted(dang_co - cua_master)
        return ("DUNG_DUOC", "du nang luc so voi master"
                + (f" (+{','.join(them)} moi hon)" if them else ""))
    return ("CHUA_XAC_THUC",
            f"launcher DANG CHAY thieu nang luc: {', '.join(thieu)} — ban nay ra tu base "
            f"cu hon master; ket qua/so luot chay co the THIEU TRUONG ma khong bao gi")


# --- M3: DẤU VẾT HOOK ĐÃ CHẠY ----------------------------------------------------
_CAC_DUONG_VET_HOOK = (Path(".claude/.packet_state/session-start.ran"), Path(".tl_state/session-start.ran"))
_HAN_DAU_VET_HOOK_GIAY = 12 * 3600


def _do_hook_da_chay(ws: str | None, bay_gio: float | None = None) -> tuple[str, str]:
    """Hook phiên đã CHẠY chưa (M3) — đo bằng dấu vết, VÀ đo cả ĐỘ TƯƠI của dấu vết."""
    if not ws:
        return ("KHONG_DO_DUOC", "khong xac dinh duoc workspace")
    duong = Path(ws) / ".claude" / "hooks" / "session-start.sh"
    if not duong.exists():
        return ("KHONG_DO_DUOC", "cay nay KHONG co .claude/hooks/session-start.sh")
    goc = Path(ws)
    bay_gio = time.time() if bay_gio is None else bay_gio
    for rel in _CAC_DUONG_VET_HOOK:
        tep = goc / rel
        if not tep.is_file():
            continue
        try:
            noi_dung = tep.read_text(encoding="utf-8", errors="replace").strip()
            tuoi = bay_gio - tep.stat().st_mtime
        except OSError as e:
            return ("KHONG_DO_DUOC", f"co dau vet {rel.as_posix()} nhung khong doc duoc: {e}")
        if tuoi > _HAN_DAU_VET_HOOK_GIAY:
            gio = int(tuoi // 3600)
            return ("KHONG_DO_DUOC", f"KHÔNG ĐO ĐƯỢC — dau vet {rel.as_posix()} CU {gio}h (> {_HAN_DAU_VET_HOOK_GIAY // 3600}h, ghi luc {noi_dung or '?'}): no chung minh hook TUNG chay, khong chung minh hook chay cho phien nay")
        truong = noi_dung.split()
        nhanh = " [bo qua theo thiet ke tren may cuc bo]" if len(truong) > 1 and truong[1] == "cuc_bo" else ""
        return ("DA_CHAY", f"ĐÃ CHẠY (dấu vết: {rel.as_posix()}" + (f" lúc {noi_dung}{nhanh})" if noi_dung else ")"))
    return ("CHUA_CHAY", "CHƯA CHẠY — hook chua chay lan nao trong cay nay (chua co dau vet)")


# --- M2: ĐO HAI BIẾN UTF-8 -------------------------------------------------------
def _do_bien_utf8(moi_truong: dict[str, str] | None = None) -> dict:
    """Đo hai biến môi trường UTF-8 (M2). Cảnh báo khi thiếu PYTHONUTF8 hoặc PYTHONIOENCODING."""
    mt = _env_da_chuan(moi_truong)
    u8, enc = mt.get("PYTHONUTF8"), mt.get("PYTHONIOENCODING")
    import locale
    try:
        ma_nen = locale.getpreferredencoding(False).lower()
    except Exception:
        ma_nen = "unknown"
    thieu = [f"PYTHONUTF8={u8 or '<chua dat>'}" for _ in [1] if u8 != "1"]
    if not enc or enc.lower() != "utf-8":
        thieu.append(f"PYTHONIOENCODING={enc or '<chua dat>'}")
    canh_bao = ((f"chua dat du hai bien UTF-8 ({', '.join(thieu)}) — nen dat PYTHONUTF8=1 va PYTHONIOENCODING=utf-8 de tranh loi doc ma charmap/cp1258 tren Windows") if thieu else None)
    return {"PYTHONUTF8": u8, "PYTHONIOENCODING": enc, "ma_nen": ma_nen,
            "nen_la_utf8": ma_nen in ("utf-8", "utf_8"), "canh_bao": canh_bao}


# --- M5: ĐO ĐƯỜNG DẪN KHO -------------------------------------------------------
def _kiem_tra_duong_dan_kho(ws: str | None) -> tuple[bool, str]:
    """Đo đường dẫn kho (M5): có dấu cách hoặc ký tự ngoài ASCII thì nêu ra."""
    if not ws:
        return False, ""
    duong = str(Path(ws).resolve())
    co_dau_cach = " " in duong
    co_ngoai_ascii = any(ord(c) > 127 for c in duong)
    if co_dau_cach or co_ngoai_ascii:
        loai = "dau cach va ky tu ngoai ASCII" if co_dau_cach and co_ngoai_ascii else "dau cach" if co_dau_cach else "ky tu ngoai ASCII"
        return True, f"duong dan kho chua {loai} ('{duong}'): 6 ca da biet se do (lop B: t35-t40 trong lease_publish_test)"
    return False, ""


def _do_codex_kem_bang_chung(kiem_song: bool = False) -> tuple[str, str, bool]:
    """`_do_codex` + cờ "lời gọi thật đã ĐẠT trong CHÍNH lượt đo này".

    Giữ `_do_codex` trả 2 phần tử (các ca test và người gọi cũ unpack đúng hai); phép
    đo trong `KHA_NANG` thì trả ba để tầng gom phân biệt `SAP_HET_HAN` đã kiểm sống
    với `SAP_HET_HAN` chỉ là lời khai offline.
    """
    bc: list = []
    tt, mo_ta = _do_codex(kiem_song, bang_chung_song=bc)
    return tt, mo_ta, bool(bc)


KHA_NANG = [
    {"ten": "codex", "do": lambda ws, ks=False: _do_codex_kem_bang_chung(ks),
     "vi_sao": "reviewer cross-provider (§8) — executor claude thi reviewer PHAI la codex",
     "khac_phuc": "launcher.py chuan-bi   (hoac: codex login --device-auth)"},
    {"ten": "claude", "do": lambda ws, ks=False: _do_claude(),
     "vi_sao": "executor va phien dieu phoi",
     "khac_phuc": "dat ANTHROPIC_API_KEY / dang nhap lai claude"},
    {"ten": "github", "do": lambda ws, ks=False: _do_github(ws, _MOI_TRUONG_DA_DOC),
     "vi_sao": "dang handoff/verdict, doc issue, day nhanh",
     "khac_phuc": "khai server `github` trong .mcp.json; neu `claude mcp get github` bao "
                  "Pending approval thi chay `claude` roi duyet; git + MCP la duong cua kho"},
    {"ten": "launcher-phien", "do": lambda ws, ks=False: _do_launcher_cu(ws),
     "vi_sao": "launcher dang chay cu hon master = so luot chay THIEU truong ma khong bao",
     "khac_phuc": "chay launcher tu cay da merge master, hoac merge master vao nhanh nay"},
    {"ten": "hook-phien", "do": lambda ws, ks=False: _do_hook_cu(ws),
     "vi_sao": "hook cu hon master = thieu chot ma master da co (nguyen nhan goc 15-08)",
     "khac_phuc": "git show origin/master:.claude/hooks/session-start.sh > <tep>  "
                  "roi chay no; hoac merge master vao nhanh nay"},
    {"ten": "hook-da-chay", "do": lambda ws, ks=False: _do_hook_da_chay(ws),
     "vi_sao": "hook phien da thuc su CHAY chua (M3) — do bang dau vet de lai, tach khoi hook-phien",
     "khac_phuc": "chay .claude/hooks/session-start.sh de thiet lap moi truong"},
    {"ten": "openai-llm", "do": lambda ws, ks=False: _do_openai_llm(_MOI_TRUONG_DA_DOC, ks),
     "vi_sao": "provider openai_api qua execution_surface llm_cli (§4, §5 ops/OPENAI_LLM_PROVIDER.md)",
     "khac_phuc": "pip install llm && export OPENAI_API_KEY=... (hoac llm keys set openai)"},
    {"ten": "agy-thu-tu", "do": lambda ws, ks=False: _do_agy_thu_tu(_MOI_TRUONG_DA_DOC),
     "vi_sao": "thu tu chon duong agy", "khac_phuc": "kiem tra TL_AGY_ORDER va tep thu tu agy"},
    {"ten": "antigravity", "do": lambda ws, ks=False: _do_antigravity(_MOI_TRUONG_DA_DOC),
     "vi_sao": "provider google_antigravity qua execution_surface antigravity (AG-T0-01B)",
     "khac_phuc": "cai agy CLI va chay `agy` (mo TUI de dang nhap)"},
    {"ten": "anthropic-api", "do": lambda ws, ks=False: _do_anthropic_api(_MOI_TRUONG_DA_DOC, ks),
     "vi_sao": "duong api cua `tl llm-khai-niem` (script goi Claude bang API key, khong phai Claude Code)",
     "khac_phuc": "them TL_ANTHROPIC_API_KEY vao bien moi truong cua environment (KHONG dung Network "
                  "secrets), mo phien moi; het credit: Claude Console > Billing"},
    {"ten": "antigravity-api", "do": lambda ws, ks, han: _do_agy_bo_sung(_MOI_TRUONG_DA_DOC, ks, han, True),
     "vi_sao": "API Gemini", "khac_phuc": "kiem tra cau hinh API Gemini"},
    {"ten": "agy-han-muc", "do": lambda ws, ks, han: _do_agy_bo_sung(_MOI_TRUONG_DA_DOC, ks, han, False),
     "vi_sao": "han muc dang nhap Google", "khac_phuc": "kiem tra han muc Gemini Models"},
]


def lenh_moi_truong(a) -> int:
    q = quet_bien_moi_truong()
    if a.json:
        print(json.dumps(q, ensure_ascii=False, indent=2))
        return MA_OK
    print(f"BIEN MOI TRUONG khop mau: {q['so_bien']}  "
          f"(chi in TEN · DO DAI · VAN TAY — KHONG bao gio in gia tri)")
    for b in q["bien"]:
        canh = "  <-- NGHI GIU CHO (trung gia tri voi bien khac)" if b["nghi_giu_cho"] else ""
        print(f"  {b['ten']:<40} {b['do_dai']:>6} ky tu  {b['nhom']:<8}{canh}")
    if q["nhom_trung_gia_tri"]:
        print("\nNHOM TRUNG GIA TRI — gan nhu chac chan la chuoi giu cho:")
        for ten_nhom, ds in q["nhom_trung_gia_tri"].items():
            print(f"  {ten_nhom}  {len(ds)} bien: {', '.join(ds)}")
        print("  DA DAT != DUNG DUOC. Dung ket luan tu mot bien co mat.")
    return MA_OK


def lenh_chuan_bi(a) -> int:
    ket = chuan_bi_xac_thuc(that_su=not a.thu_khan)
    if not ket:
        print("chuan-bi: khong co bien nao can dung ra dia (hien chi codex can)")
        return MA_OK
    xau = 0
    for k in ket:
        if k["ok"]:
            print(f"  ok    {k['ten']:<8} {k['cach']} -> {k['duong_dan']}")
        else:
            xau += 1
            print(f"  HONG  {k['ten']:<8} {k['cach']}", file=sys.stderr)
    return MA_CHUA_XAC_THUC if xau else MA_OK


# Nhãn DUY NHẤT được tính là ĐÃ CHỨNG MINH khả dụng. Danh sách TRẮNG, cố ý:
# thêm nhãn mới mà quên cập nhật ở đây thì nó rơi vào "chưa chứng minh" — sai về
# phía AN TOÀN. Danh sách ĐEN thì ngược lại, nhãn mới lọt thẳng thành "khả dụng",
# và đó đúng là cách `CO_CREDENTIAL` lọt qua ở lượt trước.
#
# `SAP_HET_HAN` KHÔNG có trong đây: nếu không chạy `--kiem-song` thì nó cũng chỉ là
# `CO_CREDENTIAL` kèm cảnh báo, và hạn lấy từ JWT KHÔNG xác thực chữ ký — lời khai đó
# đủ để HẠ nhãn (fail-closed), không đủ để NÂNG.
DA_CHUNG_MINH_KHA_DUNG = frozenset({"DUNG_DUOC"})

# Nhãn "còn dùng được" mà CHỈ được tính là đã chứng minh khi phép đo báo một lời gọi
# thật ĐẠT ngay trong lượt này (kênh thứ ba của `do`). Cũng là danh sách TRẮNG.
# Đo 07-11-2026: `doctor --kiem-song` in `kiem song: rc=0 ... (VAN dung duoc)` cho codex
# mà phần KET LUAN vẫn xếp codex vào "CHUA CHUNG MINH KHA DUNG (chua ai goi that)" —
# tự mâu thuẫn trong cùng một màn hình, và `ok_kha_dung` sai theo chiều fail-closed.
DA_CHUNG_MINH_KHI_KIEM_SONG = frozenset({"SAP_HET_HAN"})


def _ma_doctor(thieu_bat_buoc, chua_xac_thuc, doi_kha_dung: bool,
               chua_chung_minh=()) -> int:
    """Mã thoát của `doctor`. Thiếu công cụ BẮT BUỘC luôn là 12.

    CHƯA XÁC THỰC chỉ thành mã 13 khi phía gọi ĐÒI (`--doi-kha-dung`). Mặc định
    vẫn 0, và đây là quyết định có lý do chứ không phải nhân nhượng:

    `doctor` là chốt "môi trường có đủ đồ nghề không", và nhiều phiên hợp lệ KHÔNG
    cần gọi agent nào — bắt chúng đỏ vì `codex` chưa đăng nhập là chặn nhầm. Nguy
    hơn: mục `hook-phien` đỏ trên gần như MỌI nhánh packet (nhánh rẽ từ base_sha cũ),
    nên để nó vào mã thoát mặc định thì hook phiên sẽ đỏ thường trực, và một chốt
    đỏ thường trực là chốt bị bỏ qua.

    Bản trước của tôi trả 13 vô điều kiện và làm đỏ `t53_doctor_bao_du_khi_du` —
    ca đó ghim đúng hợp đồng cũ. Nới hợp đồng của một lệnh đã có người gọi thì phải
    nới bằng CỜ, không nới ngầm.

    Thông tin vẫn LUÔN được in ra, kể cả khi mã thoát là 0 — biết là một chuyện,
    chặn là chuyện khác.
    """
    if thieu_bat_buoc:
        return MA_THIEU_CONG_CU
    # `--doi-kha-dung` FAIL-CLOSED: phía gọi đòi "khả dụng" thì "chưa chứng minh được"
    # phải chặn y như "đo được là hỏng". Chỉ mặc định (không có cờ) mới rộng lượng.
    if (chua_xac_thuc or chua_chung_minh) and doi_kha_dung:
        return MA_CHUA_XAC_THUC
    return MA_OK


# wp802 (Q2/Q3) — "BỊ CHE": bản TÊN TRẦN hỏng mà bản khác chạy được. Đo 17-10-2026: `doctor`
# rc=0 trỏ bản TỐT trong khi `rg --version` gõ trong shell rc=1. Chỉ công cụ agent gõ trần:
# KHÔNG `bash` (đầu PATH Windows là WSL), KHÔNG `python` (đã dò ba tên).
_AP_DUNG_BI_CHE = frozenset({"rg", "git"})


def lenh_doctor(a) -> int:
    _chuan_bi_va_bo_snapshot()
    # ĐỌC MÔI TRƯỜNG TRƯỚC MỌI PHÉP HỎI CÔNG CỤ — thứ tự này là nội dung, không
    # phải nếp code: kết luận "công cụ không dùng được" chỉ có nghĩa khi đã biết
    # nó xác thực bằng đường nào (bài học 15-08-2026).
    moi_truong, moi_truong_cong_khai = _doc_moi_truong()
    moi_truong_goc = moi_truong
    global _MOI_TRUONG_DA_DOC, _AGY_PHIEN_BAN_DA_DO, _AGY_NGUON_HOME_DA_DO
    _MOI_TRUONG_DA_DOC = moi_truong
    _XAC_THUC_DA_DO.clear()        # lượt mới, bằng chứng mới — không đọc ảnh chụp cũ
    # `_XAC_THUC_ENV_BAM` cố ý KHÔNG xoá ở đây: nó chỉ là khoá so cho bảng trên, xoá thêm sẽ che việc quên xoá bảng
    # bằng chứng và làm đột biến `doctor_khong_xoa_bang_xac_thuc_luot_truoc` sống (đo 23-12-2026).
    _AGY_PHIEN_BAN_DA_DO = None
    _AGY_NGUON_HOME_DA_DO = None
    he = platform.system()
    ket = []
    thieu_bat_buoc = []
    chua_do_bat_buoc = []          # bắt buộc nhưng HẾT NGÂN SÁCH trước khi đo tới
    # Trần tổng cho cả vòng đo: `doctor` là thứ người ta chạy KHI đã nghi ngờ môi
    # trường, nên nó không được phép treo — mỗi probe có hạn riêng, và cả lượt có
    # hạn chung.
    het_han = time.monotonic() + _tran_doctor()
    for c in CONG_CU:
        moi_truong = _env_agy_sub(moi_truong_goc) if c["ten"] == "agy" else moi_truong_goc
        chan_agy = False
        agy_chan_ly_do = ""
        agy_nguon_home = None
        if c["ten"] == "agy":
            _kn_agy = _kiem_nguon_agy_doctor(moi_truong_goc)
            agy_nguon_home = _kn_agy["nguon_home"]
            _AGY_NGUON_HOME_DA_DO = agy_nguon_home
            if _kn_agy["chan"]:
                chan_agy = True
                agy_chan_ly_do = _kn_agy["ly_do"]
        thay = None
        co_mat_nhung_hong = None
        het_ngan_sach = None
        qua_han_probe = None
        xac_thuc_ok = None
        loi_xac_thuc = None
        xac_thuc_chua_do = None
        hong_dau = None            # bản TÊN TRẦN (shell gọi) đo được là hỏng
        ung_vien = [] if chan_agy else _cac_duong_dan(c, moi_truong)
        # Bản tên trần giải ĐỘC LẬP rồi đặt LÊN ĐẦU — đo nó trước mọi bản dự phòng.
        tran = (_ten_tran_giai_ra(c["ung_vien"][0], moi_truong)
                if c["ten"] in _AP_DUNG_BI_CHE else None)
        if tran:
            ung_vien = [(c["ung_vien"][0], tran)] + [
                x for x in ung_vien
                if os.path.normcase(os.path.abspath(x[1])) != os.path.normcase(os.path.abspath(tran))]
        for ten_uv, d in ung_vien:
            con_lai = het_han - time.monotonic()
            if con_lai <= 0:
                # HẾT NGÂN SÁCH KHÔNG PHẢI "CÔNG CỤ HỎNG" — trạng thái thứ ba.
                # Bản trước ghi nó vào `co_mat_nhung_khong_chay_duoc`, tức dán đúng
                # cái nhãn sai mà đợt này đi sửa: người đọc sẽ đi cài lại một công cụ
                # chưa hề được đo. `None ≠ False`, và "chưa đo" ≠ "đo được là hỏng".
                het_ngan_sach = {"goi_bang": ten_uv, "duong_dan": d,
                                 "ly_do": "doctor het ngan sach truoc khi do toi day"}
                break
            chay_duoc, pb, qua_han = _phien_ban(d, env=moi_truong,
                                                timeout=min(PROBE_TIMEOUT_GIAY, con_lai))
            if not chay_duoc and qua_han:
                # v1.3.0 (#185 + phép đo 12→0) — nguồn chớp của `t53`; vá tất định.
                # Đo được (ops/NO_KY_THUAT.md): `doctor` thoát 12 rồi 0, cùng lệnh,
                # cùng máy, cách nhau hai phút — vì MỘT lượt `--version` hết hạn
                # dưới churn tiến trình bị đếm là THIẾU. Quá hạn phụ thuộc đồng hồ
                # tường nên mọi cách đếm nó là THIẾU đều không tất định. Hai lớp vá:
                #   1. retry MỘT lượt với hạn GẤP ĐÔI (chớp đã đo là khởi động nguội
                #      dưới tải — lặp cùng hạn là tung lại đồng xu, không phải đo lại);
                #   2. vẫn quá hạn ⇒ "CHƯA ĐO ĐƯỢC" (`chua_do_duoc`/`chua_do_bat_buoc`),
                #      KHÔNG rơi vào `thieu_bat_buoc` — cùng doctrine với nhánh hết
                #      ngân sách ngay trên: `None ≠ False`.
                # Hỏng THẬT (rc != 0, OSError, không in gì) vẫn là THIẾU như cũ —
                # nhánh này chỉ tách QUA_HAN, không nới cho công cụ hỏng.
                con_lai = het_han - time.monotonic()
                if con_lai > 0:
                    chay_duoc, pb2, qua_han = _phien_ban(
                        d, env=moi_truong,
                        timeout=min(2 * PROBE_TIMEOUT_GIAY, con_lai))
                    # Retry ĐẠT thì phien_ban là của lượt 2 — giữ thông điệp lỗi
                    # lượt 1 làm "phiên bản" là chép nhầm bệnh án vào tên thuốc
                    # (t130 bắt được đúng lỗi này ở bản nháp đầu).
                    pb = pb2 if chay_duoc else f"luot 1: {pb} · luot 2: {pb2}"
            if chay_duoc:
                thay = {"goi_bang": ten_uv, "duong_dan": d, "phien_ban": pb}
                break
            if qua_han:
                qua_han_probe = {"goi_bang": ten_uv, "duong_dan": d,
                                 "ly_do": f"probe --version QUA HAN, chua do duoc: {pb}"}
                continue
            co_mat_nhung_hong = {"goi_bang": ten_uv,
                                 "duong_dan": d, "loi": pb}
            if tran and d == tran:
                hong_dau = co_mat_nhung_hong
        # Quá hạn ở bản tên trần KHÔNG tính: chưa đo được không phải hỏng (`None ≠ False`).
        bi_che = None
        if thay is not None and hong_dau is not None:     # `tran` chỉ có trong phạm vi
            hd = hong_dau or {}
            bi_che = {"trang_thai": "BI_CHE", "ban_hong": hd.get("duong_dan"),
                      "loi": hd.get("loi"), "ban_tot": thay["duong_dan"],
                      "cach_chua": (f"dua thu muc {os.path.dirname(thay['duong_dan'])} len "
                                    f"TRUOC trong PATH, hoac go ban hong "
                                    f"{hd.get('duong_dan')}")}
        if thay is not None and c.get("xac_thuc") and not chan_agy:
            con_lai = het_han - time.monotonic()
            if con_lai <= 0:
                # Cũng vậy: chưa đo được auth thì để `None`, đừng khai là SAI.
                xac_thuc_ok, loi_xac_thuc = None, "doctor het ngan sach"
                xac_thuc_chua_do = loi_xac_thuc
            else:
                xac_thuc_ok, loi_xac_thuc, xt_qua_han, xt_dau_ra = _xac_thuc_kem_dau_ra(
                    thay["duong_dan"], c["xac_thuc"], env=moi_truong,
                    timeout=min(PROBE_TIMEOUT_GIAY, con_lai))
                xt_mo_ta_cuoi = loi_xac_thuc   # mô tả của LƯỢT CUỐI, không ghép chuỗi retry
                if not xac_thuc_ok and xt_qua_han:
                    # ĐƯỜNG CHỚP THỨ HAI của `t53`, cùng cơ chế với probe `--version`
                    # ngay trên: probe auth cũng gọi CLI chậm, quá hạn từng rơi thẳng
                    # vào `xac_thuc_ok is False` ⇒ `thieu_bat_buoc` ⇒ thoát 12.
                    # Cùng hai lớp vá: retry hạn gấp đôi, rồi mới nhận là CHƯA ĐO ĐƯỢC.
                    con_lai = het_han - time.monotonic()
                    if con_lai > 0:
                        xac_thuc_ok, loi_2, xt_qua_han, xt_dau_ra = _xac_thuc_kem_dau_ra(
                            thay["duong_dan"], c["xac_thuc"], env=moi_truong,
                            timeout=min(2 * PROBE_TIMEOUT_GIAY, con_lai))
                        xt_mo_ta_cuoi = loi_2
                        if not xac_thuc_ok:
                            loi_xac_thuc = f"luot 1: {loi_xac_thuc} · luot 2: {loi_2}"
                    if not xac_thuc_ok and xt_qua_han:
                        # `None ≠ False`: quá hạn cả hai lượt là CHƯA ĐO ĐƯỢC,
                        # không phải "xác thực sai".
                        xac_thuc_ok = None
                        xac_thuc_chua_do = f"probe xac thuc QUA HAN, chua do duoc: {loi_xac_thuc}"
                        loi_xac_thuc = xac_thuc_chua_do
                # GHI LẠI KẾT QUẢ CUỐI (sau retry) cho khối `KHA_NANG` đọc — probe auth
                # chạy MỘT lần mỗi lượt `doctor`, xem chú thích ở `_XAC_THUC_DA_DO`.
                # Quá hạn cả hai lượt cũng ghi (ok=False, qua_han=True): phép đo sau
                # phải thấy "CHƯA ĐO ĐƯỢC" chứ không được tự chạy thêm lần ba.
                _XAC_THUC_DA_DO[(thay["duong_dan"], tuple(c["xac_thuc"]))] = (
                    xac_thuc_ok is True, xt_mo_ta_cuoi, bool(xt_qua_han), xt_dau_ra)
                _XAC_THUC_ENV_BAM[(thay["duong_dan"], tuple(c["xac_thuc"]))] = _bam_env_agy(moi_truong)
        elif chan_agy:
            xac_thuc_ok = None
            loi_xac_thuc = agy_chan_ly_do
            xac_thuc_chua_do = agy_chan_ly_do
        cai = c["cai"].get(he) or c["cai"].get("*") or ""
        bb = _bat_buoc(c, moi_truong)
        muc = {"ten": c["ten"], "bat_buoc": bb, "co": thay is not None,
               "vi_sao": c["vi_sao"], "lenh_cai": cai, **(thay or {})}
        if not isinstance(c["bat_buoc"], bool):
            # In CẢ bản khai lẫn bản đã giải: người đọc phải thấy con số này do
            # NỀN quyết, kẻo lại tưởng bảng tự mâu thuẫn giữa hai máy.
            muc["bat_buoc_khai"] = dict(c["bat_buoc"])
        if c.get("xac_thuc"):
            muc["xac_thuc_ok"] = xac_thuc_ok
            # Ghi lý do cho CẢ `False` (đo được là sai) LẪN `None` có lý do (chưa đo
            # được vì hết ngân sách/quá hạn) — JSON của lượt hỏng là thứ đã hụt HAI
            # lần khi săn flake này, đừng để nó câm thêm lần nữa.
            if xac_thuc_ok is not True and loi_xac_thuc:
                muc["loi_xac_thuc"] = loi_xac_thuc
        if thay is None and co_mat_nhung_hong:
            muc["co_mat_nhung_khong_chay_duoc"] = co_mat_nhung_hong
        if bi_che:            # `co` GIỮ True: công cụ CÓ cài, chỉ bản tên trần hỏng
            muc["trang_thai"] = "BI_CHE"
            muc["bi_che"] = bi_che
        if thay is None and het_ngan_sach:
            muc["chua_do_duoc"] = het_ngan_sach
        if thay is None and qua_han_probe:
            muc["chua_do_duoc"] = qua_han_probe
        if c["ten"] == "agy":
            if thay is not None:
                _AGY_PHIEN_BAN_DA_DO = thay.get("phien_ban")
            if agy_nguon_home is not None:
                muc["nguon_home"] = agy_nguon_home
            if chan_agy:
                muc["trang_thai"] = "KHONG_DO_DUOC"
                muc["chua_do_duoc"] = {"ly_do": agy_chan_ly_do}
        ket.append(muc)
        # HẾT NGÂN SÁCH KHÔNG PHẢI THIẾU CÔNG CỤ (P2 review "#143"). Lượt trước tôi
        # tách được cái NHÃN (`chua_do_duoc`) nhưng chưa tách cái QUYẾT ĐỊNH: mục ấy
        # vẫn rơi vào `thieu_bat_buoc` nên `doctor` vẫn trả 12 và vẫn nói "THIEU".
        # Đổi tên chỗ hỏng mà giữ nguyên kết luận thì chưa sửa gì. Chưa đo được thì
        # phải nói CHƯA ĐO ĐƯỢC — `None ≠ False`.
        # Từ v1.3.0, `qua_han_probe` và `xac_thuc_chua_do` đi CÙNG nhánh với hết
        # ngân sách: cả ba đều là "chưa đo được", và đây chính là chỗ từng biến
        # một lượt probe quá hạn thành `doctor` thoát 12 (nguồn chớp của `t53`).
        # Chỉ khi CÓ phép đo hoàn tất (hỏng thật / xác thực sai) mới được nói THIẾU.
        if bb and thay is None and (het_ngan_sach is not None
                                    or qua_han_probe is not None):
            chua_do_bat_buoc.append(c["ten"])
        elif bb and thay is not None and xac_thuc_chua_do is not None:
            chua_do_bat_buoc.append(c["ten"])
        elif bb and (thay is None or xac_thuc_ok is False or bi_che):
            thieu_bat_buoc.append(c["ten"])
    moi_truong = moi_truong_goc

    # --- KHẢ DỤNG, không chỉ CÓ MẶT.
    # `--version` chạy được KHÔNG chứng minh công cụ dùng được: `codex --version` in
    # số phiên bản ngon lành trong khi `codex` chưa có credential nào. Cả ngày
    # 15-08-2026 mất đúng vì khoảng cách giữa hai điều đó. Bảng `CONG_CU` ở trên đo
    # CÓ MẶT + CHẠY ĐƯỢC; khối này đo DÙNG ĐƯỢC.
    try:
        ws = tim_workspace(getattr(a, "workspace", None))
    except Chan:
        ws = None                       # doctor phải chạy được cả ngoài repo
    kha_nang, chua_xac_thuc, chua_chung_minh = [], [], []
    for k in KHA_NANG:
        # KHỐI NÀY CŨNG PHẢI TIÊU NGÂN SÁCH CHUNG (P2 review "#143"). Trước đây nó
        # chạy NGOÀI mọi trần: `doctor` có thể vượt xa hạn tổng vì các phép đo khả
        # dụng, mà chúng gọi `gh`/`codex`/`claude` — đúng loại lệnh chậm nhất. Một
        # trần chỉ phủ nửa lượt chạy thì không phải trần.
        # Hết ngân sách ở đây là KHÔNG ĐO ĐƯỢC, không phải "chưa xác thực": trạng
        # thái thứ ba, `None ≠ False`.
        if time.monotonic() >= het_han:
            kha_nang.append({"ten": k["ten"], "trang_thai": "KHONG_DO_DUOC",
                             "chi_tiet": "doctor het ngan sach truoc khi do toi day",
                             "vi_sao": k["vi_sao"], "khac_phuc": k.get("khac_phuc", "")})
            if k["ten"] not in _AGY_BO_SUNG:
                chua_chung_minh.append(k["ten"])
            continue
        kiem_song_dat = False
        try:
            han = (het_han,) if k["ten"] in _AGY_BO_SUNG else ()
            kq = k["do"](ws, getattr(a, "kiem_song", False), *han)
            tt, mo_ta = kq[0], kq[1]
            # Chỉ True THẬT mới tính — giá trị truthy khác (chuỗi, số) không được nâng nhãn.
            kiem_song_dat = len(kq) > 2 and kq[2] is True
        except Exception as e:           # doctor KHÔNG được chết vì một phép đo
            tt, mo_ta = "KHONG_DO_DUOC", f"{type(e).__name__}"
        muc_kn = {"ten": k["ten"], "trang_thai": tt, "chi_tiet": mo_ta,
                  "vi_sao": k["vi_sao"], "khac_phuc": k.get("khac_phuc", ""),
                  "kiem_song_dat": kiem_song_dat}
        if k["ten"] == "antigravity":
            muc_kn["san_phien_ban"] = _danh_gia_san_phien_ban(_AGY_PHIEN_BAN_DA_DO)
            if _AGY_NGUON_HOME_DA_DO is not None:
                muc_kn["nguon_home"] = _AGY_NGUON_HOME_DA_DO
        kha_nang.append(muc_kn)
        if k["ten"] in _AGY_BO_SUNG:
            continue
        if k["ten"] == "hook-da-chay" and tt == "DA_CHAY":
            pass
        elif tt in ("CHUA_XAC_THUC", "CAN_CHUAN_BI"):
            chua_xac_thuc.append(k["ten"])
        elif tt in DA_CHUNG_MINH_KHI_KIEM_SONG and kiem_song_dat:
            pass
        elif tt not in DA_CHUNG_MINH_KHA_DUNG:
            chua_chung_minh.append(k["ten"])
    # --- MODULE PYTHON. Đo bằng `find_spec`, KHÔNG bằng `import`: một module hỏng
    # nửa chừng sẽ ném ngay giữa `doctor`, mà `doctor` không được chết vì một phép đo.
    #
    # NÓI RÕ ĐO BẰNG INTERPRETER NÀO, và đây không phải chi tiết thừa: `doctor` chạy
    # bằng `sys.executable`, còn `ops/lease_publish_test.py` trong CI chạy bằng python
    # của runner, và `run` sinh con bằng interpreter mà LỆNH tự nêu. Ba cái đó có thể
    # là ba môi trường khác nhau. Khẳng định đúng chỉ là "python ĐANG CHẠY doctor có
    # thấy module này" — khai rộng hơn là dựng lại đúng lớp lỗi "có mặt ≠ dùng được".
    import importlib.util as _ilu
    mo_dun = []
    thieu_mo_dun_bat_buoc = []
    for m in MODULE_PY:
        try:
            spec = _ilu.find_spec(m["ten"])
        except (ImportError, ValueError, AttributeError):
            spec = None
        pb = ""
        if spec is not None:
            # Phiên bản là THÔNG TIN, không phải chốt: hai workflow ghim `PyYAML==6.0.5`
            # nên lệch bản ở máy dev là chuyện đáng BIẾT, chưa phải chuyện đáng CHẶN.
            try:
                pb = getattr(__import__(m["ten"]), "__version__", "") or ""
            except Exception:            # noqa: BLE001 - doctor khong duoc chet
                pb = "(nap duoc spec nhung import loi)"
        mo_dun.append({"ten": m["ten"], "goi_la": m["goi_la"], "co": spec is not None,
                       "bat_buoc": m["bat_buoc"], "phien_ban": pb, "vi_sao": m["vi_sao"],
                       "lenh_cai": m["cai"].get(he) or m["cai"].get("*") or "",
                       "do_bang_interpreter": sys.executable})
        if spec is None and m["bat_buoc"]:
            thieu_mo_dun_bat_buoc.append(m["goi_la"])
    thieu_bat_buoc = thieu_bat_buoc + thieu_mo_dun_bat_buoc

    bien = quet_bien_moi_truong()

    # Mã thoát tính MỘT LẦN cho cả hai dạng in — hai bản sao của cùng một lời gọi
    # là hai bản sẽ trôi lệch. `chua_do_bat_buoc` đi vào vế fail-closed của
    # `--doi-kha-dung`: mặc định "chưa đo được" không chặn (đúng nhánh hết ngân
    # sách đã chọn từ trước), nhưng phía gọi đã ĐÒI khả dụng thì một công cụ bắt
    # buộc CHƯA ĐO ĐƯỢC không được lặng lẽ tính là đủ — không nối thì bản vá
    # "quá hạn ≠ thiếu" tự mở một fail-open mới cho đúng chế độ nghiêm nhất.
    ma_thoat = _ma_doctor(thieu_bat_buoc, chua_xac_thuc,
                          getattr(a, "doi_kha_dung", False),
                          chua_chung_minh + chua_do_bat_buoc)

    if a.json:
        # `ok` GIU NGHIA CU: đủ công cụ BẮT BUỘC hay không. Bản trước tôi đổi nó
        # thành "đủ công cụ VÀ đã xác thực", làm `t53` đỏ — và đúng ra là phải đỏ:
        # đổi nghĩa một trường mà phía gọi đã đọc thì cũng là nới hợp đồng ngầm,
        # y như đổi mã thoát. Thông tin mới đi vào TRƯỜNG MỚI (`ok_kha_dung`).
        #
        # v1.35.86 (cross-review lượt 6, P1 `co-credential-van-duoc-coi-la-kha-dung`):
        # `ok_kha_dung` trước chỉ trừ `chua_xac_thuc`, mà danh sách đó KHÔNG chứa
        # `CO_CREDENTIAL`. Hệ quả: tầng ĐO đã thôi nâng nhãn, nhưng tầng TIÊU THỤ
        # nâng lại nguyên vẹn — `ok_kha_dung=true` cho đúng credential mà lệnh gọi
        # thật trả 401. Sửa một đầu mà để đầu kia y nguyên thì chưa sửa gì.
        b_u8 = _do_bien_utf8(moi_truong)
        co_nd, mo_ta_nd = _kiem_tra_duong_dan_kho(ws)
        _in_an_toan(json.dumps({"ok": not thieu_bat_buoc,
                                # `chua_do_bat_buoc` cũng phủ định `ok_kha_dung`:
                                # "khả dụng" là nhãn ĐÃ CHỨNG MINH, mà công cụ bắt
                                # buộc chưa đo được thì chưa chứng minh được gì —
                                # cùng lý do nó vào vế fail-closed của mã thoát.
                                "ok_kha_dung": not thieu_bat_buoc and not chua_xac_thuc
                                               and not chua_chung_minh
                                               and not chua_do_bat_buoc,
                                "he_dieu_hanh": he,
                                "python_dang_chay": sys.version.split()[0],
                                "moi_truong": moi_truong_cong_khai,
                                # Tách hẳn khỏi `thieu_bat_buoc`: "chưa đo được"
                                # không phải "đo được là thiếu".
                                "chua_do_bat_buoc": chua_do_bat_buoc,
                                "cong_cu": ket, "mo_dun_python": mo_dun,
                                "thieu_bat_buoc": thieu_bat_buoc,
                                "kha_nang": kha_nang, "chua_xac_thuc": chua_xac_thuc,
                                "chua_chung_minh": chua_chung_minh,
                                "bien_moi_truong": bien,
                                "bien_utf8": b_u8,
                                "duong_dan_nguy_hiem": mo_ta_nd if co_nd else None,
                                **({"gioi_han_da_khai": [_GIOI_HAN_HOME_VANG]}
                                   if _AGY_NGUON_HOME_DA_DO == "vang" else {})},
                               ensure_ascii=False, indent=2))
        return ma_thoat
    else:
        con_ong = _in_an_toan(
            f"he dieu hanh : {he}  |  python dang chay: {sys.version.split()[0]}")
        for c in ket:
            if not con_ong:
                break
            hong = c.get("co_mat_nhung_khong_chay_duoc")
            chua_do = c.get("chua_do_duoc")
            xac_thuc_chua_do = (c.get("xac_thuc_ok") is None
                                 and c.get("loi_xac_thuc"))
            ly_do_chua_do = ((chua_do or {}).get("ly_do")
                              or xac_thuc_chua_do)
            che = c.get("bi_che")
            dau = ("BI_CHE" if che else "CHUA_DO" if ly_do_chua_do else
                   ("co  " if c["co"] else ("HONG" if hong else
                                             ("THIEU" if c["bat_buoc"] else "khong"))))
            mo_ta = (ly_do_chua_do or
                     (c.get("phien_ban", "") if c["co"] else c["vi_sao"]))
            con_ong = _in_an_toan(f"  {dau:<8} {c['ten']:<8} {mo_ta}")
            if che and con_ong:
                con_ong = _in_an_toan(f"        ten tran `{c['ten']}` goi {che['ban_hong']} - KHONG chay duoc: "
                                      f"{che['loi']}\n        ban chay duoc: {che['ban_tot']}\n        cach chua: {che['cach_chua']}")
            if hong and con_ong:
                con_ong = _in_an_toan(
                    f"        co o {hong['duong_dan']} nhung KHONG chay duoc: {hong['loi']}")
            if not c["co"] and not ly_do_chua_do and con_ong:
                con_ong = _in_an_toan(f"        cai bang: {c['lenh_cai']}")
            if c.get("xac_thuc_ok") is False and con_ong:
                con_ong = _in_an_toan(
                    f"        xac thuc KHONG dung: {c.get('loi_xac_thuc', 'khong ro')}")
            elif xac_thuc_chua_do and con_ong:
                con_ong = _in_an_toan(
                    f"        xac thuc CHUA DO: {xac_thuc_chua_do}")
        # In NGAY SAU bảng công cụ vì cùng trả lời câu "đủ đồ chưa", chỉ khác tầng:
        # bảng trên là LỆNH trên PATH, bảng này là MODULE của interpreter đang chạy.
        if mo_dun:
            _in_an_toan(f"MODULE PYTHON (do bang {sys.executable}):")
            for m in mo_dun:
                dau = "co  " if m["co"] else ("THIEU" if m["bat_buoc"] else "khong")
                mo_ta = (m["phien_ban"] or "co") if m["co"] else m["vi_sao"]
                _in_an_toan(f"  {dau:<5} {m['goi_la']:<8} {mo_ta}")
                if not m["co"]:
                    _in_an_toan(f"        cai bang: {m['lenh_cai']}")
        _in_an_toan("KHA DUNG (co mat != dung duoc):")
        for k in kha_nang:
            _in_an_toan(f"  {k['trang_thai']:<14} {k['ten']:<8} {k['chi_tiet']}")
        # LUẬT ĐỌC BIẾN TRƯỚC KHI KẾT LUẬN: phần này in KỂ CẢ khi mọi thứ xanh, để
        # không ai báo "cong cu X khong dung duoc" mà chưa từng nhìn vào biến.
        _in_an_toan(f"BIEN MOI TRUONG khop mau: {bien['so_bien']} "
                    f"(xem day du: `launcher.py moi-truong`)")
        for vt, ds in bien["nhom_trung_gia_tri"].items():
            _in_an_toan(f"  NGHI GIU CHO  {vt}  {len(ds)} bien cung gia tri: "
                        f"{', '.join(ds)}")
        # M2: LUẬT ĐỌC BIẾN UTF-8 TRƯỚC KHI KẾT LUẬN — in KỂ CẢ khi mọi thứ xanh.
        b_u8 = _do_bien_utf8(moi_truong)
        _in_an_toan("BIEN UTF-8 (chong loi charmap/cp1258 tren Windows):")
        _in_an_toan(f"  PYTHONUTF8      : {b_u8['PYTHONUTF8'] or '<chua dat>'}")
        _in_an_toan(f"  PYTHONIOENCODING: {b_u8['PYTHONIOENCODING'] or '<chua dat>'}")
        if b_u8["canh_bao"]:
            _in_an_toan(f"  CANH BAO        : {b_u8['canh_bao']}")
        # M5: Đo đường dẫn kho (có dấu cách hoặc ký tự ngoài ASCII)
        co_nd, mo_ta_nd = _kiem_tra_duong_dan_kho(ws)
        if co_nd:
            _in_an_toan(f"  CANH BAO DUONG DAN: {mo_ta_nd}")
        if chua_do_bat_buoc:
            _in_an_toan("CHUA DO DUOC: "
                        + ", ".join(chua_do_bat_buoc))
        if thieu_bat_buoc:
            ds_che = {c["ten"] for c in ket if c.get("bi_che")}
            ket_luan = "THIEU " + ", ".join(
                f"{t} (BI_CHE: co cai, ban ten tran hong)" if t in ds_che else t
                for t in thieu_bat_buoc)
        elif chua_do_bat_buoc:
            ket_luan = "CHUA DO DUOC " + ", ".join(chua_do_bat_buoc)
        else:
            ket_luan = "DU CONG CU BAT BUOC"
        _in_an_toan("KET LUAN  : " + ket_luan)
        # Mỗi khả năng một cách chữa RIÊNG. Bản trước gợi ý `chuan-bi` cho MỌI mục —
        # sai với `hook-phien` (hook cũ không chữa bằng chuan-bi) và với `github`.
        # Một gợi ý sai còn tệ hơn không gợi ý: nó làm người đọc chạy nhầm rồi tin là
        # đã thử.
        for k in kha_nang:
            if k["ten"] in _AGY_BO_SUNG:  # khac phuc
                continue
            if k["trang_thai"] in ("CHUA_XAC_THUC", "CAN_CHUAN_BI") and k["khac_phuc"]:
                _in_an_toan(f"  CHUA DUNG DUOC {k['ten']:<11} -> {k['khac_phuc']}")
        # SAP_HET_HAN vẫn DÙNG ĐƯỢC nên KHÔNG vào mục trên và KHÔNG đổi mã thoát — nhưng
        # để nó lẫn giữa danh sách thì cảnh báo sớm thành vô dụng. In riêng, kèm cách chữa.
        for k in kha_nang:
            if k["ten"] in _AGY_BO_SUNG:  # canh bao
                continue
            if k["trang_thai"] == "SAP_HET_HAN":
                _in_an_toan(f"  CANH BAO SOM   {k['ten']:<11} -> {k['khac_phuc']}")
                _in_an_toan(f"                 {k['chi_tiet']}")
        # "Chưa chứng minh" KHÁC "đo được là hỏng" — in riêng, đừng để người đọc
        # suy ra im lặng là xanh. Đây chính là khoảng cách đã đốt cả ngày 15-08.
        if chua_chung_minh:
            _in_an_toan("  CHUA CHUNG MINH KHA DUNG (co mat, chua ai goi that): "
                        + ", ".join(chua_chung_minh))
            # Đừng khuyên bật một cờ ĐANG bật: `--kiem-song` đã chạy mà vẫn chưa có
            # bằng chứng thì lời khuyên "chạy lại với --kiem-song" là gợi ý sai —
            # một gợi ý sai còn tệ hơn không gợi ý (đo 19-08-2026: chân trang này
            # in y nguyên trong một lượt ĐÃ truyền cờ, đẩy người đọc chạy lại vô ích).
            if getattr(a, "kiem_song", False):
                _in_an_toan("                 --kiem-song DA chay ma van chua co bang "
                            "chung — xem chi tiet tung muc o tren")
            else:
                _in_an_toan("                 chay lai voi --kiem-song de doi bang chung that")
        if _AGY_NGUON_HOME_DA_DO == "vang":
            _in_an_toan(f"  GIOI HAN DA KHAI: {_GIOI_HAN_HOME_VANG}")
    return ma_thoat


# --------------------------------------------------- thử tường minh Gemini API (3b / B5)
_GEMINI_SETTINGS_CHUAN = '{"modelProvider":"gemini"}'
_GEMINI_HAN_TOI_DA_GIAY, _GEMINI_HAN_DON_GIAY = 90, 5.0
_GEMINI_BIEN_NHAN_MAX, _GEMINI_STDERR_MAX = 4096, 8192
_GEMINI_TRANG_THAI_OK = frozenset({"CO_CREDENTIAL", "CHUA_XAC_THUC", "THIEU", "KHONG_DO_DUOC"})
_GEMINI_BIEN_NHAN_KHOA = frozenset({"version", "ma_luot", "buoc", "trang_thai", "da_chay_cli", "rc_cli", "co_stdout"})
_GEMINI_BUOC_CO_DINH = {
    "cu_phap": {(2, "KHONG_DO_DUOC", False)}, "handshake": {(2, "KHONG_DO_DUOC", False)},
    "cau_hinh": {(2, "KHONG_DO_DUOC", False), (4, "CHUA_XAC_THUC", False)},
    "tai": {(4, "KHONG_DO_DUOC", False)}, "giai_ma": {(4, "KHONG_DO_DUOC", False)},
    "thieu_khoa": {(4, "CHUA_XAC_THUC", False)},
    "khoi_chay": {(127, "THIEU", False), (126, "KHONG_DO_DUOC", False)},
    "timeout": {(124, "KHONG_DO_DUOC", False), (124, "KHONG_DO_DUOC", True)},
}


def _env_thu_agy_api(mt: dict[str, str]) -> dict[str, str]:
    # Giữ TL_MASTER_KEY/TL_AGENT_CREDS_FILEID cho wrapper giải mã gói; wrapper tự lọc env của `agy` theo B5.
    return {k: v for k, v in mt.items() if not _la_khoa_google(k)}


def _duong_agy_tuyet_doi(mt: dict[str, str]) -> str | None:
    ds_agy = _cac_duong_dan({"ten": "agy", "ung_vien": ["agy"]}, mt)
    if not ds_agy: return None
    p = os.path.realpath(ds_agy[0][1])
    if any(ch in p for ch in "\x00\r\n") or not os.path.isabs(p) or not Path(p).is_file(): return None
    ok = (p.startswith("/") and ".." not in p.split("/") and os.path.basename(p) == "agy") if os.name == "posix" else (
        bool(re.match(r"^[A-Za-z]:[\\/]", p)) and ".." not in re.split(r"[\\/]", p)
        and os.path.basename(p).lower() in ("agy", "agy.exe", "agy.cmd"))
    return p if ok else None


def _doc_gioi_han(stream, gioi_han: int, kq: dict) -> None:
    buf, tong = bytearray(), 0
    try:
        while (chunk := stream.read(4096)):
            tong += len(chunk)
            if len(buf) < gioi_han: buf.extend(chunk[:gioi_han - len(buf)])
            if tong > gioi_han:
                kq["tran"] = True; break
    except (OSError, ValueError):
        kq["loi"] = True
    finally:
        kq["data"] = bytes(buf)
        with contextlib.suppress(OSError, ValueError): stream.close()


def _gui_handshake(stream, payload: bytes) -> None:
    try:
        stream.write(payload); stream.flush()
    except (OSError, ValueError): pass
    finally:
        with contextlib.suppress(OSError, ValueError): stream.close()


def _ket_thu_agy_api(trang_thai, thong_diep, ma_thoat, *, buoc=None, da_chay_cli=False,
                     rc_wrapper=None, rc_cli=None, co_stdout=False,
                     bien_nhan_hop_le=False, loi_don_cay=False) -> dict:
    return {"trang_thai": trang_thai, "thong_diep": thong_diep, "buoc": buoc,
            "da_chay_cli": bool(da_chay_cli), "rc_wrapper": rc_wrapper, "rc_cli": rc_cli,
            "co_stdout": bool(co_stdout), "bien_nhan_hop_le": bool(bien_nhan_hop_le),
            "loi_don_cay": bool(loi_don_cay), "ma_thoat": ma_thoat}


def _xac_minh_bien_nhan_gemini(raw: bytes, ma_luot: str, rc: int, *, tran=False, loi=False) -> dict:
    def _sai(ly_do):
        return _ket_thu_agy_api("KHONG_DO_DUOC", f"bien nhan khong hop le: {ly_do}", MA_PROBE, rc_wrapper=rc)
    if tran or loi or not raw or len(raw) > _GEMINI_BIEN_NHAN_MAX: return _sai("rong/loi doc/vuot gioi han")
    try: txt = raw.decode("utf-8", "strict")
    except UnicodeDecodeError: return _sai("khong phai UTF-8")
    txt = txt[:-2] if txt.endswith("\r\n") else (txt[:-1] if txt.endswith("\n") else txt)
    if not txt or "\n" in txt or "\r" in txt: return _sai("phai dung 1 dong")
    def _khong_trung(cap):
        d = {}
        for k, v in cap:
            if k in d: raise ValueError("trung khoa")
            d[k] = v
        return d
    try: obj = json.loads(txt, object_pairs_hook=_khong_trung)
    except ValueError: return _sai("JSON hong hoac trung khoa")
    if type(obj) is not dict or frozenset(obj.keys()) != _GEMINI_BIEN_NHAN_KHOA: return _sai("sai tap truong")
    buoc, tt, da_chay, rc_cli, co_out = obj["buoc"], obj["trang_thai"], obj["da_chay_cli"], obj["rc_cli"], obj["co_stdout"]
    if (type(obj["version"]) is not int or obj["version"] != 1
            or type(obj["ma_luot"]) is not str or obj["ma_luot"] != ma_luot
            or type(buoc) is not str or type(tt) is not str or tt not in _GEMINI_TRANG_THAI_OK
            or type(da_chay) is not bool or (rc_cli is not None and type(rc_cli) is not int)
            or type(co_out) is not bool):
        return _sai("sai phien ban/ma luot/kieu truong")
    if buoc == "cli":
        if not da_chay or type(rc_cli) is not int or rc_cli != rc: return _sai("mau thuan trang thai cli/rc")
        if rc_cli == 0 and co_out:
            if tt != "CO_CREDENTIAL": return _sai("trang thai thanh cong khong hop le")
            return _ket_thu_agy_api("CO_CREDENTIAL", "da liet ke model qua goi Drive", MA_OK,
                                    buoc=buoc, da_chay_cli=True, rc_wrapper=rc, rc_cli=0, co_stdout=True, bien_nhan_hop_le=True)
        if tt != "KHONG_DO_DUOC": return _sai("mau thuan trang thai loi cli")
        return _ket_thu_agy_api("KHONG_DO_DUOC", f"CLI tra rc={rc_cli}, stdout={'co' if co_out else 'rong'}",
                                MA_PROBE, buoc=buoc, da_chay_cli=True,
                                rc_wrapper=rc, rc_cli=rc_cli, co_stdout=co_out, bien_nhan_hop_le=True)
    if buoc not in _GEMINI_BUOC_CO_DINH or rc_cli is not None or co_out: return _sai("buoc hoac truong khong hop le")
    if (rc, tt, da_chay) not in _GEMINI_BUOC_CO_DINH[buoc]: return _sai("mau thuan buoc/rc/da_chay_cli")
    ma = (MA_QUA_HAN if buoc == "timeout" else MA_THIEU_CONG_CU if tt == "THIEU" else MA_CHUA_XAC_THUC if tt == "CHUA_XAC_THUC"
          else MA_PROBE)
    return _ket_thu_agy_api(tt, f"wrapper dung o buoc {buoc} (rc={rc})", ma,
                            buoc=buoc, da_chay_cli=da_chay, rc_wrapper=rc, bien_nhan_hop_le=True)


def _kiem_truoc_thu_agy_api(mt: dict[str, str], agy_abs: str, het_han: float):
    """B1 + B6 cho lệnh thử: kiểm nguồn HỢP, sàn phiên bản và băm binary TRƯỚC wrapper. Trả (kiem_lai, None) hoặc (None, kết quả lỗi)."""
    route = _nap_agy_route()
    if route is None or not callable(getattr(route, "chuan_bi_kiem_khoa", None)) or not callable(getattr(route, "kiem_lai_bien_nhan", None)):
        return None, _ket_thu_agy_api("KHONG_DO_DUOC", "khong nap duoc agy_route de kiem nguon", MA_THAM_SO, buoc="kiem_nguon")
    try:
        _, _, bn = route.chuan_bi_kiem_khoa(mt, agy_bin=agy_abs, han=max(0.0, het_han - time.monotonic()))
    except Exception as e:  # noqa: BLE001 — mọi lỗi kiểm nguồn đều đóng, 0 wrapper; LoiCauHinh chỉ nêu tên/đường dẫn, không giá trị
        if het_han <= time.monotonic():
            return None, _ket_thu_agy_api("KHONG_DO_DUOC", "het han khi kiem nguon/phien ban agy", MA_QUA_HAN, buoc="kiem_nguon")
        ly = str(e) if isinstance(e, route.LoiCauHinh) else type(e).__name__
        return None, _ket_thu_agy_api("KHONG_DO_DUOC", f"kiem nguon/phien ban agy khong dat: {ly}", MA_THAM_SO, buoc="kiem_nguon")
    return (lambda: route.kiem_lai_bien_nhan(bn, mt)), None


def _chay_thu_agy_api(mt: dict[str, str], timeout_giay: float = float(_GEMINI_HAN_TOI_DA_GIAY)) -> dict:
    if not (0 < timeout_giay <= _GEMINI_HAN_TOI_DA_GIAY):
        return _ket_thu_agy_api("KHONG_DO_DUOC", "timeout khong hop le (can 0 < s <= 90)", MA_THAM_SO)
    het_han, ma_luot, env_con = time.monotonic() + timeout_giay, secrets.token_urlsafe(18), _env_thu_agy_api(mt)
    tl_py = Path(__file__).resolve().parents[2] / "scripts" / "tl.py"
    if not tl_py.is_file(): return _ket_thu_agy_api("THIEU", "thieu scripts/tl.py", MA_THIEU_CONG_CU)
    agy_abs = _duong_agy_tuyet_doi(env_con)
    if agy_abs is None: return _ket_thu_agy_api("THIEU", "khong tim thay binary agy tuyet doi hop le", MA_THIEU_CONG_CU)
    kiem_lai, loi_kiem = _kiem_truoc_thu_agy_api(mt, agy_abs, het_han)
    if loi_kiem is not None: return loi_kiem
    remaining_ms = min(_GEMINI_HAN_TOI_DA_GIAY * 1000, int((het_han - time.monotonic()) * 1000))
    if remaining_ms < 1: return _ket_thu_agy_api("KHONG_DO_DUOC", "het han truoc khi goi wrapper", MA_QUA_HAN)
    argv = [sys.executable, str(tl_py), "agent-creds-exec", "--gemini", "--",
            agy_abs, "--settings", _GEMINI_SETTINGS_CHUAN, "models"]
    payload = (json.dumps({"version": 1, "ma_luot": ma_luot, "muc_dich": "models",
                           "remaining_ms": remaining_ms}, separators=(",", ":")) + "\n").encode("utf-8")
    kw = {"env": env_con, "stdin": subprocess.PIPE, "stdout": subprocess.PIPE, "stderr": subprocess.PIPE, "shell": False}
    kw["creationflags" if os.name == "nt" else "start_new_session"] = (
        subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else True)
    try: kiem_lai()
    except Exception as e:  # noqa: BLE001
        return _ket_thu_agy_api("KHONG_DO_DUOC", f"binary agy hoac env da doi truoc khi goi wrapper ({type(e).__name__})", MA_THAM_SO, buoc="kiem_nguon")
    try: proc = subprocess.Popen(argv, **kw)
    except OSError as e:
        return _ket_thu_agy_api("KHONG_DO_DUOC", f"khong khoi chay duoc wrapper ({type(e).__name__})", MA_PROBE)
    job = _job_windows(proc.pid) if os.name == "nt" else None
    khoa, out_kq, err_kq = _khoa_danh_tinh(proc.pid), {}, {}
    t_in = threading.Thread(target=_gui_handshake, args=(proc.stdin, payload), daemon=True)
    t_out = threading.Thread(target=_doc_gioi_han, args=(proc.stdout, _GEMINI_BIEN_NHAN_MAX, out_kq), daemon=True)
    t_err = threading.Thread(target=_doc_gioi_han, args=(proc.stderr, _GEMINI_STDERR_MAX, err_kq), daemon=True)
    t_in.start(); t_out.start(); t_err.start()

    def _don_cay(thong_diep):
        kg = _giet_cay(proc.pid, khoa, job=job)
        with contextlib.suppress(subprocess.TimeoutExpired): proc.wait(timeout=_GEMINI_HAN_DON_GIAY)
        han_don = time.monotonic() + 1.0
        for t in (t_in, t_out, t_err): t.join(timeout=max(0.0, han_don - time.monotonic()))
        sach = bool(kg.tron_ven and proc.poll() is not None)
        return _ket_thu_agy_api("KHONG_DO_DUOC", thong_diep if sach else f"{thong_diep}; chua xac minh dung sach ({kg.mo_ta})",
                                MA_QUA_HAN if sach else MA_GIET_HUT, loi_don_cay=not sach)
    try:
        try: rc = proc.wait(timeout=max(0.0, het_han - time.monotonic()))
        except subprocess.TimeoutExpired: return _don_cay("qua han cha, da dung cay tien trinh")
        han_ong = time.monotonic() + max(0.0, min(het_han - time.monotonic(), _GEMINI_HAN_DON_GIAY))
        for t in (t_in, t_out, t_err): t.join(timeout=max(0.0, han_ong - time.monotonic()))
        if t_out.is_alive() or t_err.is_alive() or time.monotonic() >= het_han:
            return _don_cay("con giu pipe hoac qua han khi thu dau ra")
        return _xac_minh_bien_nhan_gemini(out_kq.get("data", b""), ma_luot, rc,
                                          tran=bool(out_kq.get("tran")), loi=bool(out_kq.get("loi")))
    finally:
        if job is not None:
            import ctypes
            ctypes.windll.kernel32.CloseHandle(ctypes.c_void_p(job))


def lenh_thu_agy_api(a) -> int:
    kq = _chay_thu_agy_api(dict(os.environ), getattr(a, "timeout_giay", float(_GEMINI_HAN_TOI_DA_GIAY)))
    _in_an_toan(json.dumps(kq, ensure_ascii=False, indent=2) if getattr(a, "json", False)
                else f"{kq['trang_thai']}: {kq['thong_diep']} (rc={kq['ma_thoat']})")
    return int(kq["ma_thoat"])


# ----------------------------------------------------------------------- CLI

def _them_chot(p):
    # KHONG required: mac dinh lay $TL_WORKSPACE roi den thu muc hien tai, vi
    # duong dan tuyet doi la thu duy nhat khong mang duoc sang may khac.
    p.add_argument("--workspace", default=None)
    p.add_argument("--expected-repo", default=None,
                   help="owner/repo hoac host/owner/repo - neo DANH TINH kho, khong phai duong dan")
    p.add_argument("--expected-root-commit", default=None,
                   help="sha40 commit goc - van tay ben nhat, doc duoc khong can mang")
    p.add_argument("--expected-head", default="")
    p.add_argument("--expected-ref", default="")
    p.add_argument("--require-clean", action="store_true")
    p.add_argument("--prompt-file", default=None)
    p.add_argument("--expected-prompt-sha256", default=None)
    p.add_argument("--deadline-utc", default=None)
    p.add_argument("--json", action="store_true")


_PREFLIGHT_AGENTS = ("claude", "codex", "agy")
_PREFLIGHT_HELP = "usage: launcher.py preflight [-h] --agent {claude,codex,agy} --workspace DUONG_DAN [--json]\ntien kiem trust ngoai tuyen (chi doc, khong spawn, khong mang)\n"
_PREFLIGHT_LOI_NOI_BO = ("unverified", "internal_error", "inspect_launcher_evidence", MA_PROBE)
_BANG_PREFLIGHT_CLAUDE = {("DAT", "exact_entry"): ("confirmed", "exact_entry", "check_live_permissions", MA_OK), ("DO", "explicit_false"): ("denied", "explicit_false", "respect_native_denial", MA_PROBE),
                          **{("KHONG_DO_DUOC", ct): ("unverified", ct, act, MA_PROBE) for ct, act in (
                              ("workspace_invalid", "choose_exact_workspace"), ("custom_profile", "inspect_supported_profile"), ("profile_mismatch", "inspect_supported_profile"),
                              ("config_missing", "inspect_supported_profile"), ("config_unreadable", "inspect_supported_profile"), ("config_invalid", "repair_native_state"), ("entry_missing", "confirm_native_exact_workspace"))}}


def _phan_tich_preflight(args: list[str]) -> tuple[str, object]:
    if args in (["-h"], ["--help"]): return ("help", None)
    da_thay, gt, i = set(), {}, 0
    while i < len(args):
        t = args[i]
        if not isinstance(t, str): return ("err", "tham so khong hop le")
        if t == "--json":
            if "json" in da_thay: return ("err", "tham so bi lap")
            da_thay.add("json"); i += 1
        elif t in ("--agent", "--workspace") or t.startswith(("--agent=", "--workspace=")):
            if "=" in t: k, v = t[2:].split("=", 1); i += 1
            elif i + 1 >= len(args) or not isinstance(args[i + 1], str) or args[i + 1].startswith("-"): return ("err", f"thieu {t}")
            else: k, v = t[2:], args[i + 1]; i += 2
            if k in da_thay: return ("err", "tham so bi lap")
            da_thay.add(k); gt[k] = v
        else: return ("err", "tham so khong hop le")
    if "agent" not in gt or "workspace" not in gt: return ("err", "thieu --agent" if "agent" not in gt else "thieu --workspace")
    return (("err", "--agent chi nhan claude, codex hoac agy") if gt["agent"] not in _PREFLIGHT_AGENTS else
            ("err", "--workspace khong duoc rong") if gt["workspace"] == "" else ("ok", (gt["agent"], gt["workspace"], "json" in da_thay)))


def _chay_preflight_claude(ws: str) -> tuple[dict, tuple[str, str, str, int]]:
    meta, kq = {"workspace": None, "profile_kind": "unknown"}, None; tok = _META_TRUST.set(meta)
    try:
        with contextlib.suppress(Exception): kq = _doc_trust_claude(ws)
    finally: _META_TRUST.reset(tok)
    ws_g, pf_g = meta.get("workspace"), meta.get("profile_kind"); ws_ok = type(ws_g) is str and bool(ws_g)
    cap = (kq["trang_thai"], kq["chi_tiet"]) if type(kq) is dict and set(kq) == {"trang_thai", "chi_tiet"} and all(type(v) is str for v in kq.values()) else None
    ax = _BANG_PREFLIGHT_CLAUDE.get(cap, _PREFLIGHT_LOI_NOI_BO)
    if ax[1] == "workspace_invalid" and not (ws_g is None and pf_g == "unknown"): return {"workspace": None, "profile_kind": "unknown"}, _PREFLIGHT_LOI_NOI_BO
    if ax[1] not in ("workspace_invalid", "internal_error") and not (ws_ok and pf_g == ("custom" if ax[1] == "custom_profile" else "default")):
        return {"workspace": ws_g if ws_ok else None, "profile_kind": "unknown"}, _PREFLIGHT_LOI_NOI_BO
    return {"workspace": ws_g if ws_ok else None, "profile_kind": pf_g if ws_ok and pf_g in ("custom", "default") else "unknown"}, ax


def _thuc_thi_preflight(agent: str, ws: str, la_json: bool) -> int:
    meta, (st, rs, act, ma) = (({"workspace": None, "profile_kind": "unknown"}, ("unsupported", "provider_not_supported", "unsupported_provider", MA_PROBE))
                               if agent != "claude" else _chay_preflight_claude(ws))
    ws_ra, loai_pf = meta["workspace"], meta["profile_kind"]
    du = {"schema_version": 1, "agent": agent, "workspace": ws_ra, "profile_kind": loai_pf, "trust": {"status": st, "reason": rs}, "authentication": {"status": "not_checked"}, "runtime_permissions": {"status": "not_checked"}, "next_action": act}
    esc = "null" if ws_ra is None else "".join(c if c.isprintable() else (f"\\u{ord(c):04x}" if ord(c) < 0x10000 else f"\\U{ord(c):08x}") for c in ws_ra)
    sys.stdout.write((json.dumps(du, ensure_ascii=True) + "\n") if la_json else f"schema_version: 1\nagent: {agent}\nworkspace: {esc}\nprofile_kind: {loai_pf}\ntrust: {st}/{rs}\nauthentication: not_checked\nruntime_permissions: not_checked\nnext_action: {act}\n")
    return ma


def build_parser():
    ap = argparse.ArgumentParser(
        prog="launcher.py", description=__doc__.split("\n")[0],
        epilog="ma thoat rieng cua run --chup-workspace: 16 MA_GHI_WORKSPACE, 17 MA_KHONG_DO_WORKSPACE "
               "(bang day du: dau tep launcher.py)")
    ap.add_argument("--version", action="version", version=VERSION)
    sub = ap.add_subparsers(dest="lenh_con", required=True)
    cs = sub.add_parser("credential-status", help="chốt offline: có đang chờ snapshot mới không")
    cs.set_defaults(fn=lambda a: MA_CHUA_XAC_THUC if _cho_snapshot_hoac_chan() else 0)

    c = sub.add_parser("check", help="chi chay cac chot, khong goi gi")
    _them_chot(c)
    c.set_defaults(fn=lenh_check)

    sub.add_parser("preflight", add_help=False, help="tien kiem trust ngoai tuyen (chi doc)")

    r = sub.add_parser("run", help="chay cac chot roi goi lenh dat sau --")
    _them_chot(r)
    r.add_argument("--run-root", required=True)
    r.add_argument("--name", default="")
    r.add_argument("--attempt-state", help="state packet chứa neo của lượt đang mở")
    r.add_argument("--resume-checkpoint", help="checkpoint.json của công việc cần tiếp tục")
    r.add_argument("--expected-checkpoint-sha256", help="SHA-256 checkpoint đã lưu trước khi thay credential")
    r.add_argument("--void-reason", choices=("infrastructure", "permission"),
                   help="lý do được buộc nguyên khối vào run.json của lượt")
    r.add_argument("--giu-ban-chup", action="store_true",
                   help="giu prompt.snapshot sau khi con thoat (mac dinh XOA: no chua noi dung prompt)")
    r.add_argument("--chup-workspace", action="store_true",
                   help="#1252: chup sha256 moi tep cua workspace (ke ca .git, tep ignored) truoc/sau luot chay; "
                        "lech => trang_thai ghi_workspace, thoat 16 (MA_GHI_WORKSPACE); khong do duoc => "
                        "khong_do_duoc_workspace, thoat 17 (MA_KHONG_DO_WORKSPACE)")
    r.add_argument("--bo-qua-probe", metavar="LY_DO",
                   help="cho run tiep khi probe hong; bat buoc ghi ly do vao run.json")
    r.add_argument("--agent", metavar="TEN", action="append",
                   help="khai agent cua luot: claude, codex hoac khong (bat buoc khi goi qua vo shell)")
    r.add_argument("--tam-trust-claude", metavar="LY_DO", help="them trust tam cho dung workspace vao ~/.claude.json roi go khi luot xong; chi voi agent claude, clone sach")
    r.add_argument("lenh", nargs=argparse.REMAINDER)
    r.set_defaults(fn=lenh_run)
    sub.add_parser("don-trust-tam", help="go trust tam do luot da chet bo lai (thoat 18 neu con sot)").set_defaults(fn=lenh_don_trust_tam)

    s = sub.add_parser("status", help="xem so luot chay")
    s.add_argument("--run-root", required=True)
    s.add_argument("--id", default=None, help="run_id day du hoac short_id")
    s.set_defaults(fn=lenh_status)

    d = sub.add_parser("doctor", help="kiem cong cu + KHA DUNG + bien (KHONG cai gi)")
    d.add_argument("--json", action="store_true")
    d.add_argument("--workspace", default=None)
    d.add_argument("--kiem-song", action="store_true",
                   help="GOI THAT de chung minh credential con dung duoc (ton quota/mang)")
    d.add_argument("--doi-kha-dung", action="store_true",
                   help="thoat 13 neu co cong cu CHUA DUNG DUOC (mac dinh: chi bao, van thoat 0)")
    d.set_defaults(fn=lenh_doctor)

    m = sub.add_parser("moi-truong",
                       help="quet bien moi truong theo MAU — ten/do dai/van tay, KHONG in gia tri")
    m.add_argument("--json", action="store_true")
    m.set_defaults(fn=lenh_moi_truong)

    cb = sub.add_parser("chuan-bi",
                        help="dung credential tu bien ra dia cho CLI can doc tu dia (codex)")
    cb.add_argument("--thu-khan", action="store_true", help="chi bao se lam gi, khong ghi")
    cb.set_defaults(fn=lenh_chuan_bi)

    k = sub.add_parser("stop", help="dung mot luot chay (giet ca cay tien trinh)")
    k.add_argument("--run-root", required=True)
    k.add_argument("--id", required=True)
    k.set_defaults(fn=lenh_stop)

    ta = sub.add_parser("thu-agy-api",
                        help="thu tuong minh liet ke model Gemini qua goi Drive (B5, toi da 90s)")
    ta.add_argument("--json", action="store_true")
    ta.add_argument("--timeout-giay", type=float, default=float(_GEMINI_HAN_TOI_DA_GIAY),
                    help="han don dieu cha tinh bang giay (0 < x <= 90)")
    ta.set_defaults(fn=lenh_thu_agy_api)
    pka_goc = ap.parse_known_args
    def _pka_preflight(args=None, namespace=None):
        ds = list(sys.argv[1:] if args is None else args)
        if ds[:1] != ["preflight"] and ds[:2] != ["--", "preflight"]: return pka_goc(None if args is None else ds, namespace)
        loai, du = _phan_tich_preflight(tail := ds[1 + (ds[0] == "--"):])
        if loai == "ok":
            ns = argparse.Namespace() if namespace is None else namespace
            ns.lenh_con, (ns.agent, ns.workspace, ns.json), ns.fn = "preflight", du, (lambda a: _thuc_thi_preflight(a.agent, a.workspace, bool(a.json))); return ns, []
        ap.exit(_chay_cli_preflight(tail))
    ap.parse_known_args = _pka_preflight

    return ap


def _cung_hoa_dau_ra() -> None:
    """Ép stdout/stderr sang UTF-8 TRƯỚC khi in bất cứ thứ gì.

    ĐÃ ĐO TRÊN WINDOWS (codex, 12-08-2026): console mặc định là cp1258 ở máy tiếng
    Việt, nên `print(duong_dan_co_dau)` ném UnicodeEncodeError và launcher chết rc=1
    — CHÍNH ca mà tệp này khoe là đã sửa. Bẫy nằm ở ĐẦU RA, không phải ở đối số:
    subprocess truyền đường dẫn đúng, git trả về đúng, rồi câu `print` giết cả lượt.
    Cùng lệnh đó với PYTHONUTF8=1 thì rc=0 — bằng chứng nó là lỗi encode console.
    """
    for luong in (sys.stdout, sys.stderr):
        try:
            luong.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass  # luồng bị thay bằng thứ không reconfigure được: thà chạy tiếp


def _chay_cli_preflight(args: list[str]) -> int:
    loai, du = _phan_tich_preflight(args)
    if loai == "err":
        with contextlib.suppress(BrokenPipeError, OSError): print(f"CHAN [{MA_THAM_SO}]: preflight: {du}", file=sys.stderr)
        return MA_THAM_SO
    try:
        sys.stdout.write(_PREFLIGHT_HELP) if loai == "help" else None; ma = MA_OK if loai == "help" else _thuc_thi_preflight(*du); sys.stdout.flush(); return ma
    except (BrokenPipeError, OSError):
        with contextlib.suppress(OSError): fd = os.open(os.devnull, os.O_WRONLY); os.dup2(fd, 1); os.close(fd)
        return 141


def main(argv=None) -> int:
    _cung_hoa_dau_ra()
    ds_argv = sys.argv[1:] if argv is None else list(argv)
    if ds_argv[:1] == ["preflight"] or ds_argv[:2] == ["--", "preflight"]: return _chay_cli_preflight(ds_argv[1 + (ds_argv[0] == "--"):])
    a = build_parser().parse_args(argv)
    if getattr(a, "lenh", None) and a.lenh and a.lenh[0] == "--":
        a.lenh = a.lenh[1:]
    try:
        if a.lenh_con not in ("run", "doctor", "chuan-bi", "preflight"):
            os.environ.pop("CODEX_AUTH_JSON", None)
        ma = a.fn(a)
    except Chan as e:
        # In lỗi cũng có thể vỡ ống (stderr gộp vào ống rồi bị cắt). `except
        # BrokenPipeError` bên dưới là ANH EM của `except Chan`, KHÔNG bọc thân
        # nó — nên câu print này mà ném thì traceback thô rơi ra ngoài.
        try:
            print(f"CHAN [{e.ma}]: {e.thong_diep}", file=sys.stderr)
        except (BrokenPipeError, OSError):
            pass
        ma = e.ma
    except BrokenPipeError:
        # Tới đây nghĩa là ống vỡ ở chỗ KHÔNG qua `_in_an_toan`, nên chưa có kết
        # luận nào để giữ. 141 = 128+SIGPIPE, khác 0 nên không báo thành công oan.
        ma = 141
    # Ống đã đóng thì lúc dọn dẹp Python cũng không flush được, và ngoại lệ ở đó
    # KHÔNG ai bắt: nó in "Exception ignored" rồi ĐỔI mã thoát thành 120. Trỏ fd 1
    # sang devnull để mã ta vừa quyết định là mã thật sự đi ra ngoài.
    try:
        sys.stdout.flush()
    except (BrokenPipeError, OSError):
        try:
            os.dup2(os.open(os.devnull, os.O_WRONLY), 1)
        except OSError:
            pass
    return ma


if __name__ == "__main__":
    sys.exit(main())

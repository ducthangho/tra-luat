#!/usr/bin/env python3
"""Thu provenance CI §10.2.2 từ REST và log job — packet #899 (wp899 P-A), đặc tả `ops/specs/wp899-r4.md` (thay r3).

`thu --repo o/r --run ID --attempt N --out DIR` ghi bốn mốc TÁCH BẠCH (Run · Checkout · Gate output · Workflow definition)
vào `DIR/provenance.yaml`. Chỉ REST; mọi lời gọi mạng đi qua MỘT hàm tiêm vào `goi(url) -> (mã HTTP, byte)` để test chạy
offline. Năm trạng thái §10.2.3: thiếu dữ liệu là `not_measured`, không bao giờ là `passed`. Mốc Workflow definition luôn
`not_measured` (GraphQL bị chặn trong phiên Claude; việc của P-B). SHA checkout đọc từ LOG, không lấy `head_sha` của REST.
r3 (F02): kịch bản của bước lấy từ `run:` của workflow tại SHA checkout ĐÃ ĐO (`git cat-file blob <sha>:<path REST>`). r4 (F02):
bước của mỗi nhóm log được ĐỊNH DANH qua REST `steps[]` + vị trí (`ghep_buoc`), không tìm ứng viên trùng chữ trên toàn workflow. Gốc tin là nội dung tại SHA ấy — workflow tại SHA vốn quyết định được mọi output, công cụ không chống nó.
Thoát: 0 không mốc nào `failed` · 12 có `failed` · 2 sai đối số · 3 REST khác 2xx (in nguyên mã). LUÔN in `NOT_MEASURED: <n>`;
rc 2/3 không sinh provenance nên cả bốn mốc là chưa đo (`NOT_MEASURED: 4` kèm `PROVENANCE: khong_sinh`).
"""
import argparse, base64, binascii, datetime, errno, hashlib, importlib.util, io, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request, zipfile
import zlib
from pathlib import Path

import yaml

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="backslashreplace")

ROOT = Path(__file__).resolve().parent.parent
CI_DANG_KY = ROOT / ".claude/dev/ci_dang_ky_test.py"
API = "https://api.github.com"
TRANG = 100
TRANG_TOI_DA = 1000
TS = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?Z"   # ASCII: `\d` khớp cả chữ số Unicode
RE_DONG = re.compile(rf"^({TS}) ?(.*)$")
RE_SHA = re.compile(rf"^{TS} ([0-9a-f]{{40}})$")
RE_GIO = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
RE_ANSI = re.compile(r"\x1b\[[0-9;]*m")
RE_HEX40 = re.compile(r"^[0-9a-f]{40}$")
RE_OID_B = re.compile(rb"[0-9a-f]{40}|[0-9a-f]{64}")   # F13: OID SHA-1/SHA-256 dạng bytes (dòng tree/parent của commit)
RE_REPO = re.compile(r"^[\w.-]+/[\w.-]+$")
LY_DO_WD = "graphql_bi_chan_trong_phien_claude; cho P-B"
# CI-PROVENANCE-WD r1 (Issue #1094): mốc Workflow definition đo bằng `do-wd` trong Actions, nhập bằng `thu --wd-run`.
WF_WD = ".github/workflows/ops-do-workflow-definition.yml"
WF_DG = ".github/workflows/ops-danh-gia-gate.yml"
RE_DG_ID = re.compile(r"[1-9][0-9]*")
RE_DG_HEADER = re.compile(
    r"# Danh gia Gate output run ([1-9][0-9]*) attempt ([1-9][0-9]*) head ([0-9a-f]{40})"
    r" — luat dau hieu duong THEO BUOC \(danh_gia_gate\.py sha256 ([0-9a-f]{64})\)"
)
RE_URL_WD = re.compile(r"^https://github\.com/([\w.-]+/[\w.-]+)/blob/([0-9a-f]{40})/(.+)$")
KHOA_WD = {"schema", "repo", "run_id", "loi_graphql", "nguon", "trang_thai", "ly_do", "run_attempt_luc_do", "event", "node_id", "head_sha_rest",
           "run_number", "created_at", "path", "repository_file_url", "check_suite_commit", "oid_dinh_nghia", "blob", "sha256"}   # schema `passed` cố định
SU_KIEN_SO_OID = ("push", "workflow_dispatch", "schedule")   # chỉ các event này mới bắt OID định nghĩa = head_sha = check-suite
RE_TOKEN = re.compile(r"(gh[pousr]_[A-Za-z0-9]{8,}|github_pat_[A-Za-z0-9_]{8,})")
GQL_WD = ("query($id: ID!) { node(id: $id) { ... on WorkflowRun { databaseId runNumber createdAt "
          "file { path repositoryFileUrl } checkSuite { commit { oid } } } } }")
KET_BUOC = ("success", "failure", "cancelled", "skipped", "neutral")
LOI_JOB = ("failure", "cancelled", "timed_out", "action_required", "startup_failure", "stale")
RE_CHECK_RUN = re.compile(r"^https://api\.github\.com/repos/[\w.-]+/[\w.-]+/check-runs/[1-9]\d*$")
# Lời gọi python DUY NHẤT tính là bằng chứng (danh sách CHO PHÉP): cả dòng logic là `[VAR=… ]python[ver] [cờ không đối số…]
# [./]<script>.py` — KHÔNG đối số sau script (r3 Q4), không nháy/toán tử/chú thích. Nhóm 1 = tiền tố `VAR=` (⇒ chặn chế độ).
RE_LOI_GOI = re.compile(r"^((?:[A-Za-z_]\w*=[\w./:-]*\s+)*)(?:[\w./-]*/)?python(?:\d+(?:\.\d+)*)?(?:\s+-[BuIsSEOqb]+)*"
                        r"\s+(?:\./)?([\w.-]+(?:/[\w.-]+)*\.py)$")
KHOA_BUOC = {"name", "id", "if", "run", "shell", "timeout-minutes", "continue-on-error"}   # CHO PHÉP; env/working-directory… ⇒ chặn

# #1584 r8: chỉ đo hai ma trận trong đúng blob đã replay.
WF_MANH = ".github/workflows/ci.yml"
BLOB_WF_MANH = "a1db88d9433fd548e36dcd598a63135f5fac7b73"
TEP_MANH = "gate-output-shards.json"
LOI_MANH = ("failure", "cancelled", "timed_out", "action_required", "startup_failure")
SO_MANH, SO_CA = r"(0|[1-9][0-9]*)", r"([1-9][0-9]*)"
TIEN_TO_MANH = ("MẢNH: ca ", "targeted_mutant_gate MANH ")
RE_MO_NHANH = re.compile(rf"targeted_mutant_gate MANH ([0-7])/8: {SO_CA} muc — KHONG phai full mutant audit")
RE_RC_MANH = re.compile(r"(?:^|(?<=[ ·]))rc=([+-]?[0-9]+)(?=$|[ ·])")
MA_TRAN_MANH = (
    ("packet_loop_shard", "gate-packet-loop-manh", "packet-loop selftest", 16,
     re.compile(rf"MẢNH: ca {SO_MANH}/16 · đột biến - · {SO_CA}/{SO_CA} ca · 0 lượt đột biến · carrier=(?:có|không) · {SO_MANH}s · rc=0")),
    ("targeted_mutant_shard", "gate-nhanh-manh", "chạy mảnh nhanh_don_duoc (targeted_mutant_gate)", 8,
     re.compile(rf"targeted_mutant_gate MANH {SO_MANH}/8: rc=0 · passed {SO_CA}/{SO_CA}")),
)

# wp1627 (đặc tả `ops/specs/wp1627.md` r4): Gate output cho MỘT bước VẬN HÀNH chỉ định. Danh sách CHO PHÉP nằm ở đây, người gọi
# không truyền được regex hay `env`. `buoc` so TRỌN với dict bước YAML tại SHA checkout (D3); `header` = các dòng không màu
# giữa khối in lại và `##[endgroup]` (mục kết thúc bằng `: ` so tiền tố — giá trị bị runner che).
BUOC_VAN_HANH = (
    {"path": ".github/workflows/canh-do-lien-tiep.yml", "job": "canh", "script": "ops/canh_do_lien_tiep.py",
     "buoc": {"run": "python3 ops/canh_do_lien_tiep.py", "env": {"GH_TOKEN": "${{ github.token }}"}},
     "header": ("shell: /usr/bin/bash -e {0}", "env:", "  GH_TOKEN: "), "dau_duong": r'^\{.*"quyet_dinh": "[a-z_]+".*\}$'},
)
BIEN_POST, BIEN_DON = "Post job cleanup.", "Cleaning up orphan processes"   # biên teardown: đo 25/25 log thật 11-12-2026 (đặc tả B5)
TEP_VH = "buoc-van-hanh.payload.txt"

def _so(v, nho=0):
    return type(v) is int and v >= nho   # `bool` là con của `int`: `type(...) is int` loại True/False

def _chuoi(v):
    return type(v) is str and v.strip() != ""

RUN_BAT_BUOC = {"id": lambda v: _so(v, 1), "run_attempt": lambda v: _so(v, 1), "event": _chuoi, "path": _chuoi,
                "head_sha": lambda v: _chuoi(v) and bool(RE_HEX40.fullmatch(v)), "check_suite_id": lambda v: _so(v, 1)}
JOB_BAT_BUOC = {"name": _chuoi, "runner_id": lambda v: _so(v, 1), "runner_name": _chuoi, "conclusion": lambda v: v == "success",
                "labels": lambda v: type(v) is list and bool(v) and all(_chuoi(x) for x in v),
                "check_run_url": lambda v: _chuoi(v) and bool(RE_CHECK_RUN.fullmatch(v)), "steps": lambda v: type(v) is list and bool(v)
                and all(type(b) is dict and _chuoi(b.get("name")) and b.get("conclusion") in KET_BUOC for b in v)}
ART_BAT_BUOC = {"name": _chuoi, "size_in_bytes": _so, "expired": lambda v: type(v) is bool,
                "digest": lambda v: v is None or (_chuoi(v) and v.startswith("sha256:"))}
KHONG_SINH = "NOT_MEASURED: 4\nPROVENANCE: khong_sinh (ca bon moc chua do)"

class LoiRest(Exception):
    def __init__(self, ma, url):
        super().__init__(f"REST {ma} {url}")
        self.ma, self.url = ma, url

class _KhongChuyenHuong(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None

def goi_that(url):
    """GET REST. Log job trả 302 sang kho blob: theo TAY và KHÔNG mang token sang host khác."""
    tk = next((os.environ[k] for k in ("GITHUB_PAT", "GH_TOKEN", "GITHUB_TOKEN") if os.environ.get(k)), None)
    hd = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if tk:
        hd["Authorization"] = f"Bearer {tk}"
    yeu_cau, mo = urllib.request.Request(url, headers=hd), urllib.request.build_opener(_KhongChuyenHuong).open
    for _ in range(2):   # lượt 2 (nếu có) là URL chuyển hướng: cùng hợp đồng lỗi, chuỗi trần nên không có header token
        try:
            with mo(yeu_cau, timeout=120) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            loc = e.headers.get("Location") if e.code in (301, 302, 303, 307, 308) else None
            if not loc or mo is urllib.request.urlopen:
                return e.code, b""
            yeu_cau, mo = loc, urllib.request.urlopen
        except (urllib.error.URLError, OSError) as e:
            raise LoiRest(f"khong_ket_noi ({e})", url)

def gql_that(truy_van, bien):
    """POST GraphQL; trả (mã HTTP, byte). Token như `goi_that`, không in."""
    tk = next((os.environ[k] for k in ("GITHUB_PAT", "GH_TOKEN", "GITHUB_TOKEN") if os.environ.get(k)), None)
    hd = {"Accept": "application/vnd.github+json", "Content-Type": "application/json"} | ({"Authorization": f"Bearer {tk}"} if tk else {})
    yc = urllib.request.Request(f"{API}/graphql", data=json.dumps({"query": truy_van, "variables": bien}).encode(), headers=hd)
    try:
        with urllib.request.urlopen(yc, timeout=120) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except (urllib.error.URLError, OSError):
        return 0, b""

def lay(goi, url):
    ma, byte = goi(url)
    if not (isinstance(ma, int) and 200 <= ma < 300):
        raise LoiRest(ma, url)
    return byte

def lay_json(goi, url):
    """(đối tượng, byte nguyên văn)."""
    byte = lay(goi, url)
    try:
        return json.loads(byte), byte
    except ValueError:
        raise LoiRest("than_khong_phai_json", url)

def lay_trang(goi, url, khoa):
    """Đọc tới trang NGẮN hơn `TRANG`. Đủ ⇔ số ID DUY NHẤT = `total_count` và total không đổi giữa trang; thiếu, trùng,
    total đổi hay chạm `TRANG_TOI_DA` ⇒ `du: False` (không suy gì về phần thiếu; mốc tập hợp `not_measured`)."""
    ds, ids, tong, trang, du = [], set(), None, 1, True
    try:
        while True:
            d = lay_json(goi, f"{url}?per_page={TRANG}&page={trang}")[0]
            if not (_so(d["total_count"]) and type(d[khoa]) is list and all(type(x) is dict and _so(x["id"], 1) for x in d[khoa])):
                raise TypeError(f"total_count/{khoa}/id sai kiểu")
            du, tong = du and tong in (None, d["total_count"]), d["total_count"]
            for x in d[khoa]:
                du = du and x["id"] not in ids
                if x["id"] not in ids:
                    ids.add(x["id"])
                    ds.append(x)
            if len(d[khoa]) < TRANG or trang >= TRANG_TOI_DA:   # đọc tới trang NGẮN: total trang đầu có thể khai thấp
                return {"total_count": tong, khoa: ds, "du": du and len(ids) == tong and len(d[khoa]) < TRANG}
            trang += 1
    except (KeyError, TypeError) as e:
        raise LoiRest(f"than_sai_dang ({e!r})", url)

def tap(d, khoa, bat_buoc=None):
    sai = sorted({k for x in d[khoa] for k, hop_le in (bat_buoc or {}).items() if not hop_le(x.get(k))})
    return {"trang_thai": "passed" if d["du"] and not sai else "not_measured", "total_count": d["total_count"],
            "so_id": len(d[khoa]), "truong_sai": sai}

def doc_moi(duong=CI_DANG_KY):
    """`MOI` và `bang_chung_xanh` đọc bằng IMPORT sổ đăng ký — một nguồn, không chép bảng."""
    spec = importlib.util.spec_from_file_location("ci_dang_ky_cho_provenance", duong)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return dict(m.MOI), m.bang_chung_xanh

def git_cuc_bo(sha, goc=ROOT):
    """parents/tree của commit trong kho cục bộ; không có object (hoặc không phải commit) ⇒ None.
    F13 (#955 review A): đọc BYTES — message/author không phải UTF-8 là commit HỢP LỆ; chỉ giải mã dòng tree/parent, và chỉ khi là OID hex.
    #978 review lượt 1: loại object đọc từ CHÍNH lời gọi `--batch` (không peel tag; blob dạng commit ⇒ None), và tách
    header theo LF của định dạng Git — `splitlines()` tách cả CR nằm TRONG author thành một dòng `parent` giả."""
    if type(sha) is not str:   # nhiều dòng (`a\nb`) ⇒ `--batch` trả nhiều object ⇒ lệch kích thước bên dưới ⇒ None
        return None
    try:
        r = subprocess.run(["git", "-C", str(goc), "cat-file", "--batch"], input=sha.encode() + b"\n", capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError, UnicodeEncodeError):
        return None
    dau, _, than = r.stdout.partition(b"\n")
    loai = dau.split(b" ")
    if r.returncode != 0 or len(loai) != 3 or loai[1] != b"commit" or not loai[2].isdigit() or len(than) != int(loai[2]) + 1:
        return None
    dong = than[:int(loai[2])].split(b"\n\n", 1)[0].split(b"\n")
    tree, cha = [x[5:] for x in dong if x.startswith(b"tree ")], []
    for x in dong[1:]:   # lượt 3: ngữ pháp Git — `parent` là dãy LIỀN SAU dòng `tree` đầu; `parent` sau committer/header mở rộng không phải cha
        if not x.startswith(b"parent "):
            break
        cha.append(x[7:])
    if len(tree) != 1 or not dong[0].startswith(b"tree ") or not all(RE_OID_B.fullmatch(x) for x in tree + cha):
        return None
    return {"tree": tree[0].decode("ascii"), "parents": [x.decode("ascii") for x in cha]}

def git_blob(sha, path, goc=ROOT):
    """Văn bản blob `<sha>:<path>` trong kho cục bộ; thiếu object/tệp, không phải blob hay không UTF-8 ⇒ None."""
    try:
        r = subprocess.run(["git", "-C", str(goc), "cat-file", "blob", f"{sha}:{path}"], capture_output=True, timeout=60)
        return r.stdout.decode("utf-8") if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError, UnicodeDecodeError):
        return None

def _env_chan(d):   # CÓ khoá `env:` mà giá trị không phải dict (biểu thức, null — D01) hoặc có khoá `CI_DANG_KY_*` ⇒ không biết chế độ
    return "env" in d and (type(d["env"]) is not dict or any(str(k).startswith("CI_DANG_KY_") for k in d["env"]))

def doc_wf(van):
    """Workflow tại SHA (`yaml.safe_load`); hỏng, không phải dict hay `jobs` không phải dict ⇒ None."""
    try:
        wf = yaml.safe_load(van)
    except Exception:   # r4 lượt 8–10: SafeLoader ném CẢ lớp ngoài YAMLError (RecursionError, ValueError, KeyError, IndexError,
        return None   # AttributeError, OverflowError…); `try` chỉ bọc đúng một lời gọi parse dữ liệu không tin cậy ⇒ không đọc được
    return wf if type(wf) is dict and type(wf.get("jobs")) is dict else None

def ghep_job(ten, wf):
    """r4 (d): khoá DUY NHẤT `k` mà tên job REST bằng `k`, bằng `name:` nguyên văn (không `${{`), hoặc là `<k|name> (<…>)`."""
    khop = [k for k, j in wf["jobs"].items() if type(ten) is str and type(j) is dict and any(
        type(x) is str and x and "${{" not in x and re.fullmatch(re.escape(x) + r"(?: \(.*\))?", ten) for x in (k, j.get("name")))]
    return khop[0] if len(khop) == 1 else None

def ten_du_kien(s):   # tên REST mà bước YAML phải mang: `name:` nguyên văn, không thì `Run <dòng đầu run:>` / `Run <uses>`
    if "name" in s:
        return s["name"] if _chuoi(s["name"]) and "${{" not in s["name"] else None
    v = s.get("run", s.get("uses"))
    return "Run " + v.split("\n")[0] if _chuoi(v) else None

def _gio(v):   # `YYYY-MM-DDTHH:MM:SSZ` → datetime; sai dạng HAY sai lịch ⇒ None. Header log cắt về giây TRƯỚC khi gọi
    try:
        return datetime.datetime.strptime(v[:19], "%Y-%m-%dT%H:%M:%S") if type(v) is str and RE_GIO.fullmatch(v) else None
    except ValueError:
        return None

def ghep_buoc(job, buoc, wf, ly_do_wf):
    """r4 F02: ĐỊNH DANH bước của nhóm log — job REST → MỘT job YAML (d); nhóm i → bước REST đã chạy thứ i → bước YAML cùng vị trí,
    kèm (a) số đếm ba mức · (b) tên · (c) giờ cắt về giây ∈ [started_at, completed_at]. Vế hỏng ⇒ CẢ job không marker (`None`)."""
    def hong(ly_do):
        return {"trang_thai": "not_measured", "ly_do": ly_do, "so_buoc": len(buoc)}, None
    if wf is None:
        return hong(ly_do_wf)
    k, st = ghep_job(job.get("name"), wf), job.get("steps")
    sy = wf["jobs"][k].get("steps") if k else None
    if k is None or "uses" in wf["jobs"][k] or type(sy) is not list or not all(type(s) is dict for s in sy):   # Q8: job gọi lại
        return hong("d_job_yaml_khong_duy_nhat")
    if not (type(st) is list and all(type(s) is dict and _so(s.get("number"), 1) for s in st)
            and len({s["number"] for s in st}) == len(st)):
        return hong("steps_rest_sai_dang")
    ung = [s for s in sorted(st, key=lambda s: s["number"]) if s.get("name") not in ("Set up job", "Complete job")
           and not str(s.get("name")).startswith("Post ")]
    chay = [i for i, s in enumerate(ung) if s.get("conclusion") != "skipped"]
    if len(buoc) != len(chay):
        return hong("a_so_nhom_khac_so_buoc_rest_chay")
    if len(ung) != len(sy):
        return hong("a_so_buoc_rest_khac_so_buoc_yaml")
    if any(not _chuoi(s.get("name")) or s.get("name") != ten_du_kien(y) for s, y in zip(ung, sy)):
        return hong("b_ten_buoc_lech")
    if not all((a := _gio(ung[i].get("started_at"))) and (z := _gio(ung[i].get("completed_at")))
               and (h := _gio(b["gio"])) and a <= h <= z for b, i in zip(buoc, chay)):
        return hong("c_gio_header_ngoai_cua_so")
    return {"trang_thai": "passed", "so_buoc": len(buoc)}, [(k, i) for i in chay]

def chan_buoc(wf, k, i):
    """r4 Q7: chặn chế độ của CHÍNH bước `i` job `k`: khoá ngoài `KHOA_BUOC`, `shell:` lạ, `defaults:`/`env:` lạ mức job/workflow, `run:`
    ĐỨNG TRƯỚC trong CÙNG job nhắc `GITHUB_ENV`/`GITHUB_PATH`. Bước `uses:` đứng trước là giới hạn khai, không chặn."""
    j, s = wf["jobs"][k], wf["jobs"][k]["steps"][i]
    return bool("defaults" in wf or _env_chan(wf) or "defaults" in j or _env_chan(j) or set(s) - KHOA_BUOC
                or s.get("shell", "bash") not in ("bash", "pwsh", "sh")
                or any(re.search("GITHUB_(ENV|PATH)", str(t.get("run", ""))) for t in j["steps"][:i]))

def than(dong):
    m = RE_DONG.match(dong)
    return RE_ANSI.sub("", m.group(2) if m else dong)

def doc_sha_checkout(dong):
    """Dòng ngay sau lệnh git có đuôi ` log -1 --format=%H`, khớp NGUYÊN dòng `<timestamp> <40 hex>`."""
    sha = []
    for i, d in enumerate(dong[:-1]):
        t = than(d)
        if t.startswith("[command]") and t.endswith(" log -1 --format=%H"):
            k = RE_SHA.fullmatch(dong[i + 1])
            if k:
                sha.append(k.group(1))
    return sha

def moc_checkout(sha_ds, event, head, git):
    r = {"dong_sha": sha_ds}
    if not sha_ds:
        return r | {"trang_thai": "not_measured", "ly_do": "khong_co_dong_sha_checkout"}
    if len(set(sha_ds)) > 1:
        return r | {"trang_thai": "failed", "ly_do": "nhieu_sha_checkout_khac_nhau"}
    sha = sha_ds[0]
    obj = git(sha)
    r |= {"sha": sha, "parents": obj["parents"] if obj else "not_measured", "tree": obj["tree"] if obj else "not_measured"}
    if not (RUN_BAT_BUOC["event"](event) and RUN_BAT_BUOC["head_sha"](head)):
        return r | {"trang_thai": "not_measured", "ly_do": "REST_thieu_event_hoac_head_sha"}
    if sha == head:
        return r | {"trang_thai": "passed", "doi_chieu": "sha_bang_head_sha"}
    if event == "pull_request":
        if not obj:
            return r | {"trang_thai": "not_measured", "ly_do": "khong_co_object_de_doi_chieu_parents"}
        if head in obj["parents"]:
            return r | {"trang_thai": "passed", "doi_chieu": "head_sha_trong_parents_merge_tong_hop"}
    return r | {"trang_thai": "failed", "ly_do": f"sha_checkout_lech_head_sha ({event})"}

def tach_buoc(dong, *, manh=False):
    """[{lenh, gio, in_lai, hop_le, phan}]: nhóm = từ `##[group]Run <lệnh>` tới trước `##[group]Run` kế; `gio` = timestamp header.
    `gio` cắt về giây. `in_lai` = dòng `36;1m` LIỀN sau header, bỏ ANSI — CHỈ để đối chiếu, KHÔNG làm kịch bản (M10). `hop_le` = cấu trúc đo trên 226/226
    nhóm thật (màu đầu = header, kế khối màu là `shell: `, không màu sau đó, có `##[endgroup]`, r4: không `##[group]` lồng trong vùng
    nhóm đang mở). `phan` = sau `##[endgroup]`, nơi duy nhất đo marker."""
    buoc = []
    for d in dong:
        m = RE_DONG.fullmatch(d) if manh else None
        t = (m[2] if m else d) if manh else than(d)
        if t.startswith("##[group]Run ") and (not manh or m):
            buoc.append({"lenh": t[len("##[group]Run "):], "in_lai": [], "phan": [], "mo": True, "ok": True, "tien_to": True,
                         "gio": d[:19] + "Z"})
        elif buoc and (b := buoc[-1])["mo"]:
            mau = "\x1b[36;1m" in d
            if t == "##[endgroup]":   # nguyên văn: 753/753 dòng đóng trên 37 log thật (đo 25-10-2026)
                if not manh or m:
                    b["mo"] = False
                else:
                    b["ok"] = False
            elif mau and b["tien_to"]:
                b["in_lai"].append(RE_ANSI.sub("", t) if manh else t)
            else:
                b["ok"], b["tien_to"] = b["ok"] and not mau and not t.startswith("##[group]") and (  # r4 Q6: nhóm lồng ⇒ hỏng
                    not b["tien_to"] or t.startswith("shell: ")), False
        elif buoc:
            buoc[-1]["phan"].append(d if manh else t)
    return [b | {"hop_le": not b["mo"] and b["ok"] and not b["tien_to"] and b["in_lai"][:1] == [b["lenh"]]} for b in buoc]

def dong_logic(lenh):
    """Nối dòng kết thúc bằng `\\` thành MỘT dòng logic — một đối số nằm ở dòng nối không thành lệnh riêng."""
    ra, noi = [], ""
    for d in lenh:
        noi += d[:-1] + " " if d.endswith("\\") else d
        if not d.endswith("\\"):
            ra.append(noi.strip())
            noi = ""
    return ra + ([noi.strip()] if noi else [])

def do_dau_duong(buoc, moi, xanh, wf, ghep):
    """(kết quả, số bước XÁC THỰC). Nhóm i chỉ xét qua bước YAML `ghep` ĐỊNH DANH cho nó (r4): `run:` là chuỗi, KHÔNG `uses:` (Q8),
    khối in lại hợp lệ BẰNG NGUYÊN VĂN `run:` của CHÍNH bước ấy, TOÀN KHỐI là lời gọi tối giản. `chan_buoc` hoặc `VAR=` ⇒ lời gọi
    `MOI` ra `not_measured` (`che_do_khong_xac_dinh`); còn lại áp ĐÚNG regex `MOI` lên phần log của CHÍNH nhóm ấy."""
    kq, so = [], 0
    for b, (k, i) in zip(buoc, ghep or []):
        s = wf["jobs"][k]["steps"][i]
        run = s.get("run") if "uses" not in s else None
        if not (type(run) is str and b["hop_le"] and run.rstrip("\n") == "\n".join(b["in_lai"])):
            continue
        so += 1
        goi = [RE_LOI_GOI.fullmatch(d) for d in dong_logic(run.rstrip("\n").split("\n")) if d]
        chan = chan_buoc(wf, k, i) or any(g and g[1] for g in goi)
        for duong in dict.fromkeys([g[2] for g in goi] if goi and all(goi) else []):
            muc = {"lenh": b["lenh"], "duong_dan": duong}
            if duong not in moi or chan:
                kq.append(muc | {"trang_thai": "not_measured", "ly_do": "khong_co_trong_MOI" if duong not in moi else "che_do_khong_xac_dinh"})
            else:
                van = "\n".join(b["phan"]) + "\n"
                k = re.search(moi[duong], van, re.M) if (ok := xanh(van, moi[duong])) else None
                kq.append(muc | {"trang_thai": "passed" if ok else "failed", "dong_khop": k.group(0).splitlines() if k else []})
    return kq, so

def moc_gate(job, dong, moi, xanh, wf=None, ly_do_wf=""):
    hop = {k: hop_le(job.get(k)) for k, hop_le in JOB_BAT_BUOC.items()}   # chiếu CHỈ trường đã hợp lệ: không ném với kiểu lạ
    r = {"job_id": job["id"], "name": job.get("name"), "check_run_id": job["check_run_url"].rsplit("/", 1)[-1] if hop["check_run_url"]
         else None, "labels": job.get("labels"), "runner_id": job.get("runner_id"), "runner_name": job.get("runner_name"),
         "conclusion": job.get("conclusion"),
         "buoc": [{"name": s["name"], "conclusion": s["conclusion"]} for s in job["steps"]] if hop["steps"] else "not_measured"}
    if job.get("conclusion") == "skipped":
        return r | {"trang_thai": "skipped"}
    if job.get("runner_id") == 0:
        return r | {"trang_thai": "not_run"}
    anh = [than(d)[len("Image: "):] for d in dong if than(d).startswith("Image: ")]
    gh, ghep = ghep_buoc(job, buoc := tach_buoc(dong), wf, ly_do_wf)
    dau, so = do_dau_duong(buoc, moi, xanh, wf, ghep)
    thieu = [k for k, ok in hop.items() if not ok]
    r |= {"image": anh[0] if anh else "not_measured", "dau_duong": dau, "thieu": thieu, "ghep_buoc": gh, "kich_ban": {"buoc_xac_thuc": so} | (
        {"trang_thai": "not_measured", "ly_do": ly_do_wf} if wf is None else {"trang_thai": "passed", "nguon": "run_tai_sha_checkout"})}
    tt = {x["trang_thai"] for x in dau}
    if job.get("conclusion") in LOI_JOB or "failed" in tt:
        return r | {"trang_thai": "failed"}
    return r | {"trang_thai": "not_measured" if thieu or "passed" not in tt else "passed"}

class _ChuoiNguyenVan(str):
    """Chuỗi ghi vào YAML ở dạng nháy kép: PyYAML chọn nháy đơn cho chuỗi có U+0085/U+2028/U+2029 rồi lúc đọc gập chúng thành dấu cách."""

yaml.SafeDumper.add_representer(_ChuoiNguyenVan, lambda d, v: d.represent_scalar("tag:yaml.org,2002:str", str(v), style='"'))

def _vh_dong(x):
    """Dòng khớp để ghi YAML: chuỗi nháy kép; dòng mang byte ngoài UTF-8 ⇒ byte (`!!binary`), bộ nạp YAML nào cũng đọc được (R9-F1)."""
    b = x.encode("utf-8", "surrogateescape")
    return _ChuoiNguyenVan(x) if b.decode("utf-8", "replace") == x else b

def khoi_van_hanh(khoa, ten, job_id=None):
    """Hình khối CỐ ĐỊNH ở mọi trạng thái (D7 r5): khoá vắng dữ liệu mang None / []."""
    return {"job_id": job_id, "job_khoa": khoa, "buoc": dict.fromkeys(("number", "started_at", "completed_at", "conclusion")) | {"name": ten},
            "payload": None, "dong_khop": [], "rc_suy_tu_conclusion": None}

def _vh_nhat_quan(job, wf2):
    """REST↔YAML có nhất quán không, KHÔNG cần log: hỏi chính `ghep_buoc` bằng nhóm GIẢ (không giờ) với số nhóm tăng dần tới khi nó
    hết từ chối vì số nhóm. Qua được các vế hình REST, job, số bước và TÊN ⇒ dừng ở vế giờ (nhóm giả không có giờ) hoặc đạt
    (không bước `run`). Trả lý do của đường cũ khi KHÔNG nhất quán, None khi nhất quán."""
    gh = {}
    for so in range(len(job["steps"]) + 1):
        gh = ghep_buoc(job, [{"gio": None}] * so, wf2, "workflow_tai_sha_khong_doc_duoc")[0]
        if gh.get("ly_do") != "a_so_nhom_khac_so_buoc_rest_chay":
            break
    return None if gh.get("trang_thai") == "passed" or gh.get("ly_do") == "c_gio_header_ngoai_cua_so" else gh.get("ly_do")

def _vh_log(job, dong, wf2, xanh, khoa, i, s, muc, kq):
    """Bằng chứng LOG của bước đích: (lý do hỏng | None, byte payload, kết quả đường cũ trên song sinh). Ghi `kq["payload"]` khi cắt được."""
    buoc = tach_buoc(dong)
    gh, ghep = ghep_buoc(job, buoc, wf2, "workflow_tai_sha_khong_doc_duoc")
    if ghep is None or (khoa, i) not in ghep:
        return gh.get("ly_do") or "buoc_khong_ghep_duoc", b"", []
    n = ghep.index((khoa, i))
    # vị trí header và `##[endgroup]` của nhóm n trong `dong`: CÙNG vị từ mở/đóng nhóm với `tach_buoc` (hàm ấy không bị sửa — D0 r5)
    a = [x for x, d in enumerate(dong) if than(d).startswith("##[group]Run ")][n]
    z = next((x for x in range(a + 1, len(dong)) if than(dong[x]) == "##[endgroup]"), len(dong))
    hd = [than(d) for d in dong[a + 1:z] if "\x1b[36;1m" not in d]
    if len(hd) != len(muc["header"]) or not all(h.startswith(e) if e.endswith(": ") else h == e for h, e in zip(hd, muc["header"])):
        return "che_do_khong_xac_dinh", b"", []
    than_ds = [than(d) for d in dong]
    if than_ds.count(BIEN_POST) != sum(1 for x in job["steps"] if type(x) is dict and str(x.get("name")).startswith("Post ")
                                       and x.get("conclusion") != "skipped") or than_ds.count(BIEN_DON) != 1:
        return "bien_teardown_khong_khop", b"", []
    pl = []
    for d in dong[z + 1:]:
        if than(d).startswith("##[group]Run ") or than(d) in (BIEN_POST, BIEN_DON):
            break
        pl.append(d)
    if not all(RE_DONG.fullmatch(d) for d in pl):
        return "payload_dong_khong_timestamp", b"", []
    dau_gio, cuoi_gio = _gio(s.get("started_at")), _gio(s.get("completed_at"))
    if not (dau_gio and cuoi_gio and all((g := _gio(d[:19] + "Z")) and dau_gio <= g <= cuoi_gio for d in pl)):
        return "payload_ngoai_cua_so", b"", []
    pt = [than(d) for d in pl]
    byte = "".join((m[2] if (m := RE_DONG.match(d)) else d) + "\n" for d in pl).encode("utf-8", "surrogateescape")   # D5: thân NGUYÊN VĂN (giữ mã màu); `pt` chỉ để phân loại và đo
    kq["payload"] = {"tep": TEP_VH, "sha256": hashlib.sha256(byte).hexdigest(), "so_dong": len(pt),
                     "so_nhom_con": sum(1 for x in pt if x.startswith("##[group]"))}
    sinh = [b | {"phan": pt} if c == n else b for c, b in enumerate(buoc)]   # D0: CẢ chuỗi ghép → đo chạy trên nhóm đích đã cắt biên
    gh, ghep = ghep_buoc(job, sinh, wf2, "workflow_tai_sha_khong_doc_duoc")
    if ghep is None or ghep[n:n + 1] != [(khoa, i)]:
        return gh.get("ly_do") or "buoc_khong_ghep_duoc", byte, []
    return None, byte, do_dau_duong([sinh[n]], {muc["script"]: muc["dau_duong"]}, xanh, wf2, [ghep[n]])[0]

def do_buoc_van_hanh(path, job, dong, wf, xanh, khoa, ten):
    """wp1627 D0–D9: (khối, byte payload). KHÔNG có bộ chốt riêng cho header/in lại/ghép: khối chỉ `passed` khi bước YAML bằng TRỌN
    một mục `BUOC_VAN_HANH` VÀ đường cũ (`ghep_buoc` → `do_dau_duong`) trả đúng một mục `passed` trên đầu vào SONG SINH (bước đích bỏ
    `env`, `MOI` chỉ có script của mục, phần log của nhóm = payload đã cắt biên). TÍNH DỮ KIỆN RỒI PHÁN theo bảng ưu tiên D9:
    (1) định danh từ REST + YAML, không cần log → (2) kết luận REST của bước → (3) job lỗi → (4) bằng chứng log → (5) dấu dương."""
    kq = khoi_van_hanh(khoa, ten, job.get("id"))
    def ra(tt, ly_do=None, pl=b"", **them):
        return kq | {"trang_thai": tt, "ly_do": ly_do} | them, pl
    jy, ct = wf["jobs"].get(khoa), None
    if type(job.get("steps")) is not list:   # REST sai dạng không được làm vỡ cả lượt thu
        return ra("not_measured", "steps_rest_sai_dang")
    if type(jy) is dict:
        ct = jy.get("strategy")
    if type(jy) is not dict or "${{" in str(jy.get("name", "")) or ("strategy" in jy and not (type(ct) is dict and "matrix" not in ct)):
        return ra("not_measured", "job_ma_tran_hoac_ten_bieu_thuc")   # mục 7: job ma trận / tên sinh từ biểu thức — ngoài phạm vi
    st = [s for s in job["steps"] if type(s) is dict and s.get("name") == ten]
    ys = [c for c, y in enumerate(jy.get("steps") or []) if type(y) is dict and ten_du_kien(y) == ten] if type(jy.get("steps")) is list else []
    if len(st) != 1 or len(ys) > 1:
        return ra("not_measured", "buoc_khong_duy_nhat")
    s, muc = st[0], [m for m in BUOC_VAN_HANH if m["path"] == path and m["job"] == khoa and ys and m["buoc"] == jy["steps"][ys[0]]]
    if len(muc) != 1:
        return ra("not_measured", "khong_co_trong_BUOC_VAN_HANH")
    muc, i = muc[0], ys[0]
    wf2 = wf | {"jobs": wf["jobs"] | {khoa: jy | {"steps": [{x: v for x, v in y.items() if x != "env"} if c == i else y
                                                             for c, y in enumerate(jy["steps"])]}}}
    if lech := _vh_nhat_quan(job, wf2):   # (1) REST và YAML mâu thuẫn ⇒ chưa định danh được bước, mọi kết luận REST chưa dùng được
        return ra("not_measured", lech)
    kq["buoc"] = {x: s.get(x) for x in ("number", "name", "started_at", "completed_at", "conclusion")}
    if s.get("status") != "completed":
        return ra("not_measured", "buoc_chua_xong")
    if s.get("conclusion") == "skipped":
        return ra("skipped")
    if s.get("conclusion") != "success":   # (2) lỗi bước theo REST là `failed` kể cả khi log không ghép được
        return ra("failed", "buoc_khong_success")
    hong, byte, dau = _vh_log(job, dong, wf2, xanh, khoa, i, s, muc, kq)
    xac_thuc = hong is None and len(dau) == 1 and dau[0]["trang_thai"] in ("passed", "failed")
    if xac_thuc:   # bước REST `success` trong ngữ cảnh đã xác thực (D3, header, đường cũ nhận lời gọi): độc lập với job và với dấu dương
        kq["rc_suy_tu_conclusion"] = 0
    if job.get("conclusion") in LOI_JOB:   # (3) job lỗi là `failed` kể cả khi log của bước không ghép được
        return ra("failed", "job_khong_success", byte)
    if hong:   # (4)
        return ra("not_measured", hong, byte)
    if job.get("conclusion") != "success":
        return ra("not_measured", "job_khong_success", byte)
    if not xac_thuc:
        return ra("not_measured", (dau[0].get("ly_do") if len(dau) == 1 else None) or "song_sinh_khong_dat", byte)
    if dau[0]["trang_thai"] == "failed":   # (5)
        return ra("failed", "thieu_dau_duong", byte)
    return ra("passed", None, byte, dong_khop=[_vh_dong(x) for x in RE_ANSI.sub("", byte.decode("utf-8", "surrogateescape")).split("\n")[:-1] if re.fullmatch(muc["dau_duong"], x)])

def dong_vat_ly(van):
    """Bỏ đúng CR thuộc CRLF. Giữ mọi ký tự khác và CR cuối nếu không có LF."""
    *dong, cuoi = van.split("\n")
    return [d.removesuffix("\r") for d in dong] + [cuoi]

def dau_manh(phan, mode, chi_so, mau):
    ung, sau, loi = [], 0, False
    for d in phan:
        m = RE_DONG.fullmatch(d)
        t = m[2] if m else d
        if not m and t.startswith(TIEN_TO_MANH + ("##[error]", "##[group]", "##[endgroup]")):
            return "not_measured", "step_unverified", None
        if t.startswith("##[group]"):
            sau += 1
        elif t == "##[endgroup]":
            sau -= 1
            if sau < 0:
                return "not_measured", "step_unverified", None
        loi |= t.startswith("##[error]")
        if t.startswith(TIEN_TO_MANH):
            ung.append(t)
    if sau:
        return "not_measured", "step_unverified", None
    if mode == "targeted_mutant_shard" and ung:
        mo = RE_MO_NHANH.fullmatch(ung[0])
        if mo and mo[1] == str(chi_so) and sum(bool(RE_MO_NHANH.fullmatch(d)) for d in ung) == 1:
            ung.pop(0)
    if loi or any(re.search("[1-9]", rc) for d in ung for rc in RE_RC_MANH.findall(d)):
        return "failed", "marker_invalid", None
    if len(ung) != 1:
        return "not_measured", "marker_missing_or_ambiguous", None
    m = mau.fullmatch(ung[0])
    if not m or m[1] != str(chi_so) or m[2] != m[3]:
        return "failed", "marker_invalid", None
    return "passed", None, ung[0]

def hang_manh(ds, log, wf, r, ma_tran, chi_so):
    mode, khoa, ten_buoc, tong, mau = ma_tran
    hang = {"mode": mode, "shard_index": chi_so, "shard_total": tong, "job_id": None, "step_number": None,
            "checkout_sha": None, "status": "not_measured", "reason": None, "marker": None}
    if len(ds) != 1:
        return hang | {"reason": "job_missing_or_ambiguous"}
    j = ds[0]
    if any(not _so(j.get(k), 1) or j[k] != r[rk] for k, rk in (("run_id", "id"), ("run_attempt", "run_attempt"))) or j.get("head_sha") != r["head_sha"]:
        return hang | {"reason": "job_identity_mismatch"}
    hang["job_id"] = j["id"]
    if j.get("conclusion") in LOI_MANH:
        return hang | {"status": "failed", "reason": "job_or_step_failed"}
    if (j.get("status"), j.get("conclusion")) != ("completed", "success"):
        return hang | {"reason": "step_unverified"}

    dong = dong_vat_ly(log.get(j["id"], ""))
    nhom = tach_buoc(dong, manh=True)
    _, ghep = ghep_buoc(j, nhom, wf, "")
    sy = wf["jobs"][khoa]["steps"]
    i_dich = next(i for i, s in enumerate(sy) if s.get("name") == ten_buoc)
    i_co = [i for i, s in enumerate(sy) if s.get("uses", "").startswith("actions/checkout@")]
    if len(i_co) != 1 or i_co[0] >= i_dich:
        return hang | {"reason": "checkout_unverified"}
    # Khi ghép cả job không đạt, vẫn phân biệt checkout hỏng với bước đích không đo được.
    checkout = [b for b in nhom if b["lenh"].startswith("actions/checkout@")]
    head = r["head_sha"]
    if (len(checkout) != 1 or checkout[0]["lenh"] != sy[i_co[0]]["uses"] or checkout[0]["mo"]
            or doc_sha_checkout(checkout[0]["phan"]) != [head] or doc_sha_checkout(dong) != [head]):
        return hang | {"reason": "checkout_unverified"}
    da_ghep = dict(zip(ghep or (), nhom))
    if ghep is None:
        return hang | {"reason": "step_unverified"}
    if da_ghep.get((khoa, i_co[0])) is not checkout[0]:
        return hang | {"reason": "checkout_unverified"}
    st = sorted(j["steps"], key=lambda s: s["number"])
    st = [s for s in st if s["name"] not in ("Set up job", "Complete job") and not s["name"].startswith("Post ")]
    if st[i_co[0]].get("conclusion") != "success":
        return hang | {"reason": "checkout_unverified"}
    hang["checkout_sha"] = head
    b, s = da_ghep.get((khoa, i_dich)), st[i_dich]
    if b is not None and s.get("conclusion") in LOI_MANH:
        return hang | {"status": "failed", "reason": "job_or_step_failed"}
    if b is None or (s.get("status"), s.get("conclusion")) != ("completed", "success"):
        return hang | {"reason": "step_unverified"}
    hang["step_number"] = s["number"]
    if (any(n["mo"] or n["lenh"] != sy[i].get("run", sy[i].get("uses", "")).split("\n", 1)[0]
            for n, (_, i) in zip(nhom, ghep))
            or not b["hop_le"] or "\n".join(b["in_lai"]) != sy[i_dich]["run"].rstrip("\n")):
        return hang | {"reason": "step_unverified"}
    tt, ly_do, dau = dau_manh(b["phan"], mode, chi_so, mau)
    return hang | {"status": tt, "reason": ly_do, "marker": dau}

def wf_do_manh(r, moc_run, jobs, git, wf):
    if (not jobs["du"] or moc_run["lech"] or {"id", "run_attempt", "head_sha"}.intersection(moc_run["thieu"])
            or (r.get("event"), r.get("status"), r.get("conclusion"), r.get("path")) != ("push", "completed", "success", WF_MANH)
            or not git(r["head_sha"])):
        return None
    van = wf(r["head_sha"], WF_MANH)
    return doc_wf(van) if van is not None and blob_cua(van.encode("utf-8")) == BLOB_WF_MANH else None

def thu(repo, run, attempt, goi, git, moi_tu=CI_DANG_KY, wf=git_blob, wd_run=None, dg_run=None, van_hanh=None):
    goc = f"{API}/repos/{repo}/actions"
    r, byte_run = lay_json(goi, f"{goc}/runs/{run}")
    if type(r) is not dict:
        raise LoiRest(f"than_sai_dang (run là {type(r).__name__})", f"{goc}/runs/{run}")
    jobs = lay_trang(goi, f"{goc}/runs/{run}/attempts/{attempt}/jobs", "jobs")
    arts = lay_trang(goi, f"{goc}/runs/{run}/artifacts", "artifacts")
    moi, xanh = doc_moi(moi_tu)
    moc_run = {"repo": repo, "run_id": r.get("id"), "run_attempt": r.get("run_attempt"), "event": r.get("event"), "head_sha":
               r.get("head_sha"), "loi_khai_rest_path": r.get("path"), "check_suite_id": r.get("check_suite_id"), "nguon": f"{goc}/runs/{run}"}
    thieu = [k for k, hop_le in RUN_BAT_BUOC.items() if not hop_le(r.get(k))]
    lech = [k for k, v in (("id", run), ("run_attempt", attempt)) if k not in thieu and r.get(k) != v]
    moc_run |= {"thieu": thieu, "lech": lech, "trang_thai": "failed" if lech else "not_measured" if thieu else "passed"}
    tep = {"run.json": byte_run, "jobs.json": json.dumps(jobs, ensure_ascii=False, indent=1).encode()}
    wf_manh = wf_do_manh(r, moc_run, jobs, git, wf)
    ten_manh = {f"{ma_tran[1]} (ubuntu-latest, {i})": (ma_tran, i)
                for ma_tran in MA_TRAN_MANH for i in range(ma_tran[3])} if wf_manh else {}
    jobs_manh, log_manh = {ten: [] for ten in ten_manh}, {}
    co, gate, log, ung_vh = [], [], {}, []
    for j in jobs["jobs"]:
        ten = j.get("name")
        la_manh = isinstance(ten, str) and ten in jobs_manh
        if la_manh:
            jobs_manh[ten].append(j)
        if j.get("conclusion") == "skipped" or j.get("runner_id") == 0:
            co.append({"job_id": j["id"], "name": j.get("name"), "trang_thai": "skipped" if j.get("conclusion") == "skipped" else "not_run"})
            gate.append(moc_gate(j, [], moi, xanh))
            continue
        byte = lay(goi, f"{goc}/jobs/{j['id']}/logs")
        van_log = byte.decode("utf-8", "replace")
        if la_manh:
            log_manh[j["id"]] = van_log
        dong = van_log.splitlines()
        co.append({"job_id": j["id"], "name": j.get("name")} | moc_checkout(doc_sha_checkout(dong), r.get("event"), r.get("head_sha"), git))
        sha = co[-1].get("sha") if co[-1]["trang_thai"] == "passed" else None   # CHỈ SHA checkout đã đo, không `head_sha`
        van = wf(sha, r["path"]) if sha and RUN_BAT_BUOC["path"](r.get("path")) else None
        wfd = doc_wf(van) if van is not None else None
        g = moc_gate(j, dong, moi, xanh, wfd, "sha_checkout_chua_do" if not sha else "workflow_tai_sha_khong_doc_duoc")
        gate.append(g)
        if van_hanh and wfd and ghep_job(j.get("name"), wfd) == van_hanh[0]:
            dv = dong_vat_ly(byte.decode("utf-8", "surrogateescape"))   # R8-F1: giải mã KHẢ NGHỊCH, byte ngoài UTF-8 không bị thay; R6-F1: dòng VẬT LÝ (LF/CRLF); `splitlines()` còn cắt ở U+0085/U+2028/U+2029 nằm TRONG một dòng JSON
            ung_vh.append((j, dv[:-1] if dv[-1] == "" else dv, wfd, co[-1]["trang_thai"]))
        khop = {k for x in g.get("dau_duong", []) for k in x.get("dong_khop", [])}
        trich = [d for i, d in enumerate(dong) if than(d).startswith(("##[group]Run ", "Image: ")) or than(d) in khop
                 or RE_SHA.match(d) or (i + 1 < len(dong) and RE_SHA.match(dong[i + 1]))]
        tep[f"jobs/{j['id']}.trich.txt"] = ("\n".join(trich) + "\n").encode()
        log[j["id"]] = {"sha256": hashlib.sha256(byte).hexdigest(), "bytes": len(byte), "trich": f"jobs/{j['id']}.trich.txt"}
    prov = {"schema": "ci_provenance/1", "cong_cu": "ops/ci_provenance.py", "nguon": "REST", "attempt_yeu_cau": attempt,
            "moc": {"run": moc_run, "checkout": co,
                    "gate_output": {"jobs": gate, "tap_jobs": tap(jobs, "jobs"), "tap_artifacts": tap(arts, "artifacts", ART_BAT_BUOC), "artifacts": [
                        {k: a.get(k) for k in ("id", "name", "digest", "size_in_bytes", "expired")} for a in arts["artifacts"]]},
                    "workflow_definition": {"trang_thai": "not_measured", "ly_do": LY_DO_WD, "loi_khai_rest_path": r.get("path")}},
            "log_day_du": log}
    wd_them = {}
    if wd_run is not None:
        prov["moc"]["workflow_definition"] = nhap_wd(goi, repo, run, r, wd_run, wd_them)
    if van_hanh:   # wp1627 D7: MỘT bộ (lượt, attempt, job, bước) và trạng thái bốn mốc trên CHÍNH bộ ấy
        trung = [j for j in jobs["jobs"] if ghep_job(j.get("name"), ung_vh[0][2]) == van_hanh[0]] if len(ung_vh) == 1 else []   # R4-F2: duy nhất trên CẢ danh sách
        nguon = ung_vh[0][0] if len(trung) == 1 else {}
        khop_bo = len(trung) == 1 and jobs["du"] and _so(nguon.get("run_id"), 1) and _so(nguon.get("run_attempt"), 1) and (
            nguon["run_id"], nguon["run_attempt"]) == (run, attempt)
        ly_do = ("khong_co_trong_BUOC_VAN_HANH" if not any(m["path"] == r.get("path") and m["job"] == van_hanh[0] for m in BUOC_VAN_HANH)
                 else "job_khong_xac_dinh" if len(trung) != 1 else "tap_jobs_khong_du" if not jobs["du"] else "job_khac_run_hoac_attempt")
        vh, pl = do_buoc_van_hanh(r.get("path"), *ung_vh[0][:3], xanh, *van_hanh) if khop_bo else (
            khoi_van_hanh(*van_hanh) | {"trang_thai": "not_measured", "ly_do": ly_do}, b"")
        bon = {"run": moc_run["trang_thai"], "checkout": ung_vh[0][3] if khop_bo else "not_measured",
               "workflow_definition": prov["moc"]["workflow_definition"]["trang_thai"], "gate_output": vh["trang_thai"]}
        du, lech = all(v == "passed" for v in bon.values()), "run_attempt_luc_do" in wd_them and wd_them["run_attempt_luc_do"] != attempt
        prov["moc"]["gate_output"]["buoc_van_hanh"] = {"run_id": run, "attempt": attempt} | vh | {   # lệch attempt ghi cả khi mốc khác rớt
            "bon_moc": bon, "du_bon_moc": du and not lech, "ly_do_bo": "wd_khac_attempt" if lech else None}
        tep[TEP_VH] = pl   # D1: có cờ thì LUÔN có tệp; không đo được payload ⇒ 0 byte và `payload: null` trong khối
    if dg_run is not None:
        prov["moc"]["gate_output"]["danh_gia"] = nhap_dg(goi, repo, run, attempt, moc_run, dg_run, tep)
    tep["provenance.yaml"] = yaml.safe_dump(prov, sort_keys=False, allow_unicode=True).encode()
    if wf_manh is not None:
        rows = [hang_manh(jobs_manh[ten], log_manh, wf_manh, r, ma_tran, i) for ten, (ma_tran, i) in ten_manh.items()]
        sidecar = {"schema": "gate_output_shards/1", "run_id": run, "attempt": attempt, "head_sha": r["head_sha"], "rows": rows}
        tep[TEP_MANH] = json.dumps(sidecar, ensure_ascii=False, indent=1).encode("utf-8")
    return prov, tep

def blob_cua(b):
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()

def tai_noi_dung(goi, repo, path, oid):
    """Bytes của `path` tại `oid` qua REST contents (base64). Lỗi HTTP ⇒ LoiRest; thân lạ ⇒ ValueError."""
    c = lay_json(goi, f"{API}/repos/{repo}/contents/{urllib.parse.quote(path)}?ref={oid}")[0]
    if type(c) is not dict or c.get("encoding") != "base64" or type(c.get("content")) is not str:
        raise ValueError("contents_khong_phai_base64")
    return base64.b64decode("".join(c["content"].split()), validate=True)

def do_wd(repo, run, goi, gql):
    """(JSON wd/1, rc). rc 0 passed · 12 failed · 3 not_measured. OID định nghĩa CHỈ lấy từ `repositoryFileUrl`."""
    kq = {"schema": "wd/1", "repo": repo, "run_id": run, "loi_graphql": [], "nguon": "ops/ci_provenance.py do-wd"}
    def ket(tt, ly_do=None, rc=0):
        kq.update(trang_thai=tt, ly_do=ly_do)
        return kq, rc
    try:
        r = lay_json(goi, f"{API}/repos/{repo}/actions/runs/{run}")[0]
    except LoiRest as e:
        return ket("not_measured", "phan_hoi_hong" if e.ma == "than_khong_phai_json" else f"rest_run_{e.ma}", 3)
    if type(r) is not dict or not all(RUN_BAT_BUOC[k](r.get(k)) for k in ("id", "run_attempt", "path", "head_sha", "event")) or not _chuoi(r.get("node_id")):
        return ket("not_measured", "phan_hoi_hong", 3)
    kq.update(run_attempt_luc_do=r.get("run_attempt"), event=r["event"], node_id=r["node_id"], head_sha_rest=r["head_sha"])
    ma, byte = gql(GQL_WD, {"id": r["node_id"]})
    if not (isinstance(ma, int) and 200 <= ma < 300):
        return ket("not_measured", f"graphql_http_{ma}", 3)
    try:
        d = json.loads(byte)
    except ValueError:
        return ket("not_measured", "phan_hoi_hong", 3)
    if type(d) is not dict:
        return ket("not_measured", "phan_hoi_hong", 3)
    if type(d.get("errors", [])) is not list:   # kiểm KIỂU trước giá trị: `0`/`false`/`{}` sai kiểu mà falsy cũng là hỏng
        return ket("not_measured", "phan_hoi_hong", 3)
    if d.get("errors"):
        kq["loi_graphql"] = [{"path": e.get("path"), "type": e.get("type"), "message": RE_TOKEN.sub("***", str(e.get("message", "")))[:300]}
                             for e in d["errors"] if type(e) is dict]
        return ket("not_measured", "graphql_errors", 3)
    n = d["data"].get("node", ...) if type(d.get("data")) is dict else ...   # `...` = THIẾU khoá ≠ null ⇒ hỏng, không phải *_null
    for khoa, ten in ((None, "node_null"), ("file", "file_null"), ("checkSuite", "checksuite_null")):
        if (v := n if khoa is None else n.get(khoa, ...)) is None:
            return ket("not_measured", ten, 3)
        if type(v) is not dict:
            return ket("not_measured", "phan_hoi_hong", 3)
    url, fp, cm = n["file"].get("repositoryFileUrl"), n["file"].get("path"), n["checkSuite"].get("commit")
    cso = cm.get("oid") if type(cm) is dict else None
    if not (_chuoi(url) and _chuoi(fp) and type(cso) is str and bool(RE_HEX40.fullmatch(cso)) and _so(n.get("databaseId"), 1) and _so(n.get("runNumber"), 1) and _chuoi(n.get("createdAt"))):
        return ket("not_measured", "phan_hoi_hong", 3)
    kq.update(run_number=n.get("runNumber"), created_at=n.get("createdAt"), path=fp, repository_file_url=url, check_suite_commit=cso)
    m = RE_URL_WD.fullmatch(url)
    if not m:
        return ket("not_measured", "url_khong_oid", 3)
    kq["oid_dinh_nghia"] = oid = m[2]
    so = [("databaseId", n.get("databaseId") == run), ("repo", m[1] == repo), ("url_path", m[3] == fp), ("file_path", fp == r["path"])]
    if r["event"] in SU_KIEN_SO_OID:
        so += [("oid_head_sha", oid == r["head_sha"]), ("oid_check_suite", cso == oid)]
    for ten, ok in so:
        if not ok:
            return ket("failed", ten, 12)
    try:
        b = tai_noi_dung(goi, repo, fp, oid)
    except LoiRest as e:
        return ket("not_measured", "phan_hoi_hong" if e.ma == "than_khong_phai_json" else f"blob_http_{e.ma}", 3)
    except (ValueError, binascii.Error):
        return ket("not_measured", "phan_hoi_hong", 3)
    kq.update(blob=blob_cua(b), sha256=hashlib.sha256(b).hexdigest())
    return ket("passed")

def nhap_wd(goi, repo, run, r, wd_run, them=None):
    """Mốc Workflow definition từ artifact của CHÍNH lượt `WF_WD` trên nhánh mặc định; tính lại blob/sha256. Không tin tệp tay."""
    def ko(buoc, truong):
        return {"trang_thai": "not_measured", "ly_do": f"wd_khong_hop_le:{buoc}:{truong}", "wd_run_id": wd_run}
    try:
        kho = lay_json(goi, f"{API}/repos/{repo}")[0]
        w = lay_json(goi, f"{API}/repos/{repo}/actions/runs/{wd_run}")[0]
    except LoiRest as e:
        return ko("a", f"rest_{e.ma}")
    if type(kho) is not dict or type(w) is not dict:
        return ko("a", "than_sai_dang")
    try:   # nhánh mặc định đo bằng TỔ TIÊN trên OID của `refs/heads/<default>` — tên trần có thể trùng tag (#1102 P1, hai lượt)
        ref = lay_json(goi, f"{API}/repos/{repo}/git/ref/heads/{urllib.parse.quote(kho['default_branch'])}")[0] if _chuoi(kho.get("default_branch")) else {}
        o = ref.get("object") if type(ref) is dict and ref.get("ref") == f"refs/heads/{kho.get('default_branch')}" else None
        dau = o.get("sha") if type(o) is dict and o.get("type") == "commit" else None
        so = lay_json(goi, f"{API}/repos/{repo}/compare/{dau}...{w['head_sha']}")[0] if RUN_BAT_BUOC["head_sha"](dau) and RUN_BAT_BUOC["head_sha"](w.get("head_sha")) else {}
    except LoiRest as e:
        return ko("a", f"rest_{e.ma}")
    for truong, ok in (("path", w.get("path") == WF_WD), ("head_sha", type(so) is dict and so.get("status") in ("identical", "behind")),
                       ("event", w.get("event") == "workflow_dispatch"), ("conclusion", w.get("conclusion") == "success"),
                       ("repo", type(w.get("repository")) is dict and w["repository"].get("full_name") == repo)):
        if not ok:
            return ko("a", truong)
    try:
        ds = lay_trang(goi, f"{API}/repos/{repo}/actions/runs/{wd_run}/artifacts", "artifacts")
        arts = [a for a in ds["artifacts"] if a.get("name") == f"workflow-definition-{run}"]
        if not ds["du"] or len(arts) != 1 or arts[0].get("expired") is not False:
            return ko("b", "artifact")
        z = lay(goi, f"{API}/repos/{repo}/actions/artifacts/{arts[0]['id']}/zip")
    except LoiRest as e:
        return ko("b", f"rest_{e.ma}")
    sz = hashlib.sha256(z).hexdigest()
    if arts[0].get("digest") != f"sha256:{sz}":
        return ko("b", "digest")
    try:
        with zipfile.ZipFile(io.BytesIO(z)) as f:
            if f.namelist() != ["wd.json"]:
                return ko("c", "zip")
            j = json.loads(f.read("wd.json"))
    except (zipfile.BadZipFile, ValueError, KeyError):
        return ko("c", "zip")
    if type(j) is not dict:
        return ko("c", "schema")
    for truong, ok in (("schema", j.get("schema") == "wd/1"), ("repo", j.get("repo") == repo), ("run_id", _so(j.get("run_id"), 1) and j.get("run_id") == run),
                       ("path", _chuoi(j.get("path")) and j.get("path") == r.get("path")), ("trang_thai", j.get("trang_thai") == "passed"),
                       ("oid", type(j.get("oid_dinh_nghia")) is str and bool(RE_HEX40.fullmatch(j["oid_dinh_nghia"]))),
                       ("blob", type(j.get("blob")) is str and bool(RE_HEX40.fullmatch(j["blob"]))),
                       ("sha256", type(j.get("sha256")) is str and bool(re.fullmatch(r"[0-9a-f]{64}", j["sha256"]))),
                       ("khoa", set(j) == KHOA_WD and j.get("ly_do") is None and j.get("loi_graphql") == [] and j.get("nguon") == "ops/ci_provenance.py do-wd"),
                       ("meta", all(_so(j.get(k), 1) for k in ("run_attempt_luc_do", "run_number")) and all(_chuoi(j.get(k)) for k in ("event", "node_id", "created_at"))
                        and all(type(j.get(k)) is str and bool(RE_HEX40.fullmatch(j[k])) for k in ("head_sha_rest", "check_suite_commit")))):
        if not ok:
            return ko("c", truong)
    oid = j["oid_dinh_nghia"]
    try:
        b = tai_noi_dung(goi, repo, j["path"], oid)
    except LoiRest as e:
        return ko("d", f"rest_{e.ma}")
    except (ValueError, binascii.Error):
        return ko("d", "noi_dung")
    for truong, ok in (("blob", blob_cua(b) == j["blob"]), ("sha256", hashlib.sha256(b).hexdigest() == j["sha256"]),
                       ("url", j.get("repository_file_url") == f"https://github.com/{repo}/blob/{oid}/{j['path']}"),
                       ("oid_head_sha", r.get("event") not in SU_KIEN_SO_OID or oid == r.get("head_sha"))):
        if not ok:
            return ko("d", truong)
    if them is not None:   # wp1627 D7: attempt lúc đo, KHÔNG thêm khoá vào mốc Workflow definition
        them["run_attempt_luc_do"] = j["run_attempt_luc_do"]
    return {"trang_thai": "passed", "path": j["path"], "oid": oid, "blob": j["blob"], "sha256": j["sha256"], "wd_run_id": wd_run,
            "artifact_id": arts[0]["id"], "artifact_sha256": sz, "nguon": f"{API}/repos/{repo}/actions/runs/{wd_run}"}

def nhap_dg(goi, repo, run, attempt, moc_run, dg_run, tep):
    """Nhập tệp từ đúng lượt nguồn; chỉ thêm byte vào đầu ra sau mọi phép kiểm."""
    def ko(ma):
        return {"trang_thai": "not_measured", "ly_do": f"dg_khong_hop_le:{ma}", "dg_run_id": dg_run}

    goc = f"{API}/repos/{repo}"
    nguon = f"{goc}/actions/runs/{dg_run}"
    try:
        w, _ = lay_json(goi, nguon)
    except (LoiRest, RecursionError):
        return ko("a:run_rest")
    if type(w) is not dict:
        return ko("a:run_shape")
    if w.get("path") != WF_DG:
        return ko("a:path")
    if not _so(w.get("id"), 1) or w["id"] != dg_run:
        return ko("a:id")
    if w.get("event") == "workflow_dispatch":
        return ko("a:event_dispatch")
    if w.get("conclusion") != "success":
        return ko("a:conclusion")
    kho = w.get("repository")
    if type(kho) is not dict or kho.get("full_name") != repo:
        return ko("a:repo")
    if w.get("event") != "workflow_run":
        return ko("a:event")
    try:
        meta, _ = lay_json(goi, goc)
    except (LoiRest, RecursionError):
        return ko("a:default_branch_rest")
    nhanh = meta.get("default_branch") if type(meta) is dict else None
    if not _chuoi(nhanh):
        return ko("a:default_branch")
    if w.get("head_branch") != nhanh:
        return ko("a:head_branch")
    oid = w.get("head_sha")
    try:
        ref, _ = lay_json(goi, f"{goc}/git/ref/heads/{urllib.parse.quote(nhanh)}")
    except UnicodeEncodeError:
        return ko("a:default_branch")
    except (LoiRest, RecursionError):
        return ko("a:ref_rest")
    try:
        obj = ref.get("object") if type(ref) is dict and ref.get("ref") == f"refs/heads/{nhanh}" else None
        dau = obj.get("sha") if type(obj) is dict and obj.get("type") == "commit" else None
        if not all(RUN_BAT_BUOC["head_sha"](v) for v in (dau, oid)):
            return ko("a:to_tien")
        so, _ = lay_json(goi, f"{goc}/compare/{dau}...{oid}")
        if type(so) is not dict or so.get("status") not in ("identical", "behind"):
            return ko("a:to_tien")
    except (LoiRest, RecursionError):
        return ko("a:to_tien_rest")

    try:
        ds = lay_trang(goi, f"{nguon}/artifacts", "artifacts")
    except (LoiRest, RecursionError):
        return ko("b:trang_rest")
    if not ds["du"]:
        return ko("b:trang")
    arts = [a for a in ds["artifacts"] if a.get("name") == f"danh-gia-gate-output-{run}-a{attempt}"]
    if len(arts) != 1:
        return ko("b:so_luong")
    art = arts[0]
    if art.get("expired") is not False:
        return ko("b:het_han")
    try:
        z = lay(goi, f"{goc}/actions/artifacts/{art['id']}/zip")
    except LoiRest:
        return ko("b:zip_rest")
    if type(z) is not bytes:
        return ko("b:zip_shape")
    sz = hashlib.sha256(z).hexdigest()
    if art.get("digest") != f"sha256:{sz}":
        return ko("b:digest")

    ten = f"danh-gia-gate-output-{run}.txt"
    try:
        with zipfile.ZipFile(io.BytesIO(z)) as f:
            cac_tep = f.infolist()
            if len(cac_tep) != 1:
                return ko("c:so_tep")
            tep_zip = cac_tep[0]
            if tep_zip.orig_filename != ten:
                return ko("c:ten_tep")
            noi = f.read(tep_zip)
    except (zipfile.BadZipFile, ValueError, RuntimeError, OSError, EOFError, OverflowError, zlib.error):
        return ko("c:zip")
    try:
        header = noi.partition(b"\n")[0].decode("utf-8")
    except UnicodeDecodeError:
        return ko("c:header")
    m = RE_DG_HEADER.fullmatch(header)
    if m is None:
        return ko("c:header")
    if m[1] != str(run):
        return ko("c:run")
    if m[2] != str(attempt):
        return ko("c:attempt")
    if m[3] != moc_run["head_sha"]:
        return ko("c:head")
    try:
        sinh = hashlib.sha256(tai_noi_dung(goi, repo, "ops/danh_gia_gate.py", oid)).hexdigest()
    except (LoiRest, ValueError, RecursionError):
        return ko("c:bo_sinh_rest")
    if sinh != m[4]:
        return ko("c:bo_sinh")
    try:
        phu = hashlib.sha256(tai_noi_dung(goi, repo, "ops/ci_provenance.py", oid)).hexdigest()
    except (LoiRest, ValueError, RecursionError):
        return ko("c:ci_provenance")
    tep[ten] = noi
    return {"trang_thai": "passed", "dg_run_id": dg_run, "artifact_id": art["id"], "artifact_sha256": sz,
            "ten_tep": ten, "sha256_tep": hashlib.sha256(noi).hexdigest(), "bo_sinh_sha256": sinh,
            "ci_provenance_sha256": phu, "nguon": nguon}


def ghi_tep(p, byte):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(byte)

# #1475 (phát hiện Windows của #1322, comment 7049377019): `os.replace` một THƯ MỤC trên Windows bị từ chối (WinError 5)
# khi tiến trình khác — nghi Defender quét thời gian thực — còn giữ handle một tệp bên trong. Thử lại có giới hạn, CHỈ
# `PermissionError`, CHỈ Windows; nền khác và lỗi khác ném ngay. Ba hằng/hàm dưới là chỗ test tiêm (không vá `os.name`).
LA_WINDOWS = os.name == "nt"
SO_LAN_THU_LAI = 5            # tối đa 5 lần thử lại ⇒ 6 lời gọi
CHO_GOC = 0.05               # chờ trước lần thử lại thứ k (k = 0..4): CHO_GOC · 2^k ⇒ tổng 1,55 s
_thay_the = os.replace
_xoa_cay = shutil.rmtree
ngu_thu_lai = time.sleep

def doi_ten_thu_lai(nguon, dich):
    """`os.replace` có thử lại (#1475); hết lượt thì ném CHÍNH `PermissionError` của lần cuối."""
    for k in range(SO_LAN_THU_LAI + 1):
        try:
            return _thay_the(nguon, dich)
        except PermissionError:
            if not LA_WINDOWS:   # chỉ Windows
                raise
            if k == SO_LAN_THU_LAI:   # hết lượt: ném chính lỗi cuối
                raise
            ngu_thu_lai(CHO_GOC * 2 ** k)

_DUNG_ONEXC = sys.version_info >= (3, 12)   # `onexc` có từ 3.12; trước đó `onerror` (test chạy được cả hai nhánh)

def don_thu_muc(p):
    """Xoá cây thư mục tạm, cùng chính sách thử lại (#1475): mọi lỗi xoá được GOM (không nuốt câm như
    `ignore_errors=True`); thử lại khi trên Windows lần dọn ấy có ≥1 `PermissionError` và mọi lỗi còn lại chỉ là ENOTEMPTY
    (`rmtree` thật báo ENOTEMPTY ở thư mục cha khi một tệp con hỏng). Luật chỉ đọc LOẠI lỗi, không đọc hình dạng cây (sổ uỷ
    quyền #1475, lần xét lại thứ hai). Lỗi khác (EIO…) hay nền khác ⇒ dừng ngay. Không bao giờ ném — dọn dẹp không được đổi kết
    quả của lần ghi — nhưng còn sót thì BÁO `KHONG_DON_DUOC` (lỗi của chính việc báo bị cô lập, review lượt 2 F3) và trả False."""
    for k in range(SO_LAN_THU_LAI + 1):
        loi = []
        if _DUNG_ONEXC:
            _xoa_cay(p, onexc=lambda ham, duong, e: loi.append((duong, e)))
        else:
            _xoa_cay(p, onerror=lambda ham, duong, tt: loi.append((duong, tt[1])))
        if not os.path.lexists(p):
            return True
        loai = {"PE" if isinstance(e, PermissionError) else "ENOTEMPTY" if isinstance(e, OSError) and e.errno == errno.ENOTEMPTY
                else "khac" for _, e in loi}   # phân loại LẠI ở mỗi lần dọn (lỗi có thể đổi loại giữa các lần)
        if not (LA_WINDOWS and "PE" in loai and "khac" not in loai):   # dọn: chỉ thử lại PermissionError trên Windows
            break
        if k == SO_LAN_THU_LAI:   # dọn: hết lượt
            break
        ngu_thu_lai(CHO_GOC * 2 ** k)
    try:   # báo là best-effort: stderr hỏng (đĩa đầy…) không được đổi kết quả ghi hay thay lỗi đang ném
        print(f"KHONG_DON_DUOC {p}: {[f'{type(e).__name__}: {e}' for _, e in loi][:3]}", file=sys.stderr)
    except Exception:
        pass
    return False

def ghi_nguyen_tu(out, tep):
    """Ghi vào thư mục tạm CÙNG CẤP rồi `os.replace`: lỗi giữa chừng ⇒ `out` vắng hoặc giữ nguyên bản trước.
    Cả ba lần đổi tên (cất bản trước · đưa tạm vào chỗ · hoàn tác) đi qua `doi_ten_thu_lai`; cả hai lần dọn qua
    `don_thu_muc` (#1475). Hoàn tác hỏng thì bản trước GIỮ NGUYÊN ở `<tam>.cu` để phục hồi tay, còn thư mục tạm vẫn được dọn."""
    out = Path(out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    tam = Path(tempfile.mkdtemp(prefix=f".{out.name}.tam-", dir=out.parent))
    cu = out.parent / f"{tam.name}.cu"
    try:
        for ten, byte in tep.items():
            ghi_tep(tam / ten, byte)
        if out.exists():
            doi_ten_thu_lai(out, cu)
        doi_ten_thu_lai(tam, out)
    except BaseException:
        try:
            if cu.exists() and not out.exists():
                doi_ten_thu_lai(cu, out)
        finally:   # dọn thư mục tạm KỂ CẢ khi hoàn tác ném
            if os.path.lexists(tam):
                don_thu_muc(tam)
        raise
    if os.path.lexists(cu):
        don_thu_muc(cu)

def cac_trang_thai(prov):
    m = prov["moc"]
    g = m["gate_output"]
    return ([m["run"]["trang_thai"], m["workflow_definition"]["trang_thai"], g["tap_jobs"]["trang_thai"],
             g["tap_artifacts"]["trang_thai"]] + [x["trang_thai"] for x in m["checkout"]] + [x["trang_thai"] for x in g["jobs"]]
            + ([g["danh_gia"]["trang_thai"]] if "danh_gia" in g else [])
            + ([{"skipped": "not_measured"}.get(v := g["buoc_van_hanh"]["trang_thai"], v)] if "buoc_van_hanh" in g else []))

def main_do_wd(argv, goi, gql):
    """`do-wd`: LUÔN ghi JSON khi `--out` đọc được (kể cả sai đối số); rc theo bảng §2.1 của đặc tả."""
    po = argparse.ArgumentParser(add_help=False)
    po.add_argument("--out")
    try:   # cùng luật với parser chính (`--out=x`, lặp ⇒ cái cuối), để đích ghi khi sai đối số không lệch đích khi đúng
        out = po.parse_known_args(argv)[0].out
    except SystemExit:
        out = None
    p = argparse.ArgumentParser(prog="ci_provenance.py do-wd")
    p.add_argument("--repo", required=True)
    p.add_argument("--run", required=True)
    p.add_argument("--out", required=True)
    try:
        a = p.parse_args(argv)
        ok = bool(RE_REPO.fullmatch(a.repo)) and a.run.isascii() and a.run.isdigit() and int(a.run) > 0
    except (SystemExit, ValueError):   # ValueError: `int()` vượt giới hạn chữ số của Python 3.11+
        ok = False
    if not ok:
        kq, rc = {"schema": "wd/1", "trang_thai": "not_measured", "ly_do": "sai_doi_so"}, 2
    else:
        try:
            kq, rc = do_wd(a.repo, int(a.run), goi, gql)
        except (KeyError, TypeError, AttributeError, ValueError):   # dữ liệu lạ chưa lường ⇒ vẫn ghi JSON, không nâng mốc
            kq, rc = {"schema": "wd/1", "trang_thai": "not_measured", "ly_do": "phan_hoi_hong"}, 3
    if out:
        Path(out).write_text(json.dumps(kq, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"WORKFLOW_DEFINITION: {kq['trang_thai']} ({kq.get('ly_do') or '-'})")
    return rc

def main(argv=None, goi=goi_that, git=git_cuc_bo, moi_tu=CI_DANG_KY, wf=git_blob, gql=gql_that):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["do-wd"]:
        return main_do_wd(argv[1:], goi, gql)
    p = argparse.ArgumentParser(prog="ci_provenance.py", description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="lenh", required=True)
    t = sub.add_parser("thu", help="thu provenance của MỘT run/attempt bằng REST")
    t.add_argument("--repo", required=True, help="owner/repo")
    t.add_argument("--run", required=True, type=int, help="id workflow run")
    t.add_argument("--attempt", required=True, type=int, help="run_attempt phải đo")
    t.add_argument("--out", required=True, help="thư mục đầu ra (ghi nguyên tử)")
    t.add_argument("--wd-run", type=int, default=None, help="id lượt ops-do-workflow-definition.yml có artifact cho run này")
    t.add_argument("--dg-run", help="id lượt ops-danh-gia-gate.yml có artifact cho run này")
    t.add_argument("--job-van-hanh", help="wp1627: khoá job YAML của bước vận hành cần đo (đi đôi với --buoc-van-hanh)")
    t.add_argument("--buoc-van-hanh", help="wp1627: tên bước REST nguyên văn, vd 'Run python3 ops/canh_do_lien_tiep.py'")
    try:
        a = p.parse_args(argv)
    except SystemExit as e:
        if e.code == 0:
            return 0
        print(KHONG_SINH)
        return 2
    if not RE_REPO.fullmatch(a.repo) or a.run <= 0 or a.attempt <= 0:
        print(f"SAI_DOI_SO: --repo owner/repo, --run/--attempt nguyên dương (được {a.repo!r} {a.run} {a.attempt})\n{KHONG_SINH}")
        return 2
    try:
        dg_run = None if a.dg_run is None else int(a.dg_run) if RE_DG_ID.fullmatch(a.dg_run) else 0
    except ValueError:
        dg_run = 0
    if dg_run == 0:
        print("SAI_DOI_SO: --dg-run cần số nguyên dương dạng thập phân chuẩn\n" + KHONG_SINH)
        return 2
    if (a.job_van_hanh is None) != (a.buoc_van_hanh is None) or "" in (a.job_van_hanh, a.buoc_van_hanh):
        print("SAI_DOI_SO: --job-van-hanh và --buoc-van-hanh đi đôi, không rỗng\n" + KHONG_SINH)
        return 2
    try:
        prov, tep = thu(a.repo, a.run, a.attempt, goi, git, moi_tu, wf, a.wd_run, dg_run,
                        (a.job_van_hanh, a.buoc_van_hanh) if a.job_van_hanh else None)
    except LoiRest as e:
        print(f"REST_LOI: HTTP {e.ma} {e.url}\n{KHONG_SINH}")
        return 3
    except Exception:   # lưới cuối M7: lỗi thu ngoài hợp đồng vẫn in dòng đếm, rồi NỔI LÊN (không nuốt, không bịa rc)
        print(KHONG_SINH)
        raise
    try:
        ghi_nguyen_tu(a.out, tep)
    except OSError as e:   # không có provenance ⇒ vẫn in dòng đếm, rồi để lỗi I/O nổi lên (rc 1, không bịa mã mới)
        print(f"LOI_GHI: {e}\n{KHONG_SINH}")
        raise
    m = prov["moc"]
    print(f"RUN: {m['run']['trang_thai']} (run_attempt {m['run']['run_attempt']}, yeu cau {a.attempt})")
    for c, g in zip(m["checkout"], m["gate_output"]["jobs"]):
        print(f"JOB {c['job_id']} {c['name']}: checkout={c['trang_thai']} {c.get('sha', '-')} gate={g['trang_thai']}")
    print(f"WORKFLOW_DEFINITION: {m['workflow_definition']['trang_thai']} ({m['workflow_definition'].get('ly_do') or 'wd-run'})")
    if vh := m["gate_output"].get("buoc_van_hanh"):
        print(f"BUOC_VAN_HANH: {vh['trang_thai']} run={vh['run_id']} attempt={vh['attempt']} job={vh.get('job_id')} "
              f"buoc={vh['buoc'].get('number')} du_bon_moc={str(vh['du_bon_moc']).lower()}")
    tt = cac_trang_thai(prov)
    print(f"provenance.yaml sha256 {hashlib.sha256(tep['provenance.yaml']).hexdigest()}")
    print(f"NOT_MEASURED: {tt.count('not_measured')}")
    return 12 if "failed" in tt else 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""deepseek_ban_va (#1927, ADR-0071) — DeepSeek soạn bản vá; công cụ này gửi yêu cầu, giữ biên nhận, áp nguyên văn và kiểm lại.

  goi  --lease origin/NHANH:ops/leases/X.yaml --ho-so CAY --model TEN [--tep P]… [--doan P:A-B]… [--log TEP]…
  ap   --lease … --ho-so CAY --cay CAY_MA        áp bản vá của lượt cuối lên worktree sạch
  kiem --lease … --ho-so CAY --commit SHA        commit có ĐÚNG BẰNG nền cộng bản vá của lượt cuối không; nhận cả --lease OID40:đường/dẫn

`CAY` là worktree của nhánh hồ sơ. Mỗi lời gọi để lại ops/specs/<packet_id>/deepseek/<lease_id>/goi-N/; phiên commit và đẩy nó trước lệnh
kế tiếp. Hồ sơ và mọi thứ gửi đi đều đọc từ object git đã ở trên origin; riêng log mới phải qua bộ quét bí mật.
Mã thoát: 0 đạt · 2 sai đối số · 4 lease hoặc hồ sơ không cho phép · 7 nội dung không được gửi · 9 hết lượt · 10 API từ chối (không tính
lượt) · 11 lượt gọi không dùng được (đã tính) · 12 bản vá sai dạng hoặc không áp được · 13 commit khác bản vá."""
import argparse
import contextlib
import hashlib
import http.client
import json
import os
import re
import socket
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ops"))
import lease_publish as lp  # noqa: E402

URL = "https://api.deepseek.com/chat/completions"
KHO = lp.KHO_CANONICAL.partition("/")[2]
KHOA_GIA = "Bearer proxy-thay-khoa-that"  # proxy của môi trường thay header này; công cụ không đọc khoá
TRAN_LUOT, TRAN_BYTE, TRAN_LOG, MAX_TOKENS = 3, 2_500_000, 400_000, 200_000
HET_GIO_DOC, HET_GIO_LUOT = 300, 3000
RC_ARG, RC_LEASE, RC_GUI, RC_HET, RC_API, RC_LUOT, RC_VA, RC_KIEM = 2, 4, 7, 9, 10, 11, 12, 13
TEN_BI_MAT = re.compile(r"(?i)TOKEN|SECRET|PASS|KEY|PAT(?!H)|CRED|AUTH|COOKIE")
MAU_ORIGIN = re.compile(r"(?:https://(?:[^@/]+@)?github\.com/|git@github\.com:)" + re.escape(KHO) + r"(?:\.git)?/?")
BOT = "github-actions[bot]"
THUONG = ("100644", "100755")
GIT_DUOC = re.compile(r"(?i)GIT_(CONFIG_|SSL|SSH|(ASKPASS|TERMINAL_PROMPT|EXEC_PATH|NO_REPLACE_OBJECTS)$)")
DANG_GIO, TRANG_THAI = "%Y-%m-%dT%H:%M:%SZ", ("xong", "bi_cat", "dut", "api_tu_choi")
# Hình dạng của biên nhận khai một chỗ: khoá → kiểu. Bên ghi và bên đọc cùng dùng `_co_dinh`, `_tin`, `_dong` và hai bảng này.
KHOA_API = {"http": int, "loi": str, "finish_reason": str, "id": str, "model_tra_ve": str, "usage": dict}  # tuỳ câu trả lời, có thể vắng
KHOA = {"goi": int, "luot": int, "yeu_cau_byte": int, "co_dac_ta": bool, "nguon": list, "log_sha256": list} | dict.fromkeys((
    "schema", "lease_id", "lease_oid", "nen", "provider", "model_family", "execution_surface", "transport", "model_yeu_cau", "bat_dau", "xong_luc",
    "trang_thai", "yeu_cau_sha256", "tra_loi_sha256"), str)
CHUA_NOI = (socket.gaierror, ConnectionRefusedError, ssl.SSLCertVerificationError)
HE_THONG = """Bạn là người soạn bản vá. Bạn không có công cụ, không chạy được lệnh; chỉ có văn bản dưới đây.
Làm đúng đặc tả, chỉ sửa tệp trong write set. Phần trả lời cuối phải gồm TOÀN BỘ bản vá so với NỀN, kể cả ở lượt sửa, theo đúng dạng:
{d} TEP đường/dẫn
{d} TIM
các dòng nguyên văn của tệp, đủ để chỉ khớp đúng một chỗ
{d} THAY
các dòng thay vào
{d} HET
Mỗi dòng bắt đầu bằng {d} đứng riêng một dòng. Một tệp sửa nhiều chỗ thì lặp lại cụm TIM/THAY/HET dưới cùng dòng TEP; các cụm áp lần
lượt từ trên xuống. Tệp mới: để TIM rỗng. Không bọc bản vá trong khối mã. Không xoá tệp. Chữ ngoài các cụm bị bỏ qua."""

class Dung(Exception):
    def __init__(self, ma, ly_do):
        super().__init__(ly_do)
        self.ma = ma

def _bam(b):
    return hashlib.sha256(b).hexdigest()

def _git(goc, *a, vao=None):
    p = subprocess.run(["git", "--no-replace-objects", "-C", str(goc), *a], input=vao, capture_output=True)
    if p.returncode:
        raise Dung(RC_LEASE, f"git {a[0]} rc={p.returncode}: {p.stderr.decode('utf-8', 'replace').strip()[-300:]}")
    return p.stdout

def _blob(goc, commit, duong):
    """(mode, bytes) của một đường; None khi commit không có. Không phải tệp thường thì bytes là None."""
    ra = _git(goc, "ls-tree", "-z", commit, "--", f":(literal){duong}")
    if not ra:
        return None
    mode, _, oid = ra.split(b"\t")[0].decode().split()
    return mode, _git(goc, "cat-file", "blob", oid) if mode in THUONG else None

def _lo(goc, oids):
    """{oid: byte} của nhiều object, một lời gọi git."""
    b, i, ra = _git(goc, "cat-file", "--batch", vao="".join(f"{x}\n" for x in oids).encode()), 0, {}
    while i < len(b):
        dau = b.index(b"\n", i) + 1
        oid, _, dai = b[i:dau].split()
        i = dau + int(dai) + 1
        ra[oid.decode()] = b[dau:i - 1]
    return ra

def _van(b, ten, ma=RC_GUI):
    try:
        t = b.decode("utf-8")
    except (UnicodeDecodeError, AttributeError):
        raise Dung(ma, f"{ten}: không phải tệp văn bản UTF-8 thường") from None
    if "\r" in t or "\0" in t:
        raise Dung(ma, f"{ten}: có CR hoặc NUL, công cụ chỉ nhận văn bản LF")
    return t

def _duong_sach(p):
    return isinstance(p, str) and "\\" not in p and ":" not in p and p.isprintable() and not {"", ".", "..", ".git"} & {
        x.casefold() for x in p.split("/")}

def _goc_cay(cay):
    return Path(_git(cay, "rev-parse", "--show-toplevel").decode().rstrip("\r\n")).resolve()

def _tai_moi_ref(goc, duong, *goc_ref):
    """{(loại, oid)} của `duong` trên mọi ref dưới `goc_ref`. Hai lời gọi git, dù kho có nghìn ref."""
    vao = _git(goc, "for-each-ref", f"--format=%(refname):{duong}", *goc_ref)
    kq = _git(goc, "cat-file", "--batch-check=%(objecttype) %(objectname)", vao=vao).splitlines()
    return {tuple(x.decode().split()) for x in kq if not x.endswith(b" missing")}

def _ban_lease(goc, lease_id):
    """Mọi bản mang `lease_id` trong ops/leases của nhánh cục bộ, nhánh origin và tag luu-tru/*. Tag là nơi cổng lease không quét."""
    cay, tep = {o for loai, o in _tai_moi_ref(goc, "ops/leases", "refs/heads", "refs/remotes", "refs/tags/luu-tru") if loai == "tree"}, set()
    while cay:  # đọc thẳng object tree: lọc đuôi theo TÊN trước khi khử trùng, vì một blob có thể mang nhiều tên
        muc = {m for than in _lo(goc, cay).values() for m in re.findall(rb"(\d+) ([^\0]+)\0([\s\S]{20})", than)}
        tep |= {oid.hex() for mode, ten, oid in muc if mode[:3] in (b"100", b"120") and ten.endswith((b".yaml", b".yml"))}
        cay = {oid.hex() for mode, _, oid in muc if mode == b"40000"}
    for than in _lo(goc, tep).values():
        try:
            x = lp._yaml_safe_load(than.decode())
        except Exception as e:  # noqa: BLE001 — PyYAML ném nhiều lớp
            if lease_id.encode() in than:
                raise Dung(RC_LEASE, f"một tệp lease nhắc {lease_id} mà YAML hỏng: {type(e).__name__}") from None
            continue
        if type(x) is dict and x.get("lease_id") == lease_id:
            yield x

def _kiem_hieu_luc(goc, lease, ws):
    if lp._doc_han(lease["lease_expires_at_utc"]) <= datetime.now(timezone.utc):
        raise Dung(RC_LEASE, "lease đã hết hạn")
    if any(x != lease for x in _ban_lease(goc, lease["lease_id"])):
        raise Dung(RC_LEASE, "một nhánh hay tag khác giữ bản khác của lease này: đã bị thay, bị rút hoặc bị sửa")
    for p in ws:  # luật "ai đang giữ" của kho: bia mộ, sổ thu hồi, lease chồng nhau
        k = subprocess.run([sys.executable, str(ROOT / "ops" / "lease_publish.py"), "ai-dang-giu", p, "--root", str(goc)], capture_output=True)
        dong = (k.stdout + k.stderr).decode("utf-8", "replace").strip().splitlines()
        if k.returncode != lp.RC_DANG_GIU or f"NGƯỜI_GIỮ 1: {lease['lease_id']}" not in dong:
            raise Dung(RC_LEASE, f"lease không phải người giữ duy nhất của {p} (rc={k.returncode}): {' | '.join(dong[-2:])[:300]}")

def doc_lease(goc, chuoi, hieu_luc=True):
    """Lease qua cổng lease của kho VÀ bằng từng chữ bản chiếu mà workflow đã đăng: sửa tệp sau khi đăng thì không còn là lease ấy."""
    m = re.fullmatch(r"(?:origin/([A-Za-z0-9._/-]+)|([0-9a-f]{40})):(ops/leases/[A-Za-z0-9._-]+\.ya?ml)", chuoi)
    if not m or ".." in chuoi or hieu_luc and not m[1]:
        raise Dung(RC_ARG, "--lease phải là origin/<nhánh>:ops/leases/<tên>.yaml; chỉ kiem nhận thêm OID40:…")
    _git(goc, "fetch", "-q", "--prune", "origin", "+refs/heads/*:refs/remotes/origin/*", "+refs/tags/luu-tru/*:refs/tags/luu-tru/*")
    oid = m[2] or (_git(goc, "ls-remote", "origin", f"refs/heads/{m[1]}").decode().split() or [""])[0]
    if not oid:
        raise Dung(RC_LEASE, f"origin không có nhánh {m[1]}")
    b = _blob(goc, oid, m[3])
    if not b or b[1] is None:
        raise Dung(RC_LEASE, f"{m[3]} không phải tệp thường tại {oid[:12]}")
    with tempfile.TemporaryDirectory(prefix="ds_lease_") as td:
        cay, tep = Path(td) / "cay", Path(td) / "lease.yaml"
        tep.write_bytes(b[1])
        _git(goc, "worktree", "add", "-q", "--detach", str(cay), oid)
        try:
            lease = lp._doc_yaml(tep)
            if lease.get("role") != "executor" or lease.get("provider") != "deepseek":
                raise Dung(RC_LEASE, "không phải lease executor của deepseek")
            lp.kiem(lease, cay / m[3], cay, bo_qua_han=True)
        finally:
            _git(goc, "worktree", "remove", "--force", str(cay))
    trang = lp._doc_gh("comment của Packet Issue", "--paginate", "--slurp", f"repos/{KHO}/issues/{lease['packet_issue']}/comments?per_page=100")
    chieu = lp.dung_than(lease, m[3]).strip()
    cm = [c for t in trang if type(t) is list for c in t if type(c) is dict] if type(trang) is list else []
    da_dang = [c["body"] for c in cm if type(c.get("body")) is str and type(c.get("user")) is dict and c["user"].get("login") == BOT]
    if not any(x.replace("\r\n", "\n").strip() == chieu for x in da_dang):
        raise Dung(RC_LEASE, "lease chưa đăng trên Packet Issue, hoặc tệp khác bản đã đăng")
    ws, nen, spec = lease.get("write_set"), lease.get("start_from_sha") or lease.get("base_sha"), lease.get("spec_path")
    if type(ws) is not list or not ws or lease.get("effective_write_set", ws) != ws \
            or not all(_duong_sach(x.removeprefix("planned:") if type(x) is str else x) for x in [*ws, spec]) \
            or not re.fullmatch(r"[0-9a-f]{40}", nen if type(nen) is str else "") \
            or not all(type(lease.get(k)) is str and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,99}", lease[k]) for k in ("packet_id", "lease_id")):
        raise Dung(RC_LEASE, "write_set, effective_write_set, start_from_sha, spec_path, packet_id hoặc lease_id sai dạng")
    ws = [x.removeprefix("planned:") for x in ws]
    if hieu_luc:
        _kiem_hieu_luc(goc, lease, ws)
    if _git(goc, "rev-list", "--max-count=1", nen, "--not", "refs/remotes/origin/master"):
        raise Dung(RC_GUI, f"nền {nen[:12]} không nằm trên origin/master: chưa chắc đã công khai")
    dac_ta = _blob(goc, oid, spec)
    if dac_ta is None or _bam(dac_ta[1] or b"") != lease.get("spec_hash"):
        raise Dung(RC_LEASE, "đặc tả tại commit lease lệch spec_hash")
    return {"lease": lease, "oid": oid, "ws": ws, "nen": nen, "dac_ta": _van(dac_ta[1], "đặc tả"),
            "dau": "@@" + _bam(lease["lease_id"].encode())[:8]}

def _thu_muc(l):
    return f"ops/specs/{l['lease']['packet_id']}/deepseek/{l['lease']['lease_id']}"

def _co_dinh(l, n):
    return {"schema": "deepseek_goi.v1", "lease_id": l["lease"]["lease_id"], "nen": l["nen"], "goi": n, "provider": "deepseek",
            "model_family": "deepseek", "execution_surface": "api_ban_va", "transport": "machine"}

def _dong(bn):
    return json.dumps(bn, indent=1, sort_keys=True).encode() + b"\n"

def _doc_luot(goc, l, n, tep):
    """Dựng lại biên nhận của goi-N từ chính các tệp rồi so; lệch một chỗ thì lượt ấy `hong`: vẫn tính, không dùng được, không kể lại."""
    try:
        bn = json.loads(tep["bien_nhan.json"])
        log = [tep[f"log-{i}.txt"].decode() for i in range(1, len(bn["log_sha256"]) + 1)]
        tin, nguon = _tin(goc, l, bn["lease_oid"], bn["co_dac_ta"], [(m["tep"], m["doan"]) for m in bn["nguon"][bn["co_dac_ta"]:]], log)
        mong = _co_dinh(l, n) | {"nguon": nguon, "log_sha256": [_bam(x.encode()) for x in log], "tra_loi_sha256": _bam(tep["tra_loi.txt"])}
        if _dong(bn) == tep["bien_nhan.json"] and all(type(v) is (KHOA | KHOA_API).get(k) for k, v in bn.items()) and bn.keys() >= KHOA.keys() \
                and bn | mong == bn and bn["trang_thai"] in TRANG_THAI and len(tep) == len(log) + 2:
            return {"goi": n, "bn": bn, "tin": tin, "tra_loi": tep["tra_loi.txt"].decode().replace("\r\r\n", "\r\n")}
    except (Dung, OSError, KeyError, TypeError, ValueError, AttributeError, RecursionError):
        pass
    return {"goi": n, "bn": {"trang_thai": "hong"}}

def doc_so(goc, ho_so, l):
    """Hồ sơ của lease, hợp từ MỌI nhánh origin và tag luu-tru/*. Lệch nhau, thiếu số, có mục lạ, hay `ho_so` có thứ chưa đẩy ⇒ từ chối."""
    muc, co = {}, _tai_moi_ref(goc, _thu_muc(l), "refs/remotes/origin", "refs/tags/luu-tru")
    if any(loai != "tree" for loai, _ in co):
        raise Dung(RC_LEASE, f"{_thu_muc(l)} không phải thư mục trên một nhánh origin")
    for _, cay in co:
        for x in _git(goc, "ls-tree", "-r", "-t", "-z", cay).decode("utf-8", "surrogateescape").split("\0")[:-1]:
            dau, ten = x.split("\t", 1)
            muc.setdefault(ten, set()).add(tuple(dau.split()[1:]))
    goi = {t for t in muc if "/" not in t}
    if goi != {f"goi-{n}" for n in range(1, len(goi) + 1)} or any(len(x) != 1 for x in muc.values()):
        raise Dung(RC_LEASE, "hồ sơ trên origin lệch nhau giữa các nhánh, thiếu một lượt, hoặc có mục lạ")
    muc, tm = {t: next(iter(x)) for t, x in muc.items()}, Path(ho_so) / _thu_muc(l)
    if os.path.lexists(tm) and (tm.is_symlink() or not tm.is_dir()):
        raise Dung(RC_LEASE, f"{tm} không phải thư mục")
    for f in sorted(x for x in tm.rglob("*") if not x.relative_to(tm).parts[0].startswith(".tam-")):
        ten = f.relative_to(tm).as_posix()
        loai, oid = muc.get(ten, ("", ""))
        if f.is_symlink() or loai != ("tree" if f.is_dir() else "blob") or loai == "blob" and oid != _git(
                ho_so, "hash-object", f"--path={f.relative_to(ho_so).as_posix()}", str(f)).decode().strip():
            raise Dung(RC_LEASE, f"{ten} chưa ở trên origin hoặc khác bản trên origin: commit và đẩy hồ sơ trước")
    noi_dung = _lo(goc, {oid for loai, oid in muc.values() if loai == "blob"})
    return [_doc_luot(goc, l, n, {t.partition("/")[2]: noi_dung.get(oid) for t, (_, oid) in muc.items() if t.startswith(f"goi-{n}/")})
            for n in range(1, len(goi) + 1)]

def _tinh(so):
    return [x for x in so if x["bn"].get("trang_thai") != "api_tu_choi"]

def _quet_log(teps, env):
    ra = []
    for t in teps:
        try:
            b = Path(t).read_bytes()
        except OSError as e:
            raise Dung(RC_ARG, f"không đọc được log: {e}") from None
        ra.append(_van(b.replace(b"\r\n", b"\n").replace(b"\r", b"\n"), f"log {t}"))  # git sẽ chuẩn hoá EOL, băm phải theo bản LF
    if (dai := sum(len(v.encode()) for v in ra)) > TRAN_LOG:
        raise Dung(RC_GUI, f"log dài tổng cộng {dai} byte, trần {TRAN_LOG}: cắt còn phần lỗi")
    with tempfile.TemporaryDirectory(prefix="ds_log_") as td:
        for i, v in enumerate(ra, 1):
            (Path(td) / f"log-{i}.txt").write_bytes(v.encode())
        p = subprocess.run([sys.executable, str(ROOT / "scripts" / "pkg_secret_scan.py"), td], capture_output=True)
    if p.returncode:
        raise Dung(RC_GUI, f"pkg_secret_scan rc={p.returncode}: {p.stdout.decode('utf-8', 'replace').strip()[:300]}")
    lo = sorted(k for k, v in env.items() if TEN_BI_MAT.search(k) and len(w := v.replace("\r\n", "\n").replace("\r", "\n").strip()) >= 8
                and any(w in x for x in ra))
    if lo:
        raise Dung(RC_GUI, f"log chứa giá trị của biến môi trường {', '.join(lo)}")
    return ra

def _chon(goc, l, a, co_dac_ta):
    """[(tệp, các đoạn hoặc None)] cho lượt đang gửi, theo thứ tự gửi. Tin mang đặc tả thì mang cả write set và mọi ADR được viện dẫn."""
    doan, adr = {}, []
    for x in a.doan:
        m = re.fullmatch(r"(.+):(\d{1,9})-(\d{1,9})", x)
        if not m:
            raise Dung(RC_ARG, f"--doan phải là <tệp>:<đầu>-<cuối>: {x!r}")
        doan.setdefault(m[1], []).append([int(m[2]), int(m[3])])
    co = _git(goc, "ls-tree", "-z", "--name-only", l["nen"], "docs/adr/").decode("utf-8", "surrogateescape").split("\0")
    for so in sorted(set(re.findall(r"(?:ADR-|docs/adr/)(\d{4})(?!\d)", l["dac_ta"]))):
        khop = [p for p in co if p.startswith(f"docs/adr/{so}-") and p.endswith(".md")]
        if len(khop) != 1:
            raise Dung(RC_GUI, f"đặc tả viện dẫn ADR-{so} mà nền có {len(khop)} tệp")
        adr += khop
    return [(p, sorted(doan[p]) if p in doan else None) for p in dict.fromkeys([*l["ws"] * co_dac_ta, *a.tep, *doan, *adr * co_dac_ta])]

def _tin(goc, l, oid, co_dac_ta, chon, log):
    """(chữ, nguon) của tin nhắn người dùng ở MỘT lượt. Lượt đang gửi và lượt kể lại cùng đi qua đây, nên hai bên không thể lệch nhau."""
    phan, nguon = [], []
    if co_dac_ta:
        phan = [f"# ĐẶC TẢ\n\n{l['dac_ta']}", "# WRITE SET\n\n" + "\n".join(l["ws"])]
        nguon = [{"tep": l["lease"]["spec_path"], "commit": oid, "sha256": l["lease"]["spec_hash"], "doan": None}]
    for p, doan in chon:
        if not _duong_sach(p):
            raise Dung(RC_ARG, f"đường dẫn không sạch: {p!r}")
        b = _blob(goc, l["nen"], p)
        t = _van(b[1], p) if b else "(chưa có, tạo mới)\n"
        if not b and (p not in l["ws"] or doan is not None):
            raise Dung(RC_ARG, f"{p} không có ở nền {l['nen'][:12]}")
        if p in l["ws"] and not t.endswith("\n"):
            raise Dung(RC_GUI, f"{p}: tệp write set rỗng hoặc không kết thúc bằng xuống dòng, dạng cụm không diễn tả được")
        if doan is not None:
            dong = t.removesuffix("\n").split("\n")
            if not all(1 <= dau <= cuoi <= len(dong) for dau, cuoi in doan):
                raise Dung(RC_ARG, f"--doan {doan}: đoạn ngược hoặc vượt cuối tệp {p} ({len(dong)} dòng)")
            t = "\n\n".join(f"## dòng {dau} tới {cuoi}\n" + "\n".join(dong[dau - 1:cuoi]) for dau, cuoi in doan)
        phan.append(f"# TỆP {p}\n\n{t}")
        nguon.append({"tep": p, "commit": l["nen"], "sha256": _bam(b[1]) if b else None, "doan": doan})
    if log:
        phan.append("# LOG VÀ GÓP Ý\n\nTrả lại TOÀN BỘ bản vá so với NỀN, đã sửa.\n\n" + "\n\n".join(log))
    return "\n\n".join(phan), nguon

class _KhongChuyenHuong(urllib.request.HTTPRedirectHandler):  # 3xx thành HTTPError, không đi tới đích khác
    def redirect_request(self, *_):
        return None

def goi_api(model, tin):
    """(biên nhận một phần, chữ trả lời). API từ chối (HTTP 4xx, trừ 408 và 499) hoặc không nối được ⇒ api_tu_choi; còn lại đều tính
    một lượt. Không ghi thân lỗi: nó có thể nhắc lại khoá hay địa chỉ proxy."""
    than = json.dumps({"model": model, "messages": tin, "stream": True, "stream_options": {"include_usage": True},
                       "max_tokens": MAX_TOKENS}, ensure_ascii=False).encode("utf-8", "backslashreplace")
    bn, chu = {"yeu_cau_sha256": _bam(than), "yeu_cau_byte": len(than), "trang_thai": "dut"}, []
    hoi = urllib.request.Request(URL, than, {"Content-Type": "application/json", "Authorization": KHOA_GIA})
    het = time.monotonic() + HET_GIO_LUOT
    try:
        with urllib.request.build_opener(_KhongChuyenHuong).open(hoi, timeout=HET_GIO_DOC) as r:
            bn["http"] = r.status
            for dong in r:
                if time.monotonic() > het:
                    raise TimeoutError
                dong = dong.strip()
                if dong == b"data: [DONE]":
                    break
                if not dong.startswith(b"data: "):
                    continue
                d = json.loads(dong[6:])
                bn.update({k: d[g] for k, g in (("id", "id"), ("model_tra_ve", "model")) if type(d.get(g)) is str})
                if type(d.get("usage")) is dict:
                    bn["usage"] = {k: v for k, v in d["usage"].items() if type(v) is int}  # nhánh lồng quá sâu thì không ghi lại được
                for c in d.get("choices") or []:
                    chu.append("" + ((c.get("delta") or {}).get("content") or ""))
                    if type(c.get("finish_reason")) is str:
                        bn["finish_reason"] = c["finish_reason"]
        chu = ["".join(chu).encode("utf-16-le", "surrogatepass").decode("utf-16-le")]  # ghép cặp surrogate bị cắt giữa hai mẩu; nửa lẻ ⇒ dut
        bn["trang_thai"] = {"stop": "xong", "length": "bi_cat"}.get(bn.get("finish_reason"), "dut")
    except urllib.error.HTTPError as e:
        bn.update(http=e.code, loi=f"HTTP {e.code}")
        if 400 <= e.code < 500 and e.code not in (408, 499):
            bn["trang_thai"] = "api_tu_choi"
    except urllib.error.URLError as e:  # bọc cả lúc nối lẫn lúc gửi thân: chỉ miễn khi chắc chắn chưa nối được
        bn["loi"] = f"không gửi được: {type(e.reason).__name__}"
        if isinstance(e.reason, CHUA_NOI) or str(e.reason).startswith("Tunnel connection failed"):
            bn["trang_thai"] = "api_tu_choi"
    except (OSError, http.client.HTTPException, ValueError, AttributeError, TypeError, RecursionError) as e:
        bn["loi"] = type(e).__name__
    return bn, "".join(chu).encode("utf-8", "replace").decode()

def tach_ban_va(dau, chu):
    """[(tệp, tìm, thay)] theo thứ tự; dòng dấu sai chỗ, sai dạng hoặc dòng TEP không có cụm ⇒ từ chối cả bản vá."""
    ra, tep, trong, o, gom = [], None, False, None, {}  # trong: đã có TEP mà chưa có cụm nào dưới nó
    for dong in _van(chu.encode(), "bản vá", RC_VA).split("\n"):
        if not dong.startswith(dau):
            if o:
                gom[o].append(dong)
            continue
        lenh = dong[len(dau):]
        if o is None and lenh.startswith(" TEP ") and not trong:
            tep, trong = lenh[5:], True
        elif o is None and lenh == " TIM" and tep:
            o, trong, gom = "TIM", False, {"TIM": [], "THAY": []}
        elif o == "TIM" and lenh == " THAY":
            o = "THAY"
        elif o == "THAY" and lenh == " HET":
            ra.append((tep, *("".join(x + "\n" for x in gom[k]) for k in ("TIM", "THAY"))))
            o = None
        else:
            raise Dung(RC_VA, f"dòng dấu sai chỗ: {dong[:120]!r}")
    if o or trong or not ra:
        raise Dung(RC_VA, "bản vá cụt hoặc không có cụm nào")
    return ra

def tinh_dich(goc, l, chu):
    """{tệp trong write set: (mode, bytes) hoặc None} sau khi áp bản vá lên nền."""
    nen = {p: _blob(goc, l["nen"], p) for p in l["ws"]}
    dich = dict(nen)
    for tep, tim, thay in tach_ban_va(l["dau"], chu):
        if tep not in dich:
            raise Dung(RC_VA, f"bản vá chạm tệp ngoài write set: {tep[:120]!r}")
        cu = dich[tep]
        if (cu is None) != (not tim):
            raise Dung(RC_VA, f"{tep}: TIM rỗng chỉ dành cho tệp chưa có, và tệp chưa có thì TIM phải rỗng")
        if cu is None:
            dich[tep] = ("100644", thay.encode())
            continue
        van, khop = "\n" + _van(cu[1], tep, RC_VA), "\n" + tim
        if (n := sum(van.startswith(khop, i) for i in range(len(van)))) != 1:
            raise Dung(RC_VA, f"{tep}: cụm TIM khớp {n} chỗ, đòi đúng 1: {tim[:120]!r}")
        dich[tep] = (cu[0], van.replace(khop, "\n" + thay, 1)[1:].encode())
    if any(x and not x[1] for x in dich.values()):
        raise Dung(RC_VA, "bản vá để lại tệp rỗng")
    if dich == nen:
        raise Dung(RC_VA, "bản vá không đổi gì so với nền")
    return dich

def _luot_cuoi(goc, a, l):
    tinh = _tinh(doc_so(goc, a.ho_so, l))
    if not tinh:
        raise Dung(RC_LEASE, "lease này chưa có lời gọi nào")
    if (x := tinh[-1])["bn"]["trang_thai"] != "xong":
        raise Dung(RC_LUOT, f"goi-{x['goi']} không dùng được: {x['bn']['trang_thai']}")
    return x["goi"], len(tinh), x["tra_loi"]

def lenh_goi(a, goc):
    """Đếm theo `_tinh`; kể lại mọi lượt không `hong` từ lượt TÍNH đầu tiên, gồm cả lượt API từ chối, và câu trả lời của lượt `xong`."""
    l = doc_lease(goc, a.lease)
    may = _blob(goc, "refs/remotes/origin/master", ".claude/dev/packet_loop.py")
    if not may or not re.search(rb'(?m)^HO_CANON = \{[^\n}]*"deepseek":', may[1] or b""):
        raise Dung(RC_LEASE, "HO_CANON trên origin/master chưa có họ deepseek (ADR-0071 điều h)")
    so = doc_so(goc, a.ho_so, l)
    tinh = _tinh(so)
    if len(tinh) >= TRAN_LUOT:
        raise Dung(RC_HET, f"lease {l['lease']['lease_id']} đã dùng {len(tinh)}/{TRAN_LUOT} lời gọi (ADR-0071 điều c)")
    if bool(tinh) != bool(a.log):
        raise Dung(RC_ARG, "lượt sửa cần --log; lượt soạn đầu không nhận --log")
    ke = [x for x in so[tinh[0]["goi"] - 1 if tinh else len(so):] if x["bn"]["trang_thai"] != "hong"]
    co_dac_ta = not any(x["bn"]["co_dac_ta"] for x in ke)
    log = _quet_log(a.log, a.env)
    chu, nguon = _tin(goc, l, l["oid"], co_dac_ta, _chon(goc, l, a, co_dac_ta), log)
    tin = [{"role": "system", "content": HE_THONG.format(d=l["dau"])}]
    for x in ke:
        tin.append({"role": "user", "content": x["tin"]})
        if x["bn"]["trang_thai"] == "xong":
            tin.append({"role": "assistant", "content": x["tra_loi"]})
    tin.append({"role": "user", "content": chu})
    if (dai := sum(len(t["content"].encode()) for t in tin)) > TRAN_BYTE:
        raise Dung(RC_GUI, f"yêu cầu dài {dai} byte, trần {TRAN_BYTE}: dùng --doan cho tệp lớn")
    tm, n = Path(a.ho_so) / _thu_muc(l), len(so) + 1
    d = tm / f"goi-{n}"
    bn = _co_dinh(l, n) | {"lease_oid": l["oid"], "luot": len(tinh) + 1, "model_yeu_cau": a.model, "bat_dau": time.strftime(DANG_GIO, time.gmtime()), "trang_thai": "dang_goi",
                           "co_dac_ta": co_dac_ta, "nguon": nguon, "log_sha256": [_bam(x.encode()) for x in log]}
    tm.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=tm, prefix=".tam-") as td:  # đủ tệp rồi mới đổi tên: lỗi đĩa không để lại lượt dở
        (moi := Path(td) / "goi").mkdir()
        for i, x in enumerate(log, 1):
            (moi / f"log-{i}.txt").write_bytes(x.encode())
        (moi / "bien_nhan.json").write_bytes(_dong(bn))
        moi.rename(d)  # giữ lượt TRƯỚC khi chạm mạng: chết giữa chừng vẫn tính
    kq, chu = goi_api(a.model, tin)
    than = chu.replace("\r\n", "\r\r\n").encode()  # `text=auto` của kho sẽ đổi CRLF khi commit; có CR lẻ thì git giữ từng byte, `_doc_luot` trả lại
    bn.update(kq, tra_loi_sha256=_bam(than), xong_luc=time.strftime(DANG_GIO, time.gmtime()))
    try:
        (d / "tra_loi.txt").write_bytes(than)
        (d / "bien_nhan.json").write_bytes(_dong(bn))
    except OSError as e:
        raise Dung(RC_LUOT, f"goi-{n} đã tính nhưng không ghi được hồ sơ: {e}") from None
    print(f"goi-{n}, lượt {bn['luot']}/{TRAN_LUOT}: {bn['trang_thai']} — commit và đẩy {d}")
    if bn["trang_thai"] != "xong":
        raise Dung(RC_API if bn["trang_thai"] == "api_tu_choi" else RC_LUOT, f"lượt gọi không trọn: {bn.get('loi') or bn.get('finish_reason')}")
    tinh_dich(goc, l, chu)  # bản vá phải áp được ngay

def lenh_ap(a, goc):
    l = doc_lease(goc, a.lease)
    n, _, chu = _luot_cuoi(goc, a, l)
    dich = tinh_dich(goc, l, chu)
    cay = _goc_cay(a.cay)
    if _git(cay, "status", "--porcelain", "--untracked-files=all") or _git(cay, "ls-files", "--others", "--", *(f":(literal){p}" for p in dich)):
        raise Dung(RC_VA, f"{cay} không sạch, hoặc một tệp write set có trên đĩa mà git đang bỏ qua")
    for f in (cay / p for p, x in dich.items() if x):  # xét hết rồi mới ghi, để không áp dở
        if f.is_dir() or f.parent.resolve() != f.parent or any(q.is_file() for q in f.parents):
            raise Dung(RC_VA, f"{f}: đích là thư mục, hoặc thư mục cha là tệp hay symlink")
    for p, x in dich.items():
        if x is None:
            _git(cay, "rm", "-q", "--ignore-unmatch", "--", f":(literal){p}")
            continue
        f, oid = cay / p, _git(cay, "hash-object", "-w", "--stdin", vao=x[1]).decode().strip()
        f.parent.mkdir(parents=True, exist_ok=True)
        f.unlink(missing_ok=True)  # đường ấy có thể đang là symlink
        f.write_bytes(x[1])  # tự ghi: checkout của git có thể đổi xuống dòng
        f.chmod(int(x[0][3:], 8))
        if f.read_bytes() != x[1]:
            raise Dung(RC_VA, f"{p}: byte trên đĩa khác bản vá")
        _git(cay, "update-index", "--add", "--cacheinfo", f"{x[0]},{oid},{p}")
    print(f"đã áp nguyên văn bản vá goi-{n} vào {cay}")

def lenh_kiem(a, goc):
    l = doc_lease(goc, a.lease, hieu_luc=False)
    n, luot, chu = _luot_cuoi(goc, a, l)
    if not re.fullmatch(r"[0-9a-f]{40}", a.commit) or _git(goc, "cat-file", "--batch-check=%(objecttype)", vao=a.commit.encode()) != b"commit\n":
        raise Dung(RC_ARG, "--commit phải là SHA 40 ký tự của một commit")
    lech = [p for p, x in tinh_dich(goc, l, chu).items() if _blob(goc, a.commit, p) != x]
    doi = _git(goc, "diff-tree", "-r", "--name-only", "--no-renames", "-z", l["nen"], a.commit).decode("utf-8", "surrogateescape")
    lech += [p for p in doi.split("\0") if p and p not in l["ws"]]
    if lech:
        raise Dung(RC_KIEM, f"commit khác nền cộng bản vá goi-{n} ở: {', '.join(lech)}")
    va = _git(goc, "diff-tree", "-p", "--text", "--output-indicator-new=!", "--no-ext-diff", "--no-renames", l["nen"], a.commit)
    them = len(re.findall(rb"(?m)^!", va))  # chỉ dòng thêm mở đầu bằng "!"; numstat trả "-" cho tệp mang -diff
    print(json.dumps({"schema": "deepseek_kiem.v1", "commit": a.commit, "goi": n, "luot": luot, "khop": True, "dong_them": them,
                      "du_kien_dong_them": l["lease"]["du_kien_dong_them"]}, ensure_ascii=False))

def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        with contextlib.suppress(AttributeError):
            s.reconfigure(encoding="utf-8", errors="backslashreplace")
    ap = argparse.ArgumentParser(prog="deepseek_ban_va.py")
    con = ap.add_subparsers(dest="lenh", required=True)
    for ten, ham in (("goi", lenh_goi), ("ap", lenh_ap), ("kiem", lenh_kiem)):
        p = con.add_parser(ten)
        p.set_defaults(ham=ham)
        p.add_argument("--lease", required=True)
        p.add_argument("--ho-so", required=True)
        p.add_argument("--goc", default=str(ROOT))
        if ten == "goi":
            p.add_argument("--model", required=True)
            for co in ("--tep", "--doan", "--log"):
                p.add_argument(co, action="append", default=[])
        else:
            p.add_argument("--cay" if ten == "ap" else "--commit", required=True)
    a = ap.parse_args(argv)
    a.ho_so, a.env = os.path.abspath(a.ho_so), dict(os.environ)  # `git -C` hiểu đường tương đối theo thư mục khác
    os.environ.clear()  # git của công cụ và của cổng lease chỉ thấy biến GIT_* được phép
    os.environ.update({k: v for k, v in a.env.items() if not k.upper().startswith("GIT_") or GIT_DUOC.match(k)},
                      GH_HOST="github.com", GIT_NO_REPLACE_OBJECTS="1")
    try:
        for kho in (a.goc, a.ho_so, getattr(a, "cay", a.goc)):
            if not MAU_ORIGIN.fullmatch(_git(kho, "config", "--get", "remote.origin.url").decode().strip()):
                raise Dung(RC_LEASE, f"origin của {kho} không phải {KHO}")
        if not os.path.samefile(a.ho_so, _goc_cay(a.ho_so)):
            raise Dung(RC_LEASE, f"--ho-so phải là gốc worktree, không phải thư mục con: {a.ho_so}")
        a.ham(a, a.goc)
    except Dung as e:
        print(f"DUNG [{e.ma}]: {e}", file=sys.stderr)
        return e.ma
    except (lp.Chan, OSError) as e:  # lease không đọc được; hồ sơ hay worktree không ghi được; hai phiên giành một số lượt
        print(f"DUNG [{RC_LEASE}]: {type(e).__name__}: {e}", file=sys.stderr)
        return RC_LEASE
    finally:
        os.environ.clear()
        os.environ.update(a.env)
    return 0

if __name__ == "__main__":
    sys.exit(main())

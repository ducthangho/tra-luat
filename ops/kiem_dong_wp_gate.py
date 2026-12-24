#!/usr/bin/env python3
"""kiem-dong-wp-gate-a1 (#1878) — bộ thu đầu vào và quyết định cho `kiem-dong-wp`. Đặc tả: ops/specs/kiem-dong-wp-gate-a1-r2.md
(sha256 2bbfde35…cd19); Q…, QR, QL trong chú thích là số mục của nó. CLI chạy tay, không gọi API ghi:
  --lay --issue N --readback DIR [--repo O/R]                       GET Issue và comment vào DIR; stdout rỗng; mã 0 · 10 · 2
  --issue N --readback DIR --lease OID40:ops/leases/X.yaml [--root .]  một dòng JSON `kiem_dong_wp_gate.v1`; mã 0 DAT · 12 DO ·
                                                                    10 KHONG_DO_DUOC · 2 sai đối số (stdout rỗng)
Không chứng minh lease được đưa là lease cuối: D4 của cổng so nó với `lease_cuoi`, người đọc thấy `lease_nguon`."""
import hashlib
import http.client
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime

GOC_API = "https://api.github.com"
KHO_MAC_DINH = "ducthangho/tra-luat"
CHU_KHO = "ducthangho"
TAC_GIA = (CHU_KHO, "github-actions[bot]")  # Q4.1; ai được miễn vẫn do cổng của master quyết
BIEN_TOKEN = ("GITHUB_PAT", "GH_TOKEN", "GITHUB_TOKEN")
TRAN_TRANG, SO_LAN_THU, HET_GIO_MANG = 100, 3, 30
HET_GIO_GIT, HET_GIO_CONG, CHO_THOAT = 120, 300, 10
CO = ("--lay", "--issue", "--readback", "--repo", "--lease", "--root")
HEX40 = r"[0-9a-f]{40}"
CONG, LAUNCHER = ".claude/dev/packet_loop.py", ".claude/dev/launcher.py"
ADR0060 = "docs/adr/0060-dieu-kien-merge-va-moc-ready.md"
CHUA_REF = "git fetch --prune origin '+refs/heads/*:refs/remotes/origin/*' '+refs/tags/luu-tru/*:refs/tags/luu-tru/*'"
NHAN_DU_LIEU = ("yaml", "yml", "json", "")
KHOA_RIENG = ("dot", "ban_ghi_m8", "nha_lease")  # ba khoá riêng của don_rac.v1 (Q4.5)
KHOA_RA = ("schema", "issue", "quyet_dinh", "ma_ly_do", "ly_do", "thieu", "canh_bao", "lease_nguon", "lease_blob", "lease_id", "packet",
           "merge_commit", "m8_url", "mien_url", "don_rac_url", "master_oid", "gate_rc", "dong_cong")  # mục 2.1, tập đóng
MA_THOAT = {"DAT": 0, "DO": 12, "KHONG_DO_DUOC": 10}
_VANG = object()  # khoá vắng, khác `null` (Q4.0)
_RAO_MO = re.compile(r"^ {0,3}(`{3,}|~{3,})([^\n]*)$")
_RAO_DONG = re.compile(r"^ {0,3}(`{3,}|~{3,})[ \t]*$")
_DAU_M8 = re.compile(r"""^[ \t]*(?:-[ \t]+)?["']?lease_cuoi["']?[ \t]*:""", re.M)
_DAU_DON_RAC = re.compile(r"""schema["']?[ \t]*:[ \t]*["']?don_rac\.v1""")
_MAU_PACKET = r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}"
DONG_DUONG, DONG_CHUA, TIEN_TO_THIEU = "ĐÓNG ĐƯỢC WP", "CHƯA ĐÓNG ĐƯỢC WP", "  THIẾU  "
D5_THIEU_DOT = "D5 thiếu biên nhận đợt 1 hay đợt 2"
_D5_KHONG_DO = re.compile(r"D5 không đo được điều kiện áp cổng dọn rác \(git lỗi\)|"
                          r"D5 biên nhận .*: KHÔNG ĐO ĐƯỢC máy chủ có giữ nha_lease không \(git/ls-remote lỗi\)")

class _Dung(Exception):
    def __init__(self, ma, ly_do=""):
        super().__init__(ma)
        self.ma, self.ly_do = ma, ly_do or ma

class KhongDoDuoc(_Dung):
    quyet_dinh = "KHONG_DO_DUOC"

class Do(_Dung):
    quyet_dinh = "DO"

class DoiSoSai(Exception):
    """Mã 2, stdout rỗng, trước mọi lời gọi mạng."""

def _khop(mau, v):
    return type(v) is str and re.fullmatch(mau, v) is not None

# ---------------------------------------------------------------- Q1.1, QL.1: đối số
def _duong_sach(p):
    return "\\" not in p and not re.search(r"[\x00-\x1f\x7f-\x9f]", p) and not {"", ".", ".."} & set(p.split("/"))

def tach_lease(s):
    m = re.fullmatch(r"([0-9a-f]{40}):(ops/leases/.+\.ya?ml)", s)
    if not m or not _duong_sach(m[2]):
        raise DoiSoSai("--lease phải là <OID40>:ops/leases/….yaml hay .yml, không nhận tên ref")
    return m[1], m[2]

def doc_doi_so(argv):
    ds, con = {}, list(argv)
    while con:
        co = con.pop(0)
        if co not in CO:
            raise DoiSoSai("cờ lạ hay viết tắt")
        if co in ds:
            raise DoiSoSai(f"cờ lặp: {co}")
        if co != "--lay" and (not con or not con[0] or con[0].startswith("--")):
            raise DoiSoSai(f"thiếu giá trị của {co}")
        ds[co] = "" if co == "--lay" else con.pop(0)
    can, them = ({"--lay", "--issue", "--readback"}, {"--repo"}) if "--lay" in ds else ({"--issue", "--readback", "--lease"}, {"--root"})
    if not can <= set(ds):
        raise DoiSoSai("thiếu cờ " + " ".join(sorted(can - set(ds))))
    if set(ds) - can - them:
        raise DoiSoSai("cờ của chế độ kia: " + " ".join(sorted(set(ds) - can - them)))
    if not _khop(r"[1-9][0-9]*", ds["--issue"]):
        raise DoiSoSai("--issue phải khớp [1-9][0-9]*")
    repo = ds.setdefault("--repo", KHO_MAC_DINH)
    if not _khop(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo) or {".", ".."} & set(repo.split("/")):
        raise DoiSoSai("--repo phải là chủ/kho")
    if "--lay" not in ds:
        tach_lease(ds["--lease"])
    return ds

# ---------------------------------------------------------------- tiến trình con, git
def _diet_cay(p):
    """Diệt cả cây tiến trình; `taskkill` có thể từ chối nên người gọi còn phải `wait` để biết đã chết chưa."""
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=CHO_THOAT)
        else:
            os.killpg(p.pid, signal.SIGKILL)
        p.kill()
    except (OSError, subprocess.SubprocessError):
        pass

def _chay(lenh, tran, ra, loi, cwd=None, env=None, canh=None):
    """Nhóm tiến trình riêng, đầu ra vào TỆP: cháu giữ ống thì lần đọc sau khi diệt sẽ treo. Quá `tran` giây ⇒ diệt cây rồi ném."""
    nhom = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    p = subprocess.Popen(lenh, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=ra, stderr=loi, **nhom)
    try:
        return p.wait(tran)
    except BaseException:
        _diet_cay(p)
        try:
            p.wait(CHO_THOAT)
        except subprocess.TimeoutExpired:
            if canh is not None:
                canh.append(f"tiến trình {p.pid} chưa thoát sau khi diệt {CHO_THOAT} giây")
        raise

def git(root, *a, nhan=(0,)):
    """(rc, stdout). Không chạy được, quá HET_GIO_GIT, hay rc ngoài `nhan` (None = nhận mọi rc) ⇒ `git_loi` (QR.2)."""
    with tempfile.TemporaryFile() as ra:
        try:
            rc = _chay(["git", "-C", root, *a], HET_GIO_GIT, ra, subprocess.DEVNULL)
        except (OSError, subprocess.SubprocessError) as e:
            raise KhongDoDuoc("git_loi", f"git {a[0]} không xong: {type(e).__name__}") from None
        ra.seek(0)
        b = ra.read()
    if nhan is not None and rc not in nhan:
        raise KhongDoDuoc("git_loi", f"git {a[0]} trả mã {rc}")
    return rc, b

# ---------------------------------------------------------------- Q1.3, Q4.3: JSON và YAML nghiêm (mọi lỗi ⇒ ValueError)
def _cap(ds):
    d = dict(ds)
    if len(d) != len(ds):
        raise ValueError("khoá trùng")
    return d

def _hang(ten):
    raise ValueError(f"hằng {ten} ngoài JSON")

def doc_json(b):
    try:
        return json.loads(b.decode("utf-8"), object_pairs_hook=_cap, parse_constant=_hang)  # BOM: json.loads tự bác
    except RecursionError:
        raise ValueError("lồng quá sâu") from None

def doc_yaml(b):
    """Cùng luật với `packet_loop._yaml_cay`: kiểm trên cây node trước, chỉ dựng giá trị khi cây sạch."""
    import yaml

    class Nap(yaml.SafeLoader):  # timestamp giữ nguyên chuỗi
        yaml_implicit_resolvers = {k: [r for r in v if r[0] != "tag:yaml.org,2002:timestamp"]
                                   for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()}
    try:
        s = b.decode("utf-8")
        if any(isinstance(e, yaml.AliasEvent) or getattr(e, "anchor", None) for e in yaml.parse(s)):
            raise ValueError("anchor/alias")
        cho = [yaml.compose(s)]
        while cho:
            n = cho.pop()
            if isinstance(n, yaml.MappingNode):
                khoa = [k.value if isinstance(k, yaml.ScalarNode) and k.tag == "tag:yaml.org,2002:str" else None for k, _ in n.value]
                if None in khoa or len(set(khoa)) != len(khoa):
                    raise ValueError("khoá trùng hay không phải chuỗi")
                cho += [v for _, v in n.value]
            elif isinstance(n, yaml.SequenceNode):
                cho += n.value
        return yaml.load(s, Loader=Nap)
    except Exception as e:  # kể cả RecursionError và lỗi dựng giá trị của tag hỏng
        raise ValueError(f"YAML hỏng ({type(e).__name__})") from None

# ---------------------------------------------------------------- Q1.2–Q1.6: readback
def _ngay(v):
    try:
        return _khop(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", v) and bool(datetime.strptime(v, "%Y-%m-%dT%H:%M:%SZ"))
    except ValueError:
        return False

def _hong(ly_do):
    raise KhongDoDuoc("readback_hong", ly_do)

def doc_readback(thu_muc, so):
    """Danh sách comment đã kiểm đủ trường; comment `user: null` không có tác giả tin được nên bỏ ra."""
    def doc(ten):
        try:
            with open(os.path.join(thu_muc, ten), "rb") as f:
                return doc_json(f.read())
        except (OSError, ValueError) as e:
            _hong(f"{ten} không đọc được như JSON nghiêm: {type(e).__name__}")
    i = doc("issue.json")
    if not isinstance(i, dict):
        _hong("issue.json không phải object")
    if type(i.get("number")) is not int or i["number"] != so:
        _hong("issue.json sai number")
    if not _khop(rf"https://github\.com/[^/\s]+/[^/\s]+/(issues|pull)/{so}", i.get("html_url")):
        _hong("issue.json sai html_url")
    if "pull_request" in i:
        raise KhongDoDuoc("la_pr", f"#{so} là pull request, không phải Issue (la_pr)")
    ten = sorted(x for x in os.listdir(thu_muc) if x.lower().startswith("comments_p"))
    trang = [x for x in ten if re.fullmatch(r"comments_p[0-9]{3}\.json", x)]
    if ten != trang:
        _hong("có tệp trang comment sai tên")
    if trang != [f"comments_p{k:03d}.json" for k in range(1, len(trang) + 1)]:
        _hong("trang comment không liên tục từ 1")
    nd = [doc(x) for x in trang]
    if not all(isinstance(t, list) for t in nd):
        _hong("trang comment không phải mảng")
    if not nd or nd[-1] or not all(nd[:-1]):
        _hong("trang comment cuối phải là [] và mọi trang trước khác rỗng")
    ra, da = [], set()
    for c in (c for t in nd for c in t):
        if not (isinstance(c, dict) and type(c.get("id")) is int and c["id"] >= 1 and c["id"] not in da and _ngay(c.get("created_at"))
                and c.get("html_url") == f"{i['html_url']}#issuecomment-{c['id']}" and type(c.get("body")) is str and "user" in c):
            _hong("comment sai id, created_at, html_url, body hay thiếu user")
        da.add(c["id"])
        u = c.get("user")
        if u is None:
            continue
        if not (isinstance(u, dict) and type(u.get("login")) is str and u["login"].strip()):
            _hong("comment có user sai dạng hay login rỗng")
        ra.append(c)
    return ra

class _KhongChuyenHuong(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):  # 3xx thành HTTPError, không đi theo
        return None

def _tai(mo, url, dau):
    """GET một URL; 5xx hay hết giờ thử tối đa SO_LAN_THU lần, mã khác 200 ⇒ hỏng."""
    for lan in range(1, SO_LAN_THU + 1):
        try:
            with mo.open(urllib.request.Request(url, headers=dau, method="GET"), timeout=HET_GIO_MANG) as r:
                ma, b = r.status, r.read()
        except urllib.error.HTTPError as e:
            ma = e.code
            e.close()
        except OSError as e:
            if lan == SO_LAN_THU or not (isinstance(e, TimeoutError) or isinstance(getattr(e, "reason", None), TimeoutError)):
                raise
            continue
        if ma == 200:
            return b
        if not 500 <= ma <= 599:
            break
    _hong(f"HTTP {ma}")

def _ghi(td, ten, b):
    p = os.path.join(td, ten)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(b)
    return p

def _xoa(td, canh):
    for _ in range(6):
        try:
            return shutil.rmtree(td)
        except OSError as e:
            loi = type(e).__name__
            time.sleep(0.2)  # Windows: tiến trình vừa bị diệt nhả handle chậm
    canh.append(f"không xoá được thư mục tạm {td}: {loi}")

def lay(repo, so, dich):
    """Q1.6. Stdout rỗng ở mọi nhánh; stderr chỉ có mã HTTP hay TÊN LỚP ngoại lệ (thông điệp `Invalid header value` chứa cả token)."""
    cha = os.path.dirname(dich) or "."
    if os.path.islink(dich) or not os.path.isdir(cha) or (os.path.lexists(dich) and not (os.path.isdir(dich) and not os.listdir(dich))):
        raise DoiSoSai("--readback phải vắng hay là thư mục rỗng (không symlink), và thư mục cha phải có")
    token = next((t for t in (os.environ.get(k, "").strip() for k in BIEN_TOKEN) if t), None)
    dau = {"Accept": "application/vnd.github+json", "User-Agent": "kiem-dong-wp-gate", **({"Authorization": f"Bearer {token}"} if token else {})}
    mo = urllib.request.build_opener(_KhongChuyenHuong)
    goc, canh = f"{GOC_API}/repos/{repo}/issues/{so}", []
    tam = tempfile.mkdtemp(prefix=".kdwg-", dir=cha)
    try:
        _ghi(tam, "issue.json", _tai(mo, goc, dau))
        for k in range(1, TRAN_TRANG + 2):
            b = _tai(mo, f"{goc}/comments?per_page=100&page={k}", dau)
            _ghi(tam, f"comments_p{k:03d}.json", b)
            t = doc_json(b)
            if not t or type(t) is not list:  # [] là trang cuối; hình khác để doc_readback bác
                break
        else:
            _hong(f"quá {TRAN_TRANG} trang khác rỗng")
        doc_readback(tam, so)
        if os.path.isdir(dich):
            os.rmdir(dich)  # Windows không đổi tên đè lên thư mục rỗng được
        os.rename(tam, dich)
        return 0
    except KhongDoDuoc as e:
        loi = f"{e.ma}: {e.ly_do}"
    except (OSError, http.client.HTTPException, ValueError) as e:
        loi = type(e).__name__
    finally:
        if os.path.isdir(tam):
            _xoa(tam, canh)
    for x in [f"--lay hỏng: {loi}"] + canh:
        print(x, file=sys.stderr)
    return 10

# ---------------------------------------------------------------- QR: mốc ref · QL: lease · Q2: đặc tả
def so_ref(root):
    """Ref cục bộ mà cổng đọc phải bằng máy chủ, cả hai chiều. Trả R = {ref: oid} của máy chủ."""
    rc, b = git(root, "rev-parse", "--is-shallow-repository", nhan=None)
    if rc != 0:
        raise KhongDoDuoc("git_loi", f"git rev-parse --is-shallow-repository trả mã {rc}")
    if b.rstrip(b"\r\n") != b"false":
        raise KhongDoDuoc("kho_nong", "kho nông: chạy git fetch --unshallow rồi đo lại")
    xa = git(root, "ls-remote", "origin", "refs/heads/*", "refs/tags/luu-tru/*")[1]
    gan = git(root, "for-each-ref", "--format=%(objectname)%09%(refname)", "refs/remotes/origin", "refs/tags/luu-tru")[1]
    cap = [[d.partition("\t")[::2] for d in x.decode("utf-8", "surrogateescape").split("\n") if d] for x in (xa, gan)]
    R = {ref: oid for oid, ref in cap[0] if not ref.endswith("^{}")}
    C = {re.sub(r"\Arefs/remotes/origin/", "refs/heads/", ref): oid for oid, ref in cap[1] if ref != "refs/remotes/origin/HEAD"}
    thieu, thua = R.items() - C.items(), C.items() - R.items()
    if thieu or thua:
        raise KhongDoDuoc("ref_lech", f"ref cục bộ lệch máy chủ: thiếu {len(thieu)} cặp, thừa {len(thua)} cặp; chữa: {CHUA_REF}")
    if "refs/heads/master" not in R:
        raise KhongDoDuoc("ref_lech", f"máy chủ không có refs/heads/master; chữa: {CHUA_REF}")
    return R

def doc_blob(root, oid, duong):
    """QL.2, Q2.2: ("co", oid blob, byte) · ("vang", …) commit có mà đường dẫn vắng hay sai mode · ("mat", …) commit vắng."""
    rc, b = git(root, "cat-file", "-t", oid, nhan=None)
    if rc != 0 or b.strip() != b"commit":
        return "mat", None, None
    muc = git(root, "--literal-pathspecs", "ls-tree", "-z", oid, "--", duong)[1].split(b"\0")[:-1]
    m = re.match(rb"(?:100644|100755) blob ([0-9a-f]{40})\t", muc[0]) if len(muc) == 1 else None
    if not m:
        return "vang", None, None
    return "co", m[1].decode(), git(root, "cat-file", "blob", m[1].decode())[1]

def doc_lease(root, so, nguon):
    """QL.2, QL.3. Trả (mapping, byte gốc, oid commit, oid blob)."""
    try:
        oid, duong = tach_lease(nguon)
    except DoiSoSai as e:
        raise KhongDoDuoc("lease_hong", str(e)) from None
    loai, blob, b = doc_blob(root, oid, duong)
    if loai != "co":
        raise KhongDoDuoc("lease_hong", "commit của lease vắng khỏi kho" if loai == "mat" else "commit của lease không có tệp thường ấy")
    try:
        ls = doc_yaml(b)
    except ValueError as e:
        raise KhongDoDuoc("lease_hong", f"lease không đọc được: {e}") from None
    if not isinstance(ls, dict) or not (type(ls.get("packet_issue")) is int and ls["packet_issue"] == so):
        raise KhongDoDuoc("lease_hong", f"lease không phải mapping có packet_issue là số nguyên {so}")
    if not all(type(v) is str and v != "" and v == v.strip() for v in (ls.get("lease_id"), ls.get("packet_id"))):
        raise KhongDoDuoc("lease_hong", "lease_id hay packet_id rỗng, thừa khoảng trắng hay không phải chuỗi")
    if not all(type(ls.get(k)) is int and ls[k] >= 1 for k in ("revision", "generation")):
        raise KhongDoDuoc("lease_hong", "revision hay generation không phải số nguyên ≥ 1")
    return ls, b, oid, blob

def doc_dac_ta(root, ls, lease_oid, h, master):
    """Q2.1–Q2.4: byte đặc tả có sha256 bằng `spec_hash`. Có `spec_ref` thì chỉ đọc tại OID ấy, không rơi về nguồn khác."""
    bam, duong = ls.get("spec_hash"), ls.get("spec_path")
    if not _khop(r"[0-9a-f]{64}", bam):
        raise KhongDoDuoc("khong_doc_duoc_dac_ta", "spec_hash của lease không phải 64 hex thường")
    if type(duong) is not str or not _duong_sach(duong) or duong != duong.strip():
        raise KhongDoDuoc("khong_doc_duoc_dac_ta", "spec_path của lease không phải đường dẫn tương đối sạch")
    if "spec_ref" in ls:
        m = re.fullmatch(r"(refs/heads/[^\s@:\\]+)@([0-9a-f]{40})", ls["spec_ref"]) if type(ls["spec_ref"]) is str else None
        if not m or git(root, "check-ref-format", m[1], nhan=(0, 1))[0] != 0:
            raise Do("spec_ref_sai", "spec_ref của lease phải là refs/heads/<nhánh>@<OID40>")
        if ls.get("spec_sha256_required", bam) != bam:
            raise Do("spec_hash_lech", "spec_sha256_required của lease khác spec_hash")
        nguon = [m[2]]
    else:
        nguon = [h] if _khop(HEX40, h) else []
        nguon += [lease_oid, master]
    thay = []
    for x in nguon:
        loai, _, b = doc_blob(root, x, duong)
        if loai == "co" and hashlib.sha256(b).hexdigest() == bam:
            return b
        thay.append(loai)
    if "mat" in thay or "co" not in thay:
        raise KhongDoDuoc("khong_doc_duoc_dac_ta", "commit nguồn của đặc tả vắng khỏi kho, hay không nguồn nào có tệp đặc tả")
    raise Do("spec_hash_lech", "không bản đặc tả nào đọc được có sha256 bằng spec_hash")

def ap_adr0060(root, b, master):
    """Q2.5: 0 dòng khai ⇒ áp; đúng 1 dòng đúng mẫu và OID land qua đủ ba phép ⇒ áp; còn lại `DO`. Không có nhánh "không áp"."""
    dong = [x for x in b.split(b"\n") if x.startswith(b"dieu_kien_merge:")]
    if not dong:
        return
    m = re.fullmatch(rb"dieu_kien_merge: ADR-0060@([0-9a-f]{40})", dong[0]) if len(dong) == 1 else None
    if m:
        L = m[1].decode()
        tai_oid = git(root, "cat-file", "-e", f"{L}:{ADR0060}", nhan=None)[0] == 0
        co_cha = git(root, "cat-file", "-t", f"{L}^1", nhan=None)[1].strip() == b"commit"
        cha_vang_tep = git(root, "cat-file", "-e", f"{L}^1:{ADR0060}", nhan=None)[0] != 0
        tren_master = m[1] in git(root, "rev-list", "--first-parent", master)[1].split()
        if tai_oid and co_cha and cha_vang_tep and tren_master:
            return
    raise Do("dieu_kien_merge_sai", "dòng dieu_kien_merge của đặc tả lặp, sai mẫu hay OID không phải lần land ADR-0060")

# ---------------------------------------------------------------- Q4: đọc comment
def khoi_rao(than):
    """Q4.2, luật của `packet_loop._che_khong_render` sau khi đổi CRLF. Trả (chữ đã che, [(chi_so_khoi, nhãn, nội dung)]); khối có dòng
    mở trong `<!-- … -->` không phải lời khai nên vắng khỏi danh sách, chỉ số vẫn đếm nó."""
    than = than.replace("\r\n", "\n")
    ra, khoi, rao, vt = [], [], None, 0
    for d in than.split("\n"):
        che = True
        if rao is None:
            m = _RAO_MO.match(d)
            if m and not (m[1][0] == "`" and "`" in m[2]):
                rao = m[1]
                khoi.append((vt, m[2], []))
            else:
                che = False
        else:
            m = _RAO_DONG.match(d)
            if m and m[1][0] == rao[0] and len(m[1]) >= len(rao):
                rao = None
            else:
                khoi[-1][2].append(d)
        ra.append(" " * len(d) if che else d)
        vt += len(d) + 1
    chu, vung, i = "\n".join(ra), [], 0
    while (j := chu.find("<!--", i)) != -1:
        k = chu.find("-->", j + 4)
        i = len(chu) if k == -1 else k + 3
        vung.append((j, i))
        chu = chu[:j] + re.sub(r"[^\n]", " ", chu[j:i]) + chu[i:]
    return chu, [(so, re.split(r"[ \t]+", info.strip(" \t"))[0].lower(), "\n".join(nd)) for so, (vt, info, nd) in enumerate(khoi)
                 if not any(j <= vt < i for j, i in vung)]

def _khoi_cua(cm):
    """Q4.1: ((created_at, id, chi_so_khoi), nhãn, nội dung, comment) của tác giả tin được, cũ trước mới sau."""
    return sorted((((c["created_at"], c["id"], so), nhan, nd, c) for c in cm if c["user"]["login"] in TAC_GIA
                   for so, nhan, nd in khoi_rao(c["body"])[1]), key=lambda x: x[0])

def _khoi_m8(nd):
    """(là khối M8?, mapping hay None khi không đọc được hay không phải mapping)."""
    try:
        d = doc_yaml(nd.encode("utf-8"))
    except ValueError:
        return bool(_DAU_M8.search(nd)), None
    if isinstance(d, dict):
        return "lease_cuoi" in d or ("merge_commit" in d and "tree_m" in d), d
    return _DAU_M8.search(nd) is not None, None

def thu_m8(cm, pid, canh):
    """Q4.4. Trả (nội dung khối, mapping, comment) của khối hợp lệ mới nhất."""
    tot = hong = None
    for khoa, nhan, nd, c in _khoi_cua(cm):
        if nhan not in NHAN_DU_LIEU:
            if _DAU_M8.search(nd):
                canh.append(f"{c['html_url']}: khối có dấu M8 trong rào nhãn {nhan}, không xét")
            continue
        la_m8, d = _khoi_m8(nd)
        if not la_m8:
            continue
        d = d or {}
        p = d.get("packet")
        if type(p) is str and re.fullmatch(_MAU_PACKET, p) and p.casefold() != pid.casefold():  # bước 1: mẫu là danh sách CHO PHÉP
            canh.append(f"{c['html_url']}: M8 của packet khác ({p}), bỏ")
            continue
        if nhan in ("json", "") or p != pid or not all(type(d.get(k)) is str and d[k].strip() for k in ("merge_commit", "lease_cuoi")):
            hong = (khoa, c)
        else:
            tot = (khoa, nd, d, c)
    if hong and (tot is None or hong[0] > tot[0]):
        raise KhongDoDuoc("khoi_hong", f"khối M8 hỏng mới hơn bản hợp lệ: {hong[1]['html_url']}")
    if tot is None:
        raise KhongDoDuoc("khong_co_m8", f"không có khối M8 nào của packet {pid}")
    return tot[1:]

def thu_don_rac(cm, so, canh):
    """Q4.5. Trả C = {đợt: (khoá thứ tự, nội dung khối, object, comment)}. Không xét `ban_ghi_m8`: cổng xét."""
    C, hong, sai_khuon = {}, [], []
    for khoa, nhan, nd, c in _khoi_cua(cm):
        if nhan not in NHAN_DU_LIEU:
            if _DAU_DON_RAC.search(nd):
                canh.append(f"{c['html_url']}: don_rac.v1 trong rào nhãn {nhan}, không xét")
            continue
        if _khoi_m8(nd)[0]:
            continue
        d = None
        for doc in (doc_json,) if nhan == "json" else (doc_json, doc_yaml):
            try:
                d = doc(nd.encode("utf-8"))
                break
            except ValueError:
                pass
        if isinstance(d, dict):
            s = d.get("schema")
            if type(s) is str and s.strip():
                if s.strip() != "don_rac.v1":
                    continue
            elif not any(k in d for k in KHOA_RIENG):
                continue
        else:
            d = None
            if not ("don_rac.v1" in nd if nhan == "json" else _DAU_DON_RAC.search(nd)):
                continue
        o = d or {}
        p, dot, che_do = o.get("packet", _VANG), o.get("dot", _VANG), o.get("che_do")
        if (type(p) is int and p >= 1 and p != so) or che_do == "chay_kho":  # bước 1
            continue
        co_dot = type(dot) is int and dot in (1, 2)
        muc = (khoa, (dot,) if co_dot else (1, 2), c)
        if nhan != "json":  # bước 2
            sai_khuon.append(muc)
        elif d is None or d.get("schema") != "don_rac.v1" or che_do != "ap_dung":
            hong.append(muc)
        elif dot is None and (p is None or (type(p) is int and p == so)):  # bước 3: lệnh pr, may và lượt theo lịch
            continue
        elif type(p) is int and p == so and co_dot:  # bước 4
            C[dot] = (khoa, nd, d, c)
        else:
            hong.append(muc)
    for khoa, dots, c in hong:
        if any(x not in C or khoa > C[x][0] for x in dots):
            raise KhongDoDuoc("khoi_hong", f"khối don_rac.v1 hỏng mới hơn bản hợp lệ: {c['html_url']}")
    for khoa, dots, c in sai_khuon:
        if any(x in C and khoa > C[x][0] for x in dots):
            raise KhongDoDuoc("khoi_hong", f"biên nhận sai khuôn mới hơn bản JSON hợp lệ: {c['html_url']}")
        canh.append(f"{c['html_url']}: biên nhận don_rac.v1 không ở rào json, bỏ qua")
    return C

def thu_mien(cm, M, canh):
    """Q4.6. Comment mới nhất của chủ kho có dòng neo `M`, hay None. Dòng tách như `_dong_chu_kho` (cả \\v, \\f, U+0085, U+2028); phần
    đứng trước đọc ở body gốc theo VỊ TRÍ ký tự, vì che rào và HTML giữ độ dài mà có thể nuốt dấu tách dòng."""
    if not _khop(HEX40, M):
        return None
    chon = None
    for c in sorted(cm, key=lambda c: (c["created_at"], c["id"])):
        if c["user"]["login"] != CHU_KHO:
            continue
        che, goc, vt, neo = khoi_rao(c["body"])[0], c["body"].replace("\r\n", "\n"), 0, False
        for d in che.splitlines(keepends=True):
            dau, vt = vt, vt + len(d)
            if not d.strip().startswith("mien_cong:"):
                continue
            tu = d.strip()[len("mien_cong:"):].split()
            if goc[dau:dau + d.index("mien_cong:")].strip():
                canh.append(f"{c['html_url']}: có chữ đứng trước mien_cong:, cổng không thấy dòng ấy")
            elif tu and tu[0] == M:
                neo = True
            elif not tu or not _khop(HEX40, tu[0]):
                canh.append(f"{c['html_url']}: dòng mien_cong: không neo SHA 40 hex")
        if neo:
            if chon:
                canh.append(f"{chon['html_url']}: miễn cũ hơn cũng neo {M}, cổng chỉ nhận một comment")
            chon = c
    return chon

# ---------------------------------------------------------------- Q5: gọi cổng, kết luận
def goi_cong(root, master, m8, lease, don, mien, canh):
    """Chạy cổng của `master` trong thư mục tạm. Trả (rc, dòng stdout, dòng stderr đã thay đường dẫn tạm bằng <tam>)."""
    td = tempfile.mkdtemp(prefix="kdwg-")
    try:
        cong, _ = [_ghi(td, t, git(root, "show", f"{master}:{t}")[1]) for t in (CONG, LAUNCHER)]
        lenh = [sys.executable, "-B", cong, "kiem-dong-wp", "--root", root, "--bien-ban", _ghi(td, "m8.yaml", m8.encode("utf-8")),
                "--lease", _ghi(td, "lease.yaml", lease)]
        for x in sorted(don):
            lenh += ["--bien-nhan-don", _ghi(td, f"don_rac_dot{x}.json", don[x][1].encode("utf-8"))]
        if mien:
            lenh += ["--chu-kho-comment", _ghi(td, "mien.json", json.dumps(mien).encode("ascii"))]
        tep = [os.path.join(td, "stdout"), os.path.join(td, "stderr")]
        with open(tep[0], "wb") as ra, open(tep[1], "wb") as loi:
            rc = _chay(lenh, HET_GIO_CONG, ra, loi, cwd=root, env=dict(os.environ, PYTHONUTF8="1"), canh=canh)
        dong = []
        for p in tep:
            with open(p, "rb") as f:
                dong.append(re.split(r"\r?\n", f.read().decode("utf-8", "replace").replace(td + os.sep, "<tam>/")))
    except subprocess.TimeoutExpired:
        raise KhongDoDuoc("cong_qua_gio", f"cổng chạy quá {HET_GIO_CONG} giây, đã diệt cả cây tiến trình") from None
    finally:
        _xoa(td, canh)
    return rc, dong[0], dong[1]

def ket_luan(kq, rc, ra, loi, du_hai_dot):
    """Q5.3: DAT thì trả về; còn lại ném `Do` hay `KhongDoDuoc`."""
    duong = [x for x in ra if x.startswith(DONG_DUONG)]
    chua = [x for x in loi if x.startswith(DONG_CHUA)]
    kq["gate_rc"], kq["thieu"] = rc, [x[len(TIEN_TO_THIEU):] for x in loi if x.startswith(TIEN_TO_THIEU)]
    mau = rf"{DONG_DUONG} {re.escape(kq['packet'])}( \(CÓ MIỄN: D[0-9]+b?(,D[0-9]+b?)*\))? — merge {re.escape(kq['merge_commit'])}"
    if rc == 0 and len(duong) == 1 and re.fullmatch(mau, duong[0]):
        kq["dong_cong"] = duong[0]
        return
    if rc == 12 and chua and kq["thieu"]:
        kq["dong_cong"] = chua[0]
        con = [x for x in kq["thieu"] if not _D5_KHONG_DO.fullmatch(x)]
        if len(con) < len(kq["thieu"]) and all(x == D5_THIEU_DOT and du_hai_dot for x in con):
            raise KhongDoDuoc("cong_khong_do_duoc", "cổng không đo được D5 (git hay ls-remote lỗi), không phải thiếu điều kiện")
        raise Do("cong_do", f"cổng nêu {len(kq['thieu'])} điều kiện thiếu")
    raise KhongDoDuoc("cong_khong_ro", f"cổng trả mã {rc} mà đầu ra không khớp dạng đạt hay dạng thiếu")

def quyet_dinh(root, so, thu_muc, tim_lease):
    """Lõi, thứ tự Q5. `tim_lease(root, so, R, nha_lease) -> "<OID40>:<đường dẫn>"` là mối nối của A2 (QL.4)."""
    kq = dict(dict.fromkeys(KHOA_RA), schema="kiem_dong_wp_gate.v1", issue=so, thieu=[], canh_bao=[], don_rac_url=[])
    canh = kq["canh_bao"]
    try:
        cm = doc_readback(thu_muc, so)
        R = so_ref(root)
        master = kq["master_oid"] = R.get("refs/heads/master")
        C = thu_don_rac(cm, so, canh)
        kq["don_rac_url"] = [C[x][3]["html_url"] for x in sorted(C)]
        nha = C[2][2].get("nha_lease") if 2 in C else None
        kq["lease_nguon"] = tim_lease(root, so, R, nha if _khop(HEX40, nha) else None)
        ls, byte_lease, oid, kq["lease_blob"] = doc_lease(root, so, kq["lease_nguon"])
        kq["lease_id"], kq["packet"] = ls["lease_id"], ls["packet_id"]
        nd, m8, c = thu_m8(cm, ls["packet_id"], canh)
        kq["merge_commit"], kq["m8_url"] = m8["merge_commit"], c["html_url"]
        dac_ta = doc_dac_ta(root, ls, oid, m8.get("head_da_review"), master)
        ap_adr0060(root, dac_ta, master)
        mien = thu_mien(cm, m8["merge_commit"], canh)
        kq["mien_url"] = mien and mien["html_url"]
        ket_luan(kq, *goi_cong(root, master, nd, byte_lease, C, mien, canh), len(C) == 2)
        kq["quyet_dinh"] = "DAT"
    except _Dung as e:
        kq.update(quyet_dinh=e.quyet_dinh, ma_ly_do=e.ma, ly_do=e.ly_do)
    except Exception as e:  # Q5.4: chỉ tên lớp, thông điệp có thể chứa dữ liệu lạ
        kq.update(quyet_dinh="KHONG_DO_DUOC", ma_ly_do="loi_bat_ngo", ly_do=f"ngoại lệ bất ngờ: {type(e).__name__}")
    return kq

def xuat(kq):
    """Stdout đúng một dòng JSON ASCII (U+2028 trong chuỗi không tách được dòng); chẩn đoán ra stderr; trả mã thoát."""
    print(json.dumps(kq), flush=True)
    for x in [f"{kq['quyet_dinh']} {kq['ly_do'] or kq['dong_cong']}"] + kq["thieu"] + kq["canh_bao"]:
        print(x, file=sys.stderr)
    return MA_THOAT[kq["quyet_dinh"]]

def main(argv=None):
    try:
        ds = doc_doi_so(sys.argv[1:] if argv is None else argv)
        if "--lay" in ds:
            return lay(ds["--repo"], int(ds["--issue"]), os.path.normpath(ds["--readback"]))
    except DoiSoSai as e:
        print(f"đối số sai: {e}", file=sys.stderr)
        return 2
    except Exception as e:  # --lay: stdout rỗng cả khi lỗi bất ngờ
        print(f"loi_bat_ngo: {type(e).__name__}", file=sys.stderr)
        return 10
    return xuat(quyet_dinh(os.path.abspath(ds.get("--root", ".")), int(ds["--issue"]), ds["--readback"], lambda *_: ds["--lease"]))

if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())

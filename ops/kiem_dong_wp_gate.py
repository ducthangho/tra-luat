#!/usr/bin/env python3
"""kiem-dong-wp-gate-a1 (#1878) — bộ thu đầu vào và quyết định cho `kiem-dong-wp`. Đặc tả: ops/specs/kiem-dong-wp-gate-a1-r2.md
(sha256 2bbfde35…cd19); Q…, QR, QL trong chú thích là số mục của nó, riêng Q3 là của kiem-dong-wp-gate-a2-r2.md (#1879, sha256
8c06f7cc…725a). CLI chạy tay, không gọi API ghi:
  --lay --issue N --readback DIR [--repo O/R]                       GET Issue và comment vào DIR; stdout rỗng; mã 0 · 10 · 2
  --issue N --readback DIR [--lease OID40:ops/leases/X.yaml] [--root .]  một dòng JSON `kiem_dong_wp_gate.v1`; mã 0 DAT · 12 DO ·
                                                                    10 KHONG_DO_DUOC · 2 sai đối số (stdout rỗng)
Vắng `--lease` thì `tim_lease` tự tìm trên mọi ref của máy chủ. Không chứng minh lease ấy là lease cuối: D4 của cổng so nó với
`lease_cuoi`, người đọc thấy `lease_nguon`."""
import contextlib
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
    can, them = ({"--lay", "--issue", "--readback"}, {"--repo"}) if "--lay" in ds else ({"--issue", "--readback"}, {"--lease", "--root"})
    if not can <= set(ds):
        raise DoiSoSai("thiếu cờ " + " ".join(sorted(can - set(ds))))
    if set(ds) - can - them:
        raise DoiSoSai("cờ của chế độ kia: " + " ".join(sorted(set(ds) - can - them)))
    if not _khop(r"[1-9][0-9]*", ds["--issue"]):
        raise DoiSoSai("--issue phải khớp [1-9][0-9]*")
    repo = ds.setdefault("--repo", KHO_MAC_DINH)
    if not _khop(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo) or {".", ".."} & set(repo.split("/")):
        raise DoiSoSai("--repo phải là chủ/kho")
    if "--lease" in ds:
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

def _chay(lenh, tran, ra, loi, cwd=None, env=None, canh=None, vao=subprocess.DEVNULL):
    """Nhóm tiến trình riêng, đầu ra vào TỆP: cháu giữ ống thì lần đọc sau khi diệt sẽ treo. Quá `tran` giây ⇒ diệt cây rồi ném."""
    nhom = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    p = subprocess.Popen(lenh, cwd=cwd, env=env, stdin=vao, stdout=ra, stderr=loi, **nhom)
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

def git(root, *a, nhan=(0,), vao=None):
    """(rc, stdout). Không chạy được, quá HET_GIO_GIT, hay rc ngoài `nhan` (None = nhận mọi rc) ⇒ `git_loi` (QR.2). `vao`: byte cho
    stdin, đi qua tệp tạm (Q3.2)."""
    with tempfile.TemporaryFile() as ra, tempfile.TemporaryFile() as tv:
        tv.write(vao or b"")
        tv.seek(0)
        try:
            rc = _chay(["git", "-C", root, *a], HET_GIO_GIT, ra, subprocess.DEVNULL, vao=subprocess.DEVNULL if vao is None else tv)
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

# ---------------------------------------------------------------- Q3 (đặc tả A2): tự tìm lease của Issue trên mọi ref của R
DANH_TINH = ("lease_id", "spec_hash", "spec_path", "spec_ref", "spec_sha256_required")  # Q3.9
TRUONG = DANH_TINH + ("packet_issue", "role", "packet_id", "revision", "generation", "da_bi_thay_the", "leased_at_utc", "lease_until",
                      "lease_expires_at_utc")  # Q3.3: mười bốn trường bước quét đọc
VAI, VAI_BO = ("executor", "operator"), ("reviewer", "executor_dispatcher", "operator_dispatcher")  # Q3.5
SAI_KIEU = object()  # giá trị không phải scalar thường, khác mọi giá trị thật
TRAN_NGUON = 5  # Q3.10
_TAG = "tag:yaml.org,2002:"
_TAG_THUONG = tuple(_TAG + x for x in ("str", "int", "float", "bool", "null"))
_DAU_VAT = re.compile(rb"([0-9a-f]{40}) (commit|tree|blob|tag) ([0-9]+)\n")
_MUC_CAY = re.compile(rb"([0-7]+) ([^\0]+)\0(.{20})", re.S)
_BAN_GHI = re.compile(r":[0-7]{6} [0-7]{6} ([0-9a-f]{40}) ([0-9a-f]{40}) ([A-Z])\0([^\0]+)\0")
_DONG_ISSUE = re.compile(rb"^packet_issue:[ \t]*([1-9][0-9]*)[ \t]*(?:#[^\r\n]*)?\r?$", re.M)  # với byte, ^ và $ chỉ nhận b"\n"

def _byte(s):
    return s.encode("utf-8", "surrogateescape")

def _lo(root, ten, loai=None, lenh="--batch"):
    """Một lượt `git cat-file` cho mọi tên: [(oid, loại, byte)], vắng là (None, None, b""). Có `loai` ⇒ mục khác loại ấy là `git_loi`."""
    b, i, ra = git(root, "cat-file", lenh, vao="".join(f"{x}\n" for x in ten).encode())[1], 0, []
    for x in ten:
        m = _DAU_VAT.match(b, i)
        i = m.end() if m else b.find(b"\n", i) + 1
        dai = int(m[3]) if m and lenh == "--batch" else 0
        ra.append((m[1].decode(), m[2].decode(), b[i:i + dai]) if m else (None, None, b""))
        i += dai + 1 if m and lenh == "--batch" else 0
        if loai and ra[-1][1] != loai:
            raise KhongDoDuoc("git_loi", f"{x} không phải {loai}")
    return ra

def _ly_do(luat, viec, nguon):
    """Q3.10: số mục của luật đã dừng, tối đa TRAN_NGUON nguồn chép thẳng được vào `--lease`, rồi số còn lại."""
    con = len(nguon) - TRAN_NGUON
    return f"{luat}: {viec}: " + ", ".join(nguon[:TRAN_NGUON]) + (f"; còn {con} nguồn" if con > 0 else "")

def _quet(root, R):
    """Q3.2. Trả ([(ref, commit đã lột tag, {đường dẫn: oid blob})] xếp theo byte của tên ref, {oid blob: byte}). Đọc cây `ops` rồi mới tới
    `leases`, vì hỏi thẳng `<oid>:ops/leases` thì gitlink cũng ra "missing" như khi vắng."""
    ref, cay, tep = sorted(R, key=_byte), {}, {}
    cm = [x[0] for x in _lo(root, [R[r] + "^{commit}" for r in ref], "commit", "--batch-check")]
    ops = [x[0] if x[1] == "tree" else None for x in _lo(root, [f"{c}:ops" for c in cm], None, "--batch-check")]
    def doc(cho):
        cho = sorted(cho - cay.keys())
        for o, x in zip(cho, _lo(root, cho, "tree")):
            cay[o] = {sys.intern(t.decode("utf-8", "surrogateescape")): (m, sys.intern(h.hex())) for m, t, h in _MUC_CAY.findall(x[2])}
    doc({o for o in ops if o})
    goc = [cay[o].get("leases") if o else None for o in ops]
    if la := [f"{c}:ops/leases" for c, x in zip(cm, goc) if x and x[0] != b"40000"]:
        raise KhongDoDuoc("lease_hong", _ly_do("Q3.2", "ops/leases không phải cây", la))
    cho = {x[1] for x in goc if x}
    while cho:
        doc(cho)
        cho = {h for o in cho for m, h in cay[o].values() if m == b"40000"} - cay.keys()
    for g in {x[1] for x in goc if x}:
        tep[g], ngan = {}, [("ops/leases/", g)]
        while ngan:
            td, o = ngan.pop()
            for t, (m, h) in cay[o].items():
                if m == b"40000":
                    ngan.append((f"{td}{t}/", h))
                elif m in (b"100644", b"100755") and t.endswith((".yaml", ".yml")):
                    tep[g][sys.intern(td + t)] = h
    blob = sorted({h for t in tep.values() for h in t.values()})
    return [(r, c, tep[x[1]]) for r, c, x in zip(ref, cm, goc) if x], {o: x[2] for o, x in zip(blob, _lo(root, blob, "blob"))}

def doc_noi(b):
    """Q3.3, bộ đọc nới, chỉ dùng để quét: {trường: giá trị} của TRUONG ở mức đỉnh. Không đọc được ⇒ {}, tức cũng là không rõ chủ."""
    import yaml
    try:
        nap, ra = yaml.SafeLoader(b.decode("utf-8")), {}
        nap.yaml_implicit_resolvers = {k: [r for r in v if r[0] != _TAG + "timestamp"] for k, v in nap.yaml_implicit_resolvers.items()}
        n = nap.get_single_node()
        for k, v in n.value if isinstance(n, yaml.MappingNode) else ():
            if k.tag == _TAG + "merge":
                raise ValueError("khoá gộp")
            if k.tag != _TAG + "str" or k.value not in TRUONG:
                continue
            if k.value in ra:
                raise ValueError("khoá trùng")
            ra[k.value] = SAI_KIEU
            if isinstance(v, yaml.ScalarNode) and v.tag in _TAG_THUONG:
                with contextlib.suppress(Exception):  # dựng ném lỗi (`!!int abc`) thì vẫn là SAI_KIEU
                    ra[k.value] = nap.construct_object(v)
        return ra
    except Exception:  # kể cả RecursionError, alias không có neo, hai tài liệu, byte không phải UTF-8
        return {}

def _cua_ai(b, so):
    """Q3.3: ("khac" | "N" | "hong" | "bo", trường). Số N chỉ dò ở blob không rõ chủ, vì `1_852` không chứa chữ `1852`."""
    nhanh = _DONG_ISSUE.findall(b)
    if b.count(b"packet_issue") == 1 and nhanh and nhanh[0] != b"%d" % so:
        return "khac", {}
    d = doc_noi(b)
    p = d.get("packet_issue")
    if type(p) is int:
        return ("N" if p == so else "khac"), d
    return ("hong" if re.search(rb"(?<![0-9])%d(?![0-9])" % so, b) else "bo"), d

def _ban_cu(root, dau, duong):
    """Q3.4: các blob đã có bản sau của chính tệp ấy. Cạnh cũ → mới chỉ từ bản ghi `M`, riêng từng đường dẫn, xét mọi blob ở đầu ref."""
    o = {p: {t[p] for _, _, t in dau if p in t} for p in duong}
    nhieu, canh, cu = sorted(p for p in o if len(o[p]) > 1), {}, set()
    if not nhieu:
        return cu
    vao = "".join(sorted({f"{c}\n" for _, c, t in dau if any(p in t for p in nhieu)})).encode()
    b = git(root, "--literal-pathspecs", "-c", "log.follow=false", "-c", "log.showSignature=false", "log", "--stdin", "--no-merges",
            "--full-history", "--raw", "-z", "--no-abbrev", "--no-renames", "--no-color", "--format=", "--", *nhieu, vao=vao)[1]
    for x, y, loai, p in _BAN_GHI.findall(b.decode("utf-8", "surrogateescape")):
        if loai == "M" and x != y and "0" * 40 not in (x, y):
            canh.setdefault((p, x), set()).add(y)
    def toi(p, x):
        da, cho = set(), [x]
        while cho:
            moi = canh.get((p, cho.pop()), set()) - da
            da |= moi
            cho += moi
        return da
    for p in nhieu:
        den = {x: toi(p, x) for x in o[p]}
        cu |= {x for x in den for y in den if x != y and y in den[x] and x not in den[y]}
    return cu

def _sai_truong(d):
    """Q3.6; vế cuối phủ đủ mười hai trường còn lại vì `packet_issue` và `role` đã qua Q3.3, Q3.5."""
    return not (all(type(x) is str and x and x == x.strip() for x in (d.get("lease_id"), d.get("packet_id")))
                and all(type(x) is int and x >= 1 for x in (d.get("revision"), d.get("generation")))
                and type(d.get("da_bi_thay_the")) in (str, type(None)) and SAI_KIEU not in d.values())

def tim_lease(root, so, R, nha_lease):
    """Q3.2–Q3.10. Trả "<OID40>:<đường dẫn>" của lease cuối của Issue `so`; không chắc thì ném mã, `ly_do` nêu nguồn để đưa `--lease`."""
    dau, tep = _quet(root, R)
    ai = {x: _cua_ai(b, so) for x, b in tep.items()}
    cua_n, hong = ({x: d for x, (t, d) in ai.items() if t == k} for k in ("N", "hong"))
    def nguon(x):
        return next((c, min((p for p in t if t[p] == x), key=_byte)) for _, c, t in dau if x in t.values())
    def ke(luat, viec, ds):
        ng = {x: nguon(x) for x in ds}
        return _ly_do(luat, viec, [":".join(ng[x]) for x in sorted(ng, key=lambda x: (_byte(ng[x][1]), x))])
    cu = _ban_cu(root, dau, {p for _, _, t in dau for p, x in t.items() if x in cua_n or x in hong})
    if sai := [x for x in hong if x not in cu]:
        raise KhongDoDuoc("lease_hong", ke("Q3.4", "blob hỏng có dấu vết của Issue", sai))
    con = {x: d for x, d in cua_n.items() if x not in cu}
    if sai := [x for x, d in con.items() if d.get("role", "executor") not in VAI + VAI_BO]:
        raise KhongDoDuoc("lease_hong", ke("Q3.5", "role lạ", sai))
    uv = {x: d for x, d in con.items() if d.get("role", "executor") in VAI}
    if not uv:
        raise KhongDoDuoc("khong_thay_lease", f"Q3.5: không ref nào của máy chủ có lease executor hay operator của Issue {so}")
    if sai := [x for x, d in uv.items() if _sai_truong(d)]:
        raise KhongDoDuoc("lease_hong", ke("Q3.6", "ứng viên có trường thiếu hay sai kiểu", sai))
    dich = {}  # Q3.7: {lease_id: tập đích}, gom từ mọi blob còn lại của lease ấy
    for d in uv.values():
        t = (d.get("da_bi_thay_the") or "").strip()
        if t and t != d["lease_id"]:
            dich.setdefault(d["lease_id"], set()).add(t)
    ten = {d["lease_id"] for d in uv.values()}
    dung = {x: d for x, d in uv.items() if not dich.get(d["lease_id"], set()) & ten}
    if not dung:
        raise KhongDoDuoc("lease_mo_ho", ke("Q3.7", "mọi ứng viên đều có bia mộ trỏ nhau", uv))
    if len({d["packet_id"] for d in dung.values()}) > 1:
        raise KhongDoDuoc("lease_mo_ho", ke("Q3.8", "nhiều packet_id, khoá không so được", dung))
    khoa = {x: (d["revision"], d["generation"]) for x, d in dung.items()}
    S = [x for x in dung if khoa[x] == max(khoa.values())]
    gio = {x: d.get("leased_at_utc") for x, d in dung.items() if _ngay(d.get("leased_at_utc"))}
    gio_s = [gio[x] for x in S if x in gio]
    if gio_s and any(gio[x] > max(gio_s) for x in gio if x not in S):
        raise KhongDoDuoc("lease_mo_ho", ke("Q3.8", "khoá và giờ cấp nói ngược nhau", dung))
    if len({tuple((type(v), v) for v in (dung[x].get(k, _VANG) for k in DANH_TINH)) for x in S}) > 1:
        raise KhongDoDuoc("lease_mo_ho", ke("Q3.9", "đồng hạng mà khác danh tính", S))
    chon = S[0]
    if len(S) > 1:
        duong = sorted({p for _, _, t in dau for p, x in t.items() if x in S}, key=_byte) if nha_lease else []
        nha = [x for x in (doc_blob(root, nha_lease, p)[1] for p in duong) if x in S]
        han = {x: dung[x].get("lease_until") or dung[x].get("lease_expires_at_utc") for x in S}  # như `_d5_lease_until` của cổng
        if not nha and not all(_ngay(h) for h in han.values()):
            raise KhongDoDuoc("lease_hong", ke("Q3.9", "hạn của lease đồng hạng không đọc được", S))
        chon = nha[0] if nha else min(x for x in S if han[x] == max(han.values()))
    a = dung[chon]["lease_id"]
    def packet_khac(D):  # Q3.7 mục 2; D dựng từ chuỗi thoát có thể mang surrogate lẻ
        b = D.encode("utf-8", "surrogatepass")
        if any(d.get("lease_id") == D for d in cua_n.values()) or any(b in tep[x] for x in hong):
            return False
        ngoai = (doc_noi(tep[x]) for x, (t, _) in ai.items() if t == "khac" and b in tep[x])
        return any(type(d.get("packet_issue")) is int and d["packet_issue"] != so and d.get("lease_id") == D for d in ngoai)
    if not all(packet_khac(D) for D in dich.get(a, ())):
        raise KhongDoDuoc("lease_mo_ho", ke("Q3.7", "bia mộ trỏ lease không thấy ở packet khác", [x for x in uv if uv[x]["lease_id"] == a]))
    return ":".join(nguon(chon))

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
    tim = (lambda *_: ds["--lease"]) if "--lease" in ds else tim_lease  # Q3.1: có --lease thì không quét gì
    return xuat(quyet_dinh(os.path.abspath(ds.get("--root", ".")), int(ds["--issue"]), ds["--readback"], tim))

if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())

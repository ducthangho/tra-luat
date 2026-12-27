"""Chốt đồng bộ ghim công cụ (wp1923 r3) — ngoại tuyến, chỉ đọc kho.

Mục đích: phát hiện LỆCH GHIM VÔ Ý của PyYAML, jsonschema, ruff, actionlint giữa `khoa_cong_cu.json` và tập tệp
khai báo chuẩn: mọi workflow cùng 8 tệp trong `SAN_TEP`.
PHI MỤC TIÊU: đây KHÔNG phải bộ phân tích shell/PowerShell/Python và không chống che giấu cố ý (nối chuỗi, mã hóa,
biến trung gian…), theo tiền lệ `ops/bash_nen.py:1659-1666` và quyết định ở Issue #1894. Phép khớp chạy theo dòng."""
import collections, importlib.util, json, re, sys, tempfile, unittest
from pathlib import Path

import yaml

GOC = Path(__file__).resolve().parents[2]
KHOA, WF, KE = "ops/tool_manager/khoa_cong_cu.json", ".github/workflows/", "ops/cong_cu.yaml"
LINUX, WINDOWS, VM = "ops/environment/update-linux.sh", "ops/environment/update-windows.ps1", "ops/vm/cap-nhat-cong-cu.ps1"
CAI, CLOUD, CONG, LAUNCHER = "ops/cai_cong_cu.sh", "ops/codex_cloud_setup.sh", ".claude/dev/chay-cong-windows.ps1", ".claude/dev/launcher.py"
GOI = ("PyYAML", "jsonschema", "ruff")
MOC = "# END updater developer selftest"  # trước mốc này là fixture của --selftest, không phải lệnh cài thật
SAN_WF = {"wf_files_PyYAML": 11, "wf_files_jsonschema": 6, "wf_files_ruff": 2,
          "wf_lines_PyYAML": 18, "wf_lines_jsonschema": 13, "wf_lines_ruff": 3}
SAN_TEP = {  # tệp → số dòng `pip install` ghim đúng tối thiểu của từng gói
    KE: {"PyYAML": 1, "jsonschema": 1}, CAI: {"PyYAML": 1}, CLOUD: {"jsonschema": 1, "ruff": 1},
    CONG: {"PyYAML": 1, "jsonschema": 1, "ruff": 1}, LINUX: {"PyYAML": 2}, WINDOWS: {"PyYAML": 1},
    LAUNCHER: {"PyYAML": 1}, VM: {"PyYAML": 2}}
DONG = {  # danh sách ĐÓNG các biểu thức động được miễn kiểm giá trị tĩnh
    LINUX: ("jsonschema==$jsonschema_pin",),
    VM: ("PyYAML==$pin", "PyYAML==$($ghim.PyYAML)", "jsonschema==$($ghim.jsonschema)")}
MAU_PIP = re.compile(r"""\bpip3?['",\s]+install\b""")  # gồm cả mảng PowerShell '-m','pip','install'
MAU_GOI = re.compile(r"""(?i)(?<![\w.$-])(PyYAML|jsonschema|ruff)(?![\w-]|\.\w)(?:==([^\s'"`,;()\[\]{}|&<>]*))?""")
HONG = (yaml.YAMLError, ValueError, TypeError, OSError)  # đầu vào hỏng; lỗi khác là lỗi mã, phải ồn ào


def vet_nap():
    """(sys.path, {tên: module} ngoài stdlib): nạp lười của stdlib không phải rò rỉ."""
    return list(sys.path), {t: m for t, m in sys.modules.items() if t.partition(".")[0] not in sys.stdlib_module_names}
def nap(ten):
    """Nạp bản riêng theo VỊ TRÍ tệp, không đụng sys.path hay sys.modules."""
    spec = importlib.util.spec_from_file_location(f"_tl_dong_bo_ghim_{ten}", Path(__file__).with_name(f"{ten}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
VET_DAU = vet_nap()
DC, PHA_A = nap("doi_chieu"), nap("test_doi_chieu")
VET_SAU = vet_nap()
VET_CHAY = None
def setUpModule():
    """Mốc sau khi discover nạp xong mọi tệp test, TRƯỚC ca đầu tiên."""
    global VET_CHAY
    VET_CHAY = vet_nap()


def nap_yaml(duong):
    d = yaml.load(DC._doc_anh(duong), Loader=DC._BoNapChat)
    DC._kiem_mien_chuoi(d)
    return d
def doc_khoa(duong):
    """→ {tên: pin} của bốn công cụ ghim; ném ValueError khi sổ khóa không hợp lệ."""
    d = json.loads(DC._doc_anh(duong), object_pairs_hook=DC._cap_khong_trung, parse_constant=int)
    DC._kiem_mien_chuoi(d)
    muc = d.get("entries") if isinstance(d, dict) else None
    DC._doi(isinstance(muc, list) and all(isinstance(m, dict) for m in muc), "entries")
    ra = {}
    for ten in (*GOI, "actionlint"):
        m = [x for x in muc if x.get("key") == ten]
        DC._doi(len(m) == 1, f"{ten}: {len(m)} mục (cần 1)")
        ra[ten] = m[0].get("pin")
        DC._doi(DC._chuoi_sach(ra[ten]) and ra[ten] == m[0].get("approved_version"), f"{ten}: pin khác approved_version")
    return ra

def soat(van_ban, khoa, dong_cho_phep=()):
    """→ (lỗi, số dòng CÓ gói, số dòng ghim ĐÚNG gói), xét từng token gói trên từng dòng `pip install`."""
    loi, co, dat = [], collections.Counter(), collections.Counter()
    ma = "\n".join(d for d in van_ban.splitlines() if not d.lstrip().startswith("#"))
    for dong in re.sub(r"[\\`]\n", " ", ma).split("\n"):  # nối dòng tiếp nối của sh và PowerShell
        if not MAU_PIP.search(dong): continue
        thay = collections.defaultdict(list)
        for m in MAU_GOI.finditer(dong):
            ten = next(g for g in GOI if g.casefold() == m[1].casefold())
            dong_ok = any(re.match(re.escape(x) + r"""(?=['"\s]|$)""", dong[m.start():]) for x in dong_cho_phep)
            thay[ten].append(m[2] == khoa[ten] or dong_ok)
        for ten, ds in thay.items():
            co[ten] += 1
            dat[ten] += all(ds)
            if not all(ds): loi.append(f"{ten} trần hoặc lệch =={khoa[ten]}: {dong.strip()[:160]}")
    return loi, co, dat

def cac_run(d):
    """Mọi `run:` của một workflow; cấu trúc dị dạng thì ném."""
    DC._doi(isinstance(d, dict), "gốc không phải mapping")
    jobs = d.get("jobs")
    DC._doi(isinstance(jobs, dict) and jobs, "jobs rỗng hoặc sai kiểu")
    for ten, job in jobs.items():
        DC._doi(isinstance(job, dict), f"job {ten!r} sai kiểu")
        buoc = job.get("steps", [])
        DC._doi(isinstance(buoc, list) and all(isinstance(b, dict) for b in buoc), f"steps của {ten!r} sai kiểu")
        for b in buoc:
            DC._doi(isinstance(b.get("run", ""), str), f"run trong {ten!r} sai kiểu")
            yield b.get("run", "")

def soat_ban_ke(duong, khoa):
    """`cai.lenh` của hai gói pip và hai chỗ ghim của actionlint trong ops/cong_cu.yaml."""
    def di(d, *khoa_con):
        for k in khoa_con: d = d.get(k) if isinstance(d, dict) else None
        return d
    ke, loi, dat = di(nap_yaml(duong), "cong_cu"), [], collections.Counter()
    for ten in SAN_TEP[KE]:
        lenh = di(ke, ten, "cai", "lenh")
        DC._doi(isinstance(lenh, str), f"{ten}.cai.lenh sai kiểu")
        loi_lenh, _, dat_lenh = soat(lenh, khoa)
        loi += loi_lenh
        dat[ten] = dat_lenh[ten]
    for nhan in ("ban_ghim", "cai.moi_truong.AL_VER"):
        v = di(ke, "actionlint", *nhan.split("."))
        if type(v) is not str or v != khoa["actionlint"]: loi.append(f"actionlint.{nhan}: {v!r} khác {khoa['actionlint']}")
    return loi, dat

def kiem_dong_bo(goc):
    """→ (lỗi, bộ đếm dương). Mỗi lỗi mở đầu bằng `<đường dẫn tệp>: `; sổ khóa hỏng thì trả về ngay."""
    goc, loi, dem = Path(goc), [], dict.fromkeys(SAN_WF, 0)
    try: khoa = doc_khoa(goc / KHOA)
    except HONG as e: return [f"{KHOA}: {e}"], dem
    try: tep_wf = sorted(p for p in (goc / WF).iterdir() if p.suffix.lower() in (".yml", ".yaml"))
    except OSError as e: tep_wf = loi.append(f"{WF}: {e}") or []
    for p in tep_wf:
        tong = collections.Counter()
        try:
            for run in cac_run(nap_yaml(p)):
                loi_run, co, _ = soat(run, khoa)
                loi += [f"{WF}{p.name}: {x}" for x in loi_run]
                tong += co  # đếm sự CÓ MẶT: dòng ghim sai đã có lỗi riêng neo đúng tệp
        except HONG as e: loi.append(f"{WF}{p.name}: {e}")
        for ten, n in tong.items():
            dem[f"wf_files_{ten}"] += 1
            dem[f"wf_lines_{ten}"] += n
    loi += [f"{WF}: {k} = {dem[k]} < {san}" for k, san in SAN_WF.items() if dem[k] < san]
    for tep, san in SAN_TEP.items():
        try:
            if tep == KE: loi_tep, dat = soat_ban_ke(goc / tep, khoa)
            else:
                van_ban = DC._doc_anh(goc / tep)
                if tep == LINUX:
                    dong = van_ban.splitlines()
                    DC._doi(dong.count(MOC) == 1, f"{dong.count(MOC)} dòng mốc {MOC!r} (cần 1)")
                    van_ban = "\n".join(dong[dong.index(MOC) + 1:])
                loi_tep, _, dat = soat(van_ban, khoa, DONG.get(tep, ()))
        except HONG as e:  # tệp chưa đo được: đúng một lỗi gốc, và bộ đếm phải là 0 chứ không mượn số sàn
            loi.append(f"{tep}: {e}")
            dem.update({f"{tep}:{ten}": 0 for ten in san})
            continue
        dem.update({f"{tep}:{ten}": dat[ten] for ten in san})
        loi_tep += [f"{ten} ghim đúng {dat[ten]} dòng < {n}" for ten, n in san.items() if dat[ten] < n]
        loi += [f"{tep}: {x}" for x in loi_tep]
    return loi, dem


def tap_tep(goc):
    return [KHOA, *SAN_TEP, *(f"{WF}{p.name}" for p in sorted((goc / WF).iterdir()) if p.is_file())]

class A1(unittest.TestCase):
    def test_dong_bo_kho_that(self):
        loi, dem = kiem_dong_bo(GOC)
        self.assertEqual(loi, [])
        # số viết thẳng từ phép đo nền của đặc tả: hạ sàn trong SAN_WF hay SAN_TEP không làm ca này xanh theo
        for loai, san in (("files", (11, 6, 2)), ("lines", (18, 13, 3))):
            for ten, n in zip(GOI, san): self.assertGreaterEqual(dem[f"wf_{loai}_{ten}"], n, (loai, ten))
        duong = {k: v for k, v in dem.items() if not k.startswith("wf_")}
        self.assertEqual(len(duong), 12)
        for k, v in duong.items(): self.assertGreaterEqual(v, 2 if k in (f"{LINUX}:PyYAML", f"{VM}:PyYAML") else 1, k)

class A2(unittest.TestCase):
    def test_cach_ly(self):
        self.assertEqual(VET_SAU, VET_DAU)
        self.assertEqual(vet_nap(), VET_CHAY or VET_SAU)
        self.assertNotIn("doi_chieu", sys.modules)
        # `discover` TỰ nạp test_doi_chieu dưới tên trần; điều phải giữ là bản riêng ở đây không lọt vào sys.modules
        self.assertFalse([t for t, m in sys.modules.items() if m is DC or m is PHA_A or t.startswith("_tl_dong_bo_ghim_")])

class A3(unittest.TestCase):
    def test_khong_goi_ngoai(self):
        def anh(): return {t: (GOC / t).read_bytes() for t in tap_tep(GOC)}
        truoc = anh()
        with PHA_A.bo_chan() as dem: loi, _ = kiem_dong_bo(GOC)
        self.assertEqual((dem, loi), ({}, []))
        self.assertEqual(anh(), truoc)

def bang_dot_bien(khoa):
    """→ [(số, tệp, chuỗi gốc, chuỗi thay, mảnh phải có trong lỗi)]; bản gốc lấy từ sổ khóa để không phải sửa khi nâng ghim."""
    Y, J, R = (f"{t}=={khoa[t]}" for t in GOI)
    y, al, ci, pip = khoa["PyYAML"], khoa["actionlint"], f"{WF}ci.yml", "pip install --quiet "
    chot, sai_y = "--disable-pip-version-check ", "PyYAML==6.0.4"
    muc_y = f'"key": "PyYAML", "owner_source": "ci_workflow", "pin": "{y}", "approved_version": '
    return [
        (1, ci, pip + Y, pip + sai_y, "PyYAML"), (2, ci, pip + Y, pip + "PyYAML", "PyYAML"),
        (3, ci, pip + R, pip + "ruff==0.15.15", "ruff"), (4, ci, f"{pip}{Y} {J}", f"{pip}{Y} jsonschema==4.25.0", "jsonschema"),
        (6, KE, pip + Y, pip + sai_y, "PyYAML"), (7, KE, pip + J, pip + "jsonschema==4.25.0", "jsonschema"),
        (8, KE, f'ban_ghim: "{al}"', 'ban_ghim: "1.7.12"', "actionlint.ban_ghim"), (9, KE, f'AL_VER: "{al}"', 'AL_VER: "1.7.12"', "AL_VER"),
        (10, CAI, pip + Y, pip + sai_y, "PyYAML"), (11, CLOUD, f"{J} {R}", f"{J} ruff", "ruff"),
        (12, CLOUD, pip + J, pip + "jsonschema==4.25.0", "jsonschema"), (13, CONG, pip + Y, pip + sai_y, "PyYAML"),
        (14, CONG, f"{Y} {J}", f"{Y} jsonschema==4.25.0", "jsonschema"), (15, CONG, f"{J} {R}", f"{J} ruff==0.15.15", "ruff"),
        (16, LINUX, f"{chot}'{Y}'", f"{chot}'{sai_y}'", "PyYAML"), (17, LINUX, f"\n{MOC}\n", "\n", "0 dòng mốc"),
        (18, LINUX, f"\n{MOC}\n", f"\n{MOC}\n{MOC}\n", "2 dòng mốc"),
        (19, LINUX, f'{chot}"jsonschema==$jsonschema_pin"', f'{chot}"jsonschema==4.25.0"', "jsonschema"),
        (20, WINDOWS, f"'pip','install','{Y}'", f"'pip','install','{sai_y}'", "PyYAML"),
        (21, LAUNCHER, f"pip install {Y}", f"pip install {sai_y}", "PyYAML"),
        (22, VM, f'{chot}"PyYAML==$pin"', f"{chot}PyYAML", "PyYAML trần"),
        (23, VM, '"PyYAML==$($ghim.PyYAML)" "jsonschema==', 'PyYAML "jsonschema==', "PyYAML trần"),
        (24, VM, f'{chot}"PyYAML==$pin"', f'{chot}"PyYAML==6.0.1"', "PyYAML trần hoặc lệch"),
        (25, KHOA, muc_y, muc_y.replace(y, "6.0.4"), "pin khác"), (25, KHOA, f'{muc_y}"{y}"', f'{muc_y}"6.0.4"', "pin khác")]

class A4(unittest.TestCase):
    def test_dot_bien_tren_ban_sao(self):
        bang = bang_dot_bien(doc_khoa(GOC / KHOA))
        self.assertEqual({5, *(d[0] for d in bang)}, set(range(1, 26)))
        with tempfile.TemporaryDirectory() as tam:
            goc = Path(tam).resolve()
            for t in tap_tep(GOC):
                (goc / t).parent.mkdir(parents=True, exist_ok=True)
                (goc / t).write_bytes((GOC / t).read_bytes())
            nen = kiem_dong_bo(goc)
            self.assertEqual(nen, ([], kiem_dong_bo(GOC)[1]))
            for so, tep, cu, moi, manh in bang:
                goc_tep = (goc / tep).read_bytes()
                with self.subTest(so=so, tep=tep):
                    self.assertIn(cu.encode(), goc_tep, "mẫu đột biến không còn trong tệp")
                    (goc / tep).write_bytes(goc_tep.replace(cu.encode(), moi.encode(), 1))
                    loi, dem = kiem_dong_bo(goc)
                    self.assertTrue(any(manh in x for x in loi), loi)
                    self.assertEqual([x for x in loi if not x.startswith(f"{tep}: ")], [])
                    if tep == KHOA: self.assertEqual((len(loi), set(dem.values())), (1, {0}))  # trả về sớm
                    if so in (17, 18): self.assertEqual((len(loi), dem), (1, {**nen[1], f"{LINUX}:PyYAML": 0}))
                (goc / tep).write_bytes(goc_tep)
            for tep, san in SAN_TEP.items():  # tệp vắng: đúng một lỗi gốc, bộ đếm của riêng tệp ấy về 0
                goc_tep = (goc / tep).read_bytes()
                with self.subTest(xoa=tep):
                    (goc / tep).unlink()
                    loi, dem = kiem_dong_bo(goc)
                    self.assertEqual((len(loi), [x for x in loi if not x.startswith(f"{tep}: ")]), (1, []), loi)
                    self.assertEqual(dem, {**nen[1], **{f"{tep}:{ten}": 0 for ten in san}})
                (goc / tep).write_bytes(goc_tep)
            self.assertEqual(kiem_dong_bo(goc), nen)  # mỗi đột biến đã được hoàn nguyên, không chồng lên nhau
            # đột biến 5: xóa một workflow; kho có thêm workflow PyYAML thì xóa tiếp tới khi CẢ HAI bộ đếm dưới sàn
            (goc / WF / "ops-don-rac-lich.yml").unlink()
            loi, dem = kiem_dong_bo(goc)
            for p in sorted((goc / WF).iterdir()):
                if all(dem[k] < SAN_WF[k] for k in ("wf_files_PyYAML", "wf_lines_PyYAML")): break
                van_ban = p.read_text(encoding="utf-8")
                if "PyYAML" in van_ban and "jsonschema" not in van_ban and "ruff" not in van_ban:
                    p.unlink()
                    loi, dem = kiem_dong_bo(goc)
            self.assertEqual([x.split(" = ")[0] for x in loi], [f"{WF}: wf_files_PyYAML", f"{WF}: wf_lines_PyYAML"])

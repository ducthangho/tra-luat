"""Phep nghiem thu wp1851 r3.
Chay: python kiem_f.py <F0|F1|F2|F3|F5|GHIM> <goc cay H> [--dac-ta <tep dac ta>] [--do | --do=<0060|0055|0053>]
Khong --do: do that tren H; rc 0 khi moi dong DUNG, 1 khi co LECH, 2 (dong KHONG DO DUOC) khi khong do duoc.
Moi tien trinh con (git, python, node qua tep 3) bi kiem ma thoat: ma ngoai tap cho phep cua phep ay la KHONG DO DUOC.
--do: bien the do cua chinh phep ay (mot cho bi lam sai, ghi o DO_GI). In 'DO DUNG CHO', rc 1, chi khi tap dong LECH bang DUNG
tap ghi o DO_LECH; lech thua hay thieu thi in 'DO SAI CHO', rc 2. F5 doi --dac-ta, va bien the do cua no phai neu dong khai nao.
F3 do cay DA COMMIT (NEN..HEAD, cay lam viec sach). GHIM chi in bam, so dong va bam stdout de dien vao KY_VONG va dac ta."""
import ast, datetime, hashlib, importlib.util, json, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True  # F2 nap tep 4 cua H: khong de lai .pyc trong cay
for _s in (sys.stdout, sys.stderr): _s.reconfigure(encoding="utf-8", errors="backslashreplace")

NEN = "a1d97f0f331f205068ac2c3eb6a8a5702f3bcc43"
KHOA = "ops/gas_registry_test.py"
TEP4 = ".claude/dev/ci_dang_ky_test.py"
DONG_MOI = '    "ops/gas_registry_test.py": r"\\ACA: (48)/(48) dat\\nDOI CHUNG: 20/20 dung cho\\nKHUON: 9/9 bi tu choi\\nTONG: DAT\\n?\\Z",'
DONG_PT = '    "ops/gas_registry_test.py": ("ops/gas_harness.js", "ops/gas_harness_cases.json", "references/Code.2.21.2q.gs"),'
PT_TEP3 = ("ops/gas_harness.js", "ops/gas_harness_cases.json", "references/Code.2.21.2q.gs")
KY_VONG = {
    "sha": {"ops/gas_harness.js": "4689627318fe04ec858070a820e496990c77221ba44e29b49859d5c1f1d1b95b",
            "ops/gas_harness_cases.json": "75257b648e4ddbc120d52fd2d8eb87a62fe18669084af80e887a30bafc1edf81",
            "ops/gas_registry_test.py": "47b26c011d4261bc157d6b7f501ff480d4f68ea1251d55d16f43fab6cda3b505"},
    "hunk": ["@@ -88,0 +89 @@", "@@ -978,0 +980 @@"],
    "stdout": "CA: 48/48 dat\nDOI CHUNG: 20/20 dung cho\nKHUON: 9/9 bi tu choi\nTONG: DAT\n",
    "numstat": {TEP4: (2, 0), "ops/gas_harness.js": (210, 0), "ops/gas_harness_cases.json": (50, 0), "ops/gas_registry_test.py": (187, 0)},
    "tran": (6, 450),
}
# Dong khai trong dac ta: ADR -> (khoa, duong dan cua ADR). OID doc tu dac ta, khong ghim o day.
KHAI = {"0060": ("dieu_kien_merge", "docs/adr/0060-dieu-kien-merge-va-moc-ready.md"),
        "0055": ("tran_loi_goi_codex", "docs/adr/0055-tran-loi-goi-codex-len-muoi.md"),
        "0053": ("tran_kich_thuoc_sensitive", "docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md")}
DO_GI = {"F0": "doi mot byte ops/gas_harness.js va mot chu cua dong MOI", "F1": "bo muc cuoi seq cua ca S06 tren ban sao",
         "F2": "bo dong MOI khoi so dang ky da nap", "F3": "dem them 300 dong vao ops/gas_registry_test.py",
         "F5": "OID cua mot dong khai doi sang cha thu nhat cua no"}
TRAN = f"<= {KY_VONG['tran'][0]} tep, <= {KY_VONG['tran'][1]} dong them"
DO_LECH = {"F0": {"sha256 ops/gas_harness.js", "tep 4: hai dong them = dong MOI, dong PHU_THUOC ghim"},
           "F1": {"rc 0", "stdout = ghim", "stderr rong"},
           "F2": {"MOI co tep 3, mau = mau ghim", "tep 3 thuoc DANG_KY", "tim: moi test song thuoc DANG_KY",
                  "bang_chung_xanh(dau ra that, MOI[tep 3])", "loi_phu_thuoc(MOI, PHU_THUOC) rong",
                  "chon_bo: tep 3 chay khi diff cham tep 1, tep 2, tep 3, tep .gs"},
           "F3": {f"numstat {KHOA} = {KY_VONG['numstat'][KHOA]}", TRAN}}
lech = []


class KhongDo(Exception):
    pass


def gio(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def bam(b): return hashlib.sha256(b).hexdigest()
def kiem(ten, ok, thuc=""):
    print(("DUNG " if ok else "LECH ") + ten + ("" if ok else f" (thuc: {thuc})"))
    if not ok: lech.append(ten)


def chay(lenh, cho, **kw):
    r = subprocess.run(lenh, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600, **kw)
    if r.returncode not in cho:
        raise KhongDo(f"{' '.join(map(str, lenh))}: rc {r.returncode}, cho {cho}: {(r.stderr or r.stdout).strip()[-300:]}")
    return r


def git(h, *a, cho=(0,)): return chay(["git", "-C", str(h), *a], cho)
def chay_test(goc, cho): return chay([sys.executable, KHOA], cho, cwd=goc)  # rc 2 cua tep 3 la HA TANG: luon KHONG DO DUOC


def f0(h, do, _):
    for p, s in KY_VONG["sha"].items():
        if s.startswith("<DO:"): raise KhongDo(f"chua ghim {s}; chay GHIM roi dien KY_VONG")
        b = (h / p).read_bytes()
        if do and p == "ops/gas_harness.js": b = b[:-2] + b"x" + b[-1:]
        kiem(f"sha256 {p}", bam(b) == s, bam(b)[:12])
        kiem(f"khong CR {p}", b"\r" not in b)
    d = git(h, "diff", "-U0", NEN, "--", TEP4).stdout.splitlines()
    them = [x[1:] for x in d if x.startswith("+") and not x.startswith("+++")]
    bot = [x for x in d if x.startswith("-") and not x.startswith("---")]
    hunk = [x.split(" @@")[0] + " @@" for x in d if x.startswith("@@")]
    if do: them = [x.replace("dat", "dat ") for x in them]
    kiem("tep 4: dung hai dong them, khong dong bot", len(them) == 2 and not bot, f"{len(them)} them, {len(bot)} bot")
    kiem("tep 4: hai dong them = dong MOI, dong PHU_THUOC ghim", them == [DONG_MOI, DONG_PT], them[:2])
    kiem("tep 4: hunk = " + ", ".join(KY_VONG["hunk"]), hunk == KY_VONG["hunk"], hunk)


def f1(h, do, _):
    if not do:
        r = chay_test(h, (0, 1))
    else:
        with tempfile.TemporaryDirectory() as d:
            tam = pathlib.Path(d)
            for p in [*KY_VONG["sha"], "references/Code.2.21.2q.gs"]:
                (tam / p).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(h / p, tam / p)
            tep_ca = tam / "ops/gas_harness_cases.json"
            ds = json.loads(tep_ca.read_text(encoding="utf-8"))
            next(c for c in ds if c["id"] == "S06")["mong"]["seq"].pop()
            tep_ca.write_text(json.dumps(ds, ensure_ascii=False), encoding="utf-8", newline="\n")
            r = chay_test(tam, (0, 1))
    kiem("rc 0", r.returncode == 0, r.returncode)
    kiem("stdout = ghim", r.stdout == KY_VONG["stdout"], r.stdout.replace("\n", " | "))
    kiem("stderr rong", r.stderr == "", r.stderr[:120])
    print("sha256 stdout", bam(r.stdout.encode()))


def f2(h, do, _):
    spec = importlib.util.spec_from_file_location("ci_dk_h", h / TEP4)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    moi = dict(m.MOI); dang_ky = set(m.DANG_KY)
    if do: moi.pop(KHOA, None); dang_ky.discard(KHOA)
    mau = ast.literal_eval("{" + DONG_MOI + "}")[KHOA]
    kiem("MOI co tep 3, mau = mau ghim", moi.get(KHOA) == mau, repr(moi.get(KHOA))[:80])
    kiem("tep 3 thuoc DANG_KY", KHOA in dang_ky)
    song, _hv, la = m.tim(h)
    kiem("tim: tep 3 song, vi tri la rong", KHOA in song and not la, f"la={sorted(la)[:3]}")
    kiem("tim: moi test song thuoc DANG_KY", set(song) <= dang_ky, sorted(set(song) - dang_ky)[:3])
    out = chay_test(h, (0,)).stdout
    kiem("bang_chung_xanh(dau ra that, MOI[tep 3])", bool(moi.get(KHOA)) and m.bang_chung_xanh(out, moi.get(KHOA, "(?!)")))
    kiem("PHU_THUOC[tep 3] = bo ghim", tuple(m.PHU_THUOC.get(KHOA, ())) == PT_TEP3, m.PHU_THUOC.get(KHOA))
    lpt = m.loi_phu_thuoc(moi=moi, root=h)
    kiem("loi_phu_thuoc(MOI, PHU_THUOC) rong", lpt == [], lpt[:3])
    chon = [m.chon_bo([p], ds=moi).get(KHOA, (False, "khong co trong MOI")) for p in (*KY_VONG["sha"], "references/Code.2.21.2q.gs")]
    kiem("chon_bo: tep 3 chay khi diff cham tep 1, tep 2, tep 3, tep .gs", all(c[0] for c in chon), chon)


def f3(h, do, _):
    if git(h, "merge-base", "--is-ancestor", NEN, "HEAD", cho=(0, 1)).returncode or git(h, "rev-parse", "HEAD").stdout.strip() == NEN:
        raise KhongDo(f"HEAD khong phai commit con chau cua nen {NEN[:8]}: F3 chi do cay da commit")
    ban = git(h, "status", "--porcelain", "--untracked-files=all").stdout
    kiem("cay lam viec sach", ban == "", ban.splitlines()[:4])
    ns = {}
    for x in git(h, "diff", "--numstat", "--no-renames", f"{NEN}..HEAD").stdout.splitlines():
        a, b, p = x.split("\t"); ns[p] = (int(a) + (300 if do and p == KHOA else 0), int(b))
    for p, v in KY_VONG["numstat"].items():
        kiem(f"numstat {p} = {v}", ns.get(p) == v, ns.get(p))
    kiem("khong tep nao khac", set(ns) == set(KY_VONG["numstat"]), sorted(set(ns) ^ set(KY_VONG["numstat"])))
    them = sum(a for a, _ in ns.values())
    print(f"tong: {len(ns)} tep, {them} dong them")
    kiem(TRAN, len(ns) <= KY_VONG["tran"][0] and them <= KY_VONG["tran"][1], f"{len(ns)} tep, {them} dong")


def f5(h, do, dac_ta):
    if git(h, "rev-parse", "--is-shallow-repository").stdout.strip() != "false":
        raise KhongDo("clone shallow: khong do duoc lich su cua OID")
    b = pathlib.Path(dac_ta).read_bytes()
    print(f"dac ta sha256 {bam(b)}; origin/master {git(h, 'rev-parse', 'origin/master').stdout.strip()}")
    dong = b.decode("utf-8").split("\n")
    dau_tien = set(git(h, "rev-list", "--first-parent", "origin/master").stdout.split())
    for so, (khoa, p) in KHAI.items():
        co = [x for x in dong if x.startswith(khoa + ":")]
        m = re.fullmatch(rf"{khoa}: ADR-{so}@([0-9a-f]{{40}})", co[0]) if len(co) == 1 else None
        kiem(f"{so}: dung mot dong {khoa} hop mau", bool(m), co)
        if not m: continue
        L = m[1]
        if do == so: L = git(h, "rev-parse", "--verify", L + "^1").stdout.strip()
        for c in (L, L + "^1"): git(h, "rev-parse", "--verify", c + "^{commit}")  # commit phai co that: rc khac 0 duoi day chi con nghia "tep vang"
        kiem(f"{so}: cat-file -e L:path rc 0", git(h, "cat-file", "-e", f"{L}:{p}", cho=(0, 1, 128)).returncode == 0)
        kiem(f"{so}: cat-file -e L^1:path rc khac 0", git(h, "cat-file", "-e", f"{L}^1:{p}", cho=(0, 1, 128)).returncode != 0)
        kiem(f"{so}: L tren first-parent origin/master", L in dau_tien, L)


def ghim(h, _do, _):
    for p in KY_VONG["sha"]:
        b = (h / p).read_bytes()
        print(p, bam(b), b.count(b"\n"), "dong", "CO CR" if b"\r" in b else "LF")
    print("sha256 stdout ky vong", bam(KY_VONG["stdout"].encode()))


PHEP = {"F0": f0, "F1": f1, "F2": f2, "F3": f3, "F5": f5, "GHIM": ghim}


def main(a):
    a, dac_ta, do = list(a), None, ""
    if "--dac-ta" in a[:-1]:
        i = a.index("--dac-ta"); dac_ta = a[i + 1]; del a[i:i + 2]
    for x in [x for x in a if x.startswith("--do")]:
        do = x[5:] if x.startswith("--do=") else "co"; a.remove(x)
    if len(a) != 2 or a[0] not in PHEP or (a[0] == "F5") != (dac_ta is not None) or (a[0] == "GHIM" and do) \
            or (do and (do not in KHAI if a[0] == "F5" else do != "co")):
        print(__doc__); return 2
    ten, h = a[0], pathlib.Path(a[1]).resolve()
    print(f"{ten}{f' --do={do} ({DO_GI[ten]})' if do else ''} bat dau {gio()} tren {h}")
    try:
        PHEP[ten](h, do, dac_ta)
    except Exception as e:
        print(f"KHONG DO DUOC: {type(e).__name__}: {e}"); return 2
    print(f"ket thuc {gio()}")
    if do:
        mong = DO_LECH.get(ten) or {f"{do}: cat-file -e L:path rc 0"}
        if set(lech) != mong:
            print(f"DO SAI CHO: lech {sorted(lech)}, phai la {sorted(mong)}"); return 2
        print("DO DUNG CHO")
    return 1 if lech else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

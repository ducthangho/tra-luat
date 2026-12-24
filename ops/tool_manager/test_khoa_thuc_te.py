"""Nghiệm thu A1–A4 của khoa_cong_cu.json và theo_doi_nguon.json với 11 nguồn ghim pin THẬT của kho (wp1882 r3).

Chỉ đọc kho, không mạng, không đồng hồ tường; đột biến chạy trên bản sao trong thư mục tạm. Bộ chặn mạng/tiến trình
và tín hiệu `ChotDo` lấy từ test_doi_chieu.py cùng thư mục, nạp cách ly."""
import concurrent.futures, contextlib, importlib.util, json, os, re, shlex, subprocess, sys, unittest
from datetime import datetime, timedelta
from pathlib import Path

import yaml

KHO = Path(__file__).resolve().parents[2]  # bản sao của A4 tự neo vào chính nó, không đọc ngược về kho thật
TM = "ops/tool_manager/"
KHOA, THEO_DOI, KE, REQ, WF = TM + "khoa_cong_cu.json", TM + "theo_doi_nguon.json", "ops/cong_cu.yaml", "requirements.txt", ".github/workflows"
AL, CC, SS, CX, UL, UW, DG, CW = SCRIPT = (
    "ops/cai_actionlint.sh", "ops/cai_cong_cu.sh", ".claude/hooks/session-start.sh", "ops/codex_cloud_setup.sh",
    "ops/environment/update-linux.sh", "ops/environment/update-windows.ps1", "ops/dung_goi_review.sh", ".claude/dev/chay-cong-windows.ps1")
SAO = (*SCRIPT, "ops/cong_cu.py", KE, REQ, KHOA, THEO_DOI, *(f"{TM}{t}.py" for t in (
    "doi_chieu", "danh_muc_khoa", "test_doi_chieu", "test_khoa_thuc_te")))

def nap(ten):
    """Nạp bản riêng theo VỊ TRÍ tệp, không đụng sys.path hay sys.modules."""
    spec = importlib.util.spec_from_file_location(f"_tl_b2a_{ten}", KHO / TM / f"{ten}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
def nen():
    """sys.path và mọi mô-đun NGOÀI stdlib (stdlib nạp lần đầu là hợp lệ)."""
    return list(sys.path), {t: m for t, m in sys.modules.items() if t.partition(".")[0] not in sys.stdlib_module_names}
TRUOC = nen()
PHA_A, DC, DM = map(nap, ("test_doi_chieu", "doi_chieu", "danh_muc_khoa"))
SAU = nen()
ChotDo, bo_chan = PHA_A.ChotDo, PHA_A.bo_chan

def doi(dieu_kien, ly_do):
    if not dieu_kien: raise ChotDo(ly_do)
def phan_tich(ham, tep, loi=ValueError):  # tệp hỏng cú pháp là ca ĐỎ, không phải ERROR
    try: return ham((KHO / tep).read_bytes())
    except loi as e: raise ChotDo(f"{tep}: {e}") from None
def doc(tep): return phan_tich(lambda b: b.decode("utf-8"), tep)
def doc_yaml(tep): return phan_tich(yaml.safe_load, tep, yaml.YAMLError)
def lay(x, *duong):
    """Tra khóa lồng nhau; thiếu khóa hay sai kiểu ở tầng nào cũng đỏ bằng `ChotDo`."""
    for t in duong:
        doi(isinstance(x, dict) and t in x, f"thiếu khóa {t!r} của {duong}")
        x = x[t]
    return x
def ten_goi(s): return DC._chuan(re.sub(r"[-_.]+", "-", s))  # PEP 503 rồi NFC/casefold
def doc_json(tep):
    """Đọc khoan dung (bỏ BOM): vệ sinh byte là việc của RIÊNG ca `ve_sinh`."""
    return phan_tich(lambda b: json.loads(b.decode("utf-8").removeprefix("\ufeff")), tep)
def cac_muc(tep, ds, *truong):
    """Danh sách mục của tệp JSON; `key` là chuỗi, mỗi trường nêu tên phải có mặt và là chuỗi hoặc null."""
    ra = lay(doc_json(tep), ds)
    doi(isinstance(ra, list), f"{tep}: {ds} không phải danh sách")
    for m in ra:
        doi(isinstance(m, dict) and isinstance(m.get("key"), str) and all(isinstance(m.get(t, 0), (str, type(None))) for t in truong), f"{tep}: mục hỏng {m}")
    return ra
def khoa(): return {ten_goi(m["key"]): m for m in cac_muc(KHOA, "entries", "owner_source", "pin", "approved_version")}
def ghim(ten): return khoa().get(ten, {}).get("pin")

CO_AN_TOAN = {"-q", "--quiet", "--disable-pip-version-check"}
PIP = r"(?:(?<![a-z])|m)pip[\d.]*(?![a-z])"  # nhận rộng (`$MY_PIP`, `pip.__main__`, `-mpip`…): thà đỏ còn hơn bỏ lọt
PS = re.compile(r"""(?P<giu>@(['"])[ \t]*\r?\n[\s\S]*?\n\2@|'[^']*'|"(?:`[\s\S]|[^`"])*"|`(?!\r?\n).|(?<=[^\s;|&({,])#[^\n]*)|<#[\s\S]*?#>|#[^\n]*|`\r?\n|@?\(|[);\n]""")
def bo_khoi(van_ban):
    """PowerShell: bỏ chú thích, nối dòng nháy ngược, trải mảng `@(...)` thành một dòng; giữ chuỗi nháy và `#` dính sau từ (thà đỏ)."""
    ngoac = []
    def thay(m):
        t, trong = m[0], "@(" in ngoac
        if m["giu"]: return t
        if t in ("(", "@("): ngoac.append(t)
        elif t == ")" and ngoac: ngoac.pop()
        return t if t in "();\n" and not trong else " "
    ra = PS.sub(thay, van_ban)
    doi("@(" not in ngoac, "mảng `@(` chưa đóng")
    return ra
def dong_logic(van_ban):
    """Nối dòng sh theo `\\`; dòng có chú thích thì KHÔNG nối: shell cũng vậy."""
    ra = []
    for d in van_ban.splitlines():
        cuoi = ra[-1] if ra else ""
        if (len(cuoi) - len(cuoi.rstrip("\\"))) % 2 and not re.search(r"(?:^|[\s;&|()])#", cuoi): ra[-1] = cuoi[:-1] + d
        else: ra.append(d)
    return ra
def lenh_pip(van_ban, ps=False):
    """→ [đối số đứng sau `install`] của từng lệnh `pip install`; dòng ứng viên không tách nổi thì đỏ."""
    doi(isinstance(van_ban, str), f"lệnh không phải chuỗi: {van_ban!r}")
    ra, dau = [], ";&|()"
    for d in bo_khoi(van_ban).splitlines() if ps else dong_logic(van_ban):
        if not re.search(PIP, d, re.I): continue
        # shlex coi `#` GIỮA từ là chú thích, shell thì không: `echo a#b; pip install x` sẽ bị giấu
        d = re.sub(r"(?<=[^\s;&|()])#", "_", d)
        # `run:` của workflow có thể là pwsh: đừng để shlex kiểu sh nuốt `\` ngay trước pip
        lx = shlex.shlex(d if ps else re.sub(r"\\(?=pip)", "/", d, flags=re.I), posix=True, punctuation_chars=dau)
        lx.whitespace_split, lx.whitespace = True, lx.whitespace + "," * ps
        if ps: lx.escape = ""  # `\` là dấu phân cách đường dẫn, không phải ký tự thoát
        try: tu = list(lx)
        except ValueError as e: raise ChotDo(f"không tách được dòng pip: {d!r} ({e})") from None
        doi(ps or all("`" not in t for t in tu), f"dấu nháy ngược trên dòng pip: {d!r}")  # sh: thế lệnh; pwsh trong workflow: nối dòng
        doan = [[]]
        for t in tu:
            doi(not re.search(PIP + r".*\binstall\b", t, re.I), f"pip install lồng trong chuỗi: {d!r}")
            if t and set(t) <= set(dau + "{}" * ps): doan.append([])
            else: doan[-1].append(t)
        for x in doan:
            i = next((i for i, t in enumerate(x) if re.search(PIP, t, re.I)), len(x))
            j = next((j for j in range(i + 1, len(x)) if re.search(r"\binstall\b", x[j])), None)
            if j is None:  # `install` có thể nằm ở dòng sau hoặc trong biến, mảng (`pip @a`)
                doi(not (x[i:] and re.fullmatch(r"(?:-\w*m|.*[/\\])?pip[\d.]*(?:\.exe)?", x[i], re.I) and all(t in CO_AN_TOAN or t[:1] in "@$" for t in x[i + 1:])), f"lệnh pip dở dang: {d!r}")
                continue
            doi(x[j] == "install" and set(x[i + 1:j]) <= CO_AN_TOAN, f"cờ lạ trước install: {d!r}")
            doi(not set(x[j + 1:]) <= CO_AN_TOAN and not (ps and d.rstrip().endswith(",")), f"install thiếu gói hoặc còn dòng sau: {d!r}")
            ra.append(x[j + 1:])
    return ra
def goi_ghim(doi_so):
    """Đối số của một lệnh pip install → [(gói, phiên bản)]; chỉ nhận cờ an toàn và `<pkg>==<ver>`."""
    cap = [re.fullmatch(r"([A-Za-z0-9](?:[\w.-]*[A-Za-z0-9])?)==([0-9][0-9A-Za-z.+!-]*)", t, re.A) for t in doi_so if t not in CO_AN_TOAN]
    doi(cap and all(cap), f"pip install không ghim cứng hoặc có cờ lạ: {doi_so}")
    return [(ten_goi(m[1]), m[2]) for m in cap]
def khop(cac_lenh, can):
    """Mọi gói của các lệnh phải có trong khóa và khớp đúng bản; `can` là tập gói BẮT BUỘC phải thấy."""
    k, cap = khoa(), [c for x in cac_lenh for c in goi_ghim(x)]
    for g, v in cap:
        doi(g in k, f"gói ngoài danh mục khóa: {g}")
        doi(v == k[g]["pin"] == k[g]["approved_version"], f"{g}=={v} lệch khóa {k[g]['pin']}")
    doi({g for g, _ in cap} >= set(can), f"thiếu gói bắt buộc: {sorted(can)}")
def khop_pyyaml(van_ban, it_nhat, ps=False):
    """Script cài cả gói ngoài khóa (`uv`): chỉ xét lệnh nhắc tới PyYAML, nhưng các lệnh ấy phải ghim cứng."""
    doi(set(re.findall(r"pyyaml\s*==\s*([\w.]+)", dong_chay(van_ban, ps), re.I)) <= {ghim("pyyaml")}, "PyYAML lệch khóa")  # kể cả dòng tách khỏi `pip`
    lenh = [x for x in lenh_pip(van_ban, ps) if any("pyyaml" in t.casefold() for t in x)]
    doi(len(lenh) >= it_nhat, f"chỉ thấy {len(lenh)} lệnh cài PyYAML, cần {it_nhat}")
    khop(lenh, {"pyyaml"})
def dong_chay(van_ban, ps=False):
    return bo_khoi(van_ban) if ps else "\n".join(d for d in van_ban.splitlines() if not d.lstrip().startswith("#"))
def gan(van_ban, bien, *cho_phep, can=1, ps=False):
    """Mọi phép gán của biến trên dòng thực thi phải thuộc `cho_phep`; giá trị ĐẦU phải có mặt ít nhất `can` lần.
    PowerShell lấy trọn biểu thức tới hết câu lệnh: `'1.7.7' + '0'` không được đọc thành `1.7.7`. Chỉ bỏ cặp nháy bao trọn."""
    gia_tri = r"""((?:"[^"]*"|'[^']*'|""" + (r"""[^;\n)}])*?)(?=(?:,(?=\s*[\[$]))?\s*(?:$|[;)}]))""" if ps else r"""[^\s;)"'])*)""")
    gt = [re.sub(r"""^(?:"([^"'`]*)"|'([^"'$]*)')$""", r"\1\2", v) for v in re.findall(bien + gia_tri, dong_chay(van_ban, ps), re.I | re.M)]
    doi(set(gt) <= set(cho_phep) and gt.count(cho_phep[0]) >= can, f"{bien}: {gt} khác {cho_phep}")
AL_SH = r"(?<![\w$-])AL_VER(?::?=|(?=\+=))"  # `==` trong sh vẫn là gán; `+=` nằm lại trong giá trị nên không thuộc `cho_phep`
GAN_PS = r"\s*(?:(?:\?\?)?=(?!=)\s*|(?=[-+*/%]=))"
AL_BIEN = r"\$\{?(?:\w+:)?AlVer\}?" + GAN_PS
AL_PS = (r"(?:\$\{?env:AL_VER\}?" + GAN_PS +  # rồi `Set-Item Env:AL_VER …` và `SetEnvironmentVariable('AL_VER', …)`
         r"""|(?<![${])\benv:\\?AL_VER\b\s*|SetEnvironmentVariable\(\s*["']AL_VER["']\s*,\s*)""")
def gan_run(run, ban):  # gán thẳng trong `run` sẽ che mất `env`; bước có thể là sh hoặc pwsh nên xét cả hai
    gan(run, AL_SH, ban, can=0)
    gan(run, AL_PS, ban, can=0, ps=True)
def gan_cw(van_ban, ban):
    gan(van_ban, AL_BIEN, ban, ps=True)
    gan(van_ban, AL_PS, "$AlVer", ps=True)

def nut(x):
    """Mọi cặp (khóa, giá trị) ở mọi tầng của tài liệu YAML."""
    for k, v in x.items() if isinstance(x, dict) else enumerate(x) if isinstance(x, list) else ():
        yield k, v
        yield from nut(v)
def workflow():
    """→ (các chuỗi `run`, các giá trị AL_VER khai trong YAML) của mọi workflow."""
    cap = [c for p in sorted((KHO / WF).iterdir()) if p.suffix in (".yml", ".yaml") for c in nut(doc_yaml(p))]
    return [v for k, v in cap if k == "run" and isinstance(v, str)], [str(v) for k, v in cap if k == "AL_VER"]
def pip_ci(): return [x for r in workflow()[0] for ps in (False, True)[:1 + ("@(" in r)] for x in lenh_pip(r, ps)]  # có `@(`: xét cả kiểu pwsh
def ban_ke():
    kc = lay(doc_yaml(KE), "cong_cu")
    doi(isinstance(kc, dict) and all(isinstance(t, str) and isinstance(d, dict) for t, d in kc.items()), f"{KE}: cong_cu sai kiểu")
    return kc
def yeu_cau():
    """requirements.txt → [(gói, ràng buộc)]; dòng nào không đúng dạng gói (`-r`, URL…) thì đỏ."""
    ra = []
    for d in doc(REQ).splitlines():
        if not (d := re.sub(r"(?:^|\s)#.*", "", d).strip()): continue
        m = re.fullmatch(r"([A-Za-z0-9](?:[\w.-]*[A-Za-z0-9])?)\s*((?:(?:===?|[<>!~]=|[<>])\s*[\w.*+!-]+\s*,?\s*)*)", d, re.A)
        doi(m, f"dòng requirements lạ: {d!r}")
        ra.append((ten_goi(m[1]), re.sub(r"\s", "", m[2])))
    return ra

OK, UP, UE = "ok", "update_available", "unpinned_explained"
MONG = {"actionlint": (UP, "1.7.7"), "bash": (UE, None), "cffi": (UE, None), "git": (UE, None), "jsonschema": (OK, "4.26.0"),
        "pypdf": (UE, None), "python": (UE, None), "PyYAML": (UP, "6.0.3"), "rg": (UE, None), "ruff": (UP, "0.15.15"), "shellcheck": (UE, None)}
def doi_so(giay=0):
    """Đối số trên ba tệp THẬT, `now_utc` = mốc chụp + `giay`."""
    try: moc = datetime.strptime(str(lay(doc_json(THEO_DOI), "checked_at_utc")), "%Y-%m-%dT%H:%M:%SZ") + timedelta(seconds=giay)
    except ValueError as e: raise ChotDo(f"{THEO_DOI}: {e}") from None
    return ["--catalog", str(KHO / KE), "--lock", str(KHO / KHOA), "--watch", str(KHO / THEO_DOI), "--now-utc", moc.strftime("%Y-%m-%dT%H:%M:%SZ")]

class Goc(PHA_A.Goc):  # thừa kế `chay`: gọi main trong tiến trình, LUÔN dưới bộ chặn, trả (mã, stdout, stderr)
    def chay_that(self, giay=0):
        kq = self.chay(*doi_so(giay), mod=DM)
        self.assertEqual(self.dem, {})
        return kq

class A1(Goc):
    def test_trang_thai(self):
        moi = {m["key"]: m["latest_released"] for m in cac_muc(THEO_DOI, "sources", "latest_released")}
        for giay in (0, 604800, 604801):
            cu = giay > 604800
            ma, ra, err = self.chay_that(giay)
            ra = json.loads(ra)
            hang = [(h["key"], h["status"], h["approved_version"], h["latest_released"], h["watch_stale"]) for h in ra.get("rows", [])]
            self.assertEqual((ma, err, ra.get("watch_file_stale"), hang), (
                3 if cu else 0, "", cu, [(t, "stale" if cu else s, duyet, moi.get(t), cu) for t, (s, duyet) in MONG.items()]), giay)
        self.assertEqual([t for t, (_, duyet) in MONG.items() if duyet and moi.get(t) != duyet], ["actionlint", "PyYAML", "ruff"])
    def test_cli_that(self):
        for giay in (0, 604800, 604801):
            kq = subprocess.run([sys.executable, "-B", str(KHO / TM / "danh_muc_khoa.py"), *doi_so(giay)], capture_output=True, timeout=60)
            self.assertEqual((kq.returncode, kq.stdout, kq.stderr.decode("utf-8", "replace")), self.chay_that(giay), giay)

class A2(Goc):
    def test_ve_sinh(self):
        for tep, ds, khung in ((KHOA, "entries", 5), (THEO_DOI, "sources", 6)):
            tho = (KHO / tep).read_bytes()
            self.assertFalse(tho.startswith(b"\xef\xbb\xbf") or b"\r" in tho, f"{tep}: BOM hoặc CR")
            self.assertTrue(tho.endswith(b"}\n"), f"{tep}: không kết thúc bằng đúng một LF")
            try:
                d = json.loads(tho.decode("utf-8", "strict"), object_pairs_hook=DC._cap_khong_trung, parse_constant=int)
                DC._kiem_mien_chuoi(d)
            except ValueError as e: raise ChotDo(f"{tep}: {e}") from None
            ten = [DC._chuan(m["key"]) for m in cac_muc(tep, ds)]
            self.assertEqual(ten, sorted(set(ten)), tep)
            self.assertEqual(tho.count(b"\n"), len(ten) + khung, f"{tep}: phải là một object mỗi dòng")
    def test_tap_khoa(self):
        k, req, ci = khoa(), {g for g, _ in yeu_cau()}, {g for x in pip_ci() for g, _ in goi_ghim(x)}
        self.assertEqual(set(k), {ten_goi(m["key"]) for m in cac_muc(THEO_DOI, "sources")})
        self.assertEqual(set(k), {ten_goi(t) for t in ban_ke()} | req | ci)
        for chu, tap in ((REQ, req), ("ci_workflow", ci)):
            self.assertLessEqual({g for g, m in k.items() if m["owner_source"] == chu}, tap, chu)
    def test_tach_pip(self):
        for s, ps, dung in (("python -m pip install -q PyYAML==6.0.3 'ruff==1' # x", False, [[("pyyaml", "6.0.3"), ("ruff", "1")]]),
                            ('"${PY[@]}" -m pip install \\\n  --quiet a_B.c==1 && pip3 install d==2;', False, [[("a-b-c", "1")], [("d", "2")]]),
                            ("Run 'python' @('-m','pip','install','x==1') }\n& $Py @Dau -m pip install `\n y==2", True, [[("x", "1")], [("y", "2")]]),
                            ("apt-get install python3-pip\n# pip install x\npip --version; echo 'import pip'", False, []), ("& pip @(\n 'install','x==1'\n) y==2", True, [[("x", "1"), ("y", "2")]])):
            self.assertEqual([goi_ghim(x) for x in lenh_pip(s, ps)], dung, s)
        for s in ("", "x", "'x>=1'", "x~=1", "x!=1", "x===1", "x==", "==1", "x==1.*", "x==$V", "'x==1", "x==1 y", "x==1#y", "x==1 -r r.txt", "x==1 -rr.txt",
                  "x==1 -c c.txt", "x==1 -U", "x==1 --index-url=u", "git+https://h/x", "x[y]==1", "\\\n x"):
            for dau in ("pip install ", "python3 -m pip install --quiet ", "echo a#b; /usr/bin/pip3 install ", "# c \\\npip install ",
                        "echo a\\\\\npip install ", "$PIP -q install ", "python -mpip install ",
                        "python -m pip.__main__ install ", "${PIP:-pip} install ", "pip-3.12 install ", "$MY_PIP install ", "& C:\\py\\pip.exe install "):
                with self.assertRaises(ChotDo, msg=dau + s): [goi_ghim(x) for x in lenh_pip(dau + s)]
        for s in ("bash -c 'pip install x==1'", "pip --proxy p install x==1", "A=(-m pip\n install x==1)", 'O="`pip install x==1`"', None,
                  "OUT=`pip install x`", "pip install x==1 `echo y==1`", "pip install x==1 `\n  y==1", "& pip @(\n 'install','y==1'\n)"): self.assertRaises(ChotDo, lenh_pip, s)
        for dau in (r"C:\Python312\Scripts\pip.exe", r".\venv\Scripts\pip.exe", r"$toolVenv\Scripts\pip.exe", r"C:\venv\Scripts\pip3.exe", r"'C:\a b\pip.exe'"):
            self.assertEqual(lenh_pip(f"& {dau} install x==1 y # z", ps=True), [["x==1", "y"]], dau)
        for s in ("'-m','pip','install',\n 'x==1'", "'-m','pip','install'\n 'x==1'", "'-m','pip','install','-q',\n 'x==1'", "'-m','pip',\n 'install','x==1'",
                  "'-m','pip','install','uv',\n 'x==1'", "'-m'\n 'pip'\n 'install'\n 'x==1'", "'-m','pip','install','y==1', # c)\n 'x==1'", "'-m','pip','install','y==1'; ('x==1')"):
            self.assertEqual(lenh_pip(f"Run 'python' @(\n {s}\n) }}", True)[0][-1], "x==1", s)
        for s in ("Start-Process pip -ArgumentList 'install x==1'", "& pip @(\n 'install','x==1'", "& pip @a", "& pip install x==1, # c\n y"): self.assertRaises(ChotDo, lenh_pip, s, True)
        v = ghim("pyyaml")
        khop_pyyaml(f"pip install PyYAML=={v}\npip install uv", 1)
        self.assertRaises(ChotDo, khop_pyyaml, f"& pip install PyYAML=={v}\nRun py @('-m','pip','install','uv'\n 'PyYAML')", 1, True)
    def test_bat_gan(self):
        nen_cw = "[string]$AlVer = '1.7.7',\n$env:AL_VER = $AlVer; x\nif ($AlVer -eq '1') { $env:AL_VER }\n"
        for s in ("", "<# $AlVer = '1.7.12'\n$env:AL_VER = '1.7.12' #>", "# <#\n${AlVer} = '1.7.7' # x\n${env:AL_VER} = $AlVer"): gan_cw(nen_cw + s, "1.7.7")
        for s in ("$AlVer = '1.7.12'", "${AlVer} = '1.7.12'", "$script:AlVer='1.7.12'", "$AlVer += '0'", "$alver = '1.7.7' + '0'", "# <#\n$AlVer = '1'\n#>", "x 'ok' # <#\n$AlVer = '1.7.12'\n#>", "x a#b; $AlVer = '1'",
                  "$AlVer += '1.7.7'", "$AlVer *= 2", "$AlVer `\n = '1'", "$AlVer = '1.7.7;1'", "$AlVer = '1.7.7#2'", '$AlVer = "1.7.7;1"', '$AlVer = "1.7.7#2"', "$AlVer = '1.7.7',\n '2'"): self.assertRaises(ChotDo, gan_cw, nen_cw + s, "1.7.7")
        for s in ("$env:AL_VER = '1.7.12'", "${env:AL_VER} = '1.7.12'", "$env:AL_VER += '1.7.7'", "$env:AL_VER += $AlVer", "${Env:al_ver}+='0'", "$env:AL_VER = '$AlVer'", "$env:AL_VER = $AlVer + '0'", "$env:AL_VER =\n '1'",
                  "Set-Item Env:AL_VER '1.7.12'", "Set-Item -Path Env:\\AL_VER -Value 1.7.12", "[Environment]::SetEnvironmentVariable('AL_VER', '1.7.12')"):
            for ham, dau in ((gan_cw, nen_cw), (gan_run, "x\n")): self.assertRaises(ChotDo, ham, dau + s, "1.7.7")
        for s in ('AL_VER+="0"', 'AL_VER+="1.7.7"', "AL_VER=1.7.7,1", "AL_VER=1.7.12 bash x", 'export AL_VER="1.7.7"0', "AL_VER==1.7.7", ': "${AL_VER:=1.7.12}"'):
            for ham, *a in ((gan_run, s), (gan, 'AL_VER="1.7.7"\n' + s, AL_SH)): self.assertRaises(ChotDo, ham, *a, "1.7.7")
        gan_run('[ "$AL_VER" == 1 ] || echo "$env:AL_VER ${AL_VER}"\n# AL_VER=1\n<# $env:AL_VER = 1 #>\n[ AL_VER == 1 ]; [[ $AL_VER == 1.7.7 ]]', "1.7.7")
    def test_workflow(self):
        chay, al = workflow()
        khop(pip_ci(), {"pyyaml", "jsonschema", "ruff"})
        self.assertEqual(set(al), {ghim("actionlint")})  # cũng bắt ca không thấy AL_VER nào
        self.assertEqual(al[0], "1.7.7")
        for r in chay: gan_run(r, al[0])
    def test_ban_ke(self):
        k, kc = khoa(), ban_ke()
        for t, d in kc.items():
            m = k.get(ten_goi(t), {})
            if (g := d.get("ban_ghim")) is not None:
                self.assertEqual((m.get("owner_source"), m.get("pin"), m.get("approved_version")), (KE, g, g), t)
        self.assertEqual((lay(kc, "actionlint", "ban_ghim"), lay(kc, "actionlint", "cai", "moi_truong", "AL_VER")), ("1.7.7", "1.7.7"))
        khop([x for d in kc.values() for t, v in nut(d.get("cai")) if t == "lenh" for x in lenh_pip(v)], {"pyyaml", "jsonschema"})
    def test_requirements(self):
        k = khoa()
        for g, rang_buoc in yeu_cau():
            doi(g in k, f"gói ngoài danh mục khóa: {g}")
            chu, pin = k[g]["owner_source"], k[g]["pin"]
            if chu == REQ and pin is not None: self.assertEqual(rang_buoc, f"=={pin}", g)
            else: self.assertNotIn("==", rang_buoc, f"{g}: ghim cứng ngoài chủ sở hữu {chu}")
        self.assertEqual(k.get("cffi", {}).get("transitive_of"), "pypdf")
    def test_cai_actionlint(self):
        than = re.findall(r"^bam_ghim\(\) \{\n(.*?)^\}", doc(AL), re.M | re.S)
        self.assertEqual(len(than), 1)
        dung = [f"actionlint_{ghim('actionlint')}_{n}" for n in ("darwin_arm64.tar.gz", "linux_amd64.tar.gz", "windows_amd64.zip")]
        for mau in (r"actionlint_[^\s|)\"']+", r"(?m)^\s*(actionlint_\S+)\)\s+echo \"[0-9a-f]{64}\""):  # mọi tên gói; nhánh có băm
            self.assertEqual(sorted(re.findall(mau, dong_chay(than[0]))), dung)
    def test_cai_cong_cu(self): khop(lenh_pip(doc(CC)), {"pyyaml"})
    def test_session_start(self): gan(doc(SS), AL_SH, ghim("actionlint"), "$AL_VER")
    def test_codex_cloud(self):
        lenh = [[t for t in x if t != "shellcheck-py"] for x in lenh_pip(doc(CX)) if x != ["--quiet", "-r", REQ]]
        khop(lenh, {"jsonschema", "ruff"})
    def test_update_linux(self):
        vb, n = re.subn(r"<<'UPDATER_SELFTEST'\n.*?^UPDATER_SELFTEST$", "", doc(UL), flags=re.M | re.S)
        self.assertEqual(n, 1)  # đúng một khối tự kiểm, nơi có fixture jsonschema==4.25.1
        khop_pyyaml(vb, 2)
    def test_update_windows(self): khop_pyyaml(doc(UW), 1, ps=True)
    def test_dung_goi_review(self): gan(doc(DG), AL_SH, "${AL_VER-%s}" % ghim("actionlint"), "$AL_VER")
    def test_chay_cong_windows(self):
        gan_cw(doc(CW), ghim("actionlint"))
        khop(lenh_pip(doc(CW), ps=True), {"pyyaml", "jsonschema", "ruff"})
    def test_nap_cach_ly(self):
        self.assertEqual(SAU, TRUOC)  # phép nạp ở đầu tệp
        truoc = nen()
        for ten in ("test_doi_chieu", "doi_chieu", "danh_muc_khoa"): nap(ten)
        self.chay_that()
        self.assertEqual(nen(), truoc)
        for ten in ("danh_muc_khoa", "doi_chieu"): self.assertNotIn(ten, sys.modules)
        # `discover` không lọc tệp tự nạp test_doi_chieu: chỉ in ra, A4 đối chiếu theo từng kiểu gọi
        print("A2 test_doi_chieu trong sys.modules:", "test_doi_chieu" in sys.modules, file=sys.stderr)

class A3(Goc):
    def test_khong_goi_ngoai(self):
        tep = [KHO / t for t in SAO] + sorted((KHO / WF).iterdir())
        def anh(): return sorted(os.listdir(KHO / TM)), [p.read_bytes() for p in tep]
        truoc = anh()
        for giay in (0, 604801): self.chay_that(giay)
        with bo_chan() as dem:
            for t in unittest.defaultTestLoader.getTestCaseNames(A2):
                with contextlib.suppress(ChotDo): getattr(A2(t), t)()  # đạt hay đỏ là việc của A2; ở đây chỉ đếm lời gọi
        self.assertEqual((dem, anh()), ({}, truoc))
    def test_doi_chung(self):
        for chu, ten in PHA_A.CHAN:
            with bo_chan() as dem: self.assertRaises(PHA_A.BiChan, getattr(chu, ten))
            self.assertEqual(dem, {ten: 1})

WF_NHO = """on: push
env: {AL_VER: 1.7.7}
jobs:
  a:
    env:
      AL_VER: 1.7.7
    steps:
      - run: python -m pip install --quiet PyYAML==6.0.3 jsonschema==4.26.0
      - env: {X: 1, AL_VER: "1.7.7"}
        run: |
          python3 -m pip install --quiet \\
            ruff==0.15.15
          ruff --version  # xong
"""
WFT, TT = WF + "/ci.yml", "trang_thai "
AL_CA = "workflow ban_ke cai_actionlint session_start dung_goi_review chay_cong_windows"
DOT_BIEN = [  # (tệp, regex khớp ĐÚNG một chỗ — riêng `\n` là mọi LF, chuỗi thay, ĐÚNG tập ca phải đỏ)
    (KHOA, r"\A", "\ufeff", TT + "ve_sinh"), (KHOA, r"\n", "\r\n", "ve_sinh"), (THEO_DOI, r"\n", "\r\n", "ve_sinh"), (KHOA, r"\n\Z", "", "ve_sinh"),
    (KHOA, r"(?s)(\[\n)([^\n]+\n)([^\n]+\n)", r"\1\3\2", "ve_sinh"), (THEO_DOI, r"(?s)(\[\n)([^\n]+\n)([^\n]+\n)", r"\1\3\2", "ve_sinh"),
    (KHOA, r"\A\{", '{"schema_version": 1,', TT + "ve_sinh"), (KHOA, r'.*"key": "rg".*\n', "", TT + "tap_khoa"), (THEO_DOI, r'.*"key": "rg".*\n', "", TT + "tap_khoa"),
    (THEO_DOI, r'("1\.7\.12", "checked_at_utc": "2026-12-24T08:37:0)0', r"\g<1>1", TT),
    (KHOA, r'"pin": "1\.7\.7", "approved_version": "1\.7\.7"', '"pin": "1.7.12", "approved_version": "1.7.12"', TT + AL_CA),
    (KHOA, r'"rationale": "Bất biến[^"]*"', '"rationale": null', TT),
    (KHOA, r'"pin": "6\.0\.3", "approved_version": "6\.0\.3"', '"pin": "6.0.5", "approved_version": "6.0.5"',
     TT + "workflow ban_ke cai_cong_cu update_linux update_windows chay_cong_windows"),
    (WFT, "PyYAML==6.0.3", "PyYAML==6.0.5", "workflow"), (WFT, "ruff==0.15.15", "ruff==0.17.8", "workflow"), (WFT, "PyYAML==6.0.3", "pyyaml==6.0.5", "workflow"),
    (WFT, "PyYAML==6.0.3", "PyYAML", "workflow tap_khoa"), (WFT, "(?<=jsonschema==4.26.0)", " requests==2.32.0", "workflow tap_khoa"),
    (WFT, "(?<=jsonschema==4.26.0)", " -rrequirements.txt", "workflow tap_khoa"), (WFT, "(?<=--version)", "; AL_VER=1.7.12 bash ops/cai_actionlint.sh", "workflow"),
    (WFT, r"(?<=env: \{AL_VER: )1\.7\.7", "1.7.12", "workflow"), (WFT, r"(?<=      AL_VER: )1\.7\.7", "1.7.12", "workflow"), (WFT, r'"1\.7\.7"', "1.7.12", "workflow"),
    (KE, "(PyYAML)==6.0.3(?=\"})", r"\1", "ban_ke"), (KE, r'(?<=AL_VER: ")1\.7\.7', "1.7.12", "ban_ke"),
    (AL, r"1\.7\.7(?=_linux_amd64)", "1.7.12", "cai_actionlint"), (CC, "PyYAML==6.0.3", "PyYAML==6.0.5", "cai_cong_cu"), (CC, "PyYAML==6.0.3", "PyYAML", "cai_cong_cu"),
    (SS, r'(?m)^AL_VER="1\.7\.7"', 'AL_VER="1.7.12"', "session_start"), (CX, "ruff==0.15.15", "ruff==0.17.8", "codex_cloud"), (CX, "ruff==0.15.15", "ruff", "codex_cloud"),
    (UL, r"(\n  python .*'PyYAML==)6\.0\.3", r"\g<1>6.0.5", "update_linux"), (UL, r"(\n    python .*'PyYAML==)6\.0\.3", r"\g<1>6.0.5", "update_linux"),
    (UW, "PyYAML==6.0.3", "PyYAML==6.0.5", "update_windows"), (UW, "PyYAML==6.0.3", "PyYAML", "update_windows"),
    (DG, r"(?<=\{AL_VER-)1\.7\.7(?=\})", "1.7.12", "dung_goi_review"), (CW, "PyYAML==6.0.3", "PyYAML==6.0.5", "chay_cong_windows"),
    (CW, r"(?<=\$AlVer = ')1\.7\.7", "1.7.12", "chay_cong_windows"), (KHOA, '"transitive_of": "pypdf"', '"transitive_of": null', "requirements"),
    (REQ, "(?m)^PyYAML>=6.0", "PyYAML==6.0.5", "requirements"), (REQ, "(?m)^cffi$", "cffi\nfoo>=1.0", "requirements tap_khoa"),
    *((WFT, "(?<=--version)", "\n          " + s, "workflow tap_khoa") for s in (  # từ đây: các dạng ma-1, ma-2 thấy lọt (f01 pip, f02 AL_VER, f03 cấu trúc)
        "python -m pip.__main__ install requests==1", "OUT=`pip install requests==1`", "${PIP:-pip} install requests==1", "pip-3.12 install requests==1",
        "python -m pip install PyYAML==6.0.3 `\n            requests==1", "python -m pip install PyYAML==6.0.3 `echo requests==1`")),
    *((CW, r"(?m)^(    )(?=& \$PyTen @PyDau -m pip install )", rf"\1& {s}\n 'requests==1'\n)\n\1", "chay_cong_windows") for s in (
        "$PyTen @PyDau @(\n '-m','pip','install','PyYAML==6.0.3'", "$PyTen @PyDau @(\n '-m','pip','install','PyYAML==6.0.3', # x", "pip @(\n 'install'")),
    (CW, r"(?m)^(    & \$PyTen @PyDau -m pip install .*)$", r"\1\n    & C:\\venv\\Scripts\\pip3.exe install requests==1", "chay_cong_windows"),
    *((UW, r"\Z", s, "update_windows") for s in ("\n& .\\\\venv\\\\Scripts\\\\pip.exe install PyYAML==6.0.3 requests\n", "\nRun 'python' @(\n '-m','pip','install',\n 'PyYAML==6.0.5'\n)\n",
                                                      "\nRun 'python' @(\n '-m','pip','install','uv'\n 'PyYAML'\n)\n")),
    *((WFT, "(?<=--version)", "\n          " + s, "workflow") for s in ("$env:AL_VER = '1.7.12'", "${env:AL_VER} = '1.7.12'", 'AL_VER+="1.7.7"', "$env:AL_VER += '1.7.7'")),
    (SS, r'(?m)^(AL_VER="1\.7\.7")', r'\1\nAL_VER+="1.7.7"', "session_start"), (DG, r'(?m)^(AL_VER="\$\{AL_VER-.*)$', r'\1\nAL_VER+="$AL_VER"', "dung_goi_review"),
    *((CW, r"(?m)^(        )\$env:AL_VER = \$AlVer", r"\1" + s, "chay_cong_windows") for s in (
        "${env:AL_VER} = '1.7.12'", "${AlVer} = '1.7.12'", "$AlVer += '1.7.7'", "$env:AL_VER += $AlVer", "Noi 'ok' # <#\n$AlVer = '1.7.12'\n#>", "$AlVer = '1.7.7;1'", "$AlVer = '1.7.7#2'")),
    (KE, r', moi_truong: \{AL_VER: "1\.7\.7"\}', "", "ban_ke"), (KE, r'(?<=moi_truong: )\{AL_VER: "1\.7\.7"\}', "[]", "ban_ke"),
    (KHOA, '"entries"', '"muc"', TT + AL_CA + " ve_sinh tap_khoa tach_pip requirements cai_cong_cu codex_cloud update_linux update_windows"),
    # ngoài danh mục 1–13: phản chứng cho bộ chặn (lời gọi bị nuốt lỗi vẫn phải bị đếm) và cho nạp cách ly
    (TM + "danh_muc_khoa.py", "(?m)^    cong_cu = dc", "    with __import__('contextlib').suppress(Exception): __import__('subprocess').run(['tl-x'])\n    cong_cu = dc",
     TT + "cli_that nap_cach_ly khong_goi_ngoai"),
    (TM + "danh_muc_khoa.py", "(?m)^    cong_cu = dc", "    sys.modules['doi_chieu'] = dc\n    cong_cu = dc", "nap_cach_ly")]
KIEU = (("ops/tool_manager/test_khoa_thuc_te.py",), ("ops.tool_manager.test_khoa_thuc_te",),
        ("discover", "-s", "ops/tool_manager", "-p", "test_khoa_thuc_te.py"), ("discover", "-s", "ops/tool_manager"))
SO_CA = sum(len(unittest.defaultTestLoader.getTestCaseNames(c)) for c in (A1, A2, A3))

class A4(Goc):
    def chay_ban_sao(self, i, tep=None, mau="", moi="", _dich="", kieu=KIEU[1]):
        """→ (rc, ca đỏ, lỗi và tín dụng giả, có tín hiệu ChotDo, số ca đã chạy, test_doi_chieu có trong sys.modules)."""
        goc = self.tam / str(i)
        for t in (*SAO, WFT):
            nd = WF_NHO.encode() if t == WFT else (KHO / t).read_bytes()
            if t == tep:
                vb = nd.decode("utf-8")
                sau, n = re.subn(mau, moi, vb)
                self.assertEqual((n, sau != vb), (vb.count("\n") if mau == r"\n" else 1, True), (tep, mau))
                nd = sau.encode("utf-8")
            (goc / t).parent.mkdir(parents=True, exist_ok=True)
            (goc / t).write_bytes(nd)
        kq = subprocess.run([sys.executable, "-B", "-m", "unittest", *kieu, *(x for c in "123" for x in ("-k", f"test_khoa_thuc_te.A{c}."))],
                            cwd=goc, capture_output=True, timeout=300)
        ra = kq.stderr.decode("utf-8", "replace")
        return (kq.returncode, set(re.findall(r"^FAIL: test_(\w+)", ra, re.M)), re.findall(
            r"^ERROR: .*|skipped=\d+|'1:\w+|\b(?:NameError|SyntaxError|TypeError)\b", ra, re.M), "ChotDo: " in ra,
            *map(int, re.findall(r"^Ran (\d+) tests", ra, re.M)), "sys.modules: True" in ra)
    def test_dot_bien(self):
        for i, kieu in enumerate(KIEU):  # nền sạch, đủ 4 kiểu gọi; chỉ `discover` không lọc mới tự nạp test_doi_chieu
            self.assertEqual(self.chay_ban_sao(f"nen{i}", kieu=kieu), (0, set(), [], False, SO_CA, i == 3), kieu)
        with concurrent.futures.ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as be:
            kq = list(be.map(lambda i: self.chay_ban_sao(i, *DOT_BIEN[i]), range(len(DOT_BIEN))))
        for (tep, mau, moi, dich), k in zip(DOT_BIEN, kq):
            print(f"A4 {tep} {mau[:40]!a}: rc={k[0]} do={sorted(k[1])}", file=sys.stderr)
            with self.subTest(tep=tep, mau=mau, moi=moi): self.assertEqual(k, (1, set(dich.split()), [], True, SO_CA, False))

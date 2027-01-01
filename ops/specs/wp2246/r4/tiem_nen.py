import shutil
_GD_CON = """import os, pathlib, subprocess
that, chay = pathlib.Path.read_bytes, subprocess.run
def hong(ma):
    open(os.environ["GD_DAU"], "a").close()
    raise OSError(ma, "gd")
pathlib.Path.read_bytes = lambda p: hong(5) if os.environ["GD_KIEU"] == "doc_tep" and p.name == "cmt.json" else that(p)
subprocess.run = lambda argv, *a, **k: hong(24) if os.environ["GD_KIEU"] == "git_con" and "check-ref-format" in argv else chay(argv, *a, **k)
"""
_GD_B02, _GD_D10 = ("if rc != 0 or loai.strip()", "if loai.strip()"), ('thieu.append(f"D4 spec_ref: {ly_do}")', 'thieu.append(f"D4 spec_ref: {ly_do} thừa")')
_GD_A02, _GD_G = ('if "spec_ref" not in ls:', 'if not ls.get("spec_ref"):'), ("if (ly_do := _kiem_spec_ref(root, ls)) is not None:", "if (ly_do := _kiem_spec_ref(root, ls) or _kiem_spec_ref(root, ls)) is not None:")


def _gd_tiem(kieu, luot, dem):
    """Cài sự cố `kieu` cho các lượt ca có số thứ tự thuộc `luot` (1 = M, 2 = G, 3 = M); trả hàm gỡ. `dem["trung"]`: các lượt sự cố ĐÃ xảy ra."""
    mot, chay, nap, ch, sao = _chay_mot_luot, subprocess.run, _sr_nap, run, shutil.copyfile

    def dem_luot(*a, **k):
        dem["luot"] += 1
        return mot(*a, **k)

    def den():
        return dem["luot"] in luot and dem["luot"] not in dem["trung"] and not dem["trung"].append(dem["luot"])

    def git(argv, *a, **k):
        if sys._getframe(1).f_code.co_name == "_git_do" and "ls-tree" in argv and den():
            raise OSError(24, "EMFILE")
        return chay(argv, *a, **k)

    def nap_thu(c):
        if kieu in ("boqua", "boqua_os") and den():
            raise BoQua("gd") from (OSError(1, "gd") if kieu == "boqua_os" else None)
        G, P = nap(c)
        cu = G._chay
        G._chay = lambda *a, **k: _sr_nem(OSError(24, "EMFILE")) if kieu == "bo_thu" and den() else cu(*a, **k)
        return G, P

    def con(script, ds, sd=None, env_extra=None):
        if not den():
            return ch(script, ds, sd, env_extra)
        d = Path(tempfile.mkdtemp(prefix="gd-", dir=Path(sd).parent))
        (d / "sitecustomize.py").write_text(_GD_CON, encoding="utf-8", newline="\n")
        ra = ch(script, ds, sd, dict(env_extra or {}, PYTHONPATH=str(d), GD_DAU=str(d / "dau"), GD_KIEU=kieu))
        if not (d / "dau").exists():
            raise CliSapDo("gd: sự cố không xảy ra trong CLI con")
        return ra
    globals().update(_chay_mot_luot=dem_luot, **({"_sr_nap": nap_thu} if kieu in ("boqua", "boqua_os", "bo_thu") else {"run": con} if kieu in ("doc_tep", "git_con") else {}))
    if kieu == "git":
        subprocess.run = git
    if kieu == "sao":
        shutil.copyfile = lambda *a, **k: _sr_nem(OSError(28, "ENOSPC")) if not dem["trung"].append(1) else None

    def go():
        globals().update(_chay_mot_luot=mot, _sr_nap=nap, run=ch)
        subprocess.run, shutil.copyfile = chay, sao
    return go

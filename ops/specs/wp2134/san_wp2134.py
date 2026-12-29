import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "cay-T/ops"))
import don_rac as m
import don_rac_test as t

g = t.g


def fixture(directory):
    k = t.Kho.__new__(t.Kho)
    k.t = directory
    k.w, k.mc = directory / "w", directory / "may_chu.git"
    g(directory, "init", "-q", "-b", "master", k.w)
    (k.w / "a").write_text("a\n")
    g(k.w, "add", "-A")
    g(k.w, "commit", "-qm", "goc", luc=t.NGAY_CU)
    g(directory, "clone", "-q", "--shared", "--bare", k.w, k.mc)
    k.bin = directory / "bin"
    k.bin.mkdir()
    for name, body in (("gh", t.GH_GIA), ("git", t.GIT_GIA)):
        path = k.bin / name
        path.write_text(body)
        path.chmod(0o755)
    k.st_p = directory / "gh.json"
    k.st = {"repo": t.REPO, "default_branch": "master", "pulls": {}, "issues": {}, "loi": [], "log": []}
    k.luu()
    k.env_them = {}
    main = directory / "kho_chinh"
    g(directory, "clone", "-q", "--shared", k.mc, main)
    (main / "work").mkdir()
    source = main / "work/nguon"
    g(directory, "clone", "-q", "--shared", k.mc, source)
    return k, main, source


def git(directory, *args):
    env = dict(os.environ, **t.ENV_GIT, GIT_ALLOW_PROTOCOL="file")
    return subprocess.run([t.GIT_THAT, "-C", str(directory), *map(str, args)], env=env, capture_output=True)


def clone(directory, source, target, *options):
    g(directory, "clone", "-q", "--shared", *options, source, target)


def alternates(repo):
    return repo / ".git/objects/info/alternates"


def main(kind, folder):
    k, main, source = fixture(folder)
    work = main / "work"
    user = work / "muon"
    obj = source / ".git/objects"
    expected_source = source
    probe = None
    cmd = ("log", "-1", "--format=%s")
    args = []
    extra_roots = []
    wrapped = kind.startswith("boc-")
    chen = None
    if wrapped:
        args += ["--goc-clone", work]
        chen = (
            "sb = u.spec_from_file_location('boc', " + repr(str(root / "boc.py")) + ")\n"
            "boc = u.module_from_spec(sb)\n"
            "sb.loader.exec_module(boc)\n"
            "m = boc.nap(sys.argv[1])"
        )
    if kind in {"boc-chuyen-tiep", "boc-phan-sot", "thang-phan-sot", "boc-thuong"}:
        user = work / "du-an" / "muon"
        user.parent.mkdir()
        g(source, "commit", "-q", "--allow-empty", "-m", "chi-o-nguon")
        if kind.endswith("phan-sot"):
            expected_source = work / ".dang-xoa-nguon"
            source.rename(expected_source)
            source = expected_source
        elif kind == "boc-thuong":
            expected_source = work / "thuong"
            expected_source.mkdir()
            (expected_source / ".don-rac.json").write_text('{"packet_issue": 9}\n')
            k.st["issues"]["9"] = {"state": "closed", "body": "", "comments": []}
            k.luu()
            old = source
            source = expected_source / "kho.git"
            g(folder, "clone", "-q", "--shared", "--bare", old, source)
            g(old, "reset", "--hard", "origin/master")
        clone(folder, source, user)
        if kind != "boc-thuong":
            g(source, "reset", "--hard", "origin/master")
    elif kind in {"shared", "alias", "part-pack", "literal-cr", "valid-gitfile-suffix", "quoted"}:
        g(source, "commit", "-q", "--allow-empty", "-m", "chi-o-nguon")
        if kind == "part-pack":
            g(source, "repack", "-a", "-d")
        clone(folder, source, user)
        g(source, "reset", "--hard", "origin/master")
        alt = alternates(user)
        if kind == "alias":
            link = source / ".git/cau-noi"
            link.symlink_to(folder / "du-lieu-that", target_is_directory=True)
            os.rename(obj, folder / "du-lieu-that")
            obj.symlink_to(folder / "du-lieu-that", target_is_directory=True)
            alt.write_text(f"{link}\n")
        elif kind == "part-pack":
            alt.unlink()
            pack = user / ".git/objects/pack"
            pack.rmdir()
            pack.symlink_to(obj / "pack", target_is_directory=True)
        elif kind == "literal-cr":
            expected_source = source.with_name("nguon\rclone")
            source.rename(expected_source)
            source = expected_source
            alt.write_bytes(os.fsencode(source / ".git/objects") + b"\n")
        elif kind == "valid-gitfile-suffix":
            gitdir = folder / "gitdir"
            (user / ".git").rename(gitdir)
            (user / ".git").write_text(f"gitdir: {gitdir}\n\n")
        elif kind == "quoted":
            alt.write_text(f'"{obj}"\n')
    elif kind == "separate-objects":
        g(source, "commit", "-q", "--allow-empty", "-m", "chi-o-nguon")
        gd = folder / "gitdir-ben-ngoai"
        clone(folder, source, user, "--separate-git-dir", gd)
        shutil.rmtree(gd / "objects")
        (gd / "objects").symlink_to(obj, target_is_directory=True)
        g(source, "reset", "--hard", "origin/master")
    elif kind == "worktree-admin":
        user = work / "du-an" / "muon"
        user.mkdir(parents=True)
        expected_source = folder / "wt_cu"
        g(main, "worktree", "add", "-q", "--detach", expected_source)
        gitfile = expected_source / ".git"
        (user / ".git").write_bytes(gitfile.read_bytes())
        t.lam_cu(expected_source)
    elif kind in {"worktree-borrower", "valid-commondir-suffix"}:
        g(source, "commit", "-q", "--allow-empty", "-m", "chi-o-nguon")
        primary = folder / "master-cua-wt"
        clone(folder, source, primary)
        g(primary, "worktree", "add", "-q", "--detach", user)
        if kind == "valid-commondir-suffix":
            common = primary / ".git/worktrees/muon/commondir"
            common.write_bytes(common.read_bytes() + b"\n")
        g(source, "reset", "--hard", "origin/master")
    elif kind == "submodule":
        clone(folder, k.mc, user)
        g(source, "commit", "-q", "--allow-empty", "-m", "chi-o-nguon")
        result = git(user, "-c", "protocol.file.allow=always", "submodule", "add", "--reference", source, k.mc, "module")
        if result.returncode:
            raise RuntimeError(result.stderr.decode())
        g(user, "commit", "-qm", "them module")
        # The submodule starts with only locally fetched objects from the shared server.
        # Point its detached HEAD to an otherwise unreferenced object from the reference clone.
        g(user / "module", "checkout", "--detach", g(source, "rev-parse", "HEAD"))
        g(source, "reset", "--hard", "origin/master")
        probe = user / "module"
    elif kind == "explicit-object-root":
        directory = main / ".git/objects/goi-quet"
        directory.mkdir()
        user = directory / "muon"
        g(source, "commit", "-q", "--allow-empty", "-m", "chi-o-nguon")
        clone(folder, source, user)
        g(source, "reset", "--hard", "origin/master")
        args += ["--goc-clone", work, "--goc-clone", directory]
        extra_roots = [directory]
    elif kind in {"h07", "h07-rieng"}:
        g(source, "commit", "-q", "--allow-empty", "-m", "chi-o-nguon")
        dau = g(source, "rev-parse", "HEAD")
        g(source, "reset", "--hard", "origin/master")
        user = work / "du-an" / "muon"
        gd = user / ".git" if kind == "h07" else user
        gd.mkdir(parents=True)
        (gd / "HEAD").write_text(dau.strip() + "\n")
        (gd / "commondir").write_text(str(source / ".git") + "\n")
        if kind != "h07":
            cmd = ("--git-dir=" + str(gd),) + cmd
    elif kind == "h08":
        user = work / "du-an" / "muon"
        user.parent.mkdir()
        g(folder, "clone", "-q", "--no-local", k.mc, user)
        g(user, "commit", "-q", "--allow-empty", "-m", "rieng")
        (folder / "ngoai/a/b/c").mkdir(parents=True)
        os.rename(user / ".git/objects", folder / "ngoai/objects")
        (source / ".git/bridge").symlink_to(folder / "ngoai/a/b/c")
        (user / ".git/objects").symlink_to(f"{source}/.git/bridge/../../../objects")
    elif kind in {"h09", "h10"}:
        g(folder, "clone", "-q", "--no-local", k.mc, user)
        if kind == "h09":
            (source / ".git/hooks").mkdir(exist_ok=True)
            (source / ".git/hooks/mau").write_text("#!/bin/sh\n")
            (user / ".git/hooks").mkdir(exist_ok=True)
            (user / ".git/hooks/pre-commit").symlink_to(source / ".git/hooks/mau")
        else:
            alternates(user).parent.mkdir(exist_ok=True)
            alternates(user).write_text(str(source / ".git/khong-co/objects") + "\n")
    elif kind in {"h07-objects", "h07-bare", "h09-lan-sau"}:
        g(source, "commit", "-q", "--allow-empty", "-m", "chi-o-nguon")
        if kind == "h07-bare":
            user = work / "du-an" / "muon.git"
            user.parent.mkdir()
            clone(folder, source, user, "--bare")
            (user / ".git").write_text("du lieu\n")
            cmd = ("--git-dir=" + str(user),) + cmd
        else:
            user = work / "du-an" / ("objects/muon" if kind == "h07-objects" else "muon")
            user.parent.mkdir(parents=True)
            clone(folder, source, user)
            if kind == "h07-objects":
                (work / "du-an/HEAD").write_text("du lieu\n")
        g(source, "reset", "--hard", "origin/master")
        if kind == "h09-lan-sau":
            source.rename(expected_source := work / "nguon.don-rac-thu")
    elif kind in {"goc-la-git", "rac-count", "wt-chet", "wt-tra-loi"}:
        if kind == "goc-la-git":
            g(source, "commit", "-q", "--allow-empty", "-m", "chi-o-nguon")
            user = folder / "xa"
            clone(folder, source, user)
            g(source, "reset", "--hard", "origin/master")
            args += ["--goc-clone", work, "--goc-clone", user / ".git"]
        elif kind == "rac-count":
            g(folder, "clone", "-q", "--no-local", k.mc, user)
            (user / ".git/objects/info").mkdir(exist_ok=True)
            (user / ".git/objects/ab").symlink_to(source / "rac")
            (source / "rac").mkdir()
            (source / "rac/khong-phai-doi-tuong").write_text("x")
            (source / ".git/info").mkdir(exist_ok=True)
            (source / ".git/info/exclude").write_text("rac\n")
        else:
            g(folder, "clone", "-q", "--no-local", k.mc, user)
            expected_source = folder / "wt_cu"
            g(main, "worktree", "add", "-q", "--detach", expected_source)
            tam = str(expected_source) + ".don-rac-thu"
            chen = ("import os as _o\n_d = m._do_khoe\ndef _f(ds, *a):\n    if _o.path.lexists(" + repr(tam) + "): _o._exit(9)\n    return _d(ds, *a)\nm._do_khoe = _f") if kind == "wt-chet" else (
                "_r = m.os.rename\nm.time.sleep = lambda *_: None\ndef _f(a, b):\n    if str(a) == " + repr(tam) + ": raise PermissionError(13, 'khoa')\n    return _r(a, b)\nm.os.rename = _f")
    elif kind in {"h09-ref", "h09-ref-mot-minh", "h09-head", "h10-reuc", "h11-wt", "h11-long", "hook-lien", "cau-hinh-lien"}:
        user = work / "nhom" / "muon"
        user.parent.mkdir(parents=True)
        g(folder, "clone", "-q", "--no-local", k.mc, user)
        cho = source / ".git" / "giu"
        cho.mkdir(exist_ok=True)
        def chuyen(rel):
            f = user / ".git" / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.rename(cho / f.name); f.symlink_to(cho / f.name)
        if kind.startswith("h09"):
            g(user, "branch", "z-muon")
            if kind != "h09-ref-mot-minh":
                oid = g(user, "commit-tree", "-m", "mat", "HEAD^{tree}").strip()
                g(user, "update-ref", "refs/heads/a-hong" if kind == "h09-ref" else "HEAD", oid)
                (user / ".git/objects" / oid[:2] / oid[2:]).unlink()
            chuyen("refs/heads/z-muon")
            cmd = ("log", "-1", "--format=%s", "z-muon")
        elif kind == "h10-reuc":
            g(user, "rm", "-rq", "--cached", "."); g(user, "commit", "-qm", "rong")
            for b in ("m1", "m2"):
                g(user, "checkout", "-qf", "-B", b, "master" if b == "m1" else "m1~1"); (user / "xd").write_text(b); g(user, "add", "xd"); g(user, "commit", "-qm", b)
            git(user, "merge", "m1"); g(user, "rm", "-qf", "xd")
            print("h10 stage:", repr(g(user, "ls-files", "-s")), "reuc:", bool(g(user, "ls-files", "--resolve-undo")))
            chuyen("index")
            cmd = ("ls-files", "--error-unmatch", "--resolve-undo", "xd")
        elif kind == "hook-lien":
            (user / ".git/hooks/pre-commit").write_text("#!/bin/sh\n"); chuyen("hooks/pre-commit")
        elif kind == "cau-hinh-lien":
            chuyen("config")
        elif kind == "h11-wt":
            expected_source = work / "giu.don-rac-thu"
            g(main, "worktree", "add", "-q", "--detach", expected_source)
        else:
            con = work / "nguon.don-rac-thu" / "clone-con"
            source.rename(work / "nguon.don-rac-thu")
            g(folder, "clone", "-q", "--no-local", k.mc, con)
            expected_source = con
            args += ["--goc-clone", work, "--goc-clone", con.parent]
    elif kind in {"i09-lf", "i09-doi-chung", "i09-lf-common", "i10-gitdir", "i10-hooks", "i11-cha", "i12-loi-sau", "i13-git-gia", "i13-bare-gia"}:
        cho = source / ".git" / "giu"
        if kind != "i11-cha": cho.mkdir(exist_ok=True)
        user = work / "nhom" / "muon"; user.parent.mkdir(parents=True)
        if kind in {"i09-lf", "i09-doi-chung", "i10-gitdir"}:
            gd = folder / ("gd\nrieng" if kind == "i09-lf" else "gd_rieng")
            g(folder, "clone", "-q", "--no-local", "--separate-git-dir", gd, k.mc, user)
            (gd / "index").rename(cho / "index"); (gd / "index").symlink_to(cho / "index")
            if kind == "i10-gitdir": gd.chmod(0o311)
            cmd = ("ls-files", "-s")
        elif kind in {"i09-lf-common", "i10-hooks"}:
            chu = folder / ("chu\nxa" if kind == "i09-lf-common" else "chu_xa")
            g(folder, "clone", "-q", "--no-local", k.mc, chu); g(chu, "worktree", "add", "-q", "--detach", user)
            (cho / "pc").write_text("#!/bin/sh\n"); (chu / ".git/hooks/pre-commit").symlink_to(cho / "pc")
            if kind == "i10-hooks": (chu / ".git/hooks").chmod(0o311)
            hk = chu / ".git/hooks/pre-commit"
        elif kind == "i11-cha":
            cha = work / "cha"
            g(folder, "clone", "-q", "--no-local", k.mc, cha)
            con = cha / ".git" / "kho-con"
            g(folder, "clone", "-q", "--no-local", k.mc, con)
            g(con, "commit", "-q", "--allow-empty", "-m", "chi-o-nguon")
            clone(folder, con, user); g(con, "reset", "-q", "--hard", "origin/master")
            con.rename(str(con) + ".don-rac-thu"); expected_source = cha
        elif kind == "i12-loi-sau":
            g(folder, "clone", "-q", "--no-local", k.mc, user)
            (work / "v_loi").mkdir(); (work / "v_loi/.git").write_text("gitdir: /khong/co\n")
            chen = "_r = m.os.rename\nm.time.sleep = lambda *_: None\ndef _f(a, b):\n    if str(a) == " + repr(str(source) + ".don-rac-thu") + ": raise PermissionError(13, 'khoa')\n    return _r(a, b)\nm.os.rename = _f"
        else:
            g(folder, "clone", "-q", "--no-local", k.mc, user)
            (cho / "x").write_text("x")
            gia = work / "tai-lieu/con" / (".git" if kind == "i13-git-gia" else "bare"); (gia / "objects").mkdir(parents=True)
            (gia / "HEAD").write_text("van ban\n"); (gia / "lien").symlink_to(cho / "x")
    elif kind in {"j15", "j16", "j17", "j17-that", "j18", "j19-giu", "j20-bien-nhan"}:
        user = work / "muon"
        if kind == "j15":
            cha = expected_source = work / "cha"; g(folder, "clone", "-q", "--no-local", k.mc, cha)
            user = cha / ".git/kho-con"; clone(folder, cha, user); g(user, "commit", "-q", "--allow-empty", "-m", "chi-o-con")
            args += ["--goc-clone", work, "--goc-clone", cha / ".git"]
        elif kind == "j16":
            main2, adm = folder / "kho2", folder / "ngoai/admin"; adm.parent.mkdir()
            g(folder, "clone", "-q", "--no-local", "--separate-git-dir", adm, k.mc, main2)
            expected_source = folder / "wt_cu"; g(main2, "worktree", "add", "-q", "--detach", expected_source)
            con = adm / "worktrees/wt_cu/con"; g(folder, "clone", "-q", "--no-local", k.mc, con)
            g(con, "commit", "-q", "--allow-empty", "-m", "chi-o-con"); clone(folder, con, user); g(con, "reset", "-q", "--hard", "origin/master")
            con.rename(str(con) + ".don-rac-thu"); args += ["--goc-clone", work]; main = main2
        elif kind.startswith("j17"):
            g(folder, "clone", "-q", "--no-local", k.mc, user)
            nhap = main / ".git/nhap"; nhap.mkdir(); expected_source = nhap / "nguon2"
            g(folder, "clone", "-q", "--no-local", k.mc, expected_source)
            if kind == "j17": (folder / "ngoai.txt").write_text("x"); (expected_source / ".git/lien").symlink_to(folder / "ngoai.txt")
            else: (user / ".git/index").rename(expected_source / ".git/index2"); (user / ".git/index").symlink_to(expected_source / ".git/index2")
            args += ["--goc-clone", work, "--goc-clone", nhap]
        elif kind == "j19-giu":
            user = source / ".git/ghi-chu"; user.mkdir(); (user / "x").write_text("x"); probe = main
        else:
            g(folder, "clone", "-q", "--no-local", k.mc, user)
            expected_source = folder / "wt_cu"; g(main, "worktree", "add", "-q", "--detach", expected_source)
            (expected_source / "a").write_text("sua\n"); (expected_source / "moi").write_text("moi\n")
            sl = main / ".git/worktrees/wt_cu/ban-sao"
    elif kind.startswith("k"):
        g(folder, "clone", "-q", "--no-local", k.mc, user); kbn = ksl = None; ngoai = folder / "ngoai"; (ngoai / "dich").mkdir(parents=True)
        cau = source / ".git/cau"
        if kind == "k19-mount":
            g(user, "commit", "-q", "--allow-empty", "-m", "chi-o-muon"); (source / ".git/du-lieu").mkdir()
            subprocess.run(["mount", "--bind", str(user / ".git/objects"), str(source / ".git/du-lieu")], check=True)
        elif kind in {"k20-bn", "k20-sl", "k20-giu"}:
            cau.symlink_to(ngoai / "dich"); (ngoai / "loi-vao").symlink_to(cau)
            if kind == "k20-bn": kbn = ngoai / "loi-vao/bn.json"
            elif kind == "k20-sl": ksl = ngoai / "loi-vao"; (source / "a").write_text("sua\n")
            else: user = ngoai / "loi-vao"; probe = main
        elif kind == "k20-cham": kbn = f"{source}/../bn.json"
        elif kind == "k20-tep-giu": pass
        elif kind == "k23-ra":
            shutil.rmtree(user / ".git/objects") if False else None
            (user / ".git/objects").rename(user / ".git/objects-cu"); (user / ".git/objects").mkdir()
            subprocess.run(["mount", "--bind", str(source / ".git/objects"), str(user / ".git/objects")], check=True)
            g(user, "commit", "-q", "--allow-empty", "-m", "chi-o-muon")
        elif kind in {"k24-gach", "k24-cham", "k24-thuong"}:
            (source / ".git/bn.json").write_text("{}"); (ngoai / "lien").symlink_to(source / ".git/bn.json"); kbn = f"{ngoai / 'lien'}" + {"k24-gach": "/", "k24-cham": "/.", "k24-thuong": ""}[kind]
        elif kind == "k24-nhanh": os.chdir(source)
        elif kind in {"k25-assume", "k25-skip", "k25-chua-theo-doi"}:
            la = os.fsdecode(b"du-lieu-\xff")
            if kind != "k25-chua-theo-doi": (source / la).write_text("x\n"); g(source, "add", "."); g(source, "commit", "-q", "-m", "byte"); g(source, "push", "-q", "origin", "HEAD:x"); g(source, "update-index", "--assume-unchanged" if kind == "k25-assume" else "--skip-worktree", la)
            (source / la).write_text("duy nhat\n")
        elif kind == "k25-worktree": g(source, "config", "core.worktree", str(user)); (source / "a").write_text("duy nhat\n")
        elif kind == "k20-treo-cham": (folder / "treo").symlink_to(f"{source}/../bn-moi.json"); kbn = folder / "treo"
        elif kind == "k20-vong": (folder / "v1").symlink_to(folder / "v2"); (folder / "v2").symlink_to(folder / "v1")
        elif kind == "k20-cwd": os.chdir(source)
        elif kind == "k20-treo": (folder / "treo").symlink_to(source / ".git/bn.json"); kbn = folder / "treo"
        elif kind == "k20-treo2": cau.symlink_to(ngoai / "dich/bn.json"); (folder / "treo").symlink_to(cau); kbn = folder / "treo"
        elif kind == "k20-ngoai": kbn = f"{ngoai}/../bn-moi.json"
        elif kind in {"k21-staged", "k21-assume", "k21-skip"}:
            if kind != "k21-staged": g(source, "update-index", "--assume-unchanged" if kind == "k21-assume" else "--skip-worktree", "a")
            (source / "a").write_text("duy nhat\n")
            if kind == "k21-staged": g(source, "add", "a"); (source / "a").write_text("a\n")
        elif kind == "k21-sparse": g(source, "sparse-checkout", "set", "--no-cone", "/khong-co")
        elif kind == "k21-add": (source / "a").write_text("sua\n"); g(source, "add", "a")
    elif kind == "ordinary-signature":
        clone(folder, k.mc, user)
        docs = work / "tai-lieu"
        (docs / "refs").mkdir(parents=True)
        (docs / "objects/info").mkdir(parents=True)
        (docs / "HEAD").write_text("build heading\n")
        (docs / "objects/info/alternates").write_text(f"{obj}\n")
        extra = git(docs, "rev-parse", "--resolve-git-dir", ".")
        print(f"ordinary-signature git --resolve-git-dir rc={extra.returncode}")
    elif kind in {"nul-alt", "nul-gitfile", "nul-commondir", "ordinary-dotgit"}:
        clone(folder, k.mc, user)
        if kind == "nul-alt":
            alternates(user).write_bytes(b"path\0suffix\n")
        elif kind == "nul-gitfile":
            data = work / "tai-lieu"
            data.mkdir()
            (data / ".git").write_bytes(b"gitdir: path\0suffix\n")
        elif kind == "nul-commondir":
            data = work / "tai-lieu"
            data.mkdir()
            real = folder / "gitdir-thu"
            real.mkdir()
            (data / ".git").write_text(f"gitdir: {real}\n")
            (real / "commondir").write_bytes(b"path\0suffix\n")
        else:
            docs = work / "tai-lieu" / "tep"
            docs.mkdir(parents=True)
            (docs / ".git").write_text("noi dung luu trong tep cua du an\n")
    else:
        raise ValueError(kind)
    probe = probe or user
    t.lam_cu(expected_source)
    z = work / "z_dat"
    clone(folder, k.mc, z)
    t.lam_cu(z)
    keep = folder / "keep.txt"
    keep.write_text(f"{user}\n")
    args += ["--kho", main, "--sao-luu", folder / "sao_luu", "--giu", keep]
    if kind == "k24-nhanh": keep.write_text(f"{user}\ngiu/rieng\n")
    if kind == "k20-vong": keep.write_text(f"{user}\n{folder / 'v1'}\n")
    if kind == "k22-nul": keep.write_text(f"{user}\n/a/b\0c\n")
    if kind == "k20-tep-giu": keep = source / ".git/giu.txt"; keep.write_text(f"{user}\n"); args += ["--giu", keep]; t.lam_cu(source)
    if kind.startswith("k"):
        if kbn: args += ["--bien-nhan", kbn]
        if ksl: args += ["--sao-luu", ksl]
    pre = git(probe, *cmd)
    try:
        deps = m.kho_phu_thuoc([main, work, expected_source] if kind == "worktree-admin" else [main, work, *extra_roots])
        scan = m._giu_vi_muon(expected_source, deps, [main/".git/worktrees/wt_cu"] if kind=="worktree-admin" else ())
        detail = "no-edge" if scan is None else f"giu:{Path(scan).relative_to(folder)}"
    except Exception as e:
        detail = f"{type(e).__name__}:{str(e).splitlines()[0]}"
    if kind == "j18": args += ["--sao-luu", sl]
    if kind == "j20-bien-nhan": args += ["--bien-nhan", main / ".git/worktrees/wt_cu/bn.json"]
    rc, bn, err = k.chay("may", ap=True, rc_mong=None, cho_sap=True, them=args, chen=chen)
    if kind.startswith("k"):
        if kind == "k23-ra": print(kind, "commit:", git(user, "cat-file", "-t", "HEAD")); subprocess.run(["umount", str(user / ".git/objects")])
        if kind == "k19-mount":
            for x in (source, Path(str(source) + ".don-rac-thu")):
                subprocess.run(["umount", str(x / ".git/du-lieu")], capture_output=True)
        print(kind, "rc", rc, "nguon con:", source.exists(), "| duong con:", [Path(x).exists() for x in (kbn, ksl, keep, user) if x], [(m["trang_thai"], m["ma"], m["ban_va"], m["ghi_chu"][-80:]) for m in (bn or {"muc": []})["muc"] if m["dich"] == str(source)], err.strip()[-90:])
    if kind == "j15": print(kind, "kho con (duoc giu theo --giu) con:", user.exists(), "rc", rc, err.strip()[-90:])
    if kind == "j19-giu": print(kind, "muc giu con:", user.exists())
    if kind == "j20-bien-nhan": print(kind, "bien nhan con:", (main / ".git/worktrees/wt_cu/bn.json").exists(), "rc", rc, err.strip()[-90:])
    if kind == "j16": print(kind, "ten tam con:", Path(str(con) + ".don-rac-thu").exists())
    if kind == "j18": print(kind, "ban sao luu con:", sl.exists(), [m.get("ban_va") for m in (bn or {"muc": []})["muc"] if m["dich"] == str(expected_source)])
    post = git(probe, *cmd)
    if kind.startswith("wt-"):
        import json as _j
        ad = main / ".git/worktrees"
        print(kind, "lan 1: rc", rc, "| cay", sorted(x.name for x in folder.iterdir() if x.name.startswith("wt")), "| admin", sorted(x.name for x in ad.iterdir()))
        g(main, "worktree", "prune", "--expire", "now")
        print("   sau prune:", sorted(x.name for x in ad.iterdir()))
        rc, bn, err = k.chay("may", ap=True, rc_mong=None, cho_sap=True, them=args)
        print("   lan 2: rc", rc, err.strip()[-160:])
        for x in (expected_source, ad / "wt_cu"):
            y = Path(str(x) + ".don-rac-thu")
            if y.exists() and not x.exists(): y.rename(x)
        g(main, "worktree", "unlock", expected_source)
        print("   doi ten tay xong: git rc", git(expected_source, "status").returncode)
        rc, bn, err = k.chay("may", ap=True, rc_mong=None, cho_sap=True, them=args)
    if kind.startswith("h11"): print(kind, "con tren dia:", expected_source.exists(), [(m["trang_thai"], m["ma"]) for m in bn["muc"] if m["dich"] == str(expected_source)])
    if kind in {"i09-lf-common", "i10-hooks"}: (hk.parent.chmod(0o755), print(kind, "hook con:", hk.exists()))
    if kind == "i11-cha": print(kind, "cha con:", expected_source.exists(), "| object:", (Path(str(con) + ".don-rac-thu")).exists())
    if kind == "i12-loi-sau": print(kind, "rc", rc, "bien nhan:", bn is not None, err.strip()[-120:])
    if bn is None: return
    status = t.tt(bn, "thu_muc", expected_source) if bn else None
    second = t.tt(bn, "thu_muc", z) if bn else None
    why = err.strip().splitlines()[-1] if err.strip() else ""
    print(f"{kind}: git={pre.returncode}/{post.returncode}; head={pre.stdout.decode().strip()!r}; "
          f"scan={detail}; may={rc}; nguon={status}; z_dat={second}; bien_nhan={bool(bn)}; stderr={why!r}")


for kind in sys.argv[1:]:
    with tempfile.TemporaryDirectory(prefix="san_wp2106_") as temp:
        main(kind, Path(temp))

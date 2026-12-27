#!/usr/bin/env python3
"""P5a1 (#2031): đọc trace `strace -f` văn bản của G5 và kiểm cửa sổ từng ca (ngoại tuyến; không dựng bản đồ P5a2).
Mốc stat() đường canh `/__g5moc__/<loai>/<ten>`: pha/dung_cay, pha/nap, vao/<ca>, ra/<ca>, ghi/<kenh>, doc/<kenh>. CLI: --selftest [--doi-thuc]."""
import argparse, codecs, os, posixpath, re, shutil, subprocess, sys, tempfile
from collections import namedtuple

MOC, ANON, DO_DANG, PHA, _XOA = "/__g5moc__/", "<anon>", " <unfinished ...>", ("khoi_dong", "dung_cay", "nap"), object()
SuKien = namedtuple("SuKien", "pha ca pid kieu logic that goi")
P0, PAT = ((None, 0),), ((0, 1),)   # (chỉ số dirfd, chỉ số đường)
VI_TRI = {
    **dict.fromkeys("open creat stat lstat access readlink execve chdir truncate unlink rmdir mkdir mknod chmod chown lchown utime utimes statfs".split(), P0),
    **dict.fromkeys("openat openat2 newfstatat fstatat64 statx faccessat faccessat2 readlinkat unlinkat mkdirat mknodat fchmodat fchownat utimensat execveat".split(), PAT),
    "rename": ((None, 0), (None, 1)), "link": ((None, 0), (None, 1)), "renameat": ((0, 1), (2, 3)), "renameat2": ((0, 1), (2, 3)), "linkat": ((0, 1), (2, 3)), "symlink": ((None, 1),), "symlinkat": ((1, 2),)}
MO, GHI_CO = {"open", "openat", "openat2", "creat"}, ("O_WRONLY", "O_RDWR", "O_CREAT", "O_TRUNC", "O_APPEND")
META = set("stat lstat newfstatat fstatat64 statx access faccessat faccessat2 readlink readlinkat statfs".split())
KHONG_THEO = set("lstat readlink readlinkat unlink unlinkat rmdir rename renameat renameat2 link linkat symlink symlinkat lchown mkdir mkdirat mknod mknodat".split())
DOI_CAY = set("unlink unlinkat rmdir rename renameat renameat2 symlink symlinkat link linkat".split())
FD_VAO = {**dict.fromkeys("read pread pread64 readv preadv preadv2 readahead getdents getdents64 fstat fstat64 fstatfs fstatfs64 fgetxattr flistxattr copy_file_range splice".split(), 0), "mmap": 4, "sendfile": 1, "sendfile64": 1}
FD_RA = {**dict.fromkeys("write pwrite pwrite64 writev pwritev pwritev2 ftruncate ftruncate64 fallocate fchmod fchown fchown32 fsetxattr fremovexattr sendfile sendfile64".split(), 0), "copy_file_range": 2, "splice": 2}
SINH, FD_CAP = {"clone", "clone3", "fork", "vfork"}, {"pipe": 0, "pipe2": 0, "socketpair": 3}
KHONG_HO_TRO = set("io_uring_setup io_uring_enter io_uring_register open_by_handle_at fchdir chroot pivot_root mount unshare setns close_range".split())
BO_QUA = set("getrandom prctl getcwd sendto recvfrom sendmsg recvmsg".split())
FD_MOI = set("memfd_create memfd_secret socket accept accept4 eventfd eventfd2 timerfd_create signalfd signalfd4 epoll_create epoll_create1 inotify_init inotify_init1 pidfd_open userfaultfd perf_event_open bpf fanotify_init mq_open".split())
_RE_DONG = re.compile(r'^(\d+)\s+(\w+)\((.*)\)\s+=\s+(-?\d+|0x[0-9a-fA-F]+|\?)(?:\s.*)?$')
_RE_DAU, _RE_TIN_HIEU = re.compile(r'^(\d+)\s+(\w+)\('), re.compile(r'^\d+\s+--- .* ---$')
_RE_TIEP = re.compile(r'^(\d+)\s+<\.\.\. (\w+) resumed>(.*)$')
_RE_THOAT = re.compile(r'^(\d+)\s+\+\+\+ (?:exited with -?\d+|killed by \w+(?: \(core dumped\))?) \+\+\+$')
_RE_MANH = re.compile(r'"(?:[^"\\]|\\.)*"(?:\.\.\.)?|[^",()\[\]{}]+|.')
_RE_CHUOI = re.compile(r'"((?:[^"\\]|\\.)*)"(\.\.\.)?')

def _tach_doi_so_cat(s):
    """Tách đối số mức 0 thành [(giá trị, là chuỗi, bị cắt)]; cờ '...' ngoài ngoặc kép tách riêng."""
    phan, cur, sau = [], "", 0
    for manh in _RE_MANH.findall(s):
        sau += (manh in "([{") - (manh in ")]}")
        if manh == "," and sau == 0:
            phan.append(cur.strip())
            cur = ""
        else:
            cur += manh
    return [(codecs.escape_decode(m.group(1).encode())[0].decode("utf-8", "surrogateescape"), True, bool(m.group(2)))
            if (m := _RE_CHUOI.fullmatch(x)) else (x, False, False) for x in phan + [cur.strip()]]

def _tach_doi_so(s): return [(x + ("..." if c else ""), q) for x, q, c in _tach_doi_so_cat(s)]

def _that(duong, sl, theo_cuoi=True):
    """(đường thật, chuỗi symlink đi qua); '..' xét SAU khi giải symlink; theo_cuoi=False như lstat; vòng: None."""
    con, xong, chuoi = [x for x in duong.split("/") if x], [], []
    while con:
        x = con.pop(0)
        cur = "/" + "/".join(xong + [x])
        if x in (".", ".."):
            xong = xong[:-1] if x == ".." else xong
        elif cur in sl and (con or theo_cuoi):
            if len(chuoi) == 40: return None, chuoi
            chuoi.append(cur)
            xong = [] if sl[cur].startswith("/") else xong
            con = [y for y in sl[cur].split("/") if y] + con
        else:
            xong.append(x)
    return "/" + "/".join(xong), chuoi

def _giai(p, duong, dirfd):   # ANON: fd không phải tệp; None: cwd/dirfd không rõ
    if duong.startswith("/"):
        return duong
    goc = p["cwd"][0] if dirfd in (None, "AT_FDCWD") else p["fd"].get(dirfd)
    return (ANON if duong == "" else None) if goc == ANON else None if goc is None else posixpath.join(goc, duong) if duong else goc

def _tt_con(cha, co, pid_cha):   # CLONE_FS/CLONE_FILES: dùng chung; còn lại sao chép tại lúc sinh
    sh, cf = "CLONE_FILES" in co, cha["cf"]
    return {"cwd": cha["cwd"] if "CLONE_FS" in co else list(cha["cwd"]), "cha": pid_cha,
            "fd": cha["fd"] if sh else {k: None if ("*" in cf or k in cf) else v for k, v in cha["fd"].items()} if cf else dict(cha["fd"]),
            "ce": cha["ce"] if sh else set(cha["ce"]), "fg": cha["fg"] if sh else dict(cha["fg"]), "cf": cf if sh else {}}

def _doc_trace(van_ban, sl, cwd0, ca=None, bi_danh=None):
    """sl: {symlink thật: đích readlink}; cwd0: cwd gốc; ca: thứ tự ca; bi_danh: {đường thật: khoá inode}."""
    bi_danh, bd, sk, cua_so, kenh = bi_danh or {}, [], [], [], []
    tt, thay, con, xong, cho, tam = {}, set(), set(), set(), {}, {}
    s = {"goc": None, "dau": False, "hien": None, "pid_vao": None, "pha": PHA[0], "sinh": set(), "dong": 0, "seq": 0, "tu": None}
    moc_sl = set(sl) | {posixpath.normpath(posixpath.join(posixpath.dirname(k), d)) for k, d in sl.items()}
    duoi = lambda p, t: p == t or p.startswith("/" if t == "/" else t + "/")
    loi = lambda ly_do, chi_tiet="": bd.append((ly_do, str(chi_tiet)[:120]))
    them = lambda pid, kieu, logic, th, goi: sk.append(SuKien(s["pha"], s["hien"], pid, kieu, logic, bi_danh.get(th, th), goi))
    fd_doi = lambda p, f: bool(p["cf"] and ("*" in p["cf"] or f in p["cf"])) or (s["tu"] is not None and p["fg"].get(f, 0) > s["tu"])
    dat_ce = lambda p, f, b: (p["ce"].add if b else p["ce"].discard)(f)
    def bo_cho(pid):
        muc = cho.pop(pid, None)
        if muc and muc[3]:
            cf, k = muc[3]
            cf[k] -= 1
            if not cf[k]: del cf[k]
        return muc
    def dich_dup(ten, raw):
        vc = _tach_doi_so_cat(raw[:-1] if raw.endswith(")") else raw)
        if len(vc) != (2 if ten == "dup2" else 3) or not all(not q and not c and x.isascii() and x.isdigit() for x, q, c in vc[:2]): return "*"
        a, b = str(int(vc[0][0])), str(int(vc[1][0]))
        return None if ten == "dup2" and a == b else b
    def dat_fd(p, f, val, ce=None, doi=True):
        if doi:
            s["seq"] += 1
            p["fg"][f] = s["seq"]
        if val is _XOA: p["fd"].pop(f, None)
        else: p["fd"][f] = val
        if ce is not None: dat_ce(p, f, ce)
    def ghi_sk(pid, kieu, duong, goi, theo=True):
        th, chuoi = _that(duong, sl, theo) if duong not in (None, ANON) else (None, [])
        for lk in chuoi: them(pid, "meta", lk, lk, goi)
        if th is not None: them(pid, kieu, posixpath.normpath(duong), th, goi)
        elif duong != ANON: loi("duong-khong-giai" if duong is None else "symlink-vong", f"d{s['dong']}:{pid}:{goi}")
        return th
    def tien_trinh(pid):
        if pid in xong: loi("dong-sau-thoat", f"d{s['dong']}:{pid}")
        if pid not in tt:
            ung = [c for c, (t, *_) in cho.items() if t in SINH and c not in tam and c != pid]
            if s["goc"] is None: s["goc"], tt[pid] = pid, {"cwd": [_that(cwd0, sl)[0]], "fd": dict.fromkeys("012", ANON), "ce": set(), "fg": {}, "cf": {}}
            elif len(ung) == 1: tt[pid], tam[ung[0]] = _tt_con(tt[ung[0]], cho[ung[0]][1], ung[0]), pid
            else:
                loi("pid-khong-ro-cha", f"d{s['dong']}:{pid}:{len(ung)}")
                tt[pid] = {"cwd": [None], "fd": {}, "ce": set(), "fg": {}, "cf": {}}
        thay.add(pid)
        return tt[pid]
    def sinh_con(pid, p, ten, vc, so, raw):
        tam_con, c = tam.pop(pid, None), str(so)
        if tam_con not in (None, c) or (c in tt and tt[c].get("cha") != pid): loi("con-lech", f"d{s['dong']}:{pid}:{tam_con}!={so}")
        if so is not None and so > 0:
            tt.setdefault(c, _tt_con(p, raw, pid))
            con.add(c)
            s["sinh"].add(c)
    def moc(pid, duong, so):
        (loai, _, ten), hien, tag = duong[len(MOC):].partition("/"), s["hien"], f"d{s['dong']}:{pid}"
        if so is None or so >= 0: loi("moc-ton-tai", tag)
        if loai == "pha" and hien is None and not cua_so and ten in PHA[1:] and PHA.index(ten) > PHA.index(s["pha"]): s["pha"] = ten
        elif loai == "vao" and ten:
            if hien is not None or ten in cua_so: loi("cua-so-chong", tag)
            s.update(hien=ten, pha="ca", pid_vao=pid, sinh=set())
            cua_so.append(ten)
        elif loai == "ra" and ten:
            if hien != ten or s["pid_vao"] != pid: loi("cua-so-lech", tag)
            if s["sinh"] - xong: loi("con-song-qua-cua-so", f"{tag}:{len(s['sinh'] - xong)}")
            s.update(hien=None, pha="ngoai_ca", pid_vao=None, sinh=set())
        elif loai in ("ghi", "doc") and ten and hien is not None: kenh.append((hien, loai, ten, pid))
        else: loi("moc-la", tag)
    def goi_duong(pid, p, ten, vc, so, raw):
        tag, hong, co = f"d{s['dong']}:{pid}:{ten}", so is None or so < 0, " ".join(x for x, q, _ in vc if not q)
        if any(pi >= len(vc) or not vc[pi][1] for _, pi in VI_TRI[ten]): return loi("doi-so-la", tag)
        if any(vc[pi][2] for _, pi in VI_TRI[ten]):
            if ten in MO and not hong: dat_fd(p, str(so), None, "O_CLOEXEC" in co)
            return loi("duong-bi-cat", tag)
        def giai_ds(di, pi):
            duong, dirfd = vc[pi][0], None if di is None else vc[di][0]
            if dirfd not in (None, "AT_FDCWD") and not duong.startswith("/") and fd_doi(p, dirfd): return duong, None
            return duong, _giai(p, duong, dirfd)
        ds = [giai_ds(di, pi) for di, pi in VI_TRI[ten]]
        if ten in META and ds[0][0].startswith(MOC): return moc(pid, ds[0][0], so)
        theo = ten not in KHONG_THEO and "NOFOLLOW" not in co
        if ten in MO:
            kieu = "vang" if hong else "meta" if ("O_PATH" in co or "O_DIRECTORY" in co) else "ghi" if ten == "creat" or any(c in co for c in GHI_CO) else "doc"
            th = ghi_sk(pid, kieu, ds[0][1], ten, theo)
            if th and not hong and "O_RDWR" in co: them(pid, "doc", posixpath.normpath(ds[0][1]), th, ten)
            if not hong: dat_fd(p, str(so), th, "O_CLOEXEC" in co)
        elif ten in META:
            th = ghi_sk(pid, "vang" if hong else "meta", ds[0][1], ten, theo)
            if th is not None and ten.startswith("readlink"):
                bi = 2 if ten == "readlinkat" else 1
                if not hong and (bi >= len(vc) or not vc[bi][1] or vc[bi][2]): loi("duong-bi-cat" if bi < len(vc) and vc[bi][1] else "doi-so-la", tag)
                elif (th in sl) == hong or (not hong and vc[bi][0] != sl[th]): loi("symlink-lech" if th in sl else "symlink-ngoai-manifest", tag)
        elif ten in ("execve", "execveat", "chdir"):
            th = ghi_sk(pid, "vang" if hong else "meta" if ten == "chdir" else "thuc_thi", ds[0][1], ten)
            if not hong:   # execve tách bảng fd khi dùng chung CLONE_FILES và đóng fd CLOEXEC
                if ten == "chdir": p["cwd"][0] = th
                else:
                    cf = p["cf"]
                    p["fd"], p["ce"], p["fg"], p["cf"] = {k: None if ("*" in cf or k in cf) else v for k, v in p["fd"].items() if k not in p["ce"] or "*" in cf or k in cf}, set(), dict(p["fg"]), {}
        else:
            ths = [ghi_sk(pid, "vang" if hong else "ghi", d, ten, theo) for _, d in ds]
            for t in (t for t in ths if t and not hong and ten in DOI_CAY):
                if any(duoi(x, t) for x in moc_sl): loi("symlink-doi", tag)
                for q in tt.values():   # vô hiệu cwd/fd dưới đường bị đổi tên hoặc xoá
                    q["cwd"][0] = None if q["cwd"][0] and duoi(q["cwd"][0], t) else q["cwd"][0]
                    for k, fp in list(q["fd"].items()):
                        if fp and fp != ANON and duoi(fp, t): dat_fd(q, k, None)
            if not hong and ten.startswith(("symlink", "link")): loi("symlink-moi" if ten.startswith("symlink") else "alias-inode-moi", tag)
    def goi_fd(pid, p, ten, vc, so, raw):
        doc = "liet_ke" if ten.startswith("getdents") else "meta" if ten.startswith(("fstat", "fgetx", "flistx")) else "doc"
        for bang, kieu in ((FD_VAO, doc), (FD_RA, "ghi")):
            if ten not in bang: continue
            so_fd = vc[bang[ten]][0] if bang[ten] < len(vc) else None
            doi, duong = fd_doi(p, so_fd), p["fd"].get(so_fd)
            if (ten == "mmap" and so_fd == "-1") or (not doi and duong == ANON): continue
            if doi or (duong is None and (so is None or so >= 0)):
                loi("fd-khong-ro", f"d{s['dong']}:{pid}:{ten}({so_fd if so_fd and so_fd.isdigit() else '?'})")
            elif duong is not None:
                them(pid, kieu, duong, duong, ten)
                if ten == "mmap" and "MAP_SHARED" in raw and "PROT_WRITE" in raw: them(pid, "ghi", duong, duong, ten)
    def goi_khac(pid, p, ten, vc, so, raw):
        tag, hong, co = f"d{s['dong']}:{pid}:{ten}", so is None or so < 0, " ".join(x for x, q, _ in vc if not q)
        def mat_fd(f):
            dat_fd(p, f, None, False)
            return loi("fd-khong-ro", tag)
        def dat_anon(f, bat):
            if p["fd"].get(f) not in (None, ANON): return mat_fd(f)
            dat_fd(p, f, ANON, bat)
        if ten in KHONG_HO_TRO: loi("goi-khong-ho-tro", tag)
        elif ten == "close": dat_fd(p, vc[0][0], _XOA, False)
        elif (ten in ("dup", "dup2", "dup3") or (ten == "fcntl" and "F_DUPFD" in co)) and not hong:
            ns, os_ = str(so), vc[0][0]
            same = ten == "dup2" and os_ == ns
            doi = fd_doi(p, os_) or (not same and s["tu"] is not None and p["fg"].get(ns, 0) > s["tu"])
            dat_fd(p, ns, None if doi else p["fd"].get(os_), None if same else ten in ("dup3", "fcntl") and "CLOEXEC" in co, not same or doi)
            if p["fd"][ns] is None: loi("fd-khong-ro", tag)
        elif ten == "fcntl" and "F_SETFD" in co and not hong:
            fd_s, fl = vc[0][0], vc[2][0] if len(vc) > 2 else ""
            if fd_doi(p, fd_s): mat_fd(fd_s)
            elif "FD_CLOEXEC" in fl or fl in ("1", "0x1"): p["ce"].add(fd_s)
            elif fl in ("0", "0x0"): p["ce"].discard(fd_s)
            elif fd_s in p["fd"]: dat_fd(p, fd_s, None, False)
        elif ten == "ioctl" and not hong and len(vc) > 1 and vc[1][0] in ("FIOCLEX", "FIONCLEX"):
            if fd_doi(p, vc[0][0]): mat_fd(vc[0][0])
            else: dat_ce(p, vc[0][0], vc[1][0] == "FIOCLEX")
        elif ten in FD_MOI and not hong: dat_anon(str(so), "CLOEXEC" in co or ten == "pidfd_open")
        elif ten in FD_CAP and not hong:
            ai = FD_CAP[ten]
            if ai < len(vc) and re.fullmatch(r'\[\s*\d+\s*,\s*\d+\s*\]', vc[ai][0]):
                for f in re.findall(r'\d+', vc[ai][0]): dat_anon(f, "CLOEXEC" in co)
            else: loi("fd-khong-ro", tag)
        elif ten not in FD_MOI and ten not in FD_CAP and ten not in BO_QUA and any(q for _, q, _ in vc):
            loi("duong-bi-cat" if any(q and c for _, q, c in vc) else "goi-khong-ho-tro", tag)
    dong = van_ban.split("\n")
    if van_ban and not van_ban.endswith("\n"): loi("dong-cuoi-cut", f"d{len(dong)}")
    for idx, tho in enumerate((d.rstrip("\r") for d in dong), 1):
        s["dong"], m = idx, _RE_TIEP.match(tho)
        if m and cho.get(m.group(1), ("",))[0] != m.group(2):
            loi("resumed-lech" if bo_cho(m.group(1)) else "resumed-mo-coi", f"d{idx}:{m.group(1)}:{m.group(2)}")
            continue
        muc = bo_cho(m.group(1)) if m else None
        tho, s["tu"] = (muc[1] + m.group(3), muc[2]) if muc else (tho, None)
        dau, thoat, m = _RE_DAU.match(tho), _RE_THOAT.match(tho), _RE_DONG.match(tho)
        if not tho.strip() or _RE_TIN_HIEU.match(tho): continue
        elif tho.endswith(DO_DANG) and dau:
            pid_d, ten_d, p_d = dau.group(1), dau.group(2), tien_trinh(dau.group(1))
            if pid_d in cho:
                loi("unfinished-chong", f"d{idx}:{pid_d}")
                bo_cho(pid_d)
            k_d = dich_dup(ten_d, tho[dau.end():-len(DO_DANG)].strip()) if ten_d in ("dup2", "dup3") else None
            if k_d is not None: p_d["cf"][k_d] = p_d["cf"].get(k_d, 0) + 1
            cho[pid_d] = (ten_d, tho[:-len(DO_DANG)], s["seq"], (p_d["cf"], k_d) if k_d is not None else None)
        elif thoat:
            tien_trinh(thoat.group(1))
            if (bo_cho(thoat.group(1)) or ("exit",))[0] not in ("exit", "exit_group"): loi("goi-do-dang-khi-thoat", f"d{idx}:{thoat.group(1)}")
            xong.add(thoat.group(1))
        elif not m: loi("dong-la", f"d{idx}")
        else:
            pid, ten, raw, kq = m.groups()
            so = None if kq == "?" else int(kq, 16) if kq.startswith("0x") else int(kq, 10)
            p = tien_trinh(pid)
            if not s["dau"] and not (pid == s["goc"] and ten == "execve" and so == 0): loi("trace-khong-tu-dau", f"d{idx}:{pid}:{ten}")
            s["dau"] = True
            try:
                (sinh_con if ten in SINH else goi_duong if ten in VI_TRI else goi_fd if ten in FD_VAO or ten in FD_RA
                 else goi_khac)(pid, p, ten, _tach_doi_so_cat(raw), so, raw)
            except (IndexError, ValueError, UnicodeError) as ex:
                loi("dong-khong-doc-duoc", f"d{idx}:{pid}:{ten}:{type(ex).__name__}")
    bd.extend(("trace-cat-cuoi", f"{pid}:{v[0]}") for pid, v in sorted(cho.items()))
    tap = {"cua-so-chua-dong": {""} if s["hien"] else set(), "pid-chua-thoat": thay - xong, "con-khong-theo-doi": con - thay,
           "con-chua-xac-nhan": thay - con - {s["goc"]}, "trace-rong": set() if s["goc"] else {""},
           "thu-tu-ca-lech": {f"{len(cua_so)}/{len(ca)}"} if ca is not None and cua_so != list(ca) else set()}
    bd.extend((ly_do, x) for ly_do, xs in tap.items() for x in sorted(xs))
    return {"su_kien": sk, "cua_so": cua_so, "kenh": kenh, "bat_dinh": bd, "hop_le": not bd}

def _sl_thuc(duong):   # bảng symlink thật cho fixture; /proc/self/exe khai thẳng
    sl = {"/proc/self/exe": os.readlink("/proc/self/exe")} if os.path.lexists("/proc/self/exe") else {}
    for d in list(duong) + list(sl.values()):
        for _ in range(40):
            phan = (_that(d, sl)[0] or "").split("/")
            lk = next((t for t in ("/".join(phan[:i]) for i in range(2, len(phan) + 1)) if os.path.islink(t)), None)
            if lk is None: break
            sl[lk] = os.readlink(lk)
    return sl

# ---------------------------------------------------------------- tự kiểm
ChuaDo = type("ChuaDo", (Exception,), {"__doc__": "Ca không đo được trên máy này; không phải đạt."})
_CA, _FX_SL, _BA_CA = [], {"/k/lnk": "/k/data"}, ("X", "Y", "Z")
def _dam(dk, msg):
    if not dk: raise AssertionError(msg)
def _m(loai, ten, pid="100"):
    return f'{pid} newfstatat(AT_FDCWD, "{MOC}{loai}/{ten}", 0x7ffd, 0) = -1 ENOENT (No such file or directory)'

def _fx():
    return "\n".join([
        '100 execve("/usr/bin/py", ["py", "h.py"], 0x7ffd /* 3 vars */) = 0', _m("pha", "dung_cay"),
        '100 mkdir("tmp", 0777) = 0', _m("pha", "nap"), '100 openat(AT_FDCWD, "/k/ops/m.py", O_RDONLY|O_CLOEXEC) = 3',
        '100 mmap(NULL, 4096, PROT_READ, MAP_PRIVATE, 3, 0) = 0x7f0000', '100 close(3) = 0', _m("vao", "X"),
        '100 openat(AT_FDCWD, "tmp/T", O_WRONLY|O_CREAT|O_TRUNC|O_CLOEXEC, 0644) = 3', '100 write(3, "v", 1) = 1',
        '100 close(3) = 0', _m("ra", "X"), _m("vao", "Y"), '100 openat(AT_FDCWD, "/k/tmp/T", O_RDONLY) = 3',
        '100 clone(child_stack=NULL, flags=CLONE_CHILD_SETTID|SIGCHLD <unfinished ...>', '101 dup(3) = 4',
        '101 close(3) = 0', '101 read(4, "v", 1) = 1', _m("ghi", "V", "101"), '101 exit_group(0) = ?',
        '101 +++ exited with 0 +++', '100 <... clone resumed>, child_tidptr=0x7f) = 101',
        '100 wait4(101, NULL, 0, NULL) = 101', '100 --- SIGCHLD {si_signo=SIGCHLD, si_pid=101} ---',
        '100 readlink("/k/lnk", "/k/data", 64) = 7', '100 openat(AT_FDCWD, "/k/lnk/f", O_RDONLY) = 4', '100 close(4) = 0',
        _m("ra", "Y"), _m("vao", "Z"), _m("doc", "V"), '100 chdir("/k/lnk") = 0',
        '100 openat(AT_FDCWD, ".", O_RDONLY|O_DIRECTORY) = 5', '100 getdents64(5, 0x55 /* 3 entries */, 32768) = 72',
        '100 openat(5, "g", O_RDONLY) = 6', '100 newfstatat(AT_FDCWD, "/k/ops/x.py", {st_mode=S_IFREG|0644, st_size=1, ...}, 0) = 0',
        '100 openat(AT_FDCWD, "/k/khong_co", O_RDONLY) = -1 ENOENT (No such file or directory)',
        _m("ra", "Z"), '100 exit_group(0) = ?', '100 +++ exited with 0 +++']) + "\n"

def _mong():   # pha ca pid kiểu logic thật ('-' là ngoài ca)
    return [tuple(None if x == "-" else x for x in d.split()) for d in (
        "khoi_dong - 100 thuc_thi /usr/bin/py /usr/bin/py | dung_cay - 100 ghi /k/tmp /k/tmp | "
        "nap - 100 doc /k/ops/m.py /k/ops/m.py | nap - 100 doc /k/ops/m.py /k/ops/m.py | ca X 100 ghi /k/tmp/T /k/tmp/T | "
        "ca X 100 ghi /k/tmp/T /k/tmp/T | ca Y 100 doc /k/tmp/T /k/tmp/T | ca Y 101 doc /k/tmp/T /k/tmp/T | "
        "ca Y 100 meta /k/lnk /k/lnk | ca Y 100 meta /k/lnk /k/lnk | ca Y 100 doc /k/lnk/f /k/data/f | "
        "ca Z 100 meta /k/lnk /k/lnk | ca Z 100 meta /k/lnk /k/data | ca Z 100 meta /k/data /k/data | "
        "ca Z 100 liet_ke /k/data /k/data | ca Z 100 doc /k/data/g /k/data/g | "
        "ca Z 100 meta /k/ops/x.py /k/ops/x.py | ca Z 100 vang /k/khong_co /k/khong_co").split("|") if d.strip()]

def r00_doi_so_va_symlink():
    v = _tach_doi_so(r'AT_FDCWD, "/a,b\"c", {y="q,r"}, [3, 4], "\303\241"..., 0')
    _dam(v == [("AT_FDCWD", False), ('/a,b"c', True), ('{y="q,r"}', False), ("[3, 4]", False), ("á...", True), ("0", False)], v)
    sl = {"/a/l": "../b", "/a/v": "/a/v"}
    kq = (_that("/a/l/x", sl), _that("/a/l/../y", sl)[0], _that("/a/l", sl, False), _that("/a/v", sl)[0])
    _dam(kq == (("/b/x", ["/a/l"]), "/y", ("/a/l", []), None), f"symlink tương đối, '..', nofollow, vòng: {kq}")

def r01_trace():
    kq = _doc_trace(_fx(), _FX_SL, "/k", ca=_BA_CA)
    sk, mong = [e[:6] for e in kq["su_kien"]], _mong()
    _dam(kq["bat_dinh"] == [], kq["bat_dinh"])
    lech = [(i, a, b) for i, (a, b) in enumerate(zip(sk, mong)) if a != b]
    _dam(not lech and len(sk) == len(mong), lech[:2] or f"{len(sk)} ≠ {len(mong)} sự kiện")
    _dam(kq["kenh"] == [("Y", "ghi", "V", "101"), ("Z", "doc", "V", "100")], kq["kenh"])

_thay = lambda cu, moi: lambda t: t.replace(cu, moi, 1) if t.count(cu) == 1 else t
def _phan_chung(ten, doi, ly_do, ca=_BA_CA):
    def fn():
        moi = doi(_fx())
        _dam(moi != _fx() or ca != _BA_CA, "phản chứng không đổi đầu vào")
        kq = _doc_trace(moi, _FX_SL, "/k", ca=ca)
        ly, sk = [r for r, _ in kq["bat_dinh"]], [e[:6] for e in kq["su_kien"]]
        _dam(ly_do in ly if ly_do else not ly and sk != _mong(), f"phải {ly_do or 'đỏ khi so sự kiện'}: {ly[:4]}")
    fn.__name__ = "r01_trace_" + ten
    _CA.append(fn)

_CUOI, _THOAT_CON, _RA_Y = "100 exit_group(0) = ?\n", "101 exit_group(0) = ?\n101 +++ exited with 0 +++\n", _m("ra", "Y")
for _pc in (
    ("bo_con", lambda t: re.sub(r"(?m)^101 .*\n", "", t), "con-khong-theo-doi"), ("cat_dong_cuoi", lambda t: t[:t.rstrip("\n").rfind("\n") + 1], "pid-chua-thoat"),
    ("cat_giua_dong", lambda t: t[:-12], "dong-cuoi-cut"), ("thay_dich_symlink", _thay('"/k/lnk", "/k/data", 64)', '"/k/lnk", "/k/khac", 64)'), "symlink-lech"),
    ("xoa_symlink", _thay(_CUOI, '100 unlink("/k/lnk") = 0\n' + _CUOI), "symlink-doi"), ("thieu_moc_vao", _thay(_m("vao", "Y") + "\n", ""), "cua-so-lech"),
    ("moc_ton_tai", _thay('vao/X", 0x7ffd, 0) = -1 ENOENT (No such file or directory)', 'vao/X", 0x7ffd, 0) = 0'), "moc-ton-tai"),
    ("ghep_sai_resumed", _thay("<... clone resumed>", "<... wait4 resumed>"), "resumed-lech"),
    ("resumed_mo_coi", _thay('101 read(4, "v", 1) = 1', '101 <... read resumed>"v", 1) = 1'), "resumed-mo-coi"),
    ("bo_dup", _thay("101 dup(3) = 4\n", ""), "fd-khong-ro"), ("doc_fd_da_dong", _thay('101 read(4, "v"', '101 read(3, "v"'), "fd-khong-ro"),
    ("dirfd_khong_ro", _thay('openat(5, "g"', 'openat(9, "g"'), "duong-khong-giai"), ("pid_con_lech", lambda t: t.replace("\n101 ", "\n102 "), "con-lech"),
    ("con_song_qua_cua_so", lambda t: _thay(_RA_Y, _RA_Y + "\n" + _THOAT_CON[:-1])(_thay(_THOAT_CON, "")(t)), "con-song-qua-cua-so"),
    ("thieu_execve_dau", lambda t: t.split("\n", 1)[1], "trace-khong-tu-dau"), ("mat_metadata", lambda t: re.sub(r"(?m)^.*/k/ops/x\.py.*\n", "", t), None),
    ("doi_doc_thanh_ghi", _thay('"/k/tmp/T", O_RDONLY) = 3', '"/k/tmp/T", O_RDWR) = 3'), None), ("bo_moc_nap", _thay(_m("pha", "nap") + "\n", ""), None)):
    _phan_chung(*_pc)
_phan_chung("thu_tu_ca", lambda t: t, "thu-tu-ca-lech", ca=("X", "Z", "Y"))

def r02_hoi_quy():
    """Hồi quy F1–F7: đường cắt, fd/CLOEXEC/CLONE_FILES, unfinished fd đổi, vector fd, không rò từ syscall lạ."""
    ra_z, cn, fx, g = _m("ra", "Z"), "FIXTURE_CANARY", _fx(), "/k/data/g"
    mv, r6 = '100 rename("/k/data/sub", "/k/data/moved") = 0', '100 read(6, "a", 1) = 1'
    o7, ex = '100 openat(AT_FDCWD, "/k/old", O_RDONLY', '100 execve("/k/tool", ["tool"], 0x1) = 0\n'
    r7, w7 = '100 read(7, "a", 1) = 1', '100 write(7, "a", 1) = 1'
    fc, a7 = '100 openat(AT_FDCWD, "/k/fifo", O_RDWR|O_CLOEXEC) = 7\n', '100 close(7) = 0\n100 openat(AT_FDCWD, "/k/after", O_WRONLY|O_CREAT|O_CLOEXEC, 0777) = 7\n'
    kd, ko = '100 openat(AT_FDCWD, "/k/data", O_RDONLY|O_DIRECTORY) = 7\n', '100 openat(AT_FDCWD, "/k/other", O_RDONLY|O_DIRECTORY) = '
    sh = '100 clone(child_stack=NULL, flags=CLONE_FILES|SIGCHLD) = 102\n102 execve("/k/tool", ["t"], 0x1) = 0\n102 close(6) = 0\n102 openat(AT_FDCWD, "/k/other", O_RDONLY) = 6\n102 +++ exited with 0 +++\n' + r6
    rf = '100 dup2(6, 7) = 7\n100 close(6) = 0\n100 openat(AT_FDCWD, "/k/other", O_RDONLY) = 6\n100 read(7, "a", 1) = 1'
    th = lambda pre, mid, post, co="CLONE_FILES|": f'{pre}100 clone3({{flags=CLONE_VM|{co}CLONE_THREAD}}, 88) = 102\n{mid}{post}102 +++ exited with 0 +++'
    def thu(doi, goi=(), bd=None):
        moi = doi(fx)
        _dam(moi != fx, "phản chứng hồi quy không đổi đầu vào")
        r = _doc_trace(moi, _FX_SL, "/k", ca=_BA_CA, bi_danh=bd)
        return r, [e[0] for e in r["bat_dinh"]], [(e.pid, e.kieu, e.that) for e in r["su_kien"] if e.goi in goi and e.ca == "Z"]
    t_z = lambda d, goi=(), bd=None: thu(_thay(ra_z, d + "\n" + ra_z), goi, bd)
    for d, goi, ev in (('100 openat(AT_FDCWD, "/k/file...", O_RDONLY) = 7', ("openat",), ("100", "doc", "/k/file...")), ('100 write(1, "hello"..., 99) = 99', (), None), (mv, (), None), (sh, ("read",), ("100", "doc", g)),
                       ('100 dup2(6, 6) = 6\n' + r6, ("read",), ("100", "doc", g)), (rf, ("read",), ("100", "doc", g)),
                       ('100 preadv2(6, [{iov_base="a", iov_len=1}], 1, 0, 0) = 1', ("preadv2",), ("100", "doc", g)), ('100 pwritev2(6, [{iov_base="a", iov_len=1}], 1, 0, 0) = 1', ("pwritev2",), ("100", "ghi", g)),
                       ('100 uname({sysname="Linux", nodename="h"}) = 0', (), None), (f'{o7}) = 7\n{ex}{r7}', ("read",), ("100", "doc", "/k/old")),
                       (f'{o7}|O_CLOEXEC) = 7\n100 execve("/k/no", ["n"], 0x1) = -1 ENOENT\n{r7}', ("read",), ("100", "doc", "/k/old")),
                       (f'{o7}|O_CLOEXEC) = 7\n100 dup(7) = 8\n{ex}100 read(8, "a", 1) = 1', ("read",), ("100", "doc", "/k/old")),
                       (f'{o7}|O_CLOEXEC) = 7\n100 fcntl(7, F_SETFD, 0) = 0\n{ex}{r7}', ("read",), ("100", "doc", "/k/old")),
                       (th(fc + '100 dup(7) = 8\n', f'102 read(7,{DO_DANG}\n{a7}100 write(8, "a", 1) = 1\n', '102 <... read resumed>"a", 1) = 1\n', ""), ("read",), ("102", "doc", "/k/fifo")),
                       (th(fc + '100 dup(7) = 8\n', f'102 read(7,{DO_DANG}\n100 openat(AT_FDCWD, "/k/after", O_RDONLY) = 9\n100 close(9) = 0\n100 write(8, "a", 1) = 1\n', '102 <... read resumed>"a", 1) = 1\n'), ("read",), ("102", "doc", "/k/fifo")),
                       (th(kd, f'102 openat(7, "g", O_RDONLY{DO_DANG}\n{ko}9\n100 close(9) = 0\n', '102 <... openat resumed>) = 8\n'), ("openat",), ("102", "doc", g))):
        r, ly, sk = t_z(d, goi)
        _dam(r["hop_le"] and (ev is None or (sk and sk[-1] == ev)), f"dương tính: {d[:32]} {ly} {sk}")
    for d in (f'{o7}|O_CLOEXEC) = 7\n{ex}100 memfd_create("{cn}", 0) = 7\n{w7}',
              f'{o7}|O_CLOEXEC) = 7\n{ex}100 pipe2([7, 8], O_CLOEXEC) = 0\n100 close(8) = 0\n100 read(7, "", 1) = 0'):
        r, ly, _ = t_z(d)
        _dam(r["hop_le"] and cn not in repr(r) and not any(e.that == "/k/old" and e.goi in ("read", "write") for e in r["su_kien"]), f"F5: {ly}")
    r, ly, sk = t_z(r6, ("read",), {g: "inode:3"})
    _dam(r["hop_le"] and sk == [("100", "doc", "inode:3")], f"alias: {ly} {sk}")
    for d, mong in (('100 openat(AT_FDCWD, "/k/file"..., O_RDONLY) = 7', "duong-bi-cat"), ('100 rename("/k/in", "/k/file"...) = 0', "duong-bi-cat"), ('100 foo("/k/file"...) = 0', "duong-bi-cat"),
                    ('100 newfstatat(AT_FDCWD, "/__g5moc__/vao/X"..., 0x7ffd, 0) = -1 ENOENT', "duong-bi-cat"),
                    ('100 readlink("/k/lnk", "/k/da"..., 64) = 7', "duong-bi-cat"),
                    (f'100 openat(5, "sub", O_RDONLY|O_DIRECTORY) = 7\n{mv}\n100 openat(7, "foo", O_RDONLY) = 8', "duong-khong-giai"),
                    (f'100 chdir("/k/data/sub") = 0\n{mv}\n100 openat(AT_FDCWD, "foo", O_RDONLY) = 8', "duong-khong-giai"),
                    ('100 preadv2(9, [{iov_base="a", iov_len=1}], 1, 0, 0) = 1', "fd-khong-ro"), ('100 close_range(3, 10, 0) = 0', "goi-khong-ho-tro"),
                    (f'{o7}) = 7\n100 memfd_create("{cn}", 0) = 7\n{w7}', "fd-khong-ro"),
                    (f'{o7}) = 7\n100 pipe2([7, 8], 0) = 0\n{r7}', "fd-khong-ro"),
                    (f'{o7}|O_CLOEXEC) = 7\n{ex}{r7}', "fd-khong-ro"),
                    (f'{o7}) = 7\n100 fcntl(7, F_SETFD, FD_CLOEXEC) = 0\n{ex}{r7}', "fd-khong-ro"),
                    (f'{o7}|O_CLOEXEC) = 7\n100 dup2(7, 7) = 7\n{ex}{r7}', "fd-khong-ro"),
                    (f'{o7}) = 7\n100 dup3(7, 8, O_CLOEXEC) = 8\n{ex}100 read(8, "a", 1) = 1', "fd-khong-ro"),
                    (f'100 mq_timedsend(-1, "{cn}", 14, 0, NULL) = -1 EBADF (Bad file descriptor)', "goi-khong-ho-tro"), (f'100 keyctl(1, "{cn}", 0) = 0', "goi-khong-ho-tro"),
                    (th(fc + '100 dup(7) = 8\n', f'102 read(7,{DO_DANG}\n{a7}100 write(8, "a", 1) = 1\n', '102 <... read resumed>"a", 1) = 1\n'), "fd-khong-ro"),
                    (th(fc, f'102 write(7,{DO_DANG}\n{a7}', '102 <... write resumed>"a", 1) = 1\n'), "fd-khong-ro"),
                    (th(kd, f'102 openat(7, "g", O_RDONLY{DO_DANG}\n100 close(7) = 0\n{ko}7\n', '102 <... openat resumed>) = 9\n'), "duong-khong-giai"),
                    (th('100 memfd_create("x", 0) = 7\n', f'102 read(7,{DO_DANG}\n{a7}', '102 <... read resumed>"a", 1) = 1\n'), "fd-khong-ro"),
                    (th(fc, f'102 dup(7{DO_DANG}\n{a7}', '102 <... dup resumed>) = 9\n102 read(9, "a", 1) = 1\n'), "fd-khong-ro")):
        r, ly, _ = t_z(d)
        bad = any((e.that == "/k/old" and e.goi in ("read", "write")) or (e.pid == "102" and e.that in ("/k/after", "/k/other/g")) for e in r["su_kien"])
        _dam(not r["hop_le"] and mong in ly and cn not in repr(r) and not bad, f"phản chứng {mong}: {d[:32]} {ly}")
    for doi, mong in ((lambda t: t + f'100 junk("{cn}")', "dong-cuoi-cut"), (_thay('101 read(4, "v", 1) = 1', f'101 <... read resumed>"{cn}", 1) = 1'), "resumed-mo-coi"),
                      (_thay('"/k/lnk", "/k/data", 64)', f'"/k/lnk", "{cn}", 64)'), "symlink-lech"), (lambda t: f'100 openat(AT_FDCWD, "{cn}", O_RDONLY) = 3\n' + t, "trace-khong-tu-dau"),
                      (_thay(ra_z, f'100 newfstatat(AT_FDCWD, "/__g5moc__/vao/{cn}", 0x7ffd, 0) = 0\n' + ra_z), "moc-ton-tai"), (_thay(ra_z, f'100 openat(AT_FDCWD, "{cn}\\x", O_RDONLY) = 3\n' + ra_z), "dong-khong-doc-duoc")):
        r, ly, _ = thu(doi)
        _dam(not r["hop_le"] and mong in ly and cn not in repr(r["bat_dinh"]), f"F4 {mong}: {r['bat_dinh']}")
    def f9(p, c, op, co="CLONE_FILES|", s=False):
        t = 9 if "9" in c else 7
        return th(p, f'100 {c}) = {t}\n102 {op}\n' if s else f'100 {c}{DO_DANG}\n102 {op}\n100 <... {c[:4]} resumed>) = {t}\n', "", co)
    for ten, arg in (("dup2", ""), ("dup3", ", O_CLOEXEC")):
        for goi, op, kieu, suf, mb, mo in (("read", 'read(7, "a", 1) = 1', "doc", "", "O_WRONLY", "O_RDONLY"),
                                           ("write", 'write(7, "a", 1) = 1', "ghi", "", "O_RDONLY", "O_WRONLY"),
                                           ("openat", 'openat(7, "x", O_RDONLY) = 10', "doc", "/x", "O_RDONLY|O_DIRECTORY", "O_RDONLY|O_DIRECTORY")):
            pb = f'100 openat(AT_FDCWD, "/k/old", {mb}) = 7\n100 openat(AT_FDCWD, "/k/new", {mo}) = 8\n'
            po = pb.replace(mb, mo)
            r, ly, _ = t_z(f9(pb, f'{ten}(8, 7{arg}', op), (goi,))
            _dam(not r["hop_le"] and ("duong-khong-giai" if goi == "openat" else "fd-khong-ro") in ly and not any(e.pid == "102" and e.that.startswith(("/k/old", "/k/new")) for e in r["su_kien"]), f"F9 {ten} {goi}: {ly}")
            for co, fd_t, sau, dich in (("", 7, False, "old"), ("CLONE_FILES|", 9, False, "old"), ("CLONE_FILES|", 7, True, "new")):
                r, ly, sk = t_z(f9(po, f'{ten}(8, {fd_t}{arg}', op, co, sau), (goi,))
                _dam(r["hop_le"] and sk and sk[-1] == ("102", kieu, f"/k/{dich}{suf}"), f"F9 {ten} {goi}: {ly}")
    p_r = '100 openat(AT_FDCWD, "/k/old", O_RDONLY) = 7\n100 openat(AT_FDCWD, "/k/new", O_RDONLY) = 8\n'
    for bad in ('dup2(8,', 'dup2(8', 'dup3(8, 7', f'dup2(8, "{cn}"'):
        r, ly, _ = t_z(th(p_r, f'100 {bad}{DO_DANG}\n102 read(7, "a", 1) = 1\n100 <... {bad[:4]} resumed>) = 7\n', ""))
        _dam(not r["hop_le"] and "fd-khong-ro" in ly and cn not in repr(r) and not any(e.pid == "102" and e.that == "/k/old" for e in r["su_kien"]), f"F9 {bad}: {ly}")
    for ok in (f'100 dup2(7, 7{DO_DANG}\n102 read(7, "a", 1) = 1\n100 <... dup2 resumed>) = 7\n',
               f'100 dup2(8, 7{DO_DANG}\n100 <... dup2 resumed>) = -1 EBADF\n102 read(7, "a", 1) = 1\n',
               '100 dup3(8, 7, O_CLOEXEC) = -1 EINVAL\n102 read(7, "a", 1) = 1\n'):
        r, ly, sk = t_z(th(p_r, ok, ""), ("read",))
        _dam(r["hop_le"] and sk and sk[-1] == ("102", "doc", "/k/old"), f"F9 ok: {ly}")
_CA.append(r02_hoi_quy)

_FX_THUC = """import os
def moc(s):
    try: os.stat("/__g5moc__/" + s)
    except FileNotFoundError: pass
moc("pha/nap"); moc("vao/X"); open("T", "w").write("t"); moc("ra/X"); moc("vao/Y")
fd = os.open("T", os.O_RDONLY); pid = os.fork()
if pid == 0: os.read(fd, 1); f = open("V", "w"); f.write("v"); f.close(); moc("ghi/V"); os._exit(0)
os.waitpid(pid, 0); os.close(fd); moc("ra/Y"); moc("vao/Z"); moc("doc/V"); open("V").read(); moc("ra/Z")"""

def r01_thuc():
    """Linux thật: X ghi T, Y có con đọc T rồi ghi V, Z đọc V dưới strace -f."""
    strace = shutil.which("strace")
    if not sys.platform.startswith("linux") or not strace: raise ChuaDo("thiếu strace hoặc không phải Linux")
    exe, env = os.path.abspath(sys.executable), {k: os.environ[k] for k in ("PATH", "LD_LIBRARY_PATH") if k in os.environ}
    with tempfile.TemporaryDirectory(prefix="g5_p5a1_") as tmp:
        kb, log = os.path.join(tmp := os.path.realpath(tmp), "f.py"), os.path.join(tmp, "trace.txt")
        with open(kb, "w", encoding="utf-8") as f: f.write(_FX_THUC)
        r = subprocess.run([strace, "-f", "-q", "-s", "4096", "-o", log, exe, "-I", "-B", kb], cwd=tmp, env={**env, "LC_ALL": "C"}, capture_output=True, timeout=120)
        _dam(r.returncode == 0, f"strace rc={r.returncode}: {r.stderr[-300:]!r}")
        with open(log, encoding="ascii", errors="surrogateescape") as f: van_ban = f.read()
    sl, goc, T, V = _sl_thuc([exe]), van_ban.split(None, 1)[0], tmp + "/T", tmp + "/V"
    kq = _doc_trace(van_ban, sl, tmp, ca=_BA_CA)
    _dam(kq["hop_le"], f"bất định: {kq['bat_dinh'][:6]} (symlink đã khai: {sl})")
    con = sorted({e.pid for e in kq["su_kien"]} - {goc})
    _dam(len(con) == 1, f"phải đúng một tiến trình con: {con}")
    sk = {(e.ca, e.pid, e.kieu, e.that) for e in kq["su_kien"]}
    _dam({("X", goc, "ghi", T), ("Y", con[0], "doc", T), ("Y", con[0], "ghi", V), ("Z", goc, "doc", V)} <= sk, f"thiếu sự kiện: {sk}")
    _dam(all(e.ca == "Y" for e in kq["su_kien"] if e.pid == con[0]), "sự kiện của con ra ngoài cửa sổ Y")
    _dam(kq["kenh"] == [("Y", "ghi", "V", con[0]), ("Z", "doc", "V", goc)], kq["kenh"])
    dau, cuoi = van_ban.rstrip("\n").rsplit("\n", 1)
    _dam(_RE_THOAT.match(cuoi) and cuoi.split()[0] == goc, f"dòng cuối không phải thoát của PID gốc: {cuoi!r}")
    _dam(("pid-chua-thoat", goc) in _doc_trace(dau + "\n", sl, tmp, ca=_BA_CA)["bat_dinh"], "xoá dòng thoát cuối không bị phát hiện")

def main(argv=None):
    getattr(sys.stdout, "reconfigure", lambda **_: None)(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="P5a1: đọc trace strace -f của G5 (ngoại tuyến).")
    ap.add_argument("--selftest", action="store_true", help="chạy tự kiểm")
    ap.add_argument("--doi-thuc", action="store_true", help="ca chưa đo (thiếu strace/Linux) tính là đỏ")
    a = ap.parse_args(argv)
    if not a.selftest:
        ap.print_usage(sys.stderr)
        return 2
    dem, cac_ca = {"ĐẠT": 0, "ĐỎ": 0, "CHƯA ĐO": 0}, [r00_doi_so_va_symlink, r01_trace] + _CA + [r01_thuc]
    for fn in cac_ca:
        kq, ghi_chu = "ĐẠT", ""
        try:
            fn()
        except ChuaDo as ex:
            kq, ghi_chu = "CHƯA ĐO", str(ex)
        except Exception as ex:   # noqa: BLE001 — mọi lỗi của một ca đều là ĐỎ của ca đó
            kq, ghi_chu = "ĐỎ", f"{type(ex).__name__} {str(ex)[:300]}"
        dem[kq] += 1
        print(f"{kq:<8}", fn.__name__, ghi_chu)
    print(f"P5A1_SELFTEST: {dem['ĐẠT']}/{len(cac_ca)} đạt, đỏ={dem['ĐỎ']}, chưa_đo={dem['CHƯA ĐO']}")
    return 0 if not dem["ĐỎ"] and not (a.doi_thuc and dem["CHƯA ĐO"]) else 1

if __name__ == "__main__": sys.exit(main())

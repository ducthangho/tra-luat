#!/usr/bin/env python3
"""P5a1 (#2031): đọc trace `strace -f` văn bản của G5 và kiểm cửa sổ từng ca (ngoại tuyến; không dựng bản đồ P5a2).
Mốc stat() đường canh `/__g5moc__/<loai>/<ten>`: pha/dung_cay, pha/nap, vao/<ca>, ra/<ca>, ghi/<kenh>, doc/<kenh>. CLI: --selftest [--doi-thuc]."""
import argparse, codecs, contextlib, hashlib, io, json, math, os, posixpath, re, shutil, subprocess, sys, tempfile
from collections import namedtuple
from pathlib import Path

MOC, ANON, DO_DANG, PHA, _XOA = "/__g5moc__/", "<anon>", " <unfinished ...>", ("khoi_dong", "dung_cay", "nap"), object()
SCHEMA = "p5_map.v1"
THANH_PHAN = ("manifest", "bang_chung", "thu_tu", "canh_tep", "canh_ca", "bao_dong", "nhom", "canh_bao_thu",
              "phu_thuoc_chung", "doi_chieu_atime", "bat_dinh", "anh_xa", "phi_quan_sat", "hop_le")
DOC_KIEU = {"doc", "meta", "vang", "thuc_thi", "liet_ke", "khong_ro"}
GHI_KIEU = {"ghi", "khong_ro"}
MOUNTS_ATIME = {"noatime", "relatime", "strictatime"}
KHOA_GOI = {"schema", "thanh_phan", "bam", "bam_goi"}
_KHONG_CO, _CACHE_HOP, _KHOA_BC = object(), {"lanh", "am"}, {"luot", "phi_quan_sat"}
_RE_HEX40, _RE_HEX64 = re.compile(r"^[0-9a-f]{40}$"), re.compile(r"^[0-9a-f]{64}$")
_RE_CHUOI_AN, _RE_CMT = re.compile(r'"(?:[^"\\]|\\.)*"'), re.compile(r"\s*/\*.*?\*/")
_KHOA_DONG_BO = ("H", "tree", "nguon", "so_manh", "sha256_test", "van_tay_kiem_ke", "lenh", "goc_trace", "cwd_goc", "phien_ban")
_KHOA_NGUON = {"ci_yml_blob": _RE_HEX40, "harness_sha": _RE_HEX64}
_KHOA_PHI = {"a_s", "a2_s"}
_KHOA_MAN = {"ca", "dot_bien", "symlink", *_KHOA_DONG_BO}
_KHOA_LUOT = {"ten", "ma_luot", "thu_tu", "trace", "atime", "co_lap", "cache", "khoa", *_KHOA_DONG_BO}
_KHOA_ATIME = {"ma_luot", "mount", "cung_mount", "doi_chung", "tep", "khoa", *_KHOA_DONG_BO}
_KHOA_NEO = {"bam_manifest", "bam_bang_chung", "bam_phi_quan_sat", "bam_canh_them"}
_GOC_KHO = Path(__file__).resolve().parents[1]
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

# ---------------------------------------------------------------- bản đồ P5a2 (p5_map.v1)
def _chuan(obj): return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
def _bam(obj): return hashlib.sha256(obj if isinstance(obj, bytes) else _chuan(obj)).hexdigest()
def _trong(p, goc): p, goc = Path(p).resolve(), Path(goc).resolve(); return p == goc or goc in p.parents
def _doc_json(p): return json.loads(Path(p).read_text(encoding="utf-8"))
def _duoi(p, x): return p == x or p.startswith("/" if x == "/" else x + "/")
def _cham_tap(a_tap, kieu, b_tap):
    return bool(a_tap & b_tap) or any(x.startswith("/") and y.startswith("/") and (_duoi(y, x) or (kieu in ("liet_ke", "vang", "khong_ro") and _duoi(x, y))) for x in b_tap for y in a_tap)
def _la_so(v): return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
def _la_chuoi(v): return isinstance(v, str) and bool(v.strip())
def _la_hex(rx): return lambda v: isinstance(v, str) and bool(rx.fullmatch(v))
def _la_duong(v): return _la_chuoi(v) and v.startswith("/")
def _bang_kieu(a, b):
    return type(a) is type(b) and (a.keys() == b.keys() and all(_bang_kieu(a[k], b[k]) for k in a) if isinstance(a, dict) else len(a) == len(b) and all(_bang_kieu(x, y) for x, y in zip(a, b)) if isinstance(a, list) else a == b)
_CHECKS_DB = {**dict.fromkeys(("H", "tree"), _la_hex(_RE_HEX40)), **dict.fromkeys(("sha256_test", "van_tay_kiem_ke"), _la_hex(_RE_HEX64)),
              **dict.fromkeys(("goc_trace", "cwd_goc"), _la_duong), "lenh": _la_chuoi,
              "so_manh": lambda v: type(v) is int and v > 0, "phien_ban": lambda v: (type(v) is int and v == 1) or v == "1"}
def _loc_args(ten, raw):
    giu = {pi for _, pi in VI_TRI.get(ten, ())} | ({2 if ten == "readlinkat" else 1} if ten in ("readlink", "readlinkat") else set())
    phan, cur, sau = [], "", 0
    for manh in _RE_MANH.findall(raw):
        sau += (manh in "([{") - (manh in ")]}")
        if manh == "," and sau == 0: phan.append(cur); cur = ""
        else: cur += manh
    return ",".join(x if i in giu else _RE_CMT.sub("", _RE_CHUOI_AN.sub('""', x)) for i, x in enumerate(phan + [cur]))
def _loc_trace(van_ban):
    """Bỏ nội dung đệm/tham số riêng tư trong trace, giữ đường dẫn và tính bất định."""
    ra = []
    for d in (x.rstrip("\r") for x in van_ban.split("\n")):
        if not d.strip() or _RE_TIN_HIEU.match(d) or _RE_THOAT.match(d): ra.append(d)
        elif (m := _RE_TIEP.match(d)): ra.append(d[:m.start(3)] + _RE_CMT.sub("", _RE_CHUOI_AN.sub('""', m.group(3))))
        elif d.endswith(DO_DANG) and (dau := _RE_DAU.match(d)): ra.append(d[:dau.end()] + _loc_args(dau.group(2), d[dau.end():-len(DO_DANG)]) + DO_DANG)
        elif (m := _RE_DONG.match(d)): ra.append(d[:m.start(3)] + _loc_args(m.group(2), m.group(3)) + d[m.end(3):])
        else: ra.append("<dong-la>")
    return "\n".join(ra)
def _giai_duong_tap(duong, sl, bi_danh, th_ev=None, rev_bd=None):
    th, _ = _that(duong, sl) if isinstance(duong, str) and duong.startswith("/") else (None, ())
    tap = ({posixpath.normpath(duong), th} if th is not None else set()) | ({th_ev} if th_ev is not None else set()) | ({bi_danh[duong]} if duong in bi_danh else set())
    tap.update(bi_danh[k] for k in tuple(tap) if k in bi_danh)
    if rev_bd is None: rev_bd = {v: {k for k, x in bi_danh.items() if x == v} for v in set(bi_danh.values())}
    if rev_bd:
        for i in tuple(tap): tap.update(rev_bd.get(i, ()))
        for b in (duong, th):
            if isinstance(b, str) and b.startswith("/"):
                tap.update(a + b[len(kp):] for kp, vp in bi_danh.items() if kp.startswith("/") and _duoi(b, kp) for a in rev_bd.get(vp, ()) if a.startswith("/"))
    return th, tap
def _kiem_nguon_sach(d): return {k: d[k] for k, rx in _KHOA_NGUON.items() if isinstance(d.get(k), str) and rx.fullmatch(d[k])} if isinstance(d, dict) else None
def _kiem_man(man):
    if not isinstance(man, dict): return {}, [["manifest-khong-hop-le", ""]]
    bd = ([["khoa-ngoai-schema", "manifest"]] if set(man) - _KHOA_MAN - {"bi_danh"} else []) + [["manifest-thieu-khoa", k] for k in sorted(_KHOA_MAN) if k not in man]
    checks = {**_CHECKS_DB, "symlink": lambda d: isinstance(d, dict) and all(_la_duong(a) and _la_chuoi(b) for a, b in d.items()),
              "bi_danh": lambda d: isinstance(d, dict) and all(_la_chuoi(a) and _la_chuoi(b) for a, b in d.items())}
    sach = {k: (dict(man[k]) if isinstance(man[k], dict) else man[k]) for k, ok in checks.items() if k in man and ok(man[k])}
    bd += [["manifest-sai-kieu", k] for k, ok in checks.items() if k in man and not ok(man[k])]
    if "nguon" in man:
        if (ns := _kiem_nguon_sach(man["nguon"])) is None: bd.append(["manifest-sai-kieu", "nguon"])
        else:
            if set(man["nguon"]) - set(_KHOA_NGUON): bd.append(["khoa-ngoai-schema", "manifest.nguon"])
            bd += [["manifest-thieu-khoa" if k not in man["nguon"] else "manifest-sai-kieu", f"nguon.{k}"] for k in _KHOA_NGUON if k not in ns]
            sach["nguon"] = ns
    if "ca" in man:
        ids = man["ca"]
        if isinstance(ids, list) and ids and all(_la_chuoi(c) for c in ids) and len(set(ids)) == len(ids): sach["ca"] = list(ids)
        else: bd.append(["manifest-ca-khong-hop-le", ""]); sach["ca"] = [c for c in ids if _la_chuoi(c)] if isinstance(ids, list) else []
    ids_set, dbs = set(sach.get("ca", ())), {}
    if "dot_bien" in man and not isinstance(man["dot_bien"], dict): bd.append(["manifest-sai-kieu", "dot_bien"])
    elif "dot_bien" in man:
        for ten, db in man["dot_bien"].items():
            if not _la_chuoi(ten) or not isinstance(db, dict) or not _la_chuoi(db.get("tep")) or not _la_chuoi(db.get("dich")) or (ids_set and db["dich"] not in ids_set):
                bd.append(["manifest-sai-kieu", "dot_bien"]); continue
            if set(db) - {"tep", "dich", "phu_thuoc", "bien"}: bd.append(["khoa-ngoai-schema", f"dot_bien.{ten}"])
            muc = {"tep": db["tep"], "dich": db["dich"]}
            for ok_k, ok_fn in (("phu_thuoc", lambda v: isinstance(v, list) and all(_la_chuoi(x) for x in v)), ("bien", _la_chuoi)):
                if ok_k in db:
                    if ok_fn(db[ok_k]): muc[ok_k] = list(db[ok_k]) if ok_k == "phu_thuoc" else db[ok_k]
                    else: bd.append(["manifest-sai-kieu", f"dot_bien.{ten}.{ok_k}"])
            dbs[ten] = muc
        sach["dot_bien"] = dbs
    return sach, bd
def _kiem_khoa_dong_bo(obj, man, ma_man, lop, nhan, bd):
    sach = {"khoa": obj["khoa"]} if _la_hex(_RE_HEX64)(obj.get("khoa")) else {}
    if sach.get("khoa") != ma_man: bd.append([lop, f"{nhan}:thieu:khoa" if "khoa" not in obj else f"{nhan}:khoa"])
    for k in _KHOA_DONG_BO:
        if k not in obj: continue
        if k == "nguon":
            if (ns := _kiem_nguon_sach(obj[k])) is not None:
                sach["nguon"] = ns
                if set(obj[k]) - set(_KHOA_NGUON): bd.append(["khoa-ngoai-schema", f"{nhan}.nguon"])
            ok = ns is not None and len(ns) == len(_KHOA_NGUON) and set(obj[k]) == set(_KHOA_NGUON)
        elif (ok := _CHECKS_DB[k](obj[k])): sach[k] = obj[k]
        if not ok or k not in man or not _bang_kieu(sach[k], man[k]): bd.append([lop, f"{nhan}:{k}"])
    return sach
def _kiem_phi(phi):
    if not isinstance(phi, dict): return None, [[("thieu-phi-quan-sat" if phi is None else "phi-quan-sat-khong-hop-le"), ""]]
    bd = ([["khoa-ngoai-schema", "phi_quan_sat"]] if set(phi) - _KHOA_PHI else []) + [["thieu-phi-quan-sat", k] for k in sorted(_KHOA_PHI) if k not in phi]
    sach = {k: phi[k] for k in sorted(_KHOA_PHI) if k in phi and _la_so(phi[k]) and phi[k] >= 0}
    return sach, bd + [["phi-quan-sat-khong-hop-le", k] for k in sorted(_KHOA_PHI) if k in phi and k not in sach]
def _loc_canh_them(canh_them):
    if not isinstance(canh_them, (list, tuple)): return [], [["canh-them-khong-hop-le", ""]]
    sach, bd = set(), []
    for m in canh_them:
        if isinstance(m, (list, tuple)) and len(m) == 3 and isinstance(m[0], str) and isinstance(m[1], str) and (m[2] is None or isinstance(m[2], str)):
            sach.add((m[0], m[1], "" if m[2] is None else m[2]))
        else: bd.append(["canh-them-khong-hop-le", ""])
    return [list(e) for e in sorted(sach)], bd
def _kiem_ma(obj, ten, ma_da, bd, dich):
    if not _la_chuoi(ma := obj.get("ma_luot")): bd.append(["thieu-ma-luot", ten]); return
    dich["ma_luot"] = ma
    if ma in ma_da: bd.append(["luot-khong-tach-biet", ten])
    else: ma_da.add(ma)
def _loc_atime(at, man_sach, ma_man, ten, tep_ids, ma_da, bd):
    if not isinstance(at, dict): bd.append(["thieu-atime" if at is None else "atime-khong-hop-le", ten]); return None, None
    if set(at) - _KHOA_ATIME: bd.append(["khoa-ngoai-schema", f"atime:{ten}"])
    a_s = _kiem_khoa_dong_bo(at, man_sach, ma_man, "khoa-atime-lech", ten, bd)
    _kiem_ma(at, f"atime:{ten}", ma_da, bd, a_s)
    mount, dc, doi = at.get("mount"), at.get("doi_chung"), None
    if mount in MOUNTS_ATIME: a_s["mount"] = mount
    else: bd.append(["atime-mount-la", ten])
    if type(at.get("cung_mount")) is bool: a_s["cung_mount"] = at["cung_mount"]
    if a_s.get("cung_mount") is not True: bd.append(["atime-khac-mount", ten])
    if isinstance(dc, list) and len(dc) == 2 and all(_la_so(v) for v in dc):
        a_s["doi_chung"], doi = [dc[0], dc[1]], dc[1] > dc[0]
        if dc[1] < dc[0]: bd.append(["atime-doi-chung-giam", ten])
        if mount in MOUNTS_ATIME and doi != (mount != "noatime"): bd.append(["atime-mau-thuan", mount])
    else: bd.append(["atime-khong-hop-le", ten])
    if isinstance(at.get("tep"), list):
        a_s["tep"] = []
        for m in at["tep"]:
            if not isinstance(m, list) or len(m) != 4: bd.append(["atime-khong-hop-le", ten])
            elif not isinstance(m[0], str) or m[0] not in tep_ids: bd.append(["ca-ngoai-manifest", f"atime:{ten}"])
            elif not _la_duong(m[1]) or not _la_so(m[2]) or not _la_so(m[3]): bd.append(["atime-khong-hop-le", f"{ten}:{m[0]}"])
            else: a_s["tep"].append(list(m))
    elif "tep" in at: bd.append(["atime-khong-hop-le", ten])
    return a_s, doi
def tao_neo(man, bc, canh_them=()):
    return {"bam_manifest": _bam(man), "bam_bang_chung": _bam(bc), "bam_phi_quan_sat": _bam(bc.get("phi_quan_sat")), "bam_canh_them": _bam(_loc_canh_them(canh_them)[0])}
def dung_ban_do(man, bc, canh_them=()):
    """Dựng gói p5_map.v1 từ manifest + bằng chứng. `canh_them`: [[x, y, lý do]] cạnh bảo thủ thêm tay."""
    if not isinstance(man, dict) or not isinstance(bc, dict) or not isinstance(bc.get("luot"), list): raise TypeError("manifest/bang_chung khong hop le")
    man_sach, bd = _kiem_man(man)
    if set(bc) - _KHOA_BC: bd.append(["khoa-ngoai-schema", "bang_chung"])
    ids, sl, bi_danh, ma_man = list(man_sach.get("ca", ())), man_sach.get("symlink", {}), man_sach.get("bi_danh", {}), _bam(man_sach)
    rev_bd, gt_cache = {}, {}
    for kp, vp in bi_danh.items(): rev_bd.setdefault(vp, set()).add(kp)
    giai = lambda d, te=None: gt_cache.get((d, te)) or gt_cache.setdefault((d, te), _giai_duong_tap(d, sl, bi_danh, te, rev_bd))
    phi_sach, bd_phi = _kiem_phi(bc.get("phi_quan_sat")); bd.extend(bd_phi)
    co_luot_du = co_goc = co_dao = False
    caches_du, co_lap_da, ten_da, ma_luot_da, pid_da, luot_sach = set(), set(), set(), set(), set(), []
    if not bc["luot"]: bd.append(["thieu-luot", ""])
    tep, canh, bao_thu, chung, chung_sk, dc_atime, doc_kenh = {c: set() for c in ids}, set(), set(), set(), set(), [], {}
    for luot in bc["luot"]:
        if not isinstance(luot, dict) or not _la_chuoi(luot.get("ten")) or not isinstance(luot.get("thu_tu"), list) or not isinstance(luot.get("trace"), str):
            bd.append(["luot-khong-hop-le", ""]); continue
        ten_luot, tt_raw, co_lap = luot["ten"], luot["thu_tu"], False
        if set(luot) - _KHOA_LUOT: bd.append(["khoa-ngoai-schema", f"luot:{ten_luot}"])
        if ten_luot in ten_da: bd.append(["luot-trung-ten", ten_luot])
        else: ten_da.add(ten_luot)
        ls = _kiem_khoa_dong_bo(luot, man_sach, ma_man, "khoa-luot-lech", ten_luot, bd)
        tr_sach = _loc_trace(luot["trace"]); ls.update(ten=ten_luot, trace=tr_sach)
        _kiem_ma(luot, ten_luot, ma_luot_da, bd, ls)
        if (cache := luot.get("cache")) in _CACHE_HOP: ls["cache"] = cache
        elif cache is not None: bd.append(["cache-khong-hop-le", ten_luot])
        if "co_lap" in luot:
            if type(luot["co_lap"]) is bool: co_lap = ls["co_lap"] = luot["co_lap"]
            else: bd.append(["luot-khong-hop-le", f"{ten_luot}:co_lap"])
        if (m_pid := re.match(r"^(\d+)\s", tr_sach)):
            if m_pid.group(1) in pid_da: bd.append(["luot-khong-tach-biet", ten_luot])
            pid_da.add(m_pid.group(1))
        ls["thu_tu"] = tt = [c for c in tt_raw if isinstance(c, str) and c in tep]
        at_sach, doi = _loc_atime(luot.get("atime"), man_sach, ma_man, ten_luot, tep, ma_luot_da, bd)
        if at_sach is not None: ls["atime"] = at_sach
        luot_sach.append(ls)
        if not (len(tt) == len(tt_raw) and (len(tt) == 1 if co_lap else bool(ids) and sorted(tt) == sorted(ids) and len(set(tt)) == len(tt))):
            bd.append(["thu-tu-khong-hop-le", ten_luot]); continue
        if co_lap: co_lap_da.add(tt[0])
        else:
            co_luot_du, co_goc, co_dao = True, co_goc or tt == ids, co_dao or len(ids) <= 1 or tt == list(reversed(ids))
            if cache in _CACHE_HOP: caches_du.add(cache)
        kq_tr = _doc_trace(tr_sach, sl, man_sach.get("cwd_goc"), ca=tt, bi_danh=bi_danh)
        bd.extend([r, c] for r, c in kq_tr["bat_dinh"])
        if kq_tr["cua_so"] != tt: bd.append(["thu-tu-lech" if sorted(kq_tr["cua_so"]) == sorted(tt) else "thieu-cua-so", ten_luot])
        ev = {c: set() for c in tt}
        for sk in kq_tr["su_kien"]:
            if sk.ca is None: chung.update((sk.logic, sk.that)); chung_sk.add((sk.logic, sk.that, sk.kieu))
            elif sk.ca not in ev: bd.append(["ca-ngoai-manifest", ten_luot])
            else: ev[sk.ca].add((sk.logic, sk.that, sk.kieu)); tep[sk.ca].add((sk.logic, sk.that, sk.kieu))
        if at_sach is not None:
            mount, tep_at = at_sach.get("mount"), at_sach.get("tep") or ()
            if not tep_at: bd.append(["atime-thieu-tep", ten_luot])
            for ca, p, a0, a1 in tep_at:
                if ca not in ev: bd.append(["ca-ngoai-manifest", f"atime:{ten_luot}"]); continue
                if a1 < a0: bd.append(["atime-tep-giam", f"{ten_luot}:{ca}"])
                if a1 > a0 and (mount == "noatime" or doi is False): bd.append(["atime-mau-thuan", f"{ten_luot}:{ca}:{p}"])
                th_a, p_tap = giai(p)
                if th_a is None: bd.append(["duong-khong-giai", f"atime:{ten_luot}:{ca}"]); p_tap = {p}
                ev_p = [k for pp, th, k in ev[ca] if p_tap & giai(pp, th)[1]]
                doc, meta = any(k in ("doc", "thuc_thi", "liet_ke") for k in ev_p), any(k in ("meta", "vang", "khong_ro") for k in ev_p)
                lop = ("khop" if doc else "chi-atime") if a1 > a0 else (("chi-strace-khong-giai-thich" if mount == "strictatime" and doi else "chi-strace-" + (mount or "khong-ro")) if doc else ("chi-strace-meta" if meta else "khong-truy-cap"))
                dc_atime.append([ten_luot, ca, p, lop])
                if lop == "chi-atime":
                    th_luu = bi_danh.get(th_a, th_a) if th_a is not None else p
                    ev[ca].add((p, th_luu, "doc")); tep[ca].add((p, th_luu, "doc"))
                if lop in ("chi-atime", "chi-strace-khong-giai-thich"): bd.append(["chenh-lech-atime", f"{ca}:{p}:{lop}"])
        ghi_truoc, wk, doc_luot = {}, {}, set()
        for ca in tt:
            for p, th, kieu in ev[ca]:
                if kieu in DOC_KIEU:
                    r_tap = giai(p, th)[1]
                    canh.update((w_ca, ca, "tep:" + (p if p in w_tap else th if th in w_tap else w_key)) for (w_ca, w_key), w_tap in ghi_truoc.items() if w_ca != ca and _cham_tap(r_tap, kieu, w_tap))
            for p, th, kieu in ev[ca]:
                if kieu in GHI_KIEU: ghi_truoc.setdefault((ca, p), set()).update(giai(p, th)[1])
            for c, op, ten, _ in kq_tr["kenh"]:
                if c == ca and op == "doc": canh.update((w, ca, "kenh:" + ten) for w in wk.get(ten, ()) if w != ca); doc_kenh.setdefault(ten, set()).add(ca); doc_luot.add(ten)
                elif c == ca and op == "ghi": wk.setdefault(ten, []).append(ca)
        for ten, ws in wk.items():
            for w in ws if ten not in doc_luot else ():
                for sau in tt[tt.index(w) + 1:]: canh.add((w, sau, "bao_thu")); bao_thu.add((w, sau, "kenh-khong-quan-sat-doc:" + ten, "tu_dong"))
    if bc["luot"]:
        thieu_cl = [c for c in ids if c not in co_lap_da]
        bd += [[ma, ct] for dk, ma, ct in ((not co_luot_du, "thieu-luot-du", ""), (not co_goc, "thieu-luot-goc", ""), (not co_dao, "thieu-luot-dao", ""),
            (bool(thieu_cl), "thieu-co-lap", ",".join(thieu_cl)), (bool(_CACHE_HOP - caches_du), "thieu-cache-lanh-am", ",".join(sorted(_CACHE_HOP - caches_du)))) if dk]
    them_sach, bd_them = _loc_canh_them(canh_them); bd.extend(bd_them)
    for x, y, ly in them_sach:
        if x not in tep or y not in tep: bd.append(["canh-them-id-la", f"{x}>{y}"]); continue
        if not _la_chuoi(ly): bd.append(["canh-them-khong-ly-do", f"{x}>{y}"])
        canh.add((x, y, "bao_thu")); bao_thu.add((x, y, ly, "them"))
    sau, cha = {c: {y for x, y, _ in canh if x == c} for c in ids}, {c: c for c in ids}
    def _go_sau(c):
        da, ngan = set(), list(sau[c])
        while ngan:
            if (y := ngan.pop()) not in da: da.add(y); ngan.extend(sau.get(y, ()))
        return da
    tu = {c: _go_sau(c) for c in ids}
    def _goc(c):
        while cha[c] != c: c = cha[c]
        return c
    for x, y, _ in canh:
        if x in cha and y in cha: cha[_goc(x)] = _goc(y)
    nhom = {}
    for c in ids: nhom.setdefault(_goc(c), []).append(c)
    chung_tap = [(giai(p, th), k) for p, th, k in chung_sk]
    if (chung_loi := any(th_s is None for (th_s, _), _ in chung_tap)): bd.append(["duong-khong-giai", "chung"])
    anh_xa = {}
    for ten, db in man_sach.get("dot_bien", {}).items():
        f_all, f_loi = set(), False
        for x in [db["tep"], *db.get("phu_thuoc", [])]:
            th_x, tx = giai(posixpath.join(man_sach.get("goc_trace", "/"), x))
            if th_x is None: bd.append(["duong-khong-giai", f"dot_bien:{ten}:{x}"]); f_loi = True
            else: f_all |= tx
        ly, cham = [], {c for c in ids if any(_cham_tap(giai(p, th)[1], k, f_all) for p, th, k in tep[c])}
        if f_loi or chung_loi or any(_cham_tap(ts, k_s, f_all) for (_, ts), k_s in chung_tap):
            cham, ly = set(ids), ly + (["duong-khong-giai"] if f_loi or chung_loi else ["nap-ngoai-cua-so"])
        if db.get("bien"):
            if db["bien"] in doc_kenh: cham |= doc_kenh[db["bien"]]
            else: cham, ly = set(ids), ly + ["bien-khong-quan-sat:" + db["bien"]]
        if db["dich"] not in cham: bd.append(["dich-khong-cham", ten])
        nhom_cham = {_goc(c) for c in cham}; anh_xa[ten] = {"ca": [c for c in ids if _goc(c) in nhom_cham], "ly_do": ly}
    return dong_goi({"manifest": man_sach, "bang_chung": {"luot": luot_sach, **({"phi_quan_sat": dict(phi_sach)} if phi_sach is not None else {})},
                     "thu_tu": ids, "canh_tep": {c: sorted(list(e) for e in tep[c]) for c in ids}, "canh_ca": sorted(list(e) for e in canh),
                     "bao_dong": sorted([x, y] for x in ids for y in tu[x]), "nhom": sorted(nhom.values(), key=lambda g: ids.index(g[0])),
                     "canh_bao_thu": sorted(list(e) for e in bao_thu), "phu_thuoc_chung": sorted(chung), "doi_chieu_atime": dc_atime,
                     "bat_dinh": bd, "anh_xa": None if bd else anh_xa, "phi_quan_sat": dict(phi_sach) if phi_sach is not None else None, "hop_le": not bd})
def dong_goi(tp):
    return {"schema": SCHEMA, "thanh_phan": tp, "bam": (b := {k: _bam(tp[k]) for k in THANH_PHAN}), "bam_goi": _bam(b)}
def kiem_goi(goi, man_ngoai=_KHONG_CO, neo=_KHONG_CO):
    """Danh sách lỗi (rỗng = toàn vẹn). Kiểm neo ngoài, manifest, phí rồi dựng lại từ bằng chứng đã lọc."""
    if not isinstance(goi, dict) or goi.get("schema") != SCHEMA: return ["schema"]
    if set(goi) != KHOA_GOI: return ["khung-goi-la"]
    if not isinstance((tp := goi.get("thanh_phan")), dict) or set(tp) != set(THANH_PHAN): return ["thanh-phan-la"]
    bam = goi.get("bam") if isinstance(goi.get("bam"), dict) else {}
    bam_tp = {k: _bam(tp[k]) for k in THANH_PHAN}
    loi = [f"bam-lech:{k}" for k in THANH_PHAN if bam.get(k) != bam_tp[k]] + (["bam-la"] if set(bam) != set(THANH_PHAN) else []) + (["bam-goi-lech"] if goi.get("bam_goi") != _bam(bam) else [])
    neo_ok = neo is not _KHONG_CO and isinstance(neo, dict) and set(neo) == _KHOA_NEO and all(_la_hex(_RE_HEX64)(v) for v in neo.values())
    if neo is not _KHONG_CO:
        if not neo_ok: loi.append("neo-khong-hop-le")
        else: loi += [ma for k, ma in (("phi_quan_sat", "neo-phi-lech"), ("manifest", "neo-manifest-lech"), ("bang_chung", "neo-bang-chung-lech")) if bam_tp[k] != neo["bam_" + k]]
    if man_ngoai is not _KHONG_CO:
        if not isinstance(man_ngoai, dict): loi.append("manifest-khong-hop-le")
        else: loi += [f"{r}:{c}" if c else r for r, c in _kiem_man(man_ngoai)[1]] + (["khoa-lech"] if _bam(man_ngoai) != bam_tp["manifest"] else [])
    loi += [f"{r}:{c}" if c else r for r, c in _kiem_phi(tp["phi_quan_sat"])[1]]
    if isinstance(bc_tp := tp["bang_chung"], dict):
        if set(bc_tp) - _KHOA_BC: loi.append("khoa-ngoai-schema:bang_chung")
        loi += [f"trace-chua-loc:{li.get('ten', '')}" for li in (bc_tp.get("luot") if isinstance(bc_tp.get("luot"), list) else ()) if isinstance(li, dict) and isinstance(li.get("trace"), str) and _loc_trace(li["trace"]) != li["trace"]]
    cbt = tp["canh_bao_thu"]
    if not isinstance(cbt, list) or not all(isinstance(c, list) and len(c) == 4 and all(isinstance(v, str) for v in c) for c in cbt): return loi + ["canh-bao-thu-hong"]
    them = _loc_canh_them([c[:3] for c in cbt if c[3] == "them"])[0]
    if neo_ok and _bam(them) != neo["bam_canh_them"]: loi.append("neo-canh-them-lech")
    try:
        loi += [f"canh-them-khong-ly-do:{x}>{y}" for x, y, ly in them if not ly.strip()]
        lai = (lai_goi := dung_ban_do(tp["manifest"], tp["bang_chung"], them))["thanh_phan"]
        if tp["thu_tu"] != lai["thu_tu"]: loi.append("thieu-id" if set(lai["thu_tu"]) - (set(tp["thu_tu"]) if isinstance(tp["thu_tu"], list) else set()) else "thu-tu-lech")
        for k, (ma_thieu, ma_la) in (("canh_ca", ("thieu-canh-ca", "canh-la")), ("bao_dong", ("thieu-bao-dong", "bao-dong-la"))):
            cu, moi = {tuple(e) for e in tp[k]}, {tuple(e) for e in lai[k]}
            loi += [f"{ma_thieu}:{e[0]}>{e[1]}" for e in sorted(moi - cu)] + [f"{ma_la}:{e[0]}>{e[1]}" for e in sorted(cu - moi)]
        for c, ds in lai["canh_tep"].items():
            cu_t, moi_t = {tuple(e) for e in tp["canh_tep"].get(c, [])}, {tuple(e) for e in ds}
            loi += [f"thieu-canh-tep:{c}:{e[0]}" for e in sorted(moi_t - cu_t)] + [f"canh-tep-la:{c}:{e[0]}" for e in sorted(cu_t - moi_t)]
    except (KeyError, TypeError, ValueError, AttributeError, IndexError) as ex: return loi + [f"khong-dung-lai:{type(ex).__name__}"]
    return loi + [f"lech:{k}" for k in THANH_PHAN if bam_tp[k] != lai_goi["bam"][k]]


# ---------------------------------------------------------------- P5a3: e2, A/A', lưu & phục hồi hai bản
_RE_GOI_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")
_KHOA_NGUON_DU = {"workflow", "workflow_sha", "che_do", "nen_os", "lenh", "sha", "dau_kiem_ke", "audit_tron", "audit_fingerprint"}
_KHOA_NEO_DU = _KHOA_NGUON_DU | {"kiem_ke_chuan"}
_KHOA_DU = {"nguon", "manh", "gom", "danh_sach_ca", "trang_thai", "log_nghiep_vu", "rc", "phi_quan_sat", "bam"}
_KHOA_MANH = {"manh", "hop_le", "tien_kiem", "nen", "bo_qua_moi_truong", "che_do", "kiem_ke", "dot_bien", "dien_gia", "bam"}
_KHOA_DB = {"ten", "dich", "bkcon"}
_KHOA_GOM = {"hop_le", "rc", "che_do", "bam_manh"}

def _bam_du(d):
    return _bam({k: d[k] for k in _KHOA_DU - {"bam"} if k in d})

def _bam_manh(m):
    return _bam({k: m[k] for k in _KHOA_MANH - {"bam"} if k in m})

_RE_LENH_DU = re.compile(r"^python(?:3(?:\.\d+)?)? (?:-B )?ops/cong_cu_test\.py$")

def _kiem_lenh_du(s):
    return isinstance(s, str) and bool(_RE_LENH_DU.fullmatch(s))

def _la_so_an_toan(v):
    if isinstance(v, bool): return False
    if isinstance(v, int): return 0 <= v <= 10**18
    return isinstance(v, float) and math.isfinite(v) and v >= 0

def _kiem_neo_du(neo):
    if not isinstance(neo, dict) or set(neo) != _KHOA_NEO_DU: return False
    if neo["workflow"] != "ci.yml" or neo["che_do"] != "du" or neo["nen_os"] != "ubuntu" or neo["audit_tron"] is not False: return False
    if not (_la_hex(_RE_HEX40)(neo["workflow_sha"]) and _la_hex(_RE_HEX40)(neo["sha"]) and _la_hex(_RE_HEX64)(neo["audit_fingerprint"])): return False
    if not (_kiem_lenh_du(neo["lenh"]) and _la_chuoi(neo["dau_kiem_ke"])): return False
    kkc = neo["kiem_ke_chuan"]
    if not isinstance(kkc, dict) or set(kkc) != {str(i) for i in range(8)}: return False
    if not all(isinstance(v, list) and v and all(_la_chuoi(x) for x in v) and len(set(v)) == len(v) for v in kkc.values()): return False
    return neo["dau_kiem_ke"] == _bam(kkc)

def kiem_duong_du(du_lieu, neo_nguon):
    """Kiểm đủ 8 mảnh Ubuntu, nguồn ci.yml ghim, kiểm kê chuẩn, nhất quán nội bộ và quy tắc e2."""
    if not isinstance(du_lieu, dict) or not _kiem_neo_du(neo_nguon): return ["du-lieu-hoac-neo-khong-hop-le"]
    loi = []
    if set(du_lieu) != _KHOA_DU: loi.append("du-lieu-khung-sai")
    ng = du_lieu.get("nguon")
    if not isinstance(ng, dict): return loi + ["thieu-nguon"]
    if set(ng) - _KHOA_NGUON_DU: loi.append("nguon-truong-la")
    if _KHOA_NGUON_DU - set(ng): loi.append("nguon-thieu-truong")
    if ng.get("workflow") != "ci.yml" or ng.get("che_do") != "du" or ng.get("nen_os") != "ubuntu": loi.append("nguon-che-do-sai")
    if ng.get("audit_tron") is not False: loi.append("tron-audit")
    for k in ("workflow", "workflow_sha", "che_do", "nen_os", "lenh", "sha", "dau_kiem_ke", "audit_fingerprint"):
        if ng.get(k) != neo_nguon[k]: loi.append(f"nguon-lech:{k}")
    manh_ds = du_lieu.get("manh")
    if not isinstance(manh_ds, list): return loi + ["thieu-manh"]
    thay, bam_manh, kk_chuan = {}, {}, neo_nguon["kiem_ke_chuan"]
    for m in manh_ds:
        if not isinstance(m, dict) or type(m.get("manh")) is not int or not (0 <= m["manh"] <= 7):
            loi.append("manh-khong-hop-le"); continue
        idx = m["manh"]
        if idx in thay: loi.append(f"manh-trung:{idx}"); continue
        thay[idx] = m
        if set(m) != _KHOA_MANH: loi.append(f"manh-truong-la:{idx}")
        if m.get("hop_le") is not True or m.get("tien_kiem") is not True or m.get("nen") != "xanh": loi.append(f"manh-nen-do:{idx}")
        if m.get("bo_qua_moi_truong") is not False: loi.append(f"manh-bo-qua:{idx}")
        if m.get("che_do") != "du": loi.append(f"manh-che-do-sai:{idx}")
        if m.get("dien_gia") is not False: loi.append(f"dien-ket-qua-gia:{idx}")
        if m.get("bam") != _bam_manh(m): loi.append(f"manh-bam-lech:{idx}")
        bam_manh[str(idx)] = m.get("bam")
        kk = m.get("kiem_ke")
        if kk != kk_chuan[str(idx)]:
            loi.append(f"kiem-ke-lech:{idx}"); continue
        kk_set = set(kk)
        db_ds = m.get("dot_bien")
        if not isinstance(db_ds, list) or not db_ds:
            loi.append(f"manh-thieu-dot-bien:{idx}"); continue
        for db in db_ds:
            if not isinstance(db, dict) or set(db) != _KHOA_DB or not _la_chuoi(db.get("ten")) or not _la_chuoi(db.get("dich")) or not isinstance(db.get("bkcon"), list) or not all(_la_chuoi(x) for x in db["bkcon"]):
                loi.append(f"dot-bien-hong:{idx}"); continue
            bk = set(db["bkcon"])
            if db["dich"] not in kk_set or (kk_set - bk):
                loi.append(f"e2-thieu-ca:{idx}:{db['ten']}")
            if bk - kk_set:
                loi.append(f"e2-ca-thua:{idx}:{db['ten']}")
    thieu_m = [str(i) for i in range(8) if i not in thay]
    if thieu_m: loi.append("thieu-manh:" + ",".join(thieu_m))
    gom = du_lieu.get("gom")
    if not isinstance(gom, dict) or set(gom) != _KHOA_GOM or gom.get("hop_le") is not True or type(gom.get("rc")) is not int or gom.get("rc") != 0 or gom.get("che_do") != "du":
        loi.append("gom-khong-hop-le")
    elif gom.get("bam_manh") != _bam(bam_manh):
        loi.append("gom-bam-manh-lech")
    ca_chuan = [c for i in range(8) for c in kk_chuan[str(i)]]
    ds_ca, tt = du_lieu.get("danh_sach_ca"), du_lieu.get("trang_thai")
    if not isinstance(ds_ca, list) or not all(isinstance(x, str) for x in ds_ca) or sorted(ds_ca) != sorted(ca_chuan) or len(set(ds_ca)) != len(ds_ca):
        loi.append("danh-sach-ca-khong-hop-le")
    if not isinstance(tt, dict) or set(tt) != set(ca_chuan) or not all(_la_chuoi(v) for v in tt.values()):
        loi.append("trang-thai-khong-hop-le")
    elif any(v != "DAT" for v in tt.values()):
        loi.append("trang-thai-manh-mau-thuan")
    if not _la_chuoi(du_lieu.get("log_nghiep_vu")): loi.append("log-khong-hop-le")
    if type(du_lieu.get("rc")) is not int: loi.append("rc-khong-hop-le")
    elif isinstance(gom, dict) and type(gom.get("rc")) is int and du_lieu["rc"] != gom["rc"]:
        loi.append("rc-gom-mau-thuan")
    phi = du_lieu.get("phi_quan_sat")
    if not isinstance(phi, dict) or not phi or not all(_la_chuoi(k) and _la_so_an_toan(v) for k, v in phi.items()): loi.append("phi-khong-hop-le")
    if du_lieu.get("bam") != _bam_du(du_lieu): loi.append("bam-du-lieu-lech")
    return loi

def _phan_hoach_chuan(ds):
    if not isinstance(ds, list): return None
    out = {}
    for m in ds:
        if not isinstance(m, dict) or type(m.get("manh")) is not int or m["manh"] in out: return None
        kk = m.get("kiem_ke")
        if not isinstance(kk, list) or not all(isinstance(x, str) for x in kk): return None
        out[m["manh"]] = kk
    return sorted(out.items())

def doi_chieu_aa(a, a_phay, neo_nguon, goi_ban_do=_KHONG_CO, man_ngoai=_KHONG_CO, neo_ban_do=_KHONG_CO):
    """Đối chiếu A và A' trên đủ 8 mảnh; kiểm bản đồ P5a2 nếu truyền vào; ghi riêng phí quan sát."""
    loi = []
    if goi_ban_do is _KHONG_CO:
        if man_ngoai is not _KHONG_CO or neo_ban_do is not _KHONG_CO:
            loi.append("ban-do:thieu-goi")
    else:
        loi += [f"ban-do:{e}" for e in kiem_goi(goi_ban_do, man_ngoai, neo_ban_do)]
        if isinstance(goi_ban_do, dict) and isinstance(goi_ban_do.get("thanh_phan"), dict) and goi_ban_do["thanh_phan"].get("hop_le") is True:
            man = goi_ban_do["thanh_phan"].get("manifest")
            if isinstance(man, dict) and _kiem_neo_du(neo_nguon):
                ca_chuan = {c for v in neo_nguon["kiem_ke_chuan"].values() for c in v}
                if man.get("H") != neo_nguon["sha"]: loi.append("ban-do:sha-lech-nguon")
                if man.get("van_tay_kiem_ke") != neo_nguon["dau_kiem_ke"]: loi.append("ban-do:kiem-ke-lech-nguon")
                if man.get("lenh") != neo_nguon["lenh"]: loi.append("ban-do:lenh-lech-nguon")
                ca = man.get("ca")
                if man.get("so_manh") != 8 or not isinstance(ca, list) or not all(isinstance(c, str) for c in ca) or set(ca) != ca_chuan: loi.append("ban-do:ca-lech-nguon")
        else:
            loi.append("ban-do:khong-hop-le")
    loi += [f"a:{e}" for e in kiem_duong_du(a, neo_nguon)]
    loi += [f"a_phay:{e}" for e in kiem_duong_du(a_phay, neo_nguon)]
    if isinstance(a, dict) and isinstance(a_phay, dict):
        ca_a, ca_ap = a.get("danh_sach_ca"), a_phay.get("danh_sach_ca")
        if ca_a != ca_ap:
            str_ok = isinstance(ca_a, list) and isinstance(ca_ap, list) and all(isinstance(x, str) for x in ca_a) and all(isinstance(x, str) for x in ca_ap)
            loi.append("aa-thu-tu-lech" if str_ok and sorted(ca_a) == sorted(ca_ap) else "aa-danh-sach-lech")
        if a.get("trang_thai") != a_phay.get("trang_thai"): loi.append("aa-trang-thai-lech")
        if a.get("log_nghiep_vu") != a_phay.get("log_nghiep_vu"): loi.append("aa-log-lech")
        if type(a.get("rc")) is not int or type(a_phay.get("rc")) is not int or a.get("rc") != a_phay.get("rc"): loi.append("aa-rc-lech")
        pm_a, pm_ap = _phan_hoach_chuan(a.get("manh")), _phan_hoach_chuan(a_phay.get("manh"))
        if pm_a is None or pm_ap is None or pm_a != pm_ap: loi.append("aa-phan-hoach-lech")
        if a.get("gom") != a_phay.get("gom"): loi.append("aa-gom-lech")
        if a.get("bam") != _bam_du(a) or a_phay.get("bam") != _bam_du(a_phay): loi.append("aa-bam-lech")
    phi = a_phay.get("phi_quan_sat") if isinstance(a_phay, dict) else None
    return {"hop_le": not loi, "loi": loi, "phi_quan_sat": phi}

def _kiem_hai_kho(goi_id, kho1, kho2):
    if not isinstance(goi_id, str) or not _RE_GOI_ID.fullmatch(goi_id): raise ValueError("goi_id khong hop le")
    k1, k2 = Path(kho1).resolve(), Path(kho2).resolve()
    if _trong(k1, _GOC_KHO) or _trong(k2, _GOC_KHO): raise ValueError("kho nam trong cay lam viec")
    if k1 == k2 or _trong(k1, k2) or _trong(k2, k1): raise ValueError("hai kho phai doc lap")
    return k1, k2

def luu_hai_ban(goi_id, ban_ghi, kho1, kho2, _doc_lai=None):
    """Lưu bất biến 3 pha: ghi dữ liệu+đọc lại, ghi chỉ mục+đọc lại, rồi mới ghi dấu hoàn tất (.ok) ở cả hai kho."""
    k1, k2 = _kiem_hai_kho(goi_id, kho1, kho2)
    raw, doc = _chuan(ban_ghi), _doc_lai or (lambda p: p.read_bytes())
    size, sha = len(raw), _bam(raw)
    for k in (k1, k2):
        k.mkdir(parents=True, exist_ok=True)
        if any((k / f"{goi_id}{duoi}").exists() for duoi in (".json", ".idx.json", ".ok")):
            raise FileExistsError(f"khong-ghi-de:{k / goi_id}")
    for k in (k1, k2):
        with open(k / f"{goi_id}.json", "xb") as f: f.write(raw)
    for k in (k1, k2):
        rb = doc(k / f"{goi_id}.json")
        if len(rb) != size or _bam(rb) != sha: raise ValueError(f"doc-lai-lech:{k}")
    idx_raw = _chuan({"goi_id": goi_id, "tep": f"{goi_id}.json", "kich_thuoc": size, "sha256": sha})
    for k in (k1, k2):
        with open(k / f"{goi_id}.idx.json", "xb") as f: f.write(idx_raw)
    for k in (k1, k2):
        if doc(k / f"{goi_id}.idx.json") != idx_raw: raise ValueError(f"chi-muc-lech:{k}")
    ok_raw = _chuan({"goi_id": goi_id, "sha256": sha, "xac_nhan": True})
    for k in (k1, k2):
        with open(k / f"{goi_id}.ok", "xb") as f: f.write(ok_raw)
    for k in (k1, k2):
        if doc(k / f"{goi_id}.ok") != ok_raw: raise ValueError(f"xac-nhan-lech:{k}")
    return {"hop_le": True, "goi_id": goi_id, "kich_thuoc": size, "sha256": sha, "xac_nhan": True}

def _doc_chi_muc(goi_id, kho):
    p_idx, p_ok = kho / f"{goi_id}.idx.json", kho / f"{goi_id}.ok"
    if not p_idx.exists(): return None, "thieu-chi-muc"
    if not p_ok.exists(): return None, "chua-xac-nhan"
    try:
        idx = json.loads(p_idx.read_text(encoding="utf-8"))
        ok = json.loads(p_ok.read_text(encoding="utf-8"))
    except (OSError, ValueError): return None, "chi-muc-hong"
    if not isinstance(idx, dict) or idx.get("goi_id") != goi_id or idx.get("tep") != f"{goi_id}.json": return None, "chi-muc-sai"
    if type(idx.get("kich_thuoc")) is not int or not _la_hex(_RE_HEX64)(idx.get("sha256")): return None, "chi-muc-sai"
    if not isinstance(ok, dict) or ok.get("xac_nhan") is not True or ok.get("goi_id") != goi_id or ok.get("sha256") != idx["sha256"]:
        return None, "chua-xac-nhan"
    return idx, None

def _doc_du_lieu(goi_id, kho, idx):
    p_dat = kho / f"{goi_id}.json"
    if not p_dat.exists(): return None, "thieu-du-lieu"
    try:
        raw = p_dat.read_bytes()
        if len(raw) != idx["kich_thuoc"] or _bam(raw) != idx["sha256"]: return None, "du-lieu-hong"
        return json.loads(raw.decode("utf-8")), None
    except (OSError, ValueError): return None, "du-lieu-hong"

def phuc_hoi_hai_ban(goi_id, kho1, kho2):
    """Đòi xác nhận chỉ mục ở cả hai kho; chỉ phục hồi khi một bản dữ liệu hỏng sau xác nhận kép."""
    k1, k2 = _kiem_hai_kho(goi_id, kho1, kho2)
    i1, ie1 = _doc_chi_muc(goi_id, k1)
    i2, ie2 = _doc_chi_muc(goi_id, k2)
    if ie1 or ie2:
        loi = ([f"kho1:{ie1}"] if ie1 else []) + ([f"kho2:{ie2}"] if ie2 else [])
        return {"hop_le": False, "trang_thai": "chan-ket-luan", "da_phuc_hoi": False, "canh_bao": [], "loi": loi, "du_lieu": None}
    if i1["sha256"] != i2["sha256"] or i1["kich_thuoc"] != i2["kich_thuoc"]:
        return {"hop_le": False, "trang_thai": "chan-ket-luan", "da_phuc_hoi": False, "canh_bao": [], "loi": ["hai-ban-lech-noi-dung"], "du_lieu": None}
    d1, e1 = _doc_du_lieu(goi_id, k1, i1)
    d2, e2 = _doc_du_lieu(goi_id, k2, i2)
    if e1 is None and e2 is None:
        return {"hop_le": True, "trang_thai": "du-hai-ban", "da_phuc_hoi": False, "canh_bao": [], "loi": [], "du_lieu": d1, "sha256": i1["sha256"]}
    if e1 is None:
        return {"hop_le": True, "trang_thai": "phuc-hoi-tu-kho1", "da_phuc_hoi": True, "canh_bao": [f"kho2:{e2}"], "loi": [], "du_lieu": d1, "sha256": i1["sha256"]}
    if e2 is None:
        return {"hop_le": True, "trang_thai": "phuc-hoi-tu-kho2", "da_phuc_hoi": True, "canh_bao": [f"kho1:{e1}"], "loi": [], "du_lieu": d2, "sha256": i2["sha256"]}
    return {"hop_le": False, "trang_thai": "chan-ket-luan", "da_phuc_hoi": False, "canh_bao": [], "loi": [f"kho1:{e1}", f"kho2:{e2}"], "du_lieu": None}

# ---------------------------------------------------------------- P5b (#2006)
from datetime import datetime as _dt
from fractions import Fraction as _Frac
_KHOA_MT_BB = frozenset({"os", "python", "git", "cong_cu", "mount", "locale", "seed", "cache", "trang_thai_dau", "timeout", "provenance"})
_TRANG_THAI_CAP = frozenset({"qua", "giet_that", "tin_dung_gia", "bo_qua"})
_PHI_B_KHOA = ("phi_lap_ban_do", "phi_trace", "phi_khoa", "phi_kiem_kh", "phi_hien_vat", "phi_co_lap_dieu_phoi")
_MAX_GIAY = _Frac(10**12)

def _dec_giay(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or (isinstance(v, float) and not math.isfinite(v)): return None
    try: d = _Frac(str(v))
    except ValueError: return None
    return d if 0 <= d <= _MAX_GIAY else None

def _doc_utc(s):
    if not _la_chuoi(s) or len(s) != 20 or not s.endswith("Z"): return None
    try: return _dt.strptime(s, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError: return None

def _kiem_khoa_mt(k):
    d = _dec_giay(k.get("timeout")) if isinstance(k, dict) else None
    return (isinstance(k, dict) and set(k) == _KHOA_MT_BB
            and all(_la_chuoi(k[x]) for x in _KHOA_MT_BB - {"timeout"})
            and d is not None and d > 0)

def _bam_ke_hoach(kh):
    return _bam({k: kh[k] for k in kh if k != "bam_ke_hoach"})

def _kiem_goi_an_toan(goi, man_ngoai=_KHONG_CO, neo_ban_do=_KHONG_CO):
    try: return kiem_goi(goi, man_ngoai, neo_ban_do)
    except (TypeError, OverflowError, ValueError, KeyError): return ["dau-vao-hong"]

def lap_ke_hoach_chon(goi_ban_do, khoa_mt, man_ngoai=_KHONG_CO, neo_ban_do=_KHONG_CO, chung_cu_tinh=None, mo_ket_qua_truoc_khoa=False):
    """Sinh và khóa kế hoạch chọn ca B từ p5_map.v1 (dùng anh_xa đã xác minh) + khóa môi trường; mặc định fallback khi thiếu bằng chứng."""
    loi = []
    if goi_ban_do is None or not isinstance(goi_ban_do, dict):
        loi.append("ban-do:thieu-goi")
    else:
        loi += [f"ban-do:{e}" for e in _kiem_goi_an_toan(goi_ban_do, man_ngoai, neo_ban_do)]
        if not (isinstance(goi_ban_do.get("thanh_phan"), dict) and goi_ban_do["thanh_phan"].get("hop_le") is True):
            loi.append("ban-do:khong-hop-le")
    if not _kiem_khoa_mt(khoa_mt): loi.append("khoa-mt-khong-hop-le")
    if mo_ket_qua_truoc_khoa is not False: loi.append("mo-ket-qua-truoc-khoa")
    ke_hoach, so_bo = {}, 0
    if not loi:
        tp = goi_ban_do["thanh_phan"]
        man, ax = tp["manifest"], tp.get("anh_xa")
        ca_ds = man["ca"]
        lien = {c: {c} for c in ca_ds}
        for nh in tp.get("nhom", ()):
            s = set(nh)
            for c in s:
                if c in lien: lien[c] |= s
        for e in tp.get("bao_dong", ()):
            if isinstance(e, list) and len(e) >= 2 and e[0] in lien and e[1] in lien:
                hop = lien[e[0]] | lien[e[1]]
                for c in hop: lien[c] = set(hop)
        for m_id, m_def in sorted(man["dot_bien"].items()):
            tep, dich = m_def["tep"], m_def["dich"]
            ax_m = ax.get(m_id) if isinstance(ax, dict) else None
            ax_ca = ax_m.get("ca") if isinstance(ax_m, dict) else None
            if not isinstance(ax_ca, list) or not all(isinstance(x, str) for x in ax_ca):
                loi.append(f"thieu-anh-xa:{m_id}"); continue
            giai_thich = set()
            for c in ax_ca: giai_thich |= lien.get(c, {c})
            if dich not in giai_thich: loi.append(f"dich-khong-giai-thich:{m_id}")
            giu = giai_thich | {dich} | lien.get(dich, {dich})
            tinh_m = set(chung_cu_tinh[m_id]) if isinstance(chung_cu_tinh, dict) and isinstance(chung_cu_tinh.get(m_id), (list, set, tuple)) and all(isinstance(x, str) for x in chung_cu_tinh[m_id]) else set()
            ds_cap = []
            for c in ca_ds:
                if c in giu:
                    ds_cap.append({"ca": c, "tinh_trang": "da_chay", "ly_do": "dich" if c == dich else "anh-xa-hoac-chuoi-p5a2"})
                elif c in tinh_m:
                    ds_cap.append({"ca": c, "tinh_trang": "khong_chay", "ly_do": "doc-lap-co-chung-cu-tinh-va-trace"})
                    so_bo += 1
                else:
                    ds_cap.append({"ca": c, "tinh_trang": "da_chay", "ly_do": "thieu-chung-cu-tinh"})
            ke_hoach[m_id] = {"dich": dich, "tep": tep, "cap": ds_cap}
    k_ok = _kiem_khoa_mt(khoa_mt)
    kq = {"nhan": "bong_chon_ca", "khong_do_du_ban_kinh": True, "bam_goi": goi_ban_do.get("bam_goi") if isinstance(goi_ban_do, dict) else None,
          "khoa_mt": khoa_mt if k_ok else None, "khoa_mt_bam": _bam(khoa_mt) if k_ok else None,
          "mo_ket_qua_truoc_khoa": mo_ket_qua_truoc_khoa is not False, "fallback": bool(loi),
          "khong_co_du_dia": (not loi and so_bo == 0), "so_bo": so_bo, "ke_hoach": ke_hoach, "loi": loi}
    kq["bam_ke_hoach"] = _bam_ke_hoach(kq)
    return kq

def _kiem_cap_ap(ap_i):
    return (isinstance(ap_i, dict) and isinstance(ap_i.get("trang_thai"), str) and ap_i["trang_thai"] in _TRANG_THAI_CAP
            and _la_chuoi(ap_i.get("chot")) and _la_chuoi(ap_i.get("ly_do")) and _la_hex(_RE_HEX64)(ap_i.get("log_bam")))

def doi_chieu_ab(ke_hoach, b_kq, a_du, a_phay, ap_cap, neo_nguon, khoa_mt_sau, goi_ban_do, neo_ke_hoach, man_ngoai=_KHONG_CO, neo_ban_do=_KHONG_CO):
    """Đối chiếu B với A' ràng buộc neo khóa độc lập trước mở A/A', kiểm kê mutant đầy đủ, chốt kỳ vọng và đường đủ e2."""
    loi = []
    if not isinstance(neo_ke_hoach, dict) or not _la_hex(_RE_HEX64)(neo_ke_hoach.get("bam_ke_hoach")) or not _la_hex(_RE_HEX64)(neo_ke_hoach.get("bam_goi")) or not _la_hex(_RE_HEX64)(neo_ke_hoach.get("khoa_mt_bam")) or not isinstance(neo_ke_hoach.get("chot_ky_vong"), dict):
        loi.append("neo-ke-hoach-khong-hop-le")
    else:
        tk, tm = _doc_utc(neo_ke_hoach.get("thoi_diem_khoa_utc")), _doc_utc(neo_ke_hoach.get("thoi_diem_mo_aa_utc"))
        if tk is None or tm is None or not (tk < tm): loi.append("mo-ket-qua-truoc-khoa")
    if not isinstance(ke_hoach, dict) or ke_hoach.get("nhan") != "bong_chon_ca" or ke_hoach.get("khong_do_du_ban_kinh") is not True:
        loi.append("ke-hoach-khong-hop-le")
    else:
        if ke_hoach.get("bam_ke_hoach") != _bam_ke_hoach(ke_hoach): loi.append("ke-hoach-bi-sua")
        if isinstance(neo_ke_hoach, dict) and (ke_hoach.get("bam_ke_hoach") != neo_ke_hoach.get("bam_ke_hoach") or ke_hoach.get("bam_goi") != neo_ke_hoach.get("bam_goi") or ke_hoach.get("khoa_mt_bam") != neo_ke_hoach.get("khoa_mt_bam")):
            loi.append("neo-ke-hoach-lech")
        if ke_hoach.get("mo_ket_qua_truoc_khoa") is not False: loi.append("mo-ket-qua-truoc-khoa")
        if ke_hoach.get("fallback") is not False: loi.append("ke-hoach-da-fallback")
        if isinstance(goi_ban_do, dict) and ke_hoach.get("bam_goi") != goi_ban_do.get("bam_goi"): loi.append("ke-hoach-lech-ban-do")
        if not _kiem_khoa_mt(khoa_mt_sau) or khoa_mt_sau != ke_hoach.get("khoa_mt"): loi.append("khoa-mt-lech")
    try: aa = doi_chieu_aa(a_du, a_phay, neo_nguon, goi_ban_do, man_ngoai, neo_ban_do)
    except (TypeError, OverflowError, ValueError, KeyError): aa = {"hop_le": False, "loi": ["ban-do:dau-vao-hong"]}
    if not aa["hop_le"]: loi += [f"aa:{e}" for e in aa["loi"]]
    if not isinstance(b_kq, dict) or b_kq.get("nhan") != "bong_chon_ca" or b_kq.get("khong_do_du_ban_kinh") is not True:
        loi.append("b-khong-hop-le")
    else:
        if isinstance(ke_hoach, dict) and b_kq.get("bam_ke_hoach") != ke_hoach.get("bam_ke_hoach"): loi.append("b-lech-khoa-ke-hoach")
        if b_kq.get("nen") != "xanh" or b_kq.get("tien_kiem") is not True or b_kq.get("bo_qua_moi_truong") is not False or type(b_kq.get("rc")) is not int or b_kq.get("rc") != 0:
            loi.append("b-nen-do")
    man = goi_ban_do["thanh_phan"]["manifest"] if isinstance(goi_ban_do, dict) and isinstance(goi_ban_do.get("thanh_phan"), dict) and isinstance(goi_ban_do["thanh_phan"].get("manifest"), dict) else None
    man_ca = man.get("ca") if isinstance(man, dict) else None
    man_ok = isinstance(man, dict) and isinstance(man.get("dot_bien"), dict) and isinstance(man_ca, list) and all(isinstance(x, str) for x in man_ca)
    ap_mut = {}
    for src_n, src in (("a", a_du), ("a-phay", a_phay)):
        seen_m = set()
        if isinstance(src, dict) and isinstance(src.get("manh"), list):
            for m in src["manh"]:
                if isinstance(m, dict) and isinstance(m.get("dot_bien"), list):
                    kk_m = m.get("kiem_ke")
                    for db in m["dot_bien"]:
                        if isinstance(db, dict) and _la_chuoi(db.get("ten")) and _la_chuoi(db.get("dich")):
                            if db["ten"] in seen_m: loi.append(f"mutant-trung:{db['ten']}")
                            else: seen_m.add(db["ten"])
                            if db.get("bkcon") != kk_m: loi.append(f"bkcon-thu-tu-hoac-boi-so-lech:{src_n}:{db['ten']}")
                            if src_n == "a-phay": ap_mut[db["ten"]] = db["dich"]
    kh_m = ke_hoach.get("ke_hoach") if isinstance(ke_hoach, dict) else None
    b_m = b_kq.get("ket_qua") if isinstance(b_kq, dict) else None
    chot_kv = neo_ke_hoach.get("chot_ky_vong") if isinstance(neo_ke_hoach, dict) and isinstance(neo_ke_hoach.get("chot_ky_vong"), dict) else {}
    if man_ok and isinstance(kh_m, dict) and kh_m and isinstance(b_m, dict) and isinstance(ap_cap, dict) and ap_mut:
        if isinstance(a_phay, dict) and man_ca != a_phay.get("danh_sach_ca"): loi.append("thu-tu-ca-a-phay-lech")
        if not (set(kh_m) == set(man["dot_bien"]) == set(ap_mut) == set(b_m) == set(ap_cap)):
            loi.append("tap-mutant-lech")
        for m_id in sorted(set(kh_m) & set(man["dot_bien"]) & set(ap_mut)):
            m_kh, b_ds, ap_m, m_def = kh_m.get(m_id), b_m.get(m_id), ap_cap.get(m_id), man["dot_bien"].get(m_id)
            if not isinstance(m_def, dict) or not isinstance(m_kh, dict) or not isinstance(m_kh.get("cap"), list) or not all(isinstance(x, dict) and _la_chuoi(x.get("ca")) and x.get("tinh_trang") in ("da_chay", "khong_chay") for x in m_kh["cap"]):
                loi.append(f"ke-hoach-cap-hong:{m_id}"); continue
            dich = m_kh.get("dich")
            if dich != m_def.get("dich") or dich != ap_mut[m_id]: loi.append(f"dich-mutant-lech:{m_id}")
            if [x["ca"] for x in m_kh["cap"]] != man_ca: loi.append(f"kiem-ke-ca-lech:{m_id}")
            if not isinstance(b_ds, list) or not isinstance(ap_m, dict):
                loi.append(f"thieu-ket-qua:{m_id}"); continue
            giu_id = [x["ca"] for x in m_kh["cap"] if x["tinh_trang"] == "da_chay"]
            bo_id = [x["ca"] for x in m_kh["cap"] if x["tinh_trang"] == "khong_chay"]
            if [x.get("ca") if isinstance(x, dict) else None for x in b_ds] != giu_id:
                loi.append(f"thu-tu-hoac-id-lech:{m_id}"); continue
            if set(ap_m) != set(man_ca): loi.append(f"ap-cap-thieu-hoac-thua:{m_id}")
            dich_chet, chot_mong = False, chot_kv.get(m_id)
            for item in b_ds:
                c, tt, chot, ld, lb = item.get("ca"), item.get("trang_thai"), item.get("chot"), item.get("ly_do"), item.get("log_bam")
                ap_i = ap_m.get(c)
                if not isinstance(tt, str) or tt not in _TRANG_THAI_CAP or not _kiem_cap_ap(ap_i) or not _la_chuoi(chot) or not _la_chuoi(ld) or not _la_hex(_RE_HEX64)(lb):
                    loi.append(f"cap-hong:{m_id}:{c}"); continue
                if tt in ("tin_dung_gia", "bo_qua"): loi.append(f"cap-{tt}:{m_id}:{c}")
                if (tt, chot, ld, lb) != (ap_i["trang_thai"], ap_i["chot"], ap_i["ly_do"], ap_i["log_bam"]):
                    loi.append(f"lech-a-phay:{m_id}:{c}")
                if c == dich:
                    if not _la_chuoi(chot_mong) or chot != chot_mong: loi.append(f"chot-sai-ky-vong:{m_id}")
                    if tt == "giet_that": dich_chet = True
                    else: loi.append(f"mutant-song:{m_id}")
                elif tt != "qua":
                    loi.append(f"ca-do-ngoai-dich:{m_id}:{c}")
            if not dich_chet and f"mutant-song:{m_id}" not in loi: loi.append(f"mutant-song:{m_id}")
            for c in bo_id:
                ap_i = ap_m.get(c)
                if not _kiem_cap_ap(ap_i): loi.append(f"ap-cap-hong:{m_id}:{c}")
                elif ap_i["trang_thai"] != "qua": loi.append(f"bo-ca-do:{m_id}:{c}")
    else:
        loi.append("thieu-ket-qua-doi-chieu")
    return {"hop_le": not loi, "fallback_du": bool(loi), "nhan": "bong_chon_ca", "khong_do_du_ban_kinh": True, "loi": loi}

def _trung_vi(ds):
    sap = sorted(ds); n = len(sap)
    return sap[n // 2] if n % 2 else (sap[n // 2 - 1] + sap[n // 2]) / 2

def tinh_loi_ich_rong(so_mau):
    """Tính lợi ích ròng A/B chính xác bằng Fraction theo từng nhóm (đủ phí, fallback -x, 8 mảnh+gom cùng attempt, có hit, AB/BA, tổng>0 & trung vị>0)."""
    if not isinstance(so_mau, list) or not so_mau:
        return {"nhan": "bong_chon_ca", "de_nghi_nghien_cuu": False, "trang_thai": "chua-du-du-lieu", "tong_loi_ich": 0.0, "trung_vi": 0.0, "so_mau": 0, "thu_tu": [], "co_hit": False, "loi_ich_tung_mau": [], "mau_chi_tiet": [], "theo_nhom": {}, "loi": ["thieu-so-mau"]}
    loi, seen_id, seen_rj, thu_tu_set, li_ds, mau_ct, theo_nhom, co_hit_any = [], set(), set(), set(), [], [], {}, False
    for idx, s in enumerate(so_mau):
        if not isinstance(s, dict): loi.append(f"mau-hong:{idx}"); continue
        sid = s.get("id")
        if not _la_chuoi(sid) or sid in seen_id: loi.append(f"id-khong-hop-le:{idx}"); continue
        seen_id.add(sid)
        if not (_la_chuoi(s.get("nhom")) and _la_hex(_RE_HEX40)(s.get("H")) and _la_chuoi(s.get("run")) and type(s.get("attempt")) is int and _la_chuoi(s.get("job"))):
            loi.append(f"dinh-danh-hong:{sid}"); continue
        rj = (s["run"], s["attempt"], s["job"])
        if rj in seen_rj: loi.append(f"nhan-doi-job:{sid}"); continue
        seen_rj.add(rj)
        md = s.get("manh_du")
        if not isinstance(md, list) or len(md) != 8 or any(type(x) is not int for x in md) or md != list(range(8)): loi.append(f"thieu-manh:{sid}")
        am = s.get("attempt_manh")
        if not isinstance(am, list) or len(am) != 8 or any(type(x) is not int or x != s["attempt"] for x in am) or type(s.get("gom_attempt")) is not int or s.get("gom_attempt") != s["attempt"]:
            loi.append(f"tron-attempt:{sid}")
        if s.get("thu_tu") not in ("AB", "BA"): loi.append(f"thu-tu-sai:{sid}")
        else: thu_tu_set.add(s["thu_tu"])
        for k_eq in ("cung_may", "khoi_dau_tuong_duong", "cung_han_muc", "dong_ho_don_dieu", "ranh_gioi_tuong_duong", "da_quy_dong_gom"):
            if s.get(k_eq) is not True: loi.append(f"khong-tuong-duong-{k_eq}:{sid}")
        for k_b in ("fallback", "fallback_do_an_toan", "khau_hao_h_khac", "co_hit", "an_toan_hop_le", "du_toan_ky", "da_luu_hai_ban"):
            if type(s.get(k_b)) is not bool: loi.append(f"co-sai-kieu-{k_b}:{sid}")
        if not _la_hex(_RE_HEX64)(s.get("doi_chieu_bam")): loi.append(f"thieu-bam-doi-chieu:{sid}")
        if s.get("khau_hao_h_khac") is True: loi.append(f"khau-hao-h-khac:{sid}")
        if s.get("du_toan_ky") is False or s.get("da_luu_hai_ban") is False: loi.append(f"chua-du-ky:{sid}")
        if s.get("an_toan_hop_le") is False: loi.append(f"sai-an-toan:{sid}")
        if s.get("fallback_do_an_toan") is True: loi.append(f"fallback-an-toan:{sid}")
        vals = {k: _dec_giay(s.get(k)) for k in ("a_giay", "b_chay_giay", "phi_gom_a", *_PHI_B_KHOA)}
        if any(v is None for v in vals.values()): loi.append(f"thieu-chi-phi:{sid}"); continue
        phi_them = sum((vals[k] for k in _PHI_B_KHOA), _Frac(0))
        li = -(vals["b_chay_giay"] + phi_them) if s.get("fallback") is True else (vals["a_giay"] - vals["b_chay_giay"] - phi_them)
        li_ds.append(li); mau_ct.append({"id": sid, "nhom": s["nhom"], "loi_ich": float(li)})
        nh = theo_nhom.setdefault(s["nhom"], {"tt": set(), "li": [], "hit": False})
        if s.get("thu_tu") in ("AB", "BA"): nh["tt"].add(s["thu_tu"])
        nh["li"].append(li)
        if s.get("co_hit") is True: nh["hit"] = True; co_hit_any = True
    tong = sum(li_ds, _Frac(0)) if li_ds else _Frac(0)
    tv = _trung_vi(li_ds) if li_ds else _Frac(0)
    nhom_ok, nhom_bc = bool(theo_nhom), {}
    for ten_nh, d_nh in sorted(theo_nhom.items()):
        t_nh, tv_nh = sum(d_nh["li"], _Frac(0)), _trung_vi(d_nh["li"])
        nhom_bc[ten_nh] = {"so_mau": len(d_nh["li"]), "tong_loi_ich": float(t_nh), "trung_vi": float(tv_nh), "thu_tu": sorted(d_nh["tt"]), "co_hit": d_nh["hit"]}
        if not ({"AB", "BA"} <= d_nh["tt"]): loi.append(f"thieu-hai-thu-tu-ab-ba:{ten_nh}"); nhom_ok = False
        if not d_nh["hit"] or t_nh <= 0 or tv_nh <= 0: nhom_ok = False
    de_nghi = (not loi) and bool(li_ds) and nhom_ok and co_hit_any and (tong > 0) and (tv > 0)
    if de_nghi: tt = "de-nghi-nghien-cuu"
    elif any(e.startswith(("thieu-so-mau", "thieu-chi-phi", "chua-du-ky", "khong-tuong-duong-")) for e in loi): tt = "chua-du-du-lieu"
    elif not loi and li_ds and not co_hit_any: tt = "khong-co-hit"
    else: tt = "tu-choi-giu-du"
    return {"nhan": "bong_chon_ca", "de_nghi_nghien_cuu": de_nghi, "trang_thai": tt, "tong_loi_ich": float(tong), "trung_vi": float(tv), "so_mau": len(li_ds), "thu_tu": sorted(thu_tu_set), "co_hit": co_hit_any, "loi_ich_tung_mau": [float(x) for x in li_ds], "mau_chi_tiet": mau_ct, "theo_nhom": nhom_bc, "loi": loi}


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
def _fx_man_p5a2():
    return {"phien_ban": 1, "H": "a" * 40, "tree": "b" * 40, "ca": ["t_x", "t_y", "t_z", "t_w"], "goc_trace": "/k", "cwd_goc": "/k",
            "dot_bien": {"m1": {"tep": "ops/x.py", "dich": "t_z"}, "m2": {"tep": "w.txt", "dich": "t_w"},
                         "m3": {"tep": "ops/cong_cu_test.py", "dich": "t_x"}},
            "symlink": {"/k/lnk": "/k/data"}, "nguon": {"ci_yml_blob": "c" * 40, "harness_sha": "d" * 64},
            "lenh": "python ops/cong_cu_test.py", "van_tay_kiem_ke": "e" * 64, "sha256_test": "f" * 64, "so_manh": 8}
_M_OP = {
    "t_x": ['PID openat(AT_FDCWD, "/k/tmp/T", O_WRONLY|O_CREAT|O_TRUNC, 0644) = 3', 'PID close(3) = 0'],
    "t_y": ['PID openat(AT_FDCWD, "/k/tmp/T", O_RDONLY) = 3', 'PID close(3) = 0', 'PID readlink("/k/lnk", "/k/data", 64) = 7', 'PID openat(AT_FDCWD, "/k/lnk/f", O_RDONLY) = 4', 'PID close(4) = 0', f'PID stat("{MOC}ghi/V", 0x1) = -1 ENOENT'],
    "t_z": [f'PID stat("{MOC}doc/V", 0x1) = -1 ENOENT', 'PID newfstatat(AT_FDCWD, "/k/ops/x.py", {}, 0) = 0', 'PID openat(AT_FDCWD, "/k/khong_co", O_RDONLY) = -1 ENOENT', 'PID openat(AT_FDCWD, "/k/dir", O_RDONLY|O_DIRECTORY) = 4', 'PID getdents64(4, 0x55, 32768) = 72'],
    "t_w": ['PID openat(AT_FDCWD, "/k/w.txt", O_RDONLY) = 5', 'PID read(5, "w", 1) = 1'],
}
def _trace_luot(pid, khoi):
    m = lambda l, i: f'{pid} stat("{MOC}{l}/{i}", 0x1) = -1 ENOENT (No such file or directory)'
    ra = [f'{pid} execve("/usr/bin/py", ["py", "h.py"], 0x7ffd /* 3 vars */) = 0', m("pha", "nap"), f'{pid} openat(AT_FDCWD, "/k/ops/cong_cu_test.py", O_RDONLY|O_CLOEXEC) = 3', f'{pid} close(3) = 0']
    for ten, dong in khoi: ra += [m("vao", ten)] + [d.replace("PID", pid) for d in dong] + [m("ra", ten)]
    return "\n".join(ra + [f'{pid} +++ exited with 0 +++']) + "\n"
def _fx_trace_p5a2():
    op = {**_M_OP, "t_x": ['PID openat(AT_FDCWD, "tmp/T", O_WRONLY|O_CREAT|O_TRUNC, 0644) = 3', 'PID write(3, "v", 1) = 1', 'PID close(3) = 0'],
          "t_y": ['PID openat(AT_FDCWD, "/k/tmp/T", O_RDONLY) = 3', 'PID clone(child_stack=NULL, flags=CLONE_CHILD_SETTID|SIGCHLD) = 101', '101 read(3, "v", 1) = 1', '101 +++ exited with 0 +++', *_M_OP["t_y"][2:]]}
    return _trace_luot("100", [(c, op[c]) for c in ("t_x", "t_y", "t_z", "t_w")]).splitlines()
def _fx_bc_p5a2(dong=None, atime=None, thu_tu=None, man=None):
    m = _fx_man_p5a2() if man is None else man
    km = {**{k: m[k] for k in _KHOA_DONG_BO}, "nguon": dict(m["nguon"]), "khoa": _bam(m)}; gan = lambda o: {**km, **o}
    at = lambda tep, ma: gan({"ma_luot": ma, "mount": "relatime", "cung_mount": True, "doi_chung": [5, 9], "tep": tep})
    at_ca = {"t_x": [["t_x", "/k/tmp/T", 1, 1]], "t_y": [["t_y", "/k/lnk/f", 1, 2]], "t_z": [["t_z", "/k/ops/x.py", 1, 1]], "t_w": [["t_w", "/k/w.txt", 1, 2]]}
    goc = gan({"ten": "goc", "ma_luot": "L-goc", "cache": "lanh", "thu_tu": thu_tu or ["t_x", "t_y", "t_z", "t_w"], "trace": "\n".join(dong or _fx_trace_p5a2()) + "\n", "atime": at([["t_w", "/k/w.txt", 1, 2]], "A-goc") if atime is None else gan({"ma_luot": "A-goc", **atime})})
    dao = gan({"ten": "dao", "ma_luot": "L-dao", "cache": "am", "thu_tu": ["t_w", "t_z", "t_y", "t_x"], "trace": _trace_luot("200", [(c, _M_OP[c]) for c in ("t_w", "t_z", "t_y", "t_x")]), "atime": at([["t_w", "/k/w.txt", 2, 2]], "A-dao")})
    co_lap = [gan({"ten": f"co_lap_{c}", "ma_luot": f"L-{c}", "co_lap": True, "thu_tu": [c], "trace": _trace_luot(str(300 + i), [(c, _M_OP[c])]), "atime": at(at_ca[c], f"A-{c}")}) for i, c in enumerate(("t_x", "t_y", "t_z", "t_w"))]
    return {"luot": [goc, dao, *co_lap], "phi_quan_sat": {"a_s": 100.0, "a2_s": 130.0}}

def r05_canh_chuan():
    goi = dung_ban_do(_fx_man_p5a2(), _fx_bc_p5a2())
    tp = goi["thanh_phan"]
    _dam(tp["hop_le"] and not tp["bat_dinh"], tp["bat_dinh"])
    _dam(tp["canh_ca"] == [["t_x", "t_y", "tep:/k/tmp/T"], ["t_y", "t_z", "kenh:V"]], tp["canh_ca"])
    _dam(["t_x", "t_z"] in tp["bao_dong"] and not any("t_w" in e for e in tp["bao_dong"]), tp["bao_dong"])
    _dam(tp["nhom"] == [["t_x", "t_y", "t_z"], ["t_w"]], tp["nhom"])
    _dam(["/k/tmp/T", "/k/tmp/T", "doc"] in tp["canh_tep"]["t_y"] and ["/k/lnk/f", "/k/data/f", "doc"] in tp["canh_tep"]["t_y"], "y")
    for e in (["/k/ops/x.py", "/k/ops/x.py", "meta"], ["/k/khong_co", "/k/khong_co", "vang"], ["/k/dir", "/k/dir", "liet_ke"]):
        _dam(e in tp["canh_tep"]["t_z"], e)
    ax = tp["anh_xa"]
    _dam(ax["m1"]["ca"] == ["t_x", "t_y", "t_z"] and ax["m2"]["ca"] == ["t_w"] and ax["m3"] == {"ca": ["t_x", "t_y", "t_z", "t_w"], "ly_do": ["nap-ngoai-cua-so"]}, ax)
    _dam(["goc", "t_w", "/k/w.txt", "khop"] in tp["doi_chieu_atime"], tp["doi_chieu_atime"])
    _dam(kiem_goi(json.loads(json.dumps(goi)), _fx_man_p5a2()) == [], kiem_goi(goi, _fx_man_p5a2()))
    _dam(_chuan(goi) == _chuan(dung_ban_do(_fx_man_p5a2(), _fx_bc_p5a2())), "khong-xac-dinh")

def r05_canh_bo_quan_he():
    goi = dung_ban_do(_fx_man_p5a2(), _fx_bc_p5a2())
    for sua, mong in (
        (lambda tp: tp["canh_tep"]["t_y"].remove(["/k/tmp/T", "/k/tmp/T", "doc"]), "thieu-canh-tep:t_y:/k/tmp/T"), (lambda tp: tp["canh_ca"].remove(["t_x", "t_y", "tep:/k/tmp/T"]), "thieu-canh-ca:t_x>t_y"),
        (lambda tp: tp["canh_ca"].remove(["t_y", "t_z", "kenh:V"]), "thieu-canh-ca:t_y>t_z"), (lambda tp: tp["bao_dong"].remove(["t_x", "t_z"]), "thieu-bao-dong:t_x>t_z"),
        (lambda tp: tp["thu_tu"].reverse(), "thu-tu-lech"), (lambda tp: tp["thu_tu"].remove("t_w"), "thieu-id"),
        (lambda tp: tp["canh_tep"]["t_z"].remove(["/k/ops/x.py", "/k/ops/x.py", "meta"]), "thieu-canh-tep:t_z:/k/ops/x.py"), (lambda tp: tp["canh_ca"].append(["t_w", "t_x", "nghi-an"]), "canh-la:t_w>t_x"),
        (lambda tp: tp.__setitem__("phi_quan_sat", {"a_s": 1.0, "a2_s": 2.0}), "lech:phi_quan_sat"), (lambda tp: tp["manifest"]["ca"].pop(), "khoa-lech")):
        g = json.loads(json.dumps(goi)); sua(g["thanh_phan"])
        _dam(mong in (loi := kiem_goi(dong_goi(g["thanh_phan"]), _fx_man_p5a2())), f"{mong} ∉ {loi}")
    for sua, mong in ((lambda g: g["thanh_phan"]["canh_ca"].pop(), "bam-lech:canh_ca"),
                      (lambda g: g["thanh_phan"].__setitem__("doi_chung", {}), "thanh-phan-la"),
                      (lambda g: g.__setitem__("doi_chung", {}), "khung-goi-la")):
        g = json.loads(json.dumps(goi)); sua(g)
        _dam(mong in kiem_goi(dong_goi(g["thanh_phan"]) if mong == "thanh-phan-la" else g), mong)

def r05_canh_bao_thu_phai_co_ly_do():
    goi = dung_ban_do(_fx_man_p5a2(), _fx_bc_p5a2(), [["t_w", "t_x", "nghi-global-chua-quan-sat"]])
    _dam(kiem_goi(goi) == [] and goi["thanh_phan"]["nhom"] == [["t_x", "t_y", "t_z", "t_w"]], goi["thanh_phan"]["nhom"])
    _dam(["t_w", "t_x", "nghi-global-chua-quan-sat", "them"] in goi["thanh_phan"]["canh_bao_thu"], "ly do phai luu")
    g_rong = dung_ban_do(_fx_man_p5a2(), _fx_bc_p5a2(), [["t_w", "t_x", " "]])
    _dam(not g_rong["thanh_phan"]["hop_le"] and "canh-them-khong-ly-do:t_w>t_x" in kiem_goi(g_rong), "ly do rong")

def r_trace_phan_chung():
    d0 = _fx_trace_p5a2()
    i_w = d0.index(f'100 stat("{MOC}vao/t_w", 0x1) = -1 ENOENT (No such file or directory)')
    for ten, bc, loai in (
            ("bo-theo-doi-con", _fx_bc_p5a2([x for x in d0 if not x.startswith("101 ")]), "con-khong-theo-doi"), ("doi-dich-symlink", _fx_bc_p5a2([x.replace('"/k/data", 64', '"/k/khac", 64') for x in d0]), "symlink-lech"),
            ("cat-cuoi-trace", _fx_bc_p5a2(d0[:-3]), "pid-chua-thoat"), ("fd-la", _fx_bc_p5a2(d0[:i_w + 1] + ['100 read(9, "", 1) = 0'] + d0[i_w + 1:]), "fd-khong-ro"),
            ("gia-atime-khong-doi", _fx_bc_p5a2(atime={"mount": "relatime", "doi_chung": [5, 5], "tep": []}), "atime-mau-thuan"), ("chi-atime", _fx_bc_p5a2(atime={"mount": "relatime", "doi_chung": [5, 9], "tep": [["t_w", "/k/ops/x.py", 1, 2]]}), "chenh-lech-atime"),
            ("khac-mount", _fx_bc_p5a2(atime={"mount": "relatime", "doi_chung": [5, 9], "cung_mount": False, "tep": []}), "atime-khac-mount"), ("mount-la", _fx_bc_p5a2(atime={"mount": "la", "doi_chung": [5, 9], "tep": []}), "atime-mount-la"),
            ("strictatime-khong-doi", _fx_bc_p5a2(atime={"mount": "strictatime", "doi_chung": [5, 9], "tep": [["t_w", "/k/w.txt", 1, 1]]}), "chenh-lech-atime"), ("thieu-id-atime", _fx_bc_p5a2(atime={"mount": "relatime", "doi_chung": [5, 9], "tep": [["t_la", "/k/w.txt", 1, 2]]}), "ca-ngoai-manifest"),
            ("thieu-id-luot", _fx_bc_p5a2(thu_tu=["t_x", "t_y", "t_z"]), "thu-tu-khong-hop-le"), ("dao-thu-tu-khai", _fx_bc_p5a2(thu_tu=["t_w", "t_z", "t_y", "t_x"]), "thu-tu-lech")):
        tp = dung_ban_do(_fx_man_p5a2(), bc)["thanh_phan"]
        _dam(loai in [b[0] for b in tp["bat_dinh"]] and not tp["hop_le"] and tp["anh_xa"] is None, f"{ten}: {tp['bat_dinh']}")
        if ten == "chi-atime":
            _dam(["/k/ops/x.py", "/k/ops/x.py", "doc"] in tp["canh_tep"]["t_w"], "chi-atime phai giu canh duong")

def r01_atime():
    bc = _fx_bc_p5a2()
    bc["luot"][1]["trace"] = bc["luot"][1]["trace"].replace('200 openat(AT_FDCWD, "/k/tmp/T", O_RDONLY) = 3', '200 openat(AT_FDCWD, "/k/only_dao.cfg", O_RDONLY) = 3')
    bc["luot"][0]["atime"]["tep"].append(["t_z", "/k/ops/x.py", 1, 1])
    tp = dung_ban_do(_fx_man_p5a2(), bc)["thanh_phan"]
    _dam(tp["hop_le"] and not tp["bat_dinh"], tp["bat_dinh"])
    _dam(["/k/only_dao.cfg", "/k/only_dao.cfg", "doc"] in tp["canh_tep"]["t_y"], "hop canh tu luot dao")
    _dam(["/k/ops/x.py", "/k/ops/x.py", "meta"] in tp["canh_tep"]["t_z"], "giu canh meta strace")
    _dam(["goc", "t_z", "/k/ops/x.py", "chi-strace-meta"] in tp["doi_chieu_atime"], tp["doi_chieu_atime"])
    _dam(["dao", "t_w", "/k/w.txt", "chi-strace-relatime"] in tp["doi_chieu_atime"], tp["doi_chieu_atime"])
    _dam(tp["anh_xa"]["m3"]["ly_do"] == ["nap-ngoai-cua-so"], tp["anh_xa"]["m3"])
    _dam(["/k/only_dao.cfg", "/k/only_dao.cfg", "doc"] not in dung_ban_do(_fx_man_p5a2(), {"luot": [bc["luot"][0]]})["thanh_phan"]["canh_tep"]["t_y"], "bo luot dao")
    _dam(not dung_ban_do(_fx_man_p5a2(), {"luot": [bc["luot"][2]]})["thanh_phan"]["hop_le"], "thieu luot du")
    bo_meta = json.loads(json.dumps(bc))
    for l_item in bo_meta["luot"]:
        l_item["trace"] = re.sub(r"(?m)^.*/k/ops/x\.py.*\n", "", l_item["trace"])
    _dam("dich-khong-cham" in [b[0] for b in dung_ban_do(_fx_man_p5a2(), bo_meta)["thanh_phan"]["bat_dinh"]], "bo meta lam do")

def r_dong_lop_f01_f07():
    """Bảng đóng lớp F01–F07 (23 biểu hiện + F02–F06 lượt 2)."""
    def chen(bc, ca, dong):
        tr = bc["luot"][0]["trace"]; tag = next(x for x in tr.splitlines() if f'/ra/{ca}"' in x)
        bc["luot"][0]["trace"] = tr.replace(tag, dong + "\n" + tag)
    m = _fx_man_p5a2(); m["dot_bien"].update(mx={"tep": "X.cfg", "dich": "t_x"}, my={"tep": "Y.cfg", "dich": "t_y"})
    bc = _fx_bc_p5a2(man=m)
    bc["luot"][0]["trace"] = bc["luot"][0]["trace"].replace("/k/tmp/T", "/k/temp")
    for ca, dong in (("t_x", '100 openat(AT_FDCWD, "/k/X.cfg", O_RDONLY) = 6'), ("t_y", '100 openat(AT_FDCWD, "/k/Y.cfg", O_RDONLY) = 7'), ("t_z", '100 openat(AT_FDCWD, "/k/tmp/T", O_RDONLY) = 8')): chen(bc, ca, dong)
    tp = dung_ban_do(m, bc)["thanh_phan"]
    _dam(tp["hop_le"] and tp["anh_xa"]["mx"]["ca"] == ["t_x", "t_y", "t_z"] == tp["anh_xa"]["my"]["ca"], "F01")
    m = _fx_man_p5a2(); m["dot_bien"]["link"] = {"tep": "lnk/f", "dich": "t_y"}
    bc = _fx_bc_p5a2(man=m)
    chen(bc, "t_w", '100 openat(AT_FDCWD, "/k/tmp", O_RDONLY|O_DIRECTORY) = 6\n100 getdents64(6, 0x55, 32768) = 72\n100 openat(AT_FDCWD, "/k/data/f", O_RDONLY) = 7')
    tp = dung_ban_do(m, bc)["thanh_phan"]
    _dam(tp["hop_le"] and any(e[:2] == ["t_x", "t_w"] for e in tp["canh_ca"]) and tp["anh_xa"]["m2"]["ca"] == ["t_x", "t_y", "t_z", "t_w"] and "t_w" in tp["anh_xa"]["link"]["ca"], "F02")
    m_al = _fx_man_p5a2(); m_al["bi_danh"] = {"/k/data/f": "i42", "/k/other": "i42"}; m_al["dot_bien"].update(other={"tep": "other", "dich": "t_y"}, link={"tep": "lnk/f", "dich": "t_y"})
    tp_al, bc_al = dung_ban_do(m_al, _fx_bc_p5a2(man=m_al))["thanh_phan"], _fx_bc_p5a2(man=m_al)
    chen(bc_al, "t_w", '100 openat(AT_FDCWD, "/k/other", O_RDONLY) = 8')
    _dam(tp_al["hop_le"] and tp_al["anh_xa"]["other"]["ca"] == ["t_x", "t_y", "t_z"] and "t_w" in dung_ban_do(m_al, bc_al)["thanh_phan"]["anh_xa"]["link"]["ca"] and {"/k/data/f", "i42"} <= _giai_duong_tap("/k/other", _FX_SL, m_al["bi_danh"])[1] and "i42" in _giai_duong_tap("/k/data/f", _FX_SL, m_al["bi_danh"], rev_bd={})[1] and "/k/w.txt" not in _giai_duong_tap("/k/other", _FX_SL, m_al["bi_danh"])[1], "F02 alias")
    m_ng = _fx_man_p5a2(); m_ng["dot_bien"]["ngoai"] = {"tep": "data/khac", "dich": "t_w"}
    bc_ng = _fx_bc_p5a2(man=m_ng); chen(bc_ng, "t_w", '100 openat(AT_FDCWD, "/k/data/khac", O_RDONLY) = 8')
    _dam(dung_ban_do(m_ng, bc_ng)["thanh_phan"]["anh_xa"]["ngoai"]["ca"] == ["t_w"], "F02 ngoai")
    m_ng["symlink"]["/k/vong"], m_ng["dot_bien"]["vong"] = "/k/vong", {"tep": "vong/a", "dich": "t_x"}
    _dam("duong-khong-giai" in [b[0] for b in dung_ban_do(m_ng, bc_ng)["thanh_phan"]["bat_dinh"]], "F02 vong")
    m_pr, bc_pr = _fx_man_p5a2(), _fx_bc_p5a2()
    bc_pr["luot"][0]["trace"] = bc_pr["luot"][0]["trace"].replace('100 close(3) = 0', '100 openat(AT_FDCWD, "/k/ops", O_RDONLY|O_DIRECTORY) = 7\n100 getdents64(7, 0x55, 32768) = 72\n100 close(7) = 0\n100 close(3) = 0', 1)
    tp_pr = dung_ban_do(m_pr, bc_pr)["thanh_phan"]
    _dam(tp_pr["hop_le"] and tp_pr["anh_xa"]["m1"]["ca"] == m_pr["ca"] and "nap-ngoai-cua-so" in tp_pr["anh_xa"]["m1"]["ly_do"], "F02 preload")
    for k in ("H", "tree", "nguon", "so_manh", "sha256_test", "van_tay_kiem_ke", "phien_ban"):
        mk = _fx_man_p5a2(); mk.pop(k)
        _dam(["manifest-thieu-khoa", k] in dung_ban_do(mk, _fx_bc_p5a2())["thanh_phan"]["bat_dinh"], k)
    mk = _fx_man_p5a2(); mk["nguon"].pop("harness_sha")
    _dam(["manifest-thieu-khoa", "nguon.harness_sha"] in dung_ban_do(mk, _fx_bc_p5a2())["thanh_phan"]["bat_dinh"], "F03 nguon")
    for tag, mk in (("H", dict(_fx_man_p5a2(), H="3" * 40)), ("sl", {**_fx_man_p5a2(), "symlink": {"/k/lnk": "/k/other"}}), ("bd", {**_fx_man_p5a2(), "bi_danh": {"/k/data/f": "i42"}}), ("ca", {**_fx_man_p5a2(), "ca": list(reversed(_fx_man_p5a2()["ca"]))})):
        tp_s = dung_ban_do(mk, _fx_bc_p5a2())["thanh_phan"]
        _dam(not tp_s["hop_le"] and tp_s["anh_xa"] is None and {"khoa-luot-lech", "khoa-atime-lech"} <= {b[0] for b in tp_s["bat_dinh"]}, f"F03 {tag}")
    for tag, fn, why in (
        ("bo-khoa-luot", lambda b: [b["luot"][0].pop(k) for k in (*_KHOA_DONG_BO, "khoa")], "khoa-luot-lech"), ("bo-khoa-atime", lambda b: [b["luot"][0]["atime"].pop(k) for k in (*_KHOA_DONG_BO, "khoa")], "khoa-atime-lech"),
        ("thieu-khoa-luot", lambda b: b["luot"][0].pop("khoa"), "khoa-luot-lech"), ("thieu-khoa-atime", lambda b: b["luot"][0]["atime"].pop("khoa"), "khoa-atime-lech"),
        ("sm-bool", lambda b: b["luot"][0].__setitem__("so_manh", True), "khoa-luot-lech"), ("sm-float", lambda b: b["luot"][0].__setitem__("so_manh", 8.0), "khoa-luot-lech"),
        ("pb-str", lambda b: b["luot"][0]["atime"].__setitem__("phien_ban", "1"), "khoa-atime-lech"), ("H-lech", lambda b: b["luot"][0].__setitem__("H", "0" * 40), "khoa-luot-lech"),
        ("ng-bool", lambda b: b["luot"][0].__setitem__("nguon", {**b["luot"][0]["nguon"], "x": True}), "khoa-luot-lech"), ("thieu-atime", lambda b: b["luot"][0].pop("atime"), "thieu-atime"),
        ("atime-thieu-tep", lambda b: b["luot"][0]["atime"].pop("tep"), "atime-thieu-tep"), ("atime-khac-mount", lambda b: b["luot"][0]["atime"].__setitem__("cung_mount", 0), "atime-khac-mount"),
        ("atime-doi-chung-giam", lambda b: b["luot"][0]["atime"].update(mount="noatime", doi_chung=[9, 5]), "atime-doi-chung-giam"), ("noatime-up", lambda b: b["luot"][0]["atime"].update(mount="noatime", doi_chung=[5, 5]), "atime-mau-thuan"),
        ("thieu-ma-atime", lambda b: b["luot"][0]["atime"].pop("ma_luot"), "thieu-ma-luot"), ("trung-ma-atime", lambda b: b["luot"][0]["atime"].__setitem__("ma_luot", "L-goc"), "luot-khong-tach-biet"),
        ("thieu-luot-dao", lambda b: b["luot"].pop(1), "thieu-luot-dao"), ("thieu-co-lap", lambda b: b["luot"].pop(-1), "thieu-co-lap"),
        ("thieu-cache-lanh-am", lambda b: b["luot"][1].__setitem__("cache", "lanh"), "thieu-cache-lanh-am"), ("luot-khong-tach-biet", lambda b: b["luot"][1].__setitem__("ma_luot", "L-goc"), "luot-khong-tach-biet"),
        ("thieu-phi-quan-sat", lambda b: b.pop("phi_quan_sat"), "thieu-phi-quan-sat")):
        bc = _fx_bc_p5a2(); fn(bc); tp = dung_ban_do(_fx_man_p5a2(), bc)["thanh_phan"]
        _dam(not tp["hop_le"] and tp["anh_xa"] is None and why in [b[0] for b in tp["bat_dinh"]], tag)
    bc_bc = _fx_bc_p5a2(); bc_bc["luot"][0]["atime"].update(doi_chung=[], tep=[["t_y", "/k/unique", 1, 2]])
    tp_bc = dung_ban_do(_fx_man_p5a2(), bc_bc)["thanh_phan"]
    _dam(not tp_bc["hop_le"] and "atime-khong-hop-le" in [b[0] for b in tp_bc["bat_dinh"]] and ["/k/unique", "/k/unique", "doc"] in tp_bc["canh_tep"]["t_y"], "F04 badctrl")
    _dam("manifest-khong-hop-le" in kiem_goi(dung_ban_do(_fx_man_p5a2(), _fx_bc_p5a2()), None) and not _bang_kieu({"a": [True]}, {"a": [1]}) and not _bang_kieu({"a": [1.0]}, {"a": [1]}), "F03 null/kieu")
    m, them = _fx_man_p5a2(), [["t_w", "t_x", "global"]]
    g = dung_ban_do(m, _fx_bc_p5a2(), them); neo = tao_neo(g["thanh_phan"]["manifest"], g["thanh_phan"]["bang_chung"], them)
    def sua_goi(fn):
        t = json.loads(json.dumps(g["thanh_phan"])); fn(t); return kiem_goi(dong_goi(t), m, neo)
    _dam(kiem_goi(g, m, neo) == [] and "neo-canh-them-lech" in sua_goi(lambda t: t["canh_bao_thu"].clear()), "F05 extra")
    _dam("neo-canh-them-lech" in sua_goi(lambda t: t["canh_bao_thu"][0].__setitem__(2, "khac")), "F05 reason")
    _dam("neo-bang-chung-lech" in sua_goi(lambda t: ([l_i.__setitem__("trace", "\n".join(s for s in l_i["trace"].split("\n") if "/k/khong_co" not in s)) for l_i in t["bang_chung"]["luot"]], t["canh_tep"]["t_z"].remove(["/k/khong_co", "/k/khong_co", "vang"]))), "F05 trace")
    _dam("neo-phi-lech" in sua_goi(lambda t: (t["phi_quan_sat"].__setitem__("a_s", 1.0), t["bang_chung"]["phi_quan_sat"].__setitem__("a_s", 1.0))), "F05 phi")
    for tag, fn in (
        ("nested", lambda mm, bb: bb.__setitem__("doi_chung", {"A": "TEST_A", "A2": "TEST_B"})), ("buffer", lambda mm, bb: bb["luot"][0].__setitem__("trace", bb["luot"][0]["trace"].replace('"w", 1', '"TEST_READ", 1'))),
        ("co_lap", lambda mm, bb: bb["luot"][2].__setitem__("co_lap", {"doi_chung": "TEST_A"})), ("cost", lambda mm, bb: bb["phi_quan_sat"].__setitem__("TEST_A", 1)),
        ("source", lambda mm, bb: mm["nguon"].__setitem__("doi_chung", "TEST_A")), ("atime", lambda mm, bb: bb["luot"][0]["atime"]["tep"].append(["t_x", "/k/extra", {"A": "TEST_A"}, 2])),
        ("bad_order", lambda mm, bb: bb["luot"][0].__setitem__("thu_tu", ["TEST_A"]))):
        mm, bb = _fx_man_p5a2(), _fx_bc_p5a2(); fn(mm, bb); g_cn = dung_ban_do(mm, bb)
        _dam((g_cn["thanh_phan"]["hop_le"] if tag == "buffer" else not g_cn["thanh_phan"]["hop_le"]) and "TEST_" not in _chuan(g_cn).decode("utf-8"), f"F06 {tag}")
    _dam(any(x.startswith("trace-chua-loc:") for x in sua_goi(lambda t: t["bang_chung"]["luot"][0].__setitem__("trace", t["bang_chung"]["luot"][0]["trace"].replace('"", 1', '"TEST_READ", 1')))), "F06 loc")

def r_cli_xay_kiem():
    with tempfile.TemporaryDirectory(prefix="g5_p5a2_") as tmp:
        t = Path(tmp)
        def ghi(n, v): p = t / n; p.write_bytes(_chuan(v)); return str(p)
        p_man, p_bc, p_ra, p_ra2, p_neo = ghi("m.json", _fx_man_p5a2()), ghi("bc.json", _fx_bc_p5a2()), str(t / "goi.json"), str(t / "goi2.json"), str(t / "neo.json")
        def chay_cli(*args):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()): return main(list(args)), buf.getvalue()
        _dam(chay_cli("xay", "--manifest", p_man, "--bang-chung", p_bc, "--ra", p_ra, "--xuat-neo", p_neo)[0] == 0 and chay_cli("xay", "--manifest", p_man, "--bang-chung", p_bc, "--ra", p_ra2)[0] == 0, "xay rc=0")
        goc_bytes = Path(p_ra).read_bytes()
        _dam(goc_bytes == Path(p_ra2).read_bytes() and chay_cli("xay", "--manifest", p_man, "--bang-chung", p_bc, "--ra", p_ra)[0] == 2 and Path(p_ra).read_bytes() == goc_bytes, "cam ghi de")
        trong_kho = _GOC_KHO / "_khong_duoc_ghi_p5a2.json"
        _dam(chay_cli("xay", "--manifest", p_man, "--bang-chung", p_bc, "--ra", str(trong_kho))[0] == 2 and not trong_kho.exists(), "cam ghi trong cay")
        rc, out = chay_cli("kiem", "--goi", p_ra, "--manifest", p_man, "--neo", p_neo)
        _dam(rc == 0 and json.loads(out)["che_do"] == "neo-doc-lap", out)
        p_th, p_gx, p_nx = ghi("th.json", [["t_w", "t_x", "global"]]), str(t / "gx.json"), str(t / "nx.json")
        _dam(chay_cli("xay", "--manifest", p_man, "--bang-chung", p_bc, "--canh-them", p_th, "--ra", p_gx, "--xuat-neo", p_nx)[0] == 0 and chay_cli("kiem", "--goi", p_gx, "--manifest", p_man, "--neo", p_nx)[0] == 0 and "neo-canh-them-lech" in json.loads(chay_cli("kiem", "--goi", p_ra, "--manifest", p_man, "--neo", p_nx)[1])["loi"], "F05 cli")
        _dam(chay_cli("kiem", "--goi", p_ra, "--manifest", ghi("null.json", None))[0] == 1 and chay_cli("kiem", "--goi", p_ra, "--manifest", ghi("mk.json", dict(_fx_man_p5a2(), H="0" * 40)))[0] == 1, "manifest")
        for ten, sua, mong in (("bg", lambda g: g.__setitem__("bam_goi", ("1" if g["bam_goi"][0] != "1" else "0") + g["bam_goi"][1:]), ["bam-goi-lech"]),
                               ("bt", lambda g: (g["bam"].__setitem__("canh_ca", "0" * 64), g.__setitem__("bam_goi", _bam(g["bam"]))), ["bam-lech:canh_ca"])):
            g = json.loads(goc_bytes); sua(g)
            rc, out = chay_cli("kiem", "--goi", ghi(f"{ten}.json", g))
            _dam(rc == 1 and json.loads(out)["loi"] == mong, f"F07 {ten}: {rc} {out}")
        g = json.loads(goc_bytes); g["thanh_phan"]["thu_tu"].reverse()
        _dam(chay_cli("kiem", "--goi", ghi("dao.json", dong_goi(g["thanh_phan"])))[0] == 1, "sai thu tu bam lai")
        p_bd, p_gbd = ghi("bc_bd.json", _fx_bc_p5a2(atime={"mount": "relatime", "cung_mount": True, "doi_chung": [5, 5], "tep": [["t_w", "/k/w.txt", 1, 2]]})), str(t / "gbd.json")
        _dam(chay_cli("xay", "--manifest", p_man, "--bang-chung", p_bd, "--ra", p_gbd)[0] == 1 and chay_cli("kiem", "--goi", p_gbd)[0] == 1, "bat dinh")


def _fx_neo_du():
    kkc = {str(i): [f"ca_{i}_dich", f"ca_{i}_phu"] for i in range(8)}
    return {"workflow": "ci.yml", "workflow_sha": "a" * 40, "che_do": "du", "nen_os": "ubuntu", "lenh": "python ops/cong_cu_test.py",
            "sha": "b" * 40, "dau_kiem_ke": _bam(kkc), "audit_tron": False, "audit_fingerprint": "c" * 64, "kiem_ke_chuan": kkc}

def _fx_du(neo=None, manh_sua=None, **kw):
    neo = dict(_fx_neo_du() if neo is None else neo)
    kkc = neo["kiem_ke_chuan"]
    ng = {k: neo[k] for k in _KHOA_NGUON_DU}
    manh, bam_m = [], {}
    for i in range(8):
        kk = list(kkc[str(i)])
        m = {"manh": i, "hop_le": True, "tien_kiem": True, "nen": "xanh", "bo_qua_moi_truong": False, "che_do": "du",
             "kiem_ke": list(kk), "dot_bien": [{"ten": f"db_{i}", "dich": kk[0], "bkcon": list(kk)}], "dien_gia": False}
        if manh_sua and i in manh_sua: manh_sua[i](m)
        m["bam"] = _bam_manh(m)
        manh.append(m); bam_m[str(i)] = m["bam"]
    ds_ca = [c for m in manh for c in m["kiem_ke"]]
    d = {"nguon": ng, "manh": manh, "gom": {"hop_le": True, "rc": 0, "che_do": "du", "bam_manh": _bam(bam_m)},
         "danh_sach_ca": ds_ca, "trang_thai": {c: "DAT" for c in ds_ca}, "log_nghiep_vu": "log-v1", "rc": 0, "phi_quan_sat": {"giay": 0.0}}
    d.update(kw)
    d["bam"] = _bam_du(d)
    return d

def r02_e2():
    """Tám mảnh đúng nguồn xanh; BKCON thiếu ca đỏ e2; chặn null/sai lệnh, cắt kiểm kê, trường lạ lồng nhau, sai nền/tiền kiểm/gom."""
    neo = _fx_neo_du()
    _dam(kiem_duong_du(_fx_du(neo), neo) == [], "8 manh dung nguon phai xanh")
    # F01: null/sai giá trị và sai lệnh (echo ok, python -c, pythonX, --help, --manh 0) ở cả neo và dữ liệu phải bị chặn
    for k, val in (("workflow_sha", None), ("sha", None), ("audit_fingerprint", None), ("dau_kiem_ke", None), ("nen_os", "windows"), ("lenh", ""), ("lenh", "echo ok"), ("lenh", 'python -c "pass" ops/cong_cu_test.py'), ("lenh", "pythonX ops/cong_cu_test.py"), ("lenh", "python ops/cong_cu_test.py --help"), ("lenh", "python ops/cong_cu_test.py --manh 0")):
        n_bad = dict(neo, **{k: val}); d_bad = _fx_du(neo); d_bad["nguon"][k] = val; d_bad["bam"] = _bam_du(d_bad)
        _dam(kiem_duong_du(d_bad, n_bad), f"F01 {k}={val} phai do")
    d_e2 = _fx_du(neo, manh_sua={3: lambda m: m["dot_bien"][0].__setitem__("bkcon", ["ca_3_dich"])})
    _dam("e2-thieu-ca:3:db_3" in kiem_duong_du(d_e2, neo), "BKCON thieu ca phai do e2")
    d_e2_thua = _fx_du(neo, manh_sua={3: lambda m: m["dot_bien"][0]["bkcon"].append("ca_thua_ngoai_kk")})
    _dam("e2-ca-thua:3:db_3" in kiem_duong_du(d_e2_thua, neo), "F08 BKCON thua ca phai do")
    d_kk = _fx_du(neo, manh_sua={2: lambda m: (m.__setitem__("kiem_ke", ["ca_2_dich"]), m["dot_bien"][0].__setitem__("bkcon", ["ca_2_dich"]))})
    _dam("kiem-ke-lech:2" in kiem_duong_du(d_kk, neo), "F02 cat kiem_ke+bkcon phai do")
    d_db = _fx_du(neo, manh_sua={1: lambda m: m["dot_bien"][0].__setitem__("che_do_phu", "dich")})
    _dam("dot-bien-hong:1" in kiem_duong_du(d_db, neo), "F02 truong la dot_bien phai do")
    for sua, ma in ((lambda d: d["nguon"].__setitem__("audit_tron", True), "tron-audit"),
                    (lambda d: d["nguon"].__setitem__("audit_fingerprint", "f" * 64), "nguon-lech:audit_fingerprint"),
                    (lambda d: d["nguon"].__setitem__("che_do_phu", "dich"), "nguon-truong-la"),
                    (lambda d: d["gom"].__setitem__("che_do_phu", "dich"), "gom-khong-hop-le"),
                    (lambda d: d["gom"].__setitem__("bam_manh", "0" * 64), "gom-bam-manh-lech"),
                    (lambda d: d["manh"][0].__setitem__("dien_gia", True), "dien-ket-qua-gia:0"),
                    (lambda d: d["manh"][0].__setitem__("nen", "do"), "manh-nen-do:0"),
                    (lambda d: d["manh"][0].__setitem__("tien_kiem", False), "manh-nen-do:0"),
                    (lambda d: d["manh"][0].__setitem__("bo_qua_moi_truong", True), "manh-bo-qua:0"),
                    (lambda d: d["manh"][0].__setitem__("che_do", "nhanh"), "manh-che-do-sai:0"),
                    (lambda d: d["manh"][0].__setitem__("bam", "0" * 64), "manh-bam-lech:0")):
        d = _fx_du(neo); sua(d); d["bam"] = _bam_du(d)
        _dam(ma in kiem_duong_du(d, neo), f"thieu chan {ma}")
    d_cat = _fx_du(neo); d_cat["manh"].pop(); d_cat["bam"] = _bam_du(d_cat)
    _dam("thieu-manh:7" in kiem_duong_du(d_cat, neo), "cat manh 7 phai do")

def r03_luu():
    """Hai kho độc lập; lưu 3 pha (.json -> .idx.json -> .ok); lỗi đọc lại SHA/kho2/chỉ mục chặn phục hồi; hỏng 1 bản sau .ok phục hồi."""
    goi = dung_ban_do(_fx_man_p5a2(), _fx_bc_p5a2())
    with tempfile.TemporaryDirectory(prefix="g5_p5a3_luu_") as tmp:
        goc = Path(tmp)
        nguon_tam, kho1, kho2 = goc / "nguon_tam", goc / "kho1", goc / "kho2"
        nguon_tam.mkdir(); (nguon_tam / "goi.json").write_bytes(_chuan(goi))
        for a, b in ((kho1, kho1), (kho1, kho1 / "con"), (kho1 / "con", kho1), (_GOC_KHO / "tam_cam", kho2)):
            try: luu_hai_ban("mau-cam", goi, a, b); raise AssertionError(f"phai chan {a} vs {b}")
            except ValueError: pass
        # F04+F06: (1) lệch SHA cùng kích thước ở kho2 khi đọc lại dữ liệu; (2) lệch đọc lại chỉ mục ở kho2 -> lưu lỗi VÀ phục hồi bị chặn
        def _doi_byte(b): return bytes([b[0] ^ 1]) + b[1:]
        for mid, hook in (("mau-sha-k2", lambda p: _doi_byte(p.read_bytes()) if p.parent == kho2.resolve() and p.name.endswith(".json") and not p.name.endswith(".idx.json") else p.read_bytes()),
                          ("mau-idx-k2", lambda p: b"lech" if p.parent == kho2.resolve() and p.name.endswith(".idx.json") else p.read_bytes())):
            try: luu_hai_ban(mid, goi, kho1, kho2, _doc_lai=hook); raise AssertionError(f"phai chan {mid}")
            except ValueError: pass
            _dam(not (kho1 / f"{mid}.ok").exists() and not (kho2 / f"{mid}.ok").exists(), f"{mid} khong duoc ghi .ok")
            _dam(not phuc_hoi_hai_ban(mid, kho1, kho2)["hop_le"], f"{mid} phuc hoi phai bi chan")
        kq = luu_hai_ban("mau-01", json.loads((nguon_tam / "goi.json").read_text(encoding="utf-8")), kho1, kho2)
        _dam(kq["hop_le"] and kq["xac_nhan"], f"luu that bai: {kq}")
        try: luu_hai_ban("mau-01", goi, kho1, kho2); raise AssertionError("phai chan ghi de")
        except FileExistsError: pass
        shutil.rmtree(nguon_tam)
        ph0 = phuc_hoi_hai_ban("mau-01", kho1, kho2)
        _dam(ph0["hop_le"] and ph0["trang_thai"] == "du-hai-ban" and ph0["du_lieu"]["thanh_phan"]["canh_ca"] == goi["thanh_phan"]["canh_ca"] and ph0["du_lieu"]["thanh_phan"]["phi_quan_sat"] == goi["thanh_phan"]["phi_quan_sat"], "ph0")
        (kho1 / "mau-01.json").write_bytes(b"{corrupt")
        ph1 = phuc_hoi_hai_ban("mau-01", kho1, kho2)
        _dam(ph1["hop_le"] and ph1["da_phuc_hoi"] and ph1["trang_thai"] == "phuc-hoi-tu-kho2" and "kho1:du-lieu-hong" in ph1["canh_bao"], "ph1")
        (kho2 / "mau-01.json").write_bytes(b"{corrupt2")
        _dam(not phuc_hoi_hai_ban("mau-01", kho1, kho2)["hop_le"], "hong ca 2 phai chan")
        for i, kho_hong in enumerate((kho1, kho2)):
            mid = f"mau-idx-{i}"; luu_hai_ban(mid, goi, kho1, kho2); (kho_hong / f"{mid}.idx.json").unlink()
            _dam(not phuc_hoi_hai_ban(mid, kho1, kho2)["hop_le"], f"mat chi muc 1 ben {i}")
            mid2 = f"mau-xn-{i}"; luu_hai_ban(mid2, goi, kho1, kho2); (kho_hong / f"{mid2}.ok").unlink()
            _dam(not phuc_hoi_hai_ban(mid2, kho1, kho2)["hop_le"], f"mat .ok 1 ben {i}")
        luu_hai_ban("mau-05", goi, kho1, kho2); khac = _chuan({"khac": True})
        (kho2 / "mau-05.json").write_bytes(khac)
        (kho2 / "mau-05.idx.json").write_bytes(_chuan({"goi_id": "mau-05", "tep": "mau-05.json", "kich_thuoc": len(khac), "sha256": _bam(khac)}))
        (kho2 / "mau-05.ok").write_bytes(_chuan({"goi_id": "mau-05", "sha256": _bam(khac), "xac_nhan": True}))
        _dam("hai-ban-lech-noi-dung" in phuc_hoi_hai_ban("mau-05", kho1, kho2)["loi"], "hai ban lech phai chan")

def r04_aa():
    """Đối chiếu A/A' dùng kiểm bản đồ P5a2 khớp nguồn; chặn thiếu/lệch nguồn F09, bỏ qua neo F10, sai kiểu F03, mâu thuẫn F07, lật trạng thái/thứ tự/rc/mảnh/băm."""
    neo = _fx_neo_du()
    a, ap = _fx_du(neo), _fx_du(neo, phi_quan_sat={"giay": 1.25})
    ca_ds = a["danh_sach_ca"]
    man_ok = {**_fx_man_p5a2(), "H": neo["sha"], "van_tay_kiem_ke": neo["dau_kiem_ke"], "lenh": neo["lenh"], "ca": list(ca_ds),
              "dot_bien": {"m1": {"tep": "w.txt", "dich": ca_ds[0]}, "m2": {"tep": "w.txt", "dich": ca_ds[-1]}, "m3": {"tep": "ops/cong_cu_test.py", "dich": ca_ds[1]}}}
    km = {**{k: man_ok[k] for k in _KHOA_DONG_BO}, "nguon": dict(man_ok["nguon"]), "khoa": _bam(man_ok)}
    op_ca = {c: [f'PID openat(AT_FDCWD, "/k/w.txt", O_RDONLY) = 5', 'PID close(5) = 0'] for c in ca_ds}
    at = lambda c, ma, d: {**km, "ma_luot": ma, "mount": "relatime", "cung_mount": True, "doi_chung": [5, 9], "tep": [[c, "/k/w.txt", d, 2]]}
    bc_ok = {"luot": [{**km, "ten": "goc", "ma_luot": "L-goc", "cache": "lanh", "thu_tu": list(ca_ds), "trace": _trace_luot("100", [(c, op_ca[c]) for c in ca_ds]), "atime": at(ca_ds[0], "A-goc", 1)},
                      {**km, "ten": "dao", "ma_luot": "L-dao", "cache": "am", "thu_tu": list(reversed(ca_ds)), "trace": _trace_luot("200", [(c, op_ca[c]) for c in reversed(ca_ds)]), "atime": at(ca_ds[0], "A-dao", 2)},
                      *[{**km, "ten": f"co_lap_{c}", "ma_luot": f"L-{c}", "co_lap": True, "thu_tu": [c], "trace": _trace_luot(str(300 + i), [(c, op_ca[c])]), "atime": at(c, f"A-{c}", 1)} for i, c in enumerate(ca_ds)]],
             "phi_quan_sat": {"a_s": 10.0, "a2_s": 12.0}}
    goi, goi_khac = dung_ban_do(man_ok, bc_ok), dung_ban_do(_fx_man_p5a2(), _fx_bc_p5a2())
    kq = doi_chieu_aa(a, ap, neo, goi_ban_do=goi)
    _dam(kq["hop_le"] and kq["phi_quan_sat"] == {"giay": 1.25}, f"aa xanh that bai: {kq}")
    # F09: gói bản đồ hợp lệ nhưng khác nguồn/kiểm kê/ca với A/A' phải bị chặn
    loi_f09 = doi_chieu_aa(a, ap, neo, goi_ban_do=goi_khac)["loi"]
    _dam("ban-do:sha-lech-nguon" in loi_f09 and "ban-do:ca-lech-nguon" in loi_f09, f"F09 phai chan goi khac nguon: {loi_f09}")
    # F10: truyền manifest/neo độc lập nhưng thiếu --goi phải bị chặn
    _dam("ban-do:thieu-goi" in doi_chieu_aa(a, ap, neo, man_ngoai=None, neo_ban_do=None)["loi"], "F10 phai chan thieu goi")
    goi_hong = json.loads(_chuan(goi)); goi_hong["bam_goi"] = "0" * 64
    _dam(any(e.startswith("ban-do:") for e in doi_chieu_aa(a, ap, neo, goi_ban_do=goi_hong)["loi"]), "goi ban do hong")
    _dam(any(e.startswith("ban-do:") for e in doi_chieu_aa(a, ap, neo, goi_ban_do=None)["loi"]), "F03 goi_ban_do=None")
    a_hong = _fx_du(neo, manh_sua={0: lambda m: m.__setitem__("nen", "do")})
    _dam(any(e.startswith("a:") for e in doi_chieu_aa(a_hong, ap, neo)["loi"]), "A hong phai do")
    # F03: xóa khóa bắt buộc hoặc truyền danh_sach_ca=[None,"x"] / manh=1 / trùng mảnh / phí tràn không ném ngoại lệ và phải chặn
    for k in ("danh_sach_ca", "trang_thai", "log_nghiep_vu", "phi_quan_sat"):
        ax, apx = json.loads(_chuan(a)), json.loads(_chuan(ap)); del ax[k]; del apx[k]; ax["bam"] = _bam_du(ax); apx["bam"] = _bam_du(apx)
        _dam(not doi_chieu_aa(ax, apx, neo)["hop_le"], f"F03 xoa {k}")
    for sua in (lambda d: d.__setitem__("danh_sach_ca", [None, "x"]), lambda d: d.__setitem__("manh", 1),
                lambda d: d["manh"].append({"manh": 0}), lambda d: d.__setitem__("phi_quan_sat", {"giay": 10**400})):
        apx = json.loads(_chuan(ap)); sua(apx); apx["bam"] = _bam_du(apx)
        _dam(not doi_chieu_aa(a, apx, neo)["hop_le"], "F03 sai kieu/trung manh/phi tran khong duoc loi")
    # F07: cả A và A' cùng rc=1 khi gom xanh rc=0, hoặc cùng có ca DO khi mảnh xanh -> phải chặn
    for sua in (lambda d: d.__setitem__("rc", 1), lambda d: d["trang_thai"].__setitem__("ca_0_dich", "DO")):
        ax, apx = json.loads(_chuan(a)), json.loads(_chuan(ap)); sua(ax); sua(apx); ax["bam"] = _bam_du(ax); apx["bam"] = _bam_du(apx)
        _dam(not doi_chieu_aa(ax, apx, neo)["hop_le"], "F07 mau thuan noi bo phai chan")
    ap_tt = json.loads(_chuan(ap)); ap_tt["trang_thai"]["ca_0_dich"] = "DO"; ap_tt["bam"] = _bam_du(ap_tt)
    _dam(ap_tt["trang_thai"] != a["trang_thai"] and "aa-trang-thai-lech" in doi_chieu_aa(a, ap_tt, neo)["loi"], "lat trang thai")
    ap_dt = json.loads(_chuan(ap)); ap_dt["danh_sach_ca"].reverse(); ap_dt["bam"] = _bam_du(ap_dt)
    _dam("aa-thu-tu-lech" in doi_chieu_aa(a, ap_dt, neo)["loi"], "dao thu tu")
    ap_rc = json.loads(_chuan(ap)); ap_rc["rc"] = 1; ap_rc["bam"] = _bam_du(ap_rc)
    _dam(ap_rc["gom"]["hop_le"] is True and "aa-rc-lech" in doi_chieu_aa(a, ap_rc, neo)["loi"], "thay rc")
    ap_log = json.loads(_chuan(ap)); ap_log["log_nghiep_vu"] = "log-khac"; ap_log["bam"] = _bam_du(ap_log)
    _dam("aa-log-lech" in doi_chieu_aa(a, ap_log, neo)["loi"], "lech log")
    ap_cm = json.loads(_chuan(ap)); ap_cm["manh"].pop(); ap_cm["bam"] = _bam_du(ap_cm)
    loi_cm = doi_chieu_aa(a, ap_cm, neo)["loi"]
    _dam("aa-phan-hoach-lech" in loi_cm and "a_phay:thieu-manh:7" in loi_cm, "cat manh")
    ap_bm = json.loads(_chuan(ap)); ap_bm["bam"] = "0" * 64
    _dam("aa-bam-lech" in doi_chieu_aa(a, ap_bm, neo)["loi"], "sua bam")
    with tempfile.TemporaryDirectory(prefix="g5_p5a3_cli_") as tmp:
        t = Path(tmp)
        for ten, obj in (("a.json", a), ("ap.json", ap), ("neo.json", neo), ("goi.json", goi), ("null.json", None)):
            (t / ten).write_bytes(_chuan(obj))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main(["doi-chieu", "--a", str(t / "a.json"), "--a-phay", str(t / "ap.json"), "--neo-nguon", str(t / "neo.json"), "--goi", str(t / "goi.json")])
        _dam(rc == 0 and json.loads(buf.getvalue())["hop_le"], f"cli doi-chieu: {rc}")
        for idx_f11, bad_el in enumerate(({}, [])):
            g_f11 = json.loads(_chuan(goi)); g_f11["thanh_phan"]["manifest"]["ca"][0] = bad_el
            r_f11 = doi_chieu_aa(a, ap, neo, goi_ban_do=g_f11)
            _dam(not r_f11["hop_le"] and "ban-do:ca-lech-nguon" in r_f11["loi"], f"F11 api {bad_el}: {r_f11}")
            (t / f"f11_{idx_f11}.json").write_bytes(_chuan(g_f11))
        for args, nhan in ((["--goi", str(t / "null.json")], "F03 --goi null"), (["--manifest", str(t / "null.json"), "--neo", str(t / "null.json")], "F10 thieu --goi"),
                           (["--goi", str(t / "f11_0.json")], "F11 ca[0]={}"), (["--goi", str(t / "f11_1.json")], "F11 ca[0]=[]")):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc_bad = main(["doi-chieu", "--a", str(t / "a.json"), "--a-phay", str(t / "ap.json"), "--neo-nguon", str(t / "neo.json"), *args])
            _dam(rc_bad == 1 and json.loads(buf.getvalue())["hop_le"] is False, f"{nhan} phai rc=1 va JSON hop_le=False: {rc_bad}")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main(["luu", "--id", "cli-01", "--vao", str(t / "goi.json"), "--kho1", str(t / "k1"), "--kho2", str(t / "k2")])
        _dam(rc == 0 and json.loads(buf.getvalue())["xac_nhan"], f"cli luu: {rc}")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main(["phuc-hoi", "--id", "cli-01", "--kho1", str(t / "k1"), "--kho2", str(t / "k2")])
        _dam(rc == 0 and json.loads(buf.getvalue())["hop_le"], f"cli phuc-hoi: {rc}")


def _fx_khoa_mt():
    return {"os": "ubuntu-24.04", "python": "3.12.10", "git": "2.43.0", "cong_cu": "strace-6.8", "mount": "relatime",
            "locale": "C.UTF-8", "seed": "0", "cache": "lanh", "trang_thai_dau": "sach", "timeout": 120, "provenance": "run-1/att-1/job-1"}

def _fx_p5b_goi(extra_db0=None):
    """Fixture bản đồ khớp nguồn 8 mảnh & đủ 8 mutant db_0..db_7: chuỗi ghi-đọc (ca_0_phu -> ca_0_dich qua /k/tmp/T) + ca độc lập ca_7_phu."""
    neo = _fx_neo_du()
    a, ap = _fx_du(neo), _fx_du(neo, phi_quan_sat={"giay": 1.0})
    ca_ds = a["danh_sach_ca"]
    dot_bien = {f"db_{i}": {"tep": f"ops/m{i}.py", "dich": f"ca_{i}_dich"} for i in range(8)}
    if extra_db0: dot_bien["db_0"].update(extra_db0)
    man = {**_fx_man_p5a2(), "H": neo["sha"], "van_tay_kiem_ke": neo["dau_kiem_ke"], "lenh": neo["lenh"], "ca": list(ca_ds), "dot_bien": dot_bien}
    km = {**{k: man[k] for k in _KHOA_DONG_BO}, "nguon": dict(man["nguon"]), "khoa": _bam(man)}
    op, at_p = {}, {}
    for i in range(8):
        op[f"ca_{i}_dich"] = [f'PID newfstatat(AT_FDCWD, "/k/ops/m{i}.py", {{}}, 0) = 0']
        at_p[f"ca_{i}_dich"] = f"/k/ops/m{i}.py"
        op[f"ca_{i}_phu"] = ['PID openat(AT_FDCWD, "/k/w.txt", O_RDONLY) = 5', 'PID close(5) = 0']
    op["ca_0_phu"] = ['PID openat(AT_FDCWD, "/k/tmp/T", O_WRONLY|O_CREAT|O_TRUNC, 0644) = 3', 'PID write(3, "v", 1) = 1', 'PID close(3) = 0']
    at_p["ca_0_phu"] = "/k/tmp/T"
    op["ca_0_dich"] = ['PID openat(AT_FDCWD, "/k/tmp/T", O_RDONLY) = 3', 'PID close(3) = 0', 'PID newfstatat(AT_FDCWD, "/k/ops/m0.py", {}, 0) = 0']
    at = lambda c, ma, d, p="/k/w.txt": {**km, "ma_luot": ma, "mount": "relatime", "cung_mount": True, "doi_chung": [5, 9], "tep": [[c, p, d, 1 if c in at_p else 2]]}
    bc = {"luot": [{**km, "ten": "goc", "ma_luot": "L-goc", "cache": "lanh", "thu_tu": list(ca_ds), "trace": _trace_luot("100", [(c, op[c]) for c in ca_ds]), "atime": at("ca_7_phu", "A-goc", 1)},
                   {**km, "ten": "dao", "ma_luot": "L-dao", "cache": "am", "thu_tu": list(reversed(ca_ds)), "trace": _trace_luot("200", [(c, op[c]) for c in reversed(ca_ds)]), "atime": at("ca_7_phu", "A-dao", 2)},
                   *[{**km, "ten": f"co_lap_{c}", "ma_luot": f"L-{c}", "co_lap": True, "thu_tu": [c], "trace": _trace_luot(str(300 + i), [(c, op[c])]), "atime": at(c, f"A-{c}", 1, at_p.get(c, "/k/w.txt"))} for i, c in enumerate(ca_ds)]],
          "phi_quan_sat": {"a_s": 10.0, "a2_s": 12.0}}
    goi = dung_ban_do(man, bc)
    tinh = {f"db_{i}": [c for c in ca_ds if c != f"ca_{i}_dich" and not (i == 0 and c == "ca_0_phu")] for i in range(8)}
    return neo, a, ap, goi, _fx_khoa_mt(), tinh

def _fx_b_va_ap(kh):
    ap_cap, b_kq_m, chot_kv = {}, {}, {}
    for m_id, m_kh in kh["ke_hoach"].items():
        dich = m_kh["dich"]; chot_kv[m_id] = f"chot-{m_id}"
        ap_cap[m_id], b_kq_m[m_id] = {}, []
        for x in m_kh["cap"]:
            c = x["ca"]
            tt, chot, ld, lb = ("giet_that", chot_kv[m_id], "dung-chot", "1" * 64) if c == dich else ("qua", "chot-qua", "khong-doi", "2" * 64)
            ap_cap[m_id][c] = {"trang_thai": tt, "chot": chot, "ly_do": ld, "log_bam": lb}
            if x["tinh_trang"] == "da_chay":
                b_kq_m[m_id].append({"ca": c, "trang_thai": tt, "chot": chot, "ly_do": ld, "log_bam": lb})
    b_kq = {"nhan": "bong_chon_ca", "khong_do_du_ban_kinh": True, "bam_ke_hoach": kh["bam_ke_hoach"],
            "nen": "xanh", "tien_kiem": True, "bo_qua_moi_truong": False, "rc": 0, "ket_qua": b_kq_m}
    neo_kh = {"bam_ke_hoach": kh["bam_ke_hoach"], "bam_goi": kh["bam_goi"], "khoa_mt_bam": kh["khoa_mt_bam"],
              "thoi_diem_khoa_utc": "2026-12-29T10:00:00Z", "thoi_diem_mo_aa_utc": "2026-12-29T10:05:00Z", "chot_ky_vong": chot_kv}
    return b_kq, ap_cap, neo_kh

def _fx_mau_p5b(idx, thu_tu, li, **kw):
    m = {"id": f"m-{idx}", "nhom": "ubuntu-g5", "H": "a" * 40, "run": f"r-{idx}", "attempt": 1, "job": f"j-{idx}",
         "manh_du": list(range(8)), "attempt_manh": [1] * 8, "gom_attempt": 1, "thu_tu": thu_tu,
         "cung_may": True, "khoi_dau_tuong_duong": True, "cung_han_muc": True, "dong_ho_don_dieu": True,
         "ranh_gioi_tuong_duong": True, "da_quy_dong_gom": True, "khau_hao_h_khac": False, "du_toan_ky": True,
         "da_luu_hai_ban": True, "doi_chieu_bam": "e" * 64, "an_toan_hop_le": True, "fallback": False,
         "fallback_do_an_toan": False, "co_hit": True, "a_giay": 100.0, "b_chay_giay": 100.0 - li - 5.0, "phi_gom_a": 4.0,
         "phi_lap_ban_do": 1.0, "phi_trace": 1.5, "phi_khoa": 0.5, "phi_kiem_kh": 0.5, "phi_hien_vat": 0.5, "phi_co_lap_dieu_phoi": 1.0}
    m.update(kw)
    return m

def r01_p2006():
    """Fixture đủ & chọn cùng kiểm kê 8 mutant; chặn chết ngoài đích, mutant sống, F04, đảo thứ tự/bkcon/mất ID, lệch khóa, nền đỏ/rc bool, F07/R2-F04, tập con vào bộ đủ."""
    neo, a, ap, goi, kmt, tinh = _fx_p5b_goi()
    kh = lap_ke_hoach_chon(goi, kmt, chung_cu_tinh=tinh)
    _dam(not kh["fallback"] and kh["so_bo"] == 119, f"kh: {kh['loi']} so_bo={kh['so_bo']}")
    b_kq, ap_cap, nkh = _fx_b_va_ap(kh)
    _dam(doi_chieu_ab(kh, b_kq, a, ap, ap_cap, neo, kmt, goi, nkh)["hop_le"], "doi chieu xanh")
    b1, ap1 = json.loads(_chuan(b_kq)), json.loads(_chuan(ap_cap))
    b1["ket_qua"]["db_0"][1]["trang_thai"] = ap1["db_0"]["ca_0_phu"]["trang_thai"] = "giet_that"
    _dam("ca-do-ngoai-dich:db_0:ca_0_phu" in doi_chieu_ab(kh, b1, a, ap, ap1, neo, kmt, goi, nkh)["loi"], "ca do ngoai dich")
    b2, ap2 = json.loads(_chuan(b_kq)), json.loads(_chuan(ap_cap))
    b2["ket_qua"]["db_0"][0]["trang_thai"] = ap2["db_0"]["ca_0_dich"]["trang_thai"] = "qua"
    _dam("mutant-song:db_0" in doi_chieu_ab(kh, b2, a, ap, ap2, neo, kmt, goi, nkh)["loi"], "mutant song")
    b3, ap3 = json.loads(_chuan(b_kq)), json.loads(_chuan(ap_cap))
    b3["ket_qua"]["db_0"][0]["chot"] = ap3["db_0"]["ca_0_dich"]["chot"] = "WRONG"
    _dam("chot-sai-ky-vong:db_0" in doi_chieu_ab(kh, b3, a, ap, ap3, neo, kmt, goi, nkh)["loi"], "F04 cung sai chot")
    ap4 = json.loads(_chuan(ap_cap)); ap4["db_0"]["ca_7_phu"] = {"trang_thai": "qua"}
    _dam("ap-cap-hong:db_0:ca_7_phu" in doi_chieu_ab(kh, b_kq, a, ap, ap4, neo, kmt, goi, nkh)["loi"], "F04 ca loai thieu chung cu")
    b4 = json.loads(_chuan(b_kq)); b4["ket_qua"]["db_0"].reverse()
    _dam("thu-tu-hoac-id-lech:db_0" in doi_chieu_ab(kh, b4, a, ap, ap_cap, neo, kmt, goi, nkh)["loi"], "dao thu tu")
    b5 = json.loads(_chuan(b_kq)); b5["ket_qua"]["db_0"].pop()
    _dam("thu-tu-hoac-id-lech:db_0" in doi_chieu_ab(kh, b5, a, ap, ap_cap, neo, kmt, goi, nkh)["loi"], "mat ID")
    for b_bad in (dict(b_kq, nen="do"), dict(b_kq, rc=False), dict(b_kq, rc=0.0)):
        _dam("b-nen-do" in doi_chieu_ab(kh, b_bad, a, ap, ap_cap, neo, kmt, goi, nkh)["loi"], f"nen do / R3-F03: {b_bad['rc']!r}")
    _dam("khoa-mt-lech" in doi_chieu_ab(kh, b_kq, a, ap, ap_cap, neo, dict(kmt, seed="99"), goi, nkh)["loi"], "ghi de khoa mt")
    b7 = json.loads(_chuan(b_kq)); b7["ket_qua"]["db_0"][0]["trang_thai"] = []
    _dam(not doi_chieu_ab(kh, b7, a, ap, ap_cap, neo, kmt, goi, nkh)["hop_le"], "F07 trang_thai=[]")
    kh_n = json.loads(_chuan(kh)); kh_n["ke_hoach"]["db_0"]["cap"] = None
    _dam(not doi_chieu_ab(kh_n, b_kq, a, ap, ap_cap, neo, kmt, goi, nkh)["hop_le"], "F07 cap=None")
    for sua_m in (lambda g: g["thanh_phan"]["manifest"].__setitem__("ca", None), lambda g: g["thanh_phan"]["manifest"]["dot_bien"].__setitem__("db_0", None)):
        gm = json.loads(_chuan(goi)); sua_m(gm); rm = doi_chieu_ab(kh, b_kq, a, ap, ap_cap, neo, kmt, gm, nkh)
        _dam(not rm["hop_le"] and rm["fallback_du"], "R2-F04 manifest hong phai fallback")
    goi_ov = json.loads(_chuan(goi)); goi_ov["thanh_phan"]["phi_quan_sat"]["a_s"] = 10**400
    _dam(lap_ke_hoach_chon(goi_ov, kmt)["fallback"], "F07 10**400 khong OverflowError")
    ad, apd = json.loads(_chuan(a)), json.loads(_chuan(ap)); ad["danh_sach_ca"].reverse(); apd["danh_sach_ca"].reverse(); ad["bam"] = _bam_du(ad); apd["bam"] = _bam_du(apd)
    _dam("thu-tu-ca-a-phay-lech" in doi_chieu_ab(kh, b_kq, ad, apd, ap_cap, neo, kmt, goi, nkh)["loi"], "R2-F01 dao danh_sach_ca")
    a_dup, ap_dup = _fx_du(neo, manh_sua={0: lambda m: m["dot_bien"].append(dict(m["dot_bien"][0]))}), _fx_du(neo, manh_sua={0: lambda m: m["dot_bien"].append(dict(m["dot_bien"][0]))}, phi_quan_sat={"giay": 1.0})
    _dam("mutant-trung:db_0" in doi_chieu_ab(kh, b_kq, a_dup, ap_dup, ap_cap, neo, kmt, goi, nkh)["loi"], "R2-F01 nhan doi mutant")
    for sua_bk in (lambda m: m["dot_bien"][0]["bkcon"].reverse(), lambda m: m["dot_bien"][0]["bkcon"].append("ca_0_phu")):
        ab1, ab2 = _fx_du(neo, manh_sua={0: sua_bk}), _fx_du(neo, manh_sua={0: sua_bk}, phi_quan_sat={"giay": 1.0})
        _dam("bkcon-thu-tu-hoac-boi-so-lech:a-phay:db_0" in doi_chieu_ab(kh, b_kq, ab1, ab2, ap_cap, neo, kmt, goi, nkh)["loi"], "R3-F01 bkcon")
    _dam(bool(kiem_duong_du(b_kq, neo)), "tap con B vao bo nhan du phai do")

def r02_p2006():
    """Ngưỡng tổng > 0 và trung vị > 0 nghiêm ngặt, đảo AB/BA theo từng nhóm F05/R2-F02, chặt cờ/attempt/manh_du F06/R2-F06, chặn thiếu mảnh/trộn attempt/nhân đôi job/bỏ phí trace/B chậm sau phí, tách no-hit."""
    def chay(ds, tt=("AB", "BA", "AB")): return tinh_loi_ich_rong([_fx_mau_p5b(i, tt[i], v) for i, v in enumerate(ds)])
    r_ok = chay([1, 2, 3])
    _dam(r_ok["de_nghi_nghien_cuu"] and r_ok["tong_loi_ich"] == 6.0 and r_ok["trung_vi"] == 2.0, f"r_ok: {r_ok}")
    _dam(not chay([1, 2, 3], ("AB", "AB", "AB"))["de_nghi_nghien_cuu"], "chi AB phai tu choi")
    for ds in ([-5, -4, 12], [-12, 4, 5], [-3, 0, 4], [-3, 1, 2]):
        _dam(not chay(ds)["de_nghi_nghien_cuu"], f"nguong {ds} phai tu choi")
    _dam(not tinh_loi_ich_rong([_fx_mau_p5b(0, "AB", 1, nhom="X"), _fx_mau_p5b(1, "BA", 2, nhom="Y")])["de_nghi_nghien_cuu"], "F05 tron nhom")
    m_z = [_fx_mau_p5b(i, ("AB", "BA", "AB")[i], v, nhom="0") for i, v in enumerate((1, 2, 3))] + [_fx_mau_p5b(i + 3, ("AB", "BA", "AB")[i], v, nhom="1") for i, v in enumerate((0.1, 0.2, -0.3))]
    _dam(not tinh_loi_ich_rong(m_z)["de_nghi_nghien_cuu"], "R2-F02 nhom tong 0")
    r_nh_pos = tinh_loi_ich_rong([_fx_mau_p5b(0, "AB", 1, co_hit=False), _fx_mau_p5b(1, "BA", 2, co_hit=False)])
    _dam(not r_nh_pos["de_nghi_nghien_cuu"] and r_nh_pos["trang_thai"] == "khong-co-hit", f"F05 no-hit duong: {r_nh_pos}")
    _dam(not tinh_loi_ich_rong([_fx_mau_p5b(0, "AB", 2, attempt_manh=None), _fx_mau_p5b(1, "BA", 2)])["de_nghi_nghien_cuu"], "F06 attempt_manh=None")
    _dam(not tinh_loi_ich_rong([_fx_mau_p5b(0, "AB", 2, fallback=1), _fx_mau_p5b(1, "BA", 2)])["de_nghi_nghien_cuu"], "F06 fallback=1")
    _dam(not tinh_loi_ich_rong([_fx_mau_p5b(0, "AB", 2, manh_du=[False, True, 2, 3, 4, 5, 6, 7]), _fx_mau_p5b(1, "BA", 2)])["de_nghi_nghien_cuu"], "R2-F06 manh_du bool")
    _dam(any("thieu-manh" in e for e in tinh_loi_ich_rong([_fx_mau_p5b(0, "AB", 5, manh_du=list(range(7))), _fx_mau_p5b(1, "BA", 5)])["loi"]), "bo manh")
    _dam(any("tron-attempt" in e for e in tinh_loi_ich_rong([_fx_mau_p5b(0, "AB", 5, attempt_manh=[1, 1, 2, 1, 1, 1, 1, 1]), _fx_mau_p5b(1, "BA", 5)])["loi"]), "tron attempt")
    _dam(any("nhan-doi-job" in e for e in tinh_loi_ich_rong([_fx_mau_p5b(0, "AB", 5, run="r0", job="j0"), _fx_mau_p5b(1, "BA", 5, run="r0", job="j0")])["loi"]), "nhan doi job")
    _dam(tinh_loi_ich_rong([_fx_mau_p5b(0, "AB", 5, phi_trace=None), _fx_mau_p5b(1, "BA", 5)])["trang_thai"] == "chua-du-du-lieu", "bo phi trace")
    r_ch = tinh_loi_ich_rong([_fx_mau_p5b(0, "AB", 0, a_giay=100.0, b_chay_giay=97.0, phi_trace=4.0), _fx_mau_p5b(1, "BA", 0, a_giay=100.0, b_chay_giay=97.0, phi_trace=4.0)])
    _dam(not r_ch["de_nghi_nghien_cuu"] and r_ch["tong_loi_ich"] < 0, "B nhanh chay cham sau phi")
    g1 = tinh_loi_ich_rong([_fx_mau_p5b(i, ("AB", "BA", "AB", "BA")[i], v, nhom=nh) for i, (v, nh) in enumerate(zip((1, 2, 3, 4), ("X", "X", "Y", "Y")))])
    g2 = tinh_loi_ich_rong([_fx_mau_p5b(i, ("AB", "BA", "AB", "BA")[i], v, nhom=nh) for i, (v, nh) in enumerate(zip((1, 2, 3, 4), ("X", "Y", "Y", "X")))])
    _dam(g1["nhan"] == "bong_chon_ca" and g1 != g2 and g1["theo_nhom"]["X"]["trung_vi"] == 1.5 and g1["theo_nhom"]["Y"]["trung_vi"] == 3.5 and g2["theo_nhom"]["X"]["trung_vi"] == 2.5 and len(g1["mau_chi_tiet"]) == 4 and g1["mau_chi_tiet"][0] == {"id": "m-0", "nhom": "X", "loi_ich": 1.0}, f"R4-F01 bao cao nhom: {g1}")

def r03_p2006():
    """Bản đủ đúng nguồn xanh; BKCON chỉ giữ đích khi kiểm kê còn ca khác đỏ e2; nguồn audit/fingerprint lệch bác đối chứng & vô hiệu kế hoạch."""
    neo, a, ap, goi, kmt, tinh = _fx_p5b_goi()
    kh = lap_ke_hoach_chon(goi, kmt, chung_cu_tinh=tinh); b_kq, ap_cap, nkh = _fx_b_va_ap(kh)
    a_e2 = _fx_du(neo, manh_sua={2: lambda m: m["dot_bien"][0].__setitem__("bkcon", ["ca_2_dich"])})
    r_e2 = doi_chieu_ab(kh, b_kq, a_e2, ap, ap_cap, neo, kmt, goi, nkh)
    _dam(not r_e2["hop_le"] and r_e2["fallback_du"] and "aa:a:e2-thieu-ca:2:db_2" in r_e2["loi"], f"r03 e2: {r_e2}")
    for sua, ma in ((lambda d: d["nguon"].__setitem__("audit_tron", True), "aa:a:tron-audit"),
                    (lambda d: d["nguon"].__setitem__("audit_fingerprint", "f" * 64), "aa:a:nguon-lech:audit_fingerprint")):
        ax = json.loads(_chuan(a)); sua(ax); ax["bam"] = _bam_du(ax)
        rx = doi_chieu_ab(kh, b_kq, ax, ap, ap_cap, neo, kmt, goi, nkh)
        _dam(not rx["hop_le"] and rx["fallback_du"] and ma in rx["loi"], f"r03 {ma}: {rx}")

def r04_p2006():
    """A/B chạy bằng nhau nhưng chỉ A có gom thật không tạo lãi; fallback lỗ đúng -x (F08); nhánh thường & Fraction chính xác bất biến thứ tự (R2-F03/R3-F02); chặn tràn 1e308."""
    phi0 = {k: 0 for k in _PHI_B_KHOA}
    m_gom = [_fx_mau_p5b(0, "AB", 0, a_giay=100.0, b_chay_giay=100.0, phi_gom_a=15.0, **phi0), _fx_mau_p5b(1, "BA", 0, a_giay=100.0, b_chay_giay=100.0, phi_gom_a=15.0, **phi0)]
    rg = tinh_loi_ich_rong(m_gom)
    _dam(not rg["de_nghi_nghien_cuu"] and rg["tong_loi_ich"] == 0.0, f"gom rieng A khong tao lai: {rg}")
    m_fb = [_fx_mau_p5b(0, "AB", 0, fallback=True, a_giay=1e12, b_chay_giay=3.0, phi_lap_ban_do=2.0, phi_trace=1.0, phi_khoa=0.5, phi_kiem_kh=0.5, phi_hien_vat=0.5, phi_co_lap_dieu_phoi=0.5),
            _fx_mau_p5b(1, "BA", 0, fallback=True, a_giay=1e12, b_chay_giay=3.0, phi_lap_ban_do=2.0, phi_trace=1.0, phi_khoa=0.5, phi_kiem_kh=0.5, phi_hien_vat=0.5, phi_co_lap_dieu_phoi=0.5)]
    rfb = tinh_loi_ich_rong(m_fb)
    _dam(not rfb["de_nghi_nghien_cuu"] and rfb["loi_ich_tung_mau"] == [-8.0, -8.0] and rfb["tong_loi_ich"] == -16.0, f"F08 fallback -x: {rfb}")
    r_c = tinh_loi_ich_rong([_fx_mau_p5b(0, "AB", 0, a_giay=10**12, b_chay_giay=10**12 - 5, phi_trace=1.50001), _fx_mau_p5b(1, "BA", 0.000002), _fx_mau_p5b(2, "AB", 0.000002)])
    _dam(not r_c["de_nghi_nghien_cuu"] and r_c["tong_loi_ich"] < 0, f"R2-F03 triet tieu float: {r_c}")
    for seq in ([-10**12, -1e-17, 10**12, 5e-18, 5e-18], [5e-18, 5e-18, -1e-17, 10**12, -10**12]):
        r_f = tinh_loi_ich_rong([_fx_mau_p5b(i, "AB" if i % 2 == 0 else "BA", 0, a_giay=max(0, v), b_chay_giay=max(0, -v), **phi0) for i, v in enumerate(seq)])
        _dam(not r_f["de_nghi_nghien_cuu"] and r_f["tong_loi_ich"] == 0.0 and not r_f["loi"], f"R3-F02 Fraction: {r_f}")
    r_ov = tinh_loi_ich_rong([_fx_mau_p5b(0, "AB", 0, a_giay=1e308, b_chay_giay=1.0), _fx_mau_p5b(1, "BA", 0, a_giay=1e308, b_chay_giay=1.0)])
    _dam(not r_ov["de_nghi_nghien_cuu"] and r_ov["trang_thai"] == "chua-du-du-lieu", f"F08 1e308: {r_ov}")

def r05_p2006():
    """Mất nguồn tạm vẫn phục dựng từ 2 kho độc lập; hỏng 1 bản phục hồi từ bản kia; hỏng cả 2 / mất chỉ mục / thiếu .ok chặn kết luận."""
    neo, a, ap, goi, kmt, tinh = _fx_p5b_goi()
    kh = lap_ke_hoach_chon(goi, kmt, chung_cu_tinh=tinh)
    with tempfile.TemporaryDirectory(prefix="g5_p5b_luu_") as tmp:
        goc = Path(tmp); nguon, k1, k2 = goc / "nguon", goc / "k1", goc / "k2"
        nguon.mkdir(); (nguon / "kh.json").write_bytes(_chuan(kh))
        _dam(luu_hai_ban("p5b-01", json.loads((nguon / "kh.json").read_text(encoding="utf-8")), k1, k2)["xac_nhan"], "luu p5b")
        shutil.rmtree(nguon)
        p0 = phuc_hoi_hai_ban("p5b-01", k1, k2)
        _dam(p0["hop_le"] and p0["du_lieu"]["bam_ke_hoach"] == kh["bam_ke_hoach"], "phuc dung sau mat nguon")
        (k1 / "p5b-01.json").write_bytes(b"{hong")
        p1 = phuc_hoi_hai_ban("p5b-01", k1, k2)
        _dam(p1["hop_le"] and p1["da_phuc_hoi"] and p1["trang_thai"] == "phuc-hoi-tu-kho2", "phuc hoi 1 ban hong")
        (k2 / "p5b-01.json").write_bytes(b"{hong2")
        _dam(not phuc_hoi_hai_ban("p5b-01", k1, k2)["hop_le"], "hong ca 2")
        luu_hai_ban("p5b-02", kh, k1, k2); (k1 / "p5b-02.idx.json").unlink()
        _dam(not phuc_hoi_hai_ban("p5b-02", k1, k2)["hop_le"], "mat chi muc")
        luu_hai_ban("p5b-03", kh, k1, k2); (k2 / "p5b-03.ok").unlink()
        _dam(not phuc_hoi_hai_ban("p5b-03", k1, k2)["hop_le"], "chua xac nhan .ok")

def r06_p2006():
    """F01 dùng anh_xa P5a2 (phu_thuoc giữ đủ ca), F03+R2-F05 chặn sửa+băm lại kế hoạch & mốc UTC sai/mở trước khóa, giữ chuỗi ghi-đọc, chỉ bỏ ca độc lập & CLI bong-chon-ca."""
    neo, a, ap, goi, kmt, tinh = _fx_p5b_goi()
    kh = lap_ke_hoach_chon(goi, kmt, chung_cu_tinh=tinh); b_kq, ap_cap, nkh = _fx_b_va_ap(kh)
    cap_map = {x["ca"]: x["tinh_trang"] for x in kh["ke_hoach"]["db_0"]["cap"]}
    _dam(cap_map["ca_0_dich"] == "da_chay" and cap_map["ca_0_phu"] == "da_chay" and cap_map["ca_7_phu"] == "khong_chay", f"giu chuoi ghi-doc: {cap_map}")
    _, _, _, goi_pt, _, tinh_pt = _fx_p5b_goi(extra_db0={"phu_thuoc": ["w.txt"]})
    kh_pt = lap_ke_hoach_chon(goi_pt, kmt, chung_cu_tinh=tinh_pt)
    _dam(all(x["tinh_trang"] == "da_chay" for x in kh_pt["ke_hoach"]["db_0"]["cap"] if x["ca"].endswith("_phu") or x["ca"] == "ca_0_dich"), "F01 phu_thuoc")
    kh_r = json.loads(_chuan(kh)); kh_r["ke_hoach"] = {}; kh_r["bam_ke_hoach"] = _bam_ke_hoach(kh_r)
    b_r = json.loads(_chuan(b_kq)); b_r["bam_ke_hoach"] = kh_r["bam_ke_hoach"]; b_r["ket_qua"] = {}
    _dam("neo-ke-hoach-lech" in doi_chieu_ab(kh_r, b_r, a, ap, {}, neo, kmt, goi, nkh)["loi"], "F03 bam lai")
    for utc_bad in ("2026-12-29T09:59:00Z", "2026-02-31T99:99:99Z"):
        _dam("mo-ket-qua-truoc-khoa" in doi_chieu_ab(kh, b_kq, a, ap, ap_cap, neo, kmt, goi, dict(nkh, thoi_diem_mo_aa_utc=utc_bad))["loi"], f"R2-F05 {utc_bad}")
    with tempfile.TemporaryDirectory(prefix="g5_p5b_cli_") as tmp:
        t = Path(tmp)
        (t / "so.json").write_bytes(_chuan([_fx_mau_p5b(0, "AB", 1), _fx_mau_p5b(1, "BA", 2), _fx_mau_p5b(2, "AB", 3)]))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main(["bong-chon-ca", "--so-mau", str(t / "so.json"), "--ra", str(t / "out.json")])
        _dam(rc == 0 and json.loads(buf.getvalue())["de_nghi_nghien_cuu"] is True and (t / "out.json").exists(), f"cli bong-chon-ca: {rc}")


_CA.extend([r02_hoi_quy, r05_canh_chuan, r05_canh_bo_quan_he, r05_canh_bao_thu_phai_co_ly_do, r_trace_phan_chung, r01_atime, r_dong_lop_f01_f07, r_cli_xay_kiem, r02_e2, r03_luu, r04_aa, r01_p2006, r02_p2006, r03_p2006, r04_p2006, r05_p2006, r06_p2006])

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
    for s in (sys.stdout, sys.stderr):
        getattr(s, "reconfigure", lambda **_: None)(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="P5a1/P5a2/P5a3/P5b: đọc trace strace -f, dựng/kiểm p5_map.v1, đối chiếu A/A', phục hồi hai bản và chọn ca bóng G5 (ngoại tuyến).")
    ap.add_argument("--selftest", action="store_true", help="chạy tự kiểm")
    ap.add_argument("--doi-thuc", action="store_true", help="ca chưa đo (thiếu strace/Linux) tính là đỏ")
    sp = ap.add_subparsers(dest="lenh")
    x, k = sp.add_parser("xay"), sp.add_parser("kiem")
    for t in ("--manifest", "--bang-chung", "--ra"): x.add_argument(t, required=True)
    for t in ("--canh-them", "--xuat-neo"): x.add_argument(t)
    k.add_argument("--goi", required=True)
    for t in ("--manifest", "--neo"): k.add_argument(t)
    dc, lu, ph, bc = sp.add_parser("doi-chieu"), sp.add_parser("luu"), sp.add_parser("phuc-hoi"), sp.add_parser("bong-chon-ca")
    for t in ("--a", "--a-phay", "--neo-nguon"): dc.add_argument(t, required=True)
    for t in ("--goi", "--manifest", "--neo", "--ra"): dc.add_argument(t)
    for t in ("--id", "--vao", "--kho1", "--kho2"): lu.add_argument(t, required=True)
    for t in ("--id", "--kho1", "--kho2"): ph.add_argument(t, required=True)
    ph.add_argument("--ra")
    bc.add_argument("--so-mau", required=True); bc.add_argument("--ra")
    a = ap.parse_args(argv)
    if a.lenh in ("xay", "kiem", "doi-chieu", "luu", "phuc-hoi", "bong-chon-ca"):
        try:
            if a.lenh == "xay":
                if _trong(a.ra, _GOC_KHO) or (a.xuat_neo and _trong(a.xuat_neo, _GOC_KHO)):
                    print("TỪ CHỐI: đầu ra nằm trong cây làm việc", file=sys.stderr); return 2
                them_in = _doc_json(a.canh_them) if a.canh_them else ()
                goi = dung_ban_do(_doc_json(a.manifest), _doc_json(a.bang_chung), them_in)
                if a.xuat_neo and Path(a.xuat_neo).exists(): raise FileExistsError(a.xuat_neo)
                with open(a.ra, "xb") as f: f.write(_chuan(goi))
                if a.xuat_neo:
                    with open(a.xuat_neo, "xb") as f: f.write(_chuan(tao_neo(goi["thanh_phan"]["manifest"], goi["thanh_phan"]["bang_chung"], them_in)))
                print(json.dumps({"bam_goi": goi["bam_goi"], "hop_le": goi["thanh_phan"]["hop_le"], "bat_dinh": goi["thanh_phan"]["bat_dinh"]}, ensure_ascii=False))
                return 0 if goi["thanh_phan"]["hop_le"] else 1
            if a.lenh == "kiem":
                goi = _doc_json(a.goi)
                loi = kiem_goi(goi, _doc_json(a.manifest) if a.manifest is not None else _KHONG_CO, _doc_json(a.neo) if a.neo is not None else _KHONG_CO)
                hop_le = isinstance(goi, dict) and isinstance(goi.get("thanh_phan"), dict) and goi["thanh_phan"].get("hop_le") is True
                che_do = "neo-doc-lap" if a.neo is not None else ("manifest-doc-lap" if a.manifest is not None else "noi-bo")
                print(json.dumps({"loi": loi, "hop_le": hop_le, "che_do": che_do}, ensure_ascii=False))
                return 0 if not loi and hop_le else 1
            if a.lenh == "doi-chieu":
                if a.ra and _trong(a.ra, _GOC_KHO): print("TỪ CHỐI: đầu ra nằm trong cây làm việc", file=sys.stderr); return 2
                kq = doi_chieu_aa(_doc_json(a.a), _doc_json(a.a_phay), _doc_json(a.neo_nguon),
                                  _doc_json(a.goi) if a.goi is not None else _KHONG_CO,
                                  _doc_json(a.manifest) if a.manifest is not None else _KHONG_CO,
                                  _doc_json(a.neo) if a.neo is not None else _KHONG_CO)
                if a.ra:
                    with open(a.ra, "xb") as f: f.write(_chuan(kq))
                print(json.dumps(kq, ensure_ascii=False)); return 0 if kq["hop_le"] else 1
            if a.lenh == "luu":
                kq = luu_hai_ban(a.id, _doc_json(a.vao), a.kho1, a.kho2)
                print(json.dumps(kq, ensure_ascii=False)); return 0 if kq["hop_le"] else 1
            if a.lenh == "bong-chon-ca":
                if a.ra and _trong(a.ra, _GOC_KHO): print("TỪ CHỐI: đầu ra nằm trong cây làm việc", file=sys.stderr); return 2
                kq = tinh_loi_ich_rong(_doc_json(a.so_mau))
                if a.ra:
                    with open(a.ra, "xb") as f: f.write(_chuan(kq))
                print(json.dumps(kq, ensure_ascii=False)); return 0 if kq["de_nghi_nghien_cuu"] else 1
            if a.ra and _trong(a.ra, _GOC_KHO): print("TỪ CHỐI: đầu ra nằm trong cây làm việc", file=sys.stderr); return 2
            kq = phuc_hoi_hai_ban(a.id, a.kho1, a.kho2)
            if a.ra and kq["hop_le"]:
                with open(a.ra, "xb") as f: f.write(_chuan(kq["du_lieu"]))
            print(json.dumps({k: v for k, v in kq.items() if k != "du_lieu"}, ensure_ascii=False))
            return 0 if kq["hop_le"] else 1
        except (OSError, ValueError, KeyError, TypeError) as ex:
            print(f"ĐẦU VÀO HỎNG: {type(ex).__name__}: {ex}", file=sys.stderr); return 2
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

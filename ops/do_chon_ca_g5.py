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
_KHOA_MAN = {"ca", "dot_bien", "symlink", *_KHOA_DONG_BO} - {"phien_ban"}
_KHOA_LUOT = {"ten", "ma_luot", "thu_tu", "trace", "atime", "co_lap", "cache", "khoa", *_KHOA_DONG_BO}
_KHOA_ATIME = {"mount", "cung_mount", "doi_chung", "tep", "khoa", *_KHOA_DONG_BO}
_KHOA_NEO = {"bam_manifest", "bam_bang_chung", "bam_phi_quan_sat"}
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
def _chuan(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
def _bam(obj):
    return hashlib.sha256(obj if isinstance(obj, bytes) else _chuan(obj)).hexdigest()
def _trong(p, goc):
    p, goc = Path(p).resolve(), Path(goc).resolve()
    return p == goc or goc in p.parents
def _doc_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))
def _duoi(p, x):
    return p == x or p.startswith("/" if x == "/" else x + "/")
def _cham(p, th, kieu, f):
    return any(x == y or (x.startswith("/") and y.startswith("/") and (_duoi(y, x) or (kieu in ("liet_ke", "vang") and _duoi(x, y)))) for x in f for y in (p, th))
def _la_so(v): return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
def _la_chuoi(v): return isinstance(v, str) and bool(v.strip())
def _loc_args(ten, raw):
    giu = {pi for _, pi in VI_TRI.get(ten, ())} | ({2 if ten == "readlinkat" else 1} if ten in ("readlink", "readlinkat") else set())
    phan, cur, sau = [], "", 0
    for manh in _RE_MANH.findall(raw):
        sau += (manh in "([{") - (manh in ")]}")
        if manh == "," and sau == 0:
            phan.append(cur)
            cur = ""
        else:
            cur += manh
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
def _giai_duong_tap(duong, sl, bi_danh, th_ev=None):
    th, _ = _that(duong, sl) if isinstance(duong, str) and duong.startswith("/") else (None, ())
    tap = ({posixpath.normpath(duong), th} if th is not None else set()) | ({th_ev} if th_ev is not None else set())
    return th, tap | {bi_danh[k] for k in (th, duong, *(tap if th is not None else ())) if k is not None and k in bi_danh}
def _kiem_man(man):
    if not isinstance(man, dict): return {}, [["manifest-khong-hop-le", ""]]
    bd = ([["khoa-ngoai-schema", "manifest"]] if set(man) - _KHOA_MAN - {"bi_danh", "phien_ban"} else []) + [["manifest-thieu-khoa", k] for k in sorted(_KHOA_MAN) if k not in man]
    checks = {**dict.fromkeys(("H", "tree"), lambda v: isinstance(v, str) and bool(_RE_HEX40.fullmatch(v))),
              **dict.fromkeys(("sha256_test", "van_tay_kiem_ke"), lambda v: isinstance(v, str) and bool(_RE_HEX64.fullmatch(v))),
              "lenh": _la_chuoi, "so_manh": lambda v: type(v) is int and v > 0, "phien_ban": lambda v: (type(v) is int and v == 1) or v == "1",
              **dict.fromkeys(("goc_trace", "cwd_goc"), lambda v: _la_chuoi(v) and v.startswith("/")),
              "nguon": lambda d: isinstance(d, dict) and bool(d) and all(_la_chuoi(a) and _la_chuoi(b) for a, b in d.items()),
              "symlink": lambda d: isinstance(d, dict) and all(_la_chuoi(a) and a.startswith("/") and _la_chuoi(b) for a, b in d.items()),
              "bi_danh": lambda d: isinstance(d, dict) and all(_la_chuoi(a) and _la_chuoi(b) for a, b in d.items())}
    sach = {k: (dict(man[k]) if isinstance(man[k], dict) else man[k]) for k, ok in checks.items() if k in man and ok(man[k])}
    bd += [["manifest-sai-kieu", k] for k, ok in checks.items() if k in man and not ok(man[k])]
    if "ca" in man:
        ids = man["ca"]
        if isinstance(ids, list) and ids and all(_la_chuoi(c) for c in ids) and len(set(ids)) == len(ids): sach["ca"] = list(ids)
        else: bd.append(["manifest-ca-khong-hop-le", ""]); sach["ca"] = [c for c in ids if _la_chuoi(c)] if isinstance(ids, list) else []
    ids_set, dbs = set(sach.get("ca", ())), {}
    if "dot_bien" in man and not isinstance(man["dot_bien"], dict): bd.append(["manifest-sai-kieu", "dot_bien"])
    elif "dot_bien" in man:
        for ten, db in man["dot_bien"].items():
            if not _la_chuoi(ten) or not isinstance(db, dict) or not _la_chuoi(db.get("tep")) or not _la_chuoi(db.get("dich")) or (ids_set and db["dich"] not in ids_set):
                bd.append(["manifest-sai-kieu", f"dot_bien.{ten}"]); continue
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
    bd += [[lop, f"{nhan}:{k}"] for k in _KHOA_DONG_BO if k in obj and (k not in man or _bam(obj[k]) != _bam(man[k]))]
    if "khoa" in obj and obj["khoa"] != ma_man: bd.append([lop, f"{nhan}:khoa"])
def _kiem_phi(phi):
    if not isinstance(phi, dict): return None, [[("thieu-phi-quan-sat" if phi is None else "phi-quan-sat-khong-hop-le"), ""]]
    bd = ([["khoa-ngoai-schema", "phi_quan_sat"]] if "doi_chung" in phi else []) + [["thieu-phi-quan-sat", k] for k in ("a_s", "a2_s") if k not in phi]
    sach = {k: v for k, v in phi.items() if k != "doi_chung" and _la_chuoi(k) and _la_so(v) and v >= 0}
    bd += [["phi-quan-sat-khong-hop-le", str(k)[:40]] for k in phi if k != "doi_chung" and k not in sach]
    return sach, bd
def tao_neo(man, bc):
    return {"bam_manifest": _bam(man), "bam_bang_chung": _bam(bc), "bam_phi_quan_sat": _bam(bc.get("phi_quan_sat"))}

def dung_ban_do(man, bc, canh_them=()):
    """Dựng gói p5_map.v1 từ manifest + bằng chứng. `canh_them`: [[x, y, lý do]] cạnh bảo thủ thêm tay."""
    if not isinstance(man, dict) or not isinstance(bc, dict) or not isinstance(bc.get("luot"), list):
        raise TypeError("manifest/bang_chung khong hop le")
    man_sach, bd = _kiem_man(man)
    if set(bc) - _KHOA_BC: bd.append(["khoa-ngoai-schema", "bang_chung"])
    ids, sl, bi_danh, ma_man = list(man_sach.get("ca", ())), man_sach.get("symlink", {}), man_sach.get("bi_danh", {}), _bam(man_sach)
    phi_sach, bd_phi = _kiem_phi(bc.get("phi_quan_sat"))
    bd.extend(bd_phi)
    co_luot_du = co_goc = co_dao = False
    caches_du, co_lap_da, ten_da, ma_luot_da, pid_da, luot_sach = set(), set(), set(), set(), set(), []
    if not bc["luot"]: bd.append(["thieu-luot", ""])
    tep, canh, bao_thu, chung, chung_tap, dc_atime, doc_kenh = {c: set() for c in ids}, set(), set(), set(), set(), [], {}
    for luot in bc["luot"]:
        if not isinstance(luot, dict) or not _la_chuoi(luot.get("ten")) or not isinstance(luot.get("thu_tu"), list) or not isinstance(luot.get("trace"), str):
            bd.append(["luot-khong-hop-le", ""]); continue
        ten_luot, tt, co_lap = luot["ten"], list(luot["thu_tu"]), bool(luot.get("co_lap"))
        if set(luot) - _KHOA_LUOT: bd.append(["khoa-ngoai-schema", f"luot:{ten_luot}"])
        if ten_luot in ten_da: bd.append(["luot-trung-ten", ten_luot])
        ten_da.add(ten_luot)
        _kiem_khoa_dong_bo(luot, man_sach, ma_man, "khoa-luot-lech", ten_luot, bd)
        ma_luot, cache, tr_sach = luot.get("ma_luot"), luot.get("cache"), _loc_trace(luot["trace"])
        if not _la_chuoi(ma_luot): bd.append(["thieu-ma-luot", ten_luot])
        elif ma_luot in ma_luot_da: bd.append(["luot-khong-tach-biet", ten_luot])
        else: ma_luot_da.add(ma_luot)
        if cache is not None and cache not in _CACHE_HOP: bd.append(["cache-khong-hop-le", ten_luot])
        if (m_pid := re.match(r"^(\d+)\s", tr_sach)):
            if m_pid.group(1) in pid_da: bd.append(["luot-khong-tach-biet", ten_luot])
            pid_da.add(m_pid.group(1))
        at, ls = luot.get("atime"), {k: luot[k] for k in _KHOA_LUOT if k in luot and k not in ("trace", "atime")}
        ls["trace"] = tr_sach
        if isinstance(at, dict):
            if set(at) - _KHOA_ATIME: bd.append(["khoa-ngoai-schema", f"atime:{ten_luot}"])
            ls["atime"] = {k: at[k] for k in _KHOA_ATIME if k in at}
        else: bd.append(["thieu-atime" if at is None else "atime-khong-hop-le", ten_luot])
        luot_sach.append(ls)
        if not ((len(tt) == 1 and tt[0] in tep) if co_lap else (bool(ids) and sorted(tt) == sorted(ids) and len(set(tt)) == len(tt))):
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
            if sk.ca is None: chung.update((sk.logic, sk.that)); chung_tap |= _giai_duong_tap(sk.logic, sl, bi_danh, sk.that)[1]
            elif sk.ca not in ev: bd.append(["ca-ngoai-manifest", sk.ca])
            else: ev[sk.ca].add((sk.logic, sk.that, sk.kieu)); tep[sk.ca].add((sk.logic, sk.that, sk.kieu))
        if isinstance(at, dict):
            _kiem_khoa_dong_bo(at, man_sach, ma_man, "khoa-atime-lech", ten_luot, bd)
            dc, mount = at.get("doi_chung"), at.get("mount")
            if mount not in MOUNTS_ATIME: bd.append(["atime-mount-la", str(mount)])
            elif not isinstance(dc, list) or len(dc) != 2 or not all(_la_so(v) for v in dc): bd.append(["atime-khong-hop-le", ten_luot])
            else:
                if at.get("cung_mount") is not True: bd.append(["atime-khac-mount", ten_luot])
                if dc[1] < dc[0]: bd.append(["atime-doi-chung-giam", ten_luot])
                doi = dc[1] > dc[0]
                if doi != (mount != "noatime"): bd.append(["atime-mau-thuan", mount])
                tep_at = at.get("tep") if isinstance(at.get("tep"), list) and at.get("tep") else ()
                if not tep_at: bd.append(["atime-thieu-tep", ten_luot])
                for muc_at in tep_at:
                    if not isinstance(muc_at, list) or len(muc_at) != 4: bd.append(["atime-khong-hop-le", ten_luot]); continue
                    ca, p, a0, a1 = muc_at
                    if not isinstance(ca, str) or ca not in ev: bd.append(["ca-ngoai-manifest", f"atime:{ca}"]); continue
                    if not _la_chuoi(p) or not _la_so(a0) or not _la_so(a1): bd.append(["atime-khong-hop-le", f"{ten_luot}:{ca}"]); continue
                    if a1 < a0: bd.append(["atime-tep-giam", f"{ten_luot}:{ca}"])
                    th_a, p_tap = _giai_duong_tap(p, sl, bi_danh)
                    if th_a is None: bd.append(["duong-khong-giai", f"atime:{ten_luot}:{ca}"]); p_tap = {p}
                    ev_p = [k for pp, th, k in ev[ca] if p_tap & _giai_duong_tap(pp, sl, bi_danh, th)[1]]
                    doc, meta = any(k in ("doc", "thuc_thi", "liet_ke") for k in ev_p), any(k in ("meta", "vang", "khong_ro") for k in ev_p)
                    lop = ("khop" if doc else "chi-atime") if a1 > a0 else \
                        ("chi-strace-khong-giai-thich" if mount == "strictatime" and doi else "chi-strace-" + mount) if doc else \
                        "chi-strace-meta" if meta else "khong-truy-cap"
                    dc_atime.append([ten_luot, ca, p, lop])
                    if lop == "chi-atime":
                        th_luu = bi_danh.get(th_a, th_a) if th_a is not None else p
                        ev[ca].add((p, th_luu, "doc")); tep[ca].add((p, th_luu, "doc"))
                    if lop in ("chi-atime", "chi-strace-khong-giai-thich"): bd.append(["chenh-lech-atime", f"{ca}:{p}:{lop}"])
        ghi_truoc, wk, doc_luot = {}, {}, set()
        for ca in tt:
            for p, th, kieu in ev[ca]:
                if kieu not in DOC_KIEU: continue
                r_tap = _giai_duong_tap(p, sl, bi_danh, th)[1]
                for (w_ca, w_key), w_tap in ghi_truoc.items():
                    if w_ca == ca: continue
                    if r_tap & w_tap: canh.add((w_ca, ca, "tep:" + (p if p in w_tap else th if th in w_tap else w_key)))
                    elif any(a.startswith("/") and b.startswith("/") and ((kieu in ("liet_ke", "vang") and _duoi(a, b)) or _duoi(b, a)) for a in w_tap for b in r_tap):
                        canh.add((w_ca, ca, "tep:" + w_key))
            for p, th, kieu in ev[ca]:
                if kieu in GHI_KIEU: ghi_truoc.setdefault((ca, p), set()).update(_giai_duong_tap(p, sl, bi_danh, th)[1])
            for c, op, ten, _ in kq_tr["kenh"]:
                if c != ca: continue
                if op == "doc": canh.update((w, ca, "kenh:" + ten) for w in wk.get(ten, ()) if w != ca); doc_kenh.setdefault(ten, set()).add(ca); doc_luot.add(ten)
                elif op == "ghi": wk.setdefault(ten, []).append(ca)
        for ten, ws in wk.items():
            for w in ws if ten not in doc_luot else ():
                for sau in tt[tt.index(w) + 1:]:
                    canh.add((w, sau, "bao_thu")); bao_thu.add((w, sau, "kenh-khong-quan-sat-doc:" + ten, "tu_dong"))
    if bc["luot"]:
        thieu_cl = [c for c in ids if c not in co_lap_da]
        bd += [[ma, ct] for dk, ma, ct in (
            (not co_luot_du, "thieu-luot-du", ""), (not co_goc, "thieu-luot-goc", ""), (not co_dao, "thieu-luot-dao", ""),
            (bool(thieu_cl), "thieu-co-lap", ",".join(thieu_cl)),
            (bool(_CACHE_HOP - caches_du), "thieu-cache-lanh-am", ",".join(sorted(_CACHE_HOP - caches_du)))) if dk]
    for x, y, ly in canh_them:
        if x not in tep or y not in tep: bd.append(["canh-them-id-la", f"{x}>{y}"]); continue
        if not _la_chuoi(ly): bd.append(["canh-them-khong-ly-do", f"{x}>{y}"]); ly = "" if ly is None else str(ly)
        canh.add((x, y, "bao_thu")); bao_thu.add((x, y, ly, "them"))
    sau, tu, cha = {c: {y for x, y, _ in canh if x == c} for c in ids}, {}, {c: c for c in ids}
    for c in ids:
        da, ngan = set(), list(sau[c])
        while ngan:
            if (y := ngan.pop()) not in da: da.add(y); ngan.extend(sau.get(y, ()))
        tu[c] = da
    def goc(c):
        while cha[c] != c: c = cha[c]
        return c
    for x, y, _ in canh:
        if x in cha and y in cha: cha[goc(x)] = goc(y)
    nhom = {}
    for c in ids: nhom.setdefault(goc(c), []).append(c)
    anh_xa = {}
    for ten, db in man_sach.get("dot_bien", {}).items():
        f_all, f_loi = set(), False
        for x in [db["tep"], *db.get("phu_thuoc", [])]:
            th_x, tx = _giai_duong_tap(posixpath.join(man_sach.get("goc_trace", "/"), x), sl, bi_danh)
            if th_x is None: bd.append(["duong-khong-giai", f"dot_bien:{ten}:{x}"]); f_loi = True
            else: f_all |= tx
        ly, cham = [], {c for c in ids if any(_cham(p, th, k, f_all) for p, th, k in tep[c])}
        if f_loi or any(_cham(p, p, "doc", f_all) for p in chung_tap):
            cham, ly = set(ids), ly + (["duong-khong-giai"] if f_loi else ["nap-ngoai-cua-so"])
        if db.get("bien"):
            if db["bien"] in doc_kenh: cham |= doc_kenh[db["bien"]]
            else: cham, ly = set(ids), ly + ["bien-khong-quan-sat:" + db["bien"]]
        if db["dich"] not in cham: bd.append(["dich-khong-cham", ten])
        nhom_cham = {goc(c) for c in cham}
        anh_xa[ten] = {"ca": [c for c in ids if goc(c) in nhom_cham], "ly_do": ly}
    bc_sach = {"luot": luot_sach, **({"phi_quan_sat": dict(phi_sach)} if phi_sach is not None else {})}
    return dong_goi({"manifest": man_sach, "bang_chung": bc_sach, "thu_tu": ids,
                     "canh_tep": {c: sorted(list(e) for e in tep[c]) for c in ids}, "canh_ca": sorted(list(e) for e in canh),
                     "bao_dong": sorted([x, y] for x in ids for y in tu[x]), "nhom": sorted(nhom.values(), key=lambda g: ids.index(g[0])),
                     "canh_bao_thu": sorted(list(e) for e in bao_thu), "phu_thuoc_chung": sorted(chung),
                     "doi_chieu_atime": dc_atime, "bat_dinh": bd, "anh_xa": None if bd else anh_xa,
                     "phi_quan_sat": dict(phi_sach) if phi_sach is not None else None, "hop_le": not bd})

def dong_goi(tp):
    bam = {k: _bam(tp[k]) for k in THANH_PHAN}
    return {"schema": SCHEMA, "thanh_phan": tp, "bam": bam, "bam_goi": _bam(bam)}

def kiem_goi(goi, man_ngoai=_KHONG_CO, neo=_KHONG_CO):
    """Danh sách lỗi (rỗng = toàn vẹn). Kiểm neo ngoài, manifest, phí rồi dựng lại từ bằng chứng đã lọc."""
    if not isinstance(goi, dict) or goi.get("schema") != SCHEMA: return ["schema"]
    if set(goi) != KHOA_GOI: return ["khung-goi-la"]
    tp = goi.get("thanh_phan")
    if not isinstance(tp, dict) or set(tp) != set(THANH_PHAN): return ["thanh-phan-la"]
    bam = goi.get("bam") if isinstance(goi.get("bam"), dict) else {}
    loi = [f"bam-lech:{k}" for k in THANH_PHAN if bam.get(k) != _bam(tp[k])] + (["bam-la"] if set(bam) != set(THANH_PHAN) else []) + (["bam-goi-lech"] if goi.get("bam_goi") != _bam(bam) else [])
    if neo is not _KHONG_CO:
        if not isinstance(neo, dict) or set(neo) != _KHOA_NEO or not all(isinstance(v, str) and _RE_HEX64.fullmatch(v) for v in neo.values()): loi.append("neo-khong-hop-le")
        else: loi += [ma for k, ma in (("phi_quan_sat", "neo-phi-lech"), ("manifest", "neo-manifest-lech"), ("bang_chung", "neo-bang-chung-lech")) if _bam(tp[k]) != neo["bam_" + k]]
    if man_ngoai is not _KHONG_CO:
        if not isinstance(man_ngoai, dict): loi.append("manifest-khong-hop-le")
        else: loi += [f"{r}:{c}" if c else r for r, c in _kiem_man(man_ngoai)[1]] + (["khoa-lech"] if _bam(man_ngoai) != _bam(tp["manifest"]) else [])
    loi += [f"{r}:{c}" if c else r for r, c in _kiem_phi(tp["phi_quan_sat"])[1]]
    if isinstance(bc_tp := tp["bang_chung"], dict):
        if set(bc_tp) - _KHOA_BC: loi.append("khoa-ngoai-schema:bang_chung")
        loi += [f"trace-chua-loc:{li.get('ten', '')}" for li in (bc_tp.get("luot") if isinstance(bc_tp.get("luot"), list) else ()) if isinstance(li, dict) and isinstance(li.get("trace"), str) and _loc_trace(li["trace"]) != li["trace"]]
    cbt = tp["canh_bao_thu"]
    if not isinstance(cbt, list) or not all(isinstance(c, list) and len(c) == 4 and all(isinstance(v, str) for v in c) for c in cbt): return loi + ["canh-bao-thu-hong"]
    try:
        them = [c[:3] for c in cbt if c[3] == "them"]
        loi += [f"canh-them-khong-ly-do:{x}>{y}" for x, y, ly in them if not ly.strip()]
        lai = dung_ban_do(tp["manifest"], tp["bang_chung"], them)["thanh_phan"]
        if tp["thu_tu"] != lai["thu_tu"]: loi.append("thieu-id" if set(lai["thu_tu"]) - (set(tp["thu_tu"]) if isinstance(tp["thu_tu"], list) else set()) else "thu-tu-lech")
        for k, (ma_thieu, ma_la) in (("canh_ca", ("thieu-canh-ca", "canh-la")), ("bao_dong", ("thieu-bao-dong", "bao-dong-la"))):
            cu, moi = {tuple(e) for e in tp[k]}, {tuple(e) for e in lai[k]}
            loi += [f"{ma_thieu}:{e[0]}>{e[1]}" for e in sorted(moi - cu)] + [f"{ma_la}:{e[0]}>{e[1]}" for e in sorted(cu - moi)]
        for c, ds in lai["canh_tep"].items():
            cu_t, moi_t = {tuple(e) for e in tp["canh_tep"].get(c, [])}, {tuple(e) for e in ds}
            loi += [f"thieu-canh-tep:{c}:{e[0]}" for e in sorted(moi_t - cu_t)] + [f"canh-tep-la:{c}:{e[0]}" for e in sorted(cu_t - moi_t)]
    except (KeyError, TypeError, ValueError, AttributeError, IndexError) as ex: return loi + [f"khong-dung-lai:{type(ex).__name__}"]
    return loi + [f"lech:{k}" for k in THANH_PHAN if _bam(tp[k]) != _bam(lai[k])]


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
    return {"H": "a" * 40, "tree": "b" * 40, "ca": ["t_x", "t_y", "t_z", "t_w"], "goc_trace": "/k", "cwd_goc": "/k",
            "dot_bien": {"m1": {"tep": "ops/x.py", "dich": "t_z"}, "m2": {"tep": "w.txt", "dich": "t_w"},
                         "m3": {"tep": "ops/cong_cu_test.py", "dich": "t_x"}},
            "symlink": {"/k/lnk": "/k/data"}, "nguon": {"ci_yml_blob": "c" * 40, "harness_sha": "d" * 64},
            "lenh": "python ops/cong_cu_test.py", "van_tay_kiem_ke": "e" * 64, "sha256_test": "f" * 64, "so_manh": 8}


def _fx_trace_p5a2():
    m = lambda loai, i: f'100 stat("{MOC}{loai}/{i}", 0x1) = -1 ENOENT (No such file or directory)'
    return ['100 execve("/usr/bin/py", ["py", "h.py"], 0x7ffd /* 3 vars */) = 0', m("pha", "nap"),
            '100 openat(AT_FDCWD, "/k/ops/cong_cu_test.py", O_RDONLY|O_CLOEXEC) = 3', '100 close(3) = 0',
            m("vao", "t_x"), '100 openat(AT_FDCWD, "tmp/T", O_WRONLY|O_CREAT|O_TRUNC, 0644) = 3',
            '100 write(3, "v", 1) = 1', '100 close(3) = 0', m("ra", "t_x"),
            m("vao", "t_y"), '100 openat(AT_FDCWD, "/k/tmp/T", O_RDONLY) = 3',
            '100 clone(child_stack=NULL, flags=CLONE_CHILD_SETTID|SIGCHLD) = 101', '101 read(3, "v", 1) = 1',
            '101 +++ exited with 0 +++', '100 readlink("/k/lnk", "/k/data", 64) = 7',
            '100 openat(AT_FDCWD, "/k/lnk/f", O_RDONLY) = 4', '100 close(4) = 0', m("ghi", "V"), m("ra", "t_y"),
            m("vao", "t_z"), m("doc", "V"),
            '100 newfstatat(AT_FDCWD, "/k/ops/x.py", {st_mode=S_IFREG|0644, st_size=1, ...}, 0) = 0',
            '100 openat(AT_FDCWD, "/k/khong_co", O_RDONLY) = -1 ENOENT (No such file or directory)',
            '100 openat(AT_FDCWD, "/k/dir", O_RDONLY|O_DIRECTORY) = 4', '100 getdents64(4, 0x55 /* 3 entries */, 32768) = 72',
            m("ra", "t_z"), m("vao", "t_w"), '100 openat(AT_FDCWD, "/k/w.txt", O_RDONLY) = 5', '100 read(5, "w", 1) = 1',
            m("ra", "t_w"), '100 +++ exited with 0 +++']


def _trace_luot(pid, khoi):
    m = lambda l, i: f'{pid} stat("{MOC}{l}/{i}", 0x1) = -1 ENOENT (No such file or directory)'
    ra = [f'{pid} execve("/usr/bin/py", ["py", "h.py"], 0x7ffd /* 3 vars */) = 0', m("pha", "nap"), f'{pid} openat(AT_FDCWD, "/k/ops/cong_cu_test.py", O_RDONLY|O_CLOEXEC) = 3', f'{pid} close(3) = 0']
    for ten, dong in khoi: ra += [m("vao", ten)] + [d.replace("PID", pid) for d in dong] + [m("ra", ten)]
    return "\n".join(ra + [f'{pid} +++ exited with 0 +++']) + "\n"

def _fx_bc_p5a2(dong=None, atime=None, thu_tu=None):
    at = lambda tep: {"mount": "relatime", "cung_mount": True, "doi_chung": [5, 9], "tep": tep}
    m_op = {
        "t_x": ['PID openat(AT_FDCWD, "/k/tmp/T", O_WRONLY|O_CREAT|O_TRUNC, 0644) = 3', 'PID close(3) = 0'],
        "t_y": ['PID openat(AT_FDCWD, "/k/tmp/T", O_RDONLY) = 3', 'PID close(3) = 0', 'PID readlink("/k/lnk", "/k/data", 64) = 7', 'PID openat(AT_FDCWD, "/k/lnk/f", O_RDONLY) = 4', 'PID close(4) = 0', f'PID stat("{MOC}ghi/V", 0x1) = -1 ENOENT'],
        "t_z": [f'PID stat("{MOC}doc/V", 0x1) = -1 ENOENT', 'PID newfstatat(AT_FDCWD, "/k/ops/x.py", {}, 0) = 0', 'PID openat(AT_FDCWD, "/k/khong_co", O_RDONLY) = -1 ENOENT', 'PID openat(AT_FDCWD, "/k/dir", O_RDONLY|O_DIRECTORY) = 4', 'PID getdents64(4, 0x55, 32768) = 72'],
        "t_w": ['PID openat(AT_FDCWD, "/k/w.txt", O_RDONLY) = 5', 'PID read(5, "w", 1) = 1'],
    }
    at_ca = {"t_x": [["t_x", "/k/tmp/T", 1, 1]], "t_y": [["t_y", "/k/lnk/f", 1, 2]], "t_z": [["t_z", "/k/ops/x.py", 1, 1]], "t_w": [["t_w", "/k/w.txt", 1, 2]]}
    goc = {"ten": "goc", "ma_luot": "L-goc", "cache": "lanh", "thu_tu": thu_tu or ["t_x", "t_y", "t_z", "t_w"], "trace": "\n".join(dong or _fx_trace_p5a2()) + "\n", "atime": at([["t_w", "/k/w.txt", 1, 2]]) if atime is None else atime}
    dao = {"ten": "dao", "ma_luot": "L-dao", "cache": "am", "thu_tu": ["t_w", "t_z", "t_y", "t_x"], "trace": _trace_luot("200", [(c, m_op[c]) for c in ("t_w", "t_z", "t_y", "t_x")]), "atime": at([["t_w", "/k/w.txt", 2, 2]])}
    co_lap = [{"ten": f"co_lap_{c}", "ma_luot": f"L-{c}", "co_lap": True, "thu_tu": [c], "trace": _trace_luot(str(300 + i), [(c, m_op[c])]), "atime": at(at_ca[c])} for i, c in enumerate(("t_x", "t_y", "t_z", "t_w"))]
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
    _dam(ax["m1"]["ca"] == ["t_x", "t_y", "t_z"] and ax["m2"]["ca"] == ["t_w"], ax)
    _dam(ax["m3"] == {"ca": ["t_x", "t_y", "t_z", "t_w"], "ly_do": ["nap-ngoai-cua-so"]}, ax["m3"])
    _dam(["goc", "t_w", "/k/w.txt", "khop"] in tp["doi_chieu_atime"], tp["doi_chieu_atime"])
    _dam(kiem_goi(json.loads(json.dumps(goi)), _fx_man_p5a2()) == [], kiem_goi(goi, _fx_man_p5a2()))
    _dam(_chuan(goi) == _chuan(dung_ban_do(_fx_man_p5a2(), _fx_bc_p5a2())), "khong-xac-dinh")

def r05_canh_bo_quan_he():
    goi = dung_ban_do(_fx_man_p5a2(), _fx_bc_p5a2())
    for sua, mong in ((lambda tp: tp["canh_tep"]["t_y"].remove(["/k/tmp/T", "/k/tmp/T", "doc"]), "thieu-canh-tep:t_y:/k/tmp/T"),
                      (lambda tp: tp["canh_ca"].remove(["t_x", "t_y", "tep:/k/tmp/T"]), "thieu-canh-ca:t_x>t_y"),
                      (lambda tp: tp["canh_ca"].remove(["t_y", "t_z", "kenh:V"]), "thieu-canh-ca:t_y>t_z"),
                      (lambda tp: tp["bao_dong"].remove(["t_x", "t_z"]), "thieu-bao-dong:t_x>t_z"),
                      (lambda tp: tp["thu_tu"].reverse(), "thu-tu-lech"),
                      (lambda tp: tp["thu_tu"].remove("t_w"), "thieu-id"),
                      (lambda tp: tp["canh_tep"]["t_z"].remove(["/k/ops/x.py", "/k/ops/x.py", "meta"]), "thieu-canh-tep:t_z:/k/ops/x.py"),
                      (lambda tp: tp["canh_ca"].append(["t_w", "t_x", "nghi-an"]), "canh-la:t_w>t_x"),
                      (lambda tp: tp.__setitem__("phi_quan_sat", {"a_s": 1.0, "a2_s": 2.0}), "lech:phi_quan_sat"),
                      (lambda tp: tp["manifest"]["ca"].pop(), "khoa-lech")):
        g = json.loads(json.dumps(goi))
        sua(g["thanh_phan"])
        loi = kiem_goi(dong_goi(g["thanh_phan"]), _fx_man_p5a2())
        _dam(mong in loi, f"{mong} ∉ {loi}")
    g = json.loads(json.dumps(goi))
    g["thanh_phan"]["canh_ca"].pop()
    _dam("bam-lech:canh_ca" in kiem_goi(g), "sua canh khong bam lai")
    g = json.loads(json.dumps(goi))
    g["thanh_phan"]["doi_chung"] = {}
    _dam(kiem_goi(dong_goi(g["thanh_phan"])) == ["thanh-phan-la"], "goi mang doi_chung")
    g = json.loads(json.dumps(goi))
    g["doi_chung"] = {}
    _dam(kiem_goi(g) == ["khung-goi-la"], "khung goi la")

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
            ("bo-theo-doi-con", _fx_bc_p5a2([x for x in d0 if not x.startswith("101 ")]), "con-khong-theo-doi"),
            ("doi-dich-symlink", _fx_bc_p5a2([x.replace('"/k/data", 64', '"/k/khac", 64') for x in d0]), "symlink-lech"),
            ("cat-cuoi-trace", _fx_bc_p5a2(d0[:-3]), "pid-chua-thoat"),
            ("fd-la", _fx_bc_p5a2(d0[:i_w + 1] + ['100 read(9, "", 1) = 0'] + d0[i_w + 1:]), "fd-khong-ro"),
            ("gia-atime-khong-doi", _fx_bc_p5a2(atime={"mount": "relatime", "doi_chung": [5, 5], "tep": []}), "atime-mau-thuan"),
            ("chi-atime", _fx_bc_p5a2(atime={"mount": "relatime", "doi_chung": [5, 9], "tep": [["t_w", "/k/ops/x.py", 1, 2]]}), "chenh-lech-atime"),
            ("khac-mount", _fx_bc_p5a2(atime={"mount": "relatime", "doi_chung": [5, 9], "cung_mount": False, "tep": []}), "atime-khac-mount"),
            ("mount-la", _fx_bc_p5a2(atime={"mount": "la", "doi_chung": [5, 9], "tep": []}), "atime-mount-la"),
            ("strictatime-khong-doi", _fx_bc_p5a2(atime={"mount": "strictatime", "doi_chung": [5, 9], "tep": [["t_w", "/k/w.txt", 1, 1]]}), "chenh-lech-atime"),
            ("thieu-id-atime", _fx_bc_p5a2(atime={"mount": "relatime", "doi_chung": [5, 9], "tep": [["t_la", "/k/w.txt", 1, 2]]}), "ca-ngoai-manifest"),
            ("thieu-id-luot", _fx_bc_p5a2(thu_tu=["t_x", "t_y", "t_z"]), "thu-tu-khong-hop-le"),
            ("dao-thu-tu-khai", _fx_bc_p5a2(thu_tu=["t_w", "t_z", "t_y", "t_x"]), "thu-tu-lech")):
        tp = dung_ban_do(_fx_man_p5a2(), bc)["thanh_phan"]
        _dam(loai in [b[0] for b in tp["bat_dinh"]] and not tp["hop_le"] and tp["anh_xa"] is None, f"{ten}: {tp['bat_dinh']}")
        if ten == "chi-atime":
            _dam(["/k/ops/x.py", "/k/ops/x.py", "doc"] in tp["canh_tep"]["t_w"], "chi-atime phai giu canh duong")

def r01_atime():
    bc = _fx_bc_p5a2()
    bc["luot"][1]["trace"] = bc["luot"][1]["trace"].replace(
        '200 openat(AT_FDCWD, "/k/tmp/T", O_RDONLY) = 3',
        '200 openat(AT_FDCWD, "/k/only_dao.cfg", O_RDONLY) = 3')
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
    """Bảng đóng lớp F01–F07 (23 biểu hiện)."""
    def chen(bc, ca, dong):
        tr = bc["luot"][0]["trace"]
        tag = next(x for x in tr.splitlines() if f'/ra/{ca}"' in x)
        bc["luot"][0]["trace"] = tr.replace(tag, dong + "\n" + tag)
    m, bc = _fx_man_p5a2(), _fx_bc_p5a2()
    chen(bc, "t_x", '100 openat(AT_FDCWD, "/k/X.cfg", O_RDONLY) = 6')
    chen(bc, "t_y", '100 openat(AT_FDCWD, "/k/Y.cfg", O_RDONLY) = 7')
    bc["luot"][0]["trace"] = bc["luot"][0]["trace"].replace("/k/tmp/T", "/k/temp")
    chen(bc, "t_z", '100 openat(AT_FDCWD, "/k/tmp/T", O_RDONLY) = 8')
    m["dot_bien"].update(mx={"tep": "X.cfg", "dich": "t_x"}, my={"tep": "Y.cfg", "dich": "t_y"})
    tp = dung_ban_do(m, bc)["thanh_phan"]
    _dam(tp["hop_le"] and tp["anh_xa"]["mx"]["ca"] == ["t_x", "t_y", "t_z"] == tp["anh_xa"]["my"]["ca"], "F01")
    m, bc = _fx_man_p5a2(), _fx_bc_p5a2()
    chen(bc, "t_w", '100 openat(AT_FDCWD, "/k/tmp", O_RDONLY|O_DIRECTORY) = 6\n100 getdents64(6, 0x55, 32768) = 72\n100 openat(AT_FDCWD, "/k/data/f", O_RDONLY) = 7')
    m["dot_bien"]["link"] = {"tep": "lnk/f", "dich": "t_y"}
    tp = dung_ban_do(m, bc)["thanh_phan"]
    _dam(tp["hop_le"] and any(e[:2] == ["t_x", "t_w"] for e in tp["canh_ca"]) and tp["anh_xa"]["m2"]["ca"] == ["t_x", "t_y", "t_z", "t_w"] and "t_w" in tp["anh_xa"]["link"]["ca"], "F02")
    m_ng, bc_ng = _fx_man_p5a2(), _fx_bc_p5a2()
    chen(bc_ng, "t_w", '100 openat(AT_FDCWD, "/k/data/khac", O_RDONLY) = 8')
    m_ng["dot_bien"]["ngoai"] = {"tep": "data/khac", "dich": "t_w"}
    _dam(dung_ban_do(m_ng, bc_ng)["thanh_phan"]["anh_xa"]["ngoai"]["ca"] == ["t_w"], "F02 ngoai")
    m_ng["symlink"]["/k/vong"], m_ng["dot_bien"]["vong"] = "/k/vong", {"tep": "vong/a", "dich": "t_x"}
    _dam("duong-khong-giai" in [b[0] for b in dung_ban_do(m_ng, bc_ng)["thanh_phan"]["bat_dinh"]], "F02 vong")
    for k in ("H", "tree", "nguon", "so_manh", "sha256_test", "van_tay_kiem_ke"):
        mk = _fx_man_p5a2(); mk.pop(k)
        _dam(["manifest-thieu-khoa", k] in dung_ban_do(mk, _fx_bc_p5a2())["thanh_phan"]["bat_dinh"], k)
    bc = _fx_bc_p5a2(); bc["luot"][0].update(H="0" * 40, cache="?"); bc["luot"][0]["atime"]["H"] = "1" * 40
    _dam({"khoa-luot-lech", "khoa-atime-lech", "cache-khong-hop-le"} <= {b[0] for b in dung_ban_do(_fx_man_p5a2(), bc)["thanh_phan"]["bat_dinh"]}, "F03 lech")
    _dam("manifest-khong-hop-le" in kiem_goi(dung_ban_do(_fx_man_p5a2(), _fx_bc_p5a2()), None), "F03 null")
    for mong, sua in (
        ("thieu-atime", lambda b: b["luot"][0].pop("atime")), ("atime-thieu-tep", lambda b: b["luot"][0]["atime"].pop("tep")),
        ("atime-khac-mount", lambda b: b["luot"][0]["atime"].__setitem__("cung_mount", 0)),
        ("atime-doi-chung-giam", lambda b: b["luot"][0]["atime"].update(mount="noatime", doi_chung=[9, 5])),
        ("thieu-luot-dao", lambda b: b["luot"].pop(1)), ("thieu-co-lap", lambda b: b["luot"].pop(-1)),
        ("thieu-cache-lanh-am", lambda b: b["luot"][1].__setitem__("cache", "lanh")),
        ("luot-khong-tach-biet", lambda b: b["luot"][1].__setitem__("ma_luot", "L-goc")),
        ("thieu-phi-quan-sat", lambda b: b.pop("phi_quan_sat"))):
        bc = _fx_bc_p5a2(); sua(bc)
        tp = dung_ban_do(_fx_man_p5a2(), bc)["thanh_phan"]
        _dam(not tp["hop_le"] and tp["anh_xa"] is None and mong in [b[0] for b in tp["bat_dinh"]], mong)
    m, g = _fx_man_p5a2(), dung_ban_do(_fx_man_p5a2(), _fx_bc_p5a2())
    neo = tao_neo(g["thanh_phan"]["manifest"], g["thanh_phan"]["bang_chung"])
    def sua_goi(fn):
        t = json.loads(json.dumps(g["thanh_phan"])); fn(t)
        return kiem_goi(dong_goi(t), m, neo)
    def bo_kc(t):
        for l_i in t["bang_chung"]["luot"]: l_i["trace"] = "\n".join(s for s in l_i["trace"].split("\n") if "/k/khong_co" not in s)
        t["canh_tep"]["t_z"].remove(["/k/khong_co", "/k/khong_co", "vang"])
    _dam(kiem_goi(g, m, neo) == [] and "neo-bang-chung-lech" in sua_goi(bo_kc), "F05 trace")
    _dam("neo-phi-lech" in sua_goi(lambda t: (t["phi_quan_sat"].__setitem__("a_s", 1.0), t["bang_chung"]["phi_quan_sat"].__setitem__("a_s", 1.0))), "F05 phi")
    bc = _fx_bc_p5a2(); bc["doi_chung"] = {"A": "TEST_A", "A2": "TEST_B"}
    bc["luot"][0]["trace"] = bc["luot"][0]["trace"].replace('"w", 1', '"TEST_READ", 1')
    g_cn = dung_ban_do(m, bc)
    _dam(not g_cn["thanh_phan"]["hop_le"] and all(s not in _chuan(g_cn).decode("utf-8") for s in ("TEST_A", "TEST_B", "TEST_READ")), "F06 canary")
    _dam(any(x.startswith("trace-chua-loc:") for x in sua_goi(lambda t: t["bang_chung"]["luot"][0].__setitem__("trace", t["bang_chung"]["luot"][0]["trace"].replace('"", 1', '"TEST_READ", 1')))), "F06 loc")

def r_cli_xay_kiem():
    with tempfile.TemporaryDirectory(prefix="g5_p5a2_") as tmp:
        t = Path(tmp)
        p_man, p_bc, p_ra, p_ra2, p_neo = t / "m.json", t / "bc.json", t / "goi.json", t / "goi2.json", t / "neo.json"
        p_man.write_bytes(_chuan(_fx_man_p5a2())); p_bc.write_bytes(_chuan(_fx_bc_p5a2()))
        def chay_cli(*args):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()): return main(list(args)), buf.getvalue()
        _dam(chay_cli("xay", "--manifest", str(p_man), "--bang-chung", str(p_bc), "--ra", str(p_ra), "--xuat-neo", str(p_neo))[0] == 0, "xay rc=0")
        _dam(chay_cli("xay", "--manifest", str(p_man), "--bang-chung", str(p_bc), "--ra", str(p_ra2))[0] == 0, "xay2 rc=0")
        goc_bytes = p_ra.read_bytes()
        _dam(goc_bytes == p_ra2.read_bytes() and chay_cli("xay", "--manifest", str(p_man), "--bang-chung", str(p_bc), "--ra", str(p_ra))[0] == 2 and p_ra.read_bytes() == goc_bytes, "cam ghi de")
        trong_kho = _GOC_KHO / "_khong_duoc_ghi_p5a2.json"
        _dam(chay_cli("xay", "--manifest", str(p_man), "--bang-chung", str(p_bc), "--ra", str(trong_kho))[0] == 2 and not trong_kho.exists(), "cam ghi trong cay")
        rc, out = chay_cli("kiem", "--goi", str(p_ra), "--manifest", str(p_man), "--neo", str(p_neo))
        _dam(rc == 0 and json.loads(out)["che_do"] == "neo-doc-lap", out)
        p_null, p_mk = t / "null.json", t / "m_khac.json"
        p_null.write_text("null", encoding="utf-8"); p_mk.write_bytes(_chuan(dict(_fx_man_p5a2(), H="0" * 40)))
        _dam(chay_cli("kiem", "--goi", str(p_ra), "--manifest", str(p_null))[0] == 1 and chay_cli("kiem", "--goi", str(p_ra), "--manifest", str(p_mk))[0] == 1, "manifest")
        for ten, sua, mong in (("bg", lambda g: g.__setitem__("bam_goi", ("1" if g["bam_goi"][0] != "1" else "0") + g["bam_goi"][1:]), ["bam-goi-lech"]),
                               ("bt", lambda g: (g["bam"].__setitem__("canh_ca", "0" * 64), g.__setitem__("bam_goi", _bam(g["bam"]))), ["bam-lech:canh_ca"])):
            g, p_f = json.loads(goc_bytes), t / f"{ten}.json"
            sua(g); p_f.write_bytes(_chuan(g))
            rc, out = chay_cli("kiem", "--goi", str(p_f))
            _dam(rc == 1 and json.loads(out)["loi"] == mong, f"F07 {ten}: {rc} {out}")
        g, p_dao = json.loads(goc_bytes), t / "dao.json"
        g["thanh_phan"]["thu_tu"].reverse(); p_dao.write_bytes(_chuan(dong_goi(g["thanh_phan"])))
        _dam(chay_cli("kiem", "--goi", str(p_dao))[0] == 1, "sai thu tu bam lai")
        p_bd, p_gbd = t / "bc_bd.json", t / "gbd.json"
        p_bd.write_bytes(_chuan(_fx_bc_p5a2(atime={"mount": "relatime", "cung_mount": True, "doi_chung": [5, 5], "tep": [["t_w", "/k/w.txt", 1, 2]]})))
        _dam(chay_cli("xay", "--manifest", str(p_man), "--bang-chung", str(p_bd), "--ra", str(p_gbd))[0] == 1 and chay_cli("kiem", "--goi", str(p_gbd))[0] == 1, "bat dinh")


_CA.extend([r02_hoi_quy, r05_canh_chuan, r05_canh_bo_quan_he, r05_canh_bao_thu_phai_co_ly_do, r_trace_phan_chung, r01_atime, r_dong_lop_f01_f07, r_cli_xay_kiem])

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
    ap = argparse.ArgumentParser(description="P5a1/P5a2: đọc trace strace -f và dựng/kiểm bản đồ p5_map.v1 (ngoại tuyến).")
    ap.add_argument("--selftest", action="store_true", help="chạy tự kiểm")
    ap.add_argument("--doi-thuc", action="store_true", help="ca chưa đo (thiếu strace/Linux) tính là đỏ")
    sp = ap.add_subparsers(dest="lenh")
    x = sp.add_parser("xay")
    for t in ("--manifest", "--bang-chung", "--ra"): x.add_argument(t, required=True)
    x.add_argument("--canh-them")
    x.add_argument("--xuat-neo")
    k = sp.add_parser("kiem")
    k.add_argument("--goi", required=True)
    k.add_argument("--manifest")
    k.add_argument("--neo")
    a = ap.parse_args(argv)
    if a.lenh in ("xay", "kiem"):
        try:
            if a.lenh == "xay":
                if _trong(a.ra, _GOC_KHO) or (a.xuat_neo and _trong(a.xuat_neo, _GOC_KHO)):
                    print("TỪ CHỐI: đầu ra nằm trong cây làm việc", file=sys.stderr)
                    return 2
                goi = dung_ban_do(_doc_json(a.manifest), _doc_json(a.bang_chung), _doc_json(a.canh_them) if a.canh_them else ())
                if a.xuat_neo and Path(a.xuat_neo).exists(): raise FileExistsError(a.xuat_neo)
                with open(a.ra, "xb") as f: f.write(_chuan(goi))
                if a.xuat_neo:
                    with open(a.xuat_neo, "xb") as f: f.write(_chuan(tao_neo(goi["thanh_phan"]["manifest"], goi["thanh_phan"]["bang_chung"])))
                print(json.dumps({"bam_goi": goi["bam_goi"], "hop_le": goi["thanh_phan"]["hop_le"],
                                  "bat_dinh": goi["thanh_phan"]["bat_dinh"]}, ensure_ascii=False))
                return 0 if goi["thanh_phan"]["hop_le"] else 1
            goi = _doc_json(a.goi)
            man_ngoai = _doc_json(a.manifest) if a.manifest is not None else _KHONG_CO
            neo_ngoai = _doc_json(a.neo) if a.neo is not None else _KHONG_CO
            loi = kiem_goi(goi, man_ngoai, neo_ngoai)
            hop_le = isinstance(goi, dict) and isinstance(goi.get("thanh_phan"), dict) and goi["thanh_phan"].get("hop_le") is True
            che_do = "neo-doc-lap" if a.neo is not None else ("manifest-doc-lap" if a.manifest is not None else "noi-bo")
            print(json.dumps({"loi": loi, "hop_le": hop_le, "che_do": che_do}, ensure_ascii=False))
            return 0 if not loi and hop_le else 1
        except (OSError, ValueError, KeyError, TypeError) as ex:
            print(f"ĐẦU VÀO HỎNG: {type(ex).__name__}: {ex}", file=sys.stderr)
            return 2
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

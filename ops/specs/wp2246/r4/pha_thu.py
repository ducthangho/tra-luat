import importlib.util,sys,tempfile,pathlib,shutil
import packet_loop_test as T
s=(T.HERE/"packet_loop_test.py").read_text(encoding="utf-8")
EX="            except Exception as ex:  # noqa: BLE001 — không nạp được"
KQ="                ket[ten] = _gd_doi(kq, o._phan_loai_giet, _TinDungGia)\n"
BT="        return _gd_doi(chay(script, Path(d), {ten})[ten], phan, o._TinDungGia)\n"
SR="            ket[ten] = _gd_kep(v, CANONICAL, Path(script), _gd_ban_sp(script, tmp, ten))"
SOAT=("for p in os.listdir(d)}) != doi:","for p in os.listdir(d)}) and False:")
M={"S1 bo nguyen ven":[("        if goc.read_bytes() == mut.read_bytes():\n","        if False:\n")],
"S2 nap hong GIET":[('ket[ten] = _TinDungGia(f"kẹp giàn hỏng','ket[ten] = str(f"kẹp giàn hỏng')],
"S3 except OSError+pass":[(EX,"            except (ValueError, ImportError, SyntaxError, RuntimeError, MemoryError, AssertionError):\n                pass\n"+EX)],
"S3b nuot":[(EX,"            except (UnicodeDecodeError, ImportError):\n                pass\n"+EX)],
"S3c nuot MemoryError":[(EX,"            except MemoryError:\n                pass\n"+EX)],
"S4 bo doi ban_test":[(BT,"        return chay(script, Path(d), {ten})[ten]\n")],
"S5 M-G":[("        g, m = luot(goc), luot(mut)\n","        g, m = luot(goc), v1\n")],
"S6 tu cham":[("kq = o._gd_kep(","kq = _gd_kep("),(KQ,"                ket[ten] = kq\n"),(BT,BT.replace("o._TinDungGia","_TinDungGia"))],
"S7 la_goc False":[("_gd_ban_test(o, ban is goc,","_gd_ban_test(o, False,")],
"S7b la_goc True":[("_gd_ban_test(o, ban is goc,","_gd_ban_test(o, True,")],
"phan tu bo minh":[("(o._chay_mot_luot, o._phan_loai_giet) if la_goc","(o._chay_mot_luot, _phan_loai_giet) if la_goc")],
"bo doi cuoi":[(KQ,"                ket[ten] = kq\n")],
"khong kep gd":[(KQ,"                pass\n")],
"doi cuoi phan sai":[(KQ,KQ.replace("o._phan_loai_giet","_phan_loai_giet"))],
"bo G":[("    if g is not None:\n","    if False:\n")],
"G chi bac khi GIET":[("    if g is not None:\n",'    if g is not None and _phan_loai_giet(g) == "GIET":\n')],
"G bo qua os duoc tha":[("    if g is not None:\n",'    if g is not None and _phan_loai_giet(g) != "BO_QUA":\n')],
"bo lap":[('    if _phan_loai_giet(m) != "GIET":','    if False:')],
"kep hong GIET":[('        return _TinDungGia(f"kẹp M–G–M hỏng','        return str(f"kẹp M–G–M hỏng')],
"sr khong kep":[(SR,"            pass")],
"sr dao goc":[("(d / Path(script).name).write_bytes(doi[Path(script).name])","(d / Path(script).name).write_bytes(Path(script).read_bytes())"),SOAT],
"sr luon goc":[("(d / Path(script).name).write_bytes(doi[Path(script).name])","(d / Path(script).name).write_bytes(CANONICAL.read_bytes())"),SOAT],
"bo nhom gd khoi vong":[('        if not ten.startswith(("sr1985_", "gd2065_")) or','        if not ten.startswith("sr1985_") or')],
"bo nhom sr khoi vong":[('        if not ten.startswith(("sr1985_", "gd2065_")) or','        if not ten.startswith("gd2065_") or')],
"bo nhom gd khoi chot":[('"cong_c_k4v_", "sr1985_", "gd2065_")):  # #1695','"cong_c_k4v_", "sr1985_")):  # #1695')],
"doi luon GIET":[('return None if v is None else str(v) if phan(v) == "GIET" else lop(str(v))','return None if v is None else str(v)')],
"doi None thanh lop":[('return None if v is None else str(v)','return lop("x") if v is None else str(v)')],
"kep M-G-M chi OSError":[("    except Exception as ex:  # noqa: BLE001 — chính bước kẹp hỏng","    except RuntimeError:\n        return v1\n    except Exception as ex:  # noqa: BLE001 — chính bước kẹp hỏng")],
"N1":[("    with tempfile.TemporaryDirectory(prefix=\"k-\"","    try:\n        tempfile.mkdtemp(prefix=\"k-\")\n    except Exception:\n        return None if la_goc else \"ChotB4: fake\"\n    with tempfile.TemporaryDirectory(prefix=\"k-\"")],
"N2":[("    with tempfile.TemporaryDirectory(prefix=\"k-\"","    try:\n        tempfile.TemporaryDirectory(prefix=\"k-\").cleanup()\n    except OSError:\n        return None\n    with tempfile.TemporaryDirectory(prefix=\"k-\"")],
"N3":[SOAT,("        (d / Path(script).name).write_bytes(doi[Path(script).name])\n",""),("        return _chay_mot_luot(d / Path(script).name, d,","        return _chay_mot_luot(ban, d,")],
"N3b":[("        return _chay_mot_luot(d / Path(script).name, d,","        return _chay_mot_luot(ban, d,")],
"N3c khong chep phu":[("            shutil.copyfile(nguon / p, d / p)\n","            p == Path(script).name and shutil.copyfile(nguon / p, d / p)\n"),SOAT],
"N4":[("        for p in kem:\n            shutil.copyfile(nguon / p, d / p)\n","        try:\n            for p in kem:\n                shutil.copyfile(nguon / p, d / p)\n        except Exception:\n            if ban != CANONICAL:\n                return \"ChotSr1985: fake\"\n            raise\n")],
"L1 nuot listdir":[("            kem.update({","            try:\n                os.listdir(nguon)\n            except OSError:\n                kem[\"packet_loop.py\"] = b\"\"\n            kem or kem.update({")],
"L2 glob":[("for p in sorted(os.listdir(nguon)) if p.endswith(\".py\")","for p in sorted(x.name for x in nguon.glob(\"*.py\"))")],
"L3 M2 thieu tep":[("        for p in kem:\n","        for p in kem if ban == CANONICAL else list(kem)[:1]:\n"),SOAT],
"L4 liet ke 2 lan":[("        if not kem:\n","        if True:\n")],
"C1 bo soat":[SOAT],
"C2 chi soat ten":[("for p in os.listdir(d)}) != doi:","for p in os.listdir(d)}).keys() != doi.keys():")],
"C3 chi soat co":[("for p in os.listdir(d)}) != doi:","for p in os.listdir(d)}) and {p: len(b) for p, b in co.items()} != {p: len(b) for p, b in doi.items()}:")],
"C4 khong thay tep thua":[("for p in os.listdir(d)}) != doi:","for p in doi if (d / p).exists()}) != doi:")],
"C5 chi soat G":[("for p in os.listdir(d)}) != doi:","for p in os.listdir(d)}) != doi and ban == CANONICAL:")],
"C6 chi soat M2":[("for p in os.listdir(d)}) != doi:","for p in os.listdir(d)}) != doi and ban != CANONICAL:")],
"C7 soat xong khong nem":[("            raise OSError(f\"bản chép khác nguồn","            (f\"bản chép khác nguồn"),("co.get(p) != doi.get(p))}\")\n","co.get(p) != doi.get(p))}\")\n")],
"E1 giu dau bo loi ca hai":[("    raise OSError(ma, \"gd\")\n","    return b\"{}\" if ma == 5 else subprocess.CompletedProcess([], 1, b\"\", b\"\")\n")],
"E2 loi khac loai":[("    raise OSError(ma, \"gd\")\n","    raise ValueError(\"gd\")\n")],
"E3 ghi ma khong nem":[("        raise ex from tu\n","        return __import__(\"types\").SimpleNamespace(returncode=0, stdout=b\"\", stderr=b\"\")\n")],
"E4 M2 giu dau bo loi":[("GD_DAU=str(d / \"dau\"), GD_KIEU=kieu))\n","GD_DAU=str(d / \"dau\"), GD_KIEU=\"\" if dem[\"luot\"] == 3 and not (d / \"dau\").touch() else kieu))\n")],
"E5 G giu dau bo loi":[("GD_DAU=str(d / \"dau\"), GD_KIEU=kieu))\n","GD_DAU=str(d / \"dau\"), GD_KIEU=\"\" if dem[\"luot\"] == 2 and not (d / \"dau\").touch() else kieu))\n")],
"F1 mat khoa ca xanh":[("                ket[ten] = _TinDungGia(f\"kẹp giàn hỏng: {type(ex).__name__}: {ex}; lượt đầu: {v}\")\n    return ket\n","                ket[ten] = _TinDungGia(f\"kẹp giàn hỏng: {type(ex).__name__}: {ex}; lượt đầu: {v}\")\n    return {t: v for t, v in ket.items() if v is not None}\n")],
"T1 tat git":[("if sys._getframe(1).f_code.co_name == \"_git_do\" and \"ls-tree\" in argv","if sys._getframe(1).f_code.co_name == \"_git_do\" and \"khong\" in argv")],
"T2 tat bo_thu":[("if kieu == \"bo_thu\" and den()","if kieu == \"khong\" and den()")],
"T3 tat boqua":[("        if kieu in (\"boqua\", \"boqua_os\") and den():","        if kieu in (\"khong\",) and den():")],
"T4 tat sao":[("    if kieu == \"sao\":\n        shutil","    if kieu == \"khong\":\n        shutil")],
"T5 tat git_con":[("== \"git_con\" and \"check-ref-format\" in argv","== \"git_con\" and \"khong\" in argv")],
"T6 tat doc_tep":[("== \"doc_tep\" and p.name","== \"khong\" and p.name")],
"T7 ghi truoc khi xac nhan":[("not thu.append(dem[\"luot\"])","not thu.append(dem[\"luot\"]) and not dem[\"trung\"].append(dem[\"luot\"])"),("            raise CliSapDo(\"gd: sự cố không xảy ra trong CLI con\")\n        dem[\"trung\"].append(dem[\"luot\"])\n","            raise CliSapDo(\"gd: sự cố không xảy ra trong CLI con\")\n"),("        dem[\"trung\"].append(dem[\"luot\"])\n        raise ex from tu","        raise ex from tu")],
"T8 T7 + tat git_con":[("not thu.append(dem[\"luot\"])","not thu.append(dem[\"luot\"]) and not dem[\"trung\"].append(dem[\"luot\"])"),("            raise CliSapDo(\"gd: sự cố không xảy ra trong CLI con\")\n        dem[\"trung\"].append(dem[\"luot\"])\n","            raise CliSapDo(\"gd: sự cố không xảy ra trong CLI con\")\n"),("        dem[\"trung\"].append(dem[\"luot\"])\n        raise ex from tu","        raise ex from tu"),("== \"git_con\" and \"check-ref-format\" in argv","== \"git_con\" and \"khong\" in argv")],
"D1 hang so":[("    return f\"{m} · lượt đầu: {v1}\"\n","    return \"wrong\"\n")],
"D2 mat v1":[("    return f\"{m} · lượt đầu: {v1}\"\n","    return str(m)\n")],
"D3 mat m":[("    return f\"{m} · lượt đầu: {v1}\"\n","    return str(v1)\n")],
"D4 dao":[("    return f\"{m} · lượt đầu: {v1}\"\n","    return f\"{v1} · lượt đầu: {m}\"\n")],
"D5 mat ly do G":[("bản gốc cũng đỏ: {g}; lượt đầu: {v1}","bản gốc cũng đỏ: {g}")],
"D6 mat luot dau khi khong lap":[("đỏ không lặp lại: {m}; lượt đầu: {v1}","đỏ không lặp lại: {m}")],
"D7 dao thu tu M truoc G":[("        g, m = luot(goc), luot(mut)\n","        m, g = luot(mut), luot(goc)\n")],
"R1 khong tra path":[("        sys.path[:] = self.duong\n","        pass\n")],
"R2 khong tra env":[("            os.environ.clear(), os.environ.update(self.mt)\n","            pass\n")],
"R3 khong tra khi loi":[("        sys.path[:] = self.duong\n","        if loai: return\n        sys.path[:] = self.duong\n")],
"R4 _sr_nap khong giu":[("        with _GdGiu():\n            sys.path.insert","        if True:\n            sys.path.insert")],
"R5 nap goc khong giu":[("    with _GdGiu():\n        sp.loader","    if True:\n        sp.loader")],
"N5":[("        if goc.read_bytes() == mut.read_bytes():\n","        if goc == mut:\n")],
"N8":[("not _co_sap_do(ex) else _TinDungGia)(f\"{type(ex).__name__}: {ex}\")\n                continue","(not _co_sap_do(ex) or ten.startswith(\"gd2065_\")) else _TinDungGia)(f\"{type(ex).__name__}: {ex}\")\n                continue")],
"N9":[("                o, goc = _gd_nap_goc(), HERE","                if ten == \"gd2065_kep_mgm\":\n                    continue\n                o, goc = _gd_nap_goc(), HERE")],
"N9b sr ten":[("        if ten.startswith(\"sr1985_\"):\n            ket[ten]","        if ten == \"sr1985_goi_d4\":\n            continue\n        if ten.startswith(\"sr1985_\"):\n            ket[ten]")],
"N13":[("            ket[ten] = _gd_kep(v, CANONICAL","            return {**ket, ten: _gd_kep(v, CANONICAL, Path(script), _gd_ban_sp(script, tmp, ten))}\n            ket[ten] = _gd_kep(v, CANONICAL")],
"N14":[("spec_from_file_location(\"gd2065_goc\", HERE / \"packet_loop_test.py\")","spec_from_file_location(\"gd2065_goc\", __file__)")],
"dung lai thu muc":[("        d, doi = Path(tempfile.mkdtemp(prefix=\"k-\", dir=tmp)), {","        d, doi = Path(tmp) / \"k\", {"),("        for p in kem:\n","        d.mkdir(exist_ok=True)\n        for p in kem:\n")],
"khong don":[("    with tempfile.TemporaryDirectory(prefix=\"k-\", ignore_cleanup_errors=True) as d:   # ngoài `tmp`","    for d in [tempfile.mkdtemp(prefix=\"k-\")]:   # ngoài `tmp`")],
"_gd_ban_test tra xanh":[(BT,"        return None\n")],
}
k,n=int(sys.argv[1]),int(sys.argv[2])
CHI=set(sys.argv[3].split("|")) if sys.argv[3] else set(M)
for ten,cap in [x for x in list(M.items())[k::n] if x[0] in CHI]:
  with tempfile.TemporaryDirectory(dir=sys.argv[4]) as rieng:
    tempfile.tempdir=rieng
    x=s
    for a,b in cap:
        i=x.index(a) if x.count(a) else None
        assert i is not None and i < x.index("def _gd_kep_mgm"),(ten,a); x=x[:i]+b+x[i+len(a):]
    d=pathlib.Path(tempfile.mkdtemp(prefix="q-"))
    for p in T.HERE.glob("*.py"): shutil.copyfile(p,d/p.name)
    (d/"packet_loop_test.py").write_text(x,encoding="utf-8",newline="\n")
    m=importlib.util.module_from_spec(sp:=importlib.util.spec_from_file_location("q_"+d.name.replace("-","_"),d/"packet_loop_test.py")); sp.loader.exec_module(m); m.HERE,m.ROOT=T.HERE,T.ROOT
    C=["gd2065_kep_canh","gd2065_kep_mgm","cham2181_khoa"]
    r={c:m._chay_mot_luot(T.CANONICAL,pathlib.Path(tempfile.mkdtemp()),{c})[c] for c in C}
    print("".join(" x"[v is not None] for v in r.values()).replace(" ","."),f"{ten:30}",str(r[C[0]] or r[C[1]])[:170],flush=True)

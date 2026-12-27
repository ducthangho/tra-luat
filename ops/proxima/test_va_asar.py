#!/usr/bin/env python3
"""Kiểm thử và tự đột biến cho va_asar.py (N1, N2)."""
from __future__ import annotations

import contextlib, hashlib, json, os, re, struct, subprocess, sys, tempfile, types
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import va_asar as va_goc  # noqa: E402
KHOI = 4194304

class LoiKhangDinh(AssertionError):
    """Ngoại lệ khẳng định kèm mã để phân biệt đích đột biến."""
    def __init__(self, ma: str, msg: str = "") -> None: self.ma = ma; super().__init__(f"[{ma}] {msg}" if msg else ma)

def _chot(ok: bool, ma: str, msg: str = "") -> None:
    if not ok: raise LoiKhangDinh(ma, msg)
def _sha256(b: bytes) -> str: return hashlib.sha256(b).hexdigest()
def _blob(b: bytes) -> str: return hashlib.sha1(f"blob {len(b)}\0".encode("ascii") + b).hexdigest()
def _meta(m: dict) -> tuple: return ({k: v for k, v in m.items() if k != "offset"}, list(m))
def _giong_thu_tu(a, b) -> bool:
    if type(a) is not type(b): return False
    if isinstance(a, dict): return list(a.keys()) == list(b.keys()) and all(_giong_thu_tu(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)): return len(a) == len(b) and all(_giong_thu_tu(x, y) for x, y in zip(a, b))
    return a == b
def _giong_khoa(a, b) -> bool:
    if isinstance(a, dict) and isinstance(b, dict):
        return list(a.keys()) == list(b.keys()) and all(_giong_khoa(a[k], b[k]) for k in a)
    return not isinstance(a, dict) and not isinstance(b, dict)
def _integrity(b: bytes) -> dict:
    h = _sha256(b)
    return {"algorithm": "SHA256", "hash": h, "blockSize": KHOI, "blocks": [_sha256(b[i:i + KHOI]) for i in range(0, len(b), KHOI)] or [h]}
def doc_asar_doc_lap(path: Path):
    """Bộ đọc ASAR độc lập kiểm tra đầy đủ cấu trúc B3 và integrity."""
    raw = path.read_bytes(); u0, hdr_sz, pay_sz, json_len = struct.unpack_from("<4I", raw, 0); ds = 8 + hdr_sz
    _chot(len(raw) >= 16 and u0 == 4 and pay_sz == hdr_sz - 4 and pay_sz % 4 == 0 and 16 + json_len <= ds <= len(raw), "B3_HEADER", "Header sai")
    _chot(ds - 16 - json_len == (-json_len) % 4, "B3_DEM_TOI_THIEU", "Đệm thừa")
    _chot(raw[16 + json_len:ds] == b"\x00" * (ds - 16 - json_len), "B3_DEM_KHONG_0", "Đệm khác 0")
    raw_j = raw[16:16 + json_len]; hdr = json.loads(raw_j.decode("utf-8"))
    _chot(raw_j == json.dumps(hdr, ensure_ascii=False, separators=(",", ":")).encode("utf-8"), "B3_JSON_THUA", "JSON thừa")
    entries, dir_keys, dir_meta, packed = {}, {}, {}, []
    def walk(node: dict, prefix: str = "") -> None:
        files = node["files"]; dir_keys[prefix] = list(files.keys()); dir_meta[prefix] = ({k: v for k, v in node.items() if k != "files"}, list(node))
        for name, item in files.items():
            rel = f"{prefix}/{name}" if prefix else name
            if "files" in item: _chot("offset" not in item, "B3_META_THU_MUC", rel); walk(item, rel)
            elif item.get("unpacked") or "link" in item: _chot("offset" not in item, "B3_DAC_BIET", rel); entries[rel] = (item, None)
            else:
                _chot(isinstance(item["offset"], str) and bool(re.fullmatch(r"\d+", item["offset"])), "B3_OFFSET_STR", rel)
                _chot(isinstance(item["size"], int) and not isinstance(item["size"], bool), "B3_SIZE_INT", rel)
                off, sz = int(item["offset"]), item["size"]; data = raw[ds + off:ds + off + sz]
                _chot(len(data) == sz and item["integrity"] == _integrity(data) and (sz >= KHOI or len(item["integrity"]["blocks"]) == 1), "B3_INTEGRITY", rel)
                entries[rel] = (item, data); packed.append((off, rel, sz))
    walk(hdr); packed.sort(key=lambda x: (x[0], x[2] != 0, x[1])); cur = 0
    for off, rel, sz in packed:
        if sz: _chot(off == cur, "B3_VUNG_DU_LIEU", rel); cur += sz
        else: _chot(0 <= off <= len(raw) - ds, "B3_OFFSET_RONG", rel)
    _chot(ds + cur == len(raw), "B3_VUNG_DU_LIEU", "Sai tổng"); return entries, dir_keys, dir_meta, packed, ds - 16 - json_len
def kiem_tra_b3(vao: Path, ra: Path, changed: set[str], added: set[str], expected_blobs: dict[str, str], parent_tail: tuple[str, str] | None = None) -> int:
    e0, k0, dm0, p0, _ = doc_asar_doc_lap(vao); e1, k1, dm1, p1, pad1 = doc_asar_doc_lap(ra)
    _chot(set(e1) - set(e0) == added and not (set(e0) - set(e1)), "B3_TAP_MUC", "Tập mục lệch")
    _chot(set(dm1) == set(dm0) and all(_giong_thu_tu(dm1[d], dm0[d]) for d in dm0), "B3_META_THU_MUC", "Metadata thư mục đổi")
    for d in k0: _chot(k1[d] == (k0[d] + [parent_tail[1]] if parent_tail and d == parent_tail[0] else k0[d]), "B3_THU_TU_THU_MUC", d)
    for rel, (m0, d0) in e0.items():
        m1, d1 = e1[rel]
        if rel in changed:
            _chot(_blob(d1) == expected_blobs[rel], "B3_BLOB_DOI", rel)
            _chot(_giong_khoa(m0, m1), "B3_THU_TU_MUC_VA", rel)
        else: _chot(d1 == d0 and _giong_thu_tu(_meta(m0), _meta(m1)), "B3_KHONG_DOI", rel)
    for rel in added:
        _chot(_blob(e1[rel][1]) == expected_blobs[rel], "B3_BLOB_DOI", rel)
        _chot(_giong_thu_tu(e1[rel][0]["integrity"], _integrity(e1[rel][1])), "B3_INTEGRITY", rel)
    _chot([rel for _, rel, _ in p1] == [rel for _, rel, _ in p0] + sorted(added), "B3_THU_TU_PAYLOAD", "Payload sai"); return pad1
def _tao_mau(p: Path):
    big = b"//" + (b"0123456789ABCDEF" * (KHOI // 16)) + b"DU_KHOI_HAI_17_B!\n"; main_duoi = b"//1\n//2\n//3\n" + big
    main0, main1 = b"const x = 'goc';\n" + main_duoi, b"const x = 'moi';\n" + main_duoi
    items = [("z-rỗng000.txt", b"", {}), ("assets/lớn.bin", big, {}), ("bin/chạy.sh", b"#!/bin/sh\necho ok\n", {"executable": True}),
             ("electron/api/a-trước.cjs", b"// truoc\n", {}), ("electron/api/rest-api.cjs", b"const a = 1;\n", {}),
             ("electron/api/z-sau1.cjs", b"// sau\n", {}), ("electron/main-v2.cjs", main0, {}), ("tệp-Việt.txt", "nội dung Việt\n".encode("utf-8"), {})]
    hdr, chunks, cur = {"files": {}}, [], 0
    for rel, data, extra in items:
        node = hdr
        for part in rel.split("/")[:-1]: node = node["files"].setdefault(part, {"files": {}})
        node["files"][rel.rsplit("/", 1)[-1]] = {"size": len(data), "integrity": _integrity(data), "offset": str(cur), **extra}; chunks.append(data); cur += len(data)
    hdr["files"].setdefault("native", {"files": {}})["files"]["thật.node"] = {"size": 4, "integrity": _integrity(b"NODE"), "unpacked": True}
    hdr["files"]["liên-kết.lnk"] = {"link": "bin/chạy.sh"}
    jb = json.dumps(hdr, ensure_ascii=False, separators=(",", ":")).encode("utf-8"); assert len(jb) % 4 != 0; pad = (-len(jb)) % 4; vao = p / "vao.asar"
    vao.write_bytes(struct.pack("<4I", 4, 8 + len(jb) + pad, 4 + len(jb) + pad, len(jb)) + jb + (b"\x00" * pad) + b"".join(chunks))
    d1 = "diff --git a/electron/api/rest-api.cjs b/electron/api/rest-api.cjs\n--- a/electron/api/rest-api.cjs\n+++ b/electron/api/rest-api.cjs\n@@ -1 +1 @@\n-const a = 1;\n+const a = 2;\n"
    d2 = "diff --git a/electron/api/service-policy.cjs b/electron/api/service-policy.cjs\nnew file mode 100644\n"
    d2 += "--- /dev/null\n+++ b/electron/api/service-policy.cjs\n@@ -0,0 +1 @@\n+module.exports = { ok: true };\n"
    d3 = "diff --git a/electron/main-v2.cjs b/electron/main-v2.cjs\n--- a/electron/main-v2.cjs\n+++ b/electron/main-v2.cjs\n@@ -1,4 +1,4 @@\n-const x = 'goc';\n+const x = 'moi';\n //1\n //2\n //3\n"
    patch = p / "va.patch"; patch.write_bytes((d1 + d2 + d3).encode("utf-8"))
    blobs = {"electron/api/rest-api.cjs": _blob(b"const a = 2;\n"), "electron/main-v2.cjs": _blob(main1), "electron/api/service-policy.cjs": _blob(b"module.exports = { ok: true };\n")}
    return vao, {"ban_va": patch, "nen_sha256": _sha256(vao.read_bytes()), "ban_va_sha256": _sha256(patch.read_bytes()), "blob_sau_va": blobs}
def _chay_dung(mod, vao: Path, ra: Path, kw: dict, msg: str, ma: str, pre_ra: str | None = None) -> None:
    vao_sha = _sha256(vao.read_bytes())
    try: mod.va_asar(vao, ra, **kw)
    except mod.LoiVaAsar as exc:
        _chot(_sha256(vao.read_bytes()) == vao_sha, "BAO_TOAN_VAO", "Đầu vào đổi"); _chot(not list(ra.parent.glob(".va_asar_*")), "DON_TAM", "Còn tạm")
        _chot((_sha256(ra.read_bytes()) == pre_ra) if pre_ra is not None else (not os.path.lexists(ra)), "BAO_TOAN_RA", "Đích đổi")
        _chot(msg in str(exc).lower(), ma, f"Sai thông báo: {exc}"); return
    raise LoiKhangDinh(ma, "Mong đợi LoiVaAsar")
def _chay_boc_git(mod, vao: Path, ra: Path, kw: dict, ma: str, kiem) -> None:
    orig_run = mod.subprocess.run; sau_git, git_rcs, loi = None, [], None
    def boc_run(*a, **k):
        nonlocal sau_git; res = orig_run(*a, **k); git_rcs.append(res.returncode); cwd = k.get("cwd")
        if cwd is not None: sau_git = {p.relative_to(cwd).as_posix(): p.read_bytes() for p in Path(cwd).rglob("*") if p.is_file()}
        return res
    with mock.patch.object(mod.subprocess, "run", side_effect=boc_run):
        try: mod.va_asar(vao, ra, **kw)
        except mod.LoiVaAsar as exc: loi = exc
    if git_rcs: kiem(sau_git, git_rcs)
    if loi is not None: raise loi
    _chot(bool(git_rcs), ma, "Không gọi git")
def ca_b3_va_lap_lai(mod) -> None:
    with tempfile.TemporaryDirectory() as td:
        p = Path(td); vao, kw = _tao_mau(p); ra1, ra2 = p / "ra1" / "app.asar", p / "ra2" / "app.asar"
        h1, h2 = mod.va_asar(vao, ra1, **kw), mod.va_asar(vao, ra2, **kw)
        _chot(h1 == h2 == _sha256(ra1.read_bytes()) == _sha256(ra2.read_bytes()), "TAT_DINH", "Không tất định")
        pad1 = kiem_tra_b3(vao, ra1, {"electron/api/rest-api.cjs", "electron/main-v2.cjs"}, {"electron/api/service-policy.cjs"}, kw["blob_sau_va"], ("electron/api", "service-policy.cjs"))
        _chot(pad1 > 0 and not list(ra1.parent.glob(".va_asar_*")), "DON_TAM", "Đệm/tạm sai")
def _ca_loi(mod, che_do: str) -> None:
    with tempfile.TemporaryDirectory() as td:
        p = Path(td); vao, kw = _tao_mau(p); ra = p / "ra.asar"
        if che_do == "nen": _chay_dung(mod, vao, ra, {**kw, "nen_sha256": "0" * 64}, "băm nền", "NEN_SHA")
        elif che_do == "va": _chay_dung(mod, vao, ra, {**kw, "ban_va_sha256": "0" * 64}, "bản vá khác b1", "VA_SHA")
        elif che_do == "trung": _chay_dung(mod, vao, vao, kw, "trùng", "TRUNG_VAO", kw["nen_sha256"])
        elif che_do == "blob": _chay_dung(mod, vao, ra, {**kw, "blob_sau_va": {**kw["blob_sau_va"], "electron/main-v2.cjs": "f" * 40}}, "blob sau vá sai", "BLOB_SAI")
        elif che_do == "crlf":
            crlf = p / "c.patch"; crlf.write_bytes(kw["ban_va"].read_bytes().replace(b"\n", b"\r\n")); _chay_dung(mod, vao, ra, {**kw, "ban_va": crlf}, "bản vá khác b1", "VA_CRLF")
        elif che_do == "ton_tai":
            ra.write_bytes(b"GIU")
            with mock.patch.object(mod, "_ap_va", side_effect=LoiKhangDinh("RA_TON_TAI", "Chậm")): _chay_dung(mod, vao, ra, kw, "tồn tại", "RA_TON_TAI", _sha256(b"GIU"))
        elif che_do == "apply":
            bad = p / "b.patch"; bad.write_bytes(b"diff --git a/electron/main-v2.cjs b/electron/main-v2.cjs\n--- a/electron/main-v2.cjs\n+++ b/electron/main-v2.cjs\n@@ -1 +1 @@\n-SAI\n+x\n")
            _chay_dung(mod, vao, ra, {**kw, "ban_va": bad, "ban_va_sha256": _sha256(bad.read_bytes())}, "git apply", "GIT_APPLY")
        elif che_do == "tam":
            orig = mod.os.fsync
            def fsync_chen(*a, **k):
                res = orig(*a, **k); ra.write_bytes(b"CHEN"); return res
            with mock.patch.object(mod.os, "fsync", side_effect=fsync_chen): _chay_dung(mod, vao, ra, kw, "tồn tại", "DON_TAM", _sha256(b"CHEN"))
        elif che_do == "cong_bo":
            ham = "rename" if os.name == "nt" else "link"; orig = getattr(mod.os, ham); orig_rep = mod.os.replace
            def boc_cong_bo(fn):
                def _fn(*a, **k):
                    ra.write_bytes(b"GIU"); return fn(*a, **k)
                return _fn
            with (mock.patch.object(mod.os, ham, side_effect=boc_cong_bo(orig)),
                  mock.patch.object(mod.os, "replace", side_effect=boc_cong_bo(orig_rep))):
                _chay_dung(mod, vao, ra, kw, "tồn tại", "CONG_BO_KHONG_DE", _sha256(b"GIU"))
def _la_tep_tam(target) -> bool:
    ten = os.path.basename(os.fspath(target))
    return ten.startswith(b".va_asar_") if isinstance(ten, bytes) else ten.startswith(".va_asar_")
def ca_loi_cong_bo(mod) -> None:
    with tempfile.TemporaryDirectory() as td:
        p = Path(td); vao, kw = _tao_mau(p); ra = p / "ra.asar"; vao_sha = _sha256(vao.read_bytes()); tiem = [0]
        if os.name == "nt":
            orig_rename = mod.os.rename
            def rename_loi(src, dst, *a, **k):
                if tiem[0] == 0 and not a and not k and _la_tep_tam(src): tiem[0] += 1; raise PermissionError("chan")
                return orig_rename(src, dst, *a, **k)
            ctx = mock.patch.object(mod.os, "rename", side_effect=rename_loi)
        else:
            orig_unlink = mod.os.unlink
            def unlink_loi(target, *a, **k):
                if tiem[0] == 0 and not a and not k and _la_tep_tam(target): tiem[0] += 1; raise PermissionError("chan")
                return orig_unlink(target, *a, **k)
            ctx = mock.patch.object(mod.os, "unlink", side_effect=unlink_loi)
        da_nem = False
        with ctx:
            try: mod.va_asar(vao, ra, **kw)
            except PermissionError: da_nem = True
        _chot(da_nem, "CONG_BO_LOI", "Mong đợi PermissionError")
        _chot(tiem[0] == 1, "CONG_BO_LOI", f"Số lần tiêm lỗi sai: {tiem[0]}")
        _chot(_sha256(vao.read_bytes()) == vao_sha, "BAO_TOAN_VAO", "Đầu vào đổi")
        _chot(not os.path.lexists(ra), "CONG_BO_LOI_CON_RA", "Còn đích mới")
        _chot(not list(ra.parent.glob(".va_asar_*")), "DON_TAM", "Còn tệp tạm")
def ca_giu_lf_mac_ke_config(mod) -> None:
    def kiem_lf(sau_git, _rcs):
        for rel in ("electron/api/rest-api.cjs", "electron/main-v2.cjs", "electron/api/service-policy.cjs"):
            _chot(sau_git is not None and rel in sau_git and b"\r\n" not in sau_git[rel], "GIU_LF", f"Có CRLF: {rel}")
    with tempfile.TemporaryDirectory() as td:
        p = Path(td); vao, kw = _tao_mau(p); cfg = p / "bad.cfg"; cfg.write_text("[core]\n\tautocrlf = true\n", encoding="utf-8", newline="\n")
        with mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": str(cfg), "GIT_CONFIG_PARAMETERS": "'core.autocrlf=true'"}):
            ra = p / "ra.asar"; _chay_boc_git(mod, vao, ra, kw, "GIU_LF", kiem_lf)
            _chot(b"\r\n" not in doc_asar_doc_lap(ra)[0]["electron/api/service-policy.cjs"][1], "GIU_LF", "Có CRLF")
def ca_co_lap_git(mod) -> None:
    def kiem_cfg(sau_git, rcs):
        _chot(rcs[-1] == 0, "CO_LAP_GIT", f"git lỗi config: rc={rcs[-1]}")
        _chot(sau_git is not None and "electron/api/service-policy.cjs" in sau_git, "CO_LAP_GIT", "Thiếu tệp vá")
    def kiem_ceil(sau_git, _rcs):
        ok = sau_git is not None and sau_git.get("electron/api/rest-api.cjs") == b"const a = 2;\n"
        _chot(ok and "electron/api/service-policy.cjs" in sau_git, "CO_LAP_CEILING", "Chưa vá trong work")
    with tempfile.TemporaryDirectory() as td:
        p = Path(td); vao, kw = _tao_mau(p); bad = p / "bad.cfg"; bad.write_text("[broken\n", encoding="utf-8"); (p / ".gitconfig").write_text("[broken\n", encoding="utf-8")
        envs = (("HOME", str(p)), ("USERPROFILE", str(p)), ("GIT_CONFIG_GLOBAL", str(bad)), ("GIT_CONFIG_SYSTEM", str(bad)), ("GIT_CONFIG_PARAMETERS", "'bad'"), ("GIT_CONFIG_COUNT", "x"))
        for i, (k, v) in enumerate(envs):
            with mock.patch.dict(os.environ, {k: v}): _chay_boc_git(mod, vao, p / f"g{i}.asar", kw, "CO_LAP_GIT", kiem_cfg)
        repo = p / "repo"; repo.mkdir(); subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True); sub = repo / "sub"; sub.mkdir()
        ptd = mock.patch.object(mod.tempfile, "TemporaryDirectory", return_value=contextlib.nullcontext(str(sub)))
        with ptd: _chay_boc_git(mod, vao, p / "ceil.asar", kw, "CO_LAP_CEILING", kiem_ceil)
def ca_cli(_mod) -> None:
    with tempfile.TemporaryDirectory() as td:
        p = Path(td); vao, _ = _tao_mau(p); py = [sys.executable, "-B", str(HERE / "va_asar.py")]
        _chot(subprocess.run(py + ["--vao", str(vao), "--ra", str(p / "r.asar"), "--nen-sha256", "0" * 64], capture_output=True).returncode != 0, "CLI", "Cờ lạ")
        _chot(not (p / "r.asar").exists() and subprocess.run(py + ["--vao", str(vao), "--ra", str(vao)], capture_output=True).returncode != 0, "CLI", "CLI sai")
CA = [("ca_b3_va_lap_lai", ca_b3_va_lap_lai), ("ca_vao_sai_bam", lambda m: _ca_loi(m, "nen")), ("ca_va_sai_bam", lambda m: _ca_loi(m, "va")),
      ("ca_ban_va_crlf_bi_tu_choi", lambda m: _ca_loi(m, "crlf")), ("ca_ra_ton_tai", lambda m: _ca_loi(m, "ton_tai")),
      ("ca_trung_vao", lambda m: _ca_loi(m, "trung")), ("ca_git_apply_loi", lambda m: _ca_loi(m, "apply")),
      ("ca_blob_sai", lambda m: _ca_loi(m, "blob")), ("ca_giu_lf_mac_ke_config", ca_giu_lf_mac_ke_config), ("ca_co_lap_git", ca_co_lap_git),
      ("ca_don_rac_tam", lambda m: _ca_loi(m, "tam")), ("ca_chen_luc_cong_bo", lambda m: _ca_loi(m, "cong_bo")),
      ("ca_loi_cong_bo", ca_loi_cong_bo), ("ca_cli", ca_cli)]
DOT_BIEN = [("bo-kiem-nen", "if _sha256(raw) != nen_sha256: raise", "if False: raise", "ca_vao_sai_bam", "NEN_SHA"),
    ("bo-kiem-va", "if _sha256(patch_raw) != ban_va_sha256: raise", "if False: raise", "ca_va_sai_bam", "VA_SHA"),
    ("chuan-hoa-crlf", "patch_raw = ban_va.read_bytes()", "patch_raw = ban_va.read_bytes().replace(b'\\r\\n', b'\\n')", "ca_ban_va_crlf_bi_tu_choi", "VA_CRLF"),
    ("bo-kiem-ra-ton-tai", "if os.path.lexists(ra): raise", "if False: raise", "ca_ra_ton_tai", "RA_TON_TAI"),
    ("dung-os-replace", "_cong_bo(tmp, ra)", "os.replace(tmp, ra)", "ca_chen_luc_cong_bo", "CONG_BO_KHONG_DE"),
    ("bo-kiem-trung-vao", "if trung: raise", "if False: raise", "ca_trung_vao", "TRUNG_VAO"),
    ("bo-kiem-git-apply", "if proc.returncode != 0: raise", "if False: raise", "ca_git_apply_loi", "GIT_APPLY"),
    ("bo-kiem-blob", "if hashlib.sha1(", "if False and hashlib.sha1(", "ca_blob_sai", "BLOB_SAI"),
    ("bo-autocrlf-false", '"core.autocrlf=false"', '"core.autocrlf=true"', "ca_giu_lf_mac_ke_config", "GIU_LF"),
    ("bo-co-lap-git-config", '"GIT_CONFIG_GLOBAL": str(cfg), "GIT_CONFIG_SYSTEM": str(cfg),', '"GIT_CONFIG_COUNT": "0",', "ca_co_lap_git", "CO_LAP_GIT"),
    ("bo-git-ceiling", '"GIT_CEILING_DIRECTORIES": str(td_p)', '"GIT_CEILING_DIRECTORIES": ""', "ca_co_lap_git", "CO_LAP_CEILING"),
    ("bo-dem-header", "pad = (-len(jb)) % 4", "pad = 0", "ca_b3_va_lap_lai", "B3_HEADER"),
    ("dem-du-4-byte", "pad = (-len(jb)) % 4", "pad = (-len(jb)) % 4 + 4", "ca_b3_va_lap_lai", "B3_DEM_TOI_THIEU"),
    ("bo-chia-khoi-4mb", "[_sha256(b[i:i + KHOI]) for i in range(0, len(b), KHOI)] or [h]", "[h]", "ca_b3_va_lap_lai", "B3_INTEGRITY"),
    ("offset-so-nguyen", 'muc["offset"] = str(cursor)', 'muc["offset"] = cursor', "ca_b3_va_lap_lai", "B3_OFFSET_STR"),
    ("dao-thu-tu-khoa", 'separators=(",", ":")', 'separators=(",", ":"), sort_keys=True', "ca_b3_va_lap_lai", "B3_THU_TU_THU_MUC"),
    ("dao-khoa-thu-muc-goc", "jb = json.dumps(", 'new_hdr["files"] = dict(reversed(list(new_hdr["files"].items()))); jb = json.dumps(', "ca_b3_va_lap_lai", "B3_THU_TU_THU_MUC"),
    ("doi-metadata-thu-muc", "jb = json.dumps(", 'new_hdr["tam"] = 1; jb = json.dumps(', "ca_b3_va_lap_lai", "B3_META_THU_MUC"),
    ("dao-khoa-muc-da-va", 'muc["offset"] = str(cursor)', 'if doi and not tao: muc["size"] = muc.pop("size")\n        muc["offset"] = str(cursor)', "ca_b3_va_lap_lai", "B3_THU_TU_MUC_VA"),
    ("dao-khoa-integrity-giu-nguyen", "cursor += len(data)", 'cursor += len(data)\n        if not doi and "integrity" in muc: muc["integrity"] = dict(reversed([*muc["integrity"].items()]))', "ca_b3_va_lap_lai", "B3_KHONG_DOI"),
    ("doi-noi-dung-tep-moi", "if doi:", "if tao: data = b'X' * len(data)\n        if doi:", "ca_b3_va_lap_lai", "B3_BLOB_DOI"),
    ("moi-len-dau-payload", "for rel, data, doi, tao in thu_tu:", "for rel, data, doi, tao in sorted(thu_tu, key=lambda x: not x[3]):", "ca_b3_va_lap_lai", "B3_THU_TU_PAYLOAD"),
    ("khong-tat-dinh", "pad = (-len(jb)) % 4", "pad = (-len(jb)) % 4 + 4 * len(list(ra.parent.parent.iterdir()))", "ca_b3_va_lap_lai", "TAT_DINH"),
    ("ghi-vao-tep-vao", 'raise LoiVaAsar("Băm tệp vào khác băm nền")', 'vao.write_bytes(b"X"); raise LoiVaAsar("Băm tệp vào khác băm nền")', "ca_vao_sai_bam", "BAO_TOAN_VAO"),
    ("de-lai-tam", "if tmp and os.path.lexists(tmp): os.unlink(tmp)", "pass", "ca_don_rac_tam", "DON_TAM")]
def main() -> int:
    ca_map = dict(CA)
    for ten, fn in CA: fn(va_goc); print(f"QUA {ten}")
    src = (HERE / "va_asar.py").read_text(encoding="utf-8")
    for ten, cu, moi, ten_ca, ma_mong in DOT_BIEN:
        assert src.count(cu) == 1, f"Neo sai {ten}"; mut_src = src.replace(cu, moi, 1)
        m = types.ModuleType("va_asar_mut"); m.__file__ = str(HERE / "va_asar.py"); exec(compile(mut_src, m.__file__, "exec"), m.__dict__)
        try: ca_map[ten_ca](m)
        except LoiKhangDinh as exc:
            if exc.ma != ma_mong: raise AssertionError(f"Đột biến {ten} sai mã: {exc.ma} != {ma_mong}")
            print(f"GIET {ten} ({ten_ca}:{ma_mong})")
        except Exception as exc: raise AssertionError(f"Đột biến {ten} sai ngoại lệ: {type(exc).__name__}: {exc}")
        else: raise AssertionError(f"Đột biến sống sót: {ten}")
    tong = len(CA) + len(DOT_BIEN); print(f"{tong}/{tong}"); return 0
if __name__ == "__main__": raise SystemExit(main())

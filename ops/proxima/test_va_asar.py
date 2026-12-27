#!/usr/bin/env python3
"""Kiểm thử và tự đột biến cho va_asar.py (N1, N2)."""
from __future__ import annotations

import hashlib, json, os, re, struct, subprocess, sys, tempfile, types
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import va_asar as va_goc  # noqa: E402

KHOI = 4194304


def _sha256(b: bytes) -> str: return hashlib.sha256(b).hexdigest()
def _blob(b: bytes) -> str: return hashlib.sha1(f"blob {len(b)}\0".encode("ascii") + b).hexdigest()
def _integrity(b: bytes) -> dict:
    h = _sha256(b); return {"algorithm": "SHA256", "hash": h, "blockSize": KHOI, "blocks": [_sha256(b[i:i + KHOI]) for i in range(0, len(b), KHOI)] or [h]}

def doc_asar_doc_lap(path: Path):
    """Bộ đọc ASAR độc lập kiểm tra đầy đủ cấu trúc B3 và integrity."""
    raw = path.read_bytes(); u0, hdr_sz, pay_sz, json_len = struct.unpack_from("<4I", raw, 0); ds = 8 + hdr_sz
    assert len(raw) >= 16 and u0 == 4 and pay_sz == hdr_sz - 4 and pay_sz % 4 == 0 and 16 + json_len <= ds <= len(raw) and raw[16 + json_len:ds] == b"\x00" * (ds - 16 - json_len)
    raw_j = raw[16:16 + json_len]; hdr = json.loads(raw_j.decode("utf-8")); assert raw_j == json.dumps(hdr, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    entries, dir_keys, packed = {}, {}, []
    def walk(node: dict, prefix: str = "") -> None:
        files = node["files"]; dir_keys[prefix] = list(files.keys())
        for name, item in files.items():
            rel = f"{prefix}/{name}" if prefix else name
            if "files" in item: assert "offset" not in item; walk(item, rel)
            elif item.get("unpacked") or "link" in item: assert "offset" not in item; entries[rel] = (item, None)
            else:
                assert re.fullmatch(r"\d+", str(item["offset"])); off, sz = int(item["offset"]), int(item["size"]); data = raw[ds + off:ds + off + sz]
                assert len(data) == sz and item["integrity"] == _integrity(data) and (sz >= KHOI or len(item["integrity"]["blocks"]) == 1)
                entries[rel] = (item, data); packed.append((off, rel, sz))
    walk(hdr); packed.sort(); cur = 0
    for off, _, sz in packed: assert off == cur; cur += sz
    assert ds + cur == len(raw); return entries, dir_keys, packed, ds - 16 - json_len

def kiem_tra_b3(vao: Path, ra: Path, changed: set[str], added: set[str], parent_tail: tuple[str, str] | None = None) -> int:
    e0, k0, p0, _ = doc_asar_doc_lap(vao); e1, k1, p1, pad1 = doc_asar_doc_lap(ra); assert set(e1) - set(e0) == added and not (set(e0) - set(e1))
    for rel, (m0, d0) in e0.items():
        m1, d1 = e1[rel]
        if rel in changed: assert d1 != d0
        else: assert d1 == d0 and {k: v for k, v in m0.items() if k != "offset"} == {k: v for k, v in m1.items() if k != "offset"} and list(m0) == list(m1)
    assert [rel for _, rel, _ in p1] == [rel for _, rel, _ in p0] + sorted(added)
    if parent_tail: assert k1[parent_tail[0]] == k0[parent_tail[0]] + [parent_tail[1]]
    return pad1

def _tao_mau(p: Path):
    big = b"//" + (b"0123456789ABCDEF" * (KHOI // 16)) + b"DU_KHOI_HAI_17_B!\n"; main_duoi = b"//1\n//2\n//3\n" + big; main0, main1 = b"const x = 'goc';\n" + main_duoi, b"const x = 'moi';\n" + main_duoi
    items = [("assets/lớn.bin", big, {}), ("bin/chạy.sh", b"#!/bin/sh\necho ok\n", {"executable": True}), ("electron/api/a-trước.cjs", b"// truoc\n", {}),
             ("electron/api/rest-api.cjs", b"const a = 1;\n", {}), ("electron/api/z-sau1.cjs", b"// sau\n", {}), ("electron/main-v2.cjs", main0, {}), ("tệp-không-ASCII-Việt.txt", "nội dung tiếng Việt\n".encode("utf-8"), {})]
    hdr, chunks, cur = {"files": {}}, [], 0
    for rel, data, extra in items:
        node = hdr
        for part in rel.split("/")[:-1]: node = node["files"].setdefault(part, {"files": {}})
        node["files"][rel.rsplit("/", 1)[-1]] = {"size": len(data), "integrity": _integrity(data), "offset": str(cur), **extra}; chunks.append(data); cur += len(data)
    hdr["files"].setdefault("native", {"files": {}})["files"]["thật.node"] = {"size": 4, "integrity": _integrity(b"NODE"), "unpacked": True}; hdr["files"]["liên-kết.lnk"] = {"link": "bin/chạy.sh"}
    jb = json.dumps(hdr, ensure_ascii=False, separators=(",", ":")).encode("utf-8"); assert len(jb) % 4 != 0; pad = (-len(jb)) % 4; vao = p / "vao.asar"
    vao.write_bytes(struct.pack("<4I", 4, 8 + len(jb) + pad, 4 + len(jb) + pad, len(jb)) + jb + (b"\x00" * pad) + b"".join(chunks))
    patch = p / "va.patch"; patch.write_bytes(("diff --git a/electron/api/rest-api.cjs b/electron/api/rest-api.cjs\n--- a/electron/api/rest-api.cjs\n+++ b/electron/api/rest-api.cjs\n@@ -1 +1 @@\n-const a = 1;\n+const a = 2;\n"
        "diff --git a/electron/api/service-policy.cjs b/electron/api/service-policy.cjs\nnew file mode 100644\n--- /dev/null\n+++ b/electron/api/service-policy.cjs\n@@ -0,0 +1 @@\n+module.exports = { ok: true };\n"
        "diff --git a/electron/main-v2.cjs b/electron/main-v2.cjs\n--- a/electron/main-v2.cjs\n+++ b/electron/main-v2.cjs\n@@ -1,4 +1,4 @@\n-const x = 'goc';\n+const x = 'moi';\n //1\n //2\n //3\n").encode("utf-8"))
    return vao, {"ban_va": patch, "nen_sha256": _sha256(vao.read_bytes()), "ban_va_sha256": _sha256(patch.read_bytes()),
                 "blob_sau_va": {"electron/api/rest-api.cjs": _blob(b"const a = 2;\n"), "electron/main-v2.cjs": _blob(main1), "electron/api/service-policy.cjs": _blob(b"module.exports = { ok: true };\n")}}

def _chay_dung(mod, vao: Path, ra: Path, kw: dict, msg: str, pre_ra: str | None = None) -> None:
    vao_sha = _sha256(vao.read_bytes())
    try: mod.va_asar(vao, ra, **kw)
    except mod.LoiVaAsar as exc:
        assert msg in str(exc).lower() and _sha256(vao.read_bytes()) == vao_sha and not list(ra.parent.glob(".va_asar_*"))
        assert (_sha256(ra.read_bytes()) == pre_ra) if pre_ra is not None else (not os.path.lexists(ra)); return
    raise AssertionError("Mong đợi LoiVaAsar")

def ca_b3_va_lap_lai(mod) -> None:
    with tempfile.TemporaryDirectory() as td:
        p = Path(td); vao, kw = _tao_mau(p); ra1, ra2 = p / "ra1" / "app.asar", p / "ra2" / "app.asar"
        assert mod.va_asar(vao, ra1, **kw) == mod.va_asar(vao, ra2, **kw) == _sha256(ra1.read_bytes()) == _sha256(ra2.read_bytes())
        assert kiem_tra_b3(vao, ra1, {"electron/api/rest-api.cjs", "electron/main-v2.cjs"}, {"electron/api/service-policy.cjs"}, ("electron/api", "service-policy.cjs")) > 0 and not list(ra1.parent.glob(".va_asar_*"))

def _ca_loi(mod, che_do: str) -> None:
    with tempfile.TemporaryDirectory() as td:
        p = Path(td); vao, kw = _tao_mau(p); ra = p / "ra.asar"
        if che_do == "nen": _chay_dung(mod, vao, ra, {**kw, "nen_sha256": "0" * 64}, "băm nền")
        elif che_do == "va": _chay_dung(mod, vao, ra, {**kw, "ban_va_sha256": "0" * 64}, "bản vá khác b1")
        elif che_do == "ton_tai": ra.write_bytes(b"GIU"); _chay_dung(mod, vao, ra, kw, "tồn tại", _sha256(b"GIU"))
        elif che_do == "trung": _chay_dung(mod, vao, vao, kw, "trùng", kw["nen_sha256"])
        elif che_do == "apply": bad = p / "bad.patch"; bad.write_bytes(b"diff --git a/electron/main-v2.cjs b/electron/main-v2.cjs\n--- a/electron/main-v2.cjs\n+++ b/electron/main-v2.cjs\n@@ -1 +1 @@\n-SAI\n+x\n"); _chay_dung(mod, vao, ra, {**kw, "ban_va": bad, "ban_va_sha256": _sha256(bad.read_bytes())}, "git apply")
        elif che_do == "blob": _chay_dung(mod, vao, ra, {**kw, "blob_sau_va": {**kw["blob_sau_va"], "electron/main-v2.cjs": "f" * 40}}, "blob sau vá sai")
        elif che_do == "tam":
            orig = os.fsync
            with mock.patch.object(mod.os, "fsync", side_effect=lambda fd: (orig(fd), ra.write_bytes(b"CHEN"))): _chay_dung(mod, vao, ra, kw, "tồn tại", _sha256(b"CHEN"))

def ca_giu_lf_mac_ke_config(mod) -> None:
    with tempfile.TemporaryDirectory() as td:
        p = Path(td); vao, kw = _tao_mau(p); cfg = p / "bad.cfg"; cfg.write_text("[core]\n\tautocrlf = true\n", encoding="utf-8", newline="\n")
        with mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": str(cfg), "GIT_CONFIG_PARAMETERS": "'core.autocrlf=true'"}):
            ra = p / "ra.asar"; mod.va_asar(vao, ra, **kw); assert b"\r\n" not in doc_asar_doc_lap(ra)[0]["electron/api/service-policy.cjs"][1]

def ca_cli(_mod) -> None:
    with tempfile.TemporaryDirectory() as td:
        p = Path(td); vao, _ = _tao_mau(p)
        assert subprocess.run([sys.executable, "-B", str(HERE / "va_asar.py"), "--vao", str(vao), "--ra", str(p / "r.asar"), "--nen-sha256", "0" * 64], capture_output=True).returncode != 0
        assert not (p / "r.asar").exists() and subprocess.run([sys.executable, "-B", str(HERE / "va_asar.py"), "--vao", str(vao), "--ra", str(vao)], capture_output=True).returncode != 0

CA = [("ca_b3_va_lap_lai", ca_b3_va_lap_lai), ("ca_vao_sai_bam", lambda m: _ca_loi(m, "nen")), ("ca_va_sai_bam", lambda m: _ca_loi(m, "va")),
      ("ca_ra_ton_tai", lambda m: _ca_loi(m, "ton_tai")), ("ca_trung_vao", lambda m: _ca_loi(m, "trung")), ("ca_git_apply_loi", lambda m: _ca_loi(m, "apply")),
      ("ca_blob_sai", lambda m: _ca_loi(m, "blob")), ("ca_giu_lf_mac_ke_config", ca_giu_lf_mac_ke_config), ("ca_don_rac_tam", lambda m: _ca_loi(m, "tam")), ("ca_cli", ca_cli)]
DOT_BIEN = [("bo-kiem-nen", "if _sha256(raw) != nen_sha256: raise", "if False: raise", "ca_vao_sai_bam"),
    ("bo-kiem-va", "if _sha256(patch_lf) != ban_va_sha256: raise", "if False: raise", "ca_va_sai_bam"),
    ("bo-kiem-ra-ton-tai", "if os.path.lexists(ra): raise", "if False: raise", "ca_ra_ton_tai"),
    ("bo-kiem-trung-vao", "if os.path.normcase(os.path.abspath(ra)) == os.path.normcase(os.path.abspath(vao)) or ra.resolve(strict=False) == vao.resolve(strict=False): raise", "if False: raise", "ca_trung_vao"),
    ("bo-kiem-git-apply", "if proc.returncode != 0: raise", "if False: raise", "ca_git_apply_loi"),
    ("bo-kiem-blob", 'if hashlib.sha1(f"blob {len(kq[rel])}\\0".encode("ascii") + kq[rel]).hexdigest() != mong: raise', "if False: raise", "ca_blob_sai"),
    ("bo-autocrlf-false", '"core.autocrlf=false"', '"core.autocrlf=true"', "ca_giu_lf_mac_ke_config"), ("bo-dem-header", "pad = (-len(jb)) % 4", "pad = 0", "ca_b3_va_lap_lai"),
    ("bo-chia-khoi-4mb", "[_sha256(b[i:i + KHOI]) for i in range(0, len(b), KHOI)] or [h]", "[h]", "ca_b3_va_lap_lai"),
    ("dao-thu-tu-khoa", 'separators=(",", ":")', 'separators=(",", ":"), sort_keys=True', "ca_b3_va_lap_lai"),
    ("moi-len-dau-payload", "for rel in sorted(set(moi) - da_co):", "for rel in []:", "ca_b3_va_lap_lai"), ("de-lai-tam", "if tmp and os.path.lexists(tmp): os.unlink(tmp)", "pass", "ca_don_rac_tam")]
def main() -> int:
    ca_map = dict(CA)
    for ten, fn in CA: fn(va_goc); print(f"QUA {ten}")
    src = (HERE / "va_asar.py").read_text(encoding="utf-8")
    for ten, cu, moi, ten_ca in DOT_BIEN:
        assert cu in src, f"Thiếu neo {ten}"; mut_src = src.replace(cu, moi, 1) if ten != "bo-kiem-ra-ton-tai" else src.replace(cu, moi)
        m = types.ModuleType("va_asar_mut"); m.__file__ = str(HERE / "va_asar.py"); exec(compile(mut_src, m.__file__, "exec"), m.__dict__)
        try: ca_map[ten_ca](m)
        except (AssertionError, m.LoiVaAsar): print(f"GIET {ten} ({ten_ca})")
        else: raise AssertionError(f"Đột biến sống sót: {ten}")
    tong = len(CA) + len(DOT_BIEN); print(f"{tong}/{tong}"); return 0
if __name__ == "__main__": raise SystemExit(main())

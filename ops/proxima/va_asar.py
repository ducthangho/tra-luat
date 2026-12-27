#!/usr/bin/env python3
"""Vá app.asar Proxima 5.5.0 tất định, kiểm băm đầu vào và blob sau vá."""
from __future__ import annotations

import argparse, copy, hashlib, json, os, re, struct, subprocess, sys, tempfile
from pathlib import Path

NEN_SHA256 = "3573cc61e1676382c8ae7dee2913a58518b63b20157e903aa6188a4680827431"
BAN_VA_SHA256 = "1788779a38934cab49357f427d21bc66dc6e4e541c255ff55e94b9ad338f665b"
BLOB_SAU_VA = {"electron/api/rest-api.cjs": "17dd74c6c4a40c721f59a2e3a3c48e9a4f466f82",
               "electron/main-v2.cjs": "e3b44399ef528e83dab3a25a096ed6834a8fb3b7",
               "electron/api/service-policy.cjs": "ff2041827ba40c1847c9a5b4c4c0827fa81da649"}
KHOI = 4194304
BAN_VA_MAC_DINH = Path(__file__).resolve().with_name("service-auth-5.5.0.patch")

class LoiVaAsar(RuntimeError):
    """Lỗi đầu vào, áp vá hoặc kiểm chứng ASAR."""

def _sha256(b: bytes) -> str: return hashlib.sha256(b).hexdigest()
def _integrity(b: bytes) -> dict:
    h = _sha256(b)
    return {"algorithm": "SHA256", "hash": h, "blockSize": KHOI, "blocks": [_sha256(b[i:i + KHOI]) for i in range(0, len(b), KHOI)] or [h]}
def _duyet_la(node: dict, prefix: str = ""):
    files = node.get("files")
    if not isinstance(files, dict): raise LoiVaAsar("Header ASAR không hợp lệ")
    for ten, muc in files.items():
        duong = f"{prefix}/{ten}" if prefix else ten
        yield from (_duyet_la(muc, duong) if "files" in muc else ((duong, muc),))
def _doc_asar(raw: bytes):
    if len(raw) < 16: raise LoiVaAsar("Tệp ASAR quá ngắn")
    u0, hdr_sz, pay_sz, json_len = struct.unpack_from("<4I", raw, 0); ds = 8 + hdr_sz
    if u0 != 4 or pay_sz != hdr_sz - 4 or pay_sz % 4 != 0 or 16 + json_len > ds or ds > len(raw): raise LoiVaAsar("Header ASAR không hợp lệ")
    hdr = json.loads(raw[16:16 + json_len].decode("utf-8")); packed, by_path = [], {}
    for duong, muc in _duyet_la(hdr):
        by_path[duong] = muc
        if muc.get("unpacked") or "link" in muc: continue
        off, size = int(muc["offset"]), int(muc["size"])
        if off < 0 or size < 0 or ds + off + size > len(raw): raise LoiVaAsar(f"Offset ngoài phạm vi: {duong}")
        packed.append((off, duong, muc))
    return hdr, ds, sorted(packed, key=lambda x: (x[0], int(x[2]["size"]) != 0, x[1])), by_path
def _ap_va(raw: bytes, ds: int, by_path: dict[str, dict], patch_bytes: bytes, blob_ky_vong: dict[str, str]) -> dict[str, bytes]:
    muc_patch = set(blob_ky_vong)
    for m in re.finditer(rb"^diff --git a/([^\n]+) b/([^\n]+)$", patch_bytes, re.M): muc_patch.update((m.group(1).decode("utf-8"), m.group(2).decode("utf-8")))
    with tempfile.TemporaryDirectory(prefix="va_asar_") as td:
        td_p, work, extracted = Path(td), Path(td) / "work", {}; work.mkdir()
        for rel in sorted(muc_patch):
            muc = by_path.get(rel)
            if muc is None: continue
            if muc.get("unpacked") or "link" in muc: raise LoiVaAsar(f"Không thể vá mục không đóng gói: {rel}")
            data = raw[ds + int(muc["offset"]):ds + int(muc["offset"]) + int(muc["size"])]
            (work / rel).parent.mkdir(parents=True, exist_ok=True); (work / rel).write_bytes(data); extracted[rel] = data
        patch_file, cfg = td_p / "va.patch", td_p / "empty.cfg"; patch_file.write_bytes(patch_bytes); cfg.write_bytes(b"")
        bo = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY")
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_CONFIG_") and k not in bo}
        env.update({"GIT_CONFIG_GLOBAL": str(cfg), "GIT_CONFIG_SYSTEM": str(cfg), "GIT_CEILING_DIRECTORIES": str(td_p)})
        proc = subprocess.run(["git", "-c", "core.autocrlf=false", "apply", str(patch_file)], cwd=work, env=env, capture_output=True)
        if proc.returncode != 0: raise LoiVaAsar(f"git apply lỗi ({proc.returncode}): {proc.stderr.decode('utf-8', 'replace').strip()}")
        kq = {p.relative_to(work).as_posix(): p.read_bytes() for p in work.rglob("*") if p.is_file()}
        if set(extracted) - set(kq) or {r for r, d in kq.items() if r not in extracted or d != extracted[r]} != set(blob_ky_vong): raise LoiVaAsar("Tập tệp đổi lệch kỳ vọng")
        for rel, mong in blob_ky_vong.items():
            if hashlib.sha1(f"blob {len(kq[rel])}\0".encode("ascii") + kq[rel]).hexdigest() != mong: raise LoiVaAsar(f"Blob sau vá sai: {rel}")
        return {rel: kq[rel] for rel in blob_ky_vong}
def _lay_dir(hdr: dict, rel: str, tao: bool = False) -> dict:
    cur = hdr
    for part in rel.split("/")[:-1]: cur = (cur.setdefault("files", {}) if tao else cur["files"]).setdefault(part, {"files": {}}) if tao else cur["files"][part]
    return cur["files"]
def _cong_bo(tmp: str | Path, ra: Path) -> None:
    try:
        if os.name == "nt":
            os.rename(tmp, ra)
        else:
            os.link(tmp, ra)
            try:
                os.unlink(tmp)
            except BaseException:
                if os.path.lexists(ra):
                    os.unlink(ra)
                raise
    except FileExistsError as exc:
        raise LoiVaAsar(f"Tệp ra đã tồn tại: {ra}") from exc
def va_asar(vao: Path, ra: Path, *, ban_va: Path = BAN_VA_MAC_DINH, nen_sha256: str = NEN_SHA256,
            ban_va_sha256: str = BAN_VA_SHA256, blob_sau_va: dict[str, str] = BLOB_SAU_VA) -> str:
    """Vá `vao` bằng `ban_va` và ghi tất định ra `ra`, trả về SHA-256 của tệp ra."""
    vao, ra, ban_va = Path(vao), Path(ra), Path(ban_va)
    trung = (os.path.normcase(os.path.abspath(ra)) == os.path.normcase(os.path.abspath(vao))
             or ra.resolve(strict=False) == vao.resolve(strict=False))
    if trung: raise LoiVaAsar("Tệp ra trùng tệp vào")
    if os.path.lexists(ra): raise LoiVaAsar(f"Tệp ra đã tồn tại: {ra}")
    if not vao.is_file(): raise LoiVaAsar(f"Không thấy tệp vào: {vao}")
    raw = vao.read_bytes()
    patch_raw = ban_va.read_bytes()
    if _sha256(raw) != nen_sha256: raise LoiVaAsar("Băm tệp vào khác băm nền")
    if _sha256(patch_raw) != ban_va_sha256: raise LoiVaAsar("Băm bản vá khác B1")
    hdr, ds, packed, by_path = _doc_asar(raw); moi = _ap_va(raw, ds, by_path, patch_raw, blob_sau_va); new_hdr, chunks, cursor = copy.deepcopy(hdr), [], 0
    thu_tu = [(rel, moi[rel] if rel in moi else raw[ds + off:ds + off + int(orig["size"])], rel in moi, False) for off, rel, orig in packed]
    thu_tu += [(rel, moi[rel], True, True) for rel in sorted(set(moi) - set(by_path))]
    for rel, data, doi, tao in thu_tu:
        muc = _lay_dir(new_hdr, rel, tao=tao).setdefault(rel.rsplit("/", 1)[-1], {})
        if doi: muc["size"], muc["integrity"] = len(data), _integrity(data)
        muc["offset"] = str(cursor); chunks.append(data); cursor += len(data)
    jb = json.dumps(new_hdr, ensure_ascii=False, separators=(",", ":")).encode("utf-8"); pad = (-len(jb)) % 4; psz = 4 + len(jb) + pad
    head = struct.pack("<4I", 4, psz + 4, psz, len(jb)) + jb + (b"\x00" * pad); ra.parent.mkdir(parents=True, exist_ok=True); tmp, h = None, hashlib.sha256()
    try:
        with tempfile.NamedTemporaryFile(dir=ra.parent, prefix=".va_asar_", suffix=".tmp", delete=False) as tf:
            tmp = tf.name
            for part in (head, *chunks): tf.write(part); h.update(part)
            tf.flush(); os.fsync(tf.fileno())
        _cong_bo(tmp, ra)
        return h.hexdigest()
    finally:
        if tmp and os.path.lexists(tmp): os.unlink(tmp)
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Vá app.asar Proxima 5.5.0")
    ap.add_argument("--vao", required=True, type=Path); ap.add_argument("--ra", required=True, type=Path); a = ap.parse_args(argv)
    try: print(va_asar(a.vao, a.ra)); return 0
    except (LoiVaAsar, OSError, json.JSONDecodeError, UnicodeDecodeError, struct.error, ValueError) as exc: print(f"LOI: {exc}", file=sys.stderr); return 1
if __name__ == "__main__": raise SystemExit(main())

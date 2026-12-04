"""Read only progress from this executor's logs (no process/environment inspection)."""
import collections
import datetime
import json
from pathlib import Path
import re
import shutil

S = Path(__file__).resolve().parents[2]
O = S / "out"
result = {"utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
          "free_mb": shutil.disk_usage(S).free // 2**20}
flaky = S / "chap-chon/ket-qua.txt"
result["chap_chon"] = flaky.read_text().splitlines()[-2:] if flaky.exists() else []
shards = O / "gate/manh/manh.tong"
if shards.exists():
    lines = shards.read_text().splitlines()
    result["buoc4"] = {"done": sum(" rc=" in x for x in lines), "required": 66,
                        "failed": [x for x in lines if " rc=" in x and " rc=0 " not in x],
                        "last": lines[-3:]}
    progress = {}
    for f in (O / "gate/manh").glob("repo-*/*.log"):
        lines = f.read_text(errors="replace").splitlines()
        markers = [x for x in lines if re.search(r"TỔNG|MẢNH|TONG|Đột biến|đột biến|ĐỎ|LỖI", x)]
        progress[str(f.relative_to(O))] = {"bytes": f.stat().st_size, "last": markers[-1:]}
    result["shard_logs"] = dict(list(progress.items())[-3:])
result["scans"] = {}
for d in [O / "quet/9e1e3cb", O / "quet/7991e83"]:
    p = d / "diem-dung.jsonl"
    if p.exists():
        lines = p.read_text().splitlines()
        rows = []
        for x in lines[1:]:
            try:
                rows.append(json.loads(x))
            except ValueError:
                pass
        result["scans"][d.name] = {"done": len(rows), "counts": dict(collections.Counter(x["phan_hang"] for x in rows))}
result["quet_moi"] = [str(p.relative_to(S)) for p in (S / "quet-moi").rglob("*") if p.is_file()]
print(json.dumps(result, ensure_ascii=False, indent=2))

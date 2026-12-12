"""§4 dot-a-rang r2: ba cặp base/head xen kẽ thứ tự, cùng máy, cùng lệnh. Công bố mọi mẫu.
Theo tiền lệ dot-b-rang (#1570); thêm: chạy tiếp được (bỏ qua mẫu đã có trong tệp ra) vì container hay khởi động lại.
Dùng: python3 do_ba_cap.py <thư mục chứa nen/ và sau3/> <tệp jsonl ra>"""
import hashlib, json, os, subprocess, sys, time
from pathlib import Path

goc = Path(sys.argv[1]).resolve()
ra = Path(sys.argv[2])
VE = {"nen": "nen", "sau": "sau3"}
THU_TU = [("nen", "sau"), ("sau", "nen"), ("nen", "sau")]
TEP = "ops/gate_output_doi_chieu_test.py"
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
env.pop("PYTHONPATH", None)
mau = []
if ra.exists():
    mau = [json.loads(d) for d in ra.read_text(encoding="utf-8").splitlines() if d.strip()]
da_co = {(m["cap"], m["ve"]) for m in mau}
for cap, thu_tu in enumerate(THU_TU, 1):
    for ve in thu_tu:
        if (cap, ve) in da_co:
            continue
        cl = goc / VE[ve]
        t0 = time.monotonic()
        r = subprocess.run([sys.executable, "-B", TEP], cwd=cl, env=env, capture_output=True, stdin=subprocess.DEVNULL)
        giay = round(time.monotonic() - t0, 3)
        dong = r.stdout.decode("utf-8", "replace").splitlines()
        m = {"cap": cap, "ve": ve, "head": subprocess.run(["git", "-C", str(cl), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
             "test_sha256": hashlib.sha256((cl / TEP).read_bytes()).hexdigest(), "rc": r.returncode, "giay": giay,
             "tai_1p": os.getloadavg()[0], "luc_xong": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "duoi": dong[-4:]}
        mau.append(m)
        with ra.open("a", encoding="utf-8") as f:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
        print(json.dumps(m, ensure_ascii=False), flush=True)
delta = []
for cap in (1, 2, 3):
    g = {m["ve"]: m["giay"] for m in mau if m["cap"] == cap}
    delta.append(round(g["sau"] - g["nen"], 3))
tv = sorted(delta)[1]
print("DELTA", delta, "TRUNG_VI", tv, "MAX", max(delta), "RC", [m["rc"] for m in mau],
      "DAT" if tv <= 60 and max(delta) <= 120 and all(m["rc"] == 0 for m in mau) else "KHONG_DAT", flush=True)

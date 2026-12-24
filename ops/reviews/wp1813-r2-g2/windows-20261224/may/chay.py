"""#1813 r2: chay A1, A2, A3, A6, A7 (a123) roi timing; moi buoc tu giu va nha khoa may."""
import subprocess as sp, sys, os
from pathlib import Path
P = Path(__file__).resolve().parent; os.chdir(P)
PY = r"C:\Program Files\Python312\python.exe"
env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
for ten, cmd in (("a123", [PY, "-B", "-u", "measure.py"]), ("timing", [PY, "-B", "-u", "timing.py"])):
    with open(ten + ".log", "xb") as o, open(ten + ".err", "xb") as e:
        rc = sp.call(cmd, env=dict(env, PHA="a123"), stdin=sp.DEVNULL, stdout=o, stderr=e)
    Path(ten + ".rc").write_text(str(rc))

import os, subprocess, sys, tempfile
from pathlib import Path

root = Path.cwd()
source = root / "cay-T"
with tempfile.TemporaryDirectory() as t:
    copy = Path(t) / "c"
    subprocess.run(["git", "clone", "-q", "--shared", str(source), str(copy)], check=True)
    target = copy / "ops/don_rac_test.py"
    original = target.read_text()
    anchor = '                sys.audit("don_rac_test.thieu_gia"'
    assert original.count(anchor) == 1
    snippets = {
        "shell": "                os.system('gh')\n",
        "executable": '''                import pathlib
                canary = os.path.join(os.path.dirname(BIN), "la", "gh")
                out = subprocess.check_output([sys.executable], executable=canary)
                assert out.strip() == b"la", out
                os.write(1, b"CANARY-REACHED")
'''.replace('                os.write(1, b"CANARY-REACHED")', '                pathlib.Path(BIN).parent.joinpath("cham-canary").touch()'),
    }
    for name, snippet in snippets.items():
        text = original.replace(anchor, snippet + "\n" + anchor)
        if name == "executable":
            text = text.replace("                    phong = [json.loads", '                    assert (k.t / "cham-canary").exists(), "canary did not run"\n                    phong = [json.loads')
        target.write_text(text)
        r = subprocess.run([sys.executable, "-B", str(target), "--mot-ca", "x20_lenh_gia_mat_thi_dung"],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        evidence = "canary executed in all subcases by assertion" if name == "executable" and r.returncode == 0 else ""
        print(name, "rc", r.returncode, r.stdout.strip(), evidence, flush=True)

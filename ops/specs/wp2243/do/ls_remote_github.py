"""wp2206 r3: ls-remote tới GitHub (kho riêng) trong môi trường dựng sẵn của M1; chỉ in TÊN biến GIT_* còn giữ, không in giá trị."""
import os, re, subprocess, time
GIU = re.compile(r"^(GIT_ASKPASS|GIT_SSL_CAINFO|GIT_TERMINAL_PROMPT|GIT_SSH|GIT_SSH_COMMAND|GIT_CONFIG_COUNT|GIT_CONFIG_(KEY|VALUE)_[0-9]+|GIT_CONFIG_GLOBAL|GIT_CONFIG_SYSTEM|GIT_CONFIG_NOSYSTEM|GIT_CONFIG_PARAMETERS)$")
e = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_") or GIU.match(k.upper())}
e.update(GIT_NO_REPLACE_OBJECTS="1", GIT_GRAFT_FILE=os.devnull)
for ten, them in (("thuong", {}), ("GIT_DIR=/khong", {"GIT_DIR": "/khong"}), ("GIT_NAMESPACE=x", {"GIT_NAMESPACE": "x"})):
    tk = subprocess.run(["git", "ls-remote", "--heads", "https://github.com/ducthangho/tra-luat.git", "refs/heads/master"], env={**os.environ, **them}, capture_output=True, text=True, timeout=60)
    sc = subprocess.run(["git", "ls-remote", "--heads", "https://github.com/ducthangho/tra-luat.git", "refs/heads/master"],
                        env={**{k: v for k, v in {**os.environ, **them}.items() if not k.upper().startswith("GIT_") or GIU.match(k.upper())}, "GIT_NO_REPLACE_OBJECTS": "1", "GIT_GRAFT_FILE": os.devnull},
                        capture_output=True, text=True, timeout=60)
    print(f"{ten}: thua_ke rc={tk.returncode} tip={tk.stdout[:12]!r} | sach rc={sc.returncode} tip={sc.stdout[:12]!r}")
print("giu=" + ",".join(sorted(k for k in e if k.startswith("GIT_"))))
print("xong_utc=" + time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))

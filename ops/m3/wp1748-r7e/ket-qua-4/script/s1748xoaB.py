import os, shutil, sys, time
D = "/root/wp1748-m3/run1-B"
if os.path.islink(D):
    print("BO QUA symlink"); sys.exit(2)
if not os.path.isdir(D):
    print("KHONG CO", D); sys.exit(0)
st = os.stat(D)
print("mtime", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(st.st_mtime)), "noi dung", sorted(os.listdir(D))[:20], flush=True)
shutil.rmtree(D)
print(("DA XOA " if not os.path.exists(D) else "CON SOT ") + D, sorted(os.listdir("/root/wp1748-m3")), flush=True)

import datetime,sys,subprocess,os,pathlib
def utc():
    return datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
p=pathlib.Path("scratch").resolve()
name,cmd=sys.argv[1:]
env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1",PYTHONUTF8="1",TMPDIR=str(p/"tmp"),GIT_OPTIONAL_LOCKS="0",RUFF_CACHE_DIR=str(p/"tmp"/"ruff"))
t=utc()
r=subprocess.run(["bash","-o","pipefail","-c",cmd],env=env,capture_output=True)
log=f"{name} | {t} → {utc()} | rc={r.returncode}\n$ {cmd}\n"+(r.stdout+r.stderr).decode("utf-8","replace")
(p/"logs"/(name+".txt")).write_text(log)
print(log)
sys.exit(r.returncode)

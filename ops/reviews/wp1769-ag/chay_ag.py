"""Một lượt review Antigravity dac_ta/3 wp1769 trên ASUS-LAPTOP qua Common Launch (ADR-0057/0058/0059).
Mọi lệnh con chạy argv dạng danh sách, không qua shell. Nhật ký: nhatky.txt (UTC + rc từng bước)."""
import datetime, hashlib, json, os, pathlib, subprocess, sys, threading, time
S = pathlib.Path(r'D:\tl-win\session_015GtxrZ6AuRKKBF195zmZsH'); SID = 'session_015GtxrZ6AuRKKBF195zmZsH'
KHOA = pathlib.Path(r'D:\tl-win\KHOA.txt'); SO = pathlib.Path(r'D:\tl-win\do-luong.csv')
WS = S / 'ws'; B0D = S / 'b0'; RUNS = S / 'runs'; AGY = r'C:\Users\admin\AppData\Local\agy\bin\agy.EXE'
HEAD = '6e8314f59179e6f3010362958887b382d7926cc3'; SPEC = 'bad55655f74aa72123e7863defe70b4fe7776b42'; B0 = '72800e38f73d28998c02a860fc24a91a56ec9ddd'
env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8', PYTHONDONTWRITEBYTECODE='1')
utc = lambda t=None: (t or datetime.datetime.now(datetime.timezone.utc)).strftime('%Y-%m-%dT%H:%M:%SZ')
LOG = open(S / 'nhatky.txt', 'a', encoding='utf-8')
def nk(*a):
    LOG.write(utc() + ' ' + ' '.join(str(x) for x in a) + '\n'); LOG.flush(); os.fsync(LOG.fileno())
def chay(ten, argv, **kw):
    p = subprocess.run(argv, capture_output=True, text=True, encoding='utf-8', errors='replace', env=env, **kw)
    nk(ten, 'rc=%d' % p.returncode, (p.stdout + p.stderr).strip().replace('\n', ' | ')[:600]); return p
def doc_khoa():
    return (KHOA.read_text(encoding='utf-8-sig') if KHOA.exists() else '').strip()
def ghi_khoa(dong):
    KHOA.write_bytes(dong.encode('utf-8')); nk('khoa', repr(KHOA.read_text(encoding='utf-8')))
viec = 'review-antigravity wp1769 dac_ta/3'
cu = doc_khoa()
if cu and not cu.startswith(SID + '\t'):
    nk('DUNG khoa phien khac', repr(cu)); sys.exit(3)
bat = datetime.datetime.now(datetime.timezone.utc)
ghi_khoa('\t'.join([SID, utc(bat), utc(bat + datetime.timedelta(hours=2)), viec, utc(bat)]))
dung = threading.Event()
def nhip():
    while not dung.wait(1500):
        c = doc_khoa()
        if not c.startswith(SID + '\t'): nk('NHIP: khong con giu khoa', repr(c)); return
        n = datetime.datetime.now(datetime.timezone.utc)
        ghi_khoa('\t'.join([SID, utc(bat), utc(n + datetime.timedelta(hours=2)), viec, utc(n)]))
threading.Thread(target=nhip, daemon=True).start()
rc_l = None; t0 = time.time()
try:
    chay('agy-version', [AGY, '--version'])
    if not WS.exists():
        chay('clone', ['git', 'clone', '-q', '--branch', 'ops/wp1769-r2-hoso', 'https://github.com/ducthangho/tra-luat', str(WS)])
    chay('abbrev', ['git', '-C', str(WS), 'config', 'core.abbrev', '7'])
    p = chay('dinh-danh', ['git', '-C', str(WS), 'rev-parse', 'HEAD', 'HEAD^', 'HEAD^{tree}', 'origin/master', 'HEAD:ops/specs/wp1769-r2.md'])
    v = p.stdout.split()
    if len(v) < 2 or v[0] != HEAD or v[1] != SPEC: nk('DUNG dinh danh sai'); raise SystemExit(4)
    chay('goc', ['git', '-C', str(WS), 'rev-list', '--max-parents=0', 'HEAD'])
    chay('status', ['git', '-C', str(WS), 'status', '--porcelain'])
    sb = subprocess.run(['git', '-C', str(WS), 'show', SPEC + ':ops/specs/wp1769-r2.md'], capture_output=True).stdout
    nk('spec-sha256', hashlib.sha256(sb).hexdigest())
    B0D.mkdir(exist_ok=True)
    if not (B0D / '.claude' / 'dev' / 'launcher.py').exists():
        chay('b0-archive', ['git', '-C', str(WS), 'archive', '-o', str(S / 'b0dev.tar'), B0, '.claude/dev'])
        chay('b0-tar', ['tar', '-xf', str(S / 'b0dev.tar'), '-C', str(B0D)])
    chay('b0-blob', ['git', '-C', str(WS), 'hash-object', str(B0D / '.claude' / 'dev' / 'launcher.py')])
    pr = (S / 'prompt.md').read_bytes(); psha = hashlib.sha256(pr).hexdigest(); nk('prompt-sha256', psha, len(pr))
    st = {'trustedWorkspaces': [str(WS)], 'permissions': {'allow': ['command(git)', 'command(python)']}}
    (S / 'settings.json').write_text(json.dumps(st), encoding='utf-8'); nk('settings', json.dumps(st))
    RUNS.mkdir(exist_ok=True)
    dl = utc(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=90))
    argv = [sys.executable, '-B', str(B0D / '.claude' / 'dev' / 'launcher.py'), 'run', '--workspace', str(WS),
            '--expected-repo', 'ducthangho/tra-luat', '--expected-root-commit', '394e93468fc8d84ec20938e6df8fb7ab72b2cc37',
            '--expected-head', HEAD, '--expected-ref', 'ops/wp1769-r2-hoso', '--require-clean',
            '--prompt-file', str(S / 'prompt.md'), '--expected-prompt-sha256', psha, '--deadline-utc', dl,
            '--run-root', str(RUNS), '--name', 'review-wp1769-dac_ta-3-ag', '--chup-workspace', '--json', '--',
            AGY, '-p', pr.decode('utf-8'), '--sandbox', '--settings', str(S / 'settings.json'),
            '--model', 'gemini-4-carbon-high', '--output-format', 'text']
    nk('launcher bat dau, deadline', dl)
    with open(S / 'launch.out', 'w', encoding='utf-8') as o, open(S / 'launch.err', 'w', encoding='utf-8') as e:
        rc_l = subprocess.run(argv, cwd=str(WS), stdout=o, stderr=e, env=env).returncode
    nk('launcher-rc', rc_l)
finally:
    dung.set()
    c = doc_khoa()
    if c.startswith(SID + '\t'): ghi_khoa('')
    else: nk('NHA: khoa khong con cua phien', repr(c))
    with open(SO, 'a', encoding='utf-8') as f:
        f.write(','.join([utc(), SID, 'wp1769', HEAD, 'review-antigravity-dac_ta-3', '', '', '', str(int(time.time() - t0)), '', '', '',
                          'may=ASUS-LAPTOP launcher-rc=%s agy=gemini-4-carbon-high' % rc_l]) + '\n')
    nk('xong')

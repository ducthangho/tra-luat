"""Một lượt review Antigravity mã wp1769 ma/2 trên DESKTOP-T9R33P2 qua Common Launch (ADR-0057/0058/0059).
H dựng lại cục bộ từ patch + đối tượng commit (không push H, ADR-0060 M5); hồ sơ fetch từ ops/wp1769-ma-hoso.
Mọi lệnh con chạy argv dạng danh sách, không qua shell. Nhật ký: nhatky.txt (UTC + rc từng bước)."""
import datetime, hashlib, json, os, pathlib, subprocess, sys, threading, time
S = pathlib.Path(r'C:\tl-win\session_015GtxrZ6AuRKKBF195zmZsH\ma1'); SID = 'session_015GtxrZ6AuRKKBF195zmZsH'
KHOA = pathlib.Path(r'C:\tl-win\KHOA.txt'); SO = pathlib.Path(r'C:\tl-win\do-luong.csv')
WS = S / 'ws'; B0D = S / 'b0'; RUNS = S / 'runs'; AGY = r'C:\Users\ThangHD\AppData\Local\agy\bin\agy.EXE'
H = '12c10b6edee5c5359e65ce4d15d37864b2bf368d'; HTREE = '8eaee6c47356216739b2f760ed0c06b92e7b9058'
B0 = '72800e38f73d28998c02a860fc24a91a56ec9ddd'; NHANH = 'ag/wp1769-ma-2'
env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8', PYTHONDONTWRITEBYTECODE='1')
utc = lambda t=None: (t or datetime.datetime.now(datetime.timezone.utc)).strftime('%Y-%m-%dT%H:%M:%SZ')
LOG = open(S / 'nhatky.txt', 'a', encoding='utf-8')
def nk(*a):
    LOG.write(utc() + ' ' + ' '.join(str(x) for x in a) + '\n'); LOG.flush(); os.fsync(LOG.fileno())
def chay(ten, argv, **kw):
    p = subprocess.run(argv, capture_output=True, text=True, encoding='utf-8', errors='replace', env=env, **kw)
    nk(ten, 'rc=%d' % p.returncode, (p.stdout + p.stderr).strip().replace('\n', ' | ')[:600]); return p
def g(ten, *a, **kw): return chay(ten, ['git', '-C', str(WS)] + list(a), **kw)
def doc_khoa():
    return (KHOA.read_text(encoding='utf-8-sig') if KHOA.exists() else '').strip()
def ghi_khoa(dong):
    KHOA.write_bytes(dong.encode('utf-8')); nk('khoa', repr(KHOA.read_text(encoding='utf-8')))
viec = 'review-antigravity wp1769 ma/2'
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
rc_l = None; t0 = time.time(); HEAD = ''
try:
    chay('agy-version', [AGY, '--version'])
    if not WS.exists():
        chay('clone', ['git', '-c', 'core.autocrlf=false', 'clone', '-q', 'https://github.com/ducthangho/tra-luat', str(WS)])
    g('cfg-crlf', 'config', 'core.autocrlf', 'false'); g('abbrev', 'config', 'core.abbrev', '7')
    g('fetch-hoso', 'fetch', '-q', 'origin', '+refs/heads/ops/wp1769-ma-hoso:refs/remotes/origin/ops/wp1769-ma-hoso')
    g('checkout-b0', 'checkout', '-q', '-f', '-B', 'agent/wp1769-r2-g1-fable', B0)
    g('apply', 'apply', '--index', '--whitespace=nowarn', str(S / 'h.patch'))
    t = g('write-tree', 'write-tree').stdout.strip()
    if t != HTREE: nk('DUNG tree sai', t); raise SystemExit(4)
    c = g('hash-commit', 'hash-object', '-t', 'commit', '-w', str(S / 'h.commit')).stdout.strip()
    if c != H: nk('DUNG commit sai', c); raise SystemExit(5)
    g('ref-h', 'update-ref', 'refs/heads/agent/wp1769-r2-g1-fable', H)
    g('reset-h', 'reset', '-q', '--hard', H)
    g('nhanh-ag', 'checkout', '-q', '-B', NHANH, H)
    g('lay-hoso', 'checkout', 'origin/ops/wp1769-ma-hoso', '--', 'ops/reviews/wp1769-ma-ag')
    g('commit-hoso', '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-q', '-m',
      'ops(wp1769): ho so review ma luot 2 Antigravity (cuc bo, khong push)')
    v = g('dinh-danh', 'rev-parse', 'HEAD', 'HEAD^', 'HEAD^{tree}').stdout.split()
    HEAD = v[0] if v else ''
    if len(v) < 2 or v[1] != H: nk('DUNG dinh danh sai'); raise SystemExit(6)
    g('goc', 'rev-list', '--max-parents=0', 'HEAD'); g('status', 'status', '--porcelain')
    g('numstat', 'diff', '--numstat', B0, H)
    sb = subprocess.run(['git', '-C', str(WS), 'show', 'HEAD:ops/reviews/wp1769-ma-ag/dac_ta/wp1769-r2.md'], capture_output=True).stdout
    nk('spec-sha256', hashlib.sha256(sb).hexdigest())
    B0D.mkdir(exist_ok=True)
    if not (B0D / '.claude' / 'dev' / 'launcher.py').exists():
        g('b0-archive', 'archive', '-o', str(S / 'b0dev.tar'), B0, '.claude/dev')
        chay('b0-tar', ['tar', '-xf', str(S / 'b0dev.tar'), '-C', str(B0D)])
    g('b0-blob', 'hash-object', str(B0D / '.claude' / 'dev' / 'launcher.py'))
    pr = (S / 'prompt.md').read_bytes(); psha = hashlib.sha256(pr).hexdigest(); nk('prompt-sha256', psha, len(pr))
    st = {'trustedWorkspaces': [str(WS)], 'permissions': {'allow': ['command(git)', 'command(python)']}}
    (S / 'settings.json').write_text(json.dumps(st), encoding='utf-8'); nk('settings', json.dumps(st))
    RUNS.mkdir(exist_ok=True)
    dl = utc(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=110))
    argv = [sys.executable, '-B', str(B0D / '.claude' / 'dev' / 'launcher.py'), 'run', '--workspace', str(WS),
            '--expected-repo', 'ducthangho/tra-luat', '--expected-root-commit', '394e93468fc8d84ec20938e6df8fb7ab72b2cc37',
            '--expected-head', HEAD, '--expected-ref', NHANH, '--require-clean',
            '--prompt-file', str(S / 'prompt.md'), '--expected-prompt-sha256', psha, '--deadline-utc', dl,
            '--run-root', str(RUNS), '--name', 'review-wp1769-ma-2-ag', '--chup-workspace', '--json', '--',
            AGY, '-p', pr.decode('utf-8'), '--sandbox', '--settings', str(S / 'settings.json'),
            '--model', 'gemini-4-carbon-high', '--output-format', 'text']
    nk('launcher bat dau, deadline', dl, 'head', HEAD)
    with open(S / 'launch.out', 'w', encoding='utf-8') as o, open(S / 'launch.err', 'w', encoding='utf-8') as e:
        rc_l = subprocess.run(argv, cwd=str(WS), stdout=o, stderr=e, env=env).returncode
    nk('launcher-rc', rc_l)
    g('status-sau', 'status', '--porcelain')
finally:
    dung.set()
    c = doc_khoa()
    if c.startswith(SID + '\t'): ghi_khoa('')
    else: nk('NHA: khoa khong con cua phien', repr(c))
    with open(SO, 'a', encoding='utf-8') as f:
        f.write(','.join([utc(), SID, 'wp1769', HEAD or H, 'review-antigravity-ma-2', '', '', '', str(int(time.time() - t0)), '', '', '',
                          'may=DESKTOP-T9R33P2 launcher-rc=%s agy=gemini-4-carbon-high' % rc_l]) + '\n')
    nk('xong')

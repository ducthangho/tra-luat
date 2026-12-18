"""Lượt M3 native wp1769 trên ASUS-LAPTOP (ADR-0060 M3 (a), ADR-0057/0058/0059): cùng một lệnh trên B0 và H2, cùng máy.
Hai clone cục bộ cô lập từ ma3ws (H1, H2 đã dựng lại từ patch + đối tượng commit, khớp SHA). Không push."""
import datetime, hashlib, os, pathlib, platform, subprocess, sys, threading, time
D = pathlib.Path(r'D:\tl-win\session_015GtxrZ6AuRKKBF195zmZsH\ma3'); O = D / 'm3'; O.mkdir(exist_ok=True)
C = pathlib.Path(r'C:\tl-win\session_015GtxrZ6AuRKKBF195zmZsH'); NGUON = C / 'ma3ws'; SID = 'session_015GtxrZ6AuRKKBF195zmZsH'
KHOA = pathlib.Path(r'D:\tl-win\KHOA.txt'); SO = pathlib.Path(r'D:\tl-win\do-luong.csv')
B0 = '72800e38f73d28998c02a860fc24a91a56ec9ddd'; T0 = '8b80cac7eb98857e033d0c6fee96d5168adf947e'
H2 = 'b02581945ec0f2bf1ac6200e031e5d1d4c45320a'; T2 = 'c656f3fc97c9bf3e065c4a7fc998ce6297c2394e'
LENH = [sys.executable, '-B', '.claude/dev/launcher_test.py']
env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8', PYTHONDONTWRITEBYTECODE='1')
utc = lambda t=None: (t or datetime.datetime.now(datetime.timezone.utc)).strftime('%Y-%m-%dT%H:%M:%SZ')
LOG = open(O / 'nhatky.txt', 'a', encoding='utf-8')
def nk(*a):
    LOG.write(utc() + ' ' + ' '.join(str(x) for x in a) + '\n'); LOG.flush(); os.fsync(LOG.fileno())
def chay(ten, argv, **kw):
    p = subprocess.run(argv, capture_output=True, text=True, encoding='utf-8', errors='replace', env=env, **kw)
    nk(ten, 'rc=%d' % p.returncode, (p.stdout + p.stderr).strip().replace('\n', ' | ')[:400]); return p
def doc_khoa(): return (KHOA.read_text(encoding='utf-8-sig') if KHOA.exists() else '').strip()
def ghi_khoa(d): KHOA.write_bytes(d.encode('utf-8')); nk('khoa', repr(KHOA.read_text(encoding='utf-8')))
viec = 'wp1769 M3 native B0/H2'
cu = doc_khoa()
if cu and not cu.startswith(SID + '\t'): nk('DUNG khoa phien khac', repr(cu)); sys.exit(3)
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
t0 = time.time(); kq = {}
try:
    nk('may', platform.node(), platform.platform(), 'python', sys.version.split()[0], 'lenh', ' '.join(LENH))
    for ten, sha, tree in (('b0', B0, T0), ('h2', H2, T2)):
        W = C / ('m3' + ten)
        if not W.exists():
            chay('clone-' + ten, ['git', '-c', 'core.autocrlf=false', 'clone', '-q', '--no-checkout', str(NGUON), str(W)])
        g = lambda t, *a: chay(t, ['git', '-C', str(W)] + list(a))
        g('cfg-' + ten, 'config', 'core.autocrlf', 'false'); g('abbrev-' + ten, 'config', 'core.abbrev', '7')
        g('remote-' + ten, 'remote', 'set-url', 'origin', 'https://github.com/ducthangho/tra-luat')
        g('checkout-' + ten, 'checkout', '-q', '-f', '-B', 'agent/wp1769-r2-g1-fable', sha)
        v = g('dinh-danh-' + ten, 'rev-parse', 'HEAD', 'HEAD^{tree}', 'HEAD^@').stdout.split()
        if len(v) < 2 or v[0] != sha or v[1] != tree: nk('DUNG dinh danh sai', ten, v); raise SystemExit(4)
        g('status-truoc-' + ten, 'status', '--porcelain')
        nk('bat-dau', ten)
        p = subprocess.run(LENH, cwd=str(W), capture_output=True, env=env)
        (O / (ten + '.stdout')).write_bytes(p.stdout); (O / (ten + '.stderr')).write_bytes(p.stderr)
        dong = p.stdout.decode('utf-8', 'replace').strip().splitlines()
        kq[ten] = p.returncode
        nk('ket-qua', ten, 'rc=%d' % p.returncode, 'stdout-sha256', hashlib.sha256(p.stdout).hexdigest(), 'dong-cuoi', dong[-1] if dong else '')
        g('status-sau-' + ten, 'status', '--porcelain')
finally:
    dung.set()
    c = doc_khoa()
    if c.startswith(SID + '\t'): ghi_khoa('')
    else: nk('NHA: khoa khong con cua phien', repr(c))
    with open(SO, 'a', encoding='utf-8') as f:
        f.write(','.join([utc(), SID, 'wp1769', H2, 'm3-native-b0-h2', '', '', '', str(int(time.time() - t0)), '', '', '',
                          'may=ASUS-LAPTOP rc_b0=%s rc_h2=%s' % (kq.get('b0'), kq.get('h2'))]) + '\n')
    nk('xong')

"""C04: only local bare Git repositories; no network or real GitHub commands."""
from pathlib import Path
import json, shutil, subprocess, sys
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D / 'candidate/ops'))
import don_rac_test as T
BASE = Path('/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py')
SOURCE = D / 'candidate/ops/don_rac.py'
probe = D / 'includeif_probe_tool.py'
s = SOURCE.read_text()
s = s.replace('f"--git-dir={goc}"] if', 'f"--git-dir={goc}/."] if')
s = s.replace('str(self.g.absolute())     # lease_publish', 'str(self.g.absolute()) + "/."     # lease_publish')
probe.write_text(s)
shutil.copy(SOURCE.with_name('lease_publish.py'), D / 'lease_publish.py')
for scenario in ('normal', 'conditional_push', 'conditional_file_permission'):
    for mode, code in [('base', BASE), ('r3', SOURCE), ('probe', probe), ('remove_probe', SOURCE)]:
        T.ENV_GIT['GIT_CONFIG_GLOBAL'] = '/dev/null'
        T.MA['don_rac'] = code
        with T.kho() as k:
            old = T.g(k.mc, 'rev-parse', 'master')
            sha = k.nhanh('x')
            k.gop('x')
            other = k.t / 'redirect/may_chu.git'
            other.parent.mkdir()
            T.g(k.t, 'clone', '-q', '--bare', k.mc, other)
            T.g(other, 'update-ref', 'refs/heads/master', old)
            cfg, inc = k.t / 'global.cfg', k.t / 'include.cfg'
            # Explicitly initialize the tool mirror before enabling conditional config.
            k.chay('nhanh', rc_mong=0)
            if scenario == 'conditional_push':
                cfg.write_text(f'[url "{other.parent}/"]\n pushInsteadOf = {k.t}/\n[includeIf "gitdir:{k.t / "guong"}/"]\n path = {inc}\n')
                inc.write_text(f'[url "{k.mc}"]\n pushInsteadOf = {k.mc}\n[test]\n sentinel = yes\n')
            elif scenario == 'conditional_file_permission':
                # Cwd and mirror discovery are authorized; an explicitly named bare gitdir
                # lacking '/.' loses the mirror-specific include on Git 2.43.
                cfg.write_text(f'[protocol "file"]\n allow = never\n[includeIf "gitdir:{k.t / "guong"}/"]\n path = {inc}\n')
                inc.write_text('[protocol "file"]\n allow = always\n[test]\n sentinel = yes\n')
                # This scenario probes fetch directly: ls-remote cwd intentionally differs.
            else:
                cfg.write_text('')
                inc.write_text('')
            T.ENV_GIT['GIT_CONFIG_GLOBAL'] = str(cfg)
            env = {'PATH': '/usr/bin:/bin', 'GIT_CONFIG_GLOBAL': str(cfg), 'GIT_CONFIG_NOSYSTEM': '1'}
            selectors = {}
            for name, pin in [('discovery', []), ('explicit', [f'--git-dir={k.t / "guong"}']), ('dot', [f'--git-dir={k.t / "guong"}/.'])]:
                r = subprocess.run(['git', '-C', str(k.t / 'guong'), *pin, 'config', '--get', 'test.sentinel'], env=env, capture_output=True, text=True)
                selectors[name] = {'rc': r.returncode, 'stdout': r.stdout.strip()}
            if scenario == 'conditional_file_permission':
                pin = [] if mode == 'base' else [f'--git-dir={k.t / "guong"}' + ('/.' if mode == 'probe' else '')]
                r = subprocess.run(['git', '-C', str(k.t / 'guong'), *pin, 'fetch', '-q', str(k.mc)], env=env, capture_output=True, text=True)
                row = dict(scenario=scenario, mode=mode, rc=r.returncode, stderr=r.stderr, selectors=selectors)
                assert (r.returncode == 0) == (mode in ('base', 'probe'))
            else:
                rc, bn, e = k.chay('nhanh', ap=True, rc_mong=None)
                a_kept, b_kept = k.con('x'), bool(T.g(other, 'for-each-ref', 'refs/heads/x'))
                row = dict(scenario=scenario, mode=mode, rc=rc, target_A_kept=a_kept, unrelated_B_kept=b_kept,
                           result=T.tt(bn, 'nhanh', 'x') if bn else None, stderr=e, selectors=selectors)
                wrong = scenario == 'conditional_push' and mode in ('r3', 'remove_probe')
                assert (rc, a_kept, b_kept) == ((4, True, False) if wrong else (0, False, True))
            print(json.dumps(row, ensure_ascii=False), flush=True)

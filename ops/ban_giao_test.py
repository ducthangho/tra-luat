"""Transport regression tests with exact Issue readback and loss after POST."""
import copy
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import ban_giao
import bash_nen
from ban_giao import HandoffError, Issue, canonical, digest, pack

SCRIPT = Path(__file__).with_name('ban_giao.py').resolve()


class Comments:
    def __init__(self, repo='ducthangho/tra-luat', issue=42):
        self.repo, self.issue = repo, issue
        self.rows = {}
        self.actor = 'dispatcher-bot'
        self.drop = False
        self.posts = 0

    def post(self, body, actor=None):
        oid = len(self.rows) + 1
        self.rows[oid] = {'id': oid, 'issue_url': f'https://api.github.com/repos/{self.repo}/issues/{self.issue}',
                          'user': {'login': actor or self.actor}, 'html_url': f'https://github.com/{self.repo}/issues/{self.issue}#issuecomment-{oid}',
                          'body': body, 'created_at': '2026-01-01T00:00:00Z', 'updated_at': '2026-01-01T00:00:00Z'}
        return self.rows[oid]

    def _resp(self, method, path, value):
        return ban_giao.Response(method, path, value, canonical(value), 0, ban_giao._utc_now())

    def api(self, path, *, data=None, method=None):
        if data is not None:
            self.posts += 1
            posted = self.post(data['body'])
            if self.drop:
                raise HandoffError('lost ACK after POST')
            return self._resp(method or 'POST', path, posted)
        if '?' in path:
            page = int(path.split('page=')[-1])
            return self._resp(method or 'GET', path, list(self.rows.values())[100*(page-1):100*page])
        return self._resp(method or 'GET', path, self.rows[int(path.rsplit('/', 1)[-1])])


class TransportTests(unittest.TestCase):
    def setUp(self):
        self.remote = Comments()
        self.target = Issue(self.remote.repo, self.remote.issue, [self.remote.actor], self.remote.api)
        self.header = {'repo': self.remote.repo, 'issue': 42, 'to': 'dispatcher', 'work_id': 'W', 'event_id': 'E1'}
        self.wire = pack(self.header, 'Bàn giao <W>\r\nco\u0308dex\n\n')

    def _run(self, root, *args, success=True):
        res = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], cwd=root, capture_output=True)
        self.assertEqual(res.returncode == 0, success, res.stderr)
        return json.loads(res.stdout) if success else None

    def _cli(self, remote, *args, success=True, regex=None):
        with mock.patch.object(ban_giao, 'gh_api', remote.api), mock.patch.object(sys, 'argv', ['ban_giao.py', *map(str, args)]):
            if success:
                return ban_giao.main()
            with (self.assertRaisesRegex(HandoffError, regex) if regex else self.assertRaises(HandoffError)):
                ban_giao.main()

    def _require_bash(self):
        bash, diag = bash_nen.tim_bash()
        if not bash or not Path(bash).is_file():
            self.fail(f'capable bash unavailable: {diag}')
        return bash

    def _run_bash(self, args, **kw):
        bash = self._require_bash()
        try:
            return subprocess.run([bash, *args], **kw)
        except OSError as exc:
            self.fail(f'bash failed to start ({bash}): {exc}')

    def test_a1_durable_before_ack(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            body, out, inbox = root/'body', root/'out', root/'inbox'
            body.write_bytes(self.wire.split('\n', 1)[1].encode())
            args = ('prepare', '--repo', self.remote.repo, '--issue', 42, '--to', 'dispatcher',
                    '--event-id', 'E1', '--work-id', 'W', '--body', body, '--out', out)
            prepared = self._run(root, *args)
            self.assertEqual(out.read_bytes(), self.wire.encode())
            self.assertEqual(self._run(root, *args), prepared)
            record = inbox / digest(canonical([self.remote.repo, 42, 'E1']))
            crash = ('import json, os, sys; sys.path.insert(0, sys.argv[1]); import ban_giao; '
                     'os.link = lambda *_: os._exit(99); sys.argv = ["ban_giao.py", *sys.argv[2:]]; '
                     'print(json.dumps(ban_giao.main()))')
            res = subprocess.run([sys.executable, '-c', crash, str(SCRIPT.parent),
                                  'receive', '--envelope', str(out), '--inbox', str(inbox)], capture_output=True)
            self.assertEqual((res.returncode, res.stdout, record.exists()), (99, b'', False))
            for _ in range(2):
                ack = self._run(root, 'receive', '--envelope', out, '--inbox', inbox)
                self.assertEqual((ack['status'], ack['sha256']), ('received', prepared['sha256']))
            probe = 'import pathlib, sys; sys.stdout.buffer.write(pathlib.Path(sys.argv[1]).read_bytes())'
            raw = subprocess.run([sys.executable, '-c', probe, str(record)], capture_output=True, check=True).stdout
            self.assertEqual((digest(raw), raw), (prepared['sha256'], self.wire.encode()))
            body.write_bytes(b'changed')
            self._run(root, *args, success=False)
            if os.name == 'posix':
                synced, orig = [], ban_giao._fsync_path
                with mock.patch.object(ban_giao, '_fsync_path', side_effect=lambda p: (synced.append(Path(p)), orig(p))):
                    ban_giao.freeze(root/'a'/'b'/'rec', b'ok')
                self.assertTrue({(root/'a'/'b'/'rec').resolve(), (root/'a'/'b').resolve(), (root/'a').resolve()} <= set(synced))

    def test_a2_lost_ack_and_page_two(self):
        for _ in range(102):
            self.remote.post('heartbeat')
        self.remote.drop = True
        with self.assertRaisesRegex(HandoffError, 'lost ACK'):
            self.target.post(self.wire)
        self.remote.drop = False
        fresh = Issue(self.remote.repo, self.remote.issue, [self.remote.actor], self.remote.api)
        fact = fresh.post(self.wire)
        self.assertEqual(fresh.post(self.wire), fact)
        self.assertEqual((fact['id'], fact['sha256'], self.remote.posts, len(self.remote.rows)),
                         (103, digest(self.wire.encode()), 1, 103))
        with tempfile.TemporaryDirectory() as name:
            self.assertEqual(fresh.reconcile('E1', store=name)[0].encode(), self.wire.encode())

    def test_a3_auth_integrity_and_conflict_evidence(self):
        self.remote.post(self.wire)
        second = self.remote.post(self.wire)
        self.remote.post(pack({**self.header, 'to': 'executor', 'event_id': 'other'}, 'work'), actor='stranger')
        self.assertEqual(self.target.post(self.wire)['id'], 1)
        sdir = tempfile.TemporaryDirectory()
        self.addCleanup(sdir.cleanup)
        self.assertEqual([f['event_id'] for f in self.target.inbox('dispatcher', 'W', store=Path(sdir.name)/'ok')], ['E1'])
        original = copy.deepcopy(second)
        for field, alt in (('work_id', 'W2'), ('to', 'reviewer')):
            with self.subTest(routing_conflict=field):
                self.remote.rows[2] = {**original, 'body': pack({**self.header, field: alt}, self.wire.split('\n', 1)[1])}
                with self.assertRaisesRegex(HandoffError, 'conflict'):
                    self.target.inbox('dispatcher', 'W', store=Path(sdir.name)/field)
        for key, bad in [('id', 99), ('user', {'login': 'other'}),
                         ('issue_url', 'https://api.github.com/repos/other/repo/issues/42'),
                         ('updated_at', 'later'), ('body', pack({**self.header, 'repo': 'other/repo'}, 'x'))]:
            with self.subTest(fetch=key):
                self.remote.rows[2] = {**original, key: bad}
                with self.assertRaises(HandoffError):
                    self.target.fetch(2)
        for body in (self.wire + 'x', '<!-- tra-luat/handoff/v2 {bad} -->\nx'):
            self.remote.rows[2] = {**original, 'body': body}
            with self.assertRaises(HandoffError):
                self.target.post(self.wire)
        del self.remote.rows[2]
        with self.assertRaisesRegex(HandoffError, 'missing'):
            self.target.post(self.wire, known=2)
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            good, bad, inbox = root/'good', root/'bad', root/'inbox'
            good.write_bytes(self.wire.encode())
            bad.write_bytes(self.wire.encode() + b'x')
            self._run(root, 'receive', '--envelope', good, '--inbox', inbox)
            self._run(root, 'receive', '--envelope', bad, '--inbox', inbox, success=False)
            self.assertEqual({digest(p.read_bytes()) for p in inbox.iterdir()},
                             {digest(self.wire.encode()), digest(self.wire.encode() + b'x')})
        body_text = self.wire.split('\n', 1)[1]
        variants = {'same': self.wire, 'payload': self.wire + 'x',
                    'work': pack({**self.header, 'work_id': 'W2'}, body_text),
                    'role': pack({**self.header, 'to': 'reviewer'}, body_text)}
        for kind, other in variants.items():
            same = kind == 'same'
            for order in ('direct/inbox', 'inbox/direct', 'direct/reconcile', 'reconcile/direct'):
                with self.subTest(p1=f'{order}:{kind}'), tempfile.TemporaryDirectory() as name:
                    root, rem = Path(name), Comments()
                    env, inbox = root/'env', root/'inbox'
                    rem.post(other if order.startswith('direct/') else self.wire)
                    env.write_bytes((self.wire if order.startswith('direct/') else other).encode())
                    issue_args = (['inbox', '--repo', rem.repo, '--issue', 42, '--actor', rem.actor, '--to', 'dispatcher', '--work-id', 'W', '--inbox', inbox]
                                  if 'inbox' in order else
                                  ['reconcile', '--repo', rem.repo, '--issue', 42, '--actor', rem.actor, '--event-id', 'E1', '--out', root/'out', '--receipt', root/'rcpt.json', '--inbox', inbox])
                    if order.startswith('direct/'):
                        self._run(root, 'receive', '--envelope', env, '--inbox', inbox)
                        res = self._cli(rem, *issue_args, success=same)
                    else:
                        res = self._cli(rem, *issue_args, success=True)
                        self._run(root, 'receive', '--envelope', env, '--inbox', inbox, success=same)
                    if same and 'inbox' in order:
                        self.assertEqual([f['event_id'] for f in res], ['E1'])
                    want = {digest(self.wire.encode())} if same else {digest(self.wire.encode()), digest(other.encode())}
                    self.assertEqual({digest(p.read_bytes()) for p in inbox.iterdir()}, want)

    def test_a4_skill_adapters_and_ci_registration(self):
        repo = SCRIPT.parent.parent
        sh_doc = (repo/'.claude/skills/work-packet/SKILL.md').read_text(encoding='utf-8')
        ps_doc = (repo/'.agents/skills/work-packet/SKILL.md').read_text(encoding='utf-8')
        self.assertNotIn('MANUAL_SUCCESSOR_HANDOFF_D0.md', sh_doc + ps_doc)
        bash_lines = [l.strip() for l in sh_doc.splitlines() if 'ops/ban_giao.py' in l]
        ps_lines = ps_doc.splitlines()
        ps_i = next(i for i, l in enumerate(ps_lines) if 'ops/ban_giao.py' in l and ' prepare ' in l)
        ps_end = next(i for i in range(ps_i + 1, len(ps_lines)) if ps_lines[i].strip() == '```')
        ps_block = [l.strip() for l in ps_lines[ps_i:ps_end] if l.strip()]
        self.assertTrue(len(ps_block) >= 3 and 'LASTEXITCODE' in '\n'.join(ps_block))
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            body, out_dir, inbox = root/'body', root/'out', root/'inbox'
            body.write_bytes(self.wire.split('\n', 1)[1].encode())
            if os.name == 'nt':
                shell = shutil.which('pwsh') or shutil.which('powershell')
                self.assertIsNotNone(shell)
                env = {**os.environ, 'TL_PY': sys.executable, 'TL_ROOT': str(repo), 'TL_REPO': self.remote.repo,
                       'TL_ISSUE': '42', 'TL_EVENT': 'E1', 'TL_WORK': 'W', 'TL_BODY': str(body),
                       'TL_ENV': str(out_dir/'envelope'), 'TL_RCPT': str(out_dir/'receipt.json')}
                setup = ("$Py=$env:TL_PY; $Root=$env:TL_ROOT; $Repo=$env:TL_REPO; $Issue=$env:TL_ISSUE; "
                         "$EventId=$env:TL_EVENT; $WorkId=$env:TL_WORK; $BodyFile=$env:TL_BODY; "
                         "$Envelope=$env:TL_ENV; $Publisher='bot'; $ReceiptFile=$env:TL_RCPT; ")
                res = subprocess.run([shell, '-NoProfile', '-Command', "$ErrorActionPreference='Stop'; " + setup + ps_block[0]], env=env, capture_output=True)
                stub = root/'stub.cmd'
                stub.write_bytes(b'@echo off\r\nif "%~2"=="prepare" exit /b 2\r\necho POSTED\r\n')
                fail = subprocess.run([shell, '-NoProfile', '-Command', setup + '; '.join(ps_block)], env={**env, 'TL_PY': str(stub)}, capture_output=True)
                self.assertTrue(fail.returncode != 0 and b'POSTED' not in fail.stdout, (fail.returncode, fail.stdout, fail.stderr))
            else:
                env = {**os.environ, 'PY': sys.executable, 'ROOT': str(repo), 'REPO': self.remote.repo,
                       'ISSUE': '42', 'EVENT': 'E1', 'WORK': 'W', 'BODY': str(body), 'OUT': str(out_dir)}
                res = self._run_bash(['-euo', 'pipefail', '-c', bash_lines[0]], env=env, capture_output=True)
                stub = 'stub() { [ "$2" = prepare ] && return 2; echo POSTED; }\n'
                fail = self._run_bash(['-c', stub + '\n'.join(bash_lines)], env={**env, 'PY': 'stub', 'PUBLISHER': 'bot'}, capture_output=True)
                self.assertTrue(fail.returncode != 0 and b'POSTED' not in fail.stdout)
            self.assertEqual(res.returncode, 0, res.stderr)
            rec = json.loads(res.stdout)
            self.assertEqual((rec['sha256'], (out_dir/'envelope').read_bytes()), (digest(self.wire.encode()), self.wire.encode()))
            ack = self._run(root, 'receive', '--envelope', out_dir/'envelope', '--inbox', inbox)
            self.assertEqual((ack['status'], ack['sha256']), ('received', rec['sha256']))
        lines = [l for l in (repo/'.github/workflows/ci.yml').read_text(encoding='utf-8').splitlines()
                 if l.strip() and not l.lstrip().startswith('#')]
        def job_block(name):
            start = next(i for i, l in enumerate(lines) if l.split('#', 1)[0].rstrip() == f'  {name}:')
            end = next((i for i in range(start + 1, len(lines)) if not lines[i].startswith('   ')), len(lines))
            return '\n'.join(lines[start:end])
        self.assertIn('&& \'["ubuntu-latest","windows-latest"]\'', job_block('chuan-bi'))
        gate_ops = job_block('gate-ops')
        self.assertIn('matrix:\n        os: ${{ fromJson(needs.chuan-bi.outputs.os) }}\n    runs-on: ${{ matrix.os }}', gate_ops)
        gate_lines = gate_ops.splitlines()
        step_i = next(i for i, l in enumerate(gate_lines) if l.strip() == '- name: bien-nhan v2 selftest')
        selftest = gate_lines[step_i + 1].strip()
        self.assertTrue(selftest.startswith('run: ') and 'ops/bien_nhan_v2_test.py' in selftest and 'ops/ban_giao_test.py' in selftest, selftest)
        argv = shlex.split(selftest[5:])
        self.assertEqual(argv[:2], ['python', '-c'])
        with tempfile.TemporaryDirectory() as name:
            ops_dir = Path(name)/'ops'
            ops_dir.mkdir()
            for r1, r2, want in ((7, 0, 7), (0, 9, 9), (0, 0, 0)):
                (ops_dir/'bien_nhan_v2_test.py').write_text(f'import sys; sys.exit({r1})\n', encoding='utf-8')
                (ops_dir/'ban_giao_test.py').write_text(f'import sys; sys.exit({r2})\n', encoding='utf-8')
                self.assertEqual(subprocess.run([sys.executable, *argv[1:]], cwd=name).returncode, want)
        self.assertIn('"ops/ban_giao_test.py"', (repo/'.claude/dev/ci_dang_ky_test.py').read_text(encoding='utf-8'))

    def test_a5_store_identity_and_evidence(self):
        for fn in (lambda: self.target.inbox('dispatcher', 'W'), lambda: self.target.reconcile('E1')):
            with self.assertRaisesRegex(HandoffError, 'store'):
                fn()
        self.assertEqual(self.target.post(self.wire)['id'], 1)
        for bad in ({'id': None}, {'id': True}, {'id': '1'}, {'id': 0}, {}, ['not-dict'], None):
            rem = Comments()
            api = lambda p, data=None, method=None, r=rem, b=bad: r._resp('POST', p, b) if data is not None else r.api(p, method=method)
            with self.subTest(bad_post=bad), self.assertRaisesRegex(HandoffError, '^delivery_unknown'):
                Issue(rem.repo, rem.issue, [rem.actor], api).post(self.wire)
        row1 = copy.deepcopy(self.remote.rows[1])
        self.remote.rows[1] = {**row1, 'id': True}
        with self.assertRaisesRegex(HandoffError, 'wrong Issue or object'):
            self.target.fetch(1)
        for bad_url in ('', f'https://github.com/{self.remote.repo}/issues/99#issuecomment-1',
                        'https://github.com/other/repo/issues/42#issuecomment-1', f'https://github.com/{self.remote.repo}/issues/42#issuecomment-99'):
            self.remote.rows[1] = {**row1, 'html_url': bad_url}
            with self.assertRaisesRegex(HandoffError, 'wrong comment URL'):
                self.target.fetch(1)
        pull_url = f'https://github.com/{self.remote.repo}/pull/42#issuecomment-1'
        self.remote.rows[1] = {**row1, 'html_url': pull_url}
        self.assertEqual(self.target.fetch(1)[1]['url'], pull_url)
        with tempfile.TemporaryDirectory() as name:
            root, rem = Path(name), Comments()
            for cmd in (['inbox', '--repo', rem.repo, '--issue', '42', '--actor', rem.actor, '--to', 'dispatcher'],
                        ['reconcile', '--repo', rem.repo, '--issue', '42', '--actor', rem.actor, '--event-id', 'E1', '--out', str(root/'o'), '--receipt', str(root/'r')]):
                res = subprocess.run([sys.executable, str(SCRIPT), *cmd], cwd=root, capture_output=True, text=True)
                self.assertTrue(res.returncode != 0 and '--inbox' in res.stderr, res.stderr)
            a_env, b_env, aba_in = root/'a', root/'b', root/'aba'
            a_env.write_bytes(self.wire.encode()); b_env.write_bytes(self.wire.encode() + b'x')
            self._run(root, 'receive', '--envelope', a_env, '--inbox', aba_in)
            self._run(root, 'receive', '--envelope', b_env, '--inbox', aba_in, success=False)
            aba = subprocess.run([sys.executable, str(SCRIPT), 'receive', '--envelope', str(a_env), '--inbox', str(aba_in)], capture_output=True, text=True)
            self.assertTrue(aba.returncode != 0 and 'conflict' in aba.stderr, aba.stderr)
            with self.assertRaisesRegex(HandoffError, 'conflicted'):
                ban_giao.persist(aba_in, self.wire)
            rem.post(self.wire)
            split_api = lambda p, data=None, method=None: rem._resp('GET', p, {**rem.api(p, method=method).value, 'body': self.wire + 'diff'}) if '?' not in p and data is None else rem.api(p, data=data, method=method)
            with self.assertRaisesRegex(HandoffError, 'changed during readback'):
                Issue(rem.repo, rem.issue, [rem.actor], split_api).reconcile('E1', store=root/'st')
            rcpt, inbox = root/'rcpt.json', root/'in'
            for bad_rcpt in (b'{"id":true}', b'{}'):
                rcpt.write_bytes(bad_rcpt)
                self._cli(rem, 'post', '--repo', rem.repo, '--issue', 42, '--actor', rem.actor, '--envelope', a_env, '--receipt', rcpt, success=False, regex='invalid receipt')
                self._cli(rem, 'reconcile', '--repo', rem.repo, '--issue', 42, '--actor', rem.actor, '--event-id', 'E1', '--out', root/'o', '--receipt', rcpt, '--inbox', inbox, success=False, regex='invalid receipt')
            rcpt.unlink()
            rem2 = Comments()
            post_args = ('post', '--repo', rem2.repo, '--issue', 42, '--actor', rem2.actor, '--envelope', a_env, '--receipt', rcpt)
            rec = self._cli(rem2, *post_args)
            probe = ('import hashlib, json, pathlib, sys\np = pathlib.Path(sys.argv[1]); r = json.loads(p.read_bytes()); d = p.with_name(p.name + ".evidence")\n'
                     'ab = (d / r["evidence"]).read_bytes(); assert hashlib.sha256(ab).hexdigest() == r["evidence"]\n'
                     'rs = json.loads(ab)["responses"]; assert [x["method"] for x in rs] == ["POST", "GET"]\n'
                     'for x in rs:\n rb = (d / x["sha256"]).read_bytes(); assert hashlib.sha256(rb).hexdigest() == x["sha256"] and x["rc"] == 0 and x["at"].endswith("Z") and json.loads(rb)["id"] == r["id"]\n')
            subprocess.run([sys.executable, '-c', probe, str(rcpt)], check=True)
            ev_dir, before_bytes = rcpt.with_name(rcpt.name + '.evidence'), rcpt.read_bytes()
            before_files = set(ev_dir.iterdir())
            self.assertEqual((self._cli(rem2, *post_args), rcpt.read_bytes(), rem2.posts), (rec, before_bytes, 1))
            added = list(set(ev_dir.iterdir()) - before_files)
            self.assertEqual((len(added), digest(added[0].read_bytes()), [x['method'] for x in json.loads(added[0].read_bytes())['responses']]), (1, added[0].name, ['GET']))
            legacy, bad_old = root/'legacy.json', root/'bad_old.json'
            legacy_bytes = canonical({k: v for k, v in rec.items() if k != 'evidence'})
            legacy.write_bytes(legacy_bytes); bad_old.write_bytes(canonical({**rec, 'sha256': '0' * 64}))
            self._cli(rem2, 'reconcile', '--repo', rem2.repo, '--issue', 42, '--actor', rem2.actor, '--event-id', 'E1', '--out', root/'leg_out', '--receipt', legacy, '--inbox', inbox)
            self.assertEqual((legacy.read_bytes(), any(legacy.with_name(legacy.name + '.evidence').iterdir())), (legacy_bytes, True))
            self._cli(rem2, 'post', '--repo', rem2.repo, '--issue', 42, '--actor', rem2.actor, '--envelope', a_env, '--receipt', bad_old, success=False, regex='previous receipt differs')
            ok = subprocess.CompletedProcess(['gh'], 0, b'[]', b'')
            for i, (rc, out) in enumerate(((1, b'{"id":1}'), (0, b''), (0, b'{bad'))):
                bad_r = root / f'fail_{i}.json'
                with mock.patch.object(ban_giao.subprocess, 'run', side_effect=[ok, ok, subprocess.CompletedProcess(['gh'], rc, out, b'')]), mock.patch.object(sys, 'argv', ['ban_giao.py', 'post', '--repo', rem2.repo, '--issue', '42', '--actor', rem2.actor, '--envelope', str(a_env), '--receipt', str(bad_r)]), self.assertRaisesRegex(HandoffError, '^delivery_unknown'):
                    ban_giao.main()
                self.assertFalse(bad_r.exists())

    def test_a6_failed_readback_and_new_guards(self):
        with tempfile.TemporaryDirectory() as name:
            root, rem = Path(name), Comments()
            env, rcpt = root/'env', root/'rcpt.json'
            env.write_bytes(self.wire.encode())
            def fail_get(path, *, data=None, method=None):
                if data is None and '?' not in path:
                    raise HandoffError('delivery_unknown: gh api rc=1')
                return rem.api(path, data=data, method=method)
            post_args = ('post', '--repo', rem.repo, '--issue', 42, '--actor', rem.actor, '--envelope', env, '--receipt', rcpt)
            self._cli(mock.Mock(api=fail_get), *post_args, success=False, regex='gh api rc=1')
            ev_dir = rcpt.with_name(rcpt.name + '.evidence')
            before = {p: p.read_bytes() for p in ev_dir.iterdir()}
            attempts = [json.loads(b) for b in before.values() if 'responses' in json.loads(b)]
            self.assertEqual((rcpt.exists(), rem.posts, len(before), len(attempts)), (False, 1, 2, 1))
            rs = attempts[0]['responses']
            self.assertEqual([x['method'] for x in rs], ['POST'])
            raw_sha = rs[0]['sha256']
            raw_bytes = (ev_dir / raw_sha).read_bytes()
            self.assertEqual((digest(raw_bytes), json.loads(raw_bytes)['id']), (raw_sha, 1))
            rec = self._cli(rem, *post_args)
            self.assertEqual((rec['id'], rem.posts, rcpt.exists()), (1, 1, True))
            self.assertEqual({p: p.read_bytes() for p in before}, before)
            self.remote.post(self.wire)
            with self.assertRaisesRegex(HandoffError, 'invalid GitHub object ID'):
                self.target.reconcile('E1', known=True, store=root/'st')
            self.remote.rows[1] = {**self.remote.rows[1], 'id': True}
            with self.assertRaisesRegex(HandoffError, 'delivery_unknown: invalid comment ID'):
                self.target.scan('E1')
            for rc, out, msg in ((1, b'{"id":1}', 'gh api rc=1'), (0, b'', 'empty gh api response'), (0, b'{bad', 'invalid JSON response')):
                with self.subTest(gh_api=(rc, out)), mock.patch.object(ban_giao.subprocess, 'run', return_value=subprocess.CompletedProcess(['gh'], rc, out, b'')), self.assertRaisesRegex(HandoffError, msg):
                    ban_giao.gh_api('repos/x')


if __name__ == '__main__':
    unittest.main(verbosity=2)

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
            rcpt, inbox, env_sha = root/'ok'/'rcpt.json', root/'in', digest(self.wire.encode()); rcpt.parent.mkdir()
            for bad_rcpt in (b'{"id":true}', b'{}'):
                rcpt.write_bytes(bad_rcpt)
                self._cli(rem, 'post', '--repo', rem.repo, '--issue', 42, '--actor', rem.actor, '--envelope', a_env, '--receipt', rcpt, success=False, regex='invalid receipt')
                self._cli(rem, 'reconcile', '--repo', rem.repo, '--issue', 42, '--actor', rem.actor, '--event-id', 'E1', '--out', root/'o', '--receipt', rcpt, '--inbox', inbox, success=False, regex='invalid receipt')
            rcpt.unlink()
            rem2 = Comments()
            post_args = ('post', '--repo', rem2.repo, '--issue', 42, '--actor', rem2.actor, '--envelope', a_env, '--receipt', rcpt)
            rec = self._cli(rem2, *post_args)
            ev_dir = ban_giao.delivery_dir(rcpt, env_sha); self.assertTrue((ev_dir / rec['evidence']).is_file())
            probe = ('import hashlib, json, pathlib, sys\np, d = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); r = json.loads(p.read_bytes())\n'
                     'eb = (d / r["evidence"]).read_bytes(); assert hashlib.sha256(eb).hexdigest() == r["evidence"]\n'
                     'rs = json.loads(eb); assert [x["method"] for x in rs] == ["POST", "GET"]\n'
                     'for x in rs:\n assert x["value"] is None and x["rc"] == 0 and x["at"].endswith("Z") and json.loads(x["raw"])["id"] == r["id"]\n')
            subprocess.run([sys.executable, '-c', probe, str(rcpt), str(ev_dir)], check=True)
            before_bytes, before_files = rcpt.read_bytes(), set(ev_dir.iterdir())
            self.assertEqual((self._cli(rem2, *post_args), rcpt.read_bytes(), rem2.posts), (rec, before_bytes, 1))
            added = list(set(ev_dir.iterdir()) - before_files); self.assertEqual(len(added), 1)
            self.assertEqual((digest(added[0].read_bytes()), [x['method'] for x in json.loads(added[0].read_bytes())]), (added[0].name, ['GET']))
            legacy, bad_old = root/'leg'/'legacy.json', root/'bad'/'bad_old.json'; legacy.parent.mkdir(); bad_old.parent.mkdir()
            legacy_bytes = canonical({k: v for k, v in rec.items() if k != 'evidence'})
            legacy.write_bytes(legacy_bytes); bad_old.write_bytes(canonical({**json.loads(legacy_bytes), 'sha256': '0' * 64}))
            self._cli(rem2, 'reconcile', '--repo', rem2.repo, '--issue', 42, '--actor', rem2.actor, '--event-id', 'E1', '--out', root/'leg_out', '--receipt', legacy, '--inbox', inbox)
            leg_dir = ban_giao.delivery_dir(legacy, env_sha)
            self.assertEqual((leg_dir.is_dir() and any(leg_dir.iterdir()), legacy.read_bytes()), (True, legacy_bytes))
            self._cli(rem2, 'post', '--repo', rem2.repo, '--issue', 42, '--actor', rem2.actor, '--envelope', a_env, '--receipt', bad_old, success=False, regex='previous receipt differs')
            ok = subprocess.CompletedProcess(['gh'], 0, b'[]', b'')
            for i, (rc, out) in enumerate(((1, b'{"id":1}'), (0, b''), (0, b'{bad'))):
                bad_r = root / f'fail_{i}' / 'r.json'
                with mock.patch.object(ban_giao.subprocess, 'run', side_effect=[ok, ok, subprocess.CompletedProcess(['gh'], rc, out, b'')]), mock.patch.object(sys, 'argv', ['ban_giao.py', 'post', '--repo', rem2.repo, '--issue', '42', '--actor', rem2.actor, '--envelope', str(a_env), '--receipt', str(bad_r)]), self.assertRaisesRegex(HandoffError, '^delivery_unknown'):
                    ban_giao.main()
                self.assertFalse(bad_r.exists())

    def test_a6_failed_readback_and_new_guards(self):
        with tempfile.TemporaryDirectory() as name:
            root, rem = Path(name), Comments()
            env, rcpt = root/'env', root/'r'/'rcpt.json'
            env.write_bytes(self.wire.encode())
            def fail_get(path, *, data=None, method=None):
                if data is None and '?' not in path:
                    raise HandoffError('delivery_unknown: gh api rc=1')
                return rem.api(path, data=data, method=method)
            post_args = ('post', '--repo', rem.repo, '--issue', 42, '--actor', rem.actor, '--envelope', env, '--receipt', rcpt)
            self._cli(mock.Mock(api=fail_get), *post_args, success=False, regex='gh api rc=1')
            ev_dir = ban_giao.delivery_dir(rcpt, digest(self.wire.encode())); self.assertTrue(ev_dir.is_dir())
            before, sent_p = {p: p.read_bytes() for p in ev_dir.iterdir()}, ev_dir / 'sent'
            ev_files = [p for p in before if p != sent_p]
            self.assertEqual((rcpt.exists(), rem.posts, len(before), len(ev_files), sent_p in before), (False, 1, 2, 1, True))
            self.assertEqual(before[sent_p], self.wire.encode())
            ev_p = ev_files[0]; rs = json.loads(before[ev_p])
            self.assertEqual((digest(before[ev_p]), [x['method'] for x in rs], json.loads(rs[0]['raw'])['id']), (ev_p.name, ['POST'], 1))
            rec = self._cli(rem, *post_args)
            self.assertEqual((rec['id'], rem.posts, rcpt.exists()), (1, 1, True))
            self.assertEqual({p: p.read_bytes() for p in before}, before)
            self.remote.post(self.wire)
            calls = []
            with self.assertRaisesRegex(HandoffError, 'invalid GitHub object ID'):
                Issue(self.remote.repo, self.remote.issue, [self.remote.actor], lambda *a, **kw: calls.append(a)).fetch(True)
            self.assertEqual(calls, [])
            with self.assertRaisesRegex(HandoffError, 'invalid GitHub object ID'):
                self.target.reconcile('E1', known=True, store=root/'st')
            self.remote.rows[1] = {**self.remote.rows[1], 'id': True}
            with self.assertRaisesRegex(HandoffError, 'delivery_unknown: invalid comment ID'):
                self.target.scan('E1')
            for rc, out, msg in ((1, b'{"id":1}', 'gh api rc=1'), (0, b'', 'empty gh api response'), (0, b'{bad', 'invalid JSON response'), (0, '{"id":1}'.encode('utf-16'), 'invalid JSON response')):
                with self.subTest(gh_api=(rc, out)), mock.patch.object(ban_giao.subprocess, 'run', return_value=subprocess.CompletedProcess(['gh'], rc, out, b'')), self.assertRaisesRegex(HandoffError, msg):
                    ban_giao.gh_api('repos/x')

    def test_a7_retry_never_posts_twice(self):
        with tempfile.TemporaryDirectory() as name:
            root, env_sha = Path(name), digest(self.wire.encode())
            env_a, env_b = root/'env_a', root/'env_b'
            env_a.write_bytes(self.wire.encode()); env_b.write_bytes(pack({**self.header, 'event_id': 'E2'}, 'second\n').encode())
            pargs = lambda r, e, rc: ('post', '--repo', r.repo, '--issue', 42, '--actor', r.actor, '--envelope', e, '--receipt', rc)
            not_vis = 'earlier POST not visible.*check it.*new directory'
            def make_remote(rcpt, *, get_err=None, post_timeout=False):
                rem, sent_p = Comments(), ban_giao.delivery_dir(rcpt, env_sha) / 'sent'
                st = {'fail_get': get_err, 'timeout': post_timeout, 'hide': 0, 'sent_at_post': []}
                def api(path, *, data=None, method=None):
                    if data is not None:
                        st['sent_at_post'].append(sent_p.is_file() and sent_p.read_bytes() == self.wire.encode())
                        resp = rem.api(path, data=data, method=method)
                        if st['timeout']: raise subprocess.TimeoutExpired(['gh'], 60)
                        return resp
                    if '?' in path and st['hide'] > 0:
                        st['hide'] -= 1; return rem._resp('GET', path, [])
                    if '?' not in path and st['fail_get']: raise HandoffError(st['fail_get'])
                    return rem.api(path, method=method)
                return rem, mock.Mock(api=api), st
            cases = (('rc', 'r.json', 'r.json', 'delivery_unknown: gh api rc=1', False), ('empty', 'r.json', 'r.json', 'delivery_unknown: empty gh api response', False),
                     ('json', 'r.json', 'r.json', 'delivery_unknown: invalid JSON response: bad', False), ('to', 'r.json', 'r.json', None, True),
                     ('case_get', 'r.json', 'R.json', 'delivery_unknown: gh api rc=1', False), ('case_to', 'r.json', 'R.json', None, True))
            for tag, n1, n2, msg, to in cases:
                with self.subTest(retry=tag):
                    rc1, rc2 = root / f'a_{tag}' / n1, root / f'a_{tag}' / n2; rem, fake, st = make_remote(rc1, get_err=msg, post_timeout=to)
                    if to:
                        with mock.patch.object(ban_giao, 'gh_api', fake.api), mock.patch.object(sys, 'argv', ['ban_giao.py', *map(str, pargs(rem, env_a, rc1))]), self.assertRaises(subprocess.TimeoutExpired):
                            ban_giao.main()
                    else:
                        self._cli(fake, *pargs(rem, env_a, rc1), success=False, regex=msg)
                    st['fail_get'], st['timeout'], st['hide'] = None, False, 2
                    self._cli(fake, *pargs(rem, env_a, rc2), success=False, regex=not_vis)
                    self.assertEqual((self._cli(fake, *pargs(rem, env_a, rc2))['id'], rem.posts, st['sent_at_post'], self._cli(fake, *pargs(rem, env_a, rc1))['id'], rem.posts), (1, 1, [True], 1, 1))
            rcpt_c = root/'c'/'c.json'; rem_c, fake_c, _ = make_remote(rcpt_c, get_err='delivery_unknown: gh api rc=1')
            self._cli(fake_c, *pargs(rem_c, env_a, rcpt_c), success=False, regex='gh api rc=1')
            self.assertEqual((self._cli(rem_c, *pargs(rem_c, env_b, rcpt_c))['event_id'], rem_c.posts, rcpt_c.exists()), ('E2', 2, True))
            real_freeze = ban_giao.freeze
            for tag, n1, n2 in (('same', 'r.json', 'r.json'), ('case', 'r.json', 'R.json')):
                with self.subTest(race=tag):
                    rcpt_r, rcpt_r2, rem_r = root/f'race_{tag}'/n1, root/f'race_{tag}'/n2, Comments(); other = ban_giao.delivery_dir(rcpt_r2, env_sha) / 'sent'
                    with mock.patch.object(ban_giao, 'freeze', side_effect=lambda p, d, o=other: (real_freeze(o, d), real_freeze(p, d))[1] if Path(p).name == 'sent' else real_freeze(p, d)):
                        self._cli(rem_r, *pargs(rem_r, env_a, rcpt_r), success=False, regex=not_vis)
                    self.assertEqual(rem_r.posts, 0)

    def test_a8_receipt_and_evidence_guards(self):
        with tempfile.TemporaryDirectory() as name:
            root, env, calls, repo, env_sha = Path(name), Path(name)/'env', [], self.remote.repo, digest(self.wire.encode())
            env.write_bytes(self.wire.encode())
            def spy_api(path, *, data=None, method=None): calls.append(path); raise HandoffError('unexpected API call')
            spy = mock.Mock(api=spy_api)
            pargs = lambda r, rc, e=env: ('post', '--repo', r.repo, '--issue', 42, '--actor', r.actor, '--envelope', e, '--receipt', rc)
            rargs = lambda r, rc, o, i, ev='E1': ('reconcile', '--repo', r.repo, '--issue', 42, '--actor', r.actor, '--event-id', ev, '--out', o, '--receipt', rc, '--inbox', i)
            rem_d, rcpt_d = Comments(), root/'d'/'d.json'; post_d, rec_d_args = pargs(rem_d, rcpt_d), rargs(rem_d, rcpt_d, root/'out_d', root/'in_d')
            rec_d, ev_d = self._cli(rem_d, *post_d), ban_giao.delivery_dir(rcpt_d, env_sha); ev_p = ev_d / rec_d['evidence']; self.assertTrue(ev_p.is_file())
            rcpt_raw, ev_raw = rcpt_d.read_bytes(), ev_p.read_bytes()
            ev_rows, leg_d = json.loads(ev_raw), {k: v for k, v in rec_d.items() if k != 'evidence'}
            rcpt_muts = (('null', lambda d: b'null', 'not an object'), ('missing', lambda d: b'{"id":1}', 'event_id'),
                         ('empty_url', lambda d: canonical({**d, 'url': ''}), {'ev': 'fields differ', 'legacy': 'wrong comment URL'}),
                         ('issue_nan', lambda d: canonical(d).replace(b'"issue":42', b'"issue":NaN'), 'invalid JSON constant'),
                         ('issue_float', lambda d: canonical({**d, 'issue': 42.0}), 'fields differ'),
                         ('id_bool', lambda d: canonical({**d, 'id': True}), {'ev': 'fields differ', 'legacy': 'wrong Issue or object'}),
                         ('bad_actor', lambda d: canonical({**d, 'actor': 'stranger'}), {'ev': 'fields differ', 'legacy': 'bad receipt field'}),
                         ('extra_key', lambda d: canonical({**d, 'extra': 1}), 'fields differ'))
            leg_muts = (('bad_to', lambda d: canonical({**d, 'to': 'boss'}), 'invalid role, work or event'),
                        ('sha_short', lambda d: canonical({**d, 'sha256': 'x'}), 'bad receipt field'),
                        ('sha_int', lambda d: canonical({**d, 'sha256': 5}), 'bad receipt field'))
            for mode, base_obj, muts in (('ev', rec_d, rcpt_muts), ('legacy', leg_d, rcpt_muts + leg_muts)):
                for kind, fn, rx in muts:
                    regex = rx[mode] if isinstance(rx, dict) else rx
                    with self.subTest(rcpt=f'{mode}:{kind}'):
                        out_x, in_x = root/f'ro_{mode}_{kind}', root/f'ri_{mode}_{kind}'
                        try:
                            calls.clear(); rcpt_d.write_bytes(fn(base_obj))
                            self._cli(spy, *post_d, success=False, regex=regex); self._cli(spy, *rargs(rem_d, rcpt_d, out_x, in_x), success=False, regex=regex)
                            self.assertEqual((calls, out_x.exists(), in_x.exists()), ([], False, False))
                        finally:
                            rcpt_d.write_bytes(rcpt_raw)
            try:
                calls.clear(); out_s, in_s = root/'out_s', root/'in_s'; rcpt_d.write_bytes(canonical({**leg_d, 'sha256': '0' * 64}))
                self._cli(spy, *post_d, success=False, regex='previous receipt differs'); self.assertEqual(calls, [])
                self._cli(rem_d, *rargs(rem_d, rcpt_d, out_s, in_s), success=False, regex='previous receipt differs')
                self.assertEqual((out_s.exists(), in_s.exists()), (False, False))
            finally:
                rcpt_d.write_bytes(rcpt_raw)
            env2 = root/'env2'; env2.write_bytes(pack({**self.header, 'event_id': 'E2'}, 'other\n').encode())
            calls.clear(); out_m, in_m = root/'out_m', root/'in_m'
            self._cli(spy, *pargs(rem_d, rcpt_d, env2), success=False, regex='previous receipt differs')
            self._cli(spy, *rargs(rem_d, rcpt_d, out_m, in_m, 'E2'), success=False, regex='previous receipt differs')
            self.assertEqual((calls, out_m.exists(), in_m.exists()), ([], False, False))
            def forge(fn): raw = fn(copy.deepcopy(ev_rows)); s = digest(raw); (ev_d / s).write_bytes(raw); rcpt_d.write_bytes(canonical({**rec_d, 'evidence': s}))
            ev_cases = (('only_post', 'incomplete responses', lambda: forge(lambda rs: canonical(rs[:1]))), ('empty_list', 'incomplete responses', lambda: forge(lambda rs: b'[]')),
                        ('rc_str', 'bad metadata', lambda: forge(lambda rs: canonical([{**rs[0], 'rc': '0'}, rs[1]]))), ('rc_false', 'bad metadata', lambda: forge(lambda rs: canonical([{**rs[0], 'rc': False}, rs[1]]))),
                        ('rc_nan', 'invalid JSON constant', lambda: forge(lambda rs: canonical(rs).replace(b'"rc":0', b'"rc":NaN', 1))), ('method_true', 'incomplete responses', lambda: forge(lambda rs: canonical([{**rs[0], 'method': True}, rs[1]]))),
                        ('bad_ep', 'incomplete responses', lambda: forge(lambda rs: canonical([rs[0], {**rs[1], 'endpoint': 'repos/x/y/comments/1'}]))), ('empty_get', 'invalid receipt or evidence', lambda: forge(lambda rs: canonical([rs[0], {**rs[1], 'raw': ''}]))),
                        ('extra_k', 'unexpected keyword', lambda: forge(lambda rs: canonical([{**rs[0], 'x': 1}, rs[1]]))), ('val_nonnull', 'bad encoding', lambda: forge(lambda rs: canonical([{**rs[0], 'value': 1}, rs[1]]))),
                        ('bad_at', 'Invalid isoformat', lambda: forge(lambda rs: canonical([{**rs[0], 'at': 'not-a-time'}, rs[1]]))), ('lead_space', 'bad encoding', lambda: forge(lambda rs: b' ' + ev_raw)),
                        ('not_json', 'invalid receipt or evidence', lambda: forge(lambda rs: b'not json')), ('deleted', 'invalid receipt or evidence', ev_p.unlink),
                        ('post_repo', 'wrong Issue or object', lambda: forge(lambda rs: canonical([{**rs[0], 'raw': canonical({**json.loads(rs[0]['raw']), 'issue_url': 'https://api.github.com/repos/other/repo/issues/42'}).decode()}, rs[1]]))),
                        ('tampered', 'digest differs', lambda: ev_p.write_bytes(b' ' + ev_raw)), ('null_ev', 'bad evidence reference', lambda: rcpt_d.write_bytes(canonical({**rec_d, 'evidence': None}))),
                        ('rc_one', 'bad metadata', lambda: forge(lambda rs: canonical([{**rs[0], 'rc': 1}, rs[1]]))), ('rc2_str', 'bad metadata', lambda: forge(lambda rs: canonical([rs[0], {**rs[1], 'rc': '0'}]))),
                        ('at2_bad', 'Invalid isoformat', lambda: forge(lambda rs: canonical([rs[0], {**rs[1], 'at': 'not-a-time'}]))), ('at_int', 'bad metadata', lambda: forge(lambda rs: canonical([{**rs[0], 'at': 5}, rs[1]]))),
                        ('get_edited', 'conflict: edited fact', lambda: forge(lambda rs: canonical([rs[0], {**rs[1], 'raw': canonical({**json.loads(rs[1]['raw']), 'updated_at': 'later'}).decode()}]))),
                        ('get_actor', 'unauthorized GitHub actor', lambda: forge(lambda rs: canonical([rs[0], {**rs[1], 'raw': canonical({**json.loads(rs[1]['raw']), 'user': {'login': 'stranger'}}).decode()}]))))
            for kind, regex, break_fn in ev_cases:
                with self.subTest(corrupt=kind):
                    out_x, in_x = root/f'eo_{kind}', root/f'ei_{kind}'
                    try:
                        calls.clear(); break_fn()
                        self._cli(spy, *post_d, success=False, regex=regex); self._cli(spy, *rargs(rem_d, rcpt_d, out_x, in_x), success=False, regex=regex)
                        self.assertEqual((calls, out_x.exists(), in_x.exists()), ([], False, False))
                    finally:
                        rcpt_d.write_bytes(rcpt_raw); ev_p.write_bytes(ev_raw)
            self.assertEqual((self._cli(rem_d, *post_d), self._cli(rem_d, *rec_d_args)), (rec_d, rec_d))
            bad_posts = [('html_url', u, 'wrong comment URL') for u in ('', 'https://github.com/other/repo/issues/42#issuecomment-1',
                         f'https://github.com/{repo}/issues/99#issuecomment-1', f'https://github.com/{repo}/issues/42#issuecomment-99')] + [
                         ('issue_url', 'https://api.github.com/repos/other/repo/issues/42', 'wrong Issue or object')]
            for i, (key, val, regex) in enumerate(bad_posts):
                with self.subTest(bad_post=i):
                    rem, rcpt, bad = Comments(), root / f'u_{i}' / 'r.json', []
                    uapi = lambda path, *, data=None, method=None, r=rem, k=key, v=val, b=bad: (lambda resp: resp if data is None else (b.append(canonical({**resp.value, k: v})) or r._resp('POST', path, {**resp.value, k: v})))(r.api(path, data=data, method=method))
                    self._cli(mock.Mock(api=uapi), *pargs(rem, rcpt), success=False, regex=regex)
                    udir = ban_giao.delivery_dir(rcpt, env_sha); self.assertTrue(udir.is_dir()); uev = [p for p in udir.iterdir() if p.name != 'sent']
                    self.assertEqual((rcpt.exists(), len(uev)), (False, 1)); self.assertEqual(json.loads(uev[0].read_bytes())[0]['raw'].encode(), bad[0])
            rem_p, rcpt_p = Comments(), root/'u_pull'/'r.json'
            self.assertEqual(self._cli(mock.Mock(api=lambda path, *, data=None, method=None: rem_p._resp('POST', path, {**rem_p.api(path, data=data, method=method).value, 'html_url': f'https://github.com/{repo}/pull/42#issuecomment-1'}) if data is not None else rem_p.api(path, method=method)), *pargs(rem_p, rcpt_p))['id'], 1)
            rem_t, rcpt_t = Comments(), root/'id_true'/'r.json'
            self._cli(mock.Mock(api=lambda path, *, data=None, method=None: rem_t._resp('POST', path, {'id': True}) if data is not None else rem_t.api(path, method=method)), *pargs(rem_t, rcpt_t), success=False, regex='invalid comment ID')
            tdir = ban_giao.delivery_dir(rcpt_t, env_sha); self.assertTrue(tdir.is_dir()); tev = [p for p in tdir.iterdir() if p.name != 'sent']
            self.assertEqual((rcpt_t.exists(), len(tev)), (False, 1)); self.assertEqual(json.loads(tev[0].read_bytes())[0]['raw'].encode(), canonical({'id': True}))
            raw_crlf = b'{\r\n  "id": 1\r\n}\r\n'
            with mock.patch.object(ban_giao.subprocess, 'run', return_value=subprocess.CompletedProcess(['gh'], 0, raw_crlf, b'')):
                self.assertEqual((ban_giao.gh_api('repos/x').raw, ban_giao.gh_api('repos/x').value), (raw_crlf, {'id': 1}))
            rem_e, rcpt_e = Comments(), root/'raw'/'r.json'
            raw_api = lambda path, *, data=None, method=None: (lambda r: ban_giao.Response(r.method, r.endpoint, r.value, b' ' + r.raw + b'\r\n', 0, r.at))(rem_e.api(path, data=data, method=method))
            rec_e = self._cli(mock.Mock(api=raw_api), *pargs(rem_e, rcpt_e)); ev_ep = ban_giao.delivery_dir(rcpt_e, env_sha) / rec_e['evidence']; self.assertTrue(ev_ep.is_file())
            saved_list = [x['raw'].encode() for x in json.loads(ev_ep.read_bytes())]
            self.assertEqual(saved_list, [b' ' + canonical(json.loads(b)) + b'\r\n' for b in saved_list])
            with mock.patch.object(ban_giao.subprocess, 'run', return_value=subprocess.CompletedProcess(['gh'], 0, b'{"id":NaN}', b'')), self.assertRaisesRegex(HandoffError, 'invalid JSON response'):
                ban_giao.gh_api('repos/x')
            s = str(root.resolve()); base = Path('\\\\?\\' + s) if os.name == 'nt' and not s.startswith('\\\\?\\') else Path(s)
            for n in (247, 255):
                with self.subTest(long_receipt=n):
                    rem_g, rcpt_g = Comments(), base / f'l_{n}' / ('r' * (n - 5) + '.json'); rec_g = self._cli(rem_g, *pargs(rem_g, rcpt_g))
                    self.assertTrue(len(rcpt_g.name) == n and rcpt_g.is_file() and (ban_giao.delivery_dir(rcpt_g, env_sha) / rec_g['evidence']).is_file())


if __name__ == '__main__':
    unittest.main(verbosity=2)

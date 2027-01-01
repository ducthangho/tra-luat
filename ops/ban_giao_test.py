"""Transport regression tests with exact Issue readback and loss after POST."""
import copy
from datetime import datetime, timezone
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
        self.posts, self.bodies = 0, []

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
            self.bodies.append(data['body'])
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
        self.remote, self.started = Comments(), datetime.now(timezone.utc)
        self.target = Issue(self.remote.repo, self.remote.issue, [self.remote.actor], self.remote.api)
        self.header = {'repo': self.remote.repo, 'issue': 42, 'to': 'dispatcher', 'work_id': 'W', 'event_id': 'E1'}
        self.wire = pack(self.header, 'Bàn giao <W>\r\nco\u0308dex\n\n')

    def _run(self, root, *args, success=True):
        res = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], cwd=root, capture_output=True)
        self.assertEqual(res.returncode == 0, success, res.stderr)
        return json.loads(res.stdout) if success else None

    def _cli(self, remote, *args, success=True, regex=None, kind=HandoffError):
        with mock.patch.object(ban_giao, 'gh_api', remote.api), mock.patch.object(sys, 'argv', ['ban_giao.py', *map(str, args)]):
            if not success:
                return self._refuses(regex or '^conflict', ban_giao.main, kind)
            try:
                return ban_giao.main()
            except Exception as exc:
                self.fail(f'CLI refused a valid request: {exc!r}')

    def _refuses(self, regex, call, kind=HandoffError):
        try:
            call()
        except Exception as exc:
            self.assertIsInstance(exc, kind, f'wrong refusal: {exc!r}')
            self.assertRegex(str(exc), regex)
        else:
            self.fail(f'accepted, expected refusal: {regex}')

    def _recent(self, at):
        self.assertRegex(at, r'^\d{4}-.*Z$')
        self.assertTrue(self.started <= datetime.fromisoformat(at[:-1] + '+00:00') <= datetime.now(timezone.utc), at)

    def _claims(self, folder):
        return sorted(p.read_bytes().decode() for p in Path(folder).glob('*.delivery/sent'))

    def _attempts(self, rcpt, count):
        ev_dir = ban_giao.delivery_dir(rcpt, digest(self.wire.encode()))
        self.assertTrue(ev_dir.is_dir())
        rows = []
        for p in sorted(ev_dir.iterdir()):
            if p.name == 'sent':
                continue
            raw = p.read_bytes()
            self.assertEqual(p.name, digest(raw))
            rows.append(json.loads(raw))
        self.assertEqual(len(rows), count, 'wrong number of attempt records')
        return rows

    def _hide_listings(self, remote, count):
        left = [count]
        def api(path, *, data=None, method=None):
            if data is None and '?' in path and left[0] > 0:
                left[0] -= 1
                return remote._resp('GET', path, [])
            return remote.api(path, data=data, method=method)
        return mock.Mock(api=api)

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
        self._refuses('wrong delivery address', lambda: self.target.post(pack({**self.header, 'issue': 43}, 'x\n')))
        self.assertEqual(self.remote.posts, 0)
        self.assertEqual(self.target.post(self.wire)['id'], 1)
        for bad in ({'id': None}, {'id': True}, {'id': '1'}, {'id': 0}, {}, ['not-dict'], None):
            rem = Comments()
            api = lambda p, data=None, method=None, r=rem, b=bad: r._resp('POST', p, b) if data is not None else r.api(p, method=method)
            with self.subTest(bad_post=bad):
                self._refuses('^delivery_unknown: invalid comment ID', lambda: Issue(rem.repo, rem.issue, [rem.actor], api).post(self.wire))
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
            rem2, rcpt, env_sha = Comments(), root/'ok'/'rcpt.json', digest(self.wire.encode())
            seen = []
            def raw(path, *, data=None, method=None):
                resp = rem2.api(path, data=data, method=method)
                resp = resp._replace(raw=b' ' * (len(seen) + 1) + resp.raw + b'\r\n', at=f'T{len(seen)}')
                seen.append({**resp._asdict(), 'value': None, 'raw': resp.raw.decode()})
                return resp
            raw_api, single = mock.Mock(api=raw), lambda: [x for x in seen if '?' not in x['endpoint']]
            post_args = ('post', '--repo', rem2.repo, '--issue', 42, '--actor', rem2.actor, '--envelope', a_env, '--receipt', rcpt)
            rec = self._cli(raw_api, *post_args)
            self.assertNotIn('evidence', rec)
            self.assertEqual(rcpt.read_bytes(), canonical(rec))
            ev_dir = ban_giao.delivery_dir(rcpt, env_sha)
            rows = self._attempts(rcpt, 2)
            pre, done = [r for r in rows if r['fact'] is None], [r for r in rows if r['fact'] is not None]
            self.assertEqual((len(pre), [r['fact'] for r in done]), (1, [rec]))
            self.assertEqual([(x['method'], x['endpoint']) for x in single()], [(m, f'repos/{rem2.repo}/issues/{e}') for m, e in (('POST', '42/comments'), ('GET', 'comments/1'))])
            self.assertEqual([r['responses'] for r in (*pre, *done)], [single()[:1], single()])
            self.assertEqual(ev_dir, rcpt.parent / (env_sha[:32] + '.delivery'))
            before_bytes, before_files = rcpt.read_bytes(), set(ev_dir.iterdir())
            self.assertEqual((self._cli(raw_api, *post_args), rcpt.read_bytes(), rem2.posts), (rec, before_bytes, 1))
            added = list(set(ev_dir.iterdir()) - before_files)
            self.assertEqual(len(added), 1)
            add_rec = json.loads(added[0].read_bytes())
            self.assertEqual((digest(added[0].read_bytes()), add_rec), (added[0].name, {'fact': rec, 'responses': single()[2:]}))
            r_rec = root/'rec'/'r.json'
            self._cli(raw_api, 'reconcile', '--repo', rem2.repo, '--issue', 42, '--actor', rem2.actor, '--event-id', 'E1', '--out', root/'rec'/'out', '--inbox', root/'rec'/'in', '--receipt', r_rec)
            self.assertEqual((self._attempts(r_rec, 1), self._claims(root/'rec')), ([{'fact': rec, 'responses': single()[3:]}], []))
            next(p for p in before_files if p.name != 'sent').write_bytes(b'corrupted attempt')
            self.assertEqual((self._cli(raw_api, *post_args), rcpt.read_bytes(), rem2.posts), (rec, before_bytes, 1))
            ok = subprocess.CompletedProcess(['gh'], 0, b'[]', b'')
            for i, (rc, out) in enumerate(((1, b'{"id":1}'), (0, b''), (0, b'{bad\r\n'), (0, b'{"id":NaN}'), (0, b'\xff\r\n'), (0, b'{"id":1,"x":"\xff"}'), (0, b'[' * 200000))):
                bad_r = root / f'fail_{i}' / 'r.json'
                with mock.patch.object(ban_giao.subprocess, 'run', side_effect=[ok, ok, subprocess.CompletedProcess(['gh'], rc, out, b''), *[ok] * 4]), mock.patch.object(sys, 'argv', ['ban_giao.py', 'post', '--repo', rem2.repo, '--issue', '42', '--actor', rem2.actor, '--envelope', str(a_env), '--receipt', str(bad_r)]):
                    self._refuses('^delivery_unknown', ban_giao.main)
                self.assertFalse(bad_r.exists())
                kept, = self._attempts(bad_r, 1)
                got, = kept['responses']
                self.assertEqual((kept['fact'], got['method'], got['endpoint'], got['rc']), (None, 'POST', f'repos/{rem2.repo}/issues/42/comments', rc))
                self._recent(got['at'])
                self.assertEqual(bytes.fromhex(got.get('raw_hex', '')) if got['raw'] is None else got['raw'].encode(), out)
                late = Comments(); late.post(self.wire); self.assertEqual(self._claims(bad_r.parent), [self.wire])
                for again in ('r.json', 'R.json', 's.json'):
                    self._cli(self._hide_listings(late, 2), *post_args[:-1], bad_r.parent / again, success=False, regex='earlier delivery not visible')
                self.assertEqual((self._cli(late, *post_args[:-1], bad_r)['id'], late.posts), (1, 0))
            live, sent, live_r = Comments(), [], root / 'live' / 'r.json'
            def run(args, *, input=None, **_):
                resp = live.api(args[2], data=json.loads(input) if input else None); raw = resp.raw + b'\r\n'
                sent.append({**resp._asdict(), 'value': None, 'raw': raw.decode(), 'at': None})
                return subprocess.CompletedProcess(args, 0, raw, b'')
            with mock.patch.object(ban_giao.subprocess, 'run', run):
                self._cli(mock.Mock(api=ban_giao.gh_api), *post_args[:-1], live_r)
            rows = sorted((r['responses'] for r in self._attempts(live_r, 2)), key=len)
            for got in (x for row in rows for x in row):
                self._recent(got['at'])
            self.assertEqual([[{**x, 'at': None} for x in row] for row in rows], [[sent[2]], [sent[2], sent[5]]])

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
            ev_dir = ban_giao.delivery_dir(rcpt, digest(self.wire.encode()))
            before, sent_p = {p: p.read_bytes() for p in ev_dir.iterdir()}, ev_dir / 'sent'
            rows = self._attempts(rcpt, 1)
            self.assertEqual((rcpt.exists(), rem.posts, len(before), len(rows), sent_p in before), (False, 1, 2, 1, True))
            self.assertEqual(before[sent_p], self.wire.encode())
            self.assertEqual((rows[0]['fact'], [x['method'] for x in rows[0]['responses']], json.loads(rows[0]['responses'][0]['raw'])['id']), (None, ['POST'], 1))
            rec = self._cli(rem, *post_args)
            self.assertEqual((rec['id'], rem.posts, rcpt.exists()), (1, 1, True))
            self.assertEqual({p: p.read_bytes() for p in before}, before)
            self.remote.post(self.wire)
            calls = []
            def spy_fetch(path, *, data=None, method=None):
                calls.append(path)
                return self.remote._resp('GET', path, self.remote.rows[1])
            with self.assertRaisesRegex(HandoffError, 'invalid GitHub object ID'):
                Issue(self.remote.repo, self.remote.issue, [self.remote.actor], spy_fetch).fetch(True)
            self.assertEqual(calls, [])
            with self.assertRaisesRegex(HandoffError, 'invalid GitHub object ID'):
                self.target.reconcile('E1', known=True, store=root/'st')
            self.remote.rows[1] = {**self.remote.rows[1], 'id': True}
            with self.assertRaisesRegex(HandoffError, 'delivery_unknown: invalid comment ID'):
                self.target.scan('E1')
            raw_crlf = b'{\r\n  "id": 1\r\n}\r\n'
            with mock.patch.object(ban_giao.subprocess, 'run', return_value=subprocess.CompletedProcess(['gh'], 0, raw_crlf, b'')):
                self.assertEqual((ban_giao.gh_api('repos/x').raw, ban_giao.gh_api('repos/x').value), (raw_crlf, {'id': 1}))
            for rc, out, msg in ((1, b'{"id":1}', 'gh api rc=1'), (0, b'', 'empty gh api response'), (0, b'{bad', 'invalid JSON response'),
                                 (0, b'{"id":NaN}', 'invalid JSON response'), (0, '{"id":1}'.encode('utf-16'), 'invalid JSON response'), (0, b'{"x":"\xff"}', 'invalid JSON response')):
                with self.subTest(gh_api=(rc, out)), mock.patch.object(ban_giao.subprocess, 'run', return_value=subprocess.CompletedProcess(['gh'], rc, out, b'')):
                    self._refuses(msg, lambda: ban_giao.gh_api('repos/x'))

    def test_a7_retry_never_posts_twice(self):
        with tempfile.TemporaryDirectory() as name:
            root, env_sha = Path(name), digest(self.wire.encode())
            env_a, env_b = root/'env_a', root/'env_b'
            env_a.write_bytes(self.wire.encode()); env_b.write_bytes(pack({**self.header, 'event_id': 'E2'}, 'second\n').encode())
            pargs = lambda r, e, rc: ('post', '--repo', r.repo, '--issue', 42, '--actor', r.actor, '--envelope', e, '--receipt', rc)
            rargs = lambda r, rc, o, i: ('reconcile', '--repo', r.repo, '--issue', 42, '--actor', r.actor, '--event-id', 'E1', '--out', o, '--receipt', rc, '--inbox', i)
            not_vis = 'earlier delivery not visible on the Issue; check it before using a --receipt in a new directory$'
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
                    self._cli(fake, *pargs(rem, env_a, rc1), success=False, regex=msg or 'timed out', kind=subprocess.TimeoutExpired if to else HandoffError)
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
            for tag, last in (('noise', 'plain'), ('bad_after', ban_giao.MARKER + '{bad -->\n')):
                rem_n, rcpt_n = Comments(), root / tag / 'r.json'
                for body in (ban_giao.MARKER + '{bad -->\n', ban_giao.MARKER + '[' * 60000 + ' -->\n', *['plain'] * 99): rem_n.post(body, 'stranger')
                def api(path, *, data=None, method=None):
                    resp = rem_n.api(path, data=data, method=method)
                    if data is not None: rem_n.post(last)
                    return resp
                with self.subTest(after_post=tag):
                    self._cli(mock.Mock(api=api), *pargs(rem_n, env_a, rcpt_n), success=tag == 'noise', regex='malformed authorized envelope')
                    self.assertEqual((rem_n.posts, self._claims(rcpt_n.parent)), (1, [self.wire]))
            rem_f, rcpt_f = Comments(), root/'fail_rcpt'/'r.json'
            with mock.patch.object(ban_giao, 'freeze', side_effect=lambda p, d: (_ for _ in ()).throw(OSError('rcpt')) if Path(p) == rcpt_f else real_freeze(p, d)):
                self._cli(rem_f, *pargs(rem_f, env_a, rcpt_f), success=False, regex='rcpt', kind=OSError)
            self._cli(self._hide_listings(rem_f, 2), *pargs(rem_f, env_a, rcpt_f), success=False, regex=not_vis)
            self.assertEqual((rem_f.posts, self._cli(rem_f, *pargs(rem_f, env_a, rcpt_f))['id'], rem_f.posts), (1, 1, 1))
            rem_p, dp = Comments(), root/'fail_persist'; rem_p.post(self.wire); rcpt_p = dp/'r.json'
            with mock.patch.object(ban_giao, 'persist', side_effect=OSError('in')):
                self._cli(rem_p, *rargs(rem_p, rcpt_p, dp/'out', dp/'in'), success=False, regex='in', kind=OSError)
            self.assertEqual((rem_p.posts, self._claims(dp)), (0, []))
            real_save = ban_giao.save_attempt
            for final in (True, False):
                def save_fails(where, responses, fact=None):
                    if (fact is not None) == final: raise HandoffError('attempt not saved')
                    return real_save(where, responses, fact)
                rem_s, rcpt_s = Comments(), root/f'fail_attempt_{final}'/'r.json'
                with mock.patch.object(ban_giao, 'save_attempt', save_fails):
                    self._cli(rem_s, *pargs(rem_s, env_a, rcpt_s), success=False, regex='attempt not saved')
                self._cli(self._hide_listings(rem_s, 2), *pargs(rem_s, env_a, rcpt_s), success=False, regex=not_vis)
                self.assertEqual((rcpt_s.exists(), rem_s.posts), (False, 1))
            for tag in ('post', 'reconcile', 'existing'):
                with self.subTest(rename=tag):
                    dr, rem_n = root / f'ren_{tag}', Comments(); r1, r2 = dr/'r1.json', dr/'r2.json'
                    if tag != 'post': rem_n.post(self.wire)
                    if tag == 'reconcile':
                        self._cli(rem_n, *rargs(rem_n, r1, dr/'out', dr/'in'))
                        self.assertEqual([p.read_bytes() for p in (*dr.glob('out'), *dr.glob('in/*'))], [self.wire.encode()] * 2)
                    else:
                        self._cli(rem_n, *pargs(rem_n, env_a, r1))
                    self.assertEqual(self._claims(dr), rem_n.bodies)
                    for again in (r1, r2)[tag != 'post':]:
                        if tag == 'post':
                            self._cli(self._hide_listings(rem_n, 2), *pargs(rem_n, env_a, again), success=False, regex='previous receipt differs' if again == r1 else not_vis)
                        else:
                            self.assertEqual(self._cli(self._hide_listings(rem_n, 2), *pargs(rem_n, env_a, again))['id'], 2)
                    self.assertEqual((rem_n.bodies, self._claims(dr)), ([self.wire],) * 2)

    def test_a9_only_own_posts_are_claimed(self):
        other, real_persist = pack(self.header, 'other body\n'), ban_giao.persist
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            files = {w: root / f'env{i}' for i, w in enumerate((self.wire, other))}
            for w, path in files.items():
                path.write_bytes(w.encode())
            def args(rem, d, wire=None, rcpt='r.json'):
                head = ('--repo', rem.repo, '--issue', 42, '--actor', rem.actor, '--receipt', d/rcpt)
                return ('post', *head, '--envelope', files[wire]) if wire else ('reconcile', *head, '--event-id', 'E1', '--out', d/'out', '--inbox', d/'in')
            # name, rows on the Issue, envelope posted (None: reconcile), GETs to break, listings to empty, refusal
            cases = (('conflict_after_post', [other], self.wire, (), (1, 2), 'facts disagree'), ('conflict_post', [self.wire, other], self.wire, (), (), 'facts disagree'),
                     ('other_only', [other], self.wire, (), (), 'expected event bytes differ'), ('fetch_fails', [self.wire], self.wire, (3,), (), 'GET failed'),
                     ('second_listing_fails', [self.wire], None, (2,), (), 'GET failed'), ('second_listing_late', [self.wire, other], None, (), (2,), 'Issue changed while reading'),
                     ('first_listing_late', [self.wire, other], None, (), (1,), 'Issue changed while reading'),
                     ('bad_receipt', [self.wire], self.wire, (), (), 'previous receipt differs'), ('inbox_fails', [self.wire], None, (), (), 'disk'),
                     ('malformed_first', ['plain', ban_giao.MARKER + '{bad -->\n', ban_giao.MARKER + '7 -->\n', None, ban_giao.MARKER + '[' * 60000 + ' -->\n', self.wire], None, (), (), 'malformed authorized envelope'),
                     ('next_page_fails', ['plain'] * 99 + [self.wire, 'plain'], None, (2,), (), 'GET failed'), ('on_page_two', ['plain'] * 100 + [self.wire], None, (3,), (), 'GET failed'),
                     *((f'only_in_listing_{k}', [w], self.wire, (), late, 'Issue changed while reading') for k, w, late in
                       ((1, self.wire, (2,)), (2, self.wire, (1,)), (3, other, (1, 2, 4)), (4, other, (1, 2, 3)))))
            for tag, rows, wire, broken, late, regex in cases:
                with self.subTest(case=tag):
                    d, rem, gets, lists = root / tag, Comments(), [0], [0]
                    d.mkdir()
                    for body in rows:
                        rem.post(body)
                    if tag == 'bad_receipt':
                        (d/'r.json').write_bytes(b'null')
                    if tag == 'malformed_first':
                        del rem.rows[1]['user']
                    def api(path, *, data=None, method=None):
                        gets[0] += data is None
                        if data is None and gets[0] in broken:
                            raise HandoffError('GET failed')
                        if data is None and '?' in path:
                            lists[0] += 1
                            if lists[0] in late:
                                return rem._resp('GET', path, [])
                        return rem.api(path, data=data, method=method)
                    with mock.patch.object(ban_giao, 'persist', side_effect=HandoffError('disk') if tag == 'inbox_fails' else real_persist):
                        self._cli(mock.Mock(api=api), *args(rem, d, wire), success=False, regex=regex)
                    self.assertEqual(self._claims(d), rem.bodies)
                    self.assertEqual(rem.bodies, [self.wire] * (tag in ('conflict_after_post', 'only_in_listing_3', 'only_in_listing_4')))
                    if rem.bodies:
                        self._cli(self._hide_listings(rem, 2), *args(rem, d, self.wire, 's.json'), success=False, regex='earlier delivery not visible')
                        self.assertEqual(rem.posts, 1)
            rem, d = Comments(), root / 'stranger'
            rem.post(self.wire, actor='stranger')
            self._cli(rem, *args(rem, d, self.wire), success=False, regex='unauthorized GitHub actor')
            self.assertFalse(d.exists())
            rem.rows[1]['body'] = ban_giao.MARKER + '[' * 60000 + ' -->\n'
            self._cli(rem, *args(rem, d), success=False, regex='no verified Issue fact')
            rem.rows[1] = {**rem.rows[1], 'body': pack({**self.header, 'event_id': 'E9'}, 'x\n'), 'user': {'login': rem.actor}}
            self._cli(rem, *args(rem, d), success=False, regex='no verified Issue fact')
            self.assertFalse(d.exists())

    def test_b2_odd_responses_never_repeat_or_block_a_post(self):
        other = pack(self.header, 'other body\n')
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            for n, w in (('a', self.wire), ('b', other)):
                (root/n).write_bytes(w.encode())
            def run(api, d, rcpt='r.json', env='a', issue=42, repo=self.remote.repo, **kw):
                return self._cli(mock.Mock(api=api), 'post', '--repo', repo, '--issue', issue, '--actor', 'lead', '--actor', self.remote.actor,
                                 '--receipt', d/rcpt, '--envelope', root/env, **kw)
            def patched(rem, listing=None, single=None, posted=None):
                def api(path, *, data=None, method=None):
                    resp = rem.api(path, data=data, method=method)
                    if isinstance(resp.value, list):
                        return resp._replace(value=[{k: v for k, v in {**r, **(listing or {})}.items() if v != 'gone'} for r in resp.value])
                    return resp._replace(value={**resp.value, **((posted if data is not None else single) or {})})
                return api
            # the single GET, not the listing, decides who wrote a comment
            for i, user in enumerate(('gone', None, {}, {'login': 7}, {'login': []}, {'login': 'stranger'})):
                with self.subTest(user=user):
                    rem, d = Comments(), root/f'user_{i}'
                    rem.post(self.wire)
                    self.assertEqual((run(patched(rem, {'user': user}), d)['id'], rem.posts, self._claims(d)), (1, 0, []))
            base = f'{self.remote.repo}/issues/43'
            away = {'issue_url': f'https://api.github.com/repos/{base}', 'html_url': f'https://github.com/{base}#issuecomment-1'}
            for tag, kw, rows, regex in (('edited', {'single': {'updated_at': 'T'}}, [self.wire], 'edited fact'), ('get_body', {'single': {'body': other}}, [self.wire], 'changed during readback'),
                                         ('get_away', {'single': {**away, 'body': other}}, [self.wire], 'wrong Issue or object'), ('post_body', {'posted': {'body': other}}, [], 'posted fact differs'),
                                         ('post_away', {'posted': {**away, 'body': other}}, [], 'wrong Issue or object')):
                with self.subTest(response=tag):
                    rem, d = Comments(), root/tag
                    for body in rows:
                        rem.post(body)
                    run(patched(rem, **kw), d, success=False, regex=regex)
                    self.assertEqual((rem.bodies, self._claims(d)), ([self.wire] * (not rows),) * 2)
                    if not rows:
                        run(self._hide_listings(rem, 2).api, d, 's.json', success=False, regex='earlier delivery not visible')
                        self.assertEqual(rem.posts, 1)
                    # what the odd response showed never stops a correct first delivery
                    clean = Comments()
                    self.assertEqual((run(clean.api, d, 'b.json', 'b')['id'], clean.posts), (1, 1))
            # a comment that really belongs elsewhere is refused here and its envelope is still delivered there
            for i, (repo, issue) in enumerate(((self.remote.repo, 43), ('other/repo', 42))):
                wire, url = pack({**self.header, 'repo': repo, 'issue': issue}, 'x\n'), f'{repo}/issues/{issue}'
                (root/f'far{i}').write_bytes(wire.encode())
                there = {'body': wire, 'issue_url': f'https://api.github.com/repos/{url}', 'html_url': f'https://github.com/{url}#issuecomment-1'}
                for tag, kw, rows, regex in (('listed', {}, [wire], 'wrong envelope address'), ('get', {'single': there}, [self.wire], 'wrong Issue or object'),
                                             ('post', {'posted': there}, [], 'wrong Issue or object')):
                    with self.subTest(elsewhere=(url, tag)):
                        rem, dest, d = Comments(), Comments(repo, issue), root/f'far{i}_{tag}'
                        for body in rows:
                            rem.post(body)
                        run(patched(rem, **kw), d, success=False, regex=regex)
                        self.assertEqual(self._claims(d), rem.bodies)
                        self.assertEqual((run(dest.api, d, 'far.json', f'far{i}', issue, repo)['id'], dest.posts), (1, 1))
            # API order of a fresh delivery
            rem, calls = Comments(), []
            run(lambda e, **kw: (calls.append('POST' if kw.get('data') else 'LIST' if '?' in e else 'GET'), rem.api(e, **kw))[1], root/'order')
            self.assertEqual(calls, ['LIST', 'LIST', 'POST', 'LIST', 'LIST', 'GET'])
            # only comments of the event being sent are compared between the two listings
            rem, d = Comments(), root/'unrelated'
            rem.post(pack({**self.header, 'event_id': 'E2'}, 'x\n'))
            self.assertEqual((run(self._hide_listings(rem, 1).api, d)['id'], rem.posts), (2, 1))

    def test_b1_input_and_process_contract(self):
        good = {'repo': 'o/r', 'issue': 42, 'event_id': 'E', 'to': 'executor', 'work_id': 'W'}
        for key, bad, regex in (('repo', 'o', 'Issue address'), ('repo', 7, 'Issue address'), ('issue', 0, 'Issue address'), ('issue', True, 'Issue address'),
                                ('to', 'owner', 'role, work or event'), ('event_id', '', 'role, work or event'), ('event_id', 'a b', 'role, work or event'),
                                ('work_id', 5, 'role, work or event'), ('extra', 1, 'envelope header')):
            with self.subTest(header=(key, bad)):
                self._refuses('invalid.*' + regex, lambda: pack({**good, key: bad}, 'x'))
        line = pack(good, '').rstrip('\n')
        for wire, regex in ((line, 'marker'), ('x' + line + '\n', 'marker'), (line[:-4] + '\n', 'marker'), (line.replace(':42', ': 42') + '\n', 'encoding'),
                            (ban_giao.MARKER + '[' * 60000 + ' -->\n', 'encoding'), (line + '\n\ud800', 'encoding')):
            with self.subTest(wire=wire[:80]):
                self._refuses('invalid envelope ' + regex, lambda: ban_giao.unpack(wire))
        for conf in (('o', 42, ['a']), (7, 42, ['a']), ('o/r', True, ['a']), ('o/r', 42, [])):
            with self.subTest(conf=conf):
                self._refuses('invalid Issue configuration', lambda: Issue(*conf))
        rem = Comments()
        for bad in ({}, None, 'x'):
            with self.subTest(listing=bad):
                api = lambda path, *, data=None, method=None: rem.api(path, data=data, method=method) if data is not None else rem._resp('GET', path, bad)
                self._refuses('invalid listing', lambda: Issue(rem.repo, rem.issue, [rem.actor], api).post(self.wire))
        self.assertEqual(rem.posts, 0)
        self._refuses('invalid event ID', lambda: self.target.reconcile('a b', store='unused'))
        rows = [('E1', 'dispatcher', 'W'), ('E2', 'executor', 'W'), ('E3', 'dispatcher', 'W2')]
        for event, role, work in rows:
            self.remote.post(pack({**self.header, 'event_id': event, 'to': role, 'work_id': work}, 'x\n'))
        with tempfile.TemporaryDirectory() as name:
            for role, work, want in (('dispatcher', None, ['E1', 'E3']), ('dispatcher', 'W', ['E1']), ('executor', None, ['E2']), ('reviewer', None, [])):
                with self.subTest(inbox=(role, work)):
                    self.assertEqual([f['event_id'] for f in self.target.inbox(role, work, store=Path(name)/'in')], want)
            self._refuses('Issue changed while reading', lambda: Issue(self.remote.repo, 42, [self.remote.actor], self._hide_listings(self.remote, 1).api).inbox('dispatcher', store=Path(name)/'in'))
            # the same event addressed to two roles conflicts, also when only the store or a stranger shows one side
            for i, (actor, stored, regex) in enumerate(((None, False, 'facts disagree'), ('stranger', True, 'unauthorized GitHub actor'), ('stranger', False, None))):
                with self.subTest(two_roles=(actor, stored)):
                    rem2 = Comments(); rem2.post(pack({**self.header, 'issue': 43, 'to': 'executor'}, 'far\n'))
                    rem2.post(pack({**self.header, 'event_id': 'E5', 'to': 'executor'}, 'x\n'), actor)
                    if actor is None: rem2.post(pack({**self.header, 'event_id': 'E5'}, 'x\n'))
                    if stored: ban_giao.persist(Path(name)/str(i), pack({**self.header, 'event_id': 'E5'}, 'x\n'))
                    call = lambda: Issue(rem2.repo, 42, [rem2.actor], rem2.api).inbox('dispatcher', store=Path(name)/str(i))
                    self._refuses(regex, call) if regex else self.assertEqual(call(), [])
            self.assertEqual(canonical({'b': 'ä', 'a': 1}), '{"a":1,"b":"ä"}'.encode())
            done, sizes = subprocess.CompletedProcess(['gh'], 0, b'{}', b''), []
            for data, extra in ((None, []), ({'body': 'ä'}, ['--method', 'POST', '--input', '-'])):
                with self.subTest(gh=data), mock.patch.object(ban_giao.subprocess, 'run', return_value=done) as run:
                    self.assertEqual(ban_giao.gh_api('repos/x', data=data).method, 'POST' if data else 'GET')
                    run.assert_called_once_with(['gh', 'api', 'repos/x', *extra], input=canonical(data) if data else None, capture_output=True, timeout=60)
            real_sync, real_link = os.fsync, os.link
            def link(src, dst):
                self.assertEqual((Path(src).parent, sizes), (Path(dst).parent, [5]))
                return real_link(src, dst)
            with mock.patch.object(os, 'fsync', lambda fd: (sizes.append(os.fstat(fd).st_size), real_sync(fd))), mock.patch.object(os, 'link', link):
                ban_giao.freeze(Path(name)/'d'/'f', b'12345')
            with mock.patch.object(os, 'fsync', side_effect=OSError('disk full')):
                self._refuses('disk full', lambda: ban_giao.freeze(Path(name)/'full'/'f', b'12345'), OSError)
            self.assertEqual(list((Path(name)/'full').iterdir()), [])
            self.assertTrue(os.name != 'posix' or sizes[1] == 5 and len(sizes) > 3)
            self.assertEqual([p.name for p in (Path(name)/'d').iterdir()], ['f'])

    def test_a8_receipt_and_evidence_guards(self):
        self.assertIn('Check the Issue before', ban_giao.__doc__)
        self.assertIn('new directory', ban_giao.__doc__)
        with tempfile.TemporaryDirectory() as name:
            root, env, repo = Path(name), Path(name)/'env', self.remote.repo
            env.write_bytes(self.wire.encode())
            pargs = lambda r, rc, e=env, extra=(): ('post', '--repo', r.repo, '--issue', 42, '--actor', r.actor, *extra, '--envelope', e, '--receipt', rc)
            rargs = lambda r, rc, o, i, ev='E1': ('reconcile', '--repo', r.repo, '--issue', 42, '--actor', r.actor, '--event-id', ev, '--out', o, '--receipt', rc, '--inbox', i)
            rem_d = Comments(); rem_d.post(self.wire)
            rec_d = Issue(rem_d.repo, rem_d.issue, [rem_d.actor], rem_d.api).fetch(1)[1]
            bad_rcpts = (('null', b'null'), ('missing', b'{"id":1}'), ('extra', canonical({**rec_d, 'extra': 1})),
                         ('empty_url', canonical({**rec_d, 'url': ''})), ('issue_nan', canonical(rec_d).replace(b'"issue":42', b'"issue":NaN')),
                         ('issue_float', canonical({**rec_d, 'issue': 42.0})), ('id_bool', canonical({**rec_d, 'id': True})),
                         ('bad_actor', canonical({**rec_d, 'actor': 'stranger'})), ('zero_sha', canonical({**rec_d, 'sha256': '0' * 64})),
                         ('diff_event', canonical({**rec_d, 'event_id': 'E2'})), ('diff_work', canonical({**rec_d, 'work_id': 'W2'})),
                         ('diff_to', canonical({**rec_d, 'to': 'reviewer'})), ('trail_nl', canonical(rec_d) + b'\n'), ('empty', b''))
            for kind, raw in bad_rcpts:
                with self.subTest(bad_rcpt=kind):
                    d = root / f'bad_{kind}'; d.mkdir(); rcpt = d / 'r.json'; rcpt.write_bytes(raw)
                    self._cli(rem_d, *pargs(rem_d, rcpt), success=False, regex='previous receipt differs')
                    self._cli(rem_d, *rargs(rem_d, rcpt, d/'out', d/'in'), success=False, regex='previous receipt differs')
                    self.assertEqual((rem_d.posts, list(d.iterdir())), (0, [rcpt]))
            d_emp = root / 'bad_empty_issue'; d_emp.mkdir(); rcpt_emp = d_emp / 'r.json'; rcpt_emp.write_bytes(canonical(rec_d))
            hide = self._hide_listings(rem_d, 4)
            self._cli(hide, *pargs(rem_d, rcpt_emp), success=False, regex='previous receipt differs')
            self._cli(hide, *rargs(rem_d, rcpt_emp, d_emp/'out', d_emp/'in'), success=False, regex='previous receipt differs')
            self.assertEqual((rem_d.posts, list(d_emp.iterdir())), (0, [rcpt_emp]))
            rem_2 = Comments(); rem_2.post(self.wire); rem_2.post(self.wire)
            log, plain = [], rem_2.api; rem_2.api = lambda path, **kw: (log.append(plain(path, **kw)._replace(at=f'read {len(log)}')), log[-1])[1]
            raw2 = canonical(Issue(rem_2.repo, rem_2.issue, [rem_2.actor], rem_2.api).fetch(2)[1])
            d2 = root / 'dup_r2'; d2.mkdir(); rcpt2 = d2 / 'r.json'; rcpt2.write_bytes(raw2)
            self.assertEqual((self._cli(rem_2, *pargs(rem_2, rcpt2))['id'], rcpt2.read_bytes()), (2, raw2))
            self.assertEqual((self._cli(rem_2, *rargs(rem_2, rcpt2, d2/'out', d2/'in'))['id'], rcpt2.read_bytes()), (2, raw2))
            self.assertEqual((self._cli(rem_2, *pargs(rem_2, root/'dup_p'/'r.json'))['id'],
                              self._cli(rem_2, *rargs(rem_2, root/'dup_r'/'r.json', root/'dup_r'/'out', root/'dup_r'/'in'))['id']), (1, 1))
            for rc, count, oid in ((rcpt2, 2, 2), (root/'dup_p'/'r.json', 1, 1), (root/'dup_r'/'r.json', 1, 1)):
                gets = [(x.method, x.endpoint, x.raw.decode(), x.at) for x in log if x.endpoint.endswith(f'/comments/{oid}')]
                for row in self._attempts(rc, count):
                    self.assertEqual(len(row['responses']), 1)
                    self.assertIn(tuple(row['responses'][0][k] for k in ('method', 'endpoint', 'raw', 'at')), gets, f'evidence is not of comment {oid}')
            other = pack(self.header, 'other body\n'); rem_2.rows[2] = {**rem_2.rows[2], 'body': other}
            for tag, old in (('no_rcpt', None), ('rcpt', canonical(rec_d))):
                with self.subTest(conflict_store=tag):
                    d = root / f'conf_{tag}'; d.mkdir()
                    if old: (d/'r.json').write_bytes(old)
                    self._cli(rem_2, *rargs(rem_2, d/'r.json', d/'out', d/'in'), success=False, regex='authorized Issue facts disagree')
                    self.assertEqual(({p.read_bytes() for p in d.glob('in/*')}, (d/'out').exists()), ({self.wire.encode(), other.encode()}, False))
                    self.assertEqual((rem_2.posts, self._claims(d)), (0, []))
            rem_k = Comments()
            k_api = lambda path, *, data=None, method=None: (rem_k.post(self.wire), rem_k.api(path, data=data, method=method))[1] if data is not None else rem_k.api(path, method=method)
            self.assertEqual(Issue(rem_k.repo, rem_k.issue, [rem_k.actor], k_api).post(self.wire)['id'], 2)
            bad_posts = (('body', {'body': pack({**self.header, 'event_id': 'E2'}, 'other\n')}, 'posted fact differs'),
                         ('actor2', {'user': {'login': 'bot2'}}, 'posted fact differs'),
                         ('stranger', {'user': {'login': 'stranger'}}, 'unauthorized GitHub actor'),
                         ('time', {'created_at': '2026-01-02T00:00:00Z', 'updated_at': '2026-01-02T00:00:00Z'}, 'posted fact differs'),
                         ('time_empty', {'created_at': '', 'updated_at': ''}, 'edited fact'),
                         ('time_bool', {'created_at': True, 'updated_at': True}, 'edited fact'),
                         ('issue_url', {'issue_url': 'https://api.github.com/repos/other/repo/issues/42'}, 'wrong Issue or object'),
                         ('url_empty', {'html_url': ''}, 'wrong comment URL'),
                         ('url_repo', {'html_url': 'https://github.com/other/repo/issues/42#issuecomment-1'}, 'wrong comment URL'),
                         ('url_issue', {'html_url': f'https://github.com/{repo}/issues/99#issuecomment-1'}, 'wrong comment URL'),
                         ('url_id', {'html_url': f'https://github.com/{repo}/issues/42#issuecomment-99'}, 'wrong comment URL'),
                         ('id_true', {'id': True}, 'invalid comment ID'))
            for tag, patch, regex in bad_posts:
                with self.subTest(bad_post=tag):
                    rem, rcpt, bad = Comments(), root / f'u_{tag}' / 'r.json', []
                    uapi = lambda path, *, data=None, method=None, r=rem, pt=patch, b=bad: (lambda resp: resp if data is None else (b.append(canonical({**resp.value, **pt})) or r._resp('POST', path, {**resp.value, **pt})))(r.api(path, data=data, method=method))
                    self._cli(mock.Mock(api=uapi), *pargs(rem, rcpt, extra=('--actor', 'bot2')), success=False, regex=regex)
                    recs = self._attempts(rcpt, 1)
                    self.assertEqual((rcpt.exists(), len(recs), recs[0]['fact'], recs[0]['responses'][0]['raw'].encode()), (False, 1, None, bad[0]))
            rem_p, rcpt_p = Comments(), root/'u_pull'/'r.json'
            self.assertEqual(self._cli(mock.Mock(api=lambda path, *, data=None, method=None: rem_p._resp('POST', path, {**rem_p.api(path, data=data, method=method).value, 'html_url': f'https://github.com/{repo}/pull/42#issuecomment-1'}) if data is not None else rem_p.api(path, method=method)), *pargs(rem_p, rcpt_p))['id'], 1)
            rem_eb = Comments(); rem_eb.post(self.wire)
            rem_eb.rows[1] = {**rem_eb.rows[1], 'created_at': True, 'updated_at': True}
            with self.assertRaisesRegex(HandoffError, 'edited fact'):
                Issue(rem_eb.repo, rem_eb.issue, [rem_eb.actor], rem_eb.api).fetch(1)
            s = str(root.resolve()); long_dir = Path(('\\\\?\\' if os.name == 'nt' else '') + s) / ('d' * 90)
            named = lambda n: root.resolve() / ('r' * (n - len(s) - 1))
            rec_g = self._cli(Comments(), *pargs(self.remote, named(150)))
            self.assertEqual(named(150).read_bytes(), canonical(rec_g))
            long_dir.mkdir(); (long_dir / ('r' * 200)).write_bytes(canonical(rec_g))
            seen = Comments(); seen.post(self.wire); deep = root.resolve() / ('s' * (200 - len(s))); deep.mkdir()
            kept = root.resolve() / f'a..{named(145).name}'; kept.write_bytes(canonical(rec_g)); before = sorted(root.rglob('*')); cwd = os.getcwd(); os.chdir(s)
            try:
                for bad in (Path(s) / ('d' * 90) / ('r' * 200), named(151), Path(named(151).name), root.resolve() / '\U00010400' / ('r' * (147 - len(s))),
                            root.resolve() / ('x/../' * 30) / 'r', Path('\\\\?\\' + s) / 'r', root / 'r?', deep / '..' / kept.name):
                    for args in (pargs(seen, bad), rargs(seen, bad, root / 'g_out', root / 'g_in')):
                        with self.subTest(receipt=str(bad), cmd=args[0]):
                            self._cli(self._hide_listings(seen, 2), *args, success=False, regex='^invalid --receipt')
                self.assertEqual(ban_giao.receipt_path('r'), root.resolve() / 'r')
                if os.name == 'nt':
                    for bad in ('C:..\\r', '.\\C:../r', '\\\\.\\..\\' + s + '\\r', '//./../' + s + '/r', '\\\\..\\share\\r', '\\\\host\\..\\r'):
                        with self.subTest(receipt=bad):
                            self._refuses('^invalid --receipt', lambda: ban_giao.receipt_path(Path(bad)))
                for here, good, bad in ((s, kept.name, None), (deep, kept, Path('..') / kept.name)):
                    os.chdir(here)
                    for rc, why in ((good, '^conflict: previous receipt differs'), (bad, '^invalid --receipt')):
                        for args in (pargs(seen, rc), rargs(seen, rc, root / 'g_out', root / 'g_in')) if rc else ():
                            with self.subTest(cwd=len(str(here)), receipt=str(rc), cmd=args[0]):
                                self._cli(self._hide_listings(seen, 2), *args, success=False, regex=why)
            finally:
                os.chdir(cwd)
            with mock.patch.object(Path, 'read_bytes', side_effect=PermissionError('denied')):
                self._refuses('denied', lambda: ban_giao.read_receipt(root / 'n'), PermissionError)
            self.assertEqual((seen.posts, sorted(root.rglob('*'))), (0, before)); shutil.rmtree(long_dir)


if __name__ == '__main__':
    unittest.main(verbosity=2)

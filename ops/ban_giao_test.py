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

    def api(self, path, *, data=None):
        if data is not None:
            self.posts += 1
            posted = self.post(data['body'])
            if self.drop:
                raise HandoffError('lost ACK after POST')
            return posted
        if '?' in path:
            page = int(path.split('page=')[-1])
            return list(self.rows.values())[100*(page-1):100*page]
        return self.rows[int(path.rsplit('/', 1)[-1])]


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

    def _cli(self, remote, *args, success=True):
        with mock.patch.object(ban_giao, 'gh_api', remote.api), mock.patch.object(sys, 'argv', ['ban_giao.py', *map(str, args)]):
            if success:
                return ban_giao.main()
            with self.assertRaises(HandoffError):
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
        self.assertEqual(fresh.reconcile('E1')[0].encode(), self.wire.encode())

    def test_a3_auth_integrity_and_conflict_evidence(self):
        self.remote.post(self.wire)
        second = self.remote.post(self.wire)
        self.remote.post(pack({**self.header, 'to': 'executor', 'event_id': 'other'}, 'work'), actor='stranger')
        self.assertEqual(self.target.post(self.wire)['id'], 1)
        self.assertEqual([f['event_id'] for f in self.target.inbox('dispatcher', 'W')], ['E1'])
        original = copy.deepcopy(second)
        for field, alt in (('work_id', 'W2'), ('to', 'reviewer')):
            with self.subTest(routing_conflict=field):
                self.remote.rows[2] = {**original, 'body': pack({**self.header, field: alt}, self.wire.split('\n', 1)[1])}
                with self.assertRaises(HandoffError):
                    self.target.inbox('dispatcher', 'W')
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


if __name__ == '__main__':
    unittest.main(verbosity=2)

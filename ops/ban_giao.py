"""Durable handoff envelopes shared by direct delivery and GitHub Issue comments.
The sent marker is keyed by receipt path and envelope; choosing a new --receipt deliberately starts a new delivery."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from typing import NamedTuple


MARKER = '<!-- tra-luat/handoff/v2 '
ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9._:-]{0,127}')
REPO = re.compile(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+')
ROLES = ('dispatcher', 'executor', 'reviewer')
SHA256 = re.compile(r'[0-9a-f]{64}')


class HandoffError(ValueError):
    pass


class ConflictingFacts(HandoffError):
    def __init__(self, observations):
        self.observations = observations
        super().__init__('conflict: authorized Issue facts disagree')


def require(ok, reason):
    if not ok:
        raise HandoffError(reason)


def canonical(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'), sort_keys=True).encode('utf-8')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def identifier(value):
    return isinstance(value, str) and ID.fullmatch(value) is not None


def positive(value):
    return type(value) is int and value > 0


def _fsync_path(target):
    fd = os.open(target, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def freeze(path, data):
    """Publish immutable bytes without a partially visible file or clobber on retry."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        tmp = Path(output.name)
        try:
            output.write(data)
            output.flush()
            os.fsync(output.fileno())
        except BaseException:
            output.close()
            tmp.unlink()
            raise
    try:
        created = True
        try:
            os.link(tmp, path)
        except FileExistsError:
            require(path.read_bytes() == data, 'conflict: immutable record differs')
            created = False
        tmp.unlink()
        if os.name == 'posix':
            full = path.resolve()
            _fsync_path(full)
            dev = os.stat(full.parent).st_dev
            for directory in (full.parent, *full.parent.parents):
                if os.stat(directory).st_dev != dev:
                    break
                _fsync_path(directory)
        return created
    finally:
        tmp.unlink(missing_ok=True)


def pack(header, body):
    require(set(header) == {'repo', 'issue', 'event_id', 'to', 'work_id'}, 'invalid envelope header')
    require(isinstance(header['repo'], str) and REPO.fullmatch(header['repo']) and positive(header['issue']), 'invalid Issue address')
    require(header['to'] in ROLES and all(identifier(header[k]) for k in ('event_id', 'work_id')), 'invalid role, work or event')
    return MARKER + canonical(header).decode() + ' -->\n' + body


def unpack(wire):
    first, sep, body = wire.partition('\n')
    require(sep and first.startswith(MARKER) and first.endswith(' -->'), 'invalid envelope marker')
    header = json.loads(first[len(MARKER):-4])
    require(wire == pack(header, body), 'invalid envelope encoding')
    return header, body


def receipt(wire):
    header, _ = unpack(wire)
    return {**header, 'sha256': digest(wire.encode())}


def record_path(store, repo, issue, event_id):
    return Path(store) / digest(canonical([repo, issue, event_id]))


def persist(store, wire):
    info = receipt(wire)
    path = record_path(store, info['repo'], info['issue'], info['event_id'])
    data = wire.encode()
    try:
        freeze(path, data)
    except HandoffError:
        freeze(path.with_suffix('.conflict.' + info['sha256']), data)
        raise
    require(not any(path.parent.glob(path.name + '.conflict.*')), 'conflict: immutable record conflicted')
    return info


Response = NamedTuple('Response', [('method', str), ('endpoint', str), ('value', object), ('raw', bytes), ('rc', int), ('at', str)])


def _utc_now():
    return datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')


def gh_api(endpoint, *, data=None, method=None):
    verb = method or ('POST' if data is not None else 'GET')
    args = ['gh', 'api', endpoint]
    if data is not None:
        args += ['--method', verb, '--input', '-']
    result = subprocess.run(args, input=canonical(data) if data is not None else None,
                            capture_output=True, timeout=60)
    at = _utc_now()
    require(result.returncode == 0, f'delivery_unknown: gh api rc={result.returncode}')
    raw = result.stdout
    require(raw, 'delivery_unknown: empty gh api response')
    try:
        value = json.loads(raw, parse_constant=lambda c: (_ for _ in ()).throw(ValueError(f'invalid JSON constant: {c}')))
    except ValueError as exc:
        raise HandoffError(f'delivery_unknown: invalid JSON response: {exc}') from None
    return Response(verb, endpoint, value, raw, result.returncode, at)


def evidence_dir(receipt_path):
    path = Path(receipt_path)
    return path.with_name(digest(path.name.encode('utf-8'))[:32] + '.evidence')


def save_evidence(receipt_path, responses, envelope):
    ev_dir = evidence_dir(receipt_path)
    entries = []
    for r in responses:
        sha = digest(r.raw)
        freeze(ev_dir / sha, r.raw)
        entries.append({'method': r.method, 'endpoint': r.endpoint, 'sha256': sha, 'rc': r.rc, 'at': r.at})
    attempt = canonical({'envelope': envelope, 'responses': entries})
    sha = digest(attempt)
    freeze(ev_dir / (sha + '.attempt'), attempt)
    return sha


def check_evidence(receipt_path, sha, envelope):
    require(isinstance(sha, str) and SHA256.fullmatch(sha) is not None, 'invalid receipt: bad evidence reference')
    ev_dir, bad = evidence_dir(receipt_path), 'conflict: delivery evidence missing or damaged'
    try:
        att_p = ev_dir / (sha + '.attempt')
        raw = att_p.read_bytes() if att_p.is_file() else b''
        require(att_p.is_file() and digest(raw) == sha, bad)
        att = json.loads(raw)
        entries = att.get('responses') if isinstance(att, dict) and att.get('envelope') == envelope else None
        require(isinstance(entries, list) and entries, bad)
        for e in entries:
            rsha = e.get('sha256') if isinstance(e, dict) else None
            rpath = ev_dir / rsha if isinstance(rsha, str) and SHA256.fullmatch(rsha) else None
            require(rpath is not None and rpath.is_file() and digest(rpath.read_bytes()) == rsha, bad)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise exc if isinstance(exc, HandoffError) else HandoffError(bad) from None


class Issue:
    def __init__(self, repo, issue, actors, api=None, store=None):
        require(isinstance(repo, str) and REPO.fullmatch(repo) and positive(issue) and actors, 'invalid Issue configuration')
        self.repo, self.issue, self.actors, self.api = repo, issue, set(actors), gh_api if api is None else api
        self.store = Path(store) if store is not None else None
        self.base = f'repos/{repo}/issues'

    def _store(self, store):
        chosen = self.store if store is None else store
        return Path(chosen) if chosen is not None else None

    def _check_comment(self, obj, object_id):
        require(isinstance(obj, dict) and positive(obj.get('id')) and obj['id'] == object_id
                and obj.get('issue_url') == f'https://api.github.com/{self.base}/{self.issue}', 'wrong Issue or object')
        require(obj.get('html_url') in (f'https://github.com/{self.repo}/issues/{self.issue}#issuecomment-{object_id}',
                f'https://github.com/{self.repo}/pull/{self.issue}#issuecomment-{object_id}'), 'wrong comment URL')

    def _fetch(self, object_id):
        require(positive(object_id), 'invalid GitHub object ID')
        resp = self.api(f'{self.base}/comments/{object_id}')
        obj = resp.value
        self._check_comment(obj, object_id)
        require(obj['user']['login'] in self.actors, 'conflict: unauthorized GitHub actor')
        require(obj.get('created_at') and obj['created_at'] == obj['updated_at'], 'conflict: edited fact')
        wire = obj['body']
        info = receipt(wire)
        require((info['repo'], info['issue']) == (self.repo, self.issue), 'wrong envelope address')
        return wire, {**info, 'id': object_id, 'actor': obj['user']['login'], 'url': obj['html_url']}, resp

    def fetch(self, object_id):
        return self._fetch(object_id)[:2]

    def scan(self, event=None, *, role=None, work=None, store=None):
        page, observed = 1, {}
        while True:
            rows = self.api(f'{self.base}/{self.issue}/comments?per_page=100&page={page}').value
            require(isinstance(rows, list), 'delivery_unknown: invalid listing')
            for row in rows:
                wire = row['body']
                if not wire.startswith(MARKER):
                    continue
                try:
                    header, _ = unpack(wire)
                except (ValueError, TypeError, KeyError):
                    if row['user']['login'] in self.actors:
                        raise HandoffError('conflict: malformed authorized envelope') from None
                    continue
                matched = ((event is None or header['event_id'] == event)
                           and (role is None or header['to'] == role)
                           and (work is None or header['work_id'] == work))
                if (not matched and event is None and store is not None
                        and (header['repo'], header['issue']) == (self.repo, self.issue)):
                    matched = (row['user']['login'] in self.actors
                               or record_path(store, self.repo, self.issue, header['event_id']).exists())
                if matched:
                    oid = row['id']
                    require(positive(oid), 'delivery_unknown: invalid comment ID')
                    require(observed.setdefault(oid, wire) == wire, 'conflict: listing changed')
            if len(rows) < 100:
                return observed
            page += 1

    def inbox(self, role, work=None, *, store=None):
        store = self._store(store)
        require(store is not None, 'inbox store required')
        before = self.scan(role=role, work=work, store=store)
        require(before == self.scan(role=role, work=work, store=store), 'delivery_unknown: Issue changed while reading')
        events = {}
        for oid, listed in sorted(before.items()):
            event_id = unpack(listed)[0]['event_id']
            if event_id not in events:
                events[event_id] = self._reconcile(event_id, listed, oid, store)[1]
        return [f for f in events.values() if f['to'] == role and (work is None or f['work_id'] == work)]

    def _reconcile(self, event, expected=None, known=None, store=None):
        require(identifier(event), 'invalid event ID')
        require(known is None or positive(known), 'invalid GitHub object ID')
        before = self.scan(event)
        require(before == self.scan(event), 'delivery_unknown: Issue changed while reading')
        if known is not None:
            require(known in before, 'delivery_unknown: previously observed fact missing')
        found, observations = None, []
        for oid, listed in sorted(before.items()):
            wire, fact, resp = self._fetch(oid)
            require(wire == listed, 'conflict: fact changed during readback')
            observations.append({'id': oid, 'sha256': fact['sha256'], 'wire': wire})
            if found and found[0] != wire:
                if store is not None:
                    for obs in observations:
                        try:
                            persist(store, obs['wire'])
                        except HandoffError:
                            pass
                raise ConflictingFacts(observations)
            if found is None or oid == known:
                found = (wire, fact, resp)
        if found and expected is not None:
            require(expected == found[0], 'conflict: expected event bytes differ')
        if found and store is not None:
            persist(store, found[0])
        return found

    def reconcile(self, event, expected=None, known=None, *, store=None):
        store = self._store(store)
        require(store is not None, 'inbox store required')
        found = self._reconcile(event, expected, known, store)
        return found[:2] if found else None

    def _post(self, wire, known=None, save=None, sent=None):
        header, _ = unpack(wire)
        require((header['repo'], header['issue']) == (self.repo, self.issue), 'wrong delivery address')
        found = self._reconcile(header['event_id'], wire, known, self.store)
        if found:
            return found[1], [found[2]]
        if sent is not None:
            require(freeze(sent, wire.encode()), 'delivery_unknown: earlier POST not visible on the Issue; check it before using a new --receipt')
        posted = self.api(f'{self.base}/{self.issue}/comments', data={'body': wire})
        if save is not None:
            save([posted])
        require(isinstance(posted.value, dict) and positive(posted.value.get('id')), 'delivery_unknown: invalid comment ID')
        self._check_comment(posted.value, posted.value['id'])
        found = self._reconcile(header['event_id'], wire, posted.value['id'], self.store)
        return found[1], [posted, found[2]]

    def post(self, wire, known=None):
        return self._post(wire, known)[0]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='cmd', required=True)
    prepare = sub.add_parser('prepare')
    for name in ('repo', 'event-id', 'work-id', 'body', 'out'):
        prepare.add_argument('--' + name, required=True)
    prepare.add_argument('--issue', type=int, required=True)
    prepare.add_argument('--to', choices=ROLES, required=True)
    receive = sub.add_parser('receive', help='persist a direct envelope before ACK')
    receive.add_argument('--envelope', required=True)
    receive.add_argument('--inbox', required=True)
    for name in ('post', 'reconcile', 'inbox'):
        cmd = sub.add_parser(name)
        cmd.add_argument('--repo', required=True)
        cmd.add_argument('--issue', type=int, required=True)
        cmd.add_argument('--actor', action='append', required=True)
        if name == 'inbox':
            cmd.add_argument('--to', choices=ROLES, required=True)
            cmd.add_argument('--work-id')
            cmd.add_argument('--inbox', required=True, type=Path)
            continue
        cmd.add_argument('--receipt', required=True, type=Path)
        if name == 'post':
            cmd.add_argument('--envelope', required=True)
        else:
            cmd.add_argument('--event-id', required=True)
            cmd.add_argument('--out', required=True)
            cmd.add_argument('--inbox', required=True, type=Path)
    a = p.parse_args()
    if a.cmd == 'prepare':
        header = {k: getattr(a, k) for k in ('repo', 'issue', 'event_id', 'work_id', 'to')}
        wire = pack(header, Path(a.body).read_bytes().decode())
        freeze(a.out, wire.encode())
        return receipt(wire)
    if a.cmd == 'receive':
        wire = Path(a.envelope).read_bytes().decode()
        return {**persist(a.inbox, wire), 'status': 'received'}
    target = Issue(a.repo, a.issue, a.actor, store=getattr(a, 'inbox', None))
    if a.cmd == 'inbox':
        return target.inbox(a.to, a.work_id)
    old = None
    if a.receipt.exists():
        old = json.loads(a.receipt.read_bytes())
        require(isinstance(old, dict) and positive(old.get('id')), 'invalid receipt: missing or invalid id')
        if 'evidence' in old:
            check_evidence(a.receipt, old['evidence'], old.get('sha256'))
    known = old['id'] if old is not None else None
    if a.cmd == 'post':
        wire = Path(a.envelope).read_bytes().decode()
        env_sha = digest(wire.encode())
        fact, responses = target._post(wire, known, save=lambda rs: save_evidence(a.receipt, rs, env_sha),
                                       sent=evidence_dir(a.receipt) / (env_sha + '.sent'))
    else:
        found = target._reconcile(a.event_id, known=known, store=a.inbox)
        require(found, 'delivery_unknown: no verified Issue fact')
        wire, fact, get_resp = found
        responses = [get_resp]
    if old is not None:
        require({k: v for k, v in old.items() if k != 'evidence'} == fact, 'conflict: previous receipt differs')
    if a.cmd == 'reconcile':
        freeze(a.out, wire.encode())
    attempt_sha = save_evidence(a.receipt, responses, fact['sha256'])
    if old is not None:
        return old
    fact = {**fact, 'evidence': attempt_sha}
    freeze(a.receipt, canonical(fact))
    return fact


if __name__ == '__main__':
    try:
        print(json.dumps(main(), ensure_ascii=False))
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        sys.exit(f'handoff: {exc}')

"""Install, store, fetch, or pack a reviewed single-skill folder/ZIP/GitHub path. No package code is run."""
import argparse, datetime, hashlib, json, os, re, shutil, stat, subprocess, tempfile, zipfile
from pathlib import Path

ARCHIVE_EXTS = ('.zip', '.7z', '.tar', '.gz', '.rar', '.enc')
TEXT_LF_EXTS = ('.md', '.py', '.ps1', '.json', '.yaml', '.yml', '.txt', '.sh', '.toml', '.cfg', '.ini')
PROFILES = {
    'standard': (500, 20 * 1024 * 1024),
    'antigravity-remote': (100, 2 * 1024 * 1024),
}
SECRET_RE = re.compile(
    r'(-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|'
    r'\bsk-[A-Za-z0-9_-]{20,}|AIza[0-9A-Za-z_-]{35}|tl_[0-9a-f]{24,})'
)
PRIVATE_ID_RE = re.compile(
    r'("deviceId"\s*:\s*"[0-9a-fA-F-]{36}"|\b[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}\b)'
)


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def regular(p):
    s = p.lstat()
    require(not p.is_symlink() and not (getattr(s, 'st_file_attributes', 0) & 1024), 'link: ' + str(p))
    require(stat.S_ISREG(s.st_mode) or stat.S_ISDIR(s.st_mode), 'special file: ' + str(p))


def check_part(x):
    return (
        bool(re.fullmatch(r'[A-Za-z0-9_.-]+', x))
        and x not in ('.', '..')
        and not x.endswith('.')
        and not re.fullmatch(r'(?i)(con|prn|aux|nul|com[0-9]|lpt[0-9])', x.split('.')[0])
    )


def validate_skill_payload(name, data, profile='standard'):
    max_files, max_bytes = PROFILES[profile]
    require(len(name) <= 64 and re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', name), 'invalid name: ' + name)
    require(1 <= len(data) <= max_files, f'file count limit ({len(data)} > {max_files} for {profile})')
    total = sum(len(v) for v in data.values())
    require(total <= max_bytes, f'size limit ({total} > {max_bytes} bytes for {profile})')
    seen = set()
    for rel, raw in data.items():
        parts = rel.split('/')
        require(rel.casefold() not in seen and all(check_part(x) for x in parts), 'invalid path: ' + rel)
        require(not rel.lower().endswith(ARCHIVE_EXTS), 'invalid file: ' + rel)
        require(parts[0].lower() != '.git', 'git metadata not allowed: ' + rel)
        seen.add(rel.casefold())
    require('SKILL.md' in data, 'missing SKILL.md')
    text = data['SKILL.md'].decode('utf-8-sig').replace('\r\n', '\n')
    fm = re.match(r'\A---\n(.*?)\n---(?:\n|$)', text, re.S)
    has_desc = bool(fm and re.search(r'(?m)^description:\s*(?:[>|][-+]?[ \t]*\n[ \t]+\S|\S)', fm[1]))
    require(fm and [x.strip() for x in re.findall(r'(?m)^name:\s*(.+)$', fm[1])] == [name] and has_desc, 'front matter')
    return name, data


def read_zip_package(path, profile='standard'):
    data, names, top = {}, set(), set()
    max_files, max_bytes = PROFILES[profile]
    with zipfile.ZipFile(path) as z:
        require(len(z.infolist()) <= max_files + 64 and sum(x.file_size for x in z.infolist()) <= max_bytes, 'size limit')
        for e in z.infolist():
            n = e.filename.removesuffix('/')
            if not n:
                continue
            parts = n.split('/')
            require(n.casefold() not in names and all(check_part(x) for x in parts), 'invalid path: ' + n)
            require(stat.S_IFMT(e.external_attr >> 16) in (0, stat.S_IFDIR, stat.S_IFREG) and not e.flag_bits & 1, 'invalid entry')
            names.add(n.casefold())
            top.add(parts[0])
            if not e.is_dir():
                require(len(parts) > 1 and not n.lower().endswith(ARCHIVE_EXTS), 'invalid file: ' + n)
                data['/'.join(parts[1:])] = z.read(e)
    require(len(top) == 1, 'single folder required')
    return validate_skill_payload(top.pop(), data, profile=profile)


def files(p):
    regular(p)
    require(p.is_dir(), 'not a directory: ' + str(p))
    out = {}
    for f in sorted(p.iterdir(), key=lambda x: x.name):
        if f.name in ('__pycache__', '.DS_Store') or f.name.endswith('.pyc'):
            continue
        regular(f)
        if f.is_dir():
            out.update({f.name + '/' + k: v for k, v in files(f).items()})
        else:
            out[f.name] = f.read_bytes()
    return out


def read_dir_package(path, profile='standard'):
    p = Path(os.path.abspath(Path(path).expanduser()))
    regular(p)
    require(p.is_dir(), 'not a directory: ' + str(p))
    return validate_skill_payload(p.name, files(p), profile=profile)


def fetch_github_skill(spec, ref='master', skills_subdir='.agents/skills', profile='standard'):
    # spec format: owner/repo/skill-name or owner/repo
    m = re.fullmatch(r'([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)(?:/([a-z0-9]+(?:-[a-z0-9]+)*))?', spec)
    require(m, 'invalid github spec (expected owner/repo/skill-name): ' + spec)
    repo_slug, skill_name = m.group(1), m.group(2)
    require(re.fullmatch(r'[A-Za-z0-9._/-]+', ref) and '..' not in ref and not ref.startswith('-'), 'invalid git ref')
    sub = skills_subdir.strip('/').replace('\\', '/')
    require(all(check_part(x) for x in sub.split('/')), 'invalid skills subdir')
    target_rel = f'{sub}/{skill_name}' if skill_name else sub
    url = f'https://github.com/{repo_slug}.git'
    with tempfile.TemporaryDirectory(prefix='skill-gh-') as tmp:
        env = {**os.environ, 'GIT_TERMINAL_PROMPT': '0'}
        r1 = subprocess.run(
            ['git', 'clone', '--depth', '1', '--filter=blob:none', '--sparse', '--branch', ref, url, tmp],
            capture_output=True, text=True, env=env, check=False,
        )
        require(r1.returncode == 0, 'git clone failed: ' + (r1.stderr.strip() or r1.stdout.strip()))
        r2 = subprocess.run(
            ['git', '-C', tmp, 'sparse-checkout', 'set', '--no-cone', target_rel],
            capture_output=True, text=True, env=env, check=False,
        )
        require(r2.returncode == 0, 'git sparse-checkout failed: ' + (r2.stderr.strip() or r2.stdout.strip()))
        base = Path(tmp) / Path(target_rel)
        require(base.exists(), 'path not found in repo: ' + target_rel)
        if not skill_name:
            found = sorted(
                d.name for d in base.iterdir()
                if d.is_dir() and not d.is_symlink() and (d / 'SKILL.md').is_file()
            )
            return None, found
        return read_dir_package(base, profile=profile)


def read_package(source, profile='standard', ref='master', skills_subdir='.agents/skills'):
    if isinstance(source, str) and source.startswith('github:'):
        return fetch_github_skill(source[len('github:'):], ref=ref, skills_subdir=skills_subdir, profile=profile)
    p = Path(source).expanduser()
    require(os.path.lexists(p), 'source not found: ' + str(p))
    regular(p)
    if p.is_dir():
        return read_dir_package(p, profile=profile)
    return read_zip_package(p, profile=profile)


def normalize_lf_payload(data):
    out = {}
    for rel, raw in data.items():
        if rel.lower().endswith(TEXT_LF_EXTS):
            text = raw.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n')
            out[rel] = text.encode('utf-8')
        elif rel.lower().endswith(('.cmd', '.bat')):
            text = raw.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n').replace('\n', '\r\n')
            out[rel] = text.encode('utf-8')
        else:
            out[rel] = raw
    return out


def hashes(data):
    return {k: hashlib.sha256(v).hexdigest() for k, v in sorted(data.items())}


def tree_digest(name, data):
    h = hashlib.sha256()
    h.update(f'skill:{name}\n'.encode('utf-8'))
    for k, d in sorted(hashes(data).items()):
        h.update(f'{k}:{d}\n'.encode('utf-8'))
    return h.hexdigest()


def diff_hashes(old_h, new_h):
    added = sorted(k for k in new_h if k not in old_h)
    removed = sorted(k for k in old_h if k not in new_h)
    modified = sorted(k for k in new_h if k in old_h and old_h[k] != new_h[k])
    return {'added': added, 'modified': modified, 'removed': removed}


def scan_privacy(data):
    secrets, private_ids = [], []
    for rel, raw in sorted(data.items()):
        low = rel.lower()
        if low.endswith(('.env', '.pem', '.key')) or 'secret' in low or 'credential' in low:
            secrets.append(rel)
        if low.endswith('devices.json'):
            private_ids.append(rel)
        try:
            txt = raw.decode('utf-8')
        except UnicodeDecodeError:
            continue
        if SECRET_RE.search(txt):
            secrets.append(rel)
        if PRIVATE_ID_RE.search(txt) and ('deviceid' in txt.lower() or low.endswith('devices.json')):
            if rel not in private_ids:
                private_ids.append(rel)
    return sorted(set(secrets)), sorted(set(private_ids))


def find_git_root(path):
    cur = Path(os.path.abspath(path))
    for p in [cur, *cur.parents]:
        if os.path.lexists(p / '.git'):
            return p
    return None


def verify_github_repo_private(git_root):
    if not shutil.which('gh'):
        return None
    proc = subprocess.run(
        ['gh', 'repo', 'view', '--json', 'nameWithOwner,isPrivate,visibility'],
        cwd=str(git_root), capture_output=True, text=True, check=False,
    )
    if proc.returncode != 0:
        return None
    try:
        info = json.loads(proc.stdout)
        return bool(info.get('isPrivate'))
    except ValueError:
        return None


def check_antigravity_duplicates(name, target_roots):
    home = Path.home()
    candidates = [
        home / '.gemini' / 'config' / 'skills' / name,
        home / '.agents' / 'skills' / name,
        home / '.gemini' / 'antigravity' / 'skills' / name,
    ]
    norm_targets = {os.path.normcase(os.path.abspath(Path(r).expanduser() / name)) for r in target_roots}
    dups = [str(c) for c in candidates if os.path.lexists(c) and os.path.normcase(os.path.abspath(c)) not in norm_targets]
    if dups:
        print('note: other Antigravity skill copies exist at:', ', '.join(dups))


def pack_zip(out_path, name, data, apply=False):
    out = Path(os.path.abspath(Path(out_path).expanduser()))
    require(out.suffix.lower() == '.zip', 'output must end with .zip: ' + str(out))
    if os.path.lexists(out):
        regular(out)
    ag_ok = len(data) <= PROFILES['antigravity-remote'][0] and sum(len(v) for v in data.values()) <= PROFILES['antigravity-remote'][1]
    if not apply:
        print(f'would pack {out} (files={len(data)}, bytes={sum(len(v) for v in data.values())}, antigravity_remote_ready={ag_ok})')
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=out.parent, prefix='.staging-', suffix='.zip')
    os.close(fd)
    tmp = Path(tmp_name)
    try:
        with zipfile.ZipFile(tmp, 'w', compression=zipfile.ZIP_DEFLATED) as z:
            for rel in sorted(data):
                zi = zipfile.ZipInfo(f'{name}/{rel}', date_time=(2026, 1, 1, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = (stat.S_IFREG | 0o644) << 16
                z.writestr(zi, data[rel])
        digest = hashlib.sha256(tmp.read_bytes()).hexdigest()
        os.replace(tmp, out)
        print(f'packed {out} sha256={digest} antigravity_remote_ready={ag_ok}')
    finally:
        if tmp.exists():
            tmp.unlink()


def install(root, name, data, apply=False, update=False, backup_dir=None, lf_normalize=False, allow_private_ids=False):
    payload = normalize_lf_payload(data) if lf_normalize else data
    secrets, private_ids = scan_privacy(payload)
    require(not secrets, 'blocked: potential secret/credential file(s): ' + ', '.join(secrets))
    root = Path(os.path.abspath(Path(root).expanduser()))
    for p in [*reversed(root.parents), root]:
        if os.path.lexists(p):
            regular(p)
    git_root = find_git_root(root)
    if git_root and private_ids:
        priv = verify_github_repo_private(git_root)
        require(priv is not False, 'blocked: target GitHub repo is NOT private, refusing package with ' + ', '.join(private_ids))
        require(
            allow_private_ids,
            'blocked: package contains private device IDs (' + ', '.join(private_ids)
            + '); confirm target GitHub repo is Private and pass --allow-private-ids',
        )
    dst = root / name
    if os.path.lexists(dst):
        old_data = files(dst)
        old_cmp = normalize_lf_payload(old_data) if lf_normalize else old_data
        if hashes(old_cmp) == hashes(payload) and hashes(old_data) == hashes(payload):
            print('identical', dst)
            return
        changes = diff_hashes(hashes(old_data), hashes(payload))
        if not update:
            raise ValueError(f'conflict: {dst} differs {json.dumps(changes, ensure_ascii=False)}')
        require(backup_dir, '--update requires --backup-dir outside the skills root')
        bdir = Path(os.path.abspath(Path(backup_dir).expanduser()))
        for p in [*reversed(bdir.parents), bdir]:
            if os.path.lexists(p):
                regular(p)
        r_norm = os.path.normcase(str(root))
        b_norm = os.path.normcase(str(bdir))
        require(b_norm != r_norm and not b_norm.startswith(r_norm + os.sep), '--backup-dir must be outside skills root')
        if not apply:
            print(f'would update {dst} {json.dumps(changes, ensure_ascii=False)} (backup -> {bdir})')
            return
        bdir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
        backup_dst = bdir / f'{name}-{stamp}'
        require(not os.path.lexists(backup_dst), 'backup destination exists: ' + str(backup_dst))
        root.mkdir(parents=True, exist_ok=True)
        tmp = Path(tempfile.mkdtemp(dir=root, prefix='.staging-'))
        moved_old = False
        try:
            for rel, raw in payload.items():
                f = tmp / rel
                f.parent.mkdir(parents=True, exist_ok=True)
                with f.open('xb') as fp:
                    fp.write(raw)
            require(hashes(files(tmp)) == hashes(payload), 'verification failed')
            shutil.move(str(dst), str(backup_dst))
            moved_old = True
            tmp.rename(dst)
            print(f'updated {dst} (backup: {backup_dst})')
        except Exception:
            if moved_old and not os.path.lexists(dst) and os.path.lexists(backup_dst):
                shutil.move(str(backup_dst), str(dst))
            raise
        finally:
            if tmp.exists():
                shutil.rmtree(tmp)
        return
    if not apply:
        print('would install', dst)
        return
    root.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(dir=root, prefix='.staging-'))
    try:
        for rel, raw in payload.items():
            f = tmp / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            with f.open('xb') as fp:
                fp.write(raw)
        require(hashes(files(tmp)) == hashes(payload), 'verification failed')
        require(not os.path.lexists(dst), 'destination appeared')
        tmp.rename(dst)
        print('installed', dst)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)


def list_repo_skills(repo_source, ref='master', skills_subdir='.agents/skills'):
    if repo_source.startswith('github:'):
        _, found = fetch_github_skill(repo_source[len('github:'):], ref=ref, skills_subdir=skills_subdir)
        return found
    base = Path(os.path.abspath(Path(repo_source).expanduser())) / Path(skills_subdir)
    require(base.is_dir(), 'skills directory not found: ' + str(base))
    return sorted(d.name for d in base.iterdir() if d.is_dir() and not d.is_symlink() and (d / 'SKILL.md').is_file())


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source', nargs='?', help='Skill folder, single-skill .zip, or github:owner/repo/skill-name')
    ap.add_argument('roots', nargs='*', help='Target skills root directories (without skill name)')
    ap.add_argument('--apply', action='store_true', help='Write changes (default is dry-run preview)')
    ap.add_argument('--profile', choices=sorted(PROFILES), default='standard', help='Validation profile (use antigravity-remote for 2 MiB / 100-file cloud check)')
    ap.add_argument('--antigravity-local', action='store_true', help='Add ~/.gemini/config/skills as target root and check duplicates')
    ap.add_argument('--shared-agents-local', action='store_true', help='Add ~/.agents/skills as target root (shared Antigravity + Codex)')
    ap.add_argument('--store-repo', action='append', default=[], help='Store LF-normalized text skill into <REPO>/.agents/skills/<name>')
    ap.add_argument('--skills-subdir', default='.agents/skills', help='Relative skills directory inside Git repositories (default: .agents/skills)')
    ap.add_argument('--ref', default='master', help='Git branch/tag when fetching from github:owner/repo/skill (default: master)')
    ap.add_argument('--list-repo', help='List available skills in a local repo or github:owner/repo and exit')
    ap.add_argument('--pack-zip', help='Export validated single-folder .zip (e.g. for ChatGPT upload or archive)')
    ap.add_argument('--hash', action='store_true', help='Print deterministic tree SHA-256 and Remote Agent readiness')
    ap.add_argument('--update', action='store_true', help='Replace an existing differing skill after backing it up')
    ap.add_argument('--backup-dir', help='Backup directory outside skills root (required with --update)')
    ap.add_argument('--allow-private-ids', action='store_true', help='Allow private device IDs (e.g. devices.json) when storing in a verified Private Git repo')
    args = ap.parse_args()

    if args.list_repo:
        for s in list_repo_skills(args.list_repo, ref=args.ref, skills_subdir=args.skills_subdir):
            print(s)
        raise SystemExit(0)

    require(args.source, 'source is required unless --list-repo is used')
    name, data = read_package(args.source, profile=args.profile, ref=args.ref, skills_subdir=args.skills_subdir)

    if args.hash:
        ag_ok = len(data) <= PROFILES['antigravity-remote'][0] and sum(len(v) for v in data.values()) <= PROFILES['antigravity-remote'][1]
        print(json.dumps({
            'skill': name,
            'files': len(data),
            'bytes': sum(len(v) for v in data.values()),
            'tree_sha256': tree_digest(name, data),
            'antigravity_remote_ready': ag_ok,
        }, ensure_ascii=False))

    targets = [(r, False) for r in args.roots]
    if args.antigravity_local:
        targets.append((str(Path.home() / '.gemini' / 'config' / 'skills'), False))
    if args.shared_agents_local:
        targets.append((str(Path.home() / '.agents' / 'skills'), False))
    for repo in args.store_repo:
        repo_root = Path(os.path.abspath(Path(repo).expanduser()))
        targets.append((str(repo_root / Path(args.skills_subdir)), True))

    if args.antigravity_local or args.shared_agents_local:
        check_antigravity_duplicates(name, [r for r, _ in targets])

    require(targets or args.pack_zip or args.hash, 'specify at least one target root, --antigravity-local, --store-repo, --pack-zip, or --hash')

    for root, lf_mode in targets:
        install(
            root, name, data,
            apply=args.apply,
            update=args.update,
            backup_dir=args.backup_dir,
            lf_normalize=lf_mode,
            allow_private_ids=args.allow_private_ids,
        )
    if args.pack_zip:
        pack_zip(args.pack_zip, name, data, apply=args.apply)

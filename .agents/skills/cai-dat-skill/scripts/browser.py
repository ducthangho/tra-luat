"""Visible, isolated Chrome for a guided skill installation. No debugging port."""
import argparse, hashlib, os, re, stat, sys, time
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

URL = {
    'gpt': 'https://chatgpt.com/plugins',
    'editor': 'https://chatgpt.com/skills/editor',
    'claude': 'https://claude.ai/customize/skills/yours',
    'codex': 'https://chatgpt.com/codex/settings/environments',
    'antigravity': 'https://antigravity.google.com/',
}
ALLOWED_HOSTS = {
    'gpt': ('chatgpt.com',),
    'editor': ('chatgpt.com',),
    'claude': ('claude.ai',),
    'codex': ('chatgpt.com',),
    'antigravity': ('antigravity.google.com', 'antigravity.google'),
}
NAMES = {'dieu-khien-may-tinh', 'cai-dat-skill'}
NAV = {
    'Skills', 'Skills & Rules', 'Customizations', 'Plugins', 'Add', 'Add Skill', 'Add skill',
    'Create skill', 'Create a skill', '+ Create skill', 'Upload a skill', 'Upload skill',
    'Upload folder', 'Upload from your computer', 'Upload plugin', 'Installed', 'Created by me',
    'My skills', 'My plugins', 'Customize', 'Settings', 'Environments', 'Set package versions',
    'Edit', 'Thêm', 'Thêm kỹ năng', 'Tùy chỉnh', 'Kỹ năng', 'Tạo kỹ năng',
    'Tải lên từ máy tính', 'Đã cài đặt', 'Cài đặt', 'Môi trường', 'Chỉnh sửa', '+',
}
COMMIT = {'Install', 'Enable', 'Disable', 'Confirm', 'Save', 'Upload', 'Done', 'Lưu', 'Bật', 'Tắt', 'Xác nhận', 'Tải lên', 'Cài đặt', 'Xong'}
AUTH = {'Log in', 'Login', 'Sign up', 'Sign in', 'Đăng nhập', 'Đăng ký'}
ROLES = {'button', 'link', 'tab', 'menuitem', 'heading', 'switch'}
AG_MAX_FILES = 100
AG_MAX_BYTES = 2 * 1024 * 1024


def read_checked_folder(folder, expected_tree_sha):
    p = Path(os.path.abspath(folder))
    s = p.lstat()
    if p.is_symlink() or (getattr(s, 'st_file_attributes', 0) & 1024) or not p.is_dir():
        raise ValueError('Invalid skill directory')
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', p.name) or len(p.name) > 64:
        raise ValueError('Invalid skill folder name')
    entries = {}

    def walk(cur, prefix=''):
        for f in sorted(cur.iterdir(), key=lambda x: x.name):
            if f.name in ('__pycache__', '.DS_Store') or f.name.endswith('.pyc'):
                continue
            fs = f.lstat()
            if f.is_symlink() or (getattr(fs, 'st_file_attributes', 0) & 1024):
                raise ValueError('Link inside skill folder')
            rel = f'{prefix}/{f.name}' if prefix else f.name
            if f.is_dir():
                if f.name.lower() == '.git':
                    raise ValueError('Git directory not allowed in upload folder')
                walk(f, rel)
            elif stat.S_ISREG(fs.st_mode):
                if rel.lower().endswith(('.zip', '.7z', '.tar', '.gz', '.rar', '.enc')):
                    raise ValueError('Archive not allowed in skill folder')
                entries[rel] = f.read_bytes()
            else:
                raise ValueError('Special file in skill folder')

    walk(p)
    if 'SKILL.md' not in entries:
        raise ValueError('Missing SKILL.md')
    if len(entries) > AG_MAX_FILES or sum(len(v) for v in entries.values()) > AG_MAX_BYTES:
        raise ValueError('Exceeds Antigravity 100-file / 2 MiB limit')
    h = hashlib.sha256()
    h.update(f'skill:{p.name}\n'.encode('utf-8'))
    for rel, raw in sorted(entries.items()):
        h.update(f'{rel}:{hashlib.sha256(raw).hexdigest()}\n'.encode('utf-8'))
    if h.hexdigest() != expected_tree_sha.lower():
        raise ValueError('Folder tree SHA-256 mismatch')
    return p


def guard(p, site):
    u = urlsplit(p.url)
    if u.scheme != 'https' or u.hostname not in ALLOWED_HOSTS[site] or u.port not in (None, 443):
        return 'HANDOFF: check site and sign-in'
    if re.search('just a moment|checking your browser|chờ một chút', p.title(), re.I) or p.get_by_text(re.compile('verify you are human|xác minh bạn là con người', re.I)).first.is_visible():
        return 'HANDOFF: verification required'
    if p.locator('input[type=password]:visible').count() or any(p.get_by_role(r, name=n, exact=True).first.is_visible() for r in ('link', 'button') for n in AUTH):
        return 'HANDOFF: sign in manually'
    allowed = {
        'gpt': ('/plugins', '/skills'),
        'editor': ('/skills', '/plugins'),
        'claude': ('/customize/skills', '/plugins', '/settings/skills'),
        'codex': ('/codex/settings/environments',),
        'antigravity': ('', '/', '/plugins', '/customizations', '/skills', '/settings', '/app', '/chat', '/projects'),
    }
    if site == 'antigravity':
        return ''
    if not any(u.path == x or u.path.startswith(x + '/') for x in allowed[site]):
        return 'HANDOFF: page outside selected area'
    return ''


def state(p, site):
    stop = guard(p, site)
    if stop:
        return stop
    labels = []
    pattern = re.compile('^(?:' + '|'.join(map(re.escape, sorted(NAV | COMMIT | NAMES))) + ')$', re.I)
    for role in sorted(ROLES):
        for e in p.get_by_role(role, name=pattern).all()[:24]:
            if e.is_visible():
                name = e.get_attribute('aria-label') or e.inner_text(timeout=1500).strip()
                if pattern.fullmatch(name):
                    labels.append([role, name, e.get_attribute('aria-checked')])
    extra = sorted(s for s in set(NAMES) if p.get_by_text(s, exact=True).first.is_visible())
    return {
        'site': site,
        'controls': labels,
        'upload_fields': p.locator('input[type=file]').count(),
        'dir_upload_fields': p.locator('input[type=file][webkitdirectory]').count(),
        'visible_skills': extra,
    }


def build_upload_payload(a):
    if a.site == 'codex' or not a.apply or not a.sha256:
        raise ValueError('Need a reviewed package, --sha256 and --apply')
    if a.dir:
        checked_dir = read_checked_folder(a.dir, a.sha256)
        return str(checked_dir), True
    if not a.zip or a.zip.suffix.lower() != '.zip' or a.zip.is_symlink():
        raise ValueError('Need --zip or --dir with matching --sha256')
    data = a.zip.read_bytes()
    if hashlib.sha256(data).hexdigest() != a.sha256.lower():
        raise ValueError('Package changed')
    return dict(name=a.zip.name, mimeType='application/zip', buffer=data), False


def act(p, a, step):
    stop = guard(p, a.site)
    if stop:
        raise ValueError(stop)
    role, _, label = step.partition('=')
    if role in ('upload', 'choose', 'choose-menu'):
        payload, is_dir = build_upload_payload(a)
        if role == 'upload':
            if label not in ('field', 'dir'):
                raise ValueError('Use upload=field or upload=dir')
            sel = 'input[type=file][webkitdirectory]' if (label == 'dir' or is_dir) else 'input[type=file]'
            loc = p.locator(sel)
            if loc.count() != 1:
                raise ValueError('Expected exactly one matching file input')
            loc.set_input_files(payload)
        else:
            if label not in NAV | {'Upload', 'Tải lên'}:
                raise ValueError('Unexpected control')
            with p.expect_file_chooser() as fc:
                p.get_by_role('button' if role == 'choose' else 'menuitem', name=label, exact=True).click()
            if guard(p, a.site):
                raise ValueError('Unexpected page')
            fc.value.set_files(payload)
    elif role in ('on', 'off') and a.site != 'codex' and a.apply:
        if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', label):
            raise ValueError('Invalid skill name')
        e = p.get_by_role('switch', name=label, exact=True)
        wanted = 'true' if role == 'on' else 'false'
        value = e.get_attribute('aria-checked')
        if value not in ('true', 'false'):
            raise ValueError('State not explicit')
        if value != wanted:
            e.click()
        from playwright.sync_api import expect
        expect(e).to_have_attribute('aria-checked', wanted)
    elif role == 'runtime' and a.site == 'codex' and a.apply and a.environment and p.get_by_role('heading', name=a.environment, exact=True).count() == 1:
        lang, _, ver = label.partition(':')
        if lang not in ('Python', 'Node.js') or not re.fullmatch(r'[0-9]+(?:\.[0-9]+){0,2}', ver):
            raise ValueError('Invalid runtime')
        e = p.get_by_role('combobox', name=lang, exact=True)
        e.select_option(label=ver)
        if e.locator('option:checked').inner_text() != ver:
            raise ValueError('Selection not confirmed')
    elif role in ('button', 'link', 'tab', 'menuitem') and label in NAV | COMMIT | NAMES:
        if label in COMMIT and not a.apply:
            raise ValueError('Explicit --apply required')
        if a.site == 'codex' and label in COMMIT:
            raise ValueError('Confirm cloud saves manually in Chrome')
        p.get_by_role(role, name=label, exact=True).click()
    else:
        raise ValueError('Unsupported or ambiguous action')


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('site', choices=URL)
    a.add_argument('--step', action='append', default=[])
    a.add_argument('--sha256', help='ZIP SHA-256 (with --zip) or tree SHA-256 from install.py --hash (with --dir)')
    a.add_argument('--zip', type=Path)
    a.add_argument('--dir', type=Path, help='Reviewed skill folder (for Antigravity Personal Skills upload)')
    a.add_argument('--skill', action='append', default=[], help='Additional skill name(s) to check visibility on page')
    a.add_argument('--apply', action='store_true')
    a.add_argument('--environment')
    a.add_argument('--wait', type=int, default=0)
    args = a.parse_args()
    for s in args.skill:
        if re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', s) and len(s) <= 64:
            NAMES.add(s)
    profile_dir = {'claude': 'claude', 'antigravity': 'antigravity'}.get(args.site, 'gpt')
    base = Path(os.environ.get('LOCALAPPDATA', Path.home())) / 'SkillBrowser' / profile_dir
    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(base, channel='chrome', headless=False, chromium_sandbox=True, no_viewport=True)
        try:
            p = ctx.pages[0] if ctx.pages else ctx.new_page()
            p.set_default_timeout(6000)
            p.goto(URL[args.site], wait_until='domcontentloaded', timeout=45000)
            p.wait_for_timeout(3500)
            print(state(p, args.site), flush=True)
            for step in args.step:
                act(p, args, step)
                p.wait_for_timeout(1800)
                print(state(p, args.site), flush=True)
            end = time.monotonic() + min(900, args.wait)
            while time.monotonic() < end and not p.is_closed():
                p.wait_for_timeout(5000)
                if not p.is_closed():
                    current = state(p, args.site)
                    if current != locals().get('last'):
                        print(current, flush=True)
                    last = current
        finally:
            ctx.close()


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print('STOP', type(exc).__name__, str(exc) if type(exc) == ValueError else 'Check Chrome and inspect again', file=sys.stderr)
        sys.exit(1)

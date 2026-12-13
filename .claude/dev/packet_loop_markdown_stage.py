"""Provision and verify the packet-loop parser toolchain from pinned releases."""

import argparse
import contextlib
import hashlib
import io
import json
import os
import platform
import re
import stat
import struct
import tarfile
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
LOCK = HERE / "packet_loop_markdown_lock.json"
DRIVER = "packet_loop_markdown_html.mjs"
STAGE_ENV = "PACKET_LOOP_MARKDOWN_STAGE"
STAGE_ID_ENV = "PACKET_LOOP_MARKDOWN_STAGE_ID"
ARTIFACT_LIMIT = 128 * 1024**2
MEMBER_LIMIT = 256 * 1024**2
# The pinned Node Linux tarball has 5,779 members. Package archives retain their own cap.
NODE_MEMBER_CAP = 6000
NODE_METADATA_LINKS = frozenset(("bin/corepack", "bin/npm", "bin/npx"))
NODE_FILES = frozenset(("bin/node", "LICENSE"))
NODE_NPM_MODULES = ("lib", "node_modules", "npm", "node_modules")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("ascii")


def member_id(info):
    """Volume and file ID from a stat result, in the encoding held() yields and the custodian reads from its own handles."""
    if platform.system() == "Windows":  # FILE_ID_INFO: the 64-bit volume serial, then the 128-bit file ID.
        return (info.st_dev.to_bytes(8, "little") + info.st_ino.to_bytes(16, "little")).hex().upper()
    return struct.pack("<IIQ", os.major(info.st_dev), os.minor(info.st_dev), info.st_ino).hex().upper()


def custody(ledger):
    """Digest of a custody ledger: sorted rows of relative path, object ID and content hash for each file, and of relative path, object ID and no hash for each directory below the root. Writer, custodian and both readers compute it; only equal digests seal, bind or remove a stage. A directory replaced by another object changes it even when every byte below stayed the same."""
    return digest(canonical(sorted([name, *ledger[name]] for name in ledger)))


def pins():
    lock = LOCK.read_bytes()
    system = platform.system()
    if platform.machine().lower() not in ("amd64", "x86_64") or system not in ("Windows", "Linux"):
        raise ValueError("unsupported Markdown parser platform")
    doc = json.loads(lock)
    return digest(lock), doc["runtime"][f"{system}-x64"] | doc["packages"]


def artifact_name(name, pin):
    filename = pin["url"].rsplit("/", 1)[1]
    return f"node-v{pin['version']}-win-x64.exe" if name == "node" and filename == "node.exe" else filename


def ordinary(info):
    return not (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def file_bytes(path, limit, *, hash_only=False):
    info = path.lstat()
    if not ordinary(info) or not stat.S_ISREG(info.st_mode) or info.st_size > limit or info.st_nlink != 1:
        raise ValueError(f"invalid Markdown artifact file: {path.name}")
    with path.open("rb") as stream:
        if hash_only:
            sha = hashlib.sha256()
            remaining = limit
            while chunk := stream.read(min(1024**2, remaining + 1)):
                remaining -= len(chunk)
                if remaining < 0:
                    raise ValueError(f"Markdown artifact exceeds cap: {path.name}")
                sha.update(chunk)
            return sha.hexdigest()
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"Markdown artifact exceeds cap: {path.name}")
    return data


def checked(data, expected, name):
    if digest(data) != expected:
        raise ValueError(f"Markdown artifact hash mismatch: {name}")
    return data


def stage_path(root):
    if not root.is_absolute() or root != root.resolve():
        raise ValueError("Markdown stage must be an absolute canonical path")
    if HERE.parts[-2:] == (".claude", "dev") and root.is_relative_to(HERE.parents[1]):
        raise ValueError("Markdown stage must be outside the checkout")
    return root


@contextlib.contextmanager
def held(path, identity=None, new=False):
    """Open one ordinary directory once, prove its identity, and yield a name bound to that object while open. With `new` the directory is made here and must not exist: on Windows the reference comes from the creating call itself, so the ID is that of the object this call made and the name is never asked a second time; POSIX has no such call, so the directory is made and then opened once, without following a link, both through a held parent that only this writer can write, and so the object that was opened is the one that was made."""
    if platform.system() == "Windows":
        import ctypes
        kernel, tag, data = ctypes.WinDLL("kernel32"), ctypes.create_string_buffer(8), ctypes.create_string_buffer(24)
        kernel.CreateFileW.restype = ctypes.c_void_p
        # Listing access makes the share mode effective: no other opener may rename or delete it while held. `new`: CREATE_NEW of a directory (FILE_ATTRIBUTE_DIRECTORY with backup and POSIX semantics), which fails on an existing name.
        handle = ctypes.c_void_p(kernel.CreateFileW(str(path), 0x81, 3, None, 1 if new else 3, 0x03200010 if new else 0x02200000, None))
        if handle.value in (None, ctypes.c_void_p(-1).value):
            raise OSError(f"cannot hold Markdown directory: {path}")
        close, name, fds = kernel.CloseHandle, Path(path), ()
    else:
        folder = int(path.parent.name) if new else None  # The parent is always a name this function yielded, /proc/self/fd/<held descriptor>: both calls below go through that descriptor and never through a path.
        if new:  # An existing name fails here. Only a parent that is this writer's alone to write keeps everyone else from putting another object at the name before the open below; any other parent is refused before anything is made.
            if os.fstat(folder).st_uid != os.geteuid() or os.fstat(folder).st_mode & 0o022:
                raise OSError(f"cannot show exclusive creation: the held parent is not this writer's alone to write: {path}")
            os.mkdir(path.name, 0o755, dir_fd=folder)
        handle = os.open(path.name if new else path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=folder)
        close, name, fds = os.close, Path(f"/proc/self/fd/{handle}"), (handle,)
    try:
        if not fds and not (kernel.GetFileInformationByHandleEx(handle, 9, tag, 8) and kernel.GetFileInformationByHandleEx(
                handle, 18, data, 24) and int.from_bytes(tag.raw[:4], "little") & 0x410 == 0x10):  # Directory, no reparse point.
            raise OSError(f"cannot identify ordinary Markdown directory: {path}")
        token = member_id(os.fstat(handle)) if fds else data.raw.hex().upper()
        if identity is not None and token != identity.upper():
            raise ValueError("Markdown directory identity mismatch")
        yield name, token, fds
    finally:
        close(handle)


def members(data, prefix, select, *, node_archive=False):
    """Inspect the full archive, materialize only explicitly selected regular files."""
    seen, total = set(), 0
    cap = NODE_MEMBER_CAP if node_archive else 4096
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:*") as archive:
        for member in archive:
            parts = tuple(member.name.split("/"))
            normalized = tuple(part.lower() for part in parts)
            relative = "/".join(parts[1:])
            regular = member.type in (tarfile.REGTYPE, tarfile.AREGTYPE) and not (
                node_archive and member.issparse())
            ignored_link = (node_archive and member.issym() and member.size == 0
                            and relative in NODE_METADATA_LINKS)
            if (parts[0] != prefix or normalized in seen or len(parts) > 16 or len(seen) >= cap
                    or any(part in (".", "..") or part.endswith(".")
                           or not (re.fullmatch(r"[A-Za-z0-9_.-]+", part)
                                   or (node_archive and re.fullmatch(r"@[A-Za-z0-9_-]+", part)
                                       and parts[1:index] == NODE_NPM_MODULES))
                           for index, part in enumerate(parts))
                    or not (member.isdir() or regular or ignored_link)
                    or (node_archive and not relative and not member.isdir())
                    or member.size < 0):
                raise ValueError("invalid Markdown archive member")
            seen.add(normalized)
            total += member.size
            if total > MEMBER_LIMIT:
                raise ValueError("Markdown archive expansion limit")
            if regular and select(relative):
                with archive.extractfile(member) as source:
                    payload = source.read(member.size + 1)
                if len(payload) != member.size:
                    raise ValueError("incomplete Markdown archive member")
                yield relative, payload


def node_files(data, prefix):
    selected = dict(members(data, prefix, NODE_FILES.__contains__, node_archive=True))
    if selected.keys() != NODE_FILES:
        raise ValueError("Markdown Node archive requires regular files bin/node and LICENSE")
    return selected


def package_file(name, relative):
    esm = "dist/esm/" if name == "entities" else "dist/"
    return relative in ("package.json", "LICENSE") or (
        relative.startswith(esm) and not relative.startswith("dist/cjs/")
        and (relative.endswith(".js") or relative.endswith("/package.json")))


def binaries(meta):
    suffix = ".exe" if platform.system() == "Windows" else ""
    return {name + suffix: meta[name].get("executable_sha256", meta[name]["sha256"])
            for name in ("comrak", "node")}


def stage(artifacts, root, identity=None, ledger=None):
    root = stage_path(root)
    lock_sha, meta = pins()
    artifacts = artifacts.resolve(strict=True)
    inventory = {}
    ledger = {} if ledger is None else ledger  # The writer's own custody record, kept by the caller also when staging fails half-way.
    if identity is None:  # Ordinary callers create the stage. The wrapper issues an empty one it already holds.
        root.mkdir(mode=0o755)
    with held(root, identity) as (base, _, _), contextlib.ExitStack() as kept:
        if any(base.iterdir()):
            raise ValueError("issued Markdown stage is not empty")
        names = {PurePosixPath("."): base}  # Every directory of the stage by the name bound to the object this writer holds: the root, then each nested one from its own creation until the stage is verified.
        def store(relative, data, executable=False):
            for parent in reversed(PurePosixPath(relative).parents[:-1]):  # Outermost first. Each directory is made by this writer alone, inside the held object of its own parent, and recorded once with the ID its creating reference gave: no name is read back to learn what was made.
                if parent not in names:
                    names[parent], made, _ = kept.enter_context(held(names[parent.parent] / parent.name, new=True))
                    ledger[parent.as_posix()] = [made, None]
            path = names[PurePosixPath(relative).parent] / PurePosixPath(relative).name  # Every member is created through the held object of its directory, never through a name that was looked up again.
            with path.open("xb") as stream:
                stream.write(data)
                ledger[relative] = [member_id(os.fstat(stream.fileno())), digest(data)]  # Recorded from the object this very open created.
            if executable:
                path.chmod(0o700)
            inventory[relative] = digest(data)

        for name, pin in meta.items():
            source = artifact_name(name, pin)
            data = checked(file_bytes(artifacts / source, ARTIFACT_LIMIT), pin["sha256"], source)
            if name in ("parse5", "entities"):
                for relative, payload in members(data, "package", lambda path: package_file(name, path)):
                    store(f"node_modules/{name}/{relative}", payload)
            elif name == "node" and "executable_sha256" in pin:
                prefix = source.removesuffix(".tar.xz")
                selected = node_files(data, prefix)
                store("node", checked(selected["bin/node"], pin["executable_sha256"], "node"), True)
                store("node-LICENSE", selected["LICENSE"])
            else:
                store(name + (".exe" if platform.system() == "Windows" else ""), data, True)
        store(DRIVER, file_bytes(HERE / DRIVER, 64 * 1024))
        record = canonical({"lock_sha256": lock_sha, "files": inventory})
        store("inventory.json", record)
        verify(root, base)  # The same held object, not the stage pathname.
    return lock_sha, digest(record)


@contextlib.contextmanager
def session(root, binding=None):
    """One held stage object for the inventory check and every parser start of one consumer. `binding` is the wrapper's explicit grant "<object ID>|<stage path>|<custody digest>", passed by each consumer: the stage must be that very object at that path and hold exactly the members the writer recorded and the custodian sealed. None is the canonical caller, which a path of the issued shape may never use; a bad binding fails in held()."""
    root = stage_path(root)
    identity, issued, sealed = ((binding or "").split("|") + ["", ""])[:3]
    bound = binding is not None or (root.name == "stage" and re.fullmatch("packet-loop-[a-f0-9]{32}", root.parent.name))
    with held(root, (identity if issued == str(root) and sealed else "unbound") if bound else None) as (base, _, fds):
        yield (*verify(root, base, sealed if bound else None), fds)  # Inventory and every parser start use this one held object.


def verify(root, base=None, sealed=None):
    root = base or stage_path(root)
    lock_sha, meta = pins()
    record = file_bytes(root / "inventory.json", 64 * 1024)
    expected = binaries(meta) | {DRIVER: digest(file_bytes(HERE / DRIVER, 64 * 1024))}
    files, directories, ids = {}, set(), {}
    pending = [root]
    while pending:
        directory = pending.pop()
        for path in directory.iterdir():
            info = path.lstat()
            if not ordinary(info):
                raise ValueError("linked Markdown stage entry")
            relative = path.relative_to(root)
            ids[relative.as_posix()] = member_id(info)
            if len(files) + len(directories) >= 256 or len(relative.parts) > 12:
                raise ValueError("Markdown stage tree limit")
            if stat.S_ISDIR(info.st_mode):
                if path.name == "node_modules" or path.is_relative_to(root / "node_modules"):
                    directories.add(relative)
                    pending.append(path)
                else:
                    raise ValueError("unexpected Markdown stage directory")
            elif path != root / "inventory.json":
                name = relative.as_posix()
                limit = ARTIFACT_LIMIT if name in expected else 4 * 1024**2
                files[name] = file_bytes(path, limit, hash_only=True)
    for name in ("parse5", "entities"):
        prefix = f"node_modules/{name}/"
        group = {p.removeprefix(prefix): sha for p, sha in files.items() if p.startswith(prefix)}
        checked(canonical(group), meta[name]["tree_sha256"], name + " package tree")
        expected.update({prefix + p: sha for p, sha in group.items()})
    if "executable_sha256" in meta["node"]:
        expected["node-LICENSE"] = files.get("node-LICENSE")
    parents = {parent for path in expected for parent in Path(path).parents if parent != Path(".")}
    if files != expected or directories != parents or record != canonical({"lock_sha256": lock_sha, "files": files}):
        raise ValueError("Markdown stage inventory mismatch")
    if sealed is not None and sealed != custody({name: [ids[name], None if Path(name) in directories else files.get(name, digest(record))] for name in ids}):
        raise ValueError("Markdown stage differs from its sealed custody record")  # A bound reader uses only the very objects and bytes the writer recorded and the custodian sealed.
    return root, *(root / name for name in binaries(meta)), root / DRIVER


def fetch_ci(artifacts):
    """CI preparation only. The validator and local stager have no download path."""
    from urllib.parse import urlsplit
    from urllib.request import HTTPRedirectHandler, ProxyHandler, build_opener

    class ReleaseRedirect(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            dst = urlsplit(newurl)
            if dst.scheme != "https" or dst.hostname != "release-assets.githubusercontent.com":
                raise ValueError("unexpected Markdown release redirect")
            return super().redirect_request(req, fp, code, msg, headers, newurl)

    artifacts.mkdir()
    client = build_opener(ProxyHandler({}), ReleaseRedirect())
    for name, pin in pins()[1].items():
        filename = artifact_name(name, pin)
        with client.open(pin["url"], timeout=45) as response:
            data = checked(response.read(ARTIFACT_LIMIT + 1), pin["sha256"], filename)
        (artifacts / filename).write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("stage", "fetch-ci"))
    parser.add_argument("artifacts", type=Path)
    parser.add_argument("root", nargs="?", type=Path)
    parser.add_argument("--stage-identity", help=argparse.SUPPRESS)  # Wrapper-issued stage, already held by the wrapper.
    args = parser.parse_args()
    ledger = {}
    try:
        if args.command == "fetch-ci" and args.root is None:
            fetch_ci(args.artifacts)
        elif args.command == "stage" and args.root is not None:
            lock, inventory = stage(args.artifacts, args.root, args.stage_identity, ledger)  # held() proved the issued identity.
            print(f"Markdown stage verified: lock {lock}, inventory {inventory}" + (f", identity {args.stage_identity.upper()}, custody {custody(ledger)}" if args.stage_identity else ""))
        else:
            parser.error("stage requires an absolute root, fetch-ci takes only an artifact directory")
    except (OSError, KeyError, ValueError, tarfile.TarError) as exc:
        if args.stage_identity:  # An issued stage that failed: the writer still says exactly what it did create, so the custodian can undo that and nothing else.
            print(f"Markdown stage partial: custody {custody(ledger)}")
        parser.exit(2, f"Markdown setup: {exc}\n")


if __name__ == "__main__":
    main()

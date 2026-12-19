#!/usr/bin/env python3
"""wheels_check.py - kiem BAO DONG phu thuoc cua thu muc banh xe cho DUNG moi truong may dich.

dung: wheels_check.py <thu muc banh xe> win|linux   -> in JSON {co, thieu}; ma thoat 1 neu thieu.
Vi sao: `pip download --python-version` trong container danh gia dieu kien `python_version` cua goi phu thuoc theo python
cua container, nen bo banh xe r7 lan dau thieu `typing-extensions` (chi can khi python < 3.13) cho Windows 3.12.
Danh gia marker bang moi truong ghi cung o duoi (Windows 3.12.10, WSL 3.14.4), doc Requires-Dist tu METADATA trong banh xe."""
import json, os, re, sys, zipfile

try:
    from packaging.requirements import Requirement
    from packaging.utils import canonicalize_name
except ImportError:
    from pip._vendor.packaging.requirements import Requirement
    from pip._vendor.packaging.utils import canonicalize_name

ENV = {"win": dict(python_version="3.12", python_full_version="3.12.10", sys_platform="win32", platform_system="Windows",
                   os_name="nt", platform_machine="AMD64", implementation_name="cpython", platform_python_implementation="CPython",
                   extra=""),
       "linux": dict(python_version="3.14", python_full_version="3.14.4", sys_platform="linux", platform_system="Linux",
                     os_name="posix", platform_machine="x86_64", implementation_name="cpython", platform_python_implementation="CPython",
                     extra="")}
THE = {"win": ("cp312", "win_amd64"), "linux": ("cp314", "x86_64", "manylinux")}
CAN = ["PyYAML==6.0.3", "jsonschema==4.26.0", "pypdf>=4.0", "cffi", "pypdf==3.17.4"]


def kiem(d, nen):
    have = {}
    for f in sorted(os.listdir(d)):
        with zipfile.ZipFile(os.path.join(d, f)) as z:
            m = [n for n in z.namelist() if n.endswith(".dist-info/METADATA")][0]
            meta = z.read(m).decode("utf-8")
        name = canonicalize_name(re.search(r"^Name: (.+)$", meta, re.M).group(1).strip())
        ver = re.search(r"^Version: (.+)$", meta, re.M).group(1).strip()
        have.setdefault(name, []).append((ver, [x[len("Requires-Dist: "):] for x in meta.splitlines() if x.startswith("Requires-Dist: ")]))
    co, thieu, todo = set(), [], [Requirement(x) for x in CAN]
    while todo:
        r = todo.pop()
        if r.marker and not r.marker.evaluate(ENV[nen]):
            continue
        n = canonicalize_name(r.name)
        hop = [(v, q) for v, q in have.get(n, []) if r.specifier.contains(v, prereleases=True)]
        if not hop:
            thieu.append(str(r))
            continue
        for v, q in hop:
            if (n, v) in co:
                continue
            co.add((n, v))
            todo.extend(Requirement(x) for x in q)
    sai_the = [f for f in sorted(os.listdir(d)) if not f.endswith("-none-any.whl") and not all(t in f for t in THE[nen])]
    return dict(co=sorted(f"{n}=={v}" for n, v in co), thieu=sorted(set(thieu)) + [f"sai the nen: {f}" for f in sai_the])


if __name__ == "__main__":
    kq = kiem(sys.argv[1], sys.argv[2])
    print(json.dumps(kq, ensure_ascii=False))
    sys.exit(1 if kq["thieu"] else 0)

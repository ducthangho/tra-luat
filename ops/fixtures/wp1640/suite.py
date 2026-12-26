"""Offline conformance cases. Run with python -I -B ops/wp1615_lease_wire_test.py."""

import base64
import copy
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wp1615_lease_wire as wire


TEMPLATE = Path(__file__).resolve().parent / "specs/wp1624-local-lease-v2.md"
V11 = "988f8c6458583e367888711d3579f4e84a7ea6e243108e471057d84d5c2844b7"
BEGIN, END = b"WP1624-PIN-V1-BEGIN", b"WP1624-PIN-V1-END"
START, END_TIME = "2032-02-29T12:34:00Z", "2032-02-29T12:34:30Z"
ORDER = ("broker", "gateway")
PROVIDERS = ("claude-code", "antigravity")
SIGNER = dict(registry="owner", grant="dispatcher", revoke="dispatcher", source="source-operator",
              review="reviewer", reconcile="owner", windows="windows", manifest="manifest",
              receipt="admission", **{"vm-acl": "windows", "issuance-request": "consumer",
                                      "status-request": "consumer", "status-response": "status"})


def dump(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("ascii")


def b64(raw):
    return base64.b64encode(raw).decode("ascii")


def envelope(payload, signature):
    return dump({"payload_b64": b64(payload), "sshsig_b64": b64(signature)})


def blob_oid(blob):
    return hashlib.sha1(b"blob " + str(len(blob)).encode() + b"\0" + blob).hexdigest()


class FixtureWire(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template = TEMPLATE.read_bytes()
        if hashlib.sha256(cls.template).hexdigest() != V11:
            raise ValueError("fixture needs the immutable v11 template")
        # Independent oracle from the frozen catalog, never the implementation's field tables.
        rows = re.findall(r"^\| ([\w-]+) \| ([^|\n]*:[^|\n]*) \|$", cls.template.decode(), re.M)
        cls.catalog = {name: dict(word.split(":") for word in fields.split()) for name, fields in rows}
        cls.ns = dict(re.findall(r"^\| ([\w-]+) \| ([\w-]+-v1) \| [^|\n]+ \|$",
                                 cls.template.decode(), re.M))
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.tmp = Path(directory.name)
        cls.env = wire.fixture_environment(directory.name)
        cls.keygen = shutil.which("ssh-keygen")
        if not cls.keygen:
            raise RuntimeError("ssh-keygen fixture dependency missing")
        cls.roles, cls.keys = {}, {}
        for name in sorted(set(SIGNER.values()) | {"second-reviewer", "second-source"}):
            key = cls.tmp / name
            subprocess.run([cls.keygen, "-q", "-t", "ed25519", "-C", "synthetic", "-N", "",
                            "-f", str(key)], check=True, timeout=10, env=cls.env, cwd=cls.tmp)
            public = key.with_suffix(".pub").read_text("ascii").split()[1]
            role = {"second-reviewer": "reviewer", "second-source": "source-operator"}.get(name, name)
            actions = sorted(k for k in cls.ns if SIGNER[k] == role)
            side = ORDER[1] if name == "second-source" else ORDER[0]
            provider = PROVIDERS[name == "second-reviewer"] if role == "reviewer" else ""
            custodian = "pub" if role in ("manifest", "admission", "status") else name
            cls.keys[name] = key
            cls.roles[name] = dict(
                id="wp1598" if role == "consumer" else name, role=role, operator_id=custodian,
                provider=provider, ssh_ed25519=public, fingerprint=hashlib.sha256(
                    base64.b64decode(public)).hexdigest(), actions=actions, revoked=False,
                namespaces=sorted(cls.ns[k] for k in actions), not_before=START, expires=END_TIME,
                hosts=[side] if role in ("source-operator", "windows") else [],
                source_roles=[side] if role == "source-operator" else [])

    def row(self, name, side=0):
        if name == "Role":
            return self.roles["owner"].copy()
        obj = {k: self.sample(k, t, side) for k, t in self.catalog[name].items()}
        if name[0].islower():
            obj.update(schema=name + "-v1", pair="wp1615")
        if name == "registry":
            obj.update(roles=sorted(copy.deepcopy(list(self.roles.values())), key=dump), spec_sha256=V11)
        if name in SIGNER:
            if "signer" in obj:
                obj["signer"] = self.roles[SIGNER[name]]["id"]
            if name in ("grant", "revoke"):
                obj["dispatcher"] = "dispatcher"
        return obj

    def sample(self, field, spec, side):
        if spec in self.catalog:
            return self.row(spec, side)
        if spec.startswith("["):
            element, _, count = spec[1:-1].partition(";")
            if count:
                return [self.row(element, i) for i in range(int(count))]
            if field == "target_classes":
                return ["acl", "config", "hooks", "objects", "owner", "packed-refs", "parents", "reparse", "root"]
            return [] if field == "limits" else [self.sample(field, element, side)]
        if spec == "U":
            return secrets.token_hex(16)
        if spec == "S":
            return {"consumer": "wp1598", "host": ORDER[side], "provider": PROVIDERS[side],
                    "path": "src/file.py"}.get(field, "fixture-" + field)
        return {"H": "a"*64, "O": "f"*40, "N": int(field != "skipped"), "boolean": True,
                "T": END_TIME if field == "expires" else START, "role": ORDER[side],
                "activate-or-ready": "activate", "finalize-or-abandon": "finalize",
                "literal-approve": "approve", "literal-isolated-test": "isolated-test",
                "literal-ISSUED": "ISSUED", "accept-checkout-readback-recovery": "accept",
                "exact-or-prefix": "exact", "publisher-or-consumer": "publisher",
                "literal-refs-heads": "refs/heads/"}[spec]

    def signature(self, payload, name, namespace):
        command = [self.keygen, "-Y", "sign", "-f", str(self.keys[name]), "-n", namespace]
        p = subprocess.run(command, input=payload, capture_output=True, check=True, timeout=10,
                           cwd=self.tmp, env=self.env)
        return base64.b64decode(b"".join(p.stdout.splitlines()[1:-1]), validate=True)

    def signed(self, kind, obj, name=None, namespace=None):
        payload = dump(obj)
        return envelope(payload, self.signature(payload, name or SIGNER[kind], namespace or self.ns[kind]))

    def verify(self, kind, line, role=None, identity=None):
        role = self.roles[SIGNER[kind]] if role is None else role
        return wire.verify_fixture_envelope(kind, line, identity or role["id"], role, self.keygen)

    def test_W01_catalog(self):
        names = [k for k in self.catalog if k[0].islower()]
        self.assertEqual((len(names), len(self.catalog) - len(names), len(self.ns)), (22, 8, 13))
        self.assertEqual(wire.ROWS, self.catalog)
        self.assertEqual(wire.NAMESPACES, self.ns)
        for name in names:
            obj = self.row(name)
            raw = dump(obj)
            with self.subTest(case=name):
                self.assertEqual(wire.encode_record(name, obj), raw)
                self.assertEqual(wire.decode_record(name, raw), obj)
                self.assertEqual(wire.payload_sha256(name, raw), hashlib.sha256(raw).hexdigest())
            for field in obj:
                with self.subTest(case=name + "/missing/" + field), self.assertRaises(ValueError):
                    wire.decode_record(name, dump({k: v for k, v in obj.items() if k != field}))
            for case, change in (("extra", {"namespace": "x"}), ("domain", {"schema": "other-v1"}),
                                 ("pair", {"pair": "WP1615"})):
                with self.subTest(case=name + "/" + case), self.assertRaises(ValueError):
                    wire.decode_record(name, dump(dict(obj, **change)))

    def test_W02_embedded(self):
        containers = {"Base": ("child", ["source"]), "Candidate": ("review", ["candidates", 0]),
                      "Role": ("registry", ["roles", 0]), "Source": ("source", ["source"]),
                      "Path": ("path-scope", ["paths", 0]), "Ref": ("ref-snapshot", ["refs", 0]),
                      "ReviewRef": ("manifest", ["reviews", 0]), "SideHash": ("closure", ["ref_snapshot_digests", 0])}
        for name, (kind, loc) in containers.items():
            for field in ["extra", *self.catalog[name]]:
                obj = self.row(kind)
                node = obj
                for key in loc:
                    node = node[key]
                if field == "extra":
                    node[field] = 1
                else:
                    del node[field]
                with self.subTest(case=name + "/" + field), self.assertRaises(ValueError):
                    wire.decode_record(kind, dump(obj))

    def test_W03_canonical(self):
        kind = "path-scope"
        raw = dump(self.row(kind))
        for i, bad in enumerate((b"\xef\xbb\xbf"+raw, raw+b"\n", raw+b" ", raw.replace(b":", b": ", 1),
                                 raw.replace(b'"kind":', b'"kind":"prefix","kind":'),
                                 raw.replace(b'"pair":', b'"pair":"other","pair":'),
                                 raw.replace(b'"pair"', b'"\\u0070air"'), raw.replace(b"src/", b"src\\/"),
                                 raw.replace(b"src", b"\\u00e9"), raw.replace(b"src", b"\x80"),
                                 raw.replace(b"src", b"\\n"), raw.replace(b"src", b"\x7f"),
                                 json.dumps(self.row(kind), separators=(",", ":")).encode(),
                                 b"["*1500 + b"]"*1500)):
            with self.subTest(case=i), self.assertRaises(ValueError):
                wire.decode_record(kind, bad)
        obj = dict(self.row("issuance-request"), manifest_sha256="d"*64)
        for i, number in enumerate((b"-0", b"-1", b"01", b"1e0", b"1.0", b"null", b"true", b"NaN",
                                    b"9007199254740992")):
            with self.subTest(case="number-"+str(i)), self.assertRaises(ValueError):
                wire.decode_record("issuance-request", dump(obj).replace(b'"generation":1', b'"generation":'+number))
        for n in (0, 2**53-1):
            obj["generation"] = n
            self.assertEqual(wire.encode_record("issuance-request", obj), dump(obj))
        obj = dict(self.row("synthetic-intent"), action='a"b\\c')
        self.assertEqual(wire.decode_record("synthetic-intent", dump(obj)), obj)

    def test_W04_field_vectors(self):
        cases = [
            ("status-request", "status_nonce", "f"*31), ("grant", "transaction_id", "G"*32),
            ("manifest", "cli_tree", "A"*40), ("closure", "scope_sha256", "0"*65),
            ("child", "executor_sid", ""), ("receipt", "purpose", "live"),
            ("review", "verdict", "reject"), ("review", "provider", "other"), ("review", "clean", 1),
            ("grant", "not_before", "2032-02-30T00:00:00Z"), ("revoke", "created_at", "2032-02-29T12:34:60Z"),
            ("source", "stage", "active"), ("reconcile", "action", "approve"),
            ("status-response", "state", "ACTIVE"), ("status-response", "use", "land"),
            ("issuance-request", "consumer", "WP1598"), ("synthetic-intent", "ledger", "other"),
            ("scan-definition", "ref_prefix", "refs/"), ("scan-definition", "target_classes", ["root"]),
            ("windows", "passed", 0), ("windows", "skipped", 1), ("path-scope", "role", "other")]
        for i, (kind, key, bad) in enumerate(cases):
            with self.subTest(case=f"{i}-{kind}/{key}"), self.assertRaises(ValueError):
                wire.decode_record(kind, dump(dict(self.row(kind), **{key: bad})))

    def test_W05_arrays(self):
        for kind, field in (("registry", "sources"), ("grant", "sources"), ("review", "candidates"),
                            ("manifest", "reviews"), ("ready", "lease_digests"), ("closure", "ref_snapshot_digests")):
            obj = self.row(kind)
            a, b = obj[field]
            for i, items in enumerate(([b, a], [a, a], [a], [a, b, b], {})):
                with self.subTest(case=f"{kind}/{field}/{i}"), self.assertRaises(ValueError):
                    wire.decode_record(kind, dump(dict(obj, **{field: items})))
        for kind, field in (("path-scope", "paths"), ("ref-snapshot", "refs"), ("registry", "roles")):
            with self.subTest(case=kind + "/empty"), self.assertRaises(ValueError):
                wire.decode_record(kind, dump(dict(self.row(kind), **{field: []})))
        for i, limits in enumerate((["z", "a"], ["a", "a"], [""], "a")):
            with self.subTest(case=f"limits/{i}"), self.assertRaises(ValueError):
                wire.decode_record("review", dump(dict(self.row("review"), limits=limits)))

    def test_W06_limits(self):
        kind = "synthetic-intent"
        obj = self.row(kind)
        obj["action"] += "a" * (262144 - len(dump(obj)))
        self.assertEqual(len(wire.encode_record(kind, obj)), 262144)
        self.assertEqual(wire.decode_record(kind, dump(obj)), obj)
        obj["action"] += "a"
        with self.assertRaises(ValueError):
            wire.encode_record(kind, obj)
        with self.assertRaises(ValueError):
            wire.decode_record(kind, dump(obj))
        for n, reason in ((524288, "envelope fields"), (524289, "wire size")):
            raw = b'{"s":"' + b"x"*(n-8) + b'"}'
            with self.subTest(case=n), self.assertRaisesRegex(ValueError, reason):
                wire.envelope_sha256("registry", raw)

    def test_W07_signed_rows(self):
        for kind in self.ns:
            obj = self.row(kind)
            line = self.signed(kind, obj)
            with self.subTest(case=kind):
                self.assertEqual(self.verify(kind, line), obj)
                self.assertEqual(wire.envelope_sha256(kind, line), hashlib.sha256(line).hexdigest())
                self.assertNotEqual(wire.envelope_sha256(kind, line), wire.payload_sha256(kind, dump(obj)))
            wrong = next(ns for ns in self.ns.values() if ns != self.ns[kind])
            with self.subTest(case=kind+"/namespace"), self.assertRaisesRegex(ValueError, "framing"):
                self.verify(kind, self.signed(kind, obj, namespace=wrong))
        with self.assertRaises(ValueError):
            wire.envelope_sha256("ready", line)

    def test_W08_signature(self):
        kind = "status-request"
        obj = self.row(kind)
        payload = dump(obj)
        sig = self.signature(payload, "consumer", self.ns[kind])
        pos = sig.index(b"sha512")
        for i, bad in enumerate((sig[1:], sig+b"x", sig[:-1], sig[:9]+b"\x02"+sig[10:],
                                 sig[:10]+b"\0\0\0\x32"+sig[14:], sig.replace(b"sha512", b"sha256"),
                                 sig[:pos-8]+b"\0\0\0\1X"+sig[pos-4:],
                                 sig.replace(b"ssh-ed25519", b"rsa-ed25519"), sig[:-1]+bytes([sig[-1]^1]))):
            with self.subTest(case=i), self.assertRaises(ValueError):
                self.verify(kind, envelope(payload, bad))
        with self.assertRaisesRegex(ValueError, "verification"):
            self.verify(kind, envelope(dump(dict(obj, generation=2)), sig))
        with self.assertRaisesRegex(ValueError, "enrolled signer key"):
            self.verify(kind, self.signed(kind, obj, name="owner"))

    def test_W09_binding(self):
        for kind, field, bad in (("grant", "dispatcher", "owner"), ("review", "provider", "antigravity"),
                                 ("source", "source", self.row("Source", 1)), ("windows", "host", "other")):
            with self.subTest(case=kind), self.assertRaises(ValueError):
                self.verify(kind, self.signed(kind, dict(self.row(kind), **{field: bad})))
        kind = "registry"
        line = self.signed(kind, self.row(kind))
        role = self.roles["owner"]
        for key, bad in (("role", "dispatcher"), ("actions", ["reconcile"]), ("namespaces", ["other"]),
                         ("revoked", True), ("ssh_ed25519", "ssh-ed25519 " + role["ssh_ed25519"]),
                         ("fingerprint", "a"*64), ("hosts", ["b", "a"]), ("provider", "claude-code")):
            with self.subTest(case=key), self.assertRaises(ValueError):
                self.verify(kind, line, dict(role, **{key: bad}))
        with self.assertRaises(ValueError):
            self.verify(kind, line, identity="OWNER")

    def test_W10_envelope(self):
        kind = "review"
        env = json.loads(self.signed(kind, self.row(kind)))
        for field in env:
            for i, bad in enumerate(("Zh==", "Zg", "Zg==\n", "____", "Zg===", "")):
                with self.subTest(case=f"{field}/{i}"), self.assertRaises(ValueError):
                    wire.envelope_sha256(kind, dump(dict(env, **{field: bad})))
            with self.subTest(case=field+"/missing"), self.assertRaises(ValueError):
                wire.envelope_sha256(kind, dump({k: v for k, v in env.items() if k != field}))
        for bad in (dump(dict(env, extra=1)), dump(env)+b"\n", dump(env).replace(b"{", b'{"sshsig_b64":"x",', 1)):
            with self.assertRaises(ValueError):
                wire.envelope_sha256(kind, bad)

    def test_W11_pin(self):
        self.assertIn(BEGIN+b"\n"+END+b"\n", self.template)
        line = self.signed("registry", self.row("registry"))
        blob = self.template.replace(BEGIN+b"\n", BEGIN+b"\n"+line+b"\n")
        self.assertEqual(wire.unframe_pin(blob, blob_oid(blob), V11), line)
        for i, bad in enumerate((self.template, b"\xef\xbb\xbf"+blob, b"\xff"+blob, blob.replace(b"\n", b"\r\n"),
                                 blob+b"x", blob+END, blob+BEGIN, blob.replace(BEGIN, END),
                                 blob.replace(END, b" "+END), blob.replace(line, line+b"\n"),
                                 blob.replace(line, b"x"*524289), blob.replace(line, self.signed("grant", self.row("grant"))))):
            with self.subTest(case=i), self.assertRaises(ValueError):
                wire.unframe_pin(bad, blob_oid(bad), V11)
        with self.assertRaisesRegex(ValueError, "OID"):
            wire.unframe_pin(blob, blob_oid(self.template), V11)
        other = self.signed("registry", dict(self.row("registry"), spec_sha256="0"*64))
        bad = blob.replace(line, other)
        with self.assertRaisesRegex(ValueError, "registry template digest"):
            wire.unframe_pin(bad, blob_oid(bad), V11)

    def test_W12_intervals(self):
        limits = {30: ("issuance-request", "status-request", "status-response", "reconcile", "revoke"),
                  300: ("source", "vm-acl"), 86400: ("review", "windows", "grant", "child", "manifest",
                                                     "ready", "receipt")}
        start = dt.datetime.strptime(START, "%Y-%m-%dT%H:%M:%SZ")
        for limit, kinds in limits.items():
            for kind in kinds:
                for seconds in (-1, 0, limit, limit + 1):
                    end = (start + dt.timedelta(seconds=seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")
                    obj = dict(self.row(kind), expires=end)
                    with self.subTest(case=f"{kind}/{seconds}"):
                        if seconds == limit:
                            self.assertEqual(wire.decode_record(kind, dump(obj)), obj)
                        else:
                            with self.assertRaises(ValueError):
                                wire.decode_record(kind, dump(obj))
        for use in ("accept", "checkout", "recovery", "readback"):
            obj = dict(self.row("status-request"), use=use)
            with self.subTest(case=use):
                self.assertEqual(self.verify("status-request", self.signed("status-request", obj)), obj)

    def test_W13_path_spelling(self):
        obj = self.row("path-scope")
        for path in ("/abs", "a//b", ".", "../x", "a:b", "a\\b", "a/", "a. ", ".GIT/x",
                     ".gitmodules", ".gitattributes", "AUX.txt", "com1.foo", "COM0", "LPT0",
                     "src/cOm0.txt", "lPt0 .log", "x~1", "a"*241):
            obj["paths"][0]["path"] = path
            with self.subTest(case=path[:24]), self.assertRaises(ValueError):
                wire.decode_record("path-scope", dump(obj))
        for path in ("src/a b/file-1.py", "a"*240):
            obj["paths"][0].update(path=path, kind="prefix")
            self.assertEqual(wire.decode_record("path-scope", dump(obj)), obj)
        obj["paths"] = [dict(kind="exact", path=p) for p in ("Src/a", "src/b")]
        with self.assertRaisesRegex(ValueError, "path case collision"):
            wire.decode_record("path-scope", dump(obj))

    def test_W14_pad_bits(self):
        kind = "synthetic-intent"
        with self.assertRaisesRegex(ValueError, "unsigned"):
            wire.envelope_sha256(kind, b"{}")
        kind = "review"
        obj = self.row(kind)
        while len(dump(obj)) % 3 == 0:
            obj["run_id"] += "x"
        env = json.loads(self.signed(kind, obj))
        alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
        value = env["payload_b64"].rstrip("=")
        changed = value[:-1] + alphabet[alphabet.index(value[-1]) + 1]
        changed += "=" * (len(env["payload_b64"]) - len(value))
        self.assertEqual(base64.b64decode(changed), dump(obj))
        with self.assertRaisesRegex(ValueError, "noncanonical base64"):
            self.verify(kind, dump(dict(env, payload_b64=changed)))


if __name__ == "__main__":
    unittest.main(verbosity=2)

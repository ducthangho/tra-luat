"""WP1633 common controls. Run with python -I -B.

The wrapper pins absolute external paths in WP1633_SSH_KEYGEN and WP1633_TEMP.
"""

import sys

if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("WP1633 accepts no script arguments")
    if not (sys.flags.isolated and sys.flags.dont_write_bytecode):
        raise SystemExit("WP1633 requires python -I -B")

import base64
import binascii
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


# Copy only fixed OpenSSH diagnostics and fixture names from the captured streams.
# Paths, key blobs, fingerprints and arbitrary child output are never safe to echo.
_SAFE_DIAGNOSTIC = re.compile(
    r'(?:Saving key "fixture" failed: |Load key "fixture": '
    r"|Signature verification failed: |Couldn't verify signature: )?"
    r"(?:permission denied|no such file or directory|invalid format|bad permissions"
    r"|incorrect passphrase|error in libcrypto|invalid argument|operation not permitted"
    r"|unknown option|unsupported algorithm|invalid key length|unknown key type"
    r"|incorrect signature|namespace does not match|could not verify signature\.|signing failed"
    r'|Good "wp1633-test" signature for fixture)',
    re.ASCII | re.IGNORECASE,
)


def _diagnostic_excerpt(data):
    if not data:
        return "<empty>"
    decoded = data[:2048].decode("utf-8", errors="replace")
    excerpt = " | ".join(match.group() for match in _SAFE_DIAGNOSTIC.finditer(decoded))[:256]
    return f"{len(data)} bytes, {excerpt or '<withheld>'}"


class WireControls(unittest.TestCase):
    def test_C01_json_bytes(self):
        value = {"z": ["a", 2], "a": "x"}
        expected = b'{"a":"x","z":["a",2]}'
        encoded = json.dumps(value, separators=(",", ":"), sort_keys=True).encode("utf-8")
        self.assertEqual(encoded, expected)
        self.assertEqual(json.loads(encoded), value)

    def test_C02_sha256(self):
        expected = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        self.assertEqual(hashlib.sha256(b"abc").hexdigest(), expected)

    def test_C03_base64(self):
        self.assertEqual(base64.b64encode(b"a"), b"YQ==")
        self.assertEqual(base64.b64decode(b"YQ==", validate=True), b"a")
        with self.assertRaises(binascii.Error):
            base64.b64decode(b"YQ==!", validate=True)

    def test_C04_sshsig(self):
        executable = os.environ.get("WP1633_SSH_KEYGEN")
        self.assertTrue(executable, "WP1633_SSH_KEYGEN is required")
        self.assertTrue(Path(executable).is_absolute(), "ssh-keygen must have an absolute path")
        ssh_keygen = Path(executable).resolve(strict=True)
        self.assertTrue(ssh_keygen.is_file(), "ssh-keygen must be a file")
        checkout = Path.cwd().resolve()
        self.assertFalse(ssh_keygen.is_relative_to(checkout), "ssh-keygen must be external")

        temp_parent = os.environ.get("WP1633_TEMP")
        self.assertTrue(temp_parent and Path(temp_parent).is_absolute(),
                        "WP1633_TEMP must be an absolute external directory")
        parent = Path(temp_parent).resolve(strict=True)
        self.assertTrue(parent.is_dir(), "WP1633_TEMP must be a directory")
        self.assertFalse(parent.is_relative_to(checkout), "temp path must be outside the checkout")

        with tempfile.TemporaryDirectory(prefix="wp1633-", dir=parent) as directory:
            root = Path(directory)
            program_data = root / "ProgramData"
            home = root / "home"
            temp = root / "tmp"
            # Win32 OpenSSH selects the system agent pipe if SSH_AUTH_SOCK is unset.
            agent_socket = root / "no-agent"
            if os.name == "nt":
                # Win32-OpenSSH copies this path into sockaddr_un.sun_path[108].
                self.assertLess(len(os.fsencode(agent_socket)), 108,
                                "WP1633_TEMP is too long for the scratch agent socket")
            program_data.mkdir()
            home.mkdir()
            temp.mkdir()
            env = {
                "PROGRAMDATA": str(program_data),
                "HOME": str(home),
                "USERPROFILE": str(home),
                "TEMP": str(temp),
                "TMP": str(temp),
                "TMPDIR": str(temp),
                "SSH_AUTH_SOCK": str(agent_socket),
            }
            if os.name == "nt":
                # Windows os.environ looks up keys case-insensitively. Pass only the OS root.
                env["SYSTEMROOT"] = os.environ["SYSTEMROOT"]

            print(f"ssh-keygen executable={ssh_keygen}", flush=True)

            def run(step, *args, payload=b""):
                self.assertFalse(os.path.lexists(agent_socket), "scratch agent socket must be absent")
                result = subprocess.run(
                    [ssh_keygen, *args], input=payload, cwd=root, env=env,
                    capture_output=True, timeout=15, check=False,
                )
                print(f"ssh-keygen {step} rc={result.returncode}", flush=True)
                return result

            def check(condition, result, message):
                if not condition:
                    self.fail(f"{message} (rc={result.returncode}, "
                              f"stdout={_diagnostic_excerpt(result.stdout)}, "
                              f"stderr={_diagnostic_excerpt(result.stderr)})")

            generated = run(
                "keygen", "-q", "-t", "ed25519", "-N", "", "-C", "fixture", "-f", "fixture"
            )
            check(generated.returncode == 0, generated, "disposable key generation failed")
            (root / "allowed").write_bytes(b"fixture " + (root / "fixture.pub").read_bytes())

            payload = b'{"test":"wp1633"}'
            namespace = "wp1633-test"
            (root / "payload").write_bytes(payload)
            signed = run("sign", "-Y", "sign", "-f", "fixture", "-n", namespace, "payload")
            check(signed.returncode == 0, signed, "fixture signing failed")

            verify = ("-Y", "verify", "-f", "allowed", "-I", "fixture", "-s", "payload.sig")
            accepted = run("correct", *verify, "-n", namespace, payload=payload)
            check(accepted.returncode == 0, accepted, "valid signature rejected")
            positive = b'Good "wp1633-test" signature for fixture '
            check(positive in accepted.stdout, accepted, "missing positive signature diagnostic")
            print(f"correct stdout_match={positive.decode('ascii').rstrip()}", flush=True)
            namespace_mismatch = b"namespace does not match"
            for label, ns, data, reason in (
                ("wrong-payload", namespace, b"other", b"incorrect signature"),
                ("wrong-namespace", "other-test", payload, namespace_mismatch),
            ):
                with self.subTest(control=label):
                    rejected = run(label, *verify, "-n", ns, payload=data)
                    stderr = rejected.stderr.lower()
                    check(rejected.returncode > 0, rejected, "expected signature rejection")
                    check(reason in stderr, rejected, f"missing {label} diagnostic")
                    if label == "wrong-payload":
                        check(namespace_mismatch not in stderr, rejected,
                              "wrong-payload verification also reported a namespace mismatch")
                    print(f"{label} stderr_match={reason.decode('ascii')}", flush=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)

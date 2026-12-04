"""WP1633 common controls. Run with python -I -B and an external temp directory.

Set WP1633_SSH_KEYGEN to the absolute ssh-keygen executable pinned by the wrapper.
"""

import base64
import binascii
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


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
        if executable is None:
            executable = shutil.which("ssh-keygen")
        self.assertIsNotNone(executable, "ssh-keygen is required")
        self.assertTrue(Path(executable).is_absolute(), "ssh-keygen must have an absolute path")
        ssh_keygen = Path(executable).resolve(strict=True)
        checkout = Path.cwd().resolve()
        self.assertFalse(ssh_keygen.is_relative_to(checkout), "ssh-keygen must be external")

        # Choose the parent explicitly. tempfile's default may probe the current directory.
        temp_parent = os.environ.get("TMPDIR") or os.environ.get("TEMP") or os.environ.get("TMP")
        if temp_parent is None and os.name == "posix":
            temp_parent = "/tmp"
        self.assertTrue(temp_parent and Path(temp_parent).is_absolute(), "external temp path required")
        parent = Path(temp_parent).resolve(strict=True)
        self.assertFalse(parent.is_relative_to(checkout), "temp path must be outside the checkout")

        with tempfile.TemporaryDirectory(prefix="wp1633-", dir=parent) as directory:
            root = Path(directory)
            program_data = root / "ProgramData"
            program_data.mkdir()
            env = {**os.environ, "ProgramData": str(program_data)}
            env.pop("SSH_AUTH_SOCK", None)

            def run(step, *args, payload=b""):
                result = subprocess.run(
                    [ssh_keygen, *args], input=payload, cwd=root, env=env,
                    capture_output=True, timeout=15, check=False,
                )
                print(f"ssh-keygen {step} rc={result.returncode}", flush=True)
                return result

            generated = run(
                "keygen", "-q", "-t", "ed25519", "-N", "", "-C", "fixture", "-f", "fixture"
            )
            self.assertEqual(generated.returncode, 0, generated.stderr)
            (root / "allowed").write_bytes(b"fixture " + (root / "fixture.pub").read_bytes())

            payload = b'{"test":"wp1633"}'
            namespace = "wp1633-test"
            (root / "payload").write_bytes(payload)
            signed = run("sign", "-Y", "sign", "-f", "fixture", "-n", namespace, "payload")
            self.assertEqual(signed.returncode, 0, signed.stderr)

            verify = ("-Y", "verify", "-f", "allowed", "-I", "fixture", "-s", "payload.sig")
            accepted = run("correct", *verify, "-n", namespace, payload=payload)
            self.assertEqual(accepted.returncode, 0, accepted.stderr)
            self.assertIn(b'Good "wp1633-test" signature for fixture ', accepted.stdout)
            for label, ns, data, reason in (
                ("wrong-payload", namespace, b"other", b"incorrect signature"),
                ("wrong-namespace", "other-test", payload, b"namespace does not match"),
            ):
                with self.subTest(control=label):
                    rejected = run(label, *verify, "-n", ns, payload=data)
                    self.assertGreater(rejected.returncode, 0, rejected.stdout)
                    self.assertIn(reason, rejected.stderr.lower(), rejected.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)

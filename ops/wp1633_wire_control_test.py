"""WP1633 common controls. Run with python -I -B.

The wrapper pins absolute external paths in WP1633_SSH_KEYGEN and WP1633_TEMP.
"""

import sys

if __name__ == "__main__" and not (sys.flags.isolated and sys.flags.dont_write_bytecode):
    raise SystemExit("WP1633 requires python -I -B")

import base64
import binascii
import hashlib
import json
import os
from pathlib import Path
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

            generated = run(
                "keygen", "-q", "-t", "ed25519", "-N", "", "-C", "fixture", "-f", "fixture"
            )
            self.assertEqual(generated.returncode, 0, "disposable key generation failed")
            (root / "allowed").write_bytes(b"fixture " + (root / "fixture.pub").read_bytes())

            payload = b'{"test":"wp1633"}'
            namespace = "wp1633-test"
            (root / "payload").write_bytes(payload)
            signed = run("sign", "-Y", "sign", "-f", "fixture", "-n", namespace, "payload")
            self.assertEqual(signed.returncode, 0, "fixture signing failed")

            verify = ("-Y", "verify", "-f", "allowed", "-I", "fixture", "-s", "payload.sig")
            accepted = run("correct", *verify, "-n", namespace, payload=payload)
            self.assertEqual(accepted.returncode, 0, "valid signature rejected")
            positive = b'Good "wp1633-test" signature for fixture '
            self.assertTrue(positive in accepted.stdout, "missing positive signature diagnostic")
            print(f"correct stdout_match={positive.decode('ascii').rstrip()}", flush=True)
            for label, ns, data, reason in (
                ("wrong-payload", namespace, b"other", b"incorrect signature"),
                ("wrong-namespace", "other-test", payload, b"namespace does not match"),
            ):
                with self.subTest(control=label):
                    rejected = run(label, *verify, "-n", ns, payload=data)
                    self.assertGreater(rejected.returncode, 0, "expected signature rejection")
                    self.assertTrue(reason in rejected.stderr.lower(), f"missing {label} diagnostic")
                    print(f"{label} stderr_match={reason.decode('ascii')}", flush=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)

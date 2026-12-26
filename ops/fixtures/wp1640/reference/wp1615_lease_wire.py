"""Offline WP1624 v11 record encoding and synthetic SSHSIG verification."""

import base64
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import textwrap


PAYLOAD_LIMIT = 256 * 1024
ENVELOPE_LIMIT = 512 * 1024
BEGIN = b"WP1624-PIN-V1-BEGIN"
END = b"WP1624-PIN-V1-END"
SIDES = ("broker", "gateway")
PROVIDERS = ("claude-code", "antigravity")
TARGETS = ["acl", "config", "hooks", "objects", "owner", "packed-refs", "parents", "reparse", "root"]

# Complete v11 rows. Embedded row names start with a capital letter.
_FIELDS = {
    "Base": "role:role repo_id:N ref:S base:O base_tree:O",
    "Candidate": "source:Base commit:O tree:O bundle_sha256:H path_scope_sha256:H",
    "Role": (
        "id:S role:role-kind operator_id:S provider:provider-label-or-empty "
        "source_roles:[role] ssh_ed25519:S fingerprint:H namespaces:[S] actions:[S] "
        "hosts:[S] not_before:T expires:T revoked:boolean"
    ),
    "Source": (
        "base:Base host:S volume_id:S file_id:S baseline_bundle_sha256:H canonical_path:S "
        "executor_sid:S"
    ),
    "Path": "kind:exact-or-prefix path:S",
    "Ref": "ref:S oid:O",
    "ReviewRef": "provider:S signer:S envelope_sha256:H",
    "SideHash": "role:role digest:H",
    "registry": (
        "publisher_id:S publisher_sid:S publisher_token_allowlist_sha256:H consumer_sid:S "
        "executor_sid:S executor_operator_id:S executor_token_allowlist_sha256:H "
        "consumer_token_allowlist_sha256:H ancestry_budget:N scan_definition_sha256:H "
        "witness_config_sha256:H clock_config_sha256:H packet_spec_sha256:H "
        "fixture_sha256:H required_windows_cases:N repo_id:N protected_ref:S bootstrap:O "
        "epoch:N spec_sha256:H sources:[Source;2] roles:[Role] cli_commit:O cli_tree:O "
        "w32time_reference:S not_before:T expires:T"
    ),
    "grant": (
        "vm_acl_envelope_sha256:H closure_sha256:H dispatcher:S generation:N "
        "transaction_id:U grant_nonce:U scope_sha256:H pin_oid:O pin_epoch:N "
        "registry_digest:H spec_sha256:H sources:[Base;2] executor_sid:S not_before:T "
        "expires:T"
    ),
    "revoke": (
        "grant_nonce:U dispatcher:S generation:N transaction_id:U revoke_nonce:U "
        "grant_digest:H pin_oid:O pin_epoch:N registry_digest:H created_at:T expires:T"
    ),
    "source": (
        "stage:activate-or-ready pin_epoch:N registry_digest:H grant_digest:H signer:S "
        "source:Source snapshot_sha256:H acl_sha256:H token_sha256:H commands_rc_sha256:H "
        "generation:N transaction_id:U challenge:U sampled_at:T expires:T"
    ),
    "review": (
        "transaction_id:U pin_epoch:N registry_digest:H spec_sha256:H sampled_at:T "
        "expires:T signer:S provider:S run_id:S prompt_sha256:H candidates:[Candidate;2] "
        "cli_commit:O cli_tree:O scope_sha256:H generation:N verdict:literal-approve "
        "stdout_sha256:H clean:boolean provenance_sha256:H limits:[S]"
    ),
    "reconcile": (
        "prior_sha256:H result_sha256:H signer:S witness_version:N intent_sha256:H "
        "publisher_ledger_sha256:H consumer_ledger_sha256:H publisher_max:N consumer_max:N "
        "pin_epoch:N action:finalize-or-abandon created_at:T expires:T nonce:U"
    ),
    "vm-acl": (
        "signer:S host:S transaction_id:U generation:N pin_epoch:N registry_digest:H "
        "executor_sid:S token_sha256:H acl_sha256:H commands_rc_sha256:H sampled_at:T "
        "expires:T"
    ),
    "windows": (
        "transaction_id:U pin_epoch:N registry_digest:H spec_sha256:H sampled_at:T "
        "expires:T signer:S host:S candidates:[Candidate;2] cli_commit:O cli_tree:O "
        "fixture_sha256:H commands_rc_sha256:H log_sha256:H required:N passed:N skipped:N "
        "generation:N limits:[S]"
    ),
    "manifest": (
        "grant_digest:H scope_sha256:H closure_sha256:H not_before:T generation:N "
        "transaction_id:U pin_oid:O pin_epoch:N registry_digest:H spec_sha256:H "
        "executor_sid:S candidates:[Candidate;2] cli_commit:O cli_tree:O "
        "reviews:[ReviewRef;2] windows_envelope_sha256:H expires:T"
    ),
    "receipt": (
        "purpose:literal-isolated-test not_before:T generation:N transaction_id:U "
        "grant_nonce:U issuance_nonce:U dispatcher:S publisher:S consumer:S pin_oid:O "
        "pin_epoch:N registry_digest:H manifest_sha256:H ready_digest:H decision_id:U "
        "issued_at:T expires:T"
    ),
    "issuance-request": (
        "consumer:S generation:N transaction_id:U manifest_sha256:H issuance_nonce:U "
        "created_at:T expires:T"
    ),
    "status-request": (
        "use:accept-checkout-readback-recovery consumer:S generation:N transaction_id:U "
        "manifest_sha256:H status_nonce:U created_at:T expires:T"
    ),
    "status-response": (
        "use:accept-checkout-readback-recovery purpose:literal-isolated-test publisher:S "
        "consumer:S generation:N transaction_id:U status_nonce:U manifest_sha256:H "
        "ready_digest:H receipt_envelope_sha256:H state:literal-ISSUED pin_oid:O "
        "pin_epoch:N registry_digest:H sampled_at:T expires:T"
    ),
    "child": (
        "generation:N transaction_id:U source:Base grant_digest:H "
        "effective_write_scope_sha256:H executor_sid:S not_before:T expires:T"
    ),
    "ready": (
        "generation:N transaction_id:U lease_digests:[SideHash;2] "
        "source_envelope_digests:[SideHash;2] manifest_sha256:H registry_digest:H "
        "not_before:T expires:T"
    ),
    "path-scope": "role:role paths:[Path]",
    "effective-scope": "sides:[SideHash;2]",
    "ref-snapshot": "source:Base refs:[Ref]",
    "synthetic-intent": (
        "ledger:publisher-or-consumer epoch:N generation:N transaction_id:U action:S "
        "request_sha256:H prior_sha256:H result_sha256:H"
    ),
    "synthetic-ledger-state": "ledger:publisher-or-consumer epoch:N generation:N revision:N state_sha256:H",
    "scan-definition": "ref_prefix:literal-refs-heads target_classes:[S]",
    "closure": "scope_sha256:H ref_snapshot_digests:[SideHash;2] packet_spec_sha256:H",
}
ROWS = {name: dict(field.split(":") for field in fields.split()) for name, fields in _FIELDS.items()}
NAMESPACES = {
    "registry": "tra-luat-wp1624-owner-pin-v1",
    "grant": "tra-luat-wp1624-dispatch-v1",
    "revoke": "tra-luat-wp1624-revoke-v1",
    "source": "tra-luat-wp1624-source-v1",
    "review": "tra-luat-wp1624-review-v1",
    "reconcile": "tra-luat-wp1624-owner-reconcile-v1",
    "vm-acl": "tra-luat-wp1624-vm-acl-v1",
    "windows": "tra-luat-wp1624-windows-v1",
    "manifest": "tra-luat-wp1615-manifest-v1",
    "receipt": "wp1615-admission-receipt-v1",
    "issuance-request": "tra-luat-wp1624-issuance-request-v1",
    "status-request": "tra-luat-wp1624-status-request-v1",
    "status-response": "tra-luat-wp1624-status-response-v1",
}
SIGNING_ROLES = {
    "registry": "owner", "grant": "dispatcher", "revoke": "dispatcher", "source": "source-operator",
    "review": "reviewer", "reconcile": "owner", "vm-acl": "windows", "windows": "windows",
    "manifest": "manifest", "receipt": "admission", "issuance-request": "consumer",
    "status-request": "consumer", "status-response": "status",
}


ENUMS = {
    "role": SIDES,
    "role-kind": ("owner", "dispatcher", "manifest", "admission", "status", "source-operator",
                  "reviewer", "windows", "consumer"),
    "provider-label-or-empty": ("", *PROVIDERS),
    "exact-or-prefix": ("exact", "prefix"),
    "activate-or-ready": ("activate", "ready"),
    "finalize-or-abandon": ("finalize", "abandon"),
    "accept-checkout-readback-recovery": ("accept", "checkout", "readback", "recovery"),
    "publisher-or-consumer": ("publisher", "consumer"),
    "literal-approve": ("approve",),
    "literal-isolated-test": ("isolated-test",),
    "literal-ISSUED": ("ISSUED",),
    "literal-refs-heads": ("refs/heads/",),
}
HEX_WIDTH = {"H": 64, "O": 40, "U": 32}
WINDOWS_SECONDS = {
    "grant": 86400, "child": 86400, "manifest": 86400, "ready": 86400, "receipt": 86400,
    "review": 86400, "windows": 86400, "source": 300, "vm-acl": 300, "reconcile": 30,
    "revoke": 30, "issuance-request": 30, "status-request": 30, "status-response": 30,
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def _dump(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def _check_value(value):
    if type(value) is dict:
        for key, item in value.items():
            require(type(key) is str, "object key")
            _check_value(key)
            _check_value(item)
    elif type(value) is list:
        for item in value:
            _check_value(item)
    elif type(value) is str:
        require(value.isascii() and value.isprintable(), "non-printable string")
    elif type(value) is not bool:
        require(type(value) is int and 0 <= value < 2**53, "invalid scalar")


def _read_object(raw, limit):
    require(type(raw) is bytes and len(raw) <= limit, "wire size/type")
    try:
        obj = json.loads(raw.decode("ascii"))
        require(type(obj) is dict, "expected object")
        _check_value(obj)
        # Discarded duplicate keys, including nested ones, cannot round-trip.
        require(_dump(obj) == raw, "noncanonical JSON")
    except RecursionError as exc:
        raise ValueError("wire nesting") from exc
    return obj


def _unbase64(value):
    require(type(value) is str and value, "expected base64")
    raw = base64.b64decode(value, validate=True)
    require(base64.b64encode(raw).decode("ascii") == value, "noncanonical base64")
    return raw


def _utc(value):
    require(type(value) is str and re.fullmatch(r"[0-9]{4}(-[0-9]{2}){2}T[0-9]{2}(:[0-9]{2}){2}Z",
                                                value), "UTC syntax")
    return dt.datetime.fromisoformat(value[:-1] + "+00:00")


def _ssh_string(raw):
    return len(raw).to_bytes(4, "big") + raw


ALGORITHM = _ssh_string(b"ssh-ed25519")
KEY_SIZE = len(ALGORITHM) + 4 + 32
SSHSIG = b"SSHSIG\0\0\0\1"


def _key_blob(key):
    require(len(key) == KEY_SIZE and key == ALGORITHM + _ssh_string(key[-32:]), "Ed25519 key blob")
    return key


def _check_list(field, spec, items):
    require(type(items) is list, field + " array")
    item_type, _, count = spec[1:-1].partition(";")
    if count:
        require(len(items) == int(count), field + " cardinality")
    else:
        require(items or field in ("hosts", "source_roles", "limits"), field + " empty")
    for item in items:
        _check_type(field, item_type, item)
    if not count:
        keys = [_dump(item) for item in items]
        require(all(a < b for a, b in zip(keys, keys[1:])), field + " set order/duplicate")
    elif item_type == "ReviewRef":
        require(tuple(item["provider"] for item in items) == PROVIDERS, field + " review order")
    else:
        nested = {"Source": "base", "Candidate": "source"}.get(item_type)
        for side, item in zip(SIDES, items):
            base = item[nested] if nested else item
            require(base["role"] == side, field + " side order")


def _check_type(field, spec, value):
    if spec in ROWS:
        _check_row(spec, value)
    elif spec.startswith("["):
        _check_list(field, spec, value)
    elif spec == "S":
        require(type(value) is str and value, field + " string")
    elif spec == "N":
        require(type(value) is int, field + " integer")
    elif spec == "boolean":
        require(type(value) is bool, field + " boolean")
    elif spec == "T":
        _utc(value)
    elif spec in HEX_WIDTH:
        require(type(value) is str and len(value) == HEX_WIDTH[spec] and
                re.fullmatch("[0-9a-f]+", value), field + " hex")
    else:
        require(value in ENUMS[spec], field + " enum")


def _check_path(path):
    require(len(path) <= 240 and re.fullmatch(r"[a-zA-Z0-9._ /-]+", path), "path spelling")
    for part in path.lower().split("/"):
        require(part and not part.endswith((".", " ")) and
                part not in (".git", ".gitmodules", ".gitattributes"), "path component")
        stem = part.partition(".")[0].rstrip(" ")
        require(not re.fullmatch(r"con|prn|aux|nul|com[0-9]|lpt[0-9]", stem), "device path")


def _check_row(kind, obj):
    fields = ROWS[kind]
    expected = fields.keys()
    if kind[0].islower():
        expected = expected | {"schema", "pair"}
    require(type(obj) is dict and obj.keys() == expected, kind + " fields")
    if "schema" in expected:
        require((obj["schema"], obj["pair"]) == (kind + "-v1", "wp1615"), kind + " domain")
    for name, spec in fields.items():
        _check_type(name, spec, obj[name])
    if "expires" in fields:
        start = next(obj[f] for f in ("not_before", "created_at", "sampled_at") if f in obj)
        seconds = (_utc(obj["expires"]) - _utc(start)).total_seconds()
        require(seconds > 0 and (kind not in WINDOWS_SECONDS or seconds <= WINDOWS_SECONDS[kind]),
                kind + " interval")
    if kind == "Role":
        key = _key_blob(_unbase64(obj["ssh_ed25519"]))
        require(hashlib.sha256(key).hexdigest() == obj["fingerprint"], "key fingerprint")
        require(bool(obj["provider"]) == (obj["role"] == "reviewer"), "role provider")
        if obj["role"] in ("source-operator", "windows"):
            require(len(obj["hosts"]) == 1, "role host")
        if obj["role"] == "source-operator":
            require(len(obj["source_roles"]) == 1, "role side")
        if obj["role"] == "consumer":
            require(obj["id"] == "wp1598", "consumer ID")
    elif kind == "review":
        require(obj["provider"] in PROVIDERS and obj["clean"], "review fields")
    elif kind == "windows":
        require(obj["required"] == obj["passed"] > 0 and obj["skipped"] == 0, "Windows counts")
    elif kind == "scan-definition":
        require(obj["target_classes"] == TARGETS, "scan targets")
    elif kind == "Path":
        _check_path(obj["path"])
    elif kind == "path-scope":
        spellings = {}
        for entry in obj["paths"]:
            prefix = ""
            for component in entry["path"].split("/"):
                prefix += "/" + component
                require(spellings.setdefault(prefix.lower(), prefix) == prefix, "path case collision")
    elif kind == "registry":
        require(obj["ancestry_budget"] > 0 and obj["required_windows_cases"] > 0, "registry counts")
    if "consumer" in fields:
        require(obj["consumer"] == "wp1598", "consumer ID")


def _record_kind(kind):
    require(kind in ROWS and kind[0].islower(), "unknown record kind")


def decode_record(kind, raw):
    """Validate the exact payload against the independently expected row."""
    _record_kind(kind)
    obj = _read_object(raw, PAYLOAD_LIMIT)
    _check_row(kind, obj)
    return obj


def encode_record(kind, obj):
    _record_kind(kind)
    try:
        _check_value(obj)
        _check_row(kind, obj)
        raw = _dump(obj)
    except RecursionError as exc:
        raise ValueError("wire nesting") from exc
    require(len(raw) <= PAYLOAD_LIMIT, "payload size")
    return raw


def payload_sha256(kind, payload):
    decode_record(kind, payload)
    return hashlib.sha256(payload).hexdigest()


def _unpack(kind, line):
    require(kind in NAMESPACES, "unsigned or unknown record kind")
    obj = _read_object(line, ENVELOPE_LIMIT)
    require(obj.keys() == {"payload_b64", "sshsig_b64"}, "envelope fields")
    payload = _unbase64(obj["payload_b64"])
    record = decode_record(kind, payload)
    signature = _unbase64(obj["sshsig_b64"])
    # All SSH strings except the key and signature contents are fixed by the row.
    start = len(SSHSIG) + 4
    key = _key_blob(signature[start:start + KEY_SIZE])
    prefix = SSHSIG + _ssh_string(key) + _ssh_string(NAMESPACES[kind].encode("ascii"))
    inner = ALGORITHM + _ssh_string(signature[-64:])
    require(signature == prefix + _ssh_string(b"") + _ssh_string(b"sha512") + _ssh_string(inner),
            "SSHSIG framing")
    return payload, record, signature, key


def envelope_sha256(kind, line):
    """Hash the structurally valid envelope, including its signature bytes."""
    _unpack(kind, line)
    return hashlib.sha256(line).hexdigest()


def unframe_pin(blob, expected_oid, template_sha256):
    """Return the framed registry envelope from caller-supplied Git blob bytes."""
    require(type(blob) is bytes, "pin blob type")
    oid = hashlib.sha1(b"blob %d\0" % len(blob) + blob).hexdigest()
    require(oid == expected_oid, "pin blob OID")
    blob.decode("utf-8")
    require(not blob.startswith(b"\xef\xbb\xbf") and b"\r" not in blob, "pin encoding")
    lines = blob.split(b"\n")
    require(lines.count(BEGIN) == lines.count(END) == 1, "pin markers")
    start = lines.index(BEGIN)
    require(lines.index(END) == start + 2, "expected one provisioned pin line")
    line = lines.pop(start + 1)
    require(hashlib.sha256(b"\n".join(lines)).hexdigest() == template_sha256, "pin template")
    _, registry, _, _ = _unpack("registry", line)
    require(registry["spec_sha256"] == template_sha256, "registry template digest")
    return line


def fixture_environment(directory):
    env = {k: str(directory) for k in ("HOME", "USERPROFILE", "ProgramData", "TEMP", "TMP")}
    if "SystemRoot" in os.environ:
        env["SystemRoot"] = os.environ["SystemRoot"]
    return env


def verify_fixture_envelope(kind, line, expected_id, fixture_role, keygen):
    """Verify against an independently supplied synthetic signer ID and Role.

    For rows without an explicit signer field, the fixture supplies its signing role.
    """
    payload, record, signature, embedded = _unpack(kind, line)
    _check_value(fixture_role)
    _check_row("Role", fixture_role)
    require(expected_id == fixture_role["id"] and fixture_role["role"] == SIGNING_ROLES[kind],
            "enrolled signer ID/role")
    require(not fixture_role["revoked"] and kind in fixture_role["actions"] and
            NAMESPACES[kind] in fixture_role["namespaces"], "fixture signer scope")
    key_b64 = fixture_role["ssh_ed25519"]
    require(_unbase64(key_b64) == embedded, "enrolled signer key")
    id_field = {"grant": "dispatcher", "revoke": "dispatcher", "issuance-request": "consumer",
                "status-request": "consumer"}.get(kind, "signer")
    if id_field in record:
        require(record[id_field] == expected_id, "signer ID")
    if kind == "review":
        require(record["provider"] == fixture_role["provider"], "signer provider")
    if kind in ("windows", "vm-acl"):
        require(record["host"] in fixture_role["hosts"], "signer host")
    if kind == "source":
        source = record["source"]
        require(source["host"] in fixture_role["hosts"] and
                source["base"]["role"] in fixture_role["source_roles"], "source signer binding")
    require(Path(keygen).is_absolute(), "absolute fixture ssh-keygen path")
    with tempfile.TemporaryDirectory() as directory:
        # Never interpolate an arbitrary record ID into OpenSSH's pattern language.
        signers = Path(directory, "signers")
        signers.write_bytes(b"fixture ssh-ed25519 " + key_b64.encode("ascii") + b"\n")
        proof = Path(directory, "proof")
        armor = textwrap.wrap(base64.b64encode(signature).decode("ascii"), 70)
        proof.write_bytes(("\n".join(["-----BEGIN SSH SIGNATURE-----", *armor,
                                     "-----END SSH SIGNATURE-----"]) + "\n").encode("ascii"))
        command = [str(keygen), "-Y", "verify", "-I", "fixture", "-n", NAMESPACES[kind],
                   "-f", str(signers), "-s", str(proof)]
        result = subprocess.run(command, input=payload, capture_output=True, timeout=10,
                                cwd=directory, env=fixture_environment(directory))
        require(result.returncode == 0, "signature verification")
    return record

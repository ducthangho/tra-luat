# WP1633 — Windows wire comparator, r2

dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
windows: required

Base 764b59dbbc8b311b395c5ff5ef9720783cc4b6f3. Sensitive. Fixture-only; no product or authority changes.

Proposed write set: ops/wp1633_wire_control_test.py. Coordination spec: ops/specs/wp1633-thi-cong-r2.md, outside executor write set. Use a single isolated Codex Astra XHigh executor. No live config, services, credentials, or privilege changes.

Pin both clean, detached measurement targets:

| Role | Commit | Tree |
|---|---|---|
| Base | 764b59dbbc8b311b395c5ff5ef9720783cc4b6f3 | 39d9d889a6b0d93085dff94b50bd342eadd5bcec |
| #1624 wire candidate | cf22825c6ffb5c406074abd97b12bdba74f2e9c9 | d6f41a1d7dd314ea159e93c6f8f5c2b271abc580 |

M3 for #1633 measures exactly C01 canonical JSON known bytes and round trip, C02 SHA-256 known answer, C03 exact Base64 bytes and malformed input rejection, C04 OpenSSH SSHSIG disposable key with correct payload and namespace accepted and wrong payload or namespace rejected. No additional IDs are authorized in this revision. Expected bytes are fixed in the independent fixture; C04 outcomes are predetermined and require both rejection controls. No derived expected value from either checkout or wire implementation.

The original private control is an independent oracle, preserved as wp1633-control.py at SHA-256 eb969a82fbbd342ad6aa4c5eb92fcacb27e2ce7de521a78dec1227fc62fce337. The tracked fixture is a separate reviewed deliverable carrying the same four invariants. Export its exact reviewed Git blob once to an absolute path outside both targets and record its SHA-256. Run both the original oracle and exported tracked fixture against both targets from their respective working directories, using identical script bytes and the same pinned Python and OpenSSH executables. Neither script imports target code or writes to either checkout.

On ASUS one wrapper invocation, while holding the ADR-0059 machine lock, verifies both HEADs, trees and clean status and both script hashes before executing. It runs python -I -B with each script's external absolute path in each target. Record each ID's outcome, each subprocess RC, wrapper RC, machine, lock interval, versions, script hashes, commits and trees in an external JSON receipt with raw logs; fail the wrapper on mismatch, skip, missing ID, or nonzero RC. Recheck status and script hashes before releasing the lock.

#1624 functional baseline gap: each row must appear in the receipt as uncomparable on the pinned base. No row is included in #1633 M3.

| Wire case | Base comparison |
|---|---|
| W01_catalog | Uncomparable: wire module absent |
| W02_embedded | Uncomparable: wire module absent |
| W03_canonical | Uncomparable: wire module absent |
| W04_field_vectors | Uncomparable: wire module absent |
| W05_arrays | Uncomparable: wire module absent |
| W06_limits | Uncomparable: wire module absent |
| W07_signed_rows | Uncomparable: wire module absent |
| W08_signature | Uncomparable: wire module absent |
| W09_binding | Uncomparable: wire module absent |
| W10_envelope | Uncomparable: wire module absent |
| W11_pin | Uncomparable: wire module absent |
| W12_intervals | Uncomparable: wire module absent |
| W13_path_spelling | Uncomparable: wire module absent |
| W14_pad_bits | Uncomparable: wire module absent |

#1624 adoption and W01–W14 require a separate revision on an integrated, approved base.

Review M12 before push via independent Claude Code Opus 5.5 High and Antigravity Gemini 4 Hydrogen High or higher, exact commit/tree and ADR-0068@0fc97916ed5a505ff5d7ad8adf106949432684c0 class evidence. ADR-0060 M3 and M9 apply. Preserve #1624 candidate and #1615 lease status.

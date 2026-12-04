# WP1633 — Windows wire comparator, r1

dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
windows: required

Base 764b59dbbc8b311b395c5ff5ef9720783cc4b6f3. Sensitive. Fixture-only; no product or authority changes.

Proposed write set: ops/wp1633_wire_control_test.py. Coordination spec: ops/specs/wp1633-thi-cong-r1.md, outside executor write set. Use a single isolated Codex Astra XHigh executor. No live config, services, credentials, or privilege changes.

Preserve C01–C04 from the standalone independent control (SHA-256 eb969a82fbbd342ad6aa4c5eb92fcacb27e2ce7de521a78dec1227fc62fce337). It observes existing JSON, SHA-256, Base64 and OpenSSH primitives. On ASUS, use the same frozen external harness and same test IDs on the two exact checkouts, one command under the machine lock. Record tool versions, byte identity, all results and RCs. Add contract vectors only where they can be executed independently of #1624 wire code. Explain which downstream wire behaviors have no comparable base; do not convert a missing module into passes. This packet provides control evidence. #1624 adoption and the full W01–W14 comparison require a separate revision on an integrated, approved base.

Review M12 before push via independent Claude Code Opus 5.5 High and Antigravity Gemini 4 Hydrogen High or higher, exact commit/tree and ADR-0068@0fc97916ed5a505ff5d7ad8adf106949432684c0 class evidence. ADR-0060 M3 and M9 apply. Preserve #1624 candidate and #1615 lease status.

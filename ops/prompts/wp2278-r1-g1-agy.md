WP2278 r1/g1 (lease wp2278-r1-g1-agy). You are the sole Antigravity Executor on ASUS-LAPTOP. You are not a reviewer. Time limit: 25 minutes from start; if you reach it, stop and report what is done.

The current directory is a clone checked out at da4f8ec4606b01255bcc675048ddbfcee17a7841. The added input folder holds `spec.md`, the frozen contract (Vietnamese). Read all of it before you edit. Sections `luat` (L1 to L5) and `nghiem_thu` (A1 to A7) bind you.

You may edit exactly ONE file: `scripts/tl_core/command_registry_test.py`. Do not create, delete or edit any other file in the clone, tracked or not. Do not commit, switch branches, push or use the network. Do not read or print secrets.

Keep the change small (under 30 added lines) and in the style of the file: Python standard library only, Vietnamese comments with full accents. Also correct the docstring line and comments of this file that would become false. Do not weaken or remove any other assertion, do not rename, add or remove a test case.

Check before you report, with `python -B`, output files and every mutated copy only in the folder in the environment variable `WP2278_OUT`, never in the clone. The input folder also holds `h1915.bundle`; clone the current directory into `WP2278_OUT`, fetch the ref `refs/heads/wp1915-r2-g4-agy-va` from that bundle there, and use it for A2 and A6. Run A1, A2, A3 (all eight keys), A4 (both parts), A5, A6 and A7, each as the contract words it. Write one Python script for the mutations so that each run is independent and starts from clean files. At the end `git status --porcelain` in the clone must show only the one modified file, and `git diff --check` must be clean.

If a check fails twice for the same reason, stop and report it; do not weaken a check to get green.

Report (Vietnamese is fine): the SHA-256 of the edited file; what you changed, with line numbers and which of L1 to L5 it serves; command, exit code and the failing test names for each of A1 to A7; `git diff --numstat`. State only what you ran and saw. Do not continue to any other task.

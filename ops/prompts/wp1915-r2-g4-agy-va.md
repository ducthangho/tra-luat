WP1915 r2/g4 (Mission #1594 r18, lease wp1915-r2-g4-agy-va). You are the sole Antigravity Executor on ASUS-LAPTOP for the conditional fix (attempt 2 of 2). You are not a reviewer. Time limit: 60 minutes from start; if you reach it, stop and report what is done.

The current directory is a clone checked out at the candidate H' = 73e495a3efae3a28890c5c9970e06f044f9588c4. The added input folder holds `verdict.md` (the Codex review you are answering) and `spec.md` (the frozen contract, revision 2). Read section 1 of the verdict in full, and sections 4, 5, 7, 8, 9 and 12 of the contract, before you edit.

## What to change

You may edit exactly ONE file: `scripts/tl_core/env_setup_test.py`. Do not create, delete or edit any other tracked or untracked file in the clone. Do not commit, do not switch branches, do not push, do not use the network. Do not touch `scripts/tl_core/env_setup.py`.

Two findings are in scope. Finding ABA/#47 is NOT in scope: the owner accepts it as missing historical evidence, so leave its oracle alone.

### Why this class keeps coming back (read before you design the fix)

Both findings have one shape: the fixture judges itself by a value that moves together with the thing it judges. In F4b the expected mutation list is computed from the running list, so both drift together. In F5 the fixture's own output depends on the console code page of the machine, so the run dies before the mutations. Fix the shape, not only the cited line: look through the whole file for another place where an expected value is derived from the value under test, or where the fixture's output depends on the machine's locale. Fix such a place only if it is the same defect and fits the budget below; otherwise list it in the report.

### F4b: pin the mutation catalogue independently

1. Add a literal, ordered list of 58 pinned identities, one per mutation, `MUTANTS` first and then `EXTRA_MUTANTS`. Each is a digest of the FULL entry including its group tag and its marker, not only the case name. Canonical form, exactly: `hashlib.sha256(json.dumps([tag, case_id, rel, old, new, marker], ensure_ascii=True, separators=(",", ":")).encode("ascii")).hexdigest()[:16]`, with `tag` being `"MUTANT"` or `"EXTRA_MUTANT"`. It must not depend on paths, platform or line endings.
2. The literals are written in the source. Nothing at run time may compute the expected side from `MUTANTS` or `EXTRA_MUTANTS`.
3. A drift of the catalogue must turn BOTH of these red: `_check_mutant_policy()` and the full-run summary (`_suite_summary` with `run_full=True` must return rc 1), even when every mutation reports `killed`. Make the comparison a small function that takes the two lists as parameters, so that a test can pass altered copies.
4. Lock it inside `_check_mutant_policy()`, without altering the real lists. Each of these altered copies must be rejected, and the untouched lists must be accepted:
   - MUTANTS entries number 43 and 47 swapped (counting from 1; both are the same case name);
   - entries number 54 and 55 of the combined list swapped (the first two EXTRA_MUTANTS);
   - one entry with its anchor (`old`) replaced by another anchor of the same case name, still 58 entries;
   - one entry with only its marker changed;
   - one entry with only its replacement (`new`) changed.
5. Keep the existing checks, the 53+5 counts, the order of cases and the three Linux exceptions (#10, #48, #49) as they are. Do not add, remove, reorder or edit any entry of `MUTANTS` or `EXTRA_MUTANTS`, and do not add a new case ID: the suite must still report 26 PASS on Windows and 25 on Linux.

### F5: the fixture's output must not depend on the console code page

1. At the entry point, before anything is printed and before `--restart-child` and `--agent-child` are handled, set stdout and stderr to UTF-8. Keep each stream's existing error handler. A stream object without `reconfigure` (one replaced by a test) must be left alone without raising. Do not transliterate or replace any Vietnamese text, and do not change any exit code.
2. Do not fix it by setting `PYTHONUTF8` or `PYTHONIOENCODING`, for this process or for its children: the plain command must work.
3. Lock it inside `_check_mutant_policy()` with a child process that runs on both Windows and Linux: run this same file with `--checkout CHECKOUT --no-mutants --only crash_offline`, in a copy of the environment where `PYTHONUTF8` is `"0"` and `PYTHONIOENCODING` is `"cp1258"`. Require exit code 0, the exact line `NOT_RUN crash_offline.agent_principal: ` followed by its full Vietnamese note, and an empty stderr. Decode bytes as UTF-8 strictly. If the normalisation at the entry point is removed, this check must fail. Those two variables are only for this one hostile child; they are not a fix.

## Budget

`git diff --numstat 0ebd9fb76bb022c948828cd01e5e3484403f527d` must stay at or below 2505 added lines and 2550 changed lines in total over the 9 files. H' is at 2403 and 2413, so you have at most 102 added lines; aim for under 60. If you cannot fit, stop and report. Follow the style of the file (Vietnamese comments, short helpers). Put several digests on one line.

## Check before you report

Run these in the clone, with `PYTHONUTF8` and `PYTHONIOENCODING` both removed from the environment of the command, output redirected to files in the folder in the environment variable `WP1915_OUT` (never in the clone), and with `python -B`:
1. `python -B scripts/tl_core/env_setup_test.py --no-mutants` : expect exit code 0 and 26 PASS.
2. `python -B scripts/tl_core/env_setup_test.py` : the full run, expect exit code 0, 53/53 and 5/5 killed. It takes several minutes; wait for it to end, never start it twice at the same time.
3. Show that each lock bites, on a COPY of the file tree in `WP1915_OUT`, never in the clone: remove the UTF-8 normalisation and run `--no-mutants --only registry_metadata` (must exit non-zero); then, separately, swap entries 43 and 47 in the source of the copy and run the same command (must exit non-zero).
4. `git status --porcelain` must show only `scripts/tl_core/env_setup_test.py` as modified; `git diff --check` must be clean; `git diff --numstat 0ebd9fb76bb022c948828cd01e5e3484403f527d`.

Do not read or print secrets. If a check fails twice for the same reason, stop and report it; do not weaken an existing check to get green.

## Report (Vietnamese is fine)

The SHA-256 of the edited file; for each finding, what you changed and where (line numbers); the output and exit code of each check above; the budget numbers; other places of the same shape you found, fixed or not; and a `hint_provenance` block saying which hunks follow the reviewer's hints (reviewer: openai_codex, verdict run d8a9da8bef7443c4abf09904c2e8559c). State only what you ran and saw. Do not continue to any other task.

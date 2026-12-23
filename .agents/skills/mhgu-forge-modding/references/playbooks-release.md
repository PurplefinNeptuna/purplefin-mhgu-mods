# Playbooks: promote, refresh, consolidate, finish

## Showcase

Check frame zero of the export. Start with bright, moving gameplay. Remove loading frames and fades from black.
Show only the title over gameplay for 3 to 5 seconds, then introduce features.
Describe the mod without naming the skin or referring to its character as "she".
Use "can" for features a maker supplies. Match voice captions to item lines, variants and shared files.
Skin Loader shot lists live in `work/skin-loader/showcase/`.

## P5 Promote a candidate

Only when the user explicitly approves this exact version for distribution. Approval is not a gameplay result unless they also report a run. If the version still carries test scaffolding, run-history comments or tester text in its README, say so and propose [P7](#p7-consolidate-after-acceptance) first. If this version is P7's output, its bytes were not the ones the user accepted. Ask whether to run it or promote it on static validation, and quote the choice in `approval.basis`, with the accepted version named as the runtime evidence.

1. Do **not** rebuild: promotion ships the exact tested bytes.
2. Run `python3 scripts/mod_lifecycle.py promote NAME --basis TEXT`. The basis quotes what the user approved and what it does *not* prove, and names the installed NRO hash. The script refuses when a payload differs from the packaged candidate. It sets the status, archive name, approval and hash pins, and writes `build/NAME/releases/rN/`. Never edit these fields by hand.
3. Record any user runtime report in `EVIDENCE.json`, scoped to the exact hashes and emulator.
4. Run the full `check`.
5. Update `README.md` (root table), both `docs/LOCAL_STATE.md` tables and the mod's DEVELOPMENT.md current-state paragraph. Commit.

## P6 Support-only refresh

Use P6 for approved deliveries with changes to documents, manifest metadata or compiled-out code.
Keep the current version. The release contains support copies, so check for stale files.

1. Make the change. Check shipped version references against actual online posts. Run the humanizer on the whole edited README.
2. Run `python3 scripts/mod_distribution.py package NAME --refresh-support`. This backs up the old delivery.
   The mod manager's manifest.json can change. Game-loaded files must match the original hashes.
3. Compare ZIP and payload hashes. README.md and manifest.json can both change the ZIP. Run the full check before committing.

## P7 Consolidate after acceptance

Run P7 after acceptance or phase closure, before another feature or promotion.
Keep Purple-lib Tester and its rows, topics and tests. If only support changes remain, use P6 for approved releases.
For runtime cleanup use P2 with a new version. Test that the accepted values still give identical results.

Never combine it with a behavior change: a rejected build then has no read-backs left to diagnose it. Before stripping, confirm the accepted candidate stays under `build/NAME/candidates/rN/` and list it in `docs/LOCAL_STATE.md`, because `rNEW`'s bytes will not be the accepted ones (P5 says what to ask next).

1. **List what the accepted build no longer needs.** For each item, grep its uses first and delete it only when nothing live reads it:
   - Test controls: forced values, sliders, prototype steps, Plugin UI test panels.
   - Core helpers kept only "as a record" of a refuted approach. A line in DEVELOPMENT.md's "Do not" list is enough.
   - Sampled fields, counters and statics that nothing reads or prints.
   - Probes and log lines whose question the user's acceptance answered. Keep one line per lifecycle event (inserted, failed with stage, torn down). Delete the host tests that only covered removed code. Keep every test for code that remains.
2. **Re-express tuned values in their own frame.** A value the user dialed in is stored relative to what it was measured on (an offset from, or a fraction of, the node rect), never as an absolute screen pixel. Add a host test showing the new form gives the accepted outputs on the measured rect.
3. **Fix stale wording.** For every feature, control or mode removed in this or earlier versions, grep its words in `src/`, `core/src/` and log strings (for example `slider|forced|prototype|diagnostic|panel`). Rename identifiers named after the experiment. Check the startup log line and each module's top comment against what the code does now.
4. **Rewrite comments as current contracts.** Offset, unit, owner, why, in a line or two. Run IDs and what a run printed go in EVIDENCE.json; refuted approaches go in DEVELOPMENT.md's "Do not" list. Leave audited assembly bytes unchanged. Gate: `grep -nE '\br[0-9]{1,3}\b' src core/src` returns nothing. The gate cannot see a comment that drops its run ID and keeps a refuted claim, so also check each native claim in a comment against DEVELOPMENT.md and its "Do not" list.
5. **Split the README.** README.md follows the release README standard in docs/DEVELOPMENT.md with nothing aimed at the tester. Tester steps, what to report and the log-line and stage-code reference go in `mods/NAME/TESTING.md` (outside the ZIP). Gate: `grep -nE 'Tell me|WSG r[0-9]|stage [0-9]{2}|run showed' mods/NAME/README.md` returns nothing. Refresh the export list after adding a file (from the mod folder: `python3 scripts/export_source.py --refresh`).
6. **Collapse DEVELOPMENT.md's head.** Exactly one current-state paragraph, then the commands, files and offset tables, corrected to `rNEW`, then a short "Do not" list and open items. Merge stacked "Current state:" paragraphs into one for `rNEW`. Delete run logs and superseded paragraphs: Git keeps them, and EVIDENCE.json keeps the dated results. A later result that overturns a reading corrects that fact in place.
7. Continue with P2 steps 6 to 10. In the report, give the line counts of `src/` and `core/src/` before and after, plus `git diff --stat`.

## Finish every playbook

```sh
git status --short
git diff --check
python3 scripts/mod_distribution.py check
git add <only the paths you changed>
git diff --cached --name-only
python3 scripts/mod_distribution.py check --staged
git commit
```

A mod change is two commits: `git add` and `git commit` inside `mods/NAME` first (its hook runs the checks), then the new submodule pointer in the main repo, whose hook checks that mod's packages. The pre-commit hook rejects trailing whitespace and blank lines at end of file. If a support copy was refreshed in P6 and you then fix whitespace in that doc, refresh again.

## Report template

```text
What changed: <one or two sentences, user-visible behavior>
Version/status: <rN> DEVELOPMENT candidate | READY_TO_DISTRIBUTE
Files: <ZIP path> sha256 <hash>
Validated: <host tests, ARM tests, verify, package, check — counts if known>
Not validated: gameplay NOT RUN on <emulators/hardware>
To test: <numbered steps the user can do in game, what they should see;
         the same text goes in mods/NAME/TESTING.md, never in README.md>
Open questions: <unknowns, assumptions>
```

Never write "works", "fixed" or "tested" for something only built or unit-tested. Say "builds and passes host tests; not run in game".

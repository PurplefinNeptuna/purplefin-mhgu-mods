# MHGU modding workspace

Host: Linux; the user's interactive shell is fish. MHGU Switch title ID is
0100770008DD8000, game 1.4.0. No automated in-game suite exists.
Start with README.md and docs/LOCAL_STATE.md. Choose a task below.
These workspace rules take priority over old memory, examples and skill shortcuts.
Use the source for behavior, DISTRIBUTION.json for delivery and run logs for runtime claims.

| Task | Read |
| --- | --- |
| New or changed mod, builds, settings/INIs, packaging, release READMEs | docs/DEVELOPMENT.md, then the mod's AGENTS.md and DEVELOPMENT.md |
| Forge plugin code, hooks, ABI, NRO builds, GUI insertion, ImGui, input/keybinds, reading game files, host differences (Recomp, gu-native) | `.agents/skills/mhgu-forge-modding/SKILL.md` (step-by-step: its `references/playbooks.md`) |
| A mod's settings in the game's Options (Mod Options) or topics in the game's help | `mods/purple-lib/API.md`; copy from Purple-lib Tester (every feature) and Please do Better (a shipping mod's page); rules in forge-modding `references/plugin-apis.md`, "A library that calls its clients" |
| Game code, Ghidra/DTI, resources, IDs, native GUI research, menus and screens | `.agents/skills/mhgu-understanding/SKILL.md` (step-by-step: its `references/research-playbook.md`). It holds only what the game does |
| Understand or reuse a mod | [How each mod works](.agents/skills/mhgu-forge-modding/SKILL.md#how-each-mod-works). Read the skill recipe, then check its source. |
| Any reported failure, even "it misses Z" | Read "Runtime evidence" below. Start with [P3](.agents/skills/mhgu-forge-modding/references/playbooks.md#p3-diagnose-a-user-report) even if the user suggests a fix. |
| Cut a showcase video | [Showcase](.agents/skills/mhgu-forge-modding/references/playbooks-release.md#showcase) |
| Toolbox (START_TOOLS.sh, scripts/tool.sh), Ghidra, ARC/GMD/Kuriimu2, models | docs/TOOLS.md |
| HD Project resources, merge order, ownership | mods/hd-project/README.md |
| Any player or maker text, even one word | Read `.agents/skills/humanizer/SKILL.md` in full. For a README, also read the release standard in docs/DEVELOPMENT.md. |

## Always

- **Baselines.** Switch: unmodified Forge 2.0.0 (Fexty's fork of Jeffi's
  Forge) at `tools/forge-local/`, commit `fd03ecb4c4ad16a02edb508c5a9b7731b84008d3`.
  Rust: forge-rs 2.0.0 at `tools/forge-rs/`, commit
  `112e0e032ad72db992870989384aba65331978c2`. Every mod still vendors
  forge-rs 1.5.0 and targets Forge 1.5.1 (each mod's `dependencies.lock.json`). PC: [MHGURecomp](https://github.com/morerokk/MHGURecomp)
  loads the same Switch Forge NROs, so there are no separate PC builds. Both
  baselines are submodules; update them from their official remotes. Each mod
  is its own private repo, `PurplefinNeptuna/mhgu-NAME`, checked out as the
  submodule `mods/NAME`; `hd-project`, `wiki-cheats` and `dti-dumper-support`
  are untracked local folders. Older commit hashes resolve only
  in `/mnt/storage2/Programs/MHGU_Modding-pre-rewrite.git` and
  `/mnt/storage2/Programs/MHGU_Modding-pre-split.git`. Never delete either mirror or create
  duplicate clones/worktrees, or restore the retired loader, Better Input, renderer, mutex
  or PC patches, GURecomp or Forge PC ports.
- **Authorization.** Preparing work never installs, activates, launches an
  emulator, changes emulator settings, edits saves, publishes or pushes. Do one of
  those only when the user asks for that exact action in this task. Commit
  validated, coherent changes locally after checking staged paths, run
  `python3 scripts/mod_distribution.py check` first and keep the custom hooks.
  A mod change is committed in the mod's repo first, then its new pointer in
  the main repo, whose hook checks that mod's packages. Publishing follows
  docs/DEVELOPMENT.md "Publishing a mod repo": a full, untruncated history scan read
  in full, then the visibility change as its own later step.
- **Preserve** unrelated work, original dumps, library inputs, saves and research
  inputs in `work/`. `backups/` is an optional local archive: agents do not delete
  it, the user may clear it, and nothing may depend on it. Only the scripts write there:
  `scripts/mod_lifecycle.py` archives releases and `package --refresh-support` backs up old
  support files. `rollback` reads an archived release back while it exists, and refuses otherwise. Each mod's last
  gameplay-accepted build stays under `build/NAME/` (see docs/LOCAL_STATE.md).
- **Scripted edits.** Prefer the edit tool. Append with `open(p, 'a')` or
  `cat >>`. Never write `open(p, 'w').write(open(p).read() + x)`: the `'w'`
  empties the file before the read runs. `work/` is gitignored, so nothing can
  undo a lost note there. Run `wc -l` before and after any scripted rewrite,
  and stop if the count dropped when it should have grown.
- **No ripgrep.** Never run `rg` or ripgrep in any form: it breaks Code OSS and the session.
  Search with `grep -rn` and list files with `find`.
- **Evidence.** Keep source, build, package, installation, activation, user
  acceptance and runtime evidence separate. Never present one as another.
  Quote log values verbatim; a number that is not in the log is invented. Quote
  the tester's requirement verbatim too, and build to those words rather than a
  paraphrase. An empty search counts only after the tool finds a known positive.
- **Short source files.** Under 600 lines, one topic per file. Split a longer file by topic in its
  own behavior-neutral commit before touching it. Each added or changed line holds one statement
  within 120 characters; never pack code to meet that. The first commit after `start` fixes the
  whole mod. The pre-commit hook checks ("Source file size" in docs/DEVELOPMENT.md).
- **Tests outside source.** Rust tests go in the crate's `tests/` folder (`core/tests/*.rs`), never in
  `#[cfg(test)]` inside `src/`. Python and ARM tests go in the mod's `tests/`. The hook checks
  (`scripts/code_rules.py`).
- **Comment placement.** A comment line goes above the code it describes, never trailing at the
  right of a statement or a closing brace. When you edit part of a file, move its trailing comments up.
- **No stale example comments.** After an API or behavior change, re-read every comment in the
  examples and API docs and fix each one the change made wrong or out of date, in the same change.
  An example states only the limits its author works within, not a game limit the library lifts.
- **Commit messages.** Describe the change in your own words from the diff. Never paste the user's
  request or phrasing into a subject or body. Quoting the tester verbatim stays in `EVIDENCE.json`
  and the docs.
- **Third-party sources.** A third-party checkout this repo reads from or generates from lives in
  `references/NAME/`, with a `references/provenance.json` entry and a row in docs/TOOLS.md. Never
  keep it only in the session scratchpad.
- **Know a test's cost before running it.** A Unicorn (ARM emulation) test in Python should hook
  only the addresses it handles, never every instruction. Run the one step you need, once. Prove a timing
  command on a fast step first: the agent's shell is zsh without `bc` or `/usr/bin/time`, so time with
  Python's `time` around `subprocess.run`.
- **Never verbose (hard rule).** All text a user reads says the one thing they need, then stops. This covers
  in-game help, messages, READMEs, GameBanana pages, changelogs and chat replies. It comes before the humanizer's
  "keep every claim". Count the words before building:
  - In-game help or tooltip: one sentence, 12 words at most.
  - In-game message: two short sentences at most.
  - README: three short sentences at most for a new feature, and one short phrase for a settings row.
  - Never say what Off does when it is the plain opposite of On. Never list every case, or repeat the row's name.
  - Leave out how it works, edge cases and search orders, unless the player must act on them.
  - When a feature grows, rewrite its text at the same length. Never append a clause.
- **Never hide an option (hard rule).** A setting, row or button that can't be used now stays in its place, grayed out,
  and its help says why in a few words. Examples: nothing installed for it, another setting is off, its hook failed.
  Leave a row out only when that build does not have the feature at all.
- **Never hide a limit (hard rule).** Report every cap you add or find in chat, in the same reply: its number,
  what happens past it and why. Caps include files, lines, skins, bones, sizes and anything skipped or dropped.
  A limit written only in a guide, doc or code comment is hidden. Size memory from the data, never a fixed pool.
  Ask before picking any cap that limits players or makers. A silent drop also logs a line.
- **Humanize user-facing text.** Every new or changed README, guide,
  release note, setting label, tooltip, in-game window or message, and log line a
  player reads goes through the full process in
  `.agents/skills/humanizer/SKILL.md` (read the whole file; mark the tells, draft,
  check, final) before it is built, packaged or committed. Show the final text to
  the user in the reply. No exception for short or temporary text. Read the skill
  file directly if the Skill tool does not list it. The pass also covers an API book,
  example code comments and the strings an example shows in game. Text copied from a
  license, notice or standard is a tell: rewrite it in plain words. Shipped license and
  notice files keep their exact text, and so does the README License section in
  docs/DEVELOPMENT.md. When the humanizer says to add a specific detail, take it from
  the source, the data or a run; a detail that is only likely is invented.
- **American English.** Every new or changed word in user-facing text, docs, comments
  and commit messages uses American spelling: color, gray, behavior. The hook checks changed lines
  (`scripts/spelling_rules.py`). A test line that feeds British input gets `spelling: allow` above it.
- **Every language.** A change to a mod's user-facing text goes into every language
  file it ships, in the same change.
- **Research first.** Search saved Ghidra/DTI before gameplay code:
  `./scripts/tool.sh research find QUERY --kind functions` (or symbols/types/dti);
  `research xref`, `word`, `dis` and `vtable` read the checked main directly.
  Imported base is 0x009c9000; subtract it for Forge offsets, but not from vtable
  or DTI words, which are already main-relative. One text byte and some imported
  type layouts differ from the target, so verify against real bytes.
- **Answer from the source.** A question about what a mod or the game does is
  answered from the code that decides it, read in full, not from its docs. When
  the answer also depends on game data (RomFS rows, a save, an ini), read that
  data before answering. A reply never ends with "I didn't read X" or "to be
  sure I'd need Y" when X or Y can be read now: read it first.
- **Test the explanation.** Before writing down why something happened, name the data
  that would disprove it and look. Read-only ground truth is cheap: a save file, a mod's
  ini, a RomFS row. Values off by one constant across unrelated cases are a base or encoding
  question first. Checks: mhgu-understanding research playbook, step 6.
- **Base and unit at every boundary.** Every level, index or count that crosses a function,
  file or plugin has a stated base and unit. Game box and row levels count from 0; RomFS
  and the screen count from 1 (mhgu-understanding `references/equipment-box.md`).
- **Keys have two ends.** A key built here and compared there: read both ends, for every
  screen or state that reaches the comparison. A test whose fake builds the value proves
  nothing about the real consumer, so drive the compiled producer or real bytes.
- **Reuse proven paths.** When another mod here already does it (the game's language, the Korean patch, a
  save cache), read that mod's whole path and the skill reference first, then port the logic, helpers
  included, never a constant lifted out of it. Test the port on the same real data.
- **Calls have limits and answers.** Before calling an API in a loop, read its queue depth
  and limits. Check every return value, and report (sound, log, UI) what actually happened.
- **A measured rule covers what was measured.** State which rows, levels or screens a rule
  was checked on, and check the cases it is about to be applied to. A count in a doc is
  recomputed from the shipped artifact whenever that artifact changes.
- **Native writes.** Before writing a game field by hand, find what reads it and
  what gates that read, and use a setter if one exists. A value that reads back
  has been stored, not consumed.
- **Minimal hook guards.** At start, check only the program and the 1.4.0 build ID,
  then the 8 bytes each hook replaces. Never compare bytes of a function a plugin
  only calls, or code around a site: such checks refuse whenever another plugin
  hooks nearby. An entry hook whose detour always calls the original accepts another
  plugin's Forge hook at its site. Interior taps, direct patches and detours that
  skip the original need the exact 8 bytes ("Minimal guards" in the forge-modding
  hooks reference).
- **Forge first.** Use Forge headers and APIs before private substitutes, and
  document each verified gap beside the workaround.
- **Refutations travel.** When a finding contradicts an earlier one, `grep -rn` for the old
  claim and correct every copy (skill references, DEVELOPMENT.md, the plan) in the same
  commit. A skill reference holds facts verified in bytes or a run, each with its source;
  the rest says "inference". Checks for premises, conflicting readings, partial matches
  and failed cross-checks: mhgu-understanding research playbook, step 6.
- **Versions.** A runtime change (NRO, data files, any payload the game loads) gets a new
  version. Anything else (READMEs, notices, the API book and its examples, `manifest.json`
  metadata) ships in the current version with
  `python3 scripts/mod_distribution.py package NAME --refresh-support`. `DISTRIBUTION.json`
  is authoritative. Wire a new payload in only in the phase that ships it.
  - Start, promote, withdraw and roll back only with `scripts/mod_lifecycle.py`. Run `start` on a
    clean mod repo before any code change. A requested runtime change is the yes for its version;
    ask before starting one for work the user did not ask for, such as a diagnostic build.
  - Never build, test, stash or check out older source while `scripts/paths.py` names a released
    or packaged version. When the candidate guard refuses, the change needs a new version, under
    the rule above.
  - Builds and labels are plain `rN`, never `rN-dev` or `rN-probe`. Details: "Version and status
    changes" in docs/DEVELOPMENT.md.
- **No compatibility with unpublished versions.** Keep backward compatibility only with what a
  release players actually got wrote or read: one posted online (GameBanana or GitHub). A
  READY_TO_DISTRIBUTE build never posted counts as unpublished. An INI key, value, file format, API
  shape or setting that only unpublished builds ever had gets no fallback, migration or alias: rename
  or drop it freely, and remove any such code you find. Skin Loader's posted releases include r130, r140, r142, r160
  and r161 (its GameBanana update list).
- **manifest.json.** Every candidate or release ships `manifest.json` beside `romfs/` as a
  payload ("Releases" in docs/DEVELOPMENT.md; rules in `scripts/mod_manifest.py`). A mod's known
  GameBanana page goes in its `gamebananalink` and publication record at its next needed build.
  Never ask for a link the workspace already has.

## Getting work done

- New mod: `python3 scripts/mod_distribution.py init NAME --kind plugin`, then
  before its first commit make `mods/NAME` its own repo (private
  `PurplefinNeptuna/mhgu-NAME`) and add it as a submodule, so its source never
  enters the main repo. Then
  work through "New plugin: definition of done" in docs/DEVELOPMENT.md.
- **Ask before a public contract changes.** An API version number, a table layout or an exported
  behavior other mods read changes only after the user says yes in chat. A step inside a plan they
  approved is not that yes. Check how each known client handles the change before asking.
  Report the missing approval as a blocker.
- **Check the premise in the data first.** Before planning or implementing a feature about game
  content, compute the set it would affect from RomFS, the main executable or a save, then report
  its size and examples before any code.
- **Ask for the run plainly.** When a build or phase needs the tester's in-game run, ask near the
  top of the report: what to install, what to check and which logs to send. Name the missing run
  as the blocker before moving to the next phase.
- Phased plans (`work/*/PLAN.md`): finish the current phase completely,
  including its exit evidence and any candidate packaging it asks for. Then
  report what the next phase needs. Do a plan's numbered steps in order, as
  written. Never swap one for something weaker (a timer for a destruction
  hook, a copied constant for a derived size). If a step can't be done, leave
  out the code that depends on it and report that step as the blocker. When a
  step finishes, update that step and every section that restates its facts, so
  the plan never contradicts itself. An open-items section lists only what is still open;
  a settled decision is stated once, where the design describes it.
- Before reporting work done, review it as someone else's change: "Review before you
  report" in forge-modding `references/validation-and-delivery.md`. Passing tests are not that review.
- When the user accepts a behavior or closes a phase, run forge-modding P7
  (consolidate after acceptance) before new features or promotion: remove
  test scaffolding, stale wording and run history from source and README.
- A failed validation gate is evidence that your model is wrong. Check it
  against the logged values, and never loosen it to get further. After two
  gate failures in a row, go back to static research (forge-modding P3 step 4).
- When a tool refuses, read its error and the code that raised it before
  treating the refusal as a rule. Missing registration is not a prohibition.
- Record unknowns and keep going on the parts that don't depend on them. Never
  invent signatures, offsets, layouts, licenses or AI provenance.

## Standing preferences

- **No unpublished versions in user text.** READMEs, guides, changelogs and in-game text name only versions
  posted online, and never describe what an unposted build did. Name ZIPs without a version.
- **Makers don't use our tools.** A maker guide or format works with stock Blender and common MHGU tools.
- **No exhaustive retests.** Test steps cover one case per code path. Once the tester says it works, accept it.
- **Line rule before package.** Run `python3 scripts/code_rules.py --repo mods/NAME FILES` on changed files
  before packaging. Wrapping a line later moves panic line numbers and changes the NRO.
- **Dead code in a release.** Remove compiled-out code and dead doc links at the current version with
  `package NAME --refresh-support`, never a new version.
- **Skin zips.** After the tester accepts a skin build, run `python3 work/atelier-resleriana/zip_skins.py`.
  The tester plays on MHGU Recomp: read its `recomplog.txt`. New Atelier skins follow
  `work/atelier-resleriana-jp/SKIN_GUIDE.md`.
- **Batch jobs.** Check CPU count and free memory. Aim for 10 to 12 jobs here, then rerun failures alone.
- **Modern Weapon Controls is private.** Report its conflicts with other mods, but propose no fix unless asked.
- **Purple-lib Tester stays.** Never remove or promote it. Update it with each Purple-lib API change.
- **KatSmithy.** Its forge or upgrade choice covers only the exact node; chains come from WishFinder's
  `weapon_step`. Never propose an upgrade-step API.
- **Sound names.** Resolve them through `work/wishfinder/sound-samples/srqr_map.py`. Check them against sounds
  the tester heard, and never drop an unresolved name.
- **gu-native.** Its author won't change the port for mods, so fixes go on our side. Never copy its 0.1.7+ code.
- **Nested KWin.** Run a virtual KWin only under `dbus-run-session`, with its own config and runtime folders.

## Writing project docs

Agents read these docs at the start of a task, small models included, so they
describe the project as it is now, not how it got here.

| Content | Goes in |
| --- | --- |
| Current state, commands, files, open items of one mod | `mods/NAME/DEVELOPMENT.md` |
| What the game does, found by any mod | The matching `mhgu-understanding` reference, with no mod named; its source in forge-modding `references/knowledge-sources.md` |
| How a mod works | Write the reusable steps, checks and failure behavior in a Forge skill recipe. Index it under "How each mod works". Keep implementation details in the owning repo. |
| A refuted approach | One line in that file's "Do not" list: what not to do and why |
| Run results: hashes, log counts, tester quotes | `mods/NAME/EVIDENCE.json` |
| Tester steps and log-line meanings, current version only | `mods/NAME/TESTING.md` |
| What a mod user needs | `mods/NAME/README.md` |
| A rule that holds across mods | The matching skill reference |
| Research in progress | `work/NAME/` |

- **Edit in place.** When a fact changes, correct it where it stands. Never add a
  dated section, per-run heading, "corrections" list, superseded paragraph or
  release table. Git keeps the old text.
- **State the fact, not the run.** Write "bit 17 is transform dirty, gate at
  main+0xa4969c", not "the r57 run showed". Name a version only when the version
  is the fact, such as which build was accepted.
- **One current-state paragraph.** Replace it for each version; never extend it with
  "rN is rM with…". It names the current build, its run state and the last accepted build,
  in 150 words or fewer. Design facts go in their sections, runs in `EVIDENCE.json`.
- **docs/LOCAL_STATE.md is a snapshot**: one short row per mod (version, status, run state,
  path). Replace the row; no history, quotes or hashes (hashes are in each build's `SHA256SUMS`).
- **The tester** is "the tester" or they/them, never he or she.
- **One home per fact.** A skill recipe must make sense without its source links.
  Update it against the code whenever a worked example changes. When you remove a section or
  file, fix what points at it.
- **Short sentences.** Write short sentences, about 20 words or fewer. Split a longer one into two
  or three short ones, a list or a table, never a chain of clauses. Comments in shipped examples
  follow it too.
- **API books for mod authors.** A human-facing book follows forge-modding `references/api-books.md`:
  one section per function with its signature, parameters, return, when to call, notes and a short
  example, written as fresh prose. Never re-split the agent-facing API.md into it.
- **Size.** Keep a `DEVELOPMENT.md` under 500 lines and other project docs under
  350. Over that, merge facts and drop narrative. Don't split a file to hide it.
- **`work/` notes.** Write standing facts from the start, by topic, with no dated or
  per-pass headings: the pre-commit hook never sees `work/`, so nothing else stops it. `work/` is gitignored,
  so don't rewrite an existing note until the user agrees and a copy is archived.
- **Bulk pruning.** List the files and proposed cuts first, and cut only after the
  user reviews them. Confirm that every address in the old text still appears
  somewhere before you commit.

The pre-commit hook refuses per-run and dated headings, files over these sizes, and the history
checks in `scripts/doc_rules.py` (current-state length, version chains, previous-release history, long table cells).
In `.agents/skills/` it also refuses a sentence over 40 words, a line over 600 characters and a title
repeated as the first section heading. Split a long sentence into short ones, a list or a table, never
into a chain of clauses.

## Runtime evidence

**Start with P3.** Save the latest log, match the installed payload hashes and quote the tester.
For each link, quote the writer, update and value from the log. Check the exact condition
the fix would test against those values. Follow the first matching case.

1. **Missing evidence.** Mark each gap "unproven" in chat. Use static research to propose
   a diagnostic for those gaps. Ask and wait for approval before starting its version.
2. **Proven crash.** Explain the cause and proposed fix. Ask and wait for explicit approval
   before starting a version, changing code, building or committing the fix.
3. **Other proven failure.** If the user requested a fix, continue with P2. For a diagnosis
   alone, report the evidence and stop. Check public API approval separately in every case.

Paths for RomFS, the library, each emulator's mods, logs and saves, and what each `run.sh`
copies, are in docs/LOCAL_STATE.md, "Emulators and runtime paths". Never symlink an emulator save.
Never use a dual-GPU launcher: one of this machine's GPUs is assigned to a VM.

Folder presence proves no activation, and library contents are not installed
mods. After a reported run or failure, read that emulator's latest log and
correlate the launched mods, build, hashes and exceptions before concluding.
Trust that the user does not co-activate alternative base packages. Inspect
co-activation only when fresh evidence implicates it, and say so first. Do not
schedule monitoring unless asked.

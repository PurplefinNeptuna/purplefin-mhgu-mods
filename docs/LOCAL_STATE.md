# Local state

Baseline: stock Switch Forge 2.0.0 and forge-rs 2.0.0 (every mod still builds on 1.5.1 and 1.5.0), branch `main`. MHGURecomp
loads the Switch NROs. This file lists workspace builds, not emulator activation.

Each mod's `DISTRIBUTION.json` is authoritative for status; `EVIDENCE.json` holds
run history and tester quotes; each build folder's `SHA256SUMS` holds its hashes.
Candidates are under `build/NAME/candidates/VERSION/`, packaged releases under
`build/NAME/releases/VERSION/`.

## Current builds

| Mod | Current | Status | Runtime |
| --- | --- | --- | --- |
| Damage Numbers | r60 | DEVELOPMENT candidate (probe: game GUI numbers; Classic in the game's font) | Not run; r58 ran too big without outline; r51 accepted |
| Hunter Debug | r5 | DEVELOPMENT test tool, not for distribution | Every row ran on MHGU Recomp and Android with two players |
| ImGui Meter | r4 | DEVELOPMENT | NOT RUN; r3 cut Eden to 37 fps (r1 ran on MHGU Recomp, unitemized) |
| Key Quest Markers | r36 | PUBLISHED, GitHub release | MHGU Recomp and Eden |
| Lock-on Target | r7 | PUBLISHED, GitHub release (start-up checks only the build ID and hook sites) | Accepted on MHGU Recomp beside the MHGU SDK |
| Modern Weapon Controls | r16 | DEVELOPMENT candidate (starts beside MHGU Definitive Edition 4.0.0 and later) | Accepted on MHGU Recomp beside DE 6.0.0 |
| Multiplayer Roaming (`online-roaming`) | r17 | READY_TO_DISTRIBUTE, release (start-up checks only the build ID and hook sites; manifest.json) | Accepted on MHGU Recomp beside the MHGU SDK |
| Please do Better | r37 | PUBLISHED, GitHub release | MHGU Recomp with Purple-lib r17 (r36 registers on Eden too) |
| Purple-lib | r40 | PUBLISHED, GitHub release (works beside the Charge Blade to 4G plugins) | Accepted on Eden and MHGU Recomp beside those plugins |
| Purple-lib Tester | r22 | DEVELOPMENT, not for distribution | Not run; r20 on MHGU Recomp and Eden with Purple-lib r32 and r33 |
| Shared Urgent Quests | r3 | DEVELOPMENT candidate (adds Special Permit and DE Apex Deviant clears) | Not run; r2 reported working for an Eden joiner |
| Skin Loader | r211 | DEVELOPMENT candidate (plugin API, fast swaps) | Not run; r210 ran, preloads never read ready; r208 accepted |
| Skin Loader API Test | r3 | DEVELOPMENT, local test client, never published | Not run; r2 run found the preload bug |
| Village Quests in Hub | r9 | DEVELOPMENT candidate (starts beside MHGU Definitive Edition 5.0.0) | Not run; r8 accepted on MHGU Recomp beside the MHGU SDK |
| WishFinder (was Wishlist) | r163 | PUBLISHED, GitHub release (chains follow every upgrade; DE scan bounds from DE's code; skips logged) | Accepted on MHGU Recomp beside DE 6.0.0 (scan rebuilt; chains host-tested only); r162 accepted on MHGU Recomp with DE's Apex Deviants; r160 on Eden with DE 4.0.0 and 4.0.1. Needs Key Quest Markers r20+ |
| WishFinder bridge for My Weapon Tree | r12 | DEVELOPMENT candidate (4000-slot box; manifest.json) | Not run; r11 on Eden with My Weapon Tree 0.67 and WishFinder r83 |
| World Sharpness Gauge | r71 | PUBLISHED, GitHub release (start-up checks only the build ID and hook sites; info-level log; manifest.json) | Accepted on MHGU Recomp beside the MHGU SDK; r68 on Eden and Ryubing |
| HD Project, wiki cheats, DTI dumper support | — | LOCAL_ONLY | — |

Ryujinx and Switch hardware are unconfirmed for every mod unless its
`EVIDENCE.json` says otherwise.

## Last gameplay-accepted builds

The rollback for a current build that has no run of its own. Each mod keeps its five newest
candidates under `build/NAME/candidates/`, plus the accepted build. `backups/accepted/NAME/`
keeps the release that `mod_lifecycle.py rollback` restores.

| Mod | Accepted build | Rollback release |
| --- | --- | --- |
| Damage Numbers | `candidates/r51/` | `r51-before-r52/` |
| Hunter Debug | none | none |
| Key Quest Markers | `releases/r36/` | `r31-before-r32/` |
| Lock-on Target | `releases/r7/` | `r6-before-r7/` |
| Modern Weapon Controls | `candidates/r16/` | `r15-before-r16/` |
| Multiplayer Roaming | `releases/r17/` | `r16-before-r17/` |
| Please do Better | `releases/r37/` | `r31-before-api-2/` |
| Purple-lib | `releases/r40/` | `r35-before-r36/` |
| Purple-lib Tester | `candidates/r11/` | none |
| Shared Urgent Quests | `candidates/r2/` | `r2-before-r3/` |
| Skin Loader | `candidates/r208/` | `r208-before-r209/` |
| Skin Loader API Test | none | none |
| Village Quests in Hub | `candidates/r8/` | `r8-before-r9/` |
| WishFinder | `releases/r163/` | `r162-before-r163/` |
| WishFinder bridge for My Weapon Tree | `candidates/r11/` | `r11-before-r12/` |
| World Sharpness Gauge | `releases/r71/` | `r70-before-r71/` |

## Inputs and runtime paths

The table holds game inputs and build inputs. Emulators come after it.

| Purpose | Path |
| --- | --- |
| Sealed base game (v0) | `/mnt/storage2/ROM/Switch/Game/`, the XCI with title ID `0100770008DD8000` and `[v0]` |
| Sealed 1.4.0 update (v262144) | `/mnt/storage2/ROM/Switch/Update+DLC/`, the NSP with title ID `0100770008DD8800` and `[v262144]` |
| Keys for the XCI/NSP | `/mnt/storage2/ROM/Switch/keys+firmware/` |
| Copied native inputs (1.4.0 code; its `forge` is Forge 2.0.0's `subsdk9`) | `work/shared/game-exefs/` |
| Build inputs for mods on Forge 1.5.1 (`main`, `sdk`, `forge` as each `dependencies.lock.json` pins; each mod's `build.local.json` `inputs` points here or at its own `work/NAME/inputs/`) | `work/shared/forge-1.5.1/inputs/` |
| Official Forge packages | `work/shared/forge-2.0.0/`, `work/shared/forge-1.5.1/` (what the mods build on) |
| Ghidra and saved DTI | `work/research-tooling/` |

Library target: game 1.4.0, cheat build FB08F1D20FD1204F, NSO
FB08F1D20FD1204FE7070672777F869B. Check the launched version before executable
work. HD resource priorities: [mods/hd-project/README.md](../mods/hd-project/README.md).
DTI extraction is not enabled for gameplay.

## Emulators and runtime paths

- RomFS: `/mnt/storage2/Programs/MHGURecomp/data/romfs/` (MHGURecomp's copy of the 1.4.0 RomFS). The Eden dump at
  `~/.local/share/eden/dump/0100770008DD8000/` keeps only `exefs` and `nso`.
- Uninstalled library: `/mnt/storage2/ROM/Switch/cheats/mhgu/`.
- Eden packages: `~/.local/share/eden/load/0100770008DD8000/`;
  log: `~/.local/share/eden/log/eden_log.txt`.
- Ryubing 1.3.3 (latest stable; what Ryujinx reporters run), the Ryujinx test
  target: `/mnt/storage2/Programs/Ryubing-1.3.3/app/Ryujinx`, portable data in
  `app/portable/` (mods `portable/mods/contents/0100770008dd8000/`, logs
  `portable/Logs/`, MHGU save `portable/bis/user/save/0000000000000001/`).
  Build steps are in docs/TOOLS.md. The user starts it with
  `/mnt/storage2/Programs/Ryubing-1.3.3/run.sh`, which copies the Eden save in
  and, after exit, back to Eden (Eden backups in `save-backups/eden/`), and
  copies each Eden mod folder's `exefs`/`romfs` into Ryubing's mods. Enabled
  state in `portable/games/0100770008dd8000/mods.json` is Ryubing's own; only a
  mod new to that file starts with Eden's state. Never
  symlink the save: LibHac deletes and renames slot `0` on every commit.
- Ryujinx-Nextendo: `/mnt/storage2/Programs/Ryujinx-nextendo/portable/Logs/` and
  `portable/mods/contents/0100770008dd8000/` under that installation. By the
  user's decision it counts as a superset of Ryubing: a mod that works on
  Ryubing is taken to work there, so install and test on Ryubing, not here.
- MHGURecomp: `/mnt/storage2/Programs/MHGURecomp/`, Linux build (source at
  `references/MHGURecomp/`). Each mod is a folder under `mods/` beside the
  executable, NROs at `mods/NAME/romfs/nativeNX/plugins/`, ordered by
  `mods/load_order.txt`; saves are in `~/.local/share/MHGURecomp/save/save_0/`.
  The user starts it with `/mnt/storage2/Programs/MHGURecomp/run.sh`, which
  copies the Eden save in and back (backups in `save-backups/eden/`), copies
  each Eden mod's `romfs` into `mods/` except those in its `EXCLUDE` list.
  Enabled state in `load_order.txt` is Recomp's own (`EXCLUDE` mods forced
  off); only a mod new to that file starts with Eden's state. Its log is
  `recomplog.txt` beside the executable, replaced each run: `run.sh` tees the
  launcher and game output there, so the game's own `log.txt` is not written.
- So Eden's `load/` folder is the one source of mod files for all three
  emulators: a mod added or updated there reaches Ryubing and MHGURecomp at
  their next `run.sh` launch. Enabling or disabling a mod in Eden does not
  reach a host that already lists it; toggle it in that host.

## Recovery

- `docs/COMPACTION.json` (the 2026-10-15 cleanup's hashes and removed paths) and `docs/WORKSPACE_EVIDENCE.json` (workspace tool and research receipts): Git history at `29a61af8` and earlier. Live pins they held are in `scripts/baselines.json`.
- `/mnt/storage2/Programs/MHGU_Modding-pre-rewrite.git`: history before the 2026-11-11 rewrite, with its tags (`cleanup/before-stock-forge-20261015`, `archive/backups-records-20261102` holding pre-prune `work/` notes and `backups-inventory.txt`).
- Run logs removed from the docs: Git history at `84e8410` and earlier.

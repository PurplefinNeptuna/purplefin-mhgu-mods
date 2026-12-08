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
| ImGui Meter | r4 | DEVELOPMENT | NOT RUN; r3 cut Eden to 37 fps (r1 ran on MHGU Recomp, unitemized) |
| Key Quest Markers | r36 | PUBLISHED, GitHub release | MHGU Recomp and Eden |
| Lock-on Target | r7 | PUBLISHED, GitHub release (start-up checks only the build ID and hook sites) | Accepted on MHGU Recomp beside the MHGU SDK |
| Modern Weapon Controls | r15 | READY_TO_DISTRIBUTE, release | Loads on MHGU Recomp; controls accepted on r14 (Eden) |
| Multiplayer Roaming (`online-roaming`) | r17 | READY_TO_DISTRIBUTE, release (start-up checks only the build ID and hook sites; manifest.json) | Accepted on MHGU Recomp beside the MHGU SDK |
| Please do Better | r37 | PUBLISHED, GitHub release | MHGU Recomp with Purple-lib r17 (r36 registers on Eden too) |
| Purple-lib | r35 | READY_TO_DISTRIBUTE, release (start-up checks only the build ID and hook sites) | Accepted on MHGU Recomp beside the MHGU SDK; r34 on Eden |
| Purple-lib Tester | r22 | DEVELOPMENT, not for distribution | Not run; r20 on MHGU Recomp and Eden with Purple-lib r32 and r33 |
| Shared Urgent Quests | r2 | READY_TO_DISTRIBUTE, release | Eden joiner, no joiner log |
| Skin Loader | r142 | READY_TO_DISTRIBUTE, release | Accepted on MHGU Recomp (full); fast not run |
| Village Quests in Hub | r8 | READY_TO_DISTRIBUTE, release (start-up checks only the build ID and hook sites) | Accepted on MHGU Recomp beside the MHGU SDK; r7 on Eden beside MHGU Definitive Edition 3.1.0 |
| WishFinder (was Wishlist) | r161 | DEVELOPMENT candidate (reads Definitive Edition 4.0.2's 4000-record equipment box) | Not run; r160 accepted on Eden with DE 4.0.0 and 4.0.1. Needs Key Quest Markers r20+ |
| WishFinder bridge for My Weapon Tree | r12 | DEVELOPMENT candidate (4000-slot box; manifest.json) | Not run; r11 on Eden with My Weapon Tree 0.67 and WishFinder r83 |
| World Sharpness Gauge | r71 | PUBLISHED, GitHub release (start-up checks only the build ID and hook sites; info-level log; manifest.json) | Accepted on MHGU Recomp beside the MHGU SDK; r68 on Eden and Ryubing |
| HD Project, wiki cheats, DTI dumper support | — | LOCAL_ONLY | — |

Ryujinx and Switch hardware are unconfirmed for every mod unless its
`EVIDENCE.json` says otherwise.

## Last gameplay-accepted builds

The rollback for a current build that has no run of its own.

| Mod | Build | Where |
| --- | --- | --- |
| Damage Numbers | r51 (r38 on Eden) | `backups/accepted/damage-numbers/r51-before-r52/`, `candidates/r51/`, `candidates/r50/`, `candidates/r49/`, `backups/accepted/damage-numbers/r48-before-r49/`, `candidates/r48/`, `r47/`, `r42/`, `r38-accepted/` |
| Key Quest Markers | r36 (r31 before it) | `build/key-quest-markers/releases/r36/`, `candidates/r36/`, `backups/accepted/key-quest-markers/r31-before-r32/` |
| Lock-on Target | r7 (r6 before it) | `build/lock-on-target/releases/r7/`, `backups/accepted/lock-on-target/r6-before-r7/`, `candidates/r6/`, `r2/` |
| Modern Weapon Controls | r14 | `build/modern-weapon-controls/candidates/r14/` |
| Multiplayer Roaming | r17 (r16 before it) | `build/online-roaming/releases/r17/`, `backups/accepted/online-roaming/r16-before-r17/`, `build/online-roaming/candidates/r16/` |
| Please do Better | r37 (r31 on Eden, r30 on Ryubing) | `build/please-do-better/candidates/r37/`, `r31/`, `r30/` |
| Purple-lib | r35 (r34 before it) | `build/purple-lib/releases/r35/`, `backups/accepted/purple-lib/r34-before-r35/`, `candidates/r34/`, `backups/accepted/purple-lib/r33-before-r34/`, `candidates/r33/`, `r22/`, `r21/`, `r20/`, `r19/`, `r18/`, `r17/`, `r16/` |
| Purple-lib Tester | r11 | `build/purple-lib-tester/candidates/r11/` |
| Shared Urgent Quests | r2 | `build/shared-urgent-quests/candidates/r2/` |
| Skin Loader | r143 candidate (r142 accepted) | `build/skin-loader/candidates/r143/`, `backups/accepted/skin-loader/r142-before-r143/`, `build/skin-loader/candidates/r142/`, `build/skin-loader/candidates/r140/`, `backups/accepted/skin-loader/r140-before-r141/`, `build/skin-loader/candidates/r133/`, `backups/accepted/skin-loader/r130-before-r131/`, `build/skin-loader/candidates/r130/`, `build/skin-loader/candidates/r129/`, `build/skin-loader/candidates/r128/`, `build/skin-loader/candidates/r127/`, `build/skin-loader/candidates/r126/`, `build/skin-loader/candidates/r125/`, `build/skin-loader/candidates/r124/`, `build/skin-loader/candidates/r123/`, `build/skin-loader/candidates/r122/`, `build/skin-loader/candidates/r121/`, `build/skin-loader/candidates/r120/`, `build/skin-loader/candidates/r119/`, `build/skin-loader/candidates/r118/`, `build/skin-loader/candidates/r117/`, `build/skin-loader/candidates/r116/`, `build/skin-loader/candidates/r115/`, `build/skin-loader/candidates/r114/`, `build/skin-loader/candidates/r113/`, `build/skin-loader/candidates/r112/`, `build/skin-loader/candidates/r111/`, `build/skin-loader/candidates/r110/`, `build/skin-loader/candidates/r109/`, `build/skin-loader/candidates/r108/`, `build/skin-loader/candidates/r107/`, `build/skin-loader/candidates/r106/`, `build/skin-loader/candidates/r105/`, `build/skin-loader/candidates/r104/`, `build/skin-loader/candidates/r103/`, `build/skin-loader/candidates/r102/`, `build/skin-loader/candidates/r101/`, `build/skin-loader/candidates/r100/`, `build/skin-loader/candidates/r99/`, `build/skin-loader/candidates/r98/`, `build/skin-loader/candidates/r97/`, `build/skin-loader/candidates/r96/`, `build/skin-loader/candidates/r95/`, `build/skin-loader/candidates/r94/`, `build/skin-loader/candidates/r93/`, `build/skin-loader/candidates/r92/`, `build/skin-loader/candidates/r91/`, `build/skin-loader/candidates/r90/`, `build/skin-loader/candidates/r89/`, `build/skin-loader/candidates/r88/`, `build/skin-loader/candidates/r87/`, `build/skin-loader/candidates/r86/`, `build/skin-loader/candidates/r85/`, `build/skin-loader/candidates/r84/`, `build/skin-loader/candidates/r83/`, `build/skin-loader/candidates/r82/`, `build/skin-loader/candidates/r81/`, `build/skin-loader/candidates/r80/`, `build/skin-loader/candidates/r79/`, `build/skin-loader/candidates/r78/`, `backups/accepted/skin-loader/r77-before-r78/`, `build/skin-loader/candidates/r76/`, `backups/accepted/skin-loader/r73-before-r74/release/`, `candidates/r73/`, `candidates/r72/`, `candidates/r67/`, `candidates/r65/`, `candidates/r64/`, `backups/accepted/skin-loader/r50-before-r51/release/`, `candidates/r50/`, `backups/accepted/skin-loader/r49-before-r50/release/`, `backups/accepted/skin-loader/r49-withdrawn/`, `backups/accepted/skin-loader/r35-before-r36/`, `candidates/r27/`, `backups/accepted/skin-loader/r18-before-r19/`, `candidates/r18/` |
| Village Quests in Hub | r8 (r7 before it) | `build/village-quests-in-hub/releases/r8/`, `backups/accepted/village-quests-in-hub/r7-before-r8/`, `candidates/r7/`, `r6/` |
| WishFinder | r160 (r159 before it) | `backups/accepted/wishfinder/r160-before-r161/`, `build/wishfinder/candidates/r160/`, `backups/accepted/wishfinder/r159-before-r160/`, `build/wishfinder/candidates/r159/`, `build/wishfinder/candidates/r158/`, `build/wishfinder/candidates/r157/`, `build/wishfinder/candidates/r156/`, `build/wishfinder/candidates/r155/`, `build/wishfinder/candidates/r154/`, `backups/accepted/wishfinder/r153-before-r154/`, `backups/accepted/wishfinder/r152-before-r153/`, `build/wishfinder/candidates/r152/`, `backups/accepted/wishfinder/r150-before-r151/`, `build/wishfinder/candidates/r150/`, `backups/accepted/wishfinder/r149-before-r150/`, `build/wishfinder/candidates/r149/`, `r148/`, `r147/`, `r146/`, `r145/`, `r134/`, `r131/`, `r127/`, `r122/`, `r119/`, `r114/`, `r111/`, `r107/`, `r105/`, `r103/`, `r102/`, `r92/`, `r86/`, `r85/`, `r82/`, `r76/`, `r72/` |
| WishFinder bridge for My Weapon Tree | r11 | `backups/accepted/wishfinder-mwt-bridge/r11-before-r12/`, `build/wishfinder-mwt-bridge/candidates/r11/`, `r10/` |
| World Sharpness Gauge | r71 (r70 before it; r68 on Eden and Ryubing) | `build/world-sharpness-gauge/releases/r71/`, `backups/accepted/world-sharpness-gauge/r70-before-r71/`, `candidates/r70/`, `r68/` |

Older accepted C++ builds: `build/modern-weapon-controls/candidates/r10/`,
`build/please-do-better/candidates/r23/` and `r17-config1/`.

## Inputs and runtime paths

Emulator, RomFS and library paths are in the root AGENTS.md, "Runtime evidence
and installation paths". This table holds the rest.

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

## Recovery

- `docs/COMPACTION.json` (the 2026-10-15 cleanup's hashes and removed paths) and `docs/WORKSPACE_EVIDENCE.json` (workspace tool and research receipts): Git history at `29a61af8` and earlier. Live pins they held are in `scripts/baselines.json`.
- `/mnt/storage2/Programs/MHGU_Modding-pre-rewrite.git`: history before the 2026-11-11 rewrite, with its tags (`cleanup/before-stock-forge-20261015`, `archive/backups-records-20261102` holding pre-prune `work/` notes and `backups-inventory.txt`).
- Run logs removed from the docs: Git history at `84e8410` and earlier.

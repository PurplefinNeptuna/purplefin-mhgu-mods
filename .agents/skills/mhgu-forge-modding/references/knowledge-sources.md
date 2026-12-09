# Where the game knowledge came from

The understanding skill states what the game does and labels it bytes, run or inference. This page says which mod, run or file proved it, so a fact can be rechecked.

## By understanding page

| Page | Sources |
| --- | --- |
| native-gui | `mods/key-quest-markers/{DEVELOPMENT.md,EVIDENCE.json}`, `src/gui.rs`, `mods/key-quest-markers/scripts/gui_layout.py`, `tests/{resource.py,native_adapter.py}`, `research/theme-colours.json`; `mods/please-do-better/DEVELOPMENT.md` native geometry/shader findings. |
| quests-and-progression | `mods/key-quest-markers/core/src/lib.rs`, `src/{native.rs,offers.rs,gui.rs}`, `scripts/{quest_unlocks.py,hunter_arts.py,urgent_chain.py}`, `DEVELOPMENT.md` native classification/special urgents/talk selector, ARM adapter tests, `EVIDENCE.json`; saved Ghidra/DTI and copied resources. Runtime base-game and optional-HD acceptance is dated 2026-10-15 on Eden/Linux; individual quest-state coverage is not exhaustive. |
| multiplayer-and-areas | `mods/online-roaming/DEVELOPMENT.md`, `mods/shared-urgent-quests/DEVELOPMENT.md`. |
| chat | Static reads of the 1.4.0 main with `scripts/research_tools.py` (dis, xref, word), the DTI dump and `StartMenuMsg_eng.gmd` from the RomFS, done for Skin Loader player sync. |
| resources-and-tooling | `docs/TOOLS.md`, `mods/hd-project/README.md`, shared ARC/GMD tests and build receipts; offline wiki CFileIndex, Weapon-Parameter-Modding, Item-Editing, Font-Editing, Model-and-Texture-Extract, audio pages; `references/MHGU-Modding/templates/` (checked by `scripts/check_wiki_templates.py`) and `weapon_MV_Index/`. Wiki claims not verified locally retain lead status. |
| damage-and-cameras | `mods/damage-numbers/src/{signatures.rs,gateway.S,runtime.rs,render.rs}`, `core/src/{capture.rs,mailbox.rs,lib.rs,presentation.rs}`, tests, `DEVELOPMENT.md`, `EVIDENCE.json`; read-only projection research under `work/damage-numbers/projection-r27/native/` when present. |
| cameras | `./scripts/tool.sh research dis 0x18ffc` and the DTI dump (`sFestaCamera`, `sCamera::Viewport`, the camera classes); Damage Numbers `core/src/capture.rs` (village lag); Skin Loader `src/area_color/camera.rs` logs each viewport's camera, and its runs go in its `EVIDENCE.json`. |
| rewards-and-luck | `mods/please-do-better/DEVELOPMENT.md` count, copy, layout and reward-page sections; `core/src/{attribution.rs,quantity.rs,mode.rs}`, `src/{runtime.rs,gateway.S}`, native tests, `research/{patch-sites.json,highlight-fixtures.json}`, `EVIDENCE.json`; original main and retained reward-page receipts when available. |
| quest-files | `mods/wishfinder/{DEVELOPMENT.md,core/src/quest_build.rs,core/src/quests.rs,core/src/definitive_edition.rs}`, `mods/wishfinder/scripts/generate_quests.py`, `work/wishfinder/` notes above. |
| armor-models | `mods/skin-loader/DEVELOPMENT.md`; `work/skin-loader/{DESIGN.md,resource-sharing.md}`; `mods/skin-loader/scripts/make_skin.py`; RomFS scans of `nativeNX/arc/player/com/*/*/*.arc` and model triangle counts; the installed `skin-loader-skins` material rows; `work/research-tooling/dti/dti.jsonl`; the exporter's physics and collision runs (`tools/mhgu-skin-exporter`); `references/MT_Framework_Tools` (CTC, CCL); a player LMT track scan; Sophie skin runs (`work/atelier-resleriana/NOTES.md`); f/001 joint tables of the RomFS and three third-party skins (`/mnt/storage2/Downloads/MHGU/`). |
| weapon-models | `work/skin-loader/WEAPONS-PLAN.md` (static research), `./scripts/tool.sh research dis` of `0x2875c0`, `0x27b34c`, `0x15339c`, `0x288d10`, `0x2899fc`, `0x27bce0`, `0x27bdd8` and `0x279f14` in the checked 1.4.0 main, a scan of its `movw` uses of `0x2464`, `0x2739` and `0x146f` and of the DTI vtables' slots 10 and 147, a scan of every `nativeNX/arc/weapon/w*/*.arc` and `loc/arc/resident.arc` in the 1.4.0 RomFS, `work/research-tooling/dti/dti.jsonl` for type and field names. |
| discovery-and-evidence | `docs/TOOLS.md`, `scripts/{research_tools.py,mhgu_binary.py,dti_dumper.py}`, `scripts/ghidra/`, saved summary/provenance, `mods/dti-dumper-support/README.md`, `references/MHGU-Modding.wiki/`, and `references/MHGU-Modding/`. [Workspace and sources](workspace-and-sources.md) provides snapshot revisions and machine paths. |
| input-and-actions | `mods/modern-weapon-controls/core/src/` (input, binding, bowgun and install), `src/`, `DEVELOPMENT.md`, `core/src/signatures.rs`, native tests, `RUNTIME_RESULTS.json`, `EVIDENCE.json`. Static coverage of 84 weapon/style combinations and 8 Prowler biases is not an exhaustive gameplay run. Target camera: `mods/lock-on-target/docs/worked/hooks.md`; for large-monster targets, `./scripts/tool.sh research dis` of `0x29a58`, `0x29870`, `0x5d410`, `0x5d628`, `0x4ebcc`, `0x6fb14` and `0x50b64`'s table, and a scan of indexed stores in `0x58000..0x62000`. |
| sharpness | `mods/world-sharpness-gauge/{DEVELOPMENT.md,core/src/lib.rs,src/insert.rs}`; `work/world-sharpness-gauge/{PHASE0_RESEARCH.md,PHASE2_RESEARCH.md,PHASE5_RESEARCH.md,hud0-sharpness.json}`. |
| rendering | `work/skin-loader/render-tools/` (shaders translated with MHGURecomp's `translate.c`, the game's NVN name order); Skin Loader r19 to r22 runs on MHGU Recomp and Eden (`mods/skin-loader/EVIDENCE.json` runtime_r19 to runtime_r22_eden). Lights and shadows: DTI (`research find --kind dti`), Skin Loader r85 on MHGU Recomp (`runs_r85_2026_12_03`), and a scan of `root.arc` fragments with `work/skin-loader/shaded/spk.py` and `maxwell.py`. Model joints: `uModel` DTI and the bytes of main+0x93c228..0x93c274; the shadow map key match from runs_r92. |
| file-formats (MtFile paths) | `./scripts/tool.sh research dis` of `MtFile::canonicalizePath` `0x8292ec` and `MtFile::open` `0x82b1ec` in the checked 1.4.0 main; `work/skin-loader/FEATURES-PLAN.md` phase 2. |
| file-formats (TEX levels, GFD) | `boss_demo_00_HQ` and `boss_demo` in `eng/arc/ui/questUIDemo_eng.arc`, `font_festa_00_HQ` in `loc/arc/resident.arc`; `research dis` of `main+0xb82858`; `mods/damage-numbers/{scripts/game_font.py,tests/game_font.py}`; `work/damage-numbers/native-hud-research.md`. |
| save-data | `work/save-guard/notes.md` (static: main's disassembly and MOD0 relocations, the decompressed `sdk` and its symbols); `tools/forge-local/source/forge/fs.cpp`; `references/eden/src/core/hle/service/filesystem/fsp/fs_i_filesystem.cpp`; WishFinder `src/save_lock.rs` and its adapter fakes; the lock taken live on Eden (WishFinder r148, `EVIDENCE.json` runtime_r148_eden_2026_11_25). The loaded slot and the `system` header: main's disassembly and Ghidra export of `0x2c7b8`, `0x3e0d58`, `0x3e11a8`, `0x3e1208`, the requesters and the flow table at `0x3e6458`; four Eden `system` saves read with Python; WishFinder `src/save_slot.rs`; its slot switches logged on Eden and Recomp (r150, `EVIDENCE.json` runtime_r150_recomp_eden_2026_11_27). |

## By topic

| Topic | First sources to inspect |
| --- | --- |
| Discovery / executable identity | `docs/TOOLS.md`, `scripts/{research_tools.py,mhgu_binary.py}`, `work/research-tooling/ghidra-export/summary.json`, DTI provenance |
| DTI trial / limitations | `mods/dti-dumper-support/README.md`, `scripts/dti_dumper.py` |
| Native GUI | Key Quest Markers `src/{gui.rs,native.rs}`, `mods/key-quest-markers/scripts/gui_layout.py`, `tests/native_adapter.py`, `research/theme-colours.json`; Please do Better native geometry research |
| Sharpness | World Sharpness Gauge `DEVELOPMENT.md`, `core/src/lib.rs`, `src/insert.rs`; `work/world-sharpness-gauge/PHASE*_RESEARCH.md` |
| Quests / progression | Key Quest Markers `core/src/lib.rs`, `src/{native.rs,offers.rs}`, native tests and `DEVELOPMENT.md` |
| Input / actions | Modern Weapon Controls `src/`, `core/src/`, native fixtures, `core/src/signatures.rs`, `DEVELOPMENT.md`, `RUNTIME_RESULTS.json` |
| Damage / cameras | Damage Numbers `src/signatures.rs`, `core/src/{capture.rs,lib.rs,presentation.rs,mailbox.rs}`, tests, `work/damage-numbers/projection-r27/` |
| Rewards / Luck | Please do Better `src/runtime.rs`, `core/src/{quantity.rs,attribution.rs}`, native fixtures, `DEVELOPMENT.md`, research/layout receipts |
| Resource/tool workflows | `docs/TOOLS.md`, tool wrappers/tests, offline wiki/templates/indexes, `mods/hd-project/README.md` |
| Exact current release/evidence scope | Each mod's `DISTRIBUTION.json` / `EVIDENCE.json` |

Current instructions and source establish present implementation. Dated evidence retains original hashes/claims. Mod development documents include older investigations, so check the current release/source before copying a color, loader assumption, fixed key count, hook recipe, or unresolved-state workaround. Superseded materials live in Git or accepted backups.

Sound samples, `sbkr.py`, `srqr_map.py ARC KEY` (every request, group, key and wave) and `dsp2wav.py ARC PREFIX OUTDIR` are in `work/wishfinder/sound-samples/`; the MSS decoder is `work/wishfinder/mss.py`. Addresses in MHGURecomp's source are the game's plus `0x200000`.

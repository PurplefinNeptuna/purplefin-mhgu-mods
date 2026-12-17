# Installed modding toolkit

Double-click `START_TOOLS.sh` > **Execute**, or run
`./START_TOOLS.sh`. Select a tool > **Launch selected tool**. Startup output is
logged; closing the launcher leaves tool windows open.

Downloads, runtimes, Python/Node dependencies and Wine files:
`tools/`; settings: `tools/state/` where supported. Existing GIMP,
FFmpeg, Wine, Node, compiler/Qt are reused; no system packages installed.

## Available tools

| Tool | Role | Launcher |
| --- | --- | --- |
| [SaladSoftware](https://github.com/RTHKKona/SaladSoftware) 2.4.2 | ARC extract/repack GUI and CLI | `./scripts/tool.sh salad` |
| [Pax Arc Explorer](https://github.com/Paxlord/pax_arc_explorer) 0.0.9 | Native ARC browser and texture viewer | `./scripts/tool.sh pax` |
| [Kuriimu2](https://github.com/FanTranslatorsInternational/Kuriimu2/releases/tag/1.2.1) 1.2.1 | ARC/texture editing; GUI and interactive CLI | `./scripts/tool.sh kuriimu` |
| [ImHex](https://github.com/WerWolv/ImHex/releases/tag/v1.38.1) 1.38.1 | Native binary editor | `./scripts/tool.sh imhex` |
| [Blender](https://download.blender.org/release/Blender4.5/) 4.5.14 LTS | Model inspection/editing | `./scripts/tool.sh blender` |
| [Blender](https://download.blender.org/release/Blender3.0/) 3.0.1 | MT Framework Tools as skin makers run it | `tools/blender/blender-3.0.1-linux-x64/blender` |
| [Revil Toolset](https://github.com/PredatorCZ/RevilLib/releases/tag/nightly) 2.10.201 | MOD-to-GLTF and TEX-to-DDS, other MT Framework converters | `./scripts/tool.sh revil MODULE INPUT` |
| GIMP 3.2.6 | Image/texture editing; existing system installation | `./scripts/tool.sh gimp` |
| Atelier viewer | Our viewer for Atelier outfits and exported skins, with MHGU motions and sounds; see `tools/atelier/README.md` | `./scripts/tool.sh atelier-viewer` |
| Atelier voices | Our builder of a skin's `voice.arc` from Atelier clips; shares the viewer's data | `./scripts/tool.sh atelier-voices` |
| [Audacity](https://github.com/audacity/audacity/releases/tag/Audacity-4.0.1) 4.0.1 | Waveform editing and loop-point selection | `./scripts/tool.sh audacity` |
| [IFRIT](https://github.com/RTHKKona/HBMK-IFRIT) | Opus and DSP/Capcom ADPCM encoding | `nxaenc`, `adpcm-encoder`, `adpcm` launch commands below |
| IFRIT STQR editor | Browser editor for audio metadata | `./scripts/tool.sh stqr` |
| [Titanbreak](https://github.com/RTHKKona/Titanbreak-Tools) | Monster HP, rage, loot, stagger, resident data | `./scripts/tool.sh titanbreak` |
| [MHGUQuestEditor](https://github.com/Fexty12573/MHGUQuestEditor) | Native Linux quest editor built from source | `./scripts/tool.sh quest` |
| [GMD](https://github.com/beeequeue/gmd) | Text decoding/encoding; current upstream source build | `./scripts/tool.sh gmd --help` |
| `scripts/recomp_imgui.gdb` | Reads MHGURecomp's live plugin ImGui pool under gdb: mirrors in use and free, a per-object-class histogram, and per-caller counts grouped by the plugin module that made the call | `cd /mnt/storage2/Programs/MHGURecomp && gdb -q -x ../MHGU_Modding/scripts/recomp_imgui.gdb --args ./mhgurecomp`, then `imgui_dump`, `imgui_watch`, `imgui_owners`, `imgui_mods` (attaching to a running process needs `kernel.yama.ptrace_scope=0`) |
| [Ghidra](https://github.com/NationalSecurityAgency/ghidra/releases/tag/Ghidra_12.1.4_build) 12.1.4 | Imported MHGU 1.4.0 code database, disassembly and decompilation | `./scripts/tool.sh ghidra` |
| [Il2CppDumper](https://github.com/Perfare/Il2CppDumper/releases/tag/v6.7.46) 6.7.46 | Dumps Unity IL2CPP games to `dump.cs`, `script.json` and a dummy DLL; used on the Atelier Resleriana JP assemblies | `dotnet tools/il2cppdumper/Il2CppDumper.dll ASSEMBLY METADATA OUTDIR` (its runtimeconfig carries `rollForward: LatestMajor` for the .NET 10 host) |
| [MHGU DTI dumper](https://github.com/Fexty12573/mhgu-dti-dumper) | Runtime reflection results indexed; extraction plugin removed after trial | `./scripts/tool.sh research find QUERY --kind dti` |
| [forge-rs](https://github.com/Fexty12573/forge-rs) 2.0.0 | Rust Forge plugin crates and Cargo scaffold/build command; isolated runtime (every mod vendors 1.5.0) | `./scripts/tool.sh forge-rs status` |
| Wiki model plugins | MHGU MaxScript import/export resources | `./scripts/tool.sh model-plugins` |
| MHGU Appearance Studio 0.1 (MHGU外观工坊, Daozaa) | Windows app: model to armor MOD with CTC/CCL physics and motion preview; bundles stock player ARCs | Not launched; `tools/mhgu-appearance-workshop/MHGUAppearanceStudio/MHGUAppearanceStudio.exe` |
| Wiki binary templates | 010 Editor `.bt` reference files | `./scripts/tool.sh templates` |

Download hashes: `tools/downloads/download-manifest.json`. They were checked
against supplied GitHub digests, Blender's official SHA-256 and .NET's SHA-512;
local hashes without an upstream digest establish inventory, not authenticity.

## Current source checkouts

One checkout per upstream repository is retained. Update it directly; do not
create an additional upstream directory. The two pinned
baselines are submodules (`git submodule update --init --recursive`); the rest
are ignored research clones, made by hand from the listed upstream. `tools/`
holds what is built or run; a source that is only read goes in `references/`,
with its revision in `references/provenance.json`.

| Source | Checkout |
| --- | --- |
| Forge 2.0.0 | `tools/forge-local/`, submodule of https://github.com/Fexty12573/forge.git |
| MHGURecomp 0.20.0+ | `references/MHGURecomp/` (blobless sparse clone of https://github.com/morerokk/MHGURecomp at commit `f22f026` (11 past tag `0.20.0`): `runtime`, `tools`, `docs`, `third_party/cimgui/imgui`; `tools/` is gitignored) |
| forge-rs 2.0.0 | `tools/forge-rs/`, submodule of https://github.com/Fexty12573/forge-rs.git |
| hactool | `tools/hactool-source/` (https://github.com/SciresM/hactool.git) |
| Eden | `references/eden/` (https://git.eden-emu.dev/eden-emu/eden.git) |
| Ryujinx-Nextendo | `references/ryujinx-nextendo/` (https://github.com/NextendoNetwork/Ryujinx-Nextendo.git) |
| MHGU Definitive Edition 6.0.0 | `references/MHGU-Definitive-Edition/` (clone of https://github.com/Scrimas/MHGU-Definitive-Edition with its tags, checked out at `v6.0.0`, commit `ff4f99f`; WishFinder's `core/src/definitive_edition.rs` comes from `v3.1.1`'s `allocations.toml`). Installed mod files: `/mnt/storage2/Programs/MHGU-DE/mod/` |
| MHGU Charge Blade to 4G docs | `references/MHGU-Charge-Blade-To-4G/` (`docs/` and `README.md` of https://github.com/Lawrence-al/MHGU-Charge-Blade-To-4G at commit `c1e5693`, in Chinese; later commits turn the docs into stubs pointing at the author's private notes). Charge Blade Forge plugins in Rust: moveset, SAED, hitdata, presentation |
| MHGU Charge Blade to 4G source | `references/MHGU-Charge-Blade-To-4G-source/`, a git clone of the same repository at `87b5ec9`. Its `shared/native_options.rs`, the start menu and Options vtable patches, was never committed, so the tree does not build |
| Ryubing | same checkout, remote `ryubing` (https://git.ryujinx.app/projects/Ryubing.git), tag `ryubing-1.3.3` = upstream `1.3.3`, commit `e2143d43b` |
| Daozaa's render plugins | `references/MHGU-Character-Render-Fix/` (commit `6844b31`) and `references/MHGU-Anime-Toon/` (commit `601fc87`), clones of https://github.com/Daozaa. C Forge plugins for Recomp that wrap the game's NVN table, as Skin Loader does. No license |
| resleriana_tools | `references/resleriana-tools/` (https://github.com/hax0r31337/resleriana_tools at commit `4291b8a`, MIT). Read-only source of the Aktk bundle header and cipher recipe behind `work/atelier-resleriana-jp/decrypt_all_jp.py` |
| MT Framework Tools 1.4.28 | `references/MT_Framework_Tools/` (Daozaa, commit `70ed1aa`). Blender 3.0 add-on: MOD, TEX, CTC, CCL and XFS import and export. MIT |
| MHGU Workshop 5.8.7 | `references/MHGU_Workshop/` (Daozaa, commit `2fd1064`). tkinter ARC, MRL and TEX editor. MIT |
| MHGU Skin Exporter | `tools/mhgu-skin-exporter/`, our fork of https://github.com/morerokk/mhgu-skinloader-blenderexportplugin (remote `upstream`, base `20145dc`, branch `skin-loader-physics`). Blender 4.2 add-on that writes Skin Loader skins. GPL-3.0-or-later. Settings, the Height and Legs fit and checks for a Unity rip: its guide (`mdbook build guide`) |
| AR bundle decrypter | `references/ar-bundle-decrypter/AR_Bundle_Decrypter.py`, one file from ResHax topic 19346, supplied by the user. Atelier Resleriana PC bundle cipher, used by `work/atelier-resleriana` (divisor fixed there). No license |

Ryubing 1.3.3 is built from `git archive ryubing-1.3.3` into
`/mnt/storage2/Programs/Ryubing-1.3.3/src/` with the release workflow's command,
`dotnet publish -c Release -r linux-x64 -o ../app -p:Version=1.3.3 -p:DebugType=embedded -p:SourceRevisionId=e2143d4 src/Ryujinx --self-contained`
(.NET 9). Its `nuget.config` feeds are gone: point `LibHacAlpha` at
`https://git.ryujinx.app/api/packages/projects/nuget/index.json` and drop the
`Ryujinx.UpdateClient` source and mapping, so nuget.org supplies
`Ryujinx.UpdateClient`/`Ryujinx.Systems.Update.Common` 1.0.44. A `portable/`
folder beside the executable makes it portable. The lsfg-vk layer attaches to
any executable named `Ryujinx` through the user's `3x` profile; launch with
`DISABLE_LSFGVK=1` to run without it.

`./scripts/tool.sh forge-rs status` checks source and converter fingerprints.
The pinned cargo-forge converter remains 1.4.1; it builds the self-contained
2.0.0 Rust bindings offline (all features), and the 1.5.0 bindings every mod vendors. Source updates do not install loaders.

Offline MHGU references/wiki are `references/MHGU-Modding/` and
`references/MHGU-Modding.wiki/`; their source revisions are in
`references/provenance.json`. Use targeted grep searches in template/hash/resource
indexes and weapon motion-value indexes. Some fields are WIP/MHXX-specific;
verify game/version, offsets, types, counts and bytes against the actual input.
Model tutorials establish extraction/conversion, not a complete import workflow.
Ghidra/DTI search: [Code research](#code-research-ghidra) below.

## Code research (Ghidra)

Open the imported MHGU 1.4.0 database with `./scripts/tool.sh ghidra` (or the
**Ghidra** entry in `START_TOOLS.sh`), then double-click `MHGU_1.4.0`. Ghidra
12.1.4 lives in `tools/ghidra/`, its settings in `tools/state/ghidra/`, and it
runs on the system OpenJDK. The import came from a Ghidra 11.0.3 database and
kept its analysis, with reanalysis off.

| Material | Path |
| --- | --- |
| Supplied GZF, unchanged | `work/research-tooling/inputs/MHGU_1.4.0.gzf` (from `/mnt/storage2/Downloads/MHGU/MHGU_1.4.0.gzf`, SHA-256 `b4b94c526f2d0b1b91dbcbd4bd5f411479a5db7270de04a50605f61db649f99a`; author not established) |
| Editable project | `work/research-tooling/ghidra-projects/MHGU_1.4.0.gpr` |
| Search indexes and byte comparison | `work/research-tooling/ghidra-export/`, `summary.json` |
| Saved DTI dump and index | `work/research-tooling/dti/` |
| Import/export logs | `work/research-tooling/ghidra-*.log` |

Searching (`research find/xref/word/dis/vtable`), refreshing the indexes
(`research export --targets`), the image base and the database's known byte
difference are in the mhgu-understanding skill:
`references/discovery-and-evidence.md` and `references/research-playbook.md`.
The DTI dumper's recipe and trial rules are in
[mods/dti-dumper-support/README.md](../mods/dti-dumper-support/README.md).
Game-derived databases and exports stay out of Git.

## ARC workflow

Copy the needed original ARC into `work/<mod>/`. Example:

```bash
./scripts/tool.sh salad extract work/my-mod/quest.arc
# Edit files inside work/my-mod/quest_arc/.
./scripts/tool.sh salad inject-recursive work/my-mod --move-originals
```

The last command recursively rebuilds matching ARC/folder pairs. Scope its
directory to the mod. `--move-originals` keeps `original_data`; leave
automatic backup deletion off. SaladSoftware's scratch `inject` uses
defaults, so avoid it for existing archives.

Launcher sets Kuriimu2's required plugin working directory. For misread
`/mnt/...` paths, use its printed `/tmp/mhgu-kuriimu-.../workspace` alias in Open/Save.
It points to the workspace and disappears on exit; launcher arguments are
rewritten automatically:

```bash
./scripts/tool.sh kuriimu work/my-mod/quest.arc
./scripts/tool.sh kuriimu-cli
```

For manual plugin selection, MHGU archives use **MT Framework / MT ARC**.
Its CLI plugin ID is `5a2dfcb6-60d6-4783-acd1-bc7fb4a65f38`.
The archive CLI context uses `back-to-main` before `exit`.

## Models, textures, text, and audio

```bash
./scripts/tool.sh revil mod_to_gltf work/my-mod/model.mod
./scripts/tool.sh revil mtf_tex_to_dds --platform NSW work/my-mod/texture.tex
./scripts/tool.sh gmd decode --out work/my-mod/text-json work/my-mod/text.gmd
./scripts/tool.sh gmd encode --out work/my-mod/text-rebuilt work/my-mod/text-json/text.gmd.json
```

Verify GMD format first. npm 0.2.0 dropped 19 metadata fields from keyed
`CharMakeMsg_eng.gmd`; newer/default source rejects it with `Mobile format not implemented`.
Non-keyed `spt_act_base_eng.gmd` round-tripped byte-identically. Neither safely
handles keyed GMD without a preservation workflow. Accepted metadata formats
also need review: JSON omits bucket data.

IFRIT's Windows batch hub uses Windows-specific commands. On Linux, use the
installed encoder wrappers and the HTML STQR editor:

```bash
./scripts/tool.sh ffmpeg -i work/my-mod/music.wav -ar 48000 -ac 2 -f s16le work/my-mod/music.raw
./scripts/tool.sh nxaenc -r 48000 -c 2 -i work/my-mod/music.raw -o work/my-mod/music.opus
./scripts/tool.sh adpcm work/my-mod/effect.wav work/my-mod/effect.adpcm
./scripts/tool.sh stqr
```

`nxaenc`/`adpcm-encoder` use Wine in `tools/wine-ifrit`,
translating paths. `adpcm` uses IFRIT Python, native FFmpeg and Wine
to produce Capcom ADPCM. Match channels, sample rate and loop format; music
looping/STQR needs separate edits.

Blender GLTF/GLB import supplies no MHGU `.mod` exporter. MHGU
MaxScripts need licensed compatible 3ds Max. 3ds Max/Photoshop/010 Editor are
uninstalled. ImHex cannot run `.bt`; use templates as format
references. Several are wrong for some files (weapon families,
`apd`, keyed `gmd`); check the verified list in
`.agents/skills/mhgu-understanding/references/resource-editing.md` first.

## Local compatibility adjustments

- Pax uses project-local LLVM 19 C++/unwind libraries from Debian packages.
- ImHex uses a private runtime directory with mode 0700, preserving the host's
  runtime directory permissions and Wayland socket address.
- Kuriimu2 uses private .NET 3.1.32, legacy SSL libraries, and invariant
  globalization. Rolling it forward to .NET 9 started the CLI but crashed its
  GUI; the matching runtime passed the startup check.
- MHGUQuestEditor uses the installed Qt 6 and GCC. Build flags are
  `-fpermissive -fno-char8_t`; `scripts/tool-patches/quest-editor-linux.patch`
  adds explicit Qt index casts and the missing `<ctime>` include. To rebuild:

```bash
cmake -S tools/quest-source -B tools/quest-build -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
  '-DCMAKE_CXX_FLAGS=-fpermissive -fno-char8_t'
cmake --build tools/quest-build --parallel 6
```

## Known limits

Tools passed desktop startup checks, and SaladSoftware no-edit repacks were byte-identical (468 and 328 resources). No in-game validation, quest-save validation, texture replacement or import test, music playback or loop test, or model-export round trip has been performed. `tools/downloads/` keeps provenance and checksums. Evidence: `work/tool-smoke/`.

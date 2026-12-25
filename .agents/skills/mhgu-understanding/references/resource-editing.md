# Find and edit resources without losing data

## Locate the input

Use `find` on a dump or copied extraction and targeted `grep -n` on indexes. The offline `CFileIndex.md` maps ARC containers and internal resources. Search a basename, internal path, extension/type hash, and language variant. Its Windows separators are index notation; Linux paths and case must match actual files.

```sh
grep -nE -m 8 'itemData|weapon07BaseData' references/MHGU-Modding.wiki/CFileIndex.md
find references/MHGU-Modding/templates references/MHGU-Modding/weapon_MV_Index
```

| Target | Search location / reference lead |
| --- | --- |
| Monster files | `nativeNX/arc/enemy/em*.arc`, Monster-IDs, Monster-Modding, templates |
| Weapons/actions | `nativeNX/arc/player/quest/wXX.arc/player/param`, weapon ID lists, `weapon_MV_Index/`, command/attack templates |
| Armor models | `nativeNX/arc/player/com/m` or `/f`, piece-specific ARC files |
| Item/armor tables | MHGU `nativeNX/loc/arc/resident.arc/table`; MHXX wiki examples may use a different root |
| Quest groups/counter | Exact common ARC variant and internal QSG/GUI entry, Quest-IDs, native quest readers |
| Text | GMD messages, language-specific entries, localized resident archives |
| Fonts | `nativeNX/<language>/GUI/02_common/font/font_festa.gfd` plus matching resident TEX pages |
| Audio | Audio-Index and Audio-Files-And-Extensions, STQR metadata and actual encoded stream |

Wiki table claims are leads, not all locally validated formats. itemPreData combination inputs refer to table positions, not necessarily item IDs. Preserve header counts and unknown fields and verify against the actual resource/native consumer before editing. The wiki documents some weapon durations in 60-Hz units despite 30fps rendering, while other values are seconds. Determine each field's units rather than scaling all parameters alike.

## Wiki `.bt` templates checked against 1.4.0

`python3 scripts/check_wiki_templates.py [ROMFS]` tests 27 of the 66 templates in `references/MHGU-Modding/templates/` against the RomFS dump: header plus count times packed record size must equal the file size (run 2026-10-20). A fit proves record size only, not field names or meanings. The other 39 (variable or nested layouts such as `stqr`, `mfx`, `xfs`, otomo skill files, audio) are untested.

| Status | Templates |
| --- | --- |
| Fit every file | `arc` (same layout as `mhgu_assets.read_arc`), `wpd`, `wcd`, `wXXm`, `itemData` (44), `itemPreData` (24), `alchemyData`, `amlt`, `amskl`, `amslt`, `sem`, `slt`, `ssjje`, `sup`, `tril`, `skd`, `emsizetbl`; `gui` magic/version only on all 1,972 files, body unverified |
| Fit some files | Weapon templates, below. `gmd` fits 11,514 unkeyed files, but misses all 485 keyed files and reads the file name as entry 0; use `tools/gmd` instead. `rem` fits 6,553 files; `guestRemData` shares the type with a 67-byte record |
| Wrong | `apd` armor recipes: template 38 bytes, all five `armorCreateA0x` files use 42. `ot_lvl` record fits, but real files start with `00 00 80 3F`, not the listed ID bytes |
| No file found | `itemPreTypeData` hash `63D62424` is absent from the dump |

Weapon tables in `loc/arc/resident.arc/table`, real record size per family:

| Table | Template fits | No template (real size) |
| --- | --- | --- |
| `weaponXXBaseData` | `w00d` (33): GS, SnS, Hammer, Lance, LS, Bow, HH; `w04d` (32): HBG, LBG | SA, GL, DB, IG, CB (34) |
| `weaponXXLevelData` | `w00d_lvl` (15): GS, SnS, Hammer, Lance, LS, IG; `w04d_lvl` (100): HBG, LBG | GL, HH (16); SA, DB, CB (17); Bow (31) |

Never apply a template to a family it misses. Derive missing fields from Ghidra/DTI first, then add the family to the script.

## ARC copy/edit/repack

Copy and SHA-256 the original before editing. Keep the containing archive, entry inventory, payload hashes, and original repack baseline. Never edit the only dump/library copy.

```sh
./scripts/tool.sh salad extract work/my-mod/quest.arc
# Edit the intended copied entry.
./scripts/tool.sh salad inject-recursive work/my-mod --move-originals
```

Scope recursive inject to the mod's work directory. `--move-originals` keeps `original_data`; leave automatic backup deletion off. Scratch `inject` uses defaults unsuitable for preserving an existing archive. Re-extract the rebuilt ARC and compare entry names/types/counts, changed data, and every unrelated payload. A successful tool exit is insufficient.

SaladSoftware 2.4.2 no-edit smoke repacks of copied Barioth/localized quests were byte-identical, with 468/328 resources; a changed-entry check preserved unrelated payloads. Those results apply to those inputs. Large shader root ARC resource length required a 30-bit field; an ordinary 24-bit helper cannot silently handle every archive.

Kuriimu2 uses MT Framework / MT ARC, plugin ID `5a2dfcb6-60d6-4783-acd1-bc7fb4a65f38`. Launch through `./scripts/tool.sh kuriimu PATH` or `kuriimu-cli` for the correct working directory/private runtime. If its GUI misreads a Linux absolute path, use the printed temporary workspace alias. CLI archive context needs `back-to-main` before `exit`.

## Text, fonts, and textures

```sh
./scripts/tool.sh gmd decode --out work/my-mod/text-json work/my-mod/text.gmd
./scripts/tool.sh gmd encode --out work/my-mod/text-rebuilt work/my-mod/text-json/text.gmd.json
./scripts/tool.sh revil mtf_tex_to_dds --platform NSW work/my-mod/texture.tex
```

Classify GMD format before conversion. npm gmd 0.2.0 dropped 19 metadata fields from keyed `CharMakeMsg_eng.gmd`. The newer/default build rejects it with `Mobile format not implemented`. Non-keyed `spt_act_base_eng.gmd` round-tripped byte-identically. General keyed-GMD editing remains unverified; JSON export can omit bucket data. A few purpose-built bounded text changes do not establish a general encoder.

Native fonts pair GFD glyph mapping/metrics with TEX atlas pages. Altering page images without updating Unicode/page/position/advance/size data breaks text. The offline font tutorial describes packed glyph fields and layout adjustments. Validate the real header and entry stride before editing. Larger glyphs can require companion line/window textures. Preserve language and controller prompts while merging font assets.

The item icon atlas `GUI\99_texture\HD_cmn_icon_GSM_NOMIP` is in every language's `<lang>/arc/resident_<lang>.arc` (type `0x241f5deb`): gray RGBA8 art in the `rTexture` and block-linear layouts of [File layouts](file-formats.md#file-layouts). The base game's is 512x1024 (2,097,176 bytes unpacked); a replaced atlas can be 1024x2048 (8 MiB), so never assume the size.

It holds each icon twice: 32-texel cells from the top (`mIconType`, ten to a row), and 48-texel cells from y 416 in the same order. All are scaled with the width. Checked on cells 2, 13, 21 and 36 at both sizes. Some cells are drawn differently per language: cell 9 (ore) in German, Italian and Spanish.

Monster icons are in two sheets beside that atlas, `HD_cmn_micon00_BM_MQ_NOMIP` and `HD_cmn_micon01_BM_MQ_NOMIP`. The base game's are BC3, 512x1024 and 512x512. The `chT` and `chS` archives keep them under `eng\`.

- Cells are 72x72 texels, 7 to a row: x = (cell % 7) * 72, y = (cell / 7) * 72. `micon00` holds cells 0 to 97. `micon01` starts at 98, so subtract 98 there first. The last cell drawn is 140. Bytes; every cell decoded and looked at.
- Crop all 72 texels. A 70x70 crop one texel in cuts the edge off 18 base icons. A grid of 64 texels, 8 to a row, gets cell 0 almost right and nearly every other icon wrong.
- `0x560ca4` takes the monster ID in r1 and returns the cell. It gets the `monsterName` index from `0x50b64`, then reads the u32 table `0x162e7f8`. Bytes; art checked by eye.
- The cell and the name index are equal for 106 of the 137 IDs. They differ for 31, all from index 105 up. Valstrax is name 132 and cell 140; Ahtal-Ka is name 134 and cell 139. All three Fatalis IDs give cell 41, a question mark. Bytes.
- `0x50b64` searches 137 pairs of {u32 ID, u32 index} at `0x1597ea4` and returns -1 for an unknown ID. Enemy init `0x6fb14` stores the index in the byte at monster +0xb5f6. Bytes.
- Two replaced pairs were decoded. Both are twice as wide and high, on the same grid. One is BC3. The other is RGBA8, and its `micon00` unpacks to 8,388,632 bytes. Read the format and size from the header, and scale the cells by width / 512. Bytes.
- Set no small size limit, and decode only the cell you need: a whole 1024x2048 sheet is 8 MiB as RGBA8. A plugin with a 4 MiB limit showed no icon from the RGBA8 pair. Run on MHGU Recomp.

Monster names are `<lang>\GUI\06_msg\monsterName_<lang>` in `<lang>/arc/resident_<lang>.arc`, 268 strings in all seven languages. Strings 0 to 136 follow the name index above. Strings 133 and 249 are empty in every language, so a reader must not take an empty string as the end or an error. Bytes.

BC formats tile 4x4 blocks (8 bytes BC1, 16 bytes BC3): `HD_questCounter_BM_NOMIP` (1024x1024), `HD_lobby00_BM_NOMIP`, `HD_window_BM_MQ_NOMIP` and `HD_custom_pnl2_BM_NOMIP` (512x512) are BC3 in `resident_eng.arc`, decoded and checked by eye.

GMD text tables (layout in the table below): `resident_<lang>.arc` `weapon13MsgData`, `itemData`, `CommonMsg` and `StartMenuMsg` have the same string count in all seven languages. So an index names the same text in each. `CommonMsg` 0 is the price format `%dz`. A `weapon13MsgData` without the language suffix is a different 4-string table.

Quest names are string 0 of `loc/arc/quest/*.arc` `<lang>\quest\questData\questData_<id 7 digits>_<lang>`. Logical GUI atlas coordinates need not equal physical HD pixels. Preserve texture descriptors, format, dimensions, mip/swizzle/platform requirements and alpha. DDS/PNG export alone does not prove a valid reinjected TEX.

Compare unchanged roundtrip and then verify the edited in-game consumer.

## Models, gameplay tables, and audio

Revil `mod_to_gltf` converts a copied MOD for inspection; a smoke test produced GLB imported by Blender as 18 meshes. Blender GLTF/GLB import provides no general MHGU MOD exporter. Wiki MaxScripts require compatible licensed 3ds Max. No verified GLTF-to-MHGU exporter is available. Do not promise a roundtrip from a successful preview.

Titanbreak targets known monster HP/rage/loot/stagger/resident data; MHGUQuestEditor targets supported quest data. The wiki lists monster size, AI, new-monster and speed questions with incomplete knowledge. A tool name or visible field does not prove support for every version/resource.

IFRIT wrappers handle Opus/DSP/Capcom ADPCM encoding. Match channel count, sample rate, format, and loop metadata:

```sh
./scripts/tool.sh ffmpeg -i work/my-mod/music.wav -ar 48000 -ac 2 -f s16le work/my-mod/music.raw
./scripts/tool.sh nxaenc -r 48000 -c 2 -i work/my-mod/music.raw -o work/my-mod/music.opus
./scripts/tool.sh adpcm work/my-mod/effect.wav work/my-mod/effect.adpcm
./scripts/tool.sh stqr
```

An encoded tone/header check establishes encoding, not music-loop/STQR correctness. The Windows batch hub is not the Linux entrypoint. Existing wrappers use private Wine paths and explicit path translation.

## Tool limits and evidence

`START_TOOLS.sh` and `scripts/tool.sh` own launcher commands. Pax browses ARC/textures, ImHex edits bytes, Revil converts supported formats, GIMP edits imagery, Blender inspects models, and Audacity edits audio. 010Editor `.bt` files are format references for ImHex, not executable ImHex templates.

Private runtimes avoid changing host packages: Kuriimu2's matching .NET 3.1.32 starts its GUI, while a .NET 9 substitution crashed it; ImHex requires its private 0700 runtime path; Pax uses private LLVM 19 libraries. In another environment re-establish prerequisites rather than copying absolute paths.

## Adding bones with MT Framework Tools

Checked with version 1.4.28 in Blender 3.0.1 and 4.5.14, on one third-party helm of 56 bones. Both wrote the same positions, weights and poses once 4.5.14 was given the missing setting below. The add-on's labels are Chinese only.

- Add bones to `MT_Armature` in Edit Mode, each with a parent. Then press 登记自定义物理骨 ("register custom physics bones"). It is the only way the add-on takes new bones.
- Registering renames the new bones to `b_57`, `b_58` and so on. Weights already painted on them stay.
- The button 导出模型 ("export model") writes a `.arc` directly when 导入模型 ("import model") opened one and the file name ends in `.arc`. On that helm the vertex positions stayed within one step of the file's rounding. The old bones, UVs and hair strands were equal but for rounding. Bytes.
- It also warned that the model sits too low. The positions were unchanged, so the warning was wrong there. Bytes.
- Blender 4.1 and later lose the model's normals on import: the add-on sets `use_auto_smooth` first, which Blender dropped. Blender 3.0.1 keeps them, and is the only version the add-on's author tested.
- Some models, that helm among them, share no vertex between triangles. "Select Linked" then picks one triangle. Selecting by area in the UV editor works, as each material has its own place in the texture.
- Every registered bone becomes a strand in the CTC. A bone alone in its chain also gets a tip bone, so it costs two places.
- The new joints keep the old ones' numbers and order, and are added after them. They have no rest rotation.
- Each armor part's model holds 255 bones at most, so the limit is per part, not per skin.
- Many third-party skins carry one skeleton of 254 bones in every part. Of the 21 installed helms at 254, 18 need 243 or fewer: joints 0 to 19, weighted bones, the bones above those, and strand tips. The rest can go.
- To remove bones, delete them in Edit Mode, export, then import the new file before adding any. On three helms of 254 bones this left 29, 55 and 77. Positions, weights and the remaining strands stayed equal but for rounding, and five face bones then fit. Bytes.
- Do not delete and add bones in one session. Registering still counts the deleted ones. After 重建物理模板 ("rebuild physics template") it registers, but the export writes old bone places and refuses with 骨骼索引 越界 ("bone index out of range").
- 超限对半融并 ("merge when over the limit") joins strands to make room; untested here.
- The export puts every bone numbered 20 and up in a strand. It rebuilds the CTC when one is missing, even with the skin's original `.arc` chosen as the container. So the add-on can't make a joint without a strand.
- A face made of five added bones worked on that helm: one per eye, the mouth and the brows. Squashing an eye bone's height to 0.12 shuts the eye. Emulated in the game's own update, and run on MHGU Recomp.
- Third-party skins have no joints made for a face. In the installed non-Atelier skins that could be read, every weighted joint below the head is in a strand.
- Blender 3.0's glTF exporter writes the pose showing at export as the nodes' resting place. An action pushed down to the NLA stays active, so one with only its posed key gives a file posed at rest. A resting key on frame 1 and the pose on frame 10 give the right file. Unnamed NLA tracks take their action's name.

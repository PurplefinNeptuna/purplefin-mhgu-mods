# Hunter weapons: files, loading and attaching

What the game does to put a weapon model on a hunter. Offsets are main-relative, 1.4.0. "Bytes" was read from the executable or real files, "inference" is unchecked.

## Weapon archives

- One archive per weapon model: `nativeNX/arc/weapon/wTT/NNN.arc`. There are 14 types, `w00` to `w14` without `w05`, and 1,558 numbered archives. Each type folder also holds `gNN.arc` motion groups (114 in all) and `snd/`; `weapon/bug/` holds the kinsects. Bytes, the 1.4.0 RomFS.
- Entry names: `weapon\wTT\DIRNNN\FILE`. A model's FILE is a piece prefix and the number (`swo175\ken175`); a texture's is anything else (`swo175_BM`, `_BM+A`). Shared textures are `weapon\common\env_wNNN_BM`. Bytes, every numbered archive.
- The numbered archives hold only MOD (`0x58a15856`), MRL (`0x2749c8a8`) and TEX (`0x241f5deb`): no CTC, CCL or motion list. Bytes.
- Some archives borrow another weapon's texture: `w00/058` holds `two054_BM+A`, `w07/012` holds `swo011_BM`, and one `w04` archive holds `weapon\w01\one190\one190_BM`. Bytes.
- Types and model prefixes, piece 0 first. The prefixes are bytes; the weapon names are inference from them.

  | Type | Weapon | Piece 0 | Piece 1 |
  | --- | --- | --- | --- |
  | 0 | Great Sword | `two` | |
  | 1 | Sword & Shield | `one` | `sld` |
  | 2 | Hammer | `ham` | |
  | 3 | Lance | `lan` | `sld` |
  | 4 | Heavy Bowgun | `hbg` | |
  | 6 | Light Bowgun | `lbg` | |
  | 7 | Long Sword | `ken` | `saya` (83 of 123 archives) |
  | 8 | Switch Axe | `axe` | |
  | 9 | Gunlance | `gun` | `sld` |
  | 10 | Bow | `bow` | `ya` |
  | 11 | Dual Blades | `sou_l` | `sou_r` |
  | 12 | Hunting Horn | `hue` | |
  | 13 | Insect Glaive | `rod` | |
  | 14 | Charge Blade | `blade` | `sld` |

- Piece order follows the file IDs in the table at `0x15a0ce0`: `one001` is 0x5087 and `sld001` 0x514f, `ken002` 0x59e8 and `saya002` 0x5ab0. Bytes.

## How a weapon is requested

- `0x2875c0(hunter, part, model)` part 7 requests slot 23 as `0x27b34c(hunter, 23, 34, type, model)`. The type is byte `+0x4d4` of `*(hunter + 0x13c4)`. Bytes.
- It then requests slots 25 and 26 with kind 35, `weapon\wTT\gNN`. Slot 25 is always `g00`; slot 26's group is `0x13f554(table, type, model)`, which returns 0 for a model past the table. Bytes.
- Part 8 requests slot 24 with kind 34 and the same model, so both pieces come from one archive. The Insect Glaive (type 13) asks kind 36 there, the kinsect. Bytes.
- `0x27b34c(hunter, slot, kind, type, model)` reads the model from `[sp, #0x20]` after `push {r4-r8, lr}; sub sp, sp, #8`, so it is the fifth argument. It releases the slot's old archive at `hunter + 0x2644 + slot * 4`, calls `0x1529a8` and stores the new one there. Bytes.
- 55 branches reach `0x27b34c`, none its second to fourth word. Only `0x2876c0` (slot 23) and `0x28780c` (slot 24) pass kind 34. Bytes.
- The path builder `0x15339c` formats kind 34 as `weapon\w%02d\%03d` (string `0x1557044`) with r6 the type and r8 the model. Kinds 27, 34 and 35 then reach `0x154310`: `add r0, sp, #12; mov r2, r6; mov r3, r8; b 0x1543c8`, with `bl sprintf` at `0x1543c8`. Bytes.
- Eight branches and the fall-through from `0x15430c` reach `0x154310`; none reaches `0x154314` to `0x15431c`. Each sets r1 to its format PC-relative just before. Bytes.
- `0x2899fc(hunter, slot, model)` handles slots 7 and 8 like armor. Slot 8 exists only for types whose bit `type - 1` is set in `0x3745`: types 1, 3, 7, 9, 10, 11, 13 and 14. For other types it returns 1 and does nothing. Bytes.

## The kinsect

Bytes throughout; no run has checked them.

- **Files.** `weapon/bug/NNN.arc` holds one model, its material and its textures, named `weapon\bug\bugNNN\...`. There are 31: 001 to 032 without 023.
- **Request.** `0x28780c` is the only kind 36 request: slot 24, the kinsect's model as the type, and -1 as the model. The path is `weapon\bug\%03d` (`0x1557069`, case `0x153adc`).
- **Model.** `0x288d10` slot 8 gets file ID 0x63aa + NNN from `0x286ac0` and stores the model at part +0x1384. It gives the kinsect no weapon motion group.
- **One unit draws it.** The install `0x307f18` sets no model on the part for part kind 20. It calls hunter vtable +0x2c8 and gives that unit the model (`0x307f60` to `0x307f98`). A quest hunter with an Insect Glaive returns `uShellPlw13_000` at +0x3338; town and preview hunters return +0x26f0.
- **Link.** The unit stores itself at part 8's +0x13bc (`0x47f448`). A part starts with its own address there.
- **Motions.** `weapon\bug\mot\bug` (file ID 0x5b8), in `arc/player/quest/w13.arc` and `arc/player/lobby/com.arc`, serves every kinsect. Its tracks move bones 0 and 1, and a few bone 2.
- **Bones.** Every stock kinsect has 0, 1 and 3. Most have 2 and 4 too, and 032 has 100 as its root.
- **What the bones carry.** Bone 0 carries the body and bone 1 a turning end piece. The wings of 001, 004, 010 and 021 are on bone 3, and 021's far model has them on bone 4. No motion track moves 3 or 4, so code must flap them (inference). The front is +z.
- **Colors.** `0x287dd8` gives the kinsect's unit colors 5 and 6 through `0x53ae0c`. It never sets color 3.
- **Per-kinsect behavior.** Part +0x1380 is the kinsect's number. Tables at `0x162b6a4` and `0x162b728` give 030 to 032 their own resting handling. That code writes to bone 1's joint without checking it exists (`0x4807a4`).

## Motion groups and weapon data

- `gNN.arc` holds `rMotionList` files (`0x76820d81`) named `weapon\wTT\mot\wgTT_NN`, the weapon's own moving parts. Bytes, `w00/g00` to `g02`.
- The weapon list is `weapon\wTT\pwl\pl_wTT` (`rPlayerWeaponList`, `0x540d49c1`) in `loc/arc/resident.arc`. On disk: an 8-byte header with the count at +4, then 16-byte rows of `mGmkMotNo` (the group), `mDispType`, `mCarryType` and 4 bytes of `mSubParam`. At runtime the rows are 20 bytes. Bytes; field names from the DTI dump.
- `0x13f554` returns a row's group, `0x13f594` its display type (row +8) and `0x13f5d4` its carry type (row +0xc). Bytes.
- Most weapons use group 0: w00 156 of 200, w01 191 of 197, w07 164 of 187, w14 80 of 111. w08, w10 and w13 mostly use group 20. Bytes.
- Armor has no motion group: for every slot but 7 and 8, `0x288d10` reaches `0x289128`, which sets all four motion lists of the part to null. Bytes.

## Attaching

- `0x288d10(hunter, slot, part)` slot 7 or 8 gets the MOD's file ID from `0x286ac0(hunter, type, slot - 7, model)`: two bases per type, filled on first use at `0x286b18`, plus the model. The lookup `0x152960` and the setter `0x3071f8` are the same code armor uses. Bytes.
- `0x288e18` calls the setter even when the lookup returned null; only the release at `0x887660` is skipped. So a weapon whose archive lacks piece 1, such as Long Sword 175, gets a null model there and shows none. Bytes.
- The CTC and CCL gates `0x287128` and `0x287148` are false for slots 7 and 8. Bytes.
- `0x2893a8` stores the group at part `+0x13a4` and attaches motion lists 0 and 1 by `0x286c2c` (groups 0 and the weapon's), and 2 and 3 by `0x286e28`, with `0x3072b8`. Bytes.
- `0x2892e8` then stores the display type at part `+0x13a8` and the carry type at `+0x13ac`, and sets one more per-type file by `0x287024(hunter, type)` and `0x3072f8`. All of these use the real model at part `+0x137c`. Bytes.
- Install (`0x289670`, at `0x289758`) hands the weapon unit the piece, group, display type, carry type, the MOD resource (`+0x1384`, which the setter `0x3071f8` stores) and the four lists (`+0x1390` to `+0x139c`). The model number stays at `+0x137c` and `+0x1380`. What display and carry type change on screen is not traced. Bytes.
- `0x27b918` is hunter `+0x13cc` bit 3 (Prowler or Palico); that path goes through `0x2837fc` and `0x28353c` instead. Bytes.

## Hiding parts

- Hunter parts 0 to 8 sit at `+0x2384 + slot * 4`. A part draws while bit 11 of its `+0xc` is set; the DTI `Draw` getter `0x8881c4` reads that bit as byte `+0xd` bit 3. Bytes.
- `0x27bdd8(hunter, apply)`: with `apply` 1 it sets each part's draw bit from the u16 at hunter `+0x2464`, one bit per part, set to hide. Its only caller is `0x27bd80` in `0x27bce0`. Bytes.
- `0x27bce0` is reached from vtable slot 10 of `uPlayerLobby` (`0x28cdcc`) and of every `uPlayerQuestNN` (`0x29c368`), and through thunks from `uPlayerPreview` and `uOtomoLobby`. In `0x29c368` the call sits behind byte `+0x3274`.
- Two MHGU Recomp runs: a hook on `0x27bdd8` hid this player's sheathed weapon, but not another player's after an area change; and writing the draw bit after the game's update did not hide this player's weapon. So for this player's hunter the mask reaches the parts inside each update, before drawing (inference from those runs). Another player's hunter was missed because its drawn bit read 1 (below). Bytes, DTI vtables, the runs.
- In `0x27bce0`, vtable slot 147 returning 0 sets bits 7 and 8 (the weapon pieces). Slot 147 is `0x27c348`, byte `+0x146f`, for lobby and quest hunters. `uPlayerPreview` overrides it with `0x298ec4`, which also needs byte `+0x2739`, set by the cutscene actor's `ActorWeaponVisibleFlag` (`0x279f14`). Bytes.
- `+0x2464` is cleared at `0x27a49c` and `0x27ba48`; `0x28867c(hunter, slot)` sets one bit. Bytes.
- The weapon is drawn while hunter `+0x2749` bit 0 is set (getter `0x2a2444`). Bytes. Another player's town hunter (`uPlayerLobby`) can read 1 there while its weapon is on its back. A MHGU Recomp run, logged per member.
- `+0x2749` bit 0 is the low bit of a 24-bit flag word (`+0x2749`..`+0x274b`) that the weapon action code reads as one value. Bytes.
- Each part is a `uModel`: parent model `mpParent` at `+0x30`, parent joint `mParentNo` at `+0x34` (DTI). Ghidra's imported `uModel` puts `mParentNo` at `0x150`; the DTI offsets are the ones the game uses. Bytes, DTI.
- `0x307a5c` picks each weapon piece's joint and stores it at piece `+0x13cc`. It then calls the piece's vtable slot 18 (`0x45884` for `uPlWeapon`) with the hunter and that joint, 255 becoming -1. Slot 18 writes both fields with `strd r2, r3, [r0, #48]`. Bytes.
- The joint comes from `0x3084c4(piece, hunter, part type)`, or `0x31769c` for a Prowler (`0x27b918`). It switches on the piece's hold state at `+0x13d4`. Bytes.

  | State | Joint |
  | --- | --- |
  | 0, 6, 8, 10, 19 | 12 |
  | 1, 3, 5, 7, 9, 11, 14 | 8 |
  | 4 | 11 |
  | 20 | 2 |
  | 2, with `+0x13f8` set | that per-type record's `+0x20`: 1 or 2 |
  | any other | rest: 1 for part types 1, 11, 16, 17, 21, 22 (mask `0x00630802` at `0x3085f4`); 0 for type 15; else 2 |

- The per-type records are 48 bytes in tables at `0x1887cf0` to `0x1888800`, filled by `0x3094d4`. Run under Unicorn, every record's joint is 1 or 2. So joints 8 and 12 come only from the held states, for every weapon type. Bytes and that run.
- The Prowler function gives joint 9 for state 0 and 1 for every other state. Bytes.
- The [MHGU Armor Viewer](https://github.com/ArmoredRaven17/mhgu-armor-viewer) (`docs/mount-rom.js`) names joint 8 the left hand, 12 the right, 11 the forearm, 1 the waist, 0 the pelvis and 2 the chest. It ties state 4 to the shield types. Its addresses sit about `0x8f0` below 1.4.0's. Inference from that source; the names are not in our files.
- MHGU Recomp runs: an Insect Glaive and a Long Sword sheathe on joint 2 and draw to 8. A second hunter's two-piece weapon rests both pieces on joint 1 and draws to 8 and 12.
- Drawing sets the drawn bit before the weapon leaves joint 2. Sheathing clears it while the weapon stays on joint 8, then 12, for about 0.5 to 1 s. An attack from a run set the bit 33 ms before the weapon reached joint 8. The r151 run.
- A moveset mod's attack swung an Insect Glaive with the drawn bit clear throughout (a video). Its joint was not logged.

## Weapon color

- Weapon BaseData has `mColorIndex` (Great Sword: byte 18 of a 33-byte file row, runtime `+0x16`). It indexes `table\equipBaseColorData` (`rEquipBaseColorData`, file ID `0xdde3`, in `loc/arc/resident.arc`): 125 rows of three bytes, R, G, B. Row 0 is white. Bytes, the 1.4.0 RomFS.
- Few weapons use it. 3 of 137 Great Sword rows do: Yukumo Edge 101 and Yukumo Pure Edge 102, which share model 163, and Vulcanis 109 (255, 55, 35). Their archives hold one material and one texture set. Bytes.
- The resident data manager loads the table into `+0x180` (`0x13caac`). `0x13f670(out, manager, index)` writes a row as RGBA, alpha from a default. Bytes.
- `0x1270e0(out, data)` calls the data's slot `0x44`, `getColorIndex` (`0xf6d38` for Great Swords), then `0x13f670`. It sits at slot `0x58` of the weapon data vtables (`0x1737974` for Great Swords). Bytes.
- `0xdb3e0(out, item, alpha)` is an equipment item's color, by its kind (`[item+4] & 31`); a weapon's comes from `0x1270e0`. Bytes.
- `0x28799c(hunter, slot)` sets a part's colors; `0x288af8` calls it after install, and `0x289b0c` to `0x289c70` call it for every slot. For slots 7 and 8 (`0x287a0c`) it gets the carried weapon item with `0xdf814(equipment + 4, 0)`, its color with `0xdb3e0`, and stores it with `0x53ae0c(part, &rgba, 3)` as the part's color 3. Bytes.
- Color 3 tints a weapon drawn with unlit materials (`nDraw::MaterialConstant`); with the stock lit materials it shows no tint. Run: a skin on Vulcanis turned red only in Unlit.

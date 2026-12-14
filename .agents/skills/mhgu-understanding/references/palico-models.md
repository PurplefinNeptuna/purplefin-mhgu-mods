# Palico and Prowler gear: files, units and loading

How the game puts gear on a Palico or a Prowler. Offsets are main-relative, 1.4.0. "Bytes" was read from the executable or real files, "inference" is unchecked. The shared machinery is in [Hunter armor](armor-models.md).

## Archives

- Gear is `nativeNX/arc/otomo/mod/NNN/{b,h,w}.arc`: 189 bodies, 187 heads and 175 weapons. Number 000 is the bare body and head, with no weapon. Bytes.
- Looks are `otomo/mod/skin` (7 files, the fur texture), `ear` (5), `eye` (6) and `tail` (5). Bytes.
- Entries are `otomo\mod\otNNN\o_bodyNNN`, `o_helmNNN` and `o_weNNN`: model and material share the name. Shared textures sit in `otomo\mod\common\`. Types match hunter armor. Bytes.
- Body and head both carry an `rPlayerPartsDisp` file (`0x66c89ed2`). On hunters only the helm does. Bytes.
- There is one set of files for all Palicoes, with no gender. Bytes.
- Each of the 551 gear archives holds exactly one model. Bytes.

## Paths

`0x15339c` kind 47 picks a format by its part argument (r6, table at `0x153bb4`). r8 is the number. Bytes.

| Part | Path | Part | Path |
| --- | --- | --- | --- |
| 3 | `otomo\vo\%02d` | 8 | `otomo\mod\eye\%03d` |
| 4 | `otomo\mod\skin\%03d` | 9 | `otomo\mod\tail\%03d` |
| 5 | `otomo\mod\%03d\w` | 10 | `otomo\mod\ear\%03d` |
| 6 | `otomo\wp_se\%03d` | 11 | `otomo\mod\%03d\h` |
| 7 | `otomo\mod\%03d\b` | | |

- Parts 3 to 11 share the two words at `0x1543d8` (`add r0, sp, #12; mov r2, r8`) with about 15 other kinds. Nothing branches to `0x1543dc`. Bytes.

## Part slots

- A Palico unit has the hunter's part array (`+0x2384`), archive array (`+0x2644`, gear slot + 16) and state machine (`0x288954`). Bytes.
- Slots: 0 body, 1 eyes, 2 tail, 3 ears, 4 head, 7 weapon. Bytes.
- `0x2899fc` changes a part. For a Palico or Prowler it calls `0x2837fc(unit, slot, number)` in place of `0x2875c0`. That requests kind 47 with part slot + 7, or part 5 for the weapon. Bytes.
- `0x28a30c` also calls `0x2837fc` for the head, to match a full-body suit. Bytes.
- Attach `0x288d10` is shared. File IDs come from `0x283388` (model), `0x2833b4` (strands) and `0x283480` (display). The weapon's model ID is `0x71c1` + number. Bytes.
- Only slots 0, 2 and 4 take strands (`0x283570`), and no slot takes a collision file (`0x283588`). Bytes.
- The head's display file goes to unit `+0x23a8` and the body's to `+0x23ac`. `0x283590` reads both to show or hide the eyes, tail and ears. Bytes.

## Skeleton

- Every body model has joints 0 to 13 (189 of 189). 41 also carry some of 14 to 17. Bytes.
- Joint parents: 1, 2, 10 and 12 hang on 0. Joints 3, 4 and 7 hang on 1. The chains are 4-5-6, 7-8-9, 10-11 and 12-13. Bytes.
- Joint 3 is the head, at the base of the head. There is no neck joint. Joint 4 is the top of an arm, where a hunter's joint 4 is the head. 186 of 187 head models carry joints 1 and 3. Bytes.
- Joints 4 to 6 are the arm on +x, 7 to 9 the arm on -x, 10 and 11 the leg on +x, 12 and 13 the leg on -x, from their rest positions. Joint 2 is behind and below the hip: inference, the tail's root.
- The head joint rests 19.0 to 31.8 above the hip joint, depending on the armor. Its rest rotation is the model's own in 188 of 189 bodies, so its z row faces forward. Body 204's tilts 27 degrees down. Bytes.
- The unit is its own body part, as a hunter is. `0x288b08` and `0x2885a4` link joints 0 to 14 of the other parts to it (0 to 19 on a hunter). Bytes.
- `uOtomo` derives from `uPlayerQuest` and `uOtomoLobby` from `uPlayerLobby`, so `uModel`'s joint fields sit at the same offsets. DTI.

## Which unit is which

- Byte `+0x13cc` bit 3 marks both Palicoes and Prowlers (`0x27b918`). Bit 1 comes with it on a Palico, bit 2 on a Prowler. Bytes: `0x259af8` (`orr #10`) and `0x275be0` (`orr #12`).
- The Palico creator is `0x259894(sOtomo, member, data, type)`. Type 0 makes the quest class and type 1 the village one. Both get the bits. Bytes.
- The player creator `0x275a68` sets them when the weapon type `+0x4d4` is 15, for quest, village and preview units alike. Bytes.
- `sOtomo` is at `*(main+0x1885468)`, with four unit pointers from `+0x1c`. Bytes.
- Both creators set the flags, the member byte and the data pointer before they load gear. The player creator does it at `0x275be0` to `0x275c50`, ahead of `0x288248` at `0x275d84`. Bytes.
- The unit's data is `*(unit + 0x13c4)`. Its word `+0x300` has bit 0 for the first Palico and bit 1 for the second (`0x26fe44`). Bytes.
- Offline, the first Palico is unit 0 and the second unit 1, and `+0x1051` holds that index. Online (byte `+0x63e` of `*(main+0x18843f0)`) the index is the member, and only first Palicoes are created. Bytes.

## Color

- `0x283bb8(unit, slot)` colors materials by their kind (bits 22 to 29 of material `+0x18`) through `0x53ae0c`. The colors are at data `+0x4e0` to `+0x4f4`. Bytes.
- In the file the kind is bits 21 to 28 of the material row's `+0x18`. The loader shifts it up by one (`0xb45f74`). Bytes.
- Kind 1 is the eyes, 2 the fur color and 3 the pigment. Kind 0 is never colored. Bytes.
- `0x283b74` puts the fur texture (`+0x23e8`) on the first material of kind 2 in slots 0, 2, 3 and 4. Bytes.

## Armor names and numbers

- `table/otArmorData.oar` is 8 bytes of header (row count at `+4`), then 527 rows of 33 bytes. Bytes.
- Row byte `+6` is the model number. Row *i* is text `4i` (head) and `4i + 1` (body) in `otArmorData_eng.gmd`. Checked on the three rows below.
- 001 is F Acorn, 002 F Mafumofu and 003 F Marauder. Their S and X versions use the same number. Bytes.
- The 526 real rows use 192 numbers. 163 of them belong to one armor name, apart from rank suffixes. Bytes.
- Numbers 48, 103, 167 and 215 have rows but no folder. Bytes.

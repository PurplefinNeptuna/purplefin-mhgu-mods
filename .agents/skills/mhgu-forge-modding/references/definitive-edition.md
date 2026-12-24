# MHGU Definitive Edition

Current release: **6.0.1** (tag `v6.0.1`, commit `f7ba60e`, source in `references/MHGU-Definitive-Edition/`). Pre-releases 6.1.0-pre.1 and 6.1.0-pre.2 follow it (section below). The installed files in `/mnt/storage2/Programs/MHGU-DE/mod/` are 6.1.0-pre.2. Each load folder's `mhgu-de-install.json` names its release. Other versions write other words, so never carry a site or count across versions.

## What it patches

An IPS32 file for main (`FB08F1D20FD1204FE7070672777F869B.ips`, file offset - 0x100 = main offset) plus its own `subsdk1`, loaded at main+`0x2715000`. 3.0.0's IPS has 286 four-byte records and 3.1.0's has 321. Most records are `add pc, pc, #imm` jumps onto a `b` veneer in subsdk1. 3.1.0's subsdk1 is larger, so many jump immediates differ by one step at the same site. Words below are read from both IPS files, and handler offsets from both subsdk1 files.

| Site | Word (3.0.0 / 3.1.0) | What it does | Effect on our mods |
| --- | --- | --- | --- |
| `0x3b7de8` quest list job loop | `e28ff790` both | Renames its placeholder quest-group entries | Village Quests in Hub accepts it |
| `0x3b2194` in quest script query `0x3b2174` | `e28ff790` both | Returns 1 when handled. Reads star board access for installed quests and allows present tours. Writes the answer through regs[R1] | Village Quests in Hub accepts it |
| `0x3bb318` star board fill (`board_put`) | `e28ff790` both | `tour_board` puts its Harvest Tours and ported quests first and returns 0; the fill's own code follows | Village Quests in Hub r7 accepts it and flips around the fill's three callers; r6 refuses it |
| `0xb80fd0` atlas lookup | `e28ff771` both | To +0xabfd8; stub +0x3614 / +0x3a64, handler +0xd47c / +0xdbbc, the same code; claims only ids with top 24 bits `0x4d4800` | WishFinder accepts it and still gets the game's record for ids 9 and 21 |
| `0x19443c` item obtained bit | `e28ff798` / `e28ff799` | To +0x7f444 / +0xbf444; stub +0x4344 / +0x47dc, handler +0x8ad0 / +0x9148, the same code; replaces the function | WishFinder r147 accepts both |
| `0x6fcebc` smithy picker | `e3005bf5` both | Raises the last item id from 2989 to 3061 (4.0.0: `e3005c1b`, 3099) | WishFinder calls the picker and does not check this word |
| `0x3a3874` capture and break record | `e28ff790` both | 3.0.0 handler +0x9458 serves its monsters from `mhgu_de/*.bin` | Read by WishFinder's table builders |
| `0x152960` file lookup by ID | `e28ff79a` both | 3.0.0 handler +0x71d8 through the stub at +0x148; returns 0 below ID `0x10700` and serves only its packages' `FILE` chunks | |
| `0xac0ec` dropped-material carve pick | `e28ff79c` both | | |
| `0x15339c` resource path formatter | `e28ff799` / `e28ff79a` | First word replaced, so that entry cannot take a Forge hook | Skin Loader hooks the `sprintf` site `0x153b60` instead |
| `0x12e7e0` | none / `e28ff79a` | `gear_rapidshot` (`module/gear_hooks.txt`) | |

It leaves the start code `0x3ad988`, the pop file choice `0x31a404` and `0x3a8ccc` alone.

3.1.1's IPS has 324 records.
It writes the same words as 3.1.0 at every site in the table above.
Its battle theme hooks moved off the selector `0x4e60d4` to the selector's four calls: `0x4de1bc`, `0x4e4524`, `0x4e567c` and `0x4e5b00` (`module/bgm.c`).
The FFXIVGenU plugin checks the selector's bytes.
Its other changes are new jump immediates at sites it already patched.
No 3.1.1 record falls inside a signature window of any of our mods (every mod's `signatures.rs` windows checked against the IPS diff).
It keeps `allocations.toml` and its 51 quest files; eight quests changed their files but not their maps or boss records (WishFinder's stand-in rule still applies, read with its `generate_quests.py`).
A new hook site, or a code word a mod reads, needs this check: parse the IPS and look for a record there.

4.0.0 (tag `v4.0.0`, commit `e987c26`) has 461 IPS records.
Its only record inside a window offset named in our mods' sources is the smithy picker word above.
That scan matched `0x00`-prefixed offsets in each mod's `src` and `scripts/verify.py`, so it covers each mod's `signatures.rs`.
Its `allocations.toml` adds the Apex variants (`variant_alias`), guest intruders (`guest_add`, `upgrade_in`) and per-quest maps (`quest_maps`).
Its 31 packages give 28 `port_monsters` entries of 208 bytes (3.1.1: 14 of 200 bytes), 4 maps, 35 tours and 2 quest maps.
The compiler folds its three upgrades into code, so no array in `subsdk1` holds them.
Each upgrade is an Apex, and `frenzy.c`'s `s_quests` rows name every Apex spawn, so those rows give the upgrades.
The rows are 8 bytes {u32 quest, u16 ID, u8 state, u8 slot}, 113 of them, ended by a zero quest; 3.1.1 has none.
`s_guest_adds` (3 records of 36 bytes, {u16 quest, u16 ID, u8 slot, u8 weight, ..}) adds guests the quest files leave out.
The crystal groups sit at the end of `frenzy_species` (41 records of 160 bytes) and `frenzy_apex` (8 of 70).
Each is three ranks of five {u8 chance, u8 count, u16 item} entries, closed by chance 255.
These counts and sizes are from the 4.0.0 `subsdk1`, checked against its source by WishFinder's `tests/de_scan.py`.
WishFinder reads the table from the loaded `subsdk1` without a version ([its tables](../../../../mods/wishfinder/docs/worked/wishfinder-tables.md)).

5.0.0 (tag `v5.0.0`, commit `5c5f062`) has 1037 IPS records; 4.1.1 has 1001 (both read from the installed IPS files).
It writes `e28ff791` at `0x3ba900`, the second word of the category rebuild `0x3ba8fc` (`apex_free_pass`, `module/build.py`).
That word is in Village Quests in Hub r8's hook site, so r8 refuses to start; r9 hooks the rebuild's board pass `0x3babf4` and a tap after its loop at `0x3babd8`.
It replaces `0x142a38` and `0x142938` (sEquipBox empty-entry scans) and `0x199048` (item box total) with versions that read the size once (`module/equipbox.c`, `itembox.c`).
WishFinder only calls those three, so its start-up check is unaffected.
Its frenzy rows, guest adds and upgrades equal 4.0.2's; WishFinder's `tests/de_scan.py` passes on the installed 5.0.0 against `v5.0.0`.

5.0.0 adds the Apex Deviants package (`shared/apex_deviants`, `notes/apex-deviants.md`): GU's 18 Deviants in the frenzy engine's Apex state.
Its 54 quests are 2040112 to 2041816, each 2,000,000 plus the Special Permit quest it comes from; their files are `loc/arc/quest/q20NNNNN.arc`.
An Apex quest opens once its permit quest is cleared, through the mod's `0x3b2174` answer, and drops no frenzy crystal (`frenzy.c`).
In module/quest.c check package presence before reading the source clear bit. A missing save leaves the handled result false.
For both 6.0.0 and 6.1.0-pre.2 the IPS redirects 0x388d40 but leaves calls 0x388da4 and 0x388dbc untouched.
Compare 0x3ae75c and 0x3ae768 separately. Both retain their original entry words.
At the Hub counter, `module/apex_tab.c` adds a rank row before Special Permit when GU's builder has a Special Permit slot.
It keeps its own row-to-slot table and raises the category cursor's row count (cursor `+0xe`, counter `+0x135a`) to one past GU's.
GU's five slot arrays at `+0x11a8` and `+0x11ad` stay as GU built them. A reader that maps the rows to those slots in order is one row off from the new row down.
Apex mode points the selector's Special Permit lists `+0x1b4` at the mod's own table from that row's confirm until the category menu's next draw `0x616164`.

6.0.0 (tag `v6.0.0`, commit `ff4f99f`) has 1178 IPS records: 150 new sites, 9 dropped and 546 with another word, mostly jumps that moved with the larger subsdk1.
No record touches the 8 bytes of a hook site in any of our mods, read from each mod's source and from its built NRO.
The last smithy item is 3222 (`e3005c96` at `0x6fcebc`). The quest, star board and Equipment Box limits keep 5.0.0's words.
Map, monster and shared packages moved one folder down, to `maps/4u/`, `monsters/4u/` and `shared/4u/`.
WishFinder's `tests/de_scan.py` passes on the installed 6.0.0 against `v6.0.0`: 159 quests, 4 guest adds, 3 upgrades and 145 frenzy rows.
New code that runs beside ours:

- The result screen and the network manager get a copied vtable (`module/resultskip.c`, `module/itembox.c`), so a check against `0x175332c` or `0x1745274` fails. None of our mods compares either.
- `0x27c354`, the hunter's update, is hooked at its entry. Skin Loader's face tap at `0x27c394` and its window from `0x27c374` are untouched.
- A lobby member's changed gear is swapped in place or the hunter is rebuilt with `0x27697c`, only while `sVillage+0x3d1` is set. Multiplayer Roaming reads the unit slot afresh each update, so it keeps no stale pointer (inference, not run).

6.0.1 (tag `v6.0.1`) has 1176 IPS records, read from its update zip.
It adds `0xe25538` (`em032_01_parts`) and drops `0x24588c`, `0x247b2c` and `0x554da4` (Hunter's Notes talk loops and unlock check).
Its other changes are new jump immediates at sites it already patched. The smithy word stays `e3005c96`.
WishFinder's `tests/de_scan.py` passes on the installed 6.0.1 against `v6.0.1`: 159 quests, 4 guest adds, 3 upgrades and 145 frenzy rows.

### 6.1.0 pre-releases

6.1.0-pre.1 (tag `v6.1.0-pre.1`) has 6.0.1's 1176 sites; only 16 data words moved.
6.1.0-pre.2 (tag `v6.1.0-pre.2`) has 1337 records: 161 new sites and 190 changed words, none dropped.
Both IPS files and `subsdk1` were read from the release's update zips; pre.2's equal the installed files.
No new or changed record falls in a 32-byte window or hook site named in our mods' sources.
Changes that reach our mods:

- **Quest table layout.** `port_monster` loses `quest_slots[12]` (`module/port.h`), so each entry is 48 bytes shorter and every field after `quests` moves. WishFinder r163's `de_scan` finds no table on either pre-release and falls back to 3.1.1's 51 quests. r164 picks the offsets from the entry size.
- **Quest list.** Every ported quest is appended to `quest_group` from index 1509; no GU DUMMY entry is renamed any more. `port_boards` holds up to 511 rows, up from 255.
- **Dropped quests (pre.2).** 69 of `port_tours`' 276 records name a quest marked `dropped` (`shared/4u/quests/package.toml`): it keeps its list place but ships no file. A scan that needs a file for every tour record stops at the first one.
- **WishFinder check.** `tests/de_scan.py` on the installed pre.2 against `v6.1.0-pre.2`: 232 quests, 4 guest adds, 13 upgrades and 175 frenzy rows.
- **200 My Sets (pre.2).** Everything in `sEquipBox` from the Palico sets (+0x3f58c) up moves by 0x5654 (`MYSET_SHIFT`, `module/build.py`). The boot size at `0x3d9270` becomes 0x78e7c (`e3080e7c`). WishFinder r164 accepts both sizes. WishFinder r163 and the WishFinder MWT bridge accept only 0x73828 there, so they read 2000 records, not 4000. A hook at `0x714c3c` gives the set list 200 sets, or 40 where the save pair is blocked.
- **HUD vtable copy (pre.2).** `0x6656d4`, uUIHud's vptr store, gives the HUD a copied vtable (`module/melody_hud.c`). The horn melody list takes HUD slot 0x15, and `0x6667dc` hides it at quest end. None of our mods compares that vtable or uses that slot.
- **HD arcs (pre.2).** `0x152a7c`, in GU's arc request `0x1529a8`, loads `<path>_hd` while an HD texture mod is installed (`module/hd.c`). Skin Loader's preloads call `sResource` create themselves, so they never take that path.
- **Item Box Palico Board (pre.2).** `0x28dc90` (the village interact dispatcher) and `0x73723c` (`uUILobbyHud_vt9`) add a prompt row.

Since 4.0.0 a record sits on `0x287fec` (`wyb_slot`, `module/build.py`). Modern Weapon Controls r15 compares 64 bytes there at start, so it stays off beside 4.0.0 and later. r16 compares only its hook sites and the build ID, and runs beside 6.0.0 (MHGURecomp).

3.1.0 raises GU's quest limits with plain immediates (`module/build.py`, `QUEST_LIMIT_SITES`):

| Limit | Sites | GU | 3.1.0 |
| --- | --- | --- | --- |
| Loaded quests (array size, loader cap, release loops) | `0x3b7d58`, `0x3b7d64`, `0x3b7e70`, `0x3b7f84`, `0x3b6300`, `0x3b65f0`, `0x3b659c` | 864 | 1024 |
| Quests per star board (block size, getter stride, `board_put` strides and caps) | `0x3ba988`, `0x3ba994`, `0x3bc9c8`, `0x3bb3cc`..`0x3bb860` | 99 | 255 |

For 6.0.0 and 6.1.0-pre.2 the loaded quest limit is 1,280. The star board still holds 255.
See [the capacity checks](input-and-session-recipes.md#scope-the-area-override-to-native-calls) before appending a quest.

A plugin that sizes a quest list or a board reads the immediate at its site, as Village Quests in Hub's `list_capacity` and WishFinder's `board_capacity` do. None of these sites lies in a window of ours. Its `build.py` also keeps `PLUGIN_CHECKED`, the windows of Key Quest Markers r18 and Damage Numbers r36, and refuses a hook or patched byte of its own inside them.
That is Definitive Edition's rule for itself. Damage Numbers compares only 8 bytes per hook site, so these windows are wider than it needs ([Hooking beside Damage Numbers](hooks-and-lifetimes.md#hooking-beside-damage-numbers)).

## What it adds

- 51 quests in 3.1.0 (48 for its 14 monsters, 3 Harvest Tours), listed in its `allocations.toml`; 3.0.0 has 48. Its quests name a game boss that it swaps for its own monster at spawn. Examples: Kushala 0x18 for Gogmazios 0x59, Zinogre 0x39 for Stygian Zinogre 0x139, Gendrome 0xf for Dalamadur's tail. In 3.1.0's 11497 to 11499, Crimson Fatalis 0x10d becomes G-rank Crimson Fatalis 0x60d. Use the list: no rule over the quest files alone gets them all right.
- Three maps: Fortress (26) loads `m28`, Sanctuary (18) `m29`, Ruined Pinnacle (24) `m30`, whose files keep the game stage's internal names.
- rItemData grows from 2991 to 3063 records (`allocations.toml` appends). G-rank Crimson Fatalis adds no item: it uses GU's Crimson Fatalis materials.
- WishFinder's table from the loaded smithy tables held 17083 rows beside 3.0.0, against 16698 in 1.4.0 (Eden log).
- Captures and breaks are in `mhgu_de/*.bin` (`MH4P`, u32 monster at 0x1c; 3.1.0's `g_crimson_fatalis.bin` is 0x60d). It ships no `result.arc`.

Read tables from the loaded game or the layered RomFS, never from base-game counts. How WishFinder reads all this: [its tables](../../../../mods/wishfinder/docs/worked/wishfinder-tables.md), [its checked windows](../../../../mods/wishfinder/docs/worked/wishfinder-other-mods.md).

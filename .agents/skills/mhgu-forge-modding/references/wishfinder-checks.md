# WishFinder checks

Use these checks alongside [the menu recipes](menus-and-wishlist.md#wishfinder).
Paths start at `mods/wishfinder/` except in the final section. Native addresses are main-relative.

## Trace a request through the queue

Decode `core/src/store.rs::key` first. Bits 30–31 hold kind, 24–29 row level, 16–23 category and 0–15 number.
Native row levels start at zero. Check an external owner's encoding separately.
In `core/src/api.rs::to_entry`, item zero, count zero or an ID above the live maximum empties that slot.
A 48-byte name keeps up to 47 bytes before NUL, CR or LF. Byte truncation can split UTF-8.

In `src/api.rs`, add checks listed plus queued adds even for duplicates.
Target counts as fresh when its exact key is absent. At capacity it can fail before replacing a twin.
A true queue result does not establish a list change or a save. Compare the next published keys.
For smithy feedback, API values 0, 1 and 2 map to native accept, cancel and deny codes 1, 2 and 3.
Reject other values.

Read SmithyNode as 16 bytes aligned to four. State is u32, category and number are u16.
Skip two reserved bytes, read the u16 fill counter and skip four trailing bytes.
Do not infer a level from padding or treat the fill counter as elapsed updates.

## Separate guide, sound and welcome triggers

In `src/native/pickup.rs`, compare each pickup with its first pre-add baseline that update.
Check the sound request independently. Only codes 1 and 2 qualify for replacement.
For a gathering trace, correlate return address 0x19c324 with the loader's bank at +0xd0.
Five recorded pickups in the r139 trace reached request word 0x1 after two updates.
Use that to identify the path. It does not give a fixed delay for other pickups.

In `src/native/notices.rs`, sample the render counter at the first town update.
The automatic welcome tests for a changed counter, loaded settings and ready text only at update 90.
Missing prerequisites defer the check until a new stay. The pending flag is consumed before checking the preference.
A Help request instead waits for arrival, a closed window and unblocked input.
Ready messages wait while the welcome window is open.
Use `src/welcome/mod.rs` to check font selection. Glyph coverage in a game font alone cannot establish ImGui output.
Changing a cached picture without changing archive sizes can leave the old image in use.

## Insert a Notes row and verify its detail view

Follow `src/native/notes.rs::notes_fill` after the game's fill.
Require both arrays at +0xb0 and +0xc8, with counts at +0xb4 and +0xcc of at least seven.
Compare label pointers for zero-based rows 5 and 6. Equal pointers fail the fill check.
Row stride is eight bytes. Mark byte +4 of the 12-byte help entry 0xff.
That skips the native setter and can leave the previous help visible. Supply the custom line after 0x66fd7c.
Read the selected index as byte +0x109 plus byte +0x10a times u16 +0x10c.
Intercept row 6 before 0x67655c maps it back to zero.

Check `craftable_with` against the 64-bit KEY_BEFORE mask.
Sum repeated materials across the selected step and its prerequisites before comparing pouch and box totals.
The materials panel displays only the selected step. Its quantities alone cannot explain row brightness.
In `src/native/equipment.rs`, match cached town descriptions by key. The 383-byte text budget can split UTF-8.
In `src/native/notes_materials.rs`, seed an empty +0x50 with item 1 via 0x5ba1b4.
Then clear pending redraw +0x52. Otherwise the description can disappear or revert to the item.
Use sheet 1 for kinsects, icon 49 minus type or 47 for type zero. Show the insect name and stored rarity zero.

## Check competing hooks and expanded boxes

In `src/hooks.rs::prepare`, verify a nonzero word-aligned base no higher than 0xfe000000.
Compare IPS file offsets minus 0x100 with the build note and the eight bytes replaced at each site.
A change inside a called function does not itself overlap a hook.
For the smithy, 0xe51ff004 alone identifies a possible detour. It cannot tell you who installed it.
Trace `wl_smithy` in order. The plugin processes the screen, forwards through the saved branch, then updates pins, guide and menu.

In `core/src/equip_box.rs`, decode the MOVW and MOVT at 0x3d9270 and 0x3d9278.
Compare stock size 0x3fbf4 against 0x73828 and 0x78e7c before choosing the slot count.
Use 44-byte strides from +0x1c. The payload begins four bytes into each record.
Check each reader independently. A correct provider scan cannot repair a client that reads only half the box.

## Diagnose a missing quest marker

Distinguish vtable bases from slots. The ordinary counter's 0x177e2d4 +0x24 points to 0x781e34.
The arena counter's 0x177d808 is already the slot at 0x177d7e4 +0x24.
Check calls to 0x54d030 at 0x782bb0 and 0x6e3f64 respectively before attributing a draw.

In `src/native/quest_pins.rs`, skip locked and Training rows. Ordinary availability requires low byte 1.
Scan 18 permit groups with at most 16 IDs each. The urgent pool also stops at 16 and excludes cleared quests.
Later IDs in either list are ignored. For event row 15 use the event listing predicate instead of ordinary availability.
Include event generation in the cache check. A wrapping draw gap over two updates can trigger a refresh within one menu.
In `core/src/quests.rs`, two quests may contribute different source colors to the same shape in a group.

For Quest Info follow window +0x54 to the child, then +0x7c to the cursor in `src/native/quest_info.rs`.
Resize only on change because sizing resets the page. Read the page through virtual +0x24.
Draw title and body on instance 10, parts 3 and 6. Use instance 9 part 2 for the band.
Restore hidden parts on the same window when returning to native pages.

## Check smithy eligibility and upgrades

In `src/native/smithy_page.rs`, sort craftable entries without prerequisites first, preserving order in each group.
Require a game-built row and status zero. For equipment crafts, reject zero from 0x6fcabc or warning mask 0x2.
Mask 0xc also denies when +0x4c equals 1. Upgrades and decorations bypass this equipment check.
When tracing native toggles, inspect the four material pairs at row +0x14 with stride four.
A process table entry can exist even when the native toggle sees no materials.

In `src/native/smithy_upgrade.rs::at_box`, save six cursor bytes at +0x20bc.
Set both coordinates to zero, dimensions to 1×1 and page to the zero-based box index.
Run 0x70a5fc on the source before building page zero. Search only the first eight rows for target number and level.
For a kinsect replace the glaive level at +0x60 with 0xdcbbc(record) before the callback.
A failed level write can skip the callback even when at_box returns true.
Verify the cursor, mode and type afterward. Restoration is unchecked.
If saving the cursor failed but it is writable afterward, the copy back can zero all six bytes.

Check dialog order. Same number, +0x2e20 mask 0x10 and row flag bit 0 select message 185.
Otherwise use 178 for kinsects. For flags & 3 use 205 with No selected when 0x708cdc returns 1, otherwise 98.
Use 99 when neither flag applies. A full four-slot PAGE_REFUSED queue loses later refusal reports.

## Compare archived and loaded tables

Use `core/src/weapon_build.rs::FromFiles` for archive rows and `src/smithy_tables.rs` for loaded records.
The offsets and sizes below are decimal bytes. Archived items interleave IDs and counts. Loaded arrays separate them.

| Table | File size, item start, stride | Loaded size, ID start, count start |
| --- | --- | --- |
| Weapon create | 38, 6, 4 | 44, 10, 18 |
| Weapon process | 32, 4, 3 | 36, 8, 16 |
| Armor create | 42, 10, 4 | 48, 14, 22 |

Archived BaseData ends with five level and ID pairs.
Loaded 40-byte records use level and ID arrays at 28 and 33, or 26 and 31 for tables 04 and 06.
Read loaded count +0x64 and pointer +0x6c. Release the acquired resource through 0x887660.
Equal counts across reads cannot establish equal bytes. Compare the generated records.
All 47 stock loose files match the 1.4.0 archive entries. The saved WLWP v6 reference is 356,452 bytes.
Inspect bit 0x8000 in the encoded level to identify direct forge routes, including those above level one.

In `core/src/quest_build/files.rs`, mask flags with 0x1fffffff before comparing inflated size.
Reject packed or unpacked entries above 1 MiB. Distinguish a rejected entry from an inflation error.
For stock q*.arc files compare 34,111 entries in 1,854 archives with 13,045 entries of the four selected types.
In `de_scan.rs`, match installed names and IDs before accepting a record. Owner −1 identifies a monster.
Use four-byte stride multiples. For strides 156–196, owner, stage, guest and mask start at 72, 76, 104 and 152.
For strides at least 200 use 120, 124, 152 and 200. Read a mask only if the record contains it.
Resolve guests and quest-specific stand-ins before assigning sources.

## Checking a new My Weapon Tree image

Start at `mods/wishfinder-mwt-bridge/`. Run `scripts/mwt_layout.py` on the 0.50 control before scanning another image.
Require exactly one candidate for each column. These are NRO-relative offsets.

| Image | WISH | LINES | LEVELS | PIECES |
| --- | --- | --- | --- | --- |
| 0.50 | 0x409b1c | 0x417c24 | 0x50f990 | 0x523b04 |
| 0.67 | 0x5f4d30 | 0x5f3b5c | 0x5d73f0 | 0x49d3e0 |

Derive WISH from the writer's state base plus its length displacement minus 0x1c.
For 0.67 the physical state is 0x5f4d1c. The vector starts at state +0x28, pointer +0x2c and length +0x30.
The writer at 0xbccb8 and comparison with 12 at 0xbdbdc help distinguish the adjusted address from the state.
In `src/platform.rs`, a failed query, zero size or mapping end at or above 2³² ends discovery.
The search stops after 65,536 mappings even if more remain.

Compare level keys with weaponProcess rows by class, number and one-based level.
The 0.67 image matches 10,911 unique rows across 14 classes. Higher levels point back one level within the same weapon.
Regenerate the armor map by part and name using `generate_armor.py`.
Of 5,637 pieces, 5,405 match one series and 232 match two. Check empty recipes separately, including the 46 without materials.
In `core/src/lib.rs`, a failed individual lookup can yield partial or empty output.
In `src/lib.rs`, an accepted batch suppresses identical submissions. Check the recipient's published list separately.

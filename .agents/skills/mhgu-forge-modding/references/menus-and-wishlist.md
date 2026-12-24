# Native menus and wishlist recipes

Source paths start at the named mod. For each copied window, trace entry, active updates, cancel and forced close.
Recheck the client and provider together before interpreting a table.

## Purple-lib

See [registration, validation and native window checks](purple-lib-internals.md) for the full provider path.

### Receive records from client plugins

Worked example: [purple-lib-registry.md](../../../../mods/purple-lib/docs/worked/purple-lib-registry.md).

In `purple-lib/src/registry.rs`, trace call_mods through registration to freeze.
In `core/src/api.rs::read_record`, reject null, misaligned and undersized records.
The caller must still provide readable memory. Zero the local result and copy only the smaller of the declared and known sizes.
This handles an absent optional tail. It cannot validate callback lifetimes or make an incompatible layout safe.
Run options_acceptable, row_acceptable and the relevant help validator before using client data.
Resolve child pages in place_sets after registration so registration order need not match navigation order.
Keep page help attached to its owning set. A global topic and a set topic have different registration paths.

### Translate a native edit into a callback

Worked example: [purple-lib-window.md](../../../../mods/purple-lib/docs/worked/purple-lib-window.md).

In `src/window.rs`, trace v_describe, v_get and v_set through the same page and row lookup.
Distinguish the screen's row from the client's index. Ignore native writes while a picker owns the edit.
For an ordinary row check the value against its count. For a long range, translate the movement with range().step.
Cancel restores before_editing. Ignore sends nothing. A valid value calls the setter and marks the set changed.
Check v_redraw and v_frame after a change and notify_closed on exit.
An unavailable row stays in the same position. Preserve its registered shape and update the disabled flag and help.

## WishFinder

Use [WishFinder checks](wishfinder-checks.md) to trace keys, UI fields, resource formats and failure paths.

### Translate API levels once

Worked example: [wishfinder-api.md](../../../../mods/wishfinder/docs/worked/wishfinder-api.md).

`wishfinder/core/src/api.rs` defines version 8. Check the consumer's table layout before reading any slot.
In `src/api.rs::wishfinder_weapon_step`, validate writable aligned output, category, weapon number and one-based level.
Wait for the weapon table. Subtract 7 from the equipment category for the table lookup.
Pass the one-based level to the table. Subtract one for the key and native name lookup.
In `core/src/weapon_path.rs::step`, forge.or(upgrade) prefers forging when both exist, even above level one.
KatSmithy's explicit forge or upgrade choice applies to its exact node. Follow weapon_step for dependencies.
Compare both key forms with `src/native/smithy.rs::finished` before changing completion logic.

Trace the first update through `memory::code_mappings` and `core/src/nro.rs`.
Find word-aligned executable wishfinder_on_register exports and offer a static table after all plugins initialize.
Keep all 13 function slots in order after the version word. Entries are 64 bytes each.
Check the C header, Rust client and book against the provider with `core/tests/examples.rs` and `book/build.py`.
Rebuild and sync the book archive when renaming it. Keep API.md as the internal contract.

Read the smithy node before the list ownership gate. Reject closed or stale nodes after two updates without refresh.
The node reports state, type, number and fill counter. Its reserved bytes cannot identify a selected level.
Treat a weapon preview slot as transient. Only a matching armor row and window number at +0x5e yield smithy_entry.
For arbitrary armor use class 0x100 + type (1–5), table level one, craft key level zero.
Combine box ownership with the held weapon at player +0x13c4. Add one to raw weapon levels.
Public weapon_parent hides level-one derives that also have a forge route. Internal parent can still supply an upgrade source.

In `core/src/store.rs`, distinguish an add, a target and a toggle.
Add preserves a listed twin route. Explicit targets replace it and can withdraw the old chain. Native toggle has separate semantics.
Use the 64 request slots for individual changes. Check rejection before promising a whole line.
Sync uses two mailbox slots and replaces one owner's external list. All owners share 64 external entries.
Keep those separate from the 64 saved entries. External entries have tags and no native removal or finish handling.

#### Persist settings across character changes

In `src/settings/mod.rs`, hooks exchange requests and snapshots with the update callback. Keep file I/O outside native hooks.
Check the save object's vtable before reading slot +0x40 in `src/save_slot.rs`.
Default to array index zero until available. Map indices 0–2 to Hunter 1–3.
Park the old list, retain external entries and switch without writing. Save all lists together with shared settings.
In `core/src/text.rs`, unheaded legacy entries seed all three lists. An incomplete file triggers a rewrite.

Use `src/config.rs` and `src/save_lock.rs` together.
Try the validated sSavedata mutex at +0xe80 before a write. Hold it from mount through unmount.
Retry settings on the next second. Queue blocked cache writes in State::pending.
Create savedata:/WishFinder/ before writing. Check file creation even when directory creation reports an error.
Prefer its wishfinder.ini, migrate a missing one from root by copying and committing, and retain root fallback on failure.
A host can restore obsolete root files. Successful migration and subsequent saves clean up the old INI and quest cache.
Leave 1 MiB free after writing either rebuildable cache. Never rely on rename participating in the save commit.

### Button guides, arrival notices and the pickup jingle

Worked example: [wishfinder-guide.md](../../../../mods/wishfinder/docs/worked/wishfinder-guide.md).

Follow `src/native/mod.rs::guide_sync` from the active screen. Re-evaluate the guide when that screen changes mode.
`src/native/notices.rs` separates arrival arming from quest pickup notices. Repeated updates in one area are not new arrivals.
In `src/native/pickup.rs`, require the actual pouch, a positive add and an unmet need.
Snapshot ownership before the add. Compare later for the notice because a full pouch can reject it.
The sound path instead consumes WISHLISTED once and clears unused state on update.
A full stack can still trigger the rare sound. The sound is not proof of inventory gain.
PICKED and SWAPPED each hold eight records. Both callers ignore failed pushes when all slots are busy.
A notice candidate or swap log can therefore disappear. Check `core/src/mailbox.rs` before reusing this pattern.

In `src/native/mod.rs`, reuse manager object 5. Presets clear four extra pairs at +0x228.
Button slots at +0x248 hold UI instances. Supply arbitrary text through an extra pair instead.
After native updates, add with 0x65e8cc. Duplicates or a full guide add nothing.
Free only pairs whose label pointer belongs to this plugin. Set icon to -1 and pointer to zero.
Relayout with current preset and flags at +0x4c and +0x50. Clearing all extras also erases other controls.
Use buttonName IDs 4/5 or swapped 128/129 for shoulders, 130/131 for stick clicks.
Treat the left glyph as unconfirmed visually. Match stick choice to menu press bits 2/4.

Classify the main hunter by vtable +0x360. Lobby add is 0x28806c, quest add 0x3015e0.
Wait 90 consecutive lobby updates after startup or a quest. Exclude protected dependencies from ready notices.
During quests preserve the first pre-add count per item each update. Require a transition from uncraftable to craftable.
The fixed queue stops at 64 lines and can silently omit further matches.
Use stable strings with DialogMsg 99. Close its color after the name and reopen before the final tag.
Group requests between 0x65dce4 and 0x65dd24. Send up to six per update via 0x65ddc4.
Retry a refused line (-1) on the next update. Drop stale lines on area change.
In `src/call_hooks.rs`, observe pouch add 0x19b7fc before mutation.
At 0x4ef090 change the saved r1 only for jingles 1 or 2 to 3 when enabled and marked.
A full pouch can return 5 and prompt a swap. Check the subsequent add independently.

### Reuse a pouch panel in Hunter's Notes

Worked example: [wishfinder-notes.md](../../../../mods/wishfinder/docs/worked/wishfinder-notes.md).

In `src/native/notes.rs`, notes_page delegates to notes_step. Only update the guide while the pouch page owns input.
Use the configured shoulder icons and the opposite list's label. Track side-menu state separately from list position.
Follow fill and refill through notes_pouch_drawn. A late native draw can replace text set during construction.
`src/native/notes_materials.rs` creates the materials window, selects the current entry and positions its description.
Pair materials_open with materials_close. Release the borrowed pouch state when leaving the page, including forced close.

In `src/native/notes.rs`, distinguish top index 5, submenu row 6 and page step at +0x58.
Append only to the ordinary six-row menu. Leave the two-row tutorial alone.
Update help as well as text and expand the cursor through 0x670098.
Intercept the runner before native row normalization. Return 0 to stay or 2 after cancel.
Drive the controller at +0x220 in eight-row pages. Keep the side cursor separate at controller +0x30.
Use pouch rows at +0x62, six bytes each. Reapply equipment icons and names after 0x5bb5ac hides item-zero parts.
Hide decoration counts. Use craftability for entry brightness and owned versus needed for material counts.
Read stored names first. Cache equipment descriptions in town because quests lack the table.
Reposition the shared description every refill. Close quest delivery UI and use CommonMsg 14 for custom help.
In `src/native/menu_width.rs`, widen the side choice toward the left to preserve its right edge.
Refuse protected removal. Refill on GENERATION changes and clear names, title and rows on forced exit.

In `src/native/notes_materials.rs`, load shop_cmn_win by language before calling factory 0x65c1e0 with DTI 0x189a7d8.
Use the English layout beyond the five supported folders. Drop the temporary resource reference once the object holds one.
Validate the resulting window. Set mode mask +0x20, populate four 20-byte records via +0x4c and enable +0x50 bit 0.
Cache shop file 14 messages 0x1d and 0x99 in town. Each buffer holds 63 text bytes plus NUL.
Restore them after draws lacking shop messages. Check [holder detachment](../../mhgu-understanding/references/gui-objects.md#ui-objects-outside-their-screen).

### Coexist with other smithy modifications

Worked example: [wishfinder-other-mods.md](../../../../mods/wishfinder/docs/worked/wishfinder-other-mods.md).

`src/hooks.rs::smithy_covered` tests the branch instruction. It cannot identify the writer from that word alone.
In `src/native/smithy.rs::smithy_menu`, inspect row count, label and FOREIGN_MENU before adding an entry.
Distinguish an existing copy from an unrelated extra row. Recheck our_screen before taking input.
The Notes page runners can skip the original. They require exact site bytes even when surrounding forwarding hooks can chain.
Use `core/src/de_scan.rs` for alternate table layouts. A menu hook says nothing about the equipment data layout.

Use the 24-element SITES in `src/hooks.rs` for the live hook inventory.
The 149 windows of 32 bytes in `src/signatures.rs` support offline checks only.
Require exact runners at 0x790414 and 0x677ee0. Check only the overwritten eight bytes per site at runtime.
In `src/lib.rs`, file detection selects KatSmithy before My Weapon Tree. Free Transmog delays installation without taking a list.
For any of those three, wait for 0xe51ff004 at 0x6f1ae8 or install on check 91 after 90 waits.
The shared upgrade entry 0x70301c can chain. Never infer activation from file detection alone.

In `src/native/smithy.rs::r3_list`, read the three state bytes at +4.
Accept (3,0,any) for crafts, (5,0,any) for decorations and (7,0x19,0) for upgrades.
Type 20 at +0x5c and mode 1 at +0x4a select kinsects within upgrades.
KatSmithy leaves decorations and all upgrades. My Weapon Tree leaves decorations and only upgrades below type 7.
Apply ownership to inputs, guides and markers. Native pins cannot attach to an ImGui tree.

In `src/native/smithy_top.rs`, intercept the panel body 0x592ffc inside a foreign table swap.
Check its cursor and labels before substitution. Preserve the SDK's inserted row 3 and displaced native row 4.
Extend the temporary five-row view to six, mirror the added row in the real table and restore the pointer.
On a reset from four rows shift a cursor beyond row 2 once. Repeat help after foreign overwrites.
Free Transmog can own row 4 directly with style byte 9. Return to MENU_AT, zero-based 4 or 5.

### Keep quest markers and added pages separate

Worked example: [wishfinder-quests.md](../../../../mods/wishfinder/docs/worked/wishfinder-quests.md).

`src/native/quest_pins.rs` distinguishes visible quest rows from aggregate rank and star lists.
Check the actual list's quest IDs before deciding whether a group gets a marker.
In `src/native/quest_page.rs`, counter_detail and board_detail resolve different owners before sharing show and page_text.
For `src/native/quest_info.rs`, mode 1 has three native pages and uses the accepted quest from the selector.
Mode 0 has four and uses live quest data. Unknown modes return without touching the window.
Size the cursor for native plus generated pages. Read the displayed page through its virtual getter.
Restore hidden native parts when returning from a generated page. Do not apply a single page offset to all screens.

Trace `src/native/quest_pins.rs` through the GUI helpers.
Create or hide a shadow and pin together. Count two added nodes in both the live map and drawable cache.
Link shadow first and use priorities 3 and 4 to survive sorting. Tint neutral art with AABBGGRR.
Quest rows use atlas 21, a 24×24 pair at (4,0) with shadow offset 2.
Smithy rows use atlas 9, a 16×21 shield at (-8,-4) with offset 1.5.
Scale texture coordinates against the loaded atlas. Preserve other mods' existing nodes.
For individual quests cycle shapes with the first enabled source per shape. For groups OR those winners across quests and cycle the resulting source mask.
Refresh on changes to page, rows, source filters, unmet items or counter, and after a draw gap.

In `core/src/counter_rows.rs`, map rank slots from enabled flags and kinds.
An extra row before Special Permit can represent Apex. Check availability of quest ID plus 2,000,000.
For event row 15, request read-only system slot headers after a draw gap over two updates.
Check ARC magic, event IDs and listing rules.
Respect the board's compiled stride when bounding lists. A patched board can expand from 99 to 255 entries.

Counter and board start added rows at index 3. Their cursors are list +0x28 and board +0x1370.
Read row +0xd, count +0x14 and mode +0x18. Resize with keep set to clamp after changes.
Refill native page two using 0x613954. Hide surplus labels and rules, use 0x16 for title and 0x19 for CRLF lines.
Reapply the counter's closing visibility call. On the board hide the players panel while showing added pages.
Use 11 lines per counter or board page and 12 in Quest Info. Always reserve at least one added page.
The shared scratch space holds 96 lines. Further matches are omitted.

### Build smithy rows and confirm the correct recipe

Worked example: [wishfinder-smithy.md](../../../../mods/wishfinder/docs/worked/wishfinder-smithy.md).

`src/native/smithy_page.rs::page_fill` routes rows to the relevant native builder.
Keep game_craft_row and game_decoration_row separate. Use the selected key and recipe when rebuilding the panel.
In `src/native/smithy_picker.rs`, follow picker_open, picker_step and picker_close for value-based materials.
Track the running total separately from the cursor and refresh the lists when values change.
Trace page_craft_ask through confirm and page_dialog before page_craft. A highlighted row is not transaction evidence.

Use state 0x57 outside the native switch. My Weapon Tree suppresses this page.
Send repeat input to list cursor +0x1f64 first. Only an unmoved list forwards it to detail cursor +0x1f88.
Set arrow mode on both panels. Stage all eight blocks because each native fill overwrites the entire page.
Require a native row with status zero and applicable warnings checked. A fallback display row cannot authorize payment.
Set type and number, clear header bit 3 and count ownership at the exact level.
Rebuild equipment or decoration panels separately, then update required materials and preview.
Refresh markers on signature change and every eighth pass. Keep other shops' headers intact.

Value rows use substates 0xb–0xd for list, amount and confirmation. Temporarily use state 3 for the picker header.
Reject candidates lacking space, stock or an ID in 1–2990 even if the live table extends further.
Start with missing value divided by unit value, rounded up and clamped to available count.
Compare total +0x8c with row +0xa. Undo at most 64 picks on rejection.
On acceptance restore selection without refilling. Preserve +0x84 and +0x2a54 through payment.
After Yes check scraps at 0x6fd690 for equipment. Crafts call 0x6fb224, decorations go directly to 0x6fdf14.
On the page the pay hook reports PAGE_CRAFTING. Ignore state-3 craft payment inside a native upgrade.
In `src/native/smithy_remove.rs`, Y uses CommonMsg 14. Default chain removal to No and withdraw dependencies through the store.

### Bind an upgrade to an owned source

Worked example: [wishfinder-smithy-upgrades.md](../../../../mods/wishfinder/docs/worked/wishfinder-smithy-upgrades.md).

In `src/native/smithy_upgrade.rs`, resolve source_of and source_index before building game_upgrade_row.
An upgrade needs the source box entry as well as the target key.
For kinsects, examine kinsect_sources and preserve the selected source for the later panel and action.
at_box temporarily enters kinsect mode and presents the glaive type 20 to native code.
The page itself uses type 0. Verify restoration separately. `at_box` ignores restoration failures.
Compare upgrade_record before the action with upgraded afterward. A menu selection alone cannot prove completion.

Prefer the worn copy, then box order. Use the previous level or convert a first-level derive's parent to zero-based.
Preserve six cursor bytes at +0x20bc. Index by page × columns × rows + row × columns + column.
Analyze via 0x70a5fc before build, confirmation and action. Call 0x6ffd40 with reset disabled.
Match both number +2 and target level +9. Refuse missing rows. The four-slot refusal mailbox may lose diagnostics.
For kinsects store slot plus one, reserving zero for absent. Rank only the first 32 matching-level glaives.
Prefer saved slot, worn status, matching ID then box index. Try only eight, so a later valid source can be missed.
Use kinsect level +0x11 instead of glaive level and call 0x70181c.
Check the same-number and flag condition for message 185 first. Otherwise kinsects use 178 without price.
Other upgrades use 98 or 205 for low flag bits, else 99. Run 0x70301c with the source selected.
Skip the target-number write and weapon registration for kinsects. Re-equip worn copies.
Compare the low ten bits and number across the call. Report listed weapon upgrade and craft twins on change.

### Build and consume material tables

Worked example: [wishfinder-tables.md](../../../../mods/wishfinder/docs/worked/wishfinder-tables.md).

`core/src/weapon_build.rs` builds weapon classes from create and process records.
Preserve the distinction between a forge recipe and a parent edge. Never infer an edge from adjacent row numbers.
For quests, trace `core/src/quest_build.rs` through quest, carve, breaks_table and gather_masks.
Carry source categories through the build. A material's presence in an area does not establish a guaranteed reward.
`core/src/quests.rs` checks WLQT and format version 4 before reading the table.
Use the consumer's shape function when checking serialized groups.
For alternate data, validate stride and candidate arrays in `core/src/de_scan.rs` before applying `de_frenzy.rs` rules.

In `src/settings/builds.rs`, process eight weapon entries per update. Read blacksmith.arc and resident.arc on each launch.
Replace file data after two equal loaded record counts in town. Release each acquired table.
Accept item counts 2991–4096, subtract one for IDs and fall back to 2990 outside that range.
Keep zero-material process steps. Drop empty creates. Sum duplicate items and choose derives by lowest level then number.
Drop cyclic edges. Parent numbers above 255 need an alternative forge path or the build fails.
Validate WLWP v6 sorted classes and (number, level, route) order with forge first.
Reject more than 64 classes, 65,536 rows per class, 15 levels or four items per row.
For quests retry discovery once per second up to 30 times. Process eight sorted archives per update.
Use zlib length flags & 0x1fffffff. Publish before saving. Keep progress drawing on the render thread.
Wrap WLQT in WLQC v13. Hash versions, sorted names and sizes, quest.arc and result.arc paths and sizes with FNV-1a.
Include mhgu_de files and mix the loaded DE code mapping when available. Same-size data edits can evade invalidation.
Reward weights include empty draws. Report the best per-draw percentage across frames. Repels never establish a guarantee.
Map stages 101–104 to 1–4. Resolve fish by rate index through FISH_ITEMS, never consecutive IDs.
Require four-byte DE strides of 156–196 or at least 200. Reject tied best arrays and ambiguous guest slots.
Check installed replacements, quest stand-ins and stage aliases before using package rewards or map gathering.
Treat frenzy states 1–5 and Apex 9–24 separately. Use mHagiLv for rank and require a matching crystal species.
The static fallback covers only its predefined quests. It cannot reproduce arbitrary additions or upgrade_only exclusions. See references/MHGU-Definitive-Edition/module/main.c.

### Keep welcome input out of gameplay

Worked example: [wishfinder-welcome.md](../../../../mods/wishfinder/docs/worked/wishfinder-welcome.md).

In `src/native/notices.rs`, distinguish a pending welcome from open_welcome. Follow clear_pads on the game side.
`src/welcome/mod.rs::publish` gives rendered strings stable storage. Check ready before using them.
reset arms WAIT_RELEASE. input waits until held controls clear, then reads direction and subsequent presses.
This keeps the opening press from accepting the dialog. Verify the underlying menu also missed that press.

In `src/purple_lib.rs`, register twelve rows with API v4. Map eight sources to legend entries 1–6, 8, 7.
Follow with popup, welcome, jingle and stick. Wrap help at 48 columns counting CJK twice.
Apply live settings immediately and persist changes on close. Category 18 Help requests bypass automatic display preference.
Require loaded settings, published strings and a rendered frame during the stay. Only Help waits for prior input blocking.
Read localized sections with English fallback. Test English CommonMsg for Hangul before selecting kor with eng game files.
Retain published strings while native pointers survive. Subset CJK fonts against text and example names.
In `core/src/imitation.rs`, cache twelve cuts and names as WFWI keyed by language, archive sizes and selection data.
Stream in 64 KiB chunks, decode intersecting blocks and downsample to a 256×144 atlas. Fall back to shapes or omit names.
Scale from 1920×1080 and reuse five font sizes. Reclaim a pending texture before destruction or recreate it afterward.
Read Forge input independently. After sPad::move clear 66 bytes at +400 in each of nine 2896-byte records starting at +0x40.
Release after buttons clear or 180 frames. Close after 60 pad updates without rendering.

## WishFinder bridge for My Weapon Tree

### Translate goals from another plugin

Worked example: [mwt-bridge.md](../../../../mods/wishfinder-mwt-bridge/docs/worked/mwt-bridge.md).
See [Checking a new My Weapon Tree image](wishfinder-checks.md#checking-a-new-my-weapon-tree-image).

`wishfinder-mwt-bridge/src/lib.rs` checks for My Weapon Tree before discovery.
Receive WishFinder's table through wishfinder_on_register. The ARM32 version 8 client layout is 56 bytes.
Keep unused fields in place so the sync pointer remains at the provider's offset.
Check foreign layouts with `scripts/mwt_layout.py` before using `core/src/lib.rs::read_goals`.
More than 12 goals invalidates the read because it exceeds the bridge's buffer.
Read the vector pointer and length again after copying. Reject a change to either.
This catches relocation and resizing. An in-place edit with the same length can escape detection.
Resolve a weapon line index through line_at. Start at a one-based level and stop at owned equipment.
If an ancestor is owned, prefer the upgrade route. Otherwise a craftable node ends the walk.
Armor uses armor_step separately. all_steps deduplicates by key.
The parent walk stops at 64 steps or output capacity. Further steps are omitted to bound traversal and writes.
Check completeness before treating this as a general dependency resolver.

In `src/lib.rs`, connect once at update 60. Missing file, API below 8 or unmatched build leaves sync disabled.
First read at update 120, then every 60 updates. Preserve the last accepted snapshot on failed box or goal vector reads or sync rejection.
In 0.67 the goal vector is at WISH +0x14, with six-byte goals. Use class 200 for armor.
Map 14 weapon classes around omitted W05. Resolve 36-byte lines to 80-byte levels by first + level − 1.
Normalize goal zero to one. A kind 1–15 ingredient gives parent table kind − 1 and packed number/level.
For 48-byte armor pieces match names within part, accept either matching series and key by the first.
`line` rejects number searches over 4096 lines. `line_at` only bounds the index. Reject ingredient lists beyond eight.
Keep four items, saturate weapon counts at 255 and truncate names to 47 bytes.
Read 44-byte records at +0x1c with payloads at +0x20. Ignore armor series above 2047 and weapon numbers above 255.
Size 0x73828 selects 4000 slots. The bridge misses slots beyond 2000 at 0x78e7c, which WishFinder recognizes.
It skips raw level zero and compares raw box levels directly with one-based goals. Owned gear can remain listed.
External MWT keys retain goal levels. Never copy this conversion into native completion checks.

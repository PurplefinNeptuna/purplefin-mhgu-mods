# Native menus and wishlist recipes

Source paths start at the named mod. For each copied window, trace entry, active updates, cancel and forced close.
Recheck the client and provider together before interpreting a table.

## Purple-lib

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

### Translate API levels once

Worked example: [wishfinder-api.md](../../../../mods/wishfinder/docs/worked/wishfinder-api.md).

`wishfinder/core/src/api.rs` defines version 8. Check the consumer's table layout before reading any slot.
In `src/api.rs::wishfinder_weapon_step`, validate writable aligned output, category, weapon number and one-based level.
Wait for the weapon table. Subtract 7 from the equipment category for the table lookup.
Pass the one-based level to the table. Subtract one for the key and native name lookup.
In `core/src/weapon_path.rs::step`, forge.or(upgrade) prefers forging when both exist, even above level one.
KatSmithy's explicit forge or upgrade choice applies to its exact node. Follow weapon_step for dependencies.
Compare both key forms with `src/native/smithy.rs::finished` before changing completion logic.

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

### Reuse a pouch panel in Hunter's Notes

Worked example: [wishfinder-notes.md](../../../../mods/wishfinder/docs/worked/wishfinder-notes.md).

In `src/native/notes.rs`, notes_page delegates to notes_step. Only update the guide while the pouch page owns input.
Use the configured shoulder icons and the opposite list's label. Track side-menu state separately from list position.
Follow fill and refill through notes_pouch_drawn. A late native draw can replace text set during construction.
`src/native/notes_materials.rs` creates the materials window, selects the current entry and positions its description.
Pair materials_open with materials_close. Release the borrowed pouch state when leaving the page, including forced close.

### Coexist with other smithy modifications

Worked example: [wishfinder-other-mods.md](../../../../mods/wishfinder/docs/worked/wishfinder-other-mods.md).

`src/hooks.rs::smithy_covered` tests the branch instruction. It cannot identify the writer from that word alone.
In `src/native/smithy.rs::smithy_menu`, inspect row count, label and FOREIGN_MENU before adding an entry.
Distinguish an existing copy from an unrelated extra row. Recheck our_screen before taking input.
The Notes page runners can skip the original. They require exact site bytes even when surrounding forwarding hooks can chain.
Use `core/src/de_scan.rs` for alternate table layouts. A menu hook says nothing about the equipment data layout.

### Keep quest markers and added pages separate

Worked example: [wishfinder-quests.md](../../../../mods/wishfinder/docs/worked/wishfinder-quests.md).

`src/native/quest_pins.rs` distinguishes visible quest rows from aggregate rank and star lists.
Check the actual list's quest IDs before deciding whether a group gets a marker.
In `src/native/quest_page.rs`, counter_detail and board_detail resolve different owners before sharing show and page_text.
For `src/native/quest_info.rs`, mode 1 has three native pages and uses the accepted quest from the selector.
Mode 0 has four and uses live quest data. Unknown modes return without touching the window.
Size the cursor for native plus generated pages. Read the displayed page through its virtual getter.
Restore hidden native parts when returning from a generated page. Do not apply a single page offset to all screens.

### Build smithy rows and confirm the correct recipe

Worked example: [wishfinder-smithy.md](../../../../mods/wishfinder/docs/worked/wishfinder-smithy.md).

`src/native/smithy_page.rs::page_fill` routes rows to the relevant native builder.
Keep game_craft_row and game_decoration_row separate. Use the selected key and recipe when rebuilding the panel.
In `src/native/smithy_picker.rs`, follow picker_open, picker_step and picker_close for value-based materials.
Track the running total separately from the cursor and refresh the lists when values change.
Trace page_craft_ask through confirm and page_dialog before page_craft. A highlighted row is not transaction evidence.

### Bind an upgrade to an owned source

Worked example: [wishfinder-smithy-upgrades.md](../../../../mods/wishfinder/docs/worked/wishfinder-smithy-upgrades.md).

In `src/native/smithy_upgrade.rs`, resolve source_of and source_index before building game_upgrade_row.
An upgrade needs the source box entry as well as the target key.
For kinsects, examine kinsect_sources and preserve the selected source for the later panel and action.
at_box temporarily enters kinsect mode and presents the glaive type 20 to native code.
The page itself uses type 0. Restore the previous fields after the call and on setup failure.
Compare upgrade_record before the action with upgraded afterward. A menu selection alone cannot prove completion.

### Build and consume material tables

Worked example: [wishfinder-tables.md](../../../../mods/wishfinder/docs/worked/wishfinder-tables.md).

`core/src/weapon_build.rs` builds weapon classes from create and process records.
Preserve the distinction between a forge recipe and a parent edge. Never infer an edge from adjacent row numbers.
For quests, trace `core/src/quest_build.rs` through quest, carve, breaks_table and gather_masks.
Carry source categories through the build. A material's presence in an area does not establish a guaranteed reward.
`core/src/quests.rs` checks WLQT and format version 4 before reading the table.
Use the consumer's shape function when checking serialized groups.
For alternate data, validate stride and candidate arrays in `core/src/de_scan.rs` before applying `de_frenzy.rs` rules.

### Keep welcome input out of gameplay

Worked example: [wishfinder-welcome.md](../../../../mods/wishfinder/docs/worked/wishfinder-welcome.md).

In `src/native/notices.rs`, distinguish a pending welcome from open_welcome. Follow clear_pads on the game side.
`src/welcome/mod.rs::publish` gives rendered strings stable storage. Check ready before using them.
reset arms WAIT_RELEASE. input waits until held controls clear, then reads direction and subsequent presses.
This keeps the opening press from accepting the dialog. Verify the underlying menu also missed that press.

## WishFinder bridge for My Weapon Tree

### Translate goals from another plugin

Worked example: [mwt-bridge.md](../../../../mods/wishfinder-mwt-bridge/docs/worked/mwt-bridge.md).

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

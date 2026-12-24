# Purple-lib registration and Options internals

Paths start at mods/purple-lib. Follow the callback through discovery, validation, placement and display.

## Discover a client and freeze its records

At the first active update src/registry.rs calls purplelib_on_register before freezing the registries.
Walk readable executable mappings by address. Stop on a query error, the 32-bit boundary or 65,536 queries.
In core/src/nro.rs check NRO0 at +0x10 and follow +4 to MOD0, then its relative +4 to the dynamic table.
Read at most 32 tags. Require hash, strings, symbols and string size. Reject a declared symbol stride other than 16.
Use hash word one for the count including the null symbol. Reject counts outside 2..4096 and names outside 1..64 bytes.
Skip imports with value zero. Compare the terminating NUL too. Call only aligned executable addresses.
Missing tags or rejected limits can skip a client entirely. Mapping order does not account for earlier direct registration.

API 6 on ARM32 passes a version and seven pointers in 32 bytes. API 3 ends at 28 after add_set_help.
Check 40-byte options and 28-byte help minima. Copy the known prefix over zeros. Keep the original record address stable.
Use that key for set help, visibility and cursor queries. Duplicate options keys fail.
Each of the three registries can hold 65,535 records because 0xffff means absent.
Check each add result. Closed registration, invalid records or allocation failure can refuse it.
A successful add still needs placement. Validate fixed rows until failure, including every label and both text endpoints.
Dynamic pages defer rows until opening. Ordinary checks inspect up to 16 labels. Parent checks can repeat callbacks.
Place top pages in registration order and sort children by parent and row. Allocation failure can leave every page absent.
Validate topic titles and all page callbacks after placement. A null result rejects that topic.

## Publish help without modifying native topics

In src/help.rs install global topics in categories 1..18. Category zero uses a 24-entry picture table.
Reserve category zero in a client record for set help. Register the set first. Its byte tally refuses topic 256.
Require a writable table slot and readable source. Copy the 12-byte record and native topics before appending 16-byte records.
Use body table +6 with message zero for title and head. Supply 1..16 pages with valid native placeholders starting at zero.
Keep page text within five CRLF-separated lines. Change count byte +4 and pointer +8 in the copy.
Keep the allocation alive. The native byte count includes existing topics. Drop later additions beyond 255.
An access or allocation error stops installation without reverting earlier categories. Overflow logs depend on completing installation.
The count loads at 0x5ab550, 0x5abb04, 0x5abbd0 and 0x5abcdc are unsigned bytes.
Use ceiling division by eight for the observed grids. The recorded 211 global and 202 set topics yielded 27 and 26 pages.
The combined set-topic registration count spans multiple sets. It cannot predict one set's last page.
Use the registration address for purplelib_add_set_help and purplelib_options_shown. Copying the record changes its key.

## Attach the submenu without taking over ordinary Options

In `src/lib.rs::forge_onInit` build the private vtable before installing sixteen chainable hooks.
Check the program, build and eight displaced bytes per hook. The 48 full signature windows are offline checks.
In `core/src/install.rs` inspect unconditional VPUSH, immediate arithmetic and immediate loads for relocation safety.
Reject PC operands, load writeback and odd or excessive VPUSH word counts above 32.
Each detour calls its continuation once. Keep the previous redirect when chaining.

In `src/menu.rs` target top index 14 in the lobby and 10 in quests.
At 0x792490/0x6786d0 leave existing submenus alone. Require two rows at both +0xb4 and +0xcc.
Size through 0x670098(menu, 2, 1). After 0x7918d8/0x6793d0 check all arrays and the top index.
Copy enabled, text and help bytes 4–11 to row zero. Use flag 0xff on row one.
Gray the second row when no top page passed. At 0x66fd7c supply the appropriate help via CommonMsg 14.

Track a bypass within the update. Comparing across frames mistakes native cursor resets for external moves.
At 0x66ed24 remember page +0xe8 and row +0xe5. Mark a menu staying in state 2 without nested 0x66f0a8.
Also mark a changed cursor entering 0x66f0a8 with opening zero. At 0x66f868 consume the mark for that menu.
Rearm on page change. Even a genuine A on the next call can therefore open game Options directly.
Ignore stale submenu choice +0x50 on a bypass.

At runner 0x674da0 step zero select object 31 only with ForGame's vtable or the known copy.
In `src/window.rs::build` check 0x14/18/60/84/90 at 0x1772c88. Another plugin can own update 0x4c.
Copy two header words plus 0xa4 bytes. Override 0x4c/60/64/68/6c/74/84/90/94.
Call ForGame update 0x5e7000 directly on the copy. Restore on nonzero runner return and forced close 0x674e7c.

## Keep page state and native edits synchronized

`src/navigation.rs::open` asks rows with NO_ROW at top or the opening row for a child, otherwise uses row_count.
Match exact parent/row before ANY_ROW. Retain the return row even for shared children.
Publish stack indices before depth. Reject nesting past sixteen pages. Release row storage on pop and reset.
Each packed shape uses four bytes. In `core/src/values.rs` count occupies bits 0–15, kind 16–18, wrap 19 and list 20.
Keep disabled outside this shape. Malformed, changed or unresolved rows stay blank and disabled.
Over 65,535 dynamic rows or failed reservation gives an empty page. Render one disabled Empty row to avoid eight stale rows.
Always initialize the reused native record to an empty action. Return -1 for an empty or hidden page's cursor.

Use eight rows per screen. Resize via 0x54ee34(cursor, count, 3), write page +0x5c and row +0x59 and dirty +0x78 bit 0.
In state 2 at slot 0x84 leave editing immediately for actions, children and pickers.
At 0x94 convert closing state 8 and +0x80 = 2 back to 1 and 1 inside a page.
Cancel a picker first, otherwise pop to the stored row. B on the top list closes normally.

Kind 8 displays up to sixteen labels. Accept 2–65,535 values. An invalid client get reads as zero.
Numbers, text, larger label sets and even short labels at zero-based rows 22–24 use previous/current/next.
At 0x5e5f74..0x5e5ffc, page 2 rows 6 and 7 can confirm a change to 1.
At 0x5e61b0..0x5e61cc, page 3 row 0 can confirm any changed nonzero value. These are zero-based positions.
Keep the native center value stable across confirmation. Apply changes through the client callback.
Those positions can trigger game-specific confirmation. Keep native get at 1 and use 0/2 for steps.
Hide unreachable ends with min or max 1. Cancel 1 restores only a matching set/row browsing snapshot.
At frame end step repeat +0x6c34 minus fresh presses +0x6bfc, left first. Dirty and play tone 4 on success.
In `src/disabled.rs` recolor parts 1 and 2 with color 11 after redraw. Save originals per holder and restore them.
Deny A before update with tone 3 and restore the bit afterward. Simultaneous movement tests the prior row.

`src/picker.rs` stores row + 1 and original value. A keeps the selection, B restores it.
Redraw follows changed selections. Retain the set cursor and skip help input while removing the guide entry.
Use value help, then row help, then an explicit empty line. Copy transient text before the next callback.
Copied value and picker help buffers truncate at UTF-8 boundaries within 64 and 256 bytes including NUL.
`core/src/events.rs` queues action, close and topic open for Forge update alongside diagnostics.
Its 64-entry ring drops and counts newest arrivals, so callbacks can be lost. Only setters mark changed sets.

## Handle help and input while another screen is active

`src/guide.rs` matches its own label addresses in object 5's four extra slots at +0x228.
Preserve foreign entries. Skip additions when full. Relayout after removal with the original preset and flags.
`src/wrap.rs` resolves object 4 through GUI +0x24, table +0xf8 and count +0x298.
Use instance 1 part 13 or subclass instance 9 part 1. Recognize direct text instances before looking up parts at +0xd8.
In the checked main, verify set-text slot +0x64. Vtable 0x1777b48 uses 0x642b6c and 0x1777bc0 uses 0x6431bc.
Object holders 0x178fdc8 and 0x178fe58 use +0xf8 bits 18..19. Instance holders 0x178f7ac and 0x178f848 use +0x118.
Use matching getters and setters at 0xa53318/0xa53324 or 0xa3d434/0xa3d440. Preserve AutoScale.
EVIDENCE.json records mode 1 splitting words. Mode 2 wrapped at spaces in the measured text.
In src/wrap.rs::find, failure 1 means no recognized bar. Failure 2 covers the GUI, table or instance bound.
Failure 3 means no instance, 4 no part and 5 an unsupported holder. An unreadable word also yields zero.
Only the first report is published. Later opens still try the lookup. Restore checks the current class at the saved address.
A recognized class alone cannot prove the same object still owns that address.
Save AutoWrap through matching object or instance accessors, set 2 and restore only on a recognized holder.
Keep AutoScale intact. About 65 characters per line was observed on two hosts. A fourth line can overflow.

`src/help.rs` rewrites at most eight visible grid slots by page × columns × rows + slot.
Clamp page to the topic's last page. Skip hidden panels and null strings. Set title 0x11 part 2 and body 0x14.
For set help borrow category 18, preserve count neighbors and publish at most 255 topics using its count byte.
Keep NO_HELP cleared only across the open call. Restore the table on refusal or update after close.
Use 0x65f830 for the help action. Setting +0x446d swaps bits 0x1 and 0x8. Guide glyphs are 15 and 14.
Save the current category pointer at 0x176fd0c + 18 × 4. It can already contain globally added topics.
Read flag 0x176fdf8 before clearing via 0x65efcc. Open with 0x65ed60(18, 0xffff).
Only call 0x65efc8 if the flag was set. Restore the table even on forced closure.
Replace the category caption on mode switch. Close before queueing an open callback.
Options stays shown underneath. Query help separately with the registered record address.

`src/input.rs` renews ten pad updates per hold. After that release on button-up or the 180th additional update.
After 0xbaade4 clear 66 writable bytes at +400 in each of nine records starting +0x40 with stride 2,896.
After 0x3ddf1c verify the same pad. Clear current and pressed in views +0x6b98/+0x6bf0 and copy previous to released.
Clear repeats +0x6c34/+0x6c3c. Save, zero and restore four menu words around town controls 0x792728.
Recomp actions can replace translator results and town input independently. Forge input remains available.

`core/src/text.rs::korean_patch` probes item message 2 via cell 0x18583ac, count +0x88 and strings +0x98.
Read a valid UTF-8 prefix up to 64 bytes for U+AC00–U+D7A3. Later syllables are missed.
Retry a null table each update. Finalize even unreadable results once nonzero.
Map English to 6 on detection. Fixed row checks can precede detection, so keep shapes language-independent.

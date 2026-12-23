# Capture and display recipes

Paths below start in the named mod. Use the named functions to recheck the recipe after changes.
These are implementation checks. Pixel placement, audio and emulator behavior need separate run evidence.

## Damage Numbers

### Pair a native call with its return

Worked example: [damage-capture.md](../../../../mods/damage-numbers/docs/worked/damage-capture.md).

In `src/gateway.S` and `src/runtime.rs`, save the frame before calling Rust.
Let `core/src/capture.rs` (`CaptureState::enter`) save the caller and stack pointer before replacing LR.
If entry fails, leave LR alone. On return, pop the same thread's innermost scope and resume its saved caller.
At depth 64 the next entry quarantines capture until the stack unwinds. Otherwise an inner return could consume an outer caller.

Copy numeric evidence while the frame is live. Keep the mailbox outside TLS so thread destruction cannot invalidate unread records.
The renderer owns history and cursor state. Never acquire its display lock from the hook.
`src/runtime.rs::create_capture` gives the first 16 thread states permanent mailbox claims. Later threads pass through.
One drain stops after 8 hits, 64 records or 16 empty probes. Pending work can wait for another drain.
In `core/src/mailbox.rs`, each cursor counts overwritten samples and resumes at the oldest of the latest 256.
`core/src/lib.rs` evicts the oldest pending hit beyond 256 and the oldest visible number beyond 128.
The 512-entry identity ring forgets older hits. These bounds keep capture and display storage fixed.
Advance past torn records instead of waiting on the game thread. These storage sizes belong to this implementation.

### Project into the picture the player sees

Worked example: [damage-view.md](../../../../mods/damage-numbers/docs/worked/damage-view.md).

In `src/platform.rs`, `visible_size` asks `render::host_lists` before reading the renderer crop.
Host draw lists use display bounds because internal resolution and window size can differ.
For native lists use the current crop inside the backing texture. A missing crop falls back to display bounds.
In `core/src/presentation.rs::native_camera`, require a positive viewport at the origin and finite matrices.
When viewport and display aspect differ by more than 2%, derive picture aspect from projection[5] / projection[0].
Reject a nonpositive or nonfinite result, or one outside the same tolerance for both shapes.
Center the largest fitting picture. This accommodates letterboxing but cannot identify a same-aspect offscreen view.
Clear projection[8] and [9] on a copy to remove jitter. Keep the original available for subsequent samples.
In `src/render.rs`, measure digit ink separately from font em size. Avoid direct vertex edits on mirrored lists.

### Audit the flags the continuation consumes

Worked example: [ge-audit.md](../../../../mods/damage-numbers/docs/worked/ge-audit.md).

`src/gateway.S` restores NZCVQ with `msr APSR_nzcvq, r2`. This does not restore GE.
Check displaced instructions and downstream readers before reusing this gateway.
ARM SEL reads GE. A signed greater-or-equal condition uses N and V. Check MRS readers too.
If GE is live across the callback, choose another site. Adding an APSR_g write breaks Ryujinx translation.

### Preview edits without changing combat history

Worked example: [mod-options.md](../../../../mods/damage-numbers/docs/worked/mod-options.md).

`src/purple_lib.rs::shown` requires the Options set to be visible.
Read help visibility only on API versions that expose it. Hide the preview while help covers the page.
In `src/runtime.rs`, stop preview work when time is invalid or the page is hidden.
Use `core/src/preview.rs` for synthetic hits and anchors. Keep the preview model separate from captured hits.
Map row positions to style values explicitly. Protect edits from a late INI load with EDITED.

## ImGui Meter

### Attribute calls by caller address

Worked example: [imgui-meter.md](../../../../mods/imgui-meter/docs/worked/imgui-meter.md).

`core/src/lib.rs::nro_import_slots` follows the module's dynamic relocation tables.
Match the imported symbol and relocation kind. Include ARM ABS32 and GLOB_DAT alongside JUMP_SLOT.
A PLT-only scan misses function pointers. Verify the actual slot mapping and resolved callee before changing a slot.
`src/platform.rs` checks mappings. In `src/lib.rs`, imc_count passes the return address to module_row.
Use the half-open module range containing that address. Unknown callers have their own row.
The patched slot identifies the target. Its address alone cannot establish who called it.
The gateway in `src/gateway.S` preserves arguments and jumps to the resolved function.
Count construction and destruction separately. A high call count alone cannot establish a leak.
Recomp's documented 8,192 mirrored objects are shared. Exhaustion prevents new mirrors across plugins until slots return.

## Key Quest Markers

### Classify before attaching a badge

Worked example: [quest-badges.md](../../../../mods/key-quest-markers/docs/worked/quest-badges.md).

In `src/native.rs`, resolve group membership using the live counter and quest ID.
In `core/src/lib.rs::resolve_group`, identical repeated groups are safe. Conflicting records for one ID return None.
rank_badge hides an unknown active state. Ordinary urgents require the flag, completed prerequisites and a listed quest.
Check special_urgent separately. A completed alternative can satisfy that group.
Check alternatives through the same group resolver. A rank-up flag alone cannot establish that the displayed row is urgent.
Keep classification independent of texture selection. Recompute the badge when the same row shows another quest.
In `src/gui.rs`, inspect the existing tail and object map before inserting anything.
Distinguish an existing badge from an unrelated tail. Release unpublished allocations on failure.
Once published, the native tree owns traversal. Check construction, reuse and destruction with `tests/native_adapter.py`.
A successful allocation alone proves neither traversal nor a visible icon.

## Please do Better

### Publish a patch and check cache handling

Worked example: [cache-audit.md](../../../../mods/please-do-better/docs/worked/cache-audit.md).

Follow `core/src/platform.rs` through `src/native.rs` to the process flush in `src/svc.S`.
Order stores with DSB, check the flush result, then issue DSB and ISB and compare the bytes.
A readback proves storage. Run evidence must still show that the translated instruction path executed.
Keep the ARM flag audit separate from cache checks.

### Separate requested settings from live generation

Worked example: [mod-options.md](../../../../mods/please-do-better/docs/worked/mod-options.md).

In `src/purple_lib.rs`, read requested preferences, validate the row change and submit the new request.
The fixed label rows leave value_text empty. The settings writer persists the request.
`src/runtime.rs::enter_scope` latches the multiplier and available forcing mode at the outer call.
Nested calls inherit those choices. A menu change midway through generation must not split a reward batch.

### Attribute the accepted copy

Worked example: [reward-capture.md](../../../../mods/please-do-better/docs/worked/reward-capture.md).

Trace `enter_scope`, `enter_builder`, `leave_list_copy` and `leave_update` in `src/runtime.rs`.
Keep generation context per thread. Match caller, category and destination slot before publishing attribution.
A random decision can precede a rejected copy. Highlight only evidence that survived into the displayed list.
The eight thread contexts each have a 16-record mailbox. A lagging reader loses older records and counts overwrites.
When no context is available, return the original. Beyond four nested scopes the producer records loss and quarantines capture.
This prevents mispairing returns. Discard stale attribution when the UI or generation changes.

### Validate a whole reward page before multiplying

Worked example: [reward-multiplier.md](../../../../mods/please-do-better/docs/worked/reward-multiplier.md).

`core/src/quantity.rs::quantity_preflight` validates the multiplier, count and every item before mutation.
`src/runtime.rs::multiply_player_pages` checks all pages together. Player page bounds are 48, 48 and 8 records.
Use the live count even for smaller layouts. Reject overlap with the excluded Palico page, which holds at most 32.
Reject more than eight pending snapshots or overlapping snapshots longer than eight entries.
These checks protect the native allocations and attribution records. Only occupied player amount fields change.
Reject multipliers outside 1 through 5 and mismatched empty IDs and amounts.
Compute products in a wider type. Above 32,767 the signed quantity would overflow.
On failure the runtime reports the skipped multiplier and retains the quantities. Never leave a partly multiplied page.
Check the accepted inventory transfer separately from the displayed count.

## World Sharpness Gauge

### Measure a tier from the game's own predicate

Worked example: [sharpness-fill.md](../../../../mods/world-sharpness-gauge/docs/worked/sharpness-fill.md).

In `src/sampling.rs`, obtain the live player's tier parameters.
In `core/src/lib.rs::tier_band`, query the tier at the current point count.
Binary-search both boundaries using the same monotone tier function. Clip the upper bound to the usable maximum.
Measure progress within that band. A ratio against the whole weapon bar gives the wrong fill after a tier change.
Propagate a failed sample instead of interpreting it as a valid tier.

### Grow a native draw block without invalidating tracks

Worked example: [sharpness-gauge.md](../../../../mods/world-sharpness-gauge/docs/worked/sharpness-gauge.md).

Use `core/src/lib.rs::cache_layout` and `relocate_prefix` with `src/insert/build.rs`.
The draw block begins with 12 bytes per animation sequence. Copy this prefix before replacing the allocation.
Move pointers within the old prefix, including its end, by the same byte displacement into the new block.
Check every object referencing it, including a copy that inherited the original track pointer.
Verify a later animation update and tree walk. For geometric cuts use cut_box and span_box in the same coordinate system.
A host can move the finished HUD quad independently of the game's scissor.

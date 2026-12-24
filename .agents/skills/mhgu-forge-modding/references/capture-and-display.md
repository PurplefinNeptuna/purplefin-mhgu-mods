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

Use [damage-capture.md](damage-capture.md) for the eleven sites and ownership tests.
In `src/runtime.rs::start`, establish TLS and clock availability before hooks.
`src/signatures.rs` has 15 offline windows of 64 bytes. Only indices 0 through 10 are hook sites.
`compared` checks eight bytes there. Only interior sites 5 and 10 require exact originals among those eleven.
Index 11 checks the full build note at 0x172e52c. Indices 12–14 are offline checks only.
These extra checks describe existing code. Use minimal guards for new hooks.
Budget eleven 16-byte trampoline slots. Publish valid continuations before enabling capture.

Map `src/gateway.S`'s 328 bytes from the new SP.
Scratch starts at 0, saved CPSR and FPSCR at 8 and 12, d16–31 at 16, d0–15 at 144 and r0–12/LR at 272.
Read stack arguments above the frame. Release the TLS borrow before a trampoline can reenter.
Check SP on return and recover the saved caller from the matching scope.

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

`host_lists` detects a command buffer with positive capacity but null guest Data.
Otherwise ask for exact sFestaRender type 0x300a6cd8 every frame.
Use applied +0xb8/+0xbc, since requested +0xb0/+0xb4 may still be pending.
Use the result consistently for clipping, scaling and placement. A size change invalidates cached offsets.
Distinguish an unreadable impact from world origin. A missing impact or missing usable camera falls back to center.
Use a current player camera less than 0.2 seconds old. Reproject each frame.
Skip a clipped point only that frame. Choose its offset on first visibility.
Use whole-pixel outlines at least one pixel wide on mirrored lists. Leave Rise glyph width unchanged there.

Scope `src/render.rs` resources to a context generation. Register shutdown independently of successful loads.
A context address can recur. Clear handles and attempts on generation change and preserve lifetime warning flags.
Check external file sizes before allocation, close each opened file and destroy incomplete textures on short reads.
Load Wilds eagerly and Rise on first critical effect. Omit failed effects until the next generation.
For placement reports compare stationary and rotating views at 1× and 1.25× with matched logs, hashes and video.

Treat `src/native_hud.rs` and `src/native_layout.rs` as a separate probe alongside ImGui.
Use the alternate-language hud15_name layout widened to 32 slots and one root.
Keep per-font holders separate. Position the newest first while older hits wait.
Test native projection main+0x18a48 during the GUI step. An update callback samples a different time.
This path needs gameplay verification.

### Audit the flags the continuation consumes

Worked example: [ge-audit.md](../../../../mods/damage-numbers/docs/worked/ge-audit.md).

`src/gateway.S` restores NZCVQ with `msr APSR_nzcvq, r2`. This does not restore GE.
Check displaced instructions and downstream readers before reusing this gateway.
ARM SEL reads GE. A signed greater-or-equal condition uses N and V. Check MRS readers too.
If GE is live across the callback, choose another site. Adding an APSR_g write breaks Ryujinx translation.

At main+0x16dd7c inspect the byte before the displaced store. VSELGE uses NZCV.
At 0x9978c inspect r4 before the loads into r7 from [sp+60] and r0 from [r7].
Audit fallthrough and the path to 0x99770. Check for incoming branches into the second displaced word.
Test all sixteen incoming patterns twice, preserving and inverting GE in the callback. Check its output survives both paths.
Repeat the audit after a compiler or hook-site change.

### Preview edits without changing combat history

Worked example: [mod-options.md](../../../../mods/damage-numbers/docs/worked/mod-options.md).

`src/purple_lib.rs::shown` requires the Options set to be visible.
Read help visibility only on API versions that expose it. Hide the preview while help covers the page.
In `src/runtime.rs`, stop preview work when time is invalid or the page is hidden.
Use `core/src/preview.rs` for synthetic hits and anchors. Keep the preview model separate from captured hits.
Map row positions to style values explicitly. Protect edits from a late INI load with EDITED.

`core/src/purple_lib.rs` defines eight rows and seven help topics.
Damage Numbers and Please do Better stop at the first rejected topic. Earlier topics and the page remain registered.
Read fields individually. Version 3 ends at byte 28, before version 4's help_shown.
Map style indices 0/1/2 to Wilds/Rise/Classic. Round slider values to the nearest visible step.
Size spans 50–300% and spread 0–200% by tens. Divide integer tenths by ten for duration 0.4–2 seconds.
Rows 0–4 queue persistence on edited close. Preview mode and random types stay local.
Restore defaults queues SAVE itself because an action need not trigger closed. Write on render.

Draw after live hits even with real numbers disabled. Scale the border, label and dots by height/720.
Center vertically at left 2.5%, width 57% and height 38% of the visible view.
Unproject spots at one sixth, half and five sixths of that width. Depth 600 is an unverified tuning value.
Keep world anchors across loops. Reset on camera availability changes or when a spot leaves the screen.
Without a camera use flat positions. Single spawns once per spot, Burst five times 0.15 seconds apart and Multi five together.
Restart after the final spawn plus duration plus 0.5 seconds, or when mode changes.
Exercise HZV 60 positive critical, 20 negative critical and bounce. Randomize types separately from damage 1–150.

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

See `references/MHGURecomp/runtime/forge_imgui.c` in the workspace.
mirror_new returns NULL and warns once at capacity. Existing entries may resolve.
Include temporary callback releases in tr_input_text and tr_size. Tail calls can leave a prior caller's LR.

`src/lib.rs::install` scans at update 120. Walk at most 4,096 mappings and track at most 32 modules.
Skip self and require readable executable mappings. Later modules miss instrumentation.
For a mapped NRO0 at base+0x10, follow base+4 to MOD0 and its signed +4 offset to dynamic entries.
Use the second DT_HASH word for symbol count. Parse both REL and JMPREL with their byte sizes.
Split info into low byte type and upper symbol index. Compare complete NUL-terminated names.
Check declared text/data bounds. This assumes trusted image arithmetic.
More than 32 matches rejects that module. Publish ranges before patching.
The first matching target in [0x03000000, 0x03100000) wins. HLE_SIZE is 0x00100000 in runtime/rt.h. Skip later mismatches without undoing earlier patches.
Despite its safety comment, patch_word checks readback only. Check writability independently before porting.
Keep patch snapshots alive. Real code addresses outside the HLE range leave only heap monitoring.

Avoid absolute literals in read-only text. The stub saves r0–r3/LR and returns the target via r12 for BX.
This five-word push misaligns an aligned SP by four before Rust. Rust may also change NZCV.
Do not copy this as an aligned or flag-preserving gateway.
Check reports every 300 updates. Restrict the panel to tree and unformatted text imports.

`core/src/lib.rs::read_heaps` follows up to 64 allocator pointers at main+0x18a62e8.
Skip null or unreadable entries. Read used, peak and total at +4/+8/+12 and a 32-byte name at +16.
For the map UI heap index inspect bits 23–28 at DTI main+0x189ec78 offset +0x18.
Log heaps on first observation and new high sixteenths of each total. Zero total gives step zero.
Meter::crossed detects rising net power-of-two boundaries starting at 1,024 with a step ceiling of 2^40.
Every 18,000 updates both reports run even without changes.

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

`src/offers.rs` copies controller+0x54 UI identity and sixteen offered IDs from info+0x1104 at main+0x54d030.
Require the nonzero ID count to agree with +0x1144. Bind the stack copy through SDK TLS.
Restore the previous binding on nested return. Forward all seven arguments at 0x616cb0 and run the original first.
Match the UI before consulting offers. Never retain quest pointers across updates.

In `src/native.rs`, read completion at 0x523da4. The 0x523d00 acknowledgement is independent.
Use Village category 1–10 or Hub/G tier +10. Categories 18 and 23 have no ordinary keys.
Distinguish packed seven-byte group rows from live 12-byte rows. Reject zero or over 4,096 live groups.
Recheck resource, count and array before applying all eight decisions. A reward pool counts cleared members with group records.
A hidden active kind falls through to the next enabled kind. A gray badge stays gray while any applicable kind shows.
Apply generated Village urgent-chain entries only at their tier. Gray old keys and satisfied alternatives.
Ordinary urgents require a matching offered ID and a fresh scene check at 0x3b2174.
For groups 47–54 pair by integer (category − 47)/2. Call 0x54af8c(id, 0xff, 0) without requiring the rank flag.
Either completion satisfies the pair. Check rank before reward before unlock and apply completion color policy.

In `src/gui.rs` read holder+0x298 count, rejecting over 512. Resolve rows 16–23 through +0xf8 or secondary +0x294.
Bound sibling scans to 64. Require 12–64 live nodes and check cycles and duplicate badge tag 0x4b514d33.
Allocate 304 bytes aligned to 16, check DTI slot 20 and initialize at 0xa4f60c.
Grow the map to (nodes + 1) × 4 bytes. Reserve (9 + nodes − 12 + 1) × 16 + 8 cache bytes.
This assumes one drawable per added node and no track prefix. Keep the twelve animation lookups unchanged.
Use cache allocator/free slots +0x58/+0x5c. Link via 0xa4844c and free old storage only after publication.
Dirty the tree for sorting and transforms. Let native destruction reclaim linked children.

Validate loaded texture 22 and its 512-square atlas. Use rectangle (136,344,198,406).
After the original, read request binding 3 at +0x54 bit 0. Draw 32×32 at Y 3.
Use X 329 and title width 263 with a bubble, X 365 and width 299 otherwise.
Restore binding 4 to 355×38 without wrap or autoscale. Set +0xf0 bit 16 after size changes to refresh glyphs.
Avoid float setter ABI mistakes by pairing verified scalar stores with dirty flags.

The installer checks 49 windows of 32 bytes, including duplicate 0xa38ffc.
This exceeds current minimal guards. Compare trampolines with pre-hook snapshots when chaining.
Reverse partial installs only for owned bytes. Keep valid continuations and require restart on failed rollback.

## Please do Better

### Publish a patch and check cache handling

Worked example: [cache-audit.md](../../../../mods/please-do-better/docs/worked/cache-audit.md).

Follow `core/src/platform.rs` through `src/native.rs` to the process flush in `src/svc.S`.
Order stores with DSB, check the flush result, then issue DSB and ISB and compare the bytes.
A readback proves storage. Run evidence must still show that the translated instruction path executed.
Keep the ARM flag audit separate from cache checks.

`src/gateway.S` keeps a 328-byte integer/VFP/status frame and aligns helpers to eight bytes.
Restore NZCVQ with 0xe128f002. Audit transitively for GE writes through SDK thread and TLS calls.
Check SDK bodies at 0x9d56c, 0x9d7f8 and 0x9d80c. Keep UI, logging and filesystem calls outside.
Exercise both incoming stack alignments and all sixteen GE patterns. Unicorn cache invalidation belongs to the fixture.
A successful data flush cannot establish fresh translated CPU code on Eden.

Existing installation checks 22 windows of 32 bytes. Only seven sites allow chaining.
At 0x381fec relocate the PC-relative literal from 0x382100 into r0 and resume at 0x381ff4.
A separate 32-byte setter check gates tint. Follow minimal guards for new work.
Repeat init checks installed windows. Failure clears capture and forcing readiness but leaves existing display records.
Recognizing a Forge branch does not prove ownership.

### Separate requested settings from live generation

Worked example: [mod-options.md](../../../../mods/please-do-better/docs/worked/mod-options.md).

In `src/purple_lib.rs`, read requested preferences, validate the row change and submit the new request.
The fixed label rows leave value_text empty. The settings writer persists the request.
`src/runtime.rs::enter_scope` latches the multiplier and available forcing mode at the outer call.
Nested calls inherit those choices. A menu change midway through generation must not split a reward batch.

`core/src/mode.rs` accepts the exact three lines [PleaseDoBetter], force_miraculous=0 and reward_multiplier=1 with final LF.
The two digits can vary over 0–1 and 1–5 respectively.
Files of 64 bytes or more and malformed records fall back to natural Luck and 1×.
Protect edited values from delayed loads. Plugin UI uses explicit Save.
An edited Options close queues SAVE. Service it during free render before the periodic load retry every 60 callbacks.

### Attribute the accepted copy

Worked example: [reward-capture.md](../../../../mods/please-do-better/docs/worked/reward-capture.md).

Trace `enter_scope`, `enter_builder`, `leave_list_copy` and `leave_update` in `src/runtime.rs`.
Keep generation context per thread. Match caller, category and destination slot before publishing attribution.
A random decision can precede a rejected copy. Highlight only evidence that survived into the displayed list.
The eight thread contexts each have a 16-record mailbox. A lagging reader loses older records and counts overwrites.
When no context is available, return the original. Beyond four nested scopes the producer records loss and quarantines capture.
This prevents mispairing returns. Discard stale attribution when the UI or generation changes.

At 0x3822bc normal threshold is 22. Luck tiers use 8, 16, 25, 28 and 31.
Compare threshold > (randU16 & 31). Identify extras after the first normal stop without rerolling.
Main starts from the observed guaranteed count and ends at stop or eight, with at least one for a present table.
Secondary starts at two and has six comparisons. It returns void. Check consecutive taps and the generated prefix.
A missing decision makes full attribution unavailable.

At builder 0x3874e0 snapshot eight four-byte pairs per traced copy.
Match 0x3875bc and 0x3878e0 to r7 and page 0 slot 0, 0x387b00 to r6 and page 0 slot 8.
Match 0x388084 to r5 and page 1 slot 8. Verify complete destinations by batch, array, index, ID and amount.
State 1 can grow the main array. Save its old prefix before update and validate the new prefix after return.
Never reread freed storage. A nested builder starting another batch for that UI supersedes the outer preimage.

List copy 0x623c08 writes inline at +0x60 with flags at +0x120.
Capture on return in up to six chunks of eight per 48-slot list. Clear only the matching list on a fresh first chunk.
Keep the snapshot independent of later destination bytes. Allow same-index decreases and remove emptied slots.
Invalidate mapping on increases, malformed pairs, changed IDs or read faults. Preserve completed scalar totals.
Restrict live tint to states 2–5 at UI+0x3c. Clear on exit or destruction at 0x384408.
Check group 0–7 at stride 0x28, roots at +0x160/+0x164 and node IDs at +0x16c.
Accept only verified texture classes. Use 0xa4e0b8 for each vertex so the quad becomes dirty.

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

Latch each result attempt even on failure to avoid multiplying twice. Exercise failures with unchanged neighboring amounts.
Check appraisal separately. Its 150-entry capacity can truncate the result.

## World Sharpness Gauge

### Measure a tier from the game's own predicate

Worked example: [sharpness-fill.md](../../../../mods/world-sharpness-gauge/docs/worked/sharpness-fill.md).

In `src/sampling.rs`, obtain the live player's tier parameters.
In `core/src/lib.rs::tier_band`, query the tier at the current point count.
Binary-search both boundaries using the same monotone tier function. Clip the upper bound to the usable maximum.
Measure progress within that band. A ratio against the whole weapon bar gives the wrong fill after a tier change.
Propagate a failed sample instead of interpreting it as a valid tier.

At mask entry verify the local player and read the pointer at +0x13c4 and its byte at +0x4d4.
Call executable main+0x29cdfc at each probe. Reject nonpositive maximum and clamp current to zero through maximum.
The lower endpoint is the previous tier's final point, or zero. Equality stays in the lower tier.
Scale the difference from that floor by 10,000 in i64 before dividing by band width.
Repeated thresholds can skip a tier. A constant tier zero yields linear fill.
Use the live maximum to include +25/+50 bonuses up to 450. Changes in loss rate need no separate math.
Test exact boundaries, a repeated threshold and a clipped top tier. Preserve game color and avoid interpolation.

### Grow a native draw block without invalidating tracks

Worked example: [sharpness-gauge.md](../../../../mods/world-sharpness-gauge/docs/worked/sharpness-gauge.md).

Use `core/src/lib.rs::cache_layout` and `relocate_prefix` with `src/insert/build.rs`.
The draw block begins with 12 bytes per animation sequence. Copy this prefix before replacing the allocation.
Move pointers within the old prefix, including its end, by the same byte displacement into the new block.
Check every object referencing it, including a copy that inherited the original track pointer.
Verify a later animation update and tree walk. For geometric cuts use cut_box and span_box in the same coordinate system.
A host can move the finished HUD quad independently of the game's scissor.

`src/hooks.rs` pairs walker 0xa494a0 with instance draw 0xa39300, mask enter 0xa4ba94 and texture draw 0xa4fc9c.
Check instance+0xdc. Attempt discovery every 60 walker calls. Defer diagnostics to update.
Only PUSH and MOV move into the walker trampoline. CMP and conditional POP remain together.
Check the marker and links on reuse and tear down stale state when the tree changes.

Use row +4 for identity (4 objects, 15 sequences). Size from row +8 (3 drawables, 16 track slots).
Reject zero, mismatched or over 64 nodes, or more than 4,096 track slots. Relocate +0x64 within the 192-byte prefix.
Grow the four-entry map to seven with shading or five without. Each successful growth leaves the old 16 bytes allocated.
Use thirteen command records for both masks and the dim copy. Copy failures 50–52 leave a nine-record plain cut.
Clip creation failures 53–54 abort insertion. Publish map and cache before linking. Cache failure can leave a larger map.
Initialize the 304-byte copy at 0xa4f60c, inherit +0x64/+0x74/+0x78 and sampler low nibble at +0x108.
Set texture last before the window. Mark transform dirty at +0x54 bit 17 and request root traversal at +0x8c bit 1.

`src/insert.rs` uses mask mode +0xa4 = 2 to rebuild boxes without scissoring.
Use the measured 18–90 interval scaled by live rect width/128. At zero leave the hilt. Dim only the remaining blade.
Compute the cut in node space before draw using authored width +0xb4 and anchor +0xa0 & 3.
Layout width +0xd8 describes the rect. Crop m[0], shift m[12] and apply the same UV fraction through the setter.
Restore matrix values after draw. Keep the cut window until a different live value reveals a game change.
An unsupported sprite draws whole with its game window. Suppress the copy in that case.

After draw check uploaded block *(ctx+4)+0x18bc. An unchanged address gives no new sample.
Compare words 0, 1, 4, 5, 12 and 13 with node values. Reconstruct full width from the cut scale and shift.
That previous-frame rectangle places masks only. Restore parent translation before children read it.
Late host scaling moves the already-cut quad.

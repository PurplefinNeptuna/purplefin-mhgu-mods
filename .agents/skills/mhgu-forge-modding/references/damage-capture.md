# Capturing damage from a plugin

## Observation sites

| Main offset | Captured behavior |
| --- | --- |
| `0x170968` | Collision entry: r1 hit, r2 monster, r3 impact-position pointer |
| `0x09d6f8` | Final damage, observed after original return |
| `0x2a87a8` | Player feedback, associated bounce state |
| `0xb8909c` | Viewport scope containing camera work. Return the original's result ([why](../../mhgu-understanding/references/cameras.md#camera-snapshot-and-projection)) |
| `0x885844` | Live camera/matrices/viewport tap. Other cameras call it too, so filter by the viewport scope (same link) |
| `0x16dd7c` | Interior melee HZV tap before register restoration |
| `0x16dc6c` | Melee HZV entry, monster association |
| `0x178660` | Shot HZV calculation, copied after return |
| `0x0a2664` | Poison tick: reads pending `work+0x5d66` after return |
| `0x0aac54` | Blast detonation: reads the blast table s16 +0xc at entry |
| `0x09978c` | Ride damage (finisher inferred) inside monster update: r4 amount, `[sp+60]` address of the work pointer |

The numbers here are Damage Numbers' hook kinds, not viewport indexes. Typical nesting is collision 0, melee 6/tap 5, final damage 1. All five hit handlers are reached from the collision function, so its scope covers those routes. Status events bypass it. Join final damage to the closest matching collision/monster scope, then pop only the returning scope. The viewport hook (kind 3) and camera tap (kind 4) are a separate route. The Forge skill owns the assembly/TLS lifetime procedure.

## Interpret outcome and owner

Exclude healing type 0x1d and nonpositive contributions. Keep physical hitzone distinct from damage weighting.
In core/src/lib.rs, tint gives gray to bounce or poison first. Blast and Status use the weak color.
Other events need a physical hitzone of at least 45 for weak color. Unknown −1 stays ordinary.
Native critical 1 is negative and 2 positive. Neither changes this threshold.
At tap 5 select low d11 for r0 = 1 or low d10 for zero. Require the same monster in scopes 0 and 6.
On shot return require matching hit and monster plus bit 0 at hit +0x30.
Multiply the float at the pointer saved from stack +4 by 100. Both routes truncate finite values in 0..32767.

Read primary, subtype and secondary at hit +0x10, +0x6d and +0x6e.
Follow core/src/capture.rs::attack_owner and core/src/lib.rs::source_outcome through src/runtime.rs.
Primary 0 or 3 uses the owner at hit +0xc. Other sources use +0x70.
An identified owner permits Attack for primary 0 or 3, triples (2,1,0), (2,4,3), (2,8,3) and kinsect (6,1,0).
Only local hunter or local Palico attacks display. A remote capture need not be visible.
Subtype 2 with primary 1 or primary 2 secondary 1 gives Monster. Triple (2,8,0) requires a known owner for Object.
Primary 2 secondary 2 requires Stage. Follow shell +0x136c then +0xc. Require owner +0xc masked by 7 in 1..2 and +0x1052 equal to 9.
Unknown source byte 255 and generic Tick do not display. Status 4, Poison 6 and Blast 7 have independent paths.
For these three read work through monster +0x1428, require 0x378 readable bytes and position at work +0x40.
At the ride tap [sp+60] holds the address of the work pointer. Subtract 0x1428 for the monster.
The mount-finisher label is inferred. Capture r4 before the displaced loads.

Local hunter identity uses session+0x30 and the four-player table from [Input and actions](../../mhgu-understanding/references/input-and-actions.md). Native kind 0/3 ownership first compares hunter identities. A companion's work entry/master index distinguishes local from remote Palico. Missing objects/unsupported tags remain unknown. Display consumers compare copied identity values and never dereference them later.

Bounce requires local hunter melee tags 0 and 1, one active attack of two, and zero resolved, hit and attack effects.
Match player, +0x2522 attack counter, attack pointer, flags and critical. Consume the association once.
Feedback hzv 1 marks a match and damage carries the old serial. Require age under 0.1 seconds.
Match epoch, serial, target and mailbox index. Reset the display epoch on player or camera context changes.

Current fixed capacities are 64 capture scopes, 16 producer mailboxes×256 records, 256 pending events, 128 visible numbers, 512 recent identities. Pool exhaustion/overflow is bounded; queued data remains independent of thread-local object teardown. These are implementation limits, not native game counts.

## Presentation and validation limits

Damage Numbers' styles, colors, placement and test coverage are that mod's contract: `mods/damage-numbers/DEVELOPMENT.md`. Host and ARM fixtures prove neither a live reporter's camera nor GPU output. To reproduce a placement report, compare a stationary hit with a stationary camera at 1.0x and 1.25x, then rotate the camera, with video, a fresh log and matched loader, plugin and asset hashes.

## Placing numbers from a camera

Damage Numbers accepts only `uQuestCamera`: with `uVillageCamera` accepted (r46, MHGURecomp), village samples reached the mod but lagged the view (user report), cause unknown.

Calling the native projection main+`0x18a48` from `forge_onUpdate` instead of capturing in the viewport scope was measured and rejected: 6 of 64 hits within 2 px, median 7.2 px, max 102.4 px, growing with camera motion (`work/damage-numbers/projection-call/RESEARCH.md`).

On Switch and the emulators use the applied visible size, not Forge's ImGui DisplaySize. MHGU can present a smaller crop of an unchanged swapchain (handheld mode), so DisplaySize can be larger than the visible picture. For example, it can say 1920x1080 while only 1280x720 is visible; the live sizes were never measured. Read sFestaRender (exact-type ID `0x300a6cd8`) inherited mDisplaySize at +0xb8/+0xbc each frame; +0xb0/+0xb4 are requested values that may still be pending.

Native main+`0xbc0874` calls SetCrop main+`0x86a24c` and then updates that pair. The user reported the handheld case fixed on Switch and Android (build and hashes not stated; Damage Numbers `EVIDENCE.json`).

On MHGURecomp those words hold the internal render size while ImGui draws over the whole window, so use Forge's display size there (Damage Numbers detects Recomp by the zero `CmdBuffer.Data` after NewFrame; [Runtimes](runtimes.md#imgui-on-each-host)).

The native rectangle must be origin-aligned and positive. When its shape is within 2% of the display's, the display is the view.

Otherwise the projection decides. `[5]/[0]` (the picture's shape) must match the viewport (bars around the picture, as gu-native draws) or the display (a window resized after the 3D picture was made). The view is then the largest centered rectangle of that shape; anything else is rejected. Native width/height can differ from display under resolution scaling.

Requiring equal dimensions incorrectly rejects valid scaling. Conversely, a same-aspect offscreen view can pass this guard, so it does not prove presentation-target ownership.

Represent a failed or non-finite impact capture as an unavailable position while retaining scope/return-chain integrity. A genuine captured `(0,0,0)` remains valid. A missing position or a missing, stale or invalid camera uses the display center with ordinary animation and overlap. A position a usable camera clips, including behind the camera, is skipped for that frame only and reappears at its world position if the camera turns to it; never move it to the center. Invalid display dimensions still suppress drawing. Do not replace a failed read with world origin.

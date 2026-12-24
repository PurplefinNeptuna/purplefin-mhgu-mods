# Input, session and quest recipes

Paths start at the indicated mod root. These branches describe the checked source.
Use the same inputs on both sides of each hook when testing a port.

## Lock-on Target

### Replace only the local tap path

Worked example: [hooks.md](../../../../mods/lock-on-target/docs/worked/hooks.md).

In `lock-on-target/src/lib.rs::tap_logic`, match the local hunter before reading buttons.
A foreign hunter falls through without inheriting local state. A change of local hunter resets LOCK_OFF.
Resolve the camera through the GOT cell and its contents. If the camera gate fails, reset the toggle and call the original.
Pass held and pressed masks separately to `core/src/lib.rs::step`. A held button is not a new edge.
LongHold calls the request setter and clears the tap timer. Raise requires the camera follow check.
Replay the tail check even when no new request fires. It can clear the hold request.
The independent reticle detour returns zero. It skips its original and therefore needs the exact entry bytes.
Both entries require exact bytes. The tap detour at main+0x27e970 requests a trampoline for pass-through.
The reticle entry at main+0x190d4 uses a null original. Check both installed branches but only one trampoline.
Keep the disabled snapshots alive on success. Dropping one can restore its target.
See `src/hooks.rs::plant` and `core/src/install.rs::rollback` for ownership and rollback checks.

Use the hunter at sFestaUnit +0x58. Held and newly pressed are halfwords at +0x13f4 and +0x13f8.
Use the target mask from 0x65f8ec and the configured aim mask from 0x65f93c.
A held target button past 18 frames at +0x1450 takes precedence over a tap. Reject NaN and negative hold times.
Set request 6, clear +0x145c and turn the lock on. Otherwise a press toggles the lock.
Raise request 0 only while locked, outside aim and with a follow target.
Call 0x285ea0 to set requests. When 0x5584a0 returns 1, use 0x285ec4 to clear request 6.
Read both GOT indirections. Camera uses 0x1838d90 and the tail argument uses 0x1838da8 pointing to cell 0x18991a0.
The camera gate 0x18e50 must equal one. Follow 0x18ffc need only be nonzero.
To avoid FP register traffic, longer_than_18 compares signed bits above 0x41900000 and unsigned bits at most 0x7f800000.
This preserves the open boundary at 18.0 and accepts positive infinity. Aiming pauses follow without disabling the toggle.
Forcing the native countdown can add request 24. See [native conditions](../../mhgu-understanding/references/input-and-actions.md#target-camera-tap).

## Modern Weapon Controls

### Bind an input sample to its consumer

Worked example: [weapon-controls.md](../../../../mods/modern-weapon-controls/docs/worked/weapon-controls.md).

In `modern-weapon-controls/src/runtime.rs`, follow the local player from preprocessing into the classifier.
`core/src/binding.rs::FrameBinding` distinguishes consumption of a frame from consumption of a shot.
Keep remote updates from clearing the local binding. Trace the command buffer and timers as well as the pad bits.
before_classifier skips unbound frames and Prowlers. Restore the pre-selector Art 1 bit before setting the requested Art.
Clearing the bit unconditionally would erase a pending request from an earlier frame.
Preserve pending native requests when substituting a new press.
In `core/src/install.rs`, window_matches takes a chaining flag. Only an always-forwarding entry may accept another Forge pair.
Verify the trampoline against the words found on entry. On rollback, may_restore rejects a word owned by another writer.
Verify index ownership at 0x276284 via GOT 0x1838bb4 and 0x3f8398. The caller at 0x27c2c8 uses 0x1838d80 for players.
Do not read the index from settings. Trace dispatcher 0x2a79cc through the shared classifier to virtual slot +0x22c.
Previous presses +0x13fa and +0x1408 are already logical. Remapping them twice loses history.
For chainable sites src/hooks.rs checks only the first live branch word. A changed destination can escape detection.
For exact sites it also checks the destination. A detected change disables remapping until restart.

Read the native cells before trusting cached Forge pointers. In core/src/context.rs the local index at session +0x30 must be 0..3.
Use sPlayer +0x1c + 4 times that index. Check sUserInfo +0x446c equals 2 and +0x446e equals zero.
Exclude modes 4..7 and 9. Equipment at player +0x13c4 supplies ID +0x4d4. IDs outside 0..15 and ID 5 fail.
Prowler 15 skips Arts. Block X, A, B and ZR already held across entry until release.
Mirror +0x13f4/6/8 into the low halves at +0x13fc, +0x1400 and +0x1404. Preserve upper bits.
Restore +0x13fa and +0x1408 on deactivation. Closed chat temporarily masks 0x800 at pad +0x6ba4.
Leave the menu view +0x6bfc alone. Follow quest vtable +0xc0 through 0x6787dc to the call at 0x678800.
Three forwarding entries permit chains. Keep the getter and eligibility exact. Budget five 16-byte trampolines.

### Keep a deferred reload distinct from an empty shot

Worked example: [bowgun-reload.md](../../../../mods/modern-weapon-controls/docs/worked/bowgun-reload.md).

`core/src/bowgun.rs` associates press state with the player, equipment and ammo slot.
Invalidate stale state when that identity changes. Check whether the magazine was already empty when the press began.
A shot that just consumed the last round is a different transition.
Use the classified buffer to recognize a committed chord. Retain the deferred action across updates while native processing waits.
Reject a duplicate active dry shot. Compare Exec fields without padding. Take the first matching reload, subject to vetoes.
Require a fresh A press held now and absent previously. Track buffer 0x200001 and the classified commit before conversion.
In BowgunPress::classified, bit 2 set with bit 0 clear commits. Otherwise bits 0 and 21 must both remain set.
One committed frame is available before begin resets the press. Distinguish that from evaluator cache lifetime.
Check table +0x24a8 indirect, length +8, capacity +12 and array +20. Refuse length above capacity.
Validate 28-byte table, 24-byte command and 128-byte resource against vtables 0x1747b04, 0x1747acc and 0x1747f78.
The resource pointer is command +8. Read frame floats at +12, +16 and +20. The 48-byte player cache starts at +0x24b0.
Only kinds masked with 0xfff in {8, 9, 0xc, 0x11, 0x12, 0x15, 0x16, 0x18} qualify.
Action 0x10 number 4 needs args[0] of 4 or 20. Refill numbers 1..3 require 5 or 21.
Continue scanning after selection. Any eligible incompatible X action vetoes even an earlier match.
At 0x2ad574 passing 1 skips the +0x25c action check. Keep equipment and ammo checks.
The runtime probe compares 24 full tables but dispatches ordered subsets with fixture services. It cannot establish animation behavior.
The ammo slot must be below 50. Require capacity, positive reserve and 1..65536 item entries of stride 0x38.
drawn_bowgun checks 0x3360 readable bytes even for HBG, whose DTI size is 0x3350.
Reject empty tables or more than 48 rows. Check active byte +4 and finite timing values in signed 16-bit range.
Inspect X under temporary flags at +0x1424. Clear bits 4 and 20, set 5 and 21 and the inspected bit.
For HBG also clear 10 and 17 and set 22 and 24. Restore flags after probing.
For type 0x10 actions 1..3 with kind bit 0x8000, skip candidates unless args[3] equals 16.
Then require capability (player, 1). Unflagged rows use the ordinary predicate.
Check start, end and precondition. Eligible special X flags 18 or 23, plus HBG 22 or 24, can veto.
Replace the entire Exec. Deferred replay uses player, table, both active rows and copies, and the source cache byte.
It rechecks the ordinary predicate without repeating the fresh ammo test. The dry shot can now be ineligible.
Cancel only a matching source byte.
Check cancellation and the next eligible update in `src/runtime.rs`. Testing only the press frame misses a delayed action.

## Multiplayer Roaming

### Separate destination changes from real exits

Worked example: [multiplayer-roaming.md](../../../../mods/online-roaming/docs/worked/multiplayer-roaming.md).

In `online-roaming/src/lib.rs`, destination_menu identifies the caller while the original menu update runs.
A leave operation alone cannot distinguish a trip from a disconnect.
In leave, require an online session and an idle UI. Walking exits use exit_id and exit_keeps_session.
Other travel uses keeps_session with the operation, menu group and travel code.
For retained trips remember the lobby, write LEAVE_DONE and return zero. Preserve the native path for real exits.
Remember the departing lobby before travel_decode needs it. The current village cannot identify which lobby to return to.
Check both network_send and state_receive when changing location reporting.
Treat appearance data and member routing as separate inputs. Trace data_received through player_update before diagnosing visibility.
name_tags calls the original first. Additional tags require an online session, a settled mode and a matching area and subarea.
Preserve the original return value even when drawing extra tags.

Leave checks UI +0x58 for zero and stores 3 at +0x54. Menu op 14 accepts groups 0..3 and 6.
Without the menu, op 15 accepts codes 5..16. Code zero identifies walking. Exit 5 returns to native op 14.
Read sVillage +0x2e0 only with the walking request. Without a village pointer, forward the original operation.
Exit 5 selects a session-dependent map via state 9. Do not classify it as another fixed village destination.
Trace the [native exit tables](../../mhgu-understanding/references/multiplayer-findings.md) before extending the exception.
Correct Hub codes 1/4 versus Pub 17/20. Decode both class +0x1e8 and area +0x1ec.
Consume the saved disconnect destination once after confirmation offline. A fade can already report area 255.

In core/src/lib.rs encode 0x4f, subarea and area in the high three bytes. Areas above 7 or subareas above 15 produce zero.
OR into message +0xc for member state. Capture before native receive. Only four sender slots exist.
In src/peers.rs require own state 2 and identical nonzero places off the main floor.
Set route bit 19. End the meeting even on a joint move. Leave state 1 routing to native code.
Require an empty slot, presence, readiness and FRESH to create. Data storage sets FRESH without a meeting ID.
Unshared updates clear it. SEND_DATA coalesces meetings into one broadcast request. Neither flag proves delivery.
Hash six bytes from each of seven slots at +0x1c stride 0x2c, then +0x4d4..503 and +0x508..50b.
Remove changed units and defer recreation until slots clear. Retry otomo creation only on a new handshake after an attempt.
Every 60 waiting updates clear +0x272f on both units. Once +0x272d enables, wait for the local unit.
Synthesize arrival once with remote position, low 16 angle bits and local area in the high half.
Name tags use modes 1, 7 or 27. Exclude areas 0 and 7 at subarea 0 or 1.
Install two exact jumps before ten entries. Only eight entries chain. Check rollback separately if installation fails.
Keep the walking jump's cmp after changing r6 to zero. Resume at 0x6bdd80 with flags intact.
At 0x6db868 skip the prompt by going straight to 0x6db8a4. Neither jump has a trampoline.
Trace the branch at 0x5c74ac into name_tags at 0x5c74b0. The load log follows successful installation.
Require separate evidence for detour execution and visible tags. A branch reference alone cannot settle either.
Read message attributes before native receive and store the tag afterward. PUBLISHED_PLACE is set before send returns.
FRESH is only a hunter check. An otomo has its own readiness check and no independent appearance hash.
In src/peers.rs a missing singleton, unsettled mode or unknown place can defer cleanup. Check these before blaming the network.

## Shared Urgent Quests

### Narrow an exception to the clear handler

Worked example: [hooks.md](../../../../mods/shared-urgent-quests/docs/worked/hooks.md).

`shared-urgent-quests/core/src/lib.rs` pairs each gate with its own return address.
In `src/lib.rs::gated`, first obtain the native result. Preserve an allowed result and a call from any unrelated caller.
For a blocked call from the clear handler, read the quest ID from that same live quest object.
Use the game's availability test on that ID. Only an available quest qualifies for the exception.
If rollback leaves a branch without a published trampoline, read the gate's flag bit and return that result unchanged.
The urgent and permit hooks install independently. A failed gate stays host-only without deciding the other gate's result.
The ARM entry passes LR in r1 with a tail branch. A normal BL would overwrite the caller identity.
Match main base plus the call offset plus four bytes. Urgent uses 0x388da4 and permit uses 0x388dbc.
Keep the permit call from 0x173110 unchanged. That caller uses the bit for a player-count table.
The leaf entries at 0x3ae75c and 0x3ae768 read byte +0xb9 bit 4 and byte +0xba bit 3 respectively.
Either can chain a prior Forge pair. Check its displaced words against the snapshot before publishing the trampoline.
The rollback fallback reads the bit directly. It cannot replay another detour's behavior.

Read sQuest+0xe0. Require exactly 1 from 0x54af8c with category 0xff and null menu context.
Do not depend on an open counter's offered list. Native request gate D still runs downstream.
One pending ID per gate is exchanged with zero on update. Another grant can overwrite it before logging.
That log proves a gate decision only. Check the later completion write or save for actual credit.
For Definitive Edition check module/apex_dev.h and module/quest.c in the matching source tag.
Subtract 2,000,000 only to identify the source permit in that code. The plugin passes the full live ID.
Permit lines 1..18 at levels 12, 14 and 16 give 54 candidate IDs. Check installation separately.
quest_unlocked_c writes the source clear result via regs[R1]. Returning 1 means handled, even when that byte is zero.
Check both handler call sites as well as the leaf entries. A patch at 0x388d40 alone does not replace those calls.

## Village Quests in Hub

### Scope the area override to native calls

Worked example: [hooks.md](../../../../mods/village-quests-in-hub/docs/worked/hooks.md).

In `village-quests-in-hub/src/lib.rs`, page_pressed uses the configured shoulder mapping and pressed bits.
counter_update checks the counter state, location and selector before requesting a reload.
Pass the selector's completion state to reload_due. A stale list can refresh without a button press.
Toggle the persistent mode only on a press. Reload the selector and reset the counter state for native reconstruction.
`as_village` saves the actual area byte, runs the native call and restores the byte before returning the result.
Keep the mode flag across calls. Never leave the spoofed area in session state.
Follow quest_filter and quest_lookup separately. A visible row alone does not establish that its quest resource loaded.

Use the menu pressed word +0x6bfc and masks from 0x65f8c4 and 0x65f914 at Hub 0 or Pub 7.
Switch only in states 1 and 2. State 0 also uses the area override for layout.
After update, add glyph 5 or swapped 129 with the opposite list's label from Hunter's Notes entries 33/34.
Four occupied extra slots block the prompt. Remove on state exit or after more than ten updates without renewal.

On the job thread replace the counter type instead of writing the session. Mark a Village filter pass stale.
Only an automatic refresh waits for list state 2 before starting. A press bypasses that check.
After 5,000 one-millisecond sleeps, even a failed final check proceeds to rebuild and clear stale.
Reset state and substate together. Distinguish this timeout from successful completion.
Avoid the patched fill 0x3bb318 and rebuild entry 0x3ba8fc. Cover both event lists and the regular loop.
For the loop, save the address and old byte at 0x3babf4. Restore at 0x3babd8 without changing flags.
Point the store at scratch when idle. The empty-list return precedes the flip.
For IPS32 subtract 0x100 from record offsets. Check overlapping bytes even when a record begins before the site.
The regular loop 0x3bab28..0x3babbc reaches the tap before resuming at 0x3babe0.
Event fills at 0x3bc234 and 0x3bc458 need their own wrappers. A rebuild-only override misses both.

For IDs through 999,999 check groups 0, 3 and 10 using 0x54af8c with category 0xff.
If the low byte is zero, only a match among 51 variants at 0x162cde4 stride eight can pass.
Require script 0x3b2174 to return low byte 1. Gate listed Hub results in either mode and missing requests.
On a native miss accept only IDs 1..9,999,999 for seven-digit paths. Refuse concurrent request access.
Require selector +0x30 equal to 2. Decode allocation bytes at 0x3b7d58 and count at 0x3b7e70.
Take the smaller of bytes divided by four and count. Unknown opcodes disable appends.
Stock capacity is 864, Definitive Edition 3.1.0 uses 1,024. Full lists skip the request.
The local 6.1.0-pre.2 IPS has 0xe3a01b05 and 0xe3500c05, giving 5,120 bytes and 1,280 slots.
Do not assume the 255-entry star board limit equals the resource list capacity.
Create asynchronously through resource vtable +0x30 mode 2. Publish the pointer before advancing count, then retry lookup.
The 16-entry request ring updates matching IDs or evicts the oldest insertion. Recheck positive slots against count and pointer.
A zero resource suppresses retries across rebuilds until eviction. A successful append can still return a null lookup.

For supply delivery track the last town outside the temporary override. Require Hub or Pub and group 0 or 10 modulo one million.
Scan 40 slots for Map ID 0x6b3. Count occupied slots, not quantities. Leave zero unchanged.
Fill empty slots from the end toward four Maps. Set quantity one and the in-box bit. A full box can fall short.
Check deliveries at 0x3ace14 against loc/arc/quest type 0x54539aee. Each item row is four bytes starting at +8.
For the prompt check HN_HunternoteMsg entries 33 and 34 in each language before copying labels.

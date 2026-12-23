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

### Keep a deferred reload distinct from an empty shot

Worked example: [bowgun-reload.md](../../../../mods/modern-weapon-controls/docs/worked/bowgun-reload.md).

`core/src/bowgun.rs` associates press state with the player, equipment and ammo slot.
Invalidate stale state when that identity changes. Check whether the magazine was already empty when the press began.
A shot that just consumed the last round is a different transition.
Use the classified buffer to recognize a committed chord. Retain the deferred action across updates while native processing waits.
In evaluate, validate the command table and row identity before substituting. Ambiguous rows keep the native path.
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

## Shared Urgent Quests

### Narrow an exception to the clear handler

Worked example: [hooks.md](../../../../mods/shared-urgent-quests/docs/worked/hooks.md).

`shared-urgent-quests/core/src/lib.rs` pairs each gate with its own return address.
In `src/lib.rs::gated`, first obtain the native result. Preserve an allowed result and a call from any unrelated caller.
For a blocked call from the clear handler, read the quest ID from that same live quest object.
Use the game's availability test on that ID. Only an available quest qualifies for the exception.
If rollback leaves a branch without a published trampoline, read the gate's flag bit and return that result unchanged.
The urgent and permit hooks install independently. A failed gate stays host-only without deciding the other gate's result.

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

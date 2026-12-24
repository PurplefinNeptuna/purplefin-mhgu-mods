# Skin Loader implementation recipes

All paths start at `mods/skin-loader/`. Follow the resource from selection through request, load and attachment.
The current menu selection can change while a request is in flight.
For exact paths, offsets, limits and fallback behavior, use [catalog, attachment, saves and peers](loader-implementation.md).
See [equipment, voices, client calls and rendering](loader-extensions.md) for the remaining paths.

## Hunter armor and inner wear

Worked example: [skin-loader.md](../../../../mods/skin-loader/docs/worked/skin-loader.md).

In `core/src/game.rs`, part_skin resolves the wearer and look. wanted_skin filters out looks that show armor.
armor_model distinguishes the real model, the empty slot's inner wear and a part being supplied by the skin.
Apply the same decision to requested_model. Empty equipment can still make a model request.
At attach, inspect the archive that actually completed. Read its path, derive the skin hash and look up TYPE_MODEL.
Return NotSkin for an unrelated archive and Missing for a recognized archive without a model.
Use the game's setters. Check the still mask before attaching moving resources.
Clear absent physics inputs. A missing helm display keeps its previous reference. Each part uses its own collision data.

## Save conversion, notices and peer sync

Worked example: [skin-loader-save.md](../../../../mods/skin-loader/docs/worked/skin-loader-save.md).

In `src/saved.rs`, derive the stamp from the inputs and check it before converting.
Invalidate the old stamp before replacing parts. Write the manifest and stamp last, then check the savedata commit.
An interrupted copy without a matching stamp is eligible for another conversion.
Defer work while the game owns the save. clean_up lists 16 obsolete copies at a time.
It repeats within the same call until a short batch or no successful deletions. A failed batch can leave stale folders.
It requests one commit after deletions but ignores that return value. A deletion count cannot prove persistence.
Use `src/notice.rs` for the font selection and separate converted and skipped entries.

In `src/sync.rs::receive_chat`, parse the line before deciding whether to consume it.
Forward ordinary chat through the trampoline. Consume recognized control lines even when the sender is ignored.
Record only valid remote members. The ANSWERED bit prevents a response loop for repeat announcements.
Compare update_own_tag with line_ids and record when changing the encoding. Local catalog positions are not peer identities.

## Weapon pieces and carry state

Worked example: [skin-loader-weapons.md](../../../../mods/skin-loader/docs/worked/skin-loader-weapons.md).

In `core/src/weapon_wear.rs`, resolve the equipped type and check the selected skin's supported types.
At attach, strip the archive prefix and check the weapon folder before hashing the internal model path.
Ordinary slots 7 and 8 share an archive. Continue the first hash with `_1` for the second piece.
A glaive kinsect uses its own `w05` archive and model on slot 8. It bypasses the carry write.
A missing first model is an error. A missing second model clears the setter and returns Hidden.
Read the base carry type for this archive ID and equipped type when available.
In `src/hide_weapon.rs`, distinguish in_hand from sheathed using the live attachment.
Follow apply_parts and update to see how native visibility changes interact with the skin.

## Palico and Prowler parts

Worked example: [skin-loader-palicoes.md](../../../../mods/skin-loader/docs/worked/skin-loader-palicoes.md).

`src/palico_hooks.rs::request_part` passes the unit, slot and original number to the selection path.
In `core/src/palico.rs`, distinguish local wearer from peer before choosing a part.
requested_number preserves the native number without a selection. A skin request adds its index to VIRTUAL_MODEL.
At attach, map the game slot through SLOTS and read the archive from request slot plus 16.
Require the Palico folder and a model. Weapon attachment ends after the model setter.
For head and body, use the matching display field and cloth lookup. Avoid the hunter collision path.

## Voices and action transitions

Worked example: [skin-loader-voices.md](../../../../mods/skin-loader/docs/worked/skin-loader-voices.md).

`core/src/voice_set.rs` separates the sound name and variant. Resolve requests in the selected bank.
In `src/voice_sets.rs::route`, require a ready set, a tracked hunter and the owner's actual voice bank.
Check the low 16 bits of the slot request in the replacement set. Missing requests keep the original bank.
Acquire a reference to the replacement, write the slot, then release the old reference.
The function returns the original table even after a swap. Check the slot to verify the new binding.
For item speech, `core/src/voice_trigger.rs::item_started` compares the previous and current category and action number.
Require a valid item action and exclude the follow-up. Polling a sustained action would repeat the line.

## Plugin overrides, preloads and accelerated swaps

Worked example: [skin-loader-plugin-api.md](../../../../mods/skin-loader/docs/worked/skin-loader-plugin-api.md).

`src/plugin_api.rs::set_override` checks the kind's live hooks, slot and skin compatibility.
The zero-based override arrays in `src/overrides.rs` cover 2 hunter, 15 weapon and 6 Palico slots.
Invalid slots reject writes and read as SKIN_OWN. An accepted repeat returns true without scheduling another reload.
Changed selections request reapplication and peer sync. Keep the player's own choice separate.

In `src/preload.rs`, require the checked game base before touching the manager.
The first hold starts the request. Drop partial resources on refusal. A successful request still needs a readiness check.
Balance successful holds with releases. The byte counter refuses hold 256 to prevent wraparound.
`src/fast_swap.rs::steps` snapshots part states around the original call. Use the transition rules in `core/src/plugin_api.rs`.
Ordinary swaps allow 8 extra calls per update and seamless swaps allow 16.
At the bound, log and continue next update so a stalled transition cannot monopolize the game thread.
A stall can also reach finish. Verify idle parts and update state 2. Check movement separately in `src/move_pass.rs`.

## Color correction and shaded materials

Worked example: [skin-loader-color.md](../../../../mods/skin-loader/docs/worked/skin-loader-color.md).

In `src/area_color/nvn.rs`, track program, texture and material binding by command buffer.
swap_in_gain requires a known skin texture, the Base Color program and a valid previous uniform address.
The gain path also serves shaded textures when KEEP_COLORS is off. That flag alone cannot identify an unlit draw.
Save the full address and size. Update and bind the gain buffer before selecting a shaded program.
In draw_elements_base, restore the old material after drawing so the following object does not inherit skin lighting.
Use `core/src/light.rs::skin_gain` for the color transform, overlays and bloom.
Treat a valid render binding and a visually calibrated result as separate checks.

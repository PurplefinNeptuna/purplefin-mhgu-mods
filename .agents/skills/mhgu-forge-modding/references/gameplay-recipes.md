# Gameplay recipes from shipped mods

## Target camera tap (Lock-on Target)

Use [the local tap recipe](input-and-session-recipes.md#replace-only-the-local-tap-path) for the two replacing hooks.
The lock follows the game's camera gate and pauses during weapon aim. The reticle has a separate predicate.

Forcing expiry every frame can also raise bit 24. Its role in the reported aiming issue remains unproven.
The [native timer](../../mhgu-understanding/references/input-and-actions.md#target-camera-tap) tests opposite conditions for expiry and a second press.
The earlier Lock-on Target V1 cheat writes 5.0 through `[main+0x2126f48]` then +0x58 when `[main+0x184ddc8]` is nonzero.
A repeated timer write depends on cadence. Refreshing it before every decrement prevents normal expiry.

The target crosshair's zoom-in animation replaying while locked looks like a twitch. The reticle draw is `0x61ecc0`, called only from `0x61e95c` (input-and-actions.md, Target camera tap). Its panel class is unconfirmed: lead `cUIOCPanelTargetCamera` (DTI size 0x58, vtable `0x177a4d0`), which does not hold `0x61e95c`'s caller `0x61e20c`.

## Remapping weapon input (Modern Weapon Controls)

Current hooks observe modifier preprocessing `0x27e774`, shared classification `0x27ca28`, closed quest-menu chat `0x678894`, general getter `0x285e2c`, and eligibility `0x2ecefc`. Physical ZR becomes native weapon R, physical R supplies sheathed sprint in the scoped local getter, Y retains sheathe/Valor, and ZL+new X/A/B selects Art 64/65/66 in that priority.

Consume Art inputs even if the Art is unavailable. Preserve pending native requests and the Art words +0x143c/+0x1440, which survive the normal 0x28-byte clear. Prevent the legacy R+A+B path from creating a new Art request while preserving an existing Art 1 latch. Combination buffer/timer+0x1444/+0x1448 and R timer/state +0x144c/+0x1454 need owned transition cleanup.

General command flag 0 is shared with drawn states, so changing it globally breaks weapon modifiers. Nonlocal players pass through without clearing local history. Village input must not reuse quest snapshots. Open menus/camera remain native. Quest-menu outer state 1 is the closed-menu chat context; outer 2 is open, inner 0 root and inner 1 submenu. Suppress only the closed combat ZR chat path.

## Empty-magazine reload (Modern Weapon Controls)

The maintained conversion requires an original-accepted empty-shot row, drawn local bowgun, fresh buffered logical A edge, empty magazine at the press, reloadable reserve, matching active native reload row/frame window, and no competing eligible X action. Replace the complete local Exec, retaining native evaluation/buffering, animation, refill, and timing. Restore temporary X flag views immediately. Holds through the last shot do not create a fresh conversion.

For flagged postcondition 16, test capability with (player, 1). Native dispatch still checks (player, 0), including current action restrictions.
See [deferred reload](input-and-session-recipes.md#keep-a-deferred-reload-distinct-from-an-empty-shot) for the distinct replay path.

Reject duplicate active dry shots. Take the first compatible reload. A competing eligible special X action vetoes substitution.
Cancel owned latches on menu, settings or sheathing transitions.

Forge's singleton map is built once before `sApp_run`, so objects constructed later are missing from it; check the native cells instead.

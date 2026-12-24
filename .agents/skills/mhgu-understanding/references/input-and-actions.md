# Input representations and native actions

Offsets are for Switch 1.4.0.

## Keep representations separate

| View | Verified masks / fields |
| --- | --- |
| Combat conversion (`0x3de4b0`, table `0x162aa24`) | X 0x20, R 0x40, B 0x80, A 0x100, ZL 0x200, ZR 0x800, Y 0x10 |
| Menu JoyData | R 0x200, ZR 0x800 |
| Npad | Physical buttons; never the combat or menu masks |
| sFestaPad cell `0x188c670` | Gameplay held/previous/pressed/released +0x6b9c/+0x6ba0/+0x6ba4/+0x6ba8 |
| Same pad, menu view | Held/previous/pressed +0x6bf4/+0x6bf8/+0x6bfc (pressed = held & ~previous, `0x3de0d4`), repeat +0x6c34; menus that repeat a held D-pad read `pressed | (repeat & 0xf0)` (`0x54c168`..`0x54c178`) |
| Menu bits (table `0x162aa24`, 25 {output, menu bit} pairs read by `0x3de4b0`) | Select 0x1, L3 0x2, R3 0x4, Start 0x8, D-pad 0x10..0x80, L 0x100, R 0x200, ZL 0x400, ZR 0x800, X 0x1000, A 0x2000, B 0x4000, Y 0x8000, sticks from 0x20000. L/R/ZL/ZR depend on `sUserInfo+0x446e` (`0x65f8ec`); `0x65f8c4`/`0x65f914` return the page-left/right buttons (L/R, or ZL/ZR when swapped) |

Where those views come from: `sFestaPad::move` `0x3ddf1c` (object vtable `0x1754954` slot 0x1c) calls `sPad::move` `0xbaade4`. It is that function's only caller (`bl` at `0x3ddf24`). It then builds the gameplay view +0x6b98 and the menu view +0x6bf0 with `0x3de064`. That reads the selected `sPad::Pad` record's `On` (record +0x190; pad 0 at +0x1d0) and derives pressed and released from it.

It skips both views while `sFestaMain` (`0x2126764`) has +0x60 zero and `mPause` (+0x64) set. `sPad::Pad` (DTI, 2896 bytes; eight in `mPad` from +0x40, `Handheld` at +0x5ac0): `On`/`Old`/`Trg`/`Rel`/`Chg`/`Rep` u64 at +400..+440, `Rx`/`Ry`/`Lx`/`Ly` s32 at +448..+460, `Rz/RT` +464, `Lz/LT` +465.

sUserInfo cell `0x1897f78` supplies settings. Control byte+0x446c=2 means displayed Control Type 3, and original shoulder assignment+0x446e=0. Native R accessor `0x65f93c` returns 0x40 for assignment 0, else 0x800. Its prologue is PC-relative.

## Button names and icons

The game draws a button glyph from message table 18, `buttonName` (`resident_<lang>.arc`), joined to a label through CommonMsg 13. IDs: 4 `PAD_L`, 5 `PAD_R`, 14 `PAD_START`, 15 `PAD_SELECT`, 128 `PAD_ZL`, 129 `PAD_ZR`, 130 `ANALOG_LB`, 131 `ANALOG_RB`, 132 `ANALOG_RS`. Which glyph a right-stick click shows in game is unverified.

The icon follows the player's button config, so read it, do not assume it: the start menu's R label (`0x678214`) picks 5 or 129 through `0x65f858`, which reads the shoulder swap byte +0x446e. The guide presets choose L or ZL, R or ZR by byte +0x446c (preset flags `0x1000`/`0x2000`; other flags `0x400` X, `0x800` Y, `0x8000` START). The guide's layout and extra entries: [Button guide](guide-and-popups.md#button-guide).

## Find the local player and weapon

Read session pointer cell `0x188ca48`, then local hunter index+0x30 in range 0..3. Read sPlayer cell `0x1885b58`, then player pointer+0x1c+4*index. Never obtain that index from sUserInfo. Native helpers `0x3f8398`/`0x276278` support this chain. Validate each mapping and pointer.

Player+0x13c4 is weapon pointer; weapon ID+0x4d4 uses 0 GS, 1 SnS, 2 Hammer, 3 Lance, 4 HBG, 6 LBG, 7 LS, 8 SA, 9 GL, 10 Bow, 11 DB, 12 HH, 13 IG, 14 CB, 15 Prowler; 5 is unused. Player+0x2749 bit 0 is draw state (getter `0x2a2444`). IDs are not a contiguous 14-weapon ordinal.

The quest classes `uPlayerQuest00..15` follow the same numbers (no 05), so `uPlayerQuest15` is the Prowler (inference from the matching gap). It has its own action dispatcher (vtable slot 0x318 `0x1207e6c`, actions in `0x1208000..0x1210000`, its gather `0x120cf18` and fishing `0x120e88c`); 00..14 share `0x2cbfcc`. All share the add slots 0x360 `0x3015e0` and 0x364 `0x301784`.

The combat gate reproduces `0x3a5ed0(selector5, thirdArg1)` using byte at `*main[0x188ad90]+0x50`. States 4, 5, 6, 7, 9 block combat; 8 does not. Imported mState+0x4c is another field. Treat entry/exit transitions as state changes, including hold quarantine until release.

## Action state

Hunter +0x2506 is the action's category (u16) and +0x250a its number (u16). The previous pair is at +0x2508 and +0x250c. The code at `0x1ff094` and `0x2008ac` copies them into `mActStatus` and `mActNo` of `netPlAction` and `netPlActionLobby`, so other hunters carry them too (bytes). `0x2831e0(hunter, category, number, flags)` requests an action.

`0x283090(hunter, category, number, flags)` stores both pairs as an action starts. It runs once per start, on every console, also when the same action repeats. Its only callers are the action start `0x2ab670` and `0x28e538` (bytes; no run).

`0x282da8` runs the action through a vtable slot chosen by category, for `uPlayerQuest00`:

| Category | Slot, handler | Holds |
| --- | --- | --- |
| 1 | 0x318 `0x2cbfcc` | Common actions |
| 16 | 0x320 `0x2b8178` | Weapon actions |
| 64 | 0x32c `0x2b99d4` | Damage reactions, about 110 actions |
| 128 | 0x334 `0x2c64fc` | Pinned or held by a monster (inference: it looks for a monster nearby) |
| 256 | 0x330 `0x2c312c` | Fainted |
| 512 | 0x338 `0x2c249c` | The cat cart (0 and 1), then [quest results](motions.md#quest-results-and-category-512) |
| 2048 | 0x344 `0x2934d8` in towns, `0x2b8c98` in quests | [Gestures](motions.md#gestures) |
| 2, 4, 32, 4096, 16384 | 0x31c, 0x33c, 0x328, 0x340, 0x348 | Not named |

Standing still, all in category 1:

| Hunter | Number | Source |
| --- | --- | --- |
| In a quest, weapon drawn or sheathed | 0 | `0x2cd7a4`. It asks vtable slot 0x178, which is bit 0 of +0x2749 (`0x2a2444`): the weapon is drawn |
| `uPlayerLobby` and `uPlayerPreview` | 1000 | `0x2954a8`. Walking is 1001, requested at `0x28d910` |

The lobby's hunters are 0x2740 bytes long, so +0x2749 and later fields aren't theirs.

The motion a hunter plays is the u16 at +0x4b4: the list in bits 8 to 11, the slot in the low byte (`0x53a058`, vtable slot 0xc0 `0x27c6d4`). Motion requests and compares use list × 1000 + slot, so 5001 is slot 1 of list 5. List 0 is `lco_0` in towns and `co_0` in quests (inference: the only lists with these slots). [Motions](motions.md) lists what the other motions show and what plays them.

Standing with the weapon sheathed goes through these motions of list 0, the same in towns (`0x2954a8`) and quests (`0x2de988`):

| Motion | Is | Goes on to |
| --- | --- | --- |
| 1 | The plain idle, 199 frames | 63 (104 frames) or 66 (149) from its frame 24 on (`0x280e4c`). A female hunter gets 63, a male one 66 ([by gender](motions.md#motions-that-differ-by-gender)) |
| 63, 66 | The way into the relaxed stance, played once | 65 from 63, 67 from 66 |
| 65, 67 | The relaxed stance, feet apart, looping | Nothing. It lasts until another action, or a quest's hungry idle |

Named actions of category 64 (decompiles; each name comes from the skill the code checks):

| Number | State | Source |
| --- | --- | --- |
| 26 | Stunned | `0x2bcfd0` doubles its count with the Double Stun skill |
| 27, 28 | Drowsy | Sleep buildup at +0x28a4 starts 27; both end in 29 when the timer at +0x28a8 runs out |
| 29 | Asleep | `0x2bd294` and `0x2bd488` (27 and 28) request it. The Prowler class also requests a 29 of its own |
| 30, 31, 32, 113, 114 | Paralyzed | `0x2bd938` doubles its time at +0x28b4 with the Double Paralysis skill |

- **Fainting.** When a knockdown ends with health below 1, the game calls vtable slot 0x518, `0x2c22f0`. It zeroes the health (+0x13d6 current, +0x13da red), clears the conditions and requests category 256.
- **Faint motions.** Category 256 (`0x2c312c`) picks one by its number. Numbers 0, 1, 2 and 10 go through `0x2c3220`, 3 and 4 through `0x2c36b8` (decompiles; the poses are drawn).

  | Number | Motion, from frame | Shows | Voice |
  | --- | --- | --- | --- |
  | 0 | 1010, 0 | Staggers, then falls on the face | Clip 09, always, at frame 4 |
  | 1 | 1010, 170 | Already lies face down | None |
  | 2 | 1009, 120 | Already lies on the back | None |
  | 10 | 1015, 0 | Lands and ends on the back | Clip 00 or 01, 2 times in 8 each |
  | 3 | 1020, then 1015 | Falls through the air, then lands | As 10 |
  | 4 | 1020, then number 10 | The same | As 10 |

- **Cat cart.** The area arrival (`0x2ad6fc`, vtable slot 0x370) starts 512:0 at `0x2ada58`. The order is bytes, what each motion shows is from its drawn poses, and the tester confirmed that it is the cart.

| Action | Motion | Shows |
| --- | --- | --- |
| 512:0 (`0x2c25a0`) | 1021, looping | Carried in the cart, limp and face down. The hunter moves forward for a timer of 180, then 512:1 starts |
| 512:1 (`0x2c26b0`) | 1022 | Tumbles out onto the ground |
| | 1009 | Rolls on and ends flat on the back |
| | 1016 | Sits up, then stands |

- **Conditions.** `mPlCondition` is the u64 at +0x2840 and `mDmCondition` the u32 at +0x2850. The second holds the five blights, two bits each from bit 0. Stun, sleep and paralysis aren't in it.
- **Condition summary bits.** In a quest the low word at +0x2840 is rebuilt each update and stored at `0x29f814`. In the village the same word holds a float.
  - Stun sets 0x8, sleep 0x2 and paralysis 0x4 (run).
  - Bit 11 is stench: set while the f32 at +0x28dc is above 0 (`0x2f5508`, `0x29f36c`). The hit applier fills it from the pending s16 +0x3230 × 60 (`0x2f3298`). A run showed the stench icon.
  - Bit 22 is confusion, which reverses movement: set while the u32 at +0x28b8 is above 0 (`0x2f5478`, `0x29f65c`). The applier `0x2f4120` stores 1 there and min(pending s16 +0x3248 × 60, 2400) as f32 frames at +0x28bc (bytes). A run showed the reversed input.
  - Bit 0 is poison: the summary starts with it while the s16 at +0x288c is above 0 (`0x29ee38`). Bit 18 or 23 replaces it when vtable +0x25c answers for flag 0x10000 or 0x10000000 (`0x29ee4c`); either one doubles the drain (bytes). The game has three poison levels (the tester).
  - Poison's s16 +0x288c counts seconds. The tick `0x2a4a20` lowers it each time the f32 at +0x2890 runs out of its 60 frames. Each time the f32 damage timer at +0x2894 runs out, it drains health through `0x2f4930`, and `0x2f5170` sets the timer again (bytes).
- **Buff and bad-state fields** (bytes). A run confirmed every bit but Armorskin's Mega level, the defense songs and bit 19. A level is an s8 and a timer is f32 frames, unless stated. "High" is the word at +0x2844.

| State | Field | Summary bit | Source |
| --- | --- | --- | --- |
| Demondrug | Level +0x2800, 5 (Mega 7) | 4 | `0x301e64` |
| Armorskin | Level +0x2801, 15 (Mega 25) times a tuning value | 5 | `0x301ee8` |
| Hot Drink, Cool Drink | Timers +0x2880, +0x287c | 10, 9 | `0x2a6d84`, `0x2a6dc0` |
| Dash Juice, Psychoserum | Timers +0x2904, +0x2908 | None | `0x2a70d0`, `0x3021cc` |
| Horn attack song | Level +0x2810 (5, 10 or 15), timer +0x2814 | High 15 | `0x302024` |
| Horn defense songs | Levels +0x2811, +0x2812; timers +0x2818, +0x281c | High 16, 17 | `0x302098`, `0x30210c` |
| Water, thunder, ice, dragon | Bits 2, 4, 6, 8 of +0x2850; timers +0x28f4, +0x28f8, +0x28fc, +0x2900 | None | `0x2f331c` |
| Bleeding | Level +0x29b8, timer +0x29bc | 31 | `0x2f3d28` |
| Blast | u16 amount +0x28e0, u8 +0x28e8, timer +0x28e4 | None | `0x2f3af8`, `0x2a515c` |
| Defense down | Timer +0x28c8; a stronger kind at +0x28cc | 6, 19 | `0x2f3084` |
| Bubbles | u32 +0x2934 | 20 | `0x2ef7fc` |
| SP state | Timer +0x2b14, u8 level +0x32e9, Arts gauge tick timer +0x2b1c | High 14; the level sets high 19 to 21 | `0x2af7c0`, `0x29f664`, tick `0x29e598`; `0x278dd8` gives it to hunters near an SP Art (bytes; a run confirmed the bits and the countdown) |

- **Binds** (run). Four kinds share the Bind skill (15). The tester saw snow for 64:39, mud for 64:53, bubbles for 64:102 and perhaps bone for 64:121. Their bits are 7, 8, 21 and high 0.
- **Hunter Arts** (bytes; a run confirmed the fill). The three gauges are s16 at +0x2758 and their maximums s16 at +0x275e. `0x2a2720(hunter, s32)` adds to all three. `0x2ac4bc(hunter)` fires an Art: it empties the gauge of the slot at +0x2754, then sets that slot to 3, for none. Polling the slot misses it.
  - Other consoles fire it too (bytes). An Art's action has flag 64. `0x1ff008` sends the flags as `mActFlag`, and `0x1ff788` starts the action there with flag 64 kept. The action start `0x2ab670` then calls `0x2ac4bc`.
  - The message has the Art's level, 0 to 2 (+0x2764, set at `0x2acc90`), but neither its slot nor its ID. The slot stays 3 there. `0x1ff63c` stores the level before the action starts.
  - The ID can be worked out there (bytes, no run). The hunter data message carries the three equipped Art IDs at +0x248. `0xe1940` copies them into the other hunter's equipment. A change in the Arts menu sends the data again (`0x549xxx` to `0x22e474`).
  - Each Art has a command file, resource `0x152960(ID + 119)`, with its action's category (+0x64) and number (+0x66). IDs up to 10 use category 0x4000 and number = ID. Weapon Arts use category 16. IDs from 11 go 12 to a weapon type and 3 levels to an Art.
  - Weapon type, category, number and level name one Art each: no collisions in all 178 (RomFS). Only Switch Axe's Trance Slash (16:82) can start as another number: 91, 94, 119, 120 or 121 (`0x11a7530`). The other weapons' renumbering (vtable +0x718) reaches no Art.
  - `0x2878a0` loads the command files for the own hunter only. Another hunter's pointers at +0x24f4 stay empty.
  - Escape Runner (0x4000:4) can also fire with no action, at `0x2eb3cc` in the own command function. That path sends no action with flag 64.
  - An SP Art also sends its exact ID to the others (`0x2052b8`, read at `0x211120`).
- **Area effects** (bytes). `0x277a1c(sUnit, effect, value, source, flags)` applies an effect to every hunter in the source's area through `0x2aeea0(hunter, effect, value, source)`. Items (`0x2fafc4`) and the network receiver (`0x21c75c`) call it. So do `0x46cce0` and `0x47df3c`, which look like companion code (inference).
- **Mounting** (run, two mounts). 1:53 is the grab, 16:803 to 16:805 the stabs, 1:50 holding on, and 1:69 the topple.
- **Item use** (bytes). `0x2e04d4` is the get-item for gathering, not item use. The hunter's command function `0x2e9d54` stores a chosen item at +0x2520 (`0x2ea238`) and sets bit 4 of +0x2500.
  - The item's action comes from vtable slot 0x5b8, `0x2f80f8(hunter, &category, &number, ..., item)` in `uPlayerQuest00`.
  - It writes category 128 while held by a monster, otherwise category 1. The numbers are all below 1000:
    15, 16, 17, 70, 75, 79, 81, 82, 85, 86, 87, 88, 90, 91, 98, 103, 109, 111, 154, 156, 195, 256, 257, 270, 346, 358, 360, 380.
  - +0x2520 keeps the last item. The send code `0x8ba604` sends it only when it changes.
- **Remote hunters' actions.** On the host, another player's hunter shows action numbers from 1000 as 1000 lower: 1:1000 as 1:0, 2:1002 as 2:2. Numbers below 1000, such as 1:166 and 1:170, match (Hunter Debug log).

## Weapon move lists and attack names

Read from main and RomFS bytes. No run has confirmed the names matched this way.

- The move graph is resource type `0x4b4c2bd3`, `player\cmd\wNN\plcmd_wNN_STYLE`, in `arc/player/quest/wNN_mS.arc`.
- Styles 0 to 5 are named guild, old, airhike, bushi, kizuna, tatsujin: Guild, Striker, Aerial, Adept, Alchemy, Valor.
- List 0 holds the moves from standing with the weapon drawn. Switch Axe sword mode and Charge Blade axe mode use list 1.
- Each row names a command file. Its action number is a u16 at 510, its input type at 522 and its inputs at 528 to 552.
- An action opens its follow-up list through `0x2e9b7c` or `0x2e9c50`, as list ID 2000 + n.
- The Hunter's Notes control tables are u16 rows in main, about `0x163b100` to `0x163e000`. They hold 9 button and name
  pairs, then up to 5 combos. IDs index `HN_WeaponControlsMsg`, and `0xffff` is empty.
- To name an attack, match a Notes combo's buttons to the rows, list by list. Rows for a mode, such as Archdemon Mode,
  carry an extra condition, so start from the right one.
- A move's damage tells look-alike names apart. `player\hit\pl_weNN_hitdata` (type `0x4e2ef008`) is in
  `arc/player/quest/wNN.arc`. It has a 16-byte header with the count at +8, then 56-byte records with the motion value
  u16 at +4. The Light Bowgun has no table.
- `0x2b7240` (player, slot, hit number, kind) starts a weapon hit. The table move starter `0x2a8d10` reads the hit
  number and kind through the last pointer of its 24-byte record.
- Published motion value lists agree with these numbers. A Valor or Alchemy mix-up shows up here first.
- Hunter Art motions sit in four blocks, in the order of the weapon's Art IDs: 7001, 7051, 7101 and 7151 onward.

## Stamina

Current stamina is the f32 at hunter +0x13e0 and its cap the f32 at +0x13e4. 900 is a gauge of 150, so 6 is one point (bytes, and the community cheat codes).

- **Hungry.** The idle picks motion 2003 when the cap is 150 or lower, which is 25 points (`0x2de618`, `0x2de988`; threshold at `0x2ded60`).
- **Dash.** Common actions 308 and 350 dash with motion 53 (male) or 59 (female) and drain through `0x2a60ec`. Motion 53 plays voice request 7 at frames 4 and 30, and 59 at frame 4.
- **Empty.** At 0 a dash moves to action 293 (from 308) or 294 (from 350), unless the hunter has Endurance Runner. Those play the run, motion 52. They end when the button is released, or return to the dash.
- **Online.** `netPlAction` carries the cap (`mMaxDashVital`), not the current stamina.

After the stamina runs out the hunter gasps for air, in common action 26 (`0x2d34a8`) or 377 (`0x2de31c`). What picks one over the other is unread (bytes for the rest):

1. Motion 21, 121 frames. Only 377 plays it.
2. Motion 5, looped on the timer at +0x2528: 300 for action 26, and a value per weapon type for 377, mostly 276 to 316.
3. Motion 6, 39 frames. When it ends, stamina is set to its cap.

Both add 2 stamina a frame throughout, so the gauge passes 25 points long before the gasp ends. Motions 21 and 5 also play elsewhere, such as the hot idle ([Motions](motions.md#out-of-breath)). So the action says why a hunter pants, not the motion.

## Target camera tap

The local hunter is also reachable as `sFestaUnit` (cell `0x2126f48`) +0x58. Tap logic `0x27e970(hunter)`, 568 bytes, has one caller, `0x2a7b74` in the hunter update `0x2a79cc` (nothing branches to `0x27e974`; `0x2a7b78` reloads r0, so its result is unused).

It reads held/pressed +0x13f4/+0x13f8 (masked with `0x65f8ec()`), hold time f32 +0x1450, and a tap window f32 +0x145c in frames. A press with the window closed sets 12.0 (`movt #0x4140`). `0x53aa84(hunter, &timer, 1.0)` counts it down by frame time (`timer -= hunter[+0x1c] * step`, 1/60 s units).

It sets bits 0, 24 and 6 of the request bitset +0x1434 (`0x285ea0` set, `0x285ec4` clear, `0x285ee8` test). The window is cleared at `0x27e9f4`, `0x27ea04`, `0x27eaf0`, and every frame when `0x18e50([0x184d750])` != 1 (gate below). Bits 0 and 24 clear at `0x2a7dd8`/`0x2a7de4` when `0x2e0b10(hunter)` == 1; bit 6 in `0x27eccc`.

The byte at session +0x6f enters r6 at `0x27eaa4`. Both paths raise bit 0. They use opposite tests for bit 24.
- Press inside the open window: `0x27eae0` skips the setter at `0x27eaec` when r6 equals 1.
- Expiry without a press: `0x27eb3c` skips the setter at `0x27eb48` when r6 differs from 1.
- Long hold: `0x27e9e4` sets bit 6. The reset at `0x27ee04` calls the clear function.

Camera gates: cell `0x184d750` holds sFestaCamera (GOT slot `0x1838d90`). `0x18e50(cam)` and `0x18ffc(cam)` both require that `[cam+0x54]`, the current camera, has DTI `0x184d8b8` or derives from it. `0x18ffc` then returns `0x29a58(current)`, else 0. `0x18e50` also needs `0x29868(current)` != 0 and a non-zero `0x29a58(current)` object.

That object must pass vfunc +0x3f4 == 0, byte +0x1054 == byte +0x49 of the object in cell `0x188ca48`, and byte +0x75c0 != 0. It then returns that object's vfunc +0x3c4. So inside the tap logic, past `0x27e990`, `0x18ffc` is never 0 (read from the code, not run).

Reticle: `0x61e95c(panel)` keeps a state at panel +0x78 (0, 1, 2). In states 1 and 2 it calls the reticle draw `0x61ecc0` when `0x18e50(sFestaCamera)` == 1 and `0x190d4(sFestaCamera)` == 1. `0x190d4` returns 1 when the current camera (DTI `0x184d8b8`) has byte +0xa7c set, else 0. The calls at `0x61e9dc` and `0x61ea24` precede compares at `0x61e9e0` and `0x61ea28`.
The draw branches are at `0x61e9f0` and `0x61ea34`.

### Only large monsters are targets

The target camera takes and follows large monsters only. Small monsters are never counted or returned as its target. The user reports the same in game. Bytes:

- **Target number.** Camera +0xa6c holds the target as a 1-based number; 0 means none (`0x29868` returns it). The target getter `0x29a58(cam)` turns it into a monster.
- **Candidates come from `sEnemy` only.** With camera byte +0xa8e clear, `0x29a58` walks slots 0..9 of `sEnemy` (cell `0x1851fe0`, GOT word `0x1838bc0`) through `getMonsterInMap` `0x5ceb4`. It returns the n-th slot that is non-null and has byte +0xb5f7 == 0 (`0x29ac0` to `0x29ad4`).
- **Count.** `0x29870` counts slots with the same test. The getter returns 0 when the count is not above n−1 (`0x29a90`).
- **+0xb5f7 is the small-monster bit.** Enemy init `0x6fb14(enemy, id, …)` stores the ID word at +0xb5f0, the low byte at +0xb5f4, bits 8..11 at +0xb5f5 and bit 12 at +0xb5f7 (`ubfx r0, r7, #0xc, #0x1` at `0x6fb48`). The factory `0x4ebcc(id, …)` calls it at `0x4eca0`.
- **Small IDs set bit 12.** Small monster IDs are `0x10NN` ([Quest files](quest-files.md)). The ID table `0x1597ea4` that `0x50b64` searches lists 0x1001..0x106a beside the large IDs, and `0x4ecf8` splits bit 12 off the same way.
- **Slot writers.** `0x5d410(sEnemy, slot, enemy)` and `0x5d628` (first free slot, spawned through `0x4ebcc`) are the only indexed stores to +0x1c in `sEnemy`'s code (`0x58000..0x62000`). Both write the slot number to the enemy's +0x1428 object at +0x1b5.

Whether small monsters ever enter `sEnemy`'s slots is unread; the +0xb5f7 test excludes them either way. With byte +0xa8e set, `0x29a58` returns a stored entry at camera +0xa70 + 4×(n−1) instead, and that list's writer is unread.

## Native processing order

`0x2a79cc` copies input, preprocesses modifiers, applies Arts, checks mode/camera gates, then classifies shared/weapon commands. Player logical held/previous/pressed halfwords are +0x13f4/+0x13f6/+0x13f8; full/high-bit fields +0x13fc/+0x1400/+0x1404. Prior presses +0x13fa/+0x1408 are already logical and must not be remapped twice.

General command flag 0 is shared with drawn states.

## Quest menu states

Quest-menu vtable `0x177aeb8`. Opener `0x66fecc` sets outer state +0x38 = 2 and inner +0x48 = 0 (root); inner 1 is a submenu. Outer state 1 is the closed menu, where chat runs through slot 0xc0. A direct `b`/`bl` scan finds 104 callers of the R accessor `0x65f93c` (indirect calls and literal-mask uses excluded).

## Empty-magazine reload

HBG/LBG classifiers `0x117eb58`/`0x118c920` emit X weapon flags 5/21 and A 4/20 at player +0x1424, separate from general flags +0x1414. Selected ammo slot/magazine/capacity are bytes+0x2b80/+0x2b82/+0x2b84. Native reserve getter `0x2ffba0` handles Normal 1's special reserve and signed slot quantities; do not derive reloadability from magazine alone.

`cPlCmdExec` 32 bytes contains four u16 action/condition fields, four s32 args, three s16 frame fields and padding. `cPlCmdTbl` 28 has length +8/capacity +12/row-pointer array +20; `cPlCmd` 24 has resource +8 and frame floats+12/+16/+20. Native table/row/resource conversion is at `0x26d42c`/`0x26d018`/`0x2731b4`. The evaluator has a 48-byte acceptance cache and checks row active byte+4.

Items and objects:

| Address / object | Meaning |
| --- | --- |
| `0x2693a0` / `0x2693ac` | Magazine / capacity getters |
| `0x2ffba0` | Selected-slot reserve; Normal 1 (item 100) returns 30; ammo item types 1/4 use the signed slot count |
| `0x287fec` / `0x19b670` | Pouch-slot lookup; slot limit 50, conditional gunner slots |
| `0x194228` / `0x192530` | `sItem::getItemData` / `rItemData` lookup: count at resource +0x64, entries +0x6c, stride 0x38 |
| `0x2ecefc` | Command eligibility; weapon-button kinds read flags +0x1424 |
| `0x2e9d54`, call at `0x2ea9a8` | Evaluator: frame gating before the predicate, then the same local Exec buffers and dispatches |
| `0x117fd30` / `0x118db40` | HBG/LBG category 0x10 action 1 reload (reserve, capacity, refill, animation); refill for actions 2/3 at `0x117ff0c` / `0x118dd04` |
| `0x11801d4` / `0x118df28` | HBG/LBG category 0x10 action 4 empty shot, animation 0x13f8 |
| Vtable / size | HBG `0x174bdc4`/0x3350, LBG `0x174c694`/0x3360, sItemPouch `0x173f5f8`/0x1ac (cell `0x18584b8`), sItem `0x173f560`/0x23d8, rItemData `0x173f44c`/0x70 (cell `0x18583a8`); command row/resource vtables `0x1747acc`/`0x1747f78`; `rPlBaseCmd` 128 bytes |

The evaluator's acceptance cache is at player +0x24b0. Both bowgun vtables inherit constant-false predicates at +0x234 (`0x280010`) and +0x62c (`0x26985c`). Shared classifier `0x27ca28` queues A at player +0x1444 as 0x200001 and starts the chord timer +0x1448; holding A commits 0x200004 two updates later (a released tap can commit earlier), and only then do the weapon classifiers emit flags 4/20. Command data is XFS inside `w04_m`/`w06_m` and their twelve style archives (2,663 rows); `w04.arc` and `w06.arc` hold none.

Reload postcondition helper `0x2ad534(p,1)` checks capability while skipping only the current-action restriction.

# Hunter motions and what plays them

Offsets are for Switch 1.4.0. The action fields and how a motion is read are in [Input and actions](input-and-actions.md#action-state).

A motion is numbered list × 1000 + slot. Lists 0, 1 and 2 are the hunter's own: `co_0` to `co_2` in quests, `lco_0` to `lco_2` in towns. A town list holds fewer slots, and those this page names move the same in both (poses compared). Weapons use other list numbers. Unless marked, what starts a motion is from decompiles, and what it shows is from its drawn poses.

One motion can serve many actions. To know what a hunter looks like, read the motion. To know why, read the action.

## Motions that differ by gender

Both genders use the same motion lists. The code asks for the gender with vtable slot 0x164 (`0x268808`): byte +0x4d8 of `*(hunter + 0x13c4)`, 0 for male. A scan of the hunter code (`0x266000` to `0x300000`) for that call found these pairs. The weapon code at `0x1160000` has no such call.

| Male | Female | Is | Chosen at |
| --- | --- | --- | --- |
| 66, then 67 | 63, then 65 | The relaxed stance | `0x2956d0` in towns, `0x2deba0` in quests |
| 53 | 59 | The dash | `0x2bf888`, `0x2c3f4c`, `0x2dc778`, `0x2dd988`, `0x2dd9f4` |
| 3217 | 3218 | Frame counts of the dash, 44 and 30, so likely the town dash (inference) | `0x294254` |
| 3002 | 3003 | The walk in towns (drawn). A drunk hunter gets 3110 instead | `0x2976e0` |
| 3140 | 3141 | Sitting still (drawn), town action 1:1086. Where is open | `0x297334` |

Code that reads the byte without the call, such as the character creator's, was not checked.

## Idles with the weapon sheathed

The quest idle `0x2de988` picks a state from the area and the hunter.

| Motion | Idle | Source |
| --- | --- | --- |
| 1, then 63 to 67 | Plain, then the relaxed stance, by gender | [Action state](input-and-actions.md#action-state) |
| 21, then 5 | Hot area: bent over, panting. The same motions as the gasp after the stamina runs out | Vtable slot 0x1a8, states 1 and 2, `0x2a6b4c` |
| 2031 | Cold area: hugging the arms and shivering | Vtable slot 0x1ac, states 3 and 4, `0x2a6c68` |
| 2003 | Hungry: stamina cap at 150 or lower | [Stamina](input-and-actions.md#stamina) |

## Out of breath

| Motion | Shows | Played by |
| --- | --- | --- |
| 21 | Bends over | Hot idle, gasp 1:377, abandoned quest 512:5, drowsy 64:27 and 28 |
| 5 | Pants, hands on the knees, looping | The same, and gasp 1:26 |
| 6 | Straightens up | The gasps |

## Items

`0x2fafc4` applies a used item. Its helper `0x2fd3dc` plays the flex and `0x2fd48c` the stomach ache.

| Motion | Shows | Items, by ID |
| --- | --- | --- |
| 2007, or 2174 on a monster | The flex | 9 (Potion) to 33, 38, 39, 54, 256, 272, 273, 282, 283, 297, 303 to 305, 359 to 361, 363, 385 |
| 2008, or 2175 on a monster | Stomach ache | 295, 371, 372. 273, 297, 360 and 385 play this or the flex |
| 2002 | The end of a meal | 45 (Raw Meat), 49 (Rare Steak), 50 (Well-done Steak), 52, 53. 51 (Burnt Meat) plays this or 2008 |

The flex also plays in damage actions 64:41, 55, 104 and 123 (`0x2bf600`, `0x2c0344`), so not all of category 64 is a hit. In town it is action 1:1015 (`0x296980`), after a drink.

## Fishing

`0x2d828c` waits for a bite (1:92) and `0x2d8588` runs 1:93, 94 and 165.

| Motion | Shows |
| --- | --- |
| 2040 | Hooks the fish |
| 2041 | The catch. The item is given through `0x2e04d4` |
| 2042 | Reels in nothing (1:95, 96) |
| 2043 | The line snaps and the hunter falls (1:94, where the bait is lost, and 1:255) |
| 2044 | Not named (1:253, 254) |

## BBQ spit

Hunter +0x32d8 holds the state of the meat.

| Action | Motion | Shows |
| --- | --- | --- |
| 1:70 | 2033 | Turns the spit |
| 1:71 | 2036 | Not named |
| 1:72 | 2034 | A Well-done Steak, held up |
| 1:73 | 2035 | Rare, burnt or raw: the head hangs |

## Beds

| Action | Motion | Shows |
| --- | --- | --- |
| 1:100, town 1:1006 | 2026 | Stretches and lies down |
| 1:101, town 1:1088 | 2027, 2028 | Asleep |
| 1:102 | 2029 | Wakes |

## Quest results and category 512

`0x2c249c` picks the handler. The cat cart, numbers 0 and 1, is in [Action state](input-and-actions.md#action-state).

| Number | Motion | When |
| --- | --- | --- |
| 2, 3, 9, 10 (`0x2c28c0`) | 2007 or 2174, the flex | Quest finished (2: run; the others: inference) |
| 4 (`0x2c2af4`) | 2203, down on all fours | Quest failed (inference). Failing by a third faint doesn't play it: the hunter stays in 256:0 (run) |
| 5 (`0x2c2bb8`) | 21, then 5 | Quest abandoned (the tester) |
| 6 (`0x2c2dcc`) | 1010 | Falls on the face. When is open |
| 8 (`0x2c2f08`) | Unread | Not named |

## Gestures

Category 2048 plays the gestures of the start menu. The town handler is vtable slot 0x344 `0x2934d8`; in quests it is `0x2b8c98` with `0x2b8ebc`. The table at `0x16285ee` gives each of the 16 menu rows its number (u16, index 0 unused). The table at `0x16285b2` gives the motion. The names are from `StartMenuMsg_eng.gmd`.

| Gesture | Number | Motion | Gesture | Number | Motion |
| --- | --- | --- | --- | --- | --- |
| Wave | 1000 | 2200 | Shrug | 1008 | 2209 |
| Fist Pump | 1001 | 2202 | Point | 1009 | 2211 |
| Clap | 1002 | 2206 | Greet | 1010 | 2212 |
| Nod | 1003 | 2210 | Kick Back | 1011 | 2213, ends in 2214 |
| Bow | 1004 | 2201 | Flaunt | 1014 | 2216 |
| Lament | 1005 | 2203, ends in 2204 | Prance | 1015 | 2217 |
| Rant | 1006 | 2205 | Dance | 1019 | 2208 |
| Shadowbox | 1007 | 2207 | Oh Yeah | 1020 | 2219 |

- Numbers 1012 and 1013 play the ends of Lament and Kick Back.
- 2212 also plays in action 1:20.

## Meals, drinks and the table in the gathering hall

The handler of town category 1 is `0x2947dc`. Its jump table at `0x29480c` starts at number 1000. The motions are in `lco_3` and have no copy or mirror in another hunter list (poses compared). The tester named 3110, 3115, 3116, 3118, 3120, 3122, 3124 and 3225; the other names are from the drawn poses.

| Action | Motion | Shows |
| --- | --- | --- |
| 1:1003, 1004 | 3111, then 3112 | Sits down, then sits |
| 1:1005 | 3113 | Stands up |
| 1:1009 to 1011 | 3225 | Eats |
| 1:1012 (`0x2967f4`) | 3104, then 1010 | Drinks, falls off the seat, then lies there for 120 to 151 ticks. Sets the hunter drunk |
| 1:1013 | 1007 | Gets up from that |
| 1:1014, 1015, 1036, 1072 (`0x296980`) | 3113, then 3105 or 2007 | Stands up after the meal, then wipes the mouth, or flexes for 1015 and 1072. 1036 and 1072 set the hunter drunk |
| 1:1026 | 3114 | Seated, a hand to the mouth |
| 1:1027 | 3115 | A toast, seated |
| 1:1028, then 1029 | 3120, then 3121 | Falls asleep on the floor, then gets back on the seat |
| 1:1030, then 1031 | 3116, then 3117 | Sleeps with the head on the table, then sits up |
| 1:1032, then 1033 | 3118, then 3119 | A toast, seated, then back |
| 1:1034, then 1035 | 3122, then 3123 | A toast, standing with a foot up, then sits |
| 1:1037, then 1038 | 3124, then 3125 and 1016 | Falls over drunk and sleeps, then gets up |

**Drunk.** The u32 at hunter +0x26e4 is 2 for a drunk hunter (`0x28d5b4`). It changes these in towns:

- Standing plays motion 5, the panting one. When its timer ends, 1:1037 starts (`0x2956fc`).
- The walk is 3110 (`0x2976a4`) and the run is 39 (`0x297814`). Motion 39 also plays in quests (`0x2bd4f8`, `0x2c691c`, `0x2e7308`).

Motions 3101 and 3102 show seated eating. No instruction in the hunter code loads them.

## Motion layers, banks and root motion

Read in the 1.4.0 main's code and checked against layer dumps of a walking hunter on MHGU Recomp.

- A model's motion layers start at `+0x4b0`, 320 bytes each, count at `+0x4a4`. A layer's motion number is the
  halfword at `+0x4` and its flags the halfword at `+0x6`. The number's bits 8 to 11 name its bank: the walk,
  `0x0303`, plays from bank 3.
- `0x957400(model, list, bank)` stores a motion list in bank slot `+0xf04 + bank * 4` (16 slots). It releases the
  old list and adds the new one, then writes 2 to the flags of each layer playing from that bank.
- The flag handler (`0x95123c`) clears flag 2 and zeroes that layer's last root (`+0x560` from the model for
  layer 0) and current root (`+0x580`).
- The move pass (`0x954a68`, called from `0x951a24`) adds each layer's current minus last root to `mPos`
  (`+0x40`, written at `0x955aa0`). After a reset it adds the whole root offset since the cycle began.
- In the update an armor swap's part steps run, the walk layer enters the move pass with its root at zero. Its
  last root is minus one step. The pass then moves the hunter by the root deep into the cycle plus one step. Normal
  passes enter with root and last root equal. Source: Skin Loader move pass logs of 12 walking swaps.
- What zeroes the root is inference: `setModel` (`0x939da4`, vtable `+0x58`) rebuilds the joint table and sets
  flag 2 on every layer (`0x93a0a4`). Installing an armor body calls it on the hunter (`0x289670`).
- One function runs the flag handler (`0x95123c`, called at `0x9511b0`) and then the move pass (through `0x951954`,
  called at `0x95122c`).

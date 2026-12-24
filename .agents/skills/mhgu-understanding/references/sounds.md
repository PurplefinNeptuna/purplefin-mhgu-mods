# Sounds: menu calls, data and slots

Bytes of the 1.4.0 main and RomFS, plus runs where stated. Decoded samples and parsers: [knowledge sources](../../mhgu-forge-modding/references/knowledge-sources.md).

## Playing a menu sound

`0x54f260(kind, id)` picks one of the sound-manager calls by kind, passing id unchanged. Kinds 2, 3, 5 do nothing.

| Kind | Call | Bank |
| --- | --- | --- |
| 0 | `0x4eeb78` | +0xc0 `mpResSeSys` (`snd_sys_com`) |
| 1 | `0x4eec94` | +0xc4 `mpResSeSysLb` (`snd_sys_lb`) |
| 4 | `0x4ef2c4` | +0xd8 `mpResSeCom` (in a quest `sound\se\com\snd_com_qst`, `loc/arc/quest.arc`, 415 requests) |
| 6 | `0x4eed04` | +0xe0 `mpResSeTitle` (`sound\se\title\snd_title`, `loc/arc/title.arc`) |

The native cursor `0x54ee98` calls the kind functions directly. Bank 0 ids the game uses most: 2 (356 sites), 1, 6, 3, 13, 4, 14, 7, 10, 16, 31, 9, 15, 21, 27, 30; bank 1 uses ids 101..194.

The smithy uses `0x54f260(0, n)` with 1 accept, 2 cancel, 3 deny (heard). Which kind is cursor move and which page turn is unread. `0x54f260` passes n through unchanged and `0x4eeb78(sound, n)` queues it at slot +0x10 with bank `mpResSeSys` (+0xc0 of `sSoundControl`, DTI vft `0x17696a0`), so n is a `snd_sys_com` request id; Sound data gives how a request names a wave.

The four heard cases agree: 1 `sys_kettei` (accept), 2 `sys_cancel`, 3 `sys_bubu` (deny), 5 `sys_info` (the popup). n = 43 (`sys_panel_slider`) was not heard in a quest. It was called once, from the pouch add, in the update the popup played `sys_info`. Its wave is 0.31 s at a normal level, and its record's +0x24 f32 is -6.0 (5: -3.5; 42: -2.3). No record or bank field read so far differs from a request that plays (+0x44 nibble 4, the group, the key). Why it was not heard stays open until a run plays it alone.

## Sound data

- Menu sounds are `sound\se\system` in `loc/arc/resident.arc`: 36 waves (type `0x79c47b59`), bank `snd_sys_com` (SBKR, `0x15d782fb`) and request table `snd_sys_com` (SRQR, `0x1bcc4966`).
- Name a sound through this resolver: the request's u16 group `+0x1e` and key byte `+2`, then the group's wave whose parameters 0x4c..0x4d hold the key. Never name one by SBKR file order or a guessed SRQR offset. Cross-check the name against a case the tester heard, and research until it is resolved rather than dropping it.
- **How a request names a wave** (bytes of the loaders and lookups, checked on every request of `snd_sys_com`, `snd_sys_lb`, `snd_jingle_qst` and the `rt_jNN` banks: each resolves to one wave).
  - SRQR (`rSoundRequest`, vft `0x1794210`, load `0xb67a0c`): header +8 record count, records of 0x84 bytes from 0x34; `0xb68280(table, id)` finds a record by its u16 id at +0 through an index built at load (`0xb67cf0`). Record: byte +2 the key, s16 +0x1c the next request of a chain (-1 none), u16 +0x1e the bank group.
  - The index is direct: (highest ID + 1) u16 entries, its size a u16 at table +0xa8. So any ID up to 65534 works (bytes).
  - SBKR (`rSoundBank`, vft `0x1789758`, load `0x87654c`): magic, version 4, +8 group count, +0xc wave count, +0x10 a third count.
    - No parameter byte follows a wave's length or rate. Those live only in the wave file (Waves, below). In hunter voice banks, clips of 80 to 97110 samples at 8000 or 48000 Hz differ only in bytes 9, 0xe, 0x3e and 0x4c..0x4e (`f01`, `f11`).
    - Groups of 12 bytes from 0x14: a u32 holding the u16 group id and the wave count in bits 17..26, then a u32 first wave.
    - Then each wave as a null-terminated path and 80 bytes of parameters. In memory they are 84-byte records: +0 the wave resource, +4 the parameters.
    - A wave path can appear in several parameter rows. Of 3,158 bank entries in 2,446 archives, 1,630 repeat a wave path.
      The same path occurs in multiple groups in 517 entries, representing 256 distinct bank paths.
      In snd_FS02_soil, FS02_soil_a occupies groups 0 to 4. No nonempty group ranges overlap.
      Across the 48 hunter SRQR tables, 47 include request 20. The exception is m/vo/54.arc.
  - A wave answers a key when parameter bytes 0x4c <= key <= 0x4d (memory +0x50, +0x51; the picker `0x876ab0` compares them), within the request's group. When several waves of the group answer, the picker chooses by weight, parameter byte 8 (memory +0xc): request 38 of `snd_com_qst` plays `pl_haraheri` 3 times in 7 and the silent `blank` otherwise.
  - **Random clips for one request** (the picker's code run in Unicorn, and all 273 weighted groups of 125 stock banks).
    - Parameter byte 8 is the wave's weight. The u16 pair at 0x3e is its share of the roll, counted over the whole group in file order: first 0..w-1, the next from w.
    - The low 24 bits of the group's third word hold the sum of the weights. A wave of weight 0 always plays for its key, so every variant needs a weight.
    - With bit 27 of the group's first word set, the wave played last is left out of the next roll. Hunter voice banks set it.
  - Key 255 marks a placeholder record (request 0 of every table); a request whose group or key has no wave (`snd_com_qst` 400, 900, 950..953) plays nothing.
- `snd_sys_com` requests: the table below.
- `snd_sys_lb` (`loc/arc/village/common.arc` and `title.arc`; kind 1) requests run from 101 `lb_sys_arm_change` to 300 `sys_quest_papu_rabbit_lb`; `srqr_map.py` lists them. The lobby jingle bank `<lang>\sound\se\jingle\lobby\snd_jingle_lb` (`village/common_<lang>.arc`; ids 1..6, 21, 22) has two groups and no waves in its SBKR (52 bytes) in every language, so those requests play nothing; no other archive holds `jingle\lobby` waves.
- Quest common sounds are `sound\se\com\wav` in `loc/arc/quest.arc` (148 waves).
- Waves are DSP-ADPCM, mono or stereo (byte 4 = channels; stereo interleaved in 0x100-byte blocks): +0x10 a build date, +0x18 16 LE s16 coefficients, +0x60 sample count, +0x64 sample rate, data from +0x78 in 8-byte frames of 14 samples.
  - A mono clip also has +0 u32 2, +8 the data bytes, +0xc the seconds as f32 and +0x70 the last sample. Zeros pad the data to 256 bytes (all 720 hunter voice clips).

`snd_sys_com` requests:

| Request | Name |
| --- | --- |
| 1 | `sys_kettei` |
| 2 | `sys_cancel` |
| 3 | `sys_bubu` |
| 4 | `sys_cursor` |
| 5 | `sys_info` |
| 6 | `sys_undermenu` |
| 7 | `sys_undercursor` |
| 8 | `sys_box_open` |
| 9 | `sys_box_get` |
| 10 | `sys_money` |
| 11 | `sys_mix_success` |
| 12 | `sys_mix_lost` |
| 13 | `sys_saywindow` |
| 14 | `sys_itemsort` |
| 15 | `sys_manual_itemsort` |
| 16 | `sys_itemidou` |
| 17 to 20 and 58 to 60 | `sys_sine` (18 to 20 and 58 to 60 chain on) |
| 21 | `sys_item_suteru` |
| 24 | `h_note_open` |
| 25 | `h_note_put` |
| 26 | `h_note_mekuru` |
| 27 | `sys_undercursor` |
| 28 | `sys_moji` |
| 29 | `sys_next` |
| 30 | `sys_quest_papu` |
| 31 | `item_box_dasiire` |
| 32 | `sys_saywindow_attention` |
| 33 | `sys_saywindow_important` |
| 34 | `sys_head_mark` |
| 41 | `sys_panel_move` |
| 42 | `sys_panel_set` |
| 43 | `sys_panel_slider` |
| 44 | `sys_panel_trash` |
| 45 | `lb_sys_display_updown` |
| 161 and 171 | `lb_sys_chat_reception` |
| 162 | `lb_sys_checkmark_on` |
| 163 | `lb_sys_checkmark_off` |
| 201 to 213 (groups 2 and 3) | `sys_kettei`, `sys_cancel`, `sys_panel_set`, `sys_panel_move`, `sys_undercursor`, `sys_manual_itemsort`, `sys_cursor`, `sys_cursor`, `sys_undercursor`, `sys_cancel`, `sys_itemsort`, `sys_moji`, `sys_bubu` |

## Request and realtime slots

- `sSoundControl` holds two slot arrays:
  - 64 request slots of 36 bytes at +0xec: +0 used, +1 started, +2 kind, +3 mode, +4..+0xc a position, +0x10 id, +0x14 word, +0x1c owner, +0x20 bank pointer. `0x4eeb78` and `0x4eef00` write them with a bank of +0xc0..+0xe4 and no owner. The queues for an owner's sounds take the bank from the owner's table (below) and store the owner at +0x14 and +0x1c: kind 7 `0x4ef6e4` (any entry), kind 8 `0x4efb98`, `0x4efc70` and `0x4efd74` (entry 0).
  - 64 realtime slots of 16 bytes at +0x9ec: +0 used, +4 a resource, +8 a word, +0xc reset to -2. They are cleared at `0x4eb5fc` and walked at `0x4eb874`. Kind 2 is a jingle (`0x4eef00`, `0x4eede8` and the update's own write store 2), kind 3 the realtime jingle's request. A run showed a gather's `bank +0xd0 word 1` realtime slot two updates after its add.
- `0x4eb540(sound)` is `sSoundControl`'s update, which takes the queued requests; its one caller is `0x4dd90c` (bytes). For each used slot not yet started it calls `0x4ed63c(sound, slot)`, which returns the final request id, then `0x4ed798(?, slot)`. A 0 from that drops the request (decompile). Once a slot has started, +0x1c holds the playing sound's handle in place of the owner. The update frees the slot (+0 cleared, bank released) when that handle's state (`handle+0xc & 7`) is no longer 1 or 2, so a slot stays in use while its sound plays (decompile).
- `0x4ee980` submits an effect-tied sound (r0-r3 and three stack words), called from `main+0x40e70` and `main+0x40f28` (bytes). The executor's own call of `0x4f0be8` is at `0x4d8000` (bytes).

## Hunter sound banks

- A hunter's bank table sits at hunter +0x111c: 14 entries from +0x170, so entry N is at hunter +0x128c + 4N. `0x4d5e14(table, N)` reads one, `0x4d5e30(table, resource, N)` sets one (bytes).
- The hunter's filler (around `0x4e9e5c`) loads each by file ID through `0x152960` (bytes; names by `~crc32` in the file table `0x15a0ce0`):
  - Entry 0: file `0xe321`, `sound\se\com\snd_com_lb`, or `0xe234`.
  - Entry 1: the voice, by the number n at hunter +0x24a0. The file is `snd_pl_vo_mNN` or `snd_pl_vo_fNN`. Any other number clears the entry (the real filler run in Unicorn, all 48 names checked).

    | n | Male file | Female file |
    | --- | --- | --- |
    | 1 to 20 | `0x9c9 + n` | `0x9e2 + n` |
    | 51 to 54 | `0x9ab + n` | `0x9c4 + n` |

  - A player picks voices 1 to 20. The character creator's voice list opens with 20 rows (`0x687e3c`), for either gender.
  - Only head armor can change the voice (`0xcfa88`, by the row's `mModel`; the other four parts return 0 at `0xcdd88`). Model 79 gives 51 (Gargwa Mask, S, X), 639 gives 52 (False Felyne, S) and 641 gives 53 (Larinoth Mask, S, X). No armor gives 54.
  - Entries 9 to 13 (`0x4ea678`): armor sounds, file `0x995 + n`, `snd_pl_arm_NN`.
- Gestures speak through the same voice bank: kick back (`pl_cmn` motion 2:213) plays opcode 0x65 request 9 at frame 34, `f09_09` for voice f09 (run). Its other sounds there come from entry 0, `snd_com_lb`. The 720 hunter voice clips last up to 2.02 s (`f11_05rev`).
- `0x4edefc(sound, slot, value)` adjusts a request record's +0x38 and +0x3c values, not the slot's request. The update calls it after the start (`0x4ec3ec`, `0x4ec458`) and passes the result to `0xbf0ca8` and `0xbf0cf4`. It adds 200 when sound byte +0x1b55 is set, and for kind 7 adds 100 or 400 by the owner (bytes; meanings unknown).
- An owner's sound plays only in the local player's area. `0x4ef6e4` and every branch of `0x4f0be8` call `0x4df890(sound, owner +0x1054)`, `mAreaNo`, which passes 255 or the local area (bytes). `0x28b9c0(hunter, entry, request)`, in the hunter vtables, queues kind 7 from that bank entry.
- Slot byte +3 says where a sound plays: 0 flat, 1 a point (+4..+0xc), 2 a joint of the owner (+0x18). The update starts mode 0 with no position (`0xbf0770`, `0x4ec31c`) and reads a mode-2 joint's place first (`0x4ec1a4`). `0x4ef6e4` always stores 0. `0x4f0be8`'s fifth argument picks the mode: 0 or 1 a point, 2 or 3 the joint in its fourth argument, 4 flat. A true hunter vtable +0x1c8 forces flat while `0x3f8634` holds (bytes).
- A voice event (opcode 0x65) calls `0x4f0be8(sound, owner, request, 3, 2, 1, -1)` at `0x4d7ce8`: joint 3, mode 2, bank entry 1 (bytes).
- A mode-2 sound starts at a copy of the joint's place (`0xbf764c`, `0x4ec95c`). After the start the slot holds the handle at +0x1c and no owner, so the place stays where it began (inference).
- Before the decision, the slot loop reads nibble 3 of the record's +0x44 (`0x4ebf80`). A request missing from the table reads 0, the case that goes on (`0x4ec040`).
- `0xbf0d8c(sound, table, id, n)` reads a request record: nibble n of +0x44 for n up to 7, byte +0x40 + n up to 11, s16 +0x34 + 2n up to 15.
- A request is the hunter's voice when its slot's table (+0x20) equals the owner's entry 1. That word is the request table (`rSoundRequest`): `0x4ed798` passes it to `0xb68280`.
- After `0x4ed798` returns non-zero, the update reads slot +0x20 and +0x10 again (`0x4ec2bc`) and starts the sound with them (`0xbf0770`). So a table stored at +0x20 before then is the one that plays (bytes).
- Loading a request table loads its banks: `0xb67ae4` creates the bank each record names (+0x54 an index to its path, -1 none) and stores it at record +0x58. The bank's load creates each wave by path (`0x876714`). Both use `sResource` vtable +0x30, blocking (bytes).
- So an archive must list the waves, then the bank, then the request table. All 48 stock voice archives keep this order (RomFS). A bank listed before its waves finds none of them; a hunter using that table hears nothing (inference from one run).
- All 48 stock voice tables give each request number the same clip, where it exists. Requests 0 to 11 play clips 03 to 06, 00 to 02, then 07 to 11; request 100 + 10r + v (v 0 to 2) plays the clip of request r. Some lack 12 to 19 and 220 to 232 (RomFS).
- A voice is one archive, `arc\player\com\{f|m}\vo\NN.arc`. It holds a request table (`rSoundRequest`, type `0x1bcc4966`), a bank (`rSoundBank`, `0x15d782fb`) and the waves, all under `sound\se\pl\vo\{f|m}NN\`.
- The request table names its bank by full path, and the bank names its waves the same way. Loaded files are shared by path, so two different voices can't be loaded under one name.
- Stock `f/vo/53.arc` also holds one wave of voice 54.
- `0x27b410(hunter)` (vtable +0x14c) asks for the voice and sound archives. It returns at once for hunter types 2 and 3, and a Prowler takes another branch. It works in this order:
  1. `0x4ea4c0(sound, hunter)` returns the voice of the first of six equipment pieces that brings one (armor data vtable +0x154), else 0.
  2. On 0 it takes the chosen voice, hunter vtable +0x16c.
  3. It stores the number at hunter +0x24a0 and requests kind 43 (male) or 45 (female), part 0, into archive slot 27 (hunter +0x26b0).
  4. It requests the other sound archives, kind 46.
- `0x27b34c(hunter, slot, kind, part, model)` lets go of the slot's archive and requests another. An archive is still loading while `byte(archive + 0x50) & 0x11` is 0 (`0x153078`).
- Hunter +0x13d0 is the load state. State 2 waits for all 35 archives, fills the banks through vtable +0x150 (`0x27b928`, then `0x4e9c14(sound, hunter + 0x111c)`), then goes to 3. Setting it back to 2 pauses the hunter and reloads weapon and armor sounds.
- The table's +0x164 points back at its hunter. `0x4d5e30` takes a reference to the new resource (`0x887648`) and drops the old one (`0x887660`). A playing sound holds its own bank reference, so an entry can be swapped in play (bytes; no run yet).
- The Palico's filler `0x4eaac0` fills its own table the same way: entry 6 `snd_neko_arm` (`0x76a9`), entry 7 `snd_neko_fs` (`0x76aa`).

## Hunter voice clips and what plays them

Read from the request tables, the 15 hunter sound sequences (`pl_cmn`, `pl_wpNN`) and their opcode 0x65 events. What a motion shows is from its drawn poses.

- Clip numbers differ from request numbers. The table gives both.
- An opcode 0x65 event holds a u16 request, a u8 random flag, a u8 chance, a u16 second request and a u8 second chance. With the flag at 1, `rand & 7` below the first chance plays the first request. Below the sum of both, it plays the second. Otherwise the hunter is silent.

| Clip | Request | Played by |
| --- | --- | --- |
| 03 | 0 | Light attacks of every weapon, the dodge roll (28), a kick (2001) |
| 04 | 1 | Medium attacks, some rolls |
| 05 | 2 | Heavy attacks, Fist Pump, Oh Yeah, a Well-done Steak |
| 06 | 3 | Effort: landing (43), getting up (48), climbing (72, 78, 81), hooking a fish, Rant, some weapon moves |
| 00 | 4 | Small hits: a flinch (1001) |
| 01 | 5 | Medium hits: knocked onto the seat (1002), a snapped fishing line |
| 02 | 6 | Big hits: thrown through the air (1006, 1009, 1013) |
| 07, 08 | 7, 8 | Breath: running (4), each 1 time in 8 a run cycle, and shivering in the cold (2031) |
| 09 | 9 | Out of breath (5, 21), fainting on the feet (1010), ruined meat, Lament, Kick Back |
| 10, 11 | 10, 11 | Stomach ache (2008, 2175) |
| 12, 13 | 12, 13 | Nothing. Both are 0.01 s of silence in all 48 voices |
| 05rev | 20 | Entering the Valor state: effect ID 412 in `sound\pts\cm\cm001_000` (Effect sounds, below) |

- An event plays when the motion's frame passes it (`0x4d5e90`). A motion started past an event's frame skips it, so a faint from the ground has no voice ([Action state](input-and-actions.md#action-state)).
- Requests 14 to 19 have no wave. An event names 18 for a silent turn.
- Requests 100 to 232 repeat clips 03 to 13 and 00 to 02 in three variants each. Only 180 is played, by motion 5183 of `pl_wp04` and `pl_wp06`.
- A wave's volume is bank parameter byte 9, a gain of byte / 127 (`0xbe59e4`), so 254 doubles it. With bit 1 of parameter byte 5 set, a random gain between bytes 0xa and 0xb, also over 127, multiplies it: 0.88 to 1 for voices. Stock banks go past 127. 17 of the 48 voices share one table, `f04` among them.
- `0xbe598c(sound, group, wave, velocity, key)` sets that volume once, as the sound starts. The sound holds its bank at +0xa58, the base volume at +0xac8 and the volume now at +0xa30, both f32. Each update sets the volume now to the base times the fade at +0xa64 (`0xbe647c`). The bank's path tells whose sound it is. The last step cuts each speaker's gain off at 2 (`0xbe5474`).
- Hunter voices are mixed low. The figure is the loudest 50 ms of the wave, plus the bank's gain, plus the request's f32 at +0x24 read as dB (inference). The median is -16 dB for attack shouts, -20 for the other voice clips, -17 for weapon sounds and -12 for monsters.
- The Options have a music and an SFX volume, and none for voices (`StartMenuMsg_eng`).

## Effect sounds

- Effects play sounds from `rFestaPelTiedSe` files (type `0x4541367c`, XFS, `sound\pts\...`). Each `cFestaPelTiedSe` record holds effect type +6, effect ID +8, owner type +0xa, bank entry +0xb, request +0xc and event +0xe (DTI).
- `0x42f08(effect, resource, effect type)` finds records by effect type and the effect's ID at +0x1b4 (`0x41070`). A record plays only when its owner type equals the owner's byte +0x1052 (bytes).
- For a hunter (owner type 0) the bank is the owner's entry +0xb: `0x4f0088` gives class 7, and `0x4ee190` takes that class to `0x4ee278`, which reads the entry (bytes).
- Of all 291 such files in the RomFS, one record uses a hunter's voice bank: `cm001_000` (`shell/pl/com.arc`), effect ID 412, request 20, the 05rev clip.
- Stock `m/vo/54.arc` holds the wave `m54_05rev` but no request 20, so that voice is silent there. The other 47 voices map 20 to their 05rev (RomFS).
- Effect ID 412 also plays `pl_tatu_max` (722) from `snd_com_qst`. IDs 410 to 413 play `pl_tatu_loop`, `pl_tatu_up`, `pl_tatu_max` and `pl_tatu_end` (RomFS).
- Effect ID 412 plays when the Valor state starts: Long Sword in Valor style logged request 20 from the hunter's voice there, and the tester heard the 05rev clip (run).

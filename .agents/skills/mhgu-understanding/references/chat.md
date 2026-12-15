# Text chat

How typed and preset chat travels between players, who receives it and how it is shown. All main-relative on 1.4.0, read from the bytes.

## The message

`nFestaNetwork::netChatTextData` (172 bytes, DTI vft `0x1745024`) serializes four fields:

| Offset | Field | Use |
| --- | --- | --- |
| +0x8 | `chatAttr` (u8) | Bit 0 clear: typed text. Bit 0 set: a preset line built from an index. |
| +0x9 | `chatGroup` (u8) | Who spoke and how the line is drawn (see Groups). |
| +0xa | `speakerName` (40 bytes) | The speaker's hunter name. |
| +0x32 | `chatText` (122 bytes) | UTF-8 text. A preset line stores its index as a u16 at +0x33. |

Its procedure is `netChatTextDataProcedure` (DTI vft `0x174504c`), at `net+0x58c`. `0x227b3c(net, 107)` returns it.

## Sending

- `0x21e204(procedure, group, speaker, text, mode)` builds a typed line: `chatAttr` 0, `strncpy` of 40 speaker bytes and 120 text bytes. It then calls `0x21e284(procedure, message, mode)`.
- `0x21e4f8(procedure, group, speaker, index, mode)` builds a preset line: `chatAttr` 1, `+0x32` 255, index at +0x33.
- The start menu sends typed chat with group = own member index + 1, mode 1 and the local hunter's name (`0x670404..0x670498`). Its text is the keyboard result, at most 26 characters.
- Automatic messages (`0x554278`) use group = own member index + 6 and mode 1. Preset system lines (`0x5543d4`) use group 14 or 15. `0x227958` posts a local line with group 16 and mode 3.

`0x21e284` refuses a line when `0x554210(group)` fails (see Gates). While online, groups 1..4 and 6..9 count toward a spam guard (`0x21e2c4..0x21e360`). The first counted line sets a timer to 3600.0. Nine lines pass; the tenth and later are not sent, and the first refusal shows preset 32 (`0x21e4a4`). Then it routes by mode (jump table `0x21e3b8`):

| Mode | Send | Local copy |
| --- | --- | --- |
| 0 | `0x9fc394`, target 192 | `0x21e580` with `procedure+0x24` as the member |
| 1 | target 1024 in town, 4096 in a quest, else nothing | through the target, when own flags match |
| 2 | target 1088 in town, 4160 in a quest | none |
| 3 | nothing | `0x21e580` |

Offline (`0x227ba8` false), mode 3 or 4 replaces the given one (`0x21e36c..0x21e39c`). Town is `sGameControl+0x1c` 2..4 (`0x3f8678`). Quest is 5, 6 or 8 (`0x3f8634`).

## Targets

`0xb2bf40` reads the target:

- 0..3 is one member. 64 alone is this console only.
- Bit 6 (64) skips this console. Bit 7 (128) reaches every present member, whatever their flags.
- Bits 8..15 are a group mask. A member receives the line when its flag halfword `+0x2fda` overlaps them (`0xb2c10c..0xb2c120`). This console gets it the same way (`0xb2c2cc..0xb2c2e8`).

So target 192 reaches everyone else, and targets 1024 and 4096 include the sender when its own flags match. Member flags are the word at `+0x2fd8 + member * 296` under `[net+0x208]+8`. Bit 18 is group 4 (target 1024), bit 19 group 8 and bit 20 group 16 (target 4096).

`0x22d8f4(net, member, state)` sets them (jump table `0x22d920`):

| State | Bit 18 | Bit 19 | Bit 20 |
| --- | --- | --- | --- |
| 0 | cleared | cleared | cleared |
| 1 | set | set | cleared |
| 2 | set | cleared | cleared |
| 3 | kept | kept | set when `net+0xa90+member*4` is 1 |
| 4 | cleared | cleared | cleared |
| 5 | kept | kept | kept |

Each console keeps its own copy of these flags, and a mode 1 line reaches only members whose flags are set in the
sender's copy. They come from the member-state message, procedure 14:

- `0x2012d4(procedure, state, ask, target)` sends it. State 1 also sends this console's hunter data
  (`0x227d68`) and sets the ask bit. Target -1 broadcasts (`0x9fc394`); 0..3 goes to one member.
- `0x201390`, from slot `0x20b190`, receives it: `0x22d8f4(net, from, [message+8])`. With the ask bit
  (`message+0xc` bit 1) it replies to that member with this console's state `net+0xa90 + own * 4`, and its hunter
  data when that is 1.
- `0x22d8f4` state 1 for this console's own index also sets bits 18 and 19 for every member already at state 1. It
  then broadcasts state 1 with the ask bit (`0x22dbd8`).
- The function at `0x10250..0x102a0` sets this console's own state to 1 or 2 when online. `0x23197c..0x2319ac`
  set all four members to state 0.

So a joiner's copy holds no flags for the host until the joiner reaches state 1 and the host's reply arrives.
Until then its mode 1 lines reach nobody. A Recomp host and gu-native joiner run matches this. The joiner sent lines
4 s before its dps-meter count showed two hunters, and the host received none. The host's lines, sent after it got
the joiner's state, arrived.

## Receiving

The base dispatch `0x9fc434(procedure, message, from)` calls the procedure's slot `+0x24` as `(procedure, message, 1, from)`. Chat's slot `0x2232fc` checks the class and calls `0x21e580(procedure, message, from)`. The hunter-data slot `0x20ef38` gets the same `from` and stores that member's data with it (`0x202894`, `0x274400`). So `from` is the sender's member index, 0..3. `0x21e580` compares it with the own index (`0x21e5bc`), and `0x1e6d4c` rejects values above 3.

`0x21e580` returns at once when its nesting counter is above 4 (`0x21e598`). Then:

- **Typed (bit 0 clear).** It needs `0x554210(group)`, or group 5. It copies 120 text bytes (`0x21e618`).
- **Preset (bit 0 set).** Groups 14 and 15 take a table index; group 5 is dropped while `sGameControl+0x78` is 1, then reads text `0x65e524(index)`. Other groups use the typed path with an empty text.
- **Color.** Groups 1..4, 6..9 and 10..13 map to member `group - 1`, `group - 6` and `group - 10` (table `0x16275f0`). The member's unit then picks the color (`0x21ea4c..0x21eae8`). Other groups use color 6, and group 0 or above 13 uses a default (`0x21ed14`).
- **Line breaks.** The text is split at the first `\n` or `\r`. The rest goes through `0x21e580` again (`0x21eb08..0x21ebf4`).
- **Log.** `[cell 0x1899458]+0x2bc`, slot `+0x10`, gets `(group, speaker, text, color)` (`0x21eb8c`).

## Gates

`0x554210(group)` is true for groups 5, 14, 15 and 16 (bits of `0xe01`). Any other group needs both of these:

- `sGameControl+0x76` is not 1. It is row 1 of Multiplayer Settings (`cUIOOptionWindowForNetwork`, setter slot `0x5e947c`), StartMenuMsg 480 "Chat", described as "Turn chat on or off." (494). 1 is Off.
- `nn::pctl::CheckFreeCommunicationPermission(false)` (`0x13f00ac`) passes.

Row 3 of the same window is "Palico Chat" (StartMenuMsg 492) at `+0x78`. Row 0 is "Guild Cards/Palicoes" at `+0x75`, row 2 "Invites" at `+0x77`. Text group 9 is `StartMenuMsg`.

## Groups

| Group | Sent by | Gate | Drawn |
| --- | --- | --- | --- |
| 1..4 | typed chat, member + 1 | option and parental controls | normal, member color |
| 5 | Palico preset (`0x115f39c`) | none | Palico line |
| 6..9 | automatic messages, member + 6 | option and parental controls | normal, member color |
| 10..13 | nothing in the game | option and parental controls | normal, member color |
| 14, 15 | preset system lines | none | system color, part 3 |
| 16 | local system line, mode 3 | none | system color, part 3 |

`0x21e204` has three callers (`0x22798c`, `0x554338`, `0x670498`) and `0x21e4f8` two (`0x55444c`, `0x115f39c`), so groups 10..13 have no native sender. The spam guard covers only groups 1..4 and 6..9.

## Chat log and window

- The UI manager's constructor `0x55c1a4` builds the log at `+0x2bc` with `0x1cae90`. That installs vtable `0x1741048`, then replaces it with `0x1741070` (`0x1caf0c..0x1caf20`).
- The add slot `+0x10` is `0x1cb05c`. It calls `0x1cad2c`, then records the line in a 16-slot history at `+0x1a4c`, counts it at `+0x1acc` and starts a 30.0 timer at `+4` when that is 0.
- `0x1cad2c` keeps 40 entries of 168 bytes. It stores 39 speaker bytes at +4, 119 text bytes at +44, the color at +0xa4 and the group at +0xa8.
- The chat window draws each entry with `0x577ac0..0x577c30`. Part 1 is the speaker in the entry's color. Group 5 toggles an icon (`0x5464dc`). Groups 14..16 put the text in part 3 in a system color from a table. Every other group puts it in part 2 in the normal text color, with no label.

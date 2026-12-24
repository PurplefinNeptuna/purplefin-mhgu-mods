# GUI object classes, fields and flags

## Classes and identities

| Object | Verified identity / role |
| --- | --- |
| `cGUIObjRoot` | 176 bytes, row root ID 1 |
| Main Null | Lookup index 1, ID 14 |
| `cGUIObjTexture` | 304 bytes, existing icon index 2/ID 12 |
| Request texture | Index 3/ID 20, existing request-bubble visibility |
| `cGUIObjMessage` | 352 bytes, title index 4/ID 6, CRC `0x2fb82eae` |
| `cGUIObjText` | 384 bytes, a different class from the title |

`cGUIObjMessage` operations (title of the counter row):

| Operation | Address / contract |
| --- | --- |
| AutoScale setter | `0xa53348`, two integers, preserves all but +0xf0 bit 0. Dispatch `0xa42374..0xa423cc`, clamp `0xa449c0` |
| AutoWrap setter | `0xa53324`, two integers, +0xf8 bits 18..19; enum 0 disables wrapping |
| Size setter | `0xa53528`, object and float2 pointer, writes +0xc8/+0xcc |
| FontSize invalidation tail | `0xa5350c`, ORs +0xf0 bit 16 |
| Cached-layout refresh | `0xa53aa8` checks bit 16, calls virtual +0x70, then clears it |
| Message type getter | `0xa56ab8`, GOT input main+`0x183f0b0` |

Size and AutoScale do not invalidate cached glyphs: set +0xf0 bit 16 after a real layout change. The counter title's own values are width 355, height 38, AutoScale 0, AutoWrap 0. The `cGUIObjText` subclass (CRC `0x313f6cc4`, 384 bytes) is a different class.

Allocation and ownership, read from the bytes for the counter row:

- The object map uses `cGUIInstance`'s MT allocator (alloc1 at vft+0x1c, GOT slot `0x18422b4`): built by `0xa38bc0`, destroyed by `0xa38b58`/`0xa38828`. `0xa38828` passes instance+0x6c to `0xa38bc0`, which writes that cGUI owner into every child +0x74.
- Map readers besides cleanup `0x5456e4`: `0x546360`, `0x547a14`, `0x548438`. Count getter `0xa38ffc` calls tree traversal `0xa47d2c` and adds the root.
- The row's draw cache allocator/free (virtual +0x58/+0x5c, `0x540c08`/`0x540c38`) and root destructor `0xa48668` read the same allocator DTI GOT slot `0x183ef98`, so a replacement cache from that allocator is freed correctly.
- `cGUIObjTexture` DTI vtable main+`0x178ff90`: destructors `0x32c` and `0xa568a8`, factory `0xa4f550`, null +0x0c; placement constructor `0xa4f60c`, Polygon base `0xa4d0d8`.
- GUI part helpers: identity `0x546f28`, visibility `0x56e530`, color `0x56e6fc` (four integer arguments; color writes all four vertices). The row builder sets the request's visibility through `0x56e530`/`0x545630` -> `0xa47950`, so +0x54 bit 0 is the displayed state right after the builder returns.

Derive fixture class CRC/getDTI from the selected resource. Shared setter addresses do not identify an exact subclass. A test using the same wrong class assumption can pass while the real title guard rejects every row.

Check the callback direction too. Saved object-vtable DTI for `cGUIObjTexture` exposes a Size getter with setter 0, plus Mask and `mTextureRect` setters. A getter-only DTI property does not prove a native setter exists or that geometry is immutable. The Message Size setter main+`0xa53528` writes title fields +0xc8/+0xcc, while Texture dimensions are +0xb4/+0xb8. Resolve the actual class/body/ABI and dirty flags instead of borrowing a title setter for a texture.

## Runtime fields

| Object-relative offset | Meaning |
| --- | --- |
| +0x50 | Object ID |
| +0x54 | Flag word, bits below |
| +0x60 | Priority, halfword: the sort key when bit 19 is set |
| +0x64 | In a row with sequences, the object's slice of the draw block prefix: row setup `0xa484c4` stores it and writes the object at `+8` of each 12-byte track, and the row update `0xa4915c` evaluates the tracks through it every frame (`0xb349c0`). The `Texture` setter reads `*(obj+0x64)+0xe8` as a `cGUI` texture list. The constructor zeroes it. A replaced draw block must carry these pointers. |
| +0x68 / +0x6c / +0x70 | First child / next sibling / parent |
| +0x74 / +0x78 | Borrowed owning cGUI / rGUI resource context |
| Texture +0x80 / +0x84 | Local X/Y floats |
| Texture +0xa4..+0xb0 | Four corner colors, `0xAABBGGRR` |
| Texture +0xb4 / +0xb8 | Width/height floats |
| Texture +0xc0 bits 24..26 | Vertex cache dirty mark |
| Node +0xe0..+0xec / +0xf0..+0xfc | Rect (a 128x128 box on the sharpness row, not the sprite) / effective rect, four ints |
| Texture +0x100 / +0x104 | Texture ID / resolved texture object |
| Texture +0x108 | Style byte: sampler in the low nibble, bits 4/5 tested by the rect setter |
| Texture +0x10c..+0x118 | Atlas window, four floats `[u1, v1, u2, v2]` |
| Mask +0xa0 low nibble / +0xa4 / +0xa8, +0xac / +0xb0..+0xbc | Anchor modes / bit 0 apply, bit 1 rebuild / size ints / built box |
| Instance +0x6c | Owning cGUI source |
| Instance +0xd8 / +0xdc | Runtime object map / owned root |
| Root +0x9c / +0xa0 | Animation row / live map alias |
| Root +0xa4 / +0x80 | Owned draw-cache allocation / command-list start |
| Root +0x8c bit 0 / bit 1 | Walker rebuilds its record list / transform walk starts (`0xa39c40`) |

Flag word +0x54, read from the bytes on 2026-11-01. The constructor default `0x020a0001` is bits 0, 17, 19 and 25.

| Bit | Evidence and meaning |
| --- | --- |
| 0 | Visible. The walker skips the subtree when clear. |
| 17 | Transform dirty. Transform walk `0xa4964c` calls slot 0x44 (setMatrix) only with this bit (`0xa4969c`). It pushes bits 17 and 24 to children only from a node that has one of them (`0xa496e0`), so a clean parent leaves its subtree on its constructor's matrix. |
| 18 | Cleared by the walker after a node's exit call. Meaning unread. |
| 19 | One-shot child re-sort in `0xa4915c` (tested at `0xa49368`, cleared at `0xa49464`). Not a layout bit. |
| 21 | Set by the transform walk after setMatrix (`0xa496c8`). Meaning unread. |
| 22 | Byte +0x56 bit 6. The texture's enter skips its scissor branch when set (`0xa4e670`). |
| 25 | Drawable. The walker emits enter and exit records on it; byte +0x57 bit 1 is the same bit. |

Code map for HUD rows:

| Part | Address |
| --- | --- |
| Walker | `0xa494a0`, called by `bl` from `0xa39664` (instance draw `0xa39300`) and tail-branched from `0xa56a20` |
| Controller setup | `0xa49b28` |
| Mask enter | `0xa4ba94` (vtable word `0x178fb3c`) |
| Mask exit | `0xa4bcdc` (`0x178fb44`); restores the clip saved at +0xc0..+0xcc |
| Mask Enable, Size | `0xa4ba20`, `0xa4ba40` |
| Linkers | `0xa48460`/`0xa4844c`, called from `0xa38dd8`/`0xa38dfc` |
| Root destructor | `0xa486fc`; frees the cache, then its child chain |
| Mask destructor | `0xa56758` |
| Mask factory | `0xa4b6cc`, via the class table at `0x178ff04` |
| Texture vtable slots | 0x00 `0xa4f6a4` (not a constructor), 0x04 `0xa4f77c`, 0x38 `0xa4e628`, 0x74 `0xa4f420` |

A row's map is allocated in `FUN_01401bc0` (allocation `0xa38c14`) and freed in `setAnimationId` (`0xa38880`, `0xa382c8`) through GOT slot `0x18422b4` (DTI registered as `cGUIInstance` at `0xa3c03c`).

Draw block prefix: a row with sequences starts its draw block (root +0xa4) with `sequences * 12` bytes of animation tracks. Row setup loads the block at `0xa38cfc`, and `0xa484c4` stores each object's slice at +0x64 and the object's address at +8 of each track. Row update `0xa4915c` walks the first `row+4` map entries and, for an object with bit 23, evaluates its tracks through +0x64 at `0xb349c0` (freed under it: crash at `0xb349c0` from `0xa49238`/`0xa4923c`).

Pitfalls read from the bytes and runs:

- Vtable words are already main-relative. `0x85628`, `0x86420`, `0x866a4`, `0x8677c` are the Ghidra base subtracted by mistake.
- Flag `0x00400000` is byte +0x56 bit 6, and the walker's exit clears bit 18 (`0xfffbffff`). Byte +0x57 bit 1 is drawable bit 25. Word index +0x33 is +0xcc (`Mask`), not a kind word.
- Magenta is symmetric, so prove color order with an asymmetric color. The sharpness bar's yellow `0xff5efaff` shows `0xAABBGGRR`.
- A build that wrote a texture quad every frame also faulted in the game's own update: `strb r1,[r4,#0xcb00]` at `0x1014604`, r4 = 0, from `0xf28238`. The mechanism is unread.

## UI objects outside their screen

A game window is a `cUIObject` class with its own layout file, and the game can make one from any screen. Bytes, and run in the village, the hub and a quest.

- **Finding the class.** `./scripts/tool.sh research find cUIO --kind dti` lists the UI classes with size, vtable and parent; a screen's objects are in its create (slot 0x48) as `0x65ca84(screen, slot, DTI, setup, flags)` calls. The class's vtable gives getDTI (slot 0x14), the resource picker (0x28), bind (0x48) and draw (0x4c). A DTI object's name is the `char*` at `+4`.
- **Factory.** `0x65c1e0(*0x18a1cd8, DTI, setup, flags)` is what `0x65ca84` calls. It makes the object from the DTI, and its resource (slot 0x28) when `setup` is 0. It finds a GUI holder with `0x65c2e4`: the holder whose `+0xf0` is the same resource is reused, else a new 0x2b0-byte one is registered. It shows the object (`+0x18 = 1`) unless flag 8, and binds it unless flag 4. It returns 0 when the object has no resource. Show `0x56de60`, hide `0x56dfac`; destroy through the deleting destructor, vtable slot 4, which detaches from the holder and releases the resource.
- **Resource.** Slot 0x28 picks a file ID by the session language (`[*0x188ca48]+0xa5`, English past Italian) and calls `0x56e1a8`, which only finds a loaded resource (`0x152960`). The game's file table `0x15a0ce0` holds {`~crc32` of the path without extension, the DTI's `mID`} per ID, so a path can be checked against an ID offline. A layout loaded only inside one facility (the smithy's) is absent elsewhere and the factory returns 0.
- **Loading it.** `sResource::create(*0x2126a64, DTI, path, 1)` `0xbcad18` loads by path, blocking, under the same key the lookup uses; `rGUI`'s DTI object is `0x212619c`. The layouts are loose files too (`nativeNX/<lang>/GUI/...gui`), and the load works with the facility's archive closed, in a quest as well. Release the extra reference with `0xbc8414(manager, resource)` once the object holds its own.
- **Draw gate.** Message 1 at 0x56e2d8 first requires a shown object (+0x18).
  Read mode at [*0x1899458]+0x1a4. Zero passes. Otherwise require its bit in +0x20 or a nonzero override byte +0x1b.
  The mode and initial mask both read zero on the Hunter's Notes page.
- **Attachment.** 0x544e44 rejects a null object or 96 occupied slots at holder +0x260. It returns without attaching.
  Check object +0x24 after 0x544f08. A factory return alone cannot establish attachment.
- **Detachment.** For cUIOShopCmnWindow the deleting destructor 0x58a880 calls 0x56da30.
  It detaches via 0x544f24 and releases the object's resource at +4 via 0x887660.
  Removal compacts the holder's pointer array at +0x26c. Zero count clears bit 13 at +0xc and invokes holder slot +0x40.
  For uGUIResourceOwner (vtable 0x176c620) this is 0x1ebb4. It changes low-three-bit states 1 and 2 to 3.
  This requests removal. Its deleting destructor 0x544ae0 frees through allocator slot +0x34. The dispatch timing remains unproven.
- **Texts.** `0x55bc7c(*0x1899220, file, id)` returns 0 when message file `file` is not loaded; file 14 (shop) is loaded in the village and hub and not in a quest. The text setters `0x56ea08` / `0x56e808` reach `0x547564`, which clears the text for a null `char*`, so a missing text is blank, not a fault.
- **Texts are copied.** `0x547564` hands the string to the holder's setter: `0xa55228` (cGUIObjMessage), `0xa562fc` (cGUIObjText), `0xa3f740` (cGUIInstMessage) or `0xa40f88` (cGUIInstText). The setter frees the old text and parses the string with `0xa418c4` into a list of glyph nodes. It keeps no pointer to the string.
- **Text exceptions.** The help bar's setters `0x642b6c` and `0x6431bc` format into a 512-byte stack buffer, so a help line is cut at 511 bytes. The button guide `0x644c34` keeps the label pointer.
- **Example, `cUIOShopCmnWindow`** (the smithy's four-row Req. Materials window: vtable `0x176e640`, DTI `0x189a7d8`, 84 bytes, layout `<lang>\GUI\04_lobby\shop\shop_cmn_win`, file IDs `0xf4cd` + 3 per language).
  - It draws while `+0x50 & 1` and clears it.
  - It reads four records behind the pointer at `+0x4c`, record i at `+4 + i*0x14`: {u32 color, u16 icon, u8 present, u16 needed at +8, u16 owned at +0xa, u32 0, `char*` name}. Owned below needed turns the row red.
  - Titles are file 14 ids 0x1d and 0x99, into instance 1 parts 1 and 2.
  - The smithy fills the block in `0x6fa3d8` (color `0x560d3c(palette, itemData +0x19, 1)`, icon itemData `+0x18`). The three-row upgrade variant is `cUIOShopSmithMaterial` (`0x176ef7c`, layout `shop_prcsn`).

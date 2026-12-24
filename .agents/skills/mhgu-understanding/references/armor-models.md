# Hunter armor: files, loading and drawing

What the game does to put an armor piece on a hunter, from the archive on disk to the model on screen. Offsets are main-relative, 1.4.0. "Bytes" was read from the executable or real files, "run" was seen in the game, "inference" is unchecked.

## Armor archives

- One archive per part and armor number: `nativeNX/arc/player/com/{f|m}/NNN/{helm,body,arm,wst,leg}.arc` (female 571 numbered folders, male 565, numbers 1 to 747; `f/vo` and `m/vo` hold voices). Count 5,320 part archives in the 1.4.0 RomFS.
  Including the 48 voice archives gives 5,368. ARC layout: [File layouts](file-formats.md#file-layouts).
- Entry names: `player\mod\{f|m}\plNNN\{f|m}_PARTNNN<rest>`, for example `player\mod\f\pl001\f_body001` (model and material share the name, the type tells them apart) and `..._BM` textures. Shared textures live in `player\mod\common\` (`f_skin_BM`, `m_skin_BM`, `env_p000_BM`) and appear in many archives. Bytes, every armor archive.
- Types (DTI id = the ARC type word; names from the DTI index):

  | Type word | Class | Ext | In which parts (1.4.0 counts) |
  | --- | --- | --- | --- |
  | `0x58a15856` | `rModel` | MOD | every part (helm 1081, body 1079, leg 1072, arm 1061, wst 1027) |
  | `0x2749c8a8` | `rMaterial` | MRL | beside every MOD |
  | `0x241f5deb` | `rTexture` | TEX | 17,862 entries |
  | `0x66c89ed2` | `rPlayerPartsDisp` | | helm only, 1081 |
  | `0x535d969f` | `rCnsTinyChain` | CTC | helm 374, wst 220, body 172, arm 20 |
  | `0x0026e7ff` | `rChainCol` | CCL | helm only, 153 |

## How a piece is requested

- `0x2875c0(hunter, part, model)` is the only direct request of kinds 42 (male) and 44 (female); parts 0..4 are body, arm, wst, leg, helm. It calls `0x27b34c(hunter, part + 16, kind, part, model)`, which releases the slot's old request at `hunter + 0x2644 + slot * 4`, calls `0x1529a8(manager, kind, ...)` and stores the new archive there. Its callers `0x2899fc` and `0x28a30c` store the real model at `part + 0x137c` first, so the model argument of `0x2875c0` changes only which archive loads. Bytes.
- `0x15339c(self, out, kind, part, model)` formats the path after `arc\` that `0x1529a8` builds: kind 42 `player\com\m\%03d\%s`, kind 44 `player\com\f\%03d\%s`, `part` indexing the names at `0x173e650`. Its `sprintf` site `0x153b60` (`add r0, sp, #12; mov r2, r8`, model in r8) is shared by both kinds. Bytes.
- `0x2899fc(hunter, slot, model)` changes one part (28 call sites in 10 functions) and returns 0 while the part's state at `+0x1378` is above 1. `0x287454` sets bit `slot` of hunter `+0x2460` for an empty slot, which uses the hunter's default model. Bytes.
- `0x287454(hunter, equipment)` equips one piece. Armor kinds 1..5 map to a slot (`0xdae68`, `0xdae90`). With no piece it takes `0x289f5c(hunter, slot)`, marks the slot empty (`0x28a0e8(hunter, slot, 1)` sets bit `slot` of `+0x2460`) and calls `0x2899fc`. With a piece it clears the bit and calls `0x2899fc` with the piece's model. Bytes.
- An empty slot's model, `0x289f5c`: a hunter's is `table[data+0x4d7]` from `0x16284c4` (60, 61, 62, 63, 70, 71, the inner wear), the same for every slot. A Prowler's empty helm (`0x27b918`, `+0x13cc` bit 3) is 0; its other slots read `0x15a04a8`. Bytes.
- The inner wear folders `player/com/{f,m}/060` to `063`, `070` and `071` hold only `body`, `arm` and `leg` archives. So an
  empty helm or waist slot requests an archive that does not exist. Bytes, 1.4.0 RomFS.
- `0x2899fc` reaches the request `0x2875c0` for a hunter (`0x289ad4`) and `0x2837fc` for a Prowler. So an empty hunter slot's model goes through the same request as a worn piece. Bytes.
- The hide pass `0x27bdd8(hunter, 1)` runs over parts 0..8 from `0x28857c(hunter, i)`, which is `+0x2384 + i * 4`. A set bit i of the u16 `+0x2464` clears that part's draw bit 11 of `+0xc`. So hide bit, part table index, `0x2899fc` slot and `0x2875c0` part are one number: 0 body, 1 arm, 2 waist, 3 leg, 4 helm, 7 and 8 the weapon. Bytes.
- Part fields: `+0x137c` the model it is changing to, `+0x1380` the installed model (`0x289670` moves it there and sets `+0x137c` to -1, so `+0x137c` is not the worn model), `+0x1378` the state. Bytes, run.
- The game loads an archive from any path under `arc\`, not only numbered folders: `arc\skins\FOLDER\PART` loads (run).

## How a piece is attached: file IDs

- The part state machine `0x288954(hunter)` moves each of the 9 parts at `+0x2384` at most one state per call. Its only caller, `0x27bb68`, calls it once per update while hunter `+0x13d0` is 3. States: 2 waits for the archive, 3 attaches (`0x288d10`), 5 installs (`0x289670`) and sets 7. 6 and 8 go idle through `0x28985c`. State 7 links parts 1 to 6's joints below 20 to the body (`0x94d770`), runs hunter vtable `+0xc8` (`0x27c354`) and sets 8. No state reads a timer, so a loaded swap takes several updates only because of the one-step rule. Bytes.
- `0x2899fc` sets the part to state 2 and clears bit 9 of hunter `+0x2500`, the parts-ready flag. `0x28866c` reads it (byte `+0x2501` bit 1) for the hunter's ready test, vtable `+0x88` (`0x27c664`). The visibility test `0x28e040` (vtable `+0x248`, through `0x27c2a0`) needs it, and the hide pass `0x27bdd8` then clears draw bit 11 of `+0xc` on the hunter and every part.
- `0x28a30c`, run once all parts are idle, sets `+0x13d0` back to 2 (`0x28a48c`) and bits 7 to 9 at `0x28a628`. The next `0x27b9c8` waits for the 35 archive slots, calls vtable `+0x150` and sets 3; `0x27c664` reads ready only with 3 and bit 9. Bytes; run: the hunter's draw word reads `0x4412` while a swap runs and `0x4c12` after.
- One hunter update runs `0x27b9c8` (the part steps), then the hide pass, then the body pose only while the hunter is drawn, then each armor part's joint pass and physics. Body part 0 is the hunter itself: its draw word is the hunter's. Run (order trace).
- The game's skin-part request (`0x152a74` to `0x152a90`) calls the manager in cell `0x2126a64` (vtable `+0x30`, `create(manager, dti, path, mode)`) with the rArchive DTI `0x2124df0` and mode 2, async. Vtable `+0x3c` releases one reference; `0x887660` is a thunk to it. `0x153078` counts an archive as still loading while bits 0 and 4 of `mState` (byte `+0x50`) are both clear. The loader thread sets bit 0 when the load succeeds (`0xbc7890`) and bit 4 when it fails (`0xbc78cc`). Bytes.
- `0x288d10(hunter, slot, part)`, called only from the part state machine `0x288954`, attaches the part's files and moves it to state 4. It finds the MOD by **file ID**, not through the archive. `0x286658(hunter, female, slot, model)` returns `table[slot] + model`. Then `sFestaFileLoader::getResource` `0x152960` looks the ID up in the file table `0x15a0ce0` (67,280 entries of `{~crc32(internal path), type}`) and finds the loaded resource. Bytes.
- MOD ID bases (`0x1628480` male, `0x162849c` female; body, arm, wst, leg, helm): male 2558, 4158, 5758, 7358, 8958; female 3358, 4958, 6558, 8158, 9758. Leather's female body is 3359. Every female armor MOD is in the table. CTC (`0x286694`), CCL (`0x286808`) and the helm's `rPlayerPartsDisp` (`0x286960`) are found by ID too, each resolver called only from `0x288d10`. MRL and TEX are not in the table. Bytes.
- A model gets its MRL by its own path (`0xb49854`), and an MRL gets its textures by the paths inside it, so those two need no file ID. Bytes.
- Consequence, run: renaming textures and the MRL's texture paths works (the MOD keeps `plNNN`). Renaming the MOD too makes every ID lookup return null, and `0x3071f8` stores the null at `part + 0x1384`. State 4 then skips installing the model, the armor is not drawn, and the game freezes at the save screen.
- So a piece under another name must be attached by hand after `0x288d10`. Find its MOD, CTC, CCL and display file by path hash with the resource manager's find. That is vtable `+0x38` of the object in cell `0x2126a64`; it never loads, and returns the resource with its count raised. Set them with `0x3071f8`, `0x307238`, `0x307278` and hunter `+0x23a8`. Run.
- A body piece that makes the helm follow its model (`0x28a30c`) reaches the same request, by `b 0x2875c0` at
  `0x28a660`. Bytes. Open: whether a replaced model shows there with the helm slot empty needs a run.

## Loading and sharing

- `rArchive::load` `0xb39f58` reads the table (`count * 0x50` bytes) and passes each row's own internal name down; the archive's own path is not part of the key. `sResource::precreate` `0xbca058` and `create` `0xbca65c` drop one leading `\`, collapse doubled `\`, take `MtCRC::getCRC(path, -1)` (no case folding) and key the resource by `{crc, dti id}`. A live match whose `mState & 0x50` is 0 gets `mRefCount + 1` and is returned, and the new archive's bytes are not used; `decodeProc` `0xbc790c` never decodes over a loaded resource. Bytes.
- An archive may list extra entries of known types. An entry of a type the game has no class for stops the rest of a blocking load. The async load leaves that slot empty and goes on (`0xb39f58`, decompiled).
- So two archives whose entries share a name share one loaded file, and whichever loaded first is shown. Anything that must show beside the original needs its own internal names. Bytes, inference for what the player sees.
- The path filter at `sResource +0x13040` can redirect any load, including to `savedata:` ([How the resource manager loads and shares files](file-formats.md#how-the-resource-manager-loads-and-shares-files)).

## Material files (MRL, version 0x22)

- Header: `MRL\0`, version `0x22`; material count +8, texture count +0xc, texture table offset +0x14 (rows of 0x4c, nonzero type word at +0, path at +0xc), material table offset +0x18. Offsets are file-relative on disk; `rMaterial`'s load (`0xb4570c`, vtable `0x1792da4` +0x2c) relocates them after reading and loads each texture by its path through the manager's vtable +0x30. Bytes.
- Material rows (0x3c): class hash, name hash `crc(name) & 0x7fffffff`, block size, three render-state hashes, command info (count in the low 12 bits), a sort word, block offset at +0x34. A block is commands of 12 bytes `{kind in bits 0..3, value, shader object}`, then the constant buffers they point to. Kinds: 0 option, 1 buffer (value is its offset in the block), 2 sampler, 3 texture (1-based texture row). A shader object's top 20 bits are `~crc32(name) & 0xfffff` of a name in `nativeNX/system/app_shader/AppShaderPackage.mfx`. Bytes.
- `nDraw::MaterialConstant` ignores the scene's light. The 5,320 numbered armor archives contain 18 rows of this class across 18 parts. `nDraw::MaterialStd` is the lit one. An unlit material's `CBMaterial` `fReflectiveColor` is 1, which the lit shader's cube map turns to chrome. `CBMaterial` starts with `fDiffuseColor` (inference from the shader package's field order). Bytes, run for the look.
- Class hashes use the name-hash formula: `nDraw::MaterialStd` `0x5fb0ebe4`, `nDraw::MaterialConstant` `0x23823d1b`. A render-state hash keeps `~crc32(name) & 0xfffff` in its top 20 bits: `BSSolid` `0x62b2d186`, `BSBlendAlpha` `0x23baf188`, `DSZTestWrite` `0xb81391b9`, `RSMesh` `0x108cf1c2`. Bytes.
- The sort word (row +0x1c) is `0x8c800000` on 12,396 stock armor rows, the most common. `0x91900000` is on 37, mostly `XfBA` (see-through) materials. Ported skins' `_skin_` row is `BSBlendAlpha` with `0x91900000`. Bytes.
- Every stock armor row that blends (71 `BSBlendAlpha`, 8 `BSAddAlpha`) uses `DSZTestWrite`: it writes depth while blending. So a part pixel that is only partly opaque hides whatever is drawn behind it later. Within one mesh that can be the mesh's own far side, and the color behind shows instead. Bytes, 1.4.0 RomFS; run on MHGU Recomp with a ported skirt, Unlit and Shaded alike.
- The third render state is the rasterizer state. Stock female armor rows use `RSMesh` (`0x108cf1c2`, back faces culled) on 7,636 rows, `RSMeshCN` (`0x923331d0`, no culling) on 169 and `RSMeshBias1` to `RSMeshBias12` on the rest. `RSMeshCF` is in the shader package but on no such row. Bytes, 1.4.0 RomFS `player/com/f`.
- `DSZTest` (depth test without write) is on 4,668 stock rows, nearly all blended stage, weapon and Palico materials, `nDraw::MaterialConstant` included. No stock armor row uses it. Bytes.
- A model drawn with that row is missing from the depth prepass: the screen shadow mask at its pixels holds the shadows on the ground behind it, other models' and its own. Its color state has blending on (`nvnColorStateGetBlendEnable`). Run on MHGU Recomp, with screenshots of the mask.
- The two stock armor examples with command info 0x206dc00c include the f/741 helm. The upper 20 bits are 0x206dc.
  Each block has 12 commands, CBMaterial (128 bytes) and $Globals (320 bytes), totaling 592 bytes.
  The other 16 constant rows have command info 0x200dc00d, 13 commands and 608-byte blocks. Bytes.
- The order: FUVTransformPrimary, CBMaterial, FUVTransformSecondary, FUVTransformUnique, FUVTransformExtend, $Globals, FAlbedo, tAlbedoMap, SSAlbedoMap, FUVAlbedoMap, FTransparency, FAmbient. Bytes.
- In `rMaterial`'s load, `0xb4576c` reads the whole file into `[r8, #0x64]` (`r6` bytes). `0xb45770` is the first instruction after the read, before the magic check and the relocation. No branch reaches `0xb45770`..`0xb45778`. Bytes.
- The relocated file stays at `rMaterial +0x64` until unload, with each texture row's `rTexture*` at row +4. The unload (vtable `0x1792da4` slot `0x3c`, `0xb455d0`) releases those textures, frees the file and stores 0 there. Bytes.
- `cResource::mPath` is inline at `+8`, up to `mRefCount` at `+72` (getter `0x8875f0` is `add r0, r0, #8`). Bytes.
- Lit and unlit materials use the same 12-byte command for each of these names. Option values: FAlbedoMap `0xa826a57e`, FAlbedoMapColorOnly `0x9e8c857f`, FTransparencyAlpha `0x8e54a573`, FTransparencyAlphaConstant `0x3ef66776`. Bytes.
- Ported skins drawn only with lit materials wash out under lamps and bright areas; the same materials drawn unlit with this block look right, alpha cutouts included. Run, MHGU Recomp.

## Chain physics and collision

- CTC v0x16: a 0x3C header, then 80-byte chain records and 96-byte node records. The header holds the chain count at +0x10, the node count at +0x14 and the step time at +0x1C (1/60 s). Bytes, all 786 stock player CTC files.
- Header bytes +0x34..+0x39 are 1 in every stock file. Ported skins use 3 or 6 in the first three. The `uCnsTinyChain` DTI lists six u8 solver counts in this order: `mSolveScrColNum`, `mSolveMdlColNum`, `mSolveChnColNum`, `mSolveSelColNum`, `mSolveAngNum`, `mSolveStrNum`. That these bytes are those counts is inference.
- Chain record: node count, group word at +4, gravity float3 at +0x20, then damping, translation force, spring, wind, limit force, friction and reflect from +0x30. Names from the `cChainGroup` DTI and a third-party tool; bytes for the layout.
- Node record: bone id at +0, first-of-chain flag at +2, collision radius at +8 (5.0 in stock), a 4x4 rest rotation at +0x10, then angle limit, mass and elasticity at +0x50. Bytes for the layout; names from the same tool.
- A node's rest rotation points its first row at the next node, and the last node's is identity. A chain whose rest pose folds back on itself jitters every frame. Run.
- Stock chains have 2 to 4 nodes (470 of 2, 446 of 3, 4 of 4). Their most common values (damping 0.02, translation force 1.0, gravity -980) make chains of 7 to 10 nodes flail. Chains of 5 bones and an end node, damping about 0.4 and gravity -300 swing smoothly. Bytes for the counts; run for the look.
- Group word bit `0x04` turns collision on (`0x2304` against `0x2300`). It is set on chains in 66 stock body and 91 stock waist files. Bytes; the meaning comes from a third-party tool.
- CCL v`0x80618`: a 16-byte header (`CCL\0`, version, count, count * 64), then 64-byte capsules. A capsule has u32 1, bone a and bone b as u16 at +4, enabled at +8, a start offset from bone a at +0x10, an end offset from bone b at +0x20 and the radius at +0x2C. Bytes, all 153 stock helm CCLs.
- The game takes a CCL from the helm only: `0x288d10` asks for one on the helm, and `0x307278` stores it at part `+0x138c`. Bytes.
- A part's chains collide only with that part's own CCL. `0x289670` passes the part's `+0x1388` (CTC) and `+0x138c` (CCL) to `0x53a8a4` at `0x289818`. It runs in a later state of the part loader (`0x288aac`) than `0x288d10` (`0x288a7c`). Bytes.
- So a helm's capsules never stop the body's chains. A skin whose helm held leg capsules of radius 15 showed the same body chains as without them. Run, MHGU Recomp.
- A CCL set on the body part does stop the body's chains. The same leg capsules in the skin's body CCL bulged its coat and skirt. Run, MHGU Recomp, with Skin Loader attaching the body's CCL.
- The solver tests a chain group against the CCL at `0x9e593c` only when its group word has bit `0x04`, the chain unit holds a CCL (`+0xa8`, `mpModelColRes`) and `mSolveMdlColNum` (`+0x96`) is not 0. It then tests each node with a radius at node `+0x10` above 0, by its type byte at `+0xe` (1: `0x9eaf7c`, 2: `0x9eb200`). Bytes.
- A piece other than the body can carry its own strands and capsules: a skirt moved into a skin's waist piece, with its own CTC and CCL, drew and swung as it did in the body. Run, MHGU Recomp, with Skin Loader r143.
- In a piece other than the body, the game links every joint numbered 0 to 19 to the body's joint of the same number, whatever the stock piece carries. `0x288b08` and `0x2885a4` do it for slots 1 to 6, writing the link (`part + 0x136c`) at joint `+4`. On a Prowler only 0 to 14 are linked. Bytes.
- The link, `0x307120`, copies the body joint's world matrix each frame. It copies nothing when the body has no joint of that number. Bytes.
- Each piece's MOD has its own bone list and its own 256-byte table from joint number to place, where 255 means none. So the limit is 255 bones a piece, not a model: a five-piece set can hold more. Skins that repeat one full skeleton in every piece fill each piece alike. Bytes.
- Joints numbered 20 and up get no link, and `0x306e4c` sets bit 27 of `+0x4a8`, which makes the matrix pass `0x94e2a4` skip the joint's own rotation and offset. So in such a piece only physics moves them. Bytes.
- Without strands there, joints 20 and up stay where they were last: hair in a helm piece drew as a stripe to one far point. Run, MHGU Recomp.
- With only bit 24 in `+0x4a8`, the pass builds every joint from its resting offset and parent with `0x94e7b4`, then runs the links. The stored word is at `0x306e58`. Emulated with the game's code.
- After `0x306e58` these pieces run the motion step `0x94e224` (vtable `+0x4c`), the pass, then `0x94e250` (`+0x50`), which runs the pass again. The motion step changes only joints a playing motion has a track for, and only their rotation, scale and offset. With bit 27 set, neither pass builds a joint. So a joint built at `0x306e58` stays where it was put. Bytes: piece vtables `0x1751ee0`, `0x1752088` and `0x1752284`; hunters use the same two steps.
- A unit's update is vtable entry `+0xc8`: `0x306e4c` in the pieces, `0x27c354` in 22 hunter classes (the first vtable is `0x1746bd0`). The attach step calls it through that entry at `0x288bb0`. Bytes.
- So a joint in no strand can be moved without clearing bit 27. At `0x306e58`, copy its linked parent with the link's vtable `+0x18` as `(link, joint, part)`, write the joint's values, then call `0x94e7b4(part, joint)`. Strand joints are untouched. Emulated with the game's code, and run on MHGU Recomp with Skin Loader's faces.
- The strands of a piece are one constraint unit, `uCnsTinyChain` (vtable `0x178e2a8`), kept at part `+0x1114`. It hangs on the piece's joints through the same list as the copies from the body: `0xc748d4` calls `0x9f5104` for the first joint of each strand that is on (strand byte `+0x18`). Each call first takes the unit off its last joint. Decompile.
- `0x53a850` in the update only attaches that unit again when part `+0x1118` is set. It moves no strand. The unit's own move, vtable `+0x24` (`0x9edde0`), ends in `0x9eebec`, which queues a solver job for each strand that is on. Bytes.
- A strand (`cChainGroup`, vtable `0x178e258`) has its node count at `+0xc`, its node pointers at `+0x10`, its links to joints at `+0x14` and its on byte at `+0x18`. A node's joint number is at `+4` and its matrix at `+0x70`. The unit holds its strand count at `+0x64` and their pointers at `+0x68`. Bytes.
- `0xc74140(strand, 0)` turns a strand on: it links every node to its joint. `0xc740dc(strand, 0)` turns it off: it unlinks them and clears the on byte. `0xc748d4` turns every strand on again, so an off strand stays off only until the next attach. The solver skips strands that are off. Bytes.
- In the pass, after `0x306e58`, the link of each node copies the node's matrix onto its joint (`0x9e4ca8`). So a joint in a strand that is on always ends where the strand is, whatever was written before. Emulated with the game's code: a bone posed at `0x306e58` moved only once its strand was off, and the other strand swung on. Run, MHGU Recomp.
- That is why a bone in no strand stays behind there. Skirt vertices with up to 0.12 of their weight on two thigh helper bones drew as long stripes. Folding that weight onto the thigh joint fixed them. Run, MHGU Recomp.
- A waist model carrying every joint once drew whatever hung from joint 2 stretched to one far point. The link covers joint 2, so the cause is open; helper bones under it are the likely one. Run for the look; the cause is inference.
- The hunter unit is its own body part: the links of parts 1 to 6 copy from it (`0x288b08`), and its destructor clears part 0 without freeing it (`0x27c45c`). Bytes.
- In the body, the pass builds each joint from its rotation (+96), scale (+112) and offset (+128) times its parent (`0x94e7b4`). The hunters' own step is `0x27c354`: physics, motion blend, a class function at vtable `+0x268`, then `0x94e250`, whose pass builds every joint, hair included. A value written to a joint at `0x27c394` is used the same frame. Bytes; emulated with the game's code.
- Split third-party skins carry the same skeleton in every piece they use, each with the same strands: 11 of 12 read, such as Frieren with 243 joints and 34 chains in body, helm and arm. Their legs carry no strands. Bytes.
- Only nodes are tested, so cloth between two strands passes through a capsule that fits between them. On a ported coat whose strands sat 22 to 30 units apart at the thigh, the leg went through the cloth while the strands bulged. Bytes for the loop; run for the look.
- A body CCL can hold many capsules, though every stock CCL holds one. A skin's body CCL held 101: 11 around the limbs and torso, and 90 small ones in rows along the torso's front and back. It loaded, and pigtails with a node every 5.2 units stayed off the chest at idle. Run, MHGU Recomp, with Skin Loader r143.
- Stock skirts follow the legs by weight, not by collision. In the female waist models' 4-weight meshes, 2459 of 9500 vertices on strand bones also carry thigh or knee weight. The median thigh share is 0.30 to 0.75 in f/454, 707, 359, 334 and 521, and nearly all such vertices lie below the top of the thigh. Bytes.
- A ported skirt given 0.6 thigh weight below the top of the thigh no longer let a running leg through. Giving each vertex to its nearest thigh stretched the skirt's center in a wide stance. Run, MHGU Recomp.
- The hunter's joints 0 to 19 have no rest rotation, so an offset is a position minus the joint's. Inference.
- Stock helm CCLs use only joints 0 to 4. Stock helm models can carry as few joints as 2, 3 and 4 (f/001). Whether a capsule on a joint the helm model lacks works is open.

## Hunter skeleton and motions

- Player motion files are LMT v67: `LMT\0`, u16 version `0x43`, u16 slot count, then u32 animation offsets from +8, where 0 is an empty slot. An animation header is 0x40 bytes: track table at +0, track count at +4, frames at +8, event block at +0x34. A track header is 0x24 bytes: buffer type, usage, joint type and bone id, then weight, buffer size at +8, buffer at +0xc and its reference frame at +0x10. Layout from `references/MHGU-Definitive-Edition/tools/lmt.py`; the bytes are all 40 player LMTs in `nativeNX/arc/player/**/*.arc`.
- Those 40 files hold 7491 slots and 2169 animations that are not empty. In every one of those, only bone 0 has a usage 1 track, exactly one per animation. Every other bone has usage 0 tracks only, over bones 0 to 21. Bone 255, which is not a joint, carries usage 4 in 2169 tracks and usage 3 in 55.
- Usage 0 means rotation and usage 1 means position, from the bytes: all 39913 usage 0 reference frames are unit quaternions, and the usage 1 references are joint positions, y from -65.0 to 171.6. What usage 3 and 4 mean is inference from MT Framework tooling.
- So the game overwrites the hip joint's position each frame, and every other joint's offset comes from the model's own bone table. A skin whose hip joint sits below the hunter's floats by that distance. A skin that keeps the hip joint and starts shorter legs 20 units below it stands on the floor. Run, Eden.
- A key's packed value decodes as `(code - 8) / (2^bits - 16) * extent + offset`. The track's bounds hold the four extents, then the four offsets. Bytes, the decoder at `main+0xafee00` to `0xb00220`. Decoded this way, every rotation key in the player files is unit length within 0.0016.

| Buffer type | Key bytes | Fields, lowest bit first |
| --- | --- | --- |
| 1, 2 | 12 | Three floats. Type 2 is a rotation, with w from the unit length |
| 4 | 8 | x, y, z of 16 bits, scale 65520; 16-bit frames |
| 5 | 4 | x, y, z of 8 bits; 8-bit frames |
| 6 | 8 | w, z, y, x of 14 signed bits over 4095, no bounds; 8-bit frames |
| 7 | 4 | w, z, y, x of 7 bits; 4-bit frames |
| 11, 12, 13 | 4 | x, y or z of 14 bits, then w of 14; the other two are the offsets; 4-bit frames |
| 14 | 6 | 11 bits each in x, y, z, w order over three u16; 4-bit frames |
| 15 | 5 | 9 bits each in x, y, z, w order over bytes; 4-bit frames |

- In types 14 and 15 a field that crosses a word or byte keeps its high bits in the earlier one. Type 14's y is bits 11 to 15 times 64, plus bits 16 to 21. Bytes.
- A key's frames count to the next key. A track with no buffer holds its reference frame throughout. The animation's `+0xc` is the loop frame, and -1 plays once. Bytes, all player files; the meaning of -1 is inference.
- The hip's position counts from the floor, not from the hip: idle holds it near 101.8. Bone 255's usage 4 is the root's travel: the run `co_0[4]` ends 377 units forward. Bytes for the values, inference for the meaning.
- `w15` files animate the Prowler and have no leg tracks: 260 of the 2169 animations. Bytes.
- Model units are centimeters. Rathian's body model (em001_00) is 1660.1 long against its 1654.3 cm base size, and Rathalos's (em002_00) 1714.8 against 1711.3 (Kiranico). Bytes for the lengths.
- A female hunter stands 173.1 cm: the leg model's sole at -105.0 to the top of the default hair f_hair000 at 68.1 (face f_face000 tops at 67.4). The male hunter's default hair m_hair000 tops at 70.3, so 175.3 cm. The female hairstyles top at 67.5 to 86.8. Bytes: the MOD header box, which matches the decoded vertices of every model that decodes.
- The female and male body models of sets 001 and 041 carry the same 19 joints of 0 to 19 (no joint 13), at the same rest positions. Bytes. So one skin's joints fit either gender's skeleton; how a skin looks on the other gender is open.
- Female hunter f/001: the body model spans y -107.0 to 70.1 (177.1 units), but only 29 of its 1993 vertices lie beyond -100 or above 60, so that span is not her height. The leg model's sole is at -105.0. Joints (hips at 0): head 50.9, hand 37.0, knee -58.6, ankle -94.6. Bytes.
- Its collarbone rises: shoulder joint 5 at (3.0, 35.0), upper arm 6 at (16.5, 37.0), so 2.0 up over 13.5 out. Bytes. Two third-party f/001 skins rise 1.6 and 2.0, and a third is level.
- Skins whose collarbone fell about 2 units (rigs with a sloping clavicle) showed shoulders lower than the source art in game. Tester, Recomp. That a motion turns the stored offset, so the slope carries into every pose, is inference.
- Raising such a collarbone to the full f/001 rise also tilts the skin on top of the shoulder. On a model that is flat on top of the shoulder, the tester saw the arm's joint end above the collarbone. Two models that slope down there looked right, and half the rise looked right on the flat one. Tester, Recomp.

## Model sizes

- A female armor set's five models together hold 4,225 vertices (f/001) to 12,623 (f/681), median about 6,900, over 572 sets. HD Project's armor models are byte for byte the vanilla ones; it changes textures only. Bytes, 1.4.0 RomFS and the installed HD Project.
- A monster's own body model (`enemy\emNNN\emNNN_NN\mod\emNNN_NN` inside `enemy/emNNN_NN.arc`) holds 2,104 to 16,590 triangles over 93 models, median 7,573. The one outlier is em087_00 at 37,863. The same archives also pack shared effect models, so count only the body entry. Bytes.
- Heavier player models draw in game: a 25,804-triangle skin ran in Eden. The engine's real limit is unmeasured; the skin exporter refuses more than 20,000 by choice. Run.

## Textures in armor

- Part color maps are DXT5/BC3 (TEX format byte +0xd `0x17`); `_BM+A` masks are BC4 (`0x19`). Data is the last `u32 @ +0x10` bytes, 16-byte blocks in the Switch block order; a block's two RGB565 end colors are at +8 and +10, so scaling those changes color without decoding. TEX header: [Resources and tooling](file-formats.md#file-layouts).
- Changing color at load: `rTexture`'s load `0xb51464` reads the pixel buffer with `MtStream::read` (`0xb5189c`, buffer r5, size r6). It builds the GPU texture after (`0xb0804c`, `0xb0915c`), so code at `0xb518a0` sees every 2D texture's pixels once. r10 is the header from +4 (`[r10, #8]` the format word), the `rTexture` at `[sp, #0x2c]`. Textures already loaded keep their pixels, so a change shows only after the game frees and reloads them. Bytes, run.

## Which hunter is which

- Hunter `+0x13c8` is the creator's type: 0 the quest hunter, 1 the village hunter, 2 and 3 the shared preview (`0x2761e0`, `0x2762a0`; the save screen and the smithy use type 2), 4 and 5 menu and village copies (below). Vtable `+0x164` is female. Bytes, run for types 0, 1, 2.
- Types 4 and 5 are menu copies, not cutscenes. `0x27632c(sPlayer, n)` makes type 4 and `0x2763c4` type 5 from the data block `sPlayer + 0x363c + n * 0x560` (n 0..6, the blocks after the members' and the preview's `0x30dc`). Type 4 then copies two values from the local live hunter (vcalls `+0xa0`, `+0xa4`). `0x27697c` also makes 2..5. Bytes.
- Who reaches them, by caller chains to a DTI vtable slot. Type 4: `cUIOGuildCardEdit`, `cUIOGuildCardView`, `cUIONetworkRoomList`, `uUICave`, `uUIGuestHunterResult`, `uUIKitchen`, `uUIOtomoBoard`, `uUILobbyStartMenu`, and the scenes `aVillage02` and `aVillage07Offline`/`Online`. Type 5: `uUIOtomoBoard`, `uUIOtomoExercise`, `uUIGuestHunterResult`, `uUILobbyStartMenu`, `aVillage05`, `aVillage07`. `0x27697c`: `uUIItemBox`, `uUIOtomoBoard`. Bytes; which unit each screen draws is not run-checked.
- The creator `0x275a68` sets `+0x13cc` bit 0 only on the local unit, before its armor loads; bit 3 marks a Prowler ([Palico gear](palico-models.md)). It writes the member index at `+0x1051` and stores the unit at `sPlayer + 0x1c + member * 4`. So a type 0 or 1 hunter without bits 0 and 3 is another player's. Bytes.
- A type 2 or 3 preview is the save screen while no local live hunter exists, and the smithy's otherwise. Bytes, run.

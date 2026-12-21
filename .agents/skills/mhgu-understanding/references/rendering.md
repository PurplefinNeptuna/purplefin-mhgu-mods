# Rendering: NVN table, shaders and post-processing

Offsets are main-relative, MHGU 1.4.0. Each fact names its source: bytes, a translated shader, or a run.

## The NVN function table

- The game calls NVN through a table of 478 pointers at main+`0x191f700`..`0x191fe78`, in BSS (writable). Its loader fills it at startup in the order of the game's `nvn*` name strings (main+`0x154b65b`..`0x1571bb6`). Bytes; slot names fit one base for 22 slots taken from a working Recomp plugin.
- Slots used so far: `nvnCommandBufferBeginRecording` `0x191fc48`, `BindProgram` `0x191fc78`, `BindUniformBuffer` `0x191fc84`, `BindTexture` `0x191fc9c`, `DrawArrays` `0x191fcd0`, `DrawElementsBaseVertex` `0x191fcd8`, `UpdateUniformBuffer` `0x191fd9c`, `nvnTexturePoolRegisterTexture` `0x191f870`, `nvnQueuePresentTexture` `0x191f7c8`. The memory pool, buffer and texture builders' `SetDevice` are at `0x191f820`, `0x191f8a4` and `0x191f8e8`.
- Slot k is main+`0x191f700` + 4k for the k-th name: `SetViewport` 387, `SetDepthRange` 392, `SetPolygonOffsetClamp` 407, `BindDepthStencilState` 347, `nvnDepthStencilStateGetDepthFunc` 311, `BindColorState` 344 (`0x191fc60`), `nvnColorStateGetBlendEnable` 264 (`0x191fb20`). Bytes.
- The game takes NVN floats in VFP registers (hard float). A soft-float plugin needs an assembly thunk for them.
- On MHGU Recomp the entries are the host's own stubs; on Eden they point into the game's NVN driver code. Run (Recomp and Eden).
- In gameplay the game draws only through `DrawArrays` (full-screen and 2D) and `DrawElementsBaseVertex` (models). It never calls the instanced, indirect or plain `DrawElements` entries, `BindUniformBuffers`, `BindTextures` or `UpdateUniformBuffer`. Run.
- A texture handle's low 20 bits are its texture pool slot. `rTexture +0xd0` (`mpTexture`) points to an `nDraw::Texture`, whose word at +0x34 is that slot. Run: a skin's albedo slot is the one its draws bind.
- The game hands out texture pool slots in rising order, up to at least 8417 (run). A tracker that follows fewer slots misses later textures.
- Uniform buffer and vertex addresses are 32-bit CPU addresses on MHGU Recomp and 64-bit GPU addresses (unreadable) on Eden. Run.

## Shaders

- The compiled shaders are `nativeNX/sa/NX/root.arc`, entry `sc\NX\root` (type `rShaderPackage`, `SPK\0`, 6311 programs). Its first 0xdf20c bytes are tables, the rest code. `AppShaderPackage.mfx` holds names and constant-buffer layouts only. Bytes.
- Each shader in the code part is a blob: a 36-byte header (package hash twice, total size, a count word, 0, 0, control size, code size, control size), the GLSLC control section, then the code. 12613 blobs: 6310 vertex, 6303 fragment. Bytes.
- Code is a 0x30-byte NVN header (only the magic `0x12345678`), the 0x50-byte Maxwell SPH, then instructions. Every fourth 64-bit word is a scheduling word. Bytes.
- SPH word 6 is the input mask: 4 bits per vertex attribute, or 2 interpolation bits per component in a fragment shader. Word 13 holds vertex outputs: position at bits 12..15, generic k at bit 16 + 4k. Word 18 is the fragment color output mask. Bytes, compared across variants.
- Control section fields: code end +0x6f8, embedded constant size +0x6fc and offset +0x700 (from the code start), total code size +0x704, register count +0x70c. Base Color's embedded constant is 0.001 at code +0x200. Bytes. The Base Color fragment's alpha is the texture's alpha times `cb4[3].w`, and it discards a pixel whose alpha is below that 0.001. Translated shader.
- Base Color's vertex programs (code offsets in the package) read only position (attribute 0) and UV (2 or 3): none, 1, 2, 4 or 8 bones, fetched as matrix rows from a texture. No normal. They are straight-line: the only branch is the self-branch after EXIT. Bytes and translated shaders.
- MHGURecomp's `cache/programs.bin` keys each drawn program by its code hash (`code_hash` in its `exec.c`), which ties a cached program to its package bytes. Bytes.
- In memory, the package resource is at `*(*(main+0x2126afc) + 274748)`. Record i is 18 words at data word 4106 + 18 i: fragment shader object at [9], program object at [14] (its NVNprogram at +8). A shader object has vtable main+`0x1837710`, code at word [22] and its GLSLC control section (magic `0x98761234`) at word [24]. Run on both hosts.
- On Eden the code is GPU memory; the control section is CPU memory on every host. Run.
- A loaded control section is not inside its package blob: no Base Color shader had the blob header before it
  and its code after it, on MHGU Recomp, Eden or Ryubing. The code has to come from `root.arc`. Run.
- NVN uniform binding i appears as `cb(i+3)` in translated shaders.
- The unlit material's shader ("Base Color", FNV-1a 64 over 0x300 bytes `0x96F18A048B1BCADB`, 29 copies) computes `rgb = texture.rgb * cb4[3].rgb * cb3[0][0]` and `a = texture.a * cb4[3].a`, discarding below 0.001. It reads nothing else from `cb4`. Translated shader.
- Its control section (FNV-1a 64 over 0x704 bytes) is `0x966a06f682cc5c7f`. Two full-screen post shaders share it. Bytes.
- The first 0x704 control bytes do not name a shader: the 12613 blobs have 184 such prefixes. The whole 0x848-byte
  section does (12605 distinct, none shared by two codes). Bytes.
- On a skin draw `cb4[3]` is 1, 1, 1, 1, and material-file constants (`fDiffuseColor`, `fConstantColor`, `fEmissionColor`, `fAlbedoColor`) do not change it. Run and tester.
- `cb3[0]` is `CBHDRFactor`: compress encode 0.5, decode 2.0. The scene buffer stores color times 0.5. Run.
- Base Color multiplies by `cb4[3]` and then `cb3[0][0]` before its EXIT. Code added there sees the texture color
  times both. A step that is not a plain multiply, such as a screen blend or a brightness test, must divide them out
  first. Translated shader.
- The game shades sRGB-encoded colors. Its render targets are RGBA8, and MHGU Recomp decodes the graded frame as sRGB
  to make HDR (`references/MHGURecomp/docs/HDR.md`). Source: Recomp's docs; the skin textures' formats are not
  checked. Inference. A color tuned in linear light, multiplied into the game's colors, needs encoding to sRGB first.

## Post-processing

- Pass order in a gameplay frame: bloom extract (the scene before grading), grading, bloom (additive), `uMhFilter` gradient overlays, then 2D. Run on Recomp.
- Grading shader: `out = pow(max(0, w * (c * M + t) + (1 - w) * c), gamma)`, M rows `cb4[0..2]`, t `cb4[3]`, w `cb5[0].w`, gamma `cb6`. Translated shader. w and gamma were 1.0 in every area seen. Run.
- `uColorCorrectFilter` (DTI vft `0x178a3e4`) rebuilds its matrix at +0x750 (16 floats) in vtable slot 0x24 (`0x8c6f68`). It starts at identity and multiplies in each enabled corrector with a nonzero type (16 at +64, 64 bytes each; type +0x14, factor +0x20). The uploaded matrix equals it in every area seen. Bytes and run.
- Corrector types, with k = 2 * factor (`0x8c51a0`, jump table `0x8c51dc`):

| Type | Matrix |
| --- | --- |
| 2 | contrast around 0.5: `c' = (c - 0.5) k + 0.5` |
| 4 | per-channel saturation around the RGB mean (weight 1/3) |
| 5 | saturation by factor.x around luma 0.29891, 0.58661, 0.11448 |
| 6 | per-channel level: factor above 0.5 gives `c (1 - t) + t` with t = 2 (factor - 0.5), else `2 factor c` |

- The 242 area schedulers (`stage/mNN?/aNN.arc`, `sdl\mNNaNN?-f`) use types 4 (231), 2 (169), 6 (44) and 5 (2). m05d a02 animates a type 6 corrector 0.5, 0.7, 0.52, 0.5 over 361 frames. Bytes.
- Bloom extract keeps the brightest channel's excess over `cb4[0].w` (1.0) of `rgb / a * cb3[0].w * cb3[0].z`. Bloom adds the blurred result times its color (`uBloomFilter +96`, threshold +116). Translated shaders and run.
- `uBloomFilter` is DTI vft `0x178a484`, 192 bytes. Of the 240 area schedulers, 205 start `mThrethold` at 0.9; m01d a06 keys 0.1 throughout and m01n a10 ends at 0.1. m01d a06 keys `mBloomColor` 0.15; 19 areas start it with a channel at 1.0. Bytes.
- `uMhFilter` (vft `0x177b164`) draws a full-screen quad in vertex colors. Its corners are `mColor[4]` at +48 (R in the low byte; 0 and 1 top, 2 and 3 bottom). Its span is `mTopPos` +68 to `mBottomPos` +70, in rows of 256 from the top. Its blend is `mBreandState` +64. Run: the drawn colors and spans equal these.
- Blend state 15 multiplies by `rgb + 1 - a` (DST_COLOR, ONE_MINUS_SRC_ALPHA); 0 adds `rgb * a` (SRC_ALPHA, ONE). Run. Quest map overlays multiply red by up to about 1.33 and can darken the screen's bottom band to about 0.25.

## Finding the filters

- `sUnit` (cell main+`0x2126f48`) has 32 move lines of 24 bytes from +0x1c. A line's first unit is at +0xc, a unit's next at +0x14 (`sUnit::registerUnit` `0xc067ec`). A unit's class is its vtable (DTI `vft`). Bytes and run.
- Each area's scheduler sets its lights, `uMhFilter` top, middle and bottom, `uColorFog`, `uBloomFilter`, `uColorCorrectFilter` and `uStableShadow`. Many animate within an area. No area uses `uToneMapControl`. Bytes.

## Lights and shadows

- `uStableShadow` (DTI vft `0x178c980`, 400 bytes): `mpDepthMap` +48, `mpTargetLight` +108, `mTargetLightEnable` +112, `mLightDir` +352, `mShadowAttn` +124, `mDeferredShadow` +302. DTI.
- The shadow projection (main+0x9788b8) has x and y rows 1 / +80 and 1 / +84 and depth row
  1 / (1 - (`mShadowViewDistance` +72 + `mBackforwardViewDistance` +96)) (main+0x978b80). Bytes.
- `mShadowDepthBias` (+180) above 0 picks a shader variant (main+0x96e8c4). The game's rasterizer state calls
  `nvnCommandBufferSetPolygonOffsetClamp` with factor +48, units +40 (an int) and clamp +44 (main+0xbc16f4). Bytes.
- The target light is a `uInfiniteLight` (vft `0x178b774`) or `uFestaInfiniteLight` (vft `0x176bfe0`), direction `mDir` at +960. DTI and run.
- `mDir` points from the scene toward the light, in a world where y is up. A daylight village logged -0.58, 0.79, 0.18 and -0.78, 0.62, 0.11. Ground shadows fall away from it. Run and tester.
- With the target light off, `mLightDir` read 0, 1, 0 on the same run. Run.
- Of 2097 distinct fragment shaders in `root.arc`, 49 sample with a depth compare, and none of those reads the pixel position. Bytes.
- 1016 read the pixel position (`gl_FragCoord` xy over the render scale), and all 1016 use texture binding 0. Bytes.
- In soft particles, binding 0 is scene depth (0x1c38740). Translated shader.
- In lit materials such as 0x2a6a56c, binding 0's channels are max'd with `cb9[1]` y or z, then scaled by `cb8[0]`. Translated shader. Inference: binding 0 there is a deferred screen-space shadow mask.
- A gameplay frame starts with four render target changes. Run on MHGU Recomp, village and a daytime quest:
  1. Depth only, 1024x3072 `DEPTH32F`.
  2. Depth only, screen-sized `DEPTH24_STENCIL8`.
  3. Screen `RGBA8` color with that depth; the most drawn slot 0 handle uses sampler 0x640.
  4. Screen `RGBA8` color with that depth. Characters draw here, and slot 0 is mostly texture 832 (handle `0x12000340`).
- Inference: these are the shadow map, the depth prepass, the shadow mask, and the main pass.
- The shadow map holds three 1024x1024 cascades: a hunter's shadow draws set viewports at y 0, 1024 and 2048. Run on MHGU Recomp.
- Those draws use depth test 4 (`NVN_DEPTH_FUNC_LEQUAL`), and their command buffers set no depth range. Run on MHGU Recomp.
- Quests on that run read `uStableShadow` +72 as 10000, +96 as 6000, and +80 and +84 as 1000. Run on MHGU Recomp.
- A 256x1 `RGBA8` pass with no indexed draws can come first.
- Texture 832 is the screen shadow mask. Its blue is about 1 where the sun is blocked and about 0 in sun. It covers characters' own pixels, including a hunter's own back and a monster's shadow over a hunter. Run on MHGU Recomp, with screenshots. No mask is drawn in a village house. In the village, a hunter behind a large NPC takes no shadow from it, in stock armor too, and the mask at the hunter's pixels holds none. Run on MHGU Recomp, with screenshots.
- In the shadow map pass, a model's draws reuse the index buffer, base vertex and index count of its main pass draws.
  Two head draws in the main pass matched four to six shadow map draws per frame. Run on MHGU Recomp.
- 49 distinct fragment shaders in `root.arc` sample with a depth compare, each with exactly 4 such fetches. The most
  common, code `0x1b96474`, has 41 copies. Bytes.
- `0x1b96474` writes one shadow amount to all four channels. Translated shader:
  - Generics 0, 1 and 2 hold one cascade's coordinates each (x, y, depth). It takes the first that fits its tests
    around y 1/6, 1/2 and 5/6, so the cascades fill thirds of the shadow map.
  - It averages 4 compare fetches offset by `cb6[17].zw`.
  - It gives 0 where the normal (generic 5) faces away from the light, `-cb6[1].yzw`.
  - Generic 4's w is a distance: no shadow past `cb6[2].z`, and a fade by `cb6[2].w` and `cb6[22].y`.
- A hunter's draws into the mask target reuse its main pass keys and run this algorithm: vertex `0x19564b4`,
  fragment `0x35f0c50` (code identical to one of the 49). Run on MHGU Recomp, 14 captures, shaders named by the
  FNV-1a 64 of their whole 0x848-byte control section. A model not drawn there gets the mask of what is behind it.
- That draw binds a 368-byte shadow buffer at vertex binding 3 and fragment binding 2, a 432-byte camera buffer
  at vertex binding 1, and the shadow map at fragment texture 0. The map's sampler is `0x640`; its texture slot
  changed between areas (`0xd01`, `0x781`, `0x1082`). Run on MHGU Recomp.
- Shadow buffer rows (vec4). Run on MHGU Recomp:
  - 1: yzw is the light's travel direction.
  - 2: z is the view distance (10000), w its inverse.
  - 3..6, 7..10 and 11..14: the cascades' world-to-map matrices, `p.x r0 + p.y r1 + p.z r2 + r3`. At the hunter's
    position the three results fell in the map's top, middle and bottom thirds.
  - 17: the map size (1024, 3072) and one texel.
  - 21: x is a slope factor (2.857); z is a push along the light per unit of clip w (0).
- Camera buffer rows: 0..3 view-projection and 7..10 view, both `p.x r0 + p.y r1 + p.z r2 + r3`, and 11..14 the
  camera's world matrix, its position equal to `uCamera` `mCameraPos`. Run and translated shader.
- The vertex shader writes the world position (generic 4 xyz), the view depth (generic 4 w), and the three cascade
  coordinates (generics 0..2) of the world position moved by `-clip.w * r21.z` along the light. Translated shader.
- The fragment's embedded constants are 1e-6, 0.4975, 0.1658333 and -5 (bits `0x358637bd`, `0x3efeb852`,
  `0x3e29d037`, `0xc0a00001`). Let f be the unit normal against the light. Below 0 the amount is 1, unlike
  `0x1b96474`'s 0. Otherwise it is `max(1 - clamp(f * r21.x), mean of 4 compares)`. The fade multiplies it: a
  smooth step of `5 - 5 * depth * r2.w`, full to 8000 units and 0 at 10000. Translated shader.
- No 16-byte row of the shadow buffer appears in the area's `uStableShadow`. Run on MHGU Recomp.
- Package records (data word 4106, 18 words): columns 1 and 2 have 6310 and 6302 distinct values. Read as vertex
  and fragment blob indices, in file order from 0 or 1, they don't pair Base Color with its known vertex shaders.
  Bytes.

## Model joints

- `uModel` (DTI vft `0x178bf48`): joint count at +0x490 and the joint array at +0x494, 160 bytes per joint. Bytes
  of the `mJoint` getters at main+0x93c228 and +0x93c238.
- +0x498 points to a byte table from joint number to joint index; 255 means none. Bytes of main+0x93c240.
- main+0x93c240 returns a joint's world matrix, at joint +16, or the model's own matrix at +176 when the number has
  no joint. The 64-byte matrix keeps its translation in its last row, so a joint's world position is joint +64..+75.
  Run on MHGU Recomp: a female hunter's 73 joints read at sensible heights, standing in a quest.
- The model's own matrix's z row is the hunter's forward, the same as the head joint's z on a skin whose head rest
  rotation is the model's. With the camera behind the hunter, both read 0 0 -1 in view space. Run on MHGU Recomp.
- That hunter, standing: index 9 (98.8 above the hunter's `mPos`) is the neck, and index 10 (104.4) the head.
  Indices 28 and 40 sit on index 10 and start two 11-joint chains that hang to about 52. Feet are near 5 to 10.
  Index 0 reads 103.1. Run.
- A male hunter in the village had the same 73 joints, with the neck (index 9) at 98.9 and the head (10) at 104.4.
  Another local hunter had only 19 joints, standing about 1.5 times as tall: neck 148.6, head 154.5. Run.
- Joint +147 is the same byte for the same joint in both skeletons: 3 at the neck and 4 at the head. The whole word
  at +144 can differ in its low bytes, as 0x04000400 and 0x04000800 for a head. Run. Inference: +147 is the joint
  number that the +0x498 table maps.
- Palicoes and Prowlers use other numbers: their head is joint 3 ([Palico gear](palico-models.md), "Skeleton").
- The DTI type list gives `uModel::Joint` 192 bytes, a 64-bit layout; the 160-byte stride above is the target's.
- An attached model's parent is `mpParent` (+48), and `mParentNo` (+52) is a joint number of it. DTI.

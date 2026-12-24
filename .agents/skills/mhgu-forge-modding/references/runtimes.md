# Runtimes: what changes between Switch, emulators and ports

One NRO runs on five hosts. Most bugs that show on one host only come from a row in the table below. Check each row your plugin touches before you ship.

| Host | Runs the game | Runs plugins | Forge it gets |
| --- | --- | --- | --- |
| Switch | Native ARM32 | Stock Forge 2.0.0 (`subsdk9`); 1.5.1 where players have not updated | Stock |
| Eden | Emulated ARM | Stock Forge in the emulated process | Stock |
| Ryubing 1.3.3 (and Ryujinx-Nextendo) | Emulated ARM | Stock Forge in the emulated process | Stock |
| MHGURecomp (PC, Linux/Windows) | Recompiled to host code | An ARM interpreter that compiles plugin code to host code (log: `[interp] JIT on (x86-64)`; `MHGU_JIT=0` turns it off; `runtime/interp_jit*.h`) | Its own HLE of Forge's exports (`references/MHGURecomp/runtime/forge.c`, `forge_imgui.c`) |
| gu-native (Android, Windows) | Recompiled to host code, a fork of MHGURecomp's runtime | Same interpreter | Same HLE plus its own renderer (`/mnt/storage2/Programs/gu-native/src`, local checkout `9a1aef7`; the HUD findings below were read at upstream `c7fc45a`) |

The tester runs Eden, Ryubing and MHGURecomp. Nobody here runs gu-native or a Switch, so findings for those two come from source and user reports only. Say so.

Its license: upstream is under the "MHGU for Android License", all rights reserved, from version 0.1.7. Version 0.1.6 and earlier are MIT, and the local checkout is that era. Read its current source for facts; never copy code from 0.1.7 or later.

## Before you ship: one check per row

1. **Instructions.** Run the build's instruction gates (`verify.py`). Ryubing 1.3.3 cannot run QADD/QSUB (`saturating_add`/`saturating_sub` emit them). MHGURecomp's interpreter aborts on NEON three-register-different forms other than VMULL/VMLAL/VMLSL (`VADDW` comes from widened compares). Fixes are in [Diagnostics](diagnostics.md).
2. **SVCs.** MHGURecomp's kernel ends the process on an unimplemented svc: no CreateCodeMemory/ControlCodeMemory (0x4B, 0x4C), no SetProcessMemoryPermission (0x73). QueryMemory 6 and GetInfo 0x29 are implemented; FlushProcessDataCache 0x5F returns success and does nothing (`runtime/kernel.c`), which is harmless because Recomp sees code changes only through Forge calls.
3. **Code writes.** On MHGURecomp only Forge hooks change game code. A Forge patch takes effect only when its words form a hook (`e51ff004` plus literal, or `b`) at a function Recomp knows. Any other patch is ignored, yet reads back as written. A plain store into `main`'s text is never seen. A hook inside a function makes Recomp interpret that whole function for the session, so keep interior hooks off per-draw paths (texture draw `0xa4fc9c` is one). Details: [Hooks and lifetimes](hooks-and-lifetimes.md#on-mhgurecomp).
4. **Screen geometry.** Forge's ImGui display is not the game's picture on every host. See [ImGui on each host](#imgui-on-each-host).
5. **HUD placement.** gu-native and UIScale move HUD quads after the game draws them. See [HUD movers (gu-native and UIScale)](gui-masks-and-movers.md#hud-movers-gu-native-and-uiscale).
6. **Input.** Forge's input comes from the host, once per rendered frame. See [Input and keybinds](input-and-keybinds.md).
7. **Fonts.** Each host's default ImGui font differs. See [Rendering](rendering-and-settings.md#fonts-and-text-fit).

## ImGui on each host

| Question | Switch, Eden, Ryubing | MHGURecomp | gu-native |
| --- | --- | --- | --- |
| What `io.DisplaySize` covers | The swapchain allocation. In handheld the game may present a smaller crop of it | The host surface, scaled over the whole window | The whole window. The game's picture is fitted centered inside it, letterboxed when shapes differ (`device.c` `backend_present`) |
| Where the game's real picture is | sFestaRender applied size +0xb8/+0xbc (`0x300a6cd8` type ID) | Same words hold the internal render size, which is not the overlay's size | Projection shape `m[5]/m[0]`, fitted in the window |
| Can a plugin read draw-list buffers | Yes | No. `ImDrawList` is a guest mirror of a host object; `VtxBuffer.Data`, `CmdBuffer.Data` and other `ImVector` data words read 0 while `Size` is real | Same as MHGURecomp |
| ImGui objects a plugin can hold | Heap only | 8192 mirrors shared by all plugins (`MAXM`, `forge_imgui.c:138`). At capacity mirror_new logs once and refuses new mirrors. Existing mirrors can still resolve | Same pool code |
| Default font | Roboto Medium | Roboto only when a mod layer ships `nativeNX/forge/fonts/Roboto-Medium.ttf`, else ImGui's wider vector default | A mod layer's Roboto, else Android's `/system/fonts/Roboto-Medium.ttf` or `RobotoStatic-Regular.ttf`, else ImGui's vector default (`overlay.cpp`) |
| Temporal jitter in the game's projection | None | With `[Upscaler] FSR = On`, writes per-frame jitter into m[8]/m[9] of the matrix the game's projection builds, in guest memory (`runtime/hle/camera_jitter.c`) | The same code (`src/runtime/hle/camera_jitter.c`). Its comment says "the GPU's copy", but the store goes to the game's own matrix |

What to do:

- **Find your coordinate space once per frame.** Damage Numbers is the worked example ([crop and projection](../../../../mods/damage-numbers/docs/worked/damage-view.md)). It detects Recomp by the zero `CmdBuffer.Data` after NewFrame and uses Forge's display size there; elsewhere it uses the applied crop. When the projection's shape differs from the display by more than 2%, it places the picture as the largest centered rectangle of that shape.
- **Zero m[8]/m[9] before projecting** a world point with the game's projection. The game leaves them 0, and the FSR of MHGURecomp and gu-native puts jitter there, which makes overlay text shake.
- **Never write through `ImVector::Data` on Recomp.** Recomp backs the null page with memory, so the write lands at guest addresses near 0 instead of faulting (`forge_guest_fault` in its `runtime/forge.c` only logs it). Pass offsets to ImGui calls instead.
- **Offset text by whole pixels.** `ImFont::RenderText` truncates the text origin (`IM_TRUNC`, `imgui_draw.cpp`), so a fractional offset flips between 0 and 1 px as the text moves. Damage Numbers keeps its fractional vertex shift on Forge and draws whole-pixel outline copies when `render::host_lists` sees host lists.
- **Free every ImGui object you create**, or the shared Recomp pool drains. Use `mods/imgui-meter` to count mints and frees per plugin.
- **Never call `ImFontAtlas_RemoveFont` on Recomp.** 0.17.2, 0.17.5 and the source at `330f968` read the font's fields after freeing it (`ig_ImFontAtlas_RemoveFont` in `runtime/forge_imgui_thunks.inc`) and crash in host libc. Keep a loaded font for the session.
- **Do not hook the ImGui implementation** to observe other plugins: Recomp's HLE stubs are not functions, so Forge refuses the hook. Rewrite the plugin's own matching import slots (JUMP_SLOT, GLOB_DAT or ABS32) instead (`mods/imgui-meter`). Do this on MHGURecomp only: on Eden the stubs cost a third of the frame rate (37 fps, 60 without them; ImGui Meter `DEVELOPMENT.md`).

## Input on each host

When input updates and where an edge is valid: [Input and keybinds](input-and-keybinds.md#timing-where-an-edge-is-valid).

| | Switch, Eden, Ryubing | MHGURecomp | gu-native |
| --- | --- | --- | --- |
| Source | `nn::hid`: handheld, else player 1 (`input.cpp`) | The host pad state; keyboard from SDL | Same HLE code (`forge.c`) |
| Forge menu key | `[menu] key` in Forge's `config.ini`: Insert (73) in the shipped `data/config.ini`, F9 (66) only if no ini is found; keyboard only. Ryujinx needs "Direct Keyboard Access" in its input settings | Insert (73) by default, the same ini key if a mod ships Forge's config, or "Open the Forge menu" in the port's Mods tab | Not read |
| Game input while Forge's menu is open | Still reaches the game | Blocked: the game gets no controller input (README) | Not read |
| Extra calls | None | Mouse, keybind and `forge_graphics_isMenuOpen` ([Input and keybinds](input-and-keybinds.md#mhgurecomp-extras)) | `forge_graphics_isMenuOpen` only, at `9a1aef7` |

## Folder names in a mod's RomFS

On all three emulators the game reads a RomFS image the emulator builds from the mod folders. The game's own SDK looks names up there by a hash of each name's bytes, read as unsigned. So below the top folders, a name with capitals or spaces loads when the game asks for that exact spelling.

A name with a byte of 0x80 or more (any non-ASCII letter) lists on Eden but does not open. Eden's builder hashes it with signed `char` (`fsmitm_romfsbuild.cpp` `romfs_calc_path_hash`, `hash ^= path[start + i]`, b4e39d9ae4), so the game's lookup misses. Run: Skin Loader r30 on Eden, a folder `雪姫 ひゆき`. MHGURecomp hashes unsigned bytes (`runtime/romfs.c` `name_hash`) and opens it. Ryujinx's hash is in LibHac, unread. Source:

| Host | How mod folders join the game's | Source |
| --- | --- | --- |
| Eden | Only the mod's `romfs` folder is found in any case. Below it, layers merge by exact name. | `src/core/file_sys/patch_manager.cpp` `FindSubdirectoryCaseless`, `vfs_layered.cpp` (b4e39d9ae4) |
| Ryujinx | Each mod file is added by its exact path to a new RomFS. | `src/Ryujinx.HLE/HOS/ModLoader.cs` `ApplyRomFsMods` (Nextendo cf76ece58) |
| MHGURecomp | A mod folder merges into a game folder of the same name in any case, keeping the game's spelling. A folder new to the game keeps the mod's spelling. | `runtime/romfs.c` `merge` (330f968) |

So a mod's `NativeNX` works on MHGURecomp but not on Eden or Ryujinx. A new folder such as `skins` must be spelled as the plugin asks for it on every host.

## Other plugins

Other people's plugins differ by host too. KatLib and UIScale load on MHGURecomp but fail on Eden with `0x00000616` beside BetterBox, because all three ship an all-zero build ID. MHGU Definitive Edition 3.0.0 is an IPS plus a `subsdk1`; its words inside your windows are listed per mod (Village Quests in Hub, WishFinder). Load order rules per host are in [Hooks and lifetimes](hooks-and-lifetimes.md).

## Common mistakes

| Mistake | Correct approach |
| --- | --- |
| Using `Input::is_button_pressed` in `forge_onUpdate` or a game hook | Forge updates input once per rendered frame, so the edge repeats or is lost. Read `is_button_down` and keep your own previous state there ([Input and keybinds](input-and-keybinds.md)). |
| Expecting Forge to hide a press from the game | It never does. Blank the game's pad records after `sPad::move` while your window owns input, and on MHGURecomp 0.17 the input views too ([Input and keybinds](input-and-keybinds.md), blocking step 5). |
| Reading a rebindable game button through Forge's `Input` on MHGURecomp | Forge's input calls read the physical pad (`g_buttons` in `runtime/hle/input.c`). The action layer rebinds only the game's pad words, so a player's rebind never reaches them. Read the game's word instead, as WishFinder reads `sFestaPad` +0x6bfc for R3. |
| Telling Switch players to open Forge's menu with a button | Stock Forge 1.5.1 and 2.0.0 open it with a keyboard key only (Insert in its shipped config). Give console players another way to change a setting. |
| Importing MHGURecomp's extra calls (`forge_input_getMouse`, `setKeybind`, `isMenuOpen`) | Stock Forge does not export them, so the import check fails on Switch and emulators. No optional-import method is researched. |
| Placing ImGui drawing from HUD node positions, or cutting a HUD sprite with a scissor | gu-native and UIScale move HUD quads after the game draws them. Use the sprite's own geometry at its draw ([HUD movers](gui-masks-and-movers.md#hud-movers-gu-native-and-uiscale)). |
| Treating Forge's `io.DisplaySize` as the game's picture | It is the swapchain (Switch), the window surface (MHGURecomp) or the whole window with a letterboxed picture inside (gu-native) ([Runtimes](#imgui-on-each-host)). |
| Writing through `ImDrawList` `VtxBuffer.Data` or other `ImVector` data | On MHGURecomp and gu-native those read 0 (guest mirrors), so the write hits the null page, which Recomp backs with memory. Pass whole-pixel offsets to ImGui calls. |
| Creating ImGui objects every frame without destroying them | MHGURecomp shares one 8192-slot mirror pool among all plugins; at capacity new mirrors fail until a slot returns. Count with `mods/imgui-meter`. |
| Using `i32::saturating_add`/`saturating_sub` | They compile to QADD/QSUB, which Ryubing 1.3.3 cannot run, and `-dsp` does not stop them in ARM mode. Use plain or u32-capped arithmetic and gate the build ([Diagnostics](diagnostics.md)). |
| Laying out ImGui text to Roboto's widths only | MHGURecomp falls back to a wider font. Measure and fall back to smaller sizes ([Rendering](rendering-and-settings.md#fonts-and-text-fit)). |

Sources: `tools/forge-local/source/forge/{input.cpp,graphics.cpp,config.c}`; `references/MHGURecomp/{README.md,runtime/forge.c,runtime/forge_imgui.c,runtime/overlay.cpp,runtime/kernel.c}` (read at `dafb590`; the mirror pool, overlay, kernel and input-view claims rechecked at 0.19.0, `471b3b9`; the action-layer claim at `330f968`); gu-native source as above; `mods/damage-numbers/DEVELOPMENT.md`, `mods/imgui-meter/DEVELOPMENT.md`, `mods/world-sharpness-gauge/DEVELOPMENT.md`, `mods/online-roaming/DEVELOPMENT.md`, `mods/please-do-better/DEVELOPMENT.md`.

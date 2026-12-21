# Rendering, settings, and filesystem ownership

## Choose the rendering path

Use the native game tree for decorations that must follow an existing menu's transforms, visibility, selection, and destruction. Use Forge's ImGui callbacks for settings and independent overlays. Key Quest Markers renders badges natively and uses ImGui only for settings. Damage Numbers and current Please do Better use Forge overlays.

An overlay that must line up with a HUD part breaks wherever the HUD is moved after the game draws it (gu-native, UIScale): use a native node there ([HUD movers](gui-masks-and-movers.md#hud-movers-gu-native-and-uiscale)). An overlay that follows the 3D world must find the game's picture inside Forge's display, which differs per host, and must not write through ImGui buffer pointers ([Runtimes](runtimes.md#imgui-on-each-host)).

### ImGui render and free render

Forge calls both from `Graphics::render` (`source/forge/graphics.cpp`), between `ImGui::NewFrame` and `ImGui::Render`, once a frame, each in plugin load order. MHGURecomp's overlay does the same (`runtime/overlay.cpp`, `forge_imgui_run`).

| | `forge_onImGuiRender` | `forge_onImGuiFreeRender` |
| --- | --- | --- |
| When it runs | Only while Forge's window is open (its menu key toggles it), not collapsed, and its "Plugin UI" header is expanded | Every frame, whether the window is open or not |
| Where it draws | Inside Forge's `forge` window, below the other plugins' rows. `Begin` was already called; never call `Begin` or `End` for it | Outside any window, after Forge's `End`. Widgets with no `Begin` land in ImGui's implicit Debug window |
| Use it for | A settings panel | Overlays: anything drawn over the game, such as damage numbers or a welcome window |
| Do not | Draw an overlay here: it vanishes when the player closes the menu | Draw settings rows without your own `Begin`/`End` |

So a free-render overlay uses `GetForegroundDrawList`/`GetBackgroundDrawList`, or its own `Begin`/`End` pair with a plugin-specific window name. Render runs before free render in the same frame.

In render, give each settings panel a stable plugin-specific ID and a compact unframed tree, closed by default. Pair each successful TreeNode with TreePop. Keep rendering and update work outside the open-row branch. A plugin without settings needs no panel. Settings in the game's own Options go through Purple-lib instead (`mods/purple-lib/API.md`).

On `forge_onImGuiInit`, install the provided current context and allocation/free pair before accessing ImGui. Do not assume an old context's fonts or texture handles remain alive.

## Changing how the game draws a model

Forge 1.5.1 has no draw hooks. Skin Loader swaps entries of the game's NVN function table (`mhgu-understanding` [Rendering](../../mhgu-understanding/references/rendering.md)), keeping each previous pointer and calling it, so another plugin's wrapper keeps working. Write the table only after the game has filled it.

- Keep per-command-buffer state in atomics, keyed by the command buffer, and reset it in `BeginRecording`. Draws run on render threads; log only from `forge_onUpdate`.
- Uniform and vertex buffers are GPU addresses on Eden and Switch. Do not read them there. Take values from CPU objects instead, such as a filter's fields.
- Recognize a program by its GLSLC control section, which is CPU memory everywhere; shader code is not.
- Get the device from the game's builder `SetDevice` calls, then make a small CPU-uncached, GPU-cached memory pool in plugin memory. For a draw, write the values with `UpdateUniformBuffer` inline, bind the buffer, draw, then bind the game's buffer again.
- Prove each step with a forced, unmistakable value on every host before connecting live data.
- To run your own shader, rebuild the game's program from `root.arc` (control and code side by side there), matched by
  its whole control section, and bind it in a shader-code pool. Translate it with Ryujinx's ShaderTools before a run.
- Ryujinx 1.3.3 drops a texture fetch's coordinates when the fetch's first color channel goes unused, so the fetch
  samples undefined coordinates. A rebuilt fragment program must keep every channel it fetches in use. Source:
  Skin Loader r80 run and ShaderTools.

Worked example: [Skin Loader: Keep skin colors](../../../../mods/skin-loader/docs/worked/skin-loader-color.md).

## Assets and context replacement

Damage Numbers uses file-loaded Open Sans and external RGBA artwork. Ordinary builds copy prepared assets. Raw ImGui bindings are justified for exact glyph ink metrics, texture registration, vertices, and shutdown integration; ordinary draws use forge-rs wrappers.

Check sizes before allocating, detect short reads, close all successful opens, and destroy partial resources. Let the font atlas own transferred file data. Register/unregister texture resources using matching allocators and shutdown callbacks. Use a generation counter that advances on context shutdown even if no texture loaded. A reused context address is not proof of the same lifetime. Repeated initialization of a live context must not duplicate assets. Missing artwork may omit effects while retaining readable numbers. Deduplicate diagnostics across reinitialization.

Damage rendering consumes copied model values. It never follows game identities captured by hooks. Use current display dimensions, actual font metrics, stable overlap placement, and peak animation bounds. Reset placement when epoch, viewport, style, or scale changes. The `mhgu-understanding` damage/camera reference owns the matrix and capture findings.

Damage Numbers keeps valid damage when impact/camera/projection is unavailable by placing it at display center with ordinary animation/spacing. Missing position is explicit, while a genuine world origin remains valid. Behind-camera and clipped points are skipped for that frame, not centered. Invalid display dimensions prevent drawing. The viewport aspect guard cannot prove that a same-aspect offscreen camera belongs to the presented frame.

Memory: a plugin's `malloc`/`free` resolve to main's exports, so Forge, every plugin, ImGui and the game share one heap.

Forge's NVN backend keeps each ImGui texture twice: its RGBA32 pixels and a GPU pool from `aligned_alloc` (`source/forge/graphics/allocator.cpp`). So a texture costs 8 bytes a texel of that heap. ImGui also bakes every font size used into Forge's shared glyph atlas for the session.

The backend frees a texture in `WantDestroy` once `UnusedFrames` > 0 (`imgui_impl_nvn.cpp`), but ImGui counts `UnusedFrames` only for its own atlases. So a plugin freeing a user texture sets both itself, after the frames that drew it. It then unregisters and destroys the texture once the status reads `Destroyed` (WishFinder `welcome::release`).

## Fonts and text fit

Each host has its own default font ([Runtimes](runtimes.md#imgui-on-each-host)); MHGURecomp's fallback is wider than Roboto, so text laid out to Roboto's widths can overflow. Measure each string with `CalcTextSize` at the size you draw it, wrap or step down through fixed sizes until it fits (WishFinder `welcome::popup`: 28, 24, else 16), and check the longest language. WishFinder's welcome harness (`work/wishfinder/welcome-harness/run.py`, `FONT=default`) renders a page with that fallback font for comparison.

Pictures of native screens show only what the explanation needs. The tester asked WishFinder to drop every imitated page number from its pictures ("the < 1 / 4 > imitation is buggy on other recomp, please remove that because that isnt needed"); the window's own page count stays.

## Session settings and persistence

The workspace default is one primary plugin-specific INI, explicit Save, and defaults for missing/invalid primary input. Never create/read/recover/delete `_backup` configs. Reset and editing normally affect session/draft state until the mod's Save/Apply policy completes. Preserve session settings on failure and report save status without claiming old disk bytes are intact after a failed write.

Use Forge's counted save mount and balance every successful acquisition with release. The mount point is supplied by Forge, rather than guessed from an emulator's host save layout. Validate values, write/flush, read back, and check commit before reporting a checked save as successful. On a failed save keep the session settings; the file on disk is then not guaranteed. Close handles and restore SDK abort/error context on every path. The native SDK file and handle ABI must be verified for ARM32.

The stock Rust helpers have relevant limits: ScopedMount panics on failure, Reader can assert on short reads, Writer can ignore short writes, and checked flush/commit are absent. Key Quest Markers uses narrow checked SDK calls around Forge's mount to meet its stronger contract. Do not silently describe the high-level helpers as checked transactional storage.

**Damage Numbers exception:** its explicitly requested upstream `config::load`, default-file creation, ScopedMount, and Writer behavior is retained. It uses IniSerialize/IniDeserialize, per-field validation/defaults, and an explicit settings Save. Do not replace that accepted policy with the other mods' custom storage design during unrelated work.

Each mod's own settings contract (keys, ranges, Save & apply behavior) is in its DEVELOPMENT.md; Key Quest Markers and Please do Better are worked examples of the checked-storage pattern above.

## Logs

Emit brief lifetime-deduplicated failure reasons outside hot hooks. Successful frames, hits, reward rows, and ordinary saves do not produce periodic diagnostics. Key Quest Markers keeps one INFO startup line and once-per-reason failures. Closed settings rows must not stop pending diagnostic collection or background work.

Sources: `tools/forge-local/source/forge/graphics.cpp`, `tools/forge-rs/forge/src/{config.rs,mt/fs.rs}`, `mods/damage-numbers/src/{lib.rs,render.rs,config.rs,runtime.rs}`, `mods/key-quest-markers/src/{settings.rs,config.rs}`, `mods/please-do-better/src/settings.rs`, `mods/please-do-better/core/src/preferences.rs` and their development/evidence records.

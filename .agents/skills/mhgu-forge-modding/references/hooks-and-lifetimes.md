# Hooks, native state, and lifetimes

Offsets refer to the verified MHGU Switch 1.4.0 main. Discover targets through saved analysis, then verify original executable bytes. [Diagnostics](diagnostics.md) explains evidence collection when installation fails.

## Select and verify a site

Record function purpose, callers, ARM/Thumb state, displaced instructions, arguments/return values, live registers/flags, and continuation. Function-entry AAPCS hooks and interior taps have different preservation contracts. Search every caller of a changed helper.

Ordinary ARM Forge hooks replace eight bytes with `0xE51FF004` (`ldr pc,[pc,#-4]`) and a detour address. The returned trampoline copies the displaced bytes and appends the same literal branch plus target+8. The pinned implementation copies instructions without a general relocation engine. Choose position-independent pairs or supply an explicitly verified relocation. PC-relative loads, branches, and partial instruction boundaries cannot be copied blindly. Do not infer Thumb safety from an ARM fixture.

Before publication, verify title/build scope, the build ID and each hook site's 8 bytes ([Minimal guards](#minimal-guards)), checked address arithmetic, alignment, mapping permissions, nonoverlap, reserved hook ranges (an entry hook that calls its original [may share a site](#minimal-guards)), and instruction forms. A library filename/build ID is insufficient. Check the returned original pointer, executable mapping, displaced words, return instruction, and continuation.

Forge returns a `Hook` record even when creation fails; nonzero target/detour fields do not prove success. Supply and validate the original output where the installation needs a callable original. All hooks required for one feature must succeed before enabling it.

## Plugin order

Forge loads every NRO first, then runs each `forge_onLoad`/`forge_onInit` in the order `app:/nativeNX/plugins` lists them, all before the game's first update. That order differs by emulator and host, so no design may depend on it:

- Eden: `.nro` file name in byte order (`references/eden/src/core/file_sys/fsmitm_romfsbuild.cpp` sorts every path); the mod folder name only decides file conflicts.
- Ryubing: mod folders in the host's directory listing order (`ModLoader.cs` `EnumerateDirectories`, unsorted; LibHac's RomFsBuilder keeps insertion order), files sorted inside each folder. NTFS lists by name, so on Windows it is folder-name order; ext4 lists by hash, so on Linux and Steam Deck it is arbitrary but stable. `games/<id>/mods.json` supplies only the enabled flag, never the order.
- MHGURecomp: `mods/load_order.txt` top to bottom; a folder it does not list loads after the listed ones, by name. With no file, every folder loads by name, those starting `_` last (`runtime/modorder.c` in `references/MHGURecomp/`). The user's `run.sh` adds mods new to the file with Eden's enabled state and leaves listed ones as they are.
- dreamSort (GameBanana tool 20124) renames enabled folders `01_name`, `02_name`, disabled ones `~name`, and rewrites `mods.json`. That orders Ryubing on Windows only.

At `forge_onInit` every plugin is already loaded, so look another plugin up then. A hook installed in the first `forge_onUpdate` comes after every plugin's `forge_onInit` hooks, so it is the outermost on its site whatever the order.

`forge_onUpdate`'s argument is `sMain::mDeltaTime` (main+0x68, `forge_plugin_onUpdateHook` in `tools/forge-local/source/forge/plugin.cpp`), a frame count, not seconds: 2.0 a frame at 30 fps. Scale timers by it as frames.

## Minimal guards

A guard checks only what the plugin's own writes depend on. A wider check refuses whenever another plugin hooks nearby code, so it makes every later mod incompatible.

- **Once, before any hook:** the program and the 1.4.0 build ID (the GNU note at main+0x172e52c). This identifies the target build. Verify offsets offline against the original bytes.
- **Each hook site:** the 8 bytes the hook replaces, and nothing around them.
- **Never:** bytes of a function the plugin only calls, or code before or after a site.
- **A value the code depends on** (an immediate Definitive Edition changes, a stride, a literal): read and check it where it is used. When it differs, that feature stays off.
- **Offline:** `scripts/verify.py` may compare longer windows against the pinned NSO. They never run in the plugin.

A hook site holds the game's 8 bytes, or another plugin's Forge pair: `e51ff004` plus any literal. An entry hook whose detour calls the original on every path accepts that pair. Forge copies the pair into the new trampoline as it stands. The pair is position-independent, so the call runs the newest hook, the older hook, then the game's function from target+8.

Such a detour may change an argument or the result. It calls the original once. Its post part checks what it reads, because a foreign hook may have skipped the game's body. It never refuses the site, lists it as occupied, or turns itself off when a later plugin covers its branch.

These keep the exact 8 bytes, with no foreign pair:

- Interior taps and direct patches, which replace exact instructions.
- A detour that skips the original on some path, since it would cut out the other plugin's hook.
- An entry whose first words are replayed by a fixed gateway (Please do Better's `0x381FEC`).

All hooks of one feature still install together, so a strict hook in the set refuses for the whole feature. It never stops another feature: start each one alone, log the refusal and gray its rows. Skin Loader's `src/features.rs` does this. Its `tests/conflict_probe.py` runs the compiled start-up with each site taken in turn. Read the whole function and the detour before classing a hook (P4 step 3).

Check stacking with a real foreign hook on the entry at install, not with any log that merely loads. On MHGURecomp, the MHGU SDK (Frontier Style weapons) hooks some of our hook sites and functions right after others. It loads first when its folder sorts first.

Install failures log below Forge's shipped `level = error`, so a silent mod may have refused. MHGU DPS Meter (v1.3.1 installed) defers its hooks to after the first update and chains over existing branches, so it lies over ours without reaching our load check.

To find overlaps before a run, compare the addresses a foreign NRO passes to `forge_hook_create` with your hook sites. Some NROs build them with `movw`/`movt`, others with add-immediates, so simulate the registers. These are candidates, not proven hook sites.

## Sites Forge itself owns

Stock Forge 1.5.1 and 2.0.0 hook `0x3da8fc`, `0xb8692c`, `0x887810` and `0x88784c` plus its dynamic graphics bootstrap (Modern Weapon Controls `DEVELOPMENT.md`). Do not hook them.

## Hooking beside Damage Numbers

Damage Numbers' nine entry hooks chain in either order. They observe around the original and always call it. Its start-up accepts another plugin's Forge hook already on them. Hook these entries freely, with a detour that calls the original and returns its result:
`0x170968`, `0x9d6f8`, `0x2a87a8`, `0xb8909c`, `0x885844`, `0x16dc6c`, `0x178660`, `0xa2664` and `0xaac54`.

Only its two interior taps, `0x16dd7c` and `0x9978c`, need their exact 8 bytes. Never hook those two addresses: if another plugin hooks one first, Damage Numbers refuses to start. Hook the function's entry instead.

Start-up compares only the 8 bytes at each site and the build ID (`hooks::compared` in its `src/hooks.rs`). Code next to a site, and functions it only calls, are free to hook or patch.

## On MHGURecomp

Recomp runs the game as compiled code and plugins in an interpreter, and implements Forge's hook and patch calls itself (`runtime/forge.c`, `dispatch.c` in its source). Only Forge hooks change code there. A Forge patch counts only when its words form a hook; any other patch is logged as ignored, though its bytes read back as written (`code_changed` in `runtime/forge.c`). A plugin's own stores into `main` are never seen. A hook at a function entry redirects the compiled function; its trampoline calls the whole function.

A hook inside a function makes Recomp interpret that whole function for the session, so a gateway may jump back to any address inside it. A jump into the middle of a function that is still compiled is fatal (`no function at %x`). Recomp refuses Thumb targets, sites outside a function, and sites under eight bytes before the next function.

An entry whose first two words read PC-relative data cannot run from Forge's copied trampoline on Switch. Please do Better's `0x381FEC` takes a Forge hook with no original. It resumes through a fixed stub in its `gateway.S` that replays both words and jumps to site + 8. On Recomp that works because two interior hooks in the same function make it interpreted. A function interpreted for the session costs per call, so keep interior hooks out of per-draw or per-frame hot paths.

## Pool and publication behavior

At Forge 1.5.1 and 2.0.0 (`hook.c` unchanged between them), `hook.c` owns at most two 16 KiB CodeMemory chunks. Slots align to eight bytes and are never reused. A normal eight-byte ARM displacement needs a 16-byte trampoline. Damage Numbers' eleven hooks use 176 bytes; the two quest-badge hooks use 32 bytes. Context hooks also allocate a 44-byte stub, rounded to 48, in addition to any original trampoline.

Forge requires simultaneous RW/RX aliases and rejects the permission-transition JIT fallback. Slots remain Forge-owned for process lifetime, including after a later plugin installation failure. Dropping a Rust `Hook` record does not release them. Repeated installation/retry is not a harmless cleanup strategy.

The loader synchronizes executable writes, but its public wrapper does not expose every checked publication/cache/rollback result. Maintained mods verify readback and synchronization around their own transactions. Private detour arenas exist only for documented requirements the public wrapper cannot meet. Do not add a second hook engine just to avoid understanding the existing one.

Successful ARM cache maintenance does not establish an emulator's translated-code freshness. Keep target instruction/readback checks separate from observed behavior under the exact emulator build. Ryujinx's pinned upstream Forge instructions require disabling PPTC and purging the listed caches, but executing those settings changes still needs task authorization.

Prepare originals before branch publication. In a checked private ARM transaction, write the destination literal before the LDR-PC opcode, flush/invalidate the appropriate aliases, issue barriers, and read back. This does not suspend other game threads or make a two-word write atomic. Concurrent cheats patching the same site remain a conflict.

## Registers, flags, and VFP

Preserve NZCVQ and all state live at the chosen boundary. Interior capture gateways may need all GPRs, LR, SP, d0 through d31, and FPSCR even where an ordinary function call permits clobbering. Retain original stack arguments and eight-byte call alignment. Never require `MSR APSR_g` or `MSR APSR_nzcvqg` in this workspace.

Audit GE producers/consumers through every displaced span, hook helper, native call, and continuation. `SEL` may consume GE. `MSR APSR_nzcvq` preserves NZCVQ without restoring GE; it neither clears GE nor proves it is dead. Existing eleven-site damage and quest-hook audits are site/build-specific. If GE cannot remain correct without unsupported writes, choose another site.

Hard-VFP native setters can take floats in s-registers. An `extern "C"` integer/pointer signature does not substitute for that contract. Use an audited ABI shim or verified field writes plus native dirty flags. Verify branch-with-link LR effects as well as general registers when replacing call sites.

## Nesting and ownership

Damage capture saves a 328-byte frame: continuation scratch 0, CPSR/FPSCR 8/12, d16 through d31 at 16, d0 through d15 at 144, r0 through r12/LR at 272. Around hooks record the caller before replacing LR, then pop the matching scope on return. Camera/HZV taps read registers before displaced code destroys the values. The exact frame belongs to this implementation.

Release mutable TLS borrows before invoking the native original, which may reenter the same hook. Never hold a Rust mutable reference across that path. Quest offers use a stack-owned frame containing UI identity and at most sixteen copied IDs, connected to nested row calls by SDK TLS (sdk `GetCurrentThread` `0x9d56c`, `GetTlsValue`/`SetTlsValue` `0x9d7f8`/`0x9d80c`; none writes GE). A guard restores the previous value, including on nested entry. No resource pointer/frame escapes the synchronous update.

Damage uses static mailboxes independent of TLS teardown: 16 producers, 256 records each, 64 capture scopes. A producer owns its slot and the consumer owns its cursor. Atomic words/publication tickets reject torn reads; overflow and pool exhaustion have bounded pass-through/drop behavior. Keep copied numeric evidence, not borrowed game objects, in asynchronous render queues.

## Rollback

Snapshot originals before modification. Roll back owned writes in reverse order, comparing each current word/pair against original and owned replacement. Restore partial publication only when ownership is proven. Leave foreign bytes untouched. Cache synchronization and readback are part of restoration even if a word already equals the original.

Upstream Patch objects snapshot current bytes and may restore on Drop when enabled. Keep rollback snapshots disabled outside controlled restoration so teardown cannot overwrite foreign patches. Retain valid original continuations and storage reachable from any residual branch. Incomplete restoration disables the feature, reports restart required, and stops live retry. Maintained mods do not provide hot uninstall/reload.

Sources: `tools/forge-local/source/forge/hook.c`; `mods/damage-numbers/src/{gateway.S,hooks.rs,runtime.rs}`, `core/src/{capture.rs,mailbox.rs}`, native pool/hook/ARM tests; `mods/key-quest-markers/src/{hooks.rs,offers.rs}` and ARM fixtures; `mods/please-do-better/core/src/{hooks.rs,platform.rs}`, `mods/please-do-better/src/gateway.S`; each mod's `DEVELOPMENT.md`.

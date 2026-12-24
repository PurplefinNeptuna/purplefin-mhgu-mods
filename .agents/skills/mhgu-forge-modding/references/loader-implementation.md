# Skin Loader implementation checks

Read paths from mods/skin-loader. Addresses are main-relative on 1.4.0.
The checks below describe static code. Probe names identify ways to test it. They do not imply a fresh gameplay run.

## Catalog and paths

* Start at src/features.rs and src/hooks.rs. Check program and build first, then each overwritten eight bytes.
  Exact interior taps and the chat receiver can refuse where forwarding entries can chain.
  Shared attach refusal disables all three skin families. A request or path refusal disables that family alone.
  src/features.rs logs hook refusals. Only failures carrying a feature ID mark rows unavailable.
  Without armor hooks, return choice -1 and skip armor reconciliation to avoid endless retries.
  MESSAGE_ONLY still calls clients, handles settings and notices, and attempts weapon hiding and volume. It skips sync.
* In core/src/package.rs and src/package.rs, walk nativeNX/arc/skins/FOLDER breadth first.
  Close each directory before listing another. Stop and log cuts at depth 8, 64 folders or 32 archive reads.
  Inner and full paths must fit 128 and 256 bytes. Overlong paths can disappear from the result.
  FOLDER takes 1–200 bytes without backslash. Listing a non-ASCII name on Eden does not establish it opens.
* Match body, arm, wst, leg and helm .arc names exactly. Prefer direct parts over nested sets.
  Otherwise accept one deeper raw set. Reject multiple deeper sets and nested converted parts.
  Classify other archives by weapon rows, even under arbitrary wrapper directories.
  A weapon alone contributes no armor. A converted set needs skin.json. Raw armor can infer gender from paths.
* In core/src/files.rs and src/skins.rs distinguish folder, resource ID and model fingerprint.
  Read ID from the first converted model. Otherwise use a valid folder ID or up to nine valid characters,
  a hyphen and six hex CRC digits. IDs take 1–16 lowercase ASCII letters, digits, hyphens or underscores.
  Reject duplicates because the manager shares resources by path hash and type.
  Keep the original folder for INI selection. Hold renamed converted parts until the load filter is installed.
* src/table.rs allocates session tables on Forge's heap after counting folders.
  The taps need pointer then count and 20-byte ID rows. A compiler can split the words into .0 and .1 symbols.
  Allocation failure disables the affected catalog. Cap each kind at 65,533 for a u16 voice list with two other choices.
  Sort by fingerprint once to mark one entry per model across copies.
* core/src/files.rs model_step folds packed size, size word and first 1,024 packed bytes of each model and texture.
  Preserve PART_NAMES and archive row order. Keep those payloads packed during conversion.
  Use the nonzero 32-bit result for peers and shared settings. Recolors count and collisions remain possible.
  Weapon identity uses the same fold per type.

## Armor, faces and physics

* core/src/game.rs and core/src/looks.rs distinguish local bit 0 and Prowler bit 3 at hunter +0x13cc.
  Types 0 and 1 are live. Types 2 and 3 preview a skin only without a live local hunter.
  Exclude menu copies 4 and 5. Read gender through vtable +0x164. Peers use member +0x1051.
* In src/tap.S replace the two instructions at 0x153b60 for kinds 42 and 44.
  Redirect the argument of 0x2875c0 to 0x4000 plus catalog index. Preserve the real pending model at part +0x137c.
  Use installed +0x1380 and state +0x1378 when diagnosing 0x2899fc refusals above state 1.
  Look up completed archives at hunter +0x2644 + 4 times (slot + 16).
* An empty equipment bit at +0x2460 can request a skin. For real armor compare the gender-specific archive.
  For inner wear call 0x289f5c and set files by player\mod\G\plNNN\G_PARTNNN.
  Accept empty helm and waist paths and clear their models. Invisible retains the actual mesh until mask application.
* At 0x288d10 strip arc\ from the completed path and use manager cell 0x2126a64, vtable +0x38.
  Stock numeric file IDs cannot resolve custom models. Set MOD, CTC and CCL via 0x3071f8, 0x307238 and 0x307278.
  Stop before writes if MOD is absent. Set CTC on slots 0, 1, 2 and 4, CCL on all. Clear missing physics inputs.
  Release lookup references after setters retain their own. For helm display +0x23a8 transfer the new reference directly.
  Release the old display only on replacement. Each chain uses collision from its own archive.
  Physics off clears both moving resources. Keep non-body physics enabled when the parts tap failed.
* src/still_parts.rs tracks 64 parts cyclically. At 0x306e58 write 0x1000000 instead of 0x9000000 to +0x4a8
  for still parts. Clearing bit 27 restores parent-based joint construction. Body links still copy joints 0–19.
  See tests/still_probe.py.
* src/face_source.rs and core/src/gltf.rs size scratch, bones and movement storage from face.glb.
  Use the last key of blink, aa, pain, tired, idle or happy. Ignore unknown names and allow missing poses.
  Keep moved nodes and ancestors with rest matrices and model-space deltas. JSON numbers reaching 10,000 fail.
  In core/src/face_fit.rs align an ancestor to head joint 4 and scale by neck-to-head length.
  Use Y up and +Z forward. Resolve each bone within 0.05 game units under the matched parent.
  The parent byte addresses 256 places. Recover local transforms with core/src/affine.rs polar decomposition.
* src/face.rs keeps 64 attachment records cyclically. Require a complete face on one piece.
  Retry while the model catches up. Log after 300 unmatched frames. Pose on the matching frame.
  For body, write before joint construction at 0x27c394.
  Else copy the linked parent, write face joints and call 0x94e7b4 before the pass.
  Recheck strands every frame and disable only those containing face joints via 0xc740dc.
  Even disabled animation must write rest values. See tests/face_probe.py and tests/face_strands.py.
* core/src/expression.rs fades over 300 ms. Apply sleep and cart overrides before motion and damage.
  Decode motion as ((motion >> 8) & 15) × 1000 + (motion & 255). Close eyes for category 256 or 64:29.
  Close them for cart 512:0 or 512:1 except motion 1016. Stamina uses six units per point.
  Prefer flex and food motions over category 64 or hunger. Actions 27 and 28 there indicate fatigue.
  Handle motions 1010 and 39 after damage. Stamina or cap at most 150 can trigger tired.
  Remote stamina is unreliable. Missing tired falls back to a half blink.
  In core/src/face.rs suppress blinks during pain and happy. Blend blink and mouth against rest,
  attenuating the expression on the same joints. Blink spacing is 2–6 seconds, closing, holding and opening in 80/40/130 ms.
  Mouth opens in 60 ms, holds through 250 ms, cycles every 300 ms down to 35% and closes in 120 ms.

## Copies, settings and messages

* src/saved.rs, src/archive_copy.rs and src/save_lock.rs separate the counted session mount from exclusive save access.
  Defer settings and copying while the game saves. Start after settings load, one skin per update.
  Require part sizes plus 1 MiB free or leave raw parts unavailable.
  Invalidate the old stamp first. Flush once before close even on failure. Write manifest and stamp last.
  Check the commit before exposing ready parts. Clean obsolete copies in batches of 16 until short or no progress.
  Cleanup ignores the commit result. Verify persistence independently.
* src/load_filter.rs intercepts both blocking and asynchronous loads through sResource +0x13040 with context +0x13044.
  Call the previous filter with its saved context first. Match the resulting path against roots +0x4024 and +0x4028.
  Read each pointed string at +8. Root plus \arc\weaponskins\ must total under 96 bytes or prefix setup fails.
  Allow 32 bytes for the armor suffix. Redirect only known ready paths to savedata: or the actual folder.
  Test failure recovery with tests/failed_copy_check.py and redirection with tests/saved_probe.py.
* src/progress.rs counts pending copies at mount, adds voice clips at build start and advances even on failed attempts.
  Display the slower of shader and conversion progress. The English title avoids sharing busy language buffers.
  src/notice.rs waits for a local hunter and settled copies. Hiding the converted list leaves skipped folders visible.
  Show three columns of ten with scrolling. Keep only twelve skipped names with limited display space.
  Require a fresh A or Enter press. Hold Purple-lib input each frame through dismissal.
* src/language.rs maps sGameControl +0xa5 values 2/3/4/5/7/8 to fre/spa/ger/ita/chT/chS.
  Detect the Korean patch by Hangul in resident_eng.arc's CommonMsg_eng. Use compiled English for missing keys.
  Subset TrueType fonts to printable ASCII and translated characters. Other names can show boxes.
  Check coverage via scripts/font_cmap.py. Load lazily with NoLoadError and reset pointers on ImGui context changes.
* src/settings.rs uses savedata:/SkinLoader/skin_loader.ini with root fallback and root removal on save.
  In src/options.rs keep Hunters, Weapons and Palicoes ahead of lighting, color, physics, hiding, peers and popup.
  Purple-lib below API 5 gets no page. src/skin_list_options.rs logs and omits models past 255 rows on API 5
  or 65,535 on API 6+. Apply hide across model copies. Preview follows the cursor across genders without changing sync.
  Keep unavailable choices gray. Empty lists can use action rows. Use author help with Unknown fallback.

## Peer announcements

* Compare core/src/sync.rs with src/sync.rs. Send Skin: Hunter X, Weapon Y using lowercase hex with zero for none.
  Parse whole typed lines with 1–16 digits into u64. For Prowler use ID MtCRC with bit 32 set.
  The second line uses Skin: Palico X, Weapon Y, Hide HHHH for the first companion and hunter part looks.
  Default absent Hide to zero. Mask the u16 to 0x3ff. Only companion lines allow comma-space extensions.
  Fit payloads in 119 bytes plus NUL. Limit sender indices to 0–3. Suppress repeated all-zero companion state.
* Check every 30 updates. Restart a two-tick wait on options close, member appearance, first announcement
  or a carried-type change affecting the line. Defer companion traffic behind hunter traffic.
  Retry missing sender prerequisites next tick. Use procedure 107, group 10 plus member and mode 1 at 0x21e204.
  Check OUT_READY, player data and procedure. No separate name check or delivery acknowledgment exists.
  Communication settings can block delivery. Unmodified clients may see text.
  Compare packed sizes, size words and first 1,024 packed bytes per model and texture before trusting a fingerprint.
  Changes later in equal-size entries can collide. A random collision estimate assumes uniform independent hashes.
* At 0x21e580 consume recognized typed lines including echoes. Only record valid remote members.
  Forward everything else. Clear IDs on departure, disconnect or becoming local. ANSWERED prevents reply loops.
  Apply peer choices only when allowed and locally available. A message-only session installs no sync.

# Skin Loader equipment, voice, client and rendering checks

All paths start at mods/skin-loader. Addresses use the Switch 1.4.0 main. These are source checks, separate from gameplay evidence.

## From raw archive to wearable model

* In core/src/convert.rs require a model and material sharing skins\ID\PART or a stock player\mod\G\plNNN\G_PARTNNN stem.
  Skip foreign files and mixed raw genders. Preserve stock common paths only for identical content.
  Rename internal entries and MRL texture references. MOD material names can remain intact.
  Write modified MRLs with stored zlib blocks. Keep lighting changes at load time.
  In src/saved.rs use skins/FOLDER under the save's SkinLoader directory.
  Preserve inferred gender, name and author in skin.json. SLS3 fingerprints header and rows per raw part.
  A matching stamp alone cannot detect every payload change.
* In src/weapons.rs scan arc/weaponskins/FOLDER first. Require skin.json for converted wTT.arc.
  Derive ID from the first converted primary model or generate it. Reject duplicates and foreign archives.
  Search flagged armor folders again for one raw weapon of any filename. Multiple weapons there contribute none.
  Use core/src/weapon.rs for type and base. Rename primary and secondary to weaponskins\ID\wTT and the _1 suffix.
  Put other owned files below that stem. src/saved_weapons.rs stores weaponskins/FOLDER, SLW1 and per-type fingerprints.
  Preserve base in the manifest. List immediately, wear after ready. Persist weapon_wTT=FOLDER.
  The Weapons page shows 14 types in game order. Unsupported rows remain gray.
* In src/weapon_hooks.rs redirect the fifth stack argument at 0x27b34c only for kind 34 and slots 23 and 24.
  Preserve kinds 35 and 36. Redirecting at 0x2875c0 instead can change motion selection.
  Install the exact tap first. At 0x154310 require r1 = main + 0x1557044 and a virtual model in r8.
  Use r6 for type. Replay mov r3,r8 on both paths before 0x1543c8.
  See tests/weapon_probe.py and tests/tap_probe.py.
* core/src/weapon_wear.rs reads equipped type at hunter +0x13c4 indirect +0x4d4.
  Reconcile slots 7 and 8 for supported pieces. Match peer fingerprints within type, taking the first match.
  Keep native motion and display type. Find primary by completed archive path, secondary by continuing the hash with _1.
  Missing primary fails. Clear an absent secondary through 0x3071f8.
  Restore the base weapon carry type at part +0x13ac via 0x13f5d4 when available.
  src/weapon_color.rs resets skin color 3 to white via 0x53ae0c after 0x28799c.
* src/hide_weapon.rs intercepts 0x27bdd8 with apply=1. Temporarily add only absent bits 7 and 8 at hunter +0x2464.
  Include invisible equipped armor bits 0–4. Call through and remove only added bits.
  For skipped hunters only, update part +0xc bit 11 and restore from the mask when needed.
  Vtable slot 10 identifies town 0x28cdcc as always sheathed.
  For quest 0x29c368 require +0x2749 bit 0 clear and part 7 off joints 8, 11 and 12.
  Exclude previews, cats and flying kinsects. Weapon hiding applies locally across members.
* src/palicos.rs walks arc/palicoskins breadth first to depth 10. Queue starts at 64 and doubles.
  Depth, allocation and path cuts log. Each b.arc, h.arc or w.arc directory can define a skin.
  Require model and material with matching number in core/src/palico_files.rs.
  Generate ID from relative path and save the path for selection.
  Prefer skin.json, then nearest non-layout directory. Disambiguate with core/src/palico_names.rs.
  Ignore free-form text files.
* src/saved_palicos.rs converts under palicoskins/ID. Rename owned entries to palicoskins\ID\P and P_BM.
  Put other otNNN files under P and preserve otomo\mod\common.
  Match moved converted copies by ID and source.bin before deleting redundant save copies.
  Add unmatched moved skins after raw ones.
* src/palico_hooks.rs gates choices until request 0x2837fc and tap 0x1543d8 are active.
  Require r5 kind 47, r6 part 5, 7 or 11 and r8 virtual model. Resume at 0x1543e0.
  core/src/palico.rs uses +0x13cc and unit data +0x300 bits 0–1 for wearer.
  Require local member online or resolve peer tags. Preview only without a live local unit.
  Check hunter units and four sOtomo entries. Reconcile slots 0, 4 and 7 through 0x2899fc.
  Attach cats before hunters. Use body display +0x23ac, head +0x23a8 and matching strands.
  Stop after the weapon model. Avoid hunter collision.
* src/look.rs and core/src/palico_lighting.rs distinguish current hunter and Prowler armor.
  Persist nondefault cat looks by ID under [palico_skins]. Give Prowler precedence on a shared skin without a live hunter.
  Companion lighting supplies the mode, current armor supplies preset and sides. Fall back to Prowler skin then defaults.
  Prowler weapons follow weapon lighting. Companion weapons follow companion lighting.
  Recompute on settled updates. Reload if a loaded worn skin changes look.
  src/area_color/face.rs tracks player then two companions. Use joint 3 as cat head and neck.
  Select the first wearer by texture. Without one omit face and bent lighting.

## Voice selection and request ownership

* core/src/voice.rs tries matching gender .arc, voice.arc, v.arc and opposite gender before nested player/com/G/vo/NN.arc.
  Keep reserved names out of weapon detection. Require one request table and bank in a single voice directory.
  Rewrite the 19-byte prefix throughout table and bank to skins\vo\HHHHHHHHv\ with ID CRC in hex.
  src/voices.rs compares SLV1, filename, fingerprint and ID CRC. Remove obsolete copies and accept already renamed ones.
* Follow, Off or an explicit local gender pick affects live hunters. Peers need visibility, model permission and voice sync.
  Prowlers and previews retain game audio. Explicit picks stay local. A WAV-only set can overlay stock audio.
  src/voice_hooks.rs calls through at 0x4ea4c0 and 0x4e9c14 before supplying virtual number and table.
  Redirect the formatted path through the load filter. Compare +0x24a0 and request archive slot 27.
  After load use manager lookup by hash and setter 0x4d5e30. Failed voice loads revert for this session.
* src/voice_volume.rs scales base and current volume after 0xbe598c by bank path for all players, even without skins.
  New settings affect new clips. The control stops at 400%. Game gain can clip at 2.
* core/src/voice_set.rs maps clips 00–11 to r and 100+10r through 102+10r. Map 05rev only to request 20.
  Use + lists of known distinct triggers. Bare numbers extend item or Art lists.
  _N marks takes except IDs following use_ or art_. Use art_all_1 for generic Art take one.
  Assign triggers 1000–1029, items 2000 plus ID below 10,000 and Arts 12000 plus ID below 1,000.
* src/voice_set_build.rs expects 16-bit mono 48 kHz PCM within 16 MiB per file.
  Keep names within 121 bytes and sets within 65,533 files for two extra archive rows.
  Bad formats, allocation failure or groups exceeding 1,023 takes can disable a set.
  Count first, allocate exact lists and align data to 0x8000.
  core/src/wave.rs and core/src/dsp.rs encode DSP-ADPCM one clip per frame.
  core/src/voice_set_files.rs stores a wave once at gain 127 with parameters per group.
  Set group bit 27 to avoid immediate repeats.
* Compare set.bin SLW6, skin ID CRC, filenames and sizes. Same-size edits can evade invalidation.
  Store request lengths in milliseconds. Accept matching moved set.arc and stamp, checking skin identity without sources.
  Preserve saved sets while voice/ exists. Use suffix w in the internal prefix.
  src/voice_sets.rs loads for four tracked hunters. State & 0x11 includes failure. Publish only after table lookup.
  After the longest line plus one second unwanted, stop routing and drop table and archive references next update.
* src/face_voice.rs routes before 0x4ed798 calls through. Muted requests call through and return zero.
  Compare slot +0x20 with owner +0x1c indirect +0x1290. Require a tracked owner, ready set and low-16 request match.
  Acquire the replacement, swap, release old. Preserve the original table for mouth detection.
  Check slot lifetime, bank and request in eight records. Expire after three seconds.
* src/voice_triggers.rs polls quest hunters only. Town +0x2840 is a float.
  Compare action +0x2506/+0x250a, conditions +0x2840/+0x2844, blights +0x2850 and item +0x2520.
  In core/src/voice_trigger.rs detect category 1 or 128 item transitions and exclude drink follow-up 87 even after idle.
  Fire low health on crossing below 40% while alive, hunger at cap 150.
  Area leaving 255 starts quests. Phase 2 to 5 signals failure. Delay failure 300 ms and wait up to 15 seconds for either.
  Capture Art ID before 0x2ac4bc clears it. Prefer specific then generic. Other consoles call it too, without the slot, so the ID is unknown there.
  Check help at 0x277a1c including owner effects 0x17 and 0x34. Help, song and SP buffs avoid interrupting speech.
  Attempt the first available trigger via 0x4f0be8 locally. Its result is ignored.
  Mute competing voice requests for longest-take duration. Logs alone cannot prove audible playback.

## Client calls, loading and swaps

* src/plugin_api.rs scans executable mappings on first update even after game refusal or with no skins.
  Resolve aligned skinloader_on_register via core/src/nro.rs. Avoid imports dependent on load order.
  Check version and size before reading table tails. Both builds expose the same layout.
  Validate active kind, zero-based slot and compatibility before writing src/overrides.rs.
  There are 2 hunter, 15 weapon and 6 cat slots. Invalid reads return SKIN_OWN. Repeats succeed without reloading.
  Changes request reapplication and delayed sync. Preview still wins. Hunter overrides make voice follow.
* src/preload.rs requires checked base. Use manager +0x30 create with archive DTI 0x2124df0 and mode 2.
  Poll state byte +0x50 bits 0 success and 4 failure. Balance holds via release +0x3c.
  Refuse hold 256 to avoid byte overflow. Roll back partial refusal. Wait for copies or filters to enable remaining pieces.
  A refused piece stays refused while held.
* src/fast_swap.rs snapshots nine part states around 0x288954 for the local hunter.
  State 2 waits, 3 attaches, 5 installs, 7 links joints and poses, 6 and 8 can go idle.
  Ordinary acceleration needs progress and work in 2–6. Leave linking and finalization their own updates.
  With parts tap and no remaining wait after first call, try seamless completion.
  Bound extra calls at eight ordinary or sixteen seamless and defer excess.
  src/seamless.rs requires idle parts and hunter +0x13d0 state 2 before setting 3. Refill banks when archives settle.
  Readiness also needs +0x2500 bit 9 and +0x13d4. Hold physics two updates, build from rest and reset strands with +0x320 = 1.
* src/move_pass.rs calls through at 0x954a68. During local changes starting in states 2–8 check playing layers for zero roots.
  Compare +0x580 with last root +0x560 at stride 320. Correct position from pre-pass position plus previous movement.
  Update step +0xee0 too. Attribution of the zero root to model reset remains inference.

## Material and draw checks

* src/settings.rs allocates 12 KiB plus 66 bytes per hunter skin and 80 per cat skin per buffer.
  core/src/skin_lines.rs writes eight hex fingerprint digits, mode, style, sides, visibility, four hex part digits and name.
  Without [skins], read legacy mode and both-sides sections by low 24 bits. Rewrite on save.
  Debounce option steps 15 updates or apply on close. Pause skins for reload, wait for quiet reconciliation up to 300 updates,
  then wait 30 more. Texture eviction timing is inferred.
* MRL 0x22 has counts at +8/+12 and texture/material tables at +0x14/+0x18.
  Texture rows span 0x4c with path +12. Material rows span 0x3c with block offset +0x34.
  Low 12 command-count bits cover 12-byte commands. Kinds 0–3 encode option, block-relative buffer, sampler and one-based texture.
  make_skin.py --lit uses Standard templates preserving name, states, maps and UVs. Take CBMaterial bytes 16–31 from the template.
  --brightness changes three diffuse floats. --texture-brightness changes DXT5 endpoints, preserving alpha and indices.
* src/texture.rs at 0xb518a0 acts after read and before GPU upload for all three skin prefixes.
  Only DXT5 0x17 up to 64 MiB gets adjusted. Scale RGB565 endpoints at block offsets 8 and 10 using a 65,536-entry table.
  Apply saturation around Rec. 601 gray then brightness. Keep BC4 and shared textures intact.
* src/lighting.rs edits MRL before relocation at 0xb45770. Use path +8. core/src/sides.rs optionally changes RSMesh to RSMeshCN.
  Preserve bias variants and weapon culling. Back faces keep normals. Both builds allow sides.
  core/src/unlit.rs preserves animated lit rows with word 12 or 14 set.
  Unlit fits twelve commands in place and keeps alpha. Soft zeros specular and halves albedo and emission on lit materials.
  Original leaves lighting intact. Soft and Original depend on normals. Shaded and Anime use rebuilt programs over Unlit.
  Fast uses Unlit. Weapons map Anime to Shaded and use Toon unless following armor.
* src/area_color/shading_cache.rs retries save access ten times at one-second intervals.
  Validate cached control FNV-1a hashes eight per update. Cache up to 128 shader records and 16 codes.
  Fall back to package walk or root.arc for misses. programs.rs walks 256 records per update and rejects counts above 6,400.
  shading.rs tracks 64 program pairs and logs skipped shaders beyond 32 builds.
* src/area_color/scene.rs scans every 60 updates or within 15 on stale vtables.
  Read grading +0x750, bloom threshold +116 and color +96, and up to four overlays.
  core/src/light.rs fits gray 0.75 and white over rows 137–197 of 256 every ten rows.
  Fit bloom spread from 1 at threshold 0.25 to 2.3 at 0.55. Ignore adjacent scene bloom.
  Combine lowest fits by Rec. 709 luma to preserve tint. Boost by 1 + 0.45 times (1 minus lowest/shared).
  Clamp gain to 0.25–1. Approach by one tenth per update. Zoom and pale tinted colors can escape the fit.
* src/area_color/nvn.rs replaces seven table pointers directly. Track command buffer, program, texture 0 and fragment uniform 1.
  materials.rs marks textures after 0xb4570c. Track 65,536 slots and 512 known textures.
  Ignore unavailable objects, refresh registrations and forget finalized textures. Untracked draws can stay plain.
  Require Base Color, known skin, valid material binding and gain buffer, plus auto adjustment or shaded texture.
  Write gain at byte 48 in the 4 KiB pool. Restore full original address and size after drawing.
* core/src/style.rs packs four style floats at 112, 32 extra at 256, 16 comic at 384 and eight face values at 448.
  Remove HDR and material factors before shading and restore afterward. Toon works in sRGB.
  Warm and Comic work in linear light. Warm bends toward body forward and suppresses rim in shadow.
  Comic uses a squared second tone, 1.25 lift and hard rim. Square percentage knobs except linear face shadow.
  Preset changes reload. Knobs update next draw. Outline requires known polygon state.
  Restore culling and vertex binding 2 after the expanded ink pass. Skip shadow maps and transparent pixels.
* src/area_color/camera.rs prefers viewport zero. Use scene camera fallback.
  cast_shadow.rs uses the prevalent slot-zero texture in the target, tracking frame writes for registered masks.
  Blended pixels need shadow_map.rs instead. Detect sampler 0x640 with vertex bindings 3 and 1 sized 368 and 432 bytes.
  Bind map to fragment texture 1 and restore uniforms 2 and 3. Missing map keeps zero weights on blended draws.
  Anime faces sample toward light by 24 units using texture 2. Fade from four units below neck to the neck.
  Track head geometry by index buffer, base vertex and count for next-frame shadow depth shift.
  Restore depth range after the draw. Pass hard-float range arguments in s0 and s1.
* src/area_color/two_pass.rs keeps alpha at least 0.5 with normal depth writes and lower alpha without writes.
  Restore copied depth state after rendering. Shaded and Anime read cut values at fragment binding 1.
  Plain Unlit uses a stock-vertex twin and binding 2 to preserve native material data.

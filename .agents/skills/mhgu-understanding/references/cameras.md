# Cameras and projection

## Camera snapshot and projection

Inside the viewport function (`0xb8909c`), the `sCamera::Viewport` argument's +0x24 (`mpCamera`, 36 decimal, below) points to the camera: `uQuestCamera` (vtable main+`0x1730d0c`) in quests, `uVillageCamera` (main+`0x1730e10`) in the village (saved DTI; both `uFestaCamera`, as is `uSubSceneCamera` main+`0x1730d90`). Check mappings/class and copy view/projection arrays and rectangle while native arguments are alive. Never retain matrix pointers for the render callback. Record the camera/viewport and actual display dimensions when diagnosing resolution-dependent placement.

- `0xb8909c` returns 0 when the viewport's `mVisible` is clear, else 1. Its three direct callers (`0xb8a830`, `0xb8aa88`, `0xb8add8`) skip the rest of that viewport's drawing unless it returned 1. So a hook must return the original's result. Bytes. A plugin whose detour always returned 0 turned the whole screen black, with no error in the log. Run on MHGU Recomp; the link is inference, as no fixed build was run.
- `0x885844` takes the view in r1, the projection in r2 and the rect in r3. Only one of its 29 direct `bl` sites, `0xb8961c`, is in the viewport function. There r0 is the viewport function's own r1, not the viewport or the camera. Bytes. It is probably a `cDraw`: the function writes an array at its +199916, right after `mBranchNum` (+199912, DTI). Inference.
- So a hook that copies the matrices on every `0x885844` call can end up with another camera's. Hook `0xb8909c` too and remember its viewport while the original runs. Copy only when that viewport's `mpCamera` is a `uQuestCamera`. A plugin without this filter drew no overlay with a monster locked, and logged no error. Run on MHGU Recomp; the missing filter is the likely cause, unproven.

The perspective builder main+`0x7c617c` stores `cot(fov/2)/aspect` at `[0]` and `cot(fov/2)` at `[5]`, so `[5]/[0]` is the picture's shape; it leaves m[8]/m[9] at 0 (a host upscaler may write jitter there).

Native matrices use row-vector conventions (`clip = v * M`). To project with column vectors, build a row-major world-to-clip matrix that also transposes the result:

```text
world_to_clip[row*4+col] = sum(view[col*4+k] * projection[k*4+row], k=0,1,2,3)
clip = world_to_clip * [world_x, world_y, world_z, 1]
```

Require finite values, positive display dimensions, and w>0.00001. Native clip bounds are x/y in[-w, w], z in[0, w]. Map pixels as `x0+(x/w+1)*width/2`, `y0+(1-y/w)*height/2`; screen Y points down.

The game can present a smaller crop of an unchanged swapchain (handheld mode). sFestaRender (exact-type ID `0x300a6cd8`) keeps the applied size in its inherited mDisplaySize at +0xb8/+0xbc; +0xb0/+0xb4 are requested values that may still be pending. Native main+`0xbc0874` calls SetCrop main+`0x86a24c` and then updates that pair.

## Which camera renders

DTI gives offsets in decimal; code and the lines above use hex. They are the same fields: `mViewport` +48 is +0x30, `mpCamera` +36 is +0x24, so viewport 0's camera is sFestaCamera +0x30 + 0x24 = +0x54. A viewport's +48 (`mVisible`) and a camera's +48 (`mFarPlane`) belong to different objects.

- `sFestaCamera` sits in cell main+`0x184d750`. Its `mViewport` array starts at +48, 432 bytes per `sCamera::Viewport`. Room for 8 fits before `mVirtualRect` at +3520. DTI.
- A viewport has `mpCamera` at +36, `mpTestCamera` +40, `mVisible` +48, `mNo` +49 and `mPriority` +50. DTI.
- Viewport 0's camera is sFestaCamera +0x54. The game's camera gates read it as the current camera (`0x18ffc`: `ldr r4, [r0, #0x54]`). Bytes.
- Camera classes, by vtable: `uQuestCamera` `0x1730d0c`, `uVillageCamera` `0x1730e10`, `uSubSceneCamera` `0x1730d90` (all `uFestaCamera`), `uFreeCamera` `0x178aaf0` and `uMotionCamera` `0x178c348` (`uCamera`). DTI.
- Each one keeps `mFarPlane` +48 (0x30), `mNearPlane` +52 (0x34), `mAspect` +56 (0x38), `mFov` +60 (0x3c), `mCameraPos` +64 (0x40), `mCameraUp` +80 (0x50) and `mTargetPos` +96 (0x60). DTI for the first four; inference for `uMotionCamera`, from its `uCamera` parent.
- In the village and in quests, viewport 0 holds the first `uVillageCamera` or `uQuestCamera` a unit walk finds. Run on MHGU Recomp.
- Viewport 7 holds a `uFreeCamera` at 0, 200, -700, looking at 0, 200, 0, in every area. Title and loading screens put another such camera in viewport 0. A `uSubSceneCamera` once filled viewport 6 before the first area. Run on MHGU Recomp.
- Village, hub and house cameras can't be turned by the player. A capture of `uVillageCamera` samples in the camera function's arguments lagged the picture (one MHGU Recomp report; cause unknown).
- The village uses the same camera kind and the same screen shadow mask as quests, so a camera is not why shadows differ there (see `rendering.md`, "Lights and shadows"). Run on MHGU Recomp.

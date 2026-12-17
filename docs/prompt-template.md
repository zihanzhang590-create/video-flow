# Video Prompt Template — English Five-Section Refinement Guide

> **Language rule:** every new video shot prompt is written in **English**.
> Learn the *level of detail*, not the sample's settings: a prompt works when the camera motion, place, timeline, materials, light, sound and exclusions are all pinned down so the generation agent has nothing left to guess. Duration, camera rig, number of shots and aspect ratio always follow **your** film — the five-section structure is the only fixed part.

## Output contract

Send the filled-in prompt to the generation agent inside that shot's `storyboard.md` or `spec.json` `storyboard[].desc`. Screen text is `none` by default; if text is required, give the exact wording and placement in the dispatch's text/title field.

## The five-section skeleton

```text
<THEME / LOCATION> — <TIME / ATMOSPHERE>
<VIDEO TYPE> / <DURATION> / <SHOOTING METHOD>

A cinematic <DURATION>, <ASPECT RATIO>, <FPS>, photorealistic <LIVE-ACTION / DOCUMENTARY / AERIAL> video —
one continuous unbroken shot, no cuts, no scene changes, no transitions, <CAMERA PERSPECTIVE>.

01 CAMERA & MOTION
02 SETTING & TIME
03 SHOT PATH & TIMELINE
04 PHOTOREALISM & TEXTURE
05 AUDIO
CONSTRAINTS
```

`CONSTRAINTS` is optional; put global exclusions there (no text, no subtitles, no watermarks, no logos, no extra shots, no AI-smooth morphing...). Keep the five numbered sections in order every time.

## 01 CAMERA & MOTION

State duration, speed and shooting method, then the exact camera path, motion quality, start / end points, parallax evidence, and what the camera must **not** do.

```text
A <DURATION> <shooting method: single continuous handheld shot / multi-shot sequence / fixed camera / ...>,
real-time speed, <camera rig: handheld phone / gimbal / drone / ...>.
The camera moves <path: forward along the bank / descends vertically / orbits slowly / ...> with
<motion quality: subtle breathing, natural sway, gentle steps, stabilized glide, ...> — continuous
and smooth, never jumping, never teleporting, never snapping direction.
Parallax: foreground <element A> and <element B> slide past the lens; distant <reference> steadily
grows larger / falls into soft focus; <ground / water / ...> flows backward beneath the camera.
<When it slows, where it stops, what it looks at; otherwise "never stops before the end".>
Exclusions: not slow motion, not time-lapse, not a drone, not a slider, not CGI. <Keep only the ones that apply.>
```

Key points: not merely "the camera moves" — say **how, how fast, with what texture, and what it never does**.

## 02 SETTING & TIME

Pin down a specific place, the time and weather, the state of surfaces, why materials are worn, and the light direction / color temperature / contrast with a negative list.

```text
The exact location is <specific place>, not a generic <region>.
<Time + weather/season>, with <environment state: fine ripples and real reflections on the water /
thin mist and moisture in the air / fresh snow and low cloud / ...>.
Along <path> are <architecture / terrain details: material, wear cause, stains, drips, reflections, ...>.
The ground is <surface material and state: wet stone slabs with water in the seams reflecting the sky / ...>.
The overall light is <light direction, color temperature, contrast: soft overcast morning light /
warm low golden side-backlight / ...>; no <postcard saturation / HDR / beauty smoothing /
over-sharpening / ...>.
```

Key points: name the place with "is X, not generic Y"; give each material a **reason** for looking worn (rain soaking, long use, wind erosion...); include a negative list for the grade.

## 03 SHOT PATH & TIMELINE

Cover the **entire** duration. Split the timeline according to the real length and rhythm — 10 seconds might use 4–7 beats, 5 seconds 2–3 beats, a multi-shot film one block per shot. Never force 10 seconds / one take / six beats.

```text
- <a>–<b>s: The camera <position and movement>. <Foreground/midground/background details>. A foreground
  <element> passes the lens, creating clear parallax.
- <b>–<c>s: The camera continues <movement>, passing <element/person/prop>. <Subject detail and
  state>, <motion: cloth / hair / water / dust driven by wind or movement>. Distant <reference>
  becomes larger / clearer.
- <c>–<d>s: The camera <movement>; <subject> is doing <action as a process — not "a boat passes",
  but "the hull moves forward, the oar enters and leaves the water, real ripples break the
  reflections, the boatman's weight shifts with each stroke">.
- <d>–<e>s: The camera passes <detail>, while <small natural action>. The camera keeps moving.
- <e>–<f>s: <Transition / deceleration / turn / stop>; <what the environment or subject is still doing>.
- <f>–<g>s: <Final resting point: where it stops, what it frames, how long it holds>; if nearly
  still, water, leaves or fabric still move — never a frozen photo.
```

Key points:

- Each beat is one visual focus with concrete, filmable nouns and verbs.
- Write subject actions as **processes with cause and effect**; never treat a person, animal or object as a static prop.
- State foreground / background parallax in every beat.
- Describe the hand-off between beats (slow down, turn, cut, stop) and cover the full duration with no gaps.

## 04 PHOTOREALISM & TEXTURE

Align materials and optics item by item with "real A, real B, real C...", then grade, set wear, texture depth, and structural stability.

```text
Real <material 1>, real <material 2>, real <optical detail: Fresnel reflection and fine ripples on
water>, real <atmosphere: thin mist>, real <material 3: wood grain / roof tiles>, real <material 4:
fabric fibers>, real <details: skin pores and hand texture>.
<Grade and post: subtle natural film grain, low-saturation morning light, soft shadows / ...>.
<Prop wear: the boat's old paint and scuffs, creases in the canvas cover, frayed cloth edges and
slight translucency.>
<Depth: the willow leaves separate into fine layers, not a flat texture map.>
<Structure: all architecture keeps stable perspective; arches, steps, posts and eaves never warp or melt.>
```

Key points: real materials + real wear + real light; state depth ("not a texture map") and structural stability; keep film grain and restraint rather than a plastic "AI smooth" finish.

## 05 AUDIO

Enumerate the sound bed and bound it. Write the sound design and levels explicitly if BGM / voice-over is wanted.

```text
Natural ambient sound only: <sound 1: distant waterfall / canal water>, <sound 2: footsteps on
wet stone / oar strokes>, <distant indistinct voices / birds at dawn / wind in fabric>.
No music, no voice-over, no exaggerated sound effects.
```

Key points: "only ..." plus "no ..." — or, for a narrated piece, specify voice-over language, delivery, BGM style and relative level.

## Self-check

- [ ] Does every beat contain concrete nouns, actions, numbers or filmable images — no vague praise words?
- [ ] Does each visual element carry material or state (wet, old, creased, reflective, misty, dusty)?
- [ ] Are subject actions written as processes, not one-line "passes by"?
- [ ] Is camera movement explicit (direction, speed, texture, start/end) with a clear exclusion list?
- [ ] Is the location pinned down, and does the light spec include color, contrast and a negative list?
- [ ] Does the timeline cover the full duration, split to the real rhythm (not forced to 10s / six beats / one take)?
- [ ] Does section 04 cover grade, wear, depth and structural stability?
- [ ] Does section 05 enumerate and bound the sound?
- [ ] Is everything unwanted written as an explicit "no ...", and is the prompt entirely in English?

## Examples

- English full example (10s, 16:9, top-down drone descent over a plateau waterfall): [`examples/prompt-plateau-waterfall-drone.md`](../examples/prompt-plateau-waterfall-drone.md)
- Chinese source sample kept for reference on the level of detail: [`examples/prompt-live-action-wuzhen.md`](../examples/prompt-live-action-wuzhen.md)

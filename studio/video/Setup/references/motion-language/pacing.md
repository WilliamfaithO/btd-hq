# Pacing a construction

Use the selected effect's `pacing` in recipes/effects-catalog.json, returned by `effects.py show <id>`, or its readable Recipes/effects page. Read only the relevant construction. The creator describes the result; the editor authors the timing without a recipe picker or another setup step.

## Speech first, movement second

Choose the thought, source detail and meaningful word that cause the action. Mark first visibility, contact/result and release separately. A graphic may anticipate a result when that improves comprehension, but do not accidentally reveal evidence, completion or a punchline early. Ordinary captions still reveal a complete short phrase together on one line.

Recipe ranges are authored starting points informed by the included curves and construction knowledge. They are not historical measurements of every effect, compulsory totals or automatically applied presets. Follow current creator direction and learned style. Related phases may overlap. A complex diagram or demonstration may need much more time than its short entrance: let the actual explanation and reading determine that hold.

Start with a quick approach, clear contact, short settle, useful still result and deliberate handoff. Do not distribute a short action across the whole scene. A fast entrance can lead into a long readable hold. A slower edit can retain decisive catches with more room between them. Do not create constant activity just to look energetic.

## Time and frame references

| Action | Starting point | At 30fps |
| --- | --- | --- |
| Short reveal/approach | 0.10–0.18s | about 3–6 frames |
| Small settle after contact | 0.06–0.14s | about 2–5 frames |
| Offset within one related group | 0.04–0.10s | about 1–3 frames |
| Short handoff/clear | 0.08–0.20s | about 2–6 frames |
| Complete short phrase/result hold | 0.45–1.10s initially | extend through the spoken thought |
| Real evidence/detail hold | 0.90–2.00s initially | extend for the actual reading/operation |

Use the effect's more specific ranges where supplied. This is not a fixed scene length or a minimum graphics quota. If dense copy cannot be understood in the available passage, simplify, crop to a useful detail or choose another construction.

Author in seconds, then sample at the actual output cadence. One frame is `1/fps` seconds; use the rational rate for 30000/1001 or other fractional cadence. Use the first frame at or after a spoken onset, with MotionCraft.onset's existing numerical tolerance. Four frames at 30fps are about 0.133s and eight frames at 60fps. For a literal one-frame accent, use one frame at the selected cadence. Avoid repeated/high-contrast flashing.

## Shape references and their time basis

The editable paths in workflows/motion-language/components.js provide concrete shapes:

- A title catch reaches nearly final geometry by 4/30s and has a scale-1 resting sample at 0.22s in its local path.
- An icon catch reaches near-final opacity/scale around 5/30–6/30s and has a resting sample at 0.32s.
- A card path separates approach, first overshoot and diminishing correction at 0, 0.035, 0.085, 0.135, 0.23 and 0.38s.
- A stamp approaches, contacts near 0.115s and settles at 0.21s in its local path.

These local-path times do not guarantee the same wall-clock duration in a composition. Sampler speed, effect phase clock and authored remapping affect playback. Normalize travel to the actual layout and inspect the resulting motion. Choose the response for the material; not every object should bounce.

See [contact and reveal recipes](contact-recipes.md), [handoffs](handoff-recipes.md), [layout](layout-recipes.md) and [sequences](sequence-recipes.md) for construction relationships.

## Apply timing in editable source

The catalog's `pacing` is authoring guidance, not a new render API. Adding an effect by id does not parse its table into keyframes. Explicitly author the selected construction in the existing recipe/composition and record important beats in the existing plan. Do not add a parallel pacing document or another approval gate.

Read the selected component's `q` thresholds before using its phase controls:

- `start` and `end` define the visible interval. Extending `end` does not by itself slow the entrance.
- Without word anchors, `inputs.active_seconds` sets the time to advance from phase 0 to `inputs.hold_phase` (default 8), not each sub-action's duration. Before release, a phase span of Δq takes `Δq * active_seconds / hold_phase` seconds. Default active time is 1.6s for snappy and 2.4s for relaxed. A short event can end before reaching its intended readable state.
- The unanchored clock advances toward phase 10 in the final release window (up to 0.12s). Only components with matching exit construction visibly respond; event end otherwise hides the host. Inspect or author a real handoff rather than relying on disappearance.
- `inputs.phase_words` resolves ordered native-frame word anchors into `clock_anchors`. Phases are component coordinates, not seconds. The existing clock moves from the current knot toward the next phase target in the first up-to-0.133s (0.2s relaxed) of that interval, then holds just below that target until its anchor. Intermediate contacts can therefore happen before the target word. Declaring a contact phase on a word does not guarantee contact there. Inspect the actual threshold and bind sound to visible contact. After the last anchor the phase holds; author a later exit boundary or an explicit custom exit when needed.
- If this mapping cannot express the intended relationship, author individual actions from absolute native-frame word times in the same seekable composition. Do not time-stretch an entire multi-step sequence to approximate one contact.

For a custom action, use the deterministic root clock. This example describes an editor-authored 0.16s move and separate 0.12s exit, not a ready-made effect or new recipe input:

```js
const at = MotionCraft.onset(words[wordIndex].start, fps);
const leaveAt = MotionCraft.onset(releaseSeconds, fps);
const progress = MotionParts.ease((time - at) / 0.16);
const exit = MotionParts.ease((time - leaveAt) / 0.12);
// Drive chosen geometry from progress and exit; hold the resolved pose between them.
```

Derive every frame from time, without play-once DOM transitions or accumulated state. Keep source video on framework-owned time. A longer speech pause holds the resolved pose rather than causing a slow crawl.

## Coordinate layers and sound

Choose the leading action. Containers, attached labels, shadows, mattes and captured content share geometry; numbers and chart marks share data. Overlap a following action with a decaying settle only when attention remains clear. Short group staggers belong to related objects; independent spoken ideas need their own anchors.

Use the recipe's material/contact cue. Trim leading silence, align the audible event to visible contact and avoid doubling useful recorded sound. A moving hold normally stays quiet. Do not add sound to every caption, count increment or natural gesture. Speech stays primary; music remains separate. Listen to the exact exported passage.

For example, on a phrase beginning “four new requests,” a notification can approach for 0.14s, change the total at contact, settle for 0.12s, then hold through the explanation. The next request follows its own word/beat. “Faster” can tighten the approach/gaps or reduce redundant arrivals; “slower” can extend useful holds/spacing. These are editable choices, not a permanent style rule.

## Verify the result

Inspect the encoded passage at first visibility, fastest travel, contact ± one native frame, settle, readable hold and handoff. Check phrase onset, complete words, phone-size reading, source time, matte/track registration and actual sound together. If time is too short, simplify before accelerating everything. Apply timestamp feedback with the existing section-first revision flow. Successful metadata and rendering do not establish taste or pacing.

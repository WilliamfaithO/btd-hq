# Subject extending beyond a video card

The video shrinks into a card and your head and hands pop out of it.

Adaptable construction recipe. Interpret the creator's brief; combine or change this mechanism rather than reproduce a fixed look.

## Visual direction

Fit the actual source, preserve the creator’s identity and use only the depth/material this action needs.

## Construction

1. Keep the exact source RGB and full-body matte registered.
2. Shrink the base picture and its border together.
3. Retain the full-size foreground crossing above the seam.
4. Match the source time, grade and camera in both regions before returning.

## Pacing

**Spoken trigger:** Let the framing change emphasize a spoken turn; the foreground crosses the card edge as the card resolves.

Authored starting ranges informed by Motion Language. Adapt to the actual speech, source and creator direction; these are not measured durations for every effect or automatic runtime settings. Time starts at the relevant action, not at the beginning of the entire scene. Related phases may overlap; these rows are not a mandatory total length. A reading range is an initial allowance: keep the result through its actual spoken point, extend for dense copy, and simplify if the available time is too short.

| Action | Starting duration | How it moves |
| --- | --- | --- |
| Card reframe | 0.16–0.30s | Move the base image and matching foreground together into the smaller card. |
| Edge crossing | 0.08–0.16s | Let the existing head/hand silhouette extend beyond the card; this overlaps the reframe. |
| Gesture hold | 0.55–1.30s | Keep the composition stable while the real performance supplies movement. |
| Return | 0.12–0.24s | Restore the full frame or carry the card into the next scene without a source-time jump. |

**Layer coordination:** Base and foreground must match source frame, scale, crop and time on every frame.

**Faster:** Use one crisp reframe and a clean hold; do not add repeated zooms to every gesture.

**Slower:** Allow the performance to breathe in the held card rather than slowing matte and base independently.

See [pacing and speech anchors](../../Setup/references/motion-language/pacing.md) for frame conversion, measured curves and how to apply these ranges in editable source. These ranges are guidance; adding an effect does not automatically apply them.

## Sound

One short frame catch, optional light motion cue; no sound on each naturally moving hand. Trim leading silence, align to visible action, keep speech primary and listen to the exact export.

## Inspect the actual passage

Check hair, fingers and the moving seam at peak travel and the return; any doubled subject is a failure. Review first visibility, fastest travel, contact, settle, the readable result and the handoff with neighboring footage, captions and sound. A successful render does not establish good pacing.

## Inputs and dependencies

- The creator’s own talking-head footage.
- Source fit: Measure head/body/hand bounds and keep their masks aligned with the source video.
- A full source-matched alpha foreground, matching original geometry/cadence, with source and foreground hashes. The included sample foreground cannot be reused for another recording.

## Editable controls

- timing
- copy
- creator fonts/colors
- placement
- hold
- action duration
- settle
- reading hold
- handoff
- layer offset

## Avoid

- Use a continuous medium or wide shot with space around the head and gestures. Hair, fingers, hoods and overlapping silhouettes require careful mask review.
- Do not substitute generic floating cards or automatic glow for the named mechanism.

## Editable source and construction notes

- Setup/workflows/motion-language/effect-components.js

[layout recipes](../../Setup/references/motion-language/layout-recipes.md)

Inherit the selected creator style. Materials and special looks are deliberate per-effect choices.

No demo media is distributed. Use the creator's actual footage, captures, typography and evidence.

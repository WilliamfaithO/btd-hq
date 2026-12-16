# Editorial typography

Turn a short phrase into a sequence of scale and hierarchy changes.

Adaptable construction recipe. Interpret the creator's brief; combine or change this mechanism rather than reproduce a fixed look.

## Visual direction

Creator typography, one chosen field color and sparse rules.

## Construction

1. Catch the opening phrase at a clear large scale.
2. Promote the same phrase into a smaller anchor.
3. Reveal the next phrase from that anchor through a directional mask.
4. Use a distinct final catch and hold the complete thought.

## Pacing

**Spoken trigger:** Catch a complete display phrase on its first meaningful spoken word; later phrases follow their own clauses.

Authored starting ranges informed by Motion Language. Adapt to the actual speech, source and creator direction; these are not measured durations for every effect or automatic runtime settings. Time starts at the relevant action, not at the beginning of the entire scene. Related phases may overlap; these rows are not a mandatory total length. A reading range is an initial allowance: keep the result through its actual spoken point, extend for dense copy, and simplify if the available time is too short.

| Action | Starting duration | How it moves |
| --- | --- | --- |
| Phrase catch | 0.10–0.18s | Use a quick weighted approach; most travel occurs in the first few frames. |
| Settle | 0.06–0.14s | Stop near the final baseline with a small directed settle, not a long float. |
| Phrase hold | 0.45–1.10s | Keep complete words readable through their spoken thought. |
| Promote or handoff | 0.10–0.22s | Shrink the earlier phrase into an anchor or mask in the next phrase; avoid a full reset. |

**Layer coordination:** Measure the resting type first. If one phrase becomes an anchor, its baseline leads the next reveal.

**Faster:** Shorten approach/settle and transition gaps; do not turn ordinary captions into single-word swaps.

**Slower:** Hold phrases longer and use gentler travel; preserve a clear first-word catch.

See [pacing and speech anchors](../../Setup/references/motion-language/pacing.md) for frame conversion, measured curves and how to apply these ranges in editable source. These ranges are guidance; adding an effect does not automatically apply them.

## Sound

One rounded catch on a meaningful display phrase; ordinary caption groups need no repeated sound. Trim leading silence, align to visible action, keep speech primary and listen to the exact export.

## Inspect the actual passage

Check first visibility, settle, line fit and the entire readable phrase. Ordinary captions remain phrase-at-once. Review first visibility, fastest travel, contact, settle, the readable result and the handoff with neighboring footage, captions and sound. A successful render does not establish good pacing.

## Inputs and dependencies

- Two or three short creator-supplied phrases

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

- No gradient text or reflexive fade-up sequence.
- Avoid squeezing long copy into giant type.
- Keep one primary read at a time.

## Editable source and construction notes

- Setup/workflows/motion-language/effect-components.js

[contact recipes](../../Setup/references/motion-language/contact-recipes.md)

Inherit the selected creator style. Materials and special looks are deliberate per-effect choices.

No demo media is distributed. Use the creator's actual footage, captures, typography and evidence.

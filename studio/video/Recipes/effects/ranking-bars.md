# Ranking bars

Show a ranking changing across named snapshots.

Adaptable construction recipe. Interpret the creator's brief; combine or change this mechanism rather than reproduce a fixed look.

## Visual direction

A common baseline, stable labels, one emphasized series and quiet comparison bars.

## Construction

1. Show the first complete ranking before it changes.
2. Interpolate lengths and displayed values from the same data.
3. Reorder rows when the current values cross; labels travel with their bars.
4. Emphasize the final overtake once and hold the final order.

## Pacing

**Spoken trigger:** Name the comparison first; start the change on the spoken value or change in rank.

Authored starting ranges informed by Motion Language. Adapt to the actual speech, source and creator direction; these are not measured durations for every effect or automatic runtime settings. Time starts at the relevant action, not at the beginning of the entire scene. Related phases may overlap; these rows are not a mandatory total length. A reading range is an initial allowance: keep the result through its actual spoken point, extend for dense copy, and simplify if the available time is too short.

| Action | Starting duration | How it moves |
| --- | --- | --- |
| Establish labels | 0.15–0.28s | Catch the labels and shared baseline as a coherent group. |
| Change values | 0.30–0.65s | Animate bar length and number from the same interpolated data. |
| Reorder | 0.14–0.28s | Move ranks as values cross; this overlaps the data change instead of adding dead time. |
| Read outcome | 0.65–1.40s | Hold the final order. Hand the winning row or result to the next thought in 0.10–0.18s. |

**Layer coordination:** A shared data clock drives numbers, lengths and ranks. Layer arrivals must not imply unsupported intermediate values.

**Faster:** Remove decorative pre-builds and shorten interpolation; preserve the actual overtake and final values.

**Slower:** Pause on the initial and final comparisons, or split meaningful changes onto their spoken clauses.

See [pacing and speech anchors](../../Setup/references/motion-language/pacing.md) for frame conversion, measured curves and how to apply these ranges in editable source. These ranges are guidance; adding an effect does not automatically apply them.

## Sound

One restrained change or landing cue for the decisive rank change; do not tick every numeric increment. Trim leading silence, align to visible action, keep speech primary and listen to the exact export.

## Inspect the actual passage

Verify the crossing frame, shared scale and complete final labels; a smoother animation cannot change the data. Review first visibility, fastest travel, contact, settle, the readable result and the handoff with neighboring footage, captions and sound. A successful render does not establish good pacing.

## Inputs and dependencies

- Labels, comparable values and snapshot labels; sample data is illustrative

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

- No fabricated performance or inconsistent units.
- No label collisions or teleporting rows.
- Avoid a bright color per bar and persistent glow.

## Editable source and construction notes

- Setup/workflows/motion-language/effect-components.js

[sequence recipes](../../Setup/references/motion-language/sequence-recipes.md)

Inherit the selected creator style. Materials and special looks are deliberate per-effect choices.

No demo media is distributed. Use the creator's actual footage, captures, typography and evidence.

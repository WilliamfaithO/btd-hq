# Falling task pile

Objects fall, contact a floor, stack and clear together.

Adaptable construction recipe. Interpret the creator's brief; combine or change this mechanism rather than reproduce a fixed look.

## Visual direction

Creator-owned typography and materials with action-specific weight and a readable resting state.

## Construction

1. Establish the source and the device’s destination.
2. Use finite gravity and rebound; later objects land on the existing stack; a sweep moves the same objects away.
3. Preserve object identity through the handoff and review the exact encoded action.

## Pacing

**Spoken trigger:** Drop a task when it is named; let its contact demonstrate accumulating work or weight.

Authored starting ranges informed by Motion Language. Adapt to the actual speech, source and creator direction; these are not measured durations for every effect or automatic runtime settings. Time starts at the relevant action, not at the beginning of the entire scene. Related phases may overlap; these rows are not a mandatory total length. A reading range is an initial allowance: keep the result through its actual spoken point, extend for dense copy, and simplify if the available time is too short.

| Action | Starting duration | How it moves |
| --- | --- | --- |
| Fall | 0.16–0.30s | Accelerate toward the actual top of the existing pile. |
| Contact and rebound | 0.08–0.18s | Compress/rotate at contact, then rebound with reduced energy. |
| Settle | 0.10–0.20s | Stop on the new pile surface; another task can begin during the decaying tail if clear. |
| Read pile | 0.55–1.20s | Hold the accumulated tasks, then sweep or collect them in 0.12–0.24s. |

**Layer coordination:** Raise the landing surface as the pile grows. New tasks collide with the pile, not the original empty baseline.

**Faster:** Reduce the number of tasks and gaps; retain acceleration, real contact and a short settle.

**Slower:** Space task names and hold the final pile longer rather than making each object fall in slow motion.

See [pacing and speech anchors](../../Setup/references/motion-language/pacing.md) for frame conversion, measured curves and how to apply these ranges in editable source. These ranges are guidance; adding an effect does not automatically apply them.

## Sound

A material-matched impact for each actual landing, softer on later rebounds; no equal-volume bounce series. Trim leading silence, align to visible action, keep speech primary and listen to the exact export.

## Inspect the actual passage

Inspect the contact frame, surface height, reduced-energy rebound and label legibility. Review first visibility, fastest travel, contact, settle, the readable result and the handoff with neighboring footage, captions and sound. A successful render does not establish good pacing.

## Inputs and dependencies

- Short task labels, floor and stack bounds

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

- Do not use the same scale/fade path for every object.
- Keep caption ownership, face clearance and useful holds intact.

## Editable source and construction notes

- Setup/workflows/motion-language/effect-components.js

[contact recipes](../../Setup/references/motion-language/contact-recipes.md)

Inherit the selected creator style. Materials and special looks are deliberate per-effect choices.

No demo media is distributed. Use the creator's actual footage, captures, typography and evidence.

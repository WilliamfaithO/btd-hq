# Statistic chart

Explain how a value changes and where an event matters.

Adaptable construction recipe. Interpret the creator's brief; combine or change this mechanism rather than reproduce a fixed look.

## Visual direction

An honest axis, a legible line and a single event accent.

## Construction

1. Establish the axis and first value.
2. Draw the line progressively with its cursor and value derived from the same samples.
3. Introduce the event callout only when the cursor reaches it.
4. Land on the exact final value and hold.

## Pacing

**Spoken trigger:** Establish the axis and unit before the spoken trend; reveal the event label when the cursor reaches that data point.

Authored starting ranges informed by Motion Language. Adapt to the actual speech, source and creator direction; these are not measured durations for every effect or automatic runtime settings. Time starts at the relevant action, not at the beginning of the entire scene. Related phases may overlap; these rows are not a mandatory total length. A reading range is an initial allowance: keep the result through its actual spoken point, extend for dense copy, and simplify if the available time is too short.

| Action | Starting duration | How it moves |
| --- | --- | --- |
| Orient chart | 0.15–0.30s | Show baseline, scale and unit as a clear frame. |
| Trace change | 0.35–0.80s | Drive visible line, cursor and numeric value from the same data sample. |
| Event emphasis | 0.10–0.20s | Catch the event label at the actual crossing; overlap it with the trace only if clear. |
| Read result | 0.70–1.50s | Hold the final point and unit; hand the endpoint to the next idea in 0.10–0.18s. |

**Layer coordination:** Cursor, line and value share one clock. The event label follows its point, not a separate decorative delay.

**Faster:** Use fewer meaningful plotted points or a shorter trace; keep scale, event and final value legible.

**Slower:** Pause at a meaningful turning point and extend final reading time; do not turn the whole scene into a slow line draw.

See [pacing and speech anchors](../../Setup/references/motion-language/pacing.md) for frame conversion, measured curves and how to apply these ranges in editable source. These ranges are guidance; adding an effect does not automatically apply them.

## Sound

A restrained trace texture or one event tick; avoid constant numeric chatter under speech. Trim leading silence, align to visible action, keep speech primary and listen to the exact export.

## Inspect the actual passage

Check interpolated samples, event crossing, scale and final hold together. Review first visibility, fastest travel, contact, settle, the readable result and the handoff with neighboring footage, captions and sound. A successful render does not establish good pacing.

## Inputs and dependencies

- Sourced values, units, axis range and optional event index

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

- No independent decorative counter.
- Do not overshoot factual values.
- Avoid rainbow series, glow and misleading baselines.

## Editable source and construction notes

- Setup/workflows/motion-language/effect-components.js

[sequence recipes](../../Setup/references/motion-language/sequence-recipes.md)

Inherit the selected creator style. Materials and special looks are deliberate per-effect choices.

No demo media is distributed. Use the creator's actual footage, captures, typography and evidence.

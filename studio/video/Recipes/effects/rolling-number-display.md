# Digits rolling to a number

Numbers roll up digit by digit like a mileage counter.

Adaptable construction recipe. Interpret the creator's brief; combine or change this mechanism rather than reproduce a fixed look.

## Visual direction

Fit the actual source, preserve the creator’s identity and use only the depth/material this action needs.

## Construction

1. Establish the real footage and a readable destination for the effect.
2. Roll only changing digit columns into the declared value.
3. Give the result a readable hold and hand attention to the next thought.

## Pacing

**Spoken trigger:** Start a numeric change on the stated amount/change; land on the declared final value as the result is spoken.

Authored starting ranges informed by Motion Language. Adapt to the actual speech, source and creator direction; these are not measured durations for every effect or automatic runtime settings. Time starts at the relevant action, not at the beginning of the entire scene. Related phases may overlap; these rows are not a mandatory total length. A reading range is an initial allowance: keep the result through its actual spoken point, extend for dense copy, and simplify if the available time is too short.

| Action | Starting duration | How it moves |
| --- | --- | --- |
| Establish unit | 0.12–0.22s | Show the unit and starting value without rolling every column. |
| Roll changed digits | 0.24–0.55s | Move only columns whose values change; align carries to the shared numeric state. |
| Final catch | 0.08–0.16s | Brake into the exact value; use at most a small finite overshoot if appropriate. |
| Read number | 0.60–1.30s | Hold the number and unit still; clear or carry them in 0.10–0.18s. |

**Layer coordination:** All digit columns and any supporting bar read the same numeric value, with tabular widths.

**Faster:** Reduce intermediate values and roll travel; preserve exact start/end and the readable final unit.

**Slower:** Hold meaningful intermediate values and final amount longer; avoid endless rolling.

See [pacing and speech anchors](../../Setup/references/motion-language/pacing.md) for frame conversion, measured curves and how to apply these ranges in editable source. These ranges are guidance; adding an effect does not automatically apply them.

## Sound

One restrained landing or a short roll texture; do not sound every intermediate numeral. Trim leading silence, align to visible action, keep speech primary and listen to the exact export.

## Inspect the actual passage

Inspect carry frames and final digits for clipping, incorrect values and a late extra roll. Review first visibility, fastest travel, contact, settle, the readable result and the handoff with neighboring footage, captions and sound. A successful render does not establish good pacing.

## Inputs and dependencies

- The creator’s supplied number, unit and context.
- Source fit: Screen-space digits need no subject tracker; keep all digit masks and columns registered.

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

- Use truthful values. Match the time needed to read the final number and avoid making decorative digits look like measured performance.
- Do not substitute generic floating cards or automatic glow for the named mechanism.

## Editable source and construction notes

- Setup/workflows/motion-language/effect-components.js

[contact recipes](../../Setup/references/motion-language/contact-recipes.md)

Inherit the selected creator style. Materials and special looks are deliberate per-effect choices.

No demo media is distributed. Use the creator's actual footage, captures, typography and evidence.

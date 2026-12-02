# Screen-recording focus

Make an exact on-screen operation readable.

Adaptable construction recipe. Interpret the creator's brief; combine or change this mechanism rather than reproduce a fixed look.

## Visual direction

A held editor window with a live recording and a measured focus region.

## Construction

1. Show enough of the interface to orient the viewer.
2. Lead toward the target with a pointer before changing the focus.
3. Magnify inside the fixed viewport, keeping the target at the destination.
4. Make the click or drag change the exact control; return or hold.

## Pacing

**Spoken trigger:** Let the viewer recognize the interface, then lead the spoken operation with the pointer and focus.

Authored starting ranges informed by Motion Language. Adapt to the actual speech, source and creator direction; these are not measured durations for every effect or automatic runtime settings. Time starts at the relevant action, not at the beginning of the entire scene. Related phases may overlap; these rows are not a mandatory total length. A reading range is an initial allowance: keep the result through its actual spoken point, extend for dense copy, and simplify if the available time is too short.

| Action | Starting duration | How it moves |
| --- | --- | --- |
| Orient | 0.30–0.65s | Show enough real interface context to identify the operation. |
| Lead and magnify | 0.16–0.30s | Let the pointer lead focus by about 0.05–0.10s; magnify inside a stable viewport. |
| Operate | 0.08–0.16s | Show the actual press/selection and its immediate response. |
| Read result | 0.60–1.40s | Hold the changed state. Return or carry its viewport into the next scene in 0.12–0.22s. |

**Layer coordination:** Pointer, focus and click have an order. Keep screen content and its measured viewport attached.

**Faster:** Skip decorative pointer travel and use one direct reframe; preserve the actual result.

**Slower:** Extend the orienting and result holds; use a deliberate move only when the detail needs spatial explanation.

See [pacing and speech anchors](../../Setup/references/motion-language/pacing.md) for frame conversion, measured curves and how to apply these ranges in editable source. These ranges are guidance; adding an effect does not automatically apply them.

## Sound

Use the recorded click when available; otherwise one small press cue at contact, without doubling it. Trim leading silence, align to visible action, keep speech primary and listen to the exact export.

## Inspect the actual passage

Inspect focus travel, real control/result, viewport clipping and source readability. Review first visibility, fastest travel, contact, settle, the readable result and the handoff with neighboring footage, captions and sound. A successful render does not establish good pacing.

## Inputs and dependencies

- Native screen recording and target bounds; sample UI is illustrative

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

- Do not call an internal focus a camera move.
- Avoid magnifying beyond the supplied source detail.
- No detached pointer gesture with an unrelated result.

## Editable source and construction notes

- Setup/workflows/motion-language/effect-components.js

[handoff recipes](../../Setup/references/motion-language/handoff-recipes.md)

Inherit the selected creator style. Materials and special looks are deliberate per-effect choices.

No demo media is distributed. Use the creator's actual footage, captures, typography and evidence.

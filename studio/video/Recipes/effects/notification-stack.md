# Notification stack

Make a sequence of incoming events visible.

Adaptable construction recipe. Interpret the creator's brief; combine or change this mechanism rather than reproduce a fixed look.

## Visual direction

Readable notification rows, a quiet backing and tabular figures; use the creator’s palette.

## Construction

1. Start with one event visible.
2. Drop each new event onto the stack; move the existing rows as part of the same arrival.
3. Tuck older rows into depth rather than letting them overlap unreadably.
4. Update the total only when an event lands; allow the final stack to settle.

## Pacing

**Spoken trigger:** Each named incoming event starts its own arrival; place the count change at the visible landing.

Authored starting ranges informed by Motion Language. Adapt to the actual speech, source and creator direction; these are not measured durations for every effect or automatic runtime settings. Time starts at the relevant action, not at the beginning of the entire scene. Related phases may overlap; these rows are not a mandatory total length. A reading range is an initial allowance: keep the result through its actual spoken point, extend for dense copy, and simplify if the available time is too short.

| Action | Starting duration | How it moves |
| --- | --- | --- |
| Arrival | 0.10–0.18s | Bring the new row most of the way in immediately; keep its text intact. |
| Contact and reflow | 0.08–0.16s | Update the total and shift older rows together at contact, not on a separate delayed beat. |
| Settle | 0.10–0.22s | Reduce the rebound and stop. The next row may enter during the tail if both remain clear. |
| Read and hand off | 0.45–1.00s | Let the final stack be understood; then clear or carry the group in a 0.10–0.18s action. |

**Layer coordination:** One incoming row leads. Older rows move as a related stack; values, depth and shadows follow the same contact.

**Faster:** Use the low end of arrival/reflow ranges; shorten gaps between events rather than rushing the final total.

**Slower:** Leave more space between incoming events and extend the final hold; retain a definite landing.

See [pacing and speech anchors](../../Setup/references/motion-language/pacing.md) for frame conversion, measured curves and how to apply these ranges in editable source. These ranges are guidance; adding an effect does not automatically apply them.

## Sound

A small contact tick or soft notification at the landing. Do not sound every reflowing row. Trim leading silence, align to visible action, keep speech primary and listen to the exact export.

## Inspect the actual passage

Check the frame of contact against the displayed total and cue; no older row should cover a current label. Review first visibility, fastest travel, contact, settle, the readable result and the handoff with neighboring footage, captions and sound. A successful render does not establish good pacing.

## Inputs and dependencies

- Real event data or clearly labeled sample events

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

- No invented sales proof. Label sample events as illustrative.
- Do not fade every row or repeat identical amounts.
- Avoid changing number widths and an indefinitely growing stack.

## Editable source and construction notes

- Setup/workflows/motion-language/effect-components.js

[contact recipes](../../Setup/references/motion-language/contact-recipes.md)

Inherit the selected creator style. Materials and special looks are deliberate per-effect choices.

No demo media is distributed. Use the creator's actual footage, captures, typography and evidence.

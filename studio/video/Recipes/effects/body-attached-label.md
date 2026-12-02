# A label attached to a moving subject

A tag glued to your cap or chest that moves, tilts and scales with you.

Adaptable construction recipe. Interpret the creator's brief; combine or change this mechanism rather than reproduce a fixed look.

## Visual direction

Fit the actual source, preserve the creator’s identity and use only the depth/material this action needs.

## Construction

1. Choose an anchor that remains identifiable.
2. Track translation, scale and rotation from actual frames.
3. Attach the label and account for temporary occlusion.
4. Inspect anchor slips at full speed and on consecutive frames.

## Pacing

**Spoken trigger:** Catch the label when the object or feature is named; continue following its measured motion during the hold.

Authored starting ranges informed by Motion Language. Adapt to the actual speech, source and creator direction; these are not measured durations for every effect or automatic runtime settings. Time starts at the relevant action, not at the beginning of the entire scene. Related phases may overlap; these rows are not a mandatory total length. A reading range is an initial allowance: keep the result through its actual spoken point, extend for dense copy, and simplify if the available time is too short.

| Action | Starting duration | How it moves |
| --- | --- | --- |
| Label catch | 0.10–0.20s | Reveal a complete label in a clear position. |
| Connector | 0.08–0.16s | Draw a leader toward the actual tracked endpoint, slightly behind or with the label catch. |
| Tracked hold | 0.65–1.50s | Keep tracking while the speaker explains; freeze neither the endpoint nor source. |
| Release | 0.08–0.16s | Clear before the target leaves or occludes, unless the authored occlusion behavior is reliable. |

**Layer coordination:** Anchor translation/scale/rotation to measured features; keep the label readable and connector length responsive.

**Faster:** Reveal label and leader together and remove decorative travel; retain a useful tracked hold.

**Slower:** Extend the tracked explanation; use less label travel rather than lagging behind the target.

See [pacing and speech anchors](../../Setup/references/motion-language/pacing.md) for frame conversion, measured curves and how to apply these ranges in editable source. These ranges are guidance; adding an effect does not automatically apply them.

## Sound

One light label/contact cue; tracking itself is silent. Trim leading silence, align to visible action, keep speech primary and listen to the exact export.

## Inspect the actual passage

Check rapid movement, temporary occlusion and the last visible frame for slips or wrong attachment. Review first visibility, fastest travel, contact, settle, the readable result and the handoff with neighboring footage, captions and sound. A successful render does not establish good pacing.

## Inputs and dependencies

- Creator-selected label text and footage with a usable anchor.
- Source fit: Measure a head, chest or clothing anchor through consecutive frames; author position, scale and rotation from that evidence.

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

- Choose an anchor that stays visible. Hands, hoods, hair, large turns and multiple people may obscure it. Inspect slips in motion instead of assuming a face tracker is included.
- Do not substitute generic floating cards or automatic glow for the named mechanism.

## Editable source and construction notes

- Setup/workflows/motion-language/advanced-components.js

[layout recipes](../../Setup/references/motion-language/layout-recipes.md)

Inherit the selected creator style. Materials and special looks are deliberate per-effect choices.

No demo media is distributed. Use the creator's actual footage, captures, typography and evidence.

# Continuous product camera

Carry one visual identity through several useful states.

Adaptable construction recipe. Interpret the creator's brief; combine or change this mechanism rather than reproduce a fixed look.

## Visual direction

A single persistent object on a plain surface, with a retained accent anchor.

## Construction

1. Establish a small seed.
2. Expand the same object into a field, then into a content panel.
3. Let that panel become the next container while contents follow its geometry.
4. Return a surviving anchor to the closing identity and hold.

## Pacing

**Spoken trigger:** Give each spoken thought a transformation of the same surviving object, rather than introducing unrelated new cards.

Authored starting ranges informed by Motion Language. Adapt to the actual speech, source and creator direction; these are not measured durations for every effect or automatic runtime settings. Time starts at the relevant action, not at the beginning of the entire scene. Related phases may overlap; these rows are not a mandatory total length. A reading range is an initial allowance: keep the result through its actual spoken point, extend for dense copy, and simplify if the available time is too short.

| Action | Starting duration | How it moves |
| --- | --- | --- |
| Seed catch | 0.10–0.20s | Make the initial object clear and establish its resting position. |
| Transform | 0.18–0.35s | Expand seed to field or panel; keep the anchor and its contents attached. |
| Read each state | 0.45–1.00s | Hold the useful result through the matching clause before the next transformation. |
| Carry onward | 0.16–0.30s | Turn that same panel or anchor into the next container; do not reset the scene. |

**Layer coordination:** Separate container motion from internal text changes. One visible anchor survives the handoff.

**Faster:** Remove a redundant intermediate state and tighten transforms; preserve object identity.

**Slower:** Hold each resolved state longer and let the speaker lead the next transform.

See [pacing and speech anchors](../../Setup/references/motion-language/pacing.md) for frame conversion, measured curves and how to apply these ranges in editable source. These ranges are guidance; adding an effect does not automatically apply them.

## Sound

Use related short catches and material cues for each transformation; leave the readable holds quiet. Trim leading silence, align to visible action, keep speech primary and listen to the exact export.

## Inspect the actual passage

Check the frames immediately before/after each transform for position, content and media-time continuity. Review first visibility, fastest travel, contact, settle, the readable result and the handoff with neighboring footage, captions and sound. A successful render does not establish good pacing.

## Inputs and dependencies

- Named identity states and the content each container owns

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

- No unrelated object swap or crossfade during a claimed morph.
- Do not leave blur on held text.
- Keep one clear visual anchor through the handoffs.

## Editable source and construction notes

- Setup/workflows/motion-language/effect-components.js

[handoff recipes](../../Setup/references/motion-language/handoff-recipes.md)

Inherit the selected creator style. Materials and special looks are deliberate per-effect choices.

No demo media is distributed. Use the creator's actual footage, captures, typography and evidence.

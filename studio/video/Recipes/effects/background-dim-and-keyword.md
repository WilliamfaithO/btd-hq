# A darker room with an emphasized word

The room dims on your line while you stay lit, the punch word slams in behind your head, and the lights snap back on the next line.

Adaptable construction recipe. Interpret the creator's brief; combine or change this mechanism rather than reproduce a fixed look.

## Visual direction

Fit the actual source, preserve the creator’s identity and use only the depth/material this action needs.

## Construction

1. Make a source-matched subject/room separation.
2. Change only the room treatment.
3. Catch the transcript keyword behind the correct silhouette.
4. Restore the original light at the next meaningful trigger.

## Pacing

**Spoken trigger:** Shift attention when the key idea is spoken, preserving the person’s natural exposure.

Authored starting ranges informed by Motion Language. Adapt to the actual speech, source and creator direction; these are not measured durations for every effect or automatic runtime settings. Time starts at the relevant action, not at the beginning of the entire scene. Related phases may overlap; these rows are not a mandatory total length. A reading range is an initial allowance: keep the result through its actual spoken point, extend for dense copy, and simplify if the available time is too short.

| Action | Starting duration | How it moves |
| --- | --- | --- |
| Attention shift | 0.12–0.24s | Dim or quiet the room behind the source-matched foreground, not the face. |
| Keyword catch | 0.10–0.18s | If used, reveal the complete rear keyword on its own spoken emphasis; overlap only when readable. |
| Emphasis hold | 0.55–1.30s | Hold the exposure and keyword steady through the point. |
| Restore | 0.12–0.24s | Restore the room on the release or next thought without an exposure flash. |

**Layer coordination:** Foreground remains source-matched; background grade and rear text share the composition, not the face exposure.

**Faster:** Use one short room shift and one word catch; remove extra pulses.

**Slower:** Extend the held emphasis, with a gentler exposure difference if fitting; do not darken the subject.

See [pacing and speech anchors](../../Setup/references/motion-language/pacing.md) for frame conversion, measured curves and how to apply these ranges in editable source. These ranges are guidance; adding an effect does not automatically apply them.

## Sound

Often no sound is needed for a subtle light shift; a quiet emphasis cue can accompany the keyword. Trim leading silence, align to visible action, keep speech primary and listen to the exact export.

## Inspect the actual passage

Check skin/hair continuity, matte seams and exposure restoration on encoded frames. Review first visibility, fastest travel, contact, settle, the readable result and the handoff with neighboring footage, captions and sound. A successful render does not establish good pacing.

## Inputs and dependencies

- The creator’s footage and exact chosen word from the transcript.
- Source fit: Match the subject mask to the source and keep the chosen word plane consistent.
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

- Protect subject edges and skin while dimming the room. Leave space for readable type and avoid a redundant lighting change when the original room is already dark.
- Do not substitute generic floating cards or automatic glow for the named mechanism.

## Editable source and construction notes

- Setup/workflows/motion-language/effect-components.js

[layout recipes](../../Setup/references/motion-language/layout-recipes.md)

Inherit the selected creator style. Materials and special looks are deliberate per-effect choices.

No demo media is distributed. Use the creator's actual footage, captures, typography and evidence.

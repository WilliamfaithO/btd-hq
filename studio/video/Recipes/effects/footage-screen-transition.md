# Footage into a screen

The playing frame becomes a smaller content container.

Adaptable construction recipe. Interpret the creator's brief; combine or change this mechanism rather than reproduce a fixed look.

## Visual direction

Creator-owned typography and materials with action-specific weight and a readable resting state.

## Construction

1. Establish the source and the device’s destination.
2. Move the media and its frame together, build the surrounding interface after contact and preserve playback time.
3. Preserve object identity through the handoff and review the exact encoded action.

## Pacing

**Spoken trigger:** Make the currently playing picture become the interface preview on the spoken shift into editing or demonstration.

Authored starting ranges informed by Motion Language. Adapt to the actual speech, source and creator direction; these are not measured durations for every effect or automatic runtime settings. Time starts at the relevant action, not at the beginning of the entire scene. Related phases may overlap; these rows are not a mandatory total length. A reading range is an initial allowance: keep the result through its actual spoken point, extend for dense copy, and simplify if the available time is too short.

| Action | Starting duration | How it moves |
| --- | --- | --- |
| Picture becomes preview | 0.18–0.35s | Move the same playing source into its measured screen region. |
| Interface builds | 0.12–0.24s | Reveal the surrounding workspace; related controls may follow at 0.04–0.08s offsets. |
| Read workspace | 0.60–1.40s | Keep the preview playing and let the actual relevant operation be understood. |
| Continue or return | 0.12–0.24s | Carry the viewport into the next operation or restore the source without resetting media time. |

**Layer coordination:** Source frame/time survives the transform; preview region and interface frame remain registered.

**Faster:** Let picture and shell resolve as one short action, with fewer decorative controls.

**Slower:** Extend the settled workspace/operation hold rather than slowing the picture into a floating postcard.

See [pacing and speech anchors](../../Setup/references/motion-language/pacing.md) for frame conversion, measured curves and how to apply these ranges in editable source. These ranges are guidance; adding an effect does not automatically apply them.

## Sound

One container catch with actual operation sounds; do not replace continuous source audio with a transition sweep. Trim leading silence, align to visible action, keep speech primary and listen to the exact export.

## Inspect the actual passage

Check the last full-frame image and first preview image are the same source moment and the interface is real/readable. Review first visibility, fastest travel, contact, settle, the readable result and the handoff with neighboring footage, captions and sound. A successful render does not establish good pacing.

## Inputs and dependencies

- Source clip and intended container; 3D devices need a model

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

[handoff recipes](../../Setup/references/motion-language/handoff-recipes.md)

Inherit the selected creator style. Materials and special looks are deliberate per-effect choices.

No demo media is distributed. Use the creator's actual footage, captures, typography and evidence.

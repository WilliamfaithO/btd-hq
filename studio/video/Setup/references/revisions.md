# Timestamped feedback: preview the changed section first

This is the normal response to localized feedback, not a new creator form or approval stage. Current creator direction can change the review process.

1. Record the actual request immediately with feedback.py. Locate the moment on the current approved edit, state what changes and what stays, and update affected plan/source ownership in the same job. The creator's request authorizes that scoped change; do not invent acceptance of unseen results or ask them to reapprove unchanged ideas.
2. Change the named moment and only its real dependencies. Preserve other footage, words, framing, graphics and audio. If a timing change shifts later scenes, include the genuinely affected range and keep sync; do not classify a timeline change as a visual-only fix.
3. Build a short, playable **720p preview part** of the revised passage before another complete render. Include the complete entrance, useful hold, exit, incoming/outgoing transitions, neighboring captions, source motion and relevant sound. Usually a little footage on either side is enough; use the entire connected scene if that is the smallest faithful test. Group overlapping fixes; separate distant ones rather than rendering all untouched time between them.
4. Inspect the exact encoded part at phone size and consequential native frames, and listen when playback is available. Check the requested fix, surrounding continuity, complete words, source/camera/matte alignment and voice/SFX sync. Fix and rerender this passage until it works. Record actual evidence in the existing feedback journal/worklog; do not claim listening or visual checks that were not performed.
5. Show the short updated passage as revision evidence. Once it passes, render/reassemble the complete 720p review and check overall continuity. This adds no mandatory human approval stop: follow any existing creator request to inspect the section first or their delegated review preference. Native export still follows complete creative acceptance and native authorization, then exact-file review.

## Use the existing preview-part route

Author a job-local preview composition and config; do not modify the full composition merely to shorten its duration. Reuse the same construction, assets, fonts, source geometry and timing logic. Declare its original edit start frame and frame count in the existing worklog. Correctly offset **all** source video, masks/tracks, captions, animation phases, camera and sound to that original interval. Keep complete state for a transition already underway at the start. Compare boundary states with the selected full edit. A rewritten lookalike, still image, isolated text overlay or incorrect media start is not a proof of the actual fix.

Use measured preview dimensions and source cadence. Config example (substitute actual paths/counts):

```json
{"id":"revision-12s","composition":"revision-preview","inputs":["builders/graphics.py","recipe.json"],"frames":180,"format":"mp4","quality":"standard"}
```

```sh
python3 scripts/video-build.py render-preview --job ../Projects/<job> --config ../Projects/<job>/revision-preview.json
```

The existing guarded parts path requires current full-build stage ownership and checks source cadence, preview canvas, exact frame count and cache input bytes. Declare all actual dependencies, including the original range, media and sound; changed inputs must invalidate the cache. Reuse verified unaffected parts where available. The baseline complete HTML builder does not acquire automatic scene caching from this instruction.

If the existing edit cannot be faithfully isolated, prepare the smallest connected scene through the same part path. A truly global grade, music or timeline change, an explicitly requested complete review, or an already shorter whole video can justify a whole-video proof. Explain the concrete reason briefly in the existing worklog and to the creator; never silently fall back to repeated full renders for a local correction. Do not call a full render followed by FFmpeg trimming a section-only render. Preserve honest partial-proof and final-review boundaries.

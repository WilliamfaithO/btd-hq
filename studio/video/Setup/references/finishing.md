# Included workflow and finish helpers

The kit includes the working editing engine and the full editor's approval/hash, finalization, learning and cleanup implementation, adapted to this creator-owned workspace. Use the included helpers; do not ask the creator to rebuild finalization or write their own cleanup shell commands.

All commands below are run from the AI Video Editor workspace root. Keep the human-facing conversation plain. The creator approves the video, not a command sequence.

## Job and approval contract

`python3 Setup/scripts/workflow.py new-job <job> --source <recording>` creates Projects/<job> and verifies a preserved source copy. Choose a short content-name slug. Start with the default signature; additional creator-defined styles use --style <style-id>, their own styles/<style-id>/STYLE.md and separate learning tracks. Complete Signature Style/profile.json from the creator's actual onboarding, set its status to approved only after their scoped approval, and record approval_evidence. Save their human-readable direction in My Style.md.

Run `workflow.py context <job>` through the same script path and read the complete returned brief. It freezes this creator's style/craft/learning for this job, so unrelated future preferences cannot silently change it.

When using the editing tools, conform to these durable paths:

- raw/<original>: verified original project copy; the incoming Raw copy is also retained.
- transcript/words.json: alignment uncertainties (`unaligned` and an actual review decision if needed).
- transcript/cuts.json: `segments` with clip basename, original start and end.
- outputs/<job>.rough-preview.mp4: approval artifact for a new recorded rough cut.
- outputs/<job>.mp4: native working cut for creative work, or the existing rough cut for older jobs and script-only animatics.
- outputs/<job>.transcript.json: cut-aligned `words` with text/start/end.
- graphics-plan.json: complete plan; use Setup/templates/graphics-plan.json as its schema.
- graphics-plan.md: human plan embodying creator direction, with optional storyboard links.
- WORKLOG.md: actual approvals, QA, feedback, changes and scope.

Record real creator approval in this order: `approve <job> rough-cut --artifact outputs/<job>.rough-preview.mp4 --note '<actual approval>'` (use `outputs/<job>.mp4` for an existing native rough cut or script-only animatic); present creative-plan.md and optional storyboard, then `approve <job> direction --artifact creative-plan.md --note '<actual instruction to try opening>'` with --storyboard for each reviewed image; then `approve <job> opening --artifact outputs/<opening>.mp4 --note ...`; finally `approve <job> plan --artifact graphics-plan.json --note '<permission to build the rest>'`. The initial plan agreement precedes the opening render. Preview feedback refines that same plan before full-build authorization. Invalidate changed scope with `invalidate <job> rough-cut|direction|opening|plan --note ...`. Never manufacture an approval to satisfy a check.

Before finishing, run `review-ready <job> --artifact outputs/<candidate>.mp4`. Record actual exact-file visual/audio review in qa.json:

```json
{"artifact":"outputs/<candidate>.mp4","sha256":"<actual hash>","visual":{"result":"pass","reviewer":"<actual reviewer>","notes":"<actual evidence>"},"audio":{"result":"pass","reviewer":"<actual listener>","notes":"<actual evidence>"}}
```

No separate final approval is needed: `finish` accepts the exact QA-checked native file under the accepted 720p review (`accept-review`) and refuses if any creative input changed since. If the creator asked to review the native file, record their words with `approve <job> final --artifact outputs/<candidate>.mp4 --note '<their approval>'`. The export-media guard is also included at Setup/scripts/check-export-media.py. Preserve original geometry/cadence unless export-settings.json records the creator's explicit approved_override. A QA template is not proof of listening or aesthetics.

## One finish action

Prepare Projects/<job>/learning-review.json from actual draft-to-final work:

```json
{"final_sha256":"<approved hash>","summary":"<what changed and why>","corrections":[{"id":"<short correction id>","source":"creator_feedback","evidence":"<actual quote/timestamp and resulting change>","trigger":"<when this applies>","desired_behavior":"<what to do>","kind":"style_preference","candidate_key":"<optional recurring correction key>","always_requested":false}]}
```

Use creator_feedback, self_caught or assistant_proposal honestly. Empty corrections are valid. Repetition or an explicit always request proposes a lasting rule; the creator approves its adoption. Keep job-only choices separate. Do not broaden a creator preference to another style.

Run the dry run, then apply automatically under the creator's accepted review:

```
python3 Setup/scripts/workflow.py finish <job> --artifact outputs/<candidate>.mp4 --sha256 <approved-hash> --review learning-review.json
python3 Setup/scripts/workflow.py finish <job> --artifact outputs/<candidate>.mp4 --sha256 <approved-hash> --review learning-review.json --apply
```

This rechecks approval/media/QA/hash, saves a verified final copy, writes both structured and readable learnings, then prunes known temporary data. Distinct previous finals remain. No additional save/learn/ordinary-cleanup prompt is needed. The final stays usable if learning/cleanup fails; finish.pending stays visible until repaired. Retry the same command after fixing the failed step. Repeated execution must not duplicate evidence.

## Make storage cleanup useful

The helper clears known completed HyperFrames outputs/work-* scratch (engine markers required) and assets/render-cache metadata. Larger prepared plates/mattes, frame dumps and superseded drafts can also be removed when explicitly registered with durable inputs and a tested rebuild recipe. Do not keep unique assets in disposable directories.

Use designated cache folders such as assets/prepared, public/media, render-cache and snapshots. Rendered draft MP4s may be registered in outputs. Never register originals, the canonical cut, the accepted opening, the currently approved candidate, final exports, editable source, retained sound, credits or visual assets.

After actually verifying a builder can recreate a derived output, register it, listing every durable input and the builder itself:

```
python3 Setup/scripts/workflow.py register-cache <job> --path assets/prepared --input raw/<source>.mp4 --input builders/prepare.py --rebuild-json '["python3","builders/prepare.py"]' --verified --note '<actual successful rebuild evidence>'
```

For a superseded draft use its exact outputs/<draft>.mp4 path and actual rebuild recipe. Registration hashes output contents and inputs. Changed, linked or unknown files are skipped; inputs scheduled for deletion invalidate a cleanup recipe. Keep builders and their complete input chain outside registered caches. The helper never executes the rebuild command during cleanup. Record registration only after a real rebuild test.

Stop render/build processes before finishing. Active cache locks stop removal. cleanup.json and WORKLOG record the bytes and paths removed. Preserve sound libraries, project sound files, credits and final deliverables. If cleanup is a no-op or skips ambiguous data, say so instead of promising a storage saving.

## Captured feedback is part of finish

Read learning.md. Record feedback during revisions using feedback.py rather than relying on a final recollection. Finish merges that journal automatically, keeps one-off decisions local, enriches selected-style evidence with the final hash and writes learning-receipt.json. Use feedback.py audit <job> to verify missing/pending writes and the receipt before reporting learning saved. The creator does not need to repeat a request to save ordinary feedback.

# From description to a crafted edit

The compact core brief includes craft.md; read it once rather than rereading the full reference corpus. The creator describes a result; the editor interprets it and chooses or authors useful constructions internally. Do not ask them to browse a library or select a template. Style remains in Signature Style, narrative structure stays in the existing creative plan, and mechanisms are reusable tools rather than fixed looks.

## Start on the actual material

After the rough-cut check, use `python3 scripts/recipes.py plan <job> --brief '<actual creator direction>'`. It splits the cut into beats with suggested hits, sets canonical phrase-at-once captions, and records the treatment (full by default; `--treatment light` when the creator asks for less). It also measures the face (`scripts/face.py <job>` reruns it) so camera moves stay centered. For a full edit, decide every beat's graphic/B-roll/camera/sound, add effects with `effects.py add <job> <id> --at <word> --until <word> [--steps <words>] [--sound <name>]`, run `workflow.py check-direction <job>`, then `scripts/storyboard.py <job>` and `scripts/comments.py open <job>` for per-beat notes (`comments.py read <job>`). After the first full 720p review: `scripts/beats.py record <job> --artifact outputs/<review>.mp4`; after changes, `scripts/beats.py update <job> --note '<their words>'` records the note and re-renders only the changed beats. It does not invent equal-duration thirds, an opening headline, a preset arrangement or a ten-second sequence. Optional --pace snappy/relaxed records an explicit direction; ordinary language such as slower or let it breathe is accepted. Word timings drive reveals at either pace. Revise the existing creative-plan.md and recipe.json beat by beat before review.

The internal recipe structures and effects catalog help the editor reason about a construction. Use `effects.py list --search <mechanism>` and `show <id>` for targeted lookup, then add a timed mechanism to the existing recipe. Each effect's pacing includes its spoken trigger, action duration ranges, layer coordination, faster/slower adaptation, sound and inspection points. Read the selected pacing before building; explicitly author the timings rather than assuming the lookup applies them. See motion-language/pacing.md for cadence conversion and the existing phase-clock mapping. No creator menu or new plan is introduced. For genuinely new graphics, author the existing HyperFrames composition using the same root-media, deterministic-timeline and native-output contract.

## Word-triggered timing

`design.effects` holds id, start/end, purpose and optional inputs. Map multi-step component boundaries to canonical words using `inputs.phase_words`, a list of objects such as `{ "phase":3, "word":12 }`. Phase values come from the selected component's editable source. The builder resolves each index at the native frame at/after onset. The current clock moves toward the next phase early in the interval and then holds; naming a contact phase on a word does not guarantee contact there. Read motion-language/pacing.md, inspect the actual contact and author separate word-time actions when needed. Preserve a repeated phase for an intentional hold. active_seconds/hold_phase controls the unanchored phase advance, not each sub-action's duration. Sound must follow the actual visible action.

`design.sounds` carries the same word/contact anchors, actual local asset path, trim, gain and action name. See action-sound.md. Direction binds sound bytes; the approved full plan mirrors that cue map. A new graphic clears the source-only no-action explanation. Music is separate.

## Real media and geometry

Use media-library.py to inventory, inspect, describe/tag and stage supplied B-roll. Human descriptions/tags are searched locally; no stock subscription or automatic semantic video search is implied. `design.media` maps a root-level slot to a job-relative path, start, end and source_start. The source-led canvas shows declared inserts over the continuing primary voice. Stills are actual root images; video inserts remain silent unless explicitly planned otherwise. Missing media retains the person; no fabricated proof.

Depth needs a full source-matched foreground and metadata binding source/foreground hashes, width, height, fps, frames and duration. A source-bound tracking JSON has native width/height/fps and measured per-frame x/y/scale/rotation, plus a held wall.quad or moving wall.frames where selected. Track and matte quality must be inspected on the actual shot. Freeze/sticker stills are extracted from the locked original at inputs.freeze_time, aligned to native cadence. No sample matte or track is shipped as a substitute.

Document/post effects require a real supplied local inputs.article/post capture, or an explicitly marked illustrative input. headline-highlight accepts highlight_boxes in the source capture's pixel coordinates and keeps marks attached during focus. A recognizable device requires an authentic supplied photo/model and measured screen plane; the kit does not create a generic imitation.

## Existing production path

Build the agreed opening with `recipes.py build <job> --mode opening` and `python3 scripts/render.py <job> opening-preview opening`. After actual opening acceptance, project/refine graphics-plan.json and its human plan, reconcile timing, cue map, custom work and caption ownership, then obtain the existing full-build authorization.

Build/render the full 720p review, receive actual creative acceptance/native authorization, then rebuild final from original media at native geometry/cadence. Check the exact native file (editor QA) and finish it with the normal tools; the accepted 720p review is the creator's one final review. A rendered file is not a taste or listening pass.

## Fewer review stops and faster editing

The creator may delegate intermediate decisions with review-policy.py and explicitly skip opening production. Record actual scope; do not invent approvals. Guided remains default. Reuse accepted identity and working construction, transcribe once, measure once, prove new action/sound on the actual opening and rebuild actual changed dependencies. Existing independent-part/cache tools remain available; the baseline builder does not claim automatic per-scene incremental rendering or a measured minutes-to-finish promise.

# Rendering, audio and exact-file delivery

## 2.0 render contract (takes precedence over older examples below)

Opening and complete review/revision compositions use the measured 720p preview contract at source cadence. `render.py` enforces that canvas. Use public for review, public-native for final. `workflow.py preview-ready` checks a complete review; `accept-review` records actual complete creative acceptance plus native-production authorization. Build native from original media after that. Native parts and assembly also check this authorization. `review-ready` remains the exact native export check. The final native hash still requires actual QA/approval before finish. See WORKFLOW.md and references/recipes.md for current stage order and commands. The existing parts/cache/audio examples below remain useful for custom builds; they are not authorization to render native before acceptance.


All commands run from the Setup folder. Replace `<job>` with its actual content name. Setup's tiny smoke test is technical initialization, not a real edit or creator approval.

## Normal complete compositions

```
python3 scripts/render.py <job> opening-preview opening
python3 scripts/render.py <job> public review
python3 scripts/render.py <job> public-native final
```

Opening requires an approved cut; review/final require Gate 1. `render-preflight.py` checks canvas/duration; engine lint/validate/inspect and `check-gotchas.sh` catch structural and known silent failures. Dated outputs never overwrite each other. The wrapper uses the measured rational cadence, serial browser rendering, and high quality for `final` candidates. `final` here means candidate quality, not approval. Never pass a conflicting `--fps`, quality, output, resolution or duration flag to bypass the measured contract. For a smaller genuine review composition use the preview helper below, not a final canvas that silently downsizes the original.

Run `python3 scripts/workflow.py review-ready <job> --artifact outputs/<candidate>.mp4`. It checks original/approved geometry, rational cadence, duration, an audio stream and SHA-256. Check color continuity, captions, face/hands/mattes, native moving pixels and actual delivered sound separately. A high-quality rerender changes the hash, so present that exact file for approval rather than transferring approval silently.

## Efficient native layers and preparation

The included `scripts/video-build.py` is the shared content-verified cache and SDR native assembler. It retains original RGB outside the browser when practical; graphics and captions can render as independent alpha parts. Run `python3 scripts/video-build.py --help` for actions. Read the contract:

```
python3 scripts/video-build.py contract --job ../Projects/<job>
python3 scripts/video-build.py contract --job ../Projects/<job> --preview
```

The smaller preview contract retains cadence; author a properly smaller composition from its dimensions, never upscale a proxy for final. Native assembly rejects reduced dimensions. Cache steps are job-relative config files with declared input bytes, parameters, argv commands, outputs and structural verification. The native contract and tool identifiers enter the fingerprint. Corrupted output or changed inputs invalidate reuse; a failed rebuild preserves the prior good artifact. Read-only model/font/runtime dependencies may be absolute explicit inputs; outputs stay in the job. No shell strings in `command`.

Preparation config shape:

```json
{"id":"opening-mask","inputs":["assets/opening-source.mp4","../../Setup/scripts/remove-background-safe.py"],"output":"assets/prepared/mask.webm","command":["bash","{repo}/scripts/remove-background-safe.py","{job}/assets/opening-source.mp4","{output}"],"verify":{"width":1080,"height":1920,"fps":"60","frames":180}}
```

Use measured dimensions/counts, not the example constants. `python3 scripts/video-build.py run --job ../Projects/<job> --config ../Projects/<job>/prep.json` executes/caches it. List actual weight/model/config inputs, not just a model name. Use `remove-background-safe.py` to normalize a jittery grid and assert RGB/matte frame parity. This may download an optional background-removal model; it requires no paid account.

Part config shape:

```json
{"id":"title-01","composition":"parts/title-01","inputs":["builders/graphics.py"],"frames":180,"format":"mov","quality":"high"}
```

`python3 scripts/video-build.py render-part --job ../Projects/<job> --config ../Projects/<job>/part.json` validates a native-canvas, exact-duration alpha MOV/opaque MP4. `render-preview` instead uses the smaller contract. Part rendering calls `scripts/render-part.sh`, so Gate 1 applies. A cache hit reuses identical verified output, never grants creative approval. Group caption chunks by complete thoughts (roughly 10–20 seconds where useful), not one render per word. Render alpha with complete entrance/contact/hold/exit states. Keep local GSAP/motion assets inside the part and declare its builder/shared dependencies.

Assembly config shape:

```json
{"id":"complete-assembly","base":"outputs/<job>.mp4","audio":"audio/voice-sfx.wav","layers":[{"path":"outputs/<dated-title-part>.mov","start_frame":0,"frames":180}],"output":"outputs/complete-review.mp4","preset":"medium","crf":14}
```

Run `python3 scripts/video-build.py assemble --job ../Projects/<job> --config ../Projects/<job>/assembly.json`. Base is the native locked cut; layer list is bottom-to-top, captions after graphics. One native picture encode retains rational cadence and explicit audio. Windows are integer frames and half-open; ended overlays do not repeat. Optional `video_filter` encodes approved camera movement before overlays. Optional `grade` uses `{mask, room_filter, subject_filter}`; mask and base must share native geometry/count/cadence. The assembler is SDR BT.709 and refuses HDR. Establish an intentional color-managed working conversion or use a separately verified HDR-aware route for HDR/Log inputs; do not pretend metadata tagging is conversion.

Use `phone-preview --job ../Projects/<job> --artifact <absolute-native-artifact>` to make a cached smaller viewing copy. It saves distribution size, not native rendering time. Review proxies do not replace exact native final QA.

## Sound without another subscription

Generate original simple cues with `python3 scripts/audio.py cue click --output ../Projects/<job>/audio/click.wav` (also `hit`, `swish`, `thud`, `paper` or `resolve`), or use creator-owned sound assets. Stage them during the build. Sound config:

```json
{"voice":"outputs/<job>.mp4","output":"audio/voice-sfx.wav","cues":[{"path":"audio/click.wav","at":2.4,"gain_db":-18}]}
```

Run `python3 scripts/audio.py mix <job> --config sound.json`. The cue map in the approved graphics plan must match actual actions and timing; don't tick every word. Premix is PCM, avoiding repeated lossy voice encoding before final assembly. Cue delay is expressed in48kHz samples and limiter lookahead is latency-compensated; verify alignment on the delivered file too. Verify attack alignment, leading silence, tail, peak level and voice priority in the actual exported file. Numeric cue/mix existence does not prove subjective listening.

Optional flat music: `python3 scripts/audio.py music <job> --video outputs/complete-review.mp4 --track audio/track.wav --output outputs/with-music.mp4 --gain-db -18`. This copies video, mixes a constant bed with only a short tail fade, and retains voice/SFX. No fade-in/ducking unless requested; implement those choices explicitly if selected. The creator supplies a local track they may use; music is not required.

## Baseline craft review

Alongside media/motion/caption checks, assess the exact opening and complete candidate against the baseline in `references/motion-language.md`. Inspect the selected texture/depth, useful internal builds, connected outgoing/incoming states, fast and breathing passages, motivated camera/shot direction and material-aware sound. Check these qualities at the creator’s chosen energy; quiet scenes do not need added effects to qualify. Record actual evidence and limitations in the existing WORKLOG/QA. Automated success does not establish this craft review or the creator’s aesthetic acceptance.

## QA, approval and finalization

After actual checks write job-relative `qa.json`:

```json
{"artifact":"outputs/complete-review.mp4","sha256":"actual-file-hash","visual":{"result":"pass","reviewer":"editor","notes":"Actual inspected spans, phone readability, captions, matte/motion/grade evidence."},"audio":{"result":"pass","reviewer":"creator or editor who actually listened","notes":"Actual exact-file cue times, voice priority, joins/sync and listening result."}}
```

Do not fill this example as though it were evidence. If playback is unavailable, ask the creator to listen and record their specific result. An explicit SFX opt-out/no-action explanation lives in the plan; voice/sync still require review. Then finish — the accepted 720p review is the creator's approval (record `approve <job> final` only if they asked to review the native file):

```
python3 scripts/workflow.py finish <job> --artifact outputs/complete-review.mp4 --sha256 <approved-hash> --review learning-review.json
python3 scripts/workflow.py finish <job> --artifact outputs/complete-review.mp4 --sha256 <approved-hash> --review learning-review.json --apply
```

Prepare the sourced learning review first (see `references/learning.md`). The finish sequence preserves any prior distinct final, atomically copies the approved file, records learning and automatically removes known render scratch/metadata. It leaves `learning.pending` visible if write-back fails and does not prune until learning succeeds. See WORKFLOW Phase 5 for retained files and retry behavior. It never deletes sources or automatically picks the latest render. New timeline edits use `workflow.py invalidate <job> rough-cut --note '<creator change request>'`, which clears downstream approvals. Plan-only changes invalidate from `plan`; make the surgical change and record its scoped approval. Never type approval on the creator's behalf without having received it.


## Timestamped revisions: section before whole

Follow [revisions.md](revisions.md). Use the existing `video-build.py render-preview` path for a short 720p part after scoped direction/plan ownership is current. The pinned engine does not expose a general start/end range on `render`; author an accurate preview part rather than inventing a CLI flag or rendering the whole video merely to crop it. The complete review path remains for the integrated continuity check after section verification.

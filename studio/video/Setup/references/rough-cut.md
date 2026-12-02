# Transcript-driven rough cut

Run `.venv/bin/python scripts/transcribe.py <job> --language <profile-language>`. WhisperX large-v3 plus forced word alignment runs on CPU/int8. Originals are transcribed once into `../Projects/<job>/transcript/words.json`. Repeated calls reuse it only when input hashes/language match. No diarization account is required for a single speaker. Review any unaligned words from the actual audio, repair their timing where possible and record `unaligned_reviewed` when resolved; never silently omit spoken words.

Read the transcript. Remove vestigial filler, production chatter, abandoned starts, redundant takes (prefer the last unless directed otherwise), dead air and tangents that do not serve the actual intent. Preserve meaning, useful breaths, emotional/comedic pauses and the creator's cadence. Do not impose a universal target duration. Write durable `transcript/cuts.json`:

```json
{"segments":[{"clip":"recording.mov","start":1.24,"end":4.60,"transcript":"Exact kept line"}]}
```

Boundaries come from aligned words with small context-sensitive padding, never blind silence snapping. Clip paths are relative to raw/. Then run `python3 scripts/splice.py <job> --gain-db 10`. It snaps boundaries to native frames, trims audio/video together in one filtergraph, applies constant gain then a −6dBFS limiter, writes `outputs/<job>.rough-preview.mp4` directly at up to 720p, persists the actual snapped EDL and remaps the SAME words onto `outputs/<job>.transcript.json`. Inspect source level first; +10dB is a starting gain from the source workflow, not a universal loudness target. Avoid gain pumping and check joins for clipped syllables, clicks, drift and excessive limiting.

The preview preserves aspect ratio and exact source cadence, within a 1280×720 landscape or 720×1280 portrait box. The splice path handles consistent SDR sources. The first creative-stage check builds the native working cut at source dimensions from the approved frame intervals and gain, then reuses it for later stages. Mixed source geometry, VFR and HDR need explicit source-aware preparation; it refuses silent conversion. Keep originals and record the working-source mapping and any approved crop/delivery override. Do not create an export override to hide a failed preservation check. If the intended Instagram crop differs from the original dimensions, get the actual delivery instruction and apply it during finishing.

Review output dead air:

```
ffmpeg -i ../Projects/<job>/outputs/<job>.rough-preview.mp4 -af silencedetect=noise=-35dB:d=0.45 -f null -
```

Inspect each detected span against the actual performance. Tighten unintentional gaps in the durable cuts and re-splice; retain/record intentional beats. The transcript is evidence, not permission to delete a meaningful pause. Correct known spelling/casing in `presets/caption-corrections.json` or the job's `corrections.local.json` using `{ "auto": {}, "flag": [] }`, then rerun `scripts/export-transcript.py` on existing words/cuts. Safe same-token corrections preserve timing; phrase merges retain the full original word span. Uncertain words are flagged, not guessed. Never transcribe a captioned render.

Present the playable rough cut, raw/cut duration, readable cut sheet and dead-air result. Wait for the creator's scoped approval, then record it with `workflow.py approve <job> rough-cut --artifact outputs/<job>.rough-preview.mp4 --note '<actual approval>'`. Use `outputs/<job>.mp4` for an existing native rough cut or script-only animatic. New timeline edits after lock invalidate downstream direction/opening/plan/final approvals and require rebuilding timing-dependent captions/sound. Do not silently alter a locked cut.

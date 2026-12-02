# Action sound travels with the picture

Sound is authored during the motion build. Choose a material-specific attack/body/tail for a real event: a short paper catch, mechanical click, controlled impact, brief drag, draw or typing action. A rising whoosh can anticipate movement; its arrival must resolve on the picture's contact. Avoid one stock whoosh everywhere, automatic word ticks, constant noise and doubled recorded snaps. Keep the voice understandable. Music remains separately selected.

The local verified library is installed by `scripts/install-sfx.py`; `sfx-lock.json` pins its revision, files and credits. `scripts/audio.py --help` exposes the existing trim/mix tools. Inspect the actual asset, measure leading silence and trim to its useful attack. Stage used files and credits inside the job. Select an appropriate body/tail; do not truncate it by accident or let it compete with the next phrase.

The existing recipe accepts `design.sounds`, for example:

```json
{"path":"audio/catch.wav","word":12,"source_start":0.032,"gain_db":-18,"action":"paper catches on the spoken reveal"}
```

`word` is a canonical word index and resolves to the first native frame at/after its start. Use `at` seconds instead for a measured nonverbal contact. `source_start` trims measured leading material. Optional `duration` retains the intended tail. `gain_db` is a starting input, not a measured speech-relative guarantee; listen and adjust against this actual voice, especially in pauses. The builder stages the local file and mounts it on the composition root. Voice stays primary. The same inputs are included in direction hashes and the full plan's cue map.

For a new shared contact, add `design.actions` with an `id`, `contact_frame`,
`approach_frames` and `settle_frames`. Bind visual phases through
`inputs.phase_actions: [{"action":"drop","phase":1}]` and the sound through
`action_id:"drop"`. They resolve from the same native frame; change it once.
Custom compositions can call `MotionLanguage.actions(RECIPE.actions).land(...)`
or `.at(id)` / `.textAt(...)` using that same manifest. Action-bound sounds measure
and trim leading inactivity and align the attack automatically; `align_attack:false`
retains an explicitly chosen manual trim. Existing word/seconds cues stay compatible.
Use `align_attack:true` on an existing cue to request the same repair.

For multi-step motion, `inputs.phase_words` binds a named component's phase to the same canonical word; sound can use that identical `word`. For newly authored motion, derive the picture/contact and audio attack from one shared native time. If visuals move, refresh only their affected cues. Keep the source voice, approved music and unrelated sounds when unchanged.

The first complete candidate includes the cue mix. An explicit creator SFX opt-out belongs in `design.sfx.enabled=false` with the actual `creator_direction`; silence is not inferred from “no music.” A passage with no suitable discrete actions may record a concrete `no_action_reason`. Adding an effect clears the initial source-only explanation so it cannot silently excuse missing action sound.

Check the exact exported file: attack alignment at named contacts, cue presence, relative level, clipping, tails and speech clarity. Numeric PCM/correlation checks can establish transport and sync. They cannot establish a listening pass. Record actual listening or creator acceptance honestly in the existing QA; do not add another approval form.

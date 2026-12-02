# Visual storyboard

The storyboard shows the creator the whole edit, beat by beat, before anything moves. It comes after
the approved rough cut and the beat plan, and before the playable opening. It is where the creator
gives direction, so make it specific enough to picture the motion.

## When

- **Full edit (default):** always. `workflow.py approve <job> direction` refuses a full edit until a
  current storyboard exists.
- **Light edit (the creator's choice):** talking head only, titles only, captions and camera only —
  skip the pictures. The timestamped beat list in creative-plan.md is the plan. Make a storyboard
  only if they ask.

## Steps

1. Ask for their direction and their pieces together (screenshots, files, links, B-roll, GIFs).
   `python3 scripts/recipes.py plan <job> --brief '<their direction>'` splits the cut into beats
   (one per thought), suggests hits (key words, numbers, punchlines, topic turns, results) and
   measures the face so camera moves stay centered.
2. For every beat, write `decisions` in recipe.json: `graphic`, `broll`, `camera`, `sound` (and
   `captions`; `needs` names a missing piece). "none", "hold" or "quiet" with a short reason is a
   real decision. Add graphics and camera moves with `python3 scripts/effects.py add`, landing each
   piece on its spoken word (`--at`, `--until`, `--steps` take words; `--sound` adds the cue).
3. `python3 scripts/workflow.py check-direction <job>` lists anything undecided or missing.
4. `python3 scripts/storyboard.py <job>` builds `storyboard/storyboard-vN.html` (and `index.html`).
   Each new run is a new version; earlier versions stay for comparison.
5. Open it with `python3 scripts/comments.py open <job>` (keep it running). The creator types notes
   under any beat and tells the chat "done". Read them with `comments.py read <job>`, change only
   the beats with notes, rebuild, and repeat. When the creator says to try the opening, record
   `approve direction`.

## What each page shows

| Part | Content |
|---|---|
| Header | Beat number, time range and length |
| Spoken line | The exact words from the canonical transcript |
| Picture strip | A clean frame from the locked cut, then a real still of the planned composition just after each landing (up to five), labeled with its time and word |
| Step by step | Timestamped actions: pieces and graphics landing, camera moves, sound cues and hit words |
| Decisions | Graphic, B-roll, camera, captions and sound, plus anything still needed, in plain words |
| Your notes | A comment box per beat (and one for the whole edit), saved into the job as they type |

## Good beats

- **Show it, don't spell it.** A picture of the idea (their real screen or file, a visual metaphor,
  an emoji, a supplied GIF or B-roll) beats a caption repeated as a title. 1–2 hero picture-scenes
  per video; text alone for a punch word or a title.
- **Hits get something, not everything.** A hit is a candidate for a camera push, a graphic or a
  sound — pick what makes the words clearer or land harder. Breathing room is a planned choice.
- **Camera holds by default, centered on the face.** One motivated move per idea (a gentle push or
  reframe, a slow creep for a build, a snap zoom for a punch; camera-words.md); focus pulls, cutouts and graphics carry
  the rest. No bounce; graphics landing never jolt the footage.
- **Hero moments show their depth.** When a beat uses a depth moment (type behind the person, rack
  focus, paper, sticker), its stills show it — and the beat notes that it needs the cutout, which the
  creator can accept or skip.
- **Neighbors differ.** Vary composition, scale and energy between beats; don't repeat one reveal.
- **Sound follows action.** Every planned action that needs weight gets a cue; quiet beats stay quiet.
- **Honest labels.** Stills show the real planned frames; the motion between them is described. Never claim
  the creator approved something they haven't seen.

The storyboard is a creative contract, not proof that an effect works. The opening, the two later
proof passages and the final export checks still apply.

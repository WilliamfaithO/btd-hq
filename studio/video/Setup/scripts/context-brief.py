"""A small daily-edit brief; full frozen evidence and advanced construction stay available on demand."""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import json
from pathlib import Path

def effect_menu():
 catalog=json.loads((Path(__file__).resolve().parents[1]/'recipes/effects-catalog.json').read_text(encoding='utf-8'))['effects']
 return ', '.join(e['id'] for e in catalog if e.get('component'))

DEFAULT_EDIT='''## Default edit: plan every beat (the creator can change any of it)

- Right after the rough cut, ask for their direction and their pieces in one message: screenshots, files, links, B-roll, GIFs, references. Stage them in the job; no separate asset step.
- Unless the creator asks for something lighter, plan beat by beat. `recipes.py plan` splits the cut into thoughts, suggests hits and measures the face. For every beat decide graphic, B-roll, camera and sound ("none", "hold" or "quiet" with a reason is fine). `workflow.py check-direction <job>` lists anything missing.
- Show the idea as a picture first (their screen, file or clip; a visual metaphor; an emoji or supplied GIF); text alone is for a punch word or title. Hero beats use `picture-scene`. Missing piece: the beat's `needs`.
- Look data: design.fonts, design.look (surface, tilt, stroke, curve grade, vignette, letterbox), design.caption_layout (construction.md).
- Every piece lands on a word: `--at`, `--until` and `--steps` take spoken words (`word#2` for the second time). Leave 1s to read after the last landing.
- Camera: held by default, centered on the measured face; one motivated move per idea (~one per 8–15s). Camera words (references/camera-words.md) are `face-reframing` moves: subtle reframe `reframe` (instant), snap zoom `snap`, slow creep `creep` (cut back), push in `push`, slide over `slide`, pull-back reveal `pullback`, wide-close switch `cut`. No bounce or timer. Leave focus out.
- Recipes: `recipe-menu.py find <name>`/`open`; adapt starting builds. Go-tos for every video: `my-recipes.py brief`.
- Look: references/style-craft.md. Use the creator's Ingredients (My Style.md), recommend from the content, vary per video only when asked; no style menu. One or two hero moments (depth-moment, pieces on layer "behind"); the cutout (`matte.py`) is a suggestion for those only. Faceless: no person ingredients.
- Sound comes from the planned actions (`--sound pop` or a piece's `sound`); a beat with no action stays quiet.
- Storyboard: `storyboard.py <job>`, then `comments.py open <job>` (keep running). The creator comments per beat and says "done"; `comments.py read <job>`, change only those beats. After the first full review: `beats.py record`, and `beats.py update <job> --note '<their words>'` re-renders only changed beats.
- Add an effect: `python3 scripts/effects.py add <job> <id> --at <word|s> (--duration <s> | --until <word|s>) --purpose "<why>" [--inputs <json>] [--steps <words>] [--sound <name>]`; `effects.py show <id>` gives its controls.
'''

def build(profile,style,learning,animations,craft):
 evidence=[e for e in learning.get('evidence',[]) if e.get('scope')!='job' and e.get('kind')!='job_only' and e.get('source')!='assistant_proposal']
 selected={e['id']:e for e in evidence[-8:]}
 for e in evidence:
  if e.get('always_requested'):selected[e['id']]=e
 summaries=[{k:e[k] for k in ['id','source','trigger','desired_behavior','feedback_state','always_requested'] if k in e} for e in selected.values()]
 keys={e.get('candidate_key') for e in selected.values() if e.get('candidate_key')}
 candidates=[{k:c[k] for k in ['key','trigger','desired_behavior','status'] if k in c} for c in learning.get('candidates',[]) if c.get('status') in {'promoted','promotion_proposed'} or c.get('key') in keys]
 return '''# Creator and core Motion Language brief

This is an editable foundation. Visual taste, pacing, captions and sound defaults are starting recommendations; the creator can reshape style, recipes, instructions and tools. Use aesthetic guidance without turning it into approval paperwork. Keep source/render integrity independent of taste. Start editing without requiring configuration.

Actively look for ways graphics, camera movement, reframing, cuts, real visual proof and sound can explain, demonstrate or emphasize the content. Make a creative recommendation from the words, delivery and source geometry; the creator need not know effect names. A light workflow does not prescribe restrained visuals. Use decisive word-triggered reveals and readable holds, with density and camera intensity fitted to the thought and creator pace. No activity quota or constant drift.

Precedence: the creator's latest instruction for this job, accepted job choices in unchanged scope, the selected saved style and relevant durable creator preferences, then your provisional creative judgment. Label inferred choices provisional; do not turn them into approved taste. With no defined style, make coherent choices and test them in the normal opening. Start ordinary bold white captions with a complete short phrase shown together on one line at a measured chest-level lane. Use the phrase’s first native word onset, font-measured grouping and a useful hold. Honor saved creator choices and current-job changes; progressive words, single-word swaps, other line counts and placement remain available. Keep face/hands and platform UI clear.

Neutral means open visual range. The provisional gray profile is compatibility scaffolding, not an art direction. Infer a palette, type hierarchy, material and lighting approach from this video; write job colors in design.palette. Glass, vivid color, photographic layers, editorial paper, clean product imagery, lo-fi texture and hi-fi graphics are all available directions. Choose what belongs together. Build the actual graphic operation, not a headline describing it. Before authoring selected graphics, read motion-examples.md and construction.md alongside the relevant Motion Language action; transfer geometry, object continuity, depth, camera response and contact sound into this shot. Inspect the moving result against those mechanisms. Loading a runtime or giving text an entrance does not establish that transfer.

Keep the plan concise. Load selected motion/recipe detail only when needed. Research, masks/tracks, shaders, asset searches and library organization are optional work when the chosen edit requires them. No complexity menu or repeat onboarding.

For timestamped fixes, follow references/revisions.md: preserve unaffected work; render/check a short playable passage with transitions and sound before another full review. Creator review preferences override this default.

## Selected creator profile
'''+profile+'\n\n## Selected style\n'+style+'\n\n## Useful current learning\n'+json.dumps({'recent_or_explicit_preferences':summaries,'relevant_candidates':candidates},indent=2)+'''

Use relevant requested behavior in the new plan. A recorded preference, a resolved change and an approved final are distinct evidence states. Read current feedback.json on resume; keep this job's scope and frozen source ownership. Full structured history and readable learning are retained in the frozen Signature Style files for targeted lookup, rather than duplicated here.

## Creator animation library
Saved animation count: '''+str(len(animations.get('items',[])))+'''. The full selected-style index remains in context/Signature Style/Animations/<style>/index.json. Craft principles are always available; saved creator components are optional. Suggest a relevant saved item in the existing plan when useful, but apply it only with creator agreement for this job or an explicit standing reuse instruction. Saving an item is not blanket permission to use it later. No catalog tour or mandatory lookup.

B-roll supplied for this job can be selected for that edit. Older library footage needs the creator's request/agreement or standing reuse permission. Import with --job only for a batch actually supplied for that job. Keep selected passages in the existing plan and preserve provenance. The library tools enforce staging permission and record the actual instruction; never fabricate it.

## Core Motion Language
'''+craft+'''

'''+DEFAULT_EDIT+'''
Ready effects (all built): '''+effect_menu()+'''

## References on demand
- Detail for a selected movement: context/Setup/references/motion-language/README.md, matching action/curve, then its recipe in context/Setup/recipes/effects-catalog.json.
- Reference-to-construction examples and material limitations: context/Setup/references/construction.md and motion-examples.md. Use these before designing the selected graphics, without adding a separate approval stage.
- Action cue selection/mixing: context/Setup/references/action-sound.md. Music remains separate.
- Unfamiliar mechanics: context/Setup/references/motion-engine-findings.md and the matching motion/physics reference.
- Custom composition authoring: context/references/hyperframes.md and build-craft.md; keep root media and one native seekable clock.
- Supplied assets or reusable source: context/references/creator-library.md.
- Capturing feedback or final write-back: context/references/learning.md and finishing.md. Use feedback.py and audit; finish merges the journal and emits a receipt.

The complete reference snapshots and input hashes remain available. They are not all reading assignments for each edit. Reviews stay source-cadence 720p; approved native output rebuilds from originals with exact-file visual/audio review. Existing approval/delegation scopes remain in force.
'''

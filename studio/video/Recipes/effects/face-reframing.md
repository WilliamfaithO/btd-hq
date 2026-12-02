# Natural camera: reframe, snap zoom, creep, push, slide, pull-back, cut or stepped push

Camera movement on your footage, always centered on your measured face. The default is a held frame with one motivated move per idea. The plain words a creator may use for these moves are in [camera words](../../Setup/references/camera-words.md); each word maps to one move below.

Adaptable construction recipe. Interpret the creator's brief; combine or change this mechanism rather than reproduce a fixed look.

## The menu

| Move | Camera word | Default | Use it for |
| --- | --- | --- | --- |
| reframe | subtle reframe | 1.06×, instant (`shift` for sideways) | A new thought, or hiding a cut; no visible movement |
| snap | snap zoom | 1.25×, instant | One key word; chest and shoulders, not the face alone |
| push (default) | push in | 1.06×, eased 0.6s | A line to stress; held through the thought, cut back at the end |
| creep | slow creep | 1.14× across the whole moment | One build or story stretch; then cut back, never zoom out |
| slide | slide over | 1.22×, smooth 0.5s, `side` left or right | Make room for a graphic on the open side |
| pullback | pull-back reveal | from 1.3×, hold 0.4s, ease out over 1.5s | Start close, then show the whole picture |
| cut | wide-close switch | 1.1×, instant | Jump-cut framing changes, sentence by sentence |
| step | stepped push | 1.06× → 1.12× → 1.18×, each 0.18s on its word | Emphasis that builds (`--steps` names the words) |
| zoom | quick zoom | 1.2×, about 0.18s | A punchline that wants visible movement |

Every visible move eases out with no overshoot or rebound; instant moves (reframe, snap, cut) change the framing on one frame. Back-to-back moves join: the next one continues from the current framing instead of snapping back to wide. The face is measured once at planning (`scripts/face.py`), so moves stay centered without typing positions.

## Pacing

**Spoken trigger:** a new thought, a key word, a build or a punchline in the delivery; never a timer.

| Action | Starting duration | How it moves |
| --- | --- | --- |
| Gentle reframe or push | 0.40–0.60s | Ease toward a slightly closer, face-centered crop with a definite stop and no rebound. |
| Quick zoom or step | 0.14–0.22s | Fast, eased, no overshoot. |
| Performance hold | 0.60–3.00s | Stay with the speaker through the thought. |
| Return or cut | 0.12–0.24s | Cut back on a release, or continue straight into the next move. |

**Layer coordination:** captions and attached overlays are composed for the final face position; camera movement is separate from graphic motion. Graphics landing never jolt the footage.

## Sound

Often keep the reframe silent. A quiet whoosh only when the move itself needs emphasis.

## Inspect the actual passage

Check eyes/headroom, gesturing hands, caption clearance and sharpness across the move, and that the face stays centered.

## Controls

- move: reframe | push | step | zoom | creep | cut
- scale: 1.0–1.3; levels for step (2–4 increasing scales)
- focus: [x, y] as fractions of the frame (default: the measured face)
- shift: [dx, dy] fractions for an off-center reframe (default none)
- in_seconds, out (cut | ease), out_seconds

## Avoid

- No bounce, shake or recoil; no zoom on every graphic arrival.
- Keep pushes and reframes gentle (about 1.04–1.08×). Deep moves are for zoom, step or creep moments with a reason.
- Do not enlarge past what the source resolution holds; inspect softness.

## Editable source

- Setup/workflows/motion-language/craft.js (MotionCraft.camera)
- Setup/workflows/motion-language/effect-components.js

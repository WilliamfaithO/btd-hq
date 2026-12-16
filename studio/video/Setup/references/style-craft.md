# Style craft: ingredients, the creator's signature, and this video

The kit does not ship looks to pick from. It ships the understanding to build a look: a set of
ingredients and when each one helps. The creator's signature style says which ingredients they lean
on. Each video can lean a little differently when they ask. The editor recommends from the content and
the creator decides.

## Three layers

1. **Craft (built in, no style of its own)** — the ingredients below.
2. **Signature style (the creator's)** — their fonts and colors plus the ingredients they prefer,
   written in `Signature Style/My Style.md` under "Ingredients". It starts provisional and grows from
   their reactions (learning). It is the default for every video.
3. **This video** — "make this one more cinematic", "keep it clean", "go scrappy". Borrow ingredients
   for this video only. Keep their fonts, colors and caption look unless they say otherwise. Never
   rewrite the signature without their OK.

## Ingredients

| Family | Ingredients | How to build it here |
| --- | --- | --- |
| Materials | paper, torn scrap, lined notebook strip, masking tape, rough marker; clear or dark glass; soft cream card; plain type with no surface | picture-scene `material` (paper, scrap, lined, glass, glass-dark, soft, none), kind `tape`, `rough: true` for ink edges |
| Depth | type behind the person; rack focus (room blurs and dims, person stays sharp); dreamy soft room; paper or color backdrop; the person as a sticker | depth-moment + picture-scene pieces on `layer: "behind"`; needs the cutout (`scripts/matte.py`) |
| Reveals | write-on, drawn strokes, stop-motion slap, glass growing from a dot, rise out of blur, word by word, letter by letter, tracking that settles, typing | picture-scene `enter`: write, draw, slap, glass, blurin, words, letters, track, type (plus pop, drop, rise, fade, slide) |
| Marks | checks, arrows, circles, underlines, highlighter swipe — clean or hand-drawn | kinds check, arrow, circle, underline; `design.look.stroke` clean or marker; line boil is automatic for rough ink |
| Type | a display face for punch words, a handwriting face, a mono face, the caption face; accent color on key words | `design.fonts` roles display, captions, body, hand, mono; piece `font` and `color` |
| Color | a gentle curve grade: a little contrast, lifted blacks, warm highlights, cool shadows; grain, vignette, letterbox | `design.look.grade` {contrast, lift, warmth, cool_shadows, saturate, brightness}; `vignette`, `letterbox` |
| Camera | a held frame by default; one motivated move per idea (subtle reframe, push in, slow creep, snap zoom, slide over, pull-back reveal; camera-words.md) | face-reframing; the plan check flags more than about one move per 8 seconds |

Keep grades gentle. Skin stays natural and whites stay clean; if the footage looks washed out or
tinted, pull the grade back.

## Recommend from the content

| The video is doing… | Reach for |
| --- | --- |
| Showing a tool or app | interface pieces (windows, search bars, panels) in the creator's material; real screenshots where they exist |
| Making one big claim or a hook | a depth moment: the headline rises behind them while the room blurs; or a sticker moment |
| Listing steps | numbered pieces that land on each word, a small tracker, ticks as each is named |
| Telling a story or a feeling | softer reveals (rise from blur, write-on), a gentler grade, type behind them, slower camera |
| A punchline or reaction | one quick push, a stop-motion slap, a scribbled mark |
| Proof or results | the real artifact (screenshot, number, clip) with a clean reveal and a check |

Choose one or two hero moments per short video for the richest treatment (a depth moment, a custom
picture scene). Everything else stays simple: captions, a mark, a held frame.

## Worked combinations (examples, not presets)

- **Scrappy handwritten** — paper backdrop + sticker on the hook, scraps and tape for notes, marker
  write-ons with line boil, a giant marker number behind the person, one quick push.
- **Clean interface** — clear glass capsules that grow from a dot and become a window, a search bar
  that types, a progress panel; one Portrait-mode moment with a control tucked behind the head; one
  slow push.
- **Modern premium** — rack focus with big tight type rising behind the person, dark glass panels and
  quiet lists; one slow push.
- **Cinematic** — a light teal-and-warm curve grade, grain, letterbox, title cards that resolve from
  soft focus behind the person; one slow push across the clip.
- **Warm and soft** — a light golden grade, script written behind the person, accent color on key
  words, soft cards; one slow push.

A creator's signature mixes these freely, for example "scrappy notes, but clean captions and no
paper backdrop".

## Faceless and B-roll-only videos

When no face is found, the person ingredients drop out: no sticker, no type behind a person, no rack
focus around one. The camera works on the footage instead (slow pushes and gentle drifts, centered on
the frame), cuts land on the voiceover's beats, and captions, picture pieces and the grade carry more.
A depth moment with `subject: "none"` can still dim or soften B-roll behind a title. If a B-roll shot
has a clear subject (a product, hands, a phone), `matte.py --subject` can cut it out so type can sit
behind it.

## The cutout is a suggestion

Only the depth ingredients need it. When a plan would use one, say so in the storyboard ("this moment
puts the headline behind you; it needs a one-minute cutout") and make it only if the creator wants
that moment. Everything else works without it.

# Depth moment: room blur, dim, dream, paper or sticker

Separate the person from the room for a moment. The room blurs and dims while they stay sharp (rack focus), goes soft and glowy, turns into crumpled paper or a color, or the person becomes a white-edged sticker. Pair it with picture-scene pieces on `layer: "behind"` to put type behind the person.

This is a suggestion, not a step on every video: the editor proposes it for the one or two ideas that deserve it, and the creator decides. It needs the cutout: `python3 scripts/matte.py <job>` (about a minute for a short clip).

## Controls

- backdrop: blur | dim | dream | paper | color | none
- amount: 0–1 (default 0.7)
- color: #RRGGBB for a color backdrop
- subject: sharp | sticker | none (none works without a cutout, e.g. dimming B-roll behind a title)
- tilt, scale: the sticker's resting angle and size

`python3 scripts/effects.py add <job> depth-moment --at open --until drag --purpose "Headline behind me" --inputs depth.json`

## Faceless videos

No person, no person cutout. Use `subject: "none"` to dim or soften B-roll behind a title, or `matte.py --subject` when a clear subject (a product, hands) should stand in front of type.

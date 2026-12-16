# Picture scene: pieces that land on words

Show the idea as a picture instead of spelling it out: emoji, your own screenshots and files, app windows, cards, drawn checks and arrows, or a B-roll card. Each piece lands on the word that names it, can move on later words, and can hand off into another piece (a file dropping into a folder).

Use it for the 1–2 hero beats where a picture explains the idea best, and anywhere an emoji, screenshot or B-roll card says it better than text.

## Pieces

| kind | content | notes |
| --- | --- | --- |
| emoji | the emoji, optional label | size = fraction of the frame width (default 0.2) |
| text | short words | for a punch word; size default 0.09 |
| image | src: a file inside the job (your screenshot or photo) | w, h fractions |
| window | content: the app or site name; body text or src image | w, h fractions; a simple app window |
| card | short text on a panel | |
| check / arrow | drawn on its word; arrow takes `to: [x, y]` | |
| circle / underline | drawn around or under something on its word | w (and h for a circle) |
| video | media: a design.media slot with "placement": "scene" | a B-roll card or split screen; w, h fractions |

Every piece has x, y (center, as fractions of the frame) and `on` (a spoken word, `word#2` for its second time, or seconds). Options: `enter` (pop, drop, rise, stamp, slide-left, slide-right, fade, draw, type), `moves` (`[{on, x, y, scale}]`), `off` (a word to leave on), `into` (another piece's id to hand off into), `sound` (an installed sound name), `font` (hand, display, body or mono), `color` (#RRGGBB or accent), `rotate`.

The video's `design.look` sets the material of cards and windows (card, glass, paper, dark, soft, none), a hand-placed tilt and clean or marker strokes; `design.fonts` sets its type. The same pieces can read as marker scribbles, frosted glass, a terminal, serif titles or soft script.

## Example

```json
{"pieces": [
 {"id": "folder", "kind": "emoji", "content": "📁", "label": "Your setup", "x": 0.3, "y": 0.2, "on": "setup", "sound": "pop"},
 {"id": "app", "kind": "window", "content": "Claude Code", "body": "Ready", "x": 0.68, "y": 0.22, "w": 0.46, "h": 0.16, "on": "Claude", "enter": "rise"},
 {"kind": "emoji", "content": "📁", "x": 0.3, "y": 0.2, "on": "drag", "into": "app", "off": "straight"}
]}
```

`python3 scripts/effects.py add <job> picture-scene --at drag --until three --purpose "Drag the setup into Claude" --inputs scene.json`

## Pacing

Each piece lands on its word (0.2–0.4s entrance), hand-offs take 0.3–0.45s, and the scene holds at least 1s after the last landing so it reads. Everything clears in the scene's last 0.2s.

## Placement and checks

Keep pieces above the head or beside the body, clear of the face and caption lane. Check each landing against its word, the hand-off, and phone-size readability in the storyboard stills.

## Editable source

- Setup/workflows/motion-language/effect-components.js (case 'scene')

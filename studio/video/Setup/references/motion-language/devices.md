# Motion construction recipes

These components combine layout, timed actions and sound for the creator's own content. They are mechanisms to adapt, not existing videos to recreate. Use canonical word/timestamp anchors from the current plan; choose geometry, depth, entrances, exits and materials for the current source. Inspect the moving output before accepting it. A source-compatible implementation is required for every selected component.

| Component | Enacts | Key fields | Motion (default) | Sound |
|---|---|---|---|---|
| `title` | a spoken phrase as display type | `lines[{text, at, mech?, sync?, swaps[]}]`, `fit` (`width`/`shrink`), `max_size`, `anchor:"bottom"`, `enter{mech, unit, stagger}`, `carries` | `lslam` letters (1.25×→1, 30 %→100 %, 2–3 f, ~1.8 f stagger), `slam`, `rise` (mask), `drop` (gravity), `land` (bounce), `promote` (from caption rail), `stretch`; swaps roll lines; exit `cut` | boom on slam/lslam, tick on land |
| `stack` | a list said aloud, word by word | `items[{text, at, style: ink/paper/accent/plain/aside, mech, size, rot}]`, `align` | items cycle slam/pop/stretch/drop; exit `cascade` (each squashes to a line, 1 f stagger) | per-item hit |
| `icons` | named apps/tools appear, then get rejected | `tiles[{label, icon (assets/icons slug) or glyph, bg, at, mech}]`, `strikes[{i, at}]` | pop from base (0.39×, 8 f); strike draws 4 f then the tile is `struck` (0.90 → rest 0.956 @ 80 %, greyed) | pop; whoosh + click on strike |
| `prompt` | typing an instruction to the AI | `text`, `label`, `type_at`, `cps`, `send_at`, `enter_mech:"seed"` | seed-expand (circle → pill), type-on with caret, send pulse; exit collapse to seed | typing, click |
| `timeline` | the raw recording, mess-ups flagged | `label`, `right`, `segments`, `bad[]`, `draw_at`, `flag_at[]` | card flip/pop, bar wipes end-to-end, ✗ flags zoom in | whoosh on draw, pop per flag |
| `chips` | named tools/brands as tokens | `items[{text, icon, at}]`, `joiner` | deal in from alternating sides with resting tilt | pop |
| `odometer` | a number or time that changes | `seq[[at, "9:00"], ...]`, `label`, `size` | per-digit spring roll, columns 25 ms apart | click per change |
| `stamp` | a verdict | `text`, `rot`, `size`, `style` | slam 2.6×→1 with spin, element jolt (no camera shake by default) | boom + click |
| `note` | an aside in handwriting + a drawn mark | `text`, `hand`, `mark{kind: arrow/circle/underline/strike, box, at}` | pop/swing/zoom/slam (vary!), mark draws on (pathLength 1) | pop, whoosh on mark |
| `proof` | a real screenshot as evidence | `src`, `rot`, `zooms[{at, scale, rotation}]` | deal up with spin, glide zooms, slide out | whoosh + land pop |
| `swatches` | taste / brand palette | `colors[[hex, name]]`, `spread` | pop, then fan out with springy rotation; exit drop | pop + whoosh |
| `meter` | progress, energy, speed (`battery:true`) | `seq[[at, 0..1]]`, `label`, `right`, `color_seq`, `spring` | fill with spring per step | per-fill whoosh / sparkle |
| `prints` | fingerprints along a process | `at[]`, `line_y`, `size` | line draws; each print slams with spring | pop, boom on last |
| `pile` | many small tasks/things landing | `tiles[{text, x, w, h, at, style}]`, `floor`, `sweep{at, speed}` | gravity drops onto a heightmap, stack, settle tilt; optional sweep-off | click per landing (exact frame), whoosh on sweep |
| `bubble` | the viewer's voice / a comment | `who`, `text`, `avatar` | pop from the tail corner | notification |
| `follow` | the CTA, pressed for the viewer | `handle`, `sub`, `tap_at` | slide up, press pulse, Follow → Following ✓ | click + ping |
| `plate` | isolate the speaker on a brand colour | `style` (``/`ink`/`accent`), `enter{mech}` | wipe/iris in, subject via matte, wipe out | whoosh |
| `phone` | footage becomes a device on screen (`style:"card"` = card frame) | `scale`, `y`, `out.at` | camera ramps footage + matte + bezel together, rounded clip, plate under | whoosh in/out |
| `flash` | a hard accent | `style`, `hold` | 1 f full-frame, fast fade | impact |



The old R&D build commands are not required. Use the included shared builder and Motion Language runtime. Camera motion is optional, motivated independently, and bounded; breathing/drift are never compulsory. A listed device needs implementation and proof on actual media.
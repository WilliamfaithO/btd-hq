# HyperFrames authoring contract

Use the pinned local `node_modules/.bin/hyperframes` (0.9.31). Run `<binary> docs <topic>` and `--help` for installed-version syntax instead of guessing flags. This workspace's workflow owns editing/gates; generic catalog workflows must not replace it. New compositions are authored HTML/CSS/JS with framework-owned media playback.

A standalone `index.html` root sits directly in `<body>`, with a unique `data-composition-id`, `data-start="0"`, explicit `data-width`, `data-height`, `data-duration` and actual CSS width/height. No outer `<template>`. A reusable sub-composition is wrapped in `<template>` with style/script inside it, since outside content is discarded. Mount with `data-composition-src`; the host mount ID, inner composition ID and registered timeline key match. Keep media directly on the standalone host root on distinct tracks; never place media inside the template or another timed wrapper.

Every timed element has `class="clip"`, `data-start`, `data-duration`, and `data-track-index`. Media time begins at its own zero relative to the mount. Use local media and local assets, no network during rendering. One paused timeline is registered synchronously as `window.__timelines[compositionId]`; the root declares duration. No wall clock, infinite repeats or unseeded randomness. Use finite authored states and seekable motion. Avoid display/visibility tweening and ambiguous document-wide IDs. Transform sized block-level elements.

Use GSAP if useful, or the deterministic sampler with a registered seek adapter. The installer stages the pinned GSAP 3.15.0 runtime from its public distribution at `runtime/gsap.min.js`; copy it and `workflows/motion-language/motion.js` into the relevant job composition rather than fetching a CDN at render time. Read local `hyperframes docs` for supported timeline APIs and runtime adapters. Do not assume the toolkit's JavaScript package is a browser module import.

Load creator fonts locally via @font-face when supplied; The kit includes Inter Regular/Bold with its OFL notice; creator fonts remain local. Wait for fonts/assets before snapshots, measure actual wrapping/spacing and inspect pixels. Preview and render from the **composition directory** so relative cards/assets resolve. Example validation from Setup:

```
node_modules/.bin/hyperframes lint ../Projects/<job>/public
node_modules/.bin/hyperframes validate ../Projects/<job>/public
node_modules/.bin/hyperframes inspect ../Projects/<job>/public
python3 scripts/check-gotchas.py ../Projects/<job>/public
node_modules/.bin/hyperframes snapshot ../Projects/<job>/public --at 0,1.2,3.0 --describe false
```

Write proof inside the job. Snapshot times are chosen from that actual plan, not the sample above. Diagnostic cadence may differ from export cadence; use decoded native frames for one-frame motion proof. Lint passes do not prove running motion, sound, contrast or taste.

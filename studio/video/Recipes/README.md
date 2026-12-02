# Recipes

**The recipe menu:** open `index.html` here, or say “open the recipes” to the editor. It shows 98 named recipes with a quick sketch each: what you see, when to use it, what you need and how it's built. Pick a few and hit **Copy prompt**, then paste it when the editor asks for your direction right after the rough cut. Or just say a name, like “card behind head” or “slow creep.” Each recipe is a starting point the editor adapts to your footage and style, not a preset. The list behind the page is `recipes.json`; after editing it, run `python3 scripts/recipe-menu.py build` from Setup.

**My recipes:** when the editor opens the menu for you, the top of the page is yours. Add a **scene** (a photo of where you film, taken from your usual camera spot, or a frame from one of your videos) and the editor finds your head and cuts you out. Hit **Try on my shot** on a title or caption recipe, drag things where you like and save your version. Star **☆ Go-to** on the few you want on every video: your captions, your opening title, a camera move. Everything else stays open, beat by beat. Your versions are small files in `My recipes/`, your scenes are in `My scenes/`; both belong to you. When a new version of the kit comes out, ask the editor to update it: it keeps these folders, your style and your projects. `starting-layouts.json` is where each placeable recipe starts; edit it or add your own.

**Camera words** such as subtle reframe, snap zoom, slow creep and pull-back reveal work any time, with or without the menu: see [camera words](../Setup/references/camera-words.md).

You never have to use the menu: describing the result in your own words works just as well.

## Motion Language — adaptable construction

Describe the result in ordinary language. No recipe selection is required. The editor reads the brief, the canonical transcript and your selected style, then composes a treatment for the actual footage.

The core Motion Language combines motion, camera, materials, typography, depth, sound and handoffs. Its examples and runtime teach the same foundation across looks. Start with [Motion Language](../Setup/references/motion-language.md), [craft](../Setup/references/craft.md), [motion-engine findings](../Setup/references/motion-engine-findings.md) and [action sound](../Setup/references/action-sound.md). Detailed construction recipes, curve samples, physics and the motion standard remain in Setup/references/motion-language. Read a relevant device/action when building it; do not treat the entire repertoire as a required sequence.

The effect recipes in effects/ carry purpose, construction phases, controls, source requirements, timing, sound and failure conditions. Their code is a mechanism to adapt, not an accepted visual design. All 59 recipes include a spoken trigger, specific action/settle/hold/handoff ranges, layer coordination and faster/slower choices. These are adjustable starting points, not a fixed style or automatically applied preset. The JSON catalog returns the same pacing through internal lookup. Use supplied captures and real geometry, then author typography, object relationships and a readable result for this creator.

The rejected globe/routes, isometric process, map route, teardown, ink wash, media orbit and generic device models are removed. Document highlighting remains available. The kit has no demo media dependency, gallery, sample recording or separate preview download.

See [pacing and speech anchors](../Setup/references/motion-language/pacing.md) for timing conversion and application.

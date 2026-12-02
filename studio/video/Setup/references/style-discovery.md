# Creator-owned styles

The Motion Language craft baseline is already part of the editor. Discover how this creator wants it expressed: typography, palette, graphic/material language, pacing range, camera direction and sound character. Do not make the creator supply a premium reference or request special effects to receive layered builds, connected handoffs, breathing passages and careful execution. A beginner’s proposed identity receives the same craft floor.

Start from the creator's own evidence. Invite 3–5 of their own edited videos uploaded directly in chat, plus their own images, branding, boards or screenshots. Ask what feels like them. If they have no established style, help build one from their colors and description; do not make copying another creator or downloading Instagram references the onboarding path. An external reference link may be inspected when requested and accessible; if it is inaccessible, ask for the actual example rather than inventing its contents. Saving an Instagram handle never authorizes scraping or account access.

For each example record what they selected: typography shape/weight/spacing, colors and contrast, caption rhythm and placement, density versus breathing room, camera moves, material/texture, depth and occlusion, transitions, grading and sound. Distinguish their stated preference from your inference and from an observed mechanism. For videos inspect moving passages and consecutive frames around important actions; do not extrapolate movement or sound from a screenshot. Record whether audio was heard.

For motion-led examples follow `references/motion-examples.md` and use `scripts/inspect-frames.py` on selected passages. Inspect whole-scene changes and color/cutaway choices as well as entrances. Save concise observations and adaptations; keep raw reference media out of any redistributed kit.

Synthesize recurring preferences into **one** `../Signature Style/My Style.md`. The shell in `templates/signature-style.md` is a set of dimensions to describe, not a mandatory aesthetic. Give a specific plain-language description and practical build choices. Include evidence pointers and open questions. Do not copy a creator's whole sequence or claim exact parity from broad inspiration. Ordinary captions should have a consistent reading experience, while hero typography and graphics can vary with the thought. Their preferred energy decides density; Motion Language craft works for calm or exuberant edits.

With no brand/examples, use the provisional neutral baseline: Inter sans-serif, bold white single-line phrase captions at a measured chest-level lane and decisive speech-led movement. Intuit graphic, camera/reframe and sound choices from this content and the creator's description; propose a coherent direction and test it on their footage in the normal opening. Do not require a full style questionnaire or references before the first edit. Context can freeze a provisional profile without claiming it approved. Record actual accepted choices as they emerge. There is no baked-in fuchsia, handwriting, warm grade, childhood metaphor or signature from another creator.

The creator's latest instruction for this job comes first, then accepted job choices in unchanged scope, selected saved style and durable preferences, then provisional editorial judgment. Saved caption placement/energy overrides the starter; current-job direction overrides saved defaults. Lasting changes require actual creator direction, while experiments stay local. Reusing a saved animation is a separate creator-controlled choice under creator-library.md.

Future edits may introduce new treatments without rewriting the identity. Update the style only when the creator explicitly approves a lasting preference; keep job-only feedback local. A request to experiment is not approval of a permanent style. If they later request another style, use `../Signature Style/styles/<style-id>/STYLE.md` plus `../Signature Style/learning/<style-id>.json`, set the job's style at intake, and isolate learning. One default signature remains sufficient for normal onboarding.

A creator can use this plain-language prompt when dropping examples into chat:

> Inspect these examples shot by shot and frame by frame. Explain what gives them their pacing, color, cutaways, depth and weight. Then adapt the parts I like to my footage and brand. Tell me what you observed versus what you're proposing. Keep camera movement separate from the graphics, and show the choices in my opening plan.


Ask which examples/passages they want to feel faster or calmer. Describe their pacing range, camera intensity and sound texture separately; one signature can span quiet and dense edits. A construction of one creator is evidence, not the default identity for everyone.

## Turn a requested look into build decisions

Someone asking for a specific look needs a usable recipe, not only adjectives such as premium, cinematic or playful. Keep this inside their existing style description and plan:

- Identify the selected examples/passages and the particular parts they want. Separate observed behavior, their stated preference and your proposed adaptation.
- Define actual type roles/weights, caption grouping/reveal/placement, foreground/rear relationships, graphic surfaces, grade and contrast. Measure position/scale proportionally to the source frame when useful; record sample timings in seconds or with their native cadence.
- Describe build mechanics, handoffs, camera intensity, density/breathing range and sound character independently. A font match alone is not a look match. Keep unrelated branding or effects from examples out of the recipe.
- Record a small set of recognizable anchors and what may vary by story. Examples might be a steady caption rail, decisive heavy titles, live-media depth and restrained reframes; these are possible anchors, not this kit's default style.
- Map the selected anchors to representative moments in the first actual-footage opening. Inspect the whole passage, defining actions and readable holds, including subject clearance, crop and sound. If it misses the intended look, repair the specific mismatch instead of adding more generic motion.

Do this within onboarding, the agreed full plan and the existing opening review; no extra approval gate, compulsory moodboard or separate style-demo render. With no examples, help propose these choices from the creator's words and brand and mark them provisional. A screenshot establishes appearance, not observed timing or sound. Explain a missing font/media/cutout dependency before substituting a materially different look.

Once approved, save the recipe and evidence with that style. “Use my [name] look” selects the saved recipe for a new job; “keep this slower” changes this edit's pace without replacing its identity. Reuse approved decisions instead of repeating onboarding. A new requested look can be proposed from a few supplied examples and tested in the normal opening, while the creator's other saved styles remain available. Do not promise exact recreation or instant first-pass acceptance from a broad description.

## Additional named styles

One signature is enough to start. When the creator wants another look, help them describe and name it. Reuse their colors, their own examples and feedback. Save its approved description in `../Signature Style/styles/<style-id>/STYLE.md`. Do not overwrite My Style.md or change the default unless asked. Use `workflow.py new-job <job> --style <style-id> --source <recording>` for the chosen style. Context freezes that selected description and its separate structured and readable learnings; finalization writes back only to that style. Additional style learning files are initialized at context creation. No separate installation or new skill is required.

> Help me create another style called [name]. I want it to feel [describe it]. Here are my colors and examples. Keep my other styles saved. Show me your ideas before saving this one, and keep its editing notes separate.

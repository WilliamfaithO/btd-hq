# AI Video Editor 2.0

A local editing workspace for Claude Code and Codex. Describe what you want to communicate, bring your footage and references, and let the editor craft it in your own style. The kit contains construction knowledge, adaptable recipes and editing tools. There are no demo videos, sample-footage downloads or template-selection step.

## Start

Read [START HERE.pdf](START%20HERE.pdf) for Austin Myers’ branded 2.0 walkthrough, with setup, editing and quick tips together. This is the only companion guide included.

1. Extract the whole folder to a permanent location on your Mac and open it in Claude Code or Codex.
2. Say **“Set me up.”** Setup checks and installs tools, verifies rendering/audio and walks you through branding, fonts, examples and preferences.
3. Add a recording and describe the result: **“Make this build as I explain it, with quick reveals and a clear payoff.”** Or ask for a slower, more spacious treatment.

The default is **rough cut → creative direction → storyboard → playable opening → full edit → done**. You can shorten intermediate review steps or explicitly skip the opening. The actual creative/native final checks remain intact.

The first playable rough cut renders directly at up to 720p at the original frame rate. Transcription uses WhisperX large-v3. Native media preparation runs after rough-cut approval as creative work begins.

## Make the foundation yours

Start with the included guidance, then reshape it around your work. Fonts, captions, pacing, motion, sound, library reuse and intermediate review stops are creator preferences. Tell the editor what to change for this video or save as your default. Recipes, style files, agent instructions and editing tools are local editable source; you can extend or replace them. Visual taste guidance is advisory and configurable. Technical checks still help protect your originals, valid render inputs and the exact file you accepted.

You do not need to configure all of this to begin. Start with a recording and a description; the foundation can grow as you discover what you want.

## Simple by default, deeper when requested

The editor actively looks for ways graphics, camera movement, reframing, cuts and sound can explain or emphasize your content. It recommends a treatment without needing effect names from you. Right after the rough cut you give your direction and any pieces you want used: screenshots, files, links, B-roll, GIFs. By default it plans every beat — a picture of the idea where it helps (your screens and files, emoji, B-roll, one or two custom animated scenes), camera that mostly holds, centered on you, with one tasteful move per idea and sound — with each piece landing on the word you say. You see it first as a storyboard of real stills, beat by beat, and type notes under any beat right on the page, then tell the chat you're done. When you change something later, only that beat re-renders. Want less? Say “just captions and camera” or “talking head with titles” and it keeps it that simple. Ready-made graphics, saved scenes and installed tools keep the process quick. The look is yours: the editor learns which ingredients your style uses (paper and marker, glass, film grade, type behind you…) and recommends from what each video is doing; ask for a different feel on any video without changing your style. Faceless and B-roll-only videos work too. Detailed recipes, masks/tracks and custom scenes are available when chosen work needs them. No extra mode selection is required; you control the direction and how elaborate it becomes.

## Motion Language

Quick, word-triggered catches and reveals are the starting motion behavior. Holds, density and intensity adapt to your delivery and direction. Ordinary captions show one complete short phrase at a time on a single line at chest level, adjusted to the actual shot. The phrase appears together rather than building word by word. Your saved preferences override these starting choices; your current instruction overrides saved defaults. Without an established style, the editor proposes coherent choices and tests them in the normal opening. Neutral Inter is included. The core Motion Language covers source-fit typography, contact/recoil, depth, interaction, connected handoffs and action-matched sound.

Want ideas? Say “open the recipes” to see the recipe menu: 98 named recipes with a quick sketch each. Copy a few into your direction, or just say a name like “card behind head” or “slow creep.” Camera words such as subtle reframe, snap zoom and pull-back reveal work any time ([camera words](Setup/references/camera-words.md)). Behind each recipe, the construction recipes describe how to build the result; the editor adapts them to your footage rather than applying a finished look. The editor can combine and author new constructions through the same local engine. Real device presentations use supplied authentic assets; generic laptop/phone models are excluded. Read [Motion Language](Setup/references/motion-language.md) and [the craft guide](Setup/references/craft.md) for the operating standard and [Recipes](Recipes/README.md) for adaptable construction knowledge.

Your library grows from your own work: B-roll imports preserve and deduplicate originals, then the editor organizes inspected clips into searchable collections. Say “save that animation” anytime, including at finish, to keep editable source with adaptation inputs. Saving does not grant future reuse. The editor can suggest a saved animation; using it needs your agreement or standing permission. Footage supplied for this edit can be selected; older library footage follows the same permission rule. Style feedback is recorded during revisions and loaded by new edits; final write-back emits a receipt.

Tools include local transcription/cutting, canonical phrase-at-once captions, supplied B-roll inventory/staging, source-bound tracks/mattes, deterministic motion, local SFX mixing, optional music, guarded rendering, exact-file approval, finishing, style learning and safe cleanup. Script-only work begins as an explicitly silent estimated animatic; voice generation is optional, not included by default.

## Review and export

Playable openings and full creative reviews use 720p at the source's exact rational frame rate, retaining smaller dimensions without enlargement. After creative acceptance and native-production authorization, rebuild from original media at the upload's native resolution and cadence. That 720p review is your one final review: once you accept it and ask for the full-quality version, the editor rebuilds from your originals, checks the exact file itself (picture and sound) and finishes. You can still ask to see the full-quality file first. A proxy is never enlarged for delivery. HDR/Log, VFR and mixed-format footage need an explicit working-space decision; the included native assembler is SDR BT.709.

| Folder | Purpose |
|---|---|
| Raw | Incoming recordings and reusable supplied B-roll |
| Projects | One complete editable container per video |
| Signature Style | Your identity, named styles, local fonts and learning |
| Recipes | The visual recipe menu (say “open the recipes”), craft guidance and adaptable construction recipes |
| Setup | Installer, editing tools and technical references |

Final output: `Projects/<video-name>/outputs/<video-name>.final.mp4`. Originals, assets and editable source stay local. Resume from WORKLOG in either app, with one editor per job.

## Setup requirements

macOS or Windows 10/11 x64, an existing Claude Code or Codex account/app with local file/command access, internet for installation and several GB for speech models/dependencies. Setup checks FFmpeg, Node, Python, the rendering browser, speech models and the verified sound library. No extra paid API or stock subscription is required for supplied-media editing. Optional services remain your choice.

Open this folder in your local AI coding app and say **“Set me up.”** The editor detects your computer, installs missing tools and runs the readiness checks. You may need to approve an installation or finish a visible system installer. Existing tools and downloads are reused.

Technical entry from Setup: `npm run setup`, then `npm run check` (or the detected Python with scripts/setup.py). Windows support is new: the platform paths and dependencies are checked, but a clean real-PC edit still needs validation. Send the failed command and STATUS/NOT READY output if a check fails. `doctor.py --updates` reports newer versions without upgrading the pinned engine. Setup retains its tiny internal readiness check; it does not build a demo library.

## Updating

When a new version comes out, download it, keep it zipped, and tell the editor **“Update my kit from <the zip>.”** It shows what will change first, then replaces only the kit's own files. Your style, fonts, learning, projects, raw footage, saved recipes and scenes stay exactly as they are. Anything it replaces is backed up in `Setup/.update-backups/`, and it tells you if you had changed any kit files yourself. Technical entry: `python3 scripts/update.py <new .zip>`, then the same with `--apply`. Coming from 2.0.2 or earlier, which didn't have the update helper yet: unzip the new version anywhere and tell the editor **“Update my kit at <your kit folder> using this download.”** (`python3 "<unzipped>/AI Video Editor/Setup/scripts/update.py" <new .zip> --kit <your kit folder>`).

See [the workflow](Setup/WORKFLOW.md), [onboarding](Setup/references/onboarding.md) and [dependency notices](Setup/THIRD-PARTY.md).


Timestamped revisions are section-first: the editor preserves unaffected work, renders and checks a short playable passage with its transitions and sound, then makes the complete review. You can ask to review the section first or request a full review directly.

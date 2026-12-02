# Motion standard

Use native cadence and consecutive frames. A four-frame action at 30fps lasts 133.333ms; it occupies eight frames at 60fps. Canonical speech triggers land on the first output frame at or after onset. Preserve rational rates such as 60000/1001. Do not transplant frame counts or use a 30fps diagnostic to establish a one-frame event at 60fps.

Load `workflows/motion-language/motion.js`. `MotionLanguage.onsetFrame(seconds,fps)` returns the integer anchor; `convertFrame(frame,sourceFPS,targetFPS)` converts via seconds. `track([{frame,values}, ...], fps)` produces a deterministic phase path using shape-preserving cubic tangents. Sample with `atFrame` or `atSeconds` from the existing paused composition timeline, including fractional motion-blur samples. Reversal/overshoot must be explicitly authored knots. `impulse` makes a bounded delayed response separate from the object's own path. There is no independent clock, unseeded randomness or run loop.

Example adaptation, not a universal duration: an incoming panel can approach frame 0→8, contact at 8, reverse at 12, settle by 20, then hold to 30. Give the next action its own trigger. Shell and attached labels share a plane; internal content may begin after the catch. A material event should preserve object identity across state changes. A multi-card stagger can vary and then exit collectively. A detail magnification inside a held card is distinct from moving the full camera.

Use deliberate knot values and verify directions. Contact/recoil must be visible without collapsing the reading hold. Sample trigger−1frame, contact, +1frame, reversal, settle, hold and exit; use extracted frames from the exact native moving export for final proof. A snapshot requested at a timestamp can still have been rounded by its player; check actual transport cadence/runtime state.

Measure coupled mask/RGB transforms and any perspective across the action. A correct midpoint alone does not prove an arrival, exclusive exit or nonduplicated subject. Preserve canonical word ownership during kinetic type. Stage action SFX by the actual event; trim leading silence, check attack, body/tail, voice priority and the exact final mix. Stream count/correlation alone cannot establish a subjective listening pass.

Run `node workflows/motion-language/verify.cjs` for sampler invariants; those checks do not establish the creative result.

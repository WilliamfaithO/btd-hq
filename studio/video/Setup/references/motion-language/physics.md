# Physical models and units

These fitted models broaden the construction repertoire. They do not require continuous motion, camera shake or a fixed effect density.

## 2. Physics

All motion is a closed-form or fixed-step function of time — any frame computes in isolation.

### Springs (damped harmonic oscillator, 0 → 1)

`x(t) = 1 − e^(−ζωt) (cos ω_d t + (ζω − v0)/ω_d · sin ω_d t)`, `ω_d = ω√(1−ζ²)` (critical and
over-damped branches in `kinetic-physics.js`). A spring becomes a GSAP ease whose **duration is the
physical settle time** (|x−1| < 0.002), so tween length and feel can never disagree.

| Preset | ζ | ω (rad/s) | Overshoot | Settle | Use |
|---|---|---|---|---|---|
| `pop` | 0.82 | 19.3 | 1.1 % @ 8.5 f | ~9 f (1 %) | Small icons with a soft finite catch |
| `slam` | 0.90 | 32.6 | 0.15 % | ~5 f | Fast title catch with almost no overshoot |
| `snap` | 1.00 | 42 | 0 | ~5 f | Mask rises and line changes |
| `glide` | 0.92 | 13 | ~0 | ~13 f | Held cards, reflow and travel |
| `bouncy` | 0.55 | 20 | ~13 % | ~15 f | Playful stamps and fans |
| `hit` | 0.45 | 26 | 20 % | ~17 f | Directed rebound after contact |
| `wobble` | 0.32 | 24 | ~35 % | long | Needles and hanging labels |
| `camera` | 0.88 | 10.5 | ~0.5 % | ~18 f | Motivated finite camera ramps |
| `land` | 0.27 | 49 | 42 % (from 120 px: +50 / −21 px) | ~7 f | Heavy numerals with a deliberate rebound |

**Ease family.** For a decisive UI catch with no overshoot, expo-out closes roughly half the remaining distance per30fps sample. `"ease_family": "expo"` makes slam/pop/rise/slide/deal/stretch/flip use GSAP `expo.out` at0.2–0.34seconds; `bouncy`, `hit`, `wobble` and `land` retain their physical springs.

Opacity is never sprung: pop = quad-out 0.155 s; slam = 1 frame. Scale origin for pops is the
element's base (`50% 100%`) — measured: the "rise" in the pop is the scale origin, not a translate.

### Gravity, bounce, stacking
`drop()` solves each bounce arc analytically (`y0 + v0·t + ½gt²`, restitution `e` per impact,
stops below `vMin`). Defaults g = 36 000 px/s², e = 0.18. Landing adds a 4-frame squash
(scaleY −16 % → 0). `pile()` drops bodies onto a heightmap floor (each landed body raises the floor
under its footprint), settles rotation with the `hit` spring to a small resting tilt, and an optional
sweep kicks everything off-frame. The director mirrors the heightmap in Python so landing SFX hit the
exact frame.


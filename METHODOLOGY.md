# Benchmark Methodology (`duzz-bench` v2.0 / `v2.1-fair`)

## Why Not Benchmark on Third-Party Games or Live Websites?

Third-party apps and live websites introduce confounders that ruin protocol comparisons: A/B tests, dynamic ads, CDN variance, variable frame pacing, opaque hitboxes, and no reliable oracle to prove whether a driver dropped log lines or faked touch timing.

## Deterministic 10-Arena Ground Truth

`duzz-bench` v2.0.0 measures every arena **inside the target app** using genuine OS/kernel input timestamps (`MotionEvent.getEventTime()` / `SystemClock.uptimeMillis()` on Android, `PointerEvent` / `performance.now()` on Web, `UITouch` / `CACurrentMediaTime()` on iOS):

| # | Arena | What It Measures |
|---|---|---|
| 1 | `tap_accuracy` | Spatial precision and OS delivery latency delta (`T1..T5`) |
| 2 | `slingshot` | Stateful `hold → observe → move → release` with hidden target until held |
| 3 | `chord_multitouch` | Simultaneous hold (`id=0`) plus independent taps (`id=1`, `S1..S5`) |
| 4 | `burst_curve` | 20-tap burst TPS + 500 ms sine-wave sampling rate (Hz) & RMS error |
| 5 | `log_storm` | 15,000 sequence-numbered log lines + 10 concurrent taps (drop audit) |
| 6 | `reaction_tree` | 600 ms gated button reaction time |
| 7 | `inputs_full` | Unicode (`"Duzz ⚡ 2026"`), clear, 60-item scroll, double-tap, long-press, pinch |
| 8 | `moving_target` | 240 px/s triangle-wave target (8 tries, 2-frame velocity prediction) |
| 9 | `observability` | Visually normal UI emitting `http_500`, caught exception, and `600 ms` jank |
| 10 | `canvas_charge` | Zero-accessibility-tree canvas with variable-rate charge (`70–85%` sweet spot) |

## Anti-Cheat & Statistical Controls

- **Deterministic seeding:** Default seed `20260412` with cross-platform FNV-1a checksum **`73db61eb`**.
- **Distinct cryptographic nonces:** Each run stamps a unique `run_nonce` into events, signals, and final result payloads.
- **Fair-play audit:** Verifies distinct nonces, matching checksums, and real OS input event counts before accepting any scorecard.
- **Multi-trial reporting:** Reports `p50`, `p95`, `mean`, `std`, and 95% Student-*t* confidence intervals (`N = 4` paired trials per driver in `v2.1-fair`).

## Audit Trail: `v1.0` → `v2.0-initial` → `v2.1-fair`

1. **`v1.0-fleet` (10 Android phones):** `slingshot` and `chord_multitouch` were not executed via Appium (skipped in script), and `log_storm` used a single post-storm `POST /se/log` read (hitting Appium's 10k ring cap). All latency/TPS/Hz metrics remain valid.
2. **`v2.0-initial`:** Initial wrapper had `supports_* = False` short-circuits on the Appium driver, scoring `4.5/10` in `49.10 s`. Retained internally for audit history and explicitly superseded by `v2.1-fair`.
3. **`v2.1-fair` (canonical):** Removed every `supports_*` short-circuit; gave Appium `3.8.0` / `uiautomator2@8.7.0` (`server v10.6.6`) split `/actions` holds, static 6-pointer `/actions` chords, `mobile: startLogsBroadcast` WS streaming, real log observability reads, and matched 8-try 2-frame velocity prediction. Result: Fair Appium rose from `4.5/10` to `9.0/10`, while DDP2's true end-to-end speed advantage became **`2.02×`** (`29.78 s` vs `60.08 s`).

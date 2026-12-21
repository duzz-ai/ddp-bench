# ddp-bench — Reproducible Mobile & Browser Agent Benchmark (`DDP2` vs Appium `3.8.0`, `v2.1-fair`)

[![Bench Suite](https://img.shields.io/badge/Suite-duzz--bench%20v2.0%20%2F%20v2.1--fair-06B6D4)](METHODOLOGY.md)
[![Protocol](https://img.shields.io/badge/Protocol-duzz--device%2F2-22D3EE)](https://duzz.ai/benchmarks)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**Verified, fair-play multi-platform benchmarks comparing `duzz-device/2` (DDP2 — powering the Duzz MCP Server for Claude Code, Cursor, Codex & Antigravity; No Mac/Xcode, Zero ADB, Cloud Windows GPU Desktop MCP) against best-case loopback Appium `3.8.0` (`127.0.0.1:4723`, `uiautomator2@8.7.0`, `server v10.6.6`), WDA/XCUITest, and WebDriver/CDP — complete with methodology, machine-readable JSON data, SVG charts, and explicit caveats.**

> **No cherry-picking. No vision-only strawmen.** Every measurement comes from deterministic on-device kernel/OS timestamps (`MotionEvent.getEventTime()`, `PointerEvent` / `performance.now()`, `UITouch` / `CACurrentMediaTime()`). When our `v2.1-fair` audit found shortcuts in an earlier Appium driver wrapper, we removed them, gave Appium its strongest honest implementation, and published both the caveats and the rerun.

---

## Headline Results

| Benchmark | Baseline | `duzz-device/2` (DDP2) | Verified Delta |
|---|---|---|---|
| **10-Arena Agent Speedrun (`v2.1-fair`, N=4, Android 17)** | `60.08 s` p50 (`9/10` arenas) | **`29.78 s` p50 (`10/10` p50, `9.75 ± 0.50` mean)** | **`2.02×` faster** (`5.4×` lower std) |
| **LLM UI Tree Tokens (`v2.1-fair`, mean)** | `110,262` tok (`441 KB`) | **`52,427` tok (`210 KB`)** | **`-52.5%` fewer context tokens** |
| **10-Phone Android Fleet Cold Attach (p50)** | `2,200.0 ms` (loopback) | **`218.5 ms` hot / `522.7 ms` cold** | **`10.1×` hot / `4.2×` cold** |
| **10-Phone Android Tap Latency (0 ms hold, p50)** | `66.36 ms` | **`4.21 ms`** | **`15.8×` faster** |
| **10-Phone Android Unicode Input (p50)** | `581.58 ms` | **`14.87 ms`** | **`39.1×` faster** |
| **Real USB iPhone 16 Pro Attach (`hello`)** | `1,386.2 ms` (WDA Sim)* | **`7.54 ms` (`v0.6.0`, 0 WDA calls)** | **`183.8×` vs legacy WDA*** |
| **Real Chrome 156 10-Arena (`v2.0`)** | `4/10` passed (`16.6 ms` tap) | **`10/10` passed (`0.95 ms` tap)** | **`17.5×` tap, `31.1×` lower moving lag** |
| **QuickJS Sandbox Startup (p50)** | — | **`81 µs` local / `298 µs` cloud GKE** | **Sub-ms sandboxed loops** |
| **`filter_ui_tree_query` (1,000 nodes / live prod)** | `91.3 ms` live full tree | **`139.3 µs` bench / `18.0 ms` live** | **`-99.7%` bench / `5.1×` & `-92.7%` live** |
| **`damage_settle` 1080p BGRA / Policy Eval** | — | **`289.7 µs` (`3,452 fps`)* / `94.7 ns/eval`*** | **Zero AGPL/GPL crates** |

<sub>*See explicit cross-target and Appium fairness caveats below.</sub>

---

## 1. 10-Phone Real-Hardware Android Fleet Latency

![10-Phone Android Fleet Latency](charts/android-fleet-latency.svg)

Measured across 10 parallel Android 13, 16, and 17 phones (Samsung & Google Pixel) against **best-case loopback Appium `3.8.0` (`127.0.0.1:4723`, zero WAN/TLS)**.

- **Android 17 OS-generation discovery:** On Android 17 Pixel hardware, Appium `uiautomator2` collapsed to `33.5–33.9 Hz` on 500 ms sine curves (`2,004–2,019 ms` overrun), while DDP2 held `219–222 Hz` (`6.5×`) in `506–515 ms`.
- **Throughput:** 20-tap burst p50 was `62.30 TPS` vs `17.74 TPS` (`3.51×`), and Scroll #42 p50 was `5,518.68 ms` vs `11,823.18 ms` (`2.14×`).
- **Separate single-device `v0.3.0` hillclimb (Pixel 6a, Android 16):** `3.82 ms` p50 `hello` attach (min `3.16 ms`) vs `2,144.0 ms` Appium on the exact same phone (`561×`), `ui.tree` p50 `5.52 ms`, `display.info` `0.81 ms`, `ping` `0.67 ms`. *(Not a 10-phone fleet figure — fleet attach is `218.53 ms` hot / `522.67 ms` cold.)*

---

## 2. 10-Arena Full-Loop Autonomous Agent Speedrun (`v2.1-fair`, N = 4)

![10-Arena v2.1-fair Speedrun](charts/speedrun-v21-fair.svg)

Paired runs on Google Pixel 8a and Samsung Galaxy A36 5G (Android 17), seed `20260412` (FNV-1a checksum `73db61eb`), Appium `3.8.0` / `uiautomator2@8.7.0` (`appium-uiautomator2-server v10.6.6`) with **all short-circuits removed**:

- Split `/actions` `pointerDown → GET /screenshot → pointerMove + pointerUp` enabled for Appium on `slingshot` & `canvas_charge` (Appium passed `slingshot` in `1,485 ms` vs DDP2 `319 ms`, `4.66×`).
- Static 6-pointer single-request `/actions` enabled for Appium on `chord_multitouch` (passed `5/5`, `0` drops).
- Live WebSocket `mobile: startLogsBroadcast` enabled for Appium on `log_storm` (both drivers captured `15,000 / 15,000`, `0%` loss; storm tap delta remained `18.9 ms` vs `2.2 ms`, **`8.6×`**).
- Matched 8 tries with 2-frame velocity + wall-bounce prediction on `moving_target` (both `100%`; DDP2 `2.00 s` vs Appium `10.52 s`, **`5.27×`**).
- **Structural gap (`canvas_charge`):** Even with split `/actions`, Appium's `~700 ms` `GET /screenshot` RTT overshot the narrow `70–85%` sweet spot to `85.35–100.0%` on `9/12` rounds (**`0%` arena pass vs DDP2 `100%`, `12/12` rounds**).

---

## 3. Real Physical USB iPhone 16 Pro (Zero-WDA Native Daemon)

![Real USB iPhone 16 Pro vs Legacy WDA](charts/ios-real-iphone.svg)

Measured on a real physical USB **iPhone 16 Pro (`iOS 26.6`)** with zero WDA control calls over pure-asyncio `usbmuxd`:

- **`v0.5.0 → v0.6.0` pre-warmed display metrics:** `hello` dropped `119.57 ms → 7.54 ms` (`15.9×`), `display.info` dropped `109.82 ms → 5.13 ms` (`22.9×` vs `117.40 ms`), `ping` p50 `0.28 ms`, `ui.tree` `114.68 ms` (`v0.6.0`).
- **Differential UI tree (`ui.tree_diff`):** Unchanged payload `-98.45%` (`140 B`); 1-change delta `-64.4%`.
- **Real USB vs Simulator burst:** Real USB iPhone 16 Pro achieved `36.25 TPS` (1-hop `551.71 ms`, `1.71 ms` transport); iPhone 17 Simulator achieved `89.23 TPS` (`224.1 ms`) and `26.76 ms` bounded `ui.tree` (`31×` faster than legacy WDA `828–864 ms`).
- **iOS 27+ CoreDevice note:** iOS `27.0.1` Linux CoreDevice slots (`iPhone 16 Pro`, `iPhone Air`) are verified online and healthy with zero regressions using an MIT-licensed CoreDevice stack; separate iOS `27.0.1` latency microbenchmarks are not yet published.

---

## 4. Compiled Native Runtime Microbenchmarks

![Compiled Native Runtime Microbenchmarks](charts/rust-runtime-micro.svg)

- **MIT QuickJS sandbox:** `32 MiB` heap, `512 KiB` stack, `64 KiB` source cap, `30 s` hard deadline, zero fs/net/env/`eval()`. Startup p50 is `81 µs` local arm64 / `298 µs` cloud Linux GKE; 100-step loop p50 is `45 µs` local / `142 µs` cloud GKE. (Live HTTP `POST /v1/script` probe: `23.00 ms` HTTP / `5.554 ms` JS execution.)
- **`filter_ui_tree_query`:** Ancestor-preserving pipe-OR filter keeping original `@eN` ref indices: `139.33 µs` (`106,377 B → 347 B`, `-99.7%`) on a 1,000-node tree; `18.0 ms` vs `91.3 ms` (`5.1×`, `-92.7%` payload) in live cloud testing.
- **`damage_settle` (local CPU microbench):** 1080p BGRA `8×8` tile-grid dirty-rect detector in `289.7 µs` (`3,452 fps` — not end-to-end streaming FPS).
- **Declarative capability policy (local CPU microbench):** `94.7 ns/eval` over 200,000 evaluations.
- **Compiled video segment recorder (local bench):** `32 µs` p50 CMAF segment mux vs Python `652 µs` (`20.4×` faster), `13,558.7 seg/s`, `33.67 MiB` vs `124.84 MiB` RSS (`-73.0%`).
- **Windows GPU desktop:** Live end-to-end verification completed on Windows Server 2022 + **NVIDIA Tesla T4** GPU (`3/3` checkpoints in `2m 45s` with Win32 hardware scancodes and DXGI NVENC H.264 capture). NVIDIA **L4** is supported in serverless IaC templates only (no live L4 E2E run recorded).

---

## Explicit Caveats & Threats to Validity

1. **Best-case loopback Appium baseline:** All controlled Android comparisons run against `127.0.0.1:4723` (zero WAN/TLS). This is intentionally conservative and understates network-hop overhead over real WAN deployments.
2. **Legacy `v1.0` single-read `/se/log` vs `v2.1-fair` WS broadcast:** Appium's 33.7% log loss only occurs on a **single post-storm `POST /se/log` read** (10,000-entry ring buffer cap). With `mobile: startLogsBroadcast` WS (or periodic polling), Appium captures `15,000/15,000` (`0%` loss), which is why our `v2.1-fair` table records `100%` parity there.
3. **Multi-pointer chord nuance (`uiautomator2-server v10.6.6`):** Appium passes a **static 6-pointer simultaneous** `/actions` call (`5/5`, `0` drops). However, **2-pointer sequential re-tap** (holding finger 0 while tapping S1..S5) and **cross-request chords** both fail `HTTP 400 InvalidElementStateException`. Also, `DELETE /actions` does not auto-cancel a held pointer after client disconnect.
4. **Honest `tap_accuracy` note in `v2.1-fair`:** DDP2 passed `3/4` (`75%`, 1 Samsung A36 miss) while Appium passed `4/4` (`100%`). DDP2's `v2.1-fair` mean arenas passed is `9.75 ± 0.50` (`p50 = 10.0/10`), reported directly alongside Appium's `9.00 ± 0.00`.
5. **Cross-device iOS baseline:** Legacy Appium `3.9.1` / WDA `16.17.7` numbers were captured on `iPhone 17 Pro` Simulator (`iOS 26.4.1`), whereas native `v0.5.0`/`v0.6.0` daemon numbers were captured on physical USB `iPhone 16 Pro` (`iOS 26.6`). They are labeled separately in both charts and JSON.
6. **Neutral / C-bound microbenchmarks:** Not every operation speeds up dramatically in Rust — already-C-bound tasks (e.g., certain Pillow/SIMD paths) show parity or trade encode time for smaller output size. Only genuine measured figures are included.
7. **Windows GPU desktop:** Live E2E proof ran on **NVIDIA Tesla T4**; **L4** is supported in serverless cloud IaC templates only. No Appium-desktop head-to-head comparison is claimed yet.

---

## Reproducing Charts & Data

```bash
python3 generate_charts.py
python3 -m json.tool data/benchmarks.json > /dev/null
```

See [`METHODOLOGY.md`](METHODOLOGY.md) for the full `duzz-bench` v2.0.0 10-arena spec and audit trail, and [`data/benchmarks.json`](data/benchmarks.json) for the machine-readable dataset.

## Related Links

- **Live Benchmarks Page:** [duzz.ai/benchmarks](https://duzz.ai/benchmarks) · **Appium Comparison:** [duzz.ai/vs/appium](https://duzz.ai/vs/appium)
- **Duzz Devices MCP Hub:** [duzz.ai/devices-mcp](https://duzz.ai/devices-mcp) · **Legal:** [Security](https://duzz.ai/security) · [Privacy Policy](https://duzz.ai/privacy-policy) · [Terms of Use](https://duzz.ai/terms-of-use)

## License

MIT — see [`LICENSE`](LICENSE).

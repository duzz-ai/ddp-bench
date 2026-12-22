# ddp-bench — Reproducible Mobile, Browser & Runtime Agent Benchmarks (`DDP2` vs Appium `3.8.0`, `v2.1-fair`)

[![Interactive Explorer](https://img.shields.io/badge/Interactive_Explorer-duzz--ai.github.io%2Fddp--bench-06B6D4?style=for-the-badge)](https://duzz-ai.github.io/ddp-bench/)
[![Bench Suite](https://img.shields.io/badge/Suite-duzz--bench%20v2.0%20%2F%20v2.1--fair-0EA5E9)](METHODOLOGY.md)
[![Dataset](https://img.shields.io/badge/Data-JSON%20%2B%20CSV-10B981)](data/benchmarks.csv)
[![Protocol](https://img.shields.io/badge/Protocol-duzz--device%2F2-22D3EE)](https://duzz.ai/benchmarks)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

> **Launch the zero-dependency Interactive Benchmark Explorer:** **[`https://duzz-ai.github.io/ddp-bench/`](https://duzz-ai.github.io/ddp-bench/)** — filter all 7 verified benchmark categories, inspect interactive SVG comparisons, expand honest caveats, and download research-ready [`benchmarks.json`](data/benchmarks.json) or [`benchmarks.csv`](data/benchmarks.csv) in 1 click.

**Verified, fair-play multi-platform benchmarks comparing `duzz-device/2` (DDP2 — powering the [Duzz MCP Server](https://github.com/duzz-ai/duzz-mcp) across real Android phones, physical USB iPhones, browsers, and cloud GPU desktops) against best-case loopback Appium `3.8.0` (`127.0.0.1:4723`, `uiautomator2@8.7.0`, `server v10.6.6`), WDA/XCUITest, and WebDriver/CDP — complete with methodology, machine-readable JSON/CSV datasets, SVG charts, and explicit caveats.**

> **No cherry-picking. No vision-only strawmen.** Every measurement comes from deterministic on-device kernel/OS timestamps (`MotionEvent.getEventTime()`, `PointerEvent` / `performance.now()`, `UITouch` / `CACurrentMediaTime()`). When our `v2.1-fair` audit found shortcuts in an earlier Appium driver wrapper, we removed them, gave Appium its strongest honest implementation, and published both the caveats and the rerun.

---

## Why WebDriver Breaks for Autonomous AI Agents (TL;DR)

| Architectural Dimension | Legacy WebDriver / Appium (`127.0.0.1:4723`) | `duzz-device/2` (DDP2) | Measured Impact (`v2.1-fair` & Fleet) |
|---|---|---|---|
| **Transport & Session Lifecycle** | Stateless HTTP/1.1 request-response per step; cold session init rebuilds instrumentation (`2.2 s`) | Persistent multiplexed WebSocket with pre-warmed native daemon | **`4.21×`–`10.07×`** fleet attach (`561×` single Pixel 6a `v0.3.0`) |
| **Stateful Cross-Turn Gestures** | Single-shot `/actions` chains; cross-request holds & 2-finger sequential re-taps fail **`HTTP 400`**; `DELETE /actions` doesn't lift stuck pointers on crash | Native stateful pointer table (`down → observe → move → up`) with automatic disconnect cleanup | **`4.66×` faster** `slingshot` (`0.0 px` vs `10.6–11.3 px` err); crash-safe holds |
| **Closed-Loop Timing (`canvas_charge`)** | `~700 ms` `GET /screenshot` RTT overshoots narrow interactive windows (`9/12` rounds overshot) | Sub-frame event & frame delta primitives (`ui.wait_for`, `reflex.set_rules`, `damage_settle`) | **`100%` (`12/12`) vs `0%` (`3/12`)** arena pass rate |
| **LLM Context / UI Tree Efficiency** | Full raw XML/DOM hierarchies (`441 KB` / `110.3k` est. tokens per speedrun) | Compact structured `@eN` refs + `ui.tree_diff` + server-side `filter_ui_tree_query` | **`-52.5%` speedrun tokens**; **`-92.7%` to `-99.7%`** on diffs & queries |
| **Unified Non-Vision Signals** | Single `POST /se/log` truncates at 10k ring buffer (`33.7%` drop); requires separate WS setup | Built-in push-native logs, network, console errors, crashes & input timing on one timeline | **`0%` drop** by default; **`8.6×` lower** tap jitter during 15k log storm |
| **Cross-Platform Parity** | Separate server stacks (`uiautomator2`, WDA/XCUITest, WebDriver/CDP) with divergent semantics | One protocol across Android, real USB iOS (zero WDA calls), Chrome, macOS & Windows GPU | **`2.02×` faster** E2E (`5.4×` lower variance); **`10/10` vs `4/10`** Chrome |

---

## Headline Results

| Benchmark | Baseline | `duzz-device/2` (DDP2) | Verified Delta |
|---|---|---|---|
| **10-Arena Agent Speedrun (`v2.1-fair`, N=4, Android 17)** | `60.08 s` p50 (`9/10` arenas) | **`29.78 s` p50 (`10/10` p50, `9.75 ± 0.50` mean)** | **`2.02×` faster** (`5.4×` lower std) |
| **LLM UI Tree Tokens (`v2.1-fair`, mean)** | `110,262` tok (`441 KB`) | **`52,427` tok (`210 KB`)** | **`-52.5%` fewer context tokens** |
| **10-Phone Android Fleet Cold Attach (`v0.2.0`, p50)** | `2,200.0 ms` (loopback) | **`218.5 ms` hot / `522.7 ms` cold** | **`10.1×` hot / `4.2×` cold** |
| **Single Pixel 6a Attach (`v0.3.0`, Android 16, p50)** | `2,144.0 ms` (same phone) | **`3.82 ms` (min `3.16 ms`)** | **`561×` faster** *(not a fleet figure)* |
| **10-Phone Android Tap Latency (0 ms hold, p50)** | `66.36 ms` | **`4.21 ms`** | **`15.8×` faster** |
| **10-Phone Android Unicode Input (p50)** | `581.58 ms` | **`14.87 ms`** | **`39.1×` faster** |
| **Real USB iPhone 16 Pro Attach (`iOS 26.6`, `hello`)** | `1,386.2 ms` (WDA Sim)* | **`7.54 ms` (`v0.6.0`, 0 WDA calls)** | **`183.8×` vs legacy WDA*** |
| **Real Chrome 156 10-Arena (`v2.0`)** | `4/10` passed (`16.6 ms` tap) | **`10/10` passed (`0.95 ms` tap)** | **`17.5×` tap, `31.1×` lower moving lag** |
| **Chrome 159 `v0.6.0` Primitives / Live Edge Ready** | `25.27 s` legacy edge ready | **`0.453 ms` `hello` / `6.45 s` edge ready** | **`3.92×` faster ready (`-74.5%`)** |
| **QuickJS Sandbox Startup (p50)** | — | **`81 µs` local / `298 µs` cloud GKE** | **Live HTTP: `23.0 ms` / `5.55 ms` exec** |
| **`filter_ui_tree_query` (1,000 nodes / live prod)** | `91.3 ms` live full tree | **`139.3 µs` bench / `18.0 ms` live** | **`-99.7%` bench / `5.1×` & `-92.7%` live** |
| **`damage_settle` 1080p BGRA / Policy Eval** | — | **`289.7 µs` (`3,452 fps`)* / `94.7 ns/eval`*** | **Local CPU microbench · 0 AGPL/GPL** |

<sub>*See explicit cross-target, local-microbench, and Appium fairness caveats below and in the [Interactive Explorer](https://duzz-ai.github.io/ddp-bench/#caveats).</sub>

---

## 1. 10-Phone Real-Hardware Android Fleet Latency

![10-Phone Android Fleet Latency](charts/android-fleet-latency.svg)

Measured across 10 parallel Android 13, 16, and 17 phones (Samsung & Google Pixel, `68.83 s` wall) against **best-case loopback Appium `3.8.0` (`127.0.0.1:4723`, zero WAN/TLS)**.

- **Android 17 OS-generation discovery:** On Android 17 Pixel hardware, Appium `uiautomator2` collapsed to `33.5–33.9 Hz` on 500 ms sine curves (`2,004–2,019 ms` overrun), while DDP2 held `219–222 Hz` (`6.5×`) in `506–515 ms`.
- **Throughput & jitter:** 20-tap burst p50 was `62.30 TPS` vs `17.74 TPS` (`3.51×`); 35 ms-hold delivery delta was `1.9 ms` vs `17.9 ms` (`9.4×` lower jitter, `0.02 px` error); Scroll #42 p50 was `5,518.68 ms` vs `11,823.18 ms` (`2.14×`).
- **Separate single-device `v0.3.0` hillclimb (Pixel 6a, Android 16):** `3.82 ms` p50 `hello` attach (min `3.16 ms`) vs `2,144.0 ms` Appium on the exact same phone (`561×`), `ui.tree` p50 `5.52 ms` (64 nodes), `display.info` `0.81 ms`, `ping` `0.67 ms`, `ui.wait_for` `18.0 ms`. *(Not a 10-phone fleet figure — 10-phone fleet `v0.2.0` attach is `218.53 ms` hot / `522.67 ms` cold.)*

---

## 2. 10-Arena Full-Loop Autonomous Agent Speedrun (`v2.1-fair`, N = 4)

![10-Arena v2.1-fair Speedrun](charts/speedrun-v21-fair.svg)

Paired runs on Google Pixel 8a and Samsung Galaxy A36 5G (Android 17), seed `20260412` (FNV-1a checksum `73db61eb`), Appium `3.8.0` / `uiautomator2@8.7.0` (`appium-uiautomator2-server v10.6.6`) with **all short-circuits removed**:

- Split `/actions` `pointerDown → GET /screenshot → pointerMove + pointerUp` enabled for Appium on `slingshot` & `canvas_charge` (Appium passed `slingshot` in `1,485 ms` vs DDP2 `319 ms`, `4.66×`).
- Static 6-pointer single-request `/actions` enabled for Appium on `chord_multitouch` (passed `5/5`, `0` drops; cross-request holds & 2-finger sequential re-tap still fail `HTTP 400`).
- Live WebSocket `mobile: startLogsBroadcast` enabled for Appium on `log_storm` (both drivers captured `15,000 / 15,000`, `0%` loss; storm tap delta remained `18.9 ms` vs `2.2 ms`, **`8.6×`**).
- Matched 8 tries with 2-frame velocity + wall-bounce prediction on `moving_target` (both `100%`; DDP2 `2.00 s` vs Appium `10.52 s`, **`5.27×`**).
- **Honest per-arena disclosure (`tap_accuracy`):** DDP2 passed `75%` (`3/4`; 1 Galaxy A36 miss) vs Appium `100%` (`4/4`), while staying `4.70×` faster (`257 ms` vs `1,209 ms`) with `10.4×` lower delivery delta (`2.12 ms` vs `22.00 ms`).
- **Structural gap (`canvas_charge`):** Even with split `/actions`, Appium's `~700 ms` `GET /screenshot` RTT overshot the narrow `70–85%` sweet spot to `85.35–100.0%` on `9/12` rounds (**`0%` arena pass vs DDP2 `100%`, `12/12` rounds**).

---

## 3. Real Physical USB iPhone 16 Pro (Zero-WDA Native Daemon)

![Real USB iPhone 16 Pro vs Legacy WDA](charts/ios-real-iphone.svg)

Measured on a real physical USB **iPhone 16 Pro (`iOS 26.6`)** with zero WDA control calls over pure-asyncio `usbmuxd`:

- **`v0.5.0 → v0.6.0` pre-warmed display metrics:** `hello` dropped `119.57 ms → 7.54 ms` (`15.9×`), `display.info` dropped `117.40 ms → 5.13 ms` (`22.9×`), `ping` p50 `0.28 ms`, `ui.tree` `114.68 ms` (`v0.6.0`).
- **Differential UI tree (`ui.tree_diff`):** Unchanged payload `-98.45%` (`140 B`); 1-change delta `-64.4%`; persistent `reflex.set_rules` armed in `4.56 ms`.
- **Real USB vs Simulator burst:** Real USB iPhone 16 Pro achieved `36.25 TPS` (1-hop `551.71 ms`, `1.71 ms` transport); iPhone 17 Simulator achieved `89.23 TPS` (`224.1 ms`) and `26.76 ms` bounded `ui.tree` (`31×` faster than legacy WDA `828–864 ms`).
- **iOS 27+ CoreDevice note:** `3/3` Linux CoreDevice slots (`iPhone 16 Pro` & `iPhone Air` on `iOS 27.0.1`, `iPad mini A17 Pro` on `iOS 26.1`) are verified online and healthy with zero regressions using an MIT-licensed CoreDevice stack; separate iOS `27.0.1` latency microbenchmarks are not yet published.

---

## 4. Chrome 156/159, Windows Tesla T4 GPU & Compiled Native Runtime Microbenchmarks

![Compiled Native Runtime Microbenchmarks](charts/rust-runtime-micro.svg)

- **Chrome `156` (`v2.0` 10-arena) & Chrome `159` (`v0.6.0` + live cloud):** Chrome 156 scored **`10/10` vs `4/10`** (`0.95 ms` vs `16.60 ms` tap, `7 ms` vs `218 ms` moving-target lag). Chrome `159.0.8154.107` `v0.6.0` measured `0.453 ms` `hello`, `1.86 ms` Shadow DOM + `<iframe>` `ui.tree`, `-99.28%` unchanged `ui.tree_diff` (`93 B`), `0.200 ms` persistent `reflex.set_rules`, `6.45 s` live edge ready (`4.23 s` first frame vs `25.27 s`, `3.92×`), and `14.4 ms` live Console MCP UI tree.
- **MIT QuickJS sandbox:** `32 MiB` heap, `512 KiB` stack, `64 KiB` source cap, `30 s` hard deadline, zero fs/net/env/`eval()`. Startup p50 is `81 µs` local arm64 / `298 µs` cloud Linux GKE; 100-step loop p50 is `45 µs` local / `142 µs` cloud GKE. (Live HTTP `POST /v1/script`: `23.00 ms` HTTP / `5.554 ms` JS execution.)
- **`filter_ui_tree_query`:** Ancestor-preserving pipe-OR filter keeping original `@eN` ref indices: `139.33 µs` (`106,377 B → 347 B`, `-99.7%`) on a 1,000-node tree; `18.0 ms` vs `91.3 ms` (`5.1×`, `-92.7%` payload) in live cloud testing.
- **`damage_settle` & capability policy (local CPU microbenches):** 1080p BGRA `8×8` tile-grid dirty-rect detector in `289.7 µs` (`3,452 fps` equivalent — not end-to-end streaming FPS); declarative capability policy in `94.7 ns/eval` over `200,000` evaluations.
- **Compiled video segment recorder & edge daemon:** `32 µs` p50 CMAF segment mux vs Python `652 µs` (`20.4×`, `13,558.7 seg/s`, `33.67 MiB` vs `124.84 MiB` RSS `-73.0%`); single-binary edge daemon boots in `6.08 ms` (`20.9×`), ready in `24.67 ms` (`23.9×`), idle RSS `8.11–9.97 MiB`.
- **Windows GPU desktop (`Tesla T4` live vs `L4` template-only):** Live end-to-end verification completed on Windows Server 2022 + **NVIDIA Tesla T4** GPU (`PASSED`, `3/3` checkpoints in `2m 45s` / `160.8 s` replay, Win32 hardware VK+scancode chords, DXGI `ddagrab` + `h264_nvenc`; ephemeral VM deleted post-test). NVIDIA **L4** is supported in serverless IaC templates only (no live L4 E2E run recorded). All `17/17` cloud GPU VMs sit `TERMINATED` at **`$0.00/hr` idle**.

---

## Explicit Caveats & Threats to Validity

1. **Best-case loopback Appium baseline:** All controlled Android comparisons run against `127.0.0.1:4723` (zero WAN/TLS). This is intentionally conservative and understates network-hop overhead over real WAN deployments.
2. **Never conflate Pixel 6a `v0.3.0` (`3.82 ms`) with the 10-phone fleet (`v0.2.0`):** The 10-phone parallel fleet measured `218.53 ms` hot / `522.67 ms` cold attach (`10.07×` / `4.21×`). `3.82 ms` vs `2,144.0 ms` (`561×`) is a separate single-device Google Pixel 6a (Android 16) `v0.3.0` hillclimb.
3. **Legacy `v1.0` single-read `/se/log` vs `v2.1-fair` WS broadcast:** Appium's 33.72% log loss only occurs on a **single post-storm `POST /se/log` read** (10,000-entry ring buffer cap). With `mobile: startLogsBroadcast` WS (or periodic polling), Appium captures `15,000/15,000` (`0%` loss), which is why our `v2.1-fair` table records `100%` parity there.
4. **Multi-pointer chord nuance (`uiautomator2-server v10.6.6`):** Appium passes a **static 6-pointer simultaneous** `/actions` call (`5/5`, `0` drops). However, **2-pointer sequential re-tap** (holding finger 0 while tapping S1..S5) and **cross-request chords** both fail `HTTP 400 InvalidElementStateException`. Also, `DELETE /actions` does not auto-cancel a held pointer after client disconnect.
5. **Honest `tap_accuracy` note in `v2.1-fair`:** DDP2 passed `3/4` (`75%`, 1 Samsung A36 miss) while Appium passed `4/4` (`100%`). DDP2's `v2.1-fair` mean arenas passed is `9.75 ± 0.50` (`p50 = 10.0/10`), reported directly alongside Appium's `9.00 ± 0.00`.
6. **Cross-device iOS baseline & iOS 27.0.1 scope:** Legacy Appium `3.9.1` / WDA `16.17.7` numbers were captured on `iPhone 17 Pro` Simulator (`iOS 26.4.1`), whereas native `v0.5.0`/`v0.6.0` daemon numbers were captured on physical USB `iPhone 16 Pro` (`iOS 26.6`). iOS `27.0.1` Linux CoreDevice slots are verified online/healthy without separate published latency microbenchmarks.
7. **Windows GPU desktop & serverless boot:** Live E2E proof ran on **NVIDIA Tesla T4**; **L4** is supported in serverless cloud IaC templates only. GCE `instances.suspend/resume` (`~7–12.5 s`) is CPU+KVM-only (GPU cold boot is `~35–59 s`). No Appium-desktop head-to-head comparison is claimed.

---

## Reproducing Charts, CSV & Local Interactive Explorer

Zero external dependencies — pure Python 3 standard library only:

```bash
# Regenerate all 4 SVG charts, export data/benchmarks.csv, and sync docs/
python3 generate_charts.py

# Export data/benchmarks.csv (and sync docs/benchmarks.{json,csv}) only
python3 generate_charts.py --csv

# Validate JSON & preview the interactive explorer locally
python3 -m json.tool data/benchmarks.json > /dev/null
python3 -m http.server -d docs 8080
```

See [`METHODOLOGY.md`](METHODOLOGY.md) for the full `duzz-bench` v2.0.0 10-arena specification and audit trail, [`data/benchmarks.json`](data/benchmarks.json) for the structured JSON dataset, and [`data/benchmarks.csv`](data/benchmarks.csv) for Excel / Google Sheets / Pandas analysis.

---

## Citation (BibTeX)

```bibtex
@misc{duzz2026ddpbench,
  title        = {ddp-bench: Reproducible Multi-Platform Agent Benchmark Suite (duzz-device/2 vs Appium 3.8.0, v2.1-fair)},
  author       = {{DUZZ AI}},
  year         = {2026},
  howpublished = {\url{https://github.com/duzz-ai/ddp-bench}},
  note         = {Interactive Explorer: https://duzz-ai.github.io/ddp-bench/ (Seed 20260412, FNV-1a 73db61eb)}
}
```

## Related Links

- **Interactive Benchmark Explorer:** [duzz-ai.github.io/ddp-bench](https://duzz-ai.github.io/ddp-bench/)
- **Public Duzz MCP Server:** [github.com/duzz-ai/duzz-mcp](https://github.com/duzz-ai/duzz-mcp)
- **Live Benchmarks Page:** [duzz.ai/benchmarks](https://duzz.ai/benchmarks) · **Appium Comparison:** [duzz.ai/vs/appium](https://duzz.ai/vs/appium)
- **Duzz Devices MCP Hub:** [duzz.ai/devices-mcp](https://duzz.ai/devices-mcp) · **Legal:** [Security](https://duzz.ai/security) · [Privacy Policy](https://duzz.ai/privacy-policy) · [Terms of Use](https://duzz.ai/terms-of-use)

## License

MIT — see [`LICENSE`](LICENSE).

#!/usr/bin/env python3
"""Generate publication-grade, mathematically honest SVG charts from data/benchmarks.json.

Zero external dependencies — pure Python 3.
Usage: python3 generate_charts.py
"""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "data" / "benchmarks.json").read_text(encoding="utf-8"))
OUT = ROOT / "charts"
OUT.mkdir(parents=True, exist_ok=True)

BG = "#0F172A"
CARD = "#111C33"
BORDER = "#24344F"
GRID = "#1E2D47"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"
APPIUM = "#64748B"
APPIUM_HI = "#94A3B8"
DDP2 = "#22D3EE"
DDP2_ALT = "#34D399"
WARN = "#F59E0B"
BAD = "#F87171"
FONT = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def svg_header(w: int, h: int, title: str, subtitle: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(title)}">',
        "<defs>",
        '  <linearGradient id="ddpGrad" x1="0" y1="0" x2="1" y2="0">',
        '    <stop offset="0%" stop-color="#06B6D4"/>',
        '    <stop offset="100%" stop-color="#22D3EE"/>',
        "  </linearGradient>",
        '  <linearGradient id="greenGrad" x1="0" y1="0" x2="1" y2="0">',
        '    <stop offset="0%" stop-color="#10B981"/>',
        '    <stop offset="100%" stop-color="#34D399"/>',
        "  </linearGradient>",
        "</defs>",
        f'<rect x="0" y="0" width="{w}" height="{h}" rx="16" fill="{BG}"/>',
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="15" fill="none" stroke="{BORDER}" stroke-width="1.5"/>',
        f'<text x="36" y="42" fill="{TEXT}" font-family="{FONT}" font-size="21" font-weight="700">{esc(title)}</text>',
        f'<text x="36" y="66" fill="{MUTED}" font-family="{FONT}" font-size="13">{esc(subtitle)}</text>',
    ]


def svg_footer(w: int, h: int, footnote: str) -> list[str]:
    return [
        f'<line x1="36" y1="{h - 42}" x2="{w - 36}" y2="{h - 42}" stroke="{BORDER}" stroke-width="1"/>',
        f'<text x="36" y="{h - 20}" fill="{MUTED}" font-family="{FONT}" font-size="11">{esc(footnote)}</text>',
        f'<text x="{w - 36}" y="{h - 20}" fill="{DDP2}" font-family="{FONT}" font-size="11" font-weight="600" text-anchor="end">duzz-ai/ddp-bench</text>',
        "</svg>",
    ]


def chart_android_fleet() -> None:
    m = DATA["android_fleet_v1"]["metrics"]
    rows = [
        ("Cold Session Attach (hot DDP2)", m["cold_attach_ms_p50"]["appium"], m["cold_attach_ms_p50"]["ddp2_hot"], "ms", "10.1x"),
        ("Tap Latency (0 ms hold)", m["tap_0ms_ms_p50"]["appium"], m["tap_0ms_ms_p50"]["ddp2"], "ms", "15.8x"),
        ("Unicode Input ('Duzz ⚡ 2026')", m["unicode_input_ms_p50"]["appium"], m["unicode_input_ms_p50"]["ddp2"], "ms", "39.1x"),
        ("Reaction Tree (600 ms gate)", m["reaction_tree_ms_p50"]["appium"], m["reaction_tree_ms_p50"]["ddp2"], "ms", "4.1x"),
        ("Tap During 15k Log Storm", m["storm_tap_ms_p50"]["appium"], m["storm_tap_ms_p50"]["ddp2"], "ms", "1.7x"),
    ]
    w, h = 920, 470
    out = svg_header(
        w,
        h,
        "10-Phone Android Fleet Latency (p50, Lower Is Better)",
        "Android 13 / 16 / 17 (Samsung & Google Pixel) — Best-case loopback Appium 3.8.0 vs duzz-device/2 v0.2.0",
    )
    out += [
        f'<rect x="612" y="28" width="12" height="12" rx="3" fill="{APPIUM}"/>',
        f'<text x="630" y="39" fill="{MUTED}" font-family="{FONT}" font-size="12">Appium 3.8.0 (loopback)</text>',
        f'<rect x="786" y="28" width="12" height="12" rx="3" fill="url(#ddpGrad)"/>',
        f'<text x="804" y="39" fill="{TEXT}" font-family="{FONT}" font-size="12" font-weight="600">DDP2</text>',
    ]
    label_x, bar_x, bar_max = 36, 260, 470
    y0, row_h = 108, 62
    for i, (label, app_val, ddp_val, unit, speedup) in enumerate(rows):
        y = y0 + i * row_h
        max_v = max(app_val, ddp_val)
        app_w = max(4, bar_max * (app_val / max_v))
        ddp_w = max(4, bar_max * (ddp_val / max_v))
        out += [
            f'<rect x="{label_x - 8}" y="{y - 12}" width="{w - 56}" height="52" rx="8" fill="{CARD}"/>',
            f'<text x="{label_x + 4}" y="{y + 18}" fill="{TEXT}" font-family="{FONT}" font-size="13" font-weight="600">{esc(label)}</text>',
            f'<rect x="{bar_x}" y="{y - 3}" width="{app_w:.1f}" height="15" rx="4" fill="{APPIUM}"/>',
            f'<text x="{bar_x + app_w + 8:.1f}" y="{y + 9}" fill="{APPIUM_HI}" font-family="{FONT}" font-size="11.5">{app_val:,.2f} {unit}</text>',
            f'<rect x="{bar_x}" y="{y + 16}" width="{ddp_w:.1f}" height="15" rx="4" fill="url(#ddpGrad)"/>',
            f'<text x="{bar_x + ddp_w + 8:.1f}" y="{y + 28}" fill="{DDP2}" font-family="{FONT}" font-size="11.5" font-weight="700">{ddp_val:,.2f} {unit}</text>',
            f'<rect x="810" y="{y + 1}" width="64" height="24" rx="12" fill="#0E3A4A" stroke="#164E63" stroke-width="1"/>',
            f'<text x="842" y="{y + 17}" fill="{DDP2}" font-family="{FONT}" font-size="12" font-weight="700" text-anchor="middle">{esc(speedup)}</text>',
        ]
    out += svg_footer(
        w,
        h,
        "Per-row scale (0 to row max). Cold push+boot+attach DDP2 = 522.67 ms (4.2x). Separate Pixel 6a v0.3.0 hello = 3.82 ms vs 2,144 ms (561x). Loopback Appium :4723.",
    )
    (OUT / "android-fleet-latency.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


def chart_speedrun_v21_fair() -> None:
    arenas = DATA["speedrun_v21_fair"]["per_arena_wall_ms_p50"]
    w, h = 960, 620
    out = svg_header(
        w,
        h,
        "10-Arena Autonomous Agent Speedrun — v2.1-fair Audited (N = 4 Paired Trials)",
        "Pixel 8a & Galaxy A36 (Android 17) — Appium 3.8.0 / uiautomator2@8.7.0 (no short-circuits) vs duzz-device/2 v0.4.0",
    )
    cards = [
        ("E2E Speedrun Wall (p50)", "29.78 s vs 60.08 s", "2.02x faster  |  5.4x lower std", DDP2),
        ("UI Tree Tokens (mean)", "52.4k vs 110.3k tok", "-52.5% LLM context bytes", DDP2_ALT),
        ("canvas_charge (12 rounds)", "100% vs 0%", "Appium ~700 ms shot RTT overshoots", WARN),
    ]
    cw, gap = 284, 18
    for i, (ctitle, cval, csub, col) in enumerate(cards):
        cx = 36 + i * (cw + gap)
        out += [
            f'<rect x="{cx}" y="88" width="{cw}" height="82" rx="10" fill="{CARD}" stroke="{BORDER}" stroke-width="1"/>',
            f'<text x="{cx + 16}" y="110" fill="{MUTED}" font-family="{FONT}" font-size="11.5" font-weight="600">{esc(ctitle)}</text>',
            f'<text x="{cx + 16}" y="138" fill="{col}" font-family="{FONT}" font-size="22" font-weight="700">{esc(cval)}</text>',
            f'<text x="{cx + 16}" y="157" fill="{MUTED}" font-family="{FONT}" font-size="11">{esc(csub)}</text>',
        ]

    out += [
        f'<text x="36" y="202" fill="{TEXT}" font-family="{FONT}" font-size="14" font-weight="700">Per-Arena Wall Time (p50 ms, Lower Is Better — Shared 0–20s Linear Axis)</text>',
        f'<rect x="650" y="191" width="12" height="12" rx="3" fill="{APPIUM}"/>',
        f'<text x="668" y="202" fill="{MUTED}" font-family="{FONT}" font-size="11.5">Fair Appium 3.8.0 (9/10 p50)</text>',
        f'<rect x="836" y="191" width="12" height="12" rx="3" fill="url(#ddpGrad)"/>',
        f'<text x="854" y="202" fill="{TEXT}" font-family="{FONT}" font-size="11.5" font-weight="600">DDP2 (10/10 p50)</text>',
    ]
    max_ms, bar_x, bar_max, y0, row_h = 20000.0, 226, 614, 222, 34
    for tick in [0, 5000, 10000, 15000, 20000]:
        tx = bar_x + bar_max * (tick / max_ms)
        out += [
            f'<line x1="{tx:.1f}" y1="{y0 - 6}" x2="{tx:.1f}" y2="{y0 + len(arenas) * row_h - 4}" stroke="{GRID}" stroke-width="1"/>',
            f'<text x="{tx:.1f}" y="{y0 + len(arenas) * row_h + 12}" fill="{MUTED}" font-family="{FONT}" font-size="10.5" text-anchor="middle">{tick // 1000}s</text>',
        ]
    for i, a in enumerate(arenas):
        y = y0 + i * row_h
        aw = max(3, bar_max * (a["appium_ms"] / max_ms))
        dw = max(3, bar_max * (a["ddp2_ms"] / max_ms))
        note = " (0% pass)" if a["appium_pass_pct"] == 0 else (f" (DDP2 {a['ddp2_pass_pct']}%)" if a["ddp2_pass_pct"] < 100 else "")
        out += [
            f'<text x="36" y="{y + 15}" fill="{TEXT}" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5">{esc(a["arena"])}{esc(note)}</text>',
            f'<rect x="{bar_x}" y="{y + 1}" width="{aw:.1f}" height="11" rx="3" fill="{BAD if a["appium_pass_pct"] == 0 else APPIUM}"/>',
            f'<rect x="{bar_x}" y="{y + 14}" width="{dw:.1f}" height="11" rx="3" fill="url(#ddpGrad)"/>',
            f'<text x="{bar_x + bar_max + 12}" y="{y + 11}" fill="{BAD if a["appium_pass_pct"] == 0 else APPIUM_HI}" font-family="{FONT}" font-size="10.5">{a["appium_ms"]:,.0f} ms</text>',
            f'<text x="{bar_x + bar_max + 12}" y="{y + 24}" fill="{DDP2}" font-family="{FONT}" font-size="10.5" font-weight="700">{a["ddp2_ms"]:,.0f} ms</text>',
        ]
    out += svg_footer(
        w,
        h,
        "Loopback Appium :4723 passes log_storm (WS), slingshot (split /actions), static 6-ptr chord (cross-turn fails HTTP 400). Mean passed: DDP2 9.75 vs Appium 9.00. Seed 20260412.",
    )
    (OUT / "speedrun-v21-fair.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


def chart_ios_real_iphone() -> None:
    leg = DATA["ios_real_iphone"]["legacy_wda_simulator_baseline"]
    v05 = DATA["ios_real_iphone"]["real_iphone_16_pro_v05"]
    v06 = DATA["ios_real_iphone"]["real_iphone_16_pro_v06"]
    w, h = 920, 470
    out = svg_header(
        w,
        h,
        "iOS Native Zero-WDA Daemon vs Legacy Appium/WDA",
        "Real Physical USB iPhone 16 Pro (iOS 26.6, 0 WDA control calls) vs Legacy Appium 3.9.1 / WDA 16.17.7 (Simulator baseline)*",
    )
    out += [
        f'<rect x="572" y="28" width="12" height="12" rx="3" fill="{APPIUM}"/>',
        f'<text x="590" y="39" fill="{MUTED}" font-family="{FONT}" font-size="11.5">Legacy WDA / v0.5.0</text>',
        f'<rect x="742" y="28" width="12" height="12" rx="3" fill="url(#greenGrad)"/>',
        f'<text x="760" y="39" fill="{TEXT}" font-family="{FONT}" font-size="11.5" font-weight="600">Native Daemon (v0.6.0)</text>',
    ]
    rows = [
        ("Session Attach (hello)", leg["session_attach_ms"], v06["session_attach_ms"], "ms", "183.8x", "Legacy WDA"),
        ("display.info (pre-opt vs v0.6.0)", 117.40, v06["display_info_ms"], "ms", "22.9x", "v0.5.0 USB"),
        ("Transport Ping (p50)", leg["ping_ms_p50"], v06["ping_ms_p50"], "ms", "170.3x", "Legacy WDA"),
        ("ui.tree (p50, bounded AX + OCR)", leg["ui_tree_ms_p50"], v06["ui_tree_ms_p50"], "ms", "7.5x", "Legacy WDA"),
        ("20-Tap Burst Throughput (TPS)", 4.64, v05["tap_burst_20_tps"], "TPS", "7.8x", "Seq. 5-tap*"),
    ]
    label_x, bar_x, bar_max, y0, row_h = 36, 290, 440, 108, 62
    for i, (label, base_v, new_v, unit, badge, base_lbl) in enumerate(rows):
        y = y0 + i * row_h
        max_v = max(base_v, new_v)
        bw = max(4, bar_max * (base_v / max_v))
        nw = max(4, bar_max * (new_v / max_v))
        higher_better = unit == "TPS"
        out += [
            f'<rect x="{label_x - 8}" y="{y - 12}" width="{w - 56}" height="52" rx="8" fill="{CARD}"/>',
            f'<text x="{label_x + 4}" y="{y + 12}" fill="{TEXT}" font-family="{FONT}" font-size="12.5" font-weight="600">{esc(label)}</text>',
            f'<text x="{label_x + 4}" y="{y + 28}" fill="{MUTED}" font-family="{FONT}" font-size="10.5">vs {esc(base_lbl)}{" (higher is better)" if higher_better else " (lower is better)"}</text>',
            f'<rect x="{bar_x}" y="{y - 3}" width="{bw:.1f}" height="15" rx="4" fill="{APPIUM}"/>',
            f'<text x="{bar_x + bw + 8:.1f}" y="{y + 9}" fill="{APPIUM_HI}" font-family="{FONT}" font-size="11.5">{base_v:,.2f} {unit}</text>',
            f'<rect x="{bar_x}" y="{y + 16}" width="{nw:.1f}" height="15" rx="4" fill="url(#greenGrad)"/>',
            f'<text x="{bar_x + nw + 8:.1f}" y="{y + 28}" fill="{DDP2_ALT}" font-family="{FONT}" font-size="11.5" font-weight="700">{new_v:,.2f} {unit}</text>',
            f'<rect x="810" y="{y + 1}" width="64" height="24" rx="12" fill="#0B3B2E" stroke="#14532D" stroke-width="1"/>',
            f'<text x="842" y="{y + 17}" fill="{DDP2_ALT}" font-family="{FONT}" font-size="12" font-weight="700" text-anchor="middle">{esc(badge)}</text>',
        ]
    out += svg_footer(
        w,
        h,
        "*Cross-device caveat: Legacy WDA baseline ran on iPhone 17 Pro Sim (iOS 26.4.1). Seq. 5-tap ref = 4.64 TPS. Real USB iOS 26.6 burst = 36.25 TPS; iOS 27.0.1 slots online (no microbench yet).",
    )
    (OUT / "ios-real-iphone.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


def chart_rust_micro() -> None:
    """Mathematically exact 2x2 grid — every bar uses its own honest, explicitly labeled unit scale."""
    w, h = 920, 446
    out = svg_header(
        w,
        h,
        "Compiled Native Runtime Microbenchmarks (0 AGPL / GPL Crates)",
        "Each bar compares matching units strictly inside its own sub-scale (local release benches paired with live cloud metrics)",
    )
    tiles = [
        (
            "QuickJS Sandbox (Startup & 100-Step)",
            "81 us",
            "Axis: 0 to 300 us (lower is better)",
            [
                ("Local arm64 startup", 81, 300, "81 us", DDP2),
                ("Local 100-step loop", 45, 300, "45 us", DDP2_ALT),
                ("Cloud GKE startup", 298, 300, "298 us", APPIUM_HI),
                ("Cloud 100-step loop", 142, 300, "142 us", DDP2_ALT),
            ],
        ),
        (
            "UI Tree Query Filter (filter_ui_tree_query)",
            "5.1x live",
            "Axis: 0 to 100 ms live | 1k-node bench = 139.3 us (-99.7%)",
            [
                ("Live full /v1/ui-tree", 91.3, 100, "91.3 ms", APPIUM),
                ("Live ?query= filter", 18.0, 100, "18.0 ms (-92.7%)", DDP2),
                ("Local 1k-node kernel", 0.14, 100, "139.3 us", DDP2_ALT),
            ],
        ),
        (
            "Dirty-Rect Settle & Policy Eval",
            "94.7 ns",
            "Axis: 0 to 300 us (1,000 policy evals = 94.7 us)",
            [
                ("1080p BGRA 8x8 settle", 289.7, 300, "289.7 us (3,452 fps)", DDP2),
                ("1,000 policy evals", 94.7, 300, "94.7 us (94.7 ns ea)", DDP2_ALT),
            ],
        ),
        (
            "Video Segment Recorder (CMAF Mux)",
            "20.4x",
            "Matching units per pair (latency us | peak RSS MiB)",
            [
                ("Python mux (p50)", 652, 652, "652 us", APPIUM),
                ("Native mux (p50)", 32, 652, "32 us (13.6k seg/s)", DDP2_ALT),
                ("Python peak RSS", 124.84, 124.84, "124.8 MiB", APPIUM),
                ("Native peak RSS", 33.67, 124.84, "33.7 MiB (-73%)", DDP2),
            ],
        ),
    ]
    tw, th = 414, 152
    positions = [(36, 90), (470, 90), (36, 256), (470, 256)]
    for (title, hero, sub, bars), (tx, ty) in zip(tiles, positions):
        out += [
            f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="1"/>',
            f'<text x="{tx + 18}" y="{ty + 25}" fill="{TEXT}" font-family="{FONT}" font-size="12.5" font-weight="700">{esc(title)}</text>',
            f'<text x="{tx + tw - 18}" y="{ty + 27}" fill="{DDP2}" font-family="{FONT}" font-size="17" font-weight="700" text-anchor="end">{esc(hero)}</text>',
            f'<text x="{tx + 18}" y="{ty + 42}" fill="{MUTED}" font-family="{FONT}" font-size="10">{esc(sub)}</text>',
        ]
        step = 23 if len(bars) == 4 else 28
        by0 = ty + 56
        for j, (blabel, val, vmax, vtext, col) in enumerate(bars):
            by = by0 + j * step
            bw = max(4, 150 * (val / vmax))
            out += [
                f'<text x="{tx + 18}" y="{by + 10.5}" fill="{MUTED}" font-family="{FONT}" font-size="10.2">{esc(blabel)}</text>',
                f'<rect x="{tx + 148}" y="{by}" width="{bw:.1f}" height="12" rx="3" fill="{col}"/>',
                f'<text x="{tx + 154 + bw:.1f}" y="{by + 10}" fill="{TEXT}" font-family="{FONT}" font-size="10.2" font-weight="600">{esc(vtext)}</text>',
            ]
    out += svg_footer(
        w,
        h,
        "QuickJS enforces 32 MiB heap, 512 KiB stack, 64 KiB source, 30s deadline, zero fs/net/env/eval. damage_settle & policy eval are local CPU microbenchmarks.",
    )
    (OUT / "rust-runtime-micro.svg").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    chart_android_fleet()
    chart_speedrun_v21_fair()
    chart_ios_real_iphone()
    chart_rust_micro()
    print("Generated 4 SVG charts in", OUT)

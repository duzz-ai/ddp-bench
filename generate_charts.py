#!/usr/bin/env python3
"""Generate publication-grade, mathematically honest SVG charts, CSV export, and synced docs data from data/benchmarks.json.

Zero external dependencies — pure Python 3 stdlib only.
Usage:
  python3 generate_charts.py            # Generate SVGs + data/benchmarks.csv + sync docs/
  python3 generate_charts.py --csv      # Export data/benchmarks.csv + sync docs/ only
  python3 generate_charts.py --charts   # Generate charts/*.svg only
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "benchmarks.json"
CSV_PATH = ROOT / "data" / "benchmarks.csv"
DOCS_DIR = ROOT / "docs"
OUT = ROOT / "charts"

DATA = json.loads(DATA_PATH.read_text(encoding="utf-8"))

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

CSV_COLUMNS = [
    "category",
    "suite",
    "target",
    "metric",
    "unit",
    "direction",
    "baseline_label",
    "baseline_value",
    "ddp2_label",
    "ddp2_value",
    "speedup_or_delta",
    "baseline_pass_pct",
    "ddp2_pass_pct",
    "caveat",
]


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
        ("display.info (pre-opt vs v0.6.0)", v05["display_info_pre_opt_ms"], v06["display_info_ms"], "ms", "22.9x", "v0.5.0 USB"),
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


def build_csv_rows(data: dict) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []

    def add(
        category: str,
        suite: str,
        target: str,
        metric: str,
        unit: str,
        direction: str,
        baseline_label: str,
        baseline_value: object,
        ddp2_label: str,
        ddp2_value: object,
        speedup_or_delta: str,
        baseline_pass_pct: object = "",
        ddp2_pass_pct: object = "",
        caveat: str = "",
    ) -> None:
        rows.append(
            {
                "category": category,
                "suite": suite,
                "target": target,
                "metric": metric,
                "unit": unit,
                "direction": direction,
                "baseline_label": baseline_label,
                "baseline_value": baseline_value,
                "ddp2_label": ddp2_label,
                "ddp2_value": ddp2_value,
                "speedup_or_delta": speedup_or_delta,
                "baseline_pass_pct": baseline_pass_pct,
                "ddp2_pass_pct": ddp2_pass_pct,
                "caveat": caveat,
            }
        )

    # 1. 10-Arena v2.1-fair Speedrun
    sr = data["speedrun_v21_fair"]
    s = sr["summary"]
    sr_target = "Pixel 8a & Galaxy A36 5G (Android 17, N=4 paired)"
    add(
        "speedrun_v21_fair", "v2.1-fair", sr_target, "speedrun_wall_p50", "s", "lower_is_better",
        "Appium 3.8.0 (loopback)", s["speedrun_wall_s_p50"]["appium"],
        "DDP2 v0.4.0", s["speedrun_wall_s_p50"]["ddp2"],
        f"{s['speedrun_wall_s_p50']['speedup']}x faster",
        90.0, 100.0,
        "Best-case loopback Appium 127.0.0.1:4723; mean 60.56+-5.15s vs 29.81+-0.95s (5.4x lower std).",
    )
    add(
        "speedrun_v21_fair", "v2.1-fair", sr_target, "arenas_passed_p50", "arenas/10", "higher_is_better",
        "Appium 3.8.0 (loopback)", s["arenas_passed_p50"]["appium"],
        "DDP2 v0.4.0", s["arenas_passed_p50"]["ddp2"],
        "+1.0 arena p50",
        90.0, 97.5,
        "Mean arenas passed: DDP2 9.75+-0.50 (3x 10/10, 1x 9/10) vs Appium 9.00+-0.00 (4x 9/10).",
    )
    add(
        "speedrun_v21_fair", "v2.1-fair", sr_target, "cold_attach_p50", "ms", "lower_is_better",
        "Appium 3.8.0 (loopback)", s["cold_attach_ms_p50"]["appium"],
        "DDP2 v0.4.0", s["cold_attach_ms_p50"]["ddp2"],
        f"{s['cold_attach_ms_p50']['speedup']}x faster",
        "", "", "Best-case loopback Appium 127.0.0.1:4723.",
    )
    add(
        "speedrun_v21_fair", "v2.1-fair", sr_target, "ui_tree_payload_bytes_mean", "bytes", "lower_is_better",
        "Appium 3.8.0 (loopback)", s["ui_tree_payload_bytes_mean"]["appium"],
        "DDP2 v0.4.0", s["ui_tree_payload_bytes_mean"]["ddp2"],
        f"-{s['ui_tree_payload_bytes_mean']['reduction_pct']}%",
    )
    add(
        "speedrun_v21_fair", "v2.1-fair", sr_target, "ui_tree_est_tokens_mean", "tokens", "lower_is_better",
        "Appium 3.8.0 (loopback)", s["ui_tree_est_tokens_mean"]["appium"],
        "DDP2 v0.4.0", s["ui_tree_est_tokens_mean"]["ddp2"],
        f"-{s['ui_tree_est_tokens_mean']['reduction_pct']}%",
    )
    add(
        "speedrun_v21_fair", "v2.1-fair", sr_target, "total_rpc_calls_mean", "rpcs", "lower_is_better",
        "Appium 3.8.0 (loopback)", s["total_rpc_calls_mean"]["appium"],
        "DDP2 v0.4.0", s["total_rpc_calls_mean"]["ddp2"],
        f"{s['total_rpc_calls_mean']['appium'] / s['total_rpc_calls_mean']['ddp2']:.2f}x fewer",
    )
    add(
        "speedrun_v21_fair", "v2.1-fair", sr_target, "storm_tap_delta_p50", "ms", "lower_is_better",
        "Appium 3.8.0 (WS broadcast)", s["storm_tap_delta_ms_p50"]["appium"],
        "DDP2 v0.4.0", s["storm_tap_delta_ms_p50"]["ddp2"],
        f"{s['storm_tap_delta_ms_p50']['appium'] / s['storm_tap_delta_ms_p50']['ddp2']:.1f}x lower",
        100.0, 100.0,
        "Both capture 15,000/15,000 logs with Appium WS mobile: startLogsBroadcast enabled.",
    )
    for a in sr["per_arena_wall_ms_p50"]:
        ratio = a["appium_ms"] / a["ddp2_ms"] if a["ddp2_ms"] else 0
        delta = f"{ratio:.2f}x faster" if ratio >= 1.0 else f"{a['ddp2_ms'] / a['appium_ms']:.2f}x slower"
        add(
            "speedrun_v21_fair", "v2.1-fair", sr_target, f"arena_{a['arena']}_wall_p50", "ms", "lower_is_better",
            "Appium 3.8.0 (loopback)", a["appium_ms"],
            "DDP2 v0.4.0", a["ddp2_ms"],
            delta, a["appium_pass_pct"], a["ddp2_pass_pct"],
            a.get("note", a.get("detail", "")),
        )

    # 2. 10-Phone Android Fleet
    af = data["android_fleet_v1"]["metrics"]
    af_target = "10 physical Android phones (Android 13/16/17, Samsung + Pixel)"
    add(
        "android_fleet_v1", "v1.0-fleet", af_target, "cold_attach_hot_p50", "ms", "lower_is_better",
        "Appium 3.8.0 (loopback)", af["cold_attach_ms_p50"]["appium"],
        "DDP2 v0.2.0 (hot)", af["cold_attach_ms_p50"]["ddp2_hot"],
        f"{af['cold_attach_ms_p50']['speedup_hot']}x faster",
        "", "", "10-phone fleet v0.2.0 hot attach. Separate single Pixel 6a v0.3.0 hello is 3.82 ms.",
    )
    add(
        "android_fleet_v1", "v1.0-fleet", af_target, "cold_attach_push_boot_p50", "ms", "lower_is_better",
        "Appium 3.8.0 (loopback)", af["cold_attach_ms_p50"]["appium"],
        "DDP2 v0.2.0 (cold push+boot)", af["cold_attach_ms_p50"]["ddp2_cold"],
        f"{af['cold_attach_ms_p50']['speedup_cold']}x faster",
        "", "", "Full cold push+boot+attach across 10 phones in parallel (68.83 s wall).",
    )
    add(
        "android_fleet_v1", "v1.0-fleet", af_target, "ping_p50", "ms", "lower_is_better",
        "", "", "DDP2 v0.2.0", af["ping_ms_p50"]["ddp2"], "",
    )
    add(
        "android_fleet_v1", "v1.0-fleet", af_target, "tap_0ms_hold_p50", "ms", "lower_is_better",
        "Appium 3.8.0 (loopback)", af["tap_0ms_ms_p50"]["appium"],
        "DDP2 v0.2.0", af["tap_0ms_ms_p50"]["ddp2"],
        f"{af['tap_0ms_ms_p50']['speedup']}x faster",
        "", "", "50 taps across 10 phones (p95: 8.69 ms vs 102.97 ms).",
    )
    add(
        "android_fleet_v1", "v1.0-fleet", af_target, "tap_35ms_hold_p50", "ms", "lower_is_better",
        "Appium 3.8.0 (loopback)", af["tap_35ms_ms_p50"]["appium"],
        "DDP2 v0.2.0", af["tap_35ms_ms_p50"]["ddp2"],
        f"{af['tap_35ms_ms_p50']['speedup']}x faster",
        "", "", "On-device delivery delta 1.9 ms vs 17.9 ms (9.4x lower jitter; 0.02 px err).",
    )
    add(
        "android_fleet_v1", "v1.0-fleet", af_target, "unicode_input_p50", "ms", "lower_is_better",
        "Appium 3.8.0 (loopback)", af["unicode_input_ms_p50"]["appium"],
        "DDP2 v0.2.0", af["unicode_input_ms_p50"]["ddp2"],
        f"{af['unicode_input_ms_p50']['speedup']}x faster",
    )
    add(
        "android_fleet_v1", "v1.0-fleet", af_target, "reaction_tree_p50", "ms", "lower_is_better",
        "Appium 3.8.0 (loopback)", af["reaction_tree_ms_p50"]["appium"],
        "DDP2 v0.2.0", af["reaction_tree_ms_p50"]["ddp2"],
        f"{af['reaction_tree_ms_p50']['speedup']}x faster",
    )
    add(
        "android_fleet_v1", "v1.0-fleet", af_target, "storm_tap_p50", "ms", "lower_is_better",
        "Appium 3.8.0 (loopback)", af["storm_tap_ms_p50"]["appium"],
        "DDP2 v0.2.0", af["storm_tap_ms_p50"]["ddp2"],
        f"{af['storm_tap_ms_p50']['speedup']}x faster",
    )
    add(
        "android_fleet_v1", "v1.0-fleet", af_target, "burst_20_tap_tps_p50", "TPS", "higher_is_better",
        "Appium 3.8.0 (loopback)", af["burst_20_tap_tps_p50"]["appium"],
        "DDP2 v0.2.0", af["burst_20_tap_tps_p50"]["ddp2"],
        f"{af['burst_20_tap_tps_p50']['speedup']}x higher",
    )
    add(
        "android_fleet_v1", "v1.0-fleet", af_target, "sine_curve_500ms_hz_p50", "Hz", "higher_is_better",
        "Appium 3.8.0 (loopback)", af["sine_curve_500ms_hz_p50"]["appium"],
        "DDP2 v0.2.0", af["sine_curve_500ms_hz_p50"]["ddp2"],
        f"{af['sine_curve_500ms_hz_p50']['speedup']}x higher",
        "", "", "On Android 17 Pixels Appium dropped to 33.51-33.9 Hz vs DDP2 219.1-221.6 Hz (6.5x).",
    )
    add(
        "android_fleet_v1", "v1.0-fleet", af_target, "scroll_item_42_p50", "ms", "lower_is_better",
        "Appium 3.8.0 (loopback)", af["scroll_item_42_ms_p50"]["appium"],
        "DDP2 v0.2.0", af["scroll_item_42_ms_p50"]["ddp2"],
        f"{af['scroll_item_42_ms_p50']['speedup']}x faster",
    )
    add(
        "android_fleet_v1", "v1.0-fleet", af_target, "log_storm_150k_captured_single_read", "lines", "higher_is_better",
        "Appium single POST /se/log", af["log_storm_150k_single_read"]["appium_captured"],
        "DDP2 v0.2.0 (push)", af["log_storm_150k_single_read"]["ddp2_captured"],
        "0% vs 33.72% dropped",
        "", "", af["log_storm_150k_single_read"]["caveat"],
    )
    add(
        "android_fleet_v1", "v1.0-fleet", af_target, "log_storm_drain_p50", "ms", "lower_is_better",
        "Appium single POST /se/log", af["log_storm_150k_single_read"]["appium_drain_ms_p50"],
        "DDP2 v0.2.0", af["log_storm_150k_single_read"]["ddp2_drain_ms_p50"],
        f"{af['log_storm_150k_single_read']['drain_speedup']}x faster",
    )

    # 3. Single Pixel 6a v0.3.0
    p6 = data["single_device_pixel_6a_v030"]
    p6_target = p6["device"]
    add(
        "single_device_pixel_6a_v030", "v0.3.0-hillclimb", p6_target, "hello_attach_p50", "ms", "lower_is_better",
        "Appium 3.8.0 (same Pixel 6a)", p6["hello_attach_ms_p50"]["appium"],
        "DDP2 v0.3.0", p6["hello_attach_ms_p50"]["ddp2"],
        f"{p6['hello_attach_ms_p50']['speedup']}x faster",
        "", "", "Single-device v0.3.0 hillclimb (min 3.16 ms). NOT a 10-phone fleet number.",
    )
    add("single_device_pixel_6a_v030", "v0.3.0-hillclimb", p6_target, "ui_tree_64_nodes_p50", "ms", "lower_is_better", "", "", "DDP2 v0.3.0", p6["ui_tree_ms_p50"], "", "", "Min 3.51 ms (64 nodes).")
    add("single_device_pixel_6a_v030", "v0.3.0-hillclimb", p6_target, "display_info_p50", "ms", "lower_is_better", "", "", "DDP2 v0.3.0", p6["display_info_ms_p50"], "")
    add("single_device_pixel_6a_v030", "v0.3.0-hillclimb", p6_target, "ping_p50", "ms", "lower_is_better", "", "", "DDP2 v0.3.0", p6["ping_ms_p50"], "")
    add("single_device_pixel_6a_v030", "v0.3.0-hillclimb", p6_target, "ui_wait_for_detect", "ms", "lower_is_better", "", "", "DDP2 v0.3.0", p6["ui_wait_for_detect_ms"], "", "", "Event-driven detection.")

    # 4. Real USB iPhone 16 Pro (iOS 26.6) & Simulator
    ios = data["ios_real_iphone"]
    leg = ios["legacy_wda_simulator_baseline"]
    v05 = ios["real_iphone_16_pro_v05"]
    v06 = ios["real_iphone_16_pro_v06"]
    sim = ios["simulator_native_daemon_v05"]
    ios_target = "Real USB iPhone 16 Pro (iOS 26.6, 0 WDA control calls)"
    add(
        "ios_real_iphone", "ios-v0.6.0", ios_target, "session_attach_hello", "ms", "lower_is_better",
        "Legacy Appium 3.9.1 / WDA (Sim)", leg["session_attach_ms"],
        "DDP2 Native Swift v0.6.0 (USB)", v06["session_attach_ms"],
        f"{leg['session_attach_ms'] / v06['session_attach_ms']:.1f}x faster",
        "", "", "Cross-device caveat: Legacy WDA baseline measured on iPhone 17 Pro Simulator (iOS 26.4.1). v0.5.0 USB was 119.57 ms (15.9x speedup).",
    )
    add(
        "ios_real_iphone", "ios-v0.6.0", ios_target, "display_info", "ms", "lower_is_better",
        "DDP2 v0.5.0 USB (pre-opt)", v05["display_info_pre_opt_ms"],
        "DDP2 Native Swift v0.6.0 (USB)", v06["display_info_ms"],
        f"{v05['display_info_pre_opt_ms'] / v06['display_info_ms']:.1f}x faster",
        "", "", "Zero WDA control calls; TCP_NODELAY + pre-warmed display metrics.",
    )
    add(
        "ios_real_iphone", "ios-v0.6.0", ios_target, "ping_p50", "ms", "lower_is_better",
        "Legacy Appium 3.9.1 / WDA (Sim)", leg["ping_ms_p50"],
        "DDP2 Native Swift v0.6.0 (USB)", v06["ping_ms_p50"],
        f"{leg['ping_ms_p50'] / v06['ping_ms_p50']:.1f}x faster",
        "", "", "Cross-device caveat: Legacy WDA measured on Simulator (iOS 26.4.1).",
    )
    add(
        "ios_real_iphone", "ios-v0.6.0", ios_target, "ui_tree_p50", "ms", "lower_is_better",
        "Legacy Appium 3.9.1 / WDA (Sim)", leg["ui_tree_ms_p50"],
        "DDP2 Native Swift v0.6.0 (USB)", v06["ui_tree_ms_p50"],
        f"{leg['ui_tree_ms_p50'] / v06['ui_tree_ms_p50']:.1f}x faster",
        "", "", "v0.5.0 USB doc baseline was 272.48 ms (2.38x improvement). Simulator native daemon = 26.76 ms (31x vs WDA).",
    )
    add(
        "ios_real_iphone", "ios-v0.6.0", ios_target, "ui_tree_diff_unchanged_savings", "pct", "higher_is_better",
        "Full UI tree", 0.0, "DDP2 v0.6.0 (140 B)", v06["ui_tree_diff_unchanged_savings_pct"],
        f"-{v06['ui_tree_diff_unchanged_savings_pct']}% bytes",
        "", "", "1-change delta saves 64.4%.",
    )
    add("ios_real_iphone", "ios-v0.6.0", ios_target, "reflex_set_rules_arm_p50", "ms", "lower_is_better", "", "", "DDP2 v0.6.0 (USB)", v06["reflex_arm_ms_p50"], "")
    add("ios_real_iphone", "ios-v0.5.0", ios_target, "tap_burst_20_tps", "TPS", "higher_is_better", "Sequential 5-tap ref", 4.64, "DDP2 v0.5.0 (USB)", v05["tap_burst_20_tps"], "7.8x higher", "", "", "551.71 ms total (1.71 ms transport); Simulator native daemon reaches 89.23 TPS (224.1 ms).")
    add("ios_real_iphone", "ios-v0.5.0", ios_target, "vision_ocr_total_p50", "ms", "lower_is_better", "", "", "DDP2 v0.5.0 (USB)", v05["vision_ocr_total_ms_p50"], "", "", "", "Apple Vision OCR engine = 163.0 ms (18 nodes).")
    add("ios_real_iphone", "ios-v0.5.0", sim["target"], "simulator_ui_tree_p50", "ms", "lower_is_better", "Legacy WDA (Sim)", leg["ui_tree_ms_p50"], "DDP2 Native Swift (Sim)", sim["ui_tree_ms_p50"], f"{sim['ui_tree_speedup_vs_wda']}x faster", "", "", "Same-target Simulator comparison (iOS 26.4.1). iOS 27.0.1 Linux CoreDevice slots online/healthy without separate latency microbench.")

    # 5. Chrome 156 & Chrome 159
    c156 = data["chrome_browser_v2"]
    c156_target = "Google Chrome 156.0.8078.80 headless (1280x800, macOS arm64)"
    add("chrome_156_v2", "v2.0-chrome", c156_target, "attach_ms", "ms", "lower_is_better", "Sequential WebDriver/CDP", c156["attach_ms"]["baseline"], "DDP2 Browser v0.4.0", c156["attach_ms"]["ddp2"], f"{c156['attach_ms']['speedup']}x faster", 40.0, 100.0)
    add("chrome_156_v2", "v2.0-chrome", c156_target, "tap_p50", "ms", "lower_is_better", "Sequential WebDriver/CDP", c156["tap_p50_ms"]["baseline"], "DDP2 Browser v0.4.0", c156["tap_p50_ms"]["ddp2"], f"{c156['tap_p50_ms']['speedup']}x faster")
    add("chrome_156_v2", "v2.0-chrome", c156_target, "burst_20_tap_tps", "TPS", "higher_is_better", "Sequential WebDriver/CDP", c156["burst_20_tap_tps"]["baseline"], "DDP2 Browser v0.4.0", c156["burst_20_tap_tps"]["ddp2"], f"{c156['burst_20_tap_tps']['speedup']}x higher")
    add("chrome_156_v2", "v2.0-chrome", c156_target, "log_storm_15k_captured", "lines", "higher_is_better", "Sequential WebDriver/CDP", c156["log_storm_15k"]["baseline_captured"], "DDP2 Browser v0.4.0", c156["log_storm_15k"]["ddp2_captured"], "0% vs 33.4% dropped")
    add("chrome_156_v2", "v2.0-chrome", c156_target, "reaction_tree_mean", "ms", "lower_is_better", "Sequential WebDriver/CDP", c156["reaction_mean_ms"]["baseline"], "DDP2 Browser v0.4.0", c156["reaction_mean_ms"]["ddp2"], f"{c156['reaction_mean_ms']['speedup']}x faster")
    add("chrome_156_v2", "v2.0-chrome", c156_target, "unicode_input", "ms", "lower_is_better", "Sequential WebDriver/CDP", c156["unicode_ms"]["baseline"], "DDP2 Browser v0.4.0", c156["unicode_ms"]["ddp2"], f"{c156['unicode_ms']['speedup']}x faster")
    add("chrome_156_v2", "v2.0-chrome", c156_target, "moving_target_lag", "ms", "lower_is_better", "Sequential WebDriver/CDP", c156["moving_target_lag_ms"]["baseline"], "DDP2 Browser v0.4.0", c156["moving_target_lag_ms"]["ddp2"], f"{c156['moving_target_lag_ms']['speedup']}x lower")

    c159 = data["chrome_159_v06"]
    c159_target = "Google Chrome 159.0.8154.107 (Linux headless 1280x720)"
    p159 = c159["primitives_ms"]
    add("chrome_159_v06", "v0.6.0-chrome", c159_target, "hello_attach", "ms", "lower_is_better", "", "", "DDP2 Browser v0.6.0", p159["hello_ms"], "")
    add("chrome_159_v06", "v0.6.0-chrome", c159_target, "ui_tree_shadow_iframe", "ms", "lower_is_better", "", "", "DDP2 Browser v0.5.0", p159["ui_tree_shadow_iframe_ms"], "", "", "", "10 nodes, open Shadow DOM + same-origin iframe + paintOrder occlusion culling.")
    add("chrome_159_v06", "v0.6.0-chrome", c159_target, "ui_tree_diff_unchanged", "ms", "lower_is_better", "", "", "DDP2 Browser v0.6.0", p159["ui_tree_diff_unchanged_ms"], f"-{p159['ui_tree_diff_unchanged_reduction_pct']}% bytes (93 B)")
    add("chrome_159_v06", "v0.6.0-chrome", c159_target, "ui_tree_diff_1node", "ms", "lower_is_better", "", "", "DDP2 Browser v0.6.0", p159["ui_tree_diff_1node_ms"], f"-{p159['ui_tree_diff_1node_reduction_pct']}% bytes (278 B)")
    add("chrome_159_v06", "v0.6.0-chrome", c159_target, "reflex_cookie_modal", "ms", "lower_is_better", "", "", "DDP2 Browser v0.6.0", p159["reflex_cookie_modal_ms"], "", "", 100.0, "0.779 ms push notification (10/10).")
    add("chrome_159_v06", "v0.6.0-chrome", c159_target, "input_act_on_shadow_dom", "ms", "lower_is_better", "", "", "DDP2 Browser v0.6.0", p159["input_act_on_shadow_dom_ms"], "")
    add("chrome_159_v06", "v0.6.0-chrome", c159_target, "console_error_push", "ms", "lower_is_better", "", "", "DDP2 Browser v0.6.0", p159["console_error_push_ms"], "")
    add("chrome_159_v06", "v0.6.0-chrome", c159_target, "network_error_http500_push", "ms", "lower_is_better", "", "", "DDP2 Browser v0.6.0", p159["network_error_http500_ms"], "")
    add("chrome_159_v06", "live-edge", "Live Chrome 159 Edge Cloud", "edge_device_ready", "s", "lower_is_better", "Legacy edge startup", c159["live_edge_startup_s"]["baseline_ready_s"], "DDP2 Edge Ready", c159["live_edge_startup_s"]["ddp2_ready_s"], f"{c159['live_edge_startup_s']['speedup']}x faster (-{c159['live_edge_startup_s']['reduction_pct']}%)", "", "", "First frame arrives at 4.23 s.")
    tel = c159["live_console_mcp_telemetry_ms"]
    add("chrome_159_v06", "live-mcp", "Live Chrome 159 Console MCP", "mcp_ui_tree_latency", "ms", "lower_is_better", "", "", "Console MCP Live", tel["ui_tree_ms"], "", "", "", f"Screenshot 1080p: {tel['screenshot_1080p_ms']} ms, logs: {tel['logs_ms']} ms, network: {tel['network_ms']} ms, installs: {tel['installs_ms']} ms.")

    # 6. Windows Tesla T4 GPU
    win = data["windows_gpu_desktop_note"]
    t4 = win["live_e2e_tesla_t4"]
    boot = win["serverless_cold_boot_s"]
    add("windows_tesla_t4_gpu", "live-e2e", "Windows Server 2022 + NVIDIA Tesla T4", "e2e_recorded_wall_time", "s", "lower_is_better", "", "", "DDP2 Windows GPU", t4["wall_time_s"], "3/3 checkpoints PASSED", "", 100.0, "Live E2E ran on Tesla T4 (160.8 s archived replay); NVIDIA L4 is IaC template-only (no live L4 E2E run). No Appium-desktop head-to-head claimed.")
    add("windows_tesla_t4_gpu", "cost-guard", "Cloud Farm GPU Fleet (17 VMs)", "idle_gpu_compute_cost", "USD/hr", "lower_is_better", "", "", "Scale-to-zero fleet", win["idle_gpu_cost_guard"]["idle_cost_usd_per_hr"], "17/17 TERMINATED", "", "", "zero_idle_compliant: true; ephemeral T4 VM deleted immediately after verification.")
    add("windows_tesla_t4_gpu", "serverless-boot", "Cloud Emulator CPU+KVM (Suspend/Resume)", "cold_boot_range_s", "s", "lower_is_better", "Legacy cold stop/start", "82-165", "QuickBoot suspend/resume", "7-12.5", "~7-13x faster", "", "", boot["caveat"])
    add("windows_tesla_t4_gpu", "serverless-boot", "Cloud Emulator GPU (Cold)", "cold_boot_range_s", "s", "lower_is_better", "Legacy GPU cold", "87-170", "Optimized GPU cold", "35-59", "~2.5-3x faster", "", "", boot["caveat"])

    # 7. Compiled Native Runtime Microbenchmarks
    cm = data["compiled_native_micro"]
    add("compiled_native_micro", "microbench", "QuickJS Sandbox (Local arm64)", "sandbox_startup_p50", "us", "lower_is_better", "", "", "Native QuickJS", cm["quickjs_sandbox_startup_us_p50"]["local_arm64"], "", "", "", "32 MiB heap, 512 KiB stack, 64 KiB script, 30 s deadline, zero fs/net/env/eval.")
    add("compiled_native_micro", "microbench", "QuickJS Sandbox (Cloud Linux GKE)", "sandbox_startup_p50", "us", "lower_is_better", "", "", "Native QuickJS (GKE)", cm["quickjs_sandbox_startup_us_p50"]["cloud_linux_gke"], "", "", "", "Live HTTP POST /v1/script: 23.00 ms HTTP / 5.554 ms JS exec.")
    add("compiled_native_micro", "microbench", "QuickJS Sandbox (Local arm64)", "sandbox_100_step_loop_p50", "us", "lower_is_better", "", "", "Native QuickJS", cm["quickjs_sandbox_100_step_loop_us_p50"]["local_arm64"], "")
    add("compiled_native_micro", "microbench", "QuickJS Sandbox (Cloud Linux GKE)", "sandbox_100_step_loop_p50", "us", "lower_is_better", "", "", "Native QuickJS (GKE)", cm["quickjs_sandbox_100_step_loop_us_p50"]["cloud_linux_gke"], "")
    fq = cm["filter_ui_tree_query_1000_nodes"]
    add("compiled_native_micro", "microbench", "UI Tree Query Filter (1,000 nodes)", "filter_latency_local", "us", "lower_is_better", "", "", "Native filter_ui_tree_query", fq["latency_us"], f"-{fq['reduction_pct']}% bytes", "", "", "Ancestor-preserving pipe-OR filter preserving @eN refs.")
    add("compiled_native_micro", "microbench", "UI Tree Query Filter (1,000 nodes)", "filter_payload_bytes", "bytes", "lower_is_better", "Unfiltered 1,000-node tree", fq["bytes_before"], "Filtered query output", fq["bytes_after"], f"-{fq['reduction_pct']}% bytes", "", "", "Ancestor-preserving pipe-OR filter preserving @eN refs.")
    add("compiled_native_micro", "live-prod", "Live Prod GET /v1/ui-tree?query=", "filter_latency_live", "ms", "lower_is_better", "Live full /v1/ui-tree", fq["prod_live_full_ms"], "Live ?query= filter", fq["prod_live_query_ms"], f"{fq['prod_live_speedup']}x faster (-{fq['prod_live_reduction_pct']}%)", "", "", "1,434 B (3 nodes) vs 19,525 B (64 nodes).")
    add("compiled_native_micro", "microbench", "1080p BGRA 8x8 Tile Grid", "damage_settle_latency", "us", "lower_is_better", "", "", "Native damage_settle", cm["damage_settle_1080p_bgra"]["latency_us"], f"{cm['damage_settle_1080p_bgra']['effective_fps']} fps eq.", "", "", cm["damage_settle_1080p_bgra"]["caveat"])
    add("compiled_native_micro", "microbench", "Declarative Capability Policy", "policy_eval_latency", "ns", "lower_is_better", "", "", "Native policy eval", cm["capability_policy_eval_ns"]["ns_per_eval"], "200,000 evals", "", "", "Local CPU microbenchmark; deny-by-default modes.")
    mux = cm["cmaf_segment_mux_ms_p50"]
    add("compiled_native_micro", "microbench", "Video Segment Recorder (CMAF Mux)", "segment_mux_p50", "ms", "lower_is_better", "Python mux", mux["python_ms"], "Native mux", mux["native_ms"], f"{mux['speedup']}x faster", "", "", f"{mux['native_seg_per_s']} seg/s.")
    add("compiled_native_micro", "microbench", "Video Segment Recorder (CMAF Mux)", "peak_rss", "MiB", "lower_is_better", "Python mux RSS", mux["python_rss_mib"], "Native mux RSS", mux["native_rss_mib"], f"-{mux['rss_reduction_pct']}% RSS")
    ws = cm["ws_relay_mib_per_s"]
    add("compiled_native_micro", "microbench", "Zero-Copy WS Relay", "throughput", "MiB/s", "higher_is_better", "Python relay", ws["python"], "Native relay", ws["native"], f"{ws['speedup']}x higher")
    ed = cm["edge_daemon_native"]
    add("compiled_native_micro", "microbench", "Single-Binary Compiled Edge Daemon", "cold_startup", "ms", "lower_is_better", "Python baseline", "", "Native edge daemon", ed["cold_startup_ms"], f"{ed['startup_speedup_vs_python']}x faster", "", "", f"Ready in {ed['ready_ms']} ms ({ed['ready_speedup_vs_python']}x); idle RSS {ed['idle_rss_mib_range'][0]}-{ed['idle_rss_mib_range'][1]} MiB; 4-sub H.264 WS fan-out {ed['ws_fanout_4sub_mib_per_s']} MiB/s ({ed['ws_fanout_speedup']}x).")

    return rows


def export_csv_and_sync_docs() -> int:
    rows = build_csv_rows(DATA)
    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    with CSV_PATH.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(DATA_PATH, DOCS_DIR / "benchmarks.json")
    shutil.copyfile(CSV_PATH, DOCS_DIR / "benchmarks.csv")
    return len(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate ddp-bench SVG charts, CSV dataset, and synced docs copies.")
    parser.add_argument("--csv", action="store_true", help="Export data/benchmarks.csv and sync docs/ data only.")
    parser.add_argument("--charts", action="store_true", help="Generate charts/*.svg only.")
    args = parser.parse_args()

    run_charts = args.charts or not args.csv
    run_csv = args.csv or not args.charts

    if run_charts:
        OUT.mkdir(parents=True, exist_ok=True)
        chart_android_fleet()
        chart_speedrun_v21_fair()
        chart_ios_real_iphone()
        chart_rust_micro()
        print(f"Generated 4 SVG charts in {OUT}")

    if run_csv:
        count = export_csv_and_sync_docs()
        print(f"Exported {count} verified rows to {CSV_PATH} and synced {DOCS_DIR}/benchmarks.{{json,csv}}")


if __name__ == "__main__":
    main()

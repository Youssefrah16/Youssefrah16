#!/usr/bin/env python3
"""
Generate dark & light isometric 3D Contribution City SVGs (1000x468) in EN, ES & CA
from GitHub GraphQL contributionCalendar data (stdlib only, zero dependencies).

Usage:
    python scripts/generate_city_svg.py <calendar_json_path> <assets_root_dir>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

I18N = {
    "en": {
        "months": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        "eyebrow": "CONTRIBUTION CITY // 3D ISOMETRIC",
        "title": "53 Weeks of Activity",
        "cal_priv": "Real GitHub calendar ({y1}–{y2}) · public &amp; private repositories",
        "cal_pub": "Real GitHub calendar ({d1} to {d2})",
        "k_total": "TOTAL",
        "k_days": "ACTIVE DAYS",
        "k_peak": "PEAK / DAY",
        "legend": "0 → {peak} contrib / day",
        "right_note": "Peak landmarks  ·  41.98° N, 2.82° E",
        "aria": "3D Isometric Contribution City — {total} contributions across {days} active days",
    },
    "es": {
        "months": ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"],
        "eyebrow": "CIUDAD DE CONTRIBUCIONES // 3D ISOMÉTRICO",
        "title": "53 Semanas de Actividad",
        "cal_priv": "Calendario real de GitHub ({y1}–{y2}) · repositorios públicos y privados",
        "cal_pub": "Calendario real de GitHub ({d1} a {d2})",
        "k_total": "TOTAL",
        "k_days": "DÍAS ACTIVOS",
        "k_peak": "PICO / DÍA",
        "legend": "0 → {peak} contrib / día",
        "right_note": "Días pico  ·  41.98° N, 2.82° E",
        "aria": "Ciudad 3D de Contribuciones — {total} contribuciones en {days} días activos",
    },
    "ca": {
        "months": ["Gen", "Feb", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Oct", "Nov", "Des"],
        "eyebrow": "CIUTAT DE CONTRIBUCIONS // 3D ISOMÈTRIC",
        "title": "53 Setmanes d'Activitat",
        "cal_priv": "Calendari real de GitHub ({y1}–{y2}) · repositoris públics i privats",
        "cal_pub": "Calendari real de GitHub ({d1} a {d2})",
        "k_total": "TOTAL",
        "k_days": "DIES ACTIUS",
        "k_peak": "PIC / DIA",
        "legend": "0 → {peak} contrib / dia",
        "right_note": "Dies pic  ·  41.98° N, 2.82° E",
        "aria": "Ciutat 3D de Contribucions — {total} contribucions en {days} dies actius",
    },
}


def load_calendar(path: Path) -> tuple[list[dict], int, int, int, int]:
    data = json.loads(path.read_text(encoding="utf-8"))
    contrib = data["data"]["user"]["contributionsCollection"]
    cal = contrib["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    total = int(cal["totalContributions"])
    active_days = sum(1 for d in days if d["contributionCount"] > 0)
    peak = max((d["contributionCount"] for d in days), default=0)
    restricted = int(contrib.get("restrictedContributionsCount", 0))
    return weeks, total, active_days, peak, restricted


def iso_project(col: float, row: float, z: float, origin_x: float, origin_y: float, tw: float, th: float) -> tuple[float, float]:
    return (
        origin_x + (col - row) * (tw / 2.0),
        origin_y + (col + row) * (th / 2.0) - z,
    )


def poly_str(pts: list[tuple[float, float]]) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def compute_height(count: int, max_count: int) -> float:
    if count <= 0:
        return 2.5
    if max_count <= 1:
        return 30.0
    return round(16.0 + 76.0 * ((count / max_count) ** 0.72), 1)


def palette_for(mode: str) -> dict[str, str]:
    if mode == "dark":
        return {
            "bg_a": "#14151A",
            "bg_b": "#0E0F13",
            "border": "#2B2D36",
            "border_top": "#525666",
            "title": "#FAFAFA",
            "sub": "#B4B7C2",
            "muted": "#828694",
            "grid_line": "#1D1F26",
            "slab_top": "#1A1C23",
            "slab_left": "#13151B",
            "slab_right": "#0D0F14",
            "slab_edge": "#353845",
            "slab_trim": "#10B981",
            "tile_top": "#20222B",
            "tile_top_alt": "#252833",
            "tile_stroke": "#2E313D",
            "accent": "#10B981",
            "accent_hi": "#34D399",
            "beacon": "#D1FAE5",
            "chip_bg": "#181A21",
            "chip_border": "#2E313E",
            "shadow": "#040507",
            "glow_opacity": "0.30",
            "shaft_c": "#34D399",
        }
    return {
        "bg_a": "#FFFFFF",
        "bg_b": "#F4F5F7",
        "border": "#D1D5DB",
        "border_top": "#FFFFFF",
        "title": "#111827",
        "sub": "#374151",
        "muted": "#4B5563",
        "grid_line": "#E5E7EB",
        "slab_top": "#EAECEF",
        "slab_left": "#D1D5DB",
        "slab_right": "#BFC5CE",
        "slab_edge": "#9CA3AF",
        "slab_trim": "#059669",
        "tile_top": "#F5F6F8",
        "tile_top_alt": "#ECEEF2",
        "tile_stroke": "#D5D9E0",
        "accent": "#059669",
        "accent_hi": "#047857",
        "beacon": "#047857",
        "chip_bg": "#FFFFFF",
        "chip_border": "#D1D5DB",
        "shadow": "#6B7280",
        "glow_opacity": "0.15",
        "shaft_c": "#10B981",
    }


def building_colors(count: int, max_count: int, mode: str) -> tuple[str, str, str, str, bool]:
    if max_count <= 0:
        max_count = 1
    r = count / max_count
    is_peak = count >= max(max_count - 1, 1) and count >= 8
    if mode == "dark":
        if is_peak:
            return ("#A7F3D0", "#34D399", "#059669", "#FFFFFF", True)
        if r >= 0.65:
            return ("#6EE7B7", "#10B981", "#047857", "#ECFDF5", False)
        if r >= 0.40:
            return ("#D4D4D8", "#9CA3AF", "#6B7280", "#FFFFFF", False)
        if r >= 0.20:
            return ("#9CA3AF", "#6B7280", "#4B5563", "#E5E7EB", False)
        return ("#6B7280", "#4B5563", "#374151", "#D1D5DB", False)
    if is_peak:
        return ("#34D399", "#059669", "#047857", "#FFFFFF", True)
    if r >= 0.65:
        return ("#10B981", "#047857", "#065F46", "#ECFDF5", False)
    if r >= 0.40:
        return ("#6B7280", "#4B5563", "#374151", "#F9FAFB", False)
    if r >= 0.20:
        return ("#9CA3AF", "#6B7280", "#4B5563", "#FFFFFF", False)
    return ("#D1D5DB", "#9CA3AF", "#6B7280", "#FFFFFF", False)


def render_city_svg(
    weeks: list[dict],
    total: int,
    active_days: int,
    peak: int,
    restricted: int,
    mode: str,
    lang: str,
) -> str:
    p = palette_for(mode)
    t = I18N[lang]
    dark = mode == "dark"
    W, H = 1000, 468
    n_weeks = len(weeks)
    n_rows = 7
    tw, th, gap = 26.8, 7.4, 0.14

    min_x_off = -n_rows * (tw / 2.0)
    max_x_off = n_weeks * (tw / 2.0)
    origin_x = (W - (max_x_off - min_x_off)) / 2.0 - min_x_off + 4.0
    span_y = (n_weeks + n_rows) * (th / 2.0)
    origin_y = max(150.0, 148.0 + (402.0 - 148.0 - span_y) / 2.0)

    pad = 0.95
    slab_pts_top = [
        iso_project(-pad, -pad, 0, origin_x, origin_y, tw, th),
        iso_project(n_weeks - 1 + gap + pad, -pad, 0, origin_x, origin_y, tw, th),
        iso_project(n_weeks - 1 + gap + pad, n_rows - 1 + gap + pad, 0, origin_x, origin_y, tw, th),
        iso_project(-pad, n_rows - 1 + gap + pad, 0, origin_x, origin_y, tw, th),
    ]
    slab_depth = 20.0
    slab_left = [slab_pts_top[3], slab_pts_top[2], (slab_pts_top[2][0], slab_pts_top[2][1] + slab_depth), (slab_pts_top[3][0], slab_pts_top[3][1] + slab_depth)]
    slab_right = [slab_pts_top[2], slab_pts_top[1], (slab_pts_top[1][0], slab_pts_top[1][1] + slab_depth), (slab_pts_top[2][0], slab_pts_top[2][1] + slab_depth)]
    shadow_pts = [(x, y + slab_depth + 14.0) for (x, y) in slab_pts_top]

    all_days = [d for w in weeks for d in w["contributionDays"]]
    first_date = all_days[0]["date"] if all_days else ""
    last_date = all_days[-1]["date"] if all_days else ""

    month_marks: list[tuple[str, float, float]] = []
    seen_ym: set[str] = set()
    last_col_drawn = -10
    for c_idx, week in enumerate(weeks):
        if not week["contributionDays"]:
            continue
        found_ym = next((d["date"][:7] for d in week["contributionDays"] if d["date"][:7] not in seen_ym), None)
        if found_ym is not None:
            seen_ym.add(found_ym)
            if c_idx == 0 and len(weeks) > 4:
                continue
            if c_idx - last_col_drawn >= 3 and c_idx < n_weeks - 1:
                label = t["months"][int(found_ym[5:7]) - 1]
                mx, my = iso_project(c_idx + 0.5, n_rows + 1.55, -20.0, origin_x, origin_y, tw, th)
                month_marks.append((label, mx, my))
                last_col_drawn = c_idx

    bg_grid = [f'<line x1="{gx}" y1="0" x2="{gx}" y2="{H}" stroke="{p["grid_line"]}" stroke-width="1" opacity="0.5"/>' for gx in range(40, W, 40)]
    bg_grid += [f'<line x1="0" y1="{gy}" x2="{W}" y2="{gy}" stroke="{p["grid_line"]}" stroke-width="1" opacity="0.5"/>' for gy in range(40, H, 40)]

    boulevards = []
    for q_col in (13, 26, 39):
        a = iso_project(q_col - 0.05, -0.5, 2.6, origin_x, origin_y, tw, th)
        b = iso_project(q_col - 0.05, n_rows - 0.5, 2.6, origin_x, origin_y, tw, th)
        boulevards.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{p["accent"]}" stroke-opacity="0.24" stroke-width="1.1"/>')

    cells = [(c_idx, int(day["weekday"]), int(day["contributionCount"]), day["date"]) for c_idx, week in enumerate(weeks) for day in week["contributionDays"]]
    cells.sort(key=lambda item: (item[0] + item[1], item[0], item[1]))

    bldg_elems, beacon_elems, peak_centers = [], [], []
    for c_idx, r_idx, cnt, dt in cells:
        x0, x1 = c_idx + gap / 2.0, c_idx + 1.0 - gap / 2.0
        y0, y1 = r_idx + gap / 2.0, r_idx + 1.0 - gap / 2.0
        h = compute_height(cnt, peak)
        b_n = iso_project(x0, y0, 0, origin_x, origin_y, tw, th)
        b_e = iso_project(x1, y0, 0, origin_x, origin_y, tw, th)
        b_s = iso_project(x1, y1, 0, origin_x, origin_y, tw, th)
        b_w = iso_project(x0, y1, 0, origin_x, origin_y, tw, th)

        if cnt <= 0:
            tile_fill = p["tile_top_alt"] if ((c_idx // 4) % 2 == 0 and (r_idx % 2 == 0)) else p["tile_top"]
            top_pts = [iso_project(x0, y0, 2.4, origin_x, origin_y, tw, th), iso_project(x1, y0, 2.4, origin_x, origin_y, tw, th), iso_project(x1, y1, 2.4, origin_x, origin_y, tw, th), iso_project(x0, y1, 2.4, origin_x, origin_y, tw, th)]
            bldg_elems.append(f'<polygon points="{poly_str(top_pts)}" fill="{tile_fill}" stroke="{p["tile_stroke"]}" stroke-width="0.6"/>')
            continue

        top_c, left_c, right_c, win_c, is_peak = building_colors(cnt, peak, mode)
        t_n, t_e, t_s, t_w = (b_n[0], b_n[1] - h), (b_e[0], b_e[1] - h), (b_s[0], b_s[1] - h), (b_w[0], b_w[1] - h)

        glow_str = f'<ellipse cx="{t_s[0]:.1f}" cy="{b_s[1]:.1f}" rx="15" ry="5.5" fill="{top_c}" opacity="{p["glow_opacity"]}"/>' if cnt >= 4 else ""
        crown_str = ""
        cx, cy = (t_n[0] + t_s[0]) / 2.0, (t_n[1] + t_s[1]) / 2.0
        top_spire_y = cy
        if cnt >= 6:
            ch = 11.0 if is_peak else 7.5
            ins = 0.22
            cb_n = iso_project(x0 + ins, y0 + ins, h, origin_x, origin_y, tw, th)
            cb_e = iso_project(x1 - ins, y0 + ins, h, origin_x, origin_y, tw, th)
            cb_s = iso_project(x1 - ins, y1 - ins, h, origin_x, origin_y, tw, th)
            cb_w = iso_project(x0 + ins, y1 - ins, h, origin_x, origin_y, tw, th)
            ct_n, ct_e, ct_s, ct_w = (cb_n[0], cb_n[1] - ch), (cb_e[0], cb_e[1] - ch), (cb_s[0], cb_s[1] - ch), (cb_w[0], cb_w[1] - ch)
            crown_str = (
                f'<polygon points="{poly_str([ct_w, ct_s, cb_s, cb_w])}" fill="{left_c}"/>'
                f'<polygon points="{poly_str([ct_s, ct_e, cb_e, cb_s])}" fill="{right_c}"/>'
                f'<polygon points="{poly_str([ct_n, ct_e, ct_s, ct_w])}" fill="{top_c}" stroke="#FFFFFF" stroke-opacity="0.45" stroke-width="0.65"/>'
            )
            top_spire_y = (ct_n[1] + ct_s[1]) / 2.0

        win_lines = []
        if h >= 24:
            if (c_idx + r_idx) % 2 == 0:
                floors = min(int((h - 10) / 8.5), 8)
                for f in range(1, floors + 1):
                    zf = f * (h / (floors + 1))
                    lx1, ly1 = b_w[0] + (b_s[0] - b_w[0]) * 0.18, b_w[1] + (b_s[1] - b_w[1]) * 0.18 - zf
                    lx2, ly2 = b_w[0] + (b_s[0] - b_w[0]) * 0.82, b_w[1] + (b_s[1] - b_w[1]) * 0.82 - zf
                    win_lines.append(f'<line x1="{lx1:.1f}" y1="{ly1:.1f}" x2="{lx2:.1f}" y2="{ly2:.1f}" stroke="{win_c}" stroke-width="1.25" stroke-linecap="round" opacity="0.58"/>')
            else:
                for frac in (0.34, 0.66):
                    mx, my = b_w[0] + (b_s[0] - b_w[0]) * frac, b_w[1] + (b_s[1] - b_w[1]) * frac
                    win_lines.append(f'<line x1="{mx:.1f}" y1="{my - 5:.1f}" x2="{mx:.1f}" y2="{my - h + 5:.1f}" stroke="{win_c}" stroke-width="1.15" stroke-dasharray="2.5 3.5" opacity="0.52"/>')
            rx, ry = b_s[0] + (b_e[0] - b_s[0]) * 0.5, b_s[1] + (b_e[1] - b_s[1]) * 0.5
            win_lines.append(f'<line x1="{rx:.1f}" y1="{ry - 5:.1f}" x2="{rx:.1f}" y2="{ry - h + 6:.1f}" stroke="{win_c}" stroke-width="1.05" stroke-dasharray="2 4" opacity="0.30"/>')

        if is_peak:
            peak_centers.append((cx, top_spire_y - 16.0))
            delay = f"{(c_idx % 5) * 0.45:.2f}s"
            shaft = f'<rect x="{cx - 4.5:.1f}" y="{top_spire_y - 52:.1f}" width="9" height="42" fill="url(#shaft-{mode})" opacity="0.50"/>' if dark else ""
            beacon_elems.append(
                f'{shaft}'
                f'<line x1="{cx:.1f}" y1="{top_spire_y:.1f}" x2="{cx:.1f}" y2="{top_spire_y - 15.0:.1f}" stroke="{p["beacon"]}" stroke-width="1.4" stroke-linecap="round"/>'
                f'<circle cx="{cx:.1f}" cy="{top_spire_y - 16.0:.1f}" r="2.6" fill="{p["beacon"]}"><animate attributeName="opacity" values="1;0.35;1" dur="2.2s" begin="{delay}" repeatCount="indefinite"/></circle>'
                f'<circle cx="{cx:.1f}" cy="{top_spire_y - 16.0:.1f}" r="3" fill="none" stroke="{p["accent_hi"]}" stroke-width="1.1">'
                f'<animate attributeName="r" values="3;11" dur="2.2s" begin="{delay}" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0.85;0" dur="2.2s" begin="{delay}" repeatCount="indefinite"/></circle>'
            )

        bldg_elems.append(
            f'<g><title>{dt}: {cnt}</title>{glow_str}'
            f'<polygon points="{poly_str([t_w, t_s, b_s, b_w])}" fill="{left_c}"/>'
            f'<polygon points="{poly_str([t_s, t_e, b_e, b_s])}" fill="{right_c}"/>'
            f'<polygon points="{poly_str([t_n, t_e, t_s, t_w])}" fill="{top_c}" stroke="#FFFFFF" stroke-opacity="0.34" stroke-width="0.65"/>'
            f'{"".join(win_lines)}{crown_str}</g>'
        )

    arc_elems = []
    if len(peak_centers) >= 2:
        peak_centers.sort(key=lambda pt: pt[0])
        for i in range(len(peak_centers) - 1):
            ax, ay = peak_centers[i]
            bx, by = peak_centers[i + 1]
            if abs(bx - ax) < 28:
                continue
            mx, my = (ax + bx) / 2.0, min(ay, by) - min(44.0, abs(bx - ax) * 0.18)
            path_d = f"M {ax:.1f} {ay:.1f} Q {mx:.1f} {my:.1f} {bx:.1f} {by:.1f}"
            arc_elems.append(
                f'<path d="{path_d}" fill="none" stroke="{p["accent_hi"]}" stroke-width="1.1" stroke-dasharray="3 4" opacity="0.52"/>'
                f'<circle r="2.3" fill="{p["beacon"]}"><animateMotion dur="{3.0 + i * 0.55:.1f}s" repeatCount="indefinite" path="{path_d}"/></circle>'
            )

    month_svg = "".join(f'<text x="{mx:.1f}" y="{my:.1f}" text-anchor="middle" class="mono" font-size="10.5" font-weight="700" fill="{p["muted"]}" letter-spacing="0.5">{lbl.upper()}</text>' for lbl, mx, my in month_marks)
    cal_note = t["cal_priv"].format(y1=first_date[:4], y2=last_date[:4]) if restricted > 0 else t["cal_pub"].format(d1=first_date, d2=last_date)
    legend_colors = ["#20222B", "#6B7280", "#9CA3AF", "#D4D4D8", "#6EE7B7", "#A7F3D0"] if dark else ["#E5E7EB", "#D1D5DB", "#9CA3AF", "#6B7280", "#10B981", "#059669"]
    legend_rects = "".join(f'<rect x="{34 + i * 17}" y="429" width="12" height="12" rx="3" fill="{c}" stroke="{p["tile_stroke"]}" stroke-width="0.7"/>' for i, c in enumerate(legend_colors))
    trim_line = f'<line x1="{slab_pts_top[3][0]:.1f}" y1="{slab_pts_top[3][1]:.1f}" x2="{slab_pts_top[2][0]:.1f}" y2="{slab_pts_top[2][1]:.1f}" stroke="{p["slab_trim"]}" stroke-width="1.6" stroke-opacity="0.65"/>'

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{t["aria"].format(total=total, days=active_days)}">
  <defs>
    <linearGradient id="cbg-{mode}" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{p["bg_a"]}"/><stop offset="100%" stop-color="{p["bg_b"]}"/></linearGradient>
    <radialGradient id="cspot-{mode}" cx="60%" cy="58%" r="48%"><stop offset="0%" stop-color="{p["accent"]}" stop-opacity="{"0.14" if dark else "0.08"}"/><stop offset="100%" stop-color="{p["accent"]}" stop-opacity="0"/></radialGradient>
    <linearGradient id="cslab-{mode}" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{p["slab_top"]}"/><stop offset="100%" stop-color="{p["tile_top"]}"/></linearGradient>
    <linearGradient id="shaft-{mode}" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{p["shaft_c"]}" stop-opacity="0"/><stop offset="100%" stop-color="{p["shaft_c"]}" stop-opacity="0.5"/></linearGradient>
    <filter id="cblur-{mode}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="13"/></filter>
    <clipPath id="cclip-{mode}"><rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="18"/></clipPath>
  </defs>
  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
  </style>
  <g clip-path="url(#cclip-{mode})">
    <rect width="{W}" height="{H}" fill="url(#cbg-{mode})"/>
    {"".join(bg_grid)}
    <rect width="{W}" height="{H}" fill="url(#cspot-{mode})"/>
    <line x1="18" y1="1.2" x2="{W - 18}" y2="1.2" stroke="{p["border_top"]}" stroke-opacity="0.55" stroke-width="1"/>

    <circle cx="40" cy="36" r="3.8" fill="{p["accent"]}"/>
    <text x="53" y="40.5" class="mono" font-size="11.2" font-weight="700" fill="{p["accent_hi"]}" letter-spacing="1.4">{t["eyebrow"]}</text>
    <text x="34" y="70" class="sans" font-size="24" font-weight="800" fill="{p["title"]}" letter-spacing="-0.5">{t["title"]}</text>
    <text x="34" y="92" class="mono" font-size="11.8" font-weight="500" fill="{p["sub"]}">{cal_note}</text>

    <g transform="translate(636, 26)">
      <rect x="0" y="0" width="102" height="60" rx="12" fill="{p["chip_bg"]}" stroke="{p["chip_border"]}" stroke-width="1"/>
      <text x="14" y="31" class="sans" font-size="23" font-weight="800" fill="{p["title"]}">{total}</text>
      <text x="14" y="49" class="mono" font-size="9.8" font-weight="700" fill="{p["muted"]}" letter-spacing="0.7">{t["k_total"]}</text>

      <rect x="110" y="0" width="114" height="60" rx="12" fill="{p["chip_bg"]}" stroke="{p["chip_border"]}" stroke-width="1"/>
      <text x="124" y="31" class="sans" font-size="23" font-weight="800" fill="{p["accent_hi"]}">{active_days}</text>
      <text x="124" y="49" class="mono" font-size="9.8" font-weight="700" fill="{p["muted"]}" letter-spacing="0.7">{t["k_days"]}</text>

      <rect x="232" y="0" width="100" height="60" rx="12" fill="{p["chip_bg"]}" stroke="{p["chip_border"]}" stroke-width="1"/>
      <text x="246" y="31" class="sans" font-size="23" font-weight="800" fill="{p["title"]}">{peak}</text>
      <text x="246" y="49" class="mono" font-size="9.8" font-weight="700" fill="{p["muted"]}" letter-spacing="0.7">{t["k_peak"]}</text>
    </g>

    <polygon points="{poly_str(shadow_pts)}" fill="{p["shadow"]}" opacity="{"0.68" if dark else "0.18"}" filter="url(#cblur-{mode})"/>
    <polygon points="{poly_str(slab_left)}" fill="{p["slab_left"]}" stroke="{p["slab_edge"]}" stroke-width="0.9"/>
    <polygon points="{poly_str(slab_right)}" fill="{p["slab_right"]}" stroke="{p["slab_edge"]}" stroke-width="0.9"/>
    <polygon points="{poly_str(slab_pts_top)}" fill="url(#cslab-{mode})" stroke="{p["slab_edge"]}" stroke-width="1.15"/>
    {trim_line}

    {"".join(bldg_elems)}
    {"".join(boulevards)}
    {"".join(arc_elems)}
    {"".join(beacon_elems)}
    {month_svg}

    <line x1="34" y1="415" x2="{W - 34}" y2="415" stroke="{p["border"]}" stroke-width="1" opacity="0.8"/>
    {legend_rects}
    <text x="144" y="439.5" class="mono" font-size="11.5" font-weight="600" fill="{p["sub"]}">{t["legend"].format(peak=peak)}</text>
    <text x="{W - 34}" y="439.5" text-anchor="end" class="mono" font-size="11.5" font-weight="600" fill="{p["sub"]}"><tspan fill="{p["accent_hi"]}">●</tspan>  {t["right_note"]}</text>
  </g>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="{p["border"]}" stroke-width="1.1"/>
</svg>
'''


def main() -> None:
    if len(sys.argv) < 3:
        print("Usage: generate_city_svg.py <calendar_json_path> <assets_root_dir>")
        sys.exit(1)
    in_path = Path(sys.argv[1])
    assets_root = Path(sys.argv[2])
    weeks, total, active_days, peak, restricted = load_calendar(in_path)
    for lang in ("en", "es", "ca"):
        out_dir = assets_root / lang
        out_dir.mkdir(parents=True, exist_ok=True)
        for mode in ("dark", "light"):
            out_file = out_dir / f"city-3d-{mode}.svg"
            out_file.write_text(
                render_city_svg(weeks, total, active_days, peak, restricted, mode, lang),
                encoding="utf-8",
            )
    print(f"Generated EN/ES/CA 3D Contribution City SVGs in {assets_root}")


if __name__ == "__main__":
    main()

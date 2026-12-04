"""Generates header, stats card, and language radar as SVGs in assets/."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from theme import *          # noqa: E402,F401
import ghapi                 # noqa: E402

ROOT = Path(__file__).parent.parent


def wrap(w, h, body, title, bg=True):
    box = (f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="10" '
           f'fill="{BG}" stroke="{BORDER}"/>') if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">{box}'
            f'<g font-family="{FONT}">{body}</g></svg>')


def header_svg(name, tagline):
    """Animated name: letters drop in one by one, then ripple.
    Pure SVG + CSS (no scripts), so it renders inside a GitHub README."""
    w, h = 800, 132
    letters = [c for c in name]
    n = len(letters)
    step = min(30.0, 740.0 / max(n, 1))
    x0 = w / 2 - n * step / 2
    light = RAMP[4]
    parts = []
    for i, ch in enumerate(letters):
        if ch == " ":
            continue
        x = x0 + i * step + step / 2
        parts.append(
            f'<g class="in" style="animation-delay:{0.25 + i * 0.09:.2f}s">'
            f'<text class="wave" x="{x:.1f}" y="64" text-anchor="middle" '
            f'style="animation-delay:{1.6 + i * 0.12:.2f}s">{esc(ch)}</text></g>')
    line_len = n * step
    cursor_x = x0 + n * step + 4
    css = f"""
    .in{{opacity:0;animation:drop .7s cubic-bezier(.2,.9,.3,1.25) forwards;
        transform-box:fill-box;transform-origin:center}}
    @keyframes drop{{from{{opacity:0;transform:translateY(-30px) scale(.5)}}
        to{{opacity:1;transform:none}}}}
    .wave{{font-size:46px;font-weight:700;fill:{ACCENT};
        animation:wave 3.4s ease-in-out infinite;
        transform-box:fill-box;transform-origin:center}}
    @keyframes wave{{0%,55%,100%{{transform:translateY(0);fill:{ACCENT}}}
        28%{{transform:translateY(-8px);fill:{light}}}}}
    .rule{{stroke:{WINE};stroke-width:2;stroke-linecap:round;
        stroke-dasharray:{line_len:.0f};stroke-dashoffset:{line_len:.0f};
        animation:draw 1s ease-out 1s forwards}}
    @keyframes draw{{to{{stroke-dashoffset:0}}}}
    .glint{{opacity:0;animation:glint 2.6s linear 2.2s infinite}}
    @keyframes glint{{0%{{opacity:1;transform:translateX(0)}}
        100%{{opacity:1;transform:translateX({line_len - 70:.0f}px)}}}}
    .cur{{animation:blink 1s steps(1) infinite;opacity:0}}
    @keyframes blink{{0%,100%{{opacity:1}}50%{{opacity:0}}}}
    .tag{{opacity:0;font-size:14px;fill:{MUTED};animation:fade .9s ease-out 1.5s forwards}}
    @keyframes fade{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
    @media (prefers-reduced-motion:reduce){{
        .in,.tag{{animation:none;opacity:1}} .wave,.glint,.cur{{animation:none}}
        .rule{{animation:none;stroke-dashoffset:0}} .cur{{opacity:1}}}}
    """
    body = (
        f'<defs><linearGradient id="g" x1="0" x2="1" y1="0" y2="0">'
        f'<stop offset="0" stop-color="{light}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{light}"/>'
        f'<stop offset="1" stop-color="{light}" stop-opacity="0"/></linearGradient></defs>'
        f'<style>{css}</style>'
        + "".join(parts)
        + f'<line class="rule" x1="{x0:.1f}" x2="{x0 + line_len:.1f}" y1="86" y2="86"/>'
        f'<rect class="glint" x="{x0:.1f}" y="85" width="70" height="2" rx="1" fill="url(#g)"/>'
        f'<rect class="cur" x="{cursor_x:.1f}" y="30" width="4" height="40" rx="1" '
        f'fill="{ACCENT}" style="animation-delay:2.2s"/>'
        f'<text class="tag" x="{w / 2}" y="116" text-anchor="middle">{esc(tagline)}</text>'
    )
    return wrap(w, h, body, name, bg=False)


def stats_svg(items):
    w, h = 580, 196
    body = (f'<text x="24" y="34" font-size="15" font-weight="700" '
            f'fill="{TEXT}">{esc(ghapi.USER)} · stats</text>')
    for i, (val, label) in enumerate(items):
        cx, cy = 104 + (i % 3) * 186, 92 + (i // 3) * 68
        body += (f'<text x="{cx}" y="{cy}" text-anchor="middle" font-size="26" '
                 f'font-weight="700" fill="{ACCENT}">{esc(val)}</text>'
                 f'<text x="{cx}" y="{cy+20}" text-anchor="middle" font-size="12" '
                 f'fill="{MUTED}">{esc(label)}</text>')
    return wrap(w, h, body, "stats")


def radar_svg(title, axes, subtitle=""):
    """axes: list of (label, value 0..1). Widened canvas prevents label clipping."""
    w, h = 540, 380
    cx, cy = w / 2, 196
    R = 104
    body = (f'<text x="{cx}" y="32" text-anchor="middle" font-size="15" '
            f'font-weight="700" fill="{TEXT}">{esc(title)}</text>')
    if subtitle:
        body += (f'<text x="{cx}" y="{h - 16}" text-anchor="middle" font-size="11" '
                 f'fill="{MUTED}">{esc(subtitle)}</text>')
    n = len(axes)
    if n < 3:
        for i, (label, v) in enumerate(axes):
            y = 110 + i * 60
            body += (f'<text x="40" y="{y}" font-size="12" fill="{TEXT}">{esc(label)}</text>'
                     f'<rect x="40" y="{y+8}" width="460" height="8" rx="4" fill="{RAMP[0]}"/>'
                     f'<rect x="40" y="{y+8}" width="{460*v:.0f}" height="8" rx="4" fill="{ACCENT}"/>')
        return wrap(w, h, body, title)

    def pt(i, r):
        ang = -math.pi / 2 + 2 * math.pi * i / n
        return cx + r * math.cos(ang), cy + r * math.sin(ang)

    for ring in (0.25, 0.5, 0.75, 1.0):
        pts = " ".join("%.1f,%.1f" % pt(i, R * ring) for i in range(n))
        body += f'<polygon points="{pts}" fill="none" stroke="{BORDER}"/>'
    for i, (label, v) in enumerate(axes):
        x, y = pt(i, R)
        body += f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{BORDER}"/>'
        lx, ly = pt(i, R + 24)
        cosv = math.cos(-math.pi / 2 + 2 * math.pi * i / n)
        anchor = "middle" if abs(cosv) < 0.25 else ("start" if cosv > 0 else "end")
        body += (f'<text x="{lx:.1f}" y="{ly+4:.1f}" text-anchor="{anchor}" '
                 f'font-size="12" fill="{TEXT}">{esc(label)}</text>')
    pts = [pt(i, R * max(v, 0.08)) for i, (_, v) in enumerate(axes)]
    poly = " ".join("%.1f,%.1f" % p for p in pts)
    body += (f'<polygon points="{poly}" fill="{ACCENT}" fill-opacity=".25" '
             f'stroke="{ACCENT}" stroke-width="2"/>')
    for x, y in pts:
        body += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{ACCENT}"/>'
    return wrap(w, h, body, title)


def fmt_pct(part, total):
    pct = (part / total) * 100 if total else 0
    if pct < 1:
        return "<1%"
    return f"{pct:.1f}%" if pct < 10 else f"{pct:.0f}%"


def main():
    cfg = json.loads((ROOT / "config.json").read_text())
    out = ROOT / "assets"
    out.mkdir(exist_ok=True)

    own = [r for r in ghapi.repos() if not r["fork"] and not r.get("archived")]
    total, weeks = ghapi.calendar()
    _, longest, _ = ghapi.streaks(weeks)
    merged_prs, external_prs, oss_repos = ghapi.pr_stats()

    stats = [
        (total, "Contributions (1y)"),
        (merged_prs, "Merged PRs"),
        (external_prs, "External OSS PRs"),
        (oss_repos, "External repos"),
        (len(own), "Original repos"),
        (f"{longest}d", "Longest streak"),
    ]
    (out / "header.svg").write_text(header_svg(cfg["name"], cfg.get("tagline", "")))
    (out / "stats.svg").write_text(stats_svg(stats))

    excluded_langs = set(cfg.get("exclude_languages", []))
    excluded_repos = set(cfg.get("exclude_repos", []))
    langs = {}
    for r in own:
        if r.get("name") in excluded_repos:
            continue
        try:
            for k, v in ghapi.rest(r["languages_url"]).items():
                if k not in excluded_langs:
                    langs[k] = langs.get(k, 0) + v
            continue
        except Exception:
            pass
        lang = r.get("language")
        if lang and lang not in excluded_langs:
            langs[lang] = langs.get(lang, 0) + max(r.get("size", 1), 1) * 1024

    top = sorted(langs.items(), key=lambda kv: -kv[1])[: cfg.get("languages_top", 5)]
    if top:
        total_bytes = sum(v for _, v in top)
        biggest_log = math.log10(top[0][1] + 1)
        axes = [
            (f"{k} ({fmt_pct(v, total_bytes)})", math.log10(v + 1) / biggest_log)
            for k, v in top
        ]
        (out / "language-radar.svg").write_text(
            radar_svg(
                "Language Breakdown",
                axes,
                subtitle="log-scaled by bytes across public non-fork repos",
            )
        )
    print("wrote", sorted(p.name for p in out.glob("*.svg")))


if __name__ == "__main__":
    main()

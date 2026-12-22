#!/usr/bin/env python3
"""WCAG 2.x contrast ratio for color pairs.

Usage:
  python contrast.py "#ffffff" "#777777"            one pair (foreground, background)
  python contrast.py --pairs pairs.txt               one pair per line: FG BG [label]
  python contrast.py "#fff" "rgba(0,0,0,0.6)" --on "#ffffff"   alpha colors over a base

Accepts #rgb, #rrggbb, #rrggbbaa, rgb(), rgba(). Alpha is blended over --on (default white).
Prints ratio and pass/fail for AA normal text (4.5), AA large text and UI parts (3.0), AAA (7.0).
Standard library only.
"""
import argparse
import re
import sys


def parse_color(value, base=(255, 255, 255)):
    v = value.strip().lower()
    alpha = 1.0
    if v.startswith("#"):
        h = v[1:]
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        if len(h) not in (6, 8):
            raise ValueError(f"bad hex color: {value}")
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        if len(h) == 8:
            alpha = int(h[6:8], 16) / 255
    else:
        m = re.match(r"rgba?\(([^)]+)\)", v)
        if not m:
            raise ValueError(f"unsupported color: {value} (use hex, rgb() or rgba())")
        parts = [p.strip() for p in re.split(r"[,\s/]+", m.group(1)) if p.strip()]
        r, g, b = (float(p.rstrip("%")) * (2.55 if p.endswith("%") else 1) for p in parts[:3])
        if len(parts) > 3:
            a = parts[3]
            alpha = float(a.rstrip("%")) / 100 if a.endswith("%") else float(a)
    if alpha < 1:
        r = r * alpha + base[0] * (1 - alpha)
        g = g * alpha + base[1] * (1 - alpha)
        b = b * alpha + base[2] * (1 - alpha)
    return (r, g, b)


def luminance(rgb):
    def chan(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (chan(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(fg, bg):
    l1, l2 = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def report(fg_s, bg_s, base_s, label=""):
    base = parse_color(base_s)
    bg = parse_color(bg_s, base)
    fg = parse_color(fg_s, bg)
    r = ratio(fg, bg)
    ok = lambda t: "PASS" if r >= t else "FAIL"
    tag = f"  [{label}]" if label else ""
    print(f"{fg_s} on {bg_s}: {r:.2f}:1  AA-text {ok(4.5)}  AA-large/UI {ok(3.0)}  AAA {ok(7.0)}{tag}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fg", nargs="?")
    ap.add_argument("bg", nargs="?")
    ap.add_argument("--pairs", help="file with lines: FG BG [label]")
    ap.add_argument("--on", default="#ffffff", help="base color under transparent colors")
    a = ap.parse_args()
    if a.pairs:
        with open(a.pairs, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#!"):
                    continue
                parts = line.split(None, 2)
                if len(parts) < 2:
                    continue
                try:
                    report(parts[0], parts[1], a.on, parts[2] if len(parts) > 2 else "")
                except ValueError as e:
                    print(f"skip: {e}")
    elif a.fg and a.bg:
        report(a.fg, a.bg, a.on)
    else:
        ap.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()

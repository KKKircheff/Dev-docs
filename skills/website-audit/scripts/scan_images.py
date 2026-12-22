#!/usr/bin/env python3
"""Scan a folder for images and flag heavy or old-format files.

Usage:
  python scan_images.py <folder> [--big-kb 300] [--top 15]

Reports: count and total size per format, share of modern formats (avif/webp/svg),
and the largest files. Pixel size is read for PNG, JPEG, GIF and WebP headers
(standard library only, no Pillow). Skips node_modules, .git, .next and build folders.
"""
import argparse
import os
import struct
import sys
from collections import defaultdict

EXTS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".avif", ".svg", ".bmp", ".tif", ".tiff", ".ico"}
MODERN = {".avif", ".webp", ".svg"}
SKIP_DIRS = {"node_modules", ".git", ".next", "dist", "build", "out", ".firebase", ".vercel", ".turbo", "coverage"}


def dims(path, ext):
    try:
        with open(path, "rb") as f:
            head = f.read(64 * 1024)
        if ext == ".png" and head[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", head[16:24])
        if ext == ".gif" and head[:3] == b"GIF":
            return struct.unpack("<HH", head[6:10])
        if ext == ".webp" and head[:4] == b"RIFF" and head[8:12] == b"WEBP":
            chunk = head[12:16]
            if chunk == b"VP8X":
                w = int.from_bytes(head[24:27], "little") + 1
                h = int.from_bytes(head[27:30], "little") + 1
                return w, h
            if chunk == b"VP8 ":
                w, h = struct.unpack("<HH", head[26:30])
                return w & 0x3FFF, h & 0x3FFF
            if chunk == b"VP8L":
                b = head[21:25]
                w = 1 + (((b[1] & 0x3F) << 8) | b[0])
                h = 1 + (((b[3] & 0xF) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
                return w, h
        if ext in (".jpg", ".jpeg") and head[:2] == b"\xff\xd8":
            i = 2
            while i < len(head) - 9:
                if head[i] != 0xFF:
                    i += 1
                    continue
                marker = head[i + 1]
                if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    h, w = struct.unpack(">HH", head[i + 5:i + 9])
                    return w, h
                seg = struct.unpack(">H", head[i + 2:i + 4])[0]
                i += 2 + seg
    except (OSError, struct.error):
        pass
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    # 300 KB: a single web image above this is usually unoptimized (a 2000 px hero in WebP/AVIF is often 100-250 KB)
    ap.add_argument("--big-kb", type=int, default=300, help="flag files larger than this (KB)")
    ap.add_argument("--top", type=int, default=15)
    a = ap.parse_args()
    if not os.path.isdir(a.folder):
        print(f"not a folder: {a.folder}")
        sys.exit(1)

    files = []
    for root, dirs, names in os.walk(a.folder):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for n in names:
            ext = os.path.splitext(n)[1].lower()
            if ext in EXTS:
                p = os.path.join(root, n)
                try:
                    files.append((os.path.getsize(p), p, ext))
                except OSError:
                    pass

    if not files:
        print("no images found")
        return

    per = defaultdict(lambda: [0, 0])
    for size, _, ext in files:
        per[ext][0] += 1
        per[ext][1] += size
    total = sum(s for s, _, _ in files)
    modern = sum(s for s, _, e in files if e in MODERN)
    big = [f for f in files if f[0] > a.big_kb * 1024]

    print(f"Images: {len(files)} files, {total / 1048576:.1f} MB total")
    print(f"Modern formats (avif/webp/svg): {modern / total * 100:.0f}% of bytes")
    print("By format:")
    for ext, (n, s) in sorted(per.items(), key=lambda x: -x[1][1]):
        print(f"  {ext:6} {n:5} files  {s / 1048576:7.2f} MB")
    print(f"Files over {a.big_kb} KB: {len(big)}")
    print(f"Largest {min(a.top, len(files))}:")
    for size, p, ext in sorted(files, reverse=True)[: a.top]:
        d = dims(p, ext)
        ds = f"{d[0]}x{d[1]}" if d else "?"
        flag = " OLD-FORMAT" if ext in (".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff") else ""
        print(f"  {size / 1024:8.0f} KB  {ds:>11}  {os.path.relpath(p, a.folder)}{flag}")
    print("Note: frameworks like next/image can convert to AVIF/WebP at request time; check the code before calling old formats a problem.")


if __name__ == "__main__":
    main()

"""Render the existing 64px JustMockAI open-book favicon as a Google-compatible PNG.

Pure standard library: Cloudflare's Python build must not depend on optional
image tools. This reproduces the fixed paths/colors in website/favicon.svg.
"""
from math import hypot
from pathlib import Path
import struct
import zlib


def _distance(x, y, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    length = vx * vx + vy * vy
    t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / length)) if length else 0.0
    return hypot(x - ax - t * vx, y - ay - t * vy)


def _polyline(x, y, points, width):
    return any(_distance(x, y, *a, *b) <= width / 2
               for a, b in zip(points, points[1:]))


def _pixel(x, y):
    # Navy square with 15px rounded corners, just as in favicon.svg.
    cx = min(max(x, 15), 49)
    cy = min(max(y, 15), 49)
    inside = hypot(x - cx, y - cy) <= 15
    if not inside:
        return (0, 0, 0, 0)
    color = (22, 59, 102, 255)
    white = [
        [(31, 43), (25, 39), (18, 37), (10, 37), (10, 16), (18, 15.8), (25, 17.7), (31, 22), (31, 43)],
        [(31, 43), (37, 39), (44, 37), (52, 37), (52, 28)],
        [(31, 22), (36, 18.5), (41, 16.7), (47, 16)],
    ]
    if any(_polyline(x, y, p, 3.5) for p in white):
        color = (255, 255, 255, 255)
    if _polyline(x, y, [(40, 25), (45, 30), (55, 18)], 4):
        color = (145, 212, 255, 255)
    return color


def render_png(path, size=64, samples=4):
    """Write an antialiased square RGBA PNG without external dependencies."""
    raw = bytearray()
    for j in range(size):
        raw.append(0)  # PNG filter 0
        for i in range(size):
            rgba = [0, 0, 0, 0]
            for sy in range(samples):
                for sx in range(samples):
                    pixel = _pixel(i + (sx + 0.5) / samples,
                                   j + (sy + 0.5) / samples)
                    for k, value in enumerate(pixel):
                        rgba[k] += value
            count = samples * samples
            raw.extend(round(value / count) for value in rgba)

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff))

    payload = b"\x89PNG\r\n\x1a\n"
    payload += chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
    payload += chunk(b"IDAT", zlib.compress(bytes(raw), level=9))
    payload += chunk(b"IEND", b"")
    Path(path).write_bytes(payload)


if __name__ == "__main__":
    render_png(Path(__file__).resolve().parent / "favicon-preview.png")

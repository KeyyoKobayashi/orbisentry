"""Generate the web application icons from the Orbisentry mark."""
import math
import struct
import zlib
from pathlib import Path

def chunk(kind, data):
    return struct.pack("!I", len(data)) + kind + data + struct.pack("!I", zlib.crc32(kind + data) & 0xffffffff)

def icon(n):
    rows = []
    angle = math.radians(35)
    c, s = math.cos(angle), math.sin(angle)
    for y in range(n):
        row = bytearray([0])
        for x in range(n):
            dx, dy = (x + .5) * 192 / n - 96, (y + .5) * 192 / n - 96
            radius = math.hypot(dx, dy)
            u, v = c * dx - s * dy, s * dx + c * dy
            ellipse = math.sqrt((u / 73) ** 2 + (v / 27) ** 2)
            color = (16, 20, 28)
            if abs(radius - 55) <= 4 or radius <= 10:
                color = (118, 183, 255)
            if abs(ellipse - 1) < .06 and radius > 12:
                color = (87, 214, 160)
            row.extend(color)
        rows.append(row)
    data = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack("!2I5B", n, n, 8, 2, 0, 0, 0))
    data += chunk(b"IDAT", zlib.compress(b"".join(rows))) + chunk(b"IEND", b"")
    (Path(__file__).resolve().parents[1] / "web/public" / f"icon-{n}.png").write_bytes(data)

if __name__ == "__main__":
    for size in (192, 512):
        icon(size)

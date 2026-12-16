#!/usr/bin/env python3
"""Convert the original scanner's triangular binary PLY layout to binary STL."""
import argparse
import math
import struct
from pathlib import Path
from tempfile import NamedTemporaryFile

VERTEX = struct.Struct("<3f")
FACE = struct.Struct("<B3i")
TRIANGLE = struct.Struct("<12fH")


def read_header(source):
    if source.readline().strip() != b"ply":
        raise ValueError("Missing PLY signature")
    lines = []
    for _ in range(64):
        line = source.readline(4096).strip()
        if line == b"end_header":
            break
        if not line:
            raise ValueError("Incomplete PLY header")
        if not line.startswith(b"comment "):
            lines.append(line.decode("ascii"))
    else:
        raise ValueError("PLY header exceeds supported layout")
    expected = [
        "format binary_little_endian 1.0", "element vertex",
        *[f"property float {name}" for name in ("x", "y", "z", "nx", "ny", "nz")],
        "element face", "property list uchar int vertex_indices",
    ]
    if len(lines) != len(expected):
        raise ValueError("Unsupported PLY header")
    vertices = int(lines[1].removeprefix("element vertex "))
    faces = int(lines[8].removeprefix("element face "))
    lines[1] = "element vertex"
    lines[8] = "element face"
    if lines != expected or vertices < 1 or not 0 < faces < 2**32:
        raise ValueError("Unsupported PLY layout or counts")
    return vertices, faces


def convert(ply, stl):
    if ply.resolve() == stl.resolve():
        raise ValueError("Input and output must differ")
    temporary = None
    try:
        with ply.open("rb") as source:
            vertex_count, face_count = read_header(source)
            expected_size = source.tell() + vertex_count * 24 + face_count * FACE.size
            if ply.stat().st_size != expected_size:
                raise ValueError("PLY length disagrees with header")
            vertices = source.read(vertex_count * 24)
            degenerate = 0
            with NamedTemporaryFile(dir=stl.parent, delete=False) as output:
                temporary = Path(output.name)
                output.write(b"Karcher WV50 raw scan; source coordinates".ljust(80, b" "))
                output.write(struct.pack("<I", face_count))
                bounds = [[math.inf, -math.inf] for _ in range(3)]
                for start in range(0, face_count, 8192):
                    count = min(8192, face_count - start)
                    packet = bytearray(count * TRIANGLE.size)
                    for index, (corners, a, b, c) in enumerate(
                        FACE.iter_unpack(source.read(count * FACE.size))
                    ):
                        if corners != 3 or min(a, b, c) < 0 or max(a, b, c) >= vertex_count:
                            raise ValueError(f"Invalid triangle {start + index}")
                        ax, ay, az = VERTEX.unpack_from(vertices, a * 24)
                        bx, by, bz = VERTEX.unpack_from(vertices, b * 24)
                        cx, cy, cz = VERTEX.unpack_from(vertices, c * 24)
                        ux, uy, uz = bx - ax, by - ay, bz - az
                        vx, vy, vz = cx - ax, cy - ay, cz - az
                        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
                        length = math.hypot(nx, ny, nz)
                        if not math.isfinite(length):
                            raise ValueError(f"Non-finite coordinates at triangle {start + index}")
                        if length:
                            nx, ny, nz = nx / length, ny / length, nz / length
                        else:
                            degenerate += 1
                        for bound, x, y, z in zip(bounds, (ax, ay, az), (bx, by, bz), (cx, cy, cz)):
                            bound[0] = min(bound[0], x, y, z)
                            bound[1] = max(bound[1], x, y, z)
                        TRIANGLE.pack_into(packet, index * TRIANGLE.size, nx, ny, nz,
                                           ax, ay, az, bx, by, bz, cx, cy, cz, 0)
                    output.write(packet)
            if temporary.stat().st_size != 84 + TRIANGLE.size * face_count:
                raise ValueError("Invalid STL length")
            temporary.replace(stl)
            print(f"{stl}: {face_count} triangles; {degenerate} degenerate; bounds {bounds}")
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ply", type=Path)
    parser.add_argument("stl", type=Path)
    args = parser.parse_args()
    convert(args.ply, args.stl)

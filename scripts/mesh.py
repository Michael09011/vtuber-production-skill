"""Generate a normalized grid and audit corresponding indexed 2D frames."""
import itertools
import json
import math
import sys


def grid(cols, rows):
    if not (1 <= cols <= 512 and 1 <= rows <= 512):
        raise ValueError("grid size")
    vertices = [(x / cols, y / rows) for y in range(rows + 1)
                for x in range(cols + 1)]
    faces = []
    for y in range(rows):
        for x in range(cols):
            a = y * (cols + 1) + x
            b = a + cols + 1
            faces.extend([(a, a + 1, b), (b, a + 1, b + 1)])
    return vertices, faces


def area(points, face):
    (x, y), (u, v), (s, t) = [points[i] for i in face]
    return (u - x) * (t - y) - (s - x) * (v - y)


def audit(rest, triangles, frames, floor=0.05):
    if not rest or not triangles or not 0 < floor <= 1:
        raise ValueError("empty geometry or invalid floor")

    def validate(points):
        if len(points) != len(rest) or any(
            len(p) != 2 or any(type(v) not in (int, float) or
                               not math.isfinite(v) for v in p) for p in points
        ):
            raise ValueError("invalid coordinates")
    validate(rest)
    base = []
    for face in triangles:
        if len(face) != 3 or any(type(i) is not int or not 0 <= i < len(rest)
                                 for i in face):
            raise ValueError("invalid triangle index")
        a = area(rest, face)
        if not math.isfinite(a) or abs(a) < 1e-12:
            raise ValueError("degenerate rest triangle")
        base.append(a)
    total = bad = 0
    worst = math.inf
    for frame_index, points in enumerate(frames):
        validate(points)
        for index, face in enumerate(triangles):
            ratio = area(points, face) / base[index]
            if not math.isfinite(ratio):
                raise ValueError("non-finite area ratio")
            total += 1
            bad += ratio < floor
            if ratio < worst:
                worst, location = ratio, [frame_index, index]
    if not total:
        raise ValueError("no frames")
    return dict(total=total, bad=bad, min_ratio=worst, worst=location)


def demo():
    rest, faces = grid(20, 16)
    for_pose = itertools.product((-1, 1), repeat=3)
    frames = []
    for yaw, pitch, tilt in for_pose:
        frame = []
        for x, y in rest:
            z = max(0, 1 - 4 * ((x - .5)**2 + (y - .5)**2))
            frame.append((x + .07 * yaw * z - .08 * tilt * (y - .5),
                          y + .04 * pitch * z + .08 * tilt * (x - .5)))
        frames.append(frame)
    return audit(rest, faces, frames)


if __name__ == '__main__':
    if len(sys.argv) == 1:
        result = demo()
    else:
        with open(sys.argv[1], encoding='utf8') as stream:
            result = audit(**json.load(stream))
    print(json.dumps(result))
    sys.exit(int(result['bad'] > 0))

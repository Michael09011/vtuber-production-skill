"""Orientation-preserving local keyform projection. Requires NumPy."""

import numpy as np


def area(points, faces):
    a, b, c = (points[..., i, :] for i in faces.T)
    u, v = b - a, c - a
    return u[..., 1] * v[..., 0] - u[..., 0] * v[..., 1]


def edge_floor(a, b, faces, sign):
    """Exact minimum of each signed double area along the straight segment."""
    start = area(a, faces) * sign
    end = area(b, faces) * sign
    mid = area((a + b) * 0.5, faces) * sign
    quadratic = 2 * (start + end - 2 * mid)
    linear = end - start - quadratic
    t = np.clip(-linear / (2 * np.where(quadratic > 0, quadratic, 1)), 0, 1)
    return np.minimum(np.minimum(start, end), start + t * (linear + t * quadratic))


def correct(points, faces, shape, reference, margin=0.06):
    p = np.asarray(points, dtype=float)
    f = np.asarray(faces)
    if (
        p.ndim != 3
        or p.shape[2] != 2
        or not np.isfinite(p).all()
        or not 0 <= reference < len(p)
    ):
        raise ValueError("invalid coordinates or reference")
    if (
        f.ndim != 2
        or f.shape[1] != 3
        or not f.size
        or f.dtype.kind not in "iu"
        or f.min() < 0
        or f.max() >= p.shape[1]
    ):
        raise ValueError("invalid topology")
    if not shape or min(shape) < 1:
        raise ValueError("invalid grid")
    index = np.arange(len(p)).reshape(shape)
    ref = p[reference]
    signed = area(ref, f)
    if not (np.all(signed > 0) or np.all(signed < 0)):
        raise ValueError("choose an unfolded reference")
    origin = ref - ref.mean(axis=0)
    centers = p.mean(axis=1, keepdims=True)
    width = np.ptp(p[:, :, 0], axis=1) / np.ptp(ref[:, 0])
    height = ((p - centers)[:, :, 1] @ origin[:, 1]) / (origin[:, 1] @ origin[:, 1])
    if not 0.06 <= margin <= 0.6:
        raise ValueError("margin must be in [0.06,0.6]")
    width = np.maximum(width, 0.6)
    scale = np.column_stack(
        (width, np.maximum(height, np.maximum(0.12, 1.05 * margin / width)))
    )
    anchor = centers + origin * scale[:, None, :]
    sign = np.sign(signed)
    floor = np.abs(signed) * margin
    # Bound the whole path, including a possible inversion between feasible endpoints.
    lower = np.zeros(len(p))
    upper = np.ones(len(p))
    for _ in range(21):
        fraction = (lower + upper) / 2
        candidate = anchor + (p - anchor) * fraction[:, None, None]
        valid = np.all(edge_floor(anchor, candidate, f, sign) > floor, axis=1)
        lower = np.where(valid, fraction, lower)
        upper = np.where(valid, upper, fraction)
    full = np.all(edge_floor(anchor, p, f, sign) > floor, axis=1)
    fixed = np.where(
        full[:, None, None], p, anchor + (p - anchor) * lower[:, None, None]
    ).astype("<f4")
    q = fixed.astype(float)
    if not np.isfinite(q).all() or np.any(area(q, f) * sign <= 0):
        raise ValueError("unsafe stored key")
    for axis in range(index.ndim):
        strip = np.moveaxis(index, axis, 0)
        if np.any(
            edge_floor(q[strip[1:].flatten()], q[strip[:-1].flatten()], f, sign) <= 0
        ):
            raise ValueError("unsafe interpolation; revise the source mesh")
    return fixed

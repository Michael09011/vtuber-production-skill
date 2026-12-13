"""Parameter-driven pose plans. Values are in model units."""

from itertools import product
from math import isfinite

STANDARD = dict(
    zip(
        (
            "yaw",
            "pitch",
            "roll",
            "left",
            "right",
            "open",
            "form",
            "x",
            "y",
            "smile_l",
            "smile_r",
        ),
        (
            "ParamAngleX",
            "ParamAngleY",
            "ParamAngleZ",
            "ParamEyeLOpen",
            "ParamEyeROpen",
            "ParamMouthOpenY",
            "ParamMouthForm",
            "ParamEyeBallX",
            "ParamEyeBallY",
            "ParamEyeLSmile",
            "ParamEyeRSmile",
        ),
    )
)


def plan(limits, expressions=(), aliases=None, divisions=8, steps=32):
    """Return named endpoints and sweeps. limits maps IDs to (low, default, high)."""
    if not limits or not (2 <= divisions <= 128 and 2 <= steps <= 1024):
        raise ValueError("invalid plan")
    for low, default, high in limits.values():
        if not all(map(isfinite, (low, default, high))) or not low <= default <= high:
            raise ValueError("invalid bounds")
    keys = {**STANDARD, **(aliases or {})}
    if set(keys) != set(STANDARD) or len(set(keys.values())) != len(keys):
        raise ValueError("ambiguous roles")

    def normalized(**values):
        result = {}
        for role, t in values.items():
            key = keys[role]
            if key in limits:
                low, neutral, high = limits[key]
                if role in ("left", "right"):
                    result[key] = low + (neutral - low) * t
                else:
                    result[key] = low + (high - low) * t
        return result

    end = {f"axis/{k}/{i}": {k: vals[i]} for k, vals in limits.items() for i in (0, 2)}
    sweep = {}
    if all(
        keys[k] in limits
        for k in ("yaw", "pitch", "roll", "left", "right", "open", "form", "x", "y")
    ):
        for i, (yaw, pitch, roll) in enumerate(product((0, 0.5, 1), repeat=3)):
            for blink in (0, 0.5, 1):
                end[f"compound/{i}/{blink}"] = normalized(
                    yaw=yaw,
                    pitch=pitch,
                    roll=roll,
                    left=blink,
                    right=blink,
                    open=1,
                    form=i % 2,
                    x=1,
                    y=0,
                )
        smiles = (
            (0, 1) if any(keys[k] in limits for k in ("smile_l", "smile_r")) else (0,)
        )
        for i, (form, gaze, smile) in enumerate(product((0, 0.5, 1), (0, 1), smiles)):
            for n in range(steps + 1):
                t = n / steps
                sweep[f"cross/{i}/{n}"] = normalized(
                    yaw=t,
                    pitch=1 - t,
                    roll=1 - t,
                    left=t,
                    right=1 - t,
                    open=t,
                    form=form,
                    x=t,
                    y=gaze,
                    smile_l=smile,
                    smile_r=smile,
                )
    for i, expr in enumerate(expressions):
        if (
            not expr
            or expr.keys() - limits.keys()
            or not all(map(isfinite, expr.values()))
        ):
            raise ValueError("invalid expression")
        end[f"expression/{i}"] = expr
    for label, pose in end.items():
        for n in range(1, divisions):
            sweep[f"{label}@{n}"] = {
                k: limits[k][1] + (v - limits[k][1]) * n / divisions
                for k, v in pose.items()
            }
    return end, sweep

"""Inspect a PNG or compare two same-size neutral renders. Requires Pillow."""
import argparse
import json
from PIL import Image


def inspect(path, candidate=None):
    with Image.open(path, formats=["PNG"]) as img:
        a = img.convert("RGBA")
    box = a.getchannel("A").getbbox()
    if not box:
        raise ValueError("empty alpha")
    report = dict(size=a.size, alpha_bbox=box)
    if candidate is None:
        return report
    with Image.open(candidate, formats=["PNG"]) as img:
        if img.size != a.size:
            raise ValueError("canvas mismatch")
        b = img.convert("RGBA")
    holes = delta = color = 0
    for x, y in zip(*(i.get_flattened_data() if hasattr(i,"get_flattened_data") else i.getdata() for i in (a, b))):
        delta = max(delta, abs(x[3]-y[3]))
        if x[3] >= 245:
            holes += y[3] < 240
            color += sum(abs(i-j) for i, j in zip(x[:3], y[:3])) > 6
    return dict(report, holes=holes, max_alpha_delta=delta, rgb_changes=color)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("reference")
    p.add_argument("candidate", nargs="?")
    a = p.parse_args()
    result = inspect(a.reference, a.candidate)
    print(json.dumps(result))
    raise SystemExit(int(bool(result.get("holes") or result.get("rgb_changes")
                              or result.get("max_alpha_delta", 0) > 1)))

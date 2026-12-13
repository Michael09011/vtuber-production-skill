"""Reference controls. All inputs are normalized and time is in seconds."""
import json
import math


def unit(x):
    if not math.isfinite(x):
        raise ValueError("non-finite channel")
    return max(0, min(x, 1))


def smooth(old, target, hz, dt):
    if not all(map(math.isfinite, (old, target, hz, dt))) or min(hz, dt) < 0:
        raise ValueError("filter parameters")
    return old + (target - old) * -math.expm1(-math.tau * hz * dt)


def spring(x, v, target, dt, hz=3, damping=.7):
    if not all(map(math.isfinite, (x, v, target, dt, hz, damping))) or not (
            0 <= dt <= .5 and 0 < hz <= 12 and 0 <= damping <= 1):
        raise ValueError("reset after long pause or invalid spring")
    count = max(1, math.ceil(240 * dt))
    h = dt / count
    w = math.tau * hz
    for _ in range(count):
        v += h * ((target - x) * w*w - 2*damping*w*v)
        x += h*v
    return x, v


def eyes(scores):
    out = {}
    for side, sign in [('Left', 1), ('Right', -1)]:
        def read(key):
            return unit(scores.get('eye' + key + side, 0))
        out[side] = dict(blink=read('Blink'),
                         x=sign * (read('LookOut') - read('LookIn')),
                         y=read('LookUp') - read('LookDown'))
    return out


# Illustrative artist controls: width, height, rounding, teeth.
SHAPES = {'A': (.85, 1, .2, .2), 'I': (1, .28, 0, .85),
          'U': (.4, .35, 1, .04), 'E': (.9, .54, .1, .66),
          'O': (.55, .83, .94, .1)}


def mouth(weights, opening):
    if set(weights) - set(SHAPES):
        raise ValueError("unknown viseme")
    w = {k: unit(v) for k, v in weights.items()}
    total = sum(w.values())
    if total == 0:
        w, total = {'A': 1}, 1
    amount = unit(opening)
    return [neutral + amount * (sum(SHAPES[k][i]*v for k, v in w.items())
            / total - neutral) for i, neutral in enumerate((.65, 0, 0, 0))]


if __name__ == '__main__':
    print(json.dumps({k: mouth({k: 1}, .8) for k in SHAPES}))

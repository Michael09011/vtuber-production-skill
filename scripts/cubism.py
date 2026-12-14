"""Offline adapter for trusted PSD2Live 3.13.2 Linux x64 exports only."""

import argparse
import json
import struct
import sys
from pathlib import Path

from poses import plan
from production import inspect_model, read_json


def engine(name):
    return j.JClass("io.github.psd2live." + name).INSTANCE


def geometry(m):
    result = {}
    for i, key in enumerate(m["art_mesh_src.id"]):

        def field(name, i=i):
            return m["art_mesh_src." + name][i]

        start = field("idx_off")
        num = field("vertex_count")
        indices = np.array(m["idx_src.idx"][start : start + field("idx_len")]).reshape(
            -1, 3
        )
        if (
            not key
            or key in result
            or not indices.size
            or indices.min() < 0
            or indices.max() >= num
        ):
            raise ValueError("invalid mesh")
        offset = field("keyform_off")
        blocks = m["art_mesh_key_src.key_pos_off"][offset : offset + field("key_len")]
        if (
            not blocks
            or min(blocks) < 0
            or max(blocks) + 2 * num > len(m["key_pos_src.xy"])
        ):
            raise ValueError("invalid position range")
        keys = np.array([m["key_pos_src.xy"][b : b + 2 * num] for b in blocks]).reshape(
            -1, num, 2
        )
        if not np.isfinite(keys).all():
            raise ValueError("nonfinite key")
        bind = field("binding_idx")
        dims = []
        if bind >= 0:
            first = m["binding_src.key_table_idx_off"][bind]
            count = m["binding_src.key_table_idx_len"][bind]
            dims = [
                m["key_table_src.keys_len"][t]
                for t in m["key_table_idx_src.idx"][first : first + count]
            ]
        shape = tuple(reversed(dims)) or (1,)
        if np.prod(shape) != len(keys):
            raise ValueError("unsupported key grid")
        result[key] = (indices, blocks, keys, shape)
    if not result:
        raise ValueError("empty rig")
    return result


def matching(project, meshes):
    items = engine("targets.cubism.cmo3.Cmo3Import").elementsOf
    drawables = items(project.getRoot().getDrawableSourceSet().get_sources())
    if len(drawables) != len(meshes):
        raise ValueError("drawable count mismatch")
    forms = {}
    for obj in drawables:
        key = obj.getId().getIdstr()
        if key in forms or key not in meshes:
            raise ValueError("drawable ID mismatch")
        forms[key] = items(obj.getKeyforms())
        positions = meshes[key][2]
        if len(forms[key]) < len(positions):
            raise ValueError("missing keyforms")
        for index, points in enumerate(positions):
            np.testing.assert_array_equal(
                np.array(forms[key][index].getPositions()), points.ravel()
            )
    return forms


def pair(args, raw, m, meshes, moc):
    from keyforms import area, correct

    codec = engine("targets.cubism.cmo3.format.Cmo3")
    project = codec.read(j.JArray(j.JByte)(args.project.read_bytes()))
    forms = matching(project, meshes)
    report = {}
    for name, (faces, _, points, shape) in meshes.items():
        signed = area(points, faces)
        valid = np.all(signed > 0, axis=1) | np.all(signed < 0, axis=1)
        report[name] = {
            "grid": shape,
            "unsafe_keys": int((~valid).sum()),
            "uniform_keys": np.flatnonzero(valid).tolist(),
        }
    if args.command == "pair":
        return report
    edits = read_json(args.recipe)
    if not edits or edits.keys() - meshes.keys():
        raise ValueError("unknown or empty repair selection")
    slot = [entry[0] for entry in m.layout()].index("key_pos_src.xy")
    base = struct.unpack_from("<I", raw, 64 + 4 * slot)[0]
    buf = bytearray(raw)
    if base < 64 or base + 4 * len(m["key_pos_src.xy"]) > len(raw):
        raise ValueError("bad section range")
    expected = np.array(m["key_pos_src.xy"], dtype="<f4")
    if expected.tobytes() != raw[base : base + expected.nbytes]:
        raise ValueError("unexpected section")
    updates = {}
    for key, ref in edits.items():
        faces, blocks, keys, shape = meshes[key]
        if type(ref) != int:
            raise ValueError("expected reference index")
        fixed = correct(keys, faces, shape, ref, args.margin)
        updates[key] = fixed
        for index, (block, pts) in enumerate(zip(blocks, fixed)):
            expected[block : block + pts.size] = pts.ravel()
            forms[key][index].setPositions(j.JArray(j.JFloat)(pts.ravel()))
    buf[base : base + expected.nbytes] = expected.tobytes()
    binary = bytes(codec.write(project))
    checked = geometry(Moc3.from_bytes(bytes(buf)))
    saved = matching(codec.read(j.JArray(j.JByte)(binary)), checked)
    for key, (_, _, before, _) in meshes.items():
        np.testing.assert_array_equal(checked[key][2], updates.get(key, before))
        if len(forms[key]) != len(saved[key]):
            raise ValueError("morph count mismatch")
        for a, b in zip(forms[key], saved[key]):
            np.testing.assert_array_equal(
                np.array(a.getPositions()), np.array(b.getPositions())
            )
    args.out.mkdir(mode=0o700)
    (args.out / moc.name).write_bytes(buf)
    (args.out / args.project.name).write_bytes(binary)
    return {"changed": list(edits), "readback": True}


def evaluate(args, raw, m, meshes, refs):
    from keyforms import area

    limits = dict(
        zip(
            m["param_src.id"],
            zip(
                *(
                    m["param_src." + k + "_value"]
                    for k in ("minimum", "default", "maximum")
                )
            ),
        )
    )
    expressions = []
    for item in refs.get("Expressions", []):
        entries = read_json(args.manifest.parent / item["File"])["Parameters"]
        expressions.append({p["Id"]: p["Value"] for p in entries})
    aliases = read_json(args.roles) if args.roles else {}
    base, sweep = plan(limits, expressions, aliases)
    prefix = "targets.cubism.moc3."
    doc = engine(prefix + "format.Moc3").read(j.JArray(j.JByte)(raw))
    ir = engine(prefix + "import.Moc3Import").toIr(doc, None, None, True)
    session = engine("format.eval.IrDeformationEvaluator").open(ir)

    def pose(values):
        params = j.java.util.HashMap()
        for key, val in values.items():
            params.put(key, j.JFloat(val))
        result = session.evaluate(params).getPositions()
        for k, (_, _, points, _) in meshes.items():
            if not result.containsKey(k):
                raise ValueError("missing drawable " + k)
            v = np.array(result.get(k)).reshape(-1, 2)
            if v.shape != points.shape[1:] or not np.isfinite(v).all():
                raise ValueError("invalid evaluated points")
            yield k, v

    try:
        rest = dict(pose({}))
        neutral = {k: area(v, meshes[k][0]) for k, v in rest.items()}
        if any(np.any(abs(a) <= 1e-4) for a in neutral.values()):
            raise ValueError("near-zero neutral triangle")
        stats = {}
        if args.physics:
            settings = read_json(args.manifest.parent / refs["Physics"])[
                "PhysicsSettings"
            ]
            outputs = {
                o["Destination"]["Id"] for group in settings for o in group["Output"]
            }
            tests = read_json(args.physics)
            if len(tests) < 2:
                raise ValueError("expected two or more independent chains")
            for axis, mesh in tests.items():
                if axis not in outputs or axis not in limits or mesh not in rest:
                    raise ValueError("missing chain")
                movement = {key: 0.0 for key in tests.values()}
                for value in limits[axis][::2]:
                    for k, points in pose({axis: value}):
                        if k in movement:
                            movement[k] = max(
                                movement[k], float(np.max(abs(points - rest[k])))
                            )
                if movement[mesh] <= 1e-5 or any(
                    v > 1e-5 for k, v in movement.items() if k != mesh
                ):
                    raise ValueError("inactive or coupled output " + axis)
                print(json.dumps({axis: movement}), file=sys.stderr)
            if len(set(tests.values())) != len(tests):
                raise ValueError("duplicate chain mesh")
        for group, cases in [("base", base), ("sweep", sweep)]:
            failures = {}
            events = affected = 0
            for label, values in cases.items():
                count = 0
                for k, v in pose(values):
                    bad = int(np.sum(area(v, meshes[k][0]) * neutral[k] <= 0))
                    if bad:
                        count += bad
                        failures.setdefault(k, {"first": label, "events": 0})[
                            "events"
                        ] += bad
                events += count
                affected += int(count > 0)
            stats[group] = {
                "samples": len(cases),
                "affected": affected,
                "events": events,
                "meshes": failures,
            }
        return stats
    finally:
        session.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("app", type=Path)
    p.add_argument("manifest", type=Path)
    sub = p.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check")
    check.add_argument("--roles", type=Path)
    check.add_argument("--physics", type=Path)
    for action in ("pair", "repair"):
        q = sub.add_parser(action)
        q.add_argument("project", type=Path)
        if action == "repair":
            q.add_argument("--margin", type=float, default=0.06)
            q.add_argument("recipe", type=Path)
            q.add_argument("out", type=Path)
    args = p.parse_args()
    global np, j, Moc3
    import jpype as j
    import numpy as np
    from moc3.io import Moc3

    inspect_model(args.manifest, getattr(args, "project", None))
    refs = read_json(args.manifest)["FileReferences"]
    moc = args.manifest.parent / refs["Moc"]
    raw = moc.read_bytes()
    if raw[:6] != b"MOC3\x05\x00":
        raise ValueError("requires little-endian MOC v5")
    lib = args.app.resolve() / "lib"
    j.startJVM(
        str(lib / "runtime/lib/server/libjvm.so"),
        "-Xmx1024m",
        classpath=[str(lib / "app/*")],
        convertStrings=True,
    )
    m = Moc3.from_bytes(raw)
    meshes = geometry(m)
    if args.command != "check" and args.project.suffix != ".cmo3":
        raise ValueError("expected .cmo3")
    if args.command == "check":
        results = evaluate(args, raw, m, meshes, refs)
        print(json.dumps(results))
        return 2 if any(r["affected"] for r in results.values()) else 0
    print(json.dumps(pair(args, raw, m, meshes, moc)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

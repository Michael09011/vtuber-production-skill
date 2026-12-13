"""Local production commands. All outputs must be new paths."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def inventory(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("expected input directory")
    result = {}
    for p in root.rglob("*"):
        if p.is_symlink() or not (p.is_dir() or p.is_file()):
            raise ValueError("unsafe input")
        if p.is_file():
            result[p.relative_to(root).as_posix()] = digest(p)
    if not result:
        raise ValueError("empty input")
    return result


def verify(root, recorded):
    if inventory(root) != recorded:
        raise ValueError("source inventory changed")


def read_json(path):
    if path.stat().st_size > 16 * 1024**2:
        raise ValueError("oversized JSON")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def header(path, count):
    with path.open("rb") as f:
        return f.read(count)


def inspect_model(manifest, project=None):
    root = manifest.resolve().parent

    def local(name, suffix):
        if (
            not isinstance(name, str)
            or not name.endswith(suffix)
            or any(c in name for c in "\\:%?#\0")
        ):
            raise ValueError("unsafe resource name")
        p = root
        for part in name.split("/"):
            if part in ("", ".", ".."):
                raise ValueError("unsafe resource path")
            p = p / part
            if p.is_symlink():
                raise ValueError("linked resource")
        if not p.is_file() or not p.resolve().is_relative_to(root):
            raise ValueError("missing resource")
        return p

    doc = read_json(manifest)
    refs = doc["FileReferences"]
    if doc["Version"] != 3 or not refs["Textures"]:
        raise ValueError("model version/textures")
    moc = local(refs["Moc"], ".moc3")
    sig = header(moc, 6)
    if len(sig) != 6 or sig[:4] != b"MOC3" or not sig[4] or moc.stat().st_size < 64:
        raise ValueError("MOC header")
    if project and (header(project, 4) != b"CAFF" or project.stat().st_size < 32):
        raise ValueError("CMO header")
    for file in refs["Textures"]:
        h = header(local(file, ".png"), 24)
        if (
            len(h) != 24
            or h[:16] != bytes.fromhex("89504e470d0a1a0a0000000d49484452")
            or not all(
                0 < int.from_bytes(h[i : i + 4], "big") <= 16384 for i in (16, 20)
            )
        ):
            raise ValueError("texture header")
    ids = None
    used = set()
    if "DisplayInfo" in refs:
        params = read_json(local(refs["DisplayInfo"], ".cdi3.json"))["Parameters"]
        ids = {p["Id"] for p in params}
        if len(ids) != len(params):
            raise ValueError("duplicate parameter")
    for g in doc.get("Groups", []):
        if g["Target"] == "Parameter":
            used.update(g["Ids"])
    for item in refs.get("Expressions", []):
        used.update(
            p["Id"] for p in read_json(local(item["File"], ".exp3.json"))["Parameters"]
        )
    for group in refs.get("Motions", {}).values():
        for item in group:
            if "Sound" in item:
                local(item["Sound"], ".wav")
            motion = read_json(local(item["File"], ".motion3.json"))
            used.update(c["Id"] for c in motion["Curves"] if c["Target"] == "Parameter")
    for k, suffix in [("Pose", ".pose3.json"), ("UserData", ".userdata3.json")]:
        if k in refs:
            read_json(local(refs[k], suffix))
    outputs = []
    if "Physics" in refs:
        phys = read_json(local(refs["Physics"], ".physics3.json"))
        settings = phys["PhysicsSettings"]
        if len(settings) != phys["Meta"]["PhysicsSettingCount"]:
            raise ValueError("physics count")
        for group in settings:
            used.update(i["Source"]["Id"] for i in group["Input"])
            outputs.append([o["Destination"]["Id"] for o in group["Output"]])
            used.update(outputs[-1])
    if ids is not None and used - ids:
        raise ValueError("unknown parameter reference")
    return {
        "moc_version": sig[4],
        "textures": len(refs["Textures"]),
        "physics_outputs": outputs,
        "cdi_parameters": None if ids is None else len(ids),
    }


def rig(exe, psd, out, spacing=24, atlas=2048, head=1.0, body=1.0):
    if header(psd, 4) != b"8BPS" or psd.is_symlink():
        raise ValueError("PSD input required")
    if (
        not 1 <= spacing <= 512
        or atlas not in (1024, 2048, 4096, 8192)
        or not all(0 <= s <= 2 for s in (head, body))
    ):
        raise ValueError("invalid export settings")
    original = digest(psd)
    out.mkdir(mode=0o700)
    try:
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp).resolve()
            copy = home / "avatar.psd"
            shutil.copyfile(psd, copy)
            if digest(copy) != original:
                raise ValueError("copy mismatch")
            env = {
                k: v
                for k, v in os.environ.items()
                if k in ("PATH", "LANG", "SystemRoot", "TEMP", "TMP")
            }
            env.update(
                HOME=str(home), JAVA_TOOL_OPTIONS='-Duser.home="' + str(home) + '"'
            )
            subprocess.run(
                [
                    str(exe.resolve(strict=True)),
                    "--input",
                    str(copy),
                    "--output",
                    str(out.resolve()),
                    "--mesh-pixels",
                    "--mesh-spacing",
                    str(spacing),
                    "--atlas",
                    str(atlas),
                    "--head-strength",
                    str(head),
                    "--body-strength",
                    str(body),
                    "--no-see-through",
                ],
                cwd=home,
                env=env,
                timeout=900,
                check=True,
                stdin=subprocess.DEVNULL,
                stdout=sys.stderr,
            )
        return inspect_model(out / "avatar.model3.json", out / "avatar.cmo3")
    finally:
        if digest(psd) != original:
            raise ValueError("original PSD changed")


def compare(before, after, out):
    from PIL import Image, ImageChops
    from pixels import inspect

    result = inspect(before, after)
    with Image.open(before) as a, Image.open(after) as b:
        left, right = a.convert("RGBA"), b.convert("RGBA")
        delta = ImageChops.difference(left, right)
        sheet = Image.new("RGB", (a.width * 4, a.height), "#777777")
        for i, img in enumerate((left, right)):
            sheet.paste(img, (a.width * i, 0), img)
        sheet.paste(delta.convert("RGB"), (2 * a.width, 0))
        sheet.paste(delta.getchannel("A"), (3 * a.width, 0))
        with out.open("xb") as f:
            sheet.save(f, format="PNG")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for cmd in ("snapshot", "verify"):
        p = sub.add_parser(cmd)
        p.add_argument("root", type=Path)
        p.add_argument("record", type=Path)
    p = sub.add_parser("inspect")
    p.add_argument("manifest", type=Path)
    p.add_argument("--project", type=Path)
    p = sub.add_parser("compare")
    for arg in ("before", "after", "out"):
        p.add_argument(arg, type=Path)
    for cmd in ("rig", "mcp"):
        p = sub.add_parser(cmd)
        for arg in ("exe", "psd", "out"):
            p.add_argument(arg, type=Path)
        for key, default in {
            "spacing": 24,
            "atlas": 2048,
            "head": 1.0,
            "body": 1.0,
        }.items():
            p.add_argument("--" + key, type=type(default), default=default)
    args = vars(parser.parse_args())
    cmd = args.pop("action")
    if cmd == "snapshot":
        if args["record"].resolve().is_relative_to(args["root"].resolve()):
            raise ValueError("store manifest outside source")
        data = inventory(args["root"])
        with args["record"].open("x", encoding="utf8") as f:
            json.dump(data, f, sort_keys=True)
        return
    if cmd == "verify":
        return verify(args["root"], read_json(args["record"]))
    if cmd == "mcp":
        from mcp.server.fastmcp import FastMCP

        server = FastMCP("local-avatar")

        @server.tool()
        def rig_local_psd() -> str:
            """Export only the operator-selected PSD into the preconfigured new directory."""
            return json.dumps(rig(**args))

        return server.run(transport="stdio")
    print(
        json.dumps(
            {"inspect": inspect_model, "rig": rig, "compare": compare}[cmd](**args)
        )
    )


if __name__ == "__main__":
    main()

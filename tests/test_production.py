import importlib.util
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from poses import STANDARD, plan
from production import compare, inspect_model, inventory, verify


class Production(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.d = Path(temp.name)

    def test_plan(self):
        limits = {f"channel{k}": (-1, 0, 1) for k in range(65)}
        mapping = dict(zip(STANDARD, limits))
        for role in ("left", "right"):
            limits[mapping[role]] = (0, 1, 2)
        base, extra = plan(limits, [{"channel0": 0.1}] * 7, mapping)
        self.assertEqual((len(base), len(extra)), (218, 1922))
        self.assertEqual(extra["cross/0/0"][mapping["right"]], 1)
        self.assertEqual(extra["cross/0/32"][mapping["right"]], 0)
        self.assertEqual(extra["axis/channel0/2@4"]["channel0"], 0.5)
        self.assertEqual(tuple(map(len, plan({"custom": (0, 0.2, 1)}))), (2, 14))
        with self.assertRaises(ValueError):
            plan({"a": (0, 1, 2)}, [{"unknown": 0}])
        with self.assertRaises(ValueError):
            plan({"a": (0, float("nan"), 2)})

    def test_inventory(self):
        path = self.d / "one"
        path.write_bytes(b"a")
        ref = inventory(self.d)
        verify(self.d, ref)
        path.write_bytes(b"b")
        with self.assertRaises(ValueError):
            verify(self.d, ref)
        path.unlink()
        with self.assertRaises(ValueError):
            verify(self.d, ref)

    def test_manifests(self):
        p = self.d / "demo.model3.json"
        moc = self.d / "demo.moc3"
        moc.write_bytes(b"MOC3\x05" + bytes(80))
        (self.d / "t.png").write_bytes(
            bytes.fromhex("89504e470d0a1a0a0000000d494844520000000100000001")
        )
        refs = {"Moc": moc.name, "Textures": ["t.png"]}

        def inspect():
            p.write_text(json.dumps({"Version": 3, "FileReferences": refs}))
            return inspect_model(p)

        self.assertEqual(inspect()["moc_version"], 5)
        for name in (
            "../demo.moc3",
            "/demo.moc3",
            "https://bad/file.moc3",
            "C:\\test.moc3",
            "%2e%2e/test.moc3",
        ):
            refs["Moc"] = name
            with self.assertRaises(ValueError):
                inspect()
        refs["Moc"] = moc.name
        refs["Expressions"] = [{"File": "missing.exp3.json"}]
        with self.assertRaises(ValueError):
            inspect()
        refs.pop("Expressions")
        moc.write_bytes(b"fake")
        with self.assertRaises(ValueError):
            inspect()

    def test_symlink(self):
        p = self.d / "fake"
        try:
            p.symlink_to(self.d.parent)
        except OSError:
            self.skipTest("symlinks unavailable")
        with self.assertRaises(ValueError):
            inventory(self.d)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "optional numpy")
    def test_geometry(self):
        import numpy as np
        from keyforms import area, correct, edge_floor

        faces = np.array([[0, 1, 2]])
        a = np.array([[0.0, 0.0], [1, 0], [0, 1]])
        b = a[[0, 2, 1]]
        fixed = correct([a, b, a * 0], faces, (3,), 0)
        self.assertTrue((area(fixed, faces) < 0).all())
        np.testing.assert_array_equal(fixed[0], a)
        self.assertEqual(edge_floor(a, -a, faces, -1)[0], 0)
        with self.assertRaises(ValueError):
            correct([a], faces, (1,), 2)
        with self.assertRaises(ValueError):
            correct([a], faces, (1,), 0, 0.01)
        with self.assertRaises(ValueError):
            correct([a], faces - 1, (1,), 0)

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "optional Pillow")
    def test_visual(self):
        from PIL import Image

        a, b, out = (self.d / k for k in ("a.png", "b.png", "sheet.png"))
        Image.new("RGBA", (8, 8), "red").save(a)
        Image.new("RGBA", (8, 8)).save(b)
        self.assertEqual(compare(a, b, out)["holes"], 64)
        with Image.open(out) as sheet:
            self.assertEqual(sheet.size, (32, 8))
        with self.assertRaises(FileExistsError):
            compare(a, b, out)

    @unittest.skipUnless(importlib.util.find_spec("psd_tools"), "optional PSD")
    def test_layers(self):
        from layers import assemble
        from PIL import Image

        for f, color in [("a", "red"), ("b", "green"), ("mask", "white")]:
            Image.new("RGBA", (16, 16), color).save(self.d / (f + ".png"))
        p = self.d / "layers.json"
        p.write_text(
            json.dumps(
                {
                    "neutral": "a.png",
                    "layers": [
                        {
                            "name": "Mouth",
                            "file": "a.png",
                            "mask": "mask.png",
                            "bake": "b.png",
                        }
                    ],
                }
            )
        )
        assemble(p, self.d / "test.psd")
        with self.assertRaises(FileExistsError):
            assemble(p, self.d / "test.psd")

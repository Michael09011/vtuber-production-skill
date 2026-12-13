import sys
import unittest
from pathlib import Path
import tempfile
import importlib.util

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "scripts"))
import mesh, rig, evidence, network


class Checks(unittest.TestCase):
    def test_grid(self):
        self.assertEqual(mesh.demo()["bad"], 0)
        self.assertEqual(mesh.demo()["total"], 5120)

    def test_fold(self):
        v, f = mesh.grid(1, 1)
        self.assertEqual(mesh.audit(v, f, [v[::-1], [(1-x, y) for x,y in v]])["bad"], 2)

    def test_invalid(self):
        v, f = mesh.grid(1, 1)
        for args in [(v, [[0,0,1]], [v]), (v, [[0,-1,2]], [v]),
                     (v,f,[]), (v,f,[[(float("nan"),0)]*4])]:
            with self.assertRaises(ValueError):
                mesh.audit(*args)

    def test_filter(self):
        for rate in [24, 60, 120]:
            x = 0
            for _ in range(rate):
                x = rig.smooth(x, 1, .5, 1/rate)
            self.assertAlmostEqual(x, rig.smooth(0,1,.5,1))

    def test_physics(self):
        for fps in [10,30,60]:
            x,v = 0,0
            for _ in range(fps):
                x,v = rig.spring(x,v,1,1/fps)
            self.assertAlmostEqual(x,1,places=4)
        with self.assertRaises(ValueError):
            rig.spring(0,0,1,5)

    def test_eyes(self):
        eyes = rig.eyes({"eyeBlinkRight":1,"eyeLookOutLeft":.5})
        self.assertEqual(eyes["Left"]["blink"],0)
        self.assertEqual(eyes["Right"]["blink"],1)
        self.assertEqual(eyes["Left"]["x"],.5)

    def test_visemes(self):
        self.assertEqual(len({tuple(rig.mouth({k:1},1)) for k in "AIUEO"}),5)
        self.assertEqual(rig.mouth({"A":1},0)[1:], [0,0,0])
        self.assertAlmostEqual(rig.mouth({"A":1,"I":1},1)[1],.64)

    def test_sbom(self):
        data = dict(bomFormat="CycloneDX", components=[dict(name="demo",
                  licenses=[dict(license=dict(id="MIT"))],components=[{}])])
        self.assertEqual(evidence.inventory(data)["action"],"missing")
        data["components"][0]["components"] = []
        self.assertEqual(evidence.inventory(data)["action"],"manual_review")

    def test_provenance(self):
        doc = dict(active_manifest="m", manifests={"m":{}}, validation_state="Trusted")
        self.assertEqual(evidence.provenance(doc)["action"],"manual_review")
        doc["validation_results"]={"activeManifest":{"failure":[{}]}}
        self.assertEqual(evidence.provenance(doc)["action"],"hold")
        self.assertEqual(evidence.provenance({})["action"],"hold")

    def test_local(self):
        self.assertTrue(network.allowed("ws://127.0.0.1:5000/view",5000))
        for url in ["https://example.invalid","http://127.0.0.1:5001",
                    "http://127.0.0.1:5000@example.invalid"]:
            self.assertFalse(network.allowed(url,5000))

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "Pillow optional")
    def test_png(self):
        from PIL import Image
        from pixels import inspect
        with tempfile.TemporaryDirectory() as d:
            a,b = Path(d)/"a.png",Path(d)/"b.png"
            im = Image.new("RGBA",(4,4),"white")
            im.save(a)
            self.assertEqual(inspect(a,a)["max_alpha_delta"],0)
            im.putpixel((1,1),(0,0,0,0))
            im.save(b)
            self.assertEqual(inspect(a,b)["holes"],1)

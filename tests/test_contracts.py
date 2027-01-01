import json
import unittest

from tools.build import ROOT, PRODUCTS, assets, contrast
from tools.validate import validate


class Foundation(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(len(PRODUCTS), 11)
        self.assertEqual(len({v[1] for v in PRODUCTS.values()}), len(PRODUCTS))
        for path, content in assets():
            self.assertEqual((ROOT / path).read_text(), content)
        for _, color, *_ in PRODUCTS.values():
            self.assertGreaterEqual(max(contrast(color, c) for c in ["#080a10","#ffffff"]),4.5)

    def test_manifest(self):
        data = json.loads((ROOT / "starter/manifest.json").read_text())
        validate("manifest", data)
        validate("manifest", dict(data, publishes=["cms.request.v1"]))
        for update in ({"token":"x"}, {"id":"../cms"}, {"api":["v1"]}, {"version":"latest"}):
            with self.subTest(update=update), self.assertRaises(ValueError):
                validate("manifest",dict(data,**update))

    def test_lead(self):
        lead = json.loads((ROOT / "contracts/cms-request.example.json").read_text())
        now = lead["created"]
        validate("cms-request",lead,now,now)
        validate("cms-request",lead,now-60)
        for update in ({"id":"abc"},{"phone":"----------"},{"expires":now},{"created":now+61},
                       {"message":"x"*501},{"path":"a\0b"},{"tenant":"x"},{"phone":"1"*16}):
            with self.subTest(fields=list(update)), self.assertRaises(ValueError):
                validate("cms-request",dict(lead,**update),now)
        with self.assertRaises(ValueError):
            validate("cms-request",lead,now,now+1)
        with self.assertRaises(ValueError):
            validate("cms-request",lead,lead["expires"])

"""Copy an independent static starter into a new directory."""
import argparse
import json
from pathlib import Path
import shutil
from build import ROOT, PRODUCTS

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("product", choices=PRODUCTS)
parser.add_argument("destination", type=Path)
args = parser.parse_args()
target = args.destination
if target.resolve().is_relative_to((ROOT / "ui").resolve()):
    parser.error("Choose a directory outside ui")
if target.exists():
    parser.error("Destination already exists")
target.mkdir(parents=True)
product = args.product
name = "Bazaltix " + PRODUCTS[product][0]
manifest = json.loads((ROOT / "starter/manifest.json").read_text())
manifest.update(id=product, name=name)
discovery = target / ".well-known"
discovery.mkdir()
(discovery / "bazaltix.json").write_text(json.dumps(manifest, indent=2) + "\n")
html = (ROOT / "starter/index.html").read_text().replace("../ui/", "ui/")
html = html.replace("hub.svg", product + ".svg").replace('data-bz="hub"', f'data-bz="{product}"')
(target / "index.html").write_text(html.replace("Bazaltix Sample", name))
(target / "ui/icons").mkdir(parents=True)
for path in ("bazaltix.css", "colors.css", f"icons/{product}.svg"):
    shutil.copyfile(ROOT / "ui" / path, target / "ui" / path)
print(target / "index.html")

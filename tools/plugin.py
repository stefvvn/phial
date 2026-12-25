"""Packs the Stream Deck plugin: python tools/plugin.py FOLDER VERSION OUT.streamDeckPlugin

FOLDER holds the program and what it needs."""
import json, os, sys, zipfile

folder, version, out = sys.argv[1:4]
ROOT = "com.stefvvn.phial.sdPlugin/"
manifest = json.load(open("streamdeck/manifest.json", encoding="utf-8"))
manifest["Version"] = version + ".0"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr(ROOT + "manifest.json", json.dumps(manifest, indent=2))
    for name in sorted(os.listdir(folder)): z.write(os.path.join(folder, name), ROOT + name)
    for name in sorted(os.listdir("assets/streamdeck")): z.write("assets/streamdeck/" + name, ROOT + "images/" + name)

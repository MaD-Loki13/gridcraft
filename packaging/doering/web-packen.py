#!/usr/bin/env python3
"""DoeringCraft: packt die WebAssembly-Datei der Web-Fassung, falls sie für GitHub zu groß ist.

Aufruf: web-packen.py <dist/web>

GitHub nimmt keine Datei über 100 MB an. Ist die WebAssembly-Datei größer als 90 MB, wird sie
gzip-gepackt als <name>_bg.wgz abgelegt; index.html lädt sie dann und entpackt sie im Browser
(DecompressionStream). Die Endung .wgz kennt kein Webserver, er liefert die Datei also unverändert
aus. Eine kleinere Datei bleibt, wie sie ist, und index.html wird nicht angefasst.
"""
import glob
import gzip
import os
import re
import shutil
import sys

NL = chr(10)
GRENZE = 90 * 1024 * 1024


def main():
    if len(sys.argv) != 2:
        sys.exit("Aufruf: web-packen.py <dist/web>")
    ordner = sys.argv[1]
    dateien = glob.glob(os.path.join(ordner, "gridcraft-web-*_bg.wasm"))
    if len(dateien) != 1:
        sys.exit(f"web-packen.py: genau eine gridcraft-web-*_bg.wasm erwartet, gefunden: {len(dateien)}")
    quelle = dateien[0]
    groesse = os.path.getsize(quelle)
    name = os.path.basename(quelle)[: -len(".wasm")]
    if groesse <= GRENZE:
        print(f"web-packen.py: {name}.wasm hat {groesse} Bytes (bis {GRENZE}), bleibt unverändert")
        return
    seite = os.path.join(ordner, "index.html")
    with open(seite, encoding="utf-8") as f:
        html = f.read()
    alt = "const wasm = await init({ module_or_path: './" + name + ".wasm' });"
    if html.count(alt) != 1:
        sys.exit("web-packen.py: Aufruf von init() in index.html nicht gefunden; Trunk schreibt ihn anders als erwartet")
    neu = NL.join([
        "// DoeringCraft: Die WebAssembly-Datei liegt gzip-gepackt daneben (packaging/doering/web-packen.py).",
        "const gepackt = await fetch('./" + name + ".wgz');",
        "if (!gepackt.ok) throw new Error('WebAssembly-Datei nicht geladen: HTTP ' + gepackt.status);",
        "const wasm = await init({ module_or_path: new Response(gepackt.body.pipeThrough(new DecompressionStream('gzip')), { headers: { 'Content-Type': 'application/wasm' } }) });",
    ])
    html = html.replace(alt, neu)
    html, n = re.subn(r'<link rel="preload" href="\./' + re.escape(name) + r'\.wasm"[^>]*>', "", html)
    if n != 1:
        sys.exit("web-packen.py: Vorlade-Verweis auf die WebAssembly-Datei nicht gefunden")
    ziel = os.path.join(ordner, name + ".wgz")
    with open(quelle, "rb") as ein, gzip.GzipFile(ziel, "wb", compresslevel=9, mtime=0) as aus:
        shutil.copyfileobj(ein, aus, 1 << 20)
    os.remove(quelle)
    with open(seite, "w", encoding="utf-8", newline=NL) as f:
        f.write(html)
    print(f"web-packen.py: {name}.wasm hatte {groesse} Bytes, gepackt als {name}.wgz mit {os.path.getsize(ziel)} Bytes")


if __name__ == "__main__":
    main()

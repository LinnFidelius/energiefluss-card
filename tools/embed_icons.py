#!/usr/bin/env python3
"""Bettet die Symbole der Smart-Home-Icons als data-URIs in energiefluss-card.js ein (Blöcke EF_ICONS und EF_MONO).

Aufruf: python3 tools/embed_icons.py [Pfad zum Repo smart-home-icons]
Ohne Pfad werden die Dateien aus icons/ verwendet (Kopie des letzten Stands, wird beim Aufruf mit Pfad erneuert).
Stile: 3d (mit Sockel), 3d-frei, 2d (mit Sockel), 2d-frei, icon (Icon ohne Sockel). Linie kommt aus mono-paths.json.
"""
import base64, json, pathlib, re, shutil, sys

root = pathlib.Path(__file__).resolve().parent.parent
STYLES = {'3d': 'src/3d', '3d-frei': 'frei/3d', '2d': 'src/2d', '2d-frei': 'frei/2d', 'icon': 'icons/frei'}

if len(sys.argv) > 1:
    shi = pathlib.Path(sys.argv[1])
    shutil.rmtree(root / 'icons', ignore_errors=True)
    for style, sub in STYLES.items():
        (root / 'icons' / style).mkdir(parents=True)
        for p in sorted((shi / sub).glob('*.svg')):
            shutil.copy(p, root / 'icons' / style / p.name)
    shutil.copy(shi / 'dist' / 'mono-paths.json', root / 'icons' / 'mono-paths.json')

icons = {}
for style in STYLES:
    for p in sorted((root / 'icons' / style).glob('*.svg')):
        icons[f'{style}/{p.stem}'] = 'data:image/svg+xml;base64,' + base64.b64encode(p.read_bytes()).decode()
js = root / 'energiefluss-card.js'
src = js.read_text(encoding='utf-8')
block = '// ICONS-START (automatisch erzeugt von tools/embed_icons.py)\nconst EF_ICONS = ' + \
    json.dumps(icons, indent=1) + ';\n// ICONS-END'
new, n = re.subn(r'// ICONS-START.*?// ICONS-END', lambda m: block, src, flags=re.S)
if n != 1:
    sys.exit('Marker ICONS-START/ICONS-END nicht gefunden')
mono = json.loads((root / 'icons' / 'mono-paths.json').read_text())
mblock = '// MONO-START (automatisch erzeugt)\nconst EF_MONO = ' + json.dumps(mono, separators=(',', ':')) + ';\n// MONO-END'
new, n = re.subn(r'// MONO-START.*?// MONO-END', lambda m: mblock, new, flags=re.S)
if n != 1:
    sys.exit('Marker MONO-START/MONO-END nicht gefunden')
js.write_text(new, encoding='utf-8')
print(f'{len(icons)} Bilder, {len(mono)} Linien-Symbole eingebettet')

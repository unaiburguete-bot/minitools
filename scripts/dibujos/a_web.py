"""Pasa los dibujos de out/ a WebP: 400 px los normales y 640 px los grandes.
Uso: python scripts/dibujos/a_web.py src/assets/3d
"""
import glob, os, sys
from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__))
dst = sys.argv[1]; os.makedirs(dst, exist_ok=True); tot = 0
GRANDES = {'play_claro': 'play-g', 'nota_clara': 'nota-g', 'nomina': 'nomina-g', 'seguidor_claro': 'seguidor-g'}
def guarda(im, lado, nombre):
    global tot
    if im.width > lado: im = im.resize((lado, lado), Image.LANCZOS)
    p = f'{dst}/{nombre}.webp'; im.save(p, 'WEBP', quality=82, method=6, alpha_quality=85); tot += os.path.getsize(p)
for f in sorted(glob.glob(os.path.join(AQUI, 'out', 'i-*.png'))):
    n = os.path.basename(f)[2:-4]; im = Image.open(f).convert('RGBA')
    if n in GRANDES: guarda(im, 640, GRANDES[n])
    if n not in ('play_claro', 'nota_clara', 'seguidor_claro'): guarda(im, 260 if n.startswith('moneda_') else 400, n)
for n in ('blanco', 'color', 'bola'): guarda(Image.open(os.path.join(AQUI, 'out', f'anillo-{n}.png')).convert('RGBA'), 900, f'anillo-{n}')
print(len(os.listdir(dst)), 'dibujos,', round(tot/1024), 'KB')

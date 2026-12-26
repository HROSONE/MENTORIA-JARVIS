#!/usr/bin/env python3
"""Terreno real: relevo (Terrarium/AWS, SRTM) + satélite (Sentinel-2 cloudless 2016, EOX; crédito obrigatório). Uso: lugares.py nome lat lon km [zoom_sat]
Saída: midia/tex/sat_<nome>.jpg (3072 px) e rel_<nome>.png (512 px; altura = (R*256+G)/16 - 100 m)."""
import sys, math, io, os, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
nome, lat, lon, km = sys.argv[1], *map(float, sys.argv[2:5]); AQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'midia', 'tex'); os.makedirs(AQ, exist_ok=True)
def px(la, lo, z): n = 256 * 2 ** z; r = math.radians(la); return (lo + 180) / 360 * n, (1 - math.asinh(math.tan(r)) / math.pi) / 2 * n
def get(u):
    for _ in range(3):
        try: return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (compatible; media-search/1.0)'}), timeout=40).read())).convert('RGB')
        except Exception as e: err = e
    raise err
def mosaico(url, z):
    mpp = 156543.034 * math.cos(math.radians(lat)) / 2 ** z; L = km * 1000 / mpp; cx, cy = px(lat, lon, z); x0, y0 = cx - L / 2, cy - L / 2; T = [(x, y) for x in range(int(x0 // 256), int((x0 + L) // 256) + 1) for y in range(int(y0 // 256), int((y0 + L) // 256) + 1)]
    with ThreadPoolExecutor(6) as ex: I = list(ex.map(lambda t: get(url.format(z=z, x=t[0], y=t[1])), T))
    bx, by = T[0]; o = Image.new('RGB', ((T[-1][0] - bx + 1) * 256, (T[-1][1] - by + 1) * 256)); [o.paste(i, ((t[0] - bx) * 256, (t[1] - by) * 256)) for t, i in zip(T, I)]; print(nome, z, len(T), 'blocos', round(mpp, 1), 'm/px'); return o, (x0 - bx * 256, y0 - by * 256, x0 - bx * 256 + L, y0 - by * 256 + L)
zs = int(sys.argv[5]) if len(sys.argv) > 5 else 14
o, c = mosaico('https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg', zs); o.crop(tuple(map(int, c))).resize((3072, 3072), Image.LANCZOS).save(f'{AQ}/sat_{nome}.jpg', quality=93)
o, c = mosaico('https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png', min(13, zs)); a = np.asarray(o, np.float32); h = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768; h = np.asarray(Image.fromarray(h).crop(tuple(map(int, c))).resize((512, 512), Image.BICUBIC)); print('altura', h.min(), h.max()); q = np.clip((h + 100) * 16, 0, 65535).astype(np.uint16); Image.fromarray(np.dstack([q >> 8, q & 255, q * 0]).astype(np.uint8)).save(f'{AQ}/rel_{nome}.png')

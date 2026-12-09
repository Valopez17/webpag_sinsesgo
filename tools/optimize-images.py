#!/usr/bin/env python3
"""Genera las versiones optimizadas (AVIF/WebP) de las imágenes del sitio.

- Los originales NO se tocan: siguen en assets/img/photos y assets/img/*.png (respaldo y fuente).
- Las salidas van a assets/img/opt/ con un hash del contenido en el nombre
  (p. ej. hero-zocalo-m.3fa91c2e.avif). Si una imagen cambia, cambia su URL, por eso
  _headers puede cachearlas "immutable" sin riesgo.
- Escribe tools/images-manifest.json con tamaños, dimensiones y métricas de calidad (PSNR/SSIM).

Uso (desde la raíz del repositorio):  python3 tools/optimize-images.py
Requiere Pillow con AVIF y WebP; numpy y scikit-image solo para las métricas (opcionales).
Después de regenerar, actualizar las URL en assets/css/styles.css e index.html con los nombres nuevos.
"""
import hashlib, io, json, os, re
from PIL import Image

OUT = 'assets/img/opt'
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(os.path.join(OUT, f))

try:
    import numpy as np
    from skimage.metrics import structural_similarity as ssim
except Exception:
    np = ssim = None

AVIF_Q, WEBP_Q = 60, 84
manifest = {}

def quality(orig, enc_bytes):
    if np is None:
        return {}
    dec = Image.open(io.BytesIO(enc_bytes)).convert('RGB').resize(orig.size, Image.LANCZOS)
    a, b = np.asarray(orig.convert('RGB')).astype('float64'), np.asarray(dec).astype('float64')
    mse = ((a - b) ** 2).mean()
    psnr = 99.0 if mse == 0 else 10 * np.log10(255 ** 2 / mse)
    s = ssim(np.asarray(orig.convert('L')), np.asarray(dec.convert('L')), data_range=255)
    return {'psnr_db': round(float(psnr), 2), 'ssim': round(float(s), 4)}

def save(img, stem, fmt, src_ref, **kw):
    buf = io.BytesIO()
    img.save(buf, fmt, **kw)
    data = buf.getvalue()
    h = hashlib.sha256(data).hexdigest()[:8]
    name = f'{stem}.{h}.{fmt.lower()}'
    open(os.path.join(OUT, name), 'wb').write(data)
    m = {'file': f'{OUT}/{name}', 'bytes': len(data), 'size': list(img.size)}
    if fmt in ('AVIF', 'WEBP') and kw.get('lossless') is not True and src_ref is not None:
        m.update(quality(src_ref, data))
    manifest[name] = m
    return name

def resized(im, w):
    return im if im.width <= w else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)

# --- Fotografías del hero: escritorio (resolución original) y móvil (900 px de ancho) ---
for key in ('zocalo', 'jovenes', 'calle'):
    path = f'assets/img/photos/{key}.jpg'
    im = Image.open(path).convert('RGB')
    manifest[f'orig:{key}.jpg'] = {'file': path, 'bytes': os.path.getsize(path), 'size': list(im.size)}
    for tag, w in (('d', im.width), ('m', 900)):
        v = resized(im, w)
        save(v, f'hero-{key}-{tag}', 'AVIF', v, quality=AVIF_Q, speed=2)
        save(v, f'hero-{key}-{tag}', 'WEBP', v, quality=WEBP_Q, method=6)

# --- Fotografía de "Especialización electoral" (se muestra en un marco, hasta ~45 % del ancho) ---
path = 'assets/img/photos/plaza-caminando.png'
im = Image.open(path).convert('RGB')
manifest['orig:plaza-caminando.png'] = {'file': path, 'bytes': os.path.getsize(path), 'size': list(im.size)}
for w in (560, 1122):
    v = resized(im, w)
    save(v, f'plaza-{w}', 'AVIF', v, quality=AVIF_Q, speed=2)
    save(v, f'plaza-{w}', 'WEBP', v, quality=WEBP_Q, method=6)

# --- Logos (se muestran a 44 y 64 px de alto; 560 px de ancho cubre pantallas 3x) ---
for key in ('ink', 'ivory'):
    path = f'assets/img/logo-{key}.png'
    im = Image.open(path).convert('RGBA')
    manifest[f'orig:logo-{key}.png'] = {'file': path, 'bytes': os.path.getsize(path), 'size': list(im.size)}
    save(resized(im, 560), f'logo-{key}-560', 'WEBP', None, lossless=True, method=6)

json.dump(manifest, open('tools/images-manifest.json', 'w'), indent=1, ensure_ascii=False)
for k, v in manifest.items():
    print(f"{k:34s} {v['bytes']/1024:8.1f} KB  {v['size']}  {v.get('ssim','')}")

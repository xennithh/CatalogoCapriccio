# -*- coding: utf-8 -*-
"""Prepara los assets de la carta impresa de Capriccio.

Decoración botánica: Documents\\pcs\\fondos (acuarelas y esquinas).
Marca: Documents\\pcs\\logo-capriccio-script.png y logo-capriccio-fb.jpg.
Salida: carta-impresa\\assets\\
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PCS = Path(r"C:\Users\ALMC-RL\Documents\pcs")
FONDOS = PCS / "fondos"
FOTOS = PCS / "fotos"
QR_TORTAS = PCS / "QR TORTAS.jpeg"
BASE = Path(r"C:\Users\ALMC-RL\Documents\pcs\carta-impresa")
ASSETS = BASE / "assets"
FOTOS_OUT = ASSETS / "fotos"
FB = PCS / "logo-capriccio-fb.jpg"
SCRIPT = PCS / "logo-capriccio-script.png"
ROSA = (250, 229, 236)  # fondo exacto del logo de Facebook


def quitar_blanco(im: Image.Image, gain: float = 1.18) -> Image.Image:
    """Convierte el fondo blanco en transparencia (color a alfa)."""
    arr = np.asarray(im.convert("RGB")).astype(np.float32)
    a = (255.0 - arr).max(axis=2) / 255.0
    a = np.clip(a * gain, 0, 1)
    col = 255.0 + (arr - 255.0) / np.maximum(a[..., None], 1e-4)
    col = np.clip(col, 0, 255)
    rgba = np.dstack([col, (a * 255)]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def quitar_fondo(im: Image.Image, bg=ROSA, t0: float = 9.0,
                 t1: float = 40.0) -> Image.Image:
    """Convierte un fondo liso (rosa del logo) en transparencia."""
    arr = np.asarray(im.convert("RGB")).astype(np.float32)
    b = np.array(bg, dtype=np.float32)
    dist = np.sqrt(((arr - b) ** 2).sum(axis=2))
    a = np.clip((dist - t0) / (t1 - t0), 0, 1)
    a_img = Image.fromarray((a * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(0.6))
    a = np.asarray(a_img).astype(np.float32) / 255.0
    col = b + (arr - b) / np.maximum(a[..., None], 0.12)
    col = np.clip(col, 0, 255)
    rgba = np.dstack([col, a * 255]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def upscale(im: Image.Image, factor: float) -> Image.Image:
    w, h = im.size
    return im.resize((round(w * factor), round(h * factor)), Image.LANCZOS)


def preparar_rosa() -> None:
    """Textura de papel rosa palo (fondo del logo, con grano fino)."""
    W, H = 2480, 3508
    rng = np.random.default_rng(7)
    base = np.empty((H, W, 3), dtype=np.float32)
    base[:] = ROSA
    # manchas de papel muy suaves
    low = rng.normal(0, 1, (H // 24, W // 24)).astype(np.float32)
    low = (low - low.min()) / max(float(np.ptp(low)), 1e-6) * 255.0
    low = Image.fromarray(low.astype(np.uint8)).resize((W, H), Image.BICUBIC)
    base += ((np.asarray(low, dtype=np.float32) - 127.0) / 127.0 * 1.8)[..., None]
    # grano fino y fibras
    base += rng.normal(0, 0.9, (H, W, 1))
    base += rng.normal(0, 0.45, (H, 1, 1))
    reg = np.clip(base, 0, 255).astype(np.uint8)
    Image.fromarray(reg).save(ASSETS / "rosa.jpg", "JPEG", quality=92,
                              optimize=True)
    print("rosa.jpg", W, H, "media", reg.reshape(-1, 3).mean(0).round(1))


def preparar_marca() -> None:
    """Logo manuscrito, recortado y ampliado para impresión."""
    im = Image.open(SCRIPT).convert("RGBA")
    a = np.asarray(im.getchannel("A"))
    ys, xs = np.where(a > 10)
    caja = (max(0, xs.min() - 3), max(0, ys.min() - 3),
            min(im.width, xs.max() + 4), min(im.height, ys.max() + 4))
    im = im.crop(caja)
    im = upscale(im, 1.5)
    # suavizar el borde del alfa sin tocar el color
    r, g, b, al = im.split()
    al = al.filter(ImageFilter.GaussianBlur(0.4))
    im = Image.merge("RGBA", (r, g, b, al))
    im.save(ASSETS / "logo-script.png", optimize=True)
    print("logo-script.png", im.size, "caja", caja)


def preparar_fb() -> None:
    """Recorta la colibrí y las flores del logo de Facebook."""
    fb = Image.open(FB).convert("RGB")
    piezas = {
        "fb-flores.png": ((2300, 0, 3175, 420), 1.55),
        # toda la mata de flores amarillas, sin cortar los pétalos de arriba
        "fb-amarillas.png": ((20, 640, 920, 1216), 1.50),
        "fb-colibri.png": ((640, 40, 1000, 380), 2.00),
    }
    for out, (caja, factor) in piezas.items():
        cut = quitar_fondo(fb.crop(caja))
        cut = upscale(cut, factor)
        cut.save(ASSETS / out, optimize=True)
        print(out, cut.size)


def preparar_flores() -> None:
    for name, out in (("menu bodas aesthetic rosa.png", "corner-floral.png"),
                      ("menu bodas aesthetic rosa (1).png", "corner-leaves.png")):
        cut = quitar_blanco(Image.open(FONDOS / name), 1.18)
        up = upscale(cut, 3.0)
        up.save(ASSETS / out, optimize=True)
        print(out, up.size)
    for i, f in enumerate(sorted(FONDOS.glob("Rosa Amarillo*.png")), 1):
        cut = quitar_blanco(Image.open(f), 1.35)
        up = upscale(cut, 2.2)
        up.save(ASSETS / f"flor-{i}.png", optimize=True)
        print(f"flor-{i}.png", up.size)
    # nueva acuarela de `fondos`: magnolias crema con brotes amarillos
    name, out = "FLORS1 (2).png", "flor-magnolias.png"
    cut = quitar_blanco(Image.open(FONDOS / name), 1.35)
    up = upscale(cut, 2.2)
    bbox = up.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox()
    pad = 12
    up = up.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad),
                  min(up.width, bbox[2] + pad), min(up.height, bbox[3] + pad)))
    up.save(ASSETS / out, optimize=True)
    print(out, up.size)


def preparar_qr_tortas() -> None:
    """Recorta el QR de tortas (con su margen de silencio) y lleva su fondo rosa
    al mismo papel de la carta que el QR de comidas (#fffaf5), para que la
    tarjeta se vea limpia y ambos códigos combinen."""
    im = Image.open(QR_TORTAS).convert("RGB")
    arr = np.asarray(im).astype(np.float32)
    # fondo rosa claro: mediana de los píxeles claros (ignora marco y módulos)
    claros = arr[arr.sum(axis=2) > 600]
    fondo = np.median(claros.reshape(-1, 3), axis=0)
    dist = np.abs(arr - fondo).sum(axis=2)
    # ignora el marco fino del borde de la imagen original
    interior = dist[30:-30, 30:-30] > 90
    ys, xs = np.where(interior)
    m = 24
    x0, x1 = xs.min() + 30, xs.max() + 1 + 30
    y0, y1 = ys.min() + 30, ys.max() + 1 + 30
    cut = arr[y0 - m:y1 + m, x0 - m:x1 + m]
    papel = np.array([255, 250, 245], dtype=np.float32)  # #fffaf5
    norm = np.clip(cut / fondo * papel, 0, 255).astype(np.uint8)
    out = Image.fromarray(norm, "RGB")
    out.save(ASSETS / "qr-tortas.png", optimize=True)
    print("qr-tortas.png", out.size)


def preparar_rama() -> None:
    """Rama grande de camelias rosadas extraída de la tarjeta verde de
    `fondos` (fondo verde -> transparencia por distancia de color)."""
    tarjeta = Image.open(FONDOS / "900w-e12aE46wqRM.jpg").convert("RGB")
    crop = tarjeta.crop((395, 600, 900, 1600))
    arr = np.asarray(crop).astype(np.float32)
    bg = np.array([57.5, 76.5, 47.5], dtype=np.float32)
    dist = np.sqrt(((arr - bg) ** 2).sum(axis=2))
    a = np.clip((dist - 20.0) / 42.0, 0, 1)
    a_img = Image.fromarray((a * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(0.5))
    a = np.asarray(a_img).astype(np.float32) / 255.0
    a[:330, :195] = 0.0  # borra restos del texto de la tarjeta
    col = bg + (arr - bg) / np.maximum(a[..., None], 0.35)
    col = np.clip(col, 0, 255)
    rgba = np.dstack([col, a * 255]).astype(np.uint8)
    cut = Image.fromarray(rgba, "RGBA")
    bbox = cut.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox()
    cut = cut.crop(bbox)
    cut = upscale(cut, 2.0)
    cut.save(ASSETS / "rama-grande.png", optimize=True)
    print("rama-grande.png", cut.size)


def preparar_fotos() -> None:
    FOTOS_OUT.mkdir(parents=True, exist_ok=True)
    mapa = {
        "pizza": "pizza.jpg",
        "ensalada": "Gemini_Generated_Image_4efm4o4efm4o4efm.jpg",
        "brunch": "Gemini_Generated_Image_3n0k6b3n0k6b3n0k (1).jpg",
        "helados": "Gemini_Generated_Image_mdxo0xmdxo0xmdxo.jpg",
        "helados-v": "Gemini_Generated_Image_y3r54yy3r54yy3r5.jpg",
        "postres": "Ensalada.jpg",
        "postres-v": "Gemini_Generated_Image_fybq0xfybq0xfybq.jpg",
        "jugos": "Gemini_Generated_Image_m347jum347jum347.jpg",
        "cafes": "cafes_31.jpg",
        "frappe": "Frapp_TE_Frio_Caliente.jpg",
        "bebidas": "cafe_4.2.jpg",
        "cafe-libro": "cafes (2).jpg",
    }
    for clave, nombre in mapa.items():
        im = ImageOps.exif_transpose(Image.open(FOTOS / nombre)).convert("RGB")
        im = ImageEnhance.Color(im).enhance(1.04)
        im = ImageEnhance.Contrast(im).enhance(1.03)
        im = ImageEnhance.Brightness(im).enhance(1.01)
        im.thumbnail((1700, 1700), Image.LANCZOS)
        im.save(FOTOS_OUT / f"{clave}.jpg", "JPEG", quality=88, optimize=True)
        print(f"foto {clave}.jpg {im.size}")


AI_FOTOS = PCS / "Capriccio Arequipa" / "assets"
# Fotos de IA de platos que SÍ están en la carta de comidas (manifest -> ids)
AI_BASES = {
    "crepe-carolina": "SdsCkkEnrS7dMKMr8",  # Postres · Crepe Carolina
    "green-day": "EYqtzfgshpGBHkfeh",      # Jugos verdes · Green Day
    "pancho-villa": "2zkaHQkE2QL4bYb4x",   # Sandwiches Especiales · Pancho Villa
    "summer-love": "DwdKHCsrqtKxbcp6k",    # Jugos verdes · Summer Love
}


def preparar_fotos_ai() -> None:
    """Convierte las fotos de IA (webp) de platos de la carta a jpg."""
    FOTOS_OUT.mkdir(parents=True, exist_ok=True)
    for clave, ident in AI_BASES.items():
        im = Image.open(AI_FOTOS / f"{ident}-900.webp").convert("RGB")
        im = ImageEnhance.Color(im).enhance(1.04)
        im = ImageEnhance.Contrast(im).enhance(1.03)
        im.save(FOTOS_OUT / f"{clave}.jpg", "JPEG", quality=90, optimize=True)
        print(f"foto AI {clave}.jpg {im.size}")


FONDO_TENUE = (250, 229, 236)  # rosa palo exacto del logo de Facebook
PORTADA_FOTO = (PCS / "carta-comidas-web" / "extraccion" / "carta30"
                / "imagenes" / "p02_x190_1076x748.jpg")
PORTADA_FUERZA = 0.60  # algo tenue, pero bien visible
TENUE_BASES = {
    "bebidas": "bebidas.jpg",
    "brunch": "brunch.jpg",
    "cafe-libro": "cafe-libro.jpg",
    "cafes": "cafes.jpg",
    "ensalada": "ensalada.jpg",
    "frappe": "frappe.jpg",
    "copas": "helados-v.jpg",
    "jugos": "jugos.jpg",
    "pizza": "pizza.jpg",
    "postres-v": "postres-v.jpg",
    "crepe-carolina": "crepe-carolina.jpg",
    "green-day": "green-day.jpg",
    "pancho-villa": "pancho-villa.jpg",
    "summer-love": "summer-love.jpg",
}

TENUE_FUERZA = 0.15  # proporción de foto sobre el rosa palo


def _smooth(t: np.ndarray) -> np.ndarray:
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def preparar_tenues() -> None:
    """Versiones tenues (15 % foto sobre rosa palo) de las fotos de platos.

    Cada hoja interior lleva una foto en la mitad izquierda y otra en la
    derecha: ambas se funden de forma gradual hacia la línea central (lado
    del corte) y hacia el borde superior; el borde exterior y el inferior
    sangran fuera de la hoja. Salen en horizontal 4:3 (-h-) y vertical 3:4
    (-v-), para lado izquierdo (-izq) o derecho (-der).
    """
    bg = np.array(FONDO_TENUE, dtype=np.float32) / 255.0
    for viejo in FOTOS_OUT.glob("tenue-*.jpg"):
        viejo.unlink()
    for clave, nombre in TENUE_BASES.items():
        base = Image.open(FOTOS_OUT / nombre).convert("RGB")
        for orient, W, H in (("h", 1200, 900), ("v", 900, 1200)):
            im = ImageOps.fit(base, (W, H), Image.LANCZOS, centering=(0.5, 0.5))
            arr = np.asarray(im).astype(np.float32) / 255.0
            gray = arr.mean(axis=2, keepdims=True)
            arr = np.clip(gray + (arr - gray) * 0.85, 0, 1)
            tenue = bg + (arr - bg) * TENUE_FUERZA
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            u = xx / (W - 1)
            v = yy / (H - 1)
            # el borde superior se desvanece; el inferior sangra fuera de hoja
            sy = _smooth(v / 0.28)
            for lado in ("izq", "der"):
                ul = u if lado == "izq" else 1.0 - u
                # plena desde el borde exterior hasta 45 %; fundido hasta 0 en 90 %
                sx = _smooth((0.90 - ul) / (0.90 - 0.45))
                keep = (sx * sy)[..., None]
                out = bg + (tenue - bg) * keep
                img = Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8))
                img.save(FOTOS_OUT / f"tenue-{clave}-{orient}-{lado}.jpg",
                         "JPEG", quality=86, optimize=True)
        print(f"tenue-{clave}-{{h,v}}-{{izq,der}}.jpg listos")


def preparar_portada() -> None:
    """Foto de portada: sándwich de ciabatta, un poco tenue sobre rosa palo.

    Ocupa la esquina inferior derecha (sangra derecha e inferior) y se funde
    de forma gradual hacia la línea central y el borde superior."""
    base = Image.open(PORTADA_FOTO).convert("RGB")
    W = 1500
    H = round(W * base.height / base.width)
    im = base.resize((W, H), Image.LANCZOS)
    arr = np.asarray(im).astype(np.float32) / 255.0
    gray = arr.mean(axis=2, keepdims=True)
    arr = np.clip(gray + (arr - gray) * 0.9, 0, 1)
    bg = np.array(FONDO_TENUE, dtype=np.float32) / 255.0
    tenue = bg + (arr - bg) * PORTADA_FUERZA
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / (W - 1)
    v = yy / (H - 1)
    sx = _smooth(u / 0.30)
    sy = _smooth(v / 0.34)
    keep = (sx * sy)[..., None]
    out = bg + (tenue - bg) * keep
    img = Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8))
    img.save(FOTOS_OUT / "portada-sandwich.jpg", "JPEG", quality=90, optimize=True)
    print("portada-sandwich.jpg", img.size)


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    preparar_rosa()
    preparar_marca()
    preparar_fb()
    preparar_flores()
    preparar_qr_tortas()
    preparar_rama()
    preparar_fotos()
    preparar_fotos_ai()
    preparar_tenues()
    preparar_portada()
    print("Assets listos en", ASSETS)

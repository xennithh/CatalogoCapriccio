# -*- coding: utf-8 -*-
"""Genera la carta de comidas web de Capriccio.

Fuente: datos.json (extraido del PDF 30-10-2026 + cafeteria.pdf).
Salida: index.html + assets/ (fotos optimizadas, collage de fondo, fuentes).
Copia opcional a la web publicada en catalogo/web/carta-comidas/.
"""
from __future__ import annotations

import json
import shutil
import sys
from datetime import date
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageOps
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = Path(r"C:\Users\ALMC-RL\Documents\pcs\carta-comidas-web")
PCS = Path(r"C:\Users\ALMC-RL\Documents\pcs")
FOTOS = PCS / "fotos"
FONDOS = PCS / "fondos"
RENDERS = BASE / "extraccion" / "carta30" / "hojas-render"
FUENTES = PCS / "Capriccio Arequipa" / "carta-2026" / "_fuentes"
ASSETS = BASE / "assets"
HOSTING = Path(r"C:\Users\ALMC-RL\Documents\catalogo\web\carta-comidas")

FOTO_MAP = {
    "ensalada_verde": FOTOS / "Gemini_Generated_Image_4efm4o4efm4o4efm.jpg",
    "combo": FOTOS / "Gemini_Generated_Image_3n0k6b3n0k6b3n0k.jpg",
    "helados": FOTOS / "Gemini_Generated_Image_7tmggl7tmggl7tmg.jpg",
    "bebidas": FOTOS / "cafe_4.2.jpg",
    "frappe": FOTOS / "Frapp_TE_Frio_Caliente.jpg",
    "pizza": FOTOS / "pizza.jpg",
    "postres": FOTOS / "ensaladafrutas.jpg",
    "jugos": FOTOS / "Jugos_Grendey.jpg",
    "cafes": FOTOS / "cafes.jpg",
}
CAPTIONS = {
    "ensalada": "frutas frescas",
    "ensalada_verde": "ensalada con palta",
    "combo": "torta + café",
    "helados": "copa de helado",
    "bebidas": "bebidas de la casa",
    "frappe": "frappuccino de la casa",
    "pizza": "pizzetas al horno",
    "postres": "frutas de estación",
    "jugos": "jugos naturales",
    "cafes": "barra de café",
    "cafes2": "cafés y bebidas",
}
PIE_FOTOS = {
    "pizzetas": "Pizzetas y lasagna, recién horneadas.",
    "ensaladas": "Ensaladas frescas, armadas al momento.",
    "combos": "Porción de torta y café recién pasado.",
    "helados": "Copas y helados de la casa.",
    "postres": "Frutas de estación y repostería de la casa.",
    "bebidas": "Cafés, tés y bebidas frías.",
    "jugos": "Jugos y verdes, sin conservantes.",
    "cafes": "Café pasado al momento, tres tamaños.",
    "frappe": "Frappuccinos cremosos, tres tamaños.",
}

FONDO_HOJAS = ["hoja-02.jpg", "hoja-05.jpg", "hoja-10.jpg", "hoja-13.jpg"]

# Decoración botánica de la web: acuarelas de pcs\fondos (fondo blanco -> alfa)
# destino: (archivo fuente, ganancia de alfa, ancho final en px)
DECO_FUENTES = {
    "deco-ramo.webp": ("menu bodas aesthetic rosa.png", 1.18, 920),
    "deco-hojas.webp": ("menu bodas aesthetic rosa (1).png", 1.18, 780),
    "deco-flor-a.webp": ("Rosa Amarillo y Verde Ilustrado Cumpleaños Invitación (5).png", 1.32, 440),
}


def quitar_blanco(im: Image.Image, gain: float = 1.18) -> Image.Image:
    """Convierte el fondo blanco de una acuarela en transparencia."""
    arr = np.asarray(im.convert("RGB")).astype(np.float32)
    a = (255.0 - arr).max(axis=2) / 255.0
    a = np.clip(a * gain, 0, 1)
    col = 255.0 + (arr - 255.0) / np.maximum(a[..., None], 1e-4)
    col = np.clip(col, 0, 255)
    rgba = np.dstack([col, a * 255]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


# ---------------------------------------------------------------- assets
def preparar_assets() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)

    for clave, src in FOTO_MAP.items():
        if not src.exists():
            print("  falta foto:", src)
            continue
        dst = ASSETS / f"{clave}.webp"
        if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
            continue
        im = Image.open(src).convert("RGB")
        im = ImageOps.exif_transpose(im)
        im = ImageEnhance.Color(im).enhance(1.03)
        im = ImageEnhance.Contrast(im).enhance(1.02)
        im.thumbnail((1400, 1750), Image.LANCZOS)
        im.save(dst, "WEBP", quality=84, method=6)
        print("  foto:", dst.name, im.size)

    # Collage de la carta antigua, muy suave, para el fondo
    dst = ASSETS / "fondo.webp"
    if not dst.exists() or any(
        (RENDERS / h).exists() and (RENDERS / h).stat().st_mtime > dst.stat().st_mtime
        for h in FONDO_HOJAS
    ):
        tiles = []
        for h in FONDO_HOJAS:
            p = RENDERS / h
            if not p.exists():
                continue
            im = Image.open(p).convert("RGB")
            im = ImageOps.fit(im, (800, 500), Image.LANCZOS, centering=(0.5, 0.42))
            im = ImageEnhance.Color(im).enhance(0.38)
            im = ImageEnhance.Brightness(im).enhance(1.04)
            im = im.filter(ImageFilter.GaussianBlur(1.4))
            tiles.append(im)
        if tiles:
            collage = Image.new("RGB", (1600, 1000), (250, 244, 236))
            pos = [(0, 0), (800, 0), (0, 500), (800, 500)]
            for im, (x, y) in zip(tiles, pos):
                collage.paste(im, (x, y))
            collage.save(dst, "WEBP", quality=58, method=6)
            print("  fondo:", dst.name, collage.size)

    for f in ("PinyonScript-Regular.ttf", "Questrial.ttf"):
        src = FUENTES / f
        if src.exists():
            shutil.copy2(src, ASSETS / f)
            print("  fuente:", f)

    # Decoración botánica (de pcs\fondos) optimizada a WebP con alfa
    for dst_name, (src_name, gain, ancho) in DECO_FUENTES.items():
        dst = ASSETS / dst_name
        src = FONDOS / src_name
        if not src.exists():
            print("  falta deco:", src_name)
            continue
        if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
            continue
        cut = quitar_blanco(Image.open(src), gain)
        alto = round(cut.height * ancho / cut.width)
        cut = cut.resize((ancho, alto), Image.LANCZOS)
        cut.save(dst, "WEBP", quality=84, method=6)
        print("  deco:", dst_name, cut.size, f"{dst.stat().st_size / 1024:.0f} KB")


# ---------------------------------------------------------------- html
def dinero(v) -> str:
    if v is None:
        return '<span class="monto vacio">—</span>'
    cents = int(round(float(v) * 100))
    entero, dec = divmod(cents, 100)
    if dec == 0:
        return f'<span class="monto"><span class="cur">S/</span><span class="int">{entero}</span></span>'
    return (f'<span class="monto"><span class="cur">S/</span>'
            f'<span class="int">{entero}</span><span class="dec">{dec:02d}</span></span>')


def precio_celda(v, etiqueta: str | None = None, extra: bool = False) -> str:
    monto = dinero(v)
    if extra and v is not None:
        monto = monto.replace('<span class="cur">S/</span>', '<span class="cur">+ S/</span>')
    et = f'<span class="et">{etiqueta}</span>' if etiqueta else ""
    return f'<div class="precio">{et}{monto}</div>'


def construir_seccion(cat: dict, indice: int) -> str:
    cols = cat.get("cols") or []
    sub = cat.get("sub") or []
    items = cat.get("items") or []

    cab_cols = ""
    if cols:
        celdas = []
        for i, c in enumerate(cols):
            s = f"<small>{sub[i]}</small>" if i < len(sub) else ""
            celdas.append(f"<span>{c}{s}</span>")
        cab_cols = '<div class="cols-cab" aria-hidden="true">' + "".join(celdas) + "</div>"

    cuerpo = []
    for it in items:
        if it.get("g"):
            cuerpo.append(f'<div class="grupo">{it["g"]}</div>')
            continue

        extra = bool(it.get("extra"))
        p = it.get("p") or []
        celdas = []
        for i, v in enumerate(p):
            etiqueta = cols[i] if i < len(cols) else None
            celdas.append(precio_celda(v, etiqueta, extra))
        while len(celdas) < len(cols):
            celdas.append(precio_celda(None, cols[len(celdas)], extra))

        tag = f'<span class="tag">{it["tag"]}</span>' if it.get("tag") else ""
        desc = f'<p class="desc">{it["d"]}</p>' if it.get("d") else ""
        clases = "plato" + (" extra" if extra else "")
        cuerpo.append(
            f'<article class="{clases}">'
            f'<div class="plato-txt"><h3>{it["n"]}{tag}</h3>{desc}</div>'
            f'<div class="precios">{"".join(celdas)}</div>'
            f"</article>"
        )

    foto = cat.get("foto")
    figura = ""
    con_foto = ""
    if foto and foto in FOTO_MAP and (ASSETS / f"{foto}.webp").exists():
        con_foto = " con-foto"
        pie = PIE_FOTOS.get(cat["id"], CAPTIONS.get(foto, ""))
        figura = (
            '<figure class="figura">'
            '<div class="marco-foto">'
            f'<img src="assets/{foto}.webp" alt="{pie}" loading="lazy">'
            "</div>"
            f"<figcaption>{pie}</figcaption>"
            "</figure>"
        )

    return (
        f'<section class="seccion reveal{con_foto}" id="s-{cat["id"]}" data-seccion="{cat["id"]}">'
        '<div class="cuerpo">'
        '<div class="sec-cab">'
        "<div>"
        f'<p class="kicker">{cat.get("kicker", "")}</p>'
        f'<h2>{cat["nombre"]}</h2>'
        f'<p class="nota">{cat.get("nota", "")}</p>'
        "</div>"
        f"{cab_cols}"
        "</div>"
        f'<div class="lista">{"".join(cuerpo)}</div>'
        "</div>"
        f"{figura}"
        "</section>"
    )


def main() -> None:
    datos = json.loads((BASE / "datos.json").read_text(encoding="utf-8"))
    marca = datos["marca"]
    cats = datos["categorias"]

    print("Preparando assets…")
    preparar_assets()

    nav, chips, secciones = [], [], []
    total_platos = 0
    for i, cat in enumerate(cats, start=1):
        num = f"{i:02d}"
        cuenta = sum(1 for it in cat["items"] if not it.get("g"))
        total_platos += cuenta
        nav.append(
            f'<a href="#s-{cat["id"]}" data-nav><span class="num">{num}</span>'
            f'<span class="nombre">{cat["nombre"]}</span>'
            f'<span class="cuenta">{cuenta}</span></a>'
        )
        chips.append(
            f'<a class="chip" href="#s-{cat["id"]}" data-nav><span class="num">{num}</span>'
            f'{cat["nombre"]}</a>'
        )
        secciones.append(construir_seccion(cat, i))

    wa_url = ("https://wa.me/" + marca["whatsapp"] +
              "?text=" + marca["wa_texto"].replace(" ", "%20"))

    html = (BASE / "plantilla.html").read_text(encoding="utf-8")
    reemplazos = {
        "{{TITULO}}": marca["titulo"],
        "{{CIUDAD}}": marca["ciudad"],
        "{{BAJADA}}": marca["bajada"],
        "{{WA_URL}}": wa_url,
        "{{WA_DISPLAY}}": marca["wa_display"],
        "{{LEGAL}}": datos["legal"],
        "{{ALERGIA}}": datos["alergia"],
        "{{NAV}}": "\n      ".join(nav),
        "{{CHIPS}}": "\n  ".join(chips),
        "{{SECCIONES}}": "\n\n      ".join(secciones),
        "{{TOTAL_PLATOS}}": str(total_platos),
        "{{TOTAL_SECCIONES}}": str(len(cats)),
        "{{ANIO}}": str(date.today().year),
    }
    for k, v in reemplazos.items():
        html = html.replace(k, v)

    salida = BASE / "index.html"
    salida.write_text(html, encoding="utf-8")
    print(f"OK -> {salida} ({len(html)/1024:.0f} KB, {total_platos} platos, {len(cats)} secciones)")

    # copia a la web publicada
    if HOSTING.parent.exists():
        HOSTING.mkdir(parents=True, exist_ok=True)
        shutil.copy2(salida, HOSTING / "index.html")
        for f in ("estilos.css", "app.js"):
            shutil.copy2(BASE / f, HOSTING / f)
        dst_assets = HOSTING / "assets"
        dst_assets.mkdir(exist_ok=True)
        for f in ASSETS.glob("*"):
            shutil.copy2(f, dst_assets / f.name)
        print("Copiado a:", HOSTING)


if __name__ == "__main__":
    main()

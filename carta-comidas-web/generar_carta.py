# -*- coding: utf-8 -*-
"""Genera la carta de comidas web de Capriccio.

Fuente: datos.json (fuente canonica de productos, precios y secciones).
Salida : index.html + assets/ (fotos, fondos tenue por tema, fuentes y deco).
Copia  : a la web publicada en catalogo/web/carta-comidas/.
"""
from __future__ import annotations

import html as html_mod
import json
import shutil
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageOps
from fontTools import subset

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = Path(r"C:\Users\ALMC-RL\Documents\pcs\carta-comidas-web")
PCS = BASE.parent
FOTOS = PCS / "fotos"
FONDOS = PCS / "fondos"
IMP = PCS / "carta-impresa" / "assets"
TENUE_SRC = IMP / "fotos"
FUENTES = IMP / "fuentes"
RENDERS = BASE / "extraccion" / "carta30" / "hojas-render"
QR_SRC = PCS / "grok_1797529928368.png"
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

# Fuentes del PDF -> WOFF subset (solo glifos latinos, mucho mas livianas)
FUENTES_WEB = {
    "CormorantGaramond.ttf": "CormorantGaramond.woff",
    "CormorantGaramond-Italic.ttf": "CormorantGaramond-Italic.woff",
    "CormorantSC-SemiBold.ttf": "CormorantSC-SemiBold.woff",
    "PinyonScript-Regular.ttf": "PinyonScript-Regular.woff",
    "Questrial.ttf": "Questrial.woff",
}

# Acuarelas del PDF -> WebP optimizado
DECO_FUENTES = {
    "flores-rosa.webp": ("fb-flores.png", 760),
    "magnolias.webp": ("flor-magnolias.png", 480),
    "amarillas.webp": ("fb-amarillas.png", 620),
    "colibri.webp": ("fb-colibri.png", 280),
}

# Fotos de flores del usuario (pcs\fondos\FLORS*.png) -> WebP con alfa.
# (FLORS1 (2).png ya es "flor-magnolias.png" en los assets de la impresa.)
DECO_FLORES = {
    "flor-azul-corner.webp": ("FLORS.png", 1.32, 470),
    "flor-azul-ramo.webp": ("FLORS1.png", 1.32, 440),
    "flor-azul-posy.webp": ("FLORSS.png", 1.32, 350),
}

# Fondos "tenue" (las mismas fotos lavadas del PDF) por seccion y por tema.
# Cada tema usa fotos distintas y un tratamiento de color propio.
FONDOS_SECCION = {
    "especiales": {"salon": "tenue-pancho-villa-v-der.jpg", "noche": "tenue-cafe-libro-v-der.jpg", "jardin": "tenue-ensalada-v-der.jpg"},
    "calientes": {"salon": "tenue-brunch-v-der.jpg", "noche": "tenue-pancho-villa-v-der.jpg", "jardin": "tenue-pancho-villa-v-izq.jpg"},
    "frios": {"salon": "tenue-crepe-carolina-v-der.jpg", "noche": "tenue-copas-v-der.jpg", "jardin": "tenue-brunch-v-izq.jpg"},
    "pizzetas": {"salon": "tenue-pizza-v-der.jpg", "noche": "tenue-frappe-v-der.jpg", "jardin": "tenue-green-day-v-der.jpg"},
    "piqueos": {"salon": "tenue-brunch-v-izq.jpg", "noche": "tenue-cafes-v-der.jpg", "jardin": "tenue-jugos-v-izq.jpg"},
    "ensaladas": {"salon": "tenue-ensalada-v-der.jpg", "noche": "tenue-green-day-v-izq.jpg", "jardin": "tenue-ensalada-v-izq.jpg"},
    "combos": {"salon": "tenue-cafes-v-der.jpg", "noche": "tenue-brunch-v-der.jpg", "jardin": "tenue-summer-love-v-der.jpg"},
    "helados": {"salon": "tenue-copas-v-der.jpg", "noche": "tenue-postres-v-v-der.jpg", "jardin": "tenue-crepe-carolina-v-izq.jpg"},
    "postres": {"salon": "tenue-postres-v-v-der.jpg", "noche": "tenue-crepe-carolina-v-der.jpg", "jardin": "tenue-postres-v-v-izq.jpg"},
    "llevar": {"salon": "tenue-bebidas-v-der.jpg", "noche": "tenue-frappe-v-izq.jpg", "jardin": "tenue-bebidas-v-der.jpg"},
    "bebidas": {"salon": "tenue-bebidas-v-izq.jpg", "noche": "tenue-cafes-v-izq.jpg", "jardin": "tenue-summer-love-v-izq.jpg"},
    "jugos": {"salon": "tenue-jugos-v-der.jpg", "noche": "tenue-summer-love-v-der.jpg", "jardin": "tenue-jugos-v-der.jpg"},
    "cafes": {"salon": "tenue-cafes-v-der.jpg", "noche": "tenue-cafes-v-izq.jpg", "jardin": "tenue-cafe-libro-v-izq.jpg"},
    "frappes": {"salon": "tenue-frappe-v-der.jpg", "noche": "tenue-bebidas-v-der.jpg", "jardin": "tenue-frappe-v-izq.jpg"},
    "tes": {"salon": "tenue-cafe-libro-v-izq.jpg", "noche": "tenue-bebidas-v-izq.jpg", "jardin": "tenue-summer-love-v-der.jpg"},
}
FONDOS_GLOBAL = {
    "salon": ("tenue-ensalada-v-izq.jpg", "tenue-copas-v-der.jpg"),
    "noche": ("tenue-cafe-libro-v-izq.jpg", "tenue-bebidas-v-der.jpg"),
    "jardin": ("tenue-green-day-v-izq.jpg", "tenue-ensalada-v-der.jpg"),
}

TEMAS = ("salon", "noche", "jardin")

# Tratamiento de color por tema (mapa de gradiente sobre la luminancia).
TENUE_GRADIENTES = {
    "noche": ([(0.0, (0.070, 0.046, 0.050)), (0.55, (0.205, 0.122, 0.112)), (1.0, (0.62, 0.43, 0.29))], 0.10),
    "jardin": ([(0.0, (0.945, 0.957, 0.918)), (0.55, (0.80, 0.86, 0.75)), (1.0, (0.47, 0.59, 0.42))], 0.17),
}

escape = html_mod.escape


# ---------------------------------------------------------------- assets
def preparar_fotos() -> None:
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


def preparar_fuentes() -> None:
    dst_dir = ASSETS / "fuentes"
    dst_dir.mkdir(parents=True, exist_ok=True)
    rangos = (
        list(range(0x20, 0x7F)) + list(range(0xA0, 0x100))
        + list(range(0x100, 0x180)) + list(range(0x2000, 0x2070))
        + [0x20AC, 0x20B1, 0x2726, 0x2727]
    )
    for src_name, dst_name in FUENTES_WEB.items():
        src = FUENTES / src_name
        dst = dst_dir / dst_name
        if not src.exists():
            print("  falta fuente:", src)
            continue
        if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
            continue
        opts = subset.Options()
        opts.flavor = "woff"
        opts.layout_features = ["kern", "liga", "calt", "ccmp", "mark", "mkmk", "locl"]
        opts.name_IDs = ["*"]
        opts.notdef_outline = True
        font = subset.load_font(str(src), opts)
        subsetter = subset.Subsetter(opts)
        subsetter.populate(unicodes=rangos)
        subsetter.subset(font)
        subset.save_font(font, str(dst), opts)
        print("  fuente:", dst_name, f"{dst.stat().st_size / 1024:.0f} KB")


def quitar_blanco(im: Image.Image, gain: float = 1.18) -> Image.Image:
    """Convierte el fondo blanco de una acuarela en transparencia."""
    arr = np.asarray(im.convert("RGB")).astype(np.float32)
    a = (255.0 - arr).max(axis=2) / 255.0
    a = np.clip(a * gain, 0, 1)
    col = 255.0 + (arr - 255.0) / np.maximum(a[..., None], 1e-4)
    col = np.clip(col, 0, 255)
    rgba = np.dstack([col, a * 255]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def preparar_deco() -> None:
    dst_dir = ASSETS / "deco"
    dst_dir.mkdir(parents=True, exist_ok=True)
    for dst_name, (src_name, ancho) in DECO_FUENTES.items():
        src = IMP / src_name
        dst = dst_dir / dst_name
        if not src.exists():
            print("  falta deco:", src_name)
            continue
        if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
            continue
        im = Image.open(src).convert("RGBA")
        alto = round(im.height * ancho / im.width)
        im = im.resize((ancho, alto), Image.LANCZOS)
        im.save(dst, "WEBP", quality=80, method=6)
        print("  deco:", dst_name, im.size, f"{dst.stat().st_size / 1024:.0f} KB")
    # Flores azules del usuario: fondo blanco -> alfa
    for dst_name, (src_name, gain, ancho) in DECO_FLORES.items():
        src = FONDOS / src_name
        dst = dst_dir / dst_name
        if not src.exists():
            print("  falta flor:", src_name)
            continue
        if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
            continue
        cut = quitar_blanco(Image.open(src), gain)
        bbox = cut.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox()
        if bbox:
            pad = 6
            cut = cut.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad),
                            min(cut.width, bbox[2] + pad), min(cut.height, bbox[3] + pad)))
        alto = round(cut.height * ancho / cut.width)
        cut = cut.resize((ancho, alto), Image.LANCZOS)
        cut.save(dst, "WEBP", quality=82, method=6)
        print("  flor:", dst_name, cut.size, f"{dst.stat().st_size / 1024:.0f} KB")


def preparar_qr_carta() -> None:
    """QR de la carta web (pcs\\grok_1797529928368.png) como asset del pie."""
    dst = ASSETS / "qr-carta.png"
    if not QR_SRC.exists():
        if not dst.exists():
            print("  falta QR:", QR_SRC)
        return
    if dst.exists() and dst.stat().st_mtime >= QR_SRC.stat().st_mtime:
        return
    shutil.copy2(QR_SRC, dst)
    print("  qr:", dst.name, f"{dst.stat().st_size / 1024:.0f} KB")


def _gradiente(lum: np.ndarray, paradas: list[tuple[float, tuple[float, float, float]]]) -> np.ndarray:
    out = np.zeros(lum.shape + (3,), dtype=np.float32)
    for (p0, c0), (p1, c1) in zip(paradas[:-1], paradas[1:]):
        m = (lum >= p0) & (lum <= p1)
        u = ((lum - p0) / max(p1 - p0, 1e-5))[..., None]
        tramo = np.array(c0, dtype=np.float32) * (1 - u) + np.array(c1, dtype=np.float32) * u
        out = np.where(m[..., None], tramo, out)
    return out


def variante_tenue(im: Image.Image, tema: str) -> Image.Image:
    im = im.convert("RGB")
    if tema == "salon":
        im = ImageEnhance.Color(im).enhance(1.15)
        im = ImageEnhance.Contrast(im).enhance(1.07)
        return im
    arr = np.asarray(im).astype(np.float32) / 255.0
    lum = arr[..., 0] * 0.299 + arr[..., 1] * 0.587 + arr[..., 2] * 0.114
    lo, hi = np.percentile(lum, 2), np.percentile(lum, 98)
    t = np.clip((lum - lo) / max(hi - lo, 1e-4), 0, 1)
    paradas, tinte = TENUE_GRADIENTES[tema]
    out = _gradiente(t, paradas)
    out = out * (1 - tinte) + arr * tinte
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def _stem_tenue(nombre: str) -> str:
    return Path(nombre).stem.replace("tenue-", "")


def tenue_url(tema: str, src_name: str) -> str:
    return f"assets/tenue/{tema}-{_stem_tenue(src_name)}.webp"


def tenues_usados() -> set[tuple[str, str]]:
    usados: set[tuple[str, str]] = set()
    for mapa in FONDOS_SECCION.values():
        for tema in TEMAS:
            usados.add((tema, mapa[tema]))
    for tema, fuentes in FONDOS_GLOBAL.items():
        for f in fuentes:
            usados.add((tema, f))
    return usados


def preparar_tenues() -> None:
    dst_dir = ASSETS / "tenue"
    dst_dir.mkdir(parents=True, exist_ok=True)
    for tema, src_name in sorted(tenues_usados()):
        src = TENUE_SRC / src_name
        if not src.exists():
            print("  falta tenue:", src)
            continue
        dst = dst_dir / f"{tema}-{_stem_tenue(src_name)}.webp"
        if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
            continue
        im = variante_tenue(Image.open(src), tema)
        im.save(dst, "WEBP", quality=68, method=6)
    total = sum(p.stat().st_size for p in dst_dir.glob("*.webp"))
    print(f"  tenues: {len(list(dst_dir.glob('*.webp')))} archivos, {total / 1024:.0f} KB")


def limpiar_assets() -> None:
    """Elimina archivos viejos que ya no genera esta version."""
    esperados = {f"{clave}.webp" for clave in FOTO_MAP}
    esperados |= {f"fuentes/{dst}" for dst in FUENTES_WEB.values()}
    esperados |= {f"deco/{dst}" for dst in DECO_FUENTES}
    esperados |= {f"deco/{dst}" for dst in DECO_FLORES}
    esperados.add("qr-carta.png")
    esperados |= {
        f"tenue/{tema}-{_stem_tenue(src)}.webp" for tema, src in tenues_usados()
    }
    quitados = 0
    for p in sorted(ASSETS.rglob("*")):
        if p.is_file():
            rel = p.relative_to(ASSETS).as_posix()
            if rel not in esperados:
                p.unlink()
                quitados += 1
    for d in sorted(ASSETS.rglob("*"), reverse=True):
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()
    if quitados:
        print(f"  limpieza: {quitados} archivos antiguos retirados")


def preparar_assets() -> None:
    preparar_fotos()
    preparar_fuentes()
    preparar_deco()
    preparar_qr_carta()
    preparar_tenues()
    limpiar_assets()


# ---------------------------------------------------------------- html
def dinero(v, extra: bool = False) -> str:
    if v is None:
        return '<span class="monto vacio">—</span>'
    cents = int(round(float(v) * 100))
    entero, dec = divmod(cents, 100)
    cur = "+ S/" if extra else "S/"
    return (f'<span class="monto"><span class="cur">{cur}</span>'
            f'<span class="ent">{entero}</span><span class="dec">.{dec:02d}</span></span>')


def precio_celda(v, etiqueta: str | None = None, extra: bool = False) -> str:
    et = f'<span class="et">{escape(etiqueta)}</span>' if etiqueta else ""
    cls = "precio vacio" if v is None else "precio"
    return f'<div class="{cls}">{et}{dinero(v, extra)}</div>'


def construir_seccion(cat: dict, indice: int) -> str:
    cols = cat.get("cols") or []
    sub = cat.get("sub") or []
    items = cat.get("items") or []
    cid = cat["id"]
    ncols = len(cols) if cols else 1

    # kicker: "04 · Del horno" -> numero + texto
    kicker = cat.get("kicker") or f"{indice:02d}"
    if "·" in kicker:
        k_num, k_txt = (x.strip() for x in kicker.split("·", 1))
    else:
        k_num, k_txt = f"{indice:02d}", kicker

    cab_cols = ""
    if cols:
        celdas = []
        for i, c in enumerate(cols):
            s = f"<small>{escape(sub[i])}</small>" if i < len(sub) else ""
            celdas.append(f"<span>{escape(c)}{s}</span>")
        cab_cols = '<div class="cols-cab" aria-hidden="true">' + "".join(celdas) + "</div>"

    cuerpo = []
    for it in items:
        if it.get("g"):
            cuerpo.append(f'<div class="grupo"><span>{escape(it["g"])}</span></div>')
            continue

        extra = bool(it.get("extra"))
        medidas = it.get("medidas")
        tag = f'<span class="tag">{escape(it["tag"])}</span>' if it.get("tag") else ""
        desc = f'<p class="desc">{escape(it["d"])}</p>' if it.get("d") else ""

        if medidas:
            celdas_m = "".join(
                f'<div class="precio medida"><span class="et">{escape(etq)}</span>{dinero(v, extra)}</div>'
                for etq, v in medidas
            )
            precios_html = f'<div class="precios medidas">{celdas_m}</div>'
            clases = "plato plato-medidas"
        elif extra:
            p = it.get("p") or []
            v = next((x for x in p if x is not None), None)
            precios_html = f'<div class="precios unico">{precio_celda(v, None, extra)}</div>'
            clases = "plato extra"
        else:
            p = it.get("p") or []
            celdas = []
            for i in range(ncols):
                v = p[i] if i < len(p) else None
                etiqueta = cols[i] if i < len(cols) else None
                celdas.append(precio_celda(v, etiqueta, extra))
            precios_html = f'<div class="precios">{"".join(celdas)}</div>'
            clases = "plato"

        cuerpo.append(
            f'<article class="{clases}">'
            f'<div class="plato-txt"><h3>{escape(it["n"])}{tag}</h3>{desc}</div>'
            f"{precios_html}</article>"
        )

    foto = cat.get("foto")
    figura = ""
    con_foto = ""
    if foto and foto in FOTO_MAP and (ASSETS / f"{foto}.webp").exists():
        con_foto = " con-foto"
        pie = PIE_FOTOS.get(cid, "")
        figura = (
            '<figure class="figura">'
            '<div class="marco-foto">'
            f'<img src="assets/{foto}.webp" alt="" loading="lazy" decoding="async">'
            "</div>"
            f"<figcaption>{escape(pie)}</figcaption>"
            "</figure>"
        )

    # Foto tenue de fondo por tema (cabecera de la seccion, como en el PDF)
    fondos = FONDOS_SECCION.get(cid, {})
    capas = []
    for tema in TEMAS:
        if tema in fondos:
            capas.append(
                f'<img class="sf sf-{tema}" src="{tenue_url(tema, fondos[tema])}" '
                'alt="" loading="lazy" decoding="async">'
            )
    bloque_fondo = (
        f'<div class="sec-fondo" aria-hidden="true">{"".join(capas)}</div>'
        if capas else ""
    )

    return (
        f'<section class="seccion{con_foto}" id="s-{cid}" data-seccion="{cid}" '
        f'data-cols="{ncols}" style="--cols:{ncols}">'
        f"{bloque_fondo}"
        '<div class="cuerpo">'
        '<header class="sec-cab">'
        '<div class="sec-tit">'
        f'<p class="kicker"><span class="k-num">{escape(k_num)}</span>'
        f'<span class="k-line" aria-hidden="true"></span>'
        f'<span class="k-txt">{escape(k_txt)}</span></p>'
        f'<h2>{escape(cat["nombre"])}</h2>'
        f'<p class="nota">{escape(cat.get("nota", ""))}</p>'
        "</div>"
        f"{cab_cols}"
        "</header>"
        f"{figura}"
        f'<div class="lista">{"".join(cuerpo)}</div>'
        "</div>"
        "</section>"
    )


def bloque_fondos() -> str:
    partes = []
    for tema in TEMAS:
        izq, der = FONDOS_GLOBAL[tema]
        partes.append(
            f'<div class="fondo-capa" data-fondo="{tema}">'
            f'<img class="f-izq" src="{tenue_url(tema, izq)}" alt="" decoding="async">'
            f'<img class="f-der" src="{tenue_url(tema, der)}" alt="" decoding="async">'
            "</div>"
        )
    return "".join(partes)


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
        if cat["id"] != "llevar":
            total_platos += cuenta
        nav.append(
            f'<a href="#s-{cat["id"]}" data-nav><span class="num">{num}</span>'
            f'<span class="nombre">{escape(cat["nombre"])}</span>'
            f'<span class="cuenta">{cuenta}</span></a>'
        )
        chips.append(
            f'<a class="chip" href="#s-{cat["id"]}" data-nav><span class="num">{num}</span>'
            f'<span>{escape(cat["nombre"])}</span></a>'
        )
        secciones.append(construir_seccion(cat, i))

    html = (BASE / "plantilla.html").read_text(encoding="utf-8")
    reemplazos = {
        "{{TITULO}}": escape(marca["titulo"]),
        "{{CIUDAD}}": escape(marca["ciudad"]),
        "{{BAJADA}}": escape(marca["bajada"]),
        "{{LEGAL}}": escape(datos["legal"]),
        "{{ALERGIA}}": escape(datos["alergia"]),
        "{{NAV}}": "\n      ".join(nav),
        "{{CHIPS}}": "\n  ".join(chips),
        "{{SECCIONES}}": "\n\n      ".join(secciones),
        "{{FONDOS}}": bloque_fondos(),
        "{{TOTAL_PLATOS}}": str(total_platos),
        "{{TOTAL_SECCIONES}}": str(len(cats)),
        "{{ANIO}}": str(date.today().year),
    }
    for k, v in reemplazos.items():
        html = html.replace(k, v)

    salida = BASE / "index.html"
    salida.write_text(html, encoding="utf-8")
    print(f"OK -> {salida} ({len(html)/1024:.0f} KB, {total_platos} platos, {len(cats)} secciones)")

    # copia a la web publicada (espejo de assets)
    if HOSTING.parent.exists():
        HOSTING.mkdir(parents=True, exist_ok=True)
        shutil.copy2(salida, HOSTING / "index.html")
        for f in ("estilos.css", "app.js"):
            shutil.copy2(BASE / f, HOSTING / f)
        dst_assets = HOSTING / "assets"
        if dst_assets.exists():
            shutil.rmtree(dst_assets)
        shutil.copytree(ASSETS, dst_assets)
        print("Copiado a:", HOSTING)


if __name__ == "__main__":
    main()

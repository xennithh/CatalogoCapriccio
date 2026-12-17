# -*- coding: utf-8 -*-
"""Genera la carta física imprimible de Capriccio (A4, 8 páginas).

Fuente de datos : ..\\carta-comidas-web\\datos.json  (misma que la carta web)
Decoración      : ..\\fondos\\ (rama de camelias, acuarelas y esquinas) +
                  ..\\logo-capriccio-fb.jpg (rosa palo, flores y colibrí) +
                  ..\\logo-capriccio-script.png (logotipo manuscrito)
Salida          : Carta Capriccio - Impresa A4.pdf  +  carta-impresa.html
Uso             : py generar_impresa.py [--solo-html]
"""
from __future__ import annotations

import copy
import json
import subprocess
import sys
from datetime import date
from html import escape
from pathlib import Path

from PIL import Image, ImageChops

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = Path(r"C:\Users\ALMC-RL\Documents\pcs\carta-impresa")
DATOS = Path(r"C:\Users\ALMC-RL\Documents\pcs\carta-comidas-web\datos.json")
ASSETS = BASE / "assets"
BUILD = BASE / "build"
HTML_OUT = BASE / "carta-impresa.html"
PDF_OUT = BASE / "Carta Capriccio - Impresa A4.pdf"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
QR_COMIDAS = Path(r"C:\Users\ALMC-RL\Documents\pcs\grok_1797529928368.png")

# ------------------------------------------------------------------ datos
datos = json.loads(DATOS.read_text(encoding="utf-8"))
marca = datos["marca"]
ANIO = str(date.today().year)

# Ajustes propios de la edición impresa (no se tocan datos.json ni la web):
#   · «Mate o Té» pasa de Bebidas (11) a Tés (15), con tamaños Pequeño/Grande.
#   · «Adicional chantilly» pasa de Bebidas (11) a Cafés (13), a S/ 2.00.
#   · «Chicha Morada» ya no se ofrece en la carta impresa.
MOVER_IMPRESOS = {
    "Mate o Té": "tes",
    "Adicional chantilly": "cafes",
}
QUITAR_IMPRESOS = {"Chicha Morada"}
TEXTO_IMPRESO = {
    "bebidas": {
        "kicker": "11 · Frías y batidos",
        "nota": "Bebidas frescas, milkshakes y limonadas para acompañar.",
    },
    "cafes": {
        "nota": "Café pasado al momento, en tres tamaños.",
    },
    "tes": {
        "nota": "Los demás tés se sirven calientes o fríos.",
    },
}
# Precios propios de la edición impresa (no se toca datos.json ni la web).
PRECIOS_IMPRESOS = {
    "Adicional chantilly": [2.0],
}
# Correcciones puntuales de la edición impresa: descripción, tamaños, precio
# (None = no disponible en esa columna) y distintivo junto al nombre.
CAMPOS_IMPRESOS = {
    "Milkshake Capriccio": {
        "d": "Con helado de fresa o mango, tú eliges.",
    },
    "Especial (Frutos secos)": {
        "p": [None, 12.0],
        "tag": "Caliente",
    },
    "Mate o Té": {
        "p": [],
        "medidas": [("Pequeño", 4.0), ("Grande", 5.0)],
    },
}


def _cats_impresos(categorias: list[dict]) -> dict[str, dict]:
    cats = {c["id"]: copy.deepcopy(c) for c in categorias}
    for cat in cats.values():
        cat["items"] = [it for it in cat["items"]
                        if it.get("g") or it.get("n") not in QUITAR_IMPRESOS]
    for nombre, destino in MOVER_IMPRESOS.items():
        movido = None
        for cat in cats.values():
            for it in cat["items"]:
                if not it.get("g") and it["n"] == nombre:
                    movido = it
                    break
            if movido is not None:
                cat["items"].remove(movido)
                break
        if movido is None:
            raise KeyError(f"No existe el plato a mover: {nombre}")
        cats[destino]["items"].append(movido)
    for nombre, precio in PRECIOS_IMPRESOS.items():
        for cat in cats.values():
            for it in cat["items"]:
                if not it.get("g") and it["n"] == nombre:
                    it["p"] = list(precio)
    for nombre, cambios in CAMPOS_IMPRESOS.items():
        hallado = False
        for cat in cats.values():
            for it in cat["items"]:
                if not it.get("g") and it["n"] == nombre:
                    it.update(cambios)
                    hallado = True
                    break
            if hallado:
                break
        if not hallado:
            raise KeyError(f"No existe el plato a corregir: {nombre}")
    for cid, cambios in TEXTO_IMPRESO.items():
        cats[cid].update(cambios)
    return cats


CATS = _cats_impresos(datos["categorias"])

# Destacados de la carta impresa: tarjetas dentro de su grupo.
# (categoría, grupo) -> cómo se presenta la tarjeta y qué productos incluye
DOCKS = {
    ("bebidas", "Frías"): {"kicker": "Destacado", "items": ["Milkshake Capriccio"]},
    ("cafes", None): {"kicker": "Adicionales", "items": ["Adicional chantilly"]},
    ("helados", "Helados Capriccio · según disponibilidad de sabores"): {
        "kicker": "Helados Capriccio",
        "nota": "Según disponibilidad de sabores",
        "items": ["1 bola", "2 bolas"],
    },
    ("ensaladas", "Acompaña tu mini ensalada con un filete de"): {
        "kicker": "Elige tu proteína",
        "items": ["Lomo", "Pollo", "Hamburguesa"],
    },
    ("jugos", "Jugos"): {"kicker": "Adicionales", "items": ["Adicional leche", "Adicional frozen"]},
    ("pizzetas", "Ingredientes adicionales"): {
        "kicker": "Adicionales",
        "items": ["Ingredientes adicionales"],
    },
}
# Grupos que muestran un único precio en la cabecera (sin repetirlo por ítem)
GRUPO_PRECIO = {("jugos", "Jugos verdes")}


# ------------------------------------------------------------------ piezas html
def money(v, extra: bool = False) -> str:
    """Precio en soles con dos decimales: S/ 19.50 (el símbolo va centrado)."""
    cur = "+ S/" if extra else "S/"
    if v is None:
        return '<span class="monto vacio">—</span>'
    cents = int(round(float(v) * 100))
    ent, dec = divmod(cents, 100)
    return (f'<span class="monto"><span class="cur">{cur}</span>'
            f'<span class="ent">{ent}</span>'
            f'<span class="dec">.{dec:02d}</span></span>')


def _num_kicker(cat: dict) -> tuple[str, str]:
    num, _, resto = (cat.get("kicker") or "").partition("·")
    return num.strip(), resto.strip()


def _columnas(cat: dict, pw: float | None = None) -> tuple[str, str, int]:
    """Estilo en línea (ancho de columna de precio), clase y nº de columnas."""
    n = len(cat.get("cols") or [])
    if not n:
        return "--pw: 21mm; --n: 1;", "p-simple", 1
    if n == 2:
        ancho = pw or 16.5
        return f"--pw: {ancho:g}mm; --n: 2;", "p-cols-2", 2
    ancho = pw or 17.5
    return f"--pw: {ancho:g}mm; --n: 3;", "p-cols-3", 3


def _columnas_html(cat: dict) -> str:
    cols = cat.get("cols") or []
    if not cols:
        return ""
    sub = cat.get("sub") or []
    celdas = []
    for i, c in enumerate(cols):
        s = f"<small>{escape(sub[i])}</small>" if i < len(sub) else ""
        celdas.append(f"<span>{escape(c)}{s}</span>")
    return f'<div class="cols" aria-hidden="true">{"".join(celdas)}</div>'


def _cabecera(cat: dict, num: str, resto: str, cols_html: str = "") -> str:
    nota = cat.get("nota") or ""
    pie = ""
    if nota or cols_html:
        pie = f'<div class="cab-pie"><p class="nota">{escape(nota)}</p>{cols_html}</div>'
    return (
        '<header class="cab">'
        f'<p class="kicker"><span class="k-num">{escape(num)}</span>'
        f'<span class="k-line"></span>{escape(resto)}</p>'
        f'<h2>{escape(cat["nombre"])}</h2>{pie}'
        '<div class="filete"></div>'
        '</header>'
    )


def _partes(cat_id: str) -> list[dict]:
    """Divide una sección en subbloques en su orden original.

    Cada subbloque: grupo (o None), filas de platos, tarjeta destacada (o None)
    y precio compartido del grupo (o None).
    """
    cat = CATS[cat_id]
    docks = {g: cfg for (cid, g), cfg in DOCKS.items() if cid == cat_id}
    en_dock = {nom for cfg in docks.values() for nom in cfg["items"]}

    # precio compartido por grupo (si todos sus platos tienen un único precio igual)
    precio_grupo = {}
    for cid, g in GRUPO_PRECIO:
        if cid != cat_id:
            continue
        actual, vals = None, []
        for it in cat["items"]:
            if it.get("g"):
                actual = it["g"]
            elif actual == g and not it.get("extra"):
                precios = [v for v in (it.get("p") or []) if v is not None]
                vals.append(round(float(precios[0]), 2) if len(precios) == 1 else None)
        if vals and vals[0] is not None and all(v == vals[0] for v in vals):
            precio_grupo[g] = vals[0]

    partes = []
    grupo, filas = None, []

    def cerrar():
        nonlocal grupo, filas
        if grupo is None and not filas:
            return
        cfg = docks.get(grupo)
        # un grupo que se quedó sin platos (p. ej. tras mover un producto) no se imprime
        if not filas and cfg is None:
            grupo, filas = None, []
            return
        # si todo el grupo vive en su tarjeta, no se repite la banda con el nombre
        titulo = None if (cfg and not filas) else grupo
        partes.append({
            "grupo": titulo,
            "items": filas,
            "dock": cfg,
            "precio": precio_grupo.get(grupo),
        })
        grupo, filas = None, []

    for it in cat["items"]:
        if it.get("g"):
            cerrar()
            grupo = it["g"]
        elif it["n"] in en_dock:
            continue
        else:
            filas.append(it)
    cerrar()
    return partes


def _fila_html(it: dict, n: int, con_precio: bool = True) -> str:
    extra = bool(it.get("extra"))
    precios = it.get("p") or []
    if con_precio:
        if it.get("medidas"):
            # tamaños propios del plato (p. ej. Mate o Té: Pequeño / Grande)
            celdas = "".join(
                f'<span class="precio medida"><small>{escape(etiqueta)}</small>'
                f"{money(v, extra)}</span>"
                for etiqueta, v in it["medidas"]
            )
            precios_html = f'<div class="precios medidas">{celdas}</div>'
        else:
            n_item = max(n, len(precios))
            estilo_item = (f' style="--n: {n_item}; --pw: {min(21 / n_item, 12):g}mm"'
                           if n_item > n else "")
            celdas = []
            for i in range(n_item):
                v = precios[i] if i < len(precios) else None
                celdas.append(f'<span class="precio">{money(v, extra)}</span>')
            precios_html = f'<div class="precios"{estilo_item}>{"".join(celdas)}</div>'
    else:
        precios_html = ""
    desc = f'<p class="desc">{escape(it["d"])}</p>' if it.get("d") else ""
    tag = f'<span class="etiqueta">{escape(it["tag"])}</span>' if it.get("tag") else ""
    clases = "plato extra" if extra else "plato"
    return (
        f'<div class="{clases}"><div class="tx"><h3>{escape(it["n"])}{tag}</h3>{desc}</div>'
        f'{precios_html}</div>'
    )


def _dock_html(cfg: dict, por_nombre: dict) -> str:
    lineas = []
    for nom in cfg["items"]:
        it = por_nombre.get(nom)
        if not it:
            continue
        extra = bool(it.get("extra"))
        precios = [v for v in (it.get("p") or []) if v is not None]
        p = '<span class="dock-sep">·</span>'.join(money(v, extra) for v in precios)
        desc = f'<p class="dock-desc">{escape(it["d"])}</p>' if it.get("d") else ""
        lineas.append(
            '<div class="dock-item">'
            '<div class="dock-linea">'
            f'<span class="dock-nombre">{escape(nom)}</span>'
            f'<span class="dock-puntos"></span><span class="dock-precio">{p}</span></div>'
            f'{desc}</div>'
        )
    if not lineas:
        return ""
    nota = f'<p class="dock-nota">{escape(cfg["nota"])}</p>' if cfg.get("nota") else ""
    return (
        f'<aside class="dock"><p class="dock-kicker">{escape(cfg["kicker"])}</p>{nota}'
        f'{"".join(lineas)}</aside>'
    )


def bloque(cat_id: str, pw: float | None = None, extra_clase: str = "") -> str:
    cat = CATS[cat_id]
    num, resto = _num_kicker(cat)
    estilo, clase, n = _columnas(cat, pw)
    cols_html = _columnas_html(cat)
    por_nombre = {it["n"]: it for it in cat["items"] if not it.get("g")}

    filas, abierto = [], False
    for parte in _partes(cat_id):
        if parte["grupo"] is not None:
            precio = (f'<span class="g-precio">{money(parte["precio"])}</span>'
                      if parte["precio"] is not None else "")
            clase_g = "gbloque g-especial" if parte["precio"] is not None else "gbloque"
            filas.append(
                f'<div class="{clase_g}"><p class="grupo">{escape(parte["grupo"])}{precio}</p>'
            )
            abierto = True
        else:
            abierto = False
        con_precio = parte["precio"] is None
        for it in parte["items"]:
            filas.append(_fila_html(it, n, con_precio))
        if parte["dock"]:
            filas.append(_dock_html(parte["dock"], por_nombre))
        if abierto:
            filas.append("</div>")

    extra = f" {extra_clase}" if extra_clase else ""
    return (
        f'<section class="bloque {clase}{extra}" style="{estilo}">'
        f'{_cabecera(cat, num, resto, cols_html)}'
        f'<div class="lista">{"".join(filas)}</div>'
        f'</section>'
    )


def bloque_paneles(cat_id: str, pw: float | None = None) -> str:
    """Sección con sus grupos en tarjetas lado a lado (misma cabecera y columnas)."""
    cat = CATS[cat_id]
    num, resto = _num_kicker(cat)
    estilo, clase, n = _columnas(cat, pw)
    cols_html = _columnas_html(cat)
    paneles = []
    for parte in _partes(cat_id):
        filas = "".join(
            _fila_html(it, n, parte["precio"] is None) for it in parte["items"]
        )
        grupo = (f'<p class="grupo">{escape(parte["grupo"])}</p>'
                 if parte["grupo"] is not None else "")
        paneles.append(
            '<div class="panel">'
            f'{grupo}<div class="panel-cols">{cols_html}</div>'
            f'<div class="lista">{filas}</div>'
            '</div>'
        )
    return (
        f'<section class="bloque {clase} paneles-bloque" style="{estilo}">'
        f'{_cabecera(cat, num, resto)}'
        f'<div class="paneles">{"".join(paneles)}</div>'
        f'</section>'
    )


def pie(folio: int) -> str:
    return (
        '<footer class="pie-hoja">'
        '<span class="p-marca"><img class="p-logo-mini" src="assets/logo-script.png" '
        'alt="Capriccio"><span>· Carta de comidas</span></span>'
        f'<span class="p-legal"><span>{escape(datos["legal"])}</span>'
        f'<span>{escape(datos["alergia"])}</span></span>'
        f'<span class="p-folio">{folio}</span>'
        "</footer>"
    )


def fondo_hoja(fotos: tuple[tuple[str, str], ...]) -> str:
    """Fotos de platos tenues como fondo de la hoja (archivo, clase CSS)."""
    if not fotos:
        return ""
    imgs = "".join(
        f'<img class="{clase}" src="assets/fotos/{archivo}" alt="">'
        for archivo, clase in fotos
    )
    return f'<div class="foto-fondo" aria-hidden="true">{imgs}</div>'


def deco(lado: str, hojas: bool = True, ramo: bool = True, extra: str = "") -> str:
    partes = []
    if hojas:
        partes.append('<img class="deco deco-hojas" src="assets/corner-leaves.png" alt="">')
    if ramo:
        partes.append('<img class="deco deco-ramo" src="assets/corner-floral.png" alt="">')
    if extra:
        partes.append(extra)
    return "".join(partes)


def hoja(contenido: str, folio: int, lado: str, clases: str = "",
         decoracion: str = "", fotos: tuple[tuple[str, str], ...] = ()) -> str:
    return (
        f'<section class="hoja {lado} {clases}">'
        f'{fondo_hoja(fotos)}'
        '<img class="marca-agua" src="assets/logo-script.png" alt="" aria-hidden="true">'
        f"{decoracion}"
        f'<div class="cuerpo-hoja">{contenido}</div>'
        f"{pie(folio)}"
        f"</section>"
    )


# ------------------------------------------------------------------ páginas
TOTAL_PLATOS = sum(1 for c in CATS.values() if c["id"] != "llevar"
                   for it in c["items"] if not it.get("g"))
TOTAL_SECCIONES = len(CATS)


def portada() -> str:
    return (
        '<section class="hoja portada">'
        '<div class="foto-fondo" aria-hidden="true">'
        '<img class="ff-portada" src="assets/fotos/portada-sandwich.jpg" alt="">'
        "</div>"
        '<img class="rama-grande" src="assets/rama-grande.png" alt="">'
        '<img class="p-flores" src="assets/fb-flores.png" alt="">'
        '<img class="p-amarillas" src="assets/fb-amarillas.png" alt="">'
        '<img class="p-colibri" src="assets/fb-colibri.png" alt="">'
        '<div class="p-texto">'
        f'<p class="p-over">{escape(marca["ciudad"])} · Perú</p>'
        '<img class="p-logo" src="assets/logo-script.png" alt="Capriccio">'
        '<div class="p-adorno"><span></span><i class="p-flor"></i><span></span></div>'
        '<h1 class="p-titulo">Carta <em>de comidas</em></h1>'
        f'<p class="p-bajada">{escape(marca["bajada"])}</p>'
        f'<span class="p-sello">Edición {ANIO} · Carta viva</span>'
        f'<p class="p-datos"><b>{TOTAL_PLATOS}</b> platos y bebidas · '
        f'<b>{TOTAL_SECCIONES}</b> secciones</p>'
        "</div>"
        "</section>"
    )


def destaque_favoritos() -> str:
    fav = []
    for cid in ("especiales", "calientes"):
        for it in CATS[cid]["items"]:
            if it.get("tag", "").lower() == "favorito":
                fav.append((it["n"], it.get("p") or [], CATS[cid].get("cols") or []))
    lis = []
    for nombre, precios, cols in fav:
        partes = []
        for i, v in enumerate(precios):
            if v is None:
                continue
            et = f"<small>{escape(cols[i])}</small>" if i < len(cols) else ""
            partes.append(f"{money(v)}{et}")
        lis.append(f'<li><span class="d-nombre">{escape(nombre)}</span>'
                   f'<span class="d-precio">{" · ".join(partes)}</span></li>')
    return (
        '<aside class="destaque">'
        '<p class="d-kicker">Los más pedidos</p>'
        f'<ul>{"".join(lis)}</ul>'
        '<p class="d-nota">Dos clásicos que nunca fallan, con su precio a la vista.</p>'
        "</aside>"
    )


def pagina_sandwiches() -> str:
    contenido = (
        '<div class="rejilla">'
        f'<div class="col">{bloque("especiales")}{destaque_favoritos()}</div>'
        f'<div class="col">{bloque("calientes")}</div>'
        "</div>"
    )
    return hoja(contenido, 2, "izq", "p2", deco("izq"),
                (("tenue-brunch-v-izq.jpg", "ff-a"),
                 ("tenue-cafe-libro-v-der.jpg", "ff-b")))


def pagina_casa() -> str:
    contenido = (
        '<div class="rejilla">'
        f'<div class="col">{bloque("frios")}</div>'
        f'<div class="col">{bloque("pizzetas")}</div>'
        "</div>"
        f'{bloque("piqueos", extra_clase="banda-2 banda-caja")}'
    )
    return hoja(contenido, 3, "der", "p3", deco("der"),
                (("tenue-cafes-v-izq.jpg", "ff-a"),
                 ("tenue-pizza-v-der.jpg", "ff-b")))


def pagina_frescas() -> str:
    contenido = (
        '<div class="rejilla">'
        f'<div class="col">{bloque("ensaladas", pw=18.4)}</div>'
        f'<div class="col">{bloque("combos")}</div>'
        "</div>"
    )
    return hoja(contenido, 4, "izq", "p4", deco("izq"),
                (("tenue-jugos-v-izq.jpg", "ff-a"),
                 ("tenue-ensalada-v-der.jpg", "ff-b")))


def dock_llevar() -> str:
    """Destacado «10 · Descartables» con los ítems de la sección Para llevar."""
    cat = CATS.get("llevar")
    if not cat:
        return ""
    filas = []
    for it in cat["items"]:
        if it.get("g"):
            continue
        precios = [v for v in (it.get("p") or []) if v is not None]
        p = " · ".join(money(v, bool(it.get("extra"))) for v in precios)
        filas.append(
            '<li><span class="dl-nombre">' + escape(it["n"]) + "</span>"
            '<span class="dl-puntos"></span>'
            f'<span class="dl-precio">{p}</span></li>'
        )
    if not filas:
        return ""
    cinta = "".join("<span>· Carta de comidas</span>" for _ in range(3))
    numero = (cat.get("kicker") or "").partition("·")[0].strip()
    return (
        '<aside class="dock-llevar">'
        f'<span class="dl-num">{escape(numero)}</span>'
        '<p class="dl-kicker">Descartables</p>'
        '<h3 class="dl-titulo">Para llevar</h3>'
        f'<p class="dl-nota">{escape(cat.get("nota", ""))}</p>'
        f'<ul class="dl-items">{"".join(filas)}</ul>'
        f'<p class="dl-cinta">{cinta}</p>'
        "</aside>"
    )


def pagina_dulce() -> str:
    extra_deco = (
        '<img class="flor-suelta" src="assets/flor-5.png" alt="" '
        'style="right:-11mm;top:60mm;width:40mm;opacity:.45;transform:rotate(14deg)">'
        '<img class="flor-suelta" src="assets/flor-7.png" alt="" '
        'style="left:44%;top:9mm;width:25mm;opacity:.5;transform:rotate(-24deg)">'
        '<img class="flor-suelta" src="assets/flor-8.png" alt="" '
        'style="left:2%;top:2%;width:30mm;opacity:.35;transform:rotate(30deg)">'
    )
    contenido = (
        '<div class="rejilla">'
        f'<div class="col">{bloque("helados")}</div>'
        f'<div class="col">{bloque("postres", pw=18.7)}{dock_llevar()}</div>'
        "</div>"
    )
    return hoja(contenido, 5, "der", "p5", deco("der", ramo=False, extra=extra_deco),
                (("tenue-copas-v-izq.jpg", "ff-a"),
                 ("tenue-postres-v-der.jpg", "ff-b")))


def cinta_web() -> str:
    """Franja de cierre de la hoja de bebidas: invita a la carta web."""
    return (
        '<aside class="cinta-web">'
        '<p class="cw-kicker">Carta viva</p>'
        '<p class="cw-texto">Carta web '
        '<span class="cw-url">cartacapriccio.web.app/carta-comidas</span></p>'
        '<p class="cw-nota">Secciones y precios actualizados en tu celular · '
        'Escanea el QR de la contraportada.</p>'
        "</aside>"
    )


def pagina_bebidas() -> str:
    contenido = (
        '<div class="rejilla">'
        f'<div class="col">{bloque("bebidas")}</div>'
        f'<div class="col">{bloque("jugos")}</div>'
        "</div>"
        f"{cinta_web()}"
    )
    return hoja(contenido, 6, "izq", "p6", deco("izq"),
                (("tenue-bebidas-v-izq.jpg", "ff-a"),
                 ("tenue-jugos-v-der.jpg", "ff-b")))


def pagina_cafe() -> str:
    contenido = (
        '<div class="rejilla una-col">'
        f'<div class="col">{bloque("cafes", pw=18)}</div>'
        "</div>"
    )
    ramo_izq = ('<img class="deco" src="assets/corner-floral.png" alt="" '
                'style="left:-8mm;bottom:-8mm;width:57mm">')
    return hoja(contenido, 7, "der", "p7", deco("der", extra=ramo_izq),
                (("tenue-cafe-libro-v-izq.jpg", "ff-a"),
                 ("tenue-cafes-v-der.jpg", "ff-b")))


def pagina_intifraps() -> str:
    contenido = (
        f'<div class="frappes">{bloque_paneles("frappes", pw=13.5)}</div>'
        f'<div class="tes">{bloque("tes", pw=18)}</div>'
    )
    return hoja(contenido, 8, "izq", "p8", deco("izq"),
                (("tenue-bebidas-v-izq.jpg", "ff-a"),
                 ("tenue-bebidas-v-der.jpg", "ff-b")))


def contraportada() -> str:
    return (
        '<section class="hoja contra">'
        '<div class="foto-fondo" aria-hidden="true">'
        '<img class="ff-a" src="assets/fotos/tenue-cafe-libro-v-izq.jpg" alt="">'
        '<img class="ff-b" src="assets/fotos/tenue-postres-v-der.jpg" alt="">'
        '</div>'
        '<img class="c-flores" src="assets/fb-flores.png" alt="">'
        '<img class="c-amarillas" src="assets/fb-amarillas.png" alt="">'
        '<img class="c-magnolias" src="assets/flor-magnolias.png" alt="">'
        '<img class="c-colibri" src="assets/fb-colibri.png" alt="">'
        '<img class="c-marca-agua" src="assets/logo-script.png" alt="" aria-hidden="true">'
        '<div class="c-texto">'
        '<p class="c-over">Carta viva</p>'
        '<img class="c-logo" src="assets/logo-script.png" alt="Capriccio">'
        f'<p class="c-sub">Carta de comidas <em>· {escape(marca["ciudad"])}</em></p>'
        '<p class="c-bajada">Escanea el código y lleva la carta siempre contigo: '
        'secciones y precios actualizados en tu celular.</p>'
        '<div class="c-qrs">'
        '<div class="c-qr-caja">'
        '<img src="assets/qr-carta.png" alt="Código QR de la carta de comidas">'
        '<p class="c-qr-titulo">Carta de comidas</p>'
        '<span>cartacapriccio.web.app/carta-comidas</span>'
        '</div>'
        '<div class="c-qr-caja">'
        '<img src="assets/qr-tortas.png" alt="Código QR del catálogo de tortas">'
        '<p class="c-qr-titulo">Catálogo de tortas</p>'
        '<span>cartacapriccio.web.app</span>'
        '</div>'
        '</div>'
        '<p class="c-gracias"><span class="cg-script">Gracias</span>'
        '<em>por compartir la mesa</em></p>'
        '</div>'
        '<div class="c-legal">'
        f'<p>{escape(datos["legal"])}</p>'
        f'<p>{escape(datos["alergia"])}</p>'
        f'<p class="c-firma">Capriccio · {escape(marca["ciudad"])} · Edición {ANIO}</p>'
        '</div>'
        '<span class="c-spark" style="left:19mm; top:26mm; font-size:10pt">✦</span>'
        '<span class="c-spark" style="right:16mm; top:92mm; font-size:12pt">✦</span>'
        '<span class="c-spark" style="left:15mm; top:122mm; font-size:8pt">✦</span>'
        '<span class="c-spark" style="right:21mm; top:188mm; font-size:11pt">✦</span>'
        '<span class="c-spark" style="left:24mm; top:214mm; font-size:9pt">✦</span>'
        '<span class="c-spark" style="right:30mm; top:243mm; font-size:8pt">✦</span>'
        '</section>'
    )


def preparar_qr() -> None:
    """QR de comidas enviado por el cliente, con margen de silencio para impresión.

    La imagen original viene recortada al borde del símbolo: se le añaden cuatro
    módulos de margen del mismo color de fondo para que escanee bien en papel.
    """
    if not QR_COMIDAS.exists():
        raise FileNotFoundError(f"Falta el QR de comidas: {QR_COMIDAS}")
    im = Image.open(QR_COMIDAS).convert("RGB")
    colores = im.getcolors(im.width * im.height) or [(0, (255, 255, 255))]
    fondo = max(colores)[1]
    dif = ImageChops.difference(im, Image.new("RGB", im.size, fondo)).convert("L")
    mascara = dif.point(lambda v: 255 if v > 60 else 0)
    caja = mascara.getbbox() or (0, 0, im.width, im.height)
    # Tamaño de módulo: el tramo más corto de un módulo en las filas altas del
    # símbolo (se descartan el marco decorativo del borde y el logo central).
    tramos: list[int] = []
    tope = min(caja[3], caja[1] + 200)
    for y in range(caja[1], tope, 5):
        fila = mascara.crop((0, y, im.width, y + 1)).tobytes()
        largo = 0
        for v in fila + b"\x00":
            if v:
                largo += 1
            elif largo:
                if 5 <= largo <= im.width // 2:
                    tramos.append(largo)
                largo = 0
    modulo = float(min(tramos)) if tramos else im.width / 45
    margen = int(round(4 * modulo))
    lienzo = Image.new("RGB", (im.width + 2 * margen, im.height + 2 * margen), fondo)
    lienzo.paste(im, (margen, margen))
    lienzo.save(ASSETS / "qr-carta.png", optimize=True)
    print("QR:", lienzo.size, f"módulo {modulo:.2f}px · margen {margen}px")


# ------------------------------------------------------------------ main
def main() -> None:
    solo_html = "--solo-html" in sys.argv
    ASSETS.mkdir(exist_ok=True)
    BUILD.mkdir(exist_ok=True)
    preparar_qr()

    hojas = [
        portada(),
        pagina_sandwiches(),
        pagina_casa(),
        pagina_frescas(),
        pagina_dulce(),
        pagina_bebidas(),
        pagina_cafe(),
        pagina_intifraps(),
        contraportada(),
    ]
    html = (
        "<!doctype html>\n<html lang=\"es\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<title>Capriccio · Carta de comidas — Edición impresa</title>\n"
        '<link rel="stylesheet" href="estilos-impresion.css">\n'
        "</head>\n<body>\n" + "\n".join(hojas) + "\n</body>\n</html>\n"
    )
    HTML_OUT.write_text(html, encoding="utf-8")
    print(f"HTML -> {HTML_OUT} ({len(html) / 1024:.0f} KB)")

    if solo_html:
        return
    if PDF_OUT.exists():
        PDF_OUT.unlink()
    cmd = [EDGE, "--headless=new", "--disable-gpu", "--no-first-run",
           "--no-default-browser-check", "--no-pdf-header-footer",
           "--virtual-time-budget=60000", f"--print-to-pdf={PDF_OUT}",
           HTML_OUT.as_uri()]
    res = subprocess.run(cmd, capture_output=True, text=True,
                         encoding="utf-8", errors="replace", timeout=180)
    print("edge exit:", res.returncode)
    if res.returncode != 0 or not PDF_OUT.exists():
        print(res.stderr[-1500:])
        raise SystemExit("No se generó el PDF")
    print(f"PDF -> {PDF_OUT} ({PDF_OUT.stat().st_size / 1048576:.2f} MB)")


if __name__ == "__main__":
    main()

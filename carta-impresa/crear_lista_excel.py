# -*- coding: utf-8 -*-
"""Crea la lista Excel de todos los productos y precios de Capriccio.

Fuente : ..\\carta-comidas-web\\datos.json
Salida : ..\\Carta Capriccio - Productos y precios.xlsx
Uso    : py crear_lista_excel.py
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = Path(r"C:\Users\ALMC-RL\Documents\pcs\carta-impresa")
DATOS = Path(r"C:\Users\ALMC-RL\Documents\pcs\carta-comidas-web\datos.json")
OUT = Path(r"C:\Users\ALMC-RL\Documents\pcs\Carta Capriccio - Productos y precios.xlsx")

VINO = "8A2E44"
VINO_OSC = "6C2134"
ROSA = "FAE5EC"
ROSA_CLARO = "FDF5F7"
ORO = "B08A57"
TINTA = "38232C"
GRIS = "5A3E4A"

datos = json.loads(DATOS.read_text(encoding="utf-8"))
CATS = datos["categorias"]
HOY = date.today().strftime("%d/%m/%Y")


def opciones(cat) -> str:
    cols = cat.get("cols") or []
    subs = cat.get("sub") or []
    if not cols:
        return "Único"
    partes = []
    for i, c in enumerate(cols):
        s = f" ({subs[i]})" if i < len(subs) and subs[i] else ""
        partes.append(f"{c}{s}")
    return " / ".join(partes)


def num(v):
    return round(float(v), 2) if v is not None else None


# ----------------------------------------------------------- filas de datos
filas = []          # (sección, grupo, producto, desc, opciones, precios, extra)
detalle = []        # (sección, producto, tamaño, precio)
resumen = []        # (sección, n productos, n extras, opciones, nota)
for cat in CATS:
    grupo = ""
    n_prod = n_extra = 0
    for it in cat["items"]:
        if it.get("g"):
            grupo = it["g"]
            continue
        precios = it.get("p") or []
        extra = bool(it.get("extra"))
        filas.append((cat["nombre"], grupo, it["n"], it.get("d", ""),
                      opciones(cat), [num(v) for v in precios], extra))
        labels = cat.get("cols") or (["Precio"] if precios else [])
        for i, v in enumerate(precios):
            if v is None:
                continue
            etiqueta = labels[i] if i < len(labels) else f"Precio {i + 1}"
            detalle.append((cat["nombre"], it["n"], etiqueta, num(v)))
        if extra:
            n_extra += 1
        else:
            n_prod += 1
    resumen.append((cat["nombre"], n_prod, n_extra, opciones(cat),
                    " ".join((cat.get("nota") or "").split())))


# ----------------------------------------------------------- estilos
thin = Side(style="thin", color="E8CBD4")
borde = Border(bottom=thin)
hdr_fill = PatternFill("solid", fgColor=VINO)
band_fill = PatternFill("solid", fgColor=ROSA)


def cabecera(ws, fila, encabezados, ancho_min=8):
    for i, h in enumerate(encabezados, 1):
        c = ws.cell(row=fila, column=i, value=h)
        c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        c.fill = hdr_fill
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = Border(bottom=Side(style="medium", color=VINO_OSC))
    ws.row_dimensions[fila].height = 22


def titulo(ws, texto, sub, ncols):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    c = ws.cell(row=1, column=1, value=texto)
    c.font = Font(name="Georgia", size=16, bold=True, color=VINO)
    c.alignment = Alignment(vertical="center")
    c = ws.cell(row=2, column=1, value=sub)
    c.font = Font(name="Georgia", size=10, italic=True, color=GRIS)
    c.alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 26
    ws.row_dimensions[2].height = 18


wb = Workbook()

# ----------------------------------------------------------- hoja 1
ws = wb.active
ws.title = "Productos y precios"
ws.sheet_view.showGridLines = False
enc = ["N°", "Sección", "Grupo", "Producto", "Descripción", "Opciones de precio",
       "Precio 1", "Precio 2", "Precio 3", "Extra"]
titulo(ws, "CAPRICCIO · Carta de comidas", f"Todos los productos y precios · {HOY}", len(enc))
cabecera(ws, 4, enc)
r = 5
for i, (sec, grupo, nombre, desc, opts, precios, extra) in enumerate(filas, 1):
    vals = [i, sec, grupo, nombre, desc, opts,
            precios[0] if len(precios) > 0 else None,
            precios[1] if len(precios) > 1 else None,
            precios[2] if len(precios) > 2 else None,
            "Sí" if extra else ""]
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=v)
        c.border = borde
        c.font = Font(name="Calibri", size=10, color=TINTA)
        if j == 4:
            c.font = Font(name="Calibri", size=10, bold=True, color=TINTA)
        if j == 5:
            c.font = Font(name="Calibri", size=9, italic=True, color=GRIS)
        if j in (7, 8, 9) and v is not None:
            c.number_format = '"S/ "0.00'
            c.alignment = Alignment(horizontal="right")
        if j in (1, 10):
            c.alignment = Alignment(horizontal="center")
        if i % 2 == 0:
            c.fill = PatternFill("solid", fgColor=ROSA_CLARO)
    r += 1
ws.auto_filter.ref = f"A4:J{r - 1}"
ws.freeze_panes = "A5"
for col, w in zip("ABCDEFGHIJ", (5, 26, 26, 34, 40, 30, 11, 11, 11, 7)):
    ws.column_dimensions[col].width = w

# ----------------------------------------------------------- hoja 2
ws2 = wb.create_sheet("Precios por tamaño")
ws2.sheet_view.showGridLines = False
enc2 = ["Sección", "Producto", "Tamaño", "Precio"]
titulo(ws2, "CAPRICCIO · Precios por tamaño", "Una fila por producto y tamaño · listo para filtrar o tabular", len(enc2))
cabecera(ws2, 4, enc2)
r = 5
for i, (sec, nombre, tam, precio) in enumerate(detalle):
    for j, v in enumerate((sec, nombre, tam, precio), 1):
        c = ws2.cell(row=r, column=j, value=v)
        c.border = borde
        c.font = Font(name="Calibri", size=10, color=TINTA)
        if j == 4:
            c.number_format = '"S/ "0.00'
            c.alignment = Alignment(horizontal="right")
        if i % 2:
            c.fill = PatternFill("solid", fgColor=ROSA_CLARO)
    r += 1
ws2.auto_filter.ref = f"A4:D{r - 1}"
ws2.freeze_panes = "A5"
for col, w in zip("ABCD", (28, 40, 18, 12)):
    ws2.column_dimensions[col].width = w

# ----------------------------------------------------------- hoja 3
ws3 = wb.create_sheet("Secciones")
ws3.sheet_view.showGridLines = False
enc3 = ["Sección", "Productos", "Extras", "Tamaños de precio", "Nota"]
titulo(ws3, "CAPRICCIO · Secciones", f"{len(CATS)} secciones de la carta", len(enc3))
cabecera(ws3, 4, enc3)
r = 5
for i, (sec, n, ne, opts, nota) in enumerate(resumen):
    for j, v in enumerate((sec, n, ne, opts, nota), 1):
        c = ws3.cell(row=r, column=j, value=v)
        c.border = borde
        c.font = Font(name="Calibri", size=10, color=TINTA)
        if j == 1:
            c.font = Font(name="Calibri", size=10, bold=True, color=VINO_OSC)
        if j in (2, 3):
            c.alignment = Alignment(horizontal="center")
        if j == 5:
            c.font = Font(name="Calibri", size=9, italic=True, color=GRIS)
            c.alignment = Alignment(wrap_text=True, vertical="top")
        if i % 2:
            c.fill = PatternFill("solid", fgColor=ROSA_CLARO)
    r += 1
tot = ws3.cell(row=r, column=1, value="TOTAL")
tot.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
tot.fill = PatternFill("solid", fgColor=VINO)
for j, v in ((2, sum(x[1] for x in resumen)), (3, sum(x[2] for x in resumen))):
    c = ws3.cell(row=r, column=j, value=v)
    c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=VINO)
    c.alignment = Alignment(horizontal="center")
for j in (4, 5):
    ws3.cell(row=r, column=j).fill = PatternFill("solid", fgColor=VINO)
for col, w in zip("ABCDE", (30, 11, 9, 30, 58)):
    ws3.column_dimensions[col].width = w

OUT.parent.mkdir(parents=True, exist_ok=True)
wb.save(OUT)
print(f"Excel -> {OUT}")
print(f"{len(filas)} productos · {len(detalle)} precios · {len(CATS)} secciones")

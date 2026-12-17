# Carta Capriccio

Proyecto de la carta de comidas de **Capriccio · Juliaca**: la carta web y la
carta impresa en A4.

## Contenido

| Carpeta | Descripción |
| --- | --- |
| `carta-comidas-web/` | Carta web (HTML/CSS/JS) generada desde `datos.json`. |
| `carta-impresa/` | Carta impresa A4 (8-9 páginas) en PDF, generada con Python + Edge. |
| `fotos/`, `fondos/` | Fotografías de platos y acuarelas usadas en el diseño. |
| `Carta Capriccio - Productos y precios.xlsx` | Lista de productos y precios. |

## Fuente de datos

`carta-comidas-web/datos.json` es la fuente canónica de productos, precios y
secciones; la web y el PDF impreso se generan desde ahí.

## Generar

```powershell
# Carta impresa (HTML + PDF)
cd carta-impresa
py generar_impresa.py

# Solo el HTML (sin imprimir a PDF)
py generar_impresa.py --solo-html

# Lista Excel de productos y precios
py crear_lista_excel.py
```

## Carta web

Publicada en <https://cartacapriccio.web.app/carta-comidas/>.

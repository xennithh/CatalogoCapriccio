import sys
sys.path.insert(0, r'C:\Users\ALMC-RL\Documents\pcs\carta-impresa')
import generar_impresa

hojas = [
    generar_impresa.portada(),
    generar_impresa.pagina_sandwiches(),
    generar_impresa.pagina_casa(),
    generar_impresa.pagina_frescas(),
    generar_impresa.pagina_dulce(),
    generar_impresa.pagina_bebidas(),
    generar_impresa.pagina_cafe(),
    generar_impresa.contraportada(),
]

html = (
    '<!doctype html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n'
    '<title>Capriccio · Carta de comidas — Edición impresa</title>\n'
    '<link rel="stylesheet" href="estilos-impresion.css">\n'
    '</head>\n<body>\n' + '\n'.join(hojas) + '\n</body>\n</html>\n'
)

# Check if c-bottom is in the joined HTML
if 'c-bottom' in html:
    print('c-bottom found in joined HTML')
else:
    print('c-bottom NOT in joined HTML')
    # Find where the contra section ends
    idx = html.find('</section>')
    if idx >= 0:
        print('Contra section ends at', idx)
        # Show what's just before the ending
        start = max(0, idx-100)
        print('Contra section last 100 chars:', repr(html[start:idx+10]))

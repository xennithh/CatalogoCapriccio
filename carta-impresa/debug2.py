import sys
sys.path.insert(0, r'C:\Users\ALMC-RL\Documents\pcs\carta-impresa')
import importlib
import generar_impresa
importlib.reload(generar_impresa)

# Call contraportada directly from the reloaded module
result = generar_impresa.contraportada()
print('Result has c-bottom:', 'c-bottom' in result)

# Now check what main generates
# The main function writes to HTML_OUT
# Let's manually do what main does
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

html_part = '<!doctype html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n<title>Capriccio · Carta de comidas — Edición impresa</title>\n<link rel="stylesheet" href="estilos-impresion.css">\n</head>\n<body>\n' + '\n'.join(hojas) + '\n</body>\n</html>\n'

idx = html_part.find('c-bottom')
print('c-bottom in manually joined HTML:', idx >= 0)

if idx >= 0:
    print('Found at:', idx)
    print(html_part[idx:idx+300])
else:
    # Show where the contra section ends
    idx2 = html_part.find('</section>', html_part.find('hoja contra'))
    if idx2 >= 0:
        print('Contra section ends at', idx2)
        print('Last 200 chars before end:', repr(html_part[idx2-200:idx2]))

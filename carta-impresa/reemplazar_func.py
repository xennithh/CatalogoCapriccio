import re
from pathlib import Path

path = Path(r'C:\Users\ALMC-RL\Documents\pcs\carta-impresa\generar_impresa.py')
content = path.read_text(encoding='utf-8')

# Define the new function (using regular string with escaped quotes where needed)
new_func = """def contraportada() -> str:
    return (
        '<section class=\"hoja contra\">'
        '<div class=\"foto-fondo\" aria-hidden=\"true\">'
        '<img class=\"ff-a\" src=\"assets/fotos/tenue-cafe-libro-v-izq.jpg\" alt=\"\">'
        '<img class=\"ff-b\" src=\"assets/fotos/tenue-postres-v-der.jpg\" alt=\"\">'
        '</div>'
        '<img class=\"c-flores\" src=\"assets/fb-flores.png\" alt=\"\">'
        '<img class=\"c-amarillas\" src=\"assets/fb-amarillas.png\" alt=\"\">'
        '<img class=\"c-colibri\" src=\"assets/fb-colibri.png\" alt=\"\">'
        '<img class=\"c-marca-agua\" src=\"assets/logo-script.png\" alt=\"\" aria-hidden=\"true\">'
        '<div class=\"c-texto\">'
        '<p class=\"c-over\">Carta viva</p>'
        '<img class=\"c-logo\" src=\"assets/logo-script.png\" alt=\"Capriccio\">'
        f'<p class=\"c-sub\">Carta de comidas <em>· {escape(marca[\"ciudad\"])}</em></p>'
        '<p class=\"c-bajada\">Escanea el código y lleva la carta siempre contigo: '
        'fotos, secciones y precios actualizados en tu celular.</p>'
        '<div class=\"c-qr-caja\"><img src=\"assets/qr-carta.png\" alt=\"Código QR de la carta web\"><span>cartacapriccio.web.app/carta-comidas</span></div>'
        '</div>'
        '<div class=\"c-legal\">'
        f'<p>{escape(datos["legal"])}</p>'
        f'<p>{escape(datos["alergia"])}</p>'
        f'<p class=\"c-firma\">Capriccio · {escape(marca["ciudad"])} · Edición {ANIO}</p>'
        '</div>'
        '<div class=\"c-bottom\">'
        '12'
        '<p class=\"l-titulo\">DESCARTABLES</p>'
        '<p class=\"l-sub\">Para llevar</p>'
        '<p class=\"l-desc\">Empaques y descartables para tu pedido.</p>'
        '<p class=\"l-costo\">Costo de vaso<br>+ S/ 1</p>'
        '<p class=\"l-costo\">Costo de taper<br>+ S/ 1</p>'
        '<p class=\"l-costo\">Bolsa de papel<br>+ S/ 1</p>'
        '<p class=\"l-carta\">· CARTA DE COMIDAS</p>'
        '<p class=\"l-carta\">· CARTA DE COMIDAS</p>'
        '<p class=\"l-carta\">· CARTA DE COMIDAS</p>'
        '<p class=\"l-total\">+ S/ 1</p>'
        '</div>'
        '<div class=\"c-magia\">*</div>'
        '</section>'
    )"""

# Find the old function and replace it
# The old function starts at 'def contraportada' and goes to the next top-level def or end
pattern = r'def contraportada\(\) -> str:.*'

# Try to find and replace
new_content = re.sub(pattern, new_func, content, flags=re.DOTALL)

if new_content == content:
    print('Pattern not found, trying alternative...')
    # Try simpler: just replace the specific section
    # Remove the old llevar_html and the ternary, replace the return
    pass
else:
    print('Pattern replaced successfully')

path.write_text(new_content, encoding='utf-8')
print('Done')

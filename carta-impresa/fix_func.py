import re
from pathlib import Path

path = Path(r'C:\Users\ALMC-RL\Documents\pcs\carta-impresa\generar_impresa.py')
content = path.read_text(encoding='utf-8')

# Find the contraportada function
idx = content.find('def contraportada')
if idx < 0:
    print('Function not found')
    exit(1)

# Find the end of the function (next top-level def or end of file)
next_def = content.find('\ndef ', idx + 1)
if next_def > 0:
    func_start = idx
    func_end = next_def
else:
    func_start = idx
    func_end = len(content)

# The function content to replace
old_func = content[func_start:func_end]

# New function - only the second return (with c-bottom and c-magia)
new_func = 'def contraportada() -> str:\\n    return (\\n        \\'<section class=\\\"hoja contra\\\">\\n\\'\n        \\'<div class=\\\"foto-fondo\\\" aria-hidden=\\\"true\\\">\\n\\'\n        \\'<img class=\\\"ff-a\\\" src=\\\"assets/fotos/tenue-cafe-libro-v-izq.jpg\\\" alt=\\\">\\n\\'\n        \\'<img class=\\\"ff-b\\\" src=\\\"assets/fotos/tenue-postres-v-der.jpg\\\" alt=\\\">\\n\\'\n        \\'</div>\\n\\'\n        \\'<img class=\\\"c-flores\\\" src=\\\"assets/fb-flores.png\\\" alt=\\\">\\n\\'\n        \\'<img class=\\\"c-amarillas\\\" src=\\\"assets/fb-amarillas.png\\\" alt=\\\">\\n\\'\n        \\'<img class=\\\"c-colibri\\\" src=\\\"assets/fb-colibri.png\\\" alt=\\\">\\n\\'\n        \\'<img class=\\\"c-marca-agua\\\" src=\\\"assets/logo-script.png\\\" alt=\\\"\\\" aria-hidden=\\\"true\\\">\\n\\'\n        \\'<div class=\\\"c-texto\\\">\\n\\'\n        \\'<p class=\\\"c-over\\\">Carta viva</p>\\n\\'\n        \\'<img class=\\\"c-logo\\\" src=\\\"assets/logo-script.png\\\" alt=\\\"Capriccio\\\">\\n\\'\n        f\\'<p class=\\\"c-sub\\\">Carta de comidas <em>· {escape(marca[\\\"ciudad\\\"])}</em></p>\\n\\'\n        \\'<p class=\\\"c-bajada\\\">Escanea el código y lleva la carta siempre contigo: \\n\\'\n        \\'fotos, secciones y precios actualizados en tu celular.\\</p>\\n\\'\n        \\'<div class=\\\"c-qr-caja\\\">\\n\\'\n        \\'<img src=\\\"assets/qr-carta.png\\\" alt=\\\"Código QR de la carta web\\\">\\n\\'\n        \\'<span>cartacapriccio.web.app/carta-comidas</span>\\</div>\\n\\'\n        \\'</div>\\n\\'\n        \\'<div class=\\\"c-legal\\\">\\n\\'\n        f'<p>{escape(datos[\\\"legal\\\"])}</p>\\n\\'\n        f'<p>{escape(datos[\\\"alergia\\\"])}</p>\\n\\'\n        f'<p class=\\\"c-firma\\\">Capriccio · {escape(marca[\\\"ciudad\\\"])} · Edición {ANIO}</p>\\n\\'\n        \\'</div>\\n\\'\n        \\'<div class=\\\"c-bottom\\\">\\n\\'\n        \\'12\\'\\n\\'\n        \\'<p class=\\\"l-titulo\\\">DESCARTABLES</p>\\n\\'\n        \\'<p class=\\\"l-sub\\\">Para llevar</p>\\n\\'\n        \\'<p class=\\\"l-desc\\\">Empaques y descartables para tu pedido.</p>\\n\\'\n        \\'<p class=\\\"l-costo\\\">Costo de vaso<br>+ S/ 1</p>\\n\\'\n        \\'<p class=\\\"l-costo\\\">Costo de taper<br>+ S/ 1</p>\\n\\'\n        \\'<p class=\\\"l-costo\\\">Bolsa de papel<br>+ S/ 1</p>\\n\\'\n        \\'<p class=\\\"l-carta\\\">· CARTA DE COMIDAS</p>\\n\\'\n        \\'<p class=\\\"l-carta\\\">· CARTA DE COMIDAS</p>\\n\\'\n        \\'<p class=\\\"l-carta\\\">· CARTA DE COMIDAS</p>\\n\\'\n        \\'<p class=\\\"l-total\\\">+ S/ 1</p>\\n\\'\n        \\'</div>\\n\\'\n        \\'<div class=\\\"c-magia\\\">*\\</div>\\n\\'\n        \\'</section>\\n\\'\n    )\\n'

# Actually, let me use a simpler approach - just replace the specific part
# Read the file and use a string replacement approach

# Find the start of the function and the pattern to replace
# The function returns two things - we need to replace the whole thing

# Let me just use a regex to replace the function
pattern = r'def contraportada\\(.*?\\) -> str:.*'

# Actually, let me just do a line-by-line replacement
lines = content.split('\\n')
# Find the function lines
func_start_line = None
func_end_line = None
in_func = False
for i, line in enumerate(lines):
    if 'def contraportada' in line:
        in_func = True
        func_start_line = i
    elif in_func and line.strip() and not line.startswith(' ') and line.startswith('def '):
        func_end_line = i
        break
    elif in_func and i > func_start_line + 50:  # safety limit
        func_end_line = i
        break

if func_start_line is not None and func_end_line is not None:
    # Replace the function lines
    new_lines = lines[:func_start_line] + [
        'def contraportada() -> str:',
        '    return (',
        '        \'<section class="hoja contra">\'',
        '        \'<div class="foto-fondo" aria-hidden="true">\'',
        '        \'<img class="ff-a" src="assets/fotos/tenue-cafe-libro-v-izq.jpg" alt="">\'',
        '        \'<img class="ff-b" src="assets/fotos/tenue-postres-v-der.jpg" alt="">\'',
        '        \'</div>\'',
        '        \'<img class="c-flores" src="assets/fb-flores.png" alt="">\'',
        '        \'<img class="c-amarillas" src="assets/fb-amarillas.png" alt="">\'',
        '        \'<img class="c-colibri" src="assets/fb-colibri.png" alt="">\'',
        '        \'<img class='c-marca-agua' src='assets/logo-script.png' alt='' aria-hidden='true'>\'',
        '        \'<div class="c-texto">\'',
        '        \'<p class="c-over">Carta viva</p>\'',
        '        \'<img class="c-logo" src="assets/logo-script.png" alt="Capriccio">\'',
        f'        f'<p class="c-sub">Carta de comidas <em>· {escape(marca["ciudad"])}</em></p>\'',
        '        \'<p class="c-bajada">Escanea el código y lleva la carta siempre contigo: \'',
        '        \'fotos, secciones y precios actualizados en tu celular.\</p>\'',
        '        \'<div class="c-qr-caja"><img src="assets/qr-carta.png" alt="Código QR de la carta web"><span>cartacapriccio.web.app/carta-comidas</span></div>\'',
        '        \'</div>\'',
        '        \'<div class="c-legal">\'',
        f'        f\'<p>{escape(datos["legal"])}</p>\'',
        f'        f\'<p>{escape(datos["alergia"])}</p>\'',
        f'        f\'<p class="c-firma">Capriccio · {escape(marca["ciudad"])} · Edición {ANIO}</p>\'',
        '        \'</div>\'',
        '        \'<div class="c-bottom">\'',
        '        \'12\'\'',
        '        \'<p class="l-titulo">DESCARTABLES</p>\'',
        '        \'<p class="l-sub">Para llevar</p>\'',
        '        \'<p class="l-desc">Empaques y descartables para tu pedido.</p>\'',
        '        \'<p class="l-costo">Costo de vaso<br>+ S/ 1</p>\'',
        '        \'<p class="l-costo">Costo de taper<br>+ S/ 1</p>\'',
        '        \'<p class="l-costo">Bolsa de papel<br>+ S/ 1</p>\'',
        '        \'<p class="l-carta">· CARTA DE COMIDAS</p>\'',
        '        \'<p class="l-carta">· CARTA DE COMIDAS</p>\'',
        '        \'<p class="l-carta">· CARTA DE COMIDAS</p>\'',
        '        \'<p class="l-total">+ S/ 1</p>\'',
        '        \'</div>\'',
        '        \'<div class="c-magia">*</div>\'',
        '        \'</section>\'',
        '    )\'',
    ] + lines[func_end_line:]
    
    new_content = '\\n'.join(new_lines)
    path.write_text(new_content, encoding='utf-8')
    print('Function fixed')
else:
    print(f'Could not find function boundaries: start={func_start_line}, end={func_end_line}')

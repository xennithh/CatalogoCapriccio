import pymupdf

pdf = r'C:\Users\ALMC-RL\Documents\pcs\carta-impresa\Carta Capriccio - Impresa A4.pdf'
doc = pymupdf.open(pdf)
print('PDF:', pdf)
print('Pages:', doc.page_count)
print()

full_text = ''
for i, p in enumerate(doc):
    text = p.get_text()
    full_text += ' ' + text

# Comprehensive checks
checks = []
checks.append(('8 páginas', doc.page_count == 8))
checks.append(('Para llevar en página 8', 'Para llevar' in full_text))
checks.append(('DESCARTABLES presente', 'DESCARTABLES' in full_text))
checks.append(('c-magia (*) presente', '*' in full_text))
checks.append(('Ingredientes adicionales presente', 'Ingredientes adicionales' in full_text))
checks.append(('Dock presentes', 'dock' in full_text))
checks.append(('No 951', '951' not in full_text))
checks.append(('No WhatsApp', 'whatsapp' not in full_text.lower()))
checks.append(('No pedidos por whatsapp', 'pedidos por whatsapp' not in full_text.lower()))
checks.append(('QR presente', 'cartacapriccio.web.app' in full_text))

print('=== VERIFICACIÓN FINAL ===')
for k, v in checks:
    print(f'  {k}: {v}')
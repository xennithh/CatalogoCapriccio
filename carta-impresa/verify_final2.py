import pymupdf

pdf = r'C:\Users\ALMC-RL\Documents\pcs\carta-impresa\Carta Capriccio - Impresa A4.pdf'
doc = pymupdf.open(pdf)
full_text = ''
for i, p in enumerate(doc):
    text = p.get_text()
    full_text += ' ' + text

dock_items = [
    'Milkshake Capriccio',
    '1 bola',
    '2 bolas',
    'Lomo',
    'Pollo',
    'Hamburguesa',
    'Adicional chantilly',
    'Adicional leche',
    'Adicional frozen',
    'Ingredientes adicionales',
]
print('=== ITEMS DE DORKS ===')
for item in dock_items:
    print(f'  {item}:', item in full_text)

# Check precios de los docks
print()
print('=== PRECIOS DE DORKS ===')
for price in ['S/ 18', 'S/ 7.50', 'S/ 11', 'S/ 24', 'S/ 12', 'S/ 2.50', 'S/ 2', 'S/ 3.00']:
    print(f'  {price}:', price in full_text)

# Check Para llevar items
print()
print('=== SECCIÓN PARA LLEVAR ===')
for item in ['Costo de vaso', 'Costo de taper', 'Bolsa de papel', '12']:
    print(f'  {item}:', item in full_text)
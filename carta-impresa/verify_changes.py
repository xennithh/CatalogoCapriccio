with open('generar_impresa.py', 'r') as f:
    c = f.read()

# Check 1
idx = c.find('def pagina_bebidas')
pbb = c[idx:idx+200]
print('1. bloque(llevar) in pagina_bebidas:', 'bloque(llevar)' in pbb, '(should be False)')

# Check 2
idx2 = c.find('def contraportada')
cp = c[idx2:idx2+500]
print('2. c-bottom in contraportada:', 'c-bottom' in cp, '(should be True)')
print('3. Para llevar in contraportada:', 'Para llevar' in cp, '(should be True)')
print('4. c-magia in contraportada:', 'c-magia' in cp, '(should be True)')

# Check 5
has_docks = 'pizzetas' in c and 'Ingredientes adicionales' in c
print('5. DOCKS has ingredientes adicionales:', has_docks, '(should be True)')

# Check 6
old = c.count('bloque(llevar)')
print('6. bloque(llevar) count:', old, '(should be 0)')

print()
print('All checks complete.')
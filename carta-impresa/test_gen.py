import sys
sys.path.insert(0, r'C:\Users\ALMC-RL\Documents\pcs\carta-impresa')
# Minimal setup - just check code changes
with open('generar_impresa.py', 'r') as f:
    code = f.read()

# Check key elements
print('1. c-bottom in code:', 'c-bottom' in code)
print('2. Para llevar in code:', 'Para llevar' in code)
print('3. DESCARTABLES in code:', 'DESCARTABLES' in code)
print('4. c-magia in code:', 'c-magia' in code)
print('5. bloque(llevar) count:', code.count('bloque(llevar)'))
print('6. pizzetas in code:', 'pizzetas' in code)
print('7. Ingredientes adicionales in code:', 'Ingredientes adicionales' in code)
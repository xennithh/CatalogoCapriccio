with open('carta-impresa.html', 'r') as f:
    c = f.read()
checks = []
checks.append('c-bottom' in c)
checks.append('DESCARTABLES' in c)
checks.append('Para llevar' in c)
checks.append('c-magia' in c)
checks.append('Ingredientes adicionales' in c)
checks.append('class="dock"' in c)
results = {
    'c-bottom': 'c-bottom' in c,
    'DESCARTABLES': 'DESCARTABLES' in c,
    'Para llevar': 'Para llegar' in c or 'Para llevar' in c,
    'c-magia': 'c-magia' in c,
    'Ingredientes adicionales': 'Ingredientes adicionales' in c,
    'dock class': 'class="dock"' in c,
}
for k, v in results.items():
    print(k + ':', v)
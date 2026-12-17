with open('carta-impresa.html', 'r') as f:
    c = f.read()

# Check for dock content
idx = c.find('class="dock"')
if idx >= 0:
    print('dock found at', idx)
    print(c[idx:idx+400])
else:
    print('No dock found')

print()
print('Check for Ingredientes kicker:')
idx2 = c.find('>Ingredientes<')
if idx2 >= 0:
    print('Ingredientes kickr found')
else:
    print('No Ingredientes kickr')

print()
print('Check for "Ingredientes adicionales":')
if 'Ingredientes adicionales' in c:
    print('found')
else:
    print('not found')
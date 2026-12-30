# El índice de los modelos de Cobblemon, desde cero: la lista, sus texturas y capas, y sus posturas. Solo nombres: ni un modelo ni
# una imagen de Cobblemon entran en el repositorio.
#   python hazlo.py <clon de cobblemon-assets> <jar de Cobblemon> <salida.json>
import difflib, json, os, re, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); DESTINO = os.path.abspath(sys.argv[3])
R, JAR = sys.argv[1].rstrip('/\\') + '/', sys.argv[2]
def modelos():
    for raiz in ['blockbench/pokemon'] + sorted(f'addons/{a}/pokemon' for a in os.listdir(R + 'addons') if os.path.isdir(R + f'addons/{a}/pokemon')):
        for d, ds, fs in os.walk(R + raiz):
            ds.sort()
            for f in sorted(fs):
                if f.endswith('.geo.json'): yield (d + '/' + f)[len(R):].replace('\\', '/')
TODAS = {}
for d, _, fs in os.walk(R + 'blockbench/pokemon'):
    for f in fs:
        if f.endswith('.png'): TODAS.setdefault(f[:-4].lower(), []).append((d + '/' + f)[len(R):].replace('\\', '/'))
def textura(geo):   # la que se llama como él, o la que más se le parezca por el principio (macho y hembra comparten la de la especie)
    d, n = os.path.split(geo); n = n[:-9]
    dirs = [d] + ([os.path.dirname(d)] if re.search(r'/\d{4}_[^/]+/', d + '/') and not re.search(r'/\d{4}_[^/]+$', d) else [])
    for x in dirs:
        hay = sorted(f[:-4] for f in os.listdir(R + x) if f.endswith('.png'))
        for h in hay:
            if h.lower() == n.lower(): return f'{x}/{h}.png'
        if n.lower() in TODAS: return sorted(TODAS[n.lower()])[0]
        limpias = [h for h in hay if not re.search(r'shiny|emissive|flame|alpha|translucen|transparen|_e$', h)]
        pre = [h for h in limpias if n.startswith(re.sub(r'_?1$', '', h))] or [h for h in limpias if h.startswith(n)] or [h for h in limpias if h.split('_')[0] == n.split('_')[0]]
        if pre: return f'{x}/{max(pre, key=lambda h: (n.startswith(h), len(os.path.commonprefix([h, n])), -len(h)))}.png'
        cerca = difflib.get_close_matches(n, limpias, 1, 0.5)   # (erratas: basculeigon_male.png)
        if cerca: return f'{x}/{cerca[0]}.png'
lista = []
for g in modelos():
    e = re.search(r'/(gen\w+)/(\d{4})_', g); m = {'name': os.path.basename(g)[:-9], 'gen': e[1] if e else '', 'dex': e[2] if e else '', 'geo': g}
    t = textura(g)
    if t: m['tex'] = t
    lista.append(m)
lista.sort(key=lambda m: (m['name'].lower(), m['geo']))
commit = subprocess.run(['git', '-C', R, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
try:
    open(DESTINO, 'w', encoding='utf8', newline='\n').write(json.dumps({'commit': commit, 'models': lista}, ensure_ascii=False, separators=(',', ':')))
    for paso in ('capas', 'posturas'): subprocess.run([sys.executable, os.path.join(AQUI, paso + '.py'), R, JAR, DESTINO], check=True)
    # y qué hay de verdad, para que la app no pida nunca a internet un archivo que no existe
    idx = json.load(open(DESTINO, encoding='utf8'))
    for m in idx['models']:
        if not os.path.exists(R + (m.get('anim') or m['geo'].replace('.geo.json', '.animation.json'))): m['anim'] = ''
        s = (m.get('tex') or '').replace('.png', '_shiny.png'); d, n = os.path.split(s)
        # (a veces con alguna mayúscula de más: `dracozolt_Shiny.png`)
        s = s and next((f'{d}/{f}' for f in sorted(os.listdir(R + d), key=lambda f: f != n) if f.lower() == n.lower()), '')
        if s and not m.get('texShiny'): m['texShiny'] = [s]
    open(DESTINO, 'w', encoding='utf8', newline='\n').write(json.dumps(idx, ensure_ascii=False, separators=(',', ':')) + '\n')
except BaseException:
    if os.path.exists(DESTINO): os.remove(DESTINO)   # (a medias, no)
    raise

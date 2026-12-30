# Mete en un zip el índice y los archivos de Cobblemon que nombra (y solo esos), y escribe su ficha. Con el paquete anterior,
# apunta también qué ha cambiado.
#   python paquete.py <clon de cobblemon-assets> <indice.json> <versión del mod> <carpeta de salida> [paquete anterior.zip]
import datetime, hashlib, json, os, re, subprocess, sys, zipfile
import novedades
R, INDICE, MOD, SALIDA = sys.argv[1].rstrip('/\\') + '/', sys.argv[2], sys.argv[3], sys.argv[4]
FORMATO = 1          # si la app dejara de entender los paquetes nuevos, se sube
MINIMO = 1150        # con menos modelos que estos, algo ha ido mal: no se publica
AQUI = os.path.dirname(os.path.abspath(__file__))

idx = json.load(open(INDICE, encoding='utf8')); commit = idx.pop('commit')
def rutas(x):        # todo lo que el índice nombra
    if isinstance(x, str):
        if re.fullmatch(r'(blockbench|addons)/.+\.(json|png)', x): yield x
    elif isinstance(x, dict):
        for v in x.values(): yield from rutas(v)
    elif isinstance(x, list):
        for v in x: yield from rutas(v)
pide = set(rutas(idx['models']))
for m in idx['models']:
    if 'anim' not in m: pide.add(m['geo'].replace('.geo.json', '.animation.json'))
faltan = sorted(p for p in pide if not os.path.isfile(R + p))
if faltan: sys.exit(f'{len(faltan)} archivos del índice no existen: {faltan[:5]}')
if len(idx['models']) < MINIMO: sys.exit(f'solo {len(idx["models"])} modelos: algo ha ido mal')
for m in idx['models']:   # cada modelo, legible y con algo dentro
    if not json.loads(open(R + m['geo'], encoding='utf-8-sig').read(), strict=False).get('minecraft:geometry'): sys.exit(f'{m["geo"]} no es un modelo')

creditos = open(os.path.join(AQUI, 'CREDITOS.txt'), encoding='utf8').read().replace('{commit}', commit)
dentro = {p: open(R + p, 'rb').read() for p in pide}
dentro['indice.json'] = json.dumps(idx, ensure_ascii=False, separators=(',', ':')).encode()
if len(sys.argv) > 5:
    with zipfile.ZipFile(sys.argv[5]) as f: antes = {n: f.read(n) for n in f.namelist()}
    # el día es el del cambio en Cobblemon; si es el mismo commit (solo ha cambiado el mod), hoy
    dia = subprocess.run(['git', '-C', R, 'log', '-1', '--format=%cd', '--date=format-local:%Y-%m-%d'], env={**os.environ, 'TZ': 'UTC'}, capture_output=True, text=True, check=True).stdout.strip()
    if commit in antes['CREDITOS.txt'].decode(): dia = datetime.date.today().isoformat()
    # (el primer paquete con novedades parte de las que hay aquí, hechas con el historial de Cobblemon)
    hechas = antes.get('novedades.json') or open(os.path.join(AQUI, 'novedades.json'), 'rb').read()
    lista = novedades.junta(json.loads(hechas), dia, novedades.compara(antes, dentro))
    dentro['novedades.json'] = json.dumps(lista, separators=(',', ':')).encode()
huella = hashlib.sha256()
for p in sorted(dentro): huella.update(p.encode() + b'\0' + hashlib.sha256(dentro[p]).digest())
version = huella.hexdigest()[:16]   # la del contenido: si nada de lo que se usa cambia, es la misma
dentro['LICENCIA.txt'] = open(os.path.join(AQUI, 'LICENCIA-MODELOS.txt'), 'rb').read(); dentro['CREDITOS.txt'] = creditos.encode()
os.makedirs(SALIDA, exist_ok=True); z = os.path.join(SALIDA, 'modelos.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as f:
    for p in sorted(dentro): f.writestr(zipfile.ZipInfo(p, (2020, 1, 1, 0, 0, 0)), dentro[p], zipfile.ZIP_DEFLATED, 9)
b = open(z, 'rb').read()
ficha = {'formato': FORMATO, 'version': version, 'commit': commit, 'mod': MOD, 'modelos': len(idx['models']), 'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest(), 'fecha': datetime.date.today().isoformat()}
json.dump(ficha, open(os.path.join(SALIDA, 'modelos.json'), 'w', encoding='utf8'), indent=1)
print(json.dumps(ficha))

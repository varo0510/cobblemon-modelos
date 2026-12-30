# Qué ha cambiado de un paquete al siguiente, para que la app lo enseñe: solo lo que se ve en una foto (ni sonidos ni archivos
# guardados otra vez igual). Lo usa paquete.py; va dentro del paquete como novedades.json, lo último primero:
#   [{"fecha": "2026-12-23", "cambios": [{"geo": "blockbench/…/pinsir.geo.json", "que": ["animaciones"]}]}]
# que: nuevo (no estaba) · modelo · animaciones (hay nuevas) · movimiento (las de antes, retocadas) · textura
import datetime, io, json, os, re
from PIL import Image
DIAS = 92            # los que se guardan, contando desde el último cambio
ORDEN = ['nuevo', 'modelo', 'animaciones', 'movimiento', 'textura']
A_MEDIAS = re.compile(r'wip|placeholder|test|_old', re.I)   # clips que Cobblemon aún no usa

def lee(b): return json.loads(b.decode('utf-8-sig'), strict=False)
def sin(x, fuera):
    if isinstance(x, dict): return {k: sin(v, fuera) for k, v in x.items() if k not in fuera}
    return [sin(v, fuera) for v in x] if isinstance(x, list) else x
def forma(b): return [sin(g, {'locators', 'description'}) for g in lee(b).get('minecraft:geometry', [])]
def clips(b): return {n: [c.get('bones'), c.get('particle_effects')] for n, c in lee(b).get('animations', {}).items() if not A_MEDIAS.search(n)}
def pixeles(b):
    i = Image.open(io.BytesIO(b)).convert('RGBA'); nada = Image.new('RGBA', i.size)
    return i.size, Image.composite(i, nada, i.getchannel('A').point(lambda a: 255 if a else 0)).tobytes()   # (lo transparente, del color que sea)
def imagenes(m):
    v = [m.get('tex'), *(m.get('texs') or []), *(m.get('texShiny') or [])]
    for c in m.get('capas') or []: v += [*(c.get('t') or []), *(c.get('s') or [])]
    return {p for p in v if p}
def de_clips(m): return m['anim'] if 'anim' in m else m['geo'].replace('.geo.json', '.animation.json')

def compara(antes, ahora):
    """`antes` y `ahora`: {ruta: bytes} de cada paquete."""
    viejos = lee(antes['indice.json'])['models']; geo = {m['geo']: m for m in viejos}; nombre = {m['name']: m for m in viejos}
    hecho = {}       # (macho y hembra comparten archivos)
    def distinto(que, a, b, f):
        x, y = antes.get(a), ahora.get(b)
        if x == y: return False
        if (que, a, b) not in hecho: hecho[que, a, b] = f(x, y)
        return hecho[que, a, b]
    def mira_clips(x, y):
        x, y = clips(x) if x else {}, clips(y) if y else {}
        return [q for q, si in (('animaciones', y.keys() - x.keys()), ('movimiento', any(y[n] != x[n] for n in y.keys() & x.keys()))) if si]
    cambios = []; ahora_hay = lee(ahora['indice.json'])['models']
    quedan = {m['geo'] for m in ahora_hay} | {m['name'] for m in ahora_hay}; idos = [m for m in viejos if m['geo'] not in quedan and m['name'] not in quedan]
    for m in ahora_hay:
        # lo que solo se ha movido de carpeta no es nuevo; ni lo que sustituye a otro de la suya (`xerneas_active` → `xerneas`)
        v = geo.get(m['geo']) or nombre.get(m['name']) or max((x for x in idos if os.path.dirname(x['geo']) == os.path.dirname(m['geo'])), key=lambda x: len(os.path.commonprefix([x['name'], m['name']])), default=None)
        if not v: cambios.append({'geo': m['geo'], 'que': ['nuevo']}); continue
        que = set(distinto('clips', de_clips(v), de_clips(m), mira_clips) or [])
        if distinto('forma', v['geo'], m['geo'], lambda x, y: forma(x) != forma(y)): que.add('modelo')
        # por el nombre del archivo: una textura cambiada, o una que antes no llevaba (los ojos que brillan)
        suyas = {p.rsplit('/', 1)[-1].lower(): p for p in imagenes(v)}
        for p in imagenes(m):
            a = suyas.get(p.rsplit('/', 1)[-1].lower()) or (p == m.get('tex') and v.get('tex'))   # (la principal, aunque se llame de otra forma)
            if not a or distinto('textura', a, p, lambda x, y: pixeles(x) != pixeles(y)): que.add('textura')
        if que: cambios.append({'geo': m['geo'], 'que': [q for q in ORDEN if q in que]})
    return cambios

def junta(lista, fecha, cambios):
    """La lista con lo de esa fecha. Dos paquetes del mismo día van juntos."""
    dias = {d['fecha']: {c['geo']: set(c['que']) for c in d['cambios']} for d in lista}
    for c in cambios: dias.setdefault(fecha, {}).setdefault(c['geo'], set()).update(c['que'])
    if not dias: return []
    tope = (datetime.date.fromisoformat(max(dias)) - datetime.timedelta(DIAS)).isoformat()
    return [{'fecha': f, 'cambios': [{'geo': g, 'que': [q for q in ORDEN if q in s]} for g, s in sorted(dias[f].items())]} for f in sorted(dias, reverse=True) if f >= tope]

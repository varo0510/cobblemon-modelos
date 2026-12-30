#   python prueba_novedades.py
import io, json
from PIL import Image
from novedades import compara, junta
def png(c, **k): b = io.BytesIO(); Image.new('RGBA', (2, 2), c).save(b, 'PNG', **k); return b.getvalue()
def paquete(ms, **otros):
    p = {'indice.json': json.dumps({'models': ms}).encode()}
    for m in ms:
        n = m['geo'][:-9]
        p[m['geo']] = json.dumps({'minecraft:geometry': [{'bones': [{'name': 'a', 'locators': {'x': 1}}]}]}).encode()
        p[n + '.animation.json'] = json.dumps({'animations': {'idle': {'bones': {'a': 1}, 'sound_effects': {'0': 'x'}}}}).encode()
        p[n + '.png'] = png((1, 2, 3, 255))
    p.update({k.replace('__', '.'): v for k, v in otros.items()}); return p
def m(n, **k): return {'name': n.split('/')[-1], 'geo': n + '.geo.json', 'tex': n + '.png', **k}
def anim(**c): return json.dumps({'animations': c}).encode()
def geo(b): return json.dumps({'minecraft:geometry': [{'bones': [b]}]}).encode()
def que(a, b): return {c['geo'][:-9]: c['que'] for c in compara(a, b)}
uno = paquete([m('a')])
assert que(uno, uno) == {}
assert que(uno, paquete([m('a'), m('b')])) == {'b': ['nuevo']}
assert que(uno, paquete([m('x/a')])) == {}, 'mudarse de carpeta no es novedad'
assert que(paquete([m('x/a_uno'), m('x/a_dos')]), paquete([m('x/a')])) == {}, 'ni cambiar de nombre'
assert que(paquete([m('x/a')]), paquete([m('x/a'), m('x/a_mega')])) == {'x/a_mega': ['nuevo']}
# lo que no se ve en una foto: sonidos, puntos de agarre, el mismo dibujo guardado de otra forma, un clip a medias
p = dict(uno); p['a.animation.json'] = anim(idle={'bones': {'a': 1}, 'sound_effects': {'0': 'otro'}}, cry_WIP={'bones': {}}); p['a.geo.json'] = geo({'name': 'a', 'locators': {}}); p['a.png'] = png((1, 2, 3, 255), compress_level=0)
assert p['a.png'] != uno['a.png'] and que(uno, p) == {}
p = dict(uno, **{'a.png': png((9, 9, 9, 0))}); q = dict(uno, **{'a.png': png((1, 1, 1, 0))}); assert que(p, q) == {}
# y lo que sí
assert que(uno, dict(uno, **{'a.animation.json': anim(idle={'bones': {'a': 1}}, walk={'bones': {}})})) == {'a': ['animaciones']}
assert que(uno, dict(uno, **{'a.animation.json': anim(idle={'bones': {'a': 2}})})) == {'a': ['movimiento']}
assert que(uno, dict(uno, **{'a.geo.json': geo({'name': 'b'}), 'a.png': png((1, 2, 4, 255))})) == {'a': ['modelo', 'textura']}
ojos = paquete([m('a', capas=[{'n': 'ojos', 't': ['a_ojos.png']}])]); ojos['a_ojos.png'] = png((1, 1, 1, 255)); assert que(uno, ojos) == {'a': ['textura']}
# la que no tenía clips, y macho y hembra con los mismos
assert que(paquete([m('a', anim='')]), uno) == {'a': ['animaciones']}
dos = paquete([m('a'), m('b', anim='a.animation.json')]); assert que(dos, dict(dos, **{'a.animation.json': anim(idle={'bones': {'a': 2}})})) == {'a': ['movimiento'], 'b': ['movimiento']}
# la lista: lo último primero, lo del mismo día junto, sin nada nuevo igual que estaba, y lo de hace más de tres meses fuera
l = junta([], '2026-12-01', [{'geo': 'a', 'que': ['textura']}]); assert junta(l, '2027-06-01', []) == l and junta([], 'x', []) == []
l = junta(l, '2026-12-01', [{'geo': 'a', 'que': ['modelo']}, {'geo': 'b', 'que': ['nuevo']}]); assert l == [{'fecha': '2026-12-01', 'cambios': [{'geo': 'a', 'que': ['modelo', 'textura']}, {'geo': 'b', 'que': ['nuevo']}]}]
l = junta(l, '2026-12-20', [{'geo': 'c', 'que': ['nuevo']}]); assert [d['fecha'] for d in l] == ['2026-12-20', '2026-12-01']
assert [d['fecha'] for d in junta(l, '2027-03-10', [{'geo': 'c', 'que': ['modelo']}])] == ['2027-03-10', '2026-12-20']
print('bien')

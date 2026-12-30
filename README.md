# Modelos de Cobblemon, en un solo archivo

Un zip con los modelos, texturas y animaciones de Pokémon de [Cobblemon](https://cobblemon.com), para que una app los baje de una vez en lugar de
pedir miles de archivos sueltos a su repositorio. Está en [la última publicación](../../releases/latest): `modelos.zip` y su ficha, `modelos.json`.

Cada día se mira si Cobblemon ha cambiado algo. Si es así, el paquete se rehace solo; se guardan los dos últimos.

**Los modelos son de [The Cobblemon Team](https://gitlab.com/cable-mc/cobblemon-assets)**, con licencia
[CC BY-NC 3.0](https://creativecommons.org/licenses/by-nc/3.0/) ([texto](LICENCIA-MODELOS.txt)): hay que citarlos y no se pueden usar con fines
comerciales. Van sin cambios. Este repositorio no es oficial ni está avalado por Cobblemon.

## Cómo se hace
```
python hazlo.py <clon de cobblemon-assets> <jar de Cobblemon> indice.json
python paquete.py <clon de cobblemon-assets> indice.json <versión del mod> salida [paquete anterior.zip]
```
Con el paquete anterior, dentro va también `novedades.json`: qué modelos, animaciones y texturas han cambiado cada día, los últimos tres meses.

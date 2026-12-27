# Instrucciones para una IA: elegir demonios y ponerlos en un juego web

Este repositorio tiene **100 demonios 3D listos para Three.js**, salidos de animales, con esqueleto, animaciones y una habilidad especial con partículas. No hace falta generar ni modelar nada: elige, copia y usa.

> **Hay más personajes en otro repositorio.** [`Enemigos-juveniles-`](https://github.com/narcimarquez-eng/Enemigos-juveniles-/tree/main/kit-web) tiene **100 enemigos realistas, 100 juveniles y 35 protagonistas** para el jugador, con el mismo formato y el mismo cargador. Ve allí si el juego necesita humanos, monstruos de dos piernas, enemigos de dibujos animados, enemigos que se pisan (plataformas) o un protagonista. Sus instrucciones: [`kit-web/AGENTS.md`](https://github.com/narcimarquez-eng/Enemigos-juveniles-/blob/main/kit-web/AGENTS.md).
>
> `catalogo.json` y `CATALOGO.md` ya listan **a los 335**: el campo `repositorio` (columna «Dónde») dice en cuál vive cada uno.

## 1. Qué hay

| Archivo | Para qué |
|---|---|
| `fotos/hoja_demonios.jpg` | Los 100 de un vistazo, con su `id` sin el prefijo: `lobo` es `demonio_lobo`. **Empieza por aquí** si puedes ver imágenes |
| `fotos/habilidades_demonios.jpg` | La habilidad especial de cada uno en pleno efecto |
| `fotos/<id>.jpg` | Foto de cada demonio |
| `CATALOGO.md`, `catalogo.json` | Ficha de los 335 personajes de los dos repositorios: medidas, stats, animaciones, archivos, habilidad y dónde está |
| `glb/<id>_LOD1.glb` | Modelo Medio, para verlo de cerca |
| `glb/<id>_LOD2.glb` | Modelo Móvil, para lejos o teléfonos |
| `glb/<id>_clasico_LOD1.glb` y `_LOD2.glb`, `fotos/<id>_clasico.jpg` | Diseño anterior, más ligero, de los que llevan `clasico` en su ficha |
| `enemigos.js`, `efectos.js` | Cargador y partículas |
| `galeria.html`, `index.html` | Galería 3D y ejemplo completo que funciona |

## 2. Cómo elegir

Mira primero la hoja de fotos y confirma los datos en `catalogo.json`.

1. **Con quién combinan.** Los demonios casan con los `realista` del otro repositorio (comparten escala de stats) y no con los `juvenil`. `animal` dice de cuál sale cada uno, por si el juego tiene ese animal en versión normal.
2. **Encaje con el mundo**: `elemento` (fuego, hielo, sombra, veneno, tormenta...), bioma y tono.
3. **Papeles distintos**: 3 o 4 comunes, 1 a distancia, 1 rápido, 1 tanque, 1 o 2 minijefes y 1 jefe. Rangos de menor a mayor: `Comun`, `Elite`, `Mini-Boss` y `Raid Boss`. Usa `comportamiento`, `stats` y `medidasM`.
4. **Siluetas distintas**: mezcla cuadrúpedos, aves, reptiles y tamaños. Los que llevan `vuela: true` van siempre por el aire.
5. **Habilidades distintas**: compara `habilidad.capas` y `alcanceVisualM`.
6. **Un solo acabado**: los que llevan `blender: true` son los nuevos, con pelo, plumas, cuernos y texturas mucho más trabajados. Si mezclas nuevos y clásicos en un mismo juego, se nota. El anterior se pide con `catalog.load('demonio_lobo', { version: 'clasico' })`.
7. **Peso**: cada demonio descarga sus dos GLB (`archivos.kb`). Para la primera pantalla, mejor entre 6 y 10.

Explica a la persona qué has elegido y por qué.

## 3. Cómo usarlos

Copia al juego `enemigos.js`, `efectos.js`, `catalogo.json` y, de `glb/`, solo los archivos de los elegidos. Mantén esa estructura: el cargador busca `catalogo.json` y `glb/` junto a él.

Necesita Three.js (probado con 0.180) y que `three` y `three/addons/` se puedan importar. Con Vite o similar basta `npm i three`; pon los archivos en `public/` o sirve la carpeta tal cual. Sin herramientas, usa el `importmap` de `index.html`. Siempre a través de un servidor web, nunca abriendo el HTML con doble clic.

```js
import { loadCatalog } from './enemigos.js';

const catalog = await loadCatalog();            // o loadCatalog('/ruta/catalogo.json')
const kind = await catalog.load('demonio_lobo');     // se descarga una sola vez

const e = kind.spawn();                         // tantas copias como quieras
e.root.position.set(3, 0, -2);
scene.add(e.root);
e.play('Walk');

// En cada fotograma, SIEMPRE, para cada enemigo:
e.update(dt, camera);                           // dt en segundos

// Al eliminarlo:
e.dispose();
```

Los modelos miran hacia **+Z**, con los pies en `y = 0` y medidas en metros. Mueve y gira `e.root`; no toques lo que hay dentro. Para que mire al jugador: `e.root.rotation.y = Math.atan2(dx, dz)`.

Las escenas necesitan luz: al menos una `DirectionalLight` y un entorno (`RoomEnvironment` sirve). Sin entorno, las armaduras metálicas se ven negras.

### Personajes de los dos repositorios en el mismo juego

Con el `catalogo.json` de cualquiera de los dos, `catalog.load(id)` ya descarga cada personaje de donde esté, por internet. Para que el juego lleve sus propios archivos (recomendado al publicarlo), copia los GLB elegidos de ambos repositorios a una sola carpeta `glb/` y carga el catálogo así:

```js
const catalog = await loadCatalog(undefined, { local: true });   // busca todos en glb/, junto a catalogo.json
```

### Animaciones

| Nombre | Uso | Cómo |
|---|---|---|
| `Idle`, `Walk`, `Run` | Reposo, paso y carrera (`velocidadMs` en la ficha) | en bucle: `e.play('Run')` |
| `Attack` | Ataque básico | `e.play('Attack', { once: true, then: 'Idle' })` |
| `Hit` | Recibe daño | `once`, `then: 'Idle'` |
| `Death` | Muere | `{ once: true }`, sin `then`: se queda en el suelo |
| `SpecialSkill` | Habilidad con partículas | `once`, `then: 'Idle'` |

`e.duration` da los segundos de la animación actual.

## 4. Partículas de las habilidades

**Las partículas no están dentro del GLB**, porque el formato no las admite. Las dibuja `efectos.js` con los datos de `habilidad.capas`, y el cargador las lanza solo:

```js
e.onHit = (enemy) => { /* momento del impacto: aplica aquí el daño */ };
e.play('SpecialSkill', { once: true, then: 'Idle' });   // movimiento + partículas sincronizados
```

No escribas otro sistema de partículas para esto ni uses `SpecialSkill` sin efectos: el gesto solo no se entiende. El impacto ocurre al 42 % de la habilidad. `alcanceVisualM` es hasta dónde llega el efecto: úsalo como radio de daño.

Si falta rendimiento:

```js
import { settings } from './enemigos.js';
settings.maxEffects = 6;    // efectos a la vez en toda la escena (12 de serie)
settings.effects = false;   // sin partículas
```

### Crear o cambiar un efecto

Un efecto es una lista de capas. Cada capa: `k` tipo, `t` [inicio, fin] entre 0 y 1, `c` y `c2` colores, `r` alcance en metros, `h` altura, `w` anchura o grosor, `n` cantidad.

| `k` | Qué dibuja | Extras |
|---|---|---|
| `ring` | Ondas que se abren por el suelo | |
| `disc` | Dibujo en el suelo | `art`: `rune`, `pool` o `crack`; `h` lo adelanta delante del enemigo |
| `jet` | Chorro de partículas desde la boca | |
| `burst` | Explosión de partículas | |
| `rain` | Objetos que caen del cielo | `shape`; `lay: 'fan'` los lleva delante |
| `spikes` | Púas que brotan del suelo | `shape`; `lay`: `line`, `circle` o `fan` |
| `orbit` | Objetos que giran y salen disparados | `shape`; `lay: 'line'` los lanza en abanico |
| `vortex` | Remolino | `r` lo desplaza hacia delante |
| `beam` | Rayo continuo hacia delante | |
| `bolt` | Relámpagos | `lay`: `line` o `circle` caen del cielo; sin él, arcos desde el cuerpo |
| `dome` | Cúpula | |
| `wave` | Ondas de sonido o aire hacia delante | |

`shape`: `rock`, `ice`, `root`, `bone`, `leaf`, `bubble`, `gem`, `feather`, `arrow`.

```js
// Cambiar la habilidad de un enemigo antes de cargarlo
catalog.get('demonio_lobo').habilidad.capas = [
  { k: 'disc', t: [0.06, 1], c: '#ff8a2a', r: 2.6, art: 'rune' },
  { k: 'ring', t: [0.41, 0.8], c: '#ffb03a', c2: '#ff3a0a', r: 4, n: 3, w: 0.6 },
  { k: 'burst', t: [0.42, 0.92], c: '#ffd24a', c2: '#ff4a1c', r: 3, h: 1.6, n: 160 },
];
```

Pon el golpe fuerte a partir de `t = 0.42`, no pases de 5 capas y mantén `n` por debajo de 400 en partículas y de 30 en objetos. Para usar un efecto suelto (trampas, hechizos del jugador), mira la cabecera de `efectos.js`.

## 5. Cuidado con esto

- Las stats usan números de RPG (miles de puntos de vida). Ajústalas al juego: no se han equilibrado jugando.
- Las partículas brillan sumando luz: sobre fondos muy claros casi no se ven. Mejor escenarios medios u oscuros.
- No clones `kind.files` ni `e.root` a mano: usa `spawn()`, que duplica bien el esqueleto.
- No cargues todos a la vez.
- Los demonios parten de los animales de animaJS (MIT): si los usas, incluye `LICENCIA-animaJS.txt` en los créditos del juego.

## 6. Antes de dar el trabajo por hecho

1. Abre el juego en un navegador y mira que no haya errores en la consola.
2. Comprueba cada demonio elegido caminando, atacando, usando `SpecialSkill` (con partículas) y muriendo.
3. Mide los FPS con el máximo de enemigos que pueda haber en pantalla.

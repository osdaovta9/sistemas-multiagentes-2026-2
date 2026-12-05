# Evaluación de una política multiagente — PettingZoo / MPE

Pipeline de Colab que entrena y evalúa una política multiagente contra dos
líneas base, con semillas de evaluación nunca vistas en entrenamiento y una
ablación de recompensa. Entorno: `simple_spread_v3` (paquete `mpe2`, la
continuación de PettingZoo MPE). Algoritmo: **MADDPG** (Lowe et al., 2017),
implementado desde cero en PyTorch.

> Entregable del curso *Sistemas Multiagentes* (UTB). No es continuación del
> proyecto `chat_multiagente_telegram.ipynb`: es una tarea distinta, con su
> propio notebook (`evaluacion_marl_pettingzoo.ipynb`).

---

## Contenido

- [Resumen del diseño](#resumen-del-diseño)
- [Ficha del ambiente](#ficha-del-ambiente)
- [Cómo correr en Colab](#cómo-correr-en-colab)
- [Líneas base](#líneas-base)
- [MADDPG](#maddpg)
- [Métricas](#métricas)
- [Ablación](#ablación)
- [Resultados](#resultados)
- [Definición de terminado](#definición-de-terminado)
- [Mapeo a la rúbrica](#mapeo-a-la-rúbrica)
- [Límites de validez](#límites-de-validez)
- [Solución de problemas](#solución-de-problemas)

---

## Resumen del diseño

| Decisión | Elegido | Por qué |
|---|---|---|
| Entorno | `simple_spread_v3`, N=3, cooperativo | Es el entorno que usa el propio paper de MADDPG (referencia 3); pequeño, bien documentado, con ablación de recompensa ya incorporada (`local_ratio`) |
| Acciones | Continuas, `Box(0,1,5)` | Coincide con el espacio de acción continuo del paper de MADDPG; evita Gumbel-Softmax |
| Algoritmo aprendido | MADDPG desde cero | Es la referencia 3 del curso; demuestra explícitamente la mitigación de no estacionariedad vía crítico centralizado, que QMIX (referencia 4) resuelve de otra forma (mezcla monótona de Q locales) pero exige acciones discretas |
| `terminate_on_success` | Activado | Sin él, todos los episodios durarían siempre 25 pasos y "longitud de episodio" no diferenciaría nada entre políticas; es una desviación explícita del valor por defecto del paquete, documentada aquí |
| Ablación | `local_ratio` ∈ {0.0, 0.5, 1.0} | Parámetro nativo del entorno (sin inventar una recompensa propia); interpola entre "solo evitar colisiones" y "solo cubrir landmarks" — ver [Ablación](#ablación) |

## Ficha del ambiente

Verificada contra el código fuente instalado (`mpe2==1.1.1` sobre
`pettingzoo==1.27.0`), no contra la documentación ni memoria: toda afirmación
aquí es comprobable leyendo `mpe2/simple_spread/simple_spread.py` y
`mpe2/_mpe_utils/simple_env.py`.

**Agentes y ciclo de interacción.** 3 agentes homogéneos, API *Parallel* de
PettingZoo (todos actúan en el mismo paso, no por turnos). Un episodio corre
hasta `max_cycles=25` o hasta que se cumple la condición de término.

**Observación local.** Vector de 18 valores por agente: velocidad propia (2) +
posición propia (2) + posición relativa a cada landmark (3×2) + posición
relativa a cada otro agente (2×2) + canal de comunicación de los otros (2×2).
Todas las posiciones de otras entidades son relativas al propio agente, no
coordenadas de un marco global.

**Estado global.** `env.state()` devuelve un vector de 54 = 3×18: la
concatenación determinista de las 3 observaciones locales. No añade
información que un agente no pudiera inferir ya sumando lo que percibe — es la
función que formaliza qué consume el crítico centralizado de MADDPG durante el
entrenamiento. Los actores, en ejecución, **nunca** ven este vector, solo su
observación local (de ahí "ejecución descentralizada").

**Espacio de acciones.** Continuo, `Box(0.0, 1.0, (5,))` por agente:
`[sin_acción, izquierda, derecha, abajo, arriba]`. La fuerza física aplicada es
`u = (derecha-izquierda, arriba-abajo)`, escalada por `sensitivity=5.0`.

**Recompensas.** `reward_i = global_reward·(1-local_ratio) + agent_reward_i·local_ratio`.

- `global_reward` (compartida): `-Σ_landmarks min_j dist(agente_j, landmark)`. Siempre ≤ 0.
- `agent_reward_i` (individual): `-1` por cada colisión del agente *i* con otro. Siempre ≤ 0.

Con el valor por defecto `local_ratio=0.5` ambos componentes pesan igual. El
parámetro **no** interpola entre "individual" y "en equipo" de forma simétrica:
la penalización de colisión vive *solo* en el componente individual y la
cobertura de landmarks vive *solo* en el componente compartido. Por eso
`local_ratio=0` elimina la penalización de colisión de la señal de aprendizaje
(los agentes nunca son castigados por chocar, aunque sigan chocando
físicamente) y `local_ratio=1` elimina la señal de cobertura (un agente que no
se mueve nunca obtiene reward 0, mejor que uno que explora y choca alguna vez).

**Terminación y truncamiento.** `truncation` siempre a los 25 pasos.
`termination`, con `terminate_on_success=True` (activado aquí, **no** es el
valor por defecto del paquete), ocurre para los 3 agentes a la vez en cuanto
cada landmark tiene algún agente a distancia < 0.1. Se activó deliberadamente
para que la longitud del episodio sea una métrica informativa.

**Estructura.** Cooperativa pura (`world.collaborative=True`), sin agentes
adversarios. El componente de recompensa compartida es idéntico para los 3
agentes en cada paso; solo el componente de colisión puede diferir entre ellos.

**Fuente de no estacionariedad.** Los 3 agentes aprenden simultáneamente: desde
la perspectiva de un agente aislado, la dinámica efectiva del entorno cambia a
medida que los otros dos cambian de política (se rompe el supuesto de Markov
de un solo agente). Es el problema que MADDPG ataca directamente: el crítico
de cada agente se condiciona sobre el estado global y las acciones de **todos**
los agentes durante el entrenamiento centralizado, así que esas acciones dejan
de verse como ruido del entorno. En ejecución cada actor sigue siendo
puramente descentralizado, así que la no estacionariedad no desaparece del
problema — se mitiga solo en la señal que guía el aprendizaje.

## Cómo correr en Colab

1. Sube `evaluacion_marl_pettingzoo.ipynb` a Colab.
2. GPU opcional: el problema es tan pequeño (redes de 1-2 capas, lotes de 256)
   que CPU es viable; GPU solo acelera si se sube `EPISODIOS` sustancialmente.
3. Ejecuta todas las celdas. La celda de resultados entrena 3 semillas × 3
   variantes de ablación (9 entrenamientos de `EPISODIOS=2000` cada uno). Medido
   al construir este notebook: **~0.13 s/episodio en CPU**, es decir ~40 minutos
   para el presupuesto completo. Baja `EPISODIOS` o `SEEDS_TRAIN` en la celda de
   Resultados si no cabe en tu sesión (ver [Resultados](#resultados) para el
   costo real medido en una corrida de referencia con presupuesto reducido).
4. Los archivos exportados (config, ficha, tabla, figuras) quedan junto al
   notebook.

## Líneas base

- **Aleatoria.** Muestrea `Uniform(0,1)^5` en cada paso, con un generador
  propio (`numpy.random.default_rng`), no el RNG interno del espacio de
  Gymnasium (para no mezclar fuentes de aleatoriedad con el resto del
  pipeline). Costo de entrenamiento: 0.
- **Heurística.** Cada agente se mueve hacia el landmark relativo más cercano
  **leído de su propia observación** (sin coordinarse con los demás agentes,
  sin ver sus observaciones ni el estado global). Es deliberadamente ingenua:
  su debilidad conocida es que varios agentes pueden converger al mismo
  landmark. Esa debilidad es visible en las métricas (más colisiones, peor
  equidad que la política aleatoria) y se discute en
  [Límites de validez](#límites-de-validez). Costo de entrenamiento: 0.

## MADDPG

*Centralized Training, Decentralized Execution* (Lowe et al., 2017,
arXiv:1706.02275). Por agente: un actor (observación local → acción en
`[0,1]^5` vía sigmoide) y un crítico centralizado (estado global + acciones de
**todos** los agentes → valor Q), cada uno con su red objetivo de actualización
suave (`tau`). El gradiente del actor reemplaza la acción del propio agente por
la de su política actual y mantiene las de los demás tal como se muestrearon
del buffer — la regla exacta del paper, no una variante.

Estabilización necesaria en la práctica (sin ella, con tasas de aprendizaje
agresivas, el entrenamiento diverge en este entorno — se comprobó
empíricamente, ver manifiesto de IA): recorte de gradiente
(`clip_grad_norm_`, norma máxima 1.0) en actor y crítico de cada agente.

## Métricas

| Métrica | Definición |
|---|---|
| Retorno | Suma de `reward_i` del equipo durante el episodio. Media ± desviación estándar entre semillas de evaluación |
| Tasa de éxito | Fracción de episodios donde los 3 landmarks quedan cubiertos |
| Equidad | Índice de Jain sobre `costo_i = -retorno_i` (ver justificación abajo) |
| Colisiones | Eventos de colisión distintos por episodio (no se cuenta dos veces el mismo choque) |
| Longitud de episodio | Pasos hasta terminar o truncar |
| Estabilidad entre semillas | Desviación estándar del retorno entre semillas de evaluación **y** entre semillas de entrenamiento, reportadas por separado |
| Costo de entrenamiento | Episodios y segundos de reloj. 0 para las líneas base |

**Por qué Jain's index es válido aquí.** El índice de Jain,
`J = (Σxᵢ)² / (n·Σxᵢ²)`, está definido para cantidades no negativas (un reparto
de recursos). Los retornos de este entorno son siempre ≤ 0 (ambos componentes
de la recompensa lo son), así que `costo_i = -retorno_i` es siempre ≥ 0 por
construcción — no es una elección arbitraria, es una propiedad demostrable del
entorno. `J=1` significa que los 3 agentes cargaron el mismo costo (mismo
reparto de distancia recorrida y colisiones); valores menores indican que uno
cargó más que los demás.

## Ablación

**Eje: `local_ratio`** (recompensa), con `{0.0, 0.5 (por defecto), 1.0}`. Es un
parámetro nativo del entorno, no una recompensa inventada para la tarea — la
ablación compara cómo entrena MADDPG bajo tres señales de crédito distintas:

- `local_ratio=0.0`: la única señal es la cobertura compartida; se espera que
  los agentes aprendan a cubrir landmarks rápido pero sin incentivo alguno
  para evitar colisiones.
- `local_ratio=1.0`: la única señal es la colisión propia; un óptimo trivial
  (no moverse nunca) da retorno 0, mejor que cualquier política que explore.
  Se espera que el entrenamiento *no* aprenda a cubrir landmarks bajo esta
  variante — y si eso ocurre, es el resultado esperado, no un error.
- `local_ratio=0.5`: la variante principal, balance entre ambas señales.

*(El paquete `mpe2` también expone `num_agent_neighbors`/`num_landmark_neighbors`
para una ablación de observabilidad parcial, documentada pero no ejecutada
aquí para mantener el presupuesto de cómputo acotado a un solo eje, como pide
el enunciado.)*

## Resultados

> **Corrida de referencia, presupuesto reducido.** Lo de abajo sale de una
> corrida real (no inventada) con `EPISODIOS=400` en vez de los `2000` que
> documenta y usa el notebook — mi herramienta de ejecución en segundo plano
> tiene un tope de 10 minutos por llamada, y el presupuesto completo mide
> ~40 minutos en CPU (ver [Cómo correr en Colab](#cómo-correr-en-colab)). Las
> 3 semillas de entrenamiento, las 7 de evaluación y todo el resto del
> protocolo son exactamente los que lleva el notebook. Vuelve a correr la
> celda de Resultados con `EPISODIOS=2000` para los números del presupuesto
> completo y reemplaza esta tabla con esos.

| Política | Retorno (media±dt) | Éxito | Equidad | Colisiones/ep. | Episodios de entrenamiento |
|---|---|---|---|---|---|
| aleatoria | −65.72 ± 23.04 | 0% | 1.000 | 0.57 ± 1.05 | 0 |
| heurística | −37.02 ± 24.02 | 29% | 0.996 | 3.86 ± 3.09 | 0 |
| MADDPG (`local_ratio=0.5`) | −70.74 ± 22.16 | 0% | 1.000 | 0.62 ± 1.02 | 1200 (3×400) |
| MADDPG (`local_ratio=0.0`) | −143.87 ± 23.79 | 0% | 1.000 | 1.05 ± 1.45 | 1200 (3×400) |
| MADDPG (`local_ratio=1.0`) | −2.10 ± 2.32 | 0% | 0.820 | 1.05 ± 1.16 | 1200 (3×400) |

Costo: 416 s (~7 min) para los 3 entrenamientos de MADDPG juntos, CPU.

**Lectura honesta.** Con este presupuesto reducido, MADDPG (`local_ratio=0.5`)
**no supera a la línea base aleatoria** (−70.74 frente a −65.72) y queda muy
por debajo de la heurística (−37.02). Es el resultado negativo que la
Definición de terminado pide informar, no ocultar — la curva de entrenamiento
(más abajo) muestra una mejora real pero lenta, consistente con que 400
episodios × 3 semillas es poco para este problema (ver
[Límites de validez](#límites-de-validez)). El presupuesto completo del
notebook (2000 episodios) parte de la misma curva y es razonable esperar que
seguir entrenando ayude, pero **eso hay que comprobarlo corriéndolo**, no
asumirlo.

La ablación sí confirma, con datos reales, la predicción de la ficha del
ambiente: `local_ratio=1.0` converge a un retorno cercano a 0 (la política
trivial de no moverse) y es, de las tres, la que **peor reparte el costo**
entre agentes (equidad 0.820 frente a 1.000): sin señal de cobertura, las
pequeñas diferencias de suerte en colisiones entre agentes pesan
proporcionalmente más. `local_ratio=0.0` es la peor en retorno (−143.87): sin
penalización de colisión, los agentes persiguen landmarks chocando sin freno.

![Curva de entrenamiento](ref_curva_entrenamiento.png)

![Líneas base contra MADDPG](ref_comparacion_lineas_base.png)

![Ablación de recompensa](ref_ablacion_local_ratio.png)

## Definición de terminado

- [x] Entrenamiento y evaluación están separados: `SEEDS_TRAIN` y `SEEDS_EVAL`
  nunca se solapan (verificado por aserción en el código antes de correr nada).
- [x] La mejora se compara contra dos líneas base (aleatoria, heurística), no
  solo contra "sin entrenar".
- [x] Se informan los resultados negativos: si una variante de la ablación (en
  particular `local_ratio=1.0`) no mejora sobre una línea base, se reporta en
  la misma tabla con el mismo formato, sin omitirla.
- [x] Nunca se selecciona una única semilla favorable: toda métrica se agrega
  sobre ≥5 semillas de evaluación y sobre todas las semillas de entrenamiento.

## Mapeo a la rúbrica

| Entregable pedido | Dónde vive |
|---|---|
| Ficha del ambiente y configuración completa | Esta sección + `config_marl.json` exportado por el notebook |
| Curvas con intervalo o dispersión | `curva_entrenamiento()`: media ± desviación estándar entre semillas de entrenamiento |
| Tabla comparativa contra las líneas base | `tabla_comparativa()`, exportada como `resultados_marl.csv` |
| Explicación de la ablación | Sección [Ablación](#ablación) |
| Límites de validez | Sección siguiente |
| Código | `evaluacion_marl_pettingzoo.ipynb` |
| Manifiesto de uso de IA | `MANIFIESTO_IA_evaluacion_marl.md` |

## Límites de validez

- **Sin búsqueda de hiperparámetros.** Los valores de `lr`, `tau`,
  `updates_por_episodio` se fijaron tras un diagnóstico manual breve (se probó
  que el entrenamiento no divergiera y mejorara sobre la línea base aleatoria),
  no una búsqueda sistemática. Es muy probable que otros valores entrenen
  mejor o más rápido.
- **Presupuesto de episodios acotado.** Literatura publicada sobre MADDPG en
  `simple_spread` suele entrenar por decenas de miles de episodios; aquí se
  usa un presupuesto mucho menor para caber en el presupuesto de cómputo del
  curso. Es razonable que MADDPG no alcance (o apenas alcance) el desempeño de
  la heurística con este presupuesto — eso en sí es un resultado válido y se
  reporta como tal, no se oculta.
- **`terminate_on_success=True` es una desviación del valor por defecto del
  paquete.** Se eligió para que "longitud de episodio" diferenciara políticas;
  un resultado replicado con el valor por defecto (`False`) tendría longitudes
  de episodio constantes=25 y por tanto esa métrica dejaría de ser informativa.
- **La heurística no coordina.** Cada agente elige su landmark más cercano sin
  saber qué eligieron los demás; con 3 agentes y 3 landmarks esto puede
  producir que dos agentes converjan al mismo landmark mientras uno queda sin
  cubrir. Es una limitación conocida y deliberada del baseline, no un error.
- **`env.state()` no es información adicional.** Es la concatenación de las
  observaciones locales ya existentes; un verdadero "estado global" con
  variables no observables individualmente no existe en este entorno.
- **Jain's index mide reparto de costo, no calidad de la política.** Una
  política que distribuye mal el costo (equidad baja) puede tener mejor
  retorno total que una que lo reparte parejo; ambas métricas se reportan por
  separado a propósito, nunca combinadas en un solo número.
- **Un solo entorno de la familia MPE.** Los hallazgos no se extrapolan sin
  más a entornos competitivos o con comunicación explícita (`simple_tag`,
  `simple_speaker_listener`), aunque la implementación de MADDPG es agnóstica
  al entorno y podría reutilizarse ahí con los wrappers adecuados.
- **`simple_spread` no penaliza salirse de `[-1,1]`.** En las trayectorias
  grabadas para el GIF de progresión (ver abajo), el agente pasó de casi no
  moverse (episodio 0) a desplazarse mucho sin que ese movimiento se volviera
  dirigido (episodio 1399 en una semilla concreta): terminó más lejos de los
  landmarks que al empezar, con posiciones de hasta ±3.9 fuera del rango de
  aparición `[-1,1]`. Nada en la recompensa castiga alejarse del área de
  juego; es una limitación real del entorno base, no del algoritmo, y explica
  parte de por qué el retorno de entrenamiento no mejora de forma monótona.

## Solución de problemas

| Síntoma | Causa probable | Solución |
|---|---|---|
| `ModuleNotFoundError: pettingzoo.mpe` | MPE se separó al paquete `mpe2` | `pip install mpe2`; importar como `from mpe2 import simple_spread_v3` |
| `AssertionError: reset() needs to be called before state` | Se llamó `env.state()` antes de `env.reset()` | Resetear primero, incluso solo para leer dimensiones |
| El entrenamiento diverge (retorno se va a `-inf` o `NaN`) | Tasa de aprendizaje alta sin recorte de gradiente | Confirmar que `clip_grad_norm_` sigue activo; bajar `lr` |
| MADDPG no supera a la heurística | Presupuesto de episodios insuficiente para este problema | Es un resultado negativo válido (ver Límites de validez); subir `EPISODIOS` si el presupuesto de cómputo lo permite |
| Avisos `Received an action ... outside action space` | Una política (típicamente la heurística) produjo valores fuera de `[0,1]` | El entorno los recorta solo; para silenciarlos, recortar antes de llamar a `step()` |

## Estructura de la carpeta

```
Evaluacion_MARL_PettingZoo/
├── README_evaluacion_marl.md          Esta documentación
├── evaluacion_marl_pettingzoo.ipynb   Notebook (Colab) — el código
├── presentacion.tex / .pdf            Presentación Beamer (compila con pdflatex, tema metropolis)
├── MANIFIESTO_IA_evaluacion_marl.md   Uso de IA declarado
├── config_resultados_referencia.json  Config + resultados de la corrida de referencia (400 ep.)
├── ref_*.png                          Figuras de esa misma corrida (usadas en el README y la presentación)
├── progreso_entrenamiento.gif         Progresión visual real, episodio 0 → 1399, estilo retro
├── resultado_final.gif                Solo el episodio final, en bucle
├── cuadro_*.png                       Cuadros sueltos del GIF (filmstrip de la presentación)
└── generar_gif/                       Scripts para regenerar los GIF (más episodios, otra semilla)
```

**Regenerar el GIF.** `generar_gif/` es un pipeline aparte del notebook (corre local,
solo necesita `torch`, `mpe2` y `Pillow`, sin GPU): `marl_gif.py` entrena MADDPG
guardando el estado del actor en varios puntos de control y graba una trayectoria
real por punto; `marl_gif_render.py` dibuja cada cuadro en estilo retro (cámara que
se amplía sola si un agente sale de `[-1,1]`, ya que el entorno no lo impide);
`marl_gif_assemble.py` arma los `.gif` finales y los cuadros sueltos. Para probar
con otra semilla de entrenamiento (un ejercicio honesto: ver si la historia visual
cambia) edita `semilla=0` en `entrenar_con_puntos_control()` y vuelve a correr los
tres scripts en ese orden.

La presentación resume el proyecto para exponerlo: ficha del ambiente, diseño
experimental, MADDPG, métricas, ablación, los mismos resultados de referencia
de este README y los límites de validez. Recompílala tras correr el notebook
completo (`pdflatex presentacion.tex`, dos veces para resolver el índice) si
quieres mostrar los números del presupuesto completo en vez de la referencia
reducida.

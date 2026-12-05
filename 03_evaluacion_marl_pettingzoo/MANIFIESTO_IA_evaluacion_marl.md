# Manifiesto de uso de IA — Evaluación MARL con PettingZoo

Plantilla con los campos exigidos por la tarea: herramienta, propósito, qué se
aceptó, qué se rechazó y cómo se verificó. Las dos primeras filas las documento
yo (lo que efectivamente hice); **las de aceptación, rechazo y verificación del
estudiante van en primera persona del estudiante y debe completarlas usted
antes de entregar** — declarar una verificación que no se hizo es, en sí mismo,
una violación de este manifiesto.

## Herramienta

Claude Code (Anthropic), modelo de la familia Claude Sonnet 5, con acceso a
ejecución de código (Bash/Python) en un entorno local con `torch`, `mpe2` y
`pettingzoo` instalados.

## Propósito

Co-desarrollar el pipeline de evaluación de una política multiagente sobre
`simple_spread_v3` (paquete `mpe2`): ficha del ambiente, líneas base (aleatoria,
heurística), implementación de MADDPG desde cero, arnés de evaluación con
semillas no vistas, una ablación de recompensa (`local_ratio`), gráficas y
exportación de resultados. También la presentación en LaTeX/Beamer
(`presentacion.tex`) que resume el proyecto para exponerlo.

## Qué se aceptó

*(completar: qué partes del código, la ficha del ambiente o el análisis usó tal
cual, y por qué le parecieron correctas).*

## Qué se rechazó o modificó

*(completar: qué cambió — hiperparámetros, estructura del notebook, texto del
README — y por qué).*

## Cómo se verificó

Lo que yo (la herramienta) verifiqué antes de entregar el pipeline, de forma
reproducible:

- Inspeccioné el código fuente instalado de `mpe2==1.1.1` (no la documentación
  ni la memoria del modelo) para confirmar formas de observación/acción,
  cómo se combina `local_ratio` en la recompensa, semántica de
  `terminate_on_success`, y los campos que devuelve `benchmark_data()`.
- Ejecuté el entorno real (no una versión simulada) con `reset(seed=...)` dos
  veces con la misma semilla y una vez con otra, confirmando que la
  inicialización es reproducible por semilla y distinta entre semillas.
- Ejecuté un episodio con una política dirigida a mano (ir hacia el landmark)
  bajo `terminate_on_success=True` y confirmé que termina correctamente para
  todos los agentes a la vez al cubrir el landmark.
- Entrené MADDPG de verdad (no simulado) durante varios miles de episodios en
  CPU, confirmando ausencia de NaN/Inf y una mejora medible del retorno sobre
  la línea base aleatoria tras el entrenamiento completo.
- Probé el arnés de evaluación (agregación sobre semillas, tabla comparativa)
  y las funciones de graficación con datos reales y sintéticos, revisando las
  figuras generadas.
- Confirmé por aserción en el propio código que las semillas de evaluación y
  las de entrenamiento nunca se solapan, y que se reportan al menos 5 semillas
  de evaluación.
- Encontré y corregí un solapamiento real durante la construcción: la primera
  versión derivaba las semillas de *rollout* de entrenamiento como
  `seed_train*100_000+ep`, lo que para `seed_train=0` generaba exactamente las
  semillas 1000-1006 — las mismas que `SEEDS_EVAL`. La corrección
  (`BASE_SEMILLA_TRAIN=10_000_000` como desplazamiento) y una aserción nueva
  que lo garantiza por construcción, no por coincidencia, quedaron en el
  código antes de entregarlo.

*(el estudiante completa aquí qué verificó por su cuenta: que corrió el
notebook de principio a fin en su propio Colab, que revisó el código de
`MADDPG.actualizar()` y entiende la ecuación que implementa, que los números
de la tabla final coinciden con lo que vio correr, etc. — en primera persona,
solo lo que de verdad hizo).*

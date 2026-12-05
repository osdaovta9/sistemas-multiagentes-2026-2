# 06 · Guion de exposición — Integración SMA ↔ Tesis (versión 2)

**Presentación:** `05_presentacion.pptx` (10 diapositivas, generada por `05_presentacion.py`).
**Demo:** `04_demo_sma_tesis.ipynb` → `04_resultados_demo.json`, `04_resultados_demo.txt` y figuras `04_fig_*.png`.
**Duración objetivo:** 14 min (11 min de diapositivas + 3 min de demo en vivo), con margen de ±1 min. Preguntas aparte.
**Fuente de contenido y terminología:** `03_propuesta_integracion.md` v2 (glosario canónico §6), `02_contexto_tesis.md`, `01_resumen_sma.md`.

> **Advertencia obligatoria (03 §6):** el demo usa **escenas sintéticas procedurales** y **anotadores y revisor simulados**. La aumentación es la de la tesis, con constantes ilustrativas sin calibrar. El modelo es un **clasificador MC-Dropout simplificado**, no WA-YOLO/YSOOB, y no reporta mAP real. Demuestra la **lógica de coordinación para producir los tres productos**, no su desempeño final.

**Regla de cifras:** las cifras del demo salen de la diapositiva 8–9 (que se llena desde el JSON) o de **`04_resultados_demo.txt`**. La tabla de abajo copia esa ejecución. Si se vuelve a ejecutar el notebook, regenera la presentación (`python 05_presentacion.py`) y actualiza esta tabla.

### Cifras clave del demo (ejecución local, 10 semillas, κ = 0,0032; media ± std)

| Métrica | `Monolitico` | `RevisionTotal` | `SMA` |
|---|---|---|---|
| `ruido_etiquetas` | 0,145 ± 0,017 | 0,026 ± 0,007 | **0,010 ± 0,004** |
| `carga_revisor` (ítems) | 0 | 623 ± 8 | 272 ± 13 |
| `muestras_invalidas_aceptadas` | 21,0 ± 4,2 | 0,2 ± 0,4 | **0** |
| `cobertura_ntu` | 0,953 | 0,873 | **0,988** |
| `exactitud_alta_turbidez` | 0,839 ± 0,038 | 0,890 ± 0,025 | **0,918 ± 0,014** |
| `ece_alta_turbidez` | 0,153 ± 0,034 | 0,135 ± 0,022 | **0,101 ± 0,023** |

- **Veredicto de la hipótesis refutable (diapositiva 8): se sostiene (5/5 criterios)**, con IC 95 % pareado según `04_resultados_demo.txt`. Verificación de modelos: **12/12** pruebas OK.
- **Matices que hay que decir antes de que los pregunten:**
  1. **`RevisionTotal` tiene más `ruido_etiquetas` que el SMA solo por cómo se simuló.** El revisor decide solo, con un error del 2 % + 2 %·N/450, mientras que 4 votos unánimes con errores **independientes** casi nunca fallan. Con errores **correlacionados** entre anotadores esa ventaja desaparece («el consenso no es verdad», S10). La ganancia robusta del SMA es la **`carga_revisor` (−56 %)**, no la calidad de la etiqueta.
  2. **REG-2 es conservador:** cerca del 80 % de sus rechazos caen sobre muestras físicamente válidas. Calibrarlo con la pecera es trabajo pendiente.
  3. **Ninguna configuración cumple ECE ≤ 0,05 en alta turbidez.** El SMA mejora la calibración, pero no llega a la meta de la tesis.
  4. **El Curador se guía sobre todo por la cobertura.** La validación interna del `AgenteEvaluador` es optimista (1,00 en `extremo` frente a ≈0,90 en la prueba).
  5. **La ventaja en `carga_revisor` depende de los anotadores:** con el doble de error, el SMA sube a ~445 ítems frente a ~622 de `RevisionTotal`.
  6. **En la sensibilidad a κ (constante de dispersión) la exactitud casi no cambia**, pero el `Monolitico` acepta 0 → 21 → 69 muestras inválidas. Ahí se ve el valor del `AgenteValidador`.

Las cifras de la propia tesis (metas, constantes y hallazgos de `02`) sí se pueden decir de memoria.

**Vocabulario que no se debe mezclar:**
- **κ de Cohen** (`kappa_cohen`): acuerdo entre anotadores, meta ≥ 0,8.
- **κ (constante de dispersión)**: pendiente de `β_c(N)`, 0,0032 m⁻¹·NTU⁻¹, ilustrativa.
- Los tres productos se nombran siempre: **dataset curado**, **algoritmo de aumentación**, **modelo de detección bayesiano**.
- Configuraciones: `Monolitico`, `RevisionTotal`, `SMA`. Bins: `bajo`, `medio`, `alto`, `extremo`.

---

## Plan de tiempos

| # | Diapositiva | Tiempo | Acumulado |
|---|---|---|---|
| 1 | Portada | 0:40 | 0:40 |
| 2 | El problema de la tesis y sus tres productos | 1:20 | 2:00 |
| 3 | Cuellos de botella que un SMA puede resolver | 1:20 | 3:20 |
| 4 | Conceptos del curso aplicados | 1:20 | 4:40 |
| 5 | ¿Por qué SMA y no un pipeline monolítico? | 1:20 | 6:00 |
| 6 | Arquitectura: agentes alrededor del Blackboard | 1:40 | 7:40 |
| 7 | Ciclo de curación: consenso + HITL y debate | 1:20 | 9:00 |
| — | **Demo en vivo** (notebook) | 3:00 | 12:00 |
| 8 | Demo y resultados: Escenario Bahía sintética | 1:00 | 13:00 |
| 9 | Por bin NTU, sensibilidad y limitaciones | 0:40 | 13:40 |
| 10 | Conclusiones y trabajo futuro | 0:30 | 14:10 |

Si el tiempo aprieta: acortar la 4 (leer solo los títulos de las tarjetas) y hacer el demo en 2 min (solo figura de aumentación + tabla Monte Carlo).

---

## Guion por diapositiva

### 1 · Portada (0:40)
**Decir:** «Mi tesis entrega tres productos: un dataset curado de imágenes subacuáticas en turbidez, un algoritmo de aumentación basado en Akkaynak–Treibitz y un modelo de detección bayesiano con MC-Dropout. Lo que presento hoy es un sistema multiagente fuera de línea que coordina la producción de esos tres productos: es ingeniería de datos y entrenamiento.»
**Enfatizar:** leer la advertencia en voz alta. Es mejor decirlo antes de que lo pregunten.

### 2 · El problema de la tesis y sus tres productos (1:20)
**Decir:** el sedimento del Canal del Dique lleva la turbidez de la bahía hasta ≈450 NTU; no hay un dataset público para ese régimen y los detectores de referencia (WA-YOLO, YSOOB) son deterministas y se validaron en agua clara. Con captura de 8 bits, la señal se pierde por encima de ~200–290 NTU, así que el modelo tiene que poder decir «no estoy seguro».
**Recorrer las tres tarjetas:** OE1 dataset curado (≥ 12.000 imágenes, 5–450 NTU, 7 supercategorías, κ de Cohen ≥ 0,8, Zenodo); OE2 algoritmo de aumentación (Akkaynak–Treibitz, `β_c(N)`, `B^∞`, `d(x)`); OE3 modelo de detección bayesiano (mAP@0.5 ≥ 70 %, ECE ≤ 0,05).
**Enfatizar:** el estado real. Existe el prototipo de aumentación y el TPI; **no** hay todavía datos de campo anotados ni modelo entrenado.

### 3 · Cuellos de botella que un SMA puede resolver (1:20)
**Decir:** cuatro cuellos de botella que ya documenta la tesis:
1. **Anotación costosa y κ de Cohen** (4 anotadores + 1 revisor) → T2.
2. **Cobertura NTU desbalanceada**: el campo aporta pocas imágenes de alta turbidez → Supervisor (AgenteCurador).
3. **Aumentación sin calibrar**: con κ (constante de dispersión) ilustrativo, una muestra puede saturarse o quedar sin señal en 8 bits y entrar igual al dataset; y el TPI no basta para aceptarla, porque en la tesis calificó como «más claras» reconstrucciones ruidosas en 10 de 10 imágenes → T3.
4. **Falta de realimentación modelo → datos** → AgenteEvaluador → AgenteCurador.
**Enfatizar:** el hueco común es de **coordinación** (conciliar, validar y versionar información de varias fuentes), no de algoritmo. Por eso tiene sentido hablar de agentes.

### 4 · Conceptos del curso aplicados (1:20)
**Decir:** tres técnicas y una topología, cada una con su semana:
- **T1 Blackboard (estado compartido versionado)** — S10 diap. 10: el registro del dataset separa observacion, propuesta y decision, con versión y procedencia.
- **T2 Consenso por regla + Aprobación humana ligada a versión (HITL)** — S10 diap. 12 y S11 diap. 15–16.
- **T3 Debate (generador–crítico)** — S10 diap. 11, con REG-1..3 y un máximo de rondas.
- **Supervisor** — S10 diap. 6: el AgenteCurador.
**Enfatizar:** lo de S6 (Monte Carlo multisemilla con bandas de dispersión, Análisis de sensibilidad, Verificación de modelos) es **cómo evalúo**, no una integración. Lo descartado (subastas, MARL, sagas) muestra criterio.

### 5 · ¿Por qué SMA y no un pipeline monolítico? (1:20)
**Decir:** aplico los **Criterios de descarte de SMA** de la semana 1 (S1 diap. 12 y 18):
- ¿Hay un algoritmo determinista suficiente? **No del todo**. El pipeline lineal funciona, pero no concilia desacuerdos, no rechaza muestras inválidas y no reacciona a dónde falla el modelo. Por eso es la línea base `Monolitico`.
- ¿Objetivos idénticos? **No**: calidad de etiquetas frente a carga del revisor, y cantidad sintética frente a validez física.
- ¿Latencia crítica? **No**: es un proceso fuera de línea.
**Leer la hipótesis refutable completa** (S1 diap. 17). **Enfatizar:** si el demo no la muestra, la integración no se justifica. Mencionar que hay dos líneas base: `Monolitico` y la línea base fuerte `RevisionTotal`.

### 6 · Arquitectura: agentes alrededor del Blackboard (1:40)
**Recorrer en sentido horario:**
- Izquierda (T2): `AgenteIngesta` filtra frames por nitidez; `AgenteTurbidez` publica `ntu_estimado` y `sigma_ntu`; `Anotador1…Anotador4` proponen clase; `AgenteAdjudicador` aplica mayoría ≥ 3 de 4 y κ de Cohen por lote; solo lo no resuelto va al `RevisorHumano`.
- Arriba: `AgenteCurador` (Supervisor) mide la cobertura clase × bin NTU y hace `request` al Sintetizador.
- Derecha (T3): `AgenteSintetizador` propone y `AgenteValidador` acepta o rechaza con evidencia.
- Abajo: `AgenteEvaluador` entrena el MC-Dropout (T = 20) y devuelve exactitud y ECE por bin NTU.
- En verde, los tres productos: **dataset curado** (`dataset_v1`, `v2`, `v3`), **algoritmo de aumentación** validado por REG-1..3 y **modelo de detección bayesiano**.
**Enfatizar:** autoridad separada. Quien genera no acepta, quien anota no adjudica y solo el Curador publica versiones. El Blackboard rechaza escrituras sobre versiones viejas (Control de concurrencia optimista).

### 7 · Ciclo de curación: consenso + HITL y debate (1:20)
**Decir:**
- Carril izquierdo, por muestra: con mayoría y κ de Cohen del lote ≥ 0,8, la decisión es automática; si no, `request(muestra@versión)` al RevisorHumano. Si la muestra cambió durante la espera, se vuelve a pedir: eso es la aprobación ligada a versión.
- Carril derecho, por lote: **REG-1** (monotonía: el TPI o el backscatter medido debe crecer con el NTU objetivo), **REG-2** (señal perdida: contraste del objeto < 2 niveles de gris en 8 bits), **REG-3** (saturación al velo `B^∞`). Máximo 3 rondas; después el lote se descarta y se registra.
- Presupuesto y criterio de parada: 3 iteraciones de curación, 3 rondas por lote y el mismo presupuesto de muestras sintéticas para todas las configuraciones.
**Enfatizar:** el crítico no «opina»: señala la regla violada con evidencia medible (S10 diap. 11). **Transición:** «Veámoslo funcionando».

### Demo en vivo (3:00) — ver la guía más abajo

### 8 · Demo y resultados: Escenario Bahía sintética (1:00)
**Decir:** leer la tabla **por filas** y comparar siempre con la línea base correcta:
- frente a `Monolitico`: `ruido_etiquetas`, `muestras_invalidas_aceptadas`, `exactitud_alta_turbidez` y `ece_alta_turbidez`;
- frente a `RevisionTotal`: `carga_revisor` (y si el `ruido_etiquetas` del SMA se acerca al de la revisión total);
- `cobertura_ntu`: 1 = distribución uniforme clase × bin.
Leer el veredicto tal como lo calcula la diapositiva (se sostiene / se sostiene parcialmente / no se sostiene, con k/5 criterios). **Cifras: ver `04_resultados_demo.txt`.**
**Enfatizar:** el veredicto compara medias y no aplica prueba de significancia. Antes de afirmar una diferencia, mirar si supera el ± std. Mencionar la Verificación de modelos (pruebas OK / total).
**Si la diapositiva muestra «[pendiente: ejecutar demo]»:** decirlo tal cual y mostrar los números directamente en el notebook.

### 9 · Por bin NTU, sensibilidad y limitaciones (0:40)
**Decir:** la diferencia que importa está en los bins `alto` y `extremo`; en `bajo` las tres configuraciones deberían parecerse. La sensibilidad a κ (constante de dispersión) ∈ {0,0020; 0,0032; 0,0045} dice si la conclusión depende de una constante aún sin calibrar.
**Enfatizar las limitaciones** (sin pedir disculpas): escenas procedurales, anotadores con errores independientes por construcción, física sin calibrar, Validador y Sintetizador que comparten la física, y clasificación en lugar de detección.

### 10 · Conclusiones y trabajo futuro (0:30)
**Decir:** el SMA no reemplaza los tres productos, sino que coordina a quienes los producen. Separar generar / aceptar y anotar / adjudicar evita que un error se propague en silencio, y el Blackboard deja la trazabilidad que pide el Data Descriptor. Decir el veredicto tal como sale del JSON, incluso si es parcial o negativo.
**Cierre:** «El número de agentes no es una medida de calidad (S1): aquí cada agente aporta una responsabilidad distinta y medible. Gracias.»

---

## Guía del demo en vivo (3:00)

**Preparación (antes de la clase):**
1. Ejecutar `04_demo_sma_tesis.ipynb` completo (Colab o local) y verificar que se generaron `04_resultados_demo.json` (con `RevisionTotal` y `ruido_etiquetas`), `04_resultados_demo.txt` y las cuatro figuras `04_fig_aumentacion.png`, `04_fig_curacion.png`, `04_fig_metricas.png` y `04_fig_por_ntu.png`.
2. Regenerar la presentación: `python 05_presentacion.py`. La salida debe decir `JSON válido: sí`. Si dice `no`, el JSON es de la versión anterior y las diapositivas 7–9 mostrarán marcadores de pendiente.
3. Dejar el notebook abierto con las salidas ya calculadas: **no** volver a ejecutar el Monte Carlo en vivo (entrena ≥ 10 semillas × 3 configuraciones). Hacer zoom al 125 %.
4. Ubicar las celdas por el **título de su sección** (los números de celda pueden cambiar entre versiones del notebook).

**Recorrido (mostrar solo salidas; no leer código salvo que lo pidan):**

| Paso | Celda / sección del notebook | Qué mostrar | Qué decir | Tiempo |
|---|---|---|---|---|
| 1 | Sección del **algoritmo de aumentación** / figura `04_fig_aumentacion.png` | Una escena en los **13 niveles NTU** (5 a 450) con las muestras rechazadas por el AgenteValidador marcadas y su regla (REG-1, REG-2 o REG-3) | «Esta es la física de la tesis portada tal cual: `β_c(N)` con κ (constante de dispersión) = 0,0032 y salida de 8 bits. Las marcadas son las que el Validador rechazó, y cada rechazo lleva su regla. Ninguna entra al dataset sin pasar el debate.» | 0:40 |
| 2 | Sección de **traza de una iteración** (log legible de mensajes) | Un caso con **escalamiento al RevisorHumano** (`request(muestra@versión)` → `inform(clase aprobada@versión)`) y un **`reject-proposal` del AgenteValidador** con su evidencia, seguido de la nueva propuesta del Sintetizador | «Aquí el AgenteAdjudicador no tuvo mayoría (o el κ de Cohen del lote bajó de 0,8) y escaló, ligado a la versión de la muestra. Y aquí el Validador rechaza un lote citando REG-2: el contraste del objeto quedó por debajo de 2 niveles de gris. El Sintetizador ajusta y vuelve a proponer, con un máximo de 3 rondas.» | 0:50 |
| 3 | Sección del **Blackboard / versiones del dataset** (o `04_fig_curacion.png`) | Publicación de `dataset_v1`, `dataset_v2` y `dataset_v3`: cobertura clase × bin NTU antes y después, y escalamientos por iteración | «Solo el AgenteCurador publica. Entre versiones se ve cómo se llenan los bins `alto` y `extremo` que el AgenteEvaluador marcó como débiles.» | 0:30 |
| 4 | Sección **Monte Carlo multisemilla con bandas de dispersión** (tabla resumen) | Tabla media ± std por configuración (`Monolitico`, `RevisionTotal`, `SMA`) y la línea de **Verificación de modelos** (pruebas OK / total) | «Mismas semillas, mismo presupuesto de muestras. Comparo con dos líneas base. Los números exactos están en `04_resultados_demo.txt`.» (no recitar cifras de memoria) | 0:40 |
| 5 | Figura **`04_fig_por_ntu.png`** | Exactitud y ECE por bin NTU (`bajo`, `medio`, `alto`, `extremo`) por configuración | «Si el argumento es correcto, la separación entre configuraciones aparece en `alto` y `extremo`. Si no aparece, lo digo: la hipótesis es refutable.» | 0:20 |

**Plan B (si falla Colab o el kernel):** pasar directo a las diapositivas 7–9, que ya incluyen las figuras y la tabla (si el JSON es válido), y abrir `04_resultados_demo.txt` para la traza.

---

## Preguntas difíciles del profesor (con respuestas)

**1. ¿Esto no es solo un pipeline de datos con pasos? ¿Por qué llamarlo SMA?**
En parte sí, y por eso el pipeline lineal es la línea base `Monolitico`. La diferencia está en tres cosas que un pipeline no tiene: (a) **conflicto entre objetivos** resuelto por reglas explícitas (calidad frente a carga del revisor, cantidad sintética frente a validez física); (b) **autoridad separada**: quien genera no acepta, quien anota no adjudica y solo el Curador publica; (c) **bucles con estado**: debate con rondas, escalamiento ligado a versión y realimentación del Evaluador al Curador. S1 dice que «varias llamadas a servicios no hacen un SMA»; por eso la justificación es la hipótesis refutable y no el número de agentes. Si el `SMA` no supera al `Monolitico` en el demo, acepto que bastaba el pipeline.

**2. ¿Qué autonomía real tienen los agentes?**
Autonomía acotada y explícita, que es lo que S10 recomienda (roles por responsabilidad y acceso). El Adjudicador decide solo cuándo escalar; el Validador decide solo aceptar o rechazar cada muestra con evidencia; el Sintetizador decide cómo ajustar parámetros tras un rechazo (bajar el NTU dentro del bin, acotar `d_far`); el Curador decide qué bin pedir según la cobertura y el informe del Evaluador. Ninguno ejecuta una acción fuera de su rol, y las decisiones críticas (etiquetas dudosas) pasan por HITL. No es autonomía de LLM: son agentes basados en reglas con estado propio, percepción del Blackboard y objetivos locales distintos.

**3. ¿Por qué no revisar todo con humanos?**
Es exactamente la configuración `RevisionTotal`, y por eso está en la comparación como línea base fuerte. La tesis tiene 4 anotadores + 1 revisor para ≥ 12.000 imágenes; que el revisor vea todo no escala. El objetivo del SMA es acercarse a la calidad de etiquetas de `RevisionTotal` con menos `carga_revisor`. Si en el demo el `ruido_etiquetas` del SMA es claramente peor que el de `RevisionTotal`, el ahorro no compensa, y lo reportaría así (cifras: ver `04_resultados_demo.txt`).

**4. ¿El AgenteValidador no es circular si usa el mismo modelo físico o el mismo proxy que el Sintetizador?**
Es un riesgo real y está en las limitaciones; la propia tesis advierte que el proxy y la síntesis comparten maquinaria UDCP. Tres mitigaciones: (a) el Validador **no** usa el TPI solo para aceptar (la tesis mostró que premia el ruido), sino reglas de evidencia distintas: monotonía (REG-1), señal perdida en 8 bits (REG-2) y saturación (REG-3); (b) `muestras_invalidas_aceptadas` se mide contra una **verdad física** que solo existe en el demo y que el Validador no ve; (c) el conjunto de prueba se genera aparte con la física «verdadera». En el sistema real, la circularidad se rompe calibrando con pares imagen–NTU medidos (pecera con turbidímetro o Secchi, campo): eso es trabajo futuro.

**5. ¿Qué pasa si los anotadores tienen errores correlacionados? El consenso no es verdad (S10).**
Correcto: S10 dice que el consenso es acuerdo bajo una regla, no prueba de verdad, y que su modo de falla son los errores correlacionados. En el demo los anotadores tienen sesgos propios pero errores **independientes por construcción**, así que el demo es optimista en ese punto. Defensas en el diseño: (a) el κ de Cohen **por lote** detecta lotes donde el acuerdo cae y escala el lote completo; (b) el RevisorHumano audita una parte; (c) el error crece con la turbidez, así que los bins `alto` y `extremo` escalan más. Una extensión natural del análisis de sensibilidad es introducir un sesgo compartido (por ejemplo, que todos confundan `metals` con `submerged_structures` en `extremo`) y medir cuánto ruido pasa el consenso.

**6. ¿Por qué clasificación y no detección con mAP?**
Porque el objetivo del demo es probar la **lógica de coordinación** con un ciclo de entrenamiento barato y repetible en ≥ 10 semillas × 3 configuraciones en CPU. Una detección real (WA-YOLO/YSOOB) con mAP haría inviable el Monte Carlo. La clasificación MC-Dropout (T = 20) conserva lo que interesa al ciclo: exactitud y ECE por bin NTU, e incertidumbre aleatoria frente a epistémica. Está declarado en la advertencia: no se reporta mAP real. En la tesis, el AgenteEvaluador cambiaría el clasificador por el detector y la métrica por mAP@0.5.

**7. ¿Cómo se usará en el dataset real de 12.000 imágenes?**
Los roles se mantienen y cambian los «actuadores». `AgenteIngesta` corre sobre los frames extraídos a 1 fps con el filtro de varianza del Laplaciano y el filtro de frames fuera del agua; `AgenteTurbidez` usa el TPI calibrado con `fit_ntu_calibration` (requiere al menos 8–10 pares reales); los anotadores son personas en CVAT (COCO) y el Adjudicador adapta la mayoría a cajas con IoU; el `RevisorHumano` es el revisor real; el Sintetizador usa el algoritmo de aumentación calibrado; y el Evaluador entrena el detector bayesiano real. El Blackboard pasa a ser una base de datos o un registro versionado del dataset. Para campañas largas conviene un workflow durable (S11), que dejé como trabajo futuro.

**8. ¿κ de Cohen o κ de la constante de dispersión? Usa la misma letra.**
Son cosas distintas y por eso nunca escribo «κ» solo. El **κ de Cohen** (`kappa_cohen`) mide el acuerdo entre anotadores corregido por azar; la meta de la tesis es ≥ 0,8 y la usa el AgenteAdjudicador. El **κ (constante de dispersión)** es la pendiente de `β_c(N) = β_c⁰ + κ·max(N − N₀, 0)`, vale 0,0032 m⁻¹·NTU⁻¹, es ilustrativo y lo usan el Sintetizador y el análisis de sensibilidad {0,0020; 0,0032; 0,0045}.

**9. ¿Cómo se publica la trazabilidad en Zenodo?**
Cada entrada del Blackboard tiene `clave`, `valor`, `version`, `procedencia` (agente), `tipo` (observacion / propuesta / decision) e `iteracion`. Al publicar `dataset_vk`, el Curador exporta junto con las imágenes y las anotaciones COCO un manifiesto por muestra: procedencia (`campo`, `pecera`, `sintetica`), NTU y su fuente (satélite, TPI calibrado, turbidímetro u objetivo sintético), etiqueta final y su fuente (consenso o RevisorHumano), κ de Cohen del lote y, para las sintéticas, los parámetros de Akkaynak–Treibitz y las reglas REG que pasó. Cada versión tiene su propio DOI en Zenodo (CC BY 4.0) y el manifiesto alimenta el Data Descriptor. Es una propuesta de formato; el demo genera la estructura, no el depósito real.

**10. ¿Cómo sabe que la diferencia no es azar?**
Monte Carlo multisemilla con bandas de dispersión (S6): ≥ 10 semillas por configuración, las mismas semillas y el mismo presupuesto de muestras para las tres, con media ± std e IC 95 %. El veredicto automático compara medias **sin** prueba de significancia; por eso lo presento junto con el ± std y digo explícitamente cuando una diferencia queda dentro de la dispersión. Para la tesis real corresponde Wilcoxon con α = 0,05, que ya está en su metodología. Cifras: ver `04_resultados_demo.txt`.

**11. ¿Y si la hipótesis no se sostiene?**
Lo digo tal cual, porque es una hipótesis refutable (S1 diap. 17). La diapositiva calcula el veredicto solo desde el JSON con cinco criterios. Si se sostiene parcialmente (por ejemplo, mejora el dataset pero no el modelo en alta turbidez), eso también es un hallazgo: indica qué parte del SMA aporta valor y cuál sobra. Un resultado negativo sería coherente con el mandato de simplicidad de S1.

**12. El Supervisor es un punto único de fallo. ¿Por qué esa topología?**
S10 lo reconoce como el riesgo del Supervisor. Aquí se acepta porque: (a) el proceso es fuera de línea, así que una caída del Curador detiene la publicación pero no corrompe nada; (b) el estado vive en el Blackboard versionado y no en el Curador, de modo que se puede reanudar desde la última versión; (c) la publicación de versiones necesita una **autoridad única** para evitar dos «dataset_v3» distintos (S10 diap. 16: doble asignación → autoridad única). La resiliencia completa (checkpoints, reintentos) es lo que aportarían los workflows durables de S11.

**13. ¿La comparación es justa?**
Sigue S10 diap. 19: mismas entradas (Escenario Bahía sintética), mismas semillas, mismo presupuesto de muestras sintéticas, mismo conjunto de prueba fijo y balanceado generado aparte, y los mismos criterios. Además no comparo solo con una línea base débil: `RevisionTotal` es la línea base fuerte en calidad (S7: evaluación rigurosa con línea base fuerte). La diferencia de costo humano se reporta explícitamente en `carga_revisor`.

**14. ¿De dónde salen los umbrales de REG-2 y REG-3? ¿No son arbitrarios?**
Salen de hallazgos de la tesis: con 8 bits, la transmitancia azul a 450 NTU y 4 m queda por debajo de 1 nivel de gris (de ahí REG-2, con contraste < 2 niveles), y con κ (constante de dispersión) = 0,020 la imagen se saturaba desde 150 NTU (de ahí REG-3). Son umbrales ilustrativos que heredan la falta de calibración. Por eso el análisis de sensibilidad varía κ, y los umbrales se recalibrarán con datos reales.

**15. ¿Qué significa concretamente «aprobación ligada a versión»?**
El `request` al RevisorHumano lleva la muestra y su **versión** en el Blackboard (`muestra@versión`). Si mientras el revisor responde la muestra cambia (por ejemplo, llega otra propuesta o se reestima su NTU), la aprobación ya no aplica a la versión vigente y se vuelve a pedir (S11 diap. 15–16: propuesta persistida con versión y reverificación antes de ejecutar). Así se evita aprobar una etiqueta sobre una muestra que ya no es la que el revisor vio. Cada repetición suma a `carga_revisor`.

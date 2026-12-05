# 03 · Propuesta de integración SMA ↔ Tesis (Fase 2, punto de sincronización) — versión 2

**Entradas:** `01_resumen_sma.md` (catálogo de técnicas, nombres canónicos) y `02_contexto_tesis.md` (propuesta de tesis).
**Salida:** selección de técnicas, justificación frente a un pipeline monolítico, arquitectura del demo y **contrato de terminología** para el notebook (`04`), la presentación (`05`) y el guion (`06`).

> **Corrección de enfoque (v2).** La versión 1 proponía un SMA que *pilota el USV*. Eso está fuera del alcance de la tesis. La tesis entrega **tres productos** [02 §2, OE1–OE3]:
> 1. **Dataset curado** (≥ 12.000 imágenes, 5–450 NTU, 7 supercategorías, κ de Cohen ≥ 0,8).
> 2. **Algoritmo de aumentación** físicamente informado (modelo de **Akkaynak–Treibitz**).
> 3. **Modelo de detección bayesiano** (MC-Dropout; mAP@0.5 ≥ 70 %, ECE ≤ 0,05).
>
> Por eso el SMA de esta propuesta es un **sistema multiagente fuera de línea para producir esos tres productos** (ingeniería de datos y entrenamiento), no un sistema a bordo. Navegación, velocidad, distancia de seguridad y USV quedan fuera.

---

## 1. Punto de partida: los cuellos de botella de los tres productos

| Producto | Cuello de botella documentado | Fuente |
|---|---|---|
| Dataset curado | La anotación es costosa: 4 anotadores + 1 revisor que adjudica desacuerdos, con meta κ ≥ 0,8. Hay que filtrar frames borrosos o fuera del agua antes de estimar turbidez. | [02 §3.1, §6.1, §6.2-#3, #8] |
| Dataset curado | **Cobertura desbalanceada** por turbidez: el campo aporta pocas imágenes de alta turbidez (pico satelital ago–sep, riesgo El Niño, bote retrasado). La tesis prevé completar con aumentación. | [02 §3.1, §6.1-6, §6.2-#7] |
| Aumentación | κ, β_c(N) y la rampa d(x) **no están calibrados**. Con κ = 0,020 la imagen se saturaba desde 150 NTU. Con captura de 8 bits, la señal se pierde por encima de ~200–290 NTU. Una muestra sintética puede ser **físicamente inválida** (saturada o sin información) y aun así entrar al dataset. | [02 §3.2, §5] |
| Aumentación | Los proxies sin referencia **premian el ruido** (TPI calificó como más claras reconstrucciones ruidosas en 10/10). No deben usarse solos para aceptar una muestra. | [02 §5, §6.1-9] |
| Modelo bayesiano | El desempeño y la calibración deben reportarse **por nivel de NTU**. Hoy no hay un mecanismo que conecte "dónde falla el modelo" con "qué datos faltan". | [02 §3.4] |

El hueco común es de **coordinación**: varias fuentes (anotadores, estimador de turbidez, generador sintético, evaluador del modelo) producen información que hay que **conciliar, validar y versionar** para construir un dataset confiable y un modelo calibrado. Para eso el curso ofrece herramientas.

## 2. Técnicas seleccionadas (3) y descartadas

Nombres tal como aparecen en el catálogo de `01` §9.

| # | Técnica (nombre canónico) | Fuente curso | Dónde encaja en la tesis | Por qué no es forzada |
|---|---|---|---|---|
| **T1** | **Blackboard (estado compartido versionado)** | S10 diap. 10 | **Registro del dataset**: cada muestra tiene procedencia (`campo`, `pecera`, `sintetica`), etiqueta NTU y su fuente, anotaciones, estado y **versión del dataset**. | La tesis publicará el dataset en Zenodo y escribirá un *Data Descriptor*. La procedencia, la versión y la trazabilidad de cada etiqueta son requisitos del producto, no un adorno. El blackboard separa **observaciones / propuestas / decisiones** [S10]. |
| **T2** | **Consenso por regla** + **Aprobación humana ligada a versión (HITL)** | S10 diap. 12; S11 diap. 15–16 | **Adjudicación de anotaciones**: varios anotadores proponen etiquetas; un adjudicador aplica una regla de mayoría con IoU, calcula κ de Cohen por lote y **solo escala al revisor humano** los desacuerdos o los lotes con κ < 0,8. | Es literalmente el protocolo de anotación de la tesis (4 + 1, κ ≥ 0,8) [02 §3.1], formalizado. El aporte medible es reducir la **carga del revisor** sin bajar la calidad de las etiquetas. |
| **T3** | **Debate (generador–crítico)** | S10 diap. 11 | **Aumentación validada**: el `AgenteSintetizador` (Akkaynak–Treibitz) propone lotes sintéticos; el `AgenteValidador` los critica con **evidencia física verificable** (monotonía de la turbidez medida respecto del NTU objetivo, pérdida de señal en 8 bits, saturación), con **máximo de rondas** y escalamiento. | Responde directamente a dos limitaciones de la tesis: la física sin calibrar y que los proxies sin referencia no bastan para aceptar una muestra [02 §6.1]. Las reglas del crítico salen de los propios hallazgos de la tesis. |

**Topología que las une:** **Supervisor** (S10 diap. 6). El `AgenteCurador` integra las propuestas, mide la cobertura clase × NTU, decide qué pedir y **publica una nueva versión del dataset**. La **realimentación** del `AgenteEvaluador` (desempeño y ECE por nivel de NTU del modelo MC-Dropout) le dice al Curador dónde faltan datos.

**Técnicas de soporte (metodológicas):** **Monte Carlo multisemilla con bandas de dispersión**, **Análisis de sensibilidad** y **Verificación de modelos** (S6). **Evaluación rigurosa con línea base fuerte** (S7, S10). **Control de concurrencia optimista (versionado)** (S11) dentro del blackboard. **Presupuesto y criterio de parada** (S10) para las rondas del debate y del ciclo de curación.

**Descartadas (y por qué):**
- *Contract Net / subastas*: no hay recursos escasos que asignar entre participantes con intereses propios. Repartir imágenes entre anotadores se resuelve con un reparto simple.
- *MARL*: no hay entorno con recompensas ni datos para entrenar políticas.
- *Sagas / workflows durables completos*: útiles en producción para campañas largas de anotación, pero no aportan al demo. Se menciona como trabajo futuro.
- *Navegación / USV / invariantes de seguridad de a bordo*: fuera del alcance de la tesis (ver corrección v2).

## 3. ¿Por qué multiagente y no un pipeline monolítico? (**Criterios de descarte de SMA**, S1)

| Criterio de descarte (S1) | ¿Se cumple en este caso? |
|---|---|
| ¿Existe un algoritmo determinista suficiente? | **No del todo.** Un pipeline lineal (filtrar → anotar → aumentar uniformemente → entrenar) funciona, pero no concilia desacuerdos entre anotadores, no rechaza muestras sintéticas inválidas y no reacciona a dónde falla el modelo. Por eso se incluye como **línea base**. |
| ¿Objetivos idénticos, sin conflicto? | **No.** Hay tensiones reales: calidad de etiquetas vs. carga del revisor humano; cantidad de datos sintéticos vs. validez física; cobertura de alta turbidez vs. realismo (datos de campo escasos). |
| ¿Sensibilidad extrema a la latencia? | **No.** Es un proceso fuera de línea; la coordinación tiene costo despreciable frente al entrenamiento. |

Valor diferencial:
1. **Separación de roles con autoridad clara:** quien genera (Sintetizador) no es quien acepta (Validador); quien anota no es quien adjudica; solo el Curador publica versiones. Así se evita que un error de un componente se propague en silencio.
2. **Calidad del producto entregable:** el dataset final lleva para cada muestra su procedencia, su etiqueta NTU con fuente y las decisiones que la aceptaron, listo para el *Data Descriptor*.
3. **Uso eficiente del humano:** el revisor solo ve lo que el consenso no resuelve (HITL ligado a versión).
4. **Ciclo cerrado datos ↔ modelo:** la evaluación por NTU dirige la síntesis hacia donde el modelo es débil o mal calibrado.
5. **Hipótesis refutable** [S1 diap. 17]: *"Frente al pipeline monolítico, el SMA produce un dataset con menos ruido de etiquetas y cero muestras sintéticas físicamente inválidas, con menor carga para el revisor que la revisión total, y un modelo con mejor exactitud y menor ECE en alta turbidez (≥ 200 NTU)."* Si el demo no lo muestra, la integración no se justifica.

## 4. Arquitectura del demo

### 4.1 Datos ("**Escenario Bahía sintética**")

- **Escenas base procedurales** (para que el notebook sea autocontenido en Colab): imágenes RGB pequeñas (p. ej. 64×64) con fondo subacuático (gradiente, textura de arena o roca) y **un objeto** de una de las **7 supercategorías** de la tesis (`geology`, `flora`, `fauna`, `submerged_structures`, `metals`, `plastics`, `other_waste`), cada una con forma, color y textura característicos. La clase es la **verdad de terreno**.
- Procedencia simulada: `campo` (pocas imágenes de alta turbidez, distribución realista sesgada a NTU bajos), `pecera` (pocas, NTU medio) y `sintetica` (producida por el Sintetizador).
- Opcional en local: si existe la carpeta `Tesis\Modelo\Pruebas\Marine.v1i.coco`, se pueden mostrar 2–3 imágenes reales degradadas como ilustración. El demo **no depende** de ellas.

### 4.2 Algoritmo de aumentación (portado del código de la tesis)

Portar fielmente `physics_model.py` (`attenuation_coefficients`, `default_depth_map`, `estimate_veiling_light`, `synthesize_turbidity`):
- `I_c(x) = J_c(x)·e^(−β_c·d(x)) + B_c^∞·(1 − e^(−β_c·d(x)))`, c ∈ {R,G,B}.
- `β_c(N) = β_c⁰ + κ·max(N − N₀, 0)`, β⁰ = {R: 0,28; G: 0,06; B: 0,03} m⁻¹, **κ = 0,0032**, **N₀ = 5 NTU**.
- `d(x)`: rampa de 0,4 m a 4,0 m. Salida cuantizada a **8 bits**.
- Niveles NTU de la tesis: {5, 10, 25, 50, 75, 100, 150, 200, 250, 300, 350, 400, 450}. **Bins canónicos** de NTU: `bajo` (5–50), `medio` (75–150), `alto` (200–300), `extremo` (350–450).

Y de `metrics.py` / `turbidity_index.py`, las métricas que usa el Validador: `laplacian_sharpness`, `udcp_backscatter` (o versión simplificada documentada) y el **TPI** (`turbidity_proxy_index`).

### 4.3 Agentes (nombres canónicos)

| Agente | Rol | Percibe | Publica / decide |
|---|---|---|---|
| `AgenteIngesta` | Filtro (pipeline de entrada) | Frames crudos | Descarta frames borrosos (`laplacian_sharpness` bajo umbral) o fuera del agua; publica `observacion` en el blackboard. |
| `AgenteTurbidez` | Etiquetador de turbidez | Imagen | Publica `ntu_estimado` y `sigma_ntu` (TPI + calibración log-lineal ruidosa, como `fit_ntu_calibration`). Para las sintéticas, el NTU objetivo es conocido. |
| `AgenteAnotador` ×4 (`Anotador1`…`Anotador4`) | Proponen etiquetas | Imagen | `propuesta` de clase. Cada uno tiene una tasa de error que **crece con la turbidez** y un sesgo propio (p. ej. confunde `metals` con `submerged_structures`). |
| `AgenteAdjudicador` | **Consenso por regla** | Propuestas de los anotadores | Regla: mayoría ≥ 3 de 4 → `decision` automática; si no, o si el **κ de Cohen** del lote < 0,8 → **escala** a `RevisorHumano`. |
| `RevisorHumano` | **HITL** simulado | Solicitudes de revisión | Etiqueta casi perfecta (error pequeño) con costo de 1 unidad de `carga_revisor` por ítem. La aprobación se **liga a la versión** de la muestra: si la muestra cambió durante la espera, se vuelve a pedir. |
| `AgenteCurador` | **Supervisor** | Blackboard (cobertura clase × bin NTU) + informe del Evaluador | Detecta huecos de cobertura y bins débiles; pide lotes al Sintetizador (`request`); **publica versiones** del dataset (`dataset_v1`, `dataset_v2`, …). |
| `AgenteSintetizador` | **Generador** (debate) | Pedido del Curador (clase, bin NTU, cantidad) | Aplica Akkaynak–Treibitz y `propone` un lote. Si el Validador lo rechaza, ajusta parámetros (p. ej. reduce el NTU dentro del bin o acota `d_far`) y vuelve a proponer. |
| `AgenteValidador` | **Crítico** (debate) | Lote propuesto | Acepta o rechaza **por muestra con evidencia**: **REG-1** (monotonía) el TPI o el backscatter medido debe crecer con el NTU objetivo; **REG-2** (señal perdida) rechaza si el objeto queda sin información en 8 bits (contraste del objeto < 2 niveles de gris); **REG-3** (saturación) rechaza si > X % de píxeles saturan al velo `B^∞`. **Máximo 3 rondas** por lote; después se descarta y se registra. |
| `AgenteEvaluador` | Entrenador / evaluador | Versión del dataset | Entrena el **modelo de detección bayesiano simplificado** con MC-Dropout y reporta `exactitud` y `ECE` **por bin de NTU**, más la `incertidumbre_epistemica` media por bin. |

**Modelo bayesiano del demo:** el demo reduce la detección a **clasificación de la clase del objeto** sobre la imagen o un parche, con una red pequeña con **Dropout activo en inferencia** (MC-Dropout, T = 20 pasadas). Puede ser PyTorch (CPU) o una MLP en NumPy. Se reporta `exactitud` (en lugar de mAP) y `ECE` (15 bins), con `incertidumbre_aleatoria` y `incertidumbre_epistemica` (entropía esperada e información mutua). **Advertencia:** no es WA-YOLO/YSOOB ni mide mAP real.

### 4.4 Ciclo de curación

```mermaid
sequenceDiagram
  participant I as AgenteIngesta
  participant B as Blackboard
  participant A as AgenteAnotador x4
  participant J as AgenteAdjudicador
  participant R as RevisorHumano
  participant C as AgenteCurador
  participant S as AgenteSintetizador
  participant V as AgenteValidador
  participant E as AgenteEvaluador
  I->>B: inform(observacion: muestra, procedencia) v=k
  A->>B: propose(clase) x4
  J->>B: lee propuestas, aplica mayoría y kappa
  alt sin consenso o kappa < 0,8
    J->>R: request(revisión, muestra@versión)
    R-->>J: inform(clase aprobada@versión)
  end
  J->>B: decision(etiqueta final, fuente)
  C->>B: mide cobertura clase × bin NTU
  C->>S: request(lote: clase, bin NTU, n)
  loop máx. 3 rondas
    S->>V: propose(lote sintético)
    V-->>S: accept-proposal / reject-proposal(REG-1..3, evidencia)
  end
  V->>B: inform(muestras aceptadas)
  C->>B: publica dataset_v(k+1)
  E->>B: lee dataset_v(k+1), entrena MC-Dropout
  E-->>C: inform(exactitud, ECE por bin NTU)
  Note over C: siguiente iteración: prioriza bins débiles
```

**Blackboard:** cada entrada tiene `clave`, `valor`, `version`, `procedencia` (agente), `tipo ∈ {observacion, propuesta, decision}` y `iteracion`. Las escrituras sobre una versión vieja se rechazan (**Control de concurrencia optimista**).

**Mensajes** (**Mensaje ACL con performativas FIPA**): `{performativa, emisor, receptor, conversation_id, in_reply_to, contenido}` con `request`, `propose`, `accept-proposal`, `reject-proposal`, `inform`, `failure`.

**Presupuesto y criterio de parada:** máximo de **3 iteraciones** de curación, **3 rondas** de debate por lote y un presupuesto fijo de muestras sintéticas (igual para todas las configuraciones).

### 4.5 Configuraciones a comparar (mismas semillas, mismo presupuesto de muestras)

| Nombre canónico | Descripción |
|---|---|
| **`Monolitico`** | Pipeline lineal: filtro de nitidez → **un** anotador por imagen (sin consenso ni revisor) → aumentación **uniforme** en los 13 niveles NTU **sin validación** → entrenamiento. |
| **`RevisionTotal`** | Línea base fuerte de calidad: los 4 anotadores + **el revisor humano revisa todo** + aumentación uniforme filtrada con una regla fija (descarta solo NTU > 290). Representa "hacerlo con fuerza bruta humana". |
| **`SMA`** | Arquitectura completa: Blackboard + Consenso por regla con HITL + Debate Sintetizador–Validador + Curador con realimentación del Evaluador. |

### 4.6 Métricas (nombres canónicos) y evaluación

- **Dataset:** `ruido_etiquetas` (fracción de etiquetas finales distintas de la verdad de terreno), `kappa_cohen` (medio entre anotadores, por bin), `carga_revisor` (ítems enviados a `RevisorHumano`), `muestras_rechazadas` (por REG-1/2/3), `muestras_invalidas_aceptadas` (muestras sintéticas sin información que entraron al dataset; se mide contra la verdad física) y `cobertura_ntu` (entropía normalizada de la distribución clase × bin, 1 = uniforme).
- **Modelo:** `exactitud_global`, `ece_global`, `exactitud_alta_turbidez` y `ece_alta_turbidez` (bins `alto` + `extremo`), evaluadas sobre un **conjunto de prueba fijo y balanceado**, generado aparte con la física "verdadera", igual para todas las configuraciones.
- **Monte Carlo multisemilla con bandas de dispersión:** **≥ 10 semillas** por configuración (entrenar el modelo es más costoso que en v1); media ± std e IC 95 %.
- **Análisis de sensibilidad:** κ ∈ {0,0020; 0,0032; 0,0045} (constante ilustrativa de la tesis) y tasa de error base de los anotadores.
- **Verificación de modelos** (S6): pruebas con `assert`. NTU = 5 → la imagen sintética ≈ la original. La transmitancia decrece con NTU. Blackboard: rechaza escrituras sobre una versión vieja. Consenso: 4 votos iguales → sin escalamiento. Debate: termina en ≤ 3 rondas. Una muestra de 450 NTU con el objeto lejos → REG-2 la rechaza. Conservación: ninguna muestra se pierde ni se duplica entre versiones.

## 5. Contrato de salida para la Fase 3

El notebook debe escribir en su directorio de trabajo `04_resultados_demo.json` con esta estructura (además de `04_resultados_demo.txt`):

```json
{
  "semillas": 10,
  "configuraciones": {
    "Monolitico":    {"ruido_etiquetas": {"media": 0.0, "std": 0.0}, "carga_revisor": {...}, "muestras_rechazadas": {...}, "muestras_invalidas_aceptadas": {...}, "cobertura_ntu": {...}, "exactitud_global": {...}, "ece_global": {...}, "exactitud_alta_turbidez": {...}, "ece_alta_turbidez": {...}},
    "RevisionTotal": {...},
    "SMA":           {...}
  },
  "por_bin_ntu": {"bins": ["bajo","medio","alto","extremo"], "exactitud": {"Monolitico": [...], "RevisionTotal": [...], "SMA": [...]}, "ece": {"Monolitico": [...], "RevisionTotal": [...], "SMA": [...]}},
  "sensibilidad_kappa": {"kappa": [0.0020, 0.0032, 0.0045], "exactitud_alta_turbidez": {"Monolitico": [...], "RevisionTotal": [...], "SMA": [...]}},
  "verificacion": {"pruebas_ok": 0, "pruebas_total": 0},
  "figuras": ["04_fig_aumentacion.png", "04_fig_curacion.png", "04_fig_metricas.png", "04_fig_por_ntu.png"]
}
```

Figuras (PNG, mismo directorio):
- `04_fig_aumentacion.png`: una escena en los 13 niveles NTU, con las muestras rechazadas por el Validador marcadas y su regla.
- `04_fig_curacion.png`: cobertura clase × bin NTU antes y después del Curador, y escalamientos por iteración.
- `04_fig_metricas.png`: métricas de dataset y modelo por configuración, con bandas de dispersión.
- `04_fig_por_ntu.png`: exactitud y ECE por bin NTU por configuración.

## 6. Glosario canónico (usar *exactamente* estos términos en 04, 05 y 06)

| Término | Uso |
|---|---|
| Blackboard (estado compartido versionado) | Técnica T1. En código: clase `Blackboard`. |
| Consenso por regla; Aprobación humana ligada a versión (HITL) | Técnica T2. |
| Debate (generador–crítico) | Técnica T3. Reglas del crítico `REG-1` (monotonía), `REG-2` (señal perdida), `REG-3` (saturación). |
| Supervisor | Topología del `AgenteCurador`. |
| `AgenteIngesta`, `AgenteTurbidez`, `AgenteAnotador` (`Anotador1`…`Anotador4`), `AgenteAdjudicador`, `RevisorHumano`, `AgenteCurador`, `AgenteSintetizador`, `AgenteValidador`, `AgenteEvaluador` | Nombres de agentes (iguales en código, diapositivas y guion). |
| `Monolitico`, `RevisionTotal`, `SMA` | Configuraciones comparadas. |
| Escenario Bahía sintética | Nombre del escenario del demo. |
| Akkaynak–Treibitz; `β_c(N)`; κ (constante de dispersión, 0,0032); `B^∞`; `d(x)`; TPI | Términos de la aumentación (de la tesis). Para el κ de Cohen se escribe siempre "κ de Cohen" o `kappa_cohen`, para no confundirlo con la constante de dispersión. |
| `bajo`, `medio`, `alto`, `extremo` | Bins de NTU. |
| `dataset_v1`, `dataset_v2`, … | Versiones del dataset. |
| MC-Dropout, T = 20, `incertidumbre_aleatoria`, `incertidumbre_epistemica` | Modelo bayesiano. |
| `ruido_etiquetas`, `kappa_cohen`, `carga_revisor`, `muestras_rechazadas`, `muestras_invalidas_aceptadas`, `cobertura_ntu`, `exactitud_global`, `ece_global`, `exactitud_alta_turbidez`, `ece_alta_turbidez` | Métricas. |
| Monte Carlo multisemilla con bandas de dispersión; Análisis de sensibilidad; Verificación de modelos | Métodos de evaluación (S6). |
| Productos de la tesis: **dataset curado**, **algoritmo de aumentación**, **modelo de detección bayesiano** | Usar siempre estos tres nombres. |

**Advertencia obligatoria en todos los entregables:** el demo usa **escenas sintéticas procedurales** y **anotadores y revisor simulados**. La aumentación es la de la tesis, con constantes ilustrativas sin calibrar. El modelo es un **clasificador MC-Dropout simplificado**, no WA-YOLO/YSOOB, y no reporta mAP real. Demuestra la **lógica de coordinación para producir los tres productos**, no su desempeño final.

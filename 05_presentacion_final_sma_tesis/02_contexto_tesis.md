# 02 — Contexto de la tesis (Agente 2: Analista de Tesis)

**Tesis:** *Bayesian Underwater Obstacle Detection in High-Turbidity Environments Using Deep Learning: Dataset and Model with Uncertainty Quantification for the Cartagena de Indias Bay* — Oscar Daniel Oviedo Tapia, Maestría en Ingeniería, UTB. Directores: Juan Carlos Martínez Santos (UTB) y CC Francisco Javier Guevara Arismendy (Armada de Colombia / COTECMAR).

**Fecha de análisis:** 2026-11-18.

## 0. Fuentes y convenciones de cita

| Abrev. | Archivo (dentro de `Maestria\Tesis\`) | Nota |
|---|---|---|
| **[PROP]** | `Bayesian_Underwater_..._OOviedo.pdf` (8-may-2026, 20:16, 29 págs.) | Documento principal = **propuesta de tesis**. Se usó esta versión: la variante `..._OOviedo_.pdf` (8-may, 10:53) tiene **el mismo texto** (verificado por comparación) pero 2 páginas finales menos (anexos sin texto). Se cita por **página impresa** (p. ej. [PROP p.11]). Capítulos: 1 Introducción (pp.1-3), 2 Estado del arte (pp.4-6), 3 Problema (pp.7-8), 4 Justificación (pp.9-10), 5 Objetivos (p.11), 6 Marco teórico (pp.12-14), 7 Metodología (pp.15-19), 8 Productos (pp.20-22), 9 Cronograma (pp.23-24). |
| [PROP-tex] | `Propuesta_prroyecto\*.tex` (fuente LaTeX de la propuesta) | Usada para verificar textos literales. |
| **[IEEE]** | `Articulo_IEEE\paper.tex` + `tables\*.tex` (25-sep-2026) | Artículo de resultados preliminares (todos sintéticos). |
| [RES] | `Resumen_Metodologia.pdf` y `digrama de flujo.png` | Diagrama de las 3 fases. |
| [CODE-AUG] | `Modelo\Pruebas\turbidity_augmentation\physics_model.py` (+ `restoration.py`, `run_*`) | Aumentación física. |
| [CODE-TPI] | `Modelo\Pruebas\turbidity_estimator\turbidity_index.py`, `metrics.py` | Estimador de turbidez sin referencia. |
| [PROXY-JSON] | `Modelo\Pruebas\turbidity_augmentation\proxy_validity_reports\summary.json` | Números crudos de validez del proxy. |
| [CAM] | `Revision_Camara_SJ11\Revision_Camara_Vision_Computador.tex` | Revisión de la cámara SJCAM SJ11. |
| [PECERA] | `Experimento_Pecera_Turbidez\Diseno_Experimento_Pecera.tex` (29-oct-2026) | Experimento de laboratorio. |
| [S10]/[S11]/[S12] | `Semana_10|11|12\Semana_NN.tex` | Bitácoras semanales (12-oct a 1-nov-2026). |
| [HALL] | `Hallazgos\Ventana de turbidez sep-nov - Verificación Sentinel-2.md` | Verificación satelital. |
| [IDX] | `00 - Índice.md` | Índice del vault (estado de equipo de campo). |
| [GUION] | `Presentación\Guion_Defensa_y_Preguntas.md` (6-nov-2026) | Resumen de avance más reciente. |

Marcadores: **[DOC]** = afirmado explícitamente en una fuente; **[INF]** = inferencia de este agente.

---

## 1. Problema a resolver

- **Dominio operativo.** Vehículos de superficie no tripulados (USV) en aguas costeras/portuarias necesitan detectar obstáculos sumergidos; la visión es el sensor natural pero se degrada con la turbidez [PROP p.1]; [IEEE §I].
- **Escenario: Bahía de Cartagena de Indias.** Bahía semicerrada, intensa actividad portuaria e influencia del **Canal del Dique**, cuyos episodios de escorrentía elevan la turbidez sedimentaria hasta **≈450 NTU** (Restrepo et al. 2018) [PROP p.2, p.7]. El mecanismo dominante es **dispersión de Mie** por sedimento inorgánico, cualitativamente distinta a los arrecifes de coral de los datasets existentes [PROP p.12].
- **Brecha 1 – Datos / sesgo de dominio.** WA-YOLO (mAP > 86 %) y YSOOB (≈58 FPS, 1,2 M parámetros) se validaron solo en agua clara o arrecifes; no existe dataset público etiquetado para turbidez sedimentaria alta (UIEB, RUIE, UFO-120, TrashCan no sirven) [PROP pp.1, 5-6]; [PROP-tex 3_Planteamiento].
- **Brecha 2 – Determinismo.** Los detectores entregan predicciones puntuales sin fiabilidad; mezclan incertidumbre **aleatoria** (ruido del medio) y **epistémica** (desconocimiento del modelo) en una única confianza; las redes son sobreconfiadas fuera de distribución [PROP pp.7-8, 13-14].
- **Consecuencia operativa.** Un falso positivo provoca una maniobra evasiva innecesaria; un falso negativo es un **fallo silencioso** que lleva a colisión. "Un USV a **3 nudos** no tiene margen de maniobra segura si el obstáculo está a menos de **4,5 m**" [PROP p.7]; [GUION §2]. Riesgos: daño estructural y derrames de combustible en manglares y praderas marinas [PROP p.10].
- **Actores:** Armada de Colombia y COTECMAR desarrollan USV y necesitan percepción adaptada al dominio local [PROP pp.1-2, 9].
- **Planteamiento central (literal, resumido):** sin un dataset local no se puede construir ni evaluar un modelo calibrado para estas condiciones, y sin cuantificar la incertidumbre el modelo no reconoce cuándo sus predicciones son fiables [PROP-tex 3_Planteamiento, "Consequently..."]; [PROP p.8].
- **Pregunta principal:** "How can I develop a Bayesian underwater obstacle detection system, trained on data representative of the optical conditions of the Bay of Cartagena de Indias, that enables the USV to quantify its own perceptual uncertainty...?" [PROP p.8].
- **Hipótesis:** un dataset local (5–450 NTU) más una arquitectura bayesiana con MC-Dropout logran **ECE ≤ 0,05** y **mAP@0.5 ≥ 70 %** [PROP p.8].

## 2. Objetivos (textuales) [PROP p.11]; [PROP-tex 5_Objetivos]

**Objetivo general.** "To develop a Bayesian deep learning model for underwater obstacle detection in high-turbidity environments in the Bay of Cartagena, through the design of a specialized dataset and the implementation of deep learning techniques, achieving mAP@0.5 ≥ 70% and an Expected Calibration Error (ECE) < 0.05."

**Objetivos específicos.**
1. **OE1 – Dataset.** "To construct and publish an open dataset of at least 12,000 labeled underwater images from the Bay of Cartagena de Indias, acquired under variable turbidity conditions between 5 and 450 NTU, annotated with object and obstacle categories representative of the optical diversity of the environment, to serve as a reference resource for future research in underwater computer vision and environmental studies of the local coastal ecosystem."
2. **OE2 – Aumentación.** "To develop and publish an open-source algorithm for the physically-informed augmentation of underwater images, based on the Akkaynak and Treibitz image formation model, capable of synthesizing inorganic sedimentary turbidity conditions in the range of 5 to 450 NTU over any underwater image dataset."
3. **OE3 – Modelo bayesiano.** "To develop, train, and validate a Bayesian neural network architecture for underwater obstacle detection and classification, on the constructed dataset enriched with the developed augmentation tool, verifying that it achieves mAP@0.5 ≥ 70% and ECE < 0.05 under variable turbidity conditions."

*Nota:* el umbral de ECE aparece como "< 0,05" en los objetivos y como "≤ 0,05" en la hipótesis y la metodología [PROP pp.8, 13, 17]. Es una inconsistencia menor del documento.

## 3. Arquitectura y metodología actual

Investigación aplicada, cuantitativa y experimental, organizada en **3 fases secuenciales** con 3 productos [PROP p.15]; [RES].

### 3.1 Dataset (Fase 1 / Producto 1) — *planificado; aún no hay datos de campo*
- **Captura:** SJCAM SJ11 Active, 4K a 30 FPS, carcasa estanca orientada **hacia adelante y abajo**, inmersión de 0,5 a 3 m, velocidad < 1,5 m/s, video H.264 con metadatos (GPS, hora, marea) [PROP pp.15-18].
- **Campañas:** al menos 4, en zonas portuarias, de manglar y de fondo rocoso o arenoso. Se priorizan los regímenes de alta turbidez (200–450 NTU) y de baja turbidez (5–50 NTU) [PROP p.15].
- **Etiqueta de turbidez:** Sentinel-2 (algoritmo de Castrillón-Ortiz et al. para la bahía) [PROP p.16]. La verificación muestra que el **pico satelital ocurre en ago–sep (35–53 FNU)**, no en nov; oct–nov carecen de imágenes por nubosidad, y hay riesgo de **El Niño 2026-27 (>83 %)**. Se sustituye EO Browser por Copernicus Browser con el script MAGO (NTU a partir de B02/B05) [HALL]; [S11].
- **Extracción de frames:** OpenCV a 1 fps, con filtro de nitidez σ²_L = Var(∇²I) y umbral empírico, seguido de revisión manual [PROP p.16].
- **Anotación:** CVAT en formato COCO con bounding boxes y **7 supercategorías** (sección 7). Participan 4 anotadores más 1 revisor; **κ de Cohen ≥ 0,8**. Publicación en Zenodo con licencia CC BY 4.0 y Data Descriptor en revista Q1 [PROP pp.14, 16, 20].
- **Datos secundarios:** UIEB y RUIE para validación cruzada y transfer learning [PROP p.18]. **Placeholder actual:** dataset Roboflow "Marine v1" de 84 imágenes 640×640 con clases de peces y algas (sin obstáculos) [CODE: `Modelo\Pruebas\Marine.v1i.coco`]; [IEEE §III-D].
- **Mitigación por retraso del bote — experimento en pecera** [PECERA]; [S12]: 3 entornos con agua, sedimento y plantas reales × 5 réplicas de agitación y decantación × ~50 fotos ≈ **750 imágenes**. La variable de control es el **tiempo desde la agitación**. Se medirán NTU con turbidímetro si se consigue (si no, con disco Secchi) y se usará un objeto-obstáculo fijo de referencia.

### 3.2 Aumentación física de turbidez (Fase 2 / Producto 2) — *prototipo funcional, sin calibrar*
- **Modelo de formación de imagen de Akkaynak–Treibitz** [PROP p.12, Ec. 6.1]; [IEEE Ec. 1]; [CODE-AUG]:
  `I_c(x) = J_c(x)·e^(−β_c·d(x)) + B_c^∞·(1 − e^(−β_c·d(x)))`, c ∈ {R,G,B}. Se simplifica con β_c^B = β_c.
- **Curva provisional:** `β_c(N) = β_c⁰ + κ·max(N − N₀, 0)`, con β⁰ = (0,28; 0,06; 0,03) m⁻¹ para (R,G,B), **κ = 0,0032 m⁻¹·NTU⁻¹**, **N₀ = 5 NTU**. Son constantes "ilustrativas, no ajustadas a la bahía". Con κ = 0,020 la imagen se saturaba desde 150 NTU [IEEE §III-A]; [CODE-AUG `DEFAULT_*`].
- **Profundidad d(x):** rampa vertical de 0,4 m (arriba) a 4,0 m (abajo). **B^∞** se estima con UDCP sobre el 0,1 % más brillante del canal oscuro G/B (parche 15×15). La salida se cuantiza a 8 o 12 bits [IEEE §III-A].
- **Pendiente:** transformaciones geométricas y fotométricas con Albumentations, pendientes desde la Semana 6 [S10–S12]. Validación con FID [PROP p.17]. Calibración de β y B con pares imagen–NTU [PROP p.16].

### 3.3 Estimador de turbidez sin referencia (TPI) — *implementado*
- **Turbidity Proxy Index (TPI):** fusión, tras z-score por lote, de 5 señales con pesos **(UCIQE 1; UIQM 1; colorfulness 0,5; nitidez Laplaciana 1; backscatter UDCP 1,5)**. Signos: −1 para las cuatro primeras y +1 para backscatter. Mayor TPI = más turbio. **Es relativo al lote y no está en NTU** [IEEE §III-B]; [CODE-TPI `METRIC_SIGNS`, `DEFAULT_WEIGHTS`].
- **Gancho de calibración:** `fit_ntu_calibration()` ajusta log(NTU) = a·TPI + b y requiere al menos 8–10 pares reales [CODE-TPI]. Aún no se ha usado con datos reales [GUION P10].
- **Restauración:** *oracle* (inversión exacta con los parámetros verdaderos, que da la cota superior) y *ciega* (UDCP con ω = 0,95, t₀ = 0,1, parche 15×15) [IEEE §III-C].

### 3.4 Detector y método bayesiano (Fase 3 / Producto 3) — *no iniciado*
- **Arquitectura base:** se elegirá entre **WA-YOLO** (atención CBAM) y **YSOOB** (encoder wavelet Haar MSWE) según el balance entre mAP y calibración [PROP pp.13, 17]. Aún no se ha comparado [GUION P6].
- **Método bayesiano:** **MC-Dropout** (Gal y Ghahramani), con **T pasadas estocásticas** y T fijado empíricamente según costo y calidad. Se descompone la incertidumbre en aleatoria y epistémica (Kendall y Gal) [PROP pp.13-14, 17]. MC-Dropout se prefiere a ensembles por el **cómputo embebido limitado del USV** [GUION P5].
- **Entrenamiento:** PyTorch, AdamW con LR cíclica y early stopping por mAP de validación, split **70/15/15** estratificado por clase, Python 3.12 [PROP pp.17-18].
- **Métricas y criterios de aceptación** [PROP p.22, Tabla 8.2]: **mAP@0.5 ≥ 70 %**, **mAP@0.5:0.95 ≥ 50 %**, **ECE ≤ 0,05**. Además se usan diagramas de confiabilidad y Wilcoxon (α = 0,05) frente a baselines deterministas [PROP pp.17-18].
- **Validación:** (a) controlada, con mAP y ECE en función de NTU simulado entre 5 y 450; (b) de campo, con turbidez natural [PROP pp.17-18].
- **Hardware:** cámara SJ11 con FOV de 154° tipo fisheye, H.264/H.265 sin RAW, por lo que se asume **8 bits**. Configuración: ISO fijo bajo, balance de blancos en luz de día, EV 0, corrección fisheye desactivada (se calibra con OpenCV) [CAM]. Plataforma de campo: el bote original está averiado; el sumergible RC fue rechazado; se compró un **bote de pesca con GPS** (994.375 COP), que llega el 3-nov-2026. La cámara iría amarrada a un cordel con carga de hasta 2 kg [IDX]; [S11]; [S12].

## 4. Flujo de datos de extremo a extremo

```mermaid
flowchart LR
  subgraph Captura
    A1[SJCAM SJ11 4K30, 8 bits, H.264<br/>0,5-3 m, <1,5 m/s, bote GPS] --> A2[Metadatos: GPS, hora, marea, ISO]
    S2[Sentinel-2 / Copernicus + MAGO<br/>turbidez superficial NTU/FNU] --> L
    P[Pecera: 3 entornos × 5 réplicas<br/>t desde agitación, turbidímetro/Secchi] --> L
  end
  A1 --> B1[Extracción 1 fps + filtro Var Laplaciano]
  B1 --> B2[Filtro frames no subacuáticos<br/>(necesario según IEEE §IV-A)]
  B2 --> C1[TPI: UCIQE, UIQM, colorfulness,<br/>nitidez, backscatter UDCP]
  C1 --> L[Calibración TPI→NTU<br/>fit_ntu_calibration]
  B2 --> D1[Anotación CVAT/COCO, 7 supercategorías, κ≥0,8]
  D1 --> D2[Aumentación Akkaynak-Treibitz<br/>β_c(NTU), B∞, d(x), 5-450 NTU + Albumentations]
  L --> D2
  D2 --> E1[Detector WA-YOLO o YSOOB + MC-Dropout<br/>T pasadas]
  E1 --> F1[Media de detecciones + varianza<br/>aleatoria vs. epistémica]
  F1 --> G1[Evaluación: mAP@0.5, mAP@0.5:0.95,<br/>ECE, diagramas de confiabilidad vs NTU]
  F1 --> H1[Decisión: planificador del USV<br/>evadir / reducir velocidad / ignorar]
```

- La cadena desde la captura hasta la anotación, la aumentación, el detector MC-Dropout y la evaluación está **[DOC]** en [PROP pp.15-18] y [RES].
- El **filtro de frames no subacuáticos** es **[DOC]** como necesidad: "field pipelines need a filter for non-underwater frames before turbidity estimation" [IEEE §IV-A]. Aún no está implementado.
- El nodo final de **decisión del planificador** es **[INF]**. La tesis afirma que la incertidumbre debe comunicarse "to the navigation planner" [PROP pp.1-2], pero **no define la política de decisión** (umbrales ni acciones). Es el punto natural de enganche de un sistema multiagente.

## 5. Resultados y estado actual

**No existen todavía resultados de detección: no hay mAP, ECE ni MC-Dropout entrenado.** Todo lo cuantitativo proviene de experimentos **sintéticos** de recuperabilidad y del proxy, hechos con 10 imágenes del dataset piloto × 13 niveles (5, 10, 25, 50, 75, 100, 150, 200, 250, 300, 350, 400 y 450 NTU) = 130 muestras [IEEE §III-D].

| Resultado | Valor | Fuente |
|---|---|---|
| Spearman TPI vs NTU objetivo | ρ = **+0,97** agrupado (0,966); ρ = +1,00 en las 10 imágenes | [IEEE Tab. Spearman]; [PROXY-JSON] |
| Spearman por componente | backscatter UDCP +0,98; nitidez −0,94; UCIQE −0,88; UIQM −0,88; **colorfulness −0,16 (no informativo)** | ídem |
| Quiebre oracle de 8 bits | SSIM < 0,95 en ≈**202 NTU**; PSNR < 30 dB en ≈**291 NTU** | [IEEE Fig. breakpoint] |
| Oracle de 12 bits | ≥ 38 dB y SSIM ≥ 0,957 hasta 450 NTU, de modo que **el límite es la precisión de captura y no la óptica** | [IEEE §IV-C, Tab. recov.] |
| PSNR/SSIM a 450 NTU | degradada 9,5 / 0,690; ciega 11,3 / 0,737; oracle 8 bits 16,9 / 0,748; oracle 12 bits 38,1 / 0,957 | [IEEE Tab. recoverability] |
| Restauración ciega (UDCP) | nunca supera 15,3 dB; **empeora la imagen a baja turbidez** (SSIM 0,71 vs 0,96 a 5 NTU); solo ayuda desde ~100–125 NTU; ganancia máxima de +4,4 dB a 200 NTU | [IEEE §IV-C] |
| Modo de falla del proxy | a 450 NTU el oracle 8 bits obtiene TPI −1,28, **menor (más "claro") que el original (−0,14) en 10/10 imágenes**; la ciega a 300 NTU también en 10/10 | [IEEE Tab. failure]; [PROXY-JSON partB] |
| Transmitancia azul a 450 NTU | ≈0,56 a 0,4 m y ≈0,003 a 4 m (menos de 1 nivel de gris en 8 bits) | [IEEE §III-A, §IV-C] |
| Proxy en frames fuera del agua | TPI entre −2,1 y −1,8, más bajo que cualquier frame subacuático (−0,9) | [IEEE §IV-A] |

**Estado del proyecto (nov-2026)** [GUION §7]; [S10–S12]; [IDX]:
- Completado: revisión de literatura, prototipo de aumentación, TPI, experimentos de recuperabilidad, revisión de la cámara, verificación con Sentinel-2.
- No iniciado: campañas de campo (bote retrasado ~2 meses, llegada el 3-nov-2026), anotación, Albumentations, selección de arquitectura, MC-Dropout y cálculo de mAP/ECE.
- El cronograma original preveía empezar el entrenamiento iterativo en **nov-2026**, el entrenamiento final en abr–may 2027 y la sustentación en **nov-2027** [PROP pp.23-24].
- Conclusión que el autor extrae: por encima de ~200–300 NTU con captura de 8 bits, "no hay algoritmo que salve la imagen", así que el detector debe poder decir "no estoy seguro" [GUION §7]; [IEEE §V-A].

## 6. Cuellos de botella, limitaciones y puntos de integración multiagente

### 6.1 Limitaciones explícitas [DOC]
1. **Física sin calibrar:** β_c(N), κ y la rampa d(x) son marcadores de posición, por lo que los quiebres de 200/290 NTU se moverán [IEEE §V-B]; [CODE-AUG].
2. **Datos sintéticos y circularidad:** las imágenes son de algas y kelp, no de puerto; la selección por TPI mínimo es circular; el proxy y la síntesis comparten la maquinaria UDCP [IEEE §IV-B, §V-B].
3. **El oracle es inalcanzable** en campo, y solo se probó un método ciego [IEEE §V-B].
4. **PSNR/SSIM ≠ detectabilidad:** no se sabe si el mAP sigue esas curvas [IEEE §V-B].
5. **Cámara de 8 bits** sin RAW (H.264/H.265) [CAM]; [IEEE §V-A].
6. **Logística:** bote retrasado, enfermedad en las semanas 7 y 10, El Niño 2026-27, falta de imágenes Sentinel-2 en oct–nov [S10–S12]; [HALL]; [GUION P12-13].
7. **Pecera:** tiene escala reducida, reflexiones del vidrio, luz artificial y repetibilidad limitada de la agitación [PECERA §Limitaciones].
8. **Cómputo embebido limitado en el USV**, motivo para preferir MC-Dropout frente a ensembles; el costo de las T pasadas se ajusta empíricamente [GUION P5]; [PROP p.17].
9. **Los proxies sin referencia premian el ruido:** "must not be used alone to judge a restoration" [IEEE §IV-D].

### 6.2 Puntos donde múltiples entidades autónomas podrían colaborar, negociar o repartir tareas

> **Aclaración del autor (19-nov-2026):** los entregables de la tesis son **solo tres productos**: el dataset curado, el algoritmo de aumentación Akkaynak–Treibitz y el modelo de detección bayesiano. La tesis **no** entrega un sistema de navegación ni de control del USV. Por eso los puntos #2, #4 y #6 de esta tabla (decisión a bordo, cómputo a bordo y varios vehículos) quedan **fuera de alcance**. La integración se centra en #3b (adjudicación de anotaciones), #7 (aumentación frente a datos reales) y #8 (control de calidad del pipeline); ver `03_propuesta_integracion.md` v2.

| # | Punto de integración | Qué dice el documento [DOC] | Propuesta multiagente [INF] |
|---|---|---|---|
| 1 | **Agente estimador de turbidez frente a un agente selector de modelo o estrategia** | El TPI estima la turbidez relativa; la restauración ciega **empeora** por debajo de ~100 NTU y ayuda poco por encima; el régimen de pérdida empieza en ~200–300 NTU [IEEE §IV-C, §V-A]. | Un agente "Turbidez" publica el NTU estimado y su confianza. Un agente "Percepción" negocia el modo: (a) < 100 NTU, detectar sin restaurar; (b) 100–200 NTU, restaurar con UDCP y luego detectar; (c) > 200–300 NTU, detectar con más pasadas T y umbrales conservadores, o declararse "ciego". Se trata de un **cambio de política según el contexto**. |
| 2 | **Decisión bajo incertidumbre: percepción frente a planificador** | La incertidumbre debe comunicarse al planificador de navegación; FP → maniobra innecesaria, FN → colisión; 3 nudos y 4,5 m [PROP pp.1-2, 7]. **No se define la política.** | Un agente "Navegación" recibe {clase, caja, confianza media, varianza aleatoria y epistémica} y negocia la acción (seguir, reducir velocidad, evadir, detenerse) con un presupuesto de riesgo. El agente "Seguridad" tiene veto. La alta incertidumbre **epistémica** indica que el modelo no conoce la escena (pedir datos o escalar); la alta **aleatoria** indica que el medio está degradado (reducir velocidad o esperar). Esta distinción está motivada en [PROP p.13]. |
| 3 | **Escalamiento a un humano (human-in-the-loop)** | El modelo debe "know when it does not know" [PROP p.2]; [GUION §13]. Solo hay escalamiento humano en la anotación: 4 anotadores más 1 revisor que adjudica, con κ ≥ 0,8 [PROP p.16]. | (a) En operación, un agente "Supervisor" escala al operador si ECE local o incertidumbre superan un umbral o si el TPI está fuera del rango calibrado. (b) En el dataset, varios **agentes anotadores** (o pre-anotadores) más un agente **adjudicador** que calcula κ y solo envía al humano los desacuerdos. Funciona como un consenso o votación. |
| 4 | **Asignación de cómputo a bordo** | Cómputo embebido limitado; T se elige por costo frente a calidad [PROP p.17]; [GUION P5]. YSOOB ≈58 FPS con 1,2 M parámetros [PROP p.5]. | Un agente "Recursos" decide T (número de pasadas), la resolución y la frecuencia de inferencia según la velocidad del bote, la turbidez y la batería. Puede descargar trabajo a una estación en tierra o a otro vehículo. Es una negociación de latencia frente a calidad de la incertidumbre. |
| 5 | **Fusión de fuentes de turbidez y de sensores** | Coexisten tres fuentes de turbidez: Sentinel-2 (superficial y escasa en oct–nov), TPI (relativo) y turbidímetro o Secchi (puntual) [PROP p.16]; [HALL]; [PECERA]. La literatura de USV de referencia usa ecosondas, GNSS e IMU [PROP p.4]. Hay un archivo bibliométrico de "Fusión sensorial e incertidumbre" [carpeta `Propuesta_prroyecto\Analisis bibliometrico`]. | Agentes "Satélite", "Visión-TPI" e "In situ" emiten estimaciones con incertidumbre. Un agente "Fusión" las concilia (por ejemplo, un promedio bayesiano ponderado por varianza) y detecta conflictos, como el caso de 10/10 imágenes en que el proxy calificó como más claras las reconstrucciones ruidosas. **[INF]:** también la fusión visión + sonar o ecosonda, que la tesis no aborda. |
| 6 | **Múltiples vehículos o campañas** | Al menos 4 campañas en varias zonas (portuaria, manglar, fondo rocoso y arenoso); la ventana de turbidez es estrecha (ago–sep) y hay riesgo de El Niño [PROP p.15]; [HALL]. | Agentes "Campaña" (uno por zona o bote) negocian qué zona muestrear según el pronóstico de turbidez (Sentinel-2/MAGO) y los huecos de cobertura por clase y nivel de NTU del dataset (objetivo: cubrir 5–450 NTU y las 7 supercategorías). En operación, varios USV comparten mapas de obstáculos y de turbidez. |
| 7 | **Generación de datos: aumentación frente a datos reales** | Si el rango alto de NTU queda sub-representado en campo, se complementa con la aumentación [GUION P12]. La aumentación aún no está calibrada [IEEE §V-B]. | Un agente "Curador" mide la distribución por clase y por NTU y pide al agente "Sintetizador" que rellene los niveles faltantes. Un agente "Validador" (FID, coherencia con el TPI) acepta o rechaza los lotes sintéticos. |
| 8 | **Control de calidad del pipeline** | Hace falta filtrar los frames fuera del agua; Var(Laplaciano) se usa como filtro de nitidez [IEEE §IV-A]; [PROP p.16]. | Una cadena de agentes filtradores (nitidez, "es subacuático", duplicados) con posibilidad de apelación o revisión humana. |

**Los 5 más prometedores para un demo sintético [INF]:** #2 (negociación entre percepción y navegación bajo incertidumbre), #1 (selección de estrategia según NTU), #3 (escalamiento a humano), #4 (asignación de cómputo y de T) y #5 (fusión de turbidez satélite + TPI + in situ).

## 7. Glosario para un demo sintético

**Turbidez y física**
- **NTU** (Nephelometric Turbidity Units, ISO 7027) [PROP p.12]. Rango de diseño **5–450 NTU** [PROP p.11]. Regímenes: **bajo 5–50**, **alto 200–450** [PROP p.15]. Niveles usados en los experimentos: {5, 10, 25, 50, 75, 100, 150, 200, 250, 300, 350, 400, 450} [IEEE §III-D]. **FNU** es la unidad satelital equivalente; el pico en la bahía es de 35–53 FNU en ago–sep [HALL].
- **Umbrales útiles [DOC, sintéticos]:** ~100–125 NTU, desde donde la restauración ciega empieza a ayudar; **~202 NTU**, donde SSIM < 0,95 (oracle 8 bits); **~291 NTU**, donde PSNR < 30 dB [IEEE].
- **I_c, J_c, β_c, B_c^∞, d(x), t_c = e^(−β_c·d)**: imagen observada, escena limpia, coeficiente de atenuación (m⁻¹), luz de velo, distancia cámara–objeto (m) y transmitancia. Canales c ∈ {R,G,B} [IEEE Ec. 1].
- **β⁰ = {R:0,28, G:0,06, B:0,03}**, **κ (k_scatter) = 0,0032**, **N₀ (ntu_floor) = 5**, **d_near = 0,4 m**, **d_far = 4,0 m** [CODE-AUG].
- **Mie scattering**, **backscatter** (retrodispersión), **veiling light** (luz de velo) [PROP p.12].

**Estimador de turbidez (nombres de variables del código)** [CODE-TPI]
- `uciqe`, `uiqm`, `colorfulness`, `sharpness` (varianza del Laplaciano), `backscatter_score` (1 − transmisión UDCP media, ω = 0,95), `veiling_light_r|g|b`, `turbidity_proxy_index` (TPI, z-score, sin unidades, positivo = más turbio). Funciones: `compute_all_metrics`, `add_turbidity_proxy_index`, `fit_ntu_calibration`, `synthesize_turbidity(image, target_ntu)`, `attenuation_coefficients`.
- **UDCP / DCP:** (underwater) dark channel prior. **Oracle / blind restoration** [IEEE §III-C].

**Detección e incertidumbre**
- **mAP@0.5** (umbral ≥ 70 %), **mAP@0.5:0.95** (≥ 50 %), **IoU**, **ECE** = Σ_m (|B_m|/N)·|acc(B_m) − conf(B_m)| con M bins (umbral ≤ 0,05), diagrama de confiabilidad [PROP pp.13-14, 22].
- **MC-Dropout**, **T** (número de pasadas estocásticas), **incertidumbre aleatoria** (del medio y el sensor, irreducible) frente a **epistémica** (del modelo, reducible con datos) [PROP pp.13-14].
- **WA-YOLO** (CBAM, mAP > 86 % en agua clara), **YSOOB** (MSWE con wavelet Haar, ~58 FPS, 1,2 M parámetros) [PROP pp.5, 13].
- **PSNR** (umbral "bueno" ≥ 30 dB), **SSIM** (≥ 0,95), **FID**, **κ de Cohen** (≥ 0,8), Wilcoxon con α = 0,05 [IEEE §III-D]; [PROP pp.14, 17-18].

**Clases del dataset (taxonomía objetivo, 7 supercategorías)** [PROP p.16]
1. `geology`: rocas, sedimentos
2. `flora`: algas, pastos marinos
3. `fauna`: peces, crustáceos, moluscos
4. `submerged_structures`: embarcaciones hundidas, pilotes, cadenas
5. `metals`: cables, chatarra
6. `plastics`: botellas, bolsas, redes, fragmentos
7. `other_waste`: madera, textiles, materiales mixtos

*Dataset piloto actual (no representativo):* Roboflow "Marine v1", COCO: `fish-seaweed` (supercategoría), `Spotty`, `blenny`, `conger`, `kelp`, `orange fish`, `paua`, `poly`, `red drift` [CODE `Marine.v1i.coco\train\_annotations.coco.json`].

**Plataforma y captura**
- **USV**; velocidad de referencia **3 nudos**; distancia crítica **4,5 m** [PROP p.7]. Captura a < 1,5 m/s y de 0,5 a 3 m de profundidad [PROP p.18].
- **SJCAM SJ11 Active:** 4K 3840×2160 a 30 fps, H.264/H.265, FOV 154°, 8 bits asumidos [CAM].
- Zonas: portuaria, manglar, fondo rocoso y arenoso; boca del **Canal del Dique** [PROP p.15]; [HALL]. Pecera: entornos `A/B/C`, réplicas 1–5, `t` en segundos desde la agitación, archivo con formato `envA_rep03_t045.jpg` [PECERA §6].
- Instituciones: **Armada de Colombia, COTECMAR, DIMAR, CIOH** [PROP pp.1, 18]; [HALL].

# 01 · Resumen teórico del curso de Sistemas Multiagentes (SMA)

**Rol:** Agente 1 (Investigador Teórico) · **Fuente:** carpeta `Sistemas Multiagentes\Material` (8 archivos).
**Convención:** cada sección cita su archivo fuente entre corchetes. Todo lo que no proviene del material se marca como **(complemento)**. Los nombres en **negrita** de la tabla final (sección 9) son los nombres canónicos que reutilizarán los demás entregables.

Abreviaturas de fuentes:

| Código | Archivo |
|---|---|
| [S1] | `Sistemas Multiagentes · Semana 1 (Plantilla UTB).pdf` |
| [S2] | `02 - Agentes, ambientes y especificación PEAS.pdf` |
| [S4] | `04 - Lenguajes de interacción, compromisos y protocolos.pdf` |
| [S5] | `05 - Coordinación, asignación de tareas y recursos.pdf` |
| [S6] | `06 · Simulación basada en agentes, verificación y sensibilidad.pdf` |
| [S7] | `07 - Aprendizaje por refuerzo multiagente.pdf` |
| [S10] | `Sistemas Multiagentes · Semana 10 · Patrones de orquestación multiagente.html` (diapositivas + notas del presentador) |
| [S11] | `Sistemas Multiagentes · Semana 11 · Workflows durables, estado y control humano.html` (diapositivas + notas del presentador) |

> Nota de cobertura: en la carpeta **no hay material de las semanas 3, 8 y 9**. La semana 3 (arquitecturas internas del agente) solo aparece anunciada en [S2, diap. 19] y referida en [S1, diap. 10]. El caso transversal del curso es la **logística portuaria de Cartagena** (camiones, barcazas, grúas; Contecar, Mamonal, Canal del Dique).

---

## 1. Paradigmas de SMA: agente, autonomía, ambientes y PEAS

**Fuentes: [S1], [S2]**

### 1.1 Definición de agente y autonomía [S1]
- **Agente:** entidad *situada* en un entorno, capaz de percibirlo mediante **sensores** y actuar sobre él mediante **actuadores**; su característica definitoria es la **autonomía** [S1, diap. 4].
- **Racionalidad limitada:** ninguna entidad tiene recursos infinitos; restricciones de **tiempo** (decisiones rápidas subóptimas), **memoria** e **incertidumbre** (observación parcial) [S1, diap. 4].
- **Cinco pilares de la agencia:** *autonomía* (estado interno y decisiones sin controlador central), *percepción* (BD, APIs, eventos), *acción* (escribir registros, enviar mensajes), *objetivos* (estados finales que guían la planificación) e *interacción* (protocolos de comunicación, negociación y resolución de conflictos) [S1, diap. 5].
- **Lo que NO es un agente (matriz de descarte):** componente (sin autonomía ni metas), servicio (reactivo, espera peticiones), bot (determinista sin adaptación), workflow (control de flujo predefinido externamente). Solo el "agente puro" reúne los 5 pilares con adaptación dinámica [S1, diap. 6]. "Varias llamadas a servicios no hacen un SMA"; "la autonomía no se hereda de encadenar prompts" [S1, diap. 2].
- **SMA vs. sistema distribuido:** el sistema distribuido tiene objetivo global centralizado y coordinación explícita y acoplada; el SMA tiene **objetivos locales distribuidos, posiblemente incompatibles**, cada agente maximiza su utilidad y la **coherencia global es emergente** [S1, diap. 7].
- **Dinámicas colectivas:** cooperación, competencia, coordinación (reglas y protocolos para gestionar dependencias y evitar colisiones) y **emergencia** (positiva: soluciones robustas; negativa: bloqueos mutuos, oscilaciones). La emergencia se controla midiendo **invariantes** [S1, diap. 8–9].
- **Evolución:** era clásica (90s–2010: FIPA, BDI, JADE, blackboard, ontologías rígidas; alta predictibilidad, baja flexibilidad) → sistemas *agentic* actuales (GenAI, **MCP** para herramientas, **A2A** para comunicación semántica). Cambia la flexibilidad y el *handoff* contextual; **permanecen** la gestión de estado e invariantes, los presupuestos (tokens) y la resiliencia (checkpoints) [S1, diap. 10–11].
- **Criterios para NO usar múltiples agentes:** existe un algoritmo determinista suficiente; objetivos idénticos (sin conflicto de intereses); sensibilidad extrema a la latencia [S1, diap. 12]. Mandato de **simplicidad**: "el número de agentes no es una medida de calidad"; los agentes son el último recurso para dominios de alta competencia e incertidumbre [S1, diap. 18]. Hipótesis arquitectónicas deben ser **refutables** (latencia, tasa de colisiones, tasa de éxito) [S1, diap. 17, 19].
- **Caso Cartagena:** tres soluciones — A: *solver* centralizado (eficiente pero punto único de fallo; asume obediencia); B: microservicios con router (escala, pero no resuelve conflicto de intereses); C: multiagente (negociación de ventanas, **subastas de espacios de acceso**, equilibrio emergente). El SMA se justifica solo si **resiliencia y privacidad comercial** superan el costo de complejidad [S1, diap. 13–15].
- **Riesgos:** personas (validación humana en entornos críticos), datos (filtración de secretos en la memoria del agente), infraestructura (bucles de mensajes → **backoff exponencial, circuit breaker, timeouts**) [S1, diap. 16].

### 1.2 Ambientes y sus propiedades [S2]
**Seis ejes de Russell y Norvig** [S2, diap. 5]: totalmente vs. parcialmente observable; determinista vs. estocástico; episódico vs. secuencial; estático vs. dinámico; discreto vs. continuo; agente único vs. multiagente.

**Qué exige cada propiedad al diseño** [S2, diap. 6]: *parcialmente observable → memoria* (estado interno persistente); *dinámico → tiempo real* (latencia y plazos); *estocástico o secuencial → cómputo* (lógica probabilística e historial). Más incertidumbre = más memoria, cómputo y costo por decisión.

**Estado local vs. compartido:** cada agente ve una porción del mundo con ruido y retardo; se necesitan protocolos que definan qué se comparte, cada cuánto y con qué prioridad [S2, diap. 7]. **Objetivos individuales vs. colectivos:** si chocan, se requiere una regla explícita — *prioridades fijas, negociación o subastas por tarea* [S2, diap. 8].

### 1.3 Especificación PEAS y contrato del agente [S2]
- **PEAS** = *Performance* (métricas calculables con datos ya registrados, no adjetivos), *Environment* (entidades y condiciones que el agente no controla), *Actuators* (interfaces concretas de acción), *Sensors* (canales con alcance, ruido y retardo) [S2, diap. 4]. Criterio del curso: **toda afirmación sobre un agente debe poder medirse o verificarse** [S2, diap. 2].
- **Ficha PEAS del caso portuario:** P = tiempo de permanencia del buque (min) y horas de grúa inactiva por turno; E = bahía, buques, patio, viento/lluvia; A = órdenes al control de grúas pórtico e instrucciones a tabletas de cuadrillas; S = GPS, RFID, anemómetros, reportes manuales [S2, diap. 14].
- **Invariantes:** propiedades que se cumplen siempre (condiciones absolutas, estados prohibidos, verificación continua en cada ciclo); **verificación antes de actuar**: si una invariante falla, la acción no se ejecuta [S2, diap. 9]. Ej.: descanso legal de cuadrillas [S2, diap. 15].
- **Supuestos y modo de fallo seguro (fail-safe):** fuera del rango de diseño las garantías dejan de aplicar; ante sensores caídos el agente abandona la optimización y protege hardware y datos [S2, diap. 10].
- **Frontera de autonomía (tres zonas):** autónoma, de **escalamiento** (riesgo alto, incertidumbre no modelada, conflicto de objetivos) y **prohibida** [S2, diap. 11]. Ej.: ráfagas > 60 km/h → el agente cede el control al protocolo de emergencia [S2, diap. 15].
- **Contrato del agente:** entradas/salidas formales (sensores y actuadores declarados, todo dato registrado) + compromiso técnico (invariantes, precisión mínima, latencia máxima) y condiciones en que deja de garantizarse [S2, diap. 12].
- **Errores frecuentes:** métricas incalculables, sensores ficticios, confundir restricción con objetivo ("no chocar" es invariante, no meta) [S2, diap. 16].

---

## 2. Arquitecturas de agentes: reactivas, deliberativas/BDI, híbridas

**Fuentes: [S2, diap. 19], [S1, diap. 10]** — el material de la semana 3 no está en la carpeta; lo que el curso dice explícitamente es breve:

- **Reactiva:** "decisiones tomadas sobre el estado actual mediante reglas de estímulo–respuesta" [S2, diap. 19]. El curso usa reglas locales reactivas como línea base fuerte, p. ej. *max-pressure* en semáforos: "regla local, reactiva y barata" [S7, diap. 17]; los *servicios* se describen como de naturaleza reactiva [S1, diap. 6].
- **Deliberativa:** "decisiones basadas en planificación, razonamiento y predicción" [S2, diap. 19].
- **BDI:** "arquitecturas cognitivas de creencias, deseos e intenciones" [S2, diap. 19]; ubicadas en la era clásica junto a FIPA y JADE [S1, diap. 10].
- **Con PEAS el agente se trató como caja negra**; la semana 3 "abre la caja negra" [S2, diap. 19].

**(complemento)** Caracterización estándar (Wooldridge; Russell y Norvig):
- *Reactivas* (p. ej., arquitectura de subsunción de Brooks): sin modelo simbólico del mundo; rápidas y robustas, pero sin planificación a largo plazo y difíciles de escalar en comportamientos complejos.
- *Deliberativas / BDI* (PRS, JACK, Jason/AgentSpeak): creencias = información del mundo; deseos = metas posibles; intenciones = metas a las que el agente se compromete con planes; ciclo percibir → revisar creencias → generar opciones → filtrar intenciones → ejecutar plan. Problema clásico: costo de deliberar en entornos dinámicos (equilibrio entre compromiso y reconsideración).
- *Híbridas* (TouringMachines, InteRRaP, 3T): capas horizontales o verticales que combinan una capa reactiva (respuesta rápida/seguridad) con una deliberativa (planificación) y, a veces, una social/cooperativa. Encaja con lo que el curso exige: invariantes y *fail-safe* reactivos [S2, diap. 9–10] por debajo de la planificación deliberativa.

---

## 3. Comunicación y coordinación

**Fuentes: [S4], [S5], [S10]**

### 3.1 Lenguajes de interacción, actos de habla y ACL/FIPA [S4]
- "Enviar texto sin estructura es adivinar, no coordinar": la coordinación requiere **marco semántico compartido** e **intenciones pragmáticas** claras (request, propose, confirm) [S4, diap. 2].
- **Anatomía del mensaje:** *performativa / acto comunicativo* (el verbo que define la intención), *ontología de dominio* (vocabulario compartido), *lenguaje de contenido* (JSON, XML, RDF) y metadatos de trazabilidad (`conversation-id`, `in-reply-to`) [S4, diap. 4].
- **Performativas FIPA:** `request` (delegar acción), `inform` (proposición que el emisor cree verdadera; sincroniza conocimiento), `propose` (propuesta condicionada; base de subastas y Contract Net), respuestas vinculantes `accept-proposal` / `reject-proposal` [S4, diap. 5]; manejo de errores con `refuse`, `failure` y `not-understood` — "el silencio es una ambigüedad crítica" [S4, diap. 10].
- **(complemento)** Fundamento teórico: teoría de actos de habla (Austin, Searle): locutivo/ilocutivo/perlocutivo; FIPA-ACL define precondiciones de factibilidad y efecto racional para cada acto; KQML es su antecesor.

### 3.2 Compromisos sociales [S4]
La interacción genera **contratos dinámicos**: (1) *condiciones de satisfacción* objetivas para saber si un compromiso se cumplió; (2) *consecuencias verificables*: el diálogo debe alterar el estado del sistema de forma observable [S4, diap. 6]. El **protocolo conceptual** (semántica y compromisos) es independiente del **protocolo de red** (HTTP, gRPC, WebSockets son intercambiables) [S4, diap. 11]. Síntesis: "semántica sobre sintaxis"; el curso es agnóstico a frameworks [S4, diap. 19].

### 3.3 Robustez de la comunicación [S4]
- **Idempotencia y deduplicación:** UUID por solicitud, verificación atómica del estado previo, persistencia de respuestas; correlación con `conversation-id`, números de secuencia y *timestamps* para descartar mensajes obsoletos [S4, diap. 9].
- **Timeouts** con rutinas de recuperación para evitar bloqueos indefinidos [S4, diap. 10].
- **Errores frecuentes:** diseñar solo el camino feliz, ofertas sin expiración, reutilizar IDs de mensaje como IDs de conversación, acoplar el protocolo a la red física [S4, diap. 16].
- **Herramientas en agentes LLM:** *function calling* (el modelo genera nombre + argumentos JSON; el host valida y ejecuta; el resultado vuelve como mensaje) [S4, diap. 17] y **MCP** (Host, Client, Server que expone herramientas, datos o prompts) [S4, diap. 18].

### 3.4 Coordinación [S5], [S10]
- "Un protocolo correcto no reparte nada por sí solo": **protocolo** = "hablar" (reglas de interacción); **mecanismo** = "decidir" (lógica que produce la asignación). *Mecanismo > protocolo* [S5, diap. 2].
- **Tres familias:** centralizada (solver global; eficiente, punto único de fallo), basada en mercado (subastas; precios sombra) y distribuida (consenso local; alta resiliencia) [S5, diap. 5].
- **Coordinación local sin autoridad central:** votación (mayoría/unanimidad asíncrona), **gossip** (convergencia por intercambios aleatorios entre vecinos), difusión por campos de potencial o **feromonas digitales** (estigmergia) [S5, diap. 9].
- En sistemas agentic, más agentes = más coordinación (mensajes, esperas, contexto repetido, integración y conflictos por recursos) [S10, diap. 2]; se separa la **capacidad de proponer** de la **autoridad para reservar** [S10, notas diap. 1, 4].

---

## 4. Protocolos de interacción

**Fuentes: [S4], [S5], [S10]**

- **Protocolo como máquina de estados finitos (FSM):** solo se aceptan mensajes coherentes con el estado actual (p. ej., propuestas únicamente en `esperando_propuestas`) y **toda conversación termina en un estado terminal** (éxito o fracaso controlado). Estados ejemplo: INICIO → ESPERANDO → ÉXITO/FALLO, con transiciones CFP, ACCEPT, TIMEOUT [S4, diap. 8].
- **Contract Net Protocol (CNP):** *iniciador* detecta la tarea y emite `cfp` a agentes capaces; *participantes* evalúan recursos y envían `propose`; el iniciador selecciona la mejor oferta por utilidad y adjudica con `accept-proposal` [S4, diap. 7]. Ejemplo Mamonal: despachadores (iniciadores) y transportadores (participantes) negocian volumen, origen y destino; CFP en JSON con `peso_carga`, `placa_vehiculo`, `hora_limite`, `prioridad`; fases solicitud → evaluación (BID) → adjudicación (OK) [S4, diap. 13–14]. **Resiliencia:** sin ACK antes del *timeout*, se **revoca la asignación y se reasigna a la segunda mejor oferta**, evitando carga "abandonada" [S4, diap. 15].
- **Cinco pruebas obligatorias de robustez del protocolo:** camino feliz, pérdida de oferta, timeout del iniciador, mensaje duplicado, oferta fuera de tiempo [S4, diap. 12].
- **Subastas** [S5, diap. 6]: inglesa (ascendente; transparente, comunicación prolongada), holandesa (descendente; muy rápida, para asignaciones críticas), primer precio en sobre cerrado (incentiva pujar por debajo del valor para obtener margen), **Vickrey / segundo precio** (la honestidad es estrategia dominante). El CNP es "cimiento" de subastas combinatorias y asignación dinámica [S4, diap. 20].
- **Negociación bilateral:** procesos iterativos con parámetros de *backoff* y *timeout* [S5, diap. 8].
- **Votación y gossip** como protocolos de consenso local [S5, diap. 9].
- **Consenso en orquestación LLM:** acuerdo bajo una regla (mayoría, unanimidad, autoridad), **no prueba de verdad**; definir empate y abstención; no es un protocolo de consenso distribuido tolerante a fallos [S10, diap. 12 y notas].
- **Contrato de mensaje** (sistemas agentic): `operación · emisor · destino · tipo · versión` + objetivo, restricciones, evidencia, plazo y resultado esperado; distinguir **propuesta, confirmación y rechazo**; rechazar mensajes incompletos o fuera de secuencia; conservar identificadores para correlación y deduplicación [S10, diap. 14].
- **(complemento)** Otros protocolos FIPA no citados en el material: FIPA-Request, FIPA-Query, Iterated Contract Net, English/Dutch Auction Interaction Protocols; protocolos de negociación de Rubinstein (ofertas alternadas) y Zeuthen.

---

## 5. Asignación de tareas y recursos

**Fuente: [S5]** (con apoyo de [S1], [S2], [S10])

- **Formulación del problema:** recursos escasos (CPU, ancho de banda, energía) con costos; tareas con dependencias (precedencia, workflows, *handoffs*); **capacidades heterogéneas** representadas por una **matriz de afinidad** agente×tarea; se pide formular con **restricciones y función objetivo** [S5, diap. 3–4].
- **Familias:** centralizada, de mercado (subastas) y distribuida (ver §3.4) [S5, diap. 5].
- **Teoría de juegos:** estrategias dominantes, **equilibrio de Nash**, **diseño de mecanismos veraces** (*incentive compatibility*) [S5, diap. 7].
- **Teoría cooperativa:** **formación de coaliciones** para tareas que superan capacidades individuales; **valor de Shapley** = reparto justo por contribución marginal promedio a todas las coaliciones [S5, diap. 8].
- **Cuatro métricas en conflicto:** eficiencia (utilidad total), **equidad** (Gini / max-min), estabilidad (resistencia a la deserción), costo de comunicación (bytes y latencia). Optimizar una degrada otras [S5, diap. 10].
- **Manipulación:** agentes egoístas que mienten sobre costos o capacidades; mitigación con **red teaming** (simular agentes adversarios) y mecanismos veraces [S5, diap. 11].
- **Metodología de comparación:** fijar variables (mismos agentes, red y carga), puntos de control para registrar la convergencia, perturbaciones controladas para medir resiliencia [S5, diap. 12].
- **Ejemplo microredes del Caribe:** recursos = energía solar; tareas = demanda de electrodomésticos/refrigeración; capacidades = paneles y profundidad de descarga de baterías. Ronda 1 normal vs. ronda 2 con frente nuboso (rebalanceo, *circuit breakers*). Resultado: centralizada = alta eficiencia en ronda 1 pero frágil y con latencia en ronda 2; **subasta distribuida** = menor eficiencia inicial, mayor estabilidad y equidad bajo perturbación [S5, diap. 13–15].
- **Errores:** comparar tareas distintas, ignorar la equidad, omitir costos de red, suponer honestidad incondicional [S5, diap. 16].
- **Asignación en orquestación agentic:** una **autoridad única de reserva** o control transaccional evita la doble asignación; el árbitro aplica una **regla visible** (p. ej., prioridad declarada del camión) y verifica la versión antes de escribir [S10, diap. 16, 18].
- **(complemento)** Formulaciones clásicas: problema de asignación (algoritmo húngaro), *generalized assignment problem*, subastas combinatorias con *winner determination* NP-difícil, mecanismo VCG.

---

## 6. Simulación basada en agentes, verificación y análisis de sensibilidad

**Fuente: [S6]**

- **Motivación:** una regla local puede producir un patrón que nadie programó... o uno que solo existe porque el modelo está mal; **la animación no los distingue** [S6, diap. 2].
- **Propósito, frontera y abstracción:** decidir si se busca **predecir, explicar o explorar**; el propósito dicta qué se incluye/excluye; documentar las decisiones [S6, diap. 4].
- **Protocolo ODD** (*Overview, Design concepts, Details*): propósito, entidades de estado y escalas; emergencia, adaptación, objetivos e interacción; inicialización, datos de entrada y submodelos. Funciona como *handoff* estructurado para revisión [S6, diap. 5].
- **Mesa 3:** `Agent` (estado y regla local con `step`), grilla/espacio (rectangular, red o continuo; actúa como *blackboard implícito*), planificador (*scheduler*: orden de activación) y `DataCollector` (métricas por paso; evidencia estructurada, no la animación) [S6, diap. 6–8].
- **Orden de activación:** secuencial (ventaja injusta a los primeros), aleatorio (mitiga sesgos), simultáneo (actualiza tras calcular todos los estados). "Si el resultado depende del orden, es un hallazgo del estudio" [S6, diap. 9].
- **Verificación vs. validación:** verificación = "¿construimos el modelo correctamente?" (código y lógica; precede a la validación); validación = "¿construimos el modelo correcto?" (contraste con datos empíricos) [S6, diap. 10].
- **Seis pruebas de verificación:** unitarias, de conservación (dinero/masa constantes), de casos límite, de ruido, de trazabilidad (seguir a un agente) y revisión de código cruzada. Si fallan, detener el análisis (como un *circuit breaker*) [S6, diap. 11–12].
- **Calibración:** verificación → calibración (ajuste de parámetros) → validación; evitar el **sobreajuste**; registrar cada ajuste como *checkpoint* auditable [S6, diap. 13].
- **Análisis de sensibilidad:** cuánto cambian los resultados ante variaciones de parámetros; modelo muy sensible → medir esos parámetros con precisión; poco sensible → puede simplificarse; ejecutar muchos escenarios [S6, diap. 14].
- **Monte Carlo con múltiples semillas (50+):** "una única ejecución es una anécdota"; reportar la distribución; **bandas de dispersión** (media + IC o desviación); banda estrecha = convergencia robusta, ancha = sensibilidad al azar [S6, diap. 15–16].
- **Caso Canal del Dique:** barcazas como agentes en un grafo de nodos; reglas de velocidad, adelantamiento y capacidad; colisiones con *backoff*; 50 semillas mostraron que las políticas estrictas se justifican por la reducción de la variabilidad de tiempos de viaje [S6, diap. 17–18].
- **Errores:** ejecución única, confundir validación con verificación, forzar parámetros, correlación como causalidad [S6, diap. 19].
- **(complemento)** Métodos formales de sensibilidad: OAT (uno a la vez), Morris (*screening*), Sobol (índices basados en varianza), muestreo por hipercubo latino; verificación formal de propiedades por *model checking* (p. ej., lógicas temporales).

---

## 7. Aprendizaje por refuerzo multiagente (MARL)

**Fuente: [S7]**

- **Ruptura de garantías clásicas:** Q-learning y gradiente de política suponen un entorno fijo; en SMA el entorno incluye a otros agentes que aprenden. Tres problemas: **no estacionariedad, observabilidad parcial y asignación de crédito** [S7, diap. 2].
- **Juego de Markov** (extensión del MDP a varios agentes): estados globales, observaciones locales, acciones conjuntas, transiciones estocásticas y recompensas por agente acopladas a las acciones de los demás [S7, diap. 3–4].
- **No estacionariedad — mitigación:** aprendizaje más lento o diferenciado (**WoLF**, *Win or Learn Fast*), crítico centralizado (CTDE), entrenar contra **oponentes pasados** (checkpoints) [S7, diap. 5].
- **Asignación de crédito:** sin medir la contribución marginal, algunos agentes aprenden a no hacer nada; **COMA** (línea base contrafactual), **VDN** y **QMIX** (descomponen el valor del equipo) [S7, diap. 6].
- **CTDE** (entrenamiento centralizado con ejecución descentralizada): en entrenamiento acceso al estado global y acciones de todos (crítico global); en ejecución cada actor decide con su observación local [S7, diap. 7].
- **Algoritmos CTDE:** **MADDPG** (actor por agente, crítico con acciones de todos; acciones continuas, cooperación/competencia mixta), **QMIX** (red mezcladora monótona; cooperativo, acciones discretas, SMAC), **MAPPO** (PPO con parámetros compartidos y crítico centralizado; línea base fuerte). Regla de elección: continuas o incentivos en conflicto → MADDPG; recompensa compartida y discretas → QMIX; equipo cooperativo que necesita línea base estable → MAPPO [S7, diap. 8].
- **Otras familias:** aprendizaje independiente (**IQL**, **IPPO** — rinde cerca de MAPPO en SMAC); factorización de valor (VDN, QTRAN, QPLEX, Weighted QMIX); crítico centralizado (COMA, MATD3, FACMAC); actualización secuencial (HAPPO/HATRPO, MAT); comunicación aprendida (CommNet, DIAL/RIAL, TarMAC); juegos competitivos (PSRO, NFSP, CFR) [S7, diap. 9–10].
- **Diseño de recompensas:** individuales (empujan a competir), compartidas (alinean pero agravan el crédito), **reward shaping** (señales intermedias; riesgo de **reward hacking**); revisar trayectorias y hacer *red teaming* [S7, diap. 11].
- **Self-play y métodos poblacionales:** entrenar contra copias y checkpoints pasados genera currículo automático y evita sobreajuste a un rival (liga de AlphaStar) [S7, diap. 12].
- **Evaluación rigurosa:** políticas de prueba diversas (heurísticas, aleatorias, otras semillas), registro de costo computacional y respeto del *timeout*, robustez en condiciones no vistas; **5+ semillas por configuración**, reportar media y varianza, pasos de entorno totales, tiempo de reloj y memoria; **mismo presupuesto de pasos** para cada algoritmo [S7, diap. 13–14].
- **Caso semáforos (SUMO-RL / PettingZoo):** cada intersección es un agente (observa fase, densidad, colas; acción = próxima fase verde; recompensa = menor espera acumulada). QMIX logra "ondas verdes" con inferencia del orden de ms; líneas base: tiempo fijo y **max-pressure** (exigente). La ventaja de QMIX solo cuenta si supera a max-pressure con el mismo protocolo y varias semillas [S7, diap. 15–17, 19].
- **Errores:** reportar solo la mejor semilla, evaluar contra la política de entrenamiento, atribuir a RL lo que logra una heurística, alterar recompensas sin registrarlo [S7, diap. 18].

---

## 8. Orquestación multiagente (semana 10) y workflows durables, estado y control humano (semana 11)

### 8.1 Patrones de orquestación multiagente [S10]
Objetivo: elegir y justificar una **topología** relacionando cada patrón con una dependencia del problema, precisando quién decide, quién actúa y quién escribe estado, y definiendo **presupuesto, parada y recuperación**. "Una topología se justifica por su comportamiento, no por su número de roles" [S10, diap. 3]. Los roles se definen por responsabilidad y acceso (no por "personalidad" en el prompt) [S10, diap. 4 y notas].

| Patrón | Idea según el curso | Riesgo / costo a revisar |
|---|---|---|
| **Pipeline** | Etapas con orden conocido; cada etapa recibe salida validada; la validación **bloquea** ante datos faltantes, no los inventa [S10, diap. 5] | Latencia acumulada; omisión temprana que se propaga |
| **Supervisor** | Especialistas proponen en paralelo; una autoridad integra, verifica (exclusividad, prioridades, evidencia) y publica o escala [S10, diap. 6] | Cuello de botella / punto único de fallo |
| **Router** | Catálogo de destinos + política de selección (reglas, clasificador o modelo); ruta explícita de **clarificación** si la entrada es ambigua [S10, diap. 7] | Clasificación errónea; casos fuera de catálogo |
| **Handoff** | Cesión del **control activo** con contexto suficiente (ID de operación, objetivo, restricciones, evidencia, motivo, receptor) y devolución; consultar una herramienta no es handoff [S10, diap. 8] | Dos roles creyendo tener el control; ciclos de devolución |
| **Map–reduce** | Particionar, resolver en paralelo, agregar; *reduce* aplica restricciones globales y maneja ausencias/duplicados; separar cálculo paralelo de efectos [S10, diap. 9] | Concatenar planes pierde conflictos globales |
| **Blackboard** | Estado compartido con **versión, procedencia y vigencia**; separar observaciones, propuestas y decisiones; el escritor rechaza escrituras sobre versiones viejas [S10, diap. 10] | Inconsistencia, contaminación de contexto, ruido |
| **Debate (generador–crítico)** | El crítico señala una restricción violada con evidencia; la corrección se verifica con prueba externa; máximo de rondas y escalamiento [S10, diap. 11] | Rondas sin convergencia, gasto sin progreso |
| **Consenso** | Acuerdo bajo regla (mayoría, unanimidad, autoridad); no valida el mundo [S10, diap. 12] | Errores correlacionados (misma telemetría errónea) |

- **Selección por dependencias** [S10, diap. 13]: etapas conocidas → pipeline; especialidades + decisión global → supervisor; tipos de entrada distintos → router/handoff; subtareas particionables → map–reduce; datos comunes actualizados → blackboard; revisión con criterios → debate/consenso. Los patrones se combinan; preferir la elección más simple que satisfaga las restricciones.
- **Contrato de mensaje** (ver §4) [S10, diap. 14].
- **Presupuesto y parada como arquitectura** [S10, diap. 15]: llamadas y rondas → detener y devolver estado parcial; tiempo total y por agente → cancelar o escalar; costo/contexto → reducir tareas opcionales; transferencias → bloquear ciclos. Presupuesto **global**, no solo por agente; una salida parcial no es éxito.
- **Fallos de coordinación** [S10, diap. 16]: doble asignación → autoridad única o control transaccional; respuesta tardía → vigencia y descarte; especialista ausente → política de degradación; debate repetitivo → parada y escalamiento; **mensaje contaminado** → límite de confianza y validación. "Un timeout no permite asumir que una acción externa nunca ocurrió".
- **Caso Cartagena** [S10, diap. 17–18]: plan factible con reservas verificadas y pendientes explícitos; "la menor espera no justifica violar una restricción de seguridad". Resolución de conflicto G1/turno T: detectar solapamiento → aplicar regla visible → verificar versión antes de escribir → registrar y notificar → replanificar.
- **Comparación justa con agente único** [S10, diap. 19]: mismas entradas, herramientas y permisos, **presupuesto total comparable**, mismos criterios de éxito, repeticiones y fallos incluidos. Tres preguntas antes de añadir un agente: ¿qué responsabilidad distinta aporta?, ¿cómo se integra y quién decide?, ¿qué mejora demuestra frente a la línea base y con qué costo? [S10, diap. 22].
- Referencias del curso: LangGraph (patrones), LangChain (handoffs), *Building effective agents* (Anthropic), Du et al. (*Multiagent Debate*), Wu et al. (AutoGen) [S10, diap. 23].

### 8.2 Workflows durables, estado y control humano [S11]
Problema guía: "¿cómo continuar un proceso sin repetir una acción peligrosa?"; **un timeout significa resultado desconocido, no necesariamente fracaso** [S11, diap. 1–2].

- **Tres registros distintos:** estado del dominio (¿qué es cierto para el negocio?), historial de ejecución (¿qué eventos ocurrieron?), contexto conversacional (¿qué necesita interpretar el agente?). "Persistir un chat no lo convierte en base transaccional" [S11, diap. 4].
- **Máquina de estados con guardas:** documentos pendientes → validados → aprobados → pago confirmado → liberación; cada transición exige una **guarda** verificable (campos completos; identidad autorizada y versión vigente; resultado externo reconciliado; permiso y pago aceptados) [S11, diap. 5].
- **Checkpoint:** punto persistido con alcance; **no borra un efecto externo** (ventana crítica entre efecto y persistencia); la recuperación consulta la intención y persiste el resultado [S11, diap. 6].
- **Mecanismos de recuperación:** historial y *replay* (Temporal; respetar determinismo), estado y checkpoints (LangGraph; saber dónde reinicia un nodo), servicio externo (deduplicar o consultar intención estable). No son APIs equivalentes [S11, diap. 7].
- **Recuperación tras respuesta perdida:** intención estable (K-17) → consulta → contraste → registro con referencia externa [S11, diap. 8].
- **Reintentos con presupuesto:** máximo de intentos, **backoff con jitter**; clasificar errores (una entrada inválida no se arregla reintentando) [S11, diap. 9].
- **Circuit breaker:** cerrado → abierto tras N fallos → semiabierto (prueba limitada) → cerrado; no prueba que la operación pendiente fracasó [S11, diap. 10].
- **Idempotencia:** clave que representa una **intención**; el receptor guarda clave y resultado de forma atómica y devuelve el resultado previo ante repetición (ej. Stripe como proveedor, no regla universal) [S11, diap. 11].
- **Sagas:** pasos con **compensación de significado de negocio** (cancelar reserva, anular factura, reembolsar); no es rollback atómico; la compensación puede fallar y dejar pendientes; pasos irreversibles → escalamiento [S11, diap. 12–13].
- **Concurrencia optimista:** cada escritura exige la versión leída; si cambió, se rechaza y se relee/recalcula; nunca sobrescribir en silencio [S11, diap. 14].
- **Control humano (HITL):** la aprobación se **liga a una acción y versión concretas**; si los datos cambian durante la pausa, la aprobación anterior no autoriza la nueva versión; se registran identidad, decisión y versión; se distinguen aprobar, editar, rechazar y pedir información [S11, diap. 15]. **Pausa durable con vencimiento**: aprobación válida → reverificar; rechazo → cerrar o compensar; vence plazo → notificar y escalar **sin ejecutar** ("el silencio no es aprobación"); reinicio → recuperar solicitud; decisión duplicada → aplicar una y registrar [S11, diap. 16].
- **Caso aduanero simulado** (documentos → permisos → cálculo → pago → liberación) y **tabla evento–respuesta** de fallos inyectados: red antes de pagar → reintento limitado; respuesta perdida tras pagar → consulta/deduplicación; caída en espera de aprobación → recuperar pausa; cambio concurrente → rechazar escritura antigua; compensación fallida → pendiente y escalamiento [S11, diap. 17–18].
- **Laboratorio de inyección de fallos** (ingeniería del caos controlada): definir estados, invariantes y registro externo; línea base sin fallos; inyectar caída, timeout y reinicio en fronteras; comparar esperado vs. observado [S11, diap. 19]. **Reconciliación** de evidencia local y externa por expediente, intención y referencia externa [S11, diap. 20].
- **Cierre:** la durabilidad exige controlar efectos; preferir afirmaciones limitadas ("recupera estos fallos probados y deduplica esta intención bajo el contrato verificado del servicio") a "exactamente una vez" [S11, diap. 21 y notas]. Referencias: Temporal (Event History, Activity Execution, Retry Policies, Saga), LangGraph (Persistence, Interrupts), Microsoft (Circuit Breaker), Stripe (Idempotent requests) [S11, diap. 22].

---

## 9. Catálogo de técnicas

Nombres canónicos y estables (usar tal cual en otros entregables).

| Técnica | Semana/archivo fuente | Qué resuelve | Requisitos para aplicarla |
|---|---|---|---|
| **Criterios de descarte de SMA** | S1 · Semana 1 (Plantilla UTB) | Decidir si un problema justifica múltiples agentes frente a script, router o solver | Conocer si hay algoritmo determinista, conflicto de intereses y tolerancia a latencia; hipótesis refutables con métricas |
| **Especificación PEAS** | S2 · 02 Agentes, ambientes y PEAS | Eliminar la vaguedad en qué mide, dónde opera, qué hace y qué percibe el agente | Métricas calculables con datos registrados; sensores y actuadores existentes en la infraestructura |
| **Clasificación del entorno (6 ejes)** | S2 | Derivar requisitos de memoria, tiempo real y cómputo | Análisis del dominio en los ejes de Russell y Norvig |
| **Invariantes de seguridad** | S1, S2, S11 | Garantizar propiedades que nunca se violan; verificar antes de actuar | Propiedades formales comprobables en cada ciclo y bloqueo de la acción si fallan |
| **Frontera de autonomía** | S2 | Delimitar qué decide el agente, qué escala y qué tiene prohibido | Zonas autónoma/escalamiento/prohibida con umbrales explícitos y un humano o protocolo receptor |
| **Contrato del agente** | S2 | Integrar el agente con garantías explícitas | Interfaz E/S declarada, registro de datos, precisión y latencia comprometidas, condiciones de no garantía |
| **Modo de fallo seguro (fail-safe)** | S2 | Proteger hardware y datos fuera del rango de diseño | Detección de sensores caídos o alertas; acción segura predefinida |
| **Arquitectura reactiva** | S2 (anuncio sem. 3), S7 | Respuesta rápida por reglas estímulo–respuesta | Reglas sobre el estado actual; entorno donde no se requiere planificación larga (detalle: complemento) |
| **Arquitectura deliberativa / BDI** | S1, S2 (anuncio sem. 3) | Decisiones por planificación, razonamiento y predicción (creencias, deseos, intenciones) | Modelo del mundo, metas y biblioteca de planes; tiempo para deliberar (detalle: complemento) |
| **Arquitectura híbrida** | (complemento) | Combinar reacción rápida y planificación | Capas reactiva y deliberativa con arbitraje entre ellas |
| **Mensaje ACL con performativas FIPA** | S4 · 04 Lenguajes de interacción | Comunicación sin ambigüedad semántica e intención explícita | Ontología compartida, lenguaje de contenido estructurado, `conversation-id`/`in-reply-to` |
| **Compromisos sociales** | S4 | Hacer verificable el cumplimiento de lo acordado | Condiciones de satisfacción objetivas y consecuencias observables en el estado |
| **Protocolo como máquina de estados (FSM)** | S4, S11 | Conversaciones que siempre terminan y rechazan mensajes fuera de estado | Estados, transiciones válidas y estados terminales de éxito/fallo; timeouts |
| **Contract Net Protocol (CNP)** | S4, S5 | Adjudicar tareas a participantes capaces mediante ofertas | Roles iniciador/participante, `cfp`/`propose`/`accept-proposal`, criterio de utilidad, plazos y reasignación |
| **Idempotencia y deduplicación de mensajes** | S4, S10 | Evitar efectos duplicados por reintentos o duplicados de red | UUID por solicitud, verificación atómica, respuestas persistidas, IDs de correlación y secuencia |
| **Timeouts y rechazos explícitos** | S4, S10 | Evitar bloqueos indefinidos y silencios ambiguos | Temporizadores, flujos de excepción y performativas `refuse`/`failure`/`not-understood` |
| **Pruebas de robustez de protocolo** | S4 | Validar el protocolo antes de producción | Escenarios: camino feliz, pérdida de oferta, timeout del iniciador, duplicado, oferta tardía |
| **Function calling** | S4 | Que un agente LLM invoque herramientas externas | Esquema de función, validación de argumentos y ejecución en el host |
| **Model Context Protocol (MCP)** | S1, S4 | Estandarizar descubrimiento y uso de herramientas y datos | Host, cliente MCP y servidores que expongan herramientas/datos/prompts |
| **Asignación centralizada (solver global)** | S1, S5 | Asignación óptima con visión total | Información completa y agentes obedientes; aceptar punto único de fallo |
| **Subastas (inglesa, holandesa, primer precio, Vickrey)** | S1, S5 | Asignar recursos escasos de forma descentralizada por precios | Bienes/servicios definidos, reglas de puja y pago, valoraciones privadas de los agentes |
| **Diseño de mecanismos veraces** | S5 | Que decir la verdad sea racionalmente ventajoso (incentive compatibility) | Modelo de utilidades y estrategias; regla de pagos (p. ej., segundo precio) |
| **Negociación bilateral** | S5 | Acuerdos entre pares mediante ofertas iterativas | Protocolo de ofertas con backoff y timeout; espacio de acuerdos |
| **Formación de coaliciones (valor de Shapley)** | S5 | Agrupar agentes para tareas mayores y repartir el beneficio con justicia | Función de valor de coalición; cálculo de contribuciones marginales |
| **Consenso local (votación, gossip, feromonas digitales)** | S5 | Coordinación sin autoridad central y resiliente | Topología de vecinos, regla de votación o actualización, tiempo de convergencia |
| **Métricas de trade-off (eficiencia, equidad, estabilidad, costo de comunicación)** | S5 | Evaluar mecanismos de forma balanceada | Medir utilidad total, Gini/max-min, deserción, bytes y latencia con la misma carga |
| **Red teaming** | S5, S7 | Descubrir manipulación, trampas y reward hacking | Agentes adversarios simulados y casos de prueba hostiles |
| **Protocolo ODD** | S6 · 06 Simulación basada en agentes | Documentar modelos con supuestos explícitos y revisables | Propósito, entidades, escalas, conceptos de diseño, inicialización, datos y submodelos |
| **Simulación basada en agentes (Mesa)** | S6 | Estudiar comportamiento emergente y dinámico | Clases Agent, espacio/grilla, scheduler con orden de activación definido, DataCollector |
| **Verificación de modelos (6 pruebas)** | S6 | Asegurar que el modelo se implementó correctamente | Pruebas unitarias, de conservación, casos límite, ruido, trazabilidad y revisión de código |
| **Calibración y validación** | S6 | Ajustar parámetros y contrastar con la realidad sin sobreajustar | Datos empíricos; registro auditable de cada ajuste; verificación previa |
| **Análisis de sensibilidad** | S6 | Medir la robustez ante variaciones de parámetros | Barrido de parámetros con muchos escenarios y múltiples semillas |
| **Monte Carlo multisemilla con bandas de dispersión** | S6, S7 | Cuantificar la incertidumbre estocástica | 50+ semillas en ABM (5+ por configuración en MARL); reportar media y dispersión |
| **Juego de Markov** | S7 · 07 Aprendizaje por refuerzo multiagente | Formalizar problemas de aprendizaje con varios agentes | Estados globales, observaciones locales, acciones conjuntas, transiciones y recompensas |
| **Aprendizaje independiente (IQL / IPPO)** | S7 | Línea base simple de MARL | Cada agente con su propio aprendiz; aceptar no estacionariedad |
| **CTDE (entrenamiento centralizado, ejecución descentralizada)** | S7 | Mitigar no estacionariedad manteniendo ejecución local | Acceso al estado global en entrenamiento; observaciones locales en ejecución |
| **MADDPG** | S7 | MARL con acciones continuas o incentivos en conflicto | Actor por agente y crítico con observaciones y acciones de todos |
| **QMIX (factorización de valor)** | S7 | Asignación de crédito en equipos cooperativos con acciones discretas | Recompensa compartida; red mezcladora monótona |
| **MAPPO** | S7 | Línea base cooperativa estable | PPO con parámetros compartidos y crítico centralizado |
| **COMA (ventaja contrafactual)** | S7 | Asignación de crédito por agente | Crítico centralizado y línea base contrafactual |
| **Reward shaping** | S7 | Acelerar el aprendizaje con señales intermedias | Señales alineadas con la meta; revisión de trayectorias contra reward hacking |
| **Self-play y entrenamiento poblacional** | S7 | Evitar sobreajuste a un oponente; currículo automático | Checkpoints periódicos y población de oponentes muestreables |
| **Evaluación rigurosa con línea base fuerte** | S7, S10 | Atribuir correctamente la mejora al método | Línea base no-RL o agente único competente, mismo presupuesto, varias semillas, escenarios no vistos |
| **Pipeline** | S10 · Semana 10 Patrones de orquestación | Tareas con etapas en orden conocido | Salida validable por etapa y bloqueo ante datos faltantes |
| **Supervisor** | S10 | Integrar especialistas bajo una decisión global | Autoridad única, verificación del conjunto, política de escalamiento |
| **Router** | S10 | Dirigir cada entrada a la rama adecuada | Catálogo de destinos, política de clasificación y ruta de clarificación |
| **Handoff** | S1, S10 | Ceder el control activo a un especialista con contexto | ID de operación, objetivo, restricciones, evidencia, motivo, receptor, devolución y límite de cesiones |
| **Map–reduce** | S10 | Paralelizar subtareas particionables y agregarlas | Contrato común por partición; reduce con restricciones globales y política de ausencias |
| **Blackboard (estado compartido versionado)** | S1, S6, S10 | Compartir datos comunes actualizados entre agentes | Versión, procedencia y vigencia por dato; contrato de escritura; separar propuestas de decisiones |
| **Debate (generador–crítico)** | S10 | Mejorar resultados con crítica basada en criterios | Criterio observable, verificación externa, máximo de rondas y escalamiento |
| **Consenso por regla** | S10 | Elegir entre propuestas según una regla de acuerdo | Regla definida (mayoría/unanimidad/autoridad), empate y abstención; validación externa aparte |
| **Contrato de mensaje** | S10 | Coordinar sin interpretar conversaciones completas | Campos operación·emisor·destino·tipo·versión; distinguir propuesta/confirmación/rechazo |
| **Presupuesto y criterio de parada** | S1, S10 | Evitar gasto sin control y ciclos sin progreso | Límites globales de llamadas, rondas, tiempo, costo y transferencias; respuesta definida al alcanzarlos |
| **Autoridad única de reserva / arbitraje con regla visible** | S10 | Evitar doble asignación de recursos compartidos | Regla de prioridad declarada antes de arbitrar; verificar versión antes de escribir |
| **Máquina de estados con guardas** | S11 · Semana 11 Workflows durables | Impedir avances ilegales en procesos largos | Estados de negocio y guardas basadas en hechos verificables |
| **Checkpointing** | S1, S6, S7, S11 | Recuperar el estado persistido tras una caída | Almacenamiento durable; conocer dónde reinicia cada nodo y sus efectos |
| **Historial de eventos y replay** | S11 | Reconstruir la ejecución a partir de eventos | Motor durable (p. ej., Temporal) y código compatible con su determinismo |
| **Reintentos con backoff y jitter** | S1, S5, S6, S11 | Superar errores temporales sin saturar servicios | Clasificación de errores, máximo de intentos/tiempo/costo, condición de salida |
| **Circuit breaker** | S1, S5, S11 | Dejar de llamar a una dependencia degradada | Umbral de fallos, tiempo de espera, prueba semiabierta, estado visible |
| **Clave de idempotencia** | S4, S11 | Repetir una operación sin duplicar su efecto | Clave estable por intención y receptor que la guarde atómicamente con el resultado |
| **Saga con compensación** | S11 | Deshacer semánticamente pasos confirmados de un proceso distribuido | Compensación definida por paso, registro de pasos y pendientes, política para pasos irreversibles |
| **Control de concurrencia optimista (versionado)** | S10, S11 | Evitar sobrescrituras silenciosas entre escritores concurrentes | Versión leída en cada escritura; rechazo y recálculo si cambió |
| **Aprobación humana ligada a versión (HITL)** | S1, S2, S11 | Control humano sobre acciones críticas o de alto impacto | Propuesta persistida con versión; identidad autorizada; reverificación antes de ejecutar |
| **Pausa durable con vencimiento** | S11 | Esperas humanas largas sin ejecutar por silencio | Persistencia de la solicitud, plazo declarado, escalamiento y manejo de duplicados |
| **Reconciliación de efectos externos** | S11 | Resolver resultados desconocidos tras timeouts | Identificador de intención y referencia externa consultable en el servicio |
| **Inyección controlada de fallos** | S4, S10, S11 | Demostrar recuperación con evidencia | Tabla evento–respuesta, invariantes, línea base sin fallos, registro externo simulado |

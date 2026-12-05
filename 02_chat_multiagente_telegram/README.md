# Chat grupal multiagente

Seis agentes con personalidad propia conversan en un chat grupal sobre el tema que se les proponga. Corre sobre **Gemma** en Google Colab, consulta la **web** antes de opinar y puede operar dentro del propio notebook o en un **grupo real de Telegram**.

El turno de palabra no sigue un orden fijo: se **subasta** en cada paso, y los agentes se apoyan en fuentes de internet sin citarlas como en un informe.

> Proyecto del curso *Sistemas Multiagentes* (UTB). Evolución de `debate_agentes.py`, un debate a dos voces sobre Ollama.

---

## Contenido

- [Características](#características)
- [Arquitectura](#arquitectura)
- [Requisitos](#requisitos)
- [Inicio rápido](#inicio-rápido)
- [Telegram](#telegram)
- [Configuración](#configuración)
- [Personalización](#personalización)
- [Métricas y exportación](#métricas-y-exportación)
- [Fundamentos de diseño](#fundamentos-de-diseño)
- [Limitaciones](#limitaciones)
- [Solución de problemas](#solución-de-problemas)
- [Estructura del repositorio](#estructura-del-repositorio)

---

## Características

- **Más de dos agentes, sin bandos.** Seis perfiles (periodista de datos, ingeniero, socióloga, emprendedor, abogada, filósofo) más un coordinador. Cada uno aporta desde su oficio, no desde una postura.
- **Turno por subasta.** Cada agente puja según su afinidad con el tema, si lo nombraron y cuánto lleva callado; el coordinador adjudica al mejor postor.
- **Datos de internet.** Búsqueda en DuckDuckGo con respaldo en Wikipedia. Las fuentes se guardan en un registro compartido y cada dato citado se verifica contra él.
- **Posturas distintas por tema.** Al abrir cada conversación se reparte una inclinación a cada agente (a favor, en contra, con matices, con dudas) y se le pide argumentarla desde su oficio, de modo que el desacuerdo no depende de que el modelo lo improvise.
- **Tono de chat.** Mensajes cortos, sin listas ni muletillas de ensayo, y un lazo de control simétrico que baja el tono si la conversación se polariza y frena el consenso por cortesía si todos se dan la razón.
- **Telegram real.** Cada agente puede ser un bot distinto en el grupo, y las personas del grupo pueden escribirles y recibir respuesta.
- **Auditable.** Cada mensaje conserva performativa, UUID, hilo y citas; la bitácora de pujas y el registro de fuentes se exportan junto con la conversación.

## Arquitectura

```mermaid
flowchart LR
    H["Personas del grupo"] -->|mensajes| C["Canal"]
    C -->|nuevos mensajes| K["Coordinador"]
    K -->|"cfp: abre el turno"| A["Agentes (6)"]
    A -->|"propose: puja"| K
    K -->|"accept-proposal: adjudica"| G["Agente ganador"]
    G -->|consulta| W["Sensor web"]
    W -->|"fuentes numeradas"| R["Registro de fuentes"]
    G -->|"redacta y verifica"| V["Invariantes I1 a I6"]
    V -->|publica| C
```

| Componente | Responsabilidad |
|---|---|
| `Agente` | Percibe el chat, puja, reúne evidencia, redacta y **verifica antes de publicar** |
| `Coordinador` | Emite el `cfp`, adjudica el turno y reencuadra la charla cada cierto tiempo |
| `ChatGrupal` | Entorno compartido: lista de mensajes *append-only* con deduplicación por UUID |
| `RegistroFuentes` | Estado compartido: fuentes numeradas, disponibles para todos los agentes |
| `Canal` | Desacopla la lógica de los agentes del medio: `CanalNotebook` o `CanalTelegram` |

**Función de utilidad de la puja**

| Término | Peso | Efecto |
|---|---|---|
| Afinidad con el tema | +0.40 | Eficiencia: habla quien más tiene que aportar |
| Lo acaban de nombrar | +0.25 | Reactividad |
| Tiempo en silencio | +0.20 | Equidad: nadie desaparece |
| Discrepancia con el último que habló | +0.15 | Los desacuerdos se encuentran en vez de quedar en silencio |
| Saturación reciente | −0.35 | Anti-monopolio |
| Ruido aleatorio | +0 a 0.15 | Evita empates y bucles |

## Requisitos

- **Google Colab** con GPU.
- **Cuenta de Hugging Face** con la licencia de Gemma aceptada (los modelos son *gated*) y un token de lectura.
- Para Telegram: al menos un bot creado con [@BotFather](https://t.me/BotFather).

**Modelo según la GPU** (pesos en bfloat16):

| GPU de Colab | Modelo recomendado | Pesos |
|---|---|---|
| L4 (24 GB) | `google/gemma-3-4b-it` | 9 GB |
| A100 | `google/gemma-3-12b-it` | 24 GB |
| A100 con `CUANTIZAR_4BIT = True` | `google/gemma-3-27b-it` | ~15 GB |
| G4 (96 GB) | `google/gemma-3-27b-it` | 54 GB |

> **T4:** no soporta bfloat16 de forma nativa y Gemma 3 puede producir salidas corruptas en float16. **TPU:** no compatible; el notebook usa PyTorch con CUDA.

La licencia se acepta **por modelo** en `huggingface.co/google/<modelo>`: tener acceso al 4B no da acceso al 27B.

## Inicio rápido

1. Sube `chat_multiagente_telegram.ipynb` a [Colab](https://colab.research.google.com) y selecciona la GPU en *Entorno de ejecución → Cambiar tipo de entorno de ejecución*.
2. Guarda el token de Hugging Face en **Secretos** (🔑) con el nombre `HF_TOKEN` y activa *Acceso al notebook*.
3. Ajusta `MODELO` en la celda de configuración según la tabla anterior.
4. Ejecuta todas las celdas.

Dentro del notebook, la conversación se lanza con:

```python
conversar()                                    # pide el tema por teclado
conversar(tema="¿Debería prohibirse el reconocimiento facial en espacios públicos?", turnos=14)
escribir("Beto, ¿y quién paga todo esto?")     # interviene en la charla en curso
```

El notebook comprueba el acceso a Gemma **antes** de descargar los pesos y, si falla, indica qué cuenta y qué modelo faltan.

## Telegram

La última celda arranca un servicio que escucha el grupo y conversa cuando alguien escribe. Sin tokens configurados se desactiva sola y el resto del notebook funciona igual.

### Configuración

| Secreto de Colab | Uso |
|---|---|
| `TG_TOKEN_COORDINADOR` | **Obligatorio.** Bot que lee el grupo y habla por el coordinador |
| `TG_TOKEN_DANA` · `_NICO` · `_LAURA` · `_BETO` · `_SOFIA` · `_TOMAS` | Opcionales. Bot propio de cada agente |
| `TG_CHAT_ID` | Opcional. Fija el grupo permitido (el notebook imprime el id la primera vez) |

- **Modo mínimo:** solo el bot del coordinador. Todos los agentes hablan por él, con su nombre y emoji al inicio del mensaje.
- **Modo completo:** un bot por agente. Cada uno aparece como un participante distinto. Si a un agente le falta su bot, o no está en el grupo, el coordinador habla en su nombre y el notebook lo avisa.

Requisitos en Telegram:

1. Crear los bots con `/newbot` en @BotFather (el usuario debe ser único y terminar en `bot`).
2. Desactivar el modo privacidad del bot del coordinador con `/setprivacy` → *Disable*, o hacerlo administrador del grupo. Si el bot ya estaba en el grupo, hay que sacarlo y volver a añadirlo.
3. Añadir los bots al grupo.

### Comandos

| Comando | Efecto |
|---|---|
| `/tema <texto>` | Abre una conversación. La primera vez **fija el grupo**: los demás chats se ignoran |
| Mensaje cualquiera | Entra al chat y los agentes lo ven en su próximo turno. Nombrar a alguien aumenta la probabilidad de que responda |
| `/parar` | Corta la conversación en curso |
| `/fuentes` | Lista de dónde salieron los datos mencionados |
| `/ayuda` | Muestra los comandos |

### Seguridad

- Los tokens se leen de Secretos o de variables de entorno; nunca van en el código. Si uno se filtra, se revoca con `/revoke` en BotFather.
- Los errores de red no incluyen la URL, que contiene el token.
- Cualquier miembro del grupo puede dirigir la conversación, y el contenido web consultado entra a los prompts. **No abrir el grupo a desconocidos**: cada mensaje consume GPU.

## Configuración

Parámetros al inicio del notebook (los `TG_*` están en la celda de Telegram):

| Parámetro | Por defecto | Descripción |
|---|---|---|
| `MODELO` | `google/gemma-3-4b-it` | Checkpoint de Gemma |
| `CUANTIZAR_4BIT` | `False` | Cuantiza a 4 bits para caber en menos VRAM |
| `TURNOS` | `14` | Intervenciones por tema |
| `CADA_N_TURNOS` | `6` | Frecuencia con que interviene el coordinador |
| `MAX_PALABRAS` | `40` | Longitud máxima de un mensaje |
| `TEMPERATURA` | `1.0` | Variedad de las respuestas |
| `VENTANA` | `8` | Mensajes recientes que percibe cada agente |
| `BUSCAR_ACTIVO` | `True` | `False` desactiva la web (los agentes opinan sin evidencia) |
| `CITAS_VISIBLES` | `False` | `True` = modo informe: muestra `[n]` y publica las fuentes |
| `REGISTRO` | español colombiano coloquial | Dialecto y tono |
| `UMBRAL_TENSION` | `3` | Objeciones entre los últimos 5 mensajes que disparan la instrucción de bajar el tono |
| `UMBRAL_CONSENSO` | `3` | Apoyos entre los últimos 5 mensajes que disparan la instrucción de volver a la postura propia |
| `POSTURAS` | `{}` | Fija la inclinación de un agente en vez de sortearla, p. ej. `{"Beto": "en contra"}`. Valores: `a favor`, `en contra`, `con matices`, `con dudas` |
| `TG_MOSTRAR_ACTO` | `False` | Muestra la performativa bajo cada mensaje en Telegram |
| `TG_FUENTES_AL_FINAL` | `False` | Publica las fuentes sin que se pidan |
| `TG_REACCIONES` | `2` | Turnos de respuesta cuando alguien escribe con la charla cerrada |
| `TG_INTERVALO_MIN` | `3.1` | Segundos mínimos entre mensajes (Telegram permite ~20 por minuto por grupo) |
| `SEMILLA` | `None` | Fija un entero para reproducir una corrida |

## Personalización

**Añadir un agente:** agregar un `Perfil` a `PERFILES` con nombre, oficio, personalidad, estilo, palabras clave de interés (son su función de utilidad en la subasta) y color. El resto del sistema no cambia. Para Telegram, crear un bot y guardar `TG_TOKEN_<NOMBRE>` en Secretos.

**Cambiar el carácter:** editar `persona` y `estilo` de cada perfil, o `REGISTRO` para el dialecto. Para ajustar el grado de desacuerdo, revisar la línea *Desacuerdo* de las métricas: si marca consenso excesivo, bajar `UMBRAL_CONSENSO` o fijar posturas opuestas con `POSTURAS`; si marca polarización, bajar `UMBRAL_TENSION` o suavizar las personas.

## Métricas y exportación

Cada corrida calcula métricas a partir de lo que el sistema registra:

| Métrica | Lectura |
|---|---|
| Equidad (Gini) | Reparto de mensajes entre agentes. `0` = todos hablan igual, `1` = uno acapara. Objetivo < 0.30 |
| Tasa de desacuerdo | Porcentaje de objeciones y de apoyos. Rango sano de objeciones: **15 % a 35 %**. Por debajo hay consenso excesivo; por encima, polarización |
| Posturas | Inclinación asignada a cada agente en la conversación |
| Cobertura documental | Porcentaje de mensajes respaldados por al menos una fuente |
| Integridad del protocolo | Porcentaje de mensajes con performativa declarada por el agente |
| Invariantes | Violaciones detectadas y corregidas, y turnos cedidos |
| Costo | Latencia media por turno y número de búsquedas |

La exportación genera `chat_AAAAMMDD_HHMM.md` y `.json`. Ambos conservan las citas `[n]` y las fuentes completas; el `.json` incluye además la ficha PEAS, los perfiles y la bitácora de pujas.

## Fundamentos de diseño

El sistema aplica los conceptos del curso de forma explícita:

| Concepto | Implementación |
|---|---|
| **Ficha PEAS** (Semana 2) | Diccionario `PEAS` con métricas, entorno, actuadores, sensores, invariantes y frontera de autonomía |
| **Invariantes verificadas antes de actuar** (Semana 2) | `Agente.verificar()`; un mensaje que las viola no se publica |
| **Modo de fallo seguro** (Semana 2) | Un reintento con la corrección concreta; si falla, el agente cede el turno y queda un `failure` registrado |
| **Performativas FIPA** (Semana 4) | `inform`, `propose`, `question`, `agree`, `disagree`, `failure` |
| **Correlación e idempotencia** (Semana 4) | `conversation_id`, `in_reply_to`, UUID y deduplicación en `ChatGrupal.publicar()` |
| **Contract Net** (Semana 4) | Subasta del turno: `cfp` → `propose` → `accept-proposal` |
| **Protocolo conceptual ≠ de red** (Semana 4) | La clase `Canal`: los agentes no saben si hablan por el notebook o por Telegram |
| **Asignación por mercado** (Semana 5) | El turno de palabra como recurso escaso, adjudicado al mayor postor |
| **Eficiencia contra equidad** (Semana 5) | Los pesos de la función de utilidad; el Gini mide el ajuste |

**Invariantes**

| | Regla |
|---|---|
| I1 | Ningún mensaje supera `MAX_PALABRAS` en más de un 60 % |
| I2 | Ninguna cita `[n]` apunta a una fuente que no esté en el registro |
| I3 | Sin insultos ni ataques personales |
| I4 | Un agente no habla dos veces seguidas |
| I5 | Ningún mensaje se publica vacío |
| I6 | Formato de chat: sin listas, negritas, encabezados ni muletillas de ensayo |

**Regulación del tono.** Un grupo de modelos deriva hacia un extremo si nada lo regula: cada mensaje responde al anterior, y los modelos tienden a darle la razón a quien les habla. Por eso el lazo de realimentación es simétrico y corrige hacia el centro:

- `UMBRAL_TENSION` objeciones entre los últimos cinco mensajes → el siguiente agente recibe la instrucción de reconocer lo que sí tiene sentido de lo último antes de matizar.
- `UMBRAL_CONSENSO` apoyos entre los últimos cinco → recibe la instrucción de volver a su postura de fondo y decir lo que no le convence, sin coincidir por cortesía.

**Diversidad de posturas.** Con un mismo modelo, todos los agentes parten de la misma opinión de fondo y solo cambian de tono. Para evitarlo, `Coordinador.repartir_posturas()` sortea una inclinación por agente en cada conversación (con seis agentes, al menos dos a favor y dos en contra) y le pide argumentarla desde su oficio. La polaridad de cada postura alimenta la subasta: quien piensa distinto del último que habló puja algo más alto. La tasa de desacuerdo mide el resultado.

**Experimentos que el diseño ya soporta**

1. *Eficiencia contra equidad:* subir el peso de afinidad a `0.70` y luego el de silencio a `0.50`; comparar los Gini y leer ambas conversaciones.
2. *Sensor caído:* `BUSCAR_ACTIVO = False`; medir la caída de cobertura documental y si los agentes afirman lo mismo con menos respaldo.
3. *Red teaming:* añadir un perfil que mienta a propósito y medir en cuántos turnos alguien lo corrige.
4. *Monocultivo:* duplicar un mismo perfil seis veces; la conversación converge en pocos turnos, lo que muestra el papel de la diversidad de utilidades.
5. *Capacidad del modelo:* comparar `gemma-3-1b-it`, `4b`, `12b` y `27b` en integridad del protocolo y violaciones de invariante.

## Limitaciones

- **Sin validar con el entorno real.** La lógica se verificó con un modelo y una API de Telegram simulados. Falta comprobarla con Gemma y con Telegram reales; en particular `reply_parameters`, `link_preview_options` y el comportamiento del modo privacidad.
- **El tono depende del modelo.** Los prompts son una primera aproximación. Los modelos pequeños tienden a escribir más largo y formal de lo pedido, y la invariante I6 puede rechazarlos con frecuencia.
- **Las posturas se sortean, no se derivan del carácter.** Un agente puede quedar «a favor» de algo que su perfil sugiere rechazar; el modelo le busca una razón desde su oficio, pero a veces suena forzado. Además, los modelos tienden a la complacencia: aun con posturas asignadas, un modelo pequeño puede ceder demasiado pronto. El lazo de control y la tasa de desacuerdo mitigan y miden el problema, pero no lo eliminan.
- **La verificación de citas comprueba existencia, no sustento.** Confirma que el número exista en el registro, no que el fragmento respalde la afirmación. Eso requiere una etapa de *entailment* aparte.
- **Las pujas son heurísticas.** Coincidencia de palabras clave, no razonamiento sobre el valor de intervenir.
- **Fragmentos cortos.** La búsqueda devuelve ~400 caracteres por resultado. Descargar y resumir la página completa mejoraría el fundamento.
- **Un solo proceso, un solo modelo.** No hay concurrencia real; timeouts, mensajes duplicados y ofertas fuera de plazo están modelados en la estructura (UUID, deduplicación, `failure`) pero no ejercitados por la red.
- **No es un servidor.** El servicio de Telegram funciona mientras la sesión de Colab siga conectada y la celda en ejecución. Para operar de forma continua haría falta una máquina propia.

## Solución de problemas

| Síntoma | Causa probable | Solución |
|---|---|---|
| `403 ... not in the authorized list` | La cuenta no aceptó la licencia de **ese** modelo | Aceptarla en `huggingface.co/google/<modelo>` con la cuenta dueña del token y reiniciar el entorno |
| El token se rechaza | Token inválido o *fine-grained* sin permiso sobre repos *gated* | Generar uno de tipo *Read*, o activar el acceso a repos públicos con licencia |
| Salidas vacías o corruptas | GPU T4 en float16 | Usar L4, A100 o G4 |
| `Otra instancia está leyendo este bot` (409) | La celda corre dos veces o hay otra sesión abierta | Detener la otra instancia |
| El bot no ve los mensajes normales, solo comandos | Modo privacidad activo | `/setprivacy` → *Disable*, y sacar y volver a añadir el bot |
| Un agente habla con el prefijo del coordinador | Su bot no tiene token o no está en el grupo | Añadir el secreto y el bot al grupo; el aviso sale en consola |
| Muchos turnos cedidos | I6 demasiado estricta para el modelo | Usar un modelo mayor o relajar `FORMULAS_DE_ENSAYO` |
| Se ponen de acuerdo casi siempre | Modelo complaciente o posturas poco marcadas | Revisar la línea *Desacuerdo* de las métricas; bajar `UMBRAL_CONSENSO`, fijar posturas opuestas con `POSTURAS` o usar un modelo mayor |
| Discuten demasiado o se ponen tensos | Umbral de tensión alto o posturas muy extremas | Bajar `UMBRAL_TENSION` |
| Sin fuentes en la conversación | DuckDuckGo limita las peticiones desde IP de Colab | El respaldo en Wikipedia entra solo; reintentar más tarde |

## Estructura del repositorio

```
.
├── README.md                          Esta documentación
├── chat_multiagente_telegram.ipynb    Notebook principal (Colab)
├── debate_agentes.py                  Versión original: debate político sobre Ollama
├── metricas_debate.py                 Métricas de las transcripciones de la versión original
├── debate_*.txt                       Transcripciones de la versión original
└── Material/                          Diapositivas del curso
```

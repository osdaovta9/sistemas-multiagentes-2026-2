# SemEval-2027 · MMCultureQA

**Multilingual Multimodal Cultural Question Answering**
Sitio oficial: https://mmcultureqa-semeval27.github.io/
*(Información extraída del sitio el 16-nov-2026. Las fechas son tentativas según los organizadores.)*

## Resumen

| Evaluation start | Evaluation end | Paper submission | Status | Metrics & Ranking | Approach description |
|---|---|---|---|---|---|
| **10 ene 2027** (se publican los inputs de test y abren envíos) | **31 ene 2027** (fecha límite de envío de sistemas) | **Febrero 2027** (system description paper) | Fase **dev-test abierta** (17 tracks); test abre en enero | **BERTScore F1** (oficial, por tarea y por track de idioma). BLEU/ROUGE y análisis con LLM solo informativos | Imagen + pregunta (audio o texto) → respuesta corta abierta en el idioma de la pregunta, con conocimiento cultural local |

## Tarea

Dada una imagen y una pregunta sobre ella, el sistema genera una **respuesta corta y abierta** en el idioma de la pregunta. La respuesta debe ser semánticamente correcta, estar anclada en la imagen y ser adecuada al contexto cultural (comida, lugares, costumbres, objetos cotidianos).

| Tarea | Entrada | Salida |
|---|---|---|
| **Task 1: Spoken Visual QA** | Imagen + pregunta hablada (audio) | Respuesta abierta (texto) |
| **Task 2: Textual Visual QA** | Imagen + pregunta escrita (texto) | Respuesta abierta (texto) |

- Ambas tareas usan las mismas imágenes y preguntas; solo cambia la modalidad de la pregunta.
- Cada idioma es un **track independiente** con su propio ranking. Se puede participar en cualquier subconjunto de tareas e idiomas.

## Idiomas (22 tracks)

**Disponibles (17):** Árabe estándar moderno, Árabe levantino, Árabe egipcio, Inglés (MENA), Italiano, Turco, Urdu, Bangla, Hindi, Marathi, Gujarati, Telugu, Asamés, Nepalí, Cingalés, Suajili, Amhárico.

**Próximamente (5):** Portugués (Brasil), **Español (España)**, Chino mandarín, Afaan Oromoo, Somalí.

## Fechas importantes

| Fecha | Hito | Estado |
|---|---|---|
| 15 jul 2026 | Datos de muestra | ✅ Hecho |
| 23 sep 2026 | Train/dev MENA (inglés + 3 variedades de árabe) | ✅ Disponible |
| 10 nov 2026 | Train/dev de 13 idiomas adicionales | ✅ Disponible |
| 16 nov 2026 | Devtest de los 13 nuevos tracks; leaderboards dev-test abiertos (17 tracks) | ✅ Disponible |
| Por anunciar | Portugués, Español, Chino, Oromo, Somalí | ⏳ Siguiente |
| **10 ene 2027** | **Inicio de evaluación** (inputs de test, abren envíos) | Pendiente |
| **31 ene 2027** | **Fin de evaluación** (deadline de envíos) | Pendiente |
| **Feb 2027** | **System description papers** | Pendiente |
| Mar 2027 | Notificación a autores | Pendiente |
| Abr 2027 | Camera-ready | Pendiente |
| Verano 2027 | Workshop SemEval-2027 (co-ubicado con ACL 2027, Kioto, Japón) | Pendiente |

## Métricas y ranking

- **Oficial:** BERTScore F1 (similitud semántica con la referencia; la redacción puede variar).
- **Auxiliares (no rankean):** BLEU y ROUGE.
- **Suplementario (no rankea):** análisis basado en LLM.
- Ranking separado **por tarea y por track de idioma**.
- Scorer oficial: https://github.com/mmcultureqa-semeval27/mmcultureqa/tree/main/scorer
- Format checker: https://github.com/mmcultureqa-semeval27/mmcultureqa/tree/main/format_checker

## Datos

- Hugging Face: https://huggingface.co/datasets/QCRI/MMCQA-SemEval27
- Cada registro: imagen, pregunta (texto y audio), respuestas (texto).
- Hasta **10.000 train** y **1.000 dev** por track; devtest hasta 1.000 (solo preguntas).
- Audio de train/dev es **sintético**; el test usa **grabaciones humanas** (ojo: posible desfase de dominio).
- 9 categorías culturales y 31 subcategorías. Inglés y árabes derivan de OASIS ([arXiv:2510.06371](https://arxiv.org/abs/2510.06371)); el resto sigue el pipeline EverydayMMQA.
- Licencia: CC BY-NC-SA 4.0.

## Reglas clave

- Gratis, abierto a individuos y equipos (academia e industria).
- Se permiten **modelos preentrenados y datos externos públicos**; hay que documentar qué se usó. Reglas completas en el repo de GitHub.
- Límites de envíos y de equipos: **no publicados** en el sitio (ver plataforma/repo o preguntar en Slack).

## Envío (plataforma EvalAI en eval.qcri.org)

- Task 1: https://eval.qcri.org/web/challenges/challenge-page/1/overview
- Task 2: https://eval.qcri.org/web/challenges/challenge-page/2/overview
- Al subir, elegir el idioma en el campo *Language*.

## Paper (system description)

- Título: `<Equipo> at SemEval-2027 MMCultureQA: <Contribución>`
- Plantilla y límite de páginas según guías oficiales de SemEval-2027 (exceso → posible desk reject).
- Citar el paper overview de la tarea y el del dataset.
- Se publica en ACL Anthology; sin costo. Para presentar en el workshop, al menos un autor debe registrarse.
- Se recomienda liberar código (incluir URL en el paper).

## Enlaces

- Registro (Google Form): https://docs.google.com/forms/d/15-Vbs82rBF6TCwxT4aAiJDWiiDqPI6uaggz95qStSkQ/viewform
- GitHub (datos, baselines, scorer, reglas): https://github.com/mmcultureqa-semeval27/mmcultureqa
- Slack (contacto principal): https://join.slack.com/t/mm-eval/shared_invite/zt-4a869o7xc-nP8fMfETqSczgpNDr08fJQ
- SemEval-2027: https://semeval.github.io/SemEval2027/
- Organizadores: QCRI (HBKU) y otros — https://mmcultureqa-semeval27.github.io/organizers/

## Pendientes

- [x] Registrarse con el formulario
- [ ] Unirse al Slack
- [ ] Elegir tarea(s) e idioma(s)
- [ ] Descargar datos y correr baselines
- [ ] Revisar reglas completas y límites de envío en el repo
- [ ] Enviar predicciones dev-test
- [ ] Preparar sistema para la fase de test (10–31 ene 2027)

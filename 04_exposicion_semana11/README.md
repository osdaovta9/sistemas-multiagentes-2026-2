# Exposición de la semana 11 · Patrones de orquestación multiagente

**Modalidad:** grupal (5 integrantes) · **Fecha:** 23 de octubre de 2026
**Integrantes:** Melanie Valiente, Carlos Agamez, Harold Lagares, Jesús Martínez y Oscar Oviedo

## Pregunta central

¿Cuándo se justifica coordinar varios agentes en vez de dejar el trabajo a uno solo? Repartir el trabajo especializa y
paraleliza, pero agrega mensajes, esperas, contexto duplicado y conflictos por recursos compartidos. La postura del
grupo: una topología multiagente debe demostrar una mejora medible frente a un agente único con el mismo presupuesto.

## Patrones recorridos

| Patrón | Para qué sirve |
|---|---|
| Pipeline | Etapas en orden fijo; si falta un dato se pide a la fuente en lugar de inventarlo |
| Supervisor | Varios especialistas proponen y una sola autoridad integra, verifica restricciones globales y decide |
| Router | Una política activa la rama que corresponde o pide aclaración si falta un dato esencial |
| Handoff | El control pasa a otro especialista conservando el identificador, el contexto y la evidencia |
| Map-reduce | El trabajo se divide en lotes paralelos y se revisan los conflictos globales antes de publicar |
| Blackboard | Estado común versionado: propuestas separadas de decisiones; se rechazan escrituras sobre versiones vencidas |
| Debate y consenso | Las críticas se apoyan en restricciones observables; un acuerdo por votación no garantiza datos válidos |

También se trataron los contratos de mensajes (emisor, destino, versión, evidencia y plazo), los límites de llamadas
y de tiempo, y los fallos típicos (doble asignación de un recurso, respuestas fuera de plazo). El cierre fue un caso de
logística portuaria en Cartagena, con camiones y barcazas compitiendo por una grúa, y un taller de inyección de fallos.

## Relación con mi trabajo

Blackboard, Supervisor y Debate generador–crítico son la base de la presentación final
([`../05_presentacion_final_sma_tesis`](../05_presentacion_final_sma_tesis)).

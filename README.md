<p align="left">
  <img src="informe/img/utb_logo.png" alt="Universidad Tecnológica de Bolívar" height="60">
</p>

# Sistemas Multiagentes · 2026-2

**Oscar Daniel Oviedo Tapia** · Maestría en Ingeniería · Universidad Tecnológica de Bolívar
**Docente:** Jairo Enrique Serrano Castaneda

Repositorio de soporte del informe individual del semestre: código, resultados, presentaciones y el propio informe.

📄 **Informe:** [`informe/informe_individual_sma_2026_2_Oscar_Oviedo.pdf`](informe/informe_individual_sma_2026_2_Oscar_Oviedo.pdf)

## Contenido

| Carpeta | Entregable | Fecha | Modalidad |
|---|---|---|---|
| [`01_debate_ollama`](01_debate_ollama) | Debate político entre tres agentes locales (Ollama, `qwen3:8b`), métricas automáticas y servidor MCP | 18 sep 2026 | Individual |
| [`02_chat_multiagente_telegram`](02_chat_multiagente_telegram) | Chat grupal de seis agentes con Gemma, búsqueda web, turno por subasta (Contract Net) y Telegram | 24–25 sep 2026 | Individual |
| [`03_evaluacion_marl_pettingzoo`](03_evaluacion_marl_pettingzoo) | Evaluación de MADDPG en PettingZoo/MPE `simple_spread_v3` contra dos líneas base, con ablación | 2 oct 2026 | Individual |
| [`04_exposicion_semana11`](04_exposicion_semana11) | Exposición de patrones de orquestación multiagente | 23 oct 2026 | Grupal (5) |
| [`05_presentacion_final_sma_tesis`](05_presentacion_final_sma_tesis) | **Presentación final:** SMA que coordina la producción de los tres productos de la tesis (demo, resultados, diapositivas y guion) | Nov 2026 | Individual |
| [`06_retos_semeval2027`](06_retos_semeval2027) | Retos SemEval-2027: Task 2 DiCo-NLI (principal) y MMCultureQA | Dic 2026 – ene 2027 | Reto internacional |
| [`informe`](informe) | Informe individual en PDF y su fuente HTML | 4 dic 2026 | — |

## Cómo reproducir

- **01:** `python debate_agentes.py` (requiere Ollama con `qwen3:8b`); `python metricas_debate.py` recalcula `resultados.csv`.
- **02:** abrir `chat_multiagente_telegram.ipynb` en Google Colab con GPU; instrucciones en su `README.md`.
- **03:** abrir `evaluacion_marl_pettingzoo.ipynb` en Colab; los resultados de referencia están en `config_resultados_referencia.json`.
- **05:** ejecutar `04_demo_sma_tesis.ipynb` (≈ 4 min en CPU) y luego `python 05_presentacion.py` para regenerar las diapositivas desde `04_resultados_demo.json`.

## Notas

- El demo de la carpeta 05 usa escenas sintéticas y anotadores simulados: demuestra la lógica de coordinación, no el
  desempeño final del modelo de la tesis.
- Los repositorios oficiales de los retos no se copian aquí; en `06_retos_semeval2027/dico-nli` está el parche que
  apliqué al *starter kit*.
- Los logos son propiedad de la Universidad Tecnológica de Bolívar y se usan solo para identificar el trabajo académico.

# SemEval-2027 Task 2 · DiCo-NLI

**Directional-Consistent Fine-Grained Natural Language Inference**
Sitio oficial: https://inigolopezgazpio.net/SemEval-2027-Task-2-DiCo-NLI/
*(Información extraída del sitio el 4-dic-2026. Las fechas siguen el calendario preliminar de SemEval-2027.)*

## Resumen

| Evaluation start | Evaluation end | Paper submission | Status | Metrics & Ranking | Approach description |
|---|---|---|---|---|---|
| **10 ene 2027** | **31 ene 2027** | **Febrero 2027** (obligatorio para salir en el ranking oficial) | Fase de **desarrollo abierta en CodaBench**; train/dev publicados (8 sep 2026) | **Weighted F1, SoftCons y HardCons** por track. No hay métrica única de ranking: el orden en CodaBench se anunciará | Clasificar la relación de un par de frases (premisa, hipótesis) en ambos sentidos, de forma **consistente al invertir el orden**, en EN/ES/EU y mezclado |

## Tarea

Para cada par **ordenado** de frases cortas (premisa → hipótesis), el sistema predice una etiqueta. Cada par reversible se evalúa **en ambas direcciones**, así que se busca que el modelo sea coherente: si (A,B) es FORWARD_ENTAILMENT, entonces (B,A) debe ser BACKWARD_ENTAILMENT. Se inspira en el *Reversal Curse* (Berglund et al., ICLR 2024). Los datos vienen de PhrasIS (titulares de noticias y descripciones de imágenes).

### Etiquetas

| Etiqueta | Al invertir el par |
|---|---|
| EQUIVALENCE | EQUIVALENCE |
| FORWARD_ENTAILMENT | BACKWARD_ENTAILMENT |
| BACKWARD_ENTAILMENT | FORWARD_ENTAILMENT |
| NEGATIVE_OTHER | (no reversible) |

Ejemplo: "Everyone is hungry" → "Someone is hungry" = FORWARD_ENTAILMENT; al revés = BACKWARD_ENTAILMENT.

### Tracks

| Track | Idioma | Descripción |
|---|---|---|
| 1 | Inglés | NLI monolingüe |
| 2 | **Español** | NLI monolingüe |
| 3 | Euskera | NLI monolingüe |
| 4 | Mixto | Premisa e hipótesis en combinaciones EN/ES/EU (consistencia entre idiomas) |

- Se puede participar en cualquier subconjunto de tracks; resultados por track.
- También se reportarán promedios macro: monolingüe (EN, ES, EU) y global (los 4 tracks).
- ES y EU son traducciones del inglés (NMT + LLMs) con validación bilingüe.

## Fechas importantes

| Fecha | Hito | Estado |
|---|---|---|
| 15 jul 2026 | Datos de prueba (trial) | ✅ Hecho |
| 28 jul 2026 | Starter kit listo | ✅ Hecho |
| 8 sep 2026 | Tarea aceptada; train/dev publicados; fase de desarrollo en CodaBench abierta | ✅ Hecho |
| 1 dic 2026 | Datos de evaluación listos (fecha interna, no se publican aún) | ✅ Interno |
| **10 ene 2027** | **Inicio de evaluación** | Pendiente |
| **31 ene 2027** | **Fin de evaluación** | Pendiente |
| **Feb 2027** | **System description paper** | Pendiente |
| Mar 2027 | Notificación a autores | Pendiente |
| Abr 2027 | Camera-ready | Pendiente |
| Verano 2027 | Workshop SemEval-2027 (co-ubicado con una conferencia NLP grande) | Pendiente |

## Métricas y ranking

| Métrica | Qué mide |
|---|---|
| **Weighted F1** | F1 ponderado sobre todas las etiquetas (incluye NEGATIVE_OTHER) |
| **SoftCons** | Autoconsistencia al invertir, sin mirar el gold: f(x) = Rev(f(x_rev)). Solo pares reversibles |
| **HardCons** | Ambas direcciones deben coincidir con el gold. Exactitud estricta por pareja, solo reversibles |

- No hay una métrica principal declarada; el orden de la tabla en CodaBench "se anunciará previamente".
- Cuenta el **envío final seleccionado** de cada track.
- Diagnósticos extra: macro-F1, accuracy, P/R/F1 por etiqueta, matrices de confusión.
- Scorer local (Python 3.10+):
  ```bash
  python3 -m evaluation_functions --gold final_data/dev/dico_nli_dev_track1_reference.csv --predictions results/my_dev_track1_predictions.csv --output-dir results/dev_track1_scores
  ```
  El archivo de predicciones debe tener exactamente dos columnas: `instance_id,label`.

## Datos

| Split | Track 1 EN | Track 2 ES | Track 3 EU | Track 4 Mixto |
|---|---|---|---|---|
| Train | 3.042 | 3.042 | 3.042 | 18.252 |
| Dev | 660 | 660 | 660 | 3.960 |

Distribución de etiquetas (tracks 1–3, train): BACKWARD 881 · EQUIVALENCE 802 · FORWARD 881 · NEGATIVE_OTHER 478.

- Archivos por split y track: `dico_nli_<split>_<track>_participant_labeled.csv`, `..._submission_template.csv`, `..._reference.csv` (incluye `reverse_pair_id`, necesario para SoftCons/HardCons).
- Los splits se agrupan por par fuente: (A,B), (B,A), traducciones y variantes mixtas quedan en el mismo split.
- Test y sus etiquetas se publican después de la evaluación (Zenodo).
- Repo: https://github.com/ilopezgazpio/SemEval-2027-Task-2-DiCo-NLI — clonado en `repo/` (ver abajo). Licencia del repo: GPL-3.0.

## Repositorio local (`repo/`)

Clonado de https://github.com/ilopezgazpio/SemEval-2027-Task-2-DiCo-NLI. Último commit al clonar: `2c3e909` (12-nov-2026, aclaración sobre PhrasIS). Para actualizar: `git pull` dentro de `repo/`.

| Carpeta | Contenido |
|---|---|
| `final_data/train`, `final_data/dev` | CSV por track (labeled, reference, submission_template) |
| `trial_data/` | Datos de prueba + baselines random/majority |
| `evaluation_functions/` | Scorer oficial (`python -m evaluation_functions ...`) |
| `starter_kit/` | Fine-tuning con Hugging Face (`main.py`), Optuna y scripts SLURM |

**Formato de los datos** (`participant_labeled.csv`):

```csv
instance_id,pair_id,text1_lang,text2_lang,text1,text2,label
dico_phrasis_0000001__es-es__flipped,dico_phrasis_0000001,es,es,Oposición conservadora,Conservadores,FORWARD_ENTAILMENT
dico_phrasis_0000001__es-es__original,dico_phrasis_0000001,es,es,Conservadores,Oposición conservadora,BACKWARD_ENTAILMENT
```

- El train **ya incluye ambas direcciones** de cada par (`__original` y `__flipped`), unidas por `pair_id`. El `reference.csv` añade `reverse_pair_id`.
- El modelo usa `text1` y `text2` como entrada.

### Entorno (ya instalado)

- Entorno virtual: **`C:\Users\User\venvs\dicoNLI`** (Python 3.12.16, creado con `uv`). Está **fuera de OneDrive** a propósito: pesa ~5 GB y no conviene sincronizarlo.
- Paquetes de `starter_kit/requirements.txt`, con **torch 2.4.1 + CUDA 12.1**. GPU detectada: NVIDIA RTX 3050 Laptop (6 GB).
- Activar en PowerShell:
  ```powershell
  C:\Users\User\venvs\dicoNLI\Scripts\Activate.ps1
  ```
- Reinstalar desde cero (desde `repo/`):
  ```powershell
  uv venv C:\Users\User\venvs\dicoNLI --python 3.12
  uv pip install --python C:\Users\User\venvs\dicoNLI\Scripts\python.exe -r starter_kit\requirements.txt --extra-index-url https://download.pytorch.org/whl/cu121 --index-strategy unsafe-best-match
  ```

### Uso

Scorer oficial (desde `repo/`):
```powershell
python -m evaluation_functions --gold final_data/dev/dico_nli_dev_track2_reference.csv --predictions <predicciones.csv> --output-dir <carpeta_salida>
```

Entrenar y evaluar en dev, track 2 (desde `repo/starter_kit`). Para obtener las métricas oficiales sobre dev, se pasa el dev también como `--test_path` junto con su `--reference_path`:
```powershell
python -u main.py --model_path xlm-roberta-base --tokenizer_path xlm-roberta-base --do_train --train_path ../final_data/train/dico_nli_train_track2_participant_labeled.csv --do_dev --dev_path ../final_data/dev/dico_nli_dev_track2_participant_labeled.csv --do_test --test_path ../final_data/dev/dico_nli_dev_track2_participant_labeled.csv --reference_path ../final_data/dev/dico_nli_dev_track2_reference.csv --seed 42 --dropout 0.1 --warmup_pcrt 0.06 --lr 2e-5 --batch_size 16 --wd 0.01 --num_epochs 4 --no-is_optuna_trial --max_length 128 --results_dir results/xlmr_base_track2
```

Notas:
- ⚠️ **Parche local para Windows** en `starter_kit/src/trainer/helpers/dataset_generator.py`: las etiquetas se convierten con `.long()`. Sin eso falla con `"nll_loss_forward_reduce_cuda_kernel_2d_index" not implemented for 'Int'`, porque en Windows numpy usa `int32` por defecto. Si un `git pull` choca con este cambio, volver a aplicarlo (o reportarlo como issue a los organizadores).
- Los scripts de `SLURM/` son para clusters Linux; en Windows se usa el comando directo.
- El ejemplo oficial usa `answerdotai/ModernBERT-base` (solo inglés); para español/euskera/mixto conviene un modelo multilingüe (`xlm-roberta-base`, `mdeberta-v3-base`).
- Con 6 GB de VRAM: modelos *base* con `batch_size 16` y `max_length 128` van bien; los *large* necesitarán batch pequeño o acumulación de gradientes.

## Experimentos propios

| Fecha | Modelo | Track | Config | Weighted F1 | SoftCons | HardCons |
|---|---|---|---|---|---|---|
| 4-dic-2026 | xlm-roberta-base | 2 (ES), dev | 4 épocas, lr 2e-5, batch 16, max_len 128 | 0,403 | 0,498 | 0,343 |

Evolución por época (dev): wF1 0,21 → 0,34 → 0,41 → 0,40; HardCons 0,03 → 0,19 → 0,33 → 0,34. **Sigue mejorando**: faltan épocas y ajuste de hiperparámetros. ~7 min por época en la RTX 3050. El error más frecuente es predecir una implicación (FORWARD/BACKWARD/EQUIVALENCE) en pares que son NEGATIVE_OTHER ("Un hombre" → "Un niño"). Log y predicciones en `repo/starter_kit/results/`.

## Baselines de referencia (piloto LREC 2026, inglés)

| Familia | Modelo | Weighted F1 | SoftCons | HardCons |
|---|---|---|---|---|
| Encoder-only | DeBERTa v3-base | 0,75 | 0,84 | 0,79 |
| Encoder-decoder | BART-large | 0,68 | 0,80 | 0,72 |
| Decoder-only | OPT-125M | 0,61 | 0,65 | 0,58 |

Los encoders son los más fuertes y consistentes; los decoder-only pequeños son los menos consistentes. El starter kit trae ejemplos con distilbert-multilingual, pythia-160m y mt5-small.

## Reglas clave

- **Paper obligatorio** para aparecer en el ranking oficial.
- Datos externos y **LLMs permitidos** (open-weight, API, fine-tuning, prompting, híbridos), salvo restricción en las reglas finales. Todo debe documentarse en el paper.
- ⛔ **Prohibido usar PhrasIS** (contaminaría la evaluación). Si ya se tuvo acceso, hay que declararlo.
- No usar etiquetas ocultas durante el desarrollo.
- Hay que reportar: tipo de acceso (open-weight / API / privado / híbrido), arquitectura (encoder / decoder / encoder-decoder) y uso de datos externos (ninguno / público / privado).
- Límite de envíos: se configurará en CodaBench y se anunciará antes de cada fase (aún sin número).
- Al enviar se acepta la publicación de los resultados.

## Envío y registro

- Registro y envíos en CodaBench: https://www.codabench.org/competitions/18038/
- Formato: CSV con `instance_id,label`.

## Organizadores (HiTZ / Ixa NLP, UPV/EHU)

| Nombre | Rol | Email |
|---|---|---|
| Iñigo López-Gazpio | Organizador principal | inigo.lopez@ehu.eus |
| Jon F. Apaolaza | Coorganizador | jonfelix.apaolaza@ehu.eus |
| Aitor Soroa | Asesor | a.soroa@ehu.eus |
| Rodrigo Agerri | Asesor | rodrigo.agerri@ehu.eus |

Contacto: issues de GitHub o inigo.lopez@ehu.eus.

## Enlaces

- Paper piloto (LREC 2026): https://lrec.elra.info/lrec2026-main-423
- PhrasIS (solo como referencia, no usar los datos): https://doi.org/10.1093/jigpal/jzae037
- SemEval-2027 CFT: https://semeval.github.io/SemEval2027/cft
- SemEval FAQ: https://semeval.github.io/faq.html

## Pendientes

- [x] Registrarse en CodaBench
- [ ] Elegir tracks (el 2, español, parece natural)
- [x] Clonar el repo (train/dev, scorer, starter kit)
- [x] Crear entorno con Python 3.12 e instalar `starter_kit/requirements.txt` (con CUDA)
- [x] Verificar el scorer
- [x] Correr el starter kit sobre dev (baseline XLM-R, track 2)
- [ ] Ajustar baseline (más épocas, lr, Optuna) y probar mdeberta-v3-base
- [ ] Probar una baseline encoder (p. ej. DeBERTa / XLM-R) y medir SoftCons/HardCons
- [ ] Explorar técnicas de consistencia (p. ej. aumentar datos invirtiendo pares y etiquetas, o forzar coherencia en la inferencia)
- [ ] Enviar a la fase de desarrollo para validar el formato
- [ ] Preparar sistema para la fase de test (10–31 ene 2027)

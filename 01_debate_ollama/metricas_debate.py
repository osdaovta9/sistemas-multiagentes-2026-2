"""
Métricas automáticas para los debates generados por debate_agentes.py

Uso:
    python metricas_debate.py                 # analiza todos los debate_*.txt de la carpeta
    python metricas_debate.py a.txt b.txt     # analiza archivos concretos
    python metricas_debate.py --csv salida.csv

No necesita librerías externas.
"""

import csv
import glob
import re
import sys

MAX_PALABRAS = 90
DEBATIENTES = ["Valentina", "Andrés"]
AGENTES = ["Moderador"] + DEBATIENTES
CONCESION = r"\b(reconozco|entiendo|estoy de acuerdo|es cierto|tienes razón)\b"


def leer(ruta):
    texto = open(ruta, encoding="utf-8").read()
    tema = re.search(r"Tema: (.*)", texto).group(1).strip()
    patron = r"^(Moderador|Valentina|Andrés): (.*?)(?=\n\n|\Z)"
    turnos = [(m.group(1), m.group(2).strip()) for m in re.finditer(patron, texto, re.M | re.S)]
    return tema, turnos


def palabras(t):
    return re.findall(r"[a-záéíóúñü]+", t.lower())


def trigramas(t):
    w = palabras(t)
    return set(zip(w, w[1:], w[2:]))


def jaccard(a, b):
    return len(a & b) / max(1, len(a | b))


def destinatario(pregunta):
    """A quién va dirigida la pregunta del moderador (busca el nombre más cercano al '¿')."""
    trozo = pregunta[max(0, pregunta.rfind("¿") - 30):]
    for n in DEBATIENTES:
        if n in trozo:
            return n
    return None


def analizar(ruta):
    tema, turnos = leer(ruta)
    fila = {"archivo": ruta.split("/")[-1].split("\\")[-1], "tema": tema, "turnos": len(turnos)}

    # 1. Cumplimiento de longitud
    deb = [(a, t) for a, t in turnos if a in DEBATIENTES]
    largos = [len(palabras(t)) for _, t in deb]
    fila["palabras_prom"] = round(sum(largos) / max(1, len(largos)), 1)
    fila["pct_cumple_longitud"] = round(100 * sum(l <= MAX_PALABRAS for l in largos) / max(1, len(largos)))

    for n in DEBATIENTES:
        propios = [t for a, t in turnos if a == n]
        todas = [w for t in propios for w in palabras(t)]
        rival = DEBATIENTES[1 - DEBATIENTES.index(n)]
        # 2. Auto-repetición: máximo solapamiento de trigramas entre turnos consecutivos
        rep = [jaccard(trigramas(x), trigramas(y)) for x, y in zip(propios, propios[1:])]
        fila[f"repeticion_max_{n}"] = round(max(rep, default=0), 2)
        # 3. Diversidad léxica
        fila[f"ttr_{n}"] = round(len(set(todas)) / max(1, len(todas)), 2)
        # 4. Interpelación directa al rival
        fila[f"pct_nombra_rival_{n}"] = round(100 * sum(rival in t for t in propios) / max(1, len(propios)))
        # 5. Aperturas con fórmula de concesión
        fila[f"pct_abre_concediendo_{n}"] = round(
            100 * sum(bool(re.search(CONCESION, t[:60], re.I)) for t in propios) / max(1, len(propios)))

    # 6. Coherencia de roles: plural "creemos" (hablar como partido, no como persona)
    fila["usos_creemos"] = sum(len(re.findall(r"\bcreemos\b", t, re.I)) for a, t in deb)

    # 7. Moderador: reparto de preguntas y enrutamiento
    preguntas = [(destinatario(t), turnos[i + 1][0])
                 for i, (a, t) in enumerate(turnos[:-1]) if a == "Moderador" and "?" in t]
    fila["preguntas_a_Valentina"] = sum(d == "Valentina" for d, _ in preguntas)
    fila["preguntas_a_Andrés"] = sum(d == "Andrés" for d, _ in preguntas)
    fila["pct_enrutamiento_ok"] = round(100 * sum(d == r for d, r in preguntas) / max(1, len(preguntas)))
    return fila


def main():
    args = sys.argv[1:]
    salida_csv = None
    if "--csv" in args:
        i = args.index("--csv")
        salida_csv = args[i + 1]
        args = args[:i] + args[i + 2:]
    rutas = args or sorted(glob.glob("debate_*.txt"))
    if not rutas:
        print("No encontré archivos debate_*.txt")
        return

    filas = [analizar(r) for r in rutas]
    for f in filas:
        print(f"\n=== {f['archivo']}  ({f['tema']})")
        for k, v in f.items():
            if k not in ("archivo", "tema"):
                print(f"  {k:32} {v}")

    if salida_csv:
        with open(salida_csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(filas[0].keys()))
            w.writeheader()
            w.writerows(filas)
        print(f"\nCSV guardado en {salida_csv}")


if __name__ == "__main__":
    main()

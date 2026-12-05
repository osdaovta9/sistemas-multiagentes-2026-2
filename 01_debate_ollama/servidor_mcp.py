import re
from mcp.server.mcpserver import MCPServer

# Importar los scripts originales
import debate_agentes
import metricas_debate

# Inicializar el servidor MCP 
mcp = MCPServer("DebatePolitico")

@mcp.tool()
def generar_debate(tema: str, rondas: int = 3) -> str:
    """
    Ejecuta un debate político local usando Ollama.
    Retorna la transcripción completa del debate.
    """
    transcripcion = []0'
    
    # 1. Turno de apertura
    debate_agentes.turno(
        debate_agentes.moderador, 
        tema, 
        transcripcion,
        "Abre el debate: presenta el tema en dos frases y hazle una pregunta concreta a Valentina."
    )

    # 2. Rondas de debate
    for ronda in range(1, rondas + 1):
        debate_agentes.turno(
            debate_agentes.valentina, 
            tema, 
            transcripcion,
            "Responde a lo último que se dijo y defiende tu postura."
        )
        debate_agentes.turno(
            debate_agentes.andres, 
            tema, 
            transcripcion,
            "Responde directamente a Valentina y defiende tu postura."
        )
        if ronda < rondas:
            debate_agentes.turno(
                debate_agentes.moderador, 
                tema, 
                transcripcion,
                "Señala en una frase un desacuerdo real entre Valentina y Andrés y plantea una nueva pregunta concreta a uno de los dos."
            )

    # 3. Cierre
    debate_agentes.turno(
        debate_agentes.moderador, 
        tema, 
        transcripcion,
        "Cierra el debate: resume con total neutralidad el argumento principal de cada uno y menciona algún punto en el que coincidieron."
    )

    # 4. Formatear la salida como texto plano
    salida = f"Tema: {tema}\nModelo: {debate_agentes.MODELO}\n\n"
    for autor, texto in transcripcion:
        salida += f"{autor}: {texto}\n\n"
        
    return salida

@mcp.tool()
def analizar_debate(texto_debate: str) -> dict:
    """
    Evalúa las métricas de un debate generado a partir de su transcripción en texto.
    """
    match_tema = re.search(r"Tema: (.*)", texto_debate)
    tema = match_tema.group(1).strip() if match_tema else "Desconocido"
    
    patron = r"^(Moderador|Valentina|Andrés): (.*?)(?=\n\n|\Z)"
    turnos = [(m.group(1), m.group(2).strip()) for m in re.finditer(patron, texto_debate, re.M | re.S)]
    
    deb = [(a, t) for a, t in turnos if a in metricas_debate.DEBATIENTES]
    largos = [len(metricas_debate.palabras(t)) for _, t in deb]
    
    fila = {
        "tema": tema,
        "turnos_totales": len(turnos),
        "palabras_promedio": round(sum(largos) / max(1, len(largos)), 1) if largos else 0,
        "pct_cumple_longitud": round(100 * sum(l <= metricas_debate.MAX_PALABRAS for l in largos) / max(1, len(largos))) if largos else 0
    }

    for n in metricas_debate.DEBATIENTES:
        propios = [t for a, t in turnos if a == n]
        todas = [w for t in propios for w in metricas_debate.palabras(t)]
        rival = metricas_debate.DEBATIENTES[1 - metricas_debate.DEBATIENTES.index(n)]
        
        rep = [metricas_debate.jaccard(metricas_debate.trigramas(x), metricas_debate.trigramas(y)) for x, y in zip(propios, propios[1:])]
        
        fila[f"repeticion_max_{n}"] = round(max(rep, default=0), 2)
        fila[f"ttr_{n}"] = round(len(set(todas)) / max(1, len(todas)), 2)
        fila[f"pct_nombra_rival_{n}"] = round(100 * sum(rival in t for t in propios) / max(1, len(propios)))
        fila[f"pct_abre_concediendo_{n}"] = round(100 * sum(bool(re.search(metricas_debate.CONCESION, t[:60], re.I)) for t in propios) / max(1, len(propios)))

    preguntas = [(metricas_debate.destinatario(t), turnos[i + 1][0]) for i, (a, t) in enumerate(turnos[:-1]) if a == "Moderador" and "?" in t]
    fila["preguntas_a_Valentina"] = sum(d == "Valentina" for d, _ in preguntas)
    fila["preguntas_a_Andrés"] = sum(d == "Andrés" for d, _ in preguntas)
    fila["pct_enrutamiento_ok"] = round(100 * sum(d == r for d, r in preguntas) / max(1, len(preguntas)))

    return fila

if __name__ == "__main__":
    mcp.run()
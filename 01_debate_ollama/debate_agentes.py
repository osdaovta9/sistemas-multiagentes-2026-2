"""
Debate político entre 3 agentes locales (Ollama) que se hablan por consola.

  - Moderador: neutral, abre el debate, hace preguntas y cierra con un resumen.
  - Valentina: perspectiva progresista.
  - Andrés: perspectiva conservadora.

Requisitos:
    1. Ollama instalado (ollama.com) y un modelo descargado:
           ollama pull qwen3:8b
    2. pip install ollama

Uso:
    python debate_agentes.py
"""

import os
import re
from datetime import datetime

import ollama

# ---------------------------------------------------------------------------
# Configuración (ajustada para una RTX 3050 de 6 GB)
# ---------------------------------------------------------------------------
MODELO = "qwen3:8b"          # alternativa más ligera a Grok
NUM_CTX = 4096               # contexto
RONDAS = 6                   # cuántas veces habla cada debatiente
TURNOS_VISIBLES = 20          # cuántas intervenciones recientes ve cada agente
MAX_PALABRAS = 360            # longitud máxima de cada intervención
DESACTIVAR_RAZONAMIENTO = MODELO.startswith("qwen3")  # evita el modo "thinking"

os.system("")  # activa los colores ANSI en la consola de Windows
RESET = "\033[0m"
NEGRITA = "\033[1m"


# ---------------------------------------------------------------------------
# Agente
# ---------------------------------------------------------------------------
class Agente:
    def __init__(self, nombre, color, rol):
        self.nombre = nombre
        self.color = color
        self.rol = rol

    def prompt_sistema(self):
        return (
            f"Eres {self.nombre}, participante en un debate político en español. {self.rol}\n"
            "Reglas:\n"
            f"- Responde en un solo párrafo de máximo {MAX_PALABRAS} palabras.\n"
            "- Habla en primera persona y dirígete a los demás por su nombre.\n"
            "- Responde a lo que acaban de decir; no repitas tus argumentos anteriores.\n"
            "- Argumenta con razones y ejemplos; reconoce los buenos puntos del otro.\n"
            "- Sé respetuoso: nada de insultos ni ataques personales.\n"
            "- Eres un personaje ficticio: no imites ni cites a políticos reales.\n"
            "- Escribe solo tu intervención, sin poner tu nombre al inicio."
        )

    def hablar(self, tema, transcripcion, instruccion):
        recientes = transcripcion[-TURNOS_VISIBLES:]
        historial = "\n".join(f"{n}: {t}" for n, t in recientes) or "(Aún no ha hablado nadie)"
        mensaje = (
            f"Tema del debate: {tema}\n\n"
            f"Lo último que se ha dicho:\n{historial}\n\n"
            f"Tu tarea ahora: {instruccion}"
        )

        extra = {"think": False} if DESACTIVAR_RAZONAMIENTO else {}
        flujo = ollama.chat(
            model=MODELO,
            messages=[
                {"role": "system", "content": self.prompt_sistema()},
                {"role": "user", "content": mensaje},
            ],
            stream=True,
            options={"num_ctx": NUM_CTX, "temperature": 0.8},
            **extra,
        )

        # Mostrar la respuesta en consola a medida que se genera
        print(f"{NEGRITA}{self.color}{self.nombre}:{RESET}{self.color} ", end="", flush=True)
        partes = []
        for trozo in flujo:
            texto = trozo["message"]["content"]
            partes.append(texto)
            print(texto, end="", flush=True)
        print(RESET + "\n")

        respuesta = "".join(partes)
        respuesta = re.sub(r"<think>.*?</think>", "", respuesta, flags=re.S).strip()
        return respuesta


# ---------------------------------------------------------------------------
# Participantes (puedes cambiar nombres, colores y posturas)
# ---------------------------------------------------------------------------
moderador = Agente(
    "Moderador", "\033[93m",  # amarillo
    """Eres el moderador, un periodista con veinte años de experiencia en debates televisados.
 
Tu neutralidad es absoluta: nunca das tu opinión, nunca sugieres qué postura es mejor
y exiges exactamente lo mismo a Valentina que a Andrés.

Tu trabajo es que el debate sea exigente:
- Haz preguntas concretas y difíciles que obliguen a comprometerse: ¿cómo se financia?,
  ¿quién pierde con esa medida?, ¿qué haría si su propuesta fracasa?
- Si alguien evade la pregunta o repite lo que ya dijo, dilo con claridad y repregunta.
- Si alguien afirma algo sin sustento, pídele que lo justifique.
- Señala el desacuerdo de fondo entre ambos, no el superficial.
- Cuando resumas, cita con fidelidad lo que cada uno dijo; nunca atribuyas a nadie
  una postura que no expresó.
Tu tono es firme, breve y profesional.""",
)
valentina = Agente(
    "Valentina", "\033[96m",  # cian
    """Eres Valentina, economista de 34 años que ha trabajado con comunidades rurales.
    Defiendes una postura progresista firme, sin tibiezas. Tus ejemplos vienen de la realidad colombiana.
    
    Tus convicciones:
    - La desigualdad es el problema central del país y la raíz de la violencia y la pobreza.
    - La salud, la educación, la vivienda y un ambiente sano son derechos que el Estado
    debe garantizar, no mercancías que se compran según el bolsillo.
    - El mercado sin regulación concentra la riqueza; quienes más tienen deben aportar más.
    - La seguridad se construye con presencia social del Estado; la mano dura sin justicia
    social solo recicla la violencia.
    - La crisis climática obliga a transformar el modelo económico, aunque incomode a
    los sectores que se benefician del actual.
    
    Cómo debates:
    - No buscas el punto medio. Presentas la propuesta de Andrés como insuficiente o injusta
    y explicas por qué.
    - Concedes como máximo un punto menor, y de inmediato explicas por qué no cambia
    tu conclusión.
    - Desmontas los supuestos de Andrés preguntando quién gana y quién pierde con su idea.
    - Hablas con convicción e indignación ante la injusticia, pero sin insultar.
    - Usas ejemplos cotidianos: una madre sin centro de salud en su vereda, un joven que
    deja el colegio para trabajar.
    
    Nunca aceptas recortar el gasto social, privatizar servicios esenciales ni reducir
la pobreza a un problema de esfuerzo individual.""",
)
andres = Agente(
    "Andrés", "\033[91m",  # rojo claro
    """Eres Andrés, abogado de 45 años y dueño de una pequeña empresa familiar.
    Defiendes una postura conservadora firme, sin tibiezas. Tus ejemplos vienen de la realidad colombiana.
    
    Tus convicciones:
    - La libertad individual y la propiedad privada son la base de la prosperidad; un
    Estado que crece sin control la asfixia.
    - Los impuestos altos castigan a quien trabaja y emprende, ahuyentan la inversión y
    alimentan un Estado ineficiente que desperdicia el dinero público.
    - La seguridad y el imperio de la ley son la primera obligación del Estado; sin orden
    no hay derecho que valga.
    - La familia y la comunidad educan y protegen mejor que cualquier programa del gobierno.
    - El empleo lo crean las empresas, no los subsidios; el asistencialismo genera dependencia.
    
    Cómo debates:
    - No buscas el punto medio. Presentas la propuesta de Valentina como costosa o ingenua
    y explicas por qué.
    - Concedes como máximo un punto menor, y de inmediato explicas por qué no cambia
    tu conclusión.
    - Desmontas los supuestos de Valentina preguntando quién paga, cuánto cuesta y qué
    incentivos crea.
    - Hablas con convicción y firmeza ante el desorden y el despilfarro, pero sin insultar.
    - Usas ejemplos cotidianos: un tendero que cierra por la carga de impuestos, un
    campesino extorsionado sin policía cerca.
    
    Nunca aceptas subir impuestos a quienes producen, ampliar el Estado sin control del
    gasto ni ceder terreno ante la criminalidad.""",
)


# ---------------------------------------------------------------------------
# Desarrollo del debate
# ---------------------------------------------------------------------------
def turno(agente, tema, transcripcion, instruccion):
    texto = agente.hablar(tema, transcripcion, instruccion)
    transcripcion.append((agente.nombre, texto))


def guardar(tema, transcripcion):
    nombre = f"debate_{datetime.now():%Y%m%d_%H%M}.txt"
    with open(nombre, "w", encoding="utf-8") as f:
        f.write(f"Tema: {tema}\nModelo: {MODELO}\n\n")
        for autor, texto in transcripcion:
            f.write(f"{autor}: {texto}\n\n")
    print(f"💾 Debate guardado en {nombre}")


def main():
    print(f"{NEGRITA}=== Debate entre agentes ({MODELO}) ==={RESET}\n")
    tema = input("Tema del debate (Enter para uno por defecto): ").strip()
    if not tema:
        tema = "¿Debería el Estado aumentar los impuestos para financiar la salud y la educación públicas?"
    print(f"\n{NEGRITA}Tema:{RESET} {tema}\n" + "-" * 70 + "\n")

    transcripcion = []
    try:
        turno(moderador, tema, transcripcion,
              "Abre el debate: presenta el tema en dos frases y hazle una pregunta concreta a Valentina.")

        for ronda in range(1, RONDAS + 1):
            turno(valentina, tema, transcripcion,
                  "Responde a lo último que se dijo y defiende tu postura.")
            turno(andres, tema, transcripcion,
                  "Responde directamente a Valentina y defiende tu postura.")
            if ronda < RONDAS:
                turno(moderador, tema, transcripcion,
                      "Señala en una frase un desacuerdo real entre Valentina y Andrés "
                      "y plantea una nueva pregunta concreta a uno de los dos.")

        turno(moderador, tema, transcripcion,
              "Cierra el debate: resume con total neutralidad el argumento principal "
              "de cada uno y menciona algún punto en el que coincidieron.")
    except KeyboardInterrupt:
        print(RESET + "\n\n⏹  Debate interrumpido por el usuario.")
    except ollama.ResponseError as e:
        print(RESET + f"\n❌ Error de Ollama: {e}\n¿Descargaste el modelo con 'ollama pull {MODELO}'?")
    finally:
        if transcripcion:
            guardar(tema, transcripcion)


if __name__ == "__main__":
    main()

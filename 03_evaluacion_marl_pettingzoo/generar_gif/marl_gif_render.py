# -*- coding: utf-8 -*-
"""Renderiza las trayectorias grabadas como un GIF estilo videojuego retro,
con etiquetas de a qué landmark apunta cada agente en cada instante."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# --------------------------------------------------------------- estilo retro
BASE = 192                    # resolución "de consola" antes de escalar
ESCALA = 3
HUD_ALTO = 28                 # franja superior, en píxeles BASE (antes de escalar)
ANCHO = BASE
ALTO = BASE + HUD_ALTO

FONDO = (10, 12, 22)
FONDO_HUD = (18, 20, 34)
REJILLA = (26, 30, 48)
TINTA = (235, 235, 230)
MUTED = (120, 124, 140)
# mismos tonos categóricos validados que el resto del proyecto (identidad de agente)
COLOR_AGENTE = [(42, 120, 214), (235, 104, 52), (27, 175, 122)]   # azul, naranja, verde
ORO = (237, 161, 0)           # landmarks: distinto a cualquier agente, y es un rombo, no un círculo

try:
    FUENTE = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 9)
    FUENTE_CHICA = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 7)
except OSError:
    FUENTE = FUENTE_CHICA = ImageFont.load_default()


def _mundo_a_pixel(p, limites):
    """`limites` = (xmin,xmax,ymin,ymax) -> píxeles del lienzo BASE, origen arriba-izquierda.

    Sin esto, un agente que se sale de [-1,1] (sin penalización de límite de mundo,
    nada se lo impide) simplemente desaparece del cuadro en vez de mostrarse: una
    cámara fija mentiría por omisión. La cámara se recalcula por episodio para que
    nunca recorte a un agente, aunque eso signifique alejar la toma.
    """
    xmin, xmax, ymin, ymax = limites
    margen = 18
    x = margen + (p[0] - xmin) / (xmax - xmin) * (ANCHO - 2 * margen)
    y = HUD_ALTO + margen + (1 - (p[1] - ymin) / (ymax - ymin)) * (ANCHO - 2 * margen)
    return x, y


def limites_de_episodio(pos_ag, pos_lm, margen_rel=0.18):
    """Cámara que SIEMPRE incluye el mundo base [-1,1] y, si algún agente se sale
    de ahí en algún paso del episodio, se amplía (nunca se achica) para cubrirlo."""
    todo = np.concatenate([pos_ag.reshape(-1, 2), pos_lm.reshape(-1, 2), [[-1, -1], [1, 1]]], axis=0)
    xmin, ymin = todo.min(axis=0)
    xmax, ymax = todo.max(axis=0)
    mx, my = (xmax - xmin) * margen_rel, (ymax - ymin) * margen_rel
    return (xmin - mx, xmax + mx, ymin - my, ymax + my)


def _rombo(draw, cx, cy, r, color):
    draw.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=color, outline=(0, 0, 0))


def cuadro(pos_ag, pos_lm, asignado, episodio, episodio_total, paso, paso_total, retorno,
          estela=None, etiqueta_extra="", limites=(-1, 1, -1, 1)):
    """Un fotograma. `estela`: lista de pos_ag anteriores (para el rastro), más reciente al final."""
    img = Image.new("RGB", (ANCHO, ALTO), FONDO)
    d = ImageDraw.Draw(img)

    # --- arena ---
    d.rectangle([0, HUD_ALTO, ANCHO - 1, ALTO - 1], fill=FONDO)
    paso_rejilla = 16
    for gx in range(0, ANCHO, paso_rejilla):
        d.line([(gx, HUD_ALTO), (gx, ALTO)], fill=REJILLA, width=1)
    for gy in range(HUD_ALTO, ALTO, paso_rejilla):
        d.line([(0, gy), (ANCHO, gy)], fill=REJILLA, width=1)
    d.rectangle([0, HUD_ALTO, ANCHO - 1, ALTO - 1], outline=MUTED, width=1)

    # --- landmarks (rombos dorados, numerados) ---
    for j, p in enumerate(pos_lm):
        x, y = _mundo_a_pixel(p, limites)
        _rombo(d, x, y, 5, ORO)
        d.text((x, y - 12), "L%d" % (j + 1), font=FUENTE_CHICA, fill=ORO, anchor="mm")

    # --- rastro (estela de movimiento) ---
    if estela:
        hist = estela + [pos_ag]
        for k in range(len(hist) - 1):
            alpha = 0.25 + 0.65 * (k + 1) / len(hist)
            for i in range(len(pos_ag)):
                x0, y0 = _mundo_a_pixel(hist[k][i], limites)
                x1, y1 = _mundo_a_pixel(hist[k + 1][i], limites)
                col = tuple(int(c * alpha + f * (1 - alpha)) for c, f in zip(COLOR_AGENTE[i], FONDO))
                d.line([(x0, y0), (x1, y1)], fill=col, width=2)

    # --- agentes (cuadrados, con etiqueta A#->L#) ---
    for i, p in enumerate(pos_ag):
        x, y = _mundo_a_pixel(p, limites)
        col = COLOR_AGENTE[i]
        r = 5
        d.rectangle([x - r, y - r, x + r, y + r], fill=col, outline=(0, 0, 0))
        etiqueta = "A%d\u2192L%d" % (i + 1, asignado[i] + 1)
        tw = d.textlength(etiqueta, font=FUENTE_CHICA)
        d.rectangle([x - tw / 2 - 2, y + r + 2, x + tw / 2 + 2, y + r + 11], fill=(0, 0, 0))
        d.text((x, y + r + 3), etiqueta, font=FUENTE_CHICA, fill=col, anchor="ma")

    # --- HUD ---
    d.rectangle([0, 0, ANCHO - 1, HUD_ALTO - 1], fill=FONDO_HUD)
    d.line([(0, HUD_ALTO - 1), (ANCHO, HUD_ALTO - 1)], fill=MUTED, width=1)
    if episodio_total > 1:
        frac = episodio / max(1, episodio_total - 1)
        d.rectangle([4, 4, ANCHO - 4, 8], outline=MUTED, width=1)
        d.rectangle([5, 5, 5 + frac * (ANCHO - 10), 7], fill=(27, 175, 122))
        d.text((4, 10), "EP %04d/%04d" % (episodio, episodio_total - 1), font=FUENTE_CHICA, fill=TINTA)
    else:
        d.text((4, 4), etiqueta_extra or "EVALUACION", font=FUENTE_CHICA, fill=TINTA)
    d.text((ANCHO - 4, 10 if episodio_total > 1 else 4), "P%02d/%02d R%+.0f" % (paso, paso_total, retorno),
          font=FUENTE_CHICA, fill=MUTED, anchor="ra")
    if limites != (-1, 1, -1, 1) and (limites[0] < -1.05 or limites[1] > 1.05 or limites[2] < -1.05 or limites[3] > 1.05):
        d.text((ANCHO // 2, ALTO - 9), "CAMPO AMPLIADO: agente(s) fuera de [-1,1]",
              font=FUENTE_CHICA, fill=(235, 104, 52), anchor="mm")

    # --- escanlíneas (sensación CRT) ---
    img = img.resize((ANCHO * ESCALA, ALTO * ESCALA), Image.NEAREST)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(0, img.height, 2):
        od.line([(0, y), (img.width, y)], fill=(0, 0, 0, 40))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    return img


if __name__ == "__main__":
    # ---- datos sintéticos SOLO para afinar el estilo antes de tener los reales ----
    rng = np.random.default_rng(0)
    pos_lm = rng.uniform(-0.8, 0.8, (3, 2))
    pos_ag = rng.uniform(-0.9, 0.9, (3, 2))
    estela = [pos_ag.copy()]
    cuadros = []
    for paso in range(25):
        pos_ag = pos_ag + (pos_lm[np.array([0, 1, 2])] - pos_ag) * 0.08 + rng.normal(0, 0.02, (3, 2))
        dists = np.linalg.norm(pos_ag[:, None, :] - pos_lm[None, :, :], axis=-1)
        asignado = dists.argmin(axis=1)
        img = cuadro(pos_ag, pos_lm, asignado, episodio=600, episodio_total=1400,
                    paso=paso + 1, paso_total=25, retorno=-40 + paso, estela=estela[-5:])
        estela.append(pos_ag.copy())
        cuadros.append(img)

    cuadros[0].save("prueba_retro.gif", save_all=True, append_images=cuadros[1:],
                    duration=120, loop=0)
    cuadros[12].save("prueba_retro_frame.png")
    print("OK: prueba_retro.gif y prueba_retro_frame.png generados")

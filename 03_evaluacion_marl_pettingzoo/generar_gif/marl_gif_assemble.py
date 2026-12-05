# -*- coding: utf-8 -*-
"""Arma los GIF finales a partir de trayectorias_demo.npz: una progresión
completa con tarjetas de título entre puntos de control, un GIF del
resultado final solo, y unos cuadros sueltos para la presentación."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from marl_gif_render import cuadro, limites_de_episodio, ANCHO, ALTO, ESCALA, FONDO, TINTA, MUTED

PUNTOS_CONTROL = [0, 100, 300, 600, 1000, 1399]
EPISODIOS_TOTAL = 1400

try:
    FTITULO = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 15)
    FSUB = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 9)
except OSError:
    FTITULO = FSUB = ImageFont.load_default()


def tarjeta_titulo(linea1, linea2=""):
    img = Image.new("RGB", (ANCHO * ESCALA, ALTO * ESCALA), FONDO)
    d = ImageDraw.Draw(img)
    cy = img.height // 2
    d.text((img.width // 2, cy - (10 if linea2 else 0)), linea1, font=FTITULO, fill=TINTA, anchor="mm")
    if linea2:
        d.text((img.width // 2, cy + 16), linea2, font=FSUB, fill=MUTED, anchor="mm")
    return img


def cargar_trayectoria(npz, ep):
    return (npz["ep%d_pos_ag" % ep], npz["ep%d_pos_lm" % ep],
            npz["ep%d_asignado" % ep], npz["ep%d_retorno" % ep])


def cuadros_de_trayectoria(pos_ag, pos_lm, asignado, retorno, episodio, etiqueta_extra=""):
    # Una sola cámara por episodio (no por cuadro): si cambiara cuadro a cuadro, el
    # zoom temblaría constantemente. Se fija mirando TODO el episodio de antemano.
    limites = limites_de_episodio(pos_ag, pos_lm)
    cuadros, estela = [], []
    pasos = len(pos_ag)
    for t in range(pasos):
        img = cuadro(pos_ag[t], pos_lm[t], asignado[t], episodio=episodio, episodio_total=EPISODIOS_TOTAL,
                    paso=t + 1, paso_total=pasos, retorno=retorno[t], estela=estela[-8:],
                    etiqueta_extra=etiqueta_extra, limites=limites)
        estela.append(pos_ag[t])
        cuadros.append(img)
    cuadros += [cuadros[-1]] * 6   # pausa breve al final de cada episodio, para que se note el cierre
    return cuadros


if __name__ == "__main__":
    npz = np.load("trayectorias_demo.npz")

    # ---- 1) progresión completa, con tarjeta de título antes de cada punto de control ----
    todos = []
    duraciones = []
    for ep in PUNTOS_CONTROL:
        pos_ag, pos_lm, asignado, retorno = cargar_trayectoria(npz, ep)
        estado = "SIN ENTRENAR" if ep == 0 else ("ENTRENADO" if ep == PUNTOS_CONTROL[-1] else "")
        tarjeta = tarjeta_titulo("EPISODIO DE ENTRENAMIENTO %d" % ep, estado)
        todos.append(tarjeta); duraciones.append(850)
        cuadros = cuadros_de_trayectoria(pos_ag, pos_lm, asignado, retorno, ep)
        # las últimas 6 son la pausa de cierre (ver cuadros_de_trayectoria): más lentas,
        # para que se note el cierre del episodio en vez de verse como más movimiento.
        todos += cuadros; duraciones += [110] * (len(cuadros) - 6) + [300] * 6

    todos[0].save("progreso_entrenamiento.gif", save_all=True, append_images=todos[1:],
                  duration=duraciones, loop=0)
    print("Guardado: progreso_entrenamiento.gif (%d cuadros)" % len(todos))

    # ---- 2) solo el resultado final, en su propio GIF corto (para repetir en bucle) ----
    ep_final = PUNTOS_CONTROL[-1]
    pos_ag, pos_lm, asignado, retorno = cargar_trayectoria(npz, ep_final)
    finales = cuadros_de_trayectoria(pos_ag, pos_lm, asignado, retorno, ep_final, etiqueta_extra="RESULTADO FINAL")
    finales[0].save("resultado_final.gif", save_all=True, append_images=finales[1:], duration=130, loop=0)
    print("Guardado: resultado_final.gif (%d cuadros)" % len(finales))

    # ---- 3) cuadros sueltos para el filmstrip de la presentación ----
    pos0, lm0, as0, ret0 = cargar_trayectoria(npz, 0)
    limites0 = limites_de_episodio(pos0, lm0)
    pos0_mid = len(pos0) // 2
    cuadro(pos0[pos0_mid], lm0[pos0_mid], as0[pos0_mid], 0, EPISODIOS_TOTAL,
          pos0_mid + 1, len(pos0), ret0[pos0_mid], limites=limites0).save("cuadro_sin_entrenar.png")

    limites_final = limites_de_episodio(pos_ag, pos_lm)
    for nombre, paso_idx in [("inicio", 0), ("medio", len(pos_ag) // 2), ("fin", len(pos_ag) - 1)]:
        estela_hasta = [pos_ag[k] for k in range(max(0, paso_idx - 8), paso_idx)]
        cuadro(pos_ag[paso_idx], pos_lm[paso_idx], asignado[paso_idx], ep_final, EPISODIOS_TOTAL,
              paso_idx + 1, len(pos_ag), retorno[paso_idx], estela=estela_hasta, limites=limites_final
              ).save("cuadro_entrenado_%s.png" % nombre)

    print("Guardados: cuadro_sin_entrenar.png, cuadro_entrenado_{inicio,medio,fin}.png")

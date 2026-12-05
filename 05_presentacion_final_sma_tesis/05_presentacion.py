# -*- coding: utf-8 -*-
"""
05_presentacion.py — Agente 4 (Diseñador de Presentación y Guion) — versión 2

Genera `05_presentacion.pptx` (16:9, 10 diapositivas, notas del orador en cada una)
para la exposición "Integración SMA ↔ Tesis" del curso de Sistemas Multiagentes (UTB).

Enfoque (03 v2): un sistema multiagente FUERA DE LÍNEA que produce los tres productos
de la tesis: dataset curado, algoritmo de aumentación (Akkaynak–Treibitz) y modelo de
detección bayesiano (MC-Dropout).

Fuentes de contenido: `03_propuesta_integracion.md` v2 (glosario canónico §6),
`02_contexto_tesis.md` y `01_resumen_sma.md`.

Resultados del demo (solo lectura, NUNCA se inventan cifras):
  * `04_resultados_demo.json` se usa SOLO si cumple el esquema §5 de 03 v2:
    `configuraciones` debe contener `RevisionTotal` y cada configuración presente
    debe traer la clave `ruido_etiquetas`. Un JSON de otra versión (esquema de la
    versión 1) se ignora y se muestran marcadores "[pendiente: ejecutar demo]".
  * Las figuras `04_fig_aumentacion.png`, `04_fig_curacion.png`, `04_fig_metricas.png`
    y `04_fig_por_ntu.png` se insertan SOLO si el JSON es válido, la figura existe,
    aparece en `figuras` (si esa lista existe) y no es más de 6 h más antigua que el
    JSON (evita insertar figuras viejas de una versión anterior con el mismo nombre).

Uso:  python 05_presentacion.py [--dir CARPETA_DATOS] [--salida RUTA_PPTX]
      (por defecto, la carpeta del script y `05_presentacion.pptx` en ella)
Requiere: python-pptx (incluye lxml y Pillow).
"""
import argparse
import json
import os
import sys

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

PENDIENTE = "[pendiente: ejecutar demo]"
FIGURAS = {
    "aumentacion": "04_fig_aumentacion.png",
    "curacion": "04_fig_curacion.png",
    "metricas": "04_fig_metricas.png",
    "por_ntu": "04_fig_por_ntu.png",
}
TOLERANCIA_FIG_S = 6 * 3600  # una figura más vieja que el JSON por más de esto se ignora

# ---------------------------------------------------------------------------
# Paleta sobria marina y tipografía (misma que la versión validada sin desbordes)
# ---------------------------------------------------------------------------
NAVY = RGBColor(0x0B, 0x2A, 0x4A)
NAVY2 = RGBColor(0x1F, 0x4E, 0x79)
STEEL = RGBColor(0x5B, 0x7D, 0xA3)
LIGHT = RGBColor(0xEE, 0xF2, 0xF7)
LIGHT2 = RGBColor(0xDD, 0xE6, 0xF0)
GRAY = RGBColor(0x5A, 0x64, 0x70)
TEXT = RGBColor(0x1E, 0x26, 0x30)
TEAL = RGBColor(0x1F, 0x7A, 0x8C)
RED = RGBColor(0xA9, 0x3A, 0x2F)
AMBER = RGBColor(0xB7, 0x7A, 0x10)
GREEN = RGBColor(0x2E, 0x6F, 0x4E)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PALE_RED = RGBColor(0xF6, 0xE3, 0xE0)
PALE_AMBER = RGBColor(0xFA, 0xEF, 0xD9)
PALE_GREEN = RGBColor(0xE2, 0xF0, 0xE7)
FUENTE = "Calibri"

ANCHO, ALTO = 13.333, 7.5
# Advertencia obligatoria (03 v2 §6), literal.
ADVERTENCIA = ("Advertencia: el demo usa escenas sintéticas procedurales y anotadores y revisor "
               "simulados. La aumentación es la de la tesis, con constantes ilustrativas sin "
               "calibrar. El modelo es un clasificador MC-Dropout simplificado, no WA-YOLO/YSOOB, "
               "y no reporta mAP real. Demuestra la lógica de coordinación para producir los tres "
               "productos, no su desempeño final.")
PIE = "Sistemas Multiagentes · Maestría en Ingeniería · UTB  —  Integración SMA ↔ Tesis"


# ---------------------------------------------------------------------------
# Utilidades de texto y formas
# ---------------------------------------------------------------------------
def p(texto, size=18, bold=False, color=TEXT, align=PP_ALIGN.LEFT, italic=False, after=6):
    """Párrafo: `texto` es str o lista de segmentos (str | (str, {size,bold,color,italic}))."""
    return dict(texto=texto, size=size, bold=bold, color=color, align=align,
                italic=italic, after=after)


def _llenar(tf, parrafos):
    for i, par in enumerate(parrafos):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = par["align"]
        para.space_after = Pt(par["after"])
        segs = par["texto"] if isinstance(par["texto"], list) else [par["texto"]]
        for s in segs:
            txt, st = (s, {}) if isinstance(s, str) else s
            r = para.add_run()
            r.text = txt
            f = r.font
            f.name = FUENTE
            f.size = Pt(st.get("size", par["size"]))
            f.bold = st.get("bold", par["bold"])
            f.italic = st.get("italic", par["italic"])
            f.color.rgb = st.get("color", par["color"])


def _marcos(tf, margen=0.08, anchor=MSO_ANCHOR.TOP):
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = Inches(margen)
    tf.margin_top = tf.margin_bottom = Inches(margen * 0.6)
    tf.vertical_anchor = anchor


def texto(slide, x, y, w, h, parrafos, anchor=MSO_ANCHOR.TOP, margen=0.08):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    _marcos(tb.text_frame, margen, anchor)
    _llenar(tb.text_frame, parrafos)
    return tb


def caja(slide, x, y, w, h, parrafos=None, relleno=LIGHT, borde=None, grosor=1.25,
         forma=MSO_SHAPE.ROUNDED_RECTANGLE, anchor=MSO_ANCHOR.MIDDLE, guion=False,
         margen=0.1, redondeo=0.10):
    s = slide.shapes.add_shape(forma, Inches(x), Inches(y), Inches(w), Inches(h))
    s.shadow.inherit = False
    if forma == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = redondeo
    if relleno is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = relleno
    if borde is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = borde
        s.line.width = Pt(grosor)
        if guion:
            s.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    _marcos(s.text_frame, margen, anchor)
    if parrafos:
        _llenar(s.text_frame, parrafos)
    return s


def flecha(slide, x1, y1, x2, y2, color=NAVY2, grosor=2.0, doble=False, guion=False):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                                   Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(grosor)
    if guion:
        c.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    ln = c.line._get_or_add_ln()
    if doble:
        etree.SubElement(ln, qn("a:headEnd"), type="triangle", w="med", len="med")
    etree.SubElement(ln, qn("a:tailEnd"), type="triangle", w="med", len="med")
    return c


def notas(slide, txt):
    slide.notes_slide.notes_text_frame.text = txt


def nueva(prs, titulo, num):
    s = prs.slides.add_slide(prs.slide_layouts[6])  # en blanco
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = WHITE
    caja(s, 0, 0, ANCHO, 0.12, relleno=NAVY, forma=MSO_SHAPE.RECTANGLE)
    texto(s, 0.5, 0.28, 12.3, 0.75, [p(titulo, size=30, bold=True, color=NAVY)],
          anchor=MSO_ANCHOR.MIDDLE)
    caja(s, 0.58, 1.04, 1.3, 0.05, relleno=TEAL, forma=MSO_SHAPE.RECTANGLE)
    texto(s, 0.5, 7.06, 10.5, 0.34, [p(PIE, size=11, color=GRAY)], anchor=MSO_ANCHOR.MIDDLE)
    texto(s, 11.9, 7.06, 0.95, 0.34, [p(str(num), size=11, color=GRAY, align=PP_ALIGN.RIGHT)],
          anchor=MSO_ANCHOR.MIDDLE)
    return s


def bullets(items, size=18, color=TEXT, after=8, marca="•"):
    out = []
    for it in items:
        segs = it if isinstance(it, list) else [it]
        out.append(p([(marca + "  ", {"color": TEAL, "bold": True})] + segs,
                     size=size, color=color, after=after))
    return out


def advertencia(slide, y=6.3, h=0.7, size=12):
    caja(slide, 0.5, y, 12.33, h, [p(ADVERTENCIA, size=size, color=AMBER, italic=True, after=0)],
         relleno=PALE_AMBER, borde=None, forma=MSO_SHAPE.RECTANGLE, margen=0.1,
         anchor=MSO_ANCHOR.MIDDLE)


# ---------------------------------------------------------------------------
# Resultados del demo (solo lectura; nunca se inventan)
# ---------------------------------------------------------------------------
CONFIGS = ["Monolitico", "RevisionTotal", "SMA"]
BINS = ["bajo", "medio", "alto", "extremo"]


def esquema_valido(res):
    """Esquema §5 de 03 v2: `configuraciones` contiene `RevisionTotal` y cada
    configuración presente trae `ruido_etiquetas`. Rechaza JSON de versiones previas."""
    if not isinstance(res, dict):
        return False
    conf = res.get("configuraciones")
    if not isinstance(conf, dict) or "RevisionTotal" not in conf:
        return False
    presentes = [c for c in CONFIGS if isinstance(conf.get(c), dict)]
    return bool(presentes) and all("ruido_etiquetas" in conf[c] for c in presentes)


def cargar_resultados(base):
    ruta = os.path.join(base, "04_resultados_demo.json")
    if not os.path.isfile(ruta):
        print("Aviso: no se encontró 04_resultados_demo.json -> marcadores de pendiente.")
        return None, None
    try:
        with open(ruta, encoding="utf-8") as f:
            res = json.load(f)
    except Exception as e:  # JSON corrupto o a medio escribir
        print(f"Aviso: no se pudo leer 04_resultados_demo.json ({e}) -> marcadores de pendiente.")
        return None, None
    if not esquema_valido(res):
        print("Aviso: 04_resultados_demo.json no cumple el esquema §5 de 03 v2 (falta "
              "RevisionTotal o ruido_etiquetas; probablemente es de la versión anterior) "
              "-> se ignora; marcadores de pendiente y sin figuras.")
        return None, None
    return res, os.path.getmtime(ruta)


def rutas_figuras(base, res, mtime_json):
    """Devuelve {clave: ruta | None}. Solo hay figuras si el JSON es válido."""
    out = {k: None for k in FIGURAS}
    if res is None:
        return out
    listadas = res.get("figuras")
    for k, nombre in FIGURAS.items():
        ruta = os.path.join(base, nombre)
        if not os.path.isfile(ruta):
            continue
        if isinstance(listadas, list) and nombre not in listadas:
            continue
        if mtime_json is not None and os.path.getmtime(ruta) < mtime_json - TOLERANCIA_FIG_S:
            print(f"Aviso: {nombre} es mucho más antigua que el JSON -> no se inserta.")
            continue
        out[k] = ruta
    return out


def _num(v):
    try:
        return float(v) if v is not None and not isinstance(v, bool) else None
    except (TypeError, ValueError):
        return None


def _media(m):
    if isinstance(m, dict):
        for k in ("media", "mean", "promedio"):
            if k in m:
                return _num(m[k])
        return None
    return _num(m)


def _std(m):
    if isinstance(m, dict):
        for k in ("std", "desv", "sd"):
            if k in m:
                return _num(m[k])
    return None


def fnum(v, ref=None):
    if v is None:
        return "—"
    r = abs(ref if ref not in (None, 0) else v)
    dec = 0 if r >= 100 else 1 if r >= 10 else 2 if r >= 1 else 3
    return f"{v:.{dec}f}".replace(".", ",")


def media_std(m):
    mu, sd = _media(m), _std(m)
    if mu is None:
        return "—"
    ref = mu if mu != 0 else (sd or 0)
    return f"{fnum(mu, ref)} ± {fnum(sd, ref)}" if sd is not None else fnum(mu, ref)


def evaluar_hipotesis(res):
    """Veredicto de la hipótesis refutable de 03 v2 §3 calculado SOLO con medias del JSON.

    Hipótesis: «Frente al pipeline monolítico, el SMA produce un dataset con menos ruido
    de etiquetas y cero muestras sintéticas físicamente inválidas, con menor carga para
    el revisor que la revisión total, y un modelo con mejor exactitud y menor ECE en alta
    turbidez (≥ 200 NTU).» Se descompone en cinco criterios (medias sobre semillas):
      C1  ruido_etiquetas(SMA)              <  ruido_etiquetas(Monolitico)
      C2  muestras_invalidas_aceptadas(SMA) == 0
      C3  carga_revisor(SMA)                <  carga_revisor(RevisionTotal)
      C4  exactitud_alta_turbidez(SMA)      >  exactitud_alta_turbidez(Monolitico)
      C5  ece_alta_turbidez(SMA)            <  ece_alta_turbidez(Monolitico)
    Veredicto:
      * "se sostiene"               si los 5 criterios se cumplen;
      * "no se sostiene"            si no se cumple ninguno;
      * "se sostiene parcialmente"  en cualquier otro caso;
      * None (datos incompletos)    si falta algún valor necesario.
    No se aplica prueba de significancia: la dispersión (± std) se muestra en la tabla
    para que la audiencia juzgue si las diferencias superan el ruido entre semillas.
    """
    if res is None:
        return None
    conf = res.get("configuraciones", {}) or {}

    def m(cfg, clave):
        return _media((conf.get(cfg) or {}).get(clave))

    def comp(a, b, op):
        if a is None or b is None:
            return None
        return a < b if op == "<" else a > b

    rm, rs = m("Monolitico", "ruido_etiquetas"), m("SMA", "ruido_etiquetas")
    inv = m("SMA", "muestras_invalidas_aceptadas")
    cr, cs = m("RevisionTotal", "carga_revisor"), m("SMA", "carga_revisor")
    em, es = m("Monolitico", "exactitud_alta_turbidez"), m("SMA", "exactitud_alta_turbidez")
    ecm, ecs = m("Monolitico", "ece_alta_turbidez"), m("SMA", "ece_alta_turbidez")
    items = [
        (f"ruido_etiquetas: SMA {fnum(rs)} < Monolitico {fnum(rm)}", comp(rs, rm, "<")),
        (f"muestras_invalidas_aceptadas del SMA = 0 (es {fnum(inv)})",
         None if inv is None else inv == 0),
        (f"carga_revisor: SMA {fnum(cs)} < RevisionTotal {fnum(cr)}", comp(cs, cr, "<")),
        (f"exactitud_alta_turbidez: SMA {fnum(es)} > Monolitico {fnum(em)}", comp(es, em, ">")),
        (f"ece_alta_turbidez: SMA {fnum(ecs)} < Monolitico {fnum(ecm)}", comp(ecs, ecm, "<")),
    ]
    oks = [ok for _, ok in items]
    if any(ok is None for ok in oks):
        veredicto = None
    elif all(oks):
        veredicto = "se sostiene"
    elif not any(oks):
        veredicto = "no se sostiene"
    else:
        veredicto = "se sostiene parcialmente"
    return dict(items=items, veredicto=veredicto, cumplidos=sum(bool(o) for o in oks))


COLOR_VEREDICTO = {"se sostiene": GREEN, "se sostiene parcialmente": AMBER,
                   "no se sostiene": RED}


def imagen_o_marcador(slide, ruta, x, y, w, h, etiqueta):
    if ruta and os.path.isfile(ruta):
        try:
            from PIL import Image
            with Image.open(ruta) as im:
                iw, ih = im.size
            esc = min(w / iw, h / ih)
            pw, ph = iw * esc, ih * esc
            slide.shapes.add_picture(ruta, Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2),
                                     Inches(pw), Inches(ph))
            return True
        except Exception as e:
            print(f"Aviso: no se pudo insertar {os.path.basename(ruta)} ({e}).")
    caja(slide, x, y, w, h,
         [p(PENDIENTE, size=18, bold=True, color=RED, align=PP_ALIGN.CENTER, after=2),
          p(etiqueta, size=13, color=GRAY, align=PP_ALIGN.CENTER, after=0)],
         relleno=LIGHT, borde=STEEL, guion=True, forma=MSO_SHAPE.RECTANGLE)
    return False


def estilo_celda(celda, txt, size=16, bold=False, color=TEXT, relleno=None,
                 align=PP_ALIGN.CENTER):
    celda.text = ""
    tf = celda.text_frame
    tf.word_wrap = True
    celda.margin_left = celda.margin_right = Inches(0.06)
    celda.margin_top = celda.margin_bottom = Inches(0.03)
    celda.vertical_anchor = MSO_ANCHOR.MIDDLE
    _llenar(tf, [p(txt, size=size, bold=bold, color=color, align=align, after=0)])
    if relleno is not None:
        celda.fill.solid()
        celda.fill.fore_color.rgb = relleno


def tabla(slide, x, y, anchos, alto_fila, filas_txt, size=14, resaltar_col=None):
    """filas_txt[0] = encabezado. Devuelve la tabla."""
    nf, nc = len(filas_txt), len(anchos)
    t = slide.shapes.add_table(nf, nc, Inches(x), Inches(y), Inches(sum(anchos)),
                               Inches(alto_fila * nf)).table
    for j, a in enumerate(anchos):
        t.columns[j].width = Inches(a)
    for i in range(nf):
        t.rows[i].height = Inches(alto_fila)
        for j in range(nc):
            v = filas_txt[i][j]
            if i == 0:
                estilo_celda(t.cell(i, j), v, size=size, bold=True, color=WHITE,
                             relleno=TEAL if j == resaltar_col else NAVY,
                             align=PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER)
            else:
                fondo = LIGHT if i % 2 else WHITE
                col = RED if v == "pendiente" else TEXT
                estilo_celda(t.cell(i, j), v, size=size, relleno=fondo, color=col,
                             bold=(j == resaltar_col and v not in ("pendiente", "—")),
                             align=PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER)
    return t


# ---------------------------------------------------------------------------
# Diapositivas
# ---------------------------------------------------------------------------
def d01_portada(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = NAVY
    caja(s, 0.8, 1.3, 0.12, 2.75, relleno=TEAL, forma=MSO_SHAPE.RECTANGLE)
    texto(s, 1.15, 1.1, 11.3, 1.85,
          [p("Un sistema multiagente para producir los tres productos de la tesis",
             size=38, bold=True, color=WHITE, after=4)], anchor=MSO_ANCHOR.BOTTOM)
    texto(s, 1.15, 3.05, 11.3, 1.1,
          [p("Dataset curado · Algoritmo de aumentación (Akkaynak–Treibitz) · Modelo de detección "
             "bayesiano (MC-Dropout) — detección de obstáculos subacuáticos en alta turbidez, "
             "Bahía de Cartagena de Indias", size=20, color=LIGHT2)])
    texto(s, 1.15, 4.45, 11.3, 1.1,
          [p("Oscar Daniel Oviedo Tapia · Maestría en Ingeniería, UTB", size=18, bold=True,
             color=WHITE, after=4),
           p("Curso Sistemas Multiagentes · Noviembre de 2026", size=16, color=LIGHT2)])
    caja(s, 1.15, 5.95, 11.3, 0.95,
         [p(ADVERTENCIA, size=13, italic=True, color=LIGHT2, after=0)],
         relleno=NAVY2, forma=MSO_SHAPE.RECTANGLE, margen=0.14)
    notas(s, "Apertura (30 s). La tesis entrega tres productos: un dataset curado, un algoritmo "
             "de aumentación físicamente informado y un modelo de detección bayesiano. Hoy no "
             "presento un agente que opere en el agua: presento un sistema multiagente fuera de "
             "línea, de ingeniería de datos y entrenamiento, que coordina a quienes producen esos "
             "tres productos. Leer en voz alta la advertencia: escenas sintéticas, anotadores "
             "simulados, constantes sin calibrar y clasificador simplificado.")


def d02_problema(prs):
    s = nueva(prs, "El problema de la tesis y sus tres productos", 2)
    texto(s, 0.5, 1.3, 5.9, 0.45, [p("Problema", size=20, bold=True, color=NAVY)])
    texto(s, 0.5, 1.8, 5.9, 3.95, bullets([
        ["Bahía de Cartagena: el sedimento del ", ("Canal del Dique", {"bold": True}),
         " eleva la turbidez hasta ≈450 NTU (dispersión de Mie)."],
        "No existe un dataset público etiquetado para turbidez sedimentaria alta.",
        "Los detectores actuales (WA-YOLO, YSOOB) son deterministas y se validaron en agua clara.",
        ["Con captura de 8 bits, la señal se pierde por encima de ~200–290 NTU: el modelo debe "
         "poder decir ", ("«no estoy seguro»", {"bold": True}), "."],
    ], size=17, after=10))
    productos = [
        ("①  Dataset curado", "OE1",
         "≥ 12.000 imágenes · 5–450 NTU · 7 supercategorías · κ de Cohen ≥ 0,8 · Zenodo"),
        ("②  Algoritmo de aumentación", "OE2",
         "Akkaynak–Treibitz: β_c(N), B^∞, d(x); sintetiza 5–450 NTU sobre cualquier dataset"),
        ("③  Modelo de detección bayesiano", "OE3",
         "MC-Dropout · mAP@0.5 ≥ 70 % · ECE ≤ 0,05 · incertidumbre aleatoria y epistémica"),
    ]
    for i, (nom, oe, desc) in enumerate(productos):
        y = 1.3 + i * 1.5
        caja(s, 6.75, y, 6.08, 1.36,
             [p([(nom, {"bold": True, "color": NAVY}), ("   " + oe, {"color": TEAL, "size": 14,
                                                                     "bold": True})],
                size=19, after=3),
              p(desc, size=15, color=GRAY, after=0)],
             relleno=LIGHT, anchor=MSO_ANCHOR.MIDDLE, margen=0.2)
        caja(s, 6.75, y, 0.09, 1.36, relleno=GREEN, forma=MSO_SHAPE.RECTANGLE)
    caja(s, 0.5, 5.95, 12.33, 0.9,
         [p([("Estado (nov-2026): ", {"bold": True}),
             "hay prototipo de aumentación y estimador TPI; no hay aún datos de campo anotados "
             "ni modelo entrenado. Este trabajo: un SMA fuera de línea que coordina la producción "
             "de los tres productos."], size=16, color=NAVY, after=0)],
         relleno=LIGHT2, forma=MSO_SHAPE.RECTANGLE, margen=0.15)
    notas(s, "Contexto en un minuto. El problema es de datos y de confiabilidad: no hay datos "
             "locales de turbidez sedimentaria y los detectores no cuantifican su incertidumbre. "
             "La tesis responde con tres productos (OE1, OE2, OE3); nombrarlos siempre igual: "
             "dataset curado, algoritmo de aumentación y modelo de detección bayesiano. Ser "
             "honesto con el estado: la fase de campo y el modelo aún no han empezado.")


def d03_brecha(prs):
    s = nueva(prs, "Cuellos de botella que un SMA puede resolver", 3)
    tarjetas = [
        ("Anotación costosa y κ de Cohen", "Dataset curado",
         "4 anotadores + 1 revisor que adjudica; meta κ de Cohen ≥ 0,8. Revisar todo con humanos "
         "no escala a 12.000 imágenes.", "→ T2 Consenso por regla + HITL"),
        ("Cobertura NTU desbalanceada", "Dataset curado",
         "El campo aporta pocas imágenes de alta turbidez (pico satelital ago–sep, riesgo El "
         "Niño, campañas retrasadas).", "→ Supervisor: AgenteCurador"),
        ("Aumentación sin calibrar", "Algoritmo de aumentación",
         "κ (constante de dispersión) y d(x) ilustrativos: una muestra puede saturarse o perder "
         "la señal en 8 bits y aun así entrar. El TPI premia el ruido (10/10).",
         "→ T3 Debate (generador–crítico)"),
        ("Sin realimentación modelo → datos", "Modelo de detección bayesiano",
         "Exactitud y ECE deben reportarse por nivel de NTU, pero nada conecta «dónde falla el "
         "modelo» con «qué datos faltan».", "→ AgenteEvaluador → AgenteCurador"),
    ]
    w, h = 6.06, 2.12
    for i, (tit, prod, desc, sol) in enumerate(tarjetas):
        x = 0.5 + (i % 2) * (w + 0.21)
        y = 1.3 + (i // 2) * (h + 0.17)
        caja(s, x, y, w, h, relleno=LIGHT, anchor=MSO_ANCHOR.TOP, margen=0.18, parrafos=[
            p([(tit, {"bold": True, "color": NAVY}), ("   " + prod, {"size": 13, "italic": True,
                                                                    "color": TEAL})],
              size=18, after=4),
            p(desc, size=16, color=TEXT, after=4),
            p(sol, size=16, bold=True, color=GREEN, after=0)])
        caja(s, x, y, 0.08, h, relleno=TEAL, forma=MSO_SHAPE.RECTANGLE)
    caja(s, 0.5, 5.97, 12.33, 0.88,
         [p("Hueco común: coordinación. Varias fuentes producen información que hay que "
            "conciliar, validar y versionar → T1 Blackboard (estado compartido versionado)",
            size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER, after=0)],
         relleno=NAVY, forma=MSO_SHAPE.RECTANGLE, margen=0.15)
    notas(s, "Cuatro cuellos de botella documentados en la tesis, uno o dos por producto. "
             "Enfatizar el tercero: con κ (la constante de dispersión, no el κ de Cohen) sin "
             "calibrar, una muestra sintética puede quedar sin información y entrar igual al "
             "dataset; y el TPI no sirve solo para aceptarla, porque premia el ruido. El hueco "
             "común no es de algoritmo sino de coordinación: por eso tiene sentido hablar de "
             "agentes.")


def d04_conceptos(prs):
    s = nueva(prs, "Conceptos del curso aplicados", 4)
    tarjetas = [
        ("T1", "Blackboard (estado compartido versionado)", "S10 diap. 10",
         "Registro del dataset: procedencia, etiqueta NTU y fuente, estado y versión. "
         "Separa observacion / propuesta / decision."),
        ("T2", "Consenso por regla + Aprobación humana ligada a versión (HITL)",
         "S10 diap. 12 · S11 diap. 15–16",
         "Mayoría ≥ 3 de 4 y κ de Cohen por lote; solo escala al RevisorHumano lo no resuelto."),
        ("T3", "Debate (generador–crítico)", "S10 diap. 11",
         "AgenteSintetizador propone; AgenteValidador rechaza con evidencia (REG-1..3); "
         "máx. 3 rondas."),
        ("Top.", "Supervisor", "S10 diap. 6",
         "AgenteCurador integra propuestas, mide cobertura clase × bin NTU y publica dataset_vk."),
    ]
    w = 2.97
    for i, (tag, nombre, fuente, desc) in enumerate(tarjetas):
        x = 0.5 + i * (w + 0.15)
        caja(s, x, 1.3, w, 3.7, relleno=LIGHT, borde=None)
        caja(s, x, 1.3, w, 0.5, [p(tag, size=17, bold=True, color=WHITE, after=0)],
             relleno=TEAL if tag == "Top." else NAVY, forma=MSO_SHAPE.RECTANGLE, margen=0.15)
        texto(s, x + 0.05, 1.86, w - 0.1, 3.1, [
            p(nombre, size=17, bold=True, color=NAVY, after=2),
            p(fuente, size=13, italic=True, color=TEAL, after=6),
            p(desc, size=16, color=TEXT, after=0)], margen=0.1)
    caja(s, 0.5, 5.15, 12.33, 0.92,
         [p([("Soporte metodológico (S6): ", {"bold": True, "color": NAVY}),
             "Monte Carlo multisemilla con bandas de dispersión · Análisis de sensibilidad · "
             "Verificación de modelos. También: Evaluación rigurosa con línea base fuerte (S7, "
             "S10) · Control de concurrencia optimista (S11) · Presupuesto y criterio de parada "
             "(S10)."], size=15, after=0)],
         relleno=LIGHT2, forma=MSO_SHAPE.RECTANGLE, margen=0.15)
    texto(s, 0.5, 6.18, 12.33, 0.8,
          [p([("Descartadas: ", {"bold": True, "color": RED}),
              "subastas (no hay recursos escasos que asignar) · MARL (no hay entorno con "
              "recompensas) · sagas / workflows durables completos (trabajo futuro)."],
             size=15, color=GRAY, after=0)])
    notas(s, "Tres técnicas y una topología, cada una con su semana: Blackboard (S10), Consenso "
             "por regla con HITL (S10 y S11), Debate generador–crítico (S10) y Supervisor (S10). "
             "Lo de S6 no es una integración sino cómo evalúo: varias semillas, sensibilidad y "
             "verificación con pruebas. Mencionar lo descartado muestra criterio: no hay recursos "
             "en disputa ni recompensas que aprender.")


def d05_por_que(prs):
    s = nueva(prs, "¿Por qué SMA y no un pipeline monolítico?", 5)
    texto(s, 0.5, 1.22, 7.3, 0.45,
          [p([("Criterios de descarte de SMA ", {"bold": True, "color": NAVY}),
              ("(S1 diap. 12, 18)", {"italic": True, "color": TEAL, "size": 14})], size=18)])
    filas = [("¿Algoritmo determinista suficiente?",
              "No del todo: el pipeline lineal no concilia, no rechaza ni reacciona → es la "
              "línea base Monolitico"),
             ("¿Objetivos idénticos, sin conflicto?",
              "No: calidad vs. carga_revisor; cantidad sintética vs. validez física"),
             ("¿Sensibilidad extrema a la latencia?",
              "No: proceso fuera de línea; coordinar cuesta poco frente a entrenar")]
    tab = s.shapes.add_table(4, 2, Inches(0.5), Inches(1.75), Inches(7.3), Inches(3.3)).table
    tab.columns[0].width = Inches(2.9)
    tab.columns[1].width = Inches(4.4)
    estilo_celda(tab.cell(0, 0), "Criterio", bold=True, color=WHITE, relleno=NAVY)
    estilo_celda(tab.cell(0, 1), "¿Se cumple aquí?", bold=True, color=WHITE, relleno=NAVY)
    for i, (a, b) in enumerate(filas, start=1):
        fondo = LIGHT if i % 2 else WHITE
        estilo_celda(tab.cell(i, 0), a, relleno=fondo, align=PP_ALIGN.LEFT, size=15)
        estilo_celda(tab.cell(i, 1), b, relleno=fondo, align=PP_ALIGN.LEFT, size=15)
    texto(s, 8.15, 1.22, 4.7, 0.45, [p("Valor diferencial", size=18, bold=True, color=NAVY)])
    texto(s, 8.15, 1.72, 4.7, 3.5, bullets([
        [("Autoridad separada: ", {"bold": True}), "quien genera no acepta; quien anota no "
         "adjudica; solo el Curador publica."],
        [("Trazabilidad: ", {"bold": True}), "cada muestra lleva procedencia y decisiones "
         "(Data Descriptor)."],
        [("Humano eficiente: ", {"bold": True}), "el revisor solo ve lo que el consenso no "
         "resuelve."],
        [("Ciclo cerrado: ", {"bold": True}), "la evaluación por NTU dirige la síntesis."],
    ], size=15, after=7))
    caja(s, 0.5, 5.3, 12.33, 1.58,
         [p("Hipótesis refutable (S1 diap. 17)", size=15, bold=True, color=LIGHT2, after=3),
          p("«Frente al pipeline monolítico, el SMA produce un dataset con menos ruido de "
            "etiquetas y cero muestras sintéticas físicamente inválidas, con menor carga para el "
            "revisor que la revisión total, y un modelo con mejor exactitud y menor ECE en alta "
            "turbidez (≥ 200 NTU).»", size=17, color=WHITE, italic=True, after=0)],
         relleno=NAVY, forma=MSO_SHAPE.RECTANGLE, margen=0.18)
    notas(s, "Aplico los Criterios de descarte de SMA de la semana 1. El primero no se cumple "
             "del todo, y por eso el pipeline lineal entra como línea base Monolitico; además "
             "hay una línea base fuerte, RevisionTotal, que revisa todo con humanos. Hay "
             "tensiones reales entre objetivos y no hay restricción de latencia. La hipótesis "
             "es refutable: si el demo no la muestra, la integración no se justifica.")


def d06_arquitectura(prs):
    s = nueva(prs, "Arquitectura: agentes alrededor del Blackboard", 6)
    nombre = lambda t, c=WHITE, z=14: p(t, size=z, bold=True, color=c, align=PP_ALIGN.CENTER,
                                        after=0)
    sub = lambda t, c=LIGHT2, z=11: p(t, size=z, color=c, align=PP_ALIGN.CENTER, after=0)

    def etiqueta(x, y, w, h, t, c=GRAY, al=PP_ALIGN.CENTER):
        texto(s, x, y, w, h, [p(linea, size=11, color=c, align=al, after=0, bold=True)
                              for linea in t.split("\n")], margen=0.02)

    # --- Izquierda: curación de etiquetas (T2) -------------------------------
    caja(s, 0.3, 1.3, 3.4, 3.25, relleno=LIGHT, borde=TEAL, guion=True, anchor=MSO_ANCHOR.TOP,
         parrafos=[p("T2 · Consenso por regla + HITL", size=12, bold=True, color=TEAL,
                     align=PP_ALIGN.CENTER, after=0)], margen=0.05)
    caja(s, 0.42, 1.7, 3.16, 0.68, [nombre("AgenteIngesta · AgenteTurbidez"),
                                    sub("filtro de nitidez · ntu_estimado, sigma_ntu")],
         relleno=NAVY2, margen=0.03)
    caja(s, 0.42, 2.5, 3.16, 0.68, [nombre("AgenteAnotador ×4"),
                                    sub("Anotador1…Anotador4 · propose(clase)")],
         relleno=NAVY2, margen=0.03)
    caja(s, 0.42, 3.3, 3.16, 0.68, [nombre("AgenteAdjudicador"),
                                    sub("mayoría ≥ 3/4 · κ de Cohen por lote")],
         relleno=NAVY2, margen=0.03)
    etiqueta(0.42, 4.05, 3.16, 0.42, "sin consenso o κ de Cohen < 0,8 → escala", c=AMBER)
    caja(s, 0.3, 4.95, 3.4, 0.68, [nombre("RevisorHumano", c=NAVY), sub("HITL ligado a versión",
                                                                        c=GRAY)],
         relleno=PALE_AMBER, borde=AMBER, grosor=1.5, margen=0.03)
    flecha(s, 2.0, 4.55, 2.0, 4.95, color=AMBER, grosor=2.0, doble=True, guion=True)
    etiqueta(2.1, 4.56, 2.25, 0.38, "request(muestra@versión)", c=AMBER, al=PP_ALIGN.LEFT)

    # --- Centro: Curador (Supervisor) + Blackboard ---------------------------
    caja(s, 4.4, 1.3, 3.6, 0.8, [nombre("AgenteCurador", z=15),
                                 sub("Supervisor · mide cobertura clase × bin NTU")],
         relleno=TEAL, margen=0.03)
    caja(s, 4.4, 2.45, 3.6, 2.75,
         [p("Blackboard", size=18, bold=True, color=NAVY, align=PP_ALIGN.CENTER, after=0),
          p("(estado compartido versionado)", size=11, color=GRAY, align=PP_ALIGN.CENTER,
            after=8),
          p("observacion · propuesta · decision", size=13, color=TEXT, align=PP_ALIGN.CENTER,
            after=4),
          p("clave · valor · version · procedencia", size=12, color=STEEL, align=PP_ALIGN.CENTER,
            after=2),
          p("tipo · iteracion", size=12, color=STEEL, align=PP_ALIGN.CENTER, after=6),
          p("Control de concurrencia optimista", size=11, color=STEEL, align=PP_ALIGN.CENTER,
            after=0)],
         relleno=LIGHT2, borde=NAVY, grosor=2, forma=MSO_SHAPE.RECTANGLE)
    flecha(s, 6.2, 2.1, 6.2, 2.45, doble=True)
    flecha(s, 3.7, 3.0, 4.4, 3.0)
    etiqueta(3.7, 2.5, 0.7, 0.48, "propose\ndecision", c=NAVY2)

    # --- Derecha: Debate (T3) -------------------------------------------------
    caja(s, 8.7, 2.45, 4.35, 1.65, relleno=LIGHT, borde=TEAL, guion=True, anchor=MSO_ANCHOR.TOP,
         parrafos=[p("T3 · Debate (generador–crítico) · máx. 3 rondas", size=12, bold=True,
                     color=TEAL, align=PP_ALIGN.CENTER, after=0)], margen=0.05)
    caja(s, 8.82, 2.85, 1.85, 0.78, [nombre("AgenteSintetizador", z=12),
                                     sub("generador · Akkaynak–Treibitz", z=10)],
         relleno=NAVY2, margen=0.02)
    caja(s, 11.08, 2.85, 1.85, 0.78, [nombre("AgenteValidador", z=12),
                                      sub("crítico · REG-1..3", z=10)],
         relleno=RED, margen=0.02)
    flecha(s, 10.67, 3.05, 11.08, 3.05, color=TEAL)
    flecha(s, 11.08, 3.42, 10.67, 3.42, color=RED, guion=True)
    etiqueta(8.75, 3.66, 4.25, 0.4, "propose → · ← accept-proposal / reject-proposal (evidencia)",
             c=GRAY)
    # Curador -> Sintetizador (request)
    flecha(s, 8.0, 1.75, 9.75, 2.45, color=TEAL)
    etiqueta(8.3, 1.3, 3.0, 0.4, "request(clase, bin NTU, n)", c=TEAL, al=PP_ALIGN.LEFT)
    # Debate -> Blackboard
    flecha(s, 8.7, 3.8, 8.0, 3.8)
    etiqueta(8.0, 3.85, 0.7, 0.5, "inform\nacept.", c=NAVY2)

    # --- Evaluador --------------------------------------------------------------
    caja(s, 8.7, 4.42, 2.1, 0.85, [nombre("AgenteEvaluador", z=13),
                                   sub("MC-Dropout, T = 20", z=10)],
         relleno=NAVY2, margen=0.02)
    flecha(s, 8.0, 4.85, 8.7, 4.85, doble=True, guion=True)
    etiqueta(7.15, 5.28, 1.6, 0.5, "lee dataset_vk ·\ninforme por bin NTU", c=NAVY2,
             al=PP_ALIGN.RIGHT)

    # --- Productos (banda inferior) -------------------------------------------
    caja(s, 4.4, 5.85, 3.6, 0.98, [nombre("①  Dataset curado", z=15),
                                   sub("dataset_v1, v2, v3 con procedencia", c=WHITE, z=12)],
         relleno=GREEN, margen=0.04)
    flecha(s, 6.2, 5.2, 6.2, 5.85, color=GREEN, grosor=2.5)
    etiqueta(4.45, 5.3, 1.7, 0.45, "publica", c=GREEN, al=PP_ALIGN.RIGHT)
    caja(s, 8.7, 5.85, 2.1, 0.98, [nombre("③  Modelo de detección bayesiano", z=13),
                                   sub("ECE por bin NTU", c=WHITE, z=11)],
         relleno=GREEN, margen=0.03)
    flecha(s, 9.75, 5.27, 9.75, 5.85, color=GREEN, grosor=2.5)
    caja(s, 10.95, 5.85, 2.1, 0.98, [nombre("②  Algoritmo de aumentación", z=13),
                                     sub("validado por REG-1..3", c=WHITE, z=11)],
         relleno=GREEN, margen=0.03)
    flecha(s, 12.0, 4.1, 12.0, 5.85, color=GREEN, grosor=2.5)
    etiqueta(12.08, 4.6, 0.95, 0.7, "lotes\naceptados", c=GREEN, al=PP_ALIGN.LEFT)

    # Leyenda
    texto(s, 0.3, 5.85, 3.95, 1.0, [
        p([("━ ", {"color": TEAL, "bold": True}), "pedido / propuesta   ",
           ("━ ", {"color": RED, "bold": True}), "crítica"], size=12, after=2),
        p([("- - ", {"color": AMBER, "bold": True}), "escalamiento HITL   ",
           ("━ ", {"color": GREEN, "bold": True}), "hacia un producto"], size=12, after=2),
        p("Solo el AgenteCurador publica versiones.", size=12, italic=True, color=GRAY,
          after=0)], margen=0.04)
    notas(s, "Recorrer en sentido horario. A la izquierda, la curación de etiquetas: "
             "AgenteIngesta filtra frames, AgenteTurbidez estima el NTU, cuatro anotadores "
             "proponen y el AgenteAdjudicador aplica la regla; solo lo no resuelto va al "
             "RevisorHumano. Arriba, el AgenteCurador como Supervisor: mide la cobertura y pide "
             "lotes. A la derecha, el debate: el Sintetizador propone y el Validador critica con "
             "REG-1..3. Abajo, el AgenteEvaluador entrena el MC-Dropout y devuelve exactitud y "
             "ECE por bin NTU al Curador. En verde, los tres productos: el dataset versionado, "
             "el algoritmo de aumentación validado y el modelo bayesiano.")


def d07_ciclo(prs, figs):
    s = nueva(prs, "Ciclo de curación: consenso + HITL y debate", 7)

    def lane_header(x, w, t):
        caja(s, x, 1.25, w, 0.42, [p(t, size=15, bold=True, color=WHITE, after=0)],
             relleno=NAVY, forma=MSO_SHAPE.RECTANGLE, margen=0.12)

    def bx(x, y, w, h, segs, relleno=LIGHT, borde=None, color=TEXT, size=14):
        return caja(s, x, y, w, h, [p(segs, size=size, color=color, after=0)], relleno=relleno,
                    borde=borde, margen=0.08)

    # Carril T2
    lane_header(0.5, 6.0, "T2 · Consenso por regla + HITL (cada muestra)")
    bx(0.5, 1.8, 6.0, 0.55, [("Anotador1…Anotador4", {"bold": True}),
                             " → 4 propuestas de clase en el Blackboard"])
    flecha(s, 3.5, 2.35, 3.5, 2.55, color=STEEL)
    bx(0.5, 2.55, 6.0, 0.62, [("AgenteAdjudicador: ", {"bold": True}),
                              "¿mayoría ≥ 3 de 4 y κ de Cohen del lote ≥ 0,8?"],
       relleno=PALE_AMBER, borde=AMBER)
    flecha(s, 1.9, 3.17, 1.9, 3.4, color=GREEN)
    flecha(s, 5.1, 3.17, 5.1, 3.4, color=AMBER)
    bx(0.5, 3.4, 2.85, 0.75, [("Sí → ", {"bold": True, "color": GREEN}),
                              "decision automática (fuente: consenso)"], relleno=PALE_GREEN)
    bx(3.65, 3.4, 2.85, 0.75, [("No → ", {"bold": True, "color": AMBER}),
                               "RevisorHumano: request(muestra@versión)"], relleno=PALE_AMBER)
    flecha(s, 1.9, 4.15, 1.9, 4.38, color=STEEL)
    flecha(s, 5.1, 4.15, 5.1, 4.38, color=STEEL)
    bx(0.5, 4.38, 6.0, 0.62, ["decision en el Blackboard; si la muestra cambió durante la "
                              "espera, se vuelve a pedir (+1 carga_revisor)"], size=13)

    # Carril T3
    lane_header(6.83, 6.0, "T3 · Debate (generador–crítico) (cada lote)")
    bx(6.83, 1.8, 6.0, 0.55, [("AgenteCurador ", {"bold": True}),
                              "→ request(clase, bin NTU, n) al bin débil"])
    flecha(s, 9.6, 2.35, 9.6, 2.55, color=STEEL)
    bx(6.83, 2.55, 4.6, 0.62, [("AgenteSintetizador ", {"bold": True}),
                               "propone lote (Akkaynak–Treibitz)"])
    flecha(s, 9.1, 3.17, 9.1, 3.4, color=STEEL)
    bx(6.83, 3.4, 4.6, 0.75, [("AgenteValidador: ", {"bold": True}),
                              "REG-1 monotonía · REG-2 señal perdida · REG-3 saturación"],
       relleno=PALE_RED, borde=RED)
    # bucle de rechazo
    caja(s, 11.6, 2.55, 1.23, 1.6,
         [p("reject-proposal + evidencia: ajusta y reintenta (≤ 3 rondas)", size=11,
            color=RED, bold=True, align=PP_ALIGN.CENTER, after=0)],
         relleno=WHITE, borde=RED, guion=True, margen=0.05)
    flecha(s, 11.43, 3.78, 11.6, 3.78, color=RED)
    flecha(s, 11.6, 2.86, 11.43, 2.86, color=RED)
    flecha(s, 9.1, 4.15, 9.1, 4.38, color=STEEL)
    bx(6.83, 4.38, 6.0, 0.62, [("accept-proposal", {"bold": True, "color": GREEN}),
                               " → inform al Blackboard · tras 3 rondas: se descarta y registra"],
       size=13)

    # Franja de iteración
    caja(s, 0.5, 5.12, 12.33, 0.42,
         [p("Iteración k: publica dataset_vk → AgenteEvaluador → prioriza bins débiles · "
            "máx. 3 iteraciones · presupuesto fijo",
            size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER, after=0)],
         relleno=TEAL, forma=MSO_SHAPE.RECTANGLE, margen=0.06)
    imagen_o_marcador(s, figs.get("aumentacion"), 0.5, 5.62, 12.33, 1.38,
                      "04_fig_aumentacion.png · escena en 13 niveles NTU con rechazos REG")
    notas(s, "Dos carriles. Izquierda, cada muestra: la regla de mayoría resuelve la mayoría "
             "de los casos y el κ de Cohen por lote detecta lotes problemáticos; solo esos van al "
             "RevisorHumano, y la aprobación queda ligada a la versión de la muestra. Derecha, "
             "cada lote sintético: el Validador no opina, señala la regla violada con evidencia "
             "medible (REG-1 monotonía del TPI o del backscatter con el NTU objetivo, REG-2 "
             "contraste del objeto menor que 2 niveles de gris en 8 bits, REG-3 saturación al "
             "velo B^∞). Hay presupuesto y criterio de parada: 3 rondas y 3 iteraciones. Abajo, "
             "la figura de aumentación con los rechazos marcados.")


METRICAS = ["ruido_etiquetas", "carga_revisor", "muestras_invalidas_aceptadas", "cobertura_ntu",
            "exactitud_alta_turbidez", "ece_alta_turbidez"]


def d08_resultados(prs, res, figs):
    s = nueva(prs, "Demo y resultados: Escenario Bahía sintética", 8)
    conf = (res or {}).get("configuraciones", {}) or {}
    filas = [["Métrica (media ± std)"] + CONFIGS]
    for clave in METRICAS:
        fila = [clave]
        for c in CONFIGS:
            fila.append("pendiente" if res is None else media_std((conf.get(c) or {}).get(clave)))
        filas.append(fila)
    tabla(s, 0.5, 1.25, [3.25, 1.55, 1.55, 1.55], 0.42, filas, size=14, resaltar_col=3)

    hip = evaluar_hipotesis(res)
    par = [p("Hipótesis refutable (03 §3)", size=16, bold=True, color=NAVY, after=4)]
    if hip is None:
        par.append(p(PENDIENTE, size=18, bold=True, color=RED, after=4))
        par.append(p("Se completa al ejecutar 04_demo_sma_tesis.ipynb; el veredicto se calcula "
                     "solo desde 04_resultados_demo.json.", size=13, color=GRAY, after=0))
    else:
        for txt_, ok in hip["items"]:
            marca, col = ("Sí", GREEN) if ok else (("No", RED) if ok is not None else ("—", GRAY))
            par.append(p([(marca + "  ", {"bold": True, "color": col}), txt_], size=12, after=2))
        v = hip["veredicto"]
        if v is None:
            par.append(p("Veredicto: datos incompletos", size=15, bold=True, color=GRAY, after=2))
        else:
            par.append(p(f"Veredicto: {v} ({hip['cumplidos']}/5)", size=15, bold=True,
                         color=COLOR_VEREDICTO[v], after=2))
        ver = res.get("verificacion") or {}
        if ver:
            par.append(p(f"Verificación de modelos: {ver.get('pruebas_ok', '—')}/"
                         f"{ver.get('pruebas_total', '—')} pruebas OK", size=12, color=GRAY,
                         after=0))
    caja(s, 8.65, 1.25, 4.18, 2.94, par, relleno=LIGHT, anchor=MSO_ANCHOR.TOP, margen=0.13)

    imagen_o_marcador(s, figs.get("curacion"), 0.5, 4.3, 6.05, 1.62,
                      "04_fig_curacion.png · cobertura antes/después y escalamientos")
    imagen_o_marcador(s, figs.get("metricas"), 6.78, 4.3, 6.05, 1.62,
                      "04_fig_metricas.png · métricas por configuración")
    semillas = (res or {}).get("semillas")
    sem = f"{semillas} semillas por configuración" if semillas else "≥ 10 semillas por configuración (previsto)"
    texto(s, 0.5, 5.95, 12.33, 0.32, [p(f"Monte Carlo multisemilla con bandas de dispersión · {sem} · "
                                        "mismas semillas y mismo presupuesto de muestras",
                                        size=12, color=GRAY, after=0)], margen=0.02)
    advertencia(s, y=6.3, h=0.7, size=12)
    notas(s, "Leer la tabla por filas, comparando siempre con las dos líneas base: frente a "
             "Monolitico miro ruido_etiquetas, muestras_invalidas_aceptadas y el desempeño en "
             "alta turbidez; frente a RevisionTotal miro carga_revisor, porque RevisionTotal es "
             "la línea base fuerte de calidad. El veredicto de la derecha se calcula "
             "automáticamente desde 04_resultados_demo.json con cinco criterios; no hay prueba "
             "de significancia, así que mirar el ± std antes de afirmar una diferencia. Cifras "
             "exactas: ver 04_resultados_demo.txt.")


def d09_ntu(prs, res, figs):
    s = nueva(prs, "Por bin NTU, sensibilidad y limitaciones", 9)
    texto(s, 0.5, 1.2, 7.4, 0.42,
          [p([("Exactitud y ECE por bin NTU ", {"bold": True, "color": NAVY}),
              ("(bajo · medio · alto · extremo)", {"size": 13, "color": TEAL, "italic": True})],
             size=16, after=0)])
    pb = (res or {}).get("por_bin_ntu") or {}
    if figs.get("por_ntu"):
        imagen_o_marcador(s, figs["por_ntu"], 0.5, 1.65, 7.4, 2.55, "04_fig_por_ntu.png")
    elif res is not None and pb.get("exactitud"):
        bins = pb.get("bins") or BINS
        filas = [["exactitud / ECE"] + list(bins)]
        for c in CONFIGS:
            ex = (pb.get("exactitud") or {}).get(c) or []
            ec = (pb.get("ece") or {}).get(c) or []
            fila = [c]
            for i in range(len(bins)):
                a = fnum(_media(ex[i])) if i < len(ex) else "—"
                b = fnum(_media(ec[i])) if i < len(ec) else "—"
                fila.append(f"{a} / {b}")
            filas.append(fila)
        tabla(s, 0.5, 1.75, [2.0] + [5.4 / len(bins)] * len(bins), 0.45, filas, size=13)
    else:
        imagen_o_marcador(s, None, 0.5, 1.65, 7.4, 2.55,
                          "04_fig_por_ntu.png · exactitud y ECE por bin NTU")

    texto(s, 0.5, 4.3, 7.4, 0.4,
          [p([("Análisis de sensibilidad ", {"bold": True, "color": NAVY}),
              ("exactitud_alta_turbidez según κ (constante de dispersión)",
               {"size": 13, "color": TEAL, "italic": True})], size=16, after=0)])
    sk = (res or {}).get("sensibilidad_kappa") or {}
    kappas = sk.get("kappa") or [0.0020, 0.0032, 0.0045]
    filas = [["Configuración"] + [f"κ = {k:.4f}".replace(".", ",") if _num(k) is not None
                                  else str(k) for k in kappas]]
    for c in CONFIGS:
        serie = ((sk.get("exactitud_alta_turbidez") or {}).get(c)) or []
        fila = [c]
        for i in range(len(kappas)):
            if res is None:
                fila.append("pendiente")
            else:
                fila.append(media_std(serie[i]) if i < len(serie) else "—")
        filas.append(fila)
    tabla(s, 0.5, 4.72, [2.0] + [5.4 / len(kappas)] * len(kappas), 0.36, filas, size=13)

    texto(s, 8.2, 1.2, 4.65, 0.42, [p("Limitaciones", size=18, bold=True, color=RED, after=0)])
    texto(s, 8.2, 1.68, 4.65, 4.55, bullets([
        "Escenas procedurales 64×64 con un objeto: no son imágenes de la bahía.",
        "Anotadores con errores independientes por construcción: el consenso no es verdad (S10).",
        "κ (constante de dispersión) y d(x) sin calibrar: los umbrales de REG-2/REG-3 se moverán.",
        "Validador y Sintetizador comparten la física: la «verdad física» solo existe en el demo.",
        "Clasificación MC-Dropout, no detección: exactitud en lugar de mAP.",
    ], size=16, after=7))
    advertencia(s, y=6.3, h=0.7, size=12)
    notas(s, "El argumento de la tesis está en los bins alto y extremo: ahí la señal se pierde y "
             "ahí debería verse la diferencia entre configuraciones; en el bin bajo las tres "
             "deberían parecerse. La sensibilidad a κ (la constante de dispersión, no el κ de "
             "Cohen) dice si la conclusión depende de una constante que aún no está calibrada. "
             "Ser explícito: esto es verificación de la lógica de coordinación, no validación con "
             "datos reales. Cifras exactas: ver 04_resultados_demo.txt.")


def d10_conclusiones(prs, res):
    s = nueva(prs, "Conclusiones y trabajo futuro", 10)
    hip = evaluar_hipotesis(res)
    v = hip["veredicto"] if hip else None
    if v is None:
        hip_txt = [("Hipótesis en el demo: ", {"bold": True}),
                   (PENDIENTE, {"bold": True, "color": RED})]
    else:
        hip_txt = [("Hipótesis en el demo: ", {"bold": True}),
                   (v, {"bold": True, "color": COLOR_VEREDICTO[v]}),
                   f" ({hip['cumplidos']}/5 criterios; 04_resultados_demo.json)."]
    texto(s, 0.5, 1.3, 6.1, 0.45, [p("Conclusiones", size=20, bold=True, color=NAVY)])
    texto(s, 0.5, 1.85, 6.1, 4.1, bullets([
        "El SMA no reemplaza los tres productos: coordina a quienes los producen.",
        "Separar generar / aceptar y anotar / adjudicar evita que un error se propague en silencio.",
        "El Blackboard deja, por muestra, la trazabilidad que exige el Data Descriptor.",
        hip_txt,
    ], size=17, after=10))
    texto(s, 6.9, 1.3, 5.95, 0.45, [p("Trabajo futuro", size=20, bold=True, color=NAVY)])
    texto(s, 6.9, 1.85, 5.95, 4.1, bullets([
        "Calibrar κ (constante de dispersión) y β_c(N) con pares imagen–NTU de la pecera y del campo.",
        "Aplicar el ciclo al dataset real de 12.000 imágenes (CVAT/COCO, anotadores reales).",
        "Sustituir el clasificador por WA-YOLO/YSOOB + MC-Dropout y medir mAP@0.5 y ECE.",
        "Workflows durables (S11) para campañas largas de anotación.",
    ], size=17, after=10, marca="→"))
    caja(s, 0.5, 6.05, 12.33, 0.8,
         [p("«El número de agentes no es una medida de calidad» (S1): cada agente aquí aporta "
            "una responsabilidad distinta y medible.", size=17, color=WHITE, italic=True,
            align=PP_ALIGN.CENTER, after=0)],
         relleno=NAVY, forma=MSO_SHAPE.RECTANGLE, margen=0.15)
    notas(s, "Cerrar con el mensaje central: el aporte no es tener más agentes, sino separar "
             "autoridades con reglas verificables para que los tres productos salgan con "
             "calidad y trazabilidad. Decir el veredicto tal como sale del JSON, incluso si es "
             "parcial o negativo: la hipótesis es refutable. Abrir a preguntas.")


# ---------------------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(description="Genera 05_presentacion.pptx")
    base_def = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--dir", default=base_def, help="carpeta con 04_resultados_demo.json y figuras")
    ap.add_argument("--salida", default=None, help="ruta del .pptx de salida")
    a = ap.parse_args(argv)
    base = os.path.abspath(a.dir)
    salida = a.salida or os.path.join(base_def, "05_presentacion.pptx")

    res, mtime = cargar_resultados(base)
    figs = rutas_figuras(base, res, mtime)
    prs = Presentation()
    prs.slide_width = Inches(ANCHO)
    prs.slide_height = Inches(ALTO)
    d01_portada(prs)
    d02_problema(prs)
    d03_brecha(prs)
    d04_conceptos(prs)
    d05_por_que(prs)
    d06_arquitectura(prs)
    d07_ciclo(prs, figs)
    d08_resultados(prs, res, figs)
    d09_ntu(prs, res, figs)
    d10_conclusiones(prs, res)
    prs.save(salida)
    usadas = [os.path.basename(f) for f in figs.values() if f]
    hip = evaluar_hipotesis(res)
    print(f"OK: {salida} ({len(prs.slides)} diapositivas). "
          f"JSON válido: {'sí' if res else 'no'}; figuras: {usadas or 'ninguna'}; "
          f"veredicto: {hip['veredicto'] if hip else 'pendiente'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

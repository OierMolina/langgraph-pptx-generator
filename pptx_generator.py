from typing import Annotated
from pathlib import Path
import re

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.util import Inches, Pt
from langchain_core.tools import tool


@tool
def generar_presentacion(
    tema: str,
    diapositivas: Annotated[
        list[dict],
        (
            "Lista de diapositivas. Cada elemento debe ser un diccionario con "
            "las claves exactas 'titulo' y 'puntos', donde 'puntos' es una lista de strings."
        ),
    ],
    estilo: str,
) -> str:
    """Genera una presentación PowerPoint simple a partir de un tema y una lista de diapositivas."""
    print(f"Generando presentación: tema='{tema}', diapositivas={len(diapositivas)}")
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    if estilo == "profesional":
        fondo = RGBColor(248, 250, 252)
        panel = RGBColor(255, 255, 255)
        acento = RGBColor(30, 64, 175)
        color_titulo = RGBColor(15, 23, 42)
        color_texto = RGBColor(51, 65, 85)
        color_subtitulo = RGBColor(100, 116, 139)
    else:
        fondo = RGBColor(255, 247, 237)
        panel = RGBColor(255, 251, 245)
        acento = RGBColor(234, 88, 12)
        color_titulo = RGBColor(124, 45, 18)
        color_texto = RGBColor(154, 52, 18)
        color_subtitulo = RGBColor(194, 65, 12)

    slide_titulo = prs.slides.add_slide(prs.slide_layouts[6])
    slide_titulo.background.fill.solid()
    slide_titulo.background.fill.fore_color.rgb = fondo

    banda = slide_titulo.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0), Inches(0), Inches(0.55), prs.slide_height
    )
    banda.fill.solid()
    banda.fill.fore_color.rgb = acento
    banda.line.fill.background()

    tarjeta = slide_titulo.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(1.05), Inches(0.75), Inches(10.9), Inches(5.8)
    )
    tarjeta.fill.solid()
    tarjeta.fill.fore_color.rgb = panel
    tarjeta.line.color.rgb = RGBColor(226, 232, 240)

    etiqueta = slide_titulo.shapes.add_textbox(Inches(1.5), Inches(1.2), Inches(3.4), Inches(0.45))
    etiqueta_tf = etiqueta.text_frame
    etiqueta_tf.text = estilo.upper()
    etiqueta_p = etiqueta_tf.paragraphs[0]
    etiqueta_p.font.size = Pt(12)
    etiqueta_p.font.bold = True
    etiqueta_p.font.color.rgb = acento

    titulo_box = slide_titulo.shapes.add_textbox(Inches(1.45), Inches(1.8), Inches(9.7), Inches(2.1))
    titulo_tf = titulo_box.text_frame
    titulo_tf.word_wrap = True
    titulo_tf.text = tema
    titulo_principal = titulo_tf.paragraphs[0].font
    titulo_principal.size = Pt(28)
    titulo_principal.bold = True
    titulo_principal.color.rgb = color_titulo

    if estilo == "profesional":
        subtitulo_texto = "Resumen ejecutivo con un enfoque claro, ordenado y facil de presentar."
    elif estilo == "creativo":
        subtitulo_texto = "Una mirada dinamica al tema, pensada para captar atencion e inspirar ideas."
    else:
        subtitulo_texto = "Presentacion generada automaticamente."

    subtitulo = slide_titulo.shapes.add_textbox(Inches(1.5), Inches(4.45), Inches(8.9), Inches(1.0))
    subtitulo_tf = subtitulo.text_frame
    subtitulo_tf.word_wrap = True
    subtitulo_tf.text = subtitulo_texto
    subtitulo_font = subtitulo_tf.paragraphs[0].font
    subtitulo_font.size = Pt(16)
    subtitulo_font.color.rgb = color_subtitulo

    pie = slide_titulo.shapes.add_textbox(Inches(1.5), Inches(5.8), Inches(4.5), Inches(0.4))
    pie_tf = pie.text_frame
    pie_tf.text = "Presentacion generada automaticamente"
    pie_p = pie_tf.paragraphs[0]
    pie_p.font.size = Pt(10)
    pie_p.font.color.rgb = color_subtitulo

    for diapositiva in diapositivas:
        if isinstance(diapositiva, str):
            diapositiva = {"titulo": diapositiva, "puntos": []}

        slide = prs.slides.add_slide(prs.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = fondo

        cabecera = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0), Inches(0), prs.slide_width, Inches(0.65)
        )
        cabecera.fill.solid()
        cabecera.fill.fore_color.rgb = acento
        cabecera.line.fill.background()

        titulo_box = slide.shapes.add_textbox(Inches(0.85), Inches(1.0), Inches(11.1), Inches(0.8))
        titulo_tf = titulo_box.text_frame
        titulo_tf.word_wrap = True
        titulo_tf.text = diapositiva.get("titulo", "Diapositiva")
        titulo_slide = titulo_tf.paragraphs[0].font
        titulo_slide.size = Pt(24)
        titulo_slide.bold = True
        titulo_slide.color.rgb = color_titulo

        panel_contenido = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.9), Inches(11.4), Inches(4.7)
        )
        panel_contenido.fill.solid()
        panel_contenido.fill.fore_color.rgb = panel
        panel_contenido.line.color.rgb = RGBColor(226, 232, 240)

        contenido = slide.shapes.add_textbox(Inches(1.15), Inches(2.3), Inches(10.5), Inches(3.9))
        text_frame = contenido.text_frame
        text_frame.word_wrap = True

        puntos = diapositiva.get("puntos") or diapositiva.get("contenido") or []
        for indice, punto in enumerate(puntos):
            if indice == 0:
                parrafo = text_frame.paragraphs[0]
            else:
                parrafo = text_frame.add_paragraph()
            parrafo.text = f"• {punto}"
            parrafo.level = 0
            parrafo.font.size = Pt(20 if estilo == "creativo" else 18)
            parrafo.font.color.rgb = color_texto
            parrafo.space_after = Pt(10)

    base_name = re.sub(r"[^a-z0-9]+", "_", tema.lower()).strip("_")
    if not base_name:
        base_name = "presentacion_generada"

    output_path = Path(f"{base_name}.pptx")
    if output_path.exists():
        indice = 2
        while True:
            candidato = Path(f"{base_name}_{indice}.pptx")
            if not candidato.exists():
                output_path = candidato
                break
            indice += 1

    prs.save(output_path)
    return f"SUCCESS: PowerPoint generado como {output_path.name}"

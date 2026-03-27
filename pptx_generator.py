from pathlib import Path
import re
from typing import Annotated

from langchain_core.tools import tool
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.lang import MSO_LANGUAGE_ID
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.util import Inches, Pt

from visual_generator import generar_recursos_visuales


def _aplicar_fondo(slide, color: RGBColor) -> None:
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def _estilizar_parrafo(parrafo, color: RGBColor, size: int, bold: bool = False) -> None:
    parrafo.font.color.rgb = color
    parrafo.font.size = Pt(size)
    parrafo.font.bold = bold
    parrafo.font.language_id = MSO_LANGUAGE_ID.SPANISH_MODERN_SORT


@tool
def generar_presentacion(
    tema: str,
    diapositivas: Annotated[
        list[dict],
        (
            "Lista de diapositivas. Cada elemento debe ser un diccionario con "
            "las claves 'titulo' y 'puntos', donde 'puntos' es una lista de strings. "
            "Tambien puede incluir 'imagen_query' y 'imagen_path'."
        ),
    ],
    estilo: str,
) -> str:
    """Genera una presentación PowerPoint con texto, estilo visual y apoyo visual por diapositiva."""
    print(f"Generando presentación: tema='{tema}', diapositivas={len(diapositivas)}")

    if not any(isinstance(diapositiva, dict) and diapositiva.get("imagen_path") for diapositiva in diapositivas):
        visuales = generar_recursos_visuales.invoke(
            {"tema": tema, "diapositivas": diapositivas, "estilo": estilo}
        )
        diapositivas = visuales["diapositivas"]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    if estilo == "profesional":
        fondo = RGBColor(244, 247, 251)
        panel = RGBColor(255, 255, 255)
        acento = RGBColor(37, 99, 235)
        color_titulo = RGBColor(15, 23, 42)
        color_texto = RGBColor(51, 65, 85)
        color_subtitulo = RGBColor(100, 116, 139)
        color_ligero = RGBColor(219, 234, 254)
    else:
        fondo = RGBColor(255, 248, 240)
        panel = RGBColor(255, 255, 255)
        acento = RGBColor(234, 88, 12)
        color_titulo = RGBColor(127, 29, 29)
        color_texto = RGBColor(122, 54, 24)
        color_subtitulo = RGBColor(194, 65, 12)
        color_ligero = RGBColor(255, 237, 213)

    portada_imagen = None
    if diapositivas:
        posible_portada = diapositivas[0].get("imagen_path")
        if posible_portada and Path(posible_portada).exists():
            portada_imagen = posible_portada

    slide_titulo = prs.slides.add_slide(prs.slide_layouts[6])
    _aplicar_fondo(slide_titulo, fondo)

    barra_superior = slide_titulo.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0), Inches(0), prs.slide_width, Inches(0.28)
    )
    barra_superior.fill.solid()
    barra_superior.fill.fore_color.rgb = acento
    barra_superior.line.fill.background()

    tarjeta = slide_titulo.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(0.9), Inches(11.5), Inches(5.7)
    )
    tarjeta.fill.solid()
    tarjeta.fill.fore_color.rgb = panel
    tarjeta.line.color.rgb = color_ligero

    if portada_imagen:
        marco_portada = slide_titulo.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(8.95), Inches(1.25), Inches(2.85), Inches(3.85)
        )
        marco_portada.fill.solid()
        marco_portada.fill.fore_color.rgb = panel
        marco_portada.line.color.rgb = color_ligero
        slide_titulo.shapes.add_picture(str(portada_imagen), Inches(9.15), Inches(1.45), width=Inches(2.45), height=Inches(3.45))

    etiqueta_bg = slide_titulo.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(1.2), Inches(1.22), Inches(1.6), Inches(0.42)
    )
    etiqueta_bg.fill.solid()
    etiqueta_bg.fill.fore_color.rgb = color_ligero
    etiqueta_bg.line.fill.background()

    etiqueta = slide_titulo.shapes.add_textbox(Inches(1.32), Inches(1.27), Inches(1.2), Inches(0.24))
    etiqueta_tf = etiqueta.text_frame
    etiqueta_tf.text = estilo.upper()
    _estilizar_parrafo(etiqueta_tf.paragraphs[0], acento, 10, bold=True)

    titulo_box = slide_titulo.shapes.add_textbox(Inches(1.22), Inches(1.95), Inches(7.15), Inches(1.7))
    titulo_tf = titulo_box.text_frame
    titulo_tf.word_wrap = True
    titulo_tf.text = tema
    _estilizar_parrafo(titulo_tf.paragraphs[0], color_titulo, 25, bold=True)

    subtitulo_texto = (
        "Panorama visual y sintético para explicar el tema con claridad."
        if estilo == "profesional"
        else "Recorrido visual pensado para captar atención y dejar ideas claras."
    )
    subtitulo_box = slide_titulo.shapes.add_textbox(Inches(1.22), Inches(3.6), Inches(7.0), Inches(0.85))
    subtitulo_tf = subtitulo_box.text_frame
    subtitulo_tf.word_wrap = True
    subtitulo_tf.text = subtitulo_texto
    _estilizar_parrafo(subtitulo_tf.paragraphs[0], color_subtitulo, 14)

    resumen_bg = slide_titulo.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(1.22), Inches(4.65), Inches(5.3), Inches(1.15)
    )
    resumen_bg.fill.solid()
    resumen_bg.fill.fore_color.rgb = color_ligero
    resumen_bg.line.fill.background()

    resumen = slide_titulo.shapes.add_textbox(Inches(1.48), Inches(4.92), Inches(4.8), Inches(0.5))
    resumen_tf = resumen.text_frame
    resumen_texto = " | ".join(diapositivas[0].get("puntos", [])[:2]) if diapositivas else ""
    resumen_tf.text = resumen_texto[:120] if resumen_texto else "Presentación generada automáticamente"
    _estilizar_parrafo(resumen_tf.paragraphs[0], color_titulo, 11, bold=False)

    detalle = slide_titulo.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.OVAL, Inches(10.95), Inches(5.15), Inches(0.42), Inches(0.42)
    )
    detalle.fill.solid()
    detalle.fill.fore_color.rgb = acento
    detalle.line.fill.background()

    for diapositiva in diapositivas:
        if isinstance(diapositiva, str):
            diapositiva = {"titulo": diapositiva, "puntos": []}

        slide = prs.slides.add_slide(prs.slide_layouts[6])
        _aplicar_fondo(slide, fondo)

        barra = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0), Inches(0), prs.slide_width, Inches(0.28)
        )
        barra.fill.solid()
        barra.fill.fore_color.rgb = acento
        barra.line.fill.background()

        titulo_box = slide.shapes.add_textbox(Inches(0.95), Inches(0.72), Inches(8.0), Inches(0.7))
        titulo_tf = titulo_box.text_frame
        titulo_tf.word_wrap = True
        titulo_tf.text = diapositiva.get("titulo", "Diapositiva")
        _estilizar_parrafo(titulo_tf.paragraphs[0], color_titulo, 22, bold=True)

        bloque_texto = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(0.95), Inches(1.55), Inches(5.2), Inches(4.95)
        )
        bloque_texto.fill.solid()
        bloque_texto.fill.fore_color.rgb = panel
        bloque_texto.line.color.rgb = color_ligero

        contenido = slide.shapes.add_textbox(Inches(1.28), Inches(1.95), Inches(4.5), Inches(3.9))
        text_frame = contenido.text_frame
        text_frame.word_wrap = True

        puntos = diapositiva.get("puntos") or diapositiva.get("contenido") or []
        for indice, punto_texto in enumerate(puntos[:3]):
            parrafo = text_frame.paragraphs[0] if indice == 0 else text_frame.add_paragraph()
            parrafo.text = f"- {punto_texto}"
            parrafo.level = 0
            _estilizar_parrafo(parrafo, color_texto, 16 if estilo == "profesional" else 17)
            parrafo.space_after = Pt(12)

        image_path = diapositiva.get("imagen_path")
        tiene_imagen = bool(image_path) and Path(image_path).exists()

        imagen_bg = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(6.45), Inches(1.55), Inches(5.9), Inches(4.95)
        )
        imagen_bg.fill.solid()
        imagen_bg.fill.fore_color.rgb = panel
        imagen_bg.line.color.rgb = color_ligero

        if tiene_imagen:
            slide.shapes.add_picture(str(image_path), Inches(6.73), Inches(1.83), width=Inches(5.35), height=Inches(4.4))
            pie_imagen = slide.shapes.add_textbox(Inches(6.78), Inches(6.05), Inches(5.0), Inches(0.28))
            pie_tf = pie_imagen.text_frame
            pie_tf.text = diapositiva.get("imagen_query", "")
            _estilizar_parrafo(pie_tf.paragraphs[0], color_subtitulo, 9)
        else:
            aviso = slide.shapes.add_textbox(Inches(7.15), Inches(3.5), Inches(4.2), Inches(0.45))
            aviso_tf = aviso.text_frame
            aviso_tf.text = "Recurso visual no disponible"
            _estilizar_parrafo(aviso_tf.paragraphs[0], acento, 16, bold=True)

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

from pathlib import Path
import json
import re
from typing import Annotated
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from langchain_core.tools import tool
from PIL import Image, ImageDraw, ImageFont


COMMONS_API_URL = "https://commons.wikimedia.org/w/api.php"
REQUEST_HEADERS = {"User-Agent": "langgraph-pptx-generator/1.0"}
BAD_TITLE_HINTS = {
    "book",
    "page",
    "text",
    "poster",
    "cover",
    "manuscript",
    "letter",
    "newspaper",
    "document",
    "scan",
    "magazine",
    "advertisement",
    "brochure",
    "seal",
    "coat of arms",
    "logo",
    "map",
    "flag",
    "icon",
    "diagram",
    "drawing",
    "illustration",
    "chart",
    "infographic",
}


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")
    return slug or "slide"


def _fetch_json(params: dict) -> dict:
    url = f"{COMMONS_API_URL}?{urlencode(params)}"
    request = Request(url, headers=REQUEST_HEADERS)
    with urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def _download_file(url: str, target_path_without_suffix: Path) -> Path:
    request = Request(url, headers=REQUEST_HEADERS)
    with urlopen(request, timeout=30) as response:
        content_type = response.info().get_content_type()
        if content_type == "image/png":
            suffix = ".png"
        elif content_type == "image/webp":
            suffix = ".webp"
        else:
            suffix = ".jpg"

        target_path = target_path_without_suffix.with_suffix(suffix)
        target_path.write_bytes(response.read())
        return target_path


def _normalizar_imagen(source_path: Path, target_path: Path) -> Path:
    with Image.open(source_path) as image:
        image = image.convert("RGB")
        width, height = image.size
        target_ratio = 4 / 3
        current_ratio = width / height

        if current_ratio > target_ratio:
            new_width = int(height * target_ratio)
            left = (width - new_width) // 2
            image = image.crop((left, 0, left + new_width, height))
        else:
            new_height = int(width / target_ratio)
            top = (height - new_height) // 2
            image = image.crop((0, top, width, top + new_height))

        image = image.resize((1200, 900))
        image.save(target_path, format="JPEG", quality=90)
    return target_path


def _buscar_imagen_en_commons(query: str) -> tuple[str, str] | None:
    search_data = _fetch_json(
        {
            "action": "query",
            "format": "json",
            "list": "search",
            "srsearch": query,
            "srnamespace": 6,
            "srlimit": 12,
        }
    )

    resultados = search_data.get("query", {}).get("search", [])
    if not resultados:
        return None

    titles = "|".join(resultado["title"] for resultado in resultados)
    imageinfo_data = _fetch_json(
        {
            "action": "query",
            "format": "json",
            "prop": "imageinfo",
            "titles": titles,
            "iiprop": "url|mime|size",
            "iiurlwidth": 1200,
        }
    )

    pages = imageinfo_data.get("query", {}).get("pages", {})
    for page in pages.values():
        title = page.get("title", "")
        imageinfo = page.get("imageinfo", [])
        if not imageinfo:
            continue

        info = imageinfo[0]
        mime = info.get("mime", "")
        image_url = info.get("thumburl") or info.get("url")
        width = info.get("thumbwidth") or info.get("width") or 0
        height = info.get("thumbheight") or info.get("height") or 0
        title_lower = title.lower()

        if any(hint in title_lower for hint in BAD_TITLE_HINTS):
            continue

        if not mime.startswith("image/") or mime.endswith("svg+xml") or not image_url:
            continue

        if width and height and height > width * 1.2:
            continue

        if width and height and width < 500:
            continue

        return image_url, title

    return None


def _crear_fallback_visual(target_path: Path, tema: str, titulo: str, estilo: str) -> None:
    if estilo == "profesional":
        background = (239, 246, 255)
        accent = (30, 64, 175)
        accent_soft = (191, 219, 254)
        text = (15, 23, 42)
    else:
        background = (255, 247, 237)
        accent = (234, 88, 12)
        accent_soft = (254, 215, 170)
        text = (124, 45, 18)

    font_title = ImageFont.load_default()
    font_small = ImageFont.load_default()

    image = Image.new("RGB", (900, 900), background)
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle((50, 50, 850, 850), radius=36, fill=(255, 255, 255), outline=accent_soft, width=8)
    draw.rectangle((50, 50, 850, 175), fill=accent)
    draw.ellipse((620, 500, 820, 700), fill=accent_soft)
    draw.ellipse((80, 700, 220, 840), fill=accent_soft)

    draw.text((90, 95), titulo[:38], fill=(255, 255, 255), font=font_title)
    draw.text((90, 225), tema[:48], fill=text, font=font_small)
    draw.rounded_rectangle((90, 760, 360, 820), radius=20, fill=accent)
    draw.text((115, 782), "FALLBACK VISUAL", fill=(255, 255, 255), font=font_small)

    image.save(target_path)


@tool
def generar_recursos_visuales(
    tema: str,
    diapositivas: Annotated[
        list[dict],
        (
            "Lista de diapositivas. Cada elemento debe tener al menos la clave "
            "'titulo' y puede incluir 'puntos'."
        ),
    ],
    estilo: str,
) -> dict:
    """Busca imágenes en internet y descarga una por diapositiva para insertarlas en el PowerPoint."""
    assets_dir = Path("generated_assets")
    assets_dir.mkdir(exist_ok=True)

    enriched_slides = []

    for index, slide in enumerate(diapositivas, start=1):
        titulo = slide.get("titulo", f"Diapositiva {index}")
        image_query = slide.get("imagen_query") or f"{titulo} {tema}"
        image_stub = assets_dir / f"{_slugify(tema)}_{index}_{_slugify(titulo)}"
        image_path = image_stub.with_suffix(".jpg")

        search_queries = [
            f"{image_query} photo",
            image_query,
            f"{image_query} vehicle",
            f"{tema} photo",
        ]

        downloaded = False
        for query in search_queries:
            try:
                image_result = _buscar_imagen_en_commons(query)
                if not image_result:
                    continue
                image_url, _ = image_result
                downloaded_path = _download_file(image_url, image_stub)
                image_path = _normalizar_imagen(downloaded_path, image_stub.with_suffix(".jpg"))
                downloaded = True
                break
            except Exception:
                continue

        if not downloaded:
            image_path = image_stub.with_suffix(".png")
            _crear_fallback_visual(image_path, tema, titulo, estilo)

        enriched_slide = dict(slide)
        enriched_slide["imagen_path"] = str(image_path)
        enriched_slides.append(enriched_slide)

    return {"diapositivas": enriched_slides}

"""Genera la web de Clicivo en public/ a partir de content/, config/ y src/assets/.

Uso: python src/build.py
"""
from __future__ import annotations

import html
import json
import re
import shutil
import unicodedata
from pathlib import Path

from dibujos import CALCULADORAS, GRANDES, GUIAS, SECCIONES
from formularios import FORM_SCHEMAS, MONEDAS, PAISES, SOLO_SI, TARIFAS
from paginas_fijas import FECHAS, paginas

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
ASSETS = ROOT / "src" / "assets"


def load(name: str):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


SITE = load("config/site.json")
TOOLS = load("content/tools.json")
GUIDES = load("content/guides.json")
HUBS = load("content/collections.json")
TABLES = load("content/tablas.json")
RESULTS = load("content/resultados.json")
TOOL = {tool["id"]: tool for tool in TOOLS}
GUIDE = {guide["id"]: guide for guide in GUIDES}
NBSP = "\u00a0"
ORIGIN = SITE["site_origin"].rstrip("/")
UPDATED = SITE["updated"]
VERSION = SITE["quality_version"]

GROWTH_PATH = TOOL["instagram-growth"]["path"]
HOME_IMAGE = "/assets/og-clicivo.jpg"

# Primer tramo de la dirección -> sección del menú y de las migas de pan.
SECTIONS = {
    "instagram": ("Instagram", "/es/instagram/"), "youtube": ("YouTube", "/es/youtube/"), "tiktok": ("TikTok", "/es/tiktok/"),
    "empleo": ("Nómina", "/es/empleo/"), "finanzas": ("Finanzas", "/es/finanzas/"), "negocios": ("Negocio", "/es/negocios/"),
    "pdf": ("PDF", "/es/pdf/"), "imagenes": ("Imágenes", "/es/imagenes/"), "productividad": ("Texto y cálculos", "/es/productividad/"),
    "guias": ("Guías", "/es/guias/"),
}
NAV = ["instagram", "youtube", "tiktok", "empleo", "guias"]
# Color de cada sección (clases .s-… de styles.css) y el tono que toma la barra del navegador en el móvil.
THEMES = {
    "instagram": "instagram", "youtube": "youtube", "tiktok": "tiktok", "empleo": "nomina", "suites": "nomina",
    "finanzas": "dinero", "negocios": "dinero", "pdf": "utiles", "imagenes": "utiles", "productividad": "utiles",
}
TINTS = {"instagram": "#ffe1ec", "youtube": "#ffe3df", "tiktok": "#dff3f4", "nomina": "#e0e9ff", "dinero": "#d9f3e7", "utiles": "#e9e2ff", "clicivo": "#e4eeff"}

ADVANCED = {
    "pdf-merge", "pdf-split", "pdf-organize", "images-to-pdf", "pdf-to-jpg", "image-compress", "image-resize", "image-convert",
    "image-crop", "remove-exif", "word-counter", "case-converter", "text-diff", "qr-generator", "wifi-qr",
}
CDN = {
    "pdf-lib": '<script src="https://unpkg.com/pdf-lib@1.17.1/dist/pdf-lib.min.js" defer></script>',
    "pdf-js": '<script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js" defer crossorigin="anonymous" referrerpolicy="no-referrer"></script>',
    "zip": '<script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js" defer crossorigin="anonymous" referrerpolicy="no-referrer"></script>',
    "qr": '<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js" defer crossorigin="anonymous" referrerpolicy="no-referrer"></script>',
}
LIBRARIES = {
    "pdf-lib": {"pdf-merge", "pdf-split", "pdf-organize", "images-to-pdf"},
    "pdf-js": {"pdf-organize", "pdf-to-jpg"},
    "zip": {"pdf-split", "pdf-to-jpg", "image-compress", "image-resize", "image-convert", "remove-exif"},
    "qr": {"qr-generator", "wifi-qr"},
}
FILE_CATEGORIES = {"PDF y documentos", "Imágenes"}
REPORT_CATEGORIES = {"Redes sociales", "Finanzas", "Negocios", "Empleo"}

RELATED = {
    "instagram-growth": ["instagram-engagement-followers", "instagram-fonts", "youtube-income", "tiktok-income"],
    "instagram-engagement-followers": ["instagram-growth", "instagram-engagement-reach", "tiktok-engagement"],
    "instagram-engagement-reach": ["instagram-engagement-followers", "instagram-growth", "tiktok-engagement"],
    "instagram-fonts": ["instagram-spaces", "instagram-counter", "instagram-growth"],
    "instagram-spaces": ["instagram-fonts", "instagram-counter", "instagram-growth"],
    "instagram-counter": ["instagram-fonts", "instagram-spaces", "instagram-growth"],
    "youtube-income": ["youtube-shorts-income", "youtube-rpm-revenue", "youtube-watch-hours", "youtube-views-goal"],
    "youtube-shorts-income": ["youtube-income", "youtube-watch-hours", "tiktok-income"],
    "youtube-rpm-revenue": ["youtube-income", "youtube-cpm", "youtube-shorts-income", "tiktok-rpm"],
    "youtube-cpm": ["youtube-rpm-revenue", "youtube-income", "youtube-shorts-income"],
    "youtube-watch-hours": ["youtube-income", "youtube-shorts-income", "youtube-rpm-revenue"],
    "youtube-views-goal": ["youtube-income", "youtube-watch-hours", "youtube-rpm-revenue"],
    "tiktok-income": ["tiktok-rpm", "youtube-shorts-income", "youtube-income", "instagram-growth"],
    "tiktok-rpm": ["tiktok-income", "tiktok-engagement", "youtube-rpm-revenue"],
    "tiktok-engagement": ["instagram-engagement-followers", "tiktok-income", "tiktok-rpm"],
    "net-salary": ["employer-cost", "severance", "vacation-days"],
    "employer-cost": ["net-salary", "severance", "dismissal-compensation"],
    "severance": ["dismissal-compensation", "vacation-days", "net-salary"],
    "dismissal-compensation": ["severance", "vacation-days", "net-salary"],
    "vacation-days": ["severance", "dismissal-compensation", "net-salary"],
    "mortgage": ["mortgage-prepayment", "personal-loan", "net-salary"],
    "mortgage-prepayment": ["mortgage", "compound-interest", "monthly-savings"],
    "personal-loan": ["mortgage", "monthly-savings", "net-salary"],
    "compound-interest": ["index-funds", "monthly-savings", "mortgage-prepayment"],
    "index-funds": ["compound-interest", "monthly-savings", "mortgage-prepayment"],
    "monthly-savings": ["compound-interest", "net-salary", "personal-loan"],
    "profit-margin": ["vat-calculator", "marketing-roas-cac", "customer-profitability"],
    "vat-calculator": ["profit-margin", "customer-profitability", "marketing-roas-cac"],
    "marketing-roas-cac": ["profit-margin", "customer-profitability", "vat-calculator"],
    "customer-profitability": ["profit-margin", "marketing-roas-cac", "vat-calculator"],
    "image-resize": ["image-crop", "image-compress", "image-convert", "instagram-counter"],
}


# --- Utilidades --------------------------------------------------------------

# Las cifras de creadores se escriben en las dos monedas: {140 €|150 US$}.
PAIR = re.compile(r"\{([^{}|]*)\|([^{}|]*)\}")
BEFORE_UNIT = re.compile(r"(?<=\d) (?=[€%]|US\$|euros?\b|dólar|céntimo|centavo)")


def euros(value) -> str:
    """El texto en euros, que es como llega la página y como lo leen los buscadores."""
    return PAIR.sub(r"\1", str(value))


def esc(value) -> str:
    return html.escape(euros(value), quote=True)


def both(value) -> str:
    """El texto en euros con su versión en dólares en data-usd. site.js la enseña a quien entra desde América."""
    return PAIR.sub(lambda pair: f'<span data-usd="{BEFORE_UNIT.sub(NBSP, pair[2])}">{pair[1]}</span>', html.escape(str(value), quote=True))


def is_indexable(item) -> bool:
    return item.get("indexable", True)


def canonical(route: str) -> str:
    return ORIGIN + route


def slug(text: str) -> str:
    plain = unicodedata.normalize("NFD", euros(text).lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-")[:60].strip("-")


def cell(table: str, row: str, column: int) -> str:
    """Una cifra de content/tablas.json, en euros, para no escribir el mismo dato dos veces."""
    return euros(next(line[column] for line in TABLES[table]["rows"] if line[0].replace(NBSP, " ") == row))


def fit(text: str, limit: int) -> str:
    """Recorta una descripción por el final de una frase o, si no hay, por una palabra entera."""
    if len(text) <= limit:
        return text
    cut = text[:limit]
    sentence = max(cut.rfind(". "), cut.rfind("? "))
    return cut[:sentence + 1] if sentence >= 90 else cut[:cut.rfind(" ")].rstrip(" ,;:") + "…"


def keep_units_together(content: str) -> str:
    """Une cada cifra con su símbolo (25.000 €, 14,08 %, 25 dólares) para que no se partan entre dos líneas."""
    start = content.find("<body")
    pieces = re.split(r"(<script.*?</script>|<[^>]+>)", content[start:], flags=re.S)
    pieces[::2] = [BEFORE_UNIT.sub(NBSP, text) for text in pieces[::2]]
    return content[:start] + "".join(pieces)


def spanish_date(value: str) -> str:
    months = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
    year, month, day = value.split("-")
    return f"{int(day)} de {months[int(month) - 1]} de {year}"


def rich(text: str) -> str:
    """Texto con **negrita** y [enlaces](/ruta/)."""
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", both(text))
    return re.sub(r"\[([^\]]+)\]\(((?:/|https://)[^)\s]+)\)", r'<a href="\2">\1</a>', text)


def write_route(route: str, content: str) -> None:
    path = PUBLIC / route.strip("/") / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(keep_units_together(content), encoding="utf-8")


def write_redirect(route: str, target: str) -> None:
    """GitHub Pages no puede responder con un 301: la página lleva canonical, noindex y salto inmediato."""
    path = PUBLIC / route.strip("/") / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Página trasladada | Clicivo</title>'
        f'<meta name="robots" content="noindex,follow"><link rel="canonical" href="{esc(canonical(target))}"><meta http-equiv="refresh" content="0;url={esc(target)}">'
        f'<script>location.replace({json.dumps(target)});</script></head><body><p>Esta página se ha trasladado. <a href="{esc(target)}">Continuar en Clicivo</a>.</p></body></html>',
        encoding="utf-8")


# --- Datos estructurados -----------------------------------------------------

ORGANIZATION = {"@type": "Organization", "name": "Clicivo", "url": ORIGIN, "logo": canonical("/assets/apple-touch-icon.png")}


def ld(kind: str, **data) -> dict:
    return {"@context": "https://schema.org", "@type": kind, **data}


def in_euros(data):
    if isinstance(data, dict):
        return {key: in_euros(value) for key, value in data.items()}
    if isinstance(data, list):
        return [in_euros(value) for value in data]
    return euros(data) if isinstance(data, str) else data


def author_ld() -> dict:
    if SITE.get("author_name"):
        return {"@type": "Person", "name": SITE["author_name"], "url": canonical("/sobre-clicivo/")}
    return ORGANIZATION


def faq_ld(faqs) -> dict:
    return ld("FAQPage", mainEntity=[{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs])


# --- Página ------------------------------------------------------------------

def share_image(route: str) -> str:
    rules = [("instagram", "instagram"), ("youtube", "youtube"), ("tiktok", "tiktok"), ("empleo", "nomina"), ("laboral", "nomina"), ("nomina", "nomina"),
             ("salari", "nomina"), ("finiquito", "nomina"), ("trabajador", "nomina"), ("retenciones", "nomina")]
    return next((f"/assets/og-{name}.jpg" for part, name in rules if part in route), HOME_IMAGE)


def head(title: str, description: str, route: str, data, indexable: bool, theme: str) -> str:
    title, description = euros(title), euros(description)
    # Google ya enseña el nombre del sitio, así que solo se añade cuando cabe.
    full_title = f"{title} | Clicivo" if len(title) <= 50 else title
    description = fit(description, 158)
    image = canonical(share_image(route))
    tags = [
        '<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">',
        f'<meta name="google-adsense-account" content="{esc(SITE["adsense_account_id"])}">' if route == "/" else "",
        f"<title>{esc(full_title)}</title>",
        f'<meta name="description" content="{esc(description)}">',
        f'<link rel="canonical" href="{esc(canonical(route))}">',
        f'<meta name="robots" content="{"index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1" if indexable else "noindex,follow"}">',
        f'<meta property="og:type" content="website"><meta property="og:locale" content="es_ES"><meta property="og:site_name" content="Clicivo"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{esc(canonical(route))}"><meta property="og:image" content="{esc(image)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
        f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(description)}"><meta name="twitter:image" content="{esc(image)}">',
        '<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="icon" href="/assets/favicon-48.png" sizes="48x48"><link rel="apple-touch-icon" href="/assets/apple-touch-icon.png"><link rel="manifest" href="/manifest.webmanifest">',
        '<link rel="preload" href="/assets/manrope-latin.woff2" as="font" type="font/woff2" crossorigin>',
        f'<link rel="stylesheet" href="/assets/styles.css?v={esc(VERSION)}">',
        f'<meta name="theme-color" content="{TINTS[theme]}">',
    ]
    for block in data:
        tags.append('<script type="application/ld+json">' + json.dumps(in_euros(block), ensure_ascii=False, separators=(",", ":")) + "</script>")
    return "".join(tags) + f'</head><body class="s-{theme}">'


# El logotipo original: src/assets/logo-mark.svg con el nombre al lado.
LOGO = '<img src="/assets/logo-mark.svg" width="34" height="34" alt="">'


def header(route: str) -> str:
    segments = route.strip("/").split("/")
    current = segments[1] if len(segments) > 1 else ""
    if "suites" in segments:
        current = "empleo"
    links = "".join(f'<a href="{SECTIONS[key][1]}"{" aria-current=true" if key == current else ""}>{SECTIONS[key][0]}</a>' for key in NAV)
    return f'''
<a class="skip-link" href="#contenido">Saltar al contenido</a>
<header class="site-header"><div class="wrap header-inner">
<a class="brand" href="/">{LOGO}<span>Clicivo</span></a>
<button class="menu-button" type="button" aria-controls="main-nav" aria-expanded="false">Menú</button>
<nav class="nav" id="main-nav" aria-label="Principal">{links}</nav>
</div></header>'''


FOOTER = [
    ("Creadores", ["instagram-growth", "instagram-engagement-followers", "youtube-income", "youtube-shorts-income", "tiktok-income", "instagram-fonts"]),
    ("Nómina y dinero", ["net-salary", "severance", "dismissal-compensation", "employer-cost", "mortgage", "profit-margin"]),
]


def footer(scripts: str, first: str) -> str:
    columns = "".join(f'<div><h2>{title}</h2>{"".join(link(TOOL[tool_id]) for tool_id in ids)}</div>' for title, ids in FOOTER)
    return f'''
<footer class="site-footer"><div class="wrap">
<div class="footer-grid">
<div><a class="brand" href="/">{LOGO}<span>Clicivo</span></a><p>{esc(SITE["site_tagline"])}</p><button type="button" class="cambiar-moneda" data-cambiar-moneda hidden>Ver las cifras en dólares</button></div>
{columns}
<div><h2>Más</h2><a href="/es/guias/">Guías</a><a href="/es/finanzas/">Finanzas</a><a href="/es/negocios/">Negocio</a><a href="/es/pdf/">PDF</a><a href="/es/imagenes/">Imágenes</a><a href="/es/productividad/">Texto y cálculos</a></div>
<div><h2>Clicivo</h2><a href="/sobre-clicivo/">Quiénes somos</a><a href="/metodologia/">Cómo calculamos</a><a href="/publicidad-y-afiliacion/">Cómo se financia</a><a href="/contacto/">Contacto</a><a href="/condiciones-de-uso/">Condiciones de uso</a><a href="/aviso-legal/">Aviso legal</a><a href="/privacidad/">Privacidad</a><a href="/cookies/">Cookies</a><button type="button" class="privacy-settings" data-cookie-settings aria-controls="cookie-preferences" hidden>Preferencias de cookies</button></div>
</div></div></footer>
<section class="cookie-preferences" id="cookie-preferences" aria-labelledby="cookie-preferences-title" data-analytics-id="{esc(SITE["analytics_measurement_id"])}" hidden>
<h2 id="cookie-preferences-title">¿Nos dejas medir las visitas?</h2>
<p>Si aceptas, Google Analytics nos dice qué calculadoras se usan. Lo que escribes en ellas no se envía. <a href="/cookies/">Más sobre las cookies</a></p>
<div class="cookie-preferences-actions"><button class="btn" type="button" data-analytics-choice="deny">Rechazar</button><button class="btn" type="button" data-analytics-choice="allow">Aceptar</button></div>
</section>
{first}<script src="/assets/site.js?v={esc(VERSION)}" defer></script>{scripts}</body></html>'''


def page(route: str, title: str, description: str, body: str, data=(), indexable: bool = True, scripts: str = "", first: str = "", main: str = "", theme: str = "") -> str:
    """Página completa. `main` añade atributos a <main> y `theme` es el color de la sección."""
    segments = route.strip("/").split("/")
    theme = theme or THEMES.get(segments[1] if len(segments) > 1 else "", "clicivo")
    return head(title, description, route, data, indexable, theme) + header(route) + f'\n<main id="contenido"{main}>{body}</main>' + footer(scripts, first)


def breadcrumb(items) -> tuple[str, dict]:
    """Migas: lista de (texto, ruta); la última no lleva ruta."""
    links, entries = [], []
    for position, (label, path) in enumerate([("Inicio", "/"), *items], 1):
        links.append(f'<li><a href="{esc(path)}">{esc(label)}</a></li>' if path else f'<li aria-current="page">{esc(label)}</li>')
        entries.append({"@type": "ListItem", "position": position, "name": label, **({"item": canonical(path)} if path else {})})
    return f'<nav class="breadcrumbs" aria-label="Dónde estás"><ol>{"".join(links)}</ol></nav>', ld("BreadcrumbList", itemListElement=entries)


# --- Piezas ------------------------------------------------------------------

def link(item) -> str:
    return f'<a href="{esc(item["path"])}">{esc(item["short_title"])}</a>'


def drawing(name: str, large: bool = False, lazy: bool = True) -> str:
    size = 640 if large else 400
    return f'<img src="/assets/3d/{name}{"-g" if large else ""}.webp" width="{size}" height="{size}" alt=""{" loading=lazy" if lazy else ""}>'


CURVE = ('<svg class="curva" viewBox="0 0 560 260" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="curva" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
         '<path d="M0 222C60 214 84 176 138 178S214 196 262 148 330 118 372 116 448 60 560 20V260H0Z" fill="url(#curva)"/><path d="M0 222C60 214 84 176 138 178S214 196 262 148 330 118 372 116 448 60 560 20" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>')


def tile(tool_id: str, size: str = "", label: str = "") -> str:
    """Un cuadro con su dibujo. `size`: "xl" (el doble de ancho y alto), "l" (el doble de ancho) o nada."""
    tool, (picture, text) = TOOL[tool_id], CALCULADORAS[tool_id]
    theme = THEMES[tool["path"].split("/")[2]]
    strong = bool(size) and picture in GRANDES
    classes = f'cuadro s-{theme}{" lleno" if strong else ""}'
    return (f'<li{f" class={size}" if size else ""}><a class="{classes}" href="{esc(tool["path"])}" data-tool-row="{esc(tool_id)}">'
            f'<b>{esc(label or text)}</b>{CURVE if size == "xl" else ""}{drawing(picture, strong)}</a></li>')


def wide_tiles(ids, sizes) -> dict:
    """Ensancha los cuadros que hagan falta para que las filas de cuatro (o de dos, en el móvil) queden completas."""
    sizes = dict(sizes)
    for index in (0, 3, 4, 1, 2):
        cells = sum({"": 1, "l": 2, "xl": 4}[sizes.get(tool_id, "")] for tool_id in ids)
        if cells % 4 and index < len(ids) and not sizes.get(ids[index]):
            sizes[ids[index]] = "l"
    return sizes


def tiles(ids, sizes=None) -> str:
    sizes = wide_tiles(ids, sizes or {})
    return '<ul class="cuadros">' + "".join(tile(tool_id, sizes.get(tool_id, "")) for tool_id in ids) + "</ul>"


def cover(guide_id: str) -> str:
    guide, (picture, theme) = GUIDE[guide_id], GUIAS[guide_id]
    return f'<li><a class="tapa s-{theme}" href="{esc(guide["path"])}" data-guide-click="{esc(guide_id)}"><span>{drawing(picture)}</span><b>{esc(guide["title"])}</b></a></li>'


def covers(ids) -> str:
    columns = " dos" if len(ids) == 2 else " tres" if len(ids) % 3 == 0 else ""
    return f'<ul class="tapas{columns}">' + "".join(cover(guide_id) for guide_id in ids) + "</ul>"


def band(crumbs: str, title: str, lead: str, picture: str, extra: str = "") -> str:
    """Franja de color con el título y el dibujo de la página."""
    return (f'<div class="banda"><div class="wrap">{crumbs}<div class="banda-in"><h1>{both(title)}</h1>{f"""<p class="lead">{rich(lead)}</p>""" if lead else ""}'
            f'<div class="banda-dibujo">{drawing(picture, lazy=False)}</div></div>{extra}</div></div>')


def byline(date: str) -> str:
    """La autoría solo aparece cuando el titular la ha autorizado en config/site.json."""
    who = f'Por <a href="/sobre-clicivo/">{esc(SITE["author_name"])}</a>. ' if SITE.get("author_name") else ""
    return f'<p class="byline">{who}Actualizado el {spanish_date(date)}. <a href="/metodologia/">Cómo calculamos</a>.</p>'


# Tablas con una barra debajo de la cifra, para comparar de un vistazo: tabla -> columna.
BARS = {"yt-pais": 3}
# Columnas que en el móvil se quitan para que los rangos quepan en una línea: se deducen de las otras o están en otra tabla.
WIDE_ONLY = {"yt-pais": 1, "yt-visitas": 3, "yt-metas": 3, "ig-medias": 1}


def bar(text: str, top: float) -> str:
    """Posición de la barra: de la cifra más baja del rango a la más alta."""
    low, high = (float(value.replace(".", "").replace(",", ".")) / top * 100 for value in (text.split(" a ")[0], text.split(" a ")[-1]))
    return f' style="--a:{min(low, high - 2):.1f}%;--b:{high:.1f}%"'


def data_table(key, caption: str) -> str:
    source = TABLES[key] if isinstance(key, str) else key
    # Las medidas se hacen con la versión en euros; cada celda se escribe con las dos.
    table = {"headers": [euros(text) for text in source["headers"]], "rows": [[euros(text) for text in line] for line in source["rows"]]}
    # Las columnas de cifras van a la derecha y sin partir; las de texto, a la izquierda.
    figure = re.compile(r"^(([+−]?\d[^a-z]*( a [\d.,]+)?( ?(min|meses|millón|millones))*( a [\d.,]+ ?(millones|€)?)?)|Sin mínimo|Sí|No|—|)$")
    numeric = [index > 0 and all(figure.match(str(line[index]).split(" (")[0]) for line in table["rows"]) for index in range(len(table["headers"]))]
    # Los rangos («140.000 a 360.000») pueden partirse en dos líneas para caber en el móvil. Los cortos («140 a 360») solo en pantallas muy estrechas.
    longest = [max(len(line[index]) for line in table["rows"]) for index in range(len(table["headers"]))]
    ranges = [("rango corto" if longest[index] <= 15 else "rango") if value and any(" a " in line[index] for line in table["rows"]) else "" for index, value in enumerate(numeric)]
    short = " corto" if longest[0] <= 13 else ""
    hidden = WIDE_ONLY.get(key) if isinstance(key, str) else None
    names = [" ".join(filter(None, [ranges[index] if value else "text", "solo-ancho" if index == hidden else ""])) for index, value in enumerate(numeric)]
    align = [f' class="{name}"' if name else "" for name in names]
    header_cells = "".join(f'<th scope="col"{align[index]}>{both(text)}</th>' for index, text in enumerate(source["headers"]))
    barred = BARS.get(key) if isinstance(key, str) else None
    top = max(float(line[barred].split(" a ")[-1].replace(".", "").replace(",", ".")) for line in table["rows"]) if barred else 0

    def data_cell(index: int, text: str) -> str:
        if index == barred:
            return f'<td class="{" ".join(filter(None, ["barra", ranges[index]]))}"{bar(euros(text), top)}>{both(text)}</td>'
        return f"<td{align[index]}>{both(text)}</td>"

    body = "".join(f'<tr><th scope="row" class="text{short}">{both(line[0])}</th>' + "".join(data_cell(index, text) for index, text in enumerate(line) if index) + "</tr>" for line in source["rows"])
    return f'<figure class="table-figure"><figcaption>{both(caption)}</figcaption><div class="table-scroll" tabindex="0" role="region" aria-label="{esc(caption)}"><table class="data-table"><thead><tr>{header_cells}</tr></thead><tbody>{body}</tbody></table></div></figure>'


def section_body(section) -> str:
    parts = [f"<p>{rich(text)}</p>" for text in section.get("paragraphs", [])]
    if section.get("steps"):
        parts.append("<ol>" + "".join(f"<li>{rich(text)}</li>" for text in section["steps"]) + "</ol>")
    if section.get("table"):
        parts.append(data_table(section["table"], section["caption"]))
    if section.get("bullets"):
        parts.append("<ul>" + "".join(f"<li>{rich(text)}</li>" for text in section["bullets"]) + "</ul>")
    parts += [f"<p>{rich(text)}</p>" for text in section.get("after_table", [])]
    return "".join(parts)


def section_html(heading: str, body: str, cls: str = "") -> str:
    return f'<section id="{slug(heading)}"{f" class={cls!r}" if cls else ""}><h2>{both(heading)}</h2>{body}</section>'


def topic(heading: str, body: str, opened: bool = False) -> str:
    """Un tema en su desplegable: se ve el título y se abre al tocarlo."""
    return f'<details class="tema" id="{slug(heading)}"{" open" if opened else ""}><summary><h2>{both(heading)}</h2></summary><div class="tema-cuerpo">{body}</div></details>'


def topics(parts, opened: int = 1) -> str:
    return '<div class="temas">' + "".join(topic(heading, body, index < opened) for index, (heading, body) in enumerate(parts)) + "</div>"


def faq_html(faqs) -> str:
    return section_html("Preguntas frecuentes", "".join(f"<details><summary>{both(q)}</summary><p>{both(a)}</p></details>" for q, a in faqs), "faq")


def sources_html(sources) -> str:
    items = "".join(f'<li><a href="{esc(url)}" target="_blank" rel="noopener">{esc(name)}</a></li>' for name, url in sources)
    return f'<details class="sources" id="fuentes"><summary>Fuentes</summary><ul>{items}</ul></details>'


# --- Calculadoras ------------------------------------------------------------

def fields_html(tool_id: str, fields, extra: str = "") -> str:
    """Coloca los campos de dos en dos. En el móvil, los de opciones largas y los que quedarían solos ocupan la fila entera."""
    wide = [field[0] in {"details", "textarea", "file", "checkbox"} or (tool_id, field[1]) in SOLO_SI or (field[0] == "select" and max(len(text) for _, text in field[7]) > 14) for field in fields]
    column = 0
    for index in range(len(fields)):
        if not wide[index] and column == 0 and (index + 1 == len(fields) or wide[index + 1]):
            wide[index] = True
        column = 0 if wide[index] or column else 1
    return "".join(field_html(tool_id, field, wide[index], extra) for index, field in enumerate(fields))


def field_html(tool_id: str, field, wide: bool, extra: str = "") -> str:
    kind, name, label, value, low, high, step, hint = field
    pair = ""
    if isinstance(value, tuple):
        pair, value = f' data-pareja="{value[0]:g}|{value[1]:g}"', f"{value[0]:g}"
    if kind == "details":
        return f'<details class="field full form-more"><summary>{esc(label)}</summary><div class="fields">{fields_html(tool_id, value)}</div></details>'
    long_options = kind == "select" and max(len(text) for _, text in hint) > 22
    full = " full" if long_options or kind in {"textarea", "file"} else " ancho" if wide else ""
    note = hint if isinstance(hint, str) else ""
    identity = f'id="{esc(name)}" name="{esc(name)}"'
    if kind == "select":
        control = f'<select {identity}>' + "".join(f'<option value="{esc(key)}"{" selected" if str(key) == str(value) else ""}>{esc(text)}</option>' for key, text in hint) + "</select>"
    elif kind == "textarea":
        control = f'<textarea {identity} rows="{max(4, value.count(chr(10)) + 2)}" spellcheck="true">{esc(value)}</textarea>'
    elif kind == "file":
        plural = "s" if low else ""
        control = (f'<label class="file-drop" for="{esc(name)}"><input type="file" {identity} accept="{esc(value)}"{" multiple" if low else ""}><span><b>Elegir archivo{plural}</b><small>También puedes arrastrarlo{plural} aquí</small></span></label>'
                   f'<div class="file-selection" data-file-selection="{esc(name)}">Ningún archivo seleccionado.</div>{extra}')
    elif kind == "checkbox":
        control = f'<label class="checkbox-row" for="{esc(name)}"><input type="checkbox" {identity}{" checked" if value else ""}><span>{esc(label)}</span></label>'
        label = ""
    else:
        limits = "".join(f' {key}="{esc(limit)}"' for key, limit in (("min", low), ("max", high), ("step", step)) if limit is not None)
        keyboard = f' inputmode="{"numeric" if step == 1 else "decimal"}"' if kind == "number" and (low is None or low >= 0) else ""
        control = f'<input type="{esc(kind)}" {identity} value="{esc(value)}"{pair}{limits}{keyboard} required>'
    condition = SOLO_SI.get((tool_id, name))
    condition = f' data-solo-si="{esc(condition)}"' if condition else ""
    label_html = f'<label for="{esc(name)}">{esc(label)}</label>' if label else ""
    return f'<div class="field{full}"{condition}>{label_html}{control}{f"<small>{esc(note)}</small>" if note else ""}</div>'


SUBMIT = {
    "pdf-merge": "Unir PDF", "pdf-split": "Dividir PDF", "pdf-organize": "Descargar PDF", "images-to-pdf": "Crear PDF", "pdf-to-jpg": "Convertir a JPG",
    "image-compress": "Comprimir imágenes", "image-resize": "Cambiar tamaño", "image-convert": "Convertir imágenes", "image-crop": "Recortar", "remove-exif": "Crear copias limpias",
    "text-diff": "Comparar textos", "qr-generator": "Crear código QR", "wifi-qr": "Crear código QR",
}
LIVE = {"instagram-fonts", "instagram-counter", "instagram-spaces", "word-counter", "case-converter"}


def views_label(value: int) -> str:
    return f"{value // 1_000_000} {'millón' if value == 1_000_000 else 'millones'}" if value >= 1_000_000 else f"{value:,}".replace(",", ".")


def form_html(tool) -> str:
    tool_id = tool["id"]
    extra = ""
    if tool_id == "pdf-split":
        extra = '<button class="btn" type="button" data-pdf-example hidden>Probar con un PDF de ejemplo</button><small data-pdf-file-status role="status" hidden></small>'
    fields = fields_html(tool_id, FORM_SCHEMAS[tool_id], extra)
    actions = ""
    if tool_id not in LIVE:
        swap = '<button class="btn js-swap-units" type="button">Intercambiar unidades</button>' if tool_id == "unit-converter" else ""
        actions = f'<div class="form-actions"><button class="btn btn-primary btn-calculate" type="submit"><span>{SUBMIT.get(tool_id, "Calcular")}</span></button>{swap}</div>'
    presets = ""
    if tool.get("view_presets"):
        buttons = "".join(f'<button class="btn" type="button" data-view-preset="{views}">{views_label(views)}</button>' for views in tool["view_presets"])
        presets = f'<div class="view-presets" data-view-presets role="group" aria-label="Visitas" hidden>{buttons}</div>'
    before = ""
    if tool_id == "instagram-spaces":
        before = '<div class="copiar-ya"><button class="btn btn-primary" type="button" data-copy-char="&#x2800;">Copiar un espacio en blanco</button><button class="btn" type="button" data-copy-char="&#x2800;&#x2800;&#x2800;&#x2800;&#x2800;">Copiar cinco</button></div>'
    if tool["category"] in FILE_CATEGORIES:
        privacy = "Los archivos no salen de tu dispositivo: se procesan en el navegador."
    else:
        privacy = "El cálculo se hace en tu navegador. No guardamos lo que escribes."
    intro = f'<p class="form-intro">{esc(tool["form_intro"])}</p>' if tool.get("form_intro") else ""
    return (f'<section class="calculator" aria-labelledby="calc-title"><h2 id="calc-title" class="sr-only">Tus datos</h2>{intro}{before}'
            f'<form class="tool-form" data-tool="{esc(tool_id)}" data-tool-title="{esc(tool["title"])}" novalidate>{presets}<div class="fields">{fields}</div>{actions}<p class="error-message" role="alert"></p></form>'
            f'<p class="privacy-line">{privacy}</p></section>')


def result_html(tool) -> str:
    if tool["category"] in REPORT_CATEGORIES and tool["id"] not in LIVE:
        buttons = '<a class="btn js-whatsapp" href="https://wa.me/" target="_blank" rel="noopener">Enviar por WhatsApp</a><button class="btn js-copy-result" type="button">Copiar</button><button class="btn js-download-pdf" type="button">PDF</button><button class="btn js-download-csv" type="button">Excel</button>'
    elif tool["id"] in LIVE and tool["category"] == "Redes sociales":
        buttons = ""
    else:
        buttons = '<button class="btn js-copy-result" type="button">Copiar resultado</button><button class="btn js-print-result" type="button">Imprimir</button>'
    actions = f'<div class="result-actions">{buttons}</div>' if buttons else ""
    # Cada página llega con el resultado de los datos de ejemplo; el navegador lo recalcula al cargar.
    first = RESULTS.get(tool["id"])
    waiting = " has-result" if first else " corta"
    output = f'<div id="result-body">{first}</div>' if first else f'<div id="result-body" class="result-placeholder">{drawing(CALCULADORAS[tool["id"]][0])}<p>El resultado aparece aquí.</p></div>'
    return (f'<section class="result-panel{waiting}" aria-labelledby="result-title" data-report-title="{esc(tool["title"])}"><h2 id="result-title" class="sr-only">Resultado</h2>'
            f'<p class="sr-only" role="status" data-result-status></p>{output}{actions}</section>')


HISTORY = '''<section id="historial" class="growth-history panel" aria-labelledby="growth-history-title">
<h2 id="growth-history-title">Guarda tu evolución semana a semana</h2>
<p>Instagram solo enseña los últimos 90 días. Aquí caben más de dos años.</p>
<form data-growth-history hidden novalidate>
<div class="history-add">
<div class="field"><label for="history-date">Fecha</label><input id="history-date" name="date" type="date" required></div>
<div class="field"><label for="history-followers">Seguidores</label><input id="history-followers" name="followers" type="text" inputmode="numeric" autocomplete="off" maxlength="12" required></div>
<button class="btn btn-primary" type="submit">Apuntar</button>
</div>
<p class="growth-history-error" data-growth-error role="alert"></p>
<p data-growth-status role="status"></p>
<div class="history-sheet" data-growth-sheet hidden>
<div data-growth-result></div>
<div class="form-actions"><button class="btn" type="button" data-growth-export>Descargar para Excel</button><button class="btn" type="button" data-growth-reminder>Avisarme cada semana</button><button class="btn btn-ghost" type="button" data-growth-delete>Borrar todo</button></div>
</div>
<details class="pegar"><summary>Pegar varias fechas de una vez</summary>
<div class="field"><label for="growth-history-data">Una línea por fecha</label>
<textarea id="growth-history-data" name="history" rows="5" maxlength="16000" placeholder="01/12/2026;2840&#10;08/12/2026;2905" aria-describedby="growth-history-format"></textarea>
<small id="growth-history-format">Copia dos columnas de Excel o escribe la fecha, un punto y coma y los seguidores. Sin puntos en las cifras.</small></div>
<div class="form-actions"><button class="btn" type="button" data-growth-import>Añadir estas fechas</button></div>
</details>
<p class="privacy-line">Se guarda en este navegador. Si cambias de móvil, descarga antes el archivo.</p>
</form>
<noscript><p>Activa JavaScript para apuntar tus seguidores.</p></noscript>
</section>'''


def comparison_block() -> str:
    periods = "".join(f'''<fieldset><legend>{label}</legend><div class="fields">
<div class="field"><label for="comparison-{key}-views">Visitas</label><input id="comparison-{key}-views" name="{key}Views" inputmode="numeric" maxlength="17" required aria-describedby="comparison-help"></div>
<div class="field"><label for="comparison-{key}-revenue">Ingresos</label><input id="comparison-{key}-revenue" name="{key}Revenue" inputmode="decimal" maxlength="17" required aria-describedby="comparison-help"></div>
</div></fieldset>''' for key, label in (("base", "Periodo anterior"), ("current", "Periodo nuevo")))
    currencies = "".join(f'<option value="{code}">{name}</option>' for code, name in MONEDAS)
    return f'''<section id="comparar-periodos" class="panel" aria-labelledby="comparison-title">
<h2 id="comparison-title">Compara dos meses</h2>
<p>Verás qué parte del cambio viene de las visitas y qué parte del RPM. Usa dos periodos igual de largos.</p>
<form data-youtube-comparison hidden novalidate>
<div class="field comparison-currency"><label for="comparison-currency">Moneda</label><select id="comparison-currency" name="currency">{currencies}</select></div>
<div class="comparison-periods">{periods}</div>
<p class="privacy-line" id="comparison-help">Escribe las visitas sin puntos. En los ingresos puedes usar coma o punto para los decimales.</p>
<div class="form-actions"><button class="btn btn-primary" type="submit">Comparar</button><button class="btn" type="button" data-comparison-example>Ver un ejemplo</button></div>
<p class="sr-only" data-comparison-status role="status"></p>
<p class="error-message" data-comparison-error role="alert"></p>
<div class="history-sheet" data-comparison-result hidden><div data-comparison-summary></div><div class="form-actions"><button class="btn" type="button" data-comparison-export>Descargar para Excel</button></div></div>
</form>
<noscript><p>Activa JavaScript para comparar dos periodos.</p></noscript>
</section>'''


def affiliate_block(tool_id: str) -> str:
    texts = {
        "instagram-growth": ("Informes de Instagram para clientes", "Si llevas varias cuentas, Metricool las conecta y prepara cada mes un informe en PDF o PowerPoint."),
        "instagram-engagement-followers": ("Informes de tus publicaciones", "Si preparas informes para un cliente, Metricool conecta la cuenta y agrupa las estadísticas en PDF o PowerPoint."),
    }
    if not SITE.get("affiliate_enabled") or tool_id not in texts:
        return ""
    title, text = texts[tool_id]
    return (f'<aside class="affiliate-card"><span class="sponsor-badge">Enlace de afiliación</span><h2>{title}</h2><p>{text} Los informes son de pago. Si contratas desde este enlace, Clicivo puede recibir una comisión.</p>'
            f'<a class="btn" href="{esc(SITE["affiliate_url"])}" target="_blank" rel="sponsored nofollow noopener" data-affiliate="metricool">Ver Metricool</a></aside>')


def guides_for(tool_id: str) -> list:
    """Las guías que citan la calculadora y, si son menos de tres, otras de su mismo grupo."""
    mine = [guide for guide in GUIDES if tool_id in guide.get("tool_ids", []) and is_indexable(guide)]
    groups = {guide.get("group") for guide in mine}
    return (mine + [guide for guide in GUIDES if guide.get("group") in groups and guide not in mine and is_indexable(guide)])[:3]


def related_tools(tool) -> list:
    ids = RELATED.get(tool["id"]) or [other["id"] for other in TOOLS if other["category"] == tool["category"] and other["id"] != tool["id"]][:4]
    return [TOOL[tool_id] for tool_id in ids]


def method_html(tool) -> str:
    return (f'<p class="formula">{esc(tool["formula"])}</p><p><strong>Ejemplo.</strong> {rich(tool["example"])}</p>' + (f'<p>{rich(tool["usage_tip"])}</p>' if tool.get("usage_tip") else ""))


def tool_page(tool) -> str:
    tool_id, route = tool["id"], tool["path"]
    section, section_path = SECTIONS[route.strip("/").split("/")[1]]
    crumbs, crumbs_ld = breadcrumb([(section, section_path), (tool["short_title"], None)])
    parts = [(part["heading"], section_body(part)) for part in tool.get("article", [])]
    if tool.get("usage_steps"):
        parts.append(("Cómo se usa", section_body({"steps": [f'**{step["title"]}.** {step["text"]}' for step in tool["usage_steps"]]})))
    for key, heading in (("interpretation", "Cómo leer el resultado"), ("practical_cases", "Ejemplos")):
        if tool.get(key):
            parts.append((heading, "".join(f'<h3>{esc(item["title"])}</h3><p>{rich(item["text"])}</p>' for item in tool[key])))
    parts.append(("Cómo funciona" if tool_id in ADVANCED | LIVE else "Cómo se calcula", method_html(tool)))

    inside = HISTORY if tool_id == "instagram-growth" else ""
    before = comparison_block() if tool_id == "youtube-rpm-revenue" else ""
    answer = f'<p class="respuesta">{rich(tool["respuesta"])}</p>' if tool.get("respuesta") else ""
    notes = "".join(f'<p class="notice">{rich(note)}</p>' for note in tool.get("notes") or [])
    guides = guides_for(tool_id)
    guides = f'<section class="grupo"><h2>Para entenderlo mejor</h2>{covers([guide["id"] for guide in guides])}</section>' if guides else ""
    body = f'''{band(crumbs, tool["title"], tool.get("intro") or tool["description"], CALCULADORAS[tool_id][0])}
<div class="wrap">
<div class="tool-layout">{form_html(tool)}{result_html(tool)}{inside}</div>
<div class="article">
{notes}{before}{answer}
{topics(parts, tool.get("open_topics", 1))}
{faq_html(tool["faqs"])}
{affiliate_block(tool_id)}
</div>
<section class="grupo"><h2>Más calculadoras</h2>{tiles([other["id"] for other in related_tools(tool)][:4])}</section>
{guides}
<div class="article cierre">{sources_html(tool["sources"])}{byline(tool["reviewed"])}</div>
</div>'''
    data = [
        ld("WebApplication", name=tool["title"], url=canonical(route), applicationCategory="UtilitiesApplication", operatingSystem="Any", isAccessibleForFree=True,
           description=tool["description"], inLanguage="es", dateModified=tool["reviewed"], publisher=ORGANIZATION, author=author_ld()),
        faq_ld(tool["faqs"]), crumbs_ld,
    ]
    scripts = "".join(tag for name, tag in CDN.items() if tool_id in LIBRARIES[name])
    if tool_id in ADVANCED:
        scripts += f'<script src="/assets/advanced-tools.js?v={esc(VERSION)}" defer></script>'
    return page(route, tool.get("seo_title") or tool["title"], tool["description"], body, data, is_indexable(tool), scripts, PAYROLL if tool["category"] == "Empleo" else "",
                f' data-tool-page="{esc(tool_id)}" data-tool-title="{esc(tool["short_title"])}" data-tool-path="{esc(route)}"')


PAYROLL = f'<script src="/assets/nomina.js?v={esc(VERSION)}" defer></script>'


# --- Secciones y guías -------------------------------------------------------

def hub_page(route: str, hub) -> str:
    segment = route.strip("/").split("/")[1]
    crumbs, crumbs_ld = breadcrumb([(SECTIONS[segment][0], None)])
    first = hub["tools"][0]
    sections = "".join(section_html(part["heading"], section_body(part)) for part in hub.get("sections", []))
    guides = f'<section class="grupo"><h2>Guías</h2>{covers(hub["guides"])}</section>' if hub.get("guides") else ""
    body = f'''{band(crumbs, hub["title"], hub["lead"], SECCIONES[segment])}
<div class="wrap">
<div class="grupo primero">{tiles(hub["tools"], {first: "l"} if CALCULADORAS[first][0] in GRANDES else {})}{f'<p class="mas">{rich(hub["more"])}</p>' if hub.get("more") else ""}</div>
{f'<div class="article">{sections}</div>' if sections else ""}{guides}
</div>'''
    data = [ld("CollectionPage", name=hub["title"], description=hub["description"], url=canonical(route), inLanguage="es", isPartOf={"@type": "WebSite", "name": "Clicivo", "url": ORIGIN}), crumbs_ld]
    return page(route, hub.get("seo_title") or hub["title"], hub["description"], body, data, is_indexable(hub))


def figures(items) -> str:
    """Las cifras clave de una guía: [cifra, qué es]."""
    return '<dl class="cifras">' + "".join(f"<div><dt>{both(figure)}</dt><dd>{rich(text)}</dd></div>" for figure, text in items) + "</dl>"


def guide_page(guide) -> str:
    route, reviewed = guide["path"], guide["reviewed"]
    picture, theme = GUIAS[guide["id"]]
    crumbs, crumbs_ld = breadcrumb([("Guías", "/es/guias/"), (guide.get("short_title") or guide["title"], None)])
    parts = [(part["heading"], section_body(part)) for part in guide["sections"]]
    summary = figures(guide["cifras"]) if guide.get("cifras") else ""
    note = f'<p class="respuesta">{rich(guide["respuesta"])}</p>' if guide.get("respuesta") else ""
    faqs = faq_html(guide["faqs"]) if guide.get("faqs") else ""
    related = f'<section class="grupo"><h2>Sigue leyendo</h2>{covers(guide["related"])}</section>' if guide.get("related") else ""
    body = f'''{band(crumbs, guide["title"], guide.get("intro") or guide.get("lead") or guide["description"], picture)}
<div class="wrap">
{summary}
<div class="article">{note}{topics(parts, guide.get("open_topics", 2))}{faqs}</div>
<section class="grupo"><h2>Calcula lo tuyo</h2>{tiles(guide["tool_ids"][:4])}</section>
{related}
<div class="article cierre">{sources_html(guide["sources"])}{byline(reviewed)}</div>
</div>'''
    data = [ld("Article", headline=guide["title"], description=guide["description"], dateModified=reviewed, inLanguage="es", mainEntityOfPage=canonical(route), image=canonical(share_image(route)), author=author_ld(), publisher=ORGANIZATION), crumbs_ld]
    if faqs:
        data.append(faq_ld(guide["faqs"]))
    return page(route, guide.get("seo_title") or guide["title"], guide["description"], body, data, is_indexable(guide), theme=theme)


GUIDE_GROUPS = [("YouTube, Instagram y TikTok", "creators"), ("Nómina y empleo", "employment"), ("Dinero y negocio", "money")]


def guides_hub() -> str:
    crumbs, crumbs_ld = breadcrumb([("Guías", None)])
    blocks = "".join(f'<section class="grupo" id="{slug(label)}"><h2>{label}</h2>{covers([guide["id"] for guide in GUIDES if guide.get("group") == key and is_indexable(guide)])}</section>' for label, key in GUIDE_GROUPS)
    description = "Qué pagan YouTube, TikTok e Instagram, cómo saber si creces bien y qué cambia en tu nómina en 2027. Guías cortas, con las cuentas hechas."
    body = f'{band(crumbs, "Guías con las cuentas hechas", "Lo que pagan las plataformas, lo que cobras y lo que cambia en 2027.", SECCIONES["guias"])}<div class="wrap">{blocks}</div>'
    return page("/es/guias/", "Guías para creadores y de nómina, con ejemplos", description, body, [ld("CollectionPage", name="Guías de Clicivo", description=description, url=canonical("/es/guias/"), inLanguage="es"), crumbs_ld])


def payroll_hub() -> str:
    route, title = "/es/empleo/", "Calculadoras de nómina 2027"
    description = "Sueldo neto, finiquito, indemnización, vacaciones y coste para la empresa con los datos de 2027, también para Bizkaia, Gipuzkoa y Araba."
    crumbs, crumbs_ld = breadcrumb([("Nómina", None)])
    order = ["net-salary", "severance", "dismissal-compensation", "employer-cost", "vacation-days"]
    panel = f'<li class="l"><a class="cuadro s-nomina" href="/es/suites/laboral-espana/"><b>Todo junto en un panel</b>{drawing("contrato")}</a></li>'
    body = f'''{band(crumbs, title, "Lo que cobras, lo que te descuentan y lo que te toca si te vas.", SECCIONES["empleo"])}
<div class="wrap">
<div class="grupo primero"><ul class="cuadros">{"".join(tile(tool_id, "l" if tool_id == "net-salary" else "") for tool_id in order)}{panel}</ul></div>
<div class="article">
{section_html("Cuánto queda limpio en 2027", f'<p>Persona sin hijos, con contrato indefinido, fuera del País Vasco y Navarra.</p>{data_table("neto-comun", "Sueldo neto de 2027 según el bruto anual")}<p>El salto entre 18.004 € y 24.000 € es el más brusco. Hasta el salario mínimo no hay retención, y la rebaja desaparece del todo a partir de 23.171,89 €.</p>')}
{section_html("Qué te descuentan y qué paga la empresa", f'<p>Los tipos se aplican sobre la base de cotización, que es el salario del mes con las pagas extra repartidas.</p>{data_table("cotizacion-2027", "Tipos de cotización de 2027 en el Régimen General")}<p>Quien gana más de 5.341,20 € al mes suma la cotización de solidaridad por la parte que pasa de ese tope.</p>')}
</div>
<section class="grupo"><h2>Guías de nómina</h2>{covers([guide["id"] for guide in GUIDES if guide.get("group") == "employment"])}</section>
</div>'''
    return page(route, "Calculadoras de nómina 2027: neto, finiquito y despido", description, body, [ld("CollectionPage", name=title, description=description, url=canonical(route), inLanguage="es"), crumbs_ld])


def payroll_panel() -> str:
    route, title = "/es/suites/laboral-espana/", "Panel laboral: del sueldo a la salida"
    description = "Escribe los datos del contrato una vez y verás el neto, el coste para la empresa, las vacaciones pendientes, el finiquito y la indemnización."
    crumbs, crumbs_ld = breadcrumb([("Nómina", "/es/empleo/"), ("Panel laboral", None)])
    causes = [("ninguna", "Baja voluntaria, sin indemnización"), ("objective", "Despido objetivo: 20 días por año"), ("unfair", "Despido improcedente: 33 días por año"), ("temporary", "Fin de contrato temporal: 12 días por año")]
    pay = [
        ("number", "gross", "Salario bruto anual (€)", 25000, 1, None, 0.01, "Con pagas extra."),
        ("select", "payments", "Número de pagas", "14", None, None, None, [("14", "14 pagas"), ("12", "12 pagas")]),
        ("select", "contract", "Contrato", "indefinido", None, None, None, [("indefinido", "Indefinido"), ("temporal", "Temporal")]),
        ("number", "children", "Hijos a cargo", 0, 0, 12, 1, "A medias con el otro progenitor."),
        ("select", "territory", "Dónde trabajas", "comun", None, None, None, [("comun", "Resto de España"), ("bizkaia", "Bizkaia"), ("gipuzkoa", "Gipuzkoa"), ("araba", "Araba")]),
        ("number", "otherCosts", "Otros costes al año (€)", 0, 0, None, 0.01, "Equipo, formación, prevención…"),
    ]
    leave = [
        ("date", "start", "Primer día de contrato", "2023-09-01", None, None, None, ""),
        ("date", "end", "Último día de trabajo", "2027-01-31", None, None, None, ""),
        ("number", "annualVacation", "Vacaciones al año", 30, 1, 366, 0.5, "En días naturales."),
        ("number", "takenVacation", "Disfrutadas este año", 0, 0, 366, 0.5, "Desde el 1 de enero."),
        ("select", "terminationType", "Cómo termina", "objective", None, None, None, causes),
    ]
    body = f'''{band(crumbs, title, "Escribe los datos una vez y sale todo: neto, coste, vacaciones, finiquito e indemnización.", "contrato")}
<div class="wrap">
<div class="suite-workspace"><form data-suite-form novalidate>
<fieldset><legend>Sueldo</legend><div class="fields">{fields_html("panel", pay)}</div></fieldset>
<fieldset><legend>Salida</legend><div class="fields">{fields_html("panel", leave)}</div></fieldset>
<div class="form-actions"><button class="btn btn-primary btn-calculate" type="submit">Calcular</button><button class="btn" type="button" data-suite-save>Guardar datos</button><button class="btn btn-ghost" type="button" data-suite-load>Recuperar</button></div>
<p class="error-message" data-suite-error role="alert"></p><p class="privacy-line">El cálculo se hace en tu navegador. No guardamos lo que escribes.</p></form>
<section class="suite-results" aria-labelledby="suite-title"><h2 id="suite-title" class="sr-only">Resultado</h2><div data-suite-result></div><p class="result-note">Importes brutos y orientativos. Tu convenio y la causa real de la salida pueden cambiarlos.</p>
<div class="result-actions"><button class="btn" type="button" data-suite-copy>Copiar</button><button class="btn" type="button" data-suite-print>Imprimir o PDF</button></div></section></div>
<div class="article">
{section_html("Un contrato de principio a fin", f'<p>Son los datos que trae el formulario: 25.000 € brutos al año, contrato desde el 1 de septiembre de 2023 y salida el 31 de enero de 2027.</p>{data_table("panel-ejemplo", "Lo que mueve un contrato de 25.000 €")}<p>Si vas a contratar, mira el coste de cada mes y el de una posible salida antes de firmar. Si te vas, compara el finiquito que te ofrecen con el que sale aquí.</p><p>El panel usa las opciones más comunes. Para añadir hijos menores de tres años, cónyuge sin ingresos o una paga extra que se genera en seis meses, abre la calculadora de cada cosa.</p>')}
</div>
<section class="grupo"><h2>Cada cálculo por separado</h2>{tiles(["net-salary", "severance", "dismissal-compensation", "employer-cost"])}</section>
</div>'''
    scripts = f'<script src="/assets/suites.js?v={esc(VERSION)}" defer></script>'
    return page(route, "Panel laboral: sueldo, coste y finiquito en un formulario", description, body, [ld("WebApplication", name=title, url=canonical(route), applicationCategory="UtilitiesApplication", operatingSystem="Any", description=description, inLanguage="es"), crumbs_ld],
                scripts=scripts, first=PAYROLL, main=' data-suite="laboral"')


# --- Portada -----------------------------------------------------------------

# La rueda de la portada: con qué se mueve cada red y qué deja, en euros y en dólares. Las cifras son las de cada calculadora.
STEPS = [1000, 2000, 5000, 10000, 20000, 50000, 100000, 200000, 500000, 1000000]
MONEY = {"EUR": "euros", "USD": "dólares"}


def form_rates(tool_id: str) -> dict:
    """El RPM bajo y el alto con los que se abre una calculadora, por moneda."""
    more = next(field[3] for field in FORM_SCHEMAS[tool_id] if field[0] == "details")
    low, high = (next(field[3] for field in more if field[1] == name) for name in ("rpmLow", "rpmHigh"))
    return {code: [low[index], high[index]] for index, code in enumerate(MONEY)}


WHEEL = {
    "youtube": {"nombre": "YouTube", "que": "visitas", "pasos": STEPS, "inicio": 6, "pais": "Te ven desde", "unidad": MONEY, "enlace": TOOL["youtube-income"]["path"], "boton": "Calcular con mis datos",
                "nota": "En vídeos largos. Son estimaciones: YouTube no publica lo que paga."},
    "shorts": {"nombre": "Shorts", "que": "visitas", "pasos": [10 * step for step in STEPS], "inicio": 6, "rpm": form_rates("youtube-shorts-income"), "unidad": MONEY, "enlace": TOOL["youtube-shorts-income"]["path"], "boton": "Calcular con mis datos",
               "nota": "Es lo que cuentan creadores: YouTube no publica la cifra."},
    "tiktok": {"nombre": "TikTok", "que": "visitas", "pasos": STEPS, "inicio": 6, "rpm": form_rates("tiktok-income"), "pais": "Vives en", "pagan": ["México", "Estados Unidos"], "unidad": MONEY, "enlace": TOOL["tiktok-income"]["path"], "boton": "Calcular con mis datos",
               "nota": "Solo paga en ocho países. El rango es orientativo: TikTok no lo publica."},
    "instagram": {"nombre": "Instagram", "que": "seguidores", "pasos": [1000, 2000, 5000, 10000, 20000, 50000, 100000, 200000, 500000], "inicio": 3,
                  "tramos": [[int(line[0].split(" a ")[1].replace(".", "")), line[1].replace(NBSP, " ").replace(" €", "")] for line in TABLES["ig-tarifas"]["rows"] if " a " in line[0]],
                  "unidad": {"EUR": "euros por publicación"}, "enlace": GUIDE["cuanto-paga-instagram"]["path"], "boton": "Ver las tarifas",
                  "nota": "Lo pagan las marcas. Instagram no paga por visitas ni por seguidores."},
}


def wheel() -> str:
    """El primer dibujo de la rueda llega hecho: YouTube, España, 100.000 visitas."""
    start = WHEEL["youtube"]
    tabs = "".join(f'<button type="button" data-red="{key}" aria-pressed="{"true" if key == "youtube" else "false"}">{item["nombre"]}</button>' for key, item in WHEEL.items())
    countries = "".join(f'<option value="{esc(value.split(":", 1)[1])}"{" selected" if name == "España" else ""}>{esc(name)}</option>' for value, name in PAISES if not value.startswith("propio"))
    result = cell("yt-pais", "España", 2)
    return f'''<section class="mando" data-mando="{esc(json.dumps(WHEEL, ensure_ascii=False, separators=(",", ":")))}"><div class="wrap mando-in">
<div class="mando-texto"><h1>¿Cuánto valen <br>tus <span data-mando-que>{start["que"]}</span>?</h1>
<p class="lead">Gira la rueda y lo ves. Calculadoras gratis para Instagram, YouTube y TikTok.</p>
<div class="redes" role="group" aria-label="Elige una red">{tabs}</div></div>
<div class="rueda" data-rueda style="--t:.6667" data-largo="{len(result)}">
<img class="pista" src="/assets/3d/anillo-blanco.webp" width="900" height="900" alt=""><img class="color" src="/assets/3d/anillo-color.webp" width="900" height="900" alt="" fetchpriority="high">
<img class="moneda m1" src="/assets/3d/moneda_a.webp" width="260" height="260" alt=""><img class="moneda m2" src="/assets/3d/moneda_b.webp" width="260" height="260" alt=""><img class="moneda m3" src="/assets/3d/moneda_c.webp" width="260" height="260" alt="">
<div class="centro"><span data-mando-entrada>100.000 visitas</span><strong data-mando-salida>{result}</strong><span data-mando-unidad>{MONEY["EUR"]}</span></div>
<div class="bola" data-bola role="slider" tabindex="0" aria-label="Visitas" aria-valuemin="0" aria-valuemax="{len(STEPS) - 1}" aria-valuenow="6" aria-valuetext="100.000 visitas: {result} euros"><img src="/assets/3d/anillo-bola.webp" width="497" height="497" alt="" draggable="false"></div>
</div>
<div class="mando-pie"><div class="desde" data-mando-pais><label for="mando-pais">{start["pais"]}</label><select id="mando-pais">{countries}</select></div>
<a class="btn btn-primary" data-mando-enlace href="{esc(start["enlace"])}">{start["boton"]}</a>
<p class="nota" data-mando-nota>{start["nota"]}</p></div>
</div></section>'''


def news(route: str, figure: str, text: str, picture: str, theme: str) -> str:
    return f'<li class="l"><a class="cuadro noticia s-{theme}" href="{esc(route)}"><b><strong>{esc(figure)}</strong>{esc(text)}</b>{drawing(picture)}</a></li>'


HOME_GROUPS = [
    ("Instagram", "/es/instagram/", ["instagram-growth", "instagram-engagement-followers", "instagram-fonts", "instagram-spaces", "instagram-counter"], {"instagram-growth": "xl"}),
    ("YouTube", "/es/youtube/", ["youtube-income", "youtube-shorts-income", "youtube-watch-hours"], {"youtube-income": "l"}),
    ("TikTok", "/es/tiktok/", ["tiktok-engagement", "tiktok-rpm", "tiktok-income"], {"tiktok-income": "l"}),
]


def homepage() -> str:
    def group(title, route, ids, sizes):
        return f'<section class="grupo"><h2><a href="{route}">{title}</a></h2>{tiles(ids, sizes)}</section>'
    guides = [guide["id"] for guide in GUIDES if guide.get("featured") and is_indexable(guide)][:4]
    body = f'''{wheel()}
<div class="wrap">
<section class="ultimas" data-recent-section hidden><h2>Lo último que has abierto</h2><ul data-recent-tools></ul></section>
{"".join(group(*item) for item in HOME_GROUPS)}
<section class="grupo"><h2>Novedades de 2027</h2><ul class="cuadros">
{news(GUIDE["requisitos-youtube-2027"]["path"], "8.000 horas", "para cobrar en YouTube desde el 1 de febrero", "calendario", "youtube")}
{news(GUIDE["smi-2027"]["path"], "1.286 €", "de salario mínimo desde el 1 de enero", "billete", "dinero")}
</ul></section>
{group("Nómina", "/es/empleo/", ["net-salary", "severance", "dismissal-compensation"], {"net-salary": "l"})}
<section class="grupo"><h2><a href="/es/finanzas/">Casa</a> y <a href="/es/negocios/">negocio</a></h2>{tiles(["mortgage", "compound-interest", "profit-margin", "vat-calculator"])}</section>
<section class="grupo"><h2><a href="/es/guias/">Guías</a></h2>{covers(guides)}</section>
<p class="confianza">Las cifras salen de las páginas de ayuda de cada red y de la Agencia Tributaria. Lo que es una estimación, lo decimos. No guardamos lo que escribes. <a href="/metodologia/">Ver las fuentes</a></p>
</div>'''
    data = [ld("WebSite", name="Clicivo", url=ORIGIN, description=SITE["site_description"], inLanguage="es"), {"@context": "https://schema.org", **ORGANIZATION}]
    return page("/", "Calculadoras para Instagram, YouTube y TikTok", SITE["site_description"], body, data, main=' class="portada"')


def fixed_page(route: str, title: str, description: str, text: str) -> str:
    crumbs, crumbs_ld = breadcrumb([(title, None)])
    return page(route, title, description, f'<div class="banda corta"><div class="wrap">{crumbs}<h1>{esc(title)}</h1></div></div><div class="wrap legal">{text}</div>', [crumbs_ld])


def not_found() -> str:
    body = f'''<div class="banda"><div class="wrap"><div class="banda-in"><h1>Esta página no existe</h1><p class="lead">Puede que la dirección esté mal escrita. Estas son las calculadoras más usadas.</p><div class="banda-dibujo">{drawing("diana", lazy=False)}</div></div></div></div>
<div class="wrap"><div class="grupo primero">{tiles(["instagram-growth", "youtube-income", "youtube-shorts-income", "tiktok-income", "net-salary", "instagram-fonts", "youtube-watch-hours", "severance"])}<p class="mas"><a href="/">Ir a la portada</a></p></div></div>'''
    content = page("/404/", "Página no encontrada", "La dirección no existe o se ha movido. Estas son las calculadoras más usadas de Clicivo.", body, indexable=False)
    return re.sub(r'<link rel="canonical"[^>]*>|<meta property="og:url"[^>]*>', "", content)


# Direcciones antiguas que siguen apareciendo en buscadores o enlaces.
REDIRECTS = {
    "/es/herramientas/": "/", "/es/redes-sociales/": "/", "/es/suites/": "/", "/es/suites/creadores/": "/", "/es/suites/pdf-imagenes/": "/es/pdf/",
    "/es/youtube/monetizacion/rpm-youtube/": "/es/youtube/monetizacion/calcular-rpm-youtube/",
    "/es/finanzas-personales/": "/es/finanzas/", "/es/negocios-y-autonomos/": "/es/negocios/", "/politica-cookies/": "/cookies/",
}


def section_redirects() -> dict:
    """Las subcarpetas (/es/instagram/analitica/) llevan a su sección, o a la herramienta si solo hay una."""
    groups = {}
    for tool in TOOLS:
        parts = tool["path"].strip("/").split("/")
        for depth in range(3, len(parts)):
            groups.setdefault("/" + "/".join(parts[:depth]) + "/", []).append(tool)
    return {route: tools[0]["path"] if len(tools) == 1 else SECTIONS[route.split("/")[2]][1] for route, tools in groups.items()}


def write_sitemap() -> int:
    dates = {item["path"]: item["reviewed"] for item in TOOLS + GUIDES} | FECHAS
    routes = []
    for path in PUBLIC.rglob("index.html"):
        if 'name="robots" content="noindex' not in path.read_text(encoding="utf-8"):
            folder = path.parent.relative_to(PUBLIC).as_posix()
            routes.append("/" if folder == "." else f"/{folder}/")
    lines = [f"<url><loc>{esc(canonical(route))}</loc><lastmod>{dates.get(route, UPDATED)}</lastmod></url>" for route in sorted(routes)]
    (PUBLIC / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(lines) + "\n</urlset>", encoding="utf-8")
    return len(routes)


def main() -> None:
    if PUBLIC.exists():
        shutil.rmtree(PUBLIC)
    shutil.copytree(ASSETS, PUBLIC / "assets")
    write_route("/", homepage())
    for tool in TOOLS:
        write_route(tool["path"], tool_page(tool))
    write_route("/es/guias/", guides_hub())
    for guide in GUIDES:
        write_route(guide["path"], guide_page(guide))
    write_route("/es/empleo/", payroll_hub())
    write_route("/es/suites/laboral-espana/", payroll_panel())
    for route, hub in HUBS.items():
        write_route(route, hub_page(route, hub))
    for route, title, description, text in paginas(SITE, esc, spanish_date, TARIFAS["cambio"]):
        write_route(route, fixed_page(route, title, description, text))
    for route, target in (section_redirects() | REDIRECTS).items():
        write_redirect(route, target)
    (PUBLIC / "404.html").write_text(keep_units_together(not_found()), encoding="utf-8")

    count = write_sitemap()
    (PUBLIC / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {ORIGIN}/sitemap.xml\n", encoding="utf-8")
    (PUBLIC / "ads.txt").write_text(f'google.com, {SITE["adsense_publisher_id"]}, DIRECT, f08c47fec0942fa0\n', encoding="utf-8")
    (PUBLIC / "CNAME").write_text("clicivo.com\n", encoding="utf-8")
    (PUBLIC / ".nojekyll").write_text("", encoding="utf-8")
    manifest = {"name": "Clicivo", "short_name": "Clicivo", "description": SITE["site_description"], "lang": "es", "start_url": "/", "display": "standalone", "background_color": "#ffffff", "theme_color": "#ffffff",
                "icons": [{"src": "/assets/apple-touch-icon.png", "sizes": "180x180", "type": "image/png"}, {"src": "/assets/favicon-48.png", "sizes": "48x48", "type": "image/png"}]}
    (PUBLIC / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Páginas en el sitemap: {count}. Calculadoras: {len(TOOLS)}. Guías: {len(GUIDES)}.")


if __name__ == "__main__":
    main()

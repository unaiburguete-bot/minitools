"""Comprueba la web generada en public/. Antes hay que ejecutar: python src/build.py"""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse

import pytest
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
sys.path.insert(0, str(ROOT / "src"))
from build import PAIR, REDIRECTS, euros, section_redirects  # noqa: E402


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


TOOLS, GUIDES, HUBS, TABLES, RATES, SITE = (load(name) for name in ("content/tools.json", "content/guides.json", "content/collections.json", "content/tablas.json", "content/tarifas.json", "config/site.json"))
TOOL = {tool["id"]: tool for tool in TOOLS}
MAIN_TOOLS = [tool for tool in TOOLS if tool.get("indexable", True)]
MAIN_GUIDES = [guide for guide in GUIDES if guide.get("indexable", True)]
HTML_FILES = sorted(PUBLIC.rglob("*.html"))
CREATORS = {tool["id"] for tool in TOOLS if tool["category"] == "Redes sociales"}


def file_for(route: str) -> Path:
    return PUBLIC / route.strip("/") / "index.html"


@lru_cache(maxsize=None)
def html(route: str) -> str:
    return file_for(route).read_text(encoding="utf-8")


@lru_cache(maxsize=None)
def soup(route: str) -> BeautifulSoup:
    return BeautifulSoup(html(route), "html.parser")


def route_of(path: Path) -> str:
    folder = path.parent.relative_to(PUBLIC).as_posix()
    return "/" if folder == "." else f"/{folder}/"


def plain(text) -> str:
    """La web une cada cifra con su símbolo; para comparar textos se deshace esa unión."""
    return str(text).replace("\u00a0", " ").strip()


ROUTES = [route_of(path) for path in HTML_FILES if path.name == "index.html"]
INDEXED = [route for route in ROUTES if "noindex" not in soup(route).select_one('meta[name="robots"]')["content"]]


# --- Direcciones y buscadores ------------------------------------------------

def test_tools_and_routes_are_unique():
    assert len(TOOLS) == 50 and len(TOOL) == 50
    assert len({item["path"] for item in TOOLS + GUIDES}) == len(TOOLS) + len(GUIDES)


def test_no_published_address_is_lost():
    published = (ROOT / "tests/urls_publicadas.txt").read_text(encoding="utf-8").split()
    assert len(published) > 100
    assert not [route for route in published if not file_for(route).exists()]


def test_redirects_point_to_real_pages():
    redirects = section_redirects() | REDIRECTS
    assert redirects["/es/instagram/analitica/"] == "/es/instagram/" and redirects["/es/empleo/salarios/"] == TOOL["net-salary"]["path"]
    for route, target in redirects.items():
        page = soup(route)
        assert "noindex" in page.select_one('meta[name="robots"]')["content"], route
        assert page.select_one('link[rel="canonical"]')["href"] == "https://clicivo.com" + target
        assert page.select_one('meta[http-equiv="refresh"]')["content"] == f"0;url={target}"
        assert file_for(target).exists() and target not in redirects, (route, target)


def test_sitemap_lists_exactly_the_indexable_pages():
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    entries = {node.find("s:loc", ns).text: node.find("s:lastmod", ns).text for node in ET.parse(PUBLIC / "sitemap.xml").findall("s:url", ns)}
    assert set(entries) == {"https://clicivo.com" + route for route in INDEXED}
    assert entries["https://clicivo.com/metodologia/"] == SITE["updated"] and entries["https://clicivo.com/condiciones-de-uso/"] == "2026-09-13"
    for item in TOOLS + GUIDES:
        assert (item["path"] in INDEXED) == item.get("indexable", True), item["id"]
    assert len(MAIN_TOOLS) == 30 and len(MAIN_GUIDES) == 14
    for route in ("/es/pdf/", "/es/imagenes/", "/es/productividad/"):
        assert route not in INDEXED


def test_indexable_pages_have_complete_and_unique_metadata():
    titles, descriptions = set(), set()
    for route in INDEXED:
        page = soup(route)
        title, description = page.title.get_text(), page.select_one('meta[name="description"]')["content"]
        assert 15 <= len(title) <= 66, (route, len(title), title)
        assert 50 <= len(description) <= 160 and not description.endswith("…"), (route, description)
        assert title not in titles and description not in descriptions, route
        titles.add(title), descriptions.add(description)
        assert page.select_one('link[rel="canonical"]')["href"] == "https://clicivo.com" + route
        assert len(page.select("h1")) == 1, route
        image = page.select_one('meta[property="og:image"]')["content"].replace("https://clicivo.com", "")
        assert (PUBLIC / image.lstrip("/")).read_bytes().startswith(b"\xff\xd8\xff"), route
        for block in page.select('script[type="application/ld+json"]'):
            json.loads(block.string)


def test_priority_titles_match_what_people_search():
    expected = {
        "instagram-growth": "Evolución de seguidores de Instagram", "youtube-income": "Cuánto paga YouTube por 1.000, 100.000 y 1 millón de visitas",
        "youtube-shorts-income": "Cuánto paga YouTube Shorts por 1 millón de visitas", "youtube-rpm-revenue": "RPM de YouTube: cómo saber el tuyo",
        "tiktok-income": "Cuánto paga TikTok por 1.000 visitas", "instagram-fonts": "Negrita y letras para Instagram", "net-salary": "sueldo neto 2027",
    }
    for tool_id, text in expected.items():
        assert text in soup(TOOL[tool_id]["path"]).title.get_text(), tool_id


def test_internal_links_and_anchors_work():
    broken = []
    for path in HTML_FILES:
        page = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
        ids = {node["id"] for node in page.select("[id]")}
        for tag, attribute in (("a", "href"), ("link", "href"), ("script", "src"), ("img", "src")):
            for node in page.find_all(tag):
                url = urlparse(node.get(attribute, ""))
                if node.get(attribute, "").startswith("#"):
                    if url.fragment not in ids:
                        broken.append((path.name, node.get(attribute)))
                elif not url.scheme and url.path or url.netloc == "clicivo.com":
                    target = PUBLIC / url.path.lstrip("/")
                    if not (target / "index.html" if url.path.endswith("/") else target).exists():
                        broken.append((path.relative_to(PUBLIC).as_posix(), node.get(attribute)))
    assert not broken, broken[:20]


def test_content_never_links_to_a_redirect():
    redirects = section_redirects() | REDIRECTS
    for route in ROUTES:
        if route not in redirects:
            links = {link["href"].split("#")[0] for link in soup(route).select("a[href^='/']")}
            assert not links & set(redirects), (route, links & set(redirects))


# --- Calculadoras ------------------------------------------------------------

def test_every_tool_page_is_complete():
    for tool in TOOLS:
        page = soup(tool["path"])
        assert page.select_one(f'form.tool-form[data-tool="{tool["id"]}"]') and page.select_one("#result-body"), tool["id"]
        assert plain(page.select_one("h1").get_text()) == euros(tool["title"])
        assert len(page.select(".faq details")) >= 3 and len(page.select(".grupo [data-tool-row]")) >= 3, tool["id"]
        assert page.select_one(".temas .tema[open]") and page.select_one(".banda-dibujo img"), tool["id"]
        assert page.select_one(".sources a[href^='http']") and page.select_one('.byline a[href="/metodologia/"]'), tool["id"]
        controls = {node.get("name") for node in page.select(".tool-form input, .tool-form select, .tool-form textarea")}
        labels = {node["for"] for node in page.select(".tool-form label[for]")}
        assert controls <= labels, (tool["id"], controls - labels)


def test_forms_contain_the_fields_their_calculation_uses():
    expected = {
        "instagram-growth": {"initial", "final", "days", "target"}, "instagram-engagement-followers": {"followers", "likes", "comments", "saves", "shares", "reach"},
        "tiktok-income": {"country", "views", "rpmLow", "rpmHigh", "currency", "targetIncome"}, "tiktok-rpm": {"rewards", "qualifiedViews", "targetViews", "currency"},
        "youtube-income": {"country", "views", "rpmLow", "rpmHigh", "currency", "targetIncome"}, "youtube-shorts-income": {"views", "rpmLow", "rpmHigh", "currency", "targetIncome"},
        "youtube-rpm-revenue": {"revenue", "currency", "views", "targetViews", "targetIncome"}, "youtube-cpm": {"cost", "currency", "adImpressions", "monetizedPlaybacks", "targetImpressions"},
        "net-salary": {"direction", "gross", "territory", "payments", "contract", "children", "family", "childrenShare", "childrenUnder3", "age", "manualRate", "other"},
        "severance": {"start", "end", "salary", "payments", "takenVacation", "cause", "annualVacation", "accrual", "notice", "other"},
        "employer-cost": {"gross", "contract", "activity", "bonus", "other", "customActivity"}, "dismissal-compensation": {"start", "end", "salary", "type"},
        "vat-calculator": {"direction", "amount", "ratePreset", "customRate"}, "unit-converter": {"dimension", "value", "from", "to"},
    }
    for tool_id, names in expected.items():
        assert {node["name"] for node in soup(TOOL[tool_id]["path"]).select(".tool-form [name]")} == names, tool_id


def test_conditional_fields_depend_on_a_real_option():
    found = 0
    for tool in TOOLS:
        page = soup(tool["path"])
        for field in page.select("[data-solo-si]"):
            name, value = field["data-solo-si"].split("=")
            assert page.select_one(f'select[name="{name}"] option[value="{value}"]'), tool["id"]
            found += 1
    assert found == 5


def test_country_options_match_the_published_table():
    options = {option.get_text(): option["value"] for option in soup(TOOL["youtube-income"]["path"]).select('select[name="country"] option')}
    for country, by_thousand, *_ in TABLES["yt-pais"]["rows"]:
        # «país:bajo:alto» en euros y, detrás, en dólares.
        values = [float(value) for value in options[country].split(":")[1:]]
        published = []
        for version in PAIR.fullmatch(by_thousand).groups():
            figures = [float(figure.replace(",", ".")) for figure in re.findall(r"[\d,]+", version)]
            published += [figures[0], figures[-1]]
        assert values == published, country


def test_euros_come_from_the_dollar_estimates_and_the_central_bank_rate():
    rate = RATES["cambio"]["dolares_por_euro"]
    assert 0.8 < rate < 1.6 and RATES["cambio"]["fuente"].startswith("https://www.ecb.europa.eu/")
    options = {option.get_text(): option["value"] for option in soup(TOOL["youtube-income"]["path"]).select('select[name="country"] option')}
    for country, (low, high) in RATES["youtube"].items():
        values = [float(value) for value in options[country].split(":")[1:]]
        assert values[2:] == [low, high] and all(abs(euro * rate / dollar - 1) < 0.03 for euro, dollar in zip(values, values[2:])), country
    for key, tool_id in (("shorts", "youtube-shorts-income"), ("tiktok", "tiktok-income")):
        fields = soup(TOOL[tool_id]["path"]).select("[data-pareja]")
        assert [float(field["data-pareja"].split("|")[1]) for field in fields] == [RATES[key][0], RATES[key][-1]], key
        assert all(field["value"] == field["data-pareja"].split("|")[0] and abs(float(field["value"]) * rate / float(field["data-pareja"].split("|")[1]) - 1) < 0.03 for field in fields), key
    method = plain(soup("/metodologia/").get_text(" ", strip=True))
    assert f"1 € = {str(rate).replace('.', ',')} dólares" in method and soup("/metodologia/").select_one(f'a[href="{RATES["cambio"]["fuente"]}"]')


def test_figures_in_texts_follow_the_exchange_rate():
    """Una cifra escrita a mano en las dos monedas es la misma, o la convertida (dinero hacia abajo, visitas hacia arriba)."""
    rate, checked = RATES["cambio"]["dolares_por_euro"], 0

    def numbers(text):
        # En «entre 1 y 4 millones», el 1 también son millones.
        text = re.sub(r"(?<![\d.,])(\d{1,3}(?:,\d+)?) (?=[ay] [\d,]+ millones)", r"\1 millones ", text)
        return [float(figure.replace(".", "").replace(",", ".")) * (1e6 if unit else 1) for figure, unit in re.findall(r"(\d[\d.]*(?:,\d+)?)( mill)?", text)]

    def walk(node, where):
        nonlocal checked
        for key, value in node.items() if isinstance(node, dict) else enumerate(node) if isinstance(node, list) else ():
            walk(value, f"{where}/{key}")
        for in_euros, in_dollars in PAIR.findall(node) if isinstance(node, str) else ():
            euro, dollar = numbers(in_euros), numbers(in_dollars)
            if len(euro) != len(dollar) or "céntimo" in in_euros and "US$" in in_dollars:
                continue
            for a, b in zip(euro, dollar):
                assert a == b or abs(a * rate / b - 1) < 0.06 or abs(a / rate / b - 1) < 0.06 or abs(a * rate - b) < 0.6, (where, in_euros, in_dollars, a, b)
                checked += 1

    for item in TOOLS + GUIDES:
        walk(item, item["id"])
    walk(HUBS, "secciones")
    assert checked > 120


def test_pages_arrive_in_euros_and_carry_the_dollar_version():
    # Lo único que se queda en dólares es lo que otra empresa fija o publica en dólares, y siempre dicho con palabras.
    official = {"1 dólar", "0,01 dólares", "25 dólares", "100 dólares", "1,10 dólares", f"{str(RATES['cambio']['dolares_por_euro']).replace('.', ',')} dólares"}
    versions = 0
    for path in HTML_FILES:
        text = path.read_text(encoding="utf-8")
        assert not PAIR.search(text), (path, PAIR.search(text).group(0))
        page = BeautifulSoup(text, "html.parser")
        for node in page.select("[data-usd]"):
            versions += 1
            assert node.get_text() != node["data-usd"] and "€" not in node["data-usd"] and "euro" not in node["data-usd"], (path, node)
        for node in page.select("select, script, footer"):
            node.extract()
        visible = plain(page.get_text(" "))
        assert "US$" not in visible, path
        assert set(re.findall(r"[\d.,]*\d dólar(?:es)?", visible)) <= official, (path, re.findall(r"[\d.,]*\d dólar(?:es)?", visible))
    assert versions > 300


def test_result_actions_and_libraries():
    for tool in TOOLS:
        page = soup(tool["path"])
        if tool["category"] in {"Redes sociales", "Finanzas", "Negocios", "Empleo"} and tool["id"] not in {"instagram-fonts", "instagram-counter", "instagram-spaces"}:
            for action in ("js-whatsapp", "js-copy-result", "js-download-pdf", "js-download-csv"):
                assert page.select_one(f".result-actions .{action}"), (tool["id"], action)
        assert "jspdf" not in html(tool["path"]), "jsPDF se descarga solo al pedir el PDF"


def test_growth_page_has_history_and_youtube_rpm_has_comparison():
    history = soup(TOOL["instagram-growth"]["path"]).select_one("#historial form[data-growth-history]")
    assert {node["name"] for node in history.select("[name]")} == {"date", "followers", "history"}
    for hook in ("import", "export", "reminder", "delete", "sheet", "result", "status", "error"):
        assert history.select_one(f"[data-growth-{hook}]"), hook
    comparison = soup(TOOL["youtube-rpm-revenue"]["path"]).select_one("#comparar-periodos form[data-youtube-comparison]")
    assert {node["name"] for node in comparison.select("input, select")} == {"baseViews", "baseRevenue", "currentViews", "currentRevenue", "currency"}
    assert comparison.select_one("[data-comparison-export]") and comparison.select_one("[data-comparison-example]")


def test_pages_arrive_with_their_first_result():
    results = load("content/resultados.json")
    for tool in TOOLS:
        body = soup(tool["path"]).select_one("#result-body")
        assert ("result-placeholder" in body.get("class", [])) != (tool["id"] in results), tool["id"]
    assert set(CREATORS) <= set(results) and len(results) == 35
    assert "140 a 360 €" in plain(soup(TOOL["youtube-income"]["path"]).select_one("#result-body").get_text())


def test_view_presets_match_the_content():
    presets = [tool for tool in TOOLS if tool.get("view_presets")]
    assert {tool["id"] for tool in presets} == {"youtube-income", "youtube-shorts-income", "tiktok-income"}
    for tool in presets:
        page = soup(tool["path"])
        assert page.select_one("[data-view-presets]").has_attr("hidden") and page.select_one('input[name="views"]')
        assert [int(button["data-view-preset"]) for button in page.select("[data-view-preset]")] == tool["view_presets"]


def test_pdf_split_does_not_preselect_pages():
    form = soup(TOOL["pdf-split"]["path"]).select_one(".tool-form")
    assert form.select_one('[name="ranges"]')["value"] == ""
    assert form.select_one("[data-pdf-example]") and form.select_one('[data-pdf-file-status][role="status"]')


def test_payroll_pages_load_the_engine_before_the_interface():
    for route in [tool["path"] for tool in TOOLS if tool["category"] == "Empleo"] + ["/es/suites/laboral-espana/"]:
        assert 0 < html(route).index("/assets/nomina.js") < html(route).index("/assets/site.js"), route
    panel = soup("/es/suites/laboral-espana/").select_one('[data-suite="laboral"] [data-suite-form]')
    assert {"gross", "annualVacation", "terminationType"} <= {node["name"] for node in panel.select("[name]")}


# --- Contenido ---------------------------------------------------------------

def test_tables_come_from_the_generator():
    used = 0
    for item in TOOLS + GUIDES:
        for section in item.get("article", []) + item.get("sections", []):
            if not section.get("table"):
                continue
            table = TABLES[section["table"]] if isinstance(section["table"], str) else section["table"]
            rendered = [[plain(cell.get_text()) for cell in row.select("th,td")] for caption in soup(item["path"]).select("figcaption") if plain(caption.get_text()) == euros(section["caption"]) for row in caption.parent.select("tbody tr")]
            assert rendered == [[plain(euros(cell)) for cell in row] for row in table["rows"]], (item["id"], section["caption"])
            used += 1
    assert used >= 65


def test_main_pages_have_enough_original_text():
    def words(route):
        page = BeautifulSoup(html(route), "html.parser").select_one("main")
        for node in page.select("nav, form, .result-panel, .sources, .grupo"):
            node.decompose()
        return len(page.get_text(" ", strip=True).split())
    for guide in MAIN_GUIDES:
        assert words(guide["path"]) >= 380, (guide["id"], words(guide["path"]))
    for tool in MAIN_TOOLS:
        assert words(tool["path"]) >= 300, (tool["id"], words(tool["path"]))


def test_no_paragraph_is_repeated_between_main_pages():
    seen = {}
    for route in INDEXED:
        for node in BeautifulSoup(html(route), "html.parser").select("main .article p"):
            text = " ".join(node.get_text(" ", strip=True).split())
            if len(text) > 90 and not node.find_parent(class_="affiliate-card"):
                assert text not in seen or seen[text] == route, (route, seen.get(text), text[:80])
                seen[text] = route


def test_guides_are_complete_articles():
    for guide in GUIDES:
        page = soup(guide["path"])
        kinds = [json.loads(block.string)["@type"] for block in page.select('script[type="application/ld+json"]')]
        assert "Article" in kinds and "BreadcrumbList" in kinds, guide["id"]
        assert len(page.select(".tema")) >= 4 and page.select("[data-tool-row]") and page.select_one(".sources a"), guide["id"]
        if guide in MAIN_GUIDES:
            assert 3 <= len(page.select(".cifras div")) <= 4, guide["id"]


def test_sections_list_their_tools_and_guides():
    for route, hub in HUBS.items():
        page = soup(route)
        assert [row["data-tool-row"] for row in page.select("[data-tool-row]")] == hub["tools"]
        assert all(TOOL[tool_id]["path"].startswith(route) for tool_id in hub["tools"])
        assert [row["data-guide-click"] for row in page.select(".tapas [data-guide-click]")] == hub.get("guides", [])
    listed = {tool_id for hub in HUBS.values() for tool_id in hub["tools"]} | {tool["id"] for tool in TOOLS if tool["category"] == "Empleo"}
    assert listed == set(TOOL)


def test_home_is_visual_and_short():
    page = soup("/")
    main = page.select_one("main")
    assert page.select_one("h1").get_text() == "¿Cuánto valen tus visitas?" and "Calculadoras" in page.title.get_text()
    assert {"instagram-growth", "youtube-income", "youtube-shorts-income", "tiktok-income", "net-salary"} <= {row["data-tool-row"] for row in main.select("[data-tool-row]")}
    assert main.select_one("[data-recent-tools]") and "8.000 horas" in plain(main.get_text())
    # La portada se mira, no se lee: cada cuadro lleva dibujo y pocas palabras.
    for tile in main.select(".cuadro, .tapa"):
        assert tile.select_one("img[alt='']") and len(tile.get_text(" ", strip=True).split()) <= 14, tile.get_text()
    for node in main.select("select"):
        node.extract()
    assert len(main.get_text(" ", strip=True).split()) <= 260
    soup.cache_clear()


def test_home_wheel_uses_the_same_figures_as_the_calculators():
    wheel = soup("/").select_one("[data-mando]")
    networks = json.loads(wheel["data-mando"])
    assert set(networks) == {button["data-red"] for button in wheel.select("[data-red]")} == {"youtube", "shorts", "tiktok", "instagram"}
    countries = {option.get_text(): option["value"] for option in wheel.select("option")}
    form = {option.get_text(): option["value"].split(":", 1)[1] for option in soup(TOOL["youtube-income"]["path"]).select('select[name="country"] option')}
    assert countries == {name: value for name, value in form.items() if name in {row[0] for row in TABLES["yt-pais"]["rows"]}}
    assert plain(wheel.select_one("[data-mando-salida]").get_text()) == euros(next(row[2] for row in TABLES["yt-pais"]["rows"] if row[0] == "España"))
    assert wheel.select_one("[data-mando-unidad]").get_text() == "euros"
    for key, tool_id in (("shorts", "youtube-shorts-income"), ("tiktok", "tiktok-income")):
        fields = [[float(value) for value in node["data-pareja"].split("|")] for node in soup(TOOL[tool_id]["path"]).select('[name="rpmLow"], [name="rpmHigh"]')]
        assert [networks[key]["rpm"][code] for code in ("EUR", "USD")] == [list(values) for values in zip(*fields)], key
    assert [f"{text} €" for _, text in networks["instagram"]["tramos"]] == [plain(row[1]) for row in TABLES["ig-tarifas"]["rows"] if " a " in row[0]]
    for network in networks.values():
        assert network["pasos"] == sorted(network["pasos"]) and 0 <= network["inicio"] < len(network["pasos"])
        assert file_for(network["enlace"]).exists() and ("no publica" in network["nota"] or "no lo publica" in network["nota"] or "marcas" in network["nota"])
    assert not set(networks["tiktok"]["pagan"]) - set(countries)


def test_estimates_are_never_presented_as_official():
    for tool_id in ("youtube-income", "youtube-shorts-income", "tiktok-income", "youtube-rpm-revenue"):
        text = plain(soup(TOOL[tool_id]["path"]).select_one("main").get_text(" ", strip=True))
        assert "no publica" in text or "No son datos oficiales" in text, tool_id
    tiktok = plain(soup(TOOL["tiktok-income"]["path"]).get_text(" ", strip=True))
    assert "No paga por visitas en España, Argentina, Colombia, Chile, Perú" in tiktok


# --- Titular, publicidad y privacidad ----------------------------------------

def test_owner_identity_is_only_on_legal_and_privacy_pages():
    pattern = re.compile("|".join(re.escape(SITE[key]) for key in ("operator_name", "operator_tax_id", "operator_address")), re.I)
    kinds = {".html", ".js", ".css", ".json", ".svg", ".txt", ".webmanifest", ".xml"}
    hits = {path.relative_to(PUBLIC).as_posix() for path in PUBLIC.rglob("*") if path.suffix in kinds and pattern.search(path.read_text(encoding="utf-8"))}
    assert hits == {"aviso-legal/index.html", "privacidad/index.html"}
    values = [field.get_text(strip=True) for field in soup("/aviso-legal/").select("dd")]
    assert values == [SITE[key] for key in ("operator_name", "operator_trade_name", "operator_tax_id", "operator_address", "contact_email")]


def test_author_is_shown_only_when_the_owner_sets_it():
    page = html(GUIDES[0]["path"])
    if SITE.get("author_name"):
        assert SITE["author_name"] in page
    else:
        assert '"@type":"Person"' not in page and "Por <a" not in page


def test_trust_pages_exist_and_are_linked_from_every_footer():
    routes = ["/sobre-clicivo/", "/metodologia/", "/condiciones-de-uso/", "/publicidad-y-afiliacion/", "/privacidad/", "/cookies/", "/aviso-legal/", "/contacto/"]
    for route in routes:
        assert len(soup(route).select_one("main").get_text(" ", strip=True)) > 600, route
    for route in INDEXED:
        assert set(routes) <= {link["href"] for link in soup(route).select("footer a")}, route


def test_adsense_code_is_ready_but_no_ads_are_served():
    assert f'google-adsense-account" content="{SITE["adsense_account_id"]}"' in html("/")
    assert (PUBLIC / "ads.txt").read_text(encoding="utf-8").strip() == f'google.com, {SITE["adsense_publisher_id"]}, DIRECT, f08c47fec0942fa0'
    for path in HTML_FILES:
        text = path.read_text(encoding="utf-8")
        assert "adsbygoogle.js" not in text and "googletagmanager.com/gtag/js" not in text, path
    assert soup("/privacidad/").select_one('a[href="https://policies.google.com/technologies/partner-sites?hl=es"]')


def test_analytics_needs_permission():
    panel = soup("/").select_one("#cookie-preferences[hidden][data-analytics-id]")
    assert [button["data-analytics-choice"] for button in panel.select("[data-analytics-choice]")] == ["deny", "allow"]
    assert soup("/").select_one('footer button[data-cookie-settings][aria-controls="cookie-preferences"]')


def test_affiliate_link_is_disclosed_and_limited():
    found = set()
    for tool in TOOLS:
        card = soup(tool["path"]).select_one("aside.affiliate-card")
        if card:
            found.add(tool["id"])
            link = card.select_one('a[data-affiliate="metricool"]')
            assert link["href"] == SITE["affiliate_url"] and {"sponsored", "noopener"} <= set(link["rel"])
            assert "puede recibir una comisión" in card.get_text(" ", strip=True) and "Enlace de afiliación" in card.get_text()
    assert found == {"instagram-growth", "instagram-engagement-followers"}


# --- Archivos ----------------------------------------------------------------

def test_assets_are_published_with_one_version():
    for name in ("logo-mark.svg", "logo-clicivo.svg", "favicon.svg", "favicon-48.png", "apple-touch-icon.png", "styles.css", "site.js", "advanced-tools.js", "suites.js", "nomina.js"):
        assert (PUBLIC / "assets" / name).exists(), name
    assert (PUBLIC / "assets/manrope-latin.woff2").read_bytes().startswith(b"wOF2") and (PUBLIC / "assets/manrope-OFL.txt").is_file()
    assert 'url("manrope-latin.woff2")' in (PUBLIC / "assets/styles.css").read_text(encoding="utf-8")
    versions = {match for route in INDEXED for match in re.findall(r'/assets/[a-z-]+\.(?:css|js)\?v=([^"]+)"', html(route))}
    assert versions == {SITE["quality_version"]}
    assert (PUBLIC / "CNAME").read_text().strip() == "clicivo.com"
    assert "Sitemap: https://clicivo.com/sitemap.xml" in (PUBLIC / "robots.txt").read_text()


def test_logo_is_the_original_one():
    """El logotipo del titular no se toca: la C con el degradado de azul a turquesa y el nombre al lado."""
    mark = (PUBLIC / "assets/logo-mark.svg").read_text(encoding="utf-8")
    assert 'd="M49 16A23 23 0 1 0 49 48"' in mark and 'stop-color="#2657d8"' in mark and 'stop-color="#12b8b0"' in mark and 'stroke-width="11"' in mark
    assert mark == (PUBLIC / "assets/favicon.svg").read_text(encoding="utf-8")
    for route in INDEXED:
        for brand in soup(route).select(".brand"):
            assert brand.select_one("img")["src"] == "/assets/logo-mark.svg" and brand.get_text(strip=True) == "Clicivo", route


def test_every_drawing_exists_and_is_light():
    used = {image["src"] for route in ROUTES for image in soup(route).select('img[src^="/assets/3d/"]')}
    assert len(used) > 30
    for source in used:
        data = (PUBLIC / source.lstrip("/")).read_bytes()
        assert data[8:12] == b"WEBP" and len(data) < 45_000, (source, len(data))
    for route in INDEXED:
        for image in soup(route).select("main img"):
            assert image.has_attr("width") and image.has_attr("height") and image.has_attr("alt"), route


def test_every_class_in_the_pages_has_a_style():
    css = (PUBLIC / "assets/styles.css").read_text(encoding="utf-8")
    known = set(re.findall(r"\.([a-zA-Z][\w-]*)", css))
    used = {name for route in ROUTES for node in soup(route).select("[class]") for name in node["class"]}
    # Clases que solo sirven para encontrar el elemento desde el código.
    hooks = {name for name in used if name.startswith("js-")} | {"tool-form", "calculator", "growth-history", "text", "rango", "fields", "field", "result-subheading", "dato"}
    assert not used - known - hooks, sorted(used - known - hooks)


@pytest.mark.parametrize("event", ["tool_view", "tool_complete", "time_to_result_ms", "result_share", "result_pdf_download", "result_csv_download", "history_add", "history_reminder", "wheel_use", "scroll_depth", "web_vitals"])
def test_measurement_events_are_present(event):
    assert event in (PUBLIC / "assets/site.js").read_text(encoding="utf-8")

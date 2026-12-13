from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
TOOLS = json.loads((ROOT / "content" / "tools.json").read_text(encoding="utf-8"))
GUIDES = json.loads((ROOT / "content" / "guides.json").read_text(encoding="utf-8"))
HTML_FILES = sorted(PUBLIC.rglob("index.html"))
LEGACY_REDIRECT_ROUTES = {
    "/es/herramientas/": "/",
    "/es/youtube/monetizacion/rpm-youtube/": "/es/youtube/monetizacion/calcular-rpm-youtube/",
    "/es/finanzas-personales/": "/es/finanzas/",
    "/es/negocios-y-autonomos/": "/es/negocios/",
    "/politica-cookies/": "/cookies/",
}


def route_for_file(path: Path) -> str:
    rel = path.relative_to(PUBLIC)
    return "/" if rel.as_posix() == "index.html" else "/" + rel.parent.as_posix().strip("/") + "/"


def page_is_indexable(path: Path) -> bool:
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    robots = soup.select_one('meta[name="robots"]')
    return not robots or "noindex" not in robots.get("content", "").lower()


INDEXABLE_HTML_FILES = [path for path in HTML_FILES if page_is_indexable(path)]


def local_target(url: str) -> Path | None:
    if not url or url.startswith(("mailto:", "tel:", "javascript:", "#")):
        return None
    parsed = urlparse(url)
    if parsed.scheme and parsed.netloc and parsed.netloc != "clicivo.com":
        return None
    path = parsed.path
    if path == "/":
        return PUBLIC / "index.html"
    if path.endswith("/"):
        return PUBLIC / path.strip("/") / "index.html"
    return PUBLIC / path.lstrip("/")


def test_expected_tool_count_and_unique_urls():
    assert len(TOOLS) == 50
    assert len({tool["id"] for tool in TOOLS}) == 50
    assert len({tool["path"] for tool in TOOLS}) == 50
    assert sum(bool(tool.get("new")) for tool in TOOLS) == 33


def test_every_tool_route_exists_and_has_form():
    for tool in TOOLS:
        path = PUBLIC / tool["path"].strip("/") / "index.html"
        assert path.exists(), tool["path"]
        soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
        form = soup.select_one(f'form[data-tool="{tool["id"]}"]')
        assert form is not None, tool["id"]
        assert soup.select_one("#result-body") is not None
        assert soup.select_one("h1")


def test_all_pages_have_core_seo_tags():
    canonicals = set()
    for path in INDEXABLE_HTML_FILES:
        soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
        assert soup.title and soup.title.get_text(strip=True)
        desc = soup.select_one('meta[name="description"]')
        canonical = soup.select_one('link[rel="canonical"]')
        assert desc and 50 <= len(desc.get("content", "")) <= 160, path
        assert canonical and canonical.get("href", "").startswith("https://clicivo.com/"), path
        assert canonical["href"] not in canonicals, canonical["href"]
        canonicals.add(canonical["href"])
        assert soup.select_one('meta[property="og:title"]')
        assert soup.select_one('meta[property="og:image"]')
        assert soup.select_one('script[type="application/ld+json"]')


def test_internal_links_are_valid():
    broken = []
    for page in HTML_FILES:
        soup = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
        for tag, attr in [("a", "href"), ("link", "href"), ("script", "src"), ("img", "src")]:
            for node in soup.find_all(tag):
                target = local_target(node.get(attr, ""))
                if target is not None and not target.exists():
                    broken.append((str(page.relative_to(PUBLIC)), node.get(attr), str(target.relative_to(PUBLIC))))
    assert not broken, broken[:20]


def test_sitemap_matches_indexable_pages():
    tree = ET.parse(PUBLIC / "sitemap.xml")
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = {node.text for node in tree.findall("s:url/s:loc", ns)}
    expected = {"https://clicivo.com" + route_for_file(path) for path in INDEXABLE_HTML_FILES}
    assert locs == expected
    assert not any("finanzas-personales" in loc or "negocios-y-autonomos" in loc or "politica-cookies" in loc for loc in locs)


def test_brand_assets_and_operational_files_exist():
    expected = [
        "assets/logo-mark.svg", "assets/logo-clicivo.svg", "assets/favicon.svg",
        "assets/favicon-48.png", "assets/apple-touch-icon.png", "assets/og-clicivo.png",
        "assets/styles.css", "assets/site.js", "assets/advanced-tools.js", "assets/suites.js", "robots.txt", "manifest.webmanifest", "CNAME", ".nojekyll",
    ]
    for item in expected:
        assert (PUBLIC / item).exists(), item
    assert (PUBLIC / "CNAME").read_text().strip() == "clicivo.com"
    assert "Sitemap: https://clicivo.com/sitemap.xml" in (PUBLIC / "robots.txt").read_text()


def test_personal_identity_is_only_published_on_legal_and_privacy_pages():
    settings = json.loads((ROOT / "config/site.json").read_text(encoding="utf-8"))
    identity = re.compile(re.escape(settings["operator_name"]), re.I)
    text_types = {".html", ".js", ".css", ".json", ".svg", ".txt", ".webmanifest", ".xml"}
    hits = {
        path.relative_to(PUBLIC).as_posix()
        for path in PUBLIC.rglob("*")
        if path.is_file() and path.suffix in text_types
        and identity.search(path.read_text(encoding="utf-8"))
    }
    assert hits == {"aviso-legal/index.html", "privacidad/index.html"}


def test_new_priority_routes_exist():
    expansion_routes = {
        "/es/pdf/unir-dividir/unir-pdf/",
        "/es/pdf/unir-dividir/dividir-pdf/",
        "/es/pdf/organizar/organizar-paginas-pdf/",
        "/es/pdf/convertir/imagenes-a-pdf/",
        "/es/pdf/convertir/pdf-a-jpg/",
        "/es/imagenes/optimizar/comprimir-imagenes/",
        "/es/imagenes/redimensionar/cambiar-tamano-imagen/",
        "/es/imagenes/convertir/convertir-jpg-png-webp/",
        "/es/imagenes/editar/recortar-imagen/",
        "/es/imagenes/privacidad/eliminar-metadatos-exif/",
        "/es/productividad/texto/contador-palabras-caracteres/",
        "/es/productividad/texto/conversor-mayusculas-minusculas/",
        "/es/productividad/texto/comparar-textos/",
        "/es/productividad/qr/generador-codigo-qr/",
        "/es/productividad/qr/generador-qr-wifi/",
    }
    all_routes = {t["path"] for t in TOOLS}
    assert expansion_routes <= all_routes
    assert expansion_routes <= {t["path"] for t in TOOLS if t.get("new")}


def test_new_category_routes_exist():
    for route in ["es/pdf", "es/imagenes", "es/productividad"]:
        assert (PUBLIC / route / "index.html").exists(), route


def test_tool_pages_have_substantial_unique_content():
    titles = set()
    for tool in TOOLS:
        path = PUBLIC / tool["path"].strip("/") / "index.html"
        soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
        text = " ".join(soup.get_text(" ", strip=True).split())
        assert len(text) > 1700, (tool["id"], len(text))
        title = soup.select_one("h1").get_text(" ", strip=True)
        assert title not in titles
        titles.add(title)
        assert len(soup.select(".faq details")) >= 3
        assert len(soup.select(".related-link")) >= 3


def test_legacy_routes_redirect_without_indexing():
    for route, target in LEGACY_REDIRECT_ROUTES.items():
        path = PUBLIC / route.strip("/") / "index.html"
        assert path.exists(), route
        soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
        robots = soup.select_one('meta[name="robots"]')
        canonical = soup.select_one('link[rel="canonical"]')
        assert robots and "noindex" in robots.get("content", "")
        assert canonical and canonical["href"] == "https://clicivo.com" + target
        assert soup.select_one('meta[http-equiv="refresh"]')


def test_no_internal_seo_notes_or_keyword_lists_are_public():
    forbidden = ["Prioridad SEO:", "Consultas relacionadas:"]
    hits = []
    for path in INDEXABLE_HTML_FILES:
        text = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser").get_text(" ", strip=True)
        for phrase in forbidden:
            if phrase in text:
                hits.append((str(path.relative_to(PUBLIC)), phrase))
    assert not hits, hits[:20]


def test_trust_and_monetization_pages_exist():
    routes = [
        "/sobre-clicivo/", "/metodologia/", "/condiciones-de-uso/",
        "/publicidad-y-afiliacion/", "/privacidad/", "/cookies/",
        "/aviso-legal/", "/contacto/",
    ]
    for route in routes:
        path = PUBLIC / route.strip("/") / "index.html"
        assert path.exists(), route
        text = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser").get_text(" ", strip=True)
        assert len(text) > 700, (route, len(text))


def test_adsense_verification_and_analytics_preference_in_home():
    home = (PUBLIC / "index.html").read_text(encoding="utf-8")
    assert 'google-adsense-account" content="ca-pub-2391387240778857"' in home
    assert "googletagmanager.com/gtag/js" not in home
    soup = BeautifulSoup(home, "html.parser")
    panel = soup.select_one("#cookie-preferences[hidden][data-analytics-id]")
    assert panel and len(panel.select("[data-analytics-choice]")) == 2
    assert soup.select_one('button[data-cookie-settings][aria-controls="cookie-preferences"]')
    assert (PUBLIC / "ads.txt").read_text(encoding="utf-8").strip() == "google.com, pub-2391387240778857, DIRECT, f08c47fec0942fa0"


def test_priority_tool_forms_contain_new_fields():
    expected_fields = {
        "tiktok-income": {"totalViews", "views", "rpmLow", "rpm", "rpmHigh", "months", "targetIncome"},
        "tiktok-rpm": {"rewards", "qualifiedViews", "targetViews"},
        "youtube-income": {"views", "rpmLow", "rpm", "rpmHigh", "months", "targetIncome"},
        "youtube-rpm-revenue": {"revenue", "views", "targetViews", "targetIncome"},
        "youtube-cpm": {"cost", "adImpressions", "monetizedPlaybacks", "targetImpressions"},
        "youtube-shorts-income": {"views", "rpmLow", "rpm", "rpmHigh", "months", "targetIncome"},
        "net-salary": {"direction", "gross", "payments", "irpf", "ss", "other"},
        "severance": {"monthly", "salaryDays", "vacationDays", "extraPay", "other", "includeCompensation", "compensation", "deductions"},
        "marketing-roas-cac": {"spend", "revenue", "customers", "grossMargin", "otherCosts"},
        "customer-profitability": {"revenue", "customers", "directCosts", "acquisition", "otherCosts"},
        "vat-calculator": {"direction", "amount", "ratePreset", "customRate"},
        "percentage-calculator": {"mode", "a", "b"},
        "date-difference": {"start", "end", "inclusive", "holidays"},
        "unit-converter": {"dimension", "value", "from", "to"},
    }
    for tool_id, names in expected_fields.items():
        tool = next(t for t in TOOLS if t["id"] == tool_id)
        soup = BeautifulSoup((PUBLIC / tool["path"].strip("/") / "index.html").read_text(encoding="utf-8"), "html.parser")
        found = {el.get("name") for el in soup.select("form input[name], form select[name], form textarea[name]")}
        assert names <= found, (tool_id, names - found)


def test_result_actions_and_quality_signals_present():
    report_categories = {"Redes sociales", "Finanzas", "Negocios", "Empleo"}
    for tool in TOOLS:
        soup = BeautifulSoup((PUBLIC / tool["path"].strip("/") / "index.html").read_text(encoding="utf-8"), "html.parser")
        assert soup.select_one(".js-copy-result")
        if tool["category"] in report_categories:
            assert soup.select_one(".js-download-pdf"), tool["id"]
            assert soup.select_one(".js-download-csv"), tool["id"]
            assert soup.select_one(".js-copy-client"), tool["id"]
            assert soup.select_one(".js-save-scenario"), tool["id"]
            assert soup.select_one(".js-load-scenario"), tool["id"]
            assert soup.select_one(".js-share-result"), tool["id"]
            assert "jspdf" in str(soup).lower(), tool["id"]
        else:
            assert soup.select_one(".js-print-result"), tool["id"]
        assert soup.select_one(".editorial-note")
        assert soup.select_one(".hero-outcome-card")
        assert not soup.select_one(".benefit-ribbon")
        assert "Última revisión" in soup.get_text(" ", strip=True)


def test_every_tool_has_persuasive_unique_copy_fields():
    hooks=set()
    benefits=set()
    for tool in TOOLS:
        assert 25 <= len(tool.get("hook", "")) <= 120, tool["id"]
        assert 25 <= len(tool.get("benefit_heading", "")) <= 100, tool["id"]
        assert len(tool.get("benefit_copy", "")) >= 70, tool["id"]
        assert tool["hook"] not in hooks, tool["id"]
        assert tool["benefit_heading"] not in benefits, tool["id"]
        hooks.add(tool["hook"])
        benefits.add(tool["benefit_heading"])


def test_homepage_uses_real_task_first_value_proposition():
    soup=BeautifulSoup((PUBLIC / "index.html").read_text(encoding="utf-8"), "html.parser")
    text=soup.get_text(" ", strip=True)
    assert "Herramientas online gratuitas para calcular, convertir y crear" in text
    assert soup.select_one(".home-search")
    assert soup.select_one(".home-quick-panel")
    assert len(soup.select("[data-home-quick]")) >= 5
    assert "1.248 €" not in text
    assert "archivos guardados" not in text
    assert "Resultados que puedes reutilizar" in text


def test_september_data_led_routes_and_interpretation():
    routes={
        "/es/youtube/monetizacion/calculadora-cpm-youtube/",
        "/es/tiktok/monetizacion/calculadora-rpm-tiktok/",
    }
    all_routes={t["path"] for t in TOOLS}
    assert routes <= all_routes
    for route in routes:
        assert (PUBLIC / route.strip("/") / "index.html").exists()
    for tool_id in ["instagram-growth","youtube-rpm-revenue","youtube-income","youtube-shorts-income","tiktok-income","youtube-cpm","tiktok-rpm"]:
        tool=next(t for t in TOOLS if t["id"]==tool_id)
        soup=BeautifulSoup((PUBLIC / tool["path"].strip("/") / "index.html").read_text(encoding="utf-8"),"html.parser")
        assert soup.select_one(".interpretation-card"), tool_id
        assert len(soup.select(".interpretation-item")) >= 3, tool_id

def test_mobile_first_and_measurement_hooks_present():
    css=(PUBLIC / "assets/styles.css").read_text(encoding="utf-8")
    js=(PUBLIC / "assets/site.js").read_text(encoding="utf-8")
    assert "calculator .form-actions{position:sticky" in css
    assert "time_to_result_ms" in js
    assert "result_view" in js
    assert "home_search_submit" in js
    assert "scroll_depth" in js


def test_september_complete_routes_exist():
    routes={
        "/es/negocios/marketing/calculadora-roas-cac/",
        "/es/negocios/clientes/calculadora-beneficio-por-cliente/",
        "/es/negocios/fiscalidad/calculadora-iva/",
        "/es/productividad/calculos-rapidos/calculadora-porcentajes/",
        "/es/productividad/calculos-rapidos/dias-entre-fechas/",
        "/es/productividad/calculos-rapidos/conversor-unidades/",
    }
    assert routes <= {t["path"] for t in TOOLS}
    for route in routes:
        assert (PUBLIC / route.strip("/") / "index.html").exists()


def test_editorial_guides_exist_and_are_substantial():
    assert len(GUIDES) >= 12
    assert (PUBLIC / "es" / "guias" / "index.html").exists()
    for guide in GUIDES:
        path=PUBLIC / guide["path"].strip("/") / "index.html"
        assert path.exists(), guide["id"]
        soup=BeautifulSoup(path.read_text(encoding="utf-8"),"html.parser")
        text=" ".join(soup.get_text(" ",strip=True).split())
        assert len(text) > 1800, (guide["id"],len(text))
        ld=" ".join(x.get_text(" ",strip=True) for x in soup.select('script[type="application/ld+json"]'))
        assert 'Article' in ld, guide["id"]
        assert len(soup.select('.guide-section')) >= 4, guide["id"]
        assert soup.select('.tool-card'), guide["id"]


def test_homepage_has_guides_and_local_retention_area():
    soup=BeautifulSoup((PUBLIC / "index.html").read_text(encoding="utf-8"),"html.parser")
    assert soup.select_one('[data-recent-section]')
    assert soup.select_one('[data-recent-tools]')
    assert len(soup.select('.guide-card')) >= 4
    assert soup.select_one('a[href="/es/guias/"]')


def test_retention_and_measurement_javascript_present():
    js=(PUBLIC / "assets/site.js").read_text(encoding="utf-8")
    for token in [
        "clicivo:favorites:v1", "clicivo:recent:v1", "clicivo:scenario:v1:",
        "result_csv_download", "scenario_save", "scenario_load", "result_share",
        "favorite_tool", "guide_click", "web_vitals"
    ]:
        assert token in js
    for tool_id in ["marketing-roas-cac","customer-profitability","vat-calculator","percentage-calculator","date-difference","unit-converter"]:
        assert f"case '{tool_id}'" in js


def test_affiliate_pilot_is_disclosed_and_limited_to_instagram_analytics():
    affiliate_tools = set()
    for tool in TOOLS:
        page = BeautifulSoup((PUBLIC / tool["path"].strip("/") / "index.html").read_text(encoding="utf-8"), "html.parser")
        affiliate = page.select_one("aside.affiliate-card")
        if affiliate:
            affiliate_tools.add(tool["id"])
            link = affiliate.select_one('a[data-affiliate="metricool"]')
            assert link["href"] == "https://i.mtr.cool/clicivo"
            assert "sponsored" in link["rel"] and "noopener" in link["rel"]
            assert "puede recibir una comisión" in affiliate.get_text(" ", strip=True)
    assert affiliate_tools == {"instagram-growth", "instagram-engagement-followers"}


def test_homepage_exact_five_priority_quick_links_and_no_fake_dashboard():
    soup=BeautifulSoup((PUBLIC / "index.html").read_text(encoding="utf-8"),"html.parser")
    text=soup.get_text(" ",strip=True)
    assert "Herramientas online gratuitas para calcular, convertir y crear" in text
    links={x.get("data-home-quick"):x.get("href") for x in soup.select("[data-home-quick]")}
    assert len(links)==5
    assert set(links)=={"instagram-growth","youtube-income","severance","image-resize","pdf-organize"}
    assert "1.248 €" not in text and "0 archivos guardados" not in text


def test_priority_titles_and_canonical_urls():
    expected={
        "instagram-growth":"Calculadora de crecimiento de seguidores de Instagram | Proyección gratis",
        "youtube-rpm-revenue":"Calculadora RPM YouTube y comparador de ingresos",
        "youtube-shorts-income":"YouTube Shorts: cuánto paga por visitas | Calculadora",
        "youtube-income":"Cuánto paga YouTube por visitas | Calculadora de ingresos",
        "youtube-watch-hours":"Calculadora de horas de YouTube y meta de 4.000 horas",
    }
    for tool_id,title_fragment in expected.items():
        tool=next(t for t in TOOLS if t["id"]==tool_id)
        soup=BeautifulSoup((PUBLIC / tool["path"].strip("/") / "index.html").read_text(encoding="utf-8"),"html.parser")
        assert title_fragment in soup.title.get_text(" ",strip=True)
        assert soup.select_one("h1")
        assert soup.select_one('link[rel="canonical"]')["href"]=="https://clicivo.com"+tool["path"]


def test_priority_product_upgrades_are_real_functions_not_only_copy():
    js=(PUBLIC / "assets/site.js").read_text(encoding="utf-8")
    advanced=(PUBLIC / "assets/advanced-tools.js").read_text(encoding="utf-8")
    assert "Tabla completa de amortización" in js
    assert "Sensibilidad de la cotización" in js
    assert "Escenarios de precio por margen" in js
    assert "Ritmo mensual orientativo" in js
    assert "image-compare" in advanced
    for tool_id in ["image-resize","image-compress","severance","employer-cost","mortgage","personal-loan","vacation-days","profit-margin"]:
        tool=next(t for t in TOOLS if t["id"]==tool_id)
        assert len(tool.get("interpretation",[]))>=3, tool_id


def test_integrated_suites_exist_and_are_functional_products():
    routes=["/es/suites/","/es/suites/creadores/","/es/suites/laboral-espana/","/es/suites/pdf-imagenes/"]
    for route in routes:
        assert (PUBLIC / route.strip("/") / "index.html").exists(),route
    creators=BeautifulSoup((PUBLIC/"es/suites/creadores/index.html").read_text(encoding="utf-8"),"html.parser")
    labor=BeautifulSoup((PUBLIC/"es/suites/laboral-espana/index.html").read_text(encoding="utf-8"),"html.parser")
    files=BeautifulSoup((PUBLIC/"es/suites/pdf-imagenes/index.html").read_text(encoding="utf-8"),"html.parser")
    assert creators.select_one('[data-suite-form]') and creators.select_one('[name="ytViews"]') and creators.select_one('[name="ttViews"]') and creators.select_one('[name="igInitial"]')
    assert labor.select_one('[name="gross"]') and labor.select_one('[name="annualVacation"]') and labor.select_one('[name="terminationType"]')
    assert files.select_one('[name="pdfFile"]') and files.select_one('[name="imageFiles"]') and len(files.select('[data-pdf-action]'))>=3 and len(files.select('[data-image-action]'))>=3
    suite_js=(PUBLIC/"assets/suites.js").read_text(encoding="utf-8")
    for token in ["suite_start","suite_complete","suite_pdf_download","pdfExtract","imageProcess"]:
        assert token in suite_js


def test_shorts_guide_and_editorial_transparency_present():
    assert any(g["id"]=="ingresos-youtube-shorts" for g in GUIDES)
    guide=PUBLIC/"es/guias/ingresos-youtube-shorts/index.html"
    assert guide.exists()
    for tool in TOOLS:
        soup=BeautifulSoup((PUBLIC/tool["path"].strip("/")/"index.html").read_text(encoding="utf-8"),"html.parser")
        assert soup.select_one('.source-list + p a[href="/metodologia/"]'), tool["id"]


def test_mobile_390_430_css_and_horizontal_table_protection():
    css=(PUBLIC/"assets/styles.css").read_text(encoding="utf-8")
    assert "@media(max-width:430px)" in css
    assert "@media(max-width:390px)" in css
    assert ".data-table{min-width:" in css
    assert ".suite-workspace{grid-template-columns:1fr}" in css


def test_unit_converter_has_distinct_intent_and_dynamic_units():
    tool=next(t for t in TOOLS if t["id"]=="unit-converter")
    assert tool["path"]=="/es/productividad/calculos-rapidos/conversor-unidades/"
    js=(PUBLIC/"assets/site.js").read_text(encoding="utf-8")
    assert "case 'unit-converter'" in js
    assert "UNIT_GROUPS" in js
    assert "js-swap-units" in (PUBLIC/tool["path"].strip("/")/"index.html").read_text(encoding="utf-8")


def test_recovery_thin_collections_are_not_search_inventory():
    # One-tool subcategories redirect to the useful tool; two-tool navigation pages are noindex.
    for path in HTML_FILES:
        route=route_for_file(path)
        soup=BeautifulSoup(path.read_text(encoding="utf-8"),"html.parser")
        if route in {"/es/empleo/vacaciones/","/es/empleo/salarios/","/es/imagenes/redimensionar/"}:
            robots=soup.select_one('meta[name="robots"]')
            assert robots and "noindex" in robots.get("content","")
    tree=ET.parse(PUBLIC/"sitemap.xml")
    ns={"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs={node.text for node in tree.findall("s:url/s:loc",ns)}
    assert "https://clicivo.com/es/empleo/vacaciones/" not in locs
    assert "https://clicivo.com/es/imagenes/redimensionar/" not in locs


def test_advertising_runtime_stays_off_during_site_review():
    for path in HTML_FILES:
        text=path.read_text(encoding="utf-8")
        assert "adsbygoogle.js" not in text, path
        assert "mensaje europeo de google" not in text.lower(), path
        assert "cuando esté publicado" not in text.lower(), path


def test_sitemap_uses_route_specific_lastmod():
    text=(PUBLIC/"sitemap.xml").read_text(encoding="utf-8")
    assert "<changefreq>" not in text and "<priority>" not in text
    assert "<loc>https://clicivo.com/metodologia/</loc><lastmod>2026-09-13</lastmod>" in text
    assert "<loc>https://clicivo.com/cookies/</loc><lastmod>2026-12-05</lastmod>" in text


def test_recovery_removes_repeated_tool_boilerplate():
    for tool in TOOLS:
        text=(PUBLIC/tool["path"].strip("/")/"index.html").read_text(encoding="utf-8")
        assert "Responsabilidad editorial de esta herramienta" not in text
        assert "benefit-ribbon" not in text
        assert "política de correcciones de Clicivo" in text


def test_november_home_catalog_visible_before_secondary_content():
    soup=BeautifulSoup((PUBLIC/'index.html').read_text(encoding='utf-8'), 'html.parser')
    sections=soup.select('main > section')
    catalog=next(i for i,sec in enumerate(sections) if sec.get('id')=='herramientas')
    suite=next(i for i,sec in enumerate(sections) if 'suite-home-section' in sec.get('class',[]))
    assert catalog == 1
    assert catalog < suite
    assert len(soup.select('.catalog-first [data-tool-card]')) == 50
    assert soup.select_one('[data-expand-catalog]')
    assert soup.select_one('[data-catalog-count][aria-live="polite"]')
    assert soup.select_one('[data-clear-search]')


def test_november_quality_changes_without_index_loss():
    assert len(TOOLS) == 50
    for tool_id in ('instagram-growth','instagram-engagement-followers','instagram-fonts','youtube-rpm-revenue','youtube-shorts-income','youtube-income'):
        tool=next(x for x in TOOLS if x['id']==tool_id)
        soup=BeautifulSoup((PUBLIC/tool['path'].strip('/')/'index.html').read_text(encoding='utf-8'), 'html.parser')
        assert len(soup.select('.case-study')) == 2
        assert tool['reviewed'] >= '2026-11-06'
        assert soup.select_one('link[rel="canonical"]')['href'] == 'https://clicivo.com' + tool['path']
    sitemap=(PUBLIC/'sitemap.xml').read_text(encoding='utf-8')
    assert sitemap.count('<url>') == 92
    assert '<lastmod>2026-12-05</lastmod>' in sitemap
    assert '<lastmod>2026-09-13</lastmod>' in sitemap


def test_november_catalog_search_and_cache_busting():
    js=(PUBLIC/'assets/site.js').read_text(encoding='utf-8')
    html=(PUBLIC/'index.html').read_text(encoding='utf-8')
    assert 'input[name="q"]' in js
    assert "every(token => searchable.includes(token))" in js
    assert "card.hidden = !show" in js
    assert 'href="/assets/styles.css?v=2026.12.05-diseno"' in html
    assert 'src="/assets/site.js?v=2026.12.05-diseno"' in html


def test_legal_data_and_local_font_are_published():
    settings = json.loads((ROOT / "config/site.json").read_text(encoding="utf-8"))
    notice = BeautifulSoup((PUBLIC / "aviso-legal/index.html").read_text(encoding="utf-8"), "html.parser")
    values = [field.get_text(strip=True) for field in notice.select(".operator-details dd")]
    assert values == [settings[key] for key in ("operator_name", "operator_trade_name", "operator_tax_id", "operator_address", "contact_email")]
    home = (PUBLIC / "index.html").read_text(encoding="utf-8")
    assert settings["operator_tax_id"] not in home
    assert settings["operator_name"] not in home
    privacy = BeautifulSoup((PUBLIC / "privacidad/index.html").read_text(encoding="utf-8"), "html.parser")
    assert settings["operator_name"] in privacy.get_text(" ", strip=True)
    assert settings["operator_trade_name"] in privacy.get_text(" ", strip=True)
    assert privacy.select_one('a[href="https://policies.google.com/technologies/partner-sites?hl=es"]')
    assert (PUBLIC / "assets/manrope-latin.woff2").read_bytes().startswith(b"wOF2")
    assert (PUBLIC / "assets/manrope-OFL.txt").is_file()


def test_curated_collections_offer_distinct_examples_and_link_to_their_tools():
    collections = json.loads((ROOT / "content/collections.json").read_text(encoding="utf-8"))
    tools_by_id = {tool["id"]: tool for tool in TOOLS}
    guides_by_id = {guide["id"]: guide for guide in GUIDES}
    sitemap = (PUBLIC / "sitemap.xml").read_text(encoding="utf-8")
    site_date = json.loads((ROOT / "config/site.json").read_text(encoding="utf-8"))["site_review_date"]
    examples = set()
    assert len(collections) == 9
    for route, editorial in collections.items():
        page = BeautifulSoup((PUBLIC / route.strip("/") / "index.html").read_text(encoding="utf-8"), "html.parser")
        overview = page.select_one(".collection-guide")
        assert page.select_one('link[rel="canonical"]')["href"] == "https://clicivo.com" + route
        assert page.select_one('meta[name="robots"]')["content"].startswith("index,follow")
        reviewed = editorial.get("reviewed", site_date)
        assert f"<loc>https://clicivo.com{route}</loc><lastmod>{reviewed}</lastmod>" in sitemap
        assert overview.select_one("h2").get_text(strip=True) == editorial["heading"]
        links = overview.select(".collection-choice a[data-related-tool]")
        assert len(links) == len(editorial["choices"])
        for choice, link in zip(editorial["choices"], links, strict=True):
            tool = tools_by_id[choice["tool"]]
            assert link["href"] == tool["path"]
            assert tool["path"].startswith(route)
        if "guide" in editorial:
            assert overview.select_one("a[data-guide-click]")["href"] == guides_by_id[editorial["guide"]]["path"]
        if "catalog" in editorial:
            assert [card["data-tool-card"] for card in page.select('#tool-grid [data-tool-card]')] == editorial["catalog"]
            assert overview.select_one(f'a[href="{editorial["related_collection"]}"]')
        example = overview.select_one(".collection-example p").get_text(strip=True)
        assert example == editorial["example"]
        assert example not in examples
        examples.add(example)


def test_instagram_growth_keeps_the_calculator_and_adds_a_separate_history_form():
    tool = next(item for item in TOOLS if item["id"] == "instagram-growth")
    page = BeautifulSoup((PUBLIC / tool["path"].strip("/") / "index.html").read_text(encoding="utf-8"), "html.parser")
    assert page.select_one('.tool-form[data-tool="instagram-growth"]')
    assert page.select_one('#historial form[data-growth-history] textarea[aria-describedby="growth-history-format"]')
    assert page.select_one("#historial [data-growth-export]")
    assert page.select_one('a[href="#historial"]')
    assert page.select_one('link[rel="canonical"]')["href"] == "https://clicivo.com" + tool["path"]


def test_youtube_rpm_keeps_the_calculator_and_adds_period_comparison():
    path = PUBLIC / "es/youtube/monetizacion/calcular-rpm-youtube/index.html"
    page = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    assert page.select_one('.tool-form[data-tool="youtube-rpm-revenue"]')
    form = page.select_one("#comparar-periodos form[data-youtube-comparison]")
    assert {control["name"] for control in form.select("input, select")} == {
        "baseViews", "baseRevenue", "currentViews", "currentRevenue", "currency",
    }
    assert form.select_one("[data-comparison-export]")
    assert page.select_one('a[href="#comparar-periodos"]')


def test_pdf_split_does_not_preselect_invalid_pages_for_short_documents():
    path = PUBLIC / "es/pdf/unir-dividir/dividir-pdf/index.html"
    page = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    form = page.select_one('.tool-form[data-tool="pdf-split"]')
    assert form.select_one('[name="ranges"]')["value"] == ""
    assert form.select_one('[data-pdf-example][type="button"]')
    assert form.select_one('[data-pdf-file-status][role="status"]')


def test_every_tool_has_a_distinct_practical_check():
    checks = set()
    for tool in TOOLS:
        page = BeautifulSoup((PUBLIC / tool["path"].strip("/") / "index.html").read_text(encoding="utf-8"), "html.parser")
        rendered = page.select_one("[data-usage-tip]").get_text(strip=True)
        assert rendered == tool["usage_tip"]
        assert rendered not in checks
        assert "Clicivo permite guardar el escenario en este navegador" not in page.get_text()
        checks.add(rendered)


def test_youtube_view_presets_and_existing_canonical_urls():
    for tool in (tool for tool in TOOLS if tool.get("view_presets")):
        page = BeautifulSoup((PUBLIC / tool["path"].strip("/") / "index.html").read_text(encoding="utf-8"), "html.parser")
        assert page.select_one('link[rel="canonical"]')["href"] == "https://clicivo.com" + tool["path"]
        assert page.select_one("[data-view-presets]").has_attr("hidden")
        assert [int(button["data-view-preset"]) for button in page.select("[data-view-preset]")] == tool["view_presets"]
        assert page.select_one('input[name="views"]')
        assert page.select_one('meta[name="robots"]')["content"].startswith("index,follow")

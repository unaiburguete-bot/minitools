# Clicivo

Calculadoras para creadores (Instagram, YouTube y TikTok), nómina en España, finanzas y negocio. Sitio estático en https://clicivo.com.

## Versión

`2026.12.28-euros`

## Contenido

- 50 calculadoras y utilidades. 30 aparecen en Google; las otras 20 (PDF, imágenes, texto y conversores) funcionan con `noindex`.
- 18 guías, 14 en Google.
- 61 páginas en el sitemap. No se ha perdido ninguna dirección: `tests/urls_publicadas.txt` guarda las que estaban publicadas y una prueba comprueba que siguen respondiendo.
- Las subcarpetas sin contenido propio (`/es/instagram/analitica/`, `/es/suites/`…) llevan a su sección.

## Cómo está montado

- `content/tools.json`, `guides.json` y `collections.json`: textos de calculadoras, guías y secciones.
- `content/tablas.json`: tablas de las páginas. No se edita a mano; sale de `scripts/generar_tablas.js`.
- `content/tarifas.json`: lo que se estima que pagan YouTube y TikTok, en dólares como lo dan las fuentes, y el cambio a euros. En los textos, una cifra que depende de la moneda se escribe `{140 €|150 US$}`. La página llega en euros, y `site.js` enseña los dólares a quien entra desde América con el navegador en español o los pide en el pie.
- `content/resultados.json`: primer resultado de cada calculadora, para que la página llegue completa y no salte al cargar. Sale de `scripts/generar_resultados.js`.
- `src/build.py`: genera `public/`. Los campos de los formularios están en `src/formularios.py` y las páginas legales en `src/paginas_fijas.py`.
- `src/dibujos.py`: qué dibujo y qué etiqueta corta lleva cada calculadora y cada guía.
- `src/assets/site.js`: calculadoras, gráfica, rueda de la portada e historial de seguidores. `nomina.js`: motor de nómina de 2027. `suites.js`: panel laboral. `advanced-tools.js`: PDF, imágenes y texto.
- `src/assets/styles.css`: diseño. Cada sección tiene su color (`.s-instagram`, `.s-youtube`…) y todas comparten piezas: franja con dibujo, tarjeta de calculadora, cuadros, temas plegados y portadas de guía. Letra Manrope, con licencia abierta.
- `config/site.json`: datos del sitio. Si se rellenan `author_name` y `author_bio`, las páginas muestran quién las firma.

## Logotipo y dibujos

El logotipo es `src/assets/logo-mark.svg` con el nombre en Manrope al lado. No se redibuja ni se cambia de color; una prueba lo comprueba. La rueda de la portada es ese mismo trazo en 3D.

Los dibujos de `src/assets/3d/` se modelan con Blender desde Python. Para añadir uno, escribe su función `i_nombre` en `scripts/dibujos/iconos.py` y apúntalo en `src/dibujos.py`:

```bash
pip install bpy==4.2.0 fonttools brotli skia-pathops scikit-image pillow   # con Python 3.11
python scripts/dibujos/iconos.py 480 64 nombre
python scripts/dibujos/a_web.py src/assets/3d
```

Si algo se puede decir con una cifra, un dibujo o una tabla, mejor que con un párrafo: la portada no pasa de 260 palabras y cada cuadro lleva como mucho 14. También lo comprueba una prueba.

## Cifras que hay que revisar

| Dato | Dónde se cambia | Fuente |
| --- | --- | --- |
| RPM de YouTube por país, de Shorts y de TikTok, en dólares | `content/tarifas.json` | Dynamoi, RevenueLab y Lenostube; guías del sector (no oficiales) |
| Cambio del euro | `cambio` en `content/tarifas.json` | Banco Central Europeo. Si cambia, una prueba avisa de los textos que ya no cuadran |
| Requisitos de YouTube | `yt-requisitos` en `scripts/generar_tablas.js` y guía de requisitos | Ayuda de YouTube |
| Países de TikTok | `tiktok-income` en `content/tools.json` | Ayuda de TikTok |
| Media de engagement (0,45 %) | `ig-medias` y `instagram-engagement-followers` en `site.js` | Socialinsider |
| Nómina, IRPF y cotización | principio de `src/assets/nomina.js` | Agencia Tributaria, BOE y diputaciones |

Pendiente a 28 de diciembre de 2026: la orden de cotización de 2027 (se usa el texto en audiencia pública) y la tabla foral de 2027 (se usa la de 2026).

## Construcción y pruebas

```bash
pip install -r requirements.txt
node scripts/generar_tablas.js
python src/build.py
node scripts/generar_resultados.js   # solo si cambian los formularios o las cuentas
python src/build.py
pytest -q
node tests/js_smoke.js
```

`tests/js_smoke.js` incluye `tests/nomina.js`: 30 tipos de retención, los casos del formulario del Consejo General del Poder Judicial, los límites de la tabla foral y que las tablas publicadas coincidan con el motor.

Cada envío a `main` construye el sitio, pasa las pruebas y lo publica en GitHub Pages.

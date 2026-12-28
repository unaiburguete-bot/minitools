"""Textos fijos: quiénes somos, metodología y páginas legales."""

# Última revisión de las páginas que no cambian con cada publicación.
FECHAS = {"/publicidad-y-afiliacion/": "2026-12-13", "/condiciones-de-uso/": "2026-09-13", "/contacto/": "2026-09-13"}


def paginas(site, esc, fecha, cambio):
    """Devuelve (ruta, título, descripción, cuerpo) de cada página fija."""
    e = {clave: esc(valor) for clave, valor in site.items()}
    autor = ""
    if site.get("author_name"):
        autor = f"<h2>Quién lo hace</h2><p><strong>{e['author_name']}</strong></p>" + (f"<p>{e['author_bio']}</p>" if site.get("author_bio") else "")
    return [
        ("/sobre-clicivo/", "Quiénes somos", "Qué es Clicivo, qué puedes calcular aquí, de dónde salen las cifras y con qué se paga la web.", f'''<p>Clicivo es una web de calculadoras en español. Nació en julio de 2026 con una idea sencilla: que veas la cuenta, no solo el resultado.</p>
{autor}
<h2>Qué puedes calcular</h2>
<ul>
<li><strong>Instagram.</strong> La <a href="/es/instagram/analitica/crecimiento-seguidores-instagram/">evolución de tus seguidores</a>, tu <a href="/es/instagram/analitica/engagement-instagram-seguidores/">engagement</a> y si tus textos caben.</li>
<li><strong>YouTube y TikTok.</strong> Cuánto pagan <a href="/es/youtube/monetizacion/ingresos-youtube/">los vídeos largos</a>, <a href="/es/youtube/monetizacion/ingresos-youtube-shorts/">los Shorts</a> y <a href="/es/tiktok/monetizacion/calculadora-ingresos-tiktok/">TikTok</a>, y cuántas horas te faltan para cobrar.</li>
<li><strong>Nómina en España.</strong> <a href="/es/empleo/salarios/calculadora-sueldo-neto/">Sueldo neto</a>, <a href="/es/empleo/liquidacion-laboral/calculadora-finiquito/">finiquito</a>, <a href="/es/empleo/extincion-contrato/calculadora-indemnizacion-despido/">indemnización</a>, <a href="/es/empleo/vacaciones/calculadora-vacaciones/">vacaciones</a> y <a href="/es/empleo/coste-empresa/calculadora-coste-empresa-trabajador/">coste para la empresa</a>, con los datos de 2027.</li>
<li><strong>Dinero y negocio.</strong> <a href="/es/finanzas/">Hipotecas, préstamos y ahorro</a>, y <a href="/es/negocios/">precios, IVA y publicidad</a>.</li>
</ul>
<h2>De dónde salen las cifras</h2>
<p>Cuando hay una norma o una página oficial, usamos esa. Es el caso de la nómina, de los requisitos de YouTube y de los países donde paga TikTok. Cuando una plataforma no publica un dato, como lo que paga YouTube en cada país, damos un rango, decimos quién lo estima y avisamos de que no es oficial. Todo está en la <a href="/metodologia/">metodología</a>.</p>
<h2>Qué no hacemos</h2>
<p>No conectamos con tus cuentas ni te pedimos la contraseña. Tampoco damos asesoramiento laboral, fiscal o financiero: una calculadora no conoce tu contrato ni tu canal. Si te juegas mucho dinero, úsala para llegar preparado a hablar con un profesional.</p>
<h2>Con qué se paga</h2>
<p>Las calculadoras son gratis. Dos páginas de Instagram llevan un enlace de afiliación señalado. Lo explicamos en <a href="/publicidad-y-afiliacion/">cómo se financia Clicivo</a>.</p>
<h2>Quién responde</h2>
<p>Los datos del titular están en el <a href="/aviso-legal/">aviso legal</a>. Si ves un error, <a href="/contacto/">escríbenos</a> con el caso y lo revisamos.</p>'''),
        ("/metodologia/", "Cómo calculamos", "De dónde sale cada cifra de Clicivo: normas, páginas oficiales, estimaciones y los casos con los que se ha comprobado cada calculadora.", f'''<p>Aquí están las fuentes de cada calculadora, lo que es oficial y lo que es una estimación. Última revisión: {fecha(site['updated'])}.</p>
<h2>Lo que paga YouTube</h2>
<p>La cuenta es <strong>visitas ÷ 1.000 × RPM</strong>, la misma que usa <a href="https://support.google.com/youtube/answer/9314357?hl=es" rel="noopener" target="_blank">YouTube Studio</a>. El reparto con el canal, un 55 % en vídeos largos y un 45 % en Shorts, lo <a href="https://www.youtube.com/intl/ALL_es/howyoutubeworks/creator-economy/" rel="noopener" target="_blank">publica YouTube</a>.</p>
<p>El RPM de cada país no es oficial. Tomamos el valor más bajo y el más alto de tres estimaciones consultadas en diciembre de 2026: <a href="https://dynamoi.com/data/youtube-adsense-rpm" rel="noopener" target="_blank">Dynamoi</a>, <a href="https://www.revenuelab.fyi/youtube-rpm-by-country" rel="noopener" target="_blank">RevenueLab</a> y las cifras de Lenostube <a href="https://viraland.es/cuanto-paga-youtube-de-verdad-en-2026-el-rpm-real-por-nicho-y-pais-sin-humo/" rel="noopener" target="_blank">recogidas por Viraland</a>. No coinciden: en México van de 0,27 a 1,10 dólares. Por eso damos el rango completo y no una media.</p>
<p>Esas webs dan las cifras en dólares. Las pasamos a euros con el cambio de referencia del <a href="{cambio['fuente']}" rel="noopener" target="_blank">Banco Central Europeo</a> del {fecha(cambio['fecha'])}, 1 € = {str(cambio['dolares_por_euro']).replace('.', ',')} dólares, y las redondeamos a dos cifras. Si nos visitas desde América las verás en dólares, sin convertir. La moneda se cambia en cada calculadora y al final de la página.</p>
<p>Los requisitos de 2027 salen de la <a href="https://support.google.com/youtube/answer/12843009?hl=es" rel="noopener" target="_blank">ayuda de YouTube</a>.</p>
<h2>Lo que pagan TikTok e Instagram</h2>
<p>Los requisitos y la definición de visita válida de TikTok son los de su <a href="https://support.tiktok.com/es/business-and-creator/creator-rewards-program/creator-rewards-program" rel="noopener" target="_blank">Programa de Recompensas</a>. El pago por 1.000 visitas no lo publica TikTok: usamos de 0,40 a 1 dólar, el rango que repiten las guías del sector, pasado a euros con el mismo cambio.</p>
<p>El valor de los regalos de Instagram, 0,01 dólares por Estrella, está en su <a href="https://help.instagram.com/738469380549477" rel="noopener" target="_blank">centro de ayuda</a>. Las medias de engagement son de <a href="https://www.socialinsider.io/blog/instagram-engagement-stats/" rel="noopener" target="_blank">Socialinsider</a>, que mide cuentas de marcas.</p>
<h2>Retención de IRPF</h2>
<p>Se sigue el <a href="https://sede.agenciatributaria.gob.es/static_files/Sede/Programas_ayuda/Retenciones/2027/ALGORITMO_2027.pdf" rel="noopener" target="_blank">algoritmo de retenciones de 2027</a> de la Agencia Tributaria: límites sin retención, reducción por trabajo, mínimos familiares, escala, tope del 43 % y rebaja por salario mínimo. El tipo se corta a dos decimales, sin redondear.</p>
<p>La mejor prueba está en la propia ley. El Real Decreto-ley 38/2026 fija una rebaja de 1.033,58 € para que el salario mínimo no pague. Nuestra calculadora obtiene esa misma cifra antes de aplicar la rebaja: 1.033,58 €.</p>
<p>No se tienen en cuenta la discapacidad, los ascendientes a cargo, las pensiones compensatorias ni la residencia en Ceuta o Melilla.</p>
<h2>Tablas forales</h2>
<p>En Bizkaia, Gipuzkoa y Araba se usa la <a href="https://www.bizkaia.eus/es/normativa-tributaria/retenciones-de-trabajo" rel="noopener" target="_blank">tabla general de 2026</a>, la última publicada. Se cambiará cuando las diputaciones aprueben la de 2027.</p>
<h2>Seguridad Social</h2>
<p>Los tipos y la base máxima salen del <a href="https://participacion.inclusion.gob.es/participacion/downloadFile?blob=Texto+Orden+cotizacion+2027.pdf&amp;amp=&amp;norma=2026033" rel="noopener" target="_blank">texto de la orden de cotización de 2027</a>, que el 28 de diciembre de 2026 seguía pendiente de publicarse en el BOE. Si la versión final cambia alguna cifra, se corregirá aquí.</p>
<h2>Indemnización por despido</h2>
<p>Se ha comparado con el <a href="https://www.poderjudicial.es/cgpj/es/Servicios/Utilidades/Calculo-de-indemnizaciones-por-extincion-de-contrato-de-trabajo/" rel="noopener" target="_blank">formulario del Consejo General del Poder Judicial</a>. Los dos casos coinciden al céntimo.</p>
<figure class="table-figure"><figcaption>Casos comprobados con el formulario del Poder Judicial</figcaption><div class="table-scroll" tabindex="0" role="region" aria-label="Casos comprobados con el Poder Judicial"><table class="data-table" aria-label="Casos comprobados con el Poder Judicial"><thead><tr><th scope="col">Caso</th><th scope="col">Improcedente</th><th scope="col">Objetivo</th><th scope="col">Fin de contrato temporal</th></tr></thead><tbody><tr><th scope="row">Del 10-01-2023 al 27-12-2026, 24.000 € al año</th><td>8.679,45 €</td><td>5.260,27 €</td><td>3.130,22 €</td></tr><tr><th scope="row">Del 15-03-2008 al 27-12-2026, 30.000 € al año</th><td>54.945,21 €</td><td>29.589,04 € (tope)</td><td>No se aplica</td></tr></tbody></table></div></figure>
<h2>Finiquito y vacaciones</h2>
<p>El salario del último mes se reparte en treinta días. Treinta días naturales de vacaciones equivalen a una mensualidad. Las pagas extra se generan en doce meses, salvo que elijas seis. Tu convenio puede decir otra cosa.</p>
<h2>Fechas y cambios</h2>
<p>Cada página indica cuándo se revisó. Cuando cambia una norma o una plataforma cambia sus condiciones, se cambian los datos y se repiten las pruebas antes de publicar.</p>
<h2>Uso de inteligencia artificial</h2>
<p>Clicivo usa inteligencia artificial como ayuda para programar, redactar y comprobar. El titular del sitio responde de lo que se publica.</p>
<h2>Si encuentras un error</h2>
<p>Escríbenos desde la <a href="/contacto/">página de contacto</a> con la calculadora, los datos que pusiste y el resultado que esperabas.</p>'''),
        ("/condiciones-de-uso/", "Condiciones de uso", "Condiciones de uso de Clicivo: qué puedes hacer con las calculadoras y hasta dónde llegan sus resultados.", f'''<p>Estas condiciones regulan el uso de Clicivo. Última revisión: {fecha(FECHAS['/condiciones-de-uso/'])}.</p><h2>Aceptación y uso permitido</h2><p>Al utilizar el sitio aceptas emplear las herramientas de forma lícita y responsable. No debes intentar dañar, saturar, desactivar o utilizar el servicio para vulnerar derechos de terceros.</p><h2>Resultados y decisiones</h2><p>Los resultados son informativos y dependen de los datos introducidos. Clicivo no garantiza que una estimación coincida con una liquidación oficial, oferta contractual, resolución administrativa, rendimiento futuro o resultado de una plataforma externa.</p><h2>Archivos y contenido del usuario</h2><p>Cuando se indica procesamiento local, los archivos se manipulan en el navegador. El usuario es responsable de disponer de derechos y permisos sobre los documentos, imágenes y textos utilizados.</p><h2>Disponibilidad</h2><p>Las herramientas pueden cambiar, interrumpirse o dejar de ser compatibles con determinados navegadores o formatos. Clicivo puede corregir, actualizar o retirar funciones para mantener seguridad y calidad.</p><h2>Propiedad intelectual y enlaces</h2><p>No se permite copiar de forma sustancial el diseño, los textos o el código propio para explotar un servicio equivalente. Los enlaces externos se ofrecen como referencia y se rigen por las condiciones de sus titulares.</p><h2>Contacto</h2><p>Para consultas sobre estas condiciones, visita la <a href="/contacto/">página de contacto</a>.</p>'''),
        ("/publicidad-y-afiliacion/", "Cómo se financia Clicivo", "Cómo se financia Clicivo, qué enlaces de afiliación hay y por qué no cambian los resultados.", f'''<p>Las herramientas de Clicivo son gratuitas. Esta versión no muestra anuncios.</p>
<h2>Enlaces de afiliación</h2>
<p>Algunas herramientas de Instagram incluyen un enlace identificado a Metricool. Si contratas un plan desde ese enlace, Clicivo puede recibir una comisión. El proveedor es responsable de las condiciones del servicio que contrates.</p>
<h2>Independencia de los cálculos</h2>
<p>La afiliación no altera las fórmulas, los resultados ni el acceso a las herramientas. Las páginas enlazan las fuentes que sustentan el cálculo y explican cómo interpretar sus resultados.</p>
<h2>Patrocinar una guía práctica</h2>
<p>Si tu producto ayuda a creadores a analizar sus métricas o facilita el trabajo con documentos, puedes proponer el patrocinio de una guía. Identificaremos cualquier colaboración remunerada junto al contenido. El patrocinio no dará al anunciante control sobre las fórmulas ni las conclusiones de Clicivo.</p>
<p>Para plantear una colaboración, indica qué producto ofreces, a quién ayuda y qué guía te interesa. <a href="mailto:{e['contact_email']}?subject=Propuesta%20de%20patrocinio%20para%20Clicivo">Escribir a Clicivo</a>.</p>
<p>Consulta la <a href="/privacidad/">política de privacidad</a> para conocer cómo se mide el uso del sitio.</p>'''),
        ("/contacto/", "Contacto", "Escribe a Clicivo para avisar de un error de cálculo, proponer una mejora o hacer una consulta.", f'''<p>Para comunicar un error, proponer una mejora o plantear una consulta sobre Clicivo, escribe a <a href="mailto:{e['contact_email']}">{e['contact_email']}</a>.</p><h2>Qué información ayuda</h2><p>Indica la URL de la herramienta, el navegador, el dispositivo, los pasos realizados, los valores de ejemplo y el resultado esperado. No envíes documentos privados, contraseñas ni datos personales innecesarios.</p><h2>Prioridad de respuesta</h2><p>Las incidencias funcionales, problemas de accesibilidad, enlaces rotos y errores de cálculo reproducibles se revisan con prioridad.</p><h2>Privacidad</h2><p>Los mensajes se utilizan para gestionar la consulta. Consulta la <a href="/privacidad/">política de privacidad</a> para más información.</p>'''),
        ("/aviso-legal/", "Aviso legal", "Datos del titular de Clicivo y condiciones legales del sitio web.", f'''<h2>Datos del titular</h2>
<dl>
  <dt>Titular del sitio</dt><dd>{e['operator_name']}</dd>
  <dt>Nombre comercial</dt><dd>{e['operator_trade_name']}</dd>
  <dt>NIF</dt><dd>{e['operator_tax_id']}</dd>
  <dt>Domicilio</dt><dd>{e['operator_address']}</dd>
  <dt>Contacto</dt><dd><a href="mailto:{e['contact_email']}">{e['contact_email']}</a></dd>
</dl>
<h2>Objeto del sitio</h2><p>Clicivo ofrece calculadoras, conversores y herramientas informativas para resolver tareas concretas. El acceso es gratuito y, salvo que se indique lo contrario, no exige registro.</p><h2>Uso responsable y limitación de responsabilidad</h2><p>Los resultados dependen de los datos introducidos y de los supuestos visibles en cada herramienta. Las transformaciones de archivos pueden variar según navegador, formato, memoria y recursos del dispositivo. Las calculadoras financieras, laborales, fiscales o empresariales son estimaciones y no constituyen asesoramiento profesional ni una resolución oficial.</p><h2>Propiedad intelectual</h2><p>El diseño, el código, la estructura y los textos propios de Clicivo están protegidos por la normativa aplicable. Las marcas, bibliotecas y fuentes externas pertenecen a sus respectivos titulares y se identifican cuando procede.</p><h2>Enlaces externos, publicidad y afiliación</h2><p>Clicivo puede financiarse mediante publicidad y enlaces de afiliación. Los enlaces patrocinados se identifican y utilizan atributos adecuados. La existencia de una relación comercial no modifica la metodología de las herramientas.</p><h2>Comunicación de errores</h2><p>Los errores funcionales o de cálculo verificables pueden comunicarse mediante el correo de contacto. Consulta también la <a href="/metodologia/">metodología y política de correcciones</a>.</p>'''),
        ("/privacidad/", "Política de privacidad", "Qué datos trata Clicivo, qué se queda en tu navegador y cómo ejercer tus derechos.", f'''<p>Última revisión: {e['site_review_date']}.</p>
<h2>Responsable y contacto</h2>
<p>El responsable del tratamiento es {e['operator_name']}, que opera con el nombre comercial {e['operator_trade_name']}. Para consultas sobre privacidad y ejercicio de derechos, escribe a <a href="mailto:{e['contact_email']}">{e['contact_email']}</a>. Los datos del titular están en el <a href="/aviso-legal/">aviso legal</a>.</p>
<h2>Archivos y datos de las herramientas</h2>
<p>Los cálculos y las transformaciones se realizan en tu navegador. Clicivo no recibe los archivos que seleccionas ni los valores que introduces. El historial de seguidores, los datos del panel laboral, la moneda que eliges y la lista de las últimas calculadoras que has abierto se guardan solo en ese navegador. Puedes borrarlos desde la propia página o en los ajustes del navegador. El idioma y la zona horaria del navegador sirven para enseñarte tu país y tu moneda, y tampoco se envían.</p>
<h2>Alojamiento y bibliotecas de las herramientas</h2>
<p>El sitio se publica en GitHub Pages. GitHub registra la dirección IP con fines de seguridad. Algunas herramientas descargan bibliotecas desde servicios externos de distribución y la conexión comunica a esos proveedores datos técnicos como la dirección IP. Consulta la <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">política de privacidad de GitHub</a>.</p>
<h2>Google Analytics</h2>
<p>Si aceptas la analítica, Clicivo utiliza Google Analytics para medir páginas, uso de herramientas y clics. La medición excluye los textos que escribes, los nombres de archivos, los documentos y los valores usados en los cálculos. Puedes retirar tu permiso desde <a href="/cookies/">Preferencias de cookies</a>. Consulta <a href="https://policies.google.com/technologies/partner-sites?hl=es">cómo trata Google esta información</a>.</p>
<h2>Publicidad de Google</h2>
<p>Actualmente Clicivo no muestra anuncios. Si se activa Google AdSense, Google y sus proveedores publicitarios pueden almacenar o leer cookies y utilizar direcciones IP, píxeles u otros identificadores para servir y medir anuncios. En las regiones donde corresponda, podrás elegir tus preferencias publicitarias en el aviso de consentimiento. Consulta <a href="https://policies.google.com/technologies/partner-sites?hl=es">cómo utiliza Google los datos de los sitios que usan sus servicios</a>.</p>
<h2>Correo y enlaces externos</h2>
<p>Los mensajes enviados al correo de contacto se usan para atender la consulta y se conservan el tiempo necesario para responderla y cumplir las obligaciones aplicables. Al abrir un enlace de afiliación se aplican las políticas del destino.</p>
<h2>Derechos</h2>
<p>Puedes solicitar acceso, rectificación, supresión, limitación, oposición o portabilidad cuando corresponda a través del correo de contacto. También puedes presentar una reclamación ante la Agencia Española de Protección de Datos.</p>'''),
        ("/cookies/", "Política de cookies", "Qué guarda Clicivo en tu navegador, para qué sirve la analítica y cómo cambiar tu elección.", f'''<p>Última revisión: {e['site_review_date']}.</p>
<p>Clicivo usa almacenamiento local para recordar tus preferencias. Google Analytics solo se carga si aceptas la analítica.</p>
<p><button class="btn" type="button" data-cookie-settings aria-controls="cookie-preferences" hidden>Abrir preferencias de cookies</button></p>
<h2>Preferencias y herramientas</h2>
<p>Tu decisión sobre analítica se guarda en el navegador durante 180 días. El historial de seguidores que apuntas, los datos del panel laboral, la moneda que eliges y las últimas calculadoras que has abierto se guardan en el mismo navegador para que los encuentres al volver. No se envían a Clicivo.</p>
<h2>Cookies de analítica</h2>
<p>Google Analytics utiliza las cookies <code>_ga</code> y <code>_ga_*</code> para distinguir navegadores y mantener el estado de sesión. Clicivo configura una vigencia de 180 días. Puedes rechazar la analítica, retirar tu permiso o borrar los datos del sitio en el navegador.</p>
<h2>Publicidad</h2>
<p>Esta versión de Clicivo no sirve anuncios ni instala cookies publicitarias. Los sitios que abras mediante enlaces externos aplican sus propias políticas.</p>
<p>Consulta también la <a href="/privacidad/">política de privacidad</a>.</p>'''),
    ]

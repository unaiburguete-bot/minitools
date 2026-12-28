"""Dibujo 3D y etiqueta corta de cada calculadora y cada guía.

Los dibujos están en src/assets/3d/. Los que tienen versión «-g» son más grandes y claros,
para los cuadros de color intenso. scripts/dibujos/ explica cómo se hacen.
"""

# id: (dibujo, etiqueta del cuadro)
CALCULADORAS = {
    "instagram-growth": ("seguidor", "Evolución de seguidores"),
    "instagram-engagement-followers": ("corazon", "Engagement"),
    "instagram-engagement-reach": ("barras", "Engagement por alcance"),
    "instagram-fonts": ("letras", "Negrita y letras"),
    "instagram-spaces": ("espacio", "Espacios en la bio"),
    "instagram-counter": ("contador", "Contar caracteres"),
    "youtube-income": ("play", "¿Cuánto paga YouTube?"),
    "youtube-shorts-income": ("movil", "¿Y los Shorts?"),
    "youtube-watch-hours": ("reloj", "Horas para cobrar"),
    "youtube-rpm-revenue": ("monedas", "Tu RPM"),
    "youtube-views-goal": ("diana", "Visitas para una meta"),
    "youtube-cpm": ("megafono", "CPM de YouTube"),
    "tiktok-income": ("nota", "¿Cuánto paga TikTok?"),
    "tiktok-rpm": ("monedas", "RPM de TikTok"),
    "tiktok-engagement": ("bocadillo", "Engagement"),
    "net-salary": ("nomina", "Sueldo neto 2027"),
    "severance": ("maletin", "Finiquito"),
    "dismissal-compensation": ("despido", "Despido"),
    "vacation-days": ("sombrilla", "Vacaciones"),
    "employer-cost": ("calculadora", "Coste de empresa"),
    "mortgage": ("casa", "Hipoteca"),
    "mortgage-prepayment": ("llave", "Amortizar hipoteca"),
    "personal-loan": ("billete", "Préstamo"),
    "monthly-savings": ("hucha", "Ahorro mensual"),
    "compound-interest": ("planta", "Interés compuesto"),
    "index-funds": ("barras_verdes", "Fondos indexados"),
    "profit-margin": ("etiqueta", "Margen"),
    "vat-calculator": ("iva", "IVA"),
    "marketing-roas-cac": ("megafono", "ROAS y CAC"),
    "customer-profitability": ("cliente", "Beneficio por cliente"),
    "freelance-rate": ("reloj", "Tarifa por hora"),
    "break-even": ("barras_verdes", "Punto de equilibrio"),
    "pdf-merge": ("pdf", "Unir PDF"),
    "pdf-split": ("pdf", "Dividir PDF"),
    "pdf-organize": ("pdf", "Ordenar páginas"),
    "images-to-pdf": ("foto", "Imágenes a PDF"),
    "pdf-to-jpg": ("foto", "PDF a JPG"),
    "image-resize": ("foto", "Cambiar tamaño"),
    "image-compress": ("foto", "Comprimir"),
    "image-convert": ("foto", "JPG, PNG y WebP"),
    "image-crop": ("foto", "Recortar"),
    "remove-exif": ("pin", "Quitar metadatos"),
    "word-counter": ("letras", "Contar palabras"),
    "case-converter": ("letras", "Mayúsculas"),
    "text-diff": ("libro", "Comparar textos"),
    "qr-generator": ("qr", "Código QR"),
    "wifi-qr": ("qr", "QR para el wifi"),
    "percentage-calculator": ("iva", "Porcentajes"),
    "date-difference": ("calendario", "Días entre fechas"),
    "unit-converter": ("calculadora", "Unidades"),
}

# id: (dibujo, color de la sección)
GUIAS = {
    "requisitos-youtube-2027": ("reloj", "youtube"),
    "cuanto-paga-instagram": ("megafono", "instagram"),
    "rpm-cpm-youtube": ("monedas", "youtube"),
    "crecimiento-instagram": ("barras", "instagram"),
    "que-engagement-es-bueno": ("corazon", "instagram"),
    "ingresos-youtube-shorts": ("movil", "youtube"),
    "nomina-2027": ("nomina", "nomina"),
    "smi-2027": ("billete", "nomina"),
    "salario-coste-laboral": ("calculadora", "nomina"),
    "tablas-forales": ("pin", "nomina"),
    "finiquito-indemnizacion": ("maletin", "nomina"),
    "coste-trabajador": ("contrato", "nomina"),
    "calculadoras-financieras": ("llave", "dinero"),
    "rentabilidad-negocio": ("etiqueta", "dinero"),
    "metricas-tiktok": ("nota", "tiktok"),
    "texto-instagram": ("letras", "instagram"),
    "imagenes-web": ("foto", "utiles"),
    "pdf-privado": ("pdf", "utiles"),
}

# Dibujo de cada sección del menú.
SECCIONES = {
    "instagram": "seguidor", "youtube": "play", "tiktok": "nota", "empleo": "nomina", "finanzas": "casa",
    "negocios": "etiqueta", "pdf": "pdf", "imagenes": "foto", "productividad": "letras", "guias": "libro",
}

# Los que tienen versión grande para cuadros de color intenso.
GRANDES = {"seguidor", "play", "nota", "nomina"}

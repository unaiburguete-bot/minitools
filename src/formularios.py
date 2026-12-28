"""Campos de cada calculadora.

Cada campo es una tupla: tipo, nombre, etiqueta, valor inicial, mínimo, máximo, salto y ayuda.
Un valor inicial doble, (0.37, 0.4), es la misma estimación en euros y en dólares.
En los desplegables, el último elemento es la lista de opciones. «details» agrupa campos opcionales.
"""
import json
from pathlib import Path

TARIFAS = json.loads((Path(__file__).resolve().parents[1] / "content" / "tarifas.json").read_text(encoding="utf-8"))

MONEDAS = [("EUR", "Euros"), ("USD", "Dólares"), ("MXN", "Pesos MXN"), ("COP", "Pesos COP"), ("ARS", "Pesos ARS"), ("CLP", "Pesos CLP"), ("PEN", "Soles")]
# Las estimaciones solo están en estas dos: pasarlas a pesos pediría otro cambio que mantener al día.
DOS_MONEDAS = MONEDAS[:2]


def en_euros(dolares: float) -> float:
    """El mismo redondeo que scripts/generar_tablas.js: dos cifras, porque la estimación no da para más."""
    return float(f"{dolares / TARIFAS['cambio']['dolares_por_euro']:.2g}")


def pareja(dolares: float) -> tuple[float, float]:
    """Valor inicial de un campo en euros y en dólares."""
    return en_euros(dolares), dolares


# Opciones «país:RPM bajo:RPM alto», en euros y a continuación en dólares.
PAISES = [(":".join([pais, *(f"{valor:g}" for valor in (en_euros(bajo), en_euros(alto), bajo, alto))]), pais) for pais, (bajo, alto) in TARIFAS["youtube"].items()]
PAISES.append(("propio::::", "Otro país: escribo mi RPM"))

# Campos que solo se ven cuando otro tiene cierto valor.
SOLO_SI = {
    ("instagram-counter", "customLimit"): "preset=custom",
    ("youtube-watch-hours", "customTarget"): "target=custom",
    ("employer-cost", "customActivity"): "activity=custom",
    ("vat-calculator", "customRate"): "ratePreset=custom",
    ("net-salary", "manualRate"): "territory=manual",
}

FORM_SCHEMAS = {
    "instagram-growth": [
        ("number", "initial", "Seguidores que tenías", 8000, 1, None, 1, ""),
        ("number", "final", "Seguidores que tienes", 8640, 0, None, 1, ""),
        ("number", "days", "Días que han pasado", 30, 1, 3650, 1, ""),
        ("number", "target", "Tu meta", 10000, 0, None, 1, ""),
    ],
    "instagram-engagement-followers": [
        ("number", "followers", "Seguidores", 10000, 1, None, 1, ""),
        ("number", "likes", "Me gusta", 120, 0, None, 1, "Media por publicación."),
        ("number", "comments", "Comentarios", 8, 0, None, 1, ""),
        ("number", "saves", "Guardados", 10, 0, None, 1, ""),
        ("number", "shares", "Compartidos", 12, 0, None, 1, ""),
        ("details", "mas", "Calcularlo también por alcance", [
            ("number", "reach", "Personas que la vieron", 0, 0, None, 1, "Es el alcance medio. Está en las estadísticas de cada publicación."),
        ], None, None, None, ""),
    ],
    "instagram-engagement-reach": [
        ("number", "reach", "Personas que la vieron", 3000, 1, None, 1, "Es el alcance de la publicación."),
        ("number", "likes", "Me gusta", 120, 0, None, 1, ""),
        ("number", "comments", "Comentarios", 8, 0, None, 1, ""),
        ("number", "saves", "Guardados", 10, 0, None, 1, ""),
        ("number", "shares", "Compartidos", 12, 0, None, 1, ""),
    ],
    "instagram-fonts": [("textarea", "text", "Tu texto", "Nueva colección de otoño", None, None, None, "")],
    "instagram-spaces": [("textarea", "text", "Tu texto", "Panadería de barrio\n\nPan de masa madre cada mañana\n\nPedidos por mensaje", None, None, None, "Deja una línea vacía entre párrafos.")],
    "instagram-counter": [
        ("select", "preset", "Dónde lo vas a poner", "150", None, None, None, [("150", "Biografía"), ("2200", "Pie de foto o de Reel"), ("64", "Nombre"), ("30", "Nombre de usuario"), ("custom", "Otro límite")]),
        ("number", "customLimit", "Límite", 500, 1, 100000, 1, ""),
        ("textarea", "text", "Tu texto", "Panadería de barrio en Bilbao. Pan de masa madre cada mañana. Pedidos por mensaje.", None, None, None, ""),
    ],
    "tiktok-engagement": [
        ("select", "basis", "Calcular sobre", "views", None, None, None, [("views", "Visitas"), ("followers", "Seguidores")]),
        ("number", "base", "Visitas o seguidores", 100000, 1, None, 1, ""),
        ("number", "likes", "Me gusta", 3200, 0, None, 1, ""),
        ("number", "comments", "Comentarios", 150, 0, None, 1, ""),
        ("number", "shares", "Compartidos", 350, 0, None, 1, ""),
        ("number", "saves", "Guardados", 300, 0, None, 1, ""),
    ],
    "tiktok-income": [
        ("select", "country", "Dónde vives", "mexico", None, None, None, [("mexico", "México"), ("espana", "España"), ("latam", "Argentina, Chile, Colombia, Perú u otro de América Latina"), ("eeuu", "Estados Unidos"), ("otro-pais", "Alemania, Brasil, Corea del Sur, Francia, Japón o Reino Unido")]),
        ("number", "views", "Visitas válidas", 100000, 0, None, 1, "Las que cuenta el panel del programa, no el total."),
        ("details", "mas", "Cambiar el RPM, la moneda o la meta", [
            ("number", "rpmLow", "RPM bajo", pareja(TARIFAS["tiktok"][0]), 0, 1000, 0.01, ""),
            ("number", "rpmHigh", "RPM alto", pareja(TARIFAS["tiktok"][2]), 0, 1000, 0.01, ""),
            ("select", "currency", "Moneda", "EUR", None, None, None, DOS_MONEDAS),
            ("number", "targetIncome", "Quiero ganar", 100, 0, None, 0.01, ""),
        ], None, None, None, ""),
    ],
    "tiktok-rpm": [
        ("number", "rewards", "Recompensa que has cobrado", 250, 0, None, 0.01, ""),
        ("select", "currency", "Moneda", "EUR", None, None, None, MONEDAS),
        ("number", "qualifiedViews", "Visitas válidas", 500000, 1, None, 1, "Del mismo periodo."),
        ("number", "targetViews", "Visitas que quieres probar", 1000000, 0, None, 1, ""),
    ],
    "youtube-rpm-revenue": [
        ("number", "revenue", "Lo que has ganado", 425, 0, None, 0.01, ""),
        ("select", "currency", "Moneda", "EUR", None, None, None, MONEDAS),
        ("number", "views", "Visitas", 100000, 1, None, 1, "Del mismo periodo que los ingresos."),
        ("details", "mas", "Probar una meta", [
            ("number", "targetViews", "Visitas que quieres probar", 250000, 0, None, 1, ""),
            ("number", "targetIncome", "Dinero que quieres ganar", 1000, 0, None, 0.01, ""),
        ], None, None, None, ""),
    ],
    "youtube-cpm": [
        ("number", "cost", "Lo que pagaron los anunciantes", 30, 0, None, 0.01, ""),
        ("select", "currency", "Moneda", "EUR", None, None, None, MONEDAS),
        ("number", "adImpressions", "Anuncios mostrados", 6000, 1, None, 1, "En YouTube Studio se llaman impresiones de anuncios."),
        ("number", "monetizedPlaybacks", "Reproducciones con anuncios", 4500, 1, None, 1, ""),
        ("number", "targetImpressions", "Anuncios que quieres probar", 100000, 0, None, 1, ""),
    ],
    "youtube-watch-hours": [
        ("select", "target", "Horas que necesitas", "8000", None, None, None, [("8000", "8.000 (desde febrero de 2027)"), ("4000", "4.000 (hasta el 31 de enero)"), ("3000", "3.000 (nivel sin anuncios)"), ("custom", "Otra cifra")]),
        ("number", "customTarget", "Tu cifra", 8000, 1, 10000000, 1, ""),
        ("number", "currentHours", "Horas que ya tienes", 1500, 0, None, 0.01, "Las ves en YouTube Studio, en Ingresos."),
        ("number", "views", "Visitas que esperas", 10000, 0, None, 1, "Solo de vídeos largos."),
        ("number", "duration", "Minutos que dura el vídeo", 8, 0.01, 1440, 0.01, ""),
        ("number", "retention", "Parte que se ve (%)", 50, 0, 100, 0.1, "Porcentaje medio visto."),
    ],
    "youtube-shorts-income": [
        ("number", "views", "Visitas de tus Shorts", 1000000, 0, None, 1, "Las interesadas de YouTube Studio, si las tienes."),
        ("details", "mas", "Cambiar el RPM, la moneda o la meta", [
            ("number", "rpmLow", "RPM bajo", pareja(TARIFAS["shorts"][0]), 0, 1000, 0.001, ""),
            ("number", "rpmHigh", "RPM alto", pareja(TARIFAS["shorts"][2]), 0, 1000, 0.001, ""),
            ("select", "currency", "Moneda", "EUR", None, None, None, DOS_MONEDAS),
            ("number", "targetIncome", "Quiero ganar", 100, 0, None, 0.01, ""),
        ], None, None, None, ""),
    ],
    "youtube-income": [
        ("select", "country", "Dónde está tu público", PAISES[1][0], None, None, None, PAISES),
        ("number", "views", "Visitas", 100000, 0, None, 1, ""),
        ("details", "mas", "Escribir mi RPM, la moneda o una meta", [
            ("number", "rpmLow", "RPM bajo", en_euros(TARIFAS["youtube"]["España"][0]), 0, 1000, 0.01, ""),
            ("number", "rpmHigh", "RPM alto", en_euros(TARIFAS["youtube"]["España"][1]), 0, 1000, 0.01, "Si ya sabes tu RPM, escríbelo en los dos."),
            ("select", "currency", "Moneda", "EUR", None, None, None, DOS_MONEDAS),
            ("number", "targetIncome", "Quiero ganar", 1000, 0, None, 0.01, ""),
        ], None, None, None, ""),
    ],
    "youtube-views-goal": [
        ("number", "targetIncome", "Quiero ganar", 1000, 0, None, 0.01, ""),
        ("select", "currency", "Moneda", "EUR", None, None, None, MONEDAS),
        ("number", "rpm", "Tu RPM", 2, 0.01, 1000, 0.01, "Lo que ganas por cada 1.000 visitas."),
        ("number", "days", "En cuántos días", 30, 1, 3650, 1, ""),
    ],
    "compound-interest": [
        ("number", "initial", "Capital inicial (€)", 10000, 0, None, 0.01, "Ahorro ya disponible."),
        ("number", "monthly", "Aportación mensual (€)", 200, 0, None, 0.01, "Aportación periódica."),
        ("select", "timing", "Momento de la aportación", "end", None, None, None, [("end", "Final de cada mes"), ("beginning", "Inicio de cada mes")]),
        ("number", "rate", "Rentabilidad bruta anual (%)", 6, -99, 1000, 0.01, "Hipótesis, no garantía."),
        ("number", "fee", "Comisión anual (%)", 0.3, 0, 100, 0.01, "Coste estimado."),
        ("number", "inflation", "Inflación anual (%)", 2, -20, 100, 0.01, "Para valor real."),
        ("number", "years", "Años", 15, 1, 80, 1, "Horizonte temporal."),
    ],
    "mortgage": [
        ("number", "principal", "Capital (€)", 200000, 1, None, 0.01, "Importe financiado."),
        ("number", "rate", "TIN anual (%)", 3, 0, 100, 0.01, "Tipo nominal para el escenario."),
        ("number", "years", "Plazo (años)", 25, 1, 50, 1, "Duración total."),
        ("number", "fees", "Gastos iniciales (€)", 0, 0, None, 0.01, "Opcional; no se financian en la cuota."),
    ],
    "personal-loan": [
        ("number", "principal", "Importe (€)", 15000, 1, None, 0.01, "Capital prestado."),
        ("number", "rate", "TIN anual (%)", 7, 0, 100, 0.01, "Tipo nominal."),
        ("number", "years", "Plazo (años)", 5, 0.08, 30, 0.01, "Duración total."),
        ("number", "commission", "Comisión de apertura (%)", 1, 0, 100, 0.01, "Coste inicial sobre el capital."),
    ],
    "monthly-savings": [
        ("number", "goal", "Objetivo (€)", 20000, 0, None, 0.01, "Cantidad que quieres alcanzar."),
        ("number", "current", "Ahorro actual (€)", 2000, 0, None, 0.01, "Capital disponible hoy."),
        ("number", "months", "Meses", 48, 1, 1200, 1, "Tiempo hasta la meta."),
        ("number", "rate", "Rentabilidad anual estimada (%)", 0, -99, 1000, 0.01, "Deja 0 para ahorro sin rentabilidad."),
    ],
    "index-funds": [
        ("number", "initial", "Capital inicial (€)", 5000, 0, None, 0.01, "Aportación inicial."),
        ("number", "monthly", "Aportación mensual (€)", 250, 0, None, 0.01, "Aportación periódica."),
        ("number", "return", "Rentabilidad bruta anual (%)", 6, -99, 1000, 0.01, "Hipótesis constante."),
        ("number", "fee", "Comisión anual (%)", 0.25, 0, 100, 0.01, "Coste total aproximado."),
        ("number", "inflation", "Inflación anual (%)", 2, -20, 100, 0.01, "Para poder adquisitivo."),
        ("number", "years", "Años", 20, 1, 80, 1, "Horizonte."),
    ],
    "mortgage-prepayment": [
        ("number", "principal", "Capital pendiente (€)", 160000, 1, None, 0.01, "Saldo antes de amortizar."),
        ("number", "rate", "TIN anual (%)", 3, 0, 100, 0.01, "Tipo actual del escenario."),
        ("number", "years", "Años restantes", 20, 0.08, 50, 0.01, "Plazo pendiente."),
        ("number", "extra", "Amortización extraordinaria (€)", 10000, 0, None, 0.01, "Capital que quieres adelantar."),
        ("number", "commission", "Comisión (%)", 0, 0, 100, 0.01, "Según contrato, si existe."),
    ],
    "freelance-rate": [
        ("number", "net", "Neto mensual deseado (€)", 2000, 0, None, 0.01, "Ingreso personal objetivo."),
        ("number", "expenses", "Gastos mensuales (€)", 600, 0, None, 0.01, "Software, oficina, gestoría…"),
        ("number", "reserve", "Reserva impuestos y cotizaciones (%)", 30, 0, 95, 0.1, "Hipótesis editable."),
        ("number", "billable", "Horas facturables por semana", 20, 1, 168, 0.5, "No incluyas administración."),
        ("number", "weeks", "Semanas facturables al año", 46, 1, 52, 1, "Descuenta vacaciones y pausas."),
        ("number", "margin", "Margen de seguridad (%)", 10, 0, 200, 0.1, "Colchón sobre el mínimo."),
    ],
    "profit-margin": [
        ("number", "cost", "Coste unitario (€)", 60, 0, None, 0.01, "Coste completo comparable."),
        ("number", "price", "Precio de venta (€)", 100, 0.01, None, 0.01, "Usa el mismo criterio fiscal."),
        ("number", "units", "Unidades", 100, 0, None, 1, "Para beneficio total."),
        ("number", "targetMargin", "Margen objetivo (%)", 40, 0, 99.99, 0.01, "Para calcular precio objetivo."),
    ],
    "break-even": [
        ("number", "fixed", "Costes fijos (€)", 3000, 0, None, 0.01, "Del periodo analizado."),
        ("number", "variable", "Coste variable por unidad (€)", 20, 0, None, 0.01, "Coste incremental."),
        ("number", "price", "Precio por unidad (€)", 50, 0.01, None, 0.01, "Ingreso unitario."),
        ("number", "expected", "Unidades previstas", 150, 0, None, 1, "Escenario de ventas."),
    ],
    "dismissal-compensation": [
        ("date", "start", "Primer día de contrato", "2021-03-01", None, None, None, "La antigüedad que figura en tu nómina."),
        ("date", "end", "Último día de trabajo", "2027-01-15", None, None, None, "La fecha de efectos del despido."),
        ("number", "salary", "Salario bruto anual (€)", 24000, 0.01, None, 0.01, "Incluye pagas extra y complementos."),
        ("select", "type", "Causa", "unfair", None, None, None, [("unfair", "Despido improcedente: 33 días por año"), ("objective", "Despido objetivo: 20 días por año"), ("temporary", "Fin de contrato temporal: 12 días por año")]),
    ],
    "severance": [
        ("date", "start", "Primer día de contrato", "2024-03-04", None, None, None, "La antigüedad que figura en tu nómina."),
        ("date", "end", "Último día de trabajo", "2027-05-14", None, None, None, "El día en que termina la relación laboral."),
        ("number", "salary", "Salario bruto anual (€)", 24500, 0.01, None, 0.01, "Incluye las pagas extra."),
        ("select", "payments", "Número de pagas", "14", None, None, None, [("14", "14 pagas"), ("12", "12 pagas, con las extra prorrateadas")]),
        ("number", "takenVacation", "Vacaciones ya disfrutadas este año", 5, 0, 366, 0.5, "Desde el 1 de enero del último año."),
        ("select", "cause", "Indemnización", "objective", None, None, None, [("ninguna", "Sin indemnización: baja voluntaria"), ("objective", "Despido objetivo: 20 días por año"), ("unfair", "Despido improcedente: 33 días por año"), ("temporary", "Fin de contrato temporal: 12 días por año")]),
        ("details", "mas", "Más opciones", [
            ("number", "annualVacation", "Días de vacaciones al año", 30, 1, 366, 0.5, "30 naturales es el mínimo legal. Escribe 22 o 23 si tu empresa cuenta laborables."),
            ("select", "accrual", "Cómo se generan las pagas extra", "anual", None, None, None, [("anual", "En doce meses, lo habitual si no se pacta otra cosa"), ("semestral", "En seis meses, si lo dice tu convenio")]),
            ("number", "notice", "Días de preaviso que faltaron", 0, -60, 60, 1, "En positivo si la empresa no te avisó a tiempo; en negativo si no avisaste tú."),
            ("number", "other", "Otros importes (€)", 0, -10000000, None, 0.01, "Comisiones pendientes en positivo; anticipos en negativo."),
        ], None, None, None, ""),
    ],
    "net-salary": [
        ("select", "direction", "Qué quieres calcular", "gross-to-net", None, None, None, [("gross-to-net", "De bruto a neto"), ("net-to-gross", "De neto a bruto")]),
        ("number", "gross", "Importe al año (€)", 25000, 1, None, 0.01, "El bruto con pagas extra. Si vas de neto a bruto, el neto anual que quieres."),
        ("select", "payments", "Número de pagas", "14", None, None, None, [("14", "14 pagas"), ("12", "12 pagas")]),
        ("select", "territory", "Dónde trabajas", "comun", None, None, None, [("comun", "Resto de España"), ("bizkaia", "Bizkaia"), ("gipuzkoa", "Gipuzkoa"), ("araba", "Araba"), ("manual", "Navarra u otro caso: escribo mi porcentaje")]),
        ("number", "manualRate", "Tu porcentaje de IRPF", 15, 0, 60, 0.01, ""),
        ("select", "contract", "Contrato", "indefinido", None, None, None, [("indefinido", "Indefinido"), ("temporal", "Temporal de un año o más"), ("temporal-corto", "Temporal de menos de un año")]),
        ("number", "children", "Hijos a cargo", 0, 0, 12, 1, "Menores de 25 años o con discapacidad que viven contigo."),
        ("details", "mas", "Familia, edad y otras opciones", [
            ("select", "family", "Situación familiar", "3", None, None, None, [("3", "Vivo solo, o mi pareja también trabaja"), ("2", "Casado y mi cónyuge gana 1.500 € o menos al año"), ("1", "Familia monoparental")]),
            ("select", "childrenShare", "Los hijos computan", "mitad", None, None, None, [("mitad", "A medias con el otro progenitor"), ("entero", "Enteros para mí")]),
            ("number", "childrenUnder3", "Hijos menores de 3 años", 0, 0, 12, 1, "Solo cambian la retención fuera de los territorios forales."),
            ("select", "age", "Tu edad", "menos", None, None, None, [("menos", "Menos de 65 años"), ("65", "De 65 a 74 años"), ("75", "75 años o más")]),
            ("number", "other", "Otras deducciones al año (€)", 0, 0, None, 0.01, "Seguro médico, cuota sindical, anticipos…"),
        ], None, None, None, ""),
    ],
    "vacation-days": [
        ("date", "start", "Primer día de contrato", "2027-01-01", None, None, None, "Si empezaste antes, cuenta desde el 1 de enero."),
        ("date", "end", "Fecha del cálculo", "2027-07-31", None, None, None, "Hoy, o el último día de trabajo."),
        ("number", "annual", "Días de vacaciones al año", 30, 1, 366, 0.5, "30 naturales es el mínimo legal; en laborables suelen ser 22."),
        ("number", "taken", "Días ya disfrutados", 5, 0, 366, 0.5, "Contados igual que los anuales."),
    ],
    "employer-cost": [
        ("number", "gross", "Salario bruto anual (€)", 25000, 1, None, 0.01, "Con pagas extra incluidas."),
        ("select", "contract", "Contrato", "indefinido", None, None, None, [("indefinido", "Indefinido"), ("temporal", "Temporal")]),
        ("select", "activity", "Actividad", "1.5", None, None, None, [("1.5", "Oficina, educación o alojamiento (1,50 %)"), ("1.65", "Comercio al por menor (1,65 %)"), ("2", "Representante de comercio (2,00 %)"), ("3.6", "Vigilancia y seguridad (3,60 %)"), ("6.7", "Construcción o conducción de camiones (6,70 %)"), ("custom", "Otra: escribo el tipo")]),
        ("number", "bonus", "Bonus o variable al año (€)", 0, 0, None, 0.01, "Cotiza igual que el salario."),
        ("number", "other", "Otros costes al año (€)", 0, 0, None, 0.01, "Equipo, formación, seguro médico…"),
        ("number", "customActivity", "Tipo de accidentes de trabajo (%)", 1.5, 0, 10, 0.01, "Está en la tarifa de primas de tu CNAE."),
    ],
"pdf-merge": [
    ("file", "files", "Selecciona dos o más PDF", ".pdf,application/pdf", True, None, None, "Puedes cambiar el orden o eliminar archivos antes de unirlos."),
],
"pdf-split": [
    ("file", "file", "Selecciona un PDF", ".pdf,application/pdf", False, None, None, "El archivo se procesa en tu navegador."),
    ("select", "mode", "Modo de división", "ranges", None, None, None, [("ranges", "Un archivo por rango (ZIP)"), ("single", "Todas las páginas elegidas en un PDF"), ("each", "Una página por archivo (ZIP)")]),
    ("text", "ranges", "Páginas o rangos", "", None, None, None, "Por ejemplo, 1-3, 5, 8-10. Escribe «todas» para seleccionar el PDF entero. Si eliges una página por archivo, puedes dejar este campo vacío."),
],
"pdf-organize": [
    ("file", "file", "Selecciona un PDF", ".pdf,application/pdf", False, None, None, "Después podrás arrastrar, girar y eliminar páginas."),
],
"images-to-pdf": [
    ("file", "files", "Selecciona imágenes", "image/*", True, None, None, "El orden de la lista será el orden de las páginas."),
    ("select", "pageSize", "Tamaño de página", "a4", None, None, None, [("a4", "A4"), ("letter", "Carta"), ("auto", "Tamaño de cada imagen")]),
    ("select", "orientation", "Orientación", "auto", None, None, None, [("auto", "Automática"), ("portrait", "Vertical"), ("landscape", "Horizontal")]),
    ("number", "margin", "Margen (mm)", 10, 0, 100, 1, "Espacio alrededor de la imagen."),
],
"pdf-to-jpg": [
    ("file", "file", "Selecciona un PDF", ".pdf,application/pdf", False, None, None, "Puedes convertir todas las páginas o solo una selección."),
    ("text", "pages", "Páginas", "todas", None, None, None, "Por ejemplo: todas, o 1-3, 8"),
    ("select", "scale", "Resolución", "2", None, None, None, [("1.5", "Media (1,5×)"), ("2", "Alta (2×)"), ("3", "Muy alta (3×)")]),
    ("range", "quality", "Calidad JPG", 90, 40, 100, 1, "Porcentaje de calidad de salida."),
],
"image-compress": [
    ("file", "files", "Selecciona imágenes", "image/*", True, None, None, "Puedes procesar varias a la vez."),
    ("select", "format", "Formato de salida", "webp", None, None, None, [("webp", "WebP"), ("jpeg", "JPG"), ("png", "PNG"), ("same", "Mantener formato compatible")]),
    ("range", "quality", "Calidad", 82, 30, 100, 1, "Afecta principalmente a JPG y WebP."),
    ("number", "maxDimension", "Dimensión máxima (px)", 1920, 0, 12000, 1, "0 conserva las dimensiones."),
],
"image-resize": [
    ("file", "files", "Selecciona imágenes", "image/*", True, None, None, ""),
    ("number", "maxWidth", "Ancho máximo (px)", 1200, 0, 20000, 1, "0 ignora este límite."),
    ("number", "maxHeight", "Alto máximo (px)", 1200, 0, 20000, 1, "0 ignora este límite."),
    ("checkbox", "upscale", "Permitir ampliar imágenes pequeñas", False, None, None, None, ""),
    ("select", "format", "Formato de salida", "same", None, None, None, [("same", "Mantener formato compatible"), ("webp", "WebP"), ("jpeg", "JPG"), ("png", "PNG")]),
    ("range", "quality", "Calidad", 90, 30, 100, 1, "Para JPG y WebP."),
],
"image-convert": [
    ("file", "files", "Selecciona imágenes", "image/*", True, None, None, "Convierte varias imágenes en un lote."),
    ("select", "format", "Formato de destino", "webp", None, None, None, [("webp", "WebP"), ("jpeg", "JPG"), ("png", "PNG")]),
    ("range", "quality", "Calidad", 90, 30, 100, 1, "Para JPG y WebP."),
],
"image-crop": [
    ("file", "file", "Selecciona una imagen", "image/*", False, None, None, "La vista previa aparece al seleccionar el archivo."),
    ("select", "aspect", "Proporción", "4:5", None, None, None, [("free", "Original / libre"), ("1:1", "Cuadrada (1:1)"), ("4:5", "Vertical (4:5)"), ("16:9", "Horizontal (16:9)"), ("9:16", "Vertical (9:16)")]),
    ("range", "zoom", "Zoom", 100, 100, 300, 1, "Aumenta para recortar una zona más pequeña."),
    ("range", "positionX", "Posición horizontal", 50, 0, 100, 1, "Mueve el encuadre de izquierda a derecha."),
    ("range", "positionY", "Posición vertical", 50, 0, 100, 1, "Mueve el encuadre de arriba abajo."),
    ("select", "format", "Formato", "jpeg", None, None, None, [("jpeg", "JPG"), ("webp", "WebP"), ("png", "PNG")]),
    ("range", "quality", "Calidad", 92, 30, 100, 1, "Para JPG y WebP."),
],
"remove-exif": [
    ("file", "files", "Selecciona imágenes", "image/*", True, None, None, "Se crearán copias nuevas sin copiar metadatos habituales."),
    ("select", "format", "Formato de salida", "same", None, None, None, [("same", "Mantener formato compatible"), ("jpeg", "JPG"), ("png", "PNG"), ("webp", "WebP")]),
    ("range", "quality", "Calidad", 95, 50, 100, 1, "Para JPG y WebP."),
],
"word-counter": [
    ("textarea", "text", "Escribe o pega tu texto", "Empieza a escribir para ver palabras, caracteres, frases y tiempo de lectura.", None, None, None, "El análisis se actualiza al instante."),
],
"case-converter": [
    ("select", "mode", "Transformación", "upper", None, None, None, [("upper", "MAYÚSCULAS"), ("lower", "minúsculas"), ("title", "Tipo Título"), ("sentence", "Tipo oración"), ("alternating", "aLtErNaDo")]),
    ("textarea", "text", "Texto original", "Una guía práctica para transformar textos.", None, None, None, "Cambia el modo para actualizar el resultado."),
],
"text-diff": [
    ("textarea", "original", "Texto original", "Primera línea\nSegunda línea\nTercera línea", None, None, None, "Versión de partida."),
    ("textarea", "revised", "Texto revisado", "Primera línea\nSegunda línea modificada\nTercera línea", None, None, None, "Versión que quieres comparar."),
],
"qr-generator": [
    ("textarea", "content", "URL o texto", "https://clicivo.com", None, None, None, "El contenido se codifica directamente en el QR."),
    ("number", "size", "Tamaño (px)", 320, 128, 1024, 1, "Tamaño de la imagen PNG."),
    ("color", "foreground", "Color del código", "#111827", None, None, None, ""),
    ("color", "background", "Color de fondo", "#ffffff", None, None, None, ""),
    ("select", "level", "Corrección de errores", "M", None, None, None, [("L", "Baja (L)"), ("M", "Media (M)"), ("Q", "Alta (Q)"), ("H", "Máxima (H)")]),
],
"wifi-qr": [
    ("text", "ssid", "Nombre de la red (SSID)", "WiFi Invitados", None, None, None, "Respeta mayúsculas, espacios y símbolos."),
    ("text", "password", "Contraseña", "", None, None, None, "Puede quedar vacía si la red es abierta."),
    ("select", "security", "Seguridad", "WPA", None, None, None, [("WPA", "WPA / WPA2 / WPA3"), ("WEP", "WEP"), ("nopass", "Sin contraseña")]),
    ("checkbox", "hidden", "Red oculta", False, None, None, None, ""),
    ("number", "size", "Tamaño (px)", 320, 128, 1024, 1, "Tamaño de la imagen PNG."),
    ("color", "foreground", "Color del código", "#111827", None, None, None, ""),
    ("color", "background", "Color de fondo", "#ffffff", None, None, None, ""),
],

}

FORM_SCHEMAS.update({
    "marketing-roas-cac": [
        ("number", "spend", "Inversión publicitaria (€)", 1000, 0.01, None, 0.01, "Gasto del periodo analizado."),
        ("number", "revenue", "Ingresos atribuidos (€)", 4500, 0, None, 0.01, "Ingresos atribuibles a esa inversión."),
        ("number", "customers", "Clientes nuevos", 30, 0, None, 1, "Clientes captados en el mismo periodo."),
        ("number", "grossMargin", "Margen bruto (%)", 60, 0, 100, 0.1, "Para estimar la contribución después del coste del producto."),
        ("number", "otherCosts", "Otros costes de campaña (€)", 150, 0, None, 0.01, "Creatividades, agencias u otros costes directos."),
    ],
    "customer-profitability": [
        ("number", "revenue", "Ingresos del periodo (€)", 12000, 0, None, 0.01, "Ingresos generados por el grupo de clientes."),
        ("number", "customers", "Número de clientes", 80, 1, None, 1, "Clientes incluidos en el análisis."),
        ("number", "directCosts", "Costes directos (€)", 5000, 0, None, 0.01, "Producto, servicio, logística u otros costes directos."),
        ("number", "acquisition", "Coste de adquisición total (€)", 1600, 0, None, 0.01, "Marketing y ventas atribuibles a esos clientes."),
        ("number", "otherCosts", "Otros costes atribuibles (€)", 600, 0, None, 0.01, "Soporte, herramientas u otros costes imputables."),
    ],
    "vat-calculator": [
        ("select", "direction", "Operación", "add", None, None, None, [("add", "Añadir IVA a una base"), ("remove", "Extraer IVA de un total")]),
        ("number", "amount", "Importe (€)", 100, 0, None, 0.01, "Base imponible o total según la operación."),
        ("select", "ratePreset", "Tipo de IVA", "21", None, None, None, [("21", "21 %, general"), ("10", "10 %, reducido"), ("4", "4 %, superreducido"), ("custom", "Tipo personalizado")]),
        ("number", "customRate", "Tipo personalizado (%)", 21, 0, 100, 0.01, ""),
    ],
    "percentage-calculator": [
        ("select", "mode", "Cálculo", "of", None, None, None, [("of", "¿Cuánto es A % de B?"), ("ratio", "¿Qué porcentaje es A de B?"), ("change", "Variación porcentual de A a B"), ("increase", "Aumentar A un B %"), ("discount", "Reducir A un B %"), ("original", "Valor original antes de aumentar B %")]),
        ("number", "a", "Valor A", 20, -1000000000, 1000000000, 0.01, "Primer valor del cálculo."),
        ("number", "b", "Valor B / porcentaje", 150, -1000000000, 1000000000, 0.01, "Segundo valor o porcentaje según el modo."),
    ],
    "date-difference": [
        ("date", "start", "Fecha inicial", "2026-09-01", None, None, None, "Inicio del periodo."),
        ("date", "end", "Fecha final", "2026-09-30", None, None, None, "Fin del periodo."),
        ("checkbox", "inclusive", "Contar también el día final", False, None, None, None, ""),
        ("number", "holidays", "Festivos laborables dentro del periodo", 0, 0, 366, 1, "Se restan de los días laborables estimados."),
    ],
    "unit-converter": [
        ("select", "dimension", "Magnitud", "length", None, None, None, [("length", "Longitud"), ("mass", "Masa"), ("volume", "Volumen"), ("temperature", "Temperatura"), ("speed", "Velocidad"), ("data", "Datos / almacenamiento")]),
        ("number", "value", "Valor", 10, -1000000000000, 1000000000000, 0.000001, "Cantidad que quieres convertir."),
        ("select", "from", "De", "km", None, None, None, [("m", "Metros"), ("km", "Kilómetros"), ("cm", "Centímetros"), ("mm", "Milímetros"), ("mi", "Millas"), ("yd", "Yardas"), ("ft", "Pies"), ("in", "Pulgadas")]),
        ("select", "to", "A", "mi", None, None, None, [("m", "Metros"), ("km", "Kilómetros"), ("cm", "Centímetros"), ("mm", "Milímetros"), ("mi", "Millas"), ("yd", "Yardas"), ("ft", "Pies"), ("in", "Pulgadas")]),
    ],
})

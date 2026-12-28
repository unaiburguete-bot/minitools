'use strict';
/* Calcula las tablas que aparecen en calculadoras y guías y las guarda en content/tablas.json.
 * Uso: node scripts/generar_tablas.js            (escribe el archivo)
 *      node scripts/generar_tablas.js --comprobar (falla si el archivo no coincide con el motor)
 */
const fs = require('node:fs');
const path = require('node:path');
const N = require('../src/assets/nomina.js');

const euro = (v, d = 2) => new Intl.NumberFormat('es-ES', { style: 'currency', currency: 'EUR', useGrouping: 'always', minimumFractionDigits: d, maximumFractionDigits: d }).format(v).replace(/ /g, ' ');
const num = (v, d = 2) => new Intl.NumberFormat('es-ES', { useGrouping: 'always', maximumFractionDigits: d }).format(v);
const pct = (v, d = 2) => `${num(v, d)}\u00a0%`;
const signo = (v, d = 2) => `${Math.abs(v) < 0.005 ? '' : v < 0 ? '−' : '+'}${euro(Math.abs(v), d)}`;

/* Datos de 2026 para comparar: Orden PJC/297/2026 y algoritmo de 2026, que no restaba nada por el SMI. */
function con2026(calculo) {
  const c = N.DATOS.cotizacion, irpf = N.DATOS.irpf;
  const antes = JSON.stringify([c.topeMes, c.trabajador.mei, c.empresa.mei, irpf.reduccionSmi.importe]);
  const tramos = c.solidaridad.map((t) => ({ ...t }));
  c.topeMes = 5101.20; c.trabajador.mei = 0.15; c.empresa.mei = 0.75;
  [[0.19, 0.96], [0.21, 1.04], [0.24, 1.22]].forEach(([t, e], i) => { c.solidaridad[i].trabajador = t; c.solidaridad[i].empresa = e; });
  const { desde, hasta } = irpf.reduccionSmi;
  irpf.reduccionSmi.importe = 0; irpf.reduccionSmi.desde = Infinity; irpf.reduccionSmi.hasta = 0;
  try { return calculo(); } finally {
    [c.topeMes, c.trabajador.mei, c.empresa.mei, irpf.reduccionSmi.importe] = JSON.parse(antes);
    irpf.reduccionSmi.desde = desde; irpf.reduccionSmi.hasta = hasta;
    tramos.forEach((t, i) => { c.solidaridad[i] = t; });
  }
}

const BRUTOS = [16000, 18004, 20000, 22000, 24000, 26000, 28000, 30000, 35000, 40000, 45000, 50000, 60000];
const T = {};

T['neto-comun'] = {
  headers: ['Bruto al año', 'Mes normal (14 pagas)', 'Mes con 12 pagas', 'IRPF', 'Neto al año'],
  rows: BRUTOS.map((b) => { const a = N.neto(b, { pagas: 14 }), c = N.neto(b, { pagas: 12 }); return [euro(b, 0), euro(a.mensual), euro(c.mensual), pct(a.irpf.tipo), euro(a.anual)]; }),
};
T['neto-foral'] = {
  headers: ['Bruto al año', 'Sin hijos', 'Un hijo', 'Dos hijos', 'Resto de España, sin hijos'],
  rows: [18004, 20000, 22000, 25000, 30000, 35000, 40000, 50000].map((b) => [euro(b, 0), ...[0, 1, 2].map((h) => euro(N.neto(b, { territorio: 'bizkaia', hijos: h }).mensual)), euro(N.neto(b, {}).mensual)]),
};
T['neto-familia'] = {
  headers: ['Bruto al año', 'Sin hijos', 'Un hijo a medias', 'Dos hijos a medias', 'Monoparental, un hijo'],
  rows: [20000, 25000, 30000, 40000].map((b) => [euro(b, 0), pct(N.retencion(b, {}).tipo), pct(N.retencion(b, { hijos: 1 }).tipo), pct(N.retencion(b, { hijos: 2 }).tipo), pct(N.retencion(b, { hijos: 1, situacion: 1 }).tipo)]),
};
T['coste-empresa'] = {
  headers: ['Bruto al año', 'Coste al año', 'Coste al mes', 'Seguridad Social de la empresa', 'Neto de la persona al mes'],
  rows: [18004, 20000, 25000, 30000, 35000, 40000, 50000, 70000].map((b) => { const c = N.costeEmpresa(b, {}), n = N.neto(b, {}); return [euro(b, 0), euro(c.total), euro(c.total / 12), euro(c.cotizacion), euro(n.media)]; }),
};
T['coste-contrato'] = {
  headers: ['Contrato y actividad', 'Tipo de la empresa', 'Coste al año'],
  rows: [['Indefinido, oficina', {}], ['Temporal, oficina', { contrato: 'temporal' }], ['Indefinido, comercio al por menor', { atep: 1.65 }], ['Indefinido, construcción', { atep: 6.7 }], ['Temporal, construcción', { contrato: 'temporal', atep: 6.7 }]].map(([t, o]) => { const c = N.costeEmpresa(25000, o); return [t, pct(c.tipo), euro(c.total)]; }),
};
const reparto = (b) => { const c = N.costeEmpresa(b, {}), n = N.neto(b, {}); return [['Neto que recibe la persona', n.anual], ['IRPF que se le retiene', n.irpf.importe], ['Seguridad Social de la persona', n.cotizacion.total], ['Seguridad Social de la empresa', c.cotizacion]].map(([t, v]) => [t, euro(v), pct(v / c.total * 100, 1)]).concat([['Coste total', euro(c.total), '100 %']]); };
T['coste-reparto'] = { headers: ['Destino', 'Al año', 'Parte del coste'], rows: reparto(25000) };

const anios = (n) => ({ inicio: `${2027 - n}-02-01`, fin: '2027-01-31' });
T.indemnizacion = {
  headers: ['Antigüedad', 'Objetivo (20 días)', 'Improcedente (33 días)', 'Diferencia'],
  rows: [1, 2, 3, 5, 8, 10, 14].map((n) => { const d = { ...anios(n), salarioAnual: 24000 }; const o = N.indemnizacion({ tipo: 'objective', ...d }).importe, i = N.indemnizacion({ tipo: 'unfair', ...d }).importe; return [`${n} ${n === 1 ? 'año' : 'años'}`, euro(o), euro(i), euro(i - o)]; }),
};
T['indemnizacion-antigua'] = {
  headers: ['Inicio del contrato', 'Días por el tramo de 45', 'Días por el tramo de 33', 'Días que se pagan', 'Importe'],
  rows: ['2010-02-01', '2006-02-01', '2000-02-01', '1992-02-01'].map((inicio) => { const r = N.indemnizacion({ tipo: 'unfair', inicio, fin: '2027-01-31', salarioAnual: 24000 }); return [inicio.split('-').reverse().join('/'), num(r.tramos[0].dias), num(r.tramos[1].dias), num(r.dias) + (r.tope ? ' (tope)' : ''), euro(r.importe)]; }),
};

const EJEMPLO = { inicio: '2024-03-04', fin: '2027-05-14', salarioAnual: 24500, pagas: 14, disfrutadas: 5, causa: 'objective' };
const f = N.finiquito(EJEMPLO);
T.finiquito = {
  headers: ['Concepto', 'Cuenta', 'Importe'],
  rows: [
    ['Salario de mayo', `${euro(f.mensual)} ÷ 30 × ${f.diasMes} días`, euro(f.salario)],
    ['Vacaciones pendientes', `${num(f.vacaciones.pendientes)} días × ${euro(f.mensual / 30)}`, euro(f.importeVacaciones)],
    ['Paga extra de verano', 'Del 1 de julio al 14 de mayo', euro(f.extra.verano)],
    ['Paga extra de Navidad', 'Del 1 de enero al 14 de mayo', euro(f.extra.navidad)],
    ['Finiquito', 'Suma de lo anterior', euro(f.total)],
    ['Indemnización (objetivo)', `${f.compensacion.meses} meses × 20 ÷ 12 × ${euro(f.compensacion.diario)}`, euro(f.compensacion.importe)],
    ['Total bruto', '', euro(f.totalConIndemnizacion)],
  ],
};
T['finiquito-devengo'] = {
  headers: ['Último día', 'Devengo anual', 'Devengo semestral'],
  rows: [['2027-03-31', '31 de marzo'], ['2027-06-30', '30 de junio'], ['2027-09-30', '30 de septiembre'], ['2027-12-31', '31 de diciembre']].map(([fin, t]) => [t, ...['anual', 'semestral'].map((devengo) => { const e = N.pagasExtra({ inicio: '2024-01-01', fin, paga: 1750, devengo }); return euro(e.verano + e.navidad); })]),
};
T['coste-jornada'] = {
  headers: ['Horas a la semana', 'Coste al mes', 'Coste al año', 'Bruto al mes', 'Seguridad Social de la empresa'],
  rows: [40, 30, 20, 10].map((h) => { const b = N.DATOS.smi.anual * h / 40, c = N.costeEmpresa(b, {}); return [`${h} h`, euro(c.total / 12), euro(c.total), euro(b / 12), euro(c.cotizacion / 12)]; }),
};
T['coste-salida'] = {
  headers: ['Tiempo en la empresa', 'Fin de contrato temporal', 'Despido objetivo', 'Despido improcedente'],
  rows: [1, 2, 3, 5].map((n) => { const d = { ...anios(n), salarioAnual: 25000 }; return [`${n} ${n === 1 ? 'año' : 'años'}`, n === 1 ? euro(N.indemnizacion({ tipo: 'temporary', ...d }).importe) : '—', euro(N.indemnizacion({ tipo: 'objective', ...d }).importe), euro(N.indemnizacion({ tipo: 'unfair', ...d }).importe)]; }),
};
T.salidas = {
  headers: ['Cómo termina', 'Total bruto', 'Finiquito', 'Indemnización'],
  rows: [['Te vas por decisión propia', 'ninguna'], ['Fin de contrato temporal', 'temporary'], ['Despido objetivo', 'objective'], ['Despido improcedente', 'unfair']].map(([t, causa]) => { const x = N.finiquito({ ...EJEMPLO, causa }); return [t, euro(x.totalConIndemnizacion), euro(x.total), euro(x.compensacion ? x.compensacion.importe : 0)]; }),
};
T.vacaciones = {
  headers: ['Meses trabajados en el año', 'Días naturales (30 al año)', 'Días laborables (22 al año)'],
  rows: [1, 2, 3, 4, 6, 8, 9, 10, 12].map((m) => [String(m), num(30 * m / 12), num(22 * m / 12)]),
};

T['smi-jornada'] = {
  headers: ['Horas a la semana', 'Bruto en 14 pagas', 'Bruto en 12 pagas', 'Bruto al año', 'Neto al mes (12 pagas)'],
  rows: [40, 35, 30, 25, 20, 15, 10].map((h) => { const b = N.DATOS.smi.anual * h / 40; return [`${h} h`, euro(b / 14), euro(b / 12), euro(b), euro(N.neto(b, { pagas: 12 }).mensual)]; }),
};
T['smi-comparacion'] = {
  headers: ['', '2026', '2027', 'Diferencia'],
  rows: (() => {
    const v26 = con2026(() => N.neto(17094, { pagas: 14 })), v27 = N.neto(18004, { pagas: 14 });
    const e26 = con2026(() => N.costeEmpresa(17094, {})), e27 = N.costeEmpresa(18004, {});
    return [
      ['Bruto en 14 pagas', euro(1221), euro(1286), signo(65)],
      ['Bruto al año', euro(17094), euro(18004), signo(910)],
      ['Retención de IRPF', pct(v26.irpf.tipo), pct(v27.irpf.tipo), ''],
      ['Neto al año', euro(v26.anual), euro(v27.anual), signo(v27.anual - v26.anual)],
      ['Coste para la empresa al año', euro(e26.total), euro(e27.total), signo(e27.total - e26.total)],
    ];
  })(),
};
T['cambio-2027'] = {
  headers: ['Bruto al año', 'Cambio al año', 'IRPF 2026', 'IRPF 2027', 'Neto 2026', 'Neto 2027'],
  rows: [17094, 18004, 19000, 20000, 22000, 25000, 30000, 40000, 64000, 80000].map((b) => { const a = con2026(() => N.neto(b, {})), d = N.neto(b, {}); return [euro(b, 0), signo(d.anual - a.anual), pct(a.irpf.tipo), pct(d.irpf.tipo), euro(a.anual), euro(d.anual)]; }),
};
T['cotizacion-2027'] = {
  headers: ['Concepto', 'Persona trabajadora', 'Empresa'],
  rows: (() => { const t = N.DATOS.cotizacion.trabajador, e = N.DATOS.cotizacion.empresa; return [
    ['Contingencias comunes', pct(t.comunes), pct(e.comunes)], ['Desempleo, contrato indefinido', pct(t.desempleoIndefinido), pct(e.desempleoIndefinido)],
    ['Desempleo, contrato temporal', pct(t.desempleoTemporal), pct(e.desempleoTemporal)], ['Formación profesional', pct(t.formacion), pct(e.formacion)],
    ['Equidad intergeneracional (MEI)', pct(t.mei), pct(e.mei)], ['Fogasa', '—', pct(e.fogasa)], ['Accidentes de trabajo', '—', 'Según actividad (1,5 % en oficinas)'],
  ]; })(),
};

const FORAL = { territorio: 'bizkaia' };
/* Primer bruto a partir del cual ya no se vuelve a cobrar menos que en el límite. */
const recuperar = (limite, hijos) => { const meta = N.neto(limite, { ...FORAL, hijos }).anual; let ultimo = limite; for (let b = limite + 1; b < limite + 8000; b++) if (N.neto(b, { ...FORAL, hijos }).anual < meta) ultimo = b; return ultimo + 1; };
T['foral-saltos'] = {
  headers: ['Límite de la fila', 'Zona en la que cobras menos', 'Desde aquí ya cobras más', 'Retención', 'Neto al año en el límite'],
  rows: N.DATOS.foral.filas.slice(0, 14).map((fila, i, filas) => { const l = fila[0], g = recuperar(l, 0); return [euro(l, 0), euro(g - l, 0), euro(g, 0), `${fila[1]}\u00a0% → ${(filas[i + 1] || N.DATOS.foral.filas[i + 1])[1]}\u00a0%`, euro(N.neto(l, FORAL).anual)]; }),
};
T['foral-tabla'] = {
  headers: ['Sueldo bruto anual hasta', 'Sin hijos', '1 hijo', '2 hijos', '3 hijos', '4 hijos'],
  rows: N.DATOS.foral.filas.slice(0, 20).map((x) => [euro(x[0], 0), ...x.slice(1, 6).map((p) => `${p}\u00a0%`)]),
};
T['foral-subida'] = {
  headers: ['Antes', 'Después', 'Cambio al mes', 'Neto al mes antes', 'Neto al mes después'],
  rows: [[19800, 20400], [20000, 22000], [24000, 25000], [32000, 33000], [40000, 42000]].map(([a, b]) => { const x = N.neto(a, FORAL).mensual, y = N.neto(b, FORAL).mensual; return [euro(a, 0), euro(b, 0), signo(y - x), euro(x), euro(y)]; }),
};

T['subida-mil'] = {
  headers: ['Bruto actual', 'Subida de 1.000 € brutos: te quedan al año', 'Parte que te quedas'],
  rows: [16000, 18004, 19000, 20000, 22000, 25000, 30000, 40000, 60000].map((b) => { const mas = N.neto(b + 1000, {}).anual - N.neto(b, {}).anual; return [euro(b, 0), euro(mas), pct(mas / 10, 1)]; }),
};
const PERFILES = [
  ['Salario mínimo, sin hijos', 18004, {}], ['22.000 €, un hijo a medias', 22000, { hijos: 1 }], ['30.000 €, dos hijos a medias', 30000, { hijos: 2 }],
  ['30.000 €, sin hijos, en Bizkaia', 30000, { territorio: 'bizkaia' }], ['45.000 €, sin hijos', 45000, {}], ['70.000 €, sin hijos', 70000, {}],
];
T.perfiles = {
  headers: ['Perfil', 'Cambio frente a 2026', 'Neto de un mes normal (14 pagas)', 'Neto al año', 'IRPF en 2027'],
  rows: PERFILES.map(([t, b, o]) => { const a = con2026(() => N.neto(b, o)), d = N.neto(b, o); return [t, signo(d.anual - a.anual), euro(d.mensual), euro(d.anual), pct(d.irpf.tipo)]; }),
};
T['foral-comun'] = {
  headers: ['Bruto al año', 'Diferencia', 'Neto en los tres territorios', 'Neto en el resto de España'],
  rows: [18004, 20000, 21000, 25000, 30000, 40000, 60000].map((b) => { const x = N.neto(b, FORAL).anual, y = N.neto(b, {}).anual; return [euro(b, 0), signo(x - y), euro(x), euro(y)]; }),
};

/* Bruto a neto, paso a paso, para 25.000 €. */
const p = N.neto(25000, {}), r = N.retencionComun(25000, {});
const cuotaBase = (b) => N.DATOS.irpf.escala.reduce((a, t) => (b > t[0] ? t[1] + (b - t[0]) * t[2] / 100 : a), 0);
T['bruto-neto-pasos'] = {
  headers: ['Paso', 'Cuenta', 'Resultado'],
  rows: [
    ['1. Cotización anual', `25.000 € × ${pct(p.cotizacion.tipo)}`, euro(p.cotizacion.total)],
    ['2. Gastos que se restan', 'Fijos para todo el mundo', euro(r.gastos)],
    ['3. Base de la retención', '25.000 € − cotización − gastos', euro(r.base)],
    ['4. Escala sobre la base', '19 %, 24 % y 30 % por tramos', euro(cuotaBase(r.base))],
    ['5. Escala sobre el mínimo personal', `${euro(r.minimo, 0)} × 19 %`, euro(cuotaBase(r.minimo))],
    ['6. Retención del año', 'Paso 4 − paso 5', euro(r.cuota)],
    ['7. Tipo de la nómina', 'Retención ÷ 25.000 €, dos decimales', pct(r.tipo)],
    ['8. Neto al año', '25.000 € − cotización − IRPF', euro(p.anual)],
  ],
};

/* Finanzas. */
const cuota = (c, tipo, meses) => { const i = tipo / 1200; return i ? c * i / (1 - Math.pow(1 + i, -meses)) : c / meses; };
const PRESTAMO = [100000, 150000, 200000, 250000, 300000];
T.hipoteca = { headers: ['Capital', '20 años', '25 años', '30 años', 'Intereses a 30 años'], rows: PRESTAMO.map((c) => [euro(c, 0), ...[20, 25, 30].map((a) => euro(cuota(c, 3, a * 12))), euro(cuota(c, 3, 360) * 360 - c, 0)]) };
T['hipoteca-tipos'] = { headers: ['Tipo de interés', 'Cuota', 'Intereses totales', 'Diferencia de cuota con el 2 %'], rows: [2, 2.5, 3, 3.5, 4].map((t) => { const q = cuota(200000, t, 300); return [pct(t), euro(q), euro(q * 300 - 200000, 0), signo(q - cuota(200000, 2, 300))]; }) };
T.prestamo = { headers: ['Importe', '2 años', '4 años', '6 años', 'Intereses a 6 años'], rows: [3000, 6000, 10000, 15000, 20000].map((c) => [euro(c, 0), ...[2, 4, 6].map((a) => euro(cuota(c, 8, a * 12))), euro(cuota(c, 8, 72) * 72 - c, 0)]) };
const amortizar = (c, tipo, meses, q) => { let s = c, int = 0, m = 0; while (s > 0.005 && m < 2000) { const i = s * tipo / 1200; int += i; s = Math.max(0, s + i - q); m++; } return { int, m }; };
T.amortizacion = {
  headers: ['Amortizas', 'Ahorro quitando años', 'Ahorro bajando cuota', 'Tiempo que quitas', 'Cuota nueva'],
  rows: [5000, 10000, 20000, 30000].map((e) => { const c = 150000, t = 3, m = 240, q = cuota(c, t, m), base = amortizar(c, t, m, q).int, q2 = cuota(c - e, t, m), a = amortizar(c - e, t, m, q2), b = amortizar(c - e, t, m, q); return [euro(e, 0), euro(base - b.int, 0), euro(base - a.int, 0), `${m - b.m} meses`, euro(q2)]; }),
};
const futuro = (ini, mes, r, a) => { const i = Math.pow(1 + r / 100, 1 / 12) - 1; let s = ini; for (let k = 0; k < a * 12; k++) s = s * (1 + i) + mes; return s; };
T.compuesto = { headers: ['Aportación al mes', '10 años', '20 años', '30 años', 'Aportado en 30 años'], rows: [50, 100, 200, 300].map((m) => [euro(m, 0), ...[10, 20, 30].map((a) => euro(futuro(0, m, 5, a), 0)), euro(m * 360, 0)]) };
T['empezar-antes'] = {
  headers: ['Plan', 'Años', 'Dinero que pones', 'Capital final'],
  rows: [['100 € al mes desde los 25', 100, 40], ['200 € al mes desde los 35', 200, 30], ['300 € al mes desde los 45', 300, 20]].map(([t, m, a]) => [t, String(a), euro(m * a * 12, 0), euro(futuro(0, m, 5, a), 0)]),
};
T.comision = { headers: ['Comisión anual', 'Capital a 30 años', 'Lo que se lleva la comisión'], rows: [0, 0.2, 0.5, 1, 1.5, 2].map((k) => { const a = futuro(0, 200, 5, 30), b = futuro(0, 200, 5 - k, 30); return [pct(k), euro(b, 0), euro(a - b, 0)]; }) };
T.ahorro = { headers: ['Meta', 'En 12 meses', 'En 24 meses', 'En 36 meses', 'En 60 meses'], rows: [1000, 3000, 6000, 12000, 30000].map((m) => [euro(m, 0), ...[12, 24, 36, 60].map((k) => euro(m / k))]) };
T.margen = { headers: ['Margen que quieres', 'Precio si te cuesta 10 €', 'Recargo sobre el coste'], rows: [10, 20, 30, 40, 50, 60].map((m) => [pct(m), euro(10 / (1 - m / 100)), pct((1 / (1 - m / 100) - 1) * 100, 1)]) };

/* Creadores. content/tarifas.json guarda las estimaciones en dólares, como las dan las fuentes, y el cambio del Banco Central Europeo.
 * RPM por país: mínimo y máximo de tres estimaciones (Dynamoi, RevenueLab y Lenostube) consultadas en diciembre de 2026.
 * YouTube no publica estas cifras. Los países con un solo valor aparecen en una única fuente.
 * Cada celda va en las dos monedas, {140 a 360|150 a 390}: la página llega en euros y el navegador pone los dólares a quien entra desde América.
 * Los euros se dejan con dos cifras, porque la estimación no da para más. */
const TARIFAS = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'content', 'tarifas.json'), 'utf8'));
const RPM = TARIFAS.youtube;
const tarifa = (dolares, moneda) => (moneda === 'USD' ? dolares : Number((dolares / TARIFAS.cambio.dolares_por_euro).toPrecision(2)));
const doble = (escribe) => { const [euros, dolares] = ['EUR', 'USD'].map(escribe); return euros === dolares ? euros : `{${euros}|${dolares}}`; };
const dinero = (v, moneda) => { const d = Number.isInteger(v) || v >= 100 ? 0 : Math.round(v * 1000) % 10 ? 3 : 2; return new Intl.NumberFormat('es-ES', { style: 'currency', currency: moneda, useGrouping: 'always', minimumFractionDigits: d, maximumFractionDigits: d }).format(v).replace(/\u00a0/g, ' '); };
const sinMoneda = (texto) => texto.replace(/ (€|US\$)$/, '');
const rango = (a, b, moneda) => (a === b ? dinero(a, moneda) : `${sinMoneda(dinero(a, moneda))} a ${dinero(b, moneda)}`);
const centimos = (v) => (v >= 100 ? Math.round(v) : Math.round(v * 100) / 100);
const redondo = (v, cifras = 2) => Number(v.toPrecision(cifras));
const visitas = (v) => (v >= 1e6 && v % 1e5 === 0 ? `${num(v / 1e6, 1)} ${v === 1e6 ? 'millón' : 'millones'}` : num(v, 0));
const rangoVisitas = (a, b) => `${a >= 1e6 ? num(a / 1e6, 1) : visitas(a)} a ${visitas(b)}`;
const gana = (pais, v, moneda) => { const [a, b] = RPM[pais].map((k) => centimos(v / 1000 * tarifa(k, moneda))); return b >= 100 ? rango(Math.round(a), b, moneda) : rango(a, b, moneda); };
const tres = ['México', 'España', 'Estados Unidos'];
T['yt-pais'] = { headers: ['Público de', '1.000 visitas', '100.000 visitas', '1 millón de visitas'], rows: Object.keys(RPM).map((pais) => [pais, ...[1000, 100000, 1e6].map((v) => doble((m) => sinMoneda(gana(pais, v, m))))]) };
T['yt-rpm'] = { headers: ['País del público', 'RPM más bajo', 'RPM más alto'], rows: ['Estados Unidos', 'España', 'Chile', 'México', 'Colombia', 'Perú', 'Argentina'].map((pais) => [pais, ...RPM[pais].map((k) => doble((m) => dinero(tarifa(k, m), m)))]) };
T['yt-visitas'] = { headers: ['Visitas', ...tres], rows: [1000, 10000, 50000, 100000, 200000, 500000, 1e6, 2e6, 5e6, 1e7, 1e8].map((v) => [visitas(v), ...tres.map((pais) => doble((m) => sinMoneda(gana(pais, v, m))))]) };
T['yt-metas'] = { headers: ['Quiero ganar', ...tres], rows: [100, 500, 1000, 3000].map((meta) => [doble((m) => dinero(meta, m)), ...tres.map((pais) => doble((m) => { const [a, b] = RPM[pais].map((k) => redondo(meta / tarifa(k, m) * 1000)); return rangoVisitas(b, a); }))]) };
T['yt-canal'] = { headers: ['Público', 'Visitas al mes', 'Ganaría al mes'], rows: (() => {
  const partes = [['México, la mitad', 'México', 150000], ['España, un tercio', 'España', 100000], ['Estados Unidos, el resto', 'Estados Unidos', 50000]];
  const suma = (i, m) => Math.round(partes.reduce((a, [, pais, v]) => a + v / 1000 * tarifa(RPM[pais][i], m), 0));
  return [...partes.map(([t, pais, v]) => [t, num(v, 0), doble((m) => gana(pais, v, m))]), ['Total', num(300000, 0), doble((m) => rango(suma(0, m), suma(1, m), m))]];
})() };
T['yt-requisitos'] = { headers: ['Para cobrar por anuncios', 'Hasta el 31 de enero de 2027', 'Desde el 1 de febrero de 2027'], rows: [
  ['Suscriptores', '1.000', '1.000'], ['Horas de vídeos largos en 365 días', '4.000', '8.000'], ['O visitas de Shorts en 90 días', '10 millones', '20 millones'],
  ['Visitas de Shorts en 90 días para cobrar los Shorts', 'Sin mínimo', '10 millones']] };
T['shorts-ingresos'] = { headers: ['Visitas', ...['bajo', 'medio', 'alto'].map((nombre, i) => `RPM ${nombre} (${doble((m) => sinMoneda(dinero(tarifa(TARIFAS.shorts[i], m), m)))})`)], rows: [1000, 10000, 100000, 1e6, 3e6, 1e7, 1e8].map((v) => [visitas(v), ...TARIFAS.shorts.map((k) => doble((m) => sinMoneda(dinero(centimos(v / 1000 * tarifa(k, m)), m))))]) };
/* Ejemplos con cifras inventadas: son las mismas en las dos monedas. */
const igual = (v) => doble((m) => dinero(v, m));
T['cpm-a-rpm'] = { headers: ['CPM', '400 anuncios por cada 1.000 visitas', '700 anuncios', '1.000 anuncios'], rows: [2, 5, 8, 12].map((c) => [igual(c), ...[400, 700, 1000].map((n) => igual(Math.round(c * n * 0.055) / 100))]) };
T['cpm-dos-canales'] = { headers: ['', 'Canal A', 'Canal B'], rows: [
  ['CPM', igual(12), igual(5)], ['Anuncios por cada 1.000 visitas', '300', '900'],
  ['Pagan los anunciantes', igual(3.6), igual(4.5)], ['Le queda al canal (55 %)', igual(1.98), igual(2.48)]] };
T['rpm-paso'] = { headers: ['Paso', 'Cuenta', 'Resultado'], rows: [
  ['CPM', `${igual(30)} ÷ 6.000 anuncios × 1.000`, igual(5)], ['Parte del canal', `55 % de ${igual(30)}`, igual(16.5)], ['RPM', `${igual(16.5)} ÷ 10.000 visitas × 1.000`, igual(1.65)]] };
T['rpm-casos'] = {
  headers: ['Mes 1 → mes 2', 'Cambio total', 'Por las visitas', 'Por el RPM'],
  rows: [[20000, 80, 30000, 90], [40000, 120, 30000, 120], [50000, 200, 50000, 175]].map(([v1, e1, v2, e2]) => {
    const r1 = e1 / v1 * 1000, r2 = e2 / v2 * 1000, con = (x) => doble((m) => `${Math.abs(x) < 0.005 ? '' : x < 0 ? '−' : '+'}${dinero(Math.round(Math.abs(x) * 100) / 100, m)}`);
    return [`${num(v1, 0)} visitas y ${igual(e1)} → ${num(v2, 0)} visitas y ${igual(e2)}`, con(e2 - e1), con((v2 - v1) / 1000 * r1), con((r2 - r1) * v2 / 1000)];
  }),
};
T['shorts-canales'] = { headers: ['Canal', 'Visitas válidas en 90 días', '¿Cobra los Shorts?', 'Al mes'], rows: [['El pequeño', 2e6], ['El que llega justo', 12e6], ['El grande', 45e6]].map(([t, v]) => [t, visitas(v), v >= 1e7 ? 'Sí' : 'No', doble((m) => dinero(v >= 1e7 ? v / 1000 * tarifa(TARIFAS.shorts[1], m) / 3 : 0, m))]) };
T['shorts-o-largos'] = { headers: ['Formato', 'Visitas que necesitas'], rows: [['Shorts', [TARIFAS.shorts[0], TARIFAS.shorts[2]]], ...['España', 'México'].map((pais) => [`Vídeo largo, público de ${pais}`, RPM[pais]])].map(([formato, tarifas]) => [formato, doble((m) => { const [a, b] = tarifas.map((k) => redondo(100 / tarifa(k, m) * 1000)); return rangoVisitas(b, a); })]) };
T['pago-redes'] = { headers: ['Red', 'Por 1.000 visitas', 'Quién lo cobra'], rows: [
  ['YouTube, vídeos largos', doble((m) => rango(tarifa(RPM.Argentina[0], m), tarifa(RPM.España[1], m), m)), 'Canales dentro del programa, con público en español'],
  ['TikTok', doble((m) => rango(tarifa(TARIFAS.tiktok[0], m), tarifa(TARIFAS.tiktok[2], m), m)), 'Cuentas de ocho países, entre ellos México'],
  ['YouTube, Shorts', doble((m) => rango(tarifa(TARIFAS.shorts[0], m), tarifa(TARIFAS.shorts[2], m), m)), 'Desde febrero de 2027, canales con 10 millones de visitas en 90 días'], ['Instagram', igual(0), 'Nadie']] };
const conRpm = (k) => doble((m) => `RPM de ${dinero(tarifa(k, m), m)}`);
T['tiktok-ingresos'] = { headers: ['Visitas válidas', conRpm(TARIFAS.tiktok[0]), conRpm(TARIFAS.tiktok[2])], rows: [1000, 10000, 100000, 500000, 1e6, 1e7].map((v) => [visitas(v), ...[0, 2].map((i) => doble((m) => dinero(centimos(v / 1000 * tarifa(TARIFAS.tiktok[i], m)), m)))]) };
T['tiktok-meses'] = { headers: ['Mes', 'Recompensa', 'Visitas válidas', 'RPM'], rows: [['Enero', 180, 300000], ['Febrero', 200, 500000], ['Marzo', 210, 350000]].map(([t, e, v]) => [t, igual(e), num(v, 0), igual(Math.round(e / v * 100000) / 100)]) };
T['tiktok-objetivo'] = { headers: ['Quiero ganar al mes', ...TARIFAS.tiktok.map(conRpm)], rows: [50, 100, 300, 500].map((e) => [igual(e), ...TARIFAS.tiktok.map((k) => doble((m) => num(redondo(e / tarifa(k, m) * 1000, 3), 0)))]) };
T['tiktok-interacciones'] = { headers: ['Visitas del vídeo', '1 %', '3 %', '5 %', '10 %'], rows: [1000, 10000, 50000, 100000, 1e6].map((v) => [visitas(v), ...[1, 3, 5, 10].map((k) => num(v * k / 100, 0))]) };

T['instagram-interacciones'] = { headers: ['Seguidores', '0,5 %', '1 %', '3 %', '5 %'], rows: [500, 1000, 5000, 10000, 50000, 100000].map((v) => [num(v, 0), ...[0.5, 1, 3, 5].map((k) => num(v * k / 100, 0))]) };
T['ig-medias'] = { headers: ['Quién lo mide', 'Qué cuentas', 'Sobre qué se calcula', 'Resultado'], rows: [
  ['Socialinsider, tercer trimestre de 2026', 'Marcas', 'Seguidores', '0,45 %'], ['Quid (Rival IQ), informe de 2026', 'Marcas', 'Seguidores', '0,30 %'], ['Buffer, diciembre de 2026', 'Usuarios de Buffer', 'Alcance o visualizaciones', '4 %']] };
T['ig-comentarios'] = { headers: ['Tus seguidores', 'Reel', 'Carrusel', 'Foto'], rows: [['1.000 a 5.000', '3', '2', '1'], ['5.000 a 10.000', '6', '4', '1'], ['10.000 a 50.000', '12', '10', '4'], ['50.000 a 100.000', '22', '15', '10'], ['100.000 a 1 millón', '60', '40', '38']] };
T['ig-abreviadas'] = { headers: ['Instagram enseña', 'Son'], rows: [['1,5 mil', 1500], ['4,8 mil', 4800], ['10 mil', 10000], ['15,7 mil', 15700], ['120 mil', 120000], ['1 M', 1e6], ['2,3 M', 2.3e6]].map(([t, v]) => [t, num(v, 0)]) };
T['ig-modelo'] = { headers: ['Semanas (x)', 'Cuenta', 'Seguidores (y)'], rows: [0, 1, 4, 8, 10, 12].map((x) => [String(x), `50 × ${x} + 200`, num(50 * x + 200, 0)]) };
T['ig-limites'] = { headers: ['Dónde', 'Cabe'], rows: [['Biografía', '150 caracteres'], ['Nombre', '64 caracteres'], ['Nombre de usuario', '30 caracteres'], ['Pie de foto o de Reel', '2.200 caracteres'], ['Lo que se lee antes de «más»', 'Unos 125 caracteres'], ['Hashtags por publicación', '5']] };
T['ig-tarifas'] = { headers: ['Seguidores', 'Por una publicación'], rows: [['500 a 10.000', '10 a 100 €'], ['10.000 a 50.000', '100 a 500 €'], ['50.000 a 100.000', '500 a 5.000 €'], ['100.000 a 500.000', '5.000 a 10.000 €'], ['Más de 500.000', 'Más de 10.000 €']] };
/* Instagram paga 0,01 dólares por Estrella: en euros es lo que sale al cambio. */
T['ig-estrellas'] = { headers: ['Estrellas que recibes', '{Cobras, al cambio|Cobras}'], rows: [100, 1000, 2500, 10000].map((v) => [num(v, 0), doble((m) => dinero(tarifa(v / 100, m), m))]) };
const letra = (texto, mayus, minus, cifras) => Array.from(texto.normalize('NFD')).map((c) => { const k = c.codePointAt(0); return k >= 65 && k <= 90 ? String.fromCodePoint(mayus + k - 65) : k >= 97 && k <= 122 ? String.fromCodePoint(minus + k - 97) : cifras && k >= 48 && k <= 57 ? String.fromCodePoint(cifras + k - 48) : c; }).join('').normalize('NFC');
T['ig-letras'] = { headers: ['Letra', 'Así queda', 'Números'], rows: [
  ['Negrita', letra('Mañana, 20 % menos', 0x1D5D4, 0x1D5EE, 0x1D7EC), 'Sí'], ['Cursiva', letra('Mañana, acción', 0x1D608, 0x1D622), 'No'], ['Letra ligada', letra('Mañana, acción', 0x1D4D0, 0x1D4EA), 'No'],
  ['Gótica', letra('Mañana, acción', 0x1D56C, 0x1D586), 'No'], ['Máquina de escribir', letra('Mañana, 20 h', 0x1D670, 0x1D68A, 0x1D7F6), 'Sí'], ['Tachada', Array.from('Antes 30 €').map((c) => (c === ' ' ? c : `${c}\u0336`)).join(''), 'Sí']] };
T['ig-invisibles'] = { headers: ['Carácter', 'Código', 'Qué hace'], rows: [
  ['Braille en blanco', 'U+2800', 'Ocupa como una letra. Es el que copia esta página.'], ['Relleno hangul', 'U+3164', 'También ocupa. Algunas apps lo cuentan como letra.'],
  ['Espacio duro', 'U+00A0', 'Un espacio normal que no se parte al cambiar de línea.'], ['Espacio de ancho cero', 'U+200B', 'No ocupa nada. Muchas apps lo borran al pegar.']] };
T['medidas-redes'] = { headers: ['Dónde', 'Píxeles', 'Forma'], rows: [
  ['Instagram, publicación vertical', '1080 × 1350', '4:5'], ['Instagram, publicación cuadrada', '1080 × 1080', '1:1'], ['Instagram, historia o Reel', '1080 × 1920', '9:16'], ['Instagram, foto de perfil', '320 × 320', '1:1'],
  ['YouTube, miniatura', '1280 × 720', '16:9'], ['YouTube, cabecera del canal', '2560 × 1440', '16:9'], ['TikTok, vídeo', '1080 × 1920', '9:16']] };
T['youtube-horas'] = { headers: ['Minutos vistos de media', 'Visitas para 4.000 h', 'Visitas para 8.000 h', 'Visitas al mes para 8.000 h en un año'], rows: [2, 3, 4, 5, 6, 8, 10].map((m) => [`${m} min`, num(Math.ceil(4000 * 60 / m), 0), num(Math.ceil(8000 * 60 / m), 0), num(Math.ceil(8000 * 60 / m / 12), 0)]) };

T['amortizacion-momento'] = {
  headers: ['Años que quedan', 'Cuota', 'Intereses que ahorras', 'Tiempo que quitas'],
  rows: [25, 20, 15, 10, 5].map((a) => { const c = 100000, t = 3, m = a * 12, q = cuota(c, t, m), base = amortizar(c, t, m, q), b = amortizar(c - 10000, t, m, q); return [`${a} años`, euro(q), euro(base.int - b.int, 0), `${base.m - b.m} meses`]; }),
};
T.descuento = {
  headers: ['Descuento', 'Precio', 'Beneficio por unidad', 'Margen que queda', 'Ventas de más para ganar lo mismo'],
  rows: [0, 5, 10, 15, 20].map((d) => { const precio = 14.29 * (1 - d / 100), b = precio - 10; return [pct(d), euro(precio), euro(b), pct(b / precio * 100, 1), d ? `+${pct((4.29 / b - 1) * 100, 0)}` : '—']; }),
};
T.iva = { headers: ['Precio sin IVA', 'Con el 4 %', 'Con el 10 %', 'Con el 21 %'], rows: [10, 25, 50, 100, 250, 1000].map((p) => [euro(p), ...[4, 10, 21].map((i) => euro(p * (1 + i / 100)))]) };

T['instagram-ritmo'] = { headers: ['De → a', 'En 3 meses', 'En 6 meses', 'En 12 meses'], rows: [[500, 1000], [1000, 5000], [5000, 10000], [10000, 25000], [25000, 50000]].map(([a, b]) => [`${num(a, 0)} → ${num(b, 0)}`, ...[90, 180, 365].map((d) => num((b - a) / d, 1))]) };
T['instagram-porcentaje'] = { headers: ['Crecimiento al mes', 'Meses para duplicar', 'Meses para pasar de 1.000 a 10.000'], rows: [2, 5, 10, 15, 20].map((p) => [pct(p), ...[2, 10].map((k) => num(Math.ceil(Math.log(k) / Math.log(1 + p / 100)), 0))]) };
T['instagram-cuentas'] = { headers: ['', 'Cuenta A', 'Cuenta B'], rows: [
  ['Al empezar el mes', num(2000, 0), num(40000, 0)], ['Al terminar', num(2500, 0), num(40500, 0)],
  ['Seguidores ganados', '+500', '+500'], ['Al día', num(500 / 30, 1), num(500 / 30, 1)], ['Crecimiento', pct(25), pct(1.25)]] };
T['roas-margen'] = { headers: ['Tu margen', 'ROAS para no perder', 'Ganas o pierdes con ROAS 4'], rows: [20, 30, 40, 50, 60, 70].map((m) => [pct(m), num(100 / m), signo(4000 * m / 100 - 1000, 0)]) };
T['clientes-grupos'] = {
  headers: ['Grupo', 'Beneficio por cliente', 'Clientes', 'Ingresos', 'Costes directos', 'Captación'],
  rows: [['Habituales', 40, 16000, 5000, 0], ['Nuevos', 60, 14000, 7000, 3000], ['Todos', 100, 30000, 12000, 3000]].map(([g, n, i, c, a]) => [g, euro((i - c - a) / n), num(n, 0), euro(i, 0), euro(c, 0), euro(a, 0)]),
};

T['hipoteca-sueldo'] = {
  headers: ['Hipoteca', 'Bruto al año', 'Neto al mes', 'Cuota'],
  rows: [100000, 150000, 200000, 250000, 300000].map((c) => { const q = cuota(c, 3, 300), n = q / 0.35; return [euro(c, 0), euro(Math.ceil(N.brutoDesdeNeto(n * 12, { pagas: 12 }) / 100) * 100, 0), euro(n, 0), euro(q)]; }),
};
T['comision-amortizar'] = { headers: ['Hipoteca', 'Cuándo', 'Tope', 'Por 10.000 €'], rows: [
  ['Tipo fijo', 'Primeros 10 años', pct(2), euro(200, 0)], ['Tipo fijo', 'Después', pct(1.5), euro(150, 0)],
  ['Tipo variable, opción A', 'Primeros 3 años', pct(0.25), euro(25, 0)], ['Tipo variable, opción B', 'Primeros 5 años', pct(0.15), euro(15, 0)],
  ['Tipo variable', 'Después', pct(0), euro(0, 0)]] };
const tae = (c, tipo, meses, comision) => { const q = cuota(c, tipo, meses), recibe = c * (1 - comision / 100); let a = 0, b = 0.1; for (let k = 0; k < 200; k++) { const i = (a + b) / 2, v = q * (1 - Math.pow(1 + i, -meses)) / i; if (v > recibe) a = i; else b = i; } return (Math.pow(1 + (a + b) / 2, 12) - 1) * 100; };
T['prestamo-tae'] = { headers: ['Comisión de apertura', 'Pagas al empezar', 'TAE'], rows: [0, 1, 2, 3].map((k) => [pct(k), euro(10000 * k / 100, 0), pct(tae(10000, 8, 36, k))]) };
T.caidas = { headers: ['Si el fondo cae', 'Tiene que subir después', '1.000 € se quedan en'], rows: [10, 20, 30, 40, 50].map((d) => [pct(d), pct((1 / (1 - d / 100) - 1) * 100, 1), euro(1000 * (1 - d / 100), 0)]) };

const panel = { inicio: '2023-09-01', fin: '2027-01-31', salarioAnual: 25000, pagas: 14, anuales: 30, disfrutadas: 0 };
const salida = N.finiquito({ ...panel, causa: 'objective' }), improcedente = N.finiquito({ ...panel, causa: 'unfair' });
T['panel-ejemplo'] = { headers: ['Cuándo', 'Qué', 'Importe'], rows: [
  ['Cada mes', 'Lo que paga la empresa, con Seguridad Social', euro(N.costeEmpresa(25000).total / 12)],
  ['Cada mes', 'Lo que llega a la cuenta, repartido en 12 meses', euro(N.neto(25000, { pagas: 14 }).media)],
  ['Al terminar', 'Finiquito', euro(salida.total)],
  ['Al terminar', 'Indemnización si el despido es objetivo', euro(salida.compensacion.importe)],
  ['Al terminar', 'Indemnización si es improcedente', euro(improcedente.compensacion.importe)]] };

const destino = path.join(__dirname, '..', 'content', 'tablas.json');
const texto = JSON.stringify(T, null, 1) + '\n';
if (process.argv.includes('--comprobar')) {
  if (fs.readFileSync(destino, 'utf8') !== texto) { console.error('content/tablas.json no coincide con el motor. Ejecuta: node scripts/generar_tablas.js'); process.exit(1); }
  console.log(`Tablas comprobadas: ${Object.keys(T).length}.`);
} else {
  fs.writeFileSync(destino, texto);
  console.log(`Tablas escritas: ${Object.keys(T).length}.`);
}

/* Motor de nómina 2027 de Clicivo.
 * Funciones puras, sin acceso a la página: las usan las calculadoras, las tablas
 * de las guías y las pruebas. Cada cifra lleva su norma de referencia.
 */
(function (root) {
  'use strict';

  const DATOS = {
    ejercicio: 2027,
    // Real Decreto 1013/2026, de 18 de noviembre.
    smi: { mes: 1286, anual: 18004, dia: 42.87, hogarHora: 10.06, eventualJornada: 60.88 },
    // Orden de cotización 2027 (texto en audiencia pública, 18-12-2026), RD-ley 46/2026
    // y disposiciones transitorias 42.ª y 43.ª de la Ley General de la Seguridad Social.
    cotizacion: {
      topeMes: 5341.20,
      trabajador: { comunes: 4.70, desempleoIndefinido: 1.55, desempleoTemporal: 1.60, formacion: 0.10, mei: 0.17 },
      empresa: { comunes: 23.60, desempleoIndefinido: 5.50, desempleoTemporal: 6.70, fogasa: 0.20, formacion: 0.60, mei: 0.83 },
      solidaridad: [
        { hasta: 1.10, trabajador: 0.23, empresa: 1.15 },
        { hasta: 1.50, trabajador: 0.25, empresa: 1.25 },
        { hasta: Infinity, trabajador: 0.29, empresa: 1.46 },
      ],
    },
    // Algoritmo de retenciones 2027 de la Agencia Tributaria (arts. 80 a 86 del Reglamento del IRPF).
    irpf: {
      limites: { 1: [null, 17644, 18694], 2: [17197, 18130, 19262], 3: [15876, 16342, 16867] },
      escala: [[0, 0, 19], [12450, 2365.5, 24], [20200, 4225.5, 30], [35200, 8725.5, 37], [60000, 17901.5, 45], [300000, 125901.5, 47]],
      gastos: 2000,
      minimoPersonal: 5550,
      minimoHijos: [2400, 2700, 4000, 4500],
      minimoMenor3: 2800,
      // Real Decreto-ley 38/2026, de 17 de noviembre.
      reduccionSmi: { importe: 1033.58, desde: 18004, hasta: 23171.89, coeficiente: 0.2 },
    },
    // Decretos Forales 134/2025 (Bizkaia), 27/2025 (Gipuzkoa) y 42/2025 (Araba). La tabla es la misma.
    foral: {
      ejercicioTabla: 2026,
      filas: [
        [20000, 0, 0, 0, 0, 0, 0, 0], [20510, 7, 5, 3, 0, 0, 0, 0], [21300, 8, 6, 4, 1, 0, 0, 0],
        [22150, 9, 7, 5, 2, 0, 0, 0], [23220, 10, 9, 7, 4, 0, 0, 0], [24050, 11, 10, 8, 5, 1, 0, 0],
        [25410, 12, 11, 9, 6, 3, 0, 0], [27440, 13, 12, 10, 7, 4, 0, 0], [29790, 14, 13, 11, 9, 6, 2, 0],
        [32610, 15, 14, 13, 10, 8, 4, 0], [36350, 16, 15, 14, 12, 9, 6, 0], [40670, 17, 16, 15, 13, 11, 8, 0],
        [44560, 18, 17, 16, 15, 13, 10, 2], [48060, 19, 18, 17, 16, 14, 12, 4], [52020, 20, 19, 18, 17, 15, 13, 7],
        [56780, 21, 20, 20, 18, 17, 15, 9], [61820, 22, 21, 21, 20, 18, 16, 11], [65710, 23, 22, 22, 21, 19, 18, 12],
        [70080, 24, 23, 23, 22, 21, 19, 14], [75020, 25, 25, 24, 23, 22, 20, 16], [80730, 26, 26, 25, 24, 23, 22, 17],
        [86770, 27, 27, 26, 25, 24, 23, 19], [92190, 28, 28, 27, 26, 25, 24, 21], [98350, 29, 29, 28, 27, 27, 25, 22],
        [105380, 30, 30, 29, 29, 28, 27, 23], [113180, 31, 31, 30, 30, 29, 28, 25], [122030, 32, 32, 31, 31, 30, 29, 26],
        [132200, 33, 33, 32, 32, 31, 30, 28], [144140, 34, 34, 33, 33, 32, 32, 29], [157300, 35, 35, 34, 34, 33, 33, 31],
        [172280, 36, 36, 36, 35, 35, 34, 32], [190410, 37, 37, 37, 36, 36, 35, 33], [212820, 38, 38, 38, 37, 37, 36, 35],
        [236060, 39, 39, 39, 38, 38, 37, 36], [Infinity, 40, 40, 40, 39, 39, 39, 37],
      ],
    },
  };

  const FORALES = new Set(['bizkaia', 'gipuzkoa', 'araba']);
  const redondear = (v) => Math.round((v + Number.EPSILON) * 100 + 1e-7) / 100;
  const truncar = (v) => Math.floor(v * 100 + 1e-7) / 100;

  function comprobarBruto(bruto) {
    if (!Number.isFinite(bruto) || bruto <= 0) throw new Error('El salario bruto debe ser mayor que cero.');
  }

  function solidaridad(bruto, parte) {
    const { topeMes, solidaridad: tramos } = DATOS.cotizacion;
    const mes = bruto / 12;
    let desde = topeMes, total = 0;
    for (const tramo of tramos) {
      const hasta = topeMes * tramo.hasta;
      if (mes > desde) total += (Math.min(mes, hasta) - desde) * tramo[parte] / 100;
      desde = hasta;
    }
    return total * 12;
  }

  const esTemporal = (contrato) => contrato === 'temporal' || contrato === 'temporal-corto';

  function cotizacionTrabajador(bruto, contrato = 'indefinido') {
    const tipos = DATOS.cotizacion.trabajador;
    const base = Math.min(bruto / 12, DATOS.cotizacion.topeMes) * 12;
    const desempleo = esTemporal(contrato) ? tipos.desempleoTemporal : tipos.desempleoIndefinido;
    const partidas = {
      comunes: base * tipos.comunes / 100,
      desempleo: base * desempleo / 100,
      formacion: base * tipos.formacion / 100,
      mei: base * tipos.mei / 100,
      solidaridad: solidaridad(bruto, 'trabajador'),
    };
    const total = Object.values(partidas).reduce((a, b) => a + b, 0);
    return { base, tipo: tipos.comunes + desempleo + tipos.formacion + tipos.mei, partidas, total };
  }

  function costeEmpresa(bruto, opciones = {}) {
    comprobarBruto(bruto);
    const { contrato = 'indefinido', atep = 1.5 } = opciones;
    const tipos = DATOS.cotizacion.empresa;
    const base = Math.min(bruto / 12, DATOS.cotizacion.topeMes) * 12;
    const desempleo = esTemporal(contrato) ? tipos.desempleoTemporal : tipos.desempleoIndefinido;
    const partidas = {
      comunes: base * tipos.comunes / 100,
      desempleo: base * desempleo / 100,
      fogasa: base * tipos.fogasa / 100,
      formacion: base * tipos.formacion / 100,
      mei: base * tipos.mei / 100,
      accidentes: base * atep / 100,
      solidaridad: solidaridad(bruto, 'empresa'),
    };
    const cotizacion = Object.values(partidas).reduce((a, b) => a + b, 0);
    const tipo = tipos.comunes + desempleo + tipos.fogasa + tipos.formacion + tipos.mei + atep;
    return { base, tipo, partidas, cotizacion, total: bruto + cotizacion };
  }

  function escala(base) {
    let fila = DATOS.irpf.escala[0];
    for (const tramo of DATOS.irpf.escala) if (base > tramo[0]) fila = tramo;
    return fila[1] + (Math.max(0, base) - fila[0]) * fila[2] / 100;
  }

  function reduccionTrabajo(neto) {
    if (neto <= 14852) return 7302;
    if (neto <= 17673.52) return redondear(7302 - 1.75 * (neto - 14852));
    if (neto < 19747.5) return redondear(2364.34 - 1.14 * (neto - 17673.52));
    return 0;
  }

  function reduccionSmi(bruto) {
    const r = DATOS.irpf.reduccionSmi;
    if (bruto <= r.desde) return r.importe;
    if (bruto < r.hasta) return r.importe - r.coeficiente * (bruto - r.desde);
    return 0;
  }

  /* situacion: 1 = monoparental con hijos; 2 = cónyuge con rentas de hasta 1.500 €; 3 = resto. */
  function retencionComun(bruto, opciones = {}) {
    comprobarBruto(bruto);
    const datos = DATOS.irpf;
    const hijos = Math.max(0, Math.floor(opciones.hijos || 0));
    const menores3 = Math.min(hijos, Math.max(0, Math.floor(opciones.menores3 || 0)));
    let situacion = Number(opciones.situacion) || 3;
    if (situacion === 1 && hijos === 0) situacion = 3;
    const entero = situacion === 1 || opciones.hijosEnteros ? 1 : 0.5;
    const contrato = opciones.contrato || 'indefinido';
    const minimoTipo = contrato === 'temporal-corto' ? 2 : 0;
    const cotizacion = cotizacionTrabajador(bruto, contrato).total;
    const limite = datos.limites[situacion][Math.min(hijos, 2)];

    const rendimiento = Math.max(0, bruto - cotizacion);
    const reduccion = reduccionTrabajo(rendimiento);
    const gastos = Math.min(datos.gastos, rendimiento);
    const base = Math.max(0, rendimiento - gastos - reduccion - (hijos > 2 ? 600 : 0));
    let minimoHijos = 0;
    for (let i = 0; i < hijos; i++) minimoHijos += datos.minimoHijos[Math.min(i, 3)] * entero;
    const edad = opciones.edad === '75' ? 2550 : opciones.edad === '65' ? 1150 : 0;
    const minimo = datos.minimoPersonal + edad + redondear(minimoHijos) + redondear(menores3 * datos.minimoMenor3 * entero);

    let cuota = 0;
    if (bruto > limite) {
      cuota = Math.max(0, escala(base) - escala(minimo) - reduccionSmi(bruto));
      if (bruto <= 35200) cuota = Math.min(cuota, (bruto - limite) * 0.43);
    }
    const tipo = Math.max(minimoTipo, truncar(cuota / bruto * 100));
    return { tipo, importe: redondear(bruto * tipo / 100), base, minimo, limite, reduccion, gastos, reduccionSmi: reduccionSmi(bruto), cuota };
  }

  function filaForal(bruto) {
    return DATOS.foral.filas.findIndex((fila) => bruto <= fila[0]);
  }

  function retencionForal(bruto, opciones = {}) {
    comprobarBruto(bruto);
    const hijos = Math.min(6, Math.max(0, Math.floor(opciones.hijos || 0)));
    const minimoTipo = opciones.contrato === 'temporal-corto' ? 2 : 0;
    const tipo = Math.max(minimoTipo, DATOS.foral.filas[filaForal(bruto)][hijos + 1]);
    return { tipo, importe: redondear(bruto * tipo / 100) };
  }

  function retencion(bruto, opciones = {}) {
    if (opciones.territorio === 'manual') {
      const tipo = Number(opciones.tipoManual) || 0;
      if (tipo < 0 || tipo >= 100) throw new Error('El porcentaje de IRPF debe estar entre 0 y 99.');
      return { tipo, importe: redondear(bruto * tipo / 100) };
    }
    return FORALES.has(opciones.territorio) ? retencionForal(bruto, opciones) : retencionComun(bruto, opciones);
  }

  function neto(bruto, opciones = {}) {
    comprobarBruto(bruto);
    const pagas = Number(opciones.pagas) === 12 ? 12 : 14;
    const cotizacion = cotizacionTrabajador(bruto, opciones.contrato);
    const irpf = retencion(bruto, opciones);
    const otras = Number(opciones.otras) || 0;
    const anual = bruto - cotizacion.total - irpf.importe - otras;
    const paga = bruto / pagas;
    const mensual = paga * (1 - irpf.tipo / 100) - (cotizacion.total + otras) / 12;
    return { bruto, anual, pagas, cotizacion, irpf, mensual, extra: pagas === 14 ? paga * (1 - irpf.tipo / 100) : 0, media: anual / 12 };
  }

  /* En las tablas forales, pasar de fila cambia el porcentaje de todo el sueldo. */
  function saltoForal(bruto, opciones = {}) {
    if (!FORALES.has(opciones.territorio)) return null;
    const fila = filaForal(bruto);
    if (fila <= 0) return null;
    const limite = DATOS.foral.filas[fila - 1][0];
    const actual = neto(bruto, opciones).anual, anterior = neto(limite, opciones).anual;
    return anterior > actual + 0.5 ? { limite, diferencia: anterior - actual } : null;
  }

  /* Primer bruto anual que alcanza el neto pedido. Avanza por tramos porque las
   * tablas forales no crecen de forma continua. */
  function brutoDesdeNeto(objetivo, opciones = {}) {
    if (!Number.isFinite(objetivo) || objetivo <= 0) throw new Error('El neto debe ser mayor que cero.');
    const paso = 100;
    let bajo = Math.max(1, Math.floor(objetivo / paso) * paso);
    while (neto(bajo, opciones).anual >= objetivo && bajo > paso) bajo -= paso;
    let alto = bajo;
    while (neto(alto, opciones).anual < objetivo) {
      alto += paso;
      if (alto > 5000000) throw new Error('No se puede alcanzar ese neto con los datos indicados.');
    }
    bajo = Math.max(1, alto - paso);
    for (let i = 0; i < 40; i++) {
      const medio = (bajo + alto) / 2;
      if (neto(medio, opciones).anual >= objetivo) alto = medio; else bajo = medio;
    }
    return redondear(alto);
  }

  const fecha = (texto) => {
    const valor = new Date(`${texto}T00:00:00Z`);
    if (!Number.isFinite(valor.getTime())) throw new Error('Revisa las fechas.');
    return valor;
  };
  const DIA = 86400000;
  const diasEntre = (a, b) => Math.round((b - a) / DIA) + 1;

  /* Meses de servicio: cada mes empezado cuenta entero (art. 56.1 ET y STS de 31-10-2007). */
  function mesesServicio(inicio, fin) {
    const a = fecha(inicio), b = fecha(fin);
    if (b < a) throw new Error('La fecha final debe ser posterior a la inicial.');
    const meses = (b.getUTCFullYear() - a.getUTCFullYear()) * 12 + b.getUTCMonth() - a.getUTCMonth();
    return meses + (b.getUTCDate() >= a.getUTCDate() ? 1 : 0);
  }

  function indemnizacion({ tipo, inicio, fin, salarioAnual }) {
    comprobarBruto(salarioAnual);
    const diario = salarioAnual / 365;
    if (tipo === 'temporary') {
      // Art. 49.1.c ET: parte proporcional de doce días de salario por año.
      const dias = diasEntre(fecha(inicio), fecha(fin)) * 12 / 365;
      return { diario, meses: mesesServicio(inicio, fin), dias, importe: diario * dias, tramos: [], tope: null };
    }
    const meses = mesesServicio(inicio, fin);
    if (tipo === 'objective') {
      const dias = Math.min(meses * 20 / 12, 360);
      return { diario, meses, dias, importe: diario * dias, tramos: [], tope: meses * 20 / 12 > 360 ? 360 : null };
    }
    if (inicio >= '2012-02-12') {
      const dias = Math.min(meses * 33 / 12, 720);
      return { diario, meses, dias, importe: diario * dias, tramos: [], tope: meses * 33 / 12 > 720 ? 720 : null };
    }
    // Disposición transitoria undécima del Estatuto de los Trabajadores.
    const finPrimero = fin < '2012-02-11' ? fin : '2012-02-11';
    const primero = mesesServicio(inicio, finPrimero);
    const segundo = fin > '2012-02-11' ? mesesServicio('2012-02-12', fin) : 0;
    const diasPrimero = primero * 45 / 12, diasSegundo = segundo * 33 / 12;
    const tope = diasPrimero > 720 ? Math.min(diasPrimero, 1260) : 720;
    const dias = Math.min(diasPrimero + diasSegundo, tope);
    return {
      diario, meses: primero + segundo, dias, importe: diario * dias,
      tramos: [{ meses: primero, dias: diasPrimero }, { meses: segundo, dias: diasSegundo }],
      tope: diasPrimero + diasSegundo > tope ? tope : null,
    };
  }

  function vacaciones({ inicio, fin, anuales, disfrutadas = 0 }) {
    const b = fecha(fin), a = fecha(inicio);
    if (b < a) throw new Error('La fecha final debe ser posterior a la inicial.');
    const enero = new Date(Date.UTC(b.getUTCFullYear(), 0, 1));
    const desde = a > enero ? a : enero;
    const diasAnio = diasEntre(enero, new Date(Date.UTC(b.getUTCFullYear(), 11, 31)));
    const trabajados = diasEntre(desde, b);
    const generadas = anuales * trabajados / diasAnio;
    return { trabajados, generadas, pendientes: generadas - disfrutadas };
  }

  function pagasExtra({ inicio, fin, paga, devengo }) {
    const a = fecha(inicio), b = fecha(fin), anio = b.getUTCFullYear();
    const parte = (desdeNatural, hastaNatural) => {
      const desde = a > desdeNatural ? a : desdeNatural;
      if (b < desde) return 0;
      return paga * diasEntre(desde, b < hastaNatural ? b : hastaNatural) / diasEntre(desdeNatural, hastaNatural);
    };
    const dia = (y, m, d) => new Date(Date.UTC(y, m, d));
    if (devengo === 'semestral') {
      return b.getUTCMonth() < 6
        ? { verano: parte(dia(anio, 0, 1), dia(anio, 5, 30)), navidad: 0 }
        : { verano: 0, navidad: parte(dia(anio, 6, 1), dia(anio, 11, 31)) };
    }
    const verano = b.getUTCMonth() < 6
      ? parte(dia(anio - 1, 6, 1), dia(anio, 5, 30))
      : parte(dia(anio, 6, 1), dia(anio + 1, 5, 30));
    return { verano, navidad: parte(dia(anio, 0, 1), dia(anio, 11, 31)) };
  }

  function finiquito({ inicio, fin, salarioAnual, pagas = 14, anuales = 30, disfrutadas = 0, devengo = 'anual', preaviso = 0, otros = 0, causa = 'ninguna' }) {
    comprobarBruto(salarioAnual);
    const a = fecha(inicio), b = fecha(fin);
    if (b < a) throw new Error('La fecha final debe ser posterior a la inicial.');
    const mensual = salarioAnual / Number(pagas);
    const primeroMes = new Date(Date.UTC(b.getUTCFullYear(), b.getUTCMonth(), 1));
    const ultimoMes = new Date(Date.UTC(b.getUTCFullYear(), b.getUTCMonth() + 1, 0));
    const diasMes = diasEntre(a > primeroMes ? a : primeroMes, b);
    const completo = diasMes === diasEntre(primeroMes, ultimoMes);
    const salario = completo ? mensual : mensual / 30 * Math.min(30, diasMes);
    const vac = vacaciones({ inicio, fin, anuales, disfrutadas });
    // Treinta días naturales de vacaciones equivalen a una mensualidad.
    const importeVacaciones = mensual * vac.pendientes / anuales;
    const extra = Number(pagas) === 14 ? pagasExtra({ inicio, fin, paga: mensual, devengo }) : { verano: 0, navidad: 0 };
    const importePreaviso = salarioAnual / 365 * preaviso;
    const total = salario + importeVacaciones + extra.verano + extra.navidad + importePreaviso + otros;
    const compensacion = causa === 'ninguna' ? null : indemnizacion({ tipo: causa, inicio, fin, salarioAnual });
    return { mensual, diasMes, salario, vacaciones: vac, importeVacaciones, extra, importePreaviso, otros, total, compensacion, totalConIndemnizacion: total + (compensacion ? compensacion.importe : 0) };
  }

  const api = {
    DATOS, FORALES, cotizacionTrabajador, costeEmpresa, retencionComun, retencionForal, retencion, neto,
    brutoDesdeNeto, saltoForal, mesesServicio, indemnizacion, vacaciones, pagasExtra, finiquito,
  };
  root.ClicivoNomina = api;
  if (typeof module === 'object' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);

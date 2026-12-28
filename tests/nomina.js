'use strict';
/* Casos de control del motor de nómina de 2027. */
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const path = require('node:path');
const N = require('../src/assets/nomina.js');
const cerca = (a, b, margen = 0.005) => assert.ok(Math.abs(a - b) <= margen, `${a} != ${b}`);

// La cuota del salario mínimo antes de la rebaja es la cifra que fija el RD-ley 38/2026.
const smi = N.retencionComun(18004, {});
cerca((smi.base - smi.minimo) * 0.19, 1033.58);
assert.equal(smi.tipo, 0);

// Tipos de retención publicados para 2027: sin hijos / cónyuge sin rentas y dos hijos a medias / monoparental con un hijo.
const PUBLICADOS = {
  20000: [7.03, 1.58, 4.75], 22000: [11.56, 5.35, 8.51], 25000: [14.08, 9.86, 12.26], 28000: [15.58, 13.41, 13.95], 30000: [16.41, 14.79, 14.89],
  35000: [18.07, 16.69, 16.77], 40000: [19.35, 18.14, 18.21], 45000: [21.04, 19.97, 20.03], 50000: [22.4, 21.43, 21.48], 60000: [24.43, 23.62, 23.67],
};
for (const [bruto, [a, b, c]] of Object.entries(PUBLICADOS)) {
  assert.equal(N.retencionComun(Number(bruto), {}).tipo, a, bruto);
  assert.equal(N.retencionComun(Number(bruto), { situacion: 2, hijos: 2 }).tipo, b, bruto);
  assert.equal(N.retencionComun(Number(bruto), { situacion: 1, hijos: 1 }).tipo, c, bruto);
}
assert.equal(N.retencionComun(18004, { contrato: 'temporal-corto' }).tipo, 2);

// Tablas forales: límites de fila y mínimo de los contratos cortos.
assert.equal(N.retencionForal(20000, {}).tipo, 0);
assert.equal(N.retencionForal(20000.01, {}).tipo, 7);
assert.equal(N.retencionForal(35000, { hijos: 2 }).tipo, 14);
assert.equal(N.retencionForal(300000, { hijos: 7 }).tipo, 37);
assert.equal(N.retencionForal(15000, { contrato: 'temporal-corto' }).tipo, 2);
assert.equal(N.saltoForal(20394, { territorio: 'bizkaia' }).limite, 20000);
assert.equal(N.saltoForal(25000, { territorio: 'comun' }), null);

// Cotización y coste.
cerca(N.cotizacionTrabajador(25000).total, 1630);
cerca(N.costeEmpresa(25000, {}).total, 33057.5);
cerca(N.cotizacionTrabajador(120000).partidas.solidaridad, 12 * (534.12 * 0.0023 + 2136.48 * 0.0025 + (10000 - 8011.8) * 0.0029));

// De neto a bruto y vuelta.
for (const territorio of ['comun', 'bizkaia']) for (const objetivo of [15000, 19000, 24000, 45000]) {
  const bruto = N.brutoDesdeNeto(objetivo, { territorio });
  cerca(N.neto(bruto, { territorio }).anual, objetivo, 1);
}

// Formulario del Consejo General del Poder Judicial, consultado el 28-12-2026.
const a = { inicio: '2023-01-10', fin: '2026-12-27', salarioAnual: 24000 }, b = { inicio: '2008-03-15', fin: '2026-12-27', salarioAnual: 30000 };
cerca(N.indemnizacion({ tipo: 'unfair', ...a }).importe, 8679.45);
cerca(N.indemnizacion({ tipo: 'objective', ...a }).importe, 5260.27);
cerca(N.indemnizacion({ tipo: 'temporary', ...a }).importe, 3130.22);
cerca(N.indemnizacion({ tipo: 'unfair', ...b }).importe, 54945.21);
cerca(N.indemnizacion({ tipo: 'objective', ...b }).importe, 29589.04);

// Finiquito: un año completo genera todas las vacaciones y las dos pagas.
const anio = N.finiquito({ inicio: '2027-01-01', fin: '2027-12-31', salarioAnual: 28000, devengo: 'semestral', disfrutadas: 30 });
cerca(anio.salario, 2000); cerca(anio.importeVacaciones, 0); cerca(anio.extra.navidad, 2000);
assert.throws(() => N.finiquito({ inicio: '2027-02-01', fin: '2027-01-01', salarioAnual: 20000 }), /posterior/);

execFileSync(process.execPath, [path.join(__dirname, '..', 'scripts', 'generar_tablas.js'), '--comprobar'], { stdio: 'pipe' });
console.log('Motor de nómina comprobado.');

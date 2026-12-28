'use strict';
/* Calcula el primer resultado de cada calculadora, con los datos de ejemplo de su formulario, y lo guarda en
 * content/resultados.json. Así la página llega completa y no salta al cargar.
 * Uso: python src/build.py && node scripts/generar_resultados.js && python src/build.py
 *      node scripts/generar_resultados.js --comprobar (falla si el archivo no coincide con las calculadoras)
 */
const fs = require('node:fs');
const path = require('node:path');
const raiz = path.join(__dirname, '..');

// Fecha fija: el navegador pone la de verdad al abrir la página.
const AHORA = Date.parse('2026-12-28T12:00:00Z'), Real = Date;
global.Date = class extends Real { constructor(...partes) { super(...(partes.length ? partes : [AHORA])); } static now() { return AHORA; } };

global.window = global;
global.document = { querySelector:() => null, querySelectorAll:() => [], addEventListener:() => {} };
global.localStorage = { getItem:() => null, setItem:() => {}, removeItem:() => {} };
global.location = { hostname:'localhost', pathname:'/', href:'http://localhost/' };
require('../src/assets/nomina.js');
require('../src/assets/site.js');

const texto = valor => valor.replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
/** Valores con los que se abre el formulario, igual que los leería el navegador. */
function valores(formulario) {
  const datos = {};
  for (const [, tipo, nombre, resto] of formulario.matchAll(/<input type="(\w+)" id="[^"]*" name="([^"]*)"([^>]*)>/g)) {
    const valor = texto(/ value="([^"]*)"/.exec(resto)?.[1] ?? '');
    datos[nombre] = tipo === 'number' || tipo === 'range' ? Number(valor) : tipo === 'checkbox' ? / checked/.test(resto) : valor;
  }
  for (const [, nombre, opciones] of formulario.matchAll(/<select id="[^"]*" name="([^"]*)">([\s\S]*?)<\/select>/g)) {
    datos[nombre] = texto(/<option value="([^"]*)" selected>/.exec(opciones)?.[1] ?? /<option value="([^"]*)"/.exec(opciones)[1]);
  }
  for (const [, nombre, contenido] of formulario.matchAll(/<textarea id="[^"]*" name="([^"]*)"[^>]*>([\s\S]*?)<\/textarea>/g)) datos[nombre] = texto(contenido);
  return datos;
}

const { render } = global.ClicivoDebug;
const avanzadas = new Set(['PDF y documentos', 'Imágenes']), sueltas = new Set(['word-counter', 'case-converter', 'text-diff', 'qr-generator', 'wifi-qr']);
const resultados = {};
for (const herramienta of JSON.parse(fs.readFileSync(path.join(raiz, 'content/tools.json'), 'utf8'))) {
  if (avanzadas.has(herramienta.category) || sueltas.has(herramienta.id)) continue;
  const pagina = fs.readFileSync(path.join(raiz, 'public', herramienta.path, 'index.html'), 'utf8');
  resultados[herramienta.id] = render(herramienta.id, valores(/<form class="tool-form"[\s\S]*?<\/form>/.exec(pagina)[0]));
}

const destino = path.join(raiz, 'content', 'resultados.json'), salida = JSON.stringify(resultados, null, 1) + '\n';
if (process.argv.includes('--comprobar')) {
  if (fs.readFileSync(destino, 'utf8') !== salida) { console.error('content/resultados.json no coincide con las calculadoras. Ejecuta: node scripts/generar_resultados.js'); process.exit(1); }
  console.log(`Resultados comprobados: ${Object.keys(resultados).length}.`);
} else {
  fs.writeFileSync(destino, salida);
  console.log(`Resultados escritos: ${Object.keys(resultados).length}.`);
}

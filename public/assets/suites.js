// Panel laboral: sueldo, coste, vacaciones, finiquito e indemnización con un solo formulario.
(() => {
  'use strict';

  const root = document.querySelector('[data-suite="laboral"]');
  const form = root?.querySelector('[data-suite-form]');
  if (!form) return;
  const output = root.querySelector('[data-suite-result]');
  const error = root.querySelector('[data-suite-error]');
  const STORAGE_KEY = 'clicivo:suite:v1:laboral';
  const nf = new Intl.NumberFormat('es-ES', { maximumFractionDigits:2, useGrouping:'always' });
  const eur = new Intl.NumberFormat('es-ES', { style:'currency', currency:'EUR', useGrouping:'always' });
  const money = value => eur.format(value), num = value => nf.format(value), pct = value => `${nf.format(value)}\u00a0%`;
  const track = event => window.clicivoTrack?.(event, { suite_id:'laboral' });
  const fields = () => [...form.elements].filter(el => el.name);
  const values = () => Object.fromEntries(fields().map(el => [el.name, el.type === 'number' ? Number(el.value) : el.value]));
  const item = (label, value) => `<div class="result-item"><span>${label}</span><b>${value}</b></div>`;
  const block = (title, items) => `<h3>${title}</h3><div class="result-grid">${items.join('')}</div>`;

  function render() {
    const v = values(), motor = window.ClicivoNomina;
    if (!motor) throw new Error('No se ha podido cargar la calculadora. Recarga la página.');
    const opciones = { pagas: Number(v.payments), territorio: v.territory, contrato: v.contract, hijos: v.children };
    const n = motor.neto(v.gross, opciones);
    const c = motor.costeEmpresa(v.gross, { contrato: v.contract });
    const f = motor.finiquito({
      inicio: v.start, fin: v.end, salarioAnual: v.gross, pagas: Number(v.payments), anuales: v.annualVacation,
      disfrutadas: v.takenVacation, causa: v.terminationType,
    });
    const total = c.total + v.otherCosts, vacaciones = f.vacaciones;
    output.innerHTML = `<div class="result-hero"><span>Cobras al mes</span><strong>${money(n.mensual)}</strong></div>
      ${block('Cada año', [
        item('Neto para la persona', money(n.anual)), item(`IRPF (${pct(n.irpf.tipo)})`, money(n.irpf.importe)),
        item(`Seguridad Social de la persona (${pct(n.cotizacion.tipo)})`, money(n.cotizacion.total)),
        item(`Seguridad Social de la empresa (${pct(c.tipo)})`, money(c.cotizacion)), item('Coste para la empresa', money(total)),
      ])}
      ${block('Si termina el contrato', [
        item('Vacaciones pendientes', `${num(vacaciones.pendientes)} días`), item('Finiquito', money(f.total)),
        item('Indemnización', f.compensacion ? money(f.compensacion.importe) : 'No hay'), item('Total bruto', money(f.totalConIndemnizacion)),
      ])}`;
  }

  function run(user) {
    try { error.textContent = ''; render(); if (user) track('suite_complete'); }
    catch (problem) { error.textContent = problem.message || 'Revisa los datos.'; if (user) track('suite_error'); }
  }

  const say = (button, text) => { const old = button.textContent; button.textContent = text; setTimeout(() => { button.textContent = old; }, 1400); };

  let started = false, typing;
  form.addEventListener('input', () => {
    if (!started) { started = true; track('suite_start'); }
    clearTimeout(typing);
    typing = setTimeout(() => { if (form.checkValidity()) run(false); }, 250);
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    run(true);
    if (window.innerWidth <= 960) root.querySelector('.suite-results').scrollIntoView({ behavior:'smooth', block:'start' });
  });
  root.addEventListener('click', async event => {
    const button = event.target.closest('button');
    if (!button) return;
    if (button.matches('[data-suite-save]')) {
      try { localStorage.setItem(STORAGE_KEY, JSON.stringify(Object.fromEntries(fields().map(el => [el.name, el.value])))); say(button, 'Guardado'); track('suite_save'); }
      catch { say(button, 'Tu navegador no deja guardar'); }
    } else if (button.matches('[data-suite-load]')) {
      let saved = null;
      try { saved = JSON.parse(localStorage.getItem(STORAGE_KEY)); } catch { /* sin datos o almacenamiento bloqueado */ }
      if (!saved) { say(button, 'No hay datos guardados'); return; }
      fields().forEach(el => { if (el.name in saved) el.value = saved[el.name]; });
      run(false); say(button, 'Recuperado');
    } else if (button.matches('[data-suite-copy]')) {
      try { await navigator.clipboard.writeText(`${document.querySelector('h1').textContent}\n\n${output.innerText}\n\n${location.href}`); say(button, 'Copiado'); track('suite_copy'); }
      catch { say(button, 'No se ha podido copiar'); }
    } else if (button.matches('[data-suite-print]')) { track('suite_print'); window.print(); }
  });

  track('suite_view');
  run(false);
})();

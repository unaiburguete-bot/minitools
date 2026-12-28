(() => {
  'use strict';

  const euroFmt = new Intl.NumberFormat('es-ES', { style: 'currency', currency: 'EUR', maximumFractionDigits: 2, useGrouping: 'always' });
  const nf = new Intl.NumberFormat('es-ES', { maximumFractionDigits: 2, useGrouping: 'always' });
  const n0 = new Intl.NumberFormat('es-ES', { maximumFractionDigits: 0, useGrouping: 'always' });
  const pct = (v) => `${nf.format(v)}\u00a0%`;
  const money = (v) => euroFmt.format(Number.isFinite(v) ? v : 0);
  const number = (v) => nf.format(Number.isFinite(v) ? v : 0);
  const integer = (v) => n0.format(Number.isFinite(v) ? v : 0);
  const clamp = (v, min, max) => Math.min(max, Math.max(min, v));
  // Importes en otras monedas: sin decimales cuando la cifra es redonda.
  const cash = (v, currency = 'EUR') => {
    if (!Number.isFinite(v)) return '—';
    const digits = Number.isInteger(Math.round(v * 100) / 100) ? 0 : 2;
    return new Intl.NumberFormat('es-ES', { style:'currency', currency, minimumFractionDigits:digits, maximumFractionDigits:digits, useGrouping:'always' }).format(v);
  };
  const cashRange = (low, high, currency) => {
    const [a, b] = high >= 100 ? [Math.round(low), Math.round(high)] : [low, high];
    return a === b ? cash(a, currency) : `${cash(a, currency).replace(/[\u00a0\s]*[^\d.,]+$/, '')} a ${cash(b, currency)}`;
  };
  // El RPM de los Shorts necesita milésimas: 0,019 € no es lo mismo que 0,02 €.
  const rate = (v, currency) => v < .1 && Math.round(v * 1000) % 10 ? new Intl.NumberFormat('es-ES', { style:'currency', currency, minimumFractionDigits:3, maximumFractionDigits:3 }).format(v) : cash(v, currency);
  const rateRange = (low, high, currency) => low === high ? rate(low, currency) : `${rate(low, currency).replace(/[\u00a0\s]*[^\d.,]+$/, '')} a ${rate(high, currency)}`;
  const oneDecimal = new Intl.NumberFormat('es-ES', { maximumFractionDigits:1, useGrouping:'always' });
  const perDay = v => oneDecimal.format(v);
  // 1.000.000 se lee mejor como «1 millón».
  const views = v => v >= 1e6 && v % 1e5 === 0 ? `${number(v / 1e6)} ${v === 1e6 ? 'millón' : 'millones'}` : integer(v);
  const viewsRange = (a, b) => a >= 1e6 && a % 1e5 === 0 ? `${number(a / 1e6)} a ${number(b / 1e6)} millones` : `${integer(a)} a ${views(b)}`;
  const signed = v => `${v > 0 ? '+' : v < 0 ? '−' : ''}${integer(Math.abs(v))}`;
  const longDate = (date, year = true) => date.toLocaleDateString('es-ES', { day:'numeric', month:'long', ...(year ? { year:'numeric' } : {}) });
  const inDays = days => { const date = new Date(); date.setDate(date.getDate() + days); return date; };
  // Las cifras que salen de una estimación se redondean igual que en las tablas: 280.000 visitas, no 277.778.
  const about = (v, digits = 2) => Number(v.toPrecision(digits));
  const viewsFor = (income, low, high, digits) => income > 0 && low > 0 ? low === high ? integer(Math.ceil(income / low * 1000 - 1e-6)) : viewsRange(about(income / high * 1000, digits), about(income / low * 1000, digits)) : '—';
  // Dirección pública de la página, para los mensajes, los avisos y los informes.
  const pageUrl = () => document.querySelector('link[rel="canonical"]')?.href || location.href.split(/[?#]/)[0];
  const ADVANCED_IDS = new Set(['pdf-merge','pdf-split','pdf-organize','images-to-pdf','pdf-to-jpg','image-compress','image-resize','image-convert','image-crop','remove-exif','word-counter','case-converter','text-diff','qr-generator','wifi-qr']);

  // La web llega en euros. A quien entra desde América con el navegador en español se le enseña en dólares, que es la moneda de las fuentes.
  // Los textos y las tablas traen las dos versiones: la de euros, escrita, y la de dólares, en data-usd.
  const CURRENCY_KEY = 'clicivo:currency:v1';
  const language = () => globalThis.navigator?.language || '';
  const timeZone = () => { try { return Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch { return ''; } };
  const currencyListeners = [];
  let currency = 'EUR';
  function setCurrency(code, chosen = false) {
    if (code === currency || !['EUR','USD'].includes(code)) return false;
    currency = code;
    if (chosen) try { localStorage.setItem(CURRENCY_KEY, code); } catch { /* almacenamiento bloqueado: vale para esta página */ }
    document.querySelectorAll('[data-usd]').forEach(node => {
      node.dataset.eur ??= node.textContent;
      node.textContent = code === 'USD' ? node.dataset.usd : node.dataset.eur;
    });
    currencyListeners.forEach(listener => listener());
    return true;
  }
  function initCurrency() {
    const button = document.querySelector('[data-cambiar-moneda]');
    if (button && document.querySelector('[data-usd], [data-mando], .tool-form [name="currency"]')) {
      button.hidden = false;
      currencyListeners.push(() => { button.textContent = `Ver las cifras en ${currency === 'USD' ? 'euros' : 'dólares'}`; });
      button.addEventListener('click', () => setCurrency(currency === 'USD' ? 'EUR' : 'USD', true));
    }
    let saved = null;
    try { saved = localStorage.getItem(CURRENCY_KEY); } catch { /* almacenamiento bloqueado */ }
    setCurrency(saved || (/^es/i.test(language()) && timeZone().startsWith('America/') ? 'USD' : 'EUR'));
  }

  const menuButton = document.querySelector('.menu-button');
  const nav = document.querySelector('.nav');
  if (menuButton && nav) {
    const closeMenu = () => {
      nav.classList.remove('open');
      menuButton.setAttribute('aria-expanded', 'false');
      menuButton.setAttribute('aria-label', 'Abrir el menú de navegación');
    };
    menuButton.addEventListener('click', () => {
      const open = nav.classList.toggle('open');
      menuButton.setAttribute('aria-expanded', String(open));
      menuButton.setAttribute('aria-label', open ? 'Cerrar el menú de navegación' : 'Abrir el menú de navegación');
    });
    nav.querySelectorAll('a').forEach(a => a.addEventListener('click', closeMenu));
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && nav.classList.contains('open')) { closeMenu(); menuButton.focus(); }
    });
  }

  let analyticsAllowed = false;
  const track = (event, details = {}) => {
    if (analyticsAllowed && window.gtag) {
      window.gtag('event', event, { page_path: location.pathname, ...details });
    }
  };

  function initPrivacy() {
    const panel = document.querySelector('#cookie-preferences');
    if (!panel?.dataset.analyticsId) return;
    const key = 'clicivo:analytics-consent:v1';
    const measurementId = panel.dataset.analyticsId;
    let tagStarted = false;
    const preference = () => {
      try {
        const saved = JSON.parse(localStorage.getItem(key));
        if (saved?.expires > Date.now() && ['allow', 'deny'].includes(saved.choice)) return saved.choice;
      } catch {
        // Storage can be blocked or cleared by the browser.
      }
      return null;
    };
    const startAnalytics = () => {
      if (analyticsAllowed) return;
      analyticsAllowed = true;
      window[`ga-disable-${measurementId}`] = false;
      if (tagStarted) {
        window.gtag('consent', 'update', { analytics_storage: 'granted' });
        return;
      }
      tagStarted = true;
      window.dataLayer = window.dataLayer || [];
      window.gtag = function () { window.dataLayer.push(arguments); };
      window.gtag('consent', 'default', {
        analytics_storage: 'granted', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied'
      });
      window.gtag('js', new Date());
      const url = new URL(location.pathname, location.origin);
      let referrer = '';
      if (document.referrer) {
        const source = new URL(document.referrer);
        referrer = source.origin;
      }
      window.gtag('config', measurementId, {
        page_location: url.href,
        page_referrer: referrer,
        cookie_expires: 180 * 86400,
        cookie_update: false,
        allow_google_signals: false,
        allow_ad_personalization_signals: false
      });
      const script = document.createElement('script');
      script.async = true;
      script.referrerPolicy = 'no-referrer';
      script.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(measurementId)}`;
      document.head.appendChild(script);
    };
    const stopAnalytics = () => {
      window[`ga-disable-${measurementId}`] = true;
      if (analyticsAllowed) {
        window.gtag('consent', 'update', { analytics_storage: 'denied' });
        analyticsAllowed = false;
      }
      for (const cookie of document.cookie.split(';')) {
        const name = cookie.trim().split('=')[0];
        if (name === '_ga' || name.startsWith('_ga_')) {
          document.cookie = `${name}=; Max-Age=0; Path=/`;
          document.cookie = `${name}=; Max-Age=0; Path=/; Domain=${location.hostname}`;
        }
      }
    };
    let opener;
    document.querySelectorAll('[data-cookie-settings]').forEach(button => {
      button.hidden = false;
      button.addEventListener('click', () => {
        opener = button;
        panel.hidden = false;
        panel.querySelector('button').focus();
      });
    });
    panel.querySelectorAll('[data-analytics-choice]').forEach(button => {
      button.addEventListener('click', () => {
        const choice = button.dataset.analyticsChoice;
        try {
          localStorage.setItem(key, JSON.stringify({ choice, expires: Date.now() + 180 * 86400000 }));
        } catch {
          // The choice can still apply to this page.
        }
        if (choice === 'allow') startAnalytics();
        else stopAnalytics();
        panel.hidden = true;
        opener?.focus();
        opener = null;
      });
    });
    const initialChoice = preference();
    if (initialChoice === 'allow') startAnalytics();
    else stopAnalytics();
    panel.hidden = initialChoice !== null;
    window.addEventListener('storage', event => {
      if (event.key === key || event.key === null) {
        const choice = preference();
        if (choice === 'allow') startAnalytics();
        else stopAnalytics();
        panel.hidden = choice !== null;
      }
    });
  }

  window.clicivoTrack = track;

  function initAnalyticsInteractions() {
    document.addEventListener('click', event => {
      const affiliate = event.target.closest('[data-affiliate]');
      if (affiliate) track('affiliate_click', { affiliate: affiliate.dataset.affiliate });
      const card = event.target.closest('[data-tool-row]');
      if (card) track('tool_card_click', { target_tool: card.dataset.toolRow });
      const guide = event.target.closest('[data-guide-click]');
      if (guide) track('guide_click', { guide_id: guide.dataset.guideClick });
    });
  }

  function initScrollDepthAnalytics() {
    if (typeof window.addEventListener !== 'function') return;
    const fired = new Set();
    const check = () => {
      const doc = document.documentElement;
      const max = Math.max(1, doc.scrollHeight - window.innerHeight);
      const pctScrolled = Math.min(100, Math.round(window.scrollY / max * 100));
      [50,90].forEach(mark => {
        if (pctScrolled >= mark && !fired.has(mark)) {
          fired.add(mark);
          track('scroll_depth', { percent: mark });
        }
      });
    };
    window.addEventListener('scroll', check, { passive:true });
  }

  const joined = text => String(text).replace(/(\d) (?=[€%])/g, '$1\u00a0');
  const item = (label, value) => `<div class="result-item"><span>${label}</span><b>${value}</b></div>`;
  const hero = (label, value) => `<div class="result-hero"><span>${label}</span><strong>${value}</strong></div>`;
  const note = text => `<p class="result-note">${joined(text)}</p>`;
  const words = text => `<p class="result-words">${joined(text)}</p>`;
  const result = (label, value, items = [], noteText = '', extra = '', lead = '') => `${hero(label, value)}${lead}${items.length ? `<div class="result-grid">${items.join('')}</div>` : ''}${extra}${noteText ? note(noteText) : ''}`;
  const chart = values => {
    if (!values.length) return '';
    const max = Math.max(...values.map(v => Math.max(0, v)), 1);
    return `<div class="mini-chart" aria-label="Evolución visual">${values.map(v => `<i style="height:${Math.max(3, v / max * 100)}%" title="${money(v)}"></i>`).join('')}</div>`;
  };
  const table = (headers, rows) => `<div class="table-scroll"><table class="data-table"><thead><tr>${headers.map(h => `<th>${h}</th>`).join('')}</tr></thead><tbody>${rows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;

  const folded = (title, content) => `<details class="meses"><summary>${title}</summary>${content}</details>`;

  // Gráfica de línea con relleno. Los datos viajan en data-chart y se dibujan al ancho real.
  const lineChart = data => `<div class="chart" data-chart="${escapeHtml(JSON.stringify(data))}"></div>`;
  let chartCount = 0;
  // Une los puntos con una curva que nunca se pasa de ellos.
  const curve = points => {
    if (points.length < 3) return points.map(([x, y], i) => `${i ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`).join(' ');
    const slope = points.slice(1).map(([x, y], i) => (y - points[i][1]) / (x - points[i][0] || 1));
    const tangent = points.map((_, i) => i === 0 ? slope[0] : i === points.length - 1 ? slope[i - 1] : slope[i - 1] * slope[i] <= 0 ? 0 : 2 * slope[i - 1] * slope[i] / (slope[i - 1] + slope[i]));
    return points.map(([x, y], i) => {
      if (!i) return `M${x.toFixed(1)} ${y.toFixed(1)}`;
      const [x0, y0] = points[i - 1], third = (x - x0) / 3;
      return `C${(x0 + third).toFixed(1)} ${(y0 + tangent[i - 1] * third).toFixed(1)} ${(x - third).toFixed(1)} ${(y - tangent[i] * third).toFixed(1)} ${x.toFixed(1)} ${y.toFixed(1)}`;
    }).join(' ');
  };
  function drawChart(box, animate) {
    const data = JSON.parse(box.dataset.chart);
    const future = data.future || [], all = [...data.points, ...future];
    const w = Math.max(250, Math.round(box.clientWidth || 340)), h = Math.round(clamp(w / 1.75, 214, 330));
    const xs = all.map(point => point.x), ys = all.map(point => point.y);
    const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    const X = x => 26 + (x - x0) / (x1 - x0 || 1) * (w - 52);
    const Y = y => y1 === y0 ? h / 2 : h - 58 - (y - y0) / (y1 - y0) * (h - 120);
    const place = points => points.map(point => [X(point.x), Y(point.y)]);
    const last = data.points.at(-1), goal = future.at(-1), line = curve(place(data.points)), id = `relleno${++chartCount}`;
    const dots = data.points.length <= 14 ? data.points : [data.points[0], last];
    box.innerHTML = `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="${escapeHtml(data.alt)}">
      <defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop stop-opacity=".32"/><stop offset="1" stop-opacity="0"/></linearGradient></defs>
      ${[.25, .5, .75].map(part => `<path class="guia" d="M0 ${(h * part).toFixed(0)}H${w}"/>`).join('')}
      <path fill="url(#${id})" d="${line} L${X(last.x).toFixed(1)} ${h} L${X(data.points[0].x).toFixed(1)} ${h}Z"/>
      ${goal ? `<path class="trazo futuro" d="${curve(place([last, ...future]))}"/>` : ''}<path class="trazo" d="${line}"/>
      ${dots.map(point => `<circle class="punto" cx="${X(point.x).toFixed(1)}" cy="${Y(point.y).toFixed(1)}" r="${data.points.length > 8 ? 5 : 7}"/>`).join('')}
      ${goal ? `<circle class="halo" cx="${X(goal.x).toFixed(1)}" cy="${Y(goal.y).toFixed(1)}" r="17"/><circle class="meta" cx="${X(goal.x).toFixed(1)}" cy="${Y(goal.y).toFixed(1)}" r="8"/>` : ''}
      ${all.filter(point => point.t).map(point => `<g class="dato" data-x="${X(point.x).toFixed(1)}"><rect class="ficha" y="${(Y(point.y) + (point.up ? -46 : 18)).toFixed(1)}" height="28" rx="14"/><text y="${(Y(point.y) + (point.up ? -27 : 37)).toFixed(1)}" text-anchor="middle">${escapeHtml(point.t)}</text></g>`).join('')}</svg>`;
    // Cada etiqueta se ajusta a su texto y se queda dentro del dibujo.
    box.querySelectorAll('.dato').forEach(tag => {
      const label = tag.querySelector('text'), width = (label.getComputedTextLength?.() || label.textContent.length * 8) + 22;
      const x = clamp(Number(tag.dataset.x), width / 2 + 6, w - width / 2 - 6), rect = tag.querySelector('rect');
      label.setAttribute('x', x); rect.setAttribute('x', x - width / 2); rect.setAttribute('width', width);
    });
    if (animate) {
      const stroke = box.querySelector('.trazo:not(.futuro)');
      const length = stroke.getTotalLength?.() || 0;
      stroke.style.strokeDasharray = length;
      stroke.style.setProperty('--largo', length);
      box.classList.remove('nueva'); void box.offsetWidth; box.classList.add('nueva');
    }
  }
  const drawCharts = (root, animate = false) => root?.querySelectorAll('[data-chart]').forEach(box => drawChart(box, animate));
  let chartWidth = typeof window !== 'undefined' ? window.innerWidth : 0;
  if (typeof window.addEventListener === 'function') window.addEventListener('resize', () => {
    if (window.innerWidth === chartWidth) return;
    chartWidth = window.innerWidth;
    drawCharts(document);
  });

  function formValues(form) {
    const data = {};
    new FormData(form).forEach((value, key) => { data[key] = value; });
    form.querySelectorAll('input[type="number"], input[type="range"]').forEach(el => { data[el.name] = Number(el.value); });
    form.querySelectorAll('input[type="checkbox"]').forEach(el => { data[el.name] = el.checked; });
    return data;
  }

  function validate(form) {
    const error = form.querySelector('.error-message');
    error.textContent = '';
    for (const el of form.querySelectorAll('[required]')) {
      const name = form.querySelector(`label[for="${el.id}"]`)?.textContent || el.name;
      const value = Number(el.value);
      let problem = '';
      if (!el.value || (el.type === 'number' && !Number.isFinite(value))) problem = `Falta rellenar «${name}».`;
      else if (el.type === 'number' && el.min !== '' && value < Number(el.min)) problem = `«${name}» tiene que ser ${number(Number(el.min))} o más.`;
      else if (el.type === 'number' && el.max !== '' && value > Number(el.max)) problem = `«${name}» tiene que ser ${number(Number(el.max))} o menos.`;
      if (problem) {
        error.textContent = problem;
        const group = el.closest('details');
        if (group) group.open = true;
        el.focus();
        return false;
      }
    }
    return true;
  }

  function loanPayment(principal, annualRate, months) {
    if (months <= 0) return 0;
    const r = annualRate / 100 / 12;
    if (Math.abs(r) < 1e-12) return principal / months;
    return principal * r / (1 - Math.pow(1 + r, -months));
  }

  function loanSchedule(principal, annualRate, months, paymentOverride = null) {
    const r = annualRate / 100 / 12;
    const scheduled = paymentOverride || loanPayment(principal, annualRate, months);
    let balance = principal, totalInterest = 0, rows = [], m = 0;
    const maxMonths = Math.max(months * 4, 1200);
    while (balance > 0.005 && m < maxMonths) {
      m++;
      const interest = balance * r;
      const payment = Math.min(scheduled, balance + interest);
      const principalPart = payment - interest;
      balance = Math.max(0, balance - principalPart);
      totalInterest += interest;
      rows.push([m, payment, interest, principalPart, balance]);
      if (payment <= interest && balance > 0) break;
    }
    return { months: m, payment: scheduled, interest: totalInterest, rows, balance };
  }

  function simulateCompound(initial, monthly, annualRate, years, timing = 'end') {
    const months = Math.round(years * 12);
    if (annualRate <= -100) throw new Error('La rentabilidad neta debe ser superior a −100 %.');
    const r = Math.pow(1 + annualRate / 100, 1 / 12) - 1;
    let balance = initial; const yearly = [initial];
    for (let m = 1; m <= months; m++) {
      if (timing === 'beginning') balance += monthly;
      balance *= 1 + r;
      if (timing !== 'beginning') balance += monthly;
      if (m % 12 === 0) yearly.push(balance);
    }
    return { balance, yearly };
  }

  function daysBetween(a, b, inclusive = false) {
    const start = new Date(`${a}T00:00:00Z`), end = new Date(`${b}T00:00:00Z`);
    if (!Number.isFinite(start.getTime()) || !Number.isFinite(end.getTime())) return NaN;
    return (end - start) / 86400000 + (inclusive ? 1 : 0);
  }

  function formatMonths(months) {
    months = Math.max(0, Math.round(months));
    const y = Math.floor(months / 12), m = months % 12;
    return [y ? `${y} ${y === 1 ? 'año' : 'años'}` : '', m ? `${m} ${m === 1 ? 'mes' : 'meses'}` : ''].filter(Boolean).join(' y ') || '0 meses';
  }

  function nomina() {
    if (typeof window === 'undefined' || !window.ClicivoNomina) throw new Error('No se ha podido cargar la calculadora. Recarga la página.');
    return window.ClicivoNomina;
  }

  function calculate(id, v) {
    switch (id) {
      case 'instagram-growth': {
        if (v.initial <= 0) throw new Error('Los seguidores del principio deben ser más de cero.');
        if (v.days <= 0) throw new Error('Los días deben ser más de cero.');
        const change = v.final - v.initial, growth = change / v.initial * 100, daily = change / v.days;
        const target = Number(v.target || 0), remaining = Math.max(0, target - v.final);
        const daysToTarget = daily > 0 && remaining > 0 ? Math.ceil(remaining / daily) : 0;
        const reachable = daysToTarget > 0 && daysToTarget <= 3650;
        let text = change === 0 ? `Estás igual que hace ${integer(v.days)} días.` : `Es un ${number(Math.abs(growth))} % ${change > 0 ? 'más' : 'menos'}: ${perDay(Math.abs(daily))} ${change > 0 ? 'nuevos' : 'perdidos'} al día.`;
        if (reachable) text += ` A este ritmo llegarás a ${integer(target)} el ${longDate(inDays(daysToTarget))}.`;
        else if (daysToTarget) text += ` A este ritmo tardarías más de diez años en llegar a ${integer(target)}.`;
        else if (remaining > 0) text += ` Así no llegarás a ${integer(target)}.`;
        else if (target > 0) text += ` Ya has pasado de ${integer(target)}.`;
        const ahead = days => Math.max(0, v.final + daily * days);
        // Si la meta queda muy lejos, la gráfica enseña solo los próximos 30 días.
        const future = reachable && daysToTarget <= v.days * 6
          ? [{ x:v.days + daysToTarget, y:target, goal:true, up:true, t:`${integer(target)} el ${longDate(inDays(daysToTarget), false)}` }]
          : [{ x:v.days * 2, y:ahead(v.days), up:change >= 0, t:`${integer(ahead(v.days))} en ${integer(v.days)} días` }];
        const drawing = lineChart({
          alt:`De ${integer(v.initial)} a ${integer(v.final)} seguidores en ${integer(v.days)} días`,
          points:[{ x:0, y:v.initial, up:change < 0, t:integer(v.initial) }, { x:v.days, y:v.final, up:change < 0, t:`hoy, ${integer(v.final)}` }], future
        });
        return result(`${change < 0 ? 'Seguidores perdidos' : 'Seguidores ganados'} en ${integer(v.days)} días`, signed(change), [
          item('Dentro de una semana', integer(ahead(7))),
          item('Dentro de un mes', integer(ahead(30))),
          item('Dentro de tres meses', integer(ahead(90))),
          ...(remaining > 0 ? [item(`Para llegar a ${integer(target)} en 30 días`, `${perDay(remaining / 30)} al día`), item(`Para llegar a ${integer(target)} en 90 días`, `${perDay(remaining / 90)} al día`)] : [])
        ], 'La previsión supone que sigues al mismo ritmo.', '', words(text) + drawing);
      }
      case 'instagram-engagement-followers': {
        if (v.followers <= 0) throw new Error('Los seguidores deben ser más de cero.');
        const interactions = v.likes + v.comments + v.saves + v.shares, rate = interactions / v.followers * 100;
        const basic = (v.likes + v.comments) / v.followers * 100, reach = Number(v.reach || 0);
        const times = basic / 0.45;
        const compared = times >= 1.15 ? `${number(Math.round(times * 10) / 10)} veces la media` : times >= .85 ? 'como la media' : 'por debajo de la media';
        return result('Tu engagement por seguidores', pct(rate), [
          item('Interacciones por publicación', integer(interactions)),
          item('Solo me gusta y comentarios', pct(basic)),
          item('Media de las marcas con esa cuenta', '0,45\u00a0%'),
          ...(reach > 0 ? [item('Engagement por alcance', pct(interactions / reach * 100))] : []),
          item('Guardados y compartidos', pct(interactions ? (v.saves + v.shares) / interactions * 100 : 0))
        ], 'La media es de Socialinsider, tercer trimestre de 2026, y solo cuenta me gusta y comentarios. Por eso se compara con esa línea.', '',
        words(`De cada 100 seguidores, reaccionan unos ${number(rate)}. Contando solo me gusta y comentarios estás ${compared}.`));
      }
      case 'instagram-engagement-reach': {
        if (v.reach <= 0) throw new Error('El alcance debe ser mayor que cero.');
        const interactions = v.likes + v.comments + v.saves + v.shares, rate = interactions / v.reach * 100;
        return result('Tu engagement por alcance', pct(rate), [
          item('Interacciones', integer(interactions)),
          item('Cuentas que la vieron', integer(v.reach)),
          item('Guardados y compartidos', integer(v.saves + v.shares))
        ], 'El alcance cuenta personas. Las impresiones cuentan veces, así que salen más altas.', '', words(`De cada 100 personas que la vieron, reaccionaron unas ${number(rate)}.`));
      }
      case 'tiktok-engagement': {
        if (v.base <= 0) throw new Error('Las visitas o los seguidores deben ser más de cero.');
        const interactions = v.likes + v.comments + v.shares + v.saves, rate = interactions / v.base * 100;
        const byViews = v.basis === 'views';
        return result(`Tu engagement por ${byViews ? 'visitas' : 'seguidores'}`, pct(rate), [
          item('Interacciones', integer(interactions)),
          item(byViews ? 'Visitas' : 'Seguidores', integer(v.base)),
          item('Compartidos', integer(v.shares)), item('Guardados', integer(v.saves))
        ], 'Para comparar vídeos, usa siempre la misma base.', '', words(`De cada 100 ${byViews ? 'visitas' : 'seguidores'}, unas ${number(rate)} acaban en una interacción.`));
      }
      case 'tiktok-income': {
        if (v.rpmLow > v.rpmHigh) throw new Error('El RPM bajo no puede ser mayor que el alto.');
        const paid = ['mexico','eeuu','otro-pais'].includes(v.country);
        const c = v.currency || 'EUR', low = v.views / 1000 * v.rpmLow, high = v.views / 1000 * v.rpmHigh;
        const rows = [1000,10000,100000,1000000,10000000].map(n => [views(n), cashRange(n / 1000 * v.rpmLow, n / 1000 * v.rpmHigh, c)]);
        const text = paid ? `Con ${integer(v.views)} visitas válidas y un RPM de ${rateRange(v.rpmLow, v.rpmHigh, c)}.`
          : 'Desde tu país no cobrarías nada por estas visitas: el Programa de Recompensas solo funciona en ocho países. Esta cifra es la que saldría en México o Estados Unidos.';
        return result(paid ? 'TikTok te pagaría' : 'TikTok pagaría, si el programa llegara a tu país', cashRange(low, high, c), [
          item(`Visitas válidas para ganar ${cash(v.targetIncome, c)}`, viewsFor(v.targetIncome, v.rpmLow, v.rpmHigh, 3))
        ], 'TikTok no publica una tarifa. El rango es el que citan las guías del sector.', table(['Visitas válidas','Te pagaría'], rows), words(text));
      }
      case 'tiktok-rpm': {
        if (v.qualifiedViews <= 0) throw new Error('Las visitas válidas deben ser más de cero.');
        const rpm = v.rewards / v.qualifiedViews * 1000, c = v.currency || 'EUR';
        return result('Tu RPM de TikTok', cash(rpm, c), [
          item('Con 100.000 visitas válidas', cash(rpm * 100, c)),
          item('Con 1 millón de visitas válidas', cash(rpm * 1000, c)),
          item(`Con ${integer(v.targetViews)} visitas válidas`, cash(v.targetViews / 1000 * rpm, c)),
          item(`Visitas válidas para ganar ${cash(100, c)}`, rpm > 0 ? integer(Math.ceil(100000 / rpm - 1e-6)) : '—')
        ], 'La previsión supone que el RPM no cambia.', '', words(`Cada 1.000 visitas válidas te dejan ${cash(rpm, c)}.`));
      }
      case 'youtube-rpm-revenue': {
        if (v.views <= 0) throw new Error('Las visitas deben ser más de cero.');
        const rpm = v.revenue / v.views * 1000, c = v.currency || 'EUR';
        const needed = v.targetViews > 0 ? v.targetIncome / v.targetViews * 1000 : 0;
        return result('Tu RPM de YouTube', cash(rpm, c), [
          item('Con 100.000 visitas', cash(rpm * 100, c)),
          item('Con 1 millón de visitas', cash(rpm * 1000, c)),
          item(`Con ${integer(v.targetViews)} visitas`, cash(v.targetViews / 1000 * rpm, c)),
          item(`Visitas para ganar ${cash(v.targetIncome, c)}`, rpm > 0 ? integer(Math.ceil(v.targetIncome / rpm * 1000 - 1e-6)) : '—'),
          item(`RPM necesario para ganarlo con ${integer(v.targetViews)} visitas`, needed ? cash(needed, c) : '—')
        ], 'Usa ingresos y visitas del mismo periodo, y separa los Shorts de los vídeos largos.', '', words(`Cada 1.000 visitas te dejan ${cash(rpm, c)}.`));
      }
      case 'youtube-cpm': {
        if (v.adImpressions <= 0 || v.monetizedPlaybacks <= 0) throw new Error('Los anuncios y las reproducciones deben ser más de cero.');
        const cpm = v.cost / v.adImpressions * 1000, playbackCpm = v.cost / v.monetizedPlaybacks * 1000, c = v.currency || 'EUR';
        return result('CPM por anuncio', cash(cpm, c), [
          item('CPM por reproducción con anuncios', cash(playbackCpm, c)),
          item('Anuncios por reproducción', number(v.adImpressions / v.monetizedPlaybacks)),
          item('Tu parte, el 55 %', cash(v.cost * .55, c)),
          item(`Coste de ${integer(v.targetImpressions)} anuncios`, cash(v.targetImpressions / 1000 * cpm, c))
        ], 'El CPM es lo que paga el anunciante. Lo que ganas tú se mide con el RPM.', '', words(`El anunciante paga ${cash(cpm, c)} por cada 1.000 anuncios.`));
      }
      case 'youtube-watch-hours': {
        const averageMinutes = v.duration * v.retention / 100;
        const projectedHours = v.views * averageMinutes / 60;
        const currentHours = v.currentHours ?? 0;
        const totalHours = currentHours + projectedHours;
        const target = v.target === 'custom' ? v.customTarget : Number(v.target);
        const progress = totalHours / target * 100;
        const remainingHours = Math.max(0, target - currentHours);
        const neededViews = averageMinutes > 0 ? Math.max(0, Math.ceil(remainingHours * 60 / averageMinutes) - v.views) : null;
        const text = remainingHours === 0 || neededViews === 0 ? `Con esas visitas llegas a las ${integer(target)} horas.`
          : neededViews === null ? 'Escribe qué parte del vídeo se ve para saber cuántas visitas te faltan.'
          : `Te faltan ${number(Math.max(0, target - totalHours))} horas. Son unas ${integer(neededViews)} visitas más con este vídeo.`;
        const extra = `<div class="progress" role="img" aria-label="${number(progress)} % de la meta"><span style="width:${clamp(progress,0,100)}%"></span></div>`;
        return result('Horas que sumarías', `${number(totalHours)} h`, [
          item('Horas que ya tienes', `${number(currentHours)} h`),
          item('Horas de estas visitas', `${number(projectedHours)} h`),
          item('Parte de la meta', pct(progress)),
          item('Visitas que faltan', remainingHours === 0 ? '0' : neededViews === null ? '—' : integer(neededViews))
        ], `${v.target === '4000' ? 'La meta de 4.000 horas solo vale hasta el 31 de enero de 2027. ' : ''}Las horas caducan a los 365 días. El dato oficial está en YouTube Studio, en Ingresos.`, '', words(text) + extra);
      }
      case 'youtube-shorts-income': {
        if (v.rpmLow > v.rpmHigh) throw new Error('El RPM bajo no puede ser mayor que el alto.');
        const c = v.currency || 'EUR', low = v.views / 1000 * v.rpmLow, high = v.views / 1000 * v.rpmHigh;
        const rows = [1000,10000,100000,1000000,10000000,100000000].map(n => [views(n), cashRange(n / 1000 * v.rpmLow, n / 1000 * v.rpmHigh, c)]);
        const enough = v.views >= 10000000;
        return result('YouTube te pagaría por estos Shorts', cashRange(low, high, c), [
          item(`Visitas para ganar ${cash(v.targetIncome, c)}`, viewsFor(v.targetIncome, v.rpmLow, v.rpmHigh))
        ], 'YouTube no publica estas cifras. El rango sale de lo que cuentan creadores.', table(['Visitas en Shorts','Te pagaría'], rows),
        words(`Es lo que dejan ${integer(v.views)} visitas con un RPM de ${rateRange(v.rpmLow, v.rpmHigh, c)}.${enough ? '' : ' Desde febrero de 2027 solo se cobran si el canal llega a 10 millones en 90 días.'}`));
      }
      case 'youtube-income': {
        if (v.rpmLow > v.rpmHigh) throw new Error('El RPM bajo no puede ser mayor que el alto.');
        const c = v.currency || 'EUR', low = v.views / 1000 * v.rpmLow, high = v.views / 1000 * v.rpmHigh;
        const rows = [1000,10000,100000,500000,1000000,10000000,100000000].map(n => [views(n), cashRange(n / 1000 * v.rpmLow, n / 1000 * v.rpmHigh, c)]);
        return result('YouTube te pagaría', cashRange(low, high, c), [
          item(`Visitas para ganar ${cash(v.targetIncome, c)}`, viewsFor(v.targetIncome, v.rpmLow, v.rpmHigh)),
          item('En un año, si repites cada mes', cashRange(low * 12, high * 12, c))
        ], 'Es solo la parte de los anuncios y de YouTube Premium, antes de impuestos. Las marcas y los afiliados van aparte.', table(['Visitas','Te pagaría'], rows),
        words(`Es lo que dejan ${integer(v.views)} visitas de vídeos largos con un RPM de ${rateRange(v.rpmLow, v.rpmHigh, c)}.`));
      }
      case 'youtube-rpm-monthly': {
        const views = v.dailyViews * v.days, income = views / 1000 * v.rpm;
        return result('Ingresos estimados', money(income), [item('Visualizaciones del periodo', integer(views)), item('Media semanal', money(v.dailyViews * 7 / 1000 * v.rpm)), item('Escenario −20 % RPM', money(income * .8)), item('Escenario +20 % RPM', money(income * 1.2))], 'El RPM puede cambiar por audiencia, formato, temática y temporada.');
      }
      case 'youtube-views-goal': {
        if (v.rpm <= 0) throw new Error('El RPM debe ser mayor que cero.');
        const views = Math.ceil(v.targetIncome / v.rpm * 1000 - 1e-6), c = v.currency || 'EUR';
        return result(`Visitas para ganar ${cash(v.targetIncome, c)}`, integer(views), [
          item('Al día', integer(Math.ceil(views / v.days))), item('A la semana', integer(Math.ceil(views / v.days * 7))),
          item('Con la mitad de RPM', integer(views * 2)), item('Con el doble de RPM', integer(Math.ceil(views / 2)))
        ], 'Si cambia tu RPM, cambia la cuenta.', '', words(`Con un RPM de ${cash(v.rpm, c)}, en ${integer(v.days)} días.`));
      }
      case 'compound-interest': {
        const netRate = v.rate - v.fee;
        const sim = simulateCompound(v.initial, v.monthly, netRate, v.years, v.timing || 'end');
        const contributed = v.initial + v.monthly * v.years * 12, gains = sim.balance - contributed;
        const real = v.inflation <= -100 ? sim.balance : sim.balance / Math.pow(1 + v.inflation / 100, v.years);
        const rows = sim.yearly.slice(1).map((value, i) => [i + 1, money(value), money(v.initial + v.monthly * (i + 1) * 12), money(value - (v.initial + v.monthly * (i + 1) * 12))]);
        const effective = Math.pow(1 + netRate / 100, 1) - 1;
        return result('Capital final estimado', money(sim.balance), [item('Total aportado', money(contributed)), item('Ganancia estimada', money(gains)), item('Valor real tras inflación', money(real)), item('Rentabilidad neta usada', pct(effective * 100))], `Capitalización mensual, aportación al ${v.timing === 'beginning' ? 'inicio' : 'final'} del mes y tasa constante.`, chart(sim.yearly) + table(['Año','Capital','Aportado','Ganancia'], rows.slice(-10)));
      }
      case 'mortgage': {
        const months = Math.max(1, Math.round(v.years * 12)), schedule = loanSchedule(v.principal, v.rate, months);
        const total = schedule.payment * months, rows = schedule.rows.map(r => [r[0], money(r[1]), money(r[2]), money(r[3]), money(r[4])]);
        const yearsSet=[Math.max(1,v.years-5),v.years,v.years+5].filter((x,i,a)=>a.indexOf(x)===i);
        const scenarios=yearsSet.map(y=>{const sc=loanSchedule(v.principal,v.rate,Math.max(1,Math.round(y*12)));return [`${number(y)} años`,money(sc.payment),money(sc.interest),money(sc.payment*sc.months+v.fees)];});
        const extra=`<h3 class="result-subheading">Compara el efecto del plazo</h3>${table(['Plazo','Cuota','Intereses','Coste con gastos'],scenarios)}${folded('Tabla mes a mes', table(['Mes','Cuota','Interés','Capital','Pendiente'], rows))}`;
        return result('Cuota mensual estimada', money(schedule.payment), [item('Intereses totales', money(schedule.interest)), item('Total de cuotas', money(total)), item('Coste con gastos iniciales', money(total + v.fees)), item('Número de cuotas', integer(months))], 'Sistema francés a tipo fijo; no incluye seguros ni variaciones contractuales.', extra);
      }
      case 'personal-loan': {
        const months = Math.max(1, Math.round(v.years * 12)), schedule = loanSchedule(v.principal, v.rate, months);
        const opening = v.principal * v.commission / 100, total = schedule.payment * months + opening;
        const rows=schedule.rows.map(r=>[r[0],money(r[1]),money(r[2]),money(r[3]),money(r[4])]);
        const yearsSet=[Math.max(1,v.years-1),v.years,v.years+1].filter((x,i,a)=>a.indexOf(x)===i);
        const scenarios=yearsSet.map(y=>{const sc=loanSchedule(v.principal,v.rate,Math.max(1,Math.round(y*12)));return [`${number(y)} años`,money(sc.payment),money(sc.interest),money(sc.payment*sc.months+opening)];});
        const extra=`<h3 class="result-subheading">Compara plazos</h3>${table(['Plazo','Cuota','Intereses','Coste total'],scenarios)}${folded('Tabla mes a mes', table(['Mes','Cuota','Interés','Capital','Pendiente'], rows))}`;
        return result('Cuota mensual estimada', money(schedule.payment), [item('Intereses', money(schedule.interest)), item('Comisión apertura', money(opening)), item('Coste total', money(total)), item('Cuotas', integer(months))], 'La TAE de una oferta puede incorporar otros costes y calendarios de pago.',extra);
      }
      case 'monthly-savings': {
        if (v.months <= 0) throw new Error('El plazo debe ser mayor que cero.');
        if (v.rate <= -100) throw new Error('La rentabilidad debe ser superior a −100 %.');
        const r = Math.pow(1 + v.rate / 100, 1 / 12) - 1;
        const currentFuture = v.current * Math.pow(1 + r, v.months);
        const factor = Math.abs(r) < 1e-12 ? v.months : (Math.pow(1 + r, v.months) - 1) / r;
        const monthly = Math.max(0, (v.goal - currentFuture) / factor);
        const noReturn = Math.max(0, (v.goal - v.current) / v.months);
        return result('Ahorro mensual necesario', money(monthly), [item('Sin rentabilidad', money(noReturn)), item('Ahorro actual al final', money(currentFuture)), item('Total aportaciones nuevas', money(monthly * v.months)), item('Plazo', formatMonths(v.months))], 'La rentabilidad, si se usa, es una hipótesis constante.');
      }
      case 'index-funds': {
        const withFee = simulateCompound(v.initial, v.monthly, v.return - v.fee, v.years);
        const noFee = simulateCompound(v.initial, v.monthly, v.return, v.years);
        const contributed = v.initial + v.monthly * v.years * 12;
        const real = v.inflation <= -100 ? withFee.balance : withFee.balance / Math.pow(1 + v.inflation / 100, v.years);
        return result('Capital final con comisión', money(withFee.balance), [item('Total aportado', money(contributed)), item('Ganancia estimada', money(withFee.balance - contributed)), item('Impacto de comisión', money(noFee.balance - withFee.balance)), item('Valor real', money(real))], 'No incluye impuestos y no predice la rentabilidad de ningún fondo.', chart(withFee.yearly));
      }
      case 'mortgage-prepayment': {
        if (v.extra >= v.principal) throw new Error('La amortización debe ser menor que el capital pendiente para comparar escenarios.');
        const months = Math.max(1, Math.round(v.years * 12));
        const base = loanSchedule(v.principal, v.rate, months);
        const newPrincipal = v.principal - v.extra;
        const commission = v.extra * v.commission / 100;
        const reducePayment = loanSchedule(newPrincipal, v.rate, months);
        const reduceTerm = loanSchedule(newPrincipal, v.rate, months, base.payment);
        const savePay = base.interest - reducePayment.interest - commission;
        const saveTerm = base.interest - reduceTerm.interest - commission;
        return result('Ahorro neto estimado reduciendo plazo', money(saveTerm), [item('Cuota nueva si reduces cuota', money(reducePayment.payment)), item('Ahorro neto reduciendo cuota', money(savePay)), item('Plazo nuevo si reduces plazo', formatMonths(reduceTerm.months)), item('Meses ahorrados', integer(months - reduceTerm.months)), item('Comisión introducida', money(commission)), item('Cuota actual estimada', money(base.payment))], 'El banco puede aplicar redondeos, fechas y condiciones diferentes.');
      }
      case 'freelance-rate': {
        if (v.reserve >= 100) throw new Error('La reserva debe ser inferior al 100 %.');
        const annualNeed = (v.net * 12 + v.expenses * 12) / (1 - v.reserve / 100);
        const annualWithMargin = annualNeed * (1 + v.margin / 100);
        const hours = v.billable * v.weeks, rate = annualWithMargin / hours;
        return result('Tarifa recomendada por hora', money(rate), [item('Tarifa diaria (8 h)', money(rate * 8)), item('Facturación anual objetivo', money(annualWithMargin)), item('Facturación mensual media', money(annualWithMargin / 12)), item('Horas facturables anuales', integer(hours))], 'Hipótesis de planificación: revisa impuestos y cotizaciones reales con asesoría.');
      }
      case 'profit-margin': {
        if (v.price <= 0) throw new Error('El precio debe ser mayor que cero.');
        const profit = v.price - v.cost, margin = profit / v.price * 100, markup = v.cost ? profit / v.cost * 100 : Infinity;
        const targetPrice = v.targetMargin >= 100 ? Infinity : v.cost / (1 - v.targetMargin / 100);
        const margins=[20,30,40,50,60].map(m=>[`${m} %`,money(v.cost/(1-m/100)),money(v.cost/(1-m/100)-v.cost)]);
        return result('Margen sobre ventas', pct(margin), [item('Beneficio unitario', money(profit)), item('Markup sobre coste', Number.isFinite(markup) ? pct(markup) : '∞'), item('Beneficio total', money(profit * v.units)), item('Precio para margen objetivo', Number.isFinite(targetPrice) ? money(targetPrice) : 'No definido')], 'Compara siempre coste y precio con el mismo criterio de impuestos.', `<h3 class="result-subheading">Escenarios de precio por margen</h3>${table(['Margen objetivo','Precio necesario','Beneficio/unidad'],margins)}`);
      }
      case 'break-even': {
        const contribution = v.price - v.variable;
        if (contribution <= 0) throw new Error('El precio debe ser mayor que el coste variable unitario.');
        const units = v.fixed / contribution, revenue = Math.ceil(units) * v.price;
        const projectedProfit = v.expected * contribution - v.fixed;
        const safety = v.expected ? (v.expected - units) / v.expected * 100 : 0;
        return result('Unidades para equilibrio', integer(Math.ceil(units)), [item('Ventas para equilibrio', money(revenue)), item('Margen contribución/unidad', money(contribution)), item('Beneficio con ventas previstas', money(projectedProfit)), item('Margen de seguridad', pct(safety))], 'Redondea hacia arriba porque una fracción de unidad no cubre el coste completo.');
      }
      case 'dismissal-compensation': {
        const motor = nomina();
        const datos = { inicio: v.start, fin: v.end, salarioAnual: v.salary };
        const r = motor.indemnizacion({ tipo: v.type, ...datos });
        const reglas = {
          objective: '20 días de salario por año de servicio, con un máximo de 12 mensualidades.',
          unfair: r.tramos.length
            ? '45 días por año hasta el 11 de febrero de 2012 y 33 días por año desde entonces.'
            : '33 días de salario por año de servicio, con un máximo de 24 mensualidades.',
          temporary: '12 días de salario por año. Es la referencia de los contratos temporales firmados desde 2015.',
        };
        const tramos = r.tramos.length ? `<h3 class="result-subheading">Dos tramos por antigüedad</h3>${table(['Periodo', 'Meses', 'Días de salario', 'Importe'], [
          ['Hasta el 11-02-2012', integer(r.tramos[0].meses), number(r.tramos[0].dias), money(r.tramos[0].dias * r.diario)],
          ['Desde el 12-02-2012', integer(r.tramos[1].meses), number(r.tramos[1].dias), money(r.tramos[1].dias * r.diario)],
        ])}` : '';
        const otras = v.type === 'temporary' ? '' : `<h3 class="result-subheading">La causa cambia el importe</h3>${table(['Calificación', 'Días', 'Indemnización'], ['objective', 'unfair'].map(tipo => {
          const x = motor.indemnizacion({ tipo, ...datos });
          return [tipo === 'objective' ? 'Objetivo procedente' : 'Improcedente', number(x.dias), money(x.importe)];
        }))}`;
        return result('Indemnización estimada', money(r.importe), [
          item(v.type === 'temporary' ? 'Meses de contrato' : 'Meses que computan', integer(r.meses)),
          item('Días de salario', number(r.dias)),
          item('Salario diario (anual ÷ 365)', money(r.diario)),
          item('Tope legal', r.tope ? `Aplicado: ${integer(r.tope)} días` : 'No se alcanza'),
        ], `${reglas[v.type]} Importe bruto y orientativo.`, tramos + otras);
      }
      case 'severance': {
        const f = nomina().finiquito({
          inicio: v.start, fin: v.end, salarioAnual: v.salary, pagas: Number(v.payments), anuales: v.annualVacation,
          disfrutadas: v.takenVacation, devengo: v.accrual, preaviso: v.notice, otros: v.other, causa: v.cause,
        });
        const signo = importe => importe < 0 ? `−${money(-importe)}` : money(importe);
        const rows = [
          [`Salario del último mes (${integer(f.diasMes)} días)`, money(f.salario)],
          [f.vacaciones.pendientes < 0 ? `Vacaciones disfrutadas de más (${number(-f.vacaciones.pendientes)} días)` : `Vacaciones pendientes (${number(f.vacaciones.pendientes)} días)`, signo(f.importeVacaciones)],
        ];
        if (Number(v.payments) === 14) {
          rows.push(['Paga extra de verano', money(f.extra.verano)], ['Paga extra de Navidad', money(f.extra.navidad)]);
        }
        if (f.importePreaviso) rows.push([`Preaviso que faltó (${integer(v.notice)} días)`, signo(f.importePreaviso)]);
        if (f.otros) rows.push(['Otros conceptos', signo(f.otros)]);
        rows.push(['Finiquito', signo(f.total)]);
        if (f.compensacion) rows.push([`Indemnización (${number(f.compensacion.dias)} días de salario)`, money(f.compensacion.importe)], ['Total', signo(f.totalConIndemnizacion)]);
        return result(f.compensacion ? 'Finiquito e indemnización' : 'Finiquito bruto', signo(f.totalConIndemnizacion), [
          item('Finiquito', signo(f.total)),
          item('Indemnización', f.compensacion ? money(f.compensacion.importe) : 'No incluida'),
          item('Vacaciones generadas este año', `${number(f.vacaciones.generadas)} días`),
          item('Salario de un mes', money(f.mensual)),
        ], 'Importes brutos. En el finiquito se descuentan IRPF y cotización; la indemnización legal por despido suele estar exenta de IRPF hasta 180.000 €.', table(['Concepto', 'Importe'], rows));
      }
      case 'net-salary': {
        const motor = nomina();
        const opciones = {
          pagas: Number(v.payments), territorio: v.territory, contrato: v.contract, situacion: Number(v.family), hijos: v.children,
          menores3: v.childrenUnder3, hijosEnteros: v.childrenShare === 'entero', edad: v.age, tipoManual: v.manualRate, otras: v.other,
        };
        const inverso = v.direction === 'net-to-gross';
        const bruto = inverso ? motor.brutoDesdeNeto(v.gross, opciones) : v.gross;
        const n = motor.neto(bruto, opciones);
        const cotizacionMes = n.cotizacion.total / 12, brutoPaga = bruto / n.pagas;
        const otrasMes = v.other / 12;
        const filas = [
          ['Salario bruto del mes', money(brutoPaga)],
          [`Cotización a la Seguridad Social`, `−${money(cotizacionMes)}`],
          [`Retención de IRPF (${pct(n.irpf.tipo)})`, `−${money(brutoPaga * n.irpf.tipo / 100)}`],
        ];
        if (otrasMes) filas.push(['Otras deducciones', `−${money(otrasMes)}`]);
        filas.push(['Neto del mes', money(n.mensual)]);
        const subidas = [1000, 2000, 3000].map(subida => {
          const m = motor.neto(bruto + subida, opciones), cambio = (m.anual - n.anual) / 12;
          return [`+${integer(subida)} € brutos al año`, pct(m.irpf.tipo), `${cambio < 0 ? '−' : '+'}${money(Math.abs(cambio))}`];
        });
        const salto = motor.saltoForal(bruto, opciones);
        const aviso = salto ? `<p class="result-note"><strong>Zona de salto:</strong> con ${money(salto.limite)} brutos al año cobrarías ${money(salto.diferencia)} netos más, porque la tabla foral aplica su porcentaje a todo el sueldo.</p>` : '';
        const foral = motor.FORALES.has(v.territory);
        const nota = foral
          ? 'Retención según la tabla foral de 2026, la vigente hasta que la diputación publique la de 2027.'
          : v.territory === 'manual' ? 'Retención con el porcentaje que has indicado.' : 'Retención según el algoritmo de 2027 de la Agencia Tributaria.';
        const items = [
          item('Neto al año', money(n.anual)),
          ...(n.pagas === 14 ? [item('Cada paga extra', money(n.extra))] : []),
          item(`IRPF al año (${pct(n.irpf.tipo)})`, money(n.irpf.importe)),
          item(`Seguridad Social al año (${pct(n.cotizacion.tipo)})`, money(n.cotizacion.total)),
          item('Te quedas con', pct(n.anual / bruto * 100)),
        ];
        const extra = `${aviso}<h3 class="result-subheading">Tu nómina de un mes normal</h3>${table(['Concepto', 'Importe'], filas)}<h3 class="result-subheading">Si te suben el sueldo</h3>${table(['Subida', 'Nuevo IRPF', 'Cambio al mes'], subidas)}`;
        return inverso
          ? result('Bruto anual que necesitas', money(bruto), [item('Neto al mes', money(n.mensual)), ...items], nota, extra)
          : result('Cobras al mes', money(n.mensual), items, nota, extra);
      }
      case 'vacation-days': {
        const r = nomina().vacaciones({ inicio: v.start, fin: v.end, anuales: v.annual, disfrutadas: v.taken });
        return result('Vacaciones pendientes estimadas', `${number(r.pendientes)} días`, [
          item('Generadas este año', `${number(r.generadas)} días`),
          item('Ya disfrutadas', `${number(v.taken)} días`),
          item('Días trabajados del año', integer(r.trabajados)),
          item('Generas cada mes', `${number(v.annual / 12)} días`),
        ], 'Solo cuenta el año natural de la fecha final. El convenio puede fijar otro periodo o su propia regla de redondeo.');
      }
      case 'employer-cost': {
        const motor = nomina();
        const salario = v.gross + v.bonus;
        const atep = v.activity === 'custom' ? v.customActivity : Number(v.activity);
        const c = motor.costeEmpresa(salario, { contrato: v.contract, atep });
        const n = motor.neto(salario, { contrato: v.contract });
        const total = c.total + v.other;
        const tipos = motor.DATOS.cotizacion.empresa;
        const temporal = v.contract !== 'indefinido';
        const filas = [
          ['Contingencias comunes', pct(tipos.comunes), c.partidas.comunes],
          ['Desempleo', pct(temporal ? tipos.desempleoTemporal : tipos.desempleoIndefinido), c.partidas.desempleo],
          ['Accidentes de trabajo', pct(atep), c.partidas.accidentes],
          ['Equidad intergeneracional (MEI)', pct(tipos.mei), c.partidas.mei],
          ['Formación profesional', pct(tipos.formacion), c.partidas.formacion],
          ['Fogasa', pct(tipos.fogasa), c.partidas.fogasa],
        ];
        if (c.partidas.solidaridad) filas.push(['Cotización de solidaridad', 'por tramos', c.partidas.solidaridad]);
        const reparto = [
          ['Neto que recibe la persona', n.anual], ['IRPF que se le retiene', n.irpf.importe],
          ['Seguridad Social de la persona', n.cotizacion.total], ['Seguridad Social de la empresa', c.cotizacion],
        ];
        if (v.other) reparto.push(['Otros costes', v.other]);
        const extra = `<h3 class="result-subheading">Qué paga la empresa a la Seguridad Social</h3>${table(['Concepto', 'Tipo', 'Al año'], [...filas.map(f => [f[0], f[1], money(f[2])]), ['Total', pct(c.tipo), money(c.cotizacion)]])}<h3 class="result-subheading">Adónde va el dinero</h3>${table(['Destino', 'Al año', 'Parte'], reparto.map(f => [f[0], money(f[1]), pct(f[1] / total * 100)]))}`;
        return result('Coste anual para la empresa', money(total), [
          item('Coste medio al mes', money(total / 12)),
          item('Cotización de la empresa', money(c.cotizacion)),
          item('Coste por cada 100 € brutos', money(c.total / salario * 100)),
          item('Neto de la persona al mes', money(n.media)),
        ], 'El neto usa el IRPF general de una persona sin hijos. Bonificaciones y convenio pueden cambiar el coste.', extra);
      }
      case 'marketing-roas-cac': {
        if (v.spend <= 0) throw new Error('La inversión publicitaria debe ser mayor que cero.');
        const roas = v.revenue / v.spend;
                const cac = v.customers > 0 ? v.spend / v.customers : 0;
        const grossContribution = v.revenue * v.grossMargin / 100 - v.spend - v.otherCosts;
        const roi = grossContribution / (v.spend + v.otherCosts) * 100;
        const breakEvenRoas = v.grossMargin > 0 ? 100 / v.grossMargin : 0;
        return result('ROAS de la campaña', `${number(roas)}x`, [item('Ingresos atribuidos', money(v.revenue)), item('CAC publicitario', v.customers > 0 ? money(cac) : '—'), item('Contribución tras margen y campaña', money(grossContribution)), item('ROI: contribución sobre lo invertido', pct(roi)), item('ROAS de equilibrio aproximado', `${number(breakEvenRoas)}x`)], 'El ROAS mide ingresos atribuidos por euro invertido; no equivale a beneficio. La atribución y el margen bruto cambian la lectura.');
      }
      case 'customer-profitability': {
        if (v.customers <= 0) throw new Error('El número de clientes debe ser mayor que cero.');
        const costs = v.directCosts + v.acquisition + v.otherCosts;
        const profit = v.revenue - costs;
        const per = profit / v.customers;
        const revenuePer = v.revenue / v.customers;
        const costPer = costs / v.customers;
        const margin = v.revenue > 0 ? profit / v.revenue * 100 : 0;
        return result('Beneficio medio por cliente', money(per), [item('Beneficio total estimado', money(profit)), item('Ingresos por cliente', money(revenuePer)), item('Coste total por cliente', money(costPer)), item('Margen después de costes atribuidos', pct(margin)), item('Clientes analizados', integer(v.customers))], 'Incluye solo costes atribuibles de forma coherente al mismo grupo y periodo.');
      }
      case 'vat-calculator': {
        const rate = v.ratePreset === 'custom' ? Number(v.customRate) : Number(v.ratePreset);
        if (!(rate >= 0 && rate <= 100)) throw new Error('El tipo de IVA debe estar entre 0 y 100 %.');
        const factor = 1 + rate / 100;
        let base, total;
        if (v.direction === 'remove') { total = v.amount; base = factor ? total / factor : total; }
        else { base = v.amount; total = base * factor; }
        const vat = total - base;
        return result(v.direction === 'remove' ? 'Base sin IVA' : 'Total con IVA', money(v.direction === 'remove' ? base : total), [item('Base imponible', money(base)), item(`IVA · ${number(rate)} %`, money(vat)), item('Total', money(total))], 'Comprueba que el tipo elegido corresponde realmente a la operación. La herramienta no determina qué tipo fiscal es aplicable.');
      }
      case 'percentage-calculator': {
        let value = 0, label = 'Resultado';
        if (v.mode === 'of') { value = v.a / 100 * v.b; label = `${number(v.a)} % de ${number(v.b)}`; }
        else if (v.mode === 'ratio') { if (v.b === 0) throw new Error('El valor B no puede ser cero.'); value = v.a / v.b * 100; label = 'Porcentaje'; }
        else if (v.mode === 'change') { if (v.a === 0) throw new Error('El valor inicial no puede ser cero.'); value = (v.b - v.a) / v.a * 100; label = 'Variación porcentual'; }
        else if (v.mode === 'increase') { value = v.a * (1 + v.b/100); label = 'Valor tras aumentar'; }
        else if (v.mode === 'discount') { value = v.a * (1 - v.b/100); label = 'Valor tras reducir'; }
        else if (v.mode === 'original') { const factor = 1 + v.b/100; if (Math.abs(factor) < 1e-12) throw new Error('Ese porcentaje no permite recuperar un valor original.'); value = v.a / factor; label = 'Valor original'; }
        const isPct = ['ratio','change'].includes(v.mode);
        return result(label, isPct ? pct(value) : number(value), [item('Valor A', number(v.a)), item('Valor B', number(v.b))], 'Pasar del 10 % al 12 % son 2 puntos porcentuales, pero un 20 % más.');
      }
      case 'unit-converter': {
        const defs = {
          length:{m:{label:'Metros',factor:1},km:{label:'Kilómetros',factor:1000},cm:{label:'Centímetros',factor:.01},mm:{label:'Milímetros',factor:.001},mi:{label:'Millas',factor:1609.344},yd:{label:'Yardas',factor:.9144},ft:{label:'Pies',factor:.3048},in:{label:'Pulgadas',factor:.0254}},
          mass:{kg:{label:'Kilogramos',factor:1},g:{label:'Gramos',factor:.001},mg:{label:'Miligramos',factor:.000001},lb:{label:'Libras',factor:.45359237},oz:{label:'Onzas',factor:.028349523125},t:{label:'Toneladas',factor:1000}},
          volume:{l:{label:'Litros',factor:1},ml:{label:'Mililitros',factor:.001},m3:{label:'Metros cúbicos',factor:1000},gal_us:{label:'Galones US',factor:3.785411784},qt_us:{label:'Cuartos US',factor:.946352946},cup_us:{label:'Tazas US',factor:.2365882365}},
          speed:{ms:{label:'m/s',factor:1},kmh:{label:'km/h',factor:1/3.6},mph:{label:'mph',factor:.44704},knot:{label:'Nudos',factor:.5144444444}},
          data:{B:{label:'Bytes',factor:1},KB:{label:'KB · decimal',factor:1000},MB:{label:'MB · decimal',factor:1e6},GB:{label:'GB · decimal',factor:1e9},KiB:{label:'KiB · binario',factor:1024},MiB:{label:'MiB · binario',factor:1048576},GiB:{label:'GiB · binario',factor:1073741824}},
          temperature:{C:{label:'°C'},F:{label:'°F'},K:{label:'K'}}
        };
        const dim=defs[v.dimension]; if(!dim || !dim[v.from] || !dim[v.to]) throw new Error('Selecciona unidades compatibles con la magnitud elegida.');
        const dimensionLabels={length:'Longitud',mass:'Masa',volume:'Volumen',temperature:'Temperatura',speed:'Velocidad',data:'Datos / almacenamiento'};
        let converted, factorText='';
        if(v.dimension==='temperature'){
          let c;if(v.from==='C')c=v.value;else if(v.from==='F')c=(v.value-32)*5/9;else c=v.value-273.15;
          if(v.to==='C')converted=c;else if(v.to==='F')converted=c*9/5+32;else converted=c+273.15; factorText='Transformación de temperatura';
        } else { const factor=dim[v.from].factor/dim[v.to].factor; const base=v.value*dim[v.from].factor; converted=base/dim[v.to].factor; factorText=`Factor de conversión: × ${number(factor)}`; }
        return result('Valor convertido', number(converted), [item('Origen', `${number(v.value)} ${dim[v.from].label}`), item('Destino', `${number(converted)} ${dim[v.to].label}`), item('Magnitud', dimensionLabels[v.dimension] || v.dimension), item('Relación', factorText)], 'El valor mostrado se redondea para lectura; el cálculo utiliza los factores definidos en la herramienta.');
      }
      case 'date-difference': {
        const rawDays = daysBetween(v.start, v.end, Boolean(v.inclusive));
        if (!(rawDays >= 0)) throw new Error('La fecha final debe ser igual o posterior a la inicial.');
        const start = new Date(`${v.start}T12:00:00`), end = new Date(`${v.end}T12:00:00`);
        let business = 0;
        const cursor = new Date(start);
        while (cursor <= end) {
          const day = cursor.getDay();
          if (day !== 0 && day !== 6) business++;
          cursor.setDate(cursor.getDate()+1);
        }
        if (!v.inclusive && start <= end) {
          const day=end.getDay(); if (day!==0 && day!==6) business=Math.max(0,business-1);
        }
        business = Math.max(0, business - Number(v.holidays || 0));
        const weeks = rawDays / 7;
        return result('Días entre fechas', `${integer(rawDays)} días`, [item('Semanas equivalentes', number(weeks)), item('Días laborables estimados', integer(business)), item('Festivos restados', integer(v.holidays || 0)), item('Conteo inclusivo', v.inclusive ? 'Sí' : 'No')], 'Los días laborables se estiman de lunes a viernes y restan los festivos que tú indiques; no consulta calendarios oficiales.');
      }
      default: throw new Error('Herramienta no reconocida.');
    }
  }

  // Las letras con tilde se separan en letra y tilde, así «acción» o «mañana» también cambian de estilo.
  const DOUBLE = { C:0x2102, H:0x210D, N:0x2115, P:0x2119, Q:0x211A, R:0x211D, Z:0x2124 };
  function transformStyle(text, caps, lower, digits = null, special = null) {
    return Array.from(String(text).normalize('NFD')).map(ch => {
      const code = ch.codePointAt(0);
      if (special?.[ch]) return String.fromCodePoint(special[ch]);
      if (code >= 65 && code <= 90) return String.fromCodePoint(caps + code - 65);
      if (code >= 97 && code <= 122) return String.fromCodePoint(lower + code - 97);
      if (digits && code >= 48 && code <= 57) return String.fromCodePoint(digits + code - 48);
      return ch;
    }).join('').normalize('NFC');
  }
  const addMark = (text, mark) => Array.from(String(text)).map(ch => /\s/.test(ch) ? ch : ch + mark).join('');

  function renderFonts(text) {
    const styles = [
      ['Negrita', transformStyle(text, 0x1D5D4, 0x1D5EE, 0x1D7EC)],
      ['Negrita con remates', transformStyle(text, 0x1D400, 0x1D41A, 0x1D7CE)],
      ['Cursiva', transformStyle(text, 0x1D608, 0x1D622)],
      ['Negrita cursiva', transformStyle(text, 0x1D63C, 0x1D656)],
      ['Letra ligada', transformStyle(text, 0x1D4D0, 0x1D4EA)],
      ['Gótica', transformStyle(text, 0x1D56C, 0x1D586)],
      ['Doble trazo', transformStyle(text, 0x1D538, 0x1D552, 0x1D7D8, DOUBLE)],
      ['Máquina de escribir', transformStyle(text, 0x1D670, 0x1D68A, 0x1D7F6)],
      ['Ancha', transformStyle(text, 0xFF21, 0xFF41, 0xFF10)],
      ['Subrayada', addMark(text, '\u0332')],
      ['Tachada', addMark(text, '\u0336')],
    ];
    return styles.map(([name, value]) => `<div class="font-result"><small>${name}</small><output>${escapeHtml(value)}</output><button class="btn js-copy-output" type="button" aria-label="Copiar en ${name.toLowerCase()}">Copiar</button></div>`).join('');
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  }

  function renderCounter(v) {
    const text = v.text || '';
    const limit = v.preset === 'custom' ? Number(v.customLimit) : Number(v.preset);
    const chars = Array.from(text).length, words_ = text.trim() ? text.trim().split(/\s+/).length : 0;
    const remaining = limit - chars, progress = limit ? chars / limit * 100 : 0;
    const tags = (text.match(/#[\p{L}\p{N}_]+/gu) || []).length;
    const over = remaining < 0;
    const lead = words(over ? `Te pasas por ${integer(-remaining)}. El límite es ${integer(limit)}.` : `Te quedan ${integer(remaining)} de ${integer(limit)}.`)
      + `<div class="progress"><span style="width:${clamp(progress,0,100)}%"></span></div>`;
    return result('Caracteres', integer(chars), [
      item('Palabras', integer(words_)),
      item('Hashtags', `<span class="${tags > 5 ? 'negative' : ''}">${integer(tags)}${tags > 5 ? ', el máximo es 5' : ''}</span>`),
      ...(v.preset === '2200' && chars > 125 ? [item('Se lee antes de «más»', `${escapeHtml(Array.from(text).slice(0, 125).join('').trim())}…`)] : [])
    ], '', '', lead);
  }

  function formatInstagramText(text) {
    return String(text || '').split(/\r?\n/).map(line => line.trim()).map(line => line === '' ? '\u2800' : line).join('\n').trim();
  }

  // Contenido de la hoja de resultados. scripts/generar_resultados.js lo usa para que cada página llegue ya con su primer resultado.
  function render(id, v) {
    if (id === 'instagram-fonts') return renderFonts(v.text || '');
    if (id === 'instagram-counter') return renderCounter(v);
    if (id === 'instagram-spaces') {
      const formatted = formatInstagramText(v.text);
      return `<label for="formatted-output"><b>Texto listo para pegar</b></label><textarea id="formatted-output" class="preparado" readonly>${escapeHtml(formatted)}</textarea>${words(`${integer(Array.from(formatted).length)} caracteres, de 2.200 que caben en un pie de foto.`)}<button class="btn btn-primary js-copy-main" type="button">Copiar texto</button>`;
    }
    return calculate(id, v);
  }

  // «1.4:3.6:1.5:3.9»: el RPM bajo y el alto de un país en euros y en dólares.
  const countryRates = text => { const values = text.split(':').map(Number); return { EUR:values.slice(0, 2), USD:values.slice(2, 4) }; };

  // Lo que deja cada red según la rueda de la portada: la cifra, sin símbolo, y su valor más alto.
  function wheelValue(network, amount, rates, country, code = 'EUR') {
    if (network.tramos) {
      const text = network.tramos.find(([limit]) => amount <= limit)?.[1] || network.tramos.at(-1)[1];
      return { text, high:Number(text.split(' a ').at(-1).replaceAll('.', '')) };
    }
    if (network.pagan && !network.pagan.includes(country)) return { text:'0', high:0 };
    const [low, high] = (network.rpm || rates)[code];
    return { text:cashRange(amount / 1000 * low, amount / 1000 * high, code).replace(/[\s\u00a0]*(US\$|€)/, ''), high:amount / 1000 * high };
  }

  async function copyText(text, button) {
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      const area = document.createElement('textarea'); area.value = text; document.body.appendChild(area); area.select(); document.execCommand('copy'); area.remove();
    }
    if (button.dataset.label) return;
    button.dataset.label = button.textContent; button.textContent = 'Copiado';
    setTimeout(() => { button.textContent = button.dataset.label; delete button.dataset.label; }, 1400);
  }

  function reportText(output) {
    const drawings = [...(output?.querySelectorAll('.chart, .no-export') || [])];
    const closed = [...(output?.querySelectorAll('details:not([open])') || [])];
    drawings.forEach(node => { node.hidden = true; });
    closed.forEach(node => { node.open = true; });
    const text = cleanReportText(output?.innerText);
    drawings.forEach(node => { node.hidden = false; });
    closed.forEach(node => { node.open = false; });
    return text;
  }

  const loadScript = src => new Promise((resolve, reject) => {
    const script = document.createElement('script');
    Object.assign(script, { src, crossOrigin:'anonymous', referrerPolicy:'no-referrer', onload:resolve, onerror:reject });
    document.head.appendChild(script);
  });

  function cleanReportText(text) {
    return String(text || '').replace(/\u00a0/g, ' ').replace(/[ \t]+/g, ' ').replace(/\n{3,}/g, '\n\n').trim();
  }

  function fieldLabel(element) {
    if (!element?.id) return element?.name || 'Dato';
    return document.querySelector(`label[for="${element.id}"]`)?.textContent?.trim() || element.name || 'Dato';
  }

  function collectInputs(form) {
    if (!form) return [];
    return Array.from(form.elements || []).filter(el => el.name && !['submit','reset','button','file'].includes(el.type)).map(el => {
      if (el.type === 'checkbox') return [fieldLabel(el), el.checked ? 'Sí' : 'No'];
      const value = el.tagName === 'SELECT' ? el.options[el.selectedIndex]?.text : el.value;
      return [fieldLabel(el), String(value ?? '').trim()];
    }).filter(([, value]) => value !== '');
  }

  function buildClientReport(panel, output) {
    const form = document.querySelector('.tool-form');
    const title = panel?.dataset.reportTitle || form?.dataset.toolTitle || document.querySelector('h1')?.textContent || 'Resultado Clicivo';
    const inputs = collectInputs(form);
    const lines = [title, `Fecha: ${new Date().toLocaleDateString('es-ES')}`, ''];
    if (inputs.length) {
      lines.push('DATOS UTILIZADOS');
      inputs.forEach(([label, value]) => lines.push(`• ${label}: ${value}`));
      lines.push('');
    }
    lines.push('RESULTADO');
    lines.push(reportText(output));
    lines.push('', 'Resultado orientativo generado con Clicivo. Revisa los datos y contrasta documentación oficial o asesoramiento profesional cuando corresponda.', `Fuente: ${pageUrl()}`);
    return lines.join('\n');
  }

  function reportSlug(text) {
    return String(text || 'resultado').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 65);
  }

  async function downloadResultPdf(panel, output) {
    if (!window.jspdf) {
      try { await loadScript('https://cdnjs.cloudflare.com/ajax/libs/jspdf/4.2.1/jspdf.umd.min.js'); } catch { /* sin conexión se ofrece imprimir */ }
    }
    const jsPDF = window.jspdf?.jsPDF;
    if (!jsPDF) {
      window.print();
      return false;
    }
    const form = document.querySelector('.tool-form');
    const title = panel?.dataset.reportTitle || form?.dataset.toolTitle || 'Resultado Clicivo';
    const inputs = collectInputs(form);
    const result = reportText(output);
    const doc = new jsPDF({ unit:'mm', format:'a4' });
    const pageWidth = doc.internal.pageSize.getWidth();
    const pageHeight = doc.internal.pageSize.getHeight();
    const margin = 18;
    let y = 22;
    const ensureSpace = needed => {
      if (y + needed > pageHeight - 20) {
        doc.addPage();
        y = 22;
      }
    };
    const write = (text, size=10, options={}) => {
      doc.setFont('helvetica', options.bold ? 'bold' : 'normal');
      doc.setFontSize(size);
      doc.setTextColor(...(options.color || [48,57,79]));
      const lines = doc.splitTextToSize(String(text), pageWidth - margin*2);
      ensureSpace(lines.length * (size * .43) + 4);
      doc.text(lines, margin, y);
      y += lines.length * (size * .43) + (options.gap ?? 4);
    };
    doc.setFillColor(38,87,216);
    doc.rect(12, 12, pageWidth-24, 42, 'F');
    doc.setTextColor(255,255,255);
    doc.setFont('helvetica','bold');
    doc.setFontSize(11);
    doc.text('Clicivo', margin, 25);
    doc.setFontSize(17);
    const titleLines = doc.splitTextToSize(title, pageWidth-margin*2);
    doc.text(titleLines, margin, 36);
    doc.setFont('helvetica','normal');
    doc.setFontSize(9);
    doc.text(`Generado el ${new Date().toLocaleDateString('es-ES')}`, margin, 49);
    y = 66;
    if (inputs.length) {
      write('Datos utilizados', 13, {bold:true, color:[22,36,82], gap:5});
      inputs.forEach(([label,value]) => write(`${label}: ${value}`, 9.5, {gap:2.5}));
      y += 4;
    }
    write('Resultado', 13, {bold:true, color:[22,36,82], gap:5});
    const blocks = result.split('\n').filter(Boolean);
    blocks.forEach((line, index) => write(line, index === 0 ? 12 : 9.5, {bold:index === 0, gap:3.5}));
    y += 4;
    write('Ten en cuenta', 12, {bold:true, color:[22,36,82], gap:5});
    write('El resultado depende de los datos que has escrito y es orientativo. Compruébalo con un profesional antes de tomar una decisión importante.', 8.8, {color:[92,102,124], gap:4});
    write(pageUrl(), 8.2, {color:[37,99,235], gap:2});
    const pages = doc.getNumberOfPages();
    for (let i=1;i<=pages;i++) {
      doc.setPage(i);
      doc.setDrawColor(225,230,240);
      doc.line(margin, pageHeight-14, pageWidth-margin, pageHeight-14);
      doc.setTextColor(120,128,145);
      doc.setFontSize(8);
      doc.text(`Clicivo · página ${i} de ${pages}`, margin, pageHeight-9);
    }
    doc.save(`clicivo-${reportSlug(title)}.pdf`);
    return true;
  }

  const RECENTS_KEY = 'clicivo:recent:v1';

  function safeJsonRead(key, fallback = []) {
    try { const value = JSON.parse(localStorage.getItem(key) || 'null'); return value ?? fallback; } catch { return fallback; }
  }

  function downloadCsv(filename, rows) {
    const csv = rows.map(row => row.map(value => `"${String(value ?? '').replace(/"/g,'""')}"`).join(',')).join('\r\n');
    const blob = new Blob(['﻿'+csv], { type:'text/csv;charset=utf-8' });
    const url = URL.createObjectURL(blob); const a=document.createElement('a'); a.href=url; a.download=filename; document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(url),500);
  }

  function compareYoutubePeriods(values) {
    const readPeriod = (viewsText, revenueText, label) => {
      const views = viewsText.trim();
      const revenue = revenueText.trim().match(/^(\d+)(?:[,.](\d{1,2}))?$/);
      if (!/^\d+$/.test(views) || BigInt(views) === 0n) {
        throw new Error(`Escribe las visitas del periodo ${label} con números, sin puntos y mayor que cero.`);
      }
      if (!revenue) {
        throw new Error(`Escribe los ingresos del periodo ${label} con dos decimales como mucho.`);
      }
      const viewCount = BigInt(views);
      const revenueCents = BigInt(revenue[1] + (revenue[2] || '').padEnd(2, '0'));
      const rpm = Number(revenueCents) / Number(viewCount) * 10;
      return {views: viewCount, revenueCents, rpm};
    };
    const base = readPeriod(values.baseViews, values.baseRevenue, 'anterior');
    const current = readPeriod(values.currentViews, values.currentRevenue, 'nuevo');
    // Round the counterfactual revenue to the nearest cent before assigning the remainder to RPM.
    const atBaseRpm = (base.revenueCents * current.views + base.views / 2n) / base.views;
    const changeCents = current.revenueCents - base.revenueCents;
    return {
      base, current, changeCents,
      viewEffect: atBaseRpm - base.revenueCents,
      rpmEffect: current.revenueCents - atBaseRpm,
      percent: base.revenueCents ? Number(changeCents) / Number(base.revenueCents) * 100 : null,
    };
  }

  function initYoutubeComparison() {
    const form = document.querySelector('[data-youtube-comparison]');
    if (!form) return;
    const output = form.querySelector('[data-comparison-result]');
    const summary = form.querySelector('[data-comparison-summary]');
    const status = form.querySelector('[data-comparison-status]');
    const error = form.querySelector('[data-comparison-error]');
    let rows = [];

    const clear = () => {
      output.hidden = true;
      rows = [];
      error.textContent = '';
      status.textContent = '';
    };
    const render = example => {
      clear();
      try {
        const values = Object.fromEntries(new FormData(form));
        const {base, current, changeCents, viewEffect, rpmEffect, percent} = compareYoutubePeriods(values);
        const currency = values.currency;
        const format = new Intl.NumberFormat('es-ES', {style: 'currency', currency, minimumFractionDigits: 2, maximumFractionDigits: 2});
        const rpmFormat = new Intl.NumberFormat('es-ES', {maximumFractionDigits: 6});
        const moneyFromCents = (cents, signed = false) => {
          const whole = cents / 100n;
          const fraction = ((cents < 0n ? -cents : cents) % 100n).toString().padStart(2, '0');
          const parts = format.formatToParts(cents < 0n && whole === 0n ? -0 : whole);
          const amount = parts.map(part => part.type === 'fraction' ? fraction : part.value).join('');
          return signed && cents > 0n ? `+${amount}` : amount;
        };
        const decimalCents = cents => {
          const digits = (cents < 0n ? -cents : cents).toString().padStart(3, '0');
          return `${cents < 0n ? '-' : ''}${digits.slice(0, -2)}.${digits.slice(-2)}`;
        };
        const change = moneyFromCents(changeCents, true);
        const percentMessage = percent === null
          ? 'En el periodo anterior no hubo ingresos, así que no hay porcentaje.'
          : `Es un ${pct(Math.abs(percent))} ${percent < 0 ? 'menos' : 'más'} que antes.`;
        const metrics = table(['', 'Antes', 'Ahora'], [
          ['Visitas', n0.format(base.views), n0.format(current.views)],
          ['Ingresos', moneyFromCents(base.revenueCents), moneyFromCents(current.revenueCents)],
          [`RPM (${currency})`, rpmFormat.format(base.rpm), rpmFormat.format(current.rpm)],
        ]);
        summary.innerHTML = result('Cambio de ingresos', change, [
          item('Por las visitas', moneyFromCents(viewEffect, true)),
          item('Por el RPM', moneyFromCents(rpmEffect, true)),
        ], '', metrics, words(percentMessage));
        rows = [
          ['Dato', 'Antes', 'Ahora', 'Cambio', 'Unidad'],
          ['Visitas', base.views, current.views, current.views - base.views, 'visitas'],
          ['Ingresos', decimalCents(base.revenueCents), decimalCents(current.revenueCents), decimalCents(changeCents), currency],
          ['RPM', base.rpm.toFixed(6), current.rpm.toFixed(6), (current.rpm - base.rpm).toFixed(6), currency],
          ['Cambio por las visitas', '', '', decimalCents(viewEffect), currency],
          ['Cambio por el RPM', '', '', decimalCents(rpmEffect), currency],
          ['Cambio en porcentaje', '', '', percent === null ? '' : percent.toFixed(2), '%'],
        ];
        output.hidden = false;
        status.textContent = example ? 'Ejemplo cargado.' : `Cambio de ingresos: ${change}.`;
        if (!example) track('tool_complete', {tool_id: 'youtube-rpm-revenue', result_type: 'period_comparison'});
      } catch (problem) {
        error.textContent = problem.message;
      }
    };

    form.addEventListener('input', clear);
    form.addEventListener('submit', event => { event.preventDefault(); render(false); });
    form.querySelector('[data-comparison-example]').addEventListener('click', () => {
      const example = {currency, baseViews: '20000', baseRevenue: '80', currentViews: '30000', currentRevenue: '90'};
      Object.entries(example).forEach(([name, value]) => { form.elements.namedItem(name).value = value; });
      render(true);
    });
    const chosen = form.elements.namedItem('currency');
    const follow = () => { if (chosen.value !== currency) { chosen.value = currency; clear(); } };
    chosen.addEventListener('change', () => setCurrency(chosen.value, true));
    currencyListeners.push(follow);
    chosen.value = currency;
    form.querySelector('[data-comparison-export]').addEventListener('click', () => {
      if (rows.length) downloadCsv('comparacion-rpm-youtube.csv', rows);
    });
    form.hidden = false;
  }

  function parseGrowthHistory(text) {
    const records = [];
    const seen = new Set();
    let hasHeader = false;
    for (const [index, rawLine] of text.replace(/^\uFEFF/, '').split(/\r?\n/).entries()) {
      const line = rawLine.trim();
      if (!line) continue;
      const separator = line.includes('\t') ? '\t' : line.includes(';') ? ';' : ',';
      const cells = line.split(separator).map(value => value.trim().replace(/^"([^"]*)"$/, '$1'));
      if (!records.length && !hasHeader && cells[0]?.toLowerCase() === 'fecha' && cells[1]?.toLowerCase() === 'seguidores') {
        hasHeader = true;
        continue;
      }
      const dayFirst = cells[0]?.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);
      const date = dayFirst ? `${dayFirst[3]}-${dayFirst[2].padStart(2, '0')}-${dayFirst[1].padStart(2, '0')}` : cells[0];
      const time = Date.parse(`${date}T00:00:00Z`);
      const invalid = (message) => new Error(`Línea ${index + 1}. ${message}`);
      if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || !Number.isFinite(time) || new Date(time).toISOString().slice(0, 10) !== date) {
        throw invalid('Introduce una fecha válida en formato DD/MM/AAAA o AAAA-MM-DD.');
      }
      const followersText = cells[1] || '';
      const followers = Number(followersText);
      if ((!hasHeader && cells.length !== 2) || !/^\d+$/.test(followersText) || !Number.isSafeInteger(followers)) {
        throw invalid('Introduce la fecha y un número entero de seguidores sin separadores de miles.');
      }
      if (seen.has(date)) throw invalid('Ya hay un dato para esa fecha. Conserva un solo registro por día.');
      seen.add(date);
      records.push({date, time, followers});
      if (records.length > 120) throw new Error('El historial admite hasta 120 fechas por análisis.');
    }
    if (records.length < 2) throw new Error('Introduce al menos dos fechas distintas para comparar el historial.');
    return records.sort((a, b) => a.time - b.time);
  }

  function growthHistoryPeriods(records) {
    const period = (start, end) => {
      const days = (end.time - start.time) / 86400000;
      const net = end.followers - start.followers;
      return {days, net, daily: net / days, percent: start.followers ? net / start.followers * 100 : null};
    };
    return {
      total: period(records[0], records.at(-1)),
      intervals: records.slice(1).map((end, index) => period(records[index], end))
    };
  }

  function initGrowthHistory() {
    const form = document.querySelector('[data-growth-history]');
    if (!form) return;
    const key = 'clicivo:instagram-history:v1';
    const { date, followers, history } = Object.fromEntries(['date','followers','history'].map(name => [name, form.elements.namedItem(name)]));
    const status = form.querySelector('[data-growth-status]');
    const error = form.querySelector('[data-growth-error]');
    const sheet = form.querySelector('[data-growth-sheet]');
    const output = form.querySelector('[data-growth-result]');
    const today = () => { const now = new Date(); return new Date(now - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10); };
    const shown = value => value.split('-').reverse().join('/');
    const short = value => new Date(`${value}T00:00:00`).toLocaleDateString('es-ES', { day:'numeric', month:'short' }).replace('.', '');
    let entries = [];
    const toRecords = () => entries.map(entry => ({ ...entry, time:Date.parse(`${entry.date}T00:00:00Z`) })).sort((a, b) => a.time - b.time);
    const save = () => {
      try {
        if (entries.length) localStorage.setItem(key, JSON.stringify(entries.map(entry => `${entry.date};${entry.followers}`).join('\n')));
        else localStorage.removeItem(key);
      } catch { status.textContent = 'Tu navegador no deja guardar datos. Descarga el archivo para no perderlos.'; }
    };
    const render = animate => {
      const records = toRecords();
      sheet.hidden = !records.length;
      if (!records.length) return;
      if (records.length === 1) {
        output.innerHTML = `${words(`Primer dato apuntado: ${integer(records[0].followers)} el ${shown(records[0].date)}. Con el siguiente saldrá la gráfica.`)}<button class="quitar no-export" type="button" data-remove="${records[0].date}">Quitar</button>`;
        return;
      }
      const { total, intervals } = growthHistoryPeriods(records);
      const first = records[0], last = records.at(-1), top = records.reduce((a, b) => b.followers > a.followers ? b : a);
      const start = first.time, up = total.net >= 0;
      const points = records.map(record => ({ x:(record.time - start) / 86400000, y:record.followers,
        ...(record === first ? { t:integer(record.followers), up:!up } : record === last ? { t:`${short(record.date)}, ${integer(record.followers)}`, up } : record === top && top.followers > last.followers ? { t:integer(record.followers), up:true } : {}) }));
      const rows = records.map((record, index) => {
        const previous = intervals[index - 1];
        return [shown(record.date), integer(record.followers), previous ? signed(previous.net) : '', `<button class="quitar" type="button" data-remove="${record.date}" aria-label="Quitar el dato del ${shown(record.date)}">Quitar</button>`];
      }).reverse();
      output.innerHTML = `${hero(`Desde el ${shown(first.date)}`, signed(total.net))}${words(`${total.percent === null ? '' : `Un ${number(Math.abs(total.percent))} % ${up ? 'más' : 'menos'}. `}${perDay(Math.abs(total.daily))} ${up ? 'ganados' : 'perdidos'} al día de media en ${integer(total.days)} días.`)}
        ${lineChart({ alt:`Evolución de ${integer(first.followers)} a ${integer(last.followers)} seguidores en ${records.length} datos`, points })}
        ${table(['Fecha','Seguidores','Cambio',''], rows)}`;
      drawCharts(output, animate);
    };
    const add = list => {
      const byDate = new Map(entries.map(entry => [entry.date, entry]));
      list.forEach(entry => byDate.set(entry.date, { date:entry.date, followers:entry.followers }));
      if (byDate.size > 120) throw new Error('Caben 120 fechas. Quita alguna antigua antes de añadir más.');
      entries = [...byDate.values()];
      save(); render(true);
    };
    form.addEventListener('submit', event => {
      event.preventDefault();
      error.textContent = status.textContent = '';
      const value = Number(followers.value);
      if (!date.value) { error.textContent = 'Elige la fecha.'; date.focus(); return; }
      if (!/^\d+$/.test(followers.value.trim()) || !Number.isSafeInteger(value)) { error.textContent = 'Escribe los seguidores con números, sin puntos.'; followers.focus(); return; }
      try { add([{ date:date.value, followers:value }]); followers.value = ''; status.textContent = 'Apuntado.'; track('history_add', { entries:entries.length }); } catch (problem) { error.textContent = problem.message; }
    });
    form.querySelector('[data-growth-import]').addEventListener('click', () => {
      error.textContent = status.textContent = '';
      try { const list = parseGrowthHistory(history.value); add(list); history.value = ''; status.textContent = `${list.length} fechas añadidas.`; } catch (problem) { error.textContent = problem.message; }
    });
    output.addEventListener('click', event => {
      const button = event.target.closest('[data-remove]');
      if (!button) return;
      entries = entries.filter(entry => entry.date !== button.dataset.remove);
      save(); render(false); status.textContent = 'Dato quitado.';
    });
    form.querySelector('[data-growth-export]').addEventListener('click', () => {
      const records = toRecords(), intervals = records.length > 1 ? growthHistoryPeriods(records).intervals : [];
      downloadCsv('evolucion-seguidores-instagram.csv', [['Fecha','Seguidores','Cambio','Al día'], ...records.map((record, index) => [record.date, record.followers, intervals[index - 1]?.net, intervals[index - 1]?.daily.toFixed(2)])]);
    });
    form.querySelector('[data-growth-reminder]').addEventListener('click', () => {
      const start = inDays(7).toISOString().slice(0, 10).replaceAll('-', '');
      const url = `${pageUrl()}#historial`;
      const file = ['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Clicivo//ES','BEGIN:VEVENT',`UID:seguidores-${start}@clicivo.com`,`DTSTAMP:${start}T080000Z`,`DTSTART:${start}T100000`,'DURATION:PT5M','RRULE:FREQ=WEEKLY','SUMMARY:Apuntar mis seguidores de Instagram',`DESCRIPTION:${url}`,`URL:${url}`,'BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:Apuntar mis seguidores','TRIGGER:PT0M','END:VALARM','END:VEVENT','END:VCALENDAR'].join('\r\n');
      const link = Object.assign(document.createElement('a'), { href:URL.createObjectURL(new Blob([file], { type:'text/calendar;charset=utf-8' })), download:'apuntar-seguidores.ics' });
      document.body.appendChild(link); link.click(); link.remove();
      status.textContent = 'Abre el archivo descargado para añadir el aviso a tu calendario.'; track('history_reminder');
    });
    form.querySelector('[data-growth-delete]').addEventListener('click', () => { entries = []; save(); render(false); status.textContent = 'Historial borrado.'; });
    const saved = safeJsonRead(key, '');
    if (typeof saved === 'string' && saved) {
      try { entries = parseGrowthHistory(saved).map(({ date:day, followers:total }) => ({ date:day, followers:total })); }
      catch { const [day, total] = saved.split(';'); if (/^\d{4}-\d{2}-\d{2}$/.test(day) && /^\d+$/.test(total || '')) entries = [{ date:day, followers:Number(total) }]; }
    }
    date.value = date.max = today();
    form.hidden = false;
    render(false);
  }

  function currentToolMeta() {
    const main=document.querySelector('[data-tool-page]');
    if (!main) return null;
    return { id:main.dataset.toolPage, title:main.dataset.toolTitle || document.querySelector('h1')?.textContent || 'Herramienta', path:main.dataset.toolPath || location.pathname };
  }

  function rememberRecentTool() {
    const meta=currentToolMeta(); if (!meta) return;
    const recent=safeJsonRead(RECENTS_KEY,[]).filter(x=>x.id!==meta.id); recent.unshift(meta); try { localStorage.setItem(RECENTS_KEY,JSON.stringify(recent.slice(0,8))); } catch { /* almacenamiento bloqueado */ }
  }

  function renderRecentTools() {
    const section=document.querySelector('[data-recent-section]'); const box=document.querySelector('[data-recent-tools]'); if (!section || !box) return;
    const items=safeJsonRead(RECENTS_KEY,[]).filter(x=>x?.id && String(x.path).startsWith('/es/')).slice(0,4);
    if (!items.length) return;
    box.innerHTML=items.map(x=>`<li><a class="btn" href="${escapeHtml(x.path)}">${escapeHtml(x.title)}</a></li>`).join('');
    section.hidden=false;
  }

  function initWebVitals() {
    if (!('PerformanceObserver' in window)) return;
    try {
      let cls=0;
      const poCls=new PerformanceObserver(list=>{ list.getEntries().forEach(e=>{ if (!e.hadRecentInput) cls += e.value; }); });
      poCls.observe({type:'layout-shift',buffered:true});
      const poLcp=new PerformanceObserver(list=>{ const entries=list.getEntries(); const last=entries[entries.length-1]; if (last) window.__clicivoLcp=Math.round(last.startTime); });
      poLcp.observe({type:'largest-contentful-paint',buffered:true});
      addEventListener('pagehide',()=>track('web_vitals',{lcp_ms:window.__clicivoLcp||0,cls:Number(cls.toFixed(3))}),{once:true});
    } catch {}
  }

  function initResultActions() {
    const panel = document.querySelector('.result-panel');
    const output = document.querySelector('#result-body');
    if (!panel || !output) return;
    const form=document.querySelector('.tool-form');
    const update = () => panel.classList.toggle('has-result', !output.classList.contains('result-placeholder') && Boolean(output.textContent.trim()));
    new MutationObserver(update).observe(output, { childList:true, subtree:true, attributes:true, attributeFilter:['class'] }); update();
    document.addEventListener('click', async event => {
      const toolId = form?.dataset.tool || 'unknown';
      const copy = event.target.closest('.js-copy-result');
      if (copy) { copyText(buildClientReport(panel, output), copy); track('result_copy', { tool_id:toolId, copy_type:'summary' }); }
      const pdf = event.target.closest('.js-download-pdf');
      if (pdf) { pdf.disabled = true; const generated = await downloadResultPdf(panel, output); pdf.disabled = false; track(generated ? 'result_pdf_download' : 'result_print_fallback', { tool_id:toolId }); }
      const csv = event.target.closest('.js-download-csv');
      if (csv) {
        const rows=[['Clicivo',panel.dataset.reportTitle||form?.dataset.toolTitle||'Resultado'],['Fecha',new Date().toLocaleDateString('es-ES')],[],['DATOS UTILIZADOS',''],...collectInputs(form),[],['RESULTADO',''],...reportText(output).split('\n').filter(Boolean).map(line=>[line,'']),[],['Página',pageUrl()]];
        downloadCsv(`clicivo-${reportSlug(panel.dataset.reportTitle||toolId)}.csv`,rows); track('result_csv_download',{tool_id:toolId});
      }
      const whatsapp = event.target.closest('.js-whatsapp');
      if (whatsapp) {
        const label = output.querySelector('.result-hero span')?.textContent || '', value = output.querySelector('.result-hero strong')?.textContent || '';
        const text = [`${label}: *${value}*`, output.querySelector('.result-words')?.textContent, `Calcula lo tuyo: ${pageUrl()}`].filter(Boolean).join('\n');
        whatsapp.href = `https://wa.me/?text=${encodeURIComponent(text)}`;
        track('result_share', { tool_id:toolId, share_method:'whatsapp' });
      }
      const print = event.target.closest('.js-print-result'); if (print) { track('result_print',{tool_id:toolId}); window.print(); }
    });
  }

  const UNIT_GROUPS = {
    length:[['m','Metros'],['km','Kilómetros'],['cm','Centímetros'],['mm','Milímetros'],['mi','Millas'],['yd','Yardas'],['ft','Pies'],['in','Pulgadas']],
    mass:[['kg','Kilogramos'],['g','Gramos'],['mg','Miligramos'],['lb','Libras'],['oz','Onzas'],['t','Toneladas']],
    volume:[['l','Litros'],['ml','Mililitros'],['m3','Metros cúbicos'],['gal_us','Galones US'],['qt_us','Cuartos US'],['cup_us','Tazas US']],
    temperature:[['C','Celsius · °C'],['F','Fahrenheit · °F'],['K','Kelvin · K']],
    speed:[['ms','Metros/segundo'],['kmh','Kilómetros/hora'],['mph','Millas/hora'],['knot','Nudos']],
    data:[['B','Bytes'],['KB','KB · decimal'],['MB','MB · decimal'],['GB','GB · decimal'],['KiB','KiB · binario'],['MiB','MiB · binario'],['GiB','GiB · binario']]
  };
  function initUnitConverter(form) {
    if (form?.dataset.tool !== 'unit-converter') return;
    const dimension=form.elements.dimension, from=form.elements.from, to=form.elements.to;
    const defaults={length:['km','mi'],mass:['kg','lb'],volume:['l','gal_us'],temperature:['C','F'],speed:['kmh','mph'],data:['GB','GiB']};
    const rebuild=(preserve=true)=>{
      const group=UNIT_GROUPS[dimension.value]||UNIT_GROUPS.length; const oldFrom=from.value,oldTo=to.value;
      const html=group.map(([value,label])=>`<option value="${value}">${label}</option>`).join(''); from.innerHTML=html;to.innerHTML=html;
      const [df,dt]=defaults[dimension.value]||group.slice(0,2).map(x=>x[0]);
      from.value=preserve&&group.some(x=>x[0]===oldFrom)?oldFrom:df; to.value=preserve&&group.some(x=>x[0]===oldTo)?oldTo:dt;
    };
    dimension.addEventListener('change',()=>rebuild(false)); rebuild(false);
    form.querySelector('.js-swap-units')?.addEventListener('click',()=>{const a=from.value;from.value=to.value;to.value=a;form.requestSubmit();track('unit_swap',{tool_id:'unit-converter'});});
  }

  const COUNTRY_NAMES = { ES:'España', MX:'México', US:'Estados Unidos', AR:'Argentina', CO:'Colombia', CL:'Chile', PE:'Perú', EC:'Ecuador', UY:'Uruguay', CR:'Costa Rica', DO:'República Dominicana', PR:'Puerto Rico', PA:'Panamá', GT:'Guatemala', VE:'Venezuela' };
  // La zona horaria acierta más que el idioma: muchos móviles de América Latina vienen en «español (Estados Unidos)».
  const ZONE_COUNTRIES = {
    'España':/^(Europe\/Madrid|Africa\/Ceuta|Atlantic\/Canary)$/, 'Argentina':/^America\/(Argentina\/|Buenos_Aires|Cordoba|Rosario|Mendoza)/,
    'México':/^America\/(Mexico_City|Monterrey|Merida|Cancun|Tijuana|Ensenada|Hermosillo|Chihuahua|Ciudad_Juarez|Mazatlan|Matamoros|Ojinaga|Bahia_Banderas)$/,
    'Colombia':/^America\/Bogota$/, 'Perú':/^America\/Lima$/, 'Chile':/^America\/(Santiago|Punta_Arenas|Coyhaique)$/, 'Ecuador':/^America\/Guayaquil$/, 'Uruguay':/^America\/Montevideo$/,
    'Costa Rica':/^America\/Costa_Rica$/, 'República Dominicana':/^America\/Santo_Domingo$/, 'Puerto Rico':/^America\/Puerto_Rico$/, 'Panamá':/^America\/Panama$/, 'Guatemala':/^America\/Guatemala$/, 'Venezuela':/^America\/Caracas$/,
    'Estados Unidos':/^America\/(New_York|Detroit|Chicago|Denver|Boise|Phoenix|Los_Angeles|Anchorage|Kentucky\/|Indiana\/|North_Dakota\/)/,
    'América Latina':/^America\/(La_Paz|Asuncion|Tegucigalpa|El_Salvador|Managua|Havana)$/
  };
  function visitorCountry() {
    // Los buscadores llegan en inglés: ven la página tal como sale del servidor.
    if (!/^es/i.test(language())) return undefined;
    const zone = timeZone(), region = /^es-([A-Z]{2})$/i.exec(language())?.[1]?.toUpperCase();
    return Object.keys(ZONE_COUNTRIES).find(name => ZONE_COUNTRIES[name].test(zone)) || COUNTRY_NAMES[region];
  }

  function initTool() {
    const form = document.querySelector('.tool-form');
    const output = document.querySelector('#result-body');
    if (!form || !output) return;
    const id = form.dataset.tool;
    initUnitConverter(form);
    const deviceClass = window.innerWidth <= 720 ? 'mobile' : window.innerWidth <= 1024 ? 'tablet' : 'desktop';
    track('tool_view', { tool_id: id, device_class: deviceClass });
    let started = false;
    let announcing;
    let startedAt = 0;
    const markStarted = () => {
      if (!started) {
        started = true;
        startedAt = Date.now();
        track('tool_start', { tool_id: id, device_class: deviceClass });
      }
    };
    form.addEventListener('input', markStarted, { once:false });
    form.addEventListener('change', markStarted, { once:false });
    if (ADVANCED_IDS.has(id)) return;
    const live = ['instagram-fonts','instagram-counter','instagram-spaces'].includes(id);
    const run = (userTriggered = false) => {
      if (!live && !validate(form)) {
        if (userTriggered) track('tool_error', { tool_id:id, error_type:'validation' });
        return;
      }
      try {
        const v = formValues(form);
        output.innerHTML = render(id, v);
        output.classList.remove('result-placeholder');
        form.querySelector('.error-message').textContent = '';
        drawCharts(output, started);
        const panel = output.closest('.result-panel');
        clearTimeout(announcing);
        announcing = setTimeout(() => {
          const status = panel?.querySelector('[data-result-status]');
          const headline = output.querySelector('.result-hero');
          if (started && status && headline) status.textContent = [...headline.children].map(node => node.textContent).join(': ');
        }, 900);
        if (started && panel) { panel.classList.remove('cambia'); void panel.offsetWidth; panel.classList.add('cambia'); }
        if (userTriggered) {
          const elapsed = startedAt ? Math.max(0, Date.now() - startedAt) : 0;
          track('tool_complete', { tool_id:id, device_class:deviceClass, time_to_result_ms:elapsed });
          track('result_view', { tool_id:id, device_class:deviceClass });
          if (window.innerWidth <= 960) document.querySelector('.result-panel')?.scrollIntoView({ behavior:'smooth', block:'start' });
        }
      } catch (err) {
        const message = err.message || 'No se ha podido calcular. Revisa los datos.';
        form.querySelector('.error-message').textContent = message;
        if (userTriggered) track('tool_error', { tool_id:id, error_type:'calculation' });
      }
    };
    form.addEventListener('submit', e => { e.preventDefault(); markStarted(); run(true); });
    form.addEventListener('reset', () => { track('tool_reset', { tool_id:id }); setTimeout(() => run(false), 0); });
    // Campos que solo hacen falta con cierta opción, por ejemplo «Otro límite».
    const conditional = [...form.querySelectorAll('[data-solo-si]')].map(field => {
      const [name, value] = field.dataset.soloSi.split('=');
      return () => { field.hidden = form.elements.namedItem(name).value !== value; };
    });
    const updateFields = () => conditional.forEach(update => update());
    form.addEventListener('change', updateFields);
    updateFields();

    // De la rueda de la portada llegan las visitas y el país: #v=100000&p=España.
    const asked = new URLSearchParams(location.hash.slice(1)), viewsField = form.elements.namedItem('views');
    if (Number(asked.get('v')) > 0 && viewsField) viewsField.value = Number(asked.get('v'));
    const country = form.elements.namedItem('country'), place = asked.get('p') || visitorCountry();
    if (country && place) {
      const wanted = id === 'tiktok-income' ? ({ 'España':'espana', 'México':'mexico', 'Estados Unidos':'eeuu' })[place] || 'latam' : `${place}:`;
      const option = [...country.options].find(item => item.value.startsWith(wanted));
      if (option) country.value = option.value;
    }
    // Al elegir de dónde es el público se rellena el RPM de ese país. Quien escribe el suyo deja de usar el del país.
    const rates = ['rpmLow','rpmHigh'].map(name => form.elements.namedItem(name));
    let fill = () => {};
    if (country && id === 'youtube-income') {
      const more = form.querySelector('.form-more');
      fill = opened => {
        const [name, ...text] = country.value.split(':');
        if (name !== 'propio') countryRates(text.join(':'))[currency].forEach((value, index) => { rates[index].value = value; });
        else if (more && opened) more.open = true;
      };
      country.addEventListener('change', () => { fill(true); run(false); });
      rates.forEach(input => input.addEventListener('input', () => { country.value = 'propio::::'; }));
    }
    // La moneda del formulario es la de la página. Las estimaciones cambian con ella; lo que ha escrito la persona se respeta.
    const chosen = form.elements.namedItem('currency');
    if (chosen) {
      const follow = () => {
        chosen.value = currency;
        form.querySelectorAll('[data-pareja]').forEach(input => {
          const [euros, dollars] = input.dataset.pareja.split('|'), [from, to] = currency === 'USD' ? [euros, dollars] : [dollars, euros];
          if (Number(input.value) === Number(from)) input.value = to;
        });
        fill();
      };
      chosen.addEventListener('change', () => { if (!setCurrency(chosen.value, true)) run(false); });
      currencyListeners.push(() => { follow(); run(false); });
      follow();
    }
    const presets = form.querySelector('[data-view-presets]');
    if (presets) {
      presets.hidden = false;
      presets.querySelectorAll('[data-view-preset]').forEach(button => {
        button.addEventListener('click', () => {
          form.elements.namedItem('views').value = button.dataset.viewPreset;
          form.requestSubmit();
        });
      });
    }
    // Las cuentas se rehacen al escribir; el botón queda para confirmar y bajar al resultado.
    let typing;
    form.addEventListener('input', () => { clearTimeout(typing); typing = setTimeout(() => { if (live || form.checkValidity()) run(false); }, live ? 0 : 250); });
    run(false);

    document.addEventListener('click', e => {
      const btn = e.target.closest('.js-copy-output');
      if (btn) {
        copyText(btn.closest('.font-result').querySelector('output').textContent, btn);
        track('result_copy', { tool_id:id, result_type:'font' });
      }
      const main = e.target.closest('.js-copy-main');
      if (main) {
        copyText(document.querySelector('#formatted-output')?.value || '', main);
        track('result_copy', { tool_id:id, result_type:'formatted_text' });
      }
      const ready = e.target.closest('[data-copy-char]');
      if (ready) {
        copyText(ready.dataset.copyChar, ready);
        track('result_copy', { tool_id:id, result_type:'invisible' });
      }
    });
  }

  // La C del logotipo funciona como una rueda: 134,1° es la punta de abajo y 271,8° lo que abarca.
  function initWheel() {
    const root = document.querySelector('[data-mando]');
    if (!root) return;
    const networks = JSON.parse(root.dataset.mando), part = name => root.querySelector(`[data-mando-${name}]`);
    const ring = root.querySelector('[data-rueda]'), ball = root.querySelector('[data-bola]'), country = root.querySelector('select');
    const START = 134.1, SWEEP = 271.8;
    let network = networks.youtube, step = network.inicio, used = false;
    const update = () => {
      const amount = network.pasos[step], place = country.selectedOptions[0].text;
      const { text, high } = wheelValue(network, amount, countryRates(country.value), place, currency), unit = network.unidad[currency] || network.unidad.EUR;
      const input = `${views(amount)}${amount >= 1e6 ? ' de' : ''} ${network.que}`;
      ring.style.setProperty('--t', step / (network.pasos.length - 1));
      ring.dataset.largo = text.length;
      ring.dataset.monedas = high >= 1000 ? 3 : high >= 100 ? 2 : high > 0 ? 1 : 0;
      part('que').textContent = network.que;
      part('entrada').textContent = input;
      part('salida').textContent = text;
      part('unidad').textContent = unit;
      part('nota').textContent = high ? network.nota : `TikTok no paga por visitas en ${place}. Solo lo hace en ocho países.`;
      part('pais').hidden = !network.pais;
      if (network.pais) part('pais').querySelector('label').textContent = network.pais;
      const link = part('enlace');
      link.textContent = network.boton;
      link.href = network.tramos ? network.enlace : `${network.enlace}#${new URLSearchParams({ v:amount, ...(network.pais ? { p:place } : {}) })}`;
      ball.setAttribute('aria-label', network.que === 'visitas' ? 'Visitas' : 'Seguidores');
      ball.setAttribute('aria-valuemax', network.pasos.length - 1);
      ball.setAttribute('aria-valuenow', step);
      ball.setAttribute('aria-valuetext', `${input}: ${text} ${unit}`);
    };
    const go = next => {
      next = clamp(next, 0, network.pasos.length - 1);
      if (!used) { used = true; root.classList.add('tocada'); track('wheel_use'); }
      if (next !== step) { step = next; update(); }
    };
    // Del dedo al paso. En el hueco de la C se queda en la punta más cercana y nunca salta de una a otra.
    const stepAt = (event, dragging) => {
      const box = ring.getBoundingClientRect(), x = event.clientX - box.left - box.width / 2, y = event.clientY - box.top - box.height / 2;
      const angle = (Math.atan2(x, -y) * 180 / Math.PI - START + 720) % 360, end = network.pasos.length - 1;
      const next = Math.round((angle <= SWEEP ? angle / SWEEP : angle < (360 + SWEEP) / 2 ? 1 : 0) * end);
      return dragging && Math.abs(next - step) > end / 2 ? step : next;
    };
    ball.addEventListener('pointerdown', event => {
      event.preventDefault(); ball.setPointerCapture(event.pointerId); ball.focus({ preventScroll:true }); ring.classList.add('arrastra');
      const move = moved => go(stepAt(moved, true));
      const stop = () => { ring.classList.remove('arrastra'); ball.removeEventListener('pointermove', move); };
      ball.addEventListener('pointermove', move);
      ball.addEventListener('pointerup', stop, { once:true }); ball.addEventListener('pointercancel', stop, { once:true });
    });
    ring.addEventListener('click', event => {
      if (event.target.closest('[data-bola]')) return;
      const box = ring.getBoundingClientRect(), far = Math.hypot(event.clientX - box.left - box.width / 2, event.clientY - box.top - box.height / 2) / box.width;
      if (far > .2 && far < .42) go(stepAt(event));
    });
    ball.addEventListener('keydown', event => {
      const next = { ArrowRight:step + 1, ArrowUp:step + 1, ArrowLeft:step - 1, ArrowDown:step - 1, Home:0, End:network.pasos.length - 1 }[event.key];
      if (next !== undefined) { event.preventDefault(); go(next); }
    });
    root.querySelectorAll('[data-red]').forEach(button => button.addEventListener('click', () => {
      root.querySelectorAll('[data-red]').forEach(other => other.setAttribute('aria-pressed', String(other === button)));
      network = networks[button.dataset.red]; step = network.inicio; update(); track('wheel_network', { network:button.dataset.red });
    }));
    country.addEventListener('change', update);
    currencyListeners.push(update);
    const mine = [...country.options].find(option => option.text === visitorCountry());
    if (mine) country.value = mine.value;
    update();
  }

  // Las tablas largas enseñan seis filas y un botón para ver el resto.
  function initLongTables() {
    document.querySelectorAll('.article .data-table').forEach(node => {
      const count = node.tBodies[0]?.rows.length || 0;
      if (count < 9) return;
      const button = Object.assign(document.createElement('button'), { type:'button', className:'btn ver-mas', textContent:`Ver las ${count} filas` });
      node.classList.add('recortada');
      node.closest('.table-scroll').after(button);
      button.addEventListener('click', () => { node.classList.remove('recortada'); button.remove(); });
    });
  }

  // Un enlace a un tema concreto lo abre.
  function initTopics() {
    if (!document.querySelector('.tema')) return;
    const open = () => {
      const topic = location.hash.length > 1 && !location.hash.includes('=') && document.getElementById(decodeURIComponent(location.hash.slice(1)));
      if (topic?.tagName === 'DETAILS') { topic.open = true; topic.scrollIntoView(); }
    };
    window.addEventListener('hashchange', open); open();
  }

  if (typeof window !== 'undefined' && typeof location !== 'undefined' && ['localhost','127.0.0.1'].includes(location.hostname)) {
    window.ClicivoDebug = { calculate, render, wheelValue, visitorCountry, loanPayment, loanSchedule, simulateCompound, formatInstagramText, renderFonts, renderCounter, parseGrowthHistory, growthHistoryPeriods, compareYoutubePeriods, UNIT_GROUPS };
  }

  initPrivacy();
  initCurrency();
  rememberRecentTool();
  renderRecentTools();
  initAnalyticsInteractions();
  initScrollDepthAnalytics();
  initWebVitals();
  initResultActions();
  initTool();
  initWheel();
  initLongTables();
  initTopics();
  initGrowthHistory();
  initYoutubeComparison();
})();

(function (root) {
  'use strict';
  /* ---------- pure logic (tested by scripts/selftest.mjs) ---------- */
  const DAY = 864e5;
  const parse = (s) => { const [y, m, d] = s.split('-').map(Number); return Date.UTC(y, m - 1, d); };
  const iso = (t) => new Date(t).toISOString().slice(0, 10);
  function addInterval(date, n, unit) {
    const t = parse(date);
    if (unit === 'w') return iso(t + n * 7 * DAY);
    const d = new Date(t), day = d.getUTCDate();
    const last = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + n + 1, 0)).getUTCDate();
    return iso(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + n, Math.min(day, last)));
  }
  function status(last, n, unit, today) {
    const due = addInterval(last, n, unit);
    const total = (parse(due) - parse(last)) / DAY, left = Math.round((parse(due) - parse(today)) / DAY);
    const lead = Math.min(14, Math.max(3, total / 4));
    return { due, left, state: left < 0 ? 'down' : left <= lead ? 'soon' : 'ok', frac: Math.max(0, Math.min(1, left / total)) };
  }
  function yearly(v) {
    const h = Math.max(1, v.horses || 1), o = {};
    o.board = v.board * 12 * h; o.feed = v.feed * 12 * h;
    o.farrier = v.weeks > 0 ? (52 / v.weeks) * v.farrier * h : 0;
    o.vet = v.vet * h; o.insurance = v.insurance * h; o.lessons = v.lessons * 12; o.tack = v.tack; o.reserve = v.reserve * 12 * h;
    return o;
  }
  function ics(items, stamp) {
    const esc = (s) => s.replace(/[\\;,]/g, '\\$&').replace(/\n/g, '\\n');
    const L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Stablekept//Care planner//EN'];
    items.forEach((i, k) => {
      const s = i.due.replace(/-/g, ''), e = iso(parse(i.due) + DAY).replace(/-/g, '');
      L.push('BEGIN:VEVENT', 'UID:' + s + '-' + k + '@stablekept.com', 'DTSTAMP:' + stamp, 'DTSTART;VALUE=DATE:' + s, 'DTEND;VALUE=DATE:' + e,
        'RRULE:FREQ=' + (i.unit === 'w' ? 'WEEKLY' : 'MONTHLY') + ';INTERVAL=' + i.n, 'SUMMARY:' + esc(i.title), 'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + esc(i.title), 'TRIGGER:-P7D', 'END:VALARM', 'END:VEVENT');
    });
    return L.concat('END:VCALENDAR').join('\r\n') + '\r\n';
  }
  const api = { addInterval, status, yearly, ics };
  if (typeof module !== 'undefined') { module.exports = api; return; }

  /* ---------- fence ---------- */
  const PITCH = 62;
  function drawFence(el, items) {
    el.style.setProperty('--n', items.length);
    let ul = el.querySelector('ul'), std = el.querySelector('.std');
    if (!std) { ul = document.createElement('ul'); std = document.createElement('div'); std.className = 'std'; std.setAttribute('aria-hidden', 'true'); el.append(ul, std); }
    if (std.dataset.n != items.length) {
      std.dataset.n = items.length; std.textContent = '';
      items.forEach((_, i) => { for (const s of ['', ' r']) { const c = document.createElement('div'); c.className = 'cup' + s; c.style.top = i * PITCH + 41 + 'px'; std.append(c); } });
      items.forEach(() => { const p = document.createElement('div'); p.className = 'pole'; std.append(p); });
    }
    const poles = std.querySelectorAll('.pole'), ground = items.length * PITCH + 24;
    let fallen = 0; ul.textContent = '';
    items.forEach((it, i) => {
      const li = document.createElement('li'), b = document.createElement('b'), s = document.createElement('span');
      li.className = it.state; b.textContent = it.name; s.textContent = it.text; li.append(b, s); ul.append(li);
      const p = poles[i]; p.className = 'pole ' + it.state; p.style.setProperty('--c', it.state === 'down' ? 'var(--down)' : it.color); p.style.setProperty('--f', it.state === 'down' ? '100%' : it.frac * 100 + '%');
      p.style.top = (it.state === 'down' ? ground - 21 * fallen++ : i * PITCH + 21) + 'px';
    });
  }

  /* ---------- hero demo ---------- */
  const demo = document.getElementById('demo');
  if (demo) {
    const T = JSON.parse(demo.dataset.t), say = document.getElementById('say'), btn = document.getElementById('lift');
    let done = false;
    const show = () => {
      drawFence(demo, T.items.map((x, i) => ({ ...x, color: 'var(--oxford)', ...(done && x.state !== 'ok' ? { state: 'ok', frac: 1, text: T.fresh[i] } : {}) })));
      say.textContent = done ? T.clear : T.down; say.style.color = done ? '' : 'var(--down)'; btn.textContent = done ? T.again : T.lift;
    };
    btn.addEventListener('click', () => { done = !done; show(); });
    show();
  }

  /* ---------- planner ---------- */
  const plan = document.getElementById('planner');
  if (plan) {
    const now = new Date(), today = iso(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()));
    const colors = ['var(--oxford)', 'var(--turf)', 'var(--ochre)', 'var(--plum)', 'var(--teal)', 'var(--slate)'];
    const rows = [...plan.querySelectorAll('.f[data-k]')], KEY = 'stablekept-planner';
    let saved = {}; try { saved = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { /* storage blocked */ }
    rows.forEach((r, i) => {
      const [d, n, u] = r.querySelectorAll('input,select'), s = saved[r.dataset.k];
      d.value = s ? s[0] : iso(parse(today) - Number(r.dataset.ago) * DAY); if (s) { n.value = s[1]; u.value = s[2]; }
    });
    const fmt = (s) => new Date(parse(s)).toLocaleDateString('en-US', { timeZone: 'UTC', month: 'short', day: 'numeric', year: 'numeric' });
    const horse = document.getElementById('hname'); if (saved.horse) horse.value = saved.horse;
    let list = [];
    const run = () => {
      list = []; const keep = { horse: horse.value };
      rows.forEach((r, i) => {
        const [d, n, u] = r.querySelectorAll('input,select'), k = Math.floor(Number(n.value)); keep[r.dataset.k] = [d.value, n.value, u.value];
        if (!d.value || !(k > 0)) return;
        const s = status(d.value, k, u.value, today);
        list.push({ name: r.dataset.n, title: (horse.value.trim() ? horse.value.trim() + ': ' : '') + r.dataset.n, n: k, unit: u.value, color: colors[i], ...s,
          text: s.left < 0 ? -s.left + (s.left === -1 ? ' day' : ' days') + ' overdue' : s.left === 0 ? 'Due today' : s.left <= 45 ? 'Due in ' + s.left + (s.left === 1 ? ' day' : ' days') : 'Due ' + fmt(s.due) });
      });
      drawFence(document.getElementById('pf'), list);
      const down = list.filter((x) => x.state === 'down').length, soon = list.filter((x) => x.state === 'soon').length;
      document.getElementById('psay').textContent = down ? (down === 1 ? 'One rail down.' : down + ' rails down.') : soon ? soon + ' due soon.' : 'Clear round.';
      try { localStorage.setItem(KEY, JSON.stringify(keep)); } catch (e) { /* storage blocked */ }
    };
    plan.addEventListener('input', run); run();
    document.getElementById('ics').addEventListener('click', () => {
      const items = list.map((x) => { let due = x.due; while (parse(due) < parse(today)) due = x.left < 0 ? today : due; return { ...x, due }; });
      const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([ics(items, new Date().toISOString().replace(/[-:]|\.\d+/g, ''))], { type: 'text/calendar' }));
      a.download = 'horse-care.ics'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000);
    });
  }

  /* ---------- cost calculator ---------- */
  const calc = document.getElementById('calc');
  if (calc) {
    const lab = JSON.parse(calc.dataset.l), lang = document.documentElement.lang, cols = ['oxford', 'turf', 'ochre', 'plum', 'teal', 'slate', 'oxford', 'turf'];
    const run = () => {
      const v = {}; calc.querySelectorAll('input[type=number]').forEach((i) => { v[i.name] = Math.max(0, Number(i.value) || 0); });
      const y = yearly(v), sum = Object.values(y).reduce((a, b) => a + b, 0), max = Math.max(1, ...Object.values(y));
      const f = (n) => n.toLocaleString(lang === 'de' ? 'de-DE' : 'en-US', { style: 'currency', currency: document.getElementById('cur').value, maximumFractionDigits: 0 });
      document.getElementById('tot').textContent = f(sum); document.getElementById('mon').textContent = lab.per.replace('{m}', f(sum / 12)).replace('{d}', f(sum / 365));
      const out = document.getElementById('bars'); out.textContent = '';
      Object.entries(y).map(([k, n], i) => [k, n, i]).filter((x) => x[1] > 0).sort((a, b) => b[1] - a[1]).forEach(([k, n, i]) => {
        const d = document.createElement('div'); d.className = 'bar'; const a = document.createElement('span'), b = document.createElement('b'), c = document.createElement('i');
        a.textContent = lab[k]; b.textContent = f(n); c.style.setProperty('--p', (n / max) * 100 + '%'); c.style.setProperty('--c', 'var(--' + cols[i] + ')'); d.append(a, b, c); out.append(d);
      });
    };
    calc.addEventListener('input', run); run();
  }
})(this);

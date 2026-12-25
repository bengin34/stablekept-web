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
  /* one rail of the home page fence, `days` after the base date; `done` = days on which it was marked done */
  function railAt(it, base, days, done, t) {
    const on = (n) => iso(parse(base) + n * DAY), last = Math.max(-it.ago, ...done.filter((x) => x <= days));
    const s = status(on(last), it.n, it.unit, on(days)), n = Math.abs(s.left);
    const text = s.left < 0 ? (n === 1 ? t.over1 : t.over.replace('{d}', n)) : n === 0 ? t.today : n === 1 ? t.in1 : n < 21 ? t.days.replace('{d}', n) : t.weeks.replace('{d}', Math.round(n / 7));
    return { state: s.state, frac: s.frac, text };
  }
  function headline(states, t) {
    const k = states.includes('down') ? 'down' : 'soon', n = states.filter((x) => x === k).length;
    return n === 0 ? t.clear : n === 1 ? t[k + '1'] : t[k].replace('{d}', t.num[n]);
  }
  /* Is one flu jab valid on the show day? Same rules as src/domain/show.ts in the app; content/checker-vectors.json comes from there. */
  function flu(rule, last, step, show, today) {
    const add = (d, n) => iso(parse(d) + n * DAY), max = (a, b) => (a > b ? a : b), min = (a, b) => (a < b ? a : b);
    const limit = (d) => add(addInterval(d, 6, 'm'), 21), fn = rule === 'fn';
    if (step === 1) {
      const from = max(today, add(last, fn ? 28 : 21)), end = add(last, fn ? 70 : 60), to = min(end, add(show, fn ? -15 : -8)), book = from <= to;
      return { state: 'first', book: book ? [from, to] : null, again: book && limit(to) < show, lapsed: today > end };
    }
    const from = add(last, fn && step === 2 ? 15 : 8), until = limit(last), base = { from, until, book: null, again: false, lapsed: false };
    if (show < from) return { ...base, state: 'early' };
    if (show <= until) return { ...base, state: 'ok' };
    const end = !fn && step === 3 ? addInterval(last, 12, 'm') : until, first = max(today, !fn && step === 2 ? add(last, 120) : last), to = min(end, add(show, -8));
    if (today > end || first > to) return { ...base, state: 'late', lapsed: today > end };
    let start = first; while (start <= to && limit(start) < show) start = add(start, 1);
    return start <= to ? { ...base, state: 'late', book: [start, to] } : { ...base, state: 'late', book: [first, to], again: true };
  }
  const api = { addInterval, status, yearly, ics, railAt, headline, flu };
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

  /* ---------- home page fence ---------- */
  const demo = document.getElementById('demo');
  if (demo) {
    const { base, items, t } = JSON.parse(demo.dataset.t), $ = (id) => document.getElementById(id), wk = $('wk'), say = $('say');
    const rails = [...demo.querySelectorAll('li')], done = items.map(() => []);
    const show = () => {
      const w = Number(wk.value); let fallen = 0;
      const states = rails.map((li, i) => {
        const r = railAt(items[i], base, w * 7, done[i], t), p = li.querySelector('.pole');
        li.className = r.state; li.querySelector('span').textContent = r.text; p.className = 'pole ' + r.state;
        p.style.setProperty('--c', r.state === 'down' ? 'var(--down)' : 'var(--oxford)'); p.style.setProperty('--f', r.state === 'down' ? '100%' : r.frac * 100 + '%');
        p.style.setProperty('--s', r.state === 'down' ? fallen++ : 0);
        return r.state;
      });
      const h = headline(states, t); if (say.textContent !== h) say.textContent = h;
      say.className = 'say ' + (fallen ? 'down' : ''); wk.setAttribute('aria-valuetext', $('wko').textContent = w === 0 ? t.now : w === 1 ? t.week : t.wks.replace('{d}', w));
    };
    rails.forEach((li, i) => { const b = li.querySelector('button'); b.hidden = false; b.addEventListener('click', () => { done[i].push(wk.value * 7); show(); }); });
    demo.closest('.hero').querySelectorAll('.time [hidden]').forEach((x) => { x.hidden = false; });
    wk.addEventListener('input', show); show();
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
      let left = [...document.querySelectorAll('main section:not(.hero) :is(h2, .lede, li, dl > div, table, details, .big, .two p, .more .ph, .end .btn, .end .mf)')].filter((x) => x.getBoundingClientRect().top > innerHeight);
      left.forEach((x) => x.classList.add('wait')); requestAnimationFrame(() => left.forEach((x) => x.classList.add('rise')));
      const reveal = () => { const now = left.filter((x) => x.getBoundingClientRect().top < innerHeight * 0.94); left = left.filter((x) => !now.includes(x)); now.forEach((x, k) => { x.style.transitionDelay = Math.min(k, 6) * 70 + 'ms'; x.classList.remove('wait'); }); };
      addEventListener('scroll', reveal, { passive: true }); addEventListener('resize', reveal);
    }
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

  /* ---------- flu vaccination checker ---------- */
  const chk = document.getElementById('flu');
  if (chk) {
    const t = JSON.parse(chk.dataset.t), $ = (id) => document.getElementById(id), now = new Date(), today = iso(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()));
    const fmt = (s) => new Date(parse(s)).toLocaleDateString(document.documentElement.lang, { timeZone: 'UTC', day: 'numeric', month: 'long', year: 'numeric' });
    $('fl').value = iso(parse(today) - 150 * DAY); $('fs').value = iso(parse(today) + 70 * DAY); $('fl').max = today; $('fs').min = today;
    const run = () => {
      const last = $('fl').value, show = $('fs').value, out = $('fout'), lines = [];
      const say = (x, bad) => { $('fsay').textContent = x; $('fsay').className = 'say ' + (bad ? 'down' : ''); out.textContent = ''; lines.forEach((l) => { const p = document.createElement('p'); p.textContent = l; out.append(p); }); };
      $('fp').parentElement.hidden = !last || !show || last > today || show < today;
      if (!last || !show) return say(t.empty);
      if (last > today || show < today) return say(t.future);
      const r = flu($('fr').value, last, Number($('fj').value), show, today), put = (s, v) => s.replace(/\{(\w+)\}/g, (_, k) => fmt(v[k]));
      lines.push(put(t[r.state], { last, from: r.from, until: r.until }));
      if (r.book) lines.push(put(r.book[0] === r.book[1] ? t.bookOn : t.book, { from: r.book[0], to: r.book[1] }));
      if (r.again) lines.push(t.again);
      if (r.lapsed) lines.push(t.lapsed); else if ((r.state === 'late' || r.state === 'first') && !r.book) lines.push(t.tooLate);
      $('fp').className = 'pole ' + (r.state === 'ok' ? 'ok' : 'down'); $('fp').style.setProperty('--c', r.state === 'ok' ? 'var(--oxford)' : 'var(--down)');
      say(t.short[r.state], r.state !== 'ok');
    };
    chk.addEventListener('input', run); run();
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

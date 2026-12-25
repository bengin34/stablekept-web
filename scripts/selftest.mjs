import { createRequire } from 'module'; import assert from 'assert'; import fs from 'fs'; import vm from 'vm';
const m = { exports: {} }; vm.runInNewContext(fs.readFileSync(new URL('../assets/js/site.js', import.meta.url), 'utf8'), { module: m, Date, Math });
const a = m.exports;
assert.equal(a.addInterval('2026-01-31', 1, 'm'), '2026-02-28'); assert.equal(a.addInterval('2028-02-29', 12, 'm'), '2029-02-28');
assert.equal(a.addInterval('2026-12-22', 7, 'w'), '2027-02-09'); assert.equal(a.addInterval('2026-11-30', 6, 'm'), '2027-05-30');
assert.equal(a.status('2026-10-01', 6, 'w', '2026-12-22').state, 'down'); assert.equal(a.status('2026-12-22', 6, 'w', '2026-12-22').frac, 1);
assert.equal(a.status('2026-11-10', 6, 'w', '2026-12-22').left, 0); assert.equal(a.status('2026-11-10', 6, 'w', '2026-12-22').state, 'soon');
const y = a.yearly({ horses: 2, board: 100, feed: 0, farrier: 50, weeks: 6.5, vet: 10, insurance: 0, lessons: 5, tack: 7, reserve: 0 });
assert.equal(y.board, 2400); assert.equal(y.farrier, 800); assert.equal(y.lessons, 60); assert.equal(y.tack, 7);
const c = a.ics([{ due: '2026-12-31', n: 6, unit: 'w', title: 'A, b' }], '20261222T000000Z'); assert(c.includes('DTEND;VALUE=DATE:20270101')); assert(c.includes('SUMMARY:A\\, b')); assert(c.includes('FREQ=WEEKLY;INTERVAL=6'));
// home page fence: the state written into the HTML is the one the script draws first; a done rail holds until its interval ends
const H = JSON.parse(fs.readFileSync(new URL('../content/home.json', import.meta.url), 'utf8'));
for (const l in H) {
  const d = H[l].demo, first = d.items.map((it) => a.railAt(it, d.base, 0, [], d.t));
  assert.deepEqual(first.map((r) => [r.state, Math.round(r.frac * 100) / 100, r.text]).join('|'), d.first.join('|')); assert.equal(a.headline(first.map((r) => r.state), d.t), d.say);
  const f = (day, done) => a.railAt(d.items[0], d.base, day, done, d.t).state;
  assert.equal(f(0, [0]), 'ok'); assert.equal(f(42, [0]), 'soon'); assert.equal(f(49, [0]), 'down'); assert.equal(f(0, [7]), 'down'); assert.equal(f(49, [0, 49]), 'ok');
  assert.equal(a.headline(['ok', 'ok'], d.t), d.t.clear);
}
// flu checker: same answers as the app
for (const [rule, last, step, show, today, state, from, until, b0, b1, again, lapsed] of JSON.parse(fs.readFileSync(process.argv[2] || new URL('../content/checker-vectors.json', import.meta.url), 'utf8'))) {
  const r = a.flu(rule, last, step, show, today), id = [rule, last, step, show].join(' ');
  assert.equal([r.state, r.from ?? null, r.until ?? null, r.book?.[0] ?? null, r.book?.[1] ?? null, r.again, r.lapsed].join(), [state, from, until, b0, b1, again, lapsed].join(), id);
}
console.log('selftest ok');

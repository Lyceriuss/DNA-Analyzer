  // The boxes the Fertility tab's estimates share: age, BMI, smoking, first period, children, the pill, endometriosis.
  // Kept per person in this browser only (localStorage), never sent anywhere. Each card maps the answers to its own
  // studies' categories (fmMap in fm.js, fcMap in fc.js); a change redraws the cards that read them, not the boxes.
  const FB_CARDS = ['fe-overview', 'fe-cycle', 'fe-meno'];
  const fbKey = (who) => 'fm.answers.' + who;
  const fbStore = new Map();
  const fbAnswers = (who) => {
    if (fbStore.has(who)) return fbStore.get(who);
    let a = {};
    try { a = JSON.parse(localStorage.getItem(fbKey(who))) || {}; } catch (e) { /* none kept */ }
    // earlier drafts (0.1.19): smoking as "current_10", first period and children as the menopause study's categories
    if (a.smoking && a.smoking.includes('_')) { const [s, n] = a.smoking.split('_'); a.smoking = s; a.perday = n; }
    if (typeof a.menarche === 'string') { const v = a.menarche === 'early' ? 11 : +a.menarche; if (v > 0) a.menarche = v; else delete a.menarche; }
    if (a.parity != null) { if (a.children == null && +a.parity >= 0) a.children = +a.parity; delete a.parity; }
    fbStore.set(who, a);
    return a;
  };
  const fbChanged = (who) => {
    try { localStorage.setItem(fbKey(who), JSON.stringify(fbAnswers(who))); } catch (e) { /* private window: not kept */ }
    for (const c of FB_CARDS) dash.draw(c);
  };
  // Where a number falls among a study's categories: [[key, low, high]] with high exclusive
  const fbIn = (v, cats) => { if (v == null) return null; const c = cats.find(([, lo, hi]) => v >= lo && v < hi); return c ? c[0] : null; };

  dash.draw('fe-boxes', (el) => {
    const who = gx.who();
    const sex = feSex(who);
    if (!sex) return;
    const card = el.closest('.gx-card');
    if (sex !== 'female') { card.hidden = true; el.replaceChildren(); el.dataset.who = ''; return; }
    card.hidden = false;
    if (el.dataset.who === who && el.firstChild) return;   // built for this person: typing isn't interrupted
    el.dataset.who = who;
    el.replaceChildren();
    const a = fbAnswers(who);
    bmMake(el, 'h3', 'gx-h3', `About ${who}`);
    bmMake(el, 'p', 'ih-sub', 'Every estimate below starts from the women in its studies and moves with these answers and the DNA. Leave a box empty and that study\'s women are taken as they were. The answers stay in this browser.');
    const form = bmMake(el, 'div', 'fm-form fb-form');
    const group = (title) => { const g = bmMake(form, 'fieldset', 'fb-group'); bmMake(g, 'legend', 'fb-legend', title); return g; };
    const field = (g, label, ctl, note) => { const l = bmMake(g, 'label', 'fm-field'); bmMake(l, 'span', 'fm-label', label); l.append(ctl); if (note) bmMake(l, 'span', 'fm-note', note); return l; };
    const select = (key, opts, after) => {
      const s = document.createElement('select');
      for (const [v, t] of opts) { const o = document.createElement('option'); o.value = v; o.textContent = t; s.append(o); }
      s.value = a[key] != null ? String(a[key]) : '';
      s.addEventListener('change', () => { if (s.value) a[key] = s.value; else delete a[key]; if (after) after(); fbChanged(who); });
      return s;
    };
    const number = (key, min, max, step, placeholder) => {
      const inp = document.createElement('input');
      inp.type = 'number'; inp.min = min; inp.max = max; inp.step = step; inp.placeholder = placeholder; inp.inputMode = 'decimal';
      if (a[key] != null) inp.value = a[key];
      inp.addEventListener('change', () => { const v = parseFloat(String(inp.value).replace(',', '.')); if (v >= min && v <= max) a[key] = v; else delete a[key]; fbChanged(who); });
      return inp;
    };
    const you = group('Body');
    field(you, 'Age', number('age', 15, 60, 1, 'Not given'), 'years');
    field(you, 'BMI', number('bmi', 12, 60, 0.1, 'Not given'), 'kg/m²');
    const sm = group('Smoking');
    let per, years, quit;
    const vis = () => { per.hidden = !['current', 'former'].includes(a.smoking); years.hidden = a.smoking !== 'current'; quit.hidden = a.smoking !== 'former'; };
    field(sm, 'Smoking', select('smoking', [['', 'Not answered'], ['never', 'Never smoked'], ['current', 'Smokes now'], ['former', 'Used to smoke']], () => vis()));
    per = field(sm, 'Cigarettes a day', select('perday', [['', 'Not given'], ['1', '1–9'], ['10', '10–19'], ['20', '20 or more']]), 'when smoking');
    years = field(sm, 'Years smoked', number('years', 0, 60, 1, 'Not given'), 'for the chance of a baby');
    quit = field(sm, 'Age when you quit', number('quit', 10, 70, 1, 'Not given'), 'for the menopause estimate');
    vis();
    const per2 = group('Periods and children');
    field(per2, 'Age at first period', number('menarche', 7, 20, 1, 'Not given: from DNA'), 'years');
    field(per2, 'Children born', number('children', 0, 15, 1, 'Not given'));
    field(per2, 'The pill', select('pill', [['', 'Not answered'], ['yes', 'Uses it now'], ['no', 'Doesn\'t use it']]), 'combined or progestogen-only');
    field(per2, 'Endometriosis', select('endo', [['', 'Not answered'], ['yes', 'Diagnosed'], ['no', 'Not diagnosed']]));
  });

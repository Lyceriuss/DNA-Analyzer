  // The app itself (explorer/server.py Lifetime, /api/delete, /api/delete-all, /api/quit): an App menu in the header to
  // delete a person, delete everything or quit, and the window's check-ins that let the desktop app stop by itself
  // once no window is open. Only with the local server: a page opened from disk has no API and shows none of it.
  (() => {
    const box = document.getElementById('gx-app');
    if (!box) return;
    const make = (p, tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; p.appendChild(e); return e; };
    const fill = (tpl, ...v) => { let i = 0; return tpl.replace(/\{\}/g, () => String(v[i++])); };
    const post = async (path, body, keepalive) => {
      const r = await fetch('/api/' + path, { method: 'POST', keepalive: !!keepalive, cache: 'no-store',
                                             headers: { 'X-GX': '1', 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) });
      const j = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(j.error || fill('The server answered {}.', r.status));
      return j;
    };
    const page = Math.random().toString(36).slice(2, 12);
    let life = null, misses = 0, stopped = false, dialog = null;

    // --- Check-ins: every 20 s while open, goodbye on close. Two missed check-ins in a row: the app has stopped
    const ping = async () => {
      if (stopped) return;
      try { life = await post('ping', { page }); misses = 0; if (!box.firstChild) menuButton(); }
      catch (e) { if (life && ++misses >= 2) gone(); }
    };
    window.addEventListener('pagehide', () => { if (!stopped) post('bye', { page }, true).catch(() => {}); });
    window.addEventListener('pageshow', (e) => { if (e.persisted) ping(); });
    document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') ping(); });
    setInterval(ping, 20000);
    ping();

    // A page whose app has stopped (quit, or stopped by itself after the window was hidden): it says so, once
    const gone = (quit) => {
      if (stopped) return;
      stopped = true;
      box.replaceChildren();
      if (dialog && dialog.open) dialog.close();
      const bar = make(document.body, 'div', 'gx-app-gone');
      bar.setAttribute('role', 'alert');
      make(bar, 'b', null, quit ? 'DNA-Analyzer has stopped.' : 'DNA-Analyzer is no longer running.');
      make(bar, 'span', null, quit ? 'You can close this window.' : 'Start it again from its icon on the desktop or in the Start menu; this window then works again.');
      if (!quit) {
        const t = setInterval(async () => {   // started again (same address): carry on where this window was
          try { await post('ping', { page }); clearInterval(t); location.reload(); } catch (e) { /* still stopped */ }
        }, 5000);
      }
    };

    // --- The App menu
    const menuButton = () => {
      box.replaceChildren();
      const b = make(box, 'button', 'gx-app-btn', 'App');
      b.type = 'button';
      b.setAttribute('aria-haspopup', 'dialog');
      b.addEventListener('click', () => open('menu'));
    };
    const shownPeople = () => { const p = window.dash && dash.data('profiles'); return p && p.status === 'ok' ? p.data.map((x) => x.id) : []; };
    const open = (view, arg) => {
      if (!dialog) {
        dialog = make(document.querySelector('.gx') || document.body, 'dialog', 'gx-add-dialog gx-app-dialog');
        dialog.addEventListener('click', (e) => { if (e.target === dialog) dialog.close(); });
      }
      dialog.replaceChildren();
      const head = (title, sub) => {
        const h = make(dialog, 'div', 'gx-add-head');
        const t = make(h, 'div');
        make(t, 'h2', null, title);
        if (sub) make(t, 'p', 'gx-note', sub);
        const x = make(h, 'button', 'gx-add-x', '×'); x.type = 'button'; x.setAttribute('aria-label', 'Close');
        x.addEventListener('click', () => dialog.close());
      };
      const status = () => { const s = make(dialog, 'p', 'gx-app-status'); s.setAttribute('role', 'status'); return s; };
      const row = () => make(dialog, 'div', 'gx-app-row');
      const button = (parent, text, cls, fn) => { const b = make(parent, 'button', cls, text); b.type = 'button'; b.addEventListener('click', fn); return b; };

      if (view === 'menu') {
        head('App', 'Everything stays on this computer.');
        const who = window.gx && gx.who && gx.who();
        const list = make(dialog, 'div', 'gx-app-menu');
        const item = (title, text, fn, bad) => {
          const b = button(list, '', 'gx-app-item' + (bad ? ' is-bad' : ''), fn);
          make(b, 'b', null, title); make(b, 'span', null, text);
        };
        if (who && shownPeople().includes(who)) {
          item(fill('Imputed calls for {}…', who), 'Whether the trait scores also use the second tier: imputed calls measured 80 to 90% right.', () => open('scoring', who));
          item(fill('Delete {}…', who), fill('{}\'s DNA file, imputation, results and Ask readings. The others stay.', who), () => open('delete', who), true);
        }
        item('Updates…', 'New research data, imputation and reference files from the signed update feed, and newer versions of the app.', () => open('updates'));
        item('The sample family…', 'Three public people from the 1000 Genomes Project, a mother, a father and their daughter, to try the app on.', () => open('samples'));
        item('Delete everything…', 'Every person, their files and results, the Ask history and the saved API key. The public research data stays.', () => open('all'), true);
        item('Quit', life && life.autostop
          ? 'Stops the app now. It also stops by itself a couple of minutes after its last window is closed.'
          : 'Stops the app now.', () => open('quit'));
      }

      if (view === 'delete') {
        head(fill('Delete {}?', arg), 'This can\'t be undone. Save their results first if you want to keep them.');
        const ul = make(dialog, 'ul', 'gx-app-list');
        for (const t of ['The DNA file and its imputation', 'Every result for them, in every tab', 'Their readings in the Ask tab'])
          make(ul, 'li', null, t);
        const r = row(), s = status();
        button(r, 'Cancel', 'gx-add-btn', () => dialog.close());
        const go = button(r, fill('Delete {}', arg), 'gx-app-danger', async () => {
          go.disabled = true; s.textContent = 'Deleting…';
          try {
            await post('delete', { id: arg });
            try { if (localStorage.getItem('gx-person') === arg) localStorage.removeItem('gx-person'); } catch (e) { /* no storage */ }
            s.textContent = fill('{} was deleted. The page reloads when the explorer has been rebuilt without them.', arg);
            waitUntil((ids) => !ids.includes(arg));
          } catch (e) { s.textContent = e.message; go.disabled = false; }
        });
      }

      if (view === 'all') {
        head('Delete everything?', 'This can\'t be undone. The app goes back to how it was installed.');
        const ul = make(dialog, 'ul', 'gx-app-list');
        for (const t of ['Every person: their DNA files, imputations and results', 'Every opened results file', 'The Ask tab\'s questions, answers and saved API key',
                         'The research lookups made for someone\'s questions']) make(ul, 'li', null, t);
        make(dialog, 'p', 'gx-note', 'The public research data and reference files stay, so adding someone again needs no download.');
        const lab = make(dialog, 'label', 'gx-app-type');
        make(lab, 'span', null, 'Type DELETE to confirm');
        const inp = make(lab, 'input'); inp.type = 'text'; inp.autocomplete = 'off'; inp.spellcheck = false;
        const r = row(), s = status();
        button(r, 'Cancel', 'gx-add-btn', () => dialog.close());
        const go = button(r, 'Delete everything', 'gx-app-danger', async () => {
          go.disabled = true; s.textContent = 'Deleting…';
          try {
            await post('delete-all', { confirm: 'delete everything' });
            try { localStorage.removeItem('gx-person'); } catch (e) { /* no storage */ }
            s.textContent = 'Everything was deleted. The page reloads in a moment.';
            waitUntil((ids) => ids.length === 0);
          } catch (e) { s.textContent = e.message; go.disabled = false; }
        });
        go.disabled = true;
        inp.addEventListener('input', () => { go.disabled = inp.value.trim().toUpperCase() !== 'DELETE'; });
        setTimeout(() => inp.focus(), 0);
      }

      if (view === 'scoring') {
        head(fill('Imputed calls for {}', arg), 'Which imputed calls the trait scores (Biomarkers, Inheritance, Ask) are made from.');
        const body = make(dialog, 'div', 'gx-app-scoring');
        const s = status();
        let timer = null;
        const draw = (st) => {
          body.replaceChildren();
          make(body, 'p', null, 'Every call imputation adds is checked against hidden measured positions in this person\'s own file. By default the trait scores use only the calls measured at least 90% right (most are 98% or more).');
          make(body, 'p', null, 'The second tier adds calls measured 80 to 90% right, and "doesn\'t carry it" calls where imputation found at least 80% of real carriers. A trait then reads more of its study\'s variants (typically about 95% instead of 85%), each a little less certain. Anything below 80% stays out, and single-variant findings (Medicines, conditions, carrier status) always use the strict calls.');
          if (st.lite) { make(body, 'p', 'gx-app-warn', 'This person was added without imputation, so there is no second tier.'); }
          const lab = make(body, 'label', 'gx-app-switch');
          const box = make(lab, 'input'); box.type = 'checkbox'; box.checked = st.scoring === 'second';
          make(lab, 'span', null, 'Use the second tier in the trait scores');
          const running = st.job && st.job.state === 'running';
          box.disabled = st.lite || running;
          box.addEventListener('change', async () => {
            box.disabled = true;
            try { await post('profile/scoring', { id: arg, scoring: box.checked ? 'second' : 'calls' }); s.textContent = 'Starting…'; poll(); }
            catch (e) { s.textContent = e.message; box.checked = !box.checked; box.disabled = false; }
          });
          const j = st.job;
          s.textContent = !j ? '' : j.state === 'running' ? fill('Rescoring: {}…', j.step || '')
            : j.state === 'failed' ? fill('Rescoring failed: {}', j.error || '')
            : j.state === 'done' ? 'Rescored. The page reloads with the new scores.' : '';
          if (j && j.state === 'done' && timer) { clearInterval(timer); timer = null; setTimeout(() => location.reload(), 1200); }
        };
        const get = async () => (await fetch('/api/profile/scoring?id=' + encodeURIComponent(arg), { cache: 'no-store' })).json();
        const poll = () => { clearInterval(timer); timer = setInterval(async () => { if (!dialog.open) { clearInterval(timer); return; } try { draw(await get()); } catch (e) { /* busy */ } }, 2000); };
        get().then((st) => { draw(st); if (st.job && st.job.state === 'running') poll(); }).catch(() => { s.textContent = 'The server did not answer.'; });
        const r = row();
        button(r, 'Close', 'gx-add-btn', () => dialog.close());
      }

      if (view === 'samples') {
        head('The sample family', 'Three public people from the 1000 Genomes Project: a mother, a father and their daughter, from Utah, with Northern and Western European ancestry. Their DNA files are made from their published genotypes at the positions a consumer chip measures, so they run through the app like any raw file, and the Inheritance tab can be tried on a real family.');
        const body = make(dialog, 'div', 'gx-app-updates');
        const s = status();
        const r = row();
        button(r, 'Close', 'gx-add-btn', () => dialog.close());
        fetch('/api/setup', { cache: 'no-store' }).then((x) => x.json()).then((st) => {
          const fam = st.samples || {};
          for (const p of fam.people || []) make(body, 'p', null, fill('{} · {}{}', p.id, p.role, p.added ? ' · added' : ''));
          if (!fam.available) { make(body, 'p', 'gx-note', (fam.people || []).length ? 'All three are added.' : 'This copy of the app has no sample family.'); return; }
          make(body, 'p', 'gx-note', fam.imputation
            ? 'Added one after another with imputation, leaving the three out of the reference panel as strangers would be: about 45 minutes each.'
            : 'The imputation panel isn\'t installed (App \u2192 Updates), so they are added from their measured variants, in minutes.');
          button(r, 'Add them', 'gx-app-go', async () => {
            try { await post('samples', {}); dialog.close(); if (window.gxAdd) window.gxAdd.progress(fam.people.find((p) => !p.added).id); }
            catch (e) { s.textContent = e.message; }
          });
        }).catch(() => { s.textContent = 'The server did not answer.'; });
      }

      if (view === 'updates') {
        head('Updates', 'Each file is checked against the feed\'s signature before anything changes. Your people and results stay.');
        const body = make(dialog, 'div', 'gx-app-updates');
        const s = status();
        const KIND = { app: 'The app', knowledge: 'Research data', imputation: 'Imputation pack', references: 'Reference files', panel: 'Imputation panel (1000 Genomes)' };
        const STALE = { imputation: 'imputation', analysis: 'analysis' };
        const mb = (n) => !n ? '' : n >= 1e9 ? fill('{} GB', (n / 1e9).toFixed(1)) : fill('{} MB', Math.round(n / 1e6));
        let timer = null;
        const act = async (action, kind) => {
          try { draw(await post('updates', { action, kind })); poll(); } catch (e) { s.textContent = e.message; }
        };
        const poll = () => {
          clearInterval(timer);
          timer = setInterval(async () => {
            if (!dialog.open) { clearInterval(timer); return; }
            try { const st = await (await fetch('/api/updates', { cache: 'no-store' })).json(); draw(st); if (st.job.state !== 'running') clearInterval(timer); }
            catch (e) { /* server busy */ }
          }, 1500);
        };
        const draw = (st) => {
          body.replaceChildren();
          if (!st.feed) make(body, 'p', 'gx-note', 'This copy has no update feed set, so it asks nowhere for updates.');
          else if (st.feed_error) make(body, 'p', 'gx-app-warn', fill('The update feed could not be used: {}', st.feed_error));
          if (st.feed && !st.key) make(body, 'p', 'gx-app-warn', 'This copy has no update key, so no feed can be checked.');
          const auto = st.auto || {};
          if (auto.auto) make(body, 'p', 'gx-note', 'Updates install by themselves: new data as soon as nothing else is working, then the results are made again; a new version of the app when you close it.');
          if (auto.after && auto.after.ok && auto.after.from !== auto.after.version) make(body, 'p', 'gx-note', fill('Updated from version {} to {}.', auto.after.from, auto.after.version));
          if (auto.after && !auto.after.ok) make(body, 'p', 'gx-app-warn', fill('Version {} could not be installed. What happened is in data\\logs\\update.log; an update that fails twice is not tried again, and Get the installer puts it in by hand.', auto.after.version));
          if (auto.error && !st.feed_error) make(body, 'p', 'gx-app-warn', fill('The last automatic update stopped: {}', auto.error));
          const running = st.job.state === 'running';
          const t = make(body, 'div', 'gx-app-packs');
          for (const [kind, r] of Object.entries(st.kinds)) {
            const line = make(t, 'div', 'gx-app-pack');
            const left = make(line, 'div');
            make(left, 'b', null, KIND[kind] || kind);
            make(left, 'span', null, r.installed ? fill('Installed: {}', r.installed) : 'Installed: none');
            if (r.offered && r.newer) make(left, 'span', 'gx-app-new', fill('New: {} {}', r.offered, mb(r.size)).trim());
            if (r.offered && r.newer && !r.fits) make(left, 'span', 'gx-note', 'Needs a newer app first.');
            if (r.notes && r.newer) make(left, 'span', 'gx-note', r.notes);
            const right = make(line, 'div', 'gx-app-row');
            if (kind === 'app' && r.newer && auto.ready === r.offered) {
              make(left, 'span', 'gx-note', 'Downloaded and checked: it installs when you close the app.');
            } else if (kind === 'app' && r.newer) {
              const a = make(right, 'a', 'gx-app-go', 'Get the installer'); a.href = 'https://github.com/Lyceriuss/DNA-Analyzer/releases/latest'; a.target = '_blank'; a.rel = 'noopener';
            } else if (kind !== 'app' && r.newer && r.fits) {
              button(right, 'Install', 'gx-app-go', () => act('install', kind)).disabled = running;
            }
            if ((kind === 'imputation' || kind === 'references' || kind === 'panel') && r.previous) {
              button(right, fill('Back to {}', r.previous), 'gx-add-btn', () => act('rollback', kind)).disabled = running;
            }
          }
          if (st.stale && st.stale.length) {
            const w = make(body, 'div', 'gx-app-stale');
            make(w, 'p', null, fill('The results were made with the data before this update. Recompute makes them again ({}); with a new imputation pack that takes about an hour per person.',
              st.stale.map((x) => STALE[x] || x).join(' and ')));
            button(w, 'Recompute', 'gx-app-go', () => act('recompute')).disabled = running;
          }
          const r = make(body, 'div', 'gx-app-row');   // inside body: redrawn with it
          button(r, 'Close', 'gx-add-btn', () => dialog.close());
          if (st.feed) button(r, 'Check again', 'gx-add-btn', () => act('check')).disabled = running;
          const j = st.job;
          s.textContent = j.state === 'running' ? fill('Working: {}… {}', j.what, (j.log || []).slice(-1)[0] || '')
            : j.state === 'failed' ? fill('{} failed: {}', j.what, j.error)
            : j.state === 'done' ? fill('{}: done. {}', j.what, (j.log || []).slice(-1)[0] || '') : '';
        };
        fetch('/api/updates', { cache: 'no-store' }).then((r) => r.json()).then((st) => { draw(st); if (st.job.state === 'running') poll(); })
          .catch(() => { s.textContent = 'The server did not answer.'; });
      }

      if (view === 'quit') {
        head('Quit DNA-Analyzer?');
        const working = life && life.working;
        make(dialog, 'p', null, working
          ? 'Something is still working: a person being added or a question being researched. Quitting stops it; a person\'s run carries on from where it was with Resume, next time.'
          : 'The app stops. Start it again from its icon on the desktop or in the Start menu.');
        const r = row(), s = status();
        button(r, 'Cancel', 'gx-add-btn', () => dialog.close());
        const go = button(r, 'Quit', working ? 'gx-app-danger' : 'gx-app-go', async () => {
          go.disabled = true;
          try { await post('quit'); gone(true); setTimeout(() => window.close(), 300); }
          catch (e) { s.textContent = e.message; go.disabled = false; }
        });
      }
      if (!dialog.open) dialog.showModal();
    };
    // After a delete: reload once the rebuilt page no longer lists them
    const waitUntil = (ok) => {
      const t = setInterval(async () => {
        try {
          const p = await (await fetch('data/profiles.json', { cache: 'no-store' })).json();
          if (ok(p.map((x) => x.id))) { clearInterval(t); location.reload(); }
        } catch (e) { /* still rebuilding */ }
      }, 3000);
    };
  })();

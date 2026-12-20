/* Studio du simulateur : scénario → algorithmes → pipeline & LLM → lancement.
   Aucune dépendance ; tracés par plots.js (linePlot, legendHTML) ; couleurs du thème via C(). */
(function () {
  'use strict';
  const {boot, url, csrf} = window.STUDIO;
  const $ = id => document.getElementById(id);
  const h = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
  const fmt = v => v == null || !isFinite(v) ? '—' : (Math.abs(v) >= 1e4 || (Math.abs(v) < 1e-3 && v !== 0) ? (+v).toExponential(2) : (+(+v).toPrecision(3)).toString());
  const clone = o => JSON.parse(JSON.stringify(o));
  const debounce = (fn, ms) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; };
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* stockage indisponible */ } },
  };
  async function post(u, body, isForm) {
    const r = await fetch(u, {method: 'POST', headers: isForm ? {'X-CSRF-Token': csrf} : {'Content-Type': 'application/json', 'X-CSRF-Token': csrf},
                              body: isForm ? body : JSON.stringify(body || {})});
    const data = await r.json().catch(() => ({error: `Erreur ${r.status}`}));
    if (!r.ok && !data.error) data.error = `Erreur ${r.status}`;
    return data;
  }

  const STAGE_ICON = {plant: 'P', agent: 'A', vm: 'V', checkpoint: 'C', algorithms: 'Σ', deploy: 'D'};
  const STAGE_HINT = {plant: 'Analyse du système', agent: 'Planifie ou révise avec un LLM', vm: 'Réserve une CVM',
                      checkpoint: 'Tolérance aux pannes', algorithms: 'Exécute et compare', deploy: 'Signe et associe la loi'};
  const GUIDED_FIELDS = {agent: ['agent_id', 'phase'], vm: ['policy', 'cvm_id'], checkpoint: ['enabled', 'eta'],
                         algorithms: ['use_plant_model', 'llm_config_id'], deploy: ['promote', 'sign'], plant: []};
  const CHOICE_LABELS = {plan: 'Planifier (avant)', review: 'Réviser (après)', fastest: 'La plus rapide', least_failures: 'La plus fiable',
                         specific: 'CVM précise', plant_edge: 'Sur l\'edge du plant', if_better: 'Si meilleure que l\'actuelle', always: 'Toujours', never: 'Jamais',
                         quadratic: 'Quadratique', absolute: 'Absolue', itae: 'ITAE', roulette: 'Roulette', tournament: 'Tournoi'};
  const FAMILY_ORDER = ['symbolique', 'PID', 'LLM', 'personnalisé', 'référence'];
  const FAMILY_LABEL = {symbolique: 'Programmation génétique', PID: 'Réglage de PID', LLM: 'Guidés par LLM', 'personnalisé': 'Mes algorithmes', 'référence': 'Référence'};
  const DEFAULT_KPI = ['iae', 'overshoot', 'settling', 'steady_error'];

  /* ======================================================================= état */
  const S = {plantId: +$('plant').value, mode: store.get('studio:mode', 'guided'), step: 1,
             def: null, presetId: null, savedId: null, scenName: '', tab: 'visual', sel: null,
             algos: [], algoLlm: null, stages: [], template: 'simple', selNode: null,
             presets: [], run: null, valid: {ok: false, error: ''}, gpOn: true, ckOn: true,
             kpis: store.get('studio:kpis', DEFAULT_KPI).filter(k => boot.metrics[k])};
  const plant = () => boot.plants.find(p => p.id === S.plantId);
  const key = () => 'studio:plant:' + S.plantId;
  const save = debounce(() => store.set(key(), {def: S.def, presetId: S.presetId, savedId: S.savedId, scenName: S.scenName,
                                                 algos: S.algos, algoLlm: S.algoLlm, stages: S.stages, template: S.template,
                                                 gpOn: S.gpOn, ckOn: S.ckOn}), 300);
  function changed(what) { save(); summaries(); if (what !== 'pipeline-only') validate(); }

  /* ======================================================================= interrupteurs GP & checkpoints */
  function setGP(on, quiet) {
    S.gpOn = on; $('tog-gp').checked = on;
    if (!on) {
      S.algos = S.algos.filter(a => a.name !== 'gp');
      if (!S.algos.length) addAlgo('pid_de');
    } else if (!S.algos.some(a => a.name === 'gp') && !quiet) {
      addAlgo('gp'); const g = S.algos.pop(); S.algos.unshift(g);
    }
    if (!quiet) { renderCatalog(); renderSelection(); renderCanvas(); renderInspector(); changed(); }
  }
  function setCK(on, quiet) {
    S.ckOn = on; $('tog-ck').checked = on;
    let found = false;
    S.stages.forEach(s => { if (s.type === 'checkpoint') { s.config.enabled = on; found = true; } });
    if (on && !found && !quiet) insertStage('checkpoint', smartIndex('checkpoint'));
    if (!quiet) { renderCanvas(); renderInspector(); changed(); }
  }
  $('tog-gp').onchange = e => setGP(e.target.checked);
  $('tog-ck').onchange = e => setCK(e.target.checked);

  /* ======================================================================= mode & étapes */
  function setMode(m) {
    S.mode = m; document.body.dataset.mode = m; store.set('studio:mode', m);
    document.querySelectorAll('#mode button').forEach(b => { b.classList.toggle('on', b.dataset.mode === m); b.setAttribute('aria-checked', b.dataset.mode === m); });
    renderSelection(); renderInspector();
  }
  function go(n) {
    S.step = Math.max(1, Math.min(4, n));
    document.querySelectorAll('section.step').forEach(s => { s.hidden = +s.dataset.step !== S.step; });
    document.querySelectorAll('#stepper button').forEach(b => b.classList.toggle('on', +b.dataset.step === S.step));
    $('prev').style.visibility = S.step === 1 ? 'hidden' : 'visible';
    $('next').hidden = S.step === 4;
    $('foot-hint').textContent = ['', 'Les modifications sont enregistrées automatiquement dans ce navigateur.',
      'Astuce : « Rapide » pour un premier essai, « Approfondi » pour le résultat final.',
      'Glissez les blocs pour changer l\'ordre ; cliquez un bloc pour le régler.', ''][S.step];
    if (S.step === 1) preview();
    if (S.step === 3) { renderCanvas(); renderInspector(); }
    if (S.step === 4) renderChecklist();
    window.scrollTo({top: 0, behavior: 'smooth'});
  }
  function summaries() {
    const d = S.def; if (!d) return;
    const pr = S.presets.find(p => p.id === S.presetId);
    const n = d.ref_steps.length + d.disturbances.length + d.failures.length;
    $('sum-1').textContent = `${pr ? pr.label : 'Personnalisé'} · ${fmt(d.duration)} s · ${n} év.`;
    $('sum-2').textContent = S.algos.length ? S.algos.map(a => shortName(a.name)).join(', ') : 'aucun';
    $('sum-3').textContent = S.valid.ok ? `${S.stages.length} étapes · valide` : 'à compléter';
    const st = (n, ok) => document.querySelector(`#stepper button[data-step="${n}"]`).classList.toggle('warn', !ok);
    st(2, S.algos.length > 0); st(3, S.valid.ok);
  }
  const shortName = n => (boot.algorithms[n] || {label: n}).label.split(' (')[0].replace('Programmation génétique', 'GP');

  /* ======================================================================= 1. scénario */
  async function loadPresets() {
    const r = await fetch(url.scenList + '?plant_id=' + S.plantId).then(x => x.json()).catch(() => ({scenarios: []}));
    S.presets = r.scenarios || [];
    $('presets').innerHTML = S.presets.map(p => `<button type="button" class="preset" data-id="${h(p.id)}" title="${h(p.description)}">
      <span class="scen-icon" data-cat="${h(p.category)}" style="--i:url(${window.STUDIO.icons}${iconFor(p.category)}.svg)"></span>${h(p.label)}</button>`).join('');
    document.querySelectorAll('.preset').forEach(b => b.onclick = () => applyPreset(b.dataset.id));
    markPreset();
  }
  const iconFor = c => ({suivi: 'suivi', rejet: 'rejet', robustesse: 'robustesse', pannes: 'pannes', contraintes: 'contraintes', stress: 'stress'}[c] || 'personnalise');
  function markPreset() { document.querySelectorAll('.preset').forEach(b => b.classList.toggle('on', b.dataset.id === S.presetId)); }
  function normDef(d) {
    const p = plant();
    d = Object.assign({duration: p.duration, reference: p.reference, noise: p.noise || 0, sigma_limit: 50, fail_mode: 'hold', repetitions: 1, measures: []}, clone(d || {}));
    ['ref_steps', 'disturbances', 'failures'].forEach(k => { d[k] = (d[k] || []).map(e => Object.assign({}, e)); });
    return d;
  }
  function applyPreset(id) {
    const p = S.presets.find(x => x.id === id); if (!p) return;
    S.def = normDef(p.definition); S.presetId = id; S.sel = null;
    S.savedId = String(id).startsWith('user:') ? id : null;
    S.scenName = String(id).startsWith('user:') ? p.label : '';
    markPreset(); renderScenario(); changed();
  }
  function customised() { if (S.presetId && !String(S.presetId).startsWith('user:')) { S.presetId = null; markPreset(); } S.savedId = null; $('scen-saved').textContent = ''; }

  function renderScenario() {
    const d = S.def;
    ['duration', 'reference', 'noise', 'sigma_limit', 'repetitions'].forEach(k => { $('f-' + k).value = d[k]; });
    $('f-fail_mode').value = d.fail_mode;
    $('scen-name').value = S.scenName || '';
    $('scen-saved').textContent = S.savedId ? 'enregistré' : '';
    renderTimeline();
    if (S.tab === 'text') syncText();
    preview();
  }
  ['duration', 'reference', 'noise', 'sigma_limit', 'repetitions', 'fail_mode'].forEach(k => {
    $('f-' + k).addEventListener('input', e => {
      const v = k === 'fail_mode' ? e.target.value : +e.target.value;
      if (k !== 'fail_mode' && (!isFinite(v) || (k === 'duration' && v <= 0))) return;
      S.def[k] = k === 'repetitions' ? Math.max(1, Math.min(20, Math.round(v))) : v;
      customised(); if (k === 'duration') renderTimeline(); preview(); changed();
    });
  });

  /* ---- frise d'événements ---- */
  const LANE = {ref_steps: {cls: 'ref', col: 'value', label: 'Nouvelle ϑ', def: () => +(S.def.reference * 1.5).toFixed(3)},
                disturbances: {cls: 'dist', col: 'amplitude', label: 'Amplitude du choc', def: () => -0.5},
                failures: {cls: 'fail', col: 'duration', label: 'Durée (s)', def: () => +(S.def.duration * 0.1).toFixed(2)}};
  function renderTimeline() {
    const d = S.def, T = d.duration;
    Object.keys(LANE).forEach(k => {
      const lane = document.querySelector(`.tl-lane[data-lane="${k}"]`);
      lane.querySelectorAll('.mk').forEach(m => m.remove());
      d[k].forEach((e, i) => {
        const m = document.createElement('div');
        const isSel = S.sel && S.sel.k === k && S.sel.i === i;
        m.className = `mk ${LANE[k].cls}${isSel ? ' sel' : ''}`;
        m.style.left = (100 * Math.min(e.t, T) / T) + '%';
        if (k === 'failures') { m.style.width = Math.max(0.6, 100 * Math.min(e.duration, T - e.t) / T) + '%'; m.innerHTML = `${fmt(e.duration)} s<span class="grip"></span>`; }
        else m.textContent = k === 'ref_steps' ? `ϑ ${fmt(e.value)}` : (e.amplitude > 0 ? '+' : '') + fmt(e.amplitude);
        m.title = `t = ${fmt(e.t)} s`;
        m.tabIndex = 0;
        m.addEventListener('pointerdown', ev => startDrag(ev, k, i, ev.target.classList.contains('grip')));
        m.addEventListener('keydown', ev => { if (ev.key === 'Delete' || ev.key === 'Backspace') { delEvent(k, i); ev.preventDefault(); }
          if (ev.key === 'ArrowLeft' || ev.key === 'ArrowRight') { e.t = clampT(e.t + (ev.key === 'ArrowLeft' ? -1 : 1) * T / 100); customised(); renderTimeline(); preview(); changed(); ev.preventDefault(); } });
        lane.appendChild(m);
      });
    });
    const ticks = niceTicks(T);
    $('tl-axis').innerHTML = ticks.map(t => `<i style="left:${100 * t / T}%${t > T * 0.97 ? ';transform:translateX(-100%)' : ''}">${fmt(t)} s</i>`).join('');
    renderEventEditor();
  }
  function niceTicks(T) { const raw = T / 6, mag = Math.pow(10, Math.floor(Math.log10(raw))), step = [1, 2, 5, 10].map(m => m * mag).find(s => s >= raw); const out = []; for (let t = 0; t <= T + 1e-9; t += step) out.push(+t.toPrecision(8)); return out; }
  const snap = () => { const p = plant(); return Math.max(p.dt, S.def.duration / 400); };
  const clampT = t => Math.max(0, Math.min(S.def.duration, Math.round(t / snap()) * snap()));
  function startDrag(ev, k, i, resize) {
    ev.preventDefault();
    const lane = ev.currentTarget.parentElement, rect = lane.getBoundingClientRect(), e = S.def[k][i], T = S.def.duration;
    const x0 = ev.clientX, t0 = e.t, d0 = e.duration; let moved = false;
    const move = m => {
      const dt = (m.clientX - x0) / rect.width * T;
      if (Math.abs(m.clientX - x0) > 3) moved = true;
      if (!moved) return;
      if (resize) e.duration = Math.max(snap(), Math.min(T - e.t, Math.round((d0 + dt) / snap()) * snap()));
      else e.t = clampT(t0 + dt);
      S.sel = {k, i}; renderTimeline(); previewSoon();
    };
    const up = () => { window.removeEventListener('pointermove', move); window.removeEventListener('pointerup', up);
      if (moved) { customised(); S.def[k].sort((a, b) => a.t - b.t); S.sel = {k, i: S.def[k].indexOf(e)}; changed(); }
      else S.sel = {k, i};
      renderTimeline(); };
    window.addEventListener('pointermove', move); window.addEventListener('pointerup', up);
  }
  function addEvent(k) {
    const list = S.def[k], T = S.def.duration;
    const t = clampT(list.length ? Math.min(T * 0.95, list[list.length - 1].t + T * 0.15) : T * (k === 'failures' ? 0.5 : 0.4));
    const e = {t}; e[LANE[k].col] = LANE[k].def();
    if (k === 'failures') e.duration = Math.min(e.duration, T - t);
    list.push(e); list.sort((a, b) => a.t - b.t);
    S.sel = {k, i: list.indexOf(e)}; customised(); renderTimeline(); preview(); changed();
  }
  function delEvent(k, i) { S.def[k].splice(i, 1); S.sel = null; customised(); renderTimeline(); preview(); changed(); }
  document.querySelectorAll('[data-add]').forEach(b => b.onclick = () => addEvent(b.dataset.add));
  function renderEventEditor() {
    const box = $('tl-edit');
    if (!S.sel || !S.def[S.sel.k][S.sel.i]) { box.hidden = true; return; }
    const {k, i} = S.sel, e = S.def[k][i], L = LANE[k];
    box.hidden = false;
    box.innerHTML = `<i class="dot ${L.cls}"></i>
      <label class="st-field"><span>Instant (s)</span><input type="number" step="any" min="0" data-f="t" value="${e.t}"></label>
      <label class="st-field"><span>${L.label}</span><input type="number" step="any" data-f="${L.col}" value="${e[L.col]}"></label>
      <button type="button" class="btn small danger" id="ev-del">Supprimer</button>
      <button type="button" class="btn small ghost" id="ev-close">Fermer</button>`;
    box.querySelectorAll('input').forEach(inp => inp.addEventListener('change', () => {
      let v = +inp.value; if (!isFinite(v)) return;
      if (inp.dataset.f === 't') v = clampT(v);
      if (inp.dataset.f === 'duration') v = Math.max(snap(), v);
      e[inp.dataset.f] = v; S.def[k].sort((a, b) => a.t - b.t); S.sel = {k, i: S.def[k].indexOf(e)};
      customised(); renderTimeline(); preview(); changed();
    }));
    $('ev-del').onclick = () => delEvent(k, i);
    $('ev-close').onclick = () => { S.sel = null; renderTimeline(); };
  }

  /* ---- éditeur texte ---- */
  function setTab(t) {
    S.tab = t;
    document.querySelectorAll('#ed-tabs button').forEach(b => b.classList.toggle('on', b.dataset.tab === t));
    $('ed-visual').hidden = t !== 'visual'; $('ed-text').hidden = t !== 'text';
    if (t === 'text') syncText();
  }
  async function syncText() {
    const r = await post(url.format, {definition: S.def});
    if (r.text != null && document.activeElement !== $('dsl')) { $('dsl').value = r.text; $('dsl-errors').innerHTML = ''; }
  }
  const parseText = debounce(async () => {
    const r = await post(url.parse, {text: $('dsl').value});
    if (r.errors && r.errors.length) {
      $('dsl-errors').innerHTML = r.errors.map(e => `<div>${e.line ? 'Ligne ' + e.line + ' : ' : ''}${h(e.message)}</div>`).join('');
      return;
    }
    $('dsl-errors').innerHTML = '<span class="ok">✓ Scénario valide, appliqué</span>';
    S.def = normDef(r.definition); S.sel = null; customised(); renderTimeline(); preview(); changed();
    ['duration', 'reference', 'noise', 'sigma_limit', 'repetitions'].forEach(k => { $('f-' + k).value = S.def[k]; });
    $('f-fail_mode').value = S.def.fail_mode;
  }, 450);
  $('dsl').addEventListener('input', parseText);
  document.querySelectorAll('#ed-tabs button').forEach(b => b.onclick = () => setTab(b.dataset.tab));

  $('scen-name').addEventListener('input', e => { S.scenName = e.target.value; save(); });
  async function saveScenario(silent) {
    const name = ($('scen-name').value || '').trim() || 'Scénario du simulateur';
    const r = await post(url.scenSave, {name, scenario: Object.assign({}, S.def, {measures: S.def.measures.length ? S.def.measures : ['iae', 'overshoot', 'settling', 'recovery_time']})});
    if (r.error) { $('scen-saved').textContent = r.error; return null; }
    S.savedId = r.id; S.scenName = name; S.presetId = r.id;
    if (!silent) $('scen-saved').textContent = 'enregistré ✓';
    await loadPresets(); save(); return r.id;
  }
  $('scen-save').onclick = () => saveScenario(false);

  /* ---- aperçu ---- */
  function lawOptions() {
    const p = plant(), opts = [];
    if (p.has_model) opts.push(['plant:' + p.id, 'Modèle actuel du plant']);
    boot.laws.filter(l => l.plant_id === p.id && !l.id.startsWith('plant:')).slice(0, 12).forEach(l => opts.push([l.id, l.label]));
    opts.push(['expr', 'Saisir une expression…'], ['none', 'Boucle ouverte (σ = 0)']);
    $('pv-law').innerHTML = opts.map(([v, l]) => `<option value="${h(v)}">${h(l)}</option>`).join('');
    const remembered = store.get('studio:pvlaw:' + p.id, null);
    $('pv-law').value = remembered && opts.some(o => o[0] === remembered.src) ? remembered.src : opts[0][0];
    $('pv-expr').value = remembered && remembered.expr ? remembered.expr : '3*e + 1*ie';
    $('pv-expr').hidden = $('pv-law').value !== 'expr';
  }
  $('pv-law').onchange = () => { $('pv-expr').hidden = $('pv-law').value !== 'expr'; rememberLaw(); preview(); };
  $('pv-expr').addEventListener('input', debounce(() => { rememberLaw(); preview(); }, 400));
  const rememberLaw = () => store.set('studio:pvlaw:' + S.plantId, {src: $('pv-law').value, expr: $('pv-expr').value});
  let pvSeq = 0;
  async function runPreview(laws, targets) {
    const seq = ++pvSeq;
    const sc = Object.assign({}, S.def, {dt: plant().dt});
    const r = await post(url.preview, {plant_id: S.plantId, scenario: sc, laws, measures: S.kpis});
    if (seq !== pvSeq && targets.y === 'pv-y') return null;
    return r;
  }
  function drawRuns(r, ids) {
    const r0 = r.runs[0], shade = [];
    let s0 = null; r0.down.forEach((v, i) => { if (v && s0 === null) s0 = i; if (!v && s0 !== null) { shade.push([s0, i]); s0 = null; } });
    if (s0 !== null) shade.push([s0, r0.down.length - 1]);
    const ys = r.runs.map((x, k) => ({label: x.label + (x.diverged ? ' (diverge)' : ''), data: x.y, width: k ? 1.6 : 2.4, color: k ? '--muted' : '--accent', dash: k ? [4, 3] : null}));
    ys.push({label: 'Référence ϑ', data: r0.ref, color: '--ink', dash: [6, 4], width: 1.2});
    linePlot($(ids.y), ys, {dt: r0.dt, title: 'Sortie α₀', shade, height: 210});
    $(ids.lg).innerHTML = legendHTML(ys);
    linePlot($(ids.s), r.runs.map((x, k) => ({label: x.label, data: x.s, width: k ? 1.2 : 2, color: k ? '--muted' : '--warn', dash: k ? [4, 3] : null})), {dt: r0.dt, title: 'Commande σ', shade, height: 150});
    const m = r0.metrics || {};
    $(ids.k).innerHTML = S.kpis.map(k => `<div class="kpi"><b>${fmt(m[k])}${r.metric_info[k] && r.metric_info[k].unit ? ' ' + r.metric_info[k].unit : ''}</b><span>${h((r.metric_info[k] || {label: k}).label)}</span></div>`).join('') +
      `<div class="kpi"><b>${fmt(r0.theta)}</b><span>Coût θ</span></div>`;
  }
  async function preview() {
    if (!S.def || S.step !== 1) return;
    const src = $('pv-law').value;
    $('pv-status').textContent = 'calcul…';
    const r = await runPreview([{source: src, expression: $('pv-expr').value}], {y: 'pv-y'});
    if (!r) return;
    if (r.error) { $('pv-status').textContent = r.error; return; }
    $('pv-status').textContent = r.runs[0].diverged ? 'la loi diverge sur ce scénario' : `${r.steps} pas · dt ${r.dt} s`;
    drawRuns(r, {y: 'pv-y', s: 'pv-s', lg: 'pv-lg', k: 'pv-kpis'});
  }
  const previewSoon = debounce(preview, 250);

  /* ---- choix des indicateurs affichés ---- */
  function renderKpiChooser() {
    const box = $('kpi-choose');
    box.innerHTML = Object.entries(boot.metrics).map(([k, m]) =>
      `<label class="chip ${S.kpis.includes(k) ? 'on' : ''}" title="${h(k)}"><input type="checkbox" value="${h(k)}" ${S.kpis.includes(k) ? 'checked' : ''}>${h(m.label)}${m.better === 'higher' ? ' ↑' : ''}${k.includes(':') ? ' ★' : ''}</label>`).join('') +
      `<a class="chip" href="${url.formulas}?kind=metric">＋ Créer un indicateur</a>`;
    box.querySelectorAll('input').forEach(i => i.onchange = () => {
      S.kpis = [...box.querySelectorAll('input:checked')].map(x => x.value).slice(0, 8);
      store.set('studio:kpis', S.kpis); renderKpiChooser(); preview();
    });
  }
  $('kpi-btn').onclick = () => { const b = $('kpi-choose'); b.hidden = !b.hidden; if (!b.hidden) renderKpiChooser(); };

  /* ======================================================================= 2. algorithmes */
  const defaults = name => Object.fromEntries((boot.algorithms[name] || {params: []}).params.map(p => [p.name, p.default]));
  function addAlgo(name, preset = 'equilibre') {
    if (!boot.algorithms[name] || S.algos.some(a => a.name === name)) return;
    const a = {name, preset, params: Object.assign(defaults(name), (boot.algorithms[name].presets || {})[preset] || {})};
    S.algos.push(a);
    if (name === 'llm_search' && S.algoLlm == null && boot.llms.length) S.algoLlm = boot.llms[0].id;
  }
  function renderCatalog() {
    const groups = {};
    Object.entries(boot.algorithms).forEach(([n, a]) => { (groups[a.user ? 'personnalisé' : a.family] ||= []).push([n, a]); });
    if (!groups['personnalisé']) groups['personnalisé'] = [];
    const fams = Object.keys(groups).sort((a, b) => (FAMILY_ORDER.indexOf(a) + 99) % 99 - (FAMILY_ORDER.indexOf(b) + 99) % 99);
    $('catalog').innerHTML = fams.map(f => `<div class="fam"><h3>${h(FAMILY_LABEL[f] || f)}</h3><div class="cards">
      ${f === 'symbolique' && !S.gpOn ? '<p class="hint" style="grid-column:1/-1">GP désactivée (interrupteur en haut de page).</p>' : ''}
      ${groups[f].map(([n, a]) => `<button type="button" class="acard ${S.algos.some(x => x.name === n) ? 'on' : ''}" data-n="${h(n)}" aria-pressed="${S.algos.some(x => x.name === n)}" ${n === 'gp' && !S.gpOn ? 'disabled' : ''}>
        ${n === 'gp' ? '<span class="tag">Recommandé pour débuter</span>' : ''}<strong>${h(a.label)}</strong><small>${h(a.description)}</small></button>`).join('')}
      ${f === 'personnalisé' ? '<button type="button" class="acard import" id="open-import">＋ Importer un algorithme<small>script, API, modèle ou fichier</small></button>' : ''}
      </div></div>`).join('');
    document.querySelectorAll('.acard[data-n]').forEach(b => b.onclick = () => {
      const n = b.dataset.n, i = S.algos.findIndex(a => a.name === n);
      if (i >= 0) S.algos.splice(i, 1); else addAlgo(n);
      renderCatalog(); renderSelection(); changed();
    });
    $('open-import').onclick = openImport;
  }
  function paramInput(algo, p) {
    const v = algo.params[p.name], tip = h(p.help || '');
    const cls = p.essential ? '' : ' x';
    if (p.kind === 'bool') return `<label class="st-field bool${cls}" title="${tip}"><input type="checkbox" data-p="${p.name}" ${v ? 'checked' : ''}>${h(p.name)}</label>`;
    if (p.kind === 'choice') return `<label class="st-field${cls}" title="${tip}"><span>${h(p.name)}</span><select data-p="${p.name}">${p.choices.map(c => `<option value="${h(c)}" ${c === v ? 'selected' : ''}>${h(CHOICE_LABELS[c] || c)}</option>`).join('')}</select></label>`;
    return `<label class="st-field${cls}" title="${tip}"><span>${h(p.name)}</span><input type="number" data-p="${p.name}" value="${v}" ${p.min != null ? `min="${p.min}"` : ''} ${p.max != null ? `max="${p.max}"` : ''} step="${p.kind === 'int' ? 1 : 'any'}"></label>`;
  }
  function renderSelection() {
    $('sel-count').textContent = S.algos.length ? `(${S.algos.length})` : '';
    if (!S.algos.length) { $('selection').innerHTML = '<div class="empty-sel">Aucun algorithme. Cliquez une carte du catalogue — la programmation génétique est un bon point de départ.</div>'; return; }
    $('selection').innerHTML = S.algos.map((a, ai) => {
      const d = boot.algorithms[a.name]; if (!d) return '';
      const presets = boot.preset_order.map(k => [k, boot.preset_labels[k]]).map(([k, l]) => `<button type="button" data-preset="${k}" class="${a.preset === k ? 'on' : ''}">${l}</button>`).join('');
      const llm = a.name === 'llm_search' ? `<label class="st-field" style="margin-top:10px"><span>LLM qui propose les lois</span><select class="llm-select" data-algollm>${llmOptions(S.algoLlm)}</select></label>` : '';
      const test = d.user ? `<button type="button" class="btn small ghost" data-test>Tester sur le plant</button><div class="test-out" data-out></div>` : '';
      return `<div class="selitem" data-ai="${ai}"><header><div><strong>${h(d.label)}</strong><div class="muted small">${h(FAMILY_LABEL[d.user ? 'personnalisé' : d.family] || d.family)}</div></div>
        <button type="button" class="iconbtn" data-rm title="Retirer" aria-label="Retirer ${h(d.label)}">×</button></header>
        <div class="seg small" role="group" aria-label="Préréglage">${presets}${a.preset === 'custom' ? '<button type="button" class="on" disabled>Personnalisé</button>' : ''}</div>
        <div class="params">${d.params.map(p => paramInput(a, p)).join('')}</div>
        ${S.mode === 'guided' && d.params.some(p => !p.essential) ? '<p class="hint">Mode expert : tous les hyperparamètres.</p>' : ''}
        ${llm}${test}</div>`;
    }).join('');
    document.querySelectorAll('.selitem').forEach(el => {
      const a = S.algos[+el.dataset.ai], d = boot.algorithms[a.name];
      el.querySelector('[data-rm]').onclick = () => { S.algos.splice(+el.dataset.ai, 1); renderCatalog(); renderSelection(); changed(); };
      el.querySelectorAll('[data-preset]').forEach(b => b.onclick = () => { a.preset = b.dataset.preset; a.params = Object.assign(defaults(a.name), d.presets[a.preset] || {}); renderSelection(); changed(); });
      el.querySelectorAll('[data-p]').forEach(inp => inp.addEventListener('change', () => {
        const p = d.params.find(x => x.name === inp.dataset.p);
        let v = p.kind === 'bool' ? inp.checked : p.kind === 'choice' ? inp.value : +inp.value;
        if (p.kind === 'int') v = Math.round(v);
        if (typeof v === 'number') { if (p.min != null) v = Math.max(p.min, v); if (p.max != null) v = Math.min(p.max, v); inp.value = v; }
        a.params[p.name] = v; a.preset = 'custom';
        el.querySelectorAll('[data-preset]').forEach(b => b.classList.remove('on')); changed();
      }));
      const ls = el.querySelector('[data-algollm]'); if (ls) ls.onchange = () => { S.algoLlm = ls.value ? +ls.value : null; changed(); };
      const tb = el.querySelector('[data-test]');
      if (tb) tb.onclick = async () => {
        const out = el.querySelector('[data-out]'); tb.disabled = true; out.textContent = 'Essai en cours (3 itérations)…';
        const r = await post(url.testAlgo, {name: a.name, plant_id: S.plantId}); tb.disabled = false;
        out.innerHTML = r.error ? `<span class="err-msg">${h(r.error)}</span>` :
          `θ = <b>${fmt(r.best_cost)}</b> · ${r.evaluations} évaluations · ${r.duration_ms} ms<div class="law" style="margin-top:6px">σ = ${h(r.best_law)}</div>${(r.log || []).length ? `<div class="muted">${h(r.log.slice(-2).join(' · '))}</div>` : ''}`;
      };
    });
  }

  /* ---- import ---- */
  let impKind = 'file';
  function openImport() { $('imp-err').textContent = ''; $('dlg-import').showModal(); }
  document.querySelectorAll('#imp-tabs button').forEach(b => b.onclick = () => {
    impKind = b.dataset.tab;
    document.querySelectorAll('#imp-tabs button').forEach(x => x.classList.toggle('on', x === b));
    document.querySelectorAll('#imp-form [data-pane]').forEach(p => { p.hidden = p.dataset.pane !== impKind; });
  });
  const drop = $('drop'), fileInput = drop.querySelector('input');
  ['dragenter', 'dragover'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.add('on'); }));
  ['dragleave', 'drop'].forEach(t => drop.addEventListener(t, e => { e.preventDefault(); drop.classList.remove('on'); }));
  drop.addEventListener('drop', e => { if (e.dataTransfer.files.length) { fileInput.files = e.dataTransfer.files; $('drop-name').textContent = fileInput.files[0].name; } });
  fileInput.addEventListener('change', () => { $('drop-name').textContent = fileInput.files[0] ? fileInput.files[0].name : ''; });
  $('imp-form').addEventListener('submit', async e => {
    e.preventDefault();
    const fd = new FormData($('imp-form'));
    if (impKind === 'file') {
      if (!fileInput.files.length) { $('imp-err').textContent = 'Choisissez un fichier .json ou .py.'; return; }
      fd.set('kind', fileInput.files[0].name.endsWith('.py') ? 'python' : 'template');
      ['url', 'token', 'template', 'params_text', 'code'].forEach(k => fd.delete(k));
    } else { fd.set('kind', impKind); fd.delete('file'); }
    $('imp-go').disabled = true;
    const r = await post(url.importAlgo, fd, true);
    $('imp-go').disabled = false;
    if (r.error) { $('imp-err').textContent = r.error; return; }
    boot.algorithms = r.algorithms; addAlgo(r.name);
    $('dlg-import').close(); renderCatalog(); renderSelection(); changed();
  });

  /* ======================================================================= 3. pipeline & LLM */
  const llmName = id => { const l = boot.llms.find(x => x.id === +id); return l ? `${l.name}` : 'Simulateur local'; };
  const llmOptions = sel => `<option value="">Simulateur local (hors-ligne)</option>` + boot.llms.map(l => `<option value="${l.id}" ${+sel === l.id ? 'selected' : ''}>${h(l.name)} · ${h(l.model)}</option>`).join('');
  const agentById = id => boot.agents.find(a => a.id === +id);
  function applyTemplate(k) {
    const t = boot.templates[k]; if (!t) return;
    const agentId = boot.agents.length ? boot.agents[0].id : null;
    S.template = k;
    S.stages = clone(t.stages).map(s => { if (s.config.agent_id === '__AGENT__') s.config.agent_id = agentId; return s; });
    S.selNode = S.stages.findIndex(s => s.type === 'agent' && !s.config.agent_id);
    if (S.selNode < 0) S.selNode = S.stages.findIndex(s => s.type === 'algorithms');
    renderTemplates(); renderCanvas(); renderInspector(); changed();
  }
  function renderTemplates() {
    $('pl-templates').innerHTML = boot.template_order.map(k => [k, boot.templates[k]]).map(([k, t]) => `<button type="button" class="tpl ${S.template === k ? 'on' : ''}" data-t="${k}"><strong>${h(t.label)}</strong><small>${h(t.description)}</small></button>`).join('');
    document.querySelectorAll('.tpl').forEach(b => b.onclick = () => applyTemplate(b.dataset.t));
  }
  function renderPalette() {
    $('palette').innerHTML = boot.stage_order.map(t => [t, boot.stage_types[t]]).map(([t, s]) => {
      const full = S.stages.filter(x => x.type === t).length >= s.max;
      return `<button type="button" class="blk ${full ? 'off' : ''}" draggable="${!full}" data-type="${t}" title="${full ? 'Déjà présent dans le pipeline' : h(s.description)}"><span class="nic ${t}">${STAGE_ICON[t] || '•'}</span><span>${h(s.label)}</span></button>`;
    }).join('');
    document.querySelectorAll('.blk').forEach(b => {
      b.addEventListener('dragstart', e => { e.dataTransfer.setData('text/x-stage', b.dataset.type); e.dataTransfer.effectAllowed = 'copy'; $('canvas').classList.add('dragover'); });
      b.addEventListener('dragend', () => $('canvas').classList.remove('dragover'));
      b.onclick = () => { if (!b.classList.contains('off')) insertStage(b.dataset.type, smartIndex(b.dataset.type)); };
    });
    $('llm-list').innerHTML = `<div class="llm-item"><span class="nic llm">L</span><span>Simulateur local<small>intégré, hors-ligne</small></span></div>` +
      boot.llms.map(l => `<div class="llm-item" title="${h(l.provider)}"><span class="nic llm">L</span><span>${h(l.name)}<small>${h(l.model)}</small></span><button type="button" class="iconbtn test" data-llmtest="${l.id}" title="Tester la connexion">⟳</button></div>`).join('');
    document.querySelectorAll('[data-llmtest]').forEach(b => b.onclick = async () => {
      b.textContent = '…'; const r = await post(url.llmTest, {config_id: +b.dataset.llmtest});
      b.textContent = r.ok ? '✓' : '✕'; b.title = r.ok ? `Réponse : ${r.reply}` : r.error;
    });
  }
  function smartIndex(type) {
    if (type === 'plant') return 0;
    const dep = S.stages.findIndex(s => s.type === 'deploy');
    if (type === 'deploy') return S.stages.length;
    if (type === 'vm' || type === 'checkpoint') { const a = S.stages.findIndex(s => s.type === 'algorithms'); if (a >= 0) return a; }
    return dep >= 0 ? dep : S.stages.length;
  }
  function insertStage(type, at) {
    const s = boot.stage_types[type];
    if (!s || S.stages.filter(x => x.type === type).length >= s.max) return;
    const config = Object.fromEntries(s.fields.filter(f => f.kind !== 'algorithms').map(f => [f.name, f.default]));
    if (type === 'agent') { config.agent_id = boot.agents.length ? boot.agents[0].id : null; config.phase = S.stages.some(x => x.type === 'algorithms') && at > S.stages.findIndex(x => x.type === 'algorithms') ? 'review' : 'plan'; }
    S.stages.splice(at, 0, {type, config}); S.selNode = at; S.template = null;
    renderTemplates(); renderCanvas(); renderInspector(); changed();
  }
  function nodeSummary(s) {
    const c = s.config;
    switch (s.type) {
      case 'plant': return plant().name;
      case 'agent': { const a = agentById(c.agent_id); return (a ? a.name : '⚠ choisir un agent') + ' · ' + (c.phase === 'review' ? 'révise' : 'planifie'); }
      case 'vm': return CHOICE_LABELS[c.policy] || c.policy;
      case 'checkpoint': return c.enabled ? `η = ${c.eta}/s · ${+c.interval ? 'I = ' + c.interval + ' s' : 'intervalle optimal'}` : 'désactivés';
      case 'algorithms': return S.algos.length ? S.algos.map(a => shortName(a.name)).join(' · ') : '⚠ aucun algorithme (étape 2)';
      case 'deploy': return `${CHOICE_LABELS[c.promote] || c.promote}${c.sign ? ' · signée' : ''}`;
      default: return '';
    }
  }
  function satellite(s) {
    if (s.type === 'agent') { const a = agentById(s.config.agent_id); return a ? llmName(a.llm_config_id) : null; }
    if (s.type === 'algorithms' && S.algos.some(a => a.name === 'llm_search')) return llmName(S.algoLlm);
    return null;
  }
  let dragFrom = null;
  function renderCanvas() {
    const cv = $('canvas');
    const zone = i => `<div class="drop-zone" data-at="${i}"></div>`;
    cv.innerHTML = S.stages.map((s, i) => {
      const t = boot.stage_types[s.type], sat = satellite(s);
      return zone(i) + `<div class="node-row"><div class="node ${S.selNode === i ? 'sel' : ''}" draggable="true" data-i="${i}" tabindex="0">
          <span class="nic ${s.type}">${STAGE_ICON[s.type] || '•'}</span>
          <span class="txt"><strong>${h(t ? t.label : s.type)}</strong><small>${h(nodeSummary(s))}</small></span>
          <button type="button" class="iconbtn del" data-del="${i}" title="Retirer" aria-label="Retirer l'étape">×</button></div>
        ${sat ? `<button type="button" class="sat" data-sat="${i}" title="LLM utilisé"><span class="nic llm">L</span>${h(sat)}</button>` : '<span></span>'}</div>` +
        (i < S.stages.length - 1 ? '<div class="link"></div>' : '');
    }).join('') + zone(S.stages.length) + (S.stages.length ? '' : '<p class="insp-empty" style="text-align:center">Glissez des blocs ici, ou choisissez un gabarit ci-dessus.</p>');
    cv.querySelectorAll('.node').forEach(n => {
      const i = +n.dataset.i;
      n.onclick = e => { if (e.target.closest('[data-del]')) return; S.selNode = i; renderCanvas(); renderInspector(); };
      n.onkeydown = e => { if (e.key === 'Enter') n.click(); if (e.key === 'Delete') removeStage(i); };
      n.addEventListener('dragstart', e => { dragFrom = i; n.classList.add('dragging'); e.dataTransfer.setData('text/x-node', String(i)); e.dataTransfer.effectAllowed = 'move'; cv.classList.add('dragover'); });
      n.addEventListener('dragend', () => { dragFrom = null; n.classList.remove('dragging'); cv.classList.remove('dragover'); });
    });
    cv.querySelectorAll('[data-del]').forEach(b => b.onclick = () => removeStage(+b.dataset.del));
    cv.querySelectorAll('[data-sat]').forEach(b => b.onclick = () => { S.selNode = +b.dataset.sat; renderCanvas(); renderInspector(); const l = document.querySelector('#inspector .llm-select'); if (l) l.focus(); });
    cv.querySelectorAll('.drop-zone').forEach(z => {
      z.addEventListener('dragover', e => { e.preventDefault(); z.classList.add('on'); });
      z.addEventListener('dragleave', () => z.classList.remove('on'));
      z.addEventListener('drop', e => {
        e.preventDefault(); z.classList.remove('on'); cv.classList.remove('dragover');
        const at = +z.dataset.at, type = e.dataTransfer.getData('text/x-stage'), from = e.dataTransfer.getData('text/x-node');
        if (type) insertStage(type, at);
        else if (from !== '') { const f = +from, [s] = S.stages.splice(f, 1); const to = at > f ? at - 1 : at; S.stages.splice(to, 0, s); S.selNode = to; S.template = null; renderTemplates(); renderCanvas(); renderInspector(); changed(); }
      });
    });
    renderPalette();
  }
  function removeStage(i) { S.stages.splice(i, 1); S.selNode = null; S.template = null; renderTemplates(); renderCanvas(); renderInspector(); changed(); }
  function fieldInput(s, f) {
    const v = s.config[f.name], guided = (GUIDED_FIELDS[s.type] || []).includes(f.name), cls = guided ? '' : ' x';
    if (f.kind === 'algorithms') return `<div class="st-field"><span>Algorithmes</span><div>${S.algos.map(a => `<span class="pill" style="margin:2px">${h(shortName(a.name))} · ${h(boot.preset_labels[a.preset] || 'personnalisé')}</span>`).join('') || '<span class="err-msg">aucun</span>'}</div>
      <button type="button" class="btn small ghost" data-goto="2" style="align-self:flex-start;margin-top:6px">Modifier (étape 2)</button></div>`;
    if (f.kind === 'bool') return `<label class="check${cls}"><input type="checkbox" data-f="${f.name}" ${v ? 'checked' : ''}> ${h(f.label)}</label>`;
    if (f.kind === 'choice') return `<label class="st-field${cls}"><span>${h(f.label)}</span><select data-f="${f.name}">${f.choices.map(c => `<option value="${h(c)}" ${c === v ? 'selected' : ''}>${h(CHOICE_LABELS[c] || (c.startsWith('user:') ? (boot.costs[c] || c) + ' (formule)' : c))}</option>`).join('')}</select></label>`;
    if (f.kind === 'agent') {
      const a = agentById(v);
      return `<label class="st-field"><span>Agent</span><select data-f="agent_id"><option value="">— choisir —</option>${boot.agents.map(x => `<option value="${x.id}" ${+v === x.id ? 'selected' : ''}>${h(x.name)} (${h(x.autonomy)})</option>`).join('')}</select></label>
        <button type="button" class="btn small ghost" id="new-agent" style="margin-top:6px">＋ Nouvel agent</button>
        ${a ? `<label class="st-field"><span>LLM de cet agent</span><select class="llm-select" data-agentllm="${a.id}">${llmOptions(a.llm_config_id)}</select></label>
        <p class="hint">Rôle, outils et consignes : <a href="${url.agentsPage}">page Agents</a>.</p>` : ''}`;
    }
    if (f.kind === 'cvm') return s.config.policy === 'specific' ? `<label class="st-field"><span>${h(f.label)}</span><select data-f="cvm_id">${boot.cvms.map(c => `<option value="${c.id}" ${+v === c.id ? 'selected' : ''}>${h(c.name)} · ${c.mips} MIPS</option>`).join('')}</select></label>` : '';
    if (f.kind === 'llm') return S.algos.some(a => a.name === 'llm_search') ? `<label class="st-field"><span>LLM de la recherche guidée</span><select class="llm-select" data-algollm>${llmOptions(S.algoLlm)}</select></label>` : '';
    return `<label class="st-field${cls}"><span>${h(f.label)}</span><input type="number" step="any" data-f="${f.name}" value="${v ?? ''}" ${f.min != null ? `min="${f.min}"` : ''} ${f.max != null ? `max="${f.max}"` : ''}></label>`;
  }
  function renderInspector() {
    const box = $('inspector'); if (!box) return;
    const s = S.stages[S.selNode];
    if (!s) { box.innerHTML = '<strong>Réglages</strong><p class="insp-empty">Sélectionnez un bloc du pipeline pour le régler.</p>'; return; }
    const t = boot.stage_types[s.type];
    box.innerHTML = `<h3><span class="nic ${s.type}">${STAGE_ICON[s.type]}</span>${h(t.label)}</h3><p class="hint">${h(t.description || STAGE_HINT[s.type])}</p>` +
      (t.fields.length ? t.fields.map(f => fieldInput(s, f)).join('') : '<p class="insp-empty">Rien à régler.</p>') +
      (S.mode === 'guided' && t.fields.some(f => !(GUIDED_FIELDS[s.type] || []).includes(f.name) && !['algorithms', 'agent', 'cvm', 'llm'].includes(f.kind)) ? '<p class="hint">Plus de réglages en mode expert.</p>' : '');
    box.querySelectorAll('[data-f]').forEach(inp => inp.addEventListener('change', () => {
      const f = t.fields.find(x => x.name === inp.dataset.f);
      let v = f.kind === 'bool' ? inp.checked : f.kind === 'number' ? +inp.value : (f.kind === 'agent' || f.kind === 'cvm') ? (inp.value ? +inp.value : null) : inp.value;
      if (f.kind === 'number') { if (f.min != null) v = Math.max(f.min, v); if (f.max != null) v = Math.min(f.max, v); }
      s.config[f.name] = v; S.template = null;
      if (s.type === 'checkpoint' && f.name === 'enabled') { S.ckOn = !!v; $('tog-ck').checked = !!v; }
      renderTemplates(); renderCanvas(); renderInspector(); changed();
    }));
    box.querySelectorAll('[data-goto]').forEach(b => b.onclick = () => go(+b.dataset.goto));
    box.querySelectorAll('[data-algollm]').forEach(sel => sel.onchange = () => { S.algoLlm = sel.value ? +sel.value : null; renderCanvas(); changed(); });
    box.querySelectorAll('[data-agentllm]').forEach(sel => sel.onchange = async () => {
      const r = await post(`${url.agents}/${sel.dataset.agentllm}/llm`, {llm_config_id: sel.value ? +sel.value : null});
      if (!r.error) { boot.agents = r.agents; renderCanvas(); }
    });
    const na = $('new-agent'); if (na) na.onclick = () => openAgentDialog(s);
  }
  function definition() {
    return {stages: S.stages.map(s => s.type === 'algorithms'
      ? {type: s.type, config: Object.assign({}, s.config, {algorithms: S.algos.map(a => ({name: a.name, params: a.params})), llm_config_id: S.algoLlm})}
      : {type: s.type, config: Object.assign({}, s.config)})};
  }
  const validate = debounce(async () => {
    const pill = $('pl-status');
    if (!S.algos.length) { S.valid = {ok: false, error: 'Choisissez au moins un algorithme (étape 2).'}; }
    else {
      const r = await post(url.validate, {definition: definition()});
      S.valid = {ok: !!r.ok, error: r.error || ''};
    }
    pill.className = 'pill ' + (S.valid.ok ? 'ok' : 'bad');
    pill.textContent = S.valid.ok ? '✓ Pipeline valide' : S.valid.error;
    summaries(); if (S.step === 4) renderChecklist();
  }, 250);

  /* ---- fenêtres LLM & agent ---- */
  function fillLlmSelects() { document.querySelectorAll('#agent-form .llm-select').forEach(s => { s.innerHTML = llmOptions(s.value); }); }
  function openLlmDialog() {
    const sel = $('llm-provider');
    sel.innerHTML = Object.entries(boot.providers).map(([k, p]) => `<option value="${k}">${h(p.label)}</option>`).join('');
    sel.value = 'anthropic'; syncProvider(); $('llm-err').textContent = ''; $('dlg-llm').showModal();
  }
  function syncProvider() {
    const p = boot.providers[$('llm-provider').value];
    $('llm-help').textContent = p.help || '';
    $('llm-models').innerHTML = p.models.map(m => `<option value="${h(m)}">`).join('');
    $('llm-model').value = p.models[0] || '';
    $('llm-key-row').hidden = !p.needs_key;
    $('llm-base').placeholder = p.base_url || 'par défaut';
  }
  $('llm-provider').onchange = syncProvider;
  $('llm-add').onclick = openLlmDialog;
  $('llm-form').addEventListener('submit', async e => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData($('llm-form')).entries());
    const r = await post(url.llm, data);
    if (r.error) { $('llm-err').textContent = r.error; return; }
    boot.llms = r.llms; $('dlg-llm').close(); $('llm-form').reset();
    renderCanvas(); renderInspector(); renderSelection(); fillLlmSelects();
  });
  let agentTarget = null;
  function openAgentDialog(stage) { agentTarget = stage; fillLlmSelects(); $('agent-err').textContent = ''; $('dlg-agent').showModal(); }
  $('agent-form').addEventListener('submit', async e => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData($('agent-form')).entries());
    data.llm_config_id = data.llm_config_id ? +data.llm_config_id : null;
    const r = await post(url.agents, data);
    if (r.error) { $('agent-err').textContent = r.error; return; }
    boot.agents = r.agents;
    if (agentTarget) agentTarget.config.agent_id = r.id;
    S.stages.forEach(s => { if (s.type === 'agent' && !s.config.agent_id) s.config.agent_id = r.id; });
    $('dlg-agent').close(); renderCanvas(); renderInspector(); changed();
  });

  /* ======================================================================= 4. lancement */
  function renderChecklist() {
    const pr = S.presets.find(p => p.id === S.presetId), d = S.def;
    const usedLlms = new Set();
    S.stages.forEach(s => { if (s.type === 'agent') { const a = agentById(s.config.agent_id); if (a) usedLlms.add(llmName(a.llm_config_id)); } });
    if (S.algos.some(a => a.name === 'llm_search')) usedLlms.add(llmName(S.algoLlm));
    const item = (ok, title, sub, step) => `<li class="${ok ? '' : 'bad'}"><div>${title}<small>${sub}</small>${step ? `<a href="#" data-goto="${step}">modifier</a>` : ''}</div></li>`;
    $('checklist').innerHTML =
      item(true, `Plant : ${h(plant().name)}`, h(plant().dynamics_label)) +
      item(true, `GP ${S.gpOn ? 'activée' : 'désactivée'} · checkpoints ${S.ckOn ? 'activés' : 'désactivés'}`, S.ckOn ? 'les pannes de CVM sont rattrapées par rollback' : 'une panne de CVM fait repartir l\'algorithme du début') +
      item(true, `Scénario : ${h(pr ? pr.label : (S.scenName || 'personnalisé'))}`, `${fmt(d.duration)} s · ${d.ref_steps.length} consigne(s), ${d.disturbances.length} choc(s), ${d.failures.length} panne(s) — sert au rejeu de la loi trouvée`, 1) +
      item(S.algos.length > 0, `${S.algos.length} algorithme(s)`, S.algos.map(a => `${h(shortName(a.name))} (${h(boot.preset_labels[a.preset] || 'personnalisé')})`).join(', ') || 'aucun', 2) +
      item(S.valid.ok, `Pipeline : ${S.stages.length} étapes`, S.valid.ok ? S.stages.map(s => h(boot.stage_types[s.type].label)).join(' → ') : h(S.valid.error), 3) +
      (usedLlms.size ? item(true, 'LLM', [...usedLlms].map(h).join(', ')) : '');
    document.querySelectorAll('#checklist [data-goto]').forEach(a => a.onclick = e => { e.preventDefault(); go(+a.dataset.goto); });
    $('launch').disabled = !S.valid.ok || (S.run && ['queued', 'running'].includes(S.run.status));
  }
  $('launch').onclick = async () => {
    $('launch-err').textContent = ''; $('launch').disabled = true;
    const r = await post(url.run, {plant_id: S.plantId, name: $('pl-name').value, definition: definition()});
    if (r.error) { $('launch-err').textContent = r.error; $('launch').disabled = false; return; }
    S.run = {id: r.run_id, dataUrl: r.data_url, runUrl: r.run_url, since: 0, status: 'queued', series: {}, log: []};
    $('run-empty').hidden = true; $('run-live').hidden = false; $('run-best').hidden = true; $('run-actions').hidden = true; $('replay').hidden = true;
    $('run-log').innerHTML = ''; poll();
  };
  async function poll() {
    const run = S.run; if (!run) return;
    const d = await fetch(run.dataUrl + '?since=' + run.since).then(x => x.json()).catch(() => null);
    if (!d || S.run !== run) return;
    run.status = d.status;
    const pill = $('run-status'); pill.textContent = {queued: 'en file', running: 'en cours', done: 'terminé', failed: 'échec', cancelled: 'annulé', interrupted: 'interrompu', cancelling: 'annulation…'}[d.status] || d.status;
    pill.className = 'pill ' + (d.status === 'done' ? 'ok' : ['failed', 'cancelled', 'interrupted'].includes(d.status) ? 'bad' : 'run');
    const def = definition().stages;
    $('run-stages').innerHTML = d.stages.map((st, i) => `<span class="pill ${st.status}" title="${h(st.summary || '')}"><span class="nic ${def[i] ? def[i].type : ''}" style="width:16px;height:16px;font-size:9px">${STAGE_ICON[def[i] && def[i].type] || '•'}</span>${h(boot.stage_types[def[i] ? def[i].type : 'plant'].label)}</span>`).join('');
    d.events.forEach(ev => {
      run.since = Math.max(run.since, ev.id);
      if (ev.kind === 'algo_unit' && ev.best != null && ev.best < 1e6) (run.series[ev.label] ||= []).push(ev.best);
      const line = logLine(ev); if (line) run.log.push(line);
    });
    const labels = Object.keys(run.series);
    if (labels.length) {
      const n = Math.max(...labels.map(l => run.series[l].length));
      const ser = labels.map(l => ({label: l, data: run.series[l].concat(Array(n - run.series[l].length).fill(null))}));
      linePlot($('run-conv'), ser, {title: 'Meilleur coût θ par itération', unit: '', height: 200});
      $('run-lg').innerHTML = legendHTML(ser);
    }
    $('run-log').innerHTML = run.log.slice(-40).map(l => `<div>${l}</div>`).join(''); $('run-log').scrollTop = 1e9;
    if (['queued', 'running', 'cancelling'].includes(d.status)) { setTimeout(poll, 900); return; }
    renderChecklist();
    if (d.error) $('launch-err').textContent = d.error;
    if (d.status === 'done' && d.best) finished(d.best);
    else { $('run-actions').hidden = false; $('run-actions').innerHTML = `<a class="btn small ghost" href="${run.runUrl}">Voir le journal complet</a>`; }
  }
  function logLine(ev) {
    switch (ev.kind) {
      case 'stage_start': return `<b>▶ ${h(ev.label)}</b>`;
      case 'stage_done': return `✓ ${h(ev.summary || '')}`;
      case 'agent_step': return `🤖 ${h(ev.tool || '?')}${ev.thought ? ' — ' + h(String(ev.thought).slice(0, 90)) : ''}${ev.error ? ' <span class="err-msg">' + h(ev.error) + '</span>' : ''}`;
      case 'algo_start': return `Σ ${h(ev.label)} démarre`;
      case 'algo_done': return `Σ ${h(ev.label)} : θ = <b>${fmt(ev.cost)}</b> (${h(ev.stop_reason || '')})`;
      case 'checkpoint_event': return ev.event === 'checkpoint' ? null : `<span style="color:var(--${ev.event === 'failure' ? 'danger' : 'info'})">${ev.event === 'failure' ? '⚡ panne de CVM' : ev.event === 'rollback' ? '↺ reprise au dernier checkpoint' : '⟲ redémarrage'}</span> (${h(ev.label)}, t = ${fmt(ev.t)} s)`;
      case 'deploy': return `🚀 déployée : ${h(ev.label)} θ = ${fmt(ev.theta_noiseless)}${ev.promoted ? ' · associée au plant' : ''}`;
      case 'error': return `<span class="err-msg">${h(ev.message)}</span>`;
      case 'log': return h(ev.message);
      default: return null;
    }
  }
  async function finished(best) {
    const run = S.run;
    $('run-best').hidden = false;
    $('run-best').innerHTML = `<div class="muted small">Meilleure loi — ${h(best.label)}, θ = <b>${fmt(best.cost)}</b></div><div class="law">σ = ${h(best.law_str)}</div>`;
    $('run-actions').hidden = false;
    $('run-actions').innerHTML = `<button type="button" class="btn small" id="act-scene">Ouvrir dans la scène animée</button>
      <form method="post" action="${url.campaign}" class="inline" id="act-camp"><input type="hidden" name="_csrf" value="${csrf}">
        <input type="hidden" name="plant_id" value="${S.plantId}"><input type="hidden" name="name" value="${h($('pl-name').value)} — comparaison">
        <input type="hidden" name="laws" value="run:${run.id}"><input type="hidden" name="laws" value="none">
        <button type="submit" class="btn small ghost">Comparer en campagne</button></form>
      <a class="btn small ghost" href="${run.runUrl}">Journal complet</a>`;
    $('act-scene').onclick = async () => {
      const sid = S.savedId || await saveScenario(true);
      const q = new URLSearchParams({plant_id: S.plantId, law_a: 'run:' + run.id}); if (sid) q.set('scenario', sid);
      window.location = url.scene + '?' + q;
    };
    $('act-camp').addEventListener('submit', async e => {
      e.preventDefault();
      const sid = S.savedId || await saveScenario(true), f = $('act-camp');
      [sid, 'step', 'disturbance', 'cvm_long_zero'].filter(Boolean).forEach(v => { const i = document.createElement('input'); i.type = 'hidden'; i.name = 'scenarios'; i.value = v; f.appendChild(i); });
      f.submit();
    });
    const r = await runPreview([{source: 'run:' + run.id}, {source: 'none'}], {y: 'rp-y'});
    if (r && !r.error) { $('replay').hidden = false; drawRuns(r, {y: 'rp-y', s: 'rp-s', lg: 'rp-lg', k: 'rp-kpis'}); }
    boot.laws.unshift({id: 'run:' + run.id, label: `Pipeline #${run.id} — ${best.label} (θ=${fmt(best.cost)})`, plant_id: S.plantId, law: best.law_str});
  }

  /* ======================================================================= démarrage */
  async function loadPlant() {
    const saved = store.get(key(), null);
    lawOptions();
    await loadPresets();
    if (saved && saved.def) {
      Object.assign(S, {def: normDef(saved.def), presetId: saved.presetId, savedId: saved.savedId, scenName: saved.scenName || '',
                        algos: (saved.algos || []).filter(a => boot.algorithms[a.name]), algoLlm: saved.algoLlm ?? null,
                        stages: saved.stages || [], template: saved.template,
                        gpOn: saved.gpOn !== false, ckOn: saved.ckOn !== false});
      markPreset();
    } else {
      const step = S.presets.find(p => p.id === 'step');
      S.def = normDef(step ? step.definition : {}); S.presetId = step ? 'step' : null; S.savedId = null; S.scenName = '';
      S.algos = []; boot.default_algorithms.forEach(n => addAlgo(n));
      S.stages = []; S.gpOn = true; S.ckOn = true;
    }
    if (!S.stages.length) applyTemplate(boot.agents.length ? 'planned' : 'simple');
    setGP(S.gpOn, true); setCK(S.ckOn, true);
    S.selNode = null; S.sel = null; S.run = null;
    renderScenario(); renderCatalog(); renderSelection(); renderTemplates(); renderCanvas(); renderInspector();
    $('run-empty').hidden = false; $('run-live').hidden = true; $('replay').hidden = true;
    $('run-status').textContent = 'pas encore lancée'; $('run-status').className = 'pill';
    changed();
  }
  $('plant').onchange = () => { S.plantId = +$('plant').value; loadPlant(); };
  document.querySelectorAll('#mode button').forEach(b => b.onclick = () => setMode(b.dataset.mode));
  document.querySelectorAll('#stepper button').forEach(b => b.onclick = () => go(+b.dataset.step));
  $('prev').onclick = () => go(S.step - 1);
  $('next').onclick = () => go(S.step + 1);
  window.addEventListener('resize', debounce(() => { if (S.step === 1) preview(); }, 200));
  setMode(S.mode);
  loadPlant().then(() => go(1));
})();

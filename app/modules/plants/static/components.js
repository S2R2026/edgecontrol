/* Éditeur de chaîne d'actionneurs (formulaires « nouveau plant » et « configuration »).
   mountActuators(root, hiddenInput, catalog, initial) — catalog = {nom: {label, description, params}} */
window.mountActuators = function (root, hidden, catalog, initial) {
  const chain = (initial || []).map(a => ({type: a.type, params: Object.assign({}, a.params)}));
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const defaults = t => Object.fromEntries(Object.entries(catalog[t].params).map(([k, p]) => [k, p.default]));
  function sync() { hidden.value = JSON.stringify(chain); }
  function render() {
    root.innerHTML = `<div class="act-flow"><span class="act-node">σ (CVM)</span>${chain.map((a, i) => {
      const c = catalog[a.type] || {label: a.type, params: {}};
      return `<span class="act-arrow">→</span><div class="act-node act-item" data-i="${i}">
        <div class="act-top"><strong>${esc(c.label)}</strong><button type="button" class="act-x" data-del="${i}" aria-label="Retirer">×</button></div>
        ${Object.entries(c.params).map(([k, p]) => `<label title="${esc(p.help)}">${esc(k)}<input type="number" step="any" data-k="${k}" value="${a.params[k] ?? p.default}" min="${p.min}" max="${p.max}"></label>`).join('')}
        <div class="act-move">${i ? `<button type="button" data-up="${i}" aria-label="Monter">◀</button>` : ''}${i < chain.length - 1 ? `<button type="button" data-down="${i}" aria-label="Descendre">▶</button>` : ''}</div>
      </div>`; }).join('')}<span class="act-arrow">→</span><span class="act-node">plant</span></div>
      <div class="act-add"><select aria-label="Type d'actionneur">${Object.entries(catalog).map(([k, c]) => `<option value="${esc(k)}" title="${esc(c.description)}">${esc(c.label)}</option>`).join('')}</select>
      <button type="button" class="btn small ghost">＋ Ajouter un actionneur</button>
      <span class="muted small">${chain.length ? '' : 'Chaîne vide = actionneur idéal.'}</span></div>`;
    root.querySelector('.act-add button').onclick = () => { const t = root.querySelector('.act-add select').value; if (chain.length < 6) { chain.push({type: t, params: defaults(t)}); render(); } };
    root.querySelectorAll('[data-del]').forEach(b => b.onclick = () => { chain.splice(+b.dataset.del, 1); render(); });
    root.querySelectorAll('[data-up]').forEach(b => b.onclick = () => { const i = +b.dataset.up; [chain[i - 1], chain[i]] = [chain[i], chain[i - 1]]; render(); });
    root.querySelectorAll('[data-down]').forEach(b => b.onclick = () => { const i = +b.dataset.down; [chain[i + 1], chain[i]] = [chain[i], chain[i + 1]]; render(); });
    root.querySelectorAll('.act-item input').forEach(inp => inp.addEventListener('input', () => {
      chain[+inp.closest('.act-item').dataset.i].params[inp.dataset.k] = +inp.value; sync(); }));
    sync();
  }
  render();
};

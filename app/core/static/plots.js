/* Petits tracés Canvas sans dépendance (utilisés par les scénarios et le simulateur).
   Les couleurs viennent du thème CSS : C('--accent'), etc. (défini dans base.html). */
(function () {
  const PALETTE = ['--accent', '--warn', '--info', '--danger', '--ok', '--muted', '--ink'];
  function setup(cv, h) {
    const dpr = window.devicePixelRatio || 1, w = cv.clientWidth || cv.parentElement.clientWidth;
    h = h || cv.clientHeight || 260;
    cv.width = w * dpr; cv.height = h * dpr; cv.style.height = h + 'px';
    const c = cv.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, w, h);
    c.font = '11.5px IBM Plex Sans, system-ui, sans-serif';
    return {c, w, h};
  }
  function nice(lo, hi, n) {
    const span = hi - lo || 1, step0 = span / n, mag = Math.pow(10, Math.floor(Math.log10(step0)));
    const step = [1, 2, 5, 10].map(m => m * mag).find(s => s >= step0) || step0;
    const out = []; for (let v = Math.ceil(lo / step) * step; v <= hi + 1e-9; v += step) out.push(+v.toPrecision(10));
    return out;
  }
  const fmt = v => Math.abs(v) >= 1e4 || (Math.abs(v) < 1e-2 && v !== 0) ? v.toExponential(1) : (+v.toPrecision(3)).toString();

  /* series: [{data:[y...], label, color:'--accent', dash:[], width}], opts: {dt, title, shade:[[i0,i1]], playhead:i, ymin, ymax, height} */
  window.linePlot = function (cv, series, opts = {}) {
    const {c, w, h} = setup(cv, opts.height);
    const pad = {l: 46, r: 12, t: opts.title ? 26 : 12, b: 30};
    const all = series.flatMap(s => s.data.filter(v => v != null && isFinite(v) && Math.abs(v) < 1e5));
    let lo = opts.ymin ?? Math.min(...all), hi = opts.ymax ?? Math.max(...all);
    if (!isFinite(lo)) { lo = 0; hi = 1; }
    const m = (hi - lo) * 0.08 || 0.5; lo -= m; hi += m;
    const n = Math.max(...series.map(s => s.data.length), 2), dt = opts.dt || 1;
    const X = i => pad.l + (w - pad.l - pad.r) * i / (n - 1), Y = v => pad.t + (h - pad.t - pad.b) * (1 - (v - lo) / (hi - lo));
    if (opts.title) { c.fillStyle = C('--ink'); c.font = '600 12.5px IBM Plex Sans, system-ui, sans-serif'; c.fillText(opts.title, pad.l, 15); c.font = '11.5px IBM Plex Sans, system-ui, sans-serif'; }
    (opts.shade || []).forEach(([a, b]) => { c.fillStyle = C('--danger'); c.globalAlpha = 0.1; c.fillRect(X(a), pad.t, X(b) - X(a), h - pad.t - pad.b); c.globalAlpha = 1; });
    c.strokeStyle = C('--line'); c.fillStyle = C('--muted'); c.lineWidth = 1; c.textAlign = 'right';
    nice(lo, hi, 4).forEach(v => { c.beginPath(); c.moveTo(pad.l, Y(v)); c.lineTo(w - pad.r, Y(v)); c.stroke(); c.fillText(fmt(v), pad.l - 6, Y(v) + 4); });
    c.textAlign = 'center';
    nice(0, (n - 1) * dt, 6).forEach(t => { const x = X(t / dt); if (x <= w - pad.r + 1) c.fillText(fmt(t) + (opts.unit ?? ' s'), x, h - 10); });
    series.forEach((s, k) => {
      c.strokeStyle = C(s.color || PALETTE[k % PALETTE.length]); c.lineWidth = s.width || 2; c.setLineDash(s.dash || []);
      c.beginPath(); let pen = false;
      s.data.forEach((v, i) => { if (v == null || !isFinite(v) || Math.abs(v) >= 1e5) { pen = false; return; } const y = Math.max(pad.t, Math.min(h - pad.b, Y(v))); pen ? c.lineTo(X(i), y) : c.moveTo(X(i), y); pen = true; });
      c.stroke(); c.setLineDash([]);
    });
    if (opts.playhead != null) { c.strokeStyle = C('--danger'); c.lineWidth = 1; c.beginPath(); c.moveTo(X(opts.playhead), pad.t); c.lineTo(X(opts.playhead), h - pad.b); c.stroke(); }
    return {X, Y, pad};
  };

  /* axes: [labels], series: [{values:[0..100], label, color}] */
  window.radarPlot = function (cv, axes, series, opts = {}) {
    const {c, w, h} = setup(cv, opts.height || 320);
    const cx = w / 2, cy = h / 2 + 4, R = Math.min(w * 0.6, h) / 2 - 40, n = axes.length;
    const P = (i, r) => [cx + Math.sin(2 * Math.PI * i / n) * r, cy - Math.cos(2 * Math.PI * i / n) * r];
    c.strokeStyle = C('--line'); c.lineWidth = 1;
    [25, 50, 75, 100].forEach(p => { c.beginPath(); for (let i = 0; i <= n; i++) { const [x, y] = P(i % n, R * p / 100); i ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); });
    c.fillStyle = C('--muted');
    axes.forEach((a, i) => {
      const [x, y] = P(i, R); c.beginPath(); c.moveTo(cx, cy); c.lineTo(x, y); c.stroke();
      const [lx, ly] = P(i, R + 14), dx = lx - cx;
      c.textAlign = Math.abs(dx) < 8 ? 'center' : dx > 0 ? 'left' : 'right';
      // libellé sur deux lignes au plus, coupé au mot le plus proche du milieu
      const words = a.split(' '); let l1 = a, l2 = '';
      if (a.length > 16 && words.length > 1) { let best = 1; words.forEach((_, k) => { if (k && Math.abs(words.slice(0, k).join(' ').length - a.length / 2) < Math.abs(words.slice(0, best).join(' ').length - a.length / 2)) best = k; });
        l1 = words.slice(0, best).join(' '); l2 = words.slice(best).join(' '); }
      const top = ly + (Math.abs(dx) < 8 ? (ly < cy ? -6 : 10) : 4) - (l2 ? 6 : 0);
      c.fillText(l1, lx, top); if (l2) c.fillText(l2.length > 22 ? l2.slice(0, 21) + '…' : l2, lx, top + 13);
    });
    series.forEach((s, k) => {
      const col = C(s.color || PALETTE[k % PALETTE.length]);
      c.beginPath(); s.values.forEach((v, i) => { const [x, y] = P(i, R * Math.max(0, v ?? 0) / 100); i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.closePath();
      c.strokeStyle = col; c.lineWidth = 2; c.stroke(); c.globalAlpha = 0.08; c.fillStyle = col; c.fill(); c.globalAlpha = 1;
    });
  };

  window.legendHTML = series => series.map((s, k) =>
    `<span class="lg"><i style="background:${C(s.color || PALETTE[k % PALETTE.length])}${s.dash ? ';opacity:.6' : ''}"></i>${String(s.label).replace(/</g, '&lt;')}</span>`).join('');
  window.PLOT_PALETTE = PALETTE;
})();

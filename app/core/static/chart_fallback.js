/* Tracés locaux de secours quand Chart.js CDN est indisponible (mode hors ligne).
   Interface minimale: data, update() ; la version Chart.js reste prioritaire. */
(function () {
  const colors = ['--accent', '--warn', '--info', '--danger', '--ok', '--muted'];
  window.fallbackChart = function (id, cfg) {
    const canvas = document.getElementById(id);
    if (!canvas) return null;
    const chart = {data: cfg.data, update: function () {
      const ds = chart.data.datasets || [];
      if (cfg.type === 'line' && window.linePlot) {
        const labels = chart.data.labels || [];
        let step = labels.length > 1 ? Number(labels[1]) - Number(labels[0]) : 1;
        if (!Number.isFinite(step) || step <= 0) step = 1;
        const series = ds.map((d, i) => ({data: d.data || [], label: d.label || '',
          color: colors[i % colors.length], dash: d.borderDash || [], width: d.borderWidth || 2}));
        window.linePlot(canvas, series, {dt: step, unit: ''});
      } else if (cfg.type === 'bar') {
        const w = canvas.parentElement.clientWidth || 400, h = canvas.parentElement.clientHeight || 260;
        const scale = window.devicePixelRatio || 1;
        canvas.width = w * scale; canvas.height = h * scale;
        const ctx = canvas.getContext('2d'); ctx.scale(scale, scale);
        const vals = ds[0]?.data || [], labels = chart.data.labels || [];
        const max = Math.max(1, ...vals.map(Number));
        const row = Math.max(20, (h - 30) / Math.max(1, vals.length));
        vals.forEach((v, i) => {
          const y = 8 + i * row;
          ctx.fillStyle = getComputedStyle(document.documentElement).getPropertyValue(colors[i % colors.length]).trim() || '#16816d';
          ctx.fillRect(12, y + 13, (w - 24) * Number(v) / max, Math.min(17, row - 17));
          ctx.fillStyle = getComputedStyle(document.documentElement).getPropertyValue('--ink').trim() || '#333';
          ctx.font = '11px sans-serif'; ctx.fillText(String(labels[i] || '') + ' : ' + Number(v).toPrecision(4), 12, y + 10);
        });
      }
    }};
    chart.update();
    return chart;
  };
})();

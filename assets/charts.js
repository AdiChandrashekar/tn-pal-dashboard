/* Small SVG/HTML chart helpers. Every function returns an HTML string.
   Elements with data-tip show a tooltip; elements with data-href navigate. */
(function () {
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  function niceMax(v) {
    if (v <= 0) return 10;
    const p = Math.pow(10, Math.floor(Math.log10(v)));
    for (const m of [1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10]) if (m * p >= v) return m * p;
    return 10 * p;
  }

  // series: [{name, color, data, dash}]; target: number; band: index to shade (e.g. exams)
  function line({ labels, series, target, targetLabel, yMax, yMin = 0, band, bandLabel, w = 420, h = 200, unit = "", area = true, fmt = v => v }) {
    const L = 32, R = 14, T = 22, B = 24;
    const all = series.flatMap(s => s.data).filter(v => v != null);
    const max = yMax || niceMax(Math.max(...all, target || 0) * 1.05);
    const n = labels.length;
    const x = i => L + (n === 1 ? 0.5 : i / (n - 1)) * (w - L - R);
    const y = v => T + (1 - (v - yMin) / (max - yMin)) * (h - T - B);
    let s = "";
    if (band != null) {
      const bw = (w - L - R) / Math.max(1, n - 1) * 0.6;
      s += `<rect x="${x(band) - bw / 2}" y="${T}" width="${bw}" height="${h - T - B}" fill="#eef1f6"/>`;
      if (bandLabel) s += `<text x="${x(band)}" y="${T - 6}" text-anchor="middle" font-size="10" fill="#8a93a2">${esc(bandLabel)}</text>`;
    }
    for (let k = 0; k <= 3; k++) {
      const v = yMin + (max - yMin) * k / 3;
      s += `<line x1="${L}" x2="${w - R}" y1="${y(v)}" y2="${y(v)}" stroke="#e4e8ef"/>`;
      s += `<text x="${L - 8}" y="${y(v) + 3.5}" text-anchor="end" font-size="10" fill="#5d6675">${Math.round(v)}${unit}</text>`;
    }
    labels.forEach((m, i) => s += `<text x="${x(i)}" y="${h - 6}" text-anchor="middle" font-size="10" fill="#5d6675">${esc(m)}</text>`);
    if (area && series[0]) {
      const top = series[0].data.map((v, i) => `${x(i)},${y(v)}`).join(" ");
      s += `<defs><linearGradient id="ga" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a6fa5" stop-opacity=".16"/><stop offset="1" stop-color="#4a6fa5" stop-opacity="0"/></linearGradient></defs>`;
      s += `<polygon points="${x(0)},${y(yMin)} ${top} ${x(n - 1)},${y(yMin)}" fill="url(#ga)"/>`;
    }
    if (target != null) {
      s += `<line x1="${L}" x2="${w - R}" y1="${y(target)}" y2="${y(target)}" stroke="#f5b82e" stroke-width="2" stroke-dasharray="5 4"/>`;
      s += `<text x="${w - R}" y="${y(target) - 6}" text-anchor="end" font-size="10.5" font-weight="700" fill="#7a5208">${esc(targetLabel || "Target " + target)}</text>`;
    }
    series.slice().reverse().forEach(sr => {
      const d = sr.data.map((v, i) => (i ? "L" : "M") + x(i).toFixed(1) + " " + y(v).toFixed(1)).join(" ");
      s += `<path d="${d}" fill="none" stroke="${sr.color}" stroke-width="2.2" stroke-linejoin="round" ${sr.dash ? `stroke-dasharray="${sr.dash}"` : ""}/>`;
      s += `<circle cx="${x(n - 1)}" cy="${y(sr.data[n - 1])}" r="3.5" fill="${sr.color}"/>`;
      sr.data.forEach((v, i) => s += `<circle cx="${x(i)}" cy="${y(v)}" r="8" fill="transparent" data-tip="${esc(sr.name)} · ${esc(labels[i])}: ${esc(fmt(v))}"/>`);
    });
    return `<svg class="chart" viewBox="0 0 ${w} ${h}" role="img">${s}</svg>`;
  }

  function spark(data, color) {
    const w = 64, h = 26, p = 3;
    const min = Math.min(...data), max = Math.max(...data);
    const pts = data.map((v, i) => [p + i * (w - 2 * p) / (data.length - 1), h - p - (v - min) / ((max - min) || 1) * (h - 2 * p)]);
    const d = pts.map((q, i) => (i ? "L" : "M") + q[0].toFixed(1) + " " + q[1].toFixed(1)).join(" ");
    const [lx, ly] = pts[pts.length - 1];
    return `<svg class="spark" viewBox="0 0 ${w} ${h}" aria-hidden="true"><path d="${d}" fill="none" stroke="${color}" stroke-width="1.6" stroke-linejoin="round"/><circle cx="${lx}" cy="${ly}" r="2.2" fill="${color}"/></svg>`;
  }

  // items: [{label, value, cls, href, tip}]
  function bars(items, { max, target, fmt = v => v } = {}) {
    const m = max || niceMax(Math.max(...items.map(i => i.value), target || 0));
    return `<div class="bars">${items.map(it => `
      <div class="bar-row" ${it.href ? `data-href="${it.href}"` : ""} data-tip="${esc(it.tip || it.label + ": " + fmt(it.value))}">
        <span class="bar-label">${esc(it.label)}</span>
        <span class="bar-track"><span class="bar-fill ${it.cls || ""}" style="width:${Math.max(0, Math.min(100, it.value / m * 100))}%"></span>
        ${target != null ? `<span class="bar-target" style="left:${target / m * 100}%"></span>` : ""}</span>
        <span class="bar-val">${esc(fmt(it.value))}</span>
      </div>`).join("")}</div>`;
  }

  // points: [{x, y, tip, href, color}]
  function scatter(points, { w = 420, h = 240, xMax, xLabel = "", yLabel = "", yMin, yMax, hline } = {}) {
    const L = 36, R = 12, T = 12, B = 34;
    const xs = points.map(p => p.x), ys = points.map(p => p.y);
    const X1 = xMax || niceMax(Math.max(...xs));
    const Y0 = yMin != null ? yMin : Math.floor(Math.min(...ys, 0) / 5) * 5;
    const Y1 = yMax != null ? yMax : Math.ceil(Math.max(...ys) / 5) * 5;
    const x = v => L + v / X1 * (w - L - R);
    const y = v => T + (1 - (v - Y0) / ((Y1 - Y0) || 1)) * (h - T - B);
    let s = "";
    for (let k = 0; k <= 4; k++) {
      const v = Y0 + (Y1 - Y0) * k / 4;
      s += `<line x1="${L}" x2="${w - R}" y1="${y(v)}" y2="${y(v)}" stroke="#e4e8ef"/><text x="${L - 6}" y="${y(v) + 3.5}" text-anchor="end" font-size="10" fill="#5d6675">${Math.round(v)}</text>`;
      const xv = X1 * k / 4;
      s += `<text x="${x(xv)}" y="${h - 18}" text-anchor="middle" font-size="10" fill="#5d6675">${Math.round(xv)}</text>`;
    }
    if (hline != null) s += `<line x1="${L}" x2="${w - R}" y1="${y(hline)}" y2="${y(hline)}" stroke="#8a93a2" stroke-dasharray="3 3"/>`;
    s += `<text x="${(L + w - R) / 2}" y="${h - 3}" text-anchor="middle" font-size="10.5" fill="#5d6675">${esc(xLabel)}</text>`;
    s += `<text transform="translate(10 ${(T + h - B) / 2}) rotate(-90)" text-anchor="middle" font-size="10.5" fill="#5d6675">${esc(yLabel)}</text>`;
    points.forEach(p => s += `<circle cx="${x(p.x).toFixed(1)}" cy="${y(p.y).toFixed(1)}" r="3" fill="${p.color || "#4a6fa5"}" fill-opacity=".55" ${p.href ? `data-href="${p.href}" style="cursor:pointer"` : ""} data-tip="${esc(p.tip || "")}"/>`);
    return `<svg class="chart" viewBox="0 0 ${w} ${h}" role="img">${s}</svg>`;
  }

  // groups: [{label, values:[...]}], series: [{name, color}]
  function columns(groups, series, { w = 420, h = 200, yMax, fmt = v => v } = {}) {
    const L = 32, R = 10, T = 14, B = 24;
    const max = yMax || niceMax(Math.max(...groups.flatMap(g => g.values.filter(v => v != null))));
    const gw = (w - L - R) / groups.length;
    const bw = Math.min(26, gw * 0.8 / series.length);
    const y = v => T + (1 - v / max) * (h - T - B);
    let s = "";
    for (let k = 0; k <= 4; k++) {
      const v = max * k / 4;
      s += `<line x1="${L}" x2="${w - R}" y1="${y(v)}" y2="${y(v)}" stroke="#e4e8ef"/><text x="${L - 6}" y="${y(v) + 3.5}" text-anchor="end" font-size="10" fill="#5d6675">${Math.round(v)}</text>`;
    }
    groups.forEach((g, gi) => {
      const cx = L + gw * (gi + 0.5);
      const start = cx - bw * series.length / 2;
      g.values.forEach((v, si) => {
        if (v == null) return;
        s += `<rect x="${start + si * bw + 1}" y="${y(v)}" width="${bw - 2}" height="${y(0) - y(v)}" rx="3" fill="${series[si].color}" data-tip="${esc(series[si].name)} · ${esc(g.label)}: ${esc(fmt(v))}"/>`;
      });
      s += `<text x="${cx}" y="${h - 6}" text-anchor="middle" font-size="10" fill="#5d6675">${esc(g.label)}</text>`;
    });
    return `<svg class="chart" viewBox="0 0 ${w} ${h}" role="img">${s}</svg>`;
  }

  window.Charts = { line, spark, bars, scatter, columns, niceMax, esc };
})();

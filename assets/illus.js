/* Original schematic drawings for ROI placement. Not anatomy to scale, not derived from any published figure. */
(function (root, f) { if (typeof module === 'object' && module.exports) module.exports = f(); else root.IronIllus = f(); })(typeof self !== 'undefined' ? self : this, function () {
  const G = '#4fd08a', B = '#ff7a6b';
  const t = (x, y, s, c = '#dfe7ea', a = 'middle', z = 13) => `<text x="${x}" y="${y}" fill="${c}" font-size="${z}" text-anchor="${a}">${s}</text>`;
  const wrap = (label, body) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 380" role="img" aria-label="${label}" font-family="Segoe UI,Arial,sans-serif"><rect width="480" height="380" fill="#0e1214"/>${body}</svg>`;
  const LIVER = 'M62 176C66 116 112 74 176 70C232 66 282 80 316 104C330 116 318 134 292 140C262 147 246 160 234 184C224 206 214 238 188 264C162 288 118 288 92 260C68 234 58 208 62 176Z';
  const liverBase = `<ellipse cx="240" cy="184" rx="216" ry="150" fill="#30383c"/><ellipse cx="240" cy="184" rx="200" ry="135" fill="#1a2023"/>
  <path d="${LIVER}" fill="#7d888d"/>
  <path d="M330 118C378 112 398 146 386 178C374 206 338 204 322 178C308 154 310 124 330 118Z" fill="#454f54"/><path d="M394 190C424 196 424 244 402 268C384 284 366 272 368 246C370 222 376 188 394 190Z" fill="#8f9a9f"/>
  <circle cx="240" cy="268" r="25" fill="#59646a"/><path d="M228 290h24l-6 34h-12z" fill="#59646a"/><circle cx="240" cy="272" r="8" fill="#1a2023"/>
  <circle cx="262" cy="230" r="12" fill="#dde5e8"/><ellipse cx="206" cy="222" rx="13" ry="10" fill="#dde5e8"/>
  <path d="M214 170C196 168 186 158 172 154M196 164C186 178 172 184 158 186M172 154C160 142 150 132 134 128M158 186C146 196 138 210 128 214" fill="none" stroke="#dde5e8" stroke-width="7" stroke-linecap="round"/>
  <circle cx="232" cy="106" r="11" fill="#c2cdd1"/>${t(350, 158, 'Stomach', '#b8c4c9', 'middle', 12)}${t(397, 236, 'Spleen', '#20282c', 'middle', 11)}${t(24, 28, 'R', '#dfe7ea', 'start', 15)}${t(456, 28, 'L', '#dfe7ea', 'end', 15)}`;
  const good = (x, y, rx, ry, n) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${G}" fill-opacity=".28" stroke="${G}" stroke-width="3"/>${t(x, y + 5, n, '#fff', 'middle', 14)}`;
  const bad = (x, y, rx, ry, n) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${B}" fill-opacity=".25" stroke="${B}" stroke-width="3" stroke-dasharray="6 4"/>${t(x, y + 5, n, '#fff', 'middle', 14)}`;
  const liverGood = wrap('Correct liver ROIs: three large regions in the right lobe, away from vessels and edges', liverBase + good(174, 103, 24, 17, 1) + good(98, 170, 21, 25, 2) + good(150, 242, 27, 20, 3) + t(240, 360, 'Three large ROIs in vessel-free right-lobe tissue', G, 'middle', 15));
  const liverBad = wrap('Incorrect liver ROIs: on a vessel, on the edge, on a lesion and in the left lobe', liverBase + bad(172, 158, 25, 15, 'A') + bad(66, 206, 20, 20, 'B') + bad(232, 106, 20, 16, 'C') + bad(296, 118, 20, 13, 'D') + t(240, 360, 'A vessel   B edge   C lesion   D left lobe near the heart', B, 'middle', 15));
  const cx = 268, cy = 186, pt = (r, a) => [cx + r * Math.cos(a * Math.PI / 180), cy + r * Math.sin(a * Math.PI / 180)].map(v => v.toFixed(1)).join(' ');
  const arc = (r1, r2, a, b) => `M${pt(r2, a)}A${r2} ${r2} 0 ${b - a > 180 ? 1 : 0} 1 ${pt(r2, b)}L${pt(r1, b)}A${r1} ${r1} 0 ${b - a > 180 ? 1 : 0} 0 ${pt(r1, a)}Z`;
  const heartBase = `<ellipse cx="240" cy="184" rx="216" ry="150" fill="#30383c"/><path d="M36 184C40 100 130 60 170 70C120 120 110 250 176 306C100 310 36 260 36 184ZM300 58C400 60 440 120 444 184C440 262 380 310 306 312C400 270 410 120 300 58Z" fill="#0c1012"/>
  <path d="M${pt(100, 246)}C150 62 92 128 96 190C100 250 160 300 ${pt(100, 114)}A100 100 0 0 1 ${pt(100, 246)}Z" fill="#68747a"/><path d="M${pt(100, 238)}C166 84 110 136 112 190C114 238 172 284 ${pt(100, 122)}A100 100 0 0 1 ${pt(100, 238)}Z" fill="#d6dfe2"/>
  <circle cx="${cx}" cy="${cy}" r="100" fill="#7d888d"/><circle cx="${cx}" cy="${cy}" r="60" fill="#d6dfe2"/><circle cx="302" cy="156" r="12" fill="#7d888d"/><circle cx="300" cy="216" r="12" fill="#7d888d"/>
  ${t(136, 190, 'RV', '#20282c', 'middle', 15)}${t(258, 192, 'LV blood', '#20282c', 'middle', 14)}${t(412, 180, 'Lung', '#8b989e', 'middle', 13)}`;
  const heartGood = wrap('Correct cardiac ROI: full-thickness mid-septum, clear of both blood pools', heartBase + `<path d="${arc(69, 91, 152, 208)}" fill="${G}" fill-opacity=".35" stroke="${G}" stroke-width="3" stroke-linejoin="round"/>` + t(240, 360, 'One ROI in the mid-septum, clear of both blood pools', G, 'middle', 15));
  const badArc = (a, b, c, d, n, r, an) => { const [x, y] = pt(r, an).split(' '); return `<path d="${arc(a, b, c, d)}" fill="${B}" fill-opacity=".3" stroke="${B}" stroke-width="3" stroke-dasharray="6 4"/>${t(x, +y + 5, n, '#fff', 'middle', 14)}`; };
  const heartBad = wrap('Incorrect cardiac ROIs: blood included, right ventricular insertion point, and lateral wall next to lung', heartBase + badArc(42, 82, 160, 196, 'A', 62, 178) + badArc(74, 112, 226, 252, 'B', 93, 239) + badArc(66, 106, -28, 28, 'C', 86, 0) + t(240, 360, 'A includes blood   B insertion point   C wall next to lung', B, 'middle', 15));
  return { liverGood, liverBad, heartGood, heartBad };
});

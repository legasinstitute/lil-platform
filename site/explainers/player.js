/* LIL explainer player. Draws one lesson's data (see content/_templates/EXPLAINERS.md) as a step-through scene. No dependencies. */
(function () {
  "use strict";
  var D, i = 0, timer = null, seen = {}, still = matchMedia("(prefers-reduced-motion: reduce)");
  var $ = function (s) { return document.querySelector(s); };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var list = function (x) { return x == null ? [] : Array.isArray(x) ? x : [x]; };
  var S = 'stroke="#1d1a16" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"', s2 = 'stroke="#1d1a16" stroke-width="2" stroke-linecap="round" fill="none"';
  function person(c, hair) {
    return '<path d="M-22 34 Q-24 2 0 0 Q24 2 22 34Z" fill="' + c + '" ' + S + '/><circle cy="-15" r="16" fill="#8a5a3c" ' + S + '/><path d="M-16 -18 Q-15 -34 0 -34 Q15 -34 16 -18 Q8 -26 0 -26 Q-8 -26 -16 -18Z" fill="' + hair + '" ' + S + '/><circle cx="-5" cy="-13" r="1.9" fill="#1d1a16"/><circle cx="5" cy="-13" r="1.9" fill="#1d1a16"/>';
  }
  function R(x, y, w, h, f, r) { return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + (r == null ? 5 : r) + '" fill="' + f + '" ' + S + '/>'; }
  function P(d, f) { return '<path d="' + d + '" fill="' + (f || "none") + '" ' + S + '/>'; }
  function C(x, y, r, f) { return '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="' + f + '" ' + S + '/>'; }
  var T = "#2bb3a8", K = "#ff7a5c", G = "#e9b949", N = "#5b6596", W = "#fffdf8", Y = "#cfd4d9";
  var lines = '<path d="M-12 -12H12M-12 -2H12M-12 8H4" ' + s2 + '/>';
  var ICON = {
    person: function () { return person(T, "#2a211c"); }, staff: function () { return person(G, "#2a211c"); }, attacker: function () { return person("#8a6fe0", "#241c3a") + '<path d="M-14 -14H14" ' + s2 + '/>'; },
    team: function () { return '<g transform="translate(-19 2) scale(.78)">' + person(G, "#2a211c") + '</g><g transform="translate(19 2) scale(.78)">' + person(K, "#2a211c") + '</g><g transform="translate(0 6) scale(.9)">' + person(T, "#2a211c") + "</g>"; },
    server: function () { return R(-22, -34, 44, 68, N, 7) + [-25, -5, 15].map(function (y) { return R(-15, y, 30, 12, "#7f89b8", 3) + '<circle cx="8" cy="' + (y + 6) + '" r="2.6" fill="#7be0a8"/>'; }).join(""); },
    pc: function () { return R(-32, -28, 64, 44, Y) + R(-26, -22, 52, 32, W, 2) + P("M-8 16L-11 30H11L8 16Z", Y); }, laptop: function () { return R(-27, -25, 54, 38, N) + R(-21, -19, 42, 26, W, 2) + P("M-36 13H36L30 26H-30Z", Y); },
    phone: function () { return R(-17, -34, 34, 66, N, 8) + R(-12, -26, 24, 46, W, 2) + '<circle cy="26" r="2.4" fill="#fffdf8"/>'; },
    router: function () { return '<path d="M-20 -8V-30M20 -8V-30" ' + s2 + '/>' + R(-34, -8, 68, 30, T, 7) + [-18, -4, 10].map(function (x) { return '<circle cx="' + x + '" cy="7" r="3" fill="#fbeec4" stroke="#1d1a16"/>'; }).join(""); },
    "switch": function () { return R(-36, -12, 72, 26, N) + [-27, -14, -1, 12].map(function (x) { return R(x, -4, 9, 10, W, 1); }).join(""); },
    cloud: function () { return P("M-26 18Q-42 16 -36 0Q-34 -12 -20 -10Q-14 -30 6 -25Q20 -22 21 -8Q38 -8 36 7Q35 18 24 18Z", W); }, globe: function () { return C(0, 0, 29, "#bfe6f0") + '<path d="M-29 0H29M0 -29V29M-22 -18Q0 -6 22 -18M-22 18Q0 6 22 18" ' + s2 + '/><ellipse rx="13" ry="29" ' + s2 + "/>"; },
    db: function () { return P("M-25 -20V20Q-25 31 0 31Q25 31 25 20V-20Z", T) + '<ellipse cy="-20" rx="25" ry="10" fill="#cdeee8" ' + S + '/><path d="M-25 -5Q-25 6 0 6Q25 6 25 -5M-25 9Q-25 19 0 19Q25 19 25 9" ' + s2 + "/>"; },
    doc: function () { return P("M-21 -33H10L22 -20V33H-21Z", W) + P("M10 -33V-20H22", Y) + lines; }, form: function () { return P("M-22 -32H22V32H-22Z", W) + R(-14, -22, 9, 9, T, 2) + R(-14, -6, 9, 9, T, 2) + R(-14, 10, 9, 9, W, 2) + '<path d="M2 -17H14M2 -1H14M2 15H14" ' + s2 + "/>"; },
    sheet: function () { return R(-30, -27, 60, 54, W, 3) + '<path d="M-30 -14H30M-30 0H30M-30 13H30M-10 -27V27M10 -27V27" ' + s2 + "/>" + R(-30, -27, 60, 13, T, 3); }, code: function () { return R(-31, -27, 62, 54, "#2d3252", 6) + '<path d="M-12 -9L-21 1L-12 11M12 -9L21 1L12 11M4 -13L-4 15" stroke="#fbeec4" stroke-width="3" fill="none" stroke-linecap="round"/>'; },
    folder: function () { return P("M-32 -20H-8L-2 -12H32V24H-32Z", G) + P("M-32 -4H32V24H-32Z", "#f3d27c"); }, lock: function () { return P("M-14 -6V-17Q-14 -32 0 -32Q14 -32 14 -17V-6") + R(-24, -8, 48, 38, G, 7) + '<circle cy="8" r="4.5" fill="#1d1a16"/><path d="M0 10V19" ' + s2 + "/>"; },
    key: function () { return C(-15, 0, 14, G) + C(-15, 0, 4.5, W) + P("M-1 -4H32V4H26V13H18V4H-1Z", G); }, mail: function () { return R(-33, -22, 66, 44, W) + P("M-33 -20L0 6L33 -20"); },
    shield: function () { return P("M0 -34L27 -23V0Q25 24 0 34Q-25 24 -27 0V-23Z", T) + '<path d="M-11 0L-3 9L13 -10" stroke="#fffdf8" stroke-width="5" fill="none" stroke-linecap="round"/>'; }, clock: function () { return C(0, 0, 29, W) + '<path d="M0 -17V0L12 8" stroke="#1d1a16" stroke-width="4" fill="none" stroke-linecap="round"/>'; },
    cpu: function () { return '<path d="M-14 -34V34M0 -34V34M14 -34V34M-34 -14H34M-34 0H34M-34 14H34" ' + s2 + "/>" + R(-25, -25, 50, 50, T) + R(-12, -12, 24, 24, W, 3); }, ram: function () { return R(-36, -16, 72, 30, "#7bc78f", 3) + [-28, -10, 8].map(function (x) { return R(x, -9, 14, 14, "#2d3252", 2); }).join("") + '<path d="M-26 14V21M-13 14V21M0 14V21M13 14V21M26 14V21" ' + s2 + "/>"; },
    disk: function () { return R(-27, -30, 54, 60, Y, 6) + C(0, -5, 18, W) + C(0, -5, 4, "#1d1a16") + '<path d="M16 20L4 -1" ' + s2 + "/>"; }, printer: function () { return R(-18, -31, 36, 22, W, 2) + R(-32, -12, 64, 28, N, 6) + R(-20, 6, 40, 24, W, 2); },
    camera: function () { return P("M-30 -20L18 -28L24 -2L-24 8Z", Y) + C(19, -15, 8, "#2d3252") + P("M-8 6V22H-26"); }, box: function () { return P("M0 -32L30 -17V18L0 33L-30 18V-17Z", "#d9a066") + P("M-30 -17L0 -2L30 -17M0 -2V33"); },
    truck: function () { return R(-36, -22, 44, 36, T, 4) + P("M8 -10H24L36 4V14H8Z", G) + C(-20, 17, 8, "#2d3252") + C(20, 17, 8, "#2d3252"); }, building: function () { return R(-25, -34, 50, 68, "#f3d27c", 3) + [-24, -7, 10].map(function (y) { return R(-16, y, 10, 10, W, 1) + R(6, y, 10, 10, W, 1); }).join(""); },
    chat: function () { return P("M-32 -26H32V12H-4L-18 28V12H-32Z", W) + '<path d="M-20 -13H20M-20 -1H8" ' + s2 + "/>"; }, chart: function () { return R(-31, -29, 62, 58, W, 4) + R(-21, 0, 11, 20, T, 1) + R(-5, -12, 11, 32, G, 1) + R(11, -21, 11, 41, K, 1); },
    gear: function () { var o = ""; for (var a = 0; a < 8; a++) o += '<rect x="-6" y="-33" width="12" height="13" rx="2" fill="' + Y + '" ' + S + ' transform="rotate(' + a * 45 + ')"/>'; return o + C(0, 0, 23, Y) + C(0, 0, 9, W); }, bug: function () { return '<path d="M-30 -14L-15 -5M-32 6H-16M-28 25L-14 14M30 -14L15 -5M32 6H16M28 25L14 14" ' + s2 + '/><ellipse cy="6" rx="18" ry="24" fill="' + K + '" ' + S + "/>" + C(0, -19, 10, "#2d3252") + '<path d="M0 -9V30" ' + s2 + "/>"; },
    money: function () { return R(-34, -20, 68, 40, "#7bc78f", 4) + C(0, 0, 12, W) + '<path d="M0 -6V6" ' + s2 + "/>"; }, flag: function () { return P("M-18 -32V32") + P("M-18 -30H26L15 -15L26 0H-18Z", K); }, search: function () { return C(-6, -6, 20, W) + '<path d="M9 9L28 28" stroke="#1d1a16" stroke-width="8" stroke-linecap="round"/>'; },
    bell: function () { return P("M-24 16Q-17 8 -17 -8Q-17 -30 0 -30Q17 -30 17 -8Q17 8 24 16Z", G) + C(0, 22, 6, K); }, book: function () { return P("M0 -20Q-16 -31 -34 -24V22Q-16 15 0 27Q16 15 34 22V-24Q16 -31 0 -20Z", W) + P("M0 -20V27"); }, check: function () { return C(0, 0, 28, T) + '<path d="M-13 1L-4 11L14 -10" stroke="#fffdf8" stroke-width="6" fill="none" stroke-linecap="round"/>'; },
    stop: function () { return C(0, 0, 28, K) + '<path d="M-10 -10L10 10M10 -10L-10 10" stroke="#fffdf8" stroke-width="6" stroke-linecap="round"/>'; }, question: function () { return P("M0 -34L34 0L0 34L-34 0Z", G) + '<text y="9" text-anchor="middle" font-size="27">?</text>'; }, window: function () { return R(-34, -28, 68, 56, W, 5) + R(-34, -28, 68, 14, T, 5) + '<path d="M-24 0H22M-24 12H6" ' + s2 + "/>"; },
    tag: function () { return P("M-32 -14H10L32 4L10 22H-32Z", G) + C(12, 4, 4, W); }, calendar: function () { return R(-28, -26, 56, 54, W, 5) + R(-28, -26, 56, 15, K, 5) + '<path d="M-16 0H16M-16 13H16" ' + s2 + "/>"; }, brain: function () { return P("M-4 -28Q-26 -32 -26 -12Q-38 2 -24 14Q-22 32 -4 27ZM4 -28Q26 -32 26 -12Q38 2 24 14Q22 32 4 27Z", K); }
  };
  function wrap(t, n) { var o = [""], w = String(t).split(" "); w.forEach(function (x) { var c = o[o.length - 1]; if (c && (c + " " + x).length > n) o.push(x); else o[o.length - 1] = c ? c + " " + x : x; }); return o; }
  function state(st, id) { return list(st.bad).indexOf(id) >= 0 ? "bad" : list(st.ok).indexOf(id) >= 0 ? "ok" : list(st.on).indexOf(id) >= 0 ? "on" : ""; }
  function layout(ids, w) {
    var narrow = w < 560, cols = Math.min(ids.length, narrow ? 2 : D.cols || (ids.length <= 5 ? ids.length : ids.length <= 8 ? 4 : 5)), VW = narrow ? 360 : 800, cw = VW / cols, rh = 168, pos = {}, rows = Math.ceil(ids.length / cols);
    ids.forEach(function (id, k) { var r = Math.floor(k / cols), c = k % cols, inRow = r === rows - 1 ? ids.length - r * cols : cols; pos[id] = [cw * (c + .5) + (cols - inRow) * cw / 2, 92 + r * rh]; });
    return { pos: pos, w: VW, h: rows * rh + 14, cw: cw };
  }
  function scene(st, w) {
    var ids = Object.keys(D.nodes), L = layout(ids, w), p = L.pos, h = "", any = list(st.on).concat(list(st.ok), list(st.bad)), go = list(st.go).length && !Array.isArray(st.go[0]) ? [st.go] : list(st.go), chars = Math.max(9, Math.floor((L.cw - 14) / 8.2));
    var pair = function (a, b) { return go.some(function (g) { return g[0] === a && g[1] === b || g[0] === b && g[1] === a; }); };
    var links = list(D.links).slice(); go.forEach(function (g) { if (!links.some(function (l) { return l[0] === g[0] && l[1] === g[1] || l[0] === g[1] && l[1] === g[0]; })) links.push(g); });
    var curve = function (a, b) { var A = p[a], B = p[b], same = A[1] === B[1], far = Math.abs(A[0] - B[0]) > L.cw * 1.2; return same && far ? "M" + A[0] + " " + A[1] + "Q" + (A[0] + B[0]) / 2 + " " + (A[1] - 96) + " " + B[0] + " " + B[1] : "M" + A[0] + " " + A[1] + "L" + B[0] + " " + B[1]; };
    links.forEach(function (l) { h += '<path class="link' + (pair(l[0], l[1]) ? " on" : "") + '" d="' + curve(l[0], l[1]) + '"/>'; });
    ids.forEach(function (id) {
      var n = D.nodes[id], sp = String(n).indexOf(" "), ic = String(n).slice(0, sp), lab = String(st.set && st.set[id] || String(n).slice(sp + 1)).replace(/"/g, ""), q = state(st, id), inGo = go.some(function (g) { return g[0] === id || g[1] === id; }), ln = wrap(lab, chars), bw = Math.min(L.cw - 6, Math.max.apply(null, ln.map(function (x) { return x.length; })) * 7.9 + 18), bh = ln.length * 16 + 9;
      h += '<g class="node ' + q + (any.length + go.length && !q && !inGo ? " off" : "") + '" data-n="' + esc(id) + '" tabindex="0" role="button" aria-label="' + esc(lab) + '" transform="translate(' + p[id][0] + " " + p[id][1] + ')"><g class="dim"><ellipse cy="37" rx="32" ry="7" fill="#1d1a16" opacity=".12"/>' + ICON[ic]() + '</g><rect class="lab" x="' + -bw / 2 + '" y="44" width="' + bw + '" height="' + bh + '" rx="8"/>' + ln.map(function (x, k) { return '<text x="0" y="' + (60 + k * 16) + '" text-anchor="middle" font-size="13">' + esc(x) + "</text>"; }).join("") + (q === "ok" || q === "bad" ? '<g transform="translate(29 -30) scale(.4)">' + ICON[q === "ok" ? "check" : "stop"]() + "</g>" : "") + "</g>";
    });
    Object.keys(st.say || {}).forEach(function (id) {
      var ln = wrap(st.say[id], Math.min(26, chars + 8)), bw = Math.max.apply(null, ln.map(function (x) { return x.length; })) * 7.6 + 18, bh = ln.length * 15 + 10, x = Math.max(4, Math.min(L.w - bw - 4, p[id][0] - bw / 2)), y = Math.max(2, p[id][1] - 44 - bh);
      h += '<g class="say"><path d="M' + (p[id][0] - 6) + " " + (y + bh - 2) + "L" + p[id][0] + " " + (y + bh + 8) + "L" + (p[id][0] + 6) + " " + (y + bh - 2) + '"/><rect x="' + x + '" y="' + y + '" width="' + bw + '" height="' + bh + '" rx="9"/>' + ln.map(function (t, k) { return '<text x="' + (x + 9) + '" y="' + (y + 17 + k * 15) + '" font-size="12.5">' + esc(t) + "</text>"; }).join("") + "</g>";
    });
    var put = [];
    go.forEach(function (g) {
      var t = String(g[2] || ""), bw = t.length * 7.7 + 16, A = p[g[0]], B = p[g[1]], bend = curve(g[0], g[1]).indexOf("Q") > 0, row = A[1] === B[1], mx = (A[0] + B[0]) / 2, my = (A[1] + B[1]) / 2, good = g[3] === "ok" ? " good" : "";
      var fx = bend ? mx : A[0], fy = bend ? A[1] - 96 : A[1], dx = B[0] - fx, dy = B[1] - fy, len = Math.sqrt(dx * dx + dy * dy) || 1, off = Math.abs(dy) > Math.abs(dx) && dy < 0 ? 78 : 42;
      if (len > off + 14) h += '<path class="tip' + good + '" d="M0 0L-13 -7V7Z" transform="translate(' + (B[0] - dx / len * off) + " " + (B[1] - dy / len * off) + ") rotate(" + Math.atan2(dy, dx) * 180 / Math.PI + ')"/>';
      if (!t) return;
      if (bend) my -= 48; else if (row && bw > Math.abs(A[0] - B[0]) - 92) my -= 58;
      mx = Math.max(bw / 2 + 4, Math.min(L.w - bw / 2 - 4, mx));
      for (var tries = 0; tries < 6 && put.some(function (q) { return Math.abs(q[0] - mx) < (q[2] + bw) / 2 + 4 && Math.abs(q[1] - my) < 28; }); tries++) my += my > 44 ? -29 : 87;
      my = Math.max(15, my); put.push([mx, my, bw]);
      h += '<g class="pkt' + good + '" transform="translate(' + mx + " " + my + ')">' + (still.matches ? "" : '<animateTransform attributeName="transform" type="translate" from="' + A[0] + " " + A[1] + '" to="' + mx + " " + my + '" dur=".9s" begin="0s" fill="freeze"/>') + '<rect x="' + -bw / 2 + '" y="-13" width="' + bw + '" height="26" rx="8"/><text text-anchor="middle" y="5" font-size="12.5">' + esc(t) + "</text></g>";
    });
    return '<svg class="scene" viewBox="0 0 ' + L.w + " " + L.h + '" role="group" aria-label="' + esc(st.t) + '">' + h + "</svg>";
  }
  function hit(ls, row, name) { return list(ls).some(function (m) { return typeof m === "number" ? m === row.n : m === name || m === name + "!" + row.n || row.s.indexOf(m) >= 0; }); }
  function doc(name, st) {
    var d = D.docs[name], rows = list(d.lines).map(function (s, k) { return { n: k + 1, s: String(s) }; }), any = list(st.on).concat(list(st.ok), list(st.bad)), c;
    var h = rows.map(function (r) { c = hit(st.bad, r, name) ? "bad" : hit(st.ok, r, name) ? "ok" : hit(st.on, r, name) ? "on" : ""; return '<li class="' + c + '">' + (esc(r.s) || "&nbsp;") + "</li>"; }).join("");
    return '<div class="panel ' + esc(d.look || "") + (d.mono ? " mono" : "") + '"><h4>' + esc(d.title) + '</h4><ol class="doc' + (/class="(on|ok|bad)"/.test(h) && any.length ? " marked" : "") + '">' + h + "</ol></div>";
  }
  function table(name, st) {
    var t = D.tables[name], cls = function (r, c) { var a = String.fromCharCode(65 + c) + r, q = ""; ["on", "ok", "bad"].forEach(function (k) { if (list(st[k]).some(function (m) { m = String(m).split("!"); if (m.length > 1 && m[0] !== name) return false; m = m[m.length - 1]; return m === a || m === String.fromCharCode(65 + c); })) q = k; }); return q; };
    var rowc = function (r) { var q = ""; ["on", "ok", "bad"].forEach(function (k) { if (list(st[k]).some(function (m) { m = String(m).split("!"); if (m.length > 1 && m[0] !== name) return false; return m[m.length - 1] === String(r); })) q = k; }); return q; };
    return '<div class="panel"><h4>' + esc(t.title) + '</h4><div class="scroll"><table><thead><tr>' + t.cols.map(function (c, k) { return "<th" + (cls(0, k) ? ' class="on"' : "") + ">" + esc(c) + "</th>"; }).join("") + "</tr></thead><tbody>" + t.rows.map(function (r, k) { return '<tr class="' + rowc(k + 1) + '">' + r.map(function (v, c) { return '<td class="' + (typeof v === "number" ? "n " : "") + cls(k + 1, c) + '">' + (v == null ? "" : esc(v)) + "</td>"; }).join("") + "</tr>"; }).join("") + "</tbody></table></div></div>";
  }
  function bars(b, st) { var ks = Object.keys(b), mx = Math.max.apply(null, ks.map(function (k) { return +b[k]; }).concat([D.max || 0])) || 1; return '<div class="panel"><h4>' + esc(st.bt || D.bt || "") + '</h4><div class="bars">' + ks.map(function (k) { var w = 72 * b[k] / mx; return '<div class="bar ' + state(st, k) + '"><span>' + esc(k) + '</span><span class="t"><i data-w="' + w + '"></i><b data-l="' + w + '">' + esc((D.unit0 || "") + (+b[k]).toLocaleString("en") + (D.unit || "")) + "</b></span></div>"; }).join("") + "</div></div>"; }
  function find(st, key) { for (var k = i; k >= 0; k--) if (D.steps[k][key] !== undefined) return D.steps[k][key]; return undefined; }
  function bars_for(st) { if (st.bars) return st.bars; var b = find(st, "bars"); return b && list(st.on).concat(list(st.ok), list(st.bad)).some(function (m) { return Object.prototype.hasOwnProperty.call(b, m); }) ? b : null; }
  function draw() {
    var st = D.steps[i], stage = $("#stage"), h = "", m = st.m, prev = i ? D.steps[i - 1].m || {} : {}, show = list(find(st, "show")), b = bars_for(st), stt = b ? D.steps.filter(function (x, k) { return k <= i && x.bars === b; })[0] : st;
    if (m) h += '<div class="tiles">' + Object.keys(m).map(function (k) { return '<div class="tile' + (i && prev[k] !== m[k] ? " new" : "") + '"><div class="k">' + esc(k) + '</div><div class="v">' + esc(m[k]) + "</div></div>"; }).join("") + "</div>";
    if (D.nodes) h += scene(st, stage.clientWidth || 800);
    if (!show.length) show = Object.keys(D.docs || {}).concat(Object.keys(D.tables || {}));
    if (show.length || b) h += '<div class="panels">' + show.map(function (n) { return D.docs && D.docs[n] ? doc(n, st) : table(n, st); }).join("") + (b ? bars(b, { on: st.on, ok: st.ok, bad: st.bad, bt: st.bt || stt.bt }) : "") + "</div>";
    stage.innerHTML = h;
    stage.querySelectorAll("[data-w]").forEach(function (e) { e.style.width = e.dataset.w + "%"; }); stage.querySelectorAll("[data-l]").forEach(function (e) { e.style.left = e.dataset.l + "%"; });
    stage.querySelectorAll(".node").forEach(function (e) {
      var f = function () { var id = e.dataset.n, k, n = D.steps.length; for (k = 1; k <= n; k++) { var s = D.steps[(i + k) % n]; if (list(s.on).concat(list(s.ok), list(s.bad)).indexOf(id) >= 0 || JSON.stringify(s.go || "").indexOf('"' + id + '"') >= 0) { stop(); go((i + k) % n); return; } } };
      e.addEventListener("click", f); e.addEventListener("keydown", function (v) { if (v.key === "Enter" || v.key === " ") { v.preventDefault(); f(); } });
    });
  }
  function render() {
    var st = D.steps[i], n = D.steps.length; seen[i] = 1; draw();
    $("#no").textContent = "Step " + (i + 1) + " of " + n; $("#t").textContent = st.t; $("#b").textContent = st.b; $("#back").disabled = i === 0; $("#next").disabled = i === n - 1;
    var frac = Object.keys(seen).length / n, li = document.querySelectorAll("#learn li"); li.forEach(function (e, k) { e.classList.toggle("on", frac >= (k + 1) / li.length - 1e-9); });
    document.querySelectorAll("#track button").forEach(function (e, k) { e.className = k === i ? "on" : seen[k] ? "seen" : ""; if (k === i) e.setAttribute("aria-current", "step"); else e.removeAttribute("aria-current"); });
  }
  function go(k) { if (k >= 0 && k < D.steps.length) { i = k; render(); } }
  function stop() { if (timer) { clearInterval(timer); timer = null; $("#play").textContent = "Play"; } }
  function quiz() {
    var box = $("#try"); if (!D.try || !D.try.length) { box.hidden = true; return; }
    var right = 0, done = 0, score = document.createElement("p"); score.setAttribute("aria-live", "polite");
    D.try.forEach(function (q) {
      var e = document.createElement("div"), p = document.createElement("p"), o = document.createElement("div"), f = document.createElement("p"), first = true, solved = false; e.className = "q"; o.className = "opts"; f.className = "fb"; f.setAttribute("aria-live", "polite"); p.textContent = q.q;
      q.a.forEach(function (a, k) { var b = document.createElement("button"); b.type = "button"; b.className = "opt"; b.textContent = a; b.addEventListener("click", function () { if (solved) return; if (k === q.c) { solved = true; done++; if (first) right++; b.classList.add("ok"); f.textContent = "Right. " + q.w; if (done === D.try.length) score.textContent = right + " of " + done + " right first time." + (right < done ? " Go back through the steps you missed." : ""); } else { first = false; b.classList.add("bad"); b.disabled = true; f.textContent = "Not that one. Look again and try another."; } }); o.appendChild(b); });
      e.append(p, o, f); box.appendChild(e);
    }); box.appendChild(score);
  }
  function start() {
    D = JSON.parse($("#data").textContent);
    $("#learn").innerHTML = D.learn.map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("");
    D.steps.forEach(function (s, k) { var li = document.createElement("li"), b = document.createElement("button"); b.type = "button"; b.textContent = k + 1; b.setAttribute("aria-label", "Step " + (k + 1) + ": " + s.t); b.title = s.t; b.addEventListener("click", function () { stop(); go(k); }); li.appendChild(b); $("#track").appendChild(li); });
    $("#next").addEventListener("click", function () { stop(); go(i + 1); }); $("#back").addEventListener("click", function () { stop(); go(i - 1); }); $("#again").addEventListener("click", function () { stop(); seen = {}; go(0); });
    $("#play").addEventListener("click", function () { if (timer) return stop(); if (i === D.steps.length - 1) go(0); this.textContent = "Pause"; timer = setInterval(function () { if (i >= D.steps.length - 1) stop(); else go(i + 1); }, 6000); });
    addEventListener("keydown", function (e) { if (e.altKey || e.ctrlKey || e.metaKey) return; if (e.key === "ArrowRight") { stop(); go(i + 1); } if (e.key === "ArrowLeft") { stop(); go(i - 1); } });
    var w = innerWidth; addEventListener("resize", function () { if (innerWidth !== w) { w = innerWidth; draw(); } });
    quiz(); render(); document.documentElement.dataset.ready = "1";
    var tell = function () { if (parent !== window) parent.postMessage({ lil: "height", h: Math.ceil(document.body.getBoundingClientRect().height) }, "*"); }; tell(); new ResizeObserver(tell).observe(document.body);
  }
  try { start(); } catch (e) { var m = $("#stage"); if (m) m.textContent = "This picture could not load. Read the text version below."; var t = $("#text"); if (t) t.open = true; document.documentElement.dataset.ready = "error"; if (window.console) console.error(e); }
  window.LIL_ICONS = Object.keys(ICON);
})();

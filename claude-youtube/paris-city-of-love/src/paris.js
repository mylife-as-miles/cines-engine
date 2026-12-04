// Paris Wasn't Always Romantic: the drawing kit. Everything is drawn from (t, seed): no clock, no Math.random.
// Three looks share every drawing; a look only changes palette and treatment.
(function (G) {
  const W = 1080, H = 1920;

  // seeded random
  function rng(seed) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, t) => a + (b - a) * t;
  const ease = t => (t = clamp(t), t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const easeOut = t => 1 - Math.pow(1 - clamp(t), 3);
  const easeBack = t => { t = clamp(t); const c = 1.7; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };

  const LOOKS = {
    // A: Belle Époque lithograph poster. Flat inks, a dark key line, cream paper, halftone.
    A: { name: 'Lithograph', paper: '#efe3c8', ink: '#1d1a2b', sky0: '#f3c77a', sky1: '#e48a5a', sky2: '#7c3b55',
      far: '#b0566a', mid: '#6d2e4c', near: '#2a1f35', win: '#ffd889', rouge: '#d23a3a', gold: '#e9a93b', teal: '#2f6f73',
      water0: '#3d5c74', water1: '#1d2c44', text: '#1d1a2b', textOn: '#efe3c8', accent: '#d23a3a', capFill: '#fff6e0', capLine: '#1d1a2b',
      line: 5, halftone: true, grain: 0.06, glow: 0, shadow: 0, font: '"Abril Fatface"', cap: '"Archivo Black"' },
    // B: Night ink. Near-black blues, sodium light, one rose neon; glow and film grain.
    B: { name: 'Night ink', paper: '#0b0d1a', ink: '#05060d', sky0: '#1b2146', sky1: '#10142e', sky2: '#070914',
      far: '#1a1f3d', mid: '#12152b', near: '#07080f', win: '#ffc46b', rouge: '#ff4f7b', gold: '#ffc46b', teal: '#3fb6b2',
      water0: '#121a36', water1: '#05070f', text: '#f6efe4', textOn: '#f6efe4', accent: '#ff4f7b', capFill: '#ffffff', capLine: '#05060d',
      line: 0, halftone: false, grain: 0.10, glow: 1, shadow: 0, font: '"Playfair Display"', cap: '"Anton"' },
    // C: Paper cut-out. Layered card in soft colours with drop shadows between layers.
    C: { name: 'Paper cut', paper: '#f4ebe1', ink: '#3a2e3f', sky0: '#bfe0e8', sky1: '#f6d3c6', sky2: '#f7b9a8',
      far: '#e7a1a1', mid: '#c46f7e', near: '#6c4a6e', win: '#fff1b8', rouge: '#e2574c', gold: '#f2b84b', teal: '#5aa6a0',
      water0: '#7fb7c9', water1: '#4f8aa4', text: '#3a2e3f', textOn: '#fff8ef', accent: '#e2574c', capFill: '#ffffff', capLine: '#3a2e3f',
      line: 0, halftone: false, grain: 0.035, glow: 0, shadow: 1, font: '"Archivo Black"', cap: '"Archivo Black"' },
  };

  // ---------- treatments ----------
  function layer(ctx, L, fn) { // draws one flat layer with the look's treatment
    ctx.save();
    if (L.shadow) { ctx.shadowColor = 'rgba(60,30,50,0.35)'; ctx.shadowBlur = 22; ctx.shadowOffsetY = 10; }
    fn();
    ctx.restore();
  }
  function stroke(ctx, L, w) { if (L.line) { ctx.lineWidth = w || L.line; ctx.strokeStyle = L.ink; ctx.lineJoin = 'round'; ctx.stroke(); } }

  function sky(ctx, L, t) {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, L.sky2); g.addColorStop(0.45, L.sky1); g.addColorStop(0.75, L.sky0); g.addColorStop(1, L.sky0);
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    if (L.glow) { // stars
      const r = rng(7);
      for (let i = 0; i < 140; i++) { const x = r() * W, y = r() * H * 0.6, a = 0.25 + 0.6 * r() * (0.7 + 0.3 * Math.sin(t * 2 + i));
        ctx.fillStyle = `rgba(255,240,220,${a})`; ctx.fillRect(x, y, 2, 2); }
    }
  }
  function moon(ctx, L, x, y, r) {
    ctx.save();
    if (L.glow) { const g = ctx.createRadialGradient(x, y, r * 0.5, x, y, r * 4); g.addColorStop(0, 'rgba(255,230,190,0.35)'); g.addColorStop(1, 'rgba(255,230,190,0)'); ctx.fillStyle = g; ctx.fillRect(x - r * 4, y - r * 4, r * 8, r * 8); }
    layer(ctx, L, () => { ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fillStyle = L.glow ? '#ffeccc' : L.paper; ctx.fill(); stroke(ctx, L); });
    ctx.restore();
  }

  // Haussmann rooftops: mansards, chimney pots, lit windows
  function rooftops(ctx, L, baseY, h, color, seed, opt = {}) {
    const r = rng(seed); let x = -40;
    layer(ctx, L, () => {
      ctx.beginPath(); ctx.moveTo(-50, H);
      const wins = [];
      while (x < W + 60) {
        const bw = 120 + r() * 160, bh = h * (0.6 + r() * 0.5), roof = bh * (0.18 + r() * 0.1);
        const top = baseY - bh;
        ctx.lineTo(x, baseY - bh + roof); ctx.lineTo(x + 18, top);
        // chimney pots on the roof
        const pots = 1 + Math.floor(r() * 3);
        for (let p = 0; p < pots; p++) { const px = x + 26 + (bw - 70) * (p + 0.5) / pots; ctx.lineTo(px, top); ctx.lineTo(px, top - 34 - r() * 20); ctx.lineTo(px + 22, top - 34 - r() * 20); ctx.lineTo(px + 22, top); }
        ctx.lineTo(x + bw - 18, top); ctx.lineTo(x + bw, top + roof);
        const rows = Math.floor((bh - roof) / 70);
        for (let ry = 0; ry < rows; ry++) for (let cx = x + 22; cx < x + bw - 30; cx += 38) if (r() < (opt.lit ?? 0.45)) wins.push([cx, top + roof + 22 + ry * 70, r()]);
        x += bw;
      }
      ctx.lineTo(W + 50, H); ctx.closePath(); ctx.fillStyle = color; ctx.fill(); stroke(ctx, L);
      for (const [wx, wy, k] of wins) {
        if (L.glow) { ctx.shadowColor = L.win; ctx.shadowBlur = 16; }
        ctx.fillStyle = L.win; ctx.globalAlpha = 0.55 + 0.45 * k; ctx.fillRect(wx, wy, 14, 26);
      }
      ctx.globalAlpha = 1;
    });
  }

  // The tower. progress 0..1 builds it from the ground up.
  function tower(ctx, L, cx, baseY, h, progress = 1, color) {
    const p = clamp(progress), topY = baseY - h * p, w = h * 0.44;
    const xAt = y => { const u = (baseY - y) / h; return w * 0.5 * Math.pow(1 - u, 1.75) + h * 0.011; };
    ctx.save();
    ctx.beginPath(); ctx.rect(0, topY - 4, W, baseY - topY + 10); ctx.clip();
    layer(ctx, L, () => {
      ctx.fillStyle = color || L.near;
      // legs + body outline
      ctx.beginPath(); ctx.moveTo(cx - xAt(baseY), baseY);
      for (let y = baseY; y >= baseY - h; y -= 8) ctx.lineTo(cx - xAt(y), y);
      ctx.lineTo(cx, baseY - h - h * 0.05);
      for (let y = baseY - h; y <= baseY; y += 8) ctx.lineTo(cx + xAt(y), y);
      // the arch between the legs
      const ay = baseY - h * 0.12, ar = xAt(baseY - h * 0.02) * 0.72;
      ctx.lineTo(cx + ar, baseY); ctx.quadraticCurveTo(cx, ay - h * 0.08, cx - ar, baseY); ctx.closePath();
      ctx.fill(); stroke(ctx, L);
      // platforms
      for (const u of [0.2, 0.42, 0.78]) { const y = baseY - h * u, x = xAt(y) * 1.35; ctx.fillRect(cx - x, y - h * 0.012, 2 * x, h * 0.024); }
      // lattice
      ctx.strokeStyle = L.glow ? 'rgba(255,196,107,0.35)' : (L.line ? L.paper : 'rgba(255,255,255,0.28)'); ctx.lineWidth = 2;
      for (let y = baseY - 6; y > baseY - h * 0.95; y -= h * 0.035) {
        const y2 = y - h * 0.035, a = xAt(y) * 0.8, b = xAt(y2) * 0.8;
        ctx.beginPath(); ctx.moveTo(cx - a, y); ctx.lineTo(cx + b, y2); ctx.moveTo(cx + a, y); ctx.lineTo(cx - b, y2); ctx.stroke();
      }
    });
    ctx.restore();
    // a crane on the unfinished top
    if (p < 0.98) {
      const y = topY, x = cx; ctx.save(); ctx.strokeStyle = L.line ? L.ink : (L.glow ? L.gold : L.near); ctx.lineWidth = 6;
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y - 110); ctx.lineTo(x + 170, y - 100); ctx.moveTo(x, y - 110); ctx.lineTo(x - 60, y - 96); ctx.moveTo(x + 150, y - 100); ctx.lineTo(x + 150, y - 30); ctx.stroke(); ctx.restore();
    }
    if (L.glow && p >= 0.98) { // sparkle lights
      const r = rng(11);
      for (let i = 0; i < 70; i++) { const u = r() * 0.95, y = baseY - h * u, x = cx + (r() * 2 - 1) * xAt(y) * 0.9; ctx.fillStyle = `rgba(255,220,150,${0.4 + 0.5 * r()})`; ctx.beginPath(); ctx.arc(x, y, 2.4, 0, 7); ctx.fill(); }
    }
  }

  function chimney(ctx, L, cx, baseY, h, t, color) {
    const w0 = h * 0.14, w1 = h * 0.08;
    layer(ctx, L, () => {
      ctx.beginPath(); ctx.moveTo(cx - w0 / 2, baseY); ctx.lineTo(cx - w1 / 2, baseY - h); ctx.lineTo(cx - w1 / 2 - 10, baseY - h - 16); ctx.lineTo(cx + w1 / 2 + 10, baseY - h - 16); ctx.lineTo(cx + w1 / 2, baseY - h); ctx.lineTo(cx + w0 / 2, baseY); ctx.closePath();
      ctx.fillStyle = color || L.near; ctx.fill(); stroke(ctx, L);
      ctx.strokeStyle = L.line ? L.paper : 'rgba(255,255,255,0.18)'; ctx.lineWidth = 3;
      for (let y = baseY - 40; y > baseY - h; y -= 46) { const k = (baseY - y) / h, w = lerp(w0, w1, k) / 2; ctx.beginPath(); ctx.moveTo(cx - w, y); ctx.lineTo(cx + w, y); ctx.stroke(); }
    });
    // smoke: seeded puffs drifting on t
    const r = rng(23);
    for (let i = 0; i < 16; i++) {
      const ph = (i / 16 + t * 0.12) % 1, x = cx + ph * 260 + Math.sin(ph * 6 + i) * 30, y = baseY - h - 30 - ph * 420, s = 40 + ph * 120;
      ctx.fillStyle = L.glow ? `rgba(160,170,200,${0.22 * (1 - ph)})` : (L.line ? `rgba(29,26,43,${0.5 * (1 - ph)})` : `rgba(108,74,110,${0.35 * (1 - ph)})`);
      ctx.beginPath(); ctx.arc(x, y, s * (0.8 + 0.3 * r()), 0, 7); ctx.fill();
    }
  }

  // The neon heart, with flicker on t
  function neonHeart(ctx, L, x, y, s, on = 1, color) {
    const c = color || L.rouge;
    const path = () => { ctx.beginPath(); ctx.moveTo(x, y + s * 0.35); ctx.bezierCurveTo(x - s * 1.1, y - s * 0.35, x - s * 0.45, y - s * 1.05, x, y - s * 0.45); ctx.bezierCurveTo(x + s * 0.45, y - s * 1.05, x + s * 1.1, y - s * 0.35, x, y + s * 0.35); ctx.closePath(); };
    ctx.save();
    if (L.glow || L.name === 'Paper cut') {
      ctx.lineWidth = 16; ctx.strokeStyle = c; ctx.globalAlpha = 0.25 + 0.75 * on;
      if (L.glow) { ctx.shadowColor = c; ctx.shadowBlur = 50 * on; }
      if (L.shadow) { ctx.shadowColor = 'rgba(60,30,50,0.35)'; ctx.shadowBlur = 18; ctx.shadowOffsetY = 8; }
      path(); ctx.stroke(); if (L.glow) { ctx.shadowBlur = 0; ctx.lineWidth = 5; ctx.strokeStyle = '#fff3f6'; path(); ctx.stroke(); }
    } else { path(); ctx.fillStyle = c; ctx.fill(); ctx.lineWidth = L.line; ctx.strokeStyle = L.ink; ctx.stroke(); }
    ctx.restore();
  }

  function priceTag(ctx, L, x, y, ang, text) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang);
    ctx.strokeStyle = L.line ? L.ink : L.text; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(0, -90); ctx.lineTo(0, 0); ctx.stroke();
    layer(ctx, L, () => {
      ctx.beginPath(); ctx.moveTo(-70, 20); ctx.lineTo(70, 20); ctx.lineTo(70, 150); ctx.lineTo(-70, 150); ctx.closePath(); ctx.moveTo(0, 20); ctx.lineTo(-70, 20); ctx.lineTo(0, -10); ctx.lineTo(70, 20);
      ctx.fillStyle = L.glow ? '#f6efe4' : L.paper; ctx.fill(); stroke(ctx, L, 4);
    });
    ctx.fillStyle = L.glow ? '#0b0d1a' : L.ink; ctx.font = `64px ${L.font}`; ctx.textAlign = 'center'; ctx.fillText(text, 0, 115);
    ctx.restore();
  }

  // Seine + Pont des Arts with lock-laden railings. load 0..1 fills the locks, sag bends the panel.
  function bridge(ctx, L, y, load, sag, t, broken = 0) {
    // water
    const g = ctx.createLinearGradient(0, y + 120, 0, H); g.addColorStop(0, L.water0); g.addColorStop(1, L.water1);
    ctx.fillStyle = g; ctx.fillRect(0, y + 120, W, H - y - 120);
    ctx.save(); ctx.globalAlpha = 0.35; ctx.strokeStyle = L.glow ? L.gold : L.paper; ctx.lineWidth = 3;
    for (let i = 0; i < 26; i++) { const yy = y + 170 + i * 30, ph = Math.sin(t * 1.3 + i); ctx.beginPath(); ctx.moveTo(80 + ph * 40 + (i % 3) * 200, yy); ctx.lineTo(260 + ph * 40 + (i % 3) * 200, yy); ctx.stroke(); }
    ctx.restore();
    // deck + arches
    layer(ctx, L, () => {
      ctx.fillStyle = L.near; ctx.beginPath(); ctx.rect(-20, y + 60, W + 40, 60); ctx.fill(); stroke(ctx, L);
      for (let i = -1; i < 4; i++) { const ax = 140 + i * 360; ctx.beginPath(); ctx.moveTo(ax - 170, y + 120); ctx.quadraticCurveTo(ax, y + 30, ax + 170, y + 120); ctx.lineWidth = 12; ctx.strokeStyle = L.near; ctx.stroke(); }
    });
    // railing panels with mesh, the middle one sags with the load
    const top = y - 260, r = rng(41);
    const panels = [[-20, 340], [340, 740], [740, 1100]];
    panels.forEach(([x0, x1], pi) => {
      const s = pi === 1 ? sag : sag * 0.25, fall = pi === 1 ? broken : 0;
      ctx.save();
      ctx.translate((x0 + x1) / 2, y + 60); ctx.rotate(fall * 0.5); ctx.translate(0, fall * 500); ctx.translate(-(x0 + x1) / 2, -(y + 60));
      const bend = xx => s * 60 * Math.sin(Math.PI * (xx - x0) / (x1 - x0));
      // frame
      ctx.strokeStyle = L.line ? L.ink : (L.glow ? '#4a4f72' : L.near); ctx.lineWidth = 10;
      ctx.beginPath(); ctx.moveTo(x0, top); for (let xx = x0; xx <= x1; xx += 20) ctx.lineTo(xx, top + bend(xx)); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x0, top); ctx.lineTo(x0, y + 60); ctx.moveTo(x1, top); ctx.lineTo(x1, y + 60); ctx.stroke();
      // mesh
      ctx.lineWidth = 2; ctx.strokeStyle = L.glow ? 'rgba(150,160,210,0.35)' : (L.line ? L.ink : 'rgba(80,60,90,0.45)');
      for (let xx = x0 + 20; xx < x1; xx += 34) { ctx.beginPath(); ctx.moveTo(xx, top + bend(xx)); ctx.lineTo(xx, y + 60); ctx.stroke(); }
      for (let yy = top + 30; yy < y + 60; yy += 34) { ctx.beginPath(); ctx.moveTo(x0, yy); for (let xx = x0; xx <= x1; xx += 20) ctx.lineTo(xx, yy + bend(xx) * (1 - (yy - top) / (y + 60 - top))); ctx.stroke(); }
      // locks
      const n = Math.floor(420 * load);
      const cols = [L.rouge, L.gold, L.teal, '#c9c2b8', '#8a5bd1', '#e88aa8', '#d97a2b'];
      for (let i = 0; i < n; i++) {
        const lx = x0 + 14 + r() * (x1 - x0 - 28), ly = top + 20 + r() * (y + 40 - top) + bend(lx) * (1 - r()), c = cols[Math.floor(r() * cols.length)], sz = 13 + r() * 9;
        ctx.save(); ctx.translate(lx, ly); ctx.rotate((r() - 0.5) * 0.8);
        ctx.strokeStyle = L.glow ? '#9aa0bf' : '#7b7480'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(0, -sz * 0.45, sz * 0.38, Math.PI, 0); ctx.stroke();
        ctx.fillStyle = c; ctx.fillRect(-sz / 2, -sz * 0.45, sz, sz * 0.85);
        if (L.line) { ctx.lineWidth = 2; ctx.strokeStyle = L.ink; ctx.strokeRect(-sz / 2, -sz * 0.45, sz, sz * 0.85); }
        if (L.glow) { ctx.fillStyle = 'rgba(255,255,255,0.35)'; ctx.fillRect(-sz / 2 + 2, -sz * 0.4, 3, sz * 0.7); }
        ctx.restore();
      }
      ctx.restore();
    });
  }

  function couple(ctx, L, x, y, s, color) { // two figures leaning into a kiss, silhouette
    layer(ctx, L, () => {
      ctx.fillStyle = color || L.near; ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
      // him (left): coat, head tilted
      ctx.beginPath(); ctx.moveTo(-150, 0); ctx.lineTo(-130, -330); ctx.quadraticCurveTo(-110, -400, -40, -410); ctx.lineTo(-20, -380); ctx.lineTo(-30, 0); ctx.closePath(); ctx.fill();
      ctx.beginPath(); ctx.ellipse(-40, -470, 46, 56, 0.35, 0, 7); ctx.fill();
      // her (right): dress, head tilted up
      ctx.beginPath(); ctx.moveTo(10, 0); ctx.lineTo(25, -300); ctx.quadraticCurveTo(40, -380, 90, -385); ctx.quadraticCurveTo(120, -330, 130, -250); ctx.lineTo(170, 0); ctx.closePath(); ctx.fill();
      ctx.beginPath(); ctx.ellipse(38, -455, 40, 50, -0.45, 0, 7); ctx.fill();
      // her arm round his neck
      ctx.lineWidth = 26; ctx.strokeStyle = ctx.fillStyle; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(70, -360); ctx.quadraticCurveTo(10, -430, -70, -420); ctx.stroke();
      ctx.restore();
    });
  }

  function stamp(ctx, L, x, y, text, ang, a = 1, color) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.globalAlpha = a;
    ctx.font = `120px ${L.cap}`; const w = ctx.measureText(text).width + 70;
    ctx.strokeStyle = color || L.accent; ctx.lineWidth = 12; ctx.strokeRect(-w / 2, -95, w, 150);
    ctx.fillStyle = color || L.accent; ctx.textAlign = 'center'; ctx.fillText(text, 0, 20);
    ctx.restore();
  }

  // big statement type, centred, wrapped to width
  function headline(ctx, L, lines, x, y, size, color, opt = {}) {
    ctx.save(); ctx.textAlign = 'center'; ctx.font = `${size}px ${opt.font || L.font}`;
    const widest = Math.max(...lines.map(l => ctx.measureText(l).width));
    if (widest > (opt.maxW || 900)) { size = Math.floor(size * (opt.maxW || 900) / widest); ctx.font = `${size}px ${opt.font || L.font}`; }
    lines.forEach((ln, i) => {
      const yy = y + i * size * (opt.lh || 1.02);
      if (L.glow) { ctx.shadowColor = opt.glowColor || 'rgba(255,79,123,0.6)'; ctx.shadowBlur = 30; }
      if (L.shadow) { ctx.shadowColor = 'rgba(60,30,50,0.35)'; ctx.shadowBlur = 14; ctx.shadowOffsetY = 8; }
      if (opt.outline) { ctx.lineWidth = opt.outline; ctx.strokeStyle = opt.outlineColor || L.ink; ctx.lineJoin = 'round'; ctx.strokeText(ln, x, yy); }
      ctx.fillStyle = (opt.colors && opt.colors[i]) || color || L.text; ctx.fillText(ln, x, yy);
    });
    ctx.restore();
  }

  // karaoke caption: words, index of the spoken word, at most 3 words a line
  function caption(ctx, L, words, active, y, size = 120) {
    ctx.save(); ctx.textAlign = 'left'; ctx.lineJoin = 'round';
    const rows = []; for (let i = 0; i < words.length; i += 3) rows.push(words.slice(i, i + 3).map((w, k) => [w, i + k]));
    ctx.font = `${size}px ${L.cap}`;
    const widest = Math.max(...rows.map(r => r.reduce((a, [w]) => a + ctx.measureText(w).width, 0) + size * 0.28 * (r.length - 1)));
    if (widest > 860) size = Math.floor(size * 860 / widest);
    ctx.font = `${size}px ${L.cap}`;
    rows.forEach((row, ri) => {
      const sp = size * 0.28, ws = row.map(([w]) => ctx.measureText(w).width), tw = ws.reduce((a, b) => a + b, 0) + sp * (row.length - 1);
      let x = 512 - tw / 2; const yy = y + ri * size * 1.08;
      row.forEach(([w, idx], k) => {
        ctx.lineWidth = size * 0.16; ctx.strokeStyle = L.capLine; ctx.strokeText(w, x, yy);
        ctx.fillStyle = idx === active ? L.accent === '#1d1a2b' ? L.gold : (L.name === 'Lithograph' ? L.gold : L.accent) : L.capFill; ctx.fillText(w, x, yy);
        x += ws[k] + sp;
      });
    });
    ctx.restore();
  }

  function finish(ctx, L, seed) { // halftone or grain over everything, then vignette
    if (L.halftone) { ctx.save(); ctx.globalAlpha = 0.07; ctx.fillStyle = L.ink; for (let y = 0; y < H; y += 9) for (let x = (y / 9) % 2 ? 4 : 0; x < W; x += 9) { ctx.beginPath(); ctx.arc(x, y, 1.6, 0, 7); ctx.fill(); } ctx.restore(); }
    const r = rng(seed * 97 + 13), n = 9000; ctx.save();
    for (let i = 0; i < n; i++) { const v = r() < 0.5 ? 0 : 255; ctx.fillStyle = `rgba(${v},${v},${v},${L.grain * r()})`; ctx.fillRect(r() * W, r() * H, 2, 2); }
    const g = ctx.createRadialGradient(W / 2, H * 0.46, H * 0.3, W / 2, H * 0.5, H * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, L.glow ? 'rgba(0,0,0,0.55)' : 'rgba(40,20,30,0.25)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore();
  }

  const FONTS = ['"Abril Fatface"', '"Archivo Black"', '"Anton"', '700 1em "Playfair Display"', 'italic 700 1em "Playfair Display"', '900 1em "Playfair Display"', '800 1em "Inter"'];
  const fontsReady = () => Promise.all(FONTS.map(f => document.fonts.load(f.includes('1em') ? f.replace('1em', '40px') : '40px ' + f))).then(() => document.fonts.ready);
  G.PARIS = { fontsReady, W, H, LOOKS, rng, clamp, lerp, ease, easeOut, easeBack, layer, stroke, sky, moon, rooftops, tower, chimney, neonHeart, priceTag, bridge, couple, stamp, headline, caption, finish };
})(window);

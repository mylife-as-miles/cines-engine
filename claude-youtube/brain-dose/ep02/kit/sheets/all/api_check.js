/*
 * kit/sheets/all/api_check.js: the proof of design/KIT_API.md. One file, two sides.
 *
 *   Run (from the ep02 folder, through the team lock):
 *     /tmp/claude-0/-home-user/8a62f68b-8b0e-5610-a72d-0c00b1ecdab5/scratchpad/chromium_turn.sh \
 *       node kit/sheets/all/api_check.js [result.json] [sheet.png] [--dump]
 *
 *   NODE side: reads design/KIT_API.md and turns its tables and ```js blocks into a spec; opens api_check.html in
 *   Chromium with that spec; prints pass / fail counts and every failure; exit code 1 when anything fails.
 *   PAGE side (api_check.html loads the act template's files, then this): calls every function, pose and hook the
 *   document lists with the document's option names and checks what comes back.
 *
 *   What the document is held to (KIT_API.md, its tables):
 *     | call | options | returns |      the call's implementation below (keyed by the first cell's code, exactly) runs;
 *                                       every name in options was passed; every name in returns exists and is a finite
 *                                       number, point or rect (or the :type given); [n] = an array of n; ? = may be null
 *     | pose | who | drawings | frames | total | loop | needs | returns |
 *                                       POPP._POSES and POPP.exposure agree; the pose is drawn at every drawing with the
 *                                       needs given; each returned name is there (@a-b = only in drawings a to b)
 *     | anchor | set px |                under a "### `K.<set>`" heading: K.<set>.at({}) (scale 1, x 0, y 0) has it, with
 *                                       those numbers (a bare number matches the next unnamed one; rounding is allowed)
 *     | expression | value |            the expression is evaluated (g, K, C, EP, TOK in scope) and equals the value
 *     ```js blocks                       each runs, on a scratch canvas, without throwing
 *     coverage                          every kit set, prop, graphic, hook, cast id, pose and EP export is exercised by a
 *                                       call row, a pose row or an expression row; every call here is in the document
 *     options                           every option name in the document is read somewhere in the kit sources
 *   --dump: no checks; window.RESULT.dump = the shape of every call's result (to write the document from).
 *   Reads only. Deterministic: no clock, no random number (the page). Not a sheet: it draws a summary card, nothing else.
 */
'use strict';

// ====================================================================================== shared (node and page)
// a returns / options spec: {a, b[4], c {d, e}, f:bool, g(), h?, i@2-3, j | k}  ->  {kind: 'obj', items: [...]}
function parseSpec(s) {
  s = String(s).replace(/\(([^()]+)\)/g, '');
  let i = 0;
  const ws = () => { while (i < s.length && /\s/.test(s[i])) i++; };
  function list() {
    const items = [];
    ws(); if (s[i] === '}') { i++; return items; }
    while (i < s.length) {
      ws(); const it = item(); if (it) items.push(it);
      ws(); if (s[i] === ',') { i++; continue; } if (s[i] === '}') { i++; break; }
      if (!it) i++;
    }
    return items;
  }
  function item() {
    const m = /^[A-Za-z_$][\w$.]*(\s*\|\s*[A-Za-z_$][\w$.]*)*/.exec(s.slice(i));
    if (!m) return null;
    i += m[0].length;
    const it = { names: m[0].split('|').map(x => x.trim()) };
    for (;;) {
      const r = s.slice(i);
      let m2;
      if ((m2 = /^\[(\d*)\]/.exec(r))) { it.arr = m2[1] === '' ? -1 : +m2[1]; i += m2[0].length; continue; }
      if (r.startsWith('()')) { it.type = 'fn'; i += 2; continue; }
      if (r[0] === '?') { it.opt = true; i++; continue; }
      if ((m2 = /^:(\w+)/.exec(r))) { it.type = m2[1]; i += m2[0].length; continue; }
      if ((m2 = /^@(\d+)(?:-(\d+))?/.exec(r))) { it.at = [+m2[1], m2[2] != null ? +m2[2] : +m2[1]]; i += m2[0].length; continue; }
      break;
    }
    ws(); if (s[i] === '{') { i++; it.sub = list(); }
    return it;
  }
  ws();
  if (s[i] === '{') { i++; return { kind: 'obj', items: list() }; }
  const m = /^\[(\d*)\]\s*/.exec(s.slice(i));
  if (m) { i += m[0].length; ws(); let sub = null; if (s[i] === '{') { i++; sub = list(); } return { kind: 'arr', n: m[1] === '' ? -1 : +m[1], sub }; }
  return { kind: 'type', type: s.trim() };
}

// ====================================================================================== NODE side
if (typeof window === 'undefined') {
  const path = require('path'), fs = require('fs');
  const ROOT = path.resolve(__dirname, '../../..');
  const args = process.argv.slice(2), dump = args.includes('--dump');
  const outJson = args.find(a => /\.json$/.test(a)), outPng = args.find(a => /\.png$/.test(a));
  const md = fs.readFileSync(path.join(ROOT, 'design/KIT_API.md'), 'utf8');

  const strip = c => c.replace(/`/g, '').trim();
  const spans = c => [...c.matchAll(/`([^`]+)`/g)].map(m => m[1]);
  function cells(L) {
    const s = L.trim().replace(/^\|/, '').replace(/\|\s*$/, ''), out = []; let cur = '';
    for (let k = 0; k < s.length; k++) {
      if (s[k] === '\\' && s[k + 1] === '|') { cur += '|'; k++; continue; }
      if (s[k] === '|') { out.push(cur.trim()); cur = ''; continue; }
      cur += s[k];
    }
    out.push(cur.trim()); return out;
  }
  function parseDoc(text) {
    const lines = text.split('\n'), doc = { calls: [], poses: [], anchors: [], values: [], code: [], spans: [] };
    let set = null, section = '', inCode = false, lang = '', buf = [], at0 = 0;
    for (let i = 0; i < lines.length; i++) {
      const L = lines[i], fence = /^```(\w*)/.exec(L);
      if (fence) {
        if (!inCode) { inCode = true; lang = fence[1]; buf = []; at0 = i + 2; }
        else { inCode = false; if (lang === 'js') doc.code.push({ line: at0, section, code: buf.join('\n') }); }
        continue;
      }
      if (inCode) { buf.push(L); continue; }
      const h = /^(#+)\s+(.*)$/.exec(L);
      if (h) { section = strip(h[2]); const m = /`K\.(\w+)`/.exec(h[2]); if (h[1].length >= 3) set = m ? m[1] : null; else set = null; continue; }
      doc.spans.push(...spans(L));
      if (/^\|/.test(L) && i + 1 < lines.length && /^\|\s*:?-{3,}/.test(lines[i + 1])) {
        const head = cells(L).map(c => strip(c).toLowerCase()), col = n => head.indexOf(n);
        let j = i + 2;
        for (; j < lines.length && /^\|/.test(lines[j]); j++) {
          const row = cells(lines[j]), line = j + 1; doc.spans.push(...spans(lines[j]));
          const first = spans(row[0])[0];
          if (head[0] === 'call' && col('returns') >= 0) {
            const opt = col('options') >= 0 ? spans(row[col('options')]).find(x => /^\{/.test(x.trim())) : null;
            const ret = spans(row[col('returns')])[0];
            doc.calls.push({ line, key: first, options: opt || null, returns: ret || null });
          } else if (head[0] === 'pose') {
            const c = n => row[col(n)] || '';
            doc.poses.push({ line, name: first, who: strip(c('who')), drawings: +strip(c('drawings')), frames: (strip(c('frames')).match(/\d+/g) || []).map(Number),
              total: +strip(c('total')), loop: /loop/.test(c('loop')) ? true : /hold/.test(c('loop')) ? false : null,
              needs: spans(c('needs')), returns: spans(c('returns')).find(x => /^\{/.test(x.trim())) || null });
          } else if (head[0] === 'anchor' && set) {
            doc.anchors.push({ line, set, path: first || strip(row[0]), value: strip(row[1] || '') });
          } else if (head[0] === 'expression') {
            doc.values.push({ line, expr: first, value: strip(row[1] || '') });
          }
        }
        i = j - 1;
      }
    }
    return doc;
  }
  // every option the document names must be read somewhere in the kit sources (a typo guard)
  function optionLint(doc) {
    const src = ['kit/ep02_kit.js', 'kit/nora.js', 'kit/family.js', 'kit/sets.js', 'kit/machine.js', 'kit/research.js', 'src/ep02_common.js',
      '../../pop-test/kit/pop_people.js', '../../pop-test/kit/pop_world.js'].map(f => fs.readFileSync(path.join(ROOT, f), 'utf8')).join('\n');
    const out = [];
    for (const c of doc.calls) {
      if (!c.options) continue;
      for (const it of parseSpec(c.options).items || []) for (const n of it.names) {
        const re = new RegExp('\\b(?:o|opts|O|oo|op|base|options|e|spec)\\.' + n + '\\b|[{,]\\s*' + n + '\\s*[,}=]|\\b' + n + '\\s*:|[\'"]' + n + '[\'"]');
        out.push({ line: c.line, key: c.key, option: n, ok: re.test(src) });
      }
    }
    return out;
  }

  const doc = parseDoc(md), lint = optionLint(doc);
  (async () => {
    const { chromium } = require('playwright');
    const browser = await chromium.launch();
    const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
    const errs = [];
    page.on('pageerror', e => errs.push('pageerror: ' + e.message));
    page.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
    await page.addInitScript(a => { window.DOC = a.doc; window.MODE = a.mode; window.LINT = a.lint; }, { doc, mode: dump ? 'dump' : 'check', lint });
    await page.goto('file://' + path.resolve(__dirname, 'api_check.html'));
    try { await page.waitForFunction(() => window.API_DONE === true, null, { timeout: 180000 }); } catch (e) { errs.push('API_DONE not set within 180 s'); }
    const R = await page.evaluate(() => window.RESULT || null);
    if (outPng) await page.screenshot({ path: outPng });
    await browser.close();
    const res = Object.assign({ pageErrors: errs }, R || {});
    if (outJson) fs.writeFileSync(outJson, JSON.stringify(res, null, 1));
    if (dump) { console.log('dump: ' + Object.keys((R && R.dump) || {}).length + ' calls' + (errs.length ? '\n' + errs.join('\n') : '')); return; }
    const C = (R && R.counts) || {};
    console.log('KIT_API.md check: ' + JSON.stringify(C));
    for (const f of (R && R.fails) || []) console.log('FAIL ' + (f.line ? 'line ' + f.line + ' ' : '') + f.kind + ' ' + f.what + ': ' + f.why);
    for (const e of errs) console.log('PAGE ' + e);
    process.exitCode = (C.fail || 0) + errs.length > 0 ? 1 : 0;
  })();
}

// ====================================================================================== PAGE side
if (typeof window !== 'undefined') (function () {
  const K = POPW.ep02, C = POPP.ep02, TOK = K.TOK, W = 1920, H = 1080;
  POPW.setPalette('editorial');
  const sc = document.createElement('canvas'); sc.width = W; sc.height = H;
  const g = sc.getContext('2d');
  const fresh = () => { if (g.reset) g.reset(); else g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H); return g; };
  const RES = window.RESULT = { counts: { pass: 0, fail: 0 }, fails: [], byKind: {} };
  const tally = (kind, ok, what, why, line) => {
    const b = RES.byKind[kind] || (RES.byKind[kind] = { pass: 0, fail: 0 });
    if (ok) { RES.counts.pass++; b.pass++; } else { RES.counts.fail++; b.fail++; RES.fails.push({ kind, what, why, line }); }
  };

  // ---------------------------------------------------------------- what the document's refs mean
  const at = name => K[name].at({});
  const pick = (o, p) => String(p).split('.').reduce((v, k) => (v == null ? v : v[k]), o);
  const BED = () => at('bedroom').anchors;
  const bedsideMachine = () => { const b = BED().bedside; return K.machine(fresh(), b.x, b.y, 1.15, { facing: -1, arm: 'offer', to: { x: 1216, y: 500 }, t: 0.5 }); };
  const msgPhone = () => K.bedroom.at({ phone: 'pillow', phoneOpts: { screen: 'message' } }).anchors.phone;
  const handPt = () => { const a = at('familyKitchen').anchors.handIn; return { x: a.x + (a.to.x - a.x) * 0.7, y: a.y + (a.to.y - a.y) * 0.7 }; };
  const REFS = { machine: bedsideMachine, msg: msgPhone, hand: handPt };
  function resolveRef(s) {
    const [head, ...rest] = s.split('.');
    if (REFS[head]) return rest.length ? pick(REFS[head](), rest.join('.')) : REFS[head]();
    if (K.sets.indexOf(head) >= 0) return pick(at(head).anchors, rest.join('.'));
    throw new Error('unknown ref ' + s);
  }
  function parseVal(s) {
    s = s.trim();
    if (/^-?\d+(\.\d+)?$/.test(s)) return +s;
    if (/^'.*'$/.test(s) || /^".*"$/.test(s)) return s.slice(1, -1);
    if (s === 'true' || s === 'false') return s === 'true';
    if (s === 'null') return null;
    if (/^\{/.test(s)) return JSON.parse(s.replace(/'/g, '"').replace(/([{,]\s*)([A-Za-z_]\w*)\s*:/g, '$1"$2":'));
    return resolveRef(s);
  }
  const needsOf = list => { const o = {}; for (const n of list || []) { const m = /^\s*(\w+)\s*:\s*(.+)$/.exec(n); if (m) o[m[1]] = parseVal(m[2]); } return o; };

  // ---------------------------------------------------------------- a returned value against a spec item
  function geo(v) {
    let n = 0, bad = 0;
    (function walk(x, d) {
      if (typeof x === 'number') { if (isFinite(x)) n++; else bad++; return; }
      if (!x || typeof x !== 'object' || d > 3) return;
      for (const k of Object.keys(x)) walk(x[k], d + 1);
    })(v, 0);
    return n > 0 && bad === 0;
  }
  function typeOk(v, type) {
    switch (type) {
      case 'bool': return typeof v === 'boolean';
      case 'str': return typeof v === 'string';
      case 'fn': return typeof v === 'function';
      case 'num': return typeof v === 'number' && isFinite(v);
      case 'any': return v !== undefined;
      case 'obj': return !!v && typeof v === 'object';
      case 'arr': return Array.isArray(v);
      case 'none': return v === undefined;
      default: return geo(v);
    }
  }
  function checkItems(v, items, where, line, d) {
    for (const it of items) {
      if (it.at && d != null && (d < it.at[0] || d > it.at[1])) continue;
      for (const name of it.names) {
        const x = v == null ? undefined : pick(v, name), w = where + '.' + name;
        if (x == null) { tally('return', !!it.opt, w, 'missing (' + (x === null ? 'null' : 'undefined') + ')', line); continue; }
        if (it.arr != null) {
          const ok = Array.isArray(x) && (it.arr < 0 || x.length === it.arr);
          tally('return', ok, w, ok ? '' : 'not an array of ' + it.arr + ' (' + (Array.isArray(x) ? x.length : typeof x) + ')', line);
          if (ok) x.forEach((e, k) => { if (it.sub) checkItems(e, it.sub, w + '[' + k + ']', line, d); else tally('return', e != null && typeOk(e, it.type), w + '[' + k + ']', 'not ' + (it.type || 'finite'), line); });
          continue;
        }
        if (it.sub) { const ok = typeof x === 'object'; tally('return', ok, w, 'not an object', line); if (ok) checkItems(x, it.sub, w, line, d); continue; }
        const ok = typeOk(x, it.type); tally('return', ok, w, ok ? '' : 'is ' + (typeof x === 'object' ? JSON.stringify(x).slice(0, 80) : String(x)) + ', not ' + (it.type || 'a finite number, point or rect'), line);
      }
    }
  }
  function checkSpec(v, spec, where, line, d) {
    const sp = parseSpec(spec);
    if (sp.kind === 'obj') { const ok = v != null && typeof v === 'object'; tally('return', ok, where, 'not an object', line); if (ok) checkItems(v, sp.items, where, line, d); }
    else if (sp.kind === 'arr') {
      const ok = Array.isArray(v) && (sp.n < 0 || v.length === sp.n); tally('return', ok, where, 'not an array of ' + sp.n, line);
      if (ok && sp.sub) v.forEach((e, k) => checkItems(e, sp.sub, where + '[' + k + ']', line, d));
    } else tally('return', typeOk(v, sp.type), where, 'not ' + sp.type, line);
  }
  // a documented value against the real one: {1, 2, name 3, sub {4, 5}}, numbers, 'strings', #hex, [lists]
  function splitTop(s) { const out = []; let dep = 0, cur = ''; for (const ch of s) { if ('{['.includes(ch)) dep++; if ('}]'.includes(ch)) dep--; if (ch === ',' && dep === 0) { out.push(cur.trim()); cur = ''; } else cur += ch; } if (cur.trim()) out.push(cur.trim()); return out; }
  const tolOf = s => { const m = /\.(\d+)/.exec(s); return 0.5 * Math.pow(10, -(m ? m[1].length : 0)) + 1e-9; };
  function same(actual, text) {
    text = String(text).trim();
    if (/^-?\d+(\.\d+)?$/.test(text)) return typeof actual === 'number' && Math.abs(actual - +text) <= tolOf(text) ? '' : 'is ' + actual;
    if (/^#[0-9a-f]{6}$/i.test(text)) return typeof actual === 'string' && actual.toUpperCase() === text.toUpperCase() ? '' : 'is ' + actual;
    if (/^'.*'$/.test(text)) return actual === text.slice(1, -1) ? '' : 'is ' + JSON.stringify(actual);
    if (text === 'true' || text === 'false' || text === 'null') return String(actual) === text ? '' : 'is ' + actual;
    if (/^\[.*\]$/.test(text)) {
      const parts = splitTop(text.slice(1, -1)); if (!Array.isArray(actual)) return 'not an array';
      if (parts.length !== actual.length) return 'has ' + actual.length + ' items, not ' + parts.length;
      for (let k = 0; k < parts.length; k++) { const e = same(actual[k], parts[k]); if (e) return '[' + k + '] ' + e; }
      return '';
    }
    if (/^\{.*\}$/.test(text)) {
      if (!actual || typeof actual !== 'object') return 'not an object (' + actual + ')';
      const named = new Set(), bare = [];
      for (const p of splitTop(text.slice(1, -1))) {
        const m = /^([A-Za-z_]\w*)\s+(.+)$/.exec(p);
        if (m) { named.add(m[1]); const e = same(actual[m[1]], m[2]); if (e) return m[1] + ' ' + e; }
        else bare.push(...(p.match(/-?\d+(\.\d+)?/g) || []));
      }
      const keys = Object.keys(actual).filter(k => typeof actual[k] === 'number' && !named.has(k));
      for (let k = 0; k < bare.length; k++) { if (k >= keys.length) return 'has no number #' + (k + 1); const e = same(actual[keys[k]], bare[k]); if (e) return keys[k] + ' ' + e; }
      return '';
    }
    return 'cannot read the value "' + text + '"';
  }
  // measuring helpers for the document's expression rows: the smallest type a call draws, in page px (font px x the
  // transform's scale), and how many strings it draws (words below 22 px become ruled bars, so they stop counting)
  const TL = { on: false, list: [] };
  for (const fn of ['fillText', 'strokeText']) {
    const f0 = CanvasRenderingContext2D.prototype[fn];
    CanvasRenderingContext2D.prototype[fn] = function (s, x, y, mw) {
      if (TL.on) { const m = this.getTransform(), k = Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)), p = /(\d+(?:\.\d+)?)px/.exec(this.font); TL.list.push({ s: String(s), px: p ? parseFloat(p[1]) * k : 0 }); }
      return mw === undefined ? f0.call(this, s, x, y) : f0.call(this, s, x, y, mw);
    };
  }
  const textsOf = fn => { TL.list = []; TL.on = true; try { fn(fresh()); } finally { TL.on = false; } return TL.list.filter(t => t.s.trim()); };
  const minText = fn => { const l = textsOf(fn); return l.length ? Math.round(Math.min(...l.map(t => t.px)) * 100) / 100 : null; };
  const textCount = fn => textsOf(fn).length;
  const texts = fn => textsOf(fn).map(t => t.s + ' ' + Math.round(t.px * 10) / 10).join(' | ');
  const evalExpr = code => new Function('g', 'K', 'C', 'EP', 'TOK', 'POPW', 'POPP', 'BDR', 'minText', 'textCount', 'texts', 'return (' + code + ');')(fresh(), K, C, EP, TOK, POPW, POPP, BDR, minText, textCount, texts);

  // ---------------------------------------------------------------- the calls (keys = the document's first cells)
  const V = { x: 960, y: 540 };
  const phoneCb = (gg, A) => K.phone(gg, A.x, A.y, A.s, { rot: A.rot });
  const CALLS = {
    // ---- section 1: EP
    'EP.W(line, word, nth)': () => ({ res: EP.W('N09b', 'most', 1) }),
    'EP.LINE(id)': () => ({ res: EP.LINE('N09b') }),
    'EP.row(n)': () => ({ res: EP.row(9) }),
    'EP.say(ref, phrase, nth)': () => ({ res: EP.say(9, 'twenty-two people', 1) }),
    'EP.hold(id)': () => ({ res: EP.hold('N13') }),
    'EP.mid(a, b)': () => ({ res: EP.mid(10, 11) }),
    'EP.cutAfter(id)': () => ({ res: EP.cutAfter('N07b') }),
    'EP.take()': () => ({ res: EP.take() }),
    'EP.acts(VO)': () => ({ res: EP.acts(window.VO) }),
    'EP.act(n)': () => ({ res: EP.act(3) }),
    'EP.inAct(n, t)': () => ({ res: EP.inAct(1, 10) }),
    'EP.expo(pose)': () => ({ res: EP.expo('e2_n28_chair_tap') }),
    'EP.frameOfDrawing(pose, d)': () => ({ res: EP.frameOfDrawing('e2_n28_chair_tap', 2) }),
    'EP.poseLen(pose)': () => ({ res: EP.poseLen('e2_n28_chair_tap') }),
    'EP.slipOf(pose, t0)': () => ({ res: EP.slipOf('e2_n28_chair_tap', 0) }),
    'EP.probe(who, opts)': () => ({ res: EP.probe('nora28', { x: 960, y: 930, scale: 0.93, pose: 'e2_n28_stand' }) }),
    'EP.HOLD(t0, pose, drawing, mod)': () => ({ res: EP.HOLD(1, 'e2_n28_chair_drop', 3) }),
    'EP.PLAY(t0, pose, modOf)': () => ({ res: EP.PLAY(1, 'e2_n28_chair_drop') }),
    'EP.perform(entries, base)': () => ({ res: EP.perform([EP.PLAY(1, 'e2_n28_chair_drop'), EP.HOLD(3, 'e2_n28_chair_low', 0)], { seat: BED().chair }) }),
    'EP.perform(entries, base)(t)': () => ({ res: EP.perform([EP.PLAY(1, 'e2_n28_chair_drop'), EP.HOLD(3, 'e2_n28_chair_low', 0)], { seat: BED().chair })(1.5) }),
    'EP.frameIn(px, py, z)': () => ({ res: EP.frameIn(1010, 640, 1.7) }),
    'EP.camAt(t, keys, o)': () => { const o = { ones: false }; return { res: EP.camAt(2.1, [{ t: 1, px: 960, py: 540, z: 1 }, { t: 3, px: 1010, py: 640, z: 1.7, ease: 'smooth' }], o), opts: [o] }; },
    'EP.cueSheet({act})': () => { const o = { act: 1 }; return { res: EP.cueSheet(o), opts: [o] }; },
    'EP.cueSheet({act}).export()': () => { const S = EP.cueSheet({ act: 1 }); S.cut('A', EP.act(1).t0, 'test'); S.cue('x', EP.act(1).t0 + 1, 'sync', 'test'); return { res: S.export() }; },
    'EP.onesClock(sheet)': () => ({ res: EP.onesClock(EP.cueSheet({ act: 1 }).export()) }),
    'EP.boot({modes, cues, board, init})': () => ({ res: BOOTED.g, opts: [BOOTED.o] }),
    'EP.standin(g, name, x, y, w, h)': () => ({ res: EP.standin(fresh(), 'api check', 10, 10, 40, 40) }),
    'EP.standinsUsed()': () => ({ res: EP.standinsUsed() }),
    'K.col(c, dflt, where)': () => ({ res: K.col('plum', 'ink', 'api') }),
    'K.tone(c, dflt, where)': () => ({ res: K.tone('#c98b62', 'ink', 'api') }),
    'K.has(name)': () => ({ res: K.has('bedroom') }),
    'K.banned(hex)': () => ({ res: K.banned('#F8CC00') }),
    'K.guard(value, where)': () => ({ res: K.guard({ a: TOK.ink }, 'api') }),

    // ---- section 2: the cast
    "C.figure(g, 'nora28', o)": () => {
      const o1 = { x: 960, y: 930, scale: 0.93, facing: 1, pose: 'e2_n28_stand', t: 0.5, offset: 1, look: 0.2, mod: null, lw: 2.6, sing: 'rest', expr: 'calm', eyes: 'ahead', mouth: 'rest', blink: false, view: null, eyePair: null };
      const res = C.figure(fresh(), 'nora28', o1);
      const o2 = { seat: BED().chair, pose: 'e2_n28_chair_tap', drawing: 1, phone: phoneCb, phoneOpts: { screen: 'recorder', state: 'stopped' }, thumbTo: 'del', phoneScale: 1, phoneRot: 0 };
      C.figure(fresh(), 'nora28', o2);
      const m = bedsideMachine(), o3 = { seat: BED().chair, pose: 'e2_n28_chair_ticket', drawing: 2, aimF: m.ticketFree, ticketRot: m.ticket.rot, ticketOpts: { seal: 0 }, ticketScale: 1, ticket: (gg, A) => K.ticket(gg, A.x, A.y, A.s, { rot: A.rot }) };
      C.figure(fresh(), 'nora28', o3);
      const o4 = { x: 1340, y: 950, scale: 0.93, wear: 'day', pose: 'e2_n28_camera_take', drawing: 2, aimF: handPt(), camera: (gg, A, oo) => K.camera(gg, A, oo), cameraOpts: { look: 'paper' }, cameraScale: 1 };
      C.figure(fresh(), 'nora28', o4);
      return { res, opts: [o1, o2, o3, o4] };
    },
    "C.figure(g, 'nora12', o)": () => { const o = { x: 960, y: 900, scale: 0.93, pose: 'e2_n12_stand', t: 0.2, sing: 2 }; return { res: C.figure(fresh(), 'nora12', o), opts: [o] }; },
    "C.figure(g, 'nora10', o)": () => { const o = { x: 960, y: 900, scale: 0.93, pose: 'e2_n10_stand', t: 0.2 }; return { res: C.figure(fresh(), 'nora10', o), opts: [o] }; },
    "C.figure(g, 'ellie', o)": () => {
      const o = { x: 1215, y: 930, scale: 0.93, facing: -1, pose: 'e2_ellie_sway', t: 1, offset: 0, expr: 'calm', mod: null, lw: 2.6, baby: 'cry', babyT: 0.4, babyDrawing: 1, tap: 0.3, tapGap: 0.32, phone: true, tired: true, mark: 'line' };
      return { res: C.figure(fresh(), 'ellie', o), opts: [o] };
    },
    "C.figure(g, 'baby', o)": () => { const o = { x: 960, y: 540, scale: 2, state: 'settle', t: 0.5, drawing: 2, rot: 10, facing: 1, mark: 'line' }; return { res: C.figure(fresh(), 'baby', o), opts: [o] }; },
    "C.figure(g, 'ellie6', o)": () => { const o = { x: 960, y: 900, scale: 0.93, pose: 'e2_kid_stand', t: 0.3 }; return { res: C.figure(fresh(), 'ellie6', o), opts: [o] }; },
    "C.figure(g, 'boy', o)": () => { const o = { x: 960, y: 900, scale: 0.93, pose: 'e2_kid_stand', t: 0.3 }; return { res: C.figure(fresh(), 'boy', o), opts: [o] }; },
    'C.noraFace(g, o)': () => { const o = { age: 28, x: 960, y: 600, scale: 1, sing: 5, expr: 'calm', look: 0.2, eyes: 'down', blink: false, t: 0.3, facing: 1, lw: 4.9, pose: 'e2_n_bust' }; return { res: C.noraFace(fresh(), o), opts: [o] }; },
    "C.noraFace(g, {age: 12, at: 'button'})": () => { const o = { age: 12, at: 'button', x: 960, y: 540, buttonR: 130, drawing: 0 }; return { res: C.noraFace(fresh(), o), opts: [o] }; },
    'C.noraHand(g, o)': () => {
      const ph = { x: 960, y: 540, scale: 10, rot: 0 }, an = K.phone(fresh(), ph.x, ph.y, ph.scale, { screen: 'recorder', state: 'stopped' });
      const o1 = Object.assign({ layer: 'back', thumb: an.del, press: 0, hover: 20, shake: 0, t: 0.1, hold: true, hand: 'right', tips: 'edge', lw: 6 }, ph);
      const res = C.noraHand(g, o1); K.phone(g, ph.x, ph.y, ph.scale, { screen: 'recorder', state: 'stopped' }); C.noraHand(g, Object.assign({}, o1, { layer: 'front' }));
      const o2 = { x: 960, y: 540, w: 500, h: 1000, drawing: 1, layer: 'all', shake: 4, hold: false, tips: 'over' };
      C.noraHand(fresh(), o2);
      return { res, opts: [o1, o2] };
    },
    'C.noraBunk(g, o)': () => { const a = at('bunkRoom').anchors; const o = { x: a.top.head.x, y: a.top.head.y, scale: 0.93, facing: 1, drawing: 0, t: 0, offset: 0, blanket: 'plumPale', pillow: 'line', lw: 2.6 }; return { res: C.noraBunk(fresh(), o), opts: [o] }; },
    'C.noraSing(t, song)': () => ({ res: C.noraSing(1.0, EP.SONG) }),
    'C.classKid(g, i, o)': () => {
      const d = at('classroom').anchors.boy;
      const o1 = { desk: d, look: 1, laugh: 0, front: false, part: 'body', facing: -1, t: 0.4, offset: 2, expr: 'calm', mod: null, lw: 2.6 };
      const res = C.classKid(fresh(), 3, o1);
      const o2 = { x: 900, y: 900, scale: 0.93, stand: true, pose: 'e2_kid_stand', drawing: 1 };
      C.classKid(fresh(), 4, o2);
      const o3 = { x: 700, y: 900, scale: 0.93, desk: true, seat: null, table: null, laugh: 1, t: 0.5, part: 'arms' };
      C.classKid(fresh(), 'boy', o3);
      return { res, opts: [o1, o2, o3] };
    },
    'C.classSitter(o)': () => { const o = { look: 1, laugh: 0, t: 0.2, each: (d, id) => id === 'boy' ? { laugh: 1, t: 0.2 } : null }; return { res: C.classSitter(o), opts: [o] }; },
    "C.ellieBunk(g, {room, pose: 'rest'})": () => { const o = { room: at('bunkRoom').anchors, pose: 'rest', t: 0.2, scale: 0.93, expr: 'calm', mod: null, lw: 2.6, offset: 0 }; return { res: C.ellieBunk(fresh(), o), opts: [o] }; },
    "C.ellieBunk(g, {room, pose: 'reach'})": () => { const o = { room: at('bunkRoom').anchors, pose: 'reach', drawing: 0 }; return { res: C.ellieBunk(fresh(), o), opts: [o] }; },
    'C.ellieBunk(g, {room, knock})': () => {
      const o = { room: at('bunkRoom').anchors, knock: 0.25, knockGap: 0.25 };
      const a = at('bunkRoom').anchors, o2 = { x: 760, headX: undefined, y: a.bottom.y, facing: 1, slatY: a.slatLine.y, heelX: a.heel.x, slatX: a.hand.x, pose: 'knock', drawing: 2, bed: true };
      C.ellieBunk(fresh(), o2);
      return { res: C.ellieBunk(fresh(), o), opts: [o, o2] };
    },
    'C.gapSmile(g, o)': () => { const o = { x: 960, y: 540, w: 400, open: 0.6, gap: 0.24, face: true, skin: '#c98b62', lw: 3 }; return { res: C.gapSmile(fresh(), o), opts: [o] }; },
    'C.gapSmile(g, {gapTo})': () => { const o = { gapTo: { x: 950, y: 500, w: 40, h: 90 }, open: 0.5 }; return { res: C.gapSmile(fresh(), o), opts: [o] }; },
    "C.crowd(g, {kind: 'choir'})": () => { const o = { kind: 'choir', x: 660, y: 300, w: 600, h: 360, rows: [6, 7, 6], gap: [1, 3], t: 0.4, sing: true, sway: true, lw: 2 }; return { res: C.crowd(fresh(), o), opts: [o] }; },
    "C.crowd(g, {kind: 'family'})": () => {
      const grp = at('familyKitchen').anchors.group;
      const o = Object.assign({ kind: 'family', variant: 1, t: 0.4, sing: true, sway: true, arms: true, ellie: true, table: false, cake: K.cake, candles: 4, lw: 2.6 }, grp);
      const o2 = { kind: 'family', x: 409, y: 350, w: 783, h: 567, floor: 917, tableY: 716, table: true, cake: true };
      C.crowd(fresh(), o2);
      return { res: C.crowd(fresh(), o), opts: [o, o2] };
    },
    'C.babyHand(g, o)': () => { const o = { x: 960, y: 540, s: 300, curl: 0.5, finger: true, fingerSkin: '#c98b62', sleeve: 'burnt', rot: 0, flip: false, arm: 1.6, skin: '#c98b62', lw: 3 }; const o2 = { x: 960, y: 540, s: 300, drawing: 4 }; C.babyHand(fresh(), o2); return { res: C.babyHand(fresh(), o), opts: [o, o2] }; },
    'C.slatHand(g, o)': () => { const o = { x: 960, y: 540, s: 300, slip: 0.3, slat: true, age: 'six', sleeve: 'burnt', rot: 0, flip: false, arm: 1.6, skin: '#c98b62', lw: 3 }; const o2 = { x: 960, y: 540, s: 300, drawing: 7 }; C.slatHand(fresh(), o2); return { res: C.slatHand(fresh(), o), opts: [o, o2] }; },
    'C.headHand(g, o)': () => { const o = { x: 960, y: 600, s: 300, p: 1, head: true, sleeve: 'burnt', rot: 0, flip: false, arm: 1.6, skin: '#c98b62', babySkin: '#c98b62', lw: 3 }; const o2 = { x: 960, y: 600, s: 300, drawing: 3 }; C.headHand(fresh(), o2); return { res: C.headHand(fresh(), o), opts: [o, o2] }; },
    'C.cameraHand(g, o)': () => { const p = handPt(), o = { x: p.x, y: p.y, s: 65, from: 'left', camera: K.camera, sleeve: 'nightDeep', arm: 3, skin: '#c98b62', lw: 2.75 }; return { res: C.cameraHand(fresh(), o), opts: [o] }; },
    'C.twoTaps(t, gap)': () => ({ res: C.twoTaps(0.25, 0.32) }),
    'C.familyLook(set)': () => ({ res: C.familyLook() }),

    // ---- section 3: the sets
    'K.bedroom(g, o)': () => {
      const o1 = { x: 0, y: 0, scale: 1, lw: 2.75, t: 0.5, seed: 3, wobble: 1, fill: true, clip: true, draw: true, desks: 3, retract: 0, bus: 0.5, busFloor: true, fan: true, phone: 'stand', phoneOpts: { screen: 'recorder', state: 'stopped' }, rug: true };
      const res = K.bedroom(fresh(), o1);
      const o2 = { desks: true, retract: 0.4, sitter: C.classSitter({ look: 1 }), phone: false, fan: false, rug: false };
      K.bedroom(fresh(), o2);
      const o3 = { phone: 'pillow', phoneFn: (gg, A) => K.phone(gg, A.x, A.y, A.s, { rot: A.rot }) };
      K.bedroom(fresh(), o3);
      return { res, opts: [o1, o2, o3] };
    },
    'K.bedroom.at(o)': () => { const o = { phone: 'pillow', phoneOpts: { screen: 'message' } }; return { res: K.bedroom.at(o), opts: [o] }; },
    'K.classroom(g, o)': () => { const o = { desks: 14, sitter: C.classSitter({ look: 1 }), t: 0.2 }; const o2 = { desks: true }; const r2 = K.classroom(fresh(), o2); r2.front(); return { res: K.classroom(fresh(), o), opts: [o, o2] }; },
    'K.ellieKitchen(g, o)': () => { const o = { t: 0.2 }; return { res: K.ellieKitchen(fresh(), o), opts: [o] }; },
    'K.bunkRoom(g, o)': () => { const o = { t: 0.2 }; return { res: K.bunkRoom(fresh(), o), opts: [o] }; },
    'K.familyKitchen(g, o)': () => { const o = { variant: 2, t: 0.2 }; const R = K.familyKitchen(fresh(), o); R.front(); return { res: R, opts: [o] }; },
    'K.machineSpace(g, o)': () => { const o = { niche: true, t: 0.2 }; const o2 = { niche: false }; K.machineSpace(fresh(), o2); const R = K.machineSpace(fresh(), o); R.front(); return { res: R, opts: [o, o2] }; },
    'K.desk(g, x, y, s, o)': () => { const o = { part: 'all', chair: true, facing: 1, lw: 2.75, seed: 2, wobble: 1 }; return { res: K.desk(fresh(), 306, 930, 1, o), opts: [o] }; },
    'K.setGuides(g, res, o)': () => { const R = K.bedroom(fresh(), {}); const o = { labels: true, band: true, safe: true, size: 22, colour: 'line' }; return { res: K.setGuides(g, R, o), opts: [o] }; },
    'K.fanTick(t, on)': () => ({ res: K.fanTick(0.75, true) }),

    // ---- section 4: the machine, its pieces, the phone
    'K.machine(g, x, y, s, o)': () => {
      const o = { turn: 0, facing: 1, arm: 'rest', u: 1, from: 'rest', print: 0.5, feed: 0.5, feedLen: 70, feedWave: q => Math.sin(q * 9), gear: true, casing: 0, tension: 0.2, posture: 0, button: { colour: 'cream', press: 0 }, stamp: 0, shuffle: 0, dir: 1, squeak: 0, squeakAt: 'elbow', lean: 0, squash: 0, lw: 2.75, ink: 'ink', line: 'line', t: 0.5 };
      const o2 = { yaw: 30, hold: true, grip: 0.5, ticket: { seal: 1 }, enamel: 'forest', enamelShade: 'forestDeep', dark: 'ink' };
      K.machine(fresh(), 960, 770, 5, o2);
      return { res: K.machine(fresh(), 960, 770, 5, o), opts: [o, o2] };
    },
    "K.machine(g, x, y, s, {arm: 'offer', to})": () => { const b = BED().bedside, o = { facing: -1, arm: 'offer', to: { x: 1216, y: 500 }, t: 0.5 }; return { res: K.machine(fresh(), b.x, b.y, 1.15, o), opts: [o] }; },
    "K.machine(g, x, y, s, {arm: 'offer', to, hold: false})": () => { const b = BED().bedside, o = { facing: -1, arm: 'offer', to: { x: 1216, y: 500 }, hold: false, grip: 1, t: 0.5 }; return { res: K.machine(fresh(), b.x, b.y, 1.15, o), opts: [o] }; },
    'K.machine(g, x, y, s, {turn: 2, hatch: 1})': () => { const o = { turn: 2, hatch: 1, button: { colour: 'cream', press: 0.5 } }; return { res: K.machine(fresh(), 960, 770, 5, o), opts: [o] }; },
    'K.machine(g, x, y, s, {turn: -0.55})': () => { const o = { turn: -0.55, gear: 3, casing: 1 }; return { res: K.machine(fresh(), 960, 770, 5, o), opts: [o] }; },
    'K.machine(g, x, y, s, {stamp})': () => { const o = { stamp: 0.6, print: 1 }; return { res: K.machine(fresh(), 960, 770, 5, o), opts: [o] }; },
    'K.machine.walk(u, n, stride)': () => ({ res: K.machine.walk(0.5, 4, 1) }),
    'K.ticket(g, x, y, s, o)': () => { const o = { text: 'RELIEF', admit: true, ticks: true, edge: 'NEGATIVE REINFORCEMENT', edgeU: 1, seal: 1, price: 1, flip: 0, rot: 0.1, mask: (gg, a) => {}, colour: 'ticket', print: 'forest', ink: 'ink', lw: 2.75, bandColour: 'forest' }; return { res: K.ticket(fresh(), 960, 540, 1, o), opts: [o] }; },
    'K.ticket(g, x, y, s, {flip: 1, photo})': () => { const o = { flip: 1, photo: (gg, r) => K.photoFrame(gg, r, { photo: (g2, q) => C.crowd(g2, q) }) }; return { res: K.ticket(fresh(), 960, 540, 1, o), opts: [o] }; },
    'K.ticketBars(g, o)': () => { const o = { xs: [1240, 1380, 1520], top: -40, floorY: 930, w: 64, u: 1, text: 'RELIEF', feet: true, wobble: 0, colour: 'ticket', print: 'forest', ink: 'ink', lw: 2.75 }; const o2 = { xs: [1240, 1380], floorAt: (x, i) => [900, 950][i], us: [1, 0.5] }; K.ticketBars(fresh(), o2); return { res: K.ticketBars(fresh(), o), opts: [o, o2] }; },
    'K.gear(g, x, y, r, o)': () => { const o = { teeth: 12, a: 0.2, step: 3, depth: 0.2, holes: 5, colour: 'ochre', shade: 'ochreDeep', ink: 'ink', lw: 2.75 }; return { res: K.gear(fresh(), 960, 540, 100, o), opts: [o] }; },
    "K.phone(g, x, y, s, {screen: 'recorder'})": () => { const o = { rot: 0, t: 0.3, screen: 'recorder', state: 'recording', u: 0.6, trace: (q, i) => 0.5, pulse: 0.3, press: 'del', dot: true, lw: 3, body: 'ink', rim: 'soft', paper: 'paper', ink: 'ink' }; return { res: K.phone(fresh(), 960, 540, 10, o), opts: [o] }; },
    "K.phone(g, x, y, s, {state: 'stopped', play: true})": () => { const o = { screen: 'recorder', state: 'stopped', play: true }; return { res: K.phone(fresh(), 960, 540, 10, o), opts: [o] }; },
    "K.phone(g, x, y, s, {state: 'playing', head})": () => { const o = { screen: 'recorder', state: 'playing', head: 0.45 }; return { res: K.phone(fresh(), 960, 540, 10, o), opts: [o] }; },
    "K.phone(g, x, y, s, {screen: 'message'})": () => { const o = { screen: 'message', dot: 1, dotBlink: true, t: 0.4, text: true, voice: true, playing: true, u: 0.5, voiceTrace: (q, i) => 0.5, transcript: 1, reply: 'empty', compose: 'recording', press: 'send' }; return { res: K.phone(fresh(), 960, 540, 10, o), opts: [o] }; },
    "K.phone(g, x, y, s, {screen: 'draft'})": () => { const o = { screen: 'draft', lines: 4, typed: 0.6, cursor: true, close: 0, press: 'send' }; return { res: K.phone(fresh(), 960, 540, 10, o), opts: [o] }; },
    "K.phone(g, x, y, s, {screen: 'off'})": () => { const o = { screen: 'off' }; return { res: K.phone(fresh(), 960, 540, 1, o), opts: [o] }; },
    'K.phoneStand(g, x, y, s, o)': () => { const o = { layer: 'all', lean: 0, phone: 0.9, colour: 'soft', shade: 'ink', ink: 'ink', lw: 2.75 }; return { res: K.phoneStand(fresh(), 1150, 646, 1, o), opts: [o] }; },
    'K.recLight(g, x, y, r, o)': () => { const o = { on: true, blink: true, t: 0.2, ring: 0.5, socket: true, off: false, offColour: 'soft' }; return { res: K.recLight(fresh(), 960, 540, 60, o), opts: [o] }; },
    'K.wavePaper(g, x, y, s, o)': () => { const o = { at: null, w: 1900, scroll: 0, drawn: 1, bus: 0.5, busS: 1, fan: 0.5, fanA: 0.3, rot: 0, t: 0.3, colour: 'paper', trace: 'ink', traceW: 4, ink: 'ink', lw: 2.75 }; return { res: K.wavePaper(fresh(), 10, 540, 1, o), opts: [o] }; },
    'K.tape(g, o)': () => { const o = { path: [{ x: 200, y: 300 }, { x: 900, y: 500 }, { x: 1500, y: 400 }], u: 0.7, w: 18, r: 78, side: 1, spool: { x: 150, y: 220 }, empties: 0, a: 0, colour: 'soft', reel: 'slate', ink: 'ink', lw: 2.75 }; return { res: K.tape(fresh(), o), opts: [o] }; },
    'K.sixNotes(g, x, y, s, o)': () => { const o = { u: 5, w: 560, stepH: 30, pad: 40, markH: 20, stamp: 0.5, seal: 0.5, cut: 0.5, show: 1, fill: true, ink: 'line', hollow: 'forest', dotColour: 'line', dotR: 12, dot: true, sealColour: 'ochre', lw: 2.75 }; return { res: K.sixNotes(fresh(), 600, 600, 1, o), opts: [o] }; },
    'K.sixNotes.uAt(sec)': () => ({ res: K.sixNotes.uAt(2.5) }),
    'K.wavePaper.level(X, fanU)': () => ({ res: K.wavePaper.level(560, 0) }),

    // ---- section 5: research
    'K.sourceCard(g, which, x, y, o)': () => { const o = { t: 3, scale: 1, reveal: [0.5, 1, 1.5, 2, null], pulse: 1.05, mark: true, bar: 'forest', fill: 'line', ink: 'ink' }; return { res: K.sourceCard(fresh(), 'A', 96, 54, o), opts: [o] }; },
    'K.karaoke(g, x, y, s, o)': () => { const o = { t: 0.3, screen: 'idle', rot: 0, lw: 2.75, ink: 'ink' }; K.karaoke(fresh(), 960, 770, 1.25, { screen: 'score' }); return { res: K.karaoke(fresh(), 960, 770, 1.25, o), opts: [o] }; },
    'K.studyD(g, box, {t: 20})': () => { const o = { t: 20, cues: { excited: 6 }, title: true, note: true, beats: { none: [16] }, barColour: 'forest', edge: true, drift: false, bg: 'cream', ink: 'ink', lw: 2.75, source: true, sourcePulse: 1, cardScale: 1 }; return { res: K.studyD(fresh(), null, o), opts: [o] }; },
    'K.studyD(g, box, {t: 26})': () => { const o = { t: 26, marks: true }; return { res: K.studyD(fresh(), null, o), opts: [o] }; },
    'K.studyD(g, box, {from, t})': () => { const kk = K.karaoke(fresh(), 960, 770, 1.25, { screen: 'score' }); const o = { from: kk.screen, t: 0.17 }; const o2 = { open: 0.5 }; K.studyD(fresh(), null, o2); return { res: K.studyD(fresh(), { x: 0, y: 0, w: 1920, h: 1080 }, o), opts: [o, o2] }; },
    'K.anxietyCard(g, x, y, s, o)': () => { const o = { t: 4, cues: { card: 0 }, marks: true, card: true, scale: true, bg: 'cream', ink: 'ink', lw: 2.75 }; return { res: K.anxietyCard(fresh(), 960, 540, 1, o), opts: [o] }; },
    'K.studyBSquare(g, box, o)': () => { const o = { t: 9.6, cues: {}, colour: 'burnt', dark: false, bg: 'cream', buttonColour: 'forest', buttonShade: 'forestDeep', fingerColour: 'forest' }; return { res: K.studyBSquare(fresh(), null, o), opts: [o] }; },
    'K.studyBScreens(g, box, o)': () => { const o = { t: 3, loose: 1, colour: 'burnt', buttonColour: 'forest', buttonShade: 'forestDeep' }; return { res: K.studyBScreens(fresh(), null, o), opts: [o] }; },
    'K.studyB(g, box, {t: 12})': () => { const o = { t: 12, shocks: ['plum', 'burnt'], follow: 'burnt', cardBig: 1.3 }; return { res: K.studyB(fresh(), null, o), opts: [o] }; },
    'K.studyB(g, box, {t: 24})': () => { const o = { t: 24 }; return { res: K.studyB(fresh(), null, o), opts: [o] }; },
    'K.studyB(g, box, {t: 36})': () => { const o = { t: 36 }; return { res: K.studyB(fresh(), null, o), opts: [o] }; },
    'K.studyB(g, box, {t: 40, target})': () => { const del = K.phone(fresh(), 1400, 560, 10, { screen: 'recorder', state: 'stopped' }).del; const o = { t: 40, target: del, targetR: 12, clear: 0.5 }; const o2 = { t: 30, fold: 0.5, target: del }; K.studyB(fresh(), null, o2); return { res: K.studyB(fresh(), null, o), opts: [o, o2] }; },
    'K.labSquare(g, x, y, size, o)': () => { const o = { colour: 'burnt', ink: 'ink', lw: 2.75, k: 1.1, lit: 1, ghost: 'soft', rays: 1, alpha: 1 }; return { res: K.labSquare(fresh(), 960, 540, 200, o), opts: [o] }; },
    'K.shockMark(g, x, y, s, o)': () => { const o = { k: 1, rot: 0.1, alpha: 1, ghost: false, ghostInk: 'soft', ink: 'ink', lw: 2.75, weight: 2.1 }; return { res: K.shockMark(fresh(), 960, 540, 1, o), opts: [o] }; },
    'K.labButton(g, x, y, s, o)': () => { const o = { press: 0.5, ghost: false, ghostInk: 'soft', alpha: 1, colour: 'forest', shade: 'forestDeep', rot: 0, lw: 2.75, ink: 'ink' }; return { res: K.labButton(fresh(), 960, 800, 1.45, o), opts: [o] }; },
    'K.labFinger(g, x, y, s, o)': () => { const o = { rot: 0.3, alpha: 1, halo: 'cream', colour: 'forest', lw: 2.75 }; return { res: K.labFinger(fresh(), 960, 540, 1, o), opts: [o] }; },
    'K.labScreen(g, x, y, w, h, o)': () => { const o = { turn: 0.8, cable: 'loose', wob: 1, square: 'burnt', squareSize: 120, lit: 1, k: 1, rays: 0, standTo: 800, bezel: 'ink', screen: 'paper', ink: 'ink', lw: 2.75 }; return { res: K.labScreen(fresh(), 960, 505, 520, 360, o), opts: [o] }; },
    'K.thoughtBubble(g, x, y, w, h, o)': () => { const o = { to: { x: 700, y: 700 }, k: 1, lobes: 10, puffs: 3, fill: 'paper', ink: 'ink', lw: 2.75 }; return { res: K.thoughtBubble(fresh(), 1200, 400, 460, 230, o), opts: [o] }; },
    'K.foldSquare(g, from, to, u, o)': () => { const o = { colour: 'burnt', back: 'burntDeep', ink: 'ink', lw: 2.75, r: 10 }; return { res: K.foldSquare(fresh(), { x: 200, y: 200, w: 100, h: 100 }, { x: 900, y: 700, w: 160, h: 50 }, 0.6, o), opts: [o] }; },
    'K.studyA(g, box, {t: 14.5})': () => { const o = { t: 14.5, every: 2, pick: 5, room: true }; return { res: K.studyA(fresh(), null, o), opts: [o] }; },
    'K.studyA(g, box, {t: 18})': () => { const o = { t: 18 }; return { res: K.studyA(fresh(), null, o), opts: [o] }; },
    'K.outline(g, x, y, h, i, o)': () => { const o = { k: 1, ink: 'ink', lw: 2.75, fill: 'paper', alpha: 1 }; return { res: K.outline(fresh(), 960, 800, 232, 3, o), opts: [o] }; },
    'K.selfPortrait(g, x, y, s, o)': () => { const o = { deck: 2, paper: 'paper', pencil: 'soft', alpha: 1, rot: -0.035, lw: 2.75, ink: 'ink' }; return { res: K.selfPortrait(fresh(), 960, 500, 1.2, o), opts: [o] }; },
    'K.imageCard(g, x, y, w, i, o)': () => { const o = { k: 1, alpha: 1, lw: 2.75, ink: 'ink' }; return { res: K.imageCard(fresh(), 960, 540, 48, 3, o), opts: [o] }; },
    'K.plainRoom(g, R, n, o)': () => { const o = { ink: 'ink', lw: 2.75 }; return { res: K.plainRoom(fresh(), { x: 330, y: 170, w: 1260, h: 650 }, 1, o), opts: [o] }; },
    'K.tie(g, a, b, k, o)': () => { const o = { ink: 'ink', lw: 2.75 }; return { res: K.tie(fresh(), { x: 400, y: 500 }, { x: 900, y: 500 }, 1, o), opts: [o] }; },
    'K.memoryFrame(g, R, o)': () => { const o = { k: 1, soft: 'soft', lw: 2.75 }; return { res: K.memoryFrame(fresh(), { x: 1290, y: 320, w: 400, h: 352 }, o), opts: [o] }; },
    'K.books(g, x, y, s, o)': () => { const o = { lay: 'flat', n: 2, u: 0.5, place: 'beside', slide: 760, rot: 0, lw: 2.75, ink: 'ink' }; return { res: K.books(fresh(), 300, 700, 1, o), opts: [o] }; },
    'K.envelope(g, x, y, s, o)': () => { const o = { paper: 'paper', seal: true, figure: 'lato', alpha: 1, rot: 0, lw: 2.75, ink: 'ink' }; return { res: K.envelope(fresh(), 960, 540, 1, o), opts: [o] }; },
    'K.latchBox(g, x, y, s, o)': () => { const o = { open: 0.3, latch: 0, layer: 'all', colour: 'nightLit', inside: 'nightDeep', lid: 'slate', metal: 'slatePale', ink: 'line', lw: 2.75 }; return { res: K.latchBox(fresh(), 960, 900, 1, o), opts: [o] }; },
    'K.takeDrop(g, x, y, s, o)': () => { const o = { t: 1.6, cues: { drop: 0 }, from: { x: 930, y: 310 }, envScale: 0.78, envelope: true, rot: -0.1, seal: true, figure: 'lato', ink: 'line', colour: 'nightLit', inside: 'nightDeep', lid: 'slate', metal: 'slatePale', lw: 2.75 }; return { res: K.takeDrop(fresh(), 960, 900, 1, o), opts: [o] }; },
    'K.camera(g, x, y, s, o)': () => { const o = { dir: 1, look: 'paper', colour: 'paper', top: 'slatePale', shutter: 'slatePale', grip: 'slatePale', rim: 'rule', barrel: 'nightDeep', glass: 'ink', rot: 0, lw: 2.75, ink: 'ink' }; return { res: K.camera(fresh(), 960, 540, 1, o), opts: [o] }; },
    'K.camera(g, {x, y, w, h, dir}, o)': () => { const o = { lw: 2.75, look: 'slate' }; return { res: K.camera(fresh(), { x: 960, y: 540, w: 98, h: 62, dir: -1 }, o), opts: [o] }; },
    'K.noteMark(g, x, y, h, o)': () => { const o = { ink: 'ink', flag: true }; return { res: K.noteMark(fresh(), 960, 540, 84, o), opts: [o] }; },
    'K.invitation(g, x, y, s, o)': () => { const o = { paper: 'paper', trim: 'moss', rot: 0, lw: 2.75, ink: 'ink' }; return { res: K.invitation(fresh(), 960, 540, 1, o), opts: [o] }; },
    'K.choirPoster(g, x, y, s, o)': () => { const o = { paper: 'paper', rot: 0, lw: 2.75, ink: 'ink' }; return { res: K.choirPoster(fresh(), 960, 540, 1, o), opts: [o] }; },
    'K.cake(g, x, y, s, o)': () => { const o = { variant: 1, candles: 4, lit: true, t: 0.5, rot: 0, lw: 2.75, ink: 'ink' }; return { res: K.cake(fresh(), 800, 716, 1, o), opts: [o] }; },
    'K.cake(g, {x, y, w, candles})': () => ({ res: K.cake(fresh(), { x: 800, y: 716, w: 220, candles: 3 }) }),
    'K.photoFrame(g, r, o)': () => { const o = { edge: 0.05, paper: 'paper', wall: 'mossPale', floor: 'mossDeep', photo: null, ink: 'ink', lw: 2 }; return { res: K.photoFrame(fresh(), { x: 600, y: 300, w: 400, h: 260 }, o), opts: [o] }; },
    'K.photoFrame(g, r, {photo})': () => { const o = { photo: (gg, q) => C.crowd(gg, q) }; return { res: K.photoFrame(fresh(), { x: 600, y: 300, w: 400, h: 260 }, o), opts: [o] }; },
    'K.researchText()': () => ({ res: K.researchText() }),
  };

  // ---------------------------------------------------------------- poses: draw one drawing
  const SEATED = /^e2_n28_(chair|bed)/;
  function drawPose(who, name, d, needs) {
    const o = Object.assign({ x: 960, y: 930, scale: 0.93, pose: name, drawing: d }, needs);
    if (who === 'C.noraFace') return C.noraFace(fresh(), Object.assign({ age: 28, x: 960, y: 600, scale: 0.6 }, needs, { pose: name, drawing: d }));
    if (who === 'C.classKid') { const i = o.i != null ? o.i : 0; delete o.i; return C.classKid(fresh(), i, Object.assign(o, { desk: o.desk != null ? o.desk : at('classroom').anchors.boy })); }
    if (who === 'C.ellieBunk') return C.ellieBunk(fresh(), Object.assign({ room: at('bunkRoom').anchors, pose: name.replace('e2_bunk_', ''), drawing: d }, needs));
    return C.figure(fresh(), who, o);
  }

  // ---------------------------------------------------------------- dump mode: the shape of everything
  function shape(v, d) {
    d = d || 0;
    if (v === null) return null; if (v === undefined) return '(undefined)';
    if (typeof v === 'number') return Math.round(v * 1000) / 1000;
    if (typeof v === 'string') return v.length > 70 ? v.slice(0, 70) + '...' : v;
    if (typeof v === 'boolean') return v;
    if (typeof v === 'function') return '(fn' + (Object.keys(v).length ? ' ' + Object.keys(v).join(',') : '') + ')';
    if (d > 4) return '(...)';
    if (Array.isArray(v)) { const a = v.slice(0, 10).map(x => shape(x, d + 1)); if (v.length > 10) a.push('(+' + (v.length - 10) + ')'); const ex = Object.keys(v).filter(k => isNaN(+k)); if (ex.length) { const o = { _arr: a }; ex.forEach(k => o[k] = shape(v[k], d + 1)); return o; } return a; }
    const o = {}; for (const k of Object.keys(v)) o[k] = shape(v[k], d + 1); return o;
  }
  function runDump() {
    const D = RES.dump = {};
    for (const k of Object.keys(CALLS)) { try { const r = CALLS[k](); D[k] = shape(r.res); } catch (e) { D[k] = 'THREW ' + e.message; } }
    RES.lists = { cast: Object.keys(C.cast), poses: C.poses, hooks: C.hooks, sets: K.sets, props: K.props, graphics: K.graphics, EP: Object.keys(EP), SCALE: C.SCALE, LW: K.LW };
    RES.poses = {};
    const WHO0 = n => /^e2_n12/.test(n) ? 'nora12' : /^e2_n10/.test(n) ? 'nora10' : /^e2_n_bust/.test(n) ? 'C.noraFace' : /^e2_n28/.test(n) ? 'nora28' : /^e2_ellie/.test(n) ? 'ellie' : /^e2_kid_stand/.test(n) ? 'ellie6' : /^e2_(kid_sit|kid_laugh|boy_laugh)/.test(n) ? 'C.classKid' : /^e2_bunk/.test(n) ? 'C.ellieBunk' : 'nora28';
    const NEEDS = {}, WHOS = {}; ((window.DOC && window.DOC.poses) || []).forEach(p => { NEEDS[p.name] = p.needs; WHOS[p.name] = p.who; });
    const WHO = n => WHOS[n] || WHO0(n);
    for (const p of C.poses) {
      const def = POPP._POSES[p], ex = POPP.exposure(p), who = WHO(p);
      const per = [];
      for (let d = 0; d < ex.length; d++) { try { const info = drawPose(who, p, d, needsOf(NEEDS[p] || [])); per.push(Object.keys(info || {}).filter(k => info[k] != null && ['phone', 'ticket', 'camera', 'thumb', 'next', 'button', 'heel', 'sole', 'slatHand', 'knock', 'baby', 'tap'].indexOf(k) >= 0).join(' ')); } catch (e) { per.push('THREW ' + e.message); } }
      RES.poses[p] = { who, n: ex.length, frames: ex.map(e => e.frames), total: ex.reduce((a, e) => a + e.frames, 0), loop: def.loop !== false, hero: def.hero, step: def.step, hold: def.hold, per };
    }
    RES.sets = {};
    for (const s of K.sets) { try { const R = K[s].at({}); RES.sets[s] = { floorY: K[s].floorY, field: K[s].field, ink: K[s].ink, cams: shape(K[s].cams), anchors: shape(R.anchors), hasFront: R.hasFront, bg: R.bg, keys: Object.keys(R) }; } catch (e) { RES.sets[s] = 'THREW ' + e.message; } }
    RES.statics = {};
    for (const n of [].concat(K.sets, K.props, K.graphics)) { const f = K[n]; if (typeof f === 'function' && Object.keys(f).length) RES.statics[n] = shape(Object.assign({}, f), 1); }
    RES.values = {}; RES.missing = [];
    const DOC = window.DOC || { values: [], calls: [] };
    for (const x of DOC.values) { try { RES.values[x.expr] = shape(evalExpr(x.expr)); } catch (e) { RES.values[x.expr] = 'THREW ' + e.message; } }
    for (const c of DOC.calls) if (!CALLS[c.key]) RES.missing.push(c.key);
    RES.code = [];
    for (const b of DOC.code) { try { new Function('g', 'K', 'C', 'EP', 'TOK', 'POPW', 'POPP', 'BDR', b.code)(fresh(), K, C, EP, TOK, POPW, POPP, BDR); RES.code.push('ok ' + b.line); } catch (e) { RES.code.push('THREW ' + b.line + ' ' + e.message); } }
  }

  // ---------------------------------------------------------------- check mode
  function runCheck() {
    const DOC = window.DOC;
    if (!DOC) { tally('setup', false, 'DOC', 'the node side did not inject the document'); return; }
    // calls
    const seen = new Set();
    for (const c of DOC.calls) {
      seen.add(c.key);
      const impl = CALLS[c.key];
      if (!impl) { tally('call', false, c.key, 'no implementation in api_check.js', c.line); continue; }
      let out; try { out = impl(); } catch (e) { tally('call', false, c.key, 'threw: ' + e.message, c.line); continue; }
      tally('call', true, c.key, '', c.line);
      if (c.options) {
        const used = new Set(); (out.opts || []).forEach(o => o && Object.keys(o).forEach(k => used.add(k)));
        for (const it of parseSpec(c.options).items || []) tally('option', it.names.some(n => used.has(n)), c.key + ' ' + it.names.join('|'), 'not passed by the check', c.line);
      }
      if (c.returns) checkSpec(out.res, c.returns, c.key, c.line);
      else tally('call', false, c.key, 'no returns given', c.line);
    }
    for (const k of Object.keys(CALLS)) if (!seen.has(k)) tally('coverage', false, k, 'implemented here but not a call row of the document');
    // option lint (node side read the kit sources)
    for (const l of window.LINT || []) tally('optionName', l.ok, l.key + ' ' + l.option, 'no kit source reads this option', l.line);
    // poses
    const poseSeen = new Set();
    for (const p of DOC.poses) {
      poseSeen.add(p.name);
      const def = POPP._POSES[p.name];
      if (!def) { tally('pose', false, p.name, 'not in POPP._POSES', p.line); continue; }
      const ex = POPP.exposure(p.name), fr = ex.map(e => e.frames), tot = fr.reduce((a, b) => a + b, 0);
      tally('pose', ex.length === p.drawings, p.name + ' drawings', 'is ' + ex.length, p.line);
      tally('pose', fr.join(',') === p.frames.join(','), p.name + ' frames', 'are ' + fr.join(' '), p.line);
      tally('pose', tot === p.total, p.name + ' total', 'is ' + tot, p.line);
      tally('pose', (def.loop !== false) === p.loop, p.name + ' loop', 'loop is ' + (def.loop !== false), p.line);
      let needs; try { needs = needsOf(p.needs); } catch (e) { tally('pose', false, p.name + ' needs', e.message, p.line); continue; }
      for (let d = 0; d < ex.length; d++) {
        let info; try { info = drawPose(p.who, p.name, d, needs); } catch (e) { tally('pose', false, p.name + ' drawing ' + d, 'threw: ' + e.message, p.line); continue; }
        tally('pose', !!info && typeof info === 'object', p.name + ' drawing ' + d, 'no info', p.line);
        if (p.returns) checkSpec(info, p.returns, p.name + '#' + d, p.line, d);
      }
    }
    for (const n of C.poses) if (!poseSeen.has(n)) tally('coverage', false, n, 'pose not in a pose table');
    // set anchors
    const AT = {};
    for (const a of DOC.anchors) {
      if (!K[a.set] || !K[a.set].at) { tally('anchor', false, a.set + ' ' + a.path, 'not a set', a.line); continue; }
      const R = AT[a.set] || (AT[a.set] = K[a.set].at({}));
      const p = a.path.replace(/\[(\d+)\]/g, '.$1');
      const v = p === 'floorY' ? K[a.set].floorY : /^cams\./.test(p) ? pick(K[a.set].cams, p.slice(5)) : pick(R.anchors, p);
      if (v === undefined) { tally('anchor', false, a.set + ' ' + a.path, 'missing', a.line); continue; }
      const e = same(v, a.value); tally('anchor', !e, a.set + ' ' + a.path, e + ' (doc: ' + a.value + ')', a.line);
    }
    // expressions
    for (const x of DOC.values) {
      let v; try { v = evalExpr(x.expr); } catch (e) { tally('value', false, x.expr, 'threw: ' + e.message, x.line); continue; }
      const e = same(v, x.value); tally('value', !e, x.expr, e + ' (doc: ' + x.value + ')', x.line);
    }
    // code blocks
    for (const b of DOC.code) {
      try { new Function('g', 'K', 'C', 'EP', 'TOK', 'POPW', 'POPP', 'BDR', b.code)(fresh(), K, C, EP, TOK, POPW, POPP, BDR); tally('code', true, 'block at line ' + b.line, '', b.line); }
      catch (e) { tally('code', false, 'block at line ' + b.line + ' (' + b.section + ')', 'threw: ' + e.message, b.line); }
    }
    // coverage: everything the kits export is exercised by a call row, a pose row or an expression
    const exercised = DOC.calls.map(c => c.key).concat(DOC.values.map(v => v.expr)).join('\n');
    const need = [].concat(K.sets.map(n => 'K.' + n), K.props.map(n => 'K.' + n), K.graphics.map(n => 'K.' + n), C.hooks.map(n => 'C.' + n), Object.keys(EP).map(n => 'EP.' + n));
    for (const n of need) tally('coverage', new RegExp(n.replace('.', '\\.') + '\\b').test(exercised), n, 'not exercised by any call row or expression');
    const rowsText = DOC.calls.map(c => c.key).join('\n') + '\n' + DOC.poses.map(p => p.who).join('\n');
    for (const id of Object.keys(C.cast)) tally('coverage', rowsText.indexOf("'" + id + "'") >= 0 || DOC.poses.some(p => p.who === id), 'cast ' + id, 'no call row draws it');
  }

  // ---------------------------------------------------------------- the card on #c
  function card() {
    const cv = document.getElementById('c'), x = cv.getContext('2d');
    x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = TOK.forest; x.fillRect(0, 0, W, H);
    x.fillStyle = TOK.line; x.font = '700 64px Lato, sans-serif'; x.fillText('KIT_API.md check', 120, 170);
    const c = RES.counts; x.font = '700 120px Lato, sans-serif'; x.fillStyle = c.fail ? TOK.burnt : TOK.cream;
    x.fillText(window.MODE === 'dump' ? 'dump' : c.pass + ' pass  ' + c.fail + ' fail', 120, 340);
    x.font = '400 40px Lato, sans-serif'; x.fillStyle = TOK.line; let y = 450;
    for (const k of Object.keys(RES.byKind)) { const b = RES.byKind[k]; x.fillText(k + ': ' + b.pass + ' pass, ' + b.fail + ' fail', 120, y); y += 56; }
  }

  // ---------------------------------------------------------------- go: EP.boot loads the fonts, then runs init
  const BOOTED = { o: null, g: null };
  BOOTED.o = { modes: { apicheck: () => {} }, cues: () => ({ cues: [] }), board: [['A', 1, 'api check']], init: () => {
    try { if (window.MODE === 'dump') runDump(); else runCheck(); } catch (e) { tally('setup', false, 'runner', 'threw: ' + e.message + ' ' + (e.stack || '').split('\n')[1]); }
    try { card(); } catch (e) { /* the card is a convenience */ }
    window.API_DONE = true;
  } };
  BOOTED.g = EP.boot(BOOTED.o);
})();

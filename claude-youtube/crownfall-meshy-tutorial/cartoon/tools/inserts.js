// List every real-video insert on the timeline: node tools/inserts.js -> out/inserts.json
// Each shot may declare clips: [{name, rect:[x,y,w,h], srcIn, audio, gain, fade, from, to}] (film/mk.js); fade is the clip sound's
// fade in seconds (one number for both ends, or [in, out]; default the sound map's clip_fade_s, 25 ms). The insert runs for the
// shot's span (trimmed by from/to, seconds from the shot's start); its source is MK.CLIPS[name].src.
const { open, ROOT } = require('./film');
const fs = require('fs'); const path = require('path');
(async () => {
  const { browser, page } = await open();
  const r = await page.evaluate(() => {
    const out = [], miss = [];
    for (const sh of FILM.shots) for (const cl of (sh.clips || [])) {
      const src = (MK.CLIPS[cl.name] || {}).src; if (!src) { miss.push(sh.seq.id + '/' + cl.name); continue; }
      const t0 = sh.at + (cl.from || 0), t1 = cl.to != null ? sh.at + cl.to : sh.end;
      const it = { seq: sh.seq.id, shot: sh.name, name: cl.name, src, t0: +t0.toFixed(4), t1: +t1.toFixed(4), srcIn: cl.srcIn || 0, rect: cl.rect, audio: !!cl.audio, gain: cl.gain || 0 };
      if (cl.fade != null) it.fade = cl.fade;
      if (cl.loop || (MK.CLIPS[cl.name] || {}).loop) it.loop = true;
      out.push(it);
    }
    // a clip with sound needs the narration quiet around it: the gap to the nearest loud narration (louder than -40 dBFS on
    // film/vo_env.js) before t0 and after t1; under 0.25 s is reported
    const E = window.FILM_VOENV, warn = [];
    if (E) {
      const hz = E.hz, d = E.data, loud = i => i >= 0 && i < d.length && (d.charCodeAt(i) - 48) / 61 * 45 - 50 > -40;
      for (const it of out.filter(i => i.audio)) {
        let a = Math.floor(it.t0 * hz), b = Math.ceil(it.t1 * hz), lo = null, hi = null;
        for (let i = a; i <= b; i++) if (loud(i)) { warn.push(`${it.name} ${it.t0}-${it.t1}: the narration is loud inside it at ${(i / hz).toFixed(2)} s`); break; }
        for (let i = a - 1; i >= 0 && a - i < hz * 5; i--) if (loud(i)) { lo = it.t0 - (i + 1) / hz; break; }
        for (let i = b + 1; i < d.length && i - b < hz * 5; i++) if (loud(i)) { hi = i / hz - it.t1; break; }
        it.gap_before = lo == null ? null : +lo.toFixed(2); it.gap_after = hi == null ? null : +hi.toFixed(2);
        if (lo != null && lo < 0.25) warn.push(`${it.name} at ${it.t0}: ${lo.toFixed(2)} s after the narration (aim for 0.25 s or more)`);
        if (hi != null && hi < 0.25) warn.push(`${it.name} ends ${it.t1}: ${hi.toFixed(2)} s before the narration (aim for 0.25 s or more)`);
      }
    }
    return { out, miss, warn, total: FILM.total };
  });
  await browser.close();
  fs.writeFileSync(path.join(ROOT, 'out/inserts.json'), JSON.stringify({ total: r.total, inserts: r.out }, null, 1));
  console.log(`${r.out.length} inserts (${r.out.filter(i => i.audio).length} with sound) -> out/inserts.json` + (r.miss.length ? '\nno source for: ' + r.miss.join(', ') : '') + (r.warn.length ? '\n' + r.warn.join('\n') : ''));
})();

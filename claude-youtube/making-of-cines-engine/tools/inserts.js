// List every real-video insert on the timeline: node tools/inserts.js -> out/inserts.json
// Each shot may declare clips: [{name, rect:[x,y,w,h], srcIn, audio, gain, from, to}] (film/mk.js). The insert runs for the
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
      out.push({ seq: sh.seq.id, shot: sh.name, name: cl.name, src, t0: +t0.toFixed(4), t1: +t1.toFixed(4), srcIn: cl.srcIn || 0, rect: cl.rect, audio: !!cl.audio, gain: cl.gain || 0 });
    }
    return { out, miss, total: FILM.total };
  });
  await browser.close();
  fs.writeFileSync(path.join(ROOT, 'out/inserts.json'), JSON.stringify({ total: r.total, inserts: r.out }, null, 1));
  console.log(`${r.out.length} inserts (${r.out.filter(i => i.audio).length} with sound) -> out/inserts.json` + (r.miss.length ? '\nno source for: ' + r.miss.join(', ') : ''));
})();

/* Loads the video in order: the art kits (kit/pov.js, kit/sets.js: optional, placeholders stand in until they exist), the
   narration data (film/words.js, film/vo_env.js), the engine, the art adapter, the graphics, the staging, the series' shared
   graphics and staging (film/fb.js: GFX.flipBubble, STAGE.kitDraw, ...), this video's staging and the stand-ins for the kit pieces
   still being drawn (film/yc.js), I Told One Person's staging and its stand-ins for the kit pieces being drawn now (film/told.js), the development sound, then every sequence, then builds the timeline.
   Usage: FILM_LOAD(base).then(FILM => ...). */
window.FILM_SEQUENCES = window.FILM_SEQUENCES || [
  'C00_cold', 'C01_hook', 'C02_overview', 'C03_engine', 'C04_recipe',
  'C05_woh_story', 'C06_look', 'C07_refs', 'C08_prompt', 'C09_takes', 'C10_edit',
  'C11_dw_story', 'C12_dw_look', 'C13_capcut', 'C14_cleanup', 'C15_dw_sound', 'C16_voices',
  'B01_blender', 'G01_game', 'F01_film', 'Y01_series', 'M01_motion', 'V01_style',
  'C17_listen', 'C18_agents', 'C19_short', 'C20_cost', 'C21_end',
];
window.FILM_LOAD = async function (base, opts) {
  base = base || ''; opts = opts || {};
  const add = src => new Promise(res => { const s = document.createElement('script'); s.src = src; s.onload = () => res(true); s.onerror = () => res(false); document.head.appendChild(s); });
  // opts.placeholders: leave the art kits out (every set and character draws as its labelled placeholder)
  if (!opts.placeholders) for (const f of ['kit/pov.js', 'kit/sets.js']) if (!(await add(base + f))) console.info('[film] art not there yet (placeholders): ' + f);
  if (window.SETS && typeof SETS.ready === 'function') { try { await SETS.ready(); } catch (e) { console.warn('[film] SETS.ready', e); } }   // the embedded Nunito
  if (!(await add(base + 'film/words.js'))) console.error('failed to load film/words.js (run: node tools/film.js sync)');
  await add(base + 'film/vo_env.js');
  for (const f of ['film/engine.js', 'film/art.js', 'film/gfx.js', 'film/stage.js', 'film/fb.js', 'film/yc.js', 'film/told.js', 'film/sound.js', 'film/mk.js', 'film/mk_a.js', 'film/mk_b.js', 'film/mk_c.js', 'film/mk_d.js', 'film/mk_e.js', 'film/mk_f.js', 'film/mk_g.js', 'film/mk_h.js', 'film/mk_i.js', 'film/mk_j.js']) if (!(await add(base + f))) console.error('failed to load ' + f);
  for (const n of window.FILM_SEQUENCES) if (!(await add(base + 'film/seq/' + n + '.js'))) console.warn('[film] sequence not built yet: ' + n);
  if (window.MK) await MK.load(base);   // the real stills and sheets the making-of shows (each sequence adds its own with MK.add)
  if (document.fonts && document.fonts.load) { try { await Promise.all(['400', '600', '700', '800', '900'].map(w => document.fonts.load(w + ' 40px Inter'))); } catch (e) { } }
  window.FILM.build();
  return window.FILM;
};

// Three thumbnails for YouTube's Test & Compare, drawn with the film's own pieces (the kits, film/mk.js, the films' stills):
//   node tools/thumbs.js            -> thumbs/thumb_{1,2,3}.png (1920x1080), then
//   and with ffmpeg thumbs/thumb_N.jpg (1280x720, under 2 MB) and out/thumbs_160.png (how they read at 160 px wide).
// One idea each, two to four words, text at the top, nothing in the bottom-right corner (YouTube's timestamp sits there).
// Pairs with the title "We gave Claude eyes, ears and a handbook" without repeating its words.
const { open, ROOT } = require('./film');
const fs = require('fs'); const path = require('path'); const { execFileSync } = require('child_process');

const DRAW = {
  // 1. Two films, two stamps: ON HOLD over The Weight of Heaven, FINISHED over The D-Word; you between them, looking.
  1: function (c) {
    const g = c.g, FONT = "'Nunito', 'Inter', 'DejaVu Sans', sans-serif";
    g.fillStyle = '#F3E6D3'; g.fillRect(0, 0, 1920, 1080);
    MK.room(c, { floorY: 900 });
    MK.screen(g, 'woh_fleet', 70, 170, 860, 484, { bezel: 'monitor' });
    MK.screen(g, 'dw_depressing', 990, 170, 860, 484, { bezel: 'monitor' });
    const stamp = (text, x, y, rot, col) => { g.save(); g.translate(x, y); g.rotate(rot); g.font = '900 120px ' + FONT;
      const w = g.measureText(text).width + 80, h = 170; g.lineJoin = 'round';
      g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 22); g.fillStyle = 'rgba(255,253,248,0.93)'; g.fill(); g.lineWidth = 14; g.strokeStyle = col; g.stroke();
      g.lineWidth = 4; g.strokeStyle = '#1c1c1c'; g.beginPath(); g.roundRect(-w / 2 - 9, -h / 2 - 9, w + 18, h + 18, 28); g.stroke();
      g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 0, 8); g.restore(); };
    stamp('ON HOLD', 500, 600, -0.09, '#C2412D');
    stamp('FINISHED', 1420, 600, 0.07, '#2F8F4E');
    MKC.hero(c, { x: 960, y: 1075, s: 0.7, face: 1, pose: 'stand', mood: 'keen', look: [0.6, -1], turn: 0.1, still: true });
  },
  // 2. One handbook: the teal book open between the two films' stills, under "THE HANDBOOK".
  2: function (c) {
    const g = c.g;
    g.fillStyle = '#E4EEF2'; g.fillRect(0, 0, 1920, 1080);
    MK.room(c, { floorY: 930, wall: '#E4EEF2' });
    MK.screen(g, 'woh_cathedral', 80, 340, 600, 338, { bezel: 'frame' });
    MK.screen(g, 'dw_finger', 1240, 340, 600, 338, { bezel: 'frame' });
    MK.book(g, 960, 930, 1.55, { pages: 12, base: true });
    MK.bigText(g, 'THE HANDBOOK', 960, 200, { px: 150, color: '#FFD95A' });
    MKC.hero(c, { x: 470, y: 1075, s: 0.52, face: 1, pose: 'stand', mood: 'smile', look: [1, -0.3], turn: 0.3, still: true });
  },
  // 3. The time: the finished cartoon on the big monitor, "29 HOURS" over it.
  3: function (c) {
    const g = c.g;
    g.fillStyle = '#F6DCC4'; g.fillRect(0, 0, 1920, 1080);
    MK.room(c, { floorY: 960, wall: '#F6DCC4' });
    MK.screen(g, 'dw_stan', 560, 300, 1140, 642, { bezel: 'monitor' });
    MK.bigText(g, '29 HOURS', 1130, 220, { px: 190, color: '#FFD95A' });
    MKC.hero(c, { x: 280, y: 1080, s: 0.66, face: 1, pose: 'stand', mood: 'keen', look: [1, -0.4], turn: 0.4, still: true });
  },
};

(async () => {
  const { browser, page, errs } = await open();
  const dir = path.join(ROOT, 'thumbs'); fs.mkdirSync(dir, { recursive: true });
  for (const k of Object.keys(DRAW)) {
    const url = await page.evaluate(({ src }) => {
      const draw = eval('(' + src + ')'); const cv = document.querySelector('canvas'), g = cv.getContext('2d');
      const seq = { id: 'TH', start: 0, end: 10, bg: '#F3E6D3' };
      FILM.drawShotAt(g, { seq, at: 0, end: 10, name: 'thumbnail', draw }, 5);
      return cv.toDataURL('image/png');
    }, { src: DRAW[k].toString() });
    const png = path.join(dir, `thumb_${k}.png`), jpg = path.join(dir, `thumb_${k}.jpg`);
    fs.writeFileSync(png, Buffer.from(url.split(',')[1], 'base64'));
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', png, '-vf', 'scale=1280:720:flags=lanczos', '-q:v', '2', jpg]);
    console.log('ok', path.relative(ROOT, jpg), (fs.statSync(jpg).size / 1e6).toFixed(2) + ' MB');
  }
  const uniq = [...new Set(errs)].filter(e => !/\[film\]/.test(e)); if (uniq.length) console.log(uniq.slice(0, 20).join('\n'));
  await browser.close();
  // the 160 px check: how they read in a phone's results list
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', path.join(dir, 'thumb_1.jpg'), '-i', path.join(dir, 'thumb_2.jpg'), '-i', path.join(dir, 'thumb_3.jpg'),
    '-filter_complex', '[0]scale=160:-1[a];[1]scale=160:-1[b];[2]scale=160:-1[c];[a][b][c]hstack=3', path.join(ROOT, 'out/thumbs_160.png')]);
})();

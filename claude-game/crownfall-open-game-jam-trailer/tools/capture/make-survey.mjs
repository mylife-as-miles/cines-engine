// Writes a survey plan: single clean frames every `every` seconds after each chosen ply, to find the best moments
// before the full-size shoot. Run it small and fast:
//   node tools/capture/make-survey.mjs --game tools/capture/games/opera.json --every 0.5 --upto 9 > tools/capture/plans/survey.json
//   flock <lock> node tools/capture/rig.mjs --plan tools/capture/plans/survey.json --size 960x540 --preroll 0 --out out/capture/chess/survey
import { readFileSync } from 'node:fs';
const arg = (name, fallback) => { const i = process.argv.indexOf(`--${name}`); return i > 0 ? process.argv[i + 1] : fallback; };
const game = JSON.parse(readFileSync(arg('game', new URL('./games/opera.json', import.meta.url)), 'utf8'));
const every = +arg('every', '0.5'), upto = +arg('upto', String(game.moves.length)), from = +arg('from', '1'), span = +arg('span', '12');
const plies = arg('plies', null)?.split(',').map(Number) ?? game.san.map((san, i) => i + 1).filter((ply) => ply >= from && ply <= upto && (/[x#+]/.test(game.san[ply - 1])));
const shots = [];
for (const ply of plies) for (let t = every; t <= span + 1e-9; t += every) shots.push({ name: `s${String(ply).padStart(2, '0')}-${t.toFixed(1).padStart(4, '0')}`, ply, t: +t.toFixed(2) });
console.log(JSON.stringify({ note: `survey of plies ${plies.join(',')} every ${every}s up to ${span}s`, shots }, null, 1));

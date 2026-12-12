#!/usr/bin/env python3
"""Build the approval page for the RUN:TIME cut of Crownfall: King of Kings.

    python3 tools/approval_sheet.py [out/sheet/index.html]

Reads each package in prompts/ in the order of work (STEPS) with the parser of
SISYPHUS's prompt sheet, and writes one HTML page: the contest and its deadline,
the choices left to the author, the cut as a strip at true time scale with its
shot list, the cost, and every prompt with its references, settings, checks and
a copy button. The data sits in the page as JSON and is rendered as text.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "sheet", ROOT.parent / "sisyphus/tools/prompt_sheet.py")
sheet = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sheet)
sheet.ROOT = ROOT

STEPS = [
    ("R01", "prompts/refs/R01_cael_identity.md", "still", 2),
    ("R02", "prompts/refs/R02_liora_identity.md", "still", 2),
    ("R03", "prompts/refs/R03_boy_identity.md", "still", 2),
    ("R04", "prompts/refs/R04_captain_and_standard_bearer.md", "still", 2),
    ("R05", "prompts/refs/R05_solforiz_and_the_crown.md", "still", 2),
    ("R06", "prompts/refs/R06_forecourt_stair_arch.md", "still", 2),
    ("R07", "prompts/refs/R07_the_first_ship.md", "still", 2),
    ("R08", "prompts/refs/R08_cael_sheet.md", "still", 2),
    ("R09", "prompts/refs/R09_liora_sheet.md", "still", 2),
    ("TX", "prompts/TX_the-hold.md", "test", 8),
    ("B1", "prompts/B1_the-open-hand.md", "beat", 90),
    ("B2", "prompts/B2_the-fall-and-the-fleet.md", "beat", 90),
]

# The cut as the edit uses it: (beat, number, name, seconds in the film, key colour, what happens)
SHOTS = [
    ("B1", 1, "The city", 6, "slate", "Pre-dawn. The causeway, the fallen gate, the capital climbing through layers of haze to the Crown. Aethelgard's army in ranks, banners bound. The white truce lamp. The city's four-beat pulse."),
    ("B1", 2, "The stair", 7, "green", "Liora brings civilians down the stair, hand raised in the shelter sign, the boy at her coat. The lantern in the arch burns green. A shell; a block tears loose."),
    ("B1", 3, "The hold", 7, "slate", "Hand frame 1. Beyond Cael's open right hand, the block stopped in mid-air above her. Dust falls past it. The hum."),
    ("B1", 4, "The wrist", 8, "slate", "He takes her wrist. “Look at me. Find your feet.” He pulls her clear; his hand closes; the block comes down where she lay. Beyond them the young standard-bearer, leaving the fight, turns back to watch."),
    ("B1", 5, "The order", 8, "white", "At the breach. A shot bursts the truce lamp; every gun opens, fire blooming in the haze. “Bring it down.” The captain: “Brecath thone corune!” (Break the Crown!)"),
    ("B1", 6, "The Crown", 4, "amber", "The salvo: fire blooms on the iron, embers rise. Shutters close over the works plate by plate. The last one stops."),
    ("B1", 7, "The second hold", 4, "amber", "Hand frame 2. His bandaged hand open and shaking against the gun-flash; the stalled shutter beyond."),
    ("B2", 1, "Her look", 5, "slate", "Liora on the stair looks from the king's hand to the stalled shutter. She knows what that hand does."),
    ("B2", 2, "The second salvo", 5, "fire", "It goes in. The shutter drops; fire comes through and blooms across the works. The pulse stops."),
    ("B2", 3, "The fall", 8, "fire", "Held wide: a tower falls across the retaining wall; the upper city comes down, fire burning inside the dust, embers rising. The green light goes out."),
    ("B2", 4, "The silence", 6, "sky", "Sunrise through smoke: a blood-red sky, embers falling like snow. The skyline is gone. The army in its ranks. “We've won.” Nobody answers."),
    ("B2", 5, "The ship", 5, "sky", "A shadow over the army. Out of the red smoke, the first ship: a dark slab, black against the sky."),
    ("B2", 6, "The ward", 6, "violet", "Under the arch, smashed green glass. Four mirror flashes. Violet light from the keel; the falling stones stop above their heads."),
    ("B2", 7, "The closed hand", 3, "sky", "Hand frame 3. He forces the hand shut. “Raise the banners.”"),
    ("B2", 8, "The banners", 4, "red", "From a rubble mound behind the army: one banner opens, deep crimson, then the formation. “Vael-bryna!” (Burn the sky!) The army, the ruins, the fleet."),
    ("T", 0, "Title", 4, "black", "CROWNFALL: KING OF KINGS. A lock closes; one engine stroke."),
]

PAGE = r"""<title>King of Kings approval</title>
<meta name="claude:search" content="Approval page for a 90-second contest cut of the short film Crownfall: King of Kings, made with HappyWan on Higgsfield for the RUN:TIME hackathon: the contest rules and deadline, the choices left to the author (the green, the resolution, the title credit), the cut as a timeline strip with its shot list, the credit cost, and every image and video prompt with references, settings, checks and a copy button. Like a call sheet or a production prompt book.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
/* VOICE an approval package the author reads on a phone under a 22-hour deadline: decide, then go
   IDEA the film's own call sheet: bone on charcoal like its title cards, colour only where the film puts it
   PICTURE the 90 s cut as a strip at true time scale, each shot in its rationed colour, the three hand frames marked
   COLOUR bone paper / charcoal ink; the film's slate, amber, ochre, gold, violet, red and the one green in the strip only
   TYPE Cormorant Garamond small capitals, widely spaced (the bible's titles) + Inter for text
   LAYOUT one column: deadline, decisions, strip and shots, cost, then the prompts in order; phone: same order */
:root{color-scheme:light dark;--bg:light-dark(#f4f1ea,#141414);--ink:light-dark(#141414,#e9e4d8);--soft:light-dark(#5c5850,#a8a296);--rule:light-dark(#d9d2c2,#2e2c28);--card:light-dark(#fbf9f4,#1c1b19);--btn:light-dark(#2b3640,#d9d2c2);--btnink:light-dark(#ffffff,#141414);--mark:light-dark(#2b3640,#d9d2c2);
--slate:#2B3640;--ash:#8E887D;--amber:#E08A3A;--ochre:#B59A6A;--gold:#ECD29A;--violet:#7C4DF0;--red:#8E1B1B;--white:#F2F4F1;--green:#3DAA6B}
:root[data-theme=light]{color-scheme:light}
:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;margin:0;overflow-x:clip}
.band{padding-block:clamp(20px,3vw,40px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.wrap{max-width:980px;margin:0 auto}
.caps{font-family:"Cormorant Garamond",Georgia,serif;font-variant:small-caps;font-variant-numeric:lining-nums;letter-spacing:.08em}
h1{font:600 clamp(32px,6vw,52px)/1.05 "Cormorant Garamond",Georgia,serif;font-variant:small-caps;letter-spacing:.06em;margin:0 0 8px}
h2.sec{font:600 26px/1.15 "Cormorant Garamond",Georgia,serif;font-variant:small-caps;letter-spacing:.08em;margin:28px 0 10px}
.lede{color:var(--soft);margin:0 0 16px;max-width:66ch}
.deadline{display:flex;flex-wrap:wrap;gap:4px 16px;align-items:baseline;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);padding:10px 0}
.deadline b{font:600 22px/1.2 "Cormorant Garamond",Georgia,serif;font-variant-numeric:lining-nums tabular-nums}
.deadline span{color:var(--soft);font-size:14px}
.rules{margin:10px 0 0;padding-left:20px;font-size:15px}
.rules li{margin:3px 0}
.decide{display:grid;gap:12px}
.q{background:var(--card);border:1px solid var(--rule);border-left:4px solid var(--mark);border-radius:6px;padding:14px 16px}
.q h3{margin:0 0 6px;font-size:16px}
.q p{margin:4px 0;font-size:15px}
.opt{display:grid;grid-template-columns:auto 1fr;gap:4px 10px;margin:8px 0 0;font-size:15px}
.opt i{width:14px;height:14px;border-radius:3px;margin-top:4px;display:block}
.strip{display:flex;height:56px;border:1px solid var(--rule);border-radius:4px;overflow:hidden}
.seg{display:flex;align-items:flex-end;justify-content:center;font-size:12px;padding-bottom:3px;border-right:1px solid var(--bg);color:#fff;font-variant-numeric:tabular-nums}
.seg.hand{box-shadow:inset 0 -6px 0 #f4f1ea}
.seg span{display:none}
.beats{display:flex;margin-top:8px;font-size:14px}
.beats a{display:block;border-top:2px solid var(--ink);padding-top:6px;color:var(--ink);text-decoration:none;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.beats span{display:block;border-top:2px solid var(--ink);padding-top:6px;color:var(--soft);white-space:nowrap;overflow:hidden}
.beats a+a,.beats span{margin-left:4px}
.ticks{position:relative;height:20px;color:var(--soft);font-size:13px;margin-top:6px;font-variant-numeric:tabular-nums}
.ticks span{position:absolute;top:0;white-space:nowrap}
.note{color:var(--soft);font-size:14px;margin:8px 0 0}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;vertical-align:top;padding:7px 8px;border-bottom:1px solid var(--rule)}
th{font-weight:600;font-size:13px;color:var(--soft)}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.shot{display:grid;grid-template-columns:52px 1fr;gap:4px 12px;padding:8px 0;border-bottom:1px solid var(--rule);font-size:15px}
.shot .tc{font-variant-numeric:tabular-nums;color:var(--soft);font-size:13px}
.shot .nm{font-weight:600}
.shot .sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:0}
.steps{display:grid;gap:16px;margin-top:8px}
.card{background:var(--card);border:1px solid var(--rule);border-radius:8px;padding:16px}
.head{display:grid;grid-template-columns:auto 1fr auto;gap:12px;align-items:start}
.num{font:600 26px/1 "Cormorant Garamond",Georgia,serif;font-variant-numeric:lining-nums;width:44px}
.card h2{font:600 21px/1.2 "Cormorant Garamond",Georgia,serif;font-variant-numeric:lining-nums;margin:2px 0}
.meta{font-size:13px;color:var(--soft)}
.done{display:flex;gap:6px;align-items:center;font-size:14px;color:var(--soft);white-space:nowrap}
.done input{width:20px;height:20px;accent-color:var(--slate)}
.cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px 24px;margin-top:12px}
.cols h3{font-size:14px;font-weight:600;margin:0 0 4px}
.cols ul,.cols ol{margin:0;padding-left:20px;font-size:14px}
.cols li{margin:2px 0}
.copybar{position:sticky;top:env(safe-area-inset-top,0px);z-index:2;display:flex;gap:12px;align-items:center;justify-content:space-between;background:var(--card);padding:10px 0;margin-top:12px;border-top:1px solid var(--rule)}
button{font:600 15px Inter,system-ui,sans-serif;background:var(--btn);color:var(--btnink);border:0;border-radius:6px;min-height:44px;padding:0 18px;cursor:pointer}
button:focus-visible{outline:3px solid var(--amber);outline-offset:2px}
button.ok{background:var(--green);color:#fff}
.chars{font-size:13px;color:var(--soft);font-variant-numeric:tabular-nums}
details{margin-top:4px}
summary{cursor:pointer;font-size:14px;font-weight:500;padding:6px 0}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:13px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--bg);border:1px solid var(--rule);border-radius:6px;padding:12px;margin:6px 0 0;max-height:70vh;overflow:auto}
.missing{color:var(--soft);font-size:14px;margin-top:8px}
.after ol{padding-left:20px}
.after li{margin:4px 0}
.foot{color:var(--soft);font-size:13px}
@media(min-width:700px){.seg span{display:inline}}
@media(max-width:600px){.ticks .mid{display:none}.cols{grid-template-columns:minmax(0,1fr)}.head{grid-template-columns:auto 1fr}.done{grid-column:2}}
</style>

<div class="band"><div class="wrap">
<h1>Crownfall: King of Kings</h1>
<p class="lede">The RUN:TIME cut: 90 seconds, two HappyWan generations of 45 s on Higgsfield and a 4 s title. One motif carries it: Cael's open hand, in the same frame three times. It saves, it destroys, and at the end he forces it shut. Nothing is generated until you say go.</p>
<div class="deadline"><b id="left">Deadline</b><span>13 December 2026, 12:00 UTC (1:00 pm in Lagos)</span></div>
<ul class="rules">
<li>One video, 45–90 s, horizontal or square. This one is 90.0 s at 21:9.</li>
<li>Higgsfield models only; music, voices and dialogue AI-generated.</li>
<li>A green colour somewhere in the film.</li>
<li>Posted publicly on X by you, kept public until results; the X link submitted in a Higgsfield contest project.</li>
</ul>

<h2 class="sec">Your direction, in the cut</h2>
<ul class="rules">
<li><b>Scale, haze, machinery, a still camera:</b> every wide has layers of haze; the Crown and the first ship are dark, monolithic iron; people stay small.</li>
<li><b>Formations and banners:</b> the film opens on Aethelgard's army in ranks with its banners bound, and ends on the formation as the banners open down the line.</li>
<li><b>Burning land, a blood-red sky, a lonely king:</b> after the fall the sunrise comes up red through smoke. Cael is alone in every frame where he commands or holds.</li>
<li><b>The beauty of destruction:</b> fire blooms inside the dust of the fall, and embers rise, then fall like snow on the survivors.</li>
<li>No film is named in any prompt. The last wide is taken from a rubble mound behind the army, not from the air, so the formation shows while the camera stays where a person could stand.</li>
</ul>

<h2 class="sec">Three things to decide</h2>
<div class="decide">
<div class="q"><h3>1. Where the green lives</h3>
<p>The bible gives each accent colour to one thing. The cut adds green as a sixth.</p>
<div class="opt"><i style="background:var(--green)"></i><div><b>A, recommended:</b> the storm lantern in Liora's arch burns green, the shelter light of the people on the stair. The fall puts it out; its broken glass lies under the red sky as the fleet's violet light replaces it. Already written into every prompt.</div>
<i style="background:#55705c"></i><div><b>B:</b> a faded green signal sash on Liora's coat, in every shot she is in.</div>
<i style="background:#6f8f4e"></i><div><b>C:</b> a green shoot in the ash under the arch at sunrise. Small; it may not read at 720p.</div></div></div>
<div class="q"><h3>2. Resolution of the two beats</h3>
<p><b>720p, recommended:</b> 90 credits a beat. The judges watch the picture, and it leaves room for three or four retakes. <b>480p:</b> 45 a beat, your standing rule for takes; softer on a big screen. 1080p is left out, as your rule says.</p></div>
<div class="q"><h3>3. Credit on screen</h3>
<p>Proposed: "A FILM BY OSITA MILES" under the title, nothing else, because 90 s leaves no room for a crawl.</p></div>
</div>

<h2 class="sec" id="cut">The cut</h2>
<div class="strip" id="strip" role="img" aria-label="The 90-second cut: Beat 1 from 0:00 to 0:44 in seven shots, Beat 2 from 0:44 to 1:26 in eight shots, title to 1:30. The three hand frames are underlined."></div>
<div class="beats" id="beats"></div>
<div class="ticks"><span style="left:0">0:00</span><span style="left:48.9%">0:44</span><span class="mid" style="left:84%">1:26</span><span style="right:0">1:30</span></div>
<p class="note">The underlined shots are the three hand frames. Colours are each shot's key: slate, truce white, gun-flash amber, fire, the green lantern, the blood-red sky, ward violet, crimson banners.</p>
<div id="shots"></div>

<h2 class="sec">Cost</h2>
<table id="cost"><thead><tr><th>Step</th><th>What</th><th class="n">Credits</th></tr></thead><tbody></tbody></table>
<p class="note">Quoted by Higgsfield on 12 December at 720p. At 480p the two beats cost 90, so the first pass is 116. Balance: 613.58. Everything is filed in your Higgsfield project Runtime Hackathon.</p>

<h2 class="sec">The prompts, in order</h2>
<div class="steps" id="steps"></div>

<h2 class="sec">After it is made</h2>
<div class="after"><ol>
<li>I send you the finished 90 s file, checked for length, loudness and the green.</li>
<li>You post it publicly on X from your account.</li>
<li>On Higgsfield, you open the RUN:TIME contest, create its project, paste the X link and submit, before 12:00 UTC on 13 December.</li>
</ol></div>
<p class="foot">Built from <code>ai-film/crownfall-runtime/</code> by <code>tools/approval_sheet.py</code>. Ticks are kept in this browser only.</p>
</div></div>

<script id="data" type="application/json">__DATA__</script>
<script>
{
const {steps: DATA, shots: SHOTS} = JSON.parse(document.getElementById('data').textContent);
const COL = {slate:'#2B3640', white:'#5d6670', amber:'#9a5a22', fire:'#b4541c', green:'#3DAA6B', sky:'#a3301f', violet:'#7C4DF0', red:'#5e0f14', black:'#000'};
const HAND = new Set(['B1-3','B1-7','B2-7']);
function el(tag, cls, text){const e=document.createElement(tag); if(cls) e.className=cls; if(text!=null) e.textContent=text; return e;}
const deadline = Date.UTC(2026, 11, 13, 12, 0, 0);
function tick(){
  const ms = deadline - Date.now(), left = document.getElementById('left');
  if (ms <= 0) { left.textContent = 'Entries are closed'; return; }
  const h = Math.floor(ms / 3600000), m = Math.floor(ms % 3600000 / 60000);
  left.textContent = h + ' h ' + String(m).padStart(2, '0') + ' min left';
}
tick(); setInterval(tick, 30000);
const strip = document.getElementById('strip'), shots = document.getElementById('shots');
let t = 0;
const fmt = s => Math.floor(s / 60) + ':' + String(Math.round(s % 60)).padStart(2, '0');
SHOTS.forEach(([b, n, name, d, col, what]) => {
  const s = el('div', 'seg' + (HAND.has(b + '-' + n) ? ' hand' : ''));
  s.style.width = (d / 90 * 100) + '%'; s.style.background = COL[col];
  s.appendChild(el('span', null, b === 'T' ? 'T' : String(n))); strip.appendChild(s);
  const row = el('div', 'shot');
  row.appendChild(el('div', 'tc', fmt(t)));
  const body = el('div'); const nm = el('div', 'nm');
  const sw = el('span', 'sw'); sw.style.background = COL[col]; nm.appendChild(sw);
  nm.appendChild(document.createTextNode((b === 'T' ? '' : b + '.' + n + '  ') + name + (HAND.has(b + '-' + n) ? ' (hand frame)' : '')));
  body.appendChild(nm); body.appendChild(el('div', null, what)); row.appendChild(body); shots.appendChild(row);
  t += d;
});
const beats = document.getElementById('beats');
[['B1','Beat 1 · the open hand',44],['B2','Beat 2 · the fall and the fleet',42],['','Title',4]].forEach(([c,l,d]) => {
  const a = el(c ? 'a' : 'span', null, l); if (c) a.href = '#' + c;
  a.style.width = (d / 90 * 100) + '%'; beats.appendChild(a);
});
const cost = document.querySelector('#cost tbody'); let total = 0;
DATA.forEach(p => { const r = el('tr'); r.appendChild(el('td', null, p.code)); r.appendChild(el('td', null, p.title));
  r.appendChild(el('td', 'n', String(p.credits))); cost.appendChild(r); total += p.credits; });
const tr = el('tr'); tr.appendChild(el('td')); tr.appendChild(el('td', null, 'First pass, one take each')); const tt = el('td', 'n'); tt.appendChild(el('b', null, String(total))); tr.appendChild(tt); cost.appendChild(tr);
const store = {get(k){try{return localStorage.getItem(k)}catch(e){return null}}, set(k,v){try{localStorage.setItem(k,v)}catch(e){}}};
const KIND = {still:'Reference still', test:'Video test', beat:'Video beat'};
function list(title, arr, ordered){
  const box = el('div'); if (title) box.appendChild(el('h3', null, title));
  const l = el(ordered ? 'ol' : 'ul');
  (arr.length ? arr : ['none']).forEach(x => l.appendChild(el('li', null, x)));
  box.appendChild(l); return box;
}
async function copy(text, btn){
  let ok = false;
  try { await navigator.clipboard.writeText(text); ok = true; } catch (e) {
    const ta = document.createElement('textarea'); ta.value = text; ta.setAttribute('readonly','');
    ta.style.position='fixed'; ta.style.opacity='0'; document.body.appendChild(ta); ta.select();
    try { ok = document.execCommand('copy'); } catch (e2) { ok = false; }
    ta.remove();
  }
  btn.textContent = ok ? 'Copied' : 'Select the text below'; btn.classList.toggle('ok', ok);
  setTimeout(() => { btn.textContent = 'Copy prompt'; btn.classList.remove('ok'); }, 2200);
  if (!ok) { const pre = btn.closest('.card').querySelector('pre'); pre.closest('details').open = true;
    const r = document.createRange(); r.selectNodeContents(pre); const s = getSelection(); s.removeAllRanges(); s.addRange(r); }
}
const steps = document.getElementById('steps');
DATA.forEach((p, i) => {
  const c = el('section', 'card'); c.id = p.code;
  const h = el('div', 'head');
  h.appendChild(el('div', 'num', p.code));
  const tt = el('div'); tt.appendChild(el('h2', null, p.title));
  tt.appendChild(el('div', 'meta', KIND[p.kind] + ' · ' + p.credits + ' credits')); h.appendChild(tt);
  const lab = el('label', 'done'); const cb = document.createElement('input'); cb.type = 'checkbox';
  cb.checked = store.get('kok-done-' + p.code) === '1'; cb.addEventListener('change', () => store.set('kok-done-' + p.code, cb.checked ? '1' : '0'));
  lab.appendChild(cb); lab.appendChild(document.createTextNode('made')); h.appendChild(lab);
  c.appendChild(h);
  if (!p.prompt) { c.appendChild(el('p', 'missing', 'This package is still being written.')); steps.appendChild(c); return; }
  if (p.why) c.appendChild(el('p', 'meta', p.why));
  const cols = el('div', 'cols');
  cols.appendChild(list('References, in this order', p.refs, true));
  cols.appendChild(list('Settings', p.settings));
  c.appendChild(cols);
  if (p.look.length) { const lk = el('details'); lk.appendChild(el('summary', null, 'What to check when it comes back')); const cl = el('div','cols'); cl.appendChild(list('', p.look)); lk.appendChild(cl); c.appendChild(lk); }
  const bar = el('div', 'copybar'); const b = el('button', null, 'Copy prompt'); b.type = 'button';
  b.addEventListener('click', () => copy(p.prompt, b)); bar.appendChild(b);
  bar.appendChild(el('span', 'chars', p.chars.toLocaleString('en-GB') + ' characters')); c.appendChild(bar);
  const d = el('details'); d.appendChild(el('summary', null, 'Show the whole prompt')); d.appendChild(el('pre', null, p.prompt)); c.appendChild(d);
  steps.appendChild(c);
});
}
</script>
"""


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "out/sheet/index.html"
    data = []
    for code, rel, kind, credits in STEPS:
        pkg = sheet.package(code, rel, kind)
        if pkg is None:
            pkg = {"code": code, "kind": kind, "title": rel.split("/")[-1], "refs": [], "settings": [],
                   "look": [], "prompt": "", "chars": 0}
        pkg["title"] = re.sub(r"^.*?·\s*(?:R\d\d|TX|B\d)\s*·\s*", "", pkg["title"])
        pkg["title"] = re.split(r"\s*·\s*beat\b", pkg["title"], flags=re.I)[0]
        pkg["credits"] = credits
        doc = (ROOT / rel).read_text() if (ROOT / rel).exists() else ""
        para = [b for b in doc.split("\n\n")[1:3] if b.strip() and not b.startswith(("#", "-", "Choices"))]
        pkg["why"] = sheet.clean(" ".join(para[0].split())) if para else ""
        data.append(pkg)
    blob = json.dumps({"steps": data, "shots": SHOTS}, ensure_ascii=False).replace("</", "<\\/")
    assert sum(s[3] for s in SHOTS) == 90, sum(s[3] for s in SHOTS)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(PAGE.replace("__DATA__", blob))
    for p in data:
        print(f"{p['code']:4} {p['chars']:6} chars  refs {len(p['refs'])}  {p['credits']:3} cr  {p['title'][:60]}")
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build the phone prompt sheet for SISYPHUS from the packages in prompts/.

    python3 tools/prompt_sheet.py [out/sheet/index.html]

Reads each package in the order of work (STEPS), takes its title, references,
settings, checks and the one ```text prompt, and writes a single HTML page with a
copy button per prompt. The data sits in the page as JSON and is rendered as text.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STEPS = [
    ("R01", "prompts/refs/R01_boulder.md", "still"),
    ("R02", "prompts/refs/R02_sisyphus_identity.md", "still"),
    ("R03", "prompts/refs/R03_sisyphus_sheet.md", "still"),
    ("R05", "prompts/refs/R05_slope_master.md", "still"),
    ("R06", "prompts/refs/R06_ink_sheet.md", "still"),
    ("R07", "prompts/refs/R07_cel_sheet.md", "still"),
    ("L1", "prompts/L1_the-climb-live.md", "beat"),
    ("C1", "prompts/C1_the-drawn-struggle.md", "beat"),
    ("L2", "prompts/L2_the-fall-and-return-live.md", "beat"),
    ("TB1", "prompts/TB1_the-eye-becomes-a-drawing.md", "test"),
]


def clean(line):
    line = re.sub(r"\*\*(.+?)\*\*", r"\1", line)
    line = re.sub(r"`(.+?)`", r"\1", line)
    return line.strip()


def section(doc, name):
    m = re.search(r"^## " + name + r".*?$(.*?)(?=^## |\Z)", doc, re.S | re.M)
    return m.group(1) if m else ""


def items(text, top_only=True):
    out = []
    body = [l for l in text.splitlines() if l.strip()]
    if body and not any(re.match(r"\s*(?:[-*]|\d+\.)\s+", l) for l in body):
        return [clean(x) for x in " ".join(body).split(" · ") if x.strip()]
    for line in text.splitlines():
        if top_only and line.startswith((" ", "\t")):
            continue
        m = re.match(r"\s*(?:[-*]|\d+\.)\s+(.*)", line)
        if m:
            out.append(clean(m.group(1)))
    return out


def package(code, rel, kind):
    path = ROOT / rel
    if not path.exists():
        return None
    doc = path.read_text()
    m = re.search(r"^```text\n(.*?)^```", doc, re.S | re.M)
    prompt = m.group(1).rstrip("\n") if m else ""
    outside = doc[: m.start()] + doc[m.end():] if m else doc
    title = clean(outside.splitlines()[0].lstrip("# "))
    title = re.sub(r"^SISYPHUS\s*·\s*", "", title)
    return {
        "code": code,
        "kind": kind,
        "title": title,
        "refs": items(section(outside, "References")),
        "settings": items(section(outside, "Settings")),
        "look": items(section(outside, "What to look for")),
        "prompt": prompt,
        "chars": len(prompt),
    }


PAGE = r"""<title>Sisyphus prompt sheet</title>
<meta name="claude:search" content="A phone-friendly prompt sheet for the short film SISYPHUS: every Figma Weave prompt in the order it is made, each with its references, settings, what to check, and a copy button. A strip at the top shows the 90-second film as three HappyWan generations, coloured by medium. Like a call sheet or a production prompt book.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
/* VOICE work: a tool the author uses on a phone inside Weave, under a deadline
   IDEA the film's own prompt book: a call sheet in the film's palette, ink buttons
   PICTURE the 90 s film as a strip at true time scale, live in clay and ash, ink in black and white, the two beats bracketed
   COLOUR white paper ground, obsidian ink, the film's clay/rust/ash only in the strip
   TYPE Cormorant Garamond (the film's title face) for headings + Inter for text
   LAYOUT laptop: strip full width, then steps in one column of cards with prompt and copy; phone: same order, sticky copy bar per card */
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#111211);--ink:light-dark(#111211,#f2efe9);--soft:light-dark(#5d615e,#a9aca6);--rule:light-dark(#dcdcd8,#2c302e);--card:light-dark(#f6f6f4,#1a1c1b);--clay:#B86A51;--rust:#9C4C39;--ash:#797B76;--slate:#494E4B;--dust:#B9AA91;--btn:light-dark(#111211,#f2efe9);--btnink:light-dark(#ffffff,#111211)}
:root[data-theme=light]{color-scheme:light}
:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;margin:0;overflow-x:clip}
.band{padding-block:clamp(20px,3vw,40px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.wrap{max-width:980px;margin:0 auto}
h1{font-variant-numeric:lining-nums;font:600 clamp(34px,6vw,52px)/1.05 "Cormorant Garamond",Georgia,serif;letter-spacing:-.01em;margin:0 0 8px}
.lede{color:var(--soft);margin:0 0 20px;max-width:62ch}
.strip{display:flex;height:64px;border:1px solid var(--rule);border-radius:4px;overflow:hidden}
.seg{display:flex;align-items:flex-end;justify-content:center;font-size:13px;padding-bottom:4px;border-right:1px solid var(--bg)}
.seg.live{background:linear-gradient(var(--clay),var(--rust));color:#fff}
.seg.ink{background:#fff;color:#111211;box-shadow:inset 0 0 0 2px #111211}
.seg.abs{background:#111211;color:#fff}
.seg.title{background:#000;color:#f2efe9}
.seg.cel{background:#c9a27a;color:#111211}
.seg span{display:none}
.beats{display:flex;margin-top:8px;font-size:14px}
.beats a{display:block;border-top:2px solid var(--ink);padding-top:6px;color:var(--ink);text-decoration:none;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.beats a+a{margin-left:4px}
.ticks{position:relative;height:20px;color:var(--soft);font-size:13px;margin-top:6px;font-variant-numeric:tabular-nums}
.ticks span{position:absolute;top:0;white-space:nowrap}
.legend{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:13px;color:var(--soft);margin-top:10px}
.legend i{display:inline-block;width:12px;height:12px;vertical-align:-1px;margin-right:6px;border-radius:2px}
.steps{display:grid;gap:16px;margin-top:8px}
.card{background:var(--card);border:1px solid var(--rule);border-radius:8px;padding:16px}
.head{display:grid;grid-template-columns:auto 1fr auto;gap:12px;align-items:start}
.num{font:600 28px/1 "Cormorant Garamond",Georgia,serif;font-variant-numeric:lining-nums;width:40px}
.card h2{font:600 22px/1.15 "Cormorant Garamond",Georgia,serif;font-variant-numeric:lining-nums;margin:2px 0 2px}
.meta{font-size:13px;color:var(--soft)}
.done{display:flex;gap:6px;align-items:center;font-size:14px;color:var(--soft);white-space:nowrap}
.done input{width:20px;height:20px;accent-color:var(--rust)}
.cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px 24px;margin-top:12px}
.cols h3{font-size:14px;font-weight:600;margin:0 0 4px}
.cols ul,.cols ol{margin:0;padding-left:20px;font-size:14px}
.cols li{margin:2px 0}
.copybar{position:sticky;top:env(safe-area-inset-top,0px);z-index:2;display:flex;gap:12px;align-items:center;justify-content:space-between;background:var(--card);padding:10px 0;margin-top:12px;border-top:1px solid var(--rule)}
button{font:600 15px Inter,system-ui,sans-serif;background:var(--btn);color:var(--btnink);border:0;border-radius:6px;min-height:44px;padding:0 18px;cursor:pointer}
button:focus-visible{outline:3px solid var(--rust);outline-offset:2px}
button.ok{background:var(--rust);color:#fff}
.chars{font-size:13px;color:var(--soft);font-variant-numeric:tabular-nums}
details{margin-top:4px}
summary{cursor:pointer;font-size:14px;font-weight:500;padding:6px 0}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font:13px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--bg);border:1px solid var(--rule);border-radius:6px;padding:12px;margin:6px 0 0;max-height:70vh;overflow:auto}
.missing{color:var(--soft);font-size:14px;margin-top:8px}
.foot{color:var(--soft);font-size:13px}
@media(min-width:640px){.seg span{display:inline}}
@media(max-width:600px){.cols{grid-template-columns:minmax(0,1fr)}.head{grid-template-columns:auto 1fr}.done{grid-column:2}}
</style>

<div class="band"><div class="wrap">
<h1>SISYPHUS: the Weave prompts</h1>
<p class="lede">In the order they are made. Each card has its references in @Image order, the node settings, what to check, and the prompt with a copy button. Entries close 13 December, 11:59 pm PT.</p>
<div class="strip" id="strip" role="img" aria-label="The 90-second film: live 0:00 to 0:33 (L1), colour cel 0:33 to 0:42, ink 0:42 to 0:50, abstract ink 0:50 to 0:59 (C1), live 0:59 to 1:28 (L2), title to 1:30"></div>
<div class="beats" id="beats"></div>
<div class="ticks"><span style="left:0">0:00</span><span style="left:36.7%">0:33</span><span style="left:46.7%">0:42</span><span style="left:65.6%">0:59</span><span style="right:0">1:30</span></div>
<div class="legend"><span><i style="background:var(--clay)"></i>live</span><span><i style="background:#c9a27a"></i>colour cel</span><span><i style="background:#fff;box-shadow:inset 0 0 0 2px #111211"></i>brush ink</span><span><i style="background:#111211"></i>abstract ink</span><span><i style="background:#000"></i>title (made here)</span></div>
</div></div>

<div class="band" style="padding-top:0"><div class="wrap">
<div class="steps" id="steps"></div>
<p class="foot">Built from the packages in <code>ai-film/sisyphus/prompts/</code> by <code>tools/prompt_sheet.py</code>. Ticks are kept in this browser only.</p>
</div></div>

<script id="data" type="application/json">__DATA__</script>
<script>
{
const DATA = JSON.parse(document.getElementById('data').textContent);
const SHOTS = [[1,5,'live'],[2,7,'live'],[3,8,'live'],[4,7,'live'],[5,6,'live'],[6,9,'cel'],[7,8,'ink'],[8,9,'abs'],[9,5,'live'],[10,6,'live'],[11,8,'live'],[12,5,'live'],[13,5,'live'],[14,2,'title']];
const strip = document.getElementById('strip');
SHOTS.forEach(([n,d,k]) => {
  const s = document.createElement('div');
  s.className = 'seg ' + k; s.style.width = (d / 90 * 100) + '%';
  const t = document.createElement('span'); t.textContent = n === 14 ? 'T' : String(n).padStart(2,'0');
  s.appendChild(t); strip.appendChild(s);
});
const beats = document.getElementById('beats');
[['L1','L1 · the climb, live',33],['C1','C1 · cel, ink, abstract',26],['L2','L2 · the fall and return, live',29],['','',2]].forEach(([c,l,d]) => {
  const a = document.createElement(c ? 'a' : 'span');
  if (c) { a.href = '#' + c; a.textContent = l; }
  a.style.width = (d / 90 * 100) + '%'; beats.appendChild(a);
});
const store = {get(k){try{return localStorage.getItem(k)}catch(e){return null}}, set(k,v){try{localStorage.setItem(k,v)}catch(e){}}};
const KIND = {still:'Reference still', test:'Video test', beat:'Video beat'};
function el(tag, cls, text){const e=document.createElement(tag); if(cls) e.className=cls; if(text!=null) e.textContent=text; return e;}
function list(title, arr, ordered){
  const box = el('div'); box.appendChild(el('h3', null, title));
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
  btn.textContent = ok ? 'Copied' : 'Select the text below';
  btn.classList.toggle('ok', ok);
  setTimeout(() => { btn.textContent = 'Copy prompt'; btn.classList.remove('ok'); }, 2200);
  if (!ok) { const pre = btn.closest('.card').querySelector('pre'); const d = pre.closest('details'); d.open = true;
    const r = document.createRange(); r.selectNodeContents(pre); const s = getSelection(); s.removeAllRanges(); s.addRange(r); }
}
const steps = document.getElementById('steps');
DATA.forEach((p, i) => {
  const c = el('section', 'card'); c.id = p.code;
  const h = el('div', 'head');
  h.appendChild(el('div', 'num', String(i + 1)));
  const t = el('div'); t.appendChild(el('h2', null, p.title));
  t.appendChild(el('div', 'meta', KIND[p.kind] + ' · ' + p.code)); h.appendChild(t);
  const lab = el('label', 'done'); const cb = document.createElement('input'); cb.type = 'checkbox'; cb.id = 'done-' + p.code;
  cb.checked = store.get('sis-done-' + p.code) === '1'; cb.addEventListener('change', () => store.set('sis-done-' + p.code, cb.checked ? '1' : '0'));
  lab.appendChild(cb); lab.appendChild(document.createTextNode('made')); h.appendChild(lab);
  c.appendChild(h);
  if (!p.prompt) { c.appendChild(el('p', 'missing', 'This package is still being written.')); steps.appendChild(c); return; }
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
    for code, rel, kind in STEPS:
        pkg = package(code, rel, kind)
        if pkg is None:
            pkg = {"code": code, "kind": kind, "title": rel.split("/")[-1], "refs": [], "settings": [],
                   "look": [], "prompt": "", "chars": 0}
        data.append(pkg)
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(PAGE.replace("__DATA__", blob))
    for p in data:
        print(f"{p['code']:4} {p['chars']:6} chars  refs {len(p['refs'])}  {p['title'][:60]}")
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()

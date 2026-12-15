#!/usr/bin/env python3
"""Build the casting approval page for Crownfall: Princes Without Kingdoms.

    python3 tools/casting_sheet.py [out/sheet/index.html]

Reads the four casting packages in prompts/refs/ with the parser of SISYPHUS's
prompt sheet and writes one static HTML page: what waits for the author's go,
each face with its room palette and framing, the readings that are mine, the
references, settings, checks and the exact prompt with a copy button. Cael's two
King of Kings pictures are embedded small from ai-film/crownfall-runtime/out/
when they are on disk (they are not in the repo).
"""
import base64
import html
import importlib.util
import io
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "sheet", ROOT.parent / "sisyphus/tools/prompt_sheet.py")
sheet = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sheet)
sheet.ROOT = ROOT

KOK = ROOT.parent / "crownfall-runtime/out/refs"
CREDITS_EACH, BALANCE, BALANCE_AFTER = 0.75, 185.83, 182.83
MADE = ROOT / "out/refs/cast"

# code, file, name, room, palette, head x (0-210), light origin (x, y), framing, who, pictures
CAST = [
    ("C01", "prompts/refs/C01_cael.md", "Cael", "Aethelgard · audience chamber · dusk",
     ["#171A1C", "#37464F", "#707D80", "#91734F", "#C9C2AD", "#791E17"], 92, (8, 34),
     "A little left of centre · 65 mm · cold dusk from screen left",
     "The King of Kings Cael, made new in this project. About forty-five: short dark hair greying at the "
     "temples, a short beard, grey eyes, the scar on his nose. Bare head, damp hair. The black stone shell "
     "and high collar; the red mantle only at the frame edges.",
     [(KOK / "pass7/heads/R01_head.jpg", "Image 1: his head (face, hair, beard, scar, age only)"),
      (KOK / "pass8/R01_view.jpg", "Image 2: his kept King of Kings still (costume only)")]),
    ("C02", "prompts/refs/C02_the_lover.md", "The Lover", "Korvenia · private room · eclipse",
     ["#38211D", "#98583D", "#D79F58", "#E8D8BB", "#625078"], 38, (112, 84),
     "Left third · 85 mm · an oil lamp low at the right, one violet edge from the eclipse",
     "A new face. About sixty-five, deep brown skin, a long oval face with high cheekbones and hooded eyes, "
     "a small mole on the cheekbone. Fine braids threaded with silver, coiled up. A soft pleated ivory "
     "collar and no jewellery. She is biting back a smile.", []),
    ("C03", "prompts/refs/C03_the_actor.md", "The Actor", "Solforiz · theatre wing · evening",
     ["#201519", "#633138", "#913A3D", "#AF844D", "#E7DACA"], 158, (84, 86),
     "Right half, the left half an empty wing · 100 mm · footlights from low at screen left",
     "A new face. About seventy-five, aged olive skin, long and lean, high cheekbones, a narrow nose bridge, "
     "heavy-lidded dark eyes, a loose grey-white wave of hair. One broken stroke of ivory paint under his "
     "right eye. Ash linen high on the throat.", []),
    ("C04", "prompts/refs/C04_sisyphus.md", "Sisyphus", "KWIND-15 · relay room · night",
     ["#0D181A", "#203531", "#516960", "#9BAF9D", "#C48142"], 105, (105, 88),
     "Dead centre, square to the lens · 75 mm · steady green from below",
     "A new face. About fifty-five, East Asian, long and lean with hollow cheeks, a lined forehead, sparse "
     "grey stubble, a short scar through one eyebrow. Close-cropped greying hair. A worn graphite collar, "
     "the copper grid behind. Green only; the amber comes later, on a signal.", []),
]


def rich(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", text)


def choices(doc):
    m = re.search(r"^Choices of mine.*?$(.*?)(?=^## )", doc, re.S | re.M)
    return [rich(x.group(1)) for x in re.finditer(r"^- (.*)$", m.group(1), re.M)] if m else []


def thumb(path, size=360):
    if not path.exists():
        return None
    from PIL import Image
    im = Image.open(path).convert("RGB")
    im.thumbnail((size, size * 4 // 3))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=78)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def frame(cx, light):
    lx, ly = light
    return (f'<svg class="frame" viewBox="0 0 210 90" role="img" aria-label="Where the head sits in the 21:9 frame">'
            f'<rect x=".5" y=".5" width="209" height="89" fill="var(--card)" stroke="var(--rule)"/>'
            f'<path d="M70 0v90M140 0v90" stroke="var(--rule)" stroke-dasharray="2 3" fill="none"/>'
            f'<path d="M{cx-34} 90c2-18 14-24 34-24s32 6 34 24z" fill="var(--soft)" opacity=".55"/>'
            f'<ellipse cx="{cx}" cy="42" rx="15" ry="20" fill="var(--soft)"/>'
            f'<line x1="{lx}" y1="{ly}" x2="{cx + (lx-cx)*.32:.0f}" y2="{42 + (ly-42)*.32:.0f}" '
            f'stroke="var(--accent)" stroke-width="1.5"/>'
            f'<circle cx="{lx}" cy="{ly}" r="3.5" fill="var(--accent)"/></svg>')


def lis(xs, cls=""):
    return f'<ul class="{cls}">' + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"


def card(code, rel, name, room, pal, cx, light, framing, who, pics):
    p = sheet.package(code, rel, "still")
    doc = (ROOT / rel).read_text()
    sw = "".join(f'<i style="background:{c}" title="{c}"></i>' for c in pal)
    shown = [(thumb(a), b) for a, b in pics]
    figs = "".join(f'<figure><img src="{src}" alt="{html.escape(cap)}"><figcaption>{html.escape(cap)}</figcaption></figure>'
                   for src, cap in shown if src)
    refs = (f'<div class="pics">{figs}</div>' if figs else "") + lis([rich(r) for r in p["refs"]])
    take = thumb(MADE / (Path(rel).stem + "_view.jpg"), 1200)
    log = [rich(x.group(1)) for x in re.finditer(r"^- (.*)$", sheet.section(doc, "Take log"), re.M)]
    made = (f'<figure class="take"><img src="{take}" alt="{html.escape(name)}, the casting still as made"></figure>'
            f"<h3>Take log</h3>{lis(log)}" if take else "")
    return f"""<article class="card" id="{code.lower()}">
<header><span class="code">{code}</span><div><h2>{html.escape(name)}</h2><p class="room">{html.escape(room)}</p></div>
<span class="price">{CREDITS_EACH:.2f} cr</span></header>
{made}
<div class="look"><div>{frame(cx, light)}<p class="cap">{html.escape(framing)}</p><div class="sw">{sw}</div></div>
<p class="who">{html.escape(who)}</p></div>
<h3>My readings, for you to overrule</h3>{lis(choices(doc), "mine")}
<h3>References</h3>{refs}
<h3>Settings</h3>{lis([rich(s) for s in p["settings"]])}
<h3>What I will check when it comes back</h3>{lis([rich(s) for s in p["look"]])}
<details><summary>The exact prompt <span>{p["chars"]:,} characters</span></summary>
<button type="button" class="copy" data-for="p-{code}">Copy prompt</button>
<pre id="p-{code}">{html.escape(p["prompt"])}</pre></details>
</article>"""


PAGE = r"""<title>Princes Without Kingdoms cast</title>
<meta name="claude:search" content="The casting approval sheet for the short film Crownfall: Princes Without Kingdoms. Four casting stills wait for the author's go: Cael, the Lover, the Actor and Sisyphus, each with its room palette, framing sketch, references, settings and the exact image prompt with a copy button. Like a call sheet or a casting package for an AI film.">
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Spectral:wght@500;600&family=Inter:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
/* LAYOUT one column call sheet: what waits for a go, then four cast cards (frame sketch and palette beside the face in words), then what follows */
:root{--bg:#F4F6F2;--card:#FFFFFF;--ink:#0D181A;--soft:#516960;--rule:#D3DAD2;--accent:#A8662A;--well:#EAEEE8;
--display:"Spectral",Georgia,serif;--body:"Inter",system-ui,sans-serif;--mono:"IBM Plex Mono",ui-monospace,Menlo,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0D181A;--card:#132124;--ink:#E7ECE5;--soft:#9BAF9D;--rule:#24393A;--accent:#D9944E;--well:#0A1315;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#0D181A;--card:#132124;--ink:#E7ECE5;--soft:#9BAF9D;--rule:#24393A;--accent:#D9944E;--well:#0A1315;color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 var(--body);margin:0;overflow-x:clip;
padding-block:28px 56px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
main{max-width:820px;margin:0 auto;display:grid;gap:22px}
.eyebrow{font:500 12px/1 var(--mono);letter-spacing:.12em;text-transform:uppercase;color:var(--soft);margin:0 0 10px}
h1{font:600 clamp(32px,7vw,46px)/1.08 var(--display);margin:0 0 10px;text-wrap:balance}
.lede{margin:0;max-width:60ch;color:var(--soft)}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1px;background:var(--rule);border:1px solid var(--rule);border-radius:6px;overflow:hidden;margin:0}
.facts div{background:var(--card);padding:12px 14px}
.facts dt{font:500 11px/1.2 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--soft)}
.facts dd{margin:4px 0 0;font-weight:600;font-variant-numeric:tabular-nums}
.ask{border-left:3px solid var(--accent);background:var(--card);padding:16px 18px;border-radius:0 6px 6px 0}
.ask h2,.next h2{font:600 22px/1.2 var(--display);margin:0 0 8px}
.ask p{margin:0 0 8px}.ask ul,.next ol{margin:0;padding-left:20px;display:grid;gap:6px}
.card{background:var(--card);border:1px solid var(--rule);border-radius:8px;padding:18px;display:grid;gap:12px}
.card header{display:grid;grid-template-columns:auto 1fr auto;gap:12px;align-items:baseline}
.code,.price{font:500 13px/1 var(--mono);color:var(--soft)}
.price{color:var(--accent);white-space:nowrap}
.card h2{font:600 26px/1.1 var(--display);margin:0}
.room{margin:2px 0 0;font-size:14px;color:var(--soft)}
.look{display:grid;grid-template-columns:minmax(0,230px) 1fr;gap:16px;align-items:start}
@media (max-width:560px){.look{grid-template-columns:1fr}}
.frame{display:block;width:100%;height:auto}
.cap{margin:6px 0 8px;font-size:13px;color:var(--soft)}
.sw{display:flex;gap:4px}.sw i{flex:1;height:14px;border-radius:2px;border:1px solid var(--rule)}
.who{margin:0}
h3{font:500 11px/1.2 var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--soft);margin:6px 0 0}
.card ul{margin:0;padding-left:18px;display:grid;gap:5px;font-size:15px}
.mine strong{font-weight:600}
code{font:13px var(--mono);overflow-wrap:anywhere}
li{overflow-wrap:anywhere}
.pics{display:flex;gap:12px;flex-wrap:wrap}
figure{margin:0;width:150px}figure img{display:block;width:100%;border-radius:4px;border:1px solid var(--rule)}
figcaption{font-size:12px;color:var(--soft);margin-top:4px}
figure.take{width:100%}
details{border-top:1px solid var(--rule);padding-top:12px}
summary{cursor:pointer;font-weight:600;display:flex;justify-content:space-between;gap:12px;align-items:baseline}
summary span{font:400 12px var(--mono);color:var(--soft)}
summary:focus-visible,.copy:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.copy{margin:12px 0 8px;font:600 14px var(--body);padding:9px 16px;border-radius:6px;border:1px solid var(--ink);background:var(--ink);color:var(--bg);cursor:pointer}
pre{margin:0;background:var(--well);border:1px solid var(--rule);border-radius:6px;padding:14px;font:13px/1.55 var(--mono);white-space:pre-wrap;overflow-wrap:anywhere;max-height:60vh;overflow-y:auto}
.next{font-size:15px}.next p{margin:0 0 8px;color:var(--soft)}
</style>
<main>
<header>
<p class="eyebrow">Crownfall: Princes Without Kingdoms · WCC #8</p>
<h1>__H1__</h1>
<p class="lede">__LEDE__</p>
</header>
<dl class="facts">
<div><dt>Model</dt><dd>Nano Banana 3</dd></div>
<div><dt>Size</dt><dd>2k · 21:9 · one each</dd></div>
<div><dt>Cost</dt><dd>__COST__</dd></div>
<div><dt>Goes into</dt><dd>WCC#8 · Osita Miles</dd></div>
</dl>
__ASK__
__CARDS__
<section class="next">
<h2>What follows the cast</h2>
<p>Kling 4.5 on Higgsfield takes a first frame and a last frame and nothing else, so a clip takes its whole look from its first frame. Each step below is asked for by itself.</p>
<ol>
<li>The four worlds: one environment master for each room, with no people.</li>
<li>The playbook photograph: the Actor at twenty and the woman whispering in his ear, made from the kept Actor.</li>
<li>Hands and props: the ring and the brass horn; the crown on blue wool with Cael's wrapped hand; the key, the faders, the lamp, the mic grille.</li>
<li>First frames, from the kept cast and the four rooms.</li>
<li>One short Kling 4.5 test, then the takes.</li>
</ol>
</section>
</main>
<script>
document.querySelectorAll('.copy').forEach(function(b){b.addEventListener('click',function(){
  var pre=document.getElementById(b.dataset.for),done=function(){b.textContent='Copied';setTimeout(function(){b.textContent='Copy prompt'},1600)};
  var select=function(){var r=document.createRange();r.selectNodeContents(pre);var s=getSelection();s.removeAllRanges();s.addRange(r);b.textContent='Selected: copy it'};
  try{navigator.clipboard.writeText(pre.textContent).then(done,select)}catch(e){select()}
})});
</script>
"""


ASK_BEFORE = """<section class="ask">
<h2>What your go would cover</h2>
<p>Exactly these four stills, as written below, one candidate each. You can also say go to some and change others.</p>
<ul>
<li><strong>These are casting stills,</strong> not first frames. Each is a face and wardrobe to approve, in its room's light, and then that person's reference.</li>
<li><strong>The three new faces are my invention.</strong> Each keeps the role's type from your bible. Tell me who you see instead and I rewrite it before anything is made.</li>
<li><strong>Cael keeps his whole King of Kings costume, the red mantle included.</strong> It would be the only red in Aethelgard. Say the word and he wears the black shell without it.</li>
<li><strong>Cael's two pictures are from 12 December,</strong> made in another project. They are attached as references only; I could not find WCC #8's own rules to check that against.</li>
</ul>
</section>"""

ASK_AFTER = """<section class="ask">
<h2>Kept</h2>
<p>You kept all four faces on 15 December. Each still is now that person's reference for every first frame.</p>
<ul>
<li><strong>The faces came out.</strong> Four people you can believe, with real skin, and none looks into the lens.</li>
<li><strong>The rooms' light did not, in three of four.</strong> Sisyphus is not lit green from below, the Actor is not lit by footlights from below, and the Lover has daylight from a window and no violet edge. Each room's light is set again in its environment master and in every first frame.</li>
<li><strong>Still open on Cael:</strong> his shoulders read as separate plates, as in his King of Kings still, and the mantle is a clear red on both shoulders.</li>
<li><strong>No image from your PDFs was attached to any of them.</strong> When I wrote the three new people I took each one's broad type from the bible's face plate, as each card says. That was before your rule; say the word and any of them is rewritten from words alone.</li>
</ul>
</section>"""


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "out/sheet/index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    total = CREDITS_EACH * len(CAST)
    done = all((MADE / (Path(c[1]).stem + "_view.jpg")).exists() for c in CAST)
    words = ({"__H1__": "The cast, kept",
              "__LEDE__": "Four casting stills, made on 15 December on your go, one candidate each, in the WCC #8 project. "
                          "Cael is the King of Kings Cael, made new. The Lover, the Actor and Sisyphus are new faces. "
                          "You kept all four.",
              "__COST__": f"{total:g} credits charged · {BALANCE_AFTER:g} left", "__ASK__": ASK_AFTER} if done else
             {"__H1__": "The cast, waiting for your go",
              "__LEDE__": "Four casting stills. Cael is the King of Kings Cael, made new inside the challenge project. "
                          "The Lover, the Actor and Sisyphus are new faces. Nothing has been generated.",
              "__COST__": f"{total:g} of {BALANCE:g} credits", "__ASK__": ASK_BEFORE})
    page = PAGE.replace("__CARDS__", "\n".join(card(*c) for c in CAST))
    for k, v in words.items():
        page = page.replace(k, v)
    out.write_text(page)
    print(out, f"{len(page) / 1024:.0f} KB")


if __name__ == "__main__":
    main()

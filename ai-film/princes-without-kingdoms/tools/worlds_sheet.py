#!/usr/bin/env python3
"""Build the approval page for the four environment masters of Princes Without Kingdoms.

    python3 tools/worlds_sheet.py [out/sheet/worlds.html]

Reads prompts/refs/ENV_*.md with the casting page's parser and writes one static HTML
page in the same dress: what waits for the author's go, each world with a small diagram
of where things stand, its palette, the readings that are mine, the settings, the
checks and the exact prompt with a copy button. When out/refs/env/<stem>_view.jpg
exists, the still as made is shown with its take log.
"""
import html
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("cast", ROOT / "tools/casting_sheet.py")
cs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cs)

CREDITS_EACH, BALANCE = 0.75, 182.83
MADE = ROOT / "out/refs/env"

SK = '<svg class="sketch" viewBox="0 0 210 90" role="img" aria-label="{label}">{body}</svg>'
SEAT = '<path d="M{x} {y}v-7h1.6v4h3.4v3z" fill="{c}"/>'

KORVENIA = (
    '<defs><clipPath id="kw"><circle cx="124" cy="42" r="35"/></clipPath>'
    '<radialGradient id="kl"><stop offset="0" stop-color="#D79F58" stop-opacity=".75"/>'
    '<stop offset="1" stop-color="#D79F58" stop-opacity="0"/></radialGradient></defs>'
    '<rect width="210" height="90" fill="#1A0F0D"/>'
    '<circle cx="124" cy="42" r="38" fill="#38211D"/><circle cx="124" cy="42" r="35" fill="#1F1728"/>'
    '<g clip-path="url(#kw)"><path d="M84 80v-14h10v-5h12v-6h9v5h13v-9h8v9h12v6h10v14z" fill="#0C080A"/></g>'
    '<circle cx="124" cy="29" r="8.5" fill="#08060A" stroke="#B9A9D8" stroke-width="1.1"/>'
    '<path d="M0 80h210v10H0z" fill="#140B0A"/><ellipse cx="110" cy="85" rx="34" ry="3" fill="#625078" opacity=".35"/>'
    '<circle cx="52" cy="72" r="15" fill="url(#kl)"/>'
    '<path d="M44 76h14v1.4H44zM50 77.4h2V82h-2z" fill="#98583D"/><circle cx="54" cy="74.4" r="1.3" fill="#F3D08A"/>'
    + SEAT.format(x=36, y=82, c="#98583D"))

SOLFORIZ = (
    '<defs><linearGradient id="sc" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#913A3D"/>'
    '<stop offset=".34" stop-color="#3A161B"/><stop offset="1" stop-color="#170D10"/></linearGradient>'
    '<linearGradient id="sr" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#633138"/>'
    '<stop offset=".3" stop-color="#2A161A"/><stop offset="1" stop-color="#170D10"/></linearGradient>'
    '<radialGradient id="sg"><stop offset="0" stop-color="#E9B869" stop-opacity=".9"/>'
    '<stop offset="1" stop-color="#AF844D" stop-opacity="0"/></radialGradient></defs>'
    '<rect width="210" height="90" fill="#150D10"/><rect x="146" width="64" height="80" fill="url(#sr)"/>'
    '<path d="M146 62h64M146 70h64M146 51h64" stroke="#E7DACA" stroke-width=".4" opacity=".35"/>'
    '<rect width="84" height="80" fill="url(#sc)"/>'
    '<path d="M12 0v80M26 0v80M41 0v80M55 0v80M70 0v80" stroke="#170D10" stroke-width="1.2" opacity=".55"/>'
    '<path d="M0 80h210v10H0z" fill="#2A1A15"/><ellipse cx="92" cy="80" rx="46" ry="12" fill="url(#sg)"/>'
    '<path d="M86 79.2h1.6M89.6 79.2h1.6M93.2 79.2h1.6M96.8 79.2h1.6" stroke="#F6D592" stroke-width="1.4"/>'
    '<path d="M168 73h13v1.3h-13zM173.5 74.3h2V80h-2z" fill="#AF844D"/>' + SEAT.format(x=160, y=80, c="#AF844D"))

AETHELGARD = (
    '<defs><linearGradient id="ab" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C9C2AD" stop-opacity=".75"/>'
    '<stop offset="1" stop-color="#707D80" stop-opacity=".15"/></linearGradient></defs>'
    '<rect width="210" height="90" fill="#0F1113"/><path d="M0 0l60 10v52L0 90zM210 0l-60 10v52l60 28z" fill="#171A1C"/>'
    '<path d="M60 62h90l60 28H0z" fill="#14181A"/><path d="M103.6 62h2.8L122 90H88z" fill="url(#ab)"/>'
    '<rect x="103.6" y="0" width="2.8" height="54" fill="#DCD6C4"/><rect x="102.4" y="54" width="5.2" height="8" fill="#91734F"/>'
    '<path d="M92 50v15M84 46v22M74 41v30M118 50v15M126 46v22M136 41v30" stroke="#37464F" stroke-width="1.5"/>'
    '<path d="M92 50v15M84 46v22M74 41v30M118 50v15M126 46v22M136 41v30" stroke="#9AA6A8" stroke-width=".4" '
    'transform="translate(.9)"/>'
    '<path d="M160 78h18v5h-18z" fill="#707D80"/><path d="M166 76.6h6V78h-6z" fill="#37464F"/>'
    '<path d="M167.4 75.4h3.2v1.2h-3.2z" fill="#91734F"/>' + SEAT.format(x=182, y=86, c="#707D80"))

KWIND = (
    '<defs><pattern id="kg" width="8" height="8" patternUnits="userSpaceOnUse">'
    '<path d="M0 0h8M0 0v8" stroke="#2C4741" stroke-width=".9" fill="none"/><circle r="1" fill="#516960"/>'
    '<circle cx="8" r="1" fill="#516960"/><circle cy="8" r="1" fill="#516960"/><circle cx="8" cy="8" r="1" fill="#516960"/></pattern>'
    '<linearGradient id="kf" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#0D181A" stop-opacity="0"/>'
    '<stop offset=".5" stop-color="#0D181A" stop-opacity=".72"/><stop offset="1" stop-color="#070D0E"/></linearGradient>'
    '<radialGradient id="kh"><stop offset="0" stop-color="#9BAF9D" stop-opacity=".6"/>'
    '<stop offset="1" stop-color="#9BAF9D" stop-opacity="0"/></radialGradient></defs>'
    '<rect width="210" height="90" fill="#0D181A"/><rect width="210" height="76" fill="url(#kg)"/>'
    '<rect width="210" height="76" fill="url(#kf)"/><path d="M0 58h210" stroke="#3A5A52" stroke-width="1.6"/>'
    '<path d="M0 76h210v14H0z" fill="#091112"/><ellipse cx="105" cy="74" rx="34" ry="13" fill="url(#kh)"/>'
    '<path d="M98 72h14v4.6H98z" fill="#203531"/><path d="M100 71.2h10V72h-10z" fill="#CFE0CC"/>'
    + SEAT.format(x=103.4, y=71, c="#516960"))

# code, file, name, room, palette, sketch, sketch label, the form in one line, what is in it
WORLDS = [
    ("E01", "prompts/refs/ENV_korvenia.md", "Korvenia", "The Lover's listening room · eclipse",
     ["#38211D", "#98583D", "#D79F58", "#E8D8BB", "#625078"], KORVENIA,
     "A dark room with one great round window holding the eclipse; a lamp, a table and an empty chair small at the left",
     "A circle",
     "A tall bare room of red-brown stone with one round window nine metres across, cut through a wall two metres "
     "thick. The eclipse hangs inside it over the city's terraces. One oil lamp, the little brass horn, one empty "
     "chair. In her close-ups the eclipse is the violet ring behind her head."),
    ("E02", "prompts/refs/ENV_solforiz.md", "Solforiz", "The theatre wing · evening",
     ["#201519", "#633138", "#913A3D", "#AF844D", "#E7DACA"], SOLFORIZ,
     "A red curtain rising out of the frame at the left, lit only at its foot by footlights; a table and an empty stool small at the right",
     "A curtain",
     "A theatre cut into a cliff of banded mineral rock. In the wing, one fall of red velvet so tall its top is "
     "never seen, lit only at its foot by the footlights; desert smoke hangs above head height. A small table "
     "with the paint pot and the playbook, one empty stool."),
    ("E03", "prompts/refs/ENV_aethelgard.md", "Aethelgard", "Cael's audience chamber · dusk",
     ["#171A1C", "#37464F", "#707D80", "#91734F", "#C9C2AD"], AETHELGARD,
     "A black hall with one thin blade of pale light from floor to roof, a bronze door at its foot, rows of glass fins, a table and an empty chair at the near right",
     "A blade of light",
     "A hall cut straight into the mountain, forty metres high, with one opening: a slot the full height of the "
     "far wall, the bronze door at its foot, so the dusk and the crowd come from the same place. Two rows of "
     "smoked-glass fins. The crown on blue wool on a stone table, one empty chair. No fire."),
    ("E04", "prompts/refs/ENV_kwind15.md", "KWIND-15", "The relay room · night",
     ["#0D181A", "#203531", "#516960", "#9BAF9D", "#C48142"], KWIND,
     "A wall of copper lattice with rivets filling the frame and rising out of it; one small green-lit desk and an empty stool at the centre",
     "A grid",
     "The hollow core of a relay tower: a drum of copper lattice fifty metres across, a rivet at every crossing, "
     "rising out of sight, open to the rain and steam. His desk alone at the centre of the floor, lit only by "
     "its one pane of green glass. One empty stool."),
]


def card(code, rel, name, room, pal, sketch, label, form, what):
    p = cs.sheet.package(code, rel, "still")
    doc = (ROOT / rel).read_text()
    sw = "".join(f'<i style="background:{c}" title="{c}"></i>' for c in pal)
    take = cs.thumb(MADE / (Path(rel).stem + "_view.jpg"), 1200)
    log = [cs.rich(x.group(1)) for x in re.finditer(r"^- (.*)$", cs.sheet.section(doc, "Take log"), re.M)]
    made = (f'<figure class="take"><img src="{take}" alt="{html.escape(name)}, the environment master as made"></figure>'
            f"<h3>Take log</h3>{cs.lis(log)}" if take else "")
    return f"""<article class="card" id="{code.lower()}">
<header><span class="code">{code}</span><div><h2>{html.escape(name)}</h2><p class="room">{html.escape(room)}</p></div>
<span class="price">{CREDITS_EACH:.2f} cr</span></header>
{made}
<div class="look"><div>{SK.format(label=html.escape(label), body=sketch)}
<p class="cap">Where things stand. A diagram, not the picture.</p><div class="sw">{sw}</div></div>
<div><p class="form">{html.escape(form)}</p><p class="who">{html.escape(what)}</p></div></div>
<h3>My readings, for you to overrule</h3>{cs.lis(cs.choices(doc), "mine")}
<h3>Settings</h3>{cs.lis([cs.rich(s) for s in p["settings"]])}
<h3>What I will check when it comes back</h3>{cs.lis([cs.rich(s) for s in p["look"]])}
<details><summary>The exact prompt <span>{p["chars"]:,} characters</span></summary>
<button type="button" class="copy" data-for="p-{code}">Copy prompt</button>
<pre id="p-{code}">{html.escape(p["prompt"])}</pre></details>
</article>"""


ASK = """<section class="ask">
<h2>What your go would cover</h2>
<p>Exactly these four stills, as written below, one candidate each, 3 credits. You can also say go to some and change others.</p>
<ul>
<li><strong>They are places, not shots.</strong> No people. One empty seat in each gives the scale. Every shot set in a room then takes its background, materials and light from that room's still.</li>
<li><strong>Each world's form is my invention,</strong> from one line of your lore and the bible's shot notes: a circle, a curtain, a blade of light, a grid. Tell me what you see instead and I rewrite it before anything is made.</li>
<li><strong>No picture is attached to any of them.</strong> No image from your PDFs, and none of your three pictures: I studied those for scale, darkness and one hard light, and copied nothing.</li>
<li><strong>Each prompt states its one light first</strong> and says what the light is not, because the casting stills came back with the model's own light.</li>
<li><strong>The prompts are your environment template,</strong> filled in, about 10,000 characters each. That is longer than anything tried on this model so far.</li>
</ul>
</section>
<section class="ask">
<h2>One thing only you can settle</h2>
<p>In your bible all 25 shots are close-ups or inserts, and every person is waist-up or tighter. As planned, none of this architecture would be seen.</p>
<ul>
<li><strong>Behind the faces.</strong> A wider lens and deeper focus on chosen shots, so the round window, the curtain, the blade of light and the lattice stand behind each person. Every shot stays as you wrote it.</li>
<li><strong>Wides with no people.</strong> One for each world, placed where the sound already carries across a cut. This depends on whether "waist-up or tighter" is a rule of WCC #8 or your own choice.</li>
</ul>
</section>"""

NEXT = """<section class="next">
<h2>What follows the worlds</h2>
<p>Each step is asked for by itself.</p>
<ol>
<li>The playbook photograph: the Actor at twenty and the woman whispering in his ear, in the Solforiz theatre.</li>
<li>Hands and props: the ring and the brass horn; the crown on blue wool with Cael's wrapped hand; the key, the faders, the lamp, the mic grille.</li>
<li>First frames, from the kept cast and these rooms.</li>
<li>One short Kling 4.5 test with the new JSON prompt, then the takes.</li>
</ol>
</section>"""

CSS = """.sketch{display:block;width:100%;height:auto;border-radius:4px;border:1px solid var(--rule)}
.form{font:600 22px/1.15 var(--display);margin:0 0 6px}
</style>"""


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "out/sheet/worlds.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    total = CREDITS_EACH * len(WORLDS)
    page = cs.PAGE
    page = re.sub(r"<title>.*?</title>", "<title>Princes Without Kingdoms worlds</title>", page, count=1)
    page = re.sub(r'<meta name="claude:search" content=".*?">',
                  '<meta name="claude:search" content="The approval sheet for the four environment masters of the short '
                  'film Crownfall: Princes Without Kingdoms: Korvenia, Solforiz, Aethelgard and KWIND-15, each as one '
                  'monumental form with its one light, a diagram, its palette, settings and the exact image prompt '
                  'with a copy button. A production design package for an AI film.">', page, count=1)
    page = re.sub(r'<section class="next">.*?</section>', lambda m: NEXT, page, count=1, flags=re.S)
    page = page.replace("</style>", CSS, 1)
    for k, v in {"__H1__": "The four worlds, waiting for your go",
                 "__LEDE__": "Futuristic and ancient: one environment master for each room of the film, each built on "
                             "one pure form at colossal scale and lit by one light. Nothing has been generated.",
                 "__COST__": f"{total:g} of {BALANCE:g} credits", "__ASK__": ASK,
                 "__CARDS__": "\n".join(card(*w) for w in WORLDS)}.items():
        page = page.replace(k, v)
    out.write_text(page)
    print(out, f"{len(page) / 1024:.0f} KB")


if __name__ == "__main__":
    main()

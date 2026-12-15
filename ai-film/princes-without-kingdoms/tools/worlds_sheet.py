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
    '<defs><clipPath id="kw"><ellipse cx="168" cy="6" rx="76" ry="74"/></clipPath>'
    '<radialGradient id="kl"><stop offset="0" stop-color="#D79F58" stop-opacity=".8"/>'
    '<stop offset="1" stop-color="#D79F58" stop-opacity="0"/></radialGradient></defs>'
    '<rect width="210" height="90" fill="#160D0B"/>'
    '<ellipse cx="168" cy="6" rx="86" ry="82" fill="#38211D"/><ellipse cx="168" cy="6" rx="76" ry="74" fill="#1F1728"/>'
    '<g clip-path="url(#kw)"><path d="M92 90V70h12v-5h13v-6h10v5h14v-8h9v8h13v-5h12v6h14v-4h21v29z" fill="#0B070A"/></g>'
    '<circle cx="158" cy="38" r="8" fill="#08060A" stroke="#B9A9D8" stroke-width="1.1"/>'
    '<path d="M0 80h210v10H0z" fill="#120A09"/>'
    '<path d="M70 90l52-10h46l-24 10z" fill="#625078" opacity=".38"/>'
    '<circle cx="66" cy="62" r="20" fill="url(#kl)"/>'
    '<path d="M52 68h24v1.6H52zM62.5 69.600h3V84h-3z" fill="#98583D"/><circle cx="68" cy="65.600" r="1.600" fill="#F3D08A"/>'
    '<path d="M57 68l3-4h3l-1.500 4z" fill="#AF844D"/>'
    '<path d="M0 22h20q8 0 8 8v60H0z" fill="#070404"/><path d="M28 31v59" stroke="#D79F58" stroke-width="1" opacity=".7"/>'
    '<path d="M28 60h12v4H28z" fill="#070404"/><path d="M28 60h12" stroke="#E8D8BB" stroke-width="1.2" opacity=".8"/>')

SOLFORIZ = (
    '<defs><linearGradient id="sc" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#913A3D"/>'
    '<stop offset=".36" stop-color="#3A161B"/><stop offset="1" stop-color="#170D10"/></linearGradient>'
    '<linearGradient id="sr" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#633138"/>'
    '<stop offset=".3" stop-color="#2A161A"/><stop offset="1" stop-color="#170D10"/></linearGradient>'
    '<linearGradient id="sf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E9B869" stop-opacity=".75"/>'
    '<stop offset="1" stop-color="#AF844D" stop-opacity="0"/></linearGradient></defs>'
    '<rect width="210" height="90" fill="#150D10"/><rect x="150" width="60" height="90" fill="url(#sr)"/>'
    '<path d="M150 40h60M150 52h60M150 27h60" stroke="#E7DACA" stroke-width=".4" opacity=".3"/>'
    '<path d="M0 0h74v56L0 74z" fill="url(#sc)"/>'
    '<path d="M12 0v71M26 0v68M39 0v64.500M51 0v61.500M63 0v58.500" stroke="#170D10" stroke-width="1.100" opacity=".55"/>'
    '<path d="M0 74l74-18h76l60 34H0z" fill="#241713"/><path d="M0 74l74-18h14l62 34H0z" fill="url(#sf)"/>'
    '<rect x="74" y="20" width="12" height="36" fill="#0C0709"/>'
    '<path d="M75.500 26v28" stroke="#F6D592" stroke-width="1.600" stroke-dasharray="1.600 3.800"/>'
    '<path d="M78.500 55h7" stroke="#F6D592" stroke-width="1.200" stroke-dasharray="1.200 1.400"/>'
    '<path d="M176 58h34v2.400h-34zM184 60.400h3V90h-3z" fill="#AF844D"/><path d="M190 55.500h6V58h-6z" fill="#E7DACA"/>'
    '<path d="M154 68h17v2.400h-17zM156 70.400h2.400V90H156zM166.600 70.400H169V90h-2.400z" fill="#8A6A40"/>')

AETHELGARD = (
    '<defs><linearGradient id="ab" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#C9C2AD" stop-opacity=".8"/>'
    '<stop offset="1" stop-color="#707D80" stop-opacity=".1"/></linearGradient></defs>'
    '<rect width="210" height="90" fill="#0E1012"/><path d="M0 0h70v56H0z" fill="#13171A"/>'
    '<path d="M70 0h140v62H70z" fill="#101315"/><path d="M0 56h70l140 6v28H0z" fill="#14181A"/>'
    '<path d="M51 56h3.400L160 90H96z" fill="url(#ab)"/>'
    '<rect x="51.200" y="0" width="3" height="50" fill="#DCD6C4"/><rect x="50.400" y="50" width="4.600" height="6" fill="#91734F"/>'
    '<path d="M62 46v13M70 43v19M80 39v27M44 46v12M37 43v17M28 39v24" stroke="#37464F" stroke-width="1.500"/>'
    '<path d="M62 46v13M70 43v19M80 39v27M44 46v12M37 43v17M28 39v24" stroke="#9AA6A8" stroke-width=".4" transform="translate(-.9)"/>'
    '<path d="M126 70h30v8h-30z" fill="#707D80"/><path d="M135 67.800h11V70h-11z" fill="#37464F"/>'
    '<path d="M137.500 65.800h6v2h-6z" fill="#91734F"/>'
    '<path d="M160 58h3v20h10v3h-13z" fill="#4E5A5E"/>'
    '<rect x="182" y="0" width="22" height="90" fill="#1B2226"/><path d="M182 0v90" stroke="#9AA6A8" stroke-width=".8"/>'
    '<path d="M191 0v52" stroke="#C9C2AD" stroke-width="1.400" opacity=".4"/>')

KWIND = (
    '<defs><pattern id="kg" width="5" height="5" patternUnits="userSpaceOnUse">'
    '<path d="M0 0h5M0 0v5" stroke="#2C4741" stroke-width=".6" fill="none"/><circle r=".7" fill="#516960"/>'
    '<circle cx="5" r=".7" fill="#516960"/><circle cy="5" r=".7" fill="#516960"/><circle cx="5" cy="5" r=".7" fill="#516960"/></pattern>'
    '<linearGradient id="kf" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#0D181A" stop-opacity=".1"/>'
    '<stop offset=".55" stop-color="#0D181A" stop-opacity=".75"/><stop offset="1" stop-color="#070D0E"/></linearGradient>'
    '<radialGradient id="kh"><stop offset="0" stop-color="#9BAF9D" stop-opacity=".65"/>'
    '<stop offset="1" stop-color="#9BAF9D" stop-opacity="0"/></radialGradient></defs>'
    '<rect width="210" height="90" fill="#0D181A"/><rect width="210" height="60" fill="url(#kg)"/>'
    '<rect width="210" height="60" fill="url(#kf)"/>'
    '<path d="M0 60h210v30H0z" fill="#0A1415"/><path d="M0 60h210" stroke="#3A5A52" stroke-width="1"/>'
    '<path d="M70 66h70l30 24H40z" fill="#050A0B"/>'
    '<path d="M8 74h26M14 82h20M176 74h26M178 82h18" stroke="#9BAF9D" stroke-width="1.200" opacity=".3"/>'
    '<ellipse cx="105" cy="58" rx="46" ry="20" fill="url(#kh)"/>'
    '<path d="M99 44h12v2.400H99zM100.500 46.400h2V58h-2zM107.500 46.400h2V58h-2z" fill="#6F8A7E"/>'
    '<path d="M68 58h74v16H68z" fill="#1A2B28"/><path d="M68 58h74" stroke="#516960" stroke-width="1"/>'
    '<path d="M92 56.400h26V58H92z" fill="#CFE0CC"/>'
    '<path d="M128 58v-9" stroke="#516960" stroke-width="1"/><circle cx="128" cy="48" r="2" fill="#516960"/>')

# code, file, name, room, palette, sketch, sketch label, the form in one line, what is in it
WORLDS = [
    ("E01", "prompts/refs/ENV_korvenia.md", "Korvenia", "The Lover's listening room · eclipse",
     ["#38211D", "#98583D", "#D79F58", "#E8D8BB", "#625078"], KORVENIA,
     "A dark chair near at the left edge, a lamp on a table beyond it, and the lower curve of a round window too large for the frame, with the eclipse low inside it",
     "A circle",
     "A tall bare room of red-brown stone with one round window nine metres across, cut through a wall two metres "
     "thick. Seen from beside her chair, at an angle: the chair near and dark, then the lamp, then the violet light "
     "on the floor, then the window, too large for the frame, with the eclipse low inside it."),
    ("E02", "prompts/refs/ENV_solforiz.md", "Solforiz", "The theatre wing · evening",
     ["#201519", "#633138", "#913A3D", "#AF844D", "#E7DACA"], SOLFORIZ,
     "A red curtain rising out of the frame at the left, a gap with a ladder of small lamps and footlights, empty lit boards, and a table and an empty stool near at the right edge",
     "A curtain",
     "A theatre cut into a cliff of banded mineral rock. In the wing, one fall of red velvet so tall its top is "
     "never seen. Seen from beside his table: table and stool near at the extreme right, the left two thirds empty "
     "boards, lit from the stage side by the footlights and a ladder of small brass lamps."),
    ("E03", "prompts/refs/ENV_aethelgard.md", "Aethelgard", "Cael's audience chamber · dusk",
     ["#171A1C", "#37464F", "#707D80", "#91734F", "#C9C2AD"], AETHELGARD,
     "A black hall seen at an angle: a sheet of smoked glass near at the right edge, a table with a crown and an empty chair, and far off at the left a thin blade of pale light with a bronze door at its foot",
     "A blade of light",
     "A hall cut straight into the mountain, forty metres high, with one opening: a slot the full height of the "
     "far wall, the bronze door at its foot. Seen from beside his chair: smoked glass near at the right, the crown "
     "on blue wool, and the blade of light far away in the left third. No fire."),
    ("E04", "prompts/refs/ENV_kwind15.md", "KWIND-15", "The relay room · night",
     ["#0D181A", "#203531", "#516960", "#9BAF9D", "#C48142"], KWIND,
     "A wide green-lit desk near the camera with an empty stool centred behind it on a dark floor panel, and far behind them a wall of copper lattice filling the frame",
     "A grid",
     "The hollow core of a relay tower: a drum of copper lattice fifty metres across, a rivet at every crossing, "
     "rising out of sight. Seen square-on from four metres, as your bible asks: his desk near, the stool centred "
     "on a dark floor panel, lit only by one pane of green glass."),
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
<li><strong>The cameras have moved since you last saw this page.</strong> You sent me to the StillsLab frames in your bible; I opened 374 of them. Three of my four views were square-on, centred and far back, which is the staging you once rejected in a wide as a toy. Each camera now stands inside the room beside the empty seat, at a seated eye height, with something dark and near at one edge and the great form too large for the frame.</li>
<li><strong>KWIND-15 stays square-on,</strong> because your bible says "Keep that axis", but from four metres, not twenty.</li>
<li><strong>Three small things are new,</strong> each from a frame your bible points to: in Solforiz a ladder of small brass lamps beside the footlights; in Aethelgard one sheet of smoked glass beside Cael's chair, for his reflection, and a bare wall behind it; in KWIND-15 a dark floor panel under the desk.</li>
<li><strong>They are places, not shots.</strong> No people. One empty seat in each gives the scale. Every shot set in a room then takes its background, materials and light from that room's still.</li>
<li><strong>Each world's form is my invention,</strong> from one line of your lore and the bible's shot notes: a circle, a curtain, a blade of light, a grid. Tell me what you see instead and I rewrite it before anything is made.</li>
<li><strong>No picture is attached to any of them.</strong> No image from your PDFs, and none of your three pictures: I studied those for scale, darkness and one hard light, and copied nothing.</li>
<li><strong>Each prompt states its one light first</strong> and says what the light is not, because the casting stills came back with the model's own light.</li>
<li><strong>The prompts are your environment template,</strong> filled in, about 11,000 characters each. That is longer than anything tried on this model so far.</li>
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
    for k, v in {"__H1__": "The four worlds, moved after your frames",
                 "__LEDE__": "Futuristic and ancient: one environment master for each room of the film, each built on "
                             "one pure form at colossal scale and lit by one light. Re-staged after the StillsLab study. Nothing has been generated.",
                 "__COST__": f"{total:g} of {BALANCE:g} credits", "__ASK__": ASK,
                 "__CARDS__": "\n".join(card(*w) for w in WORLDS)}.items():
        page = page.replace(k, v)
    out.write_text(page)
    print(out, f"{len(page) / 1024:.0f} KB")


if __name__ == "__main__":
    main()

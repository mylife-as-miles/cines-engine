"""Builds pop-test/kit/pop_world.js (POPW) from the pre-Ep01 kit plus the Brain Dose Ep01 additions.

    python3 build.py            # writes the kit
    python3 build.py --check    # also re-renders SHEET_world (3 variants) and pixel-compares them to baseline/

Sources (all next to this file):
  pop_world.base.js   the kit before any Ep01 addition (do not edit; it is the compare base)
  ep01_block.js       the Ep01 code, inserted just before `const POPW = Object.assign({`
  ep01_doc.txt        the Ep01 API doc, appended to the kit's header comment
Every edit is additive: the patches below must each match exactly once.
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.normpath(os.path.join(HERE, '../../../../pop-test/kit/pop_world.js'))
SHEET = os.path.normpath(os.path.join(HERE, '../../../../pop-test/src/SHEET_world.html'))

src = open(os.path.join(HERE, 'pop_world.base.js')).read()
block = open(os.path.join(HERE, 'ep01_block.js')).read()
doc = open(os.path.join(HERE, 'ep01_doc.txt')).read()


def rep(a, b):
    global src
    assert src.count(a) == 1, (a[:70], src.count(a))
    src = src.replace(a, b)


EPC = "    shoe: '#F8CC00', shoeShade: '#E0B000', worn: '#7D6B5D', wornShade: '#5C4E44', wornSole: '#4F443C',   // Ep01: the yellow shoes (Look, final), the battered pair (= POPP Sam's)\n"
rep("    peach: '#FFB48A', mint: '#9FE3C8',\n  };", "    peach: '#FFB48A', mint: '#9FE3C8',\n" + EPC + "  };")
rep("      peach: '#E2A47F', mint: '#A9C9B5',\n    }),", "      peach: '#E2A47F', mint: '#A9C9B5',\n  " + EPC + "    }),")
rep("      const F = { k, x, y, lw: lwOut / k,", "      const PW = o.portrait && def.portrait ? H : W, PH = o.portrait && def.portrait ? W : H;   // portrait: 9:16 re-staging (places that support it)\n      const F = { k, x, y, lw: lwOut / k,")
rep("if (o.clip !== false) { gg.beginPath(); gg.rect(0, 0, W, H); gg.clip(); }", "if (o.clip !== false) { gg.beginPath(); gg.rect(0, 0, PW, PH); gg.clip(); }")
rep("if (o.fill !== false) { g.fillStyle = F.bg; g.fillRect(0, 0, W, H); }", "if (o.fill !== false) { g.fillStyle = F.bg; g.fillRect(0, 0, PW, PH); }")
rep("if (q.boost != null) q.boost *= k; return q; };", "if (q.boost != null) q.boost *= k; if (q.scale != null) q.scale *= k; return q; };")
rep("  const POPW = Object.assign({\n", block + "\n  const POPW = Object.assign({\n")
rep("  POPW.SCRIPT_FONT = `200px \"${FONT.script}\"`;\n",
    "  POPW.SCRIPT_FONT = `200px \"${FONT.script}\"`;\n"
    "  Object.assign(POPW, { sign, loadEp01Fonts, foldPanels, floorPlan, standIn, frameOn, cardPass, boxSnap, popOpen, cushionShape, stackItem, lapStack, EP01 });   // Brain Dose Ep01\n")
rep(" */\n(function (root) {", doc + " */\n(function (root) {")
open(KIT, 'w').write(src)
print('built', KIT, len(src))

if '--check' in sys.argv:
    from PIL import Image, ImageChops
    out = os.path.join(HERE, 'baseline', 'now')
    os.makedirs(out, exist_ok=True)
    runs = [('sheet_world', '', 1800), ('sheet_top', '?sheet=top&palette=editorial', 1430), ('sheet_ed', '?palette=editorial', 1660)]
    bad = 0
    for name, q, h in runs:
        png = os.path.join(out, name + '.png')
        subprocess.run(['node', os.path.join(HERE, 'shoot_q.js'), SHEET + q, png, '1920', str(h)], check=True)
        a = Image.open(os.path.join(HERE, 'baseline', name + '.png')).convert('RGB')
        b = Image.open(png).convert('RGB')
        n = sum(1 for p in ImageChops.difference(a, b).getdata() if p != (0, 0, 0)) if a.size == b.size else -1
        print(name, 'differing px:', n)
        bad += n != 0
    sys.exit(1 if bad else 0)

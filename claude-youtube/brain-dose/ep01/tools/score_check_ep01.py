#!/usr/bin/env python3
"""Listen to the pilot's Lyria takes: pop-test/tools/score_check.py (imported) with this folder's paths and descriptions.

    /home/user/leonxlnx/earshot/.venv/bin/python tools/score_check_ep01.py [E1 E2]   -> audio/score/check.json

Every 2.5 s window: AudioSet voice labels and a forced choice between the instrumental description and the same with a
voice; tempo, beats, key, tuning, isolated hits; earshot's best 4 s window for the take's character and its ending.
"""
import os, sys

EP01 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.normpath(os.path.join(EP01, '..', '..', 'pop-test', 'tools')))
import score_check as sc   # noqa: E402

sc.ROOT = EP01
sc.D = os.path.join(EP01, 'audio', 'score')
sc.BY_TAKE = {
    'E1': {'instr': 'instrumental Baroque chamber music: a string quartet and a harpsichord, no voice',
           'alts': ['a choir singing over strings', 'an opera singer with a string quartet', 'a man humming over strings', 'a woman singing over a harpsichord'],
           'groove': 'a stately, pompous Baroque minuet for string quartet and harpsichord',
           'ending': 'a chamber ensemble ending on a final chord', 'start_bpm': 76},
    'E2': {'instr': 'instrumental chamber music: a solo cello, a soft piano and pizzicato strings, no voice',
           'alts': ['a woman singing over a cello and piano', 'a man humming over a piano', 'a choir singing softly', 'a lullaby sung over a piano'],
           'groove': 'a tender, warm cello melody over a soft piano',
           'ending': 'a cello and piano ending on a quiet final chord that rings out', 'start_bpm': 76},
    'R1': {'instr': 'instrumental chamber pop: a felt piano, pizzicato strings, an upright bass and a clarinet, no voice',
           'alts': ['a woman singing over a piano and strings', 'a man humming over a piano', 'a choir singing over a piano', 'a crooner singing a light song'],
           'groove': 'warm, lightly comic chamber pop with piano and pizzicato strings',
           'ending': 'a small chamber band ending on a soft final chord', 'start_bpm': 92},
    'R2': {'instr': 'instrumental plucked music: pizzicato strings, a harp and a marimba, no voice',
           'alts': ['a woman singing over a harp', 'a man humming over pizzicato strings', 'a choir chanting over a marimba', 'a child singing over a harp'],
           'groove': 'a restrained, curious plucked ostinato of pizzicato strings, harp and marimba',
           'ending': 'plucked strings ending on a single plucked note', 'start_bpm': 100},
    'R3': {'instr': 'instrumental café music: a nylon-string guitar, an upright bass and brushed drums, no voice',
           'alts': ['a woman singing softly over a guitar', 'a man singing over a guitar', 'a choir singing over a guitar', 'a jazz singer scatting over a guitar'],
           'groove': 'soft, easygoing café music: a nylon-string guitar, upright bass and brushes',
           'ending': 'a guitar trio ending on a soft final chord', 'start_bpm': 96},
    'R4': {'instr': 'instrumental lounge music: a harp, a celesta, a vibraphone and a soft pad, no voice',
           'alts': ['a woman singing dreamily over a harp', 'a man humming over a vibraphone', 'a choir singing ooh over a pad', 'a lullaby sung over a celesta'],
           'groove': 'serene, smug, floating lounge music with harp, celesta and vibraphone',
           'ending': 'a harp and vibraphone ending on a soft chord', 'start_bpm': 72},
    'R5': {'instr': 'instrumental Baroque music: a solo harpsichord and a single violin, no voice',
           'alts': ['a soprano singing over a harpsichord', 'a man humming over a violin', 'a choir singing in a large hall', 'a woman singing over a violin'],
           'groove': 'a sparse, poised Baroque minuet for harpsichord and violin in a vast hall',
           'ending': 'a harpsichord and violin ending on an open chord that rings out in a hall', 'start_bpm': 76},
}

if __name__ == '__main__':
    sc.main()

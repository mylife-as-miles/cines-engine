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
}

if __name__ == '__main__':
    sc.main()

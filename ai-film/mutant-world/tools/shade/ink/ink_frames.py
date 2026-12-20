"""Ink impact frames for the grade-3 smear stretches of Mutant World master v2.

FRAMES: every frame index this replaces -- only the true impact bursts (see IMPACT: per stretch
the inked frames and a one-line reason).  The rest of each grade-3 stretch is left to the main look.
apply(idx, rgb) -> rgb: rgb is the master frame idx (uint8 1080x1920x3); returns the ink frame
(rgb unchanged for a frame not in FRAMES).

The set is a two-tone ink drawing (paper 200,196,210 / ink 16,12,22) built from straight
structural shapes; the figures are cel-painted from the source's own colour with an ink contour
and a paper rim; Lucy's red jacket (160,22,30) is the only spot colour.  At the hit itself
(IMPACT flash drawings) the figures go solid ink with red and a paper rim: a notan flash.
Held drawings stay held: a frame that holds an earlier drawing (frames.drawing_id, or the
hand-picked twos) gets that drawing's ink frame, moved with the camera (ECC affine between the
two master frames), so a hold never boils.  Each inked run starts on its own drawing.
Speed lines are seeded with the drawing id.  Deterministic.
"""
import os, sys
import numpy as np, cv2
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'framefix', 'lib'))
import frames
import ink_engine as E

cv2.setNumThreads(1)

# ---------------------------------------------------------------- stretch configs
S = []
_SPD = dict(angle='auto', n=14, w=(3, 7), clear=40, coh=0.08)   # ruled speed lines along the whip


def ell(cx, cy, rx, ry, n=12):
    """A hand-placed ellipse as a zone polygon (head and hand zones)."""
    t = np.arange(n) * 2 * np.pi / n
    return [float(v) for xy in zip(cx + rx * np.cos(t), cy + ry * np.sin(t)) for v in xy]


def stretch(a, b, **kw):
    c = dict(E.DEFAULTS); c['amin'] = dict(E.DEFAULTS['amin'])
    for k, v in kw.items():
        if k == 'amin':
            c['amin'].update(v)
        else:
            c[k] = v
    c['a'], c['b'] = a, b
    S.append(c)
    return c

# 2336-2342  Gaku catches the oil leg, camera rolls: sky paper, bridge ink, grass paper
stretch(2336, 2342, speed=_SPD,
    centres=[[34.0, 140.5, 119.1], [49.0, 143.2, 132.2], [57.9, 141.9, 117.9], [66.7, 146.3, 135.9],
             [81.1, 154.3, 144.2], [81.6, 144.3, 117.1], [101.7, 152.9, 146.1], [107.6, 148.0, 78.2],
             [123.3, 154.7, 150.6], [124.8, 147.5, 81.8], [143.0, 147.3, 88.7], [158.1, 153.2, 152.6],
             [159.5, 148.8, 95.7], [198.7, 149.7, 131.7]],
    cmap={0: ('DK', 'SI'), 1: ('DK', 'SP'), 2: ('DK', 'SI'), 3: ('SK', 'SP'), 4: ('SK', 'SP'), 5: ('DK', 'SI'),
          6: ('SK', 'SP'), 7: 'SP', 8: ('SK', 'SP'), 9: 'SP', 10: 'SP', 11: ('SK', 'SP'), 12: 'SP', 13: 'SP'},
    red=dict(h=(168, 8), s=115, v=50, ab=13),
    shadow=38, skin_ab=-6, blue=dict(L=90, b=125, a=146),
    build=dict(base='paper', n=6, amin=1500, rect=0.6, open=4, split=6, rect_only=False,
               persp=dict(n=2, w=4, len=0.3)),
    solid=5, rim=4,
    zones=dict(F={
        2336: [[240,944, 304,800, 368,560, 512,480, 512,368, 640,240, 800,144, 896,96, 1040,112, 1104,64, 1216,64,
                1248,320, 1232,528, 1440,672, 1600,704, 1616,752, 1360,832, 1440,960, 1440,1040, 1024,1056, 960,1080,
                592,1080, 544,1024, 384,976]],
        2337: [[380,30, 600,60, 900,150, 1080,40, 1250,50, 1280,300, 1500,320, 1700,420, 1700,650, 1500,800,
                1300,950, 1100,1080, 500,1080, 520,800, 560,600, 600,420, 560,250, 380,180, 360,80]],
        2338: [[380,100, 700,60, 880,170, 1160,170, 1230,380, 1560,420, 1580,780, 1450,760, 1400,830, 1460,1080,
                750,1080, 720,900, 700,700, 620,600, 540,420, 420,330, 360,200]],
        2339: [[400,300, 640,240, 960,230, 1000,120, 1300,60, 1700,140, 1700,260, 1400,230, 1300,330, 1350,650,
                1420,850, 1500,1080, 760,1080, 700,900, 600,900, 420,640]],
        2340: [[480,620, 600,330, 700,0, 1500,0, 1650,250, 1700,450, 1700,700, 1650,980, 1250,1000, 950,800,
                700,760, 500,760]],
        2341: [[500,600, 530,350, 560,30, 1920,0, 1920,420, 1600,560, 1440,640, 1300,800, 1100,880, 760,860,
                620,800]],
        2342: [[420,500, 400,300, 560,20, 1920,0, 1920,330, 1500,420, 1300,560, 1250,820, 1000,900, 700,900,
                500,850]],
    }),
)

# 2470-2473  shoulder drive, wide field: sky paper, field ink, figures ink silhouettes, Lucy red
stretch(2470, 2473,
    centres=[[34.3, 135.5, 136.6], [56.6, 140.9, 142.9], [68.2, 142.2, 124.7], [82.2, 146.3, 147.3],
             [103.3, 150.2, 151.4], [109.8, 147.1, 78.8], [131.4, 153.5, 153.9], [131.6, 144.7, 84.8],
             [150.9, 144.2, 93.4], [160.6, 153.1, 155.4], [169.1, 146.2, 103.0], [184.3, 150.3, 117.8],
             [200.8, 148.7, 128.5], [215.1, 141.5, 143.8]],
    cmap_over={0: 'SI', 1: 'SI', 2: ('DK', 'SI'), 3: 'SI', 4: ('SK', 'SI')},
    skin='ink', shadow=None, white=None,
    red=dict(h=(165, 10), s=110, v=50, ab=16),
    zmaps={'GR': {'SK': 'SI', 'WH': 'SI'}},
    amin=dict(LR=30, DK=40, SK=40),
    speed=dict(angle=180, n=7, w=(4, 9), clear=40),
    build=dict(base='paper', n=5, amin=1500, rect=0.6, open=4, split=6, rect_only=False, hull=False, eps=0.006),
    solid=5, rim=4,
    zones=dict(F={
        2470: [[210,470, 480,440, 700,480, 960,470, 1200,440, 1700,470, 1820,520, 1820,800, 1500,830, 1200,830,
                950,860, 220,860]],
        2473: [[270,440, 540,420, 760,450, 1000,460, 1110,480, 1750,470, 1870,520, 1870,800, 1500,830, 1200,840,
                1000,870, 280,870]],
    }, GR={2470: [[0,800, 1920,800, 1920,1080, 0,1080]]}),
)

# 2489-2496  shoulder flash and release: Lucy flies left into the building; same field language
stretch(2489, 2496,
    centres=[[35.5, 136.0, 138.4], [40.0, 135.2, 122.5], [56.8, 141.1, 142.9], [67.3, 141.6, 127.0],
             [81.8, 146.6, 144.7], [104.7, 151.4, 151.4], [111.6, 147.3, 80.4], [133.8, 154.4, 152.8],
             [137.6, 144.5, 88.5], [160.9, 144.3, 99.2], [163.1, 153.9, 155.2], [179.5, 148.2, 112.9],
             [196.9, 149.2, 125.2], [213.9, 143.2, 140.6]],
    cmap_over={0: 'SI', 1: ('DK', 'SI'), 2: 'SI', 3: ('DK', 'SI'), 4: 'SI', 5: ('SK', 'SI')},
    skin='ink', shadow=None, white=None,
    red=dict(h=(165, 10), s=110, v=50, ab=16),
    zmaps={'GR': {'SK': 'SI', 'WH': 'SI'}, 'SKY': {'SI': 'SP'}},
    amin=dict(LR=30, DK=40, SK=40),
    speed=dict(angle=180, n=8, w=(4, 9), clear=40),
    build=dict(base='paper', n=5, amin=1500, rect=0.6, open=4, split=6, rect_only=False, hull=False, eps=0.006),
    solid=5, rim=4,
    zones=dict(F={
        2489: [[300,430, 1500,440, 1500,620, 1820,640, 1820,820, 1200,860, 300,860]],
        2492: [[420,440, 1700,480, 1760,720, 1300,860, 420,860]],
        2494: [[470,430, 1300,450, 1600,480, 1600,860, 1200,860, 900,800, 470,800]],
        2496: [[600,450, 1250,450, 1650,480, 1920,470, 1920,920, 1600,920, 1200,760, 600,760]],
    }, GR={2489: [[0,790, 1920,790, 1920,1080, 0,1080]]}, SKY={2489: [[450,0, 1920,0, 1920,420, 450,420]]}),
)

# 2714-2721  turn below the rail: Gaku above, Lucy below, rail ties, blue sky
stretch(2714, 2721, speed=_SPD,
    centres=[[25.1, 135.6, 122.9], [35.1, 136.7, 119.1], [49.3, 138.5, 123.0], [50.7, 154.0, 136.4],
             [61.8, 142.4, 109.9], [79.9, 152.7, 136.5], [86.8, 144.6, 100.3], [100.0, 146.8, 81.8],
             [111.8, 145.1, 85.6], [114.8, 145.1, 135.0], [127.7, 143.4, 87.6], [143.2, 143.3, 94.1],
             [150.3, 143.4, 142.1], [213.5, 135.1, 142.2]],
    cmap={0: 'DK', 1: 'DK', 2: ('DK', 'SI'), 3: 'LR', 4: 'DK', 5: 'SK', 6: 'SP', 7: 'SP', 8: 'SP', 9: 'SK',
          10: 'SP', 11: 'SP', 12: 'SK', 13: 'WH'},
    shadow=40, blue=dict(L=90, b=125, a=146),
    red=dict(h=(168, 8), s=115, v=50, ab=13),
    set_eps=3.5, set_open=4, set_close=7, amin=dict(SI=1500),
    solid=5, rim=4,
    zones=dict(F={
        2714: [[864,90, 1000,90, 1010,228, 1116,234, 1272,250, 1390,280, 1400,370, 1310,420, 1490,460, 1600,490,
                1590,545, 1500,610, 1344,672, 1260,720, 1150,680, 990,630, 960,840, 930,970, 860,1040, 720,1080,
                540,1080, 500,960, 500,840, 450,590, 580,560, 625,500, 670,360, 770,228]],
        2715: [[620,0, 1130,0, 1180,150, 1420,100, 1650,90, 1680,300, 1600,420, 1680,600, 1560,640, 1350,600,
                1280,700, 1260,830, 1100,850, 960,940, 900,1000, 700,1000, 650,900, 500,860, 330,860, 220,700,
                200,400, 220,280, 330,280, 520,420, 600,300, 650,150]],
        2716: [[600,0, 1420,0, 1420,140, 1640,180, 1700,560, 1620,760, 1600,830, 1530,900, 1409,860, 1362,820,
                1173,760, 1079,880, 1056,935, 962,948, 891,935, 872,894, 868,830, 844,815, 703,756, 562,700,
                480,680, 350,645, 160,565, 140,200, 330,180, 560,170]],
        2717: [[480,0, 1150,0, 1250,40, 1400,60, 1420,230, 1250,330, 1300,450, 1560,440, 1640,520, 1560,600,
                1480,700, 1450,880, 1250,920, 1150,1000, 1000,980, 900,940, 780,960, 640,900, 560,800, 450,720,
                400,480, 330,380, 320,280, 520,250, 500,120]],
        2718: [[440,0, 1560,0, 1560,300, 1480,480, 1420,700, 1400,950, 1250,1000, 1100,980, 950,1080, 500,1080,
                380,950, 330,700, 340,400, 380,200]],
        2719: [[250,0, 1450,0, 1450,250, 1400,500, 1300,700, 1200,800, 1050,1080, 450,1080, 430,700, 560,640,
                400,560, 230,450, 150,250, 150,60]],
        2720: [[430,60, 850,0, 1350,0, 1700,80, 1720,200, 1400,280, 1350,500, 1520,620, 1560,800, 1520,1080,
                900,1080, 850,950, 700,1000, 520,880, 480,620, 380,500, 430,300]],
        2721: [[50,100, 700,150, 1200,230, 1600,220, 1880,400, 1900,1080, 600,1080, 600,800, 450,700, 100,700,
                30,400]],
    }),
)

# 2557-2595  Lucy through the tram: red body outside goes ink, seats go ink, window light paper,
#            Lucy keeps her red; F follows her body only, so no seat ever turns red
stretch(2557, 2595, twos=[2557, 2559, 2560, 2561, 2563, 2565, 2567, 2569, 2571, 2573, 2576, 2579, 2581, 2583,
                          2585, 2587, 2589, 2591, 2593, 2595],
    speed=dict(angle='auto', n=16, w=(3, 7), clear=40, coh=0.08),
    centres=[[26.2, 134.5, 130.5], [35.0, 140.2, 116.5], [40.2, 135.8, 133.4], [54.6, 150.0, 139.7],
             [54.8, 134.5, 133.2], [68.4, 136.4, 134.6], [72.1, 162.3, 148.6], [82.3, 137.6, 135.9],
             [97.4, 139.1, 137.4], [113.3, 140.0, 138.3], [126.8, 146.2, 99.5], [131.3, 141.7, 139.5],
             [152.1, 144.5, 140.4], [156.4, 146.1, 114.8], [177.5, 147.3, 134.9], [209.0, 143.0, 135.1]],
    cmap_over={0: ('DK', 'SI'), 1: ('DK', 'SI'), 2: 'SI', 3: 'SI', 4: 'SI', 5: 'SI', 6: 'SI', 7: 'SI', 8: 'SI', 12: 'SP'},
    red=dict(h=(168, 8), s=115, v=50, ab=13),
    shadow=40,
    build=dict(base='ink', n=10, amin=800, rect=0.6, open=5, split=6, rect_only=False,
               poles=dict(n=4, w=14, len=0.33, tilt=22, sep=70), persp=dict(n=3, w=4, len=0.22)),
    
    solid=7, skin='ink', rim=4,
    amin=dict(SI=2500, LR=120, SK=200, DK=200),
    blue=dict(L=100, b=125, a=142), oil=dict(ab=30, a=142, L=120), white=dict(L=135, a=14, b=(126, 160)),
    zmaps={'H': {'SI': 'DK', 'SP': 'SK'}},
    zones=dict(H={
        2560: [ell(950, 225, 65, 70)], 2561: [ell(1020, 135, 65, 70)], 2563: [ell(960, 180, 65, 70)],
        2564: [ell(1110, 280, 85, 105)], 2565: [ell(1050, 240, 65, 75)], 2567: [], 2584: [],
        2585: [ell(1215, 290, 50, 55)], 2587: [ell(1380, 225, 55, 60)], 2588: [ell(1230, 180, 75, 80)],
        2589: [ell(810, 355, 100, 100)], 2591: [],
    }, F={
        2557: [[680,250, 1180,250, 1180,800, 680,800]],
        2558: [[600,200, 1250,200, 1250,850, 600,850]],
        2559: [[600,150, 1300,150, 1300,720, 750,720, 600,500]],
        2560: [[780,120, 1600,120, 1600,450, 1450,480, 1450,700, 1420,850, 1180,850, 1100,700, 950,640, 880,520,
                780,450]],
        2561: [[700,60, 1100,60, 1920,150, 1920,380, 1400,400, 1420,760, 1200,800, 950,760, 880,560, 700,620]],
        2563: [[300,60, 1860,60, 1860,360, 1300,400, 1300,850, 800,850, 750,600, 300,360]],
        2564: [[150,60, 1800,60, 1800,350, 1300,400, 1300,760, 1000,760, 650,700, 600,450, 150,300]],
        2565: [[600,100, 1300,100, 1800,200, 1800,560, 1350,600, 1300,860, 750,860, 600,500]],
        2567: [[400,60, 1900,60, 1900,520, 1000,520, 950,700, 600,700, 400,450]],
        2568: [[350,60, 1300,60, 1300,400, 950,450, 950,650, 650,650, 350,400]],
        2569: [[350,60, 1300,60, 1300,400, 900,450, 900,700, 500,700, 350,400]],
        2570: [[350,60, 1100,60, 1100,400, 900,450, 900,650, 550,650, 350,400]],
        2571: [[400,60, 1100,60, 1100,400, 850,600, 500,600, 400,400]],
        2573: [[400,60, 1050,60, 1050,500, 800,700, 450,500]],
        2574: [[450,60, 1000,60, 1000,500, 800,760, 550,760, 450,450]],
        2576: [[450,60, 1050,60, 1050,500, 850,780, 500,780, 450,450]],
        2577: [[450,60, 1050,60, 1050,520, 800,750, 500,750, 450,450]],
        2579: [[550,120, 1050,120, 1050,560, 600,560]],
        2580: [[600,60, 1200,60, 1200,550, 600,550]],
        2581: [[700,120, 1200,120, 1200,600, 700,600]],
        2583: [[800,120, 1350,120, 1350,620, 800,620]],
        2584: [[700,250, 1500,250, 1500,620, 700,620]],
        2585: [[700,200, 1450,200, 1450,560, 1350,800, 1150,800, 1100,560, 700,520]],
        2587: [[600,150, 1550,150, 1650,500, 1650,820, 1300,820, 1200,560, 600,560]],
        2588: [[550,300, 1050,150, 1100,60, 1800,60, 1900,500, 1900,820, 1300,820, 1100,620, 550,620]],
        2589: [[450,60, 1100,30, 1400,250, 1900,350, 1900,700, 1600,820, 1300,760, 1100,700, 450,620]],
        2591: [[380,30, 1100,30, 1100,350, 1450,550, 1450,720, 900,760, 600,600, 380,500]],
        2592: [[380,150, 1150,150, 1150,620, 380,620]],
        2593: [[400,180, 1050,180, 1050,750, 400,750]],
        2594: [[400,250, 1100,250, 1100,860, 400,860]],
        2595: [[550,250, 1150,250, 1150,750, 550,750]],
    }),
)

# 2370-2375  Gaku on the bridge beam, Lucy and her oil legs against the sky: sky paper, beams ink planes
stretch(2370, 2375, speed=_SPD,
    centres=[[42.5, 143.5, 108.8], [46.4, 140.4, 135.2], [60.6, 141.2, 120.0], [69.1, 147.5, 138.3],
             [81.3, 143.5, 119.6], [93.9, 151.7, 144.6], [94.7, 150.2, 78.3], [111.9, 149.1, 77.5],
             [120.4, 154.4, 149.7], [132.8, 147.8, 83.1], [155.3, 146.9, 91.9], [157.4, 154.7, 154.9],
             [180.4, 151.2, 141.6], [204.3, 150.0, 130.2]],
    red=dict(h=(168, 8), s=115, v=50, ab=13), shadow=38,
    skin_ab=-6,
    blue=dict(L=90, b=125, a=146),
    build=dict(base='paper', n=6, amin=1500, rect=0.6, open=4, split=6, rect_only=False,
               persp=dict(n=2, w=4, len=0.3)),
    solid=5, rim=4,
    zones=dict(F={
        2370: [[600,60, 1100,60, 1150,400, 1550,500, 1500,1000, 900,1000, 650,800, 650,500]],
        2372: [[350,0, 700,0, 1100,150, 1650,150, 1700,700, 1500,980, 1050,980, 900,780, 550,450, 350,350]],
        2374: [[380,0, 1000,0, 1300,60, 1700,100, 1750,700, 1300,750, 1000,700, 700,900, 380,900]],
        2375: [[400,400, 700,200, 1000,250, 1050,60, 1700,60, 1700,600, 1250,650, 1000,620, 900,900, 450,900]],
    }),
)

# 2426-2439  whip pan along the fence net to Gaku's punch: sky paper, net poles ink planes, the mesh
#            only as a few ruled strands (never the mesh texture)
stretch(2426, 2439, twos=[2426, 2428, 2430, 2432, 2434, 2436, 2438],
    speed=dict(angle='auto', n=16, w=(3, 7), clear=40, coh=0.08),
    centres=[[40.3, 141.4, 123.7], [61.0, 141.0, 111.6], [70.1, 146.2, 140.2], [91.2, 142.5, 123.9],
             [92.4, 149.4, 77.1], [108.0, 152.2, 150.9], [110.8, 146.4, 78.7], [128.5, 145.0, 120.8],
             [133.4, 143.3, 83.7], [156.0, 142.9, 92.9], [158.4, 153.1, 156.0], [175.4, 146.5, 105.5],
             [196.0, 149.1, 119.2], [213.0, 144.5, 137.6]],
    red=dict(h=(168, 8), s=115, v=50, ab=13), shadow=38,
    skin_ab=-6,
    blue=dict(L=90, b=125, a=146),
    build=dict(base='paper', n=5, amin=2500, rect=0.6, open=6, split=8, rect_only=False,
               persp=dict(n=3, w=4, len=0.3)),
    solid=5, rim=4,
    lines=dict(k=9, t=40, t_dark=40, amin=120),
    zones=dict(F={
        2426: [[250,200, 1100,200, 1100,1080, 300,1080]],
        2427: [[700,150, 1400,150, 1400,1080, 750,1080]],
        2428: [[1000,100, 1800,100, 1800,1080, 1050,1080]],
        2429: [], 2433: [],
        2435: [[200,0, 1050,0, 1050,600, 700,800, 750,1080, 300,1080, 200,600]],
        2436: [[0,0, 1150,0, 1150,620, 1150,1080, 700,1080, 500,900, 0,900]],
        2437: [[0,300, 400,250, 400,60, 1350,60, 1400,400, 1500,600, 1500,1000, 900,1000, 700,850, 0,850]],
        2438: [[150,500, 400,350, 450,60, 1400,100, 1400,300, 1920,400, 1920,900, 1100,900, 850,1000, 150,1000]],
        2439: [[350,600, 600,300, 700,60, 1400,60, 1400,300, 1920,350, 1920,800, 1100,800, 1000,1000, 350,1000]],
    }, GR={2435: [], 2436: [[0,700, 600,820, 600,1080, 0,1080]], 2438: [[0,560, 700,1080, 0,1080], [700,880, 1920,820, 1920,1080, 700,1080]],
           2439: [[0,700, 450,1080, 0,1080], [1000,860, 1920,800, 1920,1080, 1000,1080]]}),
    zmaps={'GR': {'SK': 'SI', 'SP': 'SI', 'WH': 'SI'}},
)

# 2693-2702  Gaku falls past the rail ties: sky paper, the ties are already ruled shapes -> straight ink
stretch(2693, 2702,
    centres=[[19.0, 132.4, 124.4], [27.3, 134.4, 124.1], [38.4, 136.6, 124.6], [39.1, 136.5, 115.9],
             [50.1, 137.2, 123.0], [62.3, 139.1, 122.1], [83.9, 142.1, 127.3], [99.4, 143.7, 100.5],
             [103.4, 146.4, 82.7], [104.9, 149.8, 145.1], [118.3, 144.1, 83.1], [128.8, 142.3, 86.2],
             [135.2, 150.7, 150.8], [137.8, 141.9, 94.4]],
    red=dict(h=(168, 8), s=115, v=50, ab=13), shadow=38,
    blue=dict(L=90, b=125, a=146),
    set_eps=3.5, set_open=4, set_close=7, amin=dict(SI=1500),
    solid=5, rim=4,
    zones=dict(F={
        2693: [[600,150, 900,120, 1200,150, 1400,500, 1400,900, 1000,900, 600,800, 550,450]],
        2696: [[550,200, 1000,200, 1450,250, 1450,500, 1450,700, 1000,700, 550,650, 500,400]],
        2699: [[600,120, 1000,120, 1450,150, 1450,560, 1050,600, 1000,900, 650,900, 580,500]],
        2702: [[600,0, 1100,0, 1550,0, 1550,520, 900,520, 880,900, 500,900, 500,450]],
    }),
)

# 2750-2752  Gaku and Lucy fill the frame against the sky: sky paper
stretch(2750, 2752, speed=_SPD,
    centres=[[37.1, 135.9, 124.2], [52.7, 136.9, 115.3], [58.9, 142.0, 132.7], [78.1, 156.6, 141.4],
             [111.5, 148.1, 81.9], [111.6, 152.3, 142.4], [132.7, 145.6, 85.6], [147.9, 144.3, 91.4],
             [150.4, 153.9, 156.2], [160.8, 148.0, 134.2], [164.6, 146.5, 100.4], [203.8, 147.5, 130.3]],
    cmap_over={3: ('DK', 'SI')},
    red=dict(h=(168, 8), s=115, v=50, ab=13), shadow=38,
    blue=dict(L=90, b=125, a=146),
    build=dict(base='paper', n=4, amin=2500, rect=0.6, open=5, split=6, rect_only=False),
    solid=5, rim=4,
    zones=dict(F={
        2750: [[0,0, 1200,0, 1250,300, 1400,450, 1400,800, 1200,1000, 900,1080, 0,1080]],
        2751: [[0,0, 1100,0, 1250,300, 1300,600, 1250,1000, 1100,1080, 0,1080]],
        2752: [[0,0, 1250,0, 1300,300, 1300,600, 1250,900, 900,1000, 0,1000]],
    }),
)

# 2850-2851  close on Gaku's chest with Lucy: all figure; skin paper with its own lines, its shadow ink
stretch(2850, 2851,
    centres=[[39.3, 142.5, 130.6], [58.8, 138.5, 119.0], [77.5, 161.8, 147.1], [87.5, 145.5, 128.6],
             [107.9, 152.8, 147.5], [119.5, 146.6, 123.7], [137.3, 151.5, 135.0], [138.4, 153.4, 153.3],
             [154.9, 150.8, 134.2], [158.1, 154.5, 157.0], [175.0, 151.3, 144.4], [198.3, 144.8, 134.7]],
    cmap_over={2: ('DK', 'SI'), 5: ('SK', 'SP')},
    red=dict(h=(168, 8), s=115, v=50, ab=13), shadow=40,
    hatch=None, skin_shadow=112,
    amin=dict(SK=400, DK=300),
    zones=dict(F={2850: [[0,0, 1920,0, 1920,1080, 0,1080]]}),
)

# 2874-2911  the office: window light paper; ceiling, mullions and desks as ruled ink planes and bars
_OFFICE = dict(
    red=dict(h=(168, 8), s=115, v=50, ab=13), shadow=38, skin_ab=-6,
    blue=dict(L=90, b=125, a=146),
    build=dict(base='paper', n=6, amin=1500, rect=0.6, open=4, split=6, rect_only=False,
               poles=dict(n=5, w=16, len=0.4, tilt=25, sep=80), persp=dict(n=2, w=4, len=0.3)),
    solid=5, rim=4,
)
_C2874 = [[32.2, 139.1, 124.0], [51.2, 140.8, 129.1], [65.9, 143.3, 131.0], [85.2, 148.1, 135.1],
          [108.5, 148.0, 137.7], [129.7, 154.7, 152.7], [134.1, 148.5, 135.9], [159.5, 150.4, 140.2],
          [167.7, 143.8, 112.1], [177.6, 149.3, 140.9], [186.2, 144.8, 115.6], [198.7, 146.0, 144.1],
          [206.9, 145.4, 120.7], [217.4, 141.4, 138.1]]
_C2890 = [[29.6, 138.9, 122.7], [47.5, 138.9, 125.9], [62.7, 141.3, 129.0], [79.2, 148.6, 135.4],
          [104.2, 148.4, 139.0], [127.8, 148.4, 134.8], [131.6, 153.0, 153.6], [155.1, 149.8, 139.8],
          [165.8, 144.3, 111.3], [174.8, 149.3, 140.4], [184.7, 145.0, 115.8], [196.8, 145.3, 142.7],
          [207.3, 145.2, 119.7], [216.0, 142.5, 136.0]]
_C2908 = [[33.5, 137.4, 129.1], [49.5, 140.9, 130.6], [65.4, 143.3, 133.9], [84.0, 146.7, 136.8],
          [104.8, 149.1, 141.2], [126.2, 152.0, 147.5], [143.4, 151.0, 142.2], [165.6, 151.0, 142.8],
          [176.2, 143.6, 113.2], [185.1, 148.7, 141.7], [204.6, 146.3, 121.2], [208.8, 142.1, 144.4]]

stretch(2874, 2883, twos=[2874, 2876, 2878, 2880, 2882], centres=_C2874, cmap_over={3: ('DK', 'SI'), 4: ('SK', 'SI')}, **_OFFICE,
    zones=dict(F={
        2874: [[650,250, 1150,250, 1150,850, 650,850]],
        2878: [[450,250, 1300,250, 1300,900, 450,900]],
        2883: [[600,0, 1500,0, 1500,900, 600,900], [0,650, 550,650, 550,1080, 0,1080]],
    }))
stretch(2890, 2890, speed=_SPD, centres=_C2890, cmap_over={3: ('DK', 'SI'), 4: ('SK', 'SI')}, **_OFFICE,
    zones=dict(F={2890: [[550,0, 1550,0, 1550,950, 550,950], [0,650, 650,650, 650,1080, 0,1080]]}))
stretch(2894, 2896, centres=_C2890, cmap_over={3: ('DK', 'SI'), 4: ('SK', 'SI')}, **_OFFICE,
    zones=dict(F={
        2894: [[400,450, 900,450, 950,100, 1400,100, 1650,300, 1650,700, 1300,1080, 400,1080]],
        2896: [[450,400, 800,350, 750,100, 1250,100, 1600,300, 1500,600, 1350,700, 1350,1080, 450,1080]],
    }))
stretch(2908, 2911, centres=_C2908, cmap_over={2: ('DK', 'SI'), 3: ('DK', 'SI'), 4: ('SK', 'SI')}, **_OFFICE,
    zones=dict(F={
        2908: [[500,0, 1350,0, 1300,600, 1200,1080, 550,1080, 500,600]],
        2911: [[500,0, 1200,0, 1200,850, 750,850, 550,500]],
    }))

# 2950-2953  the facade rolls past, Lucy tiny on it: stripes as rotated ink planes on paper
stretch(2950, 2953, speed=_SPD,
    centres=[[37.3, 136.8, 122.3], [50.5, 139.6, 123.6], [64.8, 142.6, 126.3], [76.5, 144.4, 128.2],
             [84.4, 145.8, 129.9], [84.6, 140.7, 119.5], [92.1, 148.2, 132.4], [97.4, 144.6, 124.4],
             [102.0, 150.5, 135.3], [114.1, 151.7, 136.1], [126.8, 153.6, 139.2], [140.8, 154.0, 140.7]],
    cmap_over={3: 'SP', 4: 'SP', 5: 'SP', 6: 'SP'},
    red=dict(h=(170, 6), s=150, v=50, ab=20), shadow=None, skin_ab=-6, white=None,
    build=dict(base='paper', n=6, amin=1500, rect=0.6, open=4, split=6, rect_only=False),
    solid=3, rim=4, amin=dict(DK=40, LR=30),
    zones=dict(F={
        2950: [], 2951: [[1400,380, 1600,380, 1600,580, 1400,580]],
        2952: [[1300,150, 1920,150, 1920,560, 1300,560]], 2953: [[1500,80, 1920,80, 1920,620, 1500,620]],
    }),
)

# ---------------------------------------------------------------- impact frames
# Only the true impact bursts are inked: frames whose figures cannot be read in the source at
# 640 px (glass explosions, the frame of a hit, whip chaos).  Every other grade-3 frame is left
# to the main look.  stretch start -> (inked frames, notan-flash drawings, what the impact is).
# A flash drawing is the bold hit frame: figures go solid ink with Lucy's red and a paper rim.
IMPACT = {
    2336: ([2338, 2339, 2340, 2341], [],
           'bridge: Lucy torn loose, camera rolls, tendrils whip, both bodies smear together'),
    2370: ([2370, 2371, 2372, 2373], [],
           'bridge: Lucy flung upside down through the whipping tendrils'),
    2426: ([2429, 2430, 2431, 2432, 2433, 2434], [],
           'fence: whip pan across sky and wire, no figure readable at all'),
    2470: ([2472, 2473], [2473],
           "field: Lucy's tendril burst strikes the mutant"),
    2489: ([2492, 2493, 2494, 2495], [2493],
           'field: the tendrils hit the mutant pack; Lucy thrown back as a red streak'),
    2557: ([2557, 2558, 2559, 2560, 2561, 2562, 2563, 2564, 2565, 2593, 2594, 2595], [2557, 2593],
           'tram: window smash and entry (2557-2565), exit smash through the far window (2593-2595)'),
    2693: ([2693, 2694, 2695], [],
           "scaffold: the hit to Gaku's head, splatter burst"),
    2714: ([2717, 2718, 2719, 2720, 2721], [],
           'scaffold: whip chaos, sneaker swoosh, jacket flare and tendrils across the lens'),
    2750: ([2750, 2751], [],
           'tumble: both bodies smeared in the roll; 2752 reads again'),
    2850: ([2850, 2851], [],
           'close tumble: Gaku and Lucy blurred into one mass'),
    2874: ([2877, 2878], [2878],
           'office: Lucy slams down on the desk'),
    2890: ([2890], [2890],
           'office: tendril and paper explosion over the desk'),
    2894: ([2894], [],
           'office: tendril burst behind Gaku, debris and paper'),
    2908: ([2909, 2910, 2911], [2910],
           'office: Lucy driven head first into the floor'),
    2950: ([2951, 2952, 2953], [],
           'facade: whip down the building toward the street, no figure readable (only an oil speck)'),
}

FRAMES = set()
_BY = {}
for c in S:
    for i in range(c['a'], c['b'] + 1):
        _BY[i] = c
    pick, flash, _why = IMPACT[c['a']]
    assert all(c['a'] <= i <= c['b'] for i in pick) and 1 <= len(pick)
    c['flash'] = frozenset(flash)
    FRAMES.update(pick)
_RUN = {}   # first frame of the contiguous inked run each frame belongs to
for i in sorted(FRAMES):
    _RUN[i] = _RUN[i - 1] if i - 1 in FRAMES else i


def key_of(idx):
    c = _BY[idx]
    k = frames.drawing_id(idx)
    if k < c['a']:
        k = idx
    tw = c['twos']
    if isinstance(tw, (list, tuple)):   # hand-picked drawings to hold (on twos, threes where it helps)
        k = max([t for t in tw if t <= k] or [k])
    elif tw:
        k = max(c['a'] + 2 * ((k - c['a']) // 2), c['a'])
    return max(k, _RUN.get(idx, k))   # an inked run starts on its own drawing


def _prev_key(k):
    """The drawing shown before k in the same inked run (None at the run's start: nothing to carry)."""
    return key_of(k - 1) if k - 1 in FRAMES and _RUN.get(k - 1) == _RUN.get(k) else None


_CACHE = {}   # the last couple of rendered drawings: a hold played in order costs only the camera warp


def _keep(k, src, out, raw):
    if len(_CACHE) >= 3:
        _CACHE.pop(next(iter(_CACHE)))
    _CACHE[k] = (src.copy(), out, raw)


def _carry(k, rgb):
    """The previous drawing's own set shapes, moved by the camera onto drawing k (None at a cut)."""
    c = _BY[k]
    kp = _prev_key(k)
    if not c.get('build') or kp is None or kp == k:
        return None
    if kp in _CACHE:
        src_p, _, raw_p = _CACHE[kp]
    else:
        src_p = frames.read(kp, 1)[0]
        raw_p = E.build_set(c, E.analyse(c, kp, src_p), src_p, kp)[2]
    return E.warp_shapes(raw_p, E.carry_warp(src_p, rgb))


def render_key(k, rgb):
    c = _BY[k]
    label = E.analyse(c, k, rgb)
    return E.draw(c, label, frames.drawing_id(k), rgb, k, _carry(k, rgb))


_PAL = np.array([E.PAPER, E.INK], np.float32)


def apply(idx, rgb):
    if idx not in FRAMES:
        return rgb
    k = key_of(idx)
    if k == idx:
        out, raw = render_key(idx, rgb)
        _keep(idx, rgb, out, raw)
        return out.copy()
    if k in _CACHE:
        src, out, _ = _CACHE[k]
    else:
        src = frames.read(k, 1)[0]
        out, raw = render_key(k, src)
        _keep(k, src, out, raw)
    out = out.copy()
    M = E.cam_warp(src, rgb)
    if M is not None:
        out = cv2.warpAffine(out, M, (E.W, E.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        ok = cv2.warpAffine(np.full((E.H, E.W), 255, np.uint8), M, (E.W, E.H), flags=cv2.INTER_NEAREST,
                            borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        bad = ok < 255
        if bad.any():   # the strip the camera move uncovers: nearest set tone, never a third tone
            v = out[bad].astype(np.float32)
            out[bad] = _PAL[((v[:, None, :] - _PAL[None]) ** 2).sum(-1).argmin(1)].astype(np.uint8)
    return out

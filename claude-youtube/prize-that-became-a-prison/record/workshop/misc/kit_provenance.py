"""Add the sfx-kit sounds used to audio/sfx/provenance.json and audio/sfx/INDEX.md."""
import json, os, hashlib
P = '/home/user/cines-engine/claude-youtube/prize-that-became-a-prison'
KIT = '/home/user/wyzowl/sfx-kit'
SCR = os.path.dirname(os.path.abspath(__file__))
S = {s['id']: s for s in json.load(open(f'{KIT}/sounds.json'))['sounds']}
K1 = json.load(open(f'{SCR}/kit_check.json'))
K2 = json.load(open(f'{SCR}/r2_check.json'))
sheet = json.load(open(f'{P}/audio/cues.json'))
prov = json.load(open(f'{P}/audio/sfx/provenance.json'))

WHAT = {
 'keyboard-letter-soft': ('The search typed on the laptop (01-12): one soft keypress per letter, on gfx/screen.html\'s own rhythm.', 'typing', 'one per letter, rate 0.95-1.05 and +-1.5 dB per key (seeded), as the kit\'s notes advise'),
 'keyboard-space-soft': ('The two spaces in the typed search (01-12).', 'typing', 'rate 0.95-1.05, +-1.5 dB'),
 'keyboard-return-soft': ('Enter, as the results page replaces the search home page (01-12, 3.53 s into the piece).', 'typing', 'as it is'),
 'notification-message-in-soft': ('The one muted chime: the prize email arriving (just before 01-10).', 'mail', 'low-passed at 2.5 kHz (muted)'),
 'writing-highlighter': ('A soft marker stroke for each lit line on Tim\'s statement pages (01-07, 03-13, 04-04, 05-03, 07-15).', 'marker', 'rate 0.85 (0.45 s), centred in each line\'s stroke'),
 'money-card-tap': ('A quiet card payment as "She paid the fee." ends (03-12).', 'card', 'low-passed at 6 kHz'),
 'impact-heavy-soft': ('One low hit as YES lands (00-12, 04-05) and a touch heavier on the second YES (00-13, 04-06).', 'yes_hit', 'rate 1.028 (tuned from 71.4 Hz to D2, 73.4 Hz, the drone\'s D); low-passed at 1.2 kHz (first) and 0.9 kHz (second, +2.5 dB)'),
 'boom-hit-medium': ('One low boom under the score\'s peak as the title lands (00-30).', 'title', 'rate 1.028 (its 53.5 Hz body to A1, 55 Hz, the fifth of the score\'s D minor); low-passed at 2.5 kHz'),
 'click-latch-soft': ('A quiet mechanical tick on each year\'s roll: the counter 2014 -> 2026 (07-05) and the calendar 2014 -> 2017 (05-10).', 'counter', 'low-passed at 5 kHz; the counter\'s ticks at rate 0.97-1.03 and +-1 dB (seeded)'),
 'reverse-whoosh-medium-soft': ('A soft, tense air-pull under the red flash (00-17), stopping as the seam completes.', 'seam_pull', 'as it is'),
 'reverse-whoosh-long-soft': ('A soft, tense air-pull under the red trace (03-14), stopping as the seam completes.', 'seam_pull', 'rate 0.85 (1.23 s to fit the 1.8 s draw)'),
 'mechanical-switch-heavy': ('A low, dry click as the cut-away\'s gap closes (03-15, 4.05 s): replaces sfx_seam_click (a bright tink).', 'seam_click', 'low-passed at 4 kHz'),
 'mechanical-lock-heavy': ('The far cell door\'s lock in the detention corridor (04-19), 0.35 s after sfx_door_far\'s slam.', 'cell_lock', 'low-passed at 1.4 kHz, in a 1.2 s room at -8 dB (far)'),
}
R2KEY = {'notification-message-in-soft': 'mail_notification-message-in-soft_lp2500', 'writing-highlighter': 'marker_writing-highlighter',
         'impact-heavy-soft': 'yes_impact-heavy-soft_lp', 'click-latch-soft': 'one_click-latch-soft', 'mechanical-switch-heavy': 'click_mechanical-switch-heavy',
         'mechanical-lock-heavy': 'door_mechanical-lock-heavy'}
ALTS = {'typing': 'keyboard-letter-medium', 'mail': 'notification-attention-clear, tone-ding-low, tone-ding-mid, digital-blip-subtle, the plan\'s sfx_mail_chime (all heard as a success chime, 0.88-1.00)',
        'marker': 'writing-marker-draw, writing-marker-write, writing-pen-draw', 'yes_hit': 'impact-deep-soft, boom-hit-soft, bass-sub-drop-short, impact-medium-soft, impact-heavy-firm, impact-deep-firm',
        'title': 'boom-hit-soft (on C, against the score\'s D), boom-drop-soft, impact-deep-soft, cinematic-drum-big (its stick crack would fight the music)',
        'counter': 'data-tick, mechanical-switch-light, mechanical-ratchet-light (tagged burping and grunt), click-toggle-soft, impact-light-hard',
        'seam_pull': 'reverse-whoosh-short-soft', 'seam_click': 'click-latch-medium, click-latch-firm, mechanical-latch-light, impact-light-firm, impact-light-soft, foley-wood-touch, click-clip-soft, the plan\'s sfx_seam_click',
        'cell_lock': 'mechanical-latch-heavy, mechanical-lock-light', 'card': 'none in the kit fits better'}
STATUS = {'keyboard-letter-soft': 'done', 'keyboard-space-soft': 'done', 'keyboard-return-soft': 'done', 'money-card-tap': 'done', 'boom-hit-medium': 'done',
          'reverse-whoosh-medium-soft': 'done', 'reverse-whoosh-long-soft': 'done', 'mechanical-switch-heavy': 'done',
          'notification-message-in-soft': 'done; ear check', 'writing-highlighter': 'chosen by its data; wants the ear', 'impact-heavy-soft': 'done; ear check',
          'click-latch-soft': 'chosen by its data; wants the ear', 'mechanical-lock-heavy': 'done; ear check'}

def ear(kid, job):
    if kid in R2KEY and R2KEY[kid] in K2:
        r = K2[R2KEY[kid]]; b = r['best']
        return {'check': b['query'], 'z': b['z'], 'verdict': b['verdict'], 'p_vs_alts': b['p'], 'best_alt': b['best_alt'], 'pass': b['pass'],
                'closest': b['closest'], 'audioset': r['audioset'], 'speech_p': r['speech_p'], 'heard_as': R2KEY[kid] + ' (the processed take)'}
    k = next((k for k in K1 if k.endswith('/' + kid)), None)
    r = K1[k]
    return {'check': r['check'], 'z': r['z'], 'verdict': r['verdict'], 'p_vs_alts': r['p_vs_alts'],
            'best_alt': max(((a['query'], a['p']) for a in r['alts']), key=lambda a: a[1]), 'pass': r['pass'], 'closest': r['closest'],
            'audioset': r['audioset'], 'speech_p': r['speech_p'], 'heard_as': 'the kit file as it is'}

used = {}
for c in sheet['cues']:
    if c.get('kit_id') and not c.get('mute'):
        used.setdefault(c['kit_id'], []).append(f"{c['id']} @ {c['t']:.3f} s ({c['level_re_voice_db'] + c.get('gain_db', 0):+.1f} dB re voice)")
rows = []
for kid in sorted(used):
    s = S[kid]; what, job, proc = WHAT[kid]
    src = f"{KIT}/{s['file']}"
    e = ear(kid, job)
    rec = {'file': f'audio/sfx/kit/{kid}.flac', 'kind': 'shot', 'what': what,
           'source': 'wyzowl/sfx-kit 1.0.0 (huggingface.co/datasets/wyzowl/sfx-kit), a local copy at /home/user/wyzowl/sfx-kit',
           'kit_path': s['file'], 'kit_id': kid, 'made_by': 'copied from the kit unchanged (24-bit 48 kHz WAV to 24-bit FLAC, lossless); every change is made in the mix',
           'sha256_source_wav': hashlib.sha256(open(src, 'rb').read()).hexdigest(),
           'licence': 'CC0 1.0 Universal (wyzowl/sfx-kit): no rights reserved, commercial use allowed, no credit required (credit welcome: "SFX Kit by Wyzowl")',
           'kit': {k: s.get(k) for k in ('name', 'description', 'use_for', 'avoid_for', 'duration', 'channels', 'sync', 'timing', 'span_seconds', 'fits_seconds', 'level', 'under_voiceover_db', 'adapt', 'tuning', 'character') if s.get(k) is not None},
           'in_the_mix': proc, 'earshot': e, 'alternatives_heard': ALTS.get(job), 'status': STATUS[kid], 'used_at': used[kid]}
    prov[f'kit/{kid}'] = rec
    ev = f"'{e['check']}': z {e['z']:+.2f} {e['verdict']}; forced choice {e['p_vs_alts']:.0%} (best alternative: {e['best_alt'][0]} {e['best_alt'][1]:.0%}); tags {', '.join(e['audioset'][:2])}; heard as {e['heard_as']}"
    meas = f"{s['duration']:.3f} s, loudest 150 ms {s['level']['lufs']} LUFS, TP {s['level']['true_peak_dbtp']} dBTP, {'stereo' if s['channels'] == 2 else 'mono'}"
    rows.append(f"| `kit/{kid}.flac` | {what} *In the mix: {proc}.* | sfx-kit `{s['file']}` (sync {s['sync']['at']} s, {s['sync']['meets']}) | {ev} | {e['speech_p']:.2f} | {meas} | CC0 (wyzowl/sfx-kit) | {STATUS[kid]} |")
json.dump(prov, open(f'{P}/audio/sfx/provenance.json', 'w'), indent=1)

idx = open(f'{P}/audio/sfx/INDEX.md').read()
MARK = '## From the CC0 sfx-kit'
if MARK in idx:
    idx = idx[:idx.index(MARK)].rstrip() + '\n'
sec = f"""
{MARK} (added 28 November 2026)

{len(used)} sounds for the graphics moments, chosen from wyzowl/sfx-kit 1.0.0 (320 sounds, made in code, CC0) by their own
data (`use_for`, `avoid_for`, `fits_seconds`, `sync.at`, `under_voiceover_db`) and heard with earshot, as the sounds above
were. They are copied unchanged into `kit/` as FLAC; the rate changes, filters and levels are the cue sheet's
(`../cues.json`, `kit_id`) and are made by `../tools/mix.py`. Each is placed by the kit's rule: its moment minus `sync.at`
(divided by the rate). The full record (the kit's data, checksum, alternatives heard, where each is used) is in
`provenance.json` under `kit/<id>`. This section is written by hand: `../tools/sfx_make/make_index.py` does not know it.

earshot is weak on very short sounds (it pads a 20-90 ms click to a 10 s window): the clicks, ticks and keys mostly read
as "a wooden block hit", so those were chosen by the kit's data and the best of several phrasings, and want a person's
ear. Every low thud reads as "a kick drum" to CLAP; the YES hits are low-passed so they are felt more than heard. No
sound here carries speech (the tagger's speech score is listed).

| Sound | What | Source | earshot | Speech | Measured (kit) | Licence | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
""" + '\n'.join(rows) + '\n'
sec += """
Tried and not used: the kit's `time-clock` (earshot hears its sparse ticks as "a wooden block hit", z +1.47, against the
plan's `sfx_clock_tick` at z +4.26 "a wall clock ticking in a quiet room"); the plan's clock is kept, laid by the mix from
its own one-second cells. The kit's chimes for the email (all heard as a success chime) other than the one used.
"""
idx = idx.rstrip() + '\n' + sec
idx = idx.replace('**36 of 36 sounds made** (24 pass earshot\'s rule, 12 want a person\'s ear first); 0 waiting.',
                  f'**36 of 36 sounds made** (24 pass earshot\'s rule, 12 want a person\'s ear first); 0 waiting. **Plus {len(used)} from the CC0 sfx-kit** (`kit/`, last section).')
open(f'{P}/audio/sfx/INDEX.md', 'w').write(idx)
print('provenance + index:', len(used), 'kit sounds')

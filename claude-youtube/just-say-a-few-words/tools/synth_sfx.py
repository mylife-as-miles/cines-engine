# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "soundfile"]
# ///
"""Firstborn's effects (Seven Days of No's 40, re-pitched, plus the new ones this story needs): cartoon-clean, soft and
friendly. The UI and cartoon sounds are synthesised here (pure partials and smooth filtered air, no room, no grit,
pitched in E-flat major at A = 440, the music's key centre: KEY moves Seven Days of No's C-major sketches up three
semitones); the physical ones are assembled from One Too Many's committed CC0 recordings
(claude-film/one-too-many/audio/sfx/); the door, run, typing, shutter, plate and paper pile are Stable Audio 3.0 Small
takes from the last video (kept as committed FLAC: their raw takes are not in this production). The new ones are
rendered with earshot (`earshot make`, deterministic by seed: its sounds are learned from public-domain recordings and
belong to whoever renders them) or played on earshot's real marimba, harp and pizzicato notes (public-domain recordings).

  /home/user/leonxlnx/earshot/.venv/bin/python tools/synth_sfx.py      (needs earshot for the new effects)
      -> audio/sfx/<name>.flac (48 kHz mono, 24-bit, peak -1 dBFS) and audio/sfx/plan.json (source of each)

phone_buzz      the phone vibrating on the coffee table: two motor pulses (175 Hz and its odd harmonics), a clean rattle
notify          a soft UI ping: two quick glass notes rising a fifth (E-flat6, B-flat6)
pop, pop_2/3    a bubble or icon appearing: a short round "bloop" (a sine gliding up), three pitches to cycle through
stamp           a friendly thud: One Too Many's rubber stamp (CC0) over a soft low thump (the NO stamp)
camera_shutter  a Stable Audio take of a small camera's shutter (click, clack), trimmed
typing          a Stable Audio take of a thumb typing on a phone, 1.8 s, its hiss gated
send            the message leaving: a quick round upward glide ending on E-flat6
receive         the reply arriving: two soft glass notes falling a third (G6, E-flat6)
ding            a bright glockenspiel note (E-flat7): the right answer lighting up
bulb            a bright twinkle: a quick rising sparkle of five high bell notes (E-flat6 G6 B-flat6 E-flat7 G7) over soft shimmer
cloud           a soft low puff: warm air falling from 1.2 kHz to 300 Hz with a faint low body (the grey cloud arriving)
whoosh, _2      a soft airy swish for wipes and cards sliding in (0.45 s and a quicker 0.3 s)
footsteps       four calm steps on a wooden office floor (One Too Many's step1-4, CC0), 0.5 s apart
step_1..4       the same four steps one by one (build_mix.py lays a cue's own n steps at its own gap)
run             a Stable Audio take of quick light running steps, 1.6 s
door            a Stable Audio take of a door closing with its latch
wrong           a soft cartoon "nope": two short buzzy notes falling (B-flat3, G3), low-passed
clang           a pan struck: a short metallic clang (six inharmonic partials and a bright strike), the pot and pan
stomach_drop    a soft slide down: a round tone gliding 700 -> 160 Hz in 0.5 s (also the deflate)
wobble          a trembling "wub": a soft low tone with a fast vibrato and tremble, 0.6 s (the body shaking)
bird            four quick trilled chirps (falling sweeps with a fast flutter), a small bird at the window
battery_low     three electronic beeps, the last one lower (C6, C6, F5): the phone's battery giving up
swell           soft air rising for 0.8 s into the swelling thought bubble
rain            1.8 s of a little soft rain: pink-noise patter with soft low drips
grow            a sprout growing: three quick round plucks rising (E-flat5, G5, B-flat5) with a little upward glide
click           a soft button click: a small clean tick with a low body
dim             a light going down: a soft round blip falling a fifth (A5 -> D5)
plate_slide     a Stable Audio take of a plate pushed across a table
card_land_1..3  a light card slap as a request card lands on the pile: One Too Many's card slaps (CC0), trimmed and lightened
stamp_yes       the YES stamp, brighter and friendlier than the red NO: the shorter rubber stamp (CC0), a light thump, a small C7 ping
shout_no        the red "NO!" bursting out of the hero: a tight comic hit, 0.55 s: a whoosh outward, a thud at 0.15 s and a
                cartoon boing ringing over it (build_mix.py starts it where the narrator's "no" ends, in the pause)
pile_topple     a Stable Audio take of a stack of papers toppling onto a desk

New for Firstborn:
baby_cry, _2    a newborn's brief soft cry, a one-second window of earshot's baby/cry (two windows to alternate)
sneeze          a small "ah-choo": earshot's sneeze/person raised four semitones (smaller, a child's)
phone_ring      a phone ringing: two short electronic trills (B-flat5 / D6 at 16 Hz), "brrrip brrrip"
ka_ching        an old cash register's ka-ching: earshot's cash_register/open, the strike and the bell, 1.3 s
credit_alert    the bank app's credit alert: four quick rising marimba notes (E-flat5 G5 B-flat5 E-flat6), real marimba
gavel, gavel_1  Mum's wooden spoon on the table as a gavel: two hollow wooden knocks ("tok-tok"), or one
coins           a handful of coins dropped into a hand: earshot's coins/floor
party_murmur    a party hall's soft murmur, no words: two takes of earshot's cafe/busy summed, the top softened at 3.5 kHz
swoon           Mum swooning: a harp glissando falling an octave and a half through E-flat major, with a soft falling swish
sting_1         a deadpan comic sting: three pizzicato notes falling (G4 E-flat4 B-flat3)
sting_2         a cheeky comic sting: pizzicato rising E-flat4 G4 B-flat4, landing on E-flat in octaves
meter_1..3      the meter rising with each name (first name, middle name, surname): low pizzicato E-flat3, G3, B-flat3

For the Engine's cue sheet (its names map here through audio/sound_map.json aliases):
siren           a toy "nee-naw" for "it is an emergency": B-flat5 and G5 alternating every 0.3 s
page_flip       a page turned: earshot's page/turn, 0.8 s (the parents' manual, the calendar)
clap            one hand clap (earshot): the slow clap for Mrs. Okafor's son lays three
applause        a small audience (earshot): the graduations
bank_bell       the bank counter's desk bell (earshot bell/desk)
pot_lid, stir   the giant pot of rice: a lid set down (earshot pot_lid/set), a spoon stirring (earshot spoon/stir)
thud            something set down on a table (earshot book/place)
clock_tick      the room goes silent and a clock ticks: One Too Many's tick and tock (CC0)
heartbeat       two lub-dubs: One Too Many's beat (CC0)
receipt, clink  a receipt torn off, a cup handed over: One Too Many's tear and clink3 (CC0)

After the review of preview 3 (every on-screen sound action audible):
crunch          a crunchy bite (earshot apple/bite): the biscuits at midnight
snore, _2       earshot's snore in, a cartoon whistle out
gulp            a cartoon glunk (synthesised)
water_slosh     the bucket on the poster hero's head (earshot splash/plunge)
chatter         1.6 s of earshot's cafe voices: the gossiping friends, the arguing cousins
moth            small wings out of the empty wallet (earshot wings/flap, raised 7 semitones)
sniff, huff, sigh  breaths (earshot gasp/breath, blow/puff, sigh/person)
strain, lid_creak  wood creaking under the house's weight, the roof lifted (earshot floor/creak, door/creak)
chairs          chairs pulled to the table (One Too Many's chair2, CC0)
laugh           the sister laughing (earshot laugh/person, raised 1.5 semitones)
baby_hmm        a baby's small "hm" (half a second of earshot's baby/cry, softened)
lab_beep        two soft beeps
door_slam, _2   the career doors slamming on their words (earshot door/slam)

New for You've Changed (`--new` renders only these and merges them into plan.json; the music is in E-flat major again,
so every tonal effect above stays as it is):
ring_pickup     the first-ring pickup: 0.32 s of phone_ring cut off by a small switch click (earshot switch/small)
dream_in        the dream bubble appearing: a harp glissando rising E-flat5 -> B-flat6 (earshot's real harp) over a soft shimmer
dream_waves     the beach in the dream: 2 s of earshot waves/sand, soft fades
dream_pop       the dream popping when he jolts awake: earshot balloon/burst, its first 0.4 s
crickets        "Silence.": 2.0 s of earshot night/crickets with soft fades (crickets_loop: 6 s of it for a bed)
curtains        "Now the show begins": earshot curtain/draw (take 2), 1.8 s
stage_1..4      the stage meter: one glockenspiel ding per stage climbing E-flat6, G6, B-flat6, E-flat7; stage 4 rings twice
glitch          "Did someone hack your phone?": earshot glitch/stutter
feature_chime   the NEW FEATURE pop-up: glockenspiel E-flat6 -> B-flat6
toggle_on       the "No" toggle switching on: earshot toggle/up
spotlight       the guilt aunty's spotlight: earshot switch/panel (a big switch thrown)
found           the memory search's one result: glockenspiel G6 B-flat6 E-flat7
loading         a loading bar or spinner: soft sine blips cycling four pitches, ten a second, 1.6 s
chat_flurry     the group chat's messages flying: send, receive, send, receive, 0.25 s apart
gavel_judge     the verdict: earshot gavel/strike twice, 0.22 s apart (a judge's gavel, not Firstborn's wooden spoon)
rewind          the flashback: earshot whoosh_fast/reverse
power_down      the ATM going offline: earshot downlifter/synth_fall
slump           the family queue groaning and slumping: a sad pizzicato fall B-flat3 A3 A-flat3 G3 (voices read as chanting)
flip            a speech bubble flipping to its meaning, a card turning: earshot paper/card
stomp           the big problem's heavy steps: Firstborn's footsteps lowered 5 semitones
frost           the cold shoulder: earshot ice/crack with a soft glockenspiel sparkle (B-flat6 E-flat7 G7)
sofa_scrape     the sofa dragged away: One Too Many's chair2 lowered 6 semitones (CC0)
fade_shimmer    the disappearer fading out: earshot sparkle/magic, 1.6 s, fading
gasp            the cameos' dramatic gasp: earshot gasp/breath (take 2)
paper_tear      THE OLD DEAL torn up: earshot envelope/tear, 1.3 s
update_chime    UPDATE INSTALLED: celesta B-flat5 E-flat6 G6 B-flat6
lock            the restart button locked: earshot lock/latch
zip             zipping his mouth: earshot zipper/jacket, 1.1 s
unroll          a scroll unrolling: earshot tape/peel (paper peeling off a roll)
crumple         the apology scroll crumpled: earshot paper/ball, 1.3 s
notif_flood     the phone flooded: buzzes, pings and pops piling up faster and faster, 2.4 s
silent_click    the phone flipped to silent: earshot toggle/rocker_off
sofa_sit        leaning back on the sofa: earshot sofa/sit (take 2), 1.3 s
After the review of preview 2: mobile_ring (a synthesised ringtone burst over the vibration; the landline ring read as a
doorbell), mobile_ring_pickup (the same, cut by the pickup click) and gavel_bang (one wooden bang with a short room tail;
gavel_judge's four blows read as a typewriter).
For the Engine's names: ring_once (earshot phone/ring, 0.45 s), pickup (earshot switch/small), stomp_1..4 (single heavy
steps), yawn, drum_roll (earshot drum/roll), throat_clear (an "ahem", earshot cough/person), chalk, chalk_stroke, chalk_x
(earshot pencil/write), sad_note (harp C5 -> G4), tiny_cannon (earshot cork/bottle), warm_chord (a harp strum of E-flat major).

New for I Told One Person (`--told` renders only these and merges them into plan.json; the music is in E-flat major
again, so the tonal ones are too):
track_ding      the tracking update (five or six times): a quick rising FM bell arpeggio E-flat6 G6 B-flat6, 70 ms apart
whisper         a whisper swish: a soft, warm breath of air (band-pass 450 Hz -> 2 kHz -> 550 Hz, 0.65 s, low-passed at 5 kHz)
vault_clunk     the friend's vault door swinging shut: a heavy whoosh, a heavy door slam 5 semitones down, a low boom, a bolt latch
vault_spin      the vault door spinning open far too easily: earshot bicycle/freewheel 3 semitones up (a free-spinning dial)
paper_flurry    papers flying out: earshot cloth/flag 4 semitones up (fluttering sheets) and a page flap
tiptoe          the parcel tiptoeing out: staccato pizzicato G3 C4 G3 D4 G3 E-flat4 D4 C4, 0.18 s apart
organ_chord     the prayer group: a soft organ chord of E-flat major (E-flat3 B-flat3 E-flat4 G4 B-flat4) in a small hall
bird_flutter    "Nobody. A bird.": a light wing flutter (earshot wings/flap at its own pitch) and three short innocent tweets
wing_flutter, bird_tweet   the flutter alone (the bird flying in), the tweets alone (it lands)
scooter         the parcel on the delivery scooter: earshot motorcycle/pass 2 semitones up, 2.8 s around its pass
van_zoom        the EXPRESS van zooming off: the second half of earshot pass/car, 3 semitones up, 2 s
window_open, door_pop, street_open   the street's windows and doors popping open (earshot window/open, door/opening)
drawer_lock     the parcel locked in a drawer: earshot close/drawer then lock/latch
shop_bell       the first customer walks in: earshot bell/shop (take 2)
tumbleweed      "you do not have a business yet": a lonely wind howling (earshot wind/window) with a dry tumbleweed rustle
mirror_shimmer  the bathroom mirror: earshot shine/sweep, a shimmer sweeping across
clock_spin      the wall clock's hands spinning from nine to six: earshot whoosh/spin, 1.4 s
toy_horn        the PLAN scroll thumbing a ride: a small horn beeping twice (earshot car_horn/honk 7 semitones up)
boing, drawer_open, drawer_close, key_turn   for the Engine's names: a jaw-harp boing on E-flat3; earshot open/drawer, close/drawer, lock/key
vault_swing, vault_slam   vault_clunk in two parts: the whoosh, then the slam, boom and bolt
ice_crack, engine_idle, van_door_slam, coin_drop   the final cue sheet's: a light ice crackle, the van's engine and its door, a coin off the scales

New for POV: Your Entire Life Starts Next Monday (`--monday` renders only these and merges them into plan.json; the
score is in E-flat major, so the tonal ones are too):
board_flap      the ARRIVALS board's split-flap clatter (14 modules of plastic key ticks and made flaps, slowing onto letters)
board_spin      the same flaps spinning on for 3 s without landing (NEVER ARRIVES, a loop)
board_tick      one flap (the clock's 5:00 becoming 5:01)
alarm_ring, alarm_ring_short   a twin-bell alarm clock on G7 and E-flat7 bells, 1.4 s and 0.5 s
record_scratch, unzip, cash    earshot record/scratch, zipper/jacket, cash_register/open
zip_lock        the vault locking: its dial spun, two heavy bolts, a thump
stare_sting, choir_ahh         General MIDI through fluidsynth (FluidR3_GM): a pizzicato "dum" and xylophone "tink"; choir aahs
tiny_hello      three shy harp notes: Fear's wave

New for POV: Someone Says Just Say a Few Words (`--fewwords` renders only these and merges them into plan.json; the
score is in E-flat major, so the tonal ones are too):
clock_card      THE CLOCK swinging in on its cable: a low whoosh, a chain rattle, a clunk with a bell ting (E-flat7, B-flat6),
                a creak as it settles and two tuned wooden ticks (B-flat6, E-flat6)
clock_tick_loop the clock's tick bed: One Too Many's tick and tock (CC0), 0.5 s apart, a seamless 4 s loop
clock_bell      the soft bell at 0:00: one small bell on E-flat6
mic_feedback    a microphone howl rising on E-flat7 after a mic bump
chair_scrape    you standing up: One Too Many's chair2 (CC0), lowered 2 semitones
clap_crowd      a wedding crowd applauding: ~90 single claps (earshot clap/hands) over earshot applause/audience
clap_loud       "why is clapping so loud?": the same crowd with six close, hard claps in a big hall
crowd_laugh     the room laughs: One Too Many's laugh_room2 (CC0)
cheer           someone cheers: earshot crowd/cheer, 2.4 s
door_shut       the brain's EXIT door swinging shut: earshot door/shut
splash          the phone into the sink: earshot splash/plunge and two small bubbles
photocopier     the photocopier spitting out speeches: earshot shredder/paper, its middle 2.4 s (heard as a photocopier)
heart_pound     the walk back, heart pounding: One Too Many's beat (CC0) five times, 0.58 s apart
clock_whir      the clock whirring down from 1:00 to 0:00 (One Too Many's tick and tock, seven over 0.91 s)
trap_snap       the trap's cage door snapping shut over the mic: earshot lock/latch over a soft thud

Every pick was ranked with earshot against its description and alternatives (audio/sfx/check.json; the variants that
lost are listed in audio/README.md). The chosen Stable Audio takes (tools/sfx_gen.py, audio/gen_plan.json) are kept
raw as FLAC in audio/gen/ (fresh .wav takes are gitignored); TAKES says which take and window each finished sound is. Without the raw take, the
committed audio/sfx/<name>.flac is kept as it is.
"""
import json, os
import numpy as np
import soundfile as sf
from scipy import signal

SR = 48000
KEY = 2 ** (3 / 12)      # Seven Days of No's sketches were in C major; Firstborn's music is in E-flat major
EARSHOT = os.environ.get('EARSHOT', '/home/user/leonxlnx/earshot/.venv/bin/earshot')
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'audio', 'sfx')
OTM = os.path.normpath(os.path.join(ROOT, '..', '..', 'claude-film', 'one-too-many', 'audio', 'sfx'))
GEN = os.path.join(ROOT, 'audio', 'gen')
T = lambda d: np.arange(int(d * SR)) / SR
TAKES = {'door': ('door_b', 1.15, 3.0, False), 'run': ('run_a', 0.0, 1.6, False), 'typing': ('typing_sa', 0.25, 2.1, True),
         'camera_shutter': ('shutter_sa', 0.47, 1.3, True), 'plate_slide': ('plate_sa', 0.2, 1.3, False),
         'pile_topple': ('pile_sa', 0.3, 2.4, False)}   # name: (audio/gen take, from s, to s, gate its hiss)
NOTE = {k: v * KEY for k, v in {'C5': 523.25, 'E5': 659.26, 'G5': 783.99, 'A5': 880.0, 'C6': 1046.50, 'D6': 1174.66,
                                 'E6': 1318.51, 'G6': 1567.98, 'C7': 2093.00, 'E7': 2637.02}.items()}   # named in C, sound in E-flat


def norm(x, peak_db=-1.0): return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (peak_db / 20)


def fade(x, a=0.002, b=0.01):
    x = x.copy(); na, nb = int(a * SR), int(b * SR)
    if na: x[:na] *= np.sin(np.linspace(0, np.pi / 2, na)) ** 2
    if nb: x[-nb:] *= np.cos(np.linspace(0, np.pi / 2, nb)) ** 2
    return x


def place(buf, x, t, g=1.0):
    s = int(t * SR); e = min(len(buf), s + len(x)); buf[s:e] += g * x[:e - s]


def bp(x, lo, hi, order=2): return signal.sosfilt(signal.butter(order, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f, order=2): return signal.sosfilt(signal.butter(order, f, 'lowpass', fs=SR, output='sos'), x)
def hp(x, f, order=2): return signal.sosfilt(signal.butter(order, f, 'highpass', fs=SR, output='sos'), x)


def bell(f, dur, decay, partials=((1, 1, 1), (2.0, 0.22, 1.8), (2.76, 0.12, 2.6), (5.4, 0.04, 4.0)), attack=0.002):
    """A clean struck note: (ratio, gain, decay multiplier) partials, each dying faster; soft attack."""
    t = T(dur); x = np.zeros_like(t)
    for r, g, k in partials:
        if r * f < SR / 2.2: x += g * np.sin(2 * np.pi * r * f * t) * np.exp(-decay * k * t)
    return fade(x, attack, 0.02)


def glass(f, dur, decay): return bell(f, dur, decay, ((1, 1, 1), (2.32, 0.28, 2.2), (4.25, 0.08, 4.0)), 0.0015)


def glide(f0, f1, dur, glide_s, decay):
    t = T(dur); f = f0 * (f1 / f0) ** np.minimum(1, t / glide_s); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-decay * t), ph


def buzz_pulse(dur, f=175.0, seed=0):
    """The vibration motor: a 175 Hz tone and its odd harmonics, spinning up and down with a smooth gate, plus a clean
    sub 'rattle' against the table (a half-frequency tone amplitude-modulated at 31 Hz)."""
    rng = np.random.default_rng(seed); t = T(dur)
    spin = np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.045)
    fr = f * (0.93 + 0.07 * spin) * (1 + 0.004 * np.sin(2 * np.pi * 7 * t + rng.uniform(0, 6)))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    x = np.sin(ph) + 0.33 * np.sin(3 * ph) + 0.18 * np.sin(5 * ph) + 0.08 * np.sin(7 * ph)
    x += 0.45 * np.sin(0.5 * ph) * (0.5 + 0.5 * np.sin(2 * np.pi * 31 * t))
    return x * spin ** 1.5


def air(dur, lo, hi, seed, shape=2.2):
    """Smooth band-limited air: noise filtered and gated by a raised cosine (no grit)."""
    rng = np.random.default_rng(seed); n = int(dur * SR); w = rng.standard_normal(n + 4000)
    w = signal.sosfiltfilt(signal.butter(3, [lo, hi], 'bandpass', fs=SR, output='sos'), w)[2000:2000 + n]
    return w * np.sin(np.pi * np.linspace(0, 1, n)) ** shape


def swept_air(dur, f_path, bw, seed, peak_at=0.45):
    """Air through a band-pass whose centre follows f_path (Hz at evenly spaced points): a whoosh. Done as short
    overlapping blocks, each filtered at its own centre (deterministic)."""
    rng = np.random.default_rng(seed); n = int(dur * SR); w = rng.standard_normal(n + 2 * SR // 10)
    hop = 256; win = np.hanning(2 * hop); out = np.zeros(len(w))
    xs = np.linspace(0, 1, len(f_path))
    for s in range(0, n, hop):
        fc = float(np.interp(s / n, xs, f_path)); lo, hi = fc / bw, min(fc * bw, SR / 2.3)
        blk = w[s:s + 2 * hop + 1024]
        blk = signal.sosfiltfilt(signal.butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), blk)[512:512 + 2 * hop]
        if len(blk) < 2 * hop: break
        out[s:s + 2 * hop] += blk * win
    out = out[:n]; u = np.linspace(0, 1, n)
    env = np.where(u < peak_at, np.sin(np.pi / 2 * u / peak_at) ** 2, np.clip(np.cos(np.pi / 2 * (u - peak_at) / (1 - peak_at)), 0, 1) ** 1.6)
    return out * env


def otm(name):
    x, sr = sf.read(os.path.join(OTM, name + '.flac'), dtype='float64')
    return x if x.ndim == 1 else x.mean(axis=1)


def finish_take(x, sr, gate=True):
    """A generated take finished as sound.md §3: to 48 kHz, onset trimmed (first 1 ms frame within 40 dB of the peak,
    cut 3 ms early, 2 ms de-click), 0.15 s raised-cosine fade-out."""
    if x.ndim > 1: x = x.mean(axis=1)
    if sr != SR: x = signal.resample_poly(x, SR, sr)
    fr = int(0.001 * SR); e = np.array([np.max(np.abs(x[i:i + fr])) for i in range(0, len(x) - fr, fr)])
    first = int(np.argmax(e >= np.max(e) * 10 ** (-40 / 20))); s = max(0, first * fr - int(0.003 * SR))
    x = x[s:]; x = fade(x, 0.002, 0.15)
    # a gentle downward expander on the take's hiss (the quiet takes): 10 ms envelope, 30 dB under the peak, at most 15 dB down
    if gate:
      env = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, mode='same')) + 1e-12; thr = np.max(env) * 10 ** (-30 / 20)
      g = np.clip(env / thr, 10 ** (-15 / 20), 1.0); g = np.convolve(g, np.ones(240) / 240, mode='same'); x = x * g
    # trim the tail once it stays 60 dB under the peak
    a = np.abs(x); thr = np.max(a) * 1e-3; last = len(x) - int(np.argmax(a[::-1] > thr))
    return fade(x[:min(len(x), last + int(0.05 * SR))], 0.002, 0.05)


def main():
    import sys
    os.makedirs(OUT, exist_ok=True)
    plan = {}

    def W(name, x, how, src='synth (tools/synth_sfx.py)', lic='made for this video (no licence needed)'):
        x = norm(np.asarray(x, dtype=np.float64))
        sf.write(os.path.join(OUT, name + '.flac'), x.astype(np.float32), SR, subtype='PCM_24', format='FLAC')
        plan[name] = {'source': src, 'licence': lic, 'how': how, 'dur_s': round(len(x) / SR, 3)}

    if '--new' in sys.argv or '--told' in sys.argv or '--mum' in sys.argv or '--monday' in sys.argv or '--fewwords' in sys.argv:   # only one video's new effects, merged into the existing plan
        pj = os.path.join(OUT, 'plan.json'); plan.update(json.load(open(pj)) if os.path.exists(pj) else {})
        only = set(sys.argv[sys.argv.index('--only') + 1].split(',')) if '--only' in sys.argv else None
        pick = W if not only else (lambda name, *a, **k: W(name, *a, **k) if name in only else None)
        if '--fewwords' in sys.argv: fewwords(pick)
        elif '--monday' in sys.argv: monday(pick)
        elif '--mum' in sys.argv: mum(pick)
        else: (told if '--told' in sys.argv else youve_changed)(W)
        json.dump(plan, open(pj, 'w'), indent=1)
        print('wrote', len(plan), 'entries in plan.json'); return

    # phone_buzz: two pulses on the coffee table
    b = np.zeros(int(0.95 * SR)); place(b, buzz_pulse(0.34, seed=1), 0.0); place(b, buzz_pulse(0.34, seed=2), 0.5, 0.9)
    W('phone_buzz', b, 'two 0.34 s vibration-motor pulses, 0.5 s apart, with a clean table rattle')

    # notify: C6 -> G6, soft (ranked over G5 -> C6, a single E6 and a marimba pair: 79 % 'notification' vs a doorbell)
    n = np.zeros(int(0.5 * SR)); place(n, glass(NOTE['C6'], 0.4, 13), 0.0, 0.8); place(n, glass(NOTE['G6'], 0.4, 12), 0.06)
    W('notify', lp(n, 9000), 'two soft glass notes rising a fifth, E-flat6 then B-flat6, 60 ms apart')

    # pops: a round bloop, three pitches
    for i, (f0, f1) in enumerate([(330, 880), (392, 1047), (294, 784)]):
        f0, f1 = f0 * KEY, f1 * KEY
        x, ph = glide(f0, f1, 0.09, 0.035, 38)
        x = x + 0.18 * np.sin(2 * ph) * np.exp(-60 * T(0.09))
        W('pop' if i == 0 else f'pop_{i + 1}', fade(x, 0.001, 0.02), f'a sine gliding {f0:.0f}->{f1:.0f} Hz in 35 ms, decaying in 90 ms')

    # stamp: a friendly thud. One Too Many's rubber stamp over a soft thump (a synthetic thump alone read as a kick drum,
    # which would fight the music's own kick; this reads as an impact, a thud)
    # The thump is small and sits at 180->110 Hz: a sub thump read as a kick drum when the seven NO stamps run in a row,
    # and phone speakers do not play it anyway; the stamp's weight is in the low mids, where phones can carry it.
    t = T(0.35); thump = np.sin(2 * np.pi * np.cumsum(110 + 70 * np.exp(-t / 0.012)) / SR) * np.exp(-28 * t)
    s1 = otm('stamp1'); x = np.zeros(int(0.4 * SR)); place(x, s1 / np.max(np.abs(s1)), 0.0); place(x, 0.28 * thump, 0.004)
    x = hp(x, 90)
    W('stamp', fade(x, 0.0005, 0.05), "One Too Many's sfx/stamp1 (a rubber stamp) over a small 180->110 Hz thump at -11 dB, high-passed at 90 Hz",
      'otm/stamp1: "Stamp.wav" by abstraktgeneriert, https://freesound.org/people/abstraktgeneriert/sounds/213003/', 'CC0')

    # send: a round upward glide to C6 (the airy swish read as a snare; without it, 98 % 'a message sent')
    x, ph = glide(NOTE['G5'] * 0.75, NOTE['C6'], 0.16, 0.06, 22); x = x + 0.2 * np.sin(2 * ph) * np.exp(-40 * T(0.16))
    W('send', fade(x, 0.002, 0.04), 'a sine gliding up to E-flat6 in 60 ms, with its octave, 0.16 s')

    # receive: E6 -> C6
    r = np.zeros(int(0.75 * SR)); place(r, glass(NOTE['E6'], 0.6, 9), 0.0); place(r, glass(NOTE['C6'], 0.65, 7), 0.09, 0.85)
    W('receive', lp(r, 8000), 'two soft glass notes falling a third, G6 then E-flat6, 90 ms apart')

    # ding: a glockenspiel note on C7 (a lower bell on C6 read as a gong)
    W('ding', bell(NOTE['C7'], 1.0, 3.5, ((1, 1, 1), (2.76, 0.35, 2.2), (5.40, 0.12, 3.5), (8.93, 0.04, 5.0)), 0.0008),
      'a glockenspiel-like note on E-flat7 (partials 1, 2.76, 5.40, 8.93), 1.0 s')

    # bulb: a quick rising sparkle
    x = np.zeros(int(1.4 * SR))
    for i, k in enumerate(['C6', 'E6', 'G6', 'C7', 'E7']):
        place(x, bell(NOTE[k], 0.9, 6.0, ((1, 1, 1), (2.0, 0.15, 2.0), (3.0, 0.05, 3.0))), 0.045 * i, 0.55 + 0.1 * i)
    x += 0.1 * air(1.4, 6000, 14000, 13, 0.8) * np.exp(-2.5 * T(1.4))
    W('bulb', fade(x, 0.002, 0.2), 'five high bell notes rising E-flat6-G6-B-flat6-E-flat7-G7, 45 ms apart, over a faint 6-14 kHz shimmer')

    # cloud: a soft low puff, falling (a static puff with a low body read as a drum hit or an explosion)
    t = T(0.6)
    puff = lp(swept_air(0.6, [1200, 700, 420, 300], 1.8, 23, 0.18), 2500)
    puff = puff + 0.12 * np.sin(2 * np.pi * np.cumsum(85 - 25 * t / 0.6) / SR) * np.exp(-8 * t) * np.minimum(1, t / 0.03)
    W('cloud', fade(puff, 0.03, 0.12), 'warm air through a band-pass falling 1.2 kHz -> 300 Hz, a faint 85->60 Hz body, 30 ms onset, 0.6 s')

    # whooshes
    W('whoosh', fade(swept_air(0.45, [500, 1400, 2600, 1600, 700], 1.6, 17, 0.5), 0.002, 0.04),
      'air through a band-pass sweeping 500 Hz -> 2.6 kHz -> 700 Hz, 0.45 s, peak at mid-point')
    W('whoosh_2', fade(swept_air(0.3, [700, 2000, 3200, 1200], 1.7, 19, 0.45), 0.002, 0.03),
      'a quicker swish, 700 Hz -> 3.2 kHz -> 1.2 kHz, 0.3 s')

    # footsteps: four calm steps on wood, softened
    steps = [otm(f'step{i}') for i in (1, 2, 3, 4)]
    fs = np.zeros(int(2.0 * SR))
    for i, g in enumerate([0.8, 1.0, 0.85, 0.95]):
        s = lp(steps[i], 5500); place(fs, s / np.max(np.abs(s)), 0.08 + 0.5 * i, g)
    W('footsteps', fade(fs, 0.001, 0.1), "One Too Many's step1-step4 (wood floor, CC0), 0.5 s apart, low-passed at 5.5 kHz",
      'otm/step1-3: "WoodType_1_Footstep_MensDressShoe_.wav" by monte32 (https://freesound.org/people/monte32/sounds/405115/); '
      'otm/step4: "Wood Floor Classic Shoe Footstep 1_10" by Joao_Janz (https://freesound.org/people/Joao_Janz/sounds/504020/)', 'CC0')

    # the Stable Audio takes (door, run, typing, camera_shutter): each a window of one take, finished
    gp = os.path.join(ROOT, 'audio', 'gen_plan.json'); gplan = json.load(open(gp)) if os.path.exists(gp) else {}
    old = json.load(open(os.path.join(OUT, 'plan.json'))) if os.path.exists(os.path.join(OUT, 'plan.json')) else {}
    for name, (take, a, b, gate) in TAKES.items():
        g = next((os.path.join(GEN, take + e) for e in ('.flac', '.wav') if os.path.exists(os.path.join(GEN, take + e))), '')
        if not g:
            if os.path.exists(os.path.join(OUT, name + '.flac')) and name in old:
                plan[name] = old[name]; print(f'{name}: raw take {take} not here, kept the committed flac'); continue
            raise SystemExit(f'{name}: need audio/gen/{take}.wav (python3 tools/sfx_gen.py --only {take})')
        x, sr = sf.read(g, dtype='float64'); x = x[int(a * sr):int(b * sr)]; x = finish_take(x, sr, gate)
        meta = gplan.get(take, {})
        W(name, x, f"Stable Audio 3.0 Small SFX take {take} ({a}-{b} s), finished (onset trim, {'hiss gate, ' if gate else ''}fade): "
                   f"prompt \"{meta.get('prompt', '')}\", seed {meta.get('seed')}",
          'Stable Audio 3.0 Small SFX (q8_0 GGUF via audio.cpp), generated locally in this production', 'Stability AI Community License')


    # ---- the extra cues the engine's cue sheet names ----
    rng = np.random.default_rng
    for i in (1, 2, 3, 4):
        st_ = lp(otm(f'step{i}'), 5500); W(f'step_{i}', fade(st_, 0.0005, 0.02), f"One Too Many's step{i}, low-passed at 5.5 kHz",
                                         'otm/step%d (as footsteps)' % i, 'CC0')
    def soft_note(f, d, k=9.0):
        t = T(d); x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t) + 0.08 * np.sin(6 * np.pi * f * t)
        return fade(x * np.exp(-k * t) * np.minimum(1, t / 0.008), 0.001, 0.03)

    def sq(f, d, odd=(1, 3, 5, 7, 9), rel=0.02, att=0.004):
        """A soft square-ish tone (odd harmonics), flat with short ramps: electronic, not struck."""
        t = T(d); x = sum(np.sin(2 * np.pi * f * k * t) / k for k in odd)
        return x * np.minimum(1, t / att) * np.minimum(1, (d - t) / rel)
    # wrong: two buzzy notes falling (a chime-like pair read as a success chime)
    # (its notes are already in E-flat major; raised to D-flat4/B-flat3 it read as a success chime, 20 % 'an error sound')
    x = np.zeros(int(0.45 * SR)); place(x, sq(233.08, 0.14), 0.0); place(x, sq(196.0, 0.22), 0.17)
    W('wrong', lp(x, 2500), 'two square-ish notes falling, B-flat3 (0.14 s) then G3 (0.22 s), low-passed at 2.5 kHz')
    # clang: a pan (faster decays and a brighter strike than a bell, or it reads as a church bell)
    t = T(0.6); cl = np.zeros_like(t)
    for f, g, k in ((310, 0.8, 9), (523, 1.0, 10), (1187, 0.7, 14), (1840, 0.5, 18), (2710, 0.35, 24), (3990, 0.2, 30)):
        cl += g * np.sin(2 * np.pi * f * t) * np.exp(-k * t)
    cl += 0.9 * bp(rng(41).standard_normal(len(t)), 1500, 8000) * np.exp(-t / 0.01)
    W('clang', fade(cl, 0.0005, 0.08), 'a struck pan: six inharmonic partials (310-3990 Hz) dying fast and a 10 ms bright strike, 0.6 s')
    # stomach_drop: a slide down
    x, ph = glide(700, 160, 0.6, 0.5, 2.5); x = x + 0.15 * np.sin(2 * ph) * np.exp(-3 * T(0.6))
    W('stomach_drop', fade(x * np.minimum(1, T(0.6) / 0.02), 0.002, 0.12), 'a round tone gliding 700 -> 160 Hz over 0.5 s')
    # wobble: a trembling wub
    t = T(0.6); f = 180 * (1 + 0.06 * np.sin(2 * np.pi * 9 * t)); ph = 2 * np.pi * np.cumsum(f) / SR
    x = (np.sin(ph) + 0.3 * np.sin(2 * ph)) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t + 1)) * np.sin(np.pi * t / 0.6) ** 0.7
    W('wobble', fade(x, 0.01, 0.05), 'a 180 Hz tone with a 9 Hz vibrato and tremble, 0.6 s')
    # bird: trilled chirps (plain gliding sines read as a whistle)
    def syl(f0, f1, d, fm=38, depth=0.08):
        t = T(d); f = (f0 + (f1 - f0) * t / d) * (1 + depth * np.sin(2 * np.pi * fm * t)); ph = 2 * np.pi * np.cumsum(f) / SR
        return fade(np.sin(ph) * np.sin(np.pi * t / d) ** 1.2, 0.001, 0.004)
    x = np.zeros(int(0.6 * SR))
    for i, (a, b) in enumerate([(5800, 3600), (6000, 3800), (5600, 3400), (6200, 4200)]): place(x, syl(a, b, 0.055), 0.08 * i, [1, .8, .9, .7][i])
    W('bird', x, 'four 55 ms chirps falling from ~6 to ~3.6 kHz with a 38 Hz flutter, 80 ms apart')
    # battery_low: electronic beeps (soft struck notes read as a success chime)
    # (C6 and F5 are in E-flat major already; raised a minor third the beeps read as a success chime)
    x = np.zeros(int(0.7 * SR)); place(x, sq(1046.5, 0.09, (1, 3, 5)), 0.0); place(x, sq(1046.5, 0.09, (1, 3, 5)), 0.16)
    place(x, sq(698.5, 0.2, (1, 3, 5)), 0.32)
    W('battery_low', lp(x, 6000), 'three square-ish beeps, C6, C6 and a longer F5 below')
    # swell: soft air rising
    W('swell', fade(swept_air(0.8, [300, 600, 1400, 2400], 1.6, 43, 0.85), 0.05, 0.06), 'air through a band-pass rising 300 Hz -> 2.4 kHz, 0.8 s')
    # rain: pink-noise patter with soft low drips (glassy drops over thin air read as frying)
    n = int(1.8 * SR); r = rng(61)
    pk = signal.lfilter([0.049922, -0.095993, 0.050612, -0.004408], [1, -2.494956, 2.017265, -0.522189], r.standard_normal(n))
    x = 0.6 * bp(pk, 400, 7000) * np.sin(np.pi * np.linspace(0, 1, n)) ** 0.4
    for _ in range(60):
        f0 = r.uniform(700, 1600); t = T(0.03)
        place(x, 0.5 * np.sin(2 * np.pi * f0 * t * (1 + 2 * t)) * np.exp(-t / 0.006) * r.uniform(0.3, 1), r.uniform(0, 1.75))
    W('rain', fade(x, 0.2, 0.3), 'pink noise band-passed 400 Hz-7 kHz with 60 soft 0.7-1.6 kHz drips, 1.8 s')
    # grow: three rising plucks
    x = np.zeros(int(0.6 * SR))
    for i, f in enumerate((523.25 * KEY, 659.26 * KEY, 783.99 * KEY)):
        y, _ = glide(f * 0.94, f, 0.3, 0.03, 12); place(x, fade(y, 0.001, 0.05), 0.08 * i, 0.8 + 0.1 * i)
    W('grow', x, 'three round plucks rising E-flat5-G5-B-flat5, 80 ms apart, each with a little upward glide')
    # click: a soft button click
    t = T(0.04); x = np.sin(2 * np.pi * 2400 * t) * np.exp(-t / 0.003) + 0.6 * np.sin(2 * np.pi * 260 * t) * np.exp(-t / 0.01)
    W('click', fade(x, 0.0003, 0.005), 'a 2.4 kHz tick over a 260 Hz body, 40 ms')
    # dim: a falling blip
    y, _ = glide(880 * KEY, 587.33 * KEY, 0.16, 0.08, 14); W('dim', fade(y, 0.002, 0.04), 'a round blip falling C6 -> F5 in 80 ms')


    # ---- fix round 2: the request cards, the YES stamp, the shouted NO ----
    def onset_trim(x, keep):
        a = np.abs(x); i = int(np.argmax(a > a.max() * 0.1)); s0 = max(0, i - int(0.003 * SR)); return fade(x[s0:s0 + int(keep * SR)], 0.001, 0.04)
    for i in (1, 2, 3):
        W(f'card_land_{i}', hp(lp(onset_trim(otm(f'card_slap{i}'), 0.22), 7000), 150),
          f"One Too Many's card_slap{i}, from its onset, 0.22 s, band-limited 150 Hz-7 kHz",
          f'otm/card_slap{i}: "Cards Sounds" by uEffects, https://freesound.org/people/uEffects/sounds/208790/', 'CC0')
    # stamp_yes (ranked over a woodblock-tok version: this one reads more as a stamp, less as a bell)
    t = T(0.45); s2 = otm('stamp2'); s2 = s2 / np.max(np.abs(s2))
    th = np.sin(2 * np.pi * np.cumsum(150 + 80 * np.exp(-t / 0.01)) / SR) * np.exp(-30 * t) * 0.4
    x = np.zeros(int(0.45 * SR)); place(x, hp(s2, 200), 0.0); place(x, th, 0.003); place(x, glass(2093.0, 0.35, 10) * 0.18, 0.012)   # C7: in E-flat major already, kept as it was
    W('stamp_yes', fade(x, 0.0005, 0.06), "One Too Many's stamp2 (high-passed at 200 Hz), a light 230->150 Hz thump and a small C7 glass ping",
      'otm/stamp2: "Stamp" by kermite607, https://freesound.org/people/kermite607/sounds/362624/', 'CC0')
    # shout_no: a tight comic hit that fits the 0.65 s pause after the narrator's "no": whoosh out, thud, boing
    def boing(f0, d, wob=9, depth=0.25):
        t = T(d); f = f0 * (1 + 0.6 * np.exp(-t / 0.04)) * (1 + depth * np.exp(-t / 0.25) * np.sin(2 * np.pi * wob * t))
        ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.exp(-5.5 * t) * np.minimum(1, t / 0.006)
    t = T(0.35)
    thud = np.sin(2 * np.pi * np.cumsum(65 + 110 * np.exp(-t / 0.018)) / SR) * np.exp(-13 * t) + 0.35 * bp(rng(5).standard_normal(len(t)), 250, 2500) * np.exp(-t / 0.012)
    x = np.zeros(int(0.58 * SR))
    place(x, swept_air(0.22, [700, 2200, 3400, 1800], 1.7, 93, 0.7) * 0.8, 0.0)
    place(x, thud * 1.1, 0.15); place(x, boing(240, 0.43), 0.15, 0.75)
    W('shout_no', fade(x, 0.002, 0.08), 'a 0.22 s whoosh outward (700 Hz-3.4 kHz), a low thud at 0.15 s and a 240 Hz cartoon boing (9 Hz spring wobble) over it, 0.58 s')

    # ---- new for Firstborn (each picked with earshot over its alternatives; audio/README.md lists the losers) ----
    firstborn(W, onset_trim)
    # ---- new for You've Changed ----
    youve_changed(W)
    # ---- new for I Told One Person ----
    told(W)

    json.dump(plan, open(os.path.join(OUT, 'plan.json'), 'w'), indent=1)
    print('wrote', ', '.join(f"{k} ({v['dur_s']} s)" for k, v in plan.items()))


ES_SRC = 'earshot make (github.com/Leonxlnx/earshot, v1.0.0), learned from public-domain recordings'
ES_LIC = 'free for any use (earshot renders belong to whoever renders them; sources CC0 / public domain)'


def es(sound, take=1, n=3, seed=11, pitch=None, voice=None):
    """earshot's rendering of a catalogue sound (deterministic by seed): take k of n, mono, 48 kHz"""
    import tempfile
    d = tempfile.mkdtemp(); out = os.path.join(d, 'x.wav')
    cmd = [EARSHOT, 'make', '--sound', sound, '--n', str(n), '--seed', str(seed), '-o', out]
    if pitch: cmd += ['--pitch', pitch]
    if voice: cmd += ['--voice', voice]
    import subprocess; subprocess.run(cmd, check=True, capture_output=True)
    x, sr = sf.read(os.path.join(d, f'x_{take}.wav') if n > 1 else out, dtype='float64')
    x = x.mean(axis=1) if x.ndim > 1 else x
    return x if sr == SR else signal.resample_poly(x, SR, sr)


def played(voice, notes_, vel=0.6, seed=7):
    """notes [(t, note name, velocity share)] on one of earshot's voices (marimba, harp and pizzicato are real
    instruments learned note by note from public-domain recordings), mono"""
    from earshot.synth import phrase
    from earshot.forge import knobs
    y = phrase.play([(t, knobs.hz(nm), v) for t, nm, v in notes_], voice, np.random.default_rng(seed), vel=vel)
    return y.mean(axis=1)


def varispeed(x, semis):
    """pitch and length together (a tape sped up): +4 semitones is 26 % shorter"""
    return signal.resample(x, int(len(x) / 2 ** (semis / 12)))


def firstborn(W, onset_trim):
    # baby_cry: a newborn's brief soft cry. Windows of earshot's baby/cry (a synthesised formant coo and shorter
    # 0.5 s fragments read as a squeaky toy or a cat; a one-second window reads 98 % 'a baby crying')
    b3 = es('baby/cry', 3)
    W('baby_cry', fade(lp(b3[int(0.25 * SR):int(1.25 * SR)], 6000), 0.005, 0.2),
      "earshot baby/cry (seed 11, take 3), 0.25-1.25 s, low-passed at 6 kHz, 0.2 s fade", ES_SRC, ES_LIC)
    b2 = es('baby/cry', 2)
    W('baby_cry_2', fade(lp(b2[int(0.9 * SR):int(1.9 * SR)], 6000), 0.005, 0.2),
      "earshot baby/cry (seed 11, take 2), 0.9-1.9 s, low-passed at 6 kHz, 0.2 s fade", ES_SRC, ES_LIC)
    # sneeze: as recorded it read as a cough (84 %); four semitones up it is a small sneeze (70 % against 30 %)
    W('sneeze', fade(varispeed(es('sneeze/person', 1), 4), 0.002, 0.08),
      'earshot sneeze/person (seed 11, take 1), raised 4 semitones by varispeed (smaller, a child), 0.95 s', ES_SRC, ES_LIC)
    # phone_ring: two electronic trills a major third apart in the key (B-flat5 / D6), 16 alternations a second
    def trill(dur, f1, f2, rate=16):
        t = T(dur); f = np.where(np.floor(t * rate * 2) % 2 > 0, f2, f1); ph = 2 * np.pi * np.cumsum(f) / SR
        return (np.sin(ph) + 0.3 * np.sin(3 * ph) + 0.12 * np.sin(5 * ph)) * np.minimum(1, t / 0.01) * np.minimum(1, (dur - t) / 0.02)
    x = np.zeros(int(1.45 * SR))
    for t0 in (0.0, 0.85): place(x, trill(0.55, 932.33, 1174.66), t0)          # B-flat5, D6
    W('phone_ring', lp(x, 6000), 'two 0.55 s electronic trills (B-flat5/D6 alternating 16 times a second, odd harmonics), 0.3 s apart')
    # ka_ching: earshot's cash register, the strike and the bell, cut at 1.3 s
    W('ka_ching', fade(es('cash_register/open', 3)[: int(1.3 * SR)], 0.002, 0.3),
      'earshot cash_register/open (seed 11, take 3), the first 1.3 s (strike and bell), 0.3 s fade', ES_SRC, ES_LIC)
    # credit_alert: four quick rising marimba notes, the music's own instrument (78 % 'a payment received chime')
    W('credit_alert', played('marimba', [(0, 'Eb5', 0.8), (0.07, 'G5', 0.85), (0.14, 'Bb5', 0.9), (0.21, 'Eb6', 1.0)]),
      "four rising notes E-flat5 G5 B-flat5 E-flat6, 70 ms apart, on earshot's real marimba (VCSL, CC0)", ES_SRC, ES_LIC)
    # gavel: a wooden spoon on the table, two hollow knocks (a woodblock and a table tap read as a drum hit)
    k1, k2 = es('knock/hollow', 1), es('knock/hollow', 2)
    x = np.zeros(int(0.55 * SR)); place(x, norm(k1), 0.0); place(x, norm(k2) * 0.8, 0.17)
    W('gavel', fade(x, 0.0005, 0.05), 'two of earshot knock/hollow (seed 11, takes 1, 2), 0.17 s apart, the second -2 dB', ES_SRC, ES_LIC)
    W('gavel_1', fade(k1, 0.0005, 0.03), 'earshot knock/hollow (seed 11, take 1): one tap', ES_SRC, ES_LIC)
    # coins: a handful dropped into a hand (coins/handful and coin/cup read as glass)
    W('coins', fade(es('coins/floor', 2), 0.001, 0.05), 'earshot coins/floor (seed 11, take 2)', ES_SRC, ES_LIC)
    # party_murmur: a soft hall murmur with no words: two takes of earshot's cafe/busy (murmuring voices and clinking
    # dishes, rebuilt from recordings, no word in it; a seamless 20 s loop) summed, the top softened at 3.5 kHz. Its 7 s
    # windows read 92-98 % 'a crowd murmuring softly in a hall', at most 1 % 'people chanting'. One Too Many's walla read
    # 16-31 % 'chanting' (sound.md: crowd walla once read as chanting and was cut); low-passed at 1.5 kHz either one read
    # as wind
    cb = es('cafe/busy', 1) + es('cafe/busy', 2)
    W('party_murmur', lp(cb, 3500, 4), 'two takes of earshot cafe/busy (seed 11, takes 1 and 2; a seamless 20 s loop) summed, '
      'low-passed at 3.5 kHz (4th order)', ES_SRC, ES_LIC)
    # swoon: a harp glissando falling through E-flat major with a soft falling swish under it
    gl = played('harp', [(0.035 * i, n_, 0.9 - 0.04 * i) for i, n_ in
                         enumerate(['Bb6', 'G6', 'F6', 'Eb6', 'D6', 'C6', 'Bb5', 'Ab5', 'G5', 'F5', 'Eb5'])], vel=0.5)[: int(1.6 * SR)]
    sw = swept_air(0.75, [2600, 1800, 900, 450], 1.6, 31, 0.3)
    x = np.zeros(int(1.6 * SR)); place(x, norm(gl), 0.0); place(x, norm(sw) * 0.45, 0.05)
    W('swoon', fade(x, 0.002, 0.4), "a harp glissando B-flat6 down to E-flat5 (11 notes, 35 ms apart) on earshot's real harp "
      '(VCSL, CC0), a soft swish falling 2.6 kHz -> 450 Hz under it at -7 dB', ES_SRC, ES_LIC)
    # comic stings on pizzicato (marimba and kalimba versions read as a success chime)
    W('sting_1', played('pizzicato', [(0, 'G4', 0.8), (0.2, 'Eb4', 0.9), (0.4, 'Bb3', 1.0)], vel=0.65),
      "a deadpan sting: pizzicato G4, E-flat4, B-flat3 falling, 0.2 s apart (earshot's real pizzicato, VSCO-2 CE / VCSL, CC0)", ES_SRC, ES_LIC)
    W('sting_2', played('pizzicato', [(0, 'Eb4', 0.8), (0.12, 'G4', 0.85), (0.24, 'Bb4', 0.9), (0.42, 'Eb4', 1.0), (0.42, 'Eb3', 0.8)], vel=0.65),
      "a cheeky sting: pizzicato E-flat4 G4 B-flat4 rising, landing on E-flat in octaves (earshot's real pizzicato)", ES_SRC, ES_LIC)
    engine_cues(W)
    review_cues(W)
    # meter_1..3: the meter rising with each name (first name, middle name, surname): a comic "dun, dun, DUN" on low
    # pizzicato climbing the E-flat triad, each note harder. (Alarm beeps read as a success chime and a bell alarm as a
    # phone ringing, which this scene has none of.)
    for i, nm in enumerate(['Eb3', 'G3', 'Bb3']):
        W(f'meter_{i + 1}', played('pizzicato', [(0, nm, 0.7 + 0.15 * i)], vel=0.6 + 0.1 * i),
          f"one low pizzicato note, {nm.replace('b', '-flat')} (earshot's real pizzicato), the {['first', 'second', 'third'][i]} step of the meter", ES_SRC, ES_LIC)



def engine_cues(W):
    """the sounds the Engine's cue sheet names beyond the plan (out/cuesheet.json): small, quiet, mostly pops"""
    # siren: a toy "nee-naw" for "it is an emergency": two soft square-ish tones alternating twice a second, 1.2 s
    x = np.zeros(int(1.25 * SR))
    for i, f in enumerate([932.33, 783.99, 932.33, 783.99]):                       # B-flat5, G5: in the key
        tt = T(0.3); y = sum(np.sin(2 * np.pi * f * k * tt) / k for k in (1, 3, 5)) * np.minimum(1, tt / 0.01) * np.minimum(1, (0.3 - tt) / 0.02)
        place(x, y, 0.3 * i)
    W('siren', lp(x, 5000) * np.linspace(1, 0.7, len(x)), 'a toy siren: B-flat5 and G5 alternating every 0.3 s (odd harmonics), 1.2 s, low-passed at 5 kHz')
    # page_flip: a page turned (earshot page/turn), the first 0.8 s
    W('page_flip', fade(es('page/turn', 1)[: int(0.8 * SR)], 0.002, 0.1), 'earshot page/turn (seed 11, take 1), the first 0.8 s', ES_SRC, ES_LIC)
    # clap: one hand clap (the slow clap lays the cue's n of them at its gap)
    W('clap', fade(es('clap/hands', 1), 0.0005, 0.03), 'earshot clap/hands (seed 11, take 1): one clap', ES_SRC, ES_LIC)
    # applause: a small audience (the graduation; the cap toss's cheer), 2.6 s
    W('applause', fade(es('applause/audience', 1), 0.05, 0.4), 'earshot applause/audience (seed 11, take 1)', ES_SRC, ES_LIC)
    # bank_bell: the bank counter's desk bell
    W('bank_bell', fade(es('bell/desk', 1)[: int(1.6 * SR)], 0.0005, 0.4), 'earshot bell/desk (seed 11, take 1), 1.6 s', ES_SRC, ES_LIC)
    # pot_lid: the giant pot of rice, a lid set down with a ringing clank
    W('pot_lid', fade(es('pot_lid/set', 1), 0.0005, 0.15), 'earshot pot_lid/set (seed 11, take 1)', ES_SRC, ES_LIC)
    # stir: a spoon stirring (earshot spoon/stir, 1.4 s)
    W('stir', fade(es('spoon/stir', 1)[: int(1.4 * SR)], 0.005, 0.15), 'earshot spoon/stir (seed 11, take 1), the first 1.4 s', ES_SRC, ES_LIC)
    # thud: something set down on a table (the house set down, a decision landing): earshot book/place
    W('thud', fade(es('book/place', 1), 0.0005, 0.05), 'earshot book/place (seed 11, take 1): a soft thud on a table', ES_SRC, ES_LIC)
    # clock_tick: the room goes silent and a clock ticks: One Too Many's tick and tock, four of them 0.5 s apart
    tk, tc = otm('tick1'), otm('tock1'); x = np.zeros(int(1.75 * SR))
    for i in range(4): place(x, (tk if i % 2 == 0 else tc) / np.max(np.abs(tk)), 0.5 * i)
    W('clock_tick', fade(x, 0.0005, 0.05), "One Too Many's tick1 and tock1 alternating, four, 0.5 s apart",
      'otm/tick1, tock1: "Clock_Tick_Tock_Loop.wav" by michael_grinnell, https://freesound.org/people/michael_grinnell/sounds/464402/', 'CC0')
    # heartbeat: two lub-dubs (One Too Many's beat)
    hb = otm('beat'); x = np.zeros(int(1.45 * SR)); place(x, hb, 0.0); place(x, hb, 0.75)
    W('heartbeat', fade(lp(x, 2500), 0.002, 0.05), "One Too Many's beat (a heartbeat) twice, 0.75 s apart, low-passed at 2.5 kHz",
      'otm/beat: "heartbeat-80bpm.wav" by loudernoises, https://freesound.org/people/loudernoises/sounds/332820/', 'CC0')
    # receipt: a receipt torn off (One Too Many's paper rip)
    W('receipt', fade(otm('tear'), 0.0005, 0.03), "One Too Many's tear (a quick paper rip)",
      'otm/tear: "Sharp and quick teabag paper envelope rip 1" by FOSSarts, https://freesound.org/people/FOSSarts/sounds/740171/', 'CC0')
    # clink: the cup handed over ("Give him water")
    W('clink', fade(otm('clink3'), 0.0005, 0.05), "One Too Many's clink3 (a glass clink)",
      'otm/clink3: "Glass Clink2.m4a" by RoyalRose, https://freesound.org/people/RoyalRose/sounds/560297/', 'CC0')


def review_cues(W):
    """review of preview 3: every on-screen sound action audible. Picked with earshot (audio/README.md lists the losers)"""
    # crunch: a crunchy bite (the biscuits at midnight), earshot apple/bite: 99.5 % 'a crunchy bite of a biscuit'
    W('crunch', fade(es('apple/bite', 2)[: int(0.6 * SR)], 0.001, 0.08), 'earshot apple/bite (seed 11, take 2), the first 0.6 s', ES_SRC, ES_LIC)
    # snore: earshot's snore in, then a cartoon whistle out (a 1.4 s window alone read as a dog growling): 84-88 %
    t2 = T(0.8); exh = np.sin(2 * np.pi * np.cumsum(900 + 500 * np.sin(np.pi * t2 / 0.8)) / SR) * np.sin(np.pi * t2 / 0.8) ** 1.5
    for k, take in (('snore', 3), ('snore_2', 1)):
        inh = es('snore/person', take)[: int(1.35 * SR)]
        x = np.zeros(int(2.4 * SR)); place(x, fade(inh, 0.02, 0.15), 0.0); place(x, exh * 0.25 * np.max(np.abs(inh)), 1.4)
        W(k, x, f'earshot snore/person (seed 11, take {take}), the first 1.35 s, then a whistled exhale (900-1400-900 Hz, 0.8 s, -12 dB)', ES_SRC, ES_LIC)
    # gulp: a cartoon glunk, a tone falling 520 -> 230 Hz in 0.12 s after a small click (earshot hears a bubble pop)
    rng = np.random.default_rng(5); t = T(0.3)
    g = np.sin(2 * np.pi * np.cumsum(520 * (230 / 520) ** np.minimum(1, t / 0.12)) / SR) * np.exp(-14 * t) * np.minimum(1, t / 0.004)
    g += 0.3 * np.sin(2 * np.pi * 180 * t) * np.exp(-25 * t)
    x = np.zeros(int(0.4 * SR)); place(x, bp(rng.standard_normal(int(0.01 * SR)), 1500, 5000) * 0.3, 0.0); place(x, g, 0.02)
    W('gulp', fade(x, 0.001, 0.05), 'a cartoon gulp: a 10 ms click, then a tone falling 520 -> 230 Hz in 0.12 s with a 180 Hz body')
    # water_slosh: the bucket on the poster hero's head (earshot splash/plunge): 97 % 'water sloshing in a bucket'
    W('water_slosh', fade(es('splash/plunge', 2)[: int(0.7 * SR)], 0.002, 0.15), 'earshot splash/plunge (seed 11, take 2), 0.7 s', ES_SRC, ES_LIC)
    # chatter: the parents' friends gossiping, the cousins arguing: 1.6 s of earshot's cafe voices, unfiltered
    W('chatter', fade(es('cafe/busy', 1)[int(9 * SR):int(10.6 * SR)], 0.1, 0.3), 'earshot cafe/busy (seed 11, take 1), 9.0-10.6 s', ES_SRC, ES_LIC)
    # moth: small wings out of the empty wallet (earshot wings/flap raised 7 semitones, 0.7 s): 99.5 % 'small wings fluttering'
    W('moth', fade(varispeed(es('wings/flap', 2)[: int(1.0 * SR)], 7)[: int(0.7 * SR)], 0.01, 0.15),
      'earshot wings/flap (seed 11, take 2), raised 7 semitones by varispeed, 0.7 s', ES_SRC, ES_LIC)
    # sniff: a short sharp inhale (earshot gasp/breath, its first 0.35 s): 52 % 'a person sniffing', 30 % 'a gasp'
    W('sniff', fade(es('gasp/breath', 1)[: int(0.35 * SR)], 0.002, 0.05), 'earshot gasp/breath (seed 11, take 1), the first 0.35 s', ES_SRC, ES_LIC)
    # huff, sigh: breaths out (earshot blow/puff, sigh/person; earshot hears breath as a whoosh)
    W('huff', fade(es('blow/puff', 1), 0.002, 0.08), 'earshot blow/puff (seed 11, take 1)', ES_SRC, ES_LIC)
    W('sigh', fade(es('sigh/person', 1)[int(0.15 * SR):int(2.2 * SR)], 0.15, 0.4), 'earshot sigh/person (seed 11, take 1), 0.15-2.2 s', ES_SRC, ES_LIC)
    # strain: the house on his back, wood creaking under the weight (earshot floor/creak)
    W('strain', fade(es('floor/creak', 1), 0.005, 0.1), 'earshot floor/creak (seed 11, take 1)', ES_SRC, ES_LIC)
    # lid_creak: the house's roof lifted (earshot door/creak, 0.9 s): 99.5 % 'a door creaking'
    W('lid_creak', fade(es('door/creak', 1)[: int(0.9 * SR)], 0.005, 0.15), 'earshot door/creak (seed 11, take 1), 0.9 s', ES_SRC, ES_LIC)
    # chairs: the family pulling chairs to the table (One Too Many's chair2, 0.9 s): 99 %
    W('chairs', fade(otm('chair2')[: int(0.9 * SR)], 0.005, 0.2), "One Too Many's chair2, the first 0.9 s",
      'otm/chair2: "Chair Scrape mp3" by ME_Studios_Official, https://freesound.org/people/ME_Studios_Official/sounds/656682/', 'CC0')
    # laugh: the sister laughing (earshot laugh/person raised 1.5 semitones, 2 s): 73 % 'a person laughing'
    W('laugh', fade(varispeed(es('laugh/person', 2)[: int(2.0 * SR)], 1.5), 0.005, 0.25),
      'earshot laugh/person (seed 11, take 2), raised 1.5 semitones by varispeed, 1.9 s', ES_SRC, ES_LIC)
    # baby_hmm: a baby's small "hm" (a soft half-second of earshot's baby/cry, low-passed: read as a baby, 41 % crying, 24 % cooing)
    b2 = es('baby/cry', 2)
    W('baby_hmm', fade(lp(b2[int(0.95 * SR):int(1.5 * SR)], 3500, 4), 0.05, 0.2),
      'earshot baby/cry (seed 11, take 2), 0.95-1.5 s, low-passed at 3.5 kHz, soft 50 ms onset', ES_SRC, ES_LIC)
    # lab_beep: two soft beeps (B-flat6): 93 % 'an electronic beep'
    x = np.zeros(int(0.45 * SR))
    for t0 in (0.0, 0.2):
        tt = T(0.1); place(x, np.sin(2 * np.pi * 1864.66 * tt) * np.minimum(1, tt / 0.004) * np.minimum(1, (0.1 - tt) / 0.01), t0)
    W('lab_beep', x, 'two 0.1 s sine beeps on B-flat6, 0.2 s apart')
    # door_slam: the career doors slamming on Doctor, Lawyer, Engineer (earshot door/slam): 99 % 'a door slamming shut'
    W('door_slam', fade(es('door/slam', 1), 0.0005, 0.08), 'earshot door/slam (seed 11, take 1)', ES_SRC, ES_LIC)
    W('door_slam_2', fade(es('door/slam', 2), 0.0005, 0.08), 'earshot door/slam (seed 11, take 2)', ES_SRC, ES_LIC)


def youve_changed(W):
    """You've Changed's new effects. Each was picked with earshot over its alternatives (audio/README.md lists the
    losers): the music is in E-flat major again, so the tonal ones are in E-flat major too."""
    lib = lambda n: sf.read(os.path.join(OUT, n + '.flac'), dtype='float64')[0]
    ring_to = lambda x, d: fade(x[: int(d * SR)], 0.0005, min(0.6, d / 3))      # a ringing note cut to d s, the last third faded
    one = lambda s: es(s, 1, 1)                       # earshot's first take of a design, seed 11

    # the phone: one ring, picked up at once (an earshot phone/ring with a click read 85 %, this one 82 %: it is the
    # library's own ring, the one the 2 a.m. calls use)
    ring = lib('phone_ring'); r = ring[: int(0.32 * SR)].copy(); r[-480:] *= np.linspace(1, 0, 480)
    x = np.zeros(int(0.85 * SR)); place(x, r, 0.0); place(x, norm(one('switch/small')) * 0.7, 0.315)
    W('ring_pickup', fade(x, 0.001, 0.05), "the library's phone_ring, its first 0.32 s, cut off by earshot switch/small (the pickup) at -3 dB",
      ES_SRC, ES_LIC)
    # the dream: a harp glissando up over a soft shimmer; the beach; the pop
    gl = played('harp', [(0.04 * i, n_, 0.5 + 0.04 * i) for i, n_ in enumerate(['Eb5', 'F5', 'G5', 'Bb5', 'C6', 'Eb6', 'F6', 'G6', 'Bb6'])], vel=0.45)
    x = np.zeros(int(1.8 * SR)); place(x, norm(gl), 0.0); place(x, norm(one('heal/glow')) * 0.3, 0.05)
    W('dream_in', fade(x, 0.01, 0.4), "a harp glissando rising E-flat5 -> B-flat6 (9 notes, 40 ms apart, earshot's real harp, VCSL CC0) over "
      'earshot heal/glow at -10 dB', ES_SRC, ES_LIC)
    W('dream_waves', fade(one('waves/sand')[: int(2.0 * SR)], 0.3, 0.5), 'earshot waves/sand, 2.0 s, 0.3 s in, 0.5 s out', ES_SRC, ES_LIC)
    W('dream_pop', fade(one('balloon/burst')[: int(0.4 * SR)], 0.0005, 0.12), 'earshot balloon/burst, its first 0.4 s', ES_SRC, ES_LIC)
    # the silence: crickets
    ck = es('night/crickets', 1, 2)
    W('crickets', fade(ck[: int(2.0 * SR)], 0.15, 0.6), 'earshot night/crickets (seed 11, take 1 of 2), 2.0 s, 0.15 s in, 0.6 s out', ES_SRC, ES_LIC)
    W('crickets_loop', ck[: int(6.0 * SR)], 'earshot night/crickets (seed 11, take 1 of 2), 6 s, for a looped bed', ES_SRC, ES_LIC)
    # the show: curtains, the stage meter
    W('curtains', fade(es('curtain/draw', 2)[: int(1.8 * SR)], 0.01, 0.3), 'earshot curtain/draw (seed 11, take 2), 1.8 s', ES_SRC, ES_LIC)
    for i, nm in enumerate(['Eb6', 'G6', 'Bb6']):
        W(f'stage_{i + 1}', ring_to(played('glockenspiel', [(0, nm, 0.9)], vel=0.55), 1.6),
          f"one glockenspiel ding, {nm.replace('b', '-flat')}: the meter lighting stage {i + 1} (earshot's glockenspiel)", ES_SRC, ES_LIC)
    g = played('glockenspiel', [(0, 'Eb7', 0.85)], vel=0.55); x = np.zeros(int(1.5 * SR)); place(x, norm(g) * 0.85, 0.0); place(x, norm(g), 0.14)
    W('stage_4', fade(x, 0.0005, 0.3), 'two glockenspiel dings on E-flat7, 0.14 s apart: stage 4 lights red (a low pizzicato under it read as a gong)',
      ES_SRC, ES_LIC)
    # stage 1: the hack, the new feature
    W('glitch', one('glitch/stutter'), 'earshot glitch/stutter', ES_SRC, ES_LIC)
    W('feature_chime', ring_to(played('glockenspiel', [(0, 'Eb6', 0.8), (0.1, 'Bb6', 1.0)], vel=0.5), 1.6), 'glockenspiel E-flat6 then B-flat6, 0.1 s apart, 1.6 s',
      ES_SRC, ES_LIC)
    W('toggle_on', one('toggle/up'), 'earshot toggle/up (a small switch, click-clack)', ES_SRC, ES_LIC)
    # stage 2: the spotlight, the memory search
    W('spotlight', one('switch/panel'), 'earshot switch/panel (a big switch thrown)', ES_SRC, ES_LIC)
    W('found', ring_to(played('glockenspiel', [(0, 'G6', 0.8), (0.08, 'Bb6', 0.9), (0.16, 'Eb7', 1.0)], vel=0.5), 1.6), 'glockenspiel G6 B-flat6 E-flat7, 80 ms apart, 1.6 s',
      ES_SRC, ES_LIC)
    x = np.zeros(int(1.6 * SR))
    for i in range(16):
        tt = T(0.04); f = [880, 988, 1109, 1175][i % 4] * 0.84
        place(x, np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.008) * (0.5 + 0.5 * (i % 4 == 0)), 0.1 * i)
    W('loading', fade(lp(x, 4000), 0.001, 0.05), 'soft sine blips (8 ms decay) cycling 739-987 Hz, ten a second, every fourth louder, 1.6 s')
    # stage 3: the group chat
    sd, rc = lib('send'), lib('receive'); x = np.zeros(int(1.5 * SR))
    for y, t0, gg in ((sd, 0.0, 0.8), (rc, 0.25, 0.7), (sd, 0.5, 0.7), (rc, 0.75, 0.6)): place(x, y * gg, t0)
    W('chat_flurry', fade(x, 0.001, 0.2), "the library's send, receive, send, receive, 0.25 s apart, each softer")
    # stage 4: the gavel, the flashback, the ATM
    gv = [one('gavel/strike')] + [es('gavel/strike', 2, 3)]; x = np.zeros(int(0.8 * SR)); place(x, norm(gv[0]), 0.0); place(x, norm(gv[1]) * 0.85, 0.22)
    W('gavel_judge', fade(x, 0.0005, 0.05), 'earshot gavel/strike twice (seed 11, takes 1 and 2), 0.22 s apart, the second -1.4 dB', ES_SRC, ES_LIC)
    W('rewind', one('whoosh_fast/reverse'), 'earshot whoosh_fast/reverse', ES_SRC, ES_LIC)
    W('power_down', ring_to(one('downlifter/synth_fall'), 1.8), 'earshot downlifter/synth_fall (a synthesised fall: the machine powering down), 1.8 s', ES_SRC, ES_LIC)
    W('slump', ring_to(played('pizzicato', [(0, 'Bb3', 0.9), (0.3, 'A3', 0.85), (0.6, 'Ab3', 0.8), (0.9, 'G3', 1.0)], vel=0.6), 1.8),
      "a sad comic fall on pizzicato, B-flat3 A3 A-flat3 G3, 0.3 s apart, 1.8 s (earshot's real pizzicato, VSCO-2 CE / VCSL, CC0)", ES_SRC, ES_LIC)
    # what it means, the four groups
    W('flip', one('paper/card'), 'earshot paper/card (a card flicked and turned)', ES_SRC, ES_LIC)
    W('stomp', varispeed(lib('footsteps'), -5), "the library's footsteps (One Too Many's steps, CC0) lowered 5 semitones by varispeed: heavier, slower",
      'otm/step1-4 (as footsteps)', 'CC0')
    ic = es('ice/crack', 1); sh = played('glockenspiel', [(0.0, 'Bb6', 0.5), (0.06, 'Eb7', 0.45), (0.12, 'G7', 0.4)], vel=0.4)
    x = np.zeros(int(1.2 * SR)); place(x, norm(ic) * 0.9, 0.0); place(x, norm(sh) * 0.25, 0.05)
    W('frost', fade(x, 0.002, 0.2), 'earshot ice/crack (take 1) with a glockenspiel sparkle B-flat6 E-flat7 G7 at -12 dB', ES_SRC, ES_LIC)
    W('sofa_scrape', fade(varispeed(otm('chair2')[: int(1.3 * SR)], -6), 0.01, 0.2), "One Too Many's chair2, its first 1.3 s, lowered 6 semitones (a heavy sofa)",
      'otm/chair2: "Chair Scrape mp3" by ME_Studios_Official, https://freesound.org/people/ME_Studios_Official/sounds/656682/', 'CC0')
    sp = one('sparkle/magic')[: int(1.6 * SR)]
    W('fade_shimmer', fade(sp * np.linspace(1, 0, len(sp)) ** 1.5, 0.02, 0.05), 'earshot sparkle/magic, 1.6 s, fading out', ES_SRC, ES_LIC)
    # yes, you changed
    W('gasp', es('gasp/breath', 2), 'earshot gasp/breath (seed 11, take 2)', ES_SRC, ES_LIC)
    W('paper_tear', fade(one('envelope/tear')[: int(1.3 * SR)], 0.002, 0.15), 'earshot envelope/tear, 1.3 s', ES_SRC, ES_LIC)
    W('update_chime', ring_to(played('celesta', [(0, 'Bb5', 0.7), (0.1, 'Eb6', 0.8), (0.2, 'G6', 0.85), (0.3, 'Bb6', 1.0)], vel=0.5), 1.8),
      'celesta B-flat5 E-flat6 G6 B-flat6, 0.1 s apart, 1.8 s', ES_SRC, ES_LIC)
    W('lock', one('lock/latch'), 'earshot lock/latch (a small latch snapped shut)', ES_SRC, ES_LIC)
    # three steps
    W('zip', fade(one('zipper/jacket')[: int(1.1 * SR)], 0.002, 0.12), 'earshot zipper/jacket, 1.1 s', ES_SRC, ES_LIC)
    W('unroll', fade(one('tape/peel'), 0.005, 0.1), 'earshot tape/peel (paper peeling off a roll)', ES_SRC, ES_LIC)
    W('crumple', fade(one('paper/ball')[: int(1.3 * SR)], 0.002, 0.15), 'earshot paper/ball, 1.3 s', ES_SRC, ES_LIC)
    nt, pp, pb = lib('notify'), lib('pop'), lib('phone_buzz'); x = np.zeros(int(2.4 * SR)); tt = 0.0; k = 0; rng = np.random.default_rng(3)
    while tt < 1.9:
        y = [pb[: int(0.36 * SR)], nt, pb[: int(0.36 * SR)], pp][k % 4]; place(x, y * (0.55 + 0.25 * rng.random()), tt); k += 1; tt += max(0.08, 0.3 * 0.86 ** k)
    W('notif_flood', fade(x, 0.001, 0.3), "the library's phone_buzz, notify and pop piling up, each gap 14 % shorter than the last (0.26 s down to 0.08 s), 2.4 s")
    # one boundary
    W('silent_click', one('toggle/rocker_off'), 'earshot toggle/rocker_off (a rocker switch flipped off)', ES_SRC, ES_LIC)
    W('sofa_sit', fade(es('sofa/sit', 2)[: int(1.3 * SR)], 0.005, 0.25), 'earshot sofa/sit (seed 11, take 2), 1.3 s', ES_SRC, ES_LIC)

    # ---- for the Engine's cue sheet (its names map here through audio/sound_map.json aliases) ----
    pr = one('phone/ring')[: int(0.45 * SR)]
    W('ring_once', fade(pr, 0.001, 0.04), "earshot phone/ring, its first 0.45 s: one ring (the library's trill cut short read 41 % 'a phone ringing', 37 % an alarm clock)",
      ES_SRC, ES_LIC)
    W('pickup', one('switch/small'), 'earshot switch/small: the phone grabbed and answered', ES_SRC, ES_LIC)
    for i in (1, 2, 3, 4):
        W(f'stomp_{i}', varispeed(lp(otm(f'step{i}'), 5500), -5), f"One Too Many's step{i}, low-passed at 5.5 kHz, lowered 5 semitones (one heavy step)",
          'otm/step%d (as footsteps)' % i, 'CC0')
    W('yawn', fade(es('yawn/person', 2)[: int(1.8 * SR)], 0.02, 0.3), 'earshot yawn/person (seed 11, take 2), 1.8 s', ES_SRC, ES_LIC)
    W('drum_roll', fade(one('drum/roll')[: int(1.6 * SR)], 0.01, 0.3), 'earshot drum/roll (a snare roll), 1.6 s', ES_SRC, ES_LIC)
    W('throat_clear', fade(lp(es('cough/person', 2)[: int(0.6 * SR)], 5000), 0.005, 0.1),
      'earshot cough/person (seed 11, take 2), 0.6 s, low-passed at 5 kHz: an "ahem" (take 1 read as a sneeze)', ES_SRC, ES_LIC)
    pw = one('pencil/write')
    W('chalk', fade(pw[: int(1.0 * SR)], 0.01, 0.15), 'earshot pencil/write, 1.0 s: chalk writing on the board (a felt-tip read as a zipper last time)', ES_SRC, ES_LIC)
    W('chalk_stroke', fade(pw[int(0.2 * SR): int(0.55 * SR)], 0.005, 0.06), 'earshot pencil/write, 0.2-0.55 s: one quick stroke', ES_SRC, ES_LIC)
    x = np.zeros(int(0.7 * SR)); place(x, fade(pw[int(0.2 * SR): int(0.45 * SR)], 0.005, 0.04), 0.0); place(x, fade(pw[int(0.6 * SR): int(0.85 * SR)], 0.005, 0.04), 0.3)
    W('chalk_x', x, 'two quick strokes of earshot pencil/write, 0.3 s apart: a chalk cross', ES_SRC, ES_LIC)
    W('sad_note', ring_to(played('harp', [(0, 'C5', 0.7), (0.3, 'G4', 0.8)], vel=0.45), 1.6), "harp C5 falling to G4 (earshot's real harp, VCSL CC0), 1.6 s", ES_SRC, ES_LIC)
    W('tiny_cannon', one('cork/bottle'), 'earshot cork/bottle (a hollow cork pop): the tiny cartoon war', ES_SRC, ES_LIC)
    # ---- the review of preview 2 (design/REVIEW_preview2.md, fixes 3 and 7) ----
    # mobile_ring: earshot's landline ring (ring_once) read as a doorbell. One burst of a modern ringtone, synthesised: a
    # bright trill (B-flat5/D6 alternating 16 times a second, odd harmonics) over the phone's vibration, 0.5 s, cut off
    # as it is picked up (72 % 'a mobile phone ringtone ringing'; melodic ringtone phrases read >99 % as a success chime)
    def trill(dur, f1, f2, rate=16):
        t_ = T(dur); f = np.where(np.floor(t_ * rate * 2) % 2 > 0, f2, f1); ph = 2 * np.pi * np.cumsum(f) / SR
        return (np.sin(ph) + np.sin(3 * ph) / 3 + np.sin(5 * ph) / 5) * np.minimum(1, t_ / 0.006) * np.minimum(1, (dur - t_) / 0.012)
    pbz = lib('phone_buzz')
    x = np.zeros(int(0.53 * SR)); place(x, norm(trill(0.5, 932.33, 1174.66)), 0.0); place(x, norm(pbz[: int(0.5 * SR)]) * 0.5, 0.0)
    W('mobile_ring', lp(x, 7000), "one burst of a synthesised mobile ringtone: a trill B-flat5/D6 (16 a second, odd harmonics) over the library's "
      'phone_buzz at -6 dB, 0.5 s, cut off as it is picked up')
    x = np.zeros(int(0.8 * SR))
    rr = np.zeros(int(0.42 * SR)); place(rr, norm(trill(0.42, 932.33, 1174.66)), 0.0); place(rr, norm(pbz[: int(0.42 * SR)]) * 0.5, 0.0); rr[-240:] *= np.linspace(1, 0, 240)
    place(x, lp(rr, 7000), 0.0); place(x, norm(one('switch/small')) * 0.7, 0.415)
    W('mobile_ring_pickup', fade(x, 0.001, 0.05), 'mobile_ring cut at 0.42 s by the pickup click (earshot switch/small, -3 dB)', ES_SRC, ES_LIC)
    # gavel_bang: gavel_judge (two of earshot's gavel/strike, which already holds two blows) read as a typewriter. One solid
    # wooden bang: earshot knock/hollow with a low wooden body (book/place, low-passed at 1.5 kHz, -6 dB) and a short room
    # tail (filtered noise, RT 0.35 s, wet -13 dB): >99 % 'a single wooden gavel bang', z +5.1
    from scipy.signal import fftconvolve
    x = np.zeros(int(0.35 * SR)); place(x, norm(es('knock/hollow', 1)), 0.0); place(x, norm(lp(es('book/place', 1), 1500)) * 0.5, 0.002)
    rng = np.random.default_rng(4); n = int(0.42 * SR); tt = np.arange(n) / SR
    ir = lp(hp(rng.standard_normal(n) * np.exp(-6.91 * tt / 0.35), 200), 6000); ir[: int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
    tail = fftconvolve(x, ir)[: len(x) + n]; y = np.zeros(len(x) + n); y[: len(x)] += x; y[: len(tail)] += 0.22 * tail / np.max(np.abs(tail)) * np.max(np.abs(x))
    W('gavel_bang', fade(y, 0.0005, 0.08), 'earshot knock/hollow (take 1) over earshot book/place low-passed at 1.5 kHz (-6 dB), with a short room '
      'tail (filtered noise, RT 0.35 s, -13 dB): one solid wooden bang', ES_SRC, ES_LIC)
    W('warm_chord', ring_to(played('harp', [(0, 'Eb4', 0.6), (0.03, 'Bb4', 0.65), (0.06, 'Eb5', 0.7), (0.09, 'G5', 0.75), (0.12, 'Bb5', 0.7)], vel=0.45), 2.0),
      "a harp strum of E-flat major (E-flat4 B-flat4 E-flat5 G5 B-flat5, 30 ms apart; earshot's real harp), 2.0 s", ES_SRC, ES_LIC)


def told(W):
    """I Told One Person's new effects. Each was ranked with earshot over its alternatives (audio/README.md lists the
    losers); the music is in E-flat major again, so the tonal ones are in E-flat major too."""
    from scipy.signal import fftconvolve
    lib = lambda n: sf.read(os.path.join(OUT, n + '.flac'), dtype='float64')[0]
    ring_to = lambda x, d: fade(x[: int(d * SR)], 0.0005, min(0.6, d / 3))
    one = lambda s, **k: es(s, 1, 1, **k)                 # earshot's first take of a design, seed 11

    def played_d(voice, notes_, vel=0.6, seed=7):
        """as played(), but each note may carry its own length: [(t, note, velocity share, seconds)]"""
        from earshot.synth import phrase
        from earshot.forge import knobs
        return phrase.play([(n[0], knobs.hz(n[1])) + tuple(n[2:]) for n in notes_], voice, np.random.default_rng(seed), vel=vel).mean(axis=1)

    def room(x, rt, wet, seed=4):
        """a small hall: filtered noise decaying over rt s (RT60), convolved, mixed wet against the dry peak"""
        r = np.random.default_rng(seed); n = int(rt * 1.2 * SR); tt = np.arange(n) / SR
        ir = lp(hp(r.standard_normal(n) * np.exp(-6.91 * tt / rt), 200), 6000); ir[: int(0.015 * SR)] *= np.linspace(0, 1, int(0.015 * SR))
        tail = fftconvolve(x, ir)[: len(x) + n]; y = np.zeros(len(x) + n); y[: len(x)] += x
        y[: len(tail)] += wet * tail / (np.max(np.abs(tail)) + 1e-12) * np.max(np.abs(x)); return y

    # the tracking update: a quick rising FM bell arpeggio (81 % 'a pleasant notification ding', 14 % a doorbell; glockenspiel
    # and celesta pairs, a kalimba pair, earshot's coin/bright and single dings read as a doorbell or an error sound)
    W('track_ding', ring_to(played('fm_bell', [(0, 'Eb6', 0.7), (0.07, 'G6', 0.85), (0.14, 'Bb6', 1.0)], vel=0.45), 1.2),
      "earshot's FM bell, E-flat6 G6 B-flat6, 70 ms apart, ringing 1.2 s: the tracking update", ES_SRC, ES_LIC)
    # the whisper swish: a soft warm breath of air. Formant-filtered noise "whispers" read as a snake hissing or crisp hi-hats
    # and would only crowd the narrator's own voice; a smooth breath is the gesture, the picture is the whisper
    W('whisper', fade(lp(swept_air(0.65, [450, 1200, 2000, 1100, 550], 1.7, 17, 0.45), 5000), 0.01, 0.08),
      'air through a band-pass sweeping 450 Hz -> 2 kHz -> 550 Hz, 0.65 s, low-passed at 5 kHz: a soft breath, the whisper')
    # the vault door: whoosh, slam, boom, bolt (99 % 'a heavy metal vault door slamming shut and locking', z +3.6)
    x = np.zeros(int(2.0 * SR)); place(x, norm(one('whoosh/heavy')) * 0.5, 0.0)
    place(x, norm(varispeed(one('door/slam'), -5)), 0.42); place(x, norm(lp(one('boom/heavy'), 300)) * 0.5, 0.42)
    place(x, norm(varispeed(one('lock/latch'), -7)) * 0.6, 0.8)
    W('vault_clunk', fade(x, 0.01, 0.4), 'earshot whoosh/heavy (-6 dB), door/slam 5 semitones down at 0.42 s with boom/heavy low-passed at 300 Hz '
      '(-6 dB), lock/latch 7 semitones down at 0.8 s (-4.4 dB): a heavy vault door swung shut and bolted', ES_SRC, ES_LIC)
    # the same door in two parts, for the Engine's swing (on "vault") and shut (half a second later): the whoosh alone, and
    # the slam, boom and bolt from the slam's onset
    W('vault_swing', fade(x[: int(0.5 * SR)], 0.01, 0.12), 'vault_clunk, its first 0.5 s: the heavy door swinging (earshot whoosh/heavy)', ES_SRC, ES_LIC)
    W('vault_slam', fade(x[int(0.415 * SR):], 0.002, 0.4), 'vault_clunk from 0.415 s: the slam 5 semitones down, the low boom and the bolt', ES_SRC, ES_LIC)
    # the over-easy spin: a free-spinning dial (100 % 'a metal dial spinning fast, clicking', z +4.4; a ratchet read as a rattlesnake)
    W('vault_spin', fade(varispeed(one('bicycle/freewheel'), 3)[: int(1.4 * SR)], 0.01, 0.2),
      'earshot bicycle/freewheel 3 semitones up by varispeed, 1.4 s: the vault dial spinning far too freely', ES_SRC, ES_LIC)
    # papers flying (97 % 'papers flying and fluttering'; page turns alone read as fire crackling)
    x = np.zeros(int(1.5 * SR)); place(x, norm(varispeed(one('cloth/flag'), 4)[: int(1.0 * SR)]) * 0.7, 0.0)
    place(x, fade(lp(es('page/turn', 1)[: int(0.5 * SR)], 7000), 0.003, 0.1) * 0.8, 0.3)
    W('paper_flurry', fade(x, 0.003, 0.3), 'earshot cloth/flag 4 semitones up (-3 dB), then page/turn low-passed at 7 kHz at 0.3 s: papers flying',
      ES_SRC, ES_LIC)
    # the parcel tiptoeing (96 % 'a sneaky tiptoeing pizzicato tune'; marimba and a wider pizzicato figure read as an error sound)
    notes = [(0.0, 'G3'), (0.18, 'C4'), (0.36, 'G3'), (0.54, 'D4'), (0.72, 'G3'), (0.9, 'Eb4'), (1.08, 'D4'), (1.26, 'C4')]
    W('tiptoe', played_d('pizzicato', [(t, n, 0.7 + 0.05 * (i % 2), 0.1) for i, (t, n) in enumerate(notes)], vel=0.55),
      "a sneaky tiptoe on earshot's real pizzicato (VSCO-2 CE / VCSL, CC0): G3 C4 G3 D4 G3 E-flat4 D4 C4, 0.18 s apart, each 0.1 s", ES_SRC, ES_LIC)
    # the prayer group: a soft organ chord in a small hall (99 % 'a soft church organ chord', z +3.4). Church bells (earshot's
    # church bell, hand bell and tubular bell, with and without a hall) all read as a gong or a doorbell, so there is no bell
    hz = lambda m: 440 * 2 ** ((m - 69) / 12); r = np.random.default_rng(1); d = 2.0; t = T(d); y = np.zeros_like(t)
    for f in (hz(51), hz(58), hz(63), hz(67), hz(70)):                    # E-flat3 B-flat3 E-flat4 G4 B-flat4
        det = 1 + r.uniform(-0.0015, 0.0015)
        for h, g in ((0.5, 0.6), (1, 1.0), (1.5, 0.25), (2, 0.7), (3, 0.35), (4, 0.4), (5, 0.12), (6, 0.15), (8, 0.12)):
            if f * h < 10000: y += g * np.sin(2 * np.pi * f * h * det * t + r.uniform(0, 6))
    click = bp(r.standard_normal(len(t)), 1500, 6000) * np.exp(-t / 0.006) * 0.4 * 5
    y = lp(y * np.minimum(1, t / 0.06) * np.clip((d - t) / 0.6, 0, 1) * (1 + 0.03 * np.sin(2 * np.pi * 6.2 * t)) + click, 5000)
    W('organ_chord', room(y, 2.2, 0.4)[: int(3.2 * SR)], 'a pipe-organ-like chord of E-flat major (E-flat3 B-flat3 E-flat4 G4 B-flat4; '
      "drawbar partials 16' to 1', a key click, a 6.2 Hz tremulant) held 2 s in a small hall (RT 2.2 s, wet -8 dB)")
    # the bird (after the review: the robin and the wings raised in pitch read as a record scratch): a light flutter of a
    # pigeon's wings at their own pitch, darkened (91 % 'small wings fluttering', 8 % a record scratch), then three short
    # innocent tweets falling 4.2 -> 3.0 kHz. Every real chirp tried (earshot's robin, its forest dawn) read as a record
    # scratch or a squeaky toy in a window this short; this pair reads 33 % bird, 43 % squeaky toy, 20 % record scratch
    def tweet(f0, f1, d, h2=0.25):
        t_ = T(d); ph_ = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t_ / d)) / SR
        return fade((np.sin(ph_) + h2 * np.sin(2 * ph_)) * np.sin(np.pi * t_ / d) ** 1.2, 0.001, 0.004)
    fl = fade(lp(es('wings/flap', 1)[int(0.1 * SR): int(0.7 * SR)], 2500), 0.01, 0.15)
    W('wing_flutter', fl, 'earshot wings/flap (take 1 of 3), 0.1-0.7 s at its own pitch, low-passed at 2.5 kHz: a light flutter', ES_SRC, ES_LIC)
    tw = np.zeros(int(0.35 * SR)); place(tw, tweet(4200, 3000, 0.05), 0.0); place(tw, tweet(4400, 3200, 0.05), 0.09); place(tw, tweet(4300, 3600, 0.07), 0.18)
    x = np.zeros(int(1.0 * SR)); place(x, norm(fl) * 0.8, 0.0); place(x, norm(tw) * 0.63, 0.3)
    W('bird_tweet', fade(norm(tw), 0.001, 0.05), 'three short innocent tweets (4.2 -> 3.0, 4.4 -> 3.2 and 4.3 -> 3.6 kHz, 50-70 ms, 90 ms apart): '
      'the bird landing on the sill')
    W('bird_flutter', fade(x, 0.003, 0.1), "wing_flutter, then three short tweets at 0.3 s (sines with a little octave, 4.2 -> 3.0 kHz, "
      "4.4 -> 3.2 kHz and 4.3 -> 3.6 kHz, 50-70 ms, 90 ms apart, -4 dB): the bird flying through", ES_SRC, ES_LIC)
    # the scooter: a small motorbike puttering past (56 % 'a small motorbike driving past'; the bike as rendered, or 5
    # semitones up, read as a helicopter; a synthesised two-stroke putt as a lawn mower or a helicopter)
    mp = one('motorcycle/pass'); k = int(np.argmax(np.convolve(np.abs(mp), np.ones(4800) / 4800, mode='same')))
    m2 = varispeed(mp, 2); k2 = int(k / 2 ** (2 / 12))
    W('scooter', fade(m2[max(0, k2 - int(1.5 * SR)): k2 + int(1.3 * SR)], 0.3, 0.6),
      'earshot motorcycle/pass 2 semitones up by varispeed (a smaller engine), 2.8 s around its closest pass', ES_SRC, ES_LIC)
    # the EXPRESS van zooming off (83 % 'a car zooming away')
    pc = one('pass/car')
    W('van_zoom', fade(varispeed(pc[int(len(pc) * 0.42):], 3)[: int(2.0 * SR)], 0.01, 0.6),
      'earshot pass/car from 42 % of the way through (the car going away), 3 semitones up, 2 s', ES_SRC, ES_LIC)
    # the street: windows and doors popping open (81 %, 72 %, 99 %)
    wo = one('window/open'); do = one('door/opening')
    W('window_open', fade(wo[: int(0.7 * SR)], 0.002, 0.15), 'earshot window/open, its first 0.7 s (the latch and the sash)', ES_SRC, ES_LIC)
    W('door_pop', fade(do[: int(0.7 * SR)], 0.002, 0.15), 'earshot door/opening, its first 0.7 s (the handle and the latch)', ES_SRC, ES_LIC)
    x = np.zeros(int(2.4 * SR))
    for y_, t0, g in ((wo[: int(0.55 * SR)], 0.0, 0.9), (do[: int(0.55 * SR)], 0.38, 1.0), (wo[: int(0.5 * SR)], 0.7, 0.8), (lib('pop_2'), 0.95, 0.4),
                      (do[: int(0.5 * SR)], 1.15, 0.9), (wo[: int(0.5 * SR)], 1.4, 0.8), (lib('pop'), 1.6, 0.4)):
        place(x, fade(norm(y_), 0.002, 0.08) * g, t0)
    W('street_open', fade(x, 0.002, 0.3), "earshot window/open and door/opening, five of them in 1.6 s, with two of the library's pops: "
      'the street opening up', ES_SRC, ES_LIC)
    # the drawer, clicked and locked (>99 %, z +3.1)
    x = np.zeros(int(1.0 * SR)); place(x, norm(one('close/drawer')), 0.0); place(x, norm(one('lock/latch')) * 0.8, 0.45)
    W('drawer_lock', fade(x, 0.002, 0.15), 'earshot close/drawer, then lock/latch at 0.45 s (-2 dB): the drawer pushed shut and locked', ES_SRC, ES_LIC)
    # the shop door's bell (52 % 'a small bell jingling on a shop door', z +3.2; take 1 and a hand-bell jingle read as a doorbell)
    W('shop_bell', ring_to(es('bell/shop', 2, 3), 2.2), 'earshot bell/shop (seed 11, take 2 of 3): a small shop door bell jingling', ES_SRC, ES_LIC)
    # the tumbleweed: a lonely wind howling with a dry rustle rolling through (61 % 'a lonely desert wind howling'; gusts and
    # rustling leaves read as fire crackling or static)
    ww = one('wind/window'); x = np.zeros(int(2.6 * SR)); place(x, fade(ww[int(1 * SR): int(3.6 * SR)], 0.5, 0.8), 0.0); lv = one('step/leaves')
    for t0, g in ((0.7, 0.25), (1.05, 0.3), (1.4, 0.22)): place(x, norm(lp(lv[: int(0.3 * SR)], 5000)) * g * np.max(np.abs(ww)), t0)
    W('tumbleweed', fade(x, 0.3, 0.6), 'earshot wind/window (howling through a gap), 1.0-3.6 s, with three dry rustles of step/leaves '
      '(low-passed at 5 kHz, -11 dB) rolling through', ES_SRC, ES_LIC)
    # the mirror (>99 % 'a magical glassy shimmer', z +4.1)
    W('mirror_shimmer', ring_to(one('shine/sweep'), 1.6), 'earshot shine/sweep: a shimmer sweeping across', ES_SRC, ES_LIC)
    # the clock's hands racing from nine to six (>99 % 'a fast spinning whoosh, time racing by'; accelerating ticks read as a drum roll)
    W('clock_spin', fade(one('whoosh/spin')[int(0.5 * SR): int(1.9 * SR)], 0.05, 0.25), 'earshot whoosh/spin, 0.5-1.9 s: time racing by', ES_SRC, ES_LIC)
    # the PLAN scroll thumbing a ride: a little horn, twice (z +4.4)
    hn = varispeed(one('car_horn/honk'), 7); x = np.zeros(int(0.7 * SR)); place(x, hn[: int(0.13 * SR)], 0.0); place(x, hn[: int(0.18 * SR)], 0.22)
    W('toy_horn', fade(x, 0.002, 0.05), 'earshot car_horn/honk 7 semitones up, two short beeps (0.13 s, 0.18 s): a small horn', ES_SRC, ES_LIC)
    # ---- for the Engine's cue sheet ----
    # boing: the supplier popping out of the parcel: a jaw-harp boing on E-flat3, a buzzy tone through a band-pass that
    # sweeps down from 2.6 kHz and wobbles at 10 Hz (75 % 'a cartoon boing', z +4.3; a plain spring tone, as in shout_no,
    # read 67 % as an error sound)
    t = T(0.6); ph = 2 * np.pi * 155.56 * t * (1 + 0.03 * np.sin(2 * np.pi * 10 * t)); saw = sum(np.sin(k * ph) / k for k in range(1, 30))
    fc = 400 + 2200 * np.exp(-t / 0.12) * (0.6 + 0.4 * np.sin(2 * np.pi * 10 * t)); y = np.zeros_like(saw); hop = 256
    for s0 in range(0, len(saw), hop):
        b_, a_ = signal.butter(2, [max(80, fc[s0] / 1.6), min(SR / 2.3, fc[s0] * 1.6)], 'bandpass', fs=SR)
        seg = saw[max(0, s0 - 2048): s0 + hop]; y[s0:s0 + hop] = signal.lfilter(b_, a_, seg)[-len(saw[s0:s0 + hop]):]
    W('boing', fade(y * np.exp(-4 * t) * np.minimum(1, t / 0.005), 0.001, 0.08),
      'a jaw-harp boing: a buzzy E-flat3 (155.6 Hz, 29 harmonics, a 10 Hz wobble) through a band-pass sweeping down from 2.6 kHz, 0.6 s')
    W('drawer_open', fade(one('open/drawer'), 0.002, 0.08), 'earshot open/drawer (a wooden drawer slid open, its runners and a soft knock)', ES_SRC, ES_LIC)
    W('drawer_close', fade(one('close/drawer'), 0.002, 0.08), 'earshot close/drawer (a wooden drawer pushed shut and its knock)', ES_SRC, ES_LIC)
    W('key_turn', fade(one('lock/key'), 0.002, 0.06), 'earshot lock/key (a key turned in a lock): the drawer locked on "Keep it"', ES_SRC, ES_LIC)
    # the final cue sheet: the freeze becoming an ice block, the van's engine and door, the coins off the scales
    W('ice_crack', fade(hp(es('ice/crack', 2)[: int(0.6 * SR)], 1500), 0.001, 0.15),
      'earshot ice/crack (seed 11, take 2 of 3), 0.6 s, high-passed at 1.5 kHz: a crisp, light ice crackle', ES_SRC, ES_LIC)
    W('engine_idle', fade(one('car_engine/start'), 0.01, 0.6), 'earshot car_engine/start (the starter cranking, then idling), 3.6 s: the van waiting', ES_SRC, ES_LIC)
    W('van_door_slam', fade(one('car_door/slam'), 0.0005, 0.08), 'earshot car_door/slam (a car door slammed shut, heavy and close): the van doors on "shipped"', ES_SRC, ES_LIC)
    W('coin_drop', fade(one('coin/drop'), 0.0005, 0.1), 'earshot coin/drop (a coin dropped on a wooden table, bouncing and spinning to rest): a coin off the scales', ES_SRC, ES_LIC)


def mum(W):
    """Your Mum Discovers WhatsApp's new effects (`--mum` renders only these and merges them into plan.json; `--only a,b`
    renders only the named ones). Original sounds throughout: no real app's notification, ringtone or keyboard sound.
    The music is in E-flat major again, so the tonal ones are in E-flat major too. Each was checked with earshot against
    its description and what it could be mistaken for (tools/sfx_check.py; audio/README.md lists the variants that lost)."""
    from earshot.forge import knobs
    from earshot.synth import phrase
    hz = lambda n: float(knobs.hz(n))
    rng = np.random.default_rng
    lib = lambda n: sf.read(os.path.join(OUT, n + '.flac'), dtype='float64')[0]
    ring_to = lambda x, d: fade(x[: int(d * SR)], 0.0005, min(0.6, d / 3))
    one = lambda s_, a=0.0, b=None: es(s_, 1, 1)[int(a * SR): int(b * SR) if b else None]
    def notes(voice, ns, vel=0.6, seed=7):
        """[(t, note name, velocity share[, seconds])] on one of earshot's voices; note names go in as names (a number
        under 128 would be read as MIDI)"""
        return phrase.play(list(ns), voice, np.random.default_rng(seed), vel=vel).mean(axis=1)

    # the MESSAGE n card (five times, and it must stay pleasant): two round sine pops rising a fourth (B-flat5, E-flat6,
    # 90 ms apart) with a short damped marimba E-flat6 on the second (real marimba, VCSL CC0). It reads >99 % 'a message
    # notification pop' and 62 % 'a pleasant notification ding' against an error sound (20 %); the first version, a marimba
    # pair over a vibration buzz, read 80 % a doorbell, and pairs on FM bell, kalimba, glockenspiel, music box and earshot's
    # notify designs read as a doorbell or an error sound. Not the library's receive (the messages arriving in the chat) or notify
    def bloop(f0, f1, d=0.09, k=38):
        y, ph2 = glide(f0, f1, d, 0.03, k); return fade(y + 0.15 * np.sin(2 * ph2) * np.exp(-50 * T(d)), 0.001, 0.02)
    x = np.zeros(int(0.5 * SR)); place(x, bloop(hz('Bb5') * 0.6, hz('Bb5')), 0.0); place(x, bloop(hz('Eb6') * 0.6, hz('Eb6')), 0.09)
    mb = notes('marimba', [(0, 'Eb6', 1.0)], vel=0.5)[: int(0.35 * SR)]; place(x, fade(mb, 0.0005, 0.175) * 0.5, 0.09)
    W('msg_card', fade(x, 0.0005, 0.05), "two round sine pops gliding up to B-flat5 and E-flat6, 90 ms apart, with a short damped marimba E-flat6 "
      "(earshot's marimba, VCSL CC0) on the second: the MESSAGE n card", ES_SRC, ES_LIC)

    # the phone buzzing on the table (the coffee table in Q01, the bedside table at 6 a.m.): earshot phone/vibrate, two
    # bursts 0.75 s apart
    pv = one('phone/vibrate'); x = np.zeros(int(1.45 * SR)); place(x, norm(pv[: int(0.6 * SR)]), 0.0); place(x, norm(pv[: int(0.6 * SR)]) * 0.95, 0.75)
    W('buzz_table', fade(x, 0.002, 0.05), 'earshot phone/vibrate (a phone vibrating on a table, a buzzing rattle), its first 0.6 s twice, 0.75 s apart',
      ES_SRC, ES_LIC)
    # the phone hopping on the table: a short buzz and the phone landing (earshot tap/fingertip, low-passed)
    def rattle_buzz(dur, seed):
        b = buzz_pulse(dur, f=172, seed=seed); t_ = T(dur)
        knock = bp(rng(seed + 50).standard_normal(len(t_)), 300, 2200) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 86 * t_))) \
            * np.minimum(1, t_ / 0.03) * np.minimum(1, (dur - t_) / 0.04)
        return b + 0.35 * knock * np.abs(b).max() / (np.abs(knock).max() + 1e-9)
    x = np.zeros(int(0.55 * SR)); place(x, norm(rattle_buzz(0.22, 7)) * 0.8, 0.0); place(x, norm(lp(one('tap/fingertip'), 4000)) * 0.9, 0.25)
    W('phone_hop', fade(x, 0.002, 0.05), 'a 0.22 s vibration burst with a woody rattle, then the phone landing on the table (earshot tap/fingertip, '
      'low-passed at 4 kHz) at 0.25 s', ES_SRC, ES_LIC)

    # glitter falling from the sky: 26 tiny glockenspiel-like pings in E-flat major pentatonic, falling from B-flat7 to
    # E-flat6 over 2 s, over soft high air
    def glitter(dur=2.2, seed=31, n=26):
        r = rng(seed); y = np.zeros(int((dur + 0.6) * SR)); scale = ['Eb6', 'F6', 'G6', 'Bb6', 'C7', 'Eb7', 'F7', 'G7', 'Bb7']
        for i in range(n):
            u = i / n; t0 = u * dur * 0.9 + r.uniform(0, 0.05)
            k = int(np.clip(len(scale) - 1 - u * (len(scale) - 1) + r.integers(-2, 3), 0, len(scale) - 1))
            place(y, bell(hz(scale[k]), 0.6, 9.0, ((1, 1, 1), (2.76, 0.2, 2.0), (5.4, 0.05, 3.0))) * (0.35 + 0.65 * np.sin(np.pi * min(1, u * 1.15))) * r.uniform(0.5, 1.0), t0)
        y += 0.12 * air(len(y) / SR, 5000, 14000, seed + 1, 0.8) * np.exp(-1.4 * T(len(y) / SR))
        return fade(y, 0.01, 0.4)
    W('glitter', glitter(), '26 tiny bell pings (partials 1, 2.76, 5.4) in E-flat major pentatonic falling from B-flat7 to E-flat6 over 2 s, '
      'over soft 5-14 kHz air: glitter falling')

    # the forward: earshot send/swoosh (a short thin swoosh), >99 % 'a fast whoosh of something sent flying away'; a band-
    # passed air sweep with a tonal flick read 72 % a laser
    W('forward_whoosh', fade(one('send/swoosh'), 0.002, 0.05), 'earshot send/swoosh (a thin stick swung fast through the air, a short swoosh): '
      'a message forwarded, sent flying', ES_SRC, ES_LIC)

    # "Your heart rate is now a sport": a monitor beep on B-flat5 speeding up, ten beeps in 1.3 s (gaps 0.24 -> 0.06 s)
    gaps = np.geomspace(0.24, 0.06, 9); ts = np.concatenate([[0], np.cumsum(gaps)]); x = np.zeros(int((ts[-1] + 0.3) * SR))
    for t0 in ts:
        tt = T(0.075); place(x, (np.sin(2 * np.pi * 932.33 * tt) + 0.15 * np.sin(4 * np.pi * 932.33 * tt)) * np.minimum(1, tt / 0.004) * np.minimum(1, (0.075 - tt) / 0.01), t0)
    W('heart_monitor', fade(x, 0.001, 0.05), 'a heart-monitor beep (75 ms, B-flat5 with a little octave), ten beeps speeding up, gaps 0.24 -> 0.06 s')

    # the voice note's kettle: earshot kettle/whistle, its full whistle (3.3-5.5 s), lowered 4 semitones (shrill at 3.4-4.7 kHz)
    kt = one('kettle/whistle')
    # kettle_swell: the whistle coming to the boil, 1.2 s from its breathy start (2.6 s into the take, lowered 2 semitones),
    # so it swells into the pause after "kettle," and is gone by "a door" (96 % 'a kettle whistling'; a window of the full
    # whistle alone read as a scream)
    W('kettle_swell', fade(lp(varispeed(kt[int(2.6 * SR): int(4.4 * SR)], -2), 9000)[: int(1.2 * SR)], 0.05, 0.35),
      'earshot kettle/whistle from 2.6 s (the breath turning into the whistle), lowered 2 semitones, 1.2 s, low-passed at 9 kHz, '
      '0.35 s fade: placed in the pause before "a door"', ES_SRC, ES_LIC)
    W('kettle', fade(lp(varispeed(kt[int(3.3 * SR): int(5.5 * SR)], -4), 9000), 0.05, 0.3),
      'earshot kettle/whistle (a kettle whistling on the stove), 3.3-5.5 s, lowered 4 semitones by varispeed, low-passed at 9 kHz', ES_SRC, ES_LIC)

    # the voice-note play/pause button and the record buttons: earshot's clicks (a soft tap with a tonal blip read as a
    # water drop, 87-94 %)
    W('play_click', fade(one('click/mouse'), 0.0005, 0.03), 'earshot click/mouse (a mouse button clicked): the voice-note play or pause button', ES_SRC, ES_LIC)
    W('rec_start', fade(one('success/click'), 0.0005, 0.03), 'earshot success/click (a small click and a brighter click after it): the record button', ES_SRC, ES_LIC)
    W('rec_stop', fade(one('click/trackpad'), 0.0005, 0.03), 'earshot click/trackpad (a trackpad clicked): the recording stopped', ES_SRC, ES_LIC)

    # typing on a phone screen (soft light key taps; fingertip and tone taps read as popcorn), the typing dots, one screen tap
    tl = lp(one('type/light'), 8000)
    def taps(n, seed, src, gmin=0.08, gmax=0.15):
        r = rng(seed); t0 = 0.0; y = np.zeros(int((n * gmax + 0.3) * SR))
        for _ in range(n): place(y, norm(src) * r.uniform(0.6, 1.0), t0); t0 += r.uniform(gmin, gmax)
        return y[: int((t0 + 0.15) * SR)]
    W('typing_taps', fade(taps(10, 3, tl), 0.0005, 0.05), 'ten light key taps (earshot type/light, low-passed at 8 kHz), 80-150 ms apart: '
      'a thumb typing on a phone', ES_SRC, ES_LIC)
    W('screen_tap', fade(one('click/trackpad'), 0.0003, 0.02), 'earshot click/trackpad: a tap on a phone screen button', ES_SRC, ES_LIC)
    x = np.zeros(int(1.7 * SR))
    for k in range(2):
        for i, nm in enumerate(('Eb6', 'G6', 'Bb6')):
            tt = T(0.09); place(x, np.sin(2 * np.pi * hz(nm) * tt) * np.exp(-tt / 0.025) * np.minimum(1, tt / 0.004), k * 0.75 + i * 0.16, 0.7 + 0.15 * i)
    W('typing_dots', fade(x, 0.0005, 0.05), 'the typing dots: three soft sine blips rising E-flat6 G6 B-flat6, 0.16 s apart, twice')
    # the delete key held: a light key tap repeated faster and faster, 0.16 -> 0.075 s apart over 1.6 s (faster read as a
    # machine gun or a drum roll)
    r = rng(8); x = np.zeros(int(1.9 * SR)); t0 = 0.0; tk = one('type/light')[: int(0.15 * SR)]
    while t0 < 1.6:
        place(x, norm(tk) * (0.75 + 0.25 * r.random()), t0); t0 += 0.16 * (0.075 / 0.16) ** (t0 / 1.6)
    W('delete_run', fade(lp(x, 8000), 0.0005, 0.08), 'one light key tap (earshot type/light) repeated faster and faster, 0.16 -> 0.075 s apart, '
      '1.6 s: the delete key held down, the paragraph deleting itself', ES_SRC, ES_LIC)

    # the scoreboard: a referee's whistle and a sports crowd cheering (2 s of earshot crowd/cheer)
    W('referee_whistle', fade(one('whistle/referee'), 0.001, 0.05), 'earshot whistle/referee (a referee whistle, a short shrill blast)', ES_SRC, ES_LIC)
    c3 = norm(es('crowd/cheer', 3, 3)[int(0.3 * SR): int(2.3 * SR)]); c1 = norm(es('crowd/cheer', 1, 3)[int(2.5 * SR): int(4.5 * SR)]); n_ = min(len(c1), len(c3))
    W('crowd_cheer', fade(c3[:n_] + 0.7 * c1[:n_], 0.05, 0.6), 'earshot crowd/cheer (seed 11), take 3 at 0.3-2.3 s with take 1 at 2.5-4.5 s (-3 dB): '
      'a crowd cheering and whooping (one window alone read as applause)', ES_SRC, ES_LIC)

    # "the final boss is coming": an 8-bit slam (a square wave diving 420 -> 60 Hz with chip noise), a quick falling
    # arpeggio C5 G4 E-flat4 C4, "dun, dun" on C3, then a held A-flat2 + E-flat3 sagging with vibrato
    def sqw(f, d, duty=0.5, vib=0.0, sag=0.0):
        t_ = T(d); ff = f * (1 + vib * np.sin(2 * np.pi * 6 * t_) * np.minimum(1, t_ / 0.2)) * (1 - sag * t_ / d)
        ph_ = np.cumsum(ff) / SR % 1.0; return lp(np.where(ph_ < duty, 1.0, -1.0), 5000) * np.minimum(1, t_ / 0.003) * np.minimum(1, (d - t_) / 0.02)
    def chip_noise(d, seed=2, lpf=3000):
        n = int(d * SR); v = np.repeat(rng(seed).choice([-1.0, 1.0], n // 24 + 1), 24)[:n]; return lp(v, lpf) * np.exp(-T(d) / (d / 4))
    t_ = T(0.4); ph_ = np.cumsum(420 * (60 / 420) ** np.minimum(1, t_ / 0.25)) / SR % 1.0
    slam = np.where(ph_ < 0.5, 1.0, -1.0) * np.exp(-t_ / 0.14) * 0.8 + chip_noise(0.4, 3, 2500) * 0.6
    W('boss_hit', fade(slam, 0.0005, 0.08), 'an 8-bit slam: a square wave diving 420 -> 60 Hz in 0.25 s with chip noise, 0.4 s: the boss bar slamming in')
    x = np.zeros(int(1.7 * SR)); place(x, slam, 0.0)
    for i, nm in enumerate(('C5', 'G4', 'Eb4', 'C4')): place(x, sqw(hz(nm), 0.06, 0.25) * 0.35, 0.12 + 0.055 * i)
    place(x, sqw(hz('C3'), 0.12) * 0.55, 0.42); place(x, sqw(hz('C3'), 0.12) * 0.55, 0.6)
    place(x, (sqw(hz('Ab2'), 0.9, 0.5, 0.012, 0.03) + 0.5 * sqw(hz('Eb3'), 0.9, 0.25, 0.012, 0.03)) * 0.55 * np.exp(-T(0.9) * 1.2), 0.8)
    W('boss_sting', fade(x, 0.0005, 0.2), 'a game boss sting in 8-bit square waves: the slam, a quick fall C5 G4 E-flat4 C4, "dun, dun" on C3, '
      'then A-flat2 and E-flat3 held 0.9 s, sagging with vibrato')

    # after the review of preview 2: the cheer as a short burst that fits the 0.8 s pause after "sport." (its loudest 1.1 s,
    # a 20 ms rise, a 0.35 s fade), and one soft warm note for "Keep one." in place of the success ting
    cm = c3[:n_] + 0.7 * c1[:n_]; e_ = np.convolve(cm ** 2, np.ones(4800) / 4800, mode='same'); k0 = int(np.argmax(e_)); k0 = max(0, min(len(cm) - int(1.1 * SR), k0 - int(0.3 * SR)))
    W('cheer_burst', fade(cm[k0: k0 + int(1.1 * SR)], 0.02, 0.35), 'crowd_cheer, its loudest 1.1 s (from 0.3 s before the peak), a 20 ms rise and a 0.35 s fade: '
      'a burst of cheering that fits the pause after "sport."', ES_SRC, ES_LIC)
    W('keep_note', ring_to(notes('felt_piano', [(0, 'Eb5', 0.7)], vel=0.4), 2.6), "one soft felt-piano E-flat5 (earshot's felt piano, made in code), "
      'ringing 2.6 s: the voice note starred on "Keep one."')

    # SUBSCRIBE pressed: a chunky push button (earshot switch/push), a round bubble pop and the library's bulb sparkle at
    # -10 dB (a bell on top read 70 % a doorbell)
    x = np.zeros(int(1.6 * SR)); place(x, norm(one('switch/push')) * 0.9, 0.0)
    pp, _ = glide(hz('Bb4'), hz('Bb5'), 0.08, 0.03, 40); place(x, fade(pp, 0.001, 0.02) * 0.6, 0.05); place(x, lib('bulb') * 0.3, 0.1)
    W('subscribe_press', fade(x, 0.0005, 0.2), "earshot switch/push (a push button pressed and released), a round pop B-flat4 -> B-flat5 and the library's "
      'bulb sparkle at -10 dB: the SUBSCRIBE sticker pressed', ES_SRC, ES_LIC)

    # the heart under the rose: a round pop rising 260 -> 820 Hz and a little celesta G6 B-flat6
    pp, ph_ = glide(260, 820, 0.12, 0.05, 26); pp = pp + 0.2 * np.sin(2 * ph_) * np.exp(-40 * T(0.12))
    x = np.zeros(int(0.8 * SR)); place(x, fade(pp, 0.001, 0.02), 0.0); place(x, notes('celesta', [(0, 'G6', 0.8), (0.06, 'Bb6', 0.9)], vel=0.5) * 0.4, 0.06)
    W('heart_pop', fade(x, 0.0005, 0.2), "a round pop gliding 260 -> 820 Hz, then celesta G6 and B-flat6 (earshot's modelled celesta): a heart sent")

    # the halo ("very blessed", the lemon that cures everything): a harp glissando up E-flat major and a celesta triad over
    # soft air (no voices: a choir reads as chanting)
    x = np.zeros(int(2.4 * SR))
    place(x, norm(notes('harp', [(0.03 * i, nm, 0.55 + 0.04 * i) for i, nm in enumerate(['Eb4', 'G4', 'Bb4', 'Eb5', 'G5', 'Bb5', 'Eb6'])], vel=0.45)), 0.0)
    place(x, notes('celesta', [(0, 'Eb6', 0.7), (0.0, 'G6', 0.7), (0.0, 'Bb6', 0.7)], vel=0.4) * 0.35, 0.22)
    x += 0.06 * air(2.4, 4000, 12000, 5, 1.0)
    W('angelic', fade(x, 0.005, 0.6), "a harp glissando E-flat4 -> E-flat6 (earshot's real harp, VCSL CC0), a celesta chord of E-flat major at "
      '0.22 s and soft 4-12 kHz air: a heavenly halo', ES_SRC, ES_LIC)

    # "or you will have bad luck": a comic dun-dun-dunnn on low pizzicato (G3, G3, then C3 + E-flat3)
    W('ominous', ring_to(notes('pizzicato', [(0, 'G3', 0.85), (0.2, 'G3', 0.85), (0.42, 'Eb3', 1.0), (0.42, 'C3', 0.8)], vel=0.7), 1.6),
      "low pizzicato G3, G3, then C3 and E-flat3 together (earshot's pizzicato, VSCO-2 CE and VCSL, CC0): a comic ominous dun-dun-dunnn", ES_SRC, ES_LIC)

    # "Four minutes. For two letters.": a muted brass wah-wah-wah-waaah, B-flat3 A3 A-flat3 G3 (the last with vibrato)
    def tbone(f, d, wobble=0.0):
        t2 = T(d); ff = f * (1 + wobble * np.sin(2 * np.pi * 5.5 * t2) * np.clip((t2 - 0.15) / 0.2, 0, 1)) * (1 + 0.01 * np.exp(-t2 / 0.05))
        ph2 = 2 * np.pi * np.cumsum(ff) / SR; y = sum(np.sin(k * ph2) / k ** 0.9 for k in range(1, 18))
        op = 0.5 - 0.5 * np.cos(2 * np.pi * np.minimum(1, t2 / d)); lo = lp(y, 600); hi2 = lp(y, 2200)
        return (lo + (hi2 - lo) * op) * np.minimum(1, t2 / 0.04) * np.minimum(1, (d - t2) / 0.06)
    x = np.zeros(int(2.4 * SR))
    for i, (nm, d) in enumerate((('Bb3', 0.36), ('A3', 0.36), ('Ab3', 0.36), ('G3', 1.1))): place(x, tbone(hz(nm), d, 0.03 if i == 3 else 0.0), 0.4 * i)
    W('sad_trombone', fade(x, 0.002, 0.2), 'a synthesised muted brass (17 harmonics, a plunger "wah" opening 600 Hz -> 2.2 kHz and closing on each note) '
      'falling B-flat3 A3 A-flat3 G3, the last held with vibrato: wah-wah-wah-waaah')

    # Mum shouting into the phone held flat like a sandwich: the phone's microphone crackling (14 short saturated noise
    # bursts, 0.5-6 kHz, in 0.3 s); every thump tried read as a kick drum
    r = rng(4); cr = np.zeros(int(0.35 * SR))
    for _ in range(14):
        s0 = int(r.uniform(0, 0.3) * SR); L = int(r.uniform(0.002, 0.012) * SR); cr[s0:s0 + L] += r.standard_normal(len(cr[s0:s0 + L])) * r.uniform(0.3, 1)
    W('mic_bump', fade(np.tanh(4 * bp(cr, 500, 6000)), 0.0005, 0.05), "a phone microphone crackling: 14 short noise bursts (2-12 ms) band-passed "
      '0.5-6 kHz and saturated, 0.35 s')

    # calling: three soft keypad beeps (generic dual tones), and the ringback (two soft 400 + 450 Hz "brr" bursts)
    x = np.zeros(int(0.55 * SR))
    for i, (a, b) in enumerate(((697, 1209), (770, 1336), (852, 1477))):
        tt = T(0.09); place(x, (np.sin(2 * np.pi * a * tt) + np.sin(2 * np.pi * b * tt)) * np.minimum(1, tt / 0.004) * np.minimum(1, (0.09 - tt) / 0.01), 0.14 * i)
    W('dial', lp(x, 5000), 'three soft keypad beeps (dual sine tones, 90 ms, 0.14 s apart): dialling')
    t2 = T(0.4); br = (np.sin(2 * np.pi * 400 * t2) + np.sin(2 * np.pi * 450 * t2)) * np.minimum(1, t2 / 0.01) * np.minimum(1, (0.4 - t2) / 0.02)
    x = np.zeros(int(1.4 * SR)); place(x, br, 0.0); place(x, br, 0.6)
    W('ringback', lp(x, 3000), 'the ringing tone heard while calling: two soft 0.4 s bursts of 400 + 450 Hz, 0.2 s apart')

    # earshot's designs as they come
    W('meow', fade(es('cat/meow', 2, 3), 0.002, 0.1), 'earshot cat/meow (seed 11, take 2 of 3; take 1 read as a dog whining): the waving cat', ES_SRC, ES_LIC)
    W('cat_hiss', fade(one('cat/hiss'), 0.002, 0.1), "earshot cat/hiss: the chain letter's little black cat", ES_SRC, ES_LIC)
    W('thunder_small', fade(lp(one('thunder/roll', 0, 2.2), 3000), 0.05, 0.6), 'earshot thunder/roll, its first 2.2 s, low-passed at 3 kHz: '
      'a small storm over last week\'s forward', ES_SRC, ES_LIC)
    W('hug_rustle', fade(one('cloth/rustle'), 0.005, 0.1), 'earshot cloth/rustle (clothing rustling): hugging the phone', ES_SRC, ES_LIC)
    W('retro_pop', fade(one('pickup/chip'), 0.0005, 0.05), 'earshot pickup/chip (an 8-bit item pickup): the 1998 word art popping in', ES_SRC, ES_LIC)
    from scipy.signal import fftconvolve
    def room(y, rt, wet, seed=4):
        rr = np.random.default_rng(seed); n = int(rt * 1.2 * SR); tt = np.arange(n) / SR
        ir = lp(hp(rr.standard_normal(n) * np.exp(-6.91 * tt / rt), 200), 6000)
        tail = fftconvolve(y, ir)[: len(y) + n]; z = np.zeros(len(y) + n); z[: len(y)] += y
        z[: len(tail)] += wet * tail / (np.max(np.abs(tail)) + 1e-12) * np.max(np.abs(y)); return z
    W('dawn_birds', fade(room(lp(es('chirp/robin', 1, 3), 3500), 1.4, 1.0)[: int(2.8 * SR)], 0.2, 0.4),
      'earshot chirp/robin (seed 11, take 1 of 3), low-passed at 3.5 kHz, in a 1.4 s room (wet 0 dB): a robin outside the bedroom window at dawn '
      '(dry, it read as a record scratch)', ES_SRC, ES_LIC)
    W('soft_chimes', ring_to(notes('celesta', [(0, 'Bb6', 0.8), (0.1, 'G6', 0.8), (0.2, 'Eb6', 0.85), (0.3, 'Bb5', 0.9)], vel=0.45), 1.8),
      "celesta B-flat6 G6 E-flat6 B-flat5, 0.1 s apart (earshot's modelled celesta): a second language hiding in the messages")
    W('glow', ring_to(one('heal/glow'), 1.6), 'earshot heal/glow (a soft rising magical shimmer): a soft glow', ES_SRC, ES_LIC)
    hb = lib('heartbeat'); a_ = np.abs(hb); k = int(np.argmax(a_ > a_.max() * 0.1))
    W('heartbeat_1', fade(hb[max(0, k - int(0.003 * SR)): k + int(0.6 * SR)], 0.001, 0.1), "the library's heartbeat, one lub-dub (0.6 s)",
      'otm/beat: "heartbeat-80bpm.wav" by loudernoises, https://freesound.org/people/loudernoises/sounds/332820/', 'CC0')
    # a card dropped into the comments jar: a card slap and a glass clink 40 ms later
    x = np.zeros(int(0.6 * SR)); place(x, norm(lib('card_land_2')) * 0.8, 0.0); place(x, norm(lib('clink')) * 0.7, 0.04)
    W('jar_drop', fade(x, 0.0005, 0.08), "the library's card_land_2 and clink (One Too Many's card slap and glass clink, CC0), 40 ms apart: "
      'a message card dropped into the jar', 'otm/card_slap2 ("Cards Sounds" by uEffects, freesound 208790), otm/clink3 ("Glass Clink2.m4a" '
      'by RoyalRose, freesound 560297)', 'CC0')


def monday(W):
    """POV: Your Entire Life Starts Next Monday's new effects (`--monday` renders only these and merges them into
    plan.json; `--only a,b` renders only the named ones). The score is in E-flat major, so the tonal ones are too. Each
    was checked with earshot against its description and what it could be mistaken for (tools/sfx_check.py); the
    variants that lost are in audio/README.md. The two little stings are General MIDI through fluidsynth (FluidR3_GM,
    MIT), written with the score's MIDI writer (tools/score_build.py)."""
    from scipy.signal import fftconvolve
    rng = np.random.default_rng
    lib = lambda n: sf.read(os.path.join(OUT, n + '.flac'), dtype='float64')[0]

    def room(y, rt=0.25, wet=0.18, seed=3):
        rr = rng(seed); n = int(rt * 1.2 * SR); tt = np.arange(n) / SR
        ir = lp(hp(rr.standard_normal(n) * np.exp(-6.91 * tt / rt), 300), 6000); ir[: int(0.004 * SR)] = 0
        tail = fftconvolve(y, ir)[: len(y) + n]; z = np.zeros(len(y) + n); z[: len(y)] += y
        z[: len(tail)] += wet * tail / (np.max(np.abs(tail)) + 1e-12) * np.max(np.abs(y)); return z

    def onset(x, keep):
        a = np.abs(x); i = int(np.argmax(a > a.max() * 0.15)); s0 = max(0, i - int(0.001 * SR))
        return fade(x[s0:s0 + int(keep * SR)], 0.0003, keep * 0.4)

    def tail_trim(y, floor=1e-3, pad=0.03):
        a = np.abs(y); last = len(y) - int(np.argmax(a[::-1] > a.max() * floor)); return y[: last + int(pad * SR)]

    # ---- the ARRIVALS board: a split-flap clatter. Each module flips at its own rate (12-20 a second), slowing as it
    # nears its letter, its last flip a little louder; every flap is a plastic key tick (earshot tick/key, its first 25 ms,
    # pitched -1..+4 semitones per module) under a made flap (a 1 ms tick through a resonance at 2.6-4.2 kHz, a papery
    # slap, a tiny body). CLAP does not know "split-flap": the check asks for "a cascade of small plastic flaps".
    tk = [norm(onset(es('tick/key', k), 0.025)) for k in (1, 2, 3)]
    r0 = rng(5); res = [r0.uniform(2600, 4200) for _ in range(16)]; body = [r0.uniform(700, 1200) for _ in range(16)]
    r1 = rng(5); semis = [r1.uniform(-1, 4) for _ in range(16)]

    def flap(r, m):
        n = int(0.03 * SR); t = np.arange(n) / SR
        b, a = signal.iirpeak(res[m % 16], 7, fs=SR); tick = signal.lfilter(b, a, r.standard_normal(n) * np.exp(-t / 0.0012))
        y = tick / (np.abs(tick).max() + 1e-9) + bp(r.standard_normal(n), 1500, 6500) * np.exp(-t / 0.004) * 0.35 \
            + np.sin(2 * np.pi * body[m % 16] * t) * np.exp(-t / 0.006) * 0.25
        y = fade(y, 0.0002, 0.01); k = varispeed(tk[m % 3], semis[m % 16])
        z = np.zeros(max(len(k), len(y))); z[:len(k)] += 0.7 * k; z[:len(y)] += 0.5 * y / np.abs(y).max(); return z

    def board(seed, n_mod=14, rate=(12, 20), flips=(3, 10), jit=0.3):
        r = rng(seed); ev = []
        for m in range(n_mod):
            t = r.uniform(0, 0.05); hz = r.uniform(*rate); k = int(r.integers(flips[0], flips[1] + 1))
            for j in range(k):
                ev.append((t, m, (1.3 if j == k - 1 else 1.0) * r.uniform(0.4, 1.0)))
                t += 1.0 / hz * (1 + 0.6 * (j / max(1, k - 1)) ** 2) * r.uniform(1 - jit, 1 + jit)
        end = max(t for t, _, _ in ev) + 0.1; y = np.zeros(int((end + 0.4) * SR))
        for t, m, g in sorted(ev): place(y, flap(r, m) * g, t)
        return fade(tail_trim(room(lp(hp(y, 400), 7000), 0.2, 0.15)), 0.0005, 0.05)

    W('board_flap', board(42), 'the ARRIVALS board: 14 split-flap modules, 3-10 flips each at 12-20 a second, slowing onto their '
      'letters (seed 42); every flap a plastic key tick (earshot tick/key, seed 11, its first 25 ms, -1..+4 semitones) under a made '
      'flap (a resonant 1 ms tick, a papery slap, a tiny body), high-passed 400 Hz, low-passed 7 kHz, a 0.2 s room', ES_SRC, ES_LIC)
    # spinning on: overlapping cascades (8 modules each, a fresh seed every 0.35-0.6 s). A steady spin of all 14 modules
    # read as a machine gun or a ratchet (earshot); cascades keep the board's own sound
    r = rng(61); y = np.zeros(int(4.5 * SR)); t = 0.0; sd = 100
    while t < 3.0: place(y, board(sd, n_mod=8) * r.uniform(0.7, 1.0), t); t += r.uniform(0.35, 0.6); sd += 1
    W('board_spin', fade(y[: int(3.0 * SR)], 0.03, 0.05),
      'the board\'s flaps spinning on without landing (NEVER ARRIVES): overlapping cascades of the same flaps (8 modules '
      'each, seeds 100+, every 0.35-0.6 s), 3 s (a loop)', ES_SRC, ES_LIC)
    W('board_tick', fade(lp(hp(room(flap(rng(7), 3), 0.2, 0.15), 400), 7000), 0.0003, 0.02),
      'one flap of the board falling (the clock\'s 5:00 becoming 5:01)', ES_SRC, ES_LIC)

    # ---- the alarm clock: a twin-bell clock, the hammer striking two small steel bells in turn 18 times a second; each
    # bell a steel cup's inharmonic partials (1, 2.76, 5.40, 8.93), on G6 and B-flat6 so it rings in the score's key; under
    # it the hammer arm's buzz (the strike train through a 300-1500 Hz case) and a rattle of the case gated at the strike
    # rate. Purer, higher bells (G7/E-flat7, 16 a second) read as a bicycle bell or a success chime (earshot)
    def alarm(dur, rate=18.0, f1=1568.0, f2=1865.0, seed=4):
        r = rng(seed); y = np.zeros(int((dur + 0.6) * SR)); times = []
        def strike(f, g):
            t = np.arange(int(0.5 * SR)) / SR; x = np.zeros_like(t)
            for rt, gg, k in ((1.0, 1.0, 1.0), (2.76, 0.6, 1.4), (5.40, 0.35, 2.0), (8.93, 0.18, 2.8)):
                x += gg * np.sin(2 * np.pi * f * rt * t + r.uniform(0, 6)) * np.exp(-4 * k * t)
            return (x + 0.8 * bp(r.standard_normal(len(t)), 2000, 7000) * np.exp(-t / 0.0015)) * g
        t = 0.0; i = 0
        while t < dur:
            place(y, strike(f1 if i % 2 == 0 else f2, r.uniform(0.75, 1.0)), t); times.append(t); i += 1
            t += 1 / rate * r.uniform(0.93, 1.07)
        tt = np.arange(len(y)) / SR; env = lp((tt < dur).astype(float), 30); pt = np.zeros(len(y))
        for t0 in times: pt[int(t0 * SR)] = 1
        y += 0.3 * norm(bp(pt, 300, 1500)) * env
        y += 0.4 * 0.3 * norm(bp(r.standard_normal(len(y)), 1500, 5000)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * rate * tt))) * env
        return fade(tail_trim(lp(y, 9000)), 0.001, 0.12)
    W('alarm_ring', alarm(1.4), 'a twin-bell alarm clock ringing 1.4 s (the hammer between G6 and B-flat6 steel bells, 18 '
      'strikes a second, with the hammer\'s buzz and the case\'s rattle), its last ring damped: 5:00 in the dark')
    W('alarm_ring_short', alarm(0.5, seed=5), 'the same alarm clock, half a second (Monday you springs up at five; 9:00)')

    # ---- earshot's recordings (seed 11, takes chosen by earshot; the losers in audio/README.md)
    W('record_scratch', fade(es('record/scratch', 3, 3), 0.001, 0.05), 'earshot record/scratch (seed 11, take 3 of 3)',
      ES_SRC, ES_LIC)
    W('unzip', fade(es('zipper/jacket', 1, 3)[: int(1.0 * SR)], 0.002, 0.12),
      'earshot zipper/jacket (seed 11, take 1 of 3), its first 1.0 s: the tracksuit unzipping', ES_SRC, ES_LIC)
    W('cash', fade(es('cash_register/open', 2, 3)[: int(1.4 * SR)], 0.002, 0.3),
      'earshot cash_register/open (seed 11, take 2 of 3), its first 1.4 s: the till (no real shop\'s sound)', ES_SRC, ES_LIC)
    # the vault locking: its dial spun (the library's vault_spin, sped up 4 semitones, 0.45 s), then two heavy bolts
    # (earshot lock/latch lowered 9 semitones) and a low thump under the second
    spin = varispeed(lib('vault_spin'), 4)[: int(0.45 * SR)]
    latch = [norm(onset(es('lock/latch', k), 0.35)) for k in (1, 2)]
    bolt = [lp(varispeed(x, -9), 4000) for x in latch]
    thump = np.sin(2 * np.pi * 70 * np.arange(int(0.3 * SR)) / SR) * np.exp(-np.arange(int(0.3 * SR)) / SR / 0.07)
    y = np.zeros(int(1.6 * SR)); place(y, fade(spin, 0.01, 0.12) * 0.55, 0.0)
    place(y, norm(bolt[0]) * 0.9, 0.47); place(y, norm(bolt[1]), 0.72); place(y, thump * 0.5, 0.72)
    W('zip_lock', fade(tail_trim(room(y, 0.3, 0.12)), 0.001, 0.08), 'the vault locking: the library\'s vault_spin (earshot '
      'bicycle/freewheel) sped up 4 semitones for 0.45 s, then two heavy bolts (earshot lock/latch, seed 11, takes 1 and 2, '
      'lowered 9 semitones) 0.25 s apart, a 70 Hz thump under the second, a 0.3 s room', ES_SRC, ES_LIC)

    # ---- two little stings, General MIDI (FluidR3_GM) through fluidsynth
    def gm(notes, dur, seed_name):
        import subprocess, sys, tempfile
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from score_build import write_midi
        d = tempfile.mkdtemp(); mid = os.path.join(d, seed_name + '.mid'); wav = os.path.join(d, seed_name + '.wav')
        write_midi(mid, notes, dur, 0.0)
        subprocess.run(['fluidsynth', '-ni', '-q', '-g', '0.5', '-r', str(SR), '-R', '0', '-C', '0', '-O', 'float', '-T', 'wav',
                        '-F', wav, '/usr/share/sounds/sf2/FluidR3_GM.sf2', mid], check=True, capture_output=True)
        x = sf.read(wav, dtype='float64')[0]; os.remove(wav); os.remove(mid); os.rmdir(d)
        return x.mean(axis=1) if x.ndim > 1 else x
    N = lambda t, d, prog, k, v, **kw: dict(t=t, dur=d, prog=prog, midi=k, vel=v, **kw)
    # the clock looks back: a low pizzicato "dum" and a xylophone "tink" an instant later (B-flat2, E-flat6)
    x = gm([N(0.0, 0.25, 45, 46, 104), N(0.0, 0.25, 32, 34, 96), N(0.16, 0.3, 13, 87, 92)], 1.0, 'stare')
    W('stare_sting', fade(tail_trim(room(x, 0.25, 0.12)), 0.001, 0.1), 'a tiny comic sting: a pizzicato and plucked bass '
      'B-flat ("dum"), then a xylophone E-flat6 ("tink") 0.16 s later (General MIDI, FluidR3_GM via fluidsynth)',
      'fluidsynth 2.3 with FluidR3_GM.sf2 (Frank Wen)', 'MIT (FluidR3_GM soundfont)')
    # a little heavenly "ahh": choir aahs on E-flat major swelling in, a glockenspiel B-flat6 on top
    sw = [(0.0 + j * 0.03, 11, int(40 + 87 * (j / 9) ** 0.7)) for j in range(10)]
    x = gm([N(0.0, 1.2, 52, k, 84, cc=sw) for k in (58, 63, 67, 70)] + [N(0.12, 0.6, 9, 94, 70)], 1.9, 'ahh')
    W('choir_ahh', fade(tail_trim(room(x, 0.6, 0.25)), 0.02, 0.35), 'a little heavenly "ahh": General MIDI choir aahs on E-flat '
      'major (B-flat3 E-flat4 G4 B-flat4) swelling in over 0.3 s, a glockenspiel B-flat6 on top (FluidR3_GM via fluidsynth)',
      'fluidsynth 2.3 with FluidR3_GM.sf2 (Frank Wen)', 'MIT (FluidR3_GM soundfont)')
    # Fear's tiny nervous hello: a kalimba "hel-lo", B-flat5 down to G5 (the score's kalimba). Three harp notes read as
    # a ukulele or a music box (earshot)
    x = gm([N(0.0, 0.3, 108, 82, 72), N(0.16, 0.5, 108, 79, 68)], 1.0, 'hello')
    W('tiny_hello', fade(x[: int(0.9 * SR)], 0.001, 0.3), 'a shy kalimba "hel-lo": B-flat5 then G5 0.16 s later (General MIDI '
      'kalimba, FluidR3_GM via fluidsynth): Fear\'s small nervous wave', 'fluidsynth 2.3 with FluidR3_GM.sf2 (Frank Wen)',
      'MIT (FluidR3_GM soundfont)')

    # ---- the rest of the Engine's names that the library had no sound for (the losers in audio/README.md)
    def hall(y, rt=1.8, wet=0.6, seed=9):
        rr = rng(seed); n = int(rt * 1.3 * SR); tt = np.arange(n) / SR
        ir = lp(hp(rr.standard_normal(n) * np.exp(-6.91 * tt / rt), 200), 5000); ir[: int(0.02 * SR)] = 0
        tail = fftconvolve(y, ir)[: len(y) + n]; z = np.zeros(len(y) + n); z[: len(y)] += y
        z[: len(tail)] += wet * tail / (np.max(np.abs(tail)) + 1e-12) * np.max(np.abs(y)); return z
    # three steps, high-passed so they do not read as a drum (two unfiltered steps did)
    y = np.zeros(int(1.7 * SR)); place(y, lib('step_1'), 0.0); place(y, lib('step_3') * 0.8, 0.5); place(y, lib('step_2') * 0.9, 1.0)
    W('footstep_echo', fade(hall(hp(y, 250, 2), 1.6, 0.5), 0.001, 0.4), 'three footsteps (the library\'s step_1, step_3, '
      'step_2: One Too Many\'s CC0 wood steps) 0.5 s apart, high-passed at 250 Hz, in a 1.6 s hall: the empty gallery',
      'One Too Many: monte32 (freesound 405115)', 'CC0')
    # the huge block shrinking to a cube: a slide whistle falling 1.8 kHz -> 450 Hz in 0.45 s
    r = rng(8); n = int(0.55 * SR); t = np.arange(n) / SR
    f = 1800 * (450 / 1800) ** np.clip(t / 0.45, 0, 1) * (1 + 0.01 * np.sin(2 * np.pi * 7 * t))
    w = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.15 * np.sin(4 * np.pi * np.cumsum(f) / SR) + 0.05 * r.standard_normal(n)
    W('shrink_zip', fade(lp(w, 6000) * np.clip(t / 0.02, 0, 1) * np.clip((0.55 - t) / 0.12, 0, 1), 0.002, 0.03),
      'a slide whistle falling 1.8 kHz -> 450 Hz in 0.45 s (a sine and its octave, a 7 Hz wobble): the huge block shrinks')
    # "drinks water": water poured into the tall glass (no gulp CLAP could hear as one: the library's gulp, a made glug
    # and earshot water/plop all read as a bubble or a drop)
    W('water_pour', fade(es('drink/pour', 1, 2)[: int(0.9 * SR)], 0.01, 0.2), 'earshot drink/pour (seed 11, take 1 of 2), '
      'its first 0.9 s: water poured into a tall glass', ES_SRC, ES_LIC)
    W('gate_tap', fade(es('gate/metal', 2, 2)[: int(0.8 * SR)], 0.001, 0.3), 'earshot gate/metal (seed 11, take 2 of 2), '
      'its first 0.8 s: a hand on the front gate', ES_SRC, ES_LIC)
    W('laptop_open', fade(es('book/open', 2, 2)[: int(0.7 * SR)], 0.002, 0.15), 'earshot book/open (seed 11, take 2 of 2), '
      'its first 0.7 s: the laptop lid lifting (a hinge and a soft clap)', ES_SRC, ES_LIC)
    # juggling: four swishes, each caught (a soft low-passed clap 0.22 s later); swishes alone read half as wind
    w2 = lib('whoosh_2'); cl = lp(onset(lib('clap'), 0.08), 3000); y = np.zeros(int(2.0 * SR))
    for j in range(4):
        place(y, varispeed(w2, (4, 1, 5, 2)[j]) * (0.9 if j % 2 else 1.0), 0.05 + j * 0.47); place(y, cl * 0.35, 0.27 + j * 0.47)
    W('juggle', fade(y, 0.01, 0.1), 'four quick swishes 0.47 s apart (the library\'s whoosh_2 at +4, +1, +5 and +2 '
      'semitones), each caught by a soft clap (the library\'s clap, low-passed at 3 kHz, -9 dB) 0.22 s later, 2 s: you '
      'juggling a ring light, shoes, a notebook and a laptop')


def fewwords(W):
    """POV: Someone Says Just Say a Few Words's new effects (`--fewwords` renders only these and merges them into
    plan.json; `--only a,b` renders only the named ones). The score is in E-flat major, so the tonal ones are too. Each
    was ranked with earshot against its description and what it could be mistaken for (tools/sfx_check.py); the
    variants that lost are in audio/README.md."""
    from scipy.signal import fftconvolve
    rng = np.random.default_rng
    lib = lambda n: sf.read(os.path.join(OUT, n + '.flac'), dtype='float64')[0]
    EB6, BB6, EB7 = 1244.51, 1864.66, 2489.02
    OTM_TICK = 'otm/tick1, tock1: "Clock_Tick_Tock_Loop.wav" by michael_grinnell, https://freesound.org/people/michael_grinnell/sounds/464402/'
    MIX_SRC = 'synth (tools/synth_sfx.py) with ' + ES_SRC

    def room(y, rt=0.25, wet=0.18, seed=3, lo=300, hi=6000):
        rr = rng(seed); n = int(rt * 1.2 * SR); tt = np.arange(n) / SR
        ir = lp(hp(rr.standard_normal(n) * np.exp(-6.91 * tt / rt), lo), hi); ir[: int(0.004 * SR)] = 0
        tail = fftconvolve(y, ir)[: len(y) + n]; z = np.zeros(len(y) + n); z[: len(y)] += y
        z[: len(tail)] += wet * tail / (np.max(np.abs(tail)) + 1e-12) * np.max(np.abs(y)); return z

    def onset(x, keep=None):
        a = np.abs(x); i = int(np.argmax(a > a.max() * 0.15)); s0 = max(0, i - int(0.002 * SR))
        y = x[s0:] if keep is None else x[s0:s0 + int(keep * SR)]
        return fade(y, 0.0005, min(0.05, len(y) / SR * 0.3))

    def tail_trim(y, floor=1e-3, pad=0.03):
        a = np.abs(y); last = len(y) - int(np.argmax(a[::-1] > a.max() * floor)); return y[: last + int(pad * SR)]

    def wood(f, seed, dur=0.12, bright=1.0):
        """a small hollow wooden knock tuned to f: a damped mode pair, a 1 ms click, a tiny body"""
        r = rng(seed); t = T(dur)
        x = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.018) + 0.35 * np.sin(2 * np.pi * f * 2.71 * t) * np.exp(-t / 0.006)
        x += 0.25 * np.sin(2 * np.pi * f * 0.5 * t) * np.exp(-t / 0.012)
        return fade(x + bp(r.standard_normal(len(t)), 2500, 9000) * np.exp(-t / 0.0009) * 0.9 * bright, 0.0002, 0.02)

    # ---- THE CLOCK swinging in on its cable (the running gag's entrance, the same every time): the library whoosh
    # 3 semitones down, earshot's chain rattle, a clunk (the library thud) with a small bell ting in key, a creak as it
    # settles, and the first two tuned ticks. Heard 79 % "a heavy sign swinging down on a chain" against a cash register.
    y = np.zeros(int(1.6 * SR))
    place(y, fade(varispeed(lib('whoosh'), -3), 0.005, 0.05) * 0.9, 0.0)
    place(y, fade(lp(hp(es('chain/rattle', 1, 2)[int(0.1 * SR):int(0.55 * SR)], 900), 7000), 0.03, 0.1) * 0.35, 0.05)
    place(y, onset(lib('thud'), 0.3) * 0.8, 0.40)
    place(y, bell(EB7, 0.9, 7.0) * 0.32 + bell(BB6, 0.9, 6.0) * 0.18, 0.405)
    place(y, fade(lp(es('swing/creak', 1, 2)[int(0.6 * SR):int(1.3 * SR)], 5000), 0.05, 0.25) * 0.4, 0.55)
    place(y, wood(BB6, 10) * 0.55, 0.95); place(y, wood(EB6, 11) * 0.5, 1.2)
    W('clock_card', fade(tail_trim(room(y, 0.3, 0.15)), 0.001, 0.15),
      'the library whoosh -3 semitones; earshot chain/rattle (take 1 of 2, 0.1-0.55 s, 0.9-7 kHz); the library thud at '
      '0.40 s with bell tings on E-flat7 and B-flat6; earshot swing/creak (take 1 of 2, 0.6-1.3 s) at 0.55 s; tuned wooden '
      'ticks on B-flat6 and E-flat6 at 0.95 and 1.2 s; a 0.3 s room', MIX_SRC, ES_LIC)

    # ---- the tick bed: eight of One Too Many's tick / tock, 0.5 s apart, exactly 4.0 s, so it loops with no seam
    # (build_mix loops it with a 20 ms crossfade and no left/right offset). Heard 86 % "a clock ticking" against
    # footsteps, a woodpecker, typing and dripping; CLAP files every steady tick under "a metronome" too.
    t1, k1 = otm('tick1'), otm('tock1'); y = np.zeros(int(4.0 * SR))
    for k in range(8): place(y, onset(t1 if k % 2 == 0 else k1, 0.3), k * 0.5 + 0.005)
    W('clock_tick_loop', y, "One Too Many's tick1 and tock1 alternating, eight, 0.5 s apart: a 4.0 s loop", OTM_TICK, 'CC0')

    # ---- the soft bell at 0:00: one small bell on E-flat6 with a little room. Preview 2 lands 0:00 on "zero" (180.43 s),
    # 0.27 s before "seconds.", so the bell dies fast: 13 dB down by 0.3 s, 26 dB by 0.6 s (it decayed over 1.9 s before)
    y = np.zeros(int(1.3 * SR))
    place(y, bell(EB6, 1.1, 5.0, ((1, 1, 1), (2.76, 0.32, 1.8), (5.40, 0.12, 2.6), (8.93, 0.05, 3.5), (0.5, 0.12, 0.9))), 0.0)
    place(y, bp(rng(3).standard_normal(int(0.004 * SR)), 2000, 8000) * 0.3, 0.0)
    W('clock_bell', fade(tail_trim(room(y, 0.3, 0.15)), 0.0005, 0.15),
      'a small bell on E-flat6 (partials 1, 2.76, 5.40, 8.93 and 0.5), a 4 ms strike, dying in 0.6 s, a 0.3 s room')

    # ---- microphone feedback: a mic bump, then a howl on E-flat7 swelling in 0.55 s (5.5 Hz wobble, soft-clipped),
    # cut off as if the MC pulled the mic away
    dur = 1.1; t = T(dur); r = rng(4)
    fr = EB7 * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t) + 0.002 * r.standard_normal(len(t)).cumsum() / np.sqrt(len(t)))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    x = (np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)) * np.clip(t / 0.4, 0, 1) ** 2
    x = np.tanh(1.6 * x * np.clip(t / 0.55, 0, 1) ** 2.2) * np.clip((dur - 0.12 - t) / 0.06, 0, 1)
    y = np.zeros(int((dur + 0.4) * SR)); place(y, lp(lib('mic_bump'), 3000)[: int(0.25 * SR)] * 0.5, 0.0); place(y, x * 0.8, 0.05)
    W('mic_feedback', fade(tail_trim(room(y, 0.5, 0.25, lo=600, hi=8000)), 0.001, 0.08),
      'the library mic_bump, then a feedback howl on E-flat7 (harmonics 2 and 3, 5.5 Hz wobble, a slow drift, tanh) '
      'swelling over 0.55 s and cut at 0.98 s, in a 0.5 s hall')

    # ---- the chair scraping back as you stand
    W('chair_scrape', fade(varispeed(onset(otm('chair2'), 1.0), -2), 0.002, 0.2), "One Too Many's chair2, its first 1.0 s, lowered 2 semitones",
      'otm/chair2: "Chair Scrape mp3" by ME_Studios_Official, https://freesound.org/people/ME_Studios_Official/sounds/656682/', 'CC0')

    # ---- crowds. earshot's applause alone reads as cheering (its crowd has voices in it), so the applause is built
    # from single claps (earshot clap/hands, three takes, each ±3 semitones and dulled at random), about 28 a second for
    # 3 s, over earshot's applause at -6 dB: heard 95 % "a crowd applauding" (top label "applause").
    hands = [onset(es('clap/hands', k, 3), 0.18) for k in (1, 2, 3)]
    r = rng(3); y = np.zeros(int(3.4 * SR)); t0 = 0.0; dur = 3.0
    while t0 < dur:
        env = min(1.0, t0 / 0.25) * min(1.0, (dur - t0) / 0.9) ** 1.5
        c = varispeed(hands[r.integers(3)], r.uniform(-3, 3)) * r.uniform(0.25, 1.0) * env
        place(y, lp(c, r.uniform(3500, 9000)), t0); t0 += r.exponential(1 / 28)
    y = fade(tail_trim(room(y, 0.7, 0.3, lo=200, hi=7000)), 0.005, 0.4)
    place(y, fade(es('applause/audience', 3, 3), 0.01, 0.4)[: len(y)] * 0.5, 0.0)
    crowd = norm(y)
    W('clap_crowd', crowd, 'single claps (earshot clap/hands takes 1-3, +/-3 semitones, low-passed 3.5-9 kHz at random), '
      'about 28 a second for 3 s in a 0.7 s hall, over earshot applause/audience (take 3 of 3) at -6 dB', ES_SRC, ES_LIC)
    # too loud: the same crowd brighter (its 2.5 kHz-up added at -6 dB) with four close claps on top. A big hall or
    # louder close claps turn it into a snare roll or frying bacon; this one reads 89 % applause, 96 % "loud applause in
    # a big hall" (the mix plays it hotter than clap_crowd)
    cl = onset(lib('clap'), 0.25); y = np.zeros(len(crowd) + int(0.5 * SR)); place(y, crowd + 0.5 * hp(crowd, 2500), 0.0)
    for t0 in (0.02, 0.31, 0.57, 0.86): place(y, cl * 0.5, t0)
    W('clap_loud', fade(tail_trim(y), 0.002, 0.4),
      'clap_crowd brightened (+ its 2.5 kHz high-pass at -6 dB) with four close claps (the library clap) 0.26-0.29 s apart', ES_SRC, ES_LIC)
    W('crowd_laugh', fade(otm('laugh_room2'), 0.01, 0.3), "One Too Many's laugh_room2",
      'otm/laugh_room2: "crowd_laughing.wav" by isohoo, https://freesound.org/people/isohoo/sounds/503620/', 'CC0')
    W('cheer', fade(es('crowd/cheer', 1, 3)[: int(2.4 * SR)], 0.01, 0.4), 'earshot crowd/cheer (take 1 of 3), the first 2.4 s', ES_SRC, ES_LIC)

    # ---- the brain's EXIT door swinging shut (a latch, not a slam)
    W('door_shut', fade(es('door/shut', 1, 2), 0.001, 0.2), 'earshot door/shut (take 1 of 2)', ES_SRC, ES_LIC)

    # ---- the phone into the sink: a plunge, then two small bubbles as it sinks
    y = np.zeros(int(1.3 * SR)); place(y, es('splash/plunge', 2, 3), 0.0)
    for f0, t0 in [(520, 0.55), (700, 0.78)]:
        b_, _ = glide(f0, f0 * 1.8, 0.09, 0.05, 40); place(y, fade(b_, 0.001, 0.02) * 0.12, t0)
    W('splash', fade(y, 0.001, 0.2), 'earshot splash/plunge (take 2 of 3), then two bubbles (sine glides 520 and 700 Hz '
      'up 1.8x in 50 ms) at 0.55 and 0.78 s', ES_SRC, ES_LIC)

    # ---- the photocopier: CLAP hears earshot's paper shredder as a photocopier (62 % against a printer, a fax and a
    # typewriter); two made copiers (motor, scan sweeps, ka-chunk feeds) read as a typewriter and a fax
    W('photocopier', fade(es('shredder/paper', 1, 2)[int(0.5 * SR):int(2.9 * SR)], 0.05, 0.3),
      'earshot shredder/paper (take 1 of 2), 0.5-2.9 s', ES_SRC, ES_LIC)

    # ---- the walk back, heart pounding: five beats 0.58 s apart (103 a minute), low-passed at 1.8 kHz
    b1 = onset(otm('beat'), 0.45); y = np.zeros(int(3.0 * SR))
    for k in range(5): place(y, lp(b1, 1800) * (1.0 if k % 2 == 0 else 0.92), k * 0.58)
    W('heart_pound', fade(y, 0.002, 0.2), "One Too Many's beat five times, 0.58 s apart, low-passed at 1.8 kHz",
      'otm/beat: "heartbeat-80bpm.wav" by loudernoises, https://freesound.org/people/loudernoises/sounds/332820/', 'CC0')

    # ---- the clock whirring down from 1:00 to 0:00. Preview 2 (film/seq/Q09): it un-pauses 0.45 s after "Back to the
    # wedding" and the readout falls 60 -> 0 on an inOutSine over 0.91 s, landing on "zero", where the bell takes over.
    # A tick each 7.5 s of readout (eight steps, the last one left to the bell): seven ticks, 73-94 ms apart in the
    # middle, slower at both ends, tick and tock alternating. (Ticks 35 ms apart read as a drum roll.)
    T0 = 0.91; keep = [T0 * np.arccos(1 - 2 * n / 8) / np.pi for n in range(1, 8)]
    y = np.zeros(int(T0 * SR))
    for k, t_ in enumerate(keep): place(y, onset(t1 if k % 2 == 0 else k1, 0.12), t_)
    W('clock_whir', fade(y, 0.001, 0.02), f"One Too Many's tick1 and tock1, {len(keep)} of them over 0.91 s, quick in the middle "
      '(as the readout falls from 1:00 to 0:00 on an ease in and out)', OTM_TICK, 'CC0')

    # ---- the trap's cage door snapping shut over the mic: a metal latch over the library's soft thud (a chain rattle
    # after it read as glass breaking)
    y = np.zeros(int(0.6 * SR)); place(y, onset(es('lock/latch', 1, 3)), 0.0); place(y, onset(lib('thud'), 0.3) * 0.6, 0.005)
    W('trap_snap', fade(tail_trim(y), 0.001, 0.08), 'earshot lock/latch (take 1 of 3) over the library thud (earshot '
      'book/place) at -4.4 dB, 5 ms later', ES_SRC, ES_LIC)

if __name__ == '__main__':
    main()

"""Puzzle pictures + word lists for FPR K Lessons 1-10 (user 2026-12-08: "파닉스 lesson별 게임들은 lesson10까지는 이어서 할수
있게 … 이미지 및 음가는 콘스텔라에서 필요한거 다운받아"), read with phonics-kit/tools/lessonpack.py and lessons.py.

Lesson 1 (FP.K.U1L1, Mm) is as before: every m-word of the pack that has a picture and the content team's audio — the
activity words (A-HN.TW, A-IN.SI, A-IP.SW), the sound-sort words (A-SS.SO: mail, mask, match, mice, mouth) and mug from
the listening sentence; 'my' (a function word, its picture is a girl) is left out. Its pictures: assets/scenes/<w>.jpg is
that word's own scene in the same bright pastel toy world as the playroom background (assets/img/bg.webp) — the pack's
object sitting in a place it belongs, not one gradient reused with a new colour and not a darker, more realistic picture.
This script only cover-crops each scene to the puzzle's 6:5 frame. It does not paint the scenes.

Lessons 2-10: the words are phonics-kit lessons.lesson(n)['targets'] (the lesson's sound, with the pack's picture AND its
official recording). The picture = the pack's cut-out object set into one of the game's own places (assets/places/<p>.jpg:
the Lesson 1 scenes with their object painted out, tools/build_places.py), standing on that place's ground with a soft
contact shadow — PLACE says which place fits the word. A picture cut off by its own edge (a hand reaching in, a girl seen
from the waist up) keeps that edge on the frame's edge.
A pack picture that carries its own background (found, not named — own_background(): opaque corners, or more than
OWN_BG of its opaque part background to a salient-object matte, rembg birefnet-general cached in design/work/mattes) is
never pasted whole onto a place: the background is cut away (see: its plain white sky; nap: the window behind the cat)
and the rest stands in the place like the others; a full background that isn't plain makes the picture the whole puzzle
picture (cover-cropped).
The expected phonemes (`ph`, the phonics-api judge's table): the server's G2P — the pack's phoneme cache
(lessonpack.phonemes), or papi.g2p for a word that cache doesn't have yet.

-> assets/pics/<w>.webp (1200 x 1000) + js/words.js (Lesson 1's fields at the top as before, + `lessons`: all ten)
U2NET_HOME=~/.cache/rembg uv run --with "rembg[cpu]" --with pillow --with numpy --with scipy python tools/build_pics.py
(rembg runs only for a picture whose matte isn't cached yet)
"""
import hashlib, json, pathlib, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

ROOT = pathlib.Path(__file__).resolve().parent.parent
KIT = pathlib.Path.home() / 'Documents/Jini/2026/Phonics/phonics-kit'
sys.path.insert(0, str(KIT / 'tools'))
import lessonpack, lessons, papi  # noqa: E402

TB = 'FP.K.U1L1'
SKIP = {'my'}
W, H = 1200, 1000
OUT = ROOT / 'assets/pics'
SCENES = ROOT / 'assets/scenes'
PLACE_DIR = ROOT / 'assets/places'
MATTES = ROOT / 'design/work/mattes'        # (a local cache: design/ stays out of the repo)
OWN_BG = 0.4    # this much of a transparent-cornered picture being background to the matte = it carries its own (2026-12-08:
                # nap 66 %; the next ones are pictures whose prop matters — dig's soil 29 %, sit's chair 20 % — and stay)
OUT.mkdir(parents=True, exist_ok=True)
LETTERS = {'m': 'Mm', 'a': 'Aa', 's': 'Ss', 't': 'Tt', 'p': 'Pp', 'n': 'Nn', 'i': 'Ii', 'c': 'Cc', 'f': 'Ff', 'd': 'Dd'}

# where an object stands in each place (1200 x 1000 frame px): its middle x, the ground line under it (None = it floats,
# its middle at y), and the box it may fill
PLACES = {
    'garden': (600, 905, 720, 700), 'doorway': (640, 880, 760, 620), 'fireside': (500, 880, 680, 620),
    'kitchen': (600, 820, 700, 580), 'picnic': (560, 860, 760, 620), 'party': (600, 900, 760, 640),
    'window': (580, 830, 660, 640), 'park': (560, 860, 700, 640), 'jungle': (600, 900, 760, 700),
    'sky': (600, None, 640, 600), 'playroom': (560, 900, 760, 680), 'room': (620, 900, 780, 700),
    'bathroom': (580, 920, 760, 720), 'table': (600, 870, 720, 620), 'forest': (600, 900, 720, 700),
    'dresser': (520, 730, 640, 560),
}
SKY_Y = 430
SPOT = {'cook': (600, 930, 700, 780)}       # a word that needs more room than its place's spot (a girl standing at the counter)
# the place for each Lesson 2-10 word (a word in two lessons — can, cap, cat, fan, fin, fish — has one picture)
PLACE = {
    # L2 short a
    'ant': 'jungle', 'apple': 'picnic', 'ax': 'forest', 'bag': 'playroom', 'bat': 'doorway', 'cab': 'garden',
    'can': 'party', 'cap': 'dresser', 'cat': 'fireside', 'fan': 'room', 'hat': 'window', 'jam': 'table',
    'pan': 'kitchen', 'van': 'park',
    # L3 s
    'saw': 'playroom', 'seal': 'park', 'see': 'park', 'sink': 'bathroom', 'sip': 'table', 'soap': 'window',
    'sock': 'doorway', 'soup': 'kitchen', 'spoon': 'party', 'sun': 'sky',
    # L4 t
    'table': 'room', 'tail': 'garden', 'ten': 'party', 'tent': 'forest', 'tie': 'dresser', 'tiger': 'jungle',
    'toast': 'kitchen', 'toe': 'doorway', 'toy': 'playroom', 'tub': 'bathroom', 'turkey': 'park', 'turtle': 'picnic',
    # L5 p
    'paint': 'window', 'pat': 'fireside', 'peach': 'picnic', 'pencil': 'dresser', 'pie': 'kitchen', 'pop': 'party',
    'pot': 'table',
    # L6 n
    'nail': 'window', 'nap': 'fireside', 'nest': 'forest', 'net': 'park', 'nose': 'room', 'nut': 'picnic',
    # L7 short i
    'big': 'jungle', 'fin': 'sky', 'fish': 'bathroom', 'hit': 'park', 'inch': 'window', 'ink': 'table', 'lip': 'room',
    'pin': 'dresser', 'sit': 'fireside', 'tip': 'playroom',
    # L8 c
    'cake': 'picnic', 'car': 'garden', 'comb': 'bathroom', 'cook': 'kitchen', 'cow': 'park', 'cup': 'window',
    'cut': 'table',
    # L9 f
    'fat': 'fireside', 'feather': 'window', 'fit': 'playroom', 'foot': 'doorway', 'fork': 'kitchen',
    # L10 d
    'dad': 'garden', 'desk': 'playroom', 'dig': 'forest', 'dip': 'kitchen', 'dog': 'park', 'doll': 'fireside',
    'door': 'room', 'dry': 'bathroom', 'duck': 'picnic',
}


def cover(im):
    """cover-crop to the puzzle frame (6:5), keeping the middle where the word sits"""
    w0, h0 = im.size
    if abs(w0 / h0 - W / H) < 1e-3:
        box = (0, 0, w0, h0)
    elif w0 / h0 > W / H:
        nw = round(h0 * W / H); left = (w0 - nw) // 2; box = (left, 0, left + nw, h0)
    else:
        nh = round(w0 * H / W); top = (h0 - nh) // 2; box = (0, top, w0, top + nh)
    return im.crop(box).resize((W, H), Image.LANCZOS)


_session = None


def subject_matte(obj):
    """the salient-object matte (0..1) of a pack picture laid on white — rembg birefnet-general, cached by content"""
    global _session
    f = MATTES / f"{hashlib.md5(obj.tobytes()).hexdigest()[:16]}.png"
    if not f.exists():
        from rembg import remove, new_session
        _session = _session or new_session('birefnet-general')
        flat = Image.new('RGBA', obj.size, (255, 255, 255, 255)); flat.alpha_composite(obj)
        MATTES.mkdir(parents=True, exist_ok=True)
        remove(flat.convert('RGB'), session=_session, only_mask=True).save(f)
    return np.asarray(Image.open(f).convert('L')).astype(np.float32) / 255


def own_background(obj):
    """a pack picture with a background of its own -> (the picture without it, why), else (obj, None); the result's
    alpha is None when the background can't be cut cleanly (then the picture is used whole).
    - opaque corners = a full background: a plain one (the border mostly one colour, like see's white sky) is cut away
      from the edges in (flood fill of that colour), anything else can't be cut;
    - else the salient-object matte: when more than OWN_BG of the opaque part is background to it, the background parts
      that sit ABOVE the subject (behind it — nap's window) are cut away; the ones under it (the bed, a chair, a plate:
      what the subject rests on) stay."""
    rgb = np.asarray(obj.convert('RGB')).astype(np.int16)
    A = np.asarray(obj.getchannel('A')).astype(np.float32) / 255
    solid = A > .5
    corners = sum(bool(solid[y, x]) for y in (0, -1) for x in (0, -1))
    if corners >= 2:
        # a plain background = one flat colour reaching in from the edges: try each corner's colour, keep the largest
        # flood that is flat (a textured one — grass — is the picture, not its background)
        best = None
        for y, x in ((0, 0), (0, -1), (-1, 0), (-1, -1)):
            col = rgb[y, x]
            lab, _ = ndi.label((np.abs(rgb - col).max(axis=2) < 26) & solid)
            edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
            fill = np.isin(lab, list(edge))
            if fill.mean() > .12 and rgb[fill].std(axis=0).max() < 14 and (best is None or fill.mean() > best[0].mean()):
                best = (fill, col)
        if best is None:
            return obj, 'its own full background (not plain: used whole)'
        bgm, col = best
        why = f'{corners} opaque corners, a plain {"white" if col.min() > 230 else "flat"} background ({bgm.mean():.0%}) cut'
    else:
        m = subject_matte(obj)
        own = solid & (m < .5)
        part = float(own.sum() / max(1, solid.sum()))
        if part <= OWN_BG:
            return obj, None
        subj_y = np.nonzero(m >= .5)[0].mean()
        lab, n = ndi.label(ndi.binary_opening(own, iterations=3))
        bgm = np.zeros_like(own)
        for i in range(1, n + 1):
            ys = np.nonzero(lab == i)[0]
            if len(ys) > own.size * .002 and ys.mean() < subj_y:
                bgm |= lab == i
        bgm = ndi.binary_dilation(bgm, iterations=4) & (A > .01) & (m < .5)    # (with the frame's soft outline)
        why = f'{part:.0%} of it background to the matte, the part above the subject cut'
    keep = 1 - ndi.gaussian_filter(bgm.astype(np.float32), 1.2)
    cut = obj.copy()
    cut.putalpha(Image.fromarray((A * keep * 255).round().clip(0, 255).astype(np.uint8)))
    return cut, why


CAUGHT = {}


def place_pic(png, place, spot=None, w=None):
    """the pack's cut-out picture standing in one of the game's places"""
    obj, why = own_background(Image.open(png).convert('RGBA'))
    if why:
        CAUGHT[w] = why
    a = np.asarray(obj.getchannel('A')) > 128
    if why and (a.mean() < .05 or 'used whole' in why):       # can't be cut: the picture itself is the puzzle picture
        return cover(Image.open(png).convert('RGB'))
    cut = {s for s, v in (('T', a[0].mean()), ('B', a[-1].mean()), ('L', a[:, 0].mean()), ('R', a[:, -1].mean())) if v > .03}
    if a.mean() > .99:                                        # a whole picture of its own, nothing to see through
        return cover(obj.convert('RGB'))
    bg = Image.open(PLACE_DIR / f'{place}.jpg').convert('RGBA')
    cx, ground, mw, mh = spot or PLACES[place]
    x0, y0, x1, y1 = obj.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    if 'L' in cut: x0 = 0
    if 'R' in cut: x1 = obj.width
    if 'T' in cut: y0 = 0
    if 'B' in cut: y1 = obj.height
    bw, bh = x1 - x0, y1 - y0
    if len(cut) == 4:                                         # touching every side (see, its sky cut away): fill the frame
        s = max(W / bw, H / bh)
    elif 'L' in cut and 'R' in cut:
        s = W / bw
    elif 'T' in cut and 'B' in cut:
        s = H / bh
    elif 'T' in cut and ground:                               # reaching down from the top edge onto the ground
        s = min(ground / bh, mw * 1.15 / bw)
    else:
        s = min(mw / bw, (mh * 1.25 if cut else mh) / bh)
    w, h = round(bw * s), round(bh * s)
    # where the box goes: a cut side on the frame's side, else on the place's ground (or floating in the sky)
    x = 0 if 'L' in cut and 'R' not in cut else W - w if 'R' in cut and 'L' not in cut else round((W - w) / 2) if 'L' in cut else round(cx - w / 2)
    if len(cut) == 4: y = round((H - h) / 2)
    elif 'T' in cut and 'B' not in cut: y = 0
    elif 'B' in cut: y = H - h
    elif ground is None: y = round(SKY_Y - h / 2)
    else: y = ground - h
    if not cut:
        x = max(24, min(W - 24 - w, x)); y = max(24, y)
    o = obj.crop((x0, y0, x1, y1)).resize((w, h), Image.LANCZOS)
    if ground is not None and not ({'T', 'B'} & cut or cut == {'L'}):
        # a soft contact shadow on the ground under it
        sh = Image.new('L', (W, H), 0)
        ImageDraw.Draw(sh).ellipse((x + w * .12, y + h - h * .05 - 14, x + w * .88, y + h + h * .03 + 14), fill=92)
        sh = sh.filter(ImageFilter.GaussianBlur(22))
        bg = Image.composite(Image.new('RGBA', (W, H), (58, 40, 70, 255)), bg, sh)
    bg.alpha_composite(o, (x, y))
    return bg.convert('RGB')


def retry(fn, *a):
    for t in range(8):                                        # the server is shared (2 at a time): wait on a busy answer
        try:
            return fn(*a)
        except Exception as e:  # noqa: BLE001
            if t == 7:
                raise
            print('  busy, again in', 4 + 4 * t, 's:', str(e)[:80]); time.sleep(4 + 4 * t)


def expected(L):
    """word -> the server's expected phonemes: the pack cache (lessonpack.phonemes) or papi.g2p (cached in the kit)"""
    cf = KIT / 'cache' / 'ph' / f"{L['tb_id']}.json"
    c = json.loads(cf.read_text()) if cf.exists() else {}
    c = c if c.get('_version') == L['resource_version'] else {}
    todo = [e['w'].lower() for e in L['targets'] if e['w'].lower() not in c]
    g = retry(papi.g2p, todo) if todo else {}
    return {e['w']: c.get(e['w'].lower()) or g[e['w'].lower()] for e in L['targets']}


# ── Lesson 1 (unchanged) ──────────────────────────────────────────────────────────────────────────────────────
pk = lessonpack.load(lessonpack.pack_dir(TB))
lessonpack.phonemes(pk)
WORDS = [w for w, e in pk['words'].items()
         if w[0] == 'm' and w not in SKIP and e['image'] and e['audio'] and e['audio_src'] == 'pack']
words = []
for w in WORDS:
    e = pk['words'][w]
    scene = SCENES / f'{w}.jpg'
    if not scene.exists():
        raise SystemExit(f'missing storybook scene: {scene}')
    cover(Image.open(scene).convert('RGB')).save(OUT / f'{w}.webp', quality=88, method=6)
    words.append({'w': w, 'ko': e['ko'], 'ph': e['ph'], 'img': f'assets/pics/{w}.webp',
                  'act': [a.split('.')[-2] + '.' + a.split('.')[-1] for a in e['activities']]})
    print(w, ' '.join(e['ph']))
L1 = {'n': 1, 'pack': TB, 'resource_version': pk['resource_version'], 'unit': pk['unit'], 'lesson': 1, 'title': 'Mm',
      'letters': 'Mm', 'sound': pk['sound']['text'], 'kind': 'consonant', 'words': words}

# ── Lessons 2-10 ──────────────────────────────────────────────────────────────────────────────────────────────
all_lessons, made = [L1], set()
for n in lessons.ALL[1:]:
    L = lessons.lesson(n)
    ph = expected(L)
    ws = []
    for e in L['targets']:
        w = e['w']
        if w not in PLACE:
            raise SystemExit(f'L{n} {w}: no place for it in PLACE')
        if w not in made:
            place_pic(e['image'], PLACE[w], SPOT.get(w), w).save(OUT / f'{w}.webp', quality=86, method=6)
            made.add(w)
        ws.append({'w': w, 'ko': e['ko'], 'ph': ph[w], 'img': f'assets/pics/{w}.webp',
                   'act': [a.split('.')[-2] + '.' + a.split('.')[-1] for a in e['activities']]})
    all_lessons.append({'n': n, 'pack': L['tb_id'], 'resource_version': L['resource_version'],
                        'unit': int(L['tb_id'].split('.U')[1][0]), 'lesson': int(L['tb_id'].rsplit('L', 1)[1]),
                        'title': L['label'], 'letters': LETTERS[L['sound']], 'sound': L['sound'], 'kind': L['kind'], 'words': ws})
    print(f"L{n} {L['label']}: {' '.join(x['w'] for x in ws)}")

print('own background, cut away:', CAUGHT or 'none')
data = {'book': pk['book'], 'pack': TB, 'resource_version': pk['resource_version'], 'unit': pk['unit'], 'lesson': 1,
        'title': 'Mm', 'sound': pk['sound']['text'], 'size': [W, H], 'words': words, 'lessons': all_lessons}
(ROOT / 'js/words.js').write_text('/* generated by tools/build_pics.py — do not edit */\nwindow.PP_WORDS = '
                                  + json.dumps(data, ensure_ascii=False, indent=1) + ';\n', encoding='utf-8')

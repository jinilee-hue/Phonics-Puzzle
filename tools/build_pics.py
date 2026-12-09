"""Puzzle pictures + word lists for FPR K Lessons 1-10 (user 2026-12-08: "파닉스 lesson별 게임들은 lesson10까지는 이어서 할수
있게 … 이미지 및 음가는 콘스텔라에서 필요한거 다운받아"), read with phonics-kit/tools/lessonpack.py and lessons.py.

Lesson 1 (FP.K.U1L1, Mm): every m-word of the pack that has a picture and the content team's audio — the activity words
(A-HN.TW, A-IN.SI, A-IP.SW), the sound-sort words (A-SS.SO: mail, mask, match, mice, mouth) and mug from the listening
sentence; 'my' (a function word, its picture is a girl) is left out.
Lessons 2-10: the words are phonics-kit lessons.lesson(n)['targets'] (the lesson's sound, with the pack's picture AND its
official recording).
Every word's picture is its own scene, assets/scenes/<w>.jpg, in the same bright pastel toy world as the playroom
background (assets/img/bg.webp) — the pack's object sitting in a place it belongs. Lesson 1's 18 were made by hand; the
Lesson 2-10 ones (user 2026-12-09: "단어마다 새로 만들어") by tools/build_scenes.py: a background painted for the word
(Figma AI) with the pack's own cut-out picture set into it. This script only cover-crops each scene to the puzzle's 6:5
frame. It does not paint the scenes.
The expected phonemes (`ph`, the phonics-api judge's table): the server's G2P — the pack's phoneme cache
(lessonpack.phonemes), or papi.g2p for a word that cache doesn't have yet.

-> assets/pics/<w>.webp (1200 x 1000) + js/words.js (Lesson 1's fields at the top as before, + `lessons`: all ten)
uv run --with pillow python tools/build_pics.py
"""
import json, pathlib, sys, time
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
KIT = pathlib.Path.home() / 'Documents/Jini/2026/Phonics/phonics-kit'
sys.path.insert(0, str(KIT / 'tools'))
import lessonpack, lessons, papi  # noqa: E402

TB = 'FP.K.U1L1'
SKIP = {'my'}
W, H = 1200, 1000
OUT = ROOT / 'assets/pics'
SCENES = ROOT / 'assets/scenes'
OUT.mkdir(parents=True, exist_ok=True)
LETTERS = {'m': 'Mm', 'a': 'Aa', 's': 'Ss', 't': 'Tt', 'p': 'Pp', 'n': 'Nn', 'i': 'Ii', 'c': 'Cc', 'f': 'Ff', 'd': 'Dd'}


def scene_pic(w):
    """the word's scene, cover-cropped to the puzzle frame -> assets/pics/<w>.webp"""
    scene = SCENES / f'{w}.jpg'
    if not scene.exists():
        raise SystemExit(f'missing scene: {scene} (Lessons 2-10: tools/build_scenes.py)')
    cover(Image.open(scene).convert('RGB')).save(OUT / f'{w}.webp', quality=88, method=6)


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


# ── Lesson 1 ──────────────────────────────────────────────────────────────────────────────────────────────
pk = lessonpack.load(lessonpack.pack_dir(TB))
lessonpack.phonemes(pk)
WORDS = [w for w, e in pk['words'].items()
         if w[0] == 'm' and w not in SKIP and e['image'] and e['audio'] and e['audio_src'] == 'pack']
words = []
for w in WORDS:
    e = pk['words'][w]
    scene_pic(w)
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
        if w not in made:                                      # (can, cap, cat, fan, fin, fish: in two lessons)
            scene_pic(w)
            made.add(w)
        ws.append({'w': w, 'ko': e['ko'], 'ph': ph[w], 'img': f'assets/pics/{w}.webp',
                   'act': [a.split('.')[-2] + '.' + a.split('.')[-1] for a in e['activities']]})
    all_lessons.append({'n': n, 'pack': L['tb_id'], 'resource_version': L['resource_version'],
                        'unit': int(L['tb_id'].split('.U')[1][0]), 'lesson': int(L['tb_id'].rsplit('L', 1)[1]),
                        'title': L['label'], 'letters': LETTERS[L['sound']], 'sound': L['sound'], 'kind': L['kind'], 'words': ws})
    print(f"L{n} {L['label']}: {' '.join(x['w'] for x in ws)}")

data = {'book': pk['book'], 'pack': TB, 'resource_version': pk['resource_version'], 'unit': pk['unit'], 'lesson': 1,
        'title': 'Mm', 'sound': pk['sound']['text'], 'size': [W, H], 'words': words, 'lessons': all_lessons}
(ROOT / 'js/words.js').write_text('/* generated by tools/build_pics.py — do not edit */\nwindow.PP_WORDS = '
                                  + json.dumps(data, ensure_ascii=False, indent=1) + ';\n', encoding='utf-8')

"""Voice clips for Phonics Puzzle -> assets/voice/*.mp3 + js/voice.js + js/voice-data.js (base64, so file:// plays too)
- WORDS (js/words.js) and the LETTER SOUND /m/: the lesson pack's own audio (Phonics/공통자료/FP.K.U1L1-lesson-pack via
  phonics-kit/tools/lessonpack.py; mirror/mitt/mushroom are WAV takes there, the rest official MP3s).
- Lessons 2-10 (js/words.js `lessons`): each word's official recording and the lesson's letter sound (phonemes/<x>.mp3, the
  pack's 음가: s:a, s:s … s:d), trimmed and levelled the same way. They are files only (fetched when their lesson starts);
  voice-data.js keeps Lesson 1 and the tutor lines, as before.
- TUTOR LINES (EN + KO, 18 each): phonics-api TTS in the tutor voice of the phonics games (phonics-kit tts_voice.tutor:
  English = Ava Multilingual shaped to the old 'aiden', Korean = the native ko-KR-SunHi HD +5 % via SSML since 2026-12-02),
  every take read back with whisper and retaken until heard right (phonics-kit tutor_takes.best). Needs
  ~/.config/phonics-api/key and the video-vision venv.
Every clip is trimmed and levelled; {key: [file, start s, gain, dur s]} is applied at playback.
uv run --with numpy python tools/build_voice.py               (everything; the tutor lines need the key + read-back)
uv run --with numpy python tools/build_voice.py --keep-tutor  (words + letter sounds only; the tutor clips stay as they are)
"""
import base64, json, pathlib, subprocess, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path.home() / 'Documents/Jini/2026/Phonics/phonics-kit/tools'))
import lessonpack  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets' / 'voice'
TB = 'FP.K.U1L1'
SR = 24000
FR = int(SR * .01)
LEAD, TAIL = .10, .25
WJ = json.loads((ROOT / 'js/words.js').read_text(encoding='utf-8').split('=', 1)[1].rstrip().rstrip(';'))
WORDS = [w['w'] for w in WJ['words']]
KEEP_TUTOR = '--keep-tutor' in sys.argv

# lines said the way you talk to a child (user 2026-11-24: "가이드 음성이 어색하대" → 문장·말투): no "잘했어" after a miss,
# no stiff requests ("마이크를 허용해 줘" → "네 목소리를 들을 수 있게 마이크를 켜 줘")
LINES = {
    'hello': "Let's play Phonics Puzzle!",
    'howto': 'Drag each piece to the right spot!',
    'howto2': 'When the picture is done, say the word!',
    'tryit': "Now it's your turn!",
    'done': 'You did it!',
    'sayit': 'Your turn! Say it!',
    'again': 'One more time!',
    'great1': 'Great job!',
    'great2': 'You got it!',
    'great3': 'Wonderful!',
    'goodtry': "That's okay! Let's keep going!",
    'jump': 'Too tricky? Tap the jump button!',
    'hint': 'This piece goes here!',
    'oops': 'Oops! Try another spot!',
    'level': 'Level clear!',
    'allclear': 'Amazing! You finished every puzzle!',
    'micask': 'Turn on the microphone so I can hear you!',
    'pressstart': 'Tap start to play!',
}
LINES_KO = {
    'hello': '우리 같이 파닉스 퍼즐 해 볼까?',
    'howto': '조각을 끌어다가 꼭 맞는 자리에 놓아 봐!',
    'howto2': '그림을 다 맞추면 단어를 말해 보자!',
    'tryit': '이번엔 직접 해 봐!',          # '네 차례' is heard as '내 차례' (네/내 sound alike)
    'done': '와, 그림 완성!',
    'sayit': '이제 네가 말해 봐!',
    'again': '한 번 더 말해 볼까?',
    'great1': '잘했어!',
    'great2': '맞았어!',
    'great3': '정말 멋져!',
    'goodtry': '괜찮아, 다음엔 잘할 수 있어!',
    'jump': '어려우면 점프 버튼을 눌러서 넘어가도 돼!',
    'hint': '이 조각은 여기야!',
    'oops': '앗, 거기가 아니야. 다른 자리에 놓아 봐!',
    'level': '야호! 통과했어!',
    'allclear': '우와! 퍼즐을 전부 완성했어!',
    'micask': '네 목소리를 들을 수 있게 마이크를 켜 줘!',
    'pressstart': '시작 버튼을 눌러 봐!',
}
assert set(LINES) == set(LINES_KO), set(LINES) ^ set(LINES_KO)


def decode(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def speech(x, floor_db):
    n = len(x) // FR
    rms = np.sqrt((x[:n * FR].reshape(n, FR) ** 2).mean(1) + 1e-12)
    return rms, np.nonzero(rms > rms.max() * 10 ** (floor_db / 20))[0]


def trim(raw, dst, target_db=-18, floor_db=-40):
    _, act = speech(decode(raw), floor_db)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(raw), '-t', f'{(act[-1] + 1) * FR / SR + TAIL:.3f}',
                    '-ac', '1', '-ar', str(SR), '-c:a', 'libmp3lame', '-b:a', '64k', '-map_metadata', '-1', str(dst)], check=True)
    y = decode(dst)
    rms, act = speech(y, floor_db)
    voiced = rms[act[0]:act[-1] + 1]
    loud = np.sqrt((voiced[voiced > voiced.max() * .1] ** 2).mean())
    g = min(10 ** (target_db / 20) / loud, 10 ** (-1 / 20) / np.abs(y).max())
    start = max(0., act[0] * FR / SR - LEAD)
    return [round(start, 3), round(float(g), 3), round(len(y) / SR - start, 3)]


OUT.mkdir(parents=True, exist_ok=True)
for f in OUT.glob('*.mp3'):
    if not (KEEP_TUTOR and f.name[:2] in ('t_', 'k_')):
        f.unlink()
pk = lessonpack.load(lessonpack.pack_dir(TB))
clips = {}
for w in WORDS:
    dst = OUT / f'w_{w}.mp3'
    clips[f'w:{w}'] = [dst.name, *trim(pk['words'][w]['audio'], dst)]
snd = pk['sound']
dst = OUT / f"s_{snd['text']}.mp3"
clips['s:' + snd['text']] = [dst.name, *trim(snd['audio'], dst)]
EMBED = set(clips)                         # (Lesson 1 + the tutor go into voice-data.js)
import lessons  # noqa: E402
for L in WJ.get('lessons', [])[1:]:
    LP = lessons.lesson(L['n'])
    src = {e['w']: e['audio'] for e in LP['targets']}
    for x in L['words']:
        if f"w:{x['w']}" not in clips:
            dst = OUT / f"w_{x['w']}.mp3"
            clips[f"w:{x['w']}"] = [dst.name, *trim(src[x['w']], dst)]
    if 's:' + L['sound'] not in clips:
        dst = OUT / f"s_{L['sound']}.mp3"
        clips['s:' + L['sound']] = [dst.name, *trim(LP['phoneme'], dst)]
    print(f"L{L['n']} /{L['sound']}/ + {len(L['words'])} words")
import tts_voice  # noqa: E402
if KEEP_TUTOR:                             # the tutor clips as the last full build made them
    old = json.loads((ROOT / 'js/voice.js').read_text(encoding='utf-8').split('=', 1)[1].rstrip().rstrip(';'))
    for k, v in old['clips'].items():
        if k[:2] in ('t:', 'k:'):
            if not (OUT / v[0]).exists():
                raise SystemExit(f'--keep-tutor: {v[0]} is missing — run the full build')
            clips[k] = v
    if set(old['lines']) != set(LINES) or old['lines'] != LINES or old['lines_ko'] != LINES_KO:
        raise SystemExit('--keep-tutor: the tutor lines changed — run the full build')
else:
    import tutor_takes  # noqa: E402
    got, never = tutor_takes.best([(f't:{k}', t, 'en') for k, t in LINES.items()] + [(f'k:{k}', t, 'ko') for k, t in LINES_KO.items()])
    if never:
        print('never heard right (kept take 1 — check by ear):', never)
    for pre, table in (('t', LINES), ('k', LINES_KO)):
        for k in table:
            dst = OUT / f'{pre}_{k}.mp3'
            clips[f'{pre}:{k}'] = [dst.name, *trim(got[f'{pre}:{k}'], dst, target_db=-17, floor_db=-50)]
EMBED |= {k for k in clips if k[:2] in ('t:', 'k:')}
(ROOT / 'js/voice.js').write_text('/* generated by tools/build_voice.py — do not edit */\nwindow.PP_VOICE = '
                                  + json.dumps({'voice': tts_voice.TUTOR_VOICE, 'engine': 'phonics-api', 'clips': clips, 'lines': LINES, 'lines_ko': LINES_KO}, ensure_ascii=False, indent=0) + ';\n', encoding='utf-8')
data = {k: base64.b64encode((OUT / v[0]).read_bytes()).decode() for k, v in clips.items() if k in EMBED}
(ROOT / 'js/voice-data.js').write_text('/* generated by tools/build_voice.py — do not edit */\nwindow.PP_VOICE_DATA = '
                                       + json.dumps(data) + ';\n', encoding='utf-8')
print(len(clips), 'clips', sum((OUT / v[0]).stat().st_size for v in clips.values()) // 1024, 'KB')

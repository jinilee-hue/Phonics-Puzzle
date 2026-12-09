# Phonics Puzzle (파닉스 퍼즐) — 레슨팩 단어 직소 퍼즐 (FPR K Lesson 1-10)

교재 **FPR K Lesson 1 (Mm) → Lesson 10 (Dd)** 레슨팩(`../공통자료/<tb_id>-lesson-pack`)의 그림 단어로 만든 직소 퍼즐.
레슨마다 그 소리의 단어(phonics-kit `tools/lessons.py` targets)를 쓰고, 잘하면 레슨 안의 조각 단계가 오르다가 다음 레슨으로 이어진다(2026-12-08).
그림은 레슨팩 단어 그림을 놀이방과 같은 밝은 파스텔 장면 안에 앉힌 것(단어마다 따로 만든 장면)이다. 그림이 먼저 보이고 단어를 들려준 뒤 조각으로 흩어져 PIECES 트레이로 날아간다. 흐린 그림 위에 조각을 끌어다 맞추면
색 폭발·별·음표·+100. 다 맞추면 이음새가 사라지고 단어(m은 분홍)와 "/m/ /m/ 단어" 챈트(팩 음성) → 아이가 단어를 말한다
(맞으면 금색 마이크, 두 번 놓쳐도 "잘했어!" 하고 넘어감, 마이크를 누르면 다시 시도) → 다음.

## 별과 스티커북 (점수 대신, 2026-11-22 사용자 선택)
- 레벨은 고르지 않는다(사용자 2026-11-22: "레벨 고르기 없이"). START는 저장된 레슨·레벨부터 이어 하고, 퍼즐판 왼쪽 위 LEVEL 탭은 표시만 한다(LEVEL n + 조각 격자 + 그림마다 점 3개, 누를 수 없음).
  로고 오른쪽의 같은 모양 탭 = LESSON n + 그 레슨 글자(Mm·Aa·Ss·Tt·Pp·Nn·Ii·Cc·Ff·Dd, 분홍).
- 그림마다 별 최대 3개: ① 완성 ② 틀린 자리 없이 ③ 단어를 맞게 말함(판정할 수 없으면 ③은 없음). 왼쪽 위 점수판에 합계와 이 그림의 3칸이 함께 있다 — 받으면 칸이 켜지고 합계가 바로 오른다(사용자 2026-11-22: "별 획득은 위에 점수판이랑 합칠수 없어?").
- 결과 카드(한 판 = 그림 3장 끝): 그림 1장 평균 별 2.6+ → 큰 별 3개, 2+ → 2개, 그 밖 1개. 그림마다 받은 별 표시.
  평균 2개 이상 → LEVEL UP!(새 레벨의 조각 격자 타일, 다음 판부터 그 레벨), 레슨의 맨 위 레벨이면 NEXT LESSON!(다음 레슨 글자 타일,
  다음 판부터 다음 레슨 2×2), Lesson 10 맨 위면 ALL CLEAR!(그대로 반복), 그 밖 → GOOD TRY!(같은 레벨). 평균 1.5 미만이 두 판 연속이면
  한 레벨 내려간다(1 아래로는 안 감, 앞 레슨으로도 안 감). `pp.level.v1` = { lesson: 1-10, poor }, 레벨 = 공통 기록 `phonics.progress`의
  puzzle.level(예전 저장 { lesson: 'FP.K.U1L1' } + 레벨 k → Lesson 1 레벨 k). played 기록에 lesson·nextLesson을 더 적는다.
- 완성한 그림 = 타이틀 왼쪽 위 '스티커북'의 스티커. 별 3개면 금테, 누르면 "/m/ /m/ 단어"(그 레슨 소리). 기기에 저장(`localStorage.ppStickers`, 최고 별 수, 단어별 —
  두 레슨에 있는 can·cap·cat·fan·fin·fish는 같은 스티커). 스티커북은 레슨 한 쪽씩: 두 번째 레슨에 가면 제목 옆에 그 쪽 글자, Decorate 양옆에 ‹ › 가 생기고,
  지금 레슨 쪽으로 열린다. Decorate 트레이 = 보고 있던 쪽의 스티커(벽 스티커는 `ppDecor`에 l = 레슨 쪽).

- 단어 18개 = 팩에서 그림·공식 음성이 있는 m 단어 전부: 활동 단어(A-HN.TW·A-IN.SI·A-IP.SW) 12 + 소리 분류(A-SS.SO)
  mail·mask·match·mice·mouth + 문장 단어 mug. `my`(기능어, 소녀 그림)는 제외.
- Lesson 2-10 단어 = kit `lessons.lesson(n)['targets']`(그 레슨 소리 + 팩 그림 + 공식 녹음): L2 short a 14 · L3 s 10 · L4 t 12 · L5 p 7 ·
  L6 n 6 · L7 short i 10 · L8 c 10 · L9 f 8 · L10 d 9. 모음 레슨(a, i)은 단어 속 모음이 분홍(c**a**t, b**i**g), 나머지는 첫 글자.
- 게임 레벨(`LEVELS` 표, 늘릴 수 있음): 2×2 → 3×2 → 3×3 → 4×3 → 4×4 → 5×4. 한 판 = 그림 3장 — 기기마다 섞은 레슨 덱(L1 `pp.mdeck.v1`,
  L2-10 `pp.mdeck.v1.L<n>`)에서 다음 3장을 꺼내므로 레슨 단어가 다 돈 뒤에 다시 나온다(L6은 6단어라 두 판에 한 바퀴).
- 디자인 = 사용자 목업 2장(`design/ref_title.png`, `ref_game.png`), 모션 = 참고 영상(`design/ref_motion.mp4`):
  로고 낙하·둥실거림·빛줄기, 배경 별 반짝임·느린 드리프트(마우스 시차), START 반짝임·탭하는 손 → START 금색 반짝이 + 로고가 떠오르며 퇴장
  (색 회오리는 사용자 요청으로 뺌) → 액자 둘레 반짝이 혜성·HUD 팝업·트레이 슬라이드.
- 버튼 = 사용자 시트 `design/puzzle_assets.png`를 `tools/cut_buttons.py`로 잘라 그대로(`assets/img/ui`): LEVEL 배지·위/아래. 점수 = 시트 트로피(`tools/cut_trophy.py`) + 둥근 상자,
  소리·나가기·키는 시트의 빈 분홍 젤리 + 같은 아이콘 그림체. 점수·레벨 글자는 빈 리본 위에 실시간으로 쓴다.
  게임: 왼쪽 레벨·점수, 오른쪽 소리·나가기 / 타이틀: 왼쪽 키, 오른쪽 언어 토글(파닉스 공통 토글, 분홍)·소리·나가기.
  높이 7.6u, 가장자리 3u(파닉스 공통). 시트의 Home·Restart·뒤로·일시정지·설정·국기는 잘라만 둠.
- 튜터 = 사용자 토끼(`design/puzzle_tuter.png`). `tools/build_tutor.py`가 몸통·두 귀·두 눈썹으로 나눈다(무손실, 원래 눈·입·눈썹
  자리는 피부로 채움). 눈·입은 SVG(index.html .face): 눈 깜빡임·조각 따라보기, 입은 음성 크기를 따라 벌어짐.
  표정 6가지(smile·happy·wow·wink·cheeky·oops) — 대사마다 바뀌고, 맞히면 happy, 틀리면 oops, 힌트는 cheeky.
  QA: `uv run --with playwright==1.62.0 --with pillow python tools/qa/tutor_faces.py <out>`
- 손 = 파닉스 공통 흰 손(`../Toy-Catch/assets/img/hand.webp`, Croco·Match·Magic Block과 같은 파일, 손끝 38%·2%).
  액자 별 = `assets/img/ui/frame_star.svg`(둥근 볼록 별), 모서리 별은 둥근 모서리 안쪽으로.

## 실행
`실행.command` 더블클릭 (또는 `python3 tools/serve.py 5267` → http://127.0.0.1:5267/).
URL: `?fast=1`(연출 단축) `?lesson=1…10`·`?step=1…6`(=`?level`, START가 그 레슨·레벨로 — 저장도 됨) `?words=moon,map,…`(이 순서로 3장씩, 덱은 안 건드림).

## 발음 판정 = phonics-api (파닉스 공통 규칙)
- 타이틀 왼쪽 위 열쇠 버튼 → 키 입력(기기·주소마다 한 번, `localStorage.phonics_api_key`). 점: 민트 = 회사 서버 판정, 모래색 = 기기 안 판정.
  키는 코드·저장소에 넣지 않는다. 팀 키 원문은 `../phonics-api 사용 가이드 (팀 키 포함).html`.
- 마이크는 START 뒤 한 번 묻는다. 말한 소리 → `/v1/speech/analyze` → `PhonicsAPI.judge`(kit)로 18단어 기대 소리열과 비교,
  Eye Catch와 같은 규칙(서버가 다른 단어로 들으면 기기 안 whisper도 다른 단어로 들어야 오답). 키 없음·오프라인·혼잡 → 기기 안 whisper.
- 튜터 대사 EN/KO 15쌍(인사·방법·완성·말해 봐·한 번 더·칭찬 3·잘했어·힌트·앗·레벨 통과·전부 완성·마이크·시작) = 통합 튜터 목소리.
  언어는 타이틀 국기 토글. 단어·/m/ 소리는 언제나 팩 음성(영어).
- L2-10 공식 녹음을 같은 판정 경로로(2026-12-08, api 172/172): 제 단어 ok 73/86, 다른 단어로 통과 1(cab→cat). 안 된 13개는 서버가
  f를 s로(fan·fat·feather·fin·fish), v·b를 dh로(van·bat), toe·comb의 모음을 'o'(ARPABET 밖)로 들은 것 — kit 판정 규칙(NEAR·RENAME) 몫.
- `?debug` = 들린 소리·기대 소리·판정을 화면에 표시(kit), `?log=1` = 콘솔, `?fake=1` = QA(`__pp.fake.push('ok'|'unclear'|'silence')`).
- `js/mic.js`, `js/stt.js`+`js/stt-worker.js`+`stt/` = Eye Catch 사본, `js/phonics-api.js` = kit 사본(고치지 말고 kit을 고친 뒤 복사).

## 구조 (빌드 없음, Vanilla JS)
| 파일 | 역할 |
|---|---|
| `js/game.js` | 진행(타이틀 → 전환 → 퍼즐 → 단어 → 레벨 클리어), 드래그·스냅·트레이·힌트 |
| `js/jigsaw.js` | 조각 자르기(이웃 조각이 같은 곡선을 공유), 조각/가이드/힌트 그리기 |
| `js/fx.js` | 파티클(반짝이·별·음표·색종이), 액자 혜성, 나선 리본 |
| `js/audio.js` | 팩 음성(단어·/m/), 합성 효과음(스냅은 조각마다 음이 올라감), 배경음악 |

## 생성물 (손으로 고치지 말 것)
- `assets/pics/*.webp`, `js/words.js` ← `uv run --with pillow python tools/build_pics.py`
  (L1-10 모두 `assets/scenes/<단어>.jpg` 장면을 1200×1000으로 맞춰 자를 뿐, 장면을 그리지 않는다. L1 18장은 손으로 만든 장면.)
- `assets/scenes/<L2-10 단어>.jpg` (80장, 2026-12-09 사용자: "단어마다 새로 만들어") ←
  `U2NET_HOME=~/.cache/rembg uv run --with "rembg[cpu]" --with pillow --with numpy --with scipy python tools/build_scenes.py [단어…]`
  배경 = 단어마다 Figma AI(`gpt-image-2.5-flare`, 1200×1000 요청)로 그린 빈 장소 `design/work/scene_bg/<단어>.png`(로컬, 저장소 밖).
  프롬프트 = `STYLE`(L1 같은 파스텔 3D 클레이 장난감 세상) + 단어별 `SETTING`(장소·소품 1-2개, 물체 이름은 안 씀) + 가운데 비워 두기 + 글자·사람·동물 없음
  (`--prompt`로 출력). 물체 = 팩 그림 그대로(모양·색 안 바꿈), 부드러운 접지 그림자와 함께 가운데에 — 자리·크기 = `SPOT`(기본 바닥 880, 높이 62%),
  눕힌 물건(포크·빗·자 등)과 벽에 건 것(dry)은 `FLAT` 그림자, 떠 있는 것(sun·pop·nose·lip·fin·fish·feather·dry)은 바닥 없음,
  tie는 배경의 벽 못에 고리를 건다(`HANG`). 가장자리에서 잘린 그림(sip·toe·hit·cut·dip, cook은 앞치마 끝 = `FORCE_CUT`)은 그 변을 액자 변에 붙인다.
  자기 배경을 가진 그림은 검사로 찾아(모서리 불투명, 또는 불투명한 부분의 40% 넘게가 rembg 매트로 배경 — 매트 캐시 `design/work/mattes`)
  배경을 잘라 낸다: see의 흰 하늘, nap의 창문. 누끼 둘레에 흐린 안개가 남은 그림(pat·tail·tub·paint)은 그 안개만 지운다(`dehaze`).
  배경을 다시 그리려면 같은 프롬프트로 Figma AI → `design/work/scene_bg/<단어>.png`에 받고 이 스크립트 → `build_pics.py`.
- `js/voice.js`, `js/voice-data.js`, `assets/voice/*` ← `uv run --with numpy python tools/build_voice.py`
  (`--keep-tutor` = 단어·음가만 다시, 튜터 파일은 그대로. L2-10 단어·음가 `s:a`…`s:d`는 파일로만 두고 레슨이 시작될 때 받는다 — voice-data.js는 L1+튜터 그대로)
  (단어·/m/ = 팩 공식 음성, 튜터 대사 = phonics-api TTS 통합 목소리 + whisper 되읽기 검사 30/30 통과. 키 `~/.config/phonics-api/key` 필요)
- `assets/img/*` ← `tools/fill_start.py`(LaMa, START 위 손 지우기) → `tools/cut_art.py`(rembg birefnet: 로고·START·손)
  → `tools/build_art.py`. 배경·로고 = 사용자 파일 `design/puzzle_bg.png`·`design/puzzle_logo.png`(다운로드, 2026-11-21 교체;
  전에는 `tools/clean_bg.py`로 목업에서 UI를 지운 배경과 목업에서 자른 로고)
- `js/bgm-data.js`, `assets/audio/bgm.mp3` ← `uv run --with numpy --with scipy python tools/make_bgm.py` (C장조 120BPM 자체 곡)

## QA (headless, Playwright 1.62)
- `uv run --with playwright==1.62.0 python tools/qa/shot.py <out> [W H]` — 타이틀→전환→퍼즐→드래그→스냅→오답→완성→힌트→클리어 스크린샷
- `uv run --with playwright==1.62.0 python tools/qa/level3.py <out> W H` — 3×3, 트레이 스크롤, 전부 맞추기
- `uv run --with playwright==1.62.0 --with pillow python tools/qa/swirl.py <out>` — START 전환 프레임
- `uv run --with playwright==1.62.0 --with pillow python tools/qa/ui_check.py <out>` — 타이틀·전환·HUD·소리 꺼짐·클리어 카드·4:3
- `uv run --with playwright==1.62.0 python tools/qa/word_match.py [url]` — 18판 전부: 보이는 단어 = 판 위 그림 = 들려준 단어
- `uv run --with playwright==1.62.0 python tools/qa/judge_check.py [api|device]` — 팩 녹음 18개를 실제 판정 경로로: 자기 단어 ok,
  다른 단어 불통과여야 함 (2026-11-21 api: 18/18 · 0/18)

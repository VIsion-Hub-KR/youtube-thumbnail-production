# 유튜브 썸네일 프로덕션 스킬

Claude Code와 Codex에서 쓰는 유튜브 썸네일 제작 스킬입니다. 영상 한 편 또는 시리즈를 주면 편마다 7가지 스타일의 1차 시안을 작은 미리보기(250×141)로 만들고, 바둑판(가로 = 편, 세로 = 스타일)으로 보여 줍니다. "B4"처럼 칸을 고르면 그 칸만 1280×720으로 만듭니다.

## 설치

이 폴더를 통째로 스킬 위치에 넣습니다.

- Claude Code: `~/.claude/skills/youtube-thumbnail-production`
- Codex: `~/.codex/skills/youtube-thumbnail-production`

새 대화를 열고 "이 영상 썸네일 만들어"라고 요청합니다.

## 준비물

| 준비물 | 용도 | 설치 |
|---|---|---|
| Python 3 + Pillow | 썸네일 합성 | `python3 -m pip install pillow` |
| Paperlogy 글꼴 (9Black, 8ExtraBold, 5Medium) | 문구 | 무료 글꼴을 내려받아 설치합니다. 설치하지 않을 때는 글꼴 파일을 스킬 폴더 안 `fonts/`에 넣거나 `THUMBKIT_FONT_DIR` 환경 변수로 위치를 알려 줍니다 |
| Codex CLI (로그인 상태) | 1·4·6번 배경 이미지 생성 | `codex login`. 없으면 1·4·6번 배경을 다른 방법으로 만들어 `02_variations/bg/`에 넣습니다 |

macOS에서 만들고 확인했습니다. 합성 스크립트는 Python이라 Windows·Linux에서도 동작하도록 글꼴 위치를 찾게 해 두었습니다. `gen_bg.sh`는 bash가 필요합니다.

## 7가지 스타일

1. 주인공 장면형 — 위쪽 생성 3D 주인공 + 큰 문구
2. 아이콘 연결형 — 빛 고리 3개로 앱 연결 흐름
3. 실제 화면형 — 왼쪽 큰 문구 3줄 + 기울인 실제 화면
4. 에너지 고리 로고형 — 불꽃/번개 고리 속 큰 3D 로고
5. 결과 카드 흐름형 — 검은 바탕, 아이콘 → 결과 화면 카드
6. 3D 캐릭터 장면형 — 로고가 캐릭터가 된 따뜻한 장면
7. 검은 바탕 도식형 — 실제 앱 아이콘 도식

## 직접 실행할 때

```bash
# 1) 작업 폴더에 로고(00_source/logos)와 영상 화면(00_source/frames)을 넣고 job.json을 씁니다
cp examples/job.example.json <작업 폴더>/job.json
# 2) 1·4·6번 배경 생성(프롬프트는 references/seven-styles.md)
bash scripts/gen_bg.sh <작업 폴더> hero-01 <로고 모양 참고 이미지>
# 3) 미리보기 7스타일 × 편 + 바둑판
python3 scripts/make_seven.py <작업 폴더>/job.json a
# 4) 고른 칸만 1280×720
python3 scripts/make_seven.py <작업 폴더>/job.json a --final B4,C1
```

## 들어 있는 것

- `SKILL.md` — 에이전트가 따르는 절차
- `references/seven-styles.md` — job.json 형식, 순서, 배경 생성 프롬프트
- `references/selection-rubric.md`, `references/job-manifest.md` — 선별 기준, 작업 기록 틀
- `scripts/make_seven.py`, `scripts/thumbkit/` — 7스타일 합성 도구
- `scripts/contact_grid.py` — 바둑판 만들기
- `scripts/gen_bg.sh` — Codex CLI 배경 생성
- `assets/` — 2·3번 배경과 빈 번개 고리 배경
- `examples/job.example.json` — 작업 명세 예시

앱 로고 파일은 들어 있지 않습니다. 각자 설치된 앱의 원본 아이콘을 `00_source/logos`에 넣어 씁니다.

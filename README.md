# 유튜브 썸네일 만들기 (youtube-thumbnail-production)

영상이나 대본을 주면 AI가 썸네일 시안 7가지를 만드는 스킬입니다. Claude Code와 Codex에서 씁니다.

![예시 영상 하나로 만든 썸네일 시안 7가지](images/styles.jpg)

위 그림은 이 스킬로 만든 예시입니다. 앱 아이콘과 화면은 가상으로 그렸습니다.

## 이렇게 진행됩니다

1. AI가 영상이나 대본에서 가장 강한 약속 하나를 고릅니다.
2. 7가지 스타일을 작은 그림으로 만들어 한 판에 보여 줍니다.
3. "A4"처럼 칸 이름으로 고르면 그 칸만 1280×720으로 만듭니다.

작게 먼저 보는 이유가 있습니다. 시청자도 휴대폰에서 썸네일을 작게 봅니다. 고르기 전에 큰 그림을 만드는 시간도 아낍니다.

## 설치

Claude Code나 Codex에 아래 글을 붙여 넣으세요.

```text
https://github.com/VIsion-Hub-KR/youtube-thumbnail-production 에 있는 스킬을 설치해 줘.
skills/youtube-thumbnail-production 폴더를 통째로 넣어 줘. 같은 이름의 스킬이 있으면 덮어쓰기 전에 먼저 물어봐 줘.
설치가 끝나면 내 컴퓨터에 더 필요한 프로그램이 무엇인지 알려 줘.
```

새 대화를 열고 "이 영상 썸네일 만들어 줘"라고 하면 시작합니다.

Claude Code의 플러그인으로 넣으려면 입력창에 아래 한 줄을 씁니다.

```text
/plugin install youtube-thumbnail-production --marketplace VIsion-Hub-KR/youtube-thumbnail-production
```

## 준비물

| 항목 | 쓰는 곳 |
|---|---|
| Python 3, Pillow | 썸네일 합성 |
| Paperlogy 글꼴 (9Black, 8ExtraBold, 5Medium) | 문구 |
| Codex CLI (로그인 상태) | 1·6번 배경과 4번의 새 배경 그림 생성 |
| 앱 아이콘과 영상 화면 | 직접 준비합니다. 스킬에는 들어 있지 않습니다 |

Codex가 없어도 2·3·4·5·7번은 만들 수 있습니다. 필요한 배경이 스킬에 들어 있습니다. 1·6번은 배경 그림을 다른 방법으로 만들어 넣으면 됩니다.

영상 화면을 넣기 전에 이메일, 이름, 가격, 키가 보이지 않게 잘라 내세요.

## 읽으면서 배우기

규칙이 왜 있는지 궁금하면 AI에게 물어보세요.

```text
youtube-thumbnail-production 스킬을 읽고, 규칙마다 왜 필요한지 설명해 줘.
스킬에 이유가 적혀 있으면 그대로 알려 주고, 네 추측이면 추측이라고 말해 줘.
```

## 내 채널에 맞게 바꾸기

```text
youtube-thumbnail-production 스킬을 내 채널에 맞게 바꾸고 싶어. 색, 글꼴, 자주 쓸 스타일을 하나씩 물어봐 줘.
```

## 함께 쓰는 스킬

- [AI 가이드 영상](https://github.com/VIsion-Hub-KR/ai-guide-video): 소프트웨어 사용법 영상을 만듭니다.
- [강의 멀티캠 편집](https://github.com/VIsion-Hub-KR/lecture-multicam-edit): 카메라 여러 대로 찍은 수업을 편집합니다.

## 아직 확인하지 못한 것

- macOS에서만 만들고 확인했습니다. Windows와 Linux에서는 실행해 보지 않았습니다.
- 유튜브 업로드 기능은 없습니다. 완성한 그림을 직접 올리세요.

## 라이선스

MIT 라이선스입니다. 자세한 내용은 [LICENSE](LICENSE)를 보세요.

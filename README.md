# 넷씩

AI가 같은 질문에 답한 이름끼리 네 개씩 묶는 하루 한 판 퍼즐입니다.

**바로 하기: https://em-h20.github.io/netssik/**

시연 영상(56초): https://em-h20.github.io/netssik/demo.mp4

"치킨 프랜차이즈 순위 알려줘", "햄버거 프랜차이즈 중에 어디가 제일 맛있어?" 같은 질문 네 개를 AI에게 하고, 답에 나온 이름 16개를 섞어 놓았습니다. 무슨 질문이었는지는 맞혀야 나옵니다. 맘스터치처럼 두 질문에 모두 나온 이름이 함정입니다.

- 가입 없이 바로 풀 수 있고, 하던 판은 브라우저에 저장됩니다.
- 한국 시각 자정에 오늘의 판이 바뀝니다. 다른 판도 골라 풀 수 있습니다.
- 맞힌 질문을 누르면 GenRank.com에서 AI들의 실제 답을 볼 수 있습니다. 막히면 힌트로 질문 네 개를 먼저 볼 수 있습니다.
- 첫 화면에서 어제 판의 정답과 이름마다 답한 AI의 수를 볼 수 있습니다. 어제 푼 기록도 함께 나옵니다.
- 다 풀면 친구에게 도전장을 보낼 수 있습니다. 받은 친구는 내가 몇 번 틀렸는지 보고 같은 판을 풉니다. 주소에는 틀린 횟수(`?vs=0`~`4`)만 들어갑니다.
- 판마다 주소가 있습니다. 예: [3번 판](https://em-h20.github.io/netssik/3/)
- 질문마다 주소가 있습니다. 예: [햄버거 프랜차이즈 중에 어디가 제일 맛있어?](https://em-h20.github.io/netssik/q/restaurant-brands-best-general-3/)

## GenRank.com API를 쓰는 곳

문제와 정답이 모두 [GenRank.com](https://www.genrank.com/ko-kr) API v2의 답에서 나옵니다.

- `/categories/{key}/questions`: 분야별 질문
- `/questions/results`: 질문마다 여러 AI가 답한 이름과 답 본문

이름마다 붙은 "AI 5곳"은 그 이름을 답으로 말한 AI의 수입니다. 추천 순위나 품질 순위가 아닙니다.

## 판을 만드는 순서

| 순서 | 파일 | 하는 일 |
|---|---|---|
| 1 | `more.py` | 질문과 답을 받는다 |
| 2 | `sift_all.py`, `sift.py` | Claude Haiku가 이상한 이름을 거른다. 드라마를 물었는데 방송국이 답으로 나온 경우 등 |
| 3 | `label.py` | Claude Sonnet이 카드용 짧은 이름, 아는 정도, 주제를 붙인다 |
| 4 | `make.py` | 함정이 둘 이상이고 **답이 하나뿐인 판만** 남긴다 |
| 5 | `pick.py` | 정답을 모르는 Claude가 세 번 다 푼 판 가운데 질문이 서로 겹치지 않는 판을 골라 `boards.json` 뒤에 붙인다 |
| 6 | `build_puzzle.py` | 첫 화면, 판마다 한 쪽, 질문마다 한 쪽, `sitemap.xml`을 만든다 |

답이 하나인지는 두 번 봅니다. AI 한 곳이 본문에서 스치듯 말한 이름까지 넣어 세고, 사람들이 상식으로 우길 만한 답까지 넣어 다시 셉니다.

## AI 답을 세어 보니

2026년 12월 27일 주에 AI 여섯 곳이 모두 이름을 댄 질문은 286개였습니다. 여섯 곳이 함께 댄 이름이 있는 질문은 94개뿐이었습니다(표기 차이를 후하게 합쳐도 104개).

- [역대 최고의 영화는?](https://www.genrank.com/ko-kr/q/greatest-films-all-time-ko) 여섯 곳이 모두 댄 영화는 〈잔느 딜망〉 하나입니다.
- [현대 최고의 할리우드 영화는?](https://www.genrank.com/ko-kr/q/hollywood-films-modern-era-ko) 31편이 나왔고, 세 곳 이상이 함께 댄 영화가 없습니다.
- [사무실 간식으로 인기 있는 과자 추천해 줘](https://www.genrank.com/ko-kr/q/food-snacks-best-office-snack) 이름 51가지 가운데 모두가 댄 과자는 빈츠 하나입니다.

`facts.py`가 받아 둔 답에서 세고, 문장이 답과 어긋나면 멈춥니다. 센 방법은 [여기](https://em-h20.github.io/netssik/found/)에 있습니다. 이 숫자는 매주 갱신에 들어가지 않아 측정 주를 함께 적습니다.

## 매주 새 답으로 갱신

GitHub Actions(`.github/workflows/refresh.yml`)가 월요일과 수요일 아침에 `refresh.py`를 돌립니다. GenRank.com에 새 주의 답이 나왔으면 판마다 "AI 5곳" 숫자와 측정 주를 새로 적고 다시 배포합니다.

새 답에서 이름이 빠졌거나 답이 둘 이상이 된 판은 지난 답을 그대로 두고, 오래되면 화면에 알립니다. API 키는 저장소 비밀 값 `GENRANK_API_KEY`에 둡니다. 새 판을 만드는 일은 자동이 아닙니다.

## 오류를 알리는 곳

- 새 답을 받지 못해 지난 답으로 만든 판일 때
- 브라우저가 기록을 저장하지 못할 때
- 게임을 불러오지 못했을 때와 자바스크립트가 꺼져 있을 때
- 없는 주소를 열었을 때(`404.html`)

## 처음 만든 판

3번 판은 이 과정을 만들기 전에 이름을 직접 골라 만든 판입니다. 답이 하나인지는 AI 답 기준으로만 확인했습니다. 1~4번 판은 5번 순서의 ‘세 번 다 푼 판’ 기준을 두기 전에 골랐습니다.

## 직접 돌리기

Python 3.12 이상과 로그인된 Claude Code CLI가 필요합니다. 파이썬 패키지는 쓰지 않습니다.

```bash
echo "GENRANK_API_KEY=내_키" > .env
mkdir -p pipeline/data pipeline/out && cd pipeline
python3 more.py all && python3 sift_all.py && python3 label.py
python3 make.py 1 && python3 pick.py && python3 build_puzzle.py
```

`sift_all.py`는 55초에서 멈추므로 "남음 0"이 나올 때까지 다시 돌립니다. API 키와 GenRank에서 받은 원본 답은 저장소에 올리지 않습니다.

## 사용한 도구

- 데이터 출처: GenRank.com
- 코드, 화면, 글: Claude Code로 작성
- 이름 거르기와 판 검사: Claude Haiku 5.5, Claude Sonnet 5.6
- 글꼴: Bagel Fat One, Gothic A1 (Google Fonts)
- 네 개씩 묶는 규칙은 널리 알려진 낱말 묶기 퍼즐 형식입니다

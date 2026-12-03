# 출근길 브리핑 & AI 슬랙 봇 (`my_bot`)

Slack Socket Mode 기반의 **출근길 브리핑 및 AI 질문 응답 봇**입니다.  
실시간 미국 주가·ETF 조회(`/stock`), 날씨·주가·환율·국제유가·운세를 묶은 출근길 브리핑(`/briefing`), 그리고 `@봇` 멘션을 통한 AI Tool Calling 자유 질문 응답을 지원합니다.

---

## 주요 기능

| 트리거 | 설명 | 담당 모듈 |
|---|---|---|
| `/stock [티커...]` | 최대 3개 미국 주식·ETF의 현재가·등락률 조회 (기본값 `QQQ`, `SPY`) | `bot.py` → `app/stock.py` |
| `/briefing [티커...]` | 오늘 날씨(기상청) + 주가(Finnhub) + 달러/원 환율·WTI 유가(`yfinance`) + 오늘의 운세 요약 | `bot.py` → `app/briefing.py` |
| `@봇 <질문>` | Gemini 기반 AI가 날씨·주가·환율·유가·운세 도구를 호출해 스레드로 답변 | `bot.py` → `app/agent.py` |
| 평일 아침 자동 브리핑 | GitHub Actions 스케줄(평일 07:00 KST)로 Slack Webhook 전송 | `send_briefing.py`, `.github/workflows/briefing.yml` |

---

## 프로젝트 구조

```text
my_bot/
├── bot.py                          # Slack Socket Mode 봇 진입점 (/stock, /briefing, @멘션)
├── send_briefing.py                # Slack Incoming Webhook 단발성 브리핑 발송 스크립트
├── requirements.txt                # 기본 파이썬 의존성 (requests, python-dotenv, yfinance 등)
├── app/
│   ├── config.py                   # .env 로드 및 로깅 설정
│   ├── stock.py                    # Finnhub 주가 조회 + yfinance 환율(KRW=X)·WTI 유가(CL=F) 조회
│   ├── weather.py                  # 기상청 단기예보 API 기반 오늘 날씨 요약
│   ├── fortune.py                  # 생일(별자리) + 날짜 시드 기반 오늘의 운세
│   ├── briefing.py                 # 날씨 · 주가 · 환율/원자재 · 운세 통합 브리핑 생성
│   └── agent.py                    # Gemini OpenAI 호환 API + Tool Calling 에이전트
└── .github/workflows/
    └── briefing.yml                # GitHub Actions 평일 아침 자동 브리핑 워크플로우
```

---

## 시작하기

### 1. 저장소 복제 및 가상환경 생성

```bash
git clone <YOUR_REPO_URL>
cd my_bot
python -m venv .venv
```

- **Windows (PowerShell)**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **macOS / Linux**
  ```bash
  source .venv/bin/activate
  ```

### 2. 패키지 설치

```bash
pip install -r requirements.txt
pip install slack-bolt
```

> `bot.py`를 실행하려면 `slack-bolt`(및 함께 설치되는 `slack-sdk`)가 필요합니다.

### 3. 환경 변수 설정 (`.env`)

프로젝트 루트에 `.env` 파일을 만들고 사용하는 기능에 맞게 키를 입력합니다.

```env
# Slack Socket Mode (bot.py 실행 시 필수)
SLACK_BOT_TOKEN=xoxb-...
SLACK_APP_TOKEN=xapp-...
SLACK_STOCK_COMMAND=/stock
SLACK_BRIEFING_COMMAND=/briefing

# 외부 API 키
FINNHUB_API_KEY=...
KMA_SERVICE_KEY=...
GEMINI_API_KEY=...

# 개인화 설정 (선택)
NX=60
NY=127
MY_BIRTHDAY=03-21
MY_SYMBOLS=QQQ,SPY

# LLM 설정 (선택)
LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
LLM_MODEL=gemini-3.5-flash-lite

# 자동 브리핑 Webhook (send_briefing.py / GitHub Actions용)
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
```

> Slack 앱 권한(Bot Token Scopes, Socket Mode, Slash Commands, `app_mention` 이벤트 구독) 설정은 `slack_app_setup.md`를 참고하세요.

### 4. 봇 실행

```bash
python bot.py
```

---

## 사용 예시

- `/stock` → 기본 종목(`QQQ`, `SPY`) 현재가 및 등락률 출력
- `/stock aapl nvda msft` → 최대 3개 종목 동시 조회
- `/briefing` → 오늘 날씨, 관심 종목 주가(`QQQ`, `SPY`), 달러/원 환율, WTI 유가, 오늘의 운세 출력
- `/briefing NVDA` → 지정한 종목을 포함한 브리핑 출력
- `@봇 오늘 우산 챙겨야 해?` → AI가 `get_weather` 도구를 호출해 스레드로 답변
- `@봇 오늘 달러 환율이랑 유가 어때?` → AI가 `get_market_quote` 도구를 호출해 스레드로 답변

---

## 개별 모듈 테스트 및 점검

```bash
# 모듈 단독 실행
python -m app.stock
python -m app.weather
python -m app.fortune
python -m app.briefing
python send_briefing.py --dry-run

# 단계별 자동 점검
python check_01.py
python check_02.py
python check_03.py
python check_04.py
python check_05.py
```

---

## 업데이트 내역

### 2026-12-03 — 시장 지표(환율 · 국제유가) 보강 및 코드 정리
- **기본 관심 종목 변경**: `/stock` 및 아침 브리핑 기본 조회 종목을 `QQQ`, `SPY`로 변경 (`bot.py`, `app/briefing.py`, `.github/workflows/briefing.yml`)
- **달러/원 환율 · WTI 국제유가 추가 (`yfinance`)**:
  - `app/stock.py`에 `MARKET_DEFAULTS`(`KRW=X`, `CL=F`) 및 `get_market_quote()` 추가 (파이썬 yfinance 라이브러리 설치로 별도 API 키 불필요)
  - `app/briefing.py`에 `*💱 환율 · 원자재*` 섹션 및 예외 안전 헬퍼 `market_line()` 추가
- **AI 에이전트 도구 확장 (`app/agent.py`)**: `get_market_quote` 도구(`KRW=X`, `CL=F`)를 추가해 `@봇` 멘션으로 환율·유가 질문 응답 지원
- **워크플로우 정리**:
  - `requirements.txt` 및 `.github/workflows/briefing.yml`에 `yfinance` 의존성 반영

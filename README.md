# 02차시 · 슬랙 봇 설정

> 1차시에서 터미널에 출력한 주가를 Slack의 `/stock TSLA` 명령으로 받아 봅니다.

## 어디에 압축을 풀나요?

배포 ZIP에는 아래 두 차시 폴더가 있습니다. 이미 1차시를 진행했다면 압축 안의 `02차시_슬랙봇/` 폴더만 기존 `my_bot/`에 복사합니다. ZIP의 `my_bot/` 전체를 기존 폴더에 덮어쓰지 마세요.

```text
my_bot/
├── 01차시_API이해/             # 기존 1차시 자료
├── 02차시_슬랙봇/
│   ├── examples/              # 실행 예제 2개
│   ├── exercise/              # 시작 bot.py, 로컬 점검, 설치 목록
│   ├── solution/              # 정답 bot.py, 로컬 점검, 설치 목록
│   ├── README.md
│   └── slack_app_setup.md
├── .py12_venv/                # 1차시 가상환경: 내 PC에만 보관
├── .env                      # 기존 FINNHUB_API_KEY + Slack 항목
├── .gitignore
├── requirements.txt
├── app/                      # 기존 app/config.py, app/stock.py 재사용
├── bot.py                    # 이번에 exercise/에서 복사
└── check_02.py                # 이번에 exercise/에서 복사
```

이후 모든 명령은 VS Code에서 **`my_bot/` 루트**를 열고 실행합니다. 1차시를 완료하지 않았다면 `01차시_API이해/solution/app/`의 `__init__.py`, `config.py`, `stock.py`를 `my_bot/app/`에 복사합니다. 가상환경을 만든 적이 없다면 루트에서 `python -m venv .py12_venv`로 먼저 만듭니다. 실제 주가 실습에는 `.env`에 본인의 `FINNHUB_API_KEY`도 넣어야 합니다.

루트 `.gitignore`가 없다면 1차시 실습용 파일을 복사합니다. `.env`와 `.py12_venv/`가 제외되어 있는지 확인하고 누락된 항목은 추가합니다. 배포 ZIP에는 실제 `.env`와 가상환경이 없습니다.

## 실습 미션 ① Slack 앱 연결 준비

1. [Slack 앱 설정 5단계](slack_app_setup.md)에 따라 앱을 만듭니다. 공용 워크스페이스라면 `/stock_s01`처럼 강사가 정한 명령어를 등록합니다.
2. `my_bot/.env`의 `FINNHUB_API_KEY`는 남겨 두고 다음 항목만 추가합니다. 기존 `.env`가 없으면 `my_bot/`에 새로 만듭니다. 이 값은 자리표시자입니다.

   ```dotenv
   SLACK_BOT_TOKEN=xoxb-...
   SLACK_APP_TOKEN=xapp-...
   # 배정된 명령어가 있다면 아래 줄의 주석을 풀고 값을 맞춥니다.
   # SLACK_STOCK_COMMAND=/stock_s01
   ```

3. 1차시의 `.py12_venv`를 활성화하고 라이브러리를 설치합니다. 1차시에서 다른 이름을 썼다면 그 환경을 그대로 사용합니다.

   ```bash
   python -m pip install -r "02차시_슬랙봇/exercise/requirements.txt"
   python -m pip show slack-bolt
   ```

   Windows PowerShell에서 활성화가 되지 않으면 기존 인터프리터를 직접 지정할 수 있습니다.

   ```powershell
   .\.py12_venv\Scripts\python.exe -m pip install -r "02차시_슬랙봇/exercise/requirements.txt"
   .\.py12_venv\Scripts\python.exe check_02.py  # 미션 ②에서 복사한 뒤 실행
   ```

   기존 루트 `requirements.txt`에는 `slack-bolt>=1.27,<2` 한 줄을 추가합니다. 파일이 없다면 2차시 `exercise/requirements.txt`를 복사합니다.

## 실습 미션 ② `/stock` 구현과 점검

```bash
python "02차시_슬랙봇/examples/01_command_demo.py"
python "02차시_슬랙봇/examples/webhook_test.py"
```

두 예제는 토큰이나 실제 전송 없이 실행됩니다. 첫 번째는 `ack()`와 `respond()` 순서를, 두 번째는 웹훅에 보낼 JSON을 보여 줍니다.

1. `exercise/bot.py`와 `exercise/check_02.py`만 `my_bot/` 루트에 복사합니다. 기존 `bot.py`에 작성한 내용이 있다면 먼저 백업합니다.
2. `stock_command()`의 TODO 세 곳을 채웁니다. `ack()` → `parse_symbols(command.get("text"))` → `get_quote()`와 `format_quote()` → `respond()` 순서입니다.
3. `python check_02.py`를 실행해 필수 **5/5 통과**를 확인합니다. 로컬 점검에서는 Slack·Finnhub를 호출하지 않습니다. 막히면 `solution/bot.py`와 비교합니다.
4. 앱 설치가 끝났다면 `python bot.py`를 실행한 뒤 Slack에서 명령을 입력합니다. 배정받은 명령어가 있다면 `/stock` 대신 그 이름을 입력합니다.

| 입력 | 기대 결과 |
|---|---|
| `/stock TSLA` | TSLA 가격과 등락률 |
| `/stock aapl` | 입력을 대문자 AAPL로 정리하여 조회 |
| `/stock` | 기본값 TSLA 조회 |
| `/stock XXXX` | 조회 실패 안내 후에도 봇이 다음 명령에 답함 |

도전: `parse_symbols()`에서 `[:1]`을 `[:3]`으로 바꾸고 `/stock TSLA AAPL` 결과가 한 메시지 두 줄인지 확인합니다. 마쳤으면 `Ctrl+C`로 봇을 종료합니다.

## 막히면 먼저 볼 곳

| 증상 | 확인할 것 |
|---|---|
| `No module named 'app'` | 현재 위치가 `my_bot/`이고 그 안에 `app/`이 있는지 |
| `No module named 'slack_bolt'` | 설치에 쓴 Python과 실행에 쓴 Python이 같은지 |
| `invalid_auth` / `missing_scope` | 토큰 변수 이름·접두사·앱 설치 워크스페이스, 권한 변경 후 재설치 |
| 명령이 목록에 없거나 반응하지 않음 | 등록 이름과 `SLACK_STOCK_COMMAND`, 실행 터미널 및 Socket Mode |
| Slack 답장은 오지만 시세가 없음 | `python -m app.stock`으로 Finnhub 키와 연결을 별도 확인 |

웹훅 실전 시연은 선택입니다. 테스트 채널용 `SLACK_WEBHOOK_URL`을 `.env`에 지정한 경우만 `python "02차시_슬랙봇/examples/webhook_test.py" --send`를 실행합니다. 메시지 한 통이 실제로 전송되며, 이 방식은 4차시 GitHub Actions 자동 발송에 다시 사용합니다.

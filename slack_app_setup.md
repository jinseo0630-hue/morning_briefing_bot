# Slack 앱 설정 5단계

공개 서버 없이 내 PC에서 `/stock` 명령을 처리합니다. 이 실습에 유료 Workflow Builder나 외부 서버는 필요하지 않으며, 워크스페이스 정책에 따라 앱 설치 승인이 필요할 수 있습니다.

| 단계 | 메뉴와 확인할 내용 |
|---|---|
| 1. 앱 만들기 | [Slack 앱 관리](https://api.slack.com/apps) → **Create New App** → **From scratch** → 수업용 워크스페이스와 내 앱 이름 선택 |
| 2. 권한 확인 | **OAuth & Permissions** → **Bot Token Scopes**에서 `commands`와 `chat:write`를 확인합니다. `commands`는 명령어용입니다. `chat:write`는 봇 명의로 채널에 메시지를 보내는 권한이며, 오늘 `respond()`가 사용하는 응답 URL과 별개입니다. |
| 3. Socket Mode 켜기 | **Socket Mode** → **Enable Socket Mode**. 필요한 경우 **Basic Information** → **App-Level Tokens**로 가서 `connections:write` 권한으로 토큰 발급. `xapp-` 값을 `SLACK_APP_TOKEN`에 저장합니다. |
| 4. 명령어 등록 | **Slash Commands** → **Create New Command** → `/stock` 또는 배정 명령어 → 설명 `주가 조회`, Usage Hint `TSLA`. Socket Mode에서는 공개 Request URL을 설정하지 않습니다. |
| 5. 앱 설치 | **Install App** 또는 **OAuth & Permissions** → **Install to Workspace**. `Bot User OAuth Token`의 `xoxb-` 값을 `SLACK_BOT_TOKEN`에 저장합니다. |

명령어 이름이 기본값과 다르면 `my_bot/.env`에 `SLACK_STOCK_COMMAND`를 추가해 등록 이름과 일치시킵니다. 이미 설치한 앱의 권한을 변경했고 **Reinstall to Workspace**가 표시되면 다시 설치합니다.

토큰과 웹훅 URL은 `my_bot/.env`에만 저장합니다. Zoom 채팅·공유 화면·GitHub에 올리지 않고, 노출된 경우 해당 토큰 또는 URL을 폐기하고 새로 발급합니다. 앱 설치가 막혔다면 로컬 점검 `python check_02.py`까지 먼저 진행합니다.

## 선택: 웹훅 발송

**Incoming Webhooks** 켜기 → **Add New Webhook to Workspace** → 허용된 테스트 채널 선택. 발급한 웹훅 URL은 `my_bot/.env`에서 `SLACK_WEBHOOK_URL`로 저장합니다. 명령 처리에는 이 URL이 필요하지 않습니다.

공식 문서: [Slack Bolt Socket Mode](https://docs.slack.dev/tools/bolt-python/concepts/socket-mode/) · [Slack 슬래시 명령](https://docs.slack.dev/interactivity/implementing-slash-commands.md) · [Slack Incoming Webhooks](https://docs.slack.dev/messaging/sending-messages-using-incoming-webhooks/)

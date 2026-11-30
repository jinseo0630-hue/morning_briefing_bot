"""2회차 실습: /stock TSLA → 주가 답장. TODO 3곳을 채우세요."""
import sys

from app.config import get_env
from app.stock import format_quote, get_quote


def parse_symbols(text: str | None) -> list[str]:
    """입력이 비거나 공백뿐이면 TSLA, 아니면 첫 단어를 대문자로."""
    words = (text or "").upper().split()
    return words[:1] or ["TSLA"]
    # 도전: 최댓값을 세 종목으로 바꾸고 두 종목 조회를 점검하세요.


def stock_command(ack, respond, command):
    # TODO(1): 첫 줄에서 ack()로 명령을 받았다고 알리세요.

    # TODO(2): command.get("text")를 parse_symbols에 전달하세요.
    symbols = []

    # TODO(3): 각 symbol을 get_quote → format_quote 순서로 처리하세요.
    # 메시지 목록을 "\n".join(...)으로 합친 뒤 respond(...)로 한 번 답장하세요.
    pass


def main() -> int:
    """직접 실행할 때만 Slack에 연결합니다. 로컬 점검은 이 함수를 호출하지 않습니다."""
    from slack_bolt import App
    from slack_bolt.adapter.socket_mode import SocketModeHandler
    from slack_sdk.errors import SlackApiError, SlackClientError

    try:
        bot_token = get_env("SLACK_BOT_TOKEN").strip()
        app_token = get_env("SLACK_APP_TOKEN").strip()
        command_name = get_env("SLACK_STOCK_COMMAND", "/stock").strip()
        if not bot_token.startswith("xoxb-") or not app_token.startswith("xapp-"):
            raise RuntimeError("두 Slack 토큰의 이름과 접두사(xoxb-, xapp-)를 확인하세요.")
        if not command_name.startswith("/") or len(command_name) < 2 or any(c.isspace() for c in command_name):
            raise RuntimeError("SLACK_STOCK_COMMAND에는 /stock처럼 공백 없는 명령어를 넣으세요.")
        app = App(token=bot_token)
        app.command(command_name)(stock_command)
        SocketModeHandler(app, app_token).start()
    except RuntimeError as exc:
        # 오류 문구만 출력하고 토큰 값은 출력하지 않습니다.
        print(exc, file=sys.stderr)
        return 1
    except SlackApiError as exc:
        print(f"Slack 연결 실패: {exc.response.get('error', 'unknown_error')}", file=sys.stderr)
        return 1
    except (SlackClientError, OSError):
        print("Slack 연결 실패: 인터넷 연결과 앱 설정을 확인하세요.", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\n봇을 종료합니다.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

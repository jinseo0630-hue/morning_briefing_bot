"""Slack이 넘겨주는 command, ack, respond를 터미널에서 흉내 냅니다."""


def echo_command(ack, respond, command):
    ack()
    text = (command.get("text") or "").strip()
    respond(f"받은 입력: {text or '(빈칸)'}")


def fake_ack():
    print("1. [ack] 명령을 받았어요")


def fake_respond(message):
    print(f"2. [respond] {message}")


if __name__ == "__main__":
    echo_command(fake_ack, fake_respond, {"text": "tsla"})

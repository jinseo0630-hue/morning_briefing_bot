"""기본은 전송 없이 JSON만 확인. --send는 수업용 채널에 실제 1회 발송."""
import argparse
import json
import os
from pathlib import Path
from urllib.parse import urlsplit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--send", action="store_true", help="테스트 채널에 실제로 발송")
    args = parser.parse_args()
    payload = {"text": "2회차 웹훅 테스트 완료"}
    if not args.send:
        print(json.dumps(payload, ensure_ascii=False))
        print("미리보기: Slack에 전송하지 않았습니다.")
        return 0

    import requests
    from dotenv import load_dotenv

    load_dotenv(Path.cwd() / ".env")
    url = os.getenv("SLACK_WEBHOOK_URL", "").strip()
    try:
        parts = urlsplit(url)
        if (parts.scheme != "https" or parts.netloc != "hooks.slack.com"
                or not parts.path.startswith("/services/")):
            raise ValueError
    except ValueError:
        print("my_bot/.env의 SLACK_WEBHOOK_URL을 확인하세요.")
        return 1

    try:
        response = requests.post(url, json=payload, timeout=10, allow_redirects=False)
    except requests.RequestException:
        print("전송 응답을 확인하지 못했어요. 다시 실행하기 전에 채널을 확인하세요.")
        return 1
    if response.status_code == 200 and response.text.strip() == "ok":
        print("200 ok: 테스트 채널을 확인하세요.")
        return 0
    print(f"Slack 응답: HTTP {response.status_code}. URL과 채널 설정을 확인하세요.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())

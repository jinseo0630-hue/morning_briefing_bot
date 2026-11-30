"""[3회차 실습] TODO(1)~(3) 을 채우세요.  점검: python check_03.py

[3회차] 생일로 별자리를 구하고, 날짜를 '씨앗(seed)'으로 오늘의 운세를 만듭니다.

같은 날 + 같은 별자리 → 항상 같은 운세 (여러 번 실행해도 그대로)
흐름:  get_fortune() → zodiac_sign() → daily_fortune() → format_fortune()
실행해 보기:  python -m app.fortune
"""
import logging
import random
from datetime import date, datetime, timedelta, timezone

from app.config import get_env

log = logging.getLogger(__name__)
KST = timezone(timedelta(hours=9))  # 서버(UTC)에서도 '한국 날짜' 기준으로 운세가 바뀌도록

# (끝나는 월, 끝나는 일, 별자리): 그 날짜까지가 해당 별자리
ZODIAC = [(1, 19, "염소자리"), (2, 18, "물병자리"), (3, 20, "물고기자리"),
          (4, 19, "양자리"), (5, 20, "황소자리"), (6, 21, "쌍둥이자리"),
          (7, 22, "게자리"), (8, 22, "사자자리"), (9, 22, "처녀자리"),
          (10, 22, "천칭자리"), (11, 21, "전갈자리"), (12, 21, "사수자리"),
          (12, 31, "염소자리")]

MESSAGES = ["작은 친절이 큰 기회로 돌아오는 날", "미뤄 둔 일을 끝내기 좋은 날",
            "새로운 사람과의 대화에서 힌트를 얻는 날", "계획보다 직감을 믿어도 좋은 날",
            "꼼꼼한 확인이 실수를 막아 주는 날", "가벼운 산책이 아이디어를 주는 날",
            "오래된 친구에게 연락하기 좋은 날", "배운 것을 바로 써먹으면 좋은 날",
            "하던 일을 계속 진행해야 합니다", "돌아올 선행을 베푸는 날"
            "문고리 잡고 있습니다", "그만 두세요", "좋은 일이 생깁니다",
            "밥을 충분히 드세요"
            # TODO(3): 나만의 운세 문구 5개를 추가하세요.  (선택 도전, 13개 이상이면 통과)
            ]
LUCKY = ["파랑", "노랑", "초록", "보라", "주황", "하양"]


def zodiac_sign(month: int, day: int) -> str:
    """생일(월, 일) → 별자리 이름"""
    # TODO(1): for m, d, name in ZODIAC: 로 돌면서
    #          (month, day) <= (m, d) 인 첫 번째 name 을 return   (튜플 비교: 월 → 일 순서)
    for m, d, name in ZODIAC:
        if (month, day) <= (m, d):
            return name
    return "?"


def daily_fortune(sign: str, today: date | None = None) -> dict:
    """같은 날 + 같은 별자리 → 같은 운세 dict"""
    today = today or datetime.now(KST).date()
    # TODO(2): 날짜와 별자리를 합친 문자열을 씨앗(seed)으로 쓰는 random.Random 만들기
    #   예시 코드) random.Random(f"{today.isoformat()}-{sign}")   → 같은 날 | 같은 별자리 = 같은 결과
    rng = random.Random(f"{today.isoformat()}-{sign}")  # ← 지금은 씨앗이 없어서 실행할 때마다 바뀜
    return {"sign": sign, "message": rng.choice(MESSAGES),
            "score": rng.randint(60, 100), "color": rng.choice(LUCKY)}


def get_fortune(today: date | None = None) -> dict:
    """.env 의 MY_BIRTHDAY(MM-DD)로 오늘의 운세. 4회차 브리핑에서 이 함수를 씁니다."""
    birthday = get_env("MY_BIRTHDAY", "03-21")
    try:
        month, day = (int(x) for x in birthday.split("-"))
    except ValueError:
        log.warning("MY_BIRTHDAY 는 MM-DD 형식으로 적어 주세요 (지금 값: %s)", birthday)
        month, day = 3, 21
    return daily_fortune(zodiac_sign(month, day), today)


def format_fortune(f: dict) -> str:
    """운세 dict 를 한 줄 메시지로.  예) 양자리 | 미뤄 둔 일을 끝내기 좋은 날 (운세 점수 87점, 행운의 색 초록)"""
    return f"{f['sign']} | {f['message']} (운세 점수 {f['score']}점, 행운의 색 {f['color']})"


if __name__ == "__main__":
    print(format_fortune(get_fortune()))

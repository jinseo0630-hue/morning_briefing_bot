import logging
import os
from datetime import date, datetime, timedelta, timezone

from app.fortune import format_fortune, get_fortune
from app.stock import MARKET_DEFAULTS, format_quote, get_market_quote, get_quote
from app.weather import format_weather, get_weather

log = logging.getLogger(__name__)
KST = timezone(timedelta(hours=9))  # GitHub Actions 서버는 UTC → 한국 날짜로 제목을 만들기
WEEKDAYS = "월화수목금토일"          # date.weekday(): 월요일 0 ~ 일요일 6


def briefing_title(today: date) -> str:
    """예) ☀️ 11월 30일(월) 출근길 브리핑"""
    return f"☀️ {today.month}월 {today.day}일({WEEKDAYS[today.weekday()]}) 출근길 브리핑"


def my_symbols() -> list[str]:
    """.env 의 MY_SYMBOLS(쉼표 구분, 예: QQQ,SPY) → ["QQQ", "SPY"]. 없으면 QQQ, SPY."""
    raw = os.getenv("MY_SYMBOLS") or "QQQ,SPY"
    return [s.strip().upper() for s in raw.split(",") if s.strip()] or ["QQQ", "SPY"]


def safe(make, fallback: str) -> str:
    """make() 가 예상 못 한 예외를 내도 브리핑 전체가 멈추지 않도록 함."""
    try:
        return make()
    except Exception:  # noqa: BLE001 - 한 섹션의 버그가 아침 메시지 전체를 막지 않도록
        log.exception("브리핑 섹션 실패")
        return fallback


def market_line(symbol: str, label: str) -> str:
    """환율·원자재 시세 한 줄을 만듭니다. 실패해도 브리핑이 멈추지 않습니다."""
    try:
        return format_quote(get_market_quote(symbol), f"{label} 정보를 가져오지 못했어요.")
    except Exception:  # noqa: BLE001
        log.exception("시장 지표 조회 실패: %s", label)
        return f"{label} 조회 실패"


def build_briefing(symbols: list[str] | None = None, today: date | None = None) -> str:
    """출근길 브리핑 메시지(여러 줄 문자열)를 만든다."""
    today = today or datetime.now(KST).date()
    symbols = symbols or my_symbols()
    stock_lines = [safe(lambda s=s: format_quote(get_quote(s)), f"{s} 조회 실패") for s in symbols]
    market_lines = [market_line(sym, label) for sym, (label, _) in MARKET_DEFAULTS.items()]
    lines = [
        briefing_title(today),
        "",
        "*🌦 날씨*",
        safe(lambda: format_weather(get_weather()), "날씨 정보를 가져오지 못했어요."),
        "",
        "*📈 주가*",
        *stock_lines,
        "",
        "*💱 환율 · 원자재*",
        *market_lines,
        "",
        "*🔮 오늘의 운세*",
        safe(lambda: format_fortune(get_fortune(today)), "운세를 만들지 못했어요."),
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    print(build_briefing())

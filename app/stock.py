import logging

import requests

import yfinance as yf

from app.config import get_env

log = logging.getLogger(__name__)
QUOTE_URL = "https://finnhub.io/api/v1/quote"


def get_quote(symbol: str = "QQQ") -> dict | None:
    """주가 정보를 dict 로 돌려줍니다. 어떤 이유로든 실패하면 None 을 돌려줍니다."""
    try:
        res = requests.get(
            QUOTE_URL,
            params={"symbol": symbol.upper()},                        # ?symbol=QQQ
            headers={"X-Finnhub-Token": get_env("FINNHUB_API_KEY")},  # 키는 헤더에
            timeout=5,                                                # 5초 넘으면 포기
        )
        # ① 상태 코드 확인
        if res.status_code == 401:
            log.error("API 키가 잘못되었습니다 (401)")
            return None
        if res.status_code == 429:
            log.warning("요청이 너무 많습니다 (429). 잠시 후 다시 시도하세요")
            return None
        res.raise_for_status()  # 그 밖의 4xx/5xx 는 여기서 예외로 바뀝니다
        # ② 본문(JSON) 확인
        data = res.json()
    except requests.exceptions.Timeout:
        log.error("응답 시간 초과")
        return None
    except requests.exceptions.RequestException as e:  # 인터넷 끊김, 5xx 등
        log.error("접속 실패: %s", e)
        return None
    except RuntimeError as e:  # .env 에 키가 없음
        log.error(e)
        return None

    # ③ 값 검증: 없는 종목이면 200 인데도 c(현재가)가 0 으로 옵니다
    if not data or data.get("c") in (None, 0):
        log.warning("%s 종목 데이터가 없습니다", symbol)
        return None
    return {"symbol": symbol.upper(), "price": data["c"],
            "change": data["d"], "percent": data["dp"]}


def format_quote(
    q: dict | None,
    fallback: str = "주가 정보를 가져오지 못했어요. 잠시 후 다시 시도해 주세요.",
) -> str:
    """시세 dict(주가·환율·원자재)를 단위($, 원)에 맞춰 한 줄 메시지로 바꿉니다."""
    if q is None:
        return fallback
    arrow = "▲" if q["change"] >= 0 else "▼"
    unit = q.get("unit", "$")
    price_str = f"{q['price']:,.2f}원" if unit == "원" else f"{unit}{q['price']:,.2f}"
    return f"{q['symbol']} {price_str} {arrow} {q['change']:+.2f} ({q['percent']:+.2f}%)"


MARKET_DEFAULTS = {
    "KRW=X": ("달러/원", "원"),
    "CL=F": ("WTI 유가", "$"),
}


def get_market_quote(
    symbol: str = "KRW=X",
    label: str | None = None,
    unit: str | None = None,
) -> dict | None:
    """yfinance 로 환율·원자재 시세를 조회합니다."""
    symbol = symbol.upper()
    default_label, default_unit = MARKET_DEFAULTS.get(symbol, (symbol, "$"))
    label = label or default_label
    unit = unit or default_unit

    try:
        closes = yf.Ticker(symbol).history(period="5d")["Close"].dropna()
        if closes.empty:
            log.warning("%s 시세 데이터가 없습니다", symbol)
            return None
        price = float(closes.iloc[-1])
        prev = float(closes.iloc[-2]) if len(closes) >= 2 else price
        change = price - prev
        percent = (change / prev * 100) if prev else 0.0
        return {
            "symbol": label,
            "price": price,
            "change": change,
            "percent": percent,
            "unit": unit,
        }
    except Exception as e:
        log.error("yfinance 조회 실패 (%s): %s", symbol, e)
        return None


if __name__ == "__main__":
    print(format_quote(get_quote("QQQ")))
    for sym, (name, _) in MARKET_DEFAULTS.items():
        print(format_quote(get_market_quote(sym), f"{name} 정보를 가져오지 못했어요."))
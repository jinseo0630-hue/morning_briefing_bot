import json
import logging
import sys
from datetime import datetime, timedelta, timezone

import requests

from app.config import get_env
from app.fortune import get_fortune
from app.stock import get_market_quote, get_quote
from app.weather import get_weather

log = logging.getLogger(__name__)
KST = timezone(timedelta(hours=9))
DEFAULT_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
DEFAULT_MODEL = "gemini-3.5-flash-lite"

# ── 도구 설명서: AI 는 이 설명(description)만 보고 어떤 함수를 부를지 고릅니다 ──
TOOLS = [
    {"type": "function", "function": {
        "name": "get_weather",
        "description": "사용자 동네의 오늘 날씨 요약. 최저/최고 기온(°C), 최대 강수확률(%), 강수 형태, 우산 필요 여부를 돌려준다.",
        "parameters": {"type": "object", "properties": {}},
    }},
    {"type": "function", "function": {
        "name": "get_quote",
        "description": "미국 주식·ETF의 현재가와 전일 대비 등락. 회사 이름이나 지수가 나오면 티커로 바꿔서 부른다 (테슬라 → TSLA, 나스닥 → QQQ, S&P500 → SPY).",
        "parameters": {
            "type": "object",
            "properties": {"symbol": {"type": "string", "description": "주식/ETF 티커, 예: QQQ, SPY, TSLA, AAPL"}},
            "required": ["symbol"],
        },
    }},
    {"type": "function", "function": {
        "name": "get_market_quote",
        "description": "달러-원 환율(KRW=X) 또는 WTI 국제유가(CL=F) 시세를 조회한다.",
        "parameters": {
            "type": "object",
            "properties": {
                "symbol": {
                    "type": "string",
                    "enum": ["KRW=X", "CL=F"],
                    "description": "조회할 지표 심볼 (KRW=X: 달러-원 환율, CL=F: WTI 국제유가)",
                }
            },
            "required": ["symbol"],
        },
    }},
    {"type": "function", "function": {
        "name": "get_fortune",
        "description": "사용자 별자리의 오늘의 운세 (문구, 점수, 행운의 색).",
        "parameters": {"type": "object", "properties": {}},
    }},
]

# 도구 이름 → 실제 파이썬 함수 (args 는 AI 가 정한 인자 dict)
TOOL_FUNCS = {
    "get_weather": lambda args: get_weather(),
    "get_quote": lambda args: get_quote(str(args.get("symbol", "QQQ")).upper()),
    "get_market_quote": lambda args: get_market_quote(str(args.get("symbol", "KRW=X")).upper()),
    "get_fortune": lambda args: get_fortune(),
}


def system_prompt() -> str:
    """AI 에게 주는 규칙. 오늘 날짜는 AI 가 모르므로 직접 알려 줍니다."""
    today = datetime.now(KST).strftime("%Y년 %m월 %d일")
    return ("너는 슬랙의 출근길 브리핑 봇이자, AI 비서야. 오늘은 " + today + "이야.\n"
            "날씨 + 주가 + 환율,유가 + 경제지표 + 운세 질문은 반드시 도구를 불러서 확인한 뒤 답해.\n"
            "그 외 질문은 도구를 부르지 말고 답해.\n"
            "도구 결과에 없는 숫자는 절대 지어내지 마. 도구가 실패하면 모른다고 말해.\n"
            "답은 한국어로 익살스럽고 장황하게 말하고, 도구를 사용한 경우 핵심 숫자를 포함해서 친절하게.")


def error_message(res) -> str:
    """오류 응답에서 사람이 읽을 메시지만 꺼냅니다. (Gemini 는 [ {...} ] 리스트로 보내기도 해요)"""
    try:
        data = res.json()
        data = data[0] if isinstance(data, list) and data else data
        return data.get("error", {}).get("message", "") or res.text[:200]
    except (ValueError, AttributeError):
        return res.text[:200]


def call_llm(messages: list[dict], tools: list[dict] | None = None) -> dict | None:
    """LLM 에 한 번 요청하고 AI 의 답 메시지(dict)를 돌려줍니다. 실패하면 None.

    1회차 요청 4요소 그대로:  ① 주소 …/chat/completions  ② 방법 POST
                               ③ 파라미터(본문) model + messages + tools  ④ 헤더 Authorization
    """
    try:
        url = get_env("LLM_BASE_URL", DEFAULT_BASE_URL).rstrip("/") + "/chat/completions"
        headers = {"Authorization": f"Bearer {get_env('GEMINI_API_KEY')}"}
        body = {"model": get_env("LLM_MODEL", DEFAULT_MODEL), "messages": messages}
        if tools:
            body["tools"] = tools
        res = requests.post(url, headers=headers, json=body, timeout=30)
        if res.status_code == 429:
            log.warning("AI 호출 한도 초과 (429): 1분쯤 쉬었다가 다시 시도하세요")
            return None
        if res.status_code >= 400:                     # 키가 틀리면 400 "Please pass a valid API key"
            log.error("AI 오류 (%s): %s", res.status_code, error_message(res))
            return None
        return res.json()["choices"][0]["message"]
    except (requests.RequestException, KeyError, IndexError, ValueError, RuntimeError) as e:
        log.error("AI 호출 실패: %s", e)
        return None


def run_tool(name: str, arguments: str | None) -> str:
    """AI 가 고른 도구를 실제로 실행하고, 결과를 JSON 문자열로 돌려줍니다."""
    func = TOOL_FUNCS.get(name)
    if func is None:
        return json.dumps({"error": f"없는 도구: {name}"}, ensure_ascii=False)
    try:
        args = json.loads(arguments or "{}")       # AI 가 보낸 인자는 JSON '문자열'
    except ValueError:
        args = {}
    try:
        result = func(args)
    except Exception:  # noqa: BLE001 - 도구 하나의 버그가 대화 전체를 멈추지 않게
        log.exception("도구 실행 실패: %s", name)
        result = None
    if result is None:
        return json.dumps({"error": "조회 실패"}, ensure_ascii=False)
    log.info("도구 실행: %s(%s)", name, args)
    return json.dumps(result, ensure_ascii=False)


def ask(question: str, max_steps: int = 3) -> str:
    """자유 질문 하나에 답합니다. 필요하면 도구를 여러 번 부를 수 있어요."""
    messages = [{"role": "system", "content": system_prompt()},
                {"role": "user", "content": question}]
    for _ in range(max_steps):                         # 무한 반복 방지
        msg = call_llm(messages, TOOLS)
        if msg is None:
            return "AI 응답을 받지 못했어요. 잠시 후 다시 물어봐 주세요."
        tool_calls = msg.get("tool_calls")
        if tool_calls is None:
            return (msg.get("content") or "").strip()
        
        messages.append(msg)

        for tc in tool_calls:
            messages.append({"role": "tool", "tool_call_id": tc["id"],
                             "content": run_tool(tc["function"]["name"], tc["function"].get("arguments"))})
    return "질문이 복잡해서 답을 끝내지 못했어요. 조금 더 짧게 물어봐 주세요."


if __name__ == "__main__":
    print(ask(" ".join(sys.argv[1:]) or "오늘 우산 필요해?"))

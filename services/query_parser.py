# 한국어 & 영어 질문 모두 처리
# 논문 검색에 맞는 영문 키워드 쿼리 3~5개 자동 생성
import os, json
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = """
Convert a user's Korean or English natural-language request
into 3~5 concise English academic search queries for AI paper search.
Return JSON only: {"queries": ["...", "..."]}
"""

def parse_query(natural_query: str):
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": natural_query}
            ],
            temperature=0.2
        )
        data = json.loads(resp.choices[0].message.content.strip())
        return data.get("queries", [natural_query])
    except Exception:
        return [natural_query]
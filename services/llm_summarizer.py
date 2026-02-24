import os, json
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = """
You are an expert research assistant.
Given a paper title and abstract, produce a STRICT JSON output in Korean with the schema:
{
  "summary_3lines_kr": ["...", "...", "..."],
  "translated_abstract_kr": "...",
  "contributions": ["..."],
  "methods": ["..."],
  "limitations": ["..."],
  "keywords": ["k1","k2","k3","k4","k5"],
  "tags": ["Explainable AI","Robotics","Multimodal","Trustworthy AI"]
}
Rules:
- Output JSON only.
- summary_3lines_kr MUST have exactly 3 items.
- All text must be in Korean.
- Do not hallucinate beyond the abstract.
"""

def summarize_and_translate(title, abstract):
    if not abstract or len(abstract.strip()) < 50:
        return {
            "summary_3lines_kr": ["초록 정보가 부족합니다.", "", ""],
            "translated_abstract_kr": "초록 정보가 부족합니다.",
            "contributions": [],
            "methods": [],
            "limitations": [],
            "keywords": [],
            "tags": []
        }

    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"제목: {title}\n초록: {abstract}"}
        ],
        temperature=0.1
    )

    content = resp.choices[0].message.content.strip()
    try:
        return json.loads(content)
    except Exception:
        return {
            "summary_3lines_kr": ["요약 생성 실패", "", ""],
            "translated_abstract_kr": content,
            "contributions": [],
            "methods": [],
            "limitations": [],
            "keywords": [],
            "tags": []
        }
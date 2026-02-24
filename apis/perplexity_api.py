import os, requests
from dotenv import load_dotenv
load_dotenv()

KEY = os.getenv("PERPLEXITY_API_KEY")

def research_with_perplexity(prompt):
    if not KEY:
        return None
    url = "https://api.perplexity.ai/chat/completions"
    headers = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}
    payload = {"model": "sonar", "messages": [{"role": "user", "content": prompt}], "temperature": 0.2}
    try:
        res = requests.post(url, headers=headers, json=payload, timeout=20)
        if res.status_code != 200:
            return None
        return res.json()["choices"][0]["message"]["content"]
    except Exception:
        return None
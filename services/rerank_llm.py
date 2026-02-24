import os
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def rerank(query, papers, topk=10):
    if not client: return papers[:topk]
    prompt = "Query: " + query + "\n\n" + "\n".join([f"{i}. {p['title']}" for i,p in enumerate(papers)])
    res = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role":"user","content":f"다음 논문 제목을 쿼리와의 관련도 순으로 정렬해서 상위 {topk} 인덱스를 리스트로 반환:\n{prompt}"}]
    )
    idxs = [int(x) for x in res.choices[0].message.content.split() if x.isdigit()]
    return [papers[i] for i in idxs if i < len(papers)]
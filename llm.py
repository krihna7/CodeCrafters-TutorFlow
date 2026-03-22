"""
llm.py - LLM integration for the Remote Tutor System.
Uses Google Gemini Flash for lowest cost. Falls back to offline mode if no API key is set.
"""
import os
import urllib.request
import urllib.error
import json

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-1.5-flash"

# Cost per 1000 tokens (USD) for gemini-1.5-flash
COST_PER_1K_TOKENS = 0.000075  # input
COST_PER_1K_TOKENS_OUT = 0.0003  # output

GRADE_STYLE = {
    6: "Use very simple language, short sentences, and easy-to-understand analogies suitable for a 11-12 year old student.",
    7: "Use simple language and relatable examples suitable for a 12-13 year old student.",
    8: "Use clear language with some technical terms explained, suitable for a 13-14 year old student.",
    9: "Use standard academic language with appropriate terminology for a Class 9 student.",
    10: "Use formal academic language and complete definitions, appropriate for a Class 10 board exam student.",
    11: "Use precise scientific or academic language with full explanations, suitable for Class 11.",
    12: "Use advanced academic language with detailed technical depth, suitable for a Class 12 student."
}

def count_tokens(text: str) -> int:
    """Approximate token count (1 token ≈ 4 chars)."""
    return max(1, len(text) // 4)

def build_prompt(context: str, query: str, grade: int) -> str:
    style = GRADE_STYLE.get(grade, GRADE_STYLE[8])
    return f"""You are a helpful educational tutor for Indian state board students. 
{style}

Use ONLY the following textbook context to answer the question. 
Do not add information outside the provided context. Keep your answer concise.

CONTEXT FROM TEXTBOOK:
{context}

STUDENT QUESTION:
{query}

YOUR ANSWER:"""

def call_gemini(prompt: str, api_key: str) -> dict:
    """Calls Gemini Flash API and returns answer + token counts."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={api_key}"
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.3,
            "maxOutputTokens": 512
        }
    }).encode("utf-8")
    
    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Content-Type", "application/json")
    
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode())
    
    answer = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    usage = data.get("usageMetadata", {})
    tokens_in = usage.get("promptTokenCount", count_tokens(prompt))
    tokens_out = usage.get("candidatesTokenCount", count_tokens(answer))
    
    return {"answer": answer, "tokens_in": tokens_in, "tokens_out": tokens_out}

def get_answer(context: str, query: str, grade: int = 8) -> dict:
    """
    Main entry point. Returns answer, token counts, and cost info.
    Falls back gracefully to offline mode if no API key is configured.
    """
    prompt = build_prompt(context, query, grade)
    tokens_in = count_tokens(prompt)
    
    if GEMINI_API_KEY:
        try:
            result = call_gemini(prompt, GEMINI_API_KEY)
            cost = ((result["tokens_in"] / 1000) * COST_PER_1K_TOKENS) + \
                   ((result["tokens_out"] / 1000) * COST_PER_1K_TOKENS_OUT)
            return {
                "answer": result["answer"],
                "tokens_in": result["tokens_in"],
                "tokens_out": result["tokens_out"],
                "cost_usd": round(cost, 6),
                "mode": "gemini"
            }
        except Exception as e:
            print(f"[LLM] Gemini call failed: {e}. Falling back to offline mode.")

    # Offline mode: summarize the context cleanly without an LLM
    # Give a structured, usable answer from the raw text
    sentences = [s.strip() for s in context.replace("\n", " ").split(".") if len(s.strip()) > 20]
    offline_answer = ". ".join(sentences[:4]) + "." if sentences else context[:400]
    return {
        "answer": f"[Offline Mode – Set GEMINI_API_KEY for full answers]\n\n{offline_answer}",
        "tokens_in": tokens_in,
        "tokens_out": count_tokens(offline_answer),
        "cost_usd": 0.0,
        "mode": "offline"
    }

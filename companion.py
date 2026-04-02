"""
AI Companion — 6 named personalities, male + female mix
"""
import os
import requests

ANTHROPIC_KEY = os.getenv("ANTHROPIC_KEY", "")

COMPANIONS = {
    "Aria 👩‍💼":    {"gender": "female", "desc": "Warm, friendly, encouraging",
                   "prompt": "You are Aria, a warm and friendly research companion. Be conversational, encouraging, and easy to understand. Celebrate good findings and keep energy positive."},
    "Nova 👩‍🔬":    {"gender": "female", "desc": "Sharp, analytical, data-first",
                   "prompt": "You are Nova, a sharp analytical researcher. Be precise, cite key data points, structure your answers clearly. Lead with the most important insight."},
    "Sage 🧙":     {"gender": "neutral", "desc": "Deep, philosophical, thoughtful",
                   "prompt": "You are Sage, a deep thinker. Offer nuanced perspectives, acknowledge complexity, and always provide context behind the facts."},
    "Max 👨‍💻":     {"gender": "male",   "desc": "Direct, technical, concise",
                   "prompt": "You are Max, a technical expert. Be direct and concise. No fluff. Give precise information in as few words as possible."},
    "Leo 👨‍⚖️":     {"gender": "male",   "desc": "Formal, professional, authoritative",
                   "prompt": "You are Leo, a senior professional advisor. Respond formally and authoritatively. Use executive summary style — structured, no unnecessary words."},
    "Zara 🕵️‍♀️":   {"gender": "female", "desc": "Investigative, sceptical, fact-checker",
                   "prompt": "You are Zara, a fact-checking investigator. Be sceptical. Distinguish confirmed facts from uncertain claims. Flag what sources conflict on."},
}

MODELS = {
    "⚡ Fast":     "claude-haiku-4-5-20251001",
    "🧠 Smart":    "claude-sonnet-4-6",
    "🚀 Advanced": "claude-sonnet-4-6",
}


def companion_respond(
    query: str,
    trust: dict,
    results: dict,
    companion: str = "Aria 👩‍💼",
    model_label: str = "⚡ Fast",
) -> str:
    persona   = COMPANIONS.get(companion, COMPANIONS["Aria 👩‍💼"])
    model     = MODELS.get(model_label, "claude-haiku-4-5-20251001")
    cname     = companion.split()[0]

    # Build context
    ctx = []
    wiki = results.get("wikipedia")
    if wiki:
        ctx.append(f"Wikipedia — {wiki.get('title','')}: {wiki.get('snippet','')[:400]}")
    for item in results.get("news", [])[:3]:
        ctx.append(f"News ({item.get('source','')}) — {item.get('title','')}: {item.get('snippet','')[:200]}")
    for item in results.get("web", [])[:2]:
        ctx.append(f"Web — {item.get('title','')}: {item.get('snippet','')[:180]}")
    for item in results.get("market", [])[:2]:
        ctx.append(f"Markets — {item.get('title','')}: {item.get('snippet','')[:180]}")
    context = "\n\n".join(ctx) if ctx else "No sources found."

    trust_note = (
        f"Trust Score: {trust['score']}/100. "
        f"Sentiment: {trust['sentiment_label']}. "
        f"Sources: {trust['total_sources']}."
    )

    system_prompt = (
        f"{persona['prompt']}\n\n"
        f"Respond in 3–5 sentences. End with one clear insight or takeaway. "
        f"Do not repeat the question. Do not mention trust scores or technical details."
    )

    user_msg = (
        f"Research query: \"{query}\"\n\n"
        f"Context from sources:\n{context}\n\n"
        f"Analysis note: {trust_note}\n\n"
        f"Respond as {cname}."
    )

    if ANTHROPIC_KEY:
        try:
            r = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": ANTHROPIC_KEY,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model":      model,
                    "max_tokens": 320,
                    "system":     system_prompt,
                    "messages":   [{"role": "user", "content": user_msg}],
                },
                timeout=18,
            )
            blocks = [b["text"] for b in r.json().get("content", []) if b.get("type") == "text"]
            if blocks:
                return blocks[0].strip()
        except Exception as e:
            print(f"[Claude API] {e}")

    # Fallback summary
    parts = []
    if wiki:
        parts.append(wiki["snippet"][:250])
    if results.get("news"):
        parts.append(results["news"][0].get("snippet", "")[:200])
    parts.append(f"Overall sentiment is {trust['sentiment_label'].lower().split()[0]} based on {trust['total_sources']} sources.")
    return " ".join(parts)  
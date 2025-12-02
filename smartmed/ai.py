import os
from collections import Counter, defaultdict
from typing import Dict, List, Tuple

from .csv_store import APPOINTMENTS_FILE, APPOINTMENTS_HEADERS, read_csv


def _fallback_summary(query: str) -> str:
    appts = read_csv(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS)
    per_day = Counter(a.get("date", "") for a in appts if a.get("status", "") != "Cancelled")
    if not per_day:
        return "No appointment data available."
    busiest_day, count = max(per_day.items(), key=lambda x: x[1])
    return f"Busiest day: {busiest_day} with {count} appointments."


def analyze_appointments(query: str) -> str:
    api_key = os.environ.get("OPENAI_API_KEY")
    # Streamlit secrets support can be passed in by the caller if desired; we keep env-based here for simplicity
    if not api_key:
        return _fallback_summary(query)

    try:
        # OpenAI >= 1.11 client
        from openai import OpenAI  # type: ignore

        client = OpenAI(api_key=api_key)
        appts = read_csv(APPOINTMENTS_FILE, APPOINTMENTS_HEADERS)
        brief_facts: List[str] = []
        per_day = defaultdict(int)
        per_status = defaultdict(int)
        for a in appts:
            per_day[a.get("date", "")] += 1
            per_status[a.get("status", "")] += 1
        if per_day:
            top_day = max(per_day.items(), key=lambda x: x[1])
            brief_facts.append(f"Busiest day: {top_day[0]} ({top_day[1]} appts)")
        if per_status:
            brief_facts.append("Status counts: " + ", ".join(f"{k}:{v}" for k, v in per_status.items()))

        system = "You summarize appointment patterns clearly and concisely."
        user = (
            "Here are some aggregate facts: "
            + " | ".join(brief_facts)
            + f". User question: {query}. Provide a 2-4 sentence answer."
        )
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0.2,
            max_tokens=200,
        )
        return completion.choices[0].message.content or _fallback_summary(query)
    except Exception:
        return _fallback_summary(query)



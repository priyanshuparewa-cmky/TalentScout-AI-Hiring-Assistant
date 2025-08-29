from openai import OpenAI
import os
import csv
from typing import List
from dotenv import load_dotenv
import json

load_dotenv()
OPENAI_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_KEY) if OPENAI_KEY else None

def call_llm_generate(prompt: str, model: str = "gpt-4o-mini", max_tokens: int = 500, temperature: float = 0.2) -> str:
    """
    Calls OpenAI's Chat Completions API with the new SDK syntax.
    If OPENAI_API_KEY is not present, returns a fallback deterministic result.
    """
    if not client:
        # Fallback: offline mock response
        return _local_mock_questions(prompt)

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a helpful technical interviewer assistant."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=max_tokens,
            temperature=temperature
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        raise e

def _local_mock_questions(prompt: str) -> str:
    sample = {
        "technologies": {
            "Python": [
                {"question": "Explain list comprehension and give an example.",
                 "difficulty": "basic",
                 "expected_answer": "Explain the syntax [expr for item in iterable if cond], show example and benefits like concise code and slightly faster execution.",
                 "sample_followup": "How would you convert a nested loop to nested comprehensions?"}
            ],
            "Django": [
                {"question": "What is the purpose of Django ORM?",
                 "difficulty": "basic",
                 "expected_answer": "Discuss mapping models to database tables, QuerySets, migration system and advantages.",
                 "sample_followup": "How do you optimize a slow QuerySet?"}
            ]
        },
        "notes": "Mock response used because OPENAI_API_KEY not configured."
    }
    return json.dumps(sample, indent=2)

def save_candidate_record(candidate: dict, filename: str = "candidates_simulated.csv"):
    headers = ["name", "email", "phone", "years_experience", "desired_positions", "location", "tech_stack"]
    write_header = not os.path.exists(filename)
    try:
        with open(filename, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            if write_header:
                writer.writeheader()
            writer.writerow({k: candidate.get(k, "") for k in headers})
    except Exception as e:
        print("Error saving candidate record:", e)

def split_tech_stack(text: str) -> List[str]:
    if not text:
        return []
    parts = [p.strip() for p in text.replace("\n", ",").split(",") if p.strip()]
    seen, out = set(), []
    for p in parts:
        low = p.lower()
        if low not in seen:
            seen.add(low)
            out.append(p)
    return out

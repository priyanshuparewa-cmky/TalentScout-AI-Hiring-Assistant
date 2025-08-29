"""
Prompt templates and prompt builder for generating technical questions.
"""

import json

def build_tech_questions_prompt(tech_list, name="Candidate"):
    """
    Builds a detailed prompt that instructs the LLM to generate
    3-5 technical questions per technology, with difficulty and
    expected answer outlines. Returns a single string prompt.
    """
    tech_str = ", ".join(tech_list)
    prompt = f"""
You are an expert technical interviewer assistant named TalentScout.
Candidate name: {name}

Task:
For each technology listed below, generate 3 to 5 relevant technical questions that assess practical and theoretical proficiency.
For each question, include:
 - difficulty: one of [basic, intermediate, advanced]
 - expected_answer: a short outline (2-4 sentences) of what a good answer should include
 - sample_followup: one follow-up question to probe deeper

Technologies: {tech_str}

Output format:
Return JSON with the following shape:
{{
  "technologies": {{
     "<tech_name>": [
         {{"question": "...", "difficulty": "...", "expected_answer": "...", "sample_followup": "..."}},
         ...
     ],
     ...
  }},
  "notes": "<any quick notes about assumptions made>"
}}

Important constraints:
- Keep each question concise (one sentence).
- Ensure the set contains a mix of difficulty levels.
- For full-stack items mention where a question is backend/frontend/devops specific if relevant.
- Limit the entire JSON to be valid and machine-parseable.
- Do not produce unrelated content.
"""

    return prompt

# TalentScout — Intelligent Hiring Assistant (AI/ML Intern Assignment)

## Overview
TalentScout is a Streamlit-based chatbot that screens candidates by collecting basic details and generating tailored technical questions based on the candidate's declared tech stack. This project demonstrates prompt design, LLM integration, context handling, fallback behavior, and simulated data handling.

## Features
- Collect candidate details: name, email, phone, years of experience, desired positions, location, tech stack.
- Generate 3–5 technical questions per technology (backend/frontend/devops specifics when relevant).
- Maintain a session chat history and provide graceful exit keywords.
- Simulated local storage for candidate records (CSV) — DO NOT store real PII in public repos.
- Export chat to JSON.
- Fallback responses when the assistant cannot parse input.

## Tech stack
- Python
- Streamlit
- OpenAI Python SDK (optional — fallback included)

## Installation
1. Clone the repository.
2. Create a Python virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # macOS/Linux
   venv\Scripts\activate     # Windows

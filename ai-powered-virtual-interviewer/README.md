# AI-Powered Virtual Interviewer

An AI-assisted mock interview application built with Python, Streamlit, Gemini, FastAPI, and SQLite.

## Current MVP
- Choose a target role and interview type.
- Generate interview questions with Gemini.
- Submit written answers.
- Receive structured AI feedback, scores, strengths, and improvement suggestions.
- Save interview reports locally in SQLite.

Voice input/output and Google Cloud speech services are planned as the next development phase.

## Setup

1. Install Python 3.12.
2. Open this folder in VS Code.
3. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Copy `.env.example` to `.env` and add your Gemini API key.
6. Start the app:

   ```bash
   streamlit run frontend/app.py
   ```

## API key safety
Never commit `.env` or paste your API key into source code. `.env` is ignored by Git.

## Project structure

```text
ai-powered-virtual-interviewer/
├── backend/
│   ├── __init__.py
│   ├── database.py
│   ├── interview_service.py
│   └── main.py
├── frontend/
│   └── app.py
├── tests/
├── .env.example
├── .gitignore
└── requirements.txt
```

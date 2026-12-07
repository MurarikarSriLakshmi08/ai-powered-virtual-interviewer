
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

# Load environment variables from the main project folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def _get_client():
    """Create a fresh Gemini API client."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key or api_key == "your_gemini_api_key_here":
        raise RuntimeError(
            "Gemini API key is missing. Check your project's .env file."
        )

    return genai.Client(api_key=api_key)


def _model_name():
    return os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def _generate_json(prompt):
    """Send a prompt to Gemini and return parsed JSON."""
    client = _get_client()

    try:
        response = client.models.generate_content(
            model=_model_name(),
            contents=prompt
        )

        if not response.text:
            raise RuntimeError("Gemini returned an empty response.")

        raw = response.text.strip()

        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1]
            raw = raw.rsplit("```", 1)[0].strip()

        return json.loads(raw)

    finally:
        client.close()


def generate_questions(
    role: str,
    interview_type: str,
    count: int = 5
):
    """Generate interview questions for the selected role."""

    prompt = f"""
    Create {count} realistic interview questions for a fresher
    applying for the role of {role}.

    Interview type: {interview_type}

    Requirements:
    - Questions must be clear and relevant.
    - Use an appropriate difficulty level for a fresher.
    - Do not include answers.
    - Return only valid JSON in this format:

    {{
        "questions": [
            "Question 1",
            "Question 2"
        ]
    }}
    """

    result = _generate_json(prompt)
    questions = result.get("questions", [])

    if not isinstance(questions, list) or not questions:
        raise RuntimeError("Gemini did not generate valid questions.")

    return [str(question) for question in questions[:count]]


def evaluate_answers(
    role: str,
    interview_type: str,
    questions: list[str],
    answers: list[str]
):
    """Evaluate candidate answers and generate structured feedback."""

    if len(questions) != len(answers):
        raise ValueError("Questions and answers must have equal lengths.")

    qa_pairs = [
        {"question": question, "answer": answer}
        for question, answer in zip(questions, answers)
    ]

    prompt = f"""
    Act as a professional technical interviewer.

    Candidate role: {role}
    Interview type: {interview_type}

    Evaluate the candidate's answers fairly.
    Assess only the answers provided.

    Questions and answers:
    {json.dumps(qa_pairs, ensure_ascii=False)}

    Return only valid JSON in this exact structure:

    {{
        "overall_score": 7,
        "summary": "Overall assessment",
        "strengths": ["Strength 1"],
        "improvements": ["Improvement 1"],
        "answer_feedback": [
            {{
                "question": "Question text",
                "score": 7,
                "feedback": "Specific feedback",
                "sample_improvement": "Suggested better answer"
            }}
        ]
    }}

    Use scores from 0 to 10.
    Be supportive, specific and honest.
    """

    return _generate_json(prompt)

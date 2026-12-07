import json
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()


def _client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        raise RuntimeError(
            "Gemini API key is missing. Add GEMINI_API_KEY to your .env file."
        )
    return genai.Client(api_key=api_key)


def _model_name():
    return os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def generate_questions(role: str, interview_type: str, count: int = 5):
    prompt = f"""
Create {count} realistic interview questions for a candidate applying for:
Role: {role}
Interview type: {interview_type}

Return ONLY valid JSON in this exact format:
{{"questions": ["question 1", "question 2"]}}

Questions must be clear, varied, appropriate for a fresher, and must not include answers.
"""
    response = _client().models.generate_content(
        model=_model_name(),
        contents=prompt,
    )
    raw = response.text.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    data = json.loads(raw)
    questions = data.get("questions", [])
    if not isinstance(questions, list) or not questions:
        raise ValueError("The AI did not return a valid question list.")
    return [str(question) for question in questions[:count]]


def evaluate_answers(role: str, interview_type: str, questions: list[str], answers: list[str]):
    qa_pairs = [
        {"question": question, "answer": answer}
        for question, answer in zip(questions, answers)
    ]
    prompt = f"""
You are a fair, constructive mock-interview coach.
Evaluate this fresher candidate for the role: {role}.
Interview type: {interview_type}.
Assess only the answers provided. Do not assume facts not present.

Question and answer pairs:
{json.dumps(qa_pairs, ensure_ascii=False)}

Return ONLY valid JSON with this structure:
{{
  "overall_score": 0,
  "summary": "brief overall assessment",
  "strengths": ["strength 1"],
  "improvements": ["improvement 1"],
  "answer_feedback": [
    {{"question": "question text", "score": 0, "feedback": "specific feedback", "sample_improvement": "one way to improve"}}
  ]
}}
Use scores from 0 to 10. Be supportive, specific, and honest.
"""
    response = _client().models.generate_content(
        model=_model_name(),
        contents=prompt,
    )
    raw = response.text.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    return json.loads(raw)

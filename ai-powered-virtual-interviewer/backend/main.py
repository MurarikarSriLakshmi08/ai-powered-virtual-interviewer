from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from backend.interview_service import generate_questions, evaluate_answers

app = FastAPI(title="AI-Powered Virtual Interviewer API", version="0.1.0")


class QuestionRequest(BaseModel):
    role: str = Field(min_length=2, max_length=100)
    interview_type: str = "Technical"
    count: int = Field(default=5, ge=1, le=10)


class EvaluationRequest(BaseModel):
    role: str
    interview_type: str
    questions: list[str]
    answers: list[str]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/questions")
def questions(request: QuestionRequest):
    try:
        return {"questions": generate_questions(
            request.role, request.interview_type, request.count
        )}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@app.post("/evaluate")
def evaluate(request: EvaluationRequest):
    if len(request.questions) != len(request.answers):
        raise HTTPException(status_code=400, detail="Questions and answers must have equal lengths.")
    try:
        result = evaluate_answers(
            request.role, request.interview_type,
            request.questions, request.answers
        )
        return result
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))

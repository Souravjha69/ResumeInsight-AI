import io
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import joblib
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pypdf import PdfReader

from ats_score import (
    calculate_ats_score,
    calculate_jd_match_score,
    generate_improvements,
    generate_jd_improvements,
)

app = FastAPI(title="Resume Analyser API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
MODEL_PATH = os.path.join(ROOT_DIR, "models", "resume_classifier.pkl")
VECTORIZER_PATH = os.path.join(ROOT_DIR, "models", "tfidf_vectorizer.pkl")


def _extract_text(data: bytes, filename: str) -> str:
    if filename.lower().endswith(".pdf"):
        reader = PdfReader(io.BytesIO(data))
        return "\n".join(page.extract_text() or "" for page in reader.pages).strip()
    return data.decode("utf-8", errors="replace")


@app.post("/api/analyze")
async def analyze(
    resume: UploadFile = File(...),
    jd: str = Form(default=""),
):
    if not os.path.exists(MODEL_PATH) or not os.path.exists(VECTORIZER_PATH):
        raise HTTPException(
            status_code=500,
            detail="ML models not found. Run: python backend/train_classifier.py",
        )

    raw = await resume.read()
    resume_text = _extract_text(raw, resume.filename or "resume.pdf")
    if not resume_text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from the resume. Check the file format.")

    clf = joblib.load(MODEL_PATH)
    vec = joblib.load(VECTORIZER_PATH)
    category = str(clf.predict(vec.transform([resume_text]))[0])

    ats_score, ats_bk = calculate_ats_score(resume_text, category)
    ats_tips = generate_improvements(resume_text, category, ats_bk)

    jd_score = jd_bk = jd_tips = None
    if jd.strip():
        jd_score, jd_bk = calculate_jd_match_score(resume_text, jd)
        jd_tips = generate_jd_improvements(resume_text, jd, jd_bk)

    return {
        "category": category,
        "ats_score": ats_score,
        "ats_breakdown": ats_bk,
        "ats_tips": ats_tips,
        "jd_score": jd_score,
        "jd_breakdown": jd_bk,
        "jd_tips": jd_tips,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)

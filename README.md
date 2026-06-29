# RE-SCAN — ML-Powered Resume Analyser

> An AI-powered, full-stack resume analysis platform that scores your resume against ATS systems, matches it to job descriptions, and delivers actionable improvement suggestions — all running **100% locally** with zero data leaving your machine.

![Tech Stack](https://img.shields.io/badge/Stack-React%20%7C%20Python%20%7C%20FastAPI%20%7C%20ML-emerald)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![FastAPI](https://img.shields.io/badge/FastAPI-0.138-009688?logo=fastapi&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/TailwindCSS-4.x-38BDF8?logo=tailwindcss&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## What is RE-SCAN?

Most resume analysis tools send your private resume data to external servers. **RE-SCAN runs everything on your local machine** — the ML model, the ATS scoring engine, and the web UI. Upload your resume, optionally paste a job description, and get a detailed intelligence report in seconds.

### Key capabilities

- **ATS Score** — Evaluates your resume across 6 weighted dimensions and returns a score out of 100
- **JD Match Score** — Compares your resume against any job description using TF-IDF cosine similarity and skill extraction
- **Keyword Alignment** — Highlights keywords you have (green) and keywords you're missing (red) from your target role
- **Role Classification** — ML model trained on 25 job categories predicts your resume's domain
- **Improvement Tips** — Prioritised, actionable suggestions ranked by impact (critical → warning → info → success)
- **Privacy-first** — 100% local execution, no external API calls, no cloud uploads

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 19, TanStack Router, TailwindCSS 4, Shadcn/UI |
| **Backend** | Python, FastAPI, Uvicorn |
| **ML / NLP** | Scikit-learn (Logistic Regression + TF-IDF), Sentence Transformers |
| **PDF Parsing** | pypdf |
| **Dev Tooling** | Vite 8, TypeScript 5, concurrently, ESLint, Prettier |

---

## Architecture

```
Browser (React UI)
      │
      │  HTTP POST /api/analyze  (multipart: resume file + JD text)
      ▼
FastAPI Server  (localhost:8000)
      │
      ├── PDF/TXT text extraction  (pypdf)
      ├── Resume classification    (TF-IDF + Logistic Regression)
      ├── ATS scoring engine       (6-dimension rule-based scorer)
      └── JD match engine          (TF-IDF cosine similarity + skill extraction)
      │
      ▼
JSON response → React UI renders score, keyword chips, breakdown bars, tips
```

During development, Vite proxies all `/api/*` requests to the FastAPI server, so you only need one URL: `http://localhost:8080`.

---

## Getting Started

### Prerequisites

- **Node.js** 18+ and **npm** 9+
- **Python** 3.10+

### 1. Clone the repository

```bash
git clone https://github.com/your-username/ML-powered_resume_analyser.git
cd ML-powered_resume_analyser
```

### 2. Set up the Python environment

```bash
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

### 3. Train the ML model (one-time setup)

Download the training dataset from [Kaggle — UpdatedResumeDataSet](https://www.kaggle.com/datasets/gauravduttakiit/resume-dataset) and place it at `data/raw/UpdatedResumeDataSet.csv`, then:

```bash
# Convert CSV to text
python backend/convert_dataset.py \
  --csv data/raw/UpdatedResumeDataSet.csv \
  --outdir data/processed/converted

# Train the classifier
python backend/train_classifier.py
```

This generates `models/resume_classifier.pkl` and `models/tfidf_vectorizer.pkl`.

> Skip this step if pre-trained model files are already present in `models/`.

### 4. Install frontend dependencies

```bash
npm install
```

### 5. Start everything

```bash
npm run dev
```

This single command starts **both** the React UI and the Python API in parallel:

```
[UI]  VITE v8  ready  →  http://localhost:8080
[API] Uvicorn running →  http://localhost:8000
```

Open **http://localhost:8080** in your browser.

---

## Usage

1. Click the upload zone and select your resume (PDF or TXT)
2. Optionally paste a job description to unlock the **JD Match Score**
3. Hit **GENERATE SCORE**
4. View your ATS score, keyword alignment, breakdown bars, and improvement tips in the Intelligence Report

---

## Project Structure

```
ML-powered_resume_analyser/
│
├── backend/                    # Python source
│   ├── api.py                  # FastAPI server — /api/analyze endpoint
│   ├── ats_score.py            # ATS + JD scoring engines
│   ├── train_classifier.py     # Model training script
│   ├── classify.py             # Classification utilities
│   ├── preprocess.py           # Text preprocessing
│   ├── predict.py              # CLI prediction
│   ├── advice.py               # Advice generation
│   └── embeddings.py           # Sentence-transformer embeddings
│
├── src/                        # React frontend
│   ├── routes/
│   │   ├── index.tsx           # Main UI page (upload + results)
│   │   └── __root.tsx          # App shell, fonts, providers
│   ├── components/ui/          # Shadcn/UI component library
│   ├── styles.css              # TailwindCSS design tokens
│   └── router.tsx              # TanStack Router config
│
├── models/                     # Trained ML model artifacts
│   ├── resume_classifier.pkl
│   └── tfidf_vectorizer.pkl
│
├── data/                       # Raw and processed resume data
├── assets/                     # Charts and images
├── notebooks/                  # Exploratory data analysis
│
├── package.json                # npm scripts + JS dependencies
├── vite.config.ts              # Vite config with /api proxy
├── tsconfig.json
└── requirements.txt            # Python dependencies
```

---

## API Reference

### `POST /api/analyze`

Analyses a resume and returns scores, breakdowns, and improvement tips.

**Request** — `multipart/form-data`

| Field | Type | Required | Description |
|---|---|---|---|
| `resume` | File | Yes | Resume file (PDF or TXT) |
| `jd` | String | No | Job description text |

**Response** — `application/json`

```json
{
  "category": "Data Science",
  "ats_score": 76,
  "ats_breakdown": {
    "Contact Info":       { "score": 7,  "max": 10 },
    "Key Sections":       { "score": 16, "max": 20 },
    "Keyword Match":      { "score": 15, "max": 25, "found": [...], "missing": [...] },
    "Content Length":     { "score": 11, "max": 15 },
    "Action Verbs":       { "score": 10, "max": 15 },
    "Quantified Results": { "score": 8,  "max": 15 }
  },
  "ats_tips": [["warning", "LinkedIn URL missing — ..."], ...],
  "jd_score": 82,
  "jd_breakdown": {
    "Skills Match":        { "score": 32, "max": 40 },
    "Content Similarity":  { "score": 20, "max": 25 },
    "Experience Level":    { "score": 15, "max": 15 },
    "Education":           { "score": 10, "max": 10 },
    "Soft Skills":         { "score": 8,  "max": 10 }
  },
  "jd_tips": [["info", "Add soft skills from JD: ..."], ...]
}
```

---

## ATS Scoring Dimensions

| Dimension | Weight | What it checks |
|---|---|---|
| Contact Info | 10 pts | Email, phone, LinkedIn, GitHub |
| Key Sections | 20 pts | Experience, Education, Skills, Projects, Summary |
| Keyword Match | 25 pts | Role-specific keywords vs 25 supported categories |
| Content Length | 15 pts | Optimal word count (350–600 words) |
| Action Verbs | 15 pts | Strong verbs: Led, Built, Optimised, Deployed… |
| Quantified Results | 15 pts | Numbers: percentages, dollar amounts, multipliers |

---

## Supported Job Categories

The ML classifier recognises **25 job categories** including:

Data Science · Python Developer · Java Developer · Web Designing · DevOps Engineer · Testing · Automation Testing · Blockchain · Business Analyst · Civil Engineer · Database · ETL Developer · Electrical Engineering · Hadoop · Health and Fitness · Mechanical Engineer · Network Security Engineer · Operations Manager · PMO · SAP Developer · Sales · HR · Advocate · Arts · DotNet Developer

---

## Available Scripts

| Command | Description |
|---|---|
| `npm run dev` | Start UI + API together (main command) |
| `npm run dev:ui` | Start only the Vite UI |
| `npm run dev:api` | Start only the Python FastAPI server |
| `npm run build` | Production build of the React app |
| `npm run lint` | Run ESLint |
| `python backend/train_classifier.py` | Train / retrain the ML model |

---

## Roadmap

- [ ] Resume PDF visual scan overlay with highlighted sections
- [ ] Side-by-side resume editor with live score update
- [ ] Export report as PDF
- [ ] Multi-resume batch analysis
- [ ] Support for DOCX format
- [ ] Additional ML models (SVM, XGBoost) with accuracy comparison

---

## License

MIT © 2026 Sourav Kumar Jha

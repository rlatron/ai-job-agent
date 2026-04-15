# AI Job Agent

Minimal FastAPI app for scoring job postings and generating tailored resumes with Gemini-first, Groq-fallback services.

## Run

1. Create a local `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_key_here
GROQ_API_KEY=your_groq_key_here
```

2. Install dependencies and run:

```powershell
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Endpoint

`POST /process-jobs`

Example request body:

```json
{
  "jobs": [
    {
      "title": "Python Backend Engineer",
      "company": "Example Inc",
      "description": "Looking for someone with Python, FastAPI, APIs, Docker, and automation experience.",
      "location": "Remote"
    }
  ]
}
```

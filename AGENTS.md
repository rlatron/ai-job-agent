# AI Job Application System

## Goal
Build a system that:
- collects job postings
- filters them using AI
- generates tailored resumes
- optionally applies automatically
- tracks all applications

## Architecture rules
- Use FastAPI
- Keep services modular (one responsibility per file)
- Never mix business logic with API routes
- All LLM prompts must live in utils/prompts.py

## Coding style
- Python 3.11+
- Use type hints everywhere
- Use async where appropriate
- Prefer simple, readable code over clever code

## AI behavior rules
- Never hallucinate user experience
- Only use data from base_cv.json
- Tailor by reordering and emphasizing, not inventing

## System constraints
- System must be stateless (for now)
- SQLite + SQLModel (or SQLAlchemy)
- Easy to extend later

## Output expectations
- Clean, production-like code
- Minimal comments, only where needed
- Ready to run with `uvicorn app.main:app`

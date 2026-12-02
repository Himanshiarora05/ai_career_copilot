# AI Career Copilot

Evidence-linked, privacy-preserving resume analysis with an LLM (Groq).

## Setup
```bash
python -m venv venv
venv\Scripts\activate        # Windows  (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env       # Linux/Mac: cp .env.example .env  -> then fill in the values
python app.py
```

## Tests
```bash
pytest
```

## Safeguards
- `privacy.py` redacts emails, phone numbers and links before text reaches the model or database
- `ai.verify_evidence` checks each evidence quote appears in the resume
- `ai.find_unsupported_skills` flags skills listed but never used
- `analyze_resume_range` reports median score and spread over repeated runs
- `honesty.find_unsupported` flags numbers/tools in rewrites that are not in the original resume

## Security notes
- All secrets come from `.env` (git-ignored). Never hardcode them.
- Set `COOKIE_SECURE=1` and `TRUST_PROXY=1` when deploying behind https.

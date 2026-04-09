# Stackular Resume Screener

Stackular Resume Screener is a Streamlit app for Round 1 hiring review. It screens multiple resumes against a job description with an LLM via OpenRouter, applies weighted scoring across consistent dimensions, and produces transparent candidate summaries with evidence-backed reasoning.

The app is designed for HR teams that want faster screening without giving up fairness or traceability. It supports PDF resume uploads, manual resume text entry, Excel export of the final shortlist, and configurable OpenRouter model and max-token settings including `openrouter/free`.

## Setup

```bash
pip install -r requirements.txt
# Add your OpenRouter key to .env
streamlit run app.py
```

## How to use it

1. Enter the role title, full job description, and must-have requirements in the sidebar.
2. Adjust the scoring weights to match the role priorities.
3. Upload one or more PDF resumes and optionally add manual resume text entries.
4. Run screening to evaluate all candidates together in one Claude request.
5. Review the ranked results, verdict rationale, strengths, concerns, and interview questions.
6. Download the Excel report for sharing or internal review.

## Fairness principles

- Blind screening: names, filenames, and demographic hints should not drive decisions.
- Evidence-only scoring: the model should only score based on skills and facts explicitly present in the resume.
- Consistent criteria: every candidate is evaluated against the same dimensions and weights.
- Transparent reasoning: concerns, gaps, and must-have misses are surfaced clearly.

## Blind screening note

Uploaded PDFs are labelled neutrally as `Candidate A`, `Candidate B`, and so on. Avoid using identifying names in manually entered candidate labels so the screening process stays as blind as possible.

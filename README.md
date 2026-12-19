# FinTech Resume Analyzer (ML class project, no LLM)

Pipeline: file -> text (+ PDF hyperlinks) -> sections / links / skills / evidence -> features -> models + rubric -> report.

| Step | File | Technique |
|---|---|---|
| Read PDF/DOCX/TXT; heading normalisation; link/phone/degree parsing; skill evidence (demonstrated / listed / learning); verb + metric audit | resume_parser.py | regex / rules |
| Skills, tracks, certs, project ideas, paths (placeholder packages!) | skills_db.py | knowledge base |
| Synthetic training resumes (replace with real) | make_data.py | - |
| Resume quality Weak/Average/Good | train.py | Logistic Regression, Decision Tree, Random Forest (supervised) |
| Track clusters from skills | train.py | K-Means (unsupervised) + cosine similarity |
| Package band | analyzer.py / train.py | Linear Regression blended with a rubric |
| Sub-scores, problems, fixes | analyzer.py | transparent rubric + RF feature importance |
| UI | app.py | Streamlit |

Tracks: FinTech Backend/API, Risk & Fraud Analytics (BCA / tech-heavy); Reconciliation/Finance Ops, RegTech/KYC/Risk Ops (BCom / finance-heavy).
Sub-scores: ATS Hygiene, Technical Depth, FinTech Relevance, Quantified Impact. Overall is capped at 65 when FinTech relevance < 35.

## Run (uv)
    uv venv
    uv pip install -r requirements.txt
    uv run python train.py
    uv run python analyzer.py sample_tech_cv.txt
    uv run streamlit run app.py

## Tests
    uv pip install pytest
    uv run pytest tests -q          # 70+ regression tests; builds the 6 synthetic PDF CVs itself
    uv run python tests/diag.py     # per-CV report (sections, projects, bullets, evidence, track, package)
    uv run python tests/trace.py my_cv.pdf   # how each extracted line was classified (debug section misses)

## Notes
- Projects are counted as entries (titles), not lines; the report lists which ones it found so you can verify.
- Overall grade = rubric. The ML model is shown only as a cross-check, with a note when they differ.

## Still to do
1. Real labelled resumes instead of synthetic ones (then set REAL_DATA = True in models_common.py).
2. Real Mumbai package data in skills_db.py (all LPA numbers are placeholders).
3. Verify certification names/providers before recommending them.

"""Knowledge base: FinTech tracks, skills, certifications, projects, career paths.

NOTE: package numbers (LPA) are PLACEHOLDER ASSUMPTIONS for Mumbai freshers.
Replace them with real data from your own research. Verify certification names before recommending.
"""

TECH_TRACKS = {"fintech_backend", "fintech_data_risk"}          # BCA / tech-heavy
FINANCE_TRACKS = {"fintech_finance_ops", "regtech_kyc_risk_ops"}  # BCom / finance-heavy

DOMAINS = {
    "fintech_backend": ["python", "java", "node.js", "fastapi", "flask", "django", "rest api", "webhooks",
                        "sql", "postgresql", "git", "docker", "json", "microservices", "linux", "bash"],
    "fintech_data_risk": ["sql", "window functions", "python", "pandas", "numpy", "power bi", "tableau",
                          "statistics", "fraud detection", "anomaly detection", "machine learning",
                          "risk analytics", "etl", "data pipelines", "scikit-learn", "isolation forest",
                          "logistic regression", "streamlit"],
    "fintech_finance_ops": ["reconciliation", "ledger", "excel", "financial modeling", "accounting", "tally",
                            "gst", "tds", "bookkeeping", "accounts payable", "accounts receivable",
                            "settlement", "payments", "upi", "mis reporting"],
    "regtech_kyc_risk_ops": ["kyc", "aml", "compliance", "audit", "due diligence", "verification",
                             "risk management", "regulatory reporting", "customer onboarding",
                             "sanctions screening", "record keeping", "fraud detection"],
}
ALL_SKILLS = sorted({s for v in DOMAINS.values() for s in v})

SKILL_ALIASES = {
    "verification": ["verification", "verify", "verified", "verifying"],
    "audit": ["audit", "audited", "auditing"],
    "compliance": ["compliance", "compliant"],
    "customer onboarding": ["customer onboarding", "client onboarding"],
    "risk management": ["risk management", "risk assessment"],
    "git": ["git", "gitlab"],
    "bash": ["bash", "shell scripting"],
    "node.js": ["node.js", "nodejs", "node js"],
    "rest api": ["rest api", "restful api", "rest apis", "restful apis"],
    "postgresql": ["postgresql", "postgres"],
    "power bi": ["power bi", "powerbi"],
    "mis reporting": ["mis reporting", "mis reports", "mis report"],
    "window functions": ["window function", "window functions"],
    "financial modeling": ["financial modeling", "financial modelling"],
    "kyc": ["kyc", "know your customer"],
    "aml": ["aml", "anti-money laundering", "anti money laundering"],
    "webhooks": ["webhook", "webhooks"],
    "fastapi": ["fastapi", "fast api"],
    "data pipelines": ["data pipeline", "data pipelines"],
    "reconciliation": ["reconciliation", "reconcile", "reconciled", "reconciling"],
    "excel": ["excel", "ms excel", "microsoft excel"],
    "sanctions screening": ["sanctions screening", "sanction screening", "name screening"],
    "record keeping": ["record keeping", "record-keeping", "records management"],
}

# skills a candidate should be able to PROVE for each track (used for gap analysis)
TRACK_CORE = {
    "fintech_backend": ["rest api", "webhooks", "sql", "postgresql", "git", "docker"],
    "fintech_data_risk": ["sql", "window functions", "pandas", "scikit-learn", "fraud detection", "power bi"],
    "fintech_finance_ops": ["reconciliation", "ledger", "excel", "financial modeling", "settlement", "payments"],
    "regtech_kyc_risk_ops": ["kyc", "aml", "compliance", "due diligence", "regulatory reporting", "risk management"],
}

GAP_HINTS = {
    "scikit-learn": "train and evaluate a fraud/risk model (PR-AUC, not just accuracy)",
    "linux": "comfortable Linux server/CLI work (a plus for backend and ops roles)",
    "bash": "shell scripts that automate repeatable tasks",
    "rest api": "design/consume REST endpoints (auth, pagination, error codes)",
    "webhooks": "payment webhooks: signature check, retries, idempotency",
    "sql": "joins + aggregations on transaction tables",
    "postgresql": "schemas, indexes, transactions (ACID) for money data",
    "git": "commit history on GitHub that shows real projects",
    "docker": "containerise one service so it runs anywhere",
    "window functions": "running balances, per-account transaction velocity, ranking",
    "python": "scripts for data cleaning and rule checks",
    "pandas": "merge/groupby on transaction files",
    "power bi": "one risk or collections dashboard",
    "fraud detection": "rule-based + simple anomaly checks on transactions",
    "reconciliation": "matching bank statement vs ledger, listing mismatches",
    "ledger": "double-entry ledger basics (debit/credit, trial balance)",
    "excel": "lookups, pivots, reconciliation sheets",
    "financial modeling": "cash-flow / variance model in Excel",
    "settlement": "how payments settle between gateway, bank and merchant",
    "payments": "payment flow: UPI, cards, gateway, refunds, chargebacks",
    "kyc": "KYC document checks and onboarding workflow",
    "aml": "AML red flags and transaction monitoring basics",
    "compliance": "RBI/SEBI-style compliance checklists and reporting",
    "due diligence": "customer / vendor due-diligence process",
    "regulatory reporting": "periodic regulatory reports and audit trails",
    "risk management": "risk registers, scoring and controls",
}

FINTECH_TERMS = ["chargeback", "payment", "upi", "settlement", "reconciliation", "ledger", "kyc", "aml", "compliance",
                 "fraud", "risk", "transaction", "banking", "lending", "wallet", "nbfc", "rbi", "npci",
                 "regulatory", "audit", "due diligence", "sanction", "onboarding", "fintech", "invoice"]

TRACK_INFO = {
    "fintech_backend": {
        "name": "FinTech Backend / API Developer",
        "fresher_lpa": (4.0, 7.0),
        "certs": ["AWS Cloud Practitioner", "A recognised SQL/PostgreSQL certificate (e.g. HackerRank SQL)"],
        "projects": ["Payment webhook receiver + idempotent ledger API (FastAPI + PostgreSQL, with retries and duplicate protection)",
                     "Double-entry ledger schema with SQL transaction-history and balance queries"],
        "path": [("Year 0-1", "Junior Backend Developer (payments / APIs)", "4 - 7 LPA"),
                 ("Year 3", "Backend Developer", "8 - 14 LPA"),
                 ("Year 5", "Senior Backend / Payments Engineer", "14 - 25 LPA")],
    },
    "fintech_data_risk": {
        "name": "Risk & Fraud Analytics / Data Analyst",
        "fresher_lpa": (3.5, 6.0),
        "certs": ["Google Data Analytics Certificate", "Microsoft PL-300 (Power BI)", "SQL certificate (e.g. HackerRank SQL)"],
        "projects": ["Transaction anomaly checker: rules + z-score on an open card-fraud dataset, with a mismatch/alert report",
                     "SQL window-function report: running balance and 7-day transaction velocity per account"],
        "path": [("Year 0-1", "Junior Data / Risk Analyst", "3.5 - 6 LPA"),
                 ("Year 3", "Risk / Fraud Analyst", "6 - 10 LPA"),
                 ("Year 5", "Senior Analyst / Risk Data Scientist", "10 - 18 LPA")],
    },
    "fintech_finance_ops": {
        "name": "Reconciliation / Finance Operations Associate",
        "fresher_lpa": (2.8, 4.5),
        "certs": ["Tally Prime certification", "Advanced Excel / financial modeling course", "Relevant NISM Series modules"],
        "projects": ["Bank-statement vs ledger reconciliation script/workbook that outputs a mismatch report",
                     "Excel model: monthly cash flow + variance analysis with a controls checklist"],
        "path": [("Year 0-1", "Reconciliation / Accounts Operations Associate", "2.8 - 4.5 LPA"),
                 ("Year 3", "Finance Operations Analyst", "4.5 - 8 LPA"),
                 ("Year 5", "Finance Operations / Settlement Manager", "8 - 14 LPA")],
    },
    "regtech_kyc_risk_ops": {
        "name": "RegTech / KYC / Risk Operations Associate",
        "fresher_lpa": (3.0, 5.0),
        "certs": ["A KYC/AML certification course (verify provider)", "Relevant NISM Series modules", "RBI/SEBI regulation basics course"],
        "projects": ["KYC document checklist + verification tracker (Excel/SQL) with an audit trail",
                     "Name-screening demo: fuzzy-match customer names against an open sanctions list"],
        "path": [("Year 0-1", "KYC / Compliance Operations Associate", "3 - 5 LPA"),
                 ("Year 3", "Risk / Compliance Analyst", "5 - 9 LPA"),
                 ("Year 5", "Risk & Compliance Manager", "9 - 16 LPA")],
    },
}
BASE_PACKAGE = {k: sum(v["fresher_lpa"]) / 2 - 1.0 for k, v in TRACK_INFO.items()}  # training-data base only

ACTION_VERBS = {
    "built", "developed", "designed", "created", "implemented", "managed", "led", "reduced", "increased",
    "improved", "automated", "analyzed", "analysed", "prepared", "reconciled", "processed", "streamlined",
    "launched", "optimized", "optimised", "delivered", "maintained", "filed", "audited", "resolved",
    "organized", "organised", "coordinated", "verified", "reviewed", "investigated", "screened", "documented",
    "validated", "monitored", "tracked", "identified", "flagged", "conducted", "wrote", "tested",
    "added", "parsed", "trained", "remediated", "authored", "handled", "assisted", "deployed", "configured",
    "migrated", "refactored", "engineered", "modeled", "modelled", "evaluated", "segmented", "scored",
    "compiled", "cleared", "escalated", "approved", "closed", "drafted", "updated", "executed", "performed",
    "collected", "cleaned", "extracted", "generated", "integrated", "installed", "scripted", "mapped",
    "matched", "detected", "calculated", "completed", "supported", "owned", "mentored", "presented",
    "researched", "standardized", "standardised", "tracked", "logged", "posted", "booked", "rectified",
}
WEAK_STARTS = ("responsible for", "worked on", "worked with", "involved in", "helped", "tasked with",
               "duties included", "participated in", "exposure to", "was responsible")
CLICHES = ["responsible for", "worked on", "hardworking", "team player", "hard working", "quick learner",
           "etc", "good communication skills", "detail oriented", "passionate"]
LEARNING_MARKERS = ("learning", "familiar", "currently", "exploring", "beginner", "basic", "in progress",
                    "studying", "upskilling")

# heading detection: a short line made only of these words, containing >=1 section stem
SECTION_STEMS = {
    "summary": ["summar", "profile", "objective", "about", "snapshot", "overview"],
    "education": ["educat", "academic", "qualificat"],
    "skills": ["skill", "technolog", "competenc"],
    "projects": ["project"],
    "experience": ["experience", "internship", "employment", "history"],
    "certifications": ["certif", "licen", "course", "achievement"],
}
CORE_SECTIONS = ("summary", "education", "skills", "projects", "experience", "certifications")   # scored
SECTION_STEMS.update({            # recognised so their lines don't pollute other sections, but not scored
    "languages": ["language"],
    "interests": ["interest", "hobb"],
    "other": ["declaration", "reference", "detail"],
})
HEADING_MODIFIERS = {"known", "me", "technical", "professional", "key", "core", "academic", "personal", "career", "work",
                     "relevant", "additional", "and", "of", "my", "other", "the"}

# bridge guidance when the second-best track differs from the chosen one
BRIDGE_STEPS = {
    "fintech_backend": [
        "Learn one payment flow end to end: UPI/card -> gateway -> bank -> settlement (read a gateway's public API docs).",
        "Build a small REST API (FastAPI or Flask + PostgreSQL) with accounts and transactions tables; store money as integer paise, never floats.",
        "Add a webhook endpoint with signature verification and idempotency keys, then push it to GitHub with a README and tests.",
    ],
    "fintech_data_risk": [
        "Learn SQL window functions (running balance, rank, lag) on a transactions table.",
        "Take an open card-fraud dataset and write rules + a z-score anomaly check in pandas.",
        "Publish a short notebook or Power BI page that explains the alerts.",
    ],
    "fintech_finance_ops": [
        "Learn double-entry basics and how bank statements match ledgers.",
        "Build a pandas or Excel reconciliation that outputs matched and unmatched entries.",
        "Document the controls you used (who checks what) as a one-page checklist.",
    ],
    "regtech_kyc_risk_ops": [
        "Learn the KYC document flow and common AML red flags (RBI/SEBI basics).",
        "Build a verification tracker (Excel or SQL) with an audit trail of who checked what and when.",
        "Rewrite your verification/audit experience bullets with volumes and error rates.",
    ],
}

SKILL_ALIASES.update({
    "aml": ["aml", "anti-money laundering", "anti money laundering", "money laundering"],
    "sanctions screening": ["sanctions screening", "sanction screening", "name screening", "pep screening",
                            "sanctions", "pep and sanctions"],
    "due diligence": ["due diligence", "due-diligence", "cdd", "edd"],
    "audit": ["audit", "audited", "auditing", "audit-ready", "audit ready", "audit trail", "maker-checker",
              "maker checker", "four-eyes"],
    "compliance": ["compliance", "compliant", "rbi norms", "rbi guidelines", "rbi kyc", "regulatory norms",
                   "regulatory guidelines"],
    "regulatory reporting": ["regulatory reporting", "regulatory returns", "regulatory filing"],
    "rest api": ["rest api", "restful api", "rest apis", "restful apis", "rest endpoints", "api endpoints",
                 "rest endpoint", "api endpoint"],
    "scikit-learn": ["scikit-learn", "scikit learn", "sklearn"],
    "fraud detection": ["fraud detection", "fraud analytics", "card-fraud", "card fraud", "fraud scoring"],
    "anomaly detection": ["anomaly detection", "anomaly checks", "anomaly scoring", "anomaly detector"],
    "payments": ["payments", "payment"],
})

# if the key is DEMONSTRATED, these are demonstrated too (a PostgreSQL project is SQL work, etc.)
IMPLIES = {
    "postgresql": ["sql"], "fastapi": ["rest api", "python"], "flask": ["rest api", "python"],
    "django": ["python"], "webhooks": ["rest api"], "pandas": ["python"], "numpy": ["python"],
    "streamlit": ["python"], "scikit-learn": ["python", "machine learning"],
    "isolation forest": ["machine learning", "anomaly detection"], "logistic regression": ["machine learning"],
    "sanctions screening": ["aml", "compliance", "due diligence"], "aml": ["compliance"],
}

# related terms that count as PARTIAL evidence for a core skill that is otherwise missing
PARTIAL_EVIDENCE = {
    "payments": ["upi", "settlement", "utr", "payout", "chargeback", "imps", "neft", "rtgs", "payment gateway"],
    "ledger": ["double-entry", "trial balance", "general ledger"],
    "settlement": ["payout", "utr", "t+1"],
}

REGTECH_SIGNAL = {"kyc", "aml", "compliance", "audit", "due diligence", "verification", "sanctions screening",
                  "regulatory reporting", "customer onboarding", "risk management", "record keeping"}
DATA_SIGNAL = {"scikit-learn", "pandas", "fraud detection", "anomaly detection", "machine learning",
               "isolation forest", "logistic regression", "streamlit", "window functions", "power bi",
               "tableau", "statistics"}

# Year 0-1 band in the path is DERIVED from fresher_lpa: one source of truth for both
for _t, _info in TRACK_INFO.items():
    _lo, _hi = _info["fresher_lpa"]
    _p = list(_info["path"][0])
    _p[2] = f"{_lo:g} - {_hi:g} LPA"
    _info["path"][0] = tuple(_p)

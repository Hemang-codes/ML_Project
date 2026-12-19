"""Generate SYNTHETIC labelled resumes (as text) so the pipeline can be trained.
Replace with real, hand-labelled resumes when available."""
import random

import numpy as np

from skills_db import ACTION_VERBS, BASE_PACKAGE, DOMAINS, TECH_TRACKS
from models_common import degree_fit

THINGS = {
    "fintech_backend": ["a payment webhook receiver with a REST API", "a ledger service on PostgreSQL", "SQL queries for transaction reports", "a FastAPI wallet service"],
    "fintech_data_risk": ["transaction anomaly checks with pandas", "SQL window functions reports on payments", "a fraud detection notebook with scikit-learn", "an Isolation Forest anomaly model", "Power BI dashboards for risk metrics"],
    "fintech_finance_ops": ["bank reconciliation statements", "GST and TDS filings", "settlement reports in Excel", "vendor ledger records in Tally"],
    "regtech_kyc_risk_ops": ["KYC document verification cases", "AML alert reviews", "audit checks on customer records", "compliance checklists for onboarding"],
}
QUANT = ["by 30%", "for 120+ clients", "within 2 days instead of 5", "covering 500 records", "saving 10 hours a week", "for 15 accounts"]
VERBS = sorted(ACTION_VERBS)
WEAK = ["Responsible for", "Worked on", "Involved in", "Helped with"]
COLLEGES = ["Mumbai University", "Mithibai College", "Narsee Monjee", "HR College", "KC College"]


def make_resume(rng, nprng):
    q = rng.random()                                   # latent quality 0..1
    domain = rng.choice(list(DOMAINS))
    pool = DOMAINS[domain]
    other = [s for d, v in DOMAINS.items() if d != domain for s in v if s not in pool]
    n_sk = int(np.clip(round(1 + q * 10 + nprng.normal(0, 1.5)), 0, 14))
    n_main = min(len(pool), int(n_sk * 0.8))
    skills = list(dict.fromkeys(rng.sample(pool, n_main) + rng.sample(other, min(len(other), n_sk - n_main))))
    n_proj = int(np.clip(round(q * 3 + nprng.normal(0, 0.8)), 0, 4))
    n_cert = int(np.clip(round(q * 3 + nprng.normal(0, 0.8)), 0, 4))
    n_exp = int(np.clip(round(q * 4 + nprng.normal(0, 1)), 0, 6))
    p_quant = np.clip(q + nprng.normal(0, 0.15), 0, 1)
    p_action = np.clip(q * 1.1 + nprng.normal(0, 0.15), 0, 1)
    years = round(max(0, nprng.normal(q * 3, 1)), 1) if rng.random() < 0.35 else 0.0
    tech = domain in TECH_TRACKS
    degree = ("BCA" if rng.random() < 0.75 else "BCom") if tech else ("BCom" if rng.random() < 0.75 else "BCA")
    fit = degree_fit("tech" if degree == "BCA" else "finance", domain)

    def bullet():
        thing = rng.choice(THINGS[domain])
        b = f"- {rng.choice(VERBS).capitalize() if rng.random() < p_action else rng.choice(WEAK)} {thing}"
        return b + (" " + rng.choice(QUANT) if rng.random() < p_quant else "")

    L = ["Rohan Sharma"]
    if rng.random() < 0.55 + 0.45 * q: L.append("rohan.sharma@gmail.com")
    if rng.random() < 0.55 + 0.45 * q: L.append(f"+91 {rng.choice('6789')}{rng.randint(1000, 9999)} {rng.randint(10000, 99999)}")
    if rng.random() < q: L.append("linkedin.com/in/rohansharma" if rng.random() < .85 else "linkedin.com/rohansharma")
    if tech and rng.random() < q * 0.9: L.append("github.com/rohan-s" if rng.random() < .8 else "rohan-s.github")
    if rng.random() < q:
        L += ["", rng.choice(["SUMMARY", "TECHNICAL SUMMARY", "PROFILE", "PROFESSIONAL SUMMARY"]),
              f"Final year student with {'hands-on' if q > .6 else 'basic'} knowledge in {domain.replace('_', ' ')}.",
              "Looking for an entry-level role in FinTech."]
    elif rng.random() < 0.5:
        L += ["", "OBJECTIVE", "Hardworking team player, quick learner, passionate, good communication skills etc."]
    L += ["", "EDUCATION", f"- {degree}, {rng.choice(COLLEGES)}, 2025"]
    if skills:
        L += ["", rng.choice(["SKILLS", "TECHNICAL SKILLS"]), ", ".join(skills)]
        if len(skills) > 3 and rng.random() < 0.3:
            L.append("Learning: " + ", ".join(skills[-2:]))
    if n_proj:
        L += ["", rng.choice(["PROJECTS", "TECHNICAL PROJECTS"])]
        for _ in range(n_proj):
            L.append(rng.choice(THINGS[domain]).title() + " | " + ", ".join(rng.sample(pool, min(3, len(pool)))))
            L += [bullet() for _ in range(rng.randint(1, 2))]
    if n_exp:
        L += ["", rng.choice(["EXPERIENCE", "PROFESSIONAL EXPERIENCE"])] + ([f"{years} years"] if years else []) + [bullet() for _ in range(n_exp)]
    if n_cert:
        L += ["", rng.choice(["CERTIFICATIONS", "CERTIFICATES"])] + [f"- Certification course {i + 1}" for i in range(n_cert)]
    if rng.random() > q:
        L += ["", "Responsible for many things. Worked on various tasks etc."] * rng.randint(0, 2)

    label = 0 if q < 0.35 else (1 if q < 0.68 else 2)
    pkg = BASE_PACKAGE[domain] + 2.2 * q + 0.35 * n_cert + 0.5 * years + 0.1 * n_sk + 0.5 * fit + nprng.normal(0, 0.3)
    return "\n".join(L), {"label": label, "domain": domain, "q": q, "years": years, "package": pkg, "fit": fit}


def generate(n=1500, seed=42):
    rng, nprng = random.Random(seed), np.random.default_rng(seed)
    return [make_resume(rng, nprng) for _ in range(n)]

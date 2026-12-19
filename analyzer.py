"""Steps 4-8: ML rating + rubric sub-scores, track choice, problems, FinTech guidance, package range."""
import re

import joblib
import numpy as np

from models_common import LABELS, REAL_DATA, degree_fit, fit_label, package_features
from resume_parser import FEATURE_NAMES, parse_resume, shorten, skill_vector
from skills_db import (DATA_SIGNAL, PARTIAL_EVIDENCE, REGTECH_SIGNAL, ALL_SKILLS, CORE_SECTIONS, DOMAINS, FINANCE_TRACKS, FINTECH_TERMS, GAP_HINTS, TECH_TRACKS,
                       TRACK_CORE, TRACK_INFO, BRIDGE_STEPS)

_M = joblib.load("models.joblib")
EVID_W = {"demonstrated": 1.0, "listed": 0.6, "learning": 0.3}      # for track matching
SCORE_W = {"demonstrated": 1.0, "listed": 0.5, "learning": 0.2}     # for technical depth


def evidence_stats(ev: dict, track: str) -> dict:
    """The ONE place that turns the evidence dict into counts. Used by feedback, gaps and package inputs."""
    demo_all = [s for s, e in ev.items() if e == "demonstrated"]
    return {"demo_total": len(demo_all),
            "demo_track": len([s for s in demo_all if s in DOMAINS[track]]),
            "unproven_track": [s for s, e in ev.items() if s in DOMAINS[track] and e != "demonstrated"]}


# ---------------- track choice (K-Means centroids + degree prior + explicit rules) ----------------
def choose_track(P):
    ev, wt = P["evidence"], P["work_text"]
    reasons, scores = [], {t: 0.0 for t in DOMAINS}
    if ev:
        v = np.array(skill_vector(set(ev), {s: EVID_W[e] for s, e in ev.items()}), dtype=float)
        C = _M["kmeans"].cluster_centers_
        cos = C @ v / (np.linalg.norm(C, axis=1) * np.linalg.norm(v) + 1e-9)
        for c, t in _M["cluster_to_domain"].items():
            scores[t] = float(cos[c])
    top_skill = max(scores, key=scores.get)
    if ev:
        reasons.append(f"Skill evidence is closest to the {TRACK_INFO[top_skill]['name']} cluster (similarity {scores[top_skill]:.2f}).")
    grp = P["degree_group"]
    if grp != "unknown":
        for t in (TECH_TRACKS if grp == "tech" else FINANCE_TRACKS):
            scores[t] += 0.12
        reasons.append(f"{P['degree']} degree favours {'tech-heavy' if grp == 'tech' else 'finance-heavy'} tracks.")
    demo = {s for s, e in ev.items() if e == "demonstrated"}
    reg = demo & REGTECH_SIGNAL
    if "compliance" in demo and len(reg) >= 3:
        scores["regtech_kyc_risk_ops"] += 0.3
        reasons.append(f"Demonstrated compliance work ({', '.join(sorted(reg)[:4])}) -> RegTech / KYC / Risk Ops signal.")
    ml = demo & DATA_SIGNAL
    if len(ml) >= 3:
        scores["fintech_data_risk"] += 0.35
        reasons.append(f"Demonstrated ML/data work ({', '.join(sorted(ml)[:4])}) -> Risk & Fraud Analytics signal.")
    ranked = sorted(scores, key=scores.get, reverse=True)
    win = ranked[0]
    if grp != "unknown" and degree_fit(grp, win) < 1.0:
        reasons = [r for r in reasons if "degree favours" not in r]
        reasons.append(f"{P['degree']} is a {'tech' if grp == 'tech' else 'finance'}-leaning degree, but your evidence points to "
                       f"{TRACK_INFO[win]['name']} (a {'finance' if grp == 'tech' else 'tech'}-leaning track). "
                       f"That is a valid cross-over; the package estimate counts the degree match as partial, not zero.")
    return win, ranked[1], scores, reasons


# ---------------- rubric sub-scores ----------------
def subscores(P, track):
    f, links, ev = P["features"], P["links"], P["evidence"]
    w = f["n_words"]
    ats = (15 * f["has_email"] + 15 * f["has_phone"]
           + (10 if links["linkedin"][0] == "ok" else 4 if links["linkedin"][0] == "partial" else 0)
           + 30 * min(1, f["n_sections"] / 6) + 10 * f["has_summary"]
           + (10 if 250 <= w <= 600 else 5 if 150 <= w <= 800 else 0) + max(0, 10 - 3 * f["n_cliches"]))
    weighted = sum(SCORE_W[e] for s, e in ev.items() if s in DOMAINS[track])
    extra = ((15 if links["github"][0] == "ok" else 7 if links["github"][0] == "partial" else 0) if track in TECH_TRACKS
             else 15 * min(1, f["n_certs"] / 2))
    tech = 60 * min(1, weighted / 7) + 25 * min(1, f["n_projects"] / 2) + extra
    text_low = " ".join(P["sections"].values()).lower()
    terms = sum(1 for t in FINTECH_TERMS if t in text_low)
    core = TRACK_CORE[track]
    cov = sum(1.0 if ev.get(s) == "demonstrated" else 0.5 if s in ev else 0 for s in core) / len(core)
    fin = 70 * min(1, terms / 6) + 30 * cov
    nb = max(f["n_bullets"], 1)
    impact = 0 if f["n_bullets"] == 0 else 60 * min(1, (P["quant_bullets"] / nb) / 0.5) + 40 * min(1, (f["n_action_bullets"] / nb) / 0.8)
    return {"ATS Hygiene": round(ats), "Technical Depth": round(tech), "FinTech Relevance": round(fin), "Action Verbs & Quantification": round(impact)}


# ---------------- problems / warnings ----------------
def build_feedback(P, track, subs):
    f, links, ev = P["features"], P["links"], P["evidence"]
    info = TRACK_INFO[track]
    imp = _M["importance"]
    probs, warns, notes = [], [], []

    def add(cat, sev, issue, fix, feat=None):
        probs.append({"category": cat, "severity": sev, "issue": issue, "fix": fix, "w": sev + imp.get(feat, 0)})

    # contact (kept separate from link parsing)
    if not f["has_email"]: add("Contact", 3, "No email address found.", "Add a professional email in the header.", "has_email")
    if not f["has_phone"]: add("Contact", 3, "No phone number found.", "Add a 10-digit mobile number (e.g. +91 98765 43210) in the header.", "has_phone")

    # links: missing vs malformed are different things
    partial = []
    for key, label in (("linkedin", "LinkedIn"), ("github", "GitHub")):
        status, val = links[key]
        if status == "partial":
            partial.append((label, val))
        elif status == "missing":
            if key == "linkedin":
                add("Links", 1, "No LinkedIn link found.", "Add your LinkedIn profile URL in the header.", "has_linkedin")
            elif track in TECH_TRACKS:
                add("Links", 2, f"No GitHub link, and your best-fit track ({info['name']}) is portfolio-driven.",
                    "Add GitHub with 2-3 pinned FinTech-style repos (see project ideas).", "has_github")
    if partial:       # ONE non-blocking note covering every partial link
        handles = [f"{l}: '{v}'" for l, v in partial if v != "label only"]
        labels = [l for l, v in partial if v == "label only"]
        msg = []
        if handles:
            msg.append(f"{', '.join(handles)} is a handle, not a full URL, so recruiters and most ATS parsers can't open it as a clickable link. "
                       "Write it out as https://github.com/<handle> (or https://linkedin.com/in/<handle>) in visible text.")
        if labels:
            msg.append(f"{' and '.join(labels)} shows a label but no readable address; if it is a hyperlink, the PDF may hide the URL from parsers, so add it as visible text too.")
        notes.append("Links (non-blocking): " + " ".join(msg))

    # structure
    found = [k for k in CORE_SECTIONS if P["sections"].get(k)]
    if f["n_sections"] <= 3 and f["n_words"] > 150:
        warns.append(f"Only {len(found)} sections detected ({', '.join(found) or 'none'}). If your CV has more, the PDF layout "
                     "(columns/tables/text boxes) may be confusing extraction. Try a single-column layout.")
    if not P["sections"].get("summary"):
        add("Structure", 2, "No summary section detected.", "Add a 2-3 line summary: degree, strongest skills, target FinTech role.", "has_summary")
    elif P["summary_lines"] < 2:
        add("Structure", 1, "Summary is only 1 line.", "Expand to 2-3 lines covering skills and the target role.", "has_summary")
    for sec, sev in (("skills", 2), ("education", 2), ("experience", 1), ("projects", 1)):
        if not P["sections"].get(sec) and not (sec == "experience" and P["sections"].get("projects")):
            add("Structure", sev, f"No '{sec}' section detected.", f"Use a standard heading on its own line, e.g. '{sec.title()}'.", "n_sections")
    if f["n_words"] < 150 or f["n_words"] > 800:
        add("Structure", 1, f"Resume length is off ({f['n_words']} words).", "Aim for 250-500 words, one page for freshers.", "n_words")

    # one combined check: action verbs + quantification (+ cliches)
    nb = f["n_bullets"]
    if nb:
        strong_r, quant_r = f["n_action_bullets"] / nb, P["quant_bullets"] / nb
        verbs_bad = f["n_weak_bullets"] > 0 or strong_r < 0.6
        quant_bad = quant_r < 0.3
        if verbs_bad or quant_bad or f["n_cliches"]:
            parts, fixes = [f"{f['n_action_bullets']}/{nb} experience & project bullets start with a strong action verb"
                            + (f" ({f['n_weak_bullets']} weak opener(s), e.g. '{P['weak_examples'][0][:50]}')" if f["n_weak_bullets"] else "")
                            + ("" if verbs_bad else " (good)"),
                            f"{P['quant_bullets']}/{nb} contain a number or measurable result"
                            + (" (grades such as '69%' in Education don't count)" if quant_bad and P["edu_has_numbers"] else "")
                            + ("" if quant_bad else " (good)")], []
            if f["n_cliches"]:
                parts.append(f"{f['n_cliches']} cliche phrase(s) like 'team player' or 'etc'")
                fixes.append("replace cliches with tools and outcomes")
            if f["n_weak_bullets"]: fixes.append("open with Built / Verified / Reconciled / Automated instead of 'Responsible for'")
            elif verbs_bad: fixes.append("lead every bullet with a verb in the same tense")
            if quant_bad: fixes.append("add scale or outcome, e.g. 'verified 40+ records/day', 'cut manual checks by 25%', 'processed 500 transactions'")
            add("Action Verbs & Quantification", 3 if quant_bad else 2, "; ".join(parts) + ".", "; ".join(fixes).capitalize() + ".", "n_quant")

    # content: FinTech specific
    if subs["FinTech Relevance"] < 35:
        add("FinTech fit", 3, "Very little FinTech signal (payments, ledgers, reconciliation, KYC, risk...).",
            f"Re-angle your projects/bullets towards {info['name']} work and name the domain terms explicitly.", None)
    if f["n_projects"] < 2:
        add("Content", 2, f"Only {f['n_projects']} project(s) detected.", "Add 1-2 FinTech projects (ideas below).", "n_projects")
    if f["n_certs"] < 1:
        add("Content", 2 if track in FINANCE_TRACKS else 1, "No certifications listed.", "Add 1-2 from the recommended list below.", "n_certs")
    track_listed_only = evidence_stats(ev, track)["unproven_track"]
    if len(track_listed_only) >= 3:
        add("Content", 2, f"{len(track_listed_only)} relevant skills are listed/learning but never shown in a project or job bullet "
            f"({', '.join(track_listed_only[:4])}).", "Mention each in a bullet with what you did, or drop it. Unproven keywords add little.", None)

    probs.sort(key=lambda p: -p["w"])
    if P["education_inferred"]:
        notes.append("Education heading not recognised; the Education section was inferred from your degree line. "
                     "Put EDUCATION on its own line so ATS parsers find it too.")
    if P["degree"] == "Unknown":
        warns.append("Degree (BCA/BCom/etc.) not detected, so the track choice relies on skills alone. Put your degree in the Education section.")
    return probs, warns, notes


def skill_gaps(P, track):
    ev, out = P["evidence"], []
    for s in TRACK_CORE[track]:
        e = ev.get(s)
        if e == "demonstrated":
            continue
        if e is None:
            hits = [t for t in PARTIAL_EVIDENCE.get(s, []) if re.search(r"(?<![a-z0-9])" + re.escape(t), P["text_low"])]
            status = f"partial: mentions {', '.join(hits[:3])}, but not the full flow" if hits else "missing"
        else:
            status = "learning only" if e == "learning" else "listed, not demonstrated"
        out.append({"skill": s, "status": status, "hint": GAP_HINTS.get(s, "")})
    return out[:6]


# ---------------- package range ----------------
def package_range(P, track, qscore, overall):
    """Position inside the track's Year 0-1 band (the SAME numbers shown in the career path):
    70% rubric overall score + 30% regression output. Never leaves the band. Ultra-minimal resumes
    (<100 words, or no projects/bullets/track skills) are pinned to the bottom of the band."""
    f = P["features"]
    fit = degree_fit(P["degree_group"], track)
    pred = float(_M["pkg"].predict([package_features(f, qscore, track, fit)])[0])
    lo, hi = TRACK_INFO[track]["fresher_lpa"]
    st = evidence_stats(P["evidence"], track)
    pos = 0.7 * overall / 100 + 0.3 * min(1.0, max(0.0, (pred - lo) / (hi - lo)))
    minimal = f["n_words"] < 100 or (f["n_projects"] == 0 and st["demo_track"] == 0 and f["n_bullets"] == 0)
    if minimal:
        pos = min(pos, 0.1)
    pts = (P["degree"] != "Unknown") + (len(P["evidence"]) >= 4) + (st["demo_track"] >= 3) + (f["n_sections"] >= 4)
    conf = "Low" if (minimal or pts <= 1) else "Medium" if (pts <= 3 or not REAL_DATA) else "High"
    width = max(0.4, 0.3 * (hi - lo)) * (1.2 if conf == "Low" else 1.0)
    centre = lo + pos * (hi - lo)
    low, high = max(lo, centre - width / 2), min(hi, centre + width / 2)
    if high - low < 0.3:                         # keep a visible band without leaving [lo, hi]
        low, high = (lo, lo + 0.3) if centre - lo < hi - centre else (hi - 0.3, hi)
    return {"low": round(low, 1), "high": round(high, 1), "confidence": conf, "band": (lo, hi), "minimal_resume": minimal,
            "inputs": {"degree": P["degree"], "city": "Mumbai (Tier-1, assumed)", "track": TRACK_INFO[track]["name"],
                       "demonstrated skills (track-matched / total)": f"{st['demo_track']} / {st['demo_total']}",
                       "certifications": f["n_certs"],
                       "projects": f"{f['n_projects']} ({'; '.join(shorten(t, 45) for t in P['project_titles'][:3]) or 'none'})",
                       "degree-track fit": fit_label(P["degree_group"], track), "overall resume score": overall},
            "note": f"Position inside the {lo:g}-{hi:g} LPA Year 0-1 band for this track: 70% rubric score, 30% regression trained on "
                    "SYNTHETIC data. A rough band, not a prediction." if not REAL_DATA else ""}


def ml_crosscheck(ml_label, rating, subs):
    lv_ml, lv_r = {"Weak": 0, "Average": 1, "Good": 2}[ml_label], {"Weak": 0, "Average": 1, "Strong": 2}[rating]
    if lv_ml == lv_r:
        return ""
    if lv_r < lv_ml:
        low = min(subs, key=subs.get)
        return (f"Why the grades differ: the ML model only sees surface features (length, counts of skills, bullets, verbs, numbers) "
                f"and was trained on synthetic data. The rubric also scores FinTech fit and track skills; here '{low}' is {subs[low]}/100, "
                "which the ML model cannot see. The rubric score is the one used for the overall grade.")
    return ("Why the grades differ: the ML model is stricter on structure and volume (length, number of bullets/skills) "
            "than the rubric. The rubric score is the one used for the overall grade.")


def bridge_note(P, alt):
    have = [s for s in P["evidence"] if s in DOMAINS[alt] and P["evidence"][s] == "demonstrated"]
    return {"track_name": TRACK_INFO[alt]["name"], "have": have, "steps": BRIDGE_STEPS[alt]}


def analyze(text: str) -> dict:
    P = parse_resume(text)
    f = P["features"]
    x = np.array([[f[n] for n in FEATURE_NAMES]], dtype=float)
    proba = _M["clf"].predict_proba(x)[0]
    qscore = float(proba @ np.array([0, 1, 2]))

    track, alt, tscores, reasons = choose_track(P)
    subs = subscores(P, track)
    overall = 0.25 * subs["ATS Hygiene"] + 0.25 * subs["Technical Depth"] + 0.30 * subs["FinTech Relevance"] + 0.20 * subs["Action Verbs & Quantification"]
    cap_note = ""
    if subs["FinTech Relevance"] < 35 and overall > 65:
        overall, cap_note = 65, "Capped at 65: low FinTech/payments/finance signal, even though the rest may be solid."
    overall = round(overall)
    probs, warns, notes = build_feedback(P, track, subs)
    info = TRACK_INFO[track]
    return {
        "overall": overall, "rating": "Strong" if overall >= 75 else "Average" if overall >= 55 else "Weak",
        "cap_note": cap_note, "subscores": subs,
        "ml": {"label": LABELS[int(np.argmax(proba))], "confidence": float(proba.max()),
               "note": ml_crosscheck(LABELS[int(np.argmax(proba))], "Strong" if overall >= 75 else "Average" if overall >= 55 else "Weak", subs)},
        "bridge": bridge_note(P, alt), "project_titles": P["project_titles"],
        "track": track, "track_name": info["name"], "alt_track_name": TRACK_INFO[alt]["name"],
        "track_reasons": reasons, "degree": P["degree"],
        "sections_found": [k for k in CORE_SECTIONS if P["sections"].get(k)], "other_sections": P["other_sections"],
        "evidence_stats": evidence_stats(P["evidence"], track), "links": P["links"], "problems": probs, "warnings": warns, "notes": notes, "evidence": P["evidence"],
        "gaps": skill_gaps(P, track), "projects": info["projects"][:2], "certs": info["certs"],
        "package": package_range(P, track, qscore, overall), "path": info["path"], "features": f,
    }


def report(r: dict) -> str:
    o = [f"OVERALL (rubric): {r['overall']}/100 ({r['rating']})"]
    if r["cap_note"]: o.append("  " + r["cap_note"])
    o.append(f"ML cross-check (surface features, synthetic-trained): {r['ml']['label']} ({r['ml']['confidence']:.0%})")
    if r["ml"]["note"]: o.append("  " + r["ml"]["note"])
    o += ["", "SUB-SCORES:"] + [f"  {k:<18} {v}/100" for k, v in r["subscores"].items()]
    o += ["", f"BEST-FIT TRACK: {r['track_name']}   (also consider: {r['alt_track_name']})"] + [f"  - {x}" for x in r["track_reasons"]]
    o += ["", "SECTIONS FOUND: " + ", ".join(r["sections_found"]) + (f"   (also seen, not scored: {', '.join(r['other_sections'])})" if r["other_sections"] else ""), "PROJECTS DETECTED: " + (" | ".join(r["project_titles"]) or "none")]
    if r["notes"]: o += [""] + [f"  NOTE: {n}" for n in r["notes"]]
    if r["warnings"]: o += ["", "WARNINGS (check these, may be extraction issues):"] + [f"  ! {w}" for w in r["warnings"]]
    o += ["", "WHAT'S WRONG -> HOW TO FIX:"]
    for i, p in enumerate(r["problems"], 1):
        o += [f"  {i}. [{p['category']}] {p['issue']}", f"       Fix: {p['fix']}"]
    if not r["problems"]: o.append("  Nothing major found.")
    o += ["", "SKILL EVIDENCE (* = matches your track): " + (", ".join(f"{s}{'*' if s in DOMAINS[r['track']] else ''} ({e})" for s, e in r["evidence"].items()) or "none")]
    o += ["", "SKILL GAPS FOR THIS TRACK:"] + [f"  - {g['skill']} [{g['status']}]: {g['hint']}" for g in r["gaps"]]
    o += ["", "BUILD THIS (1-2 projects):"] + [f"  - {p}" for p in r["projects"]]
    o += ["", "CERTIFICATIONS (verify current names): " + "; ".join(r["certs"])]
    b = r["bridge"]
    o += ["", f"SECOND OPTION - bridge into {b['track_name']}:"]
    if b["have"]: o.append("  You already show: " + ", ".join(b["have"]))
    o += [f"  {i}. {x}" for i, x in enumerate(b["steps"], 1)]
    p = r["package"]
    o += ["", f"FRESHER PACKAGE RANGE: {p['low']} - {p['high']} LPA   (confidence: {p['confidence']})",
          "  Inputs: " + ", ".join(f"{k}={v}" for k, v in p["inputs"].items())]
    if p["note"]: o.append("  " + p["note"])
    o += ["", "CAREER PATH:"] + [f"  {w}: {role}  ({pk})" for w, role, pk in r["path"]]
    return "\n".join(o)


if __name__ == "__main__":
    import sys
    print(report(analyze(open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else sys.stdin.read())))

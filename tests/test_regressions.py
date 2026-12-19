"""One regression group per logged bug (#1-#10) + guards for the v4 strengths."""
import re

import pytest

from analyzer import analyze, evidence_stats
from resume_parser import (classify_heading, classify_lines, learning_skills, normalize_text, parse_resume,
                           project_entries, skill_evidence, split_sections)
from skills_db import ACTION_VERBS, DOMAINS, TRACK_INFO

ALL = ["01_Riya_Sharma", "02_Arjun_Mehta", "03_Karan_Desai", "04_Neha_Kulkarni", "05_Devika_Nair", "06_Rohan_Verma"]


def status(r, skill):
    return next((g["status"] for g in r["gaps"] if g["skill"] == skill), "demonstrated-or-not-a-gap")


# ---------------- #1 PDF glyph / bullet artifacts ----------------
def test_raw_pdf_really_contains_cid_artifacts(cv):          # guards the fixture: the bug must be reproducible
    assert "(cid:127)" in cv("01_Riya_Sharma")[0]


@pytest.mark.parametrize("name", ALL)
def test_no_cid_leaks_into_any_parsed_field(cv, name):
    _, P, _ = cv(name)
    blob = " ".join(P["project_titles"]) + " ".join(P["sections"].values())
    assert "(cid:" not in blob


def test_normalize_unifies_bullet_glyphs_and_removes_cid():
    raw = "(cid:127) Built X\n· Built Y\n▪ Built Z\n◦ Built A\n● Built B\n- Built C\n* Built D\n– Built E\nStack (cid:127) Python"
    lines = normalize_text(raw).splitlines()
    assert lines[:7] == ["• Built " + c for c in "XYZABCD"][:7]
    assert lines[7] == "• Built E" and lines[8] == "Stack | Python"


def test_normalize_bare_bullet_joins_next_line_and_drops_rules():
    assert normalize_text("(cid:127)\nBuilt a thing\n__________\nNext") == "• Built a thing\n\nNext"


def test_normalize_collapses_letter_spaced_heading():
    assert normalize_text("E D U C A T I O N").strip() == "EDUCATION"


# ---------------- #2 project splitter ----------------
@pytest.mark.parametrize("name,n", [("01_Riya_Sharma", 1), ("02_Arjun_Mehta", 1), ("03_Karan_Desai", 2)])
def test_project_counts(cv, name, n):
    assert cv(name)[1]["features"]["n_projects"] == n


def test_project_titles_are_headers_not_bullets(cv):
    titles = cv("03_Karan_Desai")[1]["project_titles"]
    assert titles[0].startswith("Credit Card Fraud Detection Pipeline")
    assert titles[1].startswith("Chargeback Evidence Tracker")
    assert not any(t.startswith(("Trained", "Built", "Automated", "PR-AUC", "cron")) for t in titles)


def test_wrapped_and_bullet_lines_never_become_projects():
    sec = "Fraud Pipeline | Python\n• Trained a model on 280,000 rows and reached 0.82\nPR-AUC on a holdout set\n• Built a feature pipeline\nthat runs nightly"
    assert project_entries(sec) == ["Fraud Pipeline | Python"]


def test_bullets_without_any_title_are_one_project_not_n():
    assert len(project_entries("• Built a thing\n• Built another thing\n• Wrote docs")) == 1


# ---------------- #3 education + section detection ----------------
@pytest.mark.parametrize("name", ALL)
def test_education_detected_in_every_cv(cv, name):
    assert cv(name)[1]["sections"].get("education"), name
    assert "education" in cv(name)[2]["sections_found"]


@pytest.mark.parametrize("variant", [
    "EDUCATION B.Com, University of Mumbai | 2025",          # heading + content merged on one line
    "EDUCATION: BCA, University of Mumbai, 2025",
    "Education: BCA, University of Mumbai, 2025",
    "E D U C A T I O N\nBCA, University of Mumbai, 2025",
    "EDUCATION   \nBCA, University of Mumbai, 2025",
    "ACADEMICS\nBCA, University of Mumbai, 2025",
    "EDUCATION ______________\nBCA, University of Mumbai, 2025",
])
def test_education_heading_variants(variant):
    P = parse_resume("Name\nname@x.com\n\nSKILLS\nPython\n\n" + variant + "\n\nPROJECTS\nTool | Python\n• Built a thing")
    assert P["sections"].get("education") and "University of Mumbai" in P["sections"]["education"]
    assert not P["education_inferred"]


def test_annotation_url_block_cannot_hide_education():
    text = "Name\nname@x.com\nSUMMARY\nLine one.\nLine two.\nEDUCATION\nBCA, University of Mumbai, 2025\n" \
           "[[ANNOTATION-LINKS]]\nhttps://github.com/x\nmailto:name@x.com\n[[/ANNOTATION-LINKS]]"
    P = parse_resume(text)
    assert "University of Mumbai" in P["sections"]["education"] and P["links"]["github"][0] == "ok"


def test_education_inferred_from_degree_line_with_note_when_no_heading():
    text = "Name\nname@x.com\nBCA, University of Mumbai, 2025 | CGPA 8.0\nSKILLS\nPython, SQL"
    P = parse_resume(text)
    assert P["education_inferred"] and P["degree"] == "BCA"
    assert any("inferred" in n for n in analyze(text)["notes"])


def test_academic_projects_is_projects_and_coursework_is_not_certifications():
    assert classify_heading("ACADEMIC PROJECTS") == "projects"
    assert classify_heading("Relevant Coursework") is None
    assert classify_heading("Programming Languages") is None


def test_skills_sublabel_languages_does_not_open_a_language_section(cv):
    P = cv("03_Karan_Desai")[1]
    assert "Python" in P["sections"]["skills"] and "languages" not in P["sections"]


# ---------------- #4 action verbs ----------------
@pytest.mark.parametrize("name,strong,total", [("01_Riya_Sharma", 4, 4), ("02_Arjun_Mehta", 4, 4), ("03_Karan_Desai", 4, 4),
                                               ("05_Devika_Nair", 3, 3)])
def test_strong_verbs_detected(cv, name, strong, total):
    f = cv(name)[1]["features"]
    assert f["n_bullets"] == total and f["n_action_bullets"] >= 3 and f["n_action_bullets"] == strong


def test_verb_dictionary_has_the_reported_misses():
    needed = "reconciled prepared flagged built designed added parsed trained automated reviewed verified remediated authored handled assisted".split()
    assert [v for v in needed if v not in ACTION_VERBS] == []


def test_verb_detection_ignores_leading_marker_noise():
    P = parse_resume("EXPERIENCE\nIntern, Co | 2024\n(cid:127) Reconciled 10 ledgers\n• Added a check\n- Parsed 5 files")
    assert P["features"]["n_bullets"] == 3 and P["features"]["n_action_bullets"] == 3


# ---------------- #5 skill evidence ----------------
def test_devika_hands_on_kyc_aml_work_is_demonstrated(cv):
    ev = cv("05_Devika_Nair")[1]["evidence"]
    for s in ("aml", "audit", "compliance", "due diligence"):
        assert ev[s] == "demonstrated", (s, ev[s])


def test_karan_git_linux_not_marked_learning_but_docker_is(cv):
    ev = cv("03_Karan_Desai")[1]["evidence"]
    assert ev["git"] != "learning" and ev["linux"] == "demonstrated" and ev["docker"] == "learning"
    assert ev["compliance"] == "demonstrated"


def test_arjun_postgres_and_webhooks_prove_sql_and_rest_api(cv):
    ev = cv("02_Arjun_Mehta")[1]["evidence"]
    assert ev["sql"] == "demonstrated" and ev["rest api"] == "demonstrated"
    assert ev["git"] == "demonstrated" and ev["linux"] == "demonstrated" and ev["docker"] == "learning"


def test_learning_marker_is_scoped_not_line_wide():
    assert learning_skills("Tools: Git, Linux, Jupyter | Currently learning: Docker") == {"docker"}
    assert learning_skills("Tools: Git, Linux, Docker (basic)") == {"docker"}
    assert learning_skills("Familiar with Docker, SQL") == {"docker", "sql"}
    assert learning_skills("Python, SQL, Machine Learning, Git") == set()          # 'machine learning' is a skill


def test_single_source_of_truth_for_evidence_counts(cv):
    for name in ALL:
        _, P, r = cv(name)
        st = evidence_stats(P["evidence"], r["track"])
        assert r["evidence_stats"] == st
        assert r["package"]["inputs"]["demonstrated skills (track-matched / total)"] == f"{st['demo_track']} / {st['demo_total']}"
        unproven = next((p for p in r["problems"] if "never shown in a project" in p["issue"]), None)
        if unproven:                                                                 # feedback lists exactly the unproven set
            assert all(s in st["unproven_track"] for s in re.findall(r"\(([^)]*)\)", unproven["issue"])[0].split(", "))
        for g in r["gaps"]:                                                          # no gap for a demonstrated skill
            assert P["evidence"].get(g["skill"]) != "demonstrated"


# ---------------- #6 package band ----------------
def band(track):
    return TRACK_INFO[track]["fresher_lpa"]


@pytest.mark.parametrize("name", ALL)
def test_package_inside_year0_band_which_is_the_same_config(cv, name):
    r = cv(name)[2]
    lo, hi = band(r["track"])
    assert lo <= r["package"]["low"] < r["package"]["high"] <= hi
    assert r["path"][0][2] == f"{lo:g} - {hi:g} LPA"                                  # career path derives from same table


def test_minimal_resume_is_pinned_low_and_low_confidence(cv):
    rohan, riya, devika, arjun = (cv(n)[2] for n in ("06_Rohan_Verma", "01_Riya_Sharma", "05_Devika_Nair", "02_Arjun_Mehta"))
    assert rohan["overall"] < 20 and rohan["package"]["confidence"] == "Low" and rohan["package"]["minimal_resume"]
    lo, hi = band(rohan["track"])
    assert rohan["package"]["high"] <= lo + 0.2 * (hi - lo) + 0.3
    for other in (riya, devika, arjun):
        assert rohan["package"]["high"] < other["package"]["low"]
    assert rohan["package"]["high"] <= cv("04_Neha_Kulkarni")[2]["package"]["high"]


# ---------------- #7 routing ----------------
def test_karan_routes_to_risk_and_fraud_not_regtech(cv):
    r = cv("03_Karan_Desai")[2]
    assert r["track"] == "fintech_data_risk" and r["track_name"].startswith("Risk & Fraud")
    assert any("ML/data" in x for x in r["track_reasons"])


def test_paralegal_style_compliance_work_still_routes_to_regtech():
    text = open("sample_linux_cv.txt").read()
    assert analyze(text)["track"] == "regtech_kyc_risk_ops"


def test_listed_compliance_alone_does_not_trigger_regtech():
    text = ("Name\nn@x.com\nSKILLS\nPython, pandas, scikit-learn, Compliance\nPROJECTS\nFraud Model | Python\n"
            "• Trained a fraud detection model with scikit-learn on 50,000 rows\n• Built a pandas pipeline for features\n"
            "• Automated a Streamlit dashboard\nEDUCATION\nBCA, Mumbai University, 2025")
    assert analyze(text)["track"] == "fintech_data_risk"


# ---------------- #8 bullet counting ----------------
def test_bullet_denominators(cv):
    assert cv("01_Riya_Sharma")[1]["features"]["n_bullets"] == 4          # 3 experience + 1 project
    f = cv("04_Neha_Kulkarni")[1]["features"]
    assert f["n_bullets"] == 2 and f["n_action_bullets"] == 0 and f["n_weak_bullets"] == 2


def test_empty_lines_headers_and_wrapped_text_are_not_bullets():
    sec = "Intern, Co | 2024\n• Built a thing that was long and\nwrapped onto a second line\n\n• Added a check"
    assert len(parse_resume("EXPERIENCE\n" + sec)["sections"]) and parse_resume("EXPERIENCE\n" + sec)["features"]["n_bullets"] == 2


# ---------------- #9 heading aliases ----------------
@pytest.mark.parametrize("h", ["CAREER SNAPSHOT", "Snapshot", "Profile Summary", "Professional Summary", "OBJECTIVE", "About Me", "Technical Summary"])
def test_summary_aliases(h):
    assert classify_heading(h) == "summary"


def test_neha_career_snapshot_maps_to_summary_and_malformed_github_note_kept(cv):
    _, P, r = cv("04_Neha_Kulkarni")
    assert "Fresher looking" in P["sections"]["summary"] and "summary" in r["sections_found"]
    assert any("neha-k.github" in n for n in r["notes"])
    assert P["links"]["github"][0] == "partial"


# ---------------- #10 partial evidence ----------------
def test_payments_is_partial_when_upi_and_settlement_appear():
    text = ("Name\nn@x.com\nSKILLS\nExcel, Reconciliation\nEXPERIENCE\nIntern, Co | 2024\n"
            "• Reconciled 500 UPI collections and cleared 20 settlement mismatches\nEDUCATION\nB.Com, Mumbai University, 2025")
    r = analyze(text)
    assert r["track"] == "fintech_finance_ops"
    assert status(r, "payments").startswith("partial") and "upi" in status(r, "payments")


def test_payments_still_missing_with_no_related_terms(cv):
    assert status(cv("04_Neha_Kulkarni")[2], "payments") == "missing"


# ---------------- acceptance targets from the bug report ----------------
def test_acceptance_01_riya(cv):
    _, P, r = cv("01_Riya_Sharma")
    assert P["features"]["n_projects"] == 1 and status(r, "payments") != "missing"
    assert r["package"]["low"] >= 2.8 and r["package"]["high"] <= 4.5


def test_acceptance_02_arjun(cv):
    r = cv("02_Arjun_Mehta")[2]
    assert r["package"]["low"] >= 4.0 and r["package"]["high"] <= 7.0 and r["track"] == "fintech_backend"


def test_acceptance_05_devika_scores_strong(cv):
    r = cv("05_Devika_Nair")[2]
    assert r["overall"] > 75 and r["track"] == "regtech_kyc_risk_ops"
    assert r["package"]["low"] >= 3.0 and r["package"]["high"] <= 5.0


def test_acceptance_06_rohan_floor(cv):
    r = cv("06_Rohan_Verma")[2]
    assert r["overall"] < 20 and r["package"]["confidence"] == "Low"


# ---------------- v4 strengths must survive ----------------
def test_v4_strengths_still_present(cv):
    r = cv("03_Karan_Desai")[2]
    assert set(r["subscores"]) == {"ATS Hygiene", "Technical Depth", "FinTech Relevance", "Action Verbs & Quantification"}
    assert {"degree", "city", "track", "demonstrated skills (track-matched / total)", "degree-track fit"} <= set(r["package"]["inputs"])
    assert set(r["evidence"].values()) <= {"demonstrated", "listed", "learning"}
    assert "ml" in r and "note" in r["ml"] and "bridge" in r
    r2 = analyze("Name\nn@x.com | sample-user.github\nSUMMARY\nl1\nl2\nSKILLS\nPython\nEXPERIENCE\nX\n• Built a thing")
    assert r2["links"]["github"][0] == "partial" and any("sample-user.github" in n for n in r2["notes"])

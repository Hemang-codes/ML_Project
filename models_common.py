from skills_db import DOMAINS, FINANCE_TRACKS, TECH_TRACKS

LABELS = ["Weak", "Average", "Good"]
DOMAIN_LIST = list(DOMAINS)
REAL_DATA = False   # set True once trained on real, labelled resumes + real package data


def degree_fit(group: str, track: str) -> float:
    if group == "unknown":
        return 0.5
    aligned = (group == "tech" and track in TECH_TRACKS) or (group == "finance" and track in FINANCE_TRACKS)
    return 1.0 if aligned else 0.3          # cross-over track: possible, but a weaker degree match


def fit_label(group: str, track: str) -> str:
    f = degree_fit(group, track)
    return "unknown degree" if group == "unknown" else "aligned" if f == 1.0 else "cross-over (degree and track differ)"


def package_features(f, qscore, track, fit):
    return [f["n_skills"], f["n_certs"], f["years_exp"], qscore, fit] + [1 if d == track else 0 for d in DOMAIN_LIST]

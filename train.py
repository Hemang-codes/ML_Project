"""Train: supervised (LogReg, DecisionTree, RandomForest, LinearRegression) + unsupervised (KMeans)."""
import joblib
import numpy as np
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import classification_report, mean_absolute_error, r2_score
from sklearn.model_selection import cross_val_predict, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from make_data import generate
from models_common import DOMAIN_LIST, LABELS, package_features
from resume_parser import FEATURE_NAMES, extract_features, find_skills, skill_vector
from skills_db import ALL_SKILLS, DOMAINS


def main():
    data = generate(1500)
    feats = [extract_features(t) for t, _ in data]            # real parser pipeline
    X = np.array([[f[n] for n in FEATURE_NAMES] for f in feats], dtype=float)
    y = np.array([m["label"] for _, m in data])
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=1, stratify=y)

    models = {
        "Logistic Regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
        "Decision Tree": DecisionTreeClassifier(max_depth=5, random_state=1),
        "Random Forest": RandomForestClassifier(n_estimators=200, random_state=1),
    }
    print("=== Resume quality classification (test set, SYNTHETIC data) ===")
    for name, m in models.items():
        m.fit(Xtr, ytr)
        print(f"{name}: accuracy = {m.score(Xte, yte):.3f}")
    rf = models["Random Forest"]
    print("\nRandom Forest detail:\n", classification_report(yte, rf.predict(Xte), target_names=LABELS))
    imp = sorted(zip(FEATURE_NAMES, rf.feature_importances_), key=lambda x: -x[1])
    print("Feature importance:", [(n, round(v, 3)) for n, v in imp])

    # unsupervised: cluster skill vectors, then map each cluster to a distinct track (Hungarian matching)
    S = np.array([skill_vector(find_skills(t)) for t, _ in data])
    km = KMeans(n_clusters=4, n_init=10, random_state=1).fit(S[S.sum(axis=1) > 0])
    score = np.array([[sum(c[ALL_SKILLS.index(s)] for s in DOMAINS[d]) for d in DOMAIN_LIST] for c in km.cluster_centers_])
    rows, cols = linear_sum_assignment(-score)
    cluster_to_domain = {int(r): DOMAIN_LIST[c] for r, c in zip(rows, cols)}
    print("\nKMeans cluster -> track:", cluster_to_domain)

    # regression: fresher package (LPA)
    proba = cross_val_predict(RandomForestClassifier(n_estimators=100, random_state=1), X, y, cv=5, method="predict_proba")
    qscore = proba @ np.array([0, 1, 2])
    P = np.array([package_features(f, qs, m["domain"], m["fit"]) for f, qs, (_, m) in zip(feats, qscore, data)])
    pkg = np.array([m["package"] for _, m in data])
    Ptr, Pte, ptr, pte = train_test_split(P, pkg, test_size=0.2, random_state=1)
    lr = LinearRegression().fit(Ptr, ptr)
    mae = mean_absolute_error(pte, lr.predict(Pte))
    print(f"\nPackage LinearRegression: R2 = {r2_score(pte, lr.predict(Pte)):.3f}, MAE = {mae:.2f} LPA")

    joblib.dump({"clf": rf, "logreg": models["Logistic Regression"], "tree": models["Decision Tree"],
                 "kmeans": km, "cluster_to_domain": cluster_to_domain, "pkg": lr, "pkg_mae": float(mae),
                 "importance": dict(zip(FEATURE_NAMES, rf.feature_importances_))}, "models.joblib")
    print("\nSaved models.joblib")


if __name__ == "__main__":
    main()

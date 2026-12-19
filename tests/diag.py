import glob, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from resume_parser import extract_text, parse_resume
from analyzer import analyze
for path in sorted(glob.glob(os.path.join(os.path.dirname(__file__), "fixtures", "*.pdf"))):
    t = extract_text(open(path, "rb").read(), path)
    P = parse_resume(t); r = analyze(t); f = P["features"]
    print("=" * 70); print(os.path.basename(path))
    print(" cid leaked:", "(cid:" in t, "| sections:", r["sections_found"], "| other:", r["other_sections"])
    print(f" projects={f['n_projects']} {P['project_titles']}")
    print(f" bullets={f['n_bullets']} strong={f['n_action_bullets']} weak={f['n_weak_bullets']} quant_bullets={P['quant_bullets']}")
    print(" evidence:", {k: v for k, v in P['evidence'].items()})
    print(f" track={r['track_name']} | overall={r['overall']} | pkg={r['package']['low']}-{r['package']['high']} ({r['package']['confidence']})")
    print(" inputs:", r["package"]["inputs"])
    print(" gaps:", [(g['skill'], g['status']) for g in r['gaps']])

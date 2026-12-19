"""Debug aid: python tests/trace.py my_cv.pdf  -> shows how every extracted line was classified.
Send me the lines around EDUCATION if a section is still missed."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from resume_parser import extract_text, parse_resume

path = sys.argv[1]
P = parse_resume(extract_text(open(path, "rb").read(), path))
print(f"{'line':>4}  {'heading?':<15} {'current section':<15} text")
for i, text, head, cur in P["heading_trace"]:
    print(f"{i:>4}  {head:<15} {cur:<15} {text}")
print("\nsections with content:", [k for k, v in P["sections"].items() if v], "| education inferred:", P["education_inferred"])

"""Steps 1-3: file -> clean text -> sections / links / skills / evidence -> numeric features."""
import io
import re

from skills_db import (ACTION_VERBS, ALL_SKILLS, CLICHES, CORE_SECTIONS, HEADING_MODIFIERS, IMPLIES,
                       LEARNING_MARKERS, SECTION_STEMS, SKILL_ALIASES, WEAK_STARTS)

FEATURE_NAMES = [
    "n_words", "n_skills", "n_sections", "has_email", "has_phone", "has_linkedin", "has_github",
    "n_projects", "n_certs", "n_quant", "n_action_bullets", "n_weak_bullets", "n_bullets",
    "has_summary", "n_cliches", "years_exp",
]
BULLET = ("-", "•", "*", "●", "▪", "◦", "–", "➢")
LINK_OPEN, LINK_CLOSE = "[[ANNOTATION-LINKS]]", "[[/ANNOTATION-LINKS]]"


# ======================= 1. reading + normalising text =======================
def extract_text(data: bytes, filename: str) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        import pdfplumber
        pages, uris = [], []
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            for p in pdf.pages:
                pages.append(p.extract_text() or "")
                uris += [h["uri"] for h in (p.hyperlinks or []) if h.get("uri")]
        body = "\n".join(pages)
        # annotation URLs travel in their own block so they can never interfere with section detection
        return body + (f"\n{LINK_OPEN}\n" + "\n".join(uris) + f"\n{LINK_CLOSE}" if uris else "")
    if name.endswith(".docx"):
        import docx
        return "\n".join(p.text for p in docx.Document(io.BytesIO(data)).paragraphs)
    return data.decode("utf-8", errors="ignore")


def split_link_block(text: str):
    m = re.search(r"\n?" + re.escape(LINK_OPEN) + r"\n(.*?)\n" + re.escape(LINK_CLOSE), text, re.S)
    return (text[:m.start()] + text[m.end():], m.group(1)) if m else (text, "")


_CID = re.compile(r"\(cid:\d+\)")
_GLYPHS = "•·▪◦●■►➢‣∙○◆▶"
_LEAD = re.compile(r"^(?:\(cid:\d+\)|[" + re.escape(_GLYPHS) + r"]|[-*–](?=\s))\s*(.*)$")
_RULE = re.compile(r"^[\s\-_=─━—–·.•*~]{4,}$")
_SPACED = re.compile(r"^(?:[A-Za-z]\s){3,}[A-Za-z]:?$")


def normalize_text(text: str) -> str:
    """Run BEFORE any section/project/bullet splitting.
    - (cid:N) glyph artifacts and bullet glyphs (• · ▪ ◦ ● - * –) become one marker: '• '
    - mid-line (cid:N) becomes ' | ' (it is nearly always a separator glyph)
    - decorative rule lines are dropped; letter-spaced headings ('E D U C A T I O N') are collapsed."""
    text = text.replace("\r", "").replace("\u00a0", " ").replace("\ufffd", " ")
    out, pending = [], False
    for raw in text.split("\n"):
        s = raw.strip()
        if not s or _RULE.match(s):
            out.append("")
            pending = False
            continue
        if _SPACED.match(s):
            s = re.sub(r"\s", "", s)
        m = _LEAD.match(s)
        if m:
            rest = re.sub(r"\s{2,}", " ", _CID.sub(" | ", m.group(1))).strip(" |")
            if rest:
                out.append("• " + rest)
                pending = False
            else:
                pending = True            # bare bullet glyph: the text is on the next line
            continue
        s = re.sub(r"\s{2,}", " ", _CID.sub(" | ", s)).strip()
        out.append(("• " + s) if pending else s)
        pending = False
    return "\n".join(out)


# ======================= 2. sections =======================
def classify_heading(line: str):
    raw = line.strip().rstrip(":").strip()
    if not raw or raw.startswith(BULLET) or len(raw) > 50 or raw.endswith((".", ",")):
        return None
    words = " ".join(re.sub(r"[^a-z ]", " ", raw.lower()).split()).split()
    if not words or len(words) > 5:
        return None
    hits = []
    for w in words:
        if w.startswith("coursework"):
            return None                     # 'Relevant Coursework' is not a certifications heading
        sec = next((s for s, stems in SECTION_STEMS.items() if any(w.startswith(st) for st in stems)), None)
        if sec:
            hits.append((w, sec))
        elif w not in HEADING_MODIFIERS:
            return None                     # contains a non-heading word, e.g. "Python Developer Internship"
    if not hits:
        return None
    if len({s for _, s in hits}) > 1:       # 'Academic Projects' -> projects, not education
        hits = [h for h in hits if not h[0].startswith("academic")] or hits
    return hits[0][1]


def split_inline_heading(line: str):
    """Heading and content merged on ONE extracted line ('EDUCATION B.Com, ...', 'Education: BCA, ...')."""
    raw = line.strip()
    if raw.startswith(BULLET) or len(raw.split()) < 2:
        return None
    m = re.match(r"^([A-Za-z&/ ]{3,40}?)\s*:\s*(.+)$", raw)
    if m:
        sec = classify_heading(m.group(1))
        if sec in ("education", "experience", "projects", "summary", "certifications") or (sec and m.group(1).isupper()):
            return sec, m.group(2)
    toks = raw.split()
    for k in range(min(4, len(toks) - 1), 0, -1):
        prefix = " ".join(toks[:k]).strip(":–-—|")
        letters = re.sub(r"[^A-Za-z]", "", prefix)
        if len(letters) >= 5 and letters.isupper():
            sec = classify_heading(prefix)
            if sec:
                return sec, " ".join(toks[k:]).lstrip(":–-—| ")
    return None


def split_sections(text: str, trace=None) -> dict:
    sections, current = {"header": []}, "header"
    for i, line in enumerate(text.splitlines()):
        sec, rest = classify_heading(line), ""
        if not sec:
            inline = split_inline_heading(line)
            if inline:
                sec, rest = inline
        if sec:
            current = sec
            sections.setdefault(current, [])
            if rest:
                sections[current].append(rest)
        else:
            sections.setdefault(current, []).append(line)
        if trace is not None and line.strip():
            trace.append((i, line.strip()[:70], sec or "-", current))
    return {k: "\n".join(v).strip() for k, v in sections.items()}


_DEGREE = re.compile(r"\b(bca|b\.?\s?com|bcom|bms|baf|bbi|b\.?\s?sc|b\.?\s?tech|bachelor)\b", re.I)
_INSTITUTE = re.compile(r"university|college|institute|school|cgpa|gpa|\b(19|20)\d\d\b", re.I)


def infer_education(text: str) -> str:
    """Last resort when no education heading was recognised: lines that look like a degree entry."""
    return "\n".join(l.strip() for l in text.splitlines()
                     if not l.strip().startswith("•") and _DEGREE.search(l) and _INSTITUTE.search(l))


def shorten(t: str, n: int = 60) -> str:
    t = t.strip()
    if len(t) <= n:
        return t
    return t[:n].rsplit(" ", 1)[0].rstrip(" ,;:|–—-(") + "…"


def _nonempty(s):
    return [l for l in s.splitlines() if l.strip()]


# ======================= 3. links, contact, degree =======================
def parse_links(text: str, annotation_urls: str = "") -> dict:
    low = (text + "\n" + annotation_urls).lower()
    head = "\n".join(text.lower().splitlines()[:14])
    out = {}
    gh_ok = re.search(r"github\.com/[a-z0-9][a-z0-9\-]{0,38}|[a-z0-9\-]+\.github\.io", low)
    gh_partial = re.search(r"[\w\-]+\.github(?!\.com|\.io|\w)|github\.com/?(?![a-z0-9\-])", low)
    li_ok = re.search(r"linkedin\.com/in/[a-z0-9\-_%]{3,}", low)
    li_partial = re.search(r"linkedin\.com/?(?!in/[a-z0-9])", low)
    out["github"] = ("ok", gh_ok.group(0)) if gh_ok else ("partial", gh_partial.group(0)) if gh_partial else \
        ("partial", "label only") if "github" in head else ("missing", "")
    out["linkedin"] = ("ok", li_ok.group(0)) if li_ok else ("partial", li_partial.group(0)) if li_partial else \
        ("partial", "label only") if "linkedin" in head else ("missing", "")
    return out


def has_phone(text: str) -> bool:
    return bool(re.search(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)", text))


def detect_degree(text: str):
    low = text.lower()
    if re.search(r"\bbca\b|bachelor of computer applications?", low):
        return "BCA", "tech"
    if re.search(r"b\.?\s?sc\.?\s*\(?(it|cs|computer)|bachelor of (science|engineering).{0,30}(computer|information)|b\.?tech|b\.?e\b", low):
        return "BSc IT/CS/Engg", "tech"
    if re.search(r"\bb\.?\s?com\b|bachelor of commerce|\bbms\b|\bbaf\b|\bbbi\b", low):
        return "BCom", "finance"
    return "Unknown", "unknown"


# ======================= 4. skills + evidence =======================
def _skill_regex(alias):
    return re.compile(r"(?<![a-z0-9+#])" + re.escape(alias) + r"s?(?![a-z0-9+#])")


_PATTERNS = {s: [_skill_regex(a) for a in SKILL_ALIASES.get(s, [s])] for s in ALL_SKILLS}


def skills_with_pos(low: str) -> list:
    out = []
    for s, pats in _PATTERNS.items():
        pos = [m.start() for p in pats for m in [p.search(low)] if m]
        if pos:
            out.append((s, min(pos)))
    return out


def find_skills(text: str) -> list:
    return [s for s, _ in skills_with_pos(text.lower())]


_ML_PHRASE = re.compile(r"\b(machine|deep|reinforcement|supervised|unsupervised|e)[ -]learning\b")


def _split_commas(seg: str) -> list:
    toks, depth, cur = [], 0, ""
    for ch in seg:
        depth += (ch in "([") - (ch in ")]" and depth > 0)
        if ch == "," and depth == 0:
            toks.append(cur)
            cur = ""
        else:
            cur += ch
    return toks + [cur]


def learning_skills(line: str) -> set:
    """Skills a line marks as 'learning'. The marker is scoped, not applied to the whole line:
    '|' and ';' start a new segment; a qualifier like 'Docker (basic)' only affects its own item;
    a leading marker ('Currently learning: Docker, AWS') affects the rest of its segment."""
    out = set()
    for seg in re.split(r"[;|]", line):
        mode = False
        for tok in _split_commas(seg):
            low = _ML_PHRASE.sub(" ", tok.lower())          # 'machine learning' is not a learning marker
            mpos = [low.find(m) for m in LEARNING_MARKERS if m in low]
            sk = skills_with_pos(low)
            if mpos:
                if not sk or min(mpos) < min(p for _, p in sk):
                    mode = True
                out |= {s for s, _ in sk}
            elif mode:
                out |= {s for s, _ in sk}
    return out


def skill_evidence(text: str, sec: dict) -> dict:
    """skill -> 'demonstrated' (used in experience/projects) | 'listed' | 'learning'. The single source of truth."""
    work = sec.get("experience", "") + "\n" + sec.get("projects", "")
    demo = set(find_skills(work))
    learning = set()
    for line in sec.get("skills", "").splitlines():
        learning |= learning_skills(line)
    ev = {s: ("demonstrated" if s in demo else "learning" if s in learning else "listed") for s in find_skills(text)}
    for _ in range(3):                                      # implications, to a fixpoint
        for src, state in list(ev.items()):
            for tgt in IMPLIES.get(src, []):
                if tgt in ALL_SKILLS:
                    if state == "demonstrated":
                        ev[tgt] = "demonstrated"
                    else:
                        ev.setdefault(tgt, "listed")
    return ev


def skill_vector(skills, weights=None) -> list:
    return [(weights or {}).get(s, 1) if s in skills else 0 for s in ALL_SKILLS]


# ======================= 5. lines, bullets, projects =======================
_SEP_STRONG = re.compile(r"\||\s[–—-]\s|https?://|github\.com")
_YEAR = re.compile(r"\b(19|20)\d\d\b")


def _title_ratio(line: str) -> float:
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z\-']*", line) if len(w) > 3]
    return 1.0 if not words else sum(w[0].isupper() for w in words) / len(words)


def _looks_title(line: str) -> bool:
    if not line[0].isupper():
        return False
    r = _title_ratio(line)
    return bool(_SEP_STRONG.search(line)) or (bool(_YEAR.search(line)) and r >= 0.5) or (
        len(line.split()) <= 8 and not line.endswith((".", ",")) and r >= 0.6)


def classify_lines(section_text: str) -> list:
    """Label each line: bullet | cont (wrapped bullet text) | title | desc (tech stack/description under a title)."""
    items, prev, blank = [], None, True
    for raw in section_text.splitlines():
        line = _CID.sub("•", raw.strip()) if raw.strip().startswith("(cid:") else raw.strip()
        if not line:
            blank = True
            continue
        if line.startswith(BULLET):
            kind, text = "bullet", line.lstrip("-•*●▪◦–➢ ").strip()
        else:
            text = line
            if prev is None:
                kind = "title"
            elif prev in ("bullet", "cont"):
                kind = "title" if (blank or _looks_title(line)) else "cont"
            else:
                kind = "title" if blank else "desc"
        items.append((kind, text))
        prev, blank = kind, False
    return items


def get_bullets(section_text: str) -> list:
    items, out = classify_lines(section_text), []
    for kind, text in items:
        if kind == "bullet":
            out.append(text)
        elif kind == "cont" and out:
            out[-1] += " " + text                   # merge wrapped line into its bullet
    return out or [t for k, t in items if len(t.split()) >= 6]


def project_entries(section_text: str) -> list:
    """A project is a TITLE line. Bullets and tech-stack/description lines never start a project."""
    items = classify_lines(section_text)
    titles = [t for k, t in items if k == "title"]
    return titles or (["(untitled project)"] if items else [])


def cert_entries(section_text: str) -> list:
    items = classify_lines(section_text)
    bullets = [t for k, t in items if k == "bullet"]
    return bullets or [t for k, t in items if k in ("title", "desc") and len(t.split()) >= 2]


_NUM_CLEAN = re.compile(r"\b(python|java|node|react|angular|version|v)\s*\d+(\.\d+)*", re.I)


def count_numbers(text: str) -> int:
    t = _NUM_CLEAN.sub(" ", text)
    return len([n for n in re.findall(r"\b\d+(?:[.,]\d+)?%?", t) if not re.fullmatch(r"(19|20)\d\d", n)])


def _stem(w):
    w = w.lower().strip(".,:;()")
    for suf in ("ing", "ed", "es", "s", "d"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[: -len(suf)]
            break
    return w.rstrip("e")


ACTION_STEMS = {_stem(v) for v in ACTION_VERBS}


# ======================= 6. main parse =======================
def parse_resume(text: str) -> dict:
    body, annot = split_link_block(text)
    body = normalize_text(body)
    trace = []
    sec = split_sections(body, trace)
    inferred = False
    if not sec.get("education"):
        guess = infer_education(body)
        if guess:
            sec["education"], inferred = guess, True
    links = parse_links(body, annot)
    low = body.lower()

    exp_b, proj_b = get_bullets(sec.get("experience", "")), get_bullets(sec.get("projects", ""))
    bullets = exp_b + proj_b
    strong = weak = 0
    for b in bullets:
        first = re.match(r"[A-Za-z]+", b.lstrip("•-*– ("))
        if b.lower().startswith(WEAK_STARTS):
            weak += 1
        elif first and _stem(first.group(0)) in ACTION_STEMS:
            strong += 1
    quant_bullets = sum(1 for b in bullets if count_numbers(b) > 0)
    project_titles = project_entries(sec.get("projects", ""))
    years = [float(x[0]) for x in re.findall(r"(\d+(?:\.\d+)?)\+?\s*(years?|yrs?)", low)]
    summary_lines = _nonempty(sec.get("summary", ""))

    feats = {
        "n_words": len([w for w in body.split() if re.search(r"\w", w)]),
        "n_skills": len(find_skills(body)),
        "n_sections": sum(1 for k in CORE_SECTIONS if sec.get(k)),
        "has_email": int(bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", body))),
        "has_phone": int(has_phone(body)),
        "has_linkedin": int(links["linkedin"][0] == "ok"),
        "has_github": int(links["github"][0] == "ok"),
        "n_projects": len(project_titles) if sec.get("projects") else 0,
        "n_certs": len(cert_entries(sec.get("certifications", ""))) if sec.get("certifications") else 0,
        "n_quant": sum(count_numbers(b) for b in bullets),
        "n_action_bullets": strong,
        "n_weak_bullets": weak,
        "n_bullets": len(bullets),
        "has_summary": int(len(summary_lines) >= 2),
        "n_cliches": sum(low.count(c) for c in CLICHES),
        "years_exp": max(years) if years else 0.0,
    }
    degree, dgroup = detect_degree(sec.get("education", "") or body)
    return {
        "features": feats, "sections": sec, "links": links, "evidence": skill_evidence(body, sec),
        "degree": degree, "degree_group": dgroup, "quant_bullets": quant_bullets,
        "summary_lines": len(summary_lines), "project_titles": [shorten(t, 90) for t in project_titles] if sec.get("projects") else [],
        "other_sections": [k for k in ("languages", "interests", "other") if sec.get(k)],
        "edu_has_numbers": bool(re.search(r"\d+(\.\d+)?\s*(%|cgpa|gpa)", sec.get("education", "").lower())),
        "weak_examples": [b for b in bullets if b.lower().startswith(WEAK_STARTS)][:2],
        "work_text": (sec.get("experience", "") + "\n" + sec.get("projects", "")).lower(),
        "text_low": low, "education_inferred": inferred, "heading_trace": trace,
    }


def extract_features(text: str) -> dict:
    return parse_resume(text)["features"]

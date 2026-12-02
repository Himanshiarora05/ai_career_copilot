import re

# Each tuple is one tool, with its aliases. A group is "found" if any alias appears.
TERM_GROUPS = [
    ("python",), ("java",), ("javascript", "js"), ("typescript",), ("kotlin",),
    ("swift",), ("php",), ("ruby",), ("rust",), ("c++",), ("c#",),
    ("react", "reactjs", "react.js"), ("angular",), ("vue", "vue.js"),
    ("next.js", "nextjs"), ("node", "node.js", "nodejs"), ("express",),
    ("django",), ("flask",), ("fastapi",), ("spring", "spring boot"),
    ("html",), ("css",), ("tailwind",), ("bootstrap",), ("redux",), ("graphql",),
    ("webpack",), ("jest",), ("cypress",), ("selenium",), ("pytest",), ("junit",),
    ("sql",), ("postgresql", "postgres"), ("mysql",), ("sqlite",), ("mongodb",),
    ("redis",), ("elasticsearch",), ("kafka",), ("rabbitmq",), ("celery",),
    ("docker",), ("kubernetes", "k8s"), ("helm",), ("terraform",), ("ansible",),
    ("jenkins",), ("github actions",), ("gitlab",), ("git", "github"),
    ("aws", "amazon web services"), ("azure",), ("gcp", "google cloud"),
    ("nginx",), ("linux",), ("bash",), ("prometheus",), ("grafana",),
    ("pandas",), ("numpy",), ("scikit-learn", "sklearn"), ("tensorflow",),
    ("pytorch",), ("keras",), ("xgboost",), ("mlflow",), ("spark",),
    ("hadoop",), ("airflow",), ("tableau",), ("power bi", "powerbi"),
    ("jwt",), ("oauth",), ("figma",), ("jira",),
]

NUM_RE = re.compile(r"(?<![A-Za-z0-9.])\d[\d,]*(?:\.\d+)?[kK]?\+?%?")


def _num_key(token):
    t = token.lower().replace(",", "").rstrip("+")
    pct = t.endswith("%")
    t = t.rstrip("%")
    mult = 1
    if t.endswith("k"):
        mult, t = 1000, t[:-1]
    try:
        v = float(t) * mult
    except ValueError:
        return None
    key = str(int(v)) if v == int(v) else str(round(v, 2))
    return key + "%" if pct else key

def _has_term(text, alias):
    pattern = r"(?<![A-Za-z0-9])" + re.escape(alias) + r"(?![A-Za-z0-9])"
    return re.search(pattern, text, re.IGNORECASE) is not None

IMPLIED_BY = {
    "sql": ("postgresql", "postgres", "mysql", "sqlite"),
    "javascript": ("react", "node", "express", "angular", "vue", "next.js", "typescript"),
    "python": ("django", "flask", "fastapi", "pandas", "numpy", "pytorch", "scikit-learn", "tensorflow"),
    "java": ("spring",),
    "css": ("tailwind", "bootstrap"),
}


def find_unsupported(original_resume, new_text):
    """Return numbers and tools that appear in new_text but not in the original resume."""
    original = original_resume or ""
    # placeholders like [X%] are allowed
    new = re.sub(r"\[[^\]]*\]", " ", new_text or "")

    flagged, seen = [], set()

    original_nums = {_num_key(m) for m in NUM_RE.findall(original)}
    for tok in NUM_RE.findall(new):
        key = _num_key(tok)
        if key and key not in original_nums and ("n", key) not in seen:
            seen.add(("n", key))
            flagged.append(f"number: {tok.strip(',')}")

    for group in TERM_GROUPS:
        in_new = any(_has_term(new, a) for a in group)
        in_old = any(_has_term(original, a) for a in group)
        if in_new and not in_old:
            if any(_has_term(original,a)for a in IMPLIED_BY.get(group[0],())):
                continue
            flagged.append(f"term: {group[0]}")

    return flagged
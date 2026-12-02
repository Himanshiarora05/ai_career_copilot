import csv
import glob
import statistics
import time

from ai import analyze_resume, improve_resume
from privacy import redact_text
import re, difflib
from ai import _norm

unverified = []

def classify(quote, resume):
    q = _norm(quote); rn = _norm(resume)
    if re.sub(r"^[-•*\d.\s]+", "", q) in rn:
        return "formatting (leading bullet or symbol)"
    words = rn.split(); n = max(1, len(q.split())); best = 0.0
    for i in range(max(1, len(words) - n + 1)):
        best = max(best, difflib.SequenceMatcher(None, q, " ".join(words[i:i + n])).ratio())
    return ("near-copy" if best >= 0.85 else "paraphrase") + f" ({best:.2f})"

RUNS = 3
GOALS = ["Backend Engineer", "Data Analyst"]
PAUSE = 2

rows = []
review = []          # flagged rewrites, for checking by hand

for path in sorted(glob.glob("eval_resumes/[0-9]*.txt")):
    with open(path, encoding="utf-8") as f:
        text = redact_text(f.read())[:8000]

    for goal in GOALS:
        scores, errors = [], []
        ev_total = ev_ok = 0
        unsupported = None
        for _ in range(RUNS):
            r = analyze_resume(text, goal)
            if r.get("error"):                      # one retry
                time.sleep(PAUSE * 2)
                r = analyze_resume(text, goal)
            time.sleep(PAUSE)
            if r.get("error"):
                errors.append(r["error"][:80])
                continue
            scores.append(r["score"])
            for e in r["skill_evidence"]:
                if not e.get("verified"):
                    unverified.append({"resume": path, "goal": goal, "quote": e.get("evidence", ""),
                                       "type": classify(e.get("evidence", ""), text)})
            ev_total += r["evidence_total"]
            ev_ok += r["evidence_verified"]
            if unsupported is None:
                unsupported = len(r["unsupported_claims"])

        imp = improve_resume(text, goal)
        if imp.get("error"):
            time.sleep(30)
            imp = improve_resume(text, goal)
        time.sleep(PAUSE)

        for rw in imp.get("rewrites", []):
            if isinstance(rw, dict) and rw.get("unsupported"):
                review.append({
                    "resume": path,
                    "goal": goal,
                    "original": rw.get("original", ""),
                    "improved": rw.get("improved", ""),
                    "flags": "; ".join(rw["unsupported"]),
                    "flag_correct (y/n)": "",
                })

        rows.append({
            "resume": path,
            "goal": goal,
            "runs_ok": len(scores),
            "scores": scores,
            "score_median": statistics.median(scores) if scores else "",
            "score_spread": (max(scores) - min(scores)) if scores else "",
            "evidence_total": ev_total,
            "evidence_verified": ev_ok,
            "unsupported_claims": unsupported if unsupported is not None else "",
            "rewrites": len(imp.get("rewrites", [])),
            "rewrites_flagged": imp.get("flagged_count", 0),
            "errors": " | ".join(set(errors)),
        })
        print(rows[-1])

with open("eval_results.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)

with open("flagged_review.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["resume", "goal", "original", "improved",
                                      "flags", "flag_correct (y/n)"])
    w.writeheader()
    w.writerows(review)

spreads = [r["score_spread"] for r in rows if r["score_spread"] != "" and r["runs_ok"] >= 2]
ev_t = sum(r["evidence_total"] for r in rows)
ev_v = sum(r["evidence_verified"] for r in rows)
rw_t = sum(r["rewrites"] for r in rows)
rw_f = sum(r["rewrites_flagged"] for r in rows)

by_resume = {}
for r in rows:
    if r["score_median"] != "":
        by_resume.setdefault(r["resume"], []).append(r["score_median"])
gaps = [max(v) - min(v) for v in by_resume.values() if len(v) == 2]

print("\n--- SUMMARY ---")
if spreads:
    print(f"Mean score spread: {statistics.mean(spreads):.1f}")
    print(f"Median score spread: {statistics.median(spreads):.1f}")
    print(f"Rows with spread <= 10: {sum(1 for s in spreads if s <= 10)}/{len(spreads)}")
print(f"Rows with failed runs: {sum(1 for r in rows if r['runs_ok'] < RUNS)}/{len(rows)}")
if gaps:
    print(f"Mean score gap between the two goals: {statistics.mean(gaps):.1f}")
if ev_t:
    print(f"Evidence verified: {ev_v}/{ev_t} ({100 * ev_v / ev_t:.0f}%)")
if rw_t:
    print(f"Rewrites flagged as unsupported: {rw_f}/{rw_t} ({100 * rw_f / rw_t:.0f}%)")
print(f"Flagged rewrites saved for review: {len(review)} (see flagged_review.csv)")

with open("unverified_quotes.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["resume", "goal", "quote", "type"])
    w.writeheader(); w.writerows(unverified)
print(f"Unverified quotes: {len(unverified)} (see unverified_quotes.csv)")
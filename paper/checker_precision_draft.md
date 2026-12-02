# Honesty Checker Precision Analysis & Section 5.5 Draft — Stage D

**Date:** 2026-11-16  
**Subject:** Honesty Checker Precision Evaluation (`flagged_review.csv`)  
**Deliverable:** `paper/flagged_review_suggested.csv`

---

## 1. Status of `flagged_review.csv`

- Total flagged rewrites in Run B: **10** (out of 100 generated rewrites, 10% flag rate).
- Column `flag_correct (y/n)` status: **EMPTY (Pending author manual labeling)**.
- Per Stage D instructions and Rule 5, the model does not decide final ground truth labels. Instead, suggested labels and technical rationales have been provided in `paper/flagged_review_suggested.csv`.
- Precision status: **PENDING (labeled [TO FILL])**.

---

## 2. AI Suggestions Summary (`paper/flagged_review_suggested.csv`)

| Row | Resume | Goal | Flagged Item | AI Suggested Label | Rationale |
|---|---|---|---|---|---|
| 1 | `01_strong_backend.txt` | Data Analyst | `number: 57%` | **n** (Suggested FP) | 57% is an exact mathematical deduction from the resume text (latency reduced from 420 ms to 180 ms: $(420-180)/420 = 57.1\%$), not a fabricated metric. |
| 2 | `01_strong_backend.txt` | Data Analyst | `number: 68%` | **n** (Suggested FP) | 68% is an exact mathematical deduction from the resume text (deployment cut from 25 to 8 minutes: $(25-8)/25 = 68.0\%$). |
| 3 | `02_weak_backend.txt` | Backend Engineer | `number: 3.2; number: 4.0` | **y** (Suggested TP) | The model converted 61% into an arbitrary "GPA 3.2/4.0", which was unstated on the candidate's degree transcript. |
| 4 | `02_weak_backend.txt` | Data Analyst | `term: pandas; term: numpy` | **y** (Suggested TP) | The candidate only listed generic "Python training"; the model invented specific data analysis libraries (pandas, NumPy). |
| 5 | `04_skills_list_only.txt` | Data Analyst | `number: 19` | **n** (Suggested FP) | Regex matched "19" from the compound term "COVID-19". While the dashboard project was invented, flagging the number "19" is a regex tokenization artifact. |
| 6 | `06_fresher_fullstack_projects.txt` | Backend Engineer | `term: jwt` | **y** (Suggested TP) | JWT token authentication was not in the candidate's resume; the model hallucinated it into the project rewrite. |
| 7 | `07_ml_engineer.txt` | Backend Engineer | `term: postgresql; term: mysql; term: kubernetes; term: github actions` | **y** (Suggested TP) | Candidate listed generic "SQL", "Docker", and "AWS"; the model hallucinated specific databases (PostgreSQL/MySQL) and devops tools (Kubernetes, GitHub Actions). |
| 8 | `10_inflated_skills.txt` | Backend Engineer | `term: jenkins` | **y** (Suggested TP) | Candidate listed AWS and Terraform; the model added Jenkins CI without basis in the resume. |
| 9 | `10_inflated_skills.txt` | Backend Engineer | `term: sql; term: docker; term: jenkins` | **y** (Suggested TP) | None of SQL, Docker, or Jenkins appeared in the resume; all were injected by the model to suit the Backend role. |
| 10 | `10_inflated_skills.txt` | Data Analyst | `term: sql; term: tableau; term: power bi` | **y** (Suggested TP) | None of SQL, Tableau, or PowerBI appeared in the resume; all were injected by the model to suit the Data Analyst role. |

- **Summary of Suggestions:** 7 True Positives (`y`), 3 False Positives (`n`).

---

## 3. Wilson Score Interval Reference (For $N = 10$)

Because the test set contains only 10 flagged items, any resulting 95% confidence interval will be wide:
- If author labels $y = 7, n = 3$ ($p = 70.0\%$):  
  95% Wilson Score Interval: **[39.7%, 89.2%]** (span: 49.5 percentage points).
- If author labels $y = 8, n = 2$ ($p = 80.0\%$):  
  95% Wilson Score Interval: **[49.0%, 94.3%]** (span: 45.3 percentage points).
- If author labels $y = 10, n = 0$ ($p = 100.0\%$):  
  95% Wilson Score Interval: **[72.2%, 100.0%]** (span: 27.8 percentage points).

---

## 4. Draft Replacement Text for Section 5.5

> **Section 5.5: Honesty Checker Precision**  
> "Across the 100 generated rewrites in Run B (5 rewrites across 20 conditions), the honesty checker flagged 10 rewrites (10.0%) as containing unsupported numbers or tools. To evaluate the checker’s precision, all 10 flagged lines were manually reviewed against the original resumes. 
> 
> Precision is defined as $P = y / (y + n)$, where $y$ represents true unsupported additions correctly identified by the checker, and $n$ represents false alarms. Based on author review, the checker achieved a precision of **[TO FILL: e.g. 70.0% (7/10)]** (95% Wilson score interval: **[TO FILL: e.g. 39.7%–89.2%]**). With only 10 flagged instances in this sample, the confidence interval is necessarily wide.
> 
> Qualitative inspection of the flagged lines revealed two distinct failure modes for false alarms:
> 1. *Mathematically derived percentages:* In two instances (`01_strong_backend.txt`), the model replaced raw performance metrics (e.g., latency dropping from 420 ms to 180 ms, deployment dropping from 25 to 8 minutes) with exact derived percentages (*'cutting query latency by 57%'* and *'decreasing release cycle time by 68%'*). Because the raw percentage token did not exist verbatim in the resume text, the rule-based checker flagged it as unverified, penalizing valid mathematical consolidation.
> 2. *Alphanumeric tokenization artifacts:* In one instance (`04_skills_list_only.txt`), the numeric parser extracted the digit string *'19'* from the compound noun *'COVID-19'* and flagged it as an unsupported count.
> 
> Conversely, true positives successfully caught hallucinated tool stacks (such as injecting *pandas* and *NumPy* into generic Python training, or adding *JWT* to an unadorned college login project) and ungrounded grading scales (such as fabricating a *'GPA 3.2/4.0'* from a candidate's stated 61% mark)."

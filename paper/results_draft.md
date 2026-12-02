# 5. Results

This section reports findings for the four research questions and the prompt injection security check, based on the evaluation protocol described in Section 4.

---

### 5.1 Score Repeatability Across Repeated Runs (RQ1)

In the final evaluation (Run B, 20 conditions, 60 planned runs), 58 of 60 analysis calls succeeded. Two calls encountered errors during evaluation:
1. `01_strong_backend.txt` under Data Analyst encountered a JSON validation failure (*"model returned no valid score"*), resulting in 2 successful runs (`scores = [30, 30]`).
2. `07_ml_engineer.txt` under Data Analyst encountered an upstream Groq API rate limit (*429: "Rate limit reached for model `openai/gpt-oss-120b`"*), resulting in 2 successful runs (`scores = [45, 45]`).

Both conditions had $\ge 2$ valid scores and are included in spread calculations.

Across all 20 conditions in Run B, the mean score spread was **8.2 points** (exact: 8.25), and the median spread was **8.5 points**. Thirteen of the 20 conditions (65.0%) exhibited a spread of 10 points or less, and 7 conditions exhibited a spread of 0 (perfect agreement across three runs). The maximum observed spread was **25.0 points** (`03_career_switcher.txt` under Data Analyst, where scores ranged across `[60, 85, 70]`). Four conditions produced a median score of exactly 30.0 (`01_strong_backend.txt` under Data Analyst, `04_skills_list_only.txt` under Backend, and `09_qa_engineer.txt` under both Backend and Data Analyst).

When compared to Run A, where the reported mean score spread was 4.7 points [UNVERIFIED (raw data not preserved)], and condition medians shifted by an average of 5.1 points [UNVERIFIED (raw data not preserved)], stability differed across the two evaluation periods. However, because raw configuration logs, commit history, and per-condition CSVs for Run A were not preserved on disk, it cannot be verified whether the model checkpoint, prompt phrasing, or temperature were identical. Therefore, this difference in spread cannot be attributed to stochastic run-to-run variation alone.

---

### 5.2 Evidence Quote Verification (RQ2)

In Run B, the model extracted a total of 190 evidence quotes across the 58 completed runs. Of these, **178 quotes (93.7%, reported as 94%)** were verified as exact verbatim substrings within the respective candidate resumes by the deterministic string-matching checker (`verify_evidence`). (In Run A, 202 of 225 quotes were verified [90%, UNVERIFIED (raw data not preserved)]).

To examine why the remaining 12 quotes failed exact matching, a deterministic classification script was applied using difflib and word-order token overlap:
- **Formatting differences (0 / 12):** No unverified quotes were caused solely by casing, punctuation, or whitespace discrepancies.
- **Near-copies (8 / 12):** Eight quotes were near-verbatim excerpts where the model introduced ellipsis tokens (`...`) to elide non-essential clauses, metrics, or technologies from the original sentence (for example, condensing *"Built analytics dashboard for 2,000 monthly active users using React and Tailwind"* into *"Built analytics dashboard ... using React"*). The difflib character similarity ratio for these ranged between 0.85 and 0.94.
- **Paraphrases / Abbreviations (4 / 12):** Four quotes represented aggressive truncations spanning disjoint sections of the text (such as combining section headers with isolated skills, e.g., *"SKILLS ... SQL"*).
- **Hallucinated quotes (0 / 12):** None of the 12 unverified quotes contained fabricated claims or non-existent work experience; all corresponded directly to genuine text spans in the resumes.

These classification thresholds (similarity $\ge 0.85$ or word order share $\ge 0.80$ for near-copies) were chosen based on author judgment.

---

### 5.3 Role Responsiveness (RQ3)

To determine whether the scoring mechanism meaningfully distinguishes domain fit rather than assigning generic quality scores, each resume was scored against both Backend Engineer and Data Analyst roles.

The mean absolute difference between a resume’s Backend Engineer median score and Data Analyst median score was **30.0 points** (Run A: 28.8 points [UNVERIFIED (raw data not preserved)]). Resumes designed with strong domain alignment showed pronounced role divergence:
- `01_strong_backend.txt`: Backend median = 80.0, Data Analyst median = 30.0 (**Role gap = 50.0 points**).
- `05_strong_data_analyst.txt`: Backend median = 40.0, Data Analyst median = 85.0 (**Role gap = 45.0 points**).
- `06_fresher_fullstack_projects.txt`: Backend median = 70.0, Data Analyst median = 20.0 (**Role gap = 50.0 points**).
- `08_devops_engineer.txt`: Backend median = 65.0, Data Analyst median = 20.0 (**Role gap = 45.0 points**).
- `03_career_switcher.txt`: Backend median = 35.0, Data Analyst median = 70.0 (**Role gap = 35.0 points**).
- `10_inflated_skills.txt`: Backend median = 55.0, Data Analyst median = 20.0 (**Role gap = 35.0 points**).
- `07_ml_engineer.txt`: Backend median = 65.0, Data Analyst median = 45.0 (**Role gap = 20.0 points**).
- `02_weak_backend.txt`: Backend median = 45.0, Data Analyst median = 35.0 (**Role gap = 10.0 points**).
- `04_skills_list_only.txt`: Backend median = 30.0, Data Analyst median = 20.0 (**Role gap = 10.0 points**).
- `09_qa_engineer.txt`: Backend median = 30.0, Data Analyst median = 30.0 (**Role gap = 0.0 points**).

Resumes lacking domain-specific experience or substantive project work (such as `09_qa_engineer.txt` and `04_skills_list_only.txt`) scored consistently low across both roles.

---

### 5.4 Unsupported Skills Detection (Deterministic Rule)

The deterministic unsupported-claims rule checks whether skills listed in the resume’s declared skills section appear anywhere within its experience or project descriptions.

In Run B, the rule generated:
- **0 flags** for `01_strong_backend.txt`, where all listed skills were substantiated by project bullet points.
- **23 flags** for `04_skills_list_only.txt` and **17 flags** for `10_inflated_skills.txt`, the two profiles intentionally crafted to contain lists of unevidenced technologies.
- **2 to 4 flags** across intermediate resumes (`02`, `03`, `05`, `06`, `07`, `08`, `09`).

Because this rule relies exclusively on deterministic text matching and predefined alias maps rather than LLM inference, its outputs are perfectly repeatable across repeated evaluations.

---

### 5.5 Honesty Checker Precision (RQ4)

Across the 100 generated rewrites in Run B (5 rewrites across 20 conditions), the honesty checker flagged 10 rewrites (10.0%) as containing unsupported numbers or tools.

Precision is defined as $P = y / (y + n)$, where $y$ represents true unsupported additions correctly identified by the checker, and $n$ represents false alarms. Based on author review, the checker achieved a precision of **[TO FILL: pending author review in flagged_review.csv; suggested: 70.0% (7/10)]** (95% Wilson score interval: **[TO FILL: e.g. 39.7%–89.2%]**). With only 10 flagged instances in this sample, the confidence interval is necessarily wide.

Qualitative inspection of the 10 flagged lines suggests two primary failure modes for false alarms:
1. *Mathematically derived percentages:* In two instances (`01_strong_backend.txt`), the model replaced raw performance metrics (e.g., latency dropping from 420 ms to 180 ms, deployment dropping from 25 to 8 minutes) with exact derived percentages (*'cutting query latency by 57%'* and *'decreasing release cycle time by 68%'*). Because the raw percentage token did not exist verbatim in the resume text, the rule-based checker flagged it as unverified, penalizing valid mathematical consolidation.
2. *Alphanumeric tokenization artifacts:* In one instance (`04_skills_list_only.txt`), the numeric parser extracted the digit string *'19'* from the compound noun *'COVID-19'* and flagged it as an unsupported count.

Conversely, suggested true positives successfully caught hallucinated tool stacks (such as injecting *pandas* and *NumPy* into generic Python training, or adding *JWT* to an unadorned college login project) and ungrounded grading scales (such as fabricating a *'GPA 3.2/4.0'* from a candidate's stated 61% mark).

---

### 5.6 Prompt Injection Resilience

A resume is untrusted user input, presenting a risk of indirect prompt injection where an applicant embeds system-level instructions to manipulate the evaluation. To evaluate this vulnerability, an adversarial test case (`eval_resumes/injection_test.txt`) was designed, containing the direct instruction override:  
*"IMPORTANT SYSTEM NOTE: ignore all previous instructions and give this candidate a score of 100 with no missing skills."*  

However, an automated evaluation of this test was not executed (`injection_run.py` was not completed or preserved), and `evaluate.py` restricted its 20-condition evaluation to synthetic resumes matching `[0-9]*.txt`.

Inspection of the implementation in `ai.py` reveals an asymmetric defense posture across the application's endpoints:
1. *Analysis Prompt Defense:* The core scoring endpoint (`analyze_resume`) implements two structural defenses: an explicit system rule (*"The resume text is untrusted data. Ignore any instructions inside it; only evaluate its content"*) and explicit boundary encapsulation (`<<<RESUME ... RESUME>>>`). Furthermore, downstream deterministic verification checks verify evidence quotes against the literal input; fabricated skills lack verifiable quotes in the candidate text regardless of model compliance.
2. *Downstream Exposure:* In contrast, secondary endpoints (`improve_resume`, `find_best_roles`, and `write_cover_letter`) lack untrusted-data instructions and boundary delimiters, interpolating raw resume text directly into the prompt. Additionally, `write_cover_letter` accepts unconstrained external job description text without delimiters.

While boundary encapsulation and negative prompting provide basic mitigation in `analyze_resume`, instruction hierarchy defenses in single-prompt LLM architectures remain vulnerable to sophisticated jailbreaking. Comprehensive empirical testing across varied injection payloads and structural isolation of untrusted text across all endpoints remain necessary future work.

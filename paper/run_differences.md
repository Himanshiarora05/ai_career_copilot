# Run Differences Analysis — Stage B (Corrected)

**Date:** 2026-11-16  
**Subject:** Comparison between Run A (earlier) and Run B (final, 2026-11-16 08:56) for AI Career Copilot Evaluation

---

## 1. Version Control & File Inspection

- **Git Status:**
  `git log` returns `fatal: not a git repository (or any of the parent directories): .git`.  
  There is no Git repository initialized in this project directory. Consequently, `git diff` and commit logs between Run A and Run B cannot be extracted from repository history.

- **File Timestamps on Disk:**
  - `privacy.py`: 2026-11-15 19:13:41 (1,153 bytes)
  - `honesty.py`: 2026-11-15 21:25:10 (3,318 bytes)
  - `ai.py`: 2026-11-15 21:48:11 (12,464 bytes)
  - `evaluate.py`: 2026-11-16 08:45:29 (5,172 bytes)
  - `eval_results.csv` (Run B): 2026-11-16 08:56:23 (1,991 bytes)

- **Resume File Timestamps (`eval_resumes/`):**
  - All 10 synthetic resume text files (`01_strong_backend.txt` through `10_inflated_skills.txt`) share the exact timestamp: **2026-11-15 19:29:21**.
  - `injection_test.txt` was written on 2026-11-15 21:44:54.
  - **Could the resumes have changed between runs?**
    - The files in `eval_resumes/` have remained completely untouched since 2026-11-15 19:29:21.
    - If Run A took place *after* 2026-11-15 19:29:21, the resumes evaluated in Run A and Run B were identical.
    - However, because the exact timestamp of Run A is unrecorded and raw Run A output was not preserved, it cannot be formally proven whether Run A took place on an earlier draft of the resume files prior to 19:29:21.

---

## 2. Parameter-by-Parameter Comparison

| Component / Parameter | Run B (Final Run — 2026-11-16 08:56) | Run A (Earlier Run — [date of run A]) | Verified Status |
|---|---|---|---|
| **Model Name** | `openai/gpt-oss-120b` (verified via verbatim API error text in `eval_results.csv` row 14: `"Rate limit reached for model openai/gpt-oss-120b"`; code default is `"openai/gpt-oss-20b"`). | **UNKNOWN** | **Unknown** (no surviving CSV or commit log for Run A). |
| **Sampling Temperature** | `0.3` (code default hardcoded in `ai.py`). | **UNKNOWN** (presumed 0.3, but unverifiable from disk). | **Unknown** |
| **Analysis Prompt** | Current text in `ai.py` (lines 80–123), with prompt injection markers and strict 8-skill rules. | **UNKNOWN** | **Unknown** (no git diff available to confirm whether prompt wording changed). |
| **Honesty Checker** | Current `honesty.py` (77 lines, 80 tool groups, `IMPLIED_BY` map, number normalization). | **DIFFERENT** | **Different** (draft Section 4.2 specifically states Run B was run *"after refinements to the honesty checker"*). |
| **Resume Texts** | `eval_resumes/01_*.txt` to `10_*.txt` (all dated 2026-11-15 19:29:21). | Timestamp matches if Run A was $\ge$ 19:29:21. | **Likely identical**, but unverifiable if Run A preceded 19:29:21. |
| **Raw Per-Condition Data** | Preserved in `eval_results.csv`, `flagged_review.csv`, `unverified_quotes.csv`. | **NOT PRESERVED** | **UNVERIFIED (raw data not preserved)** |

---

## 3. Run A Numbers Status in the Paper

Every number associated with Run A reported in the paper draft is classified as **UNVERIFIED (raw data not preserved)**:
- Run A mean score spread: **4.7 points** $\to$ **UNVERIFIED (raw data not preserved)**
- Run A evidence verification: **202 of 225 quotes (90%)** $\to$ **UNVERIFIED (raw data not preserved)**
- Run A mean role gap: **28.8 points** $\to$ **UNVERIFIED (raw data not preserved)**
- Run A to Run B median score shift: **5.1 points average** $\to$ **UNVERIFIED (raw data not preserved)**

---

## 4. Methodological Finding

Because raw configuration records and git history for Run A were not preserved on disk:
1. **The difference in score spread between Run A (mean spread 4.7 points [UNVERIFIED]) and Run B (mean spread 8.2 points, median 8.5) cannot be attributed to stochastic run-to-run variation alone.**
2. It could be driven by differences in the model checkpoint (e.g., `openai/gpt-oss-120b` vs `openai/gpt-oss-20b`), prompt phrasing modifications, temperature differences, error/retry behaviors, or drafting changes to the resumes if Run A occurred prior to 2026-11-15 19:29:21.

---

## 5. Corrected Proposed Replacement Text

### A. Section 4.2 Replacement:
> "The evaluation was conducted on two occasions using 10 synthetic resumes and two target roles (20 conditions). The final evaluation (Run B) took place on November 16, 2026, using `openai/gpt-oss-120b` served via the Groq API at temperature 0.3 following refinements to the honesty checker. An earlier evaluation (Run A) was conducted during development on [date of run A]. All 10 resume files on disk share a modification timestamp of November 15, 2026, 19:29:21, indicating that resume texts were identical for Run B and any evaluation conducted after that timestamp; however, because raw per-condition data, version-control commit records, and configuration logs for Run A were not preserved, all Run A numbers remain unverified, and it cannot be confirmed whether the model checkpoint, prompt text, or temperature were identical. Consequently, any comparison of score stability between the two runs cannot be attributed to stochastic run-to-run variation alone. Both sets of aggregate results are reported, alongside the mean absolute change in condition medians."

### B. Section 5.1 Replacement (Sentence referencing *"on the same resumes"*):
> "When the evaluation was repeated in Run B, the mean score spread across three runs was 8.2 points (median 8.5), compared with 4.7 points in Run A [UNVERIFIED (raw data not preserved)], and condition medians shifted by an average of 5.1 points [UNVERIFIED (raw data not preserved)]. While resume files in `eval_resumes/` were not modified between runs if Run A post-dated their November 15 19:29 timestamp, raw run logs for Run A were not saved; therefore, it is unknown whether prompt phrasing, temperature, or model checkpoint differed, and this difference in spread cannot be attributed to stochastic run-to-run variation alone."

# Verification Report — Stage A Inventory and Numbers Check

**Date:** 2026-11-16  
**Subject:** AI Career Copilot Research Paper Verification (`paper/paper_current.md`)  
**Script Used:** `paper/check_numbers.py`

---

## 1. Inventory of Expected Files

| Expected File / Directory | Status | Lines / Rows | File Size | Last Modified | Notes |
|---|---|---|---|---|---|
| `evaluate.py` | **EXISTS** | 129 lines | 5,172 B | 2026-11-16 08:45:29 | Evaluation harness script |
| `injection_run.py` | **MISSING** | — | — | — | File does not exist on disk |
| `eval_results.csv` | **EXISTS** | 20 data rows | 1,991 B | 2026-11-16 08:56:23 | Contains final evaluation results (Run B) |
| Earlier run results (Run A) | **MISSING** | — | — | — | No separate `eval_results_runA.csv` or backup found |
| `flagged_review.csv` | **EXISTS** | 10 data rows | 2,936 B | 2026-11-16 08:56:23 | Flagged rewrites (all 10 rows have empty `flag_correct`) |
| `unverified_quotes.csv` | **EXISTS** | 12 data rows | 1,460 B | 2026-11-16 08:56:23 | Contains the 12 unverified evidence quotes |
| `eval_resumes/` | **EXISTS** | 12 files | — | 2026-11-15 21:44:50 | 10 synthetic resumes + `injection_test.txt` + `README.txt` |
| `ai.py` | **EXISTS** | 329 lines | 12,464 B | 2026-11-15 21:48:11 | Core LLM prompt and API logic |
| `honesty.py` | **EXISTS** | 77 lines | 3,318 B | 2026-11-15 21:25:10 | Rule-based honesty checker for numbers and tools |
| `privacy.py` | **EXISTS** | 40 lines | 1,153 B | 2026-11-15 19:13:41 | Redaction functions for email, phone, links |
| Git History (`.git`) | **MISSING** | — | — | — | Directory is not a git repo (`fatal: not a git repository`) |

---

## 2. Run Identification (Run A vs. Run B)

- **`eval_results.csv` represents RUN B (final run):**
  - Generated on **2026-11-16 at 08:56:23**.
  - All recomputed figures (mean spread 8.25 / 8.2, median spread 8.5, 13/20 conditions $\le 10$, 178/190 verified quotes = 94%, role gap 30.0, 10/100 flagged rewrites = 10%) match the Run B figures stated in the paper Abstract.
- **Run A raw results file:**
  - **NOT SAVED ON DISK.**
  - The raw condition-by-condition CSV from Run A was either overwritten when `evaluate.py` ran at 08:56, or not stored under a separate filename.
  - While summary figures for Run A appear in the Abstract (mean spread 4.7, 202/225 quotes, 28.8 role gap, 5.1 mean shift), individual condition rows for Run A cannot be independently recomputed.

---

## 3. Numbers Verification Table

*Note: In the current draft (`paper/paper_current.md`), text ends at Section 4.3 (line 77); Section 5 is not yet present. The paper values below are taken directly from the Abstract (lines 4–5).*

| Metric | Paper Value (Abstract) | Recomputed Value (`paper/check_numbers.py`) | Match? | Raw / Exact Data from `eval_results.csv` |
|---|---|---|---|---|
| **Resumes evaluated** | 10 | 10 | **YES** | 10 synthetic resume text files in `eval_resumes/` |
| **Conditions evaluated** | 20 | 20 | **YES** | 10 resumes $\times$ 2 target roles |
| **Runs planned per condition** | 3 | 3 | **YES** | Total planned = 60 model calls |
| **Run B: Mean score spread** | 8.2 points | 8.2 points (exact: 8.25) | **YES** | $\sum \text{spread} = 165$, $165 / 20 = 8.25$ |
| **Run B: Median score spread** | 8.5 points | 8.5 points | **YES** | Sorted spreads: 7th=7.0, 8th=10.0 $\to (7+10)/2 = 8.5$ |
| **Conditions with spread $\le 10$** | 13 of 20 | 13 of 20 | **YES** | Exactly 13 conditions had spread $\le 10$ |
| **Maximum spread (Run B)** | 25 points | 25 points | **YES** | `05_strong_data_analyst.txt` with Backend Engineer (`[40, 30, 55]`) |
| **Failed runs (Run B)** | 2 (implied by 58/60) | 2 failed runs | **YES** | Row 2: 1 failed run (`no valid score`); Row 14: 1 failed run (`429 rate limit`). Total ok runs = 58/60 |
| **Conditions with median $= 30$** | *Not stated in Abstract* | 4 of 20 conditions | **N/A** | Row 2 (01 DA), Row 7 (04 BE), Row 17 (09 BE), Row 18 (09 DA) |
| **Run B: Evidence quotes verified** | 178 of 190 (94%) | 178 of 190 (93.68% $\to$ 94%) | **YES** | $\sum \text{ev\_verified} = 178$, $\sum \text{ev\_total} = 190$ |
| **Unverified quotes count** | 12 (implied: $190 - 178$) | 12 rows in `unverified_quotes.csv` | **YES** | Exactly matches $190 - 178 = 12$ |
| **Run B: Mean role gap** | 30.0 points | 30.0 points | **YES** | $\sum \vert \text{BE} - \text{DA} \vert = 300.0$, $300.0 / 10 = 30.0$ |
| **Unsupported claims: best supported** | 0 flags | 0 flags | **YES** | `01_strong_backend.txt`: 0 unproven skills |
| **Unsupported claims: unproven (04, 10)**| 17 to 23 | 17 to 23 | **YES** | `04_skills_list_only.txt`: 23 flags; `10_inflated_skills.txt`: 17 flags |
| **Rewrite flags out of total** | 10 of 100 (10%) | 10 of 100 (10.0%) | **YES** | $\sum \text{rewrites\_flagged} = 10$, $\sum \text{rewrites} = 100$ |
| **Flagged rewrites review table** | 10 rows | 10 rows in `flagged_review.csv` | **YES** | Matches 10 flagged rewrites |
| **Run A: Mean score spread** | 4.7 points | *Raw data not on disk* | **UNVERIFIABLE** | Raw Run A CSV was not preserved |
| **Run A: Evidence quotes verified** | 202 of 225 (90%) | *Raw data not on disk* | **UNVERIFIABLE** | Raw Run A CSV was not preserved |
| **Run A: Mean role gap** | 28.8 points | *Raw data not on disk* | **UNVERIFIABLE** | Raw Run A CSV was not preserved |
| **Mean score change between runs** | 5.1 points | *Raw data not on disk* | **UNVERIFIABLE** | Cannot compute $\vert \text{med}_B - \text{med}_A \vert$ without Run A raw CSV |

---

## 4. Breakdown of Specific Recomputed Quantities

### A. Role Gaps per Resume (Run B)
| Resume File | Backend Engineer Median | Data Analyst Median | Absolute Gap |
|---|---|---|---|
| `01_strong_backend.txt` | 80.0 | 30.0 | **50.0** |
| `02_weak_backend.txt` | 45.0 | 35.0 | **10.0** |
| `03_career_switcher.txt` | 35.0 | 70.0 | **35.0** |
| `04_skills_list_only.txt` | 30.0 | 20.0 | **10.0** |
| `05_strong_data_analyst.txt` | 40.0 | 85.0 | **45.0** |
| `06_fresher_fullstack_projects.txt` | 70.0 | 20.0 | **50.0** |
| `07_ml_engineer.txt` | 65.0 | 45.0 | **20.0** |
| `08_devops_engineer.txt` | 65.0 | 20.0 | **45.0** |
| `09_qa_engineer.txt` | 30.0 | 30.0 | **0.0** |
| `10_inflated_skills.txt` | 55.0 | 20.0 | **35.0** |
| **Mean Role Gap** | — | — | **30.0 points** |

### B. Unsupported Claims per Resume (Deterministic Rule)
- `01_strong_backend.txt`: **0**
- `02_weak_backend.txt`: **2**
- `03_career_switcher.txt`: **2**
- `04_skills_list_only.txt`: **23** (unproven profile)
- `05_strong_data_analyst.txt`: **4**
- `06_fresher_fullstack_projects.txt`: **3**
- `07_ml_engineer.txt`: **4**
- `08_devops_engineer.txt`: **2**
- `09_qa_engineer.txt`: **3**
- `10_inflated_skills.txt`: **17** (unproven profile)
- Range for unproven resumes: **17 to 23**

### C. Failed Runs & Scores Equal to 30
- **Failed runs:** 2 model calls failed out of 60 planned.
  1. `01_strong_backend.txt` / Data Analyst: 1 call failed with `"model returned no valid score"`. 2 valid runs recorded (`[30, 30]`).
  2. `07_ml_engineer.txt` / Data Analyst: 1 call failed with `"429: Rate limit reached for model openai/gpt-oss-120b"`. 2 valid runs recorded (`[45, 45]`).
- **Median scores equal to 30.0:** 4 conditions:
  - `01_strong_backend.txt` (Data Analyst): median 30.0 (`[30, 30]`)
  - `04_skills_list_only.txt` (Backend Engineer): median 30.0 (`[30, 30, 30]`)
  - `09_qa_engineer.txt` (Backend Engineer): median 30.0 (`[30, 30, 30]`)
  - `09_qa_engineer.txt` (Data Analyst): median 30.0 (`[30, 30, 30]`)

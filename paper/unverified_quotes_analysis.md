# Unverified Quotes Analysis & Section 5.2 / Discussion / Limitations Draft — Stage C

**Date:** 2026-11-16  
**Subject:** Classification of Unverified Evidence Quotes in Run B (`unverified_quotes.csv`)  
**Script Used:** `paper/classify_quotes.py`  
**Output Data:** `paper/unverified_quotes_classified.csv`

---

## 1. Classification Rule & Configured Thresholds

The deterministic classification algorithm categorizes each unverified quote into one of three classes:
1. **Formatting:** The quote is identical to an existing resume span after lowercasing, removing punctuation, and normalising unicode and whitespace.
2. **Near-copy:** Not formatting, but achieves:
   - a `difflib.SequenceMatcher` similarity ratio $\ge 0.85$ with the closest span of the resume, **OR**
   - a share of words appearing in the same order (longest common subsequence of words) $\ge 0.80$.
3. **Paraphrase:** Everything else (similarity $< 0.85$ and word order share $< 0.80$).

> **Threshold Note:** The thresholds ($\ge 0.85$ difflib ratio and $\ge 0.80$ word-order share) were chosen by judgment to distinguish faithful elisions from heavy truncations or loose paraphrases.

---

## 2. Classification Results (12 Rows Total)

Total rows in `unverified_quotes.csv`: **12** (matches $190 - 178 = 12$).

| # | Resume File | Target Goal | Quote | Closest Resume Span | Sim Ratio | Word Share | Assigned Class |
|---|---|---|---|---|---|---|---|
| 1 | `01_strong_backend.txt` | Backend Engineer | `Reduced average API latency ... by adding Redis caching and query indexing in PostgreSQL.` | `Reduced average API latency from 420 ms to 180 ms by adding Redis caching and query indexing in PostgreSQL.` | 0.88 | 1.00 | **near-copy** |
| 2 | `01_strong_backend.txt` | Backend Engineer | `Reduced average API latency ... by adding Redis caching and query indexing in PostgreSQL.` | `Reduced average API latency from 420 ms to 180 ms by adding Redis caching and query indexing in PostgreSQL.` | 0.88 | 1.00 | **near-copy** |
| 3 | `01_strong_backend.txt` | Data Analyst | `Reduced average API latency ... query indexing in PostgreSQL.` | `Redis caching and query indexing in PostgreSQL.` | 0.71 | 0.50 | **paraphrase** |
| 4 | `01_strong_backend.txt` | Data Analyst | `Reduced average API latency ... by adding Redis caching and query indexing in PostgreSQL.` | `Reduced average API latency from 420 ms to 180 ms by adding Redis caching and query indexing in PostgreSQL.` | 0.88 | 1.00 | **near-copy** |
| 5 | `06_fresher_fullstack_projects.txt` | Backend Engineer | `Campus Events App ... MongoDB` | `Campus Events App (Jan 2025 - Apr 2025) - React, Node.js, Express, MongoDB` | 0.83 | 0.75 | **paraphrase** |
| 6 | `06_fresher_fullstack_projects.txt` | Backend Engineer | `Campus Events App (Jan 2025 - Apr 2025) - ... MongoDB` | `Campus Events App (Jan 2025 - Apr 2025) - React, Node.js, Express, MongoDB` | 0.80 | 1.00 | **near-copy** |
| 7 | `07_ml_engineer.txt` | Data Analyst | `SKILLS ... SQL` | `SKILLS: Python, PyTorch, scikit-learn, TensorFlow, SQL, Docker, Git` | 0.75 | 0.50 | **paraphrase** |
| 8 | `07_ml_engineer.txt` | Data Analyst | `SKILLS ... scikit-learn` | `SKILLS: Python, PyTorch, scikit-learn, TensorFlow, SQL, Docker, Git` | 0.71 | 1.00 | **near-copy** |
| 9 | `07_ml_engineer.txt` | Data Analyst | `SKILLS ... SQL ...` | `SKILLS: Python, PyTorch, scikit-learn, TensorFlow, SQL, Docker, Git` | 0.75 | 0.50 | **paraphrase** |
| 10 | `08_devops_engineer.txt` | Backend Engineer | `Moved 14 services ... on AWS EKS` | `Moved 14 services from virtual machines to Kubernetes on AWS EKS, cutting cloud hosting spend by 22%.` | 0.61 | 1.00 | **near-copy** |
| 11 | `08_devops_engineer.txt` | Backend Engineer | `Moved 14 services ... to Kubernetes on AWS EKS` | `Moved 14 services from virtual machines to Kubernetes on AWS EKS, cutting cloud hosting spend by 22%.` | 0.79 | 1.00 | **near-copy** |
| 12 | `08_devops_engineer.txt` | Backend Engineer | `Moved 14 services ... on AWS EKS` | `Moved 14 services from virtual machines to Kubernetes on AWS EKS, cutting cloud hosting spend by 22%.` | 0.61 | 1.00 | **near-copy** |

### Summary Counts
- **Formatting:** **0** (0%)
- **Near-copy:** **8** (66.7%)
- **Paraphrase / Heavy Truncation:** **4** (33.3%)
- **Total Unverified Quotes:** **12** ($12 = 190 - 178$)

---

## 3. Draft Replacement Text

### A. Section 5.2 (Evidence Quote Verification & Error Analysis)
> "In Run B, 178 of 190 evidence quotes (93.7%, reported as 94%) were verified as exact verbatim substrings of the candidate’s resume. The remaining 12 quotes failed exact substring matching. To understand these failures, we classified the 12 unverified quotes using a deterministic rule with thresholds chosen by judgment: *formatting* (identical after normalization and punctuation removal), *near-copy* (difflib similarity ratio $\ge 0.85$ or word order share $\ge 0.80$ against the closest resume span), and *paraphrase* (all other cases). 
> 
> None of the 12 quotes were mere formatting variations (0 formatting). Instead, 8 of the 12 (67%) were classified as near-copies where the model introduced ellipsis markers (`...`) to elide intermediate clauses while preserving the surrounding words in exact order (for example, quoting *'Reduced average API latency ... by adding Redis caching and query indexing in PostgreSQL'* in place of the full sentence *'Reduced average API latency from 420 ms to 180 ms by adding Redis caching and query indexing in PostgreSQL'*). The remaining 4 quotes (33%) were classified as paraphrases or heavy truncations where the model bridged distant tokens with ellipses (such as *'SKILLS ... SQL'*). In no case did the model invent an entirely fabricated employer or project title; all unverified quotes stemmed from elision rather than external hallucination."

### B. Matching Text for Section 6 (Discussion)
> "The finding that 94% of evidence quotes in Run B were exact verbatim matches demonstrates that prompt-based grounding can enforce attribution without complex retrieval infrastructure. However, our error analysis in Section 5.2 reveals a limitation of strict substring verification: all 12 unverified quotes were rejected not because the model invented facts, but because it inserted ellipsis markers (`...`) to condense lengthy sentences. The model frequently omitted specific metrics (e.g. *'from 420 ms to 180 ms'*) to keep its evidence concise. While strict substring matching prevents hallucinated evidence, it penalizes benign grammatical compression unless the verifier explicitly handles token skipping."

### C. Matching Text for Section 7 (Limitations)
> "Third, our post-hoc classification of the 12 unverified quotes into near-copies (8 quotes) and paraphrases (4 quotes) relied on deterministic thresholds ($\ge 0.85$ difflib similarity ratio and $\ge 0.80$ word-order share) that were chosen by author judgment rather than calibrated against human annotations. While inspecting the 12 quotes confirmed that all 8 near-copies were faithful elisions containing ellipses, a larger evaluation across diverse resumes would require formal human validation. Furthermore, verifying that an evidence quote exists in the resume does not guarantee semantic relevance; a model could quote a line mentioning Python to support a claim of advanced data engineering even if the line merely describes basic coursework."

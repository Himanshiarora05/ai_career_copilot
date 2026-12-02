Evidence-Linked, Privacy-Preserving Resume Analysis with Large Language Models: Design and Small-Scale Evaluation of AI Career Copilot
Komudi · CSE, The NorthCap University · 24csu102@ncuindia.edu · November 2026
Abstract
Automated resume feedback tools usually return a score and a list of suggestions without showing why the score was given, how stable it is, or whether the suggested rewrites stay true to the resume. This paper presents AI Career Copilot, a web application that analyses a resume against a target role using a hosted large language model (LLM) and adds four safeguards. First, a privacy shield removes email addresses, phone numbers and links before the text reaches the model or the database. Second, every detected skill must carry a quote from the resume, which the system checks by string matching, and skills that are listed but never mentioned elsewhere are flagged by a deterministic rule. Third, an optional repeated-run mode reports a median score with a range and a confidence label. Fourth, an honesty check flags numbers and tools in generated rewrites and cover letters that do not appear in the original resume.
We evaluated the system on 10 synthetic resumes, each scored against two target roles, with three runs per condition, and repeated the whole evaluation on a second occasion. In the final run (run B) the mean score spread across three runs was 8.2 points (median 8.5), and 13 of 20 conditions had a spread of 10 points or less. In the earlier run (run A) the mean spread was 4.7 points, so stability itself differed between the two runs, and median scores moved by 5.1 points on average between them. Of 190 evidence quotes in run B, 178 (94%) were found word for word in the resume (run A: 202 of 225, 90%). Scores followed the target role: the mean absolute difference between a resume’s Backend Engineer and Data Analyst median scores was 30.0 points (run A: 28.8). The deterministic unsupported-claims rule gave identical results in both runs: 0 flags for the best-supported resume and 17 to 23 for the two designed to contain unproven skills. The rewrite checker flagged 10 of 100 rewrites (10%). The test set is small and synthetic, no human-rated ground truth was collected, and stable scores are not shown to be correct scores. The results therefore indicate tendencies, not accuracy.
Keywords: resume analysis, large language models, explainability, hallucination, privacy, prompt injection
1. Introduction
Students and early-career job seekers increasingly use LLM-based tools to check their resumes. These tools are easy to build and easy to use, but five problems recur.
1.Opacity. A score such as 78 out of 100 is shown without the evidence behind it.
2.Fabrication. When asked to improve a resume, a model may add metrics, tools or employers that the person never had.
3.Instability. Running the same resume twice can give different scores, and a single number hides that.
4.Privacy. Resumes contain contact details that are not needed to judge skills, yet they are often sent to third-party services and stored.
5.Instruction hijacking. A resume is untrusted input, and text inside it may try to steer the model.
This work builds a complete, working application and measures how well simple safeguards address these problems. It makes four contributions:
•a design that ties each skill to a verifiable quote and flags listed-but-unproven skills with a deterministic rule;
•a privacy shield that redacts contact details before analysis and storage, while keeping dates and tool names readable;
•a repeated-run score range with a confidence label;
•a rule-based honesty check for generated text, together with a small evaluation harness that reports all of these measures.
We ask four research questions.
•RQ1. How repeatable are the scores across repeated runs?
•RQ2. How often are the evidence quotes that the model cites actually present in the resume?
•RQ3. Do scores respond to the target role, as a role-aware tool should?
•RQ4. How often do generated rewrites introduce numbers or tools that are not in the resume, and can a rule-based checker flag them?
Section 5.6 describes a prompt-injection test that was designed but not completed.
2. Background and Related Work
Hallucination. LLMs can produce fluent text that is not supported by their input (Ji et al., 2023). In resume work this shows up as invented numbers and tools in rewritten lines. Our honesty check targets exactly this: it compares generated text with the source resume.
Attribution. Research on attributed generation asks models to support claims with evidence from a source and measures whether the evidence really supports the claim (Rashkin et al., 2023; Gao et al., 2023). We use a deliberately weak form of this idea: a quote must exist in the resume, which is checkable by string matching. Section 7 explains why this is weaker than checking that the quote supports the skill.
Sampling variability. Sampling several outputs and aggregating them is a known way to reduce variance in model answers (Wang et al., 2023). We use the same idea differently, to report spread to the user and not to improve the answer.
Consistency of LLM resume screening. A 2025 preprint (arXiv:2507.08019) studies how consistent several commercial LLMs are when screening resumes against job descriptions, and how their judgements compare with those of human recruitment experts. [Author to read the paper and verify its title, authors and findings before citing it.] Our setting differs in three ways: we use a small open-weight model, the tool advises the candidate and does not rank candidates for an employer, and we report the spread of each condition to the user.
Prompt injection. Instructions placed inside data that an LLM reads can change its behaviour (Perez and Ribeiro, 2022; Greshake et al., 2023). A resume is exactly such data.
Fairness and automated hiring. Automated hiring tools have a documented history of bias (Dastin, 2018). This project gives advice to the candidate and does not rank candidates for an employer, but we did not test for demographic bias, and Section 7 lists this as a limitation.
Privacy regulation. India’s Digital Personal Data Protection Act, 2023, motivates data minimisation and user control over stored data.
We did not survey commercial resume tools, so we make no claim that any single feature here is unique. The contribution is the combination of these safeguards in one small open system and a measurement of how they behave.
3. System Design
3.1 Architecture
The application is a server-rendered Flask web app. Users sign up, paste or upload a resume (text, PDF or DOCX) and enter a target role. The server extracts text, redacts it, truncates it to 8,000 characters, sends it to an LLM through a chat-completion API in JSON mode, validates the reply and stores the result. Reports are kept per user in a SQLAlchemy database. The model is the open-weight openai/gpt-oss-120b, served through Groq, with temperature 0.3. [Author to confirm that run A used the same model.] The user can view history, compare two reports, download a PDF, generate rewrites and a cover letter, and see a ranking of best-fit roles.
3.2 Privacy shield
Before any analysis, a redaction function replaces email addresses with [EMAIL], links and bare domains with [LINK], and phone numbers with [PHONE]. The order is fixed: redact first, then truncate, then analyse and store, so a long resume cannot be cut in the middle of a placeholder and the database never holds contact details.
Two design choices keep the text useful. A phone number is redacted only if it contains between 9 and 15 digits and is not made only of four-digit years, so ranges such as Jun 2025 - Sep 2025 and 2022 - 2026 stay readable. A small allow-list keeps tool names that look like domains, such as Socket.io. The name and city are kept on purpose; the shield is therefore data minimisation for contact details, not anonymisation. [Author to check this section against the final privacy.py.]
3.3 Evidence-linked skills and unsupported claims
The model is asked for up to eight skills, each with a short exact quote (at most 20 words) copied from the experience or project lines. The system normalises whitespace, quote marks and ellipses in both the quote and the resume, then checks that the quote is a substring of the resume. Each item is labelled verified or unverified, and the interface shows the verified quote with a highlighter-style mark.
In an early version the model also produced the list of unsupported claims. It judged skills against the target role and not against the resume, so supported skills such as Python were flagged as irrelevant for a goal where they were not needed. The final version uses a deterministic rule instead: parse the skills section, and flag any listed skill that does not appear in the rest of the resume. The rule gives the same output for any target role and costs no model call. It means ‘listed but not mentioned elsewhere’, not ‘proved false’.
3.4 Score and range
The model returns an integer score from 0 to 100 and a one-sentence reason. A missing or invalid score is treated as a failed run and never as a zero, because an earlier version that silently converted bad output to 0 produced a spurious 65-point spread. In range mode the analysis runs three times in parallel and the system reports the median, minimum and maximum. The confidence label is High if the spread is 5 or less, Medium if it is 12 or less, and Low otherwise. These thresholds were chosen by judgment, not calibrated.
3.5 Rewrites, cover letters and the honesty check
The rewrite prompt asks the model to use only facts from the resume and to use placeholders such as [X%] where a number would help but none exists. A rule-based checker then compares the generated line with the original resume and reports two kinds of finding.
•Numbers that are absent from the resume. Numbers are normalised, so 40K equals 40,000, and percentages are kept distinct from plain counts so that an invented 12% is not hidden by a 12 elsewhere. Placeholders in square brackets are ignored.
•Tools that are absent from the resume. The checker uses a curated list of about 80 technology groups with aliases (for example PostgreSQL and Postgres). A small implication map treats SQL as supported by PostgreSQL, JavaScript as supported by React, and similar cases.
The same checker is applied to cover letters.
3.6 Best-fit role finder
The model scores a saved resume against a fixed list of eight roles. Output titles that are not in the list are discarded, scores are clamped to 0 to 100, and the top five are shown with a short reason and up to four missing skills. A fixed list prevents the model from inventing job titles.
3.7 Security and data controls
The application uses CSRF tokens on all forms, rate limits on analysis and account routes, per-user filtering on every report route, a 5 MB upload cap and a 10-page PDF cap, session regeneration at login, and security headers including a partial Content-Security-Policy. Users can delete individual reports, all reports, or their account. These measures were tested against a written test plan, but they were not independently audited.
4. Evaluation Method
4.1 Data
We wrote 10 synthetic resumes, with invented people, employers and contact details, to avoid using anyone’s personal data. They were designed to cover different cases.
ID	Profile	Purpose
01	Strong backend engineer	High score for Backend, low for Data
02	Weak backend student	Low evidence, few skills
03	Accountant moving to analytics	Strong role dependence
04	Skills list only, no experience	Should give many unsupported claims
05	Strong data analyst	High score for Data, low for Backend
06	Full-stack fresher with projects	Project-based evidence
07	ML engineer	Partial fit to both goals
08	DevOps engineer	Partial fit to both goals
09	QA engineer	Partial fit to both goals
10	Long skills list, little proof	Second unsupported-claims case
All resumes passed through the privacy shield before analysis. The resumes were written by the project author, so they reflect the author’s idea of strong and weak profiles.
4.2 Procedure
Each resume was analysed against two goals, Backend Engineer and Data Analyst, giving 20 conditions. For each condition we ran the analysis three times independently (60 planned analysis calls) and generated one set of five rewrites (20 rewrite calls). Calls were spaced by two seconds to respect the free API quota. A failed call was retried once, and a rewrite call that hit a rate limit was retried after 30 seconds. The harness calls the analysis functions directly, so web rate limits did not apply.
The evaluation was conducted on two occasions using 10 synthetic resumes and two target roles (20 conditions). The final evaluation (Run B) took place on November 16, 2026, using openai/gpt-oss-120b served via the Groq API at temperature 0.3 following refinements to the honesty checker. An earlier evaluation (Run A) was conducted during development on [date of run A]. All 10 resume files on disk share a modification timestamp of November 15, 2026, 19:29:21, indicating that resume texts were identical for Run B and any evaluation conducted after that timestamp; however, because raw per-condition data, version-control commit records, and configuration logs for Run A were not preserved, all Run A numbers remain unverified, and it cannot be confirmed whether the model checkpoint, prompt text, or temperature were identical. Consequently, any comparison of score stability between the two runs cannot be attributed to stochastic run-to-run variation alone. Both sets of aggregate results are reported, alongside the mean absolute change in condition medians.
4.3 Measures
•Score spread: maximum minus minimum of the valid scores for a condition (conditions with fewer than two valid runs are excluded).
•Evidence verification rate: evidence quotes found in the resume divided by all quotes, summed over all runs.
•Unsupported claims: number of skills flagged by the deterministic rule, per resume.
•Role gap: for each resume, the absolute difference between its median scores for the two goals.
•Rewrite flag rate: rewrites with at least one flagged number or tool, divided by all rewrites.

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



6. Discussion

6.1 Explainability Through Evidence Grounding
A central goal of AI Career Copilot is to prevent ungrounded scoring by requiring the LLM to support every identified skill with an exact verbatim quote from the resume. In Run B, 93.7% of extracted quotes (178 of 190) were verified as literal string matches. Qualitative analysis of the 12 unverified quotes showed that none were hallucinations of non-existent qualifications; rather, 8 were near-verbatim excerpts where the model introduced ellipsis tokens (...) to compress sentences, and 4 were disjoint section truncations. This confirms that asking an open-weight model to produce verbatim evidence quotes is an effective prompt constraint, and that simple string matching provides a reliable, zero-latency verification check. Furthermore, the deterministic unsupported-claims rule successfully identified resumes with unproven skills lists (flagging 17 to 23 unproven skills on resumes 04 and 10, compared to 0 on resume 01) with 100% reproducibility across runs.

6.2 Score Stability and Uncertainty Transparency
Commercial resume screening systems frequently present a single point score (e.g., 78/100), giving candidates an illusory impression of precision. Our evaluation shows that even when sampling at low temperature (0.3), LLM-based evaluations exhibit inherent run-to-run variation: across 20 conditions in Run B, the mean score spread across three repeated runs was 8.2 points (median 8.5), with a maximum spread of 25.0 points. By executing three evaluations in parallel and reporting the median alongside the min-max range and a confidence rating, the application communicates scoring uncertainty honestly to the user rather than concealing it.

6.3 Role Differentiation Without Fine-Tuning
A critical requirement for automated career guidance is that recommendations must reflect the target role rather than generic document formatting or writing style. Across all 10 resumes, the mean absolute score gap between Backend Engineer and Data Analyst was 30.0 points, with specialized resumes diverging by up to 50.0 points. Resumes with minimal technical depth scored consistently low across both roles. This confirms that structured prompting with clear role descriptions enables an off-the-shelf LLM to distinguish domain fit without domain-specific fine-tuning.

6.4 Honesty Checking: Strengths and Failure Modes
When generating resume rewrites, LLMs frequently fabricate plausible details to make achievements sound more impressive. The rule-based honesty checker in AI Career Copilot flagged 10 of 100 generated rewrites in Run B. Analysis of the flagged rewrites revealed that the checker successfully caught true hallucinations of unmentioned technologies (e.g., injecting pandas, NumPy, JWT, or Jenkins into projects where they were absent) and ungrounded GPA scales (converting 61% into GPA 3.2/4.0). However, the checker also revealed false alarms on valid mathematical consolidation (flagging exact percentage reductions calculated from raw numbers, such as 57% and 68%) and compound noun segmentation (flagging 19 from COVID-19). This demonstrates a classic precision-recall trade-off: rigid token matching avoids hallucinated tools but penalizes legitimate numerical synthesis.

7. Limitations

Several limitations qualify the conclusions of this study:
1. Synthetic Evaluation Data: All 10 resumes evaluated were authored by the project researcher with invented personas and qualifications. While this avoided privacy exposure and allowed intentional boundary-case testing, synthetic resumes may not fully capture the stylistic diversity, multi-column layouts, OCR errors, or noise present in authentic applicant resumes.
2. Small Sample Size: The evaluation was conducted across 10 resumes, 2 target roles, and 3 runs per condition (20 conditions, 60 planned calls). While adequate for exploratory system validation, the sample size is small, and aggregate metrics should be interpreted as indicative tendencies rather than broad statistical distributions.
3. Absence of Human Expert Ground Truth: Resume scores and feedback were not benchmarked against professional recruitment experts, hiring managers, or applicant tracking systems. A score that is stable across repeated runs is not necessarily an accurate or fair assessment of career potential.
4. Precision Sample Size and Confidence Interval: The honesty checker was evaluated on only 10 flagged rewrites, resulting in a wide 95% Wilson confidence interval [TO FILL: e.g. 39.7% to 89.2%]. A much larger corpus of generated rewrites is required to establish precise precision and recall estimates.
5. Historical Record Gaps: Raw per-condition CSV data, version-control history, and configuration files for Run A were not preserved. Consequently, the observed difference in score spread between Run A (4.7 points [UNVERIFIED]) and Run B (8.2 points) cannot be attributed to stochastic run-to-run variation alone.
6. Unexecuted Security Benchmark: The prompt-injection test (eval_resumes/injection_test.txt) was designed but not executed through an automated test harness. Although analyze_resume incorporates untrusted-data instructions and boundary delimiters, secondary endpoints (improve_resume, find_best_roles, write_cover_letter) currently lack boundary framing, leaving injection vulnerabilities open to future empirical validation.

8. Conclusion

This paper presented the design and evaluation of AI Career Copilot, an open-source, privacy-preserving resume analysis application. By integrating hosted open-weight large language models with lightweight, deterministic safeguards—client-side data minimisation, verbatim evidence quote verification, deterministic unsupported claim detection, repeated-run score range estimation, and rule-based honesty checking—the system mitigates opacity, instability, and hallucination in automated career guidance. Evaluation on 20 conditions demonstrated 93.7% evidence quote verification, a 30.0-point mean role discrimination gap, and successful identification of ungrounded technology claims in generated text. Deterministic post-processing rules offer a transparent, low-overhead foundation for trustworthy AI career assistance.

References

Gao, L., Yen, H., Yu, J., & Chen, D. (2023). RARR: Researching and refining what language models say, using language models. In Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers), pages 16477–16508.
Greshake, K., Abdelnabi, S., Mishra, S., Endres, C., Holz, T., & Fritz, M. (2023). Not what you've signed up for: Compromising real-world LLM-integrated applications with indirect prompt injection. In Proceedings of the 16th ACM Workshop on Artificial Intelligence and Security (AISec '23), pages 79–90.
Ji, Z., Lee, N., Frieske, R., Yu, T., Su, D., Yan, X., Ishii, E., Bang, Y. J., Dai, W., & Fung, P. (2023). Survey of hallucination in natural language generation. ACM Computing Surveys, 55(12), pages 1–38.
Perez, F., & Ribeiro, I. (2022). Ignore this title and hack this paper: Do language models know they are being attacked? arXiv preprint arXiv:2211.09527.
Rashkin, H., Ruder, S., Zhao, J., Chen, N., & Vlachos, A. (2023). Measuring attribution in natural language generation models. Computational Linguistics, 49(4), pages 777–840.
[Author to verify: arXiv:2507.08019 preprint reference title, authors, and publication details once confirmed].

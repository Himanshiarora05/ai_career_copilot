import csv
import os
import re
import unicodedata
import difflib

# Thresholds as specified in user instructions:
# 1. formatting: identical after lowercasing, removing punctuation, normalising unicode and whitespace
# 2. near-copy: not formatting, but (difflib similarity ratio >= 0.85 OR share of words in same order >= 0.8)
# 3. paraphrase: everything else
SIMILARITY_RATIO_THRESHOLD = 0.85
WORD_ORDER_SHARE_THRESHOLD = 0.80

def clean_for_formatting(text):
    if not text:
        return ""
    # Unicode normalization
    t = unicodedata.normalize("NFKD", text)
    # Remove punctuation
    t = re.sub(r"[^\w\s]", "", t)
    # Lowercase & normalize whitespace
    t = re.sub(r"\s+", " ", t).strip().lower()
    return t

def clean_words(text):
    t = unicodedata.normalize("NFKD", text)
    t = re.sub(r"[^\w\s]", "", t).lower()
    return t.split()

def longest_common_subsequence(words_q, words_span):
    m, n = len(words_q), len(words_span)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if words_q[i - 1] == words_span[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]

def find_closest_span(quote, resume_text):
    """
    Search resume_text for the closest matching span of text.
    Returns (best_span, best_ratio, best_word_share).
    """
    q_clean = clean_for_formatting(quote)
    r_clean = clean_for_formatting(resume_text)

    # Check formatting match first: is normalized quote an exact substring of normalized resume?
    if q_clean and q_clean in r_clean:
        # Find corresponding span in original resume_text if possible
        return quote, 1.0, 1.0, True

    # Word-based sliding window across resume
    resume_words = resume_text.split()
    quote_words = quote.split()
    n_q = len(quote_words)
    if n_q == 0 or len(resume_words) == 0:
        return "", 0.0, 0.0, False

    best_span = ""
    best_ratio = 0.0
    best_word_share = 0.0

    q_words_clean = clean_words(quote)
    len_q_clean = max(1, len(q_words_clean))

    # Test window sizes around the quote length (from max(1, n_q - 4) to n_q + 4)
    min_window = max(1, n_q - 4)
    max_window = min(len(resume_words), n_q + 5)

    for w_size in range(min_window, max_window + 1):
        for i in range(0, len(resume_words) - w_size + 1):
            span_words = resume_words[i:i + w_size]
            span_str = " ".join(span_words)

            # 1. difflib similarity ratio on normalized strings
            ratio = difflib.SequenceMatcher(None, clean_for_formatting(quote), clean_for_formatting(span_str)).ratio()

            # 2. word order share: LCS of words in quote vs span
            span_words_clean = clean_words(span_str)
            lcs_len = longest_common_subsequence(q_words_clean, span_words_clean)
            word_share = lcs_len / len_q_clean

            # Keep best match prioritizing ratio then word share
            score = max(ratio, word_share)
            if score > max(best_ratio, best_word_share):
                best_ratio = ratio
                best_word_share = word_share
                best_span = span_str

    return best_span, best_ratio, best_word_share, False

def classify_quote(quote, resume_text):
    best_span, ratio, word_share, is_formatting = find_closest_span(quote, resume_text)
    
    if is_formatting:
        return "formatting", best_span, 1.0, 1.0
    
    sim_metric = max(ratio, word_share)
    if ratio >= SIMILARITY_RATIO_THRESHOLD or word_share >= WORD_ORDER_SHARE_THRESHOLD:
        return "near-copy", best_span, ratio, word_share
    else:
        return "paraphrase", best_span, ratio, word_share

def main():
    print("=" * 80)
    print("CLASSIFYING UNVERIFIED QUOTES (STAGE C)")
    print(f"Configured Thresholds:")
    print(f"  - formatting: identical after lowercasing, removing punctuation, normalising whitespace")
    print(f"  - near-copy: difflib ratio >= {SIMILARITY_RATIO_THRESHOLD} OR word order share >= {WORD_ORDER_SHARE_THRESHOLD}")
    print(f"  - paraphrase: all others")
    print("=" * 80)

    in_file = "unverified_quotes.csv"
    out_file = "paper/unverified_quotes_classified.csv"

    if not os.path.exists(in_file):
        print(f"Error: {in_file} does not exist.")
        return

    with open(in_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        quotes = list(reader)

    print(f"\nRead {len(quotes)} rows from {in_file}.")
    print(f"Does row count equal 12? {'YES' if len(quotes) == 12 else 'NO'}\n")

    # Load resumes cache
    resumes_cache = {}
    for r_path in glob.glob("eval_resumes/*.txt"):
        with open(r_path, "r", encoding="utf-8") as rf:
            resumes_cache[r_path] = rf.read()
            # Also normalize path formats (e.g. forward slash vs backslash)
            resumes_cache[r_path.replace("/", "\\")] = resumes_cache[r_path]
            resumes_cache[r_path.replace("\\", "/")] = resumes_cache[r_path]

    results = []
    counts = {"formatting": 0, "near-copy": 0, "paraphrase": 0}

    print(f"{'#':<3} | {'Class':<12} | {'Sim Ratio':<10} | {'Word Share':<10} | {'Quote (first 45 chars)':<45}")
    print("-" * 90)

    for i, q in enumerate(quotes):
        r_path = q["resume"]
        resume_text = resumes_cache.get(r_path, "")
        if not resume_text:
            # Try basename match
            base = os.path.basename(r_path)
            for k, v in resumes_cache.items():
                if os.path.basename(k) == base:
                    resume_text = v
                    break

        quote = q["quote"]
        cls, span, ratio, share = classify_quote(quote, resume_text)
        counts[cls] += 1
        results.append({
            "quote": quote,
            "closest_resume_text": span,
            "similarity": f"{max(ratio, share):.2f}",
            "difflib_ratio": f"{ratio:.2f}",
            "word_order_share": f"{share:.2f}",
            "class": cls
        })

        q_preview = (quote[:42] + "...") if len(quote) > 42 else quote
        print(f"{i+1:<3} | {cls:<12} | {ratio:<10.2f} | {share:<10.2f} | {q_preview:<45}")

    # Write output CSV
    fieldnames = ["quote", "closest_resume_text", "similarity", "class"]
    with open(out_file, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for res in results:
            w.writerow({
                "quote": res["quote"],
                "closest_resume_text": res["closest_resume_text"],
                "similarity": res["similarity"],
                "class": res["class"]
            })

    print("\n" + "=" * 80)
    print("CLASSIFICATION SUMMARY")
    print("=" * 80)
    print(f"Total rows classified: {len(results)} (equals 12: {len(results) == 12})")
    print(f"Counts:")
    print(f"  - formatting: {counts['formatting']}")
    print(f"  - near-copy:  {counts['near-copy']}")
    print(f"  - paraphrase: {counts['paraphrase']}")
    print(f"Output saved to: {out_file}")

if __name__ == "__main__":
    import glob
    main()

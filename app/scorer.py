"""
scorer.py — TF-IDF + Cosine Similarity Scoring Engine
Ranks resumes against a job description using NLP vectorization.
"""

import re
import math
from collections import Counter


# ── Preprocessing ──────────────────────────────────────────────────────────────

STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "up", "about", "into", "through", "is",
    "are", "was", "were", "be", "been", "being", "have", "has", "had",
    "do", "does", "did", "will", "would", "could", "should", "may", "might",
    "this", "that", "these", "those", "i", "you", "he", "she", "we", "they",
    "it", "its", "our", "your", "their", "my", "his", "her", "as", "if",
    "so", "not", "no", "can", "also", "than", "then", "there", "when",
    "what", "which", "who", "how", "all", "each", "more", "such", "other",
}


def preprocess(text: str) -> list:
    """
    Clean and tokenize text:
    - Lowercase
    - Remove punctuation (except hyphens inside words like 'scikit-learn')
    - Tokenize
    - Remove stopwords
    - Keep tokens >= 2 chars
    """
    text = text.lower()
    text = re.sub(r"[^\w\s\-]", " ", text)          # remove punctuation
    text = re.sub(r"(?<!\w)-|-(?!\w)", " ", text)    # remove standalone hyphens
    tokens = text.split()
    tokens = [t for t in tokens if t not in STOPWORDS and len(t) >= 2]
    return tokens


# ── TF-IDF Implementation ──────────────────────────────────────────────────────

def compute_tf(tokens: list) -> dict:
    """Term Frequency: count of term / total terms."""
    total = len(tokens)
    if total == 0:
        return {}
    counts = Counter(tokens)
    return {term: count / total for term, count in counts.items()}


def compute_idf(documents: list) -> dict:
    """
    Inverse Document Frequency: log(N / df) for each term.
    documents: list of token lists
    """
    N = len(documents)
    df = {}
    for tokens in documents:
        for term in set(tokens):
            df[term] = df.get(term, 0) + 1
    return {term: math.log(N / count) for term, count in df.items()}


def compute_tfidf(tf: dict, idf: dict) -> dict:
    """TF-IDF = TF * IDF for each term."""
    return {term: tf_val * idf.get(term, 0) for term, tf_val in tf.items()}


def cosine_similarity(vec_a: dict, vec_b: dict) -> float:
    """Compute cosine similarity between two TF-IDF vectors."""
    common_terms = set(vec_a.keys()) & set(vec_b.keys())
    if not common_terms:
        return 0.0

    dot_product = sum(vec_a[t] * vec_b[t] for t in common_terms)
    mag_a = math.sqrt(sum(v ** 2 for v in vec_a.values()))
    mag_b = math.sqrt(sum(v ** 2 for v in vec_b.values()))

    if mag_a == 0 or mag_b == 0:
        return 0.0

    return round(dot_product / (mag_a * mag_b), 4)


# ── Skill Gap Analysis ─────────────────────────────────────────────────────────

def extract_jd_keywords(jd_text: str) -> set:
    """Extract meaningful keyword set from job description."""
    tokens = preprocess(jd_text)
    # Keep tokens that appear ≥ 1 time (already filtered by stopwords)
    return set(tokens)


def skill_gap(resume_skills: list, jd_text: str) -> dict:
    """
    Compare resume skills against JD keywords.
    Returns matched and missing skill sets.
    """
    jd_keywords = extract_jd_keywords(jd_text.lower())
    resume_set = set(s.lower() for s in resume_skills)

    matched = resume_set & jd_keywords
    missing = jd_keywords - resume_set

    # Filter missing to only recognizable tech/skill terms (length > 3)
    missing_filtered = {t for t in missing if len(t) > 3}

    return {
        "matched": sorted(matched),
        "missing": sorted(missing_filtered)[:15],  # top 15 missing
    }


# ── Main Ranking Function ──────────────────────────────────────────────────────

def rank_resumes(parsed_resumes: list, jd_text: str) -> list:
    """
    Score and rank a list of parsed resume dicts against a job description.

    Args:
        parsed_resumes: list of dicts from parser.parse_resume()
        jd_text: raw job description string

    Returns:
        Sorted list of dicts with score, rank, and skill gap added.
    """
    if not parsed_resumes:
        return []

    # Build corpus: JD first, then each resume
    jd_tokens = preprocess(jd_text)
    resume_token_lists = [preprocess(r["raw_text"]) for r in parsed_resumes]

    all_docs = [jd_tokens] + resume_token_lists
    idf = compute_idf(all_docs)

    # JD TF-IDF vector
    jd_tf = compute_tf(jd_tokens)
    jd_tfidf = compute_tfidf(jd_tf, idf)

    results = []
    for resume, tokens in zip(parsed_resumes, resume_token_lists):
        tf = compute_tf(tokens)
        tfidf = compute_tfidf(tf, idf)
        score = cosine_similarity(jd_tfidf, tfidf)
        gap = skill_gap(resume.get("skills", []), jd_text)

        results.append({
            **resume,
            "score": score,
            "score_pct": round(score * 100, 1),
            "matched_skills": gap["matched"],
            "missing_skills": gap["missing"],
        })

    # Sort descending by score
    results.sort(key=lambda x: x["score"], reverse=True)

    # Add rank
    for i, r in enumerate(results):
        r["rank"] = i + 1

    return results

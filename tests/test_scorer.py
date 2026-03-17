"""
tests/test_scorer.py — Unit tests for scorer module
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.scorer import preprocess, compute_tf, cosine_similarity, rank_resumes
from app.parser import extract_skills, extract_email, extract_phone


# ── Scorer Tests ───────────────────────────────────────────────────────────────

def test_preprocess_removes_stopwords():
    tokens = preprocess("the quick brown fox and a dog")
    assert "the" not in tokens
    assert "and" not in tokens
    assert "a" not in tokens
    assert "quick" in tokens
    assert "fox" in tokens
    print("✓ test_preprocess_removes_stopwords")


def test_preprocess_lowercase():
    tokens = preprocess("Python MACHINE learning NLP")
    assert "python" in tokens
    assert "machine" in tokens
    print("✓ test_preprocess_lowercase")


def test_compute_tf_sums_to_one():
    tokens = ["python", "python", "nlp"]
    tf = compute_tf(tokens)
    total = sum(tf.values())
    assert abs(total - 1.0) < 1e-6
    print("✓ test_compute_tf_sums_to_one")


def test_cosine_similarity_identical():
    vec = {"python": 0.5, "nlp": 0.3, "ml": 0.2}
    score = cosine_similarity(vec, vec)
    assert abs(score - 1.0) < 1e-6
    print("✓ test_cosine_similarity_identical")


def test_cosine_similarity_orthogonal():
    vec_a = {"python": 1.0}
    vec_b = {"java": 1.0}
    score = cosine_similarity(vec_a, vec_b)
    assert score == 0.0
    print("✓ test_cosine_similarity_orthogonal")


def test_rank_resumes_sorted():
    resumes = [
        {"name": "A", "raw_text": "java spring boot web developer", "skills": ["java"]},
        {"name": "B", "raw_text": "python machine learning nlp scikit-learn pandas data science", "skills": ["python", "scikit-learn"]},
    ]
    jd = "python machine learning nlp data science"
    results = rank_resumes(resumes, jd)
    assert results[0]["name"] == "B"
    assert results[0]["rank"] == 1
    print("✓ test_rank_resumes_sorted")


# ── Parser Tests ───────────────────────────────────────────────────────────────

def test_extract_email():
    text = "Contact me at john.doe@gmail.com for more info."
    assert extract_email(text) == "john.doe@gmail.com"
    print("✓ test_extract_email")


def test_extract_email_not_found():
    assert extract_email("no email here") == "Not found"
    print("✓ test_extract_email_not_found")


def test_extract_skills():
    text = "Experienced with Python, pandas, scikit-learn and NLP techniques."
    skills = extract_skills(text)
    assert "python" in skills
    assert "pandas" in skills
    assert "scikit-learn" in skills
    print("✓ test_extract_skills")


def test_extract_phone():
    text = "Call me at +91-9876543210 anytime."
    phone = extract_phone(text)
    assert "9876543210" in phone
    print("✓ test_extract_phone")


if __name__ == "__main__":
    print("\nRunning tests...\n")
    test_preprocess_removes_stopwords()
    test_preprocess_lowercase()
    test_compute_tf_sums_to_one()
    test_cosine_similarity_identical()
    test_cosine_similarity_orthogonal()
    test_rank_resumes_sorted()
    test_extract_email()
    test_extract_email_not_found()
    test_extract_skills()
    test_extract_phone()
    print("\nAll tests passed! ✅\n")

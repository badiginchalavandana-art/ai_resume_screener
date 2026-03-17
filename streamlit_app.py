"""
streamlit_app.py — Streamlit Web Dashboard for AI Resume Screener
Run with: streamlit run streamlit_app.py
"""

import os
import sys
import tempfile
import streamlit as st
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from app.parser import parse_resume
from app.scorer import rank_resumes
from app.exporter import export_to_csv, export_to_json


# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Resume Screener",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        font-size: 2rem;
        font-weight: 700;
        color: #1a6bff;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        color: #6b7280;
        font-size: 0.95rem;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background: #f0f4ff;
        border-radius: 10px;
        padding: 1rem;
        border-left: 4px solid #1a6bff;
    }
    .rank-badge {
        font-size: 1.1rem;
        font-weight: bold;
        color: #1a6bff;
    }
    .skill-chip {
        display: inline-block;
        background: #e8f0ff;
        color: #0a3fa8;
        border-radius: 12px;
        padding: 2px 10px;
        font-size: 0.8rem;
        margin: 2px;
    }
    .missing-chip {
        display: inline-block;
        background: #fff0dd;
        color: #7a3a00;
        border-radius: 12px;
        padding: 2px 10px;
        font-size: 0.8rem;
        margin: 2px;
    }
</style>
""", unsafe_allow_html=True)


# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown('<div class="main-header">🤖 AI Resume Screening System</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Upload resumes · Paste a job description · Get ranked shortlist instantly</div>', unsafe_allow_html=True)
st.divider()


# ── Sidebar: Job Description ───────────────────────────────────────────────────
with st.sidebar:
    st.header("📋 Job Description")
    jd_text = st.text_area(
        "Paste the job description here:",
        height=300,
        placeholder="e.g. We are looking for a Data Science intern with Python, ML, NLP skills...",
        value="""We are looking for a Data Science Intern with strong programming skills in Python.
The ideal candidate should have experience with machine learning, NLP, and data analysis.
Skills required: Python, scikit-learn, pandas, numpy, NLP, TF-IDF, data visualization,
matplotlib, SQL, Git, deep learning, transformers, spaCy, feature engineering.
Experience with Streamlit or Flask for model deployment is a plus.
Candidate should be familiar with statistical modeling and have worked on real-world datasets."""
    )

    st.divider()
    st.header("⚙️ Settings")
    top_n = st.slider("Show top N candidates", min_value=1, max_value=20, value=5)
    min_score = st.slider("Minimum score threshold (%)", min_value=0, max_value=100, value=0)


# ── Main: Upload Resumes ───────────────────────────────────────────────────────
st.subheader("📁 Upload Resumes")
uploaded_files = st.file_uploader(
    "Upload resume files (PDF, DOCX, or TXT)",
    type=["pdf", "docx", "txt"],
    accept_multiple_files=True,
    help="You can upload multiple files at once"
)

# ── Run Screening ──────────────────────────────────────────────────────────────
if uploaded_files and jd_text.strip():
    if st.button("🚀 Run Screening", type="primary", use_container_width=True):
        with st.spinner("Parsing resumes and computing scores..."):
            parsed = []
            errors = []

            for uf in uploaded_files:
                try:
                    suffix = os.path.splitext(uf.name)[1]
                    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                        tmp.write(uf.read())
                        tmp_path = tmp.name

                    resume_data = parse_resume(tmp_path)
                    resume_data["name"] = os.path.splitext(uf.name)[0]
                    parsed.append(resume_data)
                    os.unlink(tmp_path)

                except Exception as e:
                    errors.append(f"{uf.name}: {str(e)}")

            if errors:
                for err in errors:
                    st.warning(f"⚠️ Skipped: {err}")

            if not parsed:
                st.error("No resumes could be parsed. Please check file formats.")
            else:
                results = rank_resumes(parsed, jd_text)
                results = [r for r in results if r["score_pct"] >= min_score]

                st.success(f"✅ Screened {len(results)} resumes successfully!")

                # ── Summary Metrics ────────────────────────────────────────────
                st.divider()
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Resumes", len(results))
                with col2:
                    avg = round(sum(r["score_pct"] for r in results) / len(results), 1)
                    st.metric("Average Score", f"{avg}%")
                with col3:
                    st.metric("Top Score", f"{results[0]['score_pct']}%")
                with col4:
                    qualified = len([r for r in results if r["score_pct"] >= 50])
                    st.metric("Scored ≥ 50%", qualified)

                # ── Score Bar Chart ────────────────────────────────────────────
                st.subheader("📊 Score Overview")
                chart_data = pd.DataFrame({
                    "Candidate": [r["name"][:20] for r in results],
                    "Score (%)": [r["score_pct"] for r in results],
                })
                st.bar_chart(chart_data.set_index("Candidate"))

                # ── Ranked Cards ───────────────────────────────────────────────
                st.subheader(f"🏆 Top {min(top_n, len(results))} Candidates")
                for r in results[:top_n]:
                    medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(r["rank"], f"#{r['rank']}")
                    with st.expander(f"{medal}  {r['name']}  —  {r['score_pct']}% match", expanded=(r["rank"] == 1)):
                        c1, c2 = st.columns([1, 2])
                        with c1:
                            st.markdown(f"**Score:** {r['score_pct']}%")
                            st.progress(r["score_pct"] / 100)
                            st.markdown(f"**Email:** {r['email']}")
                            st.markdown(f"**Phone:** {r['phone']}")
                            st.markdown(f"**Word Count:** {r['word_count']}")
                        with c2:
                            if r["education"]:
                                st.markdown("**Education:**")
                                for edu in r["education"][:3]:
                                    st.markdown(f"- {edu}")

                            if r["matched_skills"]:
                                chips = " ".join(
                                    f'<span class="skill-chip">{s}</span>'
                                    for s in r["matched_skills"][:10]
                                )
                                st.markdown(f"**Matched Skills:** {chips}", unsafe_allow_html=True)

                            if r["missing_skills"]:
                                chips = " ".join(
                                    f'<span class="missing-chip">{s}</span>'
                                    for s in r["missing_skills"][:8]
                                )
                                st.markdown(f"**Skill Gaps:** {chips}", unsafe_allow_html=True)

                # ── Export Buttons ─────────────────────────────────────────────
                st.divider()
                st.subheader("💾 Export Results")
                ec1, ec2 = st.columns(2)

                csv_path = export_to_csv(results, "results/ranked_results.csv")
                with open(csv_path, "rb") as f:
                    with ec1:
                        st.download_button(
                            "⬇️ Download CSV",
                            data=f,
                            file_name="ranked_results.csv",
                            mime="text/csv",
                            use_container_width=True,
                        )

                json_path = export_to_json(results, "results/ranked_results.json")
                with open(json_path, "rb") as f:
                    with ec2:
                        st.download_button(
                            "⬇️ Download JSON",
                            data=f,
                            file_name="ranked_results.json",
                            mime="application/json",
                            use_container_width=True,
                        )

elif not jd_text.strip():
    st.info("👈 Add a job description in the sidebar to get started.")
elif not uploaded_files:
    st.info("👆 Upload at least one resume file to begin screening.")

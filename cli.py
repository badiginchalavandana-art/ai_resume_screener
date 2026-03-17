"""
cli.py — Command-Line Interface for AI Resume Screener
Usage: python cli.py --resumes ./sample_resumes --jd job_description.txt
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from app.parser import parse_resume
from app.scorer import rank_resumes
from app.exporter import export_to_csv, export_to_json, print_summary


def load_jd(jd_input: str) -> str:
    """Load JD from a file path or return as raw string."""
    if os.path.isfile(jd_input):
        with open(jd_input, "r", encoding="utf-8") as f:
            return f.read()
    return jd_input


def collect_resume_files(resume_path: str) -> list:
    """Collect all .pdf, .docx, .txt files from path (file or directory)."""
    supported = {".pdf", ".docx", ".txt"}
    files = []

    if os.path.isfile(resume_path):
        files.append(resume_path)
    elif os.path.isdir(resume_path):
        for fname in os.listdir(resume_path):
            if os.path.splitext(fname)[1].lower() in supported:
                files.append(os.path.join(resume_path, fname))
    else:
        print(f"[ERROR] Path not found: {resume_path}")
        sys.exit(1)

    return files


def main():
    parser = argparse.ArgumentParser(
        description="AI Resume Screener — rank candidates against a job description",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py --resumes ./sample_resumes --jd job_description.txt
  python cli.py --resumes resume.pdf --jd "Python, ML, NLP required" --top 3
  python cli.py --resumes ./resumes --jd jd.txt --output results/ --format both
        """
    )
    parser.add_argument("--resumes", required=True, help="Path to resume file or folder")
    parser.add_argument("--jd", required=True, help="Job description: file path or raw text string")
    parser.add_argument("--top", type=int, default=5, help="Show top N results (default: 5)")
    parser.add_argument("--output", default="results", help="Output directory (default: results/)")
    parser.add_argument("--format", choices=["csv", "json", "both"], default="both", help="Export format")
    parser.add_argument("--min-score", type=float, default=0.0, help="Minimum score threshold 0–100")

    args = parser.parse_args()

    # ── Load inputs ────────────────────────────────────────────────────────────
    print("\n[1/4] Loading job description...")
    jd_text = load_jd(args.jd)
    print(f"      JD loaded ({len(jd_text.split())} words)")

    print("[2/4] Collecting resume files...")
    resume_files = collect_resume_files(args.resumes)
    print(f"      Found {len(resume_files)} resume(s)")

    if not resume_files:
        print("[ERROR] No supported resume files found (.pdf, .docx, .txt)")
        sys.exit(1)

    # ── Parse resumes ──────────────────────────────────────────────────────────
    print("[3/4] Parsing resumes...")
    parsed = []
    for fp in resume_files:
        try:
            data = parse_resume(fp)
            parsed.append(data)
            print(f"      ✓ {os.path.basename(fp)} — {len(data['skills'])} skills extracted")
        except Exception as e:
            print(f"      ✗ {os.path.basename(fp)} — ERROR: {e}")

    if not parsed:
        print("[ERROR] No resumes could be parsed.")
        sys.exit(1)

    # ── Score & rank ───────────────────────────────────────────────────────────
    print("[4/4] Scoring and ranking...")
    results = rank_resumes(parsed, jd_text)
    results = [r for r in results if r["score_pct"] >= args.min_score]

    # ── Print summary ──────────────────────────────────────────────────────────
    print_summary(results, top_n=args.top)

    # ── Export ─────────────────────────────────────────────────────────────────
    os.makedirs(args.output, exist_ok=True)
    if args.format in ("csv", "both"):
        path = export_to_csv(results, os.path.join(args.output, "ranked_results.csv"))
        print(f"Exported CSV  → {path}")
    if args.format in ("json", "both"):
        path = export_to_json(results, os.path.join(args.output, "ranked_results.json"))
        print(f"Exported JSON → {path}")

    print("\nDone.\n")


if __name__ == "__main__":
    main()

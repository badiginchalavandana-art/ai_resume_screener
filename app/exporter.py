"""
exporter.py — Export ranked results to CSV and JSON
"""

import csv
import json
import os
from datetime import datetime


def export_to_csv(results: list, output_path: str = "results/ranked_results.csv") -> str:
    """Export ranked results to a CSV file."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    fieldnames = [
        "rank", "name", "score_pct", "email", "phone",
        "matched_skills", "missing_skills", "education",
        "experience", "word_count", "file"
    ]

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for r in results:
            row = r.copy()
            row["matched_skills"] = ", ".join(r.get("matched_skills", []))
            row["missing_skills"] = ", ".join(r.get("missing_skills", []))
            row["education"] = " | ".join(r.get("education", []))
            row["experience"] = ", ".join(r.get("experience", []))
            writer.writerow(row)

    return output_path


def export_to_json(results: list, output_path: str = "results/ranked_results.json") -> str:
    """Export ranked results to a JSON file (raw_text excluded)."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    clean = []
    for r in results:
        entry = {k: v for k, v in r.items() if k != "raw_text"}
        clean.append(entry)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump({
            "generated_at": datetime.now().isoformat(),
            "total_resumes": len(clean),
            "results": clean,
        }, f, indent=2)

    return output_path


def print_summary(results: list, top_n: int = 5):
    """Print a formatted summary table to console."""
    print("\n" + "=" * 65)
    print("  AI RESUME SCREENING RESULTS")
    print("=" * 65)
    print(f"{'Rank':<6} {'Name':<25} {'Score':>7}  {'Matched Skills'}")
    print("-" * 65)
    for r in results[:top_n]:
        skills_str = ", ".join(r.get("matched_skills", [])[:4])
        if len(r.get("matched_skills", [])) > 4:
            skills_str += "..."
        print(f"  #{r['rank']:<4} {r['name'][:24]:<25} {r['score_pct']:>6.1f}%  {skills_str}")
    print("=" * 65)
    print(f"\nShowing top {min(top_n, len(results))} of {len(results)} resumes\n")

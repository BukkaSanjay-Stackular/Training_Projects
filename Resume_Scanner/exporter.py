import io

import pandas as pd


def build_results_dataframe(results: list[dict]) -> pd.DataFrame:
    """Convert screening results into a sorted tabular structure."""
    rows = []
    for result in results:
        scores = result.get("scores", {})
        rows.append(
            {
                "Candidate": result.get("label"),
                "Name": result.get("name") or "",
                "Phone Number": result.get("phone") or "",
                "Email": result.get("email") or "",
                "Final Score": result.get("final_score"),
                "Verdict": result.get("verdict"),
                "Verdict Reason": result.get("verdict_reason"),
                "Must-Have Gap": result.get("must_have_gap") or "None",
                "Skills Score": scores.get("skills_score"),
                "Experience Score": scores.get("experience_score"),
                "Domain Score": scores.get("domain_score"),
                "Culture Score": scores.get("culture_score"),
                "Achievements Score": scores.get("achievements_score"),
                "Communication Score": scores.get("communication_score"),
                "Strengths": " | ".join(result.get("strengths", [])),
                "Concerns": " | ".join(result.get("concerns", [])),
                "Red Flags": " | ".join(result.get("red_flags", [])),
                "Suggested Interview Question": result.get("suggested_interview_questions", [""])[0],
                "Overall Summary": result.get("overall_summary"),
            }
        )

    df = pd.DataFrame(rows)
    if not df.empty and "Final Score" in df.columns:
        df = df.sort_values("Final Score", ascending=False)
    return df


def is_excel_export_available() -> bool:
    try:
        import openpyxl  # noqa: F401
        return True
    except ModuleNotFoundError:
        return False


def results_to_excel(results: list[dict]) -> bytes:
    """Convert results list to Excel file bytes for download."""
    df = build_results_dataframe(results)
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Screening Results")
    return output.getvalue()


def results_to_csv(results: list[dict]) -> bytes:
    """Convert results list to CSV bytes for download."""
    df = build_results_dataframe(results)
    return df.to_csv(index=False).encode("utf-8")

import json
import time
from pathlib import Path

from src.agent import CampusFAQAgent


def run_evaluation() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    docs_dir = base_dir / "data" / "docs"
    cases_path = base_dir / "evals" / "test_cases.json"
    report_path = base_dir / "evals" / "eval_report.md"

    test_cases = json.loads(cases_path.read_text(encoding="utf-8"))
    agent = CampusFAQAgent(docs_dir=docs_dir)

    passed = 0
    rows: list[str] = []

    for case in test_cases:
        result = agent.ask(case["question"])
        answerable_match = result.is_answerable == case["expected_answerable"]

        keywords_match = all(
            kw.lower() in result.answer.lower() for kw in case["expected_keywords"]
        )
        source_match = (
            True
            if case["expected_source"] is None
            else case["expected_source"] in result.citations
        )

        is_pass = answerable_match and keywords_match and source_match
        if is_pass:
            passed += 1

        status = "PASS" if is_pass else "FAIL"
        clean_answer = result.answer.replace("\n", " ").replace("|", "/")
        rows.append(
            f"| {case['id']} | {case['category']} | {case['question']} | "
            f"{case['expected_answerable']} | {result.is_answerable} | "
            f"{clean_answer} | {', '.join(result.citations) or '-'} | **{status}** |"
        )
        print(f"[{status}] Q{case['id']}: {case['question']}")
        time.sleep(4.5)  # Respect free-tier rate limits

    total = len(test_cases)
    accuracy = (passed / total) * 100

    report = [
        "# Campus FAQ Agent — Evaluation Report",
        "",
        f"**Score:** {passed}/{total} ({accuracy:.1f}%)",
        "",
        "| ID | Category | Question | Expected Answerable | Actual Answerable | Agent Answer | Citations | Result |",
        "| :--- | :--- | :--- | :---: | :---: | :--- | :--- | :---: |",
        *rows,
        "",
    ]

    report_path.write_text("\n".join(report), encoding="utf-8")
    print(f"\nEvaluation complete: {passed}/{total} ({accuracy:.1f}%). Saved to {report_path}")


if __name__ == "__main__":
    run_evaluation()
from pathlib import Path

from .agent import WorkflowAutomationAgent


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    csv_path = base_dir / "data" / "expenses.csv"
    json_out = base_dir / "data" / "status_note.json"

    agent = WorkflowAutomationAgent()
    print(f"Running Workflow Automation Agent on {csv_path.name}...\n")
    note = agent.run(csv_path)

    print(f"=== {note.title} [{note.overall_status}] ===")
    print(f"Summary: {note.summary}")
    print(f"Rows Processed: {note.total_rows_processed} | Exceptions: {note.total_exceptions_found}\n")
    print("Flagged Items:")
    for item in note.flagged_items:
        print(f"  - Row {item.row} ({item.invoice_id}) [{item.severity} | {item.rule}]: {item.recommended_action}")

    print("\nNext Steps (Human Approval Required):")
    for step in note.next_steps:
        print(f"  - {step}")

    json_out.write_text(note.model_dump_json(indent=2), encoding="utf-8")
    print(f"\nSaved structured status note to {json_out}")


if __name__ == "__main__":
    main()
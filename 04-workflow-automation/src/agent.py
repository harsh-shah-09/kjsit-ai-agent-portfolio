import json
import logging
from pathlib import Path
from typing import Any

from google.genai import types
from pydantic import BaseModel, Field

from shared.gemini_client import GeminiClient

from .tools import flag_exceptions, inspect_spreadsheet

logger = logging.getLogger(__name__)


class FlaggedItem(BaseModel):
    row: int
    invoice_id: str
    severity: str
    rule: str
    recommended_action: str


class StatusNote(BaseModel):
    title: str = Field(description="Short executive title for the status note.")
    overall_status: str = Field(description="One of: GREEN, AMBER, RED.")
    summary: str = Field(description="2-3 sentence executive summary based strictly on tool outputs.")
    total_rows_processed: int
    total_exceptions_found: int
    flagged_items: list[FlaggedItem]
    next_steps: list[str] = Field(description="Concrete action items for human finance review.")


class WorkflowAutomationAgent:
    def __init__(self, client: GeminiClient | None = None):
        self.client = client or GeminiClient()
        self.tool_registry = {
            "inspect_spreadsheet": inspect_spreadsheet,
            "flag_exceptions": flag_exceptions,
        }

    def run(self, csv_path: str | Path, budget_limit: float = 50000.0) -> StatusNote:
        file_str = str(csv_path)

        # Step 1: Let Gemini decide and invoke the spreadsheet tools via Function Calling
        tool_prompt = (
            f"You are a Finance Workflow Agent. Inspect the spreadsheet at '{file_str}' "
            f"and flag all exceptions using a budget limit of {budget_limit} INR. "
            f"Call both tools before summarizing."
        )

        tool_results: dict[str, Any] = {}
        try:
            response = self.client.client.models.generate_content(
                model=self.client.model,
                contents=tool_prompt,
                config=types.GenerateContentConfig(
                    tools=[inspect_spreadsheet, flag_exceptions],
                    temperature=0.0,
                ),
            )

            # Execute any tool calls returned by Gemini (or fallback if auto-executed)
            if response.function_calls:
                for call in response.function_calls:
                    fn = self.tool_registry.get(call.name)
                    if fn is None:
                        tool_results[call.name] = {"error": f"Unknown tool: {call.name}"}
                        continue
                    try:
                        tool_results[call.name] = fn(**dict(call.args))
                    except Exception as exc:  # noqa: BLE001
                        logger.error("Tool %s failed: %s", call.name, exc)
                        tool_results[call.name] = {"error": str(exc)}
        except Exception as exc:  # noqa: BLE001
            logger.warning("Tool-calling step encountered an error (%s). Falling back to direct tool execution.", exc)

        # Safety net: ensure both deterministic tools ran even if the model skipped one
        if "inspect_spreadsheet" not in tool_results:
            tool_results["inspect_spreadsheet"] = inspect_spreadsheet(file_str)
        if "flag_exceptions" not in tool_results:
            tool_results["flag_exceptions"] = flag_exceptions(file_str, budget_limit)

        # Step 2: Generate strict Pydantic StatusNote from verified tool outputs
        synthesis_prompt = (
            "Generate a concise, accurate executive StatusNote strictly from these tool outputs. "
            "Do not invent any numbers or rows. Set overall_status to RED if any HIGH severity "
            "exceptions exist, AMBER if only MEDIUM exist, and GREEN if zero exceptions exist.\n\n"
            f"Tool Outputs:\n{json.dumps(tool_results, indent=2)}"
        )

        return self.client.generate(
            prompt=synthesis_prompt,
            system_instruction="You are a meticulous Finance Operations Agent. Report only verified tool data.",
            response_schema=StatusNote,
            temperature=0.0,
            scrub_input=True,
        )
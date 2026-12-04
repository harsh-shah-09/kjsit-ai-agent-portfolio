from pathlib import Path
from unittest.mock import MagicMock

from src.agent import REFUSAL_MESSAGE, CampusFAQAgent
from src.retriever import DepartmentRetriever

DOCS_DIR = Path(__file__).resolve().parent.parent / "data" / "docs"


def test_retriever_finds_attendance_chunk():
    retriever = DepartmentRetriever(DOCS_DIR)
    results = retriever.retrieve("What is the minimum attendance for labs?")
    assert len(results) > 0
    assert results[0].chunk.source == "attendance_policy.md"


def test_retriever_blocks_out_of_scope_query():
    retriever = DepartmentRetriever(DOCS_DIR)
    results = retriever.retrieve("What is the canteen menu today?")
    assert results == []


def test_agent_refuses_without_calling_llm_when_no_chunks_match():
    mock_client = MagicMock()
    agent = CampusFAQAgent(docs_dir=DOCS_DIR, client=mock_client)

    response = agent.ask("What is the campus Wi-Fi password?")

    assert response.is_answerable is False
    assert response.answer == REFUSAL_MESSAGE
    assert response.citations == []
    mock_client.generate.assert_not_called()
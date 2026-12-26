from types import SimpleNamespace

import pytest
from docx import Document

import agent


class FakeClient:
    """Stands in for Groq and records what was sent."""

    def __init__(self, reply):
        self.reply = reply
        self.request = None
        self.chat = SimpleNamespace(
            completions=SimpleNamespace(create=self.create)
        )

    def create(self, **kwargs):
        self.request = kwargs
        message = SimpleNamespace(content=self.reply)
        return SimpleNamespace(
            choices=[SimpleNamespace(message=message)]
        )


def test_read_txt(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("Cells are small.", encoding="utf-8")
    assert agent.read_document(path) == "Cells are small."


def test_read_pdf_marks_pages(tmp_path):
    path = tmp_path / "notes.pdf"
    pdf = agent.pymupdf.open()
    pdf.new_page().insert_text((72, 72), "First topic")
    pdf.new_page().insert_text((72, 72), "Second topic")
    pdf.save(path)

    text = agent.read_document(path)

    assert "[Page 1]\nFirst topic" in text
    assert "[Page 2]\nSecond topic" in text


def test_read_docx_includes_tables(tmp_path):
    doc = Document()
    doc.add_paragraph("Glossary")
    table = doc.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Token"
    table.cell(0, 1).text = "A piece of text"
    path = tmp_path / "notes.docx"
    doc.save(path)

    text = agent.read_document(path)

    assert "Glossary" in text
    assert "Token | A piece of text" in text


def test_long_document_is_cut(tmp_path):
    path = tmp_path / "long.txt"
    path.write_text("a" * (agent.MAX_DOCUMENT_CHARS + 1))
    assert len(agent.read_document(path)) == agent.MAX_DOCUMENT_CHARS


def test_empty_document_is_rejected(tmp_path):
    path = tmp_path / "empty.txt"
    path.write_text("  ")
    with pytest.raises(ValueError, match="No readable text"):
        agent.read_document(path)


def test_unsupported_file_is_rejected(tmp_path):
    path = tmp_path / "slides.pptx"
    path.write_text("x")
    with pytest.raises(ValueError, match="supported"):
        agent.read_document(path)


def test_missing_file_is_reported():
    with pytest.raises(FileNotFoundError):
        agent.read_document("missing.pdf")


def test_agent_sends_document_and_question():
    client = FakeClient("It covers cells.")

    answer = agent.ask_agent(client, "Cells are small.", "Topic?")

    prompt = client.request["messages"][1]["content"]
    assert answer == "It covers cells."
    assert "Cells are small." in prompt
    assert "Topic?" in prompt


def test_empty_answer_is_an_error():
    with pytest.raises(RuntimeError, match="empty response"):
        agent.ask_agent(FakeClient(""), "doc", "Topic?")


def test_summary_is_saved_next_to_document(tmp_path):
    agent.save_summary("Short summary", tmp_path / "notes.pdf")
    saved = tmp_path / "notes_summary.txt"
    assert saved.read_text(encoding="utf-8") == "Short summary"


def test_missing_key_gives_clear_error(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    with pytest.raises(ValueError, match="GROQ_API_KEY"):
        agent.create_client()

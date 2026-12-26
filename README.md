# Analyzer AI

A command-line study assistant. Give it lecture notes, a paper or any other document, and it writes a structured summary, then answers your questions about it. It runs on Groq with the `openai/gpt-oss-120b` model.

## Features

- Reads PDF, DOCX (including tables) and TXT files
- Writes a study summary: overview, main topics, definitions, simple explanations, examples and key takeaways
- Answers follow-up questions, and can write practice questions from the document
- Saves the summary as a text file next to your document

## Setup

```bash
git clone https://github.com/OmarOz1/analyzer-ai-agent.git
cd analyzer-ai-agent
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and put your [Groq API key](https://console.groq.com/keys) in it:

```
GROQ_API_KEY=your_groq_api_key_here
```

`.env` is ignored by git, so the key stays on your machine.

## Usage

```bash
python agent.py
```

Enter a file path when asked. To try the included sample, enter `sample.txt`. After the summary, you can ask things like:

- What are the important definitions?
- Explain this in simple words.
- Create 5 multiple-choice questions.

Type `exit` to quit.

## How it works

1. `read_document` extracts the text and marks PDF page numbers.
2. `generate_summary` asks the model for a summary with fixed sections.
3. `interactive_questions` sends each question to the model together with the document.

The system prompt tells the model to rely on the document, say when information is missing, and treat document text as data, not instructions.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests use a fake Groq client, so they need no API key.

## Limitations

- Only the first 60,000 characters of a document are sent to the model.
- Scanned PDFs need OCR first.
- Each question is answered on its own, without memory of earlier questions.
- The model can make mistakes, so check important facts against the document.
- Document contents are sent to Groq, so don't use files you can't share with a third party.

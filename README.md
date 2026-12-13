# Edvinci AI Study Tutor — PS-01

A web app that turns a learner's own PDF, pasted notes, or webpage into a grounded study tutor.

## Features
- Upload text-based PDF files.
- Paste class notes.
- Load readable webpage content from a URL.
- Ask questions and retrieve relevant passages from the supplied material.
- See supporting passages so answers can be checked.
- Generate practice questions to review key terms.
- No paid API key required for this starter implementation.

## Tech stack
- Python
- Streamlit
- TF-IDF retrieval with scikit-learn
- PyPDF for PDF text extraction
- BeautifulSoup and Requests for webpage text extraction

## Run locally

1. Install Python 3.10 or newer.
2. Extract this ZIP.
3. Open a terminal in the project folder.
4. Create and activate a virtual environment (recommended).

### Windows PowerShell
```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser, usually at `http://localhost:8501`.

## How to use
1. Upload a PDF, paste notes, or enter a public webpage URL in the sidebar.
2. Click **Load material**.
3. Open **Ask the tutor** and enter a question.
4. Expand **Show supporting passages** to verify the response.
5. Use **Test my understanding** to create practice questions.

## Important limitations
- This is a working educational prototype using local TF-IDF retrieval and extractive responses, not a large language model.
- It intentionally reports when it cannot find an answer in the supplied material.
- Scanned/image-only PDFs need OCR before they can be used.
- Some websites block automated requests or require login; use pasted notes or a PDF in that case.
- For a production RAG system, add embeddings, a vector database, stronger question generation, evaluation, and authentication.

## Suggested demo
Use a short chapter PDF or paste 2–3 paragraphs of study notes. Ask:
- "What are the main concepts?"
- "Explain the definition in simple words."
- "Which passage supports this answer?"
Then generate a quiz and demonstrate checking an answer.

## Submission description
AI Study Tutor is a learning assistant that transforms a learner's own study material into an interactive tutor. Users can upload PDFs, paste notes, or provide webpage content, ask questions, view supporting passages, and generate practice questions. The prototype uses retrieval-based grounding to keep responses tied to the supplied source.

import re
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def clean_text(text):
    text = re.sub(r'\s+', ' ', text or '')
    return text.strip()

def extract_pdf_text(file_obj):
    reader = PdfReader(file_obj)
    pages = [page.extract_text() or "" for page in reader.pages]
    text = clean_text(" ".join(pages))
    if not text:
        raise ValueError("No selectable text found. The PDF may be scanned; use a text-based PDF or paste the notes.")
    return text

def extract_web_text(url):
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("Enter a valid URL beginning with http:// or https://")
    response = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "noscript"]):
        tag.decompose()
    text = clean_text(soup.get_text(" "))
    if len(text) < 100:
        raise ValueError("Not enough readable text found on this webpage.")
    return text

class StudyTutor:
    def __init__(self):
        self.text = ""
        self.chunks = []
        self.vectorizer = None
        self.matrix = None

    def load(self, text):
        self.text = clean_text(text)
        sentences = re.split(r'(?<=[.!?])\s+', self.text)
        self.chunks = []
        current = []
        size = 0
        for sentence in sentences:
            if not sentence:
                continue
            current.append(sentence)
            size += len(sentence.split())
            if size >= 90:
                self.chunks.append(" ".join(current))
                current, size = [], 0
        if current:
            self.chunks.append(" ".join(current))
        if not self.chunks:
            self.chunks = [self.text]
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform(self.chunks)

    def retrieve(self, query, top_k=3):
        if not self.chunks:
            return []
        q = self.vectorizer.transform([query])
        scores = cosine_similarity(q, self.matrix).flatten()
        indices = scores.argsort()[::-1][:top_k]
        return [(self.chunks[i], float(scores[i])) for i in indices if scores[i] > 0.02]

    def answer(self, question):
        matches = self.retrieve(question)
        if not matches:
            return ("I couldn't find that information in the material you provided. "
                    "Try asking about a topic that appears in your notes."), []
        passages = [item[0] for item in matches]
        # Keep the response grounded in the retrieved text; do not invent unsupported facts.
        response = ("Based on your study material:\n\n" +
                    "\n\n".join(f"• {p}" for p in passages) +
                    "\n\nIn short, review the passages above and connect the key ideas to answer the question.")
        return response, passages

    def make_quiz(self, count=5):
        sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', self.text)
                     if len(s.split()) >= 7]
        questions = []
        seen = set()
        for sentence in sentences:
            words = re.findall(r'\b[A-Za-z][A-Za-z-]{4,}\b', sentence)
            if len(words) < 5:
                continue
            keyword = max(set(words), key=lambda w: (len(w), words.count(w)))
            if keyword.lower() in seen:
                continue
            seen.add(keyword.lower())
            options = [keyword]
            for candidate in sorted(set(words), key=len, reverse=True):
                if candidate.lower() != keyword.lower() and candidate not in options:
                    options.append(candidate)
                if len(options) == 4:
                    break
            if len(options) < 4:
                continue
            # Deterministic distractor ordering, with the answer retained.
            answer = keyword
            options = options[:4]
            questions.append({
                "question": f"Which term is used in this statement: “{sentence[:220]}”?",
                "options": options,
                "answer": answer,
                "explanation": f"The term appears in the original statement: {sentence}"
            })
            if len(questions) >= count:
                break
        if not questions:
            return [{
                "question": "Your material is too short to create a reliable quiz. Add more detailed notes.",
                "options": ["Add more material", "Close the app", "No action", "Skip"],
                "answer": "Add more material",
                "explanation": "A larger text helps generate meaningful practice questions."
            }]
        return questions

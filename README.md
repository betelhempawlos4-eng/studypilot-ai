# StudyPilot AI

### Learn Smarter. Stay Organized. Reach Further.

StudyPilot AI is a Django-based learning assistant that helps students organize study materials, create revision resources, plan their work, and review their learning activity in one place.

The application accepts PDF, DOCX, and TXT study documents, extracts readable text, and uses local text-processing algorithms to produce study summaries, flashcards, and practice questions.

---

## Features

- **Study library:** Upload and organize PDF, DOCX, and TXT materials.
- **Text summaries:** Generate concise, structured summaries from extracted study text.
- **Flashcards:** Create fill-in-the-blank revision cards from uploaded materials.
- **Practice quizzes:** Generate multiple-choice practice questions and record quiz scores.
- **Study planner:** Create tasks, set due dates, and track completion.
- **Progress tracking:** Record study sessions and review quiz and study-time statistics.
- **Personal accounts:** Register, sign in, and access a user-specific study workspace.

## Technology Stack

| Area | Technologies |
|---|---|
| Backend | Python, Django |
| Frontend | HTML5, CSS3, JavaScript |
| Database | SQLite |
| PDF extraction | pypdf |
| Word document extraction | python-docx |

## How It Works

1. A student creates an account and signs in.
2. The student uploads a PDF, DOCX, or TXT file, or enters study notes.
3. StudyPilot extracts readable text from the material.
4. Local text-processing algorithms generate summaries, flashcards, and practice questions.
5. The student can plan study tasks and record study sessions.
6. The progress page displays recorded study activity and quiz performance.

> **Implementation note:** The current version uses document extraction and local, rule-based text-processing algorithms. It does not currently connect to a generative AI model or external AI API. Scanned image-only PDFs may not yield extractable text because OCR is not currently included.

## Getting Started

### Prerequisites

- Python 3.10 or later
- Git
- pip

### 1. Clone the repository

```bash
git clone https://github.com/betelhempawlos4-eng/studypilot-ai.git
cd studypilot-ai
```

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Apply database migrations

```bash
python manage.py migrate
```

### 5. Start the development server

```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser.

## Project Structure

```text
studypilot-ai/
├── config/                 # Django project configuration
├── core/                   # Application models, views, and processing
│   ├── migrations/
│   ├── document_reader.py  # PDF, DOCX, and TXT text extraction
│   ├── summarization.py    # Local text summarization logic
│   ├── progress_views.py   # Study progress and session tracking
│   ├── models.py
│   ├── urls.py
│   └── views.py
├── static/
│   └── css/
│       └── style.css
├── templates/              # Django HTML templates
├── manage.py
├── requirements.txt
└── README.md
```

## Configuration and Data

- The project uses SQLite for local development.
- Uploaded documents are stored in the configured media directory.
- The local database and uploaded files are intentionally excluded from Git using `.gitignore`.
- Do not commit secret keys, passwords, API keys, or private student documents.

## Current Status

StudyPilot AI is an educational software project under active development. Features and implementation details may change as the application evolves.

## Planned Improvements

- More advanced question generation and document understanding.
- OCR support for scanned documents.
- More detailed learning analytics.
- Personalized study recommendations.
- Additional document formats and revision tools.

## Developer

**Betelhem Pawlos Kefyalew**  
Student Developer | Python · Django · Web Development

---

*StudyPilot AI — making learning more organized and productive.*

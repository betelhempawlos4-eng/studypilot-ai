# StudyPilot AI
### Learn Smarter. Stay Organized. Reach Further.

StudyPilot AI is a web-based learning assistant designed to help students organize study materials, create revision resources, and monitor academic progress.

## Key Features

- Upload PDF, DOCX, and TXT study materials.
- Generate automated summaries.
- Create revision flashcards.
- Generate practice quizzes.
- Organize study tasks with a planner.
- Record study sessions and track progress.
- Personalized user accounts and dashboard.

## Technologies

- Python
- Django
- HTML5
- CSS3
- JavaScript
- SQLite
- PyPDF
- python-docx

## Installation

1. Clone the repository:

   `git clone YOUR_GITHUB_REPOSITORY_URL`

2. Enter the project folder:

   `cd studypilotai`

3. Create a virtual environment:

   `python -m venv .venv`

4. Activate it on Windows:

   `.\.venv\Scripts\Activate.ps1`

5. Install dependencies:

   `pip install -r requirements.txt`

6. Apply migrations:

   `python manage.py migrate`

7. Start the server:

   `python manage.py runserver`

8. Open `http://127.0.0.1:8000/` in your browser.

## Project Structure

- `config/` — Django project configuration.
- `core/` — Application models, views, and processing logic.
- `templates/` — HTML templates.
- `static/` — CSS and static assets.
- `media/` — Uploaded study documents.
- `manage.py` — Django management utility.

## How It Works

Students upload learning materials or enter notes. StudyPilot extracts the text and uses local text-processing algorithms to create summaries, flashcards, and practice questions. Students can also organize tasks and record study sessions.

**Note:** The current version uses local text-processing algorithms and does not connect to a generative AI API.

## Future Development

- Improved question generation.
- More advanced document understanding.
- Personalized learning recommendations.
- Enhanced study analytics.
- Additional document formats.

## Developer

**Betelhem Pawlos Kefyalew**

Student Developer | Python & Django

## License

Educational project.

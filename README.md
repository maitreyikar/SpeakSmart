# SpeakSmart

SpeakSmart is a Django-based research application for analyzing recorded speaking performance. It integrates multimodal analysis of uploaded video files, combining audio, visual, linguistic, and behavioral assessment models to generate feedback on speech fluency, emotion, posture, grammar, and text sentiment.

## Key features

- User authentication and registration with Django's built-in account handling and access control for protected views.
- MP4 video upload and server-side validation, with uploaded files persisted and associated with user records.
- Multimodal analysis pipeline that integrates:
  - Whisper speech transcription for generating text from spoken audio.
  - Transformer-based grammar analysis and text emotion classification for transcript quality and sentiment.
  - Facial expression detection using Ultralytics/YOLO for visual emotion and expression metrics.
  - MediaPipe-based posture and hand movement analysis to evaluate body language and gesture patterns.
  - Speech emotion classification and disfluency analysis for acoustic and fluency-related feedback.
- Consolidation of analysis outputs into structured results and storage in a MySQL-backed database.
- Historical progress dashboards and per-video detail views that allow users to compare performance over time.

## Architecture

- `manage.py`: Django command-line entrypoint
- `front/`: Django project package
  - `settings.py`: project configuration
  - `urls.py`: root URL routing
  - `wsgi.py` / `asgi.py`: application entrypoints
- `website/`: primary Django application
  - `models.py`, `views.py`, `forms.py`, `urls.py`
  - templates for UI pages and progress graphs
- `core/`: analysis modules for video, audio, and text processing

## Installation

1. Create and activate a Python 3.9 virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Configure MySQL credentials in `front/settings.py` if necessary.
4. Apply migrations:

```bash
python manage.py migrate
```

## Usage

Start the development server from the repository root:

```bash
python manage.py runserver
```

Then open the application in a browser at `http://127.0.0.1:8000/`.

## Notes

- The application requires Python 3.9.
- Audio/video analysis models load on app startup and may require additional GPU or CPU resources.
- The database is configured for MySQL; ensure the server is accessible before running migrations.

## Project structure

- `core/`: analysis engine modules
- `front/`: Django project configuration
- `website/`: Django app for user-facing routes and templates
- `requirements.txt`: dependency manifest

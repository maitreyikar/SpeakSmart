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

1. Create and activate a Python 3.10+ virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Download the required spaCy language model:

```bash
python -m spacy download en_core_web_sm
```

4. **Important**: The application requires pre-trained model files in an `analysis_models/` directory at the project root. These include:
   - `sentence_classifier/` — RoBERTa-based grammar classifier
   - `grammar_corrector/` — T5-based grammar correction model
   - `text_emotion_detector/` — RoBERTa-based emotion classifier
   - `prolongation_detector.pth`, `interjection_detector.pth`, `block_detector.pth`, `wordrep_detector.pth`, `soundrep_detector.pth` — PyTorch disfluency detectors
   - `speech_emotion_detector.pth` — PyTorch speech emotion model

   These models must be placed in `analysis_models/` before running the application. Consult the project maintainers for access to pre-trained weights if not included.

5. Configure MySQL credentials in `front/settings.py` if necessary.
6. Apply migrations:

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

- The application requires Python 3.10+. spaCy wheels for older Python versions may have limited NumPy compatibility; see Installation section.
- **External model dependencies**: The `analysis_models/` directory must contain pre-trained weights for all analysis modules. On first run, Whisper (speech transcription) and YOLO (facial detection) models will auto-download; however, custom disfluency, emotion, and grammar models must be supplied separately.
- Audio/video analysis models load on app startup and may require additional GPU or CPU resources. Model loading typically takes 30–60 seconds on first run.
- The database is configured for MySQL; ensure the server is accessible before running migrations.

## Project structure

- `core/`: analysis engine modules
- `front/`: Django project configuration
- `website/`: Django app for user-facing routes and templates
- `requirements.txt`: dependency manifest

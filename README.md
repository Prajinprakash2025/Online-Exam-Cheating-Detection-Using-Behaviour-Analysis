# Online Exam Cheating Detection Using Behaviour Analysis

This Django-based web application provides AI-assisted remote proctoring to detect cheating behaviors (face absence, multiple faces, gaze deviation, head pose anomalies, and screen-exit attempts) during online exams.

## Quick start

1. Create a virtual environment and install requirements:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Apply migrations and create a superuser:
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```
3. Run the development server:
   ```bash
   python manage.py runserver
   ```

## Apps
- `accounts` – auth helpers and student profile.
- `exams` – exam definitions, questions, and submissions.
- `proctoring` – live session tracking, behavior analysis stubs, alerts & evidence.

## Notes
- Computer vision pieces are stubbed to keep the project lightweight; integrate your preferred models (MediaPipe / dlib) in `proctoring/services`.
- Evidence snapshots are stored under `media/proctoring/` by default; adjust in `settings.py`.

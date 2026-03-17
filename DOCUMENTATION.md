# Build Documentation

This document explains the structure, design decisions, and setup steps for the OncoLens cancer prediction web app. It maps directly to your request: a production-level Flask site with authentication, user-based access, and MySQL storage, driven by a Kaggle cancer dataset.

## What Was Built
- A Flask web app with blueprint-based architecture
- User authentication (register, login, logout) with password hashing
- Role-based access control (admin-only console)
- MySQL-backed persistence for users and predictions
- Prediction workflows:
  - Manual form input
  - Batch CSV upload with downloadable results
- ML training script that turns a Kaggle cancer dataset into a saved model + metadata
- Clean UI with a custom design system, gradients, and load animations

## Project Structure
- `app/` Flask application package
- `app/auth/` registration and login flows
- `app/predict/` prediction routes and batch processing
- `app/admin/` admin-only console
- `app/utils/` helpers for auth roles and model inference
- `app/templates/` Jinja templates for pages
- `app/static/` CSS and JS assets
- `scripts/` database bootstrap and model training
- `data/` location for Kaggle dataset CSV files
- `instance/` generated artifacts (model, metadata, uploads)

## Authentication and Role Access
- Passwords are hashed with Werkzeug.
- Flask-Login manages sessions and protections.
- Users have a `role` field (`user` or `admin`).
- Admin-only views use a `roles_required()` decorator in `app/utils/auth.py`.

## Database Schema (MySQL)
- `User` stores identity, role, and authentication data.
- `Prediction` stores the input payload and prediction output per user.
- `ModelArtifact` records metadata about the latest trained model.

Tables are created via `python scripts/init_db.py` which also creates the first admin account.

## Model Training
- `scripts/train_model.py` reads a CSV dataset, selects numeric features, and trains a logistic regression model.
- Model artifacts are saved to `instance/model.joblib` and `instance/model_meta.json`.
- Metadata includes feature names, training timestamp, metrics, and optional label mapping.

### Target Column Handling
If your dataset target column is not automatically detected, pass it explicitly:
```
python scripts/train_model.py --dataset data/your_dataset.csv --target your_target_column
```

## Prediction Flow
- Manual predictions use dynamic form fields derived from the trained model feature list.
- Batch predictions accept a CSV file with the same feature columns and generate a downloadable results file.

## UI/UX Decisions
- Custom visual theme using warm neutrals and coral accents (no default fonts).
- Components: hero, panels, stats, and a dashboard-style layout.
- Page-load stagger animations implemented in `app/static/js/main.js`.

## Security and Production Notes
- CSRF protection is enabled for all POST requests.
- Session cookies are HTTP-only and configurable for secure mode.
- Use environment variables for secrets and DB credentials (`.env.example`).
- For production, run with waitress (`waitress-serve --call wsgi:app`).
- Optional: set `USE_SQLITE=1` for a quick local run without MySQL.

## How To Extend
- Add model versioning in `ModelArtifact` if you want multiple trained models.
- Add more advanced ML pipelines in `scripts/train_model.py`.
- Add admin actions (user management, model promotion) in `app/admin/routes.py`.

## Files Changed / Added
- `app/__init__.py`
- `app/config.py`
- `app/extensions.py`
- `app/models.py`
- `app/utils/auth.py`
- `app/utils/model.py`
- `app/auth/*`
- `app/main/*`
- `app/predict/*`
- `app/admin/*`
- `app/templates/*`
- `app/static/*`
- `scripts/init_db.py`
- `scripts/train_model.py`
- `run.py`, `wsgi.py`
- `requirements.txt`, `.env.example`, `README.md`

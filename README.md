# OncoLens (Cancer Prediction)

OncoLens is a production-minded Flask + MySQL web app that delivers secure, user-based access to cancer prediction models trained on Kaggle datasets.

## Features
- Role-based authentication with admin-only console
- Manual prediction form plus batch CSV scoring
- Model metadata tracking and prediction audit trail
- Clean Flask blueprint structure with CSRF protection

## Quick Start
1. Create and activate a virtual environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure environment variables (copy `.env.example` and update values).
4. Create the database tables and an admin user:
   ```bash
   python scripts/init_db.py
   ```
5. Download a Kaggle cancer dataset and place the CSV in `data/`.
6. Train the model:
   ```bash
   python scripts/train_model.py --dataset data/your_dataset.csv --target your_target_column
   ```
7. Run the app:
   ```bash
   python run.py
   ```

Optional for local development without MySQL:
```
USE_SQLITE=1
```

## Production
Use a production WSGI server (example with waitress):
```bash
waitress-serve --call wsgi:app
```

## Notes
- The training script expects numeric feature columns. Non-numeric columns are ignored.
- If your target column is not named `target`, `label`, `diagnosis`, `class`, `outcome`, or `cancer`, pass `--target` explicitly.
- Batch CSV uploads must contain the same feature columns used during training.

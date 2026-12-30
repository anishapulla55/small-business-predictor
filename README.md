# Small Business Loan Intelligence

A full-stack machine learning application that evaluates 
historical small business loan default risk using calibrated
Random Forest predictions and explainable AI.

**Live Demo:** https://small-business-predictor.onrender.com/

## Features

- Loan default risk assessment
- Calibrated probability estimates
- Interactive analytics dashboard
- Persistent assessment history
- Global and individual SHAP explanations
- Model performance visualization
- Automated testing and Docker-based deployment

## Technology Stack

- Frontend: React, TypeScript, Tailwind CSS, Recharts
- Backend: Python, FastAPI, Pydantic
- Machine Learning: scikit-learn, pandas, NumPy, SHAP
- Database: PostgreSQL, SQLAlchemy, Alembic
- Infrastructure: Docker, GitHub Actions, Render, Neon

## Architecture

```mermaid
flowchart TD
    A[React Dashboard] --> B[FastAPI REST API]
    B --> C[ML Prediction Pipeline]
    C --> D[Probability Calibration]
    C --> E[SHAP Explainability]
    B --> F[(PostgreSQL)]
```

## Machine Learning

The model was developed using a historical SBA loan dataset
containing approximately 899,000 records.

The training pipeline includes:

- Data cleaning and preprocessing
- Temporal training, validation, and testing splits
- Class imbalance handling
- Random Forest classification
- Probability calibration
- F2-based decision threshold selection
- SHAP feature analysis

### Model Performance

Evaluated on 130,210 held-out loan records from 2007–2009.

| Metric | Result |
|---|---:|
| Baseline Accuracy | 60.93% |
| Model Accuracy | 74.07% |
| Balanced Accuracy | 76.22% |
| Default Precision | 62.15% |
| Default Recall | 86.05% |
| ROC-AUC | 0.8546 |
| F2 Score | 0.7991 |
| Uncalibrated Brier Score | 0.2226 |
| Calibrated Brier Score | 0.1450 |

## Local Development

Prerequisites:
- Docker
- Docker Compose

Create a `.env` file using `.env.example` as a template
and configure a local PostgreSQL password.

From the project root, run:

```bash
docker compose up -d --build
```

Open http://localhost:8080.

## Testing

```bash
docker compose exec -T api python -m pytest -v
```

GitHub Actions automatically builds the application and
runs backend tests and frontend validation.

## Deployment

The public application is hosted on Render with a Neon
PostgreSQL database. Anonymous browser sessions isolate
assessment history between visitors.

## Limitations

This project is intended for educational and research
purposes only. It uses historical loan data and has not
been validated for modern lending decisions or evaluated
comprehensively for algorithmic fairness.

SHAP explanations describe model behavior rather than
causal relationships. Use synthetic data only.

The original training dataset is not included in the
repository due to its size.

## Author

Anisha Pulla

Computer Science, Virginia Tech — May 2027

https://anishapulla.com
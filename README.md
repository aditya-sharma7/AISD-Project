# AI-Driven Multilingual Phishing Detection System

This project implements a practical phishing detection stack for low-digital-literacy users across email, SMS, and chat apps such as WhatsApp. It follows a hybrid architecture:

- Edge layer for low-latency, privacy-preserving, offline-first scoring.
- Cloud layer for deeper analysis, OCR, URL reputation, and final verdicts.
- Community feedback loop for continuous improvement and retraining.

## Core capabilities

- Hindi, English, and Hinglish-aware text processing
- Edge-friendly detector under a strict size budget path
- Explainable warnings with suspicious keyword highlights
- Privacy-first processing with consent-aware storage
- FastAPI backend and a simple web demo

## Quick start

1. Open the project folder first:

```bash
cd "/Users/adityasharma/Desktop/AISD Project"
```

2. Create a virtual environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If your default `python3` is older than 3.11, use Python 3.11 or newer. The project has been checked with a Python 3.13 virtual environment path as well.

3. Start the backend:

```bash
uvicorn backend.app.main:app --reload
```

4. Open the demo:

- Visit `http://127.0.0.1:8000`
- Do not open `frontend/index.html` directly because the browser needs the FastAPI `/static` routes and `/api/analyze` endpoint.

## Project structure

- `backend/app/`: FastAPI app, edge detector, cloud analyzer, feedback loop
- `training/`: preprocessing, augmentation, dataset loading, training scripts
- `data/samples/`: example multilingual dataset
- `frontend/`: lightweight web UI
- `docs/`: architecture, implementation, testing, and deployment guides

## Notes on deployability

- The edge detector is designed to use a quantized compact model when present, but includes a robust fallback pipeline so the stack remains runnable in constrained environments.
- The cloud layer is production-ready in shape and integration points, with safe stubs for URL reputation and OCR when external services are unavailable.
- No raw message content is stored unless `consent_to_store` is explicitly enabled.

## Model paths included

- `training/train_edge.py`: lightweight TF-IDF + logistic baseline for quick iteration
- `training/train_edge_lstm.py`: compact PyTorch LSTM for on-device deployment
- `training/export_edge_onnx.py`: ONNX export for Android inference
- `training/train_cloud.py`: classical ensemble baseline
- `training/train_cloud_transformer.py`: transformer fine-tuning path for cloud deployment

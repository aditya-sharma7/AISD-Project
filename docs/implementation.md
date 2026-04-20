# Step-by-Step Implementation Guide

## 1. Prepare the environment

```bash
cd "/Users/adityasharma/Desktop/AISD Project"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Run every command from `/Users/adityasharma/Desktop/AISD Project`. If you run `pip install -r requirements.txt` from your home directory, pip may read the wrong file.

## 2. Train baseline models

```bash
python -m training.train_edge --dataset data/samples/messages.csv --output artifacts/edge_detector.joblib
python -m training.train_cloud --dataset data/samples/messages.csv --output artifacts/cloud_detector.joblib
```

## 3. Train production-oriented models

```bash
python -m training.train_edge_lstm --dataset data/samples/messages.csv --output-dir artifacts/edge_lstm
python -m training.export_edge_onnx --model-dir artifacts/edge_lstm --output artifacts/edge_lstm.onnx
python -m training.train_cloud_transformer --dataset data/samples/messages.csv --output-dir artifacts/cloud_transformer
```

Use the LSTM artifact for low-end Android deployment and the transformer model for cloud-side deep analysis.

## 4. Run the backend

```bash
uvicorn backend.app.main:app --reload
```

If the command fails, confirm the virtual environment is active and use:

```bash
python -m uvicorn backend.app.main:app --reload
```

## 5. Use the web demo

- Open `http://127.0.0.1:8000`
- Paste an SMS, email, or WhatsApp message
- Review edge result, final verdict, and explanation

## 6. Integrate with Android

### On-device edge path

- Convert the compact edge model to ONNX or TFLite.
- Bundle it in the Android app.
- Run local inference after text extraction from SMS, email body, or shared messages.
- Use cloud only when the local score is suspicious.

### Cloud API path

- Post suspicious messages to `/api/analyze`.
- Include screenshot path or uploaded image handling in production.
- Display final verdict and simple action guidance to the user.

## 7. Add production services

- Replace `URLReputationService` with VirusTotal or Google Safe Browsing.
- Replace file-based feedback storage with MongoDB or Firebase.
- Replace the classical cloud baseline with a transformer service fine-tuned on multilingual phishing data.

## 8. Retraining loop

- Export feedback from `/api/feedback/export`
- Merge with reviewed ground-truth labels
- Retrain edge and cloud models
- Quantize and redeploy the edge artifact

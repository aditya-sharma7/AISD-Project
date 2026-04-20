# Deployment Plan

## Edge deployment

1. Train the compact detector on multilingual phishing data.
2. Convert to ONNX or TFLite.
3. Apply dynamic or post-training quantization.
4. Ensure final model size stays under 25MB.
5. Bundle model and heuristic rules in the Android app.

## Cloud deployment

1. Package FastAPI service in Docker.
2. Deploy behind a managed API gateway.
3. Store feedback in MongoDB Atlas or Firebase.
4. Attach OCR and URL reputation providers.
5. Add monitoring for latency, false positives, and drift.

## Suggested production stack

- Frontend:
  - Android app for on-device SMS and share-sheet scanning
  - Optional web dashboard for support teams
- Backend:
  - FastAPI
  - Gunicorn/Uvicorn workers
  - Docker + Kubernetes or Cloud Run
- Data:
  - MongoDB or Firebase
  - Object storage only for user-consented screenshots
- ML Ops:
  - scheduled retraining job
  - shadow evaluation before rollout
  - signed model versioning for edge updates

## Privacy safeguards

- Default to no raw content storage.
- Hash device identifiers if analytics are needed.
- Encrypt feedback and any opted-in message samples.
- Minimize cloud uploads by gating them behind edge suspicion thresholds.

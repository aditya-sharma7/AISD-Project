# Testing Strategy

## Metrics

- Precision: avoid falsely alarming users too often
- Recall: catch as many phishing attempts as possible
- F1 score: balance phishing capture and false alarms
- Latency:
  - edge target under 500ms
  - cloud target under 2s with OCR and URL checks

## Test layers

### 1. Offline model evaluation

- Split multilingual dataset by channel and language
- Report precision, recall, and F1 for:
  - English
  - Hindi
  - Hinglish
  - SMS
  - Email
  - WhatsApp

### 2. Adversarial content tests

- Obfuscated URLs
- Mixed scripts
- Unicode tricks
- Social pressure attacks
- Fake banking alerts

### 3. API tests

- Health checks
- End-to-end analysis
- Feedback submission with and without consent

### 4. Device performance tests

- Measure memory on low-end Android hardware
- Measure cold-start and warm-start inference
- Validate offline behavior without network

## Success criteria

- Edge precision >= 0.85
- Edge recall >= 0.80
- Cloud F1 >= 0.90 after retraining on real data
- Edge latency < 500ms on target devices

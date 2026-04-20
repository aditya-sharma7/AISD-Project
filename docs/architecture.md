# System Architecture

## Text architecture diagram

```text
User Message / Screenshot
        |
        v
[ Edge Layer on Device ]
  - Lightweight text classifier
  - Sender and URL heuristics
  - Urgency keyword detection
  - Simple risk score + plain-language warning
        |
        | only if suspicious or user requests deep scan
        v
[ Cloud Layer ]
  - Stronger text classifier
  - OCR for screenshot phishing
  - URL reputation lookup
  - Ensemble scoring + final verdict
        |
        v
[ User Alert ]
  - Safe / Suspicious / Phishing
  - Highlight risky words
  - Suggest next action in simple language
        |
        v
[ Community Feedback Loop ]
  - User reports safe/phishing
  - Consent-aware storage
  - Retraining pipeline
  - Periodic model refresh
```

## Layer-by-layer explanation

### 1. Edge layer

- Runs on-device for privacy and offline use.
- Uses a lightweight text model plus fast heuristics.
- Targets sub-500ms response on low-end Android devices.
- Produces:
  - risk score
  - verdict
  - suspicious term highlights
  - simple warning such as "This message may be a scam"

### 2. Cloud layer

- Activated only for suspicious inputs or manual deep scan.
- Performs stronger multimodal analysis:
  - text classification
  - OCR for screenshots
  - URL intelligence
- Combines signals with an ensemble for the final verdict.

### 3. Feedback loop

- Lets users label messages as safe or phishing.
- Stores raw content only with consent.
- Aggregates feedback into retraining datasets.
- Supports continuous learning for Hindi, English, and Hinglish drift.

## Privacy model

- Edge layer analyzes text locally first.
- Suspicious messages are sent to cloud only when needed.
- Raw content is not persisted unless the user opts in.
- Feedback API can operate in a non-storage mode to preserve privacy.

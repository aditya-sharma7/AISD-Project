# Dataset Structure

## Required schema

Use a tabular dataset with one row per message:

| column | description |
| --- | --- |
| `id` | unique message identifier |
| `channel` | `sms`, `email`, `whatsapp`, `chat` |
| `language` | `english`, `hindi`, `hinglish` |
| `text` | cleaned message content |
| `label` | `safe` or `phishing` |
| `source_type` | `real`, `synthetic`, `reported` |

## Recommended data sources

- Public SMS spam datasets
- Enron-style legitimate email corpora
- Curated phishing emails
- NGO or telecom complaint datasets
- User-reported phishing samples with consent

## Multilingual preparation

- Keep original Hindi text
- Preserve English spelling variants
- Add Hinglish transliterations
- Include channel-specific cues:
  - email subjects
  - SMS sender IDs
  - WhatsApp conversational tone

## Example samples

See [messages.csv](/Users/adityasharma/Desktop/AISD%20Project/data/samples/messages.csv) for the starter dataset.

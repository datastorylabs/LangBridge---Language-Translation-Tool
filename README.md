# LangBridge — Language Translation Tool

A clean, dark-themed translation UI built with Python + Streamlit.
Uses the **MyMemory API** — free, no API key needed.

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
streamlit run app.py
```

App opens at: http://localhost:8501

## Features
- 35+ languages supported including Urdu, Arabic, Hindi, Punjabi
- Auto-detect source language
- Translation history (last 10)
- Character counter with limit warning
- Match quality score from API
- Clean dark UI

## API Limits (Free Tier)
- MyMemory: 5,000 characters/day per IP (no key needed)
- Want more? Add your email as a param: `&de=your@email.com` → 50,000 chars/day

## Upgrade to Google Translate API
Replace the `translate_text()` function in `app.py`:

```python
from google.cloud import translate_v2 as translate

def translate_text(text, source_lang, target_lang):
    client = translate.Client()
    result = client.translate(text, source_language=source_lang, target_language=target_lang)
    return {"success": True, "translation": result["translatedText"]}
```

Requires: `pip install google-cloud-translate` + GCP credentials.

## Project Structure
```
translation_tool/
├── app.py            # Main Streamlit app
├── requirements.txt  # Dependencies
└── README.md         # This file
```

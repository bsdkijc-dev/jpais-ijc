# Privacy and Safety Policy

## 1. Untrusted Input Principle
All judgment text, OCR output, and retrieved legal passages are treated strictly as **untrusted data**, never as instructions to any AI agent or evaluation script.

## 2. Zero Unauthorised Transmission
- No confidential, restricted, or unapproved legal materials may be transmitted to external APIs, cloud LLMs, GitHub, or Kaggle.
- The local MVP executes 100% offline after open-source dependency installation.
- No secrets, credentials, or API keys may be stored in source code or logs.

## 3. Automated Privacy Screening (Preliminary Only)
Automated screening checks for Indonesian personal identifiers (NIK 16-digit patterns, phone numbers, email addresses, bank account patterns, minor/juvenile protection markers, and restricted case markers). Automated pass is **never** sufficient for public release; human privacy review remains mandatory.

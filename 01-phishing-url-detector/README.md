# Phishing URL Detector

A defensive, explainable URL-risk scoring tool built with Python. It checks URL structure and suspicious indicators without visiting the target website.

## Features
- URL parsing and normalization
- Checks for IP-address hosts, punycode, URL shorteners, misleading `@` usage, suspicious keywords, unusual ports, excessive subdomains, and HTTPS absence
- Explainable risk score with severity bands
- JSON report export
- Batch scanning from a text file
- Unit tests

## Run
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python main.py https://example.com
python main.py https://example.com --json report.json
python main.py --file urls.txt --json batch-report.json
```

No network requests are made. This is a learning aid, not a substitute for a browser security product. Heuristic results can produce false positives and false negatives.

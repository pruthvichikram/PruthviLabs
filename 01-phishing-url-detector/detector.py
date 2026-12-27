"""Explainable, offline URL risk heuristics. Does not fetch or open URLs."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from urllib.parse import urlsplit, unquote
import ipaddress
import re

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly"}
SUSPICIOUS_WORDS = {"login", "verify", "account", "secure", "update", "password", "wallet",
                    "payment", "signin", "banking", "confirm", "support"}
@dataclass
class Finding:
    rule: str
    points: int
    detail: str

@dataclass
class Report:
    input_url: str
    normalized_url: str
    hostname: str
    score: int
    verdict: str
    findings: list[dict]

def analyze_url(raw_url: str) -> Report:
    raw_url = raw_url.strip()
    if not raw_url:
        raise ValueError("URL cannot be empty")
    candidate = raw_url if "://" in raw_url else "http://" + raw_url
    try:
        parts = urlsplit(candidate)
        host = (parts.hostname or "").lower().rstrip(".")
        _ = parts.port  # forces invalid-port validation
    except ValueError as exc:
        raise ValueError(f"Invalid URL: {exc}") from exc
    if not host or " " in host:
        raise ValueError("Please enter a valid URL with a hostname")

    findings: list[Finding] = []
    def add(rule: str, points: int, detail: str):
        findings.append(Finding(rule, points, detail))

    try:
        ipaddress.ip_address(host)
        add("IP address host", 20, "The URL uses a raw IP address instead of a domain name.")
    except ValueError:
        pass
    if host in SHORTENERS:
        add("URL shortener", 15, "Shortened links hide the final destination.")
    if host.startswith("xn--") or ".xn--" in host:
        add("Punycode hostname", 20, "Internationalized hostname may visually resemble another domain.")
    if "@" in parts.netloc:
        add("At-sign in authority", 25, "Text before @ can mislead readers; the actual host is after it.")
    if parts.scheme.lower() != "https":
        add("No HTTPS", 8, "The URL does not use HTTPS.")
    labels = host.split(".")
    if len(labels) >= 5:
        add("Many subdomains", 10, "The hostname contains an unusually large number of labels.")
    if len(host) > 45:
        add("Long hostname", 8, "The hostname is unusually long.")
    if parts.port and parts.port not in (80, 443):
        add("Unusual port", 10, f"The URL uses port {parts.port}.")
    decoded = unquote((parts.path + "?" + parts.query).lower())
    hits = sorted(w for w in SUSPICIOUS_WORDS if w in decoded)
    if hits:
        add("Sensitive-action keywords", min(15, 5 + 2 * len(hits)),
            "URL path/query contains: " + ", ".join(hits))
    if re.search(r"%[0-9a-fA-F]{2}", parts.path):
        add("Encoded path characters", 5, "The path contains percent-encoded characters.")
    score = min(100, sum(f.points for f in findings))
    verdict = "Low" if score < 20 else "Moderate" if score < 40 else "High"
    normalized = parts.geturl()
    return Report(raw_url, normalized, host, score, verdict, [asdict(f) for f in findings])

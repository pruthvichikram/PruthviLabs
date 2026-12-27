"""Local password quality heuristics. Password is never written to disk."""
import math
import re

COMMON = {"password", "password123", "12345678", "qwerty123", "admin123", "letmein"}

def audit_password(password: str) -> dict:
    if not isinstance(password, str):
        raise TypeError("Password must be text")
    if not password:
        raise ValueError("Password cannot be empty")
    pool = 0
    pool += 26 if re.search(r"[a-z]", password) else 0
    pool += 26 if re.search(r"[A-Z]", password) else 0
    pool += 10 if re.search(r"\d", password) else 0
    pool += 32 if re.search(r"[^A-Za-z0-9]", password) else 0
    entropy = len(password) * math.log2(pool) if pool else 0
    lower = password.lower()
    issues, tips = [], []
    if len(password) < 12:
        issues.append("Password is shorter than 12 characters.")
        tips.append("Use at least 12–16 characters; longer is generally better.")
    if pool < 3:
        issues.append("Password uses limited character variety.")
        tips.append("Use a mix of upper/lowercase letters, numbers, and symbols, or a long passphrase.")
    if lower in COMMON:
        issues.append("Password matches a common weak example.")
        tips.append("Avoid common words and predictable passwords.")
    if re.search(r"(.)\1{2,}", password):
        issues.append("Password contains a character repeated three or more times.")
        tips.append("Avoid repeated characters.")
    if re.search(r"(0123|1234|2345|abcd|qwerty)", lower):
        issues.append("Password contains a predictable sequence.")
        tips.append("Avoid keyboard patterns and sequences.")
    if re.search(r"(19|20)\d{2}", password):
        issues.append("Password may contain a year.")
        tips.append("Avoid easily guessed years and personal information.")
    score = 0
    score += min(40, len(password) * 3)
    score += min(30, max(0, pool - 26) * 10)
    score += 20 if entropy >= 60 else 10 if entropy >= 40 else 0
    score -= min(40, len(issues) * 10)
    score = max(0, min(100, score))
    label = "Weak" if score < 40 else "Fair" if score < 65 else "Strong" if score < 85 else "Very strong"
    if not tips:
        tips.append("Good result. Use a unique password for every account and store it in a reputable password manager.")
    return {"length": len(password), "score": score, "rating": label,
            "estimated_entropy_bits": round(entropy, 1), "issues": issues, "recommendations": tips}

import re

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
URL_RE = re.compile(
    r"(?:https?://|www\.)\S+"
    r"|\b(?:[A-Za-z0-9-]+\.)+(?:com|in|dev|io|org|net|co|me|app|ai)\b(?:/\S*)?"
)
# digits mixed with spaces, dots, dashes and brackets (never across lines)
PHONE_RE = re.compile(r"\(?\+?\d[\d ().\-\t]{7,}\d")

# tech names that look like domains; add more if you see them turn into [LINK]
SAFE_DOMAINS = {"socket.io"}


def _url_sub(m):
    s = m.group(0)
    if s.lower().rstrip(".,;)") in SAFE_DOMAINS:
        return s
    return "[LINK]"


def _phone_sub(m):
    s = m.group(0)
    digits = sum(c.isdigit() for c in s)
    if digits < 9 or digits > 15:
        return s
    groups = re.findall(r"\d+", s)
    if all(re.fullmatch(r"(?:19|20)\d\d", g) for g in groups):
        return s
    return "[PHONE]"


def redact_text(text):
    """Remove emails, links and phone numbers. Names, employers and skills are kept."""
    if not text:
        return text
    text = EMAIL_RE.sub("[EMAIL]", text)
    text = URL_RE.sub(_url_sub, text)
    text = PHONE_RE.sub(_phone_sub, text)
    return text
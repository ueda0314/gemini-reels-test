"""Research URL policy shared by the fetcher, Claude hook and source checks."""
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent


def allowed(url):
    try:
        parsed = urlsplit(url)
        host = parsed.hostname or ""
        path = unquote(parsed.path or "/")
        if (parsed.scheme != "https" or parsed.username or parsed.password
                or parsed.port not in (None, 443) or not host
                or "\\" in path or "%" in path or any(p in (".", "..") for p in path.split("/"))
                or any(ord(c) < 32 or ord(c) == 127 for c in url + path)):
            return False
        restricted = {"community", "communities", "forums", "forum", "comments", "discussions", "discussion", "profiles", "users"}
        if any(p.lower() in restricted for p in path.split("/")):
            return False
        if any(k.lower() in ("access_token", "token", "api_key", "client_secret", "password") for k in parse_qs(parsed.query)):
            return False
    except (ValueError, TypeError):
        return False
    for line in (ROOT / "research/trusted_sites.txt").read_text(encoding="utf-8").splitlines():
        rule = line.split("#", 1)[0].strip()
        if not rule:
            continue
        domain, _, prefix = rule.partition("/")
        if host == domain.lower():
            base = "/" + prefix.rstrip("/")
            if not prefix or path == base or path.startswith(base + "/"):
                return True
    return False

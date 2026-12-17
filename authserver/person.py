"""Stands in for the person at the browser: open the sign-in page, type a name, read the redirect.
Book: Chapter 10, section 10.5
Run: python -m ch10.host sam 3
"""
import html
import re
from urllib.parse import parse_qs, urljoin, urlsplit

import httpx
from mcp.client.auth import AuthorizationCodeResult


def sign_in(authorization_url: str, person: str) -> AuthorizationCodeResult:
    """The code, state and iss the issuer put on the redirect back (nobody listens there)."""
    with httpx.Client(follow_redirects=False, timeout=10) as browser:
        form = browser.get(authorization_url)
        fields = {name: html.unescape(value) for name, value in
                  re.findall(r'name="(\w+)" value="([^"]*)"', form.text)}
        done = browser.post(urljoin(authorization_url, "/authorize"),
                            data={**fields, "username": person})
    if not done.is_redirect:
        raise RuntimeError(f"sign-in failed: HTTP {done.status_code} {done.text}")
    back = {k: v[0] for k, v in parse_qs(urlsplit(done.headers["location"]).query).items()}
    return AuthorizationCodeResult(code=back["code"], state=back.get("state"), iss=back.get("iss"))

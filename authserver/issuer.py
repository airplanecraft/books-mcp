"""A demo OAuth issuer for this book (do not deploy it): authorization code, PKCE, resource, iss.
Book: Chapter 10, section 10.1
Run: python -m authserver.issuer
"""
# Plumbing (K1 rule 3): the book says what this file does and does not print it.
import base64
import hashlib
import html
import secrets
import time
from urllib.parse import urlencode

import jwt
import uvicorn
from starlette.applications import Starlette
from starlette.responses import HTMLResponse, JSONResponse, RedirectResponse
from starlette.routing import Route

from authserver.config import CLIENTS, ISSUER, JWK, KEY, METADATA, ROLES, TTL

CODES: dict[str, dict] = {}  # one-time codes, in memory, for 60 seconds
FIELDS = ["client_id", "redirect_uri", "state", "code_challenge", "resource", "scope"]


def refuse(why: str, status: int = 400) -> JSONResponse:
    print(f"issuer: {status} {why}", flush=True)
    return JSONResponse({"error": "invalid_request", "error_description": why}, status)


async def metadata(request) -> JSONResponse:
    return JSONResponse(METADATA)


async def jwks(request) -> JSONResponse:
    return JSONResponse({"keys": [JWK]})


async def authorize(request):
    """GET shows a sign-in form; POST signs the person in and redirects back with a code."""
    q = request.query_params if request.method == "GET" else await request.form()
    if q.get("redirect_uri") not in CLIENTS.get(q.get("client_id", ""), []):
        return refuse("unknown client_id or redirect_uri")  # never redirect anywhere else
    if q.get("code_challenge_method") != "S256" or not q.get("code_challenge"):
        return refuse("PKCE with S256 is required")
    if not q.get("resource"):
        return refuse("the resource parameter is required")
    if request.method == "GET":  # the request rides along in hidden fields
        hidden = "".join(f'<input type="hidden" name="{f}" value="{html.escape(q.get(f, ""))}">'
                         for f in FIELDS + ["code_challenge_method"])
        return HTMLResponse(f'<form method="post" action="/authorize">{hidden}'
                            '<input name="username"><button>Sign in</button></form>')
    person = q.get("username", "")
    if person not in ROLES:  # a demo: a known name is enough, there are no passwords
        return HTMLResponse("Unknown user", 401)
    granted = [s for s in q.get("scope", "").split() if s in ROLES[person]]  # the role caps it
    code = secrets.token_urlsafe(24)
    CODES[code] = {**{f: q.get(f) for f in FIELDS}, "sub": person, "scope": " ".join(granted),
                   "exp": time.time() + 60}
    back = {"code": code, "state": q.get("state", ""), "iss": ISSUER}  # RFC 9207: who answered
    return RedirectResponse(f"{q['redirect_uri']}?{urlencode(back)}", 302)


async def token(request) -> JSONResponse:
    """Trade a code and its PKCE verifier for a signed access token whose audience is the resource."""
    f = await request.form()
    c = CODES.pop(f.get("code", ""), None)  # pop: a code works once
    if f.get("grant_type") != "authorization_code" or not c or c["exp"] < time.time():
        return refuse("code unknown, used or expired")
    if (f.get("client_id"), f.get("redirect_uri")) != (c["client_id"], c["redirect_uri"]):
        return refuse("client_id or redirect_uri differs from the authorization request")
    digest = hashlib.sha256(f.get("code_verifier", "").encode()).digest()
    if base64.urlsafe_b64encode(digest).rstrip(b"=").decode() != c["code_challenge"]:
        return refuse("code_verifier does not match code_challenge")
    if f.get("resource") != c["resource"]:
        return refuse("resource differs from the authorization request")
    now = int(time.time())
    claims = {"iss": ISSUER, "sub": c["sub"], "aud": c["resource"], "client_id": c["client_id"],
              "scope": c["scope"], "iat": now, "exp": now + TTL, "jti": secrets.token_hex(8)}
    access = jwt.encode(claims, KEY, algorithm="RS256", headers={"kid": JWK["kid"]})
    return JSONResponse({"access_token": access, "token_type": "Bearer", "expires_in": TTL,
                         "scope": c["scope"]}, headers={"Cache-Control": "no-store"})


app = Starlette(routes=[
    Route("/.well-known/oauth-authorization-server", metadata),
    Route("/jwks", jwks),
    Route("/authorize", authorize, methods=["GET", "POST"]),
    Route("/token", token, methods=["POST"]),
])

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8790)

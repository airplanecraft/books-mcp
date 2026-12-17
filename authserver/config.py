"""What the demo issuer knows: one pre-registered client, two people and their roles, one signing key.
Book: Chapter 10, section 10.1
Run: python -m authserver.issuer
"""
# A demo issuer for this book; do not deploy it. It runs on plain http on 127.0.0.1 (the
# specification wants HTTPS for every authorization server endpoint), asks for no password,
# and keeps its codes in memory.
import json
import os

from cryptography.hazmat.primitives.asymmetric import rsa
from jwt.algorithms import RSAAlgorithm

ISSUER = "http://127.0.0.1:8790"
CLIENTS = {"brackenfold-host": ["http://127.0.0.1:8799/callback"]}  # client ID -> redirect URIs
SCOPES = ["catalog:read", "orders:write", "stock:write"]
ROLES = {"alice": {"catalog:read", "orders:write"},  # a customer (fictional)
         "bram": {"catalog:read", "orders:write"},  # another customer (fictional, chapter 11)
         "sam": set(SCOPES)}  # a member of staff (fictional)
TTL = int(os.environ.get("AUTHSERVER_TTL", "600"))  # seconds a token lives

KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)  # a new key each start
JWK = {**json.loads(RSAAlgorithm.to_jwk(KEY.public_key())), "kid": "demo-1", "use": "sig", "alg": "RS256"}

METADATA = {
    "issuer": ISSUER,
    "authorization_endpoint": f"{ISSUER}/authorize",
    "token_endpoint": f"{ISSUER}/token",
    "jwks_uri": f"{ISSUER}/jwks",
    "response_types_supported": ["code"],
    "grant_types_supported": ["authorization_code"],
    "code_challenge_methods_supported": ["S256"],
    "token_endpoint_auth_methods_supported": ["none"],
    "scopes_supported": SCOPES,
    "authorization_response_iss_parameter_supported": True,
}

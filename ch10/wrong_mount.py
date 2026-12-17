"""The wrong way to mount the per-tool scopes: add_middleware puts them in front of authentication.
Book: Chapter 10, section 10.4
Run: python -m pytest -q tests/test_ch10.py
"""
# To serve it: sh ch10/probe.sh wrong-mount (the issuer, then uvicorn --factory ch10.wrong_mount:wrong_app).
from brackenfold.auth import Starlette, protected_app


# region: wrong-mount
def wrong_app() -> Starlette:
    app = protected_app()
    gate = app.user_middleware.pop()  # ① ToolScopes, mounted the right way
    app.add_middleware(gate.cls, **gate.kwargs)  # ② the wrong way: first
    return app
# endregion

# Chapter 10: Who is calling? Authorization

Run this chapter as the book shows it: `git checkout ch10` (the repository at the end of chapter 10).
`sh ch10/probe.sh alice`, `sam` and `ask` run our host and the model (18 recorded calls in all); `OFFLINE=1` replays them. Every other case calls no model. You need `curl` and `openssl`.

`authserver/` is a demo issuer for this book; do not deploy it. It runs on plain http on 127.0.0.1, asks for no password and keeps everything in memory.

| File | Listing | What it does | Run |
|---|---|---|---|
| `brackenfold/auth.py` | 10.1, 10.3 | The shop's server as an OAuth resource server on 127.0.0.1:8765: the token check and the protected app | `uv run python -m brackenfold.auth` |
| `ch10/probe.sh` | 10.2 | curl against the issuer and the server, one case per run: `discover`, `calls`, `state`, `wrong-mount`, `alice`, `sam`, `ask`; gets tokens by hand; prints both logs at the end | `sh ch10/probe.sh calls` |
| `brackenfold/scopes.py` | 10.4 | The check per tool: reads `Mcp-Name`, answers 403 with `scope=` | `sh ch10/probe.sh calls` |
| `ch10/wrong_mount.py` | 10.5 | The same check mounted with `add_middleware`, in front of authentication | `sh ch10/probe.sh wrong-mount` |
| `host/oauth.py` | 10.6 | `OAuthClientProvider` with a pre-registered client; a tool box that tells the model why a call was refused | `sh ch10/probe.sh sam` |
| `ch10/host.py` | 10.7 | The staff task through the model, signed in as alice or sam | `sh ch10/probe.sh ask` |
| `brackenfold/staff.py` | (not printed) | `update_stock`, the tool for staff | `sh ch10/probe.sh calls` |
| `authserver/config.py`, `authserver/issuer.py` | (not printed) | The demo issuer on 127.0.0.1:8790: metadata, keys, sign-in, tokens | `uv run python -m authserver.issuer` |
| `authserver/person.py` | (not printed) | Stands in for the person at the browser | `sh ch10/probe.sh sam` |
| `brackenfold/server.py` | (not printed) | `build()` passes the token check and `AuthSettings` to the SDK and adds `update_stock` | `uv run python -m brackenfold.auth` |
| `tests/test_ch10.py` | (not printed) | The protected app in process, with tokens signed by the issuer's key: 401, 403, 200, the wrong mount, exercise 2 | `uv run pytest -q tests/test_ch10.py` |

Settings used in this chapter: `AUTHSERVER_TTL` (seconds a token lives, default 600). Ports: 8765 (the server), 8790 (the issuer), 8799 (the redirect address; nothing listens there).

Key output (recorded): `alice update_stock: HTTP/1.1 403 Forbidden www-authenticate: Bearer error="insufficient_scope", scope="stock:write", ...`

Exercises: `solutions/ch10_ex1.txt` (a case for `ch10/probe.sh`; run with `AUTHSERVER_TTL=5`), `solutions/ch10_ex2.py` (checked by `uv run pytest -q tests/test_ch10.py`), `solutions/ch10_ex3.txt` (a case for `ch10/probe.sh`). `solutions/ch10_ex3.py` is a left-over file with only its header.

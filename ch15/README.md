# Brackenfold end to end

Check out `ch15`. For the recorded handoff use `uv run python -m ch15.handoff`. It starts both SDK servers in memory, gives the scripted customer a fixed date and creates two temporary databases. Key output: `O-1009: already scheduled for 2026-12-24 (BK2, 1 parcel).`

| File | Listing | Operation |
|---|---|---|
| `ch15/connected.py` | 15.1 | One protected HTTP client and one local stdio client, then a separate staff session. |
| `ch15/handoff.py` | 15.2 | A real shop order, a collection, its retry and a declined request in memory. |
| `tarrowby/booking.py` | 15.3, 15.4, 15.5 | Ask about the collection, accept a dated form and persist the booking. |

`uv run python -m ch15.run_demo` is a separate loopback integration entry point. It needs ports 8765 and 8790 and uses the book's fictional identities. The local integration recording in this chapter uses the in-memory path. `uv run pytest -q tests/test_ch15.py` checks both exercises in `solutions/ch15_ex1.py` and `solutions/ch15_ex2.py`. External hosts, public deliveries and model choices on the twelve-tool set were outside this recording.

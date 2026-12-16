# Connect 4 (PEP 8 Web Server Refactor)

A two-player browser-based Connect 4 game powered by Python's built-in HTTP server (`http.server`), comparing an unformatted original implementation (`connect4_original.py`) with a PEP 8-compliant refactored version (`connect4.py`).

## Repository Contents
- `connect4_original.py` — Original web-server Connect 4 implementation (runs on port `8000`)
- `connect4.py` — Refactored, PEP 8-compliant web-server implementation (runs on port `8001`)
- `lint_before.txt` — Linter report for `connect4_original.py`
- `lint_after.txt` — Linter report for `connect4.py` (clean)
- `REFLECTION.md` — Summary of refactoring changes and lessons learned
- `README.md` — Project overview and instructions
- `.gitignore` — Ignored Python and system files

## How to Run

Make sure Python 3 is installed (no external packages required).

Run the refactored PEP 8 version:
```bash
python3 connect4.py
```
Then open `http://localhost:8001` in your browser (if it does not open automatically).

Or run the original version:
```bash
python3 connect4_original.py
```
Then open `http://localhost:8000` in your browser.

## How to Play
- Player `X` (Red) goes first, followed by Player `O` (Yellow).
- Click a column button (`0`–`6`) at the top of the board to drop a disc.
- Connect four discs horizontally, vertically, or diagonally to win, or click **Restart Game** to play again.

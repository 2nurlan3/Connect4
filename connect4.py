"""Web server implementation of Connect 4 following PEP 8 style guidelines."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from urllib.parse import parse_qs, urlparse
import webbrowser

ROWS = 6
COLUMNS = 7
EMPTY_CELL = "."
PLAYER_ONE = "X"
PLAYER_TWO = "O"
DEFAULT_PORT = 8001


def create_board():
    """Create an empty Connect 4 board."""
    return [[EMPTY_CELL for _ in range(COLUMNS)] for _ in range(ROWS)]


def drop_piece(board, column, player):
    """Drop a player's piece into the selected column.

    Returns the row index where the piece lands, or -1 if the column is full.
    """
    for row_index in range(ROWS - 1, -1, -1):
        if board[row_index][column] == EMPTY_CELL:
            board[row_index][column] = player
            return row_index
    return -1


def check_direction_win(board, start_row, start_col, delta_row, delta_col, player):
    """Check if four matching pieces exist starting from a cell in a direction."""
    for step in range(4):
        row_idx = start_row + step * delta_row
        col_idx = start_col + step * delta_col
        if (
            row_idx < 0
            or row_idx >= ROWS
            or col_idx < 0
            or col_idx >= COLUMNS
            or board[row_idx][col_idx] != player
        ):
            return False
    return True


def has_won(board, player):
    """Return True if the given player has four connected pieces."""
    directions = (
        (0, 1),   # Horizontal
        (1, 0),   # Vertical
        (1, 1),   # Diagonal down-right
        (-1, 1),  # Diagonal up-right
    )
    for row_idx in range(ROWS):
        for col_idx in range(COLUMNS):
            for delta_row, delta_col in directions:
                if check_direction_win(
                    board, row_idx, col_idx, delta_row, delta_col, player
                ):
                    return True
    return False


def is_board_full(board):
    """Return True if the top row has no empty cells remaining."""
    return all(board[0][col_idx] != EMPTY_CELL for col_idx in range(COLUMNS))


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Connect 4 (PEP 8 Server)</title>
<style>
body {
    font-family: Arial, sans-serif;
    background: #0f172a;
    color: #f8fafc;
    text-align: center;
    padding: 32px;
}
.controls {
    margin-bottom: 12px;
    display: inline-grid;
    grid-template-columns: repeat(7, 60px);
    gap: 6px;
}
.board {
    display: inline-grid;
    grid-template-columns: repeat(7, 60px);
    gap: 6px;
    background: #1d4ed8;
    padding: 12px;
    border-radius: 10px;
}
.cell {
    width: 60px;
    height: 60px;
    background: #0f172a;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 28px;
    font-weight: bold;
}
.cell.X { color: #ef4444; }
.cell.O { color: #facc15; }
button {
    padding: 8px;
    font-size: 16px;
    cursor: pointer;
    border-radius: 6px;
    border: none;
}
.restart-btn {
    margin-top: 16px;
    padding: 10px 22px;
    background: #22c55e;
    color: #052e16;
    font-weight: bold;
}
</style>
</head>
<body>
<h2>Connect 4 (PEP 8 - Server)</h2>
<div id="status"></div><br>
<div class="controls">
<button onclick="makeMove(0)">0</button>
<button onclick="makeMove(1)">1</button>
<button onclick="makeMove(2)">2</button>
<button onclick="makeMove(3)">3</button>
<button onclick="makeMove(4)">4</button>
<button onclick="makeMove(5)">5</button>
<button onclick="makeMove(6)">6</button>
</div><br>
<div id="board" class="board"></div><br>
<button class="restart-btn" onclick="resetGame()">Restart Game</button>
<script>
function renderState(state) {
    document.getElementById("status").textContent = state.status;
    const boardElement = document.getElementById("board");
    boardElement.innerHTML = "";
    for (let row = 0; row < 6; row++) {
        for (let col = 0; col < 7; col++) {
            const value = state.board[row][col];
            const cell = document.createElement("div");
            cell.className = "cell" + (value !== "." ? " " + value : "");
            cell.textContent = value === "." ? "" : value;
            boardElement.appendChild(cell);
        }
    }
}

async function makeMove(column) {
    const response = await fetch("/move?col=" + column);
    renderState(await response.json());
}

async function resetGame() {
    const response = await fetch("/reset");
    renderState(await response.json());
}

fetch("/state").then((res) => res.json()).then(renderState);
</script>
</body>
</html>
"""


class GameState:
    """Manage mutable Connect 4 game state for the HTTP server."""

    def __init__(self):
        self.reset()

    def reset(self):
        """Reset the board and turn back to Player X."""
        self.board = create_board()
        self.current_player = PLAYER_ONE
        self.game_over = False
        self.status = f"Player {self.current_player}'s turn"

    def apply_move(self, column):
        """Apply a column move if valid and update game status."""
        if self.game_over:
            return

        if not isinstance(column, int) or column < 0 or column >= COLUMNS:
            self.status = "Invalid column. Choose a number from 0 to 6."
            return

        placed_row = drop_piece(self.board, column, self.current_player)
        if placed_row == -1:
            self.status = "That column is full. Choose another column."
            return

        if has_won(self.board, self.current_player):
            self.status = f"Player {self.current_player} wins!"
            self.game_over = True
            return

        if is_board_full(self.board):
            self.status = "The game ended in a draw."
            self.game_over = True
            return

        self.current_player = (
            PLAYER_TWO if self.current_player == PLAYER_ONE else PLAYER_ONE
        )
        self.status = f"Player {self.current_player}'s turn"

    def to_dict(self):
        """Serialize current game state into a JSON-compatible dictionary."""
        return {
            "board": self.board,
            "turn": self.current_player,
            "status": self.status,
            "over": self.game_over,
        }


GAME_STATE = GameState()


class Connect4RequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler serving the Connect 4 UI and move endpoints."""

    def do_GET(self):
        """Handle incoming GET requests."""
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self._send_html(HTML_TEMPLATE)
        elif parsed.path == "/state":
            self._send_json(GAME_STATE.to_dict())
        elif parsed.path == "/reset":
            GAME_STATE.reset()
            self._send_json(GAME_STATE.to_dict())
        elif parsed.path == "/move":
            params = parse_qs(parsed.query)
            raw_col = params.get("col", [""])[0]
            try:
                column = int(raw_col)
            except ValueError:
                column = -1
            GAME_STATE.apply_move(column)
            self._send_json(GAME_STATE.to_dict())
        else:
            self.send_response(404)
            self.end_headers()

    def _send_html(self, html_content):
        payload = html_content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _send_json(self, data):
        payload = json.dumps(data).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format_str, *args):
        """Suppress default per-request stderr logs."""


def start_server(port=DEFAULT_PORT):
    """Start the Connect 4 HTTP server and open it in the browser."""
    server = ThreadingHTTPServer(("0.0.0.0", port), Connect4RequestHandler)
    url = f"http://localhost:{port}"
    print(f"Connect 4 server running at {url}")
    try:
        webbrowser.open(url)
    except Exception:
        pass
    try:
        server.serve_forever()
    finally:
        server.server_close()


if __name__ == "__main__":
    start_server()

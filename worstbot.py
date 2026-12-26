import tkinter as tk
import chess
import random

piece_values = {
    chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3,
    chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0,
}

def evaluate(board):
    score = 0
    for piece in board.piece_map().values():
        value = piece_values[piece.piece_type]
        if piece.color == chess.BLACK:
            score += value
        else:
            score -= value
    return score

def minimax(board, depth, alpha, beta):
    if board.is_checkmate():
        if board.turn == chess.BLACK:
            return -(10000 + depth)
        else:
            return 10000 + depth
    if board.is_game_over():
        return 0
    if depth == 0:
        return evaluate(board)

    if board.turn == chess.BLACK:
        best = -99999
        for move in board.legal_moves:
            board.push(move)
            best = max(best, minimax(board, depth - 1, alpha, beta))
            board.pop()
            alpha = max(alpha, best)
            if beta <= alpha:
                break
        return best
    else:
        best = 99999
        for move in board.legal_moves:
            board.push(move)
            best = min(best, minimax(board, depth - 1, alpha, beta))
            board.pop()
            beta = min(beta, best)
            if beta <= alpha:
                break
        return best

DEPTH = 3   # raise to 4 if it is fast enough on your computer

def choose_move(board):
    worst_score = 99999
    worst_moves = []
    for move in board.legal_moves:
        board.push(move)
        score = minimax(board, DEPTH - 1, -99999, 99999)
        board.pop()
        if score < worst_score:
            worst_score = score
            worst_moves = [move]
        elif score == worst_score:
            worst_moves.append(move)
    return random.choice(worst_moves)

SQUARE_SIZE = 80
LIGHT = "#f0d9b5"
DARK = "#b58863"
SELECTED = "#f6f669"
DOT = "#6a9b41"

SYMBOLS = {
    "P": "♙", "N": "♘", "B": "♗", "R": "♖", "Q": "♕", "K": "♔",
    "p": "♟", "n": "♞", "b": "♝", "r": "♜", "q": "♛", "k": "♚",
}

class ChessApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Worst Chess Bot")
        self.board = chess.Board()
        self.selected = None

        self.canvas = tk.Canvas(root, width=SQUARE_SIZE * 8, height=SQUARE_SIZE * 8)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_click)

        self.status = tk.Label(root, text="Your move (White)", font=("Arial", 14))
        self.status.pack(pady=5)
        self.draw()

    def draw(self):
        self.canvas.delete("all")
        targets = []
        if self.selected is not None:
            targets = [m.to_square for m in self.board.legal_moves
                       if m.from_square == self.selected]
        for row in range(8):
            for col in range(8):
                square = chess.square(col, 7 - row)
                x1 = col * SQUARE_SIZE
                y1 = row * SQUARE_SIZE
                x2 = x1 + SQUARE_SIZE
                y2 = y1 + SQUARE_SIZE
                if square == self.selected:
                    color = SELECTED
                elif (row + col) % 2 == 0:
                    color = LIGHT
                else:
                    color = DARK
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=color)
                piece = self.board.piece_at(square)
                if piece is not None:
                    self.canvas.create_text(
                        x1 + SQUARE_SIZE / 2, y1 + SQUARE_SIZE / 2,
                        text=SYMBOLS[piece.symbol()], font=("Arial", 48), fill="black")
                if square in targets:
                    cx = x1 + SQUARE_SIZE / 2
                    cy = y1 + SQUARE_SIZE / 2
                    self.canvas.create_oval(cx - 10, cy - 10, cx + 10, cy + 10,
                                            fill=DOT, outline=DOT)

    def on_click(self, event):
        if self.board.is_game_over() or self.board.turn != chess.WHITE:
            return
        col = event.x // SQUARE_SIZE
        row = event.y // SQUARE_SIZE
        square = chess.square(col, 7 - row)
        piece = self.board.piece_at(square)

        if self.selected is None:
            if piece is not None and piece.color == chess.WHITE:
                self.selected = square
        else:
            move = chess.Move(self.selected, square)
            moving_piece = self.board.piece_at(self.selected)
            if (moving_piece.piece_type == chess.PAWN
                    and chess.square_rank(square) == 7):
                move.promotion = chess.QUEEN
            if move in self.board.legal_moves:
                self.board.push(move)
                self.selected = None
                self.draw()
                if not self.check_game_over():
                    self.status.config(text="Bot is thinking...")
                    self.root.after(400, self.bot_move)
                return
            elif piece is not None and piece.color == chess.WHITE:
                self.selected = square
            else:
                self.selected = None
        self.draw()

    def bot_move(self):
        move = choose_move(self.board)
        self.board.push(move)
        self.draw()
        if not self.check_game_over():
            self.status.config(text="Your move (White)")

    def check_game_over(self):
        if self.board.is_game_over():
            self.status.config(text="Game over: " + self.board.result())
            return True
        return False

root = tk.Tk()
app = ChessApp(root)
root.mainloop()

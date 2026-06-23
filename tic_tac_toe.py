"""
Advanced Tic Tac Toe Game
Student: Shahzaib Malik | BSAI 4th Semester
Features: GUI (tkinter) + AI (Minimax) + Score Tracker
Python 3.x Compatible | Run in VS Code
"""

import tkinter as tk
from tkinter import messagebox
import random

# ─────────────────────────────────────────────
#  COLORS & CONSTANTS
# ─────────────────────────────────────────────
BG_COLOR      = "#1A1A2E"
PANEL_BG      = "#16213E"
BOARD_BG      = "#0F3460"
BTN_BG        = "#E94560"
BTN_FG        = "#FFFFFF"
X_COLOR       = "#E94560"   # Red for X
O_COLOR       = "#00D4FF"   # Cyan for O
CELL_BG       = "#1A1A2E"
CELL_HOVER    = "#0F3460"
WIN_COLOR     = "#F5A623"
TEXT_COLOR    = "#EAEAEA"
SCORE_BG      = "#0F3460"

CELL_SIZE     = 140
BOARD_SIZE    = CELL_SIZE * 3

# ─────────────────────────────────────────────
#  AI ENGINE (Minimax)
# ─────────────────────────────────────────────
def check_winner(board, player):
    wins = [
        [0,1,2],[3,4,5],[6,7,8],  # rows
        [0,3,6],[1,4,7],[2,5,8],  # cols
        [0,4,8],[2,4,6]           # diags
    ]
    for combo in wins:
        if all(board[i] == player for i in combo):
            return combo
    return None

def is_full(board):
    return all(cell != "" for cell in board)

def minimax(board, depth, is_maximizing, alpha, beta):
    if check_winner(board, "O"):
        return 10 - depth
    if check_winner(board, "X"):
        return depth - 10
    if is_full(board):
        return 0

    if is_maximizing:
        best = float('-inf')
        for i in range(9):
            if board[i] == "":
                board[i] = "O"
                score = minimax(board, depth+1, False, alpha, beta)
                board[i] = ""
                best = max(best, score)
                alpha = max(alpha, best)
                if beta <= alpha:
                    break
        return best
    else:
        best = float('inf')
        for i in range(9):
            if board[i] == "":
                board[i] = "X"
                score = minimax(board, depth+1, True, alpha, beta)
                board[i] = ""
                best = min(best, score)
                beta = min(beta, best)
                if beta <= alpha:
                    break
        return best

def best_ai_move(board, difficulty):
    empty = [i for i, v in enumerate(board) if v == ""]
    if not empty:
        return None

    if difficulty == "Easy":
        return random.choice(empty)
    elif difficulty == "Medium":
        # 60% smart, 40% random
        if random.random() < 0.6:
            return _smart_move(board, empty)
        return random.choice(empty)
    else:  # Hard
        return _smart_move(board, empty)

def _smart_move(board, empty):
    best_score = float('-inf')
    best_move  = empty[0]
    for i in empty:
        board[i] = "O"
        score = minimax(board, 0, False, float('-inf'), float('inf'))
        board[i] = ""
        if score > best_score:
            best_score = score
            best_move  = i
    return best_move


# ─────────────────────────────────────────────
#  GUI
# ─────────────────────────────────────────────
class TicTacToe:
    def __init__(self, root):
        self.root = root
        self.root.title("✖ Tic Tac Toe – Shahzaib Malik | BSAI 4th Sem")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)

        self.board       = [""] * 9
        self.game_over   = False
        self.vs_ai       = True
        self.difficulty  = tk.StringVar(value="Hard")
        self.scores      = {"X": 0, "O": 0, "Draw": 0}
        self.current     = "X"   # X always starts

        self._build_ui()
        self._draw_board()

    # ── Build UI ─────────────────────────────
    def _build_ui(self):
        # ── Title ──
        title_frame = tk.Frame(self.root, bg=BG_COLOR)
        title_frame.pack(pady=(16, 4))
        tk.Label(title_frame, text="✖  TIC TAC TOE  ○",
                 font=("Georgia", 22, "bold"),
                 bg=BG_COLOR, fg=TEXT_COLOR).pack()
        tk.Label(title_frame, text="Shahzaib Malik  |  BSAI 4th Semester",
                 font=("Helvetica", 9), bg=BG_COLOR, fg="#7F8C8D").pack()

        # ── Score Board ──
        score_frame = tk.Frame(self.root, bg=PANEL_BG, pady=10)
        score_frame.pack(fill=tk.X, padx=20, pady=8)

        self.score_labels = {}
        for player, label, color in [("X","Player X", X_COLOR),
                                      ("Draw","Draw","#BDC3C7"),
                                      ("O","AI / Player O", O_COLOR)]:
            col = tk.Frame(score_frame, bg=PANEL_BG)
            col.pack(side=tk.LEFT, expand=True)
            tk.Label(col, text=label, font=("Helvetica", 9),
                     bg=PANEL_BG, fg=color).pack()
            lbl = tk.Label(col, text="0", font=("Georgia", 26, "bold"),
                           bg=PANEL_BG, fg=color)
            lbl.pack()
            self.score_labels[player] = lbl

        # ── Turn Indicator ──
        self.turn_var = tk.StringVar(value="✖  Player X's Turn")
        self.turn_label = tk.Label(self.root, textvariable=self.turn_var,
                                    font=("Helvetica", 13, "bold"),
                                    bg=BG_COLOR, fg=X_COLOR)
        self.turn_label.pack(pady=(4, 0))

        # ── Canvas Board ──
        canvas_frame = tk.Frame(self.root, bg=BG_COLOR)
        canvas_frame.pack(padx=30, pady=10)

        self.canvas = tk.Canvas(canvas_frame,
                                 width=BOARD_SIZE, height=BOARD_SIZE,
                                 bg=BG_COLOR, highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<Motion>",   self._on_hover)

        # ── Mode Selection ──
        mode_frame = tk.Frame(self.root, bg=BG_COLOR)
        mode_frame.pack(pady=4)
        tk.Label(mode_frame, text="Mode:", bg=BG_COLOR, fg=TEXT_COLOR,
                 font=("Helvetica", 10)).pack(side=tk.LEFT, padx=6)

        self.mode_var = tk.StringVar(value="vs_ai")
        for text, val in [("vs AI", "vs_ai"), ("vs Player", "vs_player")]:
            tk.Radiobutton(mode_frame, text=text, variable=self.mode_var,
                           value=val, command=self._mode_changed,
                           bg=BG_COLOR, fg=TEXT_COLOR, selectcolor=PANEL_BG,
                           activebackground=BG_COLOR,
                           font=("Helvetica", 10)).pack(side=tk.LEFT, padx=4)

        # ── Difficulty ──
        diff_frame = tk.Frame(self.root, bg=BG_COLOR)
        diff_frame.pack(pady=2)
        tk.Label(diff_frame, text="Difficulty:", bg=BG_COLOR, fg=TEXT_COLOR,
                 font=("Helvetica", 10)).pack(side=tk.LEFT, padx=6)
        for d in ["Easy", "Medium", "Hard"]:
            tk.Radiobutton(diff_frame, text=d, variable=self.difficulty,
                           value=d, bg=BG_COLOR, fg=TEXT_COLOR,
                           selectcolor=PANEL_BG, activebackground=BG_COLOR,
                           font=("Helvetica", 10)).pack(side=tk.LEFT, padx=4)

        # ── Buttons ──
        btn_frame = tk.Frame(self.root, bg=BG_COLOR)
        btn_frame.pack(pady=12)
        btn_cfg = dict(bg=BTN_BG, fg=BTN_FG, font=("Helvetica", 11, "bold"),
                       relief=tk.FLAT, cursor="hand2", padx=20, pady=8)
        tk.Button(btn_frame, text="🔄  New Game",  command=self._new_game,   **btn_cfg).pack(side=tk.LEFT, padx=8)
        tk.Button(btn_frame, text="🗑  Reset Score", command=self._reset_scores, **btn_cfg).pack(side=tk.LEFT, padx=8)

    # ── Draw Board ───────────────────────────
    def _draw_board(self, winning_combo=None):
        self.canvas.delete("all")
        cs = CELL_SIZE

        for i in range(9):
            r, c = divmod(i, 3)
            x1, y1 = c*cs + 6, r*cs + 6
            x2, y2 = x1 + cs - 12, y1 + cs - 12

            # Cell bg
            fill = WIN_COLOR if (winning_combo and i in winning_combo) else CELL_BG
            self.canvas.create_rectangle(x1, y1, x2, y2,
                                          fill=fill, outline=BOARD_BG, width=3,
                                          tags=f"cell_{i}")

            val = self.board[i]
            cx, cy = c*cs + cs//2, r*cs + cs//2
            if val == "X":
                self._draw_x(cx, cy, winning_combo and i in winning_combo)
            elif val == "O":
                self._draw_o(cx, cy, winning_combo and i in winning_combo)

        # Grid lines
        for i in range(1, 3):
            self.canvas.create_line(i*cs, 8, i*cs, BOARD_SIZE-8,
                                     fill=BOARD_BG, width=4)
            self.canvas.create_line(8, i*cs, BOARD_SIZE-8, i*cs,
                                     fill=BOARD_BG, width=4)

    def _draw_x(self, cx, cy, highlight=False):
        color = WIN_COLOR if highlight else X_COLOR
        offset = 42
        self.canvas.create_line(cx-offset, cy-offset, cx+offset, cy+offset,
                                 fill=color, width=10, capstyle=tk.ROUND)
        self.canvas.create_line(cx+offset, cy-offset, cx-offset, cy+offset,
                                 fill=color, width=10, capstyle=tk.ROUND)

    def _draw_o(self, cx, cy, highlight=False):
        color = WIN_COLOR if highlight else O_COLOR
        offset = 44
        self.canvas.create_oval(cx-offset, cy-offset, cx+offset, cy+offset,
                                 outline=color, width=9)

    # ── Hover Effect ─────────────────────────
    def _on_hover(self, event):
        if self.game_over: return
        cs = CELL_SIZE
        c = event.x // cs
        r = event.y // cs
        if not (0 <= r < 3 and 0 <= c < 3): return
        i = r*3 + c
        if self.board[i] != "": return
        self.canvas.config(cursor="hand2")

    # ── Click Handler ────────────────────────
    def _on_click(self, event):
        if self.game_over: return
        cs = CELL_SIZE
        c = event.x // cs
        r = event.y // cs
        if not (0 <= r < 3 and 0 <= c < 3): return
        i = r*3 + c
        if self.board[i] != "": return

        self._make_move(i, self.current)

    def _make_move(self, index, player):
        self.board[index] = player
        combo = check_winner(self.board, player)

        if combo:
            self._draw_board(combo)
            self.game_over = True
            self.scores[player] += 1
            self._update_scores()
            name = "Player X" if player=="X" else ("AI" if self.vs_ai else "Player O")
            self.turn_var.set(f"🏆  {name} Wins!")
            self.turn_label.config(fg=WIN_COLOR)
            self.root.after(1800, lambda: messagebox.showinfo(
                "Game Over", f"🏆 {name} wins! Congratulations!"))
            return

        if is_full(self.board):
            self._draw_board()
            self.game_over = True
            self.scores["Draw"] += 1
            self._update_scores()
            self.turn_var.set("🤝  It's a Draw!")
            self.turn_label.config(fg="#BDC3C7")
            self.root.after(1800, lambda: messagebox.showinfo("Game Over", "🤝 It's a Draw!"))
            return

        # Switch turn
        self.current = "O" if player == "X" else "X"
        self._draw_board()
        self._update_turn_label()

        # AI move
        if self.vs_ai and self.current == "O" and not self.game_over:
            self.root.after(400, self._ai_move)

    def _ai_move(self):
        if self.game_over: return
        move = best_ai_move(self.board, self.difficulty.get())
        if move is not None:
            self._make_move(move, "O")

    def _update_turn_label(self):
        if self.current == "X":
            self.turn_var.set("✖  Player X's Turn")
            self.turn_label.config(fg=X_COLOR)
        else:
            label = "🤖  AI's Turn" if self.vs_ai else "○  Player O's Turn"
            self.turn_var.set(label)
            self.turn_label.config(fg=O_COLOR)

    def _update_scores(self):
        for key, lbl in self.score_labels.items():
            lbl.config(text=str(self.scores[key]))

    def _mode_changed(self):
        self.vs_ai = (self.mode_var.get() == "vs_ai")
        self._new_game()

    def _new_game(self):
        self.board     = [""] * 9
        self.game_over = False
        self.current   = "X"
        self._draw_board()
        self.turn_var.set("✖  Player X's Turn")
        self.turn_label.config(fg=X_COLOR)
        self.canvas.config(cursor="")

    def _reset_scores(self):
        self.scores = {"X": 0, "O": 0, "Draw": 0}
        self._update_scores()
        self._new_game()


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = TicTacToe(root)
    root.mainloop()

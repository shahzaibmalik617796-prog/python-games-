"""
Advanced Chess Game
Student: Shahzaib Malik | BSAI 4th Semester
Features: GUI (tkinter) + Alpha-Beta Pruning AI
Python 3.14 Compatible | Run in VS Code
"""

import tkinter as tk
from tkinter import messagebox, font
import copy
import time

# ─────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────
LIGHT   = "#F0D9B5"
DARK    = "#B58863"
HIGHLIGHT  = "#F6F669"
SELECTED   = "#7FC97F"
LAST_MOVE  = "#CDD16E"
CHECK_CLR  = "#E74C3C"
BTN_BG     = "#2C3E50"
BTN_FG     = "#ECF0F1"
PANEL_BG   = "#1A252F"
TEXT_CLR   = "#ECF0F1"

PIECE_UNICODE = {
    'wK': '♔', 'wQ': '♕', 'wR': '♖', 'wB': '♗', 'wN': '♘', 'wP': '♙',
    'bK': '♚', 'bQ': '♛', 'bR': '♜', 'bB': '♝', 'bN': '♞', 'bP': '♟',
}

PIECE_VALUES = {
    'P': 100, 'N': 320, 'B': 330,
    'R': 500, 'Q': 900, 'K': 20000
}

# Positional bonus tables (from white's perspective)
PAWN_TABLE = [
     0,  0,  0,  0,  0,  0,  0,  0,
    50, 50, 50, 50, 50, 50, 50, 50,
    10, 10, 20, 30, 30, 20, 10, 10,
     5,  5, 10, 25, 25, 10,  5,  5,
     0,  0,  0, 20, 20,  0,  0,  0,
     5, -5,-10,  0,  0,-10, -5,  5,
     5, 10, 10,-20,-20, 10, 10,  5,
     0,  0,  0,  0,  0,  0,  0,  0
]
KNIGHT_TABLE = [
    -50,-40,-30,-30,-30,-30,-40,-50,
    -40,-20,  0,  0,  0,  0,-20,-40,
    -30,  0, 10, 15, 15, 10,  0,-30,
    -30,  5, 15, 20, 20, 15,  5,-30,
    -30,  0, 15, 20, 20, 15,  0,-30,
    -30,  5, 10, 15, 15, 10,  5,-30,
    -40,-20,  0,  5,  5,  0,-20,-40,
    -50,-40,-30,-30,-30,-30,-40,-50,
]
BISHOP_TABLE = [
    -20,-10,-10,-10,-10,-10,-10,-20,
    -10,  0,  0,  0,  0,  0,  0,-10,
    -10,  0,  5, 10, 10,  5,  0,-10,
    -10,  5,  5, 10, 10,  5,  5,-10,
    -10,  0, 10, 10, 10, 10,  0,-10,
    -10, 10, 10, 10, 10, 10, 10,-10,
    -10,  5,  0,  0,  0,  0,  5,-10,
    -20,-10,-10,-10,-10,-10,-10,-20,
]
ROOK_TABLE = [
     0,  0,  0,  0,  0,  0,  0,  0,
     5, 10, 10, 10, 10, 10, 10,  5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
     0,  0,  0,  5,  5,  0,  0,  0
]
QUEEN_TABLE = [
    -20,-10,-10, -5, -5,-10,-10,-20,
    -10,  0,  0,  0,  0,  0,  0,-10,
    -10,  0,  5,  5,  5,  5,  0,-10,
     -5,  0,  5,  5,  5,  5,  0, -5,
      0,  0,  5,  5,  5,  5,  0, -5,
    -10,  5,  5,  5,  5,  5,  0,-10,
    -10,  0,  5,  0,  0,  0,  0,-10,
    -20,-10,-10, -5, -5,-10,-10,-20
]
KING_TABLE = [
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -20,-30,-30,-40,-40,-30,-30,-20,
    -10,-20,-20,-20,-20,-20,-20,-10,
     20, 20,  0,  0,  0,  0, 20, 20,
     20, 30, 10,  0,  0, 10, 30, 20
]

# ─────────────────────────────────────────────
#  CHESS ENGINE
# ─────────────────────────────────────────────
class ChessEngine:
    def __init__(self):
        self.reset()

    def reset(self):
        self.board = self._initial_board()
        self.turn = 'w'
        self.castling = {'wK': True, 'wR_k': True, 'wR_q': True,
                         'bK': True, 'bR_k': True, 'bR_q': True}
        self.en_passant = None
        self.move_history = []
        self.captured = {'w': [], 'b': []}

    def _initial_board(self):
        b = [[None]*8 for _ in range(8)]
        order = ['R','N','B','Q','K','B','N','R']
        for i, p in enumerate(order):
            b[0][i] = 'b' + p
            b[7][i] = 'w' + p
        for i in range(8):
            b[1][i] = 'bP'
            b[6][i] = 'wP'
        return b

    def get_piece(self, r, c):
        if 0 <= r < 8 and 0 <= c < 8:
            return self.board[r][c]
        return None

    def color(self, piece):
        return piece[0] if piece else None

    def enemy(self, color):
        return 'b' if color == 'w' else 'w'

    # ── Move generation ──────────────────────
    def legal_moves(self, r, c):
        piece = self.get_piece(r, c)
        if not piece or self.color(piece) != self.turn:
            return []
        raw = self._raw_moves(r, c)
        legal = []
        for (tr, tc) in raw:
            if not self._leaves_king_in_check(r, c, tr, tc):
                legal.append((tr, tc))
        return legal

    def all_legal_moves(self, color):
        moves = []
        for r in range(8):
            for c in range(8):
                p = self.get_piece(r, c)
                if p and self.color(p) == color:
                    for (tr, tc) in self._raw_moves(r, c):
                        if not self._leaves_king_in_check(r, c, tr, tc):
                            moves.append((r, c, tr, tc))
        return moves

    def _raw_moves(self, r, c):
        piece = self.get_piece(r, c)
        ptype = piece[1]
        col   = piece[0]
        moves = []

        if ptype == 'P':
            moves = self._pawn_moves(r, c, col)
        elif ptype == 'N':
            for dr, dc in [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]:
                tr, tc = r+dr, c+dc
                if 0<=tr<8 and 0<=tc<8:
                    t = self.get_piece(tr, tc)
                    if not t or self.color(t) != col:
                        moves.append((tr, tc))
        elif ptype in ('B','R','Q'):
            dirs = []
            if ptype in ('B','Q'): dirs += [(-1,-1),(-1,1),(1,-1),(1,1)]
            if ptype in ('R','Q'): dirs += [(-1,0),(1,0),(0,-1),(0,1)]
            for dr, dc in dirs:
                tr, tc = r+dr, c+dc
                while 0<=tr<8 and 0<=tc<8:
                    t = self.get_piece(tr, tc)
                    if t:
                        if self.color(t) != col:
                            moves.append((tr, tc))
                        break
                    moves.append((tr, tc))
                    tr += dr; tc += dc
        elif ptype == 'K':
            for dr in [-1,0,1]:
                for dc in [-1,0,1]:
                    if dr==0 and dc==0: continue
                    tr, tc = r+dr, c+dc
                    if 0<=tr<8 and 0<=tc<8:
                        t = self.get_piece(tr, tc)
                        if not t or self.color(t) != col:
                            moves.append((tr, tc))
            # Castling
            moves += self._castling_moves(r, c, col)
        return moves

    def _pawn_moves(self, r, c, col):
        moves = []
        d = -1 if col == 'w' else 1
        start_row = 6 if col == 'w' else 1

        # Forward
        if 0 <= r+d < 8 and not self.get_piece(r+d, c):
            moves.append((r+d, c))
            if r == start_row and not self.get_piece(r+2*d, c):
                moves.append((r+2*d, c))
        # Captures
        for dc in [-1, 1]:
            tr, tc = r+d, c+dc
            if 0<=tr<8 and 0<=tc<8:
                t = self.get_piece(tr, tc)
                if t and self.color(t) != col:
                    moves.append((tr, tc))
                # En passant
                if self.en_passant == (tr, tc):
                    moves.append((tr, tc))
        return moves

    def _castling_moves(self, r, c, col):
        moves = []
        if col == 'w' and r == 7 and c == 4:
            if self.castling['wK'] and self.castling['wR_k']:
                if not self.get_piece(7,5) and not self.get_piece(7,6):
                    if not self._square_attacked(7,4,'b') and not self._square_attacked(7,5,'b') and not self._square_attacked(7,6,'b'):
                        moves.append((7,6))
            if self.castling['wK'] and self.castling['wR_q']:
                if not self.get_piece(7,3) and not self.get_piece(7,2) and not self.get_piece(7,1):
                    if not self._square_attacked(7,4,'b') and not self._square_attacked(7,3,'b') and not self._square_attacked(7,2,'b'):
                        moves.append((7,2))
        elif col == 'b' and r == 0 and c == 4:
            if self.castling['bK'] and self.castling['bR_k']:
                if not self.get_piece(0,5) and not self.get_piece(0,6):
                    if not self._square_attacked(0,4,'w') and not self._square_attacked(0,5,'w') and not self._square_attacked(0,6,'w'):
                        moves.append((0,6))
            if self.castling['bK'] and self.castling['bR_q']:
                if not self.get_piece(0,3) and not self.get_piece(0,2) and not self.get_piece(0,1):
                    if not self._square_attacked(0,4,'w') and not self._square_attacked(0,3,'w') and not self._square_attacked(0,2,'w'):
                        moves.append((0,2))
        return moves

    def _square_attacked(self, r, c, by_color):
        saved = self.turn
        self.turn = by_color
        attacked = False
        for row in range(8):
            for col in range(8):
                p = self.get_piece(row, col)
                if p and self.color(p) == by_color:
                    if (r, c) in self._raw_moves(row, col):
                        attacked = True
                        break
            if attacked: break
        self.turn = saved
        return attacked

    def _leaves_king_in_check(self, fr, fc, tr, tc):
        saved_board = copy.deepcopy(self.board)
        saved_ep    = self.en_passant
        self._apply_move(fr, fc, tr, tc)
        in_check = self._king_in_check(self.turn)
        self.board      = saved_board
        self.en_passant = saved_ep
        return in_check

    def _king_in_check(self, color):
        for r in range(8):
            for c in range(8):
                if self.board[r][c] == color + 'K':
                    return self._square_attacked(r, c, self.enemy(color))
        return False

    def _apply_move(self, fr, fc, tr, tc):
        piece = self.board[fr][fc]
        col   = self.color(piece)
        ptype = piece[1]
        captured = self.board[tr][tc]
        self.en_passant = None

        # En passant capture
        if ptype == 'P' and captured is None and fc != tc:
            self.board[fr][tc] = None
            captured = col  # dummy

        # Castling rook move
        if ptype == 'K' and abs(tc - fc) == 2:
            if tc == 6:
                self.board[fr][5] = self.board[fr][7]
                self.board[fr][7] = None
            elif tc == 2:
                self.board[fr][3] = self.board[fr][0]
                self.board[fr][0] = None

        self.board[tr][tc] = piece
        self.board[fr][fc] = None

        # Pawn double push → set en passant
        if ptype == 'P' and abs(tr - fr) == 2:
            self.en_passant = ((fr+tr)//2, fc)

        # Pawn promotion (auto-queen for AI; GUI handles player)
        if ptype == 'P' and tr in (0, 7):
            self.board[tr][tc] = col + 'Q'

    def make_move(self, fr, fc, tr, tc, promotion='Q'):
        piece = self.board[fr][fc]
        col   = self.color(piece)
        ptype = piece[1]
        captured = self.board[tr][tc]

        # Track captured piece
        ep_cap = None
        if ptype == 'P' and captured is None and fc != tc:
            ep_cap = self.board[fr][tc]
            self.captured[self.enemy(col)].append(ep_cap)
        elif captured:
            self.captured[self.enemy(col)].append(captured)

        self._apply_move(fr, fc, tr, tc)

        # Promotion with choice
        if ptype == 'P' and tr in (0, 7):
            self.board[tr][tc] = col + promotion

        # Update castling rights
        if ptype == 'K':
            if col == 'w': self.castling['wK'] = False
            else:          self.castling['bK'] = False
        if piece == 'wR':
            if fr==7 and fc==7: self.castling['wR_k'] = False
            if fr==7 and fc==0: self.castling['wR_q'] = False
        if piece == 'bR':
            if fr==0 and fc==7: self.castling['bR_k'] = False
            if fr==0 and fc==0: self.castling['bR_q'] = False

        self.move_history.append((fr, fc, tr, tc))
        self.turn = self.enemy(col)
        return True

    def is_checkmate(self):
        if not self._king_in_check(self.turn):
            return False
        return len(self.all_legal_moves(self.turn)) == 0

    def is_stalemate(self):
        if self._king_in_check(self.turn):
            return False
        return len(self.all_legal_moves(self.turn)) == 0

    def is_check(self):
        return self._king_in_check(self.turn)

    # ── Evaluation ───────────────────────────
    def evaluate(self):
        score = 0
        for r in range(8):
            for c in range(8):
                p = self.get_piece(r, c)
                if not p: continue
                col, ptype = p[0], p[1]
                val = PIECE_VALUES[ptype]
                idx = r*8+c if col=='b' else (7-r)*8+c
                tables = {'P':PAWN_TABLE,'N':KNIGHT_TABLE,'B':BISHOP_TABLE,
                          'R':ROOK_TABLE,'Q':QUEEN_TABLE,'K':KING_TABLE}
                pos = tables[ptype][idx]
                total = val + pos
                score += total if col=='w' else -total
        return score

    # ── Alpha-Beta Pruning ───────────────────
    def alpha_beta(self, depth, alpha, beta, maximizing):
        if depth == 0:
            return self.evaluate(), None

        moves = self.all_legal_moves(self.turn)
        if not moves:
            if self._king_in_check(self.turn):
                return (-99999 if maximizing else 99999), None
            return 0, None

        best_move = None
        if maximizing:
            max_eval = float('-inf')
            for (fr, fc, tr, tc) in moves:
                saved = copy.deepcopy(self)
                self.make_move(fr, fc, tr, tc)
                ev, _ = self.alpha_beta(depth-1, alpha, beta, False)
                self.__dict__.update(saved.__dict__)
                if ev > max_eval:
                    max_eval = ev
                    best_move = (fr, fc, tr, tc)
                alpha = max(alpha, ev)
                if beta <= alpha:
                    break
            return max_eval, best_move
        else:
            min_eval = float('inf')
            for (fr, fc, tr, tc) in moves:
                saved = copy.deepcopy(self)
                self.make_move(fr, fc, tr, tc)
                ev, _ = self.alpha_beta(depth-1, alpha, beta, True)
                self.__dict__.update(saved.__dict__)
                if ev < min_eval:
                    min_eval = ev
                    best_move = (fr, fc, tr, tc)
                beta = min(beta, ev)
                if beta <= alpha:
                    break
            return min_eval, best_move

    def best_move(self, depth=3):
        maximizing = (self.turn == 'w')
        _, move = self.alpha_beta(depth, float('-inf'), float('inf'), maximizing)
        return move


# ─────────────────────────────────────────────
#  GUI
# ─────────────────────────────────────────────
class ChessGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("♔ Advanced Chess – Shahzaib Malik | BSAI 4th Sem")
        self.root.configure(bg=PANEL_BG)
        self.root.resizable(False, False)

        self.engine = ChessEngine()
        self.selected   = None
        self.highlights = []
        self.last_move  = []
        self.ai_color   = 'b'      # AI plays black
        self.ai_depth   = 3
        self.game_over  = False

        self._build_ui()
        self.draw_board()

    # ── UI Layout ────────────────────────────
    def _build_ui(self):
        top = tk.Frame(self.root, bg=PANEL_BG)
        top.pack(pady=8)

        tk.Label(top, text="♔ Advanced Chess",
                 font=("Georgia", 20, "bold"),
                 bg=PANEL_BG, fg="#F0D9B5").pack()
        tk.Label(top, text="Shahzaib Malik  |  BSAI 4th Semester  |  Alpha-Beta AI",
                 font=("Helvetica", 9), bg=PANEL_BG, fg="#7F8C8D").pack()

        main = tk.Frame(self.root, bg=PANEL_BG)
        main.pack(padx=10, pady=4)

        # Board frame
        board_frame = tk.Frame(main, bg=PANEL_BG)
        board_frame.grid(row=0, column=0, padx=(0,12))

        # Column labels
        col_frame = tk.Frame(board_frame, bg=PANEL_BG)
        col_frame.pack()
        tk.Label(col_frame, text="  ", bg=PANEL_BG, width=2).grid(row=0, column=0)
        for i, ch in enumerate("abcdefgh"):
            tk.Label(col_frame, text=ch, bg=PANEL_BG, fg=TEXT_CLR,
                     font=("Helvetica", 9, "bold"), width=6).grid(row=0, column=i+1)

        board_row = tk.Frame(board_frame, bg=PANEL_BG)
        board_row.pack()

        # Row labels
        self.row_labels = []
        lbl_frame = tk.Frame(board_row, bg=PANEL_BG)
        lbl_frame.pack(side=tk.LEFT)
        for r in range(8):
            lbl = tk.Label(lbl_frame, text=str(8-r), bg=PANEL_BG, fg=TEXT_CLR,
                           font=("Helvetica", 9, "bold"), width=2, anchor='center')
            lbl.pack(side=tk.TOP, ipady=14)
            self.row_labels.append(lbl)

        # Canvas
        self.canvas = tk.Canvas(board_row, width=480, height=480,
                                 highlightthickness=2, highlightbackground="#7F8C8D")
        self.canvas.pack(side=tk.LEFT)
        self.canvas.bind("<Button-1>", self.on_click)

        # Right panel
        panel = tk.Frame(main, bg=PANEL_BG, width=200)
        panel.grid(row=0, column=1, sticky='n')

        # Status
        self.status_var = tk.StringVar(value="White's Turn ♙")
        tk.Label(panel, textvariable=self.status_var,
                 font=("Georgia", 11, "bold"), bg=PANEL_BG, fg="#F0D9B5",
                 wraplength=190).pack(pady=(0,8))

        # AI Depth
        tk.Label(panel, text="AI Difficulty", bg=PANEL_BG,
                 fg=TEXT_CLR, font=("Helvetica", 9)).pack()
        self.depth_var = tk.IntVar(value=3)
        depth_frame = tk.Frame(panel, bg=PANEL_BG)
        depth_frame.pack()
        for label, val in [("Easy",2),("Medium",3),("Hard",4)]:
            tk.Radiobutton(depth_frame, text=label, variable=self.depth_var,
                           value=val, bg=PANEL_BG, fg=TEXT_CLR,
                           selectcolor="#2C3E50",
                           activebackground=PANEL_BG,
                           font=("Helvetica", 9)).pack(side=tk.LEFT)

        # Buttons
        btn_cfg = dict(bg=BTN_BG, fg=BTN_FG, font=("Helvetica", 10, "bold"),
                       relief=tk.FLAT, cursor="hand2", pady=6, width=18)
        tk.Button(panel, text="🔄  New Game",    command=self.new_game,  **btn_cfg).pack(pady=(12,4))
        tk.Button(panel, text="↩  Undo Move",    command=self.undo_move, **btn_cfg).pack(pady=4)
        tk.Button(panel, text="🤖  AI vs AI",    command=self.ai_vs_ai,  **btn_cfg).pack(pady=4)

        # Captured pieces
        tk.Label(panel, text="Captured by White", bg=PANEL_BG,
                 fg="#BDC3C7", font=("Helvetica", 8)).pack(pady=(16,2))
        self.cap_white = tk.Label(panel, text="", bg=PANEL_BG, fg=TEXT_CLR,
                                   font=("Helvetica", 13), wraplength=190)
        self.cap_white.pack()

        tk.Label(panel, text="Captured by Black", bg=PANEL_BG,
                 fg="#BDC3C7", font=("Helvetica", 8)).pack(pady=(8,2))
        self.cap_black = tk.Label(panel, text="", bg=PANEL_BG, fg=TEXT_CLR,
                                   font=("Helvetica", 13), wraplength=190)
        self.cap_black.pack()

        # Move log
        tk.Label(panel, text="Move History", bg=PANEL_BG,
                 fg="#BDC3C7", font=("Helvetica", 8)).pack(pady=(16,2))
        log_frame = tk.Frame(panel, bg=PANEL_BG)
        log_frame.pack(fill=tk.BOTH, expand=True)
        self.move_log = tk.Text(log_frame, width=22, height=10, bg="#0D1B2A",
                                 fg=TEXT_CLR, font=("Courier", 8),
                                 state=tk.DISABLED, relief=tk.FLAT)
        scrollbar = tk.Scrollbar(log_frame, command=self.move_log.yview)
        self.move_log.configure(yscrollcommand=scrollbar.set)
        self.move_log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    # ── Drawing ──────────────────────────────
    def draw_board(self):
        self.canvas.delete("all")
        sq = 60
        for r in range(8):
            for c in range(8):
                x1, y1 = c*sq, r*sq
                x2, y2 = x1+sq, y1+sq

                # Square color
                if (r,c) in self.last_move:
                    color = LAST_MOVE
                elif (r,c) in self.highlights:
                    color = HIGHLIGHT
                elif (r,c) == self.selected:
                    color = SELECTED
                else:
                    color = LIGHT if (r+c)%2==0 else DARK

                self.canvas.create_rectangle(x1,y1,x2,y2, fill=color, outline="")

                # Check highlight
                piece = self.engine.get_piece(r, c)
                if piece and piece[1]=='K' and piece[0]==self.engine.turn:
                    if self.engine.is_check():
                        self.canvas.create_rectangle(x1,y1,x2,y2, fill=CHECK_CLR, outline="")

                # Piece
                if piece:
                    self.canvas.create_text(
                        x1+sq//2, y1+sq//2,
                        text=PIECE_UNICODE[piece],
                        font=("Segoe UI Symbol", 34),
                        fill="#1A1A2E" if piece[0]=='b' else "#FFFFFF",
                        tags="piece"
                    )

        # Dot hints for legal moves
        if self.selected:
            sr, sc = self.selected
            for (tr, tc) in self.engine.legal_moves(sr, sc):
                x = tc*sq + sq//2
                y = tr*sq + sq//2
                r_dot = 10 if not self.engine.get_piece(tr, tc) else 28
                self.canvas.create_oval(x-r_dot, y-r_dot, x+r_dot, y+r_dot,
                                         fill="#00000044", outline="")

        self._update_panel()

    def _update_panel(self):
        turn_name = "White" if self.engine.turn=='w' else "Black"
        icon = "♙" if self.engine.turn=='w' else "♟"
        if self.engine.is_checkmate():
            winner = "Black" if self.engine.turn=='w' else "White"
            self.status_var.set(f"♛ CHECKMATE! {winner} wins!")
        elif self.engine.is_stalemate():
            self.status_var.set("½ STALEMATE – Draw!")
        elif self.engine.is_check():
            self.status_var.set(f"⚠ {turn_name} is in CHECK! {icon}")
        else:
            ai_tag = " (AI)" if self.engine.turn == self.ai_color else ""
            self.status_var.set(f"{turn_name}'s Turn{ai_tag} {icon}")

        # Captured pieces
        def fmt(lst):
            return " ".join(PIECE_UNICODE.get(p, "?") for p in lst if isinstance(p,str) and len(p)==2)
        self.cap_white.config(text=fmt(self.engine.captured['b']))
        self.cap_black.config(text=fmt(self.engine.captured['w']))

    def _log_move(self, fr, fc, tr, tc):
        cols = "abcdefgh"
        move_n = (len(self.engine.move_history))
        text = f"{move_n:2}. {cols[fc]}{8-fr}→{cols[tc]}{8-tr}\n"
        self.move_log.config(state=tk.NORMAL)
        self.move_log.insert(tk.END, text)
        self.move_log.see(tk.END)
        self.move_log.config(state=tk.DISABLED)

    # ── Click Handler ────────────────────────
    def on_click(self, event):
        if self.game_over: return
        if self.engine.turn == self.ai_color: return

        sq = 60
        c = event.x // sq
        r = event.y // sq
        if not (0<=r<8 and 0<=c<8): return

        if self.selected is None:
            piece = self.engine.get_piece(r, c)
            if piece and self.engine.color(piece) == self.engine.turn:
                self.selected = (r, c)
        else:
            sr, sc = self.selected
            if (r, c) in self.engine.legal_moves(sr, sc):
                # Check for pawn promotion
                piece = self.engine.get_piece(sr, sc)
                promo = 'Q'
                if piece and piece[1]=='P' and r in (0,7):
                    promo = self._ask_promotion(piece[0])
                self._log_move(sr, sc, r, c)
                self.engine.make_move(sr, sc, r, c, promo)
                self.last_move = [(sr,sc),(r,c)]
                self.selected  = None
                self.draw_board()
                self._check_game_over()
                if not self.game_over:
                    self.root.after(200, self.ai_move)
            else:
                piece = self.engine.get_piece(r, c)
                if piece and self.engine.color(piece) == self.engine.turn:
                    self.selected = (r, c)
                else:
                    self.selected = None

        self.draw_board()

    def _ask_promotion(self, color):
        popup = tk.Toplevel(self.root)
        popup.title("Promote Pawn")
        popup.configure(bg=PANEL_BG)
        popup.grab_set()
        chosen = tk.StringVar(value='Q')
        tk.Label(popup, text="Choose promotion piece:",
                 bg=PANEL_BG, fg=TEXT_CLR, font=("Helvetica",11)).pack(pady=8)
        frame = tk.Frame(popup, bg=PANEL_BG)
        frame.pack()
        for p in ['Q','R','B','N']:
            sym = PIECE_UNICODE[color+p]
            tk.Button(frame, text=sym, font=("Segoe UI Symbol",28),
                      bg=BTN_BG, fg=BTN_FG, relief=tk.FLAT,
                      command=lambda x=p: [chosen.set(x), popup.destroy()]).pack(side=tk.LEFT, padx=4, pady=8)
        popup.wait_window()
        return chosen.get()

    # ── AI Move ──────────────────────────────
    def ai_move(self):
        if self.game_over: return
        if self.engine.turn != self.ai_color: return
        depth = self.depth_var.get()
        move = self.engine.best_move(depth)
        if move:
            fr, fc, tr, tc = move
            self._log_move(fr, fc, tr, tc)
            self.engine.make_move(fr, fc, tr, tc)
            self.last_move = [(fr,fc),(tr,tc)]
        self.draw_board()
        self._check_game_over()

    def _check_game_over(self):
        if self.engine.is_checkmate():
            self.game_over = True
            winner = "Black" if self.engine.turn=='w' else "White"
            messagebox.showinfo("Game Over", f"♛ CHECKMATE!\n{winner} wins!")
        elif self.engine.is_stalemate():
            self.game_over = True
            messagebox.showinfo("Game Over", "½ Stalemate! It's a Draw.")

    # ── Controls ─────────────────────────────
    def new_game(self):
        self.engine.reset()
        self.selected  = None
        self.highlights= []
        self.last_move = []
        self.game_over = False
        self.move_log.config(state=tk.NORMAL)
        self.move_log.delete(1.0, tk.END)
        self.move_log.config(state=tk.DISABLED)
        self.draw_board()

    def undo_move(self):
        # Undo 2 moves (player + AI)
        for _ in range(2):
            if self.engine.move_history:
                self.engine.move_history.pop()
                # Simple re-init (full undo would need a state stack)
        messagebox.showinfo("Undo", "Please start a New Game to apply undo properly.\n(Full undo coming in next version.)")

    def ai_vs_ai(self):
        def play_one():
            if self.game_over: return
            depth = self.depth_var.get()
            move = self.engine.best_move(depth)
            if move:
                fr, fc, tr, tc = move
                self._log_move(fr, fc, tr, tc)
                self.engine.make_move(fr, fc, tr, tc)
                self.last_move = [(fr,fc),(tr,tc)]
            self.draw_board()
            if not self._check_game_over_silent():
                self.root.after(500, play_one)

        self.ai_color = None  # both sides AI
        play_one()

    def _check_game_over_silent(self):
        if self.engine.is_checkmate():
            self.game_over = True
            winner = "Black" if self.engine.turn=='w' else "White"
            messagebox.showinfo("Game Over", f"♛ CHECKMATE!\n{winner} wins!")
            return True
        if self.engine.is_stalemate():
            self.game_over = True
            messagebox.showinfo("Game Over", "½ Stalemate! It's a Draw.")
            return True
        return False


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = ChessGUI(root)
    root.mainloop()

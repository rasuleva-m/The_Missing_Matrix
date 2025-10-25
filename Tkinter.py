import tkinter as tk
from tkinter import messagebox
import random
import sys

# Optional pandas hint support
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except Exception:
    PANDAS_AVAILABLE = False

# ========================CYBER COLOR PALETTE=======================
BG_MAIN = "#0a0e1a"           # Deep space blue-black
BG_CANVAS = "#0d1117"         # Dark canvas
GRID_UNKNOWN = "#1a2332"      # Dark cell background
GRID_KNOWN = "#0f1621"        # Known cell background
BORDER_UNKNOWN = "#00d9ff"    # Bright cyan border
BORDER_KNOWN = "#1e3a5f"      # Subtle blue border
TEXT_UNKNOWN = "#00ffff"      # Cyan text for ?
TEXT_KNOWN = "#7dd3fc"        # Light cyan for numbers
ACCENT_CYAN = "#00d9ff"       # Bright accent
ACCENT_BLUE = "#3b82f6"       # Blue accent
HINT_BG = "#0f1621"           # Hint background
HINT_TEXT = "#7dd3fc"         # Hint text
BTN_BG = "#1e3a5f"            # Button background
BTN_TEXT = "#00d9ff"          # Button text
SUCCESS_COLOR = "#10b981"     # Green
ERROR_COLOR = "#ef4444"       # Red
HEADER_COLOR = "#00d9ff"      # Header cyan
# ==================================================================

# -------------------------
# Game configuration
# -------------------------
ROWS = 6
COLS = 6
MIN_VAL = 1
MAX_VAL = 99
MISSING_PROB = 0.25  # probability a cell is missing
CELL_SIZE = 90
PADDING = 12
FONT_TITLE = ("Orbitron", 28, "bold")
FONT_CELL = ("Orbitron", 20, "bold")
FONT_HINT = ("Consolas", 12)
LIVES = 5

# -------------------------
# Utility functions
# -------------------------
def generate_matrix(rows, cols, minv, maxv, missing_prob):
    """Generate a matrix of random integers and mark missing cells with None."""
    matrix = []
    for r in range(rows):
        row = []
        for c in range(cols):
            if random.random() < missing_prob:
                row.append(None)
            else:
                row.append(random.randint(minv, maxv))
        matrix.append(row)
    # ensure at least one missing cell
    if all(cell is not None for row in matrix for cell in row):
        r = random.randrange(rows)
        c = random.randrange(cols)
        matrix[r][c] = None
    return matrix

def matrix_counts_missing(matrix):
    """Return list of missing counts per column."""
    cols = len(matrix[0])
    counts = []
    for c in range(cols):
        cnt = sum(1 for r in range(len(matrix)) if matrix[r][c] is None)
        counts.append(cnt)
    return counts

# -------------------------
# Tkinter App
# -------------------------
class MissingMatrixGame(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("◢ THE MISSING MATRIX ◣")
        self.configure(bg=BG_MAIN)

        # FULL SCREEN
        self.attributes('-fullscreen', True)

        # ESC tugmasi bilan chiqish
        self.bind('<Escape>', lambda e: self.quit())

        # Game state
        self.original = None  # original matrix with numbers (for validation)
        self.grid_data = None  # working matrix with None for missing
        self.cells = {}  # (r,c) -> canvas rectangle/text ids
        self.score = 0
        self.lives = LIVES

        # UI setup
        self._build_ui()
        self.new_game()

    def _build_ui(self):
        # Main container - markazda
        main_container = tk.Frame(self, bg=BG_MAIN)
        main_container.place(relx=0.5, rely=0.5, anchor="center")

        # Left side with title
        left_frame = tk.Frame(main_container, bg=BG_MAIN)
        left_frame.grid(row=0, column=0, padx=20, pady=10, sticky="n")

        header = tk.Label(left_frame, text="◢ THE MISSING MATRIX ◣",
                         fg=HEADER_COLOR, bg=BG_MAIN, font=FONT_TITLE)
        header.pack(anchor="w", pady=(0, 15))

        # Canvas for grid
        canvas_w = COLS * CELL_SIZE + PADDING * 2
        canvas_h = ROWS * CELL_SIZE + PADDING * 2
        self.canvas = tk.Canvas(left_frame, width=canvas_w, height=canvas_h,
                               bg=BG_CANVAS, highlightthickness=2,
                               highlightbackground=BORDER_UNKNOWN)
        self.canvas.pack()

        # Right panel
        right_frame = tk.Frame(main_container, bg=BG_MAIN)
        right_frame.grid(row=0, column=1, sticky="n", padx=20, pady=10)

        # Game Rules Box
        rules_container = tk.Frame(right_frame, bg=GRID_KNOWN, bd=2,
                                  relief="solid", highlightbackground=ACCENT_CYAN,
                                  highlightthickness=2)
        rules_container.pack(fill="x", pady=(0,20))

        rules_title = tk.Label(
            rules_container,
            text="⬢ GAME RULES ⬢",
            fg=ACCENT_CYAN,
            bg=GRID_KNOWN,
            font=("Orbitron", 14, "bold")
        )
        rules_title.pack(pady=(10,5))

        rules_text = tk.Label(
            rules_container,
            text="▸ Random Lucky Game\n"
                 "▸ No pattern - pure guessing!\n"
                 "▸ Click ? to enter your guess\n"
                 "▸ Numbers range: 1-99\n"
                 "▸ Correct: +10 points\n"
                 "▸ Wrong: -1 life\n"
                 "▸ Reveal hint: -5 points\n\n",
            fg=HINT_TEXT,
            bg=GRID_KNOWN,
            font=("Consolas", 9),
            justify="left",
            padx=15,
            pady=10
        )
        rules_text.pack()

        # Hint section
        self.hint_label = tk.Label(right_frame, text="▸ MISSING CELLS PER COLUMN:",
                                  fg=ACCENT_CYAN, bg=BG_MAIN,
                                  font=("Orbitron", 11, "bold"), anchor="w")
        self.hint_label.pack(fill="x", pady=(0,8))

        self.hint_text = tk.Text(right_frame, width=32, height=7, bg=HINT_BG,
                                fg=HINT_TEXT, font=FONT_HINT, wrap="word",
                                bd=2, relief="solid",
                                highlightbackground=BORDER_KNOWN,
                                highlightthickness=1)
        self.hint_text.pack(pady=(0,15))
        self.hint_text.config(state="disabled")

        # Stats
        stats_frame = tk.Frame(right_frame, bg=BG_MAIN)
        stats_frame.pack(fill="x", pady=(0,15))

        self.score_label = tk.Label(stats_frame, text=f"◆ SCORE: {self.score}",
                                   fg=SUCCESS_COLOR, bg=BG_MAIN,
                                   font=("Orbitron", 14, "bold"))
        self.score_label.pack(anchor="w", pady=(0,5))

        self.lives_label = tk.Label(stats_frame, text=f"◆ LIVES: {self.lives}",
                                   fg=ERROR_COLOR, bg=BG_MAIN,
                                   font=("Orbitron", 14, "bold"))
        self.lives_label.pack(anchor="w")

        # Buttons
        btn_frame = tk.Frame(right_frame, bg=BG_MAIN)
        btn_frame.pack(pady=(15,0), fill="x")

        restart_btn = tk.Button(btn_frame, text="⟲ RESTART", command=self.new_game,
                               bg=BTN_BG, fg=BTN_TEXT,
                               font=("Orbitron", 11, "bold"),
                               pady=10, cursor="hand2",
                               activebackground=ACCENT_BLUE,
                               activeforeground="#ffffff", bd=0, relief="flat")
        restart_btn.pack(side="left", expand=True, fill="x", padx=3)

        hint_btn = tk.Button(btn_frame, text="◈ REVEAL HINT", command=self.reveal_one,
                            bg=BTN_BG, fg=BTN_TEXT,
                            font=("Orbitron", 11, "bold"),
                            pady=10, cursor="hand2",
                            activebackground=ACCENT_BLUE,
                            activeforeground="#ffffff", bd=0, relief="flat")
        hint_btn.pack(side="left", expand=True, fill="x", padx=3)

        # Instructions
        inst_label = tk.Label(
            right_frame,
            text="▸ Click on ? cells to guess\n▸ Try your luck!\n\n⌨ Pure random guessing game",
            fg=SUCCESS_COLOR,
            bg=BG_MAIN,
            font=("Consolas", 10),
            justify="left"
        )
        inst_label.pack(pady=(15,0))

        # Bind clicks
        self.canvas.bind("<Button-1>", self.on_canvas_click)

    def new_game(self):
        self.score = 0
        self.lives = LIVES
        # generate original full matrix and then mask missing cells
        full = [[random.randint(MIN_VAL, MAX_VAL) for _ in range(COLS)] for _ in range(ROWS)]
        working = [row[:] for row in full]
        # mask cells
        for r in range(ROWS):
            for c in range(COLS):
                if random.random() < MISSING_PROB:
                    working[r][c] = None
        # ensure at least one missing
        if all(cell is not None for row in working for cell in row):
            rr = random.randrange(ROWS)
            cc = random.randrange(COLS)
            working[rr][cc] = None

        self.original = full
        self.grid_data = working
        self._draw_grid()
        self._update_hint()
        self._update_status_labels()

    def _draw_grid(self):
        self.canvas.delete("all")
        self.cells.clear()
        for r in range(ROWS):
            for c in range(COLS):
                x0 = PADDING + c * CELL_SIZE
                y0 = PADDING + r * CELL_SIZE
                x1 = x0 + CELL_SIZE - 6
                y1 = y0 + CELL_SIZE - 6
                # Determine style for missing vs filled
                val = self.grid_data[r][c]
                if val is None:
                    rect = self.canvas.create_rectangle(x0, y0, x1, y1,
                                                        fill=GRID_UNKNOWN,
                                                        outline=BORDER_UNKNOWN,
                                                        width=3,
                                                        tags=f"cell_{r}_{c}")
                    text = self.canvas.create_text((x0 + x1)//2, (y0 + y1)//2,
                                                  text="?", fill=TEXT_UNKNOWN,
                                                  font=FONT_CELL)
                else:
                    rect = self.canvas.create_rectangle(x0, y0, x1, y1,
                                                        fill=GRID_KNOWN,
                                                        outline=BORDER_KNOWN,
                                                        width=2,
                                                        tags=f"cell_{r}_{c}")
                    text = self.canvas.create_text((x0 + x1)//2, (y0 + y1)//2,
                                                  text=str(val), fill=TEXT_KNOWN,
                                                  font=FONT_CELL)
                self.cells[(r,c)] = (rect, text)

    def on_canvas_click(self, event):
        # Determine which cell clicked
        x = event.x
        y = event.y
        c = (x - PADDING) // CELL_SIZE
        r = (y - PADDING) // CELL_SIZE
        if 0 <= r < ROWS and 0 <= c < COLS:
            if self.grid_data[r][c] is None:
                self.show_input_box(r, c)

    def show_input_box(self, r, c):
        # Create an Entry widget on top of the canvas where the user can type
        if hasattr(self, "active_entry") and self.active_entry is not None:
            self.active_entry.destroy()
        x0 = PADDING + c * CELL_SIZE
        y0 = PADDING + r * CELL_SIZE

        entry = tk.Entry(self.canvas, font=FONT_CELL, width=4, justify="center",
                        bg=GRID_UNKNOWN, fg=ACCENT_CYAN,
                        insertbackground=ACCENT_CYAN, bd=2, relief="solid")
        entry.place(x=x0 + 18, y=y0 + 22)
        entry.focus_set()
        self.active_entry = entry

        def on_enter(event=None):
            value = entry.get().strip()
            entry.destroy()
            self.active_entry = None
            self.attempt_fill(r, c, value)

        entry.bind("<Return>", on_enter)
        entry.bind("<FocusOut>", lambda e: (entry.destroy(), setattr(self, "active_entry", None)))

    def attempt_fill(self, r, c, value_text):
        # validate integer
        try:
            val = int(value_text)
        except Exception:
            messagebox.showinfo("⚠ Invalid Input", "Please enter an integer value.")
            return

        correct = self.original[r][c]
        if val == correct:
            # fill and update
            self.grid_data[r][c] = val
            self.score += 10
            self._draw_grid()
            self._update_hint()
            self._update_status_labels()
            if not any(cell is None for row in self.grid_data for cell in row):
                messagebox.showinfo("◆ YOU WIN! ◆",
                                  f"Congratulations — you filled the matrix!\n\n◈ SCORE: {self.score}")
                self.new_game()
        else:
            self.lives -= 1
            self._update_status_labels()
            messagebox.showwarning("✗ WRONG",
                                 f"That is not correct!\n\n✓ Correct: {correct}\n✗ Your guess: {val}\n\n◆ Lives left: {self.lives}")
            if self.lives <= 0:
                messagebox.showerror("◆ GAME OVER ◆",
                                   f"You ran out of lives!\n\n◈ FINAL SCORE: {self.score}")
                self.new_game()

    def _update_hint(self):
        # compute df.isnull().sum() style hint
        counts = matrix_counts_missing(self.grid_data)
        if PANDAS_AVAILABLE:
            # Use pandas to create Series for nicer display
            s = pd.Series(counts, index=[f"col_{i}" for i in range(len(counts))])
            txt = "df.isnull().sum() →\n" + s.to_string()
        else:
            txt_lines = [f"col_{i}: {cnt}" for i, cnt in enumerate(counts)]
            txt = "Missing per column:\n" + "\n".join(txt_lines)
        self.hint_text.config(state="normal")
        self.hint_text.delete("1.0", "end")
        self.hint_text.insert("1.0", txt)
        self.hint_text.config(state="disabled")

    def _update_status_labels(self):
        self.score_label.config(text=f"◆ SCORE: {self.score}")
        self.lives_label.config(text=f"◆ LIVES: {self.lives}")

    def reveal_one(self):
        # Reveal one random missing cell
        missing_cells = [(r, c) for r in range(ROWS) for c in range(COLS) if self.grid_data[r][c] is None]
        if not missing_cells:
            messagebox.showinfo("⚠ Nothing to reveal", "No missing cells remain.")
            return
        r, c = random.choice(missing_cells)
        self.grid_data[r][c] = self.original[r][c]
        self.score -= 5  # penalty for reveal
        if self.score < 0:
            self.score = 0
        self._draw_grid()
        self._update_hint()
        self._update_status_labels()
        messagebox.showinfo("◈ REVEALED",
                          f"Revealed value at ({r},{c})\n\n(-5 score penalty)")

# -------------------------
# Run the game
# -------------------------
if __name__ == "__main__":
    app = MissingMatrixGame()
    app.mainloop()
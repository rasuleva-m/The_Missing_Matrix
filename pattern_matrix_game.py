import tkinter as tk
from tkinter import messagebox
import random

# Optional pandas hint support
try:
    import pandas as pd

    PANDAS_AVAILABLE = True
except Exception:
    PANDAS_AVAILABLE = False

# -------------------------
# Game configuration
# -------------------------
ROWS = 6
COLS = 6
MIN_VAL = 1
MAX_VAL = 99
TARGET_SUM = 300
MISSING_COUNT = 8
CELL_SIZE = 100
PADDING = 12
FONT_TITLE = ("Orbitron", 32, "bold")
FONT_CELL = ("Orbitron", 24, "bold")
FONT_HINT = ("Consolas", 14)
FONT_PATTERN = ("Orbitron", 16, "bold")
LIVES = 5

# -------------------------
# Professional Cyber Color Palette
# -------------------------
BG_MAIN = "#0a0e1a"  # Deep space blue-black
BG_CANVAS = "#0d1117"  # Dark canvas
GRID_UNKNOWN = "#1a2332"  # Dark cell background
GRID_KNOWN = "#0f1621"  # Known cell background
BORDER_UNKNOWN = "#00d9ff"  # Bright cyan border
BORDER_KNOWN = "#1e3a5f"  # Subtle blue border
TEXT_UNKNOWN = "#00ffff"  # Cyan text for ?
TEXT_KNOWN = "#7dd3fc"  # Light cyan for numbers
ACCENT_CYAN = "#00d9ff"  # Bright accent
ACCENT_BLUE = "#3b82f6"  # Blue accent
PATTERN_BG = "#162032"  # Pattern box background
PATTERN_TEXT = "#00ffff"  # Pattern text
HINT_BG = "#0f1621"  # Hint background
HINT_TEXT = "#7dd3fc"  # Hint text
BTN_BG = "#1e3a5f"  # Button background
BTN_TEXT = "#00d9ff"  # Button text
SUCCESS_COLOR = "#10b981"  # Green
ERROR_COLOR = "#ef4444"  # Red


# -------------------------
# Utility functions
# -------------------------
def generate_pattern_matrix(rows, cols, target_sum, missing_count):
    matrix = []
    for r in range(rows):
        row = []
        remaining_sum = target_sum
        for c in range(cols - 1):
            max_possible = min(MAX_VAL, remaining_sum - (cols - c - 1))
            min_possible = max(MIN_VAL, remaining_sum - (MAX_VAL * (cols - c - 1)))
            if min_possible <= max_possible:
                val = random.randint(min_possible, max_possible)
            else:
                val = min_possible
            row.append(val)
            remaining_sum -= val
        row.append(remaining_sum)
        random.shuffle(row)
        matrix.append(row)
    return matrix


def hide_random_cells(matrix, count):
    rows = len(matrix)
    cols = len(matrix[0])
    working = [row[:] for row in matrix]
    all_positions = [(r, c) for r in range(rows) for c in range(cols)]
    safe_row = random.randint(0, rows - 1)
    available_positions = [(r, c) for r, c in all_positions if r != safe_row]
    hidden = random.sample(available_positions, min(count, len(available_positions)))
    for r, c in hidden:
        working[r][c] = None
    return working, hidden


def matrix_counts_missing(matrix):
    cols = len(matrix[0])
    counts = []
    for c in range(cols):
        cnt = sum(1 for r in range(len(matrix)) if matrix[r][c] is None)
        counts.append(cnt)
    return counts


# -------------------------
# Tkinter App
# -------------------------
class PatternMatrixGame(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CYBER MATRIX — Pattern Game")
        self.configure(bg=BG_MAIN)
        self.attributes('-fullscreen', True)
        self.bind('<Escape>', lambda e: self.quit())

        # Game state
        self.original = None
        self.grid_data = None
        self.cells = {}
        self.score = 0
        self.lives = LIVES
        self.target_sum = TARGET_SUM

        # UI setup
        self._build_ui()
        self.new_game()

    def _build_ui(self):
        # Main container
        main_container = tk.Frame(self, bg=BG_MAIN)
        main_container.place(relx=0.5, rely=0.5, anchor="center")

        # Left side - Canvas with title
        left_frame = tk.Frame(main_container, bg=BG_MAIN)
        left_frame.grid(row=0, column=0, padx=20, pady=20)

        # Title above the canvas (left side)
        title_label = tk.Label(
            left_frame,
            text="◢ PATTERN MISSING MATRIX ◣",
            fg=ACCENT_CYAN,
            bg=BG_MAIN,
            font=FONT_TITLE,
            anchor="w"
        )
        title_label.pack(anchor="w", pady=(0, 15))

        canvas_w = COLS * CELL_SIZE + PADDING * 2
        canvas_h = ROWS * CELL_SIZE + PADDING * 2
        self.canvas = tk.Canvas(
            left_frame,
            width=canvas_w,
            height=canvas_h,
            bg=BG_CANVAS,
            highlightthickness=2,
            highlightbackground=BORDER_UNKNOWN
        )
        self.canvas.pack()

        # Right side - Info panel
        right_frame = tk.Frame(main_container, bg=BG_MAIN)
        right_frame.grid(row=0, column=1, sticky="n", padx=20, pady=20)

        # Pattern hint box
        pattern_container = tk.Frame(right_frame, bg=PATTERN_BG, bd=2, relief="solid", highlightbackground=ACCENT_CYAN,
                                     highlightthickness=2)
        pattern_container.pack(fill="x", pady=(0, 20))

        self.pattern_label = tk.Label(
            pattern_container,
            text=f"⬢ TARGET PATTERN ⬢\n∑ Each Row = {TARGET_SUM}",
            fg=PATTERN_TEXT,
            bg=PATTERN_BG,
            font=FONT_PATTERN,
            justify="center",
            pady=15,
            padx=20
        )
        self.pattern_label.pack()

        # Hint label
        self.hint_label = tk.Label(
            right_frame,
            text="▸ MISSING CELLS PER COLUMN:",
            fg=ACCENT_CYAN,
            bg=BG_MAIN,
            font=FONT_HINT,
            anchor="w"
        )
        self.hint_label.pack(fill="x", pady=(0, 8))

        # Hint text
        self.hint_text = tk.Text(
            right_frame,
            width=32,
            height=7,
            bg=HINT_BG,
            fg=HINT_TEXT,
            font=FONT_HINT,
            wrap="word",
            bd=2,
            relief="solid",
            highlightbackground=BORDER_KNOWN,
            highlightthickness=1
        )
        self.hint_text.pack(pady=(0, 15))
        self.hint_text.config(state="disabled")

        # Stats frame
        stats_frame = tk.Frame(right_frame, bg=BG_MAIN)
        stats_frame.pack(fill="x", pady=(0, 15))

        self.score_label = tk.Label(
            stats_frame,
            text=f"◆ SCORE: {self.score}",
            fg=SUCCESS_COLOR,
            bg=BG_MAIN,
            font=("Orbitron", 16, "bold")
        )
        self.score_label.pack(anchor="w", pady=(0, 5))

        self.lives_label = tk.Label(
            stats_frame,
            text=f"◆ LIVES: {self.lives}",
            fg=ERROR_COLOR,
            bg=BG_MAIN,
            font=("Orbitron", 16, "bold")
        )
        self.lives_label.pack(anchor="w")

        # Buttons
        btn_frame = tk.Frame(right_frame, bg=BG_MAIN)
        btn_frame.pack(pady=(15, 0), fill="x")

        restart_btn = tk.Button(
            btn_frame,
            text="⟲ RESTART",
            command=self.new_game,
            bg=BTN_BG,
            fg=BTN_TEXT,
            font=("Orbitron", 12, "bold"),
            pady=10,
            cursor="hand2",
            activebackground=ACCENT_BLUE,
            activeforeground="#ffffff",
            bd=0,
            relief="flat"
        )
        restart_btn.pack(side="left", expand=True, fill="x", padx=3)

        hint_btn = tk.Button(
            btn_frame,
            text="◈ REVEAL",
            command=self.reveal_one,
            bg=BTN_BG,
            fg=BTN_TEXT,
            font=("Orbitron", 12, "bold"),
            pady=10,
            cursor="hand2",
            activebackground=ACCENT_BLUE,
            activeforeground="#ffffff",
            bd=0,
            relief="flat"
        )
        hint_btn.pack(side="left", expand=True, fill="x", padx=3)

        # Math Rules Explanation
        rules_container = tk.Frame(right_frame, bg=PATTERN_BG, bd=2, relief="solid", highlightbackground=ACCENT_BLUE,
                                   highlightthickness=1)
        rules_container.pack(pady=(20, 0), fill="x")

        rules_title = tk.Label(
            rules_container,
            text="⬢ GAME MATH RULES ⬢",
            fg=PATTERN_TEXT,
            bg=PATTERN_BG,
            font=("Orbitron", 14, "bold")
        )
        rules_title.pack(pady=(10, 5))

        rules_text = tk.Label(
            rules_container,
            text="1. Each row sum = 300\n"
                 "   Row 0: a+b+c+d+e+f = 300\n"
                 "   Row 1: g+h+i+j+k+l = 300\n\n"
                 "2. Find complete rows first\n"
                 "   Example: 45+52+38+71+49+? = 300\n"
                 "   ? = 300 - (45+52+38+71+49)\n"
                 "   ? = 300 - 255 = 45\n\n"
                 "3. Use the pattern!\n"
                 "   One complete row reveals\n"
                 "   the rule for all others",
            fg=HINT_TEXT,
            bg=PATTERN_BG,
            font=("Consolas", 10),
            justify="left",
            padx=15,
            pady=10
        )
        rules_text.pack()

        # Instructions
        inst_label = tk.Label(
            right_frame,
            text="▸ Click on ? cells to fill\n▸ Find pattern to solve fast\n\n⌨ ESC — EXIT",
            fg=SUCCESS_COLOR,
            bg=BG_MAIN,
            font=("Consolas", 11),
            justify="left"
        )
        inst_label.pack(pady=(15, 0))

        # Bind clicks
        self.canvas.bind("<Button-1>", self.on_canvas_click)

    def new_game(self):
        self.score = 0
        self.lives = LIVES
        full = generate_pattern_matrix(ROWS, COLS, TARGET_SUM, MISSING_COUNT)
        working, hidden = hide_random_cells(full, MISSING_COUNT)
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

                val = self.grid_data[r][c]

                if val is None:
                    # Unknown cell - glowing effect
                    rect = self.canvas.create_rectangle(
                        x0, y0, x1, y1,
                        fill=GRID_UNKNOWN,
                        outline=BORDER_UNKNOWN,
                        width=3,
                        tags=f"cell_{r}_{c}"
                    )
                    text = self.canvas.create_text(
                        (x0 + x1) // 2, (y0 + y1) // 2,
                        text="?",
                        fill=TEXT_UNKNOWN,
                        font=FONT_CELL
                    )
                else:
                    # Known cell
                    rect = self.canvas.create_rectangle(
                        x0, y0, x1, y1,
                        fill=GRID_KNOWN,
                        outline=BORDER_KNOWN,
                        width=2,
                        tags=f"cell_{r}_{c}"
                    )
                    text = self.canvas.create_text(
                        (x0 + x1) // 2, (y0 + y1) // 2,
                        text=str(val),
                        fill=TEXT_KNOWN,
                        font=FONT_CELL
                    )

                self.cells[(r, c)] = (rect, text)

    def on_canvas_click(self, event):
        x = event.x
        y = event.y
        c = (x - PADDING) // CELL_SIZE
        r = (y - PADDING) // CELL_SIZE

        if 0 <= r < ROWS and 0 <= c < COLS:
            if self.grid_data[r][c] is None:
                self.show_input_box(r, c)

    def show_input_box(self, r, c):
        if hasattr(self, "active_entry") and self.active_entry is not None:
            self.active_entry.destroy()

        x0 = PADDING + c * CELL_SIZE
        y0 = PADDING + r * CELL_SIZE

        entry = tk.Entry(
            self.canvas,
            font=FONT_CELL,
            width=4,
            justify="center",
            bg=GRID_UNKNOWN,
            fg=ACCENT_CYAN,
            insertbackground=ACCENT_CYAN,
            bd=2,
            relief="solid"
        )
        entry.place(x=x0 + 20, y=y0 + 25)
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
        try:
            val = int(value_text)
        except Exception:
            messagebox.showinfo("⚠ Invalid Input", "Please enter an integer number.")
            return

        correct = self.original[r][c]

        if val == correct:
            self.grid_data[r][c] = val
            self.score += 10
            self._draw_grid()
            self._update_hint()
            self._update_status_labels()

            if not any(cell is None for row in self.grid_data for cell in row):
                messagebox.showinfo(
                    "◆ VICTORY ◆",
                    f"Congratulations! Matrix completed!\n\n◈ SCORE: {self.score}"
                )
                self.new_game()
        else:
            self.lives -= 1
            self._update_status_labels()
            messagebox.showwarning(
                "✗ INCORRECT",
                f"Wrong answer!\n\n✓ Correct: {correct}\n✗ Your answer: {val}\n\n◆ Lives remaining: {self.lives}"
            )

            if self.lives <= 0:
                messagebox.showerror(
                    "◆ GAME OVER ◆",
                    f"No lives remaining!\n\n◈ FINAL SCORE: {self.score}"
                )
                self.new_game()

    def _update_hint(self):
        counts = matrix_counts_missing(self.grid_data)

        if PANDAS_AVAILABLE:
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
        missing_cells = [
            (r, c) for r in range(ROWS)
            for c in range(COLS)
            if self.grid_data[r][c] is None
        ]

        if not missing_cells:
            messagebox.showinfo("⚠ No Missing Cells", "All cells are revealed.")
            return

        r, c = random.choice(missing_cells)
        revealed_val = self.original[r][c]
        self.grid_data[r][c] = revealed_val
        self.score -= 5

        if self.score < 0:
            self.score = 0

        self._draw_grid()
        self._update_hint()
        self._update_status_labels()

        messagebox.showinfo(
            "◈ REVEALED",
            f"Row [{r}], Col [{c}] = {revealed_val}\n\n(-5 score penalty)"
        )


# -------------------------
# Run the game
# -------------------------
if __name__ == "__main__":
    app = PatternMatrixGame()
    app.mainloop()
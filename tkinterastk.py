import tkinter as tk
from tkinter import ttk
import pandas as pd
import numpy as np
import random

# ========================CYBER COLOR PALETTE=======================
BG_MAIN = "#0a0e1a"  # Deep space blue-black
BG_FRAME = "#0d1117"  # Dark frame
CELL_MISSING = "#e63946"  # Red for NaN
CELL_FILLED = "#06d6a0"  # Green for filled
CELL_NORMAL = "#118ab2"  # Blue for normal
ACCENT_CYAN = "#00d9ff"  # Bright cyan
TEXT_COLOR = "#7dd3fc"  # Light cyan text
HEADER_BG = "#1a2332"  # Header background
BORDER_COLOR = "#00d9ff"  # Cyan border
BTN_PRIMARY = "#1e3a5f"  # Button primary
BTN_DANGER = "#ef4444"  # Button danger
# ==================================================================

# ======================CREATE DATASET=========================
data = {
    'Age': [18, 16, 25, 20, 30, 22, 27],
    'Salary': [1500, 2200, 5000, 12000, 3000, 1800, 2600],
    'Experience': [1, 3, 6, 7, 4, 4.5, 5]
}
df = pd.DataFrame(data)
# =============================================================
# ///////////////////////////////////////////////////////////////////////////////////////

# ======================RANDOM MISSING VALUES==================
for _ in range(4):
    rand_col = random.choice(df.columns)
    rand_row = random.choice(df.index)
    df.loc[rand_row, rand_col] = np.nan
# =============================================================
# ///////////////////////////////////////////////////////////////////////////////////////

# ======================TKINTER MAIN WINDOW====================
root = tk.Tk()
root.title("◢ CYBER PATTERN MATRIX ◣")

# FULL SCREEN
root.attributes('-fullscreen', True)

# ESC for quit
root.bind('<Escape>', lambda e: root.quit())

root.config(bg=BG_MAIN)
# =============================================================
# ///////////////////////////////////////////////////////////////////////////////////////

# ===============TITLE AND SELECTION SECTION===================
title = tk.Label(root, text="◢ PATTERN MISSING MATRIX ◣",
                 font=("Orbitron", 24, "bold"), fg=ACCENT_CYAN, bg=BG_MAIN)
title.pack(pady=15)

subtitle = tk.Label(root, text="▸ Fill the missing (NaN) cells using your chosen pattern!",
                    font=("Consolas", 12), fg=TEXT_COLOR, bg=BG_MAIN)
subtitle.pack()
# ==============================================================
# /////////////////////////////////////////////////////////////////////////////////////////

# =======================PATTERN SELECTION MENU=================
pattern_choice = tk.StringVar(value="Mean")
pattern_frame = tk.Frame(root, bg=BG_MAIN)
pattern_frame.pack(pady=15)

tk.Label(pattern_frame, text="⬢ Choose Pattern:", font=("Orbitron", 12, "bold"),
         fg=ACCENT_CYAN, bg=BG_MAIN).pack(side=tk.LEFT, padx=5)

style = ttk.Style()
style.theme_use('clam')
style.configure("Cyber.TCombobox",
                fieldbackground=HEADER_BG,
                background=BTN_PRIMARY,
                foreground=TEXT_COLOR,
                arrowcolor=ACCENT_CYAN,
                bordercolor=BORDER_COLOR,
                lightcolor=HEADER_BG,
                darkcolor=HEADER_BG)

combo = ttk.Combobox(pattern_frame, textvariable=pattern_choice,
                     values=["Mean", "Median", "Random"], state="readonly",
                     width=15, style="Cyber.TCombobox",
                     font=("Consolas", 11))
combo.pack(side=tk.LEFT, padx=5)
# ==============================================================
# ////////////////////////////////////////////////////////////////////////////////////////

# =========================DRAW A MATRIX========================
frame = tk.Frame(root, bg=BG_MAIN, highlightbackground=BORDER_COLOR,
                 highlightthickness=2, bd=0)
frame.pack(pady=20)

buttons = {}


def get_pattern_value(col, row):
    """Determining the value based on the pattern selected by the user"""
    pattern = pattern_choice.get()

    if pattern == "Mean":

        return round(df[col].mean(skipna=True), 1)

    elif pattern == "Median":

        return round(df[col].median(skipna=True), 1)

    elif pattern == "Mode":

        mode_result = df[col].mode()
        if len(mode_result) > 0:
            return round(mode_result[0], 1)
        else:
            return round(df[col].mean(skipna=True), 1)

    elif pattern == "Forward Fill":

        for i in range(row - 1, -1, -1):
            if pd.notna(df.loc[i, col]):
                return df.loc[i, col]

        for i in range(row + 1, len(df)):
            if pd.notna(df.loc[i, col]):
                return df.loc[i, col]
        return round(df[col].mean(skipna=True), 1)

    elif pattern == "Backward Fill":

        for i in range(row + 1, len(df)):
            if pd.notna(df.loc[i, col]):
                return df.loc[i, col]

        for i in range(row - 1, -1, -1):
            if pd.notna(df.loc[i, col]):
                return df.loc[i, col]
        return round(df[col].mean(skipna=True), 1)

    elif pattern == "Interpolate":
        prev_val = None
        prev_idx = None
        next_val = None
        next_idx = None


        for i in range(row - 1, -1, -1):
            if pd.notna(df.loc[i, col]):
                prev_val = df.loc[i, col]
                prev_idx = i
                break


        for i in range(row + 1, len(df)):
            if pd.notna(df.loc[i, col]):
                next_val = df.loc[i, col]
                next_idx = i
                break


        if prev_val is not None and next_val is not None:

            step = (next_val - prev_val) / (next_idx - prev_idx)
            interpolated = prev_val + step * (row - prev_idx)
            return round(interpolated, 1)
        elif prev_val is not None:
            return prev_val
        elif next_val is not None:
            return next_val
        else:
            return round(df[col].mean(skipna=True), 1)


def on_click(row, col):
    """Fill NaN with pattern when cell is clicked"""
    if pd.isna(df.loc[row, col]):
        val = get_pattern_value(col, row)
        df.loc[row, col] = val
        btn = buttons[(row, col)]
        btn.config(text=str(val), bg=CELL_FILLED, activebackground="#05b285",
                   fg="#ffffff", font=("Orbitron", 10, "bold"))
        result_label.config(text=f"✓ Filled {col} with {pattern_choice.get()} pattern → {val}",
                            fg=CELL_FILLED)
    else:
        result_label.config(text=f"⚠ Cell ({row + 1}, {col}) already filled.", fg="#fbbf24")


# ==============================================================
# /////////////////////////////////////////////////////////////////////////////////////////////////////////////

# ==========================COLUMN HEADINGS=====================
for j, col in enumerate(df.columns):
    lbl = tk.Label(frame, text=col, font=("Orbitron", 12, "bold"),
                   fg=ACCENT_CYAN, bg=HEADER_BG, width=14, pady=8,
                   relief="flat", bd=1, highlightbackground=BORDER_COLOR,
                   highlightthickness=1)
    lbl.grid(row=0, column=j, padx=3, pady=3)
# ==============================================================
# /////////////////////////////////////////////////////////////////////////////////////////////////////////////

# =================CREATE A BUTTON FOR EACH CELL================
for i in range(len(df)):
    for j, col in enumerate(df.columns):
        val = df.loc[i, col]
        text = "?" if pd.isna(val) else str(val)

        if pd.isna(val):
            bg_color = CELL_MISSING
            text_color = "#ffffff"
            font_style = ("Orbitron", 12, "bold")
        else:
            bg_color = CELL_NORMAL
            text_color = "#ffffff"
            font_style = ("Orbitron", 10, "bold")

        btn = tk.Button(frame, text=text, width=14, height=2,
                        bg=bg_color, fg=text_color, font=font_style,
                        relief="flat", activebackground="#0ea5e9",
                        bd=0, cursor="hand2",
                        highlightbackground=BORDER_COLOR if pd.isna(val) else "#1e3a5f",
                        highlightthickness=2,
                        command=lambda i=i, col=col: on_click(i, col))
        btn.grid(row=i + 1, column=j, padx=3, pady=3)
        buttons[(i, col)] = btn
# ==============================================================
# /////////////////////////////////////////////////////////////////////////////////////////////////////////////

# ====================RESULT WINDOW=============================
result_label = tk.Label(root, text="▸ Click on ? cells to fill using pattern",
                        font=("Consolas", 11, "bold"), bg=BG_MAIN, fg=TEXT_COLOR)
result_label.pack(pady=15)
# ==============================================================
# /////////////////////////////////////////////////////////////////////////////////////////////////////////////

# =======================BELLOW THE BUTTONS=====================
bottom_frame = tk.Frame(root, bg=BG_MAIN)
bottom_frame.pack(pady=15)


def show_final_df():
    """Outputting a filled DataFrame to the terminal"""
    print("\n==================◢ FINAL CLEANED DATAFRAME ◣==================")
    print(df)
    result_label.config(text="✓ All missing values filled! Check console for final DataFrame.",
                        fg=CELL_FILLED)
    print("===============================================================\n")


view_btn = tk.Button(bottom_frame, text="◈ Show Cleaned Data", command=show_final_df,
                     bg=BTN_PRIMARY, fg=ACCENT_CYAN, font=("Orbitron", 11, "bold"),
                     width=18, height=2, relief="flat", activebackground="#3b82f6",
                     cursor="hand2", bd=0)
view_btn.grid(row=0, column=0, padx=10)

exit_btn = tk.Button(bottom_frame, text="✗ Exit Game", command=root.destroy,
                     bg=BTN_DANGER, fg="#ffffff", font=("Orbitron", 11, "bold"),
                     width=14, height=2, relief="flat", activebackground="#dc2626",
                     cursor="hand2", bd=0)
exit_btn.grid(row=0, column=1, padx=10)

# ====================INFO LABEL AT BOTTOM======================
info_label = tk.Label(root,
                      text="⌨ ESC — Exit  |  ◢ Pattern-based data cleaning game ◣",
                      font=("Consolas", 9), fg="#6b7280", bg=BG_MAIN)
info_label.pack(side="bottom", pady=10)
# ==============================================================

root.mainloop()
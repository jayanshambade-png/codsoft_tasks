from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st
from game_logic import check_winner, is_draw, search_ai_move, analyze_human_options

st.set_page_config(page_title="Minimax Tic-Tac-Toe", page_icon="⭕", layout="centered")
st.html('<style>[data-testid="stCaptionContainer"] { opacity: 1; }</style>')
st.title("Minimax Tic-Tac-Toe")
st.write("Play your next move. Explore the possibilities with Coach Hints.")
st.html('''<style>
.st-key-board [data-testid="stHorizontalBlock"] {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 5px;
}
.st-key-board > [data-testid="stLayoutWrapper"] + [data-testid="stLayoutWrapper"] {
    border-top: 5px solid #b6b9bd;
}
.st-key-board [data-testid="stColumn"] { min-inline-size: 0; inline-size: 100%; }
.st-key-board [data-testid="stColumn"] + [data-testid="stColumn"] {
    box-shadow: -5px 0 #b6b9bd;
}
.st-key-board button {
    position: relative;
    aspect-ratio: 1;
    border: 0;
    border-radius: 0;
    background: transparent;
    color: #222;
    box-shadow: none;
}
.st-key-board button:enabled:hover { background: #edf0f4; color: #222; }
.st-key-board button:focus-visible { outline: 2px solid currentColor; outline-offset: -4px; }
.st-key-board button:disabled { opacity: 1; background: transparent; color: #222; }
.st-key-board button p { font-size: 0.95rem; line-height: 1.2; }
.st-key-board button strong { font-size: clamp(2.5rem, 9vw, 4rem); color: #222; }
.st-key-board button em {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip-path: inset(50%);
}
</style>''')

first_control, coach_control, reset_control = st.columns([2, 1, 1], vertical_alignment="bottom")
first = first_control.segmented_control("First Move", ["Human (X)", "AI (O)"], default="Human (X)")
coach = coach_control.toggle("Coach Hints", value=False)
reset = reset_control.button("New Game", width="stretch")
first = first or "Human (X)"
if "board" not in st.session_state or st.session_state.get("first") != first or reset:
    st.session_state.board = [" "] * 9
    st.session_state.turn = "O" if first == "AI (O)" else "X"
    st.session_state.first = first
    st.session_state.ai_stats = None
board = st.session_state.board


def human_move(index):
    if st.session_state.turn == "X" and board[index] == " " and not check_winner(board):
        board[index] = "X"
        st.session_state.turn = "O"


if st.session_state.turn == "O" and not check_winner(board) and not is_draw(board):
    index, stats, elapsed = search_ai_move(board)
    board[index] = "O"
    st.session_state.ai_stats = (stats, elapsed)
    st.session_state.turn = "X"

winner = check_winner(board)
finished = winner is not None or is_draw(board)
status = f"{winner} wins" if winner else "Draw" if is_draw(board) else "Your turn · X"
st.subheader(status)
hints = analyze_human_options(board) if coach and not finished else {}
with st.container(key="board", width=360, gap=None):
    for row in range(3):
        columns = st.columns(3, gap=None)
        for col, column in enumerate(columns):
            index = row * 3 + col
            mark = board[index]
            label = f"**{mark}**" if mark != " " else f"*Row {row + 1}, column {col + 1}*"
            if index in hints:
                label += f" {hints[index]}"
            column.button(label, key=f"cell_{index}", width="stretch",
                          disabled=finished or mark != " ", on_click=human_move, args=(index,),
                          help=f"Row {row + 1}, column {col + 1}")

st.space("small")
game_status, states, timing = st.columns(3)
game_status.metric("Game Status", status, border=True)
search = st.session_state.ai_stats
states.metric("States Evaluated", f"{search[0]['states']:,}" if search else "—", border=True)
timing.metric("Search Time (ms)", f"{search[1]:.2f}" if search else "—", border=True)
if search:
    st.caption(f"{search[0]['pruned_branches']:,} sibling branches pruned in the last search.")
if coach:
    st.caption("Win, Draw, and Loss show the outcome your move can achieve against optimal play.")

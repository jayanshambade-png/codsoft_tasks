"""Enumerate all human continuations against this deterministic AI, in both turn orders."""

from functools import lru_cache
from game_logic import analyze_human_options, best_ai_move, check_winner, is_draw


@lru_cache(maxsize=None)
def ai_choice(position):
    return best_ai_move(list(position))[0]


def simulate(board, ai_turn, counts):
    winner = check_winner(board)
    if winner or is_draw(board):
        counts["ai_wins" if winner == "O" else "ai_losses" if winner == "X" else "draws"] += 1
        return
    moves = [ai_choice(tuple(board))] if ai_turn else [i for i, v in enumerate(board) if v == " "]
    for move in moves:
        board[move] = "O" if ai_turn else "X"
        simulate(board, not ai_turn, counts)
        board[move] = " "


def main():
    for ai_first in (False, True):
        counts = dict(ai_wins=0, draws=0, ai_losses=0)
        simulate([" "] * 9, ai_first, counts)
        assert counts["ai_losses"] == 0
        print(f"{'AI' if ai_first else 'Human'} first: games={sum(counts.values())}, "
              f"AI wins={counts['ai_wins']}, draws={counts['draws']}, AI losses={counts['ai_losses']}")
    board = ["X", "X", " ", "O", "O", " ", " ", " ", " "]
    snapshot = board.copy()
    assert analyze_human_options(board)[2] == "Win"
    assert board == snapshot
    assert best_ai_move(board)[0] == 5
    assert board == snapshot
    assert best_ai_move(["X", "X", "X", "O", "O", " ", " ", " ", " "])[0] is None
    assert set(analyze_human_options([" "] * 9).values()) == {"Draw"}
    print("PASS tic-tac-toe: exhaustive human paths, both starters; zero AI losses; coach and board integrity")


if __name__ == "__main__":
    main()

"""Complete Minimax search. Alpha-beta skips branches that cannot change a choice."""

from math import inf
from time import perf_counter

LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]


def check_winner(board):
    for a, b, c in LINES:
        if board[a] != " " and board[a] == board[b] == board[c]:
            return board[a]
    return None


def is_draw(board):
    return " " not in board and check_winner(board) is None


def minimax(board, depth, is_maximizing, alpha, beta, ai_mark, human_mark, stats):
    stats["states"] += 1
    winner = check_winner(board)
    if winner == ai_mark:
        return 10 - depth
    if winner == human_mark:
        return depth - 10
    if is_draw(board):
        return 0
    best = -inf if is_maximizing else inf
    empty = [i for i, value in enumerate(board) if value == " "]
    for offset, i in enumerate(empty):
        board[i] = ai_mark if is_maximizing else human_mark
        value = minimax(board, depth + 1, not is_maximizing, alpha, beta, ai_mark, human_mark, stats)
        board[i] = " "
        if is_maximizing:
            best = max(best, value)
            alpha = max(alpha, best)
        else:
            best = min(best, value)
            beta = min(beta, best)
        if beta <= alpha:
            # Count unvisited sibling branches, not an invented number of descendant states.
            stats["pruned_branches"] = stats.get("pruned_branches", 0) + len(empty) - offset - 1
            break
    return best


def search_ai_move(board, ai_mark="O", human_mark="X"):
    start = perf_counter()
    stats = {"states": 0, "pruned_branches": 0}
    if len(board) != 9 or any(x not in (" ", "X", "O") for x in board):
        raise ValueError("Board must contain nine X, O, or space cells.")
    if {ai_mark, human_mark} != {"X", "O"}:
        raise ValueError("Players must use different X and O marks.")
    if check_winner(board) or is_draw(board):
        return None, stats, (perf_counter() - start) * 1000
    best_index, best_score = None, -inf
    for i, value in enumerate(board):
        if value != " ":
            continue
        board[i] = ai_mark
        score = minimax(board, 0, False, -inf, inf, ai_mark, human_mark, stats)
        board[i] = " "
        if score > best_score:
            best_index, best_score = i, score
    return best_index, stats, (perf_counter() - start) * 1000


def best_ai_move(board, ai_mark="O", human_mark="X"):
    index, stats, elapsed = search_ai_move(board, ai_mark, human_mark)
    return index, stats["states"], elapsed


def analyze_human_options(board, human_mark="X", ai_mark="O"):
    if check_winner(board) or is_draw(board):
        return {}
    hints = {}
    for i, value in enumerate(board):
        if value != " ":
            continue
        board[i] = human_mark
        score = minimax(board, 0, True, -inf, inf, ai_mark, human_mark, {"states": 0})
        board[i] = " "
        hints[i] = "Win" if score < 0 else "Loss" if score > 0 else "Draw"
    return hints

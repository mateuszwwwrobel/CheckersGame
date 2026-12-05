"""
Computer opponent: minimax search with alpha-beta pruning. Has no GUI dependencies.
"""
import random

from checkers import SIZE, King

LEVELS = {'easy': 2, 'medium': 4, 'hard': 6}

WIN_SCORE = 100_000
MAN_VALUE = 100
KING_VALUE = 300


def evaluate(board):
    """
    Score of the position from the point of view of the player to move.
    """
    score = 0
    for (row, column), piece in board.pieces.items():
        if isinstance(piece, King):
            value = KING_VALUE
        else:
            # Men are worth more the closer they get to promotion.
            advanced = SIZE - 1 - abs(board.promotion_row(piece.color) - row)
            value = MAN_VALUE + 4 * advanced
        # Slight preference for the middle of the board.
        if 2 <= column <= 5 and 2 <= row <= 5:
            value += 5
        score += value if piece.color == board.turn else -value
    return score


def _search(board, depth, alpha, beta, ply):
    moves = board.legal_moves()
    if not moves:
        # The sooner the loss, the worse.
        return -WIN_SCORE + ply
    if board.draw_limit_reached():
        return 0
    # Never evaluate in the middle of an exchange: captures are searched to the end.
    if depth <= 0 and not moves[0].captured:
        return evaluate(board)

    for move in moves:
        score = -_search(board.after(move), depth - 1, -beta, -alpha, ply + 1)
        if score >= beta:
            return score
        alpha = max(alpha, score)
    return alpha


def choose_move(board, level='medium', rng=random):
    """
    Pick a move for the player to move. Equally good moves are chosen at random.
    """
    moves = board.legal_moves()
    if not moves:
        raise ValueError('There is no legal move')
    if len(moves) == 1:
        return moves[0]

    depth = LEVELS[level]
    best_score, best_moves = None, []
    for move in moves:
        # The window is one point wider than needed so that ties are scored exactly.
        beta = WIN_SCORE if best_score is None else -(best_score - 1)
        score = -_search(board.after(move), depth - 1, -WIN_SCORE, beta, 1)
        if best_score is None or score > best_score:
            best_score, best_moves = score, [move]
        elif score == best_score:
            best_moves.append(move)
    return rng.choice(best_moves)

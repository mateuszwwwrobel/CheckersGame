"""
Rules engine for Polish checkers played on an 8x8 board. Has no GUI dependencies.

    - men move one square diagonally forward, but capture both forward and backward,
    - kings ("flying kings") move and capture along a whole diagonal,
    - capturing is mandatory and the sequence taking the most pieces must be chosen,
    - captured pieces leave the board only after the whole sequence is finished,
    - a man is promoted only if its move ends on the last row,
    - a player who cannot move loses.

A square is a (row, column) tuple, row 0 being the top of the board.
"""
from dataclasses import dataclass

from constants import BLACK, WHITE

SIZE = 8
DIRECTIONS = ((-1, -1), (-1, 1), (1, -1), (1, 1))
# Draw after this many half-moves of kings only, without any capture.
DRAW_LIMIT = 50


def opponent(color):
    return BLACK if color == WHITE else WHITE


def is_dark(square):
    row, column = square
    return (row + column) % 2 == 1


def is_on_board(square):
    row, column = square
    return 0 <= row < SIZE and 0 <= column < SIZE


class Pawn:
    """
    A man, either black or white.
    """

    def __init__(self, color):
        if color not in (BLACK, WHITE):
            raise ValueError(f'Unknown color: {color!r}')
        self.color = color

    def __str__(self):
        return f"{self.color.capitalize()} {type(self).__name__}"


class King(Pawn):
    """
    A king, either black or white.
    """


@dataclass(frozen=True)
class Move:
    """
    path     - the starting square followed by every square the piece lands on,
    captured - squares of the captured pieces, in capture order.
    """
    path: tuple
    captured: tuple = ()

    @property
    def start(self):
        return self.path[0]

    @property
    def end(self):
        return self.path[-1]


class Board:
    """
    State of a game: position of the pieces and whose turn it is.
    """

    def __init__(self, bottom_color=WHITE, pieces=None, turn=WHITE):
        """
        :param bottom_color: color of the pieces which start at the bottom of the board.
        :param pieces: optional {square: Pawn/King} position; the starting one if omitted.
        :param turn: color to move. White starts a game.
        """
        self.bottom_color = bottom_color
        self.turn = turn
        self.quiet_king_moves = 0
        self.pieces = self._starting_position() if pieces is None else dict(pieces)

    def _starting_position(self):
        pieces = {}
        for row in range(SIZE):
            for column in range(SIZE):
                if not is_dark((row, column)):
                    continue
                if row < 3:
                    pieces[(row, column)] = Pawn(opponent(self.bottom_color))
                elif row > 4:
                    pieces[(row, column)] = Pawn(self.bottom_color)
        return pieces

    def __str__(self):
        symbols = {(WHITE, Pawn): 'w', (WHITE, King): 'W',
                   (BLACK, Pawn): 'b', (BLACK, King): 'B'}
        rows = []
        for row in range(SIZE):
            cells = []
            for column in range(SIZE):
                piece = self.pieces.get((row, column))
                cells.append(symbols[piece.color, type(piece)] if piece else '.')
            rows.append(' '.join(cells))
        return '\n'.join(rows)

    def forward(self, color):
        """Row step of a man of the given color."""
        return -1 if color == self.bottom_color else 1

    def promotion_row(self, color):
        return 0 if color == self.bottom_color else SIZE - 1

    def legal_moves(self):
        """
        All moves the player to move is allowed to make.
        """
        own = [(square, piece) for square, piece in sorted(self.pieces.items())
               if piece.color == self.turn]

        captures = []
        for square, piece in own:
            captures.extend(self._captures(piece, (square,), ()))
        if captures:
            most = max(len(move.captured) for move in captures)
            return [move for move in captures if len(move.captured) == most]

        return [move for square, piece in own for move in self._quiet_moves(square, piece)]

    def _is_free(self, square, start):
        """The moving piece has already left its starting square."""
        return is_on_board(square) and (square == start or square not in self.pieces)

    def _quiet_moves(self, square, piece):
        is_king = isinstance(piece, King)
        for row_step, column_step in DIRECTIONS:
            if not is_king and row_step != self.forward(piece.color):
                continue
            target = (square[0] + row_step, square[1] + column_step)
            while self._is_free(target, square):
                yield Move((square, target))
                if not is_king:
                    break
                target = (target[0] + row_step, target[1] + column_step)

    def _captures(self, piece, path, captured):
        """
        Yield every complete capture sequence which continues the given one.
        """
        start, current = path[0], path[-1]
        is_king = isinstance(piece, King)

        for row_step, column_step in DIRECTIONS:
            victim = (current[0] + row_step, current[1] + column_step)
            while is_king and self._is_free(victim, start):
                victim = (victim[0] + row_step, victim[1] + column_step)

            target_piece = self.pieces.get(victim)
            if (victim == start or victim in captured
                    or target_piece is None or target_piece.color == piece.color):
                continue

            landing = (victim[0] + row_step, victim[1] + column_step)
            while self._is_free(landing, start):
                new_path = path + (landing,)
                new_captured = captured + (victim,)
                continuations = list(self._captures(piece, new_path, new_captured))
                if continuations:
                    yield from continuations
                else:
                    yield Move(new_path, new_captured)
                if not is_king:
                    break
                landing = (landing[0] + row_step, landing[1] + column_step)

    def make_move(self, move):
        """
        Make a legal move and pass the turn to the opponent.
        """
        if move not in self.legal_moves():
            raise ValueError(f'Illegal move: {move}')
        self._apply(move)

    def copy(self):
        board = Board(self.bottom_color, pieces=self.pieces, turn=self.turn)
        board.quiet_king_moves = self.quiet_king_moves
        return board

    def after(self, move):
        """
        Copy of the board with the move made. The move is trusted to be legal.
        """
        board = self.copy()
        board._apply(move)
        return board

    def _apply(self, move):
        piece = self.pieces.pop(move.start)
        for square in move.captured:
            del self.pieces[square]

        if isinstance(piece, King) and not move.captured:
            self.quiet_king_moves += 1
        else:
            self.quiet_king_moves = 0

        if not isinstance(piece, King) and move.end[0] == self.promotion_row(piece.color):
            piece = King(piece.color)
        self.pieces[move.end] = piece
        self.turn = opponent(self.turn)

    def winner(self):
        """
        Color of the winner, or None if nobody has won.
        """
        if not self.legal_moves():
            return opponent(self.turn)
        return None

    def draw_limit_reached(self):
        return self.quiet_king_moves >= DRAW_LIMIT

    def is_draw(self):
        return self.draw_limit_reached() and self.winner() is None

    def is_over(self):
        return self.winner() is not None or self.is_draw()

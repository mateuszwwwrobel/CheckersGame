"""
Turns clicks on squares into moves. Has no GUI dependencies.
"""
from checkers import Board


class Game:
    """
    A game in progress together with the player's current selection. A multiple capture
    is entered by clicking every landing square one after another.
    """

    def __init__(self, bottom_color=None, board=None):
        self.board = board or Board(bottom_color)
        self.path = ()
        self._moves = self.board.legal_moves()

    @property
    def selected(self):
        """Square on which the selected piece currently stands, or None."""
        return self.path[-1] if self.path else None

    @property
    def must_capture(self):
        return any(move.captured for move in self._moves)

    def _candidates(self):
        """Legal moves which begin with the current path."""
        return [move for move in self._moves if move.path[:len(self.path)] == self.path]

    def targets(self):
        """Squares the selected piece can be moved to with the next click."""
        if not self.path:
            return set()
        return {move.path[len(self.path)] for move in self._candidates()}

    def pieces(self):
        """
        Position to display, including a partially entered capture. Captured pieces
        stay on the board until the whole sequence is finished.
        """
        pieces = dict(self.board.pieces)
        if len(self.path) > 1:
            pieces[self.path[-1]] = pieces.pop(self.path[0])
        return pieces

    def click(self, square):
        """
        Handle a click on a square.

        :return: True if the click finished a move.
        """
        if self.board.is_over():
            return False

        if square in self.targets():
            path = self.path + (square,)
            for move in self._candidates():
                if move.path == path:
                    self.board.make_move(move)
                    self.path = ()
                    self._moves = self.board.legal_moves()
                    return True
            self.path = path
        elif square == self.selected:
            self.path = ()
        elif len(self.path) <= 1 and any(move.start == square for move in self._moves):
            self.path = (square,)
        return False

"""
Turns clicks on squares into moves. Has no GUI dependencies.
"""
from checkers import Board


class Game:
    """
    A game in progress together with the player's current selection. A multiple capture
    is entered by clicking every landing square one after another.
    """

    def __init__(self, bottom_color=None, board=None, computer_color=None):
        """
        :param computer_color: color played by the computer, None in a two player game.
        """
        self.board = board or Board(bottom_color)
        self.computer_color = computer_color
        self.history = []
        self.path = ()
        self._moves = self.board.legal_moves()

    @property
    def selected(self):
        """Square on which the selected piece currently stands, or None."""
        return self.path[-1] if self.path else None

    @property
    def must_capture(self):
        return any(move.captured for move in self._moves)

    @property
    def computer_to_move(self):
        return self.board.turn == self.computer_color and not self.board.is_over()

    def _candidates(self):
        """Legal moves which begin with the current path."""
        return [move for move in self._moves if move.path[:len(self.path)] == self.path]

    def targets(self):
        """Squares the selected piece can be moved to with the next click."""
        if not self.path:
            return set()
        return {move.path[len(self.path)] for move in self._candidates()}

    def forced_pieces(self):
        """
        Squares of the other pieces the player may select when a capture is mandatory.
        Empty during a multiple capture and while the computer is to move.
        """
        if len(self.path) > 1 or self.computer_to_move:
            return set()
        return {move.start for move in self._moves if move.captured} - {self.selected}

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
        Handle a player's click on a square. Ignored while the computer is to move.

        :return: True if the click finished a move.
        """
        if self.computer_to_move:
            return False
        return self.advance(square)

    def advance(self, square):
        """
        Same as click, but for whoever is to move. The computer enters its moves with it.
        """
        if self.board.is_over():
            return False

        if square in self.targets():
            path = self.path + (square,)
            for move in self._candidates():
                if move.path == path:
                    self.history.append(self.board.copy())
                    self.board.make_move(move)
                    self._reset_selection()
                    return True
            self.path = path
        elif square == self.selected:
            self.path = ()
        elif len(self.path) <= 1 and any(move.start == square for move in self._moves):
            self.path = (square,)
        return False

    def _undo_index(self):
        """Index of the latest position in history in which a person was to move."""
        for index in range(len(self.history) - 1, -1, -1):
            if self.history[index].turn != self.computer_color:
                return index
        return None

    @property
    def can_undo(self):
        return self._undo_index() is not None

    def undo(self):
        """
        Take back the last move. Against the computer, its reply is taken back too, so
        that it is the player's turn again.

        :return: True if anything has been taken back.
        """
        index = self._undo_index()
        if index is None:
            return False
        self.board = self.history[index]
        del self.history[index:]
        self._reset_selection()
        return True

    def _reset_selection(self):
        self.path = ()
        self._moves = self.board.legal_moves()

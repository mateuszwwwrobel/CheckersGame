import random
import unittest

from ai import LEVELS, choose_move
from checkers import DRAW_LIMIT, Board, King, Move, Pawn, is_dark
from constants import BLACK, WHITE
from game import Game


def board(pieces, turn=WHITE):
    return Board(WHITE, pieces=pieces, turn=turn)


def w():
    return Pawn(WHITE)


def b():
    return Pawn(BLACK)


class StartingPositionTest(unittest.TestCase):
    def test_twelve_pieces_each_on_dark_squares(self):
        for bottom in (WHITE, BLACK):
            start = Board(bottom)
            self.assertTrue(all(is_dark(square) for square in start.pieces))
            for color in (WHITE, BLACK):
                self.assertEqual(sum(p.color == color for p in start.pieces.values()), 12)
            self.assertEqual(start.pieces[(7, 0)].color, bottom)
            self.assertEqual(start.turn, WHITE)
            self.assertEqual(len(start.legal_moves()), 7)


class ManTest(unittest.TestCase):
    def test_moves_only_forward(self):
        moves = board({(4, 3): w()}).legal_moves()
        self.assertEqual({m.end for m in moves}, {(3, 2), (3, 4)})

    def test_black_at_top_moves_down(self):
        moves = board({(2, 3): b()}, turn=BLACK).legal_moves()
        self.assertEqual({m.end for m in moves}, {(3, 2), (3, 4)})

    def test_captures_backward(self):
        moves = board({(4, 3): w(), (5, 4): b()}).legal_moves()
        self.assertEqual(moves, [Move(((4, 3), (6, 5)), ((5, 4),))])

    def test_cannot_capture_own_or_protected_piece(self):
        moves = board({(5, 2): w(), (4, 3): w()}).legal_moves()
        self.assertFalse(any(m.captured for m in moves))
        moves = board({(5, 2): w(), (4, 3): b(), (3, 4): b()}).legal_moves()
        self.assertFalse(any(m.captured for m in moves))

    def test_capture_is_mandatory_for_the_whole_side(self):
        moves = board({(5, 2): w(), (4, 3): b(), (7, 6): w()}).legal_moves()
        self.assertEqual({m.start for m in moves}, {(5, 2)})

    def test_longest_capture_must_be_chosen(self):
        position = board({(5, 2): w(), (4, 1): b(), (4, 3): b(), (2, 5): b()})
        self.assertEqual(position.legal_moves(),
                         [Move(((5, 2), (3, 4), (1, 6)), ((4, 3), (2, 5)))])


class PromotionTest(unittest.TestCase):
    def test_promotion(self):
        position = board({(1, 2): w(), (5, 0): b()})
        position.make_move(Move(((1, 2), (0, 1))))
        self.assertIsInstance(position.pieces[(0, 1)], King)

    def test_passing_last_row_during_capture_does_not_promote(self):
        position = board({(2, 1): w(), (1, 2): b(), (1, 4): b()})
        (move,) = position.legal_moves()
        self.assertEqual(move.path, ((2, 1), (0, 3), (2, 5)))
        position.make_move(move)
        self.assertNotIsInstance(position.pieces[(2, 5)], King)


class KingTest(unittest.TestCase):
    def test_cannot_pass_through_own_piece(self):
        moves = board({(7, 0): King(WHITE), (5, 2): w()}).legal_moves()
        self.assertEqual([m.end for m in moves if m.start == (7, 0)], [(6, 1)])

    def test_cannot_jump_two_adjacent_pieces(self):
        moves = board({(7, 0): King(WHITE), (5, 2): b(), (4, 3): b()}).legal_moves()
        self.assertFalse(any(m.captured for m in moves))

    def test_distant_capture_with_choice_of_landing(self):
        moves = board({(7, 0): King(WHITE), (4, 3): b()}).legal_moves()
        self.assertEqual({m.end for m in moves}, {(3, 4), (2, 5), (1, 6), (0, 7)})
        self.assertTrue(all(m.captured == ((4, 3),) for m in moves))

    def test_captured_piece_is_removed(self):
        position = board({(7, 0): King(WHITE), (4, 3): b(), (0, 1): b()})
        position.make_move(position.legal_moves()[0])
        self.assertNotIn((4, 3), position.pieces)

    def test_same_piece_is_never_captured_twice(self):
        position = board({(7, 0): King(WHITE), (5, 2): b(), (2, 3): b(), (2, 5): b()})
        for move in position.legal_moves():
            self.assertEqual(len(move.captured), len(set(move.captured)))


class ResultTest(unittest.TestCase):
    def test_blocked_player_loses(self):
        position = board({(2, 7): w(), (1, 6): b(), (0, 5): b()})
        self.assertEqual(position.winner(), BLACK)

    def test_capturing_last_piece_wins(self):
        position = board({(5, 2): w(), (4, 3): b()})
        position.make_move(position.legal_moves()[0])
        self.assertEqual(position.winner(), WHITE)

    def test_draw_by_king_moves(self):
        position = board({(7, 0): King(WHITE), (0, 1): King(BLACK)})
        position.quiet_king_moves = DRAW_LIMIT
        self.assertTrue(position.is_draw())

    def test_illegal_move_is_rejected(self):
        with self.assertRaises(ValueError):
            Board(WHITE).make_move(Move(((5, 0), (3, 2))))


class GameTest(unittest.TestCase):
    def test_multiple_capture_is_entered_step_by_step(self):
        game = Game(board=board({(5, 2): w(), (4, 3): b(), (2, 5): b(), (0, 1): b()}))
        self.assertFalse(game.click((5, 2)))
        self.assertFalse(game.click((3, 4)))
        self.assertEqual(game.selected, (3, 4))
        self.assertEqual(len(game.pieces()), 4)
        self.assertTrue(game.click((1, 6)))
        self.assertEqual(set(game.board.pieces), {(1, 6), (0, 1)})
        self.assertEqual(game.board.turn, BLACK)

    def test_selection_can_be_changed_and_cancelled(self):
        game = Game(WHITE)
        game.click((5, 0))
        game.click((5, 2))
        self.assertEqual(game.selected, (5, 2))
        game.click((2, 1))
        self.assertEqual(game.selected, (5, 2))
        game.click((5, 2))
        self.assertIsNone(game.selected)

    def test_pieces_which_have_to_capture_are_reported(self):
        position = board({(5, 2): w(), (4, 3): b(), (7, 6): King(WHITE), (5, 4): b(),
                          (7, 0): w()})
        game = Game(board=position)
        forced = game.forced_pieces()
        self.assertEqual(forced, {move.start for move in position.legal_moves()})
        self.assertNotIn((7, 0), forced)
        chosen = min(forced)
        game.click(chosen)
        self.assertEqual(game.forced_pieces(), forced - {chosen})

    def test_nothing_is_reported_without_a_capture_or_during_one(self):
        self.assertEqual(Game(WHITE).forced_pieces(), set())
        game = Game(board=board({(5, 2): w(), (4, 3): b(), (2, 5): b()}))
        self.assertEqual(game.forced_pieces(), {(5, 2)})
        game.click((5, 2))
        game.click((3, 4))
        self.assertEqual(game.forced_pieces(), set())

    def test_clicking_never_changes_a_king_into_a_man(self):
        game = Game(board=board({(7, 0): King(WHITE), (7, 4): w(), (0, 1): b()}))
        game.click((7, 0))
        game.click((7, 4))
        self.assertIsInstance(game.pieces()[(7, 0)], King)


class UndoTest(unittest.TestCase):
    def test_undo_restores_the_position_and_the_turn(self):
        game = Game(WHITE)
        start = str(game.board)
        self.assertFalse(game.can_undo)
        game.click((5, 0))
        game.click((4, 1))
        self.assertTrue(game.undo())
        self.assertEqual((str(game.board), game.board.turn), (start, WHITE))
        self.assertFalse(game.undo())

    def test_undo_brings_back_captured_pieces(self):
        game = Game(board=board({(5, 2): w(), (4, 3): b()}))
        game.click((5, 2))
        game.click((3, 4))
        self.assertTrue(game.board.is_over())
        game.undo()
        self.assertEqual(set(game.board.pieces), {(5, 2), (4, 3)})
        self.assertFalse(game.board.is_over())

    def test_against_computer_both_moves_are_taken_back(self):
        game = Game(WHITE, computer_color=BLACK)
        start = str(game.board)
        game.click((5, 0))
        game.click((4, 1))
        self.assertTrue(game.computer_to_move)
        self.assertFalse(game.click((2, 1)))
        self.assertIsNone(game.selected)
        move = game.board.legal_moves()[0]
        game.advance(move.start)
        game.advance(move.end)
        game.undo()
        self.assertEqual((str(game.board), game.board.turn), (start, WHITE))

    def test_computer_opening_move_cannot_be_taken_back(self):
        game = Game(BLACK, computer_color=WHITE)
        move = game.board.legal_moves()[0]
        game.advance(move.start)
        game.advance(move.end)
        self.assertFalse(game.can_undo)


class ComputerTest(unittest.TestCase):
    def test_chooses_a_legal_move_and_leaves_the_board_alone(self):
        for level in LEVELS:
            start = Board(WHITE)
            before = str(start)
            self.assertIn(choose_move(start, level, random.Random(0)), start.legal_moves())
            self.assertEqual(str(start), before)

    def test_does_not_give_away_a_man(self):
        # Moving to (4, 3) would let black capture at once.
        position = board({(5, 2): w(), (3, 4): b(), (0, 7): b()})
        for seed in range(10):
            self.assertEqual(choose_move(position, 'easy', random.Random(seed)).end, (4, 1))

    def test_takes_the_winning_capture(self):
        position = board({(5, 2): w(), (4, 3): b()})
        for level in LEVELS:
            self.assertEqual(choose_move(position, level).end, (3, 4))

    def test_beats_a_random_player(self):
        rng = random.Random(3)
        for number in range(10):
            computer = (WHITE, BLACK)[number % 2]
            current = Board(WHITE)
            for _ in range(400):
                if current.is_over():
                    break
                if current.turn == computer:
                    current.make_move(choose_move(current, 'medium', rng))
                else:
                    current.make_move(rng.choice(current.legal_moves()))
            self.assertEqual(current.winner(), computer, number)


class RandomGamesTest(unittest.TestCase):
    def test_random_games_keep_the_board_consistent(self):
        rng = random.Random(1)
        for number in range(300):
            game = Game(rng.choice((WHITE, BLACK)))
            for _ in range(1000):
                if game.board.is_over():
                    break
                before = len(game.board.pieces)
                move = rng.choice(game.board.legal_moves())
                for square in move.path[:-1]:
                    self.assertFalse(game.click(square))
                self.assertTrue(game.click(move.end), (number, move))
                self.assertEqual(len(game.board.pieces), before - len(move.captured))
                self.assertTrue(all(is_dark(s) for s in game.board.pieces))
            self.assertTrue(game.board.is_over())


if __name__ == '__main__':
    unittest.main()

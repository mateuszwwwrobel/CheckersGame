import threading

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.properties import BooleanProperty
from kivy.resources import resource_add_path
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.widget import Widget

from ai import choose_move
from checkers import SIZE, King, is_dark, opponent
from constants import BASE_DIR, BLACK, WHITE, BLANK_WHITE, BLANK_DARK, WHITE_PAWN, BLACK_KING, \
    WHITE_KING, BLACK_PAWN, CLICKED_BLACK_PAWN, CLICKED_WHITE_PAWN, CLICKED_BLANK, ICON, \
    CLICKED_BLACK_KING, CLICKED_WHITE_KING, AVAILABLE_MOVE
from game import Game

# Pause before the computer moves and between the jumps of its capture, in seconds.
COMPUTER_DELAY = .5

# Text of the opponent selector -> level of the computer, None for two players.
OPPONENTS = {
    'Two players': None,
    'Computer: easy': 'easy',
    'Computer: medium': 'medium',
    'Computer: hard': 'hard',
}

# (color, is king, is selected) -> image
PIECE_IMAGES = {
    (BLACK, False, False): BLACK_PAWN,
    (BLACK, False, True): CLICKED_BLACK_PAWN,
    (BLACK, True, False): BLACK_KING,
    (BLACK, True, True): CLICKED_BLACK_KING,
    (WHITE, False, False): WHITE_PAWN,
    (WHITE, False, True): CLICKED_WHITE_PAWN,
    (WHITE, True, False): WHITE_KING,
    (WHITE, True, True): CLICKED_WHITE_KING,
}


class SquareButton(Button):
    """
    A square of the board. The frame drawn when it is highlighted is defined in checkers.kv.
    """
    highlighted = BooleanProperty(False)


class CheckersLayout(Widget):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.game = None
        self.level = None
        # Identifies the computer's turn in progress; replaced to cancel it.
        self.computer_turn = None
        self.squares = {}
        self.init_buttons()

    def init_buttons(self):
        """
        Create the 64 buttons which make up the board.
        """
        for row in range(SIZE):
            for column in range(SIZE):
                square = (row, column)
                image = BLANK_DARK if is_dark(square) else BLANK_WHITE
                button = SquareButton(background_normal=image, background_down=CLICKED_BLANK,
                                      border=(0, 0, 0, 0))
                button.bind(on_press=lambda _, clicked=square: self.square_clicked(clicked))
                self.ids.buttons_widget.add_widget(button)
                self.squares[square] = button

    def new_game(self, black_checkbox, white_checkbox):
        """
        Ask for confirmation and start a game with the chosen color at the bottom.
        """
        if black_checkbox.active:
            self.confirm_new_game(BLACK)
        elif white_checkbox.active:
            self.confirm_new_game(WHITE)
        else:
            self.show_message('Color Error', 'Please choose a color first.')

    def start_game(self, bottom_color):
        """
        Start a game against the opponent chosen in the selector.
        """
        self.level = OPPONENTS[self.ids.opponent_spinner.text]
        computer_color = opponent(bottom_color) if self.level else None
        self.computer_turn = None
        self.game = Game(bottom_color, computer_color=computer_color)
        self.refresh()
        self.start_computer_turn()

    def square_clicked(self, square):
        if self.game is None:
            return

        if self.game.click(square):
            self.finish_move()
        else:
            self.refresh()

    def finish_move(self):
        self.refresh()
        if self.game.board.is_over():
            self.show_message('Game over', self.status_text())
        else:
            self.start_computer_turn()

    def undo(self):
        if self.game is not None and self.game.undo():
            self.computer_turn = None
            self.refresh()

    def start_computer_turn(self):
        """
        If the computer is to move, search for its move without freezing the window.
        """
        if not self.game.computer_to_move:
            return

        turn = self.computer_turn = object()
        board = self.game.board.copy()
        level = self.level

        def search():
            move = choose_move(board, level)
            Clock.schedule_once(lambda _: self.play_computer_path(turn, move.path),
                                COMPUTER_DELAY)

        threading.Thread(target=search, daemon=True).start()

    def play_computer_path(self, turn, path):
        """
        Show the computer's move one jump at a time.
        """
        if turn is not self.computer_turn:
            # The move has been undone or a new game has been started in the meantime.
            return

        if not self.game.path:
            self.game.advance(path[0])
        step = len(self.game.path)
        if self.game.advance(path[step]):
            self.finish_move()
        else:
            self.refresh()
            Clock.schedule_once(lambda _: self.play_computer_path(turn, path), COMPUTER_DELAY)

    def refresh(self):
        """
        Redraw the board and the status line according to the state of the game.
        """
        pieces = self.game.pieces()
        targets = self.game.targets()
        forced = self.game.forced_pieces()

        for square, button in self.squares.items():
            if not is_dark(square):
                continue
            button.highlighted = square in forced
            piece = pieces.get(square)
            if square in targets and not self.game.computer_to_move:
                button.background_normal = AVAILABLE_MOVE
            elif piece is None:
                button.background_normal = BLANK_DARK
            else:
                selected = square == self.game.selected
                button.background_normal = PIECE_IMAGES[piece.color, isinstance(piece, King),
                                                        selected]

        self.ids.status_label.text = self.status_text()
        self.ids.undo_button.disabled = not self.game.can_undo

    def status_text(self):
        board = self.game.board
        winner = board.winner()
        if winner:
            return f'{winner.capitalize()} player wins!'
        if board.is_draw():
            return "It's a draw!"
        text = f'{board.turn.capitalize()} to move'
        if self.game.computer_to_move:
            text += ' - computer is thinking...'
        elif self.game.must_capture:
            text += ' - capture is mandatory'
        return text

    def confirm_new_game(self, bottom_color):
        content = BoxLayout(orientation='vertical', spacing=10, padding=10)
        content.add_widget(Label(text='Do you want to start a new game?', font_size=20))
        buttons = BoxLayout(spacing=10, size_hint=(1, .4))
        button_yes = Button(text='Yes')
        button_no = Button(text='No')
        buttons.add_widget(button_yes)
        buttons.add_widget(button_no)
        content.add_widget(buttons)

        popup = self.create_popup('New Game', content)
        button_no.bind(on_release=popup.dismiss)
        button_yes.bind(on_release=lambda _: self.start_game(bottom_color))
        button_yes.bind(on_release=popup.dismiss)
        popup.open()

    def show_message(self, title, message):
        button = Button(text=message,
                        font_size=22,
                        bold=True,
                        background_normal=BLANK_WHITE,
                        background_down=CLICKED_BLANK,
                        color=(.231, .353, .553, 1),
                        )
        popup = self.create_popup(title, button)
        button.bind(on_release=popup.dismiss)
        popup.open()

    @staticmethod
    def create_popup(title, content):
        return Popup(title=title, title_align='center', content=content, size_hint=(.6, .3))


class CheckersApp(App):
    icon = ICON

    def build(self):
        Window.size = (800, 900)
        Window.clearcolor = (.655, .682, .682, 1)

        return CheckersLayout()


resource_add_path(BASE_DIR)

if __name__ == '__main__':
    CheckersApp().run()

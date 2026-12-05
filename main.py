from kivy.app import App
from kivy.core.window import Window
from kivy.resources import resource_add_path
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.widget import Widget

from checkers import SIZE, King, is_dark
from constants import BASE_DIR, BLACK, WHITE, BLANK_WHITE, BLANK_DARK, WHITE_PAWN, BLACK_KING, \
    WHITE_KING, BLACK_PAWN, CLICKED_BLACK_PAWN, CLICKED_WHITE_PAWN, CLICKED_BLANK, ICON, \
    CLICKED_BLACK_KING, CLICKED_WHITE_KING, AVAILABLE_MOVE
from game import Game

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


class CheckersLayout(Widget):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.game = None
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
                button = Button(background_normal=image, background_down=CLICKED_BLANK)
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
        self.game = Game(bottom_color)
        self.refresh()

    def square_clicked(self, square):
        if self.game is None:
            return

        move_finished = self.game.click(square)
        self.refresh()

        if move_finished and self.game.board.is_over():
            self.show_message('Game over', self.status_text())

    def refresh(self):
        """
        Redraw the board and the status line according to the state of the game.
        """
        pieces = self.game.pieces()
        targets = self.game.targets()

        for square, button in self.squares.items():
            if not is_dark(square):
                continue
            piece = pieces.get(square)
            if square in targets:
                button.background_normal = AVAILABLE_MOVE
            elif piece is None:
                button.background_normal = BLANK_DARK
            else:
                selected = square == self.game.selected
                button.background_normal = PIECE_IMAGES[piece.color, isinstance(piece, King),
                                                        selected]

        self.ids.status_label.text = self.status_text()

    def status_text(self):
        board = self.game.board
        winner = board.winner()
        if winner:
            return f'{winner.capitalize()} player wins!'
        if board.is_draw():
            return "It's a draw!"
        text = f'{board.turn.capitalize()} to move'
        if self.game.must_capture:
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

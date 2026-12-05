import os

# COLORS:
BLACK = 'black'
WHITE = 'white'

# PATH TO IMAGES FILES:

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def _image(name):
    return os.path.join(BASE_DIR, 'img', name)


BLANK_WHITE = _image('white_blank.png')
BLANK_DARK = _image('black_blank.png')

BLACK_PAWN = _image('black_black_men.png')
WHITE_PAWN = _image('black_white_men.png')
BLACK_KING = _image('king_black.png')
WHITE_KING = _image('king_white.png')

CLICKED_BLACK_PAWN = _image('clicked_black.png')
CLICKED_WHITE_PAWN = _image('clicked_white.png')
CLICKED_WHITE_KING = _image('t_white_king.png')
CLICKED_BLACK_KING = _image('t_black_king.png')
CLICKED_BLANK = _image('clicked.png')

ICON = _image('icon.png')
AVAILABLE_MOVE = _image('available_move.png')

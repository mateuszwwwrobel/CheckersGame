# Checkers Game

A checkers game written in Python using Kivy.

![image.png](https://github.com/mateuszwwwrobel/CheckersGame/raw/main/img/screen.png)

## Rules

Polish checkers on an 8x8 board:

* White moves first.
* Men move one square diagonally forward and capture both forward and backward.
* Kings move and capture along a whole diagonal.
* Capturing is mandatory, and you must choose the sequence which takes the most pieces.
* A man becomes a king only if its move ends on the last row.
* A player who cannot move loses. 25 moves per side of kings only, without a capture, is a draw.

To make a multiple capture, click each landing square in turn.

## Features

* Two players, or a game against the computer on one of three levels.
* When a capture is mandatory, the pieces which can make it are framed in orange.
* Undo. Against the computer it takes back your last move together with its reply.

## Getting Started

On Debian/Ubuntu you may first need: `sudo apt install python3-venv`

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

## Tests

```
python3 -m unittest -v
```

## Authors

Wrobel Mateusz

## Version History

* 1.1 - Computer opponent, undo, square board.
* 1.0 - Polish rules, rewritten rules engine, tests.
* 0.9

## License

This project is licensed under the MIT License - see the LICENSE.md file for details

## Acknowledgments

For help with every trouble:
* [Stackoverflow](https://stackoverflow.com/)

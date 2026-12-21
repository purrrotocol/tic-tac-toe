# Tic Tac Toe (You vs AI)

A beginner-friendly terminal Tic Tac Toe game written in Python. Play as **X** against a rule-based AI (**O**) using only basic Python concepts (`os` and `random` from the standard library—no external packages needed).

## Features

- 3×3 board numbered `1`–`9` so you always know which position to pick
- You play as `X` and the AI plays as `O`
- Alternating starting player every round (you start Round 1, the AI starts Round 2, and so on)
- Input validation that safely rejects letters, out-of-range numbers, and taken spots
- Rule-based AI priority:
  1. Take a winning move
  2. Block your winning move
  3. Take the centre spot
  4. Take a random free corner
  5. Take a random free side
- Score dashboard tracking wins, losses, and draws for both you and the AI (shown after every round and from the menu)
- Main menu with Play, View dashboard, Switch theme, and Quit
- Dark and Light terminal themes using ANSI color codes (with Windows support via `os.system("")` and automatic color reset on exit)

## How to Run

1. Make sure Python 3 is installed on your computer.
2. Open a terminal in this folder.
3. Run:

```bash
python tictactoe.py
```

(On some systems, you may need `python3 tictactoe.py`.)

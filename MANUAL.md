# ASCII Tetris — User Manual

## Start the game

```bash
/opt/homebrew/bin/python3.11 ~/tetris/tetris.py
```

---

## Controls

| Key | Action |
|-----|--------|
| `←` `→` | Move piece left / right |
| `↑` | Rotate piece |
| `↓` | Soft drop (faster fall) |
| `Space` | Hard drop (instant drop) |
| `Q` | Quit |

---

## Pieces

7 classic tetrominoes rendered in ASCII:
- Falling piece: `()`
- Placed blocks: `[]`

## Scoring

| Lines cleared at once | Points |
|---|---|
| 1 | 100 × level |
| 2 | 300 × level |
| 3 | 500 × level |
| 4 (Tetris!) | 800 × level |

## Levels

Every 10 lines cleared you go up a level, which increases the fall speed.

## Game over

When a new piece can't spawn at the top. Press any key to exit after game over.

The **NEXT** panel on the right shows the upcoming piece so you can plan ahead.

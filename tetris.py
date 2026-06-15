import curses
import random
import sys
import time

TETROMINOES = [
    [[1, 1, 1, 1]],
    [[1, 1], [1, 1]],
    [[0, 1, 0], [1, 1, 1]],
    [[0, 1, 1], [1, 1, 0]],
    [[1, 1, 0], [0, 1, 1]],
    [[1, 0, 0], [1, 1, 1]],
    [[0, 0, 1], [1, 1, 1]],
]

TETROMINO_NAMES = ['I', 'O', 'T', 'S', 'Z', 'J', 'L']

SHAPES = {name: TETROMINOES[i] for i, name in enumerate(TETROMINO_NAMES)}

SCORE_TABLE = {1: 100, 2: 300, 3: 500, 4: 800}


class Piece:
    def __init__(self, name=None):
        if name is None:
            name = random.choice(TETROMINO_NAMES)
        self.name = name
        self.shape = [row[:] for row in SHAPES[name]]

    def rotate(self):
        rows = len(self.shape)
        cols = len(self.shape[0])
        self.shape = [[self.shape[rows - 1 - r][c] for r in range(rows)] for c in range(cols)]


class Board:
    def __init__(self):
        self.width = 10
        self.height = 20
        self.grid = [[0] * self.width for _ in range(self.height)]

    def is_valid_position(self, piece, row, col):
        shape = piece if isinstance(piece, list) else piece.shape
        for r, row_data in enumerate(shape):
            for c, cell in enumerate(row_data):
                if cell:
                    nr = row + r
                    nc = col + c
                    if nr < 0 or nr >= self.height:
                        return False
                    if nc < 0 or nc >= self.width:
                        return False
                    if self.grid[nr][nc]:
                        return False
        return True

    def place_piece(self, piece, row, col):
        for r, row_data in enumerate(piece.shape):
            for c, cell in enumerate(row_data):
                if cell:
                    self.grid[row + r][col + c] = 1

    def clear_lines(self):
        full = [r for r in range(self.height) if all(self.grid[r])]
        for r in full:
            del self.grid[r]
            self.grid.insert(0, [0] * self.width)
        return len(full)


class Game:
    def __init__(self):
        self.board = Board()
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.current_piece = Piece()
        self.next_piece = Piece()
        self.current_row = 0
        self.current_col = self.board.width // 2 - len(self.current_piece.shape[0]) // 2
        self.game_over = False

    def add_score(self, lines):
        self.score += SCORE_TABLE.get(lines, 0) * self.level

    def _spawn(self):
        self.current_piece = self.next_piece
        self.next_piece = Piece()
        self.current_row = 0
        self.current_col = self.board.width // 2 - len(self.current_piece.shape[0]) // 2
        if not self.board.is_valid_position(self.current_piece, self.current_row, self.current_col):
            self.game_over = True

    def move_down(self):
        if self.board.is_valid_position(self.current_piece, self.current_row + 1, self.current_col):
            self.current_row += 1
        else:
            self.board.place_piece(self.current_piece, self.current_row, self.current_col)
            cleared = self.board.clear_lines()
            if cleared:
                self.add_score(cleared)
                self.lines_cleared += cleared
                self.level = self.lines_cleared // 10 + 1
            self._spawn()

    def move_left(self):
        if self.board.is_valid_position(self.current_piece, self.current_row, self.current_col - 1):
            self.current_col -= 1

    def move_right(self):
        if self.board.is_valid_position(self.current_piece, self.current_row, self.current_col + 1):
            self.current_col += 1

    def rotate_piece(self):
        saved = [row[:] for row in self.current_piece.shape]
        self.current_piece.rotate()
        if not self.board.is_valid_position(self.current_piece, self.current_row, self.current_col):
            self.current_piece.shape = saved

    def hard_drop(self):
        while self.board.is_valid_position(self.current_piece, self.current_row + 1, self.current_col):
            self.current_row += 1
        self.move_down()


def draw(stdscr, game):
    stdscr.erase()
    bx, by = 2, 1

    stdscr.addstr(by - 1, bx, '+' + '--' * game.board.width + '+')
    for r in range(game.board.height):
        line = '|'
        for c in range(game.board.width):
            line += '[]' if game.board.grid[r][c] else '  '
        stdscr.addstr(by + r, bx, line + '|')
    stdscr.addstr(by + game.board.height, bx, '+' + '--' * game.board.width + '+')

    for r, row_data in enumerate(game.current_piece.shape):
        for c, cell in enumerate(row_data):
            if cell:
                y = by + game.current_row + r
                x = bx + 1 + (game.current_col + c) * 2
                if by <= y < by + game.board.height:
                    try:
                        stdscr.addstr(y, x, '()')
                    except curses.error:
                        pass

    ix = bx + game.board.width * 2 + 4
    stdscr.addstr(by, ix, 'NEXT:')
    for r, row_data in enumerate(game.next_piece.shape):
        for c, cell in enumerate(row_data):
            if cell:
                try:
                    stdscr.addstr(by + 2 + r, ix + c * 2, '[]')
                except curses.error:
                    pass

    stdscr.addstr(by + 7,  ix, f'Score: {game.score}')
    stdscr.addstr(by + 8,  ix, f'Level: {game.level}')
    stdscr.addstr(by + 9,  ix, f'Lines: {game.lines_cleared}')
    stdscr.addstr(by + 11, ix, 'Controls:')
    stdscr.addstr(by + 12, ix, '<> Move')
    stdscr.addstr(by + 13, ix, '^  Rotate')
    stdscr.addstr(by + 14, ix, 'v  Drop')
    stdscr.addstr(by + 15, ix, 'Sp Hard')
    stdscr.addstr(by + 16, ix, 'Q  Quit')

    if game.game_over:
        msg = 'GAME OVER'
        try:
            stdscr.addstr(by + 10, bx + game.board.width - len(msg) // 2, msg)
        except curses.error:
            pass

    stdscr.refresh()


def main(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.keypad(True)

    game = Game()
    last_fall = time.time()

    while True:
        draw(stdscr, game)

        now = time.time()
        interval = max(0.05, 0.5 / game.level)
        if now - last_fall >= interval:
            if not game.game_over:
                game.move_down()
            last_fall = now

        try:
            key = stdscr.getch()
        except Exception:
            key = -1

        if key in (ord('q'), ord('Q')):
            break
        elif not game.game_over:
            if key == curses.KEY_LEFT:
                game.move_left()
            elif key == curses.KEY_RIGHT:
                game.move_right()
            elif key == curses.KEY_UP:
                game.rotate_piece()
            elif key == curses.KEY_DOWN:
                game.move_down()
            elif key == ord(' '):
                game.hard_drop()
        elif key != -1:
            break

        time.sleep(0.02)


if __name__ == '__main__':
    if '--help' in sys.argv:
        print('Usage: python3 tetris.py')
        print('Arrow keys to move/rotate, Space to hard drop, Q to quit')
        sys.exit(0)
    curses.wrapper(main)

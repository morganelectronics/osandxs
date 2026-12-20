import os
import sys
from enum import StrEnum

import pygame


class GameState(StrEnum):
    X_TURN = "X's TURN"
    O_TURN = "O's TURN"
    X_WINS = "X Wins"
    O_WINS = "O Wins"
    DRAW = "Draw"

LINE_WIDTH = 5
CHECK_SIZE = 150
BOARD_SIZE = CHECK_SIZE * 3 + LINE_WIDTH * 2
INFO_HEIGHT = 60
INFO_LINE1HEIGHT = 30
INFO_LINE2HEIGHT = 10

LINE_COLOUR = (255, 255, 255)
BACKGROUND_COLOUR = (0, 0, 0)
MASK_COLOUR = (255,255,255)

# Get file from (this file's dir)/images to use to show tiles
OS_PATH = os.path.join(os.path.dirname(__file__), "images")
O_PIECE_PATH = os.path.join(OS_PATH, "o.png")
X_PIECE_PATH = os.path.join(OS_PATH, "x.png")

#Load as a pygame object of CHECK_SIZE
O_PIECE = pygame.image.load(O_PIECE_PATH)
O_PIECE = pygame.transform.scale(O_PIECE, (CHECK_SIZE, CHECK_SIZE))
X_PIECE = pygame.image.load(X_PIECE_PATH)
X_PIECE = pygame.transform.scale(X_PIECE, (CHECK_SIZE, CHECK_SIZE))

# Mask the white background of the pieces
O_PIECE.set_colorkey(MASK_COLOUR)
X_PIECE.set_colorkey(MASK_COLOUR)

class GameModel:
    """
    The game model, represents the board state and current turn.
    self_board[row][col] is the actual piece at the given row and column,
    which can be 'X', 'O', or an empty string.
    """
    def __init__(self):
        self.board = [['' for _ in range(3)] for _ in range(3)]
        self.state = GameState.X_TURN

    @property
    def game_over(self):
        return self.state in (GameState.X_WINS, GameState.O_WINS, GameState.DRAW)

class TileView:
    """
    A view of a single tile on the board.
    The tiles are just an X or an O.
    """
    def __init__(self, game, tile_x, tile_y ):
        self._game = game
        self._tile_x = tile_x
        self._tile_y = tile_y
        self._centre_x = tile_x * CHECK_SIZE + CHECK_SIZE // 2 + LINE_WIDTH * tile_x
        self._centre_y = tile_y * CHECK_SIZE + CHECK_SIZE // 2 + LINE_WIDTH * tile_y
        self.image_rect = pygame.Rect(self._centre_x - CHECK_SIZE // 2, self._centre_y - CHECK_SIZE // 2, CHECK_SIZE, CHECK_SIZE)
        
    def draw(self, screen):
        tile = self._game.board[self._tile_y][self._tile_x]
        # Load up the appropriate image for the tile
        if tile == 'o':
            screen.blit(O_PIECE, self.image_rect)
        elif tile == 'x':
            screen.blit(X_PIECE, self.image_rect)
        elif tile == '':
            pygame.draw.rect(screen, BACKGROUND_COLOUR, self.image_rect)
        else:
            raise ValueError(f"Invalid tile value: {tile}")

    def is_clicked(self):
        mouse_x, mouse_y = pygame.mouse.get_pos()
        return self.image_rect.collidepoint(mouse_x, mouse_y) and pygame.mouse.get_pressed()[0]

class InfoView:
    """
    Info bar at the bottom of the screen, displaying the current game state and reset instructions.
    """
    def __init__(self, game):
        self._game = game

    def draw(self, screen):
        line1_text = str(self._game.state)
        line2_text = "(Click to reset)" if self._game.state != GameState.X_TURN and self._game.state != GameState.O_TURN else ""
        line1_surf = gui_font.render(line1_text, True, LINE_COLOUR)
        line2_surf = gui_font.render(line2_text, True, LINE_COLOUR)
        line1_rect = line1_surf.get_rect(center = (BOARD_SIZE // 2, BOARD_SIZE + INFO_LINE1HEIGHT // 2))
        line2_rect = line2_surf.get_rect(center = (BOARD_SIZE // 2, BOARD_SIZE + INFO_LINE1HEIGHT + INFO_LINE2HEIGHT // 2))
        screen.blit(line1_surf, line1_rect)
        screen.blit(line2_surf, line2_rect)

    def is_clicked(self):
        mouse_x, mouse_y = pygame.mouse.get_pos()
        return pygame.Rect(0, BOARD_SIZE, BOARD_SIZE, INFO_HEIGHT).collidepoint(mouse_x, mouse_y) and pygame.mouse.get_pressed()[0]

class BoardView:
    # Represents the view for the entire 0s and Xs board, including all tiles.

    def __init__(self, board):
        self._board = board
        # Note that the tile positions are calculated based on the check size and line width to center the pieces correctly
        self._tiles = [[TileView(board, col, row) for col in range(3)] for row in range(3)]
    def draw(self, screen):
        # Draw the traditional # grid for the Tic-Tac-Toe board
        for i in range(1, 3):
            pygame.draw.line(screen, LINE_COLOUR, (0, i * CHECK_SIZE + LINE_WIDTH * i), (BOARD_SIZE, i * CHECK_SIZE + LINE_WIDTH * i), LINE_WIDTH)
            pygame.draw.line(screen, LINE_COLOUR, (i * CHECK_SIZE + LINE_WIDTH * i, 0), (i * CHECK_SIZE + LINE_WIDTH * i, BOARD_SIZE), LINE_WIDTH)
        for row in self._tiles:
            for tile in row:
                tile.draw(screen)

    def get_next_piece(self) -> tuple[int, int] | None:
        tile = None
        for row in self._tiles:
            for t in row:
                if t.is_clicked():
                    tile = t
                    break
            if tile:
                break
        return (tile._tile_x, tile._tile_y) if tile else None

pygame.init()   
screen = pygame.display.set_mode((BOARD_SIZE, BOARD_SIZE + INFO_HEIGHT))
pygame.display.set_caption('0s and Xs')
clock = pygame.time.Clock()
gui_font = pygame.font.Font(None,30)

def reset_game():
    global game, board_view, info_view, last_game_state, last_move
    game = GameModel()
    game.board = [['x','x','o'],['','o','x'],['','','']]
    game.state = GameState.X_TURN
    board_view = BoardView(game)
    info_view = InfoView(game)
    last_game_state = game.state
    last_move = None

reset_game()

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    board_view.draw(screen)
    info_view.draw(screen)

    # Controller
    if game.game_over:
        reset_game()
        print("Game reset")
        continue
    next_move = board_view.get_next_piece()
    if next_move != last_move and next_move is not None:
        row, col = next_move
        print(f"Next move: [{row}, {col}]")
        last_move = next_move
    if game.state != last_game_state:
        last_game_state = game.state
        print(f"Current game state: {game.state}, next move: {last_move}")

    pygame.display.update()
    clock.tick(60)
